"""教五 · plane of windows, the south-facing forecourt and the SW aula.
Positive X toward ESE. Local Y points into the building. All lengths are metres.
A rebased copy of the same set is used for the small desk actions."""
from geo import *
import mats,ornament, json
from campus import wg
data=json.loads((ROOT/'reference/geography/fifth_cameras.json').read_text('utf8'))
BASE=V(tuple(data['axes'][i][3] for i in range(3)))
ANG=atan2(-.436042043,.899926295)
ROT=rotz(ANG)
FH,F,extra,exte,H,line,run,out=data['dimensions']
TOP=FH*5+F+.436
L2=F+FH
DX=H+7.078
W=DX+10*run
start=DX+2*2.5*run
end=DX+4*2.5*run
# hero window is the third outboard bay. Four sliding pairs with top lights.
WW=2.5*run-.98
WC=-start-2.5*run/2
BACK=-end+.07
FRONT=-start-.06
ROOM_Y=8.88
DESK=v(WC+.38,1.035,L2+.745)
def G(x,y,z=0):return BASE+ROT@v(x,y,z)
def inv(x,y,z=0):return ROT.inverted()@(v(x,y,z)-BASE)
def style():
    if 'five_white' in mats.CACHE:return
    for n,c,r in [('five_white','e6e1d3',.72),('five_warm','f9f6f0',.56),('five_sill','bfc1bd',.48),('five_tile','026971',.268),('five_roof','a3a29d',.916)]:
        mats.define(n,mats.aged(n,c,r,.00091))
    for n,c,r,t in [('five_tube','bcc2c0',.334,.436),('five_rim','706f66',.362,.313),('five_pane','253d51',.116,.32),('five_cap','666e6c',.48,.31)]:
        mats.define(n,mats.plain(n,c,r,t))
def parent(where,real):
    return empty('测站 · 教五正门 / ESE' if real else '微距 · 以笔记本下方的桌面为原点',where,BASE if real else -DESK,ANG if real else 0)
def glazing(g,x,w,z,h,cols=8,usable=False,short=False,y=.134,mat='five_tube'):
    m=mat
    w1=w/cols;z1=z+h
    hi=z1-min(.72,h*.31) if not short else z1
    ornament.framed(g,m,(x,y,(z+z1)*.5),(w,h),.059,.119)
    if not short:g.box(m,(x,y,hi),(w-.06,.126,.076))
    rng=random.Random(str((x,z)))
    for i in range(cols+1):
        u=x-w/2+w1*i
        if i and i<cols:g.box(m,(u,y,(z+z1)/2),(.069 if i%2==0 else .032,.112,h-.07))
        if i==cols:break
        g.box(m,(u+w1/2,y+.06 if not short else y,z+.041),(w1-.01,.055,.062))
        if not short:
            g.box('glass' if usable else 'five_pane',(u+w1/2,y,(hi+z1)/2),(w1-.035,.007,z1-hi-.055))
        # The third pair is slid to its east stop. Neither a reflective card nor a shadow plane fills the opening.
        if usable:
            w2=w1-.054
            cy=y+.032*(-1 if i%2==0 else 1)
            xx=u+w1/2+(w1-.037 if i==4 else 0)
            ornament.framed(g,m,(xx,cy,(z+hi)/2),(w2,hi-z-.076),.043,.052)
            for oz in [z+.064,hi-.06]:
                g.box('five_rim',(xx,cy,oz),(w2-.021,.056,.006))
            g.box('wglass',(xx,cy,(z+hi)/2),(w2-.063,.004,hi-z-.142))
            lx=xx+(w2*.5-.041)*(1 if i%2==0 else -1)
            g.box('five_rim',(lx,cy+.032,z+.693),(.044,.025,.112))
            g.beam('five_tube',(lx,cy+.049,z+.72),(lx+.024,cy+.068,z+.575),.016,.017)
        else:
            g.box('five_pane' if rng.random()<.83 else ('2e4048',.183,.32),(u+w1/2,y,(hi+z)/2),(w1-.027,.008,hi-z-.041))
        if usable:
            for yy in [y-.047,y+.049]:g.box('five_rim',(u+w1/2,yy,z+.071),(w1,.005,.022))
    g.box('five_sill',(x,y-.048,z-.034),(w+.091,.429,.067))
    if usable:
        g.box(('d3d0bf',.27,.087),(x,.337,z-.026),(w+.15,.216,.054))
def cooler(g,x,z,y=0):
    g.box('five_cap',(x,y-.226,z-.028),(1.044,.492,.052))
    g.box('#d3ccbb',(x,y-.26,z+.34),(.963,.363,.66))
    g.cylinder('five_rim',(x-.087,y-.444,z+.35),(x-.087,y-.452,z+.35),.262,16)
    g.box('five_white',(x+.321,y-.461,z+.561),(.17,.008,.086))
    for i in range(-3,4):
        g.box('five_sill',(x-.087,y-.459,z+.35+.058*i),(.509*sqrt(1-(i/4.53)**2),.015,.012))
    g.tube('#d3cebf',[(x+.443,y-.194,z+.366),(x+.571,y-.134,z+.387),(x+.604,y-.136,z+.743),(x+.773,y+.061,z+.813)],.043,6)
def staircase(g,x,w,dep,landing):
    n=round(F/.153)
    rise=F/n;dx=(dep-landing)/n
    g.block('step',x-w/2,x+w/2,-landing,.14,-.1,F)
    for i in range(n):
        a=-dep+dx*i
        g.block('step',x-w/2,x+w/2,a,a+dx,-.096,(i+1)*rise)
        g.box('base_stone',(x,a-.008,(i+1)*rise-.034),(w,.044,.061))
    for sign in [-1,1]:
        u=x+sign*(w/2+.137)
        g.block('five_white',u-.137,u+.137,-dep,.05,-.09,.46)
        g.beam('five_warm',(u,-dep,.49),(u,-landing,F+.49),.32,.16)
        g.extrude('five_white',[(u-.138,-dep,.391),(u-.138,-landing,.391),(u-.138,-landing,F+.452)],X*.275)
        g.block('five_white',u-.137,u+.137,-landing,.083,.413,F+.511)
def build(where,root=None,inside=True):
    style()
    if root is None:root=parent(where,True)
    stage=layer('教五 / 南立面',where)
    g=Mesh();d=Mesh();ext=Mesh()
    for s,side in [(-1,54),(1,53.12)]:
        holes=[];deep=20.51 if s<0 else 21.25
        for j in range(5):
            z=F+j*FH
            for b in range(4 if j<4 else 8):
                x=s*(DX+(b+.5)*2.5*run/(1+(j==4)))
                w=WW if j<4 else 2.5*run/2-.67
                low=z+(.872 if j<3 else 1.175)
                h=2.417 if j<3 else 1.651
                hero=inside and s==-1 and j==1 and b==2
                if b==3 and j==0:
                    low=z+.881;h=2.343
                    x1=x-s*1.24;w=3.021
                    center=x+s*1.074
                    holes.append((center-1.08,center+1.08,z,z+2.757))
                    glazing(d,center,2.16,z,2.757,3,False,False,mat='five_cap')
                    staircase(g,center,3.05,4.593,1.374)
                    x=x1
                holes.append((x-w/2,x+w/2,low,low+h))
                glazing(d,x,w,low,h,(8 if j<4 and w>4 else 4) if j!=3 else 12,hero,j>=3)
                if not hero and (j<3 or j==4 and b%2):cooler(d,x+s*(w*.5-.628),low+h-.13 if j<3 else low-.755)
            x=s*(H+3.524)
            g.box('five_warm',(x,-.026,z+.431),(4.116,.54,.122))
            ix=x-s*.471
            holes.append((ix-1.036,ix+1.036,z+1.37,z+3.114))
            glazing(d,ix,2.072,z+1.37,1.744,3,False,True)
            if j<4:cooler(d,x+s*.73,z+.6)
            for b in [0,1]:
                x=s*(W+1.125+(side-W-2.25)*b)
                holes.append((x-.884,x+.884,z+.834,z+3.48))
                glazing(d,x,1.768,z+.834,2.646,2)
            if j<4:
                for b in range(3):cooler(d,s*((W+side)*.5+(b-1)*1.644),z+.422)
            g.box('five_white',(s*(W+side)*.5,-.257,z+.385),(side-W,.693,.138))
        ornament.panel(g,'five_white',*sorted([s*H,s*side]),0,-.3,TOP,holes,d=.332)
        for u in [H+.046,DX-1.22,DX-.247,W+.195,side-.11]:
            g.box('five_warm',(s*u,-.374,TOP*.5),(.491,.753,TOP))
        for k in range(1,4):
            u=s*(DX+2.5*run*k)
            g.box('five_warm',(u,-.042,TOP*.5),(.42,.137,TOP-.024))
        g.box('five_white',(s*(H+side)*.5,.46,TOP-.053),(side-H,1.178,.322))
        for lo,hi,h1 in [(H,DX-1.231,extra-1.111),(W+.145,side,exte)]:
            u=s*(lo+hi)/2
            g.box('five_white',(u,deep*.424,TOP+h1/2-.312),(hi-lo,deep*.848,h1+.131))
            g.box('five_cap',(u,-.094,TOP+h1*.577),(hi-lo-1.62,.352,h1*.575))
            for p in [lo,hi]:
                g.box('five_warm',(s*p,-.184,TOP+h1*.422),(.48,.73,h1*1.15))
            g.box('five_warm',(u,deep*.41,TOP+h1-.126),(hi-lo+.141,deep*.82+.65,.18))
        for j in range(5):
            z=F+j*FH
            g.box('five_white',(s*(H+side)*.5,deep*.5+.139,z-.137),(side-H,deep-.298,.273))
            for k in range(5):
                x=s*(DX+(k+.5)*run*2.)
                ext.box('five_pane',(x,deep+.009,z+2.032),(run*2-.932,.096,2.225))
                for i in range(6):ext.box('five_sill',(x+(i-2.5)*.793,deep+.07,z+2.032),(.073,.067,2.225))
        g.box('five_white',(s*(H+side)*.5,deep-.15,TOP/2),(side-H,.3,TOP))
        g.box('five_white',(s*(side-.105),deep/2,TOP/2),(.208,deep,TOP))
        ext.box('five_roof',(s*(H+side)*.5,deep/2,TOP-.49),(side-H,deep-.28,.291))
        for r in range(30):
            x=s*(DX+1.52+(r%10)*run)
            y=3+(r//10)*6.7;z=TOP-.296
            ext.cylinder('five_cap',(x,y,z-.11),(x,y,z+.201),.154,8)
            ext.cylinder('five_sill',(x,y,z+.17),(x,y,z+.214),.252,8)
        for i in range(3):
            x=s*(34.43+i*1.69);u=12.41+(i%2)*4.071
            ext.box('five_white',(x,u,TOP+1.11),(.546,.963,3.14))
            ext.cylinder('five_cap',(x,u,TOP+2.),(x,u,TOP+3.795),.067,7)
    g.box('five_white',(-.12,11.64,(TOP+extra)*.5),(H*2,20.931,TOP+extra))
    g.box('five_roof',(-.127,11.094,TOP+extra),(.073+H*2,19.413,.05))
    g.box('five_white',(1.023,36.762,(TOP-1.049)/2),(20.189,31.935,TOP-1.049))
    for s in [-1,1]:
        for j in range(5):
            for i in range(4):
                u=1.023+10.12*s;y=25.34+i*7.34;z=F+j*FH+1.867
                ext.box('five_pane',(u,y,z),(.071,5.64,2.274))
                for k in range(7):ext.box('five_sill',(u+s*.06,y+(k-3)*.793,z),(.1,.062,2.319))
    high=TOP+extra-10.657
    glazing(d,0,H*2,F,high-F,15,False,True,y=.052,mat='five_cap')
    for z in np.arange(F+.159,high,1.17):d.box('five_cap',(0,-.027,z),(2*H,.134,.093))
    g.box('five_white',(0,.857-line,high+5.3285),(H*2,1.714,10.657))
    g.box('five_tile',(0,-.153-line,TOP+extra-2.4085),(H*2+.025,.317,4.817))
    for i in range(46):d.box('five_tile',((i/45-.5)*H*2,-.337-line,TOP+extra-2.4085),(.027,.105,4.881))
    for z,t in [(TOP+extra-6.65,'自强弘毅'),(TOP+extra-9.04,'求是拓新')]:
        for a,l in zip([-3.977,-1.961,1.961,3.977],t):ornament.label(l,'#6f5734',(a,-line-.115,z),2.104,stage,extrude=.058,parent=root)
    staircase(g,0,12.13,6.964,3.337)
    for s in [-1,1]:
        g.box('base_stone',(s*4.991,-out+.613,F+1.74),(.728,.721,3.48))
    g.box('five_cap',(0,-out/2,F+3.476),(H*2,out,.3))
    g.box('five_white',(0,-out,F+4.436),(H*2,.416,2.11))
    g.box('five_tile',(0,-out-.276,F+4.436),(H*2-.26,.29,1.757))
    ornament.label('第 五 教 学 楼',('cbac65',.401,.47),(0,-out-.45,F+4.436),1.329,stage,extrude=.035,parent=root)
    g.done('五层校舍 / 外墙、楼板与西翼窗洞',stage,parent=root)
    d.done('八扇明窗 / 右侧滑开一扇',stage,parent=root)
    ext.done('屋面机房、背巷与通风口',stage,parent=root)
    return root


def yard(where,root,real=False):
    import geoscene as site,wanlin,main_library,garden,sakura
    stage=layer('教五 / 半圆红砖广场与树影',where)
    if real:
        def flatten(x,y,z):
            u=.899926295*(x-BASE.x)-.436042043*(y-BASE.y)
            w=.436042043*(x-BASE.x)+.899926295*(y-BASE.y)
            return mix(z,BASE.z-.13,site.plate(u,w,-58.,57.,-43,22.,6))
        site.ground(stage,center=BASE.xy,span=783,res=2.,detail=184,adjust=flatten,pond=False)
        site.buildings(stage,origin=BASE.xy,radius=647,skip=['w103751588','r19725659','w103752732','w103752730'],detail=222)
        fourth(stage)
        def except_(x,y):
            u,j,_=inv(x,y)
            return -56.64<u<55.14 and -41.88<j<1.
        site.roads(stage,origin=BASE.xy,radius=463,detail=163,exclude=except_)
        site.population(stage,center=BASE.xy,span=430.,lod3=14,lod4=116,cut=except_)
        wanlin.build(layer('万林背景',where));main_library.build(layer('总馆背景',where),False)
    else:
        g=Mesh()
        g.box('grass',(0,-21.33,-.21),(132,79,.224))
        g.done('视线外草坡',stage,parent=root)
    g=Mesh()
    g.box('step',(0,-9.34,-.105),(113,4.572,.207))
    for s in [1,-1]:g.box('granite',(0,-9.34+s*2.363,-.052),(113,.153,.193))
    for j in range(11):
        ra,rb=[0.,4.34,5.11,10.08,11.39,16.27,17.67,23.37,24.6,30.88,32.08,32.34][j:j+2]
        for a in range(128):
            col='brick' if j%2 else 'step'
            if j%2 or j>0 and a%16==0:col=('#a65242',.715)
            uv=[v(0,-11.723,0)+polar(-pi*i/128,r) for r,i in [(ra,a),(ra,a+1),(rb,a+1),(rb,a)]]
            if not j:uv.pop(0)
            g.face(col,uv)
    for s in [-1,1]:
        g.box('step',(s*41.35,-5.9,-.063),(4.,2.547,.131))
    g.done('出教五，沿半圆草坪',stage,parent=root)
    for i,(x,y,k,scale) in enumerate([(-29.573,-4.397,'cherry',1.082),(-23.154,-4.95,'osmanthus',.61),(-38.83,-4.97,'osmanthus',.53),(-16.,-5.306,'privet',.548),(-11,-5.25,'osmanthus',.537),(11.39,-4.49,'osmanthus',.58),(17.,-4.16,'privet',.54),(25.07,-4.74,'osmanthus',.537),(34.46,-5.55,'privet',.598),(-49,-4.03,'privet',.548),(-36,-16.,'camphor',1.164),(-43.51,-13.388,'camphor',.873),(-28.,-27.3,'camphor',1.1),(33.9,-29,'camphor',1.098),(-54.851,-23.3,'plane',.997)]):
        if not real and x>-.1:continue
        a=sakura.cherry(66,2,wind=True,mass=1.097) if i==0 else garden.tree(k,45+i,2 if i in [10,11] else 3,wind=i in [10,11])
        put(a,'教五 · '+k,stage,(x,y,-.104),i*1.45,scale,parent=root)


def fourth(where):
    """教四. Retain the individual fan ends and the gaps in the map polygon.
    Green parapet and three tiers of bay windows readable on the south wing."""
    style()
    e=wg.objects['w103752730']
    xy=e['xy']
    z0=wg.height(*e['center'][:2])-.253
    top=1.29
    outline=[v(x,y,0) for x,y in xy[:-1]]
    area=sum(a.cross(b).z for a,b in zip(outline,outline[1:]+outline[:1]))
    g=Mesh()
    g.extrude('wall',[p+Z*(z0-2.462) for p in outline],Z*(top-z0+2.082))
    g.extrude('five_roof',[p+Z*(top-.383) for p in outline],Z*.095)
    for a,b in zip(outline,outline[1:]+outline[:1]):
        u=b-a;w=u.length;u.normalize()
        n=u.cross(Z)*(1 if area>0 else -1)
        theta=atan2(u.y,u.x)
        pos=lambda s,d,z:a+s*u+n*d+z*Z
        def strip(m,z,depth,h,ext):
            g.box(m,pos(w*.5,depth*.4,z),(w+ext,depth,h),theta)
        strip('five_warm',top-1.064,.847,.194,1.014)
        strip('tile',top-.517,1.093,.976,1.024)
        strip('five_warm',top+.062,1.324,.175,1.214)
        strip('base_stone',z0,.279,1.423,.316)
        if w<1.77:continue
        cells=max(1,int((w+.15)/2.97));bay=w/cells
        for i in range(3):
            z=top-3.294-i*4.148
            strip('five_sill',z-1.984,.177,.094,.183)
            for d in range(cells):
                x=(d+.5)*bay;w0=bay*.622
                g.box('five_pane',pos(x,.021,z),(w0,.081,2.141),theta)
                for s in [-1,1]:
                    g.box('five_white',pos(x+.5*w0*s,.097,z),(.086,.146,2.159),theta)
                    g.box('five_warm',pos(x,.114,z+s*1.104),(w0+.207,.227,.158),theta)
                for s in [-1,1]:g.box('five_rim',pos(x+s*.16*w0,.103,z),(.051,.1,2.121),theta)
                g.box('five_rim',pos(x,.11,z+.516),(w0,.064,.07),theta)
        for z in [top-2.778,top-6.731,top-10.82]:
            if w<2.7:continue
            g.box('five_white',pos(.253,.096,z),(.298,.209,3.85),theta)
    g.done('教四 / 折扇形教室与绿檐',where)
