"""影像中的临展《山水之间》。三幅版画由场景几何独立生成。"""
from geo import *
import wanlin as wn, cine,unit,mats,students,actors,ornament
# Origin of floor two, above the entry line. x right, y toward the back of the gallery.
o=wn.local(-4.5,4.,9.43)
right=wn.U*cos(.365)+wn.T*sin(.365)
south=wn.T*cos(.365)-wn.U*sin(.365)
ang=atan2(right.y,right.x)
theta=ang+pi
def pos(x=0,y=0,z=0):return o+x*right+y*south+Z*z
def mat():
    if 'wg_pour' in mats.CACHE:return
    m,n=mats.make('展厅 / 磨石地坪','747579')
    a=n.coord();tex=n.noise(a,3.12,3,.52)
    grain=n.noise(a,294,1.76,.54)
    patch=n.noise(a,.48,2,.55)
    tint=n.mix('55595c','767375',n.add(n.mul(patch,.61),n.mul(tex,.41)))
    tint=n.tint(tint,n.ramp(grain,.211,.73,.72,1.12))
    n.output(n.pbr(tint,n.ramp(tex,.2,.74,.24,.39),.031,n.bump(grain,.00046,.31,n.bump(patch,.004,.37)),**{'Coat Weight':.324,'Coat Roughness':.197}))
    mats.define('wg_pour',m)
    mats.define('wg_white',mats.plain('展厅 / 白','e2e1dc',.667))
    mats.define('wg_yellow',mats.plain('展墙 / 柠檬黄','d5b82e',.496))
    mats.define('wg_ledge',mats.plain('收口 / 象牙白','f2f0ee',.407))
    mats.define('wg_lamp',mats.plain('轨灯 / 搪瓷','eeeee8',.348,.296))
def box(g,ma,x,y,z,w,l,h):g.box(ma,pos(x,y,z),(w,l,h),ang)
def txt(where,text,ma,x,y,z,size,fname='Deng.ttf',extrude=.0007):
    return ornament.label(text,ma,pos(x,y,z),size,where,angle=ang-pi/2,fname=fname,extrude=extrude)
def floors(where):
    mat()
    g=Mesh();walls=Mesh()
    # Tapered polygon is split along the opening. A real void extends to the lobby.
    def xy(pt):return ((pt-o).dot(right),(pt-o).dot(south))
    plan=[xy(t)for t in [wn.a,wn.b,wn.c,wn.w(-161,-299),wn.w(-159,-305),wn.w(-145,-317),wn.w(-129,-311),wn.w(-124,-298)]]
    y=-.33;dz=9.43/58
    steps=[]
    for lo,hi in [(0,14),(14,29),(29,44),(44,58)]:
        if lo:
            box(g,'wg_pour',-3.565,y+.926,-lo*dz-.179,3.904,1.852,.358)
            y+=1.852
        for k in range(lo,hi):
            m=-(k+1)*dz
            steps.append((y+.167,m))
            box(g,'riser',-3.565,y+.167,m-.22,3.91,.334,.44)
            box(g,'wg_pour',-3.565,y+.177,m-.016,3.929,.354,.032)
            box(g,'steel',-3.565,y+.326,m+.001,3.819,.018,.002)
            y+=.334
    global walking
    walking=steps
    yl=y+.32
    # Four non-overlapping slabs around a 3.92 m wide stairwell, polygonal sides follow the skin.
    def slit(poly,axis,edge,sign):
        S=[]
        for i,b in enumerate(poly):
            a=poly[i-1];m=(a[axis]-edge)*sign;n=(b[axis]-edge)*sign
            if (m<0)!=(n<0):S.append(tuple(mix(a[j],b[j],m/(m-n))for j in range(2)))
            if n>=0:S.append(b)
        return S
    def slab(poly):
        g.extrude('wg_pour',[pos(*p)for p in poly],-Z*.265)
        g.extrude('wg_white',[pos(*p,-.266) for p in poly],-Z*.134)
    slab(slit(plan,1,-.33,-1));slab(slit(plan,1,yl,1))
    middle=slit(slit(plan,1,-.33,1),1,yl,-1)
    slab(slit(middle,0,-5.52,-1));slab(slit(middle,0,-1.61,1))
    box(g,'wg_pour',1.73,22.8,-9.53,16.18,24.66,.199)
    box(g,'wg_pour',2.86,4.73,-9.531,7.85,11.78,.199)
    # The long parapet folds back into an angled slot like the photographed stair.
    for x,d in [(-1.48,.26),(-5.68,.32)]:
        profile=[(-.33,1.141),(yl,1.141),(yl,-9.56),(21.81,-9.56),(7.1,-3.68),(-.33,-.831)]
        walls.extrude('wg_white',[pos(x-.5*d,q,h0)for q,h0 in profile],d*right)
        box(walls,'wg_ledge',x,(yl-.33)*.5,1.144,d+.012,yl+.33,.023)
    lip=[(-1.616,-.34),(-1.346,-.34),(-1.346,4.04),(-.263,7.157),(-.263,13.95),(-1.346,17.24),(-1.616,17.24),(-.566,13.798),(-.566,7.34),(-1.616,4.233)]
    g.extrude('wg_white',[pos(*p,1.156) for p in lip],-Z*1.154)
    g.extrude('wg_ledge',[pos(*p,1.151) for p in [(-1.515,17.27),(-.556,13.799),(-.305,13.799),(-1.195,17.27)]],-Z*.085)
    box(walls,'wg_white',-7.77,7.6,2.23,.53,37.9,4.5)
    box(walls,'wg_white',-6.16,12.46,2.56,1.25,25.6,5.14)
    box(walls,'wg_white',-6.06,-.32,2.56,2.95,.153,5.14)
    for a,b in [(0,14),(14,29),(29,44),(44,58)]:
        for i,sgn in [(-5.367,-1),(-1.759,1)]:
            def grip(k):return pos(i,steps[k][0],steps[k][1]+.857)
            walls.cylinder('wan_bar',grip(a)-south*.173+Z*.08,grip(b-1)+south*.166-Z*.079,.025,10)
            for j in range(a,b,4):
                t=grip(j)
                walls.cylinder('wan_bar',t,t-Z*.117,.011)
                walls.cylinder('wan_bar',t-Z*.117,t+right*sgn*.192-Z*.117,.011)
    box(walls,'wg_white',3.88,6.35,2.32,.39,14.2,4.64)
    box(walls,'wg_white',3.88,18.61,2.26,.39,6.7,4.52)
    box(walls,'wg_white',1.702,24.85,2.32,22.14,.42,4.64)
    box(walls,'wg_white',12.086,9.37,2.32,.22,34.39,4.64)
    box(walls,'wg_white',1.319,7.98,4.656,19.95,35.869,.225)
    # The north ceiling rises to the glass curtain and follows its diagonal.
    for poly in [[pos(-7.12,-9.884,4.539),pos(11.22,-9.884,4.539),wn.flat(wn.a,16.2),wn.flat(wn.b,16.2)]]:
        walls.extrude('wg_white',poly,Z*.19)
    g.done('开洞的楼板 / 四段五十八级与中间平台',where)
    walls.done('二层 / 折返的白墙与不锈钢扶手',where,edge=.006)
def lamp(where,x,y,lx,ly,lz,power=103):
    orig=pos(x,y,4.386)
    target=pos(lx,ly,lz)
    direction=(target-orig).normalized()
    lamp=cine.light('轨道 / 独立配光','SPOT',orig+direction*.28,'fff0df',power,.072,look=target,where=where)
    lamp.data.spot_size=radians(57);lamp.data.spot_blend=.78;lamp.visible_glossy=False
def tracklights(where):
    g=Mesh()
    for i,y in enumerate([-8.3,-4.6,-1.1,2.06,5.48,8.82,12.26,15.72,19.,22.6]):
        box(g,'wg_white',1.53,y,4.486,17.54,.058,.063)
        box(g,'#3e3e3d',1.53,y,4.45,17.49,.021,.013)
        for x0 in [-3.767,-.34,1.662,6.89]:
            for j in range(3):
                x=x0+(j-1)*.333
                source=pos(x,y,4.381)
                dest=pos(-5.51 if x0< -2 else 3.689 if x0>1. else x0,y+(j-1)*1.03,1.692 if x0>1. or x0< -2 else 0)
                d=(dest-source).normalized()
                g.cylinder('wg_lamp',source+Z*.089,source,.038,10)
                g.cylinder('wg_lamp',source-.037*d,source+.172*d,.069,16)
                g.cylinder(('light','fff9e7',11.2 if j==1 else 3.21),source+.173*d,source+.183*d,.054,16)
            if -4.67<y<16. and x0 in (-3.767,1.662):
                lamp(where,x0,y,3.69 if x0>0 else -5.49,y,1.655,328 if x0>0 else 111)
        for j in [-2.88,1.339,8.1]:
            box(g,'wg_white',j,y-.462,4.524,.599,.27,.055)
            for k in range(9):box(g,'#737575',j,y-.567+k*.026,4.495,.574,.008,.008)
    g.done('搪瓷轨灯 / 送风百叶',where)
    for y in (-4.,2.6,10.,17.35):
        for x in (0,7.8):
            src=pos(x,y,4.283)
            ob=cine.light('顶棚 / 反射光','AREA',src,'fff6ed',144 if y>0 else 244,(4.7,6.71),look=src-Z,where=where);ob.visible_glossy=False
    for z0 in (-7.31,-4.8,-2.2,.5):
        xyz=pos(-3.59,.6-2.59*z0,z0+2.49)
        ob=cine.light('楼梯 / 灯带','AREA',xyz,'ecefff',65,(2.16,3.08),look=xyz-Z*3,where=where);ob.visible_glossy=False
    xyz=pos(2.18,-14.16,4.437)
    ob=cine.light('迎湖玻璃 / 天光','AREA',xyz,'daedff',1925,(10.5,5.),look=pos(1.,1.,0),where=where);ob.visible_glossy=False

def print_ink(name,c):
    if name in mats.CACHE:return name
    m,n=mats.make(name,c)
    raw=n.coord();a=n.noise(n.scale(raw,(1.,.371,2.19)),54,2,.49)
    grain=n.noise(raw,381,1.71,.61)
    band=n.noise(n.scale(raw,(1.,.47,7.19)),8.,3,.63)
    g=n.mul(a,band)
    tint=n.tint(c,n.ramp(n.add(n.mul(grain,.52),g),.23,.74,.571,1.31))
    tint=n.mix(tint,'efdabe',n.ramp(n.add(g,n.mul(grain,.66)),.88,1.06,0,.859))
    n.output(n.pbr(tint,.666,nrm=n.bump(grain,.00072,.679)))
    mats.define(name,m);return name
def monoprint(where,no,x,y,z,width,height,heading):
    """Actual cut paper layers in a wooden frame. No photographs or third-party art."""
    center=pos(x,y,z)
    g=Mesh();rng=random.Random(1534+no)
    paper=print_ink('象牙纸','f5e7d2')
    colors=[print_ink('套色版 '+code,code) for code in ['152d41','245477','54899b','87b4bb','d9e2d5','b73f39','d16447','eaa995','f1c9b4','d59c58']]
    box0=lambda m,d,w,h,t:g.box(m,center-right*d,(t,w,h),ang)
    box0('wan_ink',.026,width+.048,height+.048,.048)
    box0(paper,.061,width+.023,height+.023,.026)
    box0(colors[[8,7,5][no]],.075,width,height,.003)
    dep=.077
    def pt(a,b):return center-right*dep+south*((.5-a)*width)+Z*((b-.5)*height)
    def shape(c,loop):
        nonlocal dep
        dep+=.000037
        g.face(colors[c] if isinstance(c,int) else c,[pt(s,t)for s,t in loop])
    def circle(c,a,b,rx,ry,n=40):
        shape(c,[(a+rx*cos(i*tau/n),b+ry*sin(i*tau/n)) for i in range(n)])
    def strip(c,a,b,x,y,half):
        shape(c,[(a,b-half),(a,b+half),(x,y+half),(x,y-half)])
    def ridge(c,t,sz,phase):
        nonlocal dep
        dep+=.00066
        us=np.linspace(0.,1.,179)
        shape(c,[(float(u),t+(sin(10*u+phase)+sin(25.1*u+phase*3)*.31+sin(53*u+phase*9)*.085)*sz+rng.uniform(-.014,.013))for u in us]+[(1,0),(0,0)])
    if no==0:circle(5,.656,.68,.098,.177)
    else:circle(paper,.281 if no==1 else .721,.737,.067,.121)
    for i in range(4):ridge([4,3,2,1][i],.526-i*.087,(.061+.011*i),no*1.127+i*.51)
    dep+=.0008
    if no==0:
        # A L-shaped landing against the lake, figures seen in profile.
        shape(0,[(.04,.07),(.467,.45),(.707,.45),(.698,.464),(.46,.464),(.012,.103)])
        for a in (.554,.597,.628):
            circle(0,a,.52,.0086,.015)
            shape(0,[(a-.012,.45),(a+.014,.45),(a+.007,.51),(a-.005,.506)])
        for a in [.022,.10,.186,.289,.39,.501,.616,.694]:
            k=.46-max(.451-a,0)*.823
            shape(0,[(a,k),(a+.009,k),(a+.008,k-.081),(a,k-.077)])
    if no==1:
        shape(0,[(.061,.31),(.061,.48),(.42,.48),(.42,.675),(.61,.675),(.61,.48),(.937,.48),(.937,.31)])
        shape(0,[(.036,.468),(.112,.569),(.9,.569),(.971,.468)])
        for ind in (0,1):
            cx=.515;z0=.648+ind*.066;sz=.134-ind*.008
            shape(0,[(cx-sz,z0),(cx-sz*.741,z0+.029),(cx,z0+(.113 if ind else .103)),(cx+sz*.727,z0+.029),(cx+sz,z0)])
        strip(0,.512,.856,.52,.856,.057)
        dep+=.0007
        for i in range(16):
            u=.097+i*.0539
            strip(paper,u,.41,u+.011,.41,.043)
        for i in range(6):strip(3,.44+i*.029,.609,.448+i*.029,.609,.025)
        for i in range(6):strip(3,.48-i*.035,.33-i*.031,.546+i*.035,.33-i*.031,.005)
    if no==2:
        branch=[(.041,.261),(.218,.427),(.312,.583),(.53,.61),(.712,.756),(.846,.818)]
        for i,(a,b) in enumerate(branch[:-1]):
            c,d=branch[i+1];strip(0,a,b,c,d,.022-i*.004)
            for j in range(4):
                k=rng.uniform(.067,.943)
                x0,y0=mix(a,c,k),mix(b,d,k)
                x1,y1=x0+rng.uniform(.022,.114),y0+rng.uniform(-.166,.13)
                strip(0,x0,y0,x1,y1,.004)
                dep+=.00014
                for t in range(15):
                    s=rng.uniform(.01,.024)
                    circle(rng.choice([paper,paper,7,8]),x1+rng.gauss(0,.023),y1+rng.gauss(0,.033),s,s*1.7,9)
        # A torn edge breaks up the blocks of the blossom print.
        dep+=.00031
    if no==1:
        dep+=.00051
        shape(1,[(.388,.337),(.388,.51),(.447,.58),(.589,.58),(.649,.51),(.649,.337)])
        dep+=.00048
        for i in range(5):
            u=.426+i*.044
            strip(paper,u,.436,u+.009,.436,.071)
        for z0,sz in [(.547,.177),(.663,.143),(.732,.128)]:
            dep+=.000214
            shape(1,[(.516-sz,z0+.031),(.516-sz*.791,z0+.031),(.516-sz*.195,z0+.094),(.516+sz*.203,z0+.094),(.516+sz*.808,z0+.031),(.516+sz,z0+.031),(.516+sz*.872,z0),(.516-sz*.872,z0)])
            dep+=.00036
            strip(3,.516-sz,z0+.021,.516+sz,z0+.021,.004)
            for i in (-1,1):strip(4,.516+sz*.772*i,z0+.021,.516+sz*1.024*i,z0+.046,.005)
    dep+=.00067
    for _ in range(111):
        u=rng.random();v0=rng.uniform(.029,.298)
        strip(rng.choice([paper,2,3,4]),u,v0,min(u+rng.uniform(.009,.087),1.),v0+rng.uniform(-.002,.002),rng.uniform(.00047,.0031))
    g.done('套色 / '+heading,where)
    box1=Mesh();box(box1,'wg_ledge',x-.024,y,z-height*.5-.164,.049,width+.014,.216)
    box1.done('展签 / '+heading,where)
    txt(where,heading,'#38373b',x-.055,y,z-height*.5-.142,.079,'msyhbd.ttc')
    txt(where,'套色木刻    /    '+str(no+1).zfill(2)+'     ·     山水之间     武汉    珞珈山','#595a5f',x-.055,y,z-height*.5-.204,.0368)
def installation(where):
    g=Mesh()
    for i,heading in enumerate(['湖畔 · 六时','樱顶 · 十时','花枝 · 三月']):
        monoprint(where,i,3.682,[9.96,6.181,2.303][i],1.86,2.822,1.49,heading)
    for d in (-5.92,-10.21):
        box(g,'wg_white',-1.64,d,1.655,.289,3.331,3.31)
        box(g,'wg_yellow',-1.64,d+1.681,1.656,.29,.032,3.318)
        box(g,'#202124',-1.47,d,1.56,.078,1.29,1.884)
        box(g,'paper',-1.422,d,1.56,.019,1.243,1.831)
    box(g,'wg_white',6.526,-6.31,1.617,.497,5.17,3.234)
    box(g,'wg_yellow',6.526,-3.709,1.617,.496,.047,3.235)
    box(g,'#302e28',6.254,-6.81,1.71,.055,1.585,1.654)
    box(g,'paper',6.22,-6.81,1.71,.023,1.523,1.596)
    txt(where,'山     水     之     间','wan_ink',6.25,-4.73,2.32,.158,'msyhbd.ttc')
    txt(where,'WUHAN     /     LAKE  &  HILL','wan_ink',6.25,-4.73,2.116,.076)
    for i in range(17):box(g,'wan_plinth',6.25,-4.79,1.86-i*.032,.005,1.152 if i%6!=5 else .736,.01)
    box(g,'wg_yellow',-.21,-3.871,.002,10.2,.049,.004)
    box(g,'wg_yellow',3.22,-7.705,.002,.052,7.68,.004)
    for y in (-9.433,-3.16):
        box(g,'walnut',-.014,y,.421,3.15,.607,.071)
        for x in (-1.339,1.28):box(g,'walnut',x,y,.207,.128,.54,.412)
    for i in range(10):
        p=pos(-4.669+i*.473,-2.348,0)
        g.cylinder('wan_ink',p,p+Z*.014,.109,14)
        g.cylinder('wan_ink',p,p+Z*.425,.017,10)
        if i:g.cylinder('wan_ink',old,p+Z*.385,.005)
        old=p+Z*.385
    g.done('折返展墙 / 展签与观众席',where,edge=.003)
def visitors(where):
    for i,x,y,phase in [(4,-4.272,5,.34),(0,-3.091,10,.329)]:
        # Each foot lands on a real tread. Positive progression travels north.
        yy,zz=walking[y]
        path=actors.Steps([(yy-pt[0],pt[1]-zz)for pt in walking[:y+1][::-1]]+[(yy+.59,-zz),(yy+1.16,-zz)],.334)
        path.pin=True;path.midshift=True;path.lip=.023
        students.person(where,i,pos(x,yy,zz),theta,move='stairs',period=14.67,rate=1,path=path,phase=phase)
    students.person(where,6,pos(2.161,3.224),ang+pi*.492,move='stand',lod=1,pack=False,rate=1,look=lambda f:(-.092+.149*smooth((f-29)/37),.044+.197*smooth((f-18)/38)))
    students.person(where,12,pos(1.369,1.904),ang+pi*.619,move='stand',gesture='strap',lod=1,pack=True,rate=1,look=lambda f:(-.192+.334*smooth((f-21.)/45),.152-.219*smooth((f-9.)/32)))
    students.passing(where,3,pos(.423,4.811),pos(.113,1.693),lod=1,period=14.41,phase=.24,rate=1,look=lambda f:(-.241*sin(.0471*f),.087))
    for i,x,y,d,obs in [(7,5.158,-6.278,pi/2,.044),(8,5.056,-8.19,pi/2,.022),(2,-3.116,-4.946,pi/2,-.317),(1,-3.157,-10.141,pi/2,.069),(11,7.05,-11.02,2.757,-.23)]:
        students.person(where,i,pos(x,y),ang+d,move='stand',gesture='strap' if i in (1,7) else '',lod=1,rate=1,phase=.13*i,look=lambda f:(obs+.154*sin(f*.04121+i),.043))
def take(c):
    import west
    cine.sky('afternoon',az=-145.6,alt=40.5,sun=3.648,fill=1.268,ex=1.103)
    where=layer('万林艺术博物馆 / 二层临展')
    wn.build(where);west.vista(layer('窗外 / 三月',where),True)
    west.yard(layer('北广场',where))
    tracklights(layer('轨道灯与玻璃后的天光',where))
    installation(layer('山水之间 / 本片原创版画',where))
    visitors(layer('演员 / 看画',where))
    unit.track(c,pos(.849,13.78,1.641),pos(.523,12.139,1.626),pos(.651,4.27,1.648),pos(.743,3.804,1.651),24.35,3.51,focus=(8.74,7.17))
