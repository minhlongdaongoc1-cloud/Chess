# "SOI DOC" - original score for the 45 s film. 80 BPM in 12/8, 60 beats = 45.000 s, 1 beat = 45 frames @60 fps.
# Idea: the film starts on ONE string, so the score starts on one string: plucks 0-3 are its 1st..4th harmonics (D2 D3 A3 D4),
# the six stems of KINH are harmonics 5 6 8 9 10 12, and everything after that (loom, orchestra, bass) grows out of that series.
# Harmony: D major pentatonic -> drop 1 on Bm-G-D-A -> rising bass G A B C# into D (atrium) -> break on D -> drop 2 lifted to F (F C/E Dm F/C Bb C) -> home to D.
# run: python3 music.py && python3 mix.py   -> _bus.npz (dry busses) -> score.wav (48 kHz, 45 s, mastered) + env.json. Orchestra: MuseScore_General (MIT) through fluidsynth.
import struct,subprocess,tempfile,hashlib,os
import numpy as np,soundfile as sf
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;B=.75;L=int(45*SR);N=L+SR*6;PPQ=960;T3=1/3;rng=np.random.default_rng(1956);pi=np.pi
SF='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
f=lambda m:440*2**((m-69)/12)
tt=lambda d:np.arange(int(d*SR))/SR
noise=lambda d:rng.standard_normal(int(d*SR))
def filt(x,fc,t='low',o=2):return sosfilt(butter(o,np.clip(np.array(fc)/(SR/2),1e-4,.99),t,output='sos'),x,axis=0)
def env(n,a=.002,r=.01):
    e=np.ones(n);A=min(n,max(1,int(a*SR)));R=min(n,max(1,int(r*SR)));e[:A]=np.linspace(0,1,A);e[-R:]*=np.linspace(1,0,R);return e
def st(x,pan=0):
    if np.ndim(pan):p=np.interp(np.linspace(0,1,len(x)),np.linspace(0,1,len(pan)),pan)
    else:p=pan
    return np.stack([x*np.cos((p+1)*pi/4),x*np.sin((p+1)*pi/4)],1)*1.414
BUS=['hero','drum','loom','bass','plk','orc','fx'];bus={k:np.zeros((N,2)) for k in BUS};hall=np.zeros((N,2));room=np.zeros((N,2));kicks=[]
def put(b,beat,x,g=1,pan=0,rev=0,rm=0,ms=0):
    if x.ndim==1:x=st(x,pan)
    i=int(round(beat*B*SR+ms*48))
    if i<0:x=x[-i:];i=0
    n=min(len(x),N-i);y=x[:n]*g;bus[b][i:i+n]+=y
    if rev:hall[i:i+n]+=y*rev
    if rm:room[i:i+n]+=y*rm
# ------------------------------------------------------------------ orchestra through fluidsynth (one MIDI file per part)
class Part:
    all=[]
    def __init__(s,name,prog,bank=0,g=1,rev=.35,hp=0,lp=0,pan=0,bus='orc',cc=127):
        s.__dict__.update(name=name,g=g,rev=rev,hp=hp,lp=lp,pan=pan,bus=bus);s.e=[(0,0,bytes([0xB0,0,bank])),(0,1,bytes([0xC0,prog])),(0,1,bytes([0xB0,11,cc])),(0,1,bytes([0xB0,7,110]))];Part.all.append(s)
    def n(s,b,m,d,v=90,ms=0):
        t=max(0,b*PPQ+ms/750*PPQ);s.e+=[(t,3,bytes([0x90,int(m),int(np.clip(v,1,127))])),(t+d*PPQ,2,bytes([0x80,int(m),0]))];return s
    def ch(s,b,ms_,d,v=90,sp=0):
        for i,m in enumerate(ms_):s.n(b,m,d,v+rng.integers(-3,4),i*sp+rng.uniform(0,3))
        return s
    def x(s,b0,b1,a,z,k=1.):   # expression ramp
        n=max(2,int((b1-b0)*24))
        for i in range(n+1):s.e.append(((b0+(b1-b0)*i/n)*PPQ,1,bytes([0xB0,11,int(np.clip(a+(z-a)*(i/n)**k,0,127))])))
        return s
    def render(s,d):
        s.e.sort(key=lambda x:(x[0],x[1]));t=0;o=b'\0\xff\x51\x03'+struct.pack('>I',750000)[1:]
        def vlq(n):
            q=[n&127];n>>=7
            while n:q.append(n&127|128);n>>=7
            return bytes(q[::-1])
        for a,_,m in s.e:k=int(round(a))-t;t+=k;o+=vlq(k)+m
        o+=vlq(PPQ*3)+b'\xff\x2f\0';p=f'{d}/{hashlib.md5(o).hexdigest()}'
        if not os.path.exists(p+'.npy'):
            open(p+'.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,PPQ)+b'MTrk'+struct.pack('>I',len(o))+o)
            subprocess.run(['fluidsynth','-niq','-g','0.8','-R','0','-C','0','-r','48000','-F',p+'.wav',SF,p+'.mid'],check=True,capture_output=True)
            x,_=sf.read(p+'.wav');x=x[288:];y=np.zeros((N,2));n=min(N,len(x));y[:n]=x[:n];np.save(p+'.npy',y.astype('f4'));os.remove(p+'.wav')   # 288 samples = attack latency of the samples
        y=np.load(p+'.npy').astype('f8')
        if s.hp:y=filt(y,s.hp,'high')
        if s.lp:y=filt(y,s.lp)
        if s.pan:y=y*np.array([min(1,1-s.pan),min(1,1+s.pan)])
        return y*s.g
strL=Part('strL',48,g=.95,rev=.45,hp=120);strS=Part('strS',48,g=.9,rev=.3,hp=140);trem=Part('trem',44,g=.8,rev=.4,hp=180);pizz=Part('pizz',45,g=1.2,rev=.35,pan=.2)
cello=Part('cello',42,g=.8,rev=.3,pan=.15);cbass=Part('cbass',43,g=.8,rev=.2);choir=Part('choir',52,g=1.0,rev=.6,hp=160)
brass=Part('brass',61,g=.75,rev=.35,hp=90);horn=Part('horn',60,g=.7,rev=.45,hp=90,pan=-.15);tromb=Part('tromb',57,g=.6,rev=.3)
timp=Part('timp',47,g=1.1,rev=.35,bus='drum');taiko=Part('taiko',116,g=1.7,rev=.3,bus='drum');bd=Part('bd',116,8,g=1.6,rev=.35,bus='drum')
low=Part('low',48,g=1.5,rev=.25,lp=1100);tuba=Part('tuba',58,g=.75,rev=.25,lp=1400)
koto=Part('koto',107,g=.95,rev=.35,hp=150,bus='plk');harp=Part('harp',46,g=.8,rev=.4,pan=-.2,bus='plk');bell=Part('bell',14,g=.55,rev=.5,bus='plk');glock=Part('glock',9,g=.35,rev=.5,pan=.25,bus='plk')
# ------------------------------------------------------------------ the string (hero), dan bau, dan tranh
def strg(n,d=4.,br=.6,tw=.4,f0=73.416,vib=0,w=.0008):   # plucked string sounding its n-th harmonic
    t=tt(d);f1=n*f0;b=2**(tw/12*np.exp(-t*9)+vib/12*np.sin(2*pi*5.1*t)*np.clip(t*1.2-.3,0,1));o=[]
    for det in(-w,w):
        ph=2*pi*f1*(1+det)*np.cumsum(b)/SR;y=np.zeros(len(t))
        for k in range(1,44):
            r=k*np.sqrt(1+7e-5*k*k)
            if f1*r>15000:break
            y+=abs(np.sin(pi*k*.171))/k**(1.45-.6*br)*(1+1.1*np.exp(-((f1*r-1100)/900)**2))*np.sin(ph*r)*np.exp(-t*(.5+.13*k*(f1/147)**.6*(1.4-br)))
        o.append(y)
    n_=filt(noise(d),[1800,9000],'band')*np.exp(-t*420)*.5+np.sin(2*pi*96*t)*np.exp(-t*34)*.5+np.sin(2*pi*203*t+1)*np.exp(-t*50)*.28
    y=np.stack([o[0]*.8+o[1]*.45+n_,o[1]*.8+o[0]*.45+n_],1);return np.tanh(y*.9)*.75*env(len(t),.0006,.25)[:,None]
def bau(ms,d,vib=.32,br=1.):   # ms=[(seconds,midi)] gliding monochord
    t=tt(d);p=np.interp(t,[a for a,_ in ms],[b for _,b in ms]);k=int(.05*SR);h=np.hanning(k);h/=h.sum();p=np.convolve(np.pad(p,k,mode='edge'),h,'same')[k:-k]
    p=p+vib*np.sin(2*pi*5.2*t)*np.clip(t*1.5-.3,0,1);ph=2*pi*np.cumsum(f(p))/SR
    x=np.sin(ph)+.42*np.sin(2*ph)*br+.2*np.sin(3*ph)*br+.09*np.sin(4*ph)*br+.05*np.sin(6*ph)*br;x*=np.exp(-t*.5)
    x+=sum(np.sin(ph*k)*np.exp(-t*(5+3*k))*.35/k**.5 for k in range(4,14))+filt(noise(d),[1500,7000],'band')*np.exp(-t*300)*.5
    return x*.42*env(len(t),.002,.35)
def tranh(m,d=1.5,bend=0,br=.6):   # dan tranh: steel string, bent into pitch
    t=tt(d);w=f(m);pb=w*2**((bend*np.exp(-t*15)+.11*np.sin(2*pi*5.7*t)*np.clip((t-.16)*4,0,1)*np.exp(-t*1.6))/12);ph=2*pi*np.cumsum(pb)/SR;y=np.zeros(len(t))
    for h in range(1,28):
        if w*h>15000:break
        y+=abs(np.sin(pi*h*.13))/h**(1.35-.45*br)*np.sin(ph*h*np.sqrt(1+.0001*h*h))*np.exp(-t*(1.7+.42*h*(w/300)**.5))
    return (y*.8+filt(noise(d),3500,'high')*np.exp(-t*550)*.16)*.6*env(len(t),.0006,.08)
# ------------------------------------------------------------------ loom kit
def clack(p=820,d=.17,h=1.):
    t=tt(d);x=sum(a*np.sin(2*pi*p*r*t+q)*np.exp(-t*k) for r,a,k,q in[(1,.9,52,0),(1.83,.6,78,1),(2.71,.5,115,2),(4.2,.32,180,3),(6.1,.2,260,4)])
    return (x*.55+filt(noise(d),[1300,7500],'band')*np.exp(-t*230)*.9*h)*env(len(t),.0004,.01)
def cach(p=760,h=1.):x=np.zeros(int(.24*SR));a=clack(p,.17,h);b=clack(p*.79,.17,h);x[:len(a)]+=a*.75;i=int(.031*SR);x[i:i+len(b)]+=b;return x   # "cach": the reed beating the cloth, a double knock
def treadle(p=58,d=.32):t=tt(d);return np.tanh((np.sin(2*pi*(p*t+1.3*(1-np.exp(-42*t))))*np.exp(-t*13)*1.3+filt(noise(d),420)*np.exp(-t*50)*2.2)*1.2)*env(len(t),.001,.02)
def tick(p=2600,d=.035):t=tt(d);return (np.sin(2*pi*p*t)*np.exp(-t*190)+filt(noise(d),4500,'high')*np.exp(-t*500)*.5)*.5
def sweep(d,lo,hi,pk=.6,K=16,q=.32,p=1.):   # band-pass noise whose centre glides lo->hi (K kept for old calls)
    n=int(d*SR);W=1024;H=256;x=rng.standard_normal(n+2*W);w=np.hanning(W+1)[:W];F=(n+W)//H+1;S=np.fft.rfft(x[np.arange(F)[:,None]*H+np.arange(W)]*w,axis=1);u=np.clip((np.arange(F)*H-W/2+W/2)/n,0,1)[:,None]**p
    fr=np.fft.rfftfreq(W,1/SR);fr[0]=10;S*=np.exp(-(np.log2(fr/(lo*(hi/lo)**u))/(1.35*q+.12))**2)*np.sqrt(3000/(lo*(hi/lo)**u))**.75;y=np.zeros(F*H+W);z=np.fft.irfft(S,W,axis=1)*w
    for i in range(F):y[i*H:i*H+W]+=z[i]
    y=y[W//2:W//2+n]/1.5;t=np.linspace(0,1,n);return y*1.15*np.where(t<pk,(t/pk)**2.2,np.clip((1-t)/(1-pk),0,1)**1.7)
def shut(d=.34,a=-1,z=1):   # shuttle flying across
    x=sweep(d,900,3400,.55)*.8;n=len(x)
    for i in range(9):j=int(n*(.12+.085*i));q=tick(1900+90*i,.02)*.35;x[j:j+len(q)]+=q[:max(0,n-j)]
    return st(x,np.linspace(a,z,24))
def clatter(d,n=48,a=-.9,z=.9,p0=1500,p1=3000,acc=1.35):   # a wave of slats / threads falling into place, ends exactly at d
    y=np.zeros((int((d+.05)*SR),2))
    for i in range(n):
        u=i/(n-1);j=int(d*SR*(1-(1-u)**(1/acc)) if acc>1 else d*SR*u);c=clack(p0+(p1-p0)*u+rng.uniform(-150,150),.03,1.2)*(.35+.65*u);c=st(c,a+(z-a)*u);m=min(len(c),len(y)-j);y[j:j+m]+=c[:m]
    return y*.6
# ------------------------------------------------------------------ hybrid drums, bass, fx
def boom(d=.9,lo=41,k=1.):t=tt(d);return np.tanh((np.sin(2*pi*(lo*t+(95/24)*(1-np.exp(-24*t))))*np.exp(-t*4.6)*1.5+filt(noise(d),[90,900],'band')*np.exp(-t*28)*.9*k+filt(noise(d),2500,'high')*np.exp(-t*220)*.35*k)*1.35)*.85*env(len(t),.0005,.08)
def impact(lo=36.7,d=3.4):t=tt(d);return np.tanh((np.sin(2*pi*(lo*t+(60/8)*(1-np.exp(-8*t))))*np.exp(-t*1.7)*1.4+filt(noise(d),[70,1800],'band')*np.exp(-t*4.5)*.7+filt(noise(d),3500,'high')*np.exp(-t*8)*.16)*1.3)*.8*env(len(t),.0006,.4)
def sub(m,d):t=tt(d);return np.tanh(np.sin(2*pi*f(m)*t+2.2*np.exp(-t*45))*1.5)*.62*env(len(t),.005,.06)
def saw(m,d,det=.1,v=5,a=.004,r=.05):
    t=tt(d);o=np.zeros((len(t),2))
    for i in range(v):
        q=(i-(v-1)/2)/max(1,(v-1)/2);w=f(m+q*det);ph=(w*t+rng.random())%1;dt=w/SR;s=2*ph-1;s-=np.where(ph<dt,2*ph/dt-(ph/dt)**2-1,0)+np.where(ph>1-dt,((ph-1)/dt)**2+2*(ph-1)/dt+1,0);o[:,0]+=s*(1-q*.7);o[:,1]+=s*(1+q*.7)
    return o/v*env(len(t),a,r)[:,None]
def reese(m,d,c=900):
    x=saw(m,d,.09,5);t=tt(d)[:,None];lo=filt(x,c*.35,o=3);hi=filt(x,c,o=3);e=np.exp(-t*5);return np.tanh((lo*(1-e)+hi*e)*3)*.55
def crash(d=3.,p=1.):t=tt(d);x=np.stack([noise(d),noise(d)],1);return (filt(x,[3200*p,15000],'band')*np.exp(-t*2.3)[:,None]*.5+filt(x,[5200,9500],'band')*np.exp(-t*1.2)[:,None]*.22)*env(len(t),.001,.4)[:,None]
def shep(d,o0,rate,acc=0.,K=9):   # endless riser: the sound of an infinite zoom
    t=tt(d);oc=o0+rate*t+acc*t*t;y=np.zeros((len(t),2))
    for k in range(K):
        p=(oc+k)%K;fr=36.7*2**p;a=np.exp(-((p-4.6)/1.75)**2);ph=2*pi*np.cumsum(fr)/SR+k;s=(np.sin(ph)+.3*np.sin(2*ph))*a;y[:,0]+=s*(1+.35*(-1)**k);y[:,1]+=s*(1-.35*(-1)**k)
    return y*.2
def bronze(p=130.8,d=3.2,h=1.):   # Dong Son drum: tuned bronze plate + deep body
    t=tt(d);x=sum(a*np.sin(2*pi*p*r*t+i*1.7)*np.exp(-t*k) for i,(r,a,k) in enumerate([(.5,1.1,3.6),(1,.9,2.2),(1.506,.55,2.6),(2.02,.5,3.),(2.49,.36,3.8),(3.01,.3,4.5),(3.67,.26,6),(4.43,.2,7.5),(5.38,.16,10),(6.9,.12,14)]))
    return np.tanh((x*.7+filt(noise(d),[300,5000],'band')*np.exp(-t*90)*.9*h+np.sin(2*pi*(52*t+2*(1-np.exp(-30*t))))*np.exp(-t*7)*1.1)*.95)*.7*env(len(t),.0007,.4)
def rope(d=.4,up=1):   # rope under tension
    t=tt(d);u=t/d;r=(22+46*u**2 if up else 60-40*u);ph=np.cumsum(r)/SR;g=np.exp(-((ph%1)*9));return filt(noise(d),[380,2600],'band')*g*u**1.2*.8+filt(noise(d),[180,700],'band')*g*u*.6
def snap():t=tt(.6);return filt(noise(.6),[1200,9000],'band')*np.exp(-t*85)*1.3+np.sin(2*pi*(1174.7*t))*np.exp(-t*9)*.32+np.sin(2*pi*(2349*t))*np.exp(-t*16)*.18
def kick(b,g=1,lo=41,duck=.62):put('drum',b,boom(.85,lo),g,rm=.12);kicks.append((b,duck*min(1,g)))
PEN=sorted(12*o+p for o in range(1,9) for p in(2,4,6,9,11))
def pent(m,k):i=min(range(len(PEN)),key=lambda j:abs(PEN[j]-m));return PEN[i+k]
def rev_(x):return x[::-1]*np.linspace(0,1,len(x))[:,None]**1.5 if x.ndim>1 else x[::-1]*np.linspace(0,1,len(x))**1.5
# ================================================================== SCORE
D5=[50,57,62,64,69,74];Bm=[47,54,59,62,66,69];G9=[50,55,59,62,69,74];Em=[52,55,59,62,64,71];Am=[52,57,61,64,69,76];As=[52,57,62,64,69,74];Fs=[54,58,61,66,70,73]
F_=[53,57,60,65,69,72];CE=[52,55,60,64,67,72];Dm=[53,57,62,65,69,74];FC=[53,57,60,65,72,77];Bb=[53,58,62,65,70,74];C_=[52,55,60,64,67,76];Dj=[50,54,57,62,66,69,74]
# --- A1 0-4: one string, harmonics 1 2 3 4
prev=None
for i in range(4):
    x=strg(i+1,5.5 if i<3 else 4.2,.86-.03*i,.55-.08*i);nx=int(B*SR)
    if i<3:x[nx:]*=np.maximum(.3,np.exp(-tt(len(x[nx:])/SR+1e-9)[:len(x)-nx]*4))[:,None]
    if i<3:k=int(.655*B*SR);q=int(.03*SR);x[k:k+q]*=np.linspace(1,.45,q)[:,None];x[k+q:]*=.45;put('loom',i+.655,clack(340,.08,.8),.2,rm=.4);put('fx',i+.6,st(sweep(.17*B,2200,260,.55),[0,0]),.25,rev=.2)   # the word folds: string choked
    put('hero',i,x,[1.25,1.05,1.0,1.0][i],rev=.42)
    put('plk',i,tranh([50,62,69,74][i],2.6,-.6,.85),[.75,.4,.34,.34][i],pan=[-.15,.2,-.2,.15][i],rev=.5);put('plk',i+.012,tranh([62,74,81,86][i],1.8,0,.9),[.4,.2,.16,.14][i],pan=[.35,-.3,.3,-.3][i],rev=.6)
    put('drum',i,boom(1.4,36.7 if i==0 else 41,.35),[.85,.42,.42,.5][i],rev=.15)
    if i:put('fx',i-.22,rev_(strg(i+1,.22*B*1.0,.5,0)),.35,rev=.25);put('fx',i-.3,rope(.3*B),.16,pan=.2*(-1)**i)
cbass.x(0,4,20,84).n(0,38,4,70);cello.x(0,4,10,78).n(0,45,4,64).n(2,50,2,60)
for i in range(2):put('loom',2+i+2*T3,cach(700),.07+.06*i,pan=-.2,rev=.5)
put('fx',3.42,st(sweep(.62*B,260,3200,.86),[-.8,.8,-.2]),.55,rev=.25)
# --- A2 4-8: six stems
for i,(h,p) in enumerate(zip([5,6,8,9,10,12],[-.75,-.4,-.05,.2,.5,.8])):
    b=4+i*T3;m=[66,69,74,76,78,81][i];put('hero',b,strg(h,2.2,.6,.3)*np.array([min(1,1-p),min(1,1+p)]),.62+.03*i,rev=.4);koto.n(b,m,.8,92+4*i);put('loom',b,clack(620+60*i),.24,pan=p,rm=.4)
    if i%2==0:taiko.n(b,45,.5,58+6*i)
cbass.x(4,5.6,60,100).n(4,38,1.9,80);trem.x(4.6,5.97,8,92,1.8).ch(4.6,[62,69,74,78],1.37,80)
put('fx',4.7,sweep(1.0*B,300,7000,.97),.34,rev=.2);put('fx',5.62,st(sweep(.4*B,6500,220,.93),[0,0]),.95,rev=.15)
def slam(b,ch,lo,v=108,g=1.,d=1.8,cr=.5):
    put('drum',b,impact(f(lo)),.82*g,rev=.22);kicks.append((b,.5));taiko.n(b,45,1,v).n(b,50,1,v-8,4).n(b,57,1,v-14,9);bd.n(b,45,1,v);put('loom',b,cach(560,1.2),.5*g,rm=.5);put('fx',b,crash(),cr*g*.62,rev=.2)
    brass.ch(b,ch[:4],d*.55,v-8);strS.ch(b,ch,d*.7,v);tromb.n(b,ch[0]-12,d*.6,v-6);cbass.n(b,lo+12,d,v)
slam(6,D5,26,106,.9);bell.n(6,74,2,80)
put('hero',6,strg(1,2.6,.5,.4),.5,rev=.3)
for i in range(3):
    b=7+i*T3;put('loom',b,cach([760,900,1050][i]),.72,pan=[-.5,.5,-.2][i],rm=.6);put('loom',b,treadle(66+8*i),.55);taiko.n(b,[47,50,54][i],.4,92+4*i);u=[(69,74),(71,76),(74,78)][i]
    for m in u:koto.n(b,m,.5,104);strS.n(b,m-12,.2,86)
    put('fx',b-.12,sweep(.3*B,500 if i%2==0 else 3000,3200 if i%2==0 else 500,.4),.3,pan=[-.5,.5,0][i])
# --- A3 8-12: the river
put('fx',7.72,st(sweep(.62*B,400,6500,.5),[-1,-.2,1]),1.0,rev=.2)
w=filt(np.stack([noise(3.2),noise(3.2)],1),[350,2600],'band');t=tt(3.2);w*=(np.clip(t*3,0,1)*np.clip((3.0-t)*3,0,1)*(.55+.45*np.sin(2*pi*t/.5-1.2)))[:,None];put('fx',8,w,.085,rev=.3)
def loomgroove(b,g=1.,full=1):
    put('loom',b,treadle(),.62*g);put('loom',b+T3,shut(.24,-.8 if int(b)%2 else .8,.8 if int(b)%2 else -.8),.17*g,rm=.2);put('loom',b+2*T3,cach(740),.4*g,pan=.12,rm=.35)
    if full:put('loom',b+T3,tick(),.13*g,pan=-.4);put('loom',b+5/6,tick(3100),.1*g,pan=.4)
for b in(8,9):loomgroove(b,.8)
loomgroove(11,.8,0)
ar=[59,62,66,69,71,74,78,74,71,69,66,62]
for i in range(12):koto.n(8+i/6,ar[i],.4,74+12*(i%4==0));harp.n(8+i/6,ar[i]-12 if i%2 else ar[i],.4,62)
for i,b in enumerate([8,8+2*T3,9+T3]):
    taiko.n(b,43,.6,98);put('drum',b,boom(.7,44),.5,rm=.2);kicks.append((b,.35));put('fx',b,st(sweep(.42,350,1500,.3),[-.7+.5*i,-.3+.5*i]),.42,rev=.35);cello.n(b,[47,50,54][i],.55,96);cbass.n(b,35,.6,92)
strL.x(8,9.95,34,96).ch(8,[54,59,62,66],1.95,72);put('hero',8.02,bau([(0,71),(.45,71),(.52,74),(.75,74),(.8,76),(1.4,76)],1.42),.34,rev=.5)
put('fx',9.55,st(sweep(.45*B,5200,260,.93),[0,0]),.8,rev=.15);put('fx',9.4,rev_(crash(.6*B)),.42)
slam(10,G9,31,112,1.0)
horn.ch(10,[55,62,67],1.0,96);put('hero',10,strg(4,2.,.6,.3,98/2),.3,rev=.3)
for i in range(3):
    b=11+i*T3;d=(-1)**i;put('fx',b-.3,shut(.3*B,-d,d),1.0,rm=.2);put('loom',b,cach([680,760,860][i],1.1),.7,pan=.6*d,rm=.6);taiko.n(b,[45,48,52][i],.4,96)
    for m in[(71,74),(74,76),(76,81)][i]:koto.n(b,m,.5,104);strS.n(b,m-12,.2,88)
    cbass.n(b,[43,43,45][i],.3,100)
# --- A4 12-16: weaving, density 1 3 6 12
slam(12,Em,28,114,1.0,1.4)
sc=[52,55,57,59,62,64,67,69,71,74,76,79,81,83,86,88,91,93,95,98]
on=[13+i*T3 for i in range(3)]+[14+i/6 for i in range(6)]+[15+i/12 for i in range(8)];on=[12+T3,12+2*T3]+on
for i,b in enumerate(on):
    u=i/(len(on)-1);p=.75*(-1)**i;m=sc[min(i,len(sc)-1)];koto.n(b,m,.35,84+34*u);pizz.n(b,m-12,.3,80+30*u);put('loom',b,cach(620+520*u,1.) if b<15 else clack(900+900*(b-15)),.34+.3*u,pan=p,rm=.4)
    if b<15:put('loom',b,shut(.2,-p,p),.22+.14*u);taiko.n(b,[43,45,47,50][i%4],.3,70+36*u)
for b in(13,14,15):put('drum',b,boom(.8,43),.62+.06*(b-13),rm=.2);kicks.append((b,.4));put('loom',b,treadle(60),.5)
for i in range(24):b=13.66+i/12;(taiko.n(b,57,.1,34+3.1*i) if b<15.66 else 0)
for c,b,d in[(Em,12.9,1.1),(G9,14,1),(As,15,.65)]:trem.ch(b,c[1:]+[c[-1]+5],d,86);cbass.n(b,{Em[0]:40,G9[0]:43}.get(c[0],45) if c is not As else 45,d,96);brass.ch(b,c[:4],d,70)
trem.x(12.9,15.65,30,124,1.4);brass.x(12,12.8,127,60);brass.x(13,15.65,34,120,1.8)
put('fx',13,sweep(2.63*B,240,9500,.985,22),.95,rev=.12);put('fx',15.4,rev_(crash(.26*B)),.6)
put('loom',15+2*T3,cach(500,1.4),.9,rm=.25);put('drum',15+2*T3,boom(.35,46),.5)
for i in range(7):put('loom',15.74+i*.03,tick(2100+rng.uniform(-200,200)),.05+.004*i,pan=.1*(-1)**i)   # the shuttle trembles
put('fx',15.74,rev_(crash(.26*B,1.3)),.14)
# --- A5 16-20: DROP 1, inside the shed
CUT=[(16,1,1),(17,-1,1),(18,1,2*T3),(18+2*T3,-1,T3),(19,1,T3),(19+T3,-1,T3)]
hb={16:(47,Bm),17:(43,G9),18:(50,Dj),19:(45,Am)}
def stab(b,ch,d,v=112):brass.ch(b,ch[:5],d,v);strS.ch(b,ch,d,v);tromb.n(b,ch[0]-12 if ch[0]>49 else ch[0],d,v-6)
put('drum',16,impact(30.9),.95,rev=.2);put('fx',16,crash(),.5,rev=.25);bd.n(16,45,1,120)
def bassl(b,r,pat,g=1.):
    for o,d in pat:put('bass',b+o,sub(r-12 if r>40 else r,d*B),.72*g);put('bass',b+o,reese(r,d*B),.36*g)
GAL=[(0,.58),(2*T3,.3)]
for b in(16,17,18,19):
    r,c=hb[b];bassl(b,r,GAL if b<19 else [(0,.3),(T3,.3)])
    kick(b,1.);kick(b+2*T3,.8);put('loom',b+2*T3,cach(820),.55,rm=.35,pan=.1)
    if b%2:put('loom',b,cach(600,1.3),.9,rm=.5);put('drum',b,filt(noise(.22),[900,8000],'band')*np.exp(-tt(.22)*26),.36,rm=.5)
    for i in range(6 if b<19 else 4):put('loom',b+i/6,tick([2500,3300][i%2],.03),[.34,.12,.24,.14,.3,.16][i],pan=.45*(-1)**i);
    for i in range(6 if b<19 else 4):strS.n(b+i/6,c[2]+(12 if i%3==0 else 0),.12,[96,62,74,82,66,78][i])
    for i in range(3 if b<19 else 2):taiko.n(b+i*T3,[45,52,48][i],.4,[118,78,98][i])
taiko.n(17+5/6,55,.2,80).n(17+11/12,55,.2,92)
TH=[(0,59),(2*T3,62),(1,64),(1+2*T3,62),(2,66),(2+2*T3,64),(3,69),(3+T3,66),(3+2*T3,64)]
for i,(o,m) in enumerate(TH):
    d=(TH[i+1][0]-o if i<8 else T3)*.95;v=112 if o in(0,1,2,3) else 98;b=16+o
    if b<19.6:
        put('plk',b,tranh(m+12,1.0,-2 if o in(0,1,2,3) else 0,.8),.62,pan=.15*np.sin(i*2),rev=.25);koto.n(b,m+12,d,v).n(b,m,d,v-14);strL.n(b,m+12,d,v).n(b,m,d,v);horn.n(b,m,d,v-4)
strL.x(15.9,16,100,122)
for b,dr,d in CUT:
    c=hb[int(b)][1];stab(b,c,min(.42,d*.8),114 if d>.5 else 104);put('fx',b,st(sweep(d*B+.05,700,2600,.75,12),[-dr*.9,dr*.9]),.55);put('fx',b+d-.16,st(sweep(.3*B,900,5200,.55,10),[dr*.2,dr]),.55,rev=.2)
    n=int(d*B*30)
    for i in range(n):put('fx',b+i/n*d,tick(700+500*rng.random(),.02),.10+.10*(i/n),pan=dr*(-.8+1.6*i/n))   # ribs of the tunnel rushing by
put('loom',19+2*T3,clatter(T3*B,48,-.95,.95,900,2300,1.),.5,rm=.3);put('fx',19.6,st(sweep(.42*B,5000,300,.9),[0,0]),.7);taiko.n(19+2*T3,50,.3,100).n(19+5/6,47,.3,108)
# --- B1 20-24: the names; bass climbs G A B C#
names=[(20,31,G9,74),(21,33,As,76),(22,35,Bm+[74],78),(23,37,[52,57,61,64,69,73],81)]
for i,(b,lo,c,top) in enumerate(names):
    put('drum',b,impact(f(lo),2.),.62+.04*i,rev=.2);kicks.append((b,.6));bd.n(b,45,1,104+5*i);taiko.n(b,45,.6,108).n(b,52,.6,96);put('loom',b,cach(560+40*i,1.2),.8,rm=.6);stab(b,c,.5,104+3*i)
    bassl(b,lo+12,[(0,.6),(2*T3,.28)],.9);kick(b+2*T3,.62);put('fx',b,crash(1.6),.2+.05*i,rev=.2);strL.n(b,top,.97,106+4*i).n(b,top-12,.97,100);horn.n(b,top-12,.95,96+4*i);choir.ch(b,c[1:4],.95,50+16*i)
    if i:put('loom',b-.46,clatter(.46*B,48,-.95*(-1)**i,.95*(-1)**i,1200+150*i,3200+200*i,1.),.42,rm=.35);put('fx',b-.46,st(sweep(.5*B,600,4200,.9,10),[-.8*(-1)**i,.8*(-1)**i]),.36)
    for j in range(6):
        strS.n(b+j/6,c[1+j%3]+12,.11,[100,64,78,88,68,80][j]);put('loom',b+j/6,tick([2500,3300][j%2],.03),[.3,.1,.2,.13,.26,.14][j]*.8,pan=.45*(-1)**j)
    for j,m in enumerate([top,pent(top,1),pent(top,2),pent(top,3),pent(top,5)]):koto.n(b+j/12,m,.5,104-6*j)
strL.x(20,23.95,92,124)
put('fx',23.3,sweep(.7*B,400,9000,.985),.75,rev=.2);put('fx',23.5,rev_(crash(.5*B)),.7);
for i in range(8):taiko.n(23.36+i/12,54,.1,60+7*i)
# --- B2 24-28: the atrium: one floor per triplet
slam(24,Dj,26,116,1.05,2.6,.6);bell.n(24,74,3,92).n(24,62,3,80);put('hero',24,strg(1,3.5,.5,.3),.5,rev=.4)
choir.x(24,27,96,118).x(27,27.9,120,70);choir.ch(24,[50,57,62,66,69,74],1.95,100).ch(26,[50,55,62,67,71,74],.97,102).ch(27,[50,57,64,66,69,73,78],.95,112)
strL.x(24,27,88,120).ch(24,[50,57,62,66,69],1.95,96).ch(26,[50,55,62,67,71],.97,100).ch(27,[50,57,62,66,69,76,81],.95,108);cbass.n(24,38,2.9,96).n(27,38,.9,100)
fl=[62,66,69,71,74,76,78,81,83,86]
for i,m in enumerate(fl):
    b=24+i*T3;p=.8*np.sin(i*2.1);koto.n(b,m,.8,100+2*i).n(b+1/6,m-(5 if i%2 else 7),.4,66);harp.n(b,m,.8,96).n(b+1/12,m+12,.4,60);glock.n(b,m+12 if m<80 else m,.8,86+3*i);put('loom',b,clack(700+90*i),.42,pan=p,rm=.7);taiko.n(b,43 if i%3==0 else 50,.4,96 if i%3==0 else 66)
    if i<9:put('fx',b,st(sweep(T3*B*1.05,500+160*i,1500+420*i,.8,8),[p,-p]),.2+.02*i,rev=.3)     # thread winding on
    if i%3==0 and i<9:put('drum',b,boom(.8,44),.55,rm=.2);kicks.append((b,.35));put('bass',b,sub(26+12*(i==6 and 0),.9*B),.5)
put('fx',26,sweep(1.0*B,300,8000,.985),.4,rev=.3);put('drum',27,impact(36.7,2.6),.6,rev=.4);bell.n(27,86,3,96).n(27,78,3,80);put('fx',27,crash(3.4,1.4),.34,rev=.4)
for i in range(12):b=27+2*T3+i/36;m=[98,95,93,90,88,86,83,81,78,76,74,71][i];koto.n(b,m,.2,104-2*i);put('loom',b,tick(3400-150*i),.2,pan=-.8+i*.14)
put('fx',27.5,st(sweep(.5*B,7000,300,.85),[.8,-.8]),.75,rev=.15)
# --- B3 28-32: three schools, 3 against 4
for i,(b,lo,c) in enumerate([(28,35,Bm+[74]),(29+T3,31,G9+[79]),(30+2*T3,33,Am+[81])]):
    put('drum',b,impact(f(lo),2.),.8,rev=.2);kicks.append((b,.6));bd.n(b,45,1,116);taiko.n(b,45,.6,116).n(b,54,.6,100);stab(b,c,.75,114);put('fx',b,crash(1.8),.34,rev=.2);put('loom',b,snap(),.34,rm=.5,rev=.2);put('loom',b,cach(520,1.3),.8,rm=.5)
    put('fx',b-.36,rope(.36*B),.8,pan=[-.4,.4,0][i],rm=.3);bassl(b,lo+12,[(0,.62),(2*T3,.3),(1,.3)],1.);choir.ch(b,c[1:5],1.25,92)
    dr=[1,-1,1][i];put('fx',b+.25,st(sweep(1.0*B,500,3800,.72,12),[-dr,dr,-dr*.4]),.5)
    top=[74,79,81][i]
    for j,(o,m) in enumerate(zip([0,2*T3,1],[top,top-3 if i==0 else top-3,top+2])):strL.n(b+o,m,(2*T3 if j==0 else T3)*.97,112).n(b+o,m-12,(2*T3 if j==0 else T3)*.97,104);horn.n(b+o,m-12,(2*T3 if j==0 else T3)*.95,100);koto.n(b+o,m,.5,108)
strL.x(27.95,28,120,116)
for i in range(4):
    b=28+i;kick(b,.8 if i else .5);put('loom',b+2*T3,cach(860),.42,rm=.3)
    for j in range(6):put('loom',b+j/6,tick([2500,3300][j%2],.03),[.3,.1,.2,.13,.26,.14][j]*.9,pan=.45*(-1)**j)
for j in range(16):   # the technology school: a sequenced pulse
    m=[69,76,73,81,76,85,81,88][j%8];t=tt(.11);put('plk',30+2*T3+j/12,np.sign(np.sin(2*pi*f(m)*t))*np.exp(-t*38)*env(len(t),.001,.01),.075,pan=.6*(-1)**j,rev=.25)
for j in range(8):strS.n(28+j/6,[59,62,66,71,66,62,59,66][j]+12,.1,96)
for j in range(8):pizz.n(29+T3+j/6,[55,62,67,71,74,71,67,62][j],.2,108)
# --- B4 32-36: plait
br=[(69,74,78),(74,78,69),(78,69,74)];roots=[(32,31,G9),(33,28,Em),(34,33,As),(35,30,Fs)]
for b,lo,c in roots:
    d=1 if b<35 else T3;bassl(b,lo+12 if lo>30 else lo+12,[(0,.58 if b<35 else .28)]+([(2*T3,.28)] if b<35 else []),.85);kick(b,.9);put('drum',b,impact(f(lo),1.2),.34);trem.ch(b,c[1:],d*.98,92);brass.ch(b,c[:4],d*.95,84);choir.ch(b,c[2:5],d*.97,88)
trem.x(32,35.32,60,127,1.3);brass.x(31.95,32,127,52).x(32,35.32,52,124,1.6);choir.x(32,35.32,60,122)
cr=[32+i*T3 for i in range(6)]+[34+i/6 for i in range(8)]
for i,b in enumerate(cr):
    u=i/13;p=[-.7,.7][i%2];m=br[(i//3)%3][i%3]+(12 if i>=6 else 0) if b<34.9 else [82,85][i%2];koto.n(b,m,.4,98+18*u);strS.n(b,m-12,.13,92+20*u);put('plk',b,tranh(m,.7,-1.5,.8),.4,pan=p,rev=.2);put('loom',b,cach(640+30*i,1.1),.52+.2*u,pan=p,rm=.45);put('fx',b-.1,shut(.17 if i<6 else .1,-p,p),.4);taiko.n(b,[45,48,52][i%3],.3,88+26*u)
for i in range(16):taiko.n(34+i/12,57,.1,58+4*i)
put('fx',33.6,sweep((1.73)*B,300,9500,.985,20),.8,rev=.12);put('fx',34.7,rope(.63*B),.95,rm=.3)
put('loom',35+T3,snap(),1.25,rev=.55,rm=.6);put('drum',35+T3,boom(.5,48),.7,rev=.3);put('hero',35+T3,strg(8,1.6,.9,2.),.3,rev=.5)
# --- C1 36-40: one crossing
put('hero',36,strg(2,4.6,.25,.2,vib=.05),.5,rev=.7)
strL.x(36,38,14,50).x(38,38.4,66,84).x(38.4,40,84,64).ch(36.05,[50,57],1.95,52).ch(38,[43+12,59,62,66],2.0,66);cello.x(36,40,20,70).n(36.05,38,1.95,56).n(38,43,2,66)
put('hero',36+T3,bau([(0,69),(.28,69),(.42,71),(.62,71),(.7,74),(1.02,74),(1.14,76),(1.25,78),(1.95,78),(2.06,76),(2.3,76),(2.42,74),(2.7,74),(2.8,71)],3.2,.36),.72,rev=.75)
put('plk',38,tranh(81,2.6,-.4,.45),.34,pan=.35,rev=.7);put('plk',38,tranh(74,2.8,0,.4),.3,pan=.3,rev=.7);bell.n(38,90,3,50);glock.n(38,93,2,42);choir.x(38,40,30,72).ch(38,[62,66,71,74],2,62)
t=tt(1.6);put('drum',38,np.sin(2*pi*49*t)*np.exp(-t*2.4)*env(len(t),.004,.1),.55,rev=.2)
for i,b in enumerate([38,38+2*T3,39,39+2*T3]):put('drum',b,filt(boom(.6,42,.1),160),[.36,.2,.32,.2][i])
put('fx',37.2,st(sweep(.85*B,1600,5200,.92,10),[-.9,0]),.09,rev=.6)
# --- C2 40-44: endless pull-back
put('fx',40,shep(3.667*B,0,.42,.16)*(np.linspace(.12,1,int(3.667*B*SR))**1.5)[:,None],.62,rev=.2)
pc=[62,69,74,76,78,81,86,88,90,93];ca=[(40,[50,57,62]),(41,[50,55,62,67]),(42,[50,57,62,66,69]),(43,[52,57,62,64,69,76])]
for b,c in ca:
    d=1 if b<43 else 2*T3;choir.ch(b,c,d*.99,84);trem.ch(b,[m+12 for m in c],d*.98,86);cbass.n(b,38 if b<43 else 33+12,d*.98,96);cello.ch(b,c[:2],d*.98,84);brass.ch(b,c[:3],d*.98,84);horn.ch(b,c[1:3],d*.98,84)
choir.x(40,43.64,34,126,1.5);trem.x(40,43.64,8,127,1.7);cbass.x(40,43.64,56,120);cello.x(40,43.64,50,120);brass.x(39.9,42,0,24).x(42,43.64,24,124,1.4);horn.x(39.9,41,0,30).x(41,43.64,30,122)
for i in range(11):
    b=40+i*T3;u=i/10;put('drum',b,boom(.6,43,.5),.26+.42*u,rm=.2);kicks.append((b,.2+.25*u));put('loom',b,cach(600+40*i),.16+.42*u,pan=.3*(-1)**i,rm=.4);taiko.n(b,45,.4,50+62*u)
    k=1 if b<41 else 2 if b<42 else 3 if b<43 else 4
    for j in range(k):
        for q in range(1+(b>=41)+(b>=42)+(b>=43)):
            m=pc[int((i*3+j*2+q*3)%(3+i*.7))]+(0 if q<2 else 12);koto.n(b+j/(3*k),min(m,98),.25,66+44*u);(glock.n(b+j/(3*k),min(98,m+12),.2,40+50*u) if q==1 else 0)
for i in range(20):taiko.n(42+i/12,57,.1,34+4.2*i)
timp.x(42,43.6,30,120)
for i in range(38):timp.n(42+i/24,45,.05,60+rng.integers(0,12))
put('fx',41.4,sweep(2.26*B,220,10000,.988,22),.95,rev=.12);put('fx',42.9,rev_(crash(.76*B)),.9)
put('fx',43.7,rev_(st(filt(noise(.3*B),[500,3500],'band')))*.5,.16)                   # breath in
# --- C3 44-48: DROP 2, the nation
put('drum',44,impact(43.65,4),1.0,rev=.25);bd.n(44,45,1,127);timp.n(44,41,1.5,120);put('fx',44,crash(4),.7,rev=.3);bell.n(44,77,3,104).n(44,65,3,96)
hb={44:(41,F_),45:(40,CE),46:(38,Dm),47:(36,FC)}
for b in(44,45,46,47):
    r,c=hb[b];bassl(b,r,GAL if b<47 else [(0,.3),(T3,.3),(2*T3,.3)]);stab(b,c,.5,120);stab(b+2*T3,c,.2,96) if b<47 else [stab(47+k*T3,c,.2,104) for k in(1,2)]
    kick(b,1.05);kick(b+2*T3,.85);put('loom',b+2*T3,cach(820),.55,rm=.35,pan=.1);choir.ch(b,c+[c[-1]+5 if b!=46 else c[-1]+3],.98,116);cbass.n(b,r,.95,112)
    if b%2:put('loom',b,cach(600,1.3),.9,rm=.5);put('drum',b,filt(noise(.24),[900,8000],'band')*np.exp(-tt(.24)*24),.4,rm=.5)
    for i in range(6):put('loom',b+i/6,tick([2500,3300][i%2],.03),[.34,.12,.24,.14,.3,.16][i],pan=.45*(-1)**i);strS.n(b+i/6,c[2]+(12 if i%3==0 else 0),.12,[104,70,82,90,74,86][i])
    for i in range(3):taiko.n(b+i*T3,[45,52,48][i],.4,[124,86,106][i])
    timp.n(b,{41:41,40:40,38:38,36:36}[r],.8,104)
choir.x(43.9,44,100,120);strL.x(43.9,44,100,127);brass.x(43.9,44,100,124);horn.x(43.9,44,100,124);cbass.x(43.9,44,100,120);timp.x(43.9,44,100,124)
TH2=[(0,62),(2*T3,65),(1,67),(1+2*T3,65),(2,69),(2+2*T3,67),(3,72),(3+T3,69),(3+2*T3,67),(4,70)]
for i,(o,m) in enumerate(TH2):
    d=(TH2[i+1][0]-o if i<9 else 1.6)*.96;v=122 if o in(0,1,2,3,4) else 106;b=44+o
    put('plk',b,tranh(m+12,1.1,-2 if o in(0,1,2,3) else 0,.85),.66,pan=.15*np.sin(i*2),rev=.3);koto.n(b,m+12,min(d,1),v).n(b,m,min(d,1),v-12);strL.n(b,m+12,d,v).n(b,m,d,v).n(b,m+24,d,v-22);horn.n(b,m,d,v);brass.n(b,m,d*.9,v-6);glock.n(b,m+24,.6,70)
put('fx',46,crash(2.6),.55,rev=.3);put('drum',46,impact(36.7,2.),.5,rev=.2);bell.n(46,74,3,100);put('fx',45.5,rev_(crash(.5*B)),.5)
for i in range(6):taiko.n(47.5+i/12,57,.1,76+8*i)
# --- C4 48-52: wave, then the bronze drum
put('drum',48,impact(f(34),3.2),.72,rev=.35);kicks.append((48,.5));timp.n(48,46,2,112);put('fx',47.7,st(sweep(2.0*B,260,5200,.36,20,p=.8),[-1,.2,1]),1.1,rev=.4);put('fx',48.9,st(sweep(1.0*B,4200,900,.4),[1,-1]),.4,rev=.4)
choir.x(48,49.9,112,84).ch(48,Bb,1.95,104);strL.x(48,48.2,120,112).ch(48,Bb[:5],1.95,92);cbass.n(48,34,1.95,104);put('bass',48,sub(34,1.7*B),.55);brass.x(48,48.05,124,90).ch(48,Bb[:4],1.2,96)
for i in range(24):m=[70,74,77,82,86,89][i%6]+(0 if i<12 else -12*(i%2));koto.n(48.5+i/18,min(m,94),.2,54+1.6*i);harp.n(48.5+i/18,min(m,94)-12,.3,60)
put('fx',49.2,sweep(.8*B,300,7000,.98),.42,rev=.3)
for i in range(6):
    b=50+i*T3;a=i%3==0;put('drum',b,bronze(130.8*(1 if a else 1.122 if i%3==1 else 1.26),3.,1.1),.86 if a else .56,rev=.5,pan=0 if a else .35*(-1)**i);taiko.n(b,43 if a else 50,.5,118 if a else 92);bd.n(b,45,.8,110 if a else 70);kicks.append((b,.45 if a else .25));put('loom',b,cach(700+60*i),.36,rm=.5)
    for j in range(3):glock.n(b+j/9,[84,88,91,96,91,88][(i+j)%6],.3,64);koto.n(b+j/9,[72,76,79,84,88,91][(i+j)%6],.3,82)
choir.x(50,51.95,84,124).ch(50,C_,1.0,104).ch(51,[55,60,64,67,72,79],.9,112);strL.x(50,51.95,86,126).ch(50,C_,1.0,96).ch(51,[55,60,64,67,72,79],.92,106);horn.x(49.9,50,60,84).x(50,51.95,84,126).ch(50,[60,67],.98,100).ch(51,[60,64,67],.92,112);brass.x(49.9,50,40,70).x(50,51.95,70,122).ch(50,[48,55,60],.98,96).ch(51,[48,55,60,64],.92,108);cbass.n(50,36,1.95,112);put('bass',50,sub(36,1.85*B),.5)
put('fx',51.2,sweep(.8*B,500,9000,.985),.6,rev=.2);put('fx',51.62,st(sweep(.38*B,6000,900,.9),[.6,-.6]),.6);put('fx',51.5,rev_(crash(.5*B)),.5)
# --- C5 52-60: the name; the string comes home
put('drum',52,impact(36.7,3.6),.8,rev=.4);bd.n(52,45,1,112);timp.n(52,38,2.5,112);put('hero',52,strg(4,4.5,.7,.3),.85,rev=.5);put('hero',52,strg(1,5.5,.55,.4),.6,rev=.4);put('fx',52,crash(4.),.42,rev=.4)
strL.x(52,52.05,126,112).x(53.9,54,112,114).x(55.6,58.6,114,0,1.).ch(52,[50,57,62,66,69,74],.98,100).ch(53,[50,55,62,67,71,74],.98,100).ch(54,[50,57,62,66,69,74,78],4.6,110);choir.x(52,52.05,124,112).x(55.4,58.4,118,0,1.).ch(52,[50,57,62,66,69],.98,104).ch(53,[50,55,62,67,71],.98,104).ch(54,[50,57,62,66,69,74],4.4,112)
horn.x(52,52.05,126,108).x(54.4,57,108,0).ch(52,[57,62],.98,96).ch(53,[59,62],.98,96).ch(54,[62,66],2.9,100);brass.x(52,54,118,70).x(54,56.4,84,0).ch(52,[50,57,62],.95,92).ch(54,[50,57,62],2.3,84);cbass.x(52,54.5,120,104).x(55.4,58,110,0).n(52,38,.98,100).n(53,43,.98,96).n(54,38,4,104)
for i,m in enumerate([62,66,69,74,78,81,86,90]):koto.n(52+i/8,m,.6,82+3*i);harp.n(52+i/8,m,.8,84)
for i in range(13):put('loom',52.40+.029*i,clack(820+75*i,.06,1.1),.26,pan=-.8+i*.13,rm=.5)     # thirteen letters leap onto the string
put('drum',54,impact(36.7,3.),.66,rev=.45);timp.n(54,38,2,108);bell.n(54,74,4,104).n(54,81,4,80);glock.n(54,90,2,70);put('fx',54,crash(3.6,1.2),.3,rev=.4);put('loom',54,cach(620),.6,rm=.7)
put('hero',54+2*T3,bau([(0,69),(.24,69),(.34,71),(.5,71),(.6,74),(1.0,74),(1.12,76),(1.25,78),(1.72,78),(1.84,76),(2.02,76),(2.14,74),(3.,74)],2.9,.34),.6,rev=.7)
for i,(b,m) in enumerate([(55,74),(55+T3,78),(55+2*T3,81),(56,86),(56+2*T3,81),(57,78),(57+2*T3,74)]):harp.n(b,m,.9,70-5*i);koto.n(b,m-12,.9,60-5*i)
put('fx',57.8,rev_(strg(1,.2*B,.5,0)),.3,rev=.2);put('hero',58,strg(1,1.5,.5,.5)*np.exp(-tt(1.5)*1.3)[:,None],1.15,rev=.3);put('drum',58,boom(1.3,36.7,.3),.5,rev=.1)
# --- picture extras: small sounds locked to what the scenes really show
for i in range(3):b=7+i*T3;put('fx',b-.26,st(sweep(.27*B,700,2600,.9),[[-.6,-.3],[.6,.3],[-.2,.2]][i]),.42)                 # letters rush through the heddles
put('fx',10+T3-.34,shut(.34*B,.95,.5),.75,rm=.2);put('loom',10+T3,clack(1500,.1,1.2),.5,pan=.45,rm=.6);glock.n(10+T3,86,.8,92);bell.n(10+T3,86,1.,60)   # the shuttle docks as the accent
put('fx',11.72,st(sweep(.29*B,5200,480,.93),[-.1,.1]),.55,rev=.12)                                                            # stems of KINH drop
put('fx',12.58,rope(.42*B),.62,rm=.3);put('loom',12.7,shut(.3*B,.9,-.9),.55,rm=.2)                                           # ribbons twist into yarn
for i,b in enumerate((13+2*T3,14+T3,15)):put('loom',b,cach(540+40*i,1.4),.42,pan=.7*(-1)**i,rm=.5)                           # shuttle hits the box
for i,b in enumerate((24.54,24.87,25.13,25.21,25.27)):put('fx',b-.09,st(sweep(.2*B,2400,520,.45),[0,.9*(-1)**i]),.36)        # rings of the shaft rush past the lens
for i,b in enumerate((25+5/12,25.5,25+7/12)):put('loom',b,tick(2300+300*i),.2,pan=[-.5,0,.5][i])
put('fx',25.40,st(sweep(.62*B,280,4600,.52),[-1,.2,1]),.85,rev=.2)                                                              # over the top: fastest at 25.72
put('drum',26,impact(36.7,1.8),.5,rev=.3);kicks.append((26,.35));put('loom',26,clack(300,.22,1.3),.8,rm=.6);put('loom',26,cach(470,1.2),.5,rm=.5);bell.n(26,74,2.5,92)   # the label plugs the shaft
for i in(1,2):put('loom',26+i*T3,snap(),.2,rm=.4);put('fx',26+i*T3-.3,rope(.3*B),.3)
for b,p,lo,hi in((28.97,[-.5,1],700,6500),(30.28,[-.2,.2],500,7500)):w=sweep(.37*B,lo,hi,.82);w=w*(1+.55*np.sin(2*pi*38*np.arange(len(w))/SR));put('fx',b,st(w,p),.8,rev=.15)   # cloth yanked away
put('fx',31.58,st(sweep(.38*B,6000,260,.94),[0,0]),.6,rev=.15);put('loom',32,snap(),.3,rm=.5)                                     # the gold wall gathers into one strand
put('fx',35.35,st(sweep(.3*B,3000,170,.15),[-.4,.4]),.5)                                                                        # the plait spins down into one thread
put('fx',36.62,st(sweep(.55*B,900,4200,.9),[-1,0]),.10,rev=.6)                                                                  # the golden thread sweeps in
put('fx',44,st(sweep(.62*B,5200,170,.06),[0,.5]),.5,rev=.25)                                                                    # shock ring runs out from Ha Noi
put('fx',45.58,st(sweep(.54*B,480,4400,.72),[-1,1]),.62,rev=.2)                                                                 # a fold swaps the type
put('fx',47.64,st(sweep(.36*B,2800,260,.9),[.3,-.3]),.42,rev=.2)                                                                # the cloth draws back
w=sweep(.46*B,2300,7600,.62);w=w*(1+.7*np.sin(2*pi*46*np.arange(len(w))/SR));put('fx',48.66,st(w,[-.5,.7]),.55,rev=.25)          # gold fringe rushes overhead
for i in range(30):u=i/29;b=49.12+.86*(1-(1-u)**1.7);put('loom',b,tick(1900+1900*u,.02),.07+.13*u,pan=.8*np.sin(i*.9),rm=.3)     # threads wind up into rings
for i in range(3):put('loom',49.12+.29*i,rope(.26*B),.22+.08*i,pan=[-.5,.5,0][i],rm=.3)
put('fx',53.40,st(sweep(.58*B,4600,420,.93),[-.7,-.4]),.4,rev=.2)                                                               # DAI HOC: six threads fall, land on 54
for i in range(6):put('loom',53.94+.012*i,clack(700+90*i,.06,1.2),.34,pan=-.8+.09*i,rm=.5)
for b,p in((54.72,-.7),(55.05,.7)):put('loom',b,tick(1700,.04),.14,pan=p,rm=.6)
put('fx',55.6,st(sweep(2.1*B,3200,7600,.5,16,.18),[-.95,.95]),.07,rev=.7)                                                       # light runs along the string
put('fx',59.0,st(sweep(.62*B,2600,260,.72),[-.8,.8]),.26,rev=.2);put('fx',59.05,rope(.6*B),.2,rm=.3)                             # the type is reeled into the string
for b,c in((24,560),(46,560),(50,600),(52,620)):put('loom',b,cach(c,1.3),.8,rm=.5);put('loom',b,snap(),.24,rm=.4)            # sharper edge on the four landings
for i in(1,2):put('loom',24+i*T3,cach(700+90*i,1.2),.55,pan=.6*(-1)**i,rm=.5)
put('plk',52,tranh(74,2.6,-.6,.85),.55,pan=-.2,rev=.5);put('plk',52.012,tranh(86,1.8,0,.9),.28,pan=.25,rev=.6)
# --- warm floor: root, fifth, octave under every chord
for a,z,r,v in[(0,3.95,38,50),(4,5.95,38,66),(6,7.9,38,100),(8,9.95,47,84),(10,11.9,43,100),(12,12.95,40,100),(13,13.95,40,84),(14,14.95,43,94),(15,15.66,45,104),(16,16.97,47,112),(17,17.97,43,112),(18,18.97,50,112),(19,19.97,45,112),(20,20.97,43,104),(21,21.97,45,106),(22,22.97,47,108),(23,23.97,49,112),(24,25.95,50,112),(26,26.95,43,108),(27,27.7,50,108),(28,29.3,47,112),(29+T3,30.6,43,112),(30+2*T3,31.95,45,112),(32,32.97,43,104),(33,33.97,40,106),(34,34.97,45,112),(35,35.32,42,116),(36,37.95,50,56),(38,39.95,43,66),(40,40.97,50,62),(41,41.97,50,76),(42,42.97,50,94),(43,43.66,45,112),(44,44.97,41,124),(45,45.97,40,124),(46,46.97,50,124),(47,47.97,48,124),(48,49.95,46,108),(50,51.95,48,116),(52,52.97,50,104),(53,53.97,43,104),(54,58.2,50,100)]:
    for m,g in[(r,1),(r+7 if r not in(40,49) else r+(8 if r==49 else 7 if a<44 else 8),.9),(r+12,.85)]:low.n(a,m,z-a,v*g)
    if v>98:tuba.n(a,r if r<47 else r-12,(z-a)*.9,v-10)
low.x(0,4,60,100).x(55.4,58.2,114,0)
# ================================================================== MIX
def main():
    d=tempfile.gettempdir()+'/neu_orc';os.makedirs(d,exist_ok=True)
    with ThreadPoolExecutor(2) as ex:ys=list(ex.map(lambda p:p.render(d),Part.all))
    for p,y in zip(Part.all,ys):bus[p.bus][:]+=y;hall[:]+=y*p.rev
    np.savez('_bus.npz',kicks=np.array(kicks),hall=hall.astype('f4'),room=room.astype('f4'),**{k:v.astype('f4') for k,v in bus.items()})
if __name__=='__main__':main()
