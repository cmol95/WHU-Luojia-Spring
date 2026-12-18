"""Sun, image-based lighting, optics and shot output."""
from geo import *
from mats import Nodes
# pure sky dome prefix, equirectangular horizontal solar coordinate, altitude,
# sky brightness, sun, penumbra, sun colour, local azimuth from X, exposure
LIGHT={
 'dawn':('qwantani_dawn',.5952,5,.32,.21,4.1,'ffcfaa',-5,.02),
 'early':('kloofendal_28d',.47,19,.27,1.26,3.6,'ffe0bb',-11,.04),
 'spring':('kloofendal_38d',.59961,38,.95,2.25,3.1,'ffe9d0',-39,-.04),
 'blue':('qwantani_mid_morning',.60,44,1.20,2.8,1.45,'ffecd5',-51,-.09),
 'high':('kloofendal_38d',.59961,55,.95,3.15,2.2,'fff1de',-84,-.23),
 'afternoon':('kloofendal_38d',.59961,34,.96,2.7,2.4,'ffe1bd',-135,-.13),
 'gold':('qwantani_late_afternoon',.6,19,1.10,3.72,1.8,'ffca8b',-165,.0),
 'sunset':('qwantani_sunset',.6,6,.46,2.11,2.15,'ffb270',-170,.05),
 'last':('qwantani_dusk_1',.597,2,.36,.42,4.5,'ffbb95',-170,-.32),
 'night':('qwantani_dusk_1',.597,16,.115,.08,5.3,'b9cbff',-115,-1.42),
 'rain':('kloofendal_overcast',.581,29,.65,.16,7,'e2f2fe',-61,-.03),
 'winter':('kloofendal_overcast',.581,27,.72,.83,3.4,'fff5ee',-66,.12)
}
def light(name,kind,p,color,power,size=None,look=None,where='光线'):
    lamp=bpy.data.lights.new(name,type=kind);lamp.color=shade(color);lamp.energy=power
    ob=put(lamp,name,where,p)
    if kind=='AREA':
        if isinstance(size,tuple):lamp.shape='RECTANGLE';lamp.size=size[0];lamp.size_y=size[1]
        else:lamp.shape='DISK';lamp.size=size or 2
    if kind in ['POINT','SPOT']:lamp.shadow_soft_size=size or .12
    if look is not None:ob.rotation_euler=(V(look)-V(p)).to_track_quat('-Z','Y').to_euler()
    return ob
def sky(key='spring',az=None,alt=None,ex=0,sun=None,fill=1,rotation=0,clear=0.):
    s=bpy.context.scene
    prefix,u,h,w,power,penumbra,suncol,ang,exposure=LIGHT[key]
    if az is not None:ang=az
    if alt is not None:h=alt
    if sun is not None:power=sun
    ang+=rotation
    d=polar(radians(ang),cos(radians(h)),sin(radians(h)))
    sun_obj=light('日光 · '+key,'SUN',d*100,suncol,power,look=ORIGIN)
    sun_obj.data.angle=radians(penumbra)
    world=bpy.data.worlds.new('天光 · '+key);world.use_nodes=True;s.world=world
    n=Nodes(world.node_tree)
    orient=n.n('VectorRotate',rotation_type='Z_AXIS')
    n.wire(n.coord('Generated'),orient.inputs[0])
    orient.inputs['Angle'].default_value=tau*(.5-u)-radians(ang)
    f=next((DATA/'hdr').glob(prefix+'*hdr'))
    env=n.n('TexEnvironment',image=bpy.data.images.load(str(f),check_existing=True))
    n.wire(orient.outputs[0],env.inputs['Vector'])
    a=env.outputs[0]
    lp=n.n('LightPath')
    visible=n.add(lp.outputs['Is Camera Ray'],lp.outputs['Is Glossy Ray'])
    # Soft separable dome and sun, so a hard solar pixel is never sampled as a second light.
    cap=n.vector(a,(2.25,2.25,2.25),'MINIMUM')
    visible_sky=n.vector(a,(22,22,22),'MINIMUM')
    if key in ('dawn','last','night','sunset'):
        color={'dawn':(.64,.88,1.29),'last':(.97,.79,1.02),'night':(.38,.63,1.34),'sunset':(1.04,.8,.69)}[key]
        visible_sky=n.tint(visible_sky,color);cap=n.tint(cap,color)
    skyboost={'dawn':1.92,'early':1.8,'gold':2.1,'spring':2.12,'blue':2.4,'high':2.47,'afternoon':2.1,'winter':1.6,'last':1.55,'night':2.22}.get(key,1.6)
    if clear:
        ray=n.coord('Generated')
        high=n.ramp(n.split(ray)[2],.07,.405,.512,1.)
        streak=n.noise(n.scale(ray,(1.431,1.42,4.031)),4.202,5,.567,.33)
        contrast=n.mul(n.ramp(streak,.351,.701,1.06,.631),high)
        visible_sky=n.tint(visible_sky,(.419,.721,1.041),n.mul(clear,contrast))
    color=n.mix(cap,n.scale(visible_sky,skyboost),visible)
    bg=n.shader('Background',Color=color,Strength=w*fill)
    out=n.n('OutputWorld');n.wire(bg,out.inputs[0]);n.layout(out)
    s.view_settings.exposure=exposure+ex
    return sun_obj
def camera(name='镜头',lens=35,aperture=4.5,where='机位'):
    cam=bpy.data.cameras.new(name);cam.lens=lens;cam.sensor_width=36;cam.sensor_fit='HORIZONTAL'
    cam.clip_start=.025;cam.clip_end=16000
    cam.passepartout_alpha=1
    cam.dof.use_dof=bool(aperture);cam.dof.aperture_fstop=aperture or 11;cam.dof.aperture_blades=9
    cam.dof.aperture_ratio=1.095
    ob=put(cam,name,where)
    bpy.context.scene.camera=ob
    return ob
def aim(cam,p,target,f=None,focus=None,lens=None,roll=0,ev=None):
    cam.location=p
    q=(V(target)-V(p)).to_track_quat('-Z','Y')@rotz(radians(roll))
    rot=q.to_euler('XYZ',cam.rotation_euler)
    cam.rotation_euler=rot
    if isinstance(focus,(tuple,V,list)):focus=(V(focus)-V(p)).dot((V(target)-V(p)).normalized())
    cam.data.dof.focus_distance=focus or (V(target)-V(p)).length
    if lens is not None:cam.data.lens=lens
    if f is not None:
        cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f)
        cam.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
        if lens is not None:cam.data.keyframe_insert(data_path='lens',frame=f)
        if ev is not None:
            s=bpy.context.scene;s.view_settings.exposure=ev;s.keyframe_insert(data_path='view_settings.exposure',frame=f)
    return cam
def dolly(p,t,frames,lens=35,aperture=4,focus=None,roll=0,drift=0,name='缓推'):
    ob=camera(name,lens[0] if isinstance(lens,tuple) else lens,aperture)
    for f in sorted(set([1,frames]+list(range(4,frames,4)))):
        u=(f-1)/max(1,frames-1);k=.74*u+.26*smooth(u)
        a=mix(V(p[0]),V(p[1]),k)
        b=mix(V(t[0]),V(t[1]),k)
        if drift:a+=v(sin(f*.127)*drift,0,cos(f*.21)*drift*.59)
        ft=mix(*focus,k) if isinstance(focus,tuple) and len(focus)==2 else focus
        ln=mix(*lens,k) if isinstance(lens,tuple) else lens
        aim(ob,a,b,f,ft,ln,roll)
    return ob
def dimensions(width):
    return width,{3840:1608,1920:804,1440:602,1280:536,1080:452,960:402,768:322}.get(width,round(width/4.78)*2)
def set_quality(width,samples,motion=True):
    s=bpy.context.scene
    # Exclude workstation paths from newly rendered PNG metadata.
    s.render.use_stamp_filename=False
    s.render.use_stamp_date=False
    s.render.resolution_x,s.render.resolution_y=dimensions(width)
    s.render.resolution_percentage=100
    s.cycles.samples=samples;s.render.use_motion_blur=motion
    s.cycles.adaptive_min_samples=max(2,min(8,samples//3))
    s.cycles.adaptive_threshold=clamp(.20/sqrt(samples),.023,.095)
    s.cycles.use_denoising=samples>1
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.compression=8
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='8'
def render(path,frame,width=1280,samples=12,motion=True):
    s=bpy.context.scene
    set_quality(width,samples,motion);s.frame_set(frame)
    path=Path(path).resolve();path.parent.mkdir(exist_ok=True,parents=True)
    s.render.filepath=str(path)
    t=time.time()
    bpy.ops.render.render(write_still=True)
    print(f'FRAME {frame} {width} {samples} {time.time()-t:.3f} {path.name}',flush=True)
