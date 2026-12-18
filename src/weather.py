"""Blossom fall. Time is seconds, length is metres. No alpha textures.
The drift model uses damped rotation and horizontal eddies around a terminal descent speed."""
from geo import *
import sakura
from scatter import Grove,catalog,breeze
from functools import lru_cache
@lru_cache(maxsize=None)
def loose(index=0,lod=1):
    r=random.Random(index+761)
    g=Mesh();size=r.uniform(.0154,.0194)
    sakura.petal(g,r,v(-size*.52,0,0),Q(),size=size,half=r.uniform(.00596,.00724),bend=r.uniform(.00036,.00122),pink=r.uniform(.08,.46),level=lod,free=True)
    low=min(p.z for p in g.verts)
    g.verts=[p-Z*low for p in g.verts]
    sakura.pad(g)
    return g.mesh('散樱 · 落瓣 '+str(index))
@lru_cache(maxsize=None)
def fragments(lod=1):
    return catalog('散樱 / 颜色与折痕 '+str(lod),[loose(i,lod) for i in range(9)])
def deposit(where,seed,positions,lod=1):
    r=random.Random(seed)
    inst=Grove('落英 / 风积',fragments(lod))
    for p in positions:
        if isinstance(p,tuple) and len(p)==2:p,sz=p
        else:sz=r.uniform(.79,1.14)
        inst.add(V(p)+Z*.00047,rotz(r.uniform(0,tau)),sz,r.randrange(9))
    inst.done(where)
def stair_petals(where,seed=938):
    import dorm,avenue
    r=random.Random(seed);ps=[]
    for y,z,dp in dorm.tread_data():
        k=1.21 if y<12 else .23 if y<20 else .39 if y<40 else .74
        n=round(r.uniform(2,28)*k)
        width=2.147 if y>12 else 2.715
        for j in range(n):
            x=r.choice([-1,1])*width*(1-r.random()**3)
            at=y+r.uniform(-.34,.343)*dp
            ps.append(v(x,at,z))
            if r.random()<.177:
                for i in range(r.randrange(7)):
                    ps.append(v(x+r.uniform(-.043,.043),at+r.uniform(-.029,.029),z+.00033))
    for j in range(5300):
        x=r.choice([-1,1])*r.triangular(-2.7,26,5.75)
        y=avenue.road_y(x)+r.uniform(-3.03,3.12)
        z=avenue.road_z(x)
        ps.append(v(x,y,z+.0013))
    for j in range(600):
        x=r.uniform(-16,16);y=r.uniform(6.15,9.1)
        if 6.34<y<8.91 or abs(x)<3.2:ps.append(v(x,y,1.32))
    for j in range(410):
        x=r.uniform(-9.33,9.22);y=r.uniform(50.304,56.3)
        ps.append(v(x,y,15.675))
    for j,(start,n,dep) in enumerate(dorm.RUNS[:-1]):
        y=start+n*dep;z=dorm.grade(y)
        stop=dorm.RUNS[j+1][0]
        for jj in range(38 if j else 120):
            x=r.choice([-1,1])*(2.063*r.random() if j>=2 else 3.091*r.random())
            ps.append(v(x,r.uniform(y+.005,stop-.012),z))
    deposit(where,34,ps,1)
def drifting(where,p,frame,seed,ground=None,wind=(.62,.13),speed=.597,size=1.,lod=1,start=None,end=None,aim=True,spin=None):
    """p is the position at frame. Optional callable ground(x,y) snaps a landing,
       with a short slide. Frames are on a 24fps clock. Interpolation persists in the blend."""
    r=random.Random(seed)
    phase=r.uniform(0,tau);yaw=r.uniform(-pi,pi)
    omega=r.uniform(2.64,5.47)
    s=bpy.context.scene
    first=s.frame_start-8 if start is None else start
    stop=s.frame_end+9 if end is None else end
    index=r.randrange(9);ob=put(loose(index,lod),'飘落 · 花瓣 '+str(seed),where,p,scale=size)
    if spin is None:spin=r.uniform(-1.9,1.5)
    flip=r.uniform(1.45,2.46);phase2=r.uniform(.0,tau)
    drag=r.uniform(.683,1.025)
    def pos(t):
        q=omega*t+phase
        dx=.164*sin(q)+.177*sin(q*.431+phase2)+wind[0]*t*drag
        dy=.083*cos(q+1.31)+.147*sin(q*.691+phase)+wind[1]*t*drag
        dz=-speed*t+.056*sin(q*1.34)+.043*sin(q*2.3-1.8)+.065*cos(.823*q)+.079*sin(1.71*t+phase2)
        return v(dx,dy,dz)
    base=V(p)-pos(0)
    for f in sorted(set(range(first,stop+3,2))|{frame}):
        t=(f-frame)/24;q=omega*t+phase
        at=base+pos(t)
        if ground is not None and at.z<=ground(at.x,at.y):
            at.z=ground(at.x,at.y)+.00091
            channel(ob,'location',f,at)
            channel(ob,'rotation_euler',f,(.035,-.068,yaw+spin*t))
            if ground(at.x+.02,at.y)==ground(at.x,at.y):at.x+=.017
            channel(ob,'location',f+4,at)
            channel(ob,'rotation_euler',f+4,(0,0,yaw+spin*t+.092))
            break
        pitch=.91*sin(q)+.65*sin(q*.65)+.125*sin(q*2.6)
        roll=.66*sin(q*.83+phase)+flip*sin(q*1.238)
        heading=yaw+spin*t+.76*cos(q+phase2)
        channel(ob,'location',f,at)
        channel(ob,'rotation_euler',f,(roll,pitch,heading))
    return ob
def drop(where,p,f,secret=0,dist=.9,size=.00211):
    r=random.Random(secret)
    g=Mesh();g.ball('raindrop',(0,0,0),(size*.932,size*.94,size*1.22),13,8)
    obj=g.done('檐滴',where,p)
    for i in range(-8,3+ceil(.452*sqrt(dist)*24)):
        t=max(0,i/24);v0=Z*4.905*t*t
        channel(obj,'location',f+i,V(p)-v0+X*.082*t)
        channel(obj,'scale',f+i,(1,1,(1.13+.27*sin(i*1.62))+.53*t) if v0.z<dist else (.001,)*3)
    return obj
def loose_leaves(where,coords,seed=828):
    from garden import blade,tint
    r=random.Random(seed);g=Mesh()
    for p in coords:
        t=r.uniform(.047,.102)
        a=r.uniform(.0,tau)
        blade(g,r,V(p)+Z*.0013,polar(a,t,.004),t*r.uniform(.186,.291),tint(r,['904729','ca8637','d2a652','936234','8e6246','8b9141']),'camphor',1,.054)
        g.cylinder('twig',p,V(p)-polar(a,.017,-.0012),.0005,4)
    sakura.pad(g);g.done('零星枯叶',where)
def film_rain(where,center,width=26,height=15,n=2500,seed=9,wind=v(1,-.57,-8.2),snow=False,glint=1.38,length=.011,diameter=1.):
    # Repeated fields translate in continuous world-space motion, with no particle resets in view.
    r=random.Random(seed);s=bpy.context.scene
    duration=(s.frame_end+10)/24
    for k in range(3):
        g=Mesh()
        d=wind*r.uniform(.85,1.16)
        if snow:d=v(.43,-.14,-.78)*r.uniform(.68,1.15)
        for j in range(round(n*(1+abs(d.z)*duration/height)/3)):
            a=r.uniform(-.5,duration+.5)
            p=V(center)+v(r.uniform(-width*.5,width*.5),r.uniform(-width*.5,width*.5),r.uniform(-height*.5,height*.5))-d*a
            if snow:
                g.ball(('#ecf2f6',.62),p,(.006,.004,r.uniform(.005,.012)),5,3,basis(polar(j*2.4,1,r.random())))
            else:
                g.cylinder(('light','bfd4ea',glint),p,p+d*r.uniform(.00134,length),r.uniform(.00044,.00142)*diameter,4)
        ob=g.done('小雪' if snow else '骤雨',where)
        channel(ob,'location',-12,d*(-13/24))
        channel(ob,'location',s.frame_end+11,d*duration)
        linear(ob)


def lodged_leaf(where,pos,angle=.26,length=.077,seed=47):
    """Weathered camphor leaf. Raised midrib, cambered blade and lateral veins."""
    import mats
    r=random.Random(seed)
    mat,n=mats.make('积水 / 早春落叶','865239')
    p=n.coord('Object')
    scar=n.noise(p,92,3.83,.727,.2)
    f=n.noise(p,971,2,.59)
    c=n.mix('392820','87603c',n.ramp(scar,.229,.715))
    c=n.tint(c,n.mix((.713,.671,.68),(1.052,1.183,1.042),f))
    n.output(n.thin(c,.107,.42,nrm=n.bump(f,.000128,.334),**{'Coat Weight':.573,'Coat Roughness':.184}))
    g=Mesh()
    def at(u,t=0):
        w=(.216-.036*u)*max(.01,sin(u*pi))**.84
        curve=(.017*sin(u*4.84)+.022*u)*length
        z=(.018*sin(u*pi*2)+.06*u**7+w*(.167*t*t+.195*t*sin(u*4.54)+.042*t*t*sin(u*27.317)))+.013
        return v(length*u,length*w*t+curve,length*z)
    g.grid(mat,[[at(u,t) for t in np.linspace(-1,1,19)] for u in np.linspace(0,1,63)],False,True,True)
    g.tube('#ae8549',[at(u)+.000136*Z for u in np.linspace(0,1,34)],np.linspace(.000584,.000118,34).tolist(),7)
    for i in range(6):
        for sign in [-1,1]:
            u=i*.115+.117+r.uniform(-.022,.019)
            g.tube('#977239',[at(u+.172*t**1.23,t*sign)+Z*.0001 for t in np.linspace(0,.919,13)],np.linspace(.00019,.000034,13).tolist(),5)
    g.tube('twig',[v(-.012,-.002,.00086),v(-.007,-.001,.0014),at(0)],.000849,7)
    return g.done('漂来的香樟叶',where,pos,angle)
