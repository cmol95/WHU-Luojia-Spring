"""Lion Mountain overhead. Regional assets share the origin of the stair footage."""
from geo import *
import ridge
import geoscene as site,faculties as f,dorm,oldlib,avenue,air,students,weather,cine,garden,mats
from unit import roll
from campus import wg
def exclude(x,y):
    return (-163<x<-92 and 48.67<y<92.72) or site.skip_hill(x,y) or (-113.546<x<123 and -64.61<y<=9.14) or (101<x<124 and 56.6<y<95.55)
def frame(x,y,d):
    return ((y> -84 or abs(x)>120 and y> -126) and x<1500) or (y> -63 and d<313)
def block_region(lod=2,season='spring',full=True,wind=False):
    dorm.build(lod=lod,full=True,courts=True)
    bay=layer('斋舍 / 山墙和院台')
    for side in [-1,1]:dorm.end_wall(bay,side)
    dorm.line_dry(bay)
    ridge.build(layer('樱顶西 / 饭厅和俱乐部'),lod)
    oldlib.build(lod=lod)
    oldlib.plaza(layer('狮子山 / 老图前院'),False,courts=True)
    avenue.terrace(layer('狮子山 / 馆前林'),season,quality=3,wind=wind,perimeter=False)
    if full:
        avenue.body(layer('狮子山 / 樱花大道'))
        avenue.garden(layer('狮子山 / 樱花与沿街乔木'),season,3,False,114,wind,aerial=True)
        foreground(layer('坡前 / 大叶与骨架'),season)
    f.campus_courts(layer('狮子山 / 两院'),lod,False)
    f.site(layer('樱顶 / 标高'),False)
    f.ridgeplant(layer('樱顶 / 交错枝叶'),3,False)
    f.eastcourt(layer('文院 / 东院'))
def take(c):
    cine.sky('spring',az=-36.461,alt=32.94,ex=.47,sun=6.174,fill=.908)
    block_region()
    populate(c)
    print('HILL',flush=True)
    w=layer('珞珈 / 山湖')
    site.ground(w,detail=643)
    site.lakeflat(w)
    print('GROUND',flush=True)
    site.roads(layer('珞珈 / 路系'),radius=1280,exclude=exclude,accept=frame,skip=['w1444795208','w1382903479'],height=site.production_ground)
    site.population(layer('林缘 / 映山'),accept=frame,cut=exclude,lod3=172,lod4=316)
    site.outerwood(layer('武昌 / 远岸林相'),sector=frame)
    print('TREES',flush=True)
    site.buildings(layer('湖边 / 武昌'),skip=site.YING+site.RIDGE,accept=frame,detail=261)
    print('TOWN',flush=True)
    air.mist(134,3454,.774,(.516,.604,.763))
    def path(k,t):
        p=v(109.571-7.829*t,-107.263+4.517*t,53.108+1.943*t)
        target=v(19.71-2.714*t,43.735,13.484-1.634*t)
        return p,target,162,28.441,.009-.05*t
    roll(c.slug,28.441,5.487,path)


def foreground(where,season):
    r=random.Random(817844)
    # Clear the walked path along the avenue and leave spaces under deciduous crowns.
    for j,y0,amount,base in [(0,-11.21,6.87,.875),(1,-19.735,7.816,1.031),(2,-31.716,7.073,1.108),(3,-43.39,7.947,1.13),(4,-54.55,8.623,1.116)]:
        x=-113+r.uniform(-2.1,9.)
        while x<120:
            size=base*r.uniform(.757,1.35)*(.824 if -6<x<42 else 1)
            species=r.choice(['camphor','osmanthus','camphor','privet','camphor','plane','ginkgo'])
            if x>98 and y0<-35:size*=.834
            if -6<x<37 and j in [0,1]:size*=.758
            if abs(x-53)<11:size*=.87
            y=y0+r.uniform(-2.788,2.706)
            z=max(wg.height(x,y),avenue.road_z(x)+min(-.117,(y+5)*.092))
            if j>=2 and r.random()<.228:
                species='sequoia';size*=.896
            if species=='ginkgo' and size>1.24:size*=.76
            if j==4 and x<41:species='plane'
            if x<-59 and j in (1,3):size*=1.324
            if x>87 and j in (1,2):size*=1.208
            lod=2 if species=='plane' or species in ('camphor','privet') and x>9 else 3
            if r.random()>.114:
                put(garden.tree(species,52 if int(x)%3 else 92,lod,season,False),garden.NAMES[species]+' / 林下',where,(x,y,z-.225),r.uniform(0,tau),(size,size*r.uniform(.81,1.13),size*r.uniform(.865,1.138)))
            x+=amount*r.uniform(.717,1.413)
    for i,x in enumerate([-72.911,-37.684,-13.712,18.582,35.312,71.69,93.038]):
        k=(1.22 if i in (1,4) else .88)*r.uniform(.724,1.088)
        put(garden.tree('ginkgo',45+i%2,2,season,False),'银杏 / 抽芽',where,(x,10.499,1.225),r.uniform(-1.771,1.277),k)
    for j,x in enumerate([-46.143,-4.723,59.29,98.853]):
        f.sapling(where,v(x,10.676,1.294),rotz(j*.91),22+j,2.021+.25*j,3)


def overcast(where):
    # A broken shadow crosses the nearby trees. Its outline lies north of the lighter clearing.
    az=radians(-36.461);alt=radians(32.94)
    d=polar(az,cos(alt),sin(alt));p=d*(94/d.z)+v(0,-32.,0)
    g=Mesh()
    m,n=mats.make('云影 / 弱透光','e1e1e1')
    co=n.coord('Generated')
    y=n.split(co)[1]
    edges=n.ramp(n.add(y,n.mul(.284,n.noise(n.scale(co,(4.,1.,2.)),2.9,3,.68))),.651,1.079)
    trans=n.mix('858585','ffffff',edges)
    n.output(n.shader('BsdfTransparent',Color=trans));mats.define('highcloud',m)
    g.face('highcloud',[(-247,-79,0),(247,-79,0),(247,38,0),(-247,38,0)])
    ob=g.done('高云 / 断续的投影',where,p)
    ob.visible_camera=False;ob.visible_glossy=False;ob.visible_diffuse=False;ob.visible_transmission=False
def populate(c):
    import actors,kit
    where=layer('樱顶 / 三三两两');stairs=actors.stair_path()
    overcast(where)
    for i,(x,y,phase,period) in enumerate([(-.704,14.974,.776,14.647),(.717,13.918,.244,14.992)]):
        a=actors.Player(i,where,(x,0,0),pi,2);kit.style(a)
        n=min(range(len(stairs.path)),key=lambda j:abs(stairs.target(j)[0]-y))
        a.animate('stairs',period=period,start=1,end=c.frames+1,phase=n+phase-(92+c.frames)/period,path=stairs,look=(.05,.146),rate=1)
    r=random.Random(671)
    for j,p in enumerate([(-43,52.92,1),(-34,50.879,1),(-22.384,52.872,-1),(-17.617,52.313,-1),(5.48,52.95,-1),(6.163,51.963,-1),(34.815,52.843,1),(41.75,51.598,-1),(42.271,50.529,-1),(54.319,51.147,1),(67.571,51.281,1),(79.913,51.778,-1),(98.37,52.041,-1)]):
        x,y,sign=p
        students.passing(where,2+j%13,(x,y,15.677),(x+r.uniform(2.95,4.166)*sign,y+r.uniform(-.523,.319),15.677),lod=2,phase=r.random()*2,period=r.uniform(12.45,15.19),rate=4)
    for j in range(19):
        sign=1 if j%3==1 else -1
        x,y=r.uniform(-84,98),r.uniform(-2.27,2.287)
        if abs(x)<5:continue
        students.passing(where,(8+j)%14,avenue.street(x,y),avenue.street(x+sign*r.uniform(3.096,4.045),y+r.uniform(-.34,.41)),lod=2,phase=r.random(),ground=avenue.paving,period=r.uniform(13,15.21),rate=4)
    for x,y,angle,i in [(-54,56,.32,7),(-53.21,55.972,-.23,2),(13.594,50.76,-.8,4),(15.17,50.724,.28,12),(14.587,51.397,-.38,9),(-16.584,28.897,.37,3),(-15.993,28.9,-.49,6),(64.62,30.611,-.346,8),(34.921,20.762,.022,4)]:
        students.person(where,i,(x,y,15.677),angle,'stand','camera' if i in (9,12,7) else '',2,phase=r.random(),rate=4)
