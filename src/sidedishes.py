"""Steaming line at Meiyuan. Earthenware, lotus root, chilli, julienned potato and pork."""
from geo import *
from hall import A,AZ,P
from functools import lru_cache
import cine,mats,hot
from unit import roll
IVORY=('e6eae1',.235)
GREEN=('85b645',.225)
def bowl():
    g=Mesh()
    g.lathe(GREEN,v(),[(.0376,0),(.0436,.0003),(.0441,.0037),(.049,.0062),(.0591,.0136),(.0661,.0218),(.0706,.0304),(.0718,.0367),(.0709,.0379)],67,caps=False)
    g.lathe(IVORY,v(),[(.0718,.0362),(.0721,.0377),(.0717,.039),(.07,.0396),(.0688,.0386),(.0678,.036),(.0664,.0314),(.0628,.025),(.0574,.0181),(.051,.0129),(.043,.0091),(.023,.0082),(.0001,.0082)],72,caps=False)
    for t in [0.,pi]:
        p=polar(t,.06414,.0288)
        q=rotz(t)@Q(Y,-1.006)
        g.cylinder(('2c7547',.389),p-q@Z*.0002,p+q@Z*.00029,.0061,28)
        g.ring(IVORY,p+q@Z*.00031,q@Z,.00509,.000345,19,5)
        for k in range(4):
            g.ball(IVORY,p+q@v(-.00042+.000163*k,0,.00035),(.00394,.00079,.0001),12,5,q@rotz(.91*k))
    return g.mesh('小碗 / 青绿釉边')
def lotus(g,p,q,d,m,seed):
    """A nine-hole lotus root. Each sector is a closed O-grid around a real perforation.
    Adjacent sectors share matched radial cuts and an open central lumen."""
    r=random.Random(seed)
    z0=r.uniform(.00132,.00193)
    n=r.choice([7,8,8,8,9])
    t=tau/n
    def c(a,h):
        return polar(a,h*(1+.061*cos(3*a+1.41)+.025*sin(7*a+seed)),0)
    def at(w,z):
        return p+q@v(w.x*d,w.y*d*(.899+.093*sin(seed)),z0*z+.00047*cos(w.y*3.724+seed)+.00067*sin(w.x*4.012+w.y))
    for i in range(n):
        a=t*i
        start=a-.5*t
        shell=[c(start+t*j/9,1.) for j in range(10)]
        inner=[c(start+t*j/9,.132) for j in range(10)]
        end1=[c(a+t*.5,1.-.868*j/6) for j in range(1,6)]
        end0=[c(start,.132+.868*j/6) for j in range(1,6)]
        outer=shell+end1+inner[::-1]+end0
        origin=polar(a+r.uniform(-.034,.039),r.uniform(.518,.616))
        rad=r.uniform(.192,.263)
        inside=[]
        for j,w in enumerate(outer):
            vv=rotz(-a)@(w-origin)
            b=atan2(vv.y,vv.x)
            inside.append(origin+rotz(a)@v(cos(b)*(rad+.054),sin(b)*(rad*.697)*(1.+.158*cos(b)),0))
        for k in [1,-1]:
            g.grid(m,[[at(mix(w,u,s),k) for w,u in zip(outer,inside)] for s in [0.,.43,.89,1.]],True,True,k<0)
        g.grid(m,[[at(w,z) for w in inside] for z in [1.,.86,-.84,-1.]],True,True)
        g.grid(m,[[at(w,z) for w in shell] for z in [-1.,-.89,.82,1.]])
        g.grid(m,[[at(w,z) for w in inner] for z in [1.,.88,-.85,-1.]])
def smallmeat(g,p,q,r,kind=0,scale=1.):
    m=hot.food(r.choice(['ad845f','bd8d62','ae7f59','cda17a']) if not kind else r.choice(['ab4a1e','923011','b0521f']),'肉片',.363,.211)
    x=scale*r.uniform(.01,.018);y=scale*r.uniform(.0051,.014);z=scale*r.uniform(.00256,.00489)*(2.1 if kind else 1.)
    def f(u):return math.copysign(abs(u)**.596,u)
    rings=[]
    for zz,h in [(-1.,.317),(-.814,.816),(-.311,1.),(.291,1.01),(.753,.908),(.941,.652),(1.,.295)]:
        layer=[]
        for i in range(17):
            a=tau*i/17.;rho=r.uniform(.886,1.097)*h
            layer.append(p+q@v(x*rho*f(cos(a)),y*rho*f(sin(a)),z*zz*r.uniform(.86,1.135)+.00121*cos(7*zz+3*a)))
        rings.append(layer)
    g.grid(m,rings,True,True,caps=True)
    for i in range(3):
        w=r.uniform(.176,.664);t=r.random()*x*.35
        path=[p+q@v(.73*x*u,w*y+.0013*cos(5.544*u+t*371),z*(.727+.194*cos(u*3.77))+.00034*cos(6*u)) for u in np.linspace(-1,1,11)]
        g.tube(hot.food('eac59c' if not kind else 'd6763b','油脂',.325,.323),path,r.uniform(.00032,.00087),5)
def veg(g,p,q,r,c,l=.019,w=.006,h=.0018):
    m=hot.food(c,'配菜',.347,.218)
    s=r.uniform(-1.31,1.79);f=r.uniform(.57,1.)
    rows=[]
    for t in np.linspace(-1,1,9):
        xx=.5*l*t;zz=t*t*w*f+.033*l*sin(s*t*3.)
        rows.append([p+q@v(xx,w*.5*(k+.46*cos(t*1.25)),zz+h*hh+.44*h*sin(t*s+k)) for k,hh in [(-1,0),(-.86,-.49),(.71,-.47),(.97,-.17),(.91,.394),(-.834,.493)]])
    g.grid(m,rows,True,True,caps=True)
def pepper(g,p,q,r):
    m=hot.food(r.choice(['bb461a','ab3318','ac3f1f','ae2510']),'红椒',.264,.366)
    w=r.uniform(.00344,.0061)
    profile=[(w*.879,-.003),(w,-.0019),(w,.00241),(w*.917,.0033),(w*.598,.00311),(w*.636,-.00289)]
    g.lathe(m,p,profile+[profile[0]],14,q,caps=False)
def surface(g):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons(g.verts,g.faces)
def settle(g,offset,bed):
    pts=g.verts[offset:]
    limits=[]
    for p in pts[::max(1,len(pts)//140)]:
        p=V(p)
        hit=bed.ray_cast(v(p.x,p.y,.18),-Z,.19)[0]
        if hit is not None:limits.append(hit.z-p.z)
    if limits:
        shift=min(.00048,max(limits)-.00068)
        if abs(shift)>.00012:g.verts[offset:]=[V(p)+Z*shift for p in pts]
def filling(seed,kind):
    r=random.Random(98121+seed);g=Mesh()
    dark=kind==2
    col=['c18136','edc465','893418','b68f2c'][kind]
    m=hot.food(col,'汤汁',.323,.281)
    g.lathe(m,v(),[(.009,.009),(.045,.01),(.054,.0165),(.058,.0216),(.059,.0223),(.028,.024),(.002,.029)],28)
    materials=[hot.food(c,'莲藕',.327,.221) for c in ['eec998','ffe9bf','f5dab2','f5deb8','ecd4a2']]
    if kind==0:
        for j in range(25):
            a=tau*j*.618;h=r.uniform(.014,.041)
            p=polar(a,h,.019+(.008*j/25)+.007*(1-h/.041))
            q=rotz(a+r.uniform(-.664,.664))@Q(Y,r.uniform(-.703,.679))
            if j%3==2:smallmeat(g,p,q,r)
            else:veg(g,p,q,r,r.choice(['e2b885','efd6a3','e5ca8f']),.028,.012,.006)
        for j in range(7):
            a=tau*j/7+seed*.612
            z=.031+r.uniform(0,.0056)
            p=polar(a,r.uniform(.032,.04),z)
            q=rotz(a)@Q(Y,r.uniform(-.927,-.494))@Q(Z,r.random()*tau)
            lotus(g,p,q,r.uniform(.0197,.02553),r.choice(materials),seed*131+j)
        for j in range(12):
            a=tau*j*.618;h=r.uniform(.007,.041)
            p=polar(a,h,.0511-h*.243+r.uniform(-.004,.0038))
            q=rotz(a+r.uniform(-.771,.613))@Q(Y,r.uniform(-.874,.149))
            smallmeat(g,p,q,r)
        bed=surface(g)
        for j in range(4):
            o=len(g.verts)
            a=tau*j*.25+seed*.682+.21
            p=polar(a,r.uniform(.014,.022),.0515+.00394*j)
            q=rotz(a)@Q(Y,r.uniform(-.481,.699))@Q(Z,.372*j)
            lotus(g,p,q,r.uniform(.0187,.0251),r.choice(materials),seed+j*811)
            settle(g,o,bed)
        bed=surface(g)
        for j in range(5):
            o=len(g.verts)
            a=tau*j*.2+seed*4.
            p=polar(a,r.uniform(.019,.043),.05761+.0048*sin(a*7))
            q=rotz(a+.3)@Q(Y,r.uniform(-.169,.472))
            if j%2:smallmeat(g,p,q,r,0,.827)
            else:veg(g,p,q,r,r.choice(['c73c13','cb3916','d0852c','71802c']),.0225,.0057,.0024)
            settle(g,o,bed)
    if kind==1:
        for j in range(269):
            a=r.random()*tau
            h=r.uniform(.004,.043)
            p=polar(a,h,.021+.032*j/269+.011*cos(h*47))
            q=rotz(a+r.uniform(.827,2.23))@Q(Y,r.gauss(0,.149))
            w=r.uniform(.00165,.0029)
            veg(g,p,q,r,r.choice(['ffdc59','ffda52','ffea77','ffe664','ffe352','f9d444','ffee98','ffdf62']),r.uniform(.036,.078),w,r.uniform(.00134,.00239))
    if kind==2:
        for j in range(43):
            h=r.uniform(.001,.042)
            a=j*2.39997
            p=polar(a,h,.027+.031*j/43+.008*cos(54.*h))
            q=rotz(r.uniform(0,tau))@Q(Y,r.uniform(-1.12,.848))
            smallmeat(g,p,q,r,1,r.uniform(.886,1.294))
    if kind==3:
        for j in range(65):
            a=j*2.4
            h=r.uniform(.005,.045)
            p=polar(a,h,.028+.022*j/65+.009*cos(h*52))
            q=rotz(r.uniform(-pi,pi))@Q(Y,r.uniform(-.982,1.041))
            c=r.choice(['f7bc40','e2371b','ffa328','e6561c','fbd342','ffcc52'])
            hot.daikon(g,hot.food(c,'番茄炒蛋',.358,.238),p,q,r,.0165)
    bed=surface(g)
    for j in range([15,18,19,9][kind]):
        o=len(g.verts)
        a=j*2.3999+seed
        h=r.uniform(.016,.051)
        p=polar(a,h,(.060 if kind else .059)+.012*cos(55*h)+r.uniform(-.006,.003))
        q=rotz(r.uniform(0,tau))@Q(Y,r.uniform(-.832,.431))
        if j%6==0:pepper(g,p,q,r)
        elif j%6 in [1,2,3]:
            veg(g,p,q,r,r.choice(['628422','456218','87a84f','b8b63c','466b13']),r.uniform(.006,.018),.00483,.0021)
        else:
            g.ball(hot.food('f6dc99','姜末',.324,.25),p,(.00186,.00112,.00136),6,4,q)
        settle(g,o,bed)
    if kind==0: name='藕片炒肉'
    else:name=['','土豆丝','红烧肉','番茄炒蛋'][kind]
    return g.mesh('小碗 / '+name+' '+str(seed))


def dishline(c):
    r=random.Random(753827)
    where=layer('梅园 / 自选热菜')
    at=P(29.842,-4.765,.918)
    q=lambda x=0,y=0,z=0:at+A@v(-x,y,z)
    def steel(g,title,edge=0.):
        g.verts=[v(-a,b,c) for a,b,c in g.verts];g.faces=[fc[::-1] for fc in g.faces]
        return g.done(title,where,at,A,edge=edge)
    metal=hot.brushed()
    g=Mesh();g.block('void',-2.,3.,-.746,.62,-.184,-.017)
    g.block('darkglass',-2.631,3.44,-.594,-.393,-.374,.972)
    g.block('darkglass',-4.,6.,-.83,1.18,.871,1.12)
    g.block('paint',-3.,5.,2.51,3.,-3.111,3.452)
    g.block('paint',2.631,3.,-.762,3.241,-1.003,2.)
    g.block(metal,-2.,2.57,.348,.684,-.038,.019)
    g.block(metal,-2.,2.57,-.509,-.344,-.011,.078)
    for y in [-.351,.351]:
        g.box(metal,v(-.511,y,.011),(5.411,.018,.044))
        g.cylinder('steel',v(-2.,y,.033),v(2.195,y,.033),.006,16)
    g.box(('light','ffebca',3.375),v(.533,-.382,.286),(4.206,.062,.053))
    g.box('iron',v(.533,-.357,.312),(4.206,.072,.046))
    steel(g,'窗口 / 蒸汽保温台',.0021)
    g=Mesh()
    # Perforated plate with real holes and dark walls.
    for k in range(82):
        for j in range(21):
            center=v(-.749+k*.03241,-.3241+j*.03241,.004)
            inner=[center+polar(tau*i/16,.00352) for i in range(16)]
            outer=[center+polar(tau*i/16,.016205/max(abs(sin(tau*i/16)),abs(cos(tau*i/16)))) for i in range(16)]
            g.grid(metal,[outer,inner],True,False)
            g.grid(metal,[inner,[t-Z*.003 for t in inner]],True,True)
    steel(g,'保温台 / 孔板')
    plate=bowl();choices={}
    for i in range(-1,10):
        for j in range(4):
            if (i,j) in [(-1,3),(0,0),(4,2),(7,3),(8,1)]:continue
            kind=0 if i<=2 else 1 if i<=5 else 3 if i<=7 else 2
            seed=((i+2)*4+j+1)%({0:9,1:6,2:3,3:4}[kind])+kind*31
            if seed not in choices:choices[seed]=filling(seed+9,kind)
            x=.164*i+r.uniform(-.0088,.0074);y=.163*(j-1.5)+r.uniform(-.0051,.0049)
            p=q(x,y,.004);rot=rotz(r.uniform(-pi,pi))
            put(plate,'梅园 / 青边小碗',where,p,A@rot)
            put(choices[seed],'热菜',where,p,A@rot)
            if (i,j) in [(0,2),(1,1),(2,3),(3,1),(4,0),(5,2),(7,2),(7,3)]:
                hot.steam(where,p-Z*.032,r.uniform(.83,1.057))
    g=Mesh()
    for i in range(452):
        x=r.uniform(-.21,1.61);y=r.uniform(-.328,.59)
        s=r.random()**1.5
        z=.019 if y>.356 else .004
        if y<.35 and abs((x+.082)%.164-.082)<.046 and abs(y%.163-.0815)<.045:continue
        g.ball('raindrop',v(x,y,z+.000085),(.0031*s,.00278*s,.00116*s),9,6)
    steel(g,'水珠 / 冷凝')
    cine.light('配餐台 / 窗外','AREA',q(.124,1.289,.562),'c8ddff',24.5,(1.34,1.171),q(.14,-.019,.02))
    cine.light('档口 / 暖灯','AREA',q(.592,-.319,.269),'ffddaa',7.135,(1.748,.1231),q(.24,0,.027))
    cine.light('顶灯 / 线性','AREA',q(-.345,.213,.571),'fff5dc',7.09,(.267,.945),q(.121,0,.024))
    cine.light('翻炒 / 侧光','AREA',q(.962,.19,.514),'fff4df',9.234,(.253,.453),q(.31,.016,.051))
    def path(f,u):
        p=q(-.637+.197*u,.094+.124*u,.395+.036*u)
        t=q(.163+.273*u,.014+.021*u,.053)
        a=smooth((u-.2)*1.451)
        focus=q(.161+.302*a,.08-.015*a,.051)
        return p,t,(focus-p).length,57.718+.762*u
    roll(c.slug,55.34,6.636,path)
