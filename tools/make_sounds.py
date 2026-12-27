"""Make every sound in the game from scratch and save it in awaydays/data/sounds.

Needs NumPy, which the game itself does not. Timings come from the animations, so run this again
after changing awaydays/journey.py or awaydays/goals.py:

    python3 -m pip install numpy
    python3 tools/make_sounds.py
"""
import random
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from awaydays import goals, journey as trip

RATE=22050
OUT=Path(__file__).resolve().parent.parent/'awaydays'/'data'/'sounds'
rng=np.random.default_rng(1992)
AH,EH,OH=((720,1.0),(1180,.7),(2600,.25)),((560,1.0),(1750,.55),(2500,.3)),((430,1.0),(820,.6),(2400,.08))


# Tools

def clock(length):
    return np.arange(int(length*RATE))/RATE


def curve(t,*keys):
    return np.interp(t,*zip(*keys))


def shape(x,gain):
    """Filter a sound with a gain for each frequency."""
    n=len(x)
    return np.fft.irfft(np.fft.rfft(x,2*n)*gain(np.fft.rfftfreq(2*n,1/RATE)),2*n)[:n]


def band(x,low,high):
    return shape(x,lambda f:1/(1+(f/high)**6)*(1-1/(1+(f/low)**4)))


def noise(length,low=60,high=9000):
    x=band(rng.normal(size=int(length*RATE)),low,high)
    return x/(x.std()+1e-9)


def level(x):
    return x/(np.abs(x).max()+1e-9)


def room(x,length=1.2,wet=.35):
    """Echo around a stadium."""
    t=clock(length)
    tail=band(rng.normal(size=len(t)),200,4200)*np.exp(-t*5.5/length)
    n=len(x)+len(tail)
    out=np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(tail/np.sqrt((tail**2).sum()),n),n)[:len(x)]
    return x*(1-wet)+out*wet


class Mix:
    def __init__(self,length):
        self.t=clock(length)
        self.x=np.zeros(len(self.t))

    def add(self,at,sound,gain=1.0):
        i=int(at*RATE)
        if i<0:
            sound,i=sound[-i:],0
        sound=sound[:max(0,len(self.x)-i)]
        self.x[i:i+len(sound)]+=sound*gain
        return self

    def save(self,name,peak=.85,fade=.25,start=.004):
        x=np.tanh(self.x)
        x*=np.minimum(1,self.t/start)*np.minimum(1,(self.t[-1]-self.t)/fade)
        x=level(x)*peak
        with wave.open(str(OUT/(name+'.wav')),'wb') as wav:
            wav.setparams((1,2,RATE,0,'NONE','not compressed'))
            wav.writeframes((x*32767).astype('<i2').tobytes())
        print(f'{name}: {self.t[-1]:.1f} s')


# People

def voices(length,pitch,vowel,count=70,spread=.16,late=.12):
    """Many people holding one vowel. pitch is a list of (time, Hz) keys."""
    t=clock(length)
    out=np.zeros(len(t))
    for _ in range(count):
        # Half the voices sit higher.
        base=np.exp(rng.normal(0,spread))*rng.choice([1,1,1.5,1.9])
        shift=abs(rng.normal(0,late))
        wobble=1+.018*np.sin(2*np.pi*rng.uniform(4,7)*t+rng.uniform(0,6))+.02*np.sin(2*np.pi*rng.uniform(.5,1.6)*t+rng.uniform(0,6))
        phase=np.cumsum(curve(t-shift,*pitch)*base*wobble)/RATE+rng.uniform()
        breaths=np.clip(1.25+np.sin(2*np.pi*rng.uniform(.25,.6)*t+rng.uniform(0,6)),0,1)
        out+=(2*(phase%1)-1)*breaths*np.clip((t-shift)/.09,0,1)*rng.uniform(.4,1)
    out=shape(out,lambda f:sum(g/(1+((f-c)/(90+c*.09))**2) for c,g in vowel)+.015)
    return out/(out.std()+1e-9)


def murmur(length):
    """A crowd with nothing much to shout about yet."""
    t=clock(length)
    x=noise(length,180,1300)*.7+voices(length,[(0,140)],OH,40,.25)*.25+voices(length,[(0,170)],AH,30,.3)*.15
    swell=1+.12*np.sin(2*np.pi*.31*t+1)+.09*np.sin(2*np.pi*.73*t)
    return x*swell


def chatter(length,count=14):
    """People talking nearby: short syllables at random."""
    out=np.zeros(int(length*RATE))
    for _ in range(count):
        at,pitch=rng.uniform(0,.6),rng.choice([115,130,190,220])
        while at<length-.3:
            n=rng.uniform(.09,.2)
            t=clock(n)
            hum=2*(pitch*rng.uniform(.85,1.2)*t*(1-.15*t/n)%1)-1
            i=int(at*RATE)
            out[i:i+len(t)]+=hum*np.sin(np.pi*t/n)**.7*rng.uniform(.3,1)
            at+=n+(rng.uniform(.02,.06) if rng.random()<.8 else rng.uniform(.3,1.2))
    out=shape(out,lambda f:sum(g/(1+((f-c)/(110+c*.1))**2) for c,g in AH)+.01)
    return out/(out.std()+1e-9)


def roar(length,size):
    """A goal goes in. size runs from polite (0) to delirious (1)."""
    t=clock(length)
    hold=length*(.3+.25*size)
    shout=voices(length,[(0,170),(.22,225+75*size),(hold,215+60*size),(length,165)],EH if size>.4 else AH,int(60+90*size),.17,.09)
    hiss=noise(length,350,3200+1800*size)
    x=(shout*.62+hiss*.5)*curve(t,(0,.25),(.14,1),(hold,.85),(length,.12))
    if size>.5:
        # The odd whistle and a second wave.
        x*=1+.25*np.exp(-((t-hold*.9)/.5)**2)
        for _ in range(int(9*size) if length>2 else 0):
            at,n,f=rng.uniform(.5,length-1),rng.uniform(.2,.45),rng.uniform(1900,2900)
            u=clock(n)
            i=int(at*RATE)
            x[i:i+len(u)]+=.28*np.sin(2*np.pi*(f*u+350*u*u*rng.choice([-1,1])))*np.sin(np.pi*u/n)
    return room(x,1.4,.35)


def groan(length=1.7):
    t=clock(length)
    x=voices(length,[(0,250),(.25,265),(1.1,165),(length,130)],OH,90,.17,.08)*.8+noise(length,250,1500)*.25
    return room(x*curve(t,(0,0),(.12,1),(.6,.9),(length,.02)),1.1,.3)


def clap(count=40,loose=.018):
    x=np.zeros(int(.3*RATE))
    for _ in range(count):
        n=clock(.03)
        burst=rng.normal(size=len(n))*np.exp(-n*rng.uniform(130,260))
        i=int(np.clip(rng.normal(.06,loose),0,.2)*RATE)
        x[i:i+len(n)]+=burst*rng.uniform(.4,1)
    return level(band(x,700,4200))


def chant(length,beat=.42):
    """Clap, clap, clap clap clap, clap clap clap clap, and a shout."""
    m=Mix(length)
    at=0
    while at<length:
        for step in (0,1,2,2.5,3,4,4.5,5,5.5):
            m.add(at+step*beat,clap(),.8)
        m.add(at+6*beat,voices(.42,[(0,220),(.4,190)],EH,50,.12,.03)*np.sin(np.pi*clock(.42)/.42)**.5,.3)
        m.add(at+7*beat,voices(.42,[(0,220),(.4,180)],EH,50,.12,.03)*np.sin(np.pi*clock(.42)/.42)**.5,.3)
        at+=8*beat
    return m.x


# Things

def whistle(length):
    t=clock(length)
    trill=.5+.5*np.sin(2*np.pi*38*t)
    tone=np.sin(2*np.pi*np.cumsum(2750+90*trill)/RATE)+.5*np.sin(2*np.pi*np.cumsum(3120+60*trill)/RATE)
    x=tone*(.45+.55*trill)+.12*noise(length,2300,3600)
    return room(x*np.minimum(1,t/.012)*np.minimum(1,(length-t)/.05),.7,.2)


def boot(power=1.0):
    """Leather on ball."""
    t=clock(.2)
    body=np.sin(2*np.pi*(55*t+95*(1-np.exp(-t*38))/38))*np.exp(-t*24)
    slap=noise(.2,700,4500)*np.exp(-t*190)*.35
    return (body+slap)*power


def net():
    t=clock(.42)
    return noise(.42,1500,7500)*np.minimum(1,t/.02)*np.exp(-t*11)*.35+noise(.42,90,300)*np.exp(-t*26)*.4


def woodwork():
    t=clock(.9)
    return sum(g*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,g,d in ((415,1,6),(1090,.7,8),(1870,.5,11),(2960,.3,16)))


def hiss(length,low,high):
    t=clock(length)
    return noise(length,low,high)*np.sin(np.pi*t/length)**2


def step(hard=1.0):
    t=clock(.09)
    return noise(.09,120,900+900*hard)*np.exp(-t*70)*.5


def bird():
    n=rng.uniform(.06,.13)
    t=clock(n)
    f=rng.uniform(3000,4700)
    return np.sin(2*np.pi*(f*t+rng.uniform(-5000,7000)*t*t))*np.sin(np.pi*t/n)**2


def tick(high):
    t=clock(.07)
    return np.sin(2*np.pi*(1050 if high else 780)*t)*np.exp(-t*75)


def heart():
    t=clock(.25)
    return np.sin(2*np.pi*(48*t+20*(1-np.exp(-t*30))/30))*np.minimum(1,t/.008)*np.exp(-t*15)


def beep(f,length):
    t=clock(length)
    return np.sin(2*np.pi*f*t)*np.minimum(1,t/.005)*np.minimum(1,(length-t)/.01)


# The home screen

def make_journey():
    m=Mix(trip.LENGTH)
    t=m.t
    outside=curve(t,(0,.05),(3,.05),(6,.03),(12,.05),(17,.04),(18,0))
    m.x+=noise(trip.LENGTH,120,700)*outside
    for at in np.arange(.2,4.6,.55):
        for k in range(rng.integers(2,5)):
            m.add(at+rng.uniform(0,.2)+k*.13,bird(),.07)
    # The front door, and off down the street.
    creak=clock(.4)
    m.add(trip.OPENS,np.sin(2*np.pi*(310*creak+260*creak**2+6*np.sin(2*np.pi*23*creak)))*np.sin(np.pi*creak/.4)*.07)
    m.add(trip.OPENS,step(1),.6).add(1.75,boot(),.35)
    for a,b in ((trip.LEAVES_HOME,5.3),(trip.ALIGHTS,trip.AT_GATE),(trip.THROUGH,trip.AT_STEPS),(trip.AT_STEPS,trip.IN_PLACE)):
        for at in np.arange(a+.1,b,.29):
            m.add(at,step(rng.uniform(.4,1)),.3)
    # The train pulls in, takes the fan and clatters across the country.
    speed=curve(t,(2.9,1),(4,.7),(trip.TRAIN_IN,0),(trip.DEPARTS,0),(8,1),(9.6,1),(trip.ARRIVES,0))
    near=curve(t,(2.6,0),(4.2,.9),(trip.TRAIN_IN,.35),(trip.DEPARTS,.35),(8,1),(9.6,1),(trip.ARRIVES,.4),(14,0))
    m.x+=(noise(trip.LENGTH,40,240)*.2+noise(trip.LENGTH,300,1500)*.05*speed)*near*(.3+.7*speed)
    motor=np.cumsum(60+230*speed)/RATE
    m.x+=(np.sin(2*np.pi*motor)+.5*np.sin(2*np.pi*motor*3))*.05*speed*near
    at=trip.DEPARTS+.5
    while at<trip.ARRIVES-.3:
        for k,gain in ((0,.45),(.1,.32)):
            m.add(at+k,boot(),gain).add(at+k,step(1),.35*gain/.45)
        at+=.42/max(.35,np.interp(at,t,speed))
    for end in (trip.TRAIN_IN,trip.ARRIVES):
        u=clock(.9)
        m.add(end-.95,np.sin(2*np.pi*(2300*u-260*u*u))*np.sin(np.pi*u/.9)**2,.035)
        m.add(end,hiss(.5,1500,7000),.12)
    for k in range(4):
        m.add(trip.BOARDS-.1+k*.13,beep(1320,.07),.07)
    m.add(trip.BOARDS+.4,boot(),.4)
    m.add(trip.ARRIVES+.05,beep(988,.16),.07).add(trip.ARRIVES+.25,beep(784,.24),.07)
    # The town, with other fans about and singing somewhere ahead.
    m.x+=chatter(trip.LENGTH,16)*curve(t,(5.4,0),(6.3,.045),(11,.045),(12.5,.1),(16.5,.13),(19.6,.12),(21.5,.05),(23,0))
    far=chant(6.4,.4)
    m.add(12.2,band(far,200,1100),.4)
    # Ratchet, clunk.
    for k in range(7):
        m.add(trip.THROUGH-.35+k*.055,step(1),.6)
    m.add(trip.THROUGH+.06,boot(),1).add(trip.THROUGH+.07,woodwork()[:int(.2*RATE)]*np.exp(-clock(.2)*22),.18)
    # Dull behind the concrete, then wide open at the top of the steps.
    length=trip.LENGTH-15
    bowl=room(murmur(length),1.5,.4)
    u=clock(length)+15
    m.add(15,band(bowl,40,420)*curve(u,(15,0),(18,.14),(20.5,.22),(21.4,0)))
    m.add(15,bowl*curve(u,(20.2,0),(trip.AT_TOP,.27),(trip.SCORES-.8,.3),(trip.SCORES,.5),(trip.SCORES+.3,.1),(trip.LENGTH,.1)))
    m.add(trip.SCORES-.75,boot(),.9).add(trip.SCORES-.02,net(),.8)
    m.add(trip.SCORES+.04,roar(trip.LENGTH-trip.SCORES,.9),.55)
    m.save('journey',.62,1.2)


# Goals

def wall(script,t):
    """Convert a time in a scene to seconds on the clock, allowing for slow motion."""
    return t+sum((min(t,b)-a)*(1/rate-1) for a,b,rate in script.slow if t>a)


def scene(make):
    red=('#ff0000','#ffffff')
    return make(goals.strip(*red),goals.strip('#0000ff','#ffffff'),random.Random(1))


def build(name,make,kicks,beats=()):
    """The sound up to a goal: kicks at the right moments over a crowd that can see it coming."""
    s=scene(make)
    end=wall(s,s.goal)
    # It plays on a little, in case the animation is running slowly.
    m=Mix(end+1.2)
    keys=[(0,.16),*((wall(s,at),v) for at,v in beats),(end,.5),(end+1.2,.45)]
    m.x+=room(murmur(end+1.2),1.2,.35)*curve(m.t,*keys)*.4
    rise=voices(end+1.2,[(0,150),(max(.01,end-1),165),(end,240),(end+1.2,250)],AH,60)
    m.x+=rise*curve(m.t,(0,0),(max(.01,end-1.3),0),(end,.13),(end+1.2,.12))
    for at,power in kicks:
        m.add(wall(s,at),boot(power))
    m.save(name,.7,.3,.08)


def make_goals():
    build('build-tap-in',goals.tap_in,[(.05,.4),(.85,.9),(1.55,.7)])
    build('build-solid-finish',goals.solid,[(.1,.35),(.7,.35),(1.25,.4),(1.92,1.3)],[(1.1,.24)])
    build('build-worldie',goals.gerrard,[(.22,1),(.92,.7),(1.75,.3),(2.18,1.6)],[(.9,.3),(1.6,.2),(2.1,.34)])
    build('build-puskas-worthy',goals.maradona,[*((.2+k*.42,.32) for k in range(14)),(6.18,.9)],
          [(.75,.2),(1.3,.27),(2.8,.33),(4.2,.42),(5.5,.5)])
    away()
    for name,length,size in (('tap-in',2.6,.1),('solid-finish',3.4,.35),('worldie',4.6,.7),('puskas-worthy',5.4,.85),
                             ('only-the-away-end-knows',6.6,1)):
        m=Mix(length)
        m.add(0,net(),.9).add(.03,roar(length-.03,size),.34+.22*size)
        if size==1:
            t=clock(1.4)
            m.add(0,(np.sin(2*np.pi*(38*t+60*(1-np.exp(-t*9))/9))*1.3+noise(1.4,40,500)*.3)*np.exp(-t*3.6))
        m.save('goal-'+name,.5+.42*size,.6)
    m=Mix(7)
    m.add(0,net(),.9).add(.03,roar(4.6,.9),.5).add(1.6,room(chant(5.4,.33),1.2,.3),.75)
    m.save('hat-trick',.92,.6)


def away():
    """The overhead kick, the trip to the moon and the return."""
    s,space=scene(goals.own_box),goals.Space
    first=wall(s,s.end)
    last=first+space.UP+space.REST+space.DOWN
    fall=scene(goals.comet)
    end=last+wall(fall,fall.goal)
    m=Mix(end+1.2)
    t=m.t
    m.x+=room(murmur(end+1.2),1.2,.35)*curve(t,(0,.18),(wall(s,1.2),.32),(first,.3),(first+.8,0),(last-.1,0),(last+.1,.2),(end,.45))*.4
    m.add(wall(s,.6),boot(.6)).add(wall(s,1.22),boot(1.7))
    gasp=wall(s,1.22)
    m.add(gasp,groan(1.4),.2)
    # Wind on the way up, then almost nothing.
    m.add(gasp,noise(first+space.UP-gasp,250,2400)*curve(clock(first+space.UP-gasp),(0,0),(.3,.3),(first-gasp+.7,.12),(first+space.UP-gasp,0)))
    up=clock(space.UP)
    m.add(first,np.sin(2*np.pi*(260*up+260*up*up))*np.sin(np.pi*up/space.UP)*.1)
    calm=clock(1.3)
    for f in (220,277.2,329.6,493.9):
        m.add(first+1.05,np.sin(2*np.pi*f*calm+np.sin(2*np.pi*5*calm)*.3)*np.sin(np.pi*calm/1.3)**2,.09)
    volley=first+space.UP+space.REST
    m.add(volley,boot(1.7)).add(volley+.02,roar(.7,.7),.2)
    # It comes back faster than it left.
    n=end-volley
    u=clock(n)
    m.add(volley,np.sin(2*np.pi*(1500*u-(1500-180)/(2*n)*u*u))*(u/n)**1.5*.2)
    m.add(volley,noise(n,120,3000)*(u/n)**2*.5)
    m.save('build-only-the-away-end-knows',.8,.3,.08)


def make_rest():
    m=Mix(3)
    m.add(.05,whistle(.75),.6).add(0,room(murmur(3),1.2,.4)*curve(m.t,(0,.12),(.7,.2),(1.3,.42),(3,.05)))
    m.add(.75,roar(2.2,.4),.22)
    m.save('kick-off',.75,.6)

    s=scene(goals.off_target)
    end=wall(s,s.goal)
    bar=wall(s,1.2)
    m=Mix(end+1)
    m.x+=room(murmur(end+1),1.2,.35)*curve(m.t,(0,.18),(wall(s,.8),.4),(bar,.5),(bar+.4,.15),(end+1,.1))*.4
    m.add(wall(s,.82),boot(1.3)).add(bar,room(woodwork(),.8,.25),.8).add(bar+.06,groan(1.6),.32)
    m.save('build-miss',.75,.3,.08)
    # The ball hits the camera.
    m=Mix(1.7)
    for k in range(16):
        u=clock(.3)
        m.add(abs(rng.normal(0,.09)),np.sin(2*np.pi*rng.uniform(2200,7000)*u)*np.exp(-u*rng.uniform(18,45)),.13)
    m.add(0,boot(1.5)).add(0,noise(.25,2500,9000)*np.exp(-clock(.25)*28),.4).add(.1,groan(1.5),.2)
    m.save('miss',.75,.4)
    m=Mix(1.7)
    m.add(0,groan(),.4)
    m.save('groan',.55,.4)

    m=Mix(5)
    for k in range(5):
        for half in (0,.5):
            m.add(k+half,tick(half==0),.2+.05*k)
        m.add(k,heart(),.6).add(k+.24,heart(),.4)
    m.save('countdown',.45,.05)

    m=Mix(6)
    m.add(.05,whistle(.28),.6).add(.5,whistle(.28),.6).add(.95,whistle(1.05),.6)
    m.x+=room(murmur(6),1.2,.4)*curve(m.t,(0,.14),(1.6,.24),(6,.05))
    m.add(1.5,roar(4.4,.5),.28)
    applause=np.zeros(int(4.5*RATE))
    for at in np.sort(rng.uniform(0,4.2,900)):
        n=clock(.03)
        i=int(at*RATE)
        applause[i:i+len(n)]+=rng.normal(size=len(n))*np.exp(-n*rng.uniform(130,300))*rng.uniform(.3,1)
    m.add(1.4,band(applause,700,4500)*curve(clock(4.5),(0,0),(.5,1),(2.5,.9),(4.5,0)),.35)
    m.save('full-time',.8,.6)


if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    make_journey()
    make_goals()
    make_rest()
