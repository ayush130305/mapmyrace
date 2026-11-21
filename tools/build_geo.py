import json,sys,math,hashlib
from shapely.geometry import LineString,Polygon,Point,box,MultiPolygon
from shapely.ops import linemerge,polygonize,unary_union,nearest_points
S=sys.argv[1]
E=json.load(open(f'{S}/osm/osm.json'))['elements']
T=json.load(open(f'{S}/track.json'))
LAT0=18.962; LON0=72.8195; KX=math.cos(math.radians(LAT0))*111320; KY=110574
P=lambda lat,lon:((lon-LON0)*KX,-(lat-LAT0)*KY)  # x east, z south
BB=(18.918,72.798,19.006,72.842)
x0,z1=P(BB[0],BB[1]); x1,z0=P(BB[2],BB[3])
frame=box(x0,z0,x1,z1)
def geom(e): return [P(g['lat'],g['lon']) for g in e.get('geometry',[]) if g]
R=lambda c:[round(c[0],1),round(c[1],1)]
# --- land from coastline
coast=[LineString(geom(e)) for e in E if e.get('tags',{}).get('natural')=='coastline' and len(e.get('geometry',[]))>1]
merged=linemerge(coast)
lines=list(merged.geoms) if hasattr(merged,'geoms') else [merged]
clipped=[l.intersection(frame) for l in lines]
segs=[]
for c in clipped:
    if c.is_empty: continue
    segs+= list(c.geoms) if hasattr(c,'geoms') else [c]
faces=list(polygonize(unary_union(segs+[frame.exterior])))
def is_land(poly):
    pt=poly.representative_point(); best=None
    for l in lines:
        d=l.distance(pt)
        if best is None or d<best[0]: best=(d,l)
    l=best[1]; s=l.project(pt); a=l.interpolate(max(s-1,0)); b=l.interpolate(min(s+1,l.length))
    cr=(b.x-a.x)*(pt.y-a.y)-(b.y-a.y)*(pt.x-a.x)
    # in x-east,z-south (y flipped) coords left/right swap: land is on left in lat/lon => cr>0 means right here
    return cr>0
SEA=[Point(*P(18.955,72.7995)),Point(*P(18.99,72.800)),Point(*P(18.945,72.812)),Point(*P(18.925,72.800))]
LANDPT=Point(*P(18.962,72.8195))
land=[f for f in faces if (not is_land(f)) and f.area>5000]
assert any(f.contains(LANDPT) for f in land)
for f in faces: print('face',round(f.area/1e6,2),is_land(f),[f.contains(s) for s in SEA])
print('faces',len(faces),'land',len(land),'land area km2',round(sum(f.area for f in land)/1e6,2))
landU=unary_union(land).simplify(2)
def polys(g): return list(g.geoms) if hasattr(g,'geoms') else [g]
LAND=[[ [R(c) for c in p.exterior.coords][:-1], [[R(c) for c in i.coords][:-1] for i in p.interiors] ] for p in polys(landU) if p.area>500]
# --- areas
AREAS=[]
for e in E:
    t=e.get('tags',{}); 
    if 'building' in t or 'highway' in t or e['type']!='way': continue
    k=None
    if t.get('leisure') in ('park','garden','stadium') or t.get('landuse') in ('grass','recreation_ground') or t.get('natural') in ('wood','scrub'): k='park'
    if t.get('leisure')=='pitch': k='pitch'
    if t.get('natural') in ('sand','beach'): k='sand'
    if t.get('natural')=='water': k='water'
    if not k: continue
    g=geom(e)
    if len(g)<4 or g[0]!=g[-1]: continue
    p=Polygon(g).simplify(1.5)
    if not p.is_valid or p.area<150: continue
    p=p.intersection(frame)
    for q in polys(p):
        if q.geom_type=='Polygon' and q.area>150: AREAS.append(dict(k=k,p=[R(c) for c in q.exterior.coords][:-1],n=t.get('name') if q.area>20000 else None))
# --- buildings
B=[]
for e in E:
    t=e.get('tags',{})
    if 'building' not in t: continue
    g=geom(e)
    if len(g)<4: continue
    p=Polygon(g)
    if not p.is_valid: p=p.buffer(0)
    if p.geom_type!='Polygon' or p.area<20: continue
    p=p.simplify(0.8)
    h=None
    try:
        if 'height' in t: h=float(str(t['height']).split()[0].replace('m',''))
        elif 'building:levels' in t: h=float(t['building:levels'])*3.3
    except: h=None
    if not h:
        r=int(hashlib.md5(str(e['id']).encode()).hexdigest()[:4],16)/65535
        h=7+r*14 if p.area<600 else 12+r*16
    h=max(3,min(h,320))
    B.append([[R(c) for c in p.exterior.coords][:-1],round(h,1)])
# --- roads
W={'motorway':14,'trunk':13,'primary':12,'secondary':9,'tertiary':7,'motorway_link':7,'trunk_link':7,'primary_link':6,'residential':4.5,'unclassified':4.5}
ROADS=[];RAIL=[];TUN=[];NAMED=[]
for e in E:
    t=e.get('tags',{})
    if t.get('railway')=='rail':
        if t.get('tunnel')!='yes': RAIL.append([R(c) for c in LineString(geom(e)).simplify(1.5).coords])
        continue
    hw=t.get('highway')
    if hw not in W: continue
    ls=LineString(geom(e)).simplify(1.2)
    tun=t.get('tunnel') in ('yes','building_passage')
    br=t.get('bridge')=='yes' or (t.get('layer','0').lstrip('-').isdigit() and int(t.get('layer','0'))>0)
    ROADS.append(dict(w=W[hw],c=[R(c) for c in ls.coords],t=1 if tun else 0,b=1 if br else 0))
    if tun: TUN.append(ls)
    if t.get('name') and hw in ('motorway','trunk','primary','secondary','tertiary'): NAMED.append((ls,t['name']))
# --- track
pts=T['pts']; tr=[]
for i,p in enumerate(pts):
    x,z=P(p['lat'],p['lon']); tr.append([round(x,1),round(z,1),round(p['d'],1),p['t']])  # no heart rate or altitude kept
# tunnel flag per track point
tunU=unary_union([l.buffer(30) for l in TUN]) if TUN else None
pass
tr2=[r for i,r in enumerate(tr) if i%2==0 or r==tr[-1]]
# km markers with nearest named road
KM=[]
for m in T['km']:
    x,z=P(m['lat'],m['lon']); pt=Point(x,z)
    best=min(NAMED,key=lambda a:a[0].distance(pt)) if NAMED else None
    KM.append(dict(k=m['k'],x=round(x,1),z=round(z,1),t=m['t'],road=best[1] if best and best[0].distance(pt)<60 else None,tun=1 if tunU is not None and tunU.contains(pt) else 0))
print('buildings',len(B),'roads',len(ROADS),'areas',len(AREAS))
for k in KM: print(k['k'],k['road'],k['tun'])
json.dump(dict(frame=[R((x0,z0)),R((x1,z1))],land=LAND,areas=AREAS,bld=B,roads=ROADS,rail=RAIL,track=tr2,km=KM,start=T['pts'][0]['t']),open(f'{S}/geo.json','w'),separators=(',',':'))
import os; print('geo.json KB',os.path.getsize(f'{S}/geo.json')//1024)
