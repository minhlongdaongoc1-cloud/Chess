# "KHU RUNG BIET DI" - original score for the 45 s film. 72 BPM = a resting human heart; 54 beats = 45.000 s; 1 beat = 50 frames.
# The forest is the band: dan da (stone chimes), t'rung (bamboo), sao truc, dan bau, dan tranh, mo, water drops, breath, wings, gibbon call; orchestra underneath.
# Two-note calls follow the word pairs (la-phoi, trai-tim, ...) and become the big theme when the forest flies.
# Harmony: D minor pentatonic inside the body -> D major when the vessels turn into a river (10) -> rising bass E F# G A B C# into a hole (20) -> sunrise in D (23)
#          -> A Bb C under the breathing land -> half a beat of silence -> F major DROP (33) -> the child, kalimba and heartbeat (41) -> home in D (46), last drop (50).
# run: python3 music.py && python3 mix.py -v
from synth import *
strL=Part('strL',48,g=.95,rev=.45,hp=110);strS=Part('strS',48,g=.95,rev=.3,hp=170);trem=Part('trem',44,g=.8,rev=.4,hp=180);pizz=Part('pizz',45,g=1.2,rev=.35,pan=.15)
choir=Part('choir',52,g=1.0,rev=.6,hp=160);brass=Part('brass',61,g=.7,rev=.35,hp=90);horn=Part('horn',60,g=.85,rev=.45,hp=90,pan=-.15);tromb=Part('tromb',57,g=.6,rev=.3);vio=Part('vio',48,g=.9,rev=.4,hp=350,pan=-.1)
taiko=Part('taiko',116,g=1.6,rev=.3,bus='drum');bd=Part('bd',116,8,g=1.5,rev=.35,bus='drum');timp=Part('timp',47,g=1.0,rev=.35,bus='drum')
low=Part('low',48,g=1.5,rev=.25,lp=1100);tuba=Part('tuba',58,g=.75,rev=.25,lp=1400)
koto=Part('koto',107,g=.9,rev=.35,hp=150,bus='plk');harp=Part('harp',46,g=.9,rev=.45,pan=-.2,bus='plk');bell=Part('bell',14,g=.5,rev=.5,bus='plk');glock=Part('glock',9,g=.32,rev=.5,pan=.25,bus='plk');kal=Part('kal',108,g=1.25,rev=.4,bus='plk');cel=Part('cel',8,g=.7,rev=.45,pan=.1,bus='plk')
# ---- chords
Ds=[50,57,62,64,69,74];Bb=[46,53,58,62,65,72];Gm=[43,50,58,62,65,69];As=[45,52,57,62,64,69];A7=[45,52,55,61,64,69];Dm=[50,57,62,65,69,74];DF=[53,57,62,65,69,72];Gm7=[43,50,58,62,65,70]
D=[50,57,62,66,69,74];D9=[50,57,62,64,66,69,76];GD=[43,55,59,62,67,74];Bm=[47,54,59,62,66,69];BmA=[45,54,59,62,66,74];G6=[43,50,59,62,64,69];Em=[40,52,55,59,62,66];Fs=[42,54,57,61,64,69];G9=[43,55,59,62,69,71];A=[45,52,57,61,64,69];AC=[49,52,57,61,64,69];DFs=[42,54,57,62,66,69]
Am7=[45,52,57,60,64,67];Bb9=[46,53,57,62,65,72];C9=[48,55,58,62,65,72];C7=[48,55,58,64,67,70];F=[41,53,60,65,69,72];CE=[40,52,60,64,67,72];Dm7=[38,50,57,60,65,69];Bbm=[46,53,58,62,65,70];C_=[48,52,55,60,64,67];BbM=[46,53,57,62,65,72];GmF=[43,53,58,62,65,70];FA=[45,53,60,65,69,72]
sg=lambda a:a[1:] # drop the bass
# ---- drums
def shk(d=.07,p=6500):t=tt(d);return filt(noise(d),[p*.7,p*1.5],'band')*np.exp(-t*62)*np.clip(t/.006,0,1)*.9
def tk(b,g=1.,duck=.5):   # big taiko + body
    v=lambda x:int(np.clip(x*g,1,127));taiko.n(b,38,1.2,v(120));taiko.n(b,45,.8,v(84),4);put('drum',b,boom(.95,41),.72*g,rm=.12);kicks.append((b,duck*min(1,g)))
def tm(b,g=.7,m=50):taiko.n(b,m,.6,int(np.clip(112*g,1,127)))
def big(b,ch,lo,g=1.,d=2.,cr=1.,ld=None,hz=36.7):   # full landing
    tk(b,1.08*g,.62);bd.n(b,36,2.,int(122*min(1,g)));put('drum',b,impact(hz,3.2),.95*g,rev=.16);put('fx',b,crash(3.2),.5*cr*g,rev=.25)
    v=int(np.clip(112*g,1,127));strS.ch(b,sg(ch),d*.98,v);brass.ch(b,sg(ch)[:4],d*.9,v-14);choir.ch(b,sg(ch),d,v-6);tromb.n(b,lo+12,d*.8,v-12)
def bassn(b,m,d,g=1.):put('bass',b,sub(m,d*B),.78*g);low.n(b,m+12 if m<36 else m,d*.96,int(np.clip(96*g,1,127)))
def swell(b0,b1,ch,v=96,a=20,z=122,part=None):p=part or trem;p.ch(b0,ch,b1-b0,v);p.x(b0,b1,a,z,1.6)
def rcr(b,d,g=.6):x=rev_(crash(d));put('fx',b-len(x)/SR/B,x,g,rev=.1)   # reversed cymbal ending on b
def pre(b,d,lo,hi,g=.7,pan=0):put('fx',b-d/B,sweep(d,lo,hi,.86,q=.5),g,pan,rev=.12)   # whoosh that arrives on b
def run(b0,b1,ns,ins,g0,g1,k=1.,sp=.8,rev=.35,d=.45):   # quick scale, last note exactly on b1
    for i,m in enumerate(ns):u=i/max(1,len(ns)-1);put('wood',b0+(b1-b0)*u**k,ins(m,d),g0+(g1-g0)*u,sp*(((i*.618)%1)*2-1),rev=rev)
def arp(b0,b1,ch,g,st=.25,oc=0,pat=(0,2,1,3,2,4,3,1),sp=.55,acc=.35,d=.4):
    n=int(round((b1-b0)/st))
    for i in range(n):m=ch[pat[i%len(pat)]%len(ch)]+oc;put('wood',b0+i*st,trung(m,d),g*(1+acc*(i%4==0)-.2*(i%2)),sp*np.sin(i*2.4),rev=.22,rm=.1)
def call(b,m,g=1.,d=1.8,bend=-1.2,hn=1):   # one word of a pair: tranh + stone (+ horn)
    put('plk',b,tranh(m,d,bend),.95*g,-.12,rev=.4);put('wood',b,stone(m,2.2),.42*g,.2,rev=.5)
    if hn:horn.n(b,m-12,.85*d/1.8,int(88*g))
# ================================================================== I. INSIDE
# --- 0-4 la phoi
put('water',0,plip(430,1900,.5,1.3),1.05,rev=.7);[put('wood',0,stone(m,3.),g,p,rev=.6) for m,g,p in((74,.7,-.1),(81,.38,.35),(62,.6,0))]
put('drum',0,impact(36.7,3.4),1.,rev=.15);tk(0,.95);put('fx',0,rustle(.9,1.,.05),.75,rev=.3);put('fx',0,crash(2.4),.22,rev=.3)
run(.07,.93,[62,65,67,69,72,74,77,79,81,84,86,89,91,93],trung,.26,.62,.72);low.n(0,38,3.95,72);strL.ch(0,[38,45,50,57,62],1.95,70);bassn(0,38,.9,.8)
tk(1,.9);call(1,69,1.05);strS.ch(1,sg(Ds),.9,92);bassn(1,38,.95);put('fx',1,rustle(.5,.7,.1),.5,rev=.2)
for i in range(6):put('wood',1.25+i*.125,trung(74+[0,3,5,7,10,12][i],.35),.16+.03*i,-.5+i*.2,rev=.4)
pre(2,.42,300,2600,.8,.2);tk(2,1.06);call(2,74,1.15,2.2);strS.ch(2,sg(Ds),.9,104);brass.ch(2,[50,57,62],.6,84);bassn(2,38,1.,1.05);put('fx',2,crash(2.2),.3,rev=.25)
put('water',2.04,breath(.80,True),1.05,rev=.18);choir.ch(2.02,[62,69,74,76],1.9,96);choir.x(2.02,2.98,26,124,1.3);choir.x(3.0,3.95,124,14,.7);strL.ch(2,[50,57,62,64],1.95,72);strL.x(2,3,50,122);strL.x(3,3.95,122,40)
put('water',3.0,breath(.95,False),1.15,rev=.3);tk(3,.62);[put('wood',3+rng.uniform(0,.8)**1.3,stone(int(m),1.2),.10,rng.uniform(-.9,.9),rev=.6) for m in rng.choice([86,88,91,93,98],14)];bassn(3,38,.8,.7)
put('lead',3.5,bau([(0,81),(.05,81),(.41,57)],.75),.62,rev=.35);rcr(4,.5,.3)
# --- 4-7 trai tim
put('water',4,plip(380,1600,.4,1.4),.9,rev=.4);tk(4,.95);put('drum',4,impact(34.6,2.4),.5,rev=.1);call(4,69,1.1);strL.ch(4,Bb,.98,86);low.n(4,46,.95,92);bassn(4,34,.95,.95);run(4.08,4.7,[84,81,77,74,72,69,65,62],trung,.34,.16,.9)
for b,g in((4,.55),(5,1.15),(6,1.3)):heartb(b,g)
pre(5,.3,260,1500,.7,-.2);tk(5,1.0);call(5,77,1.2,2.);strS.ch(5,sg(Gm),.6,108);strL.ch(5,Gm,.98,96);bassn(5,31,.95,1.);harp.ch(5.02,[55,58,62,65,69,74,77,81],.8,92,34);trem.ch(5,sg(Gm),.95,64)
tk(6,1.06);put('wood',5.97,crack(.55,12),.85,.1,rev=.3);strS.ch(6,sg(As),.45,112);strL.ch(6,As,.5,100);strL.ch(6.5,A7,.48,108);bassn(6,33,.95,1.05);swell(6,6.94,sg(As),100);rcr(7,.72,.6)
for i in range(26):u=(i/25)**.75;(glock if i%2 else bell).n(6.02+.92*u,[74,76,81,86,88,93,81,88][i%8],.3,int(50+46*u))
for i,(q,m) in enumerate(((6.5,62),(6.625,62),(6.75,64),(6.875,69))):tm(q,.55+.13*i,48+i)
# --- 7-10 mach mau
put('drum',7,impact(36.7,2.6),.8,rev=.1);put('fx',7,crash(2.4),.42,rev=.2)
for k,(b,ch,r) in enumerate(((7,Dm,38),(8,DF,41),(9,Gm7,43))):
    tk(b,1.06);heartb(b,1.);strS.ch(b,sg(ch),.42,104+4*k);strS.ch(b+.5,sg(ch),.2,84+4*k);strS.ch(b+.75,sg(ch),.2,92+4*k);brass.ch(b,sg(ch)[:3],.4,84+6*k);put('water',b-.06,st(sweep(.8,260,1500,.22,q=.8)*1.1,np.array([-.7,.7])*(1 if k%2 else -1)),.8,rev=.12)
    for q,g in((.5,.62),(.75,.78)):tm(b+q,g+.06*k,50)
    for q in range(4):bassn(b+q*.25,r if q!=3 else r+12,.22,(1.,.62,.8,.72)[q]);put('wood',b+q*.25,mo(700+90*(q%2),.12),.2+.12*(q==2),.4,rm=.2)
    for q in range(8):put('fx',b+q*.125,shk(.05),.10+.07*(q%4==2),-.45)
arp(7,8,[62,69,74,77,81],.52);arp(8,9,[65,69,72,77,81],.56);arp(9,9.95,[67,70,74,79,82],.62)
for b,m in((7,62),(7.5,69),(8,72),(8.5,69),(9,74),(9.5,77)):put('plk',b,tranh(m,1.1,-1.),.85,.15,rev=.3);horn.n(b,m,.45,86)
pre(8,.34,300,2400,.55,-.6);pre(9,.34,300,2600,.6,.6);put('fx',8.6,shep(1.17,3.6,1.5,.9),.7);swell(9,9.93,sg(Gm),104,30,127);rcr(10,.8,.7)
for i in range(8):tm(9.5+i*.0625,.45+.07*i,50+i//2)
# --- 10-12 mach nuoc: the light turns on
big(10,D9,38,1.02,.98,1.);bassn(10,38,.98,1.05);low.ch(10,[38,50],.98,112);strL.ch(10,D9,.98,116);strS.ch(11,sg(GD),.95,102);strL.ch(11,GD,.95,112);choir.ch(11,sg(GD),.95,98);bassn(11,43,.92,.95);low.n(11,43,.92,104);tk(11,1.);put('fx',11,crash(1.8),.3,rev=.2);brass.ch(11,sg(GD)[:4],.45,96);[put('wood',11,stone(x,2.),.42,p,rev=.4) for x,p in((78,.3),(83,-.3))];put('water',10,stream(1.62,130),1.0,rev=.2)
for b,m,d in((10,74,.5),(10.5,76,.5),(11,78,.75)):horn.n(b,m-12,d,108);horn.n(b,m,d,92);vio.n(b,m+12,d,96)
put('lead',10.02,sao([(0,86),(.40,86),(.43,88),(.80,88),(.84,90)],1.45,dyn=[(0,1),(1.2,.9),(1.45,0)]),.36,.25,rev=.5)
arp(10,11.5,[74,78,81,83,86,88],.40,.25,0);[harp.n(11+.62*(i/15)**.9,m,.6,58+3*i) for i,m in enumerate([50,54,57,59,62,66,69,71,74,78,81,83,86,90,93,95])]
for q,g in((10.5,.55),(10.75,.65),(11.5,.6)):tm(q,g,48)
put('fx',11.35,sweep(.5,4200,180,.62,q=.5),.85,rev=.15);put('lead',11.4,bau([(0,81),(.05,81),(.44,69)],.55),.42,rev=.25)
# ================================================================== II. GRAIN, FLOWER, EYE
# --- 12-15 van go
put('water',12,plip(330,1500,.55,1.4),1.1,rev=.6);put('drum',12,impact(30.9,2.8),.8,rev=.12);tk(12,.9);put('wood',12,mo(260,.4),1.,rev=.3);call(12,71,1.05,2.);call(12.5,78,1.0,1.8,hn=0)
RG=[12,12.5,13,13.25,13.5,13.75,14,14.25,14.5,14.625,14.75,14.875]
for i,(r,m) in enumerate(zip(RG,[59,62,64,66,69,71,74,76,78,81,83,86])):put('wood',r,mo(430+52*i,.2),.62+.03*i,-.4+.8*(i%2),rm=.3,rev=.12);put('wood',r,trung(m,.6),.6,.3-.6*(i%2),rev=.35);put('wood',r,clack(900+110*i,.09,1.2),.28,rm=.2)
for b,ch,r,v in((12,Bm,35,80),(13,BmA,33,90),(14,G6,31,100)):
    strL.ch(b,ch,.98,v);low.n(b,r+12,.96,v+6);bassn(b,r,.95,.95)
    for q in range(4):put('wood',b+q*.25,clack(1500+220*((q*3+b)%4),.07,1.),.15+.08*(q in(1,3)),.55*(1 if q%2 else -1),rm=.25)
    for q in(.5,.75):tm(b+q,.42+.1*(b-12),52)
for b,g in((13,.85),(14,.95)):tk(b,g);put('wood',b-.01,crack(.32,6,int(b)),.7,.3*(-1)**int(b),rev=.25)
strS.ch(14,sg(G6),.4,84);strS.ch(14.5,sg(G6),.4,96);swell(14,14.95,sg(G6),84,20,118);rcr(15,.6,.45)
# --- 15-17 van tay
big(15,Em,40,.86,.95,.5,hz=41.2);bassn(15,28+12,1.,1.);strL.ch(15,Em,.98,104);call(15,76,1.15,2.,-2.);put('fx',14.85,sweep(.3,1600,420,.5,q=.3),.5);put('water',15.02,sweep(.5,380,900,.3,q=.25),.35)
strL.ch(16,Fs,.98,98);bassn(16,42,.95,.95);tk(16,.95);put('drum',16,boom(1.2,36,.4),.8,rev=.15);put('water',16,plip(300,900,.6,.8),.75,rev=.6);put('wood',16,stone(69,2.),.4,rev=.5);swell(16,16.95,sg(Fs),92,24,120)
for q in range(8):put('wood',15+q*.25,trung([64,71,66,71,69,73,66,73][q],.4),.34,.4*(-1)**q,rev=.25);put('fx',15+q*.25,shk(.05,4800),.12+.06*(q%2),.3)
for q in(15.5,15.75,16.5,16.75):tm(q,.6,48)
rcr(17,.55,.4)
# --- 17-20 hoa tay: one layer, one note higher
big(17,G9,43,.92,.98,.7,hz=49);call(17,74,1.05,1.6,hn=0)
BLO=[17,17.5,18,18.5,19,19.25,19.5,19.75]
for i,(b,m) in enumerate(zip(BLO,[74,76,78,81,83,85,86,88])):
    put('fx',b-.05,st(petal(.30),.7*(-1)**i),.55+.04*i,rev=.2);harp.ch(b,[m-12,{74:69,76:71,78:73,81:76,83:78,85:78,86:81,88:81}[m],m],.9,84+4*i,14);glock.n(b,m+12,.6,72+5*i);put('wood',b,stone(m,1.4),.34,.3*(-1)**i,rev=.5);vio.n(b,m,(BLO+[19.93])[i+1]-b,84+5*i);vio.n(b,m+12,(BLO+[19.93])[i+1]-b,70+6*i)
for b,ch,r,v in((17,G9,31,100),(18,A,33,108),(19,Bm,35,114),(19.5,AC,37,120)):d=.5 if b>=19 else .98;strL.ch(b,ch,d,v);choir.ch(b,sg(ch),d,v-14);bassn(b,r,d*.95,1.);low.n(b,r+12,d*.95,v)
tk(18,.9);tk(19,1.);strS.ch(18,sg(A),.45,104);strS.ch(18.5,sg(A),.4,100);strS.ch(19,sg(Bm),.45,112);strS.ch(19.5,sg(AC),.38,118);arp(17,19.95,[74,78,81,83,86],.36,.25)
for b,g in((17.5,.5),(17.75,.6),(18.5,.6),(18.75,.7),(19.25,.7),(19.5,.85),(19.625,.8),(19.75,.95),(19.875,1.)):tm(b,g,50 if b<19 else 52)
put('fx',18.6,shep(1.1,3.9,1.7,1.1),.8);rcr(19.95,1.,.8)
# --- 20-25 mat -> mat troi
put('wood',20,stone(86,3.2),.55,rev=.7);put('wood',20,stone(74,3.),.4,-.2,rev=.6);put('water',20,plip(900,2600,.2),.4,.2,rev=.7);heartb(20,1.25);heartb(21,1.2);vio.n(20,93,1.98,46);vio.x(20,22,60,40);strL.ch(20,[62,69],1.98,30)
put('fx',20.96,petal(.17),.6,-.3);put('fx',21.17,petal(.2),.55,.3);put('plk',20.5,tranh(81,1.6,-1.),.35,rev=.5);put('plk',21.5,tranh(78,1.2,-1.),.3,rev=.5)
put('lead',22,bau([(0,86),(.07,86),(.405,62),(1.4,62)],1.7,.5),1.05,rev=.4)
put('water',22.5,plip(420,2100,.4,1.2),1.1,rev=.7);[put('wood',22.5,stone(m,2.6),g,p,rev=.6) for m,g,p in((74,.7,0),(81,.35,.3),(62,.55,-.2))];put('bass',22.5,sub(38,.38),.7);bell.n(22.5,86,1.,90);rcr(23,.40,.95);trem.ch(22.5,[62,69,74,78],.46,100);trem.x(22.5,22.95,20,127)
big(23,D,38,1.0,.98,.9);put('drum',23,bronze(73.4,4.),.75,rev=.35);strL.ch(23,D9,.98,118);bassn(23,38,.98,1.);low.ch(23,[38,50],.98,114);strL.ch(24,GD,.5,112);strL.ch(24.5,AC,.45,118);bassn(24,43,.48,.95);bassn(24.5,37,.42,.95);tk(24,.9);choir.ch(24,sg(GD),.5,100);choir.ch(24.5,sg(AC),.45,110)
for b,m,d in((23,69,.75),(23.75,71,.25),(24,74,.5),(24.5,76,.45)):horn.n(b,m,d,112);horn.n(b,m-12,d,100);vio.n(b,m+12,d,100);put('plk',b,tranh(m,1.2,-1.),.7,rev=.3)
arp(23,24.95,[74,78,81,86,88],.34,.25);[tm(24+q,.55+.35*q,50) for q in(.25,.5,.75,.875)];rcr(25,.75,.7);[put('water',23.4+.5*i,bird(i),.22,-.8+.5*i,rev=.5) for i in range(4)]
# ================================================================== III. THE LAND IS A BODY
# --- 25-28 chan troi: three steps
for k,(b,ch,lo,hz) in enumerate(((25,Bm,47,30.9),(26,G9,43,24.5),(27,DFs,42,46.2))):
    big(b,ch,lo,1.06+.04*k,.9,.7+.1*k,hz=hz);put('drum',b,bronze(61.7 if k==0 else 49 if k==1 else 92.5,3.),.4,rev=.3);strL.ch(b,ch,.98,112);low.ch(b,[lo-12,lo],.97,118);bassn(b,lo-12 if lo-12>=30 else lo,.95,1.05)
    r=[[66,71,74,78,83,86],[67,71,74,79,83,86],[69,74,78,81,86,90]][k];run(b+.22,b+.92,r+[r[-1]+5],trung,.22,.5,.85);[harp.n(b+.25+.09*i,m-12,.7,70+4*i) for i,m in enumerate(r)]
    put('fx',b+.06,rustle(.7,1.,.25),.55,rev=.35);put('water',b+.42,bird(k+4),.25,.6*(-1)**k,rev=.5);put('water',b+.62,bird(k+8),.2,-.6*(-1)**k,rev=.5);pre(b+1 if k<2 else 28,.36,120,900,.75)
call(25,71,1.1,1.8);horn.n(26,74,.95,104);horn.n(27,78,.9,110);vio.n(25,83,.95,92);vio.n(26,86,.95,98);vio.n(27,90,.9,104)
# --- 28-32.5 lung doi, suon nui, long song: the land breathes in
SEG=[(28,29.5,Am7,33,(69,72)),(29.5,31,Bb9,34,(72,74)),(31,32.48,C9,36,(74,79))]
for k,(a,z,ch,r,(m1,m2)) in enumerate(SEG):
    tk(a,.98+.04*k);put('drum',a,impact(27.5+2*k,2.),.45+.1*k,rev=.1);strS.ch(a,sg(ch),.42,100+6*k);strL.ch(a,ch,z-a-.03,92+9*k);low.n(a,r+12,z-a-.04,100+6*k);call(a,m1,1.05,1.4);call(a+.5,m2,1.1,1.6);brass.ch(a,sg(ch)[:4],.5,78+10*k)
    put('water',a+.02,breath(.62,True),.62+.1*k,rev=.25);put('water',a+.80,breath(.55,False),.6+.1*k,rev=.25)
    for q in np.arange(0,z-a-.05,.25):bassn(a+q,r if (q*4)%4!=3 else r+12,.21,(.95 if q%.5==0 else .62)+.05*k)
    for q in np.arange(.5,z-a,.25):tm(a+q,.36+.10*k+.12*((q*4)%2==0),50+k)
    arp(a,z-.02,[x+12 for x in ch[1:]],.34+.10*k)
for b in np.arange(28,32.45,.125):put('fx',b,shk(.05,6200),.07+.10*(b-28)/4.5+.06*((b*4)%2==1),.4*np.sin(b*9))
x=cicada(3.7);x*=np.linspace(.1,1,len(x))[:,None]**1.5;put('water',28,x,.30,rev=.15)
strS.ch(31.5,sg(C9),.2,104);strS.ch(31.75,sg(C9),.2,108);strS.ch(32,sg(C7),.2,116);strS.ch(32.25,sg(C7),.2,122);swell(31,32.48,sg(C7),110,20,127)
put('lead',30.55,gibbon(11,1.56),.62,-.25,rev=.75);put('lead',30.8,gibbon(9,1.32,520,1500,4),.30,.5,rev=.8);put('fx',29.8,shep(2.24,3.2,.8,.75),.95);put('water',32.0,breath(.41,True),1.3,rev=.05)
for i,b in enumerate(np.concatenate([np.arange(31,32,.125),np.arange(32,32.48,.0625)])):tm(b,.42+.62*i/16,48+i//5)
put('water',32.72,bird(2,.22),.16,.5,rev=.9)
# --- 33-41 canh rung: THE DROP, F major, full forest
CH=[(33,F,29),(35,CE,28),(36,Dm7,38),(37,BbM,34),(38,GmF,31),(39,FA,33),(40,C_,36)]
big(33,F,41,1.16,1.95,1.5,hz=43.7);put('drum',33,bronze(87.3,4.),.5,rev=.3);put('wood',33,stone(77,3.),.6,rev=.5);put('wood',33,stone(84,2.6),.4,rev=.5);big(37,BbM,46,1.04,.95,1.,hz=29.1)
for i,(b,ch,r) in enumerate(CH):
    z=(CH+[(40.72,0,0)])[i+1][0];strL.ch(b,ch,z-b-.02,122);choir.ch(b,[x+12 for x in ch[2:]],z-b,112);brass.ch(b,sg(ch)[:4],z-b-.1,104);horn.n(b,{33:65,35:64,36:62,37:62,38:62,39:65,40:64}[b],z-b,112);tromb.n(b,r+12 if r<30 else r+12,z-b-.05,108);tuba.n(b,r+12,z-b-.05,104)
    if b in(35,36,38,39,40):tk(b,1.1);strS.ch(b,sg(ch),.5,118);put('fx',b,crash(2.),.4,rev=.2)
    for q in np.arange(b,z-.05,.25):k=(q*4)%4;m=r if r>=28 else r+12;bassn(q,m if k!=3 else m+12,.21,(1.08,.72,.92,.8)[int(k)])
    arp(b,min(z,40.7),[x+12 for x in ch[1:]]+[ch[-1]+17],.62,.25,0,(0,3,1,4,2,5,3,1))
put('fx',34,crash(2.),.42,rev=.2);strS.ch(34,sg(F),.5,120);brass.ch(34,sg(F)[:4],.4,110);[put('wood',34,stone(x,2.),.4,p,rev=.4) for x,p in((81,.3),(77,-.3))]
for b in range(33,41):
    tk(b,1.1 if b in(33,37) else .98);put('water',b,wing(.86,1.),.95,rev=.12)
    for q,g,m in((.25,.45,55),(.5,.8,50),(.75,.92,50)) if b<40 else ((.25,.7,52),(.375,.6,52),(.5,.8,50)):tm(b+q,g,m)
    for q in range(8 if b<40 else 5):put('fx',b+q*.125,shk(.055,6800),.15+.13*(q%4==2)+.05*(q%2==0),-.4 if q%2 else .4)
    put('wood',b+.5,clack(980,.16,1.3),.42,.3,rm=.3)
    if b<40:put('water',b+.3+.13*(b%3),bird(b),.28,.8*(-1)**b,rev=.4)
MEL=[(33,72,.75),(33.75,74,.25),(34,77,1),(35,81,.75),(35.75,79,.25),(36,77,.5),(36.5,74,.5),(37,72,.75),(37.75,74,.25),(38,77,.5),(38.5,79,.5),(39,81,1),(40,84,.72)]
for i,(b,m,d) in enumerate(MEL):vio.n(b,m,d*.98,124);vio.n(b,m+12,d*.98,112);strS.n(b,m,d*.95,112);horn.n(b,m-12,d*.95,120);put('plk',b,tranh(m,1.3,-.8),.8,-.2,rev=.3);put('plk',b,tranh(m+12,1.,-.8),.4,.3,rev=.3)
sa=[];t0=33
for b,m,d in MEL:sa+=[((b-t0)*B,m+12),((b-t0+d)*B-.03,m+12)]
put('lead',33,sao(sa,7.75*B,vib=.34,br=.35,dyn=[(0,1),(6.9*B,1),(7.75*B,0)]),.50,.22,rev=.4)
for q in np.arange(33,40.6,.5):glock.n(q,[77,81,84,89][int(q*2)%4],.4,62)
put('fx',40.35,sweep(.54,3800,220,.45,q=.6),1.,rev=.25);put('fx',40.1,rustle(.75,1.,.5),.7,rev=.4);rcr(41,.30,.12)
# ================================================================== IV. THE CHILD
strL.ch(41,[53,60,65,67,72],1.95,58);strL.ch(43,[50,57,60,65,69],.98,60);strL.ch(44,[46,53,57,62,65],.98,70);strL.ch(45,[48,55,60,64,67],.5,84);strL.ch(45.5,[49,55,57,64,69],.42,98);low.n(41,41,1.9,54);low.n(43,38,.95,56);low.n(44,46,.95,62);low.n(45,48,.48,70);low.n(45.5,49,.4,80)
for b in(41,42,43,44,45):heartb(b,.62)
put('water',41,plip(700,2300,.3),.5,rev=.7);kal.ch(41,[65,72,77],.9,70,20)
for i,(m,p) in enumerate(zip([60,65,67,69,72,74,77,79,81,84],np.linspace(-.7,.7,10))):b=41.06+.56*(i/9)**.85;put('wood',b,trung(m,.35),.30,p,rev=.3);put('wood',b,mo(520+70*i,.1),.16,-p,rm=.3)
KID=[(41.5,77,72),(42,72,96),(42.5,74,82),(42.75,72,66),(43,77,98),(43.5,79,84),(43.75,77,66),(44,81,102),(44.25,79,80),(44.5,77,86),(44.75,74,80),(45,79,104),(45.25,81,92),(45.5,85,100)]
for b,m,v in KID:kal.n(b,m,.6,v);cel.n(b,m+12,.5,v-34);put('wood',b,trung(m,.4),.22,.2,rev=.35)
for b,r,s in((42,53,60),(43,50,57),(44,46,53),(45,48,55)):pizz.n(b,r,.3,104);pizz.n(b+.5,s,.3,84);pizz.n(b,r+12,.3,88);put('water',b,tup(1.),.95,.12*(-1)**b,rm=.35,rev=.1);put('fx',b+.05,rustle(.35,.8,.2),.32,.1*(-1)**b,rev=.2);run(b+.12,b+.42,[84,86,89,91],stone,.06,.12,1.,.6,.6,.8)
put('lead',42,sao([(0,84),(.8,84),(.86,86),(1.62,86),(1.68,89),(2.4,89),(2.46,91),(2.9,91)],3.05,vib=.25,br=.7,dyn=[(0,.3),(.4,.8),(2.6,1),(3.05,0)]),.24,-.2,rev=.6)
for i in range(3):put('water',41.8+1.1*i,bird(i+1),.14,.7*(-1)**i,rev=.6)
pizz.n(45.5,57,.2,92);pizz.n(45.58,52,.2,86);put('lead',45.70,sao([(0,79),(.03,79),(.20,96)],.24,vib=0,br=.9),.38,rev=.5);[harp.n(45.6+.36*(i/11),m,.4,66+4*i) for i,m in enumerate([57,61,64,67,69,73,76,79,81,85,88,91])];strS.ch(45.5,[61,64,67,69],.4,92);strS.x(45.5,45.93,60,127);rcr(46,.36,.7);[tm(45.5+.125*i,.4+.12*i,50) for i in range(4)];strS.x(45.95,46,127,127)
# ================================================================== V. THE NAME
big(46,D9,38,1.14,.98,1.3);bassn(46,38,.96,1.05);put('drum',46,bronze(73.4,4.),.5,rev=.3)
TH=[(46,69,.75),(46.75,71,.25),(47,74,1),(48,81,.75),(48.75,78,.25),(49,76,.5),(49.5,73,.48),(50,74,2.6)]
for b,m,d in TH:v=122 if b<50 else 110;vio.n(b,m,d*.98,v);vio.n(b,m+12,d*.98,v-10);horn.n(b,m-12,d*.96,118 if b<50 else 96);horn.n(b,m,d*.96,96 if b<50 else 70);put('plk',b,tranh(m,1.6,-.8),.8,-.2,rev=.35)
for b,ch,r in((46,D9,38),(47,G9,43),(48,Bm,35),(49,As,33),(49.5,A,33)):
    d=.5 if b>=49 else 1;strL.ch(b,ch,d*.98,120);choir.ch(b,[x+12 for x in ch[2:]],d,108);tromb.n(b,ch[0],d*.9,104);low.n(b,r+12 if r<40 else r,d*.97,118)
    if b>46:strS.ch(b,sg(ch),d*.8,112);brass.ch(b,sg(ch)[:4],d*.8,98);
    if b in(47,48,49):tk(b,1.02);put('fx',b,crash(1.8),.32,rev=.2)
    for q in np.arange(0,d-.05,.25):bassn(b+q,r,.21,(1.02 if q%.5==0 else .7))
    arp(b,b+d,[x+12 for x in ch[1:]]+[ch[-1]+17],.55,.25,0,(0,3,1,4,2,5,3,1))
run(46.03,46.9,[62,64,66,69,71,74,76,78,81,83,86,88],trung,.2,.55,.8);[put('wood',47.2+.085*i,trung(m,.5),.30+.03*i,-.35+.11*i,rev=.35) for i,m in enumerate([74,76,78,81,83,86,90])]
for b,g in((46.5,.7),(46.75,.8),(47.5,.7),(47.75,.8),(48.5,.75),(48.75,.85),(49.25,.8),(49.5,.95),(49.625,.8),(49.75,1.),(49.875,1.05)):tm(b,g,50)
for b in np.arange(46,49.95,.125):put('fx',b,shk(.055,6800),.13+.11*((b*8)%4==2),.4*(-1)**int(b*8))
rcr(50,.5,.8)
big(50,D9,38,1.1,3.2,1.1);put('drum',50,bronze(73.4,4.5),.5,rev=.4);put('water',50,plip(420,2200,.55,1.2),1.,rev=.8);[put('wood',50,stone(m,3.6),g,p,rev=.7) for m,g,p in((74,.75,0),(81,.45,.3),(86,.35,-.3),(62,.5,0))];strL.ch(50,[50,57]+D9,3.3,104);strL.x(50.4,53.4,122,26,.8);bassn(50,38,1.7,1.);low.ch(50,[38,45,50],3.1,104);low.x(50.5,53.3,120,20)
run(50.1,51.,[74,78,81,83,86,90,93],stone,.10,.22,.8,.9,.7,1.6);heartb(51,.62);heartb(52,.5);heartb(53,.36)
put('lead',51,sao([(0,81),(.40,81),(.44,83),(.82,83),(.86,78),(1.6,78)],1.75,br=.65,dyn=[(0,.5),(.3,1),(1.2,.8),(1.75,0)]),.30,.15,rev=.7);[kal.n(b,m,.8,v) for b,m,v in((51.5,86,64),(52,81,60),(52.5,78,54),(53,74,50))];put('water',52.3,bird(1),.12,.7,rev=.7);put('water',51.6,bird(5),.10,-.7,rev=.7)
put('lead',53.18,bau([(0,74),(.08,74),(.50,50)],.68),.5,rev=.3)
exec(open('extras.py').read()) if os.path.exists('extras.py') else None   # small sounds locked to the finished picture
def main():
    d=tempfile.gettempdir()+'/way_orc';os.makedirs(d,exist_ok=True)
    with ThreadPoolExecutor(2) as ex:ys=list(ex.map(lambda p:p.render(d),Part.all))
    for p,y in zip(Part.all,ys):bus[p.bus][:]+=y;hall[:]+=y*p.rev
    np.savez('_bus.npz',kicks=np.array(kicks),hall=hall.astype('f4'),room=room.astype('f4'),**{k:v.astype('f4') for k,v in bus.items()})
if __name__=='__main__':main()
