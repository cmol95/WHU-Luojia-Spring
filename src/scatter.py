"""Persistent Blender Geometry Nodes point instancers. No Python required on playback."""
from geo import *
class Grove:
    """One weighted point table per family of branch, leaf, flower or built asset."""
    def __init__(self,name,library,wind=0.,speed=2.8):
        self.name=name;self.library=library;self.wind=wind;self.speed=speed
        self.xyz=[];self.rot=[];self.size=[];self.idx=[];self.phase=[]
    def add(self,p,q=None,scale=1,index=0,phase=None):
        self.xyz.append(tuple(p))
        if q is None:q=(0,0,0)
        if isinstance(q,(float,int)):q=(0,0,q)
        if isinstance(q,Q):q=q.to_euler('XYZ')
        self.rot.append(tuple(q))
        self.size.append((scale,)*3 if isinstance(scale,(int,float)) else tuple(scale))
        self.idx.append(int(index));self.phase.append(phase if phase is not None else p[0]*.7+p[1]*.85+p[2]*.23+sin(len(self.idx)*1.38))
    def done(self,where,parent=None,p=ORIGIN):
        if not self.xyz:return
        name=self.name
        points=bpy.data.meshes.new(name+' · 分布')
        points.from_pydata(self.xyz,[],[])
        for k,tp,arr in [('direction','FLOAT_VECTOR',self.rot),('extent','FLOAT_VECTOR',self.size),('variant','INT',self.idx),('pulse','FLOAT',self.phase)]:
            a=points.attributes.new(k,tp,'POINT')
            a.data.foreach_set('vector' if tp=='FLOAT_VECTOR' else 'value',np.asarray(arr,dtype=np.int32 if tp=='INT' else np.float32).ravel())
        points.update()
        ob=put(points,name,where,p,parent=parent)
        ob['count']=len(self.xyz)
        ng=group(self.library,self.wind,self.speed)
        mod=ob.modifiers.new('实例化 / 风相位','NODES');mod.node_group=ng
        return ob
def catalog(name,items):
    c=asset(name)
    for j,it in enumerate(items):
        if isinstance(it,Mesh):it=it.mesh(name+f' {j:02d}')
        put(it,name+f' / {j:02d}',c)
    return c
def group(library,wind=0,speed=2.8):
    name=f'风 · {library.name} {wind:.4f} {speed:.2f}'
    if bpy.data.node_groups.get(name):return bpy.data.node_groups.get(name)
    g=bpy.data.node_groups.new(name,'GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def n(tp,x,y,label=''):
        nd=g.nodes.new(tp);nd.location=(x,y);nd.label=label
        return nd
    def attr(key,tp,x,y):
        nd=n('GeometryNodeInputNamedAttribute',x,y);nd.data_type=tp;nd.inputs['Name'].default_value=key
        return nd.outputs[0]
    wire=g.links.new
    in_=n('NodeGroupInput',-440,360)
    out=n('NodeGroupOutput',550,360)
    coll=n('GeometryNodeCollectionInfo',-485,140,'同种不同株')
    coll.inputs['Collection'].default_value=library
    coll.inputs['Separate Children'].default_value=True
    coll.inputs['Reset Children'].default_value=True
    inst=n('GeometryNodeInstanceOnPoints',15,330,'保留实例')
    inst.inputs['Pick Instance'].default_value=True
    wire(in_.outputs[0],inst.inputs['Points'])
    wire(coll.outputs[0],inst.inputs['Instance'])
    wire(attr('variant','INT',-259,82),inst.inputs['Instance Index'])
    wire(attr('direction','FLOAT_VECTOR',-259,-118),inst.inputs['Rotation'])
    wire(attr('extent','FLOAT_VECTOR',-259,-300),inst.inputs['Scale'])
    final=inst.outputs[0]
    if wind:
        tm=n('GeometryNodeInputSceneTime',-1460,-170,'秒')
        phase=attr('pulse','FLOAT',-1460,-310)
        def math(op,a,b,x,y):
            nd=n('ShaderNodeMath',x,y);nd.operation=op
            wire(a,nd.inputs[0])
            if isinstance(b,(float,int)):nd.inputs[1].default_value=b
            elif b is not None:wire(b,nd.inputs[1])
            return nd.outputs[0]
        vec=n('ShaderNodeCombineXYZ',-200,-534,'枝梢摆动')
        for j,(d,w) in enumerate([(speed,wind),(.596*speed,-wind*.73),(1.65*speed,wind*.37)]):
            y=-490-190*j
            t=math('MULTIPLY',tm.outputs[0],d,-1210,y)
            t=math('ADD',t,phase,-1015,y)
            st=math('SINE',t,None,-815,y)
            t=math('MULTIPLY',st,w,-610,y)
            wire(t,vec.inputs[j])
        rot=n('GeometryNodeRotateInstances',304,330,'在枝根处绕本地轴转动')
        rot.inputs['Local Space'].default_value=True
        wire(vec.outputs[0],rot.inputs['Rotation']);wire(final,rot.inputs[0]);final=rot.outputs[0]
    wire(final,out.inputs[0]);return g
def breeze(obj,magnitude=.02,cycles=.36,phase=0,frames=360):
    """Keyed branch response. Pivots are at each real bifurcation."""
    base=obj.rotation_euler.copy() if obj.rotation_mode!='QUATERNION' else obj.rotation_quaternion.to_euler()
    obj.rotation_mode='XYZ'
    for f in range(-6,frames+13,6):
        t=f/24*tau*cycles+phase
        a=magnitude*(sin(t)+.29*sin(t*2.46+.21)+.23*sin(t*.41))
        b=magnitude*(.69*sin(t*.716+.81)+.21*sin(t*1.63+.91))
        obj.rotation_euler=(base.x+a,base.y+b,base.z+a*.23)
        obj.keyframe_insert(data_path='rotation_euler',frame=f)
    return obj
