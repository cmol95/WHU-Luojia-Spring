"""Lingbo waterfront rebuilt as of the third phase of the East Lake greenway.
Beam spans and shore profiles approximate elevations from two aerial views."""
from geo import *
import dock,mats,garden,geoscene as site,ornament,lingbo,lingbo_lane
from dock import world as w
ROAD=dock.footprint('w122891502')
CYCLE=dock.footprint('w455186802')
def nearby(a):
    k=a[(a[:,0]>-278)&(a[:,0]<235)]
    return k[np.argsort(k[:,0])]
def interpolation(a):
    b=nearby(a)
    return lambda x:np.interp(x,b[:,0],b[:,1])
road=interpolation(ROAD)
cycle=interpolation(CYCLE)
sandline=dock.footprint('凌波门沙滩')
edge=interpolation(sandline[:30])
bank=interpolation(sandline[30:])
def terrain(x,y,h):
    h=site.low_terrain(x,y,h)
    u,t=dock.uv(x,y);q=bank(u);r=road(u);c=cycle(u)
    val=np.minimum(site.smoothv((212-abs(u))/76),site.smoothv((t-r+28.)/13.))
    val*=site.smoothv((155.-t)/64.)
    # Native terrain is tucked under the modelled sand, stairs and pavements.
    grade=np.clip(.12+(q-t-2.24)*.24,-1.381,2.17)
    grade=np.where(t<c-1.273,2.377,grade)
    grade=np.where(t<r-5.1,2.451+(r-t-5.1)*.0188,grade)
    grade=np.where((abs(u)>97.9)&(t<r+5.1),2.62,grade)
    return lingbo_lane.flatten(u,t,h*(1.-val)+val*(grade+dock.P.z))
def cut(x,y):
    u,t=dock.uv(x,y)
    return (-151<u<152 and t>road(u)-24.5) or (-81<u<-57 and -102<t<-58)
def sand():
    m,n=mats.make('浴场 / 水下砂砾','c4a26d');p=n.coord()
    a=n.noise(p,2.1,4,.72);b=n.noise(p,133.,2,.638)
    tone=n.mix('a7936b','dfcda5',n.ramp(a,.31,.672))
    wet=n.ramp(n.add(n.split(p)[2],n.mul(b,.09)),.19,.472,1.,0.)
    tone=n.tint(tone,(.484,.516,.412),wet)
    n.output(n.pbr(tone,n.ramp(wet,.0,1.,.827,.319),nrm=n.bump(b,.0017,.673)))
    return m
def stripe(g,material,xs,a,b,za,zb=None,depth=.13):
    if zb is None:zb=za
    rows=[]
    for fun,h in ((a,za),(b,zb)):
        rows.append([v(x,fun(x),h) for x in xs])
    g.grid(material,rows)
    if depth:
        for side,row in enumerate(rows):
            g.grid(material,[row,[p-Z*depth for p in row]],sm=False,flip=side==0)
def shoreline(lib,n):
    r=random.Random(443)
    g=Mesh();alley=Mesh();sandg=Mesh();beach=sand()
    rows=[]
    for h in np.linspace(-.71,1.16,61):
        line=[]
        for x in np.linspace(-94.49,94.49,379):
            y1=bank(x);y2=edge(x)
            y=mix(y1,y2,1-h)
            shoal=min(.931,.103*abs(y1-y2))
            z=h*shoal-.158+.023*sin(x*9.7)*sin(y*6.49)+.046*sin(x*2.38+y)+.031*sin(x*.68+y*2.376)
            line.append(v(x,y,z))
        rows.append(line)
    sandg.grid(beach,rows,flip=True)
    sandg.done('凌波门 / 砂岸',lib)
    xs=np.linspace(-94.57,94.65,191)
    # Continuous stepped slope, stones capped just below the pavement to avoid intersections.
    stripe(g,'wetstone',xs,lambda x:bank(x)-2.49,bank,1.216,depth=1.471)
    stripe(g,'riserfoot',xs,bank,lambda x:bank(x)+.176,.983,depth=1.6)
    stripe(g,('#c8a54b',.586),xs,lambda x:bank(x)-2.31,lambda x:bank(x)-1.833,1.224,depth=.036)
    def tread(x,i):
        return mix(bank(x)-2.46,min(cycle(x)+3.16,bank(x)-4.88),i/9)
    for i in range(9):
        stripe(g,'riser',xs,lambda x:tread(x,i+1),lambda x:tread(x,i),1.216+(i+1)*.1618,depth=1.762)
        stripe(g,'limestone',xs,lambda x:tread(x,i)-.052,lambda x:tread(x,i)+.018,1.221+(i+1)*.1618,depth=.03)
    stripe(g,'base_stone',xs,lambda x:cycle(x)+1.755,lambda x:tread(x,9),2.684,depth=1.37)
    xs=np.arange(-180.,182.,1.5)
    stripe(alley,'road',xs,lambda x:road(x)-3.79,lambda x:road(x)+3.79,2.687,depth=.46)
    stripe(alley,'wetstone',xs,lambda x:road(x)-12.34,lambda x:road(x)-3.785,2.824,depth=.59)
    stripe(alley,'wetstone',xs,lambda x:road(x)+3.79,lambda x:cycle(x)-1.736,2.79,depth=.592)
    stripe(alley,('tint','road',1.55),xs,lambda x:cycle(x)-1.758,lambda x:cycle(x)+1.763,2.701,depth=.478)
    for j in (-1,1):
        stripe(alley,'limestone',xs,lambda x:cycle(x)+j*1.626-.043,lambda x:cycle(x)+j*1.626+.043,2.706,depth=.03)
    for x in np.arange(-178,176,4.161):
        if -76<x<-53:continue
        stripe(alley,'paint',[x,x+1.96],lambda x:road(x)-.069,lambda x:road(x)+.069,2.696,depth=.018)
    for x in (-70.66,-56.616):
        for i in range(9):
            g.box('paint',(x,road(x)+.837*(i-4),2.696),(3.52,.351,.008),.026)
        for i in range(5):
            g.box('paint',(x-.303,cycle(x)+.691*(i-2),2.71),(3.13,.276,.008),.03)
    # Gate apron and kerb. Keep the access lanes open.
    for i in (-1,1):
        u=-73.108 if i<0 else -57.625
        for j in range(4):
            x=u+j*1.388*i;y=road(x)-4.35
            g.cylinder('iron',(x,y,2.784),(x,y,3.177),.072,15)
            g.cylinder('steel',(x,y,3.117),(x,y,3.169),.074,15)
    g.done('沿湖 / 台阶与无障碍带',lib)
    alley.done('东湖南路 / 两车道与书香道',lib)
def furniture(lib,n):
    r=random.Random(43564);g=Mesh()
    for x in np.arange(-85.1,73,10.43):
        if -76<x<-68 or -4<x<4:continue
        y=bank(x)
        if x>60:continue
        for j in range(3):
            h=1.216+(2+j*2)*.1618
            v0=mix(y-2.46,min(cycle(x)+3.16,y-4.88),(2+j*2-.52)/9)
            theta=atan2(bank(x+.6)-bank(x-.6),1.2)
            for k in range(4):
                g.box('cedar',(x,v0+(k-1.5)*.072,h+.048),(4.48,.066,.092),theta)
        if x<40 and not -45<x<-15:
            py=cycle(x)+2.55
            g.box('cement',(x-2.1,py,2.903),(2.903,.747,.421))
            for i in range(18):
                p=v(x+r.uniform(-3.47,-.724),py+r.uniform(-.224,.226),3.11)
                g.ball(r.choice(['#4a6034','#425833','#364e2e']),p,(.263,.244,r.uniform(.122,.247)),7,4)
    for x in np.arange(-145,146,4.65):
        if -76.<x<-58.:continue
        g.box('iron',(x,cycle(x)-2.12,3.181),(.064,.064,.788))
        g.box('steel',(x,cycle(x)-2.12,3.411),(.066,.066,.116))
    for x in np.arange(-137.6,145.,21.06):
        if -74<x<-59:continue
        a=v(x,cycle(x)-2.346,2.79)
        g.cylinder('iron',a,a+Z*5.645,.085,13,.052)
        g.cylinder('iron',a,a+Z*.445,.158,14,.131)
        g.tube('iron',curve([a+Z*5.58,a+Z*6.16-Y*.187,a+Z*6.542-Y*.934],6),.043,10)
        g.box('iron',a+Z*6.562-Y*1.12,(.193,.894,.087))
        g.box(('light','ffcf8d',3.67 if n==52 else .261),a+Z*6.51-Y*1.12,(.142,.762,.029))
    # Existing bus stop on the lakeside. Local template graphics are made from geometry.
    x=-32.82;y=cycle(x)-2.235;z=2.815
    g.box('iron',(x,y,z+3.168),(11.613,1.53,.172))
    g.box('darkglass',(x,y+.29,z+1.57),(11.37,.049,2.69))
    for xx in (-5.71,-2.053,1.968,5.623):
        g.box('iron',(x+xx,y,z+1.637),(.128,.232,3.24))
    for i,col in enumerate(('#b7ccba','#cd9989','#bed2db')):
        g.box(col,(x+(i-1)*3.7,y+.324,z+1.688),(3.528,.021,1.717))
    ornament.label('东 湖 南 路    ·    凌 波 门','paint',(x,y+.788,z+3.174),.127,lib,angle=pi,fname='simhei.ttf')
    for x in np.arange(-148.,138.,4.221):
        if -79<x<-55:continue
        y=road(x)-8.958
        k=atan2(road(x+.5)-road(x-.5),1.0)
        g.box('riser',(x,y,3.197),(.38,.422,.864))
        g.box('granite',(x,y,3.689),(.459,.479,.157))
        g.box('base_stone',(x+2.1,y+2.1*k,2.965),(4.257,.256,.312),k)
        if not -80<x<-54:
            g.box('iron',(x+2.122,y+2.1*k,3.491),(4.157,.037,.038),k)
            for dx in np.arange(.208,4.19,.204):g.box('iron',(x+dx,y+dx*k,3.309),(.026,.026,.42))
    g.done('座椅 / 绿化池 / 站台 / 道路照明',lib)
def forest(lib,n):
    r=random.Random(2304)
    for j in (0,1):
        for x0 in np.arange(-157,165,9.07 if j==0 else 8.04):
            x=x0+r.uniform(-.844,.844)
            if -75.56<x<-53.827 or j==0 and -41<x<-25:continue
            y=cycle(x)-2.524 if j==0 else road(x)-6.243
            k=r.uniform(.791,1.143)*(.819 if -84<x<-55 else 1.)
            close=n==4 and abs(x+70)<26
            lod=1 if close else 3 if abs(x)<104 else 4
            a=garden.tree('plane',r.choice([85,99,105,107]),lod,'spring',close)
            put(a,'东湖绿道 / 悬铃木',lib,(x,y,2.749),r.uniform(-pi,pi),(k,k,k*.962))
    for x in np.arange(-148.,140.,4.818):
        if -79.<x<-52.:continue
        y=road(x)-r.uniform(11.5,17.57)
        k=r.uniform(.942,1.698)
        kind=r.choice(['camphor','camphor','sequoia','osmanthus'])
        a=garden.tree(kind,r.choice([177,185]),(2 if -98<x<-41 else 3) if n==4 else 4,'spring',False)
        put(a,'凌波门 / 林带',lib,(x,y,2.38),r.uniform(-pi,pi),k)
def build(where,n):
    lib=dock.scene(where,'凌波门 / 水岸')
    shoreline(lib,n);furniture(lib,n)
    forest(lib,n)
    lingbo.gate(where,2.985)
    passers(where,n);signage(lib,n);border(lib,n)
def passers(where,n):
    import students,bicycles
    cast=layer('演员 / 绿道早晚',where)
    def walk(actor,u,u1,off,level,side,gesture='',lod=2,order=0):
        path=road if side=='r' else cycle if side=='c' else bank
        students.passing(cast,actor,w(u,path(u)+off,level),w(u1,path(u1)+off,level),
                         gesture=gesture,lod=lod,period=14.74-.41*order,phase=order*.218)
    if n==4:
        walk(5,-75.22,-71.977,-4.895,2.824,'r','',1,1)
        walk(11,-63.433,-67.16,-5.195,2.832,'r','carry',1,0)
        walk(4,-64.316,-67.875,-4.542,2.832,'r','',1,3)
    if n in (52,43):
        t=(bpy.context.scene.frame_end-1)/24
        for j,(actor,u,ds,off) in enumerate([(7,24.,-1.07,-.79),(12,-26.,1.08,-1.54),(2,-27.,1.15,-.93),(8,66.,-.96,-.84),(6,-55.,-.93,-1.68),(10,2.74,.943,-1.417),(1,7.89,1.07,-1.92)]):
            walk(actor,u,u+ds*t,off,1.216,'b','',2,j)
        for j,(actor,u) in enumerate([(4,-39.97),(13,-75.57),(9,-33.15),(0,-35.111)]):
            students.person(cast,actor,w(u,cycle(u)-2.729,2.789),dock.A+(-.085 if j!=2 else .389),'stand','phone' if j==2 else '',lod=2)
        # One bicycle traverses the new greenway while the camera rises.
        ride=layer('演员 / 晚课之后',where)
        turn=lambda f:bicycles.PHASE+f/bicycles.PEDAL_COUNT
        root=bicycles.bike(ride,turn=turn,lod=1,col='49746c')
        bicycles.rider(ride,root,turn,0)
        for f in range(-3,bpy.context.scene.frame_end+5):
            x=-41.65+(f-1)*bicycles.SPEED/24
            channel(root,'location',f,w(x,cycle(x)+.673,2.701))
            channel(root,'rotation_euler',f,(0,0,dock.A+pi/2+atan2(cycle(x+.436)-cycle(x-.436),.872)))
        linear(root)
    for i,x in enumerate((-77.42,-76.48,-75.721,-55.11,-54.185,-53.141,-30.01,-31.41,-30.72)):
        y=road(x)-7.591 if i<6 else cycle(x)+2.646
        z=2.841 if i<6 else 2.698
        bicycles.parked(cast,w(x,y,z),dock.A+pi-.187+.063*i,['b99b36','325746','338f90','623e34'][i%4],2)
def signage(lib,n):
    x0=-32.82;y=cycle(x0)-2.235+.356;z=2.815+1.688
    g=Mesh();rng=random.Random(738)
    # A hand-drawn map of the water in the curbside shelter.
    x=x0-3.7
    for i in range(9):
        xx=x+rng.uniform(-1.28,1.285);zz=z+rng.uniform(-.52,.521)
        g.ball('#628d81',(xx,y+.014,zz),(rng.uniform(.13,.425),.008,rng.uniform(.116,.251)),11,5)
    for j0 in range(3):
        g.tube(('#50756f','#869268','#755c45')[j0],[v(x+i*.168,y+.034,z+.191*(j0-1)+.232*sin(i*.468+j0)) for i in range(-9,10)],.026,5)
    for i in range(14):
        g.box('ink',(x0+3.7,y+.003,z+(i-6.5)*.102),(3.116,.012,.016))
        g.box('ink',(x0+3.7+(i-6.5)*.21,y+.003,z),( .025,.014,1.43))
    for x in (x0-1.35,x0+1.35):g.box('#933b2e',(x,y+.036,z),(.053,.028,1.267))
    ornament.label('东 湖 绿 道','paper',(x0,y+.048,z+.265),.291,lib,angle=pi,fname='simkai.ttf')
    ornament.label('凌 波 门','paper',(x0,y+.048,z-.272),.214,lib,angle=pi,fname='simhei.ttf')
    g.done('站牌 / 湖湾略图',lib)
def border(lib,n):
    g=Mesh();r=random.Random(21984)
    # Extend the bank beneath the trees and blend into the main shoreline.
    for i,sgn in enumerate((-1,1)):
        start=94.528*sgn
        point=bank(start)
        for step in range(16):
            xx=start+sgn*step*3.71
            f=step/16
            y=point+sgn*(-.195 if i else -.052)*3.71*step
            p=v(xx,y,1.028-.364*f)
            g.box('riserfoot',p-Z*.913,(3.79,.652,1.963),-.157 if i else -.049)
            g.box('bluestone',p-Y*.021,(3.81,.701,.168),-.157 if i else -.049)
            gap=y-cycle(xx)
            if gap>.803:
                g.box('base_stone',p-Y*(gap*.47)-Z*.286,(3.88,gap,.445),-.143 if i else -.042)
            for k in range(r.randint(1,4)):
                k0=r.uniform(.401,.879)
                g.ball('base_stone' if r.random()<.45 else 'riserfoot',p+v(r.uniform(-1.76,1.76),r.uniform(-.17,1.656),-.741+r.uniform(-.378,.225)),(k0,k0*.862,k0*.794),7,4,rot=rotz(r.uniform(-pi,pi)),sm=False)
            if step%2==0:
                put(garden.tree('willow' if step%6==0 else 'camphor',415+step%3,4,'spring',False),'凌波门 / 护岸林',lib,p-Y*1.265-Z*.271,r.uniform(-pi,pi),r.uniform(.768,1.141))
    for k in range(59):
        x=r.uniform(-144.,150.)
        if -84<x<-56 or -43<x<-21:continue
        y=road(x)-r.uniform(8.16,13.68)
        put(garden.tree('privet' if k%3 else 'osmanthus',83+k%3,4,'spring',False),'沿湖 / 林下灌木',lib,(x,y,2.52),k*.884,r.uniform(.363,.743))
    for k in range(26):
        x=r.uniform(-98,-44)
        if -78.731<x<-49.26:continue
        y=r.uniform(-94,-64.05)
        put(garden.tree('sequoia' if k%2 else 'camphor',46+int(k%3),3 if n==4 else 4,'spring',False),'门内 / 杉樟',lib,(x,y,2.813),k*1.16,r.uniform(.956,1.429))
    lingbo_lane.way(lib,n)
    g.done('东湖 / 护坡石',lib)
