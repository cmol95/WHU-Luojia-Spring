"""Original student blocking, gait and accessory rigs on CC0 MakeHuman system geometry.
Distances in m, time in frames. Local forward = -Y, left = +X, +Z up.
Analytic two-link IK is baked into editable Blender armatures, including planted soles."""
from geo import *
from dataclasses import dataclass
from functools import lru_cache
import proxy,mats,cine
from scatter import breeze
@dataclass(frozen=True)
class Casting:
    name:str
    sex:str
    stature:float
    uniform:str
    haircut:str
    jacket:str
    bottom:str
    shoe:str='shoes05'
    pack:str=''
    tint:str='201714'
    bias:tuple=(.12,.043,.067)
    glasses:bool=False
    brow:str='eyebrow001'
    style:float=.75
    width:float=1
    fingers:bool=False
    sleeping:bool=False
    sports:int=0
    clubshirt:bool=False
    spring_canvas:bool=False
F='female';M='male'
CAST=[
 Casting('晴',F,1.649,'male_casualsuit01','ponytail01','db9f46','344664',pack='d2c3a8',glasses=False,width=1.025),
 Casting('林',M,1.794,'male_casualsuit05','short01','22364d','4c5361','shoes06','283e43',bias=(.04,.055,.121),width=1.025),
 Casting('舒',F,1.686,'female_casualsuit01','bob01','f4e8d5','385c7a','shoes05','365363',glasses=True,width=1.086),
 Casting('晨',M,1.781,'male_casualsuit01','short04','386359','433e3e','shoes05','a57b4c',glasses=True),
 Casting('河',M,1.739,'male_casualsuit06','short03','e6edef','42658a','shoes06','',bias=(.201,.007,.168)),
 Casting('乔',F,1.621,'male_casualsuit03','braid01','b9ccc9','364256','shoes05','',width=1.066),
 Casting('辛',F,1.674,'male_casualsuit01','long01','9b4544','282e39','shoes04','34343b',bias=(.187,.013,.023),glasses=True),
 Casting('凌',M,1.848,'male_casualsuit02','short02','595874','946d54','shoes05','56443a',width=1.081),
 Casting('枫',M,1.806,'male_casualsuit03','short01','aaa392','405468','shoes01','',bias=(.04,.116,.124)),
 Casting('佳',F,1.677,'male_casualsuit05','bob02','b7bdd5','435267','shoes05','84573d',tint='33241c',width=1.052),
 Casting('露',F,1.601,'female_casualsuit01','ponytail01','98b8bb','485674','shoes05','',bias=(.08,.19,.01),style=.94,width=1.079),
 Casting('竹',M,1.754,'male_casualsuit01','short03','395985','272b2f','shoes02','c2a178',bias=(.15,.102,.043),glasses=True),
 Casting('北',F,1.651,'male_casualsuit01','bob01','f7ebd4','495a75','shoes05','864c3b',width=1.066),
 Casting('磊',M,1.767,'male_casualsuit05','short04','655950','524e4a','shoes04','34373f',glasses=True),
 Casting('文',F,1.68,'male_casualsuit03','ponytail01','cec1ac','454247','shoes05','433836',width=1.058),
 Casting('清',M,1.806,'male_casualsuit06','short04','984340','353334','shoes05',bias=(.17,.006,.28)),
]
def member(key):
    if isinstance(key,Casting):return key
    if isinstance(key,int):return CAST[key%len(CAST)]
    return next(x for x in CAST if x.name==key)
def human_mat(spec,key,lod):
    slot=('人物',spec.name if key in (spec.uniform,spec.haircut) or spec.spring_canvas and key==spec.shoe else '合用',key,min(2,lod))
    if slot in mats.CACHE:return mats.CACHE[slot]
    cloth=key==spec.uniform
    hair=key==spec.haircut
    skin=key in (F,M)
    shoe=key==spec.shoe
    m,n=mats.make('书院 · '+key+' / '+slot[1],spec.jacket if cloth else 'b37d59' if skin else '271f1b')
    textures=proxy.surface(key)
    tex=n.tex(textures['diffuseTexture'],None,False,False)
    c=tex.outputs[0];a=tex.outputs[1];bump=None;props={}
    surface=n.n('Attribute',attribute_name='rest_xyz').outputs['Vector']
    rough=.595
    if skin:
        c=n.tint(c,(.995,.837,.728))
        rough=.53
        if lod==0:props={'Subsurface Weight':.111,'Subsurface Scale':.003,'Subsurface Radius':(1,.59,.31)}
    if cloth:
        # Local pattern shading follows the folds, with an authored dye on each garment.
        gray=n.n('RGBToBW');n.wire(c,gray.inputs[0])
        pattern=n.ramp(gray.outputs[0],.012,.46,.627,1.62)
        body=n.tintattr();dyed=n.tint(body,pattern)
        if '02' in key or '04' in key or '06' in key or spec.sex==F and key=='female_casualsuit01':c=dyed
        else:c=n.mix(c,dyed,spec.style)
        if spec.style<0:c=body
        rough=.782
        if lod<2:props.update({'Sheen Weight':.147,'Sheen Roughness':.62})
        if lod<2 and 'aomapTexture' in textures:c=n.tint(c,n.tex(textures['aomapTexture'],None,True,False).outputs[0],.47)
        if lod==0 and 'normalmapTexture' in textures:
            im=n.tex(textures['normalmapTexture'],None,True,False)
            nm=n.n('NormalMap');n.connect(nm,{'Color':im.outputs[0],'Strength':.55});bump=nm.outputs[0]
        if spec.clubshirt:
            from sportswear import ink
            c=ink(n,c,surface)
        if spec.sports:
            from spikes import stripes
            c=stripes(n,c,surface,spec)
        if lod==0:
            f=n.noise(surface,494,2,.57)
            bump=n.bump(f,.000175,.25,bump)
    if shoe:rough=.67
    if shoe and spec.spring_canvas:
        # Warmer cotton on the uppers, a muted green sock and a little dirt
        # at the welt. The tread keeps its own texture and roughness.
        z=n.split(surface)[2]
        cotton=n.mix((.773,.812,.713),(.845,.622,.389),n.ramp(z,.025,.081))
        cotton=n.mix(cotton,(.251,.517,.381),n.ramp(z,.105,.112))
        c=n.tint(c,cotton)
        rough=.72
    if hair:
        gray=n.n('RGBToBW');n.wire(c,gray.inputs[0])
        c=n.tint(spec.tint,n.ramp(gray.outputs[0],.012,.43,.27,3.35))
        f=n.noise(n.scale(surface,(2306,2461,137)),1,3,.57,.083)
        bump=n.bump(f,.000546,.311)
        rough=.646;props.update({'Sheen Weight':.019,'Specular IOR Level':.211})
    if 'poly' in key:
        rough=.223;props.update({'Coat Weight':.51,'Coat Roughness':.119})
    if key.startswith('eyebrow'):c=n.tint(c,(.42,.31,.32))
    if spec.sleeping and skin:
        cells=n.noise(surface,1327,2,.579)
        c=n.tint(c,n.ramp(cells,.22,.88,.901,1.102));rough=.513
        bump=n.bump(cells,.000097,.462)
    if spec.sleeping and key.startswith('eye'):c=n.mix(c,'765643',.371)
    shader=n.pbr(c,rough,nrm=bump,**props)
    if hair or key.startswith(('eyebrow','eyelashes')) or 'poly' in key:
        alpha=n.ramp(a,.03,.86,0,1,'SMOOTHSTEP')
        if lod>=1:alpha=n.math('GREATER_THAN',a,.32)
        if spec.sleeping and key.startswith('eye'):alpha=n.mul(alpha,.686)
        shader=n.blend(n.shader('BsdfTransparent',Color='ffffff'),shader,alpha)
    n.output(shader)
    return mats.define(slot,m)
def solid_loops(name,x,fc,uv,mat,cols=None):
    me=bpy.data.meshes.new(name)
    me.from_pydata(x.tolist(),[],fc)
    me.materials.append(mat)
    attr=me.attributes.new('rest_xyz','FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',np.asarray(x,dtype='f').ravel())
    me.polygons.foreach_set('use_smooth',np.ones(len(fc),np.bool_))
    u=me.uv_layers.new(name='UVMap')
    u.data.foreach_set('uv',uv.astype(np.float32).ravel())
    if cols is not None:
        c=me.color_attributes.new('Tint','FLOAT_COLOR','POINT')
        colors=np.ones((len(x),4),np.float32);colors[:,:3]=cols
        c.data.foreach_set('color',colors.ravel())
    me.update();return me
@lru_cache(maxsize=40)
def fitted(spec,lod):
    joints,parts,labels=proxy.prepare(spec.sex,(spec.uniform,),spec.shoe,spec.haircut,spec.brow,'eyelashes01',spec.stature,spec.bias,spec.fingers)
    if spec.sleeping:
        from windowseat import style
        style(spec,joints,parts)
    height=spec.stature
    def j(k):return joints[k][0]
    rest={}
    def linkbs(nm,k,k1=None):
        b=j(k1) if k1 else joints[k][1]
        rest[nm]=(V(j(k)),V(b))
    linkbs('pelvis','root','spine05');linkbs('waist','spine05','spine03');linkbs('chest','spine03','neck01')
    linkbs('neck','neck01','head');linkbs('head','head')
    for side in ['.L','.R']:
        for nm,first,last in [('thigh','upperleg01','lowerleg01'),('shin','lowerleg01','foot'),('foot','foot','toe2-1'),('arm','upperarm01','lowerarm01'),('fore','lowerarm01','wrist'),('palm','wrist','finger3-1'),('digits','finger3-1','finger3-3'),('thumb','finger1-1','finger1-3')]:
            linkbs(nm+side,first+side,last+side)
    if spec.fingers:
        for key in labels:
            if key.startswith('finger'):linkbs(key,key)
    out=[]
    if spec.haircut=='ponytail01':
        pivot=V(j('head'))+v(0,.119,.073)
        rest['tail']=(pivot,pivot-.152*Z)
        labels=labels+['tail']
    if spec.haircut in ('long01','braid01'):
        p=V(j('head'))+v(0,.09,-.093)
        rest['drape']=(p,p-.217*Z)
        rest['ends']=(p-.217*Z,p-.489*Z)
        labels=labels+['drape','ends']
    hip=j('upperleg01.L')[2]
    for name,(x,fc,uv,w) in parts.items():
        if name=='teeth_base' and lod>=1:continue
        if lod>=2 and name.startswith('eyelashes'):continue
        c=None
        if spec.haircut=='ponytail01':
            w=np.pad(w,((0,0),(0,1)))
            if name=='ponytail01':
                coef=np.clip((x[:,1]-j('head')[1]-.081)/.044,0,1)*np.clip((j('head')[2]+.092-x[:,2])/.122,0,1)
                w[:,labels.index('head')]=1-coef;w[:,-1]=coef
        if 'drape' in rest:
            w=np.pad(w,((0,0),(0,2)))
            if name==spec.haircut:
                fall=j('head')[2]-x[:,2]
                def curve0(x):
                    x=np.clip(x,0,1);return x*x*(3-2*x)
                a=curve0((fall-.046)/.136);b=curve0((fall-.216)/.194)
                w[:,labels.index('head')]=1-a;w[:,-2]=a-b;w[:,-1]=b
                x[:,1]+=.019*a+.018*b
        if name==spec.uniform:
            # Detect disconnected garment islands by face connectivity. Jeans and jackets
            # can overlap in height, so a hard world-space colour cutoff would leave a belt.
            parent=np.arange(len(x)).tolist()
            def root(i):
                while i!=parent[i]:parent[i]=parent[parent[i]];i=parent[i]
                return i
            for face in fc:
                r=root(face[0])
                for k in face[1:]:parent[root(k)]=r
            island=np.array([root(i) for i in range(len(x))])
            c=np.zeros_like(x)
            for i in np.unique(island):
                a=island==i
                top=np.mean(x[a,2])>hip+.026
                if np.max(x[a,2])>hip+.193:top=True
                c[a]=shade(spec.jacket if top else spec.bottom)
                if top and spec.width!=1:
                    x[a,0]*=spec.width;x[a,1]*=spec.width
            # Give trouser ankles a little more clearance over the collar of trainers.
            if spec.sports:
                coef=np.clip((.246-x[:,2])/.156,0,1)
                x[:,2]+=.052*coef
            elif spec.shoe=='shoes05':
                coef=np.clip((.21-x[:,2])/.125,0,1)
                x[:,2]+=.043*coef
            if name=='male_casualsuit01':
                # UV islands separate trousers from shirt even when the geometry shares a belt line.
                yx=np.asarray([i for f in fc for i in f])
                mask=(uv[:,0]>.358)&(uv[:,0]<.719)
                count=np.bincount(yx,minlength=len(x))
                ids=(np.bincount(yx,weights=mask,minlength=len(x))>count*.49)&(x[:,2]<hip+.117)
                c[:]=shade(spec.jacket);c[ids]=shade(spec.bottom)
            # Soft elbow crease and hem tension.
            if name.startswith('male_casual'):
                zone=np.clip((hip+.15-x[:,2])/.163,0,1)
                x[:,1]+=.0032*zone*np.sin(x[:,0]*48.+x[:,2]*57.2)
                x[:,0]+=.0035*zone*np.sin(x[:,2]*87.+x[:,1]*26.2)
        elif name==spec.shoe:
            if spec.sports:
                import spikes
                m,sw=spikes.build(spec,x,rest,labels)
                out.append((name,m,sw))
                continue
            # A low-cut trainer's sock stays inside the cuff of the trousers.
            for side in [-1,1]:
                i=(x[:,0]*side>0)&(x[:,2]>.114)
                ankle=rest['foot.L' if side>0 else 'foot.R'][0]
                k=np.clip((x[i,2]-.114)/.084,0,1)
                x[i,0]-=(x[i,0]-ankle.x)*.109*k
                x[i,1]-=(x[i,1]-ankle.y)*.13*k
        material=human_mat(spec,name,lod)
        m=solid_loops(spec.name+' / '+name,x,fc,uv,material,c)
        out.append((name,m,w))
    return rest,out,labels
def identity():
    return Q((1.,0.,0.,0.))
def align(a,b,pole_a=None,pole_b=None):
    a=V(a).normalized();b=V(b).normalized()
    if pole_a is None:return a.rotation_difference(b)
    L=a.cross(V(pole_a));R=b.cross(V(pole_b))
    if L.length<.0001 or R.length<.0001:return a.rotation_difference(b)
    L.normalize();R.normalize()
    A=Matrix((a,L,L.cross(a))).transposed()
    B=Matrix((b,R,R.cross(b))).transposed()
    return (B@A.transposed()).to_quaternion()
def ik(a,b,c,A,C,pole):
    direct=C-A
    la=(a-b).length;lb=(b-c).length
    d=clamp(direct.length,abs(la-lb)+.0002,la+lb-.0002)
    n=direct.normalized()
    if n.length<.5:n=Z.copy()
    C=A+n*d
    t=(d*d+la*la-lb*lb)/(2*d)
    s=sqrt(max(.0,la*la-t*t))
    knee=(pole-n*pole.dot(n)).normalized()
    if knee.length<.9:knee=ortho(n)[0]
    B=A+n*t+knee*s
    return B,C
def place_rig(spec,where,p,angle,lod):
    rest,parts,labels=fitted(spec,lod)
    arm=bpy.data.armatures.new(spec.name+' / 骨骼')
    arm.display_type='OCTAHEDRAL'
    ob=put(arm,spec.name+' / 表演',where,p,angle)
    ob.show_in_front=False
    view=bpy.context.view_layer
    view.objects.active=ob;ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for k,(a,b) in rest.items():
        bone=arm.edit_bones.new(k);bone.head=a;bone.tail=b;bone.use_deform=True
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.select_set(False)
    for key,m,w in parts:
        garment=put(m,spec.name+' / '+key,where,parent=ob)
        if len(m.vertices[0].groups)==0 and not m.get('bound'):
            for j,nm in enumerate(labels):
                vg=garment.vertex_groups.new(name=nm)
                values=np.round(w[:,j]*250).astype(int)
                for val in np.unique(values):
                    if val>0:vg.add(np.flatnonzero(values==val).tolist(),val/250,'REPLACE')
            m['bound']=True
        # Vertex group definitions live on Mesh in 5.x. Also work for older versions.
        if not garment.vertex_groups:
            for k in labels:garment.vertex_groups.new(name=k)
        mod=garment.modifiers.new('蒙皮 · 双四元数','ARMATURE')
        mod.object=ob;mod.use_deform_preserve_volume=True
        if lod<1 and key in ('female','male',spec.uniform,spec.shoe):
            sub=garment.modifiers.new('轮廓细分','SUBSURF');sub.render_levels=1;sub.levels=1
    return ob,rest


class Steps:
    """Indexed shoe centres, not points on a continuous ramp. One new plant each beat."""
    def __init__(self,route=None,stride=.626):
        self.path=route;self.stride=stride
    def target(self,i):
        if self.path is not None:
            if i<0:return self.path[0][0]+i*self.stride,self.path[0][1]
            if i>=len(self.path):return self.path[-1][0]+(i-len(self.path)+1)*self.stride,self.path[-1][1]
            return self.path[i]
        return (self.stride*i,0.)
    def at(self,t):
        i=floor(t);a,h=self.target(i);b,z=self.target(i+1)
        return mix(a,b,t-i),mix(h,z,t-i)
    def climb(self,t):
        a,h=self.at(t-1.2);b,z=self.at(t+1.2)
        return clamp((z-h)/.338,-1,1)
    def ankle(self,t,sign,base,run=False,sole=None):
        if getattr(self,'drive',None) is not None:return self.drive.ankle(t,sign,base,run,sole)
        u=(t-(sign<0))%2;i=round(t-u)
        a,h=self.target(i);b,z=self.target(i+2)
        step=clamp((z-h)/.16,-1,1)
        support=.76 if run else 1.136
        tx=clamp((u-support)/(2-support))
        up=max(step,0);down=-min(0,step)
        # Downhill, get the heel beyond the nosing before the ankle descends.
        # On the way up, lift the toe first and delay the forward swing.
        ease=smooth((tx-.219*up)/(1-.287*up-.277*down))
        if getattr(self,'midshift',False):
            a0=.219*up+.056*(1.-up)
            b0=.932*up+.723*down+.944*(1.-up-down)
            ease=smooth((tx-a0)/(b0-a0))
        neutral=0.
        if sole is not None:sole,neutral=sole
        offset=.06 if sole is None else -float((sole[:,1].min()+sole[:,1].max())*.5)+.004
        if b-a<.61:offset+=.011*(1-2*down)
        offset-=.008*down
        d=mix(a,b,ease)-offset
        pin=getattr(self,'pin',False)
        if pin:
            # Both ends of a swing must agree with the next support phase, including on landings.
            offset2=.06 if sole is None else -float((sole[:,1].min()+sole[:,1].max())*.5)+.004
            next_d,next_z=self.target(i+4)
            dp2=clamp((z-next_z)/.16,0.,1.)
            if getattr(self,'midshift',False):next_pitch=clamp(abs(z-next_z)/.16)
            if next_d-b<.61:offset2+=.011*(1-2*dp2)
            offset2-=.008*dp2
            d=mix(a-offset,b-offset2,ease)
        # A gently rolling heel strike and push-off, followed by a higher arch on stairs.
        swing=max(0,sin(pi*tx))
        pitch=(-.171+.102*abs(step))*(1-smooth(u/.263)) if u<support else 0
        if u<support:pitch+=(.405 if not run else .773)*smooth((u-support+.361)/.361)
        else:
            pitch=(.412 if not run else .773)*(1-smooth(tx/.613))-(.17-.10*abs(step))*smooth((tx-.688)/.312)
            pitch+=.137*sin(pi*tx)+(.58 if run else .043)*sin(pi*tx)**2
        if pin and u>=support:
            pitch+=(.102*(next_pitch if getattr(self,'midshift',False) else dp2)-.102*abs(step))*smooth((tx-.68)/.31)
        z0=mix(h,z,smooth(tx*(1+.46*up))) if z>=h else mix(h,z,smooth((tx-.24*down)/(1-.24*down)))
        z0+=swing**1.77*(.073+.067*abs(step)+(.211 if run else 0.))
        z0+=up*.064*sin(pi*min(1,2*tx))
        if pin:swing=swing**1.81
        yaw=sign*(.057+.028*swing)
        support_pt=v(0,-.164 if pitch>0 else .052,-base.z)
        q=rotz(yaw)@Q(X,pitch+neutral)
        at=v(sign*(.069+.023*swing),-d,z0+base.z)
        if sole is not None:
            zaxis=np.array((0,sin(pitch),cos(pitch)))
            z_values=sole@zaxis
            i=int(z_values.argmin())
            support_pt=V(sole[i])
            pivot=(support_pt-Q(X,pitch)@support_pt)
            pivot.z=-float(z_values[i])-base.z
            # Use a fixed pivot at full roll to avoid chatter as the contact patch changes.
            pivot.y=(float((sole[:,1].min() if pitch>0 else sole[:,1].max()))*(1-cos(pitch))-base.z*sin(pitch))
            if pin:
                # No slip for any smooth shoe profile. With rotation theta, the horizontal
                # derivative of a ground point is minus its vertical distance from the ankle.
                # Integrate the lower support function instead of rotating about a fixed toe.
                if not hasattr(self,'roll_cache'):self.roll_cache={}
                if id(sole) not in self.roll_cache:
                    vals=np.linspace(-.4,1.2,257)
                    h=np.array([(sole[:,1]*sin(a)+sole[:,2]*cos(a)).min() for a in vals])
                    integral=np.r_[0.,((h[:-1]+h[1:])*.003125).cumsum()]
                    self.roll_cache[id(sole)]=(vals,integral-integral[64])
                grid,disp=self.roll_cache[id(sole)]
                pivot.y=float(np.interp(pitch,grid,disp))
            at+=rotz(yaw)@pivot if pin else pivot
        else:at+=support_pt-Q(X,pitch)@support_pt
        return at,q
def stair_path(start_y=2.9,stop=52.,reverse=False):
    import dorm
    raw=[(y,z) for y,z,d in dorm.tread_data()]
    route=[]
    for i,(y,z) in enumerate(raw):
        if i>0:
            py,pz=raw[i-1]
            if y-py>.602:
                n=max(2,round((y-py)/.539))
                for j in range(1,n):route.append((mix(py,y,j/n),pz))
        route.append((y,z))
    while route[-1][0]<max(53.,stop):route.append((route[-1][0]+.548,dorm.TOP))
    if not reverse:seq=[(y,z) for y,z in route if y>=start_y and y<=stop]
    else:seq=[(-y,z) for y,z in reversed(route) if y<=start_y and y>=stop]
    route=Steps(seq,.554)
    # A landing adjacent to a short flight can have a very different depth. Use
    # the constructed nosing, including on the two narrow flights above the gallery.
    widths={round(y,5):d for y,z,d in dorm.tread_data()}
    bounds={}
    for i,((a,h),(b,k)) in enumerate(zip(seq,seq[1:])):
        if abs(k-h)<.002:continue
        c=b if k>h else a
        w=widths.get(round(abs(c),5),.332)
        bounds[i]=c+.5*w*(1 if h>k else -1)
    route.boundaries=bounds
    return route
def pose_actor(rest,t,phase,move='walk',path=None,gesture='',look=0.,breath=1.,chair=.452,custom=None,soles=None,performance=None):
    """Absolute positions & world rotations in actor-local space. No motion skates the foot
    during the support interval. A gait phase advances by 1 at each alternate footfall."""
    def j(k):return rest[k][0]
    def rel(k,dst):return j(k)-j(dst)
    data={};gesture=gesture or ''
    hip0=0.5*(j('thigh.L')+j('thigh.R'))
    height=rest['head'][1].z
    scale=height/1.73
    weight=0;cycle=phase
    feet={};steep=0;run=move=='run'
    stride=move in ('walk','stairs','run')
    # Match the breathing clock between takes of a single seated gesture.
    if move in ('sit','pier') and custom and 'seconds' in custom:t=custom['seconds']
    sway=sin(t*1.42+1.5)*.011*breath
    signcycle=cos(pi*phase)
    sidestep=.025*sin(pi*phase)
    breathe=.0023*sin(t*2.857+2.4)
    sitting=move in ['sit','sleep','pier','read','cycle']
    if performance is not None:
        capture,sample=performance
        phase,markers,pos,pelvis,feet,torso=sample
        steep=markers['incline']
    elif stride:
        if path is None:path=Steps(stride=.68)
        steep=path.climb(phase)
        speed,z=path.at(phase-.51)
        current=phase%1
        settle=(-.027-.021*cos(current*tau)) if not run else (-.071-.042*cos((current-.312)*tau))
        pos=v(sidestep,-speed,z+hip0.z+settle-.028*max(0,steep))
        pelvis=rotz((-.076 if not run else -.148)*signcycle)@Q(Y,.025*sin(pi*phase))@Q(X,.038+steep*.051)
        # Clamp the pelvis against available reach of both legs including a toe push-off.
        for sign,side in [(1,'.L'),(-1,'.R')]:
            U,L,F=[j(k+side) for k in ('thigh','shin','foot')]
            foot=path.ankle(phase,sign,F,run,None if soles is None else soles[side])
            feet[side]=foot
            hip=pos+pelvis@(U-hip0)
            a,b=(L-U).length,(F-L).length
            maxreach=(a+b)*.996
            runxy=foot[0]-hip;runxy.z=0.
            maxheight=sqrt(max(.0001,maxreach**2-runxy.length_squared))
            pos.z-=max(0.,hip.z-foot[0].z-maxheight)
        torso=rotz(.103*signcycle+.009*sin(phase*3.1))@Q(Y,.013*sin(pi*phase))@Q(X,(.037+.158*steep if not run else .239)+.018*cos(tau*phase))
    elif sitting:
        lean={'sit':.069,'pier':.184,'read':.272,'sleep':.776,'cycle':.605}[move]
        if custom and move=='sit' and 'dining' in custom:lean=custom['dining']
        if move=='pier' and custom and 'shore' in custom:
            ii=custom['shore'];lean=(.123,.394,.229)[ii]+(.023,.046,-.016)[ii]*sin(1.087*t+ii)
        pos=v(.0,.0,chair+.109*scale+sway*.05)
        pelvis=Q(X,.028)
        torso=rotz(.046*sin(.64*t))@Q(X,lean+breathe*.91)@Q(Y,sway*.38)
        for sign,side in [(1,'.L'),(-1,'.R')]:
            sc=sign*scale
            pt=v(.143*sc,-.403*scale+.074*sc,j('foot'+side).z)
            q=rotz(sign*.11)
            if move=='sit' and custom and 'footdeck' in custom:
                pt.z+=custom['footdeck']
            if move=='sit' and custom and 'seat_feet' in custom:
                pt,q,_=custom['seat_feet'][side]
            if move=='pier':
                profile=custom.get('shore',0) if custom else 0
                a=sin(t*(1.37+profile*.265)+sign*(1.77-profile*.163))
                amp=(.079,.048,.094)[profile]
                pt.y=-.495*scale+amp*a;pt.z=chair-.295*scale+.353*amp*a
                q=q@Q(X,.377-.089*a)
            elif move=='cycle':
                crank=tau*phase+(pi if sign<0 else 0)
                pt=v(.13*sc,-.135*scale+.164*cos(crank),chair-.501*scale+.164*sin(crank))
                q=Q(X,.21+.159*cos(crank))
                if custom and 'feet' in custom:pt,q=custom['feet'][side]
            feet[side]=(pt,q)
    else:
        weight=sin(t*.83)*.012+.013
        pos=hip0+v(weight,-.012,-.014+sway*.17)
        pelvis=Q(Y,.031+sway)
        torso=Q(Y,-.032+sway)@Q(X,.036+sway*.6)@rotz(sway+.063*sin(t*.47))
        if custom and 'balance' in custom:
            shift,lean,turn=custom['balance']
            pos+=V(shift);torso=rotz(turn)@Q(X,lean)@torso
            pelvis=rotz(.34*turn)@Q(X,.29*lean)@pelvis
        for sign,side in [(1,'.L'),(-1,'.R')]:
            feet[side]=(v(sign*.112,.041*sign,j('foot'+side).z),rotz(sign*.147))
    if custom and 'carry_lean' in custom:torso=torso@Q(X,custom['carry_lean']*max(0,-steep))
    if move=='pier':
        import pier_gesture as pg
        if pg.last(custom):torso=pg.thorax(custom,t,torso,breathe)
    sleeping=custom.get('resting') if move=='sleep' and custom else None
    if sleeping:
        # Retain the leg solve. Respiratory motion in the upper spine only.
        pos.z=chair+sleeping['offset']
        torso=sleeping['rib'];pelvis=sleeping['hips']
    def entry(name,p,q):
        data[name]=(V(p),q.copy())
    entry('pelvis',pos+pelvis@(j('pelvis')-hip0),pelvis)
    waist=sleeping['spine'] if sleeping else pelvis.slerp(torso,.565)
    waistp=pos+pelvis@(j('waist')-hip0)
    entry('waist',waistp,waist)
    chestp=waistp+waist@rel('chest','waist')
    entry('chest',chestp,torso)
    neckp=chestp+torso@rel('neck','chest')+Z*breathe
    if isinstance(look,(float,int)):yaw=look;tilt=.081+steep*.095
    else:yaw,tilt=look[:2]
    if performance is not None:
        if steep<0:tilt+=(-steep)*(max(.024,.32-tilt)+.043*cos(.93*phase+capture.rhythm))
        else:tilt+=.043+.029*steep+.026*sin(phase*.814+capture.rhythm)
    angle={'sleep':1.311,'read':.562,'cycle':.146}.get(move,tilt)
    if gesture=='camera':angle=.029
    if gesture in ('phone','book'):angle+=.206
    head=rotz(yaw+.043*sin(.803*t)+.019*cos(2.054*t))@Q(Y,.017*sin(1.26*t))@Q(X,angle+.016*sin(1.76*t))
    if performance is not None:head=capture.orient_head(head,markers)
    if move=='sleep':head=sleeping['face'] if sleeping else rotz(-.785)@Q(Y,.316)@Q(X,1.387)
    if sleeping:neckp-=Z*breathe
    neck=torso.slerp(head,.596)
    headp=neckp+neck@rel('head','neck')
    entry('neck',neckp,neck);entry('head',headp,head)
    if custom and 'pose' in custom:custom=custom['pose'](headp,head,chestp,torso)
    if 'tail' in rest:
        hair=head@Q(X,.28+.087*sin(phase*tau-.53))@Q(Y,.088*sin(phase*pi+.3))
        if performance is not None:
            side=.41 if capture.pack else .011
            bounce=.236 if run else .090
            hair=head@Q(X,.255+bounce*sin(phase*tau-.733)+.023*sin(phase*2.1))@Q(Y,side+.124*sin(phase*pi-.64))
        entry('tail',headp+head@rel('tail','head'),sleeping['tail'] if sleeping else hair)
    if 'drape' in rest:
        # The ends respond to the upper back and gravity, independently of a nod.
        t0=phase*pi if stride else t*1.142
        drive=.025 if stride else .011
        start=torso.slerp(head,.237)@Q(X,.018+drive*cos(2*t0-1.125))@Q(Y,drive*sin(t0-.86))
        end=torso.slerp(identity(),.42)@Q(X,drive*cos(2*t0-1.751))@Q(Y,drive*1.7*sin(t0-1.281))
        cap=headp+head.slerp(torso,.519)@rel('drape','head')
        entry('drape',cap,start);entry('ends',cap+start@rel('ends','drape'),end)
    for sign,side in [(1,'.L'),(-1,'.R')]:
        U,L,F=[j(k+side) for k in ('thigh','shin','foot')]
        hip=pos+pelvis@(U-hip0)
        foot,q=feet[side]
        bend=v(sign*(.173 if sitting else .059),-1,.051)
        if move=='sit' and custom and 'seat_feet' in custom:
            bend=custom['seat_feet'][side][2]
        knee,foot=ik(U,L,F,hip,foot,bend)
        qa=align(L-U,knee-hip,X,X)
        ql=align(F-L,foot-knee,X,X)
        entry('thigh'+side,hip,qa);entry('shin'+side,knee,ql);entry('foot'+side,foot,q)
        A,B,C=[j(k+side) for k in ('arm','fore','palm')]
        sho=chestp+torso@(A-j('chest'))
        la,lb=(A-B).length,(B-C).length
        curve1=sign*cos(pi*(cycle-.015))
        swing1=curve1*(.232 if steep>.05 else .303)
        upper=(.31 if run else .077)+(swing1*(2.2 if run else 1)) if stride else .09+.022*sin(1.36*t+sign)
        lower=upper-(1.19 if run else .323+.091*(1-curve1))
        dir1=v(sign*((.287 if scale<.997 else .252)+.047*bell(curve1-.19,.43)),sin(upper),-cos(upper)).normalized()
        dir2=v(sign*((.083 if scale<.997 else .048)+.043*bell(curve1-.19,.43)),sin(lower),-cos(lower)).normalized()
        elbow=sho+torso@dir1*la
        wrist=elbow+torso@dir2*lb
        grip=.543+.119*sin(t*2);wangle=0.;target=None;pole=v(sign*.63,.47,-1.04)
        if performance is not None:
            elbow,wrist=capture.arm(sign,markers,side,sho,la,lb,torso)
            if gesture=='adjust' and sign>0:
                elbow,wrist=capture.adjust(elbow,wrist,sho,chestp,torso,A,B,C,markers)
            grip=.415+.041*sin(phase*pi*sign+.12) if not run else .855
        if sitting:
            target=pos+v(.167*sign,-.286*scale,.134)
            if move=='sit' and custom and 'knees' in custom:
                pos0=custom['knees'][int(sign<0)]
                target=mix(hip,knee,pos0)+v(.013*sign,-.008,.123*scale+custom.get('lap'+side,.0))
                pole=v(sign*.43,.512,-.553)
                grip=.212
            elif move=='pier':
                # Wrists follow the thighs even when the swinging feet lift the knees.
                profile=custom.get('shore',0) if custom else 0
                t0=((.563,.751),(.813,.698),(.751,.584))[profile][0 if sign>0 else 1]
                rest_ht=((.1321,.1095),(.1182,.1306),(.1166,.1377))[profile][0 if sign>0 else 1]
                if profile==0 and sign<0:t0=.336;rest_ht=.148
                if profile==2 and sign<0:rest_ht+=.00508*cos(1.9*t-.094)-.00061
                target=mix(hip,knee,t0)+v(.02*sign,-.004,rest_ht*scale)
                pole=v(sign*(.677,.447,.613)[profile],(.681,.587,.762)[profile],-.351)
                grip=.238
                if pg.prop(custom,sign):
                    target=pg.prop_target(custom);pole=v(.41,.891,-.071);grip=.041
                elif custom:target.z+=pg.support(custom,sign,t)
            elif move=='read':target=pos+v(sign*.128,-.352*scale,.226)
            elif move=='sleep':target=pos+v(sign*.061,-.435*scale,.239+sign*.038)
            elif move=='cycle':target=pos+v(sign*.261,-.626*scale,.099)
        if gesture in ['camera','phone']:
            target=headp+head@v(.083*sign,-.259,-.057 if gesture=='camera' else -.252)
            grip=.373
        if gesture in ['book','carry'] and (sign>0 or gesture=='book'):
            target=chestp+torso@v(.075*sign,custom.get('hold',-.225) if custom else -.225,.032 if sign>0 else .177)
            grip=.54
        if gesture in ['food','bag','folded'] and sign<0:
            target=sho+torso@v(-.152 if gesture=='food' else -.102,-.165,-(la+lb)*.858)
            grip=1.13
        if gesture=='strap' and sign<0:
            target=chestp+torso@v(-.161,-.197,.192+.009*sin(t*2.37))
            pole=v(-.829,.137,-1.147);grip=1.117
        if gesture=='umbrella' and sign>0:
            target=chestp+torso@v(.181,-.253,.219);grip=1.19
        if custom and side in custom:
            target=V(custom[side]);grip=custom.get('grip',.8)
        if target is not None:
            if custom and 'pole'+side in custom:pole=V(custom['pole'+side])
            elbow,wrist=ik(A,B,C,sho,target,torso@pole)
        xaxis=v(1,.034*sign,.0)
        if target is not None:xaxis=v(1,sign*.118,.117)
        dirOrig=(C-B).normalized();restAxis=(B-A).cross(C-B).normalized()
        if restAxis.dot(X)<0:restAxis=-restAxis
        qa=align(B-A,elbow-sho,restAxis,xaxis)
        qb=align(C-B,wrist-elbow,restAxis,xaxis)
        qc=qb@Q(X,-.087)@Q(Z,-sign*.211)
        finger=j('digits'+side)
        if performance is not None and target is None:
            # Relaxed hand, thumb leading, fingers closing towards the palm.
            qfore=(wrist-elbow).normalized()
            axis=qfore.lerp(-Z,.156 if not run else .033)
            thumb=j('finger2-1'+side)-j('finger5-1'+side) if 'finger2-1'+side in rest else j('thumb'+side)-C
            forward=qfore.cross(v(-sign,-.07,-.05)).normalized()*(-sign)
            qc=align(finger-C,axis,thumb,forward)
        if target is not None:
            if gesture=='strap':vec=v(-.556,.296,.849)
            elif gesture=='camera':vec=v(-sign*.268,.221,.75)
            elif gesture=='phone':vec=v(-sign*.238,-.056,.469)
            elif gesture in ['food','bag','folded']:vec=v(-sign*.05,-.21,-.541)
            elif gesture in ['umbrella','carry','book']:vec=v(-sign*.69,-.238,.18)
            elif move=='cycle':vec=v(0,-.984,-.17)
            elif move=='sleep':vec=v(-sign*.598,-.087,-.037)
            else:vec=v(-sign*.12,-.349,-.117)
            if custom and 'dir'+side in custom:vec=V(custom['dir'+side])
            desired=align(finger-C,vec,restAxis,xaxis)
            qc=qb.slerp(desired,.886)
            if move=='pier' or (move=='sit' and custom and 'knees' in custom and side not in custom):
                rise=(knee-hip).normalized().z
                forward=v(-sign*.21,-1,rise-.13)
                if 'finger2-1'+side in rest:
                    dir0=j('finger3-1'+side)-C
                    aa=j('finger2-1'+side)-j('finger5-1'+side)
                    qc=align(dir0,forward,aa,v(-sign,.1,.17))
                else:qc=align(finger-C,forward,restAxis,X)
        dex=custom.get('hand'+side) if custom else None
        if move=='pier' and pg.prop(custom,sign):dex=pg.prop_orientation(j,align)
        if gesture=='strap' and sign<0:
            span=j('finger2-1'+side)-j('finger5-1'+side)
            qc=align(finger-C,torso@v(.61,-.121,.763),span,torso@v(-.705,.03,.637))
            dirs={1:[torso@v(-x,y,z) for x,y,z in ((.312,.077,.72),(.113,.786,.396),(-.519,.571,.061))]}
            for i in range(2,6):
                dirs[i]=[torso@v(.823,.518,.562-.045*i),torso@v(.186,.893,.236),torso@v(-.693,.625,-.126)]
            dex=(qc,dirs)
        if performance is not None and target is None and dex is None:
            dex=capture.relaxed(side,sign,elbow,wrist,qc,markers)
        if dex is not None:qc=dex[0]
        entry('arm'+side,sho,qa);entry('fore'+side,elbow,qb);entry('palm'+side,wrist,qc)
        for nm in ('digits','thumb'):
            k=nm+side;loc=wrist+qc@(j(k)-C)
            qd=qc@Q(Y,sign*(grip if nm=='digits' else -grip*.49))
            entry(k,loc,qd)
        if 'finger3-1'+side in rest:
            for finger in range(1,6):
                key='finger%d-1'%finger+side
                origin=wrist+qc@(j(key)-C)
                for phalanx in range(1,4):
                    k='finger%d-%d'%(finger,phalanx)+side
                    direction=rest[k][1]-j(k)
                    if dex:
                        vec=V(dex[1][finger][phalanx-1])
                        qf=(qc@direction).rotation_difference(vec)@qc
                    else:qf=qc@Q(Y,sign*grip*.3*phalanx)
                    entry(k,origin,qf)
                    origin+=qf@direction
    return data


class Player:
    def __init__(self,key,where,p=ORIGIN,angle=0,lod=1):
        from dataclasses import replace
        self.spec=replace(member(key),fingers=True)
        # Full wardrobe, face and subdivision on all actors independent of distance.
        lod=0
        self.lod=lod;self.where=where
        self.ob,self.rest=place_rig(self.spec,where,p,angle,lod)
        self.history={};self.attachments=[]
        import groom
        groom.wear(self)
        self.relative={k:self.ob.data.bones[k].matrix_local.to_quaternion().inverted() for k in self.rest}
        self.base=V(p);self.angle=angle
        sole=next(m for nm,m,w in fitted(self.spec,lod)[1] if nm==self.spec.shoe)
        vs=np.empty((len(sole.vertices),3),np.float32);sole.vertices.foreach_get('co',vs.ravel())
        self.soles={}
        for sgn,side in ((1,'.L'),(-1,'.R')):
            raw=vs[(vs[:,0]*sgn>0)&(vs[:,2]<.075)].astype(float)-np.array(self.rest['foot'+side][0])
            fore=raw[:,1]<-.079
            lo,hi=-.329,.25
            for _ in range(16):
                a=(lo+hi)/2
                z=raw@np.array([0.,sin(a),cos(a)])
                if z[fore].min()>z[~fore].min():lo=a
                else:hi=a
            neutral=(lo+hi)/2
            self.soles[side]=(raw@np.array(Q(X,neutral).to_matrix()).T,neutral)
    def attach(self,bone,ob,point=ORIGIN,q=None,motion=None):
        self.attachments.append((bone,ob,V(point),q or identity(),motion))
        ob.parent=self.ob;ob.rotation_mode='QUATERNION'
    def animate(self,move='walk',period=13.3,phase=0,start=1,end=None,gesture='',look=0.,path=None,stride=None,chair=.452,custom=None,rate=None,sub=None):
        end=end or bpy.context.scene.frame_end
        if move=='stairs':
            self.ob['stairs']=True;self.ob['first']=start;self.ob['last']=end
        rate=1
        if path is None:path=Steps(stride=stride or (.618 if move!='run' else 1.043))
        capture=None
        if move in ('walk','run','stairs'):
            from locomotion import Gait
            rate=1
            if path.path is None:
                # Preserve the path's actual speed. Keep the ankle within a plausible
                # stride even if the blocking specifies a long crossing.
                speed=path.stride*24/max(.1,period)
                lo,hi=(.455,.748) if move!='run' else (.828,1.286)
                lo*=self.spec.stature/1.73;hi*=self.spec.stature/1.73
                dl=clamp(path.stride,lo,hi)
                if dl!=path.stride and speed>.24:
                    period=clamp(24*dl/speed,10.23 if move!='run' else 6.89,18.07 if move!='run' else 11.23)
                    new=speed*period/24
                    phase=.51+(phase-.51)*path.stride/new
                    path.stride=new
            capture=Gait(self,move,path,period,phase,gesture,start,end)
        elif move=='stand' and custom is None:
            from locomotion import Pause
            capture=Pause(self,phase,gesture,start,end)
        samples=sorted(set([start-4,start,end,end+4]+list(range(start-2,end+4,rate))))
        self.ob['sample_frames']=rate
        tracks={}
        for f in samples:
            t=(f-start)/24
            h=capture.solve[f][0] if capture else phase+(f-start)/period
            obs=look(f) if callable(look) else look
            anchors=custom(f) if callable(custom) else custom
            sol=pose_actor(self.rest,t,h,move,path,gesture,obs,chair=chair,custom=anchors,soles=self.soles,performance=(capture,capture.solve[f]) if capture else None)
            if sub:sub(f,t,h,sol)
            self.history[f]=sol
            for k,(p,q) in sol.items():
                rb=self.relative[k]
                d=rb@(p-self.rest[k][0]);r=rb@q@rb.inverted()
                tracks.setdefault(k,[]).append((d,r))
            for i,(k,ob,pt,ori,motion) in enumerate(self.attachments):
                p,q=sol[k]
                dest=p+q@pt;qd=q@ori
                if motion:dest,qd=motion(f,t,h,dest,qd,sol)
                tracks.setdefault(i,[]).append((dest,qd))
        for k,track in tracks.items():
            if type(k)==int:bone=self.attachments[k][1]
            else:bone=self.ob.pose.bones[k]
            bone.rotation_mode='QUATERNION'
            prev=None
            for f,(d,q) in zip(samples,track):
                if prev and q.dot(prev)<0:q.negate()
                bone.location=d;bone.rotation_quaternion=q
                bone.keyframe_insert(data_path='location',frame=f,group=str(k))
                bone.keyframe_insert(data_path='rotation_quaternion',frame=f,group=str(k))
                prev=q.copy()
        linear(self.ob)
        if move in ('walk','stairs','run'):
            import drape
            drape.flex(self,capture,samples)
            import kit
            kit.shoulders(self,capture,samples)
        for k,ob,pt,ori,motion in self.attachments:linear(ob)
        return self
def study(args):
    import dorm
    s=bpy.context.scene;s.frame_end=99
    c=layer('审查 / 步态')
    cine.sky('spring',az=-25,alt=31,sun=3.12,fill=1.46,ex=.851)
    ground=Mesh();ground.block('wetstone',-60,60,-60,60,-.38,-.001)
    dorm.stairs(ground,2.826,18,.331,0,.165,5.61,.32)
    ground.block('cement',-2.75,2.75,8.78,10.68,0,2.945)
    ground.block('brick',-15,15,10.166,10.65,-.01,8.82)
    ground.done('台阶',c,edge=.009)
    import kit
    for i,a in enumerate([0,1,3,5,2]):
        p=Player(a,c,((i-2)*.965,-.516,0),.091*(-2+i),0 if i<2 else 1)
        kit.style(p)
        p.animate(period=14,phase=.47*i-1.28)
    path=Steps([(2.826+(i+.5)*.331,(i+1)*.165)for i in range(18)])
    for i,a in enumerate([0,1]):
        p=Player(a,c,((i-.5)*1.183,0,0),pi,0)
        kit.style(p)
        p.animate('stairs',period=14.33,phase=2.4-1.19*i,path=path,look=(.124*i,.131),rate=1)
    shots=[('walk',(1,-8.9,1.46),(0,-.921,.942),48,1),('profile',(-5.93,-2.71,.996),(-1.878,-2.65,.932),33,65),
        ('close',(-1.069,-4.251,1.466),(-1.421,-.891,1.418),81,32),('back',(0,.504,1.89),(0,4.58,1.759),31,31),
        ('treads',(4.837,4.359,1.629),(.46,4.299,1.576),31,35),
        ('check',(-3.634,5.164,1.72),(-.61,5.073,1.907),25,60)]
    cine.aim(cine.camera(lens=43),*shots[0][1:3])
    save(ROOT/'assets'/'Gait.blend')
    cam=s.camera
    for name,p,t,lens,frame in shots:
        cine.aim(cam,p,t,lens=lens)
        cine.render(ROOT/'review'/args[1]/(name+'.png'),frame,1632,19,False)
