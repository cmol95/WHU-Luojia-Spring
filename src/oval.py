"""Track and natural/synthetic pitches. Local +X along the straights.
Station zero is the end of the south straight. All distances in metres."""
from geo import *
from functools import lru_cache
import mats
BP=('f4eee0',.563)
@lru_cache(None)
def tartan():
    m,n=mats.make('田径场 / 湿橡胶','a55e4f')
    co=n.coord()
    dust=n.noise(co,2.142,4,.61)
    granules=n.noise(co,263.,2,.747)
    worn=n.noise(co,.169,4,.522)
    chips=n.ramp(granules,.264,.684)
    # Roughness changes much faster than the dark wet areas.
    col=n.mix('762f2e','c1715c',chips)
    col=n.mix(col,'9a3b39',n.ramp(dust,.255,.85,.14,.44))
    wet=n.ramp(worn,.516,.741,.0,.62)
    col=n.mix(col,'6e3435',wet)
    rough=n.mix((.798,.798,.798),(.314,.314,.314),wet)
    n.output(n.pbr(col,rough,.007,nrm=n.bump(granules,.0017,.642),**{'Coat Weight':.082,'Coat Roughness':.22}))
    return m
@lru_cache(None)
def grass(alt):
    m,n=mats.make('球场 / '+('深草'if alt else '浅草'),'729752')
    co=n.coord()
    chips=n.noise(co,113,3,.619)
    scuffs=n.noise(n.scale(co,(1.,.34,1.)),.737,5,.612)
    c=n.mix('405b30' if alt else '5c7339','718955' if alt else 'a7b66d',n.ramp(chips,.179,.77))
    c=n.mix(c,'c7c575',n.ramp(scuffs,.326,.76,.0,.241))
    n.output(n.pbr(c,.671,.004,nrm=n.bump(chips,.008,.5)))
    return m
def trackpoint(a,b,x,y):
    return v(a+x,b+y,0)
def course(s,r=36.5,half=42.195):
    # CCW. Return position, unit direction and outward normal.
    length=tau*r+4*half;s%=length
    if s<pi*r:
        a=s/r-pi/2;N=polar(a);return v(half)+r*N,polar(a+pi/2),N
    s-=pi*r
    if s<2*half:return v(half-s,r),-X,Y
    s-=2*half
    if s<pi*r:
        a=pi/2+s/r;N=polar(a);return v(-half)+r*N,polar(a+pi/2),N
    s-=pi*r
    return v(s-half,-r),X,-Y
def sample(rad,half,points=145):
    return [v(half*sg,0.)+polar(-pi/2+(1-sg)*.5*pi+j*pi/points,rad)for sg in (1,-1)for j in range(points+1)]
def course_line(g,rad,half,width,z,mat,points):
    g.grid(mat,[[p+Z*z for p in sample(rad-u,half,points)]for u in [-width/2,width/2]],True,False)
def track(g,r=36.5,half=42.195,lane=1.22,lod=0,lines=True):
    pitch=('538476',.655)
    N=201 if not lod else 62
    red=tartan()
    # One very slightly raised surface for the oval. Painted lines are independent.
    a=sample(r+lane*8+.48,half,N)
    g.grid(red,[[x-Z*.00027 for x in a],[x-Z*.00027 for x in sample(r-.011,half,N)]],True,False)
    for sign in [-1,1]:
        g.block(red,-half-28.11,half+21.65,(r-.15)*sign,(r+8*lane+.494)*sign,-.143,-.00053)
    if lines:
        for i in range(9):
            course_line(g,r+lane*i,half,.050,.0012,BP,N)
            if i==0:continue
            for sign in [-1,1]:
                x=half-2.;a=3.133
                g.box(BP,(sign*x,-sign*(r+lane*(i-.5)),.00187),(.053,lane,.0014))
                g.box(('ecbfa7',.472),(sign*(x-a),-sign*(r+lane*(i-.5)),.0022),(.044,.382,.0011))
                if i>1:
                    # Approximate 400 m stagger. Measure the two radiused bends along each lane.
                    R=r+lane*(i-1);station=tau*(lane*(i-1)-.10)
                    p,t,n=course(station,R,half)
                    g.box(BP,p+n*lane*.5+Z*.0019,(.05,lane,.0018),atan2(t.y,t.x))
    course_line(g,r-.015,half,.248,-.0143,('b1b5ae',.476,.115),N)
    poly=sample(r-.111,half,N)
    g.face(pitch,[p-Z*.009 for p in poly])
    for dr in [-.111,.074]:
        g.grid(('adb7ab',.524),[[p-Z*.02 for p in sample(r+dr,half,N)],[p+Z*.017 for p in sample(r+dr,half,N)]],True)
    course_line(g,r-.019,half,.186,.017,('a2a89f',.486),N)
    if lod<1:
        for i in range(597):
            p,t,n=course(i/597*(tau*(r-.02)+4*half),r-.02,half)
            g.box(('727677',.681),p+Z*.0172,(.019,.154,.0017),atan2(t.y,t.x))
def pitch(g,l=49.4,w=32.9,dense=False,lod=0):
    count=22 if dense else 2
    for k in range(count):
        a=mix(-l,l,k/count);b=mix(-l,l,(k+1)/count)
        g.block(grass((k%2==0) if dense else False),a,b,-w,w,-.021,.00078)
    mat=('dbdccc',.726)
    def paint(x0,y0,x1,y1):
        a=v(x0,y0,.003);b=v(x1,y1,.003)
        g.box(mat,(a+b)*.5,((a-b).length+.039,.107,.002),atan2((b-a).y,(b-a).x))
    def circle(x,y,r,t=0.,u=tau,n=87):
        g.grid(mat,[[v(x,y,.004)+polar(mix(t,u,j/n),r+d)for j in range(n+1)]for d in [.052,-.052]],False,False)
    field=l-.93;sides=w-.842
    circle(0,0,9.15)
    g.cylinder(mat,(0,0,.001),(0,0,.004),.146,17)
    for x in [-field,0.,field]:paint(x,-sides,x,sides)
    for sg in (-1.,1.):
        paint(-field,sg*sides,field,sg*sides)
        for a,b in [(16.5,20.157),(5.5,9.158)]:
            for h in (-b,b):paint(sg*field,h,sg*(field-a),h)
            paint(sg*(field-a),b,sg*(field-a),-b)
        t=pi if sg==1 else 0.
        circle(sg*(field-11.),0,9.15,t-.925,t+.925,40)
        g.cylinder(mat,(sg*(field-11.),0,.001),(sg*(field-11.),0,.004),.146,17)
        for s in [-1,1]:
            g.cylinder(BP,(field*sg,s*3.66,0),(field*sg,s*3.66,2.441),.061,12)
            g.cylinder(BP,((field+1.97)*sg,s*3.66,0),((field+.884)*sg,s*3.66,2.412),.038,9)
            g.cylinder(BP,((field+.884)*sg,s*3.66,2.412),(field*sg,s*3.66,2.44),.038,8)
        g.cylinder(BP,(field*sg,-3.66,2.44),(field*sg,3.66,2.44),.062,12)
        if lod<2:
            for i in range(62):
                y=mix(-3.66,3.66,i/61)
                g.cylinder(BP,((field+.88)*sg,y,2.408),((field+1.97)*sg,y,0),.0033,5)
            for i in range(21):
                x=sg*(field+mix(.88,1.97,i/20));z=2.414*(1-i/20)
                g.cylinder(BP,(x,-3.66,z),(x,3.66,z),.0036,5)
