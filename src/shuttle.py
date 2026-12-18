"""Road-conforming suspension and steering of the two WHU shuttles."""
from geo import *
from functools import lru_cache
import mats,ornament,bicycles,actors,whubus
MODEL=whubus.fit('white')
TRACK=MODEL.track;WB=MODEL.wheelbase;RR=MODEL.wheel_radius;HALF=max(MODEL.front,MODEL.rear)
SEAL=('161917',.376,.071);ALLOY=('b9b9b0',.284,.668);RUBBER=('232624',.554);SILL=('757673',.353,.314);CHROME=('c7c8c5',.176,.876)
def coach(where):return whubus.bus(where,'white')
@lru_cache(None)
def wheel(side,rear=False):
    g=Mesh()
    ax=side*X;q=Q(Y,pi/2*side)
    r=[(.236,-.089),(.277,-.112),(.332,-.097),(.355,-.079),(.362,-.059),(.363,-.052)]
    for k in range(3):
        u=.041*(k-1)
        r.extend([(.363,u-.0041),(.355,u-.0034),(.355,u+.0033),(.363,u+.0042)])
    r.extend([(.363,.052),(.362,.059),(.355,.079),(.332,.097),(.301,.108),(.285,.109),(.271,.108),(.26,.103),(.235,.094),(.222,.083),(.219,.063)])
    g.lathe(bicycles.tyre(),v(),r,96,q,caps=False)
    for h,u in [(.289,.109),(.322,.101),(.276,.108)]:g.ring(RUBBER,ax*u,ax,h,.00173,56,4)
    lip=.093
    depth=.029 if rear else .082
    profile=[(.235,-.089),(.235,.082),(.24,.087),(.239,.093),(.221,.095),(.219,.056),(.204,.043)]
    if rear:profile.extend([(.186,.019),(.166,-.013),(.151,-.027),(.112,-.022),(.096,-.012),(.089,.012),(.061,.015),(.046,.019)])
    else:profile.extend([(.183,.063),(.153,.092),(.132,.098),(.113,.088),(.075,.078),(.062,.091),(.046,.094)])
    g.lathe(ALLOY,v(),profile,56,q)
    for i in range(10 if rear else 6):
        t=tau*i/(10 if rear else 6)
        b=Y*cos(t)+Z*sin(t);h=-Y*sin(t)+Z*cos(t)
        if rear:
            g.cylinder(SEAL,ax*.001+b*.17,ax*.029+b*.183,.0157,12)
        else:
            pos=ax*.088+b*.178
            g.ball(SEAL,pos,(.014,.019,.037),16,9,Q(X,t)@Q(Z,-side*.66))
        g.cylinder(CHROME,ax*(depth-.024)+b*.094,ax*(depth+.013)+b*.094,.0141,6)
        g.cylinder(SILL,ax*(depth+.013)+b*.094,ax*(depth+.017)+b*.094,.0097,9)
    g.ring(SILL,ax*(.023 if rear else .096),ax,.148,.004,36,5)
    g.ring(ALLOY,ax*(.046 if rear else .085),ax,.114,.0058,36,6)
    g.cylinder('iron',-ax*.209,ax*(depth+.014),.058,24)
    g.cylinder(SEAL,ax*(depth+.014),ax*(depth+.031),.061 if not rear else .054,24)
    g.cylinder(SILL,ax*(depth+.031),ax*(depth+.033),.042,24)
    g.ring(ALLOY,ax*(depth+.026),ax,.051,.005,24,6)
    return g.mesh('辐板轮 / '+('后桥' if rear else '转向轮'))
def fitment(d):
    for sg in [-1,1]:
        for end in [-1,1]:
            twin=not d.white and end<0
            tracks=(.895,.665) if twin else (d.track,)
            for n,offset in enumerate(tracks):
                yield sg,end,n,offset
def placed(where,car,d):
    tires=[]
    for sg,end,n,offset in fitment(d):
        s=d.wheel_radius/.363
        name='校巴 / '+('前' if end>0 else '后')+('右' if sg>0 else '左')+('内轮' if n else '轮')
        ob=put(wheel(-sg if n else sg,end<0),name,where,v(sg*offset,end*d.axle,d.wheel_radius),scale=s if d.white else (.215/.221,s,s),parent=car)
        ob['axle']=int(end>0);ob['side']=sg;ob['secondary']=bool(n)
        tires.append(ob)
    return tires
def distance(f):
    t=(f-1.)/71.
    return 31.139+15.894*t+.397*sin(2*pi*t)
def datum(px,py):
    import junction as j
    z=j.height(px,py)
    nx=j.height(px-.16,py)-j.height(px+.16,py)
    ny=j.height(px,py-.16)-j.height(px,py+.16)
    return v(px,py,z),v(nx,ny,.32).normalized()
def geometry(s):
    import junction as j
    at=s*25
    def point(k):
        i=int(k)
        return j.drive[i,:2]+(j.drive[i+1,:2]-j.drive[i,:2])*(k-i)
    def adjusted(k):
        d=point(k+9.)-point(k-9.)
        left=np.array([-d[1],d[0]])/np.linalg.norm(d)
        return point(k)+left*.214*math.exp(-((k*.04-41.88)/5.48)**2)
    back=adjusted(at)
    fw=adjusted(at+11.33)-adjusted(at-11.33)
    fw/=np.linalg.norm(fw)
    right=np.array([fw[1],-fw[0]])
    return {(i,side):datum(*(back+fw*(i*WB)+right*(side*TRACK))) for i in [0,1] for side in [-1,1]}
def run(where):
    car=coach(where)
    tires={}
    for axle in range(2):
        for side in [-1,1]:
            k=(axle,side)
            ob=put(wheel(side,axle==0),'校巴 / '+('前' if axle else '后')+('右' if side>0 else '左')+'轮',where,scale=RR/.363)
            ob.rotation_mode='QUATERNION';ob['axle']=axle;ob['side']=side
            tires[k]=ob
    acc={k:0. for k in tires}
    last={};prev={}
    def key(obj,pos,q):
        if obj in prev and q.dot(prev[obj])<0.:q.negate()
        prev[obj]=q.copy()
        channel(obj,'location',f,pos)
        channel(obj,'rotation_quaternion',f,q)
    for f in range(-3,77):
        s=distance(f)
        g=geometry(s)
        before=geometry(s-.283);after=geometry(s+.283)
        for k,(p,u) in g.items():
            if k in last:acc[k]+=(p-last[k]).length
            last[k]=p.copy()
            forward=(after[k][0]-before[k][0]).normalized()
            across=forward.cross(u).normalized()
            face=u.cross(across)
            rot=Matrix((across,face,u)).transposed().to_quaternion()
            key(tires[k],p+RR*u,rot@Q(X,-acc[k]/RR))
        rear=.5*(g[0,1][0]+g[0,-1][0]);front=.5*(g[1,1][0]+g[1,-1][0])
        lateral=.5*(g[0,1][0]+g[1,1][0]-g[0,-1][0]-g[1,-1][0])
        ahead=(front-rear).normalized()
        up=lateral.cross(ahead).normalized()
        rot=Matrix((ahead.cross(up),ahead,up)).transposed().to_quaternion()
        key(car,(front+rear)*.5,rot)
    for ob in [car,*tires.values()]:linear(ob)
    car['wheelbase_m']=WB;car['track_m']=2.*TRACK
    car['developed_m']=distance(72)-distance(1)
    return car

def traverse(where,point,road_normal,which='cream'):
    """Straight transit. Arc length, not frame number, drives wheel revolutions.
    point(f) is the midpoint between the axle contact centres in campus metres.
    """
    car=whubus.bus(where,which)
    d=whubus.fit(which);tires=placed(where,car,d)
    last=None;distance=0.;s=bpy.context.scene
    up=V(road_normal).normalized()
    for f in range(-4,s.frame_end+6):
        here=point(f)
        if last is not None:distance+=(here-last).length
        forward=(point(f+.48)-point(f-.48)).normalized()
        lateral=forward.cross(up).normalized()
        q=Matrix((lateral,forward,lateral.cross(forward))).transposed().to_quaternion()
        channel(car,'location',f,here)
        channel(car,'rotation_quaternion',f,q)
        for ob in tires:channel(ob,'rotation_euler',f,(-distance/d.wheel_radius,0.,0.))
        last=here
    for ob in [car,*tires]:linear(ob)
    car['wheelbase_m']=d.wheelbase;car['track_m']=d.track*2;car['rear_track_m']=1.56
    car['developed_m']=(point(s.frame_end)-point(1)).length
    return car
