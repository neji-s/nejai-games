"""The Tkinter window: drawing, input and the flow of a match."""
import random
import re
import tkinter as tk
from math import ceil, cos, pi, sin
from time import monotonic
from tkinter import font as tkfont

from .rules import match, points, questions, remember
from .sounds import MatchSound

W, H, M = 960, 640, 48
INK, SURFACE, RAISED, LINE = '#0f1215', '#1b2025', '#2a3138', '#2c333a'
WHITE, SOFT = '#ffffff', '#a3abb3'
GOAL, MISS = '#27d17f', '#ff6470'
FONTS = ('Avenir Next', 'Helvetica Neue', 'Segoe UI', 'Inter', 'Arial')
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
    ('0e63ad ffffff','Huddersfield Town|Reading|Oldham Athletic'), ('f5a12d 151822','Hull City')
]:
    for team in teams.split('|'):
        kits[team] = ['#'+colour for colour in colours.split()]
# Three clubs in red need telling apart when they meet.
kits['Liverpool'] = ['#8f0d24','#ffda77']
kits['Man United'] = ['#c4122f','#151822']
kits['Arsenal'] = ['#ee3338','#ffffff']
SCARVES = ['Man City','Newcastle','Arsenal','Everton','Wolves','Aston Villa','Spurs','Brighton','Watford',
           'Crystal Palace','Liverpool','Norwich City','Chelsea','Leeds United','Blackpool','West Ham']
TITLES = {'Clubs':'Final table'}


def readable(colour):
    """Return white where it is clear enough on this colour, otherwise black."""
    def light(c):
        c=int(c,16)/255
        return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
    level=.2126*light(colour[1:3])+.7152*light(colour[3:5])+.0722*light(colour[5:])
    return WHITE if 1.05/(level+.05)>=3.6 else INK


def blend(a,b,amount):
    return '#'+''.join(f'{round(int(a[i:i+2],16)*(1-amount)+int(b[i:i+2],16)*amount):02x}' for i in (1,3,5))


def clubs_in(prompt):
    """Return the clubs a question is about: two for a pairing, one, or none."""
    found=re.search(r' (?:for|against) (.+)\?$',prompt)
    clubs=found[1].split(' and ') if found else []
    return clubs if clubs and all(c in kits for c in clubs) else []


def share_text(score,results,pairs_only):
    marks=''.join('✅' if gain else '❌' for _,_,gain in results)
    wins=sum(gain>0 for _,_,gain in results)
    mode='Played for both' if pairs_only else 'Mixed quiz'
    return f'⚽ Away Days: {score} pts\n{marks} {wins}/{len(results)}\n{mode}. Can you beat me?'


class Game:
    def __init__(self,root):
        root.title('Away Days')
        root.resizable(False,False)
        self.root=root
        installed=set(tkfont.families(root))
        self.family=next((f for f in FONTS if f in installed),'TkDefaultFont')
        self.c=tk.Canvas(root,width=W,height=H,bg=INK,highlightthickness=0,borderwidth=0)
        self.c.pack()
        self.sound=MatchSound()
        root.protocol('WM_DELETE_WINDOW',lambda: self.shutdown(root))
        self.best=0
        self.pairs_only=False
        self.timed=True
        self.buttons=[]
        self.handles={}
        self.timer=None
        self.entry=tk.Entry(self.c,font=self.font(24),bg=SURFACE,fg=WHITE,insertbackground=WHITE,
                            selectbackground='#4a5661',selectforeground=WHITE,
                            relief='flat',borderwidth=0,highlightthickness=0)
        self.c.bind('<Button-1>',self.click)
        self.c.bind('<Motion>',self.hover)
        self.c.bind('<Leave>',lambda e:self.highlight(None))
        for key in ('<Return>','<KP_Enter>'):
            root.bind(key,self.enter)
        self.home()

    def shutdown(self,root):
        self.sound.close()
        root.destroy()

    def enter(self,event):
        if self.page=='quiz':
            self.submit()
        elif self.page=='home':
            self.start(True)
        elif monotonic()-self.answered>=.5:
            # A double press must not skip the answer or the result.
            if self.page=='answer':
                self.advance()
            else:
                self.start(self.timed)
        return 'break'

    # Drawing

    def clear(self,page):
        for handle in self.handles.values():
            self.c.after_cancel(handle)
        self.handles.clear()
        if self.timer is not None:
            self.c.after_cancel(self.timer)
        self.timer=None
        self.page=page
        self.buttons.clear()
        self.c.delete('all')
        self.c.configure(cursor='')
        self.c.focus_set()

    def animate(self,name,seconds,step):
        """Call step with an eased value from 0 to 1. Leaving the page cancels it."""
        begin=monotonic()
        def frame():
            t=min(1,(monotonic()-begin)/seconds)
            if t<1:
                self.handles[name]=self.c.after(16,frame)
            else:
                self.handles.pop(name,None)
            step(1-(1-t)**4)
        frame()

    def slide(self,tag,distance,seconds=.45):
        """Bring everything with this tag in from the side."""
        self.c.move(tag,distance,0)
        at=[distance]
        def step(t):
            x=distance*(1-t)
            self.c.move(tag,x-at[0],0)
            at[0]=x
        self.animate(tag,seconds,step)

    def count(self,item,total,form):
        self.animate(f'count{item}',.7,lambda t:self.c.itemconfigure(item,text=form.format(round(total*t))))

    def font(self,size,bold=True):
        return (self.family,-size,'bold' if bold else 'normal')

    def label(self,x,y,text,size=16,colour=WHITE,anchor='w',bold=True,width=None,tags=()):
        """Draw one line of text, reducing its size if it would exceed width."""
        while width and size>11 and tkfont.Font(root=self.root,font=self.font(size,bold)).measure(text)>width:
            size-=1
        return self.c.create_text(x,y,text=text,anchor=anchor,fill=colour,font=self.font(size,bold),tags=tags)

    def poly(self,colour,*xy,tags=()):
        return self.c.create_polygon(*xy,fill=colour,outline='',tags=tags)

    def rect(self,x,y,w,h,colour,r=14):
        r=min(r,w/2,h/2)
        xy=[]
        for cx,cy,quarter in [(x+w-r,y+r,3),(x+w-r,y+h-r,0),(x+r,y+h-r,1),(x+r,y+r,2)]:
            for i in range(13):
                angle=(quarter+i/12)*pi/2
                xy+=[cx+r*cos(angle),cy+r*sin(angle)]
        return self.poly(colour,*xy)

    def button(self,x,y,w,h,text,action,fill=RAISED,size=17):
        """Draw a pill. A fill matching the page makes a plain text button."""
        item=self.rect(x,y,w,h,fill,h/2)
        self.buttons.append((x,y,x+w,y+h,item,fill,action))
        return self.label(x+w/2,y+h/2,text,size,readable(fill),'center',width=w-28)

    def highlight(self,active):
        for *_,item,fill,action in self.buttons:
            self.c.itemconfigure(item,fill=blend(fill,readable(fill),.14) if active==item else fill)
        self.c.configure(cursor='hand2' if active else '')

    def hover(self,e):
        self.highlight(next((i for x,y,X,Y,i,_,_ in self.buttons if x<=e.x<=X and y<=e.y<=Y),None))

    def click(self,e):
        for x,y,X,Y,_,_,action in self.buttons:
            if x<=e.x<=X and y<=e.y<=Y:
                action()
                return

    def sound_control(self,x,y):
        def status():
            return 'No audio' if not self.sound.available else 'Sound on' if self.sound.enabled else 'Sound off'
        def toggle():
            if not self.sound.available:
                return
            self.sound.enabled=not self.sound.enabled
            if not self.sound.enabled:
                self.sound.stop()
            self.c.itemconfigure(title,text=status())
        self.button(x-16,y,112,40,'',toggle,INK)
        title=self.label(x,y+20,status(),15,SOFT)

    def scarf(self,left,h,drift=False):
        """Fill the right of the page with slanted bars in club colours."""
        lean=h*.22
        band=62
        for i in range(len(SCARVES)):
            main,trim=kits[SCARVES[i]]
            x=left-band+i*band
            if x>W+lean:
                break
            for a,b,colour in [(0,band+1,main),(band*.4,band*.6,trim)]:
                self.poly(colour,x+a+lean,0,x+b+lean,0,x+b,h,x+a,h,tags='scarf')
        # Hide the bars that have moved past the slanted left edge.
        self.poly(INK,-10,0,left+lean,0,left,h,-10,h)
        if drift:
            self.drift(band)

    def drift(self,band):
        """Move the bars slowly, sending each to the back once it is out of sight."""
        bars=self.c.find_withtag('scarf')
        pairs=[bars[i:i+2] for i in range(0,len(bars),2)]
        edge=self.c.coords(pairs[0][0])[6]
        last=[monotonic()]
        def step():
            now=monotonic()
            self.c.move('scarf',-min(now-last[0],.1)*14,0)
            last[0]=now
            if self.c.coords(pairs[0][0])[6]<=edge-band:
                first=pairs.pop(0)
                for bar in first:
                    self.c.move(bar,band*(len(pairs)+1),0)
                pairs.append(first)
            self.handles['drift']=self.c.after(33,step)
        self.handles['drift']=self.c.after(33,step)

    def burst(self,x,y):
        bits=[]
        for i in range(46):
            size=random.uniform(3,6)
            colour=kits[SCARVES[i%len(SCARVES)]][0]
            item=self.c.create_rectangle(x-size,y-size,x+size,y+size,fill=colour,outline='')
            bits.append((item,random.uniform(-11,11),random.uniform(-13,-2)))
        def step(t):
            for item,vx,vy in bits:
                if t>=60:
                    self.c.delete(item)
                else:
                    self.c.move(item,vx,vy+t*.5)
            if t<60:
                self.handles['burst']=self.c.after(16,step,t+1)
        step(0)

    # Pages

    def home(self):
        self.clear('home')
        self.scarf(520,H,True)
        self.label(M-5,112,'Away',108)
        self.label(M-5,212,'Days',108)
        self.label(M,296,'Name a player who fits the clue.',19,width=450)
        self.label(M,324,'Rarer answers score more. Three in a row adds 30.',16,SOFT,bold=False,width=450)
        self.rect(M,362,420,52,SURFACE,26)
        for i,title in enumerate(['Mixed quiz','Played for both']):
            chosen=i==self.pairs_only
            item=self.button(M+5+205*i,367,205,42,title,lambda i=i:self.mode(bool(i)),RAISED if chosen else SURFACE,16)
            if not chosen:
                self.c.itemconfigure(item,fill=SOFT)
        self.button(M,432,240,60,'Kick off',lambda:self.start(True),WHITE,20)
        self.button(M+252,432,168,60,'Play untimed',lambda:self.start(False),RAISED,16)
        self.label(M,518,'Kick off gives you 20 seconds a question.',14,SOFT,bold=False,width=420)
        if self.best:
            self.label(M+116,590,f'Session best {self.best} pts',15)
        self.sound_control(M,570)

    def mode(self,pairs):
        if pairs!=self.pairs_only:
            self.pairs_only=pairs
            self.home()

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
        self.hero(300)
        if self.timed:
            self.c.create_rectangle(0,300,W,306,fill=RAISED,outline='')
            self.bar=self.c.create_rectangle(0,300,W,306,fill=WHITE,outline='')
            self.clock=self.label(W-M,362,'20',44,anchor='e')
        self.label(M,350,self.prompt,28,width=W-2*M-90)
        self.label(M,384,self.period.replace('   •   ','  ·  '),16,SOFT,bold=False,width=W-2*M-90)
        self.rect(M,424,652,68,WHITE,34)
        self.rect(M+2,426,648,64,SURFACE,32)
        self.entry.delete(0,'end')
        self.c.create_window(M+30,458,window=self.entry,anchor='w',width=590,height=40)
        self.entry.focus_set()
        self.button(W-M-196,424,196,68,'Submit',self.submit,WHITE,20)
        kind=('Club name' if self.category=='Clubs' else 'Manager name or surname'
              if self.category=='Manager of the Season' else 'Player name or surname')
        hint={'Scored for both':'Only Premier League goals count, including on loan.',
              'Played for both':'Only Premier League games count, including on loan.'}
        self.label(M,520,f'{kind}. {hint.get(self.category,"One guess a round.")}',15,SOFT,bold=False,width=620)
        self.sound_control(M,570)
        self.button(W-M-196,570,196,44,'Pass',lambda:self.choose(''),RAISED,16)
        if self.timed:
            self.end=monotonic()+20
            self.tick()

    def header(self,colour):
        parts=[f'Round {5-len(self.schedule)} of 5',f'{self.score} pts']
        if self.streak:
            parts.append(f'{self.streak} in a row')
        self.label(M,40,'  ·  '.join(parts),16,colour,width=380)

    def hero(self,h):
        """Fill the top of the page with the colours of the clubs in the question."""
        clubs=clubs_in(self.prompt)
        if len(clubs)==2:
            (a,trim_a),(b,trim_b)=(kits[c] for c in clubs)
            lean=34
            mid=W/2
            self.poly(a,-W,0,mid+lean,0,mid-lean,h,-W,h,tags='left')
            self.poly(trim_a,mid+lean-46,0,mid+lean-30,0,mid-lean-30,h,mid-lean-46,h,tags='left')
            self.poly(b,mid+lean,0,2*W,0,2*W,h,mid-lean,h,tags='right')
            self.poly(trim_b,mid+lean+30,0,mid+lean+46,0,mid-lean+46,h,mid-lean+30,h,tags='right')
            self.label(M,h/2+14,clubs[0],68,readable(a),width=350,tags='left')
            self.label(W-M,h/2+14,clubs[1],68,readable(b),'e',width=350,tags='right')
            self.label(M,h-42,self.category,16,readable(a),tags='left')
            self.header(readable(a))
            self.slide('left',-W/2)
            self.slide('right',W/2)
        elif clubs:
            main,trim=kits[clubs[0]]
            self.c.create_rectangle(0,0,W,h,fill=main,outline='')
            for x in (700,752,804):
                self.poly(trim,x+68,0,x+94,0,x+26,h,x,h,tags='right')
            self.label(M,h/2+14,clubs[0],84,readable(main),width=620,tags='left')
            self.label(M,h-42,self.category,16,readable(main),tags='left')
            self.header(readable(main))
            self.slide('left',-60)
            self.slide('right',300)
        else:
            self.scarf(690,h)
            self.label(M,h/2+14,TITLES.get(self.category,self.category),68,width=620,tags='left')
            self.header(WHITE)
            self.slide('left',-60)

    def submit(self):
        if self.page=='quiz' and self.entry.get().strip():
            self.choose(self.entry.get().strip())

    def tick(self):
        self.timer=None
        remaining=self.end-monotonic()
        if remaining<=0:
            self.choose(None)
            return
        colour=MISS if remaining<5 else WHITE
        self.c.coords(self.bar,0,300,W*remaining/20,306)
        self.c.itemconfigure(self.bar,fill=colour)
        self.c.itemconfigure(self.clock,text=str(ceil(remaining)),fill=colour)
        self.timer=self.c.after(33,self.tick)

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
            summary=' and '.join(clubs_in(self.prompt))
        self.results.append((summary,reply,gain))

        self.c.create_rectangle(0,0,W,236,fill=GOAL if correct else SURFACE,outline='')
        ink=INK if correct else WHITE
        self.header(ink)
        verdict='Hat-trick! 30 bonus points' if bonus else 'Goal!' if correct else 'Off target' if raw else 'No points'
        self.label(M,98,verdict,20,ink if correct else MISS,tags='left')
        self.label(M,146,reply,60,ink,width=575,tags='left')
        if correct:
            self.label(M,200,self.answers[name],18,ink,bold=False,tags='left')
        total=self.label(W-M,146,f'+{gain}',84,ink,'e')
        if correct:
            self.count(total,gain,'+{}')
        self.slide('left',-60)

        self.label(M,272,self.prompt,20,width=640)
        self.label(M,298,self.period.replace('   •   ','  ·  '),15,SOFT,bold=False,width=640)
        self.label(W-M,272,f'{len(self.answers)} possible answers',15,SOFT,'e',False)
        choices=list(self.answers)
        random.shuffle(choices)
        for i,n in enumerate(sorted(choices,key=points,reverse=True)[:3]):
            y=354+58*i
            self.c.create_line(M,y-28,W-M,y-28,fill=LINE)
            self.label(M,y,n,20,width=400)
            self.label(500,y,self.answers[n],16,SOFT,bold=False,width=280)
            self.label(W-M,y,f'{points(n)} pts',18,anchor='e')
        self.label(M,518,'Best answers shown.' if len(self.answers)>3 else '',14,SOFT,bold=False)
        self.sound_control(M,564)
        self.button(W-M-240,554,240,60,'Next round' if self.schedule else 'See result',self.advance,WHITE,20)
        if bonus:
            self.burst(W-160,150)
        self.answered=monotonic()

    def finish(self):
        self.clear('finish')
        self.sound.play('finish')
        record=self.score>self.best
        self.best=max(self.best,self.score)
        wins=sum(g>0 for _,_,g in self.results)
        self.scarf(610,236)
        self.label(M,40,'Full time',16)
        total=self.label(M-4,122,str(self.score),116)
        self.count(total,self.score,'{}')
        verdict='Perfect game' if wins==5 else f'{wins} of 5 correct'
        best='New session best' if record else f'Session best {self.best}'
        self.label(M,202,f'points  ·  {verdict}  ·  {best}',18,width=540)
        for i,(category,reply,gain) in enumerate(self.results):
            y=270+i*52
            if i:
                self.c.create_line(M,y-26,W-M,y-26,fill=LINE)
            self.c.create_oval(M,y-6,M+12,y+6,fill=GOAL if gain else MISS,outline='')
            self.label(M+32,y,reply,18,width=360)
            self.label(470,y,category,16,SOFT,bold=False,width=340)
            self.label(W-M,y,f'+{gain}',18,WHITE if gain else SOFT,'e')
        self.button(M,554,200,60,'Play again',lambda:self.start(self.timed),WHITE,20)
        share=self.button(M+212,554,200,60,'Copy result',lambda:self.share(share))
        self.button(M+424,554,168,60,'Main menu',self.home)
        self.sound_control(W-M-76,564)
        if wins==5:
            self.burst(300,130)
        self.answered=monotonic()

    def share(self,label):
        self.root.clipboard_clear()
        self.root.clipboard_append(share_text(self.score,self.results,self.pairs_only))
        self.c.itemconfigure(label,text='Copied')
        self.handles['share']=self.c.after(1800,lambda:self.c.itemconfigure(label,text='Copy result'))


def main():
    window=tk.Tk()
    Game(window)
    window.mainloop()
