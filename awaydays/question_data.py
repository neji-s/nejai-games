"""Builds every clue from the facts in the data folder.

players.json  Every Premier League player, 1992/93 to 2025/26, most famous first. Derived from
              https://github.com/ethankaufman/PL-History-Dashboard by tools/build_players.py.
              Each season is club, starting year, games, goals, red cards, own goals, hat-tricks.
managers.json Everyone in charge for a Premier League game, caretakers included, with each club
              and season. Same source, plus four Big Six caretakers it leaves out.
clubs.json    Every Premier League club and its finishing positions, from the same source.
awards.json   Premier League award archives through 2024/25, premierleague.com/en/news/
              1206108, 4314799, 3489644, 1206143, 2469110, 1206130.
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
    kind: str = 'player'  # What the answers are: player, manager or club.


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
# Clues only ever name these clubs. The rest of the league still provides answers.
BIG_SIX = ['Arsenal','Chelsea','Liverpool','Manchester City','Manchester United','Tottenham Hotspur']
# Managers who are not the Premier League player of the same name.
NAMESAKES = {'Alan Smith'}
# Managers who played under another spelling in the player list.
PLAYED_AS = {'Gus Poyet':'Gustavo Poyet','Ruud van Nistelrooy':'Ruud van Nistelrooij',
             'Slaven Bilić':'Slaven Bilic','Rémi Garde':'Remi Garde','Bruno Saltor':'Bruno','Slaviša Jokanović':'Slavisa Jokanovic'}
# A surname can begin at one of these, as in van Persie.
PARTICLES = {'van','von','de','da','di','dos','den','der','del','el','le','la','ten','ter'}

players = load('players.json')
managers = load('managers.json')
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


def places(tally):
    """Describe the clubs someone was at, most games or seasons first."""
    order=sorted(tally,key=tally.get,reverse=True)
    return ', '.join(names[c] for c in order[:2])+(f' +{len(order)-2}' if len(order)>2 else '')


def country_name(country):
    return COUNTRIES.get(country,country)


class Bank(defaultdict):
    def __init__(self):
        super().__init__(list)

    def add(self,category,prompt,answers,title='',shirts=(),least=8,kind='player'):
        """Keep a question if it has enough answers to be fair."""
        if len(answers)>=least:
            self[category].append(Question(category,prompt,title,tuple(names[c] for c in shirts),dict(answers),kind))


def player_questions(bank):
    tallies=games,goals,reds,own,hats=[defaultdict(dict) for _ in range(5)]
    totals=[{} for _ in range(5)]
    squads,abroad,keepers,few,season_goals,debuts,countries,roles,first,letters=(defaultdict(dict) for _ in range(10))
    journeys,loyal,scoring_keepers,once,big_moves,shy={},{},{},{},{},{}
    # The least famous come first, so a shared name keeps the more famous player's details.
    for p in reversed(players):
        name,country,role=p['name'],p['country'],p['position']
        mine=[defaultdict(int) for _ in range(5)]
        by_year=defaultdict(int)
        for club,year,*numbers in p['seasons']:
            for tally,number in zip(mine,numbers):
                tally[club]+=number
            squads[club,year][name]=plural(numbers[0],'game')
            by_year[year]+=numbers[1]
        for tally,store,total in zip(mine,tallies,totals):
            for club,number in tally.items():
                if number:
                    store[club][name]=number
            if sum(tally.values()):
                total[name]=sum(tally.values())
        for year,number in by_year.items():
            if number>=10:
                season_goals[year][name]=plural(number,'goal')
        total=mine[0]
        every,scored=sum(total.values()),sum(mine[1].values())
        detail=places(total)
        debut=min(by_year)
        if debut>1992:
            debuts[debut][name]=next(names[c] for c,y,*_ in p['seasons'] if y==debut)
        for club,number in total.items():
            if role=='Goalkeeper':
                keepers[club][name]=plural(number,'game')
            if number<10:
                few[club][name]=plural(number,'game')
            if country not in ('','England'):
                abroad[country,club][name]=plural(number,'game')
        if country:
            countries[country][name]=detail
            if role:
                roles[role,country][name]=detail
        words=name.split()
        if len(words)>1:
            first[words[0]][name]=detail
        for letter in initials(name):
            letters[letter][name]=detail
        if len(total)>=5:
            journeys[name]=f'{len(total)} clubs'
        if len(total)==1 and every>=100:
            loyal[name]=f'{detail}, {every} games'
        if every==1:
            once[name]=detail
        if every>=200 and scored<=3 and role not in ('Goalkeeper',''):
            shy[name]=f'{every} games, {plural(scored,"goal")}'
        mine_big=[names[c] for c in total if c in BIG_SIX]
        if len(mine_big)>=3:
            big_moves[name]=', '.join(mine_big)
        if role=='Goalkeeper' and scored:
            scoring_keepers[name]=', '.join(f'{names[c]}, {plural(g,"goal")}' for c,g in mine[1].items() if g)

    def counted(store,word,least=1):
        return {n:plural(v,word) for n,v in store.items() if v>=least}

    for a,b in combinations(BIG_SIX,2):
        for category,verb,store,word in [('Played for both','played',games,'games'),('Scored for both','scored',goals,'goals')]:
            shared={n:f'{store[a][n]} + {store[b][n]} {word}' for n in store[a] if n in store[b]}
            bank.add(category,f'Name anyone who {verb} for {names[a]} and {names[b]}.',shared,'',(a,b),4)
    for club in BIG_SIX:
        short=names[club]
        for category,prompt,answers in [
                ('Wore the shirt',f'Name anyone who played for {short}.',counted(games[club],'game')),
                ('Wore the shirt',f'Name anyone who played 100 or more games for {short}.',counted(games[club],'game',100)),
                ('Blink and you missed it',f'Name anyone who played fewer than 10 games for {short}.',few[club]),
                ('On the scoresheet',f'Name anyone who scored for {short}.',counted(goals[club],'goal')),
                ('On the scoresheet',f'Name anyone who scored 20 or more goals for {short}.',counted(goals[club],'goal',20)),
                ('Hat-trick heroes',f'Name anyone who scored a hat-trick for {short}.',counted(hats[club],'hat-trick')),
                ('Seeing red',f'Name anyone sent off playing for {short}.',counted(reds[club],'red card')),
                ('Wrong end',f'Name anyone who scored an own goal playing for {short}.',counted(own[club],'own goal')),
                ('Safe hands',f'Name a goalkeeper who played for {short}.',keepers[club])]:
            bank.add(category,prompt,answers,'',(club,))
    for (club,year),squad in squads.items():
        if club in BIG_SIX:
            bank.add('Time machine',f'Name anyone who played for {names[club]} in {season(year)}.',squad,'',(club,))
    for (country,club),found in abroad.items():
        if club in BIG_SIX:
            bank.add('Around the world',f'Name a player from {country_name(country)} who played for {names[club]}.',found,'',(club,))

    # Everything below is about the whole league.
    all_games,all_goals,all_reds,all_own,all_hats=totals
    for category,prompt,title,answers in [
            ('Career totals','Name anyone who played 300 or more games.','300 games',counted(all_games,'game',300)),
            ('Career totals','Name anyone who played 400 or more games.','400 games',counted(all_games,'game',400)),
            ('Career totals','Name anyone who scored 50 or more goals.','50 goals',counted(all_goals,'goal',50)),
            ('Career totals','Name anyone who scored 100 or more goals.','100 goals',counted(all_goals,'goal',100)),
            ('Career totals','Name an outfield player with 200 or more games and three goals at most.','Allergic to goals',shy),
            ('Career totals','Name anyone who played exactly one game.','One and done',once),
            ('Hat-trick heroes','Name anyone who scored a hat-trick.','Hat-tricks',counted(all_hats,'hat-trick')),
            ('Hat-trick heroes','Name anyone who scored three or more hat-tricks.','Three hat-tricks',counted(all_hats,'hat-trick',3)),
            ('Seeing red','Name anyone who was sent off.','Sent off',counted(all_reds,'red card')),
            ('Seeing red','Name anyone who was sent off four or more times.','Four red cards',counted(all_reds,'red card',4)),
            ('Wrong end','Name anyone who scored an own goal.','Own goals',counted(all_own,'own goal')),
            ('Wrong end','Name anyone who scored three or more own goals.','Three own goals',counted(all_own,'own goal',3)),
            ('Well travelled','Name anyone who played for five or more clubs.','Five clubs',journeys),
            ('Well travelled','Name anyone who played for three or more of the Big Six.','Three of the Big Six',big_moves),
            ('One-club players','Name anyone who played 100 or more games, all for one club.','One club only',loyal)]:
        bank.add(category,prompt,answers,title)
    bank.add('Safe hands','Name a goalkeeper who scored a goal.',scoring_keepers,'Keepers who scored',(),5)
    for year,found in season_goals.items():
        bank.add('Season scorers',f'Name anyone who scored 10 or more goals in {season(year)}.',found,f'{season(year)}')
    for year,found in debuts.items():
        bank.add('New signing',f'Name anyone whose first Premier League season was {season(year)}.',found,f'Class of {season(year)}')
    for country,found in countries.items():
        bank.add('Around the world',f'Name a player from {country_name(country)}.',found,country_name(country).removeprefix('the '))
    for (role,country),found in roles.items():
        bank.add('Around the world',f'Name a {role.lower()} from {country_name(country)}.',found,
                 country_name(country).removeprefix('the '),(),12)
    for word,found in first.items():
        bank.add('First names',f'Name a player whose first name is {word}.',found,word,(),20)
    for letter,found in letters.items():
        bank.add('A to Z',f'Name a player whose surname starts with {letter}.',found,letter,(),12)


def manager_questions(bank):
    everyone,champions,busy,played={},{},{},{}
    by_club,by_year,countries=defaultdict(dict),defaultdict(dict),defaultdict(dict)
    player_names={p['name'] for p in players}
    for m in reversed(managers):
        name=m['name']
        tally=defaultdict(int)
        for club,year in m['seasons']:
            tally[club]+=1
            by_year[year][name]=names[club]
        for club,number in tally.items():
            by_club[club][name]=plural(number,'season')
        everyone[name]=countries[m['country']][name]=places(tally)
        if m['titles']:
            champions[name]=plural(len(m['titles']),'title')
        if len(tally)>=3:
            busy[name]=f'{len(tally)} clubs'
        if PLAYED_AS.get(name,name) in player_names-NAMESAKES:
            played[name]=f'Managed {places(tally)}'
    def add(prompt,answers,title='',shirts=(),least=7):
        bank.add('In the dugout',prompt,answers,title,shirts,least,'manager')
    for club in BIG_SIX:
        add(f'Name anyone who has managed {names[club]}, caretakers included.',by_club[club],'',(club,))
    for prompt,answers,title in [
            ('Name anyone who has managed in the Premier League.',everyone,'Any manager'),
            ('Name a manager who has won the Premier League.',champions,'Title winners'),
            ('Name anyone who has managed three or more clubs.',busy,'Three clubs managed'),
            ('Name anyone who has both played and managed in the Premier League.',played,'Player and manager')]:
        add(prompt,answers,title)
    for year,found in by_year.items():
        add(f'Name anyone who managed a Premier League club in {season(year)}.',found,f'Bosses of {season(year)}')
    for country,found in countries.items():
        add(f'Name a Premier League manager from {country_name(country)}.',found,country_name(country).removeprefix('the '))


def other_questions(bank):
    for award,rows in awards.items():
        won=defaultdict(list)
        for year,name,_ in rows:
            won[name].append(year)
        manager=award.startswith('Manager')
        bank.add('In the dugout' if manager else 'Silverware',f'Name a {award} winner, {season(rows[0][0])} to 2024/25.',
            {n:season(y[0])+(f' +{len(y)-1}' if len(y)>1 else '') for n,y in won.items()},award,(),6,
            'manager' if manager else 'player')

    def finished(test):
        return {club:plural(count,'season') for club,c in clubs.items()
                if (count:=sum(test(place) for place in c['finishes'].values()))}
    for prompt,title,test in [
            ('Name a club that has played in the Premier League.','Any club',lambda n:True),
            ('Name a club that has won the Premier League.','Champions',lambda n:n==1),
            ('Name a club that has finished in the top four.','Top four',lambda n:n<=4),
            ('Name a club that has finished in the bottom three.','Bottom three',lambda n:n>=18)]:
        bank.add('Clubs',prompt,finished(test),title,(),5,'club')


def build():
    """Return every question, grouped by category."""
    bank=Bank()
    player_questions(bank)
    manager_questions(bank)
    other_questions(bank)
    return dict(bank)


bank = build()
