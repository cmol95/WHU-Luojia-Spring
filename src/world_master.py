"""Campus layout in the common GIS frame. Link only (never copy) the shot assets.
Rebuild after changing a source collection. Works in background via the MCP dispatcher.
"""
from geo import *
import csv, air, cine, geoscene as site, north_shore
import fieldpark, amphitheatre as cinema, overlook, waterfront, lakeside_halls
import gate_ground as gate, west, nineteen, green
from timeline import shot
TARGET = ROOT/'shots'/'珞珈山_校园总图.blend'
# Choose the architectural sets only. Exclude movable screens, cinematic fill lights,
# crowds, vehicles, set extensions and the second copy of each detailed footprint.
PICKS = {
 4: ('东湖 · 凌波门和湖滨', ('凌波门 / 栈桥',),
     ('凌波门 / 朝东湖','凌波门 / 水岸','湖滨宿舍区 / 墙体与檐线','格栅 / 窗洞与机位','竖梃与绿边')),
 5: ('八一路 · 校门', ('牌坊 / 八一路',),
     ('校前广场 / 铺地与水洼','广场收边 / 雨箅与路缘','自强大道 / 车道与路缘','花坛 / 校训石','校训石 / 左右矮花槽','校训石 / 左右矮花槽.001')),
 18: ('樱园 · 斋舍和老图',('狮子山 / 樱园斋舍','狮子山 / 老图书馆','校史馆 / 门厅'),()),
 24: ('桂园 · 宋卿体育馆',(),('宋卿 / 中轴与两侧高窗',)),
 25: ('梅园 · 食堂',('梅园 / 外壳与出入口','梅园 / 就餐区与窗吧台','梅园 / 取餐区','梅园 / 绿萝隔断'),('厅堂 / 抛光地砖与横纹',)),
 27: ('桂园 · 餐厅',(),('桂园食堂 · 餐厅',)),
 29: ('教五 · 南向教室',('教五 / 南立面','第二层 / 南侧临窗教室'),('测站 · 教五正门 / ESE',)),
 30: ('万林 · 落英湖',('万林 / 斜墙与顶板','万林 / 夹层与楼板'),
      ('万林 / 抬高的广场基座','浅灰板石 · 雨后的接缝','两折踏步和斜坡','阶灯栏杆与树池','长凳与临展展板')),
 32: ('总馆 · 西门到北塔',('西门到北塔',),()),
 35: ('珞珈山 · 第一区',(),('十九栋','山间 / 18栋','山间 / 20栋','台地')),
 36: ('狮子山两院 · 梅操 · 北坡',
      ('松园 / 宿舍楼和教学区','梅园 / 放映台和依山看台','斋舍 / 山墙和院台','樱顶西 / 饭厅和俱乐部',
       '狮子山 / 老图前院','狮子山 / 馆前林','狮子山 / 樱花大道','狮子山 / 樱花与沿街乔木',
       '坡前 / 大叶与骨架','狮子山 / 两院','樱顶 / 标高','樱顶 / 交错枝叶','文院 / 东院'),
      ('梅园 / 行政楼背后的山坡','行政楼 / 分层林木','弧形看台 / 入口两侧补砌的挡墙及覆土')),
 37: ('工学部 · 松园',(),('工学部一教','工八北面')),
 38: ('狮子山东端 · 理学楼',(),('理学院 / 建筑组',)),
 40: ('九一二 · 行政楼',('九一二 / 东西门塔及工学院','九一二 / 台基与道路','运动场 / 红色跑道','工学院 / 院前旗杆'),()),
}
def libraries():
    root=layer('05  分区建筑 / 链接到分镜')
    for number,(name,groups,objects) in PICKS.items():
        c=shot(number)
        source=c.file.with_suffix('.rebuilt.blend') if os.environ.get('LJ_LINK_REBUILT')=='1' else c.file
        if not source.is_file():raise FileNotFoundError(source)
        into=layer(c.id+'  '+name,root)
        with bpy.data.libraries.load(str(source),link=True,relative=False) as (src,dst):
            missing=(set(objects)-set(src.objects))|(set(groups)-set(src.collections))
            if missing:raise KeyError((c.id,missing))
            dst.collections=list(groups)
            dst.objects=list(objects)
        for ob in dst.objects:into.objects.link(ob)
        for group in dst.collections:into.children.link(group)
        into['场景']='//'+source.name
        into['镜头']=c.label
        print('LINK',c.id,name,flush=True)
    # Blender won't remap linked files saved with relative_remap disabled.
    # All film sets live alongside this .blend, each asset remains relative to its own library.
    for lib in bpy.data.libraries:
        path=Path(bpy.path.abspath(lib.filepath))
        if path.parent.resolve()!=TARGET.parent.resolve():raise ValueError(path)
        lib.filepath='//'+'_'*224+'.blend'
        lib.filepath='//'+path.name
def lane(x,y):
    a=(x-nineteen.PT.x)*cos(nineteen.A)+(y-nineteen.PT.y)*sin(nineteen.A)
    b=(y-nineteen.PT.y)*cos(nineteen.A)-(x-nineteen.PT.x)*sin(nineteen.A)
    return a,b
def terrain(x,y,z):
    h=waterfront.terrain(x,y,gate.lower(x,y,z))
    h=cinema.cut(x,y,fieldpark.cut(x,y,west.terrain(x,y,h)))
    a,b=lane(x,y)
    # Let the much denser S35 mesh replace this part of the regional DEM.
    # Blend only inside the patch boundary so the two surfaces meet.
    mask=site.plate(a,b,-92.,243.,-66.,46.,9.)
    sub=mask>0
    bench=np.array([green.height(u,t)+nineteen.PT.z for u,t in zip(a[sub],b[sub])])
    h[sub]=np.minimum(h[sub],h[sub]+(bench-3.5-h[sub])*mask[sub])
    for x0,x1,y0,y1,h0 in [(-47,-6,-431,-401,-5.15),(-504,-441,-31,24,-22.11),
                           (-347,-267,-313,-264,-17.91)]:
        falloff=site.plate(x,y,x0,x1,y0,y1,7.)
        h=np.minimum(h,h+(h0-h)*falloff)
    return h
def excluded(x,y):
    if overlook.exclude(x,y) or fieldpark.exclude(x,y) or cinema.exclude(x,y):return True
    if waterfront.cut(x,y) or gate.cut(x,y):return True
    i,j=west.area(x,y)
    if -29<j<53 and -40<i<18:return True
    a,b=lane(x,y)
    return -68<a<146 and abs(b-green.axis(a))<2.8
def geography():
    reg=layer('01  等高地表 / 东湖和落英湖')
    surface=site.ground(reg,(135,-121),span=5350,res=3.5,detail=1261,adjust=terrain,as_surface=True)
    site.lakeflat(reg,ripples=True)
    print('GROUND',flush=True)
    skip=site.YING+site.RIDGE+fieldpark.KEEP+site.SCI+list(cinema.MASK)+list(lakeside_halls.KEYS)+north_shore.KEYS
    skip+=['工学部第一教学楼','w153752721']+['w144407609'+str(i) for i in [0,1,2,4,5]]
    skip+=['w103751588','r19725659','w103752732','w1037341275','w1037341276','w1460728030',
           'w1389860246','w103751587','w103948549','w1477028022']
    site.buildings(layer('02  校园附楼与武昌街区'),origin=(118,-110),radius=4900,skip=skip,detail=1250,dress=True)
    print('CITY',flush=True)
    omit=list(cinema.MASK)+['w1444795208','w1382903479','九一二操场','九一二草坪','九一二跑道',
             'w123838955','w1383203263','w1383220162','w1442839110','w1442839111','w1442839112','w366939501',
             'w1268336180','w1268336181']
    site.roads(layer('03  道路 / 坡道和运动场'),origin=(214,-135),radius=2040,exclude=excluded,
               skip=omit,height=site.production_ground,detail=441)
    print('PATHS',flush=True)
    forest=layer('04  林冠 / 选址用')
    site.population(forest,center=(110.,-159.),span=2140.,cut=lambda x,y:excluded(x,y) or fieldpark.hillside.without(x,y),
                    lod3=0.,lod4=1390.,wind=False,surface=surface)
    site.outerwood(forest)
    print('TREES',flush=True)
def landmarks():
    marks=layer('06  地名 / 显示叠加层后单独打开')
    marks.hide_render=True
    with open(ROOT/'reference/geography/landmarks.csv',encoding='utf-8-sig',newline='')as stream:
        rows=csv.reader(stream)
        next(rows)
        for name,key,kind,x,y,z,lon,lat,url in rows:
            p=v(float(x),float(y),float(z or -27.5))
            ob=empty('· '+name,marks,p)
            ob['OSM']=key
            ob['经度 WGS84']=float(lon)
            ob['纬度 WGS84']=float(lat)
            ob['位置含义']='开放地图要素形心，非建筑入口'
            ob['出处']=url
            ob.show_in_front=True;ob.show_name=True;ob.empty_display_size=6.
    marks.hide_viewport=True
def cameras(s):
    bookmarks=[
        ('从珞珈山望东湖',(185,-2080,1140),(95,-53,-12),36.5),
        ('真北朝上 · 主校区平面',(48,-112,2000),(48,-112,0),0),
        ('八一路到万林',(-924,-1022,342),(-352,-380,-11),32.4),
        ('樱花大道与百步梯',(-61,-236,135),(0,53,13),40.5),
        ('松园中路与工学部',(-355,203,179),(-42,508,-7),37.3),
        ('行政楼与九一二',(131,88,157),(208,-130,3),29.7),
        ('十八栋与枫园',(1000,-897,301),(633,-553,19),46.1),
        ('从东湖回望凌波门',(1381,936,295),(591,175,-5),39.7),
    ]
    cameras=[]
    for i,(name,eye,at,focal) in enumerate(bookmarks,1):
        cam=cine.camera(f'{i:02}  '+name,focal or 35,None,where='07  八个观察位置 / 方向键换帧')
        cam.data.clip_start=.22;cam.data.clip_end=15000
        if focal:cine.aim(cam,eye,at)
        else:
            cam.location=eye
            cam.rotation_euler=(0,0,-radians(12.75))
            cam.data.type='ORTHO'
            cam.data.ortho_scale=2650.
        m=s.timeline_markers.new(name,frame=i)
        m.camera=cam
        cameras.append(cam)
    s.frame_start=1;s.frame_end=len(bookmarks)
    s.camera=cameras[0]
    s.frame_set(1)
    cine.set_quality(2400,24,False)
    s.render.resolution_y=1600
    s.render.filepath='//../review/overview/'
    s.render.use_persistent_data=False
def build():
    s=bpy.context.scene
    s.name='珞珈山 · 武汉大学'
    s['方向']='百步梯上行是局部 +Y。真北约向右 13°。'
    s['基准']='樱花大道中央梯轴路心为原点。单位米。相对高程结合 DEM 与台地推演。'
    s['编辑']='左右方向键选八个取景点。分区子集合标有来源镜号。修改原分镜后重开总图。'
    s['说明']='总图用于选址。全校路网的接缝、院落和次要建筑仍为近似。细节以各分镜为准。'
    s['署名']='© OpenStreetMap contributors · ODbL 1.0. Contains modified Copernicus DEM GLO-30 data. See reference/geography/NOTICE.txt'
    cine.sky('afternoon',az=-161.,alt=44.02,sun=5.927,fill=1.416,ex=.2,clear=.781)
    geography()
    libraries()
    landmarks()
    cameras(s)
    air.mist(651.,4495.,.62,(.38,.53,.696),.064,filter_mist=2.)
    bpy.context.view_layer.update()
    print('CATALOG',len(bpy.data.libraries),'libs',len(bpy.data.objects),'objects',len(bpy.data.meshes),'mesh',flush=True)
    save(TARGET)
