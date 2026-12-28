"""The home screen's away day: front door, train, pub, turnstile, away end, goal.

Everything is worked out from the time since the journey began, so it can loop without rebuilding.
World positions are in pixels and the fan always walks to the right.
"""
import random
from math import cos, pi, sin
from time import monotonic

from .stage import Player
from .style import INK, SCARVES, WHITE, blend, kits, readable

W, FLOOR, BASE = 960, 430, 462      # The street is at FLOOR and the menu starts at BASE.
SCALE = 50                          # Pixels in a metre.
DOOR, PLATFORM, ARRIVAL, GATE, STEPS, TERRACE = 430, 1230, 4950, 6130, 6540, 6840
RISE = 150                          # Height of the top of the steps.
# When things happen, in seconds. tools/make_sounds.py uses these too.
OPENS, LEAVES_HOME, TRAIN_IN, BOARDS, DEPARTS, ARRIVES, ALIGHTS = .5, 1.0, 5.2, 5.8, 6.4, 11.2, 11.7
AT_GATE, THROUGH, AT_STEPS, AT_TOP, IN_PLACE, SCORES, WIPE, LENGTH = 17.1, 17.9, 19.9, 21.5, 22.1, 24.4, 29.2, 30.4
PATH = [(0,DOOR),(LEAVES_HOME,DOOR),(5.3,PLATFORM),(ALIGHTS,PLATFORM),(AT_GATE,GATE-26),(THROUGH-.3,GATE-22),(THROUGH+.2,GATE+44),
        (AT_STEPS,STEPS),(AT_TOP,TERRACE),(IN_PLACE,TERRACE+82)]


def smooth(s):
    s=max(0,min(1,s))
    return s*s*(3-2*s)


def train_at(t):
    """Where the train's door is."""
    if t<TRAIN_IN:
        s=max(0,(t-2.9)/(TRAIN_IN-2.9))
        return PLATFORM-2300*(1-s)**2.2
    return PLATFORM+(ARRIVAL-PLATFORM)*smooth((t-DEPARTS)/(ARRIVES-DEPARTS))


def walk(t,keys=PATH):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t<b:
            return x+(y-x)*max(0,(t-a)/(b-a))
    return keys[-1][1]


def fan_at(t):
    if BOARDS<=t<ALIGHTS:
        return train_at(t)
    if t>=ALIGHTS:
        # Off the train and on through the town.
        return walk(t,[(ALIGHTS,ARRIVAL),*PATH[4:]])
    return walk(t)


def floor_at(x):
    """Height of the ground: flat, up the steps, then down the terrace."""
    if x<STEPS:
        return 0
    if x<TERRACE:
        return RISE*(x-STEPS)/(TERRACE-STEPS)
    return max(20,RISE-(x-TERRACE)//40*17)


def camera_at(t):
    ahead=480-190*smooth((t-20.2)/2.6)
    return sum(fan_at(t+d) for d in (-.45,-.3,-.15,0,.15,.3,.45))/7-ahead


class SideView:
    """Stands in for the 3D stage, so that players can be drawn from the side."""

    eye=(0,0,900)

    def __init__(self,game):
        self.g,self.c=game,game.c
        self.shade='#151a20'
        self.cam,self.floor=0,0

    def project(self,x,y,z):
        return x*SCALE-self.cam,FLOOR+z*9-self.floor-y*SCALE

    def depth(self,x,z):
        return 20-z

    def zoom(self,depth):
        return SCALE


class Fan(Player):
    """A supporter in club colours, jeans and a scarf."""

    def __init__(self,club,where,acts=(),z=0,look=1,jeans='#33476b',**kwargs):
        shirt,trim=kits[club]
        super().__init__((shirt,trim,jeans,jeans),[(0,0,z)],acts,**kwargs)
        self.where,self.z,self.look,self.jeans=where,z,look,jeans
        self.scarf=None
        self.colours=(shirt,trim) if trim!=shirt else (shirt,WHITE)

    rides=False

    def at(self,t):
        return self.where(t)/SCALE,self.z

    def motion(self,t):
        x=(self.where(t+.04)-self.where(t-.04))/.08/SCALE
        return (x if abs(x)<7 else 0),0

    def build(self,view):
        super().build(view)
        c=view.c
        for (thigh,_,shoe),colour in zip(self.legs,(blend(self.jeans,INK,.25),self.jeans)):
            c.itemconfigure(thigh,fill=colour)
            c.itemconfigure(shoe,fill='#e8edf2')
        self.scarf=[c.create_line(0,0,0,0,fill=colour,capstyle='butt',joinstyle='round') for colour in self.colours]

    def show(self,c,state):
        changed=self.items!=state
        super().show(c,state)
        if changed:
            for item in self.scarf:
                c.itemconfigure(item,state=state)

    def step(self,view,t,dt):
        x=self.where(t)
        if not -90<x-view.cam<W+90:
            self.show(view.c,'hidden') if self.items else None
            return
        # The floor of the train is a step up.
        view.floor=18 if self.rides and BOARDS<=t<ALIGHTS else floor_at(x)
        self.draw(view,t,dt,(x/SCALE+self.look,1,self.z))
        flat,c=self.flat,view.c
        up=any(at<=t and name=='cheer' for at,name in self.acts)
        neck=[(flat['shoulderl'][k]+flat['shoulderr'][k])/2 for k in (0,1)]
        head=flat['head']
        neck=[neck[0]+(head[0]-neck[0])*.4,neck[1]+(head[1]-neck[1])*.4]
        if up:
            # Held up between both hands.
            (a,b),(d,e)=flat['handl'],flat['handr']
            path=[a-17,b+13,a-12,b,d+12,e,d+17,e+13]
        else:
            speed=self.motion(t)[0]
            wave=sin(t*11+self.z)*3*min(1,speed)
            path=[neck[0]+7,neck[1]+1,neck[0]-6,neck[1]+1,neck[0]-13-speed*3,neck[1]+9-speed+wave,
                  neck[0]-17-speed*6,neck[1]+20-speed*3-wave]
        for item,width in zip(self.scarf,(9,3)):
            c.coords(item,*path)
            c.itemconfigure(item,width=width)
        self.stack=self.stack+self.scarf


class Journey:
    def __init__(self,game):
        self.g,self.c=game,game.c
        self.rng=random.Random(7)
        self.club=random.choice(SCARVES)
        self.shirt,self.trim=kits[self.club]
        self.view=SideView(game)
        self.layers={'far':[.12,0.0],'mid':[.38,0.0],'near':[1,0.0],'front':[1,0.0]}
        self.train_x=0.0
        self.sky=[self.c.create_rectangle(-9,i*39,W+9,i*39+40,outline='') for i in range(12)]
        self.sun=self.c.create_oval(0,0,0,0,fill='#ffe9b0',outline='')
        self.scenery()
        self.train()
        self.aboard=self.c.create_line(-9,-9,-9,-8)
        self.train_front()
        self.platforms()
        self.street=self.c.create_line(-9,-9,-9,-8)
        self.turnstile()
        self.people()
        self.effects()
        self.bars=[]
        for i in range(12):
            for colour in (kits[SCARVES[i]][0],kits[SCARVES[i]][1]):
                self.bars.append(self.c.create_polygon(0,0,0,0,0,0,fill=colour,outline=''))
        self.begin=self.last=monotonic()
        self.frame()

    # Building blocks. Every shape belongs to a layer, which slides past at its own speed.

    def box(self,x,y,X,Y,colour,layer='near',**kwargs):
        return self.c.create_rectangle(x,y,X,Y,fill=colour,outline='',tags=layer,**kwargs)

    def shape(self,colour,*xy,layer='near',**kwargs):
        return self.c.create_polygon(*xy,fill=colour,outline='',tags=layer,**kwargs)

    def oval(self,x,y,X,Y,colour,layer='near'):
        return self.c.create_oval(x,y,X,Y,fill=colour,outline='',tags=layer)

    def line(self,colour,width,*xy,layer='near'):
        return self.c.create_line(*xy,fill=colour,width=width,capstyle='round',tags=layer)

    def sign(self,x,y,text,size,back,colour=None,layer='near',pad=12):
        words=self.g.label(x,y,text,size,colour or readable(back),'center',tags=layer)
        a,b,d,e=self.c.bbox(words)
        self.c.tag_lower(self.box(a-pad,b-5,d+pad,e+5,back,layer),words)

    # Scenery

    def scenery(self):
        rng=self.rng
        for i in range(9):
            x=i*260-120
            self.shape('#4c6a83' if i%2 else '#54748d',x-60,FLOOR,x+60,300+i%3*22,x+230,285+i%2*30,x+430,FLOOR,layer='far',smooth=True)
        # Rooftops behind both towns, with fields between.
        x=-120
        while x<3500:
            if 520<x<1880:
                self.shape(rng.choice(['#4f8a55','#5a9860','#47804e']),x-120,FLOOR,x+20,350+rng.randrange(30),x+190,350+rng.randrange(30),x+330,FLOOR,
                           layer='mid',smooth=True)
                x+=150
            else:
                w,h=rng.randrange(60,110),rng.randrange(70,130)
                colour=rng.choice(['#3d4a5e','#445268','#374457'])
                self.box(x,FLOOR-h,x+w,FLOOR,colour,'mid')
                self.shape(colour,x-4,FLOOR-h,x+w/2,FLOOR-h-24,x+w+4,FLOOR-h,layer='mid')
                for k in range(3):
                    self.box(x+12+k*w/4,FLOOR-h+18,x+20+k*w/4,FLOOR-h+30,'#f4cf7a','mid')
                x+=w+6
        # The ground looms behind the second town.
        self.shape('#28323f',2400,FLOOR,2430,250,2470,232,3010,232,3050,250,3080,FLOOR,layer='mid')
        for x in (2420,3060):
            self.line('#3c4856',7,x,FLOOR,x,206,layer='mid')
            self.box(x-30,186,x+30,214,'#eef4f8','mid')
        self.ground()
        for i in range(5):
            self.house(-250+i*225,self.rng.choice(['#a4523d','#b5644a','#96503f']),i==3)
        for x in (300,760,5702):
            self.lamp(x)
        self.countryside()
        self.town()
        self.stadium()

    def ground(self):
        self.box(-400,FLOOR,1010,BASE+4,'#59626c')
        self.box(-400,FLOOR,1010,FLOOR+5,'#79838d')
        self.box(1010,FLOOR,5180,BASE+4,'#4d7a48')
        self.box(5180,FLOOR,9000,BASE+4,'#59626c')
        self.box(5180,FLOOR,9000,FLOOR+5,'#79838d')
        for x in range(1650,4700,46):
            self.box(x,FLOOR+3,x+26,FLOOR+8,'#6b5744')
        self.box(700,FLOOR-3,5300,FLOOR+2,'#a9b2ba')

    def house(self,x,brick,home):
        self.box(x,262,x+221,FLOOR,brick)
        self.shape('#39424d',x-6,264,x+22,206,x+200,206,x+228,264)
        self.box(x+158,184,x+184,226,blend(brick,INK,.2))
        for X,y in ((x+26,286),(x+140,286),(x+140,356)):
            self.box(X,y,X+54,y+44,'#f1ede2')
            self.box(X+4,y+4,X+50,y+40,'#f7cf74' if home or self.rng.random()<.5 else '#46586c')
            self.line('#f1ede2',3,X+27,y+3,X+27,y+41)
        if home:
            # A flag in the window leaves no doubt who lives here.
            self.box(x+144,290,x+190,326,self.shirt)
            self.box(x+144,303,x+190,313,self.trim)
            self.box(DOOR-26,346,DOOR+26,FLOOR,'#f1ede2')
            self.box(DOOR-21,351,DOOR+21,FLOOR,'#ffdf93')
            self.door=self.box(DOOR-21,351,DOOR+21,FLOOR,self.shirt)
        else:
            self.box(x+30,346,x+82,FLOOR,'#f1ede2')
            self.box(x+35,351,x+77,FLOOR,self.rng.choice(['#2f5f57','#31486e','#6b3440']))

    def lamp(self,x):
        self.line('#262d35',5,x,FLOOR,x,250,x+22,240)
        self.oval(x+12,234,x+38,250,'#ffe6a3')

    def countryside(self):
        rng=self.rng
        for _ in range(26):
            x,h=rng.randrange(1750,4650),rng.randrange(60,110)
            self.box(x-4,FLOOR-h*.5,x+4,FLOOR,'#5a4331')
            self.oval(x-h*.36,FLOOR-h-14,x+h*.36,FLOOR-h*.3,rng.choice(['#3c7a45','#346c3d','#4a8a4d']))
        for x in (2300,2370,2520,3500,3590,3640):
            self.oval(x,FLOOR-32,x+36,FLOOR-10,'#f2f1ea')
            self.oval(x+28,FLOOR-34,x+44,FLOOR-20,'#2b2b2b')
            for k in (8,26):
                self.line('#2b2b2b',3,x+k,FLOOR-12,x+k,FLOOR-2)

    def platforms(self):
        for x,name in ((PLATFORM-190,'HOME'),(ARRIVAL-190,'AWAY')):
            self.box(x-30,FLOOR,x+430,BASE+4,'#8b949c','front')
            self.box(x-30,FLOOR+5,x+430,FLOOR+9,'#f2c53d','front')
            for X in (x,x+400):
                self.box(X-4,232,X+4,FLOOR,'#2c5a52','front')
            self.shape('#2c5a52',x-40,236,x-20,214,x+420,214,x+440,236,layer='front')
            for i in range(24):
                self.shape('#e8efe9',x-40+i*20,236,x-20+i*20,236,x-30+i*20,248,layer='front')
            self.sign(x+300,268,name,19,'#1d2f57',WHITE,'front')

    def town(self):
        self.box(5400,250,5690,FLOOR,'#3c5a4c')
        self.shape('#2b333c',5392,252,5414,206,5676,206,5698,252)
        self.sign(5545,276,'THE OFFSIDE ARMS',21,'#1c2a24','#f3cf6d')
        for x in (5420,5510,5610):
            self.box(x,306,x+62,372,'#f8d98d')
            self.line('#2b4338',4,x+31,306,x+31,372)
        self.box(5420,382,5480,FLOOR,'#26392f')
        self.box(5712,276,5872,FLOOR,'#a9b8c4')
        self.shape('#2b333c',5706,278,5726,240,5858,240,5878,278)
        self.sign(5792,300,'CHIPPY',20,'#1f6fa8',WHITE)
        self.box(5732,326,5852,392,'#fbe7a9')
        # The burger van.
        self.box(5890,322,6050,412,'#f4efe4')
        self.box(5908,342,6000,378,'#3a2c26')
        for i in range(6):
            self.shape('#e04848' if i%2 else WHITE,5902+i*18,334,5920+i*18,334,5920+i*18,350,5902+i*18,350)
        self.sign(5970,396,'BURGERS',14,'#e04848',WHITE,pad=6)
        for x in (5922,6020):
            self.oval(x-15,FLOOR-32,x+15,FLOOR-2,'#20262d')

    def stadium(self):
        """A slice through the away end, with the pitch beyond it."""
        # The far stand and its floodlights.
        self.box(7190,222,8700,FLOOR,'#222a32')
        self.box(7180,204,8700,226,'#171c21')
        colours=['#d8dee5',blend('#d8dee5',INK,.3),'#8792a0','#5b6674']
        for r in range(6):
            for i in range(76):
                x=7200+i*19+r%2*9
                self.oval(x-6,238+r*24,x+6,251+r*24,self.rng.choice(colours))
        for x in (7270,7960):
            self.line('#55616e',8,x,210,x,150)
            self.box(x-50,112,x+50,154,'#e8f0f6')
            for i in range(8):
                self.oval(x-46+i%4*24,115+i//4*19,x-28+i%4*24,132+i//4*19,'#fffbe0')
        self.box(7100,FLOOR-42,8700,BASE+4,'#2f9e55')
        for x in range(7200,8700,180):
            self.box(x,FLOOR-42,x+90,BASE+4,'#2a9150')
        self.box(7110,FLOOR-68,8700,FLOOR-40,self.shirt)
        self.box(7110,FLOOR-68,8700,FLOOR-62,self.trim)
        # Concrete, with the concourse cut out of it.
        self.shape('#39434e',GATE-60,FLOOR,GATE-60,236,TERRACE-60,236,TERRACE,FLOOR-RISE,TERRACE,FLOOR)
        self.box(GATE+40,300,STEPS,FLOOR,'#1f262e')
        self.shape('#1f262e',STEPS,300,TERRACE-140,236,TERRACE-40,236,TERRACE,FLOOR-RISE,STEPS,FLOOR)
        for i in range(14):
            y=240+i*14
            for k in range(3):
                self.box(GATE-58+k*34-(i%2)*8,y,GATE-28+k*34-(i%2)*8,y+11,'#9c4f3c' if (i+k)%3 else '#8a4535')
        self.box(GATE-28,330,GATE+42,FLOOR,'#1f262e')
        self.sign(GATE+6,216,'AWAY SUPPORTERS',24,self.shirt,pad=16)
        self.sign(6345,326,'PIES',22,'#f3cf6d',INK)
        self.box(6290,350,6400,FLOOR,'#4a5663')
        self.box(6290,350,6400,358,'#c9d2da')
        for i in range(4):
            self.oval(6300+i*25,340,6320+i*25,352,'#d79a4e')
        for x in (6250,6450):
            self.box(x-20,302,x+20,307,'#fff3c4')
        for i in range(15):
            x=STEPS+i*20
            self.box(x,FLOOR-(i+1)*10,TERRACE,FLOOR-i*10,blend('#5a6672','#7b8793',i/15))
        for i in range(8):
            self.box(TERRACE+i*40,FLOOR-RISE+i*17,TERRACE+(i+1)*40,BASE+4,'#4a5560' if i%2 else '#525e6a')
        # The goal, seen from the side, right in front of the away end.
        self.net=self.c.create_line(0,0,0,0,fill='#dbe6df',width=1)
        self.line(WHITE,6,7440,FLOOR-14,7440,FLOOR-122)

    def turnstile(self):
        self.box(GATE-14,FLOOR-46,GATE+14,FLOOR,'#c33b3b','front')
        self.box(GATE-14,FLOOR-52,GATE+14,FLOOR-44,'#e9eef2','front')
        self.arms=[self.c.create_line(0,0,0,0,fill='#dfe6ec',width=6,capstyle='round') for _ in range(3)]

    # The train

    def train(self):
        self.box(-560,250,330,414,'#2a3139','train')
        rng=self.rng
        for x in range(-520,320,52):
            if abs(x)<60 or rng.random()<.25:
                continue
            self.oval(x-11,300,x+11,324,rng.choice(['#f1c9a5','#d9a47a','#a86f45','#6f4527']),'train')
            self.box(x-15,324,x+15,360,rng.choice([self.shirt,self.shirt,self.trim,'#5d6b7a']),'train')

    def train_front(self):
        body,stripe='#e9edf0',self.shirt
        self.box(-560,238,330,286,body,'train')
        for a,b in ((-560,-36),(36,330)):
            self.box(a,346,b,412,body,'train')
            self.box(a,362,b,378,stripe,'train')
        for x in [-560,-456,-352,-248,-144,-46,36,134,232]:
            self.box(x,280,x+10,350,body,'train')
        self.shape(body,322,238,372,262,418,346,430,412,322,412,layer='train')
        self.shape('#27323d',338,262,364,270,398,338,338,338,layer='train')
        self.shape(stripe,322,362,422,362,426,378,322,378,layer='train')
        self.box(-560,410,424,418,'#20262d','train')
        for x in (-480,-400,-160,120,200,340):
            self.oval(x-13,408,x+13,434,'#20262d','train')
        self.leaves=[self.box(-36,284,0,412,blend(body,INK,.12),'train'),self.box(0,284,36,412,blend(body,INK,.12),'train')]
        self.panes=[self.box(-30,292,-6,342,'#5d7488','train'),self.box(6,292,30,342,'#5d7488','train')]
        self.slid=0.0

    # People

    def people(self):
        club=self.club
        self.hero=Fan(club,fan_at,[(SCORES+.15,'cheer')],hair=0,skin=0)
        self.hero.rides=True
        rng=self.rng
        self.others=[]
        for i,(start,x,pace) in enumerate([(11.6,5060,196),(11.6,5190,186),(11.6,5420,170),(11.6,5600,160),(11.6,5700,150)]):
            keys=[(start,x),(start+(GATE-70-x)/pace,GATE-70)]
            self.others.append(Fan(club,lambda t,keys=keys: walk(t,keys) if t<16.6 else GATE-70+(t-16.6)*420,z=1+i%2*.8,
                                   skin=i%4,hair=(i+1)%4,jeans=rng.choice(['#2b3444','#33476b','#6d6657'])))
        # Regulars who are already in their places.
        for i,x in enumerate((TERRACE+24,TERRACE+140,TERRACE+196,TERRACE+262)):
            self.others.append(Fan(club,lambda t,x=x: x,[(SCORES+.05*i,'cheer')],z=.6*(i%2),skin=(i+1)%4,hair=i%4,
                                   jeans=rng.choice(['#2b3444','#33476b','#6d6657'])))
        self.crowd=[]
        for i in range(8):
            tag=f'row{i}'
            for k in range(2):
                x=TERRACE+8+i*40+k*19
                y=FLOOR-RISE+i*17-8
                self.box(x-9,y-34,x+9,y+6,rng.choice([self.shirt,self.shirt,self.trim]),('near',tag))
                self.oval(x-7,y-49,x+7,y-34,rng.choice(['#f1c9a5','#d9a47a','#a86f45','#6f4527']),('near',tag))
            self.crowd.append([tag,0.0])
        self.c.tag_lower(self.street,'all')
        self.c.tag_raise(self.street)

    def effects(self):
        self.ball=[self.c.create_oval(0,0,0,0,fill=WHITE,outline=INK,width=2)]
        self.smoke=[(self.c.create_oval(-9,-9,-9,-9,fill=blend(self.shirt,'#93a0ad',.15+.35*self.rng.random()),outline=''),
                     TERRACE+self.rng.choice((230,310)),self.rng.uniform(0,1.6),self.rng.uniform(-26,26)) for _ in range(16)]
        self.bits=[(self.c.create_rectangle(-9,-9,-9,-9,fill=self.rng.choice([self.shirt,self.trim,'#ffd23f']),outline=''),
                    TERRACE+self.rng.uniform(0,320),self.rng.uniform(-60,60),self.rng.uniform(120,230)) for _ in range(44)]

    # One frame

    def frame(self):
        now=monotonic()
        t=(now-self.begin)%LENGTH
        lap=int((now-self.begin)/LENGTH)
        if lap!=self.lap:
            # The sound plays once a visit, so an idle home screen soon goes quiet.
            self.lap=lap
            if not self.heard and self.g.sound.enabled:
                self.heard=True
                self.g.sound.play('journey')
        self.draw(t,min(.06,now-self.last))
        self.last=now
        self.g.handles['journey']=self.c.after(18,self.frame)

    def draw(self,t,dt):
        c=self.c
        cam=camera_at(t)
        self.view.cam=cam
        for name,layer in self.layers.items():
            x=round(cam*layer[0])
            c.move(name,layer[1]-x,0)
            layer[1]=x
        self.paint_sky(t)
        c.coords(self.door,DOOR-21-cam,351,DOOR+21-38*smooth((t-OPENS)/.35)*(1-smooth((t-1.7)/.4))-cam,FLOOR)
        self.move_train(t,cam)
        riding=BOARDS<=t<ALIGHTS
        self.hero.step(self.view,t,dt)
        if t<OPENS+.1:
            self.hero.show(c,'hidden')
        else:
            for item in reversed(self.hero.stack):
                c.tag_raise(item,self.aboard if riding else self.street)
        for person in self.others:
            person.step(self.view,t,dt)
        behind=[p for p in self.others if p.items=='normal' and p.z<=0]
        for person in sorted((p for p in self.others if p not in behind),key=lambda p:-p.z):
            for item in reversed(person.stack if person.items=='normal' else []):
                c.tag_raise(item,self.street)
        if not riding and t>OPENS+.1:
            # The hero stays in front of everyone except those nearest the camera.
            for item in reversed(self.hero.stack):
                c.tag_raise(item,self.street)
        for person in behind:
            for item in reversed(person.stack):
                c.tag_raise(item,self.street)
        turn=2*pi/3*smooth((t-THROUGH+.35)/.5)
        for i,arm in enumerate(self.arms):
            a=-pi/2+turn+i*2*pi/3
            x,y=GATE-cam,FLOOR-50
            c.coords(arm,x,y,x+38*cos(a),y+22*sin(a))
        for i,row in enumerate(self.crowd):
            wild=smooth((t-SCORES)/.2)
            hop=-abs(sin(t*(6+3*wild)+i*1.7))*(4+17*wild)
            c.move(row[0],0,hop-row[1])
            row[1]=hop
        self.the_goal(t,cam)
        self.wipe(t)

    def paint_sky(self,t):
        """Dawn, day, dusk and night, in time with the trip."""
        looks=[(0,'#2b3a78','#e39a6c'),(6,'#1f5c9e','#8fc0e2'),(11,'#2060a2','#93bfdd'),(16,'#332d63','#df7a5f'),(20,'#10162e','#34386f'),(99,'#0d1226','#2a3161')]
        a,b=next((p,q) for p,q in zip(looks,looks[1:]) if t<q[0])
        s=(t-a[0])/(b[0]-a[0])
        top,low=blend(a[1],b[1],s),blend(a[2],b[2],s)
        for i,item in enumerate(self.sky):
            self.c.itemconfigure(item,fill=blend(top,low,i/11))
        x,y=700+t*6,330-1100*(t/17)*(1-t/17) if t<17 else 700
        self.c.coords(self.sun,x-30,y-30,x+30,y+30)

    def move_train(self,t,cam):
        c=self.c
        x=round(train_at(t)-cam)
        c.move('train',x-self.train_x,0)
        self.train_x=x
        gap=31*(smooth((t-TRAIN_IN)/.3)-smooth((t-BOARDS-.15)/.35)+smooth((t-ARRIVES)/.3))
        for i,(leaf,pane) in enumerate(zip(self.leaves,self.panes)):
            for item in (leaf,pane):
                c.move(item,(-1,1)[i]*(gap-self.slid),0)
        self.slid=gap

    def the_goal(self,t,cam):
        c=self.c
        s=(t-SCORES+.75)/.75
        push=26*max(0,1-(t-SCORES)/.9)*cos(min(.9,t-SCORES)*9) if t>SCORES else 0
        back,line,top,low=7376-cam,7440-cam,FLOOR-120,FLOOR-14
        net=[]
        for i in range(7):
            f=i/6
            y=top+(low-top)*f
            x=back-push*sin(pi*f)+14*(1-f)
            net+=[line,y,x,y] if i%2==0 else [x,y,line,y]
        for i in range(1,6):
            f=i/6
            net+=[line+(back-line)*f,low if i%2 else top,line+(back-line)*f,top if i%2 else low]
        c.coords(self.net,*net)
        if s<0:
            x,y=7990-cam,FLOOR-24
        elif s<1:
            x,y=7990+(7394-7990)*s-cam,FLOOR-24-50*s-190*s*(1-s)
        else:
            drop=min(1,(s-1)*1.6)
            x,y=7394+8*drop-cam,FLOOR-74+52*drop*drop
        c.coords(self.ball[0],x-10,y-10,x+10,y+10)
        since=t-SCORES
        for item,x,start,sway in self.smoke:
            age=since-start-.2
            life=age%1.9
            if age<0:
                c.coords(item,-9,-9,-9,-9)
                continue
            r=8+22*life
            X,Y=x+sway*life+10*sin(life*4)-cam,FLOOR-floor_at(x)-118-28*life
            c.coords(item,X-r,Y-r*.8,X+r,Y+r*.8)
        for item,x,vx,vy in self.bits:
            if not 0<since<3.2:
                c.coords(item,-9,-9,-9,-9)
                continue
            X,Y=x+vx*since-cam,FLOOR-floor_at(x)-80-vy*since+150*since*since
            c.coords(item,X-4,Y-3,X+4,Y+3) if Y<BASE-6 else c.coords(item,-9,-9,-9,-9)

    def wipe(self,t):
        """Bars in club colours cross the screen to hide the return to the front door."""
        # The second half of the wipe happens at the start of the next loop.
        s=(t-WIPE)/(LENGTH-WIPE) if t>=WIPE else 1+t/.7 if t<.7 else 0
        if not 0<s<2:
            if self.bars_out:
                for bar in self.bars:
                    self.c.coords(bar,-9,-9,-9,-9,-9,-9)
                self.bars_out=False
            return
        if not self.bars_out:
            for bar in self.bars:
                self.c.tag_raise(bar)
        self.bars_out=True
        edge=(1-s)*(W+190) if s<1 else -(s-1)*(W+190)*1.0
        for i in range(12):
            x=edge-60+i*98
            for bar,a,b in ((self.bars[2*i],0,99),(self.bars[2*i+1],38,58)):
                self.c.coords(bar,x+a+90,0,x+b+90,0,x+b,BASE,x+a,BASE)

    bars_out=False
    lap=-1
    heard=False
