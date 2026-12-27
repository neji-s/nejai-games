"""The Tkinter window: drawing, input and the flow of a match."""
import random
import tkinter as tk
from math import ceil, cos, pi, sin
from time import monotonic

from .rules import match, points, questions, remember
from .sounds import MatchSound

NAVY = '#0a1126'
INK, CARD, PAPER = '#160f38', '#302360', '#fffaf2'
CITRON, AQUA, ROSE, GOLD = '#e2ff48','#55f5df','#ff779d','#ffcc55'
VIOLET, SOFT = '#6240ea','#cbc2f2'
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
    ('8b243e fcb042','Bradford City'), ('e52743 ffffff','Nottm Forest')
]:
    for team in teams.split('|'):
        kits[team] = ['#'+colour for colour in colours.split()]
stripes = 'Newcastle|Brentford|Sheff Utd|Southampton|Stoke City|Sunderland|Bournemouth|Brighton|Sheff Wed|West Brom|Crystal Palace|Bradford City'.split('|')


class Game:
    def __init__(self,root):
        root.title('Away Days   /   Premier League Quiz')
        root.resizable(False,False)
        self.c=tk.Canvas(root,width=800,height=640,bg=INK,highlightthickness=0)
        self.c.pack()
        self.sound=MatchSound()
        root.protocol('WM_DELETE_WINDOW',lambda: self.shutdown(root))
        self.best=0
        self.pairs_only=False
        self.timed=True
        self.buttons=[]
        self.timer=self.fx=None
        self.entry=tk.Entry(self.c,font=('Arial',-24,'bold'),bg=PAPER,fg=INK,
                            insertbackground=VIOLET,justify='center',relief='flat',highlightthickness=0)
        self.c.bind('<Button-1>',self.click)
        self.c.bind('<Motion>',self.hover)
        self.c.bind('<Leave>',lambda e:self.highlight(None))
        for key in ('<Return>','<KP_Enter>'):
            root.bind(key,self.enter)
        self.home()

    def shutdown(self,root):
        self.sound.close()
        root.destroy()

    def sound_control(self,x=636,y=581):
        def status():
            if not self.sound.available:
                return 'No audio'
            return 'Sound on' if self.sound.enabled else 'Sound off'
        def toggle():
            if not self.sound.available:
                return
            self.sound.enabled=not self.sound.enabled
            if not self.sound.enabled:
                self.sound.stop()
            self.c.itemconfigure(title,text=status())
            self.c.itemconfigure(slash,state='hidden' if self.sound.enabled else 'normal')
        self.button(x,y,128,36,'',toggle,CARD)
        self.poly(AQUA,x+13,y+14,x+19,y+14,x+26,y+8,x+26,y+28,x+19,y+22,x+13,y+22)
        slash=self.c.create_line(x+12,y+7,x+31,y+29,fill=ROSE,width=3,
            state='hidden' if self.sound.enabled and self.sound.available else 'normal')
        title=self.label(x+78,y+18,status(),14,PAPER)

    def enter(self,event):
        if self.page=='quiz':
            self.submit()
        elif self.page=='answer':
            # A double press must not skip the answer screen.
            if monotonic()-self.answered>=.5:
                self.advance()
        elif self.page=='home':
            self.start(True)
        else:
            self.start(self.timed)
        return 'break'

    def clear(self,page):
        for handle in (self.fx,self.timer):
            if handle is not None:
                self.c.after_cancel(handle)
        self.fx=self.timer=None
        self.page=page
        self.buttons.clear()
        self.c.delete('all')
        self.c.configure(cursor='')
        self.c.focus_set()

    def label(self,x,y,text,size=15,colour=PAPER,anchor='center',display=False):
        return self.c.create_text(x,y,text=text,anchor=anchor,fill=colour,
            font=('Arial Black' if display else 'Arial',-size,'bold'))

    def poly(self,colour,*xy):
        return self.c.create_polygon(*xy,fill=colour,outline='')

    def rect(self,x,y,w,h,colour,r=14):
        r=min(r,w/2,h/2)
        return self.c.create_polygon(x+r,y,x+w-r,y,x+w,y,x+w,y+r,x+w,y+h-r,x+w,y+h,
            x+w-r,y+h,x+r,y+h,x,y+h,x,y+h-r,x,y+r,x,y,fill=colour,
            outline=colour,width=2,smooth=True,splinesteps=16)

    def circle(self,x,y,r,fill):
        return self.c.create_oval(x-r,y-r,x+r,y+r,fill=fill,outline='')

    def button(self,x,y,w,h,text,action,fill=CITRON):
        self.rect(x,y+5,w,h,'#090622')
        item=self.rect(x,y,w,h,fill)
        self.buttons.append((x,y,x+w,y+h,item,fill,action))
        if text:
            self.label(x+w/2,y+h/2,text,17,PAPER if fill==CARD else INK,display=True)

    def highlight(self,active):
        for *_,item,fill,action in self.buttons:
            self.c.itemconfigure(item,outline=PAPER if active==item else fill,width=4 if active==item else 2)
        self.c.configure(cursor='hand2' if active else '')

    def hover(self,e):
        self.highlight(next((i for x,y,X,Y,i,_,_ in self.buttons if x<=e.x<=X and y<=e.y<=Y),None))

    def click(self,e):
        for x,y,X,Y,_,_,action in self.buttons:
            if x<=e.x<=X and y<=e.y<=Y:
                action()
                return

    def star(self,x,y,r,colour):
        self.poly(colour,x,y-r,x+r*.24,y-r*.22,x+r,y,x+r*.24,y+r*.22,
                  x,y+r,x-r*.24,y+r*.22,x-r,y,x-r*.24,y-r*.22)

    def ball(self,x,y,r):
        self.circle(x,y+r*.08,r*1.06,INK)
        self.circle(x,y,r,'#bcb8ff')
        self.circle(x-r*.07,y-r*.08,r*.89,PAPER)
        def pt(angle,dist):
            return (x+r*dist*cos(angle),y+r*dist*sin(angle))
        angles=[i*2*pi/5-1.25 for i in range(5)]
        self.poly(INK,*[v for a in angles for v in pt(a,.38)])
        for a in angles:
            self.c.create_line(*pt(a,.34),*pt(a,.76),fill=INK,width=max(1,r*.045))
            self.poly(INK,*pt(a,.68),*pt(a-.36,.86),*pt(a-.27,.97),*pt(a,1),
                      *pt(a+.27,.97),*pt(a+.36,.86))

    def burst(self,x,y):
        rng=random.Random(9)
        bits=[]
        for i in range(38):
            vx=rng.uniform(-9,9)
            vy=rng.uniform(-11,-3)
            item=self.c.create_line(x,y,x+vx,y+vy,width=4,fill=[GOLD,AQUA,ROSE,CITRON][i%4])
            bits.append((item,vx,vy))
        def step(t):
            self.fx=None
            for item,vx,vy in bits:
                if t>=31:
                    self.c.delete(item)
                else:
                    self.c.move(item,vx,vy+t*.52)
            if t<31:
                self.fx=self.c.after(22,step,t+1)
        step(0)

    def banner(self,h):
        self.poly(VIOLET,0,0,800,0,800,h,0,h)
        for x in range(360,1000,74):
            self.poly('#7854ff',x,0,x+25,0,x-h*.67,h,x-h*.67-25,h)
        self.poly(ROSE,800,0,800,h,555,h,714,0)
        self.poly(AQUA,0,h-8,800,h-25,800,h,0,h)
        self.poly(INK,0,h,800,h-12,800,h+2,0,h+2)

    def home(self):
        self.clear('home')
        self.banner(251)
        self.label(47,39,'PREMIER LEAGUE    /    TRIVIA',15,CITRON,'w',True)
        for y,word,colour in [(99,'AWAY',PAPER),(175,'DAYS',CITRON)]:
            self.label(48,y+6,word,94,INK,'w',True)
            self.label(42,y,word,94,colour,'w',True)
        for i,shade in enumerate([CITRON,PAPER,AQUA]):
            y=124+i*29
            self.poly(shade,399-i*19,y,608,y-63,616,y-34,426-i*19,y+5)
        self.ball(620,112,88)
        for x,y,r,c in [(467,48,18,PAPER),(739,60,23,CITRON),(505,192,16,CITRON),(723,183,12,PAPER)]:
            self.star(x,y,r,c)
        self.label(42,279,'PICK YOUR GAME',15,PAPER,'w',True)
        self.label(758,279,f'Session best   {self.best} pts',15,AQUA,'e')
        for i,(title,desc) in enumerate([('Mixed quiz','Club pairs, goals and records'),('Played for both','15 Big Six pairings')]):
            x=42+368*i
            selected=i==self.pairs_only
            bg=(AQUA if i else ROSE) if selected else CARD
            fg=INK if selected else PAPER
            self.button(x,306,348,114,'',lambda i=i:self.mode(bool(i)),bg)
            if i:
                self.shirt(x+41,353,'Chelsea',1.08)
                self.shirt(x+61,370,'Arsenal',1.08)
            else:
                self.ball(x+47,361,28)
                self.star(x+70,336,10,CITRON)
            self.label(x+92,349,title,20,fg,'w',True)
            self.label(x+92,379,desc,14,fg if selected else SOFT,'w')
            self.circle(x+321,330,10,fg)
            self.circle(x+321,330,7,bg)
            if selected:
                self.circle(x+321,330,4,fg)
        self.label(400,461,'Five rounds. Type one answer per clue. Rarer answers earn more points.',16)
        self.button(42,499,348,64,'Kick off   •   20s per round',lambda:self.start(True))
        self.button(410,499,348,64,'Play untimed',lambda:self.start(False),CARD)
        self.label(42,600,'HAT-TRICK BONUS     +30 pts for three correct answers in a row',14,GOLD,'w')
        self.sound_control()

    def mode(self,pairs):
        self.pairs_only=pairs
        self.home()

    def shirt(self,x,y,name,scale=1):
        main,trim = kits[name]
        if name=='Liverpool':
            main,trim='#cc1236','#ffda77'
        if name=='Man United':
            trim=INK
        def poly(points,colour):
            self.c.create_polygon(*[v*scale+(x if i%2==0 else y) for i,v in enumerate(points)],fill=colour)
        poly([-10,-18,-24,-10,-19,1,-13,-2,-13,19,13,19,13,-2,19,1,24,-10,10,-18,5,-19,-5,-19],main)
        if name in stripes:
            for k in (-9,0,9):
                poly([k-2,-16,k+2,-16,k+2,19,k-2,19],trim)
        elif name=='Blackburn Rovers':
            poly([0,-17,12,-17,12,19,0,19],trim)
        elif name=='QPR':
            for k in (-9,1,11):
                poly([-13,k,13,k,13,k+5,-13,k+5],trim)
        for sign in (-1,1):
            if name=='Arsenal':
                poly([sign*12,-17,sign*24,-10,sign*19,1,sign*13,-2],PAPER)
            poly([sign*24,-10,sign*19,1,sign*16,0,sign*21,-12],trim)
        poly([-7,-19,0,-11,7,-19],trim)
        poly([-5,-19,0,-14,5,-19],NAVY)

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
        self.top()
        role='MANAGER' if self.category=='Manager of the Season' else 'PLAYER'
        self.label(400,328,'CLUB NAME' if self.category=='Clubs' else role+' NAME   /   SURNAME ACCEPTED',13,AQUA,display=True)
        self.rect(81,357,638,66,VIOLET)
        self.rect(85,353,630,65,PAPER)
        self.entry.delete(0,'end')
        self.c.create_window(400,386,window=self.entry,width=583,height=44)
        self.entry.focus_set()
        self.button(85,448,155,57,'Pass',lambda:self.choose(''),CARD)
        self.button(260,448,455,57,'Submit answer   →',self.submit)
        hint={'Scored for both':'Only Premier League goals count. Loan spells qualify.',
              'Played for both':'Premier League appearances count, including loans.'}
        self.label(400,547,hint.get(self.category,'One guess per round. Check the dates above.'),15,SOFT)
        self.label(85,599,'10–80 pts per answer     •     Hat-trick bonus +30',15,GOLD,'w')
        self.sound_control()
        if self.timed:
            self.end=monotonic()+20
            self.tick()

    def top(self):
        self.label(35,34,'AWAY DAYS',21,CITRON,'w',True)
        self.label(400,31,f'ROUND  {5-len(self.schedule)} / 5',14,PAPER,display=True)
        for i in range(5):
            col=AQUA if i<len(self.results) and self.results[i][2] else ROSE if i<len(self.results) else CITRON if i==len(self.results) and self.page=='quiz' else CARD
            self.rect(337+26*i,49,19,4,col)
        self.label(762,33,f'{self.score} PTS',20,GOLD,'e',True)
        self.rect(34,78,732,204,VIOLET,22)
        self.label(400,111,self.category.upper(),15,CITRON,display=True)
        if self.category in ('Played for both','Scored for both'):
            for x,team in zip((109,691),self.prompt.split(' for ')[1][:-1].split(' and ')):
                self.circle(x,174,47,'#4127ae')
                self.shirt(x,173,team,1.58)
        self.label(400,173,self.prompt,20 if len(self.prompt)>40 else 22,PAPER,display=len(self.prompt)<36)
        self.label(400,232,self.period,15,PAPER)
        self.label(56,109,'STREAK',12,PAPER,'w',True)
        for i in range(3):
            self.circle(129+i*15,109,5,GOLD if i<self.streak else '#37219a')
        if self.page=='quiz':
            self.clock=self.label(741,109,'20s' if self.timed else 'Untimed',16,PAPER,'e',True)
            if self.timed:
                self.c.create_rectangle(55,263,745,269,fill=INK,outline='')
                self.bar=self.c.create_rectangle(55,263,745,269,fill=CITRON,outline='')

    def submit(self):
        if self.page=='quiz' and self.entry.get().strip():
            self.choose(self.entry.get().strip())

    def tick(self):
        self.timer=None
        remaining=self.end-monotonic()
        if remaining<=0:
            self.choose(None)
            return
        self.c.coords(self.bar,55,263,55+690*remaining/20,269)
        self.c.itemconfigure(self.bar,fill=ROSE if remaining<5 else CITRON)
        self.c.itemconfigure(self.clock,text=f'{ceil(remaining)}s')
        self.timer=self.c.after(70,self.tick)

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
            summary=self.prompt.split(' for ')[1][:-1].replace(' and ',' + ')
        self.results.append((summary,reply,gain))
        self.top()
        accent=AQUA if correct else ROSE
        self.rect(34,301,732,92,accent)
        verdict='HAT-TRICK!   +30 BONUS' if bonus else 'GOAL!' if correct else 'TIME UP' if raw is None else 'PASSED' if not raw else 'OFF TARGET'
        self.label(56,324,verdict,14,INK,'w',True)
        self.label(56,360,reply[:29],18 if len(reply)>21 else 22,INK,'w')
        if correct:
            self.label(535,350,self.answers[name],15,INK)
        self.label(742,348,f'+{gain}',29,INK,'e',True)
        self.label(43,421,'TOP ANSWERS',14,CITRON,'w',True)
        self.label(757,421,f'{len(self.answers)} valid answers',14,SOFT,'e')
        choices=list(self.answers)
        random.shuffle(choices)
        for i,n in enumerate(sorted(choices,key=points,reverse=True)[:3]):
            y=454+36*i
            self.label(46,y,str(i+1),14,AQUA,'w',True)
            self.label(80,y,n,16,PAPER,'w')
            self.label(499,y,self.answers[n],14,SOFT)
            self.label(755,y,f'{points(n)} pts',15,GOLD,'e',True)
        self.sound_control(636,570)
        self.button(200,562,400,53,'Next round   →' if self.schedule else 'See results   →',self.advance)
        if correct:
            self.burst(682,351)
        self.answered=monotonic()

    def finish(self):
        self.clear('finish')
        self.sound.play('finish')
        self.best=max(self.best,self.score)
        wins=sum(g>0 for _,_,g in self.results)
        self.banner(205)
        self.label(46,38,'FULL TIME    /    AWAY DAYS',16,CITRON,'w',True)
        self.label(44,100,f'{self.score} PTS',65,PAPER,'w',True)
        self.label(48,159,f'{wins} of 5 correct     •     Session best   {self.best} pts',17,PAPER,'w')
        for x,y in [(527,53),(719,132),(714,42),(530,149)]:
            self.star(x,y,15,CITRON)
        self.ball(625,93,64)
        self.sound_control(336,211)
        self.label(43,233,'MATCH REPORT',15,AQUA,'w',True)
        self.label(758,233,'PERFECT GAME!' if wins==5 else 'BIG SIX' if self.pairs_only else 'MIXED QUIZ',14,GOLD,'e',True)
        for i,(category,reply,gain) in enumerate(self.results):
            y=277+i*55
            self.rect(42,y-22,716,45,CARD)
            self.circle(69,y,12,AQUA if gain else ROSE)
            self.label(69,y,str(i+1),13,INK)
            self.label(98,y,category,14,SOFT,'w')
            self.label(323,y,reply[:26],16,PAPER,'w')
            self.label(737,y,f'+{gain}',16,AQUA if gain else ROSE,'e',True)
        self.button(42,554,348,58,'Play again',lambda:self.start(self.timed))
        self.button(410,554,348,58,'Main menu',self.home,CARD)
        if wins>=3:
            self.burst(619,93)


def main():
    window=tk.Tk()
    Game(window)
    window.mainloop()
