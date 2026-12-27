"""Rebuild the player, manager and club facts from their source and compare them with the game's copy.

    git clone https://github.com/ethankaufman/PL-History-Dashboard
    python3 tools/build_players.py PL-History-Dashboard

This lists any differences. Add --write to replace awaydays/data with the rebuilt facts.
Written against source commit 07ef2e873d61d5c74d644b103952fb75876ce653.

Points estimate how hard a player is to think of. They are not based on what people answer.
Every game, goal and assist adds to a player's fame, more so at a big club or in recent
seasons. Goalkeepers get extra for each game, since they rarely score. Players are then
ranked: the most famous are worth 10 and the least 100. Award winners are worth 20 at most.
Managers are ranked in the same way, by the league games they took charge of.

Managers come from the season pages in data/raw/seasons, which list each club's manager and
every change with its dates. Only people in charge on the day of a league game are included.
"""
import argparse
import csv
import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from html.parser import HTMLParser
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


class Tables(HTMLParser):
    """Collect every table in a page as rows of cells, with the countries of any flags."""

    def __init__(self, page):
        super().__init__()
        self.tables, self.open, self.cell, self.hidden = [], [], None, 0
        self.feed(page)

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if tag == 'table':
            self.open.append([])
            self.tables.append(self.open[-1])
        elif tag == 'tr' and self.open:
            self.open[-1].append([])
        elif tag in ('td', 'th') and self.open and self.open[-1]:
            span = lambda name: int(re.sub(r'\D', '', attributes.get(name) or '') or 1)
            self.cell = {'text': '', 'countries': [], 'rows': span('rowspan'), 'columns': span('colspan')}
            self.open[-1][-1].append(self.cell)
        elif tag == 'img' and self.cell is not None:
            # A flag comes before each name, so it also separates people who shared the job.
            self.cell['countries'].append(attributes.get('alt') or '')
            self.cell['text'] += '|'
        elif tag == 'br' and self.cell is not None:
            self.cell['text'] += ' '
        elif tag in ('sup', 'style'):
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag == 'table' and self.open:
            self.open.pop()
        elif tag in ('td', 'th'):
            self.cell = None
        elif tag in ('sup', 'style'):
            self.hidden -= 1

    def handle_data(self, text):
        if self.cell is not None and not self.hidden:
            self.cell['text'] += text


def grid(table):
    """Repeat cells that span rows or columns, so every row has every column."""
    rows, held = [], {}
    for cells in table:
        line, cells = [], iter(cells)
        while True:
            if held.get(len(line), (None, 0))[1]:
                cell, left = held[len(line)]
                held[len(line)] = (cell, left - 1)
                line.append(cell)
                continue
            cell = next(cells, None)
            if cell is None:
                break
            for _ in range(cell['columns']):
                held[len(line)] = (cell, cell['rows'] - 1)
                line.append(cell)
        rows.append(line)
    return rows


def people_in(cell):
    """Return (name, country) for everyone named in a cell."""
    found = []
    for name, country in zip(cell['text'].split('|')[1:], cell['countries']):
        name = re.sub(r'\(.*?\)|\[.*?\]', '', name)
        name = ' '.join(name.replace('/', ' ').split()).removeprefix('Sir ').strip()
        if name:
            found.append((SPELLINGS.get(name, name), {'Republic of Ireland': 'Ireland'}.get(country, country)))
    return found


# The source writes one manager two ways.
SPELLINGS = {'David Merrington': 'Dave Merrington'}

# Big Six caretakers the season pages leave out, checked against news and club-history sites:
# name, country, club, season, league games.
CARETAKERS = [('Freddie Ljungberg', 'Sweden', 'Arsenal', 2019, 5), ('Graham Rix', 'England', 'Chelsea', 2000, 1),
              ('Steve Holland', 'England', 'Chelsea', 2015, 1), ('Darren Fletcher', 'Scotland', 'Manchester United', 2025, 1)]


def same(name):
    return ''.join(c for c in unicodedata.normalize('NFKD', name.casefold()) if c.isalnum())


def when(cell):
    found = re.search(r'\d{1,2} \w+ \d{4}', cell['text'])
    return datetime.strptime(found[0], '%d %B %Y').date().isoformat() if found else None


def build_managers(source):
    fixtures = defaultdict(list)
    for row in rows(source, 'matches.csv'):
        for club in (row['home'], row['away']):
            fixtures[club, int(row['season'][:4])].append(row['date'])
    champions = {int(row['season'][:4]): row['team'] for row in rows(source, 'final_tables.csv')
                 if row['position'] == '1'}
    clubs = {same(club): club for club, _ in fixtures}
    # The last of these is misspelled in the source.
    clubs.update({same('Bournemouth'): 'AFC Bournemouth', 'huddesfieldtown': 'Huddersfield Town', same('Brighton and Hove Albion'): 'Brighton & Hove Albion'})
    spelling, countries = {}, defaultdict(Counter)
    spells, titles, fame, unknown = defaultdict(Counter), defaultdict(list), Counter(), []
    for year in range(FIRST, LAST + 1):
        page = json.loads((Path(source) / 'data' / 'raw' / 'seasons' / f'season_{year}.json')
                          .read_text(encoding='utf-8'))['parse']['text']
        final, changes = {}, defaultdict(list)
        for table in map(grid, Tables(page).tables):
            if not table:
                continue
            heads = [' '.join(cell['text'].split()) for cell in table[0]]
            if 'Captain' in ' '.join(heads) and 'Manager' in heads[1:2]:
                for line in table[1:]:
                    final[clubs[same(line[0]['text'])]] = people_in(line[1])
            elif len(heads) > 5 and heads[1] == 'Outgoing manager':
                for line in table[1:]:
                    changes[clubs[same(line[0]['text'])]].append(
                        (when(line[3]), people_in(line[1]), when(line[6]), people_in(line[5])))
        for club, last in final.items():
            days = sorted(fixtures[club, year])
            # Follow the changes in order, noting who was in charge between which dates.
            terms, current, since = [], None, '0000'
            for left, outgoing, came, incoming in sorted(changes[club], key=lambda c: c[0] or ''):
                terms.append((current or outgoing, since, left or came))
                current, since = incoming, came or left
            terms.append((current or last, since, '9999'))
            for who, start, end in terms:
                games = sum(start <= day <= end for day in days)
                for name, country in who if games else ():
                    key = same(name)
                    spelling.setdefault(key, name)
                    if not spelling[key].isascii() or name.isascii():
                        name = spelling[key]
                    spelling[key] = name
                    countries[key][country] += 1
                    spells[key][club, year] += games
                    fame[key] += games * (1.6 if club in BIG else 1) * .5 ** ((LAST - year) / 25)
                if start <= days[-1] <= end and champions[year] == club:
                    for name, _ in who:
                        titles[same(name)].append(year)
            if days and not any(start <= days[-1] <= end for _, start, end in terms):
                unknown.append((club, year))
    for name, country, club, year, games in CARETAKERS:
        key = same(name)
        spelling[key] = name
        countries[key][country] += 1
        spells[key][club, year] += games
        fame[key] += games * 1.6 * .5 ** ((LAST - year) / 25)
    if unknown:
        print('no manager found at the end of', unknown)
    order = sorted(fame, key=lambda key: (-fame[key], key))
    limits = [(10, 12), (20, 25), (30, 40), (40, 60), (50, 85), (60, 110), (70, 140), (80, 170), (90, 205)]
    return [{'name': spelling[key], 'country': countries[key].most_common(1)[0][0],
             'points': next((value for value, limit in limits if rank < limit), 100),
             'titles': titles[key], 'seasons': [list(spell) for spell in sorted(spells[key], key=lambda s: s[1])]}
            for rank, key in enumerate(order)]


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
    for name, data in (('players.json', build_players(args.source)), ('managers.json', build_managers(args.source)),
                       ('clubs.json', build_clubs(args.source))):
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
