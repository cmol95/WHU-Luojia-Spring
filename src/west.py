"""西区 / 下午从落英湖到文理学部总馆。"""
from geo import *
from campus import wg
import unit,cine,mats,garden,geoscene as site,wanlin as wn,students,slope
from wanlin import U,T,R,O,local,w,h
def flank(y):return -29.33+.589*(-27.-max(y,-39.444))
def plaza_x(y):
    return flank(y) if y<=-27. else -29.33-(y+27.)*.86246 if y<=-18 else -37.1-.29*(y+18) if y<=-8 else -40.-.79*(y+8)
def area(x,y):
    return ((x-O.x)*U.x+(y-O.y)*U.y),((x-O.x)*T.x+(y-O.y)*T.y)
def height(x,y):
    i,j=area(x,y)
    target=h-.192
    if j< -27.04:target-=min(3.042,.258*(-27.04-j))
    target-=clamp((plaza_x(j)-i)*.38,0,5.23)
    f=clamp(min((i+82)/18,(27.-i)*.091,(79.-j)*.104,(j+59.)*.067))
    return mix(wg.height(x,y),target,f)
def terrain(X,Y,z):
    u,t=area(X,Y)
    side=np.where(t<=-18,np.where(t< -27.,-29.33+.589*(-27.-np.maximum(t,-39.444)),-29.33-(t+27.)*.86246),np.where(t<=-8,-37.1-.29*(t+18),-40.-.79*(t+8)))
    s=h-.239-np.clip(.266*(-26.64-t),0,3.05)-np.clip((side-u)*.38,0,5.25)
    f=np.clip(np.minimum(np.minimum((u+82)/18,(27.-u)*.091),np.minimum((79.-t)*.104,(t+59.)*.067)),0,1)
    return z+(s-z)*f
def vista(where,interior=False):
    site.ground(where,(-164,-247),span=1037,res=1,detail=107,adjust=terrain)
    site.buildings(where,origin=(-150,-266),radius=880,skip=('w103752732',) if interior else ('w103752732','r19725659'),detail=209)
    if not interior:
        import main_library
        main_library.build(layer('总馆 / 南端借景',where),detail=False)
    def cut(x,y):
        i,j=area(x,y)
        return -82<j<69.5 and -98<i<22
    site.roads(where,origin=(-145,-250),radius=540,exclude=cut,height=height,detail=75)
    site.population(layer('远树与落英湖',where),(-166,-237),683,lod3=71,lod4=263,cut=cut,wind=False)
    if interior: return
def yard(where):
    g=Mesh();r=Mesh();b=Mesh()
    rng=random.Random(74363)
    # Top landing and two flights. Pavement edges follow the map and the drone view.
    q=[local(plaza_x(i),i) for i in [-27.,-18.,-8.,19.,27.]]+[local(-62,66),local(-11,69),local(14,28),local(19,-16),local(18,-27.)]
    g.extrude('joint',[p-Z*.063 for p in q],-Z*.715)
    colour=[('tint','granite',i) for i in (.751,.79,.85,.91,.97,1.04,1.11)]
    for row in range(118):
        j=-27+.61*row;left=plaza_x(j);right=18.-max(j+13,0)*.311
        if j>27:left=-61.
        for i in range(65):
            x=left+1.221*i
            if x>=right:break
            width=min(right-x,1.221)
            if j>4 and x>-10 and x<10 and j<22:continue
            r.box(rng.choice(colour),local(x+width*.5,j+.305,-.0448),(width-.008,.602,.0896),R)
    # Every tread ends at the ramp. No triangular overhang above the landing.
    for index,(deep,sz,x1,x2,half) in enumerate([(27.,.381,-18.85,-8.53,2.14),(34.62,.402,3.7,-11.84,2.914)]):
        for no in range(12):
            z=-index*1.512-no*.126
            y0=-deep-sz*no;y1=y0-sz
            a1=mix(x1,x2,no/12);a2=mix(x1,x2,(no+1)/12)
            for l0,l1,r0,r1 in [(flank(y0),flank(y1),a1-half,a2-half),(a1+half,a2+half,14.91,14.91)]:
                n=round((r0-l0)/1.17)
                for i in range(n):
                    def point(t,y):
                        u=(y-y0)/(y1-y0)
                        return local(mix(mix(l0,l1,u),mix(r0,r1,u),t),y,z)
                    pts=[point(t,y) for t,y in [(i/n+.0018/n,y0),((i+1)/n-.0018/n,y0),((i+1)/n-.0018/n,y1),(i/n+.0018/n,y1)]]
                    b.extrude(rng.choice(colour),pts,-Z*.254)
                    d0=pts[-1]
                    b.extrude(('tint','riser',1.022),[q-T*.002-Z*.014 for q in pts[-2:]]+[q-T*.002-Z*.154 for q in pts[-2:][::-1]],T*.017)
                    if i%5==2 and no%4==1:
                        org=point((i+.5)/n,y1)-T*.008-Z*.067
                        b.box('wan_plinth',org,(.214,.013,.077),R)
                        b.box('steel',org-T*.01,(.176,.012,.049),R)
        y0=-deep-12*sz;y1=-34.62 if index==0 else -50.34
        for i in range(33):
            pts=[local(mix(flank(y),14.91,t),y,-(index+1)*1.512) for t,y in [(i/33,y0),((i+1)/33,y0),((i+1)/33,y1),(i/33,y1)]]
            b.extrude(rng.choice(colour),pts,-Z*.455)
        def walk(t,dx):return local(mix(x1,x2,t)+dx,-deep-t*sz*12,-(index+t)*1.512)
        for i in range(24):
            pts=[walk(t,off)for t,off in [(i/24,-half),((i+1)/24,-half),((i+1)/24,half),(i/24,half)]]
            b.extrude(('tint','limestone',.927),pts,-Z*.224)
            for j in (-half+.097,half-.097):
                b.extrude('granite',[walk(t,off)+Z*.0011 for t,off in [(i/24,j-.059),((i+1)/24,j-.059),((i+1)/24,j+.059),(i/24,j+.059)]],-Z*.006)
    g.done('万林 / 抬高的广场基座',where)
    r.done('浅灰板石 · 雨后的接缝',where)
    b.done('两折踏步和斜坡',where,edge=.004)
    g=Mesh()
    for k in range(2):
        prev=None
        for i in range(289):
            y=-27.-i*.045;z=max(-3.024,min(0,(y+27)*.330709) if y>=-31.572 else (-1.512 if y>=-34.62 else -1.512+(y+34.62)*.313433))
            x=flank(y) if k==0 else 14.91
            g.cylinder('wan_plinth',local(x,y,z-.216),local(x,y,z+1.026),.013,6)
            edge=local(x,y,z+1.034)
            if i:
                g.beam('wan_plinth',prev,edge,.059,.078)
                g.extrude('joint',[prev-Z*1.03,edge-Z*1.03,edge-Z*1.923,prev-Z*1.923],U*.121)
            prev=edge
    ring=w(-146.11,-228.28)
    g.cylinder('wan_plinth',ring-Z*.16,ring+Z*.104,2.103,63)
    g.cylinder('#4a3826',ring+Z*.103,ring+Z*.12,1.936,63)
    for i in range(120):
        a=ring+polar(tau*i/120,2.02,.11)
        g.cylinder('wan_plinth',a,a+.49*Z,.014,6)
    g.ring('wan_plinth',ring+Z*.61,Z,2.027,.024,84,8)
    for side in [0,1]:
        y=-27.
        for i in range(56):
            y1=y-.24;z=min(0.,(y+27.)*.33) if y> -31.572 else max(-3.024,-1.512+min(0,(y+34.62)*.3134328))
            x=flank(y)+.042 if side==0 else 14.87
            x1=flank(y1)+.042 if side==0 else 14.87
            g.extrude('wan_plinth',[local(x-.083,y,z+.048),local(x1-.083,y1,z-.024),local(x1-.083,y1,z-2.6),local(x-.083,y,z-2.6)],U*.168)
            y=y1
    g.done('阶灯栏杆与树池',where)
    for i in range(3):
        put(garden._tree('plane',174+i,2,'spring',True,clearance=2.073),'斜窗边的梧桐',where,ring+polar(i*2.09,.723,-.13),rotz(.508+i*2.33)@Q(Y,-.171*i+.188),(.961,1.118,1.913 if i==0 else 1.691))
    for i in range(5):
        put(garden.tree('camphor' if i%3 else 'plane',51+i%2,3,wind=False),'学府路的树',where,local(14.0,-25.-i*5.72,-min(3.01,.25*i*5.72)),i*2.47,1.035)
    # A poster and bench from the north-west view. Original exhibition in this film.
    x=w(-152.76,-257.7);y=w(-158.6,-274.46);axis=(y-x).normalized();n=Z.cross(axis)
    x1=x+Z*.173;y1=y+Z*.173
    face=Mesh()
    face.extrude('#305664',[x1,x1+axis*3.3+Z*2.99,y1+Z*2.99,y1],n*.162)
    for k in range(6):
        m=mix(x,y,(k+.5)/6)
        face.box('wan_plinth',m+Z*.17,(.911,.441,.33))
    x=w(-155.1,-251.06);y=w(-160.39,-269.38)
    for i in range(7):face.beam('oak',x+n*(i*.18)+Z*.419,y+n*(i*.18)+Z*.419,.166,.106)
    for i in range(14):
        m=mix(x,y,(i+.5)/14);face.beam('wan_plinth',m+Z*.199,m+n*1.027+Z*.199,.132,.422)
    face.done('长凳与临展展板',where)
    for i in range(3):
        origin=local(-4.34-i*3.,-4.1+i*3.1,3.64 if i<2 else 2.9)
        ob=cine.light('接待区 · 漫射光','AREA',origin,'ffe6c5',334 if i!=2 else 439,4.75,look=origin-Z*3+U*.19,where=where)
        ob.visible_glossy=False
    obs=cine.light('下广场 · 北面天光','AREA',local(-11.75,-48.,8.2),'daebff',3557,28.75,look=local(-11.,-28.,-.6),where=where)
    obs.visible_glossy=False
    caption=wn.ornament.label('山水之间   /   珞珈春日小展','paper',mix(x1,y1,.57)+1.867*Z-.025*n,.74,where,fname='msyh.ttc')
    caption.rotation_mode='QUATERNION';caption.rotation_quaternion=wn.axes(axis,Z,-n)
def visit(where):
    def rising(x,y):return h+(area(x,y)[1]+27)*1.512/4.572
    for i,dy in [(0,.0),(2,-.585)]:
        def ramp0(off):
            t=1.-(3.08+off)/10.32
            pos=local(-18.85+10.32*t+dy,-27-4.572*t-.185*dy)
            pos.z=rising(pos.x,pos.y)
            return pos
        slope.passing(where,i,ramp0(dy*2.95),ramp0(4.061+dy*2.61),rising,gesture='book' if not i else '',period=13.46,phase=.713 if i else -.066,rate=1,look=lambda f:(.298*sin(.069*f),.029))
    for i,x in [(5,-22.64),(11,-23.907)]:
        students.passing(where,i,local(x,-33.1+(i==11)*.679,-1.512),local(x+4.31,-32.89+(i==11)*.679,-1.512),gesture='phone'if i==5 else '',lod=1,period=13.321,rate=1)
    for i,x,y,dx,dy,gel in [(6,-5,-12,1.2,4.44,'carry'),(15,-6.31,-11,.6,4.23,''),(12,-28,-20,4.,1.52,'book'),(13,-27,-18,3.71,1.4,''),(3,2.04,-7.94,-1.12,-4.78,''),(4,2.99,-7.02,-1.13,-4.84,''),(10,7,-11,-.61,4.93,'phone'),(9,-25.,-23.,-4.11,1.9,'')]:
        students.passing(where,i,local(x,y),local(x+dx,y+dy),gesture=gel,lod=1,phase=.13*i,period=13.52,rate=1)
def exterior(c):
    cine.sky('afternoon',az=-145.6,alt=40.5,sun=3.648,fill=1.268,ex=.436)
    where=layer('万林艺术博物馆 / 十五时');wn.build(where)
    yard(layer('广场与落英湖',where));vista(layer('图书馆西侧 / 坡地',where))
    lawn(layer('西坡与小径',where))
    visit(layer('演员 / 来看展',where))
    unit.track(c,w(-184.891,-205.042,-1.46),w(-181.452,-204.06,-1.46),w(-154.568,-252.61,9.68),w(-153.975,-252.35,9.57),31.41,5.2)
def take(c):
    if c.number==30:exterior(c)
    if c.number==31:
        import wan_gallery
        wan_gallery.take(c)
    if c.number==32:
        import main_library
        main_library.take(c)
def lawn(where):
    g=Mesh();r=random.Random(121992)
    def H0(x,y):
        return v(x,y,height(x,y))
    for i,(x0,y0,dx,dy,k,j) in enumerate([(-189,-243,-2.97,-6.71,'plane',8),(-195,-255,-4.86,-9.21,'camphor',5),(-183,-244,-.907,-4.83,'maple',6),(-216,-266,-2.35,-6.86,'ginkgo',5),(-195.4,-235,.746,5.83,'camphor',3)]):
        for t in range(j):
            x=x0+dx*t+r.uniform(-1,1);y=y0+dy*t+r.uniform(-1,1)
            if (x+213)**2+(y+269)**2<60.:continue
            pos=H0(x,y)-Z*.345
            put(garden.tree(k,23+t%2,3,wind=False),'坡间 / '+k,where,pos,r.uniform(0,tau),r.uniform(.378,.581)if i!=4 else 1.31)
    for key,w0 in [('w1443076617',3.1),('w1443076618',2.73),('w1443076623',3.73),('w1443076615',2.93)]:
        points=wg.objects[key]['xy']
        if key.endswith('6623'):points=points[3:4]+points[9:10]+points[10:11]
        site.strip(g,site.path(points,.54,height),w0,'riser',.019,.16,height,edges=True)
    org=H0(-190.3,-260.14)
    g.ball('worn',org+Z*1.471,(1.21,1.47,2.11),8,6,rotz(.571)@Q(X,.135),False)
    g.ball('cement',org+Z*.691,(1.32,1.803,1.54),7,5,rotz(-.138),False)
    for i in range(7):
        p=H0(-211+i*2.03,-266+i*3.85)
        g.cylinder('wan_plinth',p-Z*.076,p+Z*.79,.063,8);g.cylinder('wan_tint',p+Z*.79,p+Z*.927,.062,8);g.cylinder('wan_plinth',p+Z*.927,p+Z*.975,.068,8)
    rows=[]
    for y in np.linspace(-39.444,-26.927,49).tolist():
        x=flank(y)
        z=max(-3.025,min(0,(y+27)*.330709) if y>=-31.572 else (-1.512 if y>=-34.62 else -1.512+(y+34.62)*.313433))
        row=[]
        for j in range(10):
            pt=local(x-.565*j,y)
            pt.z=mix(h+z-.171,height(pt.x,pt.y)-.051,smooth(j/9.))
            row.append(pt)
        rows.append(row)
    g.grid('campus_land',rows,sm=True,flip=True)
    g.done('草坪与坡道 / 树旁景石',where)
    for i in range(38):
        y=-28.54-r.uniform(0,12.)
        x=flank(y)-r.uniform(.811,4.78)
        pp=local(x,y);pp.z=height(pp.x,pp.y)
        put(garden.tree('photinia',234+i%2,3,wind=False),'坡上的红叶石楠',where,pp-Z*.13,r.uniform(0,tau),r.uniform(.206,.334))
    for i in range(22):
        x,y=-176.86-i*.67,-273.-i*1.587
        pos=H0(x,y)
        put(garden.tree('privet',43+i%2,3,wind=False),'小叶女贞',where,pos,r.random()*tau,r.uniform(.21,.346))
