"""Builds every clue from the facts in the data folder.

players.json  Every Premier League player, 1992/93 to 2025/26, most famous first. Derived from
              https://github.com/ethankaufman/PL-History-Dashboard by tools/build_players.py.
              Each season is club, starting year, games, goals, red cards, own goals, hat-tricks.
clubs.json    Every Premier League club and its finishing positions, from the same source.
awards.json   Premier League award archives through 2024/25, premierleague.com/en/news/
              1206108, 4314799, 3489644, 2469110, 1206130.
              Rows are starting year, winner and total (0 where there is none).
"""
import json
import unicodedata
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from typing import NamedTuple


class Question(NamedTuple):
    category: str
    prompt: str
    title: str     # The big word on screen when no club colours apply.
    clubs: tuple   # The clubs whose colours to show, if any.
    answers: dict  # Every valid answer, with a detail to show beside it.


def load(name):
    return json.loads(Path(__file__).with_name('data').joinpath(name).read_text(encoding='utf-8'))


SHORT = {'AFC Bournemouth':'Bournemouth','Bolton Wanderers':'Bolton','Brighton & Hove Albion':'Brighton',
         'Charlton Athletic':'Charlton','Manchester City':'Man City','Manchester United':'Man United',
         'Newcastle United':'Newcastle','Nottingham Forest':'Nottm Forest','Queens Park Rangers':'QPR',
         'Sheffield United':'Sheff Utd','Sheffield Wednesday':'Sheff Wed','Tottenham Hotspur':'Spurs',
         'West Bromwich Albion':'West Brom','West Ham United':'West Ham','Wigan Athletic':'Wigan',
         'Wolverhampton Wanderers':'Wolves'}
# How to write a country in a question, where the source spelling reads oddly.
COUNTRIES = {'Ireland':'the Republic of Ireland','Netherlands':'the Netherlands','United States':'the United States',
             'Cote D’Ivoire':'Ivory Coast','Turkiye':'Turkey','Curacao':'Curaçao','Czech Republic':'the Czech Republic',
             'DR Congo':'DR Congo','Trinidad & Tobago':'Trinidad and Tobago'}
# A surname can begin at one of these, as in van Persie.
PARTICLES = {'van','von','de','da','di','dos','den','der','del','el','le','la','ten','ter'}

players = load('players.json')
clubs = load('clubs.json')
awards = load('awards.json')
names = {club: SHORT.get(club,club) for club in clubs}


def season(y):
    return f'{y}/{str(y+1)[-2:]}'


def plural(count, word):
    return f'{count} {word}' if count==1 else f'{count} {word}s'


def initials(name):
    """Return every letter this player's surname could be said to start with."""
    words=name.split()
    found={words[-1][0]}|{w[0] for w in words[1:] if w.lower() in PARTICLES}
    return {unicodedata.normalize('NFKD',c)[0].upper().replace('Ø','O') for c in found}


def build():
    """Return every question, grouped by category."""
    games,goals,reds,own,hats=(defaultdict(lambda:defaultdict(int)) for _ in range(5))
    squads=defaultdict(dict)
    abroad=defaultdict(dict)
    keepers,few=defaultdict(dict),defaultdict(dict)
    countries,first,letters=defaultdict(dict),defaultdict(dict),defaultdict(dict)
    journeys,loyal,scoring_keepers={},{},{}
    # The least famous come first, so a shared name keeps the more famous player's details.
    for p in reversed(players):
        name=p['name']
        mine=[defaultdict(int) for _ in range(5)]
        for club,year,*numbers in p['seasons']:
            for tally,number in zip(mine,numbers):
                tally[club]+=number
            squads[club,year][name]=plural(numbers[0],'game')
        for tally,store in zip(mine,(games,goals,reds,own,hats)):
            for club,number in tally.items():
                if number:
                    store[club][name]=number
        total=mine[0]
        scored=sum(mine[1].values())
        every=sum(total.values())
        order=sorted(total,key=total.get,reverse=True)
        detail=', '.join(names[c] for c in order[:2])+(f' +{len(order)-2}' if len(order)>2 else '')
        for club,number in total.items():
            if p['position']=='Goalkeeper':
                keepers[club][name]=plural(number,'game')
            if number<10:
                few[club][name]=plural(number,'game')
            if p['country'] not in ('','England'):
                abroad[p['country'],club][name]=plural(number,'game')
        if p['country']:
            countries[p['country']][name]=detail
        words=name.split()
        if len(words)>1:
            first[words[0]][name]=detail
        for letter in initials(name):
            letters[letter][name]=detail
        if len(total)>=5:
            journeys[name]=f'{len(total)} clubs'
        if len(total)==1 and every>=100:
            loyal[name]=f'{names[order[0]]}, {every} games'
        if p['position']=='Goalkeeper' and scored:
            scoring_keepers[name]=', '.join(f'{names[c]}, {plural(g,"goal")}' for c,g in mine[1].items() if g)

    bank=defaultdict(list)
    def add(category,prompt,answers,title='',shirts=(),least=8):
        if len(answers)>=least:
            bank[category].append(Question(category,prompt,title,tuple(names[c] for c in shirts),dict(answers)))

    for a,b in combinations(clubs,2):
        shared={n:f'{games[a][n]} + {games[b][n]} games' for n in games[a] if n in games[b]}
        add('Played for both',f'Name anyone who played for {names[a]} and {names[b]}.',shared,'',(a,b),12)
    for club,short in names.items():
        def each(category,prompt,store,word,least=8):
            add(category,prompt,{n:plural(v,word) for n,v in store[club].items()},'',(club,),least)
        each('Wore the shirt',f'Name anyone who played for {short}.',games,'game')
        each('On the scoresheet',f'Name anyone who scored for {short}.',goals,'goal')
        each('Seeing red',f'Name anyone sent off playing for {short}.',reds,'red card')
        each('Wrong end',f'Name anyone who scored an own goal playing for {short}.',own,'own goal')
        each('Hat-trick heroes',f'Name anyone who scored a hat-trick for {short}.',hats,'hat-trick',5)
        add('Safe hands',f'Name a goalkeeper who played for {short}.',keepers[club],'',(club,),6)
        add('Blink and you missed it',f'Name anyone who played fewer than 10 games for {short}.',few[club],'',(club,))
    add('Safe hands','Name a goalkeeper who scored a goal.',scoring_keepers,'Keepers who scored',(),5)
    for (club,year),squad in squads.items():
        add('Time machine',f'Name anyone who played for {names[club]} in {season(year)}.',squad,'',(club,))
    for country,found in countries.items():
        add('Around the world',f'Name a player from {COUNTRIES.get(country,country)}.',found,
            COUNTRIES.get(country,country).removeprefix('the '))
    for (country,club),found in abroad.items():
        add('Around the world',f'Name a player from {COUNTRIES.get(country,country)} who played for {names[club]}.',found,'',(club,))
    for word,found in first.items():
        add('First names',f'Name a player whose first name is {word}.',found,word,(),20)
    for letter,found in letters.items():
        add('A to Z',f'Name a player whose surname starts with {letter}.',found,letter,(),12)
    add('Well travelled','Name anyone who played for five or more clubs.',journeys,'Five clubs or more')
    add('One-club players','Name anyone who played 100 or more games, all for one club.',loyal,'One club only')
    for award,rows in awards.items():
        won=defaultdict(list)
        for year,name,_ in rows:
            won[name].append(year)
        first_year=season(rows[0][0])
        add('Silverware',f'Name a {award} winner, {first_year} to 2024/25.',
            {n:season(y[0])+(f' +{len(y)-1}' if len(y)>1 else '') for n,y in won.items()},award,(),6)

    def finished(test):
        return {club:plural(count,'season') for club,c in clubs.items()
                if (count:=sum(test(place) for place in c['finishes'].values()))}
    for prompt,title,test in [
            ('Name a club that has played in the Premier League.','Any club',lambda n:True),
            ('Name a club that has won the Premier League.','Champions',lambda n:n==1),
            ('Name a club that has finished in the top four.','Top four',lambda n:n<=4),
            ('Name a club that has finished in the bottom three.','Bottom three',lambda n:n>=18)]:
        add('Clubs',prompt,finished(test),title,(),5)
    return dict(bank)


bank = build()
