# Bake Saira (OFL) outlines on a 3x3 width/weight master grid -> glyphs.json, so type can morph thread -> letter as raw geometry
import json
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
import pathops
D='node_modules/@fontsource-variable/saira/files/saira-%s-standard-normal.woff2'
V="AÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬBCDĐEÈÉẺẼẸÊỀẾỂỄỆFGHIÌÍỈĨỊJKLMNOÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢPQRSTUÙÚỦŨỤƯỪỨỬỮỰVWXYỲÝỶỸỴZ0123456789.,-–—&×+=→←"
WD=[50,100,125];WG=[100,472,900];GRID=[(a,b) for b in WG for a in WD]
def quads(a,c):
    for q in decomposeQuadraticSegment(a): c.append(['Q',*q[0],*q[1]])
def rec(f,ch):
    gs=f.getGlyphSet();g=f.getBestCmap()[ord(ch)];p=DecomposingRecordingPen(gs);gs[g].draw(p);c=[]
    for op,a in p.value:
        if op=='moveTo':c.append(['M',*a[0]])
        elif op=='lineTo':c.append(['L',*a[0]])
        elif op=='qCurveTo':
            if a[-1] is None:
                pts=list(a[:-1]);s=((pts[-1][0]+pts[0][0])/2,(pts[-1][1]+pts[0][1])/2);c.append(['M',*s]);a=(*pts,s)
            quads(a,c)
        elif op in('closePath','endPath'):c.append(['Z'])
    return c,gs[g].width
F={}
for sub in ['latin','latin-ext','vietnamese']:
    for w,g in GRID+[(75,800)]:F[sub,(w,g)]=instantiateVariableFont(TTFont(D%sub),{'wdth':w,'wght':g})
out={'glyphs':{},'solid':{},'solidW':{}};miss=[]
def union(f,ch):
    gs=f.getGlyphSet();n=f.getBestCmap()[ord(ch)];path=pathops.Path();gs[n].draw(path.getPen(glyphSet=gs));path.simplify(fix_winding=True);c=[]
    for op,a in path.segments:
        if op=='moveTo':c.append(['M',*a[0]])
        elif op=='lineTo':c.append(['L',*a[0]])
        elif op=='qCurveTo':
            if a[-1] is None:
                pts=list(a[:-1]);s=((pts[-1][0]+pts[0][0])/2,(pts[-1][1]+pts[0][1])/2);c.append(['M',*s]);a=(*pts,s)
            quads(a,c)
        elif op=='closePath':c.append(['Z'])
    return {'c':[[x[0]]+[round(v) for v in x[1:]] for x in c],'w':gs[n].width}
for ch in dict.fromkeys(V):
    sub=next((s for s in ['latin','latin-ext','vietnamese'] if ord(ch) in F[s,GRID[0]].getBestCmap()),None)
    if not sub:miss.append(ch);continue
    R=[rec(F[sub,c],ch) for c in GRID];ops=''.join(x[0] for x in R[0][0])
    assert all(''.join(x[0] for x in r[0])==ops for r in R),ch
    out['glyphs'][ch]={'ops':ops,'p':[[round(v) for x in r[0] for v in x[1:]] for r in R],'w':[round(r[1]) for r in R]}
    out['solid'][ch]=union(F[sub,(50,900)],ch);out['solidW'][ch]=union(F[sub,(75,800)],ch)
f=F['latin',(50,900)];out['upm']=f['head'].unitsPerEm;out['cap']=f['OS/2'].sCapHeight;out['space']=[round(F['latin',c].getGlyphSet()['space'].width) for c in GRID]
json.dump(out,open('glyphs.json','w'),separators=(',',':'),ensure_ascii=False);print(len(out['glyphs']),'missing',miss,'upm',out['upm'],'cap',out['cap'],'space',out['space'])
