"""Nine-Twelve Sports Field. Metric coordinates: X points along the track to
the north, Y points to the west stand. Origin midway between the bends."""
from hallstone import *
import oval
METRIC=SimpleNamespace(**json.loads((ROOT/'reference/geography/track_cameras.json').read_text('utf8'))['dimensions'])
NORTH=METRIC.lead
SOUTH=METRIC.south
A0=METRIC.yaw
QA=rotz(-pi/2+A0)
OFF=v(METRIC.x,METRIC.y)
R0=36.5;L=42.195;LANE=1.22;RO=R0+8*LANE
PAPER=('eee7dd',.55)
GREEN=('3d7765',.747)
RED=('ad3a32',.572)
HOOP=('bf522a',.427,.245)
STEEL=('386957',.378,.36)
def hall(x,y,z=0):return OFF+QA@v(x,y,z)
def xyz(x,y,z=0):return point(*hall(x,y,z))
def course(s,y=0,z=.0):
    p,t,n=oval.course(s,R0+y,L)
    return xyz(p.x,p.y,z),rotz(AZ)@(QA@t),rotz(AZ)@(QA@n)
@lru_cache(None)
def rubber(kind=0):
    dark,main,faded=[('812527','b93d37','d65e4d'),('1c5e57','3a9583','6db3a4'),('234b41','386a5a','5d8974'),('bab7b0','eee8d9','f4ece2')][kind]
    m,n=mats.make('九一二 / '+['塑胶跑道','绿道','球场','道次线'][kind],main)
    a=n.coord()
    ch=n.noise(a,195,2,.65)
    grit=n.noise(a,381,2,.484)
    rolls=n.noise(n.scale(a,(.263,1.,.741)),1.58,4,.649,.671)
    wear=n.noise(n.scale(a,(.911,.481,.518)),.137,6,.537,.381)
    a0=n.noise(a,21.981,2,.678,.031)
    grit0=n.add(n.mul(grit,.313),n.mul(ch,.737))
    col=n.mix(dark,faded,n.ramp(grit0,.324,.697))
    col=n.mix(col,main,n.ramp(rolls,.162,.824,.125,.782))
    col=n.mix(col,dark,n.ramp(wear,.437,.839,.031,.567))
    col=n.mix(col,'d6ac97',n.ramp(a0,.59,.738,0,.127))
    mr=n.mul(n.ramp(rolls,.167,.761,.701,.422),n.ramp(wear,.134,.798,1.135,.907))
    n.output(n.pbr(col,mr,nrm=n.bump(ch,.00189,.732,n.bump(grit,.00064,.691,n.bump(a0,.00142,.531))),**{'Coat Weight':.017,'Specular IOR Level':.211 if kind!=3 else .251}))
    return m
@lru_cache(None)
def turf():
    m,n=mats.make('九一二 / 返青、踩踏与补种的草坪','66843d')
    a=n.coord();x,y,z=n.split(a)
    bleached=n.noise(n.scale(a,(.6,1.,.617)),.137,6,.739,.521)
    wind=n.noise(n.scale(a,(1.,1.8,.219)),2.269,4,.693,.198)
    thin=n.noise(n.scale(a,(.461,.79,.426)),164.,3,.672,.721)
    grain=n.noise(a,33.69,5,.648,.546)
    scuff=n.add(n.mul(wind,.349),bleached)
    c=n.mix('344323','98a957',n.ramp(thin,.197,.775))
    c=n.mix(c,'374d20',n.ramp(wind,.112,.673,0.,.592))
    c=n.mix(c,'a2924c',n.ramp(scuff,.621,.944,0,.641))
    c=n.mix(c,'af8e5f',n.ramp(n.add(scuff,n.mul(grain,.692)),1.143,1.391,.0,.61))
    c=n.tint(c,n.mix('b2b981','ffffff',n.ramp(grain,.286,.738)),.63)
    n.output(n.thin(c,.094,.632,nrm=n.bump(thin,.0157,.723,n.bump(grain,.0126,.682,n.bump(wind,.021,.529)))))
    return m
def stroke(g,a,b,w=.047,z=.00149,co=None):
    p=V(a).to_3d();q=V(b).to_3d();d=q-p
    g.box(co or rubber(3),(p+q)*.5+Z*z,(d.length,w,.00128),atan2(d.y,d.x))
def arc(g,x,y,r,t=0.,u=tau,n=79,z=.002,f=.046,co=None):
    g.grid(co or rubber(3),[[v(x,y,z)+polar(mix(t,u,j/n),r+d)for j in range(n+1)]for d in [f*.5,-f*.5]],False,False)
def inner(y0,r0,ex):
    if r0<0:return []
    hw=math.sqrt(max(r0**2-ex**2,0))
    return [v(L+ex,hw),v(L+ex,-hw)]
def grass(g):
    # A cropped grass rectangle, with the four corners following the kerb.
    r=min(R0-.637,METRIC.width)
    h=METRIC.length-L+.264
    end=math.asin(h/r)
    ar=[v(L)+polar(t,r)for t in np.linspace(-pi/2,pi/2,197) if cos(t)<h/r]
    pp=[ar[0],*ar[1:len(ar)//2],*inner(0,r,h)[::-1],*ar[len(ar)//2:]]
    poly=pp+[-w for w in pp]
    g.extrude(rubber(1),[w-Z*.006 for w in poly],Z*.01)
    # Narrow green rim between grass and rubber.
    p0=[v(p.x*.997,p.y*.992,.016)for p in poly]
    g.extrude(turf(),p0,-Z*.014)
    # Two visible triangular grass cut-outs at the south bend leave a red Y.
    for s in [-1,1]:
        co=[(-57.726,1.963),(-58.419,2.18),(-61.74,2.859),(-65.171,3.866),(-69.782,5.836),
            (-73.873,8.31),(-74.691,9.357),(-74.475,10.611),(-73.038,13.319),(-69.769,17.134),
            (-66.172,20.088),(-62.82,22.738),(-60.331,24.876),(-59.872,26.458),(-59.211,26.988),
            (-58.444,26.747),(-57.931,26.137),(-57.809,25.514),(-58.162,24.462)]
        poly=[v(x,y*s,.0114)for x,y in co]
        g.extrude(turf(),poly,-Z*.017)
def number(where,x,y,angle,i):
    ob=o.label(str(i),rubber(3),(x,y,.00158),1.403,where,angle,False,.00048,'arialbd.ttf',tilt=-pi/2)
    ob.scale=(.801,1.257,1)
def track(g,where,lod):
    red=rubber(0);line=rubber(3);N=323
    # Use one continuous surface. Two straight extensions at the long-jump side.
    g.face(red,[p-Z*.00031 for p in oval.sample(RO+.124,L,N)])
    g.block(red,-L-SOUTH,L+NORTH+.048,R0-.027,RO+.164,-.043,-.00061)
    g.block(red,-L-14.786,L+.178,-RO-.163,-R0+.007,-.067,-.00067)
    for i in range(9):
        rad=R0+i*LANE
        oval.course_line(g,rad,L,.05,.00131,line,N)
        for s in [-1,1]:
            stroke(g,(s*L,s*rad),(s*(L+(NORTH if s>0 else 14.779)),s*rad))
        if i>0:
            a=LANE*(i-1)
            # Starting stagger measured from the first bend, along running line.
            station=max(0,tau*(a-.10))
            p,t,n=oval.course(station,R0+a,L)
            stroke(g,p,p+n*LANE,.051,.00146)
            q=t.to_3d()
            if not lod or i==1:
                m=p+n*LANE*.5-q*.994
                number(where,m.x,m.y,atan2(q.y,q.x)-pi*.5,i)
            for offset in [0,2.045,7.053]:
                pp,t0,n0=oval.course(station+offset+1.187,R0+a,L)
                stroke(g,pp+n0*.812,pp+n0*1.174,.044,.00161,('e8ac72',.547))
            # North start marks on the west straight.
            y=R0+a+.61
            if not lod:number(where,L+NORTH-1.024,y,pi*.5,i)
            for dx in [-7.14,-2.031,9.116,18.406,27.924,36.841,45.731,54.702,63.739,72.78,81.831]:
                stroke(g,(L-dx,y-.246),(L-dx,y+.231),.048,.00179,('c6976e',.513))
        stroke(g,(-L,rad),(-L-SOUTH,rad))
    for x in [L+NORTH,-L-1.394,L+NORTH-METRIC.stripe,L+NORTH-10.-METRIC.stripe,L,-L]:
        stroke(g,(x,R0),(x,RO),.054,.00217)
    # Blue-green gutter and the low stainless edge at the inside of the track.
    oval.course_line(g,R0-.411,L,.709,.00167,rubber(1),N)
    oval.course_line(g,R0-.216,L,.183,.018,('a1a9a0',.48,.191),N)
    for d in [-.128,-.307]:
        g.grid(SILVER,[[p+Z*z for p in oval.sample(R0+d,L,N)]for z in [.0003,.0187]],True,True)
    for i in range(551):
        u=i/551*(tau*(R0-.216)+4*L)
        p,t,n=oval.course(u,R0-.216,L)
        g.box(('71736e',.55),p+Z*.0185,(.011,.179,.0014),atan2(t.y,t.x))
    grass(g)
    # The white edges of the approach between the two triangular grass
    # inserts in the southern bend. End before the inner metal kerb.
    for s in (-1,1):
        stroke(g,(-55.776,2.556*s),(-78.17,2.556*s),.049,.00134)
def longjump(g):
    g.block(rubber(2),-41.74,41.45,48.672,54.259,-.056,-.0003)
    g.block(rubber(0),-37.195,27.562,49.625,52.915,-.021,.002)
    for y in [49.91,51.13,52.35]:
        stroke(g,(-36.18,y),(27.431,y),.051,.004)
    g.block(('827c71',.565),-36.753,-26.107,48.778,53.898,.0026,.014)
    g.block(('c6a779',.838),-36.539,-26.315,49.093,53.559,.011,.024)
    for y in [50.488,51.724]:
        g.box(PAPER,(-25.343,y,.005),(.218,1.222,.009))
def basket(g,x,y,s,lod):
    g.box(STEEL,(x+1.12*s,y,.197),(2.099,1.361,.378))
    g.box(('388d71',.571),(x+1.211*s,y,.394),(1.627,1.429,.244))
    g.beam(STEEL,(x+1.53*s,y,.416),(x+.171*s,y,3.094),.384,.281)
    g.beam(STEEL,(x+.021*s,y,3.03),(x-1.227*s,y,3.249),.212,.162)
    for j in [-1,1]:
        g.beam(STEEL,(x+.131*s,y,2.827),(x-1.153*s,y+j*.612,3.563),.045,.045)
    a=x-1.206*s
    g.box(glazing(3),(a,y,3.479),(.027,1.812,1.056))
    for h,w,z0 in [(1.106,1.852,3.481),(.451,.591,3.281)]:
        for j in [-1,1]:
            g.box(PAPER,(a-s*.025,y+w*.5*j,z0),(.032,.038,h))
            g.box(PAPER,(a-s*.025,y,z0+h*.5*j),(.038,w,.04))
    g.box(HOOP,(a-s*.099,y,3.042),(.217,.151,.052))
    basket=v(a-.389*s,y,3.051)
    g.ring(HOOP,basket,Z,.226,.011,39,7)
    if lod<1:
        for i in range(13):
            ang=tau*i/13
            for t in [-1,1]:
                g.tube(PAPER,[basket+polar(ang+t*j*.101,.226-j*.012,-j*.064) for j in range(8)],.0038,5)
def courts(g,lod):
    co=rubber(3)
    g.block(rubber(2),-56.712,65.247,-65.712,-46.629,-.089,-.001)
    for x,y,w,h,b in [(-33.812,-55.545,14.,7.5,1),(1.227,-55.682,14.,7.5,1),(29.606,-55.697,9.,4.5,0),(51.547,-55.144,9.,4.5,0)]:
        stroke(g,(x,y-h),(x,y+h))
        for s in [-1,1]:
            stroke(g,(x+s*w,y-h),(x+s*w,y+h))
            stroke(g,(x-w,y+s*h),(x+w,y+s*h))
            if b:
                d=x+s*(w-5.8)
                g.box(RED,(x+s*(w-2.895),y,.00017),(5.789,4.867,.001))
                arc(g,d,y,1.792)
                for k in [-1,1]:stroke(g,(d,y+k*2.453),(x+s*w,y+k*2.453))
                stroke(g,(d,y-2.451),(d,y+2.451))
                a=x+s*(w-1.575)
                arc(g,a,y,6.75,.5*pi,1.5*pi if s>0 else -.5*pi)
                arc(g,a,y,1.25,.5*pi,1.5*pi if s>0 else -.5*pi)
                for j in [-1,1]:stroke(g,(a,y+j*6.75),(x+s*w,y+j*6.75))
                basket(g,x+s*w,y,s,lod)
            else:
                stroke(g,(x+s*3.,y-h),(x+s*3.,y+h))
                g.cylinder(SILVER,(x,y+s*5.28,0),(x,y+s*5.28,2.667),.06,12)
        if b:
            g.cylinder(RED,(x,y,-.001),(x,y,.00112),1.796,42)
            arc(g,x,y,1.801)
        elif not lod:
            g.box(PAPER,(x,y,2.421),(.053,10.556,.062))
            for j in range(-48,49):g.box('ink',(x,y+.098*j,1.925),(.004,.004,.936))
            for j in range(11):g.box('ink',(x,y,1.456+.093*j),(.004,9.554,.004))
@lru_cache(None)
def field(lod=0):
    g=Mesh();where=asset('田径场 / 红色八道与东西场地')
    g.block(rubber(1),-90.88,92.451,-69.374,65.471,-.316,-.0064)
    track(g,where,lod)
    longjump(g);courts(g,lod)
    g.done('跑道 / 400 米、跳远沙坑、篮球与排球场',where)
    return where
def build(where,lod=0):
    put(field(lod),'九一二 / 田径场',where,point(*OFF),AZ+QA.to_euler().z)
