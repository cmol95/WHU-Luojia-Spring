"""Administration complex. All coordinates below are metric, +Y into the hill.
The origin of height is the running track, not the plinth or the road."""
from geo import *
import ornament as o,roofs,mats
from functools import lru_cache
from types import SimpleNamespace
proj=json.loads((ROOT/'reference/geography/administration_cameras.json').read_text('utf8'))
P=SimpleNamespace(**proj['dimensions'])
M=Matrix(proj['axes']);ORG=M.translation;AZ=M.to_euler().z
MI=M.inverted()
def point(x=0,y=0,z=0):return M@v(x,y,z)
def local(x,y,z=0):return MI@v(x,y,z)
B=P.half;F=P.line;C=P.centre;D=P.road;H=P.deck
DEP=C-F
A=P.satellites;R=P.breadth;U=P.shoulder
K=P.right;J=P.left;DOOR=P.opening;T=P.tower+D
WR=P.tdepth;AX=P.col;Y0=-P.portico;EN=P.throat
CORN=H+P.cap;E=H+P.lower;TOP=H+P.upper;QTOP=H+P.tip
IRON=('38312d',.426,.457)
BRASS=('997144',.379,.538)
AL=('a8a79c',.376,.512)
TRIM=('928577',.534,.126)
SILVER=('a4a8aa',.322,.526)
METAL=('544e44',.4,.275)
RAIL=('6d5139',.453,.127)
WARM=('e4dcd0',.513)
EYE=('fff2de',.542)
RED=('672725',.389)
SCARLET=('b53919',.358)
SASH=('494941',.479,.29)
HARVEST=('8a704e',.458)
FLOOR=('a7947b',.444)
EDGE=('55423a',.675)
@lru_cache(None)
def wash(i=0):
    """Fine exposed gravel, age bands under cornices, subtle displaced grit."""
    caption,col,dark,flow,gloss=[
       ('外墙','d8cdb9','958875','655d4d',.611),
       ('梁底','c7bba1','8f846e','514837',.557),
       ('浅色石雕','dbd1ba','a19682','6c6957',.496),
       ('线脚','baad99','8b806c','544d3f',.609),
       ('室内','f1e8d5','cbbea6','938a78',.656),
       ('外台基','b6ada1','8c7e6a','5a4d41',.533),
       ('青灰券石','d4cdbc','a69b8b','585247',.611),
       ('石栏','d0c4ae','958169','675942',.557)][i]
    m,n=mats.make('老工学院 / '+caption,col)
    a=n.coord();x,y,z=n.split(a)
    big=n.noise(n.scale(a,(.573,.527,.375)),1.126,4,.674,.237)
    micro=n.noise(a,119.24,3,.624)
    shade=n.mix(dark,col,n.ramp(n.add(n.mul(micro,.381),big),.233,1.12))
    if i==4:
        n.output(n.pbr(shade,.659,nrm=n.bump(micro,.00026,.44)));return m
    veins=n.noise(n.scale(a,(1.,1.,.114)),4.147,4,.598,.041)
    stain=n.noise(n.scale(a,(1.,1.,.183)),.782,5,.68,.131)
    creep=n.ramp(n.add(veins,n.mul(stain,.542)),.692,1.289,.0,.697)
    age=n.ramp(n.add(big,n.mul(stain,.327)),.509,.986,.01,.353)
    block=n.mix(shade,flow,age)
    if i in (0,1,3,5):
        # Increased streaking below the upper balcony, splash marks on the plinth.
        ht=n.math('ABSOLUTE',n.add(z,-CORN))
        base=n.ramp(ht,.176,2.282,.941,.023)
        block=n.mix(block,flow,n.mul(base,n.ramp(stain,.185,.918)))
    mineral,st,rr=n.scan('granular_concrete',1.744,a)
    block=n.mix(block,flow,creep)
    block=n.tint(block,n.tint(mineral,(1.89,1.907,1.902)),.586)
    sheen=n.ramp(rr,.058,.83,gloss-.157,gloss+.087)
    n.output(n.pbr(block,sheen,.012,nrm=n.bump(micro,.00068,.453,n.bump(st,.00261,.51))))
    return m
@lru_cache(None)
def glazing(i=0):
    """Cool rolled glass, including the (considerably brighter) atrium panes."""
    c,k,clear,r,t=[('4a6170','e1e6e3',.513,.087,.327),('76929d','e0e7e5',.451,.131,.538),
                   ('505962','ebece4',.447,.108,.283),('3e545e','e2e5de',.714,.069,.708),
                   ('4c5b69','d7dfdc',.376,.076,.352)][i]
    m,n=mats.make('工学院 / 轧制窗片 '+str(i+1),c)
    wav=n.noise(n.coord(),2.244,3,.611,.178)
    normal=n.bump(wav,.00257,.452)
    p=n.pbr(c,r,t,nrm=normal,**{'Coat Weight':.491,'Coat Roughness':.12})
    q=n.shader('BsdfTransparent',Color=k)
    if i==1:
        incidence=n.n('LayerWeight').outputs['Facing']
        # Fresnel attenuation of through-light at grazing angles.
        facing=n.ramp(incidence,.01,.973,.754,.084,'SMOOTHSTEP')
        clear=facing
    n.output(n.blend(p,q,clear))
    return m
def frame(g,x,y,z0,z1,w,cols=3,rows=4,mat=SASH,pane=0,width=.045,depth=.101,seed=2,sill=True):
    h=z1-z0;mid=(z0+z1)/2
    if min(w,h)<.08:return
    r=random.Random(seed)
    o.framed(g,mat,(x,y,mid),(w,h),width,depth)
    for i in range(cols):
        a=x-w/2+i*w/cols;b=a+w/cols
        if i:g.box(mat,(a,y,mid),(width*.774,depth*.864,h-width))
        for j in range(rows):
            m=glazing(pane if pane==1 or r.random()<.81 else r.choice([0,2,3,4]))
            z=z0+j*h/rows
            if j:g.box(mat,((a+b)/2,y,z),(b-a,depth*.696,width*.738))
            g.box(m,((a+b)/2,y+.013,z+.5*h/rows),(b-a-.018,.006,h/rows-.012),rotz(r.uniform(-.0065,.0065)))
    if sill:g.box(wash(3),(x,y-.086,z0-.055),(w+.206,.314,.118))
def octo(x,y,w,d,k,z=0.):
    return [v(x+u,y+t,z)for u,t in [(-w+k,-d),(w-k,-d),(w,-d+k),(w,d-k),(w-k,d),(-w+k,d),(-w,d-k),(-w,-d+k)]]
def seal(g,m,x,y,hw,hd,cut,z,dz,rim=None):
    # Pierced slab around a light well, with a bevelled rim.
    pts=octo(x,y,hw,hd,cut,z)
    if not rim:g.extrude(m,pts,Z*dz);return
    inner=octo(x,y,*rim,z)
    g.grid(m,[pts,[a+Z*dz for a in pts],[a+Z*dz for a in inner],inner,pts],True,False)
def band(g,m,x,y,z,w,d,h,k=.1):
    g.extrude(m,octo(x,y,w/2,d/2,k,z),Z*h)
def rail(g,start,end,n=0,post=.291,h=.983,decor=False,cap=True,omit_ends=False):
    """Stone parapet with horizontal gaps, extended over a sloping line of steps."""
    a,b=V(start),V(end);t=b-a;angle=atan2(t.y,t.x)
    run=math.hypot(t.x,t.y);n=n or max(1,round(run/2.046))
    m=wash(7);co=wash(2)
    def post_at(c):
        for z,d,w,material in [(.072,.243,1.16,m),(.554,.929,1,m),(.993,.086,1.026,co),(1.069,.074,.903,m)]:
            g.box(material,c+Z*(h*z),(w*post,w*post,h*d),angle)
        if cap:
            for j in range(3):
                g.box(co,c+Z*(h*(1.119+j*.044)),((.923-j*.118)*post,(.923-j*.118)*post,h*.047),angle)
    for j in range(n+1):
        p0=a.lerp(b,j/n)
        if not omit_ends or 0<j<n:post_at(p0)
        if j==n:continue
        p1=a.lerp(b,(j+1)/n)
        for h0,breadth,depth in [(.026,1.04,.274),(.242,.706,.074),(.657,.49,.083),(.724,.627,.054)]:
            g.beam(m,p0+Z*(h*h0),p1+Z*(h*h0),post*breadth,h*depth)
        if decor:
            mid=(p0+p1)*.5+Z*(h*.439)
            g.box(m,mid,(post*.451,post*.426,h*.347),angle)
            for s in [-1,1]:
                u=polar(angle,s)
                path=[mid+u*.079-Z*.015,mid+u*.186+Z*.093,mid+u*.347+Z*.103,mid+u*.383+Z*.008,mid+u*.263-Z*.076,mid+u*.232+Z*.005]
                g.tube(co,curve(path,3),.047,7)
def panel_door(g,x,y,z,w,h,side,opened=False,glass=False):
    """Hinge on the outer jamb. Leaf swings into the room."""
    pivot=v(x+.5*side*w,y,z)
    rot=rotz(-1.392*side if opened else 0.)
    leaf=Mesh();center=-side*w*.5
    o.framed(leaf,RED,(center,0,h/2),(w,h),.112,.084)
    for j in range(3):
        high=h*[.175,.487,.817][j]
        hh=h*[.204,.329,.283][j]
        leaf.box(glazing(3)if j==2 and glass else RED,(center,.006,high),(w-.193,.058,hh+.034))
        o.framed(leaf,('814638',.46),(center,-.039,high),(w-.211,hh),.039,.032)
    for yy in [-1,1]:
        pos=v(-side*(w-.149),yy*.123,1.153)
        leaf.cylinder(BRASS,pos-Z*.173,pos+Z*.173,.019,12)
        for s in [-1,1]:leaf.cylinder(BRASS,pos+Z*(s*.141),pos+Z*(s*.141)-Y*yy*.097,.016,8)
    for zh in (.19,h/2,h-.191):leaf.cylinder(IRON,(-side*.018,0,zh-.053),(-side*.018,0,zh+.068),.019,10)
    g.join(leaf,pivot,rot)
