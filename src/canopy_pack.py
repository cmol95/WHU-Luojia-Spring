"""Branch packets for the high view of the campus. Keep tree roots, scaffold,
species and leaf surfaces. Short terminal shoots follow their shared bough in wind.
The packet templates remain editable point tables in the .blend. Only the packet
interior is realised, so millions of leaves do not require individual motion BVHs.
"""
from geo import *
from scatter import Grove
def realise(ob):
    mod=next(m for m in ob.modifiers if m.type=='NODES')
    g=mod.node_group
    if not any(n.bl_idname=='GeometryNodeRealizeInstances' for n in g.nodes):
        ng=g.copy();mod.node_group=ng
        ng.name='合枝 · '+g.name
        out=next(n for n in ng.nodes if n.bl_idname=='NodeGroupOutput')
        former=out.inputs[0].links[0].from_socket
        out.location.x+=238
        full=ng.nodes.new('GeometryNodeRealizeInstances');full.location=(out.location.x-216,out.location.y)
        full.label='枝内保留所有叶片'
        ng.links.new(former,full.inputs[0]);ng.links.new(full.outputs[0],out.inputs[0])
    return ob
_library={}
def packet(a,where,kind,lod,exact_static=True):
    if lod==3 and exact_static:
        return realise(a.done(where)) # exact static geometry
    if lod not in (2,3):return a.done(where)
    n=({'sequoia':7,'cypress':10,'ginkgo':16}.get(kind,24) if lod==2 else {'sequoia':4,'cypress':6,'ginkgo':8}.get(kind,10))
    p=np.array(a.xyz);k=len(p)//n
    if k<14:return a.done(where)
    m=k*n
    b=p[:m].reshape(k,n,3)
    w=np.array([Euler(angles).to_matrix() for angles in a.rot])
    d=w[:m,:,2].reshape(k,n,3)
    origin=b.mean(axis=1)
    u=b-origin[:,None,:]
    # Build the branch coordinate system from spread and average leaf direction.
    tgt=(u+.42*d)
    _,e=np.linalg.eigh(np.einsum('nsi,nsj->nij',tgt,tgt)/n)
    z=e[:,:,2]
    x=e[:,:,1]
    z*=np.where((z*(tgt.mean(1)+u[:,-1]*.08)).sum(1)>0,1.,-1.)[:,None]
    x*=np.where((x*u[:,0]).sum(1)>0,1.,-1.)[:,None]
    y=np.cross(z,x)
    rot=np.stack((x,y,z),axis=-1)
    proj=np.einsum('nsi,nij->nsj',u,rot)
    axes=np.sqrt(np.mean(proj**2,axis=1))
    directions=np.einsum('nsi,nij->nsj',d,rot)
    extent=np.array(a.size[:m]).reshape(k,n,3).mean(axis=(1,2))
    desc=np.concatenate((axes*2.,directions.mean(axis=1)*.59,directions.std(axis=1)*.24,extent[:,None]*.53),axis=1)
    count=8 if kind not in ('sequoia','cypress') else 6
    # Small deterministic k-medoids. Select actual crowns, not averaged meshes.
    dist=np.sum((desc[:,None,:]-desc[None,:,:])**2,axis=2)
    choice=[int(dist.sum(axis=1).argmin())]
    for j in range(1,count):
        choice.append(int(dist[:,choice].min(axis=1).argmax()))
    for _ in range(5):
        ix=dist[:,choice].argmin(1)
        for j in range(count):
            sel=np.nonzero(ix==j)[0]
            if len(sel):choice[j]=int(sel[dist[sel[:,None],sel].sum(axis=1).argmin()])
    key=(a.library.name,kind,lod,n)
    if key not in _library:
        lib=asset('枝组 / '+a.name)
        for j,ref in enumerate(choice):
            new=Grove(f'{lib.name} {j:02d}',a.library)
            for h in range(n):
                i=ref*n+h
                new.add(proj[ref,h],Matrix(rot[ref].T@w[i]).to_quaternion(),a.size[i],a.idx[i])
            realise(new.done(lib))
        _library[key]=lib,desc[choice],axes[choice],extent[choice]
    lib,examples,refaxes,refext=_library[key]
    idx=np.sum((desc[:,None,:]-examples[None,:,:])**2,axis=2).argmin(1)
    dst=Grove(a.name+' / 合枝',lib,a.wind*.774,a.speed)
    for h,j in enumerate(idx):
        rad=np.linalg.norm(axes[h]);r0=np.linalg.norm(refaxes[j])
        size=clamp((.28*extent[h]+rad)/(.28*refext[j]+r0),.84,1.17)
        dst.add(origin[h],Matrix(rot[h]).to_quaternion(),size,int(j),a.phase[h*n])
    ob=dst.done(where)
    ob['shoots']=len(p);ob['bundle_size']=n
    if m<len(p):
        tail=Grove(a.name+' 尖端',a.library,a.wind,a.speed)
        for i in range(m,len(p)):tail.add(p[i],a.rot[i],a.size[i],a.idx[i],a.phase[i])
        tail.done(where)
    return ob

def share_static():
    """One BLAS per repeated static tree. Exactly the same leaf vertices,
    surface normals, individual tints, seed choices and transforms as before.
    The link to each GN library remains editable."""
    seen=0
    for ob in tuple(bpy.data.objects):
        if not ob.name.startswith('末梢 / '):continue
        if not ob.name.split('/')[-1].strip().split('.')[0].split(' ')[-1] in ('31','54','77','100','123','146','169','192','215','238'):continue
        if not ob.users_collection or not any('spring L3' in c.name for c in ob.users_collection):continue
        mod=next((m for m in ob.modifiers if m.type=='NODES'),None)
        if not mod or any(n.bl_idname in ['GeometryNodeInputSceneTime','GeometryNodeRealizeInstances'] for n in mod.node_group.nodes):continue
        realise(ob);seen+=1
    print('SHARED exact tree prototypes',seen,flush=True)

def attached(a,where,kind,lod,common):
    """Keep the actual graph from the trunk to every terminal leaf.
    The largest repeated templates are realised *after* their wind rotation.
    For sparse forms and firs (very many needles) repeated sprays cost less.
    Both paths use the same original local pivot at every attachment.
    """
    ob=a.done(where)
    ob['真实梢点']=len(a.xyz)
    if common and (lod==3 or kind in ('camphor','plane','privet','osmanthus','maple','ginkgo','photinia')):
        return realise(ob)
    return ob
