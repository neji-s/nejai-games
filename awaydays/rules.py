"""Game rules: matching answers, scoring, drawing questions and the daily match."""
import datetime
import json
import random
import unicodedata
from functools import lru_cache
from pathlib import Path

from .question_data import bank as every_question, clubs, managers, names, players

TIERS = [(100,'Only the away end knows'),(85,'Puskas worthy'),(60,'Worldie'),(30,'Solid finish'),(0,'Tap-in')]
# How often each kind of question comes up in a mixed match.
WEIGHTS = {'In the dugout':6,'Time machine':5,'Around the world':5,'Wore the shirt':4,'Season scorers':3,'Career totals':3,
           'On the scoresheet':3,'Blink and you missed it':3,'Seeing red':3,'First names':3,'Safe hands':2,
           'Played for both':3,'Scored for both':2,'Wrong end':1,'Hat-trick heroes':2,'A to Z':2,'Well travelled':2,'Clubs':1,'Silverware':1,'One-club players':1}
FIRST_DAILY = datetime.date(2026,12,27)


@lru_cache(maxsize=None)
def clean(s):
    return ''.join(ch for ch in unicodedata.normalize('NFKD',s.casefold().translate(str.maketrans({'ø':'o','ł':'l','đ':'d','ð':'d','æ':'ae','ı':'i'}))) if ch.isalnum())


# Other names people type, and the name in the player list.
aliases = {}
for n,short in names.items():
    aliases[clean(n)] = aliases[clean(short)] = n
    if n.split()[0] not in ('Manchester','Sheffield','West') and n.split()[-1] in ('City','United','Town','Rovers','County','Wanderers','Athletic','Albion'):
        aliases[clean(n.split()[0])] = n
for person,variants in {
    'Erling Haaland':'haland|erling haland|erling braut haaland|erling braut haland',
    'Sergio Agüero':'kun aguero|sergio kun aguero','Andrew Cole':'andy cole',
    'Kevin De Bruyne':'kdb','Virgil van Dijk':'vvd','Cristiano Ronaldo':'cr7',
    'Son Heung-Min':'son|heung min son|sonny','Mohamed Salah':'mo salah|mohammed salah',
    'Alisson Becker':'alisson','Ederson':'ederson moraes','Ruud van Nistelrooij':'ruud van nistelrooy|van nistelrooy|nistelrooy|rvn',
    'Trent Alexander-Arnold':'taa|trent','Robin van Persie':'rvp',
    'Juninho Paulista':'juninho','Freddie Ljungberg':'fredrik ljungberg',
    'Cesc Fàbregas':'cesc','Jimmy Floyd Hasselbaink':'jfh|jimmy hasselbaink','Pierre-Emerick Aubameyang':'auba',
    'Steven Gerrard':'stevie g','Kepa Arrizabalaga':'kepa','Matthew Le Tissier':'matt le tissier|le tiss',
    'Geremi Sorele Nijtap Fotso':'geremi','Park Ji-Sung':'park|ji sung park','Chicharito':'javier hernandez|chicharito hernandez',
    'Ki Sung-Yueng':'ki|sung yueng ki','Paul Gascoigne':'gazza','Dele Alli':'dele','Danny Welbeck':'daniel welbeck',
    'Emiliano Martínez':'emi martinez','Kanu':'nwankwo kanu','Yakubu':'yakubu aiyegbeni',
    'Alex Ferguson':'fergie|saf|sir alex|sir alex ferguson','Pep Guardiola':'pep','José Mourinho':'the special one',
    'Kenny Dalglish':'sir kenny dalglish|king kenny','Bobby Robson':'sir bobby robson|sir bobby',
    'Sam Allardyce':'big sam','Mauricio Pochettino':'poch','Jürgen Klopp':'juergen klopp|kloppo',
    'Nuno Espírito Santo':'nuno','Louis van Gaal':'lvg','Osvaldo Ardiles':'ossie ardiles',
    'Manchester United':'man utd|manchester utd|man u|mufc','Manchester City':'mcfc',
    'Nottingham Forest':'forest|notts forest|nottm forest','Aston Villa':'villa',
    'Tottenham Hotspur':'tottenham','Brighton & Hove Albion':'brighton and hove albion',
    'Sheffield United':'sheffield utd|sheff united','West Bromwich Albion':'wba',
    'Newcastle United':'newcastle utd','West Ham United':'west ham utd','Crystal Palace':'palace',
}.items():
    for v in variants.split('|'):
        aliases[clean(v)] = person

# First names people swap freely.
SAME = {name:group.split()[0] for group in ('andrew andy','anthony tony','benjamin ben','christopher chris',
    'daniel danny dan','david dave','edward eddie ed','gareth gaz','gregory greg','james jamie jim jimmy',
    'jonathan jon jonny john','joseph joe joey','joshua josh','kenneth ken kenny','lawrence lawrie',
    'leonard lee len','matthew matt matty','michael mike mick micky','nathaniel nathan nat','nicholas nick nicky',
    'oliver ollie','patrick pat paddy','peter pete','philip phillip phil','rafael rafa','raymond ray','richard rich ricky dick',
    'robert rob robbie bob bobby','ronald ron ronnie','samuel sam sammy','stephen steven steve stevie',
    'stuart stewart stu','terence terry','thomas tom tommy','timothy tim','william will bill billy willie',
    'zachary zak zach') for name in group.split()}


@lru_cache(maxsize=None)
def familiar(s):
    """Clean a name after replacing a short first name, so Matt and Matthew agree."""
    first,_,rest=s.strip().partition(' ')
    return SAME.get(clean(first),clean(first))+' '+clean(rest) if clean(rest) else ''


# Points for each kind of answer. Someone can be a famous player but a forgotten manager.
scores = {'player':{},'manager':{clean(m['name']):m['points'] for m in managers},
          'club':{clean(n):c['points'] for n,c in clubs.items()}}
for p in players:
    # Where players share a name, the more famous one sets the points.
    scores['player'].setdefault(clean(p['name']),p['points'])


@lru_cache(maxsize=None)
def endings(n):
    """Return each way to shorten a full name to a surname."""
    words=n.split()
    return {clean(''.join(words[i:])) for i in range(1,len(words))}


def match(s, answers, kind='player'):
    key=clean(s)
    if not key:
        return None
    person=clean(aliases.get(key,key))
    for n in answers:
        if key==clean(n):
            return n
    # Only relax the first name if this is not already another player's exact name.
    nickname=familiar(s) if key not in scores[kind] else ''
    found=[]
    for n in answers:
        if kind=='club':
            if n==aliases.get(key) or (key.endswith('fc') and n==aliases.get(key[:-2])):
                return n
        elif person==clean(n) or key in endings(n) or (nickname and nickname==familiar(n)):
            found.append(n)
    # A surname can fit several answers. Award the least famous.
    return max(found,key=lambda n:points(n,kind),default=None)


def letters(key):
    """Which letters a key uses, as bits. Comparing these is a quick way to rule names out."""
    bits=0
    for ch in key:
        bits|=1<<ord(ch)%32
    return bits


@lru_cache(maxsize=None)
def spellings(kind):
    """Every way to spell each known name: (key, letters, name to suggest, points).

    The second list ignores differences such as Matt and Matthew. Names come from the whole game
    rather than one question, so a suggestion never hints at whether an answer is right.
    """
    everyone=clubs if kind=='club' else [p['name'] for p in (managers if kind=='manager' else players)]
    full,last={},{}
    for n in everyone:
        full[clean(n)]=min(n,full.get(clean(n),n))
    for key,n in full.items():
        words=n.split()
        for i in range(1,len(words) if kind!='club' else 0):
            last.setdefault(clean(''.join(words[i:])),{})[key]=' '.join(words[i:])
    plain={key:(n,points(n,kind)) for key,n in full.items()}
    for key,owners in last.items():
        # A shared surname is suggested on its own, since the player didn't say which one they meant.
        name=min(owners.values()) if len(owners)>1 else full[next(iter(owners))]
        plain.setdefault(key,(name,min(scores[kind][o] for o in owners)))
    for key,n in aliases.items():
        if clean(n) in full:
            plain.setdefault(key,(full[clean(n)],points(n,kind)))
    return ([(key,letters(key),n,p) for key,(n,p) in plain.items()],
            [(familiar(n),letters(familiar(n)),n,points(n,kind)) for n in full.values() if familiar(n) and kind!='club'])


@lru_cache(maxsize=None)
def known():
    """Everything that is already the right spelling of someone or somewhere."""
    # A first name alone isn't an answer, but it isn't a typo either.
    first={clean(p['name'].split()[0]) for p in players+managers}
    return first|{key for kind in scores for group in spellings(kind) for key,*_ in group}


def slips(a, b, most):
    """Count the letters added, missed, changed or swapped between two keys, giving up beyond most."""
    older,old=[],list(range(len(b)+1))
    for i,ch in enumerate(a,1):
        new=[i]
        for j,other in enumerate(b,1):
            cost=min(old[j]+1,new[-1]+1,old[j-1]+(ch!=other))
            if i>1 and j>1 and ch==b[j-2] and a[i-2]==other:
                cost=min(cost,older[j-2]+1)
            new.append(cost)
        if min(new)>most:
            return most+1
        older,old=old,new
    return old[-1]


def suggest(s, kind='player'):
    """Return up to three names someone may have misspelt. A name that exists has no suggestions."""
    typed=(clean(s),familiar(s))
    if len(typed[0])<4 or known()&set(typed):
        return []
    best={}
    for key,group in zip(typed,spellings(kind)):
        if not key:
            continue
        most=1 if len(key)<5 else 2 if len(key)<11 else 3
        mine=letters(key)
        for other,theirs,n,p in group:
            if abs(len(other)-len(key))<=most and bin(mine&~theirs).count('1')<=most and bin(theirs&~mine).count('1')<=most:
                gap=slips(key,other,most)
                # Two slips in a short name are only believable if it starts the same way.
                if gap<=most and gap<len(other)/2 and (gap<2 or len(key)>5 or key[0]==other[0]):
                    # Closest first, then those that start the same way, then the best known.
                    rank=(gap,key[0]!=other[0],p,n)
                    best[n]=min(rank,best.get(n,rank))
    order=sorted(best.values())
    return [n for gap,_,_,n in order if gap<=order[0][0]+1][:3]


def points(n, kind='player'):
    return scores[kind][clean(n)]


def tier(value):
    return next(name for least,name in TIERS if value>=least)


def full_scale(q):
    """Say whether a question has at least one answer in every tier."""
    return {tier(points(n,q.kind)) for n in q.answers}=={name for _,name in TIERS}


# Only questions where every tier can be reached are asked. Some categories have none.
bank = {category:kept for category,group in every_question.items() if (kept:=[q for q in group if full_scale(q)])}


folder=Path(__file__).resolve().parent.parent  # Beside away_days.py.
history_file=folder/'.away_days_history.json'
daily_file=folder/'.away_days_daily.json'
try:
    history=json.loads(history_file.read_text(encoding='utf-8'))
    if not isinstance(history,list) or not all(isinstance(h,str) for h in history):
        history=[]
except (OSError,ValueError):
    history=[]


def pick(options, rng):
    return options[int(rng.random()*len(options))]


def draw(categories, rng, seen):
    """Draw one question per category, avoiding repeated clubs and recent questions."""
    rank={k:i for i,k in enumerate(seen)}
    out,worn=[],set()
    for category in categories:
        fresh=[q for q in bank[category] if not worn&set(q.clubs)] or bank[category]
        oldest=min(rank.get(q.prompt,-1) for q in fresh)
        q=pick([q for q in fresh if rank.get(q.prompt,-1)==oldest],rng)
        out.append(q)
        worn.update(q.clubs)
    return out


def mixture(rng):
    """Return five different kinds of question."""
    chosen=[]
    while len(chosen)<5:
        choices=[c for c in WEIGHTS if c in bank and c not in chosen]
        chosen.append(pick([c for c in choices for _ in range(WEIGHTS[c])],rng))
    return chosen


def questions(mode='mixed', today=None):
    """Return five questions. The daily match is the same for everyone on that date."""
    if mode=='daily':
        rng=random.Random(f'Away Days {daily_number(today)}')
        return draw(mixture(rng),rng,[])
    return draw(mixture(random),random,history)


def remember(q):
    if q.prompt in history:
        history.remove(q.prompt)
    history.append(q.prompt)
    try:
        history_file.write_text(json.dumps(history),encoding='utf-8')
    except OSError:
        pass  # A read-only folder still permits in-session rotation.


def daily_number(today=None):
    return ((today or datetime.date.today())-FIRST_DAILY).days+1


def daily_result(today=None):
    """Return today's finished daily match, or None if it has not been played."""
    try:
        saved=json.loads(daily_file.read_text(encoding='utf-8'))
        if saved['number']==daily_number(today) and len(saved['results'])==5:
            return int(saved['score']),[(str(a),str(b),int(c),int(d)) for a,b,c,d in saved['results']]
    except (OSError,ValueError,KeyError,TypeError):
        pass
    return None


def save_daily(number, score, results):
    try:
        daily_file.write_text(json.dumps({'number':number,'score':score,'results':results}),encoding='utf-8')
    except OSError:
        pass
