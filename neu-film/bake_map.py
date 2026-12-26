# Vietnam outline (Natural Earth 10m, public domain) + Hoang Sa / Truong Sa features placed by coordinates -> vn.json (lon,lat)
import json
d=json.load(open('node_modules/world-atlas/countries-10m.json'));s=d['transform']['scale'];t=d['transform']['translate']
def arc(i):
    a=d['arcs'][~i if i<0 else i];x=y=0;o=[]
    for p in a:x+=p[0];y+=p[1];o.append((x*s[0]+t[0],y*s[1]+t[1]))
    return o[::-1] if i<0 else o
g=next(g for g in d['objects']['countries']['geometries'] if g['properties']['name']=='Vietnam');P=[]
for poly in g['arcs']:
    r=[]
    for i in poly[0]:
        a=arc(i);r+=a if not r else a[1:]
    P.append([[round(x,4),round(y,4)] for x,y in r])
P.sort(key=len,reverse=True)
HS=[('Phú Lâm',112.339,16.834),('Hoàng Sa',111.608,16.536),('Tri Tôn',111.202,15.787),('Linh Côn',112.733,16.667),('Bông Bay',112.52,16.05),('Đá Bắc',111.50,17.083),('Quang Ảnh',111.508,16.447),('Đảo Cây',112.269,16.978),('Quang Hoà',111.71,16.45),('Duy Mộng',111.742,16.465),('Hữu Nhật',111.586,16.505)]
TS=[('Trường Sa',111.920,8.645),('Song Tử Tây',114.331,11.429),('Song Tử Đông',114.354,11.454),('Nam Yết',114.365,10.18),('Sinh Tồn',114.329,9.886),('Sơn Ca',114.479,10.376),('Phan Vinh',113.70,8.967),('An Bang',112.920,7.891),('Thuyền Chài',113.30,8.17),('Đá Tây',112.2,8.85),('Ba Bình',114.366,10.377),('Thị Tứ',114.284,11.053),('Loại Ta',114.42,10.67),('Vĩnh Viễn',115.80,10.73),('Đá Lát',111.67,8.67),('Tốc Tan',114.05,8.82),('Núi Le',114.2,8.72),('Tiên Nữ',114.65,8.86),('Cô Lin',114.255,9.77),('Len Đao',114.37,9.78)]
json.dump({'poly':P,'hoangsa':HS,'truongsa':TS},open('vn.json','w'),ensure_ascii=False,separators=(',',':'))
print([len(p) for p in P][:12],min(x for p in P for x,_ in p),max(x for p in P for x,_ in p),min(y for p in P for _,y in p),max(y for p in P for _,y in p))
