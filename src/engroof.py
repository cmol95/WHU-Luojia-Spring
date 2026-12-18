"""Two distinct roofs over the administration building. Glass over a square
atrium, lower eaves of dark blue rolled tile. Finial from overhead and oblique views."""
from hallstone import *
BRONZE=('735d4d',.331,.237);PATINA=('699fa0',.282,.463)
HIP=('cabb9b',.471,.194);HIPOLD=('958973',.526,.103)
EAVE=('afac9a',.438,.184)
BLUE=('252f59',.341,.173)
@lru_cache(None)
def glaze(i):
    col=['1a2656','202b63','1b2f62','2d3974','183054','3c5180'][i]
    m,n=mats.make('行政楼 / 宝蓝筒瓦 '+str(i),col)
    a=n.coord()
    q=n.noise(a,5.8,4,.67)
    high=n.ramp(n.noise(a,53.,4,.631),.411,.782,.0,.19)
    albedo=n.tint(col,n.mix('9e8d8c','fbfffe',q),.53)
    albedo=n.mix(albedo,'565f70',high)
    n.output(n.pbr(albedo,n.ramp(q,.231,.751,.111,.372),.015,nrm=n.bump(q,.00263,.587),
          **{'Coat Weight':.42,'Coat Roughness':.134}))
    return m
def beast(g,p,yaw,k,kind):
    """Local right is the downhill direction. A small stone horse, then crouching animals."""
    t=Mesh()
    m=HIP
    t.box(m,(0,0,.044),(.226,.142,.103))
    if kind<0:
        t.ball(m,(-.014,0,.198),(.189,.067,.085),10,6)
        for a in [-1,1]:
            for j in [-1,1]:
                t.beam(m,(a*.108,.044*j,.184),(a*.133,.044*j,.069),.036,.045)
        t.tube(m,[v(.096,0,.176),v(.124,0,.323),v(.211,0,.348),v(.256,0,.312)],[.075,.061,.049,.043],8)
        t.ball(m,(-.027,0,.307),(.067,.076,.127),10,7)
        t.ball(m,(-.014,0,.457),.059,9,6)
        t.lathe(m,(-.036,0,.492),[(.088,0),(.073,.023),(.043,.042),(.033,.068)],10)
        t.beam(m,(-.011,.042,.391),(.119,.031,.283),.035)
        t.tube(m,[v(-.168,0,.201),v(-.241,0,.269),v(-.271,0,.132)],.042,7)
    else:
        t.ball(m,(-.027,0,.154),(.113,.067,.084),9,5)
        t.ball(m,(.078,0,.233),(.068,.062,.083),9,5)
        t.ball(m,(.126,0,.219),(.057,.044,.034),7,5)
        for a in (-1,1):
            t.beam(m,(.074,.036*a,.274),(.057,.046*a,.334+.023*(kind%3)),.026)
            t.beam(m,(.032,.033*a,.192),(.117,.055*a,.104),.044)
        if kind%2:
            t.tube(m,[v(-.114,0,.116),v(-.162,0,.206),v(-.149,0,.277)],.027,7)
        else:t.ball(m,(-.085,0,.231),(.126,.048,.047),7,5)
    g.join(t,p,rotz(yaw),k)
def side(upper=False,lod=0):
    g=Mesh();rng=random.Random(68+int(upper))
    w=U if upper else R;d=1.441 if upper else U-1.457
    bottom=TOP if upper else E
    lift=P.glass if upper else P.lip
    rise=QTOP-2.794-TOP if upper else TOP-E-1.225
    n=27 if upper else 19
    def at(x,t):
        s=clamp((abs(x)-w*.693)/(w*.307))
        return v(x,mix(-w,-d,t),bottom+rise*(t*.789+t*t*.211)+lift*s**2.87*(1.-t))
    def hip(t):return at(mix(w,d,t),t)
    def grid(j,f=0.):
        t=j/n;a=mix(w,d,t)
        return [at(a*i/41,t)+Z*f for i in range(-41,42)]
    rows=[grid(i)for i in range(n+1)]
    g.grid(glazing(1) if upper else BLUE,rows)
    if not upper:g.grid(wash(2),[[p-Z*.189 for p in row]for row in rows],flip=True)
    g.grid(HIP,[rows[0],[p-Z*.186 for p in rows[0]]])
    # Transverse ties under the lantern. Secondary mullions make separate panes.
    if upper:
        for j in range(1,n+1):
            if j%3:continue
            g.tube(METAL,[p+Z*.041 for p in grid(j)],.027,6)
            if j%6==0:g.tube(METAL,[p-Z*.033 for p in grid(j)],.049,7)
        for j in range(-31,32):
            x=w*j/32
            end=clamp((w-abs(x))/(w-d))
            pts=[at(x,end*i/12)+Z*.023 for i in range(13)]
            g.tube(SASH,pts,.0125,5)
    else:
        count=round(2*w/.205);d0=2*w/count
        for j in range(1,count):
            x=-w+d0*j;end=min(1.,(w-abs(x))/(w-d))
            l=max(2,round(10*end));ps=[at(x,end*i/l)+Z*.031 for i in range(l+1)]
            k=rng.choice([0,1,1,1,2,2,3,4])
            g.tube(glaze(k),ps,.061,8)
            a=ps[0]
            g.cylinder(glaze(3),a-Y*.183,a+Y*.013,.071,11)
            if not lod:
                g.ring(glaze(4),a-Y*.181,Y,.052,.008,10,5)
                for u in range(1,round(end*13.5)):
                    t=u/13.5
                    p0=at(x,t)+Z*.032;e0=(at(x,t+.013)-p0+Z*.032).normalized()
                    g.cylinder(glaze(k),p0-e0*.016,p0+e0*.015,.068,8)
                a0=at(x+d0*.5,.0)-Y*.132
                g.extrude(glaze(k),[a0-X*.076,a0+X*.076,a0-Z*.089],Y*.179)
            g.beam(EAVE,ps[0]-Z*.267,at(x,min(end,1.77/(w-d)))-Z*.212,.093,.121)
    for i in range(-4,5):
        off=2*w*i/(7. if upper else 10.)
        if abs(off)>=w:continue
        t=min(1.,(w-abs(off))/(w-d))
        ps=[at(off,t*j/13)for j in range(14)]
        g.tube(HIPOLD,[q+Z*.033 for q in ps],.089,7)
        g.tube(HIP,[q+Z*.106 for q in ps],.044,8)
        if upper:
            for s in [-1,1]:g.tube(METAL,[q-Z*.066+X*s*.046 for q in ps],.05,6)
    g.tube(HIPOLD,[p-Z*.162+Y*.074 for p in rows[0]],.067,8)
    # One curved hip per quadrant, including the round pendant beneath each tip.
    slope=[hip(j/33)for j in range(34)]
    for off,rad,m in [(0,.161,HIPOLD),(.146,.113,HIP),(.232,.067,HIPOLD)]:
        g.tube(m,[p+Z*off for p in slope],rad,10)
    for j in range(1,22):
        p=hip(j/23)
        g.ball(HIP,p+Z*.259,(.081,.081,.081),7,5)
    tip=hip(0)
    g.lathe(HIP,tip,[(.144,-.342),(.43,-.293),(.491,-.166),(.473,-.118),(.32,-.029),(.251,.004)],23)
    g.ring(HIPOLD,tip-Z*.24,Z,.454,.032,32,6)
    k=.876 if upper else 1.
    beast(g,tip+Z*.22,-pi*.25,k,-1)
    for i in range(6 if upper else 8):
        u=(i+1.236)*.402/(sqrt(2)*(w-d))
        beast(g,hip(u)+Z*.247,-pi*.25,k,i)
    at1=hip(.334 if upper else .55)
    for sign in (-1,1):
        g.tube(HIP,[at1+Z*.18,at1+Z*.481+v(sign*.164,sign*.164,.0),at1+Z*.611],.109,8)
    return g
def roof(lod=0):
    g=Mesh()
    for upper in [False,True]:
        tile=side(upper,lod)
        for i in range(4):g.join(tile,v(0,C),rotz(i*pi/2))
    # Lantern between the two eaves.
    a=U-1.379
    for j in range(4):
        t=Mesh()
        for x in np.linspace(-a,a,8):
            t.block(BRONZE,x-.097,x+.097,-a-.073,-a+.111,TOP-1.683,TOP+.339)
        for i in range(7):
            x=mix(-a,a,(i+.5)/7)
            frame(t,x,-a+.013,TOP-1.211,TOP+.157,2*a/7-.152,5,2,mat=BRONZE,pane=4,sill=False)
        for z in [TOP-1.224,TOP+.247,TOP+.536]:t.box(HIP,(0,-a,z),(2*a+.183,.347,.198))
        g.join(t,v(0,C),rotz(j*pi*.5))
    # Square head and four concentric green metal hoods with bronze separators.
    seal(g,BRONZE,0,C,a+.148,a+.148,.02,TOP-.152,.659,(a-.254,a-.254,.031))
    band(g,HIPOLD,0,C,QTOP-3.061,2.936,2.936,.458,.066)
    g.cylinder(BRONZE,(0,C,QTOP-2.607),(0,C,QTOP-2.362),1.274,65)
    for j in range(5):
        z=QTOP-2.459+j*.458;r=1.346-j*.184
        g.lathe(PATINA,(0,C,z),[(r*.782,-.043),(r,.018),(r,.096),(r*.892,.137),(r*.777,.381),(r*.724,.486)],72)
        g.ring(HIP,(0,C,z+.079),Z,r,.036,72,9)
        g.ring(BRONZE,(0,C,z+.164),Z,r*.87,.064,72,9)
    g.ball(PATINA,(0,C,QTOP-.093),(.528,.528,.199),32,15)
    return g
