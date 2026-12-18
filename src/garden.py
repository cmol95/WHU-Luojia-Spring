"""Campus planting in metres. Broadleaf and scale/needle sprays, hedges and ground layer.
Each deciduous tree keeps its branch skeleton between seasons. No photographic cards."""
from geo import *
from scatter import Grove,catalog,breeze
from sakura import col,leaf,pad,store_colors,crooked,trunk_surface
from functools import lru_cache
import mats
NAMES={'camphor':'香樟','privet':'女贞','cypress':'圆柏','sequoia':'水杉','osmanthus':'桂花','plane':'悬铃木','maple':'枫香','ginkgo':'银杏','ilex':'冬青','photinia':'石楠','bamboo':'竹','willow':'垂柳'}
PALETTE={
 'camphor':('213d24','31512f','5e7727','708b35','677d28','375027','7b8b4a','8b6333'),
 'privet':('244628','2f5122','436929','537a31','516c28','6c852b','97a741'),
 'cypress':('385730','39562d','586b3e','5c7744','477453','375533','7c9143'),
 'sequoia':('5f762a','798d31','6e8a34','b0bc4a','67964c','9aac4d'),
 'osmanthus':('284a2c','3c5d2b','3c582c','54722d','799434','6b8229','a9a54d'),
 'plane':('728231','689438','9cba52','adb54f','a59643'),
 'maple':('629339','a9b749','b56d3d','8ba844','8b9c43'),
 'ginkgo':('669326','83a43d','91ac48','939e39','afbd56'),
 'ilex':('203923','28431c','405a21','6f8222','92a644','91a83b'),
 'photinia':('243e28','344f2e','405625','698036','546d2e','962e25','b34926','9d4c32'),
 'willow':('64782e','6c892d','8eae35','b8bd4a','9baf38')
}
DECIDUOUS={'plane','maple','ginkgo','sequoia','willow'}
def palette(kind,season='spring'):
    if season=='autumn' and kind in DECIDUOUS:
        if kind=='maple':return ('c23218','dd461b','b4380f','971b15','dd7227','e79026')
        if kind=='ginkgo':return ('f1b709','ffdc3d','e3ab09','fcdc3e','dfa818')
        return ('a85429','993a22','bf7d29','cb9c39','924a28')
    if season=='summer' and kind in DECIDUOUS:return ('244626','3a6327','48792c','619035','78a440','92ab4c')
    return PALETTE[kind]
def tint(r,c,index=None):
    a=r.randrange(len(c)) if index is None else index
    return col(c[a%len(c)]).lerp(col(c[r.randrange(len(c))]),r.uniform(.04,.41))*r.uniform(.82,1.15)
def blade(g,r,p,d,w,c,kind,lod,roll=None):
    """Leaves around their petioles. Planes & maples have a separate lobed contour."""
    n=d.normalized();u=Z.cross(n)
    if u.length<.001:u=X
    b=Q(n,r.uniform(-1.25,1.12) if roll is None else roll)@u.normalized()
    H=n.cross(b);i=len(g.verts);L=d.length
    if kind in ('maple','plane') and lod<=2:
        pts=[(.01,0),(-.06,.53),(.217,.41),(.295,.87),(.43,.49),(.743,.688),(.62,.254),(.991,0),
             (.675,-.231),(.741,-.692),(.423,-.47),(.329,-.862),(.21,-.421),(-.074,-.441)]
        s=p+d*.34+H*L*.11
        ring=[p+d*f+b*(w*u)+H*(.18*L*(1-abs(f-.3)*1.75)+r.uniform(-.14,.14)*w) for f,u in pts]
        g.points([s]+ring)
        for t in range(len(ring)):g.f('leaf',[i,i+1+(t+1)%len(ring),i+1+t],True)
        store_colors(g,i,[c*1.14]+[c*r.uniform(.81,1.12) for j in ring])
    elif kind=='ginkgo' and lod<=2:
        A=[-1.005,-.758,-.493,-.21,-.09,.0,.08,.28,.59,.808,1.097]
        g.points([p]+[p+d*(cos(t)*(.764 if t==0 else r.uniform(.91,1.06)))+b*(w*sin(t))+H*(L*(t*t*.096+.08*sin(t*6))) for t in A])
        for j in range(len(A)-1):g.f('leaf',[i,i+1+j,i+2+j],True)
        store_colors(g,i,[c*.64]+[c*r.uniform(.96,1.14) for _ in A])
    elif lod==1:
        leaf(g,p,d,w,r,c,level=1,roll=roll)
    elif lod==2:
        h=r.uniform(.045,.15)*L
        g.points([p,p+d*.31+b*w*.91+H*h,p+d*.63+b*w*.956+H*h*1.1,p+d,p+d*.647-b*w+H*h,p+d*.32-b*w*.846+H*h,p+d*.51+H*h*.88])
        for j in range(6):g.f('leaf',[i+6,i+(j+1)%6,i+j],True)
        store_colors(g,i,[c*.69,c*.91,c,c*1.21,c*1.13,c*.98,c*1.07])
    else:
        g.face('leaf',[p,p+d*.46-b*w+H*w*.39,p+d,p+d*.55+b*w-H*w*.16],True)
        store_colors(g,i,[c*.65,c*.88,c*1.21,c*1.08])
def broad_spray(kind,seed,lod,season):
    r=random.Random(seed);g=Mesh()
    colors=palette(kind,season);nr=min(len(colors)-1,round(r.uniform(-.2,.939)*len(colors)))
    small=kind in ['photinia','ilex']
    length=r.uniform(.37,.68) if small else r.uniform(.55,1.09)
    if lod>2:length*=1.09
    main=crooked(r,ORIGIN,polar(r.random()*tau,.16,1),length,6,-.13,.1)
    groups=[main]
    N=r.randint(6,11) if lod<3 else r.randint(4,8)
    phi=r.uniform(0,tau)
    for j in range(N):
        phi+=r.uniform(1.44,2.9)
        p=arc(main,.145+.768*(j+r.uniform(.01,.92))/N)
        d=polar(phi,r.uniform(.44,1),r.uniform(.21,1.42))
        groups.append(crooked(r,p,d,length*r.uniform(.31,.76),4,.18,.54))
    decid=kind in DECIDUOUS
    for j,pts in enumerate(groups):
        t=.0052 if j==0 else .0026
        g.tube('twig',pts,[mix(t,.00062,k/(len(pts)-1)) for k in range(len(pts))],5 if lod==1 else 3,caps=False)
        cnt=r.randint(9,16) if j else 12
        if lod==3:cnt=7
        if decid and season=='winter':cnt=0
        if season=='spring' and kind in ['ginkgo','plane']:cnt=round(cnt*.42)
        a=r.uniform(0,tau);tone=tint(r,colors,nr if r.random()<.6 else None)
        if season=='summer' and kind in ['osmanthus','camphor','photinia']:tone=tint(r,PALETTE['privet'])
        for k in range(cnt):
            f=clamp(.26+.747*(k+r.uniform(.07,1.19))/cnt)
            p=arc(pts,f)
            a+=r.uniform(1.83,3.17)
            d=(arc(pts,min(1,f+.035))-arc(pts,max(0,f-.055))).normalized()
            v1,v2,d=ortho(d)
            shoot=v1*cos(a)+v2*sin(a)+d*r.uniform(.2,1.37)
            shoot.normalize()
            shoot.z+=r.uniform(-.46,.22)
            shoot.normalize()
            ln=r.uniform(.054,.119)
            width={'plane':.86,'ginkgo':.94,'maple':.78,'willow':.087,'osmanthus':.215}.get(kind,.244)
            if kind in ['maple','plane']:ln*=1.47
            if kind=='ginkgo':ln*=.74
            if kind=='ilex':ln*=.825
            if lod==3:ln*=1.79
            if kind in ['maple','plane','ginkgo'] and season=='spring':ln*=.78
            width*=ln*r.uniform(.87,1.21)
            t=tone.lerp(tint(r,colors),r.uniform(.045,.37))*(.72+f*.53)
            if f>.85 and season=='spring' and kind=='photinia' and r.random()<.62:t=tint(r,colors,r.choice([5,6,7]))
            blade(g,r,p,shoot*ln,width,t,kind,lod)
            if kind=='osmanthus' and season=='autumn' and r.random()<.47:
                for h in range(5):
                    g.ball(r.choice(['#f7bc18','#ffaf1a','#ffe68d','#f7d752']),p+polar(a+h*2.4,.004,h*.002),.0033,5,3)
    pad(g);return g
def conifer_spray(kind,seed,lod,season):
    r=random.Random(seed);g=Mesh();seq=kind=='sequoia';colors=palette(kind,season)
    tone=tint(r,colors)*(1.16 if kind=='cypress' else 1)
    length=r.uniform(.52,.93)
    n=14 if lod<3 else 9
    leader=[v(),v(-.068,.035,length*.35),v(.011,-.065,.72*length),v(.029,-.014,length)]
    for i in range(n+1):
        a=(i+r.uniform(-.15,.15))*2.39
        f=i/(n+1)
        u=polar(a);side=Z.cross(u)
        p=arc(leader,f);d=(u*r.uniform(.21,1)+Z*r.uniform(.32,1.3)).normalized()
        end=p+d*r.uniform(.21,.49)*(1-f*.29);mid=mix(p,end,.61)-Z*r.uniform(.004,.085)
        ps=[p,mid,end]
        if i==0:ps=leader
        g.tube('twig',ps,.0019 if i else .0034,3,caps=False)
        if seq and season=='winter':continue
        k=14 if lod<3 else 8
        c=tone.lerp(tint(r,colors),r.uniform(.1,.6))
        for j in range(k):
            origin=arc(ps,(j+.5)/k)
            U=side*(1 if j%2 else -1)
            scale=r.uniform(.68,1.32)
            if seq:
                dd=(U*.104+d*.072-Z*.019)*scale
                if lod<3:
                    for h in range(7):
                        p=origin+dd*h/7
                        for st in [-1,1]:
                            blade(g,r,p,(st*d*.048+dd*.161)*scale,.009,c*(.65+.08*h),kind,3)
                else:blade(g,r,origin,dd,.036,c,kind,3)
            else:
                dd=(U*.075+d*.088+Z*r.uniform(.005,.128))*scale
                if lod<3:
                    pts=[origin,origin+dd*.65+d*.02,origin+dd]
                    ns=len(g.verts);g.points([origin,origin+dd*.6-U*.027,origin+dd*.487+U*.037,origin+dd+U*.021,origin+dd,origin+dd*.89-U*.02])
                    g.f('leaf',[ns,ns+1,ns+4,ns+2],True)
                    g.f('leaf',[ns+1,ns+5,ns+4,ns+3,ns+2],True)
                    store_colors(g,ns,[c*.675,c*.83,c,c*1.09,c*1.24,c])
                    for l in range(2 if lod==2 else 5):
                        u1=U*(1 if l%2 else -1)
                        blade(g,r,origin+dd*(.15+.093*l),dd*.421+u1*.044+v(0,0,r.uniform(-.023,.035)),r.uniform(.013,.024),c,kind,3)
                else:blade(g,r,origin,dd,.071,c,kind,3)
    pad(g);return g
@lru_cache(maxsize=None)
def sprays(kind,lod=2,season='spring'):
    fn=conifer_spray if kind in ('cypress','sequoia') else broad_spray
    nk={'cypress':10,'sequoia':6}.get(kind,13 if lod==2 else 9)
    return catalog(f'枝梢 · {NAMES[kind]} {season} L{lod}',[fn(kind,(i+3)*1267+14*len(kind),lod,season) for i in range(nk)])
def claw(g,r,m,radius,kind,lod):
    # Surface roots emerge tangentially and taper beneath the soil.
    for i in range(9):
        d=polar((i+r.uniform(-.4,.45))*tau/9)
        height=r.uniform(.32,.82);far=r.uniform(4,9)
        path=[Z*height,d*radius*1.21+Z*.19,d*radius*(1.628 if kind=='cypress' else 2.51)+Z*.052,d*radius*(2.2 if kind=='cypress' else far)-Z*.189]
        g.tube(m,path,[radius*.74,radius*.41,radius*.23,.018],8,irregular=.25)
def tree(kind='camphor',seed=21,lod=2,season='spring',wind=True):
    return _tree(kind,seed,lod,season if kind not in ('cypress',) else 'spring',wind)
@lru_cache(maxsize=None)
def _tree(kind,seed,lod,season,wind,leader=False,clearance=0.,packs=False):
    if lod>=4:return distant(kind,seed,lod,season)
    result=asset(f'{NAMES[kind]} {seed} / {season} L{lod}')
    g=Mesh();r=random.Random(seed)
    sprays_=sprays(kind,lod,season)
    inst=Grove(f'末梢 / {NAMES[kind]} {seed}',sprays_,.044 if wind and lod<=2 else 0,1.67+seed*.005)
    variant=len(sprays_.objects)
    def add(p,d,scale=1):
        inst.add(p,basis(d,r.random()*tau),scale,r.randrange(variant))
    conifer=kind in ('cypress','sequoia')
    if conifer:
        seq=kind=='sequoia'
        m='sequoia' if seq else 'camphor'
        rad=r.uniform(.208,.31)*(.492 if leader else 1.0);height=15.19 if seq else 12.85
        axis=[v(0,0,-.061 if leader else -.16),v(.034,.027,.26),v(-.04,.01,3),v(.035,-.01,7),v(r.uniform(-.18,.18),r.uniform(-.15,.15),10.5),v(.16,.12,height)]
        trunk_surface(g,r,axis,rad*1.21,.028,lod,wood=m)
        if lod<3 and not leader:claw(g,r,m,rad,kind,lod)
        phase=r.uniform(0,tau)
        for i in range(85 if seq else 119):
            t=i/(85 if seq else 119)
            t=clamp(t+r.uniform(-.007,.012))
            h=mix(2.16 if seq else 1.19,height-.38,t)
            phase+=r.uniform(1.86,2.92)
            b=arc(axis,.23+.77*h/height);b.z=h
            rho=(1-t**1.15)**(.61 if seq else .89)*(3.02 if seq else 2.03 if leader else 2.35)*r.uniform(.477 if leader else .56,1.19)
            up=(.27+r.uniform(-.26,.28)) if seq else r.uniform(.73,1.81)
            d=polar(phase,rho,min(height+.13-h,rho*up))
            pts=crooked(r,b,d,d.length,4,1.05,.04)
            trunk_surface(g,r,pts,rad*.181*(1.-t*.46),.006,3,wood=m)
            for j in range(4 if lod==3 else 7):
                f=.29+.12*j if lod!=3 else .36+.217*j
                f=clamp(f+r.uniform(-.071,.067));p=arc(pts,f)
                direction=polar(phase+(1 if j%2 else -1)*r.uniform(.21,1.67),r.uniform(.41,1.06),r.uniform(.056,.43) if seq else r.uniform(.48,1.93))
                if j==0 or j==2 or j==6:
                    sec=crooked(r,p,direction,r.uniform(.33,.79),3,.41,.0)
                    g.tube('twig',sec,[.021,.015,.012,.008],4,caps=False)
                    p=sec[-1]
                add(p,direction,(.899 if leader else 1.128)*r.uniform(.71,1.29)*(1.29 if lod==3 else 1))
                if t<.86 and not seq and r.random()<.58:add(p,direction+Z,r.uniform(.53,.89) if leader else r.uniform(.68,1.14))
    else:
        m='plane' if kind in ['plane','ginkgo'] else 'camphor'
        small=kind in ['privet','osmanthus','photinia'];column=kind=='ginkgo'
        old=r.uniform(.89,1.15)
        rad=r.uniform(.232,.381)*old*(.71 if small else 1.)
        stem=r.uniform(2.09,3.61)*(.6 if small else 1.12)+clearance*.766
        a=r.uniform(0,tau)
        ps=[-Z*.235,Z*.38,polar(a,.141,.52*stem),polar(a+.91,.32,stem)]
        if column:ps.extend([polar(a,.22,8.86),polar(a-.67,.38,13.432)])
        trunk_surface(g,r,ps,rad*1.31,rad*(.125 if column else .79),lod,wood=m)
        if lod<3:claw(g,r,m,rad,kind,lod)
        N=22 if column else r.randint(8,12)
        for i in range(N):
            a+=r.uniform(1.95,2.65)
            start=arc(ps,(i+r.random())/N*.48+.492 if column else r.uniform(.58,1.))
            if clearance: start=arc(ps,max(.733,min(1.,(start.z+.193*clearance)/stem*.692+.31)))
            d=polar(a,r.uniform(.56,1.1),r.uniform(.65,1.75))
            if i==N-1 and not column:d=Z+polar(a,.29)
            if i==0 and not column:d.z*=.57
            ln=(r.uniform(2.29,3.77) if small else r.uniform(3.64,6.38))*old
            if column:ln*=.62
            b1=crooked(r,start,d,ln,6,r.uniform(.07,.72),.115)
            base=rad*r.uniform(.36,.62)*(.41 if column else 1)
            trunk_surface(g,r,b1,base,.026,max(1,lod),wood=m)
            for j in range(5 if column else 8):
                f=r.uniform(.26,.99)
                root=arc(b1,f)
                dd=Q(Z,r.uniform(.56,1.615)*(1 if j%2 else -1))@d
                dd.z=dd.z*.469+r.uniform(-.96,.78)
                if column:dd.z+=.51
                if root.z>9 and not column:dd.z-=.47
                if root.z<3:dd.z+=.63
                if clearance and root.z<clearance+2.78:dd.z=max(.039,dd.z)
                cp=crooked(r,root,dd,ln*r.uniform(.24,.65),5,.73,.191)
                trunk_surface(g,r,cp,base*r.uniform(.21,.46),.009,3,wood=m)
                count=4 if column else (6 if lod<3 else 5)
                for k in range(count):
                    p=arc(cp,(k+r.uniform(.17,1.09))/count*.72+.28)
                    dh=dd.normalized()+polar(a+r.uniform(-2.35,1.96),r.uniform(.64,1.06),r.uniform(-1.16,1.02))
                    if p.z<2.92+clearance*.86:dh.z=max(.276,dh.z)
                    spur=crooked(r,p,dh,r.uniform(.39,1.47),4,.67,.121)
                    g.tube('twig',spur,[.018,.013,.009,.006,.0027],5 if lod==1 else 3,caps=False)
                    for h in range(2 if lod>=3 else 4):
                        p=arc(spur,clamp(r.uniform(.32,1.21)))
                        d3=dh.normalized()+polar(r.random()*tau,1,r.uniform(-.78,1.34))
                        add(p,d3,r.uniform(.693,1.39)*(1.28 if lod>=3 else 1))
    g.done('干枝 · '+NAMES[kind],result)
    if bpy.context.scene.get('native_groves',False) and (packs or bpy.context.scene.get('airborne_boughs',False)):
        # Each twig retains its own position, attitude, tint, and sway.
        # Build the BVH on the shared tree for dense broadleaf prototypes only.
        from canopy_pack import attached
        attached(inst,result,kind,lod,packs)
    elif packs or (lod in (2,3) and bpy.context.scene.get('airborne_boughs',False)):
        from canopy_pack import packet
        packet(inst,result,kind,lod,exact_static=(packs and not bpy.context.scene.get('hillside_boughs',False)))
    else:inst.done(result)
    return result

def study():
    import cine
    s=bpy.context.scene;s.frame_end=96
    c=layer('华中 · 树种试种')
    for j,(kind,scale) in enumerate([('camphor',1),('cypress',.94),('ginkgo',1.11),('plane',.91),('sequoia',1.1),('photinia',.61),('osmanthus',.74)]):
        p=v((j-3)*10,1 if j%2 else 0,0)
        put(tree(kind,27+j,2),NAMES[kind],c,p,radians(17*j),scale)
    g=Mesh();g.box('grass',(0,0,-.27),(320,360,.53));g.done('林下',c)
    cine.sky('spring',az=-43,fill=1.29,ex=.556)
    cams=[((0,-68,4),(0,0,6.42),31),((-27,-17,1.74),(-23.3,2,6.32),32),((27.36,-10.3,1.58),(26,0,3.615),29)]
    for i,(p,t,lens) in enumerate(cams):
        cine.aim(cine.camera(lens=lens,aperture=8),p,t)
        if i==0:save(ROOT/'assets'/'Hubei.blend')
        cine.render(ROOT/'review'/f'garden_{i}.png',1,1920,18,False)


def mass(g,r,p,w,h,c,back=False,trim=1):
    """Perforated lobes with fine irregular secondary clusters for distant canopies."""
    around=7 if back else 10
    levels=5 if back else 7
    q=rotz(r.uniform(.0,tau));rows=[];data=[];start=len(g.verts)
    for i in range(levels+1):
        f=i/levels;a=pi*(f-.5);pts=[]
        for j in range(around):
            b=(j+.38*(i%2)+r.uniform(-.25,.25))*tau/around
            rad=cos(a)*r.uniform(.79,1.24);hh=sin(a)+r.uniform(-.21,.21)*cos(a)
            if trim<1 and hh>.5:rad*=mix(1,trim,hh)
            pts.append(p+q@v(cos(b)*w*rad,sin(b)*w*rad*.89,h*hh))
            data.append(c*r.uniform(.71,1.36)*(.52+.69*f))
        rows.append(pts)
    # Real overlapping leaf clusters, no smooth bounding hull in final shading.
    n=51 if back else 142
    flake=.345 if back else .196
    for i in range(n):
        f=((i+r.uniform(.05,.95))/n)*2-1
        a=i*2.39996322973+r.uniform(-.48,.48);d=sqrt(max(0,1-f*f))
        radius=r.uniform(.42,1.16)
        center=p+polar(a,w*d*radius,f*h*radius)
        cc=c*(.81+.29*f)*r.uniform(.531,1.26)
        for j in range(4 if back else 6):
            k=a+r.uniform(-2.46,2.46)
            u=polar(k,r.uniform(.81,1.85)*w*flake,r.uniform(-.79,1.21)*h*flake)
            blade(g,r,center,u,flake*w*r.uniform(.39,.89),cc*r.uniform(.65,1.16),None,3)
def distant(kind,seed,lod,season):
    r=random.Random(seed);g=Mesh();conifer=kind in ('cypress','sequoia');bare=season=='winter' and kind in DECIDUOUS
    colors=palette(kind,season);back=lod>=5;rg=random.Random(seed+131)
    m='twig';h=15 if conifer else 10
    g.cylinder(m,(0,0,-.65),(0,0,h-.85 if conifer else .75*h),.32,7,.075)
    main=tint(r,colors)
    count=13 if back else (26 if conifer else 25)
    for j in range(count):
        f=(j+r.random())/count
        a=j*2.399+r.uniform(-.55,.55)
        if conifer:
            length=(1-f)**.65*r.uniform(.68,2.42)
            base=Z*(h*(.17+.732*f))
            u=polar(a,length,1.12)
            width=r.uniform(.9,1.56)*(1-f*.44);height=width*r.uniform(1.09,2.05)
        else:
            length=r.uniform(2.17,4.84)*(.56+.44*sqrt(1-f))
            base=Z*r.uniform(2.191,4.122)
            u=polar(a,length,r.uniform(2.13,3.32)+f*3.07)
            width=r.uniform(1.15,2.254);height=width*r.uniform(.81,1.42)
        if back:width*=1.21
        p=base+u
        g.tube(m,[base,base+u*.53+polar(a+1.75,.34,-.19),p],[.092 if not conifer else .064,.046,.017],4,caps=False)
        if bare:
            for k in range(7):g.cylinder(m,base+u*.65,p+polar(k*2.399,r.uniform(.67,1.65),r.uniform(.02,1.58)),.023,3,.006)
        else:
            c=main.lerp(tint(rg,colors),rg.uniform(.27,.74))*(.81+.38*f)
            mass(g,rg,p,width,height,c,back,.44 if conifer else 1)
    pad(g)
    return g.mesh(NAMES[kind]+f' / 林相 {seed} L{lod}')
@lru_cache(maxsize=None)
def grass_lot(lod=1,season='spring',flowers=True):
    variants=[]
    for k in range(12):
        r=random.Random(k*7+671)
        g=Mesh();size=r.uniform(.07,.215)
        pal=('314e25','50652b','47682d','526c29','8f993b','889443','97ad39','8ba946')
        if season=='winter':pal=('7f6c46','95835a','70723f','808348','7e7844','8a7956')
        n=18 if lod==1 else 8
        for j in range(n):
            a=r.uniform(0,tau);u=polar(a);b=Z.cross(u)
            p=u*r.uniform(.003,.107)
            length=size*r.uniform(.53,1.25)
            w=length*r.uniform(.008,.051) if lod==1 else length*.085
            col0=tint(r,pal)
            inc=r.uniform(.24,1.62)*length
            s=len(g.verts)
            rows=[];data=[]
            for l in range(5 if lod==1 else 3):
                t=l/(4 if lod==1 else 2)
                center=p+u*(inc*t*t*.49+.12*length*t)+Z*(length*t-.23*t*t*inc)
                d=b*w*(1-t**1.82)*.85
                rows.append([center-d,center+d]);data.extend([col0*(.37+t*.77),col0*(.33+t*.99)])
            g.grid('grassblade',rows);store_colors(g,s,data)
        if k in (5,8,10):
            for j in range(5):
                p=polar(j*2.4,.064)
                end=polar(j*2.4,.135,r.uniform(.038,.151))
                g.cylinder('root',p,end,.0019,4,.0006)
                for h in range(3):
                    blade(g,r,end,polar(h*2.094,.026,.007),.012,tint(r,pal),'ivy',1)
        if flowers and k==4 and lod==1:
            for j in range(4):
                p=polar(j*2.4,.058,.021)
                end=p+polar(j*2.4,.066,r.uniform(.106,.219))
                g.cylinder('root',p-Z*.026,end,.0014,4,.0007)
                for i in range(6):
                    g.ball('#edead8',end+polar(i*1.047,.005,.0001),(.005,.0027,.0016),6,3,i*1.047)
                g.ball('#ebbd3e',end+Z*.0017,.003,6,3)
        pad(g);variants.append(g)
    return catalog('林床 · 草与酢浆草 '+str(lod)+' '+season,variants)
def groundcover(where,rect,Z0,lod=1,season='spring',seed=13,rate=58):
    r=random.Random(seed);inst=Grove('草地 / 疏密',grass_lot(lod,season),.083 if lod==1 else 0,3.83)
    x0,y0,x1,y1=rect
    for _ in range(int(abs((x1-x0)*(y1-y0))*rate)):
        x=r.uniform(x0,x1);y=r.uniform(y0,y1)
        d=.617+.249*sin(2.17*x+.51*y)*cos(3*y+x*.619)+.181*sin(.63*x-1.37*y)
        if r.random()>d:continue
        z=Z0(x,y) if callable(Z0) else Z0
        k=r.uniform(.43,1.46)*(.71+.27*d)
        inst.add(v(x,y,z-.006),r.uniform(0,tau),k,r.randrange(12))
    inst.done(where)
def hedge(where,points,kind='ilex',width=.87,h=.78,lod=2,seed=147,season='spring'):
    r=random.Random(seed)
    pitches=sprays(kind,lod,season)
    inst=Grove(NAMES[kind]+' · 绿篱',pitches,.032 if lod<=2 else 0,2.861)
    g=Mesh()
    for a,b in zip(points,points[1:]):
        a,b=V(a),V(b)
        side=Z.cross(b-a).normalized()
        n=int((b-a).length*(24 if lod<=2 else 21)*max(1.,width))
        n=max(n,4)
        for i in range(n):
            p=mix(a,b,(i+r.uniform(0,1))/n)
            s=r.uniform(-.5,.5)
            base=p+side*width*(s*.87)
            end=base+Z*h*(.53+r.uniform(-.23,.16))
            if not i%3:
                g.cylinder('twig',base-Z*.037,end,.017,5,.005)
            d=(Z*r.uniform(.22,1)+side*s*1.491+v(r.uniform(-.53,.53),r.uniform(-.48,.48))).normalized()
            sca=(.825 if lod>=3 else .96)*r.uniform(.81,1.39)*h
            inst.add(base+Z*(h*r.uniform(-.019,.55)),basis(d,r.uniform(0,tau)),sca,r.randrange(len(pitches.objects)))
            if lod<=3:inst.add(end,basis(d,r.uniform(0,tau)),sca*.835,r.randrange(len(pitches.objects)))
        if lod>=4:
            for j in range(ceil((b-a).length*2.7)):
                p=mix(a,b,j/ceil((b-a).length*2.7))
                mass(g,r,p+Z*h*.453,width*.389,h*.435,tint(r,palette(kind,season))*.57,True)
    pad(g);g.done('绿篱 / 木质基部',where);inst.done(where)
def ivy(where,p,yaw=0,h=2,width=2.6,seed=31):
    r=random.Random(seed);g=Mesh();q=rotz(yaw)
    pal=['24401d','647829','64853f','5f742a','4e642d','798938']
    for j in range(20):
        a=r.uniform(-width*.45,width*.45);d=r.uniform(-1,1);ln=r.uniform(.15,h)
        ps=[v(a,-.018,0)]
        n=max(4,round(ln/.079))
        for k in range(n):
            p0=ps[-1]
            pp=p0+v(r.uniform(-.083,.083)+d*.023,0,r.uniform(.022,.101))
            ps.append(pp)
            for e in (-1,1):
                end=pp+v(.032*e,r.uniform(-.043,-.018),r.uniform(-.04,.038))
                vec=(end-pp).normalized()
                length=r.uniform(.029,.072)
                blade(g,r,pp,vec*length,length*.686,tint(r,pal),'maple',2)
        g.tube('root',ps,.0023,5,caps=False)
    pad(g);g.done('墙基 · 藤',where,p,q)
