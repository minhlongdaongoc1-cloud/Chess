# "Mot duong cong" - original score, 144 BPM, 24 bars = 40.000 s, 1 beat = 25 frames @60fps
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
import soundfile as sf
SR=48000;BPM=144;B=60/BPM;L=int(40*SR);rng=np.random.default_rng(7)
bus={k:np.zeros((L+SR*6,2)) for k in ['drum','bass','mus','fx','lead']}
send=np.zeros((L+SR*6,2))
def f(m):return 440*2**((m-69)/12)
def tt(d):return np.arange(int(d*SR))/SR
def filt(x,fc,t='low',o=2):return sosfilt(butter(o,np.clip(np.array(fc)/(SR/2),1e-4,.99),t,output='sos'),x,axis=0)
def put(b,beat,x,g=1,pan=0,rev=0,ms=0):
    i=int(round(beat*B*SR+ms*48));
    if x.ndim==1:x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.414
    if i<0:x=x[-i:];i=0
    n=min(len(x),len(send)-i);bus[b][i:i+n]+=x[:n]*g;send[i:i+n]+=x[:n]*g*rev
def env(n,a=.002,r=.01):
    e=np.ones(n);A=max(1,int(a*SR));R=max(1,int(r*SR));e[:A]=np.linspace(0,1,A);e[-R:]*=np.linspace(1,0,R);return e
def noise(d):return rng.standard_normal(int(d*SR))
# --- instruments
def kick(d=.55,f0=46,punch=1.):
    t=tt(d);ph=2*np.pi*(f0*t+ (170/28)*(1-np.exp(-28*t))+ (900/220)*(1-np.exp(-220*t))*punch)
    x=np.sin(ph)*np.exp(-t*5.5);return np.tanh(x*2.4)*.8*env(len(t),.0005,.05)+filt(noise(d),3000,'high')*np.exp(-t*400)*.12
def sub(m,d,drive=1.6):
    t=tt(d);x=np.sin(2*np.pi*f(m)*t+3*np.exp(-t*40));return np.tanh(x*drive)*.6*env(len(t),.004,.08)
def clap():
    t=tt(.5);n=filt(noise(.5),[900,7500],'band');e=sum(np.where(t>=o,np.exp(-(t-o)*140),0) for o in (0,.011,.021))*.6+np.where(t>.03,np.exp(-(t-.03)*17),0)
    body=np.sin(2*np.pi*190*t)*np.exp(-t*32)*.5;return n*e*.9+body
def hat(d=.05,o=0):
    t=tt(d+.03);return filt(noise(d+.03),8200,'high',4)*np.exp(-t*(10 if o else 75))*.35*env(len(t),.0005,.01)
def tick(p=2400,d=.05):
    t=tt(d);return (np.sin(2*np.pi*p*t)*np.exp(-t*160)+filt(noise(d),5000,'high')*np.exp(-t*600)*.5)*.5
def bounce(m,d=.5):   # marble on wood: pitched body + click
    t=tt(d);w=f(m);x=np.sin(2*np.pi*(w*t+ w*.02*(1-np.exp(-60*t))))*np.exp(-t*9)+.35*np.sin(2*np.pi*w*2.76*t)*np.exp(-t*26)+.2*np.sin(2*np.pi*w*5.4*t)*np.exp(-t*50)
    return x*.7+filt(noise(d),2500,'high')*np.exp(-t*350)*.35
def tranh(m,d=1.6,bend=0,bright=.55,g=1):  # dan tranh: Karplus-Strong w/ pitch press ("nhan")
    n=int(d*SR);w=f(m);P=SR/w;N=int(P)+2;buf=filt(rng.uniform(-1,1,N),min(w*14,16000)*bright);buf-=buf.mean()
    k=np.arange(n);y=np.zeros(n)
    # frequency-domain style additive KS (fast, precise tuning)
    t=k/SR;pb=w*2**((bend*np.exp(-t*14)+.12*np.sin(2*np.pi*5.6*t)*np.clip((t-.18)*4,0,1)*np.exp(-t*1.5))/12);ph=2*np.pi*np.cumsum(pb)/SR
    for h in range(1,26):
        if w*h>15000:break
        a=abs(np.sin(np.pi*h*.13))/h**(1.0+.35*(1-bright));y+=a*np.sin(ph*h*np.sqrt(1+.00012*h*h)+rng.uniform(0,6))*np.exp(-t*(1.6+.42*h*(w/300)**.5))
    y+=filt(noise(d),3500,'high')*np.exp(-t*500)*.18
    return y*g*.55*env(n,.0008,.08)
def bau(ms,d,vib=.35):  # dan bau: monochord harmonic, gliding. ms=[(time,midi)]
    t=tt(d);T=[a for a,_ in ms];M=[b for _,b in ms];p=np.interp(t,T,M)
    k=int(.045*SR);ker=np.hanning(k);ker/=ker.sum();p=np.convolve(np.pad(p,k,mode='edge'),ker,'same')[k:-k]
    p=p+vib*np.sin(2*np.pi*5.3*t)*np.clip(t*1.6-.25,0,1);ph=2*np.pi*np.cumsum(f(p))/SR
    x=np.sin(ph)+.38*np.sin(2*ph)+.16*np.sin(3*ph)+.05*np.sin(5*ph);return x*.4*np.exp(-t*.55)*env(len(t),.012,.25)
def saw(m,d,det=.12,v=7,cut=(400,5000),a=.01,r=.15,q=0):
    t=tt(d);out=np.zeros((len(t),2))
    for i in range(v):
        o=(i-(v-1)/2)/((v-1)/2);w=f(m+o*det);ph=(w*t+rng.random())%1;dt=w/SR;s=2*ph-1
        s-=np.where(ph<dt,2*ph/dt-(ph/dt)**2-1,0)+np.where(ph>1-dt,((ph-1)/dt)**2+2*(ph-1)/dt+1,0)
        out[:,0]+=s*(1-o*.6);out[:,1]+=s*(1+o*.6)
    out/=v
    # swept lowpass via crossfaded bank
    lo=filt(out,cut[0]);hi=filt(out,cut[1]);c=np.linspace(0,1,len(t))[:,None]
    return (lo*(1-c)+hi*c)*env(len(t),a,r)[:,None]
def stab(ms,d=.5):
    x=sum(saw(m,d,.16,7,(5200,700),.002,.08) for m in ms)/len(ms)**.6;return np.tanh(x*2.2)*.8*np.exp(-tt(d)*4.0)[:,None]
def impact(d=3.2,low=36):
    t=tt(d);b=np.sin(2*np.pi*(low*t+ (75/9)*(1-np.exp(-9*t))))*np.exp(-t*1.9);n=filt(noise(d),[80,2600],'band')*np.exp(-t*3.8)*.5;c=filt(noise(d),4000,'high')*np.exp(-t*7)*.18
    return np.tanh((b*1.5+n+c)*1.3)*.8
def riser(d,lo=300,hi=9000,g=1):
    n=noise(d);t=np.linspace(0,1,len(n));o=np.zeros(len(n));K=14;W=1024
    for i in range(K):
        fc=lo*(hi/lo)**(i/(K-1));w=np.maximum(0,1-abs(t*(K-1)-i));o+=filt(n,[fc*.75,min(fc*1.3,20000)],'band')*w
    return o*t**2*g*.72
def whoosh(d=.7,pk=.6,hi=6000):
    n=noise(d);t=np.linspace(0,1,len(n));e=np.where(t<pk,(t/pk)**3,((1-t)/(1-pk))**2);return filt(n,[250,hi],'band')*e*.7
def anvil():
    t=tt(1.8);return sum(a*np.sin(2*np.pi*p*t+i)*np.exp(-t*k) for i,(p,a,k) in enumerate([(311,.5,5),(523,.4,6),(842,.45,7),(1377,.35,8),(2210,.3,10),(3420,.2,14)]))*.5+filt(noise(1.8),2000,'high')*np.exp(-t*90)*.4
def pad(ms,d,cut=(500,2200),a=.8,r=1.2,g=1):return sum(saw(m,d,.2,5,cut,a,r) for m in ms)*g/len(ms)**.5
# D minor pentatonic / "dieu Oan"-tinted: D F G A C (E)
# ---------- 0-16 : NAY / CONG
for b,m,g in [(1,50,.9),(3,57,.9),(5,62,.9),(6,45,1.1)]:
    put('fx',b,bounce(m),g*.8,rev=.35,pan=(b-3)*.12);put('drum',b,kick(.7,40+b,.5),.55+.05*b,rev=.12);put('fx',b-.62,whoosh(.32,.8,3500),.22,pan=(b-3)*.12)
put('fx',0,pad([38,45],B*7.5,(180,420),1.2,.6),.5,rev=.3)
for i in range(24):put('fx',i*.25,tick(3100 if i%4 else 2100),.09 if i%4 else .16,pan=.4*np.sin(i))
put('fx',6.1,riser(B*1.9,200,5000),.35,rev=.2);put('mus',6.5,tranh(74,1.2,-5),.3,rev=.6)
g=[38,45,50,53,55,57,60,62,65,67,69,72,74,77,79,81]
for i in range(16):put('mus',8+i*.25,tranh(g[i] if i<8 else g[::-1][i-8]+12,1.8),.26+.02*(i<8),pan=-.8+i*.107,rev=.55)   # up & over: the parabola as melody
for i in range(16):
    h=1-((i-8)/8)**2;put('mus',8+i*.25,tranh(int(np.array([50,53,55,57,60,62,65,67,69,72,74,77,79,81,84])[int(h*14)]),2.0),.42,pan=(i-8)/9,rev=.5)
put('mus',8,pad([38,50,57,62],B*7.4,(300,1500),1.5,.3),.42,rev=.35)
put('drum',12,impact(2.4,42),.62,rev=.3);put('fx',12,bounce(38),.6,rev=.3)
for i,b in enumerate(np.concatenate([np.arange(12.5,14.5,.25),np.arange(14.5,15.5,.125)])):put('fx',b,tick(1500+70*i),.2+.01*i,pan=(-1)**i*.6,rev=.25);put('drum',b,clap(),.05+.014*i,pan=(-1)**i*.3)
put('fx',12.4,riser(B*3.1,250,11000),.75,rev=.2)
t=tt(B*3.1);put('mus',12.4,np.sin(2*np.pi*np.cumsum(f(50+24*(t/t[-1])**2))/SR)*.12*(t/t[-1])**1.5,1,rev=.3)
# ---------- groove
def drumbar(b0,var=0,hg=1,big=0):
    ks={0:[0,.75,2.5],1:[0,1.5,2.75],2:[0,.75,1.5,2.5,3.25]}[var%3]
    for k in ks:put('drum',b0+k,kick(),1.0 if k==0 else .82)
    for c in (2,):put('drum',b0+c,clap(),.62+.1*big,rev=.22)
    if big:put('drum',b0+1,clap(),.25,rev=.1,pan=.3);put('drum',b0+3.5,clap(),.22,pan=-.3)
    for i in range(16):
        v=[1,.35,.6,.4][i%4]*hg;put('drum',b0+i*.25,hat(.03),v*.42,pan=.35*(-1)**i,ms=(4 if i%2 else 0))
    put('drum',b0+1.5,hat(.2,1),.3*hg,pan=-.3);put('drum',b0+3.5,hat(.2,1),.34*hg,pan=.3)
    if var%2:
        for i in range(6):put('drum',b0+3+i/6,hat(.02),.2+.05*i,pan=-.5+i*.2)
def bassline(b0,root,pat):
    for o,d,m in pat:put('bass',b0+o,sub(root+m,d*B),.62);put('bass',b0+o,filt(np.tanh(saw(root+m+12,d*B,.08,3,(900,250),.003,.04)*3),1200),.2)
P1=[(0,.7,0),(.75,1.2,0),(2.5,.5,3),(3,.4,5),(3.5,.45,-2)];P2=[(0,1.2,0),(1.5,.45,0),(2,.45,7),(2.75,1.2,3)]
prog=[26,26,34,29]  # D D Bb F
hook=[(0,74),(.5,77),(.75,74),(1.25,72),(1.5,69),(2,72),(2.75,67),(3,69),(3.5,65)]
hook2=[(0,81),(.5,79),(.75,77),(1.25,79),(1.5,74),(2,77),(2.5,79),(3,81),(3.25,84),(3.5,86)]
put('drum',16,impact(3,38),.95,rev=.3)
for k in range(4):   # 16..32
    b0=16+4*k;r=prog[k];drumbar(b0,k,.9);bassline(b0,r,[P1,P2][k%2])
    for o,m in (hook if k%2==0 else hook2):put('mus',b0+o,tranh(m,1.1,-1.5 if o in(0,2) else 0,.8),.5,pan=.25*np.sin(o*5),rev=.28);put('mus',b0+o,tranh(m-12,.8,0,.5),.2,rev=.1)
    ch=[r+24+x for x in ([0,7,12,15] if k<2 else [0,7,12,16])]
    for o,g_ in [(0,.62),(1.5,.38),(3,.42)]:put('mus',b0+o,stab(ch,.42),g_*.75,rev=.18)
    for q in range(4):put('fx',b0+q,stab([ch[0]+12*(q%2)],.16),.16)
put('fx',22.6,riser(B*1.4,400,9000),.5);put('fx',24,impact(1.6,50),.4,rev=.3)
for i,b in enumerate([24,25,26,27]):put('fx',b-.3,whoosh(.45,.5,7000),.4,pan=(-1)**i*.5);put('fx',b,tranh(86-3*i,.6),.3,rev=.5)
for i in range(20):put('fx',28+i*.05,tick(1800+90*i,.03),.16,pan=-1+i*.1);put('fx',29+i*.05,tick(3600-90*i,.03),.16,pan=1-i*.1)
put('fx',30.4,riser(B*1.6,300,12000),.7);put('fx',30.9,whoosh(B*1.15,.92,9000),.7)
# ---------- 32-48 : six worlds, 3+3+3+3+2+2
acc=[32,35,38,41,44,46];roots=[26,29,34,31,33,36];q=[[0,7,12,15],[0,7,12,16],[0,7,12,16],[0,7,12,15],[0,7,12,15],[0,7,12,16]]
mel=[[74,77,81],[77,81,84],[82,81,77],[79,82,86],[81,84],[84,88]]
for i,(a,r) in enumerate(zip(acc,roots)):
    d=3 if i<4 else 2;put('drum',a,impact(1.5,44),.55,rev=.25);put('drum',a,kick(),1.05);put('mus',a,stab([r+24+x for x in q[i]]+[r+36+q[i][-1]],.9),.95,rev=.35)
    put('drum',a+1.5 if d==3 else a+1,clap(),.65,rev=.25);put('drum',a+(2.5 if d==3 else 1.5),kick(),.8);
    if d==3:put('drum',a+.75,kick(),.7)
    put('bass',a,sub(r,(d-1)*B),.68);put('bass',a+d-1,sub(r+7,.45*B),.55);put('bass',a+d-.5,sub(r+12,.4*B),.5)
    for j in range(d*4):put('drum',a+j*.25,hat(.03),[.4,.16,.28,.18][j%4],pan=.4*(-1)**j)
    for j,m in enumerate(mel[i]):
        put('mus',a+j,tranh(m,1.3,-2,.85),.55,pan=-.3+.3*j,rev=.35);put('mus',a+j+.5,tranh(m-5,.9),.3,rev=.3);put('mus',a+j+.75,tranh(m-12,.9),.22,rev=.3)
    put('fx',a-.35,whoosh(.4,.85,8000),.5,pan=(-1)**i*.6)
# per-world colours
for j in range(12):put('fx',32+j*.25,anvil()[:int(.12*SR)]*np.linspace(1,0,int(.12*SR)),.1,pan=.5*(-1)**j)
t=tt(3*B);put('fx',35,np.sin(2*np.pi*f(86)*t+6*np.sin(2*np.pi*4.8*t))*np.exp(-t*1.4)*.1,1,rev=.5)
for j in range(24):put('fx',38+j*.125,tick(rng.choice([1200,1600,2400,3200]),.04),.14,pan=rng.uniform(-.8,.8))
for j in range(12):put('fx',41+j*.25,bounce(int(rng.choice([74,77,79,81,84,86])),.3),.12,pan=rng.uniform(-.8,.8),rev=.5)
# ---------- 48-64 : mot cham -> 46.000
put('drum',48,impact(4,34),.6,rev=.6)
put('mus',48,pad([38,50,57,65,69],B*8.3,(260,1300),1.0,1.4),.55,rev=.5);put('mus',56,pad([34,46,53,62,69,74],B*7,(500,4200),.8,.1),.6,rev=.4)
put('lead',48.6,bau([(0,69),(.55,69),(.7,74),(1.5,74),(1.62,72),(1.95,69),(2.6,69)],2.9),.85,rev=.75)
put('lead',55.4,bau([(0,72),(.18,77),(.75,77),(.9,79),(1.3,81),(2.6,81),(2.9,86),(3.1,86)],3.15,.45),.75,rev=.7)
for i in range(6):put('drum',48+2*i,kick(.5,40,.2),.42);put('drum',48.5+2*i,kick(.4,40,.1),.22)
rn=0
for i in range(44):
    b=50+ 13*(i/44)**.8;put('mus',b,tranh(int(rng.choice([62,65,67,69,72,74,77,79,81])),1.2),.07+.004*i,pan=rng.uniform(-.9,.9),rev=.8)
b=56.
while b<63:
    s=.5 if b<58 else .25 if b<61 else .125;put('drum',b,clap(),.05+.3*((b-56)/7)**2,pan=.2*np.sin(b*9));put('drum',b,kick(.18,70),.08+.35*((b-56)/7)**2);b+=s
put('fx',56,riser(B*7,180,14000),1.0,rev=.15);t=tt(B*3);put('fx',60,np.sin(2*np.pi*np.cumsum(f(62+24*(t/t[-1])**1.6))/SR)*.2*(t/t[-1]),1,rev=.2)
put('fx',63,tick(2100),.5,rev=1.0);put('fx',63.5,tick(3100),.35,rev=1.0)
# ---------- 64-80 : HUST / 1956 / 2026
put('drum',64,impact(3.4,36),1.05,rev=.35);prog=[26,34,29,36]
for k in range(4):
    b0=64+4*k;r=prog[k];drumbar(b0,2 if k%2 else 0,1.1,1);bassline(b0,r,[P1,P2][k%2]);mj=k in(1,2,3)
    ch=[r+24+x for x in ([0,7,12,16,19] if mj else [0,7,12,15,19])]
    put('mus',b0,pad(ch+[ch[0]+24],B*4.05,(3500,6500),.01,.12),.62,rev=.3)
    for o,g_ in [(0,.8),(1.5,.5),(2.5,.4),(3,.55)]:put('mus',b0+o,stab(ch,.5),g_*.85,rev=.2)
    for o,m in (hook2 if k%2 else [(0,81),(.5,84),(.75,81),(1.25,79),(1.5,77),(2,79),(2.75,74),(3,77),(3.5,72)]):
        put('mus',b0+o,tranh(m,1.2,-1.5,.95),.62,pan=.3*np.sin(o*4),rev=.3);put('mus',b0+o,tranh(m-12,1.),.32,rev=.2)
B4=lambda s:[(a*B,m) for a,m in s]
put('lead',64,bau(B4([(0,74),(1.8,74),(2,77),(3.8,77),(4,81),(5.8,81),(6,79),(8,77)]),B*8.2,.3),.6,rev=.4)
put('lead',72,bau(B4([(0,81),(1.8,81),(2,84),(3.8,84),(4,86),(6,86),(6.4,89),(7.6,89)]),B*7.9,.35),.62,rev=.4)
for b in (67,72):put('fx',b-.1,whoosh(.95,.55,7000),.6);
for b in (67,72):
    for j in range(16):put('fx',b+j*.11,tick(900+120*j,.03),.13,pan=-.8+j*.1)
put('fx',78.6,whoosh(B*1.6,.88,10000),1.0);put('fx',77.5,riser(B*2.4,300,9000),.55)
# ---------- 80-88 : 40 tan
for i,b in enumerate([80,82,84,86]):
    r=[26,26,34,33][i];put('drum',b,impact(1.7,36),.95,rev=.3);put('drum',b,anvil(),.42,rev=.5,pan=(-1)**i*.2);put('drum',b,kick(.8,40),1.);put('bass',b,sub(r,1.3*B,2.2),.75)
    put('mus',b,stab([r+24,r+31,r+36],1.1),.9,rev=.35)
    n=filt(noise(.62),[70,420],'band')*np.linspace(1,0,int(.62*SR))**1.5;put('fx',b+.05,n*(1+.6*np.sign(np.sin(2*np.pi*31*tt(.62)))),.8)   # rollers grinding
    for j in range(8):put('drum',b+j*.25,hat(.03),.16+.02*j,pan=.4*(-1)**j)
    if i<3:put('drum',b+1,clap(),.5,rev=.3);put('drum',b+1.5,kick(),.7)
put('fx',86.4,riser(B*1.5,300,8000),.5)
# ---------- 88-96 : ba dau nang
put('drum',88,impact(3.6,37),.95,rev=.45);put('fx',88,bounce(50),.8,rev=.5);put('mus',88,stab([38,45,50,54,57,62],1.4),.6,rev=.6)
put('mus',88,pad([38,45,50,57,62,66,69],B*7,(3200,500),.02,2.2),.8,rev=.5)    # Picardy: D major arrival
for b,m,p in [(89,74,-.5),(89.5,78,.0),(90,81,.5)]:
    put('mus',b,tranh(m,3,-1,1.),.95,pan=p,rev=.6);put('mus',b,tranh(m-12,3),.5,pan=p,rev=.6);put('fx',b,bounce(m-24),.65,pan=p,rev=.4);put('drum',b,kick(.5,48),.6)
put('mus',91,tranh(86,3,-2,.9),.6,rev=.9);put('mus',92,tranh(90,3,0,.8),.35,rev=.9);put('lead',90.5,bau(B4([(0,81),(.6,86),(4,86)]),B*5,.3),.4,rev=.9)
# ---------- mix
n=int(2.6*SR);tr=np.arange(n)/SR;ir=np.stack([filt(rng.standard_normal(n),[220,7500],'band') for _ in range(2)],1)*(np.exp(-tr*2.5)*np.clip(tr/.012,0,1))[:,None];ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(send[:,c],ir[:,c])[:len(send)] for c in range(2)],1)*.55
# hard stops: silence before both drops
def gate(x,a,b,r=.02):
    i,j=int(a*B*SR),int(b*B*SR);R=int(r*SR);x[i-R:i]*=np.linspace(1,0,R)[:,None];x[i:j]=0
for k in ['drum','bass','mus','fx','lead']:gate(bus[k],15.5,16)
wet[int(15.5*B*SR):int(16*B*SR)]*=np.linspace(.6,0,int(16*B*SR)-int(15.5*B*SR))[:,None]**2
for k in ['drum','bass','mus','lead']:gate(bus[k],63,64)
wet[int(63*B*SR):int(64*B*SR)]*=np.linspace(1,0,int(64*B*SR)-int(63*B*SR))[:,None]**1.5
# sidechain from kick envelope
e=abs(filt(bus['drum'].mean(1),120));e=filt(np.maximum(e,0),14);e=np.clip(e/np.percentile(e,99.5),0,1);duck=(1-.62*e)[:,None]
mix=bus['drum']*.86+bus['bass']*(1-.75*e)[:,None]*.95+filt(bus['mus'],110,'high')*duck*.74+filt(bus['lead'],150,'high')*duck*.9+bus['fx']*.8+wet*duck*.85
mix=mix[:L];mix=filt(mix,24,'high')
pk=np.percentile(abs(mix),99.9);mix=np.tanh(mix/pk*1.05)*.92
fo=int(1.0*SR);mix[-fo:]*=(np.cos(np.linspace(0,np.pi,fo))*.5+.5)[:,None]
sf.write('score.wav',mix,SR,subtype='PCM_24');print('ok',abs(mix).max())
# loudness envelope for audio-reactive visuals
hop=SR//60;m=mix.mean(1)
def en(x):v=np.sqrt(np.add.reduceat(x**2,np.arange(0,len(x),hop))/hop);return v/v.max()
import json
lo=en(filt(m,130));mi=en(filt(m,[300,2500],'band'));hi=en(filt(m,5000,'high'));fl=np.maximum(0,np.diff(en(m),prepend=0))
json.dump({'lo':[round(float(x),3) for x in lo[:2401]],'mi':[round(float(x),3) for x in mi[:2401]],'hi':[round(float(x),3) for x in hi[:2401]]},open('env.json','w'))
# verify: measured onsets vs the beat grid
on=[i for i in range(1,len(fl)-1) if fl[i]>.13 and fl[i]>=fl[i-1] and fl[i]>=fl[i+1]]
d=[min(abs(i/60/B*4-round(i/60/B*4)) for i in [o])*B/4*1000 for o in on];print(len(on),'strong onsets, mean offset to 16th grid ms',np.mean(d))
bars=[en(m)[int(k*100):int(k*100+100)].mean() for k in range(24)];print('bar energy',np.round(bars,2))
