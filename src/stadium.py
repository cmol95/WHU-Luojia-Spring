"""The late afternoon at the 912 field. Stadium north faces the science building."""
from hallstone import *
import runners,fieldpark,stands,runway,courtflag,terracing,engwings,enghall,engtower,engroof,enginside,unit,air,cine
@lru_cache(None)
def complex_hall(lod=0):
    g=asset('原工学院 / 四角重檐玻璃顶和四隅配楼')
    enghall.skin(lod).done('主楼 / 凸窗、半层和室外回廊',g,edge=.004 if lod==0 else 0.)
    engroof.roof(lod).done('主楼 / 蓝瓦、玻璃采光顶与五层宝刹',g)
    enginside.inside(lod).done('主楼 / 天井与环廊、四对折梯和教研室',g)
    engtower.entry(g,lod)
    engwings.build(g,lod)
    enghall.marks(g)
    return g
@lru_cache(None)
def apron(lod=0):
    g=asset('九一二 / 从跑道到行政楼的石阶')
    terracing.terraces(g,lod)
    terracing.precinct(g,lod)
    stands.build(g,lod)
    return g
def lighting(c):
    cine.sky('gold',az=-173.457,alt=19.187,fill=1.573,sun=6.174,ex=.576,clear=.949 if c.number==40 else 0.)
    # Broad light from the cloud edge opposite the trees. It warms the stone
    # without a second set of sharp shadows.
    bounce=cine.light('西斜的天光 / 薄云','SUN',point(38.,-27.,28.)-ORG,'ffdaac',.946,look=ORIGIN)
    bounce.data.angle=radians(38.7)
    air.mist(81.,1824.,.692,(.267,.391,.529),.104,filter_mist=3)
def main_camera(c):
    unit.track(c,point(-1.27,-135.264,1.596),point(-.034,-134.287,1.918),point(.346,1.179,16.592),point(.214,1.286,17.099),lens=46.36,stop=3.84,focus=(137.34,136.79))
def take(c):
    lighting(c)
    if c.number in (39,41,42):
        fieldpark.west_section(layer('九一二 / 看台与树荫'))
        runway.build(layer('运动场 / 红色跑道'))
        if c.number==39:runners.sprint(c)
        elif c.number==42:
            import cheer
            cheer.take(c)
        else:
            import sideline
            sideline.take(c)
        return
    put(complex_hall(),'行政楼 / 本楼',layer('九一二 / 东西门塔及工学院'),ORG,AZ)
    put(apron(),'九一二 / 双折石阶',layer('九一二 / 台基与道路'),ORG,AZ)
    runway.build(layer('运动场 / 红色跑道'))
    courtflag.fly(c,layer('工学院 / 院前旗杆'))
    enginside.lamps(layer('工学院 / 中庭天光'))
    fieldpark.garden_at(layer('九一二操场 / 近处树篱和雪松'))
    print('TREE RIDGE',flush=True)
    fieldpark.terrain(layer('珞珈山 / 午后'))
    print('HILLS',flush=True)
    if c.number==40:
        runners.far(c)
        main_camera(c)
