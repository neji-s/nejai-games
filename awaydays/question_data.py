"""Question data, read from the JSON files in the data folder.

questions.json  Derived facts from https://github.com/ethankaufman/PL-History-Dashboard
                data/player_matches.csv, 1992/93 to 2025/26. Joined by player ID.
tables.json     Final standings from RSSSF England archives, tablese/eng{ending year}.html
                (96, 01, 06, 2011, 2016, 2021, 2024, 2025). Keyed by starting year.
awards.json     Premier League award archives through 2024/25, premierleague.com/en/news/
                1206108, 4314799, 3489644, 1206143, 2469110, 1206130.
                Rows are starting year, winner and total (0 where there is none).
"""
import json
from collections import Counter
from pathlib import Path


def load(name):
    return json.loads(Path(__file__).with_name('data').joinpath(name).read_text(encoding='utf-8'))


TABLES = load('tables.json')
records = load('awards.json')
counts = Counter(team for table in TABLES.values() for team in table)
names = dict(zip(sorted(counts), """Bournemouth|Arsenal|Aston Villa|Birmingham City|Blackburn Rovers|Blackpool|Bolton|Bradford City|Brentford|Brighton|Burnley|Charlton|Chelsea|Coventry City|Crystal Palace|Derby County|Everton|Fulham|Ipswich Town|Leeds United|Leicester City|Liverpool|Luton Town|Man City|Man United|Middlesbrough|Newcastle|Norwich City|Nottm Forest|Portsmouth|QPR|Sheff Utd|Sheff Wed|Southampton|Stoke City|Sunderland|Swansea City|Spurs|Watford|West Brom|West Ham|Wigan|Wimbledon|Wolves""".split('|')))


def season(y):
    return f'{y}/{str(y+1)[-2:]}'


# Each question is its category, prompt, period and a dictionary of valid answers.
bank = {group: [[group, q['question'], q['period'], q['answers']] for q in rows]
        for group, rows in load('questions.json').items()}
# League table and award questions are built from their own files.
for year,table in TABLES.items():
    for lo,hi in [(1,10),(11,20),(5,12),(14,20),(8,15)]:
        bank.setdefault('Tables',[]).append(('Clubs',f'Name a club that finished {lo}–{hi} inclusive.',
            season(int(year)),{t:f'Finished #{i}' for i,t in enumerate(table,1) if lo<=i<=hi}))
for award,rows in records.items():
    windows=[(rows[0][0],2024)]
    if rows[0][0]<2000:
        windows.extend([(rows[0][0],2008),(2009,2024),(2014,2024)])
    for low,high in windows:
        answers={n:season(y) for y,n,total in rows if low<=y<=high}
        bank.setdefault('Awards',[]).append((award,f'Name a {award} winner.',
            f'{season(low)} – {season(high)}',answers))
for limit in (25,30):
    bank['Awards'].append(('Golden Boot',f'Name a Golden Boot winner with {limit}+ goals.',
        '1992/93 – 2024/25',{n:f'{season(y)} · {g} goals' for y,n,g in records['Golden Boot'] if g>=limit}))
