"""Redraws the map background, files/bay-terrain.svg. Only needed if the map area or shading changes.

    python3 -m venv /tmp/plate && /tmp/plate/bin/pip install numpy pillow scipy contourpy shapely
    /tmp/plate/bin/python tools/plate/terrain.py

Downloads elevation (AWS Terrain Tiles) and water shapes (US Census TIGERweb, kept in .cache).
If the hills move, run labels.py and then build.py after this.
"""
import io,json,urllib.parse,urllib.request,numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];CACHE=HERE/'.cache';CACHE.mkdir(exist_ok=True)
def water():
    c=CACHE/'water.json'
    if c.exists():return json.loads(c.read_text())
    u="https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Hydro/MapServer"
    L=json.load(urllib.request.urlopen(u+"?f=json",timeout=40))['layers']
    lid=[l['id'] for l in L if 'Areal' in l['name']][0]
    F=[];off=0
    while True:
        q=dict(where="AREAWATER>400000",geometry="-123.2,37.15,-121.5,38.4",geometryType="esriGeometryEnvelope",inSR=4326,outSR=4326,spatialRel="esriSpatialRelIntersects",outFields="NAME,AREAWATER",returnGeometry="true",maxAllowableOffset=0.0004,geometryPrecision=5,resultOffset=off,f="geojson")
        d=json.load(urllib.request.urlopen(u+f"/{lid}/query?"+urllib.parse.urlencode(q),timeout=60))
        if 'features' not in d:print(d);break
        F+=d['features'];off+=len(d['features'])
        if not d['features'] or not (d.get('exceededTransferLimit') or d.get('properties',{}).get('exceededTransferLimit')):break
    c.write_text(json.dumps(F));return F
from math import *
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
from contourpy import contour_generator
W,H=1116,1010; LA1=38.10; LO0=-122.72; K=16.89*111.2; KX=K*cos(radians(37.8))
X=lambda lo:(lo-LO0)*KX; Y=lambda la:(LA1-la)*K
def tx(lo,z): return (lo+180)/360*2**z*256
def ty(la,z): return (1-asinh(tan(radians(la)))/pi)/2*2**z*256
def mosaic(z,lo0,lo1,la0,la1):
    x0,x1=int(tx(lo0,z)//256),int(tx(lo1,z)//256);y0,y1=int(ty(la1,z)//256),int(ty(la0,z)//256)
    def g(t):
        u=f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png"
        a=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=60).read())).convert('RGB')).astype(float)
        return t,(a[...,0]*256+a[...,1]+a[...,2]/256-32768)*3.28084
    M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256))
    with ThreadPoolExecutor(12) as e:
        for (a,b),d in e.map(g,[(a,b) for a in range(x0,x1+1) for b in range(y0,y1+1)]):
            M[(b-y0)*256:(b-y0+1)*256,(a-x0)*256:(a-x0+1)*256]=d
    return M,x0*256,y0*256
z=12;M,ox,oy=mosaic(z,-122.76,-121.92,37.52,38.13)
lo=LO0+np.arange(-6,W+7,1.5)/KX; la=LA1-np.arange(-6,H+7,1.5)/K
tyv=np.array([ty(a,z) for a in la])-oy; txv=tx(lo,z)-ox
gy,gx=np.meshgrid(tyv,txv,indexing='ij')
G=map_coordinates(gaussian_filter(M,5),[gy,gx],order=1)
G=gaussian_filter(G,2.6)
xs=np.arange(-6,W+7,1.5);ys=np.arange(-6,H+7,1.5)
G[0,:]=G[-1,:]=-9;G[:,0]=G[:,-1]=-9
v=G[8:-8,8:-8];j,i=np.unravel_index(v.argmax(),v.shape);print('highest',v.max(),LA1-ys[j+8]/K,LO0+xs[i+8]/KX)
def dp(p,e):
    if len(p)<3:return p
    a,b=p[0],p[-1];d=b-a;n=hypot(*d)
    q=np.abs(d[0]*(p[:,1]-a[1])-d[1]*(p[:,0]-a[0]))/n if n>1e-6 else np.hypot(*(p-a).T)
    i=int(q.argmax())
    return np.vstack([dp(p[:i+1],e)[:-1],dp(p[i:],e)]) if q[i]>e else np.array([a,b])
def smooth(p):  # closed Catmull-Rom to bezier
    p=p[:-1];n=len(p);s=f"M{p[0][0]:.1f} {p[0][1]:.1f}"
    for i in range(n):
        a,b,c,d=p[i-1],p[i],p[(i+1)%n],p[(i+2)%n];u=b+(c-a)/6;v=c-(d-b)/6
        s+="c"+" ".join(f"{t:.1f}" for t in(*(u-b),*(v-b),*(c-b)))
    return s+"z"
area=lambda p:abs(np.dot(p[:-1,0],p[1:,1])-np.dot(p[1:,0],p[:-1,1]))/2
out=[]
for lv in(500,1000,2000,3000,4000):
    L=[l for l in contour_generator(xs,ys,G).lines(lv) if area(l)>(220 if lv<3000 else 60)]
    d="".join(smooth(dp(l,.55)) for l in L);out.append((lv,d));print(lv,len(L),len(d))

json.dump(dict(terr=out),open(CACHE/'paths.json','w'))
from shapely.geometry import shape,box
from shapely.ops import unary_union,transform
P=lambda g:transform(lambda x,y,z=None:(X(np.asarray(x)),Y(np.asarray(y))),g)
W0=unary_union([P(shape(f['geometry'])).buffer(.6) for f in water() if f['geometry']]).buffer(-.6)
W0=W0.intersection(box(-15,-15,W+15,H+15)).buffer(-.5).buffer(.5).simplify(.45)
from shapely.geometry import Polygon
off=[(-123.1,37.975),(-122.80,37.975),(-122.72,37.88),(-122.62,37.82),(-122.55,37.79),(-122.535,37.70),(-122.53,37.60),(-122.53,37.50),(-122.49,37.46),(-122.465,37.42),(-122.46,37.3),(-123.1,37.3)]
W0=unary_union([W0,Polygon([(X(a),Y(b)) for a,b in off]).intersection(box(-15,-15,W+15,H+15))]).simplify(.3)
d=''
for g in getattr(W0,'geoms',[W0]):
    if g.area<60:continue
    for r in [g.exterior,*[i for i in g.interiors if abs(shape({'type':'Polygon','coordinates':[list(i.coords)]}).area)>12]]:
        c=list(r.coords)[:-1];d+='M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in c)+'z'
col={500:'#f9e9e0',1000:'#f3d8ca',2000:'#eac2ae',3000:'#dfa991',4000:'#d2917a'}
svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><g stroke="#c5775a" stroke-width="1.1" stroke-linejoin="round">'+"".join(f'<path fill="{col[l]}" d="{p}"/>' for l,p in out)+f'</g><path fill="#d6effb" fill-rule="evenodd" stroke="#6f93ab" stroke-width="1.1" stroke-linejoin="round" d="{d}"/></svg>'
(ROOT/'files/bay-terrain.svg').write_text(svg);print('svg',len(svg),'water',len(d))
