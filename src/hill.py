"""Sakura Avenue, Yingyuan and the old library. Coordinate origin on the central axis of the avenue."""
from geo import *
import cine,avenue,dorm,oldlib,sakura,weather,actors,kit,garden
from unit import track,locked,roll
from scatter import Grove,breeze
def macro(c):
    # Focus stack for one real-sized 35 mm spray opposite the arch.
    world=layer('樱园 / 枝条与背景')
    off=avenue.street(-4.719,1.883,1.771)
    q=rotz(radians(-208.3))
    pt=lambda x,y,z:off+q@v(x,y,z)
    cine.sky('spring',az=-57.3,alt=32.9,ex=1.02,fill=1.352,sun=3.608)
    cine.light('阴天 / 天光','AREA',pt(.395,-.566,.623),'e9f5ff',9.729,.573,look=off)
    cine.light('水光 / 枝梢','AREA',pt(-.35,.191,.841),'fff3dc',8.17,.26,look=off)
    r=random.Random(742)
    # Trunk on the high side, a continuous branch ending in the macro cluster.
    base=v(-.286,.067,.116)
    head=off+q@base
    root=avenue.street(-5.272,4.77)
    root.z=avenue.bed(root.x,root.y)
    body=[root-Z*.1,root+v(.034,.035,.638),root+v(.055,-.243,.948),root+v(.315,-.671,1.261),
        off+v(.253,1.314,.594),off+v(.423,.936,.491),pt(-.463,-.276,.274),pt(-.423,-.047,.163),head]
    wood=Mesh();sakura.trunk_surface(wood,r,body,.177,.0064,1)
    wood.done('樱园 / 垂枝与主干',world)
    import yoshino,pendant
    def orient(f):
        return q@Q(X,.063*sin(f*.054))@Q(Y,.009*sin(f*.119-.54)+.0061*sin(f*.074))@Q(Z,.019*sin(f*.067))
    main,pivot=yoshino.build(world,base,head,q,orient,c.frames)
    pendant.film(world,main,pivot,base,head,q,orient,c.frames)
    b=Mesh();b.box('grass',(off.x,-11,-1.291),(140,47,.692));b.done('远处 / 绿地',world)
    for j in range(15):
        p=pt(r.uniform(-7.728,7.194),r.uniform(7.9,14.812),0)
        put(garden.tree(['camphor','osmanthus','privet','ginkgo'][j%4],71+(j%4),3,'spring',False),'花枝背后 / 林荫',world,(p.x,p.y,-.938),r.uniform(0,tau),r.uniform(.73,1.37))
    for j in range(2):
        root=pt((-1)**j*4.52,r.uniform(1.998,3.247),-2.077)
        put(sakura.cherry(31+(j%2)*24,3,'spring',.926,True,False),'花枝远景',world,root,q@rotz(r.uniform(-.613,.702)),r.uniform(.684,.82))
    for j in range(5):
        p=pt((j-2)*1.624,7.312+r.uniform(-.517,.413),0)
        put(garden.tree('osmanthus',43+j%2,3,'spring',True),'高叶 / 散景',world,(p.x,p.y,-.275),r.uniform(0,tau),.655)
    spray=sakura.hero(39).mesh('樱园 / 散焦花束')
    ties=Mesh()
    for j in range(5):
        x=r.choice([-1,1])*r.uniform(.197,.561)
        source=pt(x,r.uniform(.342,.71),r.uniform(-.15,.224))
        orient2=q@Q(Y,r.uniform(-1.21,.49))@Q(Z,r.uniform(-.44,.473))
        sz=r.uniform(.73,1.24)
        put(spray,'花枝背后的花',world,source,orient2,sz)
        node=source+orient2@(base*sz)
        p=node+orient2@v(-.084,.018,.032)
        branch=[pt(-.911,.451+.18*j,.641),node+q@v(-.268,.059,.11),p,node]
        sakura.trunk_surface(ties,random.Random(92+j),branch,.027,.0068*sz,1)
    ties.done('后景 / 雨后的枝条',world)
    def arc(f,t):
        k=.39*t+.61*smooth(t)
        p=pt(-.072+.11*k,-.704+.083*k,-.058+.024*k)
        dest=pt(-.021+.064*k,-.014,.018-.003*k)
        target=head+orient(f)@(v(-.035,-.039,.019).lerp(v(.061,-.011,.023),smooth((t-.092)/.613))-base)
        return p,dest,target
    cam=roll(c.slug,91.3,8.246,arc,rate=1)
    bpy.context.scene.render.motion_blur_shutter=.386
def take(c):
    if c.number==46:
        import season
        return season.dusk(c)
    if c.number==17:
        import overlook
        return overlook.take(c)
    if c.number==22:
        import faculties
        return faculties.take(c)
    if c.number in (20,21):
        import archive
        return archive.take(c)
    if c.number in (9,10):
        import bicycles
        return bicycles.take(c)
    if c.number==15:
        import umbrella
        return umbrella.take(c)
    if c.number in [8,16,28]:
        import cell
        return cell.shoot(c)
    return {11:macro,12:promenade,13:shutter,14:reflection,19:turret,23:crossing}[c.number](c)


import students
def setup_avenue(c,extent=68,quality=1,full=True):
    cine.sky('spring',az=-57.3,alt=32.9,ex=.817,fill=1.321,sun=4.227)
    avenue.construct(quality,'spring',full,extent,True)
    where=layer('樱花大道 / 草木与散落的春光')
    r=random.Random(627)
    weather.stair_petals(where)
    weather.loose_leaves(where,[avenue.street(r.uniform(-16,31),r.choice([-1,1])*r.uniform(1.099,3.136),.00285) for j in range(660)])
    for i in range(83):
        f=r.randrange(1,c.frames+1)
        p=avenue.street(r.uniform(-12.8,25.62),r.uniform(-1.4,3.156),r.uniform(.1,4.81))
        weather.drifting(where,p,f,679+i,avenue.avenue_grade,(.774,-.154),r.uniform(.412,.86),r.uniform(.79,1.18))
    return where
def lane_extras(where,c,early=False):
    # Walking lanes, distributed phases and lengths. Curved lane rises under each actor.
    r=random.Random(542)
    for j,(key,x,y,d) in enumerate([(9,-5.26,.14,1),(1,-2.93,1.31,1),(14,-1.821,2.167,1),
         (7,9.33,-.604,-1),(4,8.986,-1.759,-1),(12,13.1,.946,1),(5,19.6,-1.536,-1),(13,21.432,.342,1),
         (11,25.441,1.798,1),(2,27.115,-.974,-1),(8,33.05,-.156,-1),(10,34.67,.852,1),(15,44.63,.062,1),
         (7,55.468,1.411,1),(13,57.32,2.12,1),(1,63.346,-1.59,-1),(0,66.67,.16,1),(11,72.13,-1.21,-1)]):
        if early and j<3:continue
        t=r.uniform(11.732,14.824);vel=r.uniform(.57,.667)/t
        a=avenue.street(x,y);b=avenue.street(x+d*vel*(c.frames-1),y+r.uniform(-.158,.157))
        students.passing(where,key,a,b,gesture='carry' if j in [3,10] else '',lod=1 if x<16 else 2,ground=avenue.paving,period=t,phase=r.random()*2,look=(.34*(-1 if j%2 else 1),.069) if j in (1,2,3,4) else (r.uniform(-.164,.12),.081),rate=2 if x<16 else 4,pack=j not in (0,6,10,15))
    students.person(where,6,avenue.street(5.27,2.56),pi-.794,'stand','camera',1,look=(.056,-.122))
    students.person(where,12,avenue.street(6.79,2.585),pi*1.307,'stand','',1,look=(-.024,.095))
    for j,(key,x,y,sg) in enumerate([(8,7.025,7.35,-1),(9,-6.582,7.822,1),(13,12.75,7.215,1)]):
        students.passing(where,key,(x,y,1.32),(x+sg*c.frames*.042,y,1.32),lod=1 if j<2 else 2,phase=1.39+j,gesture='book' if j==1 else '',period=14.94)
def promenade(c):
    where=setup_avenue(c,95)
    r=random.Random(76)
    # A bend in the distant road, caught through backlit leaves.
    for j in range(54):
        kind=['camphor','privet','ginkgo','sequoia'][j%4]
        put(garden.tree(kind,31+(j%5),4,'spring',False),garden.NAMES[kind],where,(r.uniform(97,146),r.uniform(-34.,36.),r.uniform(-1.,.18)),r.uniform(0,tau),r.uniform(.84,1.84))
    # The ground continues up the far bend. It should never reveal a patch of sky at foot level.
    g=Mesh()
    g.grid('grass',[[v(x,y,z+.57*cos(y*.163+x*.08)) for y in range(-48,48,2)] for x,z in [(81,-2.84),(99,-1.41),(117,1.75),(133,5.16),(156,8.21)]])
    g.done('东端 / 林坡',where)
    for j in range(29):
        put(garden.tree('privet',42+j%4,4,'spring',False),'球形女贞',where,(r.uniform(105,126),r.uniform(-16,26),r.uniform(-1.,.48)),r.uniform(0,tau),r.uniform(.47,.88))
    import air
    air.mist(5.621,121,.234,(.36,.413,.477))
    cine.light('晨光 / 叶间反射','AREA',(-11.51,-3.79,5.313),'ffedd8',552,5.44,look=(-3.,.6,1.5))
    crowd=layer('樱花大道 / 同路')
    lane_extras(crowd,c)
    students.passing(crowd,0,avenue.street(-10.86,1.58),avenue.street(-7.66,1.48),lod=0,phase=.26,ground=avenue.paving,period=13.886,look=(.09,-.077))
    from dataclasses import replace
    passing=replace(actors.CAST[12],name='楠',haircut='ponytail01',tint='1c1412',pack='585342',jacket='aac3c1',style=.94)
    students.passing(crowd,passing,avenue.street(-9.176,-1.483),avenue.street(-12.213,-2.105),gesture='phone',lod=0,phase=.167,ground=avenue.paving,period=14.121,look=(-.093,.225))
    for i,(x,y,z,f) in enumerate([(-11.8,-.79,1.991,26),(-8.12,-1.,2.672,19),(-4.901,.889,1.939,55),(-9.61,-.95,1.677,58),(-12.374,-1.176,1.777,42)]):
        weather.drifting(where,avenue.street(x,y,z),f,1081+i,avenue.avenue_grade,(.64,-.274),.66,1.15,0)
    track(c,avenue.street(-16.481,-1.785,1.424),avenue.street(-14.78,-1.122,1.555),
          avenue.street(2.85,2.496,3.144),avenue.street(4.05,2.721,2.922),57.2,2.25,focus=(12.363,13.226),jitter=.0047)
def shutter(c):return photo_beat(c)
def reflection(c):return mirror_beat(c)
def turret(c):return tower_beat(c)


def phone_negative(c,position,aim):
    # The tiny viewfinder image is photographed from the same 3D set. No external photo.
    s=bpy.context.scene
    cam=cine.camera('屏内 / 另一个机位',22.31,8.)
    cine.aim(cam,position,aim)
    path=DATA/'props'/'handset'/'S13.png';path.parent.mkdir(parents=True,exist_ok=True)
    cine.set_quality(752,18,False)
    s.render.resolution_y=470;s.frame_set(41)
    s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
    return str(path)
def photo_beat(c):
    where=setup_avenue(c,39)
    extras=layer('樱花大道 / 取景')
    for j,(x,y) in enumerate([(1.443,3.886),(-.916,6.707)]):
        steps=actors.stair_path()
        i=min(range(len(steps.path)),key=lambda k:abs(steps.target(k)[0]-y))
        students.person(extras,[1,0][j],(x,0,0),pi,'stairs',lod=1,phase=i+.38,path=steps,period=14.638+.82*j,look=(-.09,.083))
    base=avenue.street(-2.644,-1.541)
    yaw=pi-.178
    at=lambda x,y,z:base+rotz(yaw)@v(x,y,z)
    # The optical centre of the handheld camera lies just above the hands.
    img=DATA/'props'/'handset'/'live06'/'s0001.png'
    img.parent.mkdir(parents=True,exist_ok=True)
    from dataclasses import replace
    hero=layer('取景人 / 双手')
    a=actors.Player(replace(actors.CAST[0],name='雨',fingers=True,jacket='576c73',pack='9aa388'),hero,base,yaw,0)
    kit.style(a)
    phone=empty('取景器 / 左手持稳',hero)
    def lift(f):return smooth((f+1)/25)-.72*smooth((f-48)/19)
    def phone_at(f,p):
        k=lift(f)
        mid=p+v(-.038-.023*(1-k),-.33-.073*k,-.141+.183*k-.0047*bell(f-42,2.005))
        q=rotz(.018*sin(f*.106)-.012)@Q(X,-.178-.14*k+.007*sin(f*.234))@Q(Y,-.04+.027*sin(f*.15))
        return mid,q
    def locate(f,t,h,p,q,sol):
        mid,ori=phone_at(f,p)
        return mid,ori@Q(Y,pi/2)
    a.attach('head',phone,motion=locate)
    fingers=a.rest
    def hand(f):
        def pose(headp,head,chestp,torso):
            mid,q=phone_at(f,headp);res={'grip':.567}
            for sg,sd in [(1,'.L'),(-1,'.R')]:
                j=lambda k:fingers[k+sd][0]
                knuckle=j('finger3-1')-j('palm')
                pole=j('finger2-1')-j('finger5-1')
                qc=q@actors.align(knuckle,v(-.341*sg,-.853,.414),pole,Z)
                wrist=mid+q@v(sg*.089,-.014,.002+sg*.006)-qc@knuckle
                res[sd]=wrist
                dirs={}
                for i in range(2,6):
                    h=(3.26-i)*.089
                    chain=[(.44,-.86,.218),(.896,-.124,.071),(.856,.411,-.186)] if i==2 else [(.661,-.61,.176),(.891,.18,.095),(.819,.588,-.17)]
                    dirs[i]=[q@v(-sg*xx,yy,h+dz) for xx,yy,dz in chain]
                press=bell(f-42,2.18) if sg<0 else 0.
                chain=[(.119,-.796,.529),(.765,-.093,.020),(.878,-.036-.205*press,-.527)] if sg<0 else [(.214,-.613,.331),(.74,-.201,.144),(.886,-.017,-.457)]
                dirs[1]=[q@v(-sg*xx,yy,dh) for xx,yy,dh in chain]
                res['hand'+sd]=(qc,dirs)
            return res
        return {'pose':pose}
    a.animate('stand',gesture='camera',rate=1,custom=hand,look=(.018,-.07))
    # Bake a second Cycles camera, from the lens on the phone, once per frame.
    # The sequence is portable. All animation, including the people on the steps, lives on the set.
    s=bpy.context.scene
    cam=cine.camera('手机后摄 / 动态取景',21.84,6.6)
    hero.hide_render=True;original=s.render.filepath
    for f in range(1,c.frames+1):
        p,q=phone_at(f,a.history[f]['head'][0])
        origin=at(*(p+q@v(.05,-.013,.016)))
        t=origin+rotz(yaw)@q@Q(X,-.052)@v(0,-14.33,0)
        cine.aim(cam,origin,t,f,13.9,21.84)
    cine.set_quality(736,14,False);s.render.resolution_y=460
    for f in range(1,c.frames+1):
        target=img.with_name(f's{f:04}.png')
        if target.exists() and target.stat().st_size>256:continue
        s.frame_set(f);s.render.filepath=str(target)
        bpy.ops.render.render(write_still=True)
    s.render.filepath=original;hero.hide_render=False
    disp=put(students.mobile('4e615b',str(img)),'把花带回去',hero,parent=phone)
    mat=next(m for m in disp.data.materials if '手机取景' in m.name)
    nodes=mat.node_tree.nodes
    pic=next(n for n in nodes if n.type=='TEX_IMAGE')
    pic.image.source='SEQUENCE';pic.image_user.frame_duration=c.frames;pic.image_user.frame_start=1
    pic.image_user.frame_offset=0;pic.image_user.use_auto_refresh=True
    screen=next(n for n in nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']
    for f,k in [(1,1.271),(41,1.271),(42,.029),(43,.114),(44,1.271),(60,1.271)]:channel(screen,'default_value',f,k)
    # An unhurried wrist dip on the shutter click.
    cine.light('柔光 / 手背','AREA',at(-.27,1.33,2.541),'fff5e2',24,.954,look=at(0,-.44,1.473))
    for x,y,z,f in [(.23,-.78,1.467,13),(-.29,-.81,1.727,30),(.04,-1.184,1.57,53)]:
        weather.drifting(where,at(x,y,z),f,877+f,avenue.avenue_grade,(.437,-.07),.463,.987,0)
    def path(f,t):
        p=at(-.467+.047*t,.681-.116*t,1.625+.01*sin(pi*t))
        head=a.history.get(f,a.history[min(a.history,key=lambda k:abs(k-f))])['head'][0]
        mid,q=phone_at(f,head)
        focus=at(*mid)
        aim=focus+rotz(yaw)@v(-.096+.045*t,.0,.037-.039*lift(f))
        return p,aim,focus,64.715,.257*sin(5.26*t)
    roll(c.slug,54.715,3.111,path,rate=1)


def mirror_beat(c):
    import water
    cine.sky('spring',az=-57.3,alt=32.9,ex=.972,fill=1.461,sun=4.293)
    place=layer('夜雨 / 路面')
    avenue.body(place)
    avenue.garden(layer('夜雨 / 枝头'),quality=1,side=False,av=31,wind=True)
    dorm.build(lod=1,full=False)
    pos=avenue.street(-2.624,1.374,.00361)
    # A smaller flowering lateral, just above the pool, breaks up the reflected facade.
    from scatter import Grove
    r=random.Random(741)
    g=Mesh()
    shoots=Grove('浅水 / 侧枝花束',sakura.twigs(1,'spring'),.027,1.975)
    trunk=[v(-5.23,4.35,2.532),v(-4.71,4.073,3.095),v(-3.751,3.781,2.83),v(-3.47,3.26,2.76),v(-2.981,3.109,2.431),v(-2.278,3.23,2.054)]
    sakura.trunk_surface(g,r,trunk,.046,.005,1)
    for j in range(5):
        p=arc(trunk,.52+.108*j)
        path=[p,p+v(.129,.033,-.11),p+v(.346,.11,-.157)+polar(j*2.4,.26),p+v(.552,.021,-.186)+polar(j*2.4,.34)]
        sakura.trunk_surface(g,r,path,.013,.0027,1)
        for k in range(8):
            pt=arc(path,(k+1)/8.)
            shoots.add(pt,basis(v(.372,r.uniform(-1,1),r.uniform(-1,.46))),r.uniform(.636,1.118),k%5)
    g.done('过路枝 / 路面倒影',place);shoots.done(place)
    cine.light('云隙 / 反射枝','AREA',(-2.36,1.753,1.18),'ffe2cc',76,1.741,look=(-2.513,3.176,2.671))
    water.wet_patch(place,pos,31,extent=(.636,.466))
    water.splash(place,pos,31)
    def ripple_follow(point,f):
        return float(water.profile(np.float32((point-pos).length),(f-30.67)/24,.00134))
    water.drifting_petal(place,pos+v(.109,.104,.00027),50.5,1215,(.191,.119),1.052,lift=ripple_follow)
    r=random.Random(448)
    petals=[]
    for j in range(18):
        point=pos+v(r.uniform(-.378,.398),r.uniform(-.248,.326),r.uniform(-.00033,.00023))
        if (point-pos).length<.145:continue
        petals.append((point,r.uniform(.76,1.173)))
    for j,(pt,sz) in enumerate(petals):
        if (pt-pos).length>.248:continue
        ob=put(weather.loose(7+j%6,0),'水边 / 原先的落英',place,scale=sz)
        for f in range(-2,c.frames+3):
            at=pt+v(.0086,.0057,0)*math.sin(f*.033+j)
            at.z=pos.z+.00014+ripple_follow(at,f)
            channel(ob,'location',f,at)
            channel(ob,'rotation_euler',f,(.01*sin(f*.61+j),.012*cos(f*.421+j),j*4.612+.132*sin(1.46+j+f*.09)))
        linear(ob)
    weather.lodged_leaf(place,pos+v(.242,-.154,-.00039),.213,.0784,64)
    def path(f,t):
        start=v(-2.738,.584,.874);p=start+v(-.041,.046,-.092)*t
        aim=pos+v(-.017+.039*t,.011*t-.013,0.)
        dist=(aim-p).length
        x=smooth((f-13)/20)
        focus=1/mix(1/4.065,1/dist,x)
        return p,aim,focus,52.6,-.26+.39*t
    roll(c.slug,60.7,3.6,path,rate=1)


def tenthirty():
    return cine.sky('blue',az=-52.86,alt=49.49,ex=.67,fill=1.12,sun=4.183)
def tower_beat(c):
    # A short arc across two of the octagonal faces. Pad the corners with soft, close cedar branches.
    import air
    tenthirty()
    oldlib.build(lod=0)
    oldlib.plaza(layer('樱顶 / 庭院'),False)
    where=layer('树梢 / 塔楼')
    avenue.terrace(where,quality=2)
    for j,(x,y,z,k) in enumerate([(23.12,55.485,17.772,1.428),(41.833,70.779,17.794,1.354),(39.955,53.21,17.793,1.366)]):
        put(garden.tree('camphor' if j!=2 else 'ginkgo',53+j,2,'spring',True),'学校上空 / 遮挡',where,(x,y,z),j*1.75,k)
    def path(f,t):
        u=.71*t+.29*smooth(t)
        angle=mix(-.908,-.991,u)
        p=v(0,oldlib.CENTER,30.787+u*.723)+polar(angle,63.)
        aim=v(0,oldlib.CENTER,40.046+.362*u)
        return p,aim,v(5.88,89.211,38.),49.12,.06-.166*u
    roll(c.slug,49.12,3.27,path)
    air.mist(9.,240.,.129,(.387,.496,.589))


def crossing(c):
    from dataclasses import replace
    tenthirty()
    # The lens rides just inside the gate on the east side, parallel to the western jamb.
    dorm.build(lod=0,full=False)
    avenue.body(layer('樱园 / 路面'))
    avenue.garden(layer('门外 / 花冠'),'spring',1,False,41,True)
    where=layer('门楼 / 穿过拱券')
    weather.stair_petals(where)
    down=actors.stair_path(22.523,4.21,True)
    down.pin=True
    i=min(range(len(down.path)),key=lambda j:abs(down.target(j)[0]+13.91))
    cast=replace(actors.CAST[10],name='雨',jacket='99baba',fingers=True,glasses=False)
    visitor=actors.Player(cast,where,(-.442,0,0),0,0)
    kit.style(visitor,False,False)
    visitor.animate('stairs',gesture='book',custom=students.embrace(visitor),
                  phase=i+.576,path=down,look=lambda f:(.012+.186*smooth((f-21)/39),.117-.21*smooth((f-26)/44)),period=14.036,rate=1)
    # Counterflow along both the avenue and the transverse landing.
    r=random.Random(363)
    far=layer('门外 / 上课路上')
    for j,(cast0,x,y,l) in enumerate([(7,-7.43,.077,-3.328),(5,-8.17,.804,-3.41),(4,-16.887,-1.136,3.53),(12,-19.641,-1.583,3.072),(9,-26.326,.832,3.62),(1,-1.892,1.177,-3.326)]):
        students.passing(far,cast0,avenue.street(x,y),avenue.street(x+l,y+.023),ground=avenue.paving,gesture='carry' if j==3 else '',lod=2,
                         phase=r.uniform(0,1.744),period=r.uniform(12.5,14.2),look=(.202*(-1)**j,.068),rate=3)
    students.passing(far,3,(-3.486,7.913,1.32),(-6.799,7.677,1.32),period=13.26,lod=1,phase=.664,look=(.126,.099))
    students.passing(far,14,(-6.87,6.821,1.32),(-3.338,6.883,1.32),period=13.854,lod=1,phase=.49)
    for j in range(19):
        x,y=r.uniform(-37,10),r.uniform(-18,-8)
        put(garden.tree('camphor' if j%3 else 'ginkgo',337+j%5,3,'spring',False),'香樟 / 路对面',far,avenue.street(x,y,-.662),r.uniform(0,6.28),r.uniform(.779,1.126))
    # A few leaves move through the light but stay clear of her face.
    for n,(x,y,h,k) in enumerate([(-1.92,12.554,4.411,14),(-1.111,11.715,3.973,36),(-1.842,11.31,4.04,58),(.327,10.976,3.42,51)]):
        weather.drifting(where,v(x,y,h),k,560+n,lambda x,y:dorm.grade(y,True),(.174,.078),.674,1.054,0)
    cine.light('门洞 / 地面反光','AREA',(1.22,9.414,4.121),'fff0da',43,3.586,look=(-1.77,13.557,3.491)).visible_glossy=False
    def path(f,t):
        u=.739*t+.261*smooth(t)
        a,z=down.at(i+.576+(f-1)/14.036-.501)
        p=v(2.381-.236*u,13.677+.225*u,4.295-.192*u)
        target=v(-.442,-a-.572,z+1.221)
        return p,target,target+v(.15,.227,-.045),42.325,.06-.23*t,.284-.175*smooth((t-.263)/.661)
    roll(c.slug,47.13,2.633,path,rate=1)
