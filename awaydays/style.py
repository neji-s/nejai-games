"""Colours shared by every screen."""

INK, SURFACE, RAISED, LINE = '#0f1215', '#1b2025', '#2a3138', '#2c333a'
WHITE, SOFT = '#ffffff', '#a3abb3'
GOAL, MISS = '#27d17f', '#ff6470'

# Main and trim colour for each club.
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
    ('8b243e fcb042','Bradford City'), ('e52743 ffffff','Nottm Forest'),
    ('0e63ad ffffff','Huddersfield Town|Reading|Oldham Athletic'), ('f5a12d 151822','Hull City'),
    ('d9202e ffffff','Barnsley|Swindon Town'), ('1f5fc4 ffffff','Cardiff City')
]:
    for team in teams.split('|'):
        kits[team] = ['#'+colour for colour in colours.split()]
# Three clubs in red need telling apart when they meet.
kits['Liverpool'] = ['#8f0d24','#ffda77']
kits['Man United'] = ['#c4122f','#151822']
kits['Arsenal'] = ['#ee3338','#ffffff']
SCARVES = ['Man City','Newcastle','Arsenal','Everton','Wolves','Aston Villa','Spurs','Brighton','Watford',
           'Crystal Palace','Liverpool','Norwich City','Chelsea','Leeds United','Blackpool','West Ham']


def readable(colour):
    """Return white where it is clear enough on this colour, otherwise black."""
    def light(c):
        c=int(c,16)/255
        return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
    level=.2126*light(colour[1:3])+.7152*light(colour[3:5])+.0722*light(colour[5:])
    return WHITE if 1.05/(level+.05)>=3.6 else INK


def blend(a,b,amount):
    return '#'+''.join(f'{round(int(a[i:i+2],16)*(1-amount)+int(b[i:i+2],16)*amount):02x}' for i in (1,3,5))
