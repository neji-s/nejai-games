"""The goal shown for each tier of answer, and the miss.

Each scene is a script: where players run and when they act, where the ball goes, and where the
camera looks. Times are in seconds. Gerrard's and Maradona's goals follow match reports of the real
ones, shortened to fit. Their exact positions are approximate.
"""
import random
from math import cos, pi, sin
from time import monotonic
from types import SimpleNamespace

from .stage import H, W, Ball, Player, Stage, between, draw_ball
from .style import INK, SCARVES, WHITE, blend, kits, readable

COLOURS = {'Tap-in':'#ffffff','Solid finish':'#27d17f','Worldie':'#ffd23f','Puskas worthy':'#ff9a3c',
           'Only the away end knows':'#ff5c9a'}
KEEPER, OTHER_KEEPER = ('#c6f23c','#151822','#151822','#c6f23c'), ('#ff8a2a','#151822','#151822','#ff8a2a')


def strip(shirt,trim,shorts=None,socks=None):
    return shirt,trim,shorts or (trim if trim!='#ffffff' else WHITE),socks or shirt


def distance(a,b):
    return sum(abs(int(a[i:i+2],16)-int(b[i:i+2],16)) for i in (1,3,5))


def opponents(shirt,rng):
    """Pick a club whose shirts can't be confused with these."""
    return rng.choice([c for c in SCARVES if distance(kits[c][0],shirt)>330])


# The scenes. m is 1 or -1, which flips the generic goals from side to side for variety.

def tap_in(us,them,rng):
    m=rng.choice((-1,1))
    scorer=Player(us,[(0,-7*m,15),(.9,-3.2*m,5.6),(1.5,-1.5*m,2.5),(1.95,-1.7*m,1.7),(2.6,-4.4*m,5.4),(4,-9*m,14)],
                  [(1.35,'tap'),(2.1,'cheer')],number='9',skin=rng.randrange(4))
    winger=Player(us,[(0,18*m,17),(.8,14.5*m,5.6),(1.3,14*m,4.4),(3.4,6*m,7)],[(.65,'kick'),(1.8,'cheer')],number='7',skin=rng.randrange(4))
    return SimpleNamespace(
        players=[scorer,winger,
                 Player(them,[(0,21*m,19),(.9,16.6*m,7.4),(1.5,15.5*m,6),(3,14*m,6)],[(1.9,'slump')],number='3',skin=1),
                 Player(them,[(0,-3*m,14.5),(1,-.6*m,6.4),(1.5,-.4*m,4.2),(2,-.5*m,3.6)],[(1.2,'slide')],number='5'),
                 Player(them,[(0,4*m,13),(1.2,3.6*m,7),(2.4,2.6*m,5.5)],[(1.8,'slump')],number='6',skin=2),
                 Player(OTHER_KEEPER,[(0,1.8*m,1.3),(.7,3.2*m,2),(1.15,4*m,2.6),(1.5,4.4*m,2.8)],
                        [(0,'ready'),(.85,'left' if m>0 else 'right')],number='1')],
        ball=((17.4*m,.13,16.4),[(.85,winger),(1.55,-1.9*m,.13,1.9,.1,0),(1.75,-2.3*m,.45,-1.7,0,0),(2.1,-2.3*m,.13,-1.6,0,0)]),
        camera=[(0,12.5*m,2.6,28,15.5*m,1.1,12),(.75,8*m,2.6,18,10.5*m,1.1,4),(1.5,-.6*m,2.2,10.6,-.9*m,1,0),(2.4,-1.4*m,2.2,10.6,-1.8*m,.9,0)],
        goal=1.72,hit=(-2.3*m,.5,.5),slow=[(1.42,1.6,.5)],captions=[(0,'Square it...'),(1.3,'Surely...')])


def solid(us,them,rng):
    m=rng.choice((-1,1))
    scorer=Player(us,[(0,-17*m,32),(.7,-14.6*m,25),(1.15,-11.6*m,21.4),(1.75,-7*m,19),(2.1,-5.6*m,18),(2.7,-5.4*m,17.6),(5.4,-13*m,28)],
                  [(1.72,'kick'),(2.75,'cheer')],number='11',skin=rng.randrange(4))
    return SimpleNamespace(
        players=[scorer,
                 Player(them,[(0,-12*m,20),(.75,-13.4*m,21.6),(1.2,-14.2*m,22),(2,-14.4*m,22)],[(.8,'slide')],number='2',skin=2),
                 Player(them,[(0,-4*m,14),(1.2,-7*m,14.6),(1.9,-7.6*m,15)],[(1.8,'slide'),(2.8,'slump')],number='4'),
                 Player(them,[(0,9*m,12),(1.8,8*m,11),(3,7*m,8)],[(2.7,'slump')],number='5',skin=1),
                 Player(us,[(0,9*m,24),(1.8,7*m,13),(3.4,5.6*m,9)],[(2.7,'cheer')],number='9',skin=3),
                 Player(OTHER_KEEPER,[(0,-1.4*m,1.6),(1.8,-.7*m,1.6),(2.1,.2*m,1.4),(2.6,1.7*m,1.1)],
                        [(0,'ready'),(2.08,'right' if m>0 else 'left')],number='1')],
        ball=((-16.5*m,.13,31),[(1.92,scorer),(2.62,3.05*m,1.95,0,.75,2.1*m),(2.75,3*m,1.4,-1.8,0,0),(3.2,2.8*m,.13,-1.5,0,0)]),
        camera=[(0,-15*m,3.4,43,-10*m,1,18),(1.1,-12*m,2.8,33,-7*m,1.1,12),(1.9,-6.6*m,2.2,26,-1.2*m,1.3,0),
                (2.6,-.2*m,2.1,14.4,1.6*m,1.2,0),(3.4,-.2*m,2.1,14,1.6*m,1,0)],
        goal=2.66,hit=(3*m,1.8,.9),slow=[(1.84,2.05,.45)],captions=[(0,'Cuts inside...'),(1.55,'Shoots...')])


def gerrard(us,them,rng):
    """Liverpool v West Ham, FA Cup final, 13 May 2006. A half-cleared cross and a low 30-yard volley."""
    red,white=strip('#d3132b',WHITE,'#d3132b','#d3132b'),strip('#ffffff','#7a263a',WHITE,WHITE)
    scorer=Player(red,[(0,8.5,42),(1.1,7,38.5),(1.9,4.4,32.6),(2.25,3.7,31.2),(2.9,3.6,29.8),(3.5,4.4,28.5),(5.6,14,36)],
                  [(1.98,'kick'),(3.5,'cheer')],number='8',hair=0)
    cross=Player(red,[(0,-24.5,24),(.35,-23.6,21.5),(1.5,-21,21),(4,-10,16)],[(.02,'kick'),(3.4,'cheer')],number='6',hair=2)
    header=Player(white,[(0,-1,13),(.75,.4,10.8),(1.6,2.4,10),(3.5,3.6,8)],[(.62,'head'),(3.2,'slump')],number='4',skin=2)
    return SimpleNamespace(
        players=[scorer,cross,header,
                 Player(red,[(0,2.6,13),(.8,1.6,11.6),(2,1.5,12),(4,4,15)],[(.66,'head'),(3.4,'cheer')],number='15',hair=2),
                 Player(white,[(0,-4,17),(1.4,5.4,20),(2.3,7.4,25),(3.2,7.6,26)],[(2.1,'slide'),(3.6,'slump')],number='16'),
                 Player(white,[(0,8,16),(2,6.4,18.5),(3.4,6.4,18.5)],[(3.2,'slump')],number='5',skin=1),
                 Player(red,[(0,-9,14),(2,-7.6,16),(4.4,2,18)],[(3.3,'cheer')],number='14',skin=1),
                 Player(('#e8c22e','#151822','#151822','#e8c22e'),[(0,-.6,1.6),(2.2,.1,1.4),(2.6,-.5,1.3),(3.2,-2.3,1)],
                        [(0,'ready'),(2.56,'left')],number='1',skin=3)],
        ball=((-23.2,.15,20.8),[(.22,-23.2,.15,20.8,0,0),(.92,.6,2.45,10.5,3.2,0),(1.75,3.9,.13,28.8,3.4,0),(2.18,3.95,.42,30.4,.45,0),
                                (2.95,-3.2,.42,0,.35,-.5),(3.06,-3.1,.5,-1.8,0,0),(3.5,-2.9,.13,-1.5,0,0)]),
        camera=[(0,-16.5,2.6,33,-21.5,1.4,18),(.45,-13,2.8,31,-13,2.6,16),(.95,-1.5,2.9,25,.6,2.3,9),(1.5,4.6,3,36,2.2,2.6,20),(2.05,5.6,1.7,37.5,1.6,1.6,14),(2.45,4.4,1.7,31,-.8,1.1,0),
                (3,-.4,1.5,13,-2.4,.8,0),(3.6,-.6,1.6,12.6,-2.4,.7,0)],
        goal=2.98,hit=(-3.1,.5,1.5),slow=[(1.95,2.35,.32)],
        title='FA Cup final, 2006',captions=[(0,'Riise swings it in'),(.95,'Half cleared...'),(1.85,'Gerrard!')],
        colours=['#d3132b','#d3132b','#7a263a','#84c5ea','#ffffff'])


def maradona(us,them,rng):
    """Argentina v England, World Cup quarter-final, 22 June 1986."""
    blue,white=strip('#24408f','#ffffff','#15181d',WHITE),strip('#ffffff','#1c2f6b','#1c2f6b','#1c2f6b')
    ten=Player(blue,[(0,12.4,57.5),(.4,12.9,58.3),(.8,14.3,57),(1.3,16,52),(2.1,17,44),(2.8,15.4,36.5),(3.5,12.4,29),(4.1,10.6,23),
                     (4.7,11.6,16.6),(5.3,9.4,10.4),(5.75,8.7,6.4),(6.1,7.2,4.2),(6.5,6.2,2.9),(7.1,8,4.4),(9,15,13)],
               [(6.0,'tap'),(6.95,'cheer')],number='10',skin=1,hair=1,mop=True)
    return SimpleNamespace(
        players=[ten,
                 Player(white,[(0,10.6,54),(.55,12.2,56.6),(1.2,12.2,55.4),(2.6,10,49),(4,8,45)],(),'Beardsley','20',hair=2),
                 Player(white,[(0,15.8,60),(.7,15.2,59),(1.3,14.6,55),(2.4,12.6,46),(3.6,9.6,38),(5,7,34)],(),'Reid','16',hair=2),
                 Player(white,[(0,8,33),(1.8,12,35),(2.5,16.4,37),(2.85,17.8,36),(3.4,16.8,33),(4.6,13.6,20),(5.6,10.4,9),(6.15,8.4,5.6),(6.7,7.9,4.6)],
                        [(2.45,'slide'),(3.05,'run'),(6.05,'slide')],'Butcher','6',hair=3),
                 Player(white,[(0,5,19),(2.8,7,20),(3.8,9.2,21),(4.3,9.3,19.6),(4.7,9.1,19)],[(3.95,'slide')],'Fenwick','14',hair=0),
                 Player(('#b9c0c7','#151822','#1c2f6b','#b9c0c7'),[(0,.6,1.5),(4.4,2,2.4),(5.3,6.4,7),(5.7,7.2,7.2),(6.4,7.3,7.2)],[(0,'ready'),(4.6,'run'),(5.3,'left')],'Shilton','1',hair=0),
                 Player(blue,[(0,-2,54),(3,-3,33),(6,-4,13),(8,-1,8)],[(6.8,'cheer')],number='11',hair=2),
                 Player(blue,[(0,3,60),(3,3,42),(6,-1,19),(8,1,10)],[(6.8,'cheer')],number='7',hair=0),
                 Player(white,[(0,-4,24),(3,-2,22),(6,0,8),(7,1,5)],[(6.8,'slump')],number='2',hair=1)],
        ball=((12.6,.13,58.9),[(6.18,ten),(6.55,1.4,.2,0,.12,0),(6.7,.4,.3,-1.7,0,0),(7.1,.3,.13,-1.5,0,0)]),
        camera=[(0,16,3.6,67,12.5,1,54),(1.1,17,3.6,64,15,1.1,50),(2.1,18,3.3,53.5,15.8,1.1,40),(2.9,16.6,3.1,45,13.4,1.1,30),
                (4.1,12.8,3,31.5,9.8,1,18),(5.2,10.6,2.7,19.6,6.8,1,4),(6.2,7,2.4,13.8,4.6,.9,1),(7.2,6,2.3,12.8,4.4,.8,1)],
        goal=6.58,hit=(.8,.4,.7),slow=[(.35,.95,.6),(5.98,6.4,.45)],
        title='World Cup quarter-final, 1986',
        captions=[(0,'Maradona, in his own half'),(.75,'Past Beardsley'),(1.25,'Past Reid'),(2.75,'Past Butcher'),(4.15,'Past Fenwick'),(5.45,'Past Shilton'),(6.1,'Past Butcher again')],
        colours=['#8ec5ee','#ffffff','#8ec5ee','#2f9a55','#e0b13c','#d3263f'],sky=('#3f86d6','#c8e4f5'),grass=('#49a349','#3f9641'))


def own_box(us,them,rng):
    """Act one of the perfect answer: the keeper has nowhere to go but up."""
    keeper=Player(KEEPER,[(0,-.4,4.2),(.7,.1,5),(1.6,.1,5)],[(0,'ready'),(.72,'overhead')],number='1',skin=rng.randrange(4))
    # The ball comes from up the pitch, so the keeper starts out facing the camera.
    return SimpleNamespace(
        players=[Player(them,[(0,-7,17),(.8,-3.4,9.6),(1.3,-1.8,7.6),(2,-1.6,7.4)],[(1.55,'look')],number='9',skin=2),
                 Player(them,[(0,7,18),(.8,4,10.4),(1.3,2.4,8),(2,2.2,7.8)],[(1.55,'look')],number='10'),
                 Player(us,[(0,-11,12),(1.4,-7,8.4),(2,-6.6,8.2)],[(1.5,'look')],number='5',skin=1),
                 Player(us,[(0,11,13),(1.4,7,9.4),(2,6.8,9.2)],[(1.5,'look')],number='6'),keeper],
        ball=((1.4,.13,19),[(.6,.3,.13,7.2,.3,0),(1.22,.1,2.45,5.2,.7,0),(1.75,1.2,34,33,0,0)]),
        camera=[(0,2,3.2,24,0,1.2,4),(1.1,.8,1.7,14.5,0,1.9,4),(1.35,.8,1.7,14.5,.1,3.4,4),(1.75,1,1.9,14.5,.5,20,10)],
        goal=None,end=1.72,hit=None,slow=[(1.0,1.32,.4)],captions=[(0,'Your keeper is in trouble...'),(1.05,'He is NOT...')])


def comet(us,them,rng):
    """The last act: the ball returns from space at the other end."""
    return SimpleNamespace(
        # The keeper has run out of his box to see it, and is now the scorer.
        players=[Player(KEEPER,[(0,-3,40),(1.2,-3,40),(3.6,2,54)],[(1.15,'cheer')],number='1',skin=1),
                 Player(them,[(0,-7,13),(.6,-6.6,12)],[(0,'look'),(.75,'duck')],number='3',skin=1),
                 Player(them,[(0,-2.6,10.5),(.6,-2.8,10)],[(0,'look'),(.72,'duck')],number='4'),
                 Player(them,[(0,3.4,11),(.6,3.6,10.4)],[(0,'look'),(.78,'duck')],number='5',skin=2),
                 Player(us,[(0,8,16),(1.1,7.6,15.4),(2.6,5,12)],[(0,'look'),(1.25,'cheer')],number='9',skin=3),
                 Player(us,[(0,-10,18),(1.1,-9.4,17),(2.6,-5,13)],[(0,'look'),(1.3,'cheer')],number='7'),
                 Player(OTHER_KEEPER,[(0,.2,1.7),(.95,.3,1.5),(1.2,.3,-1.1),(3,.3,-1.2)],[(0,'look'),(.6,'ready'),(1.0,'blown')],number='1')],
        ball=((-26,58,70),[(.35,-26,58,70,0,0),(1.05,.2,1.3,0,0,0),(1.12,.3,1.2,-1.8,0,0),(1.5,.3,.2,-1.7,0,0)]),
        camera=[(0,1.5,1.5,24,0,2.6,0),(.9,1.2,1.7,20,0,1.8,0),(1.3,.8,2,16,0,1.4,0),(3.2,.4,3.4,19,0,1.8,2)],
        goal=1.03,hit=(.3,1.3,2.4),slow=[(.82,1.2,.4)],fire=True,captions=[(0,'Hang on...')])


def off_target(us,them,rng):
    m=rng.choice((-1,1))
    shooter=Player(us,[(0,3.4*m,27),(.75,1.2*m,22),(1.05,.9*m,21),(2,.8*m,20.4)],[(.62,'kick'),(1.5,'slump')],number='9',skin=rng.randrange(4))
    return SimpleNamespace(
        players=[shooter,
                 Player(them,[(0,-3*m,14),(.9,-1.4*m,16),(1.8,-1.4*m,16)],[(.7,'slide')],number='5',skin=1),
                 Player(them,[(0,6*m,12),(1.8,5*m,12)],(),number='4'),
                 Player(OTHER_KEEPER,[(0,-.3,1.5),(1,0,1.4),(1.5,.8*m,1.2)],[(0,'ready'),(.92,'right' if m>0 else 'left')],number='1')],
        ball=((2.6*m,.13,25.6),[(.82,shooter),(1.2,.9*m,2.5,0,.3,0),(1.75,3.05*m,2.15,26.9,1.2,0)]),
        camera=[(0,5*m,2.4,33,1.4*m,1.2,8),(1.1,3.2*m,2.1,28,.5*m,1.6,0),(1.8,3.2*m,2.1,28,.5*m,1.6,0)],
        goal=1.73,hit=None,slow=[(1.35,1.7,.6)],captions=[(0,'Shoots...'),(1.2,'Off the bar...')])


SCENES = {'Tap-in':[tap_in],'Solid finish':[solid],'Worldie':[gerrard],'Puskas worthy':[maradona],
          'Only the away end knows':[own_box,'space',comet],None:[off_target]}


class Goal:
    """Plays the goal for one answer, then calls done. Points of None means a miss."""

    def __init__(self,game,points,shirts,tier,land,done):
        self.g,self.c=game,game.c
        self.points,self.land,self.done=points,land,done
        self.tier=tier(points) if points else None
        self.rng=random.Random()
        self.shirts=shirts
        self.us=strip(*shirts[:2])
        self.them=strip(*kits[opponents(shirts[0],self.rng)])
        self.acts=list(SCENES[self.tier])
        self.landed=False
        self.jolt=0
        self.next_act()
        self.last=monotonic()
        self.frame()

    def next_act(self):
        """Clear the canvas and build the next part."""
        self.c.delete('all')
        self.t=0.0
        self.said=None
        self.act=self.acts.pop(0)
        if self.act=='space':
            self.space=Space(self.g,self.rng,self.shirts)
            self.script=SimpleNamespace(captions=[(0,'It is still going up'),(.95,'Do they know it is offside?'),(1.9,'Volleyed back by the away end!'),(2.75,'It is coming back')],slow=[])
        else:
            s=self.script=self.act(self.us,self.them,self.rng)
            colours=getattr(s,'colours',None) or [self.us[0]]*3+[self.us[1],self.them[0]]
            look={k:getattr(s,k) for k in ('sky','grass') if hasattr(s,k)}
            self.stage=Stage(self.g,self.rng,colours,**look)
            self.ball=Ball(self.stage,*s.ball)
        before=set(self.c.find_all())
        title=getattr(self.script,'title','')
        if title:
            self.g.rect(32,28,300,40,INK,20)
            self.g.label(182,48,title,17,WHITE,'center',width=270)
        self.pill=self.g.rect(32,H-64,320,40,INK,20)
        self.words=self.g.label(192,H-44,'',18,WHITE,'center')
        self.g.rect(W-146,H-48,122,32,INK,16)
        self.g.label(W-85,H-32,'Enter to skip',14,WHITE,'center',False)
        self.keep_in_front(before)

    def frame(self):
        now=monotonic()
        dt=min(.06,now-self.last)
        self.last=now
        for start,end,rate in self.script.slow:
            if start<=self.t<end:
                dt*=rate
        self.t+=dt
        if self.play(dt):
            self.g.handles['goal']=self.c.after(12,self.frame)
        else:
            self.done()

    def play(self,dt):
        """Draw one frame. Return False once the last act is over."""
        t=self.t
        line=next(text for start,text in reversed(self.script.captions) if t>=start)
        if self.landed:
            line=''
        if line!=self.said:
            self.said=line
            self.c.itemconfigure(self.words,text=line)
            for item in (self.words,self.pill):
                self.c.itemconfigure(item,state='normal' if line else 'hidden')
        if self.act=='space':
            if self.space.draw(t):
                return True
            self.next_act()
            return self.play(0)
        s=self.script
        if s.goal is None and t>=s.end:
            self.next_act()
            return self.play(0)
        self.jolt=max(0,self.jolt-dt*(38 if self.tier!='Only the away end knows' else 30))
        if self.landed and self.tier is None:
            t=s.goal
        view=between(s.camera,t)
        if self.landed and self.tier:
            # Cut from the net to the scorer, who runs towards the camera.
            if t>s.goal+.6:
                x,z=s.players[0].at(t)
                view=(x*.93,1.5,z+6.2,x,.5,z)
        shake=(self.rng.uniform(-1,1)*self.jolt,self.rng.uniform(-1,1)*self.jolt)
        self.stage.look(view[:3],view[3:],shake)
        noise=(.5 if self.landed else .16) if self.tier else .1
        self.stage.draw(t,noise)
        self.ball.draw(self.stage,t,'#ff8a2a' if getattr(s,'fire',False) else WHITE,getattr(s,'fire',False) and t<1.1)
        where=self.ball.at(t)
        for player in s.players:
            player.draw(self.stage,t,dt,where)
        for thing in sorted([*s.players,self.ball],key=lambda p:-p.depth):
            for item in thing.stack:
                self.c.tag_raise(item)
        self.c.tag_raise('front')
        if s.goal is not None and t>=s.goal and not self.landed:
            self.score()
        return not self.landed or monotonic()-self.arrived<(1.0 if self.tier is None else 2.3 if self.points==100 else 1.9)

    def score(self):
        s=self.script
        self.landed,self.arrived=True,monotonic()
        self.land()
        if s.hit:
            self.stage.net_hit=(s.hit[0],s.hit[1],self.t,s.hit[2])
        self.jolt={None:26,'Tap-in':5,'Solid finish':9,'Worldie':16,'Puskas worthy':12}.get(self.tier,34)
        before=set(self.c.find_all())
        if self.tier is None:
            self.crack()
            self.stamp('Off target','#ff6470')
        else:
            self.stamp(self.tier,COLOURS[self.tier],f'+{self.points}')
            self.g.burst(W/2,250)
        self.keep_in_front(before)

    def keep_in_front(self,before):
        for item in set(self.c.find_all())-before:
            self.c.addtag_withtag('front',item)

    def crack(self):
        for i in range(15):
            angle=i*2*pi/15+self.rng.uniform(-.15,.15)
            x,y=W/2,H/2
            path=[x,y]
            for _ in range(5):
                step=self.rng.uniform(50,150)
                angle+=self.rng.uniform(-.28,.28)
                x,y=x+step*cos(angle),y+step*sin(angle)
                path+=[x,y]
            self.c.create_line(*path,fill=INK,width=5)
            self.c.create_line(*path,fill='#eef4f8',width=2)

    def stamp(self,text,colour,score=''):
        """Slam the verdict across the screen."""
        band=self.c.create_polygon(0,0,0,0,0,0,0,0,fill=colour,outline='')
        room=W-120-(230 if score else 0)
        words=self.g.label(48 if score else W/2,528,text,78,INK,'w' if score else 'center',width=room)
        size=-int(str(self.c.itemcget(words,'font')).split()[-2])
        number=self.g.label(W-48,520,score,78,INK,'e')
        def step(t):
            self.c.coords(band,-20,494-30*t,W+20,478-40*t,W+20,524+54*t,-20,544+50*t)
            self.c.itemconfigure(words,font=self.g.font(round(size*(1.5-.5*t) if score else size*(2.2-1.2*t))))
            self.c.itemconfigure(number,font=self.g.font(round(78*(1.4-.4*t))),state='normal' if t>.8 else 'hidden')
        self.g.animate('stamp',.3,step)


class Space:
    """The middle act: a tall painted sky that slides past the ball, up to the moon and back."""

    UP, REST, DOWN = 1.75, .42, .75
    TOP, BOOT = 3140, 3012

    def __init__(self,game,rng,shirts):
        self.g,self.c,self.rng,self.shirts=game,game.c,rng,shirts
        self.cam=0.0
        self.fans=[]
        for i in range(38):
            low=i*110-420
            t=min(1,max(0,low)/1500)
            colour=blend('#4c86c9','#141b3c',t) if low<1500 else blend('#141b3c',INK,min(1,(low-1500)/900))
            self.c.create_rectangle(-60,self.y(low+111),W+60,self.y(low),fill=colour,outline='',tags='world')
        for _ in range(120):
            level,x,r=rng.uniform(1500,3900),rng.uniform(0,W),rng.uniform(.8,2.4)
            self.c.create_oval(x-r,self.y(level)-r,x+r,self.y(level)+r,fill=WHITE,outline='',tags='world')
        self.moon()
        for level,x,size in [(200,200,1.2),(330,760,1.5),(520,420,1),(700,850,1.2),(860,140,1.5),(1020,640,1.1)]:
            self.cloud(x,level,size)
        self.plane(1330)
        self.satellite(2050)
        self.streaks=[[rng.uniform(0,W),rng.uniform(-H,H),self.c.create_line(-9,-9,-9,-9,fill='#c9d6e2',width=2)] for _ in range(18)]
        self.trail=self.c.create_polygon(0,0,0,0,0,0,fill=COLOURS['Only the away end knows'],outline='')
        self.edge=self.c.create_oval(0,0,0,0,fill=INK,outline='')
        self.white=self.c.create_oval(0,0,0,0,fill=WHITE,outline='')
        self.patches=[self.c.create_polygon(0,0,0,0,0,0,fill=INK) for _ in range(6)]

    def y(self,level):
        return 320-level

    def draw(self,t):
        c=self.c
        if t<self.UP:
            s=t/self.UP
            level=self.TOP*(1-(1-s)**1.9)
            x=W/2+sin(s*7)*60*(1-s)-60*s
            speed=(1-s)**.9
        elif t<self.UP+self.REST:
            # Down onto the boot at the front of the away end, and straight back.
            s=(t-self.UP)/self.REST
            level,x,speed=self.TOP-(self.TOP-self.BOOT)*s*s,W/2-60-22*s,0
        else:
            s=min(1,(t-self.UP-self.REST)/self.DOWN)
            level=self.BOOT*(1-s**1.7)
            x,speed=W/2-82+82*s,-s
        cam=level-(60 if speed>=0 else -100*min(1,-speed*3))
        c.move('world',0,cam-self.cam)
        self.cam=cam
        y=self.y(level)+cam
        r=30
        for row in self.fans:
            hop=-abs(sin(t*9+row[2]))*16
            c.move(row[0],0,hop-row[1])
            row[1]=hop
        for streak in self.streaks:
            streak[1]=(streak[1]+speed*75)%(H+300)
            c.coords(streak[2],streak[0],streak[1]-150,streak[0],streak[1]-150+230*abs(speed))
        tail=speed*300
        c.coords(self.trail,x-r*.95,y,x+r*.95,y,x,y+tail+(r if speed>=0 else -r))
        c.itemconfigure(self.trail,fill=COLOURS['Only the away end knows'] if speed>=0 else '#ff8a2a')
        self.kick(t-self.UP)
        draw_ball(c,self.edge,self.white,self.patches,x,y,r,-t*14)
        return t<self.UP+self.REST+self.DOWN

    def kick(self,t):
        """Swing the volleying fan's leg as the ball drops."""
        swing=1.1-2.9*max(0,min(1,(t-self.REST+.15)/.16))
        x,y=self.hip[0],self.y(self.hip[1])+self.cam
        self.c.coords(self.leg,x,y,x-62*sin(-swing),y+62*cos(swing))

    def cloud(self,x,level,size):
        for dx,dy,r in [(-70,0,32),(-30,14,46),(24,18,54),(72,2,36)]:
            r*=size
            X,Y=x+dx*size,self.y(level+dy*size)
            self.c.create_oval(X-r,Y-r*.72,X+r,Y+r*.72,fill='#dfe7f2',outline='',tags='world')

    def plane(self,level):
        y,c,tag=self.y(level),self.c,('world','plane')
        c.create_line(420,y,560,y,fill='#cfd8e2',width=2,tags=tag)
        c.create_rectangle(90,y-32,420,y+32,fill=WHITE,outline='',tags=tag)
        self.g.label(255,y,'SCENES',38,'#d3263f','center',tags=tag)
        c.create_polygon(560,y-4,585,y-15,690,y-15,716,y+2,690,y+15,590,y+13,fill='#e63946',tags=tag)
        c.create_polygon(560,y-4,548,y-40,570,y-40,592,y-12,fill='#e63946',tags=tag)
        c.create_polygon(630,y+2,662,y+2,640,y+36,612,y+36,fill='#b42532',tags=tag)
        c.move('plane',210,0)

    def satellite(self,level):
        y,c=self.y(level),self.c
        c.create_line(170,y,350,y,fill='#8b98a5',width=5,tags='world')
        for x in (170,290):
            c.create_rectangle(x,y-24,x+60,y+24,fill='#3a6fd8',outline='#a9c4ff',width=2,tags='world')
        c.create_rectangle(238,y-26,282,y+26,fill='#cdd6df',outline='',tags='world')

    def moon(self):
        """The away end, which is further than anyone expected."""
        c,y=self.c,self.y
        c.create_oval(-260,y(3100),W+260,y(2300),fill='#d9dde3',outline='',tags='world')
        for x,level,s in [(150,2950,40),(700,2930,46),(880,2890,30),(300,2830,50),(620,2800,36),(760,2690,44),(260,2640,50)]:
            c.create_oval(x-s*1.6,y(level)-s*.5,x+s*1.6,y(level)+s*.5,fill='#b9bfc8',outline='',tags='world')
        for x in (330,850):
            c.create_line(x,y(3080),x,y(3330),fill='#eef2f6',width=5,tags='world')
        c.create_rectangle(330,y(3335),850,y(3255),fill=self.shirts[0],outline=WHITE,width=4,tags='world')
        self.g.label(590,y(3295),'AWAY END',52,readable(self.shirts[0]),'center',tags='world')
        for level,count,left in ((3130,14,520),(3096,16,490)):
            tag=f'fans{level}'
            self.fans.append([tag,0.0,self.rng.uniform(0,6)])
            for i in range(count):
                self.fan(left+i*30,level,(self.rng.choice(self.shirts),tag))
        # The fan who sends it back, in a space helmet.
        X,Y=470,3010
        self.hip=(X,Y)
        c.create_line(X+4,y(Y),X+16,y(Y-62),fill='#eef2f6',width=17,capstyle='round',tags='world')
        self.leg=c.create_line(X,0,X,9,fill='#eef2f6',width=17,capstyle='round')
        c.create_polygon(X-20,y(Y+66),X+20,y(Y+66),X+16,y(Y-4),X-16,y(Y-4),fill=self.shirts[0],outline=self.shirts[0],width=8,joinstyle='round',tags='world')
        for side in (-1,1):
            c.create_line(X+side*20,y(Y+62),X+side*52,y(Y+34),X+side*66,y(Y+66),fill='#eef2f6',width=12,capstyle='round',joinstyle='round',tags='world')
        c.create_oval(X-26,y(Y+122),X+26,y(Y+70),fill='#eef2f6',outline='',tags='world')
        c.create_oval(X-19,y(Y+112),X+19,y(Y+80),fill='#22303f',outline='',tags='world')

    def fan(self,x,level,look):
        shirt,tag=look
        y=self.y(level)
        skin=self.rng.choice(['#f1c9a5','#d9a47a','#a86f45','#6f4527'])
        self.c.create_rectangle(x-14,y-22,x+14,y+20,fill=shirt,outline='',tags=('world',tag))
        self.c.create_oval(x-9,y-40,x+9,y-20,fill=skin,outline='',tags=('world',tag))
        if self.rng.random()<.4:
            for s in (-1,1):
                self.c.create_line(x+s*12,y-18,x+s*17,y-46,fill=skin,width=5,tags=('world',tag))
