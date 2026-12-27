# Mix and master for "KHU RUNG BIET DI". Reads _bus.npz from music.py, writes score.wav + env.json. '-v' prints loudness (K-weighted) per bar and bus and the spectrum per section.
import sys,json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,lfilter,resample_poly
SR=48000;B=60/72;L=45*SR;pi=np.pi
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
S['wood']=peq(shelf(filt(bus['wood'],110,'high'),3200,1.5,1),420,1.5)*au((0,0),(7,-1),(12,1),(17,0),(20,1),(23,-1),(33,-.5),(41,2),(46,0),(50,1))*d1**.25
S['drum']=peq(shelf(bus['drum'],70,-2.5),170,2.5,.7)*au((0,-3),(4,-3),(7,-2),(12,-3),(17,-2.5),(20,-3),(23,-3),(25,-2),(28,-3),(33,-1),(40.9,-1.5),(41,-5),(45.9,-4),(46,-1.5),(50,-2),(51,-5))
S['water']=shelf(filt(bus['water'],34,'high'),6000,-1.,1)*au((0,-1),(4,-2),(10,-3),(20,0),(25,-3),(28,-1),(33,-2),(41,-1),(46,-2),(50,0))
S['bass']=peq(bus['bass'],150,3.,.7)*au((0,-3),(7,-2),(10,-3),(25,-3),(28,-3),(33,-2),(41,-6),(46,-2.5),(50,-3))*d1**.9
S['plk']=peq(filt(bus['plk'],140,'high'),260,1.5)*au((0,1),(10,2),(17,2),(20,2),(23,2),(33,2.5),(41,4),(45.9,3),(46,2.5),(50,3))*d1**.3
S['lead']=filt(bus['lead'],180,'high')*au((0,-2),(20,-1),(22,-1),(28,-3),(33,-1),(41,-2),(46,-2),(50,-1))*d1**.3
S['orc']=peq(bus['orc'],230,2.,.6)*au((0,0),(4,0),(10,2.5),(12,0),(17,2.5),(20,0),(23,3),(25,2.5),(28,1.5),(32,3),(33,4.5),(40.9,3.5),(41,1),(45,3),(46,4),(50,2))*d1**.6
S['fx']=filt(bus['fx'],140,'high')*au((0,-3),(10,-3),(20,-3),(28,-2),(33,-2),(41,-4),(46,-2),(50,-3))*d1**.5
S['hall']=bus['hall']*au((0,-3),(4,-4),(12,-3),(17,-4),(20,-1),(23,-3),(28,-4),(32.4,-3),(33,-4),(40.5,-3),(41,-1),(45.5,-2),(46,-3.5),(50,-1.5),(54,-2))*d1**.5
S['room']=bus['room']*au((0,-5),(41,-3),(46,-5))
S['orc']=wide(S['orc'],1.7);S['plk']=wide(S['plk'],1.4);S['wood']=wide(S['wood'],1.3);S['hall']=wide(S['hall'],1.25)
# shape of the whole film: small body -> river -> grain -> flower | eye | giant land -> hush -> DROP | child | name
M=au((0,0),(3,-.8),(4,-1.2),(5,-.3),(7,-.5),(10,0),(11.6,-.3),(12,-1.4),(14.9,-.6),(15,-.4),(16.9,-.6),(17,-.2),(19.9,.2),(20,.6),(22.4,.6),(23,0),(24.9,0),(25,.2),(28,-1.2),(32.45,.2),(33,1.1),(40.9,.6),(41,1.4),(45.4,1.4),(46,.8),(49.9,.6),(50,.4),(54,0))
gate=np.ones(N);gap=np.zeros((N,2))
for a,z,fl in[(32.5,33,.035)]:   # the forest holds its breath
    i,j=int(a*B*SR),int(z*B*SR);n=int(.03*SR);gate[i-n:i]*=np.linspace(1,fl,n);gate[i:j-24]=fl;gate[j-24:j]=np.linspace(fl,1,24)
    gap[i:j]=S['water'][i:j]*.9+S['hall'][i:j]*.10
for b,fl,w in[(1,.6,.03),(2,.6,.03),(4,.4,.05),(5,.55,.04),(6,.55,.04),(7,.5,.04),(10,.35,.05),(15,.4,.05),(17,.5,.04),(20,.18,.06),(23,.35,.05),(25,.4,.05),(26,.5,.05),(27,.5,.05),(28,.5,.05),(29.5,.55,.04),(31,.55,.04),(37,.55,.04),(41,.25,.07),(46,.3,.06),(50,.35,.06)]:   # a breath before the big landings
    i=int(b*B*SR);n=int(w*SR);gate[i-n-480:i-n]*=np.linspace(1,fl,480);gate[i-n:i-24]*=fl;gate[i-24:i]*=np.linspace(fl,1,24)
mix=(sum(S.values())*gate[:,None]+gap*(1-gate[:,None]))*M
KB=[([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585]),([1,-2,1],[1,-1.99004745483398,.99007225036621])]
def kw(x):
    for b,a in KB:x=lfilter(b,a,x,axis=0)
    return x
def lufs(x):
    y=(kw(x)**2).sum(1);n=int(.4*SR);h=n//4;c=np.concatenate([[0],np.cumsum(y)]);p=np.array([(c[i+n]-c[i])/n for i in range(0,len(y)-n,h)]);l=lambda q:-.691+10*np.log10(q+1e-12);g=p[l(p)>-70];g=g[l(g)>l(g.mean())-10];return l(g.mean())
def master(x,target=-14.,ceil=-1.2):
    x=shelf(shelf(peq(peq(shelf(filt(x,26,'high'),55,-1.8),165,2.6,.7),760,-2.8,.6),2600,-1.6,1),7500,1.6,1);x=x*10**((target-lufs(x[:L]))/20)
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
    SEC=[0,4,7,10,12,15,17,20,22.5,25,28,31,33,37,41,45,46,50,54];print('LUFS/sec '+''.join(f'{b:5g}' for b in SEC[:-1]))
    for n,x in list(S.items())+[('MASTER',out)]:y=kw(x*M[:len(x)] if n!='MASTER' else x);print(n.ljust(9)+''.join(f'{max(-99,kb(y,p,q)):5.0f}' for p,q in zip(SEC,SEC[1:])))
    y=kw(out);print('per beat '+' '.join(f'{kb(y,b,b+1):.0f}' for b in range(54)))
    ref=[-4,-1,0,-3,-5,-7,-9,-11,-15,-24];fc=[31,63,125,250,500,1000,2000,4000,8000,16000];print('octaves  '+''.join(f'{f:6d}' for f in fc)+'   (dB re 125 Hz; ref '+' '.join(map(str,ref))+')')
    for n,a,z in[('lungs',0,4),('heart',4,7),('vessel',7,10),('river',10,12),('wood',12,15),('finger',15,17),('flower',17,20),('eye',20,22.5),('sunrise',23,25),('giants',25,28),('build',28,32.4),('drop',33,37),('drop2',37,41),('child',41,45.5),('name',46,50),('end',50,53),('ALL',0,54)]:
        x=out[int(a*B*SR):int(z*B*SR)].mean(1);F=np.abs(np.fft.rfft(x*np.hanning(len(x))))**2;q=np.fft.rfftfreq(len(x),1/SR);v=[10*np.log10(F[(q>=f/2**.5)&(q<f*2**.5)].sum()+1e-9) for f in fc];print(n.ljust(9)+''.join(f'{e-v[2]:6.1f}' for e in v))
