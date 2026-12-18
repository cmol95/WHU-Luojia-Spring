"""Take-away noodles. Soft bag, opaque paper bowl and a separate thin lid."""
from geo import *
from functools import lru_cache
import mats
@lru_cache(None)
def plastic(tint='fff4e1'):
    m,n=mats.make('早点袋 / 揉皱的薄膜 '+tint,tint)
    p=n.coord();w=n.noise(n.scale(p,(2.,2.,.724)),62,4,.578,.119)
    nrm=n.bump(w,.0005,.61)
    base=n.thin(tint,.346,.287,nrm,**{'Coat Weight':.164})
    through=n.shader('BsdfTransparent',Color='fffaf2')
    n.output(n.blend(base,through,n.ramp(w,.26,.814,.39,.791)))
    return m
def pail(g,p,ink='ad4231',lid=True):
    wall=('efdfc2',.644);ink=(ink,.624)
    g.lathe(wall,p,[(.057,0),(.063,.004),(.085,.107),(.086,.11),(.085,.114),(.082,.114),(.08,.111),(.059,.005)],58)
    for w,t,d in ([(.065,.014,.002),(.08,.087,.006),(.082,.096,.0014)] if lid else [(.065,.014,.002)]):
        g.cylinder(ink,p+Z*t,p+Z*(t+d),w+.00016,54,w+.00016+.219*d,caps=False)
    for i in range(28):
        a=i*tau/28.
        g.cylinder(ink,p+polar(a,.0664,.021),p+polar(a,.0672,.026),.00196,6)
    if lid:
        g.lathe(('eee7cf',.232),p,[(.087,.104),(.088,.112),(.085,.117),(.074,.117),(.07,.12),(.062,.121),(.059,.118)],58)
def packet(cup=True,tint='fff4e1',lod=1):
    bag=asset('早点袋 / 热干面' if cup else '早点袋 / 两个包子')
    g=Mesh();c=Mesh();m=plastic(tint)
    if cup:
        pail(c,v(0,0,-.39))
        for k in (-1,1):
            c.cylinder(('dec79b',.63),v(.045*k*.11,.063,-.381),v(.024+k*.0051,.105,-.142),.0028,7,.0034)
        c.box(('fff0db',.58),v(.021,.093,-.193),(.019,.009,.114),Euler((-.176,.091,-.08)).to_quaternion())
    else:
        for k in (-1,1):c.ball(('efcf98',.63),v(k*.012,0,-.343+k*.038),(.06,.054,.047),17,14)
    c.done('热干面 / 外带纸碗' if cup else '包子',bag)
    # Folds are laid out on two twisted, tensioned bands rejoining a single
    # scalloped opening, with tight wrinkles concentrated at the knuckles.
    n=72 if lod==1 else 38
    rings=[(.002,-.392),(.048,-.395),(.066,-.394),(.078,-.383),(.085,-.362),
           (.091,-.331),(.093,-.299),(.096,-.277),(.093,-.253),(.089,-.238),(.088,-.222),
           (.087,-.21),(.088,-.193),(.091,-.179)]
    def pt(i,a,r,z):
        edge=(i/(len(rings)-1))**3;wr=sin(11*a+z*14)+.5*cos(16*a-z*20)+.38*sin(23*a-z*31)
        m=(1+.062*wr*(.56+edge)+.06*sin(5*a+z*48))
        s=abs(cos(a))
        return v(cos(a)*r*(1.034-.134*edge)*m,sin(a)*r*(1+.092*edge)*m,z+.071*edge*(s-.72)+.004*sin(13*a+i*.374))
    lines=[[pt(i,tau*j/n,r,z) for j in range(n)] for i,(r,z) in enumerate(rings)]
    g.grid(m,lines,True)
    for side in (0,1):
        rows=[];half=n//8
        lower=[lines[-1][k%n] for k in range(side*(n//2)-half,side*(n//2)+half+1)]
        for j in range(12):
            t=j/11.;pts=[]
            for k,base in enumerate(lower):
                u=k/half-1
                a=mix(base,v(.005*(-1)**side,y=.043*u*(-1)**side,z=.003-.002*u*u),t)
                a.x+=.0037*sin(u*17+5*t)*sin(pi*t)
                a.y+=.0031*cos(14*u-t*6)*sin(pi*t)
                pts.append(a)
            rows.append(pts)
        g.grid(m,rows)
        for i in (0,-1):g.tube(m,[r[i] for r in rows],.00173,5)
    g.tube(m,[v(.002*t,.044*t,.0024) for t in (-1,-.6,.6,1)],.0063,7)
    g.done('薄膜 / 提手和折痕',bag)
    return bag
def hand(player,tint='fff4e1'):
    bag=put(packet(tint=tint,lod=1 if player.lod<2 else 2),'过早 / 提袋',player.where)
    def hang(f,t,h,p,q,sol):
        a,b=sol['digits.R']
        turn=rotz(.191+.152*sin(pi*h-.46))
        # The loop drags behind the hand and twists about the wrist on each step.
        return a+v(.008,.006,-.029),turn@Q(X,.169*sin(pi*h-.962)+.041*cos(4.78*t))@Q(Y,.107+.046*cos(pi*h+.46))
    player.attach('digits.R',bag,motion=hang)
    return bag
def seat(player):
    """Fit the tensioned top chord to the underside of the animated grip.
    Work in the bag frame. Probe the bent fingers from below on a field
    of rays and stop at first contact, with a 0.76 mm tolerance for pleated film."""
    from mathutils.bvhtree import BVHTree
    bag=next(t for t in player.ob.children if t.name.startswith('过早 / 提袋'))
    body=next(t for t in player.ob.children if t.name.endswith('/ '+player.spec.sex))
    scene=bpy.context.scene;graph=bpy.context.evaluated_depsgraph_get()
    path=[];missing=[]
    spans=[(x,y,.00632*sqrt(max(0.,1.-(x/.00632)**2))+.0024) for x in [-.0061,-.00487,-.0032,-.0016,0.,.0016,.0032,.00487,.0061] for y in np.linspace(-.04394,.04394,59)]
    faces=[tuple(fc.vertices) for fc in body.data.polygons]
    first=np.array([q[0] for q in faces],dtype='i4')
    for f in sorted(player.history):
        scene.frame_set(f)
        e=body.evaluated_get(graph);g=e.data
        co=np.empty((len(g.vertices),3),'f');g.vertices.foreach_get('co',co.ravel())
        inv=bag.matrix_world.inverted()
        m=np.array(inv@e.matrix_world);p=co@m[:3,:3].T+m[:3,3]
        sel=np.all(np.abs(p)<[.079,.116,.13],axis=1)
        nearby=np.flatnonzero(sel[first])
        bodymesh=BVHTree.FromPolygons(p,[faces[i] for i in nearby])
        dy=1000.
        for x,y,z in spans:
            a=bodymesh.ray_cast(v(x,y,-.064),Z,.17)
            if a[0] is not None:dy=min(dy,a[0].z-z)
        if dy==1000.:
            missing.append(f);dy=.014
        path.append((f,bag.location+(bag.rotation_quaternion@Z)*(dy-.00076),dy))
    if missing:raise RuntimeError('No hand contact at '+str(missing))
    for f,pt,dy in path:channel(bag,'location',f,pt)
    linear(bag);scene.frame_set(1)
    print('GRIP',len(path),min(d for f,p,d in path),max(d for f,p,d in path))
