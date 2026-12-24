"""Traces Luca's handwriting from a photo into tools/plate/hand.json, which build.py draws the notes from.

Rarely needed: only when a note is rewritten. Needs numpy, scipy, pillow and contourpy.
    python3 tools/plate/hand.py sheet1.jpg sheet2.jpg lines1.jpg lines2.jpg sheet3.jpg sheet4.jpg
Write in dark pen on lined or plain paper, then list each word in SHEETS below: its box in the photo, and the baseline
under it. The numbers are for a photo scaled to 1999 wide. Blue ruled lines drop out by themselves.
A word on a later sheet replaces the earlier one. Each sheet has a scale, so photos taken closer up match the first one, and may have its own LEVEL if the pen came out light.
The lines photos are the circles and arrows, and sheet3 has both words and an arrow. They go in pen.json as center lines, so they can draw themselves in.
"""
import heapq,json,pathlib,sys
import numpy as np
from PIL import Image,ImageOps
from scipy import ndimage as nd
from contourpy import contour_generator

# row: y of the baseline at x=500, its slope, top and bottom of the row, then each word's left and right
SHEETS=[(1,[
 (304,.024,250,335,dict(This=(495,630),is_=(655,710),an=(725,790),approach=(800,1000),plate=(1022,1150),the=(1160,1255),chart=(1280,1410))),
 (387,.018,336,412,dict(pilots=(503,665),use=(675,776),to=(778,840),land=(858,970),in_=(990,1055),bad=(1080,1185),weather=(1203,1405))),
 (546,0,500,560,dict(hide=(505,645))),
 (711,0,665,725,dict(what=(1150,1300),is2=(1312,1375),this=(1390,1540))),
 (703,.026,668,770,dict(summers=(498,692),growing=(712,908),up=(910,985))),
 (1028,0,985,1050,dict(best=(498,615),Bay=(636,758),Area=(780,895),sunset=(932,1080),run=(1108,1195),spots=(1345,1485))),
 (1186,0,1140,1200,dict(Go=(910,990),Bears=(1000,1155))),
 (1351,0,1305,1365,dict(whats=(495,660),next=(675,805))),
]),(.74,[
 (348,-.01,295,350,dict(me=(705,830))),
 (684,-.015,620,700,dict(my=(510,612),links=(645,812))),
]),(1,[
 (1133,-.006,1085,1127,dict(best=(795,915),Bay=(945,1065),Area=(1085,1210))),
 (1215,-.003,1172,1212,dict(sunset=(790,965),run=(985,1075),spots=(1088,1250))),
]),(.85,.8,[
 (219,-.002,155,225,dict(This=(460,590),is_=(610,680),an=(705,775),approach=(790,1030),plate=(1055,1228),the=(1262,1365),chart=(1370,1530))),
 (314,-.001,268,328,dict(pilots=(465,655),use=(710,840),to=(855,935),land=(955,1095),in_=(1135,1200),bad=(1225,1350),weather=(1370,1635))),
])]
# circles and arrows: points each stroke passes through, in the order it's drawn; an arrow is its line, then its head
LINES=[dict(
 notes=[[(1171,195),(940,174),(603,228),(940,285),(1300,306),(1455,275),(1300,218),(1171,195)]],
 bears=[[(1424,1005),(1380,991),(1300,995),(1230,1015),(1187,1070),(1240,1112),(1400,1090),(1472,1055),(1420,1020),(1310,1000)]],
 to_maine=[[(693,351),(890,350)],[(877,342),(890,350),(877,355)]],
 to_mttam=[[(697,558),(804,540)],[(788,535),(804,540),(796,549)]],
 to_bears=[[(1365,615),(1022,694)],[(1029,682),(1022,694),(1043,697)]],
 to_bainn=[[(1437,751),(1069,791)],[(1077,780),(1069,791),(1100,797)]],
 to_tildn=[[(657,705),(806,1083)],[(792,1077),(806,1083),(811,1051)]],
 up=[[(1051,1003),(1110,983)],[(1099,984),(1110,983),(1107,993)]],
 left=[[(1203,1194),(1156,1219)],[(1157,1211),(1156,1219),(1170,1216)]],
 right=[[(809,1244),(845,1272)],[(843,1259),(845,1272),(831,1270)]],
),dict(
 short=[[(763,622),(856,548)],[(841,550),(856,548),(853,563)]],
 long=[[(737,716),(838,1139)],[(826,1130),(838,1139),(848,1108)]],
),dict(
 to_luca=[[(512,851),(655,806)],[(632,812),(655,806),(650,830)]],
)]
LEVEL=.72   # how dark counts as ink, as a share of the paper around it

def ink(photo):   # how light each spot is, compared with the paper around it, without the ruled lines
    im=ImageOps.exif_transpose(Image.open(photo)).convert('RGB');im=im.resize((1999*2,round(im.height*1999*2/im.width)),3)
    def shade(c):
        c=np.asarray(im)[...,c].astype(float);paper=nd.gaussian_filter(nd.percentile_filter(c[::6,::6],70,25),6)
        return nd.gaussian_filter(c/np.asarray(Image.fromarray(paper.astype('f')).resize(c.shape[::-1],1)),1.7)
    red,blue=shade(0),shade(2)
    return blue+1.1*np.clip(blue-red-.03,0,None)   # ruled lines are bluer than the pen, so lighten whatever is blue

def trace(photo,scale,*rest):
    *level,rows=rest;level=level[0] if level else LEVEL
    f=ink(photo)
    lab,n=nd.label(f<level,np.ones((3,3)));boxes=nd.find_objects(lab);dark=nd.minimum(f,lab,range(1,n+1));size=nd.sum(f<level,lab,range(1,n+1))
    out={}
    for base,slope,top,bottom,words in rows:
        for name,(x0,x1) in words.items():
            keep=[i+1 for i,(ys,xs) in enumerate(boxes) if dark[i]<level-.04 and size[i]>28 and top<=ys.start/2<=bottom and x0<=(xs.start+xs.stop)/4<=x1 and xs.stop-xs.start<460]
            m=nd.binary_dilation(np.isin(lab,keep),iterations=3);ys,xs=np.where(m);a,c,d,e=ys.min()-3,ys.max()+4,xs.min()-3,xs.max()+4
            field=np.where(m,f,1.)[a:c,d:e];d0=[]
            for line in contour_generator(z=field).lines(level):
                if len(line)<14:continue
                p=line[:-1]+(d,a);p=p/2;p[:,1]-=base+slope*(p[:,0]-500);p[:,0]-=(d+3)/2
                p=nd.gaussian_filter1d(p,1.6,axis=0,mode='wrap')*scale
                q=simplify(p,.3)
                mid=(q+np.roll(q,-1,0))/2
                d0.append(f'M{mid[-1][0]:.1f} {mid[-1][1]:.1f}'+''.join(f'Q{u[0]:.1f} {u[1]:.1f} {v[0]:.1f} {v[1]:.1f}' for u,v in zip(q,mid))+'z')
            out[name]=dict(w=round((e-d-6)/2*scale,1),d=''.join(d0).replace('.0 ',' '))
    return out

def follow(f,a,b):   # the darkest way from a to b
    pad=50;x0,y0=(int(min(a[k],b[k])*2-pad) for k in(0,1));x1,y1=(int(max(a[k],b[k])*2+pad) for k in(0,1))
    cost=(.01+np.clip(f[y0:y1,x0:x1]-.35,0,.65)**2).tolist();h,w=y1-y0,x1-x0
    s,e=((int(p[1]*2)-y0)*w+int(p[0]*2)-x0 for p in(a,b));far=[1e9]*(h*w);far[s]=0;back={};todo=[(0,s)]
    while todo:
        d,u=heapq.heappop(todo)
        if u==e:break
        if d>far[u]:continue
        y,x=divmod(u,w)
        for i,j in((0,1),(1,0),(0,-1),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
            if 0<=y+i<h and 0<=x+j<w:
                v=u+i*w+j;n=d+cost[y+i][x+j]*(1.414 if i and j else 1)
                if n<far[v]:far[v]=n;back[v]=u;heapq.heappush(todo,(n,v))
    way=[e]
    while way[-1]!=s:way.append(back[way[-1]])
    return [((u%w+x0)/2,(u//w+y0)/2) for u in way[::-1]]

def lines(photo,todo):
    f=ink(photo);out={}
    for name,strokes in todo.items():
        out[name]=[]
        for k,s in enumerate(strokes):
            p=np.array([q for a,b in zip(s,s[1:]) for q in follow(f,a,b)[1:]]);n=len(p)
            p=nd.gaussian_filter1d(p,3 if k else 8,axis=0,mode='nearest')
            out[name].append(p[np.linspace(0,n-1,max(9 if k else 12,n//40)).astype(int)].round(1).tolist())
    return out

def main(photos):
    s1,s2,l1,l2,s3,s4=photos;photos=s1,s2,s3,s4
    pathlib.Path(__file__).with_name('pen.json').write_text(json.dumps(lines(l1,LINES[0])|lines(l2,LINES[1])|lines(s3,LINES[2])))
    out={}
    for photo,sheet in zip(photos,SHEETS,strict=True):out|=trace(photo,*sheet)
    path=pathlib.Path(__file__).with_name('hand.json')
    path.write_text(json.dumps(out,indent=0));print('Wrote',path.name,len(path.read_text()))

def simplify(p,tol):
    def rec(i,j):
        if j<=i+1:return []
        v=p[j]-p[i];w=p[i+1:j]-p[i];L=np.hypot(*v)
        dist=np.abs(v[0]*w[:,1]-v[1]*w[:,0])/L if L>1e-6 else np.hypot(*w.T)
        k=int(dist.argmax());m=i+1+k
        return rec(i,m)+[m]+rec(m,j) if dist[k]>tol else ([(i+j)//2] if L>12 else [])
    p=np.vstack([p,p[:1]]);h=len(p)//2
    return p[[0]+rec(0,h)+[h]+rec(h,len(p)-1)]

if __name__=='__main__':main(sys.argv[1:])
