# Bake variable-font outlines (4 master corners) so letters can morph width/weight as raw geometry
import json,glob
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
import pathops
D='node_modules/@fontsource-variable/archivo/files/archivo-%s-standard-normal.woff2'
TXT="ỔỐƯƠĂÊĐẠIHỌCBÁCHKHOAHÀNỘI0123456789.,HUSTCƠKHÍĐIỆNĐIỆNTỬCNTT&TRUYỀNTHÔNGHOÁ&KHOAHỌCSỰSỐNGVẬTLIỆUKINHTẾTẤNMÉTNGUYÊNKHỐISINHVIÊN–-ABCDEFGHIJKLMNOPQRSTUVWXYZ≈="
chars=sorted(set(TXT)); out={'glyphs':{},'solid':{}}
corners=[(62,300),(125,300),(62,900),(125,900)]
def rec(f,ch):
    gs=f.getGlyphSet(); g=f.getBestCmap()[ord(ch)]
    p=DecomposingRecordingPen(gs); gs[g].draw(p); c=[]
    cur=None
    for op,a in p.value:
        if op=='moveTo': c.append(['M',*a[0]])
        elif op=='lineTo': c.append(['L',*a[0]])
        elif op=='qCurveTo':
            if a[-1] is None:
                pts=list(a[:-1]); s=((pts[-1][0]+pts[0][0])/2,(pts[-1][1]+pts[0][1])/2)
                c.append(['M',*s]); a=(*pts,s)
            for q in decomposeQuadraticSegment(a): c.append(['Q',*q[0],*q[1]])
        elif op=='closePath' or op=='endPath': c.append(['Z'])
    return c,gs[g].width
fonts={}
for sub in ['latin','latin-ext','vietnamese']:
    for cn in corners+[(100,900),(110,900)]:
        f=TTFont(D%sub); f=instantiateVariableFont(f,{'wdth':cn[0],'wght':cn[1]}); fonts[sub,cn]=f
miss=[]
for ch in chars:
    sub=next((s for s in ['latin','latin-ext','vietnamese'] if ord(ch) in fonts[s,corners[0]].getBestCmap()),None)
    if not sub: miss.append(ch); continue
    R=[rec(fonts[sub,c],ch) for c in corners]
    ops=''.join(x[0] for x in R[0][0])
    assert all(''.join(x[0] for x in r[0])==ops for r in R),ch
    out['glyphs'][ch]={'ops':ops,'p':[[round(v) for x in r[0] for v in x[1:]] for r in R],'w':[r[1] for r in R]}
    # clean unions for extrusion / outlines
    f=fonts[sub,(110,900)]; gs=f.getGlyphSet(); path=pathops.Path(); gs[f.getBestCmap()[ord(ch)]].draw(path.getPen(glyphSet=gs)); path.simplify(fix_winding=True)
    c=[]
    for op,a in path.segments:
        if op=='moveTo':c.append(['M',*a[0]])
        elif op=='lineTo':c.append(['L',*a[0]])
        elif op=='qCurveTo':
            for q in decomposeQuadraticSegment(a): c.append(['Q',*q[0],*q[1]])
        elif op=='closePath':c.append(['Z'])
    out['solid'][ch]={'c':[[x[0]]+[round(v) for v in x[1:]] for x in c],'w':gs[f.getBestCmap()[ord(ch)]].width}
f=fonts['latin',corners[2]]; out['upm']=f['head'].unitsPerEm; out['cap']=f['OS/2'].sCapHeight
json.dump(out,open('glyphs.json','w'),separators=(',',':'),ensure_ascii=False); print(len(out['glyphs']),'missing',miss,out['upm'],out['cap'])
