"""Two establishing views in the local university grid."""
from geo import *
import mats,air,cine,overlook,geoscene as site
from unit import roll
from campus import wg
def valleyfog(where,centres,strength=.0041):
    """Tapered low water vapour. One moving noise field in world space shared by the fog banks."""
    m,n=mats.make('珞珈山 / 流岚','b5c7cd')
    local=n.vector(n.coord('Generated'),(.5,.5,.5),'SUBTRACT')
    length=n.n('VectorMath',operation='LENGTH');n.wire(local,length.inputs[0])
    shell=n.ramp(length.outputs[1],.223,.49,.989,0.,'SMOOTHSTEP')
    world=n.coord('World')
    from windlake import offset
    p=offset(n,world,(.5,.212,.038))
    a=n.noise(n.scale(p,(.012,.017,.039)),1.024,4,.613,.223)
    b=n.noise(n.scale(p,(.021,.015,.107)),1.2,3,.512,.138)
    puff=n.ramp(n.add(a,n.mul(b,.318)),.417,.903,.096,1.1)
    d=n.mul(n.mul(shell,puff),strength)
    node=n.n('VolumeScatter');n.connect(node,{'Color':(1.,.983,.946),'Density':d,'Anisotropy':.25})
    out=n.n('OutputMaterial');n.wire(node.outputs[0],out.inputs['Volume']);n.layout(out)
    linear(m.node_tree)
    g=Mesh();g.box(m,v(),(2.,2.,2.))
    body=g.mesh('谷雾 / 椭圆衰减边界')
    for i,(p,scale,yaw) in enumerate(centres):
        o=put(body,'山岚 / '+str(i+1),where,p,yaw,scale)
        o.display_type='WIRE';o.visible_shadow=False
    s=bpy.context.scene
    if hasattr(s.cycles,'volume_step_rate'):s.cycles.volume_step_rate=2.
    if hasattr(s.cycles,'volume_max_steps'):s.cycles.volume_max_steps=74
def take(c):
    if c.number==36:
        return relief(c)
    cine.sky('dawn',az=-13.,alt=4.27,sun=1.76,fill=1.25,ex=.688)
    def accept(x,y,d):return (y<537 and x>min(-394.,y*.334-414.) and x<851.+(500-y)*2.227)
    reg=layer('珞珈 / 航拍·晨雾')
    site.ground(reg,detail=558,res=5)
    site.lakeflat(reg)
    site.roads(layer('珞珈 / 山路'),radius=1577,detail=178,exclude=overlook.exclude,skip=['w1444795208','w1382903479'],height=site.production_ground,accept=accept)
    site.buildings(layer('晨光 / 山麓'),skip=site.YING+site.RIDGE,accept=accept,detail=458,dress=True)
    def detail(x,y,z,kind,k,lod):
        # A telephoto looks across the focus point. A circle around the camera
        # leaves coarse trees directly in focus. Select the visible crown band.
        f=(x+195.)*.668-(y-374.)*.744
        side=(x+195.)*.744+(y-374.)*.668
        if 125.<f<428. and abs(side)<.195*f+9. and z+k*17.>53.-.118*f:
            if 272<f<363 and k>1.547 and kind in ('camphor','maple','plane'):return 2
            return 3
        return lod
    site.population(layer('珞珈 / 林冠'),center=(-72.,235.),accept=accept,cut=overlook.exclude,lod3=68,lod4=472,density=.983,priority=detail)
    site.outerwood(layer('湖外 / 远树'),sector=accept)
    print('ATLAS',flush=True)
    overlook.block_region(lod=2,full=False)
    print('RIDGE',flush=True)
    valleyfog(reg,[((226,-189,23),(334,98,19),.016),((352,-475,48.75),(329,146,24),.474),
        ((76,218.,13.),(244,86,21),-.093),((-143,24,12.),(142,146,27),-.73),
        ((696,-448,29),(134,279,29),.134)],.00246)
    air.mist(193,1322,.83,(.203,.328,.483),.163,filter_mist=3.)
    def path(f,t):
        place=v(-196.782+3.469*t,376.042-4.436*t,53.323+3.271*t)
        aim=v(53.56+.791*t,97.165,44.03+.28*t)
        return place,aim,342.7,102.137
    roll(c.slug,102.137,5.71,path)

def relief(c):
    """15:00. From the wooded spine towards the water, in the common grid."""
    bpy.context.scene['airborne_boughs']=True
    bpy.context.scene['native_groves']=True
    import lakeside_halls,north_shore
    import stadium,fieldpark,runway,science as li,songqing as sq,gongyi as gy,amphitheatre as cinema
    from hallstone import ORG,AZ
    cine.sky('afternoon',az=-161.,alt=44.02,sun=5.927,fill=1.416,ex=.241,clear=.781)
    reg=layer('珞珈山 / 北麓与东湖')
    def accept(x,y,d):
        fwd,sd=.108*(x-189)+.994*(y+719),.994*(x-189)-.108*(y+719)
        return fwd>-21. and abs(sd)<fwd*.637+183.
    def grad(x,y,z):return cinema.cut(x,y,fieldpark.cut(x,y,site.low_terrain(x,y,z)))
    def exclude(x,y):return overlook.exclude(x,y) or fieldpark.exclude(x,y) or cinema.exclude(x,y)
    def priority(x,y,z,kind,k,lod):
        fwd,sd=.108*(x-189)+.994*(y+719),.994*(x-189)-.108*(y+719)
        if 33.<fwd<364.5 and abs(sd)<fwd*.541+34. and z+17*k>138.-fwd*.387:return 2
        if 220.<fwd<623. and abs(sd)<fwd*.544+41.:return 3
        return lod
    surface=site.ground(reg,(302.,-224.),span=6750,res=3.52,detail=877,adjust=grad,as_surface=True)
    site.lakeflat(reg,ripples=True)
    skip=site.YING+site.RIDGE+fieldpark.KEEP+site.SCI+list(cinema.MASK)+['工学部第一教学楼','w153752721']+['w144407609'+str(i) for i in [0,1,2,4,5]]
    if set(north_shore.KEYS)&site.ids(skip):raise ValueError('duplicate outline')
    skip+=north_shore.KEYS+list(lakeside_halls.KEYS)
    site.buildings(layer('午后 / 武昌城和湖边楼群'),origin=(218,-110),skip=skip,accept=accept,detail=686,dress=True)
    north_shore.build(layer('松园 / 宿舍楼和教学区'))
    lakeside_halls.build(layer('工学部东 / 湖滨宿舍'),4)
    print('CITY',flush=True)
    site.roads(layer('珞珈 / 南北通道'),origin=(214,-135),radius=1750.,exclude=exclude,accept=accept,
               skip=list(cinema.MASK)+['w1444795208','w1382903479','九一二操场','九一二草坪','九一二跑道'],height=site.production_ground,detail=372)
    print('ROAD',flush=True)
    site.population(layer('珞珈 / 雨后的林冠'),center=(302.,-399.),span=2420.,accept=accept,cut=lambda x,y:exclude(x,y) or fieldpark.hillside.without(x,y),lod3=185.,lod4=985.,priority=priority,wind=True,packs=True,surface=surface)
    site.outerwood(layer('东湖 / 远山的树林'),sector=accept)
    print('CANOPY',flush=True)
    # Use the same calibrated origins and surveyed widths in every setup.
    near=layer('行政楼 / 运动场与雪松')
    put(stadium.complex_hall(1),'行政楼 / 玻璃顶',near,ORG,AZ)
    put(stadium.apron(1),'体育场 / 双折步道',near,ORG,AZ)
    runway.build(near,1)
    fieldpark.garden_at(near,lod=1)
    fieldpark.hillside.build(near)
    print('912',flush=True)
    put(li.building(1),'理学院 / 半球形屋顶',layer('狮子山 / 东端'),li.PT,li.A)
    put(sq.hall(),'宋卿 / 屋架',layer('狮子山 / 西端'),sq.PT,sq.A)
    put(gy.building(),'工一 / 青瓦',layer('工学部 / 湖滨'),gy.PT,gy.A)
    put(gy.opposite(),'工八 / 靠山',layer('工学部 / 湖滨'),gy.PT,gy.A)
    print('HALLS',flush=True)
    cinema.build(layer('梅园 / 放映台和依山看台'))
    overlook.block_region(lod=2,full=True)
    print('HILL',flush=True)
    air.mist(141.,3548.,.739,(.385,.531,.696),.064,filter_mist=3.)
    def path(f,t):
        u=t-.493976
        place=v(189.-10.674*u,-719.+6.047*u,144.+4.011*u)
        aim=v(269.-3.76*u,32.+.984*u,5.+.72*u)
        return place,aim,717.2,39.761
    roll(c.slug,39.761,6.997,path)
