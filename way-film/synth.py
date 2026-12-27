# Instruments for the score of "KHU RUNG BIET DI": the forest is the band. Physical-ish synthesis with numpy + orchestra through fluidsynth (MuseScore_General, MIT).
# run: python3 music.py && python3 mix.py   -> _bus.npz (dry busses) -> score.wav (48 kHz, 45 s, mastered) + env.json. Orchestra: MuseScore_General (MIT) through fluidsynth.
import struct,subprocess,tempfile,hashlib,os
import numpy as np,soundfile as sf
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;B=60/72;L=int(45*SR);N=L+SR*6;PPQ=960;T3=1/3;rng=np.random.default_rng(54);pi=np.pi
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
BUS=['wood','drum','water','bass','plk','lead','orc','fx'];bus={k:np.zeros((N,2)) for k in BUS};hall=np.zeros((N,2));room=np.zeros((N,2));kicks=[]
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
        t=max(0,b*PPQ+ms/833.333*PPQ);s.e+=[(t,3,bytes([0x90,int(m),int(np.clip(v,1,127))])),(t+d*PPQ,2,bytes([0x80,int(m),0]))];return s
    def ch(s,b,ms_,d,v=90,sp=0):
        for i,m in enumerate(ms_):s.n(b,m,d,v+rng.integers(-3,4),i*sp+rng.uniform(0,3))
        return s
    def x(s,b0,b1,a,z,k=1.):   # expression ramp
        n=max(2,int((b1-b0)*24))
        for i in range(n+1):s.e.append(((b0+(b1-b0)*i/n)*PPQ,1,bytes([0xB0,11,int(np.clip(a+(z-a)*(i/n)**k,0,127))])))
        return s
    def render(s,d):
        s.e.sort(key=lambda x:(x[0],x[1]));t=0;o=b'\0\xff\x51\x03'+struct.pack('>I',833333)[1:]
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
def clack(p=820,d=.17,h=1.):
    t=tt(d);x=sum(a*np.sin(2*pi*p*r*t+q)*np.exp(-t*k) for r,a,k,q in[(1,.9,52,0),(1.83,.6,78,1),(2.71,.5,115,2),(4.2,.32,180,3),(6.1,.2,260,4)])
    return (x*.55+filt(noise(d),[1300,7500],'band')*np.exp(-t*230)*.9*h)*env(len(t),.0004,.01)
def tick(p=2600,d=.035):t=tt(d);return (np.sin(2*pi*p*t)*np.exp(-t*190)+filt(noise(d),4500,'high')*np.exp(-t*500)*.5)*.5
def sweep(d,lo,hi,pk=.6,K=16,q=.32,p=1.):   # band-pass noise whose centre glides lo->hi (K kept for old calls)
    n=int(d*SR);W=1024;H=256;x=rng.standard_normal(n+2*W);w=np.hanning(W+1)[:W];F=(n+W)//H+1;S=np.fft.rfft(x[np.arange(F)[:,None]*H+np.arange(W)]*w,axis=1);u=np.clip((np.arange(F)*H-W/2+W/2)/n,0,1)[:,None]**p
    fr=np.fft.rfftfreq(W,1/SR);fr[0]=10;S*=np.exp(-(np.log2(fr/(lo*(hi/lo)**u))/(1.35*q+.12))**2)*np.sqrt(3000/(lo*(hi/lo)**u))**.75;y=np.zeros(F*H+W);z=np.fft.irfft(S,W,axis=1)*w
    for i in range(F):y[i*H:i*H+W]+=z[i]
    y=y[W//2:W//2+n]/1.5;t=np.linspace(0,1,n);return y*1.15*np.where(t<pk,(t/pk)**2.2,np.clip((1-t)/(1-pk),0,1)**1.7)
def clatter(d,n=48,a=-.9,z=.9,p0=1500,p1=3000,acc=1.35):   # a wave of slats / threads falling into place, ends exactly at d
    y=np.zeros((int((d+.05)*SR),2))
    for i in range(n):
        u=i/(n-1);j=int(d*SR*(1-(1-u)**(1/acc)) if acc>1 else d*SR*u);c=clack(p0+(p1-p0)*u+rng.uniform(-150,150),.03,1.2)*(.35+.65*u);c=st(c,a+(z-a)*u);m=min(len(c),len(y)-j);y[j:j+m]+=c[:m]
    return y*.6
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
def kick(b,g=1,lo=41,duck=.62):put('drum',b,boom(.85,lo),g,rm=.12);kicks.append((b,duck*min(1,g)))
def rev_(x):return x[::-1]*np.linspace(0,1,len(x))[:,None]**1.5 if x.ndim>1 else x[::-1]*np.linspace(0,1,len(x))**1.5
# ================================================================== the forest band
def plip(a=620,z=2300,d=.22,h=1.):   # a drop falling into water: bubble chirp + tiny splash
    t=tt(d);u=t/d;fr=a*(z/a)**(u**.75);return (np.sin(2*pi*np.cumsum(fr)/SR)*np.exp(-t*(3.2/d))*np.clip(t/.004,0,1)+filt(noise(d),[2500,9000],'band')*np.exp(-t*160)*.35*h)*.8*env(len(t),.001,.03)
def stone(m,d=2.2,h=1.):   # dan da: stone chime
    t=tt(d);w=f(m);x=sum(a*np.sin(2*pi*w*r*t+i)*np.exp(-t*k) for i,(r,a,k) in enumerate([(1,1,2.6),(1.004,.45,2.9),(2.76,.42,6),(5.40,.22,13),(8.93,.12,26),(13.3,.06,45)]) if w*r<17000)
    return (x*.62+filt(noise(d),[2200,8000],'band')*np.exp(-t*260)*.55*h)*env(len(t),.0006,.2)
def trung(m,d=.55,h=1.,tr=0):   # t'rung: bamboo tube. tr = tremolo rolls per second (0 = single stroke)
    t=tt(d);w=f(m)
    def one(n):
        s=np.arange(n)/SR;x=np.sin(2*pi*w*s)*np.exp(-s*8.5)+.32*np.sin(2*pi*w*2.002*s+.4)*np.exp(-s*15)+.42*np.sin(2*pi*w*3.93*s+1)*np.exp(-s*30)+.16*np.sin(2*pi*w*9.1*s)*np.exp(-s*70)*(w*9<16000)
        return x*.72+filt(rng.standard_normal(n),[900,4800],'band')*np.exp(-s*210)*.55*h
    if not tr:return one(len(t))*env(len(t),.0005,.03)
    y=np.zeros(len(t));k=0
    while k/tr<d:
        i=int(k/tr*SR);y[i:]+=one(len(t)-i)*(1 if k==0 else .55+.2*(k%2));k+=1
    return y*env(len(t),.0005,.05)
def sao(ms,d,vib=.28,br=.5,a=.045,r=.12,dyn=None):   # sao truc: bamboo flute, ms=[(seconds,midi)] glides
    t=tt(d);p=np.interp(t,[q for q,_ in ms],[q for _,q in ms]);k=int(.028*SR);h=np.hanning(k);h/=h.sum();p=np.convolve(np.pad(p,k,mode='edge'),h,'same')[k:-k]
    v=np.clip((t-.18)*3,0,1);p=p+vib*np.sin(2*pi*5.3*t+.6*np.sin(2*pi*.7*t))*v-.35*np.exp(-t*38);ph=2*pi*np.cumsum(f(p))/SR;am=1+.13*np.sin(2*pi*5.3*t+1)*v
    x=np.sin(ph)+.30*np.sin(2*ph+.3)+.13*np.sin(3*ph)+.04*np.sin(4*ph);w=float(f(np.median(p)));n=filt(noise(d),[w*.8,min(w*3.2,15000)],'band')*.5+filt(noise(d),[3000,9000],'band')*.12
    e=env(len(t),a,r);x=(x*.55+n*br*(.5+1.6*np.exp(-t*24)))*am*e
    return x*np.interp(t,[q for q,_ in dyn],[q for _,q in dyn]) if dyn else x
def breath(d,inn=True,g=1.):   # a very large chest
    n=int(d*SR);u=np.linspace(0,1,n);x=sweep(d,420 if inn else 1500,1900 if inn else 260,.80 if inn else .12,q=.6)*1.4+sweep(d,1500 if inn else 3600,4200 if inn else 900,.86 if inn else .08,q=.35)*.35
    return st(x*g*(1+.12*np.sin(2*pi*7*u*d)),np.array([-.25,.25]) if inn else np.array([.3,-.3]))
def lub(g=1.):t=tt(.42);return np.tanh((np.sin(2*pi*(43*t+1.25*(1-np.exp(-26*t))))*np.exp(-t*10)*1.6+np.sin(2*pi*(92*t+1.0*(1-np.exp(-30*t))))*np.exp(-t*16)*.55+filt(noise(.42),260)*np.exp(-t*40)*1.6)*1.5)*.8*g*env(len(t),.004,.08)
def dub(g=1.):t=tt(.32);return np.tanh((np.sin(2*pi*(56*t+.9*(1-np.exp(-30*t))))*np.exp(-t*15)*1.2+np.sin(2*pi*118*t)*np.exp(-t*24)*.45+filt(noise(.32),380)*np.exp(-t*55)*1.2)*1.4)*.62*g*env(len(t),.003,.06)
def heartb(b,g=1.):put('drum',b,lub(),g,rm=.15);put('drum',b+.35,dub(),g*.9,rm=.15);kicks.append((b,.35*g))
def stream(d,dens=90,lo=500,hi=2600,seed=3):   # running water: hundreds of bubbles over a soft hiss
    r=np.random.default_rng(seed);n=int(d*SR);y=np.zeros((n+SR,2));
    for _ in range(int(dens*d)):
        i=int(r.uniform(0,n));a=np.exp(r.uniform(np.log(lo),np.log(hi)));q=.02+.05*r.random();s=np.arange(int(q*4*SR))/SR;x=np.sin(2*pi*(a*s+a*2.2*s*s))*np.exp(-s/q*1.4)*r.uniform(.05,.4)*np.clip(s/.002,0,1);p=r.uniform(-.9,.9);y[i:i+len(x)]+=st(x,p)
    z=np.stack([noise(d),noise(d)],1);return y[:n]*.55+filt(z,[350,3800],'band')*.045
def wing(d=.85,g=1.,lo=130,hi=950):   # one stroke of an enormous wing: air + flutter of feathers + weight. the stroke lands at .16 s
    t=tt(d);x=sweep(d,lo,hi,.2,q=.9)*1.5+sweep(d,900,3800,.24,q=.5)*.30;fl=1+.5*np.sin(2*pi*(21*t+6*t*t))*np.clip((t-.12)*6,0,1);return st((x*fl+np.sin(2*pi*(38*t+2.*np.exp(-t*9)))*np.exp(-((t-.17)/.12)**2)*.9)*g,np.array([-.35,.35]))
def gibbon(n=9,d=1.9,lo=430,hi=1250,seed=1):   # female gibbon great call: rising whoops that accelerate into a trill
    r=np.random.default_rng(seed);y=np.zeros(int((d+.5)*SR));u=np.linspace(0,1,n)**.72
    for i,q in enumerate(u):
        L_=lerp_(.34,.13,q);s=np.arange(int(L_*SR))/SR;a=lo*(hi/lo)**(q*.72);b=a*lerp_(1.55,1.32,q);fr=a+(b-a)*np.sin(np.clip(s/L_,0,1)*pi/2)**1.6;x=(np.sin(2*pi*np.cumsum(fr)/SR)+.16*np.sin(4*pi*np.cumsum(fr)/SR))*np.sin(np.clip(s/L_,0,1)*pi)**.7*(.35+.65*q);j=int(q*(d-.13)*SR);y[j:j+len(x)]+=x
    return y*.6
lerp_=lambda a,b,t:a+(b-a)*t
def cicada(d,p=5200,rate=41,seed=2):t=tt(d);x=np.stack([noise(d),noise(d)],1);e=(.5+.5*np.sin(2*pi*rate*t))**2*(.6+.4*np.sin(2*pi*3.1*t+seed));return filt(x,[p*.82,p*1.2],'band')*e[:,None]*.6*env(len(t),.15,.2)[:,None]
def bird(k=0,d=.3):   # small forest birds: three little calls
    r=np.random.default_rng(100+k);t=tt(d);b=r.uniform(2300,4300);ty=k%3
    fr=b*(1+.28*np.sin(2*pi*r.uniform(16,26)*t)) if ty==0 else b*(1.35-.6*t/d) if ty==1 else b*(1+.35*np.floor(t/d*4)%2*.25+.2*t/d)
    a=np.sin(np.clip(t/d,0,1)*pi)**.6*(1 if ty!=2 else (np.sin(2*pi*4*t/d-1)>-.3));return np.sin(2*pi*np.cumsum(fr)/SR)*a*.32
def crack(d=.35,n=7,seed=5):   # dry wood / skin splitting
    r=np.random.default_rng(seed);y=np.zeros(int(d*SR));
    for i in range(n):j=int((i/n)**1.6*d*.8*SR);c=clack(r.uniform(420,1500),.05,1.5)*r.uniform(.4,1);m=min(len(c),len(y)-j);y[j:j+m]+=c[:m]
    return y
def petal(d=.26,g=1.):return sweep(d,650,4200,.35,q=.5)*g
def mo(p=620,d=.22):return clack(p,d,.7)*.9+np.sin(2*pi*p*.5*tt(d))*np.exp(-tt(d)*38)*.4   # mo: temple wood block
def tup(g=1.):t=tt(.3);return (np.sin(2*pi*(105*t+.8*(1-np.exp(-40*t))))*np.exp(-t*22)*.9+filt(noise(.3),[700,5200],'band')*np.exp(-t*26)*.28*(1+.6*np.sin(2*pi*31*t)))*g*env(len(t),.002,.05)
def rustle(d=.8,g=1.,pk=.3):x=np.stack([noise(d),noise(d)],1);t=np.linspace(0,1,len(x));r=np.interp(np.arange(len(x)),np.arange(0,len(x),900),rng.random(len(range(0,len(x),900)))**2);return filt(x,[1800,9500],'band')*(r*np.where(t<pk,(t/pk)**1.5,((1-t)/(1-pk))**1.6))[:,None]*g*.9
