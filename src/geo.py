"""Metre-based mesh tools. All geometry remains editable in Blender."""
import math, os, sys, random, time, json
from math import pi,tau,sin,cos,atan2,radians,degrees,sqrt,exp,floor,ceil,acos,asin
from pathlib import Path
import bpy
from mathutils import Vector as V, Quaternion as Q, Euler, Matrix
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'assets'
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
ORIGIN=V((0,0,0))
def v(x=0,y=0,z=0):return V((x,y,z))
def clamp(x,a=0,b=1):return min(b,max(a,x))
def smooth(t):
    t=clamp(t)
    return (3-2*t)*t*t
def mix(a,b,t):return a+(b-a)*t
def bell(x,w=1):return exp(-(x/w)**2)
def polar(a,r=1,z=0):return v(r*cos(a),r*sin(a),z)
def rotz(t):return Q(Z,t)
def ortho(a):
    n=V(a).normalized()
    u=(Y if abs(n.y)<.9 else X).cross(n).normalized()
    return u,n.cross(u),n
def basis(a,tilt=0):
    u,w,n=ortho(a)
    return Matrix((u,w,n)).transposed().to_quaternion() @ rotz(tilt)
def curve(pts,splits=4):
    """Centripetal-like cubic interpolation with reflected ends."""
    p=[V(x) for x in pts]
    if len(p)<2:return p
    a=[p[0]*2-p[1]]+p+[p[-1]*2-p[-2]]
    q=[]
    for i in range(1,len(a)-2):
        r,s,t,u=a[i-1:i+3]
        for j in range(splits):
            k=j/splits
            q.append(s+.5*k*((t-r)+k*(2*r-5*s+4*t-u+k*(3*(s-t)+u-r))))
    return q+[p[-1]]
def arc(pts,f):
    d=(len(pts)-1)*clamp(f)
    i=min(int(d),len(pts)-2)
    return mix(pts[i],pts[i+1],d-i)
def layer(name,parent=None):
    c=bpy.data.collections.get(name)
    if c is None:
        c=bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c
def asset(name):
    return bpy.data.collections.new(name)
def link(obj,where=None):
    if isinstance(where,str):where=layer(where)
    (where if where is not None else bpy.context.scene.collection).objects.link(obj)
    return obj
def pose(o,p=(0,0,0),rot=None,scale=1,parent=None):
    if parent is not None:o.parent=parent
    o.location=p
    if isinstance(rot,Q):
        o.rotation_mode='QUATERNION';o.rotation_quaternion=rot
    elif rot is not None:o.rotation_euler=(0,0,rot) if isinstance(rot,(int,float)) else rot
    o.scale=(scale,)*3 if isinstance(scale,(int,float)) else scale
    return o
def empty(name,where=None,p=ORIGIN,rot=None,scale=1,parent=None):
    o=bpy.data.objects.new(name,None);o.empty_display_size=.16
    return pose(link(o,where),p,rot,scale,parent)
def put(data,name,where=None,p=ORIGIN,rot=None,scale=1,parent=None):
    if isinstance(data,bpy.types.Collection):
        ob=empty(name,where,p,rot,scale,parent)
        ob.instance_type='COLLECTION';ob.instance_collection=data
        return ob
    if isinstance(data,bpy.types.Object):data=data.data
    return pose(link(bpy.data.objects.new(name,data),where),p,rot,scale,parent)
def shade(color):
    if not isinstance(color,str):return tuple(color)[:3]
    c=bytes.fromhex(color.strip('#'))
    return tuple(((a/255+.055)/1.055)**2.4 if a>10 else a/3294.6 for a in c)
def channel(obj,prop,f,value,index=-1):
    try: setattr(obj,prop,value)
    except:
        if index==-1:raise
        getattr(obj,prop)[index]=value
    obj.keyframe_insert(data_path=prop,frame=f,index=index)
def linear(o):
    if not o.animation_data or not o.animation_data.action:return
    action=o.animation_data.action
    if hasattr(action,'fcurves'):curves=action.fcurves
    else:curves=[c for layer in action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves]
    for c in curves:
        for k in c.keyframe_points:k.interpolation='LINEAR'
def bevel(o,width=.015,segments=2,angle=.4,weighted=True):
    if width<=0:return o
    m=o.modifiers.new('圆角 · 接光','BEVEL');m.width=width;m.segments=segments;m.angle_limit=angle;m.harden_normals=True
    if weighted:
        m=o.modifiers.new('面权重','WEIGHTED_NORMAL');m.keep_sharp=True
    return o
class Mesh:
    __slots__=('verts','faces','materials','mats','indices','smooths','origin','orient','colors','uv','attributes')
    def __init__(self,origin=None,orient=None):
        self.verts=[];self.faces=[];self.materials=[];self.mats={}
        self.indices=[];self.smooths=[];self.origin=origin;self.orient=orient;self.colors=[];self.uv=[];self.attributes={}
    def mat(self,m):
        i=self.mats.get(m)
        if i is None:
            i=len(self.materials);self.mats[m]=i;self.materials.append(m)
        return i
    def points(self,coords):
        i=len(self.verts)
        if self.orient is None:
            if self.origin is None:self.verts.extend(coords)
            else:self.verts.extend(self.origin+V(p) for p in coords)
        elif self.origin is None:self.verts.extend(self.orient@V(p) for p in coords)
        else:self.verts.extend(self.origin+self.orient@V(p) for p in coords)
        return i
    def f(self,material,ids,sm=False):
        self.faces.append(tuple(ids));self.indices.append(self.mat(material));self.smooths.append(sm)
    def face(self,m,pts,sm=False):
        a=self.points(pts);self.f(m,range(a,len(self.verts)),sm)
    def grid(self,m,rows,wrap=False,sm=True,flip=False,caps=False):
        w=len(rows[0]);h=len(rows)
        if h<2 or w<2:return
        a=self.points(pt for row in rows for pt in row)
        i=self.mat(m)
        for j in range(h-1):
            b=a+j*w
            for k in range(w if wrap else w-1):
                x,y=b+k,b+(k+1)%w
                self.faces.append((x,x+w,y+w,y) if flip else (x,y,y+w,x+w))
        n=(w if wrap else w-1)*(h-1)
        self.indices.extend([i]*n);self.smooths.extend([sm]*n)
        if caps:
            self.f(m,range(a+w-1,a-1,-1));self.f(m,range(a+(h-1)*w,a+h*w))
    def box(self,m,p,size,rot=None):
        x,y,z=p
        a,b,c=(abs(t)*.5 for t in size)
        if min(a,b,c)<.000001:return
        if rot is not None:
            r=rotz(rot) if isinstance(rot,(float,int)) else rot
            h=V(p);i=self.points(h+r@v(x1,y1,z1) for z1 in (-c,c) for x1,y1 in ((-a,-b),(a,-b),(a,b),(-a,b)))
        else:
            i=self.points(((x-a,y-b,z-c),(x+a,y-b,z-c),(x+a,y+b,z-c),(x-a,y+b,z-c),
                           (x-a,y-b,z+c),(x+a,y-b,z+c),(x+a,y+b,z+c),(x-a,y+b,z+c)))
        self.faces.extend(((i+3,i+2,i+1,i),(i+4,i+5,i+6,i+7),(i,i+1,i+5,i+4),(i+1,i+2,i+6,i+5),(i+2,i+3,i+7,i+6),(i+3,i,i+4,i+7)))
        self.indices.extend([self.mat(m)]*6);self.smooths.extend([False]*6)
    def block(self,m,x0,x1,y0,y1,z0,z1):
        self.box(m,((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),(x1-x0,y1-y0,z1-z0))
    def beam(self,m,a,b,w,d=None,rot=0):
        a,b=V(a),V(b)
        self.box(m,(a+b)/2,(w,d or w,(b-a).length),basis(b-a,rot))
    def extrude(self,m,shape,direction,sm=False):
        p=[V(w) for w in shape];n=len(p)
        d=V(direction)
        s=sum(((p[j]-p[0]).cross(p[(j+1)%n]-p[0]) for j in range(1,n-1)),v())
        if s.dot(d)<0:p.reverse()
        self.grid(m,[p,[w+d for w in p]],wrap=True,sm=sm,caps=True)
    def cylinder(self,m,a,b,r,sides=10,r2=None,caps=True,sm=True):
        a,b=V(a),V(b)
        if (a-b).length<1e-6:return
        u,w,d=ortho(b-a)
        ring=[u*cos(tau*i/sides)+w*sin(tau*i/sides) for i in range(sides)]
        if r2 is None:r2=r
        self.grid(m,[[a+t*r for t in ring],[b+t*r2 for t in ring]],True,sm,caps=caps)
    def tube(self,m,path,r,sides=8,caps=True,sm=True,irregular=0):
        pts=[V(p) for p in path]
        a=pts[0];b=pts[-1]
        if len(pts)<2:return
        if isinstance(r,(float,int)):r=[r]*len(pts)
        ring=[]
        u,w,t=ortho(pts[1]-a)
        cs=[(cos(tau*j/sides),sin(tau*j/sides)) for j in range(sides)]
        for i,p in enumerate(pts):
            d=(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]).normalized()
            if d.length<.9:d=t
            u=(t.rotation_difference(d)@u).normalized()
            w=d.cross(u);t=d
            if irregular:
                row=[p+(u*ca+w*sa)*(r[i]*(1+irregular*(.58*cos(4*tau*j/sides+i*.16)+.33*sin(7*tau*j/sides-i*.063)+.3*sin(2*tau*j/sides)))) for j,(ca,sa) in enumerate(cs)]
            else:row=[p+(u*ca+w*sa)*r[i] for ca,sa in cs]
            ring.append(row)
        self.grid(m,ring,True,sm,caps=caps)
    def ball(self,m,p,r,around=10,levels=6,rot=None,sm=True):
        if isinstance(rot,(int,float)):rot=rotz(rot)
        if isinstance(r,(float,int)):r=(r,r,r)
        p=V(p)
        c=[(cos(tau*i/around)*r[0],sin(tau*i/around)*r[1]) for i in range(around)]
        rows=[]
        for j in range(1,levels):
            t=j*pi/levels
            row=[v(x*sin(t),y*sin(t),-r[2]*cos(t)) for x,y in c]
            rows.append([p+(rot@a if rot else a) for a in row])
        a=len(self.verts);self.grid(m,rows,True,sm)
        b=len(self.verts)-around
        h=rot@Z if rot else Z
        end=self.points([p-h*r[2],p+h*r[2]])
        for i in range(around):
            j=(i+1)%around
            self.f(m,(end,a+j,a+i),sm);self.f(m,(end+1,b+i,b+j),sm)
    def ring(self,m,p,axis,r,wire,segments=32,sides=7):
        a,b,n=ortho(axis);p=V(p)
        rows=[]
        for i in range(segments+1):
            d=cos(tau*i/segments)*a+sin(tau*i/segments)*b
            rows.append([p+d*(r+wire*cos(tau*j/sides))-n*(wire*sin(tau*j/sides)) for j in range(sides)])
        self.grid(m,rows,True)
    def lathe(self,m,p,profile,sides=24,rot=None,sm=True,caps=True):
        p=V(p)
        self.grid(m,[[p+(rot@polar(i*tau/sides,r,z) if rot else polar(i*tau/sides,r,z)) for i in range(sides)] for r,z in profile],True,sm,caps=caps)
    def join(self,other,p=ORIGIN,q=None,scale=1):
        p=V(p)
        k=self.points((p+(q@V(x) if q else V(x))*scale for x in other.verts))
        self.faces.extend(tuple(j+k for j in f) for f in other.faces)
        mp=[self.mat(m) for m in other.materials];self.indices.extend(mp[i] for i in other.indices);self.smooths.extend(other.smooths)
        self.colors.extend(other.colors);self.uv.extend(other.uv)
    def mesh(self,name):
        import mats
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.verts,[],self.faces)
        for m in self.materials:me.materials.append(mats.get(m))
        if self.faces:
            if len(self.materials)>1:me.polygons.foreach_set('material_index',np.asarray(self.indices,dtype=np.int32))
            if any(self.smooths):me.polygons.foreach_set('use_smooth',np.asarray(self.smooths,dtype=np.bool_))
        if self.colors:
            c=me.color_attributes.new('Tint','FLOAT_COLOR','POINT')
            arr=np.ones((len(self.verts),4),np.float32);arr[:,:3]=np.asarray(self.colors,dtype=np.float32)[:,:3]
            c.data.foreach_set('color',arr.ravel())
        if self.uv:
            uv=me.uv_layers.new(name='UVMap')
            ix=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',ix)
            uv.data.foreach_set('uv',np.asarray(self.uv,dtype=np.float32)[ix].ravel())
        for k,vals in self.attributes.items():
            a=me.attributes.new(k,'FLOAT','POINT')
            a.data.foreach_set('value',np.asarray(vals,dtype=np.float32))
        me.update()
        return me
    def done(self,name,where=None,p=ORIGIN,rot=None,scale=1,parent=None,edge=0):
        if not self.verts:return None
        ob=put(self.mesh(name),name,where,p,rot,scale,parent)
        if edge:bevel(ob,edge)
        return ob
def metric_scene():
    s=bpy.context.scene
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    s.render.fps=24;s.render.fps_base=1
    s.render.pixel_aspect_x=1;s.render.pixel_aspect_y=1
    s.render.film_transparent=False;s.render.use_file_extension=True
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.image_settings.compression=12
    s.render.engine='CYCLES';s.render.use_persistent_data=True
    s.render.resolution_percentage=100
    s.render.use_motion_blur=True;s.render.motion_blur_shutter=.48
    s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
    s.cycles.transmission_bounces=4;s.cycles.transparent_max_bounces=7
    s.cycles.sample_clamp_indirect=3.5;s.cycles.blur_glossy=.65
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_min_samples=4;s.cycles.adaptive_threshold=.07
    s.cycles.use_animated_seed=False;s.cycles.seed=547
    s.cycles.use_light_tree=True
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.dither_intensity=1
    return s
def use_device():
    s=bpy.context.scene
    prefs=bpy.context.preferences.addons['cycles'].preferences
    if os.environ.get('LJ_CPU')=='1':
        s.cycles.device='CPU'
        s.cycles.denoising_use_gpu=False
        return
    for t in ['OPTIX','CUDA','HIP','METAL','ONEAPI']:
        try:
            prefs.compute_device_type=t;prefs.refresh_devices()
            if not any(d.type==t for d in prefs.devices):continue
            for d in prefs.devices:d.use=d.type==t
            s.cycles.device='GPU'
            if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=True
            print('DEVICE:',[(d.type,d.name) for d in prefs.devices if d.use],flush=True);return
        except:continue
    s.cycles.device='CPU'
def open_camera():
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                a.spaces.active.region_3d.view_perspective='CAMERA'
                a.spaces.active.overlay.show_overlays=False
                a.spaces.active.clip_end=12000
                a.spaces.active.shading.color_type='MATERIAL'
                a.spaces.active.shading.light='STUDIO'
def font_outlines():
    """Keep sculpted lettering readable on systems without the drafting typeface."""
    objs=[o for o in bpy.data.objects if o.type=='FONT' and o.users_collection]
    if not objs:return
    poses=bpy.context.evaluated_depsgraph_get()
    changes=[]
    for ob in objs:
        mesh=bpy.data.meshes.new_from_object(ob.evaluated_get(poses),depsgraph=poses)
        mesh.name=ob.data.name+' / 字形'
        changes.append((ob,mesh))
    for ob,mesh in changes:
        name=ob.name;ob.name='保存前 / '+name
        obj=bpy.data.objects.new(name,mesh)
        for where in ob.users_collection:where.objects.link(obj)
        obj.parent=ob.parent
        obj.matrix_parent_inverse=ob.matrix_parent_inverse.copy()
        obj.matrix_basis=ob.matrix_basis.copy()
        obj['text']=ob.data.body
        obj['typeface']=ob.data.font.name
        obj.hide_render=ob.hide_render
        bpy.data.objects.remove(ob,do_unlink=True)
    for f in list(bpy.data.fonts):
        if f.filepath and f.filepath!='<builtin>' and f.users==0:bpy.data.fonts.remove(f)
def save(file,compress=True):
    file=Path(file)
    if os.environ.get('LJ_GENERATED')=='1' and file.parent==ROOT/'shots':
        file=file.with_suffix('.rebuilt.blend')
    file.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    font_outlines()
    open_camera()
    for i in bpy.data.images:
        if i.filepath and not i.packed_file:
            f=bpy.path.abspath(i.filepath,library=i.library)
            if Path(f).is_file() and not i.library:i.filepath=bpy.path.relpath(f,start=str(file.parent))
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=='FILE_BROWSER' and space.params:
                    space.params.directory=b'/'*225
                    space.params.directory=b'//'
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=compress,relative_remap=False)
    print('WRITTEN',file,flush=True)
