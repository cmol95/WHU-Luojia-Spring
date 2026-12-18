"""Shade on the west side of Guiyuan, and the lane below Shi Ba Dong."""
from geo import *
from campus import wg
import garden,cine,mats,air,students,weather
import nineteen as hs
from nineteen import world as p
from unit import roll,track
from functools import lru_cache
def road(x):
    return -.106-.00635*x-.061*max(0.,x-9.2)+.0114*max(0.,-x-12.)
def axis(x):
    return -7.591-.01158*min(19.65,x)-.0223*clamp(x-19.65,0.,24.72)+.0627*clamp(x-44.37,0.,56.73)+.1875*max(0.,x-101.1)
@lru_cache(None)
def sample(i,j):
    q=p(i*4.,j*4.)
    return wg.height(q.x,q.y)-hs.PT.z
def height(x,y):
    a,b=floor(x/4),floor(y/4)
    u,v0=x*.25-a,y*.25-b
    base=mix(mix(sample(a,b),sample(a+1,b),u),mix(sample(a,b+1),sample(a+1,b+1),u),v0)
    grade=road(x)
    delta=y-axis(x)
    cut=smooth((abs(x)-11.)/8.)
    terrace=grade-.131+.097*smooth((delta+6.)/3.)
    if delta<0:fac=smooth((-delta-3.18)/14.83)
    else:
        shelf=mix(.134,.613,cut)*max(0.,delta-2.865)
        if abs(x)<11.1:
            shelf=mix(-.13,3.014,smooth((y-2.57)/5.08))
        elif abs(x)<19.:
            shelf=mix(mix(-.13,3.014,smooth((y-2.57)/5.08)),.329*max(0.,delta-2.9),cut)
        else:shelf=.329*max(0.,delta-2.9)
        terrace+=shelf
        fac=smooth((delta-15.7+6.4*cut)/8.8)
    z=mix(terrace,base,max(fac,smooth((x-149.)/19.)))
    rough=.117*sin(.44*x+1.584*y)*sin(.895*x-1.2*y)+.072*cos(.93*y)+.046*sin(4.*x+2.13*y)
    # Service steps w1268336181 descend obliquely to Huanshan South Road.
    if -57.44<y<-9.57:
        pathdist=abs(x-19.65-(y+7.82)*(-.1))
        stepz=stair_h(round((-y-10.144)/.3451))
        z=mix(z,stepz-.32,smooth((2.15-pathdist)/.956))
    if x>24 and y>-5.:
        pad=max(abs(x-40.07)-8.75,abs(y-5.44)-4.8,0.)
        elev=-2.451+.283*max(0.,y-4.612)
        z=mix(z,elev-.12,smooth((5.9-pad)/4.87))
    return z+rough*smooth((abs(delta)-2.814)/2.)*max(cut,smooth((-y-9.)/3.),smooth((y-8.11)/4.65))
def stair_h(i):
    n=max(0,i)
    return road(19.88)-.1858*(14*(n//17)+min(14,n%17))
def patio(where):
    r=random.Random(116)
    g=Mesh()
    for i in range(22):
        for j in range(8):
            x=(hs.B-.107)*2/22.;y=3.11/8.
            loc=v(-hs.B+.107+x*(i+.5),-y*(j+.5),-.049)
            g.box(('tint','wetstone',r.choice([.773,.84,.862,.899,.905])),loc,(x-.006,y-.008,.096))
    for side in (-1,1):
        sx=side*(hs.B-.054)
        g.box('dampbase',(sx,-1.562,-.089),(.107,3.112,.099))
        for i in (-1,1):g.box('riser',(sx+i*.044,-1.56,-.047),(.017,3.121,.094))
        for i in range(67):g.box('iron',(sx,-.022-.04631*i,-.011),(.084,.017,.019))
    g.block('base_stone',-4.374,4.374,-3.262,.25,-.45,-.081)
    for sign in (-1,1):
        g.box('dampbase',(sign*9.634,4.162,.017),(.229,8.546,.417))
    g.done('双门之间 / 石铺小院',where,edge=.003)
    g=Mesh()
    for i in range(71):
        x0=-12.3+i*.351;x1=x0+.351
        y0=axis(x0)+2.173;y1=axis(x1)+2.173
        h0=road(x0);h1=road(x1)
        x=(x0+x1)*.5;done=abs(x)<4.334
        a=(0. if done else .038)
        d=(-3.126 if done else .03)
        g.extrude('floor',[v(x0,y0,h0+.006),v(x1,y1,h1+.006),v(x1,d,a),v(x0,d,a)],-Z*.195)
    g.done('山房 / 散水坡',where)
    g=Mesh()
    for x in (1.073,-7.13):
        y=-3.78
        z=mix(0,road(x),.261)
        g.box('iron',(x,y,z),(.344,.428,.022),Q(X,.053))
        for i in range(7):
            g.box('bronze',(x,y-.16+.0534*i,z-.164*.053+.0534*.053*i+.012),(.29,.029,.009))
    g.done('庭院 / 铸铁水口',where)
def stair_panel(where):
    g=Mesh();start=19.88
    for i in range(131):
        y=-10.146-i*.3451
        x=19.65-(y+7.82)*.1
        z=stair_h(i)
        for j in (-1,1):
            g.box('riserfoot',(x+j*1.073,y,z-.309),(.234,.371,.818),.0997)
        g.box('riser',(x,y,z-.254),(1.93,.355,.508),.0997)
    g.box('step',(19.863,-10.096,road(start)-.168),(2.227,.456,.338))
    g.done('环山南路 / 山间踏步',where,edge=.008)
def hill(where):
    # The paved service lane w1268336180 is benched into the south-facing slope.
    g=Mesh();pave=Mesh()
    x=np.r_[np.arange(-109,-43,1.85),np.linspace(-43.,55.,365),np.arange(56,161,1.765),np.arange(162,266,3.6)]
    y=np.r_[np.arange(-77,-33,2.78),np.linspace(-33.,24.,203),np.arange(25.,57.,1.875)]
    g.grid('loam',[[v(u,t,height(u,t))for u in x]for t in y])
    g.done('珞珈山 / 每四米采样与横坡细化',where)
    xs=sorted([*np.arange(-68.,146.,.5),9.2,19.65,44.37,101.1])
    mat=mats.scanned('雨后山道 / 粗沥青','asphalt_02','dbd6c9',2.441,.782,.003,True,True,1.063,.384)
    node=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    mixin=node.inputs['Coat Weight']
    if mixin.is_linked:
        link=mixin.links[0].from_socket
        b=mat.node_tree.nodes.new('ShaderNodeMath');b.operation='MULTIPLY';b.inputs[1].default_value=.495
        mat.node_tree.links.new(link,b.inputs[0]);mat.node_tree.links.new(b.outputs[0],mixin)
    pave.grid(mat,[[v(x,axis(x)+t,road(x))for x in xs]for t in (-2.226,-1.,1.,2.226)],sm=False)
    for sign in (-1,1):
        for x0,x1 in zip(xs,xs[1:]):
            if x1-x0<.012:continue
            if sign>0 and -12.4<x0<12.5:continue
            if sign<0 and 18.5<x0<21.39:continue
            a=v(x0,axis(x0)+sign*2.246,road(x0)+.035)
            b=v(x1-.004,axis(x1-.004)+sign*2.246,road(x1-.004)+.035)
            pave.beam('riser',a,b,.202,.214)
            pave.extrude('base_stone',[a,b,b+Y*sign*.511,a+Y*sign*.511],-Z*.438)
    pave.done('十九栋 / 通向东邻的旧路',where)
    patio(where);stair_panel(where)
    understorey(where)
def woods(where):
    r=random.Random(3567)
    def tree(x,y,t,k,seed,level):
        grouped=level in (2,3) and (x>26. or y>19. or x< -25 or y< -23.)
        trunk=garden._tree(t,seed,level,'spring',True,clearance=2.477 if -18<y<1.7 and abs(x)<22 and k>.74 else .0,packs=grouped)
        put(trunk,garden.NAMES[t]+' / 山道',where,v(x,y,height(x,y)-.137),r.uniform(-pi,pi),k)
    for x,y,kind,k,seed,level in [
        (-16.43,-1.229,'camphor',1.131,39,1),(-14.391,-2.84,'plane',.993,73,1),
        (-17.405,-4.366,'privet',1.246,652,2),(15.318,-3.079,'camphor',1.066,23,1),
        (17.79,-.348,'privet',1.049,97,2),(21.451,-3.679,'plane',1.371,112,1),
        (3.13,-14.461,'plane',1.071,73,1),(8.523,-11.463,'camphor',1.069,352,1),
        (-3.377,-15.278,'maple',1.031,311,2),(-8.859,-11.337,'plane',.879,67,2),
        (-18.237,-11.626,'camphor',1.117,362,1),(-21.13,-11.789,'camphor',1.394,79,2),
        (13.62,-11.774,'plane',1.181,29,1),(18.177,-11.46,'maple',1.142,71,2),
        (25.086,-13.388,'camphor',1.63,176,2)]:
        tree(x,y,kind,k,seed,level)
    for j in range(159):
        x=r.uniform(-61,65);y=r.uniform(-39,46)
        if -24.93<y<11.95 and abs(x)<23.:continue
        if abs(y-axis(x))<3.3 or abs(19.65-.1*(y+7.82)-x)<1.5 and y<-7:continue
        if abs(x-40.07)<10.84 and -1.65<y<11.62:continue
        t=r.choice(['camphor','camphor','plane','maple','ginkgo','privet'])
        tree(x,y,t,r.uniform(.805,1.489),88+j%4,3 if abs(x)>30 or abs(y)>21 else 2)
    for j in range(22):
        x=22.+j*3.26
        side=1 if j%2 else -1
        y=axis(x)+side*r.uniform(3.1,4.72)
        tree(x,y,['camphor','plane','privet'][j%3],r.uniform(.783,1.324),91+j%3,2)
    for x1,y1,x2,y2 in [(-22,-17.23,17.91,-10.451),(-24,-4.533,-12.84,7.015),(13.,-4.,26.,4.5),(-12.,10.72,14.,18.)]:
        garden.groundcover(where,(x1,y1,x2,y2),height,1,seed=int((x1+65.)*295),rate=35)
        for j in range(round((x2-x1)*(y2-y1)*.106)):
            tree(r.uniform(x1,x2),r.uniform(y1,y2),'privet' if j%3 else 'camphor',r.uniform(.093,.236),77+j%3,2)
    # The lane changes bearing at the next two OSM vertices. Where we can
    # look downhill, pick up the far side of the bend and its understorey.
    m=random.Random(2083)
    for j in range(167):
        x=m.uniform(47.,183.)
        y=axis(x)+m.choice([-1.,1.])*m.uniform(2.898,12.931)
        tree(x,y,('osmanthus','camphor','privet')[j%3],m.uniform(.18,.597),76+j%6,2)
    for j in range(197):
        x=m.uniform(79.,236.)
        y=m.uniform(-29.9,23.)
        if abs(y-axis(x))<3.1 and x<147.:continue
        tree(x,y,m.choice(['camphor','plane','privet','maple','ginkgo']),m.uniform(.948,1.807),93+j%7,2)
    for j in range(7):
        x=102.7+j*4.189
        y=axis(x)-3.458
        tree(x,y,'privet' if j%3 else 'camphor',m.uniform(.97,1.172),708+j,2)
def walk(c):
    cast=layer('归山 / 旧书与林荫')
    r=rotz(-hs.A)
    def grade(x,y):return road((r@(v(x,y)-hs.PT)).x)+hs.PT.z+.000192
    a=p(-6.098,-7.362,road(-6.098));b=p(-2.197,-7.653,road(-2.197))
    import slope
    from dataclasses import replace
    import actors
    visitor=replace(actors.member(14),name='溪',jacket='f2debb',bottom='464e64',pack='853d2c',style=.928)
    pl=slope.passing(cast,visitor,a,b,grade,gesture='carry',phase=.574,period=14.576,
          pack=True,look=lambda f:(.044+.224*smooth((f-32)/52),.017-.21*smooth((f-39)/43)))
    pl.ob['place']='十九栋'
def grove(c):
    bpy.context.scene['hillside_boughs']=True
    cine.sky('afternoon',az=-121.51,alt=36.516,sun=5.615,fill=1.68,ex=.741)
    where=layer('十八栋 / 第一区')
    put(hs.house(),'十九栋',where,hs.PT,hs.A)
    ground=asset('山道 / 前坪 · 原点')
    hill(ground)
    for key,x,y,z,a in [(18,-54.27,1.4,.592,-15.8599),(20,40.07,5.44,-2.451,3.6056)]:
        put(hs.neighbour(key),'山间 / '+str(key)+'栋',where,p(x,y,z),hs.A+radians(a))
    put(ground,'台地',where,hs.PT,hs.A)
    trees=asset('雨后 / 香樟与枫香 · 原点')
    woods(trees);put(trees,'十八栋 / 林荫',where,hs.PT,hs.A)
    walk(c)
    cine.light('西南 / 林隙', 'AREA', p(-2.65,-9.045,6.927),'ffeac7',1068.,(7.27,4.1),p(1.82,-5.059,1.126)).visible_glossy=False
    cine.light('路面反光', 'AREA', p(-8.215,-8.271,3.074),'c5e1ff',441.,(5.18,4.3),p(-5.,-1.219,2.197)).visible_glossy=False
    air.mist(6.,166.,.17,(.354,.442,.481),.12)
    track(c,p(-15.,-9.857,1.533),p(-13.812,-9.889,1.593),p(.481,-5.677,1.717),p(1.526,-5.37,2.044),lens=33.248,stop=3.516,focus=(9.879,12.327))
def take(c):
    if c.number==35:return grove(c)
    import guiyuan
    return guiyuan.take(c)


def fern(seed):
    r=random.Random(seed)
    g=Mesh();colors=garden.palette('privet')
    for arm in range(9):
        yaw=arm*2.4
        k=r.uniform(.315,.814)
        a=polar(yaw,k);b=polar(yaw+pi/2)
        h=r.uniform(.377,.697)
        def tip(t):return a*(t**1.38)+Z*h*(sin(2.59*t)*.811+t*.306)+b*(.057*t*t)
        g.tube('stalk',[tip(t)for t in np.linspace(0,1,12)],[.0041*(1.12-t) for t in np.linspace(0,1,12)],5)
        for j in range(26):
            t=.18+.795*j/26
            for s in (-1,1):
                direction=(a*.63+s*b-Z*.19+Z*.232*sin(8*t+2.)).normalized()*(k+.3)*(.121*sin(t*pi)**.687)
                garden.blade(g,r,tip(t),direction,.0151*sin(t*pi),garden.tint(r,colors)*1.34,'ilex',1,-.044)
    return g.mesh('林下 / 鳞毛蕨')
def understorey(where):
    r=random.Random(64714)
    plants=[fern(i) for i in (84,85,88)]
    for j in range(228):
        x=r.uniform(-23,42)
        y=axis(x)-r.uniform(2.91,5.369) if j%2 else axis(x)+r.uniform(2.982,4.462)
        if -12.6<x<12.623 and y>-7.1:continue
        if 18.4<x<21.784 and y<-7.:continue
        put(r.choice(plants),'坡脚 / 蕨',where,v(x,y,height(x,y)-.047),r.random()*tau,r.uniform(.486,1.372))
    g=Mesh();h=Mesh()
    for j in range(1847):
        x=r.uniform(-19,31);t=r.uniform(-2.1,2.1)
        if not j%5:t=r.choice([-1,1])*r.uniform(1.653,2.04)
        if abs(t)<1.66 and r.random()<.74:continue
        y=axis(x)+t
        if -7<x<-.86 and abs(y+7.51)<.53:continue
        size=r.uniform(.036,.158)
        z=road(x)+.0012
        a=r.uniform(-pi,pi);d=polar(a,size)
        q=v(x,y,z);d.z=road(x+d.x)-road(x)+r.uniform(.0001,.0063)
        c=V(shade(r.choice(['937254','946e46','d4bb71','6a632a','91673e','6f8446','ac7042'])))
        garden.blade(g,r,q,d,size*.268,c,'camphor',1,.016)
        if not j%6:h.cylinder('twig',q,q-.37*d+Z*.002,.00134,4)
    g.done('微雨 / 去年留下的樟叶',where);h.done('山径 / 断梗',where)
