"""S37. The bus runs east on Songyuan Middle Road at the level of the north
entry of the Hydraulics Building. The rebuilt hall sits below the street.
"""
from geo import *
from gongyi import PT,M,A,p,D,LOW,GRAY,BASALT,WALL,STEEL,LIP,DOOR,SEAM,CEIL,JOINT,glazing,fence,hip
from functools import lru_cache
import gongyi as gy,ornament as o,air,cine,unit,garden,mats
ROAD=3.487                 # surrounding GLO30 about -13.12, constrained by the terraces
GRADE=.0072                # gentle eastward rise
YAW=-.0027
CENTER=-53.465
EAST=-54.973
SOUTH=-56.771
NORTH=-50.128
CURB=.145
def level(x,y=0.):return ROAD+GRADE*x
def apron(x,y=0.):return level(x,y)+CURB
@lru_cache(None)
def course():
    m,n=mats.make('工一广场 / 浅灰荔枝面','a4abab')
    co=n.coord();speckle=n.noise(co,176.2,3,.675)
    stains=n.noise(co,3.148,4,.491)
    c=n.mix('83888a','bdc1c4',n.ramp(speckle,.178,.785))
    tone=n.mix(c,'8d9395',n.ramp(stains,.466,.746,0,.697))
    n.output(n.pbr(tone,n.ramp(stains,.21,.743,.627,.43),.062,nrm=n.bump(speckle,.00112,.472)))
    return m
def dotted(g,ax,ay,bx,by,stone='tilefloor',z=0.,space=.782,dz=1.053):
    if stone in ('floor','tilefloor'):stone=course()
    if bx<ax:ax,bx=bx,ax
    if by<ay:ay,by=by,ay
    m=max(1,round((bx-ax)/space));n=max(1,round((by-ay)/dz))
    dx=(bx-ax)/m;dy=(by-ay)/n
    r=random.Random(int(238*ax+137*by))
    for i in range(m):
        for j in range(n):
            g.box(r.choice([stone,stone,stone,('tint',stone,.933),('tint',stone,1.062)]),
                (ax+dx*(i+.5),ay+dy*(j+.5),z-.063),(dx-.009,dy-.007,.126))
def square(where):
    g=Mesh();d=D
    g.block('base_stone',-84.21,84.21,-35.583,-7.211,LOW-.127,-.064)
    g.block('grass',-152,152,-93.,151.,LOW-1.,LOW-.022)
    for sx in [-38.406,37.77]:
        g.block(BASALT,sx-2.31,sx+2.31,-7.614,4.3,-.314,-.075)
        dotted(g,sx-2.316,-7.721,sx+2.316,3.632,'floor',space=.936,dz=.646)
        for sg in [-1,1]:
            fence(g,(sx+sg*2.305,-7.867,0.),(sx+sg*2.305,3.326,0.))
    for sg in (-1,1):
        # Sunken planted light wells parallel to the entrance facade.
        for xa,xb in ((d.portico-.933,35.283),(40.991 if sg>0 else 40.975,72.536)):
            if xb==35.283:xb=(35.441 if sg>0 else 36.082)
            g.box(BASALT,((xa+xb)*.5*sg,-7.175,LOW*.5),(xb-xa,.218,-LOW))
            g.box(LIP,((xa+xb)*.5*sg,-7.158,.06),(xb-xa,.28,.133))
            fence(g,(sg*xa,-7.217,.1),(sg*xb,-7.217,.1),span=1.61)
            g.block('grass',xa*sg,xb*sg,-7.044,-1.132,LOW-.17,LOW+.013)
    dotted(g,-79.,-19.219,79.,-7.225,'tilefloor',space=1.136,dz=.744)
    g.block(('787a79',.572),-79,79,-19.922,-19.219,-.106,.0)
    for sg in (-1,1):
        for x0,x1 in [(5.79,8.59),(12.39,32.35),(32.851,40.577),(41.188,66.33),(69.971,79.871)]:
            g.block('grass',sg*x0,sg*x1,-31.481,-19.92,-.227,.006)
            g.box(LIP,(sg*(x0+x1)*.5,-20.013,.021),(x1-x0,.173,.066))
        dotted(g,sg*8.59,-31.481,sg*12.39,-19.92,'floor',space=.912,dz=.82)
        for i in [13.877,17.056,20.179,26.624,29.719,48.536]:
            g.box(GRAY,(sg*i,-18.587,.225),(1.286,1.22,.441))
            g.box(LIP,(sg*i,-18.585,.459),(1.346,1.259,.045))
        # Tiled glazed skylights punctuate the deep plan.
        for x in (22.638,37.456,52.177):
            a=sg*x
            g.box(BASALT,(a,-27.084,.255),(7.38,6.463,.63))
            for i in range(-2,3):
                for j in range(4):g.box(('45535b',.193,.421),(a+1.409*i,-29.326+1.478*j,.575),(1.359,1.418,.05))
        for x in [10.236,11.457]:
            g.box(('tint',BASALT,.714),(x*sg,-13.586,-.0289),(.584,9.792,.058))
    dotted(g,-5.79,-31.481,5.79,-19.923,'tilefloor',space=.71,dz=.721)
    dotted(g,-81.93,-34.154,81.93,-31.481,'floor',space=1.067,dz=.791)
    for y in [-14.771,-17.826,-21.623,-24.543,-27.426,-30.339]:
        g.box(('636970',.58),(0,y,-.013412),(22.429 if y>-20 else 11.514,.598,.027))
    for sg in (-1,1):
        for y,x in [(-8.647,12.221),(-17.893,10.664),(-28.079,12.376),(-33.778,13.629)]:
            lamp(g,v(x*sg,y,0.),3.17)
    # The two staggered seats in front of the stair railings.
    for i,cy in enumerate([-28.432,-27.656]):
        w=11.27 if not i else 6.64
        g.box(BASALT,(0,cy,.229),(w,.472,.473))
        g.box(('636a70',.327,.041),(0,cy,.477),(w+.084,.632,.078))
        g.box(('242d33',.597),(0,cy,.023),(w+.033,.526,.064))
    g.box('grass',(0,-28.023,.316),(10.79,.679,.142))
    r=random.Random(355)
    for i in range(571):
        p0=v(r.uniform(-5.317,5.317),r.uniform(-28.124,-27.921),.371)
        a0=polar(r.uniform(0.,tau),.126,r.uniform(.124,.284))
        g.face('grassblade',[p0+.026*X,p0-.026*X,p0+a0])
    g.done('南广场 / 挡墙、采光井、花带及石凳',where,edge=.005)
def lamp(g,pt,h=3.7):
    g.box(STEEL,pt+Z*h*.5,(.236,.241,h))
    g.box(STEEL,pt+Z*.177,(.301,.32,.354))
    g.box(('d9d2b4',.372),pt+Z*h*.685,(.259,.252,h*.579))
    for side in [-1,1]:
        g.box(DOOR,pt+Z*h*.68+X*.123*side,(.038,.296,h*.599))
        g.box(DOOR,pt+Z*h*.68+Y*.131*side,(.298,.042,h*.596))
        for i in range(9):
            g.box(('d5cba4',.313),pt+Z*(h*.423+h*.0621*i)+Y*.153*side,(.208,.019,.047),Q(Y,.481*(-1)**i))
def terraces(where):
    g=Mesh()
    # 2 flights from the raised street (retaining walls w1477804325 / 26).
    m1=ROAD+CURB
    for sg in (-1,1):
        a=sg*12.506;b=sg*78.476
        g.block('base_stone',a,b,-47.65,-34.129,LOW-.153,-.098)
        g.block('grass',a,b,-47.639,-34.112,-.192,.013)
        g.block(BASALT,a,b,-47.838,-47.328,-.073,m1+.031)
        g.block(GRAY,a,b,-47.867,-47.216,m1,m1+.162)
        fence(g,(a,-47.519,m1+.163),(b,-47.519,m1+.163),span=1.954)
        g.block(BASALT,sg*8.785,a,-47.619,-34.131,-.132,m1)
        g.block('grass',sg*8.819,a,-47.6,-34.199,m1-.017,m1+.012)
    for flight,y0,n,top in [(0,-34.139,11,11*m1/23),(1,-41.596,12,m1)]:
        riser=m1/23
        for i in range(n):
            y=y0-.339*i
            h=riser*(i+1+flight*11)
            for k in range(-6,6):
                g.block('wetstone',k*1.458+.003,(k+1)*1.458-.003,y-.349,y,-.132,h)
                g.box(GRAY,((k+.5)*1.458,y,h-.006),(1.443,.061,.021))
        y1=y0-n*.339;y2=-41.595 if not flight else -47.676
        g.block('base_stone',-8.81,8.81,y2,y1,LOW-.091,top-.079)
        dotted(g,-8.81,y2,8.81,y1,'tilefloor',z=top)
        for sg in [-1,1]:
            fence(g,(sg*8.491,y0,riser*(flight*11+1)),(sg*8.491,y1+.329,top),span=1.237)
            fence(g,(sg*8.491,y1+.329,top),(sg*8.491,y2,top))
    # The bus shelter / small service pavilions are below the retaining wall.
    for sg in [-1,1]:
        for i in range(3):
            x=(20.63+15.74*i)*sg
            g.box(GRAY,(x,-39.54,3.072),(15.934,6.804,.292))
            g.box(BASALT,(x,-42.526,1.54),(15.791,.547,3.082))
            for s in (-5.91,-1.087,4.521):
                g.box(WALL,(x+s,-36.98,1.52),(.449,.451,3.046))
    g.done('街面到工一 / 两段楼梯与树池',where,edge=.011)
@lru_cache(None)
def pavement():
    m,n=mats.make('松园中路 / 阴干沥青','676969')
    co=n.coord()
    grain=n.noise(co,197.,2,.687)
    fleck=n.noise(co,71.1,4,.68)
    skin=n.noise(n.scale(co,(.61,1.391,1.)),1.45,5,.691)
    dry=n.mix('494948','92908a',n.ramp(fleck,.152,.777))
    body=n.mix(dry,'45423d',n.ramp(skin,.493,.844,.091,.735))
    wet=n.ramp(skin,.619,.772,0,.531)
    n.output(n.pbr(body,n.ramp(fleck,.237,.841,.532,.755),nrm=n.bump(grain,.00094,.496),
        **{'Coat Weight':wet,'Coat Roughness':.128}))
    return m
def road(where):
    g=Mesh()
    def section(x,y,z=0):return v(x,y+YAW*x,level(x)+z)
    def strip(mat,x0,x1,y0,y1,z0,z1):
        g.extrude(mat,[section(x,y,z0)for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],Z*(z1-z0))
    strip(pavement(),-87,85,SOUTH,NORTH,-.447,0.)
    for edge,d in ((SOUTH,-1),(NORTH,1)):
        y=edge+.268*d
        for i in range(-84,84):
            strip(('tint','wetstone',1.084 if i%5 else .93),i+.003,i+.997,*sorted([edge,y]),-.096,CURB)
        d2=-47.561 if d>0 else -60.151
        strip('base_stone',-85,82,*sorted([y,d2]),LOW,.021)
        pits=[(-12,-11), (9,10), (-20,-19), (19,20)] if d>0 else [(-12,-11),(11,12),(-15,-14),(15,16)]
        for i in range(-76,76):
            if any(i in h for h in pits):continue
            for j in range(4):
                y0=mix(y,d2,j*.25);y1=mix(y,d2,(j+1)*.25)
                strip('wetstone' if i%7 else 'base_stone',i+.006,i+.994,*sorted([y0,y1]),.018,CURB)
        for i,j in pits:
            a1,a2=(y+.231,y+1.988) if d>0 else (y-2.81,y-1.087)
            if d<0 and i==-12:a1,a2=y-3.05,y-1.566
            lo,hi=sorted((y,d2))
            strip('base_stone',i,j+1,lo,a1,.021,CURB)
            strip('base_stone',i,j+1,a2,hi,.021,CURB)
            strip('grass',i,j+1,a1,a2,.019,CURB-.054)
            for u in [a1,a2]:strip(GRAY,i,j+1,u-.087,u+.087,.061,CURB+.012)
            for u in [i+.084,j+.916]:strip(GRAY,u-.087,u+.087,a1,a2,.061,CURB+.012)
            for k in range(11):
                x=i+.246+k*.151
                for aa,bb in [(a1+.069,a1+.32),(a2-.32,a2-.069)]:
                    strip(STEEL,x-.036,x+.036,aa,bb,.048,CURB-.012)
        for x in [-41,-17.34,-6.249,8.955,21.58]:
            a=edge-.197*d
            strip(STEEL,x-.286,x+.286,a-.156,a+.156,.0,.004)
            for i in range(-5,6):
                u=x+.0459*i
                strip(JOINT,u-.013,u+.013,a-.128,a+.128,.004,.006)
    strip('base_stone',-25,25,-76.7,-60.148,LOW,CURB-.016)
    g.done('松园中路 / 车道与路缘',where,edge=.006)
def layout(where):
    site=asset('工一 / 南广场与松园中路 · 原点')
    square(site);terraces(site);road(site)
    put(site,'两个标高的广场',where,PT,A)

def plane(where):
    # Opposite the gate, a first-year garden with a semi-circular low wall.
    g=Mesh()
    def paths(a,b):
        return [v(1.6+a*cos(t),-57.515-b*sin(t),apron(1.6+a*cos(t))) for t in np.linspace(0.,pi,88)]
    lip=paths(9.288,7.791);inside=paths(9.017,7.451)
    g.grid(GRAY,[lip,[x+Z*.336 for x in lip]],flip=True)
    g.grid(SEAM,[[x+Z*.336 for x in lip],[x+Z*.336 for x in inside]])
    g.grid(BASALT,[inside,[x+Z*.336 for x in inside]])
    # Rolled down grade inside the perimeter, with a narrow stone cap
    # separating the bed from the pavement on the north.
    def top(x,y):return apron(x,y)+.014+.246*smooth((-y-58.013)/1.569)
    arc=inside[:]
    chord=[v(u.x,-57.583,top(u.x,-57.583)) for u in arc]
    body=[]
    for k in (0.,.03,.095,.142,.198,.228,.276,.307,.377,.48,.59,.71,.87,1.):
        row=[]
        for q,b in zip(chord,arc):
            y=mix(q.y,b.y,k)
            row.append(v(b.x,y,top(b.x,y)))
        body.append(row)
    g.grid('grass',body)
    for a,b in zip(chord,chord[1:]):
        g.beam(LIP,a,b,.051,.124)
    # Small blades project across that boundary at uneven intervals.
    rnd=random.Random(799)
    for j in range(420):
        x=rnd.uniform(-5.864,8.782);y=rnd.uniform(-58.39,-57.682)
        c=v(x,y,top(x,y)-.003)
        g.face('grassblade',[c-X*.008,c+X*.008,c+polar(rnd.random()*tau,.039,rnd.uniform(.035,.11))])
    for q,t in zip(lip,lip[1:]):
        g.beam(('76746f',.54),q+Z*.336,t+Z*.336,.32,.061)
    g.done('工八 / 半椭圆花台',where)
    garden.hedge(where,[q+Z*.163 for q in paths(8.391,6.812)[::3]],'ilex',.846,.597,2,91)
    garden.hedge(where,[q+Z*.171 for q in paths(7.545,5.984)[::3]],'photinia',.624,.412,2,74)
    garden.groundcover(where,(-3.717,-63.28,6.78,-58.15),top,1,rate=34)
def landscape(where):
    trees=asset('工学部 / 绿化与路荫 · 原点')
    plane(trees)
    r=random.Random(1929)
    for i,(x,y,s,seed,kind) in enumerate([
        (-11.12,-48.91,1.216,58,'camphor'),(10.046,-48.79,1.261,62,'camphor'),
        (-18.945,-49.032,1.116,54,'camphor'),(19.916,-48.802,1.133,61,'camphor'),
        (-10.874,-59.425,1.078,22,'plane'),(11.708,-58.817,1.093,73,'plane'),
        (-14.22,-58.851,1.29,61,'camphor'),(15.77,-58.886,1.12,57,'camphor'),
        (-19.078,-64.09,1.458,44,'camphor'),(17.683,-63.34,1.284,58,'camphor'),
        (-6.973,-63.754,.729,80,'osmanthus'),(9.238,-63.854,.817,81,'osmanthus')]):
        z=apron(x,y)-.101
        put(garden.tree(kind,seed,2),garden.NAMES[kind],trees,v(x,y,z),r.uniform(0.,tau),s)
    for sg in [-1,1]:
        for j in range(13):
            x=sg*(14.317+4.364*j);y=r.uniform(-46.512,-43.384);z=0.
            kind=r.choice(['privet','camphor','cypress','camphor','camphor'])
            put(garden.tree(kind,31+j%3,2),garden.NAMES[kind],trees,v(x,y,z),r.uniform(0,tau),r.uniform(.781,1.286))
        for x,y,z in [(14.755,-41.424,.0),(14.844,-36.059,.0),(11.096,-43.395,3.626),(12.326,-37.556,3.626)]:
            put(garden.tree('privet',int(x*10),2),'女贞',trees,v(sg*x,y,z),r.uniform(0.,tau),r.uniform(.518,.718))
        garden.hedge(trees,[v(sg*x,-44.,.0)for x in [14.,20.,30.,40.]],'ilex',1.11,1.125,2,37+sg)
        garden.hedge(trees,[v(sg*x,-47.143,ROAD+.104)for x in [9.27,10.38,11.94]],'photinia',1.082,.591,2,52+sg)
        garden.hedge(trees,[v(sg*9.456,y,ROAD+.105)for y in [-46.953,-42.06,-37.108,-35.04]],'ilex',.943,.703,2,107+sg)
    # Wind in the crowns and two low flowering borders.
    put(trees,'松园 / 路影',where,PT,A)
def trajectory(f):
    import coach_path
    x=coach_path.position(f)
    return p(x,EAST+YAW*x,level(x))
def transit(where):
    import shuttle
    normal=rotz(A)@v(-GRADE,0.,1.).normalized()
    return shuttle.traverse(where,trajectory,normal,'cream')
def students(c):
    import actors,slope,students
    from dataclasses import replace
    cast=layer('演员 / 下课的松园')
    members=[
        ('北',(-5.972,-48.685),(-1.955,-48.685),'book',.242,14.27,True,None),
        ('凌',(2.116,-49.467),(-2.614,-49.445),'',.819,13.371,True,None),
        ('露',(7.794,-48.663),(3.817,-48.384),'',.166,13.729,True,None),
        ('林',(-2.978,-14.101),(-2.666,-9.597),'',.357,13.267,True,None),
        ('乔',(-2.006,-14.311),(-1.595,-9.808),'book',.572,13.286,False,None),
        ('清',(6.245,-9.426),(5.364,-14.348),'',.748,12.813,True,None),
        ('竹',(-10.282,-15.103),(-5.961,-14.82),'',.536,13.11,True,'35483a'),
        ('晨',(-11.101,-14.165),(-6.133,-13.865),'',.383,12.153,True,'b4ae98'),
        ('辛',(9.282,-15.629),(5.697,-15.162),'phone',.431,15.226,False,'ae6442'),
        ('河',(3.703,-2.248),(3.521,-6.542),'',.728,14.386,True,'676188'),
        ('晴',(-1.135,-5.693),(-.128,-1.329),'carry',.411,14.441,True,'8494a1'),
        ('舒',(-3.67,-4.896),(-3.367,-1.113),'',.92,14.756,True,'9d724d')]
    R=rotz(-A)
    def pavement_h(x,y):
        loc=R@(v(x,y)-PT)
        return apron(loc.x,loc.y)+PT.z+.00021
    for j,(key,(x,y),(xx,yy),gesture,ph,t,pack,tone) in enumerate(members):
        who=actors.member(key)
        if tone:who=replace(who,jacket=tone,name=who.name+' · 工学部')
        params=dict(gesture=gesture,phase=ph,period=t,pack=pack,lod=0)
        if j in (3,4,6):
            params['look']=lambda f,j=j:((.292 if j==3 else -.353)*(.427+.573*sin(f*.037+.63*j)),.071)
        if y<-40.:
            a=p(x,y,apron(x,y));b=p(xx,yy,apron(xx,yy))
            pl=slope.passing(cast,who,a,b,pavement_h,**params);pl.ob['area']='路边'
        else:
            z=(D.step if j>8 else .0)+.00032
            a=p(x,y,z);b=p(xx,yy,z)
            pl=students.passing(cast,who,a,b,**params);pl.ob['area']='门厅' if j>8 else '广场'
def shoot(c):
    import coach_path
    def path(f,u):
        pos,tgt,focus,lens=coach_path.camera(f)
        return p(*pos),p(*tgt),focus,lens
    bpy.context.scene.render.motion_blur_shutter=.257
    unit.roll(c.slug,33.316,2.837,path,rate=1)
def take(c):
    cine.sky('afternoon',az=-145.73,alt=44.91,sun=4.712,fill=1.906,ex=.42)
    where=layer('工学部 / 新工一与前庭')
    put(gy.building(),'工学部一教',where,PT,A)
    put(gy.opposite(),'工八北面',where,PT,A)
    layout(where);landscape(where)
    street_litter(where);lobby_marks(where)
    transit(layer('松园中路 / 山西号'))
    students(c)
    air.mist(7.,267.,.221,(.424,.474,.51),.107)
    shoot(c)

def street_litter(where):
    """A few old leaves still cling to the gutter after the rain."""
    import weather
    pts=[];r=random.Random(9128)
    for j in range(173):
        x=r.uniform(-12.36,12.92)
        if r.random()<.515:x+=r.choice([-1.,1.])*1.219
        gap=min(.898,r.expovariate(6.78))+.032
        y=(NORTH-gap if j%3 else SOUTH+gap)+YAW*x
        if gap<.433 and (abs(x+6.249)<.36 or abs(x-8.955)<.329):continue
        pts.append(p(x,y,level(x)+.001))
    weather.loose_leaves(where,pts,12368)
def lobby_marks(where):
    g=Mesh()
    for i,(x,y,turn) in enumerate([(5.29,-6.067,.186),(-6.715,-5.226,-.166),(-8.789,-6.31,.046)]):
        pt=v(x,y,D.step)
        a=rotz(turn)
        colour=('963b2e',.561) if i==0 else ('dedfdc',.625)
        ink=('ffecce',.591) if i==0 else ('3b4758',.612)
        for s in (-1,1):
            g.beam(STEEL,pt+a@v(.394*s,.29,0.),pt+a@v(.394*s,0.,1.216),.029,.029)
            g.beam(STEEL,pt+a@v(.394*s,-.306,0.),pt+a@v(.394*s,0.,1.216),.029,.029)
        rot=a@Q(X,-.197)
        pp=pt+a@v(0,-.127,.677)
        g.box(colour,pp,(.786,.046,1.055),rot)
        for j in range(6):
            g.box(ink,pp+rot@v(0.,-.029,.299-j*.089),(.582 if j%3 else .423,.009,.053 if j==0 else .012),rot)
        for side in [-1,1]:g.box(STEEL,pp+rot@v(side*.401,0.,0.),(.017,.055,1.094),rot)
    g.done('工一南门 / 折叠告示牌',where,PT,A,edge=.005)
