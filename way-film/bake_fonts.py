# Bake Fraunces (SIL OFL) for the film: soft cut (SOFT 100, WONK 0), 3 optical sizes x 3 weights as compatible outlines -> glyphs.json.
# Every contour is tagged base or tone/vowel mark (h huyen, s sac, o hoi, g nga, n nang, m mu, b breve, t i-dot) because in this film the marks are living things.
# Also writes fonts/way-{italic,roman}-{latin,vietnamese}.woff2 (weight axis only) for captions.
import json,os,unicodedata,itertools
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
import pathops
D='node_modules/@fontsource-variable/fraunces/files/fraunces-%s-full-%s.woff2'
low="aàáảãạăằắẳẵặâầấẩẫậbcdđeèéẻẽẹêềếểễệfghiìíỉĩịjklmnoòóỏõọôồốổỗộơờớởỡợpqrstuùúủũụưừứửữựvwxyỳýỷỹỵz"
CH=dict.fromkeys(low+low.upper()+"0123456789.,:;–-’'&+°%!?")
COPY=["tường","trường","Ngôi trường","không tường","toán học","âm nhạc","hàng không","lịch sử","kiến trúc","thời trang","truyền thông","rừng","rưng","bạn","Đại học","Nature’s Way","Việt Nam","137,5°","138,5°","137,1°","144°","135°","120°","180°","1010","1428","1945","1975","2026","Way","Nature"]
OP=[144,40,9];WG=[100,472,900];GRID=[(o,w) for w in WG for o in OP];SUBS=['latin','latin-ext','vietnamese']
CODE={0x300:'h',0x301:'s',0x309:'o',0x303:'g',0x323:'n',0x302:'m',0x306:'b'}
F={(s,g):instantiateVariableFont(TTFont(D%(s,'normal')),{'opsz':g[0],'wght':g[1],'SOFT':100,'WONK':0}) for s in SUBS for g in GRID}
def quads(a,c):
    for q in decomposeQuadraticSegment(a):c.append(['Q',*q[0],*q[1]])
def conv(segs):
    c=[]
    for op,a in segs:
        if op=='moveTo':c.append(['M',*a[0]])
        elif op=='lineTo':c.append(['L',*a[0]])
        elif op=='qCurveTo':
            if a[-1] is None:
                p=list(a[:-1]);s=((p[-1][0]+p[0][0])/2,(p[-1][1]+p[0][1])/2);c.append(['M',*s]);a=(*p,s)
            quads(a,c)
        elif op in('closePath','endPath'):c.append(['Z'])
    return c
def rec(f,ch):
    gs=f.getGlyphSet();g=f.getBestCmap()[ord(ch)];p=DecomposingRecordingPen(gs);gs[g].draw(p);return conv(p.value),gs[g].width
def split(c):
    o=[]
    for x in c:
        if x[0]=='M':o.append([])
        o[-1].append(x)
    return o
def bb(k):
    X=[v for x in k for v in x[1::2]];Y=[v for x in k for v in x[2::2]];return min(X),min(Y),max(X),max(Y)
def tag(ch,cs,xh,cap):
    marks=[CODE[ord(m)] for m in unicodedata.normalize('NFD',ch) if ord(m) in CODE];b=[bb(k) for k in cs];T=['']*len(cs);top=cap if ch.isupper() else xh
    if 'n' in marks:
        i=min(range(len(cs)),key=lambda i:b[i][3]);assert b[i][3]<=30,(ch,b);T[i]='n'
    up=[m for m in marks if m!='n'];cand=sorted([i for i in range(len(cs)) if not T[i] and b[i][1]>top*.98 or (not T[i] and up and b[i][1]>top*.86 and b[i][3]>top*1.12 and b[i][2]-b[i][0]<560)],key=lambda i:-(b[i][2]-b[i][0]))
    if len(up)==2:
        assert len(cand)>=2,(ch,up,b);T[cand[0]]=[m for m in up if m in'mb'][0];T[cand[1]]=[m for m in up if m not in'mb'][0]
    elif len(up)==1:
        assert cand,(ch,up,b);T[cand[0]]=up[0]
    if ch in'ijị' :
        r=[i for i in cand if not T[i]];assert r,(ch,b);T[r[0]]='t'
    return T
def union(cs):
    path=pathops.Path();pen=path.getPen()
    for k in cs:
        for x in k:
            a=x[1:]
            if x[0]=='M':pen.moveTo((a[0],a[1]))
            elif x[0]=='L':pen.lineTo((a[0],a[1]))
            elif x[0]=='Q':pen.qCurveTo((a[0],a[1]),(a[2],a[3]))
            else:pen.closePath()
    path.simplify(fix_winding=True);return [[x[0]]+[round(v) for v in x[1:]] for x in conv(path.segments)]
def kern(f,l,r):
    cm=f.getBestCmap();v=0
    if ord(l) not in cm or ord(r) not in cm or 'GPOS' not in f:return 0
    a,b=cm[ord(l)],cm[ord(r)];G=f['GPOS'].table;ids=sorted({i for fr in G.FeatureList.FeatureRecord if fr.FeatureTag=='kern' for i in fr.Feature.LookupListIndex})
    for i in ids:
        for s in G.LookupList.Lookup[i].SubTable:
            if s.LookupType==9:s=s.ExtSubTable
            if s.LookupType!=2 or a not in s.Coverage.glyphs:continue
            if s.Format==1:
                h=[p for p in s.PairSet[s.Coverage.glyphs.index(a)].PairValueRecord if p.SecondGlyph==b]
                if h:v+=getattr(h[0].Value1,'XAdvance',0) or 0;break
            else:
                q=s.Class1Record[s.ClassDef1.classDefs.get(a,0)].Class2Record[s.ClassDef2.classDefs.get(b,0)].Value1;v+=(getattr(q,'XAdvance',0) or 0) if q else 0;break
    return v
f0=F['latin',(40,900)];xh=f0['OS/2'].sxHeight;cap=f0['OS/2'].sCapHeight;out={'upm':f0['head'].unitsPerEm,'cap':cap,'xh':xh,'glyphs':{},'solid':{},'kern':{}};miss=[]
for ch in CH:
    s=next((s for s in SUBS if ord(ch) in F[s,GRID[0]].getBestCmap()),None)
    if not s:miss.append(ch);continue
    R=[rec(F[s,g],ch) for g in GRID];ops=''.join(x[0] for x in R[0][0])
    if any(''.join(x[0] for x in r[0])!=ops for r in R):print('incompatible',ch);continue
    cs=split(R[7][0]);T=tag(ch,cs,xh,cap)
    out['glyphs'][ch]={'ops':ops,'m':T,'p':[[round(v) for x in r[0] for v in x[1:]] for r in R],'w':[round(r[1]) for r in R]}
    parts={'':[k for k,t in zip(cs,T) if not t]}
    for k,t in zip(cs,T):
        if t:parts.setdefault(t,[]).append(k)
    out['solid'][ch]={'w':round(R[7][1]),'c':{t:union(v) for t,v in parts.items() if v}}
base=lambda c:{'đ':'d','Đ':'D'}.get(c,unicodedata.normalize('NFD',c)[0])
for a,b in {p for w in COPY for p in itertools.pairwise(w)}:
    k=[kern(F['latin',g],base(a),base(b)) for g in GRID]
    if any(k):out['kern'][a+b]=k
out['space']=[round(F['latin',g].getGlyphSet()['space'].width) for g in GRID]
json.dump(out,open('glyphs.json','w'),separators=(',',':'),ensure_ascii=False);print(len(out['glyphs']),'missing',miss,'upm',out['upm'],'cap',cap,'xh',xh,'space',out['space'],'kern',{k:v[7] for k,v in out['kern'].items()})
os.makedirs('fonts',exist_ok=True)
for st,n in(('italic','italic'),('normal','roman')):
    for s in('latin','vietnamese'):
        f=instantiateVariableFont(TTFont(D%(s,st)),{'opsz':36,'SOFT':100,'WONK':0});f.flavor='woff2';f.save(f'fonts/way-{n}-{s}.woff2')
