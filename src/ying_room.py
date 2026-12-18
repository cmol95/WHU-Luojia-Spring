"""樱园两开间样间。楼层和窗洞共用 dorm.wing 的控制点。
窗内的陈设依据武大 2016 修缮竣工照片，床品、学习用品和晾晒物为住用推演。
坐标由窗台正中向室内为 +Y，摄影机朝南时，画面左手是 +X。
"""
from geo import *
import ornament,kit,furnish,cine,mats
from unit import track
WOOD='rosewood'
RAIL=('3b2823',.368,.257)
WIN=('73332f',.307,.111)
SILL=('e3dcd1',.372,.085)
SILVER=('b8bbb7',.324,.79)
WHITE=('edece5',.38,.08)
def sashes(g,x,y,z,w,h,angles):
    ornament.redwindow(g,x,y,z,w,h,angles,m=WIN,dressed=True,glass='glass',divisions=(.23,.39,.80))
    sw=(w-.08)/2-.006;sh=h-.085
    for i,angle in enumerate(angles):
        side=1-2*i;q=rotz(-side*angle)
        origin=v(x+(i-.5)*(sw+.006)-side*sw*.5,y+.023,z)
        def at(u,d,h):return origin+q@v(side*u,d,h)
        for s in [-1,1]:
            # Upper and lower muntins divide the short lights, never the two central ones.
            fraction=.23 if s<0 else .20
            g.box(WIN,at(sw*.5,0,s*(sh*(.5-fraction*.5)-.018)),(.025,.031,sh*fraction-.06),q)
            g.cylinder('brass',at(.008,.023,.32*sh*s-.044),at(.008,.023,.32*sh*s+.044),.0064,10)
        g.box('bronze',at(sw-.022,.03,-.125),(.028,.011,.147),q)
        g.cylinder('brass',at(sw-.022,.033,-.083),at(sw-.022,.071,-.083),.0093,12)
        g.tube('brass',curve([at(sw-.022,.056,-.083),at(sw-.022,.074,-.087),at(sw-.022,.078,-.117),at(sw-.027,.073,-.184)],3),.0073,9)

def finish(g,h):
    left,right=-1.504,4.678
    paint=cleanwall()
    holes=[(x-.64,x+.64,.715,2.376) for x in [0.,3.174]]
    ornament.panel(g,paint,left,right,.369,0,2.976,holes,.023)
    for x in (0.,3.174):
        for s in (-1,1):g.box(paint,(x+s*.65,.25,1.543),(.022,.273,1.689))
        g.box(paint,(x,.25,2.384),(1.292,.272,.017))
        g.box(SILL,(x,.301,.695),(1.387,.445,.045))
        g.box(WOOD,(x,.241,.731),(1.285,.043,.027))
        g.box(WOOD,(x,.241,1.152),(1.294,.04,.035))
        g.box(RAIL,(x,.241,1.131),(1.292,.024,.012))
        for k in range(11):
            u=x+.12*(k-5)
            g.box(RAIL,(u,.241,.9365),(.021,.022,.39))
            g.box(WOOD,(u,.241,1.107),(.026,.026,.033))
        for k in (-1,1):
            g.box(RAIL,(x+.629*k,.24,.954),(.023,.044,.442))
            g.box('brass',(x+.629*k,.24,1.18),(.024,.044,.008))
    for x in [left,right]:
        s=1 if x<0 else -1
        g.box(paint,(x+.009*s,2.45,1.484),(.026,4.141,2.995))
        g.box(WOOD,(x+.026*s,2.45,.052),(.018,4.15,.103))
    g.box(paint,(1.588,2.44,2.972),(6.16,4.14,.022))
    g.box(WOOD,(1.588,.405,.052),(6.16,.026,.102))
    g.box('parquet',(1.588,2.44,.001),(6.155,4.14,.01))
    # Split AC return and lintel trim. Deliberately no indoor unit on the brick facade.
    g.box(paint,(1.588,.45,2.865),(6.16,.14,.23))
    g.box(WHITE,(1.588,.522,2.881),(1.241,.019,.134))
    for j in range(15):g.box(('#c3beb2' if j%2 else '#575653'),(1.588,.532,2.837+j*.0068),(1.181,.007,.0038),Q(X,-.45))
    for j in range(7):g.box(WHITE,(1.588+(j-3)*.192,.535,2.885),(.007,.009,.106))
    for x in [-1.,.98,1.285]:
        g.box(WHITE,(x,.403,.99),(.086,.027,.086))
        for s in (-1,1):
            for z,a in [(.018,0),(-.018,-.518)]:
                h.box('#454443',(x+.009*s,.417,.99+z),(.0028,.002,.0095),Q(Y,s*a))
        h.box('#454443',(x,.417,.988),(.003,.002,.0095))
def bed(where,origin,q,x=3.488,y=1.129):
    g=Mesh();d=Mesh();r=random.Random(119)
    p=origin+q@v(x,y,0)
    for s in (-1,1):
        for t in (-1,1):
            g.box(WOOD,(s*.986,t*.462,.213),(.071,.071,.415))
            g.box(RAIL,(s*.986,t*.462,.024),(.074,.074,.038))
        g.box(WOOD,(0,s*.46,.324),(2.042,.054,.152))
        g.box(WOOD,(0,s*.49,.36),(1.911,.019,.017))
        g.box('bronze',(0,s*.49,.331),(1.905,.008,.0038))
    g.box(WOOD,(0,0,.382),(2,.94,.038))
    # Carved headboard adjacent to the left reveal in the 2016 sample room.
    for side,z in [(1,.91),(-1,.455)]:
        g.box(WOOD,(.99*side,0,.465+(z-.465)/2),(.06,1.,max(z-.377,.098)))
        for t in (-1,1):g.box(WOOD,(side*.99,t*.456,.024+z/2),(.08,.079,z))
        g.box(WOOD,(.99*side,0,z+.034),(.079,1.009,.054))
    g.box(('tint',WOOD,1.26),(.955,0,.728),(.019,.798,.289))
    g.box(RAIL,(.95,0,.874),(.028,.798,.036))
    for k in range(-8,9):
        u=k*.045
        g.box(WOOD,(.932,u,.877),(.01,.03,.03),Q(X,pi*.25))
        g.ball('#986c46',(.926,u,.877),(.003,.006,.006),10,5)
    for j in range(2):
        g.box(WOOD,((j-.5)*.945,.431,.161),(.918,.04,.223))
        g.box('bronze',((j-.5)*.945,.466,.199),(.121,.022,.01))
    g.done('榫木低床 / 几何纹床屏与床下抽屉',where,p,q,edge=.0047)
    blue=furnish.linen('adc4cd',.072);cham=furnish.linen('f1eee6',.09);hem=furnish.linen('628c92',.071)
    k=kit.softcase(d,cham,(0,0,.471),(.998,.493,.078),r,0)
    d.tube(cham,[k(a,.34) for a in np.linspace(0,tau,101)],.004,8)
    pillow=kit.softcase(d,blue,(.73,-.021,.612),(.211,.347,.066),r,0)
    d.tube(cham,[pillow(a,0) for a in np.linspace(0,tau,75)],.004,8)
    pillow=kit.softcase(d,cham,(.696,.023,.742),(.183,.324,.068),r,0)
    d.tube(hem,[pillow(a,0) for a in np.linspace(0,tau,71)],.003,8)
    # Duvet folds over the near side, with a turned-back cuff, piping and stitched selvedge.
    def skin(t,u):
        x=-.964+1.353*t-.076*u*t+.024*sin(9.16*u+.3)*t
        y0=u*1.221-.463
        a=max(0,y0-.411)
        droop=1-exp(-a/.098)
        y=min(y0,.411)+.178*droop+.026*sin(22*t+u*5.51)*droop+.022*sin(5.69*t)*u
        z0=.604+.02*sin(15*t+3.31*u)+.023*cos(4.79*t-7.2*u)+.014*sin(22.36*u+4.3*t)
        z0+=.051*bell(t-.854+.053*u,.073)+.027*bell(t-.58+u*.205,.054)+.005*sin(48.5*t+18.1*u)*cos(17.16*u)
        # Compression below the folded summer quilt. Turn down the short
        # edges over a rounded, quilted return rather than a zero-thickness flap.
        load=smooth((.519-y)/.085)*smooth((.456-t)/.116)
        z0=mix(z0,.599+.004*cos(7.237*u)-.003*t,load)
        fall=.032*(bell(t,.024)+.77*bell(1-t,.032))
        return v(x,y,z0-a*.826+.039*droop-fall)
    def under(t,u):return skin(t,u)+v(0,.002,.006)
    for l,w,m in [(0,.831,blue),(.831,.845,hem),(.845,.865,blue),(.865,1,cham)]:
        d.grid(m,[[skin(t,u) for u in np.linspace(0,1,72)]for t in np.linspace(l,w,max(3,round((w-l)*124)))],False,True,True)
    def backing(t,u):
        u0=skin(t,u);k=smooth((u-.693)/.114)
        return u0-v(0,.034*k,(.048-.022*k)*(.65+.35*sin(pi*t)))
    d.grid(cham,[[backing(t,u) for u in np.linspace(0,1,69)]for t in np.linspace(0,1,117)],False,True,False)
    for a in (0,1):
        d.grid(blue,[[mix(skin(a,u),backing(a,u),t)+X*((2*a-1)*.012*sin(pi*t)) for u in np.linspace(0,1,76)] for t in np.linspace(0,1,9)])
        d.grid(blue,[[mix(skin(t,a),backing(t,a),u)+Y*((2*a-1)*.014*sin(pi*u)) for t in np.linspace(0,1,121)] for u in np.linspace(0,1,7)])
    d.tube(hem,[under(t,.998) for t in np.linspace(0,1,106)],.0045,8)
    for t in [.861,.995]:d.tube(cham,[under(t,u) for u in np.linspace(0,1,74)],.0069,10)
    k=kit.softcase(d,furnish.linen('557c84',.035),(-.663,-.003,.656),(.261,.424,.059),r,0)
    d.tube(hem,[k(a,0) for a in np.linspace(0,tau,103)],.005,8)
    k=kit.softcase(d,furnish.linen('95b2b1',.043),(-.67,-.021,.768),(.245,.411,.056),r,0)
    d.tube(cham,[k(a,-.18) for a in np.linspace(0,tau,104)],.005,8)
    d.done('水洗棉 / 床笠、双色折被与枕芯',where,p,q)
    b=Mesh();b.box(WOOD,(.807,.793,.03125),(.373,.407,.0505));b.box(WOOD,(.807,.793,.342),(.413,.447,.571));b.box(WOOD,(.807,.793,.627),(.447,.476,.033))
    for i in range(2):
        b.box(WOOD,(.584,.793,.441-i*.235),(.028,.409,.228))
        b.ball('brass',(.557,.793,.487-i*.235),.014)
    b.done('床头柜',where,p,q,edge=.004)
def work(where,origin,q,shelves):
    f=Mesh();d=Mesh()
    f.box(WOOD,(.133,.98,.729),(1.764,.804,.048))
    f.box(WOOD,(.133,.604,.563),(1.711,.046,.289))
    for s in (-1,1):
        for t in (-1,1):
            f.box(WOOD,(.133+s*.834,.974+t*.356,.363),(.061,.064,.709))
            f.box(RAIL,(.133+s*.834,.974+t*.356,.034),(.067,.068,.056))
        f.box(WOOD,(.133+s*.835,.98,.615),(.037,.723,.174))
        f.box(WOOD,(.133+s*.835,.98,.161),(.041,.672,.064))
    f.box(WOOD,(-.42,.987,.375),(.483,.682,.662))
    for j in range(3):
        u=.611-.21*j
        f.box(WOOD,(-.42,1.335,u),(.475,.037,.202))
        f.box('bronze',(-.42,1.38,u+.037),(.155,.014,.012))
        for side in (-1,1):f.box('brass',(-.42+side*.065,1.365,u+.037),(.013,.027,.013))
    f.box(WOOD,(.352,1.335,.643),(1.016,.041,.113))
    f.box('bronze',(.352,1.375,.643),(.169,.016,.009))
    shelves(f,(-.529,.832,.765),.375,21,depth=.218)
    # Dovetailed chair crest and a cushioned seat.
    a=rotz(.217);p=v(.346,1.634,0)
    def at(x,y,z):return p+a@v(x,y,z)
    f.box(WOOD,at(0,0,.435),(.443,.421,.035),a)
    for s in [-1,1]:
        for t in [-1,1]:f.beam(WOOD,at(s*.19,t*.184,.01),at(s*.17,t*.167,.441),.03,.03)
        f.beam(WOOD,at(s*.17,.164,.424),at(s*.173,.218,.897),.034,.034)
    f.box(WOOD,at(0,.181,.544),(.354,.032,.048),a)
    for k in range(-4,5):f.beam(WOOD,at(k*.036,.181,.549),at(k*.036,.218,.841),.013,.019)
    f.box(WOOD,at(0,.223,.861),(.398,.034,.082),a@Q(X,-.116))
    chair=Mesh();kit.softcase(chair,furnish.linen('a7b5ad',.063),(0,0,.463),(.209,.184,.023),random.Random(29),1)
    chair.done('书椅软垫',where,origin+q@p,q@a)
    # A closed problem set, cloth bookmark, thermal bottle, tablet and stationery.
    for k in range(3):
        u=v(.769-.014*k,1.138,.767+k*.029)
        col=['#485d62','#ddd3ba','#546e91'][k]
        f.box(col,u,(.231,.266,.027),-.019-.081*k)
        f.box('paper',u+Y*.005,(.225,.262,.021),-.019-.081*k)
    f.box('#aa6152',(.758,1.261,.818),(.015,.127,.0016),.114)
    f.done('南窗书桌 / 黄铜拉手、书档和木椅',where,origin,q,edge=.003)
    # Cool screen reflections and a low-contrast study note. No brands.
    g=Mesh();r=random.Random(39);graphite=('363c41',.39,.4)
    g.box(SILVER,(0,0,.007),(.344,.233,.013))
    g.box(graphite,(0,-.039,.013),(.322,.13,.003))
    g.box(('a3a6a1',.369,.546),(0,.075,.0141),(.122,.072,.001))
    for j in range(6):
        for i in range(15):
            if j==5 and 4<i<10:continue
            g.box(('262a2e',.465,.25),(.021*(i-7),.02*j-.091,.016),(.0191,.0178,.0031))
    g.box('#30343a',(0,.009,.016),(.098,.0178,.0031))
    open_lid=(bpy.context.scene.get('樱园·镜号',28)==28)
    b=Q(X,.249 if open_lid else -pi*.5)
    def top(x,y,z):return v(0,-.107,.014 if open_lid else .026)+b@v(x,y,z)
    g.box(SILVER,top(0,0,.112),(.344,.006,.224),b)
    g.box('#2a3034',top(0,.0036,.113),(.342,.002,.221),b)
    g.box(('light','5c7587',.639),top(0,.005,.114),(.332,.001,.2),b)
    g.box(('light','dfe7ea',.821),top(.021,.006,.119),(.217,.001,.165),b)
    g.box('#7c969d',top(.02,.007,.178),(.142,.0006,.005),b)
    for j in range(11):
        l=r.uniform(.077,.178);g.box('#8f9d9c',top(.111-l/2,.007,.161-j*.01),(l,.0006,.0024),b)
    for k in range(4):g.box(('#c87a55','#a6bdd0','#dbd3a7','#c0c8cc')[k],top(.147,.007,.195-k*.018),(.011,.001,.012),b)
    for k in range(10):g.ball('#aeb5bb',top(.073-.0143*k,.007,.024),(.005,.001,.005),9,5,b)
    g.done(('午课前 / ' if open_lid else '早课 / 合盖的')+'十五寸笔记本电脑',where,origin+q@v(.167,1.069,.754),q@rotz(-.087),edge=.00095)
    # Cantilevered task lamp and power lead down the wall.
    d.lathe(WHITE,(.879,.786,.754),[(.089,0),(.09,.009),(.089,.015),(.082,.019),(.042,.02)],36)
    d.cylinder(('829b9a',.326,.184),(.88,.761,.765),(.88,.761,1.368),.013,22)
    d.cylinder(SILVER,(.88,.761,1.337),(.88,.761,1.364),.016,20)
    a=v(.883,.761,1.367);b=v(.541,.968,1.355)
    d.beam(WHITE,a,b,.027,.019)
    d.beam(('light','ffecd3',2.13),a-Z*.008,b-Z*.008,.018,.013)
    d.ball(WHITE,b,.0138)
    d.tube(WHITE,curve([(.886,.717,.769),(.829,.594,.762),(.838,.518,.75),(.991,.52,.833),(.984,.471,.987)],9),.0032,9)
    d.box(WHITE,(.984,.439,.986),(.045,.056,.058))
    d.lathe(furnish.ceramic('659995'),(-.277,.86,.753),[(.031,0),(.033,.007),(.033,.174),(.027,.184),(.026,.201)],37)
    d.cylinder(SILVER,(-.277,.86,.943),(-.277,.86,.957),.028,26)
    d.cylinder(WHITE,(-.277,.86,.955),(-.277,.86,.975),.031,30)
    d.done('床头阅读灯 / 充电线、随手杯',where,origin,q,edge=.00075)

def cleanwall():
    m,n=mats.make('暖瓷 / 乳胶漆细滚筒','eeeae1')
    coord=n.coord()
    broad=n.noise(coord,1.7,4,.453)
    tint=n.mix('e6e4da','f4f3eb',n.ramp(broad,.18,.813))
    n.output(n.pbr(tint,.771,nrm=n.bump(n.noise(coord,301,3,.556),.00024,.33)))
    return m
def fit(where,origin,q,shelves):
    mats.scans[WOOD]=('american_walnut_veneer','bb8473',.839,.381,.00032,False,False,.676,.916)
    g=Mesh();h=Mesh();finish(g,h)
    for i,x in enumerate([0,3.174]):
        g.cylinder('bronze',(x-1.033,.55,2.644),(x+1.033,.55,2.644),.012,18)
        for s in (-1,1):
            g.ball('brass',(x+s*1.041,.55,2.644),.023,16,8)
            g.cylinder('bronze',(x+s*.996,.55,2.644),(x+s*.996,.39,2.644),.009,12)
            furnish.curtain(where,origin+q@v(x+s*.825,.55,2.572),s,.366+.049*i,1.775 if not i else 1.802,'e7e2d9' if s==1 else 'eae9de',31+i*31+int(s*12),.034)
    g.done('粉刷墙面、窗揭、矮木护栏和回风口',where,origin,q,edge=.0028)
    h.done('五孔面板 / 插口',where,origin,q)
    work(where,origin,q,shelves)
    collage(where,origin,q)
    bed(where,origin,q)
    # The other occupant's bed / desk continue around the reverse field.
    bed(where,origin+q@v(2.416,5.478,0),q@rotz(pi),x=2.824,y=1.78)
    cine.light('天花 / 暖白反照','AREA',origin+q@v(1.584,1.672,2.85),'fff5ed',13.2 if bpy.context.scene.get('樱园·镜号')==28 else 29.1,(3.561,1.05),look=origin+q@v(1.382,.574,.921)).visible_glossy=False
def noon(c,where,local,tshirt,hanging):
    # Two short lines at ceiling height. The two central lights stay visibly open.
    g=Mesh()
    for a,b in [(-1.113,.153),(1.163,2.392)]:
        g.cylinder(SILVER,local(a,.934,2.487),local(b,.934,2.487),.011,20)
        for x in (a+.023,b-.023):
            g.cylinder(WHITE,local(x,.934,2.488),local(x,.934,2.962),.008,15)
            g.cylinder(WHITE,local(x,.934,2.934),local(x,.934,2.967),.037,18)
            g.cylinder(SILVER,local(x,.934,2.46),local(x,.934,2.532),.019,15)
    g.done('不锈钢晾杆 / 顶托',where,edge=.001)
    tshirt(where,local(-.724,.934,2.481),.672,'e5ded5',34,.935)
    tshirt(where,local(1.638,.934,2.481),-.258,'bbccdb',31,.987)
    hanging(where,2.114,.934,2.484,'8faeb0',.277,0.,71)
    hanging(where,-.168,.934,2.484,'ede5d8',.269,0.,75)
    cine.light('晌午 / 深处回填','AREA',local(1.02,3.531,2.517),'edf6ff',9.4,3.41,look=local(.5,.77,1.565)).visible_glossy=False
    for x in (0,3.174):
        cine.light('日光 / 天井散射','AREA',local(x,-.232,1.69),'d9ebff',56.5,(1.12,1.36),look=local(x+.284,2.04,.541)).visible_glossy=False
    cine.light('云隙 / 南窗斜映','AREA',local(1.276,-1.821,2.902),'ffdfaa',1928.1,.213,look=local(4.669,1.51,1.165)).visible_glossy=False
    cine.light('云隙 / 书页反照','AREA',local(-.958,-1.51,2.781),'ffe1b6',314.1,.152,look=local(.592,1.113,.721)).visible_glossy=False
    track(c,local(.828,4.198,1.339),local(1.129,4.089,1.314),local(1.627,.786,1.414),local(1.643,.788,1.362),20.121,3.554,focus=(local(1.77,.935,1.74),local(1.70,.893,1.62)))
def collage(where,origin,q):
    """Only prints from our own render. The paper and cord are free of the shirt's motion envelope."""
    f=Mesh();d=Mesh();r=random.Random(6208)
    def twine(t):return v(1.62+.469*t,.428+.014*(1-t*t),1.433-.101*(1-t*t)-.021*t)
    f.tube(('b59a7d',.86,.02),[twine(u) for u in np.linspace(-1.,1.,47)],.0019,9)
    for s in (-1,1):
        p=twine(s)
        f.cylinder('brass',(p.x,.389,p.z),p+Y*.005,.006,9)
        f.ball('brass',p+Y*.005,.0093)
    for i,(u,a,name) in enumerate([(-.688,-.117,'S43'),(-.239,-.064,'S12'),(.215,.074,'S19'),(.688,.231,'S05')]):
        p=twine(u)+Y*.004;turn=Q(Y,a)@Q(X,.116+(1-abs(u))*.113)
        ctr=p+turn@v(0,0,-.0672)
        f.box(('f7f5ed',.773,0),ctr,(.171,.0021,.145),turn)
        f.box('oak',p+Y*.006,(.011,.012,.047),Q(Y,-.113+u*.059))
        f.cylinder('iron',p+v(-.007,.013,.0),p+v(.007,.013,.0),.0027,7)
        g=Mesh();m,n=mats.make('樱园随印 / '+name,'e1ded2')
        n.output(n.pbr(n.tex(DATA/'props'/'ying'/(name+'.png'),box=False).outputs[0],.354))
        g.face(m,[v(dx,.0017,dz+.0121) for dx,dz in ((.076,-.051),(-.076,-.051),(-.076,.051),(.076,.051))])
        g.uv=[(.19,0.),(.813,0.),(.813,1.),(.19,1.)]
        g.done('日常采样 / '+name,where,origin+q@ctr,q@turn)
        for k in range(5):
            dx=.031-.015*k
            f.box('#696058',ctr+turn@v(dx,.0019,-.056),(.009,.0011,.0038),turn)
    f.done('一根麻绳 / 燕尾夹与四张校园随拍',where,origin,q,edge=.00048)
    # Canvas tote on the far bedside wall.
    d.box('oak',(4.645,1.957,1.293),(.031,.084,.081))
    d.cylinder('brass',(4.65,1.957,1.294),(4.574,1.957,1.294),.014,15)
    d.ball('brass',(4.569,1.957,1.294),.019,13,7)
    cm=furnish.linen('f0e6d2',.098);ed=furnish.linen('355562',.062)
    def point(t,u):
        y=.187*kit.spow(cos(u),.522)*(.909+.091*sin(t*pi))
        x=.047*kit.spow(sin(u),.74)+.012*sin(y*55.6+3*t)+.006*sin(y*94.74-t*6.84)
        return v(4.554+x,1.95+y,1.006-.369*t+.011*cos(u*6.73)+.022*cos(u*4.26)*t)
    d.grid(cm,[[point(t,u) for u in np.linspace(0,tau,83,endpoint=False)] for t in np.linspace(0,1,48)],True,True,True)
    for t in (.036,.86,.98):
        d.tube(ed,[point(t,u) for u in np.linspace(0,tau,91)],.004,8)
    for sign in (-1,1):
        half=[v(4.554+.042*sign,1.957+.098*sin(t),1.004+.291*cos(t)) for t in np.linspace(-pi*.5,pi*.5,47)]
        d.grid(ed,[[p-X*.009,p+X*.009] for p in half])
    d.done('帆布袋 / 挂钩',where,origin,q)
