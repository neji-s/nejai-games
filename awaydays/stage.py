"""A small 3D stadium drawn on the canvas: camera, pitch, crowd, players and ball.

Distances are in metres. x runs across the pitch with 0 in the middle of the goal, y is height, and
z is the distance from the goal line, so everyone attacks towards z = 0.
"""
from math import atan2, cos, hypot, pi, sin

from .style import INK, WHITE, blend

W, H = 960, 640
FOCUS = 820
NEAR = .8
SIZE = 1.16         # Players are drawn slightly large so they read clearly.
SKINS = ['#f1c9a5','#d9a47a','#a86f45','#6f4527']
HAIRS = ['#2b1d14','#15100d','#6b4423','#c79a4b']


def between(keys, t):
    """Follow a smooth path through keys of (time, value, value...)."""
    if t<=keys[0][0]:
        return list(keys[0][1:])
    if t>=keys[-1][0]:
        return list(keys[-1][1:])
    i=next(i for i in range(len(keys)-1) if t<keys[i+1][0])
    a,b=keys[i],keys[i+1]
    before,after=keys[max(0,i-1)],keys[min(len(keys)-1,i+2)]
    gap=b[0]-a[0]
    s=(t-a[0])/gap
    out=[]
    for k in range(1,len(a)):
        # The speed at each key comes from its neighbours. The path starts and ends at rest.
        go=(b[k]-before[k])/(b[0]-before[0]) if i else 0
        stop=(after[k]-a[k])/(after[0]-a[0]) if i+2<len(keys) else 0
        out.append((2*s**3-3*s*s+1)*a[k]+(s**3-2*s*s+s)*gap*go+(3*s*s-2*s**3)*b[k]+(s**3-s*s)*gap*stop)
    return out


# A pose is a set of joint angles in radians. Anything left out is 0.
JOINTS = ('lean','hip_l','knee_l','hip_r','knee_r','arm_l','out_l','elbow_l','arm_r','out_r','elbow_r','pitch','roll')


def pose(**angles):
    return [angles.get(joint,0) for joint in JOINTS]


def mix(a,b,amount):
    return [x+(y-x)*amount for x,y in zip(a,b)]


def running(phase,effort):
    """One moment of a run. Effort goes from 0 for standing to 1 for sprinting."""
    s,c=sin(phase),cos(phase)
    return pose(lean=.08+.2*effort,
                hip_l=(.16+.82*s)*effort,knee_l=.12+(.3+1.15*max(0,c))*effort,
                hip_r=(.16-.82*s)*effort,knee_r=.12+(.3+1.15*max(0,-c))*effort,
                arm_l=-.95*s*effort,out_l=.22,elbow_l=.3+1.2*effort,
                arm_r=.95*s*effort,out_r=.22,elbow_r=.3+1.2*effort)


WIND = pose(lean=.05,hip_l=.25,knee_l=.35,hip_r=-.95,knee_r=1.5,arm_l=.5,out_l=1.25,elbow_l=.3,arm_r=-.7,out_r=.5,elbow_r=.4)
STRIKE = pose(lean=.32,hip_l=-.1,knee_l=.2,hip_r=.4,knee_r=.12,arm_l=.2,out_l=1.2,elbow_l=.3,arm_r=-.4,out_r=.7,elbow_r=.4)
FOLLOW = pose(lean=.02,hip_l=-.25,knee_l=.15,hip_r=1.35,knee_r=.15,arm_l=.9,out_l=.7,elbow_l=.3,arm_r=-.8,out_r=.6,elbow_r=.3)
TAP = pose(lean=.1,hip_l=-.15,knee_l=.25,hip_r=.7,knee_r=.1,arm_l=.3,out_l=.9,elbow_l=.4,arm_r=-.4,out_r=.6,elbow_r=.4)
SLIDE = pose(hip_l=.35,knee_l=1.7,hip_r=.3,knee_r=.05,arm_l=-.7,out_l=.8,arm_r=-.5,out_r=1.2,pitch=1.2)
CHEER = pose(lean=-.12,arm_l=2.6,out_l=.5,elbow_l=.2,arm_r=2.6,out_r=.5,elbow_r=.2)
KNEES = pose(lean=-.25,hip_l=.05,knee_l=1.75,hip_r=.05,knee_r=1.75,arm_l=.2,out_l=1.45,elbow_l=.3,arm_r=.2,out_r=1.45,elbow_r=.3)
SLUMP = pose(lean=.22,knee_l=.15,knee_r=.15,arm_l=2.2,out_l=.55,elbow_l=2.1,arm_r=2.2,out_r=.55,elbow_r=2.1)
DUCK = pose(lean=.95,hip_l=1.5,knee_l=2.3,hip_r=1.2,knee_r=2.2,arm_l=2.1,out_l=.4,elbow_l=2,arm_r=2.1,out_r=.4,elbow_r=2)
READY = pose(lean=.3,hip_l=.55,knee_l=.9,hip_r=.55,knee_r=.9,arm_l=.5,out_l=.8,elbow_l=.6,arm_r=.5,out_r=.8,elbow_r=.6)
LOOK = pose(lean=-.22,knee_l=.1,knee_r=.1,arm_l=.3,out_l=.5,elbow_l=.2,arm_r=2.2,out_r=.3,elbow_r=1.9)
NOD = pose(lean=.5,hip_l=-.4,knee_l=.9,hip_r=-.3,knee_r=1,arm_l=-.6,out_l=.9,elbow_l=.7,arm_r=-.6,out_r=.9,elbow_r=.7)


def dive(side):
    return pose(lean=-.05,hip_l=.5 if side>0 else -.2,knee_l=.9 if side>0 else .2,
                hip_r=-.2 if side>0 else .5,knee_r=.2 if side>0 else .9,
                arm_l=2.8,out_l=.15,arm_r=2.8,out_r=.15,roll=1.35*side)


def after(t,*steps):
    """Move through (time, pose) steps and stay in the last one."""
    for (a,first),(b,second) in zip(steps,steps[1:]):
        if t<b:
            s=max(0,(t-a)/(b-a))
            return mix(first,second,s*s*(3-2*s))
    return steps[-1][1]


def act(name,t,base):
    """Return the pose and height of an action, t seconds after it began."""
    arc=lambda length,height: height*max(0,4*(t/length)*(1-t/length)) if 0<t<length else 0
    if name in ('kick','tap'):
        # The boot meets the ball .2 seconds in.
        end=FOLLOW if name=='kick' else TAP
        return after(t,(0,base),(.11,WIND if name=='kick' else mix(base,WIND,.5)),(.2,STRIKE),(.32,end),(.42,end),(.62,base)),0
    if name=='slide':
        return after(t,(0,base),(.18,SLIDE)),0
    if name in ('left','right'):
        return after(t,(0,base),(.12,READY),(.32,dive(1 if name=='right' else -1))),arc(.75,.75)
    if name=='sprawl':
        return after(t,(0,base),(.2,READY),(.42,SLIDE)),0
    if name=='head':
        return after(t,(0,base),(.15,mix(base,LOOK,.4)),(.3,NOD),(.5,base)),arc(.55,.75)
    if name=='overhead':
        # Contact is .5 seconds in, upside down.
        up=pose(lean=.2,hip_l=1.5,knee_l=.7,hip_r=.1,knee_r=1.2,out_l=1.2,out_r=1.2,pitch=1.3)
        hit=pose(lean=.35,hip_l=.3,knee_l=.6,hip_r=1.65,knee_r=.05,out_l=1.4,out_r=1.4,pitch=1.95)
        flat=pose(hip_l=.9,knee_l=.9,hip_r=1.2,knee_r=.5,out_l=1.3,out_r=1.3,pitch=1.6)
        return after(t,(0,base),(.14,READY),(.34,up),(.5,hit),(.85,flat)),arc(.9,1.15)
    if name=='cheer':
        return after(t,(0,base),(.2,base[:5]+CHEER[5:])),abs(sin(t*7))*.28
    if name=='blown':
        return after(t,(0,base),(.25,pose(hip_l=1.1,knee_l=.3,hip_r=1.4,knee_r=.4,arm_l=1.5,out_l=.6,arm_r=1.7,out_r=.6,pitch=1.2))),arc(.6,.8)
    still={'knees':KNEES,'slump':SLUMP,'duck':DUCK,'ready':READY,'look':LOOK}[name]
    return after(t,(0,base),(.25,still)),0


class Player:
    """Someone on the pitch. path is (time, x, z) keys and acts is (time, action) pairs."""

    def __init__(self,kit,path,acts=(),name='',number='',skin=0,hair=0,mop=False):
        self.kit,self.path,self.acts=kit,path,acts
        self.name,self.number,self.mop=name,number,mop
        self.skin,self.hair=SKINS[skin],HAIRS[hair]
        self.heading=None
        self.phase=0.0
        self.items=None

    def at(self,t):
        return between(self.path,t)

    def motion(self,t):
        (x,z),(X,Z)=self.at(t-.04),self.at(t+.04)
        return (X-x)/.08,(Z-z)/.08

    def draw(self,stage,t,dt,ball):
        if self.items is None:
            self.build(stage)
        x,z=self.at(t)
        vx,vz=self.motion(t)
        speed=hypot(vx,vz)
        current=next(((at,name) for at,name in reversed(self.acts) if t>=at),None)
        if current and current[1]=='run':
            current=None
        fixed=current and current[1] in ('left','right','sprawl','overhead','blown','knees')
        want=atan2(vx,-vz) if speed>1.2 else atan2(ball[0]-x,-(ball[2]-z))
        if self.heading is None:
            self.heading=want
        elif not fixed:
            turn=(want-self.heading+pi)%(2*pi)-pi
            self.heading+=max(-13*dt,min(13*dt,turn))
        self.phase+=speed*dt*2.05/(.55+.075*speed)*.62
        body=running(self.phase,min(1,speed/6.5))
        lift=0
        if current:
            body,lift=act(current[1],t-current[0],body)
        self.place(stage,x,z,body,lift)

    def build(self,stage):
        c=stage.c
        shirt,trim,shorts,socks=self.kit
        line=lambda colour: c.create_line(0,0,0,0,fill=colour,capstyle='round',joinstyle='round')
        shape=lambda colour: c.create_polygon(0,0,0,0,0,0,fill=colour,outline=colour,joinstyle='round')
        oval=lambda colour: c.create_oval(0,0,0,0,fill=colour,outline='')
        self.shadow=c.create_polygon(0,0,0,0,0,0,fill=stage.shade,outline='',smooth=True)
        far=lambda colour: blend(colour,INK,.16)
        self.legs=[[line(far(self.skin)),line(far(socks)),line(INK)],[line(self.skin),line(socks),line(INK)]]
        self.arms=[[line(far(self.skin)),line(far(trim))],[line(self.skin),line(trim)]]
        self.shorts=[line(far(shorts)),line(shorts)]
        self.torso,self.back,self.head=shape(shirt),shape(shorts),oval(self.skin)
        self.hair_item=oval(self.hair)
        self.text=c.create_text(0,0,text=self.number,fill=trim if trim!=shirt else WHITE,font=stage.g.font(12))
        self.items=True

    def place(self,stage,x,z,body,lift):
        """Work out where every joint is, then draw the figure from the far side to the near side."""
        a=dict(zip(JOINTS,body))
        # Joints as (forward, right, up) from the hips.
        points={}
        lean=(sin(a['lean']),cos(a['lean']))
        for side,sign in (('l',-1),('r',1)):
            hip=(0,.1*sign,0)
            h=a['hip_'+side]
            s=h-a['knee_'+side]
            knee=(.44*sin(h),.12*sign,-.44*cos(h))
            foot=(knee[0]+.45*sin(s),.12*sign,knee[2]-.45*cos(s))
            toe=(foot[0]+.2*cos(s*.7),.14*sign,foot[2]+.2*sin(s*.7)-.02)
            shoulder=(.53*lean[0],.21*sign,.53*lean[1])
            out,arm=a['out_'+side],a['arm_'+side]
            bend=arm+a['elbow_'+side]
            elbow=(shoulder[0]+.29*sin(arm)*cos(out),shoulder[1]+.29*sin(out)*sign,shoulder[2]-.29*cos(arm)*cos(out))
            hand=(elbow[0]+.27*sin(bend)*cos(out*.6),elbow[1]+.27*sin(out*.6)*sign,elbow[2]-.27*cos(bend)*cos(out*.6))
            sleeve=tuple(p+(q-p)*.62 for p,q in zip(shoulder,elbow))
            for key,value in zip(('hip','knee','foot','toe','shoulder','elbow','hand','sleeve'),
                                 (hip,knee,foot,toe,shoulder,elbow,hand,sleeve)):
                points[key+side]=value
        points['head']=(.78*lean[0]+.03,0,.78*lean[1])
        points['hair']=(.76*lean[0]-.03,0,.83*lean[1])
        points['chest']=(.3*lean[0]-.1,0,.3*lean[1])
        cp,sp,cr,sr=cos(a['pitch']),sin(a['pitch']),cos(a['roll']),sin(a['roll'])
        ch,sh=cos(self.heading),sin(self.heading)
        turned={}
        for key,(f,r,u) in points.items():
            f,u=f*cp-u*sp,u*cp+f*sp
            r,u=r*cr+u*sr,u*cr-r*sr
            turned[key]=(f,r,u)
        # Stand the lowest joint on the grass, whatever the pose.
        ground=lift+.06-min(u for _,_,u in turned.values())
        flat={}
        for key,(f,r,u) in turned.items():
            f,r=f*SIZE,r*SIZE
            flat[key]=stage.project(x+f*sh+r*ch,(u+ground)*SIZE,z-f*ch+r*sh)
        self.flat=flat
        self.depth=stage.depth(x,z)
        c=stage.c
        if self.depth<NEAR+.6:
            return c.itemconfigure(self.shadow,state='hidden') or self.show(c,'hidden')
        self.show(c,'normal')
        k=stage.zoom(self.depth)*SIZE
        w=lambda size: max(1,size*k)
        spread=.34+.1*lift
        c.coords(self.shadow,*[v for i in range(10) for v in stage.project(
            x+spread*1.35*cos(i*pi/5)+.12,.01,z+spread*sin(i*pi/5))])
        # The far arm and leg go behind the body.
        away=0 if flat_depth(stage,x,z,ch,sh,-1)>flat_depth(stage,x,z,ch,sh,1) else 1
        order=[('l','r')[away],('r','l')[away]]
        for layer,side in enumerate(order):
            p=lambda key: flat[key+side]
            skin,sock,boot=self.legs[layer]
            for item,path,width in [(skin,(*p('hip'),*p('knee'),*p('foot')),.145),
                                    (sock,(*middle(p('knee'),p('foot'),.25),*p('foot')),.15),
                                    (boot,(*p('foot'),*p('toe')),.12),
                                    (self.shorts[layer],(*p('hip'),*middle(p('hip'),p('knee'),.62)),.235),
                                    (self.arms[layer][0],(*p('shoulder'),*p('elbow'),*p('hand')),.1),
                                    (self.arms[layer][1],(*p('shoulder'),*p('sleeve')),.15)]:
                c.coords(item,*path)
                c.itemconfigure(item,width=w(width))
        c.coords(self.torso,*flat['shoulderl'],*flat['shoulderr'],*flat['hipr'],*flat['hipl'])
        c.itemconfigure(self.torso,width=w(.17))
        c.coords(self.back,*flat['hipl'],*flat['hipr'],*flat['hipr'],*flat['hipl'])
        c.itemconfigure(self.back,width=w(.2))
        for item,key,size in [(self.head,'head',.15),(self.hair_item,'hair',.2 if self.mop else .148)]:
            X,Y=flat[key]
            c.coords(item,X-size*k,Y-size*k,X+size*k,Y+size*k)
        # The number shows only when the player's back is towards the camera.
        behind=self.facing_away(stage,x,z)
        size=int(.3*k)
        if behind and size>7 and abs(a['pitch'])+abs(a['roll'])<.5:
            c.coords(self.text,*flat['chest'])
            c.itemconfigure(self.text,state='normal',font=stage.g.font(size))
        else:
            c.itemconfigure(self.text,state='hidden')
        stack=[self.shadow,self.arms[0][0],self.arms[0][1],*self.legs[0],self.shorts[0],*self.legs[1],self.shorts[1],
               self.back,self.torso,self.text]
        near=[self.arms[1][0],self.arms[1][1]]
        head=[self.head,self.hair_item] if behind else [self.hair_item,self.head]
        self.stack=stack+head+near

    def show(self,c,state):
        if self.items!=state:
            for item in [self.shadow,*sum(self.legs,[]),*sum(self.arms,[]),*self.shorts,self.torso,self.back,
                         self.head,self.hair_item,self.text]:
                c.itemconfigure(item,state=state)
            self.items=state
            self.stack=[]

    def facing_away(self,stage,x,z):
        return sin(self.heading)*(x-stage.eye[0])-cos(self.heading)*(z-stage.eye[2])>0


def middle(a,b,amount):
    return a[0]+(b[0]-a[0])*amount,a[1]+(b[1]-a[1])*amount


def flat_depth(stage,x,z,ch,sh,sign):
    return stage.depth(x+.3*sign*ch,z+.3*sign*sh)


class Stage:
    """The camera and everything that never moves."""

    def __init__(self,game,rng,colours,sky=('#4c86c9','#a9d2ee'),grass=('#2f9e55','#2a9150')):
        self.g,self.c,self.rng=game,game.c,rng
        self.shade=blend(grass[1],INK,.38)
        self.net_hit=None
        c=self.c
        self.sky=[c.create_rectangle(0,0,0,0,fill=blend(sky[0],sky[1],i/7),outline='') for i in range(8)]
        self.shapes=[]
        def shape(colour,*corners):
            self.shapes.append((c.create_polygon(0,0,0,0,0,0,fill=colour,outline=''),corners))
        # Stands: one behind the goal and one along each side.
        shape('#222a32',(-90,0,-9),(90,0,-9),(90,15,-32),(-90,15,-32))
        shape('#171c21',(-90,15,-32),(90,15,-32),(90,19,-32),(-90,19,-32))
        for s in (-1,1):
            shape('#222a32',(s*42,0,-9),(s*42,0,120),(s*66,15,120),(s*66,15,-9))
            shape('#171c21',(s*66,15,-32),(s*66,15,120),(s*66,19,120),(s*66,19,-32))
        self.rows=[]
        for i in range(6):
            self.crowd(colours,(-62,1.6+i*2.4,-11-i*3.6),(62,1.6+i*2.4,-11-i*3.6),66)
        for s in (-1,1):
            for i in range(4):
                self.crowd(colours,(s*(44+i*5.4),1.6+i*3.4,-6),(s*(44+i*5.4),1.6+i*3.4,96),42)
        shape(grass[1],(-42,0,-9),(42,0,-9),(42,0,125),(-42,0,125))
        for i in range(10):
            shape(grass[0],(-42,0,i*11),(42,0,i*11),(42,0,i*11+5.5),(-42,0,i*11+5.5))
        for i in range(10):
            shape(colours[i%len(colours)],(-40+i*8,0,-8),(-32.4+i*8,0,-8),(-32.4+i*8,1,-8),(-40+i*8,1,-8))
        def line(x,z,X,Z):
            wide=.07
            if x==X:
                shape('#dff0e4',(x-wide,0,z),(x+wide,0,z),(x+wide,0,Z),(x-wide,0,Z))
            else:
                shape('#dff0e4',(x,0,z-wide),(X,0,z-wide),(X,0,z+wide),(x,0,z+wide))
        for x,z,X,Z in [(-34,0,34,0),(-34,52.5,34,52.5),(-34,0,-34,105),(34,0,34,105),
                        (-20.2,0,-20.2,16.5),(20.2,0,20.2,16.5),(-20.2,16.5,20.2,16.5),
                        (-9.2,0,-9.2,5.5),(9.2,0,9.2,5.5),(-9.2,5.5,9.2,5.5)]:
            line(x,z,X,Z)
        self.curves=[(c.create_line(0,0,0,0,fill='#dff0e4'),
                      [(9.15*sin(i*pi/20),52.5+9.15*cos(i*pi/20)) for i in range(41)],52.5),
                     (c.create_line(0,0,0,0,fill='#dff0e4'),
                      [(9.15*sin(a),11+9.15*cos(a)) for a in [-.92+i*.092 for i in range(21)]],19)]
        self.spot=c.create_oval(0,0,0,0,fill='#dff0e4',outline='')
        self.mesh=self.netting()
        self.net=[c.create_line(0,0,0,0,fill='#e6efe9',width=1) for _ in self.mesh]
        self.posts=c.create_line(0,0,0,0,fill=WHITE,capstyle='round',joinstyle='round')
        self.look((0,5,30),(0,1,0))

    # Camera

    def look(self,eye,target,shake=(0,0)):
        self.eye=eye
        f=[b-a for a,b in zip(eye,target)]
        size=(f[0]**2+f[1]**2+f[2]**2)**.5
        f=[v/size for v in f]
        across=hypot(f[0],f[2])
        self.right=(-f[2]/across,0,f[0]/across)
        r=self.right
        self.up=(-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1])
        self.forward=f
        self.shake=shake

    def view(self,x,y,z):
        x,y,z=x-self.eye[0],y-self.eye[1],z-self.eye[2]
        r,u,f=self.right,self.up,self.forward
        return x*r[0]+z*r[2],x*u[0]+y*u[1]+z*u[2],x*f[0]+y*f[1]+z*f[2]

    def depth(self,x,z):
        return self.view(x,1,z)[2]

    def zoom(self,depth):
        return FOCUS/max(NEAR,depth)

    def screen(self,a,b,depth):
        k=FOCUS/max(NEAR,depth)
        return W/2+a*k+self.shake[0],H/2-b*k+self.shake[1]

    def project(self,x,y,z):
        return self.screen(*self.view(x,y,z))

    # Scenery

    def netting(self):
        """One line for each side of the net, passing along every string."""
        sheets=[]
        def sheet(corner,across,down,n,m):
            path=[]
            sheets.append(path)
            at=lambda i,j: tuple(corner[k]+across[k]*i/n+down[k]*j/m for k in range(3))
            for i in range(n+1):
                path.extend(at(i,j if i%2==0 else m-j) for j in range(m+1))
            back=n%2==0
            for j in range(m+1):
                J=m-j if back else j
                path.extend(at(n-i if j%2==0 else i,J) for i in range(n+1))
        sheet((-3.66,2.44,0),(0,0,-2),(0,-2.44,0),3,5)
        sheet((-3.66,2.44,-2),(7.32,0,0),(0,-2.44,0),16,6)
        sheet((3.66,2.44,-2),(0,0,2),(0,-2.44,0),3,5)
        sheet((-3.66,2.44,-2),(7.32,0,0),(0,0,2),16,2)
        return sheets

    def crowd(self,colours,start,end,count):
        """A row of supporters, split into groups by shirt so that each group is a single shape."""
        groups={}
        for i in range(count):
            t=(i+self.rng.uniform(.2,.8))/count
            spot=[a+(b-a)*t for a,b in zip(start,end)]
            arms=self.rng.random()<.35
            groups.setdefault(self.rng.choice(colours),[]).append((spot,arms))
        for colour,people in groups.items():
            item=self.c.create_polygon(0,0,0,0,0,0,fill=blend(colour,'#222a32',.12),outline='')
            heads=self.c.create_polygon(0,0,0,0,0,0,fill=self.rng.choice(SKINS),outline='')
            self.rows.append((item,heads,people,self.rng.uniform(0,2*pi)))
        # Seats in front of the row, which also hide the line joining the group.
        self.shapes.append((self.c.create_polygon(0,0,0,0,0,0,fill='#1a2027',outline=''),
                            [(x,y+dy,z) for (x,y,z),dy in ((start,-1.35),(end,-1.35),(end,-.85),(start,-.85))]))

    def draw(self,t,noise):
        c=self.c
        horizon=max(-H,min(H,H/2+FOCUS*self.forward[1]/max(.05,hypot(self.forward[0],self.forward[2]))))
        for i,item in enumerate(self.sky):
            c.coords(item,-40,horizon-H+i*H/8,W+40,H+40 if i==7 else horizon-H+(i+1)*H/8+1)
        if horizon-H>-40:
            c.coords(self.sky[0],-40,-40,W+40,horizon-H+H/8+1)
        for item,corners in self.shapes:
            c.coords(item,*self.cut([self.view(*p) for p in corners]))
        for item,heads,people,start in self.rows:
            hop=abs(sin(t*8+start))*noise
            bodies,faces=[],[]
            for (x,y,z),arms in people:
                a,b,d=self.view(x,y+hop,z)
                if d<4:
                    continue
                X,Y=self.screen(a,b,d)
                k=FOCUS/d
                if -40<X<W+40 and -40<Y<H+90:
                    w,h=.5*k,1.1*k
                    foot=Y+(1.1+hop)*k
                    if arms and noise>.3:
                        bodies+=[X-w,foot,X-w,Y-h*.95,X-w*.55,Y-h*.95,X-w*.5,Y,X+w*.5,Y,X+w*.55,Y-h*.95,X+w,Y-h*.95,X+w,foot]
                    else:
                        bodies+=[X-w,foot,X-w,Y+.1*h,X-w*.6,Y,X+w*.6,Y,X+w,Y+.1*h,X+w,foot]
                    r=.3*k
                    # Each head returns to its own neck, so the joining line has no thickness.
                    faces+=[X,foot,X,Y,X-r,Y-.5*r,X-r,Y-1.5*r,X-.4*r,Y-2.1*r,X+.4*r,Y-2.1*r,X+r,Y-1.5*r,X+r,Y-.5*r,X,Y,X,foot]
            c.coords(item,*(bodies or [0]*6))
            c.coords(heads,*(faces or [0]*6))
        for item,points,middle_z in self.curves:
            path=[]
            for x,z in points:
                a,b,d=self.view(x,.01,z)
                if d>NEAR:
                    path+=self.screen(a,b,d)
            c.coords(item,*(path if len(path)>3 else [-9]*4))
            c.itemconfigure(item,width=max(1,.13*self.zoom(self.depth(0,middle_z))) if self.depth(0,middle_z)>NEAR else 2)
        X,Y=self.project(0,.01,11)
        k=self.zoom(self.depth(0,11))*.14 if self.depth(0,11)>NEAR else 0
        c.coords(self.spot,X-k,Y-k*.4,X+k,Y+k*.4)
        self.goal(t)

    def goal(self,t):
        c=self.c
        if self.depth(0,-2)<NEAR+1:
            for item in self.net:
                c.coords(item,-9,-9,-9,-9)
            c.coords(self.posts,-9,-9,-9,-9)
            return
        push=0
        if self.net_hit:
            hx,hy,start,force=self.net_hit
            s=t-start
            push=force*max(0,1-s/1.1)*cos(min(s,1.1)*9) if s>.05 else force*s/.05
        k=self.zoom(self.depth(0,0))
        for item,sheet in zip(self.net,self.mesh):
            path=[]
            for x,y,z in sheet:
                if push and z<-1:
                    z-=push*2.718**(-((x-hx)**2+(y-hy)**2)/1.6)
                path+=self.project(x,y,z)
            c.coords(item,*path)
            c.itemconfigure(item,width=max(1,.022*k))
        c.coords(self.posts,*[v for p in ((-3.72,0),(-3.72,2.5),(3.72,2.5),(3.72,0)) for v in self.project(p[0],p[1],0)])
        c.itemconfigure(self.posts,width=max(2,.13*k))

    def cut(self,points):
        """Trim a shape at the camera, since anything behind it cannot be projected."""
        out=[]
        for i,p in enumerate(points):
            q=points[i-1]
            if (p[2]>NEAR)!=(q[2]>NEAR):
                s=(NEAR-q[2])/(p[2]-q[2])
                out+=self.screen(*[a+(b-a)*s for a,b in zip(q,p)])
            if p[2]>NEAR:
                out+=self.screen(*p)
        return out or [-9]*6


class Ball:
    """Follows a list of flights and carries, worked out from the time alone."""

    def __init__(self,stage,start,moves):
        self.start,self.moves=start,moves
        c=stage.c
        self.shadow=c.create_oval(0,0,0,0,fill=stage.shade,outline='')
        self.trail=c.create_polygon(0,0,0,0,0,0,fill=WHITE,outline='')
        self.edge=c.create_oval(0,0,0,0,fill=INK,outline='')
        self.white=c.create_oval(0,0,0,0,fill=WHITE,outline='')
        self.patches=[c.create_polygon(0,0,0,0,0,0,fill=INK) for _ in range(6)]
        self.stack=[self.trail,self.edge,self.white,*self.patches]
        self.fast=[]

    def at(self,t):
        """A move is (end, x, y, z, rise, bend) for a flight or (end, player) for a dribble."""
        x,y,z=self.start
        begin=0
        for move in self.moves:
            end=move[0]
            s=min(1,max(0,(t-begin)/(end-begin)))
            if len(move)==2:
                player=move[1]
                now=min(t,end)
                px,pz=player.at(now)
                vx,vz=player.motion(now)
                speed=max(.01,hypot(vx,vz))
                ahead=.62+.42*abs(sin(now*8))*min(1,speed/7)
                join=min(1,(now-begin)/.12)
                goal=(px+vx/speed*ahead,.13,pz+vz/speed*ahead)
                here=tuple(a+(b-a)*join for a,b in zip((x,y,z),goal))
            else:
                _,X,Y,Z,rise,bend=move
                bow=4*s*(1-s)
                here=(x+(X-x)*s+bend*bow,y+(Y-y)*s+rise*bow,z+(Z-z)*s)
            if t<end:
                return here
            x,y,z=here
            begin=end
        return x,y,z

    def draw(self,stage,t,colour=WHITE,fire=False):
        c=stage.c
        x,y,z=self.at(t)
        self.depth=stage.depth(x,z)
        a,b,d=stage.view(x,y,z)
        if d<NEAR:
            for item in (self.shadow,*self.stack):
                c.coords(item,*([-9]*(4 if item in (self.shadow,self.edge,self.white) else 6)))
            return
        X,Y=stage.screen(a,b,d)
        r=(.42 if fire else .17)*FOCUS/d
        k=FOCUS/d
        sx,sy=stage.project(x,.01,z)
        flat=max(.05,.17-.01*y)*k
        c.coords(self.shadow,sx-flat*1.3,sy-flat*.45,sx+flat*1.3,sy+flat*.45)
        # The trail narrows through the last few places the ball has been.
        left,right=[],[]
        for i in range(8):
            p=stage.view(*self.at(t-i*.022))
            if p[2]<NEAR:
                break
            px,py=stage.screen(*p)
            w=r*(1-i/8)*.9
            if i==0:
                last=(px,py)
            dx,dy=px-last[0],py-last[1]
            n=hypot(dx,dy) or 1
            left+=[px-dy/n*w,py+dx/n*w]
            right=[px+dy/n*w,py-dx/n*w]+right
            last=(px,py)
        now,then=self.at(t),self.at(t-.05)
        moving=sum((p-q)**2 for p,q in zip(now,then))**.5/.05
        c.coords(self.trail,*(left+right if moving>13 and len(left)>4 else [-9]*6))
        c.itemconfigure(self.trail,fill=colour)
        draw_ball(c,self.edge,self.white,self.patches,X,Y,r,-t*(14 if moving>2 else 0))


def draw_ball(c,edge,white,patches,x,y,r,turn):
    c.coords(edge,x-r*1.12,y-r*1.12,x+r*1.12,y+r*1.12)
    c.coords(white,x-r,y-r,x+r,y+r)
    for i,patch in enumerate(patches):
        # One pentagon in the middle and five partly hidden around the edge.
        a=turn+i*2*pi/5
        dist=0 if i==5 else .8*r
        size=.34*r if i==5 else .24*r
        cx,cy=x+dist*cos(a),y+dist*sin(a)
        c.coords(patch,*[v for k in range(5) for v in (cx+size*cos(a+k*2*pi/5),cy+size*sin(a+k*2*pi/5))])
