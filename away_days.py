"""Away Days | Run with Python 3 and Tkinter.
Final standings from RSSSF England archives, tablese/eng{ending year}.html
(96, 01, 06, 2011, 2016, 2021, 2024, 2025)."""
import tkinter as tk
import random
from collections import Counter
from time import monotonic
from math import ceil

TABLES = {"1995":["Manchester United","Newcastle United","Liverpool","Aston Villa","Arsenal","Everton","Blackburn Rovers","Tottenham Hotspur","Nottingham Forest","West Ham United","Chelsea","Middlesbrough","Leeds United","Wimbledon","Sheffield Wednesday","Coventry City","Southampton","Manchester City","Queens Park Rangers","Bolton Wanderers"],
"2000":["Manchester United","Arsenal","Liverpool","Leeds United","Ipswich Town","Chelsea","Sunderland","Aston Villa","Charlton Athletic","Southampton","Newcastle United","Tottenham Hotspur","Leicester City","Middlesbrough","West Ham United","Everton","Derby County","Manchester City","Coventry City","Bradford City"],
"2005":["Chelsea","Manchester United","Liverpool","Arsenal","Tottenham Hotspur","Blackburn Rovers","Newcastle United","Bolton Wanderers","West Ham United","Wigan Athletic","Everton","Fulham","Charlton Athletic","Middlesbrough","Manchester City","Aston Villa","Portsmouth","Birmingham City","West Bromwich Albion","Sunderland"],
"2010":["Manchester United","Chelsea","Manchester City","Arsenal","Tottenham Hotspur","Liverpool","Everton","Fulham","Aston Villa","Sunderland","West Bromwich Albion","Newcastle United","Stoke City","Bolton Wanderers","Blackburn Rovers","Wigan Athletic","Wolverhampton Wanderers","Birmingham City","Blackpool","West Ham United"],
"2015":["Leicester City","Arsenal","Tottenham Hotspur","Manchester City","Manchester United","Southampton","West Ham United","Liverpool","Stoke City","Chelsea","Everton","Swansea City","Watford","West Bromwich Albion","Crystal Palace","AFC Bournemouth","Sunderland","Newcastle United","Norwich City","Aston Villa"],
"2020":["Manchester City","Manchester United","Liverpool","Chelsea","Leicester City","West Ham United","Tottenham Hotspur","Arsenal","Leeds United","Everton","Aston Villa","Newcastle United","Wolverhampton Wanderers","Crystal Palace","Southampton","Brighton & Hove Albion","Burnley","Fulham","West Bromwich Albion","Sheffield United"],
"2023":["Manchester City","Arsenal","Liverpool","Aston Villa","Tottenham Hotspur","Chelsea","Newcastle United","Manchester United","West Ham United","Crystal Palace","Brighton & Hove Albion","AFC Bournemouth","Fulham","Wolverhampton Wanderers","Everton","Brentford","Nottingham Forest","Luton Town","Burnley","Sheffield United"],
"2024":["Liverpool","Arsenal","Manchester City","Chelsea","Newcastle United","Aston Villa","Nottingham Forest","Brighton & Hove Albion","AFC Bournemouth","Brentford","Fulham","Crystal Palace","Everton","West Ham United","Manchester United","Wolverhampton Wanderers","Tottenham Hotspur","Leicester City","Ipswich Town","Southampton"]}
counts = Counter(team for table in TABLES.values() for team in table)
names = dict(zip(sorted(counts), """Bournemouth|Arsenal|Aston Villa|Birmingham City|Blackburn Rovers|Blackpool|Bolton|Bradford City|Brentford|Brighton|Burnley|Charlton|Chelsea|Coventry City|Crystal Palace|Derby County|Everton|Fulham|Ipswich Town|Leeds United|Leicester City|Liverpool|Luton Town|Man City|Man United|Middlesbrough|Newcastle|Norwich City|Nottm Forest|Portsmouth|QPR|Sheff Utd|Sheff Wed|Southampton|Stoke City|Sunderland|Swansea City|Spurs|Watford|West Brom|West Ham|Wigan|Wimbledon|Wolves""".split('|')))
NAVY, PANEL, WHITE, LIME, MUTED, PINK = '#0a1126','#192544','#f5f8ff','#ccff54','#aabada','#ff8192'
kits = {}
for colours, teams in [
    ('e52743 ffffff','Arsenal|Man United|Liverpool|Charlton|Middlesbrough'),
    ('2362ef ffffff','Chelsea|Everton|Leicester City|Birmingham City|Ipswich Town|Portsmouth|Wigan'),
    ('ffffff 192544','Spurs|Fulham|Swansea City|Leeds United|Bolton|Derby County'),
    ('841e40 84d7fb','West Ham|Aston Villa|Burnley'),
    ('ffffff 151822','Newcastle'),
    ('ef3148 ffffff','Brentford|Sheff Utd|Southampton|Stoke City|Sunderland'),
    ('ef3148 151822','Bournemouth'),
    ('2973ee ffffff','Blackburn Rovers|Brighton|QPR|Sheff Wed'),
    ('193464 ffffff','West Brom|Wimbledon'),
    ('ffd73d 171922','Wolves|Watford'),
    ('90d5ff ffffff','Man City|Coventry City'),
    ('ff7628 ffffff','Blackpool|Luton Town'),
    ('ffde32 18875c','Norwich City'), ('204bc8 e52743','Crystal Palace'),
    ('8b243e fcb042','Bradford City'), ('e52743 ffffff','Nottm Forest')
]:
    for team in teams.split('|'):
        kits[team] = ['#'+colour for colour in colours.split()]
stripes = 'Newcastle|Brentford|Sheff Utd|Southampton|Stoke City|Sunderland|Bournemouth|Brighton|Sheff Wed|West Brom|Crystal Palace|Bradford City'.split('|')


import unicodedata
# Premier League award archives through 2024/25, premierleague.com/en/news/
# 1206108, 4314799, 3489644, 1206143, 2469110, 1206130
records = {"Golden Boot":[[1992,"Teddy Sheringham",22],[1993,"Andrew Cole",34],[1994,"Alan Shearer",34],[1995,"Alan Shearer",31],[1996,"Alan Shearer",25],[1997,"Dion Dublin",18],[1997,"Michael Owen",18],[1997,"Chris Sutton",18],[1998,"Michael Owen",18],[1998,"Dwight Yorke",18],[1998,"Jimmy Floyd Hasselbaink",18],[1999,"Kevin Phillips",30],[2000,"Jimmy Floyd Hasselbaink",23],[2001,"Thierry Henry",24],[2002,"Ruud van Nistelrooy",25],[2003,"Thierry Henry",30],[2004,"Thierry Henry",25],[2005,"Thierry Henry",27],[2006,"Didier Drogba",20],[2007,"Cristiano Ronaldo",31],[2008,"Nicolas Anelka",19],[2009,"Didier Drogba",29],[2010,"Carlos Tevez",20],[2010,"Dimitar Berbatov",20],[2011,"Robin van Persie",30],[2012,"Robin van Persie",26],[2013,"Luis Suarez",31],[2014,"Sergio Aguero",26],[2015,"Harry Kane",25],[2016,"Harry Kane",29],[2017,"Mohamed Salah",32],[2018,"Pierre-Emerick Aubameyang",22],[2018,"Sadio Mane",22],[2018,"Mohamed Salah",22],[2019,"Jamie Vardy",23],[2020,"Harry Kane",23],[2021,"Mohamed Salah",23],[2021,"Son Heung-min",23],[2022,"Erling Haaland",36],[2023,"Erling Haaland",27],[2024,"Mohamed Salah",29]],
"Player of the Season":[[1994,"Alan Shearer",0],[1995,"Peter Schmeichel",0],[1996,"Juninho",0],[1997,"Michael Owen",0],[1998,"Dwight Yorke",0],[1999,"Kevin Phillips",0],[2000,"Patrick Vieira",0],[2001,"Freddie Ljungberg",0],[2002,"Ruud van Nistelrooy",0],[2003,"Thierry Henry",0],[2004,"Frank Lampard",0],[2005,"Thierry Henry",0],[2006,"Cristiano Ronaldo",0],[2007,"Cristiano Ronaldo",0],[2008,"Nemanja Vidic",0],[2009,"Wayne Rooney",0],[2010,"Nemanja Vidic",0],[2011,"Vincent Kompany",0],[2012,"Gareth Bale",0],[2013,"Luis Suarez",0],[2014,"Eden Hazard",0],[2015,"Jamie Vardy",0],[2016,"N'Golo Kante",0],[2017,"Mohamed Salah",0],[2018,"Virgil van Dijk",0],[2019,"Kevin De Bruyne",0],[2020,"Ruben Dias",0],[2021,"Kevin De Bruyne",0],[2022,"Erling Haaland",0],[2023,"Phil Foden",0],[2024,"Mohamed Salah",0]],
"Manager of the Season":[[1993,"Alex Ferguson",0],[1994,"Kenny Dalglish",0],[1995,"Alex Ferguson",0],[1996,"Alex Ferguson",0],[1997,"Arsene Wenger",0],[1998,"Alex Ferguson",0],[1999,"Alex Ferguson",0],[2000,"George Burley",0],[2001,"Arsene Wenger",0],[2002,"Alex Ferguson",0],[2003,"Arsene Wenger",0],[2004,"Jose Mourinho",0],[2005,"Jose Mourinho",0],[2006,"Alex Ferguson",0],[2007,"Alex Ferguson",0],[2008,"Alex Ferguson",0],[2009,"Harry Redknapp",0],[2010,"Alex Ferguson",0],[2011,"Alan Pardew",0],[2012,"Alex Ferguson",0],[2013,"Tony Pulis",0],[2014,"Jose Mourinho",0],[2015,"Claudio Ranieri",0],[2016,"Antonio Conte",0],[2017,"Pep Guardiola",0],[2018,"Pep Guardiola",0],[2019,"Jurgen Klopp",0],[2020,"Pep Guardiola",0],[2021,"Jurgen Klopp",0],[2022,"Pep Guardiola",0],[2023,"Pep Guardiola",0],[2024,"Arne Slot",0]],
"Playmaker":[[2017,"Kevin De Bruyne",16],[2018,"Eden Hazard",15],[2019,"Kevin De Bruyne",20],[2020,"Harry Kane",14],[2021,"Mohamed Salah",13],[2022,"Kevin De Bruyne",16],[2023,"Ollie Watkins",13],[2024,"Mohamed Salah",18]],
"Young Player of the Season":[[2019,"Trent Alexander-Arnold",0],[2020,"Phil Foden",0],[2021,"Phil Foden",0],[2022,"Erling Haaland",0],[2023,"Cole Palmer",0],[2024,"Ryan Gravenberch",0]],
"Golden Glove":[[2004,"Petr Cech",24],[2005,"Pepe Reina",20],[2006,"Pepe Reina",19],[2007,"Pepe Reina",18],[2008,"Edwin van der Sar",21],[2009,"Petr Cech",17],[2010,"Joe Hart",18],[2011,"Joe Hart",17],[2012,"Joe Hart",18],[2013,"Petr Cech",16],[2013,"Wojciech Szczesny",16],[2014,"Joe Hart",14],[2015,"Petr Cech",16],[2016,"Thibaut Courtois",16],[2017,"David De Gea",18],[2018,"Alisson",21],[2019,"Ederson",16],[2020,"Ederson",19],[2021,"Alisson",20],[2021,"Ederson",20],[2022,"David De Gea",17],[2023,"David Raya",16],[2024,"David Raya",13],[2024,"Matz Sels",13]]}

def clean(s):
    return ''.join(ch for ch in unicodedata.normalize('NFKD',s.casefold().translate(str.maketrans({'ø':'o','ł':'l','đ':'d','ð':'d','æ':'ae'}))) if ch.isalnum())


freq = Counter(n for rows in records.values() for _,n,_ in rows)
freq.update(counts)
aliases = {clean(n):n for n in freq}
for n in freq:
    if n in names:
        aliases[clean(names[n])] = n
        if n.split()[0] not in ('Manchester','Sheffield') and n.split()[-1] in ('City','United','Town','Rovers','County','Wanderers'):
            aliases.setdefault(clean(n.split()[0]),n)
    else:
        aliases[clean(n.split()[-1])] = n
        aliases[clean(n.partition(' ')[2] or n)] = n
for person,variants in {
    'Erling Haaland':'haland|erling haland|erling braut haaland|erling braut haland',
    'Jurgen Klopp':'juergen klopp|kloppo','Jose Mourinho':'the special one',
    'Sergio Aguero':'kun aguero|sergio kun aguero',
    'Alex Ferguson':'sir alex ferguson|fergie|saf|sir alex',
    'Kenny Dalglish':'sir kenny dalglish', 'Andrew Cole':'andy cole',
    'Kevin De Bruyne':'kdb', 'Virgil van Dijk':'vvd','Cristiano Ronaldo':'cr7',
    'Son Heung-min':'son|heung min son|sonny','Mohamed Salah':'mo salah|mohammed salah',
    'Alisson':'alisson becker','Ederson':'ederson moraes',
    'Trent Alexander-Arnold':'taa|trent','Robin van Persie':'rvp','Pep Guardiola':'pep',
    'Juninho':'juninho paulista','Freddie Ljungberg':'fredrik ljungberg',
    'Manchester United':'man utd|manchester utd|man u|mufc','Manchester City':'mcfc',
    'Nottingham Forest':'forest|notts forest','Aston Villa':'villa',
    'Tottenham Hotspur':'tottenham','Brighton & Hove Albion':'brighton and hove albion',
    'Sheffield United':'sheffield utd|sheff united','West Bromwich Albion':'wba',
    'Newcastle United':'newcastle utd','West Ham United':'west ham utd',
    'Crystal Palace':'palace','Wolverhampton Wanderers':'wolves'
}.items():
    for v in variants.split('|'):
        aliases[clean(v)] = person


def season(y):
    return f'{y}/{str(y+1)[-2:]}'


import json, zlib, base64
from pathlib import Path

# Derived facts from https://github.com/ethankaufman/PL-History-Dashboard
# data/player_matches.csv, 1992/93 to 2025/26. Joined by player ID.
# Compressed JSON keeps the quiz portable and offline.
bank = json.loads(zlib.decompress(base64.b64decode("""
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
05c4ycsQZ28i0Jvq86blPXkP0Jr/7f8DGUaekw==
""")))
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

freq=Counter(clean(n) for group in bank.values() for q in group for n in q[3])
aliases.update({'cesc':'Cesc Fabregas','jfh':'Jimmy Floyd Hasselbaink','auba':'Pierre-Emerick Aubameyang',
                'stevieg':'Steven Gerrard','kepa':'Kepa Arrizabalaga','mattletissier':'Matthew Le Tissier',
                'geremi':'Geremi Sorele Nijtap Fotso','park':'Park Ji-Sung','jisungpark':'Park Ji-Sung','chicharito':'Javier Hernandez','chicharitohernandez':'Javier Hernandez',
                'ki':'Ki Sung-Yueng','sungyuengki':'Ki Sung-Yueng','rubenloftuscheek':'Ruben Loftus-Cheek','gazza':'Paul Gascoigne',
                'dele':'Dele Alli','danielwelbeck':'Danny Welbeck','emimartinez':'Emiliano Martínez',
                'jimmyhasselbaink':'Jimmy Floyd Hasselbaink'})


def match(s, answers):
    key=clean(s)
    if not key:
        return None
    # Some players are stored under two names, so resolve both sides.
    person=clean(aliases.get(key,key))
    for n in answers:
        if key==clean(n):
            return n
    found=[]
    for n in answers:
        if n in names:
            if n==aliases.get(key) or (key.endswith('fc') and n==aliases.get(key[:-2])):
                return n
        elif person==clean(aliases.get(clean(n),n)) or any(key==clean(''.join(n.split()[i:])) for i in range(1,len(n.split()))):
            found.append(n)
    # A surname can fit several answers. Award the one worth most.
    return max(found,key=points,default=None)


def points(n):
    count=freq[clean(n)]
    return next(value for cutoff,value in [(1,80),(3,70),(6,60),(10,50),(16,40),(25,30),(40,20),(9999,10)] if count<=cutoff)


history_file=Path(__file__).with_name('.away_days_history.json')
try:
    history=json.loads(history_file.read_text())
    if not isinstance(history,list) or not all(isinstance(h,str) for h in history):
        history=[]
except (OSError,ValueError):
    history=[]


def identity(q):
    return q[1]+' '+q[2]


def questions(pairs_only=False):
    # Draw unseen clues first. Once a pool is exhausted, recycle its oldest clues.
    other=random.sample(['Club legends','Finishers','Playmakers','Opposition','Hat-tricks',
                         'Season scorers','Century club','Career records','Career paths',
                         'Journeymen','Awards','Tables'],2)
    pairs='Played for both'
    groups=[pairs]*5 if pairs_only else [pairs,pairs,random.choice([pairs,'Scored for both']),*other]
    out=[]
    used=set()
    teams=set()
    rank={k:i for i,k in enumerate(history)}
    for group in groups:
        def clubs(q):
            if group not in (pairs,'Scored for both'):
                return set()
            return set(q[1].split(' for ',1)[1].rstrip('?').split(' and '))
        pool=[q for q in bank[group] if q[1].split(' for ')[-1] not in used]
        oldest=min(rank.get(identity(q),-1) for q in pool)
        choices=[q for q in pool if rank.get(identity(q),-1)==oldest]
        diverse=[q for q in choices if not clubs(q)&teams]
        options=diverse or choices
        q=random.choices(options,weights=[min(len(x[3]),25) for x in options])[0]
        out.append(q)
        used.add(q[1].split(' for ')[-1])
        teams.update(clubs(q))
    # Keep the oldest pair first when a mixed match spans two cycles.
    pair_order=[q for q in out if q[0]==pairs]
    random.shuffle(out)
    return [pair_order.pop() if q[0]==pairs else q for q in out]


def remember(q):
    key=identity(q)
    if key in history:
        history.remove(key)
    history.append(key)
    try:
        history_file.write_text(json.dumps(history))
    except OSError:
        pass  # A read-only folder still permits in-session rotation.


from math import cos, sin, pi

INK, CARD, PAPER = '#160f38', '#302360', '#fffaf2'
CITRON, AQUA, ROSE, GOLD = '#e2ff48','#55f5df','#ff779d','#ffcc55'
VIOLET, SOFT = '#6240ea','#cbc2f2'


import shutil
import subprocess
import sys
import tempfile
import wave

# Original Sound effects. Mono 16 kHz, square-root companded for a small offline file.
SAMPLES = {
    "whistle": """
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
j4n3/73i/afofy54Xn8N3//nz38DbK8wug==
""",
    "crowd": """
eNosu3eT4li+sPmNNmI3YmPj3pnp6S6XFu+EQMhLgPAkpKmqNlXpIPFODgkZvE/Slu3pO/O+N97738ZG7OfZQ98lMjIDEnN0zs88
j3T49dc/b7/99t+/we2XP//+953//yFw+/Dbr799+PAL+PvbL3/e//DLz7/89uvP4IGft7/Awz///Ov2v7+Ad9j++e/n/gxeBp74
5zM//PLnf37+Bfx8+PAruAP+Ce789hu4//HDrx8/fvz15/fvf/7w4f279x8vLs4/gp+3J8cn786vrq8L15dX7/LgdvruqlC4Ao+c
n+Ryp+8vfgP3Ly8v3x4fn7599/GycPX27OxncO/dxa8ff74qXx/n3hau3+VOLouF96enJ2cXN8WLD6cXZ9lC5SiZLoito5Ob4mmC
ZjOZ1EWlrXabxfPjTCzM0lyh0Ww1a9XK1XEmk8+9LxVPj36uVK+PYuFotlgp3bRkuX6aikbCsfxNIX9SbrVKmaNqvfI2xkQz74qn
6XyFF+pnyUQ6V6g2S1E6wh3Vqk2xUy4UsvFYslCvlYrnMSZ+nM22unzjMpPkoulKvdFpXp/nokwkd1Wotvh2o9WsNttFFiUplEi1
ZFXTVaGai+AoGcnW6+fn7a7MN66SLMulTk7fVVvtcoxm4z832q1GW+BrR2GKjuZOE6nreqvTKR+lTmutm2Sq2OarGRLFqXCm0evr
isRfMSjBxmIsm6i26zXR6GvtNEtiIZSpdMFN6pRy4NhzF9lU/jhfqlwfH5XarVI+Hk28rbdqhVz+HUczsbIoS2KnXkpRSCh8VFN1
hX8fj8WTiWTqvNUuHafS5U7942n+7CSbSWQrgtRIMjSbbXdqfE9pfWSQIBYtiWKrIwr1OEkeSeJbBsXjhRbP81JPlTI4zqSKhbNK
o3IM1il8KStdqV4qJlguStBvBalVyHzkVakYJtl85TIeSRcFhS9mTgoX2Wgk3ZSFcorCMII7KnYU0zSUWprF2dRRJpE7z0cpmrsR
ZaEjqT3xnAwiVPL0Xe6y3jVMrZamggjK/MJLktxtxsD0c4lEjh+M+1KlkAazT6EYe97kBb5VvrjKJU+KF8XrdDScrYpitdKopZMd
Ta3EGAKBsXhNVlRF6Smdy1SUDAUxguA6/ZGpdIVjCqOiHBt+y8tCvXx9FKXCuSbfFtQeX8wnUwwSIkicfs/3+pOx2rgpZCgEwTCU
utGGAx0Mk0/jXjcUQPBYRx9M5wP+HUfRiauLOAVeF64puiLL7Twb+a1Ze5dLx7lYvlwp3DQbOS5RFPjSRY1vVPIMhhLho7qs9Ye9
SjoeI2EkyUuN/HFdElu10ilHMjGOY+loRTYng26eQENIMMRcyYPpbCzGcZRiMJym893xfKxXcmk65PPh6Yaoau04ycTz8nDUF464
WIpDfR6IFibL5UipMWAa2Hy1IxTYEBp9K5ijQSfKHLdr6WiyfB4hCDp8Jihi5aLEt7MMeyWJTVFp0DAUpJOpX+SepumaeBoOZz4m
aZKmw5FMTe4PBqZyGaaDbidEZHnNNDVV7xu9Vhr1uFwemDzrDhZ3y75YomF/kEg2xWosnC7lY8lkutQ1BzpfyUdZOuiBca6tDcfj
cV/MMQGvB47eNDogvTInvDEeG53rDBP0Ou1ukh8M+4Y2nI71Gum2OCCEztfbvel80u+JN0c0QiaOU2QAxtn4Ufaio40mI6WciV9+
jGJwYDtvRKbVNeebzURtxGjE7XBBCBa+lkeL+czs8u/YUACGA3RZHQyHo5ES8bn9KMmwkbpuDiYTvVW7CmMBnxtiil1VkRo1MEX8
EYnHTjOps0YTlKPM9dtMGI9UwTSMBr32JQP7fL5glB9MBnq308oQ4ANC0aokdURjMlETQTAEmK12R+vb9VQ7hmxWh8tL1fvT6WRo
qJ0E4vag0Q6YqPpVhKJZLlmT2uVMqtkzdLkaI0C6ZirlWLJZT1LscVUED3dOMyfnNxGwbsEA+WtvulyNhXSMwsPx5AXI6kwqQud7
4KNjAT/KpehgMG/OF5O+kMJDGOLz0yXNUHo9RXibbcntYzDtHjhcN8H0dLIsjhFUOF3tdKrlrtGrcRQWCDLcuTGbqTHEC6EZXjYM
RWjwretyh/8YDnm9QToVjzVHq9VITKBBLFEqXlyWeSEehGCCS1WG69VyYVbihN/lcAWiF+V6qzcwpPJpozccaHXa5/L40DATzcmj
6djkY+GS3IzgIQRlKz0QCkou5HZBVGswGpggm3KIx+UOcNVapakMhxr/S/qqehYlUQSlYqWmYC6WRi2GBSDIH+J4Y2BqvS5YEtgf
opI1xVAVrfsOh7yh9mwx4EHzIVAimknEP/CKPtAbmaPae9Trw1NVfXE7byN2m9vjDZSGi4eH1cyosiGv0+EKEnRFkVrd0WQ80DtJ
CoHBccYLvDYaK2kUpViG5q472vx2OR9mrD+9tPoxJm3cPT1uJlU6TIUwAvN7kLeSUBMMvcGi1KVigqIiNK+jIQjG2NPGGRNtDKa9
q1Jv1L8JOh0+Kt+sV7rDxUSrguFBQTyvjED0qCXa7/IEca7WA3XC1FqFPA5BeOrqmkHJAgiwoXxEIkGUYM4k0I2km2SEieXK51GK
jBYbvDqa9lIEgtDh2GVVUBShkmDjx4V0JHZ0dtroanKaIgginL0W9MFAPSeCQTx+3QQv67c4hg4FaY4l6KI+Xy1GepuGXG4oFP4o
yIrYlAwwM8XrX2OI0+oKYHSiM57N1pv1XA3svHxjCZb7k9l8NlVoj8XqZpXRZDKf9zu13yJ+q9VqD2bb0uj+67fnucS4917vHNj9
eXO6fljr+cRNqx2H3IFoxxgMR/plwL772kpon74/roedZNB+eOgJou1hfzgaDCZTI4+4LHYf0QPx946iMt1ePYxHC3wrm81l2RBG
H39IvpP744Ha4BAPRKTqfEfWFBDZYvO8epbiMBRPAoppVZJRhgwXZW0wHMhnV81O2mt1wFRGnc/NRBCLNSRRGw3lPEOSaNDv8SDJ
tmTM7+/m84nEuHZ+fOMpzu4eNuMSBrndfvzMnC7mQ12unYZ91kNnAA0S0u3zZjoeKymGZrCAH0YJ7iwZThXF0WK9HKhliomxOKia
EAz5mUZ/8+X757uFFPLYDm02lw8KEBl1/enz40wFZScVdFoObV7wTPZGf/iP//nHPR907O3tH7ogojN//Pp1JSBWqy+rqY1au34R
DkIB8rQ3ng0bqezNdQQnw8kbQWgUj2IsHYnkRK1viIWLywtJqXMgvqPRaDzKYFi20xvNFsu5dkwGYchldwZqo9lQLL5tSrJiDE3l
GvU4HRBbbZ0TeK0/Wy77An+Be5wQDiKs3TP5dDadyryrbsNLbzB+tw+JViRVbpV5WaxGMQSPxiLxTn9stKqVdzGSpAHrVURFbInt
82Q0eXNdrJVSINdDpZ4m1wqlwrtkptaoSlo9TKUlvddOxSJUEMIJNN5RVZAji5leg1785Ud7WN18fn6YK2KRDfkRDN/WD7auj0fC
GccwcUFVxHIsnOP1vtbCD98cIifVpjJ5eFoPS0Gb3RcMhlhxfns7NYVICCFp2O1FT2TDBGE96xdiDAa7nV6E7YxvH5+WPdbnOtzb
syLlXn/16duXW5NnIdvOzoETzMrqYTNsJfIdoRajwA1wFUnHpfF0oGQIggTgURel3tCUrqjwEemyOHB+OJuvN1NdyNNey6HFiea6
4yWoNGIcIxiKqxbPS01J4dM0HcsnKYIJh8NcoTt5/uNZCtlevNhzsTyAtvF0uZ6px4TTbre5PJQ626zU4/SV3D0lcS4Ti5yphiwr
NQ7Do6kEScDByKUxv1sYfGBnzx9tzR+e5scIRJeqxZArWB0t5/olE0Ixv+3QX53czrTB3ZfPi4Tlb//n//XSdzx4/I8/voDobqMu
p8fnczr9p4PZbDofd/OxWpePwk4nHC3fJMuaOZyvRgn7q1cHTtp4+v71y12PsO3uHDohMlVq95b3t/PJsN+NQdbdN/su/Ko33Tw9
P4xToLM43H6qqevmZCSXb1Ko1+6JioDfZkOpVrnJ0iG/1xcgmGRnuFiOGizig8iLbrde7iiq2DjmEimOK8m9Onf2kcNDRwBeY37Q
xLXJWD5qA7bPQG6bxRckG7PP3x5BGWc5AhyHGyKr3fVycrvUEu5di4dsqebk9vOnxbn71V9/2PGEaPnh99//+P1Oex+FbbuvX/64
A2dkkIHfvn6+lf27L97YETraGkzG2kWYYo54pafy8ngiMpDbAWqZG7sx19/++Y8vtzJ18HLbSWgucioO109fPn9aSYTPe/Dq5T4c
yZV7w+XT/bBJQ94AHqkIHbE30KJ+D4SGsGitN1rerobCUZRjMM+hE89V36Xr4+V03G+RXog9ioY/SGLppq3qnQQTJkIETRGxZlfp
jcZGO4r4oQDbVDrXjWuSONNBEk0Gl4gfDvqReCHDRQiQCtP1cjafFNyHDqfNy5lj+W222hSk4XJwjMOBEOSnhfndbTcUOpY6P9eq
JGjoQaoxe1ip5TRIIJDj82ErFrDtO0JH2uYTKJwC67E6fQgQgnYrxp4Jpi5qk+ls2ivhLtt2rSt8hox1x32+1uma436dC0dYAvZ4
vT76qi0qk6evT5NiCEyj3W6x+S8Hs/XtRO8Anp2aJwQMODNAkATO8stv//wyzqMM6XEeHti8UXm8uN1MdEWocgSVyQDuRphwRl9v
JuIp5Xd7sSsdUJ9mKlVw5LDX6QowjeHm6XE1UI49O6/2XPQp35/NBoPlenDDBEFJK/MVwrZzCF+O15u79VCo1ZWhXgzs/e3fXsLi
/G6ti+Zwtl4opHvnp10PJc8X/XKkMNrcjgtem9NDtaVaGvEyMgCKoZhD7BZngKpOHh/XUznH4nQ2i9gPbEgVNMTxeLJZ9/Kkz+kC
UMuw0cx115CL2bJ59/XT9Nr75q9/e+OiL7uj209fPj0sexxk2/373/eh48FiNhitnp4m71FfKBFnadRttTs94f7z779/fxrXcD/s
s7/58ZU9Pnn8+o8/Pk9THjdKefdevnJ3Np8fhtWcZCgnqB/C3jc79VrXMORLFvaHxW4ag4NUHAjyoA84jH5rzIdxtws5khQhE/Ci
LE2GK+PVpN+JRi6FdpIFtElVxGr6Qp4sp2IMR0IIFju5bnbVVvV9GPEHQjl9sVnPjDIFuayH3kR/MewcHQOLVLMkAhMRlqLjFQWQ
/NhsAvxweAMYV6m9P64bi/VqPlITsMNiscOxak2dLcf6aKQe04kcCwq2Bw0fVTr6SCvHYsdtY7aaD+uo12Pf2XGSVUXvLz9/f172
C/DBy5d7bqYj813Q01bjNu5FohzqD0YqSl+XxF7f5OMocKEQkZF7jXwidqOOgJk2MxQdiVIBGANxh1GFwebx80Y5oQO+QPi4coR6
PGhaNEAkrAeNOIUjrv1DH3spL56en+4nZ5D10Gp3+HPD1e1qsVxOshYwCi+GU8XB5vPXT7MKaA4HB95Tc2DoRi8D8CF9zYsVBqXS
QGP1CoPHRVUBBoAyZx9JP5Izl/OBrhtqMXj4Zg86laWurvL5fFsBM0nZXbGuWuGiMY7Bg0j0RpwAd9GO0te/st7DfWdYGS9XQ7F0
XUwSCMa9BV46AFGbcu28fH3o5gaP375/e5obOfebH18eekLHw8dv355HCch2YAtEErGs3Ffb9Xq9cnpaF+Uuf0YAh2XanZI0mo95
3GmHqGxNNMajviaXGBz1w9Fm8/qq1JarqTCKRtuq0r4utqrH1RZo629ZjovSOIoFYSyvjfrmdDk1WkkOdx/u20LVblcfDnqtYtuY
AiHy+3wupz/S6Jli9lhcPG00DvG5nTYX2RCrR+e99cNSzpd5Poc4LVZ/cTAFkmbWKL8HTnauQz5aApRXaWsyyDmLLVTT5nd3q62X
Hgf2X77ag6L1PujO90s1zURo2IN0bjcytLvvr2jycbg8mE10STXVtO/w0BUK+WGisfryaQXgdyKEDl789HLXhcT15//8r389arT9
zYsfftxDzkVz+vl//o/Pw1Ycd7/+6bXVA6OJ3hJ0vfvbqRQBROh0en3IkTFbzIxWdntGgCFxFI1UZFXVQNJVkywT4RgUYWqyqk9X
/aQfFAcEoyO5Sk1Q+wNjMF/NlIhr99WO1UvJy7vbzeP9IIf7nZa9PQde0Wer27vNvL91soD19a6LOhf7q8eH2+VYPQ067JY3O06a
B4oEDsUs4ZB9f88WLPbny4lylsxGMbIgd8V2taMb3fpvaQoC9QvhWvoQGMB8KHf4IumxOf1+L8wpi4fnx7lI+mBymxXM2ySBhWu9
P1keEEYMctgs+4fu6Ojp09Nm2Clfse43P72xBX7rr5+eb0c9RdPFLAWDKbEB60hKw9vH58+fNoMmad95+eK1PRR5150/Pm/MOpg3
Up0t5uZVwLILmg5oRaCAy+1WFFQrOgQFqHiu2mlVBc0wJMCYsYtfCJcn2gOm0Gx0pUzQA6YduTHByMaL9ZRHbA5AIMHKYLVZjyq0
32qDk83e/PHz3YCzvvjp1RtLbH47HY7nq/VM+xmDYSIWowj2OE+CyEqYt3eLUV+54E6auYDDw9QK0UgqQwfwyuj++Xktc6jXZnHA
IZ+X6t5++vx02y8zsN/n8nMdXb1EnG6yrg0ATqnFGMeF87wqJREogIavOs3rRORIMIfDfq+xPRWJMUnAzVelo9SNMr9baecZ3L67
50Sz3W3XWwx1tadewTs//HTg9gWL86fv3x/GNxR73ZVYr8fn93kCHL/VSuDR0nU8xeE4iocpJIClgA0PpbKyvFsoUb91Z9cGUecN
Se00VECnY7nWaTWv0a0MAmzg+OnmdjmQW/VaPeaxHNq9RKKsLe5vjesP3fGoe035HA6X2wf56E5/ugGcLl2epjCnzQ5MuKpN5rPZ
xKhGYvmrIwLy+DxuHymvHu5uAeS0GJ8VeA4cQNjm/NOX57tJK4p4PQ4Hcil18my4ofDlhtbv8e12PY95PR4fjMdbxnQD5EztFON0
0ANix09Gr3uT9d3dUj/CSQY+eH2IXfP6bLOemEqD8XnQCMcd8T25fpy6EPvaeyKIZ5sljqLIeLP6rj1Yzko+q9UbkSbgjWcDOQ5Z
DyyuQAiLncuj2XJ9BxA56T3c2bV7qU5PlYwlyDCDPyaBVvqRUABGY219NN/crWYDgbG9/MlGsGTK2NxNe82LeLwmtZMoQtA0gh93
DFPMRdKSKSVIlqNCnNTrqZ1TLpwRzZGR9Xt8ADHDTHG4mo+nE70QprGAywnjIchDarfPz49gfALr3t/bP3AgcXl6+7BZGEkgNCH6
pKvJzbNwJJPNHL87yqavJL0PCkqWRSA/Equ3RHO1masAkVxuJJqMoYFIFVgvQKF+Htp/vW/3JYXe7P7T5/thhfE7wLqAeSuAijNZ
LIbdUiySF6VjNhJjsa0xZ9XheDobG2I2YHcg6aasyPUYzZyIinCZTF8mQIEnYg1g2Uqz3X5HgyliLzpyT6kmWCZZkyWR55BQ5Foy
BgMpzdDsB0VrJ6OU325xEac9EN13D7f9HBirHbQFOC2P1nebmWnoDcppsXlCXK2ZAZrY6k1W6zEfCWEEey4B6woEmSLPC4LUrcWj
teFyqad8e3//0YK155//+P1hJJ9SoK0dOtweiG5NHr58fZqWQk6bw0ekThMk0+5PQHmf6seww+ZCYqWOOpgtDSBneBAk6I2itS4r
lTiOczfd4Xggv8/nOBa229zosTL//PvT6CTodjndgfBNvc0LtZKk6mqJhn0BjMk2jeliPjaH/TpoT06r1YGc9CbT4XAyluKoD6zf
Ea8ag9li3KE9dpcPTUmgRkzUIxTyoQVjZLQjiOvQjsmrx6e7SfcqDO3v7Fs92LG+fPz69WGmN2nn/v6hxeGFqZox3zw83K3HSr2S
De798NcXrrQ6nN9/+Xw/rWIep9vjcnjwa204MPujyWzUq7IEhgD9YM7qgCKqg9WyXyZhKEQxmaY+1i7DJEniWKSj66qqSu1qHpAd
wjbMyWzQjgYh2Gu3Q/np05cvG+MminmsFieWiEfPe5PFfNJXAUzKnGvnxct9N9ff3G1Ano7Um7Bv5+8/vDgMdtZf//nPL3MpAiMM
AbtdLog6qt3EUSQ5/eN/fu0Ttjev9x14UZneAa6SLynP4YEjFC8Ig/m0V6sLiiyAAu6B8HijP59pH1iWjZx2pCYDeSCyZAK/ryaT
cRolk5dNoZlkUsp8MZKyqNdldYSOt+QrgfFp3S7wh1AI0CsTS11UpV7nfaqsqELrigu6PHTxXaFjjM1G/KgldnU57vfiN6qpCye4
b3uivCD1Z1P1jEAAtU3Wi24kGMSZaDyKw3400+kNZyBIm5jb7kLCdbl2nKJR4mz0/PXLvQ644e9/fWGju4vnb18elmNDvsKdOy9f
7furs7v7+2kzjKHMjSImg0AOw28lzejxzUoq0TBGvWMKjxREtcaG/JAfxjLqeDpUJFlWVJ3PpGMsfLBjDWTUyWIN3letgkVkyRBO
R0JeJAEEaTXrZdFQOJ2ggXVSud4UFJZMlEE8Pixa4DUAttPuVQT1u+x2d+hnY/nw6Wk9PIXsVqvNgyQlTfqQbfWX60X/OAAWLUic
DaZKguSEwdCUq5kjUeswrr09W+D9eDXTq8e/1OTRYlwH+LrrwDrz9WJqNI6vOopygXusVle0p4vFWCQljlfLoVKNUSRNIaDZuKOD
5398X7coDAtAf6otgKLlTOYCAAOdoffdAeBOtX2ceHuTQv0Ic1QSQJR2u9IphaJoIIBmNL1+Jk4WU7NBuu3OYOzdW46KAKF+BsZZ
Qqy7+zZfMES/BWz46evTvB207u8d+DO8bsiVG2Vxv5konOdgx+LxhhLC7PF+YRToEHGuaGIzhbocwWvN7BVxGC2O7+6nDdzjdrmJ
lmFo3XaKjmWr4nA+H3cjbrvdR3LpuiJ1Mhh1o84elp2A1eELsTdd3VBkTZcrxzEyiMTFfi8VcMP52d2wGYvFSJCXvkh3Cphu2KQ8
Lg+ak3qgwqVCPj9RAQVuJCZxgi0aQzmKQC5PaGto7So/Xt1ulsZR0OmGA5DXH0CiDX359PluNu732hnv3s7Ogc2NC+uv//j2tKyD
mX7900sLJU1XE1MVVU0Vq7EQjFAX6niihkEJeiu2zxPRcDR1WqwDnn2cdeBXf/vrC2dqfP/4tFSK16LW18uUx3LgwPMnN+JgLKdp
NpkvtfWBdJaqKGo7TWOgT5F1VVfagqbWUqWu2i2yIZ/HT0vjPlgxHCUvpf5iOVOPGb/LdrBv8aYAo33641/fhsDJX++4iMhRx5wM
9Uryba1TijAkSiTq2mg+PMOCCEHhBI4nlfn97WQ4lpOoA3BeIBhk6uZkvpiOAbeHgZi5kEScKc0eN8PWUTTo8iIBhEz1ZvPlYqQB
oHO6HE44qUwWM7PZ1nsXBEJEc63GaZiMHPVXi1GL9ByCgWFHsgJKx3QslN/VFFXm464DC3xc5gHHbLqYy2H3hpAgmtCmswWQEkDD
Pq49GGrScZyBPW4kJw3mc5Nvdy6jYYJK5ATpOkqEUDLW2l67qeYY6lLvX/nAR7kC6f7910/PT+tRFUTnoc16CCWrdWH6+PnTp/tJ
5M1f/u3ve1DKuAVMtVrO5ThQFSDeVHu0XOgl1LLjiPYWs95NrmnOpnrY4/L5vS4o3OyNFrPJcDDRuIAXOEmiI9eyBASz4nw9MLRK
OOCHYThUMkajXqdaa3eu4u/Oue1JSUdz8/v/+I/naX17wSVAUkGv05udPj4+PNxPk34viDYs5HUFa4PReDIBsnLK0NE4GQRZFiGw
aEkCfWNUp9mT8xid6pQjJBWJXXR6PaVvds+IoNfupmv1THl8BzpYA6SYyx8VzYEmCc1EyBcg2AteEButbk8uc0y8IjZZkCHkda8/
nPbFZChAXOYZMsZ3hXblhoZpnCxr883trC/VUsnwn7jJ6GCqxrUIHgTTFE7kC1f5ZLHREflOm++amijxYhP3OS0HVoi4Vkebb1/v
Z2rMZ7PanC6YvB6AADX503gkWujpjSjL+u02qKD3x5MpiGIOcXsCxI1YP8nWxXMKYytKb3z/dKsf+fdf/PjGFe+ON8/Pd/0kBrnc
MNfqyq2bQqVysi1X4dpgCiab5xvtWhSDfV5vIFJXBqOh1uZFWc5gsMcDMz3AlULu7AjzQkEyKUymWqNUyGTftoQr0uXw0nzPHG2h
35ASkAWA/dFFQZltNvMuYX2148t1TX2wAiU56bdbbXZ31Fhu7tbzkV4PWV6+PAw2J5uVnkbQtNo3FX2iN0nHwf5hoKh2m7wyXs0H
QpKEfTCWbomqUWdpOvxW1cRWMsziKHvcEOqJaOxaFFq14uXHimzoYjmNQyCjyCNR0cb9djYFHF+oHuVbcjUMu/3goHlFrsmTeV+R
OBCY9GWj3pLb5aNwLPmz1JPKYYS5bsudZruSpEKBEM6UBrOhXKjxeRJnU5lcuXoUT8Q5jss2VY2/Krfb7xPpZhvMUIQKhTCc5Jr6
yJAAuqidI4ai6Ei6XE7gHps30ls/f7qbtAkIiWQSOOTxY7EWsNL8+263UgYVbajXsO0JbSgjGOvHx1uQvicE7PN4ICyRZgjmSput
poY2ns/7aeeLv/20D6UBZK+WQCvVSthvPXQGmXiq0OtrXb7dzCbag7Fe8h/uW0P8dLUwQaDxGTwAw1jiplkF1KHJnRyYxhtFvgFF
AQ0d6fOp1truiSjLcitNBDyeUEaUwDqsx+JVEkC81+UB2cdIi4dHIOM16PDAFaRz+URR0VtHLMFmVQ30lno2ykRruiGRDovFHVVH
Ro3CUsbDP/71x6MUtL7++1/+8tLOmg/f//HtAYAM4vJhJGieeKIkyKI5GTQRu5NQgAdNWsj+rtXPnMhqV1a1ASBYoVzK0EGf2+Xx
A+zJdoF2LW7Xgys/6OpYSe5pPVloH0dD2zM016O758dlv3USCcHA8hxOiJGAX2yeHhb9Oo0iMOQ8tDghzlzePa5MsZI/aXRVocAG
/bDX5ghyzfHm8WENelgzsPfTj68OnKEGaHQPX7483s6MYtDy01//8ve9QGf5+fc/fv+8MbNB+96+xe5wAg+VBFEGcrvZrNe30y7n
d735619+2CNBZf16N1aV/kBJwQ7L3s6uBQ53N1++f3kc3YQpmgi4DvcdjGBMwcukPIUx3HX9LIzRZ7zQUcADZLJtTsb6NWLbt0BZ
bX67nun1BGjbfiQuiG8jdDSTyIKDnPQF1g9R7ztKT2niQK2DWWO+nusXkViureryOxIcIZLke8P1ql/haAwlCBQgT6Q3Hs/mI7Wa
z6eYwLY3gQ4xmYzMnj4w2rEQTqGwC4TZsToamGq7O15OG969N3s2KNYdDgejvswF2dZwtZhqR5hj99DlC6LR9mB1tzbqdWU0VRnb
mzeWYKxizMaaBOBqMWjFKch+sG/HJQCBYwCcBcJ1eODklNHq7uF+mHDv7NhC6YY+6lXCGCfN7u/HNZBO27NkZ73hABjj6nYLwT63
A1g1kQfU2gcDMQyhcJKI4pAXDmFsUR2OtM712cV5KhxONHu6fMklT96lKYxkIwyO0lfa6n4z47PvT2K41+6C0ER3aAjKaLEalfwH
e3Yk3+2PBu1YJFkVFcPgYyEfHAxgWV5UB+Ox0UqzuN8NRTs9rZHJd+d3SwHZ//GFlehOl7cbQL8aaEuRKAnbD60e4lrpj+eL+UhK
MalqNfonJaSBgc1mI7lSbYmd5FaRA7XBejMH8yzlMbfVyfTmM6OEul3IjQEqrlZhccTv87NNY2jUSBitDOdjOeZ3+/HwW9k01TID
B8OnHbFe60iymA95XHC03Z+vpjp/+rbcVoWI59DijRsAXRBfgHmnL+8fHzdaBDC33YNSKM5+NFf3D7MyHgoRF3w7HYICYaCsJl98
21H4VjtDBl1WF9VdP65NucKiKE6SBMaUzSmQ1SKLoAjKJOttscvHcfoSBJbZJrxeGMG5xmA6GQ/UIgl5fAjJRBK1/hhEj1oKhwgm
kj3JpCIYnhTMgSHLvV6vexxw2EFeIY3x3ePD3WqqRj2Hh1arE/1NFut1sb+424wqaADHILcnyMS4aFYY3wJSXMsg9O1OB2g8gJif
vn5+XA1rCGAwikuyiMfpD8tzkKJjRaxEiHAq4jvY952ay9VUE4TmZRZQBARHO6oqd7uAUDE/hKZ5sRAHTTjJj0DiNPPv640M7gPk
5wvLw+l0MJzOhnwc83lAiS8Wwn63l5YB1S8n+jXms7sC9HWHb19GCDLdATFYbSnmbLUanvreAG22k9Xxp3/95z+fu/6dv/+050ai
3fn99rJq+zqKwgEadLJ2lkKQcEtTW2ctTWuyPrvNdzna3IMAM8uIfX/PDke6IGSV0klTbKcoKnrTHQBW9x7uHvpi8uz+6X49VzmQ
b7v7HgbkFCiyiy7j9/rRvDIcD7USAztAUaeaqj6YLdab2aDXSmNe68Eh0DCS+6jMH799B94SsOzuHuzvudLDp69fHsZ1ymt3eqmG
Oe5ecgRx1BVSWOioa47MAgKabKK3uH9cVd1vfnplJcQJyOvHh9u5UecC9v3dfXvofX27I+Lucd0N7u44qIbQEjql4ysB+GcnhblB
mMYAIU+Wd6uRlPTsvnpjDWS1JTjo2cS4wn1uHxa5rmdZjLzQJrN+6yjTFKtRnEw22ie4x+EOJLT15y93Wtjn8rjtDg/IpMXElK6L
oibGUD9WMif9GmK3+th4pjPYnn9qVgsJHIapKrCHOhsEsB+NX6sz0JCA6ePgMAcVIggFMK5R/3AUpvjZ6O677rXbnDgHO3wJY76Y
LcdSNugFHteZLTdLIQHkAZRhb4BMdrTB+vP3T9MKAAa/decAYtOpyIU2uwOOOJOPqIBzH/iSB0spq+dPn542gzIThN2Hh26UOz0/
ymQvhd707v5hMygGbKCDHHqohixrk/tPX54mImV7/Xrf7oHpgiR2J3+ud78TCbotBza7l6n1lMYHcTQdGUb3Js2QRAgjuKJoGEqV
9rr9ZN2YLOdm5132+gx3ba+EJQRzfrsYgcYrvyMgtwukki+ibh1fKaWboBjUWb/D4aMqiiJc0ChxvPVLXlINMRwIYjjFkgEoSNX6
s7uHZX+0GmSDjsOdfYcjqRnDDj99+vK0UkngWrv7BwHl9mE1asQjXMsYKlkgQkyYATzDkUxnDIqlKhTjOOyHmcRZvdJu14VOlmbz
HzM5ZQncqlomHYdWL1U2xgNNlUVZ5EssQG7IH6KP1OFwaKpyKx8lgjCWEXu6zudYlIj9losAjY+19OkahNZZBAdyG48wKOTyxibb
+SxTsM9PXjb5cwLFzoxh74ZBI+JoPjG7fD0RsOzs7LsY8/Hrl0+bwRXmdbp8kMsViNUFbevy0lGYJIBvAPbHkm2x1eoNh9udVniA
SJZPCKA87C8tdXq7Ah0NRrirRuN91G859Ma7w+nt89NCE3+LhFx2mwMiT4HZmka32eq2S8BeCojT5gpQJBkrGfPb1cSQ9ZGZsL34
6cUeaW4eHx/vZi3Wc2BxwFylxXdVo5ch8Whbqpy2jOmky8GgEFN1YDEDk0+SKBoM0O9qpRSXzV22qlku3enPl7NeMY4FvRYbUlA1
WdL7Wuc4dXp+WRfqSdTjQbYne0atMMHcdM4pnzsUy51V5J45Bu2wGfbZ3SGai/+sDXW+nqQzPKDoDuW22OBjY76cG0KvXwtad/ec
REHqDQHCjeSPEQJHYSiUBePtCqXE0Uk2HWMIKlrhJa3Hv6ODMJqUQJUFIZr32pwwk0xljq95qX2ZA32320qCKslWeuOJfoG6bC40
Fi8oy6fN1GxHMYqjHG92bMFMpzd5+PblYT7gachx8PrFa0uwOAQ0ew80vkOCggphCOy0+fOjx+/fn1cK7Tw8tAdOuqqq1FNc/ChF
hxvmdntKkSMQGE0kiS1Ql2rbi0drNclEWMIH+jndHm8eFjKHs2ESQchEpz9dLYdNjvAd7OzboLi2fv7y6eFuPcg6fvy3f//JirfH
68fPT5vZZGqc+Xf++pcX9sL667fHiZgig26AlLmTQqU7Xc31dtSx83of/lmfrzdPT6tBi/FZrC5fAI1kzvle31CFi1SYPha2Z4DN
I/ebH197coPVejYaDnrNCGB69JxPwu7gdX8x7V0C1n9PIqFwTQe2FCVP2jesz0OCtrgeCywMo3SymCNAJhMpabi91ne3nomY7c2P
//63Q0KYrMDE3S0GqpD0HeyCSkRfA2tb34KZTIYz7SqHelx+JpskETx6pYIDfH6YFSHL3r4L5WLRCFcxF8sVKCUZwJ4wFnlXqyRD
MBq5lAxNyEcr5mQyVIoRxO0FeJtRTOWSS4vTu7upesX6LfsgeOCoPByZw/Xn35/NqM+yu2OBuZqkjWdD8eL4KJ+O0bAvxNX0/kDv
VPNXl5eZSJpFqWi+0ZZ0Q5UapTS63Z1m97Dm06f7ea+WDaNBgmuo3U4yBCoikaqro8V6qjazbJiFtwHLmvefHufycb6uGd0KR8Fu
p8MdSumgj/NVbT4Ro7AXCoQADkWq+nCsVmrScCgkyEiKAy0liEfO+G7riIvlyvJWaPoDs9dgfHaLFfhJXFkABgNgGA143A47xL4v
XdUAzIn1dpvvqUrnJBryuCEIxi5AeH5ZG5WwZxeoiRXVHr///uV+3EwSEBQKuOwWB2P8ecGhAR0cuvD3zUK6KKhaT5GuWQzBYyXw
rhp/01a6F0Gn3enDc8pgPgMlBuhbHHWDCI52NKD6YH71VgIn8oLSiga93gB73Owv75a9POx0+tC0rEjNo+MGMBpzaJRIn9Pm9FMf
O5K2vT41lBLQweudQ3vwZrAGxzUdqVfRSBjxuP2QN+Bz+o7Wf/zn//h+K4Xs+4cO2/6OjVE23/7x+5MeAuYR8MJc/bdIvD293/QT
MOSD6GZ/rKvD6ahFAQtx+IhwjMnUhNEt8OpRgwp4HYd7e6/I3vj7P74/rRRQu4PRUg517u5DCW061sEQdWPYl/Lw/pt9N50qS/35
fLkGXpTwuT1OZyAuirjd7i9PH758vh+WGJwMOK1WN0owpf4MFLbpGPSWWiwU9Dkh9qyhDfvdI4pMiH29kQjjITLaGYzMFgs5XcFU
q93ujeZTQyiVb+JsLAJZDh34dW8ynfQ753VjPhFQy86+m8zm+RkoHUOBC7psDi+WEsAwhRYvdptc0Ov2USVlBIqxUn8XAfUNCJjf
5yOk9eevj9MOmAa7zWrzRnhVUQaLh6+f7yZ1xPLm5et9hw8KxgYPX//41++Pqx51+MNff9qx+osTAA6LsSmfMGzytzQGbCJR7PZ7
zRQbq/GyrmsC4/H4YaBR483dRMyRLivIskKtpWr6dlexCCLTabfboRQ4ktF4/XA76WUC9t2dfbufiV+qyy+/f72fyIzTcmi1WFwo
Beyqvf76z399vZvUELBAOy9+3IUL211nYCRLPQa53EhJaWUZEBVk0xwNR9P5qEM6DuxeotkfKrKimZpEgRTFIuHk5XYj69047Xj1
444HtMnJWGvf1IGQAU6jPOBJSKSojmdamqtKXeFjNAEKUiuN+4N0/KaYvs6iMF7sL1br24WEOwB7OoPxFkjwzZ1ZLNZaxTABVtYV
jBQ7xuz2fm3Ega/ZAzRJMOdq3+iP/zsE3iHOQwtEEggWq/VGi21R1Ci3zeb0el1umJUmi83j/bTXTgJ84cU4dLjvIjPl4cPTLR/y
h8KXck9VpY90wOOnWJ/Vy/XvwExMDDGNwCAMQ+/AR6kqmIka4nFYLL5oU9QH4/l81m8cJ1gcdtkAEODJ3u0//td//ccqfPjqpxc/
/nSAgA57/+nz08PSSHv2Xr22IjkdaNixOAKDmTdZZLtjw+oDgLRYzYbD0di4CVr2LHBaGC3Xi4mewQkmAaqfH6I6vSbfNxoseCQa
CrLVnqaJjWIif/2WDcAhKq3PFwtTNQwxhtgOvNSNImdQhIhVZYAi64ma9R3uvLGhWRGgwMAwxvNhG7NbXCwIIT7DxqIUFkA5ebKY
93ixwpEhUBSpM8Xo1s/rfLsQI6kUP+y3MtFkqZ5mgfgPlHzIZbX76FxVmmzu72Z6lfL7UTqdpnAwQx6ybW43bqzWw3PMA6LVY7c6
Y6Pb5WyqnTFZUSpXKynMaXGi7+Tx+u5+qdWOCdehAwnYHXh38+Xzw0K7ifhB0uwFu+s78AFT8QO5/ZZPiGQoksnUBVU3zdF0aLQj
GBKEPMG0IPwcPVIWtzOV8zk8WF2s1rtKPUZxFUntVuNUIMSVu1JbELug1CdvagksEMDjv1UaAE4mIzUWgL2eII4GsfxgbirG7P5W
j2yp34EXOh1Rn4OAmHUzCKBtFyhLaGe6XG7WQ5kvJSjI6YaZgiB22l3T7Favz4scAvsBeA/HI72rFkOOQycSb6ijSV81h1oddRxY
4GsNYJOaxhEiVWk0hWacLfQMKcWQ0e3Wfj4HyNWDJxPh99psPjBBbLQ44Dd+N+i8bF1fPj6v6u59KxStS1rfMM12HvPCBEDzSPxc
AHNj6tIlFYDAmjSHq7v1qA7qq40s8YIgSnIX1A3jCMTEvrcJmsKk264X0idJMoTifo87kNHvvn27N2PBEEX4vcDPnKGb4ebTt8+b
sUC7d3/44ZU7rgJf+v55bZYxAGNWhz/8WwGktzYedstvG6qp1sBICMhps7mj2u3nz8tWjEYCeJgK+LEzqdtuikofcHeBDHjt9kAK
wKWiDmfLxVRhfZZ90LBi1aZqKiB8n57nTfhw3xFgEhGaOyleViQTqOtmkPJY9vf39uyUvr6/Xw2FVs9UMojXF6LCybNmI4YFiHp/
OpuNtV63/aHYPAVw+Seh5Db/+l//eh6dIT6Xdf/NGzvTAzQBOL5U1edjmYPdHjSn9Ht1jgwXVCBluNsZ5Dq61hVapeMYE801REXT
hSwXT3K5Qhh2uTBlCXikCGACS1QbpZuGJDZK5bbYzhMYd/q+1j6lAgH2hm8k4me9+fpuVkUBMvghnw873e6810bLu7sZTzpe/vD3
Paw7Hvb7xhhUxAnPuC2HTpSNZztG7yMZaZjzGRAeNggFyUQmFs9e56Jxjo18UOe3ywngbc6z82bPwXYGUyCEs5FeoYBIQG435Atd
9W+fH+danUX8CBb0uYOxltZfPNzPK7D1wOFH2CqQh/l8PtT7Rg2z7NncwWAgos5Xy1GbhYPhjqbw9WaZgT1QKFLpKFp/0OPfcuFw
RWqfbTtt4qIuSpdYMNLUh6Aki1dRPBgIhLYCV9bGiwUYTitHBxAcOCCaukpS4c50czttRlJnadRl3Tv0n2qj1cOXb7c/O/csAVB/
TDFFkMkU5nHCsQbfv//yaa2EAwGMprffy0CyInj+ynxLkZFkSerrBcwHYWGGiNQ1tUyjXHc0Bs2oHji0gd6vzRdKGGX40Vy/TrHQ
oQVuz9brmVGjgwASOMJrd1PyBOD73fAM8fjDl3nwkJMQRptPzyvjBrbZQL3DYx+rHXN+d7/qN6PBIJMtZOlI6Zzy2l0k0Inl09Na
j7osB7sH/mJ/BiobwO6Q9dDmJiqiWOKIENedLUEvZYMIUzamIxmIw5sDONtbbdmhQUB++vot7nGhv9TSJEqUzOkEdOXFSH6HHb58
sWP3n/RvnwC1aQWWimc4mqYRnxtOD1bTbj6a7U7XIIi8Tih2UUwAG4Wvx8v58u5h1sQcB1YfW2udRbO8qgrtjiBUUzQSDOEsV9Ym
k/4AcOA1FyM9ljdvrLgy29yD2ia0q0CeMjkGgaBAgGr05+vlqE7BEBI+zh2VBaWnNFgIAmk2Vo+jR5KuvKf9Li8ID35y+/R0P7uy
v/jJEorWwGEMtHYKR0IoGU62jMXmdqz+hgVht93qCguD2cRUVX040d/5D7bfE6gP5lO9WevNFstJ0bv78tUBLCzuH1ZmJY7BMCVo
nTST4s1R7xTbYjESrwGp/Pr51mxFtq3YhXA54AbHWzlbzbWT7d5P6HQIZK8d335Xh4hEaDreNLdjHAsJxL73etfhB5Nxs/j2r//4
utFiAdCZd/YsvlhHWzwDil/LEffh7u6BDYoKpmn0Z7cr8wi8VZD5rSnIqqE3o4jXC0G+ICeO108Pw5tI7CjLBr2eAJUVtG6j2h3I
cTbd7Kp8CnW7ICKTr5tb7tQlPgW7/OGzZiu/vYCWyyfYlDh7eP4EUMf56oe//vUNoj58/+d//vNpXIUPD23WvTfba3R3T8/3xtsb
Xm7EUQjIaLjeaQtCHSRVUZ0sZ1qRcNkdcLrRBLAVZ7ImGHCBRHzeUKwhi4238WRJNvpCEnW7fQiKC7ffvj30o443P71x0ze9xd3D
7UitREic2J6vIaKx9FFTNSa3d7eAy52vX+zafWEV9NqeCBRlOe4QAAbcHi/MbnflDDSp29XHZt7z5uUB/La/frifSvlomEKCSAiL
NBUgkWaV9LsOrRCnTidGTxvMFqNWyLpnhelUQRpMxt3rExBfSgFxOCCm1hXjBB1vG9PlajFokl6rxemGElvB0RRFH47UPAJKXFgw
DLn0DkhZzb/zaj/Y3XwC/iiHg4590CWk8WJi8KW62EmjATSaip90tL5WJaAAJw1HSjoEIyiGsdtr5n25ls/Gw2gAz/L8uwgBoKAy
ur0diu3Wz5Tf6URq/d4ZRebV8XwscmQkX8zRGIYATKubs0mvcXxaEYxBX8mEfMDj/Inh07enfjKEUHQQoIMHKc2fH9djORW02wJJ
AFinEa4FkHDVjQW9QG8LVxHn692A+fkfv3+a1wIOh8vrx6hI5ripzT99/zyPWX784bUVvpQk1RjfPt5v5lLYYzu02l1wWDAH48Xt
YiznGN/BzoGHbajD+WoOSm+d8QFtIhpKq6aA+deVdgL2wRCEZNTtaZAO6bL7Y51ugwuGjrX5amq0E3gohBA5uSccEX4PWhjcbmZy
mqaStQrltrqwaPyo1t88PcyEeDTFBbcXjOC4uXm4Ww3aMSyEY2Q89fY4ni52xFYc3D9SJ+vNalCnIIfVGaCIIJY17788L9VUCHQa
vy+UFvvGNnLGCgvIy850zEEfyGGvGmei8WSUZriKUI8B/Cvx/dl8JCRZBveDxfXE1dlyBT54JrNeh9Pj87q9+I0+Xd49Pa41bPfH
l5ZgQh7Pp/1OnCbxSJ0vgXdJC/3ZcmqK8aDLYXegnclUTucG9/eDqGvvEM5IcrvZbAgq4MhSksaIU30663fCPovFCWExwdS6W89Y
j66Ctn2Lh0qnYqXh0++fx6wd1A2UYpLq6m7Cx0g2ncB8XvwUGMXtTMuHgmSU8m6b+jt1+elp1PpYEfj6aTjo2V6xYLu3X78/Ds/8
VqsnSCUSkcjPxnK7DaJFure7u0l5sZn1jJEpRPwe5AzkBeT2YReyORpJaZZKCMPl7UTgfPtvwNpHe6BX3M/7eicCOw/f7Pmb820N
bV8cZZLAIT0IU+0vV4NyJFruGZ1YwAFilbkxlw+PK6MMGjrktLsg6kYyp8vN3dJMubeGjscr5vLx0+OtzroPDyxOOMQ0FE3lteXD
050ZdgIgA3WA6YIeCfKogAdDCEbnBLFKe5zBgmoaan95fzeok7adA1cwhMVr2uzPnZ1iKew9PHD6qfd8l69J5my9mook5PMHA17v
dvPS9h1FzGGDUlIngWMXxkAXK2fHOWAnsYo+nvQbqMtNlJWhkQt53MHwCWjUoF+p7fpHxv36px2/sL2wNDP52s3NWRy37+676M5w
sZr2bqKRHOiITQ52OXzx7nTeb8Qy4ni16F97X/31h4Pk7PFxCeDlsiqrLcphdftAB7yWBiCt+lpP61aBkoVgj8tPp6TZ5m5l5AiM
QNFYs0773KFcdzDQpdpNS+62ri+LNxkaRQIBptHrK2mMESZz4wyFkLSstcIImriOEfTHHugvYEH/3P9m8cQEsOKrx08POmazBRKV
G8rngqPZ2p/naKdCkggRmOdgz8707+7XM71Vq39kgzAaLVbKN2dvU1w8V7y+aZSy2Yqsd3PRDwIfh33Yr+BDJiXE5ULS1bcxLkrg
EQEU+PViJIBG7bUeADNFmPr06fu3p+V2S5HPtre9rgFIwRBvjhtCo9U1+r08dLi7745LpibWqqK5vH+Y8Ql4DxT+xMd0qqabij6e
jvRGGPb4ObFzFUFRgj2RByD1lCMSDQV9HggOELUJ0MXhWzSUkNRCyOuDQ2wsVVUNQTSnt3czkXLs7tn9eDjeHt3eA6FtZFEvBFwF
62zLuvAhxsUBiUaTNb2vVGMEAvmxVEuUSpmqMltPh90E7HRYLXYfJ4+X69Xt5v5+olxi1p/+/d//8rdXUO8f//f/+//81+8bPXLw
l//jf/vf//0wPd5urfr0tBpqnSThd1kPDhxBHI/U9Pn9/Xq5XE67EZ/d7rAe7DvQ6mC1WUxGA+U0JYz/v6a+g0dyJEvvZ0mADied
7mZnZ9qWr0pvmTRJT6atrN6uSk8mfdKkYXpXtqtnenZuB5JOkA76W3rRCwFKdAFdWWQwGPHeZ4IRwb16BVb7p9N0c/X6+1+/Pi2V
NJqJn6SKBVobDr3x1K1wfNWa7TbjMpaMnF+ksAzubA7b5XTk25aUvjhP4tnIRdJ9/eNvX+ZC7PQ0ksHAmpH+Hs0fHgnxk9O0ukSL
xZt5kDsn0eLk/vnp+cvznL78ADU9Tk+eATLCkVfOxxNEs9/uq3wmlqDd5WLIYcXGd6Mvxk/Q40O1L2CxBBs+ATI7hWS2UKBEvpi9
ihTU0Xzz+PK0KEav0nIdi5yeRtnw4eUVpG/ZHN1EwTRk+oFfFyCDf/m6t/FcJnn805/fnqSDZwjE51++3ntg5n74x3/4p2Pn6//4
9//93397BG/+7s8//AAGL1re/PLXb19//e3Zi73/+SO0jwBefbhczwNvtgS2ip5epkvTzcoiUrneaDGvnL87zY8efvtv//rswnV+
fHueZ3s+kMV2C95nln33L//1xzO8Mxjtnl8eD0s7H41lWabYdwwyRQR7JPQjp0dnsWyBGR9ewDEejPjZyfHxZcFbbea+7xn2dDkh
zo/O0uXZNmQjp5dZoPOvXx/3C09KHP34z38+yc9AgOznI43K5AXVcft4MhbPCe56CyjjhnMXA8uQ6Mx2+7nKV8vl4WwVCpEPQIve
fDqerXdwNxmiChbzKp3H2eFqCQy3nvti8gT8iDDerGbgWB8P03L85Ocf/vmnqHn/7RsgwU1VomvubBlkP779cMHPNnuItqEzmgds
MhJLZ1OJBFZWLVWWjfn9y0N4J+g2Fz89hh6urZ+/fjlMS9lEIic6vmepdC6fzWLqcjv3jTKcNQDNfJb1NofDblZKnF8CcIzmk34+
kcjezLYLncjyk812t/byJ5DqF6X7P/7tj9dlKX728ej09Bjcu/Pbv/+f//ltkTlGE/Up263mzk+T7svf/vvvTwvXGtCJk/fv3qF9
A8aHX9BqmE3QZoq5yPs//ennMzJ8AAXzvHOxaJy1pOjpBQb4uxSiF9mBUcSEYDFfLC2KqJv4+fEVabhoOlFg+/P11GwzdCFx+fan
46y/f35+Oiw8LgXmB3fCeTgLbfzi9IqeLoZ4PNcabZHDGOlUMoEpQzl+esmCudjYWApXgsAayFQCWCsrTh5fH5ahP+CJYrVTF4pk
IQESnvDuX58W4W4X4BEETXkil2W89WE3dUerTWgTYImTmUxx4C9AsASqSOVzOUIyR+FYK0Shg4Tx9n7tkOlc0ZxOlEKmgOdzRHey
3a0m7XwyVaAwjGyOV/v9TE2dn0VS6Xxn/vzr18O4mEykUsAlGfbOCWaL2Wzi0Mlo7m7oeq5h6UQimS/5EzBqZqd2ZwV66ujno8L8
y1dwjEICTXbW91+/rO+yiRSjjxfLmY5nkmlucE3ELy9S3en24Zfff11lP7x5f5Yi+bI5f3h98HC0LOXqMtsOQcLadjC2icuPJ6ky
+IXZsAQt5h5edu10NMkMhlYZ7YAk8sBxu1mHSOdyGNcz/OnEoVLxFOss1hMdVXi4e9gFhcvT8zhuj+BG79e+gBVILHaO5n/tZkIG
G4SLiT+ZTbTM8Zu3Z9R0OVVp1pjvQB18e53F/uU//od/fIvNvv7xx++/vS7lNBDH0XvwBtp0tZ42GUafrB8foS9A2Lw7Oovk+3C7
m8dXIPxR8ertm4/naWHgBoE3mrg3suqPLJnEcSKfyspBGLrQzlkKnANqYU0kMFIQGflOEqhiyww8TcxELhPy8vH5fr+ZW6nj9x+u
Mnh7utsvwnBAIUU5nRiFZCqL00Q6RfmHp6fHpWfocjpycRW9isbSn9a//P63vx46saN3H67ydJESjaE/Xd6/vD7NaBBap/EMxtuB
2y/13HAJmOBSsXPQPkSw281Gk9l6NTKoKMRoKk+QvDWaPz5tpmTk9CSao53dyyEcFNLZgtDqNRv2dL2e9stSNh5P4bxE0VLfchx3
NAmauUgEK9mrl9e9328bjgF+4/T8Mp7nzdHm/mlttRV3SAN3pmmljCUSxPdxxm9Pk8TbH0GtYaPdwx4Mq34t8QyOBi6dcbhajMqp
y8tEoT+BTJ1O3KoWjDSIGNDUF2lj//rt19cvXx7nzcTHH//07ioFfmIDlg+5/XUrc/n+53eniVxeCg5fv/36tPW6lmfR8Xf/9J9/
vBg8/PLr6+Me7iUXQRNdK/4MXIvLJc4+niQ4B81F+3K/ssE0g+a/jGb6ALuQUI5cKPTnIHqZxOlpPJdLxNFeGV9en1cy9GIMs8Kp
I2RBleINf3W/nvq63i2m46kCgWVzook2y7Hryni9RmunCuBrz2PZbJIwXBA33359XjaAz89PzqK05oznu22oZ87hPpfQQYpohyOV
LNA4WoROQOweoELLsI6mMJ+nGjMICzCXSuz4JEq5WuLi5IyYHF6ed2PH5JLxvDafdjGsyBIZTAzm8+lAbiqWfS11TPOGzkQuLqKE
OZmvll7Z3L08Ls1iLnEBfpEhk9GMjaZyPz3MP2MZ0Prv483JLBhofrjZr33wziXXLILNuSAcwCtogDpD0qCbW56tu/OJbRqWVmNJ
aJV4It9f7DbL1TKQ0UQ8sC7nccbbfvny/PTyMJfPfvrhhz9/SAWPr6CD9hONgIak+mXQC0lCLH/uQ5MiVRzaXBYtvri6SmN5fgws
N6mmzi6Ls9dvT6B6LyDokrEs2I7l7vHpMGUjH9+8P2d2z4/7pZZKFMqqgKeTWXHx9W9/fJ1ip2/+hB5YiiGU/fzr72hO0p/+0z/8
yxlv6sZ4/QBV+fp6qEbewEFnF9EUvXr++tffnkLy8iPkFePO5uFkPA3DoJY8evMhSg/nW+iZgCFkf6yRCTgBzH6WVCb7x4ftPKBi
aNba8dF5Upruvvz+r98eRvlTsNdHx4CYh9dff4NbIE7fgNBJld3pcr7Y3j/Oqctz0HiVbhlABLpi6cnZq7OTszTVmK5no9lsGlps
Pn6ZLit8AU0/EYXB4h58zxo7Pb5Kx2NXl9G8vf/tj3/9ZW/nLo4/vH8LYju/+eN//dsXDycFDk+jNcIDXxfrznQ2YvNEfza+hiYt
TB+enhbU+YezVGU896hkih0tN9vNdm5Q8Q8/vznjp/vd+I53969f93iGOj2PpSdzMkEJbtglI5d4+PJyP8ayhDYPlQyon1im7Cy+
7AKLI3kfinHITD6fSubr3tACD54mCYoRndnu/ulp61O57OWHdx9j8mS93SwXq9XCl1KRSDyV4RTHN9lsASTUbsyn4kk02rxcTPjI
hw/Hl+nK+uXlYbc77OZd0D5vPiY649nYEgsEq043+/vDCrXC8WXs6izKTh+/AhfOfFNOIXCPsGirpvXUqyYvQFpfROjZ4zcwpBs5
cwVy5PQykiram+fXF8iItU+evn378SKJd5yhNz88PB1C1/fk2Psff3gbs1bb3R6NbxvJUzDfcUzwVoeXLy9f7hVw0G8vC6IyAJq/
Xw+JWIKbroZ0UTDGQa8QO/v4/rzgPYESevGTxx+Pz68icVASi+XcY3HBR65y3srGry7O4JPpzfaH+4eH+6WSjxy9/QAkaC0ODw/b
UZsihKamDPxhV8AJMpdO4wLoPIDGUbmQjKUzmFCSyrW+UvXWj08hdvLhSpxCSy+8YjIZu4qTqmVZowXasy53/uH9aXqwONxvp0MP
YGIRFI///OY0Sdvz7eEAtJW/ukox7nw5A5Cm06noVZKWOXAl9vphHzqmNRo7Yg68diQDGTIf+4GnqsNRoHNpiO1sfbRcLmZhoAkU
yQg8nopnGXCg92ipVr6AptnjA9d3qnylobqL/cN2iCcjaEp4tjSczBbL1cPL87YXP/rp5w9R/fCy1bA0aUwWq+0mNPF4JJYv9fFY
JCGGm+1qEfqdXDoKwKtNXUWZPTwub/JAbzQr6J7G04Vchmh7szmYSx2PXMQLFE5WDH91WE/CUbuQiGdoPZzZZCpTQTso+lIimkjm
6tN7SJTLDx8vUiDewDYcXp62UzmJ5i1/vEjfLB5fAVUNRVfUChE9Pj5LVGYQaJshT2CpFNW+5QrpDKEAyxx2fgHAO5IrOUPHhXjd
g8HnAc/R1nW4s9huF7MVaHlHAv+VE+4axUQskeOC5Xwynq83k3IGrdeLJAjorkcAcjabxal8PJIUpxuAuP2EiZ2AuE5Q1goc/iFg
83ixkE6RmjceqSzFtMwmmQPCnU0D18AuLnPl4WQ+G/XQMiJtaNS6o8XMFfKpRDyRKYiGP5uNXc3yp+HUr+RiUQCbOHbtzwCUvTGI
jdFd/urkw8dLevH8fDjsF4PkyfFFii7mMHF8//oV0C5ydnSSlIfosdccrhmM3UYhdXX0/iyaEYeLw5dfvjzuZw51dfQRbWSSY8He
AtftF4DvHnEBaRyJpgrGdB66qhoAyi/V5BGYcRBpoLUlcbh9ednPOqlTwFxxPL7LXEYLtcnufrtehe5dtQEBlk+igS6i5i8evwBh
MLHTsyiu2p4/Gg1N1R5PR1wUvqJ69nC0WEy7OFkedKu1jqbrA4nKFwhRa3d0FyTcTo+dHJ9cRaG1x7sv3759fV71oz/+5//yU8Le
ffn6cphbFSafyhCSpspMCc0sTsVSd9P5JFwdHlbdTCwOmYPLznQ1twS64QSuVGD95WrCXL3/6R3k5+bp11+fN2EgZyCZYjmCAOuV
H4AiCacgfO8XrcTR0dnphw9naWP19Ou3X7483W+tbCQSPf3w7t1RVNk8Pj+A7z7M21kQhmdXV7FcY3b/+svrbqLQaJ3FVRKlQtUw
rPHu+cvDtJW9vIwlEslMHheC/ddfn1ZOhUqcH304y/ZAC4auoalqlWbbaJcsQyTQKryTSP5u/vjyuF0s5h4TA0K+PD+LMeGv/+2P
L1OJyKaTkatElsQSsTgBcIYo9mHOXbz9048fzi9S9uHb335/nkoklktenFzktel6FVQLiUQ8N0bDzYfwLgdYfHyaYEGxbHYr9KhQ
7VCpZCwWj+fq4WYZjiZ+VaibnskkgfwyWDV8+OX1ft5LnZ2cRrgJeI9hi8jmcHEIVIThrDWd2Krl2wxG0XgqSQ1cqzewncG1wFDF
zni98MR8gdNnc7NwCcghQrxDwOssLQCC0lgWY7ruCGSAx8avEuRwvtrMnJtqhc4n44BdFcMK5iugal+j04l0JpcrqBNAOycc2XqF
K5JsRWbIXLZYNWxDMwFzFyaRyjC6bRu9zyIWPb/IaOv7x/0qkAS5TCeuovFUvjI7POxCW8znCkUA8roA0JXFOUmfgkZYBwYfff/m
Q8Ja7XdLu9TQnBqez5NsCQq1batLc7p9SzOSBmbPaYNzS+WI6ngLnNnPxdFU0VnQ51gK7YtL62MAA8d0x64MIj9TDyYTv19miwIr
Ku5ssxmCHDmP50VVs0bLA4hhn7j6+P7oIns7Xu22q/lQLmTzGNlwbZ6qeaNbkIJ5MG2H7TLgU5eQMJckWsi6mc3HOpNEo5reHPpc
SF5eXKW58f7hYeXc8k2tTKZTWbStwgCJnrHb5yiGZmtqh2OKZJErlbiGOw4nk1k4HSlkJhG9jABBjMd2W2SV6XLmt7FUNJIZLNbg
pKdOD0PVxvAcXvUWu6eX58OoEDk/ev/+LImhWTK/fPvtl72TOfm+SLJQ0jV3Pp8stsvQrNqj0GXwQgocWJqUhstVOA5Gs1ELj6Uq
k7nHZ2PnHz5ccWuQir88zNVCJhs7fvPz+0tmvHv5+vq4W4V2qZBMXr5/exSTRlDl+QF8dcgCzJxfJnFW5MhCY/n45fmwcnC0l2Ku
6U9Go/l2u56Ws2fvP55FgbKM3etff/+yaGWikKHRs9O46AUB2L4vj5shi2USZ+/+/NNRZvz87fffnqaWquhGG4+hMb0cM4TUnDoV
kiwDsz1s9eQpyIxYMkcb62eAS4Cj3aSdOX33Broxmu4AF4M72z89AYLj73/44eezdJ5xN2jrioVdzKQSF6cX0Tzfc9F+HCsTbdiZ
yEGWgCyacPFImrEnM9BYlSKey1Fo34bQvkbjH5cn5xl1tdutp64JcsOwaoU09BDX0kF9t0vqCP421/BEFDhcMmz1UxFnRM10Ny9f
tkaxEDsG653JlSf30KQLEIAD7OLtj2/OsPDx+1iaK+LZWDSZznBuuJj2MtF0e7HfzU0uk4Czhr7LpJPpojJC6z+tdgmLXiUINZhO
nU4XKjzqFZI5wbKYdJrUxxMIepVA0+fH2+1EweOANqkswSrherPdbqYDgSTy6VSOvutX6EIer0MoruFiRuHi/buzDNUao7HDjVdM
x5JkrUqlE1naGM9Wc1/haSzDaOZwGIyCodXJxeL5nqPQ2VResCfL7X4bOjUsFklTVC7HOovNaqJxRUaSCFBxjKp3ZZbTJ6v7/dS4
EUgMI4sUSbI6KHmdzqUzxWaVphu279natTQIoarVXCIaSxa4vhPMNvdrs5DKJCGvQf/43hgEBsi5i5PTaNFfbzbbpV8mMegUuFnG
34PFVAtxoFBzgnbi6LmTSeBag3IRA3CRGtUS0FuatLcvT3M+g5El3Z/YJSKHEVCjEk1W7MliNgmsGoOWD5GqGwz7Essq/nQ+dXsc
TebzWIERaNoIFxOrxPIyX8Qw1lk/f30cpi5B8l1exTBt/vzbX3+5D6XU+fHRWTSF33QEgnAf//rH789++vjtu9M0b1kcIXigKX3f
YPPJBKSLtX993U+k5Pl5NJUDM6CFYK5AS6bPz9EOz1TXsoH2XASfC+Hy/dFlzt3sFkNFHw7R1ICrKDDe7gHywKviUbTDJTtab3f3
h6XDJs9PLjLd0XS2Ws0gqKKRaJICFliObTaP8e5iPQMdmsC6k2klk0gz1jicz4Me2qg2nmuHq3GFKvbAAg1uynea4/mmiEUu02TH
rFAUNOEMiWNfK1GgulI5XNAnm91uYWCR84s0TkhOuFgsVsBRxSjaYTPYP+xmPtpf++IyATJ4DlAZLpfD3OXJyVW2Beyy26+mvlnH
EyATqQHoPk9X2nyRouiO7zeJVCJXc6eg8hQez2UKNXDYYR9MOGaE84lrKQyWL5BFVuAAfCV9tNjdr31bl7AUWn0RS+alYPeCJgyV
UmgytgghmcPrw3B3D16HjJxHknl+OAs9oysWQXldFdzdw+P9XKPyOMOJdbWM5zGCY9m+MwZUHXZLgnBdZ9GKxVw2319/+fZ1N0if
nUZzjdHEUzmaxiHO+k2JYTrj/ZeXzSB1eX5+cZURHD+Yru8fNmOFoZDogIjDmGqjZ4f7w+EAvisB8ieRYxkcJ2Rg6O1+v5vwkMI4
lEhTRD7Pu6vNchZoNUFUlDY0WDRZoAp5YbJ/ethOzZrIF/OpWBxjWSyZpszF7nB/eNgvHOz05z+9Oc9rQH+b7QEk10pJnYL+imSK
po82PJ/NAc2HVSx2GUmLwcRr01RpiGDxOhNPEd3bXPQyUR8ttuvlbDIoRKHj8PEebeBLUFXPV5lMLJplVEjW1WraBVQg2HKl3BLx
XJ4WaUp255v754PHZqNnZxfJEhr8Xfo3Yl2zezjaixynFfDxy0D+Pm2OtWfz+cy9KZWL+Uw6h7P6ZLEYm6paI3OZPEkSODlYQeL7
XQbP50ix1lO71WImHksSXUiI7RhkH0ipkiyKLF1k0KbojqWx6Wg0I9hBMKDJUrBczxwhG4tEUlyw3q1Hpq2wONmzBkL67AjR4sMB
VFyflyplrYxl0slYktEcH+3CPrrGExeXoPHraGz3fjdzikCTF5EUpXlDpW8HQE730OjF6Md3x5FkQZ+i5x7bLdivFHgRVhapbCpd
KErgy9YgDbwydBbOsWArc63JFpyzZ16T2chlNFvxpuFkOl9aDJ9Iy1g6lVfmh91qVKYYgcIyKYxC4r0zWu92m0BtaUN3+BmLnZ1c
xElrgp4uqT3FGE39m2KhQJEoeXg7BLdUvBvNp+DEgBRlD7Kt2R+0aIoWTNAMHQqi7W4E9ETkyHoZz2TwVoA2VveqCP2IAsnwMvji
omhC7QK7VRUIStZty7E6HNuxHbTJONh17FOAgn1I51Jg7W9AOurO0OrxHE9ks6wzCSc2h5F9F+C4QLcdz9YHfBbYz0BrrYNhJQ+c
kCb7PvLTc79NE/SdqffKxWwao6UeHFzARB9U7CJQaJykxSZwTQoAhDTD3ePTw8YTsVwhl4ojW0iJLXcJxjVoibeWZ9Lp6CVoDkkP
99DNoUGms3gufnmZYIfhag0xPrKY2PlFstg2HG8UAvL0ZYZhyVwykeVU0x56E+g22zFrZCqGnryhCeDzMeAlj7adYdThcGjeALEm
8O5oHo5937VVAYI5S1zbo5F7R+ZzuGQ6DhQEurbOFzNXp2gN2xp43+6qoIw6AkWVBzUqmy6AKaMR0g3BAoHxbWRB5MWzhOyjXewW
TplMXkXTGF4gqsNgHC7W66klQFeDmcmKHhoO9LUBKEWbSsUTAO+MEoxHQwUgP+CTYMtlxQkmI388NiGksAJGFDkN0qWMXqww1hs9
mSiwfRkvcINBmedu3Ml0Ogk0FrR9DsyJ4EzGwyrHAFJWB7oTjIaqRBBFsQeCIol3HdsYTkLgiq5E5LEiEGqxYQ0ttaWArx65GgVN
AmoDbTEFNANaaBVaPIDNxflVmvU2D2AcJmaZZqg02MsEqYxm4SSwUeCNXQWk+TlaXWejucZjQ2YJDGfKtzKKUb6p2x4AWzi2eBA/
XO1Gpgo4xXc1pacNg0k4X4wHdB7EO0jDNMYpzmS1f3pcu8XkJYB1NMX6691mOR5wJFlzhkPb1qRCOp1KJnOiv335cph7LTJ5fnR0
Gme81eEeXEUgot1kM0Sx2J5s7zeTPpGJx7O0AvbGHw2bHMuJlWpJ5mmhP/StOi/1Bn34h966wfKi4ofzcGQKBFYgC0i26cEYNfVo
2GOLLEuTgHsFnBs4aG+MkV2VGoMWIjy2iGN035/NJp5eYiiaJGhRMS1LQ68yAY94q1pgj8AK31ybFlpTmsyS8nC2BMsxVQpptDgw
V+AN1+7xDCvqEAqubQ24Qh7Di4L0SbO9wHcGJaGqtmmS7wJdDHUQFLE0fo3W9o9H3+dX2kL6+/Mu9E6F1XweOhASLARmLJUnOA2x
HnAFUGaW7puq0qHzmVSG9+ab7SKwjTqQVipT4Hp6/65c7nQ6ICBmY6N9K7MkiYPQieXo6+Hy4fmwHBklwKkiloxEM0yrrwWr7WLs
OapIkSxHAxXmsoSk2mhtlTtoiHQhk+dU1x9qPY4oZLFiWQGgAt+0Ct0elUtlcDiDvEOsOtFoQBambdmmYXRorMCVpcFkMVVIjOw5
Rr8rkjhV92bL0OEg9OFCRWu6CCHEoMU0KXsJPgmjrsF+bhfLbWiitYCX58CKjrs4bA/bsd3l8pCT6TwpOtOR3WSZNuSSq6s1YDEM
B0ogFS9Ea6wGzQrYLarihhNPa4ugTEHW8zUb+gZBxmjsd4H5E9kCDd5g4il3ENCu1UMjPzjB9WzjWqq0y9Bbuuc5pmZYptGgMgmo
HlMzJ6vVchaOLAF6A+CfVfTunWZpd6WaNZ7NxgpAUx4n8GJlOBlZWkWs9sEHWAO08TjIIKYToEr16iLHSwxO0DSaWbi/X9l47CoC
Fsv0PZTZTrfc0QyDA1JO4az2fSxtZKn9Og2lFBCrU61guQWf5ZkdCkmhXFHWHNcb2qblOI4LGA18jlFcxwUNO0fbiDE0hHoBo7rB
aj1zqzm0LQsNyLtaIO0KwZ7Nw4c2x1MQaQz9yR2NAlsR8CzK2ixZGs6QSpp0aKpIIOZPFtoBVGs2dmpF9JIb19GB7dL5oiSxdNmZ
zkPAPwbLFriuaamVaqclkBQng8eHjgvnYJRKuXgciTiaL+nj5QpoHjm8ZOTqIpanS4Y3gvT1bMvU2iWRJQm+02u0lDovCAzXQSMr
mq51FVU1tTrwBmQi32ir1tB1h+B7rF5bVQQsnWH6JYBONOYR+qZiup5zRySj0RSpOMArwQRiadDvyFQmmS7wHcPzDJmhUSKPA2cg
gw8iiwR6pZHW7wxMy9TbPHB3FaICom8oADljjCzVDIir6dT9BEKBLt/VOIqghHrlBrT+YjpENIQRNCdcX5f4jmWj9UNBj0IvD0oD
3S4WI7Nfllua2SJzWYzvtEVOaBlDSLuuDmrelCgsn0nmmKoKfAfy31M4DD0XEjqq1pZApNGiNZlNnAZLEextT2bYqqa0VF3rSKzQ
t7zx2FcReyXzJKuBX9hsFv6Azydj0atoHk5dblbTwHO6PAUxABxWQJ292czdElXASE6CD88UmTp6e4/nu6pAE2SRkyo1SS51TAeU
rzWoUFD14rViwNUCqwL6HOhKlK41F/BP6wwA41poxyq84kwmdq0kcD0PmtjuiAiNYhnama0W4WQUeGaVACMTiecr6OHvZqozgHaI
eUW0lAKCOegRqWgym8rx9nQxn9gyxdbNwB8ODTYbA13JKWir9Wmg8/l0lqgNWrcWmKaJB1xUyKdjkXhBQeZlvzA5Mo+GIlI5ku+D
Q1ptwR2MBsUUCm5Qviwr9Z3RNJwv0foEjCSQPsrSgzGIhJlvNehCgQG/UtJdzyjTBAUevqdaruu75kAzejT0uQREDpJGAp+8XC4h
7ahsPBpLYKLijCbhbDzsA2L3SmQaoo9DfQ7+266ywMBcz/GGpnbDQy0qLEHQFUV3/LFv9yQgGl4oyUKR+WRa7VJ/OA5MmSbpEggn
oww8XWSruqoYzmjs6Ww+nSkwuucHQ73X6FYYrqFcQzqRbGcIPdcTOKkk8ZKiCCTB1PThCJQBT1KyYbVZEidLznjs9uSyxJCUoNiu
0wN7xZvB2NdlhsBppj9QXeB3RSiSJCOVS6XPUMZ0pMs8W8QgJD474JBAbBRphilSRUFzfZAPIB6wTAYrti3HHVpwMk5UnMC31F5f
My1FLhYwNHTADlyEqoH7iQT5U64wRLEx9FxgaqakaP22Bq3dp3Gcgka6U50A6noDSUAyNcvRuxVObA9MTQCXgwsqwjN3wBNEeQik
26byaMFcR7d96AanxxM4kUdahh9vwUyGgVEiMjGIjYI0DGcAiZZlGXW6gDOiXOkMBhW4TJGtmegBgn1drt6KeCoaTxNdpK1GINn0
usSxNIFlM7kCBwwzDvxxYFyLkDwUy/HwN6Y59H1P54AGuMpgGARenwT8lIaQy7Y6AH1SAFRjuJoO8Tw2hCIUBkob3CDaL9C2DBWk
WQFHk7VkH8hgM/d6TAHgOgWmj1OBH7YrkOIilJIF38fXahXFNhWJLesjyAe0IW42C1RMliGFfceyh65jVEABkZAnWLHSVw0PkmI+
cnqIemPJPNdUId1DEI+2qV1zIBQxDAcoqBpoE0DfuJVFGb4lwGKCyeRUNFwMinxQogC/EimArJI9RiXafYHE8lTPHYK1IkqW7xug
D0iKvwP8AEk/4FCfsfXeba3V7Su9RqmsQAM5agWgh6IZ0HySalq2hwZoQEkC2cWTGaxkjwBTRuMp6JwiqNVap8pDsTiG07dgTVZT
R6lB1BIs9AJOMF176BiDAeSqDSmr9wQsDrKA1tD+EuDMlBJ6eJhBr4DzgQs0GyLVUCsCR8PNMeBs5ZLmjoCw9QpfhFpVoO6BIREY
QQKjdQxwk7apViQBqU+21DdtyxqUJVkqVVsDc2h1BEjkigTy9POgI/OSAUIQzjAGVQYccwYXeiDUgZ6h64FXM7kcZAAyVJN56HXh
9lgB9CoHilgo9QwU+x6YpgJO8wLH8qWmZtu6bjq23hYBvIWapvcqoiiJsgw/d4Pvr2IzDUWiwbBipAB8ATeoDwxQJw1l0K+xFDS0
AAfzUktzx0DFVp/HQd3QvFgqNeH2bNQmjsIXmZJmtDgSOp4sSqrjByNvUC2XJcAuWbUgvWm+Y2plhubrGlxSZrlKs1q+7oKYNDpQ
fkMBrgIAofhGX1VbZUmq9i1wGQ6AGYbef6f74wncXr/EiY0qVAzZLIYRu8PJfAkEW0VaFIM++aSDtABWqSE2IiiubQeB3Zfllgl9
MShD0gElkGXdcSxr6HmuIUEWi7Ua1JSXq6rj2lq/3yyVat2BelfiaYpi+yATLKUsCUWaL7cUHRSE1eYopDnBNXctD5B9PrFkNLsz
lSWrhjsOwWYOza4sMAxDEWCfKLba6hrI9YJ17ENDgWyGhgS374/AAdhKe6C3y6J0IxRA2FOgj9DzEE9vCyRkfA4rFKtWMP7+lkGj
DF/lyLKqDiCedKXXrYHcAlxtWf4k9Pto2I+BiACGFW5BlTj9kiiBbyrXZQb+IkPv+A44lFa5CjoDFD9OQxdBPxiWA8XJHCeIYqV1
XSlXkF01wImr7fp1+xYIgGQrum0M1CrHceWK7hl99breAwhH3YRA1wTqG9pqp1Fv1yGwGZrmK/2BAh+tDyV/RoPWiixwcFmCkbqm
FwRDrSGiIKv329UyGm/iUFZacJUO1EDmGU4q12uNDtACeMg6+l0W6nDveluCIG+2qpBfIKZ7kKOeVRdYYBnQJuWmqkP7DBrlknyt
OZ5VY4gCwbUNa1Bi+Wtt6EOztxkcFD8t1T+XxYZmObZt6oYOrhL8A0QdU4a0ghyynKGtVWjIEpzpwi+O0ZEFQSw1+wOUMRKFg+cX
qz3dBregKP1uTQC2468NkK46SDCossDDBeC+dLXfFBkQCuKdbul9VVOVgdIu8RxytyCyGLFvoFdSQSs3ZVGS5PptVQAlwsk93URU
qd8i6q8rptb8ntUSSCwdqgQOQ67cte4qIsRssQj9DEQ+Gipy6VOZoxFk8rLUsG03cEy9X+aLECaSYjqG2uspXUgMoa4O1H5FLpVr
1+3OXafX63e7vWatXIJLVFRdN7R+lSsWWbEHbd/rqUqFKbLlgQ3sXRbLFcggTupA1siVHjgeW61AjuBFrjwA/g+sNgQpzfKgGSuN
bvO6o9mO3of/lGVJgJwuC4JcqvaA+qHnezcVEJYiB+0GiYgElQW5JMi165IoyuW7Tvu6OTBMrVcVBakKucvJXcNGfNiqVUWWgf5g
W4aDHoQavSqEGwdBAWXVG3egicAemIoMEI4DD5eBzwAHXUutA70SDPSiomoDVelWoMtKn3oDAzC7BjgGscxVVMMwoIp6vwL+Tb4F
YkLXE0rVZqsLcGuqoIirn5vXgLMyRCJfUSyoha0rTZktkkUWhUINDKELn6FRo9HIOHuto4BXq5Iolm4VXe8DcpaQ4IY+K6m2D+rd
QWPrGCAGU1Y0sB4QCI6l9etiEYiaAtEJLgigHuWN2hCAbYAXpOuBBf2AWkBGQ7miIFa7/X5fAWUBEAtJV6nfXVfLUqk5ACeldprt
VhnaSqiDout2ut32TaVUvukqSrsC7SxX+hr4pHq1CrfdrQpw/4DaBqQLqEloXkCcT612T4OQ71Xk72HUqEPyyZXrdl/pd2rVtqoZ
g06tJEHuSHIZMEWBdu71IAqu69VatSTK1Vav3/tUrdRuu/1eF6rQ7rarkAdAWXKtA4am3/7+1lt07kDtVSXAhnoJ6gZlq91mC7Cm
XSuJgiCVq+VK9a4PYWKauvIXCUAB4Ls30Aa9rjIYQJJeQ0gJUuUG3Wmjft3sQ+2qKIjrfVXp99rNdruJypLr3W6n1enBXddKcuXm
ulqr1+u16+vadQsCoDfQ1WuIhhIU1Lmr124gc7o3cCC6uzsIb1EAcILwNLUOhC/qhnIbOsvUVSAyEkJQMZFQQOTMAw5wnAht1+oD
EEHrGoYGBomEDmXE5gC+QdigK3URhTSqK4gj6HsA2H6r3migm76+hlzkZZCo0BY1aAJoqF6vdVuR0HAX4CzEj2WZKJ15BlVAAqi0
LNsc9D9X0EuEISF5qdbpd9vQXJpyV5HB/5Vq7R66ktrvAOJCPvBSFTrEhIBro+sJoIpvmp8QbgBUQ+XVBiQwgBpqF/ioGgQKNNc1
iGIGTq6jgwykNUqQ+PUygEy53v57Q6M3GPe6bbgwyJUSCEB0h71bqFz1U7sDEVCFT6PdRf3Suq3Xq5Vqo9VqNaEXb+5anU672agC
an2vMmBaE3XWdR1Or8B5ddCTfQTSdxW4cgU+1frnDtwbBFz7L7VaFf5V0b/GbbONqt6BOAA2hE+lisISgqXRRNet1RoQI1CfazgJ
fqvfoYNR7dD1/gJnt9utT3WIluvrz83m7c3N57tm8/M1RM/1p7smqnHz7nOjcV3//tV1467d6bRu4NfGzV/u4FD43N1AwTW4r2ar
3YISGp/Qea3m3ae/nwM/t+gL+GvrDk5Fx366vUNH3900oCD0gunPN3Ai/Nz+/Vx0Kvyl0WjcfIZD7+5ubz9/gl+hBt9fV42+u/3+
smm4/u0ndNzt3R0UcgtHfoJCUVno1O9nfoYfVNbfS7tFL6+GDzri0+3fP5/RxT99+vwX9Kps9Ef4L3rb9V++H/fp/71HG/3hL///
K7f/L8NuySE=
""",
    "miss": """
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
zH8T/MX/iu8f/P740fAv/uK/wb8AhpHJ4w==
""",

}


class MatchSound:
    def __init__(self):
        self.enabled = True
        self.process = None
        self.folder = None
        self.files = {}
        self.player = next((shutil.which(p) for p in ('afplay','paplay','aplay') if shutil.which(p)),None)
        self.windows = sys.platform == 'win32'
        self.available = bool(self.player or self.windows)

    def prepare(self):
        import struct
        self.folder = tempfile.TemporaryDirectory(prefix='away-days-')
        decode = [struct.pack('<h',int((i-128)*abs(i-128)*1.95)) for i in range(256)]
        clips = {key:b''.join(decode[i] for i in zlib.decompress(base64.b64decode(data)))
                 for key,data in SAMPLES.items()}
        def save(key, data):
            path = str(Path(self.folder.name)/(key+'.wav'))
            with wave.open(path,'wb') as wav:
                wav.setparams((1,2,16000,0,'NONE','not compressed'))
                wav.writeframes(data)
            self.files[key] = path
        crowd = clips['crowd']
        whistle = clips['whistle']
        short = crowd[:25600]
        fade = b''.join(struct.pack('<h',int(v*(1-i/3200)))
                        for i,(v,) in enumerate(struct.iter_unpack('<h',short[-6400:])))
        save('goal',short[:-6400]+fade)
        save('streak',crowd)
        save('start',whistle)
        save('miss',clips['miss'])
        save('finish',whistle+bytes(2400)+whistle)

    def stop(self):
        try:
            if self.windows:
                import winsound
                winsound.PlaySound(None,0)
            elif self.process is not None and self.process.poll() is None:
                self.process.terminate()
                self.process.wait(timeout=.2)
        except (OSError,RuntimeError,subprocess.TimeoutExpired):
            pass

    def play(self,key):
        if not self.enabled or not self.available:
            return
        try:
            if not self.files:
                self.prepare()
            self.stop()
            if self.windows:
                import winsound
                winsound.PlaySound(self.files[key],winsound.SND_FILENAME|winsound.SND_ASYNC|winsound.SND_NODEFAULT)
            else:
                self.process=subprocess.Popen([self.player,self.files[key]],stdout=subprocess.DEVNULL,
                                              stderr=subprocess.DEVNULL)
        except (OSError,RuntimeError,ImportError,wave.Error):
            self.available=False

    def close(self):
        self.stop()
        if self.folder:
            self.folder.cleanup()


class Game:
    def __init__(self,root):
        root.title('Away Days   /   Premier League Quiz')
        root.resizable(False,False)
        self.c=tk.Canvas(root,width=800,height=640,bg=INK,highlightthickness=0)
        self.c.pack()
        self.sound=MatchSound()
        root.protocol('WM_DELETE_WINDOW',lambda: self.shutdown(root))
        self.best=0
        self.pairs_only=False
        self.timed=True
        self.buttons=[]
        self.timer=self.fx=None
        self.entry=tk.Entry(self.c,font=('Arial',-24,'bold'),bg=PAPER,fg=INK,
                            insertbackground=VIOLET,justify='center',relief='flat',highlightthickness=0)
        self.c.bind('<Button-1>',self.click)
        self.c.bind('<Motion>',self.hover)
        self.c.bind('<Leave>',lambda e:self.highlight(None))
        for key in ('<Return>','<KP_Enter>'):
            root.bind(key,self.enter)
        self.home()

    def shutdown(self,root):
        self.sound.close()
        root.destroy()

    def sound_control(self,x=636,y=581):
        def status():
            if not self.sound.available:
                return 'No audio'
            return 'Sound on' if self.sound.enabled else 'Sound off'
        def toggle():
            if not self.sound.available:
                return
            self.sound.enabled=not self.sound.enabled
            if not self.sound.enabled:
                self.sound.stop()
            self.c.itemconfigure(title,text=status())
            self.c.itemconfigure(slash,state='hidden' if self.sound.enabled else 'normal')
        self.button(x,y,128,36,'',toggle,CARD)
        self.poly(AQUA,x+13,y+14,x+19,y+14,x+26,y+8,x+26,y+28,x+19,y+22,x+13,y+22)
        slash=self.c.create_line(x+12,y+7,x+31,y+29,fill=ROSE,width=3,
            state='hidden' if self.sound.enabled and self.sound.available else 'normal')
        title=self.label(x+78,y+18,status(),14,PAPER)

    def enter(self,event):
        if self.page=='quiz':
            self.submit()
        elif self.page=='answer':
            # A double press must not skip the answer screen.
            if monotonic()-self.answered>=.5:
                self.advance()
        elif self.page=='home':
            self.start(True)
        else:
            self.start(self.timed)
        return 'break'

    def clear(self,page):
        for handle in (self.fx,self.timer):
            if handle is not None:
                self.c.after_cancel(handle)
        self.fx=self.timer=None
        self.page=page
        self.buttons.clear()
        self.c.delete('all')
        self.c.configure(cursor='')
        self.c.focus_set()

    def label(self,x,y,text,size=15,colour=PAPER,anchor='center',display=False):
        return self.c.create_text(x,y,text=text,anchor=anchor,fill=colour,
            font=('Arial Black' if display else 'Arial',-size,'bold'))

    def poly(self,colour,*xy):
        return self.c.create_polygon(*xy,fill=colour,outline='')

    def rect(self,x,y,w,h,colour,r=14):
        r=min(r,w/2,h/2)
        return self.c.create_polygon(x+r,y,x+w-r,y,x+w,y,x+w,y+r,x+w,y+h-r,x+w,y+h,
            x+w-r,y+h,x+r,y+h,x,y+h,x,y+h-r,x,y+r,x,y,fill=colour,
            outline=colour,width=2,smooth=True,splinesteps=16)

    def circle(self,x,y,r,fill):
        return self.c.create_oval(x-r,y-r,x+r,y+r,fill=fill,outline='')

    def button(self,x,y,w,h,text,action,fill=CITRON):
        self.rect(x,y+5,w,h,'#090622')
        item=self.rect(x,y,w,h,fill)
        self.buttons.append((x,y,x+w,y+h,item,fill,action))
        if text:
            self.label(x+w/2,y+h/2,text,17,PAPER if fill==CARD else INK,display=True)

    def highlight(self,active):
        for *_,item,fill,action in self.buttons:
            self.c.itemconfigure(item,outline=PAPER if active==item else fill,width=4 if active==item else 2)
        self.c.configure(cursor='hand2' if active else '')

    def hover(self,e):
        self.highlight(next((i for x,y,X,Y,i,_,_ in self.buttons if x<=e.x<=X and y<=e.y<=Y),None))

    def click(self,e):
        for x,y,X,Y,_,_,action in self.buttons:
            if x<=e.x<=X and y<=e.y<=Y:
                action()
                return

    def star(self,x,y,r,colour):
        self.poly(colour,x,y-r,x+r*.24,y-r*.22,x+r,y,x+r*.24,y+r*.22,
                  x,y+r,x-r*.24,y+r*.22,x-r,y,x-r*.24,y-r*.22)

    def ball(self,x,y,r):
        self.circle(x,y+r*.08,r*1.06,INK)
        self.circle(x,y,r,'#bcb8ff')
        self.circle(x-r*.07,y-r*.08,r*.89,PAPER)
        def pt(angle,dist):
            return (x+r*dist*cos(angle),y+r*dist*sin(angle))
        angles=[i*2*pi/5-1.25 for i in range(5)]
        self.poly(INK,*[v for a in angles for v in pt(a,.38)])
        for a in angles:
            self.c.create_line(*pt(a,.34),*pt(a,.76),fill=INK,width=max(1,r*.045))
            self.poly(INK,*pt(a,.68),*pt(a-.36,.86),*pt(a-.27,.97),*pt(a,1),
                      *pt(a+.27,.97),*pt(a+.36,.86))

    def burst(self,x,y):
        rng=random.Random(9)
        bits=[]
        for i in range(38):
            vx=rng.uniform(-9,9)
            vy=rng.uniform(-11,-3)
            item=self.c.create_line(x,y,x+vx,y+vy,width=4,fill=[GOLD,AQUA,ROSE,CITRON][i%4])
            bits.append((item,vx,vy))
        def step(t):
            self.fx=None
            for item,vx,vy in bits:
                if t>=31:
                    self.c.delete(item)
                else:
                    self.c.move(item,vx,vy+t*.52)
            if t<31:
                self.fx=self.c.after(22,step,t+1)
        step(0)

    def banner(self,h):
        self.poly(VIOLET,0,0,800,0,800,h,0,h)
        for x in range(360,1000,74):
            self.poly('#7854ff',x,0,x+25,0,x-h*.67,h,x-h*.67-25,h)
        self.poly(ROSE,800,0,800,h,555,h,714,0)
        self.poly(AQUA,0,h-8,800,h-25,800,h,0,h)
        self.poly(INK,0,h,800,h-12,800,h+2,0,h+2)

    def home(self):
        self.clear('home')
        self.banner(251)
        self.label(47,39,'PREMIER LEAGUE    /    TRIVIA',15,CITRON,'w',True)
        for y,word,colour in [(99,'AWAY',PAPER),(175,'DAYS',CITRON)]:
            self.label(48,y+6,word,94,INK,'w',True)
            self.label(42,y,word,94,colour,'w',True)
        for i,shade in enumerate([CITRON,PAPER,AQUA]):
            y=124+i*29
            self.poly(shade,399-i*19,y,608,y-63,616,y-34,426-i*19,y+5)
        self.ball(620,112,88)
        for x,y,r,c in [(467,48,18,PAPER),(739,60,23,CITRON),(505,192,16,CITRON),(723,183,12,PAPER)]:
            self.star(x,y,r,c)
        self.label(42,279,'PICK YOUR GAME',15,PAPER,'w',True)
        self.label(758,279,f'Session best   {self.best} pts',15,AQUA,'e')
        for i,(title,desc) in enumerate([('Mixed quiz','Club pairs, goals and records'),('Played for both','15 Big Six pairings')]):
            x=42+368*i
            selected=i==self.pairs_only
            bg=(AQUA if i else ROSE) if selected else CARD
            fg=INK if selected else PAPER
            self.button(x,306,348,114,'',lambda i=i:self.mode(bool(i)),bg)
            if i:
                self.shirt(x+41,353,'Chelsea',1.08)
                self.shirt(x+61,370,'Arsenal',1.08)
            else:
                self.ball(x+47,361,28)
                self.star(x+70,336,10,CITRON)
            self.label(x+92,349,title,20,fg,'w',True)
            self.label(x+92,379,desc,14,fg if selected else SOFT,'w')
            self.circle(x+321,330,10,fg)
            self.circle(x+321,330,7,bg)
            if selected:
                self.circle(x+321,330,4,fg)
        self.label(400,461,'Five rounds. Type one answer per clue. Rarer answers earn more points.',16)
        self.button(42,499,348,64,'Kick off   •   20s per round',lambda:self.start(True))
        self.button(410,499,348,64,'Play untimed',lambda:self.start(False),CARD)
        self.label(42,600,'HAT-TRICK BONUS     +30 pts for three correct answers in a row',14,GOLD,'w')
        self.sound_control()

    def mode(self,pairs):
        self.pairs_only=pairs
        self.home()

    def shirt(self,x,y,name,scale=1):
        main,trim = kits[name]
        if name=='Liverpool':
            main,trim='#cc1236','#ffda77'
        if name=='Man United':
            trim=INK
        def poly(points,colour):
            self.c.create_polygon(*[v*scale+(x if i%2==0 else y) for i,v in enumerate(points)],fill=colour)
        poly([-10,-18,-24,-10,-19,1,-13,-2,-13,19,13,19,13,-2,19,1,24,-10,10,-18,5,-19,-5,-19],main)
        if name in stripes:
            for k in (-9,0,9):
                poly([k-2,-16,k+2,-16,k+2,19,k-2,19],trim)
        elif name=='Blackburn Rovers':
            poly([0,-17,12,-17,12,19,0,19],trim)
        elif name=='QPR':
            for k in (-9,1,11):
                poly([-13,k,13,k,13,k+5,-13,k+5],trim)
        for sign in (-1,1):
            if name=='Arsenal':
                poly([sign*12,-17,sign*24,-10,sign*19,1,sign*13,-2],PAPER)
            poly([sign*24,-10,sign*19,1,sign*16,0,sign*21,-12],trim)
        poly([-7,-19,0,-11,7,-19],trim)
        poly([-5,-19,0,-14,5,-19],NAVY)

    def start(self,timed):
        self.timed = timed
        self.score = self.streak = 0
        self.results = []
        self.sound.play("start")
        self.schedule = questions(self.pairs_only)
        self.advance()

    def advance(self):
        if not self.schedule:
            self.finish()
            return
        remember(self.schedule[-1])
        self.category,self.prompt,self.period,self.answers = self.schedule.pop()
        self.clear('quiz')
        self.top()
        role='MANAGER' if self.category=='Manager of the Season' else 'PLAYER'
        self.label(400,328,'CLUB NAME' if self.category=='Clubs' else role+' NAME   /   SURNAME ACCEPTED',13,AQUA,display=True)
        self.rect(81,357,638,66,VIOLET)
        self.rect(85,353,630,65,PAPER)
        self.entry.delete(0,'end')
        self.c.create_window(400,386,window=self.entry,width=583,height=44)
        self.entry.focus_set()
        self.button(85,448,155,57,'Pass',lambda:self.choose(''),CARD)
        self.button(260,448,455,57,'Submit answer   →',self.submit)
        hint={'Scored for both':'Only Premier League goals count. Loan spells qualify.',
              'Played for both':'Premier League appearances count, including loans.'}
        self.label(400,547,hint.get(self.category,'One guess per round. Check the dates above.'),15,SOFT)
        self.label(85,599,'10–80 pts per answer     •     Hat-trick bonus +30',15,GOLD,'w')
        self.sound_control()
        if self.timed:
            self.end=monotonic()+20
            self.tick()

    def top(self):
        self.label(35,34,'AWAY DAYS',21,CITRON,'w',True)
        self.label(400,31,f'ROUND  {5-len(self.schedule)} / 5',14,PAPER,display=True)
        for i in range(5):
            col=AQUA if i<len(self.results) and self.results[i][2] else ROSE if i<len(self.results) else CITRON if i==len(self.results) and self.page=='quiz' else CARD
            self.rect(337+26*i,49,19,4,col)
        self.label(762,33,f'{self.score} PTS',20,GOLD,'e',True)
        self.rect(34,78,732,204,VIOLET,22)
        self.label(400,111,self.category.upper(),15,CITRON,display=True)
        if self.category in ('Played for both','Scored for both'):
            for x,team in zip((109,691),self.prompt.split(' for ')[1][:-1].split(' and ')):
                self.circle(x,174,47,'#4127ae')
                self.shirt(x,173,team,1.58)
        self.label(400,173,self.prompt,20 if len(self.prompt)>40 else 22,PAPER,display=len(self.prompt)<36)
        self.label(400,232,self.period,15,PAPER)
        self.label(56,109,'STREAK',12,PAPER,'w',True)
        for i in range(3):
            self.circle(129+i*15,109,5,GOLD if i<self.streak else '#37219a')
        if self.page=='quiz':
            self.clock=self.label(741,109,'20s' if self.timed else 'Untimed',16,PAPER,'e',True)
            if self.timed:
                self.c.create_rectangle(55,263,745,269,fill=INK,outline='')
                self.bar=self.c.create_rectangle(55,263,745,269,fill=CITRON,outline='')

    def submit(self):
        if self.page=='quiz' and self.entry.get().strip():
            self.choose(self.entry.get().strip())

    def tick(self):
        self.timer=None
        remaining=self.end-monotonic()
        if remaining<=0:
            self.choose(None)
            return
        self.c.coords(self.bar,55,263,55+690*remaining/20,269)
        self.c.itemconfigure(self.bar,fill=ROSE if remaining<5 else CITRON)
        self.c.itemconfigure(self.clock,text=f'{ceil(remaining)}s')
        self.timer=self.c.after(70,self.tick)

    def choose(self,raw):
        if self.page!='quiz':
            return
        self.clear('answer')
        if self.timed and monotonic()>=self.end:
            raw = None
        name = match(raw or '',self.answers)
        correct = name in self.answers
        self.streak = self.streak+1 if correct else 0
        bonus = 30 if self.streak==3 else 0
        if bonus:
            self.streak = 0
        gain = points(name)+bonus if correct else 0
        self.sound.play("streak" if bonus else "goal" if correct else "miss")
        self.score += gain
        reply = name if correct else (raw or ('Time expired' if raw is None else 'Passed'))
        summary=self.category
        if self.category in ('Played for both','Scored for both'):
            summary=self.prompt.split(' for ')[1][:-1].replace(' and ',' + ')
        self.results.append((summary,reply,gain))
        self.top()
        accent=AQUA if correct else ROSE
        self.rect(34,301,732,92,accent)
        verdict='HAT-TRICK!   +30 BONUS' if bonus else 'GOAL!' if correct else 'TIME UP' if raw is None else 'PASSED' if not raw else 'OFF TARGET'
        self.label(56,324,verdict,14,INK,'w',True)
        self.label(56,360,reply[:29],18 if len(reply)>21 else 22,INK,'w')
        if correct:
            self.label(535,350,self.answers[name],15,INK)
        self.label(742,348,f'+{gain}',29,INK,'e',True)
        self.label(43,421,'TOP ANSWERS',14,CITRON,'w',True)
        self.label(757,421,f'{len(self.answers)} valid answers',14,SOFT,'e')
        choices=list(self.answers)
        random.shuffle(choices)
        for i,n in enumerate(sorted(choices,key=points,reverse=True)[:3]):
            y=454+36*i
            self.label(46,y,str(i+1),14,AQUA,'w',True)
            self.label(80,y,n,16,PAPER,'w')
            self.label(499,y,self.answers[n],14,SOFT)
            self.label(755,y,f'{points(n)} pts',15,GOLD,'e',True)
        self.sound_control(636,570)
        self.button(200,562,400,53,'Next round   →' if self.schedule else 'See results   →',self.advance)
        if correct:
            self.burst(682,351)
        self.answered=monotonic()

    def finish(self):
        self.clear('finish')
        self.sound.play('finish')
        self.best=max(self.best,self.score)
        wins=sum(g>0 for _,_,g in self.results)
        self.banner(205)
        self.label(46,38,'FULL TIME    /    AWAY DAYS',16,CITRON,'w',True)
        self.label(44,100,f'{self.score} PTS',65,PAPER,'w',True)
        self.label(48,159,f'{wins} of 5 correct     •     Session best   {self.best} pts',17,PAPER,'w')
        for x,y in [(527,53),(719,132),(714,42),(530,149)]:
            self.star(x,y,15,CITRON)
        self.ball(625,93,64)
        self.sound_control(336,211)
        self.label(43,233,'MATCH REPORT',15,AQUA,'w',True)
        self.label(758,233,'PERFECT GAME!' if wins==5 else 'BIG SIX' if self.pairs_only else 'MIXED QUIZ',14,GOLD,'e',True)
        for i,(category,reply,gain) in enumerate(self.results):
            y=277+i*55
            self.rect(42,y-22,716,45,CARD)
            self.circle(69,y,12,AQUA if gain else ROSE)
            self.label(69,y,str(i+1),13,INK)
            self.label(98,y,category,14,SOFT,'w')
            self.label(323,y,reply[:26],16,PAPER,'w')
            self.label(737,y,f'+{gain}',16,AQUA if gain else ROSE,'e',True)
        self.button(42,554,348,58,'Play again',lambda:self.start(self.timed))
        self.button(410,554,348,58,'Main menu',self.home,CARD)
        if wins>=3:
            self.burst(619,93)


if __name__=='__main__':
    window=tk.Tk()
    Game(window)
    window.mainloop()
