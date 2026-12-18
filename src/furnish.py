"""Small things in use. All dimensions in metres, local Z up. No photo cards."""
from geo import *
from functools import lru_cache
import mats,kit,ornament
@lru_cache(maxsize=32)
def ceramic(c):
    m,n=mats.make('釉面 / '+c,c)
    grain=n.noise(n.coord(),391,3,.65)
    tone=n.noise(n.coord(),24.85,4.8,.61)
    speck=n.ramp(grain,.692,.799,0.,1.,'SMOOTHSTEP')
    col=n.tint(c,n.mix((.71,.76,.74),(1.31,1.24,1.13),tone))
    col=n.tint(col,(.142,.177,.15),speck)
    n.output(n.pbr(col,.316,nrm=n.bump(grain,.000112,.481),**{'Coat Weight':.57,'Coat Roughness':.167}))
    return m
def vessel(g,p,c='ede1c6',rad=.041,h=.093,handle=True,tea=True):
    p=V(p)
    cm=ceramic(c)
    g.lathe(cm,p,[(r*rad,z*h+.00037) for r,z in [(.68,.0),(.807,.0),(.829,.039),(.92,.068),(.968,.106),(.991,.162),
        (1,.973),(.99,.995),(.941,1.00),(.912,.986),(.902,.153),(.86,.104),(.21,.091),(.013,.091)]],58)
    if handle:
        pts=[p+v(rad*b,0,h*a) for a,b in [(.86,.943),(.871,1.22),(.813,1.489),(.65,1.649),(.477,1.64),(.331,1.5),(.223,1.233),(.182,.971)]]
        g.tube(cm,curve(pts,4),.143*rad,13)
    if tea:
        g.lathe(('482f19',.099),p,[(rad*.901,h*.771),(rad*.887,h*.758),(rad*.76,h*.756),(rad*.011,h*.756)],54)
    return g
@lru_cache(maxsize=16)
def pothos_leaf(index,speck=True):
    rng=random.Random(index*46+902);colour=['54782c','4a732d','365924','759830','457539','5d8a38'][index%6]
    m,n=mats.make('绿萝 / '+str(index),colour)
    p=n.coord();grain=n.noise(p,273.,3.34,.659,.402)
    patch=n.noise(p,39,4,.6,.891)
    col=n.tint(colour,n.mix((.544,.491,.418),(1.129,1.243,1.277),grain))
    if speck:col=n.mix(col,'b9c565',n.ramp(n.add(patch,n.mul(grain,.16)),.693,.787,.003,.714,'SMOOTHSTEP'))
    n.output(n.thin(col,.377,.387,nrm=n.bump(grain,.000197,.36),**{'Coat Weight':.098,'Coat Roughness':.277}))
    g=Mesh()
    w=rng.uniform(.041,.056);ll=rng.uniform(.089,.116)
    bend=rng.uniform(.034,.067)
    def leaf(u,t):
        heart=-.249*abs(t)**1.36*max(0,sin(pi*max(0,1-u/.436)))**.744+.041*sin(u*10.619)*abs(t)
        b=max(.00001,sin((.001+.998*u)*pi))**.665*(1-u*.637)*(1+.036*sin(9.84*u+t*.876))
        side=w*t*b
        return v(u*ll+heart*ll,side+.006*sin(u*3.75),.139*ll*sin(u*3.66)-bend*u*u+.011*abs(t)*b+.0031*sin(u*12.37+t)*t*t)
    g.grid(m,[[leaf(u,t) for t in np.linspace(-1,1,21)] for u in np.linspace(0,.997,35)],False,True,True)
    g.tube('#8ea45c',[leaf(u,0.)+Z*.000062 for u in np.linspace(0,.982,19)],np.linspace(.000721,.00011,19).tolist(),6)
    g.tube('#6c9835',[v(-.003,0,-.002),leaf(0,0)],.0012,7)
    for s in [-1,1]:
        for j in range(7):
            u=.047+j*.106+rng.uniform(-.021,.022)
            g.tube('#7d9c4e',[leaf(u+t*.172+.033*t*t,s*t) for t in np.linspace(0,.914,10)],np.linspace(.000193,.00002,10).tolist(),4)
    return g.mesh('叶脉 / 绿萝')
def pothos(where,p,seed=30,scale=1.,colour='c4885d',spill=1.,dew=True,ledge=None,desk_delta=None):
    r=random.Random(seed);w=Mesh();pot=ceramic(colour)
    pivot=empty('绿萝 / 红陶窗台',where,p,scale=scale)
    w.lathe(pot,(0,0,0),[(.071,0),(.077,.003),(.091,.014),(.092,.025),(.089,.028),(.084,.027),(.081,.021),(.076,.008),(.046,.008)],53)
    w.lathe(pot,(0,0,.009),[(.055,0),(.059,.003),(.067,.027),(.076,.105),(.081,.108),(.082,.127),(.079,.131),(.073,.131),(.071,.124),(.067,.095),(.041,.03)],53)
    w.ball('loam',(0,0,.108),(.073,.072,.016),30,9)
    for j in range(91):
        at=polar(r.uniform(0,tau),.069*sqrt(r.random()),.121)
        w.ball(r.choice(['#654a35','#452b22','#352c27','#8e7f6a','#3f301b']),at,r.uniform(.0014,.0048),7,4)
    w.done('陶盆 / 湿土',where,parent=pivot)
    stalk=empty('窗下 / 极轻的叶摆',where,(0,0,.108),parent=pivot)
    pivot=empty('绿萝 / 风',where,(0,0,-.108),parent=stalk)
    from scatter import breeze
    breeze(stalk,.036,.19,.758+seed*.013,bpy.context.scene.frame_end)
    stems=Mesh();drops=Mesh()
    def constraint(pt):
        if ledge is None:return pt
        along=pt.y*scale+ledge
        relief=-.026*smooth((along-.541)/.042) if desk_delta is None else desk_delta*smooth((along-.483)/.076)
        bound=(-.00145+relief)/scale+.0038+.049*math.hypot(pt.x,pt.y)
        if pt.z>bound+.025:return pt
        out=pt.copy()
        out.z=bound+.025*clamp((pt.z-bound+.025)/.05)**2
        return out
    def one(pt,yaw,pitch,k,roll=0):
        rot=rotz(yaw)@Q(Y,pitch)@Q(X,roll)
        ob=put(pothos_leaf(r.randrange(6),bool(r.randrange(3))),'卵心形叶',where,pt,rot,k,pivot)
        if ledge is not None and pt.z<.144:
            co=[pt+rot@(p.co*k) for p in ob.data.vertices]
            if any((constraint(pos)-pos).length>1.e-7 for pos in co):
                ob.data=ob.data.copy();ob.data.name='贴着窗台的叶脉'
                ir=rot.inverted()
                for vertex,pos in zip(ob.data.vertices,co):vertex.co=(ir@(constraint(pos)-pt))/k
        if dew and r.random()<.6:
            coords=ob.data.vertices
            for u in range(r.randrange(2,10)):
                p=coords[r.randint(5,22)*21+r.randint(5,15)].co
                dr=r.uniform(.00071,.00273)
                drops.ball('raindrop',pt+rot@(p*k+Z*(dr*.471)),(dr,dr,.675*dr),9,6,rot)
    for j in range(19):
        a=2.4*j+r.uniform(-.1,.1);off=polar(a,r.uniform(.004,.043),.108)
        light=r.random();up=.107+.196*light
        root=off+polar(a,r.uniform(.061,.137)*(1-.647*light),up)
        path=curve([off,off+polar(a,.017,up*.506),root+polar(a+pi,.02,-.013),root],5)
        stems.tube('#486631',path,np.linspace(.0028,.00147,len(path)).tolist(),7)
        one(root,a,-.04-.671*light+.451*r.random(),r.uniform(.656,1.161),r.uniform(-.94,.77))
        if j%3==0:one(path[6],a+1.785,-.616,r.uniform(.508,.674))
    for j in range(ceil(3*spill)):
        yaw=.316+j*1.083+r.uniform(-.065,.3)
        ps=[v(.03,.014,.119),polar(yaw,.063,.22),polar(yaw,.137,.192),polar(yaw,.198,.129)]
        for k in range(r.randint(4,7)):
            radius=.232-.017*sin(k)
            shift=0.
            if ledge is not None:
                radius+=.027*max(0,k-1)
                shift=.085*max(0,k-1)*(-1 if j==0 else 1)
            z=.078-.049*k*spill
            pt=polar(yaw+.076*sin(k*1.26)+shift,radius,z)
            if ledge is not None:pt.z=max(z,.024-.021*smooth((pt.y*scale+ledge-.54)/.024)+.006*sin(k))
            if desk_delta is not None:pt.z+=max(0.,desk_delta+.023)*smooth((pt.y*scale+ledge-.483)/.067)/scale
            ps.append(pt)
        path=curve(ps,5)
        stems.tube('#648442',path,.00194,7)
        for k,t in enumerate(np.linspace(.25,.989,len(ps))):
            pos=arc(path,t);a=yaw+(-1)**k*r.uniform(.93,1.478)
            end=pos+polar(a,.031,.027)
            stems.tube('#527737',curve([pos,mix(pos,end,.4)+Z*.009,end],4),.00148,7)
            one(end,a,r.uniform(-.467,.457),r.uniform(.44,.858),(-1)**k*r.uniform(.722,1.281))
    if ledge is not None:
        stems.verts=[constraint(pt) for pt in stems.verts]
    stems.done('茎与须根',where,parent=pivot)
    drops.done('浇过的水珠',where,parent=pivot)
    return stalk.parent
@lru_cache(maxsize=64)
def linen(c='ebe4d4',translucency=.318,rough=.721):
    m,n=mats.make('透过亚麻的光 / '+c,c)
    uv=n.coord()
    base=n.noise(uv,18.4,5,.56,.33);f=n.noise(uv,716,3,.577)
    x,_,z=n.split(uv)
    weave=n.mul(n.math('SINE',n.mul(x,3821)),n.math('SINE',n.mul(z,3689)))
    thread=n.add(f,n.mul(weave,.216))
    colour=n.tint(c,n.mix((.672,.627,.586),(1.234,1.215,1.198),base))
    col=n.tint(colour,n.mix((.636,.667,.649),(1.313,1.331,1.387),thread))
    n.output(n.thin(col,translucency,rough,nrm=n.bump(thread,.000211,.42),**{'Sheen Weight':.161,'Sheen Roughness':.6}))
    return m
def billow(ob,wind=.152,phase=0.,period=4.7,axis=1,loose=1.0):
    raw=ob.data;src=np.zeros((len(raw.vertices),3),np.float32)
    raw.vertices.foreach_get('co',src.ravel())
    x,y,z=src.T
    weight=np.clip((z.max()-z)/np.ptp(z),0,1)**1.4*loose
    ob.shape_key_add(name='垂落',from_mix=False)
    for sign in [-1,1]:
        for mode in range(3):
            val=src.copy()
            end=bpy.context.scene.frame_end
            omega=tau/(24*period)*[1.,1.673,3.272][mode]
            amt=wind*[1.,.43,.163][mode]
            off=phase*1.271+mode*1.335
            crest=weight*(.697+.303*np.sin(x*14.71+3*mode+z*6.16+phase))
            val[:,axis]+=amt*(.553*weight+.447*crest)*(1 if mode!=1 else np.cos(z*3.32+x*5.476+phase))*sign
            val[:,1-axis]+=amt*.286*crest*sign*np.cos(z*7.12+x*1.733+mode)
            val[:,2]+=np.square(crest)*amt*.15
            shape=ob.shape_key_add(name='风 / '+str(sign)+' · '+str(mode+1),from_mix=False)
            shape.data.foreach_set('co',val.ravel())
            for f in range(-2,end+5,3):
                ratio=max(0,sin(f*omega+off)*sign)
                channel(shape,'value',f,ratio)
    return ob
def curtain(where,origin,sign=1,spread=.461,height=2.207,colour='efecdf',seed=23,wind=.161):
    rand=random.Random(seed);g=Mesh();pole=Mesh()
    mat=linen(colour,.457)
    binding=linen(colour,.291)
    phase=rand.uniform(0,tau)
    def pt(u,t):
        width=spread*(.792+t*.245+.029*sin(t*6.117))
        x=width*(u-.5)*sign+.037*t*sin(3.123*t+phase)
        y=.066*sin(u*7.37*pi+t*.718+phase)+.019*sin(u*14.53*pi+t*4.648)+.011*sin(11.26*t+1.772*u)*t
        y+=.038*t*t+.053*t*sin(t*3.073+.7)
        z=-t*height-.023*(1-t)*sin(pi*(u*4+.491))**2+.036*t**4*sin(8.629*u+3.4)
        return v(x,y,z)
    for j,(u,w) in enumerate([(0,.021),(.021,.979),(.979,1)]):
        g.grid(binding if j!=1 else mat,[[pt(a,b) for a in np.linspace(u,w,3 if j!=1 else 97)] for b in np.linspace(0,1,62)],False,True,sign>0)
    for a in [0,.977]:
        g.grid(binding,[[pt(u,t)+Y*.0014 for u in np.linspace(0,1,95)] for t in (a,a+.019)])
    g.tube(binding,[pt(u,.969) for u in np.linspace(0,1,138)],.003,7)
    for f in np.linspace(.012,.988,7):
        a=pt(f,.002)
        pole.cylinder('bronze',a,v(a.x,0,.056),.003,7)
        pole.tube('bronze',[v(a.x,.019*cos(t),.071+.023*sin(t)) for t in np.linspace(0,tau,21)],.0034,6)
    pole.done('黄铜挂扣',where,origin)
    ob=g.done('窗帘 / 回风',where,origin)
    billow(ob,wind,phase,4.9)
    mod=ob.modifiers.new('帘边','SOLIDIFY');mod.thickness=.00087
    return ob
