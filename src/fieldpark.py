"""Windbreaks and the recessed field in the local ground grid.
All exceptional heights are limited to the 912 amphitheatre and old forecourt."""
from hallstone import *
import cedar,garden,hillside,geoscene as site
from scatter import Grove,catalog
KEEP=['w1445859797','w1445859799','w1445854281','w1445854289','w1447522300','w1492683408','w1492683409','w1383419887','w1383419888','w103753740']+list(hillside.SUBSTITUTE)
def contour(a):
    return np.interp(a,[0.,6.,14.8,21.9,29.7,34.8,41.,45.5,49.8,53.5,56.8,59.3,61.4,62.2,64.,65.9,72.],
        [-32.19,-32.54,-33.391,-33.78,-36.31,-38.34,-41.79,-45.358,-49.864,-54.869,-60.56,-66.75,-73.1,-79.12,-87.16,-97.143,-112.17])
def border(a):
    return np.interp(a,[0.,6.,12.,18.8,24.4,29.9,35.2,40.,45.,51.9,56.,60.,63.,66.,69.,72.],
            [-213.474,-213.38,-212.878,-211.71,-210.36,-208.7,-206.17,-203.53,-198.8,-191.5,-186.2,-179.619,-174.022,-165.17,-157.,-143.])
def cut(X,Y,Z_):
    x=(X-ORG.x)*M[0][0]+(Y-ORG.y)*M[1][0];y=(X-ORG.x)*M[0][1]+(Y-ORG.y)*M[1][1]
    # Channel the track under the new dressing. Both arrays and scalars accepted.
    w=site.plate(x,y,-73.,72.,-222.,55.,19.)
    z=Z_-ORG.z
    ax=np.abs(x)
    t=contour(ax);b=border(ax)
    # Slope above and behind the backs of the lowest seats. Backfill below
    # ground level on the tread side, and above it on the tree side.
    south=site.smoothv((y-t-2.9)/6.91)
    north=site.smoothv((b-y-2.24)/7.08)
    side=site.smoothv((ax-65.695)/7.237)
    h=-.382+4.741*np.maximum(np.maximum(south,north),side)
    g=np.maximum(t+4.,-45.)
    rear=site.smoothv((y-g)/(np.maximum(-20.889-g,1.76)))
    h=np.where(y>-50,np.maximum(h,-.235+8.229*rear),h)
    apron=site.plate(x,y,-22.097,22.097,-36.,-21.937,3.31)
    centre=np.interp(y,[-36.,-30.43,-29.,-27.231,-24.64,-21.957,-19.84],[-.273,-.241,-.112,1.772,3.235,3.276,D-.817])
    centre=np.where((ax<4.41)&(y<-25.233),-.273,centre)
    h=h*(1-apron)+centre*apron
    h=np.where(y>=-19.84,D-.577+site.smoothv((y+10.57)/5.056)*(H-D-.051),h)
    # The coarse terrain triangles would otherwise cut the inside ends of
    # the two upper flights. Continue the cut back under the road pavement.
    mask=site.plate(x,y,-22.271,22.271,-35.942,-18.745,1.906)
    under=np.interp(y,[-34.,-27.883,-25.864,-19.01,-17.62],[-.421,-.346,.684,2.562,D-.481])
    h=np.minimum(h,h*(1.-mask)+under*mask)
    h=np.where((ax<14.88)&(y>-10.984)&(y<33.195),D-.603,h)
    h=np.where((ax>41.312)&(ax<45.002)&(y<-4.576),np.minimum(h,D-.332),h)
    return ORG.z+z*(1.-w)+h*w
def exclude(x,y):
    a,b,_=local(x,y)
    return (-75.<a<74. and -232.<b<55.64) or (abs(a)<103.65 and -23.21<b<-6.71)
def terrain(where,full=False):
    center=point(0,-88,0)
    def accept(x,y,d):
        a,b,_=local(x,y)
        return full or b>-296 or d<395.
    def buildings(x,y,d):return not exclude(x,y) and accept(x,y,d)
    def ground(x,y):return float(cut(x,y,site.wg.height(x,y)))
    surface=site.ground(where,center.xy,span=4390.,res=2.76,detail=339,adjust=cut,as_surface=True)
    site.lakeflat(where,span=5030)
    site.buildings(where,center.xy,radius=3890,skip=KEEP,accept=buildings,detail=437)
    site.population(where,center.xy,span=1541.,accept=accept,cut=lambda x,y:exclude(x,y) or hillside.without(x,y),lod2=0,lod3=184,lod4=551,density=.997,wind=True,packs=True,surface=surface)
    hillside.build(where)
    site.roads(where,center.xy,radius=727,exclude=exclude,height=ground,detail=106.,accept=accept,sports=False)
def plinth(where):
    # Finish the diagonal returns at the corners and reinforce the bank.
    g=Mesh()
    for s in [-1,1]:
        def p(x,y,z=0.):return v(P.basex+s*x,y,z)
        a=p(21.8,-32.958,1.846);b=p(21.8,-28.485,3.754)
        d=p(21.919,YW,D-.193)
        # Smooth mound behind the two aprons and the first tall trees.
        surface=[]
        for k in range(16):
            row=[]
            for j in range(49):
                x=21.935+.791*j;y0=contour(x)+3.73
                h=y0+(k/15)*(-20.786-y0)
                z=3.684+min(1.,(k/15)*1.036)*(D-3.782)+.353*sin(k*.61)*cos(j*.39)
                row.append(p(x,h,z))
            surface.append(row)
        g.grid('moss',surface,flip=s<0)
        g.grid('dampbase',[surface[0],[v(w.x,w.y,-.076)for w in surface[0]]],sm=False)
        g.grid('dampbase',[[row[0]for row in surface],[v(row[0].x,row[0].y,-.215)for row in surface]],sm=False)
        g.face('dampbase',[a,b,d,p(21.919,YW,-.18),p(21.8,-32.958,-.18)])
        g.block('dampbase',s*22.345,s*28.218,-28.392,-22.452,-.413,3.354)
        g.block('dampbase',s*19.931,s*24.267,-30.442,-27.681,-.181,1.788)
        g.block('dampbase',s*21.846,s*25.139,-25.288,-21.843,-.091,4.41)
        g.block('dampbase',s*15.973,s*22.447,-29.262,-25.792,-.324,1.571)
    g.done('弧形看台 / 入口两侧补砌的挡墙及覆土',where,ORG,AZ)
YW=-P.tread
def garden_at(where,lod=0,full=False):
    r=random.Random(90417);patch=asset('原工学院 / 路与坡地的交界')
    def tree(kind,seq,x,y,z,sx,sz,degree=2):
        pick=[31,137,275,391,559,608][seq%6]
        if kind=='cedar':tree0=cedar.tree(23+(seq%3)*177)
        elif kind=='plane' and degree<2:tree0=garden._tree(kind,pick,1,'spring',True,False,1.854)
        else:tree0=garden.tree(kind,pick,degree,'spring',True)
        # Front shoulders stay open to the two blue roofs in adm12.
        if -89.4<x<-53.31 and -39.<y and kind not in ('cedar','photinia'):
            sz*=.608;sx*=.674
        if -53.31<x<-48.28 and y>-11.4:sz*=.722
        if x>44. and y>7.4 and kind in ('plane','maple','camphor'):
            sz*=.943
        if x>42 and -12.<y<-6. and kind=='maple':
            sz*=.664;sx*=.811
        if x<-43 and y>22. and kind in ('plane','maple','camphor'):
            sz*=.812;sx*=.92
        put(tree0,'雪松' if kind=='cedar' else garden.NAMES[kind],patch,v(x,y,z-.101),r.uniform(-pi,pi),(sx,sx*r.uniform(.881,1.138),sz))
    for s in [-1,1]:
        for i,(x,y,h) in enumerate([(16.387,-6.33,.386),(20.57,-5.58,.396),(24.327,-6.269,.495),(28.164,-6.81,.413),(39.677,-7.148,.419)]):
            tree(['photinia','privet','osmanthus'][i%3],i,s*x,y,H,h*1.117,h*r.uniform(.778,1.304))
        # Cypresses in the two inner courts clear the main facade.
        for j,(x,y,k) in enumerate([(18.893,1.407,.795),(21.368,4.438,.941),(24.172,7.462,1.085),
                (18.28,10.867,1.123),(22.419,14.324,.897),(17.398,24.89,1.024),(23.187,25.089,1.086),(20.492,30.477,1.149)]):
            tree('cypress',j+2,x*s+r.uniform(-.11,.41),y,H,k*.983,k*r.uniform(.954,1.056))
        for u0,u1 in [(14.766,32.358),(36.119,41.966)]:
            garden.hedge(patch,[v(s*u0,-8.824,H),v(s*u1,-8.792,H)],'ilex',.923,1.266,2,seed=117+int(2*u0)+s)
        # Clumps have gaps in them. Do not mirror the two silhouettes.
        clusters=[(20.238,-25.849,3.751,.755),(24.898,-27.218,4.079,.847),(30.369,-25.933,5.392,.978),
                  (35.072,-30.331,4.768,1.16),(39.958,-30.14,5.886,.881),(46.482,-34.672,5.611,.718)]
        for j,(x,y,z,k) in enumerate(clusters):
            for i in range(3):
                tree(['photinia','privet','osmanthus'][i],i+2*j,s*x+r.uniform(-1.831,1.96),y+r.uniform(-1.291,.99),z-.229,k*r.uniform(.69,1.094),k*r.uniform(.671,1.263))
        tips=([(23.517,-24.44,5.721,.729,.749),(34.009,-25.211,6.018,.962,.814),(44.844,-30.012,6.364,1.077,1.32),
               (54.578,-41.959,5.214,1.217,1.618)] if s<0 else [(26.554,-26.983,5.517,.813,.719),(37.81,-26.226,6.412,1.114,1.067),
               (41.955,-31.82,5.516,.95,1.32),(48.431,-32.152,6.115,1.328,1.47)])
        for i,(x,y,z,w,h) in enumerate(tips):tree('cedar',i+s,x*s,y,z,w,h)
        for i in range(10):
            x=45.714+i*3.704+r.uniform(-.59,.56)
            y=r.uniform(-34.732,-24.431)
            tree(['camphor','plane','cypress','maple','camphor'][i%5],i,x*s,y,5.61,r.uniform(1.18,1.732),r.uniform(1.52,2.58),2 if i<5 else 3)
        for i in range(11):
            y=8.351*i-26.356;x=s*r.uniform(47.,54.88)
            tree(['plane','camphor','maple','cedar'][i%4],i,x,y,7.98 if y<0 else 10.53,r.uniform(1.1,2.017),r.uniform(1.71,2.66),2 if i<5 else 3)
        for i in range(21):
            y=-209.+7.918*i
            x=r.uniform(68.42,74.184)*s
            tree(r.choice(['plane','camphor','privet','sequoia']),i+3,x,y,2.394,r.uniform(1.527,2.071),r.uniform(1.287,2.371),3 if i<6 else 2)
        for i in range(4):
            x=s*(16.481+i*6.51);y=-26.961+.63*cos(i)
            tree('photinia',i,x,y,3.658,.564,.483,2)
    west_row(patch)
    for i in range(20):
        x=-51.152+i*5.221
        if -5.49<x<10.038:continue
        y=float(border(abs(x)))-6.842
        tree('camphor' if i%3!=1 else 'cypress',i,x,y,3.968,r.uniform(1.286,1.723),r.uniform(1.452,2.181),3 if not full else 2)
    put(patch,'行政楼 / 分层林木',where,ORG,AZ)
    plinth(where)

def west_row(patch):
    # High-canopy plane trees. Gaps in the upper crowns throw streaks onto the track.
    r=random.Random(857911)
    for i in range(15):
        x=56.926+r.uniform(-.59,.48)
        y=-177.148+i*7.067+r.uniform(-.428,.441)
        w=r.uniform(.964,1.337)
        sz=r.uniform(1.426,1.61)
        tree0=garden._tree('plane',[88,276,343,51,178,296][i%6],1,'spring',True,False,2.041)
        # Missing trees at two gates of the fence. Small trees in the
        # adjacent pits let the late afternoon sun through to lane one.
        yaw,aspect=r.uniform(-pi,pi),r.uniform(.921,1.14)
        if i in (7,10):continue
        if i in (6,8,9,11):w*=.89
        put(tree0,'正对看台 / 悬铃木',patch,v(x,y,-.134),yaw,(w,w*aspect,sz))
    # Low sockets around the tree roots. A low retaining kerb and occasional grates.
    g=Mesh()
    for i in range(16):
        y=-180.681+i*7.067
        g.box('worn',(57.264,y,.025),(3.463,5.131,.073))
        g.box('wetstone',(55.463,y,.063),(.206,7.067,.144))
        g.box('wetstone',(59.088,y,.052),(.162,7.067,.122))
        for x in [55.681,55.87,58.738,58.932]:
            g.box('worn',(x,y+3.472,.064),(.181,1.961,.053))
        a=y+3.486
        g.box('moss',(57.301,a,-.011),(3.544,2.363,.121))
        if i%2:g.box(TRIM,(55.397,y,.136),(.183,.391,.034))
    g.done('树池 / 绿道外沿',patch)
def west_section(where,full=True):
    # Shot 39 and 41 look outwards from the inside of the western straight.
    # Keep the same eight lanes, jumps, bleachers and cast tree row.
    import stands
    g=Mesh()
    patch=asset('看台 / 直道旁')
    stands.straight(g,0);stands.floodlights(g)
    g.block('moss',66.833,125.829,-240.,-23.,-1.27,-.103)
    g.block('wetstone',59.034,62.037,-183.916,-79.541,-.123,.037)
    g.done('直看台 / 入口与护栏',patch)
    west_row(patch)
    r=random.Random(71414)
    for j in range(4):
        for i in range(24):
            x=70.762+9.667*j+r.uniform(-1.654,2.516)
            y=-217.432+i*7.557+r.uniform(-1.841,1.561)
            if j%2==0 and -145.<y<-125.879 and i%3:continue
            if j==1 and -177.<y<-128.796 and i%4!=2:continue
            kind=r.choice(['camphor','plane','sequoia','privet','plane'])
            w=r.uniform(1.152,1.924)
            sz=r.uniform(1.24,2.071)
            p=garden.tree(kind,[91,237,342][(i+j)%3],2 if j<2 else 3,'spring',True)
            yaw,aspect=r.uniform(-pi,pi),r.uniform(.89,1.11)
            # Keep openings to the two paths behind the west bleachers.
            u=y-(x-57.)*.236
            if min(abs(u+127.731),abs(u+106.701))<6.87:sz*=.379;w*=.537
            put(p,garden.NAMES[kind],patch,v(x,y,-.117),yaw,(w,w*aspect,sz))
    put(patch,'九一二 / 西侧跳远场与看台',where,ORG,AZ)
    def scene(x,y,d):
        a,b,_=local(x,y)
        return a>95 and -362<b<91
    center=point(52,-124,0)
    site.ground(where,center.xy,span=800,res=4.5,detail=158,adjust=cut)
    site.buildings(where,center.xy,radius=800,skip=KEEP,accept=scene,detail=375)
    site.population(where,center.xy,span=675,accept=scene,lod3=195,lod4=481,density=.996,wind=True)
