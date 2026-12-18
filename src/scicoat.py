"""Old Science Faculty · materials and the copper-coloured windowed drum.
Metres. South entry faces negative Y. All geometry is built in the building axes.
The changing brightness across the dome is part illumination, part ageing."""
from geo import *
from functools import lru_cache
from types import SimpleNamespace
import ornament as o,mats,roofs
model=json.loads((ROOT/'reference/geography/science_cameras.json').read_text('utf8'))
D=SimpleNamespace(**model['dimensions']);M=Matrix(model['axes']);PT=M.translation;A=M.to_euler().z
def p(x=0,y=0,z=0):return M@v(x,y,z)
B=D.half;W=D.relief;H=D.roof;T=D.platform;L=D.length
R=D.radius;D0=D.drum;S=D.sill;E=D.eave;U=D.lintel;F=D.transom
GOLD=('b49a69',.425,.592)
MAROON=('732e24',.446)
OX=('4b2724',.426)
PUTTY=('cac4b7',.644)
IRON=('433c35',.362,.457)
WOOD=('8a5940',.431)
PAPER=('e4e2d6',.711)
CLOTH=('8a8b81',.812)
JOINT=('554c40',.729)
COPPER=('715d41',.413,.43)
GLASS=('3e484b',.168,.32)
FRAME=('65594a',.415,.133)
@lru_cache(None)
def finish(i=0):
    """Washed gravel aggregate and cement, with hard runoff lines below the coping."""
    text,col,stone,stain,loss=[
        ('墙面','d8cdbd','a5998c','575245',.626),('穹顶','c7b39b','a8927e','4e4036',.641),
        ('拱窗鼓座','ab9d84','837663','50493e',.646),('压顶','c4b7a0','94866d','484439',.571),
        ('内粉','ebe3d6','c9ba9e','5a4e38',.081),('拱壁','beb49f','928776','5a4d40',.539)][i]
    m,n=mats.make('理学院 / '+text,col)
    co=n.coord();x,y,z=n.split(co)
    if i==1:
        # Stretch the deposits along meridians rather than using vertical box coordinates.
        a=n.math('ARCTAN2',y,x)
        r=n.math('SQRT',n.add(n.mul(x,x),n.mul(y,y)))
        line=n.connect(n.n('CombineXYZ'),{0:n.mul(8.34,a),1:n.mul(.091,r),2:n.mul(.019,z)}).outputs[0]
    else:line=n.scale(co,(.855,.931,.152))
    flow=n.noise(line,2.49,5,.613,.037)
    vein=n.noise(line,14.317,3,.658,.049)
    mineral=n.noise(co,51.911,4,.583)
    bloom=n.noise(n.scale(co,(1.,1.,.75)),.947,4,.55)
    shade0=n.mix(stone,col,n.ramp(n.add(mineral,n.mul(.467,bloom)),.477,.996,.021,1.))
    damp=n.mix(shade0,stain,n.ramp(n.add(flow,n.mul(vein,.421)),.563,1.079,.019,loss))
    coat=n.mix(damp,'ded8c6',n.ramp(vein,.611,.839,.0,.174 if i!=4 else .093))
    wet=n.noise(n.scale(co,(.73,.73,.67)),2.315,3,.676,.517)
    coat=n.tint(coat,(.553,.54,.512),n.ramp(n.add(wet,n.mul(bloom,.571)),.728,1.226,.01,.634 if i in (0,1,2) else .245))
    if i==0:
        base=n.ramp(z,12.001,12.793,.00,.602)
        coat=n.mix(coat,'504438',n.mul(base,n.ramp(flow,.194,.755)))
    if i!=4:
        tex,h,rr=n.scan('granular_concrete',2.813,co)
        coat=n.tint(coat,n.tint(tex,(2.07,2.06,2.04)),.491)
        age=n.ramp(n.add(n.mul(flow,.661),n.mul(bloom,.39)),.437,.697,.078,.481)
        coat=n.tint(coat,(.622,.617,.598),age)
        normal=n.bump(h,.0031,.382)
        rough=n.ramp(rr,.111,.77,.436,.73)
    else:normal=None;rough=.718
    n.output(n.pbr(coat,rough,.013,nrm=n.bump(mineral,.000761,.419,normal)))
    return m
@lru_cache(None)
def glass(north=0):
    m,n=mats.make('理学院 / 旧窗片 '+str(north),'3b4342')
    q=n.noise(n.coord(),3.733,2,.614)
    reflected=n.pbr('313f40' if north==0 else '3c4243',.073,.259,nrm=n.bump(q,.000714,.48),
                    **{'Coat Weight':.307,'Coat Roughness':.109})
    clear=n.shader('BsdfTransparent',Color='e8e5de')
    n.output(n.blend(reflected,clear,.743 if north==0 else .756))
    return m
def annulus(g,m,outer,inner,z0,z1,n=120):
    g.lathe(m,ORIGIN,[(outer,z0),(outer,z1),(inner,z1),(inner,z0),(outer,z0)],n,sm=False,caps=False)
def dome(g):
    """Track each joint from the crown to the springing. The skylight stays open underneath."""
    base=D.top+.071;shoulder=R-.183
    h=D.crest-.212;rh=D.hatch
    z0=(shoulder**2+base**2-rh**2-h**2)/(2*(base-h))
    sphere=sqrt(shoulder**2+(base-z0)**2)
    upper=asin(rh/sphere);lower=asin(shoulder/sphere)
    def pt(t,a,off=0):
        ang=mix(lower,upper,t)
        return polar(a,(sphere+off)*sin(ang),z0+(sphere+off)*cos(ang))
    marble=finish(1);co=finish(3);rr=random.Random(2001)
    # The stepped reveals at the top and the eave, including the shadow line.
    g.lathe(co,ORIGIN,[(R-.21,D.top-.264),(R-.083,D.top-.221),(R-.074,D.top-.129),
        (R+.008,D.top-.116),(R+.017,D.top-.057),(R-.033,D.top-.034),(R-.023,D.top+.039),
        (R-.145,D.top+.049),(shoulder,base+.021),(R-.462,base-.024),(R-.442,D.top-.31),(R-.21,D.top-.264)],
        240,sm=False,caps=False)
    g.ring(JOINT,v(0,0,D.top-.142),Z,R-.068,.017,256,6)
    for j in range(24):
        a=(j-.5)*pi/12
        m=('tint',marble,rr.choice([.893,.946,.958,.986,1.,1.,1.,1.036,1.053]))
        phis=[a+k*pi/144 for k in range(13)]
        g.grid(m,[[pt(i/36,u)for u in phis]for i in range(37)],sm=True)
        for k in range(5):
            ang=a+k*pi/60
            path=[pt(i/26,ang,.0011)for i in range(27)]
            g.tube(('tint',marble,.759 if k else .804),path,.0097 if k else .0137,6)
            if not k:g.tube(('tint',marble,1.143),[pt(i/26,ang+.0021,.0018)for i in range(27)],.0079,6)
    g.grid(finish(4),[[pt(i/25,tau*k/168,-.225)for k in range(168)]for i in range(26)],True,True,flip=True)
    g.lathe(marble,ORIGIN,[(rh+.214,h-.203),(rh+.009,h-.012),(rh-.424,D.crest-.118),
        (D.oculus+.077,D.crest-.065),(D.oculus+.036,D.crest),(D.oculus-.055,D.crest),
        (D.oculus-.069,D.crest-.491),(rh+.119,h-.209)],144,sm=False,caps=False)
    g.ring(JOINT,v(0,0,D.crest-.059),Z,D.oculus-.046,.026,144,8)
    # Recessed lantern glazing and radial steel frame.
    for k in range(24):
        a=tau*k/24
        g.beam(IRON,polar(a,.251,D.crest-.311),polar(a,D.oculus,D.crest-.392),.037,.038)
        g.face(glass(),[polar(a,.251,D.crest-.311),polar(a,D.oculus,D.crest-.392),
                         polar(a+pi/12,D.oculus,D.crest-.392),polar(a+pi/12,.251,D.crest-.311)])
    g.cylinder(COPPER,v(0,0,D.crest-.331),v(0,0,D.crest+.016),.265,48)
    g.cylinder(COPPER,v(0,0,D.crest-.032),v(0,0,D.crest+.023),.316,48)
def clerestory(g):
    """24 glazed bays. Each mullion is a tapered concrete buttress with two fillets."""
    wall=finish(2);m=finish(5);edge=finish(3)
    height=D.center;lo=height-D.drumlight*.5;hi=lo+D.drumlight
    across=R-.182;half=across*math.tan(pi/24)
    annulus(g,wall,R-.067,R-.564,D0-.374,D0+.115,144)
    annulus(g,finish(4),R-.447,R-.601,D0-.104,lo-.021,120)
    for j in range(24):
        a=tau*j/24;q=rotz(a)
        f=Mesh()
        # Narrow, recessed reveal and subdivisions of the hopper sash.
        w=.754
        o.panel(f,wall,-half-.012,half+.012,-across,D0-.083,D.top-.094,[(-w,w,lo,hi)],.462)
        o.framed(f,IRON,(0.,-across+.114,height),(2*w,D.drumlight),.068,.072)
        f.block(edge,-w-.083,w+.083,-across-.052,-across+.221,lo-.066,lo+.012)
        f.box(JOINT,(0.,-across+.027,hi+.022),(w*2+.07,.055,.044))
        for k in range(4):
            u=-w+.052+(k+.5)*(w*2-.104)/4
            o.sash(f,u,-across+.179,height,(w*2-.098)/4,D.drumlight-.084,FRAME,
                   -.106 if j%5==2 and k==2 else 0.,bars=3,multi=1,glass=glass(1),width=.028,depth=.041,hardware=False)
        f.box(IRON,(0,-across+.139,height),(.051,.053,D.drumlight-.051))
        if j%4==0:
            f.cylinder(IRON,(-.806,-across+.291,hi-.046),(.806,-across+.291,hi-.046),.016)
            for i in range(6):
                x=-w+.025+i*.042
                f.box(CLOTH,(x,-across+.27-.027*(i%2),height),(.052,.067,D.drumlight))
        g.join(f,ORIGIN,q)
        f=Mesh()
        # As it leaves the wall, the foot of the buttress flares toward the parapet.
        y=-R+.226
        pts=[v(0,y+.09,D.top-.157),v(0,y-.189,D.top-.216),v(0,y-.333,D.top-.353),
             v(0,y-.336,D.top-.49),v(0,y-.433,D.top-.541)]
        pts.extend(v(0,y-.433-1.169*(1-cos(t)),D.top-.541-1.878*sin(t))for t in np.linspace(.017,pi/2,32))
        pts+=[v(0,y-1.646,D0+.478),v(0,y-1.646,D0-.053),v(0,y+.169,D0-.053)]
        f.extrude(m,[v(-.191,w.y,w.z)for w in pts],X*.382)
        for s in [-1,1]:
            f.tube(edge,[v(.192*s,p.y+.092,p.z)for p in pts[2:-2]],.035,6)
            f.box(edge,(.198*s,y-.247,D.top-.446),(.078,.277,.236))
        f.box(edge,(0.,y-.231,D.top-.234),(.545,.478,.105))
        f.box(edge,(0.,y-.276,D.top-.337),(.502,.43,.101))
        f.box(wall,(0.,y-1.191,D0-.093),(.495,1.132,.272))
        g.join(f,ORIGIN,rotz(a+pi/24))
