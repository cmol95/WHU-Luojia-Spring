"""Streamed Luojia Road surface and lane frame. X-right, Y-ahead, Z-up."""
from geo import *
import geoscene as site,mats
from campus import wg
from functools import lru_cache
db=np.load(ROOT/'reference/geography/layout/junction.npz')
highway,branch,drive=[db[k] for k in ['road','fork','drive']]
GRID,LAND,DIST=[db[k] for k in ['level','land','distance']]
H,W=GRID.shape
x0,y0=db['start'].tolist();pitch=float(db['step'])
joint=float(db['joint'])
def sample(field,x,y):
    u=(x-x0)/pitch;v=(y-y0)/pitch
    i=int(u);j=int(v)
    if i<0 or j<0 or i>=W-1 or j>=H-1:return wg.height(x,y) if field is not DIST else 500.
    a=u-i;b=v-j
    return float((float(field[j,i])*(1-a)+float(field[j,i+1])*a)*(1.-b)+(float(field[j+1,i])*(1-a)+float(field[j+1,i+1])*a)*b)
def height(x,y):return sample(GRID,x,y)
def gap(x,y):return sample(DIST,x,y)
@lru_cache(None)
def foot_grid():
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons(db['sv'].tolist(),db['sf'].tolist(),all_triangles=True)
def walkheight(x,y):
    h=height(x,y)+.139
    hit=foot_grid().ray_cast(v(x,y,h+.36),-Z,1.)[0]
    return hit.z if hit is not None else h
def ground(x,y,z):
    m=(x-x0)/pitch;n=(y-y0)/pitch
    ix=np.clip(m.astype(int),0,W-2);iy=np.clip(n.astype(int),0,H-2)
    a=m-ix;b=n-iy
    q=(LAND[iy,ix]*(1-a)+LAND[iy,ix+1]*a)*(1-b)+(LAND[iy+1,ix]*(1-a)+LAND[iy+1,ix+1]*a)*b
    d=np.minimum(np.minimum(m,n),np.minimum(W-1-m,H-1-n))
    f=np.clip(d/14.,0.,1.)
    return z*(1-f)+q*f
def locate(l,s):
    k=s*(25 if l is drive else 10)
    i=max(1,min(len(l)-2,int(k)))
    return v(*l[i]).lerp(v(*l[i+1]),k-i)
def ahead(s,l=highway):
    p=locate(l,s+.387)-locate(l,s-.387)
    p.z=0.
    return p.normalized()
def bearing(s,l=highway):
    d=ahead(s,l);return atan2(-d.x,d.y)
def pt(s,t=0.,z=0.,l=highway,sidewalk=False):
    f=ahead(s,l);p=locate(l,s)+v(f.y,-f.x)*t
    p.z=height(p.x,p.y)+z+(.139 if sidewalk else 0.)
    return p
def foot(s,t=4.68,z=0.):return pt(s,t,z,sidewalk=True)
def mesh(where,label,kind,mat):
    e=bpy.data.meshes.new(label);e.from_pydata(db[kind+'v'].tolist(),[],db[kind+'f'].tolist());e.materials.append(mats.get(mat))
    e.polygons.foreach_set('use_smooth',np.ones(len(e.polygons),np.bool_));e.update()
    ob=put(e,label,where)
    ob['data']='reference/geography/layout/junction.npz'
    return ob
def paving():
    m,n=mats.make('路面 / 灰绿人行砖','8b9087')
    at=n.coord()
    dif,dsp,rgh=n.scan('concrete_floor_worn_02',1.82,at)
    noise=n.noise(at,3.871,3.92,.637)
    brick=n.n('TexBrick',offset=.5,offset_frequency=2)
    n.connect(brick,{'Vector':n.scale(at,(1.,.982,1.)),'Color1':'bebca7','Color2':'878765','Mortar':'494c46','Brick Width':.206,'Row Height':.109,'Scale':1.,'Mortar Size':.0026,'Mortar Smooth':.66})
    wet=n.ramp(n.add(noise,n.mul(dsp,.117)),.406,.717)
    c=n.tint(brick.outputs[0],n.tint(dif,(2.522,2.567,2.483)),.696)
    c=n.tint(c,(.527,.599,.681),wet)
    nr=n.bump(dsp,.0021,.327,n.bump(n.math('SUBTRACT',1.,brick.outputs[1]),.0021,.624))
    n.output(n.pbr(c,n.add(n.mul(rgh,.24),n.ramp(wet,.17,.906,.489,.117)),0.,nr,**{'Coat Weight':n.mul(wet,.435),'Coat Roughness':.134}))
    return m
def rim(where):
    g=Mesh();r=random.Random(983)
    lines=db['curb'].reshape(-1,2,3)
    rev=r.choice(['step','step','granite'])
    for a,b in zip(lines,np.roll(lines,-1,axis=0)):
        if np.linalg.norm(a-b)>1.69:continue
        u0,u1,w0,w1=map(V,(*a,*b))
        m=r.choice(['step','step','granite','concrete' if 'concrete' in mats.basic else 'step'])
        rows=[]
        for t in [.002,.012,.983,.998]:
            i=u0.lerp(w0,t);k=u1.lerp(w1,t)
            lo=.1433+r.uniform(-.0013,.0013)
            rows.append([i-.109*Z,i+.117*Z,i.lerp(k,.053)+Z*(lo-.008),i.lerp(k,.132)+Z*lo,i.lerp(k,.966)+Z*(lo-.001),k+.127*Z,k-.14*Z])
        g.grid(m,rows,True,False,caps=True)
    g.done('花岗岩 / 路沿石',where)
def oldpaint(col='e3c665'):
    m,n=mats.make('标线 / '+col,col)
    p=n.coord()
    noise=n.noise(p,19.39,3,.684,.113);b=n.noise(p,273.,3,.632)
    c=n.tint(col,n.mix((.416,.421,.397),(1.046,1.039,1.052),noise))
    pbr=n.pbr(c,.486,.03,n.bump(b,.00015,.71))
    mask=n.ramp(n.add(noise,n.mul(b,.627)),.522,.626)
    n.output(n.blend(n.shader('BsdfTransparent',Color='ffffff'),pbr,mask))
    return m
def paint(where):
    y=oldpaint('e4bd5e');w=oldpaint('dcdccb')
    g=Mesh()
    def strip(start,end,side,width,material,l=highway,off=.002):
        count=math.ceil(abs(end-start)/.206)
        grid=[[pt(s,side+u*width,off,l) for u in [-.5,0,.5]] for s in np.linspace(start,end,count+1)]
        g.grid(material,grid,False,True)
    for lo in np.arange(203.14,437,5.961):
        if 305.<lo<333.:continue
        strip(lo,lo+3.558,0,.113,y)
    for a,b in [(202,452)]:
        strip(a,b,2.943,.091,w)
        strip(a,joint-18.328,-2.928,.107,w)
        strip(joint+5,b,-2.928,.107,w)
    for s in [284.664,334.46]:
        for u in [s,s+.284,s+.569]:strip(u,u+.142,0.,5.458,y,off=.00365)
    for s in [15.351,21.841,28.357,34.984,41.164,47.639,54.118]:
        strip(s,s+3.412,0,.112,y,branch)
    for side in [-1,1]:
        strip(14.,86.,2.706*side,.112,w,branch)
    strip(304.4,307.91,0,.096,y)
    # Three worn warning bars ahead of the bend, as in the tree-lined road reference.
    for u in [300.277,300.575,300.873]:strip(u,u+.141,0.,5.467,y,off=.0038)
    g.done('磨旧标线 / 黄线和人行横道',where)
def drains(where):
    g=Mesh()
    for s in [224.4,247.,266.57,289.73,306.93,333.7,357.08,375.71]:
        for side in [-1,1]:
            if side<0 and 303<s<331:continue
            a=pt(s,side*2.894,.003)
            d=pt(s+.31,side*2.894)-pt(s-.31,side*2.894)
            across=pt(s,side*2.894+.16)-pt(s,side*2.894-.16)
            f=d.normalized();up=across.cross(f).normalized()
            q=Matrix((f.cross(up),f,up)).transposed().to_quaternion()
            g.box('void',a,(.474,.668,.006),q)
            for k in (-1,1):
                g.box('iron',a+q@v(k*.22,0,.005),(.035,.691,.015),q)
                g.box('iron',a+q@v(0,k*.328,.005),(.412,.036,.015),q)
            for k in range(13):
                g.box(('383832',.417,.618),a+q@v(0,k*.049-.294,.006),(.411,.023,.011),q)
            g.box('iron',a+q@v(0,0,.007),(.023,.614,.012),q)
    g.done('落水口 / 铸铁篦子',where,edge=.0016)
def roads(where):
    road=mesh(where,'珞珈山路 × 梅园一路 / 沥青','a','road')
    road['survey']='w103639121 + w1480172613 + w103751583'
    road['width_main_m']=6.392;road['width_side_m']=5.976
    mesh(where,'珞珈山路 / 人行道','s',paving())
    rim(where);paint(where);drains(where)
def ecology(where):
    import garden,weather,sakura
    r=random.Random(853);plants={}
    def tree(kind,p,seed,size=1,lod=2):
        k=(kind,seed,lod)
        if k not in plants:plants[k]=garden._tree(kind,seed,lod,'spring',lod<3,False,0. if kind=='photinia' else 2.964)
        return put(plants[k],garden.NAMES[kind],where,p,rotz(r.uniform(-pi,pi)),size)
    for n,s in enumerate(np.arange(208.,412.,6.84)):
        for side in [-1,1]:
            if side<0 and 294.<s<329.:continue
            if side>0 and 301.<s<327.:continue
            u=s+r.uniform(-.91,.91);t=side*r.uniform(5.335,5.518)
            p=pt(u,t,.089);lod=1 if 289.<s<310. else 2 if 272.<s<357. else 3
            kind=r.choice(['camphor','plane','camphor','privet']) if side<0 else ('plane' if n%5<3 else 'camphor')
            if kind=='privet':size=r.uniform(1.281,1.63)
            else:size=r.uniform(.899,1.279)
            tree(kind,p,81+n%3,size,lod)
    for n,s in enumerate(np.arange(14.4,91.8,6.2)):
        for side in [-1,1]:
            if side>0 and s<21:continue
            p=pt(s+r.uniform(-1.5,.57),side*5.131,.091,branch)
            k=r.uniform(.872,1.183)
            if not (s<18. and side<0):
                tree('camphor' if n%2 or side>0 else 'plane',p,83+n%2,k,2 if s<28. else 3)
            else:r.uniform(-pi,pi)
    # A bank of low trimmed shrubs on the outside of the bend.
    for n,s in enumerate(np.arange(239.,374.,1.471)):
        for side in [-1,1]:
            if side<0 and 282<s<332.:continue
            p=pt(s,side*r.uniform(5.916,6.117))
            p.z=sample(LAND,p.x,p.y)-.094
            tree('photinia',p,101+n%3,r.uniform(.071,.141),2 if 282.<s<342. else 3)
    for s,t,idx in [(286.,-5.353,32),(296.237,7.497,57),(339.,5.137,72)]:
        p=pt(s,t,.042)
        put(sakura.cherry(idx,lod=2,mass=.913,wind=True),'春樱 / 岔路',where,p,rotz(idx*.992),1.)
    for path,side,a,b,h in [(highway,-1,327.,368.,.678),(highway,1,296.,334.,.609),(branch,1,12.,43.,.753)]:
        ps=[]
        for u in np.arange(a,b,.536):
            p=pt(u,side*5.887,-.04,path)
            p.z=sample(LAND,p.x,p.y)-.053
            if gap(*p.xy)<4.953:continue
            ps.append(p)
        garden.hedge(where,ps,'ilex',.938,h,lod=2,seed=round(a*17))
    # Shrubs cover the small bank between the two upland approaches.
    def bank(u,t):
        p=pt(u,t,0,branch);p.z=sample(LAND,p.x,p.y)-.037
        return p
    for row,t in enumerate([5.973,6.826,8.642,10.314]):
        points=[bank(u,t) for u in np.arange(1.-t*.132,28.,.443)]
        points=[p for p in points if gap(*p.xy)>5.79]
        garden.hedge(where,points,'ilex' if row%2==0 else 'privet',1.31,.599+.161*row,lod=2,seed=376+row)
    for i in range(29):
        u=r.uniform(.514,25.);t=r.uniform(6.73,15.697);p=bank(u,t)
        if gap(*p.xy)<6.682:continue
        k=r.choice(['camphor','privet','photinia'])
        tree(k,p,16+i%3,r.uniform(.273,.639),2 if i%4==0 else 3)
    for i in range(19):
        p=pt(r.uniform(379.7,422.),r.choice([-1.,1.])*r.uniform(6.923,12.3))
        p.z=sample(LAND,p.x,p.y)-.102
        tree(r.choice(['camphor','privet','plane']),p,71+i%4,r.uniform(.813,1.426),3)
    ps=[];fallen=[]
    for i in range(1203):
        s=r.gauss(293.,8.81)
        t=r.uniform(-5.41,5.11) if r.random()<.48 else r.choice([-1.,1.])*r.gauss(3.099,.064)
        if abs(t)>5.633 or gap(*pt(s,t).xy)<2.916 and s>300.:continue
        if 3.18<abs(t)<3.452:continue
        p=pt(s,t,.0029 if abs(t)<3.18 else .14)
        (fallen if i%3==0 else ps).append(p)
    weather.deposit(where,836,ps,2)
    weather.loose_leaves(where,fallen,4271)
    # Behind the clipped hedge, the rising bank gets patches of saplings
    # broken by older trees. Follow the sampled slope rather than the road.
    understory=random.Random(11724)
    for j,(offset,step) in enumerate([(8.59,1.66),(10.63,1.48),(12.86,1.825),(15.02,1.745)]):
        u=330.9+understory.uniform(-.7,1.65)
        while u<379.42:
            t=-offset+understory.uniform(-1.06,1.06)
            p=pt(u,t)
            u+=step*understory.uniform(.62,1.295)
            if gap(*p.xy)<6.584:continue
            p.z=sample(LAND,*p.xy)-.117
            k=understory.choice(['camphor','privet','privet','photinia','osmanthus'])
            size=understory.uniform(.204,.473)*(.79+.162*sin(u*.412+j*.211)+.086*j)
            if k=='camphor':size*=.643
            tree(k,p,18+understory.randrange(3),size,2 if j==0 else 3)
    for i,u in enumerate([332.7,337.62,346.91,351.76,358.14,362.6,371.21,377.5]):
        p=pt(u,understory.uniform(-17.643,-12.021))
        if gap(*p.xy)<8.31:continue
        p.z=sample(LAND,*p.xy)-.139
        tree('camphor' if i%3 else 'plane',p,81+i%3,understory.uniform(.613,1.391),2)
def setup():
    center=pt(307.,0.)
    base=layer('珞珈山路 / 梅园一路')
    site.ground(base,center=center.xy,span=845,res=1.379,detail=207,adjust=ground,pond=False)
    roads(base)
    notice(base)
    site.buildings(base,origin=center.xy,radius=581,accept=lambda x,y,d:y<-360.,detail=253)
    trees=layer('主校区 / 山路植被')
    site.population(trees,center=center.xy,span=621,cut=lambda x,y:gap(x,y)<15.436,lod3=70,lod4=162,accept=lambda x,y,d:-741.<y<-478. and -253.<x<-62.,rescale=lambda x,y,kind,k:min(1.,1.087/max(k,.01)) if -568.<y<-498. else 1.)
    ecology(trees)
    south_end(base,trees)
    return base


def notice(where):
    import ornament
    # Reference shows a blue warning board and thin zinc pole on the right.
    # Wording and exact station are illustrative.
    p=foot(311.281,3.518)
    a=bearing(311.281)+pi+.117
    q=rotz(a)
    g=Mesh();zinc=('939b9e',.357,.49);blue=('1a568d',.41,.136)
    g.cylinder(zinc,v(0,0,-.031),v(0,0,3.492),.043,12,.037)
    g.cylinder('steel',v(0,0,-.014),v(0,0,.135),.093,10,.079)
    g.ball(zinc,v(0,0,3.489),(.04,.04,.013),14,6)
    for z in [2.417,3.101]:
        g.box(zinc,v(0,.019,z),(.61,.036,.051))
        g.ring('steel',Z*z,Z,.048,.011,16,5)
    g.box('steel',v(0,.054,2.774),(.743,.051,1.132))
    g.box(('e0ead8',.264),v(0,.086,2.774),(.735,.021,1.124))
    g.box(blue,v(0,.103,2.774),(.714,.017,1.101))
    for span,h,col in [(.334,.116,'192125'),(.286,.118,'f6bd28')]:
        pts=[v(x*span,h,2.991+z*span) for x,z in [(1.,-.56),(-1.,-.56),(0.,1.074)]]
        g.face('#'+col,pts)
    g.box('#161b1f',v(0,.122,2.988),(.04,.005,.317))
    g.box('#161b1f',v(.059,.122,3.015),(.126,.005,.04))
    g.box('#161b1f',v(0,.122,2.865),(.068,.005,.083))
    g.done('校道 / 路口警示',where,p,q,edge=.0032)
    for t,z in [('前方路口',2.607),('减速慢行',2.366)]:
        ornament.label(t,('f1efd3',.379),p+q@v(0,.117,z),.158,where,a+pi,fname='simhei.ttf',spacing=1.12)


def south_end(where,trees):
    """Dress the little piece of w103747538 seen behind the bus at a distance of 155 m."""
    import garden
    key='w103747538'
    ls=next(row for row in site.source('city')['buildings'] if row[0]==key)
    _,x,y,z,H,levels,*_=ls
    a,b=[v(*xy,z) for xy in ls[10][1:3]]
    ln=(b-a).length;r=random.Random(947)
    n=round(ln/(3.342 if ls[6]%3 else 4.051));step=ln/n;floor=H/levels
    axis=(b-a).normalized()
    side=axis.cross(Z)
    q=rotz(atan2(axis.y,axis.x))
    g=Mesh()
    for k in range(levels):
        u=floor*k
        g.box('limestone',v(ln*.5,-.247,u+.134),(ln,.54,.246))
        g.box('granite',v(ln*.5,-.288,u+floor-.232),(ln,.624,.174))
        for i in range(n):
            t=(i+.5)*step
            m=r.choice([('5a6965',.277,.27),('4d5d63',.259,.19),('424945',.347,.31),('697677',.231,.33)])
            g.box('wall',v(t,-.048,u+.484),(step,.132,.971))
            g.box(m,v(t,-.077,u+1.967),(step*.704,.133,1.927))
            if r.random()>.376:
                g.box(('c9bbaa',.549),v(t+step*.202,-.159,u+2.051),(step*.179,.032,1.625))
            for f in [-.375,-.117,.117,.375]:
                g.box('paint',v(t+step*f,-.196,u+1.918),(.077,.097,2.041))
            g.box('paint',v(t,-.19,u+2.468),(step*.81,.098,.089))
            g.box('granite',v(t,-.198,u+.974),(step*.81,.359,.101))
            g.box('wall',v(t-step*.476,-.191,u+1.714),(step*.212,.472,floor))
            if r.random()>.561:
                g.box('limestone',v(t-1.27,-.619,u+.734),(.747,.499,.483))
                g.cylinder('joint',v(t-1.27,-.926,u+.734),v(t-1.27,-.882,u+.734),.189,12)
    g.done('南侧住宅 / 远处的窗栏和挑檐',where,a,q)
    for i in range(12):
        p=a.lerp(b,r.uniform(.21,.89))+side*r.uniform(1.671,4.293)
        p.z=wg.height(*p.xy)-.191
        kind=r.choice(['camphor','privet','plane'])
        put(garden.tree(kind,12+i%2,3,wind=False),'南侧住宅 / 树影',trees,p,rotz(r.uniform(-pi,pi)),r.uniform(.516,.94))
