"""Flowering, rain, dry leaves and accumulated snow, modelled in the same metre coordinates."""
from geo import *
import sakura,garden,weather,students,kit,actors,dorm,avenue,cine,mats
from dataclasses import replace
def entering(where,cast,x,y,phase,period,descend=False,gesture='',mod=None,look=0.,pack=True):
    path=actors.stair_path(42.,3.,True) if descend else actors.stair_path(3.,42.)
    path.pin=True;path.midshift=True
    i=min(range(len(path.path)),key=lambda j:abs(abs(path.target(j)[0])-y))
    a=actors.Player(cast,where,(x,0,0),0 if descend else pi,1)
    kit.style(a,pack)
    if gesture in ('book','carry'):students.books(a,1 if gesture=='carry' else 2)
    if gesture=='umbrella':open_rain(a,where)
    a.animate('stairs',period=period,phase=i+phase,path=path,rate=1,gesture=gesture,custom=mod,look=look)
    return a
def open_rain(a,where):
    import umbrella
    silk=mats.plain('雨天 / 松绿伞面','559988',.252,.081,**{'Coat Weight':.52})
    white=mats.plain('雨天 / 灰色滚边','c3d2d9',.367)
    g=umbrella.canopy(3,silk,white,'raindrop')
    rise=.059
    g.verts=[V(p)+Z*rise for p in g.verts]
    g.cylinder('steel',Z*(-.111),Z*(.746+rise),.0078,16)
    g.cylinder('walnut',Z*(-.123),Z*(.074),.0178,12)
    g.ball('walnut',-Z*.12,.0183,8,4)
    g.cylinder('iron',Z*(.704+rise),Z*(.751+rise),.013,12)
    shaft=g.done('夏 / 伞骨与湿绸',where)
    def follow(f,t,h,p,q,sl):
        wrist=sl['palm.L'][0];fingers=sl['digits.L'][0]
        return mix(wrist,fingers,1.062)+v(.0,.009,.02),Q(Y,.061+.032*sin(h*pi+.23))@Q(X,-.058+.028*cos(h*pi))
    a.attach('palm.L',shaft,motion=follow)
def cast(where,c):
    n=c.number
    if n==47:
        entering(where,0,.631,10.91,.679,14.78,look=(.038,.126))
        entering(where,1,-.615,9.32,.124,15.06,look=(-.188,.161))
    if n==48:
        a=replace(actors.CAST[5],uniform='female_casualsuit01',jacket='ebdbce',bottom='484d75',pack='b9c8ab')
        entering(where,a,-.559,8.21,.83,13.465,gesture='umbrella',look=(.065,.23))
        entering(where,4,.713,17.52,.741,12.569,True,look=(.098,.31),pack=False)
    if n==49:
        entering(where,7,-.394,14.52,.43,14.341,True,look=(-.18,.322))
        entering(where,12,.556,13.821,.592,13.41,True,look=(.22,.186))
        entering(where,3,1.128,21.891,.225,14.874,False,look=(.226,.142))
    if n==50:
        a=replace(actors.CAST[9],jacket='963229',bottom='252a38',pack='6c4b3a')
        entering(where,a,-.433,12.41,.225,16.437,look=(.291,.08))
    if n==51:
        # Two returning students emerge a few steps above where we last met them.
        entering(where,0,.644,15.33,.357,14.766,look=(.049,.142))
        entering(where,1,-.598,14.177,.967,14.919,look=(-.181,.121))
def seasons_edge(where,season):
    for j,(kind,x,y,size,seed) in enumerate([('maple',8.124,7.833,.835,132),('osmanthus',-7.114,6.547,.638,154),
                                          ('maple',-10.237,4.434,.847,23),('osmanthus',6.483,4.424,.484,154)]):
        if 6.14<y<9.14:y=9.689
        put(garden.tree(kind,seed,2,season,True),garden.NAMES[kind]+' / 物候',where,(x,y,avenue.avenue_grade(x,y)-.041),rotz(.854*j+.331),size)
    # A yellow winter blossom in the bed next to the eastern low wall.
    winter_bough(where,season)
def spring(where,c):
    weather.stair_petals(where,938+c.number)
    r=random.Random(6744+c.number)
    for j in range(106 if c.number==51 else 54):
        height=r.uniform(1.13,9.749);y=r.uniform(3.531,13.557)
        k=r.randrange(1,49)
        weather.drifting(where,(r.uniform(-5.442,4.796),y,height),k,144*j+74+c.number,avenue.avenue_grade,(.656,.104),r.uniform(.443,.755),r.uniform(.883,1.266))
    if c.number==51:
        for j in range(6):
            y=1.471+j*.741
            weather.drifting(where,(-1.263+j*.612,y,2.633+.31*j),16+(j*13)%25,723+j,avenue.avenue_grade,(1.173,.138),.622,1.273,lod=0)
def summer(where):
    # Rigid droplets advected at around 8.5 m/s, with true shutter integration.
    weather.film_rain(where,(0,4.18,5.144),16,15,n=18744,seed=47,wind=v(.878,.062,-8.861),glint=.746,length=.003868,diameter=.871)
    weather.film_rain(where,(0,7.814,5.601),7,12,n=1443,seed=72,wind=v(.484,-.071,-7.994),glint=.929,length=.00565,diameter=.926)
    bpy.context.scene.render.motion_blur_shutter=.264
    for k in ('step','wetstone','road','dampbase','granite','limestone','base_stone'):
        if k not in mats.CACHE:continue
        mat=mats.get(k)
        node=next((x for x in mat.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
        if node is None:continue
        for key,factor in [('Roughness',.731),('Base Color',.637 if k in ('step','wetstone','road') else .783)]:
            sock=node.inputs[key]
            if not sock.links:continue
            tree=mat.node_tree;link0=sock.links[0].from_socket
            node1=tree.nodes.new('ShaderNodeVectorMath' if key=='Base Color' else 'ShaderNodeMath')
            node1.operation='MULTIPLY'
            node1.inputs[1].default_value=(factor,)*3 if key=='Base Color' else factor
            node1.location=node.location+V((-267,-364 if key=='Base Color' else -526))
            tree.links.new(link0,node1.inputs[0]);tree.links.new(node1.outputs[0],sock)
    r=random.Random(5366)
    for i in range(13):
        g=Mesh()
        for j in range(7):
            x=r.uniform(-2.677,2.686);y=r.choice([r.uniform(3.682,4.404),r.uniform(5.487,7.161),r.uniform(7.711,9.111)])
            p=v(x,y,dorm.grade(y,True)+.003)
            t=r.random()*tau
            for k in range(3):
                d=polar(t+k*2.2,r.uniform(.01,.036),r.uniform(.004,.054))
                g.cylinder(('light','e0f4fe',.984),p+d*.641,p+d,r.uniform(.00073,.00177),4)
        ob=g.done('夏 / 阶面溅水',where)
        for f in range(-6,56):
            d=(f-i*3)%9
            channel(ob,'location',f,(0,.011*d,.011*d-.0026*d*d if d<4 else -.145))
            channel(ob,'hide_render',f,d>=4)
def autumn(where):
    ob=cine.light('秋 / 阶前天光','AREA',(-1.181,4.59,8.078),'ffe6ce',617,(6.069,6.371),look=(0,12.351,3.199))
    ob.visible_glossy=False
    cine.light('秋 / 日光回照','AREA',(1.518,10.722,1.86),'ffd496',98.,3.614,look=(.016,14.002,5.133)).visible_glossy=False
    r=random.Random(6282)
    from garden import palette,tint,blade
    leaves=[]
    for j in range(12):
        g=Mesh()
        kind='maple' if j%3 else 'ginkgo'
        blade(g,r,v(),X*r.uniform(.072,.109),.041,tint(r,palette(kind,'autumn')),kind,1,.019 if j%2 else -.171)
        g.cylinder('twig',v(-.022,0,0),v(.016,0,.001),.000731,4)
        sakura.pad(g)
        leaves.append(g.mesh('秋 / '+garden.NAMES[kind]+str(j)))
    g=Mesh()
    for j in range(476):
        y=r.uniform(3.224,11.985)
        width=r.uniform(1.511,2.65)
        x=width*(1.-r.random()**3.762)*r.choice([-1,1])
        p=v(x,y,dorm.grade(y,True)+.0043)
        kind=r.choice(['ginkgo','maple','ginkgo'])
        a=r.random()*tau
        ln=r.uniform(.05,.104)
        blade(g,r,p,polar(a,ln,.003),.457*ln,tint(r,palette(kind,'autumn')),kind,2,.025)
    sakura.pad(g);g.done('秋 / 堆到阶边的落叶',where)
    for i in range(32):
        p=v(r.uniform(-6.077,5.113),r.uniform(2.236,11.796),r.uniform(1.373,7.247))
        ob=put(r.choice(leaves),'秋 / 卷起',where)
        seed=r.random()*tau;shift=r.uniform(.65,1.613)
        for f in range(-4,56,2):
            t=(f-21)/24.;h=t*4.675+seed
            q=p+v((.371*sin(h)+.67*t)*shift,.21*cos(h*1.114),-1.064*t+.136*sin(h*.82))
            zz=avenue.avenue_grade(q.x,q.y)
            if q.z<zz+.052:q.z=zz+.04
            channel(ob,'location',f,q)
            channel(ob,'rotation_euler',f,(.466*sin(h*1.28),.75*sin(h*1.71),t*3.268+seed))
        linear(ob)

def winter_bough(where,season):
    r=random.Random(627)
    g=Mesh()
    flower=Mesh()
    p0=v(4.719,4.615,avenue.bed(4.719,4.615))
    for i in range(11):
        n=polar(i*2.399,r.uniform(.124,.887),r.uniform(1.244,2.375))
        pts=sakura.crooked(r,p0,n.normalized(),n.length,7,.332,.216)
        g.tube('twig',pts,np.linspace(.019,.004,len(pts)),7)
        for j in range(7):
            p=arc(pts,r.uniform(.173,.946))
            d=polar(r.random()*tau,r.uniform(.076,.396),r.uniform(.073,.424))
            q=sakura.crooked(r,p,d.normalized(),d.length,4,.141,.107)
            g.tube('twig',q,[.0062,.0044,.0032,.0023,.0017],6)
            for k in range(r.randrange(4,10)):
                t=arc(q,(k+1)/10)
                az=k*2.41+j
                if season=='winter':
                    b=t+polar(az,.013,-.009)
                    g.ball('#906133',b,.0054,6,4)
                    if k%5:
                        for u in range(9):
                            n0=polar(u*2.4,.0127 if u<6 else .0071,-.006-u*.0009)
                            g.ball(r.choice(['#ffcb37','#f4bb18','#ffe396','#ffdc6a']),b+n0*.74,(.0049,.003,.0095),5,4,basis(n0))
                    else:g.ball('#edc254',b-Z*.004,.0078,7,4)
                elif season!='spring' or k%3==0:
                    d=polar(az,r.uniform(.044,.088),r.uniform(-.041,.044))
                    if season=='spring':d*=.623
                    garden.blade(flower,r,t,d,d.length*.212,garden.tint(r,['44582a','628530','78943b'] if season!='autumn' else ['b3681d','cca339','9f973e']),'osmanthus',1)
    if season=='winter':
        # Longer stems on the sunward side. Individual yellow tepals around a russet centre.
        winter_spray(g,p0)
    g.done('腊梅 / 冬枝与金瓣',where)
    if flower.verts:sakura.pad(flower);flower.done('腊梅 / 新叶',where)

def winter(where):
    # Snow stays on horizontal surfaces. The sheltered run and the worn foot track remain dark.
    for key in ('tile','tilelight','tiledark','base_stone','granite','limestone','step','wetstone','road','dampbase','twig','leaf','grassblade','loam','grass','sakura','camphor','plane','cement'):
        if key not in mats.CACHE:continue
        m=mats.get(key)
        out=next((o for o in m.node_tree.nodes if o.type=='OUTPUT_MATERIAL'),None)
        if out is None or not out.inputs['Surface'].links:continue
        original=out.inputs['Surface'].links[0].from_socket
        # Append to the scan; do not discard the material's existing nodes.
        n=object.__new__(mats.Nodes)
        n.tree=m.node_tree;n.nodes=m.node_tree.nodes;n.links=m.node_tree.links;n.pos=None;n.b=None
        co=n.coord('World');x,y,z=n.split(co)
        geo=n.n('NewGeometry');nz=n.split(geo.outputs['Normal'])[2]
        grain=n.noise(co,93,2,.566);b=n.bump(grain,.00082,.447)
        speck=n.noise(co,2.27,5,.642,.233)
        coarser=n.noise(co,.397,3,.61,.397)
        snow=n.mix('c6d4e4','fdfcfc',n.ramp(speck,.184,.765))
        fresh=n.pbr(snow,.863,0,b,**{'Sheen Weight':.096})
        f=n.mul(n.ramp(nz,.245 if key in ('leaf','twig','sakura') else .44,.805),n.ramp(n.add(speck,n.mul(.412,coarser)),.423,.746,.016,.96,'SMOOTHSTEP'))
        fall=n.math('MAXIMUM',n.ramp(y,11.443,13.122,1,0),n.ramp(y,21.711,22.47))
        if key not in ('tile','tilelight','tiledark'):f=n.mul(f,fall)
        if key in ('step','wetstone'):
            track=n.math('ABSOLUTE',n.add(x,n.mul(.78,n.math('SUBTRACT',coarser,.5))))
            f=n.mul(f,n.ramp(n.add(track,n.mul(speck,.526)),.872,2.03,.158,1.))
        if key in ('road','grass','grassblade','leaf'):f=n.mul(f,.73)
        if key in ('tile','tilelight','tiledark'):f=n.mul(f,.717)
        n.wire(n.blend(original,fresh,f),out.inputs['Surface']);n.layout(out)
    g=Mesh();r=random.Random(832251)
    for cy,z,d in dorm.tread_data():
        if cy>12:break
        for s in (-1,1):
            for j in range(8):
                p=v(s*(2.132+r.uniform(-.034,.534)),cy+r.uniform(-.083,.078),z-.006)
                g.ball(('#edf1f8',.831),p,(r.uniform(.043,.177),r.uniform(.06,.129),r.uniform(.011,.043)),7,4)
    for x in (-8.77,8.77):
        for z in (4.43,7.5,10.58,13.96):
            for k in range(16):
                g.ball(('#e7ebee',.764),(x-.743+.098*k,12.033,z-.89),(.119,.057,.034+r.uniform(-.013,.027)),6,4)
    g.done('冬 / 窗台和阶边留雪',where)
    weather.film_rain(where,(0,5.158,6.65),15,16,3713,seed=267,snow=True)
    # A separate small flurry outside the upper passage.
    weather.film_rain(where,(0,27.773,10.79),10,10,743,seed=764,snow=True)
    bpy.context.scene.render.motion_blur_shutter=.389

def winter_spray(g,p):
    r=random.Random(1697)
    snow=('#d6dce7',.849)
    for i in range(5):
        v0=v(-.061-r.random()*.97,r.uniform(-.583,.593),r.uniform(2.31,3.427))
        stems=sakura.crooked(r,p,v0.normalized(),v0.length,9,.126,.147)
        g.tube('twig',stems,[mix(.021,.0031,j/9) for j in range(10)],7)
        for j in range(8):
            start=arc(stems,.434+.547*(j+r.random()*.73)/8)
            d=polar(r.uniform(0,tau),r.uniform(.197,.841),r.uniform(.251,.747))
            shoot=sakura.crooked(r,start,d.normalized(),d.length,6,.116,.142)
            g.tube('twig',shoot,np.linspace(.007782,.00112,7),6)
            if j%2:g.tube(snow,[t+Z*.007 for t in shoot[:5]],[.005,.0054,.005,.0039,.0021],5)
            for k in range(r.randint(8,18)):
                at=arc(shoot,r.uniform(.154,.994))
                axis=polar(k*2.419,1.,r.uniform(-1.21,.224)).normalized()
                pt=at+axis*.0097
                g.cylinder('#c89338',at,pt,.00261,6)
                if r.random()<.23:
                    g.ball('#f2be2a',pt,(.0066,.0067,.0087),6,5,basis(axis))
                    continue
                g.ball('#a94d19',pt+axis*.004,.0066,6,3)
                for u in range(12):
                    radius=r.uniform(.0088,.015)
                    n=basis(axis)@polar(u*2.412,radius,.0044+.00097*u)
                    tone=r.choice(['#ffba1c','#fed348','#ffdf59','#f4cb38','#ffe665']) if u<9 else '#cc6814'
                    g.ball(tone,pt+n*.774,(.00593,.00341,.010261),5,4,basis(n))
