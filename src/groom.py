"""Fine surface locks on the actual imported cap. Skin and guides move together.
This pass follows the sheared fringe and crown, leaving long mobile sections
to the existing tail bones. Strands are modelled in head-local metres.
"""
from geo import *
from mathutils.bvhtree import BVHTree
from functools import lru_cache
from collections import Counter
def island(points,faces):
    groups=list(range(len(points)))
    def root(i):
        while groups[i]!=i:groups[i]=groups[groups[i]];i=groups[i]
        return i
    for face in faces:
        a=root(face[0])
        for i in face[1:]:groups[root(i)]=a
    counts=Counter(root(i) for i in range(len(points)) if points[i].z>.09 and points[i].y<.114)
    key=counts.most_common(1)[0][0]
    cap=[f for f in faces if root(f[0])==key]
    return BVHTree.FromPolygons(points,cap)
@lru_cache(None)
def comb(me,origin,hair,tint):
    points=[a.co-V(origin)for a in me.vertices]
    faces=[list(f.vertices) for f in me.polygons]
    surf=island(points,faces)
    r=random.Random(4082+sum(map(ord,hair)))
    g=Mesh()
    base=v(0,.012,.072)
    tied=hair in ('ponytail01','braid01')
    short=hair.startswith('short')
    brown=tint if tint and tint!='201714' else '241b17'
    shades=[('150f0e',.653),('1a1311',.579),('2e201c',.626),(brown,.544),('30221e',.533),('48352c',.628)]
    # A family of densely spaced guide curves. Only the outermost locks fly free.
    for i in range(1347):
        angle=r.random()*tau
        spiral=r.uniform(.031,.22)
        flow=.079*sin(angle*4.6)
        arch=r.uniform(.00063,.00244) if i%23 else r.uniform(.0026,.0057)
        r0=r.uniform(.000112,.000286)
        pigment=r.choice(shades[:-1] if i%13 else shades[-3:])
        if not tied:
            root=r.uniform(.052,1.763)
            end=root+r.uniform(.422,1.21)
            end=min(2.72 if short else 2.019,end)
        else:
            root=r.uniform(.412,2.933)
            end=max(.165,root-r.uniform(.561,1.383))
        pts=[]
        for j in range(13):
            t=j/12.
            phi=angle+flow*t+spiral*sin(t*pi*.88)+.0042*cos(i*2.+t*6)
            u=mix(root,end,t)
            if tied:
                dr=v(sin(u)*sin(phi),cos(u),sin(u)*cos(phi))
            else:
                dr=v(sin(u)*sin(phi),sin(u)*cos(phi),cos(u))
            hit=surf.ray_cast(base+dr*.243,-dr,.216)[0]
            if hit is None:
                if len(pts)>=4:break
                pts.clear()
                continue
            if hit.z<-.029 and (not short or hit.y<0.):break
            if pts and (hit-pts[-1]).length>.033:break
            pts.append(hit)
        if len(pts)<5:continue
        locks=[];rad=[]
        for j,q in enumerate(pts):
            t=j/(len(pts)-1)
            u=(q-base).normalized()
            lift=arch*(max(0.,sin(t*pi))**.714)
            end=0 if i%28 else .0023
            locks.append(q+u*(lift-.00069+end*t*t))
            rad.append(r0*(1.-.87*t**1.737))
        locks=[locks[0]]+[b*.698+.151*(a+c)for a,b,c in zip(locks,locks[1:],locks[2:])]+[locks[-1]]
        g.tube(pigment,locks,rad,3,caps=False)
    return g.mesh('梳理 / '+hair)
def wear(player):
    spec=player.spec
    if spec.sleeping or not spec.haircut:return
    cap=next((o for o in player.ob.children if spec.haircut in o.name),None)
    if cap is None:return
    m=comb(cap.data,tuple(player.rest['head'][0]),spec.haircut,spec.tint)
    ob=put(m,'鬓角与发旋 / '+spec.name,player.where)
    player.attach('head',ob)
