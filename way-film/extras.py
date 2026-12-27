# Small sounds locked to what the finished picture really shows (run by music.py; uses the instruments of synth.py).
def buzz(d,a=205,b=160):   # a ladybird flying past
    t=tt(d);ph=np.cumsum(a+(b-a)*t/d+9*np.sin(2*pi*3.1*t))/SR;return filt((ph%1)*2-1,[320,4200],'band')*np.sin(np.clip(t/d,0,1)*pi)**.7*(1+.35*np.sin(2*pi*31*t))*.5
def flutter(d,r0=26,r1=11):   # a two-winged dipterocarp seed spinning down
    t=tt(d);r=np.cumsum(r0+(r1-r0)*t/d)/SR;return filt(noise(d),[800,5200],'band')*(.5+.5*np.cos(2*pi*r))**2*np.linspace(.15,1,len(t))*.9
def land(b,m,p,g=1.):put('wood',b,trung(m,.5),.42*g,p,rev=.35);put('wood',b,clack(1700,.08,1.),.30*g,p,rm=.3)
# the name: apostrophe leaf 47.0, ladybird on the i 49.0, winged seed = ^ of ê 49.5
put('water',46.45,rustle(.46,.9,.7),.34,-.1,rev=.2);land(47,86,-.05)
put('water',48.42,st(buzz(.50),np.array([.8,-.25])),.30,rev=.15);land(49,88,-.3)
put('water',49.02,st(flutter(.42),np.array([-.05,-.22])),.42,rev=.2);land(49.5,90,-.22)
