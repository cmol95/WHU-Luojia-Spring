"""Posture-specific sleeve and cloth corrections for the two seated friends.
The joint transforms still drive the garment. All shape keys are local to the shot."""
from geo import *
from mathutils.bvhtree import BVHTree
def mid(t):
    r=np.clip(t,0.,1.)
    return r*r*(3.-2.*r)
def tailor(pl,shirt,take='wave'):
    import actors
    spec=pl.spec
    _,parts,labels=actors.fitted(spec,0)
    data,weights=next((m,w) for k,m,w in parts if k==spec.uniform)
    ob=next(o for o in pl.ob.children if o.data==data)
    mesh=ob.data=data.copy()
    n=len(mesh.vertices)
    pts=np.empty((n,3),'f')
    mesh.vertices.foreach_get('co',pts.ravel())
    arm=np.zeros(n)
    for sgn,side in [(1,'.L'),(-1,'.R')]:
        A,B,C=[np.array(pl.rest[k+side][0])for k in ('arm','fore','palm')]
        u=B-A;u/=np.linalg.norm(u)
        v0=np.cross(u,[0.,1.,0.]);v0=v0*sgn/np.linalg.norm(v0)
        v1=[0.,1.,0.]
        wgt=weights[:,labels.index('arm'+side)]
        arm+=wgt+weights[:,labels.index('fore'+side)]
        if not shirt:
            # The long jacket is offset slightly towards the thumb in its bind
            # pose. Let the last few centimetres follow the actual wrist axis.
            axis=(C-B)/np.linalg.norm(C-B)
            t=(pts-C)@axis
            delta=pts-C-t[:,None]*axis
            radius=np.linalg.norm(delta,axis=1)
            weight=weights[:,labels.index('fore'+side)]+weights[:,labels.index('palm'+side)]
            k=mid((t+.121)/.077)*mid((weight-.16)/.62)
            normal=delta/np.maximum(radius[:,None],.002)
            envelope=.03432+np.clip(-t,0.,.095)*.139
            spare=np.minimum(.0203,np.maximum(.0,envelope-radius))
            pts+=k[:,None]*(normal*spare[:,None]*.956+.00215*axis)
            continue
        # At the cuff, chest width must not pull the sleeve away from the
        # centre of the humerus when she raises her arm.
        perp=(pts-A)@v0
        z=(pts-A)@u
        k=mid((wgt-.644)/.231)*mid((z-.056)/.059)
        t=mid((z-.077)/.087)
        amt=k*(.01467+.00275*t+.141*(perp+.014))
        pts+=amt[:,None]*v0+k[:,None]*(.00166+.071*((pts-A)@v1))[:,None]*np.array(v1)
    x,y,z=pts.T
    high=z-pl.rest['thigh.L'][0].z
    # Pull the fabric into a few broad folds, joined at the arm holes.
    upper=mid((high-.052)/.097)*mid((.523-high)/.113)
    rear=mid((y-.013)/.055)*(1.-arm)*upper
    def fold(v,r):return np.exp(-v*v/(r*r))
    r=np.abs(x)
    wave=high+.321*r+.321*x*x
    q1=.00274*np.sin(wave*137+x*4.263)+.00223*np.cos(wave*73.01)
    q2=.0049*fold(wave-.345-.807*x,.021)-.00276*fold(wave-.327-.795*x,.014)
    q3=.0047*fold(wave-.334+.644*x,.019)-.00212*fold(wave-.37+.631*x,.026)
    ripple=rear*mid((r+.027)/.076)*(.68*q1+q3+q2)
    pts[:,1]+=ripple*(.763 if shirt else 1.135)
    mesh.vertices.foreach_set('co',pts.ravel())
    mesh.update()
    ob.shape_key_add(name='坐姿 / 右袖放松')
    for phase,name,delta in [(0,'抬臂的拉力',rear*(.65*q3-1.39*q2-.625*q1)*1.073),
                              (1,'落手的余褶',rear*(.644*q2-.612*q3+.777*q1)*.83)]:
        key=ob.shape_key_add(name=name)
        off=pts.copy()
        off[:,1]+=delta
        off[:,2]+=.0047*rear*mid((.126-x)/.226) if not phase else -.00246*rear
        key.data.foreach_set('co',off.ravel())
        for f in range(-3,77,2):
            if take=='put':
                y0=f+19.31-phase*3.1
            else:y0=(f-(5.37 if shirt else 9.1)-phase*3.1)
            v0=smooth(y0/17.)*(1.-smooth((y0-31.56)/23.26))
            base=.79+.149*sin(f*.454+1.91*phase)
            channel(key,'value',f,(v0*base if not phase else 1.-v0*(1.-.18*sin(f*.316))))
    linear(mesh.shape_keys)
    if shirt:
        # Compress the short seam AFTER binding, before the subdivision surface.
        # Isolate the fabric strip between the torso and the sleeve.
        across=(pts[:,0]+.169)/.069
        along=(pts[:,1]-.015)/.109
        down=(pts[:,2]-1.272)/.092
        pocket=(across*across+along*along+down*down)**.5
        softness=mid((1.28-pocket)/.76)
        name='袖窿 / 活动褶'
        group=ob.vertex_groups.new(name=name)
        for i,k in enumerate(softness):
            if k>0:group.add([i],float(k),'REPLACE')
        m=ob.modifiers.new(name,'SMOOTH')
        m.vertex_group=group.name;m.factor=.941;m.iterations=9
        ob.modifiers.move(len(ob.modifiers)-1,1)
    ob['tailoring']='抬手时，两侧袖筒各自绕上臂围度放量。'
def locks(pl,tied=False):
    # Full cap silhouette instead of disconnected surface patches. Attached
    # to the same animated head. Field lengths and radii are metric.
    spec=pl.spec
    cap=next(ob for ob in pl.ob.children if spec.haircut in ob.name)
    origin=pl.rest['head'][0]
    if not tied and spec.haircut=='bob01':
        # Lift the lowest double layer around the temples and thin it towards
        # the jaw. No alpha patch or cutout in screen space.
        cap.data=cap.data.copy()
        for pt in cap.data.vertices:
            x,y,z=pt.co-origin
            k=smooth((-y-.063)/.028)*smooth((.019-z)/.078)
            pt.co.z+=.0376*k
            pt.co.y-=.0036*k
        cap.data.update()
    mesh=cap.data
    points=[a.co-origin for a in mesh.vertices]
    surface=BVHTree.FromPolygons(points,[tuple(f.vertices)for f in mesh.polygons])
    r=random.Random(37118+int(tied));g=Mesh()
    tones=[('1e1714',.546),('261d18',.667),('3b2d28',.511),('271912',.639),('1c1411',.562),('42332c',.413)]
    center=v(0,.005,.069)
    for j in range(2191 if tied else 4251):
        angle=r.uniform(-.13,pi+.141)
        root=r.uniform(.116,1.591)
        if tied:root=r.uniform(1.073,2.89)
        end= r.uniform(.123,.741) if tied else min(2.763,root+r.uniform(.817,2.185))
        width=r.uniform(.000106,.000252)
        lift=r.uniform(.0017,.00411) if j%14 else r.uniform(.0041,.0079)
        bias=r.uniform(.057,.186)
        span=r.uniform(-.116,.153)
        color=r.choice(tones if j%8==0 else tones[:5])
        if j%17==0:color=('654938',.473)
        pts=[]
        for k in range(21):
            t=k/20.
            theta=mix(root,end,t)
            a=angle+bias*sin(t*2.846)+span*t*t
            if tied:
                side=1 if j%2 else -1
                d=v(side*cos(a)*sin(theta),cos(theta),sin(a)*sin(theta))
            else:d=polar(a,sin(theta),cos(theta))
            hit=surface.ray_cast(center+d*.292,-d,.273)[0]
            if hit is None:
                if pts:break
                continue
            if hit.z<-.068 or hit.y<-.044:break
            if pts and (hit-pts[-1]).length>.0361:break
            pts.append(hit)
        if len(pts)<5:continue
        chain=[]
        radii=[]
        for k,p in enumerate(pts):
            t=k/(len(pts)-1)
            unit=(p-center).normalized()
            elevation=lift*sin(pi*t*.834)**.675-.00069
            if not tied and p.z<.019:elevation*=.662
            chain.append(p+unit*elevation)
            radii.append(width*(.982-.849*t*t))
        for _ in range(2):
            chain=[chain[0]]+[b*.57+.215*(a+c)for a,b,c in zip(chain,chain[1:],chain[2:])]+[chain[-1]]
        # Vary the lengths of the cut strands at the nape.
        if not tied and chain[-1].z<.032 and chain[-1].y>0.:
            end=chain[-1]
            depth=r.uniform(.009,.043) if j%8 else r.uniform(.023,.049)
            lead=(end-chain[-2]).normalized()
            dx=r.uniform(-.004,.004)
            for k in range(1,5):
                t=k*.25
                chain.append(end+v(dx*t,0,-depth*t)+lead*.0035*t)
                radii.append(.000049-.000034*t)
        g.tube(color,chain,radii,3,caps=False)
    pl.attach('head',g.done('逆光 / 收拢发丝' if tied else '逆光 / 耳际和后颈的碎发',pl.where))
def ink(n,c,surface):
    # Thin pigment above the cotton weave, in rest space. This stays
    # on the garment as the sleeve and back shape keys move.
    x,y,z=n.split(surface)
    uv=n.n('CombineXYZ')
    n.wire(n.add(.5,n.mul(x,-1/.142)),uv.inputs[0])
    n.wire(n.add(.5,n.mul(n.add(z,-1.254),1/.06941)),uv.inputs[1])
    m=n.tex(DATA/'figure'/'hillprint.png',uv.outputs[0],True,False)
    m.extension='CLIP'
    blue,rust,_=n.split(m.outputs[0])
    rear=n.ramp(y,.018,.043)
    blend=n.mul(rear,n.ramp(n.noise(surface,928.,2,.632),.291,.758,.711,.944))
    c=n.mix(c,'255669',n.mul(blue,blend))
    return n.mix(c,'a34737',n.mul(rust,blend))
