"""Eight-rib clear umbrella, folded with a sliding runner. Dimensions in m.
All controls baked to keys. The canopy deforms independently of the shaft."""
from geo import *
from dataclasses import replace
import actors,students,kit,avenue,weather,water,mats,cine
from unit import roll
from functools import lru_cache
H=.708
HEAD=.244
BRACE=.269
LENGTH=.592
NR=8
def shut(f):
    t=clamp((f-15)/23.)
    return .053*smooth((f-12)/9)+.947*(.215*t+.785*smooth(t))
def mechanics(f):
    # Law of cosines on the inner rib, stretcher and shaft.
    u=shut(f)
    diff=mix(.148,HEAD+BRACE-.00071,u)
    c=clamp((HEAD*HEAD-BRACE*BRACE+diff*diff)/(2.*HEAD*diff),-.99,.99999)
    return H-diff,acos(c)
def grip(f):
    a=smooth((f-4)/13);b=smooth((f-17)/20);c=smooth((f-33)/14)
    beat=bell(f-51,3.57)-.61*bell(f-56,3.45)+.58*bell(f-61,3.721)
    sweep=bell(f-26,7.621)
    angle=-.012+.226*a+.287*b+.322*sweep+.865*c+.263*beat+.194*smooth((f-62)/13)
    tilt=-.034-.053*a+.12*b+.134*c+.079*beat
    p=v(-.039+.015*cos(f*.201)+.035*b+.071*c,-.267-.043*a-.087*b+.054*c-.015*beat-.039*sweep,
        1.177-.037*a-.049*b-.068*c-.061*beat+.087*sweep-.061*smooth((f-59)/15))
    q=Q(Y,tilt)@Q(X,angle)
    return p,q
def film():
    m,n=mats.make('雨伞 / 薄膜','bcdae7')
    pos=n.coord()
    f=n.noise(pos,64,3,.598,.411)
    bump=n.bump(f,.000572,.423)
    fr=n.n('Fresnel');fr.inputs[0].default_value=1.467
    n.wire(bump,fr.inputs['Normal'])
    tr=n.shader('BsdfTransparent',Color='f3f9fc')
    spec=n.shader('BsdfAnisotropic',Color='eaf3fc',Roughness=n.ramp(f,.19,.8,.058,.172),Normal=bump)
    plast=n.blend(n.pbr('c4dbe3',.216,nrm=bump),spec,.816)
    n.output(n.blend(tr,plast,n.ramp(fr.outputs[0],.029,.918,.118,.817)))
    return m
class Dome:
    def __init__(self,frame):
        self.f=frame;self.u=shut(frame)
        self.collar,self.angle=mechanics(frame)
        self.s=sin(self.angle);self.c=cos(self.angle)
        self.turn=-.097+.136*self.u+.127*smooth((frame-40)/13)
    @lru_cache(maxsize=32768)
    def centre(self,t):
        s=t*LENGTH
        # A straight upper member and a progressively bending flexible tip.
        a=self.angle
        sag=(.812+.045*sin(self.f*.198)*self.u)*(1.-self.u**1.726)+.016
        end=max(0.,s-HEAD)
        b=sag/(LENGTH-HEAD)
        r=.012+self.s*min(s,HEAD)+(cos(a-b*end)-cos(a))/b
        z=H-self.c*min(s,HEAD)-(sin(a)-sin(a-b*end))/b
        return r,z
    def rib(self,i,t):
        r,z=self.centre(t)
        return polar(tau*i/NR+self.turn,r,z)
    def panel(self,i,t,w):
        r,z=self.centre(t)
        a=(i+w)*tau/NR+self.turn
        co=sin(pi*w)
        aw=(w-.5)*tau/NR
        # Panel rows run between adjacent ribs. In closure loose film gathers
        # in two folds and wraps part way around the shaft.
        p=mix(self.rib(i,t),self.rib(i+1,t),w)
        ripple=sin(24.36*w+3*t+i)*.00196*co*sin(t*6.17)
        slack=((.0105*co+.0031)*self.s*t+.0013*co+ripple)*(1.-self.u)
        crease=(.486-.442*cos(w*pi*4)+.202*co)*co**.385
        lift=(.0202*co+.102*crease)*t*self.u**2.166
        dz=.00168-slack+.0124*co*self.u*t+.013*self.u*t*sin(w*6.28+i)*co
        bow=.0083*t*self.s*co
        dr=bow+lift
        return p+polar(a+.53*self.u*co,dr,dz)
def canopy(f,cover,white,bead):
    a=Dome(f)
    g=Mesh()
    t=np.linspace(.001,1.,23)
    ww=np.linspace(0,1,25)
    for i in range(NR):
        rows=[[a.panel(i,j,w) for w in ww] for j in t]
        g.grid(cover,rows,False,True,True)
        g.tube(white,rows[-1],.00266,7)
        rib=[a.rib(i,j) for j in t]
        g.tube('iron',rib,.00191,7)
        g.tube(white,[row[0]+Z*.00061 for row in rows],.0014,6)
        start=polar(tau*i/NR+a.turn,.012,a.collar)
        end=a.rib(i,HEAD/LENGTH)
        g.cylinder('steel',start,end,.00253,7)
        g.ball('iron',end,.00521,8,5)
        g.tube(white,[rib[-2],rib[-1]+(rib[-1]-rib[-2]).normalized()*.0091],.00439,9)
        g.ball(white,rib[-1],.00425,8,5)
    for h,r,mat in [(-.011,.017,white),(-.038,.0132,white),(-.059,.014,'steel'),(-.085,.0135,white)]:
        g.cylinder(mat,Z*(a.collar+h),Z*(a.collar+h+.033),r,16)
    g.ball('steel',v(.0,.012,a.collar-.055),(.005,.004,.0132),8,5)
    r=random.Random(1469)
    for i in range(439):
        j=r.randrange(NR)
        t=1.-r.random()**1.633*.941
        w=r.random()
        p=a.panel(j,t,w)
        radius=r.uniform(.0007,.00241)*(1.14 if t>.96 else .89)
        g.ball(bead,p,(radius,radius*.956,radius*1.26),6,3)
    return g
def build(where,root):
    m=film();white=mats.plain('伞沿 / 暖白','ced9d8',.316,.022,**{'Coat Weight':.3})
    bead=water.surface('伞面上的水珠','f3fafc',.039,.17)
    g=Mesh();g.cylinder('steel',Z*(-.022),Z*(H+.033),.0068,22)
    g.cylinder(white,Z*(H-.019),Z*(H+.013),.0187,18)
    g.cylinder(white,Z*(H+.009),Z*(H+.062),.0089,16,.0063)
    g.ball(white,Z*(H+.062),.00631,12,7)
    handle=[v(0,.0,.063),v(0,0,-.081)]
    handle.extend(v(0,.048-.048*cos(a),-.081-.048*sin(a)) for a in np.linspace(.049,pi,26))
    handle.append(v(0,.0961,-.057))
    g.tube(white,handle,.0124,16);g.ball(white,handle[-1],.01252,14,8)
    g.cylinder('brass',Z*.06,Z*.071,.01261,18)
    g.done('伞头 / J 型握把',where,parent=root)
    schedule=[-4,1,6,11,14,16,18,20,22,24,26,28,30,32,34,35,36,37,38,40,43,46,49,52,55,60,66,72,78]
    ob=canopy(-4,m,white,bead).done('八骨 / 流水的伞面',where,parent=root)
    ob.shape_key_add(name='张伞',from_mix=False)
    for i,f in enumerate(schedule[1:],start=1):
        g=canopy(f,m,white,bead)
        co=np.array(g.verts,np.float32)
        key=ob.shape_key_add(name=f'收伞 {f:02d}',from_mix=False)
        assert len(co)==len(key.data)
        key.data.foreach_set('co',co.ravel())
        channel(key,'value',schedule[i-1],0.)
        channel(key,'value',f,1.)
        if f!=schedule[-1]:channel(key,'value',schedule[i+1],0.)
    linear(ob.data.shape_keys)
    Dome.centre.cache_clear()
    return bead


def pose_grip(rig,f):
    res={'grip':.661}
    lean=smooth((f-32)/18)
    pulse=bell(f-51,4.)+.38*bell(f-61,3.7)
    res['balance']=(v(.009*lean,-.008*lean-.012*pulse,-.017*lean-.013*pulse),.113*lean+.057*pulse,.082*lean+.29*bell(f-24,8.5))
    res['pole.R']=v(-.386,-.138,-1.391)
    rest=rig.rest
    p,q=grip(f)
    for sign,sd in [(1,'.L'),(-1,'.R')]:
        def j(k):return rest[k+sd][0]
        kn=j('finger3-1')-j('palm')
        pole=j('finger2-1')-j('finger5-1')
        if sign>0:
            # The left fingers stay wrapped around the moulded handle.
            centre=p;open_=.0
            palm=q@rotz(-.519-.426*smooth((f-31)/18))
        else:
            # Pinch the runner, slide it down, clear the fold and drop the right arm.
            engage=smooth((f-1)/8.8)
            release=smooth((f-31)/9.2)
            fall=smooth((f-36)/23.)
            collar=mechanics(f)[0]
            centre=p+q@v(0,0,collar-.073-.018*bell(f-23,6.7)-.262*(1.-engage))
            local=q@rotz(.331)
            centre+=local@v(-.077,.001,-.027)*(1.-engage)
            centre+=local@v(-.092,0,0)*smooth((f-31)/6.3)
            centre+=v(-.068,.082,-.117)*smooth((f-34)/7.)
            centre+=local@v(-.011,0,-.036)*smooth((f-32)/3.96)*(1-smooth((f-36)/5.48))
            centre=mix(centre,v(-.313,-.136+.049*sin(f*.107),.846),fall)
            open_=.891*(1.-smooth((f-6.)/5.))+.906*smooth((f-28.)/6.)-.413*fall
            palm=q@rotz(.331)
            palm=palm.slerp(Q(X,1.378)@rotz(-.027),fall)
        qc=palm@actors.align(kn,v(-.235*sign,-.986,.16),pole,Z)
        offset=palm@v(sign*.03095,-.0223,.0031) if sign>0 else palm@v(-.03145,-.02435,.0031)
        wrist=centre+offset-qc@kn
        res[sd]=wrist;dirs={}
        for i in range(2,6):
            k=(3.32-i)*.047
            x0,y0,x1,y1,x2,y2={
                2:(-.924,-.381,-.94,.34,-.30,.95),
                3:(-.983,-.173,-.926,.372,.089,.996),
                4:(-.978,-.218,-.93,.34,-.29,.96),
                5:(-.745,-.679,-.993,.109,-.893,.451)}[i]
            motion=[(x0,y0,k-.139),(x1,y1,k-.029),(x2,y2,k+.059)]
            spread=[(-.435,-.986,k-.29),(-.508,-.603,k-.261),(-.634,-.227,k-.12)]
            dirs[i]=[palm@mix(v(x*sign,y,h),v(a*sign,b,z),open_) for (x,y,h),(a,b,z) in zip(motion,spread)]
        thumb=[(.81,.081,.562),(.798,-.496,.347),(.465,-.834,.305)]
        if sign<0:thumb=[(.81,.156,.562),(.798,-.412,.347),(.448,-.82,.3)]
        dirs[1]=[palm@mix(v(-x*sign,y,h),v(-a*sign,b,z),open_) for (x,y,h),(a,b,z) in zip(thumb,[(.67,.37,.461),(.923,.012,.215),(.896,-.119,-.219)])]
        res['hand'+sd]=(qc,dirs)
    return res
def flicks(where,bead,where_at,angle):
    r=random.Random(49216)
    g=Mesh();g.ball(bead,v(),1.,8,5)
    data=g.mesh('雨珠 · 表面张力')
    sign=rotz(angle)
    events=[(r.uniform(14.,25.),.17) for i in range(8)]+[(r.uniform(29.,38.4),.633) for i in range(69)]+[(r.uniform(45.7,51.5),1.18) for i in range(83)]+[(r.uniform(55.6,61.2),.57) for i in range(42)]
    for i,(hit,force) in enumerate(events):
        rib=r.randrange(NR);t=1. if i%2 else r.uniform(.3,1.);w=r.uniform(.04,.968)
        def loc(f):
            p,q=grip(f)
            pt=p+q@Dome(f).panel(rib,t,w)
            return where_at(*pt)
        p0=loc(hit)
        dv=(loc(hit)-loc(hit-1.61))*(24./1.61)
        if dv.length>2.2:dv.normalize();dv*=2.2
        free=polar(r.uniform(0,tau),r.uniform(.279,1.286)*force,r.uniform(-.4,.518)*force)
        vel=dv*.849+free
        rad=r.uniform(.00113,.00304)*(1.3 if i%17==1 else 1)
        obj=put(data,'从伞沿滑下来',where)
        obj.rotation_mode='QUATERNION'
        first=floor(hit);last=ceil(hit+22)
        channel(obj,'scale',first-2,(.000001,)*3)
        channel(obj,'location',first-2,loc(first-2))
        for f in range(first-1,last):
            dt=(f-hit)/24
            if dt<=0:p=loc(f)
            else:
                t0=(1.-exp(-1.244*dt))/1.244
                p=p0+vel*t0-Z*(9.81/1.244)*(dt-t0)
            floor_z=avenue.avenue_grade(p.x,p.y)
            channel(obj,'location',f,p)
            if p.z<=floor_z:
                channel(obj,'scale',f,(.000001,)*3)
                break
            channel(obj,'scale',f,(rad,rad,rad*(1.111+.196*sin(f*1.933+i))))
            channel(obj,'rotation_quaternion',f,basis(vel-Z*(dt*9.81)))
        linear(obj)
def take(c):
    import hill
    where=hill.setup_avenue(c,37,full=False)
    base=avenue.street(-6.277,1.402)
    yaw=1.288
    rot=rotz(yaw)
    at=lambda x,y,z:base+rot@v(x,y,z)
    world=layer('樱花大道 / 雨停了')
    owner=replace(actors.CAST[0],name='汀',stature=1.674,jacket='f4e3c8',pack='517174',fingers=True)
    a=actors.Player(owner,world,base,yaw,0)
    kit.style(a)
    on_hair(a,world)
    shaft=empty('雨停了 / 伞',world)
    bead=build(world,shaft)
    a.attach('chest',shaft,motion=lambda f,*args:grip(f))
    a.animate('stand',gesture='umbrella',rate=1,custom=lambda f:pose_grip(a,f),
        look=lambda f:(-.135+.111*sin(f*.064),-.018-.158*bell(f-13,8)+.31*smooth((f-19)/24)+.213*bell(f-53,14)))
    # Respect the arm's reach. Report contact error independently of the input wrist controls.
    for sd in ('.L','.R'):
        errors=[(round((a.history[f]['palm'+sd][0]-pose_grip(a,f)[sd]).length*1000,3),f) for f in range(1,c.frames+1)]
        print('腕部残差 mm',sd,sorted(errors)[-4:])
    kit.fit_shoulders(a,3)
    wrap_grip(a,shaft,world)
    flicks(world,catchlight(),at,yaw)
    bpy.context.scene.render.motion_blur_shutter=.307
    # Three students in the other lane, small enough to remain background motion.
    for i,(j,x,y,dx) in enumerate([(3,-11.13,2.86,3.511),(12,-3.464,2.34,3.324),(11,2.156,7.86,-3.64)]):
        aa=avenue.street(x,y) if y<4 else v(x,y,1.321)
        students.passing(where,j,aa,aa+v(dx,.013,0),phase=.837*i,ground=avenue.paving if y<4 else None,period=13.136+.413*i,lod=1)
    for j,(x,y,z,h) in enumerate([(-.313,-1.027,1.821,12),(-.589,-.986,1.379,33),(.268,-.776,2.034,13),(.422,-.183,1.686,44),(-.473,-1.194,1.095,60)]):
        weather.drifting(where,at(x,y,z),h,718+j,avenue.avenue_grade,(.453,-.21),.516,.921,0)
    cine.light('雨伞 / 天光','AREA',at(1.28,-1.32,2.638),'ffedcc',114.,.813,look=at(.0,-.31,1.38))
    def path(f,u):
        a=smooth((f-5)/18)
        b=smooth((f-17)/26)
        e=smooth((f-34)/24)
        start=at(-3.403+.502*u,1.119-.171*u,1.39-.258*b-.138*e)
        aim=at(-.054,-.246-.071*a-.074*b-.188*e,1.511+.026*a-.183*b-.348*e)
        focus=at(-.13,-.336-.053*b-.292*e,1.365-.227*b-.088*e)
        return start,aim,focus,63.25+.36*u,.127*cos(2.58*u)
    roll(c.slug,62,2.138,path,rate=1)

def on_hair(a,where):
    from mathutils.bvhtree import BVHTree
    raw=next(ob.data for ob in a.ob.children if ob.name.endswith('/ '+a.spec.haircut))
    tree=BVHTree.FromPolygons([w.co for w in raw.vertices],[p.vertices[:] for p in raw.polygons])
    fixed=a.rest['head'][0]
    h=Mesh();r=random.Random(12)
    # Fine short glints over the head mesh follow the direction of the tied ponytail.
    for j in range(228):
        x0=r.uniform(-.076,.065);y0=r.uniform(-.139,-.012)
        row=[];rr=[];raise_=r.uniform(.00045,.00465) if j%7 else r.uniform(.003,.0124)
        for t in np.linspace(0.,1.,15):
            y=mix(y0,.089,t)
            x=x0*(1.-.875*t**2)+.004*sin(t*pi*2+12*x0)
            p,n,k,d=tree.ray_cast(v(x,y,1.79),-Z)
            if p is None or p.z<1.563:continue
            row.append(p-fixed+Z*(sin(pi*t)*raise_-.00042))
            rr.append((.00011+.00018*(j%7!=0))*(.56+.44*sin(pi*t)))
        if len(row)>3:h.tube(r.choice(['#201816','#302426','#342420','#191415','#443325']),row,rr,4,caps=False)
    a.attach('head',h.done('晨光 / 碎发',where))
    hit,n,_,_=tree.ray_cast(v(-.062,-.036,1.86),-Z)
    assert hit is not None
    if n.z<0:n=-n
    v0=hit-fixed+n*.00078
    rq=basis(n,1.259)
    floret=put(weather.loose(4,0),'一瓣落在头发上',where,scale=1.226)
    def settle(f,t,h,p,q,pose):
        k=max(0.,(31.-f)/24.)
        offset=v(-.238*k+.037*sin(14*k),.574*k-.033*sin(18*k),.637*k+.041*sin(8*k)**2)
        return p+offset,q@Q(Y,1.471*sin(k*10.61))@Q(X,1.96*sin(4.182*k))@rotz(-3.27*k)
    a.attach('head',floret,v0,rq,settle)
def catchlight():
    m,n=mats.make('伞沿 / 水滴中的阳光','d0e4ee')
    spec=n.pbr('f8fcff',.026,0,**{'Transmission Weight':.944,'IOR':1.3333})
    d=n.n('VectorMath',operation='DOT_PRODUCT')
    n.connect(d,{0:n.n('NewGeometry').outputs['Normal'],1:(-.109,-.932,.346)})
    w=n.ramp(d.outputs[1],.832,.987)
    glint=n.shader('Emission',Color='fff7e9',Strength=5.714)
    tr=n.shader('BsdfTransparent',Color='e9f7ff')
    n.output(n.blend(n.blend(spec,glint,w),tr,n.n('LightPath').outputs['Is Shadow Ray']))
    return m

def wrap_grip(a,shaft,where):
    # A capped smooth sleeve separates the finger pads from solid metal.
    def skin(f):
        z0=mechanics(f)[0]
        rings=[(.0124,-.087),(.0124,.06),(.0127,.071),(.0068,.073),(.0068,z0-.091),
            (.0139,z0-.085),(.0143,z0-.076),(.0142,z0-.022),(.0172,z0-.013),
            (.0172,z0+.019),(.00682,z0+.023),(.0068,H+.028)]
        return [[polar(j*tau/24,r,z) for j in range(24)] for r,z in rings]
    g=Mesh();g.grid('iron',skin(1),True,True,caps=True)
    coll=g.done('解算 / 手掌与滑套的接触面',where,parent=shaft)
    coll.hide_render=True
    coll.display_type='WIRE'
    coll.shape_key_add(name='张',from_mix=False)
    key=coll.shape_key_add(name='合',from_mix=False)
    key.data.foreach_set('co',np.asarray(skin(44),np.float32).ravel())
    for f in range(8,43):channel(key,'value',f,shut(f))
    linear(coll.data.shape_keys)
    body=next(o for o in a.ob.children if o.name.endswith('/ female'))
    fit_grip(body,coll)

def fit_grip(body,coll):
    # Restrict contact to the fingers, and to the local surface of the grip.
    # The concave runner lip otherwise catches remote vertices after release.
    hand={g.index for g in body.vertex_groups if g.name.startswith(('palm.', 'finger'))}
    ids=[p.index for p in body.data.vertices if any(t.group in hand and t.weight>.001 for t in p.groups)]
    if not ids:raise RuntimeError('No hand weights for umbrella contact')
    pads=body.vertex_groups.new(name='指腹 / 滑套附近')
    pads.add(ids,1.,'REPLACE')
    weight=body.modifiers.new('握伞 / 只接触伞柄附近','VERTEX_WEIGHT_PROXIMITY')
    weight.vertex_group=pads.name
    weight.target=coll;weight.proximity_mode='GEOMETRY';weight.proximity_geometry={'FACE'}
    weight.min_dist=.0195;weight.max_dist=.0124;weight.falloff_type='SMOOTH'
    mod=body.modifiers.new('指腹与握把','SHRINKWRAP')
    mod.vertex_group=pads.name
    mod.wrap_method='NEAREST_SURFACEPOINT';mod.wrap_mode='OUTSIDE'
    mod.target=coll;mod.offset=.00102
