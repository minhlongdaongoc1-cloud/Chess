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
# every Vietnamese mark that lands has its own tiny bamboo tap (times read from the scene code), in the harmony of its beat; high marks tap high, the nang dot taps low
def tap(b,m,p=0,g=1.,w=0):
    put('wood',b,trung(m,.32),.21*g,p,rev=.35);put('wood',b,clack(2100 if m>72 else 900,.05,1.),.15*g,p,rm=.3)
    if w:put('water',b,plip(700,2600,.18),w,p,rev=.4)
for b,m,p,g in((12.57,83,-.35,1.1),(13.06,78,.3,1.),(13.13,83,.4,1.1),(1.07,81,-.3,1.),(2.05,74,.35,1.),(2.12,81,.45,1.),(2.17,86,.55,1.),(4.07,82,-.5,1.),(4.13,86,-.45,.9),(5.09,86,.55,1.),(7.13,57,-.4,1.3),(7.19,86,.4,1.),(10.69,90,.5,1.),
    (23.07,86,.3,1.),(23.12,90,.4,1.),(25.24,83,-.3,1.),(28.13,84,.3,1.),(28.23,79,.45,.9),(29.62,81,-.35,1.),(29.70,86,.4,1.),(31.21,86,.4,1.),(33.31,84,-.35,1.1),(34.31,77,.4,1.1),
    (41.56,81,.3,.8),(41.60,84,.4,.8),(41.64,77,.5,.8),(42.59,79,.3,.8),(42.63,74,.4,.8),(42.67,81,.55,.8),(44.12,82,.2,1.1),(44.15,86,.3,1.1),(44.27,89,.5,1.1)):tap(b,m,p,g)
tap(31.12,79,-.35,1.,.34)                                   # the huyen of "long" leaps out of the river
# the camera flies through the letters of the hill and of the mountain side; the letters on the wing let go as leaves
pre(29.43,.34,240,2300,.62,-.3);pre(30.93,.34,260,2500,.68,.3);put('water',36.0,rustle(.75,1.,.2),.42,.3,rev=.3)
