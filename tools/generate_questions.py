"""Rebuild the question data from its source and compare it with the game's copy.

The original generator was not kept. This one was reconstructed from the questions
themselves, so the cut-offs below are inferred. It never changes awaydays/data.
Every question, answer and figure matches the game. Only the order of the answers
within a question differs, because the original ordering rule is unknown.

    git clone https://github.com/ethankaufman/PL-History-Dashboard
    python3 tools/generate_questions.py PL-History-Dashboard

Written against source commit 07ef2e873d61d5c74d644b103952fb75876ce653.
Add --output FILE to save the rebuilt questions for inspection.
"""
import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from awaydays.question_data import names

CURRENT = ROOT / 'awaydays' / 'data' / 'questions.json'
FIRST, LAST = 1992, 2025
SPAN = '1992/93 – 2025/26'
BIG_SIX = ['Arsenal', 'Chelsea', 'Liverpool', 'Manchester City', 'Manchester United', 'Tottenham Hotspur']


def short(club):
    return names.get(club, club)


def plural(count, word):
    return f'{count} {word}' if count == 1 else f'{count} {word}s'


class Totals:
    """Sums over player_matches.csv, keyed by player ID in file order."""

    def __init__(self, source):
        self.names = {}
        self.games, self.goals, self.assists = Counter(), Counter(), Counter()
        self.club_games = defaultdict(Counter)
        self.club_goals = defaultdict(Counter)
        self.club_assists = defaultdict(Counter)
        self.against = defaultdict(Counter)
        self.hat_tricks = defaultdict(Counter)
        self.season_goals = defaultdict(Counter)
        with open(Path(source) / 'data' / 'player_matches.csv', encoding='utf-8', newline='') as file:
            for row in csv.DictReader(file):
                if not FIRST <= int(row['season'][:4]) <= LAST:
                    continue
                player, club = row['player_id'], row['team']
                goals, assists = int(row['goals'] or 0), int(row['assists'] or 0)
                self.names.setdefault(player, row['player'])
                self.games[player] += 1
                self.goals[player] += goals
                self.assists[player] += assists
                self.club_games[club][player] += 1
                self.club_goals[club][player] += goals
                self.club_assists[club][player] += assists
                self.against[row['opponent']][player] += goals
                self.season_goals[row['season']][player] += goals
                if goals >= 3:
                    self.hat_tricks[club][player] += 1
        self.clubs = sorted(self.club_games)

    def answers(self, detail):
        """Name every player for whom detail(id) gives a description."""
        return {name: text for player, name in self.names.items() if (text := detail(player))}


def build(t):
    bank = {}

    def add(group, prompt, period, answers):
        bank.setdefault(group, []).append({'question': prompt, 'period': period, 'answers': answers})

    def at_least(totals, cutoff, word):
        return t.answers(lambda p: totals[p] >= cutoff and plural(totals[p], word))

    for group, verb, clubs, word, period in [
            ('Played for both', 'played', t.club_games, 'games', f'PL appearances only   •   {SPAN}'),
            ('Scored for both', 'scored', t.club_goals, 'goals', SPAN)]:
        for a, b in combinations(BIG_SIX, 2):
            add(group, f'Who {verb} for {short(a)} and {short(b)}?', period, t.answers(
                lambda p: clubs[a][p] and clubs[b][p] and f'{clubs[a][p]} + {clubs[b][p]} {word}'))

    # Each club gets the highest cut-off that leaves at least seven answers.
    for group, prompt, totals, word, cutoffs in [
            ('Club legends', 'made {}+ appearances for', t.club_games, 'appearance', (300, 200, 100, 50)),
            ('Finishers', 'scored {}+ goals for', t.club_goals, 'goal', (50, 30, 20, 10)),
            ('Playmakers', 'provided {}+ assists for', t.club_assists, 'assist', (40, 25, 15, 10)),
            ('Opposition', 'scored {}+ goals against', t.against, 'goal', (10, 8, 6, 4))]:
        for club in t.clubs:
            for cutoff in cutoffs:
                answers = at_least(totals[club], cutoff, word)
                if len(answers) >= 7:
                    add(group, f'Who {prompt.format(cutoff)} {short(club)}?', SPAN, answers)
                    break

    for club in t.clubs:
        answers = at_least(t.hat_tricks[club], 1, 'hat-trick')
        if len(answers) >= 4:
            add('Hat-tricks', f'Who scored a hat-trick for {short(club)}?', SPAN, answers)
    for club in t.clubs:
        answers = t.answers(lambda p: t.goals[p] >= 100 and t.club_games[club][p]
                            and f'{t.goals[p]} career goals')
        if len(answers) >= 3:
            add('Century club', f'Which 100-goal player appeared for {short(club)}?',
                f'100+ PL goals across all clubs   •   {SPAN}', answers)
    for season in sorted(t.season_goals):
        for cutoff in (10, 15):
            answers = at_least(t.season_goals[season], cutoff, 'goal')
            if len(answers) >= 5:
                add('Season scorers', f'Who scored {cutoff}+ league goals in {season}?',
                    'One season   •   All Premier League clubs', answers)

    for verb, totals, word, cutoffs in [('made', t.games, 'appearance', (400, 450, 500, 550, 600)),
                                        ('scored', t.goals, 'goal', (100, 120, 150)),
                                        ('provided', t.assists, 'assist', (70, 80, 90, 100))]:
        for cutoff in cutoffs:
            add('Career records', f'Who {verb} over {cutoff} Premier League {word}s?', SPAN,
                at_least(totals, cutoff + 1, word))

    clubs = Counter(p for games in t.club_games.values() for p in games)
    for cutoff in (5, 6, 7):
        add('Journeymen', f'Who appeared for {cutoff}+ Premier League clubs?', SPAN,
            at_least(clubs, cutoff, 'club'))
    # Six clubs would also qualify, with four answers, but the game stops at five.
    for count in range(1, 6):
        answers = t.answers(lambda p: t.goals[p] >= 100 and clubs[p] == count and f'{t.goals[p]} goals')
        if len(answers) >= 4:
            add('Career paths', f'Which 100-goal player represented {plural(count, "PL club")}?',
                f'Exactly this many clubs   •   {SPAN}', answers)
    return bank


def differences(current, rebuilt):
    """List every difference as a line of text."""
    lines = []
    for group in {**current, **rebuilt}:
        old, new = ({(q['question'], q['period']): q['answers'] for q in bank.get(group, [])}
                    for bank in (current, rebuilt))
        for key in {**old, **new}:
            where = f'{group} | {key[0]}'
            if key not in new:
                lines.append(f'{where} | question only in the game')
            elif key not in old:
                lines.append(f'{where} | question only in the rebuilt data ({len(new[key])} answers)')
            else:
                for name in {**old[key], **new[key]}:
                    a, b = old[key].get(name), new[key].get(name)
                    if a != b:
                        lines.append(f'{where} | {name}: game {a or "-"}, rebuilt {b or "-"}')
    return lines


def main():
    parser = argparse.ArgumentParser(description='Rebuild the questions and compare them with the game.')
    parser.add_argument('source', help='folder holding a clone of PL-History-Dashboard')
    parser.add_argument('--output', help='also save the rebuilt questions to this file')
    args = parser.parse_args()
    if args.output and Path(args.output).resolve() == CURRENT:
        parser.error('refusing to overwrite the game data')
    current = json.loads(CURRENT.read_text(encoding='utf-8'))
    rebuilt = build(Totals(args.source))
    if args.output:
        Path(args.output).write_text(json.dumps(rebuilt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    lines = differences(current, rebuilt)
    print(*lines, sep='\n')
    for label, bank in (('Game', current), ('Rebuilt', rebuilt)):
        questions = [q for group in bank.values() for q in group]
        print(f'{label}: {len(questions)} questions, {sum(len(q["answers"]) for q in questions)} answers')
    print(f'{len(lines)} differences. Answers in the same order: {json.dumps(current) == json.dumps(rebuilt)}')


if __name__ == '__main__':
    main()
