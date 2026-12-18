"""Sewn canvas packs, wire spectacles, paperbacks and campus accessories."""
from geo import *
from functools import lru_cache
import mats
def textile(tint,rough=.703,scale=1):
    key=('textile',tint,rough,scale)
    if key in mats.CACHE:return mats.CACHE[key]
    m,n=mats.make('帆布 · '+tint,tint)
    uv=n.coord()
    n0=n.noise(uv,7.22,4,.62,.023)
    n1=n.noise(uv,794/scale,3,.5)
    d=n.tint(tint,n.mix((.47,.55,.62),(1.77,1.61,1.42),n0))
    d=n.tint(d,n.mix((.57,.61,.65),(1.38,1.36,1.33),n1))
    n.output(n.pbr(d,rough,nrm=n.bump(n1,.000254*scale,.366),**{'Sheen Weight':.18,'Sheen Roughness':.51}))
    return mats.define(key,m)
def spow(a,e=.511):return math.copysign(abs(a)**e,a)
def softcase(g,m,p,s,r,detail=1):
    w,d,h=s;ctr=V(p)
    def skin(a,b):
        k=spow(cos(b));sn=spow(sin(b),.54)
        x=w*k*spow(cos(a))*(.953-.072*sn)
        y=d*k*spow(sin(a))*(1.0-.145*sn)
        z=h*sn
        y+=.0017*cos(a*7.7+2.8*b)*sin(8*b)+.00226*sin(4*a-7*b)
        x+=.00255*sin(a*3.447+b*6)*sin(5*b+.231)*k
        z+=.0034*sin(a*7)*cos(4*b)*k
        return ctr+v(x,y,z)
    rows=[]
    around=47 if detail==0 else 32
    for i in range(24):
        rows.append([skin(tau*j/around,mix(-pi/2+.01,pi/2-.01,i/23)) for j in range(around)])
    g.grid(m,rows,True,True,caps=True)
    return skin
def piping(g,path,mat='iron',radius=.0027,sewn=False):
    g.tube(mat,path,radius,6)
    if sewn:
        for a,b in zip(path[:-1],path[1:]):
            steps=max(1,round((b-a).length/.004))
            for j in range(steps):
                g.cylinder(('#aea797',.7),mix(a,b,j/steps)+Y*.0023,mix(a,b,(j+.51)/steps)+Y*.0023,.00047,4)
def strap(g,m,pts,w=.058,t=.011):
    ps=curve([V(a) for a in pts],4)
    rows=[];seams=[]
    for j,p in enumerate(ps):
        n=(ps[min(len(ps)-1,j+1)]-ps[max(0,j-1)]).normalized()
        u=n.cross(X).normalized()
        width=w*(1-.52*smooth((j/len(ps)-.58)*3))
        rows.append([p+X*(width*.5*spow(cos(a),.41))+u*(t*.5*spow(sin(a),.6)) for a in [j*tau/10 for j in range(10)]])
        seams.append(p+X*width*.405+u*t*.48)
    g.grid(m,rows,True,True,caps=True)
    g.tube('joint',seams,.00146,5)
def tailored(spec,sg):
    """Drape a shoulder web across the fitted jacket in the chest coordinate frame."""
    from mathutils.bvhtree import BVHTree
    import actors
    rest,parts,_=actors.fitted(spec,0)
    mesh=next(m for key,m,_ in parts if key==spec.uniform)
    ctr=rest['chest'][0]+Y*(-.005 if spec.sex=='female' else .009)
    scale=spec.stature/1.73
    surf=BVHTree.FromPolygons([(p.co-ctr)/scale for p in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
    pts=[v(sg*.068,.123,.314)]
    # Fan out over the shoulder and use the highest of three rays across the ribbon.
    for a in np.linspace(.693,pi-.014,13):
        u=(a-.69)/2.45
        x=sg*(.104+.024*u)
        axis=v(0,cos(a),sin(a));mid=v(x,-.047,.247)
        rad=[]
        for r in (-.018,0,.017):
            p=surf.ray_cast(mid+r*X+.29*axis,-axis)[0]
            if p is not None:rad.append((p-mid).dot(axis))
        need=clamp(max(rad or [.121]),.08,.23)
        pts.append(mid+axis*(need+.0115-.0046*max(0.,axis.z)))
    edge=pts[-1].y
    for zz in (.221,.178,.143):
        x=sg*(.132+.076*(.221-zz))
        hits=[surf.ray_cast(v(x+eps,-.288,zz),Y)[0] for eps in (-.011,0.,.011)]
        front=min([p.y for p in hits if p is not None]+[-.098])-.0127
        front=min(front,edge+.021);edge=front
        pts.append(v(x,front,zz))
    pts+=[v(sg*.154,edge*.604,.109),v(sg*.167,-.041,.09),v(sg*.17,.052,.054),v(sg*.124,.13,.038)]
    for _ in range(4):
        pts=[pts[0]]+[p*.638+(a+b)*.181 for a,p,b in zip(pts,pts[1:],pts[2:])]+[pts[-1]]
    return pts
@lru_cache(maxsize=24)
def pack(spec,lod=1):
    if spec.name in ('文','乔','佳'):
        g=Mesh();r=random.Random(ord(spec.name[0]))
        canvas=textile('856347' if spec.name=='文' else spec.pack)
        # Flat sling bag with a long strap over the right shoulder.
        ctr=v(.182,.134,-.048)
        softcase(g,canvas,ctr,(.144,.041,.12),r,lod)
        softcase(g,textile('73503a'),ctr+v(-.001,.036,.043),(.145,.015,.073),r,lod)
        g.box('brass',ctr+v(.0,.051,-.013),(.03,.006,.021))
        strap(g,'walnut',curve([(.074,.146,.036),(-.062,.136,.199),(-.157,.081,.289),(-.164,-.015,.317),(-.151,-.114,.246),(-.032,-.152,.173),(.171,-.126,.014),(.237,-.061,-.02),(.255,.091,.019),(.272,.137,.024)],3),.041,.006)
        return g.mesh('皮革 / 斜挎书包')
    r=random.Random(ord(spec.name[0]))
    g=Mesh()
    color=spec.pack
    m=textile(color)
    seam=('#29363c',.849) if color[0] in '1234567' else ('#756557',.78)
    light=('#83a39b',.65) if spec.sex=='male' else ('#d0b493',.614)
    vivid=('#99744f',.617)
    d=1.065 if spec.sex=='male' else 1
    size=(.148*d,.079,.206*d)
    w,b,h=size
    p=v(0,.167,.144)
    variant=1 if spec.name in ('晴','露','竹') else 2 if spec.name in ('林','凌','晨','枫') else 0
    if variant:
        import luggage
        (luggage.backpack if variant==1 else luggage.commuter)(g,spec,r,p,size,lod)
        luggage.pockets(g,spec,r,m,seam,light)
    else:
        fn=softcase(g,m,p,size,r,lod)
        fn2=softcase(g,m,v(0,.236,.063),(.13*d,.051,.078*d),r,lod)
        # A double zipper follows the side of the shell and continues over the arched top.
        for s in [-1,1]:
            pts=[fn(.405 if s>0 else pi-.405,mix(-.456,1.499,i/35)) for i in range(36)]
            piping(g,pts,seam,.0047,lod==0)
            corner=pts[18];g.box('steel',corner,(.013,.012,.019))
            g.tube(vivid,[corner+Y*.006,corner+v(.006*s,.014,-.02),corner+v(.003*s,.017,-.045)],.003,6)
            g.box('bronze',corner+v(.004*s,.016,-.042),(.011,.004,.013))
            pts=[fn(1.241 if s>0 else pi-1.241,mix(-.906,1.543,i/33)) for i in range(34)]
            piping(g,pts,seam,.0016)
        edge=[fn2(a,.292) for a in [(.08+pi*.916*i/36) for i in range(37)]]
        piping(g,edge,seam,.0039,lod==0)
        g.box('brass',edge[29],(.027,.006,.008))
        g.box(vivid,edge[29]-Z*.022,(.009,.004,.046),Q(Y,.1))
        # Side bottle pocket, tie, woven emblem without reproduced marks.
        g.box(vivid,p+v(0,.080,.093),(.058,.0038,.043))
        g.box(('#d9d5c5',.65),p+v(0,.082,.094),(.046,.003,.032))
        g.beam(seam,p+v(-.018,.084,.091),p+v(-.004,.084,.10),.0026)
        g.beam(seam,p+v(-.004,.084,.10),p+v(.001,.084,.093),.0026)
        g.beam(seam,p+v(-.002,.084,.095),p+v(.006,.084,.099),.0026)
        g.beam(seam,p+v(.006,.084,.099),p+v(.016,.084,.088),.0026)
    grip=curve([(-.052,.117,.334),(-.045,.116,.39),(-.004,.126,.409),(.044,.123,.385),(.054,.12,.33)],4)
    if spec.haircut=='ponytail01':
        grip=curve([(-.052,.164,.333),(-.045,.165,.353),(-.003,.167,.365),(.046,.163,.352),(.052,.16,.33)],4)
    for a,c in zip(grip[:-1],grip[1:]):g.beam(m,a,c,.015,.009)
    limits=[]
    for sign in [-1,1]:
        if not variant:
            a=sign*.144
            g.cylinder(m,(a,.169,-.022),(a,.169,.098),.039,18,.041)
            g.ring(seam,(a,.169,.097),Z,.041,.0026,19,5)
            if sign<0:
                g.lathe(light,(a,.169,.091),[(.033,-.017),(.033,.067),(.026,.077),(.024,.091)],20)
                g.lathe(seam,(a,.169,.183),[(.024,-.005),(.028,0),(.026,.016),(.019,.021)],20)
        s=sign*(.956 if spec.sex=='female' else 1.051)
        d=.039 if spec.uniform=='male_casualsuit05' else .021 if spec.sex=='male' else .004
        high=spec.name=='汀'
        loop=[(s*.068,.122,.301),(s*.092,.073,.377),(s*.102,.011,.412),(s*.102,-.048,.418),(s*.101,-.097,.401),(s*.11,-.148,.333),(s*.114,-.166,.249),(s*.12,-.158,.187)] if high else [(s*.068,.122,.317),(s*.096,.069,.359),(s*.114,-.019,.393+d*.35),(s*.115,-.09,.373+d*.21),(s*.124,-.151-d,.305),(s*.131,-.161-d,.222)]
        slot=len(g.verts)
        web=loop+[(s*.137,-.133-d,.135),(s*.153,-.038,.087),(s*.153,.066,.055),(s*.124,.131,.036)] if high else tailored(spec,s)
        if not high:
            d=-web[-6].y-.15
        strap(g,m,web,.051,.018)
        limits.append([slot,(len(g.verts)-slot)//15])
        g.box(seam,(s*.134,-.15-d,.177),(.056,.023,.035),Q(X,.27))
        g.box(m,(s*.134,-.157-d,.177),(.024,.018,.031),Q(X,.27))
        if lod==0:
            strap(g,seam,[(s*.134,-.155-d,.17),(s*.144,-.148-d,.111),(s*.137,-.146-d,.057)],.025,.004)
    obj=g.mesh('双肩包 · '+spec.name)
    obj['strap_grid']=limits
    return obj
@lru_cache(maxsize=8)
def spectacles(width=1,color='bronze'):
    g=Mesh()
    for sign in [-1,1]:
        ctr=v(sign*.032,-.093,.041)
        path=[ctr+v(.0286*spow(cos(i*tau/36),.83),.0024*cos(2*i*tau/36),.0216*spow(sin(i*tau/36),.822)) for i in range(37)]
        g.tube(color,path,.0019,7)
        g.tube(color,[ctr+sign*X*.027,ctr+v(sign*.039,.009,.002),ctr+v(sign*.043,.126,-.006),ctr+v(sign*.044,.135,-.017)],.00177,7)
        g.ball('joint',ctr+v(sign*.029,0,.005),.0032,7,4)
    g.tube(color,[v(x,-.095,.047+.003*cos(206*x)) for x in np.linspace(-.012,.012,11)],.00163,7)
    return g.mesh('圆框眼镜')
def style(player,backpack=True,glasses=True):
    c=player.spec
    if c.pack and backpack:
        case=put(pack(c,player.lod),'双肩包',player.where)
        scale=c.stature/1.73
        case.scale=(scale,)*3
        off=v(0,-.005 if c.sex=='female' else .009,0)
        def track(f,t,h,p,q,pose):
            if player.ob.get('take'):
                offset,rock=loading(c,h,t,f,player.ob.get('stairs'),player.ob.get('acting')=='adjust')
                return p+q@offset,q@rock
            return p+q@(Z*(.0052*sin(h*tau+.8))+X*(.0039*cos(h*pi+.816))),q@Q(Y,.02*cos(pi*h+.42))
        player.attach('chest',case,off,motion=track)
        if c.haircut in ('long01','braid01') and c.name not in ('乔','文','佳'):
            # Reroute long strands over the worn case once, then let the drape bones
            # carry them with the back. The same cut without a case remains independent.
            hair=next(o for o in player.ob.children if c.haircut in o.name)
            hair.data=hair.data.copy()
            neck=player.rest['head'][0].z
            for pt in hair.data.vertices:
                d=(neck-pt.co.z)/scale
                arc=smooth((d-.053)/.211)
                pt.co.y+=scale*(.217*arc+.029*smooth((d-.306)/.229))
                pt.co.z+=.059*scale*arc
    if c.glasses and glasses:
        spec=put(spectacles(),'眼镜',player.where,scale=1.055 if c.sex=='male' else 1.014)
        player.attach('head',spec,v(0,.008,-.001))
    return player


def fit_shoulders(a,step=4):
    """Refit the two padded straps to evaluated shoulders. One-dimensional
    fairing of the row offsets keeps the webbing's width and thickness fixed."""
    from mathutils.bvhtree import BVHTree
    case=next(x for x in a.ob.children if x.name.startswith('双肩包'))
    top=next(x for x in a.ob.children if x.name.endswith('/ '+a.spec.uniform))
    mesh=case.data
    if not mesh.get('strap_grid'):return
    co=np.array([k.co[:] for k in mesh.vertices],np.float32)
    sections=[]
    for idx,count in mesh['strap_grid']:
        loop=co[idx:idx+10*count].reshape(count,10,3)
        centers=loop.mean(axis=1)
        sections.append((idx,count,centers))
    s=bpy.context.scene
    schedule=sorted({-1,s.frame_end+2,*range(1,s.frame_end+1,step)})
    values=[]
    for f in schedule:
        s.frame_set(f)
        deps=bpy.context.evaluated_depsgraph_get()
        inv=case.evaluated_get(deps).matrix_world.inverted()
        ob=top.evaluated_get(deps)
        g=ob.to_mesh()
        g.transform(inv@ob.matrix_world)
        surface=BVHTree.FromPolygons([k.co for k in g.vertices],[f.vertices[:] for f in g.polygons])
        result=co.copy()
        for idx,count,centers in sections:
            dz=np.zeros(count)
            for i,(x,y,z) in enumerate(centers):
                if z<.31 or y>.127:continue
                # Cast at the three webs where the strap lies over the clavicle.
                heights=[]
                for off in (-.014,0,.014):
                    p,*_=surface.ray_cast(v(x+off,y,.534),-Z)
                    if p is not None and p.z>.301:heights.append(p.z)
                if heights:
                    dz[i]=clamp(max(heights)+.0105-z,-.024,.067)*smooth((z-.31)/.053)*smooth((.122-y)/.054)
            for _ in range(3):
                fit=np.convolve(dz,[.18,.64,.18],mode='same')
                dz=fit*.61+np.maximum(fit,dz)*.39
            j=idx+count*10
            result[idx:j,2]+=dz.repeat(10)
            result[j:j+count*5,2]+=dz.repeat(5)
        ob.to_mesh_clear()
        values.append(result)
    case.shape_key_add(name='双肩带',from_mix=False)
    for i,f in enumerate(schedule):
        key=case.shape_key_add(name=f'肩部 {f:02}',from_mix=False)
        p=values[i]*.662+values[max(i-1,0)]*.169+values[min(i+1,len(values)-1)]*.169
        key.data.foreach_set('co',p.ravel())
        if i:channel(key,'value',schedule[i-1],0.)
        channel(key,'value',f,1.)
        if i+1<len(schedule):channel(key,'value',schedule[i+1],0.)
    linear(mesh.shape_keys)
    s.frame_set(1)

def loading(spec,h,t,f,stairs=False,adjust=False):
    """Offset relative to the chest. Grip solver and luggage use this one transform."""
    lag=.554+(ord(spec.name[0])%17)*.043
    y=.0
    z=.00373*sin(h*tau+lag)+.00086*sin(2.022*t+lag)
    if stairs:z=-.0048*cos(h*tau-lag)
    if adjust:
        pull=bell(f-143.3,7.153)
        z+=.016*pull+.003*bell(f-164.,18.)
        y=-.044*pull
    q=Q(Y,y)
    return q@v(.00281*cos(h*pi+lag),0,z),q@Q(Y,.014*cos(pi*h+.37))@Q(X,.0058*sin(h*tau+lag))
def shoulders(actor,driver,frames):
    """Keep the webbing over the shoulder as the payload shifts.
    Solve where the strap rides on the jacket, then use a low-rank basis of
    shoulder-skin displacements. The loose ends at the fasteners travel with the load.
    """
    if actor.spec.name=='汀':return
    case=next((o for o in actor.ob.children if o.name.startswith('双肩包') and o.data.get('strap_grid')),None)
    if not case:return
    case.data=mesh=case.data.copy()
    xyz=np.empty((len(mesh.vertices),3),np.float32)
    mesh.vertices.foreach_get('co',xyz.ravel())
    allids=[];weight=[]
    for idx,n in mesh['strap_grid']:
        pts=xyz[idx:idx+n*10].reshape(n,10,3).mean(axis=1)
        w=np.array([smooth((z-.278)/.073)*smooth((.124-y)/.076) for x,y,z in pts])
        allids.extend(np.arange(idx,idx+15*n))
        weight.extend(np.r_[w.repeat(10),w.repeat(5)])
    ids=np.array(allids)
    w=np.array(weight)[:,None]
    x=xyz[ids]
    motions=[]
    for f in frames:
        beat=driver.solve[f][0]
        move,q=loading(actor.spec,beat,(f-driver.first)/24,f,driver.steep,driver.gesture=='adjust')
        d=(x-np.array(move)/driver.scale)@np.array(q.to_matrix())-x
        motions.append((w*d).ravel())
    # Diagonalise in time. Four channels reproduce elastic translation and tilt.
    disp=np.array(motions)
    eig,vec=np.linalg.eigh(disp@disp.T)
    case.shape_key_add(name='帆布',from_mix=False)
    error=disp.copy()
    for j in range(1,6):
        if eig[-j]<1.e-9:break
        q=vec[:,-j]
        amp=np.max(np.abs(q))
        comp=(q@disp)*amp
        vec0=xyz.copy()
        vec0[ids]+=comp.reshape(-1,3)
        key=case.shape_key_add(name='肩带承重 %02d'%j,from_mix=False)
        key.data.foreach_set('co',vec0.ravel());key.slider_min=-1
        for f,wt in zip(frames,q/amp):channel(key,'value',f,float(wt))
        error-=np.outer(q/amp,comp)
    linear(mesh.shape_keys)
    case['strap_residual_mm']=float(np.max(abs(error))*1000)
