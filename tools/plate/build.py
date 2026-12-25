"""Draws the approach plate and writes index.html.

    python3 tools/plate/build.py

page.tpl holds the text of the page: heading, links, briefing strip, notes, speed table.
This file draws the MSA circle, map, side view and minimums. Needs only Python 3.
"""
import json
from math import *
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def T(x,y,s,t,c='',a='start',r=None,e=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{s}"'+(f' class="{c}"' if c else '')+(f' text-anchor="{a}"' if a!='start' else '')+(f' transform="rotate({r:.1f} {x:.1f} {y:.1f})"' if r is not None else '')+f'{e}>{t}</text>'
def apt(p,r=8,c='apt',col='#000'):
    x,y=p;s=f'<g class="{c}" stroke="{col}" stroke-width="{r*.36:.1f}"><circle cx="{x}" cy="{y}" r="{r}" fill="#fefefe"/>'
    for i in range(8):
        a=i*pi/4;s+=f'<path stroke-width="{r*.55:.1f}" d="M{x+cos(a)*r:.1f} {y+sin(a)*r:.1f}L{x+cos(a)*r*1.42:.1f} {y+sin(a)*r*1.42:.1f}"/>'
    return s+'</g>'
def leg(a,b,w,txt,sub,fs,dash='',g0=15,g1=15,at=.5,side=1,arrow=True):
    L=hypot(b[0]-a[0],b[1]-a[1]);ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L;an=degrees(atan2(uy,ux))
    gap=len(txt)*fs*.33+5;m=L*at;pt=lambda d,o=0:(a[0]+ux*d-uy*o,a[1]+uy*d+ux*o)
    d=f' stroke-dasharray="{dash}"' if dash else ''
    p=lambda q:f'{q[0]:.1f} {q[1]:.1f}'
    ah=m+gap+fs*1.25
    s=f'<g stroke="#000" stroke-width="{w}"{d}><path d="M{p(pt(g0))}L{p(pt(m-gap))}"/><path d="M{p(pt(m+gap))}L{p(pt(L-g1))}"/></g>'
    s+=f'<path d="M{p(pt(ah))}L{p(pt(ah-fs*1.05,fs*.24))}L{p(pt(ah-fs*.85))}L{p(pt(ah-fs*1.05,-fs*.24))}z"/>'
    c=pt(m,fs*.36);s+=T(*c,fs,txt,'fix','middle',an)
    k=pt(m-gap-fs*1.0 if at>.45 else m+gap+fs*2,(fs*.95) if side>0 else -fs*.3)
    if sub:s+=T(*k,round(fs*.68),sub,'','middle',an)
    return s
def wedge(a,b,w=5,k=1):
    # k: how far along the wedge narrows to a plain line
    c=(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k)
    L=hypot(b[0]-a[0],b[1]-a[1]);nx,ny=-(b[1]-a[1])/L*w,(b[0]-a[0])/L*w
    return f'<path d="M{a[0]+nx:.1f} {a[1]+ny:.1f}L{c[0]+nx*.2:.1f} {c[1]+ny*.2:.1f}L{b[0]+nx*.2:.1f} {b[1]+ny*.2:.1f}L{b[0]-nx*.2:.1f} {b[1]-ny*.2:.1f}L{c[0]-nx*.2:.1f} {c[1]-ny*.2:.1f}L{a[0]-nx:.1f} {a[1]-ny:.1f}z"/>'
MO=dict(I='..',L='.-..',W='.--',C='-.-.',O='---',A='.-',K='-.-',S='...',U='..-')
def morse(x,y,s,u):
    o=''
    for ch in s:
        for k in MO[ch]:
            w=u if k=='.' else 3*u;o+=f'<path d="M{x:.1f} {y}h{w}"/>';x+=w+u
        x+=2.4*u
    return f'<g stroke="#000" stroke-width="{u}">{o}</g>'
def peak(x,y,t,fs,dx=8,dy=None,a='start'):
    return f'<circle cx="{x}" cy="{y}" r="{fs*.19:.1f}"/>'+T(x+dx,y+(fs*.4 if dy is None else dy),fs,t,a=a)
KY=16.89*111.2;KX=KY*cos(radians(37.8))
px=lambda la,lo:((lo+122.72)*KX,(38.10-la)*KY)
def dst(b,d,p=(37.8719,-122.2585)):
    a,o,b,d=radians(p[0]),radians(p[1]),radians(b),radians(d/60)
    a2=asin(sin(a)*cos(d)+cos(a)*sin(d)*cos(b));return degrees(a2),degrees(o+atan2(sin(b)*sin(d)*cos(a),cos(d)-sin(a)*sin(a2)))
THR=(37.7200,-122.2422)
FX=dict(BAINN=dst(310,3,THR),BEARS=dst(310,6,THR),SIMMS=dst(310,12.1,THR));FX['SNRAF']=dst(332,8.6,FX['SIMMS']);FX['MAINE']=dst(332,12.4,FX['SIMMS'])
FP={k:px(*v) for k,v in FX.items()};TH=px(*THR);RE=px(37.7015,-122.2143);SAU=(37.8553,-122.5228);SV=px(*SAU);OC=px(*dst(320,4.6,SAU))   # MTTAM is on the Sausalito VOR's 303 radial (320 true; VORs here are set to 17E)
def tri(p,r=9):x,y=p;return f'<path class="sym" d="M{x:.1f} {y-r*1.15:.1f}L{x+r:.1f} {y+r*.6:.1f}H{x-r:.1f}z" fill="#fefefe" stroke="#000" stroke-width="2.4"/>'
def star(p,r=15):
    # GPS waypoint, traced from Jeppesen's Stafford, Virginia ILS (KRMN); triangles are fixes a VOR or localizer can find
    x,y=p;i=r*.235;return '<path class="sym" d="M'+'L'.join(f'{x+a*r:.1f} {y+b*r:.1f}L{x+c*i:.1f} {y+d*i:.1f}' for a,b,c,d in((0,-1,1,-1),(1,0,1,1),(0,1,-1,1),(-1,0,-1,-1)))+'z" fill="#fefefe" stroke="#000" stroke-width="1.8" stroke-linejoin="miter"/>'
def fix(k,inner):return star(FP[k])+inner
def arrow(p,an,L=32,h=7.5):return f'<path transform="translate({p[0]:.1f} {p[1]:.1f}) rotate({an:.1f})" d="M0 0L{-L} {h}L{-L*.8:.1f} 0L{-L} {-h}z"/>'
RW=[((37.730499,-122.222),(37.724815,-122.204709)),((37.728699,-122.225998),(37.722301,-122.206001)),((37.740299,-122.223),(37.731363,-122.219674)),((37.720063,-122.242115),(37.701493,-122.214258))]
def rose(p,R,w=1):
    x,y=p;ri=R*.6;d=tz='';e=radians(5)
    for k in range(12):
        a=radians(k*30+17);n=R-ri if k%3==0 else R*.175
        tz+=f'M{x+sin(a-e)*ri:.1f} {y-cos(a-e)*ri:.1f}L{x+sin(a)*(ri+R*.125):.1f} {y-cos(a)*(ri+R*.125):.1f}L{x+sin(a+e)*ri:.1f} {y-cos(a+e)*ri:.1f}z'
        d+=f'M{x+sin(a)*R:.1f} {y-cos(a)*R:.1f}L{x+sin(a)*(R-n):.1f} {y-cos(a)*(R-n):.1f}'
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R}" fill="none" stroke="#000" stroke-width="{2.2*w:.1f}"/><path d="{d}" stroke="#000" stroke-width="{1.8*w:.1f}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{ri:.1f}" fill="none" stroke="#000" stroke-width="{3*w:.1f}"/><path d="{tz}" stroke="#000" stroke-width="{w}"/>'
def vorbox(x,y,vor,R,name,cls,freq,id_,side='l'):
    w=196;h=50;e=(x+3,y+25) if side=='l' else (x+w-3,y+25)
    L=hypot(vor[0]-e[0],vor[1]-e[1]);q=(round(vor[0]-(vor[0]-e[0])/L*(R+1),1),round(vor[1]-(vor[1]-e[1])/L*(R+1),1))
    n=len(name)*5+12
    s=wedge(e,q,6,.55)+f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#fefefe" stroke="#000" stroke-width="2.4"/><path d="M{x+w/2-n} {y}h{2*n}" stroke="#fefefe" stroke-width="5"/>'+T(x+w/2,y+6,17,name,a='middle')
    s+=T(x+20,y+22,14,'D',a='middle')+T(x+20,y+37,14,cls,a='middle')+T(x+38,y+33,25,freq)+T(x+w-12,y+33,25,id_,'','end')
    for ch,mx in zip(id_,(x+42,x+104,x+w-46)):s+=morse(mx,y+42,ch,2.6)
    return s
def planmap():
    import json
    s='<svg class="map" viewBox="0 0 1116 1010" role="img" aria-label="Map of an approach over the San Francisco Bay Area to Oakland Runway 12">'
    s+='<image class="by-day" href="files/bay-terrain.svg?v=2" width="1116" height="1010"/><image class="by-night" href="files/bay-terrain-night.svg?v=2" width="1116" height="1010"/>'
    g=t=''
    for i in range(0,7):
        y=(38.10-(37+20/60+i/6))*KY;m=(20+i*10)
        if 8<y<1000:g+=f'M1116 {y:.1f}h-13M0 {y:.1f}h13';t+=T(1099,y+6,17,f'{37+m//60}-{m%60:02d}',a='end')
    for i in range(0,9):
        q=123-i/6;x=(-q+122.72)*KX
        if 60<x<1040:g+=f'M{x:.1f} 1010v-13M{x:.1f} 0v13';m=round(q*60);t+=T(x,992,17,f'{m//60}-{m%60:02d}',a='middle') if x>236 else ''   # the alternate missed box covers the first one
    # distance scale: a ruler outside the left border, zero 5 NM up from the bottom
    nm=31.3
    for k in range(1,5):g+=f'M-4 {1010-k*nm:.1f}h-15'
    for k in range(0,7):
        y=1010-5*nm*k
        if k:g+=f'M-4 {y:.1f}h-25'
        if y>25:t+=T(-13,y-4,17,abs(5*k-5),r=-90)
    g+='M-4 1012h-25'
    s+=f'<path d="{g}" stroke="#000" stroke-width="2"/>'+t
    f=17
    P=lambda la,lo:tuple(round(v,1) for v in px(la,lo))
    s+=peak(*P(37.9235,-122.5965),'2571\u2032',f,-9,a='end')+peak(*P(37.883,-122.221),'1905\u2032',f)+peak(*P(37.6877,-122.4345),'1314\u2032',f)
    x,y=P(37.9235,-122.5965);s+=f'<path transform="translate({x+1} {y-7}) scale(.06)" d="M0 0L182 -320L117 -295L167 -405L207 -455Q75 -440 -13 -540L-48 -295L-108 -325z" stroke="#000" stroke-width="14" stroke-linejoin="round"/>'
    x,y=P(37.7552,-122.4528);s+=f'<path d="M{x-5} {y}L{x} {y-20}L{x+5} {y}" fill="none" stroke="#000" stroke-width="1.8"/><circle cx="{x}" cy="{y-2}" r="1.6"/>'+T(x-11,y-4,f,'1811\u2032',a='end')
    for la,lo,a,c,an,dy in((37.9897,-122.057,'CONCORD','KCCR','end',0),(37.6592,-122.122,'HAYWARD','KHWD','start',0),(37.6198,-122.3748,'SAN FRANCISCO','KSFO','end',10)):
        p=px(la,lo);s+=apt(tuple(round(v,1) for v in p),7.5,'',"#747474");x=p[0]+(16 if an=='start' else -16)
        s+='<g class="grey">'+T(x,p[1]+dy-2,17,a,a=an)+T(x,p[1]+dy+15,17,c,a=an)+'</g>'
    tint={500:'#f9e9e0',1000:'#f3d8ca',2000:'#eac2ae',3000:'#dfa991'}
    for lv,x,y,a in json.loads((HERE/'labels.json').read_text()):
        s+=T(x,y+5,15,lv,'terr','middle',a,f' stroke="{tint[lv]}" stroke-width="5" paint-order="stroke"')
    # approach
    S_,TU,PI,BE,KI=[FP[k] for k in('MAINE','SNRAF','SIMMS','BEARS','BAINN')]
    LN=hypot(PI[0]-TH[0],PI[1]-TH[1]);u=((TH[0]-PI[0])/LN,(TH[1]-PI[1])/LN);an=degrees(atan2(u[1],u[0]))
    at=lambda d,o:(TH[0]-u[0]*d-u[1]*o,TH[1]-u[1]*d+u[0]*o)   # d back from threshold, o to the pilot's right
    p=lambda q:f'{q[0]:.1f} {q[1]:.1f}'
    VO=px(37.7259,-122.2240);R=40;s+=rose(VO,R)
    # tail 14% as wide as the feather is long: real ones are about 10%, but that thin the shading is lost on a phone
    F,N,HW=300,280,21
    s+=f'<path d="M{p(at(0,0))}L{p(at(F,HW))}L{p(at(N,0))}L{p(at(F,-HW))}z" fill="#fefefe"/>'
    h=''
    m_=2.9;mt=(F-N)/HW   # shading leans 19 degrees off the course, as on Jeppesen's LaGuardia ILS or LOC Rwy 4
    for i in range(1,N//8):
        k=i*8;o=min(k*HW/F/(1-m_*HW/F),(N-k)/(m_-mt))
        if o>4:h+=f'M{p(at(k,0))}L{p(at(k+m_*o,o))}'
    s+=f'<path d="{h}" stroke="#000" stroke-width="1.1"/><path d="M{p(at(0,0))}L{p(at(F,HW))}L{p(at(N,0))}L{p(at(F,-HW))}zM{p(at(N,0))}L{p(at(0,0))}" fill="none" stroke="#000" stroke-width="1.8" stroke-linejoin="miter"/>'
    s+=f'<path d="M{p(S_)}L{p(TU)}" stroke="#000" stroke-width="5"/>'+leg(TU,PI,5,'138\u00b0','',27,g0=0,g1=4,at=.44)
    v=(PI[0]-S_[0],PI[1]-S_[1]);l=hypot(*v);v=(v[0]/l,v[1]/l);a1=degrees(atan2(v[1],v[0]))
    w=lambda b,d,o:(b[0]+v[0]*d-v[1]*o,b[1]+v[1]*d+v[0]*o)
    s+=T(*w(S_,62,-10),18,'3.8','','middle',a1)+T(*w(S_,62,26),20,'2900','','middle',a1)+T(*w(TU,226,-10),18,'8.6','','middle',a1)+T(*w(TU,226,26),20,'2900','','middle',a1)
    s+=f'<path d="M{p(PI)}L{p(TH)}" stroke="#000" stroke-width="8"/>'+arrow(at(20,0),an,34,11)
    s+=T(*at(268,-37),32,'116\u00b0','fix','middle',an)
    # missed approach: right turn, direct the Sausalito VOR (which crosses the Golden Gate), then out its 303 radial to MTTAM
    hd=lambda b:(sin(radians(b)),-cos(radians(b)))
    h1,r1=hd(130),hd(220);A0=(RE[0]+20*h1[0],RE[1]+20*h1[1]);RT=76;RS=22
    C_=(A0[0]+RT*r1[0],A0[1]+RT*r1[1]);b_=degrees(atan2(SV[0]-C_[0],C_[1]-SV[1]))%360+degrees(asin(RT/hypot(SV[0]-C_[0],SV[1]-C_[1])))
    E_=(C_[0]+RT*hd(b_-90)[0],C_[1]+RT*hd(b_-90)[1]);f_=hd(b_);k=hypot(SV[0]-E_[0],SV[1]-E_[1])
    dash='fill="none" stroke="#000" stroke-width="5" stroke-dasharray="13 6"'
    q=lambda d,o=0:(E_[0]+f_[0]*d-f_[1]*o,E_[1]+f_[1]*d+f_[0]*o)
    s+=f'<path d="M{p(RE)}L{p(A0)}A{RT} {RT} 0 {int((b_-130)%360>180)} 1 {p(E_)}L{p(q(k-RS))}" {dash} stroke-linejoin="round"/>'+arrow(q(k*.5),b_-90,32,9)
    v=hd(320);L=hypot(OC[0]-SV[0],OC[1]-SV[1]);q=lambda d,o=0:(SV[0]+v[0]*d-v[1]*o,SV[1]+v[1]*d+v[0]*o)
    s+=f'<path d="M{p(q(RS))}L{p(q(L-78))}" {dash}/>'+arrow(q(L-84),230,28,8)+rose(SV,RS,.7)
    s+=T(*q(33,20),21,'303\u00b0','fix','middle',50)
    s+=f'<g transform="translate({OC[0]:.1f} {OC[1]:.1f}) rotate(320)" fill="none" stroke="#000" stroke-width="4"><path d="M0 -14V-62a17 17 0 0 0 -34 0V-6a17 17 0 0 0 26 14" transform="rotate(180)"/><path d="M-34 -48l8 22l-8 -5l-8 5z" transform="rotate(180)" fill="#000" stroke="none"/></g>'
    s+=T(*q(L-42,43),18,'123\u00b0','','middle',50)+T(*q(L-52,-20),18,'303\u00b0','','middle',50)
    s+=tri(OC)+T(OC[0]-16,OC[1]+14,26,'MTTAM','fix','end')+T(OC[0]-16,OC[1]+32,17,'D4.6 SAU',a='end')
    # alternate missed approach hold at Tilden, in a corner box like the one on Jeppesen's Portland ILS or LOC Rwy 10R (4 JUL 14)
    # TILDN is 10.3 NM out on the Oakland VOR's 340 radial (the VOR is set to 17E, not 13E), so the hold lies on that radial: in on 340, right turns, out on 160
    w_,y=236,814
    s+=f'<path d="M0 {y}H{w_}V1010H0z" fill="#fefefe"/><path d="M0 {y}H{w_}V1010" fill="none" stroke="#000" stroke-width="3"/>'
    s+=T(w_/2,y+22,16,'ALTERNATE MISSED',a='middle')+T(w_/2,y+40,16,'APCH HOLD',a='middle')
    x=(-(122+40/60)+122.72)*KX;s+=f'<path d="M{x:.1f} {y}v-13" stroke="#000" stroke-width="2"/>'+T(x,y-18,17,'122-40',a='middle')
    fx,fy=142,y+84
    s+=f'<g transform="translate({fx} {fy}) rotate(-3.4)" fill="none" stroke="#000" stroke-width="2.6"><path d="M0 0V88a17 17 0 0 0 34 0V0a17 17 0 0 0 -34 0"/><path d="M34 34l6 -24l-6 4l-6 -4zM0 48l6 24l-6 -4l-6 4z" fill="#000" stroke="none"/></g>'
    s+=T(fx-9,fy+62,18,'340\u00b0','','middle',-93.4)+T(fx+59,fy+48,18,'160\u00b0','','middle',-93.4)
    s+=tri((fx,fy))+T(fx-16,fy+4,26,'TILDN','fix','end')+T(fx-16,fy+22,17,'D10.3 OAK',a='end')
    for a,b in RW:
        a,b=px(*a),px(*b);s+=f'<path d="M{p(a)}L{p(b)}" stroke="#000" stroke-width="7"/><path d="M{p(a)}L{p(b)}" stroke="#fefefe" stroke-width="3" stroke-dasharray="none"/>'
    x,y=S_;s+=fix('MAINE',T(x-20,y-16,18,'(IAF)',a='end')+T(x-20,y+9,26,'MAINE','fix','end')+T(x-20,y+28,18,'5000',a='end'))
    x,y=TU;s+=fix('SNRAF',T(x+22,y+4,26,'SNRAF','fix'))
    for k,d,dx,dy in(('SIMMS','12.5',66,-52),('BEARS','6.5',66,-62),('BAINN','3.5',66,-58)):
        x,y=FP[k];s+=wedge((x+dx-4,y+dy-6),(round(x+4,1),round(y-4,1)),5)+tri(FP[k])+T(x+dx,y+dy,26,k,'fix')+T(x+dx,y+dy+18,17,f'D{d} OAK')
        if k=='SIMMS':s+=T(x+dx,y+dy-25,18,'(IF)')
    bx,by,bw,bh=808,606,296,56
    s+=wedge((bx+4,by+30),tuple(round(q,1) for q in at(76,-5.5)),6,.5)
    s+=f'<rect x="{bx+2}" y="{by+4}" width="{bw}" height="{bh}" rx="26"/><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="26" fill="#fefefe" stroke="#000" stroke-width="3"/>'
    s+=f'<path d="M{bx+bw/2-22} {by}h44" stroke="#fefefe" stroke-width="5"/>'+T(bx+bw/2,by+6,18,'ILS',a='middle')
    s+=T(bx+20,by+35,28,'116\u00b0','fix')+T(bx+bw/2-3,by+35,28,'111.9','fix','middle')+T(bx+bw-18,by+35,28,'ILWC','fix','end')
    for ch,mx in zip('ILWC',(bx+44,bx+bw/2-42,bx+bw/2+10,bx+bw-78)):s+=morse(mx,by+45,ch,3)
    s+=vorbox(862,716,VO,R,'OAKLAND','(H)','116.8','OAK')+vorbox(30,556,SV,RS,'SAUSALITO','(L)','116.2','SAU','r')
    return s+'</svg>'
def msa():
    s='<svg viewBox="0 0 194 186" role="img" aria-label="Minimum safe altitudes within 25 miles of the Oakland VOR: 3800 feet west, 5100 feet east"><circle cx="97" cy="76" r="70" fill="none" stroke="#000" stroke-width="2"/>'
    for rad,c in((350,'170\u00b0'),(170,'350\u00b0')):
        a=radians(rad+13);dx,dy=sin(a),-cos(a)
        s+=f'<path d="M{97+dx*69:.1f} {76+dy*69:.1f}L{97+dx*6:.1f} {76+dy*6:.1f}" stroke="#000" stroke-width="1.8"/>'
        q=lambda d,o:f'{97+dx*d-dy*o:.1f} {76+dy*d+dx*o:.1f}'
        s+=f'<path d="M{q(5,0)}L{q(21,4.5)}L{q(17,0)}L{q(21,-4.5)}z"/>'
        an=degrees(atan2(dy,dx));an=an if -90<an<=90 else an-180
        x,y=97+dx*44,76+dy*44
        s+=f'<g transform="translate({x:.1f} {y:.1f}) rotate({an:.1f})"><rect x="-17" y="-8" width="34" height="16" fill="#fefefe"/><text y="6" font-size="15.5" text-anchor="middle">{c}</text></g>'
    return s+T(60,83,19,'3800',a='middle')+T(134,83,19,'5100',a='middle')+T(97,176,19,'MSA OAK VOR',a='middle')+'</svg>'
def profile():
    # drawn after Jeppesen's LaGuardia ILS or LOC Rwy 4 side view
    A,B,C,X=120,400,640,880;ya,yb,yg=90,132,246
    s='<svg viewBox="0 0 1116 262" aria-hidden="true">'
    W=' font-weight="700"';G='stroke="#747474" stroke-width="2.4" stroke-dasharray="17 6"'
    L=hypot(X-B,yg-1-yb);u=((X-B)/L,(yg-1-yb)/L);an=degrees(atan2(u[1],u[0]))
    q=lambda d,o=0:f'{B+u[0]*d-u[1]*o:.1f} {yb+u[1]*d+u[0]*o:.1f}'
    tr=lambda p:p.replace(' ',',')
    for x,n,d,y in((A,'SIMMS','D12.5 OAK',27),(B,'BEARS','D6.5 OAK',25),(C,'BAINN','D3.5 OAK',58),(X,'D0.9','OAK',88)):
        s+=T(x,y,26,n,'','middle',e=W)+T(x,y+20,18,d,a='middle')
    s+=f'<text x="{B}" y="65" font-size="19" text-anchor="middle">GS <tspan font-weight="700">1800\u2032</tspan></text>'
    # localizer feather, then the fix lines over it
    s+=f'<path d="M{X} {yg-1}L{q(-25,23)}L{q(0)}L{q(-25,-23)}z" fill="#fefefe" stroke="#000" stroke-width="1.6" stroke-linejoin="miter"/>'
    s+=f'<path d="M{A} 55V{yg}M{B} 73V{yg}M{C} 86V{yg}" {G}/><path d="M{X} 116V138M{X} 144V184M{X} 216V224M{X} 230V{yg}" stroke="#747474" stroke-width="2.4"/>'
    # descent from the IF, level to the FAF, then down the glideslope
    D=A+118;l=hypot(D-A,yb-ya);v=((D-A)/l,(yb-ya)/l);a2=degrees(atan2(v[1],v[0]))
    r=lambda d,o=0:f'{A+v[0]*d-v[1]*o:.1f} {ya+v[1]*d+v[0]*o:.1f}'
    s+=f'<path d="M{r(0)}L{r(14)}M{r(114)}L{D} {yb}H{B-11}M{q(12)}L{q(22)}M{q(97)}L{q(410)}" fill="none" stroke="#000" stroke-width="4.5" stroke-linejoin="round"/>'
    s+=f'<path d="M{r(80)}L{r(92)}" stroke="#000" stroke-width="2"/><path d="M0 0L-19 5.5L-15 0L-19 -5.5z" transform="translate({tr(r(107))}) rotate({a2:.1f})"/>'
    s+=f'<text transform="translate({tr(r(48,9))}) rotate({a2:.1f})" font-size="25" text-anchor="middle"{W}>116\u00b0</text>'
    # LOC only: down from the FAF, level to BAINN, down to the minimum, level to the missed approach point
    K='fill="none" stroke="#000" stroke-width="3.4" stroke-linecap="round"'
    s+=f'<path d="M{B+13} {yb+9}L{B+86} 191" {K} stroke-dasharray="13 8"/><path d="M{B+90} 191H{C-2}" {K} stroke-dasharray="14 8"/><path d="M{C+4} 193L{C+20} 201" {K}/><path d="M{C+29} 201H{X-15}" {K} stroke-dasharray="14 8"/>'
    s+=f'<g transform="translate({tr(q(60))}) rotate({an:.1f})"><rect x="-36" y="-11" width="72" height="22" fill="#fefefe"/><text y="9.5" font-size="27" text-anchor="middle"{W}>116\u00b0</text></g>'
    # Maltese cross at the FAF
    s+=f'<circle cx="{B}" cy="{yb}" r="11.5" fill="#fefefe"/><g transform="translate({B} {yb})">'+''.join(f'<path d="M0 0L-4.6 -9.2Q0 -7 4.6 -9.2z" transform="rotate({k})"/>' for k in(45,135,225,315))+'</g>'
    s+=T(A-9,ya+6,24,'2900\u2032',a='end')+T((D+B)/2-9,yb-9,25,'1800\u2032',a='middle',e=W)+T((D+B)/2-9,yb-32.5,18,'MANDATORY',a='middle')+T(C-24,213,21,'900\u2032',a='end')
    # missed approach arrows (traced from a Jeppesen plate) and the missed approach point
    SW='M-8 -19Q38 -6 60 -29L35 -40L248 -152L85 10L74 -3Q42 24 -8 18z'
    s+=f'<path d="{SW}" transform="translate({tr(q(410))}) scale(.13)"/>'
    s+=f'<path d="M-72 -75L0 -4L72 -75V75H38L46 -13L0 26L-46 -13L-38 75H-72z" transform="translate({X} 200) scale(.142)"/>'
    s+=f'<path d="M{X+16} 200Q{X+22} 199 {X+27} 196" {K}/><path d="M60 -29L35 -40L248 -152L85 10z" transform="translate({X+28} 198) scale(.14)"/>'
    for x,n in(((A+B)/2,'6.1'),((B+C)/2,'3.0'),(716,'3.0')):s+=T(x,238,18,n,a='middle')
    s+=f'<path d="M0 {yg}H1116" stroke="#000" stroke-width="2"/><path d="M{X} {yg}h92v8h-92z"/>'
    s+=T(1096,190,19,'TCH 55\u2032',a='end')+T(1096,237,19,'TDZE 9\u2032',a='end')
    return s+'</svg>'

def mins():
    # layout after Jeppesen's LaGuardia ILS or LOC Rwy 4; values from the FAA's Oakland ILS or LOC Rwy 12, Amdt 8B
    s='<svg viewBox="0 0 1116 262" role="img" aria-label="Landing minimums. ILS decision altitude 209 feet, RVR 2400 or one half mile. Localizer only 460 feet. Circling 560 feet for categories A and B, 660 for C, 1400 for D.">'
    b=lambda t,z:f'<tspan font-size="{z}">{t}</tspan>'
    B=lambda t,z:f'<tspan font-size="{z}" font-weight="700">{t}</tspan>'
    fr=lambda n,d,z:f'<tspan dy="{-z*.24:.1f}" font-size="{z*.7:.1f}">{n}</tspan><tspan dx="{-z*.2:.1f}" dy="{z*.24:.1f}" font-size="{z}">/</tspan><tspan dx="{-z*.2:.1f}" font-size="{z*.7:.1f}">{d}</tspan>'
    m=lambda x,y,t,a='middle':f'<text x="{x}" y="{y}" text-anchor="{a}">{t}</text>'
    k,a_,b_,c_,d_=110,148,186,224,262
    I,L,M,C,K,X=30,330,518,706,758,1116
    s+=f'<path d="M0 {k}H{I}M{I} {k}H{K-8}M{K} {k}H878M982 {k}H{X}M{I} {k}V{d_}M{L} 26V{d_}M{C} 0V{d_}M{K} 78V{d_}" stroke="#000" stroke-width="2.6"/>'
    s+=f'<path d="M{I} 80H{C}M{(I+L)//2} 86V{d_}M{M} 86V{d_}M{L} {b_}H{C}M0 {a_}H{I}M0 {b_}H{I}M0 {c_}H{I}M{C} {a_}H{K}M{C} {b_}H{X}M{C} {c_}H{X}" stroke="#000" stroke-width="1.6"/>'
    s+='<path d="M0 0h84v22h-84z"/><text x="42" y="17.5" font-size="19" font-weight="700" fill="#fefefe" text-anchor="middle">TERPS</text>'
    s+=m(368,19,b('STRAIGHT-IN LANDING RWY ',20)+B('12',20))+m((C+X)/2,19,b('CIRCLE-TO-LAND',20))
    s+=m((I+L)/2,42,B('ILS',18))+m((L+C)/2,42,B('LOC (GS out)',18))
    s+=m((I+L)/2,70,b('DA(H) ',17)+B('209\u2032',28)+b('(200\u2032)',20))+m((L+C)/2,70,b('MDA(H) ',17)+B('460\u2032',28)+b('(451\u2032)',20))
    for x,t in((105,'FULL'),(255,'RAIL/ALS out'),(612,'RAIL/ALS out')):s+=m(x,102,b(t,18))
    # white C in a black diamond: the approach uses the FAA's newer, larger circling areas
    s+=f'<path d="M{(C+K)/2} 22l24.5 24.5l-24.5 24.5l-24.5 -24.5z"/><text x="{(C+K)/2-.5}" y="55.5" font-size="26" font-weight="700" fill="#fefefe" text-anchor="middle">C</text>'
    s+=m((C+K)/2,86,b('Max',17))+m((C+K)/2,103,b('Kts',17))+m(930,116,b('MDA(H)',17))
    for y,c,v in((k,'A',90),(a_,'B',120),(b_,'C',140),(c_,'D',165)):s+=m(I/2,y+26,b(c,20))+m((C+K)/2,y+26,b(v,18))
    rv=lambda x,y,r,t:m(x,y-4,b('RVR ',16)+b(r,26))+m(x,y+22,b('or ',16)+t)
    s+=rv(105,b_,24,fr(1,2,25))+rv(255,b_,40,fr(3,4,25))
    s+=rv(424,a_,24,fr(1,2,25))+rv(612,a_,50,b(1,25))+rv(424,c_,45,fr(7,8,25))+m(612,c_+9,b(1,27)+fr(3,8,27))
    for y,v,h,t in((a_+9,560,551,b(1,25)),((b_+c_)/2+9,660,651,b(1,25)+fr(3,4,25)),((c_+d_)/2+9,1400,1391,b(3,25))):
        s+=m((K+X)/2,y,b(f'{v}\u2032',27)+b(f'({h}\u2032)',19)+b(' -',25)+t)
    return s+'</svg>'

def pen():
    # the handwritten notes that "what is this?" shows: in the margins on wide screens, in the map's open spots on phones
    # they're drawn one at a time, like a person would: --t is when each piece starts and --d how long it takes, in seconds
    PACE=.67;GAPS=.12;clock=[0]   # raise PACE to slow everything down; GAPS is the pause before each note
    def at(d,gap=0):
        t=clock[0]+gap*PACE;clock[0]=t+d*PACE;return f'--t:{t:.2f}s;--d:{d*PACE:.2f}s'
    # the arrows and circles are Luca's too, traced into pen.json by hand.py
    PENS=json.loads((HERE/'pen.json').read_text())
    def curve(p):   # a smooth line through the middle of each pair of points
        m=[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b in zip(p,p[1:])]
        return f'M{p[0][0]:.1f} {p[0][1]:.1f}L{m[0][0]:.1f} {m[0][1]:.1f}'+''.join(f'Q{a[0]:.1f} {a[1]:.1f} {b[0]:.1f} {b[1]:.1f}' for a,b in zip(p[1:],m[1:]))+f'L{p[-1][0]:.1f} {p[-1][1]:.1f}'
    def arrow(d,k,a,b,flip=1):   # arrow k, turned and sized to run from a to b; flip=-1 bends it the other way
        line,head=PENS[k];s=complex(*line[0]);e=complex(*line[-1]);a=complex(*a);b=complex(*b)
        def put(q):
            z=(complex(*q)-s)/(e-s);z=a+complex(z.real,z.imag*flip)*(b-a);return z.real,z.imag
        # two paths, so the head is drawn after the line has arrived, not along with it
        return ''.join(f'<path style="{at(k)}" pathLength="1" d="{curve([put(q) for q in l])}"/>' for k,l in((d,line),(.12,head)))
    def ring(k,x0,y0,x1,y1,tilt=0,full=1):   # circle k, stretched to fill a box; tilt levels it, and full below 1 squares it up
        p=PENS[k][0];X=[q[0] for q in p];p=[(x,y-tilt*(x-X[0])) for x,y in p];Y=[q[1] for q in p]
        f=lambda v,L:(lambda u:copysign(abs(u)**full,u))((v-(min(L)+max(L))/2)/((max(L)-min(L))/2))
        return curve([((x0+x1)/2+f(x,X)*(x1-x0)/2,(y0+y1)/2+f(y,Y)*(y1-y0)/2) for x,y in p])
    # Luca's own writing, traced word by word into hand.json by hand.py
    HAND=json.loads((HERE/'hand.json').read_text());K=.64/34;GAP=24
    KEY={'is':'is_','in':'in_','plate,':'plate','weather.':'weather','this?':'this','what\u2019s':'whats'}
    def ink(l):   # one line of writing as (shapes, width), in photo units
        x=0;o=''
        for q in l.split():
            q=KEY.get(q,q);o+=f'<use href="#h-{q}" x="{x:.0f}"/>';x+=HAND[q]['w']+GAP
        return o,x-GAP
    def note(d,x,y,r,a,*lines,fs=34,lh=41,edge=1.4):   # edge thickens the pen a little; less of it evens out a note traced bolder
        o=''
        for i,l in enumerate(lines):
            cls=f'class="ink" style="{at(d,0 if i or not clock[0] else GAPS)}'+(f';stroke-width:{edge}' if edge!=1.4 else '')+'"'
            g,W=ink(l);o+=f'<g transform="translate({-W*K*fs if a=="end" else 0:.0f} {i*lh}) scale({K*fs:.3f})"><g {cls}>{g}</g></g>'
        return f'<g transform="translate({x} {y}) rotate({r})">{o}</g>'
    def label(c,l):
        g,W=ink(l);return f'<svg class="{c}" viewBox="-4 -52 {W+8:.0f} 76" style="width:{(W+8)*K:.2f}em" aria-hidden="true">{g}</svg>'
    ask=label('q','what is this?')+label('h','hide')
    defs='<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'+''.join(f'<path id="h-{k}" d="{v["d"]}"/>' for k,v in HAND.items())+'</defs></svg>'
    bears=lambda:f'<path style="{at(.4)}" pathLength="1" d="{ring("bears",602,873,744,950)}"/>'   # a loose circle around BEARS
    # each call draws after the one before it, so the order here is the order people see
    w=note(.45,-60,20,-3,'end','This is an approach plate,','the chart pilots use to','land in bad weather.')+arrow(.2,'to_luca',(-46,90),(-8,36))
    w+=note(.25,1160,84,-3,'start','my links')+arrow(.2,'left',(1152,78),(1124,95))
    wide=at(.65,GAPS)
    w+=note(.18,-75,350,-2,'end','me')+arrow(.2,'right',(-70,338),(-38,356))
    W=note(.4,-75,505,2,'end','summers growing up')+arrow(.2,'to_maine',(-66,502),(116,508))
    W+=note(.3,-75,752,-1,'end','best Bay Area','sunset run spots',edge=.25)+arrow(.2,'to_mttam',(-64,757),(70,748))+arrow(.35,'to_tildn',(-168,810),(36,1264))
    W+=note(.25,1160,800,2,'start','Go Bears')+arrow(.25,'to_bears',(1150,792),(757,895))+bears()
    W+=note(.25,1160,905,-2,'start','what\u2019s next')+arrow(.25,'to_bainn',(1150,898),(800,955))
    clock[0]=0
    n=note(.65,8,-76,-1.2,'start','This is an approach plate, the chart','pilots use to land in bad weather.',fs=43,lh=47)
    mark=at(.4,GAPS)   # the highlighter over the links row
    n+=note(.25,670,42,-3,'start','my links',fs=31)+arrow(.15,'right',(742,50),(744,80))
    narrow=at(.65,GAPS)
    M=note(.18,486,452,-2,'start','me',fs=40)+arrow(.2,'up',(474,440),(454,392),-1)
    M+=note(.2,36,570,-2,'start','summers','growing up',lh=36)
    M+=note(.3,12,850,-2,'start','best Bay Area','sunset run spots',fs=28,lh=37,edge=.6)+arrow(.2,'short',(48,822),(82,784))+arrow(.35,'long',(14,900),(42,1256))
    M+=note(.25,640,862,-2,'start','Go Bears')
    M+=bears()
    M+=note(.25,846,950,-2,'start','what\u2019s next',fs=32)+arrow(.2,'left',(840,943),(801,959))
    # W and M sit on the map itself, so they stay on their fixes when the rows above it change height; their y is still counted from the top of the plate
    svg=lambda c,x,box='0 0 1116 100':f'<svg class="pen {c}" viewBox="{box}">{x}</svg>'
    loop=f'<path style="{wide.replace("--t","--wide")};{narrow.split(";")[0].replace("--t","--narrow")}" d="{ring("notes",-21.4,-2.4,730.5,45.2,.055,.45)}"/>'   # in a 712 x 40 box, the shape of the notes; a square box stretched to fit blurs while it draws
    return mark,loop,ask,defs+svg('wide',w)+svg('narrow',n),svg('wide',W,'2 392 1112 1006')+svg('narrow',M,'3 380 1110 1004')

# the night map is the day map with its colors swapped: 500, 1000, 2000, 3000 and 4000 ft, contour lines, water, shoreline
NIGHT={'#f9e9e0':'#2b1d16','#f3d8ca':'#40291d','#eac2ae':'#5c3a28','#dfa991':'#754b34','#d2917a':'#8a5a40','#c5775a':'#8c5840','#d6effb':'#10273d','#6f93ab':'#3f6c8c'}
m=(ROOT/'files/bay-terrain.svg').read_text()
for a,b in NIGHT.items():m=m.replace(a,b)
(ROOT/'files/bay-terrain-night.svg').write_text(m)
t=(HERE/'page.tpl').read_text();MARK,LOOP,ASK,PEN,MAPPEN=pen()
for k,v in dict(MSA=msa(),PLANW=planmap(),PROFILE=profile(),MINS=mins(),MARK=MARK,LOOP=LOOP,ASK=ASK,PEN=PEN,MAPPEN=MAPPEN).items():t=t.replace('{{'+k+'}}',v)
assert '{{' not in t
(ROOT/'index.html').write_text(t);print('Wrote index.html')
