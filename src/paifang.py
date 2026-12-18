"""Bayi Road's fourth Paifang. Local +Y leads into the campus, viewer right = +X.
Geometry in metres. The lettering is editable as twelve independent line outlines."""
from geo import *
import mats
from functools import lru_cache
cfg=json.loads((ROOT/'reference/geography/civic_cameras.json').read_text('utf8'))['gate']
pos=V(cfg['origin']);az=radians(cfg['orientation_deg']);A=rotz(az);IQ=A.inverted()
dims=cfg['params']
L=dims['inner'];B=dims['outer'];H=8.4;D=.3625;R=D/cos(pi/8.)
def point(x,y,z=0):return pos+A@v(x,y,z)
def local(x,y,z=0):return IQ@(v(x,y,z)-pos)
@lru_cache(None)
def white():
    m,n=mats.make('八一路 / 芝麻白·雨后','dbd7cb')
    p=n.coord('World')
    big=n.noise(n.scale(p,(5.,4.,.74)),.781,4,.72,.13)
    med=n.noise(p,13.,6,.66)
    fleck=n.noise(p,295.,3,.621)
    micro=n.noise(p,471.,2,.59)
    grey=n.ramp(n.add(fleck,n.mul(micro,.3)),.518,.673,.14,1.)
    base=n.mix('c9c3b6','ecebe4',n.ramp(n.add(n.mul(med,.38),big),.318,1.02))
    colour=n.tint(base,n.mix('686760','ffffff',grey))
    feet=n.ramp(n.add(n.split(p)[2],n.mul(med,-.37)),pos.z-.188,pos.z+.29,1.,0.,'SMOOTHSTEP')
    damp=n.mul(feet,n.ramp(big,.27,.729,.257,.83))
    cl=n.tint(colour,'766854',damp)
    normal=n.bump(micro,.00022,.41,n.bump(fleck,.001,.38,n.bump(med,.00167,.3)))
    rough=n.ramp(n.add(med,n.mul(damp,-.392)),.09,.798,.376,.769)
    n.output(n.pbr(cl,rough,0,normal))
    return m
@lru_cache(None)
def glaze():
    m,n=mats.make('八一路 / 孔雀釉·滴水','2e897b')
    p=n.coord('World');cloud=n.noise(p,4.15,5,.56)
    small=n.noise(p,145.,3,.58)
    col=n.mix('0b5659','33a699',n.ramp(cloud,.29,.756))
    n.output(n.pbr(col,n.ramp(small,.25,.72,.103,.32),.025,n.bump(small,.00048,.38),**{'Coat Weight':.49,'Coat Roughness':.116}))
    return m
def drum(m,lod):
    """One of eight stone braces, with lotus boss visible on both flanks."""
    g=Mesh()
    path=[(.306,1.521),(.383,1.594),(.449,1.601),(.508,1.574),(.548,1.532),(.568,1.474),(.591,1.374),
           (.643,1.285),(.748,1.159),(.892,1.052),(1.011,1.029),(1.128,.964),(1.212,.883),(1.281,.753),
           (1.309,.614),(1.303,.529),(1.289,.467),(1.348,.432),(1.419,.388),(1.482,.326),(1.535,.236),(1.642,.201),
           (1.694,.156),(1.732,.103),(1.75,.058)]
    section=[(.304,-.023)]+[(y,z-.033) for y,z in path]+[(1.75,-.023)]
    g.extrude(m,[(-.153,-y,z) for y,z in section],X*.306)
    line=curve([(0,-y,z-.033) for y,z in path],2)
    for s in (-1,1):
        g.tube(m,[p+X*(.139*s) for p in line],.0195,7)
        ctrl=v(s*.153,-.878,.64)
        g.lathe(m,ctrl,[(.421,-.009),(.417,.008),(.412,.014),(.397,.018),(.384,.011),(.368,.014),(.358,.01),(.332,.004)],42,basis(s*X))
        if lod>2:continue
        g.ring(m,ctrl+X*(.016*s),X,.327,.008,44)
        g.ring(m,ctrl+X*(.039*s),X,.117,.013,28)
        g.ball(m,ctrl+X*(.019*s),(.052,.083,.083),15,7)
        for n in range(8):
            alpha=tau*n/8
            def fl(u,z,t):return ctrl+X*(t*s)+Q(X,alpha)@v(0,u,z)
            a=[(0,.119),(-.059,.172),(-.069,.223),(-.04,.267),(0,.311),(.04,.267),(.069,.223),(.059,.172),(0,.119)]
            g.tube(m,curve([fl(u,z,.02) for u,z in a],2),.0127,6)
            g.tube(m,[fl(0,.119,.02),fl(.005,.202,.023),fl(0,.263,.014)],[.016,.029,.013],7)
            g.ball(m,fl(.092,.233,.016),(.016,.016,.019),7,4)
    return g
def shaft(where,h,lod):
    group=asset('门柱 / '+('边' if h<8.4 else '中'))
    m=white();g=Mesh();q=rotz(pi/8.)
    z=h-1.107
    r=min(.357,R-.011)
    # Hollow octagon with a sealed crown, stone return and buried plinth.
    g.grid(m,[[polar(k*pi/4+pi/8,rad,z0) for k in range(8)] for rad,z0 in [
        (.275,-.044),(R,-.044),(R,z-.032),(R-.002,z-.012),(R-.017,z+.013),(.275,z+.013),(.275,-.044)]],True,False)
    g.done('空心八棱柱 · 对边 725 mm',group,edge=.0042)
    c=Mesh()
    c.lathe(m,v(0,0,z),[(r+.009,-.01),(r+.002,.029),(r,1.07),(r-.009,1.091),(r-.036,1.107)],40)
    for t in (.035,.554,1.074):c.ring(m,v(0,0,z+t),Z,r-.003,.009,46,6)
    if lod<=2:
        for i in range(16):
            head=i*pi/8.
            for j in range(2):
                def pt(t,height,d=.011):return polar(head+t/r,r+d,z+j*.519+height+.021)
                shape=[(0,.484),(-.028,.48),(-.05,.46),(-.055,.423),(-.04,.397),(-.039,.347),(-.022,.277),(-.011,.225),
                       (-.019,.165),(-.042,.102),(-.036,.061),(0,.034),(.036,.061),(.042,.102),(.023,.168),(.028,.228),(.04,.286),
                       (.051,.338),(.057,.411),(.048,.456),(0,.484)]
                c.tube(m,curve([pt(t,y) for t,y in shape],2),.011,6)
                c.tube(m,curve([pt(t,y,.015) for t,y in [(0,.452),(-.02,.429),(-.001,.404),(.021,.414),(.024,.448)]],3),.0089,6)
                c.tube(m,curve([pt(t,y) for t,y in [(-.044,.359),(.019,.347),(.036,.304),(.012,.246),(-.005,.214),(-.012,.158),(.012,.094)]],2),.012,6)
                c.ball(m,pt(0,.074),(.016,.015,.021),7,4)
    c.done('双层如意云纹 · 三道箍',group)
    d=drum(m,lod)
    body=d.mesh('抱鼓石 / 宝相花')
    for a in [0,pi]:bevel(put(body,'抱鼓石',group,rot=a),.003,2,.624)
    return group
def awning(length,n,lod):
    """Half roof · interlaced caps and concave pan tiles. Wall occupies y=0 -> -.18."""
    g=Mesh();m=glaze();stone=white();u=length*.5
    g.box(stone,(0,-.495,-.11),(length+.123,.731,.066))
    g.extrude(stone,[(-u-.069,-y,t) for y,t in [(.128,-.123),(.881,-.096),(.815,.006),(.174,.289)]],X*(length+.138))
    g.box(stone,(0,-.445,-.155),(length+.055,.558,.067))
    g.box(stone,(0,-.331,-.209),(length-.039,.338,.055))
    g.box(stone,(0,-.235,-.259),(length-.21,.173,.05))
    width=length/n;count=4 if lod<3 else 2
    for i in range(n):
        x=-u+width*(i+.5);P=v(x,0,0)
        g.box(stone,(x,-.584,-.156),(.136,.57,.082),Q(X,.026))
        for j in range(count):
            y=-.94+j*.77/count;z=(y+.94)*.569
            q=v(x,y,z)
            g.cylinder(m,q,q+v(0,.775/count+.019,.441/count+.012),.101,15,.092)
            if j>0:g.ring(m,q,Y+Z*.564,.095,.007,16,4)
            if i+1<n:
                w=width*.5
                rows=[[q+v(w+w*t/5,f,(t/5)**2*.064-.054+f*.569) for t in range(-5,6)]
                      for f in [0,.77/count+.011]]
                g.grid(m,rows)
                g.tube(m,rows[0],.013,5)
        face=v(x,-.952,0)
        g.lathe(m,face,[(.101,-.043),(.104,-.013),(.101,.003),(.094,.01),(.082,.008),(.076,.002)],21,Q(X,pi/2))
        if lod<3:
            g.ring(m,face+v(0,-.006,0),Y,.061,.0063,21,5)
            for j in range(6):
                a=tau*j/6;dv=v(cos(a),0,sin(a))
                g.ball(m,face+dv*.036-Y*.006,(.021,.009,.011),7,4,Q(Y,-a))
            g.ball(m,face-Y*.018,.014,9,5)
        if i+1<n:
            # Downturned pan end and pointed drip.
            g.extrude(m,[face+v(width*.5+s,.025,z) for s,z in [(-.142,.001),(-.103,-.061),(-.044,-.102),(0,-.143),(.044,-.102),(.103,-.061),(.142,.001),(.084,-.014),(0,-.04),(-.084,-.014)]],Y*.069)
    for side in (-1,1):
        xc=side*(u-width*.5)
        for j in range(count):
            y=-.94+j*.77/count;z=(y+.94)*.569
            edge=[v(xc+side*(t/5)*width*.5,y,z+(1-t/5)**2*.065-.054) for t in range(6)]
            if side<0:edge.reverse()
            g.grid(m,[edge,[t+v(0,.79/count,.444/count) for t in edge]])
            g.tube(m,edge,.0147,6)
            rim=edge[0 if side<0 else -1];g.cylinder(m,rim,rim+v(0,.78/count,.446/count),.016,8)
    return g
def lettering(where):
    paths=json.loads((ROOT/'reference/architecture/lettering.json').read_text('utf8'))
    for back,words in enumerate(('學大漢武立國','醫農工理灋文')):
        yaw=pi if back else 0.
        q=rotz(yaw)@Q(X,pi/2)
        material=mats.get(('0c241b' if back else '142430',.738,.316))
        for i,char in enumerate(words):
            cu=bpy.data.curves.new('榜书 / '+char,'CURVE');cu.dimensions='2D';cu.fill_mode='BOTH'
            cu.resolution_u=1;cu.extrude=.0032;cu.bevel_depth=.001;cu.bevel_resolution=1
            for group in paths[char]:
                for contour in group:
                    if len(contour)<3:continue
                    sp=cu.splines.new('POLY')
                    sp.points.add(len(contour)-1);sp.use_cyclic_u=True
                    for p,(u,t) in zip(sp.points,contour):p.co=(u,t,0,1)
            cu.materials.append(material)
            at=rotz(yaw)@v((i-2.5)*dims['pitch'],-dims['y']-.019,dims['title']-.091*back)
            obj=put(cu,('反·' if back else '正·')+char,where,at,q)
            obj['inscription']='文法理工農醫' if back else '國立武漢大學'
            obj['source']='src/gate_script.py'
def architecture(where,lod=1):
    m=white();g=Mesh()
    left=shaft(where,H,lod);outer=shaft(where,dims['lateral'],lod)
    for x in (-B,-L,L,B):
        put(outer if abs(x)==B else left,'柱 · %+.3f'%x,where,(x,0,0))
    centre=awning((L-.193)*2,24,lod).mesh('明间 / 碧瓦 · 廿四列')
    side=awning(B-L-.392,9,lod).mesh('次间 / 碧瓦 · 九列')
    for b,lo,hi in [(False,-L,L),(True,-B,-L),(True,L,B)]:
        off=dims['offset']*b;u=dims['top']-off;t=dims['bottom']-off
        cx=(lo+hi)*.5;w=hi-lo-D*2+.056;d=dims['y']
        # Narrow reveals around the flush panel and restrained joints in the upper stonework.
        g.box(m,(cx,0,(t+u)*.5),(w,2*d-.029,u-t-.012))
        g.box(m,(cx,0,t+.036),(w-.027,2*d+.025,.059))
        g.box(m,(cx,0,t+.088),(w-.018,2*d-.002,.052))
        z=dims['eave']-off+.028
        n=1 if b else 3
        for j in range(n):g.box(m,(cx+(j-(n-1)*.5)*w/n,0,(u+z+.22)*.5),(w/n-.005,2*d,u-z-.22))
        for k in [-1,1]:
            g.box(m,(cx,k*(d-.004),(t+z+.073)*.5),(w-.068,.036,z-t-.126))
            if not b:
                for side0 in (-1,1):
                    x=cx+side0*(w*.5-.105)
                    g.box(m,(x,k*(d+.012),(t+z-.161)*.5),(.013,.007,z-t-.454))
                g.box(m,(cx,k*(d+.012),z-.308),(w-.21,.008,.013))
            put(side if b else centre,'三间 / 反檐' if k>0 else '三间 / 前檐',where,(cx,0,z),0 if k<0 else pi)
    g.done('四柱三间 / 芝麻白横楣',where,edge=.0045)
    if lod<=2:lettering(where)
def build(where,lod=1):
    group=asset('武汉大学 / 八一路牌坊')
    architecture(group,lod)
    obj=put(group,'八一路 / 国立武汉大学',where,pos,az)
    obj['scale_m']=[14.7,3.5,8.4];obj['date']=2013;obj['landmark']='w1389860246'
    return obj
