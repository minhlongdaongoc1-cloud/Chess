# Mix and master for "SOI DOC". Reads _bus.npz from music.py, writes score.wav + env.json. '-v' prints loudness (K-weighted) per bar and bus and the spectrum per section.
import sys,json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,lfilter,resample_poly
SR=48000;B=.75;L=45*SR;pi=np.pi
Z=np.load('_bus.npz');bus={k:Z[k].astype('f8') for k in Z.files if k!='kicks'};kicks=Z['kicks'];N=len(bus['hall']);T=np.arange(N)/SR/B
def filt(x,fc,t='low',o=2):return sosfilt(butter(o,np.array(fc)/(SR/2),t,output='sos'),x,axis=0)
def peq(x,f,g,q=.9):A=10**(g/40);w=2*pi*f/SR;a=np.sin(w)/2/q;return lfilter([1+a*A,-2*np.cos(w),1-a*A],[1+a/A,-2*np.cos(w),1-a/A],x,axis=0)
def shelf(x,f,g,hi=0):
    A=10**(g/40);w=2*pi*f/SR;c=np.cos(w)*(-1 if hi else 1);s=np.sin(w)/2*2**.5*2*A**.5
    b=[A*((A+1)-(A-1)*c+s),2*A*((A-1)-(A+1)*c)*(-1 if hi else 1),A*((A+1)-(A-1)*c-s)];a=[(A+1)+(A-1)*c+s,-2*((A-1)+(A+1)*c)*(-1 if hi else 1),(A+1)+(A-1)*c-s];return lfilter(b,a,x,axis=0)
def au(*p):x=np.interp(T,[a for a,_ in p],[b for _,b in p]);return 10**(x/20)[:,None]   # automation in dB over beats
def ir(d,lo,hi,pre,seed):
    r=np.random.default_rng(seed);n=int(d*SR);k=np.arange(n)/SR;x=r.standard_normal((n,2));y=filt(x,350)*np.exp(-k*6.9/lo)[:,None]*1.3+filt(x,[350,3200],'band')*np.exp(-k*6.9/(lo*.85))[:,None]+filt(x,3200,'high')*np.exp(-k*6.9/hi)[:,None]*.75
    y*=np.clip(k/.012,0,1)[:,None];y=np.concatenate([np.zeros((int(pre*SR),2)),y])
    for j in range(9):q=int((pre*.5+.007+.0085*j+r.uniform(0,.004))*SR);y[q]+=r.uniform(-1,1,2)*9*(.8**j)
    return y/np.sqrt((y**2).sum(0))
duck=np.ones(N)
for b,g in kicks:i=int(b*B*SR);n=int(.26*SR);k=np.arange(n)/SR;e=1-g*np.where(k<.004,k/.004,np.exp(-(k-.004)*13));duck[i:i+n]=np.minimum(duck[i:i+n],e)
d1=duck[:,None]
bus['hall']=fftconvolve(filt(bus['hall'],190,'high'),ir(3.1,2.7,1.2,.022,5),axes=0)[:N];bus['room']=fftconvolve(filt(bus['room'],150,'high'),ir(.6,.42,.3,.006,9),axes=0)[:N]
S={}
def wide(x,k):m=x.mean(1);s=filt((x[:,0]-x[:,1])/2,260,'high')*(k-1);return x+np.stack([s,-s],1)
S['hero']=shelf(bus['hero'],2200,4.5,1)*au((0,-4),(3.9,-5),(4,-4),(36,-3),(52,-7),(53,-6),(58,-3))
S['drum']=peq(shelf(bus['drum'],70,-2.5),170,3.,.7)*au((0,-4),(3.9,-4),(6,-1.5),(15.9,-3),(16,-2),(24,-3),(28,-2),(36,-4),(40,-4),(43.9,-2.5),(44,-1.5),(48,-3),(52,-3))
S['loom']=bus['loom']*au((0,0),(16,1.5),(36,0),(44,2.5),(48,1))
S['bass']=peq(bus['bass'],190,4.,.7)*au((0,-2),(16,-2),(44,-1.5))*d1**.9
S['plk']=peq(filt(bus['plk'],150,'high'),260,2.)*au((0,3),(15.9,3),(16,4),(24,3),(28,4),(36,5),(40,-1),(43.6,0),(44,3.5),(48,3),(52,3))*d1**.3
S['orc']=peq(bus['orc'],230,3.,.6)*au((0,1),(16,4.5),(20,3),(24,2.5),(28,3.5),(32,5),(36,2),(40,3),(44,4.5),(48,3),(52,1.5))*d1**.6
S['fx']=filt(bus['fx'],140,'high')*au((0,-3),(16,-2),(36,-2),(44,-2))*d1**.5
S['hall']=bus['hall']*au((0,-5),(16,-4),(24,-2.5),(28,-4),(36,-1),(40,-4),(44,-2.5),(48,-1),(52,-2),(58,-3))*d1**.5
S['room']=bus['room']*au((0,-5),(60,-5))
S['orc']=wide(S['orc'],1.7);S['plk']=wide(S['plk'],1.5);S['hall']=wide(S['hall'],1.25)
# overall dynamics of the film: quiet string -> drops -> break
M=au((0,-2),(5.9,-2.5),(6,-.5),(8,-1),(10,-.3),(15.9,-.5),(16,0),(20,-1),(24,-.5),(28,0),(36,0),(40,-1),(43.6,-.5),(44,.8),(48,.2),(52,-.5),(60,-.5))
gate=np.ones(N);gap=np.zeros((N,2))
for a,z,fl in[(15.70,16,.03),(35.72,36,.10),(43.68,44,.025)]:
    i,j=int(a*B*SR),int(z*B*SR);n=int(.03*SR);gate[i-n:i]*=np.linspace(1,fl,n);gate[i:j-24]=fl;gate[j-24:j]=np.linspace(fl,1,24)
    if a!=35.72:gap[i:j]=S['loom'][i:j]*.5+S['fx'][i:j]*.9
for b,fl,w in[(6,.55,.04),(12,.55,.04),(20,.5,.04),(24,.28,.06),(28,.5,.04),(32,.55,.04),(46,.35,.05),(48,.55,.04),(50,.3,.06),(52,.28,.06)]:   # a breath before the big landings
    i=int(b*B*SR);n=int(w*SR);gate[i-n-480:i-n]*=np.linspace(1,fl,480);gate[i-n:i-24]*=fl;gate[i-24:i]*=np.linspace(fl,1,24)
mix=(sum(S.values())*gate[:,None]+gap*(1-gate[:,None]))*M
KB=[([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585]),([1,-2,1],[1,-1.99004745483398,.99007225036621])]
def kw(x):
    for b,a in KB:x=lfilter(b,a,x,axis=0)
    return x
def lufs(x):
    y=(kw(x)**2).sum(1);n=int(.4*SR);h=n//4;c=np.concatenate([[0],np.cumsum(y)]);p=np.array([(c[i+n]-c[i])/n for i in range(0,len(y)-n,h)]);l=lambda q:-.691+10*np.log10(q+1e-12);g=p[l(p)>-70];g=g[l(g)>l(g.mean())-10];return l(g.mean())
def master(x,target=-14.,ceil=-1.2):
    x=shelf(shelf(peq(peq(shelf(filt(x,26,'high'),55,-1.5),190,1.5,.7),420,-2.,.8),2600,-2.4,1),7500,1.5,1);x=x*10**((target-lufs(x[:L]))/20)
    for it in range(3):
        y=x
        # glue: 2:1 above -11 dB rms, 90 ms
        n=int(.05*SR);r=np.sqrt(np.convolve((y**2).mean(1),np.ones(n)/n,'same')+1e-9);db=20*np.log10(r);gr=np.where(db>-11,(-11-db)*.45,0);k=int(.09*SR);h=np.hanning(k);h/=h.sum();y=y*10**(np.convolve(gr,h,'same')/20)[:,None]
        a=.72;y=np.where(np.abs(y)>a,np.sign(y)*(a+(1-a)*np.tanh((np.abs(y)-a)/(1-a))),y)*1.0
        # look-ahead true-peak limiter, 1 ms control rate
        up=np.abs(resample_poly(y,4,1,axis=0)).max(1);q=48*4;m=len(up)//q;p=20*np.log10(up[:m*q].reshape(m,q).max(1)+1e-9);w=np.minimum(0,ceil-p);la=5;w=np.array([w[max(0,i-1):i+la+1].min() for i in range(m)]);g=0;o=np.zeros(m);c=np.exp(-1/75)
        for i in range(m):g=min(w[i],g*c);o[i]=g
        o=np.convolve(np.pad(o,2,mode='edge'),np.ones(5)/5,'valid');G=np.interp(np.arange(len(y)),np.arange(m)*48+24,o);y=np.clip(y*10**(G/20)[:,None],-10**(ceil/20),10**(ceil/20))
        e=target-lufs(y[:L]);
        if abs(e)<.1:break
        x=x*10**(e/20)
    return y,o
fade=np.clip((45-np.arange(N)/SR)/.35,0,1)**1.2;out,gr=master(mix*fade[:,None]);out=out[:L];sf.write('score.wav',out,SR,subtype='PCM_24')
m=out.mean(1);E={}
for k,(q,ty) in dict(lo=(140,'low'),mi=([250,2500],'band'),hi=(4000,'high')).items():e=np.sqrt((filt(m,q,ty)**2)[:2700*800].reshape(2700,800).mean(1));E[k]=[round(float(v),3) for v in e/np.percentile(e,99.5)]
json.dump(E,open('env.json','w'))
tp=20*np.log10(np.abs(resample_poly(out,4,1,axis=0)).max());print(f'integrated {lufs(out):.1f} LUFS, true peak {tp:.2f} dBTP, max limiter {gr.min():.1f} dB, limiter mean {gr.mean():.2f} dB')
if '-v' in sys.argv:
    def kb(x,a,z):return -.691+10*np.log10((x[int(a*B*SR):int(z*B*SR)]**2).sum(1).mean()+1e-10)
    print('LUFS/bar '+''.join(f'{b*4:5d}' for b in range(15)))
    for n,x in list(S.items())+[('MASTER',out)]:y=kw(x*M[:len(x)] if n!='MASTER' else x);print(n.ljust(9)+''.join(f'{max(-99,kb(y,b*4,b*4+4)):5.0f}' for b in range(15)))
    y=kw(out);print('per beat '+' '.join(f'{kb(y,b,b+1):.0f}' for b in range(60)))
    ref=[-4,-1,0,-3,-5,-7,-9,-11,-15,-24];fc=[31,63,125,250,500,1000,2000,4000,8000,16000];print('octaves  '+''.join(f'{f:6d}' for f in fc)+'   (dB re 125 Hz; ref '+' '.join(map(str,ref))+')')
    for n,a,z in[('string',0,4),('river',8,10),('build',12,15.6),('drop1',16,20),('names',20,24),('atrium',24,28),('schools',28,32),('braid',32,35.3),('break',36,40),('pull',40,43.6),('drop2',44,48),('drum',48,52),('title',52,58),('ALL',0,60)]:
        x=out[int(a*B*SR):int(z*B*SR)].mean(1);F=np.abs(np.fft.rfft(x*np.hanning(len(x))))**2;q=np.fft.rfftfreq(len(x),1/SR);v=[10*np.log10(F[(q>=f/2**.5)&(q<f*2**.5)].sum()+1e-9) for f in fc];print(n.ljust(9)+''.join(f'{e-v[2]:6.1f}' for e in v))
