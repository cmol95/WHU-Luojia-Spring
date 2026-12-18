"""Yoshino cherry Prunus × yedoensis. All dimensions in metres, all meshes generated locally.
HERO 0 = petal notch, veins, curled filaments, anthers, sepals and water beads
NEAR 1 = folded petals, stems, pistil. MID 2 = serrated flower disk, individual visible calyces.
FAR 3 = stylised bunch on each flowering spur, never a screen-facing card.
"""
from geo import *
import cine,mats
from functools import lru_cache
from dataclasses import dataclass
@dataclass
class Bloom:
    diameter:float=.035
    bud:float=.125
    fresh:float=.08
    late:float=.035
    wet:float=.11
    mass:float=1.
    hue:float=0
    petals:int=5
    stamens:int=32
YOSHINO=Bloom()
def col(a):return V(shade(a))
def colored(g,start,c):
    if not g.colors and start:g.colors=[(1.,1.,1.)]*start
    assert len(g.colors)==start
    g.colors.extend([c]*(len(g.verts)-start))
def store_colors(g,start,data):
    if not g.colors and start:g.colors=[(1.,1.,1.)]*start
    if len(g.colors)<start:g.colors.extend([(1.,1.,1.)]*(start-len(g.colors)))
    g.colors.extend(data)
def pad(g):
    if g.colors and len(g.colors)<len(g.verts):g.colors.extend([(1.,1.,1.)]*(len(g.verts)-len(g.colors)))
def petal(g,r,p,q,size=.0165,half=.0064,bend=.00265,level=0,pink=.1,open_=1,free=False):
    # Translucent fan with an emarginate tip, a shallow furrow and twisted edges.
    U,W,H=q@X,q@Y,q@Z
    root=col('e08a9b').lerp(col('f5cbc9'),r.random()*.69)
    blade=col('fffaf8').lerp(col('ffc0d3'),pink)
    lip=col('fffefd').lerp(col('ffe2ec'),pink)
    phase=r.random()*tau
    twist=r.uniform(-.0013,.0013);skew=r.uniform(-.00165,.00165)
    depth=r.uniform(.030,.097)
    scale=size/.0165
    rows=[];colors=[];s=len(g.verts)
    if level==0:tt=[0,.055,.12,.19,.26,.33,.40,.47,.54,.61,.68,.75,.81,.86,.90,.935,.96,.98,.992,1];uu=[sin(pi*k/48) for k in range(-24,25)]
    elif level==1:tt=[0,.32,.72,.98];uu=[-1,-.46,0,.46,1]
    else:tt=[0,.67,1];uu=[-1,0,1]
    for t in tt:
        row=[]
        tip=t**3
        for u in uu:
            notch=depth*bell(u+.065*sin(phase),.105+.03*sin(phase))
            rnd=.007*sin(u*12+phase+t*3)+.004*sin(u*25-phase)
            x=size*(t-.345*(1-sqrt(max(0,1-u*u)))*t**2.2-notch*t**4+rnd*tip)
            f=x/size
            width=half*(.095+.905*sin(min(1,t*1.25)*pi*.5)**1.05)
            y=width*u+skew*t*t
            vein=.5+.5*cos(u*16+.5*sin(phase+t*5))
            z=bend*(1.58*f-.70*f*f+.23*sin(t*3))+scale*(.00125*u*u*(t**.72)+twist*t*u+.00034*sin(u*8+phase+t*2)*t+.000038*vein*t+.00017*sin(u*17+phase)*tip+.00008*sin(u*40+phase)*tip)
            z+=size*(1-open_)*(.67*t+.23*t*t)
            if free:z-=bend*f
            row.append(p+U*x+W*y+H*z)
            colour=root.lerp(blade,smooth((t+.025)/.51)).lerp(lip,smooth((t-.72)*3))
            colors.append(colour*(.977+.023*vein+.015*sin(u*9)))
        rows.append(row)
    g.grid('petal' if level==0 else 'flower',rows,sm=True,flip=True);store_colors(g,s,colors)
    return rows
def droplet(g,p,rad=.0008,n=Z):
    q=basis(n)
    g.lathe('raindrop',p,[(rad*.82,-rad*.09),(rad*.991,.17*rad),(rad*.91,.46*rad),(rad*.62,.705*rad),(rad*.3,rad*.832),(rad*.025,rad*.863)],14,q)
def leaf(g,p,vec,w,r,color=None,level=1,roll=None):
    ln=vec.length
    a=vec.normalized();b=Z.cross(a).normalized()
    if b.length<.9:b=X.copy()
    b=Q(a,r.uniform(-.95,.95) if roll is None else roll)@b;c=a.cross(b)
    start=len(g.verts);rows=[];colors=[]
    base=V(color) if color is not None else col('b2bb56').lerp(col('c47543'),r.random()*.58)
    N=18 if level==0 else 4
    for i in range(N+1):
        t=i/N
        rib=p+vec*t+c*(ln*.12*sin(t*pi))
        width=w*(.015+sin(t*pi)**.87*(1.1-t*.25))*(.91 if i%2 else 1)
        row=[]
        for side in (-1,0,1):
            at=rib+b*(width*side)+c*(abs(side)*width*.21)
            if level==0 and side:at+=a*(w*.132*(i%2))
            row.append(at);colors.append(base*(.85+.27*(side==0)+t*.22))
        rows.append(row)
    g.grid('leaf',rows,sm=True,flip=True);store_colors(g,start,colors)
    if level==0:g.tube('young',[row[1] for row in rows],[.00017-.000128*i/N for i in range(N+1)],5)
def floret(g,r,p,d,level=0,spec=YOSHINO,bud=False,openness=1,scale=1,stalk=None):
    d=d.normalized()
    q=basis(d,r.random()*tau)
    def w(x=0,y=0,z=0):return p+q@v(x,y,z)
    def ray(theta,rad,z):return p+q@polar(theta,rad,z)
    scl=scale*r.uniform(.88,1.08)*spec.diameter/.035
    pink=clamp(r.betavariate(1.9,6)*(.51 if level==0 else .347)+spec.hue+(1-openness)*.45)
    if level<2:
        g.lathe(r.choice(['sepal','budstem','#976139','#9b654a']),p,[(.00076,-.0073),(.00129,-.0067),(.00145,-.0042),(.0022,-.0019),(.0032,-.00032),(.003,.00014)],10 if level==0 else 6,q)
        for j in range(5):
            theta=j*tau/5+r.uniform(-.13,.13)
            h=.004 if bud else -.001
            z=-.0014
            g.face(r.choice(['#af8642','#936834','#9e6352','#9a7d3f']),[ray(theta-.46,.002,z),ray(theta,.005 if bud else .0069,h),ray(theta+.46,.002,z),ray(theta,.0027,.00035)],True)
    if bud:
        if level==0:
            bdr=random.Random(int((p.x+p.z*.33)*1e7))
            ratio=bdr.uniform(.48,.81);height=bdr.uniform(1.0,1.56)
            def bray(th,rr,zz):return ray(th,rr*ratio,zz*height)
            g.lathe('bud',p,[(ratio*r0,height*z0) for r0,z0 in [(.0021,-.0019),(.0037,.0002),(.0045,.0026),(.00425,.0053),(.003,.0076),(.001,.00935)]],15,q)
            for j in range(5):
                th=j*tau/5
                rows=[];colors=[];start=len(g.verts);bright=r.uniform(.87,1.1)
                for i,(rr,z) in enumerate([(.0028,-.001),(.004,.0006),(.00473,.0029),(.00449,.0054),(.00335,.0076),(.0016,.0094),(.0002,.0096)]):
                    row=[]
                    for h in range(6):
                        dd=.6-h*.23;row.append(bray(th+i*.12+dd,rr*(1+dd*.06),z+.00038*sin(h*.6)))
                        colors.append(col('bf5868').lerp(col('fff4f5'),(i+.1*h)/7)*bright)
                    rows.append(row[::-1])
                g.grid('flower',rows);store_colors(g,start,colors)
                g.face(bdr.choice(['#a99239','#b2764f','#778c43']),[bray(th-.62,.0046,.001),bray(th,.0054,.0059),bray(th+.62,.0046,.001),bray(th,.0022,-.004)])
        else:g.ball('bud',w(z=.0036),(.0045,.0045,.006),6,4,q)
        return
    if level>=2:
        center=col('eac9c5').lerp(col('fce8d9'),r.random())
        color=col('fffdfc').lerp(col('f8c3df'),pink*.55)
        u,w_,n=q@X,q@Y,q@Z
        start=len(g.verts)
        ring=[];colors=[center];radius=scl*.017
        for j in range(5):
            t=tau*j/5
            for x,h in ((-.5,.55),(-.25,.94),(.04,.89),(.27,.96)):
                a=t+tau*x/5
                rr=radius*h*r.uniform(.90,1.06)
                ring.append(p+u*(cos(a)*rr)+w_*(sin(a)*rr)+n*(rr*r.uniform(.10,.46)))
                colors.append(color)
        g.points([p]+ring)
        for j in range(len(ring)):g.f('flower',(start,start+1+j,start+1+(j+1)%len(ring)),True)
        store_colors(g,start,colors)
        return
    start=r.random()*pi
    for i in range(spec.petals):
        if spec.late>0 and i==4 and r.random()<spec.late:continue
        a=start+tau*i/5+r.uniform(-.086,.086)
        k=q@rotz(a)@Q(Y,r.uniform(-.185,.085))@Q(X,r.uniform(-.22,.21))
        rows=petal(g,r,ray(a,.00135,.000085*(i%3)),k,.016*scl*r.uniform(.9,1.08)*(.52+.48*openness),.00736*scl*r.uniform(.90,1.11)*(.56+.44*openness),scl*r.uniform(.00022,.0061),level,pink,openness)
        if level==0 and r.random()<spec.wet:
            pt=rows[r.randint(5,len(rows)-2)][r.randrange(3,len(rows[0])-3)]
            droplet(g,pt,r.uniform(.00029,.00102),k@Z)
    g.ball('#c6a765',p,(.0025,.0025,.00082),9,4,q)
    if level==0:
        for i in range(spec.stamens+r.randint(-3,2)):
            t=i*2.39996+r.uniform(-.14,.14)
            f=i/spec.stamens
            rr=.00135+.00097*f
            reach=r.uniform(.002,.0036)+f*.0042
            h=r.uniform(.0045,.0065)+f*.00064
            apex=ray(t,reach,h)
            path=[ray(t,rr,0),ray(t-.07,rr+.00055,h*.33),ray(t-.08,rr+(reach-rr)*.53,h*.74),apex]
            g.tube(r.choice(['filament','#ffe4db','#ebbfad','#feeddf']),path,[.000098,.000067,.000059,.000052],5,False)
            g.ball(r.choice(['pollen','#d49034','#d68c35','#eaa041','#efd082']),apex,(.000177,.000291,.000153),7,4,q@rotz(t)@Q(X,r.random()))
        g.cylinder('styles',p,w(.00028,0,.00735),.000238,8,.000093)
        g.ball('young',w(.00028,0,.00736),(.000285,.00027,.00019),8,5)
    else:
        for i in range(8):
            th=i*tau/8
            tip=ray(th,.004,.005)
            g.cylinder('filament',ray(th,.0014,0),tip,.00013,3,caps=False)
            g.ball('pollen',tip,.00037,4,3)
def umbel(g,r,base,direction,level=0,spec=YOSHINO,n=None,stage=None,record=None):
    """Spur with a small umbel of 3–4 nodding flowers."""
    U,W,N=ortho(direction)
    n=n or r.choice([3,3,3,4,4])
    phase=r.random()*tau
    isbud=r.random()<(spec.bud*.46) if stage is None else stage=='bud'
    if record is not None:record.spur(base,N,n,stage)
    if level<2:g.ball('#61402c',base,(.003,.003,.0039),7,5,basis(N))
    for j in range(n):
        a=phase+j*tau/n+r.uniform(-.24,.24)
        outward=U*cos(a)+W*sin(a)
        twig=(N*r.uniform(.75,1.26)+outward*r.uniform(.44,.92)-Z*r.uniform(.03,.23)).normalized()
        bud=isbud or (r.random()<spec.bud*.76 and stage!='open')
        f=(twig-Z*r.uniform(.08,.41)+outward*r.uniform(.06,.23)).normalized()
        seg=base+twig*(r.uniform(.0195,.025) if not bud else r.uniform(.009,.018))
        p=seg+f*.0072
        if level==0:
            ctrl=base.lerp(seg,.54)+Z*r.uniform(.0007,.00235)+U*r.uniform(-.001,.001)
            g.tube(r.choice(['#869345','#92a54d','#ad9858','#aa694d']),[base,ctrl,seg],[.00048,.00042,.00057],6)
        elif level==1:g.cylinder('stalk',base,seg,.00051,4,caps=False)
        elif level==2:g.cylinder('stalk',base,p,.0006,3,caps=False)
        opening=1 if r.random()>.13 else r.uniform(.44,.92)
        if record is not None:record.flower(ctrl,seg,p,f,bud,opening,r.getstate())
        floret(g,r,p,f,level,spec,bud,opening)
    if level<=1:
        for j in range(r.randrange(1,5)):
            a=j*2.39+phase
            leaf(g,base,(U*cos(a)+W*sin(a))*r.uniform(.004,.008)+N*.005,.00175,r,level=1)
        if r.random()<spec.fresh:
            leaf(g,base,(N+W)*r.uniform(.013,.029),r.uniform(.006,.010),r,level=level)
def hero(branch_seed=17,portrait=False,record=None):
    r=random.Random(branch_seed);g=Mesh()
    base=[v(-.286,.067,.116),v(-.19,.046,.072),v(-.147,.018,.062),v(-.08,.005,.043),v(-.042,.003,.045),v(.026,.002,.022),v(.078,.002,.04),v(.121,.008,.036),v(.196,.016,.068)]
    branches=[(base,.0067,.00150),
        ([base[2],v(-.133,.026,.024),v(-.114,.009,.016),v(-.097,.008,-.021),v(-.069,.002,-.029)],.0046,.0013),
        ([base[4],v(-.023,-.001,.032),v(-.007,.001,.019),v(.011,-.006,.014)],.0038,.0017),
        ([base[5],v(.032,.015,.005),v(.063,.004,-.006),v(.08,.015,-.004),v(.101,.01,-.021)],.0032,.001),
        ([base[3],v(-.075,.03,.06),v(-.039,.045,.072),v(-.014,.056,.091),v(.024,.06,.106)],.0038,.00065)]
    if portrait:
        branches[1]=([base[2],v(-.137,.024,.034),v(-.119,.014,.02),v(-.103,.007,-.013),v(-.069,.002,-.029)],.00435,.00113)
        branches[0]=(base,.0067,.00065)
    for ps,d,d1 in branches:
        pts=curve(ps,4)
        rd=[mix(d,d1,i/(len(pts)-1))*r.uniform(.88,1.12) for i in range(len(pts))]
        if record is not None:record.shoot(pts,rd)
        g.tube('twig_detail',pts,rd,16,irregular=.176)
        gr=random.Random(len(g.verts))
        for ii,(a,rad) in enumerate(zip(pts[:-1],rd)):
            t=(pts[ii+1]-a).normalized()
            u,w,_=ortho(t)
            for jj in range(22):
                q=Q(t,gr.random()*tau);c=q@u
                pt=a.lerp(pts[ii+1],gr.random())+c*rad*gr.uniform(.864,1.068)
                size=gr.uniform(.0001,.0004)
                g.ball(gr.choice(['#5e4f4d','#62473f','#372827','#794c38','#988475']),pt,(size*gr.uniform(1.23,2.84),size,size*.45),5,3,Matrix((q@w,t,c)).transposed().to_quaternion())
            if gr.random()<.26:
                n=Q(t,gr.random()*tau)@w
                at=a+n*rad*.87
                direction=(n*.86+t*.58).normalized()
                end=at+direction*gr.uniform(.0021,.007)
                g.cylinder('twig_detail',at,end,.00148,8,.00098)
                g.ball('#794234',end,(.0013,.0012,.0021),7,5,basis(direction))
        for i,(a,rad) in enumerate(zip(pts,rd)):
            t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            u,w,_=ortho(t)
            for j in range(5):
                q=Q(t,r.random()*tau)
                p=a+q@(w*rad)+t*r.uniform(-.003,.003)
                g.ball(r.choice(['#655445','#493227','#815546','#372923']),p,(.00052,.00025,.000145),5,3,basis(q@w)@rotz(1.5))
            if i%3==1:
                g.ball('twig',a,(rad*1.17,rad*1.18,rad*.65),8,5,basis(t))
            if r.random()<.11:droplet(g,a-Z*rad,r.uniform(.0009,.0017),-Z)
    for a,d,count,stage in [(base[4],(-.28,-.65,-.64),4,'open'),(base[5],(.41,-.52,-.43),3,'open'),
        (base[6],(.46,-.46,.19),4,'bud'),(base[7],(.3,-.66,-.36),4,None),(base[2],(-.57,-.6,.15),4,None),
        (branches[1][0][-1],(.48,.33,-.5),3,'bud'),(branches[1][0][-2],(-.51,-.6,-.32),4,None),
        (branches[2][0][-1],(-.15,-.76,-.13),3,'open'),(branches[3][0][-2],(.11,-.66,-.52),4,None),
        (branches[4][0][-1],(.0,-.62,-.26),4,None),(branches[4][0][1],(-.55,-.15,.31),4,None)]:
        umbel(g,r,a,V(d),0,n=count,stage=stage,record=record)
    if portrait:
        umbel(g,r,base[-1],v(.72,-.36,.26),0,n=2,stage='bud',record=record)
    for w_,sz in [(v(-.076,.004,.039),.0026),(v(.0894,.00315,.03775),.0016),(v(-.14,.018,.057),.0019)]:
        g.lathe('raindrop',w_,[(.22*sz,-sz*.3),(.52*sz,0),(.92*sz,.68*sz),(sz,sz),(.89*sz,1.42*sz),(.66*sz,1.71*sz),(.33*sz,1.90*sz),(.036*sz,1.97*sz)],17,basis(-Z))
    pad(g);return g
def demo(args):
    scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=96
    cine.sky('spring',az=151,alt=34,ex=1.24,fill=1.34,sun=3.48)
    cine.light('反光板 · 云间','AREA',(.36,-.51,.62),'e7f4ff',6.4,.57,look=(.0,.0,.0))
    mg=hero();obj=mg.done('染井吉野 · 雨珠与半开花序','研究 / 35 mm')
    print('HERO FACES',len(mg.faces),flush=True)
    base=Mesh();r=random.Random(329)
    base.box('grass',(0,2,-1.4),(40,30,.1))
    for i in range(1400):
        p=v(r.uniform(-2.5,2.5),r.uniform(1.1,3.9),r.uniform(-.51,1.8))
        base.ball(r.choice(['#324425','#446235','#789341','#163826','#a9b45c','#5e8344']),p,(.091,.072,.088),6,4)
    base.done('远处 · 散焦','研究 / 背景')
    for j in range(8):
        put(obj,'远处花枝','研究 / 背景',v(r.uniform(-.28,.28),r.uniform(.22,.72),r.uniform(-.19,.23)),(r.random(),r.uniform(-1.1,1.1),r.random()*.6),r.uniform(.86,1.3))
    cam=cine.dolly(((-.045,-.623,-.075),(.019,-.538,-.052)),((.001,-.01,.015),(.013,-.01,.011)),96,91,8.2,(.592,.511))
    for f in range(1,100,3):channel(obj,'rotation_euler',f,(.032*sin(f*.074),.023*sin(f*.093),.015*sin(f*.14)))
    scene.frame_set(1);cine.set_quality(1920,32)
    save(DATA/'Yoshino.blend')
    for f in (1,72):cine.render(ROOT/'review'/('flower_'+str(f)+'.png'),f,int(args[0]) if args else 1440,32)

from scatter import Grove,catalog,breeze
def far_bunch(g,r,p,normal,level,spec):
    # A distant flower cluster is still an irregular, open, cupped shell.
    n=r.choice([2,3,3,4]) if level==3 else r.choice([2,3,4])
    u,w,d=ortho(normal)
    swing=r.random()*tau
    col0=col('fffcfc').lerp(col('f1bacc'),r.uniform(.021,.227))
    if level==3:
        for j in range(n):
            a=tau*j/n+swing
            ds=(d+u*cos(a)*.92+w*sin(a)*.92).normalized()
            up,wp,dp=ortho(ds)
            cc=p+ds*r.uniform(.018,.03)
            t=r.uniform(.015,.021)
            start=len(g.verts)
            g.points([cc]+[cc+(up*cos(k*tau/7)+wp*sin(k*tau/7))*t*r.uniform(.83,1.17)+dp*(.002+.002*(k%3)) for k in range(7)])
            for k in range(7):g.f('flower',(start,start+1+k,start+1+(k+1)%7),True)
            store_colors(g,start,[col0*.57]+[col0*r.uniform(.91,1.05)]*7)
    else:
        for j in range(n):
            a=tau*j/n+swing
            ds=(d+u*cos(a)+w*sin(a)).normalized()
            up,wp,dp=ortho(ds);cc=p+ds*.024
            t=r.uniform(.019,.029)
            start=len(g.verts)
            g.face('flower',[cc+(up*cos(k*tau/5)+wp*sin(k*tau/5))*t+dp*r.uniform(-.008,.008) for k in range(5)])
            store_colors(g,start,[col0*r.uniform(.71,1.04)]*5)
def spray(seed=5,level=2,season='spring',density=1.0,spec=YOSHINO):
    g=Mesh();r=random.Random(seed)
    k=r.uniform(.44,.80) if level<4 else r.uniform(.63,.96)
    branch=[ORIGIN]
    for j in range(1,6):
        ang=r.random()*tau
        branch.append(branch[-1]+polar(ang,r.uniform(.014,.072),k/5*r.uniform(.8,1.13)))
    groups=[(branch,.0043,.74)]
    for j in range(r.randrange(3,6)):
        b=arc(branch,r.uniform(.095,.86))
        d=polar((j+1)*2.399+seed*.32,r.uniform(.13,.33),r.uniform(.086,.36))
        groups.append(([b,b+d*.33+polar(r.random()*tau,.038),b+d*.76+polar(r.random()*tau,.034),b+d],r.uniform(.0012,.003),r.uniform(.56,1.19)))
    for j,(pts,d,weight) in enumerate(groups):
        pv=curve(pts,2 if level<3 else 1)
        g.tube('twig_detail' if level==1 else 'twig',pv,[mix(d,.00085,i/(len(pv)-1)) for i in range(len(pv))],6 if level<3 else 3,caps=False)
        length=sum((a-b).length for a,b in zip(pts,pts[1:]))
        count=max(1,int(length*weight*r.uniform(12,21)*density*spec.mass))
        a=r.random()*tau
        for i in range(count):
            a+=r.uniform(1.8,2.85)
            at=arc(pv,clamp(.04+.96*(i+r.uniform(.48,1.09))/count))
            direction=polar(a,1,r.uniform(-.46,.69)).normalized()
            if season=='spring':
                if level>=3:far_bunch(g,r,at,direction,level,spec)
                else:umbel(g,r,at,direction,level,spec)
                if r.random()<.066:
                    leaf(g,at,direction*.058,.011,r,color=col('#babe64'),level=1)
            elif season in ['summer','autumn']:
                k=(seed*31+7)%11
                retained=3 if season=='summer' else [1,3,1,2,3,2,1,2,2,2,2][k]
                for li in range(retained):
                    if season=='summer':tint=col('528138').lerp(col('9aac44'),r.random()*.54)
                    else:
                        low,high=[('883921','cd6331'),('83502c','dfa940'),('a4431d','e57923'),('ab7a21','f6c74c'),('657429','bea040')][k%5]
                        tint=col(low).lerp(col(high),r.random())
                    vec=Q(Z,li*1.19)@direction*r.uniform(.057,.099)
                    leaf(g,at,vec,.022,r,tint)
            elif season=='winter' and r.random()<.12:g.ball('bud',at,.004,4,3)
    pad(g);return g
@lru_cache(maxsize=None)
def twigs(level=2,season='spring'):
    count={1:5,2:12,3:13,4:9}[level]
    return catalog(f'樱 · {season} · L{level} 花枝',[spray(3489+j*41,level,season,.7+.52*((j*37)%9)/8) for j in range(count)])
def scars(g,r,p,t,rad,num=25,dense=False):
    u,w,d=ortho(t)
    for j in range(num):
        a=r.random()*tau
        n=u*cos(a)+w*sin(a)
        width=rad*r.uniform(.05,.28)
        o=p+d*rad*r.uniform(-.72,.73)
        s=d.cross(n)
        c=o+n*(rad*r.uniform(.92,1.01))
        # Transverse splitting, healed cut and dark rim.
        if dense and j==0 and rad>.047:
            q=basis(n,r.random()*tau)
            size=rad*r.uniform(.26,.59)
            g.cylinder('sakura',c-n*size*.49,c+n*size*.36,size,14,size*.88)
            g.cylinder('#6c4d38',c+n*size*.35,c+n*size*.41,size*.79,18)
            for div in (.32,.54,.67):
                g.ring('#513626',c+n*size*.415,n,size*div,.0012,15,4)
            g.ring('twig',c+n*size*.405,n,size*.83,size*.072,16,5)
        else:
            a=width*.095
            g.ball(r.choice(['#785a49','#917466','#564036','#392e29','#69483e']),c,(width,a,a*.68),6,3,Matrix((s,d,n)).transposed().to_quaternion())
def crooked(r,p,d,l,segments=6,drift=0.,droop=.0):
    pts=[p.copy()]
    u,w,axis=ortho(d)
    t=axis.copy()
    j1=r.uniform(0,tau);j2=r.uniform(0,tau)
    for i in range(segments):
        f=(i+.5)/segments
        kick=polar(r.random()*tau,r.uniform(.08,.34),r.uniform(-.24,.24))
        t=(.29*t+.71*axis+u*(.24*sin(f*tau+j1))+w*(.24*sin(f*5.3+j2))+kick+Z*(drift*(f-.39)-droop*(f**1.5))).normalized()
        pts.append(pts[-1]+t*l*(r.uniform(.81,1.17)/segments))
    return pts
def trunk_surface(g,r,ps,r0,r1,lod=2,cut=False,wood='sakura'):
    k=len(ps)
    if lod<3 and r0>=.025:ps=curve(ps,3 if lod<2 else 2)
    sides=18 if r0>.095 else 12 if r0>.056 else 9 if r0>.024 else 6
    if lod>=3:sides=max(4,int(sides*.68))
    rd=[]
    for i,p in enumerate(ps):
        f=i/(len(ps)-1)
        rad=mix(r0,r1,f**.82)*r.uniform(.96,1.052)*(1.14 if i==0 else 1)
        rd.append(rad)
    g.tube(wood,ps,rd,sides,irregular=.128)
    if cut:
        n=(ps[-1]-ps[-2]).normalized()
        g.cylinder('#6d4633',ps[-1],ps[-1]+n*.005,r1*.86,10)
        g.ring('root',ps[-1],n,r1*.885,r1*.1,15,5)
    if lod<3 and r0>.062:
        rg=random.Random(k+round(r0*30000))
        for j in range(1,len(ps)-1,2 if lod>1 else 1):
            scars(g,rg,ps[j],ps[j+1]-ps[j-1],rd[j],9 if lod==2 else 25,j==3 and rg.random()<.49)
    if r0>.073 and lod<=2:
        # Moss grows on the upward face of branches and close to the root collar.
        rg=random.Random(round(r0*1e5))
        for i in range(1,len(ps)-1):
            if rg.random()<.64:continue
            tang=(ps[i+1]-ps[i-1]).normalized()
            n=(Z-tang*tang.z).normalized()
            if n.length<.9:n=X
            for j in range(rg.randint(4,12)):
                up=Q(tang,rg.uniform(-.79,.83))@n
                g.ball('moss',ps[i]+tang*rg.uniform(-.09,.09)+up*rd[i]*.94,(rd[i]*rg.uniform(.16,.51),rd[i]*rg.uniform(.32,.69),rd[i]*.135),7,4,basis(up))
def cherry_tree(seed=31,lod=2,season='spring',mass=1.,white=False,wind=True):
    """Mostly asymmetric. Local -Y is the road. Populations use branch and crown instancing separately."""
    r=random.Random(seed)
    tree=asset(f'樱 · {seed} / L{lod} {season}')
    old=r.uniform(.74,1.27)
    radius=r.uniform(.14,.212)*old
    h=r.uniform(1.22,2.32)
    lean=r.uniform(-.68,-.17)
    ps=[v(0,0,-.18),v(.028,-.03,.16),v(r.uniform(-.14,.14),-.10,h*.32),v(r.uniform(-.22,.22),lean*.54,h*.67),v(r.uniform(-.23,.21),lean,h)]
    g=Mesh();trunk_surface(g,r,ps,radius*1.32,radius*.68,lod)
    if lod<=2:
        r2=random.Random(seed*12+4)
        for i in range(270):
            f=r2.uniform(.025,.95);a=arc(ps,f);b=arc(ps,f+.042)
            scars(g,r2,a,b-a,mix(radius*1.34,radius*.70,f**.8),4,i%59==0)
    for j in range(8 if lod<3 else 4):
        d=polar(j*tau/8+r.uniform(-.38,.31))
        path=[ps[1]+Z*r.uniform(.034,.26),d*radius*1.49+Z*.10,d*radius*2.38+Z*.019,d*radius*r.uniform(3.8,5.8)-Z*.12]
        g.tube('sakura' if lod<4 else 'root',path,[radius*.72,radius*.54,radius*.37,.012],9,irregular=.18)
    near=Grove('近景 / 束生花簇',twigs(1,season),.062 if wind else 0,3.61) if lod==1 else None
    if white:
        parts=curve(ps,3)[:7]
        g.tube(('#d9d9cb',.83),parts,[radius*1.37,radius*1.34,radius*1.222,radius*1.23,radius*1.134,radius*1.12,radius*1.08],16,irregular=.112)
    def limbs(g,spr,r,ps,d,ln,rad,depth):
        branches=[r.randint(3,5),r.randint(2,4),r.randint(2,4)]
        for j in range(branches[depth]):
            f=(j+r.uniform(.52,1.04))/branches[depth]
            f=.21+f*.79
            base=arc(ps,clamp(f))
            theta=r.uniform(.48,1.68)
            if j%2:theta=-theta
            branch_dir=Q(Z,theta)@d
            branch_dir.z=branch_dir.z*.68+r.uniform(-.48,.64)
            if base.z<2.45:branch_dir.z=max(branch_dir.z,r.uniform(.04,.48))
            if base.z>5.4:branch_dir.z-=.31
            branch_dir.normalize()
            length=ln*r.uniform(.39,.78)
            size=rad*r.uniform(.27,.55)
            cut=r.random()<.049
            if cut:length*=.32
            cp=crooked(r,base,branch_dir,length,5 if depth==0 else 4,.53 if depth==0 else .14,r.uniform(.02,.55))
            if cp[-1].z<1.72 and cp[-1].y<-1.4:
                for jj,pp in enumerate(cp):pp.z+=(1.75-cp[-1].z)*jj/(len(cp)-1)
            trunk_surface(g,r,cp,size,size*(.72 if cut else .22),lod,cut,wood='sakura' if size>.018 and lod<4 else 'twig')
            if cut:continue
            if depth<2 and length>.47 and r.random()>.08:limbs(g,spr,r,cp,branch_dir,length*1.073,size,depth+1)
            n=int((2.45 if depth==0 else (4.0 if depth==1 else 5.56))*mass*r.uniform(.46,1.54))
            if lod>=4:n=max(1,int(n*.56))
            for k in range(n):
                u=clamp(.15+.85*(k+r.uniform(.26,1.12))/n)
                a=arc(cp,u)
                move=Q(Z,r.uniform(-1.12,1.12))@branch_dir+polar(r.uniform(0,tau),.57,r.uniform(-1.02,.76))
                if a.z<2.15:move.z=max(-.21,move.z)
                move.normalize()
                roll=r.random()*tau
                sc=r.uniform(.64,1.17)
                if lod>=4:sc*=1.23
                dest=near if near is not None and a.z<3.8 and a.y<-.85 else spr
                dest.add(a,basis(move,roll),sc,r.randrange(len(spr.library.objects)),a.y*.98+a.x*.83+r.uniform(-1.1,1.1))
    nlimbs=r.randint(6,9)
    shared=Grove('花冠 / '+str(seed),twigs(clamp(lod,2,4),season),.031 if wind and lod<4 else 0,2.77)
    for i in range(nlimbs):
        a=tau*(i+r.uniform(-.26,.35))/nlimbs
        b=arc(ps,r.uniform(.72,.998))
        up=r.uniform(.18,1.36)+(.05 if sin(a)<-.25 else .28)
        if i==nlimbs-1:up=2.16
        d=polar(a,1,up).normalized()
        d=(d-Y*.13).normalized()
        ln=r.uniform(1.74,2.94)*old**.37
        rad=radius*r.uniform(.39,.66)
        cp=crooked(r,b,d,ln,7,.48,.17)
        if cp[-1].z<2.51:
            dz=2.51-cp[-1].z
            for j,pt in enumerate(cp):pt.z+=dz*j/(len(cp)-1)
        fork=lod==1 and wind
        if fork:
            near=Grove('近景 / 束生花簇 '+str(i),twigs(1,season),.062,3.61)
            target=Mesh();spr=Grove('花枝 · '+str(i),shared.library,.048,2.61+.09*i)
        else:target=g;spr=shared
        trunk_surface(target,r,cp,rad,rad*.28,lod)
        limbs(target,spr,r,cp,d,ln,rad,0)
        if fork:
            parent=empty('风 · 骨干枝 '+str(i),tree,b)
            breeze(parent,.0045,.196,i*.76+seed, max(120,bpy.context.scene.frame_end))
            target.done('骨干枝 / 周皮',tree,-b,parent=parent)
            spr.done(tree,parent,-b)
            near.done(tree,parent,-b)
    g.done('树干 / 皮孔与根颈',tree)
    shared.done(tree)
    if near and not wind:near.done(tree)
    return tree
@lru_cache(maxsize=None)
def cherry(seed=31,lod=2,season='spring',mass=1.,white=False,wind=True):
    return cherry_tree(seed,lod,season,mass,white,wind)
def orchard_demo(args):
    s=bpy.context.scene;s.frame_start=1;s.frame_end=144
    cine.sky('spring',az=-24,fill=1.44,ex=.86)
    g=Mesh()
    g.box('grass',(0,0,-.22),(300,300,.4))
    g.box('road',(0,-7,-.17),(140,10,.34))
    g.box('granite',(0,6,6),(120,.5,14))
    for i in range(-20,20):
        for j in range(4):g.box('darkglass',(i*3.2,5.7,2.21+j*3.1),(1.5,.08,1.95))
    g.done('测试 / 建筑底色')
    for i,x in enumerate([-.2,6.4,-6.3,13.2,-13,19.3,-19,24,-24]):
        lod=1 if i==0 else 2 if i<=2 else 3 if i<=4 else 4
        tr=cherry(532+i*13,lod,mass=float(args[0]) if args else 1.)
        count=sum(o.get('count',0) for o in tr.objects)
        print(f'CHERRY {i} {count} L{lod}',flush=True)
        put(tr,f'樱 / {i}','研究 / 樱花大道',v(x,.1*sin(i*2),0),sin(i*4)*.48)
    cam=cine.camera('人眼高度',36,6)
    for f,p,t,lens in [(1,(-7.5,-10.6,1.6),(.1,0,3.15),33),(60,(-4,-3.4,1.6),(5,0,3.6),34),(120,(-.8,-4,1.63),(0,0,3.95),55)]:
        cine.aim(cam,p,t,f,lens=lens)
    s.frame_set(1);cine.set_quality(1920,24)
    save(DATA/'Avenue.blend')
    for f in [1,60,120]:cine.render(ROOT/'review'/f'tree_{f}.png',f,1440,24,False)
