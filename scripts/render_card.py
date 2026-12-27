"""Render one 'Illustrated Board Card' A4 page (vector PDF) from a lesson spec JSON."""
import json, math, textwrap, re
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, FancyArrowPatch, Wedge, Arc
from matplotlib import font_manager as fm
import arabic_reshaper
from bidi.algorithm import get_display

import os
_FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','fonts')
for f in os.listdir(_FD):
    if f.endswith('.ttf'): fm.fontManager.addfont(os.path.join(_FD,f))
plt.rcParams['font.family']=['Noto Sans','Noto Sans Arabic','DejaVu Sans']
plt.rcParams['pdf.fonttype']=42

TEAL='#0f9bb5'; PURPLE='#5b3cc4'; ORANGE='#f08a24'; GREEN='#2e9e5b'; RED='#d64545'; INK='#1f2a44'; SOFT='#eef6fb'; BLUE='#3a7bd5'; YEL='#ffd54a'

def ar(s, width=None):
    s=str(s)
    lines=textwrap.wrap(s,width) if width else [s]
    return '\n'.join(lines)  # matplotlib>=3.10 shapes Arabic & applies bidi itself

ARQ=[]
WARN=[]
def ar_box(x0,y_top,w,h,text,size=9,color='#1f2a44',bold=False,align='right'):
    """Queue Arabic text; drawn later by PyMuPDF (HarfBuzz shaping, proper RTL). Coords in inches, y from bottom."""
    ARQ.append(dict(x0=x0,y_top=y_top,w=w,h=h,text=str(text),size=size,color=color,bold=bold,align=align))

def wrap(s,w): return '\n'.join(textwrap.wrap(str(s),w))

def clean(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_aspect('equal')

# ---------------- diagram renderers ----------------
def d_number_line(ax,p):
    a=int(p.get('start',0)); b=int(p.get('end',10)); st=int(p.get('step',1)) or 1
    if b<=a: b=a+10
    n=(b-a)//st
    if n>40: st=max(1,(b-a)//20); n=(b-a)//st
    ax.plot([a,b],[0,0],color=INK,lw=2)
    big=max(abs(a),abs(b))>=1000
    lab_every=1
    maxlab=7 if max(abs(a),abs(b))>=10000 else (9 if big else 13)
    while n//lab_every>maxlab: lab_every+=1
    keep={x for x in (p.get('marks') or [])}|{x for j in (p.get('jumps') or []) for x in j}
    for k,v in enumerate(range(a,b+1,st)):
        ax.plot([v,v],[-.15,.15],color=INK,lw=1.2)
        if (k%lab_every==0 and (v==b or b-v>=lab_every*st*0.75)) or v==b:
            ax.text(v,-.5,f"{v:,}",ha='center',va='top',fontsize=7 if big or n>20 else 8,color=INK)
    jl=bool(p.get('jumps')) or not p.get('label_marks')
    for m in p.get('marks',[]) or []:
        ax.plot([m],[0],'o',ms=7,color=ORANGE,zorder=5)
        if not jl: ax.text(m,.32,f"{m:,}" if float(m)==int(m) else str(m),ha='center',va='bottom',fontsize=7.5,fontweight='bold',color=PURPLE)
    top=0.6
    for k,(f,t) in enumerate(p.get('jumps',[]) or []):
        f,t=float(f),float(t); c=GREEN if t>f else RED
        mid=(f+t)/2; r=abs(t-f)/2; h=min(1.6,0.4+r*0.15*(20/(b-a)))
        xs=[f+(t-f)*i/30 for i in range(31)]; ys=[h*math.sin(math.pi*i/30)+.1 for i in range(31)]
        ax.plot(xs,ys,color=c,lw=1.8)
        ax.annotate('',xy=(t,.1),xytext=(xs[-3],ys[-3]),arrowprops=dict(arrowstyle='->',color=c,lw=1.8))
        lab=('+' if t>f else '−')+(str(int(abs(t-f))) if abs(t-f)==int(abs(t-f)) else str(abs(t-f)))
        ax.text(mid,h+.25,lab,ha='center',fontsize=8,color=c,fontweight='bold'); top=max(top,h+.6)
    ax.set_xlim(a-(b-a)*.05,b+(b-a)*.05); ax.set_ylim(-1.2,max(top,1.2)); ax.set_aspect('auto')

def d_ten_frame(ax,p):
    counts=[int(c) for c in (p.get('counts') or [5])][:3]; added=p.get('added') or []
    for fi,c in enumerate(counts):
        ox=fi*5.6; ad=int(added[fi]) if fi<len(added) else 0
        for i in range(10):
            r,cc=divmod(i,5); x=ox+cc; y=1-r
            ax.add_patch(Rectangle((x,y),1,1,fill=False,ec=INK,lw=1.5))
            if i<c: ax.add_patch(Circle((x+.5,y+.5),.36,color=(ORANGE if i>=c-ad and ad else BLUE)))
        ax.text(ox+2.5,-.4,str(c),ha='center',fontsize=10,fontweight='bold',color=INK)
    ax.set_xlim(-.3,len(counts)*5.6-.3); ax.set_ylim(-.9,2.2)

def d_objects(ax,p):
    groups=p.get('groups') or [{'count':3}]; op=p.get('op','none'); crossed=int(p.get('crossed',0) or 0)
    x=0; cols=[BLUE,ORANGE,GREEN,PURPLE]; k=0
    total=sum(int(g.get('count',0)) for g in groups)
    for gi,g in enumerate(groups):
        c=min(int(g.get('count',0)),30); per=5
        rows=math.ceil(c/per) or 1
        for i in range(c):
            r,cc=divmod(i,per)
            ax.add_patch(Circle((x+cc*1.1+.5,rows-r-.5+.0),.42,color=cols[gi%4],alpha=.9))
            if op=='-' and gi==len(groups)-1 and i>=c-crossed:
                ax.plot([x+cc*1.1+.1,x+cc*1.1+.9],[rows-r-.9,rows-r-.1],color=RED,lw=2)
            if op=='-' and len(groups)==1 and i>=c-crossed:
                ax.plot([x+cc*1.1+.1,x+cc*1.1+.9],[rows-r-.9,rows-r-.1],color=RED,lw=2)
        w=min(c,per)*1.1
        ax.text(x+w/2,-.6,f"{g.get('label','')} {c}".strip(),ha='center',fontsize=8,color=INK)
        x+=w+.3
        if gi<len(groups)-1 and op in '+-' and op!='none':
            ax.text(x+.4,1,op.replace('-','−'),fontsize=16,fontweight='bold',color=INK,va='center'); x+=1.3
    ax.set_xlim(-.3,max(x,4)); ax.set_ylim(-1.2,max(3.5, math.ceil(max(int(g.get('count',1)) for g in groups)/5)+.3))

def d_equal_groups(ax,p):
    g=max(1,min(int(p.get('groups',3)),10)); n=max(0,min(int(p.get('per_group',4)),12))
    cols=min(g,5); R=1.25
    for i in range(g):
        r,c=divmod(i,cols); cx=c*2.9+1.3; cy=-r*2.9
        ax.add_patch(Circle((cx,cy),R,fill=True,fc=SOFT,ec=TEAL,lw=1.6))
        for j in range(n):
            ang=2*math.pi*j/max(n,1); rr=0 if n==1 else .75
            ax.add_patch(Circle((cx+rr*math.cos(ang),cy+rr*math.sin(ang)),.2,color=ORANGE))
    rows=math.ceil(g/cols)
    ax.text(cols*2.9/2,-rows*2.9+1.0,f"{g} groups × {n} = {g*n}",ha='center',fontsize=9,fontweight='bold',color=PURPLE)
    ax.set_xlim(-.2,cols*2.9+.2); ax.set_ylim(-rows*2.9+.6,1.5)

def d_array(ax,p):
    r=max(1,min(int(p.get('rows',3)),12)); c=max(1,min(int(p.get('cols',4)),12))
    for i in range(r):
        for j in range(c): ax.add_patch(Circle((j,-i),.33,color=BLUE if i%2==0 else TEAL))
    ax.text((c-1)/2,-r+.1,f"{r} rows × {c} columns = {r*c}",ha='center',fontsize=9,fontweight='bold',color=PURPLE)
    ax.set_xlim(-1,c); ax.set_ylim(-r-.4,.8)

def d_base_ten(ax,p):
    T,H,Tn,O=[max(0,min(int(p.get(k,0) or 0),9)) for k in ['thousands','hundreds','tens','ones']]
    x=0
    for _ in range(T):
        ax.add_patch(Rectangle((x,0),2.2,2.2,fc='#c9b8ff',ec=PURPLE,lw=1.2)); ax.add_patch(Rectangle((x+.35,.35),2.2,2.2,fc='#e2d8ff',ec=PURPLE,lw=1.2,zorder=-1)); x+=2.9
    for _ in range(H):
        ax.add_patch(Rectangle((x,0),2,2,fc='#bfe3ff',ec=BLUE,lw=1.2))
        for k in range(1,10): ax.plot([x+k*.2,x+k*.2],[0,2],color=BLUE,lw=.3); ax.plot([x,x+2],[k*.2,k*.2],color=BLUE,lw=.3)
        x+=2.25
    for _ in range(Tn):
        ax.add_patch(Rectangle((x,0),.2,2,fc='#ffd9a8',ec=ORANGE,lw=1))
        for k in range(1,10): ax.plot([x,x+.2],[k*.2,k*.2],color=ORANGE,lw=.3)
        x+=.35
    x+=.3
    for i in range(O):
        r,c=divmod(i,3); ax.add_patch(Rectangle((x+c*.3,r*.3),.22,.22,fc='#b9efc9',ec=GREEN,lw=1))
    x+=1.0
    num=T*1000+H*100+Tn*10+O
    parts=[f"{v} {n}" for v,n in [(T,'th'),(H,'H'),(Tn,'T'),(O,'O')] if v]
    ax.text(x/2,-.6,' + '.join(parts)+f"  =  {num}",ha='center',va='top',fontsize=9,fontweight='bold',color=PURPLE)
    ax.set_xlim(-.3,max(x,3)); ax.set_ylim(-1.4,3)

def d_place_value(ax,p):
    n=int(p.get('number',0)); s=str(abs(n)); names=(['Ones','Tens','Hundreds','Thousands','Ten Th.','Hund. Th.','Millions','Ten M.','Hund. M.','Milliards'] if len(s)<=7 else ['O','T','H','Th','TTh','HTh','M','TM','HM','Mlrd'])[:max(len(s),1)][::-1]
    k=len(names); cols=[GREEN,ORANGE,BLUE]
    for i,(nm,dg) in enumerate(zip(names,s)):
        c=cols[(k-1-i)%3]
        ax.add_patch(Rectangle((i*1.6,1),1.6,.8,fc=c,ec='white',lw=1.5)); ax.text(i*1.6+.8,1.4,nm,ha='center',va='center',color='white',fontsize=(6 if k>8 else 7) if k>5 else 8,fontweight='bold')
        ax.add_patch(Rectangle((i*1.6,0),1.6,1,fc='white',ec=c,lw=1.5)); ax.text(i*1.6+.8,.5,dg,ha='center',va='center',fontsize=16,fontweight='bold',color=INK)
    ax.text(k*.8,-.45,f"{n:,}",ha='center',va='top',fontsize=10,fontweight='bold',color=PURPLE)
    ax.set_xlim(-.2,k*1.6+.2); ax.set_ylim(-1.2,2.0)

def draw_clock(ax,cx,cy,h,m,R=1.0,label=None):
    ax.add_patch(Circle((cx,cy),R,fc='white',ec=INK,lw=2))
    for i in range(60):
        a=math.pi/2-2*math.pi*i/60; r1=R*(.88 if i%5==0 else .94)
        ax.plot([cx+r1*math.cos(a),cx+R*.98*math.cos(a)],[cy+r1*math.sin(a),cy+R*.98*math.sin(a)],color=INK,lw=1.2 if i%5==0 else .5)
    for i in range(1,13):
        a=math.pi/2-2*math.pi*i/12; ax.text(cx+R*.72*math.cos(a),cy+R*.72*math.sin(a),str(i),ha='center',va='center',fontsize=7,color=INK)
    am=math.pi/2-2*math.pi*m/60; ah=math.pi/2-2*math.pi*((h%12)+m/60)/12
    ax.plot([cx,cx+R*.8*math.cos(am)],[cy,cy+R*.8*math.sin(am)],color=BLUE,lw=2.2,solid_capstyle='round')
    ax.plot([cx,cx+R*.5*math.cos(ah)],[cy,cy+R*.5*math.sin(ah)],color=RED,lw=3.2,solid_capstyle='round')
    ax.add_patch(Circle((cx,cy),.06,color=INK,zorder=5))
    ax.text(cx,cy-R-.25,label or f"{(h-1)%12+1}:{m:02d}",ha='center',va='top',fontsize=9,fontweight='bold',color=INK)

def hm(s):
    s=str(s); m=re.match(r'(\d{1,2})[:.](\d{2})',s)
    return (int(m.group(1)),int(m.group(2))) if m else (int(re.sub(r'\D','',s) or 12),0)

def d_clock(ax,p):
    draw_clock(ax,0,0,int(p.get('hour',3)),int(p.get('minute',0)),label=p.get('label')); ax.set_xlim(-1.3,1.3); ax.set_ylim(-1.7,1.2)

def d_elapsed_time(ax,p):
    h1,m1=hm(p.get('start','3:00')); h2,m2=hm(p.get('end','4:00'))
    draw_clock(ax,0,0,h1,m1,label=f"Start {(h1-1)%12+1}:{m1:02d}"); draw_clock(ax,3.6,0,h2,m2,label=f"End {(h2-1)%12+1}:{m2:02d}")
    d=((h2*60+m2)-(h1*60+m1))%(12*60)
    ax.annotate('',xy=(2.45,0),xytext=(1.15,0),arrowprops=dict(arrowstyle='->',lw=2,color=GREEN))
    lab=(f"{d//60} h " if d>=60 else '')+(f"{d%60} min" if d%60 or d<60 else '')
    ax.text(1.8,.25,lab.strip(),ha='center',fontsize=9,fontweight='bold',color=GREEN)
    ax.set_xlim(-1.3,4.9); ax.set_ylim(-1.8,1.2)

def fmt(v):
    if v is None: return '?'
    try:
        f=float(v); return (f"{int(f):,}" if abs(f)>=1000 else str(int(f))) if f==int(f) else str(f)
    except Exception: return str(v)

def d_bar_model(ax,p):
    parts=p.get('parts') or []; vals=[]
    for q in parts:
        try: vals.append(float(q.get('value')) if q.get('value') is not None else None)
        except Exception: vals.append(None)
    known=[v for v in vals if v]; avg=(sum(known)/len(known)) if known else 1
    widths=[(v if v else avg) for v in vals]; mw=max(widths) if widths else 1; widths=[max(w,.3*mw) for w in widths]; tot=sum(widths) or 1
    x=0; cols=['#bfe3ff','#ffd9a8','#b9efc9','#e2d8ff','#ffc9c9']
    for i,(q,w) in enumerate(zip(parts,widths)):
        W=10*w/tot
        ax.add_patch(Rectangle((x,0),W,1.2,fc=cols[i%5],ec=INK,lw=1.4))
        ax.text(x+W/2,.6,fmt(q.get('value')),ha='center',va='center',fontsize=11,fontweight='bold',color=RED if q.get('value') is None else INK)
        ax.text(x+W/2,-.25,str(q.get('label','')),ha='center',va='top',fontsize=7,color=INK)
        x+=W
    ax.annotate('',xy=(0,1.6),xytext=(10,1.6),arrowprops=dict(arrowstyle='<->',lw=1.4,color=PURPLE))
    ax.text(5,1.8,f"{p.get('total_label','Total')}: {fmt(p.get('total'))}",ha='center',fontsize=9,fontweight='bold',color=PURPLE)
    ax.set_xlim(-.3,10.3); ax.set_ylim(-1,2.4); ax.set_aspect('auto')

def d_compare_bars(ax,p):
    bars=p.get('bars') or []; mx=max([float(b.get('value',1) or 1) for b in bars]+[1])
    for i,b in enumerate(bars):
        v=float(b.get('value',0) or 0); y=-(i*1.4)
        ax.add_patch(Rectangle((2.2,y),8*v/mx,1,fc=[BLUE,ORANGE,GREEN,PURPLE][i%4],alpha=.85))
        ax.text(2.0,y+.5,str(b.get('label',''))[:14],ha='right',va='center',fontsize=8,color=INK)
        ax.text(2.2+8*v/mx+.15,y+.5,f"{fmt(v)} {p.get('unit','')}",va='center',fontsize=8,fontweight='bold',color=INK)
    if len(bars)>=2 and p.get('difference_label'):
        ax.text(6,-(len(bars))*1.4+.6,str(p.get('difference_label')),ha='center',fontsize=9,fontweight='bold',color=RED)
    ax.set_xlim(-.2,12.3); ax.set_ylim(-(len(bars))*1.4-.2,1.3); ax.set_aspect('auto')

def col_op(a,b,op):
    if op=='+': return a+b
    if op=='-': return a-b
    return a*b

def d_vertical_op(ax,p):
    a=int(p.get('a',0)); b=int(p.get('b',0)); op=str(p.get('op','+')).replace('×','x').replace('*','x')
    res=col_op(a,b,op); W=max(len(str(a)),len(str(b))+1,len(str(abs(res))))+1
    def put(s,y,c=INK,fs=15):
        for i,ch in enumerate(str(s).rjust(W)):
            if ch!=' ': ax.text(i,y,ch,ha='center',va='center',fontsize=fs,fontweight='bold',color=c,family='DejaVu Sans Mono')
    # carries for +
    if op=='+':
        sa,sb=str(a)[::-1],str(b)[::-1]; c=0
        for i in range(max(len(sa),len(sb))):
            s=int(sa[i]) if i<len(sa) else 0; s+=int(sb[i]) if i<len(sb) else 0; s+=c; c=s//10
            if c: ax.text(W-1-(i+1),3.0,'1',ha='center',fontsize=9,color=RED,fontweight='bold')
    if op=='x' and 0<b<10:
        sa=str(a)[::-1]; c=0
        for i in range(len(sa)-1):
            c=(int(sa[i])*b+c)//10
            if c: ax.text(W-1-(i+1),3.0,str(c),ha='center',fontsize=9,color=RED,fontweight='bold')
    if op=='-' and a>=b:
        sa=list(map(int,str(a)[::-1])); sb=list(map(int,str(b)[::-1]))+[0]*10; da=sa[:]
        for i in range(len(sa)):
            if da[i]<sb[i]:
                j=i+1
                da[i]+=10; da[j]-=1
                ax.text(W-1-i+.25,2.75,str(da[i]),fontsize=7,color=RED,ha='center'); ax.text(W-1-j+.25,2.75,str(da[j]) if da[j]>=0 else '9',fontsize=7,color=RED,ha='center')
    put(a,2.2); put(b,1.2); ax.text(0,1.2,{'x':'×','-':'−'}.get(op,op),ha='center',va='center',fontsize=15,fontweight='bold',color=PURPLE)
    ax.plot([-.4,W-.5],[.65,.65],color=INK,lw=2)
    put(res,0,c=GREEN)
    ax.set_xlim(-.8,W); ax.set_ylim(-.6,3.4)

def d_long_division(ax,p):
    D=int(p.get('dividend',0)); d=max(1,int(p.get('divisor',1))); q,r=divmod(D,d)
    ax.text(0,1,str(d),ha='right',va='center',fontsize=15,fontweight='bold',color=PURPLE)
    ax.plot([.15,.15],[.55,1.45],color=INK,lw=2); ax.plot([.15,len(str(D))*.8+.6],[1.45,1.45],color=INK,lw=2)
    ax.text(.4,1,str(D),ha='left',va='center',fontsize=15,fontweight='bold',color=INK,family='DejaVu Sans Mono')
    ax.text(.4,1.9,str(q),ha='left',va='center',fontsize=15,fontweight='bold',color=GREEN,family='DejaVu Sans Mono')
    ax.text(len(str(D))*.8+1.2,1.2,f"{D} ÷ {d} = {q}"+(f"  R {r}" if r else ''),fontsize=10,fontweight='bold',color=PURPLE,va='center')
    ax.text(len(str(D))*.8+1.2,.6,f"Check: {q} × {d}"+(f" + {r}" if r else '')+f" = {D}",fontsize=8,color=INK,va='center')
    ax.set_xlim(-1.2,len(str(D))*.8+8); ax.set_ylim(.2,2.4); ax.set_aspect('auto')

def d_ruler(ax,p):
    s=float(p.get('start',0)); e=float(p.get('end',5)); u=p.get('unit','cm')
    lo=math.floor(min(s,e)); hi=math.ceil(max(s,e))+1; hi=min(hi,lo+21)
    ax.add_patch(Rectangle((lo-.3,-1),hi-lo+.6,1,fc='#fff3c4',ec=INK,lw=1.2))
    for v in range(lo,hi+1):
        ax.plot([v,v],[0,-.45],color=INK,lw=1); ax.text(v,-.65,str(v),ha='center',va='center',fontsize=7)
        if v<hi: ax.plot([v+.5,v+.5],[0,-.25],color=INK,lw=.6)
    ax.add_patch(FancyBboxPatch((s,.25),e-s,.5,boxstyle='round,pad=0.02,rounding_size=.2',fc=ORANGE,ec=INK))
    ax.plot([s,s],[0,.9],ls='--',color=RED,lw=1); ax.plot([e,e],[0,.9],ls='--',color=RED,lw=1)
    ax.text((s+e)/2,1.05,f"{p.get('label','')}  {fmt(e-s)} {u}".strip(),ha='center',fontsize=9,fontweight='bold',color=PURPLE)
    ax.set_xlim(lo-.6,hi+.6); ax.set_ylim(-1.2,1.5)

def d_area_grid(ax,p):
    w=max(1,min(int(p.get('width',4)),15)); h=max(1,min(int(p.get('height',3)),15)); u=p.get('unit','cm'); show=p.get('show','area')
    for i in range(w):
        for j in range(h): ax.add_patch(Rectangle((i,j),1,1,fc='#bfe3ff' if show!='perimeter' else 'white',ec=BLUE,lw=.8))
    ax.add_patch(Rectangle((0,0),w,h,fill=False,ec=RED if show!='area' else INK,lw=2.5))
    ax.text(w/2,-.35,f"{w} {u}",ha='center',va='top',fontsize=8,fontweight='bold'); ax.text(-.3,h/2,f"{h} {u}",ha='right',va='center',fontsize=8,fontweight='bold')
    t=[]
    if show in ('area','both'): t.append(f"Area = {w} × {h} = {w*h} sq {u}")
    if show in ('perimeter','both'): t.append(f"Perimeter = {w}+{h}+{w}+{h} = {2*(w+h)} {u}")
    ax.text(w+.6,h/2,'\n'.join(t),va='center',fontsize=8.5,fontweight='bold',color=PURPLE)
    ax.set_xlim(-2.2,w+9); ax.set_ylim(-1.3,h+.5)

def d_rectangle(ax,p):
    w=float(p.get('width',5) or 5); h=float(p.get('height',3) or 3); u=p.get('unit','cm'); show=p.get('show','both'); unk=p.get('unknown')
    sc=4/max(w,h); W,H=w*sc,h*sc
    ax.add_patch(Rectangle((0,0),W,H,fc='#e2f4ea',ec=GREEN,lw=2.5))
    ax.text(W/2,-.25,('?' if unk=='width' else fmt(w))+f" {u}",ha='center',va='top',fontsize=9,fontweight='bold',color=RED if unk=='width' else INK)
    ax.text(-.2,H/2,('?' if unk=='height' else fmt(h))+f" {u}",ha='right',va='center',fontsize=9,fontweight='bold',color=RED if unk=='height' else INK)
    t=[]
    if show in ('area','both'): t.append(f"Area = L × W = {fmt(w*h)} sq {u}")
    if show in ('perimeter','both'): t.append(f"Perimeter = 2×(L+W) = {fmt(2*(w+h))} {u}")
    if unk: t=["Find the missing side"]+t
    ax.text(W+.5,H/2,'\n'.join(t),va='center',fontsize=8.5,fontweight='bold',color=PURPLE)
    ax.set_xlim(-1.6,W+7.5); ax.set_ylim(-1,H+.4)

def d_bar_chart(ax,p):
    labs=[str(x)[:10] for x in (p.get('labels') or [])]; vals=[float(v or 0) for v in (p.get('values') or [])][:len(labs)]
    ax.set_aspect('auto'); ax.bar(range(len(vals)),vals,color=[BLUE,ORANGE,GREEN,PURPLE,TEAL,RED][:len(vals)]*3)
    ax.set_xticks(range(len(vals))); ax.set_xticklabels(labs,fontsize=6.5 if len(labs)>3 else 7)
    sc=int(p.get('scale',0) or 0) or max(1,int(max(vals+[1])/5))
    ax.set_yticks(range(0,int(max(vals+[1]))+sc+1,sc)); ax.tick_params(axis='y',labelsize=7); ax.grid(axis='y',ls=':',alpha=.6)
    for s in ['top','right']: ax.spines[s].set_visible(False)
    ax.set_title(str(p.get('title',''))[:40],fontsize=8,color=INK)
    for i,v in enumerate(vals): ax.text(i,v,fmt(v),ha='center',va='bottom',fontsize=7,fontweight='bold')

def d_pictograph(ax,p):
    labs=p.get('labels') or []; vals=p.get('values') or []; key=max(1,int(p.get('key',1) or 1))
    for i,(l,v) in enumerate(zip(labs,vals)):
        y=-i; ax.text(-.3,y,str(l)[:12],ha='right',va='center',fontsize=8)
        full,part=divmod(int(v),key)
        for k in range(min(full,12)): ax.add_patch(Circle((k*.9+.4,y),.36,color=ORANGE))
        if part: ax.add_patch(Wedge((min(full,12)*.9+.4,y),.36,90,90+360*part/key,color=ORANGE))
    ax.text(5,.9,f"{p.get('title','')}   Key: ● = {key}",ha='center',fontsize=8,fontweight='bold',color=PURPLE)
    n=max(len(labs),1); ax.set_xlim(-3.2,11.5); ax.set_ylim(-n+.4,1.4)

def d_tally(ax,p):
    labs=p.get('labels') or []; vals=p.get('values') or []
    for i,(l,v) in enumerate(zip(labs,vals)):
        y=-i; ax.text(-.3,y,str(l)[:12],ha='right',va='center',fontsize=8); v=int(v); x=.2
        for g in range(math.ceil(v/5)):
            k=min(5,v-g*5)
            for t in range(min(k,4)): ax.plot([x+t*.22,x+t*.22],[y-.3,y+.3],color=INK,lw=1.6)
            if k==5: ax.plot([x-.1,x+.8],[y-.25,y+.25],color=RED,lw=1.6)
            x+=1.2
        ax.text(x+.3,y,str(v),va='center',fontsize=9,fontweight='bold',color=PURPLE)
    n=max(len(labs),1); ax.set_xlim(-3,10); ax.set_ylim(-n+.4,.7)

def d_containers(ax,p):
    items=p.get('items') or []; u=p.get('unit','L')
    for i,it in enumerate(items[:5]):
        x=i*2.4; mx=float(it.get('max',1) or 1); a=float(it.get('amount',0) or 0); hgt=3*min(a/mx,1)
        ax.add_patch(Rectangle((x,0),1.6,3,fill=False,ec=INK,lw=1.8)); ax.add_patch(Rectangle((x,0),1.6,hgt,fc='#7cc8f0',ec='none'))
        for k in range(1,int(mx) if mx<=10 else 1): ax.plot([x,x+.25],[3*k/mx]*2,color=INK,lw=.8)
        ax.text(x+.8,-.25,str(it.get('label',''))[:10],ha='center',va='top',fontsize=8)
        ax.text(x+.8,3.15,f"{fmt(a)} {u}",ha='center',fontsize=9,fontweight='bold',color=PURPLE)
    ax.set_xlim(-.5,max(len(items),1)*2.4); ax.set_ylim(-1,3.8)

def d_position_row(ax,p):
    items=p.get('items') or []; hl=int(p.get('highlight',1) or 1); rt=p.get('direction','left')=='right'
    n=len(items); ords=['1st','2nd','3rd']+[f"{k}th" for k in range(4,21)]
    for i,it in enumerate(items):
        pos=(n-i) if rt else i+1
        c=ORANGE if pos==hl else '#bfe3ff'
        ax.add_patch(FancyBboxPatch((i*1.5,0),1.3,1,boxstyle='round,pad=.02,rounding_size=.2',fc=c,ec=INK))
        ax.text(i*1.5+.65,.5,str(it)[:8],ha='center',va='center',fontsize=7)
        ax.text(i*1.5+.65,-.3,ords[pos-1] if pos<=20 else str(pos),ha='center',va='top',fontsize=8,fontweight='bold',color=PURPLE)
    sx=-.6 if not rt else n*1.5+.3
    ax.annotate('',xy=(sx+(1 if not rt else -1)*.0,1.4),xytext=(sx,1.4),arrowprops=dict(arrowstyle='->'))
    ax.text(n*.75,1.5,'Start counting from the '+('right →' if rt else '← left'),ha='center',fontsize=8,color=RED)
    ax.set_xlim(-1,n*1.5+.6); ax.set_ylim(-1,2)

def d_factor_pairs(ax,p):
    n=max(1,min(int(p.get('n',12)),100)); fs=[k for k in range(1,n+1) if n%k==0]
    for i,f in enumerate(fs): ax.text(i,0,str(f),ha='center',va='center',fontsize=11,fontweight='bold',color=INK,bbox=dict(boxstyle='circle',fc=SOFT,ec=TEAL))
    m=len(fs); cols=[RED,ORANGE,GREEN,BLUE,PURPLE,TEAL]
    for i in range(m//2):
        j=m-1-i; r=(j-i)/2
        ax.add_patch(Arc(((i+j)/2,.35),j-i,(j-i)*.7,theta1=0,theta2=180,color=cols[i%6],lw=1.8))
    ax.text((m-1)/2,-.8,f"Factors of {n}: "+', '.join(map(str,fs)),ha='center',fontsize=8.5,fontweight='bold',color=PURPLE)
    ax.set_xlim(-.7,m-.3); ax.set_ylim(-1.2,(m-1)*.36+.9); ax.set_aspect('auto')

def d_skip_count(ax,p):
    s=int(p.get('start',0)); st=int(p.get('step',2)) or 2; c=max(1,min(int(p.get('count',5)),12))
    d_number_line(ax,{'start':min(s,s+st*c),'end':max(s,s+st*c),'step':st,'jumps':[[s+st*i,s+st*(i+1)] for i in range(c)]})

def d_steps(ax,p):
    lines=[str(l) for l in (p.get('lines') or [])][:6]
    for i,l in enumerate(lines):
        ax.text(0,-i,f"{i+1}.",fontsize=9,fontweight='bold',color=ORANGE,va='center')
        ax.text(.6,-i,l[:60],fontsize=9,color=INK,va='center',fontweight='bold' if i==len(lines)-1 else 'normal')
    ax.set_xlim(-.3,12); ax.set_ylim(-len(lines)+.4,.6); ax.set_aspect('auto')

def d_area_model(ax,p):
    """Area model: top parts (place-value split) x side parts; shows partial products and their sum."""
    top=[float(v) for v in (p.get('top') or [10,3])]; side=[float(v) for v in (p.get('side') or [5])]
    hide=set(p.get('hide') or [])  # box indexes "r,c" to show as '?'
    tw=sum(top); ws=[max(.22,v/tw) for v in top]; k=sum(ws); ws=[w/k*6.4 for w in ws]
    sh=sum(side); hs=[max(.3,v/sh) for v in side]; k=sum(hs); hs=[h/k*(1.5 if len(side)==1 else 2.6) for h in hs]
    cols=['#cfe6ff','#ffe1bf','#d3f2dc','#e6dcff','#ffd6d6']
    y=sum(hs); prods=[]
    for r,(sv,h) in enumerate(zip(side,hs)):
        y-=h; x=0
        for c,(tv,w) in enumerate(zip(top,ws)):
            pr=sv*tv; prods.append(pr)
            ax.add_patch(Rectangle((x,y),w,h,fc=cols[(c+r)%5],ec=INK,lw=1.5))
            q=f"{r},{c}" in hide
            ax.text(x+w/2,y+h/2,'?' if q else fmt(pr),ha='center',va='center',fontsize=10 if w>1 else 8,fontweight='bold',color=RED if q else INK)
            if r==0: ax.text(x+w/2,sum(hs)+.15,fmt(tv),ha='center',va='bottom',fontsize=9,fontweight='bold',color=PURPLE)
            x+=w
        ax.text(-.15,y+h/2,fmt(sv),ha='right',va='center',fontsize=9,fontweight='bold',color=PURPLE)
    if p.get('note'):
        ax.text(3.2,-.35,str(p['note']),ha='center',va='top',fontsize=9,fontweight='bold',color=GREEN)
    elif p.get('show_sum',True):
        ax.text(3.2,-.35,' + '.join(fmt(v) for v in prods)+f" = {fmt(sum(prods))}",ha='center',va='top',fontsize=9,fontweight='bold',color=GREEN)
    ax.set_xlim(-1,6.8); ax.set_ylim(-1,sum(hs)+.6)

R={k[2:]:v for k,v in globals().items() if k.startswith('d_')}

def draw_diagram(ax,dg):
    t=(dg or {}).get('type','steps'); p=(dg or {}).get('params',{}) or {}
    clean(ax)
    try: R.get(t,d_steps)(ax,p)
    except Exception as e:
        WARN.append(('diagram_error',t,str(e)[:80]))
        ax.cla(); clean(ax); d_steps(ax,{'lines':p.get('lines',[]) or ['(diagram)']})
    if t=='bar_chart': ax.set_aspect('auto')
    if t in ('bar_chart',):
        pos=ax.get_position(); ax.set_position([pos.x0+pos.width*.08,pos.y0+pos.height*.14,pos.width*.88,pos.height*.78])

# ---------------- page ----------------
def render(spec, meta, out_path, card_no):
    fig=plt.figure(figsize=(8.27,11.69)); W,H=8.27,11.69
    bg=fig.add_axes([0,0,1,1]); bg.set_xlim(0,W); bg.set_ylim(0,H); bg.axis('off')
    def box(x,y,w,h,fc,ec,lw=1.2,r=.12): bg.add_patch(FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0,rounding_size={r}',fc=fc,ec=ec,lw=lw))
    # header
    bg.add_patch(Rectangle((0,H-.55),W,.55,fc=TEAL,ec='none'))
    bg.text(.35,H-.28,f"GRADE {meta['grade']} · {'UNIT' if meta['grade']==4 else 'CHAPTER'} {meta['chap']} · {meta['title']}",color='white',fontsize=9.5,fontweight='bold',va='center')
    bg.text(W-.35,H-.28,f"{meta['lesson']}  ·  {meta['book']}",color='white',fontsize=9,va='center',ha='right')
    bg.text(.35,H-.95,"Illustrated Board Card",fontsize=19,fontweight='bold',color=PURPLE,va='center',style='italic')
    ar_box(W-4.6,H-.78,4.25,.5,'بطاقة السبورة المصوّرة: رسومات للأمثلة',15,TEAL,True)
    bg.text(.35,H-1.3,str(spec.get('lesson_title_en',''))[:80],fontsize=10.5,color=INK,va='center',fontweight='bold')
    bg.plot([.35,W-.35],[H-1.5,H-1.5],color=ORANGE,lw=2)
    vis=(spec.get('visuals') or [])[:4]
    top=H-1.65; bottom_area=2.45; avail=top-bottom_area-.05
    n=len(vis); rows=2 if n>2 else max(n,1)
    ph=avail/rows-.12
    slots=[]
    if n<=2: slots=[(.35,top-(i+1)*(ph+.12)+.12,W-.7,ph) for i in range(n)]
    else:
        cw=(W-.7-.15)/2
        for i in range(n):
            r,c=divmod(i,2)
            if n==3 and i==2: slots.append((.35,top-2*(ph+.12)+.12,W-.7,ph))
            else: slots.append((.35+c*(cw+.15),top-(r+1)*(ph+.12)+.12,cw,ph))
    for v,(x,y,w,h) in zip(vis,slots):
        box(x,y,w,h,'white','#b9d7e8',1.3)
        bg.add_patch(FancyBboxPatch((x+.12,y+h-.36),.85,.26,boxstyle='round,pad=0,rounding_size=.08',fc=ORANGE,ec='none'))
        bg.text(x+.545,y+h-.23,str(v.get('ex','Ex'))[:8],color='white',fontsize=8.5,fontweight='bold',ha='center',va='center')
        wc=int(w*13.5)
        pt=wrap(v.get('problem_en',''),wc-9); fs=8.3
        if pt.count('\n')>=3: pt=wrap(v.get('problem_en',''),int((wc-9)*1.2)); fs=7.2
        if pt.count('\n')>=4: WARN.append(('problem_long',v.get('ex'),len(v.get('problem_en',''))))
        bg.text(x+1.07,y+h-.13,pt,fontsize=fs,color=INK,va='top',fontweight='bold',linespacing=1.2)
        # diagram axes
        ax=fig.add_axes([(x+.15)/W,(y+.78)/H,(w-.3)/W,(h-1.55)/H])
        draw_diagram(ax,v.get('diagram'))
        bg.add_patch(FancyBboxPatch((x+.12,y+.44),w-.24,.27,boxstyle='round,pad=0,rounding_size=.08',fc='#e2f4ea',ec=GREEN,lw=1))
        _a='Answer: '+str(v.get('answer_en','')); _f=8.3 if len(_a)<=int(w*14) else max(6.2,8.3*int(w*14)/len(_a))
        bg.text(x+.22,y+.575,_a[:int(w*14*8.3/_f)],fontsize=_f,fontweight='bold',color=GREEN,va='center')
        ar_box(x+.15,y+.42,w-.3,.4,v.get('caption_ar',''),8.5,INK)
    # bottom
    y0=.55; bh=bottom_area-.65
    qw=(W-.7-.15)*.42; tw=(W-.7-.15)-qw
    box(.35,y0,qw,bh,'#f3efff',PURPLE,1.4)
    bg.text(.5,y0+bh-.22,'Quick Check',fontsize=10,fontweight='bold',color=PURPLE,va='center')
    ar_box(.35+qw-1.4,y0+bh-.06,1.28,.3,'سؤال تحقق سريع',9,PURPLE,True)
    qc=spec.get('quick_check') or {}
    bg.text(.5,y0+bh-.45,wrap(qc.get('question_en',''),int(qw*12.5)),fontsize=8.5,color=INK,va='top',linespacing=1.3)
    _q='Answer: '+str(qc.get('answer_en','')); _qf=8.5; _qt=_q
    if len(_q)>int(qw*12): _qt=wrap(_q,int(qw*14)); _qf=7.4
    bg.text(.5,y0+.2+.11*_qt.count('\n'),_qt,fontsize=_qf,linespacing=1.15,fontweight='bold',color=GREEN,va='center')
    tx=.35+qw+.15
    box(tx,y0+bh/2+.05,tw,bh/2-.05,'#fff6e8',ORANGE,1.4)
    ar_box(tx+.15,y0+bh-.05,tw-.3,.3,'نصيحة للسبورة',10,ORANGE,True)
    ar_box(tx+.15,y0+bh-.33,tw-.3,bh/2-.4,spec.get('teacher_tip_ar',''),8.8,INK)
    box(tx,y0,tw,bh/2-.05,'#fdecec',RED,1.4)
    ar_box(tx+.15,y0+bh/2-.1,tw-.3,.3,'غلطة شائعة وعلاجها',10,RED,True)
    ar_box(tx+.15,y0+bh/2-.38,tw-.3,bh/2-.4,spec.get('misconception_ar',''),8.8,INK)
    bg.text(W/2,.25,f"Prepared by Mr. Ali Ashraf • Illustrated Card {card_no:03d}",ha='center',fontsize=8,color=PURPLE,style='italic',fontweight='bold')
    fig.savefig(out_path); plt.close(fig)
    draw_arabic(out_path,H)

def draw_arabic(path,H):
    import pymupdf, shutil
    doc=pymupdf.open(path); pg=doc[0]
    arch=pymupdf.Archive(_FD)
    css='@font-face{font-family:AR;src:url(NotoSansArabic-Regular.ttf);} @font-face{font-family:AR;font-weight:bold;src:url(NotoSansArabic-Bold.ttf);} @font-face{font-family:LT;src:url(NotoSans-Regular.ttf);} @font-face{font-family:LT;font-weight:bold;src:url(NotoSans-Bold.ttf);} body{font-family:AR,LT;margin:0;} .r{text-align:right;} .l{text-align:left;}'
    import html
    for q in ARQ:
        r=pymupdf.Rect(q['x0']*72,(H-q['y_top'])*72,(q['x0']+q['w'])*72,(H-q['y_top']+q['h'])*72)
        t=html.escape(q['text'])
        h=f"<p dir='rtl' style='margin:0;font-size:{q['size']}pt;color:{q['color']};font-weight:{'bold' if q['bold'] else 'normal'};line-height:1.35'>{t}</p>"
        rc=pg.insert_htmlbox(r,h,css=css,archive=arch,scale_low=0.6)
        if rc[0]<0 or rc[1]<0.8: WARN.append(('arabic_overflow',q['text'][:40],rc))
    ARQ.clear()
    tmp=path+'.tmp.pdf'; doc.save(tmp,garbage=3,deflate=True); doc.close(); shutil.move(tmp,path)

if __name__=='__main__':
    import sys
    L=json.load(open(sys.argv[1])); i=int(sys.argv[2])
    render(json.load(open(sys.argv[3])),L[i-1],sys.argv[4],i)
