"""Picks where the elevation labels sit on the hills and writes labels.json. Run after terrain.py.

Each entry in busy is (x, y, radius): a spot on the map to keep clear for other text.
"""
import re,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
from math import *
D=json.load(open(HERE/'.cache/paths.json'))['terr']
busy=[(960,740,125),(140,365,85),(260,420,80),(200,120,110),(283,214,80),(340,299,110),(374,385,80),(419,470,110),(520,430,110),(490,530,110),(640,530,110),(637,653,110),(740,600,110),(709,714,110),(950,640,170),(500,680,110),(580,780,110),(700,860,110),(183,331,80),(770,408,80),(396,640,70),(424,774,80),(260,560,100),(125,616,110),(440,895,110),(887,828,90),(930,205,100)]
out=[]
for lv,d in D:
    c=[]
    for ring in d.split('z'):
        n=[float(v) for v in re.findall(r'-?\d*\.?\d+',ring)]
        if len(n)<50:continue
        x,y=n[:2];pts=[(x,y)]
        for i in range(2,len(n)-5,6):x+=n[i+4];y+=n[i+5];pts.append((x,y))
        for i in range(3,len(pts)-3):
            a,m,b=pts[i-2],pts[i],pts[i+2]
            L=hypot(b[0]-a[0],b[1]-a[1])
            if not 34<L<120:continue
            path=sum(hypot(pts[j+1][0]-pts[j][0],pts[j+1][1]-pts[j][1]) for j in range(i-2,i+2))
            c.append((path/L,m[0],m[1],degrees(atan2(b[1]-a[1],b[0]-a[0]))))
    k=0
    for q,x,y,a in sorted(c):
        if not(60<x<1050 and 35<y<965) or any(hypot(x-u,y-v)<r for u,v,r in busy) or any(hypot(x-u,y-v)<(190 if w==lv else 60) for w,u,v,_ in out):continue
        out.append((lv,round(x,1),round(y,1),round((a+90)%180-90)));k+=1
        if k==(4 if lv<3000 else 1):break
json.dump(out,open(HERE/'labels.json','w'));print(out)
