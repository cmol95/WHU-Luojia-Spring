"""S41. The knock on the kerb. Body and liquid are separately editable.
The small lathe drawings are in millimetres. The actual meshes are in metres."""
from hallstone import *
import unit,cine,actors,runners,runway
from dataclasses import replace
from math import hypot
xs=runway.xyz
TH=AZ+runway.QA.to_euler().z
BX,BY,BZ=-10.543,36.284,.01803
HIT=19.
R=31.92
FILL=131.2
def base(r,a):
    # Five lobes. Concave injection gate at the centre of the base.
    return .031+max(0,1-r/22.)**1.36*9.81+(1.-cos(5*a))*.5*3.9*bell(r-23.5,11)
def wall():
    p=[(30.231,11.),(31.302,12.04),(31.82,13.55),(31.966,15.431)]
    for z in [18.32,26.13,33.94,41.75,49.56,57.37,103.917,111.727,119.537,143.27,151.08]:
        p.extend([(R,z-2.016),(31.75,z-1.163),(30.445,z-.384),(30.359,z+.08),(30.545,z+.583),(31.724,z+1.319),(R,z+2.128)])
    p.extend([(R,154.),(31.81,155.98),(31.583,157.7),(30.944,160.72),(29.6,163.487),(27.36,166.69),(24.14,170.794),(20.481,174.381),(16.681,177.822),(14.058,180.577),(13.129,182.45),(12.945,183.82),
        (12.99,185.63),(15.632,186.001),(15.981,186.301),(15.98,187.12),(15.681,187.446),(12.811,187.641),(12.802,198.449)])
    return p
def radius(z):
    profile=wall()
    for (a,h),(b,t) in zip(profile,profile[1:]):
        if h<=z<=t:return mix(a,b,(z-h)/(t-h))
    return profile[0][0]
def dielectric(name,ior,tint,rough,passthrough):
    m,n=mats.make(name,tint)
    lp=n.n('LightPath')
    signal=n.noise(n.coord(),211.,3,.57)
    surf=n.pbr(tint,rough,nrm=n.bump(signal,.000051 if ior>1.4 else .0000021,.32),
          **{'Transmission Weight':1.,'IOR':ior,'Coat Weight':.051})
    trans=n.shader('BsdfTransparent',Color='fcffff')
    k=n.math('MAXIMUM',passthrough,n.mul(lp.outputs['Is Shadow Ray'],.904))
    n.output(n.blend(surf,trans,k))
    return m
def leg(r,z,a):return polar(a,r*.001,z*.001)
def rows(inner=False,N=160):
    out=[]
    for r in [1.2,5.1,11.,16.,19.,21.,22.13,23.21,24.833,26.19,27.52,28.67,29.664]:
        def height(a):
            k=clamp((r-23.831)/5.9)
            return base(r,a)+7.38*k*k+(1.-cos(5*a))*.714*k+(.631 if inner else 0)
        out.append([leg(r,height(a),a) for a in np.arange(N)*tau/N])
    for r,z in wall():
        out.append([leg(r-(.254 if inner else 0),z,a)for a in np.arange(N)*tau/N])
    return out
def liquid(where,dad,mat):
    # Full liquid volume with a rounded meniscus. Top rings form a basis
    # for two damped slosh modes plus one capillary wave.
    g=Mesh();N=128
    pp=rows(True,N)
    layers=[[v0*.996+Z*(.004*v0.z+.00015) for v0 in row]for row in pp if row[0].z<.124]
    for r,z in [(31.527,125.1),(31.541,FILL-2.44),(31.526,FILL+.793),(31.39,FILL+.581),(31.08,FILL+.227),(30.52,FILL+.08)]:
        layers.append([leg(r,z,a) for a in np.arange(N)*tau/N])
    for r in np.linspace(29.66,.235,44):layers.append([leg(r,FILL,a) for a in np.arange(N)*tau/N])
    g.grid(mat,layers,True,True,caps=True)
    obj=g.done('瓶中水 / 弯月面和晃动',where,parent=dad)
    obj.shape_key_add(name='静水')
    x,y,w=[obj.shape_key_add(name=k) for k in ['横波','纵波','反冲']]
    for k in [x,y,w]:k.slider_min=-1.62;k.slider_max=1.62
    for j,coord in enumerate(g.verts):
        a,b,z=coord
        if z<.124:continue
        r=hypot(a,b)/.03154
        h=smooth((z-.124)/.007)
        # Diminish the gradient evening out at the walls.
        x.data[j].co.z+=.185*a*(1.43-.43*r*r)*h
        y.data[j].co.z+=.188*b*(1.43-.43*r*r)*h
        w.data[j].co.z+=.002419*cos(1.121*pi*r+.57)*h
    for f in range(-4,66):
        t=(f-HIT)/24
        # 3.76 Hz lateral mode for water in a cylinder of this radius.
        x.value=.66*sin(11.231*t+.871) if t<=0 else (.505*sin(23.68*t+1.667)+.488*sin(22.99*t))*exp(-2.837*t)
        y.value=.481*sin(12.19*t-.614) if t<=0 else .746*sin(22.84*t-.379)*exp(-3.128*t)
        w.value=.113*sin(23.777*t) if t<=0 else 1.12*sin(37.7*t)*exp(-4.07*t)
        for k in [x,y,w]:k.keyframe_insert(data_path='value',frame=f)
    linear(obj.data.shape_keys)
def shell(where,dad):
    g=Mesh()
    pet=dielectric('水瓶 / 吹塑 PET',1.547,'f6fcfd',.052,.391)
    aqua=dielectric('水 / 饮用水',1.333,'f3fdff',.027,.014)
    wet=dielectric('水 / 凝露',1.333,'f9feff',.038,.093)
    g.grid(pet,rows()+list(reversed(rows(True))),True,True,caps=True)
    g.done('水瓶 / 五瓣底、束腰和瓶口',where,parent=dad)
    liquid(where,dad,aqua)
    cap=('287caa',.345);ring=('79b6be',.31);white=('eef5e6',.428)
    g=Mesh()
    g.lathe(ring,ORIGIN,[(.01431,.18821),(.01467,.188614),(.014808,.190114),(.014683,.191221)],120)
    g.lathe(cap,ORIGIN,[(.014863,.19162),(.01512,.192113),(.015081,.201924),(.01497,.202721),(.014753,.203163),(.014118,.203591),(.012763,.203739),(.012633,.203572),(.012335,.203341),(.01182,.203318),(.009422,.203361)],160)
    for i in range(106):
        a=i*tau/106
        g.cylinder(cap,polar(a,.015044,.192074),polar(a,.015044,.202589),.000269,7)
        if i%2:g.cylinder(ring,polar(a,.014572,.191062),polar(a,.014572,.191848),.000281,6)
    g.ring(white,v(z=.192837),Z,.015181,.000206,144,6)
    g.ring(cap,v(z=.203399),Z,.010388,.000146,122,7)
    g.ball(cap,v(z=.203349),(.001397,.001397,.000137),21,8)
    g.done('旋盖 / 防盗环与纵向滚花',where,parent=dad)
    r=random.Random(8401);g=Mesh()
    keep=[]
    for i in range(137):
        a=r.uniform(-pi,pi);z=r.uniform(13.653,158.2);size=.197+r.random()**4*.934
        if 58.63<z<103.0 or abs(radius(z-size)-radius(z+size))>.811:continue
        if any(abs(z-zz)<(size+d)*1.21 and abs(32.*(a-aa))<size+d for aa,zz,d in keep):continue
        keep.append((a,z,size))
        p=leg(radius(z)+size*.067,z,a)
        g.ball(wet,p,(.000691*size,.000922*size,.001123*size),14,9,rotz(a))
        if size>.824:
            g.ball(wet,leg(radius(z+1.375*size),z+1.375*size,a),(.000149,.000254,.000317),9,6,rotz(a))
    for i in range(53):
        a=r.uniform(-pi,pi);z=r.uniform(11.,120.)
        sz=r.uniform(.000082,.00051)
        g.ball(pet,leg(radius(z)-.442-sz*800,z,a),sz,9,6)
    g.done('凝露与附壁气泡',where,parent=dad)
def label(where,dad):
    # Original, unbranded landscape on a translucent cotton-white sleeve.
    g=Mesh()
    blue=('236178',.391);cream=('eeefdf',.456)
    teal=('508c91',.437);pale=('a5c6c2',.423)
    ang=-.36
    def at(t,z,r):return leg(r,z,-pi/2+t+ang)
    def strip(k,r,lo,hi,a=-pi,b=pi,N=228):
        g.grid(k,[[at(t,u(t) if callable(u) else u,r) for t in np.linspace(a,b,N)] for u in (lo,hi)],False,True)
    strip(cream,32.001,61.2,100.24)
    strip(teal,32.023,61.24,62.1);strip(blue,32.024,99.61,100.23)
    strip(pale,32.038,64.11,lambda t:76.43+3.5*sin(7*t)+1.25*cos(15*t)+1.031*sin(26*t+.742)+2.72*cos(3*t))
    strip(teal,32.072,64.11,lambda t:71.47+4.1*sin(6*t+.5)+1.351*cos(17*t-.81)+2.191*sin(3*t))
    strip(blue,32.104,64.11,lambda t:68.86+1.73*cos(8*t)+2.22*sin(4*t+.3)+1.371*cos(17*t-1.433))
    r=random.Random(3516)
    for i in range(47):
        a=r.uniform(-pi,pi-.35);z=r.uniform(64.14,67.63)
        strip(cream,32.132,z,z+r.uniform(.061,.222),a,a+r.uniform(.067,.361),9)
    for i in range(32):
        a=-1.887+.0171*i
        strip(blue,32.101,84.1,95.043,a,a+r.uniform(.004,.013),3)
    for i in range(9):
        u=1.078+r.random()*.04;z=79.75+i*2.035
        for j in range(r.randint(7,10)):
            a=u+.091*j
            strip(blue,32.117,z,z+.38,a,a+r.uniform(.021,.071),3)
    g.done('瓶贴 / 远山与湖面',where,parent=dad)
    for i,k in enumerate('饮用水'):
        a=(i-1)*.269
        o.label(k,blue,at(a,90.223,32.134),.00823,where,angle=a+ang,fname='simkai.ttf',extrude=.000033,parent=dad)
    o.label('500 mL',cream,at(.056,66.053,32.255),.00225,where,angle=ang+.056,fname='arial.ttf',extrude=.000027,parent=dad)
def dynamics(f):
    # Transform in the seated actor's basis. A controlled deceleration,
    # followed by two very small rocks about points on the bottom rim.
    d=f-HIT
    u=smooth((f+4.82)/(HIT+5.72))
    fall=max(0.,(HIT-f)/18.)
    swing=.112*(1-u)+.055*sin(pi*u)-.008
    if d>=0:swing=-.008*exp(-.43*d)*cos(.957*d)
    wobble=.085*(1-u)-.041*sin(pi*u)
    turn=-.058*(1-u)+.083*sin(pi*u)
    rot=rotz(turn)@Q(Y,swing)@Q(X,wobble)
    offset=v(.077*(1-u),.087*(1-u)-.012*sin(pi*u),fall*(.071+.113*min(fall,1.)))
    # The lowest one of the five lobes makes contact.
    z0=min((rot@leg(23.784,base(23.784,t),t+pi)).z for t in np.arange(5)*tau/5)
    offset.z-=z0
    return offset,rot
def seat_feet(pl,b=0.):
    result={}
    for side,x,y,ang,pole in [('.L',.432-b*.189,-.345-b*.041,.972-b*.713,v(.125+b*.584,-1,.596+b*.331)),
                             ('.R',.259-b*.371,-.453+b*.086,.783-b*.956,v(-.396+b*.269,-1.,.441+b*.501))]:
        sole,angle=pl.soles[side]
        q=rotz(ang)
        cloud=sole@np.array(q.to_matrix()).T
        area=(abs(cloud[:,1]+y+.438)<.091)
        z=.0151-float(cloud[area,2].min())
        result[side]=(v(x,y,z),q@Q(X,angle),pole)
    return result
def grasp(pl):
    import cheer
    follow,fixation=cheer.salute_curves(pl)
    def j(k):return pl.rest[k][0]
    C=j('palm.R')
    q=actors.align(j('finger3-1.R')-C,v(-.96,-.26,-.132),j('finger2-1.R')-j('finger5-1.R'),Z)
    W=v(.0878,.08093,.133)
    target={}
    for i in range(1,6):
        target[i]=[]
        p=W+q@(j('finger%d-1.R'%i)-C)
        for k in range(1,4):
            v0,v1=pl.rest['finger%d-%d.R'%(i,k)][:2]
            span=(v1-v0).length
            if i==1:vec=V([(-.318,-.963,-.212),(.047,-.983,-.106),(-.392,-.914,-.053)][k-1])
            else:
                # Use chord lengths of each actual phalanx, leaving room
                # for the proximal pads, and a more slender fingertip.
                r1=p.xy.length
                r2=(.04615,.04311,.03987)[k-1]+(.00085 if i<4 else -.00035 if i==4 else -.00153)
                drop=(-.091,-.065,-.033)[k-1]-(i-3)*.032
                a=atan2(p.y,p.x)+acos(clamp((r1*r1+r2*r2-span*span*(1.-drop*drop))/(2*r1*r2),-1.,1.))
                vec=polar(a,r2,p.z+span*drop)-p
            target[i].append(vec.normalized())
            p+=span*vec.normalized()
    home=v(-.478,-.438,BZ-.003)
    feet=seat_feet(pl)
    def anchors(f):
        offset,tilt=dynamics(f)
        release=smooth((f-HIT-.43)/10.83)
        lift=smooth((f-HIT-3.1)/19.88)
        relax=smooth((f-HIT-16.38)/17.)
        ret=Q(Y,.189*lift-.423*relax)@rotz(.055*release-.192*relax)
        wrist=home+offset+tilt@W+v(.021*release+.183*lift,.033*release+.021*lift,.142*lift+.03*relax)
        dirs={}
        for i in range(1,6):
            dirs[i]=[]
            for k,d in enumerate(target[i]):
                if i==1:free=v(-.168,-.949,-.095-.098*k)
                else:free=v(-.962,.095-.063*k,-.156-.056*(i-3)-k*(.167+.536*relax))
                t0=smooth((f-HIT-.64+.467*k-(5-i)*.276)/10.675)
                dirs[i].append(tilt@ret@(d.lerp(free.normalized(),t0).normalized()))
        # Draw the palm back past the knee with the elbow bent. Open
        # the fingers first, let them settle after the wrist has cleared.
        liftout=smooth((f-27.623)/19.23)
        rest=actors.align(j('finger3-1.R')-C,v(-.229,-.824,-.514),j('finger2-1.R')-j('finger5-1.R'),v(1.,-.05,.18))
        hand=(tilt@ret@q).slerp(rest,liftout)
        wrist+=v(-.034*liftout,.047*liftout,.135*liftout)
        for i in range(1,6):
            for k in range(3):
                p=v(.689,-.51,-.413) if i==1 else v((3-i)*.097,-.914+.231*k,-.393-.246*k)
                dirs[i][k]=dirs[i][k].lerp(p.normalized(),liftout)
        swing=smooth((f+1)/15)*(1.-smooth((f-24.719)/14.987))
        pole=v(-.106,.107,-.915).lerp(v(.055,-.177,-.84),swing)
        pole=pole.lerp(v(-.718,.564,-.675),liftout)
        # Hand off to the next camera at frame 61. The student and the
        # bottle keep their world-space positions throughout the cut.
        next0=follow(f-60)
        drift=smooth((f-40.75)/18.39)
        wrist=wrist.lerp(next0['.R'],drift)
        pole=pole.lerp(next0['pole.R'],drift)
        q2,fingers=next0['hand.R']
        hand=hand.slerp(q2,drift)
        for i in range(1,6):
            for k in range(3):
                dirs[i][k]=dirs[i][k].lerp(fingers[i][k],drift).normalized()
        angle=mix(.439+.217*smooth((f+1)/16.)-.247*lift,next0['dining'],drift)
        return {'seat_feet':feet,'dining':angle,'knees':(.688,.621),'lap.L':.00204,'seconds':(f-61)/24.,
           '.R':wrist,'pole.R':pole,'hand.R':(hand,dirs)}
    def look(f):
        drift=smooth((f-28.27)/27.34)
        yaw,tilt=fixation(f-60)
        return mix(-.538,yaw,drift),mix(.826,tilt,drift)
    def settle(f,t,h,pose):
        cheer.wrist(f,t,h,pose,smooth((f-32.62)/11.43))
    pl.animate('sit',chair=-.00209,phase=.85-60./13.3,custom=anchors,look=look,sub=settle)
    diffs=[(pl.history[f]['palm.R'][0]-anchors(f)['.R']).length for f in range(1,33)]
    print('WRIST_MAX_TARGET_MM',round(1000*max(diffs),3),flush=True)
def foreground():
    s=bpy.context.scene
    where=layer('场边 / 瓶子落下')
    actor=actors.Player(replace(actors.member(2),pack='',glasses=False,clubshirt=True),where,xs(BX-.478,BY-.438,.003),TH+pi)
    import sportswear
    sportswear.tailor(actor,True,'put')
    sportswear.locks(actor)
    elastic(actor)
    edge_litter(where)
    root=empty('半瓶水 / 放下、回稳',where,rot=rotz(TH))
    shell(where,root)
    label(where,root)
    for f in range(-4,s.frame_end+6):
        d,q=dynamics(f)
        channel(root,'location',f,xs(BX,BY,BZ)+rotz(TH+pi)@d)
        channel(root,'rotation_quaternion',f,rotz(TH+pi)@q@rotz(pi))
    linear(root)
    grasp(actor)
    return where,actor,root
def take(c):
    s=bpy.context.scene
    where,actor,root=foreground()
    for who,lane,start,per,dl,phase in [(1,1,17.419,8.159,1.071,.749),(0,2,18.437,7.887,1.278,.472)]:
        runners.straight(where,c,who,lane,start-156*dl/per,per,dl,(phase+156/per)%2)
    def path(f,t):
        p=xs(BX+.102-.061*t,BY-.741,.119-.014*t)
        target=xs(BX+.066-.009*t,BY,.125-.002*t+.031*(1-smooth((f+2)/27.)))
        focus=xs(BX,BY-.014,.121)-rotz(TH)@dynamics(f)[0]
        return p,target,(focus-p).dot((target-p).normalized())
    unit.roll(c.slug,43.16,6.71,path,rate=2)
    s.cycles.transmission_bounces=10
    s.cycles.transparent_max_bounces=14
    s.cycles.max_bounces=14
    s.render.motion_blur_shutter=.423
def elastic(pl):
    # Two loops of a hair elastic. Fit the ellipse to the actual forearm.
    from mathutils.bvhtree import BVHTree
    fore,hand=(pl.rest[k][0] for k in ('fore.R','palm.R'))
    u,v0,axis=ortho(hand-fore)
    body=next(o for o in pl.ob.children if o.name.endswith(' / female'))
    me=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    tree=BVHTree.FromPolygons([pt.co for pt in me.vertices],[list(t.vertices)for t in me.polygons])
    r1=('5e2627',.684);r2=('813934',.571);cu=('a47e5d',.333,.657)
    g=Mesh()
    for j in range(2):
        path=[];norms=[]
        for k in range(193):
            a=tau*k/192.
            d=cos(a)*u+sin(a)*v0
            c=hand-axis*(.0451-(.005 if j else 0.)+.0027*cos(a-.357)+.00048*j*sin(3.*a))
            hit,_,_,delta=tree.ray_cast(c,d,.067)
            assert hit is not None,(k,c,d)
            path.append(hit-fore+d*.001431)
            norms.append(d)
        g.tube(r1,path,.001859,12,caps=False)
        braid=[p+.001747*(sin(k*tau*.33333333)*axis+cos(k*tau*.33333333)*n) for k,(p,n) in enumerate(zip(path,norms))]
        g.tube(r2,braid,.000362,6,caps=False)
        if not j:
            for i in [3,4,5,6,7]:
                g.cylinder(cu,path[i],path[i+1],.002365,21)
            g.ring(cu,path[5],path[6]-path[4],.002358,.000178,24,6)
    ob=g.done('腕上 / 两圈发绳',pl.where)
    pl.attach('fore.R',ob)
def edge_litter(where):
    # Damp leaf fragments caught above the edge of the race track. The
    # red rubber beyond is kept free of loose geometry.
    import sakura
    spot=xs(BX,BY,.018)
    g=Mesh()
    r=random.Random(1491)
    for x,y,angle,w,pink in [(.119,-.027,.357,1.047,.376),(.287,.014,2.67,.85,.551),(-.155,.061,-2.1,.996,.343)]:
        a=Mesh()
        sakura.petal(a,r,ORIGIN,rotz(angle),.0161*w,.0061*w,.000876,0,pink,1.,True)
        g.join(a,v(x,y,.000084-min(p[2]for p in a.verts)))
    g.done('沟盖上的三片落花',where,spot,TH)
    g=Mesh()
    coat=dielectric('露 / 金属盖上的残水',1.333,'f7faf8',.068,.134)
    for i in range(47):
        x,y=r.uniform(-.329,.38),r.uniform(-.083,.077)
        if abs(x)<.038:continue
        rad=.00033+.00242*r.random()**4
        g.ball(coat,v(x,y,.000021),(rad*1.23,rad,.422*rad),14,7,rotz(r.uniform(.127,4.292)))
    g.done('沟盖上的几滴水',where,spot,TH)
