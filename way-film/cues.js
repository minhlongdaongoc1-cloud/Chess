// The rhythm of the film, shared by picture and score. Unit = beat (72 BPM, 1 beat = 50 frames = .8333 s). Everything on these times is HEARD: land your motion exactly on them.
export const HIT=[0,1,2,3, 4,5,6, 7,8,9,10,11, 12,13,14,15,16,17,18,19, 20,22,22.5,23, 25,26,27,28,29.5,31, 33,34,35,36,37,38,39,40, 41,42,43,44,45, 46,47,48,50];
export const BIG=[0,4,7,10,12,15,17,20,23,25,33,41,46,50];          // the loudest accents
export const HEART=[4,5,6,20,21,41,42,43,44,45];                      // heartbeat: 'lub' on these beats, 'dub' LUB+.35
export const heart=(b,k=1)=>HEART.reduce((s,h)=>{const f=(t,a,w)=>t<0?0:a*(t/.05<1?t/.05:Math.exp(-(t-.05)/w));return s+f(b-h,1,.13)+f(b-h-.35,.55,.12)},0)*k; // 0..1 contraction envelope
export const RINGS=[12,12.5,13,13.25,13.5,13.75,14,14.25,14.5,14.625,14.75,14.875]; // wood ticks: one growth ring each
export const BLOOM=[17,17.5,18,18.5,19,19.25,19.5,19.75];                 // petal layers opening (rising notes)
export const STEP=[25,26,27];                                          // the sky's legs touch the ground
export const FLAP=[33,34,35,36,37,38,39,40];                           // wing down-strokes start here
export const WALK=[42,43,44,45];                                       // the child's feet land
export const SILENCE=[32.5,33];
