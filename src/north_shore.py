"""S36. Engineering campus on the strip between the science dome and East Lake.
All foundations and court openings from the ODbL map data. CC59 and the two
jointly fitted views constrain the south eaves. Rooftop equipment, balconies on
unseen elevations, planting and colours in 2026 remain approximations.
"""
from geo import *
import geoscene as site, mats, garden
from functools import lru_cache
# Map ID: eave Z, number of storeys used for the aperture spacing, wall tone.
RESIDENCE={
 'w161502947':(15.8,7,'c3b69f'), 'w161502948':(13.7,6,'b79577'),
 'w161502945':(12.2,6,'bfaf97'), 'w182357899':(19.45,8,'cf974e'),
 'w182357908':(15.05,6,'c1a379'), 'w182357897':(16.7,7,'d3b686'),
 'w161502949':(3.22,6,'d8c5a0'), 'w182357892':(-4.9,5,'c1b19b'),
 'w173419301':(1.65,6,'bbbaa9'), 'w173419304':(-3.,6,'c3a990'),
 'w173419310':(-2.1,6,'c6b190'),
 'w182357901':(11.6,7,'dddace'), 'w182357911':(10.9,7,'e2ded0'), 'w182357912':(5.92,6,'d7d4c8'),
 'w103947039':(5.8,6,'bbb1a0'), 'w103947063':(-2.3,6,'b4977e'),
 'w103947060':(8.65,7,'b6a897'), 'w103947068':(8.74,5,'dbd2b5'),
}
STUDIOS=['w1167474534','w153752966','w153752967','w153753514','w153751902','w153751904','w153752728',
         'w153752697','w153752698','w153753164','w153744434','w153744031','w153751900','w103940871',
         'r19071034','w1383217575','w306407472','w153752702','w153752703','r20206556']
LARGE=['w173417055','w173419309','r20205019','w173419312','w380915237']
KEYS=list(RESIDENCE)+STUDIOS+LARGE
LIGHT='#dedbcf'
SILL='#b4af9e'
GREY='#756e63'
DRIP='#847b6a'
STEEL=('4c5658',.48,.257)
SASH='#a1a3a0'
BLUE=('344e51',.321,.272)
GLASS=[('192b34',.41,.11),('2d3d47',.36,.133),('474e50',.32,.18),('515755',.44,.079),
       ('3c464a',.404,.122),('596464',.373,.1),('1f303a',.28,.133)]
@lru_cache(None)
def plaster(key):
    mat,n=mats.make('松园 · 雨后墙面 / '+key,key)
    p=n.coord('World')
    f=n.noise(n.scale(p,(1.,1.,.186)),.842,4,.559,.026)
    c=n.tint(key,n.mix('aea494','fffdfa',n.ramp(f,.21,.679)),.391)
    g=n.noise(p,.271,3,.649)
    n.output(n.pbr(n.tint(c,n.mix('ccc4b3','ffffff',g),.52),.719,nrm=n.bump(g,.007,.448)))
    return mat
def equipment(g,r,x,y,z,yaw,d):
    """Grouped services facing inwards. No photographic textures."""
    a=polar(yaw)
    for j in range(r.randint(2,4)):
        q=v(x,y,z)+a*(j*1.05)+Z*.408
        g.box('#959385',q,(.89,d,.816),yaw)
        g.box(STEEL,q+Z*.416,(.604,.67*d,.054),yaw)
def rack(g,u,t,z,heading,max_z,open_frame):
    q=rotz(heading)
    base=v(u,t,z)
    def p(i,j,h):return base+q@v(i,j,h)
    H=max_z-z-(4.14 if open_frame else 0.)
    if not open_frame:return
    for j in (-2.302,2.302):
        for x in (-2.895,2.895):
            g.beam(LIGHT,p(x,j,H),p(x,j,H+2.282),.421,.403)
            g.beam(LIGHT,p(x*1.1,j,H+2.021),p(0.,j,H+4.14),.412,.394)
            if j<0:g.beam(LIGHT,p(x,j,H+2.15),p(x,-j,H+2.15),.384,.28)
        g.beam(LIGHT,p(-3.097,j,H+2.176),p(3.097,j,H+2.176),.363,.351)
        g.beam(LIGHT,p(0,j,H+2.176),p(0.,j,H+4.14),.282,.28)
    g.beam(LIGHT,p(0,-2.54,H+4.13),p(0,2.54,H+4.13),.32,.292)
def gym(g,centre,angle,base):
    """Two spans. The change of width at the mapped return is used as the joint."""
    def p(x,y,z):return centre+rotz(angle)@v(x,y,z+base)
    for x0,x1,rise,high,w in [(-55.42,-17.7,3.88,11.3,29.12),(-17.7,45.72,2.427,17.77,31.736)]:
        L=x1-x0
        metal=('47595c',.508,.18) if x0<-18 else ('76888b',.449,.244)
        def point(x,y):return p(x,y,high+rise*(1.-(y/w)**2))
        for side in (-1,1):
            for x in (x0,x1):
                pts=[p(x,side*w,-1.),p(x,0,-1.),point(x,0)]
                pts.extend(point(x,side*w*i/10.)for i in range(1,11))
                g.extrude(plaster('c9c3b3'),pts,(1. if x==x0 else -1.)*polar(angle)*.212)
                for j in range(2):
                    g.box('#303f48',p(x,side*w*.492,high-2.0-3.136*j),(.391,w*.991,2.67),angle)
                for j in range(7):
                    g.box(LIGHT,p(x,side*w*j/6.,high-3.61),(.592,.49,7.748),angle)
                g.box(LIGHT,p(x,side*w*.493,high+.086),(.951,w+.138,.323),angle)
            g.box('#37484b',p((x0+x1)/2,side*w,high-3.68),(L,.436,5.472),angle)
            for j in range(1+round(L/5.7)):
                g.box(LIGHT,p(mix(x0,x1,j/round(L/5.7)),side*w,high*.5),(1.,.891,high),angle)
            g.box(LIGHT,p((x0+x1)/2,side*w,high+.027),(L,1.11,.62),angle)
        g.grid(metal,[[point(x,u*w/20.) for u in range(-20,21)] for x in (x0,x1)],sm=True,flip=True)
        for i in range(1+round(L/1.13)):
            x=mix(x0,x1,i/round(L/1.13))
            path=[point(x,u*w/9.)for u in range(-9,10)]
            g.tube('#828980',path,.063,4,caps=False)
        g.box('#425658',p((x0+x1)/2,0,high+rise+.214),(L-2.56,2.187,.443),angle)
        g.box('#799294',p((x0+x1)/2,0,high+rise+.525),(L-2.193,2.49,.21),angle)
# Core centre from the two roof views, index of the return at the south face,
# absolute Z at the apex, clear external width, and stair-window handedness.
CORES={'w182357901':[(237.5,185.33,2,15.41,False,5.836,-1),(266.2,188.3,4,14.76,False,4.624,1)],
       'w182357911':[(230.37,142.73,1,20.15,True,7.794,1),(260.,132.6,3,15.,False,7.784,-1)],
       'w182357912':[(311.75,122.75,3,16.76,True,5.752,-1),(343.2,123.7,3,8.633,False,3.721,1)]}
def dorm_core(g,key,flat,H,wall,h,levels):
    masks=[]
    for u,t,edge,max_z,frame,w,sign in CORES[key]:
        base=flat[edge]-Z*H
        axis=(flat[edge+1]-flat[edge]).normalized()
        out=axis.cross(Z)
        phi=atan2(axis.y,axis.x)
        centre=v(u,t,base.z)
        depth=(base-centre).dot(out)+.672
        rear=2.949
        front=centre+out*depth
        crown=max_z-base.z-4.14*int(frame)
        masks.append((front,axis,out,w*.5,depth+rear))
        def panel(mat,i,j,k,width,d,z):
            g.box(mat,front+axis*i+out*j+Z*k,(width,d,z),phi)
        panel(wall,0,-(depth+rear)*.5,crown*.5-.15,w,depth+rear,crown+.3)
        panel('#676560',0,-(depth+rear)*.5,crown+.006,w-.15,depth+rear-.115,.036)
        for x in (-1,1):
            panel(LIGHT,x*(w*.5-.061),-(depth+rear)*.5,crown+.107,.151,depth+rear+.133,.302)
        panel(LIGHT,0,0.,crown+.108,w+.152,.23,.324)
        panel(LIGHT,0,-depth-rear,crown+.108,w+.152,.23,.324)
        if frame:
            # Carry the apex at the fitted plan position. The front of the core stands closer to the viewer.
            rack(g,u,t,base.z+H,phi,max_z,True)
        else:
            panel(STEEL,.821*sign,-depth-1.41,crown+.33,1.611,.866,.62)
        for i in range(levels+1):
            half=i*h+.122*h
            if half+1.064<crown:
                for side in (-1,1):
                    pos=sign*w*.302+side*.357
                    panel(LIGHT,pos,.036,half,.692,.164,1.405)
                    panel('#313d41',pos,.131,half,.394,.022,1.169)
                    panel(SILL,pos,.161,half-.624,.617,.208,.087)
            if w>5.922:
                k=i*h+.55*h
                if k+.907>crown:continue
                panel('#d1cfc1',-sign*w*.208,.075,k,2.757,.172,1.989)
                for j in range(3):
                    panel(GLASS[(i+j)%4],-sign*w*.208+.699*(j-1),.19,k,.631,.101,1.695)
                panel(SILL,-sign*w*.208,.24,k-.926,2.597,.543,.112)
    return masks
def margin(a,b,borders):
    it=[(a,b)]
    for i,j in sorted(borders):
        temp=[]
        for left,right in it:
            if j<=left or i>=right:temp.append((left,right))
            else:
                if i-left>.01:temp.append((left,i))
                if right-j>.01:temp.append((j,right))
        it=temp
    return it
def dorm_elevation(g,r,p0,a,b,L,H,h,levels,masks,band,wall):
    phi=atan2(a.y,a.x)
    def p(u,t,d):return p0+a*u+b*t+Z*d
    def slab(m,u,t,d,w,th,ht):g.box(m,p(u,t,d),(w,th,ht),phi)
    # Project the right angle returns of the two full-height stair bays into this side.
    cuts=[]
    for q,x,y,half,dep in masks:
        walls=[(q-p0)+x*(sx*half)-y*d for d in (0.,dep)for sx in (-1,1)]
        across=[t.dot(b)for t in walls]
        if min(across)<.57 and max(across)>-.53:
            side=[t.dot(a)for t in walls]
            cuts.append((min(side)+.044,max(side)-.044))
    for left,right in margin(0.,L,cuts):
        length=right-left;mid=(right+left)*.5
        if length<.131:continue
        if length>1.571:
            slab(band,mid,.171,H-.049,length+.114,.71,.248)
            tl=min(2.392,length*.27) if left<.01 else -.089
            tr=min(2.392,length*.27) if right>L-.01 else -.089
            a0=p(left-(.426 if left<.01 else 0.),.472,H+.065)
            a1=p(right+(.426 if right>L-.01 else 0.),.472,H+.065)
            a2=p(right-tr,-2.395,H+1.224);a3=p(left+tl,-2.395,H+1.224)
            g.extrude(BLUE,[a0,a1,a2,a3],-Z*.214)
            for t in (0.,1.):g.beam(STEEL,mix(a0,a1,t),mix(a3,a2,t),.185,.156)
            g.beam(STEEL,a2,a3,.139,.179)
            for t in np.arange(.436,length,1.572):
                g.beam('#4b5964',mix(a0,a1,t/length),mix(a3,a2,t/length),.053,.086)
        if length<2.56:continue
        n=max(1,round(length/3.531))
        bay=(length-.315)/n
        for i in range(n):
            u=left+.1575+bay*(i+.5)
            strip=i%2==1 if n>=5 else i%3==0
            for floor in range(levels):
                d=h*(floor+.556);bot=h*floor
                t=h*.512
                if strip:
                    slab(LIGHT,u,.048,d,2.408,.182,t+.209)
                    for w in (-1,1):slab(GLASS[(i+floor)%3],u+w*.411,.151,d,.676,.079,t*.989)
                    slab('#555c58',u+.767,.18,d-.134,.991,.09,t*.236)
                    ac=u+1.193
                    slab('#cdc7be',ac,.326,d-.525,.828,.514,.624)
                    slab('#646c69',ac,.612,d-.526,.46,.062,.416)
                    slab(SILL,u,.26,d-t*.53-.06,2.973,.512,.161)
                else:
                    width=bay*.789
                    slab(SILL,u,.05,d,width+.214,.14,1.987)
                    slab(GLASS[r.randrange(6)],u,.14,d,width,.08,1.752)
                    for s in (-1.,0.,1.):slab(LIGHT,u+s*width*.249,.20,d,.094,.074,1.797)
                    slab(band,u,.37,bot+.109,bay,.924,.213)
                    slab(wall,u,.721,bot+.564,bay,.192,.871)
                    slab(wall,u+.469*bay,.472,bot+.5*h,.164,.861,h)
                    slab('#adb3aa',u,.801,bot+1.054,bay+.043,.132,.102)
            if i%3==2:slab('#bfb9a8',u-bay*.437,.405,H*.5,.118,.127,H)
    # Rows of condensers share a plinth with a second, much lighter canopy rail.
    if L>21.1:
        for i in range(round(L/2.092)):
            u=1.633+i*2.01
            if u>L-1.28 or r.random()<.43:continue
            if any(lo-.689<u<hi+.692 for lo,hi in cuts):continue
            slab(SILL,u,-4.103,H+.195,1.28,1.294,.39)
            slab('#c6c4b4',u,-4.103,H+.74,1.039,1.147,.967)
            slab('#72776e',u,-4.113,H+1.239,.76,.747,.092)
            if i%4 in (0,1):
                slab('#a4ada9',u,-4.,H+1.643,2.025,1.826,.116)
                for side in (-1,1):
                    slab(STEEL,u+.742*side,-4.118,H+.795,.108,.109,1.645)
                    slab(STEEL,u+.742*side,-4.118,H+1.558,.115,1.433,.106)

def block(key,row,where):
    _,x,y,z,H,levels,k,roof,far,evidence,pts,ends,faces=row
    ob=site.wg.objects[key]
    heading=radians(ob['oriented_box'][2])
    r=random.Random(int(key[1:]))
    house=key in RESIDENCE
    hill=key in ('w182357901','w182357911','w182357912')
    new=key in ('w161502947','w161502945','w161502948')
    design=key=='w1167474534'
    sport=key=='w173417055'
    refectory=key in ('w173419312','w380915237')
    wide=key in LARGE
    warm=key in ('w182357899','w182357897','w182357908')
    if house:
        eave,levels,tone=RESIDENCE[key]
        H=eave-z
    else:
        tone=r.choice(['c9c6b5','b39f89','b4b9b2','b6ae9f','c9b999','bfbeb8'])
        if sport:H=10.98;levels=2
        if design:levels=4;tone='c5c3b9'
        if refectory:H=12.65;levels=3;tone='b8b3a3'
        if key in ('w173419309','w153752702'):H=16.35;levels=3
        if key=='r20205019':H=24.24;levels=6;tone='d1cdbb'
    g=Mesh()
    wall=plaster(tone)
    band=plaster('d7cab3' if warm else 'dad9ce' if hill or new else 'c6beaf')
    top=r.choice(['#625e55','#747268','#716c63','#636561','#675d58'])
    if hill:top='#505453'
    if design:top='#848383'
    h=H/levels
    lip=r.choice(['#bab1a5','#dad3c6','#bda88f'])
    flat=[v(a,b,z+H) for a,b in pts]
    index=g.points(flat)
    for tri in faces:g.f(top,[index+i for i in tri])
    if hill:core_masks=dorm_core(g,key,flat,H,wall,h,levels)
    edge=0
    # All ring exteriors are counter-clockwise, including the internal voids with reversed winding.
    for end in ends:
        for lo in range(edge,end):
            p0=flat[lo]-Z*H
            p1=flat[lo+1 if lo+1<end else edge]-Z*H
            L=(p1-p0).length
            if L<.01:continue
            a=(p1-p0)/L;b=a.cross(Z)
            phi=atan2(a.y,a.x)
            def p(u,t,d):return p0+a*u+b*t+Z*d
            def slab(material,u,t,d,w,depth,height):g.box(material,p(u,t,d),(w,depth,height),phi)
            def strip(material,t,d,depth,height,left=0.,right=0.):
                if L>left+right:slab(material,(L+left-right)*.5,t,d,L-left-right,depth,height)
            g.face(wall,[p0-Z*.393,p1-Z*.393,p1+Z*H,p0+Z*H])
            g.face('#77726a',[p0-Z*13,p1-Z*13,p1-Z*.393,p0-Z*.393])
            strip(GREY,.081,.076,.228,.339)
            if hill:
                dorm_elevation(g,r,p0,a,b,L,H,h,levels,core_masks,band,wall)
                continue
            else:
                strip(DRIP,-.019,H+.236,.276,.584)
                strip('#764732' if key=='w182357899' else lip,.024,H+.572,.409,.092)
                strip('#8a5939' if key=='w182357899' else band,.135,H-.098,.771 if warm else .52,.172)
                if L>10.34:
                    strip(GREY,.112,H-.325,.209,.11)
                    if design:strip(LIGHT,.44,H+.258,2.563,.39,-1.16,-1.16)
            if L<2.26 or lo>=ends[0]:continue
            if L>12.612 and not hill and not sport:
                c=.29+.34*r.random()
                if L>26.7 and r.random()<.73:
                    slab(wall,L*c,-4.14,H+1.553,5.923,4.55,3.159)
                    slab(band,L*c,-4.14,H+3.136,6.439,4.986,.21)
                    slab('#414e4f',L*c,-1.86,H+1.85,3.029,.17,1.332)
                if (L>26.1 or r.random()<.17)and not design:
                    pt=p(.17*L,-1.868,H+.041);equipment(g,r,pt.x,pt.y,pt.z,phi,1.051)
            if house and L>15.91:
                # Laundry on the roof and the strip behind the parapet. Very occasional colour accents.
                for j in range(int(L/10.211)):
                    u=2.83+7.655*j
                    if u>L-3.:break
                    if r.random()>.821:continue
                    for m in (-1,1):slab(STEEL,u+m*2.971,-3.625,H+.98,.059,.059,1.906)
                    slab(SASH,u,-3.625,H+1.91,5.975,.054,.057)
                    for m in range(4):
                        if r.random()>.512:continue
                        col=r.choice(['#cbbfa9','#d2d3c6','#9e8681','#71879a','#6b7476','#223646','#b5b3ae','#995751'])
                        slab(col,u-2.39+m*1.239,-3.65,H+1.316,r.uniform(.55,1.08),.109,r.uniform(.74,1.09))
            if sport:continue
            if design and lo==1:
                # Southwest teaching block. The plain limestone return frames the central court.
                slab(plaster('cfcbbe'),L-3.816,.935,H*.52,7.719,1.973,H*.972)
                slab(SILL,L-3.813,1.907,H*.284,7.723,.138,.173)
                for gy in range(8):slab('#bcb6ad',L-3.816,1.937,H*(.369+gy*.076),7.685,.042,.032)
            if design:
                if L>18.:
                    for j in range(1,levels+1):strip(LIGHT,.18,h*j-.31,1.039,.459)
                    for j in range(1,levels):
                        strip('#4c3026',.141,h*j+.283,.245,.817)
                step=6.18
            elif wide:step=6.16 if refectory else 5.443
            elif house:step=3.557 if warm else 3.371
            else:step=r.choice([3.569,3.97,4.375])
            count=max(1,round((L-.69)/step))
            bay=(L-.497)/count
            if L<2.76:continue
            if L>9.553:
                for floor in range(1,levels):
                    if design or wide:strip(band,.145,floor*h-.148,.358,.295)
                    elif not new and (floor==2 or floor==levels-1):strip(band,.069,h*floor-.132,.235,.151)
            for i in range(count):
                u=.2485+(i+.5)*bay
                if design and lo==1 and u>L-8.9:continue
                if key=='w182357899' and lo==7 and i>=count-2:
                    # 工四东端。整片纸黄色的矮墙，门窗退进，一根柱在尽端。
                    x0=.2485+(count-2)*bay
                    if i==count-2:
                        y=(x0+L)*.5;W=L-x0
                        for floor in range(levels):
                            t=floor*h
                            slab('#9d733f',y,.042,t+h*.5,W,.176,h)
                            slab('#282e2d',y+.758,.198,t+h*.459,W*.419,.243,h*.733)
                            slab('#cf9a53',y,.896,t-.213,W+.406,2.271,.318)
                            slab('#e1b36c',y,1.915,t+.431,W+.411,.263,1.16)
                            slab('#e7cf95',y,1.957,t+1.028,W+.526,.391,.094)
                            for edge_pos in [x0-.126,L-.143]:
                                slab(wall,edge_pos,1.112,t+h*.5,.532,2.015,h+.027)
                        slab('#ca9456',y,1.071,H-.136,W+.538,2.461,.322)
                        slab('#805037',y,1.901,H+.122,W+.557,.425,.172)
                    continue
                loggia=(new and (i%3!=1)and L>12.)
                frame=LIGHT if warm else SASH if house else STEEL
                rhythm=2 if new or design else 5
                if i%rhythm==0:
                    slab(band,u-bay*.466,.105,H*.5,.256 if not design else .48,.371 if not design else .749,H+.119)
                if design and i%2:
                    g.beam(band,p(u-.479*bay,.356,0.),p(u+.156*bay,.356,h*1.826),.432,.48)
                width=min(4.976,bay*(.814 if loggia or wide or design else .626 if house else .655))
                for floor in range(levels):
                    t=h*floor
                    wh=h*(.669 if loggia or wide or design else .522 if not warm else .562)
                    centre=t+h*(.565 if new or not house else .53)
                    col=r.choice(GLASS)
                    if loggia:col=('#26333d')
                    slab(frame,u,.029,centre,width+.176,.108,wh+.167)
                    slab(col,u,.094,centre,width,.061,wh)
                    if i==0 or width>=1.5:
                        slab(frame,u+.051,.15,centre,.077,.094,wh+.019)
                        if width>2.11:
                            for side in (-1,1):slab(frame,u+side*width*.258,.159,centre,.057,.058,wh)
                        if warm or design or wide:slab(frame,u,.161,centre+wh*.247,width,.069,.079)
                        if r.random()<.28:
                            slab(r.choice(['#7f827e','#857761','#c8bfa5','#80776d']),u-width*.252,.133,centre,width*.411,.035,wh-.041)
                    if loggia or (design and i%7 in (3,4,5)):
                        slab(band,u,.41,t+.072,bay,.927,.213)
                        slab(wall,u,.847,t+.442,bay,.135,.798)
                        slab(STEEL,u,.912,t+1.039,bay+.071,.092,.085)
                        slab(SILL,u+.473*bay,.511,t+.5*h,.184,.931,h)
                    elif house:
                        slab(band,u,.133,centre-wh*.51-.108,width+.16,.283,.129)
                        if r.random()<(.795 if warm else .512) and bay>2.85:
                            sign=1 if i%2 else -1
                            ac=u+sign*.391*bay
                            slab('#b6b2a7',ac,.324,t+1.026,.822,.54,.555)
                            slab('#5d6463',ac,.604,t+1.031,.473,.044,.396)
                            if r.random()<.27:slab(STEEL,ac,.247,t+.316,.046,.071,.742)
                if i%4==0 and not design:
                    slab('#b4a890' if house else STEEL,u-bay*.47,.298,H*.511,.128,.137,H*.983)
        edge=end
    if sport:gym(g,v(x,y),heading,z)
    obj=g.done('工学部 / '+(ob.get('name')or key),where)
    obj['OSM']=key;obj['街面估计层数']=levels
    obj['估算高程']=z+H
    obj['资料']='CC59、009 与开放地图' if house else '开放地图轮廓与照片局部，细节推演'
def build(where):
    present=set()
    for row in site.source('city')['buildings']:
        if row[0] not in KEYS:continue
        block(row[0],row,where)
        present.add(row[0])
    if present!=set(KEYS):raise ValueError(set(KEYS)-present)
    where['匹配建筑数']=len(present)
    print('SONGYUAN',len(present),'FOOTPRINTS',flush=True)
