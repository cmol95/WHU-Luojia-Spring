"""S24. Stone bridge and secondary court between Guiyuan Road and Guiyuan track."""
from geo import *
from songqing import p,PT,A,M,D,H,B,T,rendercoat,TRUSS
import songqing as sq,geoscene as site,garden,cine,unit,air,mats,oval
from campus import wg
from functools import lru_cache
from bisect import bisect
IV=M.inverted()
def terrain(x,y):
    rise=.057*max(y*-1.-35.,0)*smooth((-y-35)/9)
    north=.077*max(x-32.,0)*smooth((x-32.)/8)
    south=.043*max(-x-29.,0)*smooth((-x-29.)/7)
    xx=abs(x)
    if y<14:return max(.0,rise+north+south)
    if y>47.:return -6.077
    # Brief drop at the service level. Add a plinth before the terraces and steps descend.
    return north*smooth((38-y)/15)+south*smooth((38-y)/15)-2.798*smooth((y-13.65)/2.28)*smooth((17.1-xx)/4.55)-2.797*smooth((y-21.2)/11.3)*(1-smooth((17.1-xx)/4.55))-3.28*smooth((y-36.6)/10.34)
def xy(key):
    return [(IV@v(x,y,0)).xy for x,y in wg.objects[key]['xy']]
def strip0(g,pts,width,off,mat='road',edges=False):
    path=site.path(pts,1.039,terrain)
    site.strip(g,path,width,mat,off,.137,fn=terrain,edges=edges)
def town(where):
    g=Mesh()
    pts=[]
    for i in range(114):
        y=-125.+i*2.56
        vals=[]
        for j in range(141):
            x=-170.+j*2.66
            vals.append(v(x,y,-3.620 if abs(x)<H+2.1 and -B-1.75<y<23.31 else terrain(x,y)-.144))
        pts.append(vals)
    g.grid('grass',pts)
    for mat,x0,x1,y0,y1,z0,z1 in [('loam',-52,56,-51.,13.59,-.288,-.084),('wetstone',-45.11,39.71,-34.59,13.3,-.211,-.014),('base_stone',-39.74,39.52,9.11,21.033,-.188,-.053)]:
        for x2,x3 in [(x0,-H+.151),(H-.151,x1)]:g.block(mat,x2,x3,y0,y1,z0,z1)
        if y0<-B:g.block(mat,-H,H,y0,-B+.031,z0,z1)
    for a0,a1 in [(-19.4,-14.731),(14.728,19.36)]:
        g.block('riser',a0,a1,14.,21.04,-3.162,-.028)
    r=random.Random(1986)
    # Paved entrance apron and the two threshold steps.
    for i in range(5):
        for j in range(15):
            x=-3.445+i*1.378;y=-31.72+j*1.176
            g.block(('tint','tilefloor',r.choice([.907,.928,.979,1.126])),x+.005,x+1.373,y+.005,y+1.171,-.063,0.)
    for side in [-1.,1.]:
        for i in range(12):
            for j in range(15):
                x=3.447+i*1.426;y=-31.72+j*1.176
                if i>6 and j>11:continue
                g.block(('tint','wetstone',r.choice([.733,.872,.779])),side*(x+.005),side*(x+1.421),y+.005,y+1.171,-.063,-.003)
        for j in range(24):
            x=25.073;u=j*1.61-18.117
            for i in range(7):
                g.block(('tint','base_stone',r.choice([.836,.872,.947])),side*(x+1.292*i+.004),side*(x+1.292*(i+1)-.004),u+.006,u+1.604,-.144,.0)
        for y in [9.927,-9.927]:
            g.box('worn',(21.14*side,y,.078),(7.811,16.433,.398))
    g.block('worn',-15.63,15.63,13.594,27.159,-3.222,-2.823)
    street=xy('w1445675325')[:-1]+xy('w103948547')[:14]
    strip0(g,street,5.59,.034,'road',True)
    strip0(g,xy('w1444783626'),5.181,.041,'road',True)
    for k in ['w169549508','w1444623481','w1444793361','w1443133714','w1445675329','w1444623478','w1444623477','w1444623476']:
        strip0(g,xy(k),1.775,.02,'wetstone',True)
    # w1445675340 is level where it approaches the lower door under the gallery.
    path=site.path([xy('w1445675340')[0],(-8.549,26.72),(-8.487,24.06),(-7.311,22.035),
                    (-6.04,21.611),(-1.545,21.431),(-.458,21.154),(0.,20.843)],
                   .681,lambda x,y:D.lower-3.106-.039)
    site.strip(g,path,1.775,'wetstone',.035,.122,fn=lambda x,y:D.lower-3.106-.039,edges=False)
    # West steps at the top of the slope. The benches in the shoulder are staggered.
    for i in range(16):
        y=37.678+(.549*i);z=-2.751-.205*i
        g.block('step',-20.041,19.415,y,y+.555,z-1.758,z)
        g.block('riser',-20.041,19.415,y+.553,y+.618,z-.216,z-.006)
    for xx in [-20.33,-10.,.61,9.74,19.6]:
        g.beam('base_stone',(xx,37.419,-2.64),(xx,46.568,-5.978),.382,.914)
    strip0(g,[(-124,47.48),(125,48.91)],3.266,.066,'road')
    g.done('桂园路转弯 / 路缘、人行道和服务间标高',where,PT,A)
    pitch=Mesh();oval.track(pitch,r=36.48,half=42.154,lod=1)
    oval.pitch(pitch,l=49.219,w=33.719,dense=True,lod=1)
    pitch.block(('517869',.66),-108,105,-58,60,-.51,-.037)
    pitch.done('桂园操场 / 西侧',where,p(-13.94,107.334,-6.041),A+.0224)
    g=Mesh()
    for key in ['w1382713355','w1382713356','w1382713357','w1382713358','w1382713359','w1382713360']:
        pts=xy(key)[:4];x=sum(v.x for v in pts)*.25;y=sum(v.y for v in pts)*.25
        x0=Mesh()
        x0.block(('a8564d',.682),-8.943,8.943,-4.482,4.482,-.057,.012)
        for sg in [-1,1]:
            x0.box(oval.BP,(0,sg*4.389,.015),(17.706,.061,.004))
            for t in [3.05,8.799]:x0.box(oval.BP,(sg*t,.0,.015),(.061,8.836,.004))
            x0.cylinder('steel',(0,sg*4.491,.0),(0,sg*4.491,2.59),.049)
        x0.box(oval.BP,(0,.0,2.366),(.071,9.016,.068))
        g.join(x0,(x,y,-6.038),rotz(.022))
    g.done('桂园 / 排球网柱',where,PT,A)
def campus_trees(where):
    r=random.Random(626)
    trees=asset('体育馆外 / 圆柏与樟树')
    g=Mesh()
    # Long-lived conifers in tree boxes, east entrance. The centre is kept clear between them.
    for i,(x,y,s) in enumerate([(-10.17,-18.641,1.053),(-7.32,-17.497,.956),(-5.442,-17.225,.811),
            (8.552,-18.194,.973),(13.01,-19.34,.542),(17.46,-19.88,.837),(29.734,-6.653,.803),(-31.683,-3.181,.943)]):
        a=1.388 if i not in (1,2) else .831
        g.box('dampbase',(x,y,.086),(a*2,a*1.91,.182))
        g.box('loam',(x,y,.181),(a*2-.054,a*1.91-.066,.027))
        for dx in [-1,1]:
            g.box('wetstone',(x+dx*a,y,.143),(.127,2.05*a,.282))
            g.box('wetstone',(x,y+.966*dx*a,.143),(a*2,.131,.282))
        put(garden.tree('cypress',[193,53,144,130][i%4],2),'圆柏 / 馆前',trees,v(x,y,.149),r.uniform(0,tau),(s,s,s*1.053))
    vplants=[(30.351,10.261,1.112,'camphor'),(-23.476,-20.731,1.188,'camphor'),(34.928,6.758,.837,'privet'),(27.064,6.236,.763,'privet'),
            (-26.476,-21.864,1.423,'plane'),(-22.469,-23.761,1.478,'camphor'),(-27.714,-10.136,.742,'osmanthus'),(36.115,-23.14,1.212,'camphor')]
    for i,(x,y,s,k) in enumerate(vplants):
        put(garden.tree(k,47+i,2),garden.NAMES[k],trees,v(x,y,terrain(x,y)-.027),r.uniform(0,tau),s)
    for j in [-1,1]:
        for x,y in [(21.817,25.33),(28.295,24.31),(35.862,22.088),(19.133,31.782),(33.067,33.579),(44.27,22.731)]:
            # Keep the lens in a gap between two branches over the western path.
            a=r.uniform(0,tau)
            if j<0:a-={35.862:.36,44.27:.10}.get(x,0.)
            if j<0 and x==33.067:y=36.079
            put(garden.tree('camphor',81+(round(x)%3),2),'坛下乔木',trees,v(x*j,y,terrain(x*j,y)-.17),a,r.uniform(.972,1.541))
        for y in range(-51,46,6):
            x=j*r.uniform(44.,53.)
            if x>0 and y<4:continue
            if y==33 and abs(x+44.497)<.02:x,y=-42.247,32.
            k=r.choice(['camphor','camphor','sequoia','plane','privet'])
            put(garden.tree(k,r.choice([41,54]),3),garden.NAMES[k],trees,v(x,y,terrain(x,y)-.167),r.uniform(0,tau),r.uniform(.787,1.502))
    for j in range(-8,8):
        x=j*7.64+r.uniform(-1.674,1.882);y=r.uniform(31.342,32.46)
        if j in (-1,2):x-=1.5
        put(garden.tree('camphor',r.choice([59,89,95]),3),'沿径 / 樟树',trees,v(x,y,terrain(x,y)-.133),r.uniform(0,tau),r.uniform(1.037,1.282))
    for yi in [176.,198.,-53.5,-64.,-76.,-83.5,-104.,-116.]:
        for j in range(-12,11):
            x=j*9.688+r.uniform(-2.565,2.053);y=yi+r.uniform(-5.464,4.54)
            k=r.choice(['camphor','camphor','plane','privet'])
            put(garden.tree(k,r.choice([59,89,95]),4),'校园林缘',trees,v(x,y,terrain(x,y)-.274),r.uniform(0,tau),r.uniform(.884,1.776))
    # Tall canopy in the shadow behind the eastern apron and over the bend of Guiyuan Road.
    for sg in [-1,1]:
        for i in range(57):
            x=sg*r.uniform(42.,104.);y=r.uniform(-50.,50.)
            if x>0 and (57.<x<86. and -38.<y<14.5 or x<53. and y<21.):continue
            k=r.choice(['camphor','plane','privet','ginkgo','camphor','sequoia'])
            put(garden.tree(k,[52,64,93][i%3],3 if abs(x)<55 else 4),'台地 / 深浅相交的树冠',trees,v(x,y,terrain(x,y)-.124),r.random()*tau,r.uniform(1.015,1.56))
    for i in range(23):
        y=r.uniform(-47.,-36.4);x=r.uniform(-36.51,54.)
        if -7.<x<8. or abs(x-29.6)<4.16:continue
        k=r.choice(['camphor','plane','camphor'])
        put(garden.tree(k,88+i%2,3),garden.NAMES[k],trees,v(x,y,terrain(x,y)-.106),r.random()*tau,r.uniform(.989,1.393))
    g.done('水泥树池与覆土',trees,edge=.014)
    put(trees,'雨后 / 圆柏',where,PT,A)


def bikes(where):
    import bicycles
    for j,(x,y,z,angle,c) in enumerate([(-10.037,-21.184,-.003,2.775,'ecae31'),(-8.222,-20.886,-.003,3.54,'f6ae35'),
            (-4.904,-15.942,-.003,4.32,'486675'),(25.942,-14.455,0.,-1.311,'efa541'),(26.688,-15.391,.0,-1.607,'384035')]):
        bicycles.parked(where,p(x,y,z+.002),orientation=A+angle,col=c,lod=0,phase=.546+j*1.007)
    g=Mesh()
    for s in [-1,1]:
        for k in range(2 if s<0 else 4):
            a=v(s*(3.687+k*.59),-16.827,-.007)
            g.tube(('325148',.417,.289),curve([a,a+Z*1.795,a+Z*2.206+Y*.082,a+Z*2.207+Y*.371,a+Z*2.073+Y*.412,a+Y*.412],4),.022,8)
    g.done('馆前 / 扶架',where,PT,A,edge=.003)
def players(c):
    import actors,students
    w=layer('演员 / 桂园路口')
    for j,(key,a,b,z,pack) in enumerate([('河',(1.046,-19.623),(.383,-16.549),0.,True),('竹',(-.15,-20.041),(-.653,-16.883),0.,False),
            ('清',(28.155,-9.906),(28.355,-13.354),0.,True),('辛',(28.865,-10.701),(29.233,-13.834),0.,False)]):
        who=actors.member(key)
        u0=p(*a,z+.001);u1=p(*b,z+.001)
        students.passing(w,who,u0,u1,gesture=('book' if j==3 else ''),phase=.882-j*.213,period=14.6-j*.411,lod=0,pack=pack)
def take(c):
    cine.sky('blue',az=-44.78,alt=50.819,sun=4.227,fill=1.832,ex=.439)
    where=layer('狮子山南麓 / 宋卿体育馆')
    put(sq.hall(),'宋卿 / 中轴与两侧高窗',where,PT,A)
    # Warm bounce from the overhead court fittings, recessed behind the clerestory.
    for i in [-1,1]:
        for j in [-1,0,1]:
            cine.light('宋卿 / 场灯','AREA',p(j*10.73,7.976*i,9.453),'fff3de',70.,(3.61,.946),
                       look=p(j*12.22,4.116*i,2.),where=where)
        cine.light('宋卿 / 楼座反光','AREA',p(12.51*i,.14,7.75),'ffeed7',26.,4.15,
                   look=p(17.506*i,0,5.73),where=where)
    print('GYM',flush=True)
    seats=layer('桂园 / 馆外')
    town(seats);bikes(seats);lecture_back(seats)
    campus_trees(layer('桂园 / 树影'))
    print('GROUNDS',flush=True)
    players(c)
    air.mist(24.,262.,.294,(.484,.563,.642),.135)
    unit.track(c,p(-38.96,19.943,12.949),p(-39.86,17.236,11.876),p(-11.561,1.614,10.156),p(-11.567,1.559,10.),lens=30.106,stop=3.62,focus=(26.49,26.6))


def lecture_back(where):
    g=Mesh()
    glass=('3f494e',.28,.13);win=('e6dfcd',.475);main=('c5bca7',.634)
    # Outer volume from w103753743. Predominantly hidden by the hedge.
    def piece(x0,y0,x1,y1,z):
        g.block(main,x0,x1,y0,y1,-3.,z)
        g.block(('847a72',.626),x0-.29,x1+.29,y0-.31,y1+.31,z-.03,z+.172)
        g.block(('9b9284',.596),x0,x1,y0,y1,z+.172,z+.641)
        for x,y,L,a in [(x0,y0,x1-x0,0),(x1,y0,y1-y0,pi/2),(x1,y1,x1-x0,pi),(x0,y1,y1-y0,-pi/2)]:
            h=Mesh();dx=L/round(L/3.095)
            for i in range(round(L/dx)):
                u=(i+.5)*dx
                for j in range(4):
                    v0=z-2.83-j*3.331
                    h.box(glass,(u,-.051,v0),(dx*.739,.091,1.903))
                    for k in [-1,0,1]:h.box(win,(u+.357*k*dx,-.117,v0),(.058,.103,1.881))
                    h.box(win,(u,-.117,v0+.468),(dx*.745,.095,.05))
                    h.box(win,(u,-.117,v0-.945),(dx*.799,.26,.125))
            g.join(h,v(x,y),rotz(a))
    piece(-9.415,-24.77,9.415,-13.091,17.62)
    piece(-4.766,-13.091,4.831,13.013,17.62)
    piece(-9.422,13.013,9.47,24.759,17.62)
    g.done('教二 / 树梢后的外墙',where,p(72.987,-11.251,0.),A-.233)
