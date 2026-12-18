"""Full-scale East Lake surface, finite depth gravity waves, advected capillaries.
Quadrature spatial modes approximate wave dispersion, with no Python driver or simulator at render time."""
from geo import *
import dock,mats
def offset(n,p,velocity):
    q=n.n('VectorMath',operation='ADD');n.wire(p,q.inputs[0])
    d=q.inputs[1];b=bpy.context.scene.frame_end
    for f in (-3,b+4):
        d.default_value=V(velocity)*(-f/24)
        d.keyframe_insert(data_path='default_value',frame=f)
    return q.outputs[0]
def material(speed=1.,macro=False):
    morning=bpy.context.scene.get('东湖近晨',False)
    m,n=mats.make('东湖 / 岸浅湖深','567371')
    p=n.coord()
    x,y,z=n.split(p)
    if macro:y=n.add(y,19.)
    shift=n.add(y,n.mul(n.noise(p,.2473,2.47,.57),6.4))
    shore=n.ramp(shift,-21,-1,1.,0.)
    ab=n.ramp(shift,-25,24,1.,0.)
    body=n.mix('233d3f','386157',ab)
    body=n.mix(body,'9caf8c',shore)
    p1=offset(n,p,(.1642,.036,0))
    p2=offset(n,p,(-.046,.105,0))
    rough=n.noise(n.scale(p1,(.245,.489,.05)),1.2,3.6,.58)
    wind=n.ramp(rough,.216,.81,.56*speed,1.38*speed)
    cap=n.noise(n.scale(p2,(.311,.946,.12)),12.062,3.43,.497,.14)
    gust=n.noise(n.scale(p1,(.83,.623,.034)),5.533,2.5,.534,.57)
    m3=n.noise(n.scale(p1,(.414,.686,.123)),1.71,3.41,.49,.241)
    factor=n.ramp(n.n('CameraData').outputs['View Distance'],53.,389.,1.,.34)
    s=n.mul(wind,factor)
    terrain=n.noise(n.scale(p2,(.671,1.873,.06)),.264,3.17,.482,.42)
    chop=n.noise(n.scale(p1,(.681,1.151,.04)),.76,3.31,.549,.227)
    d=n.n('CameraData').outputs['View Distance']
    near=n.ramp(d,7.,51.,.073,.649)
    big=n.bump(terrain,.043,n.mul(near,1.363)) if not macro else None
    ripple=n.bump(chop,.0213,n.mul(near,.97),big) if not macro else None
    nor=n.bump(m3,.015,.622 if not macro else .092,ripple)
    nor=n.bump(gust,.00274,n.mul(s,.376 if not macro else .094),nor)
    nor=n.bump(cap,.00189,n.mul(s,.791 if not macro else .044),nor)
    lp=n.n('LightPath')
    diffuse=n.pbr(body,n.ramp(rough,.31,.69,.074,.163),.008,nor,**{'IOR':1.333,'Specular IOR Level':.274})
    trans=n.pbr('eef6ef',.032,0,nor,**{'Transmission Weight':1.,'IOR':1.333})
    base=n.blend(diffuse,trans,n.mul(shore,.573))
    fresnel=n.n('Fresnel');fresnel.inputs['IOR'].default_value=1.333;n.wire(nor,fresnel.inputs['Normal'])
    sheen=n.ramp(wind,.21,1.,.025,.058)
    if morning:
        # Unresolved waves broaden the far reflection, closing the specular strip at the horizon.
        sheen=n.add(sheen,n.mul(n.ramp(d,16.,105.,.0,.91),n.ramp(rough,.241,.793,.018,.084)))
    shiny=n.shader('BsdfAnisotropic',Color='f6fcff',Roughness=sheen,Normal=nor)
    refl=n.ramp(fresnel.outputs[0],0.,1.,.18 if not macro else .344,.982)
    final=n.blend(base,shiny,refl)
    n.output(n.blend(final,n.shader('BsdfTransparent',Color='bcc6ad'),lp.outputs['Is Shadow Ray']))
    linear(m.node_tree)
    return m
def mesh(xs,ys,name,where,mat,p,angle):
    n=len(xs);k=len(ys)
    X,Y=np.meshgrid(xs,ys)
    co=np.column_stack([X.ravel(),Y.ravel(),np.zeros(n*k)]).astype('f')
    a=np.arange(n*k).reshape(k,n)[:-1,:-1].ravel();ff=np.stack([a,a+1,a+1+n,a+n],1)
    m=bpy.data.meshes.new(name)
    m.from_pydata(co.tolist(),[],ff.tolist())
    m.materials.append(mat);m.polygons.foreach_set('use_smooth',np.ones(len(ff),np.bool_));m.update()
    return put(m,name,where,p,angle),co
def basin(where,origin=(0,22),scale=.084,speed=1.):
    r=random.Random(361)
    rise=bpy.context.scene.get('东湖近晨',False)
    def axis(v0,limit,k):
        def side(forward):
            h=0.;out=[]
            while h<8310:
                step=scale*max(1,(h/(scale*81))**1.363)
                if rise and forward:
                    # Extend the fine mesh as far as the sun path on the open water.
                    # Cameras look in +X, azimuth of sun in pier axes is about 15 degrees.
                    step=min(step,.118+k*h+.065*max(0.,h-limit))
                h+=min(step,89)
                out.append(h)
            return out
        ahead=side(True);back=side(False) if rise else ahead
        return np.array([-i for i in reversed(back)]+[0.]+ahead)+v0
    xs,ys=axis(origin[0],165.,.00383),axis(origin[1],82.,.00664)
    pitch=np.maximum(np.gradient(ys)[:,None],np.gradient(xs)[None,:]).ravel() if rise else None
    ob,pts=mesh(xs,ys,'东湖 / 风吹水面',where,material(speed),dock.P,dock.A)
    ob.shape_key_add(name='平均水位',from_mix=False)
    u,v=pts[:,0],pts[:,1]
    dist=np.maximum(abs(u-origin[0]),abs(v-origin[1]))
    b=bpy.context.scene.frame_end
    damp=np.maximum(0.,np.minimum(1.,(v+27.33)/13.))
    for j,(length,az,amp) in enumerate([(6.39,.572,.0137),(3.61,-1.463,.0093),(2.12,-1.128,.00822),(1.377,-.836,.00486),(.926,-2.061,.00335),(.614,-.613,.00274),(.462,-1.378,.00142),(.334,-2.179,.00093)]):
        k=tau/length
        freq=sqrt(9.81*k*math.tanh(k*2.43))
        spread=r.uniform(.014,.416);mix2=r.uniform(.32,.557)
        phi=k*(u*cos(az)+v*sin(az))+r.uniform(-pi,pi)
        other=k*(u*cos(az+spread)+v*sin(az+spread))+r.uniform(-pi,pi)
        # Both solutions have the same depth and wavelength but different directions.
        # Cull frequencies below the local sampling limit.
        sampling=pitch if rise else np.maximum(1.,(dist/(scale*81))**1.363)*scale
        cutoff=np.clip((length/2.77-sampling)*10/length,0,1)
        amplitude=amp*speed*damp*(cutoff**2*(3-2*cutoff))
        for fn,curve in ((np.sin,cos),(np.cos,sin)):
            k1=ob.shape_key_add(name=f'{length:.3f} 米 / '+('正弦' if fn is np.sin else '余弦'),from_mix=False)
            k1.slider_min=-1.;k1.slider_max=1.
            pts[:,2]=amplitude*(fn(phi)+mix2*fn(other))*(1 if fn is np.sin else -1)
            k1.data.foreach_set('co',pts.ravel())
            for f in range(-2,b+4):
                channel(k1,'value',f,curve(freq*f/24))
    linear(ob.data.shape_keys)
    ob['平均湖面高程']=dock.P.z;ob['模式数']=8
    return ob
