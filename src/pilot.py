"""S18 · The ninety-five steps, intended as a single memory in three camera moves.
Frame 95 is hidden behind a passing shoulder. Frame 226 is a descending tilt and stair match.
All three paths share the same physical set, student animation, and world axis."""
from geo import *
import cine,dorm,avenue,sakura,weather,actors,kit
from scatter import Grove,breeze
F0=95;F1=226;LENGTH=360
def camera_keys(part,f):
    t=(f-1)/24
    if part==0:
        # The shutter opens on a nearly stationary flower. Ease into a step only
        # after the anthers are legible, then return to the matched portal marks.
        lag=.88*(f-1) if f<=9 else (7.04+.88*((f-9)-(f-9)**2/10) if f<14 else 9.24*(1-smooth((f-14)/44)))
        u=(f-1-lag)/(F0-1)
        # Slow track by the first blossom, opening to the speed of a walk.
        advance=.085*u+.915*((u*u/.528) if u<.264 else (u-.132))/.868
        x=mix(-5.161,-.274,advance)
        y=mix(-1.185,.761,advance)
        z=1.592-.247*smooth((u-.675)/.321)+avenue.road_z(x)+.014*sin(t*11.35)*(.049+.951*smooth((f-8)/19))
        p=v(x,y,z)
        yaw=27.36-26.88*smooth(.055+.931*u)
        pitch=17.44+.72*smooth(u)-2.02*smooth((u-.731)/.259)
        focus=mix(.754,1.05,smooth(3*u))
        ln=37.6-11.77*smooth((u-.155)/.699)
        # A controlled rack: interpolate dioptres rather than distance.
        focus=1/mix(1/focus,1/13.69,smooth((u-.157)/.229))
        fstop=2.85+2.85*(1-smooth((f-14)/14))
        pitch+=3.475*bell(f-60,17.364)
        ln-=4.91*bell(f-58,18.855)
        roll=-.531+.59*smooth(u)+.077*sin(t*3.29)
        exposure=.811+.097*sin(pi*u)
    elif part==1:
        u=(f-F0)/(F1-F0)
        y=mix(11.669,14.414,.845*u+.155*u*u)
        x=-.341+.226*smooth(u)
        z=1.35+.261*smooth(u*4.16)+dorm.grade(y)+.012*sin(t*9.776)
        p=v(x+.019*sin(t*5),y,z)
        pitch=16.136+7.7*smooth(u*2.003)-3.43*smooth((u-.43)/.311)-64.34*smooth((u-.661)/.339)
        yaw=1.756+.71*sin(5.1*u)-1.174*smooth((u-.43)/.428)
        focus=1/mix(1/8.112,1/1.768,smooth((u-.708)/.292))
        ln=25.83+.21*smooth(u)+1.752*smooth((u-.716)/.284)
        fstop=3.646
        roll=.08*sin(u*8.83)
        exposure=.62+.255*smooth((u-.021)/.23)-.204*smooth((u-.29)/.284)+ .215*smooth((u-.705)/.265)-2.077*bell(f-95.37,2.616)
    else:
        u=(f-F1)/(LENGTH-F1)
        # The dark upper corridor is skipped on the matching stair. A gentle deceleration at the crest.
        y=44.711+5.927*(u-.037*sin(u*2*pi)+.066*smooth((u-.18)/.561))
        k=f-226
        y+=(-.099337-.009*k)*(1-smooth(k/30))
        crest=clamp((f-317)/43.)
        y+=1.38*crest*crest*(1.-crest)
        settle=1.-.858*smooth(crest)
        z=1.61+dorm.grade(y)+.013*settle*sin(t*10.356)
        x=-.115+.133*smooth(u)+.058*sin(pi*u*1.86)
        p=v(x+.022*settle*sin(5.33*t),y,z)
        yaw=.032+.03*sin(t*2.1)
        pitch=-43.902+62.792*smooth(u/.31)+1.811*smooth((u-.303)/.676)
        focus=1/mix(1/1.766,1/40.784,smooth((u-.035)/.237))
        ln=27.792-7.656*smooth((u-.008)/.334)+.12058*(1-smooth(k/29))
        fstop=4.156
        roll=.11*sin(t*3.464)+.092*sin(t*1.544)
        exposure=.958+.355*smooth(.06+u*2.66)-.355*(1-smooth(k/22))
    a=radians(yaw);b=radians(pitch)
    direction=v(sin(a)*cos(b),cos(a)*cos(b),sin(b))
    if part==0:
        axis=max(.64,(v(-4.795,-.574,1.834)-p).dot(direction))
        focus=1/mix(1/axis,1/13.69,smooth((f-16.4)/22.42))
    if part:
        flat=smooth((f-208)/14.)*(1-smooth((f-230)/13))
        d=f-226
        petal=.89-.0189*d+.072*sin(.28*d)
        focus=1/mix(1/focus,1/max(.53,petal),flat)
        fstop=mix(fstop,1.55,flat)
    target=p+direction*11.3
    return p,target,ln,focus,fstop,roll,exposure
def cameras():
    s=bpy.context.scene
    cams=[]
    for i,(start,end) in enumerate([(1,F0-1),(F0,F1-1),(F1,LENGTH)]):
        name=('01 / 樱花大道 · 推焦','02 / 券洞 · 两人的背影','03 / 樱顶 · 抬头')[i]
        cam=cine.camera(name)
        cam.data.clip_start=.021
        for f in range(start-4,end+6):
            p,t,ln,focus,stop,roll,ev=camera_keys(i,f)
            channel(cam.data.dof,"aperture_fstop",f,stop)
            cine.aim(cam,p,t,f,focus,ln,roll,ev if start<=f<=end else None)
        linear(cam);linear(cam.data)
        marker=s.timeline_markers.new(name,frame=start);marker.camera=cam;cams.append(cam)
    for f,shutter in [(1,.247),(13,.247),(25,.48),(LENGTH,.48)]:channel(s.render,'motion_blur_shutter',f,shutter)
    s.camera=cams[0];s.frame_set(1)
    return cams
def cherry_crossing(where):
    from garden import crooked
    r=random.Random(645)
    # The last low branch has real supporting wood all the way to the trunk, up and out of the footpath.
    root=v(-5.28,3.437,2.216)
    point=v(-4.822,-.545,1.827)
    path=[root,v(-4.72,2.876,2.741),v(-4.93,2.311,2.534),v(-5.269,1.461,2.622),
          v(-5.63,.726,2.156),v(-5.391,.222,1.978),v(-5.314,-.12,2.012),point+v(-.286,.067,.116)]
    g=Mesh()
    sakura.trunk_surface(g,r,path,.037,.0061,1)
    g.done('过路枝 · 生长方向',where)
    spr=Grove('花束 · 悬枝',sakura.twigs(1,'spring'),.057,2.77)
    for i in range(13):
        p=arc(path,.11+.693*i/12);d=polar(r.uniform(0,tau),1.,r.uniform(-.28,.37))
        spr.add(p,basis(d),r.uniform(.58,.988),i%5)
    spr.done(where)
    pivot=v(-.286,.067,.116)
    sprig=sakura.hero(57)
    sprig.verts=[p-pivot for p in sprig.verts]
    mesh=sprig.mesh('染井吉野 / 开场近枝')
    ob=put(mesh,'七分开 · 雨珠',where,point+pivot)
    breeze(ob,.058,.31,-.684,LENGTH)
    # The breeze is weakest as the branch passes close to the lens.
    for f in (-6,0,6,12,18,24,30,36):
        t=f/24*tau*.31-.684
        mag=.0094+.0486*smooth((f-15)/21)
        a=mag*(sin(t)+.29*sin(t*2.46+.21)+.23*sin(t*.41))
        b=mag*(.69*sin(t*.716+.81)+.21*sin(t*1.63+.91))
        channel(ob,'rotation_euler',f,(a,b,a*.23))
    # Asymmetric rim opposite the sun, just enough for the stamens.
    cine.light('水汽 / 近景反光','AREA',point+v(.746,.322,.627),'fff3e7',23.74,.576,look=point)
    cine.light('花瓣 / 回光','AREA',point+v(.21,-.56,.58),'f2f6ff',4.4,.32,look=point)
    for k in range(4):
        p=path[4+k%2]
        q=Q(Y,r.uniform(-1.,.4))@Q(Z,r.uniform(-.29,.61))
        at=p
        ab=put(mesh,'后簇',where,at,q,r.uniform(.884,1.127))
        breeze(ab,.047,.321+k*.031,r.random()*tau,LENGTH)
def events(where):
    r=random.Random(55889)
    weather.stair_petals(where)
    weather.loose_leaves(where,[avenue.street(r.uniform(-20,20),r.choice([-1,1])*r.uniform(1.15,3.136),.0024) for j in range(220)])
    for i in range(27):
        f=r.randrange(1,114)
        p=v(r.uniform(-6.542,5.318),r.uniform(2.8,10.66),r.uniform(.75,5.87))
        weather.drifting(where,p,f,1407+i,avenue.avenue_grade,(.67,-.093),r.uniform(.441,.851),start=-9,end=147)
    weather.drifting(where,(-4.411,.225,2.142),24,111,avenue.avenue_grade,(.64,.103),.576,1.09,0,start=-12,end=134)
    weather.drifting(where,(-2.001,2.096,2.151),66,117,avenue.avenue_grade,(.91,.123),.581,1.05,0,start=-8,end=129)
    for i in range(12):
        p=v(r.uniform(-2.14,1.07),r.uniform(12.55,24.9),r.uniform(5.61,9.45))
        weather.drifting(where,p,r.randrange(84,206),2381+i,avenue.avenue_grade,(.156,.225),r.uniform(.583,.878),start=54,end=242)
    # One blossom drifts into the tilt and lands on the matched step.
    for a,b,y,z in [(144,228,15.57,dorm.grade(15.57,True)),(223,282,45.784,dorm.grade(45.784,True))]:
        # The petal is an actual thin surface. The two arcs meet in camera space
        # as the camera advances across the unseen part of the staircase.
        part=1 if a==144 else 2
        ob=put(weather.loose(2,0),'石阶 / 风从拱廊穿过',where,scale=1.34)
        ob.rotation_mode='QUATERNION'
        for f in range(196,250):
            u=f-F1
            p,t,ln,_,_,_,_=camera_keys(part,f)
            q=(t-p).to_track_quat('-Z','Y')
            d=.875-.0189*u+.072*sin(.28*u)
            x=.004+.0184*u+.042*sin(.139*u)
            z=-.002-.0146*u+.029*sin(.265*u-1.18)
            co=p+q@v(x,z,-d)
            channel(ob,'location',f,co)
            channel(ob,'rotation_quaternion',f,q@Q(Z,.256+.16*u)@Q(X,.801*sin(.195*u))@Q(Y,-.416+.116*u))
        linear(ob)
        for f in [195,196,249,250]:channel(ob,'hide_render',f,f in (195,250))
    lamp=cine.light('廊外 / 石栏反光','AREA',(.859,44.742,15.262),'ffe0c0',29.,.766,look=(.49,45.64,13.647))
    for f,w in ((210,0),(219,23.65),(230,23.65),(245,0)):channel(lamp.data,'energy',f,w)
    for y,z,f,seed in [(14.774,4.858,191,673),(14.961,4.121,211,525),(15.131,3.887,219,134),(45.81,14.188,243,334)]:
        weather.drifting(where,(-.289,y,z),f,seed,avenue.avenue_grade,(.674,.16),.56,1.058,0,start=f-44,end=f+66)
    for i in range(14):
        p=v(r.uniform(-3.65,1.62),r.uniform(52.91,64.72),r.uniform(18.161,24.997))
        weather.drifting(where,p,r.randrange(269,366),3873+i,lambda x,y:15.675 if y<56.32 else 17.795,(1.127,.13),r.uniform(.392,.711),start=166)
    for i,(p,f) in enumerate([((-.813,49.034,18.325),286),((-.198,50.29,18.688),305),((.273,51.448,17.925),323),((-.081,51.131,17.872),341)]):
        weather.drifting(where,p,f,876+i,avenue.avenue_grade,(.897+.225*i,.149),.49+i*.032,1.121,0,start=205)
    for x,y,z,f,seed in [(-.561,48.265,17.439,276,842),(-.104,48.968,17.78,291,243),(-.106,50.477,17.82,311,773),(.014,50.597,17.573,327,336),(.156,50.983,17.458,339,244)]:
        weather.drifting(where,(x,y,z),f,seed,avenue.avenue_grade,(.961,.149),.59,1.229,0,start=f-65,end=f+55)
    for j in range(7):weather.drop(where,(r.uniform(-2.258,2.368),11.74,11.463),r.randint(26,112),j,9.32,.00262)
def students(where,quality=1):
    r=random.Random(29)
    stairs=actors.stair_path()
    for i,(x,y,phase,period) in enumerate([(-.704,14.974,.776,14.647),(.717,13.918,.244,14.992)]):
        a=actors.Player(i,where,(x,0,0),pi,0 if quality==1 else 1)
        kit.style(a)
        n=min(range(len(stairs.path)),key=lambda j:abs(stairs.target(j)[0]-y))
        def look(f,who=i):
            if who==0:
                # A quick sideways acknowledgement, then the light above the landing.
                return (-.069-.261*bell(f-118,14.554)+.098*bell(f-158,15.),
                        .116-.316*smooth((f-112)/32)+.144*smooth((f-166)/21))
            return (.033+.226*bell(f-148,17.212)-.092*smooth((f-171)/32),
                    .103+.077*bell(f-123,16.)-.281*smooth((f-153)/26))
        a.animate('stairs',period=period,start=1,end=361,phase=n+phase-92/period,path=stairs,
                  gesture='adjust' if i==1 else '',look=look,rate=1)
    # Walk the other way from the terrace. This figure remains on the steps
    # after the tilt so the camera comes out above her, never through her.
    down=actors.stair_path(51.6,25.1,True)
    n=min(range(len(down.path)),key=lambda j:abs(down.target(j)[0]+43.21))
    a=actors.Player(6,where,(.641,0,0),0,1);kit.style(a)
    a.animate('stairs',path=down,period=14.73,phase=n+.56-153/14.73,look=(.075,.138),rate=1)
    # Same coat and canvas pack frame both sides of the cut. The two performances do not
    # overlap in screen space. The crossing continues on the far side of the lens.
    for i in [0,1]:
        p,_,_,_,_,_,_=camera_keys(i,F0)
        y=p.y+.352;z=0 if i==0 else 2.145
        po=v(p.x-.027,y,z)
        from dataclasses import replace
        a=actors.Player(replace(actors.CAST[1],name='斌',stature=1.854,jacket='142538',style=.92,pack='2a2924',haircut='short04'),where,po,-pi*.5,1)
        kit.style(a)
        a.animate(period=11.77,phase=.476+(1-F0)/11.77,start=1,end=364,stride=.646,look=.09)
        for ob in a.ob.children:
            channel(ob,'hide_render',F0-1,bool(i))
            channel(ob,'hide_render',F0,not i)
    for i,(spec,x,y,angle,move) in enumerate([(2,-9.06,2.03,1.931,'stand'),(8,6.2,2.19,-3.06,'stand'),(5,-9.6,7.45,-pi*.5,'walk')]):
        a=actors.Player(spec,where,(x,y,1.322 if i==2 else avenue.road_z(x)),angle,2);kit.style(a)
        a.animate(move,period=14.59,phase=-.6,gesture='camera' if i<2 else '',look=(0,-.086),rate=4)
    for i,(spec,x,y,s) in enumerate([(3,2.764,53.08,1),(10,-3.866,54.74,-1),(11,-4.57,64.279,1),(2,-12.668,66.618,-1)]):
        po=v(x,y,15.675 if y<56 else 17.799)
        a=actors.Player(spec,where,po,s*pi*.5,1 if i<2 else 2);kit.style(a)
        a.animate('walk',period=13.81+.59*i,phase=.236-(277+2.47*(i==1)-1.65*(i==0))/(13.81+.59*i),stride=.578,look=.091*s,rate=3)
def build(args):
    s=bpy.context.scene;s.frame_start=1;s.frame_end=LENGTH
    s['shot']='S18 · 樱花大道至樱顶';s['narrative']='过路枝 · 百步梯 · 樱顶见天'
    cine.sky('spring',az=-57.3,alt=32.9,sun=3.851,fill=1.43,ex=.84)
    avenue.construct(1,'spring',True,57,True)
    import oldlib
    cine.light('台口 / 云隙光','AREA',(1.95,53.41,26.49),'fff0d8',1359,6.13,look=(1.144,66.92,22.823))
    oldlib.foyer(layer('校史馆 / 门厅'))
    cherry_crossing(layer('近景 / 七分开'))
    students(layer('演员 / 赶课与驻足'))
    events(layer('气息 / 落英 · 雨滴'))
    cams=cameras()
    s.render.filepath='//../frames/1080/S18/'
    cine.set_quality(1920,28,True)
    save(ROOT/'shots'/'S18.blend')
    if args[0]!='pilot':return
    folder=ROOT/'review'/(args[1] if len(args)>1 else 'pass_01')
    test=list(map(int,args[2].split(','))) if len(args)>2 else [1,12,25,42,62,78,87,91,93,94,95,96,97,99,104,113,137,159,178,190,204,216,223,225,226,233,245,254,266,278,289,303,322,341,360]
    for f in test:
        cine.render(folder/f'{f:03d}.png',f,1024,11,False)
        print('SHOT',f,s.camera.name,flush=True)
