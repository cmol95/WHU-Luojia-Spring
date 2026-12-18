"""S11. A pendant, rain-wet shoot of Somei-yoshino in close-up.
The branch originates in the same world-space cherry as the blocking pass.
All dimensions are metres except the small botanical sections, given in mm.
"""
from geo import *
from mathutils.bvhtree import BVHTree
import sakura,mats,flower_blade as blade
from flower_plan import plan
def materials():
    k='薄樱 / 逆光脉络'
    if k in mats.CACHE:return
    m,n=mats.make(k,'fffbf9')
    a=n.coord()
    c=n.tintattr()
    lip=n.n('Attribute',attribute_name='Lip').outputs['Fac']
    veins=n.n('Attribute',attribute_name='Vein').outputs['Fac']
    f=n.noise(a,802,4,.563,.022)
    smaller=n.noise(a,5198,2,.587,.032)
    c=n.tint(c,n.mix((.829,.81,.82),(1.132,1.094,1.109),f))
    c=n.tint(c,n.mix((1.,1.,1.),(1.117,1.173,1.165),lip))
    c=n.tint(c,n.mix((1.,1.,1.),(.98,.903,.924),n.mul(veins,.679)))
    h=n.add(n.mul(f,.43),n.add(n.mul(smaller,.207),n.mul(veins,.205)))
    b=n.bump(h,.000067,.294)
    coat=n.add(.048,n.add(n.mul(lip,.147),n.mul(.102,f)))
    # At the edge a smaller amount of pigment separates front and back scattering.
    n.output(n.thin(c,n.add(.347,n.mul(lip,.127)),n.ramp(f,.29,.75,.479,.329),nrm=b,
              **{'Sheen Weight':.162,'Coat Weight':coat,'Coat Roughness':.268,'IOR':1.37}))
    mats.define(k,m)
    for key,colour,r,t in [('细梗 / 侧光','92a456',.428,.161),('萼片 / 反卷','a37044',.506,.131),
                            ('未展 / 抱瓣','e8a6b8',.367,.283),('花药 / 双瓣','c6904e',.541,.089),
                            ('花丝 / 纤维','fff2eb',.482,.19),('苞鳞 / 红缘','98794b',.529,.173)]:
        m,n=mats.make(key,colour);p=n.coord()
        c=n.tintattr();f=n.noise(p,1626,3,.52)
        c=n.tint(c,n.mix((.751,.712,.69),(1.298,1.211,1.094),f))
        n.output(n.thin(c,t,r,nrm=n.bump(f,.000023,.258),**{'IOR':1.413,'Coat Weight':.086,'Coat Roughness':.315}))
        mats.define(key,m)
def write(g,j,data):sakura.store_colors(g,j,data)
def tint(g,j,value):
    write(g,j,[sakura.col(value)]*(len(g.verts)-j))
def surface(g):
    return BVHTree.FromPolygons(g.verts,g.faces)
def stem(d):
    """Lay lenticels into interpolated bark triangles. Their short axis
    stays normal to the *actual* surface even at knots and small bends."""
    g=Mesh();ref=Mesh()
    for i,(pts,radii) in enumerate(d.shoots):
        for m in (g,ref):m.tube('twig_detail',pts,radii,32,irregular=.157)
    bvh=surface(ref)
    num=0;bad=0
    for b,(pts,radii) in enumerate(d.shoots):
        r=random.Random(b*8817+10633)
        for idx,(p,q) in enumerate(zip(pts,pts[1:])):
            axis=(q-p).normalized()
            u,w,_=ortho(axis)
            length=(q-p).length
            radius=radii[idx]
            for j in range(max(3,int(length*2467))):
                a=r.uniform(.024,.975)
                side=Q(axis,tau*r.random())@u
                start=p.lerp(q,a)
                hit,normal,face,dd=bvh.ray_cast(start,side,radius*1.9)
                if hit is None:continue
                if normal.dot(side)<0.:normal=-normal
                across=axis.cross(normal).normalized()
                if across.length<.7:continue
                tangent=normal.cross(across).normalized()
                rot=Matrix((across,tangent,normal)).transposed().to_quaternion()@rotz(r.gauss(0,.243))
                ex=min(.102*radius,r.uniform(.000045,.000271))
                width=min(radius*.236,ex*r.uniform(1.366,3.926))
                depth=r.uniform(.45,.977)*ex
                centre=hit-normal*(.338*depth)
                m=r.choice(['#655348','#544540','#675044','#956d50','#837065','#453736','#ae8c6d','#ad9f8a'])
                g.ball(m,centre,(width,ex,depth),8 if width>.00015 else 6,4,rot)
                num+=1
                if bvh.find_nearest(centre)[3]>depth:bad+=1
                if width>.00031 and j%3==2:
                    g.ball('#48342e',centre+normal*.67*depth,(width*.836,ex*.246,depth*.498),8,4,rot)
            if idx%4==2 and r.random()<.63:
                side=Q(axis,tau*r.random())@u
                hit,normal,face,dd=bvh.ray_cast(p,side,radius*1.9)
                if hit is None:continue
                rnd=basis(side*.75+axis*.779)
                end=hit+rnd@(Z*r.uniform(.0019,.0048))
                g.tube('twig_detail',[hit-side*.00074,hit,(hit+end)*.5,end],[.00199,.00179,.00149,.00091],12)
                g.ball('#76503c',end,(.000977,.00115,.00197),12,8,rnd)
                for j in range(3):
                    g.ball(['#58392f','#976452','#764635'][j],end+rnd@polar(j*tau/3.,.00071,.00009),
                           (.000461,.000763,.00146),8,5,rnd@rotz(j*tau/3.)@Q(Y,-.421))
    print('BARK',num,'miss',bad,flush=True)
    return g,bvh

def blend_colour(a,b,t):
    return sakura.col(a).lerp(sakura.col(b),clamp(t))
def splash(g,at,R):
    # The underside intersects the true surface; a transparent cap remains adhered.
    g.lathe('raindrop',at,[(R*.376,-.00021),(R*.473,-.000031),(R*.762,R*.311),
        (.928*R,R*.681),(R,R*1.015),(.931*R,R*1.354),(.751*R,1.626*R),
        (.444*R,1.852*R),(.041*R,1.94*R)],25,basis(-Z))
def stem_water(g,d,tree):
    # Locate the lower hemisphere by ray casting from the interpolated woody path.
    for x,y,sz in [(-.076,.004,.00248),(.0894,.00315,.00147),(-.14,.018,.00182),(-.128,.018,.00061)]:
        pt,normal,idx,depth=tree.ray_cast(v(x,y,-.09),Z,.236)
        if pt is not None and normal.z<-.17:splash(g,pt,sz)
    return tree.ray_cast(v(.066,.0026,.009),Z,.094)[0]
def stalk(g,start,ctrl,p,d,tag):
    """The last two millimetres of each curved pedicel share the calyx axis."""
    s=len(g.verts)
    end=p-.006785*d
    q=ctrl*2-(start+end)*.5
    w=curve([start,mix(start,q,.45),ctrl,mix(ctrl,end,.542),end-.00195*d,end],3)
    rr=[(.000482-.000097*sin(pi*k/15)+.000154*(k/15)**3) for k in range(16)]
    g.tube('细梗 / 侧光',w,rr,11)
    gradient=[]
    for i in range(len(w)):
        c=blend_colour('899042','a5b659',.576+.352*sin(i*.411+tag))
        c=c.lerp(sakura.col('9c4644'),smooth((i/15-.54)/.446)*(.723+.218*cos(tag*4.854)))
        gradient.extend([c]*11)
    write(g,s,gradient)
def calyx(g,fl,r):
    p=fl['p'];q=fl['q'];bud=fl['bud']
    seed=random.Random(int((p.x+p.z*.33)*1e7))
    ratio=seed.uniform(.48,.81);height=seed.uniform(1.0,1.56)
    # Radius follows the pedicel, widening where the petals emerge.
    w=ratio if bud else 1.
    def at(th,rd,h):return p+q@polar(th,rd*.001,h*.001)
    base=blend_colour('71893d','9c3b46',r.random()**.72)
    st=len(g.verts)
    profile=[(.69,-7.23),(.767,-6.78),(1.126,-6.534),(1.372,-5.657),(1.431,-4.365),
             (1.627,-3.428),(max(1.842,2.39*w),-2.441),(max(2.05,3.126*w),-1.28),
             (max(2.06,3.25*w),-.657),(max(2.045,3.07*w),-.072),(max(2.,2.78*w),.096)]
    rows=[];colours=[]
    for i,(rad,h) in enumerate(profile):
        row=[]
        for j in range(30):
            a=tau*j/30
            fold=cos(5.*a+.34*i)
            row.append(at(a,rad*(1.+.041*fold),h+.036*fold))
            c=base.lerp(sakura.col('a6854b'),smooth((i-2)/8)*.442)
            colours.append(c*(.976+.092*fold))
        rows.append(row)
    g.grid('萼片 / 反卷',rows,True,caps=True)
    write(g,st,colours)
    if bud:
        # The enclosed first petal and the five folding outer petals share one surface of revolution.
        core=[(.001*ratio*rd*.962,.001*height*h)for rd,h in
              [(2.18,-1.869),(3.71,.094),(4.38,2.338),(4.22,5.216),(3.09,7.729),(1.713,9.13),(.8,9.5),(.08,9.686)]]
        st=len(g.verts);g.lathe('未展 / 抱瓣',p,core,30,q)
        write(g,st,[blend_colour('b7456d','ffe8f2',.379+.596*i/len(core))for i in range(len(core))for j in range(30)])
        for j in range(5):
            angle=j*tau/5
            bright=r.uniform(.924,1.057)
            st=len(g.verts);rows=[];colours=[]
            for i in range(22):
                t=i/21.
                h=-1.43+11.113*(1.-(1.-t)**1.348)
                rad=float(np.interp(h,[-1.43,.18,1.43,2.81,4.51,5.51,6.81,8.25,9.19,9.46,9.7],
                  [2.56,3.94,4.419,4.635,4.621,4.407,3.877,2.899,1.805,1.21,.421]))
                row=[]
                for l in range(13):
                    a=l/6.-1.
                    # One free lip rides over the neighbouring petal without a straight seam.
                    th=angle+.862*t+a*(.696+.047*sin(t*pi))+.068*sin(t*3+j*.86)
                    high=h+.092*cos(a*3.24+t*3.+j)*sin(pi*t)
                    dist=rad*(1.+a*.047+.012*sin(a*5.63+j+2.07*t))
                    row.append(at(th,dist*ratio,high*height))
                    c=blend_colour('c45673','fff1f5',clamp(.118+t*.948+.066*a))
                    colours.append(c*(bright+.04*abs(a)+.02*cos(a*12.)))
                rows.append(row)
            g.grid('未展 / 抱瓣',rows,sm=True)
            write(g,st,colours)
    # A single whorl of five lanceolate sepals, gently reflexed.
    for j in range(5):
        st=len(g.verts)
        angle=j*tau/5+r.uniform(-.087,.077)
        outside=blend_colour('846844','6e8b42',r.uniform(.077,.91))
        end=r.uniform(.917,1.185)
        rows=[];colours=[]
        for i in range(14):
            t=i/13.
            if bud:
                lo=-2.09
                h=lo+t*(2.09+4.414*height*end)
                # At its base the leaf is embedded in the throat. Upper portion peels away.
                rr=float(np.interp(h/height,[-2.1,-1.5,-.61,.181,1.59,2.85,4.25,6.1],
                        [2.39,2.84,3.718,4.27,4.945,5.115,5.081,4.594]))
                rad=rr*ratio+.653*(t**3)+.147
                rad=mix(max(1.65,2.36*ratio),rad,smooth(t/.224))
            else:
                h=-2.115+.574*t-.941*t*t+.312*sin(pi*t)
                rad=2.27+4.751*t*end
            row=[]
            for l in range(9):
                a=l*.25-1.
                width=(.44+.17*sin(pi*t))*(.995-t**1.48)+.023
                c=base.lerp(outside,smooth(t*1.684))
                c=c.lerp(sakura.col('9d3b40'),.17+.527*smooth((abs(a)-.596)*2.471))
                if abs(a)<.21:c=c.lerp(sakura.col('cbb96d'),.42)
                row.append(at(angle+a*width+.122*t,rad-.225*a*a*(1.-t)+.094*cos(3*a),h+.099*a*a+.112*a*t))
                colours.append(c)
            rows.append(row)
        g.grid('萼片 / 反卷',rows)
        write(g,st,colours)

def reproductive(g,fl,r):
    q,p=fl['q'],fl['p']
    def ray(th,rd,h):return p+q@polar(th,rd*.001,h*.001)
    # Recess the pistil base inside a pale, finely scalloped nectary.
    g.lathe('#938a43',p,[(.00267,-.00017),(.00243,.000081),(.00191,.000304),(.000902,.000067),(.000114,-.00014)],32,q)
    for i in range(20):
        angle=tau*i/20.
        g.ball(r.choice(['#a58847','#acc166','#9b9957','#a69b61']),ray(angle,1.763,.15),
               (.000699,.000308,.000311),8,5,q@rotz(angle))
    count=r.randint(29,34)
    for i in range(count):
        a=2.3999632*i+r.uniform(-.135,.131)
        step=(i+1)/count
        radial=1.137+1.139*step
        reach=r.uniform(1.871,3.973)+step*4.061
        h=r.uniform(4.569,6.71)+step*.357
        curve=r.uniform(-.131,.125)
        pts=[];sizes=[]
        for j in range(9):
            t=j/8
            dist=radial+(reach-radial)*(.235*t+.765*t**1.921)
            pts.append(ray(a+curve*sin(t*pi),dist,h*(1.142*t-.142*t*t)))
            sizes.append(.000112-.000059*t**.617)
        st=len(g.verts)
        g.tube('花丝 / 纤维',pts,sizes,7)
        c=blend_colour('e99ca6','f5dbba',r.random()*.889)
        write(g,st,[c.lerp(sakura.col('fff3de'),smooth(.19+j*.164))for j in range(9)for k in range(7)])
        rot=q@rotz(a)@Q(Y,r.uniform(-.773,1.177))@Q(X,r.uniform(-.834,.983))
        chosen=r.choice(['c38934','d88f33','cc8228','d99636','bb7835','dab24a','a95f23'])
        scale=r.uniform(.86,1.087)
        st=len(g.verts)
        for s in (-1.,1.):
            g.ball('花药 / 双瓣',pts[-1]+rot@v(s*.000086*scale,.000012*s,.000029),
                   (.000116*scale,.000275*scale,.000113*scale),8,5,rot@Q(Z,.118*s))
        tint(g,st,chosen)
        for j in range(r.choice([0,1,2,3])):
            dx=r.choice([1,-1])*.000084
            g.ball('#eeba59',pts[-1]+rot@v(dx,r.uniform(-.00018,.000182),.000133),r.uniform(.000026,.00006),5,3,rot)
    path=[p+q@v(.000359*t*t,-.000181*t,.007104*t) for t in np.arange(11)/10.]
    g.tube('styles',path,[.000273-.000164*i/10 for i in range(11)],10)
    g.ball('#b5b76b',path[-1],(.000276,.000236,.000129),12,6,q)
def stipules(g,start,d,r):
    # Overlapping reddish scales surround the point where stalks branch.
    q=basis(d)
    g.ball('#613b27',start,(.00234,.00229,.00323),14,9,q)
    for j in range(7):
        a=j*tau/7
        tint0=blend_colour('713e2f','96853f',r.random())
        tint1=blend_colour('8e3830','a86434',r.random())
        st=len(g.verts);rows=[];colors=[]
        end=r.uniform(.87,1.79)
        for i in range(10):
            t=i/9
            z=-.00206+.004869*t*end
            h=(.001367+.0021*t+.001021*sin(t*pi))
            row=[]
            for l in range(7):
                k=l/3-1
                theta=a+k*.593*(1.-t*t+.041)
                row.append(start+q@polar(theta,h-.00016*abs(k),z))
                colors.append(tint0.lerp(tint1,clamp(.726*abs(k)+t*.291)))
            rows.append(row)
        g.grid('苞鳞 / 红缘',rows);write(g,st,colors)
    for j in range(r.randint(1,4)):
        v1=q@polar(j*2.3996,r.uniform(.007,.012),r.uniform(.004,.01))
        sakura.leaf(g,start,v1,r.uniform(.0013,.0023),r,level=0)
def blossom(g,fl,blades,poses):
    tag=fl['group']*31+fl['index']
    start=fl['origin']
    r=random.Random(tag*11773+715)
    stalk(g,start,fl['ctrl'],fl['p'],fl['d'],tag)
    calyx(g,fl,r)
    if not fl['bud']:
        for b in blades:
            start_index=len(g.verts)
            vs=blade.flower_mesh(g,b,poses.get(b.name))
            if r.random()<.147:
                # Use a point on the tessellated petal. A bead faces the upward side.
                row=r.randint(13,30);idx=r.randint(19,62)
                xyz=np.array(vs)*.001
                tangent=V(xyz[row+1,idx]-xyz[row-1,idx])
                along=V(xyz[row,idx+1]-xyz[row,idx-1])
                normal=tangent.cross(along).normalized()
                if normal.z<0:normal=-normal
                radius=r.uniform(.000219,.000774)
                sakura.droplet(g,V(xyz[row,idx])-normal*(radius*.074),radius,normal)
        reproductive(g,fl,r)
def wave(i,f):
    # Independent motion of each entire umbel. The spur at x=66 mm
    # carries a drop, and its neighbours move little as that drop pinches off.
    rate=.146+.0069*(i%7)
    gust=.0099*sin(rate*f+.851*i)+.0036*sin(f*.333+i*1.387)
    q=Q(Y,gust*(.316 if i in (2,3) else .94))@Q(X,gust*.798)
    return q
def group_geometry(d,i,blades,poses):
    start,direction,n,stage=d.spurs[i-1]
    g=Mesh()
    stipules(g,start,direction,random.Random(34+29*i))
    contents=[]
    for fl in d.flowers:
        if fl['group']!=i:continue
        chosen=[b for b in blades.values() if b.flower is fl]
        blossom(g,{**fl,'origin':start},chosen,poses)
        contents.append(str(fl['index'])+(' 蕾' if fl['bud'] else ' 开放'))
    blade.complete(g)
    g.verts=[p-start for p in g.verts]
    return g,contents
def build(where,base,head,q,orient,frames):
    materials()
    d=plan()
    poses=json.loads((DATA/'flower_17.json').read_text('utf8'))
    blades=blade.blades(d)
    wood,tree=stem(d)
    pivot=stem_water(wood,d,tree)
    wood.verts=[p-base for p in wood.verts]
    main=wood.done('樱园 / 低垂的染井吉野',where,head,q)
    for f in range(-3,frames+8,2):channel(main,'rotation_quaternion',f,orient(f))
    for i,(origin,_,n,stage) in enumerate(d.spurs,1):
        g,labels=group_geometry(d,i,blades,poses)
        ob=g.done(f'雨后的伞房花序 / {i:02d}',where,origin-base,wave(i,1),parent=main)
        ob['花朵']='，'.join(labels);ob['单位']='米'
        for f in range(-3,frames+6,2):channel(ob,'rotation_quaternion',f,wave(i,f))
    print('FLOWERS',len(d.spurs),len(d.flowers),len(blades),tuple(pivot),flush=True)
    return main,pivot
