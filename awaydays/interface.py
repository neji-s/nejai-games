"""The Tkinter window: drawing, input and the flow of a match."""
import random
import tkinter as tk
from math import ceil, cos, pi, sin
from time import monotonic
from tkinter import font as tkfont

from .goals import Goal
from .journey import BASE, Journey
from .rules import (daily_number, daily_result, match, points, questions, remember, save_daily, suggest, tier)
from .sounds import MatchSound, slug
from .style import GOAL, INK, LINE, MISS, RAISED, SCARVES, SOFT, SURFACE, WHITE, blend, kits, readable

W, H, M = 960, 640, 48
SECONDS = 20
CHOOSING = 5  # Seconds you always get to pick a suggestion.
FONTS = ('Avenir Next', 'Helvetica Neue', 'Segoe UI', 'Inter', 'Arial')
MODES = [('daily','Daily'),('mixed','Mixed')]
MARKS = {'Only the away end knows':'⭐','Puskas worthy':'🏆','Worldie':'⚡','Solid finish':'⚽','Tap-in':'✅'}


def share_text(score,results,mode,number=0):
    marks=''.join(MARKS[tier(worth)] if gain else '❌' for _,_,gain,worth in results)
    name=f'Away Days #{number}' if mode=='daily' else f'Away Days, {dict(MODES)[mode].lower()}'
    best=max((worth for _,_,gain,worth in results if gain),default=0)
    brag=f'Best: {tier(best)}\n' if best else ''
    return f'{name}: {score} pts\n{marks}\n{brag}Can you beat me?'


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
        self.mode='daily'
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
        self.sound.stop()
        root.destroy()

    def enter(self,event):
        if self.page=='quiz':
            self.submit()
        elif self.page=='home':
            self.kick_off()
        elif monotonic()-self.answered>=.5:
            # A double press must not skip the goal, the answer or the result.
            if self.page=='goal':
                self.answer()
            elif self.page=='answer':
                self.advance()
            elif self.mode=='daily':
                self.home()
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
        if self.page=='goal':
            if monotonic()-self.answered>=.5:
                self.answer()
            return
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
        Journey(self)
        self.c.create_rectangle(0,BASE,W,H,fill=INK,outline='')
        self.label(M-4,78,'Away Days',92)
        self.label(M,144,'The more obscure your answer, the better the goal.',19,width=600)
        self.menu()

    def menu(self):
        """Draw the controls below the journey, replacing any that are there."""
        self.c.delete('menu')
        self.buttons.clear()
        before=set(self.c.find_all())
        self.rect(M,488,290,56,SURFACE,28)
        for i,(mode,title) in enumerate(MODES):
            chosen=mode==self.mode
            item=self.button(M+5+141*i,493,139,46,title,lambda mode=mode:self.choose_mode(mode),
                             RAISED if chosen else SURFACE,17)
            if not chosen:
                self.c.itemconfigure(item,fill=SOFT)
        if self.mode=='daily':
            played=daily_result()
            self.button(M+306,488,W-2*M-306,56,"See today's result" if played else f'Play match {daily_number()}',
                        self.kick_off,WHITE,20)
            note=('Come back tomorrow for five new clues.' if played
                  else 'The same five clues for everyone today. One go.')
        else:
            self.button(M+306,488,350,56,'Kick off',self.kick_off,WHITE,20)
            self.button(M+672,488,W-2*M-672,56,'Play untimed',lambda:self.start(False),RAISED,17)
            note='Players, managers and the Big Six. 20 seconds a clue.'
        if self.best:
            note+=f'  Session best {self.best} pts.'
        self.label(M,590,note,16,SOFT,bold=False,width=640)
        self.sound_control(W-M-76,570)
        for item in set(self.c.find_all())-before:
            self.c.addtag_withtag('menu',item)

    def choose_mode(self,mode):
        if mode!=self.mode:
            self.mode=mode
            self.menu()

    def kick_off(self):
        played=daily_result() if self.mode=='daily' else None
        if played:
            self.score,self.results=played
            self.number=daily_number()
            self.finish(False)
        else:
            self.start(True)

    def start(self,timed):
        self.timed = timed
        self.score = self.streak = 0
        self.results = []
        self.number = daily_number()
        self.sound.play('kick-off')
        self.schedule = questions(self.mode)
        self.advance()

    def advance(self):
        if not self.schedule:
            if self.mode=='daily':
                save_daily(self.number,self.score,self.results)
            self.finish()
            return
        self.question=self.schedule.pop()
        self.answers=self.question.answers
        if self.mode!='daily':
            remember(self.question)
        self.clear('quiz')
        self.hurried=False
        self.offered=[]
        self.asked=set()
        self.hero(300)
        if self.timed:
            self.c.create_rectangle(0,300,W,306,fill=RAISED,outline='')
            self.bar=self.c.create_rectangle(0,300,W,306,fill=WHITE,outline='')
            self.clock=self.label(W-M,362,str(SECONDS),44,anchor='e')
        self.label(M,350,self.question.prompt,28,width=W-2*M-110)
        self.label(M,384,self.scope(),16,SOFT,bold=False,width=W-2*M-110)
        self.rect(M,424,652,68,WHITE,34)
        self.rect(M+2,426,648,64,SURFACE,32)
        self.entry.delete(0,'end')
        self.c.create_window(M+30,458,window=self.entry,anchor='w',width=590,height=40)
        self.entry.focus_set()
        self.button(W-M-196,424,196,68,'Submit',self.submit,WHITE,20)
        kind='Club name' if self.question.category=='Clubs' else 'Full name or surname'
        self.label(M,520,f'{kind}. One guess, so make it obscure.',15,SOFT,bold=False,width=620,tags='hint')
        self.sound_control(M,570)
        self.button(W-M-196,570,196,44,'Pass',lambda:self.choose(''),RAISED,16)
        if self.timed:
            self.end=monotonic()+SECONDS
            self.tick()

    def scope(self):
        return f'Premier League, 1992/93 to 2025/26  ·  {len(self.answers)} possible answers'

    def header(self,colour):
        parts=[f'Round {5-len(self.schedule)} of 5',f'{self.score} pts']
        if self.streak:
            parts.append(f'{self.streak} in a row')
        self.label(M,40,'  ·  '.join(parts),16,colour,width=380)

    def hero(self,h):
        """Fill the top of the page with the colours of the clubs in the question."""
        clubs=self.question.clubs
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
            self.label(M,h-42,self.question.category,16,readable(a),tags='left')
            self.header(readable(a))
            self.slide('left',-W/2)
            self.slide('right',W/2)
        elif clubs:
            main,trim=kits[clubs[0]]
            self.c.create_rectangle(0,0,W,h,fill=main,outline='')
            for x in (700,752,804):
                self.poly(trim,x+68,0,x+94,0,x+26,h,x,h,tags='right')
            self.label(M,h/2+14,clubs[0],84,readable(main),width=620,tags='left')
            self.label(M,h-42,self.question.category,16,readable(main),tags='left')
            self.header(readable(main))
            self.slide('left',-60)
            self.slide('right',300)
        else:
            self.scarf(690,h)
            self.label(M,h/2+14,self.question.title,68,width=620,tags='left')
            self.label(M,h-42,self.question.category,16,tags='left')
            self.header(WHITE)
            self.slide('left',-60)

    def submit(self):
        raw=self.entry.get().strip()
        if self.page!='quiz' or not raw:
            return
        if self.offered and raw==self.typed:
            # Enter picks the first suggestion, but not by a double press.
            if monotonic()-self.offered_at>=.5:
                self.choose(self.offered[0])
            return
        self.withdraw()
        kind=self.question.kind
        # The same spelling twice is an answer, not a typo.
        if raw not in self.asked and match(raw,self.answers,kind) is None:
            names=suggest(raw,kind)
            if names and not (self.timed and monotonic()>=self.end):
                self.offer(raw,names)
                return
        self.choose(raw)

    def offer(self,raw,names):
        """Ask whether a misspelt answer was meant to be one of these names."""
        self.typed,self.offered,self.offered_at=raw,names,monotonic()
        if self.timed and not self.asked and self.end-monotonic()<CHOOSING:
            # A typo at the last second shouldn't cost the round. This happens once a clue.
            self.end=monotonic()+CHOOSING
            self.hurried=False
        self.asked.add(raw)
        self.c.itemconfigure('hint',state='hidden')
        before=set(self.c.find_all())
        self.kept=len(self.buttons)
        self.label(M,528,'Did you mean',17)
        x=M+126
        for name in names:
            width=min(200,max(96,tkfont.Font(root=self.root,font=self.font(17)).measure(name)+36))
            self.button(x,506,width,44,name,lambda name=name:self.choose(name),WHITE if name==names[0] else RAISED,17)
            x+=width+8
        self.button(x,506,130,44,'None of these',self.withdraw,INK,15)
        for item in set(self.c.find_all())-before:
            self.c.addtag_withtag('offer',item)

    def withdraw(self):
        """Take the suggestions away and let the player carry on typing."""
        if self.offered:
            self.offered=[]
            self.c.delete('offer')
            del self.buttons[self.kept:]
            self.c.itemconfigure('hint',state='normal')
            self.entry.focus_set()
            self.entry.icursor('end')

    def tick(self):
        self.timer=None
        remaining=self.end-monotonic()
        if remaining<=0:
            self.choose(None)
            return
        colour=MISS if remaining<5 else WHITE
        if remaining<5 and not self.hurried:
            self.hurried=True
            self.sound.play('countdown')
        self.c.coords(self.bar,0,300,W*remaining/SECONDS,306)
        self.c.itemconfigure(self.bar,fill=colour)
        self.c.itemconfigure(self.clock,text=str(ceil(remaining)),fill=colour)
        self.timer=self.c.after(33,self.tick)

    def choose(self,raw):
        if self.page!='quiz':
            return
        if self.timed and monotonic()>=self.end:
            raw = None
        name = match(raw or '',self.answers,self.question.kind)
        correct = name in self.answers
        self.streak = self.streak+1 if correct else 0
        bonus = 30 if self.streak==3 else 0
        if bonus:
            self.streak = 0
        worth = points(name,self.question.kind) if correct else 0
        self.score += worth+bonus
        reply = name if correct else (raw or ('Time expired' if raw is None else 'Passed'))
        clubs = ' and '.join(self.question.clubs)
        self.results.append((clubs or self.question.title,reply,worth+bonus,worth))
        self.outcome=(name,reply,worth,bonus,bool(raw))
        result=tier(worth) if correct else None
        self.cheer='hat-trick' if bonus else 'goal-'+slug(result) if correct else 'miss' if raw else 'groan'
        if raw:
            # Points are settled by now. The goal only shows them.
            self.clear('goal')
            self.answered=monotonic()
            club=next(iter(self.question.clubs),None) or random.choice(SCARVES)
            self.sound.play('build-'+slug(result))
            Goal(self,worth or None,kits[club],tier,self.land,self.answer)
        else:
            self.answer()

    def land(self):
        """React to the shot, once."""
        if self.cheer:
            self.sound.play(self.cheer)
            self.cheer=None

    def answer(self):
        # The goal may have been skipped before the ball went in.
        self.land()
        name,reply,worth,bonus,tried=self.outcome
        correct=worth>0
        gain=worth+bonus
        self.clear('answer')
        self.c.create_rectangle(0,0,W,236,fill=GOAL if correct else SURFACE,outline='')
        ink=INK if correct else WHITE
        self.header(ink)
        verdict=tier(worth)+('. Hat-trick! 30 bonus points' if bonus else '') if correct else 'Off target' if tried else 'No points'
        self.label(M,98,verdict,20,ink if correct else MISS,width=590,tags='left')
        self.label(M,146,reply,60,ink,width=575,tags='left')
        if correct:
            self.label(M,200,self.answers[name],18,ink,bold=False,width=575,tags='left')
        total=self.label(W-M,146,f'+{gain}',84,ink,'e')
        if correct:
            self.count(total,gain,'+{}')
        self.slide('left',-60)

        self.label(M,272,self.question.prompt,20,width=W-2*M)
        self.label(M,298,self.scope(),15,SOFT,bold=False,width=W-2*M)
        choices=list(self.answers)
        random.shuffle(choices)
        for i,n in enumerate(sorted(choices,key=lambda n:points(n,self.question.kind),reverse=True)[:3]):
            y=354+58*i
            self.c.create_line(M,y-28,W-M,y-28,fill=LINE)
            self.label(M,y,n,20,width=400)
            self.label(500,y,self.answers[n],16,SOFT,bold=False,width=280)
            self.label(W-M,y,f'{points(n,self.question.kind)} pts',18,anchor='e')
        self.label(M,518,'Three of the most obscure answers.' if len(self.answers)>3 else '',14,SOFT,bold=False)
        self.sound_control(M,564)
        self.button(W-M-240,554,240,60,'Next round' if self.schedule else 'See result',self.advance,WHITE,20)
        if bonus:
            self.burst(W-160,150)
        self.answered=monotonic()

    def finish(self,fresh=True):
        self.clear('finish')
        if fresh:
            self.sound.play('full-time')
        else:
            self.sound.stop()
        record=fresh and self.score>self.best
        self.best=max(self.best,self.score)
        wins=sum(r[2]>0 for r in self.results)
        self.scarf(610,236)
        self.label(M,40,f'Match {self.number}, full time' if self.mode=='daily' else 'Full time',16)
        total=self.label(M-4,122,str(self.score),116)
        self.count(total,self.score,'{}')
        verdict='Perfect game' if wins==5 else f'{wins} of 5 correct'
        best=('New session best' if record else f'Session best {self.best}') if self.mode!='daily' else 'New clues tomorrow'
        self.label(M,202,f'points  ·  {verdict}  ·  {best}',18,width=540)
        for i,(clue,reply,gain,worth) in enumerate(self.results):
            y=270+i*52
            if i:
                self.c.create_line(M,y-26,W-M,y-26,fill=LINE)
            self.c.create_oval(M,y-6,M+12,y+6,fill=GOAL if gain else MISS,outline='')
            self.label(M+32,y,reply,18,width=270)
            self.label(370,y,clue,16,SOFT,bold=False,width=220)
            self.label(610,y,tier(worth) if gain else 'No points',16,SOFT,bold=False,width=205)
            self.label(W-M,y,f'+{gain}',18,WHITE if gain else SOFT,'e')
        daily=self.mode=='daily'
        if not daily:
            self.button(M,554,200,60,'Play again',lambda:self.start(self.timed),WHITE,20)
        x=M if daily else M+212
        share=self.button(x,554,200,60,'Copy result',lambda:self.share(share),WHITE if daily else RAISED)
        self.button(x+212,554,168,60,'Main menu',self.home)
        self.sound_control(W-M-76,564)
        if fresh and wins==5:
            self.burst(300,130)
        self.answered=monotonic()

    def share(self,label):
        self.root.clipboard_clear()
        self.root.clipboard_append(share_text(self.score,self.results,self.mode,self.number))
        self.c.itemconfigure(label,text='Copied')
        self.handles['share']=self.c.after(1800,lambda:self.c.itemconfigure(label,text='Copy result'))


def main():
    window=tk.Tk()
    Game(window)
    window.mainloop()
