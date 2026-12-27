"""The kick: a ball leaves the pitch, and rarer answers send it further up."""
import random
from math import cos, pi, sin
from time import monotonic

from .style import INK, WHITE, readable

W, H = 960, 640
GROUND = 560        # Where the pitch meets the ball before the camera moves.
KICK, HOLD = .28, 1.0
# Points, and how high the ball goes.
HEIGHTS = [(0,0),(10,150),(20,185),(30,215),(40,400),(50,640),(60,790),(70,1420),(80,1800),(90,2350),(100,3880)]
COLOURS = {'Tap-in':'#ffffff','Solid finish':'#27d17f','Worldie':'#ffd23f','Only the away end knows':'#ff5c9a'}


def mix(a,b,t):
    return '#'+''.join(f'{round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02x}' for i in (1,3,5))


def height(points):
    for (a,low),(b,high) in zip(HEIGHTS,HEIGHTS[1:]):
        if points<=b:
            return low+(high-low)*(points-a)/(b-a)
    return HEIGHTS[-1][1]


def points_at(level):
    for (a,low),(b,high) in zip(HEIGHTS,HEIGHTS[1:]):
        if level<=high:
            return a+(b-a)*(level-low)/(high-low)
    return 100


class Flight:
    """Draws one kick, then calls done. Points of None means a miss."""

    def __init__(self,game,points,shirts,tier,land,done):
        self.g,self.c=game,game.c
        self.points,self.tier,self.land,self.done=points,tier,land,done
        self.shirts=shirts
        self.top=height(points) if points else 0
        self.seconds=.55+self.top**.5/27
        self.cam=0.0
        self.shake=(0,0)
        self.landed=False
        self.jolt=0
        self.name=''
        self.rows=[]
        self.rng=random.Random()
        self.scene()
        self.trail=self.c.create_polygon(0,0,0,0,0,0,fill=WHITE,outline='')
        self.streaks=[[self.rng.uniform(0,W),self.rng.uniform(-H,H),self.c.create_line(0,-9,0,-9,fill='#c9d6e2',width=2)]
                      for _ in range(16)]
        self.shadow=self.c.create_oval(0,0,0,0,fill=INK,outline='')
        self.white=self.c.create_oval(0,0,0,0,fill=WHITE,outline='')
        self.patches=[self.c.create_polygon(0,0,0,0,0,0,fill=INK) for _ in range(6)]
        if points:
            self.panel=game.rect(32,28,272,146,INK,20)
            self.number=game.label(54,82,'+0',76)
            self.caption=game.label(56,142,'',17,WHITE,width=240)
        game.rect(W-146,H-48,122,32,INK,16)
        game.label(W-85,H-32,'Enter to skip',14,WHITE,'center',False)
        self.begin=monotonic()
        self.frame()

    # The world, drawn once from the pitch to the moon and then moved past the camera.

    def y(self,level):
        return GROUND-level

    def box(self,low,high,colour,x=0,X=W):
        return self.c.create_rectangle(x-30,self.y(high),X+30,self.y(low),fill=colour,outline='',tags='world')

    def scene(self):
        c=self.c
        dusk,night=('#355c9a','#141b3c')
        for i in range(40):
            low=i*70
            t=min(1,low/1500)
            colour=mix(dusk,night,t) if low<1500 else mix(night,INK,min(1,(low-1500)/1100))
            self.box(low-100,low+71,colour)
        for _ in range(130):
            level=self.rng.uniform(1900,4500)
            x,r=self.rng.uniform(0,W),self.rng.uniform(.8,2.4)
            c.create_oval(x-r,self.y(level)-r,x+r,self.y(level)+r,fill=WHITE,outline='',tags='world')
        self.moon()
        for level,x,size in [(1130,180,1),(1230,760,1.3),(1400,420,.9),(1520,860,1),(1640,130,1.4),(1790,640,1.1)]:
            self.cloud(x,level,size)
        self.plane(1930)
        self.satellite(2750)
        self.stadium()

    def stadium(self):
        c=self.c
        self.box(870,960,'#20262d')
        for x in (150,370,590,810):
            c.create_polygon(x-60,self.y(960),x+60,self.y(960),x+14,self.y(1010),x-14,self.y(1010),
                             fill='#2f3841',tags='world')
            c.create_rectangle(x-58,self.y(1056),x+58,self.y(1006),fill='#e8eef4',outline='',tags='world')
            for i in range(4):
                c.create_oval(x-50+26*i,self.y(1044),x-28+26*i,self.y(1020),fill='#fff6c8',outline='',tags='world')
        self.box(560,870,'#2a323b')
        self.box(500,560,'#171c21')
        self.box(225,500,'#2a323b')
        for base,count in ((575,5),(238,4)):
            for r in range(count):
                self.crowd(base+r*56,24,40,r%2*20)
        for i in range(8):
            colour=self.shirts[i%len(self.shirts)]
            self.box(170,226,colour,i*W/8+30,(i+1)*W/8-30)
        self.box(-300,170,'#2f9e55')
        for i in range(5):
            self.box(-300+i*94,-253+i*94,'#2a9150')
        for i in range(17):
            x=300+i*22.5
            c.create_line(x,self.y(60),x,self.y(245),fill='#d7e6dc',tags='world')
        for i in range(9):
            c.create_line(300,self.y(60+i*23),660,self.y(60+i*23),fill='#d7e6dc',tags='world')
        c.create_line(300,self.y(55),300,self.y(250),660,self.y(250),660,self.y(55),fill=WHITE,width=9,
                      joinstyle='miter',tags='world')

    def crowd(self,level,count,gap,offset):
        """One row of supporters, moved together so the stand appears to bounce."""
        tag=f'row{len(self.rows)}'
        self.rows.append([tag,0.0,self.rng.uniform(0,2*pi)])
        for i in range(count+1):
            x=i*gap+offset-10
            shirt=self.rng.choice(self.shirts)
            skin=self.rng.choice(['#f1c9a5','#d9a47a','#a86f45','#6f4527'])
            y=self.y(level)
            self.c.create_rectangle(x-14,y-22,x+14,y+14,fill=shirt,outline='',tags=('world',tag))
            self.c.create_oval(x-9,y-40,x+9,y-20,fill=skin,outline='',tags=('world',tag))
            if self.rng.random()<.3:
                self.c.create_line(x-12,y-18,x-17,y-46,fill=skin,width=5,tags=('world',tag))
                self.c.create_line(x+12,y-18,x+17,y-46,fill=skin,width=5,tags=('world',tag))

    def cloud(self,x,level,size):
        for dx,dy,r in [(-70,0,32),(-30,14,46),(24,18,54),(72,2,36)]:
            r*=size
            X,Y=x+dx*size,self.y(level+dy*size)
            self.c.create_oval(X-r,Y-r*.72,X+r,Y+r*.72,fill='#dfe7f2',outline='',tags='world')

    def plane(self,level):
        """A plane towing a banner, as seen above many a struggling manager."""
        y=self.y(level)
        c=self.c
        tag=('world','plane')
        c.create_line(420,y,560,y,fill='#cfd8e2',width=2,tags=tag)
        c.create_rectangle(90,y-32,420,y+32,fill=WHITE,outline='',tags=tag)
        self.g.label(255,y,'SCENES',38,'#d3263f','center',tags=tag)
        c.create_polygon(560,y-4,585,y-15,690,y-15,716,y+2,690,y+15,590,y+13,fill='#e63946',tags=tag)
        c.create_polygon(560,y-4,548,y-40,570,y-40,592,y-12,fill='#e63946',tags=tag)
        c.create_polygon(630,y+2,662,y+2,640,y+36,612,y+36,fill='#b42532',tags=tag)
        c.move('plane',250,0)

    def satellite(self,level):
        y=self.y(level)
        c=self.c
        c.create_line(170,y,350,y,fill='#8b98a5',width=5,tags='world')
        for x in (170,290):
            c.create_rectangle(x,y-24,x+60,y+24,fill='#3a6fd8',outline='#a9c4ff',width=2,tags='world')
        c.create_rectangle(238,y-26,282,y+26,fill='#cdd6df',outline='',tags='world')

    def moon(self):
        """The best answers reach the away end, which is further than anyone expected."""
        c=self.c
        c.create_oval(-190,self.y(3790),W+190,self.y(3040),fill='#d9dde3',outline='',tags='world')
        for x,level,s in [(150,3640,40),(420,3700,26),(700,3660,48),(880,3590,30),(300,3560,56),(580,3570,34),(700,3420,44),(330,3330,50),(560,3200,36)]:
            c.create_oval(x-s*1.6,self.y(level)-s*.5,x+s*1.6,self.y(level)+s*.5,fill='#b9bfc8',outline='',tags='world')
        for x in (340,860):
            c.create_line(x,self.y(3760),x,self.y(3990),fill='#eef2f6',width=5,tags='world')
        c.create_rectangle(340,self.y(3990),860,self.y(3910),fill=self.shirts[0],outline=WHITE,width=4,tags='world')
        self.g.label(600,self.y(3950),'AWAY END',52,readable(self.shirts[0]),'center',tags='world')
        self.crowd(3800,16,36,200)
        self.crowd(3765,20,36,120)

    # One frame

    def ball(self,x,y,r,turn):
        c=self.c
        c.coords(self.shadow,x-r*1.08,y-r*1.08,x+r*1.08,y+r*1.08)
        c.coords(self.white,x-r,y-r,x+r,y+r)
        for i,patch in enumerate(self.patches):
            # One pentagon in the middle and five partly hidden around the edge.
            a=turn+i*2*pi/5
            dist=0 if i==5 else .8*r
            size=.34*r if i==5 else .24*r
            cx,cy=x+dist*cos(a),y+dist*sin(a)
            c.coords(patch,*[v for k in range(5) for v in (cx+size*cos(a+k*2*pi/5),cy+size*sin(a+k*2*pi/5))])

    def camera(self,cam):
        shake=self.shake
        amount=self.jolt
        self.shake=(self.rng.uniform(-amount,amount),self.rng.uniform(-amount,amount)) if amount>.5 else (0,0)
        self.c.move('world',self.shake[0]-shake[0],cam-self.cam+self.shake[1]-shake[1])
        self.cam=cam

    def bounce(self,now,size):
        for row in self.rows:
            offset=-abs(sin(now*9+row[2]))*size
            self.c.move(row[0],0,offset-row[1])
            row[1]=offset

    def frame(self):
        now=monotonic()-self.begin
        going=self.fly(now) if self.points else self.miss(now)
        if going:
            self.g.handles['flight']=self.c.after(16,self.frame)
        else:
            self.done()

    def fly(self,now):
        t=max(0,min(1,(now-KICK)/self.seconds))
        eased=1-(1-t)**3
        level=self.top*eased
        self.jolt=16*max(0,1-abs(now-KICK)/.22) if now>=KICK else 0
        if self.landed:
            self.jolt=14*max(0,1-(now-self.arrived)/.3)
        self.camera(max(0,level-250))
        self.bounce(now,16 if self.landed else 7)
        # The ball swells before the kick, then shrinks into the distance.
        r=54*(1-.2*sin(pi*min(1,now/KICK))) if t==0 else 54-28*min(1,eased*1.6)
        x=W/2+sin(eased*9)*70*(1-eased)
        y=self.y(level)+self.cam
        speed=(1-t)**2 if 0<t<1 else 0
        self.ball(x,y,r,-now*14 if t<1 else 0)
        c=self.c
        tail=min(330,self.top*.9)*speed
        c.coords(self.trail,x-r*.95,y,x+r*.95,y,x-20*cos(eased*9),y+r+tail)
        for streak in self.streaks:
            streak[1]=(streak[1]+speed*70)%(H+300)
            length=230*speed if self.top>300 else 0
            c.coords(streak[2],streak[0],streak[1]-150,streak[0],streak[1]-150+length)
        reached=round(points_at(level)) if t<1 else self.points
        name=self.tier(reached)
        c.itemconfigure(self.number,text=f'+{reached}')
        if t>0 and name!=self.name:
            self.name=name
            for item in (self.number,self.caption,self.trail):
                c.itemconfigure(item,fill=COLOURS[name])
            c.itemconfigure(self.caption,text=name)
        if t>=1 and not self.landed:
            self.landed,self.arrived=True,now
            self.land()
            self.stamp(self.tier(self.points),COLOURS[self.tier(self.points)])
            self.g.burst(W/2,300)
        return not self.landed or now-self.arrived<HOLD+(.5 if self.points==100 else 0)

    def miss(self,now):
        """Off the crossbar, then straight into the camera."""
        bar=.24
        glass=.72
        self.camera(0)
        self.bounce(now,3)
        if now<KICK:
            self.ball(W/2,self.y(0),54*(1-.2*sin(pi*now/KICK)),0)
        elif now<KICK+bar:
            t=(now-KICK)/bar
            self.ball(W/2+60*t,self.y(250*t),54-26*t,-now*14)
        elif now<glass+KICK:
            t=(now-KICK-bar)/(glass-bar)
            self.ball(W/2+60-60*t,self.y(250)+(H/2-self.y(250))*t,28+300*t**3,now*11)
        elif not self.landed:
            self.landed,self.arrived=True,now
            self.land()
            self.crack()
            self.stamp('Off target','#ff6470')
        self.jolt=22*max(0,1-(now-self.arrived)/.35) if self.landed else 0
        return not self.landed or now-self.arrived<HOLD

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

    def stamp(self,text,colour):
        """Slam the verdict across the screen."""
        band=self.c.create_polygon(0,0,0,0,0,0,0,0,fill=colour,outline='')
        words=self.g.label(W/2,498,text,84,INK,'center',width=W-110)
        size=-int(str(self.c.itemcget(words,'font')).split()[-2])
        def step(t):
            self.c.coords(band,-20,468-40*t,W+20,448-40*t,W+20,498+58*t,-20,518+58*t)
            self.c.itemconfigure(words,font=self.g.font(round(size*(2.4-1.4*t))))
        self.g.animate('stamp',.32,step)
