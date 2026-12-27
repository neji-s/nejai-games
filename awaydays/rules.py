"""Game rules: matching answers, scoring and drawing questions."""
import json
import random
import unicodedata
from collections import Counter
from pathlib import Path

from .question_data import bank, counts, names, records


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


history_file=Path(__file__).resolve().parent.parent/'.away_days_history.json'  # Beside away_days.py.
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
