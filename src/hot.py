"""A paper bowl on the early shift, garnish and a moving pour at physical scale."""
from geo import *
import mats,cine,breakfast
from functools import lru_cache
base=ROOT/'reference/food'
@lru_cache(None)
def food(col,name='面',rough=.43,fat=.24):
    m,n=mats.make(name+' / '+col,col)
    a=n.coord();coarse=n.noise(a,171.2,3,.682,.117);fine=n.noise(a,1662.,3,.712)
    c=n.tint(col,n.mix((.738,.647,.543),(1.183,1.184,1.192),n.ramp(coarse,.238,.77)))
    c=n.tint(c,n.mix('9e8565','fffefc',n.ramp(fine,.251,.653)),.631)
    if name=='芝麻酱':
        speck=n.noise(a,2682.,1,.694)
        c=n.tint(c,n.mix((.39,.31,.245),(1.422,1.407,1.36),n.ramp(speck,.326,.696)))
    if name=='面':
        wash=n.noise(a,32.5,4,.648,.337)
        c=n.tint(c,'70300d',n.ramp(wash,.569,.779,0,.944))
        at=n.n('Attribute',attribute_name='SesameTouch').outputs['Fac']
        clock=n.n('Value').outputs[0]
        channel(clock,'default_value',0,0.)
        channel(clock,'default_value',76,76.)
        linear(m.node_tree)
        syrup=n.ramp(n.math('SUBTRACT',clock,at),-.41,3.53,0.,.847,'SMOOTHSTEP')
        c=n.mix(c,n.tint('79401c',n.mix((.431,.321,.226),(1.248,1.163,1.043),fine)),syrup)
        rough=.308;fat=.239
    p=n.bump(fine,.000036,.54,n.bump(coarse,.000091,.39))
    r=n.ramp(fine,.215,.714,rough*.79,rough*1.23)
    params={'Coat Weight':fat,'Coat Roughness':.184,'IOR':1.392}
    if name=='面':params.update({'Subsurface Weight':.143,'Subsurface Scale':.00069})
    n.output(n.pbr(c,r,0,p,**params))
    return m
def paper(where):
    g=Mesh()
    breakfast.pail(g,v(),lid=False)
    for t,w,d in [(.082,.07999,.0013),(.085,.08091,.0062),(.0944,.08274,.00084)]:
        g.cylinder(('a74227',.479),Z*t,Z*(t+d),.06319+(t-.004)*.21359,98,.06319+(t+d-.004)*.21359,caps=False)
    g.ring(('f9ebd5',.61),Z*.11241,Z,.08443,.00237,91,10)
    # A few splashes adhere above the noodles, inside the paper taper.
    rng=random.Random(7147)
    for a,z,n in [(.862,.089,11),(1.274,.083,6),(2.385,.0941,8),(2.681,.0753,11)]:
        for j in range(n):
            t=a+rng.gauss(0,.083);h=z+rng.gauss(0,.00337)
            d=rng.uniform(.00021,.00079)*(2.06 if j==0 else .912)
            r=.059+.021*(h-.005)/.106-.000058
            g.ball(rng.choice([('c39a63',.278),('8e501c',.308),('b06b34',.276)]),polar(t,r,h),(.000181,d,d*rng.uniform(.803,1.952)),10,7,rotz(t)@Q(Y,.192))
    g.done('外带 / 牛皮纸碗',where,edge=.000316)
def strands(where):
    data=np.load(base/'alkaline.npz');verts=data['paths'];radii=data['radius']
    r=random.Random(32814);g=Mesh()
    palette=[food(t) for t in ['ffefb3','ffedb4','edc983','f9e6a3','fff3c6','ecce8a','f7e9b9']]
    for i,(path,radius) in enumerate(zip(verts,radii)):
        coords=curve(path,2)
        rr=[float(radius)*(.962+.011*sin(t*.371+i*2.48)+.018*cos(t*.092-i*.249))*min(1.,.823+.166*min(t,len(coords)-t-1)) for t in range(len(coords))]
        g.tube(r.choice(palette),coords,rr,9,True,True,.0172)
    g.lathe(food('986632','卤汁',.377),v(),[(.053,.015),(.067,.047),(.071,.056),(.041,.063),(.012,.067)],54)
    obj=g.done('热干面 / 碱水面束',where)
    # Store the arrival time on the actual noodle skin. Brown contact marks remain
    # on curved strands after the free surface flows through the crevices.
    me=obj.data;xyz=np.asarray(g.verts,'f');x,y,z=xyz.T
    stamp=np.full(len(z),120.,'f')
    raw=np.load(base/'sesame.npz')
    h=raw['frames'];axis=raw['ramp'];d=axis[1]-axis[0]
    good=np.flatnonzero((z>.069)&(np.hypot(x,y)<.062))
    u=np.rint((x[good]-axis[0])/d).astype(int);w=np.rint((y[good]-axis[0])/d).astype(int)
    for f in range(12,75):
        touch=(h[f+2,w,u]>=z[good]-.002147)&(h[f+2,w,u]-h[0,w,u]>.00129)
        stamp[good[touch]]=np.minimum(f,stamp[good[touch]])
    att=me.attributes.new('SesameTouch','FLOAT','POINT')
    att.data.foreach_set('value',stamp)
def mocap(o,frames,values,tag):
    o.shape_key_add(name='原形',from_mix=False)
    for j,(f,co) in enumerate(zip(frames,values)):
        sk=o.shape_key_add(name=f'{tag} {f:03d}',from_mix=False)
        sk.data.foreach_set('co',np.asarray(co,'f').ravel())
        if j:channel(sk,'value',frames[j-1],0.)
        channel(sk,'value',f,1.)
        if j+1<len(frames):channel(sk,'value',frames[j+1],0.)
    linear(o.data.shape_keys)
def syrup(where):
    data=np.load(base/'sesame.npz')
    stain=food('452c0e','芝麻酱',.348,.185)
    h=data['frames'];amp=data['depth']
    y,x=np.nonzero(amp>.000030)
    y0,y1=max(0,int(y.min())-9),min(amp.shape[0],int(y.max())+9)
    x0,x1=max(0,int(x.min())-9),min(amp.shape[1],int(x.max())+9)
    a=data['ramp'];X0,Y0=np.meshgrid(a[x0:x1],a[y0:y1]);h=h[:,y0:y1,x0:x1]
    r=np.hypot(X0,Y0)
    bend=np.minimum(1.,np.maximum(.001,.0615-.563*np.maximum(r-.0623,0.))/np.maximum(r,.0001))
    X0*=bend;Y0*=bend
    src=np.stack([X0,Y0,h[0]],axis=-1)
    g=Mesh();g.grid(stain,src)
    top=g.done('酱 / 顺着面条缓慢摊开',where)
    chosen=[-1,10,11]+list(range(12,58))+[58,62,68,76]
    mocap(top,chosen,[np.stack([X0,Y0,h[j+2]],axis=-1) for j in chosen],'表面')
    impact=data['impact']
    def column(f):
        # Cross-sections follow the ballistic flight time to where the
        # stream eventually meets the bowl. The outlet narrows as it drains.
        n=102
        low=.035*max(0.,11.73-f)+.00374
        high=.24-.032*max(0.,f-49.47)
        alpha=np.linspace(0,1,n)
        z=np.linspace(min(.241,low),max(.0019,high),n)
        timing=24*(np.sqrt(.356**2+2*6.623*z)-.356)/6.623
        a=f+timing
        qx,qy,m,qz=[np.interp(a,impact[:,0],impact[:,i]) for i in range(1,5)]
        qx+=z*.08769+.00054*np.sin(84*z+f*.422)
        qy+=z*.0647-.000326*np.cos(z*64+f*.219)
        qz+=z-.0065
        qz-=.00215*np.exp(-((z-.00374)/.009)**2)*np.clip(f-12.,0,1)
        w=np.clip(1.-np.maximum(11.65-a,a-55.553)*1.734,0.,1.)
        if f<4 or f>55.:w*=0.
        radius=.000009+(.001818+.000074*np.cos(f*1.132+z*73))*(.97+z*2.21)*w*np.sqrt(np.maximum(.004,m))
        radius+=.0024*np.exp(-z*141)*m
        if f>49.:radius*=np.clip((55.916-f)/1.7,.012,1.)
        rn=np.linspace(0,tau,21)[:-1]
        return np.stack([qx[:,None]+radius[:,None]*np.cos(rn),qy[:,None]+radius[:,None]*np.sin(rn),np.broadcast_to(qz[:,None],(n,20))],axis=-1)
    seq=list(range(-1,77))
    g=Mesh();g.grid(stain,column(14),True,caps=True)
    stream=g.done('酱 / 勺尖的细流',where)
    mocap(stream,seq,[column(f) for f in seq],'落酱')
    for f,d in [(-2,True),(5,True),(6,False),(55,False),(56,True),(74,True)]:channel(stream,'hide_render',f,d)
    return data
def height(he,x,y):
    return he[int(clamp(166+2000*y,0,332)),int(clamp(166+2000*x,0,332))].item()
def daikon(g,m,p,q,rng,d=.006):
    scale=(rng.uniform(.526,.817)*d,rng.uniform(.436,.624)*d,rng.uniform(.343,.547)*d)
    ring=[]
    for zz,r in [(-1.,.4),(-.86,.875),(-.45,.977),(.61,.986),(.939,.78),(1.,.43)]:
        points=[]
        for i in range(12):
            t=(i+.39)*tau/12
            f=lambda t:math.copysign(abs(t)**.421,t)
            points.append(p+q@v(f(cos(t))*scale[0]*r*rng.uniform(.877,1.066),f(sin(t))*scale[1]*r*rng.uniform(.931,1.057),zz*scale[2]*rng.uniform(.938,1.026)))
        ring.append(points)
    g.grid(m,ring,True,False,caps=True)
def garnish(where,data):
    r=random.Random(88081)
    tops=data['smooth']
    g=Mesh();occupied=[]
    for i,(x0,y0,n) in enumerate([(.023,.009,57),(.0,.025,47),(.028,.004,16)]):
        colours=[food(t,'萝卜丁',.478,.112) for t in ('de7229','e88d32','da6622','db9a3a','d46123')] if not i%2 else [food(t,'酸豆角',.369,.281) for t in ('898635','736329','71652b','879044')]
        for j in range(n):
            d=r.uniform(.00267,.00612)
            while True:
                x1,y1=x0+r.gauss(0,(.0083 if i<2 else .01845)),y0+r.gauss(0,(.0088 if i<2 else .01811))
                if math.hypot(x1,y1)<.0574:break
            pot=[]
            for k in range(23):
                x=x1+r.gauss(0,.00458) if k else x1
                y=y1+r.gauss(0,.00458) if k else y1
                if math.hypot(x,y)>.0625:continue
                z=height(tops,x,y)+.179*d
                for xx,yy,zz,diam in occupied:
                    ds=(x-xx)**2+(y-yy)**2
                    w=.483*(d+diam)
                    if ds<w*w:z=max(z,zz+sqrt(w*w-ds))
                score=z+(max(0,z-.112)*3.)+math.hypot(x-x1,y-y1)*1.165
                pot.append((score,x,y,z))
            _,x,y,z=min(pot)
            occupied.append((x,y,z,d))
            q=Euler((r.uniform(-.731,.598),r.uniform(-.571,.74),r.uniform(0,tau))).to_quaternion()
            if i%2==0:daikon(g,r.choice(colours),v(x,y,z),q,r,d)
            else:
                m=r.choice(colours);q=q@Q(Y,r.uniform(.183,1.838))
                g.lathe(m,v(x,y,z),[(.327*d,-.527*d),(.467*d,-.436*d),(.474*d,.367*d),(.392*d,.439*d),(.177*d,.416*d),(.194*d,-.467*d)],11,q)
                g.ball(('96874c',.37),v(x,y,z),(.188*d,.181*d,.314*d),9,5,q)
    for i in range(83):
        x=r.uniform(-.048,.044);y=r.uniform(-.043,.036)
        if math.hypot(x,y)>.057:continue
        z=height(tops,x,y)
        if z<.064:continue
        if any((x-x1)**2+(y-y1)**2<(.576*d)**2 for x1,y1,z1,d in occupied):continue
        rr=r.uniform(.00021,.000587)
        g.ball(food(r.choice(('642a0e','561d0c','aa511c','f8e09a')),'调味',.274,.37),v(x,y,z-.00057),(rr*1.15,rr*.93,rr),7,5)
    g.done('小料 / 酸豆角和萝卜干',where,edge=.000113)
def steam(where,p=v(),size=1.):
    m,n=mats.make('过早 / 热气','e6e6e3')
    pt=n.coord('Object')
    sx,sy,sz=n.split(pt)
    from windlake import offset
    co=offset(n,pt,(-.0118,.012,-.118))
    large=n.noise(n.scale(co,(1.32,1.17,.79)),17.,4,.564,.13)
    fine=n.noise(co,35.,3,.55,.245)
    steam=n.ramp(n.add(large,n.mul(fine,.27)),.568,.91,.001,1.474,'SMOOTHSTEP')
    mask=n.ramp(n.add(n.mul(sx,sx),n.mul(sy,sy)),.00037,.00851,.978,0.)
    z=n.mul(n.ramp(sz,.094,.13,0.,1.),n.ramp(sz,.129,.349,1.,0.))
    k=n.mul(n.mul(steam,mask),n.mul(z,3.112))
    scatter=n.n('VolumeScatter');n.connect(scatter,{'Color':(.935,.968,1.),'Density':k,'Anisotropy':.19})
    end=n.n('OutputMaterial');n.wire(scatter.outputs[0],end.inputs['Volume']);n.layout(end)
    linear(m.node_tree)
    g=Mesh();g.box(m,v(0,0,.215),(.196,.193,.289))
    fog=g.done('水汽 / 蒸腾',where,p,scale=size);fog.display_type='WIRE';fog.visible_shadow=False
def make():
    where=asset('早点 / 热干面')
    paper(where)
    strands(where)
    data=syrup(where)
    garnish(where,data)
    steam(where)
    return where
@lru_cache(None)
def brushed():
    m,n=mats.make('档口 / 拉丝不锈钢','8c969e')
    p=n.coord()
    w=n.noise(n.scale(p,(.017,1.,1.)),1755.,2,.689)
    q=n.noise(p,6.73,4,.595)
    c=n.mix('74777c','b3b9bf',n.ramp(n.add(w,n.mul(q,.47)),.456,.91))
    rough=n.ramp(w,.18,.874,.226,.458)
    n.output(n.pbr(c,rough,.923,n.bump(w,.00003,.36)))
    return m
def prep(where,p,q):
    """Two insulated condiment cans, serving implements and a half-open carrier."""
    g=Mesh();r=random.Random(7147)
    m=brushed()
    for n,(x,y,a,c) in enumerate([(-.209,.126,.52,'852d10'),(-.032,.253,-1.76,'5c280e'),(.275,.174,1.5,'b99442')]):
        t=v(x,y,0)
        g.lathe(m,t,[(.068,.0),(.074,.002),(.079,.018),(.081,.111),(.082,.122),(.081,.127),(.076,.129),(.075,.126),(.074,.036),(.067,.012)],48)
        g.ring('steel',t+Z*.126,Z,.079,.002,44)
        g.ring('steel',t+Z*.117,Z,.081,.001,41)
        g.lathe(food(c,'油',.169,.55),t,[(.07,.039),(.074,.089),(.073,.091),(.069,.089),(.011,.089)],48)
        for k in range(48):
            g.ball(food(c,'油泼',.263,.32),t+polar(r.random()*tau,r.uniform(.008,.068),.089),(.003,.004,.00143),6,4)
        a0=t+polar(a,.034,.076);a1=t+polar(a,.122,.235)
        g.beam(m,a0,a1,.018,.004,rot=.251)
        g.cylinder('#773021',mix(a0,a1,.68),a1,.0088,12)
    for x in [-.194,-.184,-.175,-.166]:
        g.cylinder(('e9c391',.581),v(x,-.143,.004),v(x+.072,.037,.004),.00214,9,.00333)
    for i in range(2):
        t=v(-.153+i*.017,-.052,.006+i*.0018)
        g.box(('f7ecd4',.61),t,(.0188,.152,.0086),-.386)
        r0=rotz(-.386)
        st=t+r0@v(0,.057,.00444)
        col=('b14a2c',.573)
        g.ring(col,st,Z,.00574,.00029,42,7)
        for x,y,l,h in [(0,.0031,.0051,.00084),(0,.0011,.00742,.00081),(-.00068,0,.00081,.00692),(.0017,-.0012,.00074,.0032),(-.00274,-.00097,.00074,.00344),(0,-.00329,.00552,.00075)]:
            g.box(col,st+r0@v(x,y,.000041), (l,h,.00013),r0)
    g.done('小料台 / 油泼辣椒、卤水与竹筷',where,p,q,edge=.000416)
    g=Mesh()
    # A folded stack with one corner loosened by a draught from the order window.
    for i in range(11):
        theta=.247+.0236*r.random()
        g.box(('e6dace',.625),v(.183,.031,.002+.00158*i),(.133,.194,.00138),theta)
    g.done('方巾',where,p,q,edge=.00027)
    g=Mesh();m=breakfast.plastic('f3f9ff')
    for i in range(3):
        rows=[]
        for j in range(23):
            pts=[]
            for k in range(29):
                a=k/28-.5;b=j/22-.5
                x=.156+a*.118-b*.0216+.006*i
                y=.005+b*.184+a*.0161
                z=.031+.0043*i+.00597*sin(a*23+b*3+i)*cos(b*5+i)+.00324*sin(a*52-b*7)+.00092*sin(a*111+b*37)
                pts.append(v(x,y,max(.021,z)))
            rows.append(pts)
        g.grid(m,rows)
        for k in (0,-1):g.tube(m,rows[k],.00043,5)
    g.done('打包袋 / 折叠薄膜',where,p,q)
    g=Mesh()
    for i in range(112):
        x=r.uniform(-.168,.172);y=r.uniform(-.157,.105)
        if x*x+y*y<.0057 or x>.097:continue
        k=r.uniform(.17,.95)**1.65
        g.ball('raindrop',v(x,y,.000211*k),(.00247*k,.00256*k,.00096*k),10,6)
    g.done('台面 / 溅湿',where,p,q)
