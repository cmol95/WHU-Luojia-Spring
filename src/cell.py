"""Yingyuan. Views 08 and 16 share a south-facing room with two casements.
View 28 is the single-window courtyard interior in ying_inward.py.
The furniture, open doors, hanging, printed schedules and labels are inferred dressing."""
from geo import *
import mats,kit,cine,ornament,students,weather,furnish
from unit import roll,track
OR=v(13.117,14.46,5.7005)
def local(x=0,y=0,z=0):return OR+v(x,y,z)
def shelves(g,p,L,seed=4,rows=1,flag=True,depth=.272):
    r=random.Random(seed);p=V(p)
    for j in range(rows+int(flag)):
        g.box('oak',p+v(.0,0,j*.346),(L,depth,.021))
    for s in (-1,1):g.box('walnut',p+v((L*.5-.012)*s,0,.173*rows),(.024,depth,.346*rows))
    spines=['#7c3735','#2b574c','#194661','#59778e','#2d383e','#d69545','#4b5355','#b9a591','#ccbeb1','#2d453e','#c7a273']
    for j in range(rows):
        x=-L*.5+.029
        while x<L*.5-.079:
            c=r.choice(spines)
            H=r.uniform(.179,.296);W=r.uniform(.016,.059);D=r.uniform(.123,.186)
            ctr=p+v(x+W/2,depth*.5-D*.5-r.uniform(.005,.036),j*.346+.011+H*.5)
            g.box('paper',ctr,(W-.004,D-.008,H-.005))
            g.box(c,ctr+Y*(D*.5),(W,.008,H))
            for a in (-1,1):g.box(c,ctr+X*a*(W/2-.001),( .002,D,H))
            g.box('#d5c8b2',ctr+v(0,D/2+.004,-H*.367),(W*.92,.0014,.022))
            g.box(c,ctr+v(0,D/2+.005,-H*.369),(W*.71,.0012,.0021))
            for u in range(r.randrange(2,8)):
                g.box(r.choice(['#bcaf83','#ededdb','#c3914b']),ctr+v(0,D/2+.0041,H*.336-u*.014),(W*.51,.0018,.007))
            x+=W+r.uniform(.001,.004)
def chair(g,p,angle=0):
    at=lambda x,y,z:V(p)+rotz(angle)@v(x,y,z)
    g.box('oak',at(0,0,.447),(.39,.404,.031),angle)
    for a in [-1,1]:
        for b in [-1,1]:g.beam('iron',at(a*.177,b*.152,.023),at(a*.148,b*.149,.451),.023,.023)
        g.beam('iron',at(a*.142,.158,.402),at(a*.142,.22,.817),.022,.021)
    g.box('oak',at(0,.217,.756),(.382,.026,.121),rotz(angle)@Q(X,-.123))
def ceramic_blue():return furnish.ceramic('2f5961')
def bay(where,origin,q):
    g=Mesh();f=Mesh();d=Mesh()
    # Form an open transept to the roof gallery through the rear wall.
    ornament.framed(g,'walnut',(1.378,4.467,1.113),(1.168,2.355),.075,.214)
    pivot=v(1.88,4.472,0);rot=rotz(.0)
    d.box('oak',pivot+rot@v(-.512,0,1.074),(1.017,.07,2.135),rot)
    for s in (-1,1):
        d.box('walnut',pivot+rot@v(-.51,s*.035,.785),(.847,.016,1.241),rot)
        d.ball('brass',pivot+rot@v(-.927,s*.061,1.078),.033,16,8)
        ornament.framed(d,'walnut',pivot+rot@v(-.509,s*.033,1.758),(.882,.537),.029,.029)
        for x in range(10):d.box('walnut',pivot+rot@v(-.888+.081*x,s*.042,1.766),(.017,.021,.53),rot)
    f.box('paint',(1.598,4.802,2.58),(.13,.496,.168))
    f.box(('light','fff3d9',2.4),(1.598,4.802,2.527),(.116,.452,.086))
    import ying_room
    ying_room.fit(where,origin,q,shelves)
    f.box('oak',(2.624,4.072,.994),(1.04,.719,1.99))
    for dx in [-.26,.26]:
        f.box('walnut',(2.624+dx,3.707,.993),(.486,.032,1.89))
        f.box('brass',(2.624+.46*dx,3.672,1.04),(.039,.039,.195))
    # The pinboard holds small pinned notes. Content and room assignment are fictional.
    f.box('walnut',(-.407,4.488,1.374),(1.13,.035,.79))
    f.box('#896b42',(-.407,4.464,1.374),(1.061,.02,.721))
    for j in range(8):
        p=v(-.804+(j%4)*.264,4.446,1.236+.305*(j//4))
        f.box('paper',p,(.193,.003,.245),Q(Y,.015*sin(j*7.991)))
        f.ball('#a8483a',p+v(0,-.003,.112),.006,7,4)
        for k in range(7):f.box('#5d5650',p+v(0,-.002,.071-.018*k),(.144,.001,.003))
    for obj,name in [(d,'橡木门 / 掩扉'),(g,'樱园 / 进深'),(f,'写字台 / 书架 / 留言板')]:
        obj.done(name,where,origin,q,edge=.003)
    furnish.pothos(where,origin+q@v(-.155,.367,.718),31,.939,'738580',.793,ledge=.367,desk_delta=.036)
    furnish.pothos(where,origin+q@v(3.41,.364,.718),15,.692,'ced3bc',1.25,ledge=.364)
    od=Mesh();furnish.vessel(od,(0,0,.0),'d1d4cc',.043,.098)
    od.ring(ceramic_blue(),(0,0,.0968),Z,.041744,.001149,58,9)
    od.ring(ceramic_blue(),(0,0,.0824),Z,.04256,.00064,58,9)
    od.done('搪瓷茶缸',where,origin+q@v(.2,.383,.7177),q@rotz(.517))
    d=Mesh();furnish.vessel(d,(0,0,0),'527875',.044,.109,False,False)
    r=random.Random(31)
    for i in range(11):
        p=polar(i*2.4,r.uniform(.001,.028),.089)
        end=p+v(p.x*.57,p.y*.67,r.uniform(.05,.129))
        d.cylinder(r.choice(['#a37b4f','#d39c53','paint','iron','#2e5a84']),p-Z*.055,end,r.uniform(.0029,.0043),8)
        d.cylinder('steel',end,end+Z*.003,.0036,8)
    d.done('笔筒',where,origin+q@v(.661,.898,.753),q)
    cine.light('寝室 / 墙面漫反射','AREA',origin+q@v(.293,2.683,2.352),'fff0dc',12.2 if bpy.context.scene['樱园·镜号']==28 else 26.,(2.91,1.824),look=origin+q@v(.076,.54,.813))
def inside(c):
    import avenue,dorm
    mats.interior_woods()
    bpy.context.scene['樱园·镜号']=c.number
    where=layer('东侧第二舍 / 窗外')
    if c.number==8:cine.sky('early',az=-19.34,alt=13.79,ex=1.656,fill=1.783,sun=4.48)
    elif c.number==16:cine.sky('spring',az=-57.3,alt=32.9,ex=1.121,fill=1.413,sun=4.015)
    else:cine.sky('high',ex=.994,fill=1.213,sun=3.77)
    dorm.wing(layer('二舍 / 樱花大道南窗'),27.4,lod=0,interior=True,seed=41)
    dorm.portal(layer('中门楼'),0,1)
    avenue.body(where)
    avenue.garden(where,quality=1,av=43,window=True)
    weather.stair_petals(where)
    cast={8:[3,12,8,1,0,11],16:[15,1,6,7,11,14],28:[4,3,10,12,7,8]}[c.number]
    r=random.Random(703+c.number)
    for i,k in enumerate(cast):
        x=7.03+i*3.171+r.uniform(-.154,.276)
        d=1 if (i+(1 if c.number==16 else 0))%2 else -1
        y=1.071+d*.654+r.uniform(-.191,.204)
        p0=avenue.street(x,y)
        students.passing(where,k,p0,p0+v(d*r.uniform(2.87,3.67),r.uniform(-.143,.16),0),
                         ground=avenue.paving,phase=r.uniform(.081,1.914),period=r.uniform(12.714,14.881),
                         gesture='book' if i==3 and c.number==16 else '',pack=not (c.number==28 and i%3==1))
    for i in range(14):
        p=local(-2.763+(i%7)*.934,-1.932-.21*(i%3),1.408-.34*(i%5))
        weather.drifting(where,p,12+i*4,471+i,wind=(.646,.086),size=1.039)
    return where
def shoot(c):
    if c.number==28:
        import ying_inward
        return ying_inward.build(c)
    where=inside(c)
    if c.number==8:
        cine.light('晨光 / 红木反射','AREA',local(.735,-.101,1.765),'ffddac',62.3,1.21,look=local(-.23,.312,.96))
        track(c,local(.486,2.012,1.206),local(.253,1.865,1.16),local(-.038,.331,.872),local(-.089,.37,.891),51.54,3.796,focus=(local(-.141,.403,.951),local(-.131,.407,.976)))
    elif c.number==16:
        track(c,local(.377,1.464,1.977),local(.098,.973,1.713),local(-.413,-3.166,-.341),local(-.584,-3.39,-.721),41.72,4.336,focus=(4.975,8.89))
    else:laundry_view(c,where)


def tshirt(where,hook,angle=.144,tone='98acbe',seed=81,scale=1.,wind=.161):
    root=empty('挂在窗下 / 棉质短袖',where,hook,angle,scale)
    g=Mesh();h=Mesh();r=random.Random(seed)
    mat=furnish.linen(tone,.24)
    binding=furnish.linen('d7ddd7',.157)
    hookpath=[v(0,0,-.132),v(0,0,-.087),v(0,-.026,-.046),v(0,-.019,.0),v(0,0,.016),v(0,.023,.001),v(0,.018,-.031)]
    h.tube('steel',curve(hookpath,5),.00247,8)
    p=[(0,0,-.122),(.197,0,-.172),(.2175,0,-.207),(.171,0,-.223),(-.171,0,-.223),(-.218,0,-.207),(-.195,0,-.172),(0,0,-.122)]
    h.tube('oak',curve(p,6),.0057,10)
    h.done('木衣架',where,parent=root)
    # A pinned neckline, side seams, trapezoid sleeves and an offset hem. The source mesh stays editable.
    phase=r.random()*tau
    def torso(a,t):
        w=.084+.132*smooth(t*6.35)+.016*sin(3.2*t)+.023*t**3
        u=kit.spow(cos(a),.728)
        x=w*u
        y=kit.spow(sin(a),.763)*(.044+.022*cos(t*pi*2))
        y+=.017*sin(22.572*u+phase+2.13*t)*(.222+.778*t)+.012*cos(13.61*u+t*4.79)+.021*t*t
        y+=.006*sin(6.649*u+34.65*t)*sin(pi*t)*(.66+.33*u)
        z=-.128-.639*t-.071*sin(a)**2*max(0,1-3*t)*(.616+.45*sin(a))
        z+=.037*cos(2.63*u+phase)*t**3-.018*t**2*abs(u)+.013*sin(13.17*u)*t**4
        return v(x,y,z)
    ang=np.linspace(0,tau,94,endpoint=False)
    g.grid(mat,[[torso(a,t) for a in ang] for t in np.linspace(0,1,59)],True,True,True)
    g.tube(binding,[torso(a,0) for a in np.linspace(0,tau,111)],.0077,9)
    g.tube(mat,[torso(a,.992) for a in np.linspace(0,tau,111)],.0044,7)
    for s in [-1,1]:
        def pt(a,t):
            ang=.774+t*.254
            center=v((.174+.172*t-.012*t*t)*s,.017*sin(t*4.17+s),-.228-.183*t)
            width=.086-.013*t
            return center+v(-s*sin(ang)*cos(a)*width,(.037+.006*sin(7*a+1.23*t))*sin(a),-cos(ang)*cos(a)*width)
        g.grid(mat,[[pt(a,t) for a in np.linspace(0,tau,27,endpoint=False)] for t in np.linspace(0,1,17)],True,True,s>0)
        g.tube(binding,[pt(a,.98) for a in np.linspace(0,tau,37)],.00458,6)
        g.tube(mat,[torso(pi*(s<0),t) for t in np.linspace(.372,1.,38)],.00178,5)
    g.grid(mat,[[torso(a,t)+Y*.00362 for a in np.linspace(1.964,2.617,23)] for t in np.linspace(.302,.446,13)])
    g.tube(binding,[torso(a,.302)+Y*.006 for a in np.linspace(1.964,2.617,27)],.0022,5)
    for i in range(5):
        a=tau*i/5.+.613
        mid=torso(2.175+.049*cos(a),.339+.015*sin(a))+Y*.0068
        g.ball('#d49980',mid,(.0086,.0017,.0067),12,5,Q(Y,-a))
    g.ball('#eccdb4',torso(2.175,.339)+Y*.00845,.0047,10,6)
    ob=g.done('麻棉 / 压边线',where,parent=root)
    furnish.billow(ob,wind,phase,3.476)
    mod=ob.modifiers.new('织物边缘','SOLIDIFY');mod.thickness=.0013
def hanging(where,x,y,z,colour,span=.314,aa=.17,seed=75):
    g=Mesh();h=Mesh();m=furnish.linen(colour,.19);s=furnish.linen('698f87',.224)
    root=empty('晾晒 / 方巾',where,local(x,y,z),aa)
    def point(u,t):
        dx=(u-.5)*span
        dy=.033*sin(t*4.67+u*.64)+.014*sin(5.341*pi*u-.07+1.626*t)*(.364+.636*t)
        dz=-.521*t-.029*sin(u*3.16)-.0093*sin(t*3.313+6.49*u)*t
        return v(dx,dy,dz)
    for l,r,mat in [(0,.78,m),(.78,.804,s),(.804,.855,m),(.855,.873,s),(.873,1,m)]:
        g.grid(mat,[[point(u,t) for u in np.linspace(0,1,49)] for t in np.linspace(l,r,max(2,round((r-l)*39)))],False,True)
    for u in (.05,.95):
        p=point(u,.013)
        for sign in [-1,1]:h.box('oak',p+Y*sign*.008,(.012,.01,.07),Q(X,.198*sign))
        h.cylinder('iron',p-X*.008,p+X*.008,.0037,10)
    h.done('木夹',where,parent=root,edge=.0015)
    g.tube(m,[point(u,1.) for u in np.linspace(0.,1.,57)],.0033,6)
    ob=g.done('方巾 / 湿边',where,parent=root)
    furnish.billow(ob,.124,seed*.187,3.27)
    mod=ob.modifiers.new('织物边缘','SOLIDIFY');mod.thickness=.0011
def laundry_view(c,where):
    import ying_room
    ying_room.noon(c,where,local,tshirt,hanging)
