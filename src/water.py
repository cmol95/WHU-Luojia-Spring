"""Capillary/gravity impulses and shallow reflections at real scale. Coordinates are metres."""
from geo import *
import mats,weather
def surface(name='积水',tint='f7fbfe',rough=.0128,breakup=1.):
    m,n=mats.make(name,'79969c')
    p=n.coord()
    small=n.noise(n.scale(p,(1.67,3.394,1)),23.,2,.46,.31)
    nor=n.bump(small,.000048*breakup,.418)
    trans=n.pbr(tint,rough,0,nor,**{'Transmission Weight':1.,'IOR':1.3333})
    # Select the reflection with a mild polariser, retaining the water's refractive lobe.
    spec=n.shader('BsdfAnisotropic',Color='f4fbff',Roughness=.0068,Normal=nor)
    comp=n.blend(trans,spec,.196)
    n.output(n.blend(comp,n.shader('BsdfTransparent',Color='eef4fa'),n.n('LightPath').outputs['Is Shadow Ray']))
    return m
def profile(r,t,amp=.00081,span=1.,lake=False):
    # A broad outward ring outruns the trailing, shorter waves. A second, slower
    # family and the collapsing cavity remove the appearance of a rigid expanding cone.
    if t<=0:return r*0.
    env=amp*(1-exp(-58*t))*exp(-1.365*t)/(1.+t*3.057)**.67
    h=r*0.
    for a,c,k,b,phase,div in [(1.,.247,.044,.0194,-.15,.031),(.338,.175,.0217,.0254,.9,.016),(.18,.342,.077,.0178,1.22,.021)]:
        x=r-c*t*span
        w=(b+div*t)*span
        h+=env*a*np.exp(-np.square(x/w))*np.cos(x*(tau/(span*k))+phase)
    if not lake:h+=amp*(np.exp(-np.square(r/.0038))*exp(-((t-.062)*44.)**2)*8.1-np.exp(-np.square(r/.0074))*exp(-((t-.018)*49.)**2)*3.13)
    return h
def animate_surface(ob,groups,first=1,last=72,extra=None):
    """Bake to the surface in local coordinates so a saved .blend can be rendered without drivers."""
    mesh=ob.data;size=len(mesh.vertices)
    src=np.empty((size,3),np.float32)
    mesh.vertices.foreach_get('co',src.ravel())
    ob.shape_key_add(name='静水',from_mix=False)
    terms=[]
    for x,y,start,amp,stretch,islake in groups:
        rad=np.hypot(src[:,0]-x,src[:,1]-y)
        terms.append((rad,start,amp,stretch,islake))
    for f in range(first,last+2):
        co=src.copy()
        for radius,start,amp,stretch,islake in terms:
            t=(f-start)/24.
            co[:,2]+=profile(radius,t,amp,stretch,islake)
        if extra:co[:,2]+=extra(src[:,0],src[:,1],f)
        k=ob.shape_key_add(name=f'水波 {f:03}',from_mix=False)
        k.data.foreach_set('co',co.ravel())
        channel(k,'value',f-1,0.);channel(k,'value',f,1.);channel(k,'value',f+1,0.)
    linear(mesh.shape_keys)
def wet_patch(where,origin,hit=31,seed=98,extent=(.632,.489)):
    r=random.Random(seed)
    g=Mesh();shale=Mesh();m=surface()
    n=218;rows=[]
    ra,rb=extent
    angles=np.linspace(0,tau,n,endpoint=False)
    rad=np.ones(n)
    for i in (3,5,7,11,17,29,37,59):
        rad+=np.sin(r.uniform(-pi,pi)+angles*i)*(.146*(3./i)**.82)
    outer=[v(ra*a*cos(t),rb*a*sin(t)) for t,a in zip(angles,rad)]
    # Polar sampling remains fine near the initial 4 mm dimple.
    for a in np.linspace(0,1,194):
        u=.000058+.99994*a**1.16
        rows.append([pt*u for pt in outer])
    rows.extend([[pt*1.011-Z*.00039 for pt in outer],[pt*1.017-Z*.00246 for pt in outer]])
    g.grid(m,rows,True,True,True)
    g.f(m,range(n),True)
    for j in range(n):
        if r.random()>.283:continue
        p=outer[j]*r.uniform(1.027,1.137)
        dr=r.uniform(.0012,.016)
        shale.ball(m,p-Z*.00281,(dr,dr*.694,.0011),9,4)
    mat=mats.scanned('湿沥青 / 水下','asphalt_02','737575',3.52,.861,.00078,False,False,.271,.538)
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Specular IOR Level'].default_value=.046
    shale.extrude(mat,[p*1.15-Z*.0036 for p in outer],Z*.00077)
    shale.done('斑驳的水沿',where,origin)
    ob=g.done('花下 / 浅水波',where,origin)
    # The ripple height is continuous at the edge; the adjoining dry asphalt is slightly raised.
    times=[(0,0,hit-.33,.00134,1.,False),(.109,.104,hit+19.5,.00021,.798,True)]
    animate_surface(ob,times,hit-1,bpy.context.scene.frame_end)
    return ob
def splash(where,p,hit=31):
    g=Mesh();g.ball('raindrop',ORIGIN,.00287,24,15)
    sphere=g.mesh('雨滴 / 3 mm')
    ob=put(sphere,'雨后 / 最后一滴',where,p)
    for f in range(hit-14,hit+2):
        t=(f-hit+.397)/24;dz=-4.455*t-4.905*t*t
        channel(ob,'location',f,p+v(.22*t,-.07*t,dz))
        channel(ob,'scale',f,(.946,.999,1.14) if t<0 else (.0001,)*3)
    linear(ob)
    r=random.Random(185)
    for i in range(7):
        vel=polar(r.uniform(0,tau),r.uniform(.08,.285),r.uniform(.215,.634))
        radius=r.uniform(.105,.338)
        ob=put(sphere,'飞溅',where)
        for f in range(hit-1,hit+6):
            t=(f-hit+.33)/24
            dz=vel.z*t-4.905*t*t
            channel(ob,'location',f,p+vel*t-Z*4.905*t*t)
            channel(ob,'scale',f,((radius if dz>0 else .001),)*3)
        linear(ob)
def drifting_petal(where,position,hit,seed=733,drift=(.18,.12),sz=1.,turn=1.,lift=None,sink=.00019):
    r=random.Random(seed)
    ob=put(weather.loose(seed%9,0),'花瓣 / 触水',where,scale=sz)
    ob.rotation_mode='QUATERNION'
    phase=r.uniform(-pi,pi)
    for f in range(-1,bpy.context.scene.frame_end+4):
        t=(f-hit)/24;u=min(0.,t)
        wind=V((*drift,0))
        x=.039*sin(u*11.7)+.074*(cos(u*3.47)-1)+.011*sin(u*19)
        y=.036*sin(u*6.483)+.083*(cos(u*8.147)-1)
        h=-.531*u+.019*sin(u*11.415)*min(1,abs(u*8.))+.045*sin(u*3.742)
        yaw=phase+turn*(3.81*u+.315*sin(u*8.11))
        a=1.-smooth(1.+u/.27)
        q=rotz(yaw)@Q(X,a*turn*(5.213*u+.164*sin(9*u)))@Q(Y,a*.683*cos(13.64*u))
        pp=position+wind*u+v(x,y,h)
        if t>0:
            q=rotz(phase+.385*t+.074*sin(t*5.113))@Q(Y,.042*sin(12.8*t))
            pp=position+wind*(t*.089+.152*(1-exp(-t*4.61)))+v(.002*sin(13*t),-.009*sin(t*4.21),-.00008)
        pp.z+=lift(pp,f) if lift else 0.
        channel(ob,'location',f,pp-Z*sink)
        channel(ob,'rotation_quaternion',f,q)
    linear(ob)
    return ob
