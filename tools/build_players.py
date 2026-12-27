"""Rebuild the player and club facts from their source and compare them with the game's copy.

    git clone https://github.com/ethankaufman/PL-History-Dashboard
    python3 tools/build_players.py PL-History-Dashboard

This lists any differences. Add --write to replace awaydays/data with the rebuilt facts.
Written against source commit 07ef2e873d61d5c74d644b103952fb75876ce653.

Points estimate how hard a player is to think of. They are not based on what people answer.
Every game, goal and assist adds to a player's fame, more so at a big club or in recent
seasons. Goalkeepers get extra for each game, since they rarely score. Players are then
ranked: the most famous are worth 10 and the least 100. Award winners are worth 20 at most.
"""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / 'awaydays' / 'data'
FIRST, LAST = 1992, 2025
BIG = {'Arsenal', 'Chelsea', 'Liverpool', 'Manchester City', 'Manchester United', 'Tottenham Hotspur'}
# Points, and how many of the most famous players are worth that or less.
BANDS = [(10, 100), (20, 220), (30, 380), (40, 600), (50, 900), (60, 1300), (70, 1850), (80, 2600), (90, 3500)]


def rows(source, name):
    with open(Path(source) / 'data' / name, encoding='utf-8', newline='') as file:
        for row in csv.DictReader(file):
            if FIRST <= int(row['season'][:4]) <= LAST:
                yield row


def build_players(source):
    people, spells, fame = {}, defaultdict(Counter), Counter()
    for row in rows(source, 'player_seasons.csv'):
        person = people.setdefault(row['player_id'], {'country': '', 'position': ''})
        person['country'] = row['nationality'] or person['country']
        person['position'] = row['position'] or person['position']
    for row in rows(source, 'player_matches.csv'):
        player, year = row['player_id'], int(row['season'][:4])
        person = people.setdefault(player, {'country': '', 'position': ''})
        person['name'] = row['player']
        goals, assists = int(row['goals'] or 0), int(row['assists'] or 0)
        spell = spells[player, row['team'], year]
        spell.update(games=1, goals=goals, reds=int(row['red_cards'] or 0),
                     own_goals=int(row['own_goals'] or 0), hat_tricks=int(goals >= 3))
        game = {'G': 1.8, 'D': 1.2}.get(row['position'], 1)
        fame[player] += (game + 3 * goals + 1.5 * assists) * (1.6 if row['team'] in BIG else 1) \
            * .5 ** ((LAST - year) / 25)
    order = {player: rank for rank, player in enumerate(sorted(fame, key=lambda p: (-fame[p], int(p))))}
    winners = {row[1] for award in json.loads((DATA / 'awards.json').read_text(encoding='utf-8')).values()
               for row in award}
    history = defaultdict(list)
    for (player, club, year), c in sorted(spells.items(), key=lambda item: (item[0][2], item[0][1])):
        history[player].append([club, year, c['games'], c['goals'], c['reds'], c['own_goals'], c['hat_tricks']])

    def points(p):
        value = next((value for value, limit in BANDS if order[p] < limit), 100)
        return min(value, 20) if people[p]['name'] in winners else value

    return [{'name': people[p]['name'], 'country': people[p]['country'], 'position': people[p]['position'],
             'points': points(p), 'seasons': history[p]} for p in sorted(order, key=order.get)]


def build_clubs(source):
    finishes = defaultdict(dict)
    for row in rows(source, 'final_tables.csv'):
        finishes[row['team']][row['season'][:4]] = int(row['position'])

    def points(club):
        seasons = len(finishes[club])
        return next((value for value, limit in [(10, 28), (20, 18), (30, 14), (40, 11), (50, 9), (60, 7), (80, 4),
                                                (90, 2)] if seasons >= limit), 100)
    return {club: {'points': points(club), 'finishes': finishes[club]} for club in sorted(finishes)}


def as_text(data):
    """Write one player or club per line, so changes are easy to read."""
    dump = lambda value: json.dumps(value, ensure_ascii=False)
    if isinstance(data, list):
        return '[\n' + ',\n'.join(map(dump, data)) + '\n]\n'
    return '{\n' + ',\n'.join(f'{dump(k)}: {dump(v)}' for k, v in data.items()) + '\n}\n'


def main():
    parser = argparse.ArgumentParser(description='Rebuild the facts and compare them with the game.')
    parser.add_argument('source', help='folder holding a clone of PL-History-Dashboard')
    parser.add_argument('--write', action='store_true', help='replace the facts used by the game')
    args = parser.parse_args()
    for name, data in (('players.json', build_players(args.source)), ('clubs.json', build_clubs(args.source))):
        path, text = DATA / name, as_text(data)
        old = path.read_text(encoding='utf-8').splitlines() if path.exists() else []
        changed = Counter(text.splitlines())
        changed.subtract(old)
        print(f'{name}: {len(data)} entries, {sum(map(abs, changed.values()))} lines differ')
        for line, count in list(changed.items()):
            if count and len(old) and not args.write:
                print('  rebuilt' if count > 0 else '  game', line[:160])
        if args.write:
            path.write_text(text, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
