"""Assemble one shot inside a fresh Blender session. All negative space uses campus XYZ."""
from geo import *
import cine, timeline, importlib
def take(c,destination=None):
    if c.unit=='pilot':
        import pilot
        pilot.build(['build']);return
    s=bpy.context.scene
    s.render.filepath='//../frames/1080/'+c.id+'/'
    s.frame_start=1;s.frame_end=c.frames
    s['shot']=c.slug;s['story_hour']=c.hour;s['global_in']=c.start;s['global_out']=c.end
    s['unit']=c.unit
    module=importlib.import_module(c.unit)
    module.take(c)
    s.frame_set(1)
    assert s.camera and s.camera.type=='CAMERA' and s.frame_end==c.frames,c.slug
    print('SET',c.id,c.frames,'objects',len(s.objects),'unique meshes',len(bpy.data.meshes),
          'unique vertices',sum(len(g.vertices) for g in bpy.data.meshes),flush=True)
    cine.set_quality(1920,26,True)
    save(destination or c.file)
def assemble(args):
    s=bpy.context.scene
    c=timeline.shot(args[1])
    if c.unit=='end':raise ValueError('片尾文字在合成时绘制')
    if args[0]=='candidate':
        if not args[2].isalnum():raise ValueError('候选版本名只能含字母与数字')
        return take(c,c.file.with_stem(c.id+'_'+args[2]))
    take(c)
    if args[0]=='build':return
    dest=ROOT/'review'/(args[2] if len(args)>2 else 'cut01')/c.id
    dest.mkdir(parents=True,exist_ok=True)
    order=list(map(int,args[3].split(','))) if len(args)>3 and args[3]!='-' else [1,1+c.frames//2,c.frames]
    width=int(args[4]) if len(args)>4 else 1280
    samples=int(args[5]) if len(args)>5 else 12
    for f in order:
        if f<1:f=c.frames+1+f
        cine.render(dest/f'{f:03d}.png',f,width,samples,True)
def roll(name,lens,stop,path,ts=None,rate=3):
    s=bpy.context.scene
    ob=cine.camera(name,lens,stop)
    n=s.frame_end
    keys=sorted({1,n,*range(-2,n+4,rate),*(ts or [])})
    for f in keys:
        u=(f-1)/(n-1);data=path(f,u)
        p,t,*args=data
        cine.aim(ob,p,t,f,*args)
    return ob
def track(c,a,b,target,target2=None,lens=45,stop=4.5,focus=None,roll=0,jitter=0):
    return cine.dolly((a,b),(target,target2 if target2 is not None else target),c.frames,lens,stop,focus,roll,jitter,c.slug)
def locked(c,p,t,lens=55,stop=4.2,focus=None):
    return cine.aim(cine.camera(c.slug,lens,stop),p,t,focus=focus)
def low_light(where,p,size,e=25,colour='ffddb7',aim=None):
    return cine.light('室内 / 灯下','AREA' if aim is not None else 'POINT',p,colour,e,size,look=aim,where=where)
def pace(a,b,pose=True):
    d=V(b)-V(a);q=atan2(d.x,-d.y)
    return q,d.length
