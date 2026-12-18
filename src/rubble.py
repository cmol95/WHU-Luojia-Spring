"""Field stone revetments. Make clipped, individually bedded polygonal stones.
Changing a wall's position changes its seed and the quarry face."""
from hallstone import *
@lru_cache(None)
def quarry():
    m,n=mats.make('九一二 / 砌石断面、深色水线','8a6950')
    a=n.coord()
    c=n.mix(n.tintattr(),'886e5d',.244)
    grain,dp,rough=n.scan('granular_concrete',1.137,a)
    veining=n.noise(a,11.537,6,.665,.186)
    roughface=n.noise(a,151.439,3,.622)
    damp=n.noise(n.scale(a,(.551,.579,.244)),1.216,5,.612,.375)
    col=n.tint(c,n.tint(grain,(2.072,2.116,2.153)),.736)
    col=n.tint(col,n.mix('735b46','fff3de',n.ramp(veining,.217,.673)),.477)
    col=n.mix(col,'4d4e32',n.ramp(damp,.641,.871,0,.433))
    z=n.split(a)[2]
    col=n.tint(col,n.mix('72685c','ffffff',n.ramp(n.add(z,n.mul(veining,.383)),.21,.582)),.722)
    bump=n.bump(roughface,.00172,.653,n.bump(veining,.027,.67,n.bump(dp,.004,.628)))
    n.output(n.pbr(col,n.ramp(rough,.14,.861,.491,.868),nrm=bump))
    return m
def clip(poly,x,y,d):
    if not poly:return []
    a,b=poly[-1];t=a*x+b*y-d
    result=[]
    for c,f in poly:
        s=c*x+f*y-d
        if (s>0.)!=(t>0.):
            w=t/(t-s)
            result.append((a+(c-a)*w,b+(f-b)*w))
        if s<=0.:result.append((c,f))
        a,b,t=c,f,s
    return result
stones=['815239','a76542','795034','78564b','86533b','814833','a36648','88624d','ad7743','a17152','875845','49392e','463831','553737','5b5047','6f6157','64483b','806451','836053','564841','4e4043','c08b5d','594339','665957','7b5e3a','a45b41','726759']
def wall(g,rock,a,b,bottom=-.061,end=None,out=1,depth=.38,step=.303,detail=0,back=None):
    """Construct a batter-free wall. a and b are the top edge. out=1 means
    face the right-hand side of the line, looking from a to b."""
    a,b=V(a),V(b);start=v(a.x,a.y)
    u=v(b.x-a.x,b.y-a.y);span=u.length
    if span<.012:return
    u/=span;n=u.cross(Z)*out
    if end is None:end=bottom
    if max(a.z-bottom,b.z-end)<.004:return
    end=min(end,b.z-.001);bottom=min(bottom,a.z-.001)
    perimeter=[(0,bottom),(span,end),(span,b.z),(0,a.z)]
    g.extrude(back or ('a49485',.701),[start+u*x+Z*z-n*.016 for x,z in perimeter],-n*depth)
    if rock is None or detail>1:return
    r=random.Random(round(a.x*47519+a.y*1579+b.x*557+b.y*123))
    sy=step*.762;sx=step*1.051
    nz0=floor(min(bottom,end)/sy);nz1=ceil(max(a.z,b.z)/sy)
    nx=ceil(span/sx)
    grid={}
    for j in range(nz0-2,nz1+2):
        for i in range(-2,nx+2):
            grid[i,j]=((i+.483+.268*(j%2)+r.uniform(-.374,.374))*sx,(j+.495+r.uniform(-.392,.392))*sy)
    target=quarry();raw=[shade(t)for t in stones]
    for j in range(nz0,nz1):
        for i in range(nx):
            cx,cz=grid[i,j]
            if cz<min(bottom,end)-sy or cz>mix(a.z,b.z,clamp(cx/span))+sy*1.94:continue
            poly=perimeter.copy()
            for di,dj in [(-1,0),(1,0),(0,-1),(0,1),(-1,1),(-1,-1),(1,1),(1,-1),(0,-2),(-1,-2),(1,-2),(0,2),(-1,2),(1,2),(-2,0),(2,0)]:
                xx,zz=grid[i+di,j+dj]
                dx,dz=xx-cx,zz-cz
                poly=clip(poly,dx,dz,(dx*(xx+cx)+dz*(zz+cz))*.5)
                if len(poly)<3:break
            L=len(poly)
            if L<3:continue
            if out<0:poly.reverse()
            cx=sum(x for x,z in poly)/L;cz=sum(z for x,z in poly)/L
            if not all((x-cx)**2+(z-cz)**2>.00005 for x,z in poly):continue
            s=r.uniform(.084,.169)
            face=r.uniform(.009,.041);d1=r.uniform(-.102,.114);d2=r.uniform(-.099,.094)
            p=start+u*cx+Z*cz
            light=r.uniform(1.02,1.731);c=[t*light for t in r.choice(raw)]
            corners=[];shoulders=[];cut=[]
            for x,z in poly:
                x-=cx;z-=cz
                t=clamp(1.-s*.131/max(.012,math.hypot(x,z)),.574,.975)
                off=(u*x+Z*z)*t
                corners.append(p+off-n*.019)
                shoulders.append(p+off+n*clamp(face+d1*x+d2*z-.011,-.008,.054))
                cut.append(p+off*r.uniform(.748,.926)+n*clamp(face+d1*x+d2*z+r.uniform(-.005,.007),.007,.069))
            rock.grid(target,[corners,shoulders,cut]if not detail else [corners,cut],True,False)
            rock.colors.extend([c]*((3 if not detail else 2)*L))
            idx=len(rock.verts)-L
            rock.f(target,range(idx,idx+L))
