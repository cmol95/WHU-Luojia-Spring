"""A5 sketchbook, page turns and one wind-borne blossom. 1 Blender unit = 1 metre."""
from geo import *
import cine, mats, unit, sakura
import leaf_motion as lm
import fifth
ROTATION=-pi*.5+.123
OR=rotz(ROTATION)
def paper(front,back=None,reverse=False):
    m,n=mats.make('道具 / 山水写生 · '+str(36+front),'f5f1e6')
    uv=n.n('TexCoord').outputs['UV']
    x,y,z=n.split(uv)
    flip=n.connect(n.n('CombineXYZ'),{0:n.math('SUBTRACT',1,x),1:y}).outputs[0]
    def im(idx,coord):
        return n.tex(DATA/'props'/'classroom'/f'p{idx}.png',coord,box=False).outputs['Color']
    word=im(front,flip if reverse else uv)
    if back is not None:
        rev=im(back,flip)
        opposite=n.n('NewGeometry').outputs['Backfacing']
        word=n.mix(word,rev,n.ramp(opposite,0,1,.024,.973))
    coord=n.coord()
    f=n.noise(coord,5401,3,.586)
    p=n.noise(n.scale(coord,(1.2,3.77,1.96)),1577,3,.588)
    tone=n.tint(word,n.mix((.831,.808,.803),(1.133,1.136,1.147),n.ramp(p,.281,.72)))
    nrm=n.bump(n.mix(p,f),.000024,.414)
    n.output(n.thin(tone,.104,.746,nrm))
    return m
def makeleaf(where,root,i,c):
    # front ..., 37>38 / 39>40, right hand 41. Back ink is mirrored in surface UV.
    mat=[(0,None,True),(1,2,False),(3,4,False),(5,None,False)][i]
    t=0 if c.number!=34 else 96
    g=Mesh()
    g.grid(paper(*mat),lm.positions(t,i).tolist(),sm=True,flip=i==0)
    g.uv=lm.uv_block()
    ob=g.done('纸页 · '+str(i),where,parent=root)
    ob['paper_strip']=i
    if c.number==33 and i in [1,2]:
        ob.shape_key_add(name='摊开')
        for half in (range(4,143) if i==1 else range(60,199)):
            f=.5*half
            key=ob.shape_key_add(name='弧长约束 / '+str(f),from_mix=False)
            key.data.foreach_set('co',lm.positions(f,i).ravel())
            for k in ([-.5,0] if i==1 and f==71 else [-.5,0,.5]):channel(key,'value',f+k,float(k==0))
        linear(ob.data.shape_keys)
    return ob
def binding(where,root):
    g=Mesh()
    leather=mats.aged('松石色 / 布面封皮','24403a',.663,.000057,.07)
    for side in [-1,1]:
        g.box(leather,(side*.076,0,.000677),(.155,.212,.00129))
    g.cylinder(leather,(0,-.105,.00165),(0,.105,.00165),.00162,19)
    g.done('封皮 / 暗绿布面',where,parent=root,edge=.000462)
    g=Mesh();r=random.Random(112)
    g.box('#c9c6b4',(0,0,.003572),(.29398,.205,.0044))
    for j in [0,3]:
        yz=lm.positions(0,j)
        s1=1 if j==3 else -1
        pos=yz[0]
        for s in [-1,1]:
            row=[v(x,s*lm.LENGTH/2,z-.000033) for x,y,z in pos]
            g.grid('#e3decd',[row,[v(p.x,p.y,.00138) for p in row]],sm=False,flip=s*s1<0)
        x0=pos[-1][0]
        for i in range(51):
            z0=.00129+i*.000113
            offset=s1*r.uniform(-.000152,.00008)
            g.box(r.choice(['#dbd6c6','#c1bdaa','#e7e2d4']),(x0-s1*.00031+offset,0,z0+.000054),(.000673,.205,.000112))
        for i in range(15):
            z0=.00185+i*.000354
            for s in [-1,1]:
                g.box('#bbb7a6',(x0/2,(lm.LENGTH/2+.000021)*s,z0),(abs(x0),.00008,.000024))
        # small gathering returning to the spine below the moving leaves
        g.grid('paper',[[v(x,y,z-.000102) for x,y,z in row] for row in yz],flip=j==0)
    g.box('five_sill',(0,0,.0058),(.0011,.205,.0012))
    g.done('装订线和纸张侧边',where,parent=root)
    # pen barrel and golden clip. Clip rests on the wood and faces left of the lens.
    g=Mesh();m=('344749',.224,.196);metal=('b29961',.207,.72)
    ax=Q(X,-pi/2)
    a=rotz(.061)
    p=v(.189,-.013,.00596)
    g.lathe(m,p,[(.001,-.072),(.00455,-.063),(.0053,-.043),(.00544,.014),(.00566,.027),(.00572,.054),(.00565,.069),(.00447,.071)],32,a@ax)
    for j in [.017,.064]:
        g.lathe(metal,p,[(.00584,j),(.00591,j+.00033),(.00588,j+.0014),(.00581,j+.0016)],32,a@ax)
    g.lathe(metal,p,[(.00036,-.078),(.00057,-.077),(.00393,-.068),(.00468,-.062)],32,a@ax)
    g.cylinder('ink',p+a@v(0,-.077,0),p+a@v(0,-.0787,0),.00038,12)
    g.tube(metal,[p+a@v(0,y,z) for y,z in [(.065,.004),(.064,.0083),(.06,.00943),(.027,.00815),(.024,.00637)]],.00124,10)
    g.done('钢笔 / 黄铜笔夹',where,parent=root)
def setbook(where,root,c):
    desk=empty('学生的速写本 / 3月25日',where,fifth.DESK,ROTATION,parent=root)
    binding(where,desk)
    for i in range(4):makeleaf(where,desk,i,c)
    return desk
def action(c,room,root):
    layer0=layer('课桌 / 花落之前',room);desk=setbook(layer0,root,c)
    shadows(layer0,root,c);filigree(layer0,root,c);ledge(layer0,root)
    if c.number==29:return
    drifting(layer0,desk,c)
    light=cine.light('教室内 / 轻微反射','AREA',(-.661,.748,1.729),'ffe0bf',12.,(1.28,1.255),look=v())
    light.visible_glossy=False
    if c.number==33:
        def path(f,u):
            u=.58*u+.42*smooth(u)
            a=mix(v(-.19,.777,.068),v(-.544,.402,.288),u)
            b=mix(v(.008,.004,.068),v(.002,.011,.0295),u)+Z*(.015*bell(f-55,14))
            focus=(a-b).length+.042*bell(f-20,8)-.036*bell(f-30,8)+.028*bell(f-50,7)-.018*bell(f-68,8)
            return a,b,focus
        unit.roll(c.slug,45.67,5.91,path,rate=1)
    else:
        leaf_camera(c)


# Flower drifting through the actual sliding sash. Height is above the surface of the paper.
HIT=44.5
REST=v(.102,.0362,0)
def knot(f,marks):
    if f<=marks[0][0]:return V(marks[0][1:])
    if f>=marks[-1][0]:return V(marks[-1][1:])
    i=next(i for i in range(1,len(marks)) if marks[i][0]>=f)
    a0,a,b,b1=[marks[max(0,min(k,len(marks)-1))] for k in (i-2,i-1,i,i+1)]
    P0,P1,P2,P3=[V(p[1:]) for p in (a0,a,b,b1)]
    h=b[0]-a[0];u=(f-a[0])/h
    return (P1*(1-smooth(u))+P2*smooth(u)+(P2-P0)/(b[0]-a0[0])*h*u*(1-u)**2-(P3-P1)/(b1[0]-a[0])*h*u*u*(1-u))
def position(f):
    # Axes of the notebook. The lowest point is brought to rest by paper_height below.
    if f<=HIT:
        q=knot(f,[(-100,1.534,.168,1.022),(-64,1.507,.13,1.014),(-47,1.046,-.025,.761),(-33,.712,.037,.573),(-21,.547,.069,.426),
                  (-12,.314,.081,.342),(-4,.219,.053,.279),(5,.191,.005,.218),(14,.125,.023,.17),(22,.149,.012,.128),
                  (31,.115,.049,.0687),(36,.099,.047,.044),(41,.107,.035,.0151),(HIT,.1044,.0348,0)])
        ramp=smooth((f-8)/32)*(1.-smooth((f-33.)/10.))
        return q+v(.0036*ramp*sin(.676*f),.004*ramp*sin(.724*f+.46),0)
    t=f-HIT
    return REST+v(.0024*exp(-t*.198)*cos(.434*t),-.0014*exp(-t*.275),.00115*abs(sin(.701*t))*exp(-t*.294))
def orient(f,settled):
    az,tilt,roll=knot(f,[(-96,-6.28,-.18,.7),(-64,-5.287,-.16,.78),(-32,-4.238,-1.71,-.726),
                         (-2,-.404,-5.59,-.32),(9,.313,-6.677,1.04),(18,2.49,-8.86,.196),
                         (27,2.873,-11.629,-.431),(36,3.848,-13.154,1.066),(41,4.061,-12.284,-.189),(44.5,4.34,-4*pi,.052)])
    w1=smooth((f-40)/4.5)
    x=roll+sin(f*.762)*.153;y=tilt+sin(f*.324+.126)*.27
    dt=max(0,f-HIT)
    x=mix(x,settled[0]+(.29*cos(dt*.836)-.032)*exp(-.265*dt),w1)
    y=mix(y,settled[1]-4*pi+.111*exp(-.278*dt)*sin(dt*.77+.188),w1)
    az+=(-.189*exp(-dt*.291)*sin(.46*dt))*w1
    return rotz(az)@Q(X,x)@Q(Y,y)
def support(pts,q,center):
    shape=pts@np.array(q.to_matrix()).T
    z0=lm.floor_z(center.x+shape[:,0])-shape[:,2]
    return float(z0.max())
def drifting(where,desk,c):
    # Free petal with a shallow cup. Rest orientation solves the minimum of potential
    # energy over local pitch/roll subject to all vertices clearing the page.
    r=random.Random(197)
    g=Mesh()
    sakura.petal(g,r,v(-.009,0,0),Q(),size=.01829,half=.00736,bend=.00316,level=0,pink=.462,free=True)
    pts=np.array(g.verts)
    # Area weighted centroid prevents a bias towards the dense tessellation of the tip.
    f4=np.array(g.faces)
    cell=pts[f4];u=cell[:,2]-cell[:,0];w=cell[:,3]-cell[:,1]
    area=np.linalg.norm(np.cross(u,w),axis=1)*.5
    center=np.average(cell.mean(axis=1),axis=0,weights=area)
    pts-=center
    g.verts=[V(p) for p in pts]
    ob=g.done('落樱 / 一片',where,parent=desk)
    ob.rotation_mode='QUATERNION'
    ob['area_cm2']=float(area.sum()*10000)
    opt=(0,0)
    for eps in [.068,.012,.0017,.00031,.000057]:
        opt=min(((opt[0]+eps*i,opt[1]+eps*j) for i in range(-5,6) for j in range(-5,6)),
                key=lambda xy:support(pts,rotz(4.34)@Q(X,xy[0])@Q(Y,xy[1]),REST))
    ob['rest_angles']=list(opt)
    prev=None
    for i in range(-6,2*c.frames+9):
        f=i*.5;u=f-(96 if c.number==33 else 0)
        a=position(u);q=orient(u,opt)
        if prev is not None and q.dot(prev)<0:q.negate()
        prev=q
        a.z+=.000024+support(pts,q,a)
        channel(ob,'location',f,a)
        channel(ob,'rotation_quaternion',f,q)
    linear(ob)
    return ob
def leaf_camera(c):
    def path(f,t):
        a=mix(v(-.224,-.43,.315),v(-.024,-.229,.248),.412*t+.588*smooth(t))
        a.x-=.039*bell(f-27,15)
        target=knot(f,[(-5,.151,.024,.232),(4,.145,.026,.187),(13,.117,.024,.140),(21,.108,.028,.094),
                       (30,.098,.031,.054),(38,.093,.025,.024),(49,.083,.021,.010),(89,.073,.013,.0091)])
        # Raise the lens to follow the upper contour, easing to a still page.
        d=(target-a).normalized()
        off=.411-.106*smooth((f-15.)/19.)-.274*smooth((f-30.)/17.)+.066*smooth((f-51.)/32.)
        target+=(Z-d*d.z).normalized()*(off*36/74/2.39)*(target-a).length
        petal=position(f)+Z*.009
        focus=mix(petal,REST+Z*.009,smooth((f-43)/10))
        r=(focus-a).dot((target-a).normalized())
        return OR@a,OR@target,r
    unit.roll(c.slug,74,10.66,path,rate=1)
    bpy.context.scene.render.motion_blur_shutter=.367
def shadows(where,root,c):
    # A lateral branch of the yard tree crosses the cone of afternoon sunlight.
    # Use the actual geometry here and at the wide view. All endpoints outside the glass.
    r=random.Random(1331)
    trunk=v(-29.573,-4.397,-.106)
    base=trunk+v(-.073,.039,2.435)
    end=fifth.DESK+v(-.412,-1.766,1.304)
    start=trunk+v(-.382,.206,3.548)
    u=fifth.DESK+v(.86,-3.35,.331)
    v1=fifth.DESK+v(.24,-2.17,.857)
    points=curve([base,start,(start+u)*.5+v(-.17,.183,.09),u,v1,end],4)
    g=Mesh()
    g.tube('sakura',points,[.0833*(1-i/(len(points)-1))**1.42+.012 for i in range(len(points))],10,irregular=.074)
    g.done('二层窗外 / 樱枝',where,parent=root)
    for i in range(13):
        a=(i+.027)/13
        source=arc(points,.508+.489*a)
        g=sakura.spray(61+i*31,level=2,density=1.21)
        q=basis(v(-.48+sin(i*1.37),.515+cos(i*2.36)*.341,.278+.68*r.random()))
        ob=g.done('借来的树影 / '+str(i),where,source,q,parent=root)
        for f in range(-4,c.frames+9,4):
            t=(f+(96 if c.number==34 else 0))/24
            gust=.075*sin(t*3.631+i*.41)+.044*sin(t*2.347+i*.141)
            r0=Q(Y,1.03*gust)@Q(X,.042*sin(t*4.597+i))@q
            channel(ob,'rotation_quaternion',f,r0)


def filigree(where,root,c):
    # Twin tips closer to the room: their penumbra lies on the desk, not on a card.
    org=fifth.DESK+v(-.412,-1.766,1.304)
    r=random.Random(918)
    for k,E in enumerate([v(-.213,.108,-.073),v(-.087,.269,-.11),v(.164,.207,-.272),v(.334,.089,.071),v(.193,.281,-.248)]):
        g=Mesh()
        path=curve([v(),E*.239+v(.007,0,-.028),E*.645+v(-.007,.013,-.057),E],5)
        g.tube('twig',path,[mix(.004,.0013,i/(len(path)-1)) for i in range(len(path))],8)
        for j in range(10):
            p=arc(path,(j+1)/10.)
            d=polar(j*2.463+k,1,r.uniform(-.788,.773)).normalized()
            b=p+d*r.uniform(.028,.071)
            g.tube('stalk',[p,b],[.00174,.00067],5)
            for a in [0,1]:
                sakura.umbel(g,r,b,(d+polar(a*pi,1,.34)).normalized(),1)
            if j%3:sakura.leaf(g,b,d*.054,.012,r,sakura.col('829550'),1)
        ob=g.done('窗影 / 花房 '+str(k),where,org,Q(),parent=root)
        for f in range(-3,c.frames+7,3):
            tt=(f+(96 if c.number==34 else 0))/24
            gust=sin(tt*3.64+k*.87)+.394*sin(tt*6.347+k*.41)
            channel(ob,'rotation_quaternion',f,Q(Y,.114*gust)@Q(Z,.104*sin(tt*2.58+k*.764)))
def ledge(where,root):
    r=random.Random(11);g=Mesh()
    # A small propagation jar in the corner of the sill, off the sash path.
    x=fifth.WC-.169
    p=v(x,.345,fifth.L2+.873)
    g.lathe('wglass',p,[(.036,0),(.042,.011),(.042,.111),(.033,.125),(.033,.142),(.036,.145),(.036,.15),(.031,.151),(.029,.141),(.029,.122),(.039,.109),(.039,.008)],36,caps=False)
    g.cylinder(('869989',.24,.083),p+Z*.006,p+Z*.093,.038,28)
    for j in range(14):
        phi=j*2.394
        d=polar(phi,r.uniform(.051,.128),r.uniform(.219,.341))
        a=curve([p+Z*.068,p+v(d.x*.148,d.y*.103,.149),p+v(d.x*.513,d.y*.532,d.z*.888),p+d],4)
        g.tube('#758540',a,.00215,6)
        u=polar(phi,1);w=Z.cross(u)
        o=p+d;t=r.uniform(.067,.114)
        g.grid(r.choice(['#829435','#657234','#536f23','#95a74e']),[[o+u*t*f+w*L*.036*(sin(pi*f)**.65)+Z*(.034*sin(pi*f)-.038*f+.007*L*L) for L in [-1,-.37,0,.43,1]] for f in np.linspace(0,1,11)])
    g.done('窗边 / 水培绿萝',where,parent=root)
    # Rubber worn to a bevel and a few shavings on the teacher-facing corner.
    g=Mesh()
    p=v(fifth.DESK.x+.144,fifth.DESK.y-.211,fifth.DESK.z)
    a=rotz(-.314)
    g.box('#c4bfb0',p+Z*.0045,(.048,.017,.009),a)
    g.box('#547a76',p+a@v(.005,0,.00481),(.027,.0179,.00961),a)
    g.box('paper',p+a@v(.001,0,.00968),(.009,.012,.000197),a)
    for i in range(23):
        b=p+v(r.uniform(-.041,.038),r.uniform(-.045,.052),.00029)
        if abs(b.y-p.y)<.023:continue
        g.ball(r.choice(['#928775','#bdae92']),b,(r.uniform(.00047,.00197),.000426,.000453),8,5,rotz(r.random()*pi))
    g.done('桌角 / 磨旧的橡皮与屑',where,parent=root,edge=.000881)
