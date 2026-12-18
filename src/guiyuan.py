"""Noon at the west entrance of Guiyuan restaurant.
Almost horizontal X in gy618; +Y into the hall. Pavement at first riser = 0.
The entrance, five granite risers and the glazing are calibrated to the photo;
the perimeter follows the mapped polygon. Kitchen / upper floors are indicative.
"""
from geo import *
from campus import wg
from ornament import framed,panel,label
from types import SimpleNamespace
import mats,cine,air,students,garden,bicycles,ebikes,actors,weather,slope,kit
from unit import roll,track
META=json.loads((ROOT/'reference/geography/guiyuan_cameras.json').read_text('utf8'))
D=SimpleNamespace(**META['dimensions'])
C=V([row[3] for row in META['axes'][:3]])
YAW=radians(-92.89)
ROT=rotz(YAW)
def w(x=0,y=0,z=0):return C+ROT@v(x,y,z)
def here(x,y,z=0):return rotz(-YAW)@(v(x,y,z)-C)
TOP=5*D.rise
T=D.porch+D.landing_clear
B=T+D.run*4
def path(y):return D.slope*(y+B)
def curb(x):return -D.pavement+.315*x
def asphalt(x,y):return path(curb(x))-.139+.082*(1-abs(y-curb(x)+5.26)/5.26)
def swatch():
    # Clouded dark green cladding with pale calcite seams along natural fractures.
    m,n=mats.make('桂园 / 绿石','253c39')
    p=n.coord()
    ve=n.n('TexVoronoi',feature='DISTANCE_TO_EDGE')
    n.connect(ve,{'Vector':n.vector(p,n.scale(n.noise(p,1.179,5,.49),.451),'ADD'),'Scale':.927})
    f=n.noise(p,2.91,4,.551,.197)
    line=n.mul(n.ramp(ve.outputs[0],.00093,.006,.267,.0),n.ramp(f,.386,.694,.014,1.))
    c=n.mix(n.mix('06191e','23353a',n.ramp(f,.23,.76)), 'dddbc5',line)
    n.output(n.pbr(c,n.ramp(f,.2,.81,.194,.291),.132,nrm=n.bump(f,.00071,.133),**{'Coat Weight':.224,'Coat Roughness':.147}))
    mats.define('greenmarble',m)
    # Fine vertical rain lines on the buff render and slight discoloration.
    m,n=mats.make('桂园 / 老粉墙','dbcaab')
    p=n.coord()
    streak=n.noise(n.scale(p,(3.81,3.08,.163)),1.,4,.46)
    damp=n.noise(p,.511,5,.62)
    grain=n.noise(p,93.,4,.651)
    c=n.tint(n.mix('ac987c','ebdec2',n.ramp(damp,.178,.68,.327,1)),n.ramp(streak,.14,.62,.721,1.047))
    n.output(n.pbr(c,.811,nrm=n.bump(grain,.00126,.296)))
    mats.define('cant_render',m)
    for key,col,r,k in [('canteen_gold','dbc17c',.243,.805),('cantsteel','b4b9b4',.245,.82),('canthinge','454941',.286,.751),
            ('canopytrim','6c3523',.251,.569),('canlight','ebebde',.463,.086),('cantcurtain','826d7a',.702,0.),('shadowfoil','18353a',.395,.283)]:
        mats.define(key,mats.plain(key,col,r,k))
    m,n=mats.make('桂园 / 橱窗','1e3f42')
    g=n.pbr('29444c',.052,.226,nrm=n.bump(n.noise(n.coord(),1.476,3,.422),.000572,.162),**{'Coat Weight':.843,'Coat Roughness':.05})
    n.output(n.blend(g,n.shader('BsdfTransparent',Color='d5e3df'),.717))
    mats.define('cantglass',m)
def glazing(g,x0,x1,y,a,b,n=3,vertical=False,shade=False):
    framed(g,'cantsteel',((x0+x1)*.5,y,.5*(a+b)),(x1-x0,b-a),.043,.078)
    g.block('cantglass',x0+.024,x1-.024,y-.002,y+.005,a+.019,b-.019)
    for k in range(1,n):
        g.box('cantsteel',(mix(x0,x1,k/n),y,(a+b)*.5),(.038,.058,b-a-.056))
    if vertical:
        for h in [.214,.743]:
            g.box('cantsteel',((x0+x1)*.5,y-.024,mix(a,b,h)),(x1-x0-.058,.061,.058))
        for x in np.linspace(x0+.091,x1-.091,max(3,round((x1-x0)/.124))):
            g.cylinder(('75756a',.646,.16),v(x,y-.121,a),v(x,y-.121,b),.0107,7)
        for i in range(5):
            t=mix(a,b,(i+.5)/5)
            g.cylinder(('75756a',.646,.16),v(x0,y-.11,t),v(x1,y-.11,t),.009,6)
    if shade:
        for i,s in enumerate([1,-1]):
            x=x0 if s>0 else x1
            cloth=[[v(x+s*((x1-x0)*(.22+.097*i)*u+.063*sin(.4+5*t+2*u)),y+.263+.047*cos(48*u+t*.57),
                    mix(a,b,t)+.032*sin(u*7+t+.49)) for u in np.linspace(0.,1.,73)] for t in np.linspace(0.,1.,12)]
            g.grid('cantcurtain',cloth)
def condenser(g,x,y,z,k=1):
    unit=Mesh()
    unit.box('paint',(0,0,.394),(.934,.395,.751))
    unit.box('steel',(0,0,.778),(.944,.4,.028))
    a=v(-.097,-.207,.391)
    unit.cylinder('canthinge',a,a-Y*.027,.29,38)
    for j in range(11):
        c=[a+v(cos(t),0,sin(t))*(.026+.024*j)-Y*.043 for t in np.linspace(0.,tau,37)]
        unit.tube('canthinge' if j%2 else 'steel',c,.0041,5)
    for j in range(6):
        u=Q(Y,tau*j/6)@X*.288
        unit.cylinder('steel',a-Y*.049,a-Y*.049+u,.0067,6)
    unit.box('shadowfoil',(.337,-.205,.656),(.141,.018,.058))
    for i in [-1,1]:
        unit.box('iron',(.29*i,0,.015),(.08,.434,.033))
    g.join(unit,v(x,y,z),None,k)
def letters(where):
    for i,name in enumerate('桂园餐厅'):
        x=[-3.036,-.957,1.183,3.256][i]
        a=v(x,-D.cover-.038,TOP+D.crown+.812)
        label(name,'canthinge',a+Y*.039,1.185,where,extrude=.047,fname='simkai.ttf')
        glyph=label(name,'canteen_gold',a-Y*.011,1.185,where,extrude=.013,fname='simkai.ttf')
        glyph.data.offset=.013;glyph.data.bevel_depth=.0024
def signboard(g,where,x,y,i,base=TOP):
    for k in [-1,1]:
        p=v(x+.417*k,y,base)
        for s in (-1,1):
            g.cylinder('cantsteel',p+Y*.218*s+Z*.022,p+Z*1.323,.016,8)
            g.ball('iron',p+Y*.218*s+Z*.013,(.027,.021,.013),8,4)
    g.box(['#d1d4cb','#173c60'][i],(x,y-.068,base+.794),(.809,.031,1.143))
    label(['桂园餐厅','开放时间'][i],['#813f3e','paint'][i],v(x,y-.085,base+1.168),.098,where,fname='msyh.ttc',extrude=.0007)
    for j in range(3):
        if not i:
            for k in range(4):
                g.box('#846865',(x-.014-.036*(k%2),y-.086,base+1.035-j*.245-k*.041),(.542-.078*(k%2),.0017,.008))
        else:
            label(['早餐','午餐','晚餐'][j],'paint',v(x,y-.086,base+.989-.228*j),.068,where,fname='msyh.ttc',extrude=.001)
            g.box('#b9c9d6',(x,y-.087,base+.926-.228*j),(.299,.0017,.006))
def canopy(where):
    a=TOP
    g=Mesh();m=Mesh()
    for side in [-1,1]:
        for b in [D.centre,D.side]:
            p=v(side*b,-D.porch+.5*D.post,a+.5*D.soffit)
            m.box('greenmarble',p,(D.post,D.post,D.soffit))
            m.box('canthinge',p-Z*(.5*D.soffit-.045),(D.post+.023,D.post+.024,.09))
            for h in range(3):
                z=mix(a,a+D.soffit,(1+h)/4)
                m.box('shadowfoil',(side*b,-D.porch-.002,z),(D.post,.005,.006))
        x=D.side+.5*D.post
        end=Mesh()
        glazing(end,0.,D.porch-D.post,0.,a+.01,a+D.glass,1)
        g.join(end,v(side*x,.0),rotz(-pi/2.))
    b=D.centre-.5*D.post
    wing=D.side-D.centre-D.post
    for i,(x0,x1,num)in enumerate([(-D.side+.5*D.post,-D.centre-.5*D.post,2),(-b,b,3),(D.centre+.5*D.post,D.side-.5*D.post,2)]):
        dy=.068-D.porch
        glazing(g,x0,x1,dy,a+D.fanlight+.089,a+D.glass,num)
        g.box('cantsteel',((x0+x1)*.5,dy,a+D.fanlight),(x1-x0,.124,.185))
        g.box('canthinge',((x0+x1)*.5,dy,a+.5*(D.glass+D.soffit)),(x1-x0,.102,D.soffit-D.glass))
        pitch=(x1-x0)/2.
        for sg in [-1,1]:
            hinge=v(x0 if sg>0 else x1,dy,a+.022)
            angle=[(.016,.0),(1.198,1.442),(1.103,1.562)][i][int(sg<0)]
            # Hinges on both side lights. Store the door axes in local space.
            q=rotz(angle*sg)
            c=hinge+q@v(sg*pitch*.5,0,1.214)
            g.box('cantglass',c,(pitch-.031,.022,2.416),q)
            for level in [-1,1]:
                g.box('cantsteel',c+Z*1.17*level,(pitch-.027,.052,.083),q)
                g.box('cantsteel',c+q@v((pitch*.5-.031)*level,0,0),(.048,.054,2.366),q)
                grab=c+q@v(sg*(pitch*.5-.129),.081*level,-.171)
                g.cylinder('cantsteel',grab-Z*.356,grab+Z*.356,.0162,9)
                for k in [-1,1]:g.cylinder('cantsteel',grab+Z*k*.293,grab+Z*k*.293-q@v(0,.08*level),.0138,8)
            strip=c-Z*.051-q@Y*.014
            g.box('#998e62',strip,(pitch-.073,.003,.062),q)
        # The reflection of the campus behind the camera changes across
        # each upper pane. Only the curtain catches a little light directly.
        for j in range(num):
            x=mix(x0,x1,(j+.5)/num)
            g.box('canthinge',(x,dy+.017,a+D.fanlight+.178),((x1-x0)/num-.059,.045,.026))
    # A spanning stone parapet and a projecting sill above the first floor.
    d=D.cover
    m.block('paint',-D.width,D.width,-d,.09,a+D.soffit,a+D.soffit+.175)
    m.block('greenmarble',-D.width,D.width,-d-.021,.109,a+D.soffit+.017,a+D.crown)
    m.box('canopytrim',(0,-d*.5,a+D.crown-.014),(D.width*2+.069,d+.133,.095))
    for x in np.linspace(-D.width+.012,D.width-.012,19):
        m.box('canthinge',(x,-d-.024,a+(D.soffit+D.crown)*.5),(.006,.009,D.crown-D.soffit-.05))
    for i in range(4):
        x=-3.06+.026*i+2.105*i
        for dx in [-.31,.31]:
            p=v(x+dx,-d+.167,a+D.crown)
            m.cylinder('iron',p,p+Z*1.056,.021,7)
            m.cylinder('iron',p+Y*.677,p+Z*.861,.016,6)
            for k in (.52,1.003):m.cylinder('iron',p+Z*k,p+Z*k-Y*.167,.012,7)
        for k in (.52,1.003):m.box('canthinge',(x,-d+.015,a+D.crown+k),(.87,.033,.019))
    for i in [-1,1]:
        condenser(m,4.423*i,-d+.617,a+D.crown+.023)
        m.tube('iron',[v(4.6*i,-d+.996,a+D.crown+.40),v(5.42*i,-.56,a+D.crown+.4),v(5.42*i,-.08,a+D.crown+.61)],.024,8)
    for i in range(6):
        p=v(-4.62+i*1.824,-1.967,a+D.soffit)
        m.cylinder('canthinge',p,p-Z*.039,.113,17)
        m.cylinder('canlight',p-Z*.039,p-Z*.046,.09,17)
    m.done('绿石雨篷 / 四柱 · 两台空调外机',where,edge=.0035)
    g.done('厅门 / 六扇玻璃门与上亮',where,edge=.0018)
    t=Mesh()
    signboard(t,where,-2.601,-1.638,0);signboard(t,where,-1.284,-1.64,1)
    t.done('西阶 / 两面小立牌',where,edge=.0026)
    letters(where)

def facade(where):
    swatch()
    g=Mesh();s=Mesh();u=Mesh()
    front=-9.49;back=35.69;a=TOP
    top=12.52
    left=D.outer_bias-D.outer;right=D.outer+D.outer_bias
    slots=[(-D.side-D.post*.5,D.side+D.post*.5,a,a+D.soffit)]
    # Long ribbon windows behind the planters, in bays divided by rendered piers.
    for x,y in [(-9.233,left),(right,right+3.777),(right+4.504,right+6.921),
                (right+7.412,right+10.783),(16.72,19.35),(19.81,23.057),(23.579,26.753),(27.25,30.411),(30.968,35.063)]:
        slots.append((x,y,a+.092,a+D.ledge))
        glazing(s,x,y,.129,a+.092,a+D.ledge,3,shade=abs(x)>7 or x<0)
    for i in (0,-1,1):
        x=D.side_x*i;r=(D.centre_w if not i else D.side_w)*.5
        slots.append((x-r,x+r,a+D.crown-.18,a+D.upper))
        glazing(s,x-r,x+r,.109,a+D.crown-.18,a+D.upper,2 if i else 4,True)
    for i in (-1,1):
        h=v(i*1.964,-.06,a+D.crown)
        g.box('greenmarble',h+Z*1.67,(D.mullion*.837,.138,3.771))
        # Rounded stone head above the upper grated windows.
        o=h+v(i*.801,0,D.upper-D.crown+.124)
        pts=[]
        for t in np.linspace(.0,pi/2.,22):
            pts.append([o+v(i*rr*cos(t),-.017,rr*sin(t)) for rr in (1.046,1.541)])
        for (p,q),(p1,q1) in zip(pts,pts[1:]):g.extrude('greenmarble',[p,q,q1,p1],Y*.144)
        g.box('greenmarble',(i*4.057,-.063,a+.5*(D.crown+D.upper)+.059),(.48,.132,D.upper-D.crown+.134))
        for x in [4.057,1.964]:
            for j in range(6):
                g.box('joint',(i*x,-.134,a+D.crown+.471*j),(.452,.007,.008))
    g.box('greenmarble',(0,-.037,a+D.upper+1.421),(5.552,.228,.495))
    for i in range(6):
        x=8.46+i*4.784
        for floor in range(2):
            start=TOP+4.933+3.256*floor
            slots.append((x-1.362,x+1.362,start,start+1.868))
            glazing(s,x-1.362,x+1.362,.092,start,start+1.868,4,True,i%2)
    panel(g,'cant_render',front,back,.0,-.187,top,slots,.313)
    for z in [TOP+D.ledge+.069,TOP+5.422,TOP+7.929,top-.232]:
        for p,q in [(front,-4.267),(4.271,back)]:
            if z<4.121 or z>9.176:g.box('joint',(.5*(p+q),-.003,z),(q-p,.008,.015))
    for x in [left-.04,right+.412,9.427,24.272]:
        z=TOP+D.ledge
        g.cylinder('clay',v(x,-.063,z-.012),v(x,-.063,z+.586),.038,9)
        g.cylinder('steel',v(x,-.063,z+.569),v(x,-.063,z+.599),.041,9)
    # An entrance without an opaque box behind the glazing. Front tables / chairs.
    for level in [TOP,TOP+4.238,TOP+8.056,top]:
        for x0,x1,y0,y1 in [(-9.462,35.581,.12,50.787),(35.581,55.904,9.844,60.652),(14.97,35.581,50.787,60.652)]:
            if level==TOP:x0+=.05
            g.box('floor' if level<8.7 else 'dampbase',(.5*(x0+x1),.5*(y0+y1),level-.113),(x1-x0,y1-y0,.226))
    g.block('floor',slots[0][0],slots[0][1],-.058,.291,a-.192,a-.0006)
    # Trace the remaining walls from the corners of w103948549.
    edge=[(back,0),(back,9.76),(55.98,9.77),(56.09,60.69),(14.95,60.71),(14.94,50.83),(-9.39,50.83),(front,0.)]
    for j,((x0,y0),(x1,y1)) in enumerate(zip(edge,edge[1:])):
        v0=v(x0,y0);vec=v(x1-x0,y1-y0)
        yaw=atan2(vec.y,vec.x);p=Mesh()
        n=max(1,int(vec.length/4.49));ww=vec.length/n
        holes=[]
        for i in range(n):
            for k,h in enumerate((1.414,5.693,9.338)):
                x=(i+.5)*ww;w0=min(1.354,ww*.311)
                holes.append((x-w0,x+w0,h,h+1.852))
                glazing(p,x-w0,x+w0,.096,h,h+1.852,3,k<2 and j in (0,6))
        panel(p,'cant_render',0.,vec.length,0.,-.461,top,holes,.237)
        g.join(p,v0,rotz(yaw))
    for x in np.arange(-6.956,35.5,5.56):
        for y in [4.713,12.174,19.635,27.096,34.557,42.018]:
            u.box('paint',(x,y,.5*(top+a)),(.458,.491,top-a))
    for x in [-6.67,7.463,9.684,12.073,14.105]:
        for y in [1.411,3.407,5.482,7.538]:
            u.box('oak',(x,y,a+.741),(1.364,.842,.066))
            for i in [-1,1]:
                for j in [-1,1]:
                    x1=x+.415*i;y1=y+.629*j
                    u.box('steel',(x+.563*i,y+.336*j,a+.354),(.043,.043,.711))
                    u.box('mahogany',(x1,y1,a+.437),(.37,.39,.06))
                    u.cylinder('steel',v(x1,y1,a),v(x1,y1,a+.41),.038,7)
                    u.box('mahogany',(x1,y1+.17*j,a+.656),(.376,.061,.437))
            u.box(('light','ffe6c1',1.64),(x,y,a+3.876),(1.13,.139,.072))
    for sign in [-1,1]:
        for y in (2.177,4.166,6.211,8.164,10.172):
            u.box('iron',(sign*2.947,y,a+.572),(.059,.071,1.144))
        u.cylinder('canthinge',v(sign*2.947,2.177,a+1.14),v(sign*2.947,10.172,a+1.14),.028,8)
    for j in range(6):
        x=4.761*j-8.76
        u.box('steel',(x,11.46,a+.588),(4.692,1.327,1.139))
        u.box('shadowfoil',(x,11.369,a+2.196),(4.721,.943,.528))
        for kk in (-1,1):
            u.box(('light','f9d8a7',.349),(x+kk*.947,10.894,a+2.257),(1.372,.007,.038))
            for j0 in range(4):u.box('paper',(x+kk*.94+.218*j0,10.892,a+2.111),(.068,.01,.011))
    g.done('桂园食堂 / 西立面与楼体',where,edge=.0024)
    u.done('一楼 / 就餐与取餐区',where,edge=.0033)
    s.done('桂园 / 两侧帘窗与防护栏',where,edge=.0017)
    canopy(where)
def apron(where):
    rng=random.Random(913)
    g=Mesh();s=Mesh()
    for j in range(5):
        # The first four treads end right where the next one starts.
        h=D.rise*(j+1);radius=D.stair+D.run*(4-j)
        a=D.stair_bias-radius;b=a+2*radius
        pitch=2*radius/(15+2*(j%2));y=-B+D.run*j
        for i in range(15+2*(j%2)):
            x=a+pitch*i
            m=('tint','step',rng.choice([.91,.979,.856,1.012]))
            g.block(m,x+.0013,x+pitch-.0013,y,-.002,h-D.rise-.003,h)
            g.box('riserfoot',(x+.5*pitch,y+.004,h-.101),(pitch-.002,.009,.017))
            for u in range(3):
                g.box('riserfoot',(x+.5*pitch,y+.032+u*.021,h+.00015),(pitch-.023,.006,.00033))
    g.done('桂园 / 五级防滑花岗岩',where,edge=.0013)
    for x0,x1,kind in [(-12.,-6.093,'privet'),(6.25,11.53,'ilex'),(11.744,23.,'privet')]:
        p0=v(x0+.282,-1.155,.412);p1=v(x1-.247,-1.155,.412)
        garden.hedge(where,[p0,p1],kind,width=1.336,h=(1.42 if x0<0 else .594),lod=1,seed=148+int(x0))
        s.box('loam',((x1+x0)*.5,-1.111,.193),(x1-x0,1.831,.412))
        for i in range(round((x1-x0)/.449)):
            length=(x1-x0)/round((x1-x0)/.449)
            s.box('clay',(x0+length*(i+.5),-2.071,.226),(length-.005,.193,.43))
        for x in [x0,x1]:
            s.box('clay',(x,-1.135,.226),(.168,1.81,.43))
    condenser(s,13.367,-.807,.486,1.135)
    s.done('桂园一路 / 门前绿篱',where,edge=.0054)

def street(where):
    # Old catchbasin lids and cut paving. The long curb is diagonal in the
    # building coordinates. Leave planting openings in the pavement surface.
    g=Mesh();r=random.Random(524817)
    roadmat=mats.scanned('桂园路 / 雨后沥青','asphalt_02','c2beba',2.568,.729,.0037,True,True,.887,.402)
    xs=list(np.linspace(-74,91,51))
    g.grid(roadmat,[[v(x,curb(x)+o,asphalt(x,curb(x)+o)) for x in xs]for o in (-35.,-10.58,-5.26,0.,.192)],sm=False)
    for n in range(2):
        for x0,x1 in [(-43,-4.985),(6.72,39.21)]:
            y=-.127-10.24*n
            g.grid('paint',[[v(x,curb(x)+o,asphalt(x,curb(x)+o)+.0012)for x in np.linspace(x0,x1,10)] for o in (y-.102,y)],sm=False)
    for j in range(7):
        x=7.25+1.125*j
        g.grid('paint',[[v(x+u,curb(x+u)-t,asphalt(x+u,curb(x+u)-t)+.002)for u in [-.199,.199]]for t in [9.987,5.26,.381]],sm=False)
    g.done('桂园一路 / 车道和人行线',where)
    p=Mesh();t=Mesh();x0=-49.;edge=V((1,.315,.315*D.slope))
    for i in range(140):
        xl=x0+i*.647;xr=xl+.641
        yl=curb(xl);yr=curb(xr)
        a=v(xl,yl,path(yl));b=v(xr,yr,path(yr))
        side=v(-.315,1,D.slope)*.197
        mat=('tint','riser',r.choice([1.,.966,1.038,.91,.955]))
        p.extrude(mat,[a,b,b+side,a+side],-Z*.211)
        if r.random()<.57:
            wet=r.uniform(.037,.156)
            s=r.choice([-1,1])
            start,end=(a,b) if s>0 else (b,a)
            points=[mix(start,end,wet*1.711*k/26) -Y*.00074 for k in range(27)]
            rim=[point-Z*(.139-(wet+.019*r.random())*(1.-i/26)**1.663) for i,point in enumerate(points)]
            p.grid(('tint','riser',.566),[[point-Z*.143 for point in points],rim],sm=False)
    p.done('主路 / 旧路缘石',where,edge=.0029)
    step=.656
    holes=[(4.776,-10.237,.958),(-10.912,-12.972,1.023),(12.804,-8.138,.92),(-15.518,-13.98,1.366)]
    def recess(x,y):return next((h for h in holes if abs(x-h[0])<h[2] and abs(y-h[1])<h[2]),None)
    for i in range(-61,58):
        for j in range(-45,1):
            x=i*step;y=step*j
            if y+step<curb(x)+.14 or (y>-.06 and -10<x<35):continue
            h=recess(x+.328,y+.328)
            if h:continue
            # Clip every piece against the actual curb line.
            vtx=[(x,y),(x+step-.003,y),(x+step-.003,y+step-.003),(x,y+step-.003)]
            points=[]
            for a,b in zip(vtx[-1:]+vtx[:-1],vtx):
                u=a[1]-curb(a[0])-.215;z=b[1]-curb(b[0])-.215
                if (u<0)!=(z<0):
                    points.append([mix(k,l,u/(u-z))for k,l in zip(a,b)])
                if z>=0:points.append(b)
            if len(points)<3:continue
            m=('tint','wetstone',r.choice([.84,.944,1.012,1.0,.913]))
            t.extrude(m,[v(u,q,path(q))for u,q in points],-Z*.129)
    t.done('西入口 / 浅灰铺地',where)
    g=Mesh()
    g.grid('loam',[[v(x,y,path(y)-.059)for x in (-42,34) for y in [curb(x) if k==0 else 2.]]for k in [0,1]],sm=False)
    for j,(x,y,r0) in enumerate(holes):
        x0=ceil((x-r0)/step-.5)*step;x1=ceil((x+r0)/step-.5)*step
        y0=ceil((y-r0)/step-.5)*step;y1=ceil((y+r0)/step-.5)*step
        points=[v(u,q,path(q)-.002)for u,q in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
        g.extrude('loam',[p-Z*.014 for p in points],-Z*.096)
        for a,b in zip(points[-1:]+points[:-1],points):g.beam('riser',a,b,.123,.078)
    for x,y in [(-2.17,-10.781),(7.351,-8.627),(-6.757,-3.859)]:
        o=v(x,y,path(y)+.0013)
        q=Q(X,atan2(D.slope,1.))
        g.cylinder('iron',o,o+q@Z*.002,.411,37)
        g.ring('steel',o+Z*.002,q@Z,.38,.0041,36,6)
        for i in range(-6,7):
            dy=i*.052;lenx=sqrt(.348**2-dy**2)
            g.box('canthinge',o+q@v(0,dy,.005),(2*lenx,.026,.006),q)
    p=v(2.224,-12.073,path(-12.073))
    g.lathe('canthinge',p,[(.112,-.02),(.112,.13),(.085,.15),(.071,.323),(.054,6.55),(.072,6.59),(.054,6.692),(.011,6.736)],18)
    g.tube('canthinge',[p+Z*6.306,p+Z*6.447-Y*.247,p+Z*6.491-Y*.773],.033,9)
    g.ball('canthinge',p+Z*6.49-Y*.773,(.192,.49,.083),15,9)
    g.ball('canlight',p+Z*6.445-Y*.773,(.163,.435,.059),15,7)
    g.done('桂园 / 树穴 · 雨水井与路灯',where,edge=.002)
    return holes
def lime(tree,h):
    # A limewash on the bark itself. The tree keeps its individual fissures.
    key=mats.get('plane')
    found=0
    for ob in tree.objects:
        if ob.type!='MESH':continue
        for slot in ob.material_slots:
            if slot.material!=key:continue
            m=key.copy();slot.material=m;m.name='桂园一路 / 白灰梧桐'
            nt=m.node_tree
            p=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if not p:continue
            inp=p.inputs['Base Color']
            n=mats.Nodes.__new__(mats.Nodes);n.tree=nt;n.nodes=nt.nodes;n.links=nt.links;n.pos=None
            prev=inp.links[0].from_socket if inp.is_linked else tuple(inp.default_value[:3])
            raw=n.coord();height=n.split(raw)[2]
            f=n.noise(n.scale(raw,(3.728,3.298,1.915)),1.575,4,.617,.089)
            amount=n.ramp(n.add(height,n.mul(f,.133)),h-.025,h+.069,.985,0.)
            intensity=n.mul(n.ramp(f,.289,.442,.018,.964),amount)
            chalk=n.mix('a5a196','f9f4e7',n.ramp(f,.322,.763))
            n.wire(n.mix(prev,chalk,intensity),inp)
            found+=1
    return found
def canopy_trees(where,holes):
    for j,(x,y,r) in enumerate(holes):
        k=[1.114,1.197,1.185,1.37][j]
        tree=garden._tree('plane',172+j,1,'spring',True,clearance=(3.566 if j==0 else 3.121))
        if j<2:lime(tree,3.244/k)
        # Early leaves before the full June crown. Same leaf mesh with
        # individual smaller sprays; retain branch geometry and wind.
        for o in tree.objects:
            if o.get('count'):
                leaf=o.data.attributes['extent'].data
                for t in range(len(leaf)):leaf[t].vector=V(leaf[t].vector)*(.544+.281*(.5+.5*sin(t*139.)))
        put(tree,'悬铃木 / 行道树',where,v(x,y,path(y)-.074),.233+j*2.16,k)
        garden.groundcover(where,(x-.69,y-.633,x+.615,y+.61),lambda x,y:path(y)-.027,1,seed=j+34,rate=57)
    for j,(x,y,h,kind) in enumerate([(-9.574,-3.1,.74,'osmanthus'),(-11.216,-3.82,1.25,'camphor'),(-14.45,4.,1.267,'privet'),
            (15.776,-3.323,.996,'osmanthus'),(19.246,-4.27,1.443,'camphor'),(-13.397,-26.315,1.397,'camphor'),
            (-17.532,-28.659,1.572,'plane'),(12.916,-24.353,1.43,'plane'),(16.391,-21.84,1.384,'camphor')]):
        put(garden.tree(kind,289+j,1,'spring',True),'桂园 / 湿叶',where,v(x,y,path(y)-.201),j*2.329,h)
def park(where):
    for i,(x,y,yaw) in enumerate([(-9.36,-7.849,.45),(-8.572,-7.285,.49),(-7.674,-7.076,.748),(-6.428,-6.875,.27),
            (7.687,-7.635,.011),(8.552,-7.643,.427),(9.658,-6.45,.912),(10.829,-6.764,.527),(11.646,-6.244,-.211)]):
        p=v(x,y,path(y)+.003)
        if i in (1,5,7):a=ebikes.park(where,p,yaw,i)
        else:a=bicycles.parked(where,p,yaw,['365356','975841','d1a762','456371','4e7a7c'][i%5],0,phase=i*.142,basket=i%3!=0)
        q=(a.rotation_quaternion.copy() if a.rotation_mode=='QUATERNION' else a.rotation_euler.to_quaternion())
        a.rotation_mode='QUATERNION'
        a.rotation_quaternion=Q(X,atan2(D.slope,1))@q

def flight(where,x,key,phase,n=1,period=13.4,pack=True):
    # Local distance increases in the walking direction. The treads are
    # modelled with horizontal lands; use the same nosings for the foot solve.
    alight=[(-B-d,.00024) for d in [2.234,1.601,1.027,.538,.188]]
    steps=[(-B+D.run*(i+.5),(i+1)*D.rise+.00024)for i in range(5)]
    enter=[(-T+y,TOP+.00024)for y in [.57,1.094,1.71,2.347,2.979,3.595,4.255,4.893]]
    route=alight+steps+enter
    if n<0:route=route[::-1]
    walk=actors.Steps([(n*y,z)for y,z in route],stride=.644)
    walk.footway=(n,B,D.slope)
    walk.boundaries={(4+i if n>0 else len(enter)+4-i):n*(-B+D.run*i) for i in range(5)}
    who=students.person(where,key,w(x),YAW+(pi if n>0 else 0),'stairs','',0,pack,period=period,phase=phase,path=walk,
           look=lambda f:(.132*cos(.026*f+key),.123+.129*cos(f/24+key)))
    who.ob['桂园西阶']=n
def visitors(where):
    flight(where,-.25,3,5.41,1,13.108)
    flight(where,1.101,10,9.391,-1,13.42)
    flight(where,3.166,8,3.12,1,12.56)
    def level(x,y):return C.z+path(here(x,y).y)+.000135
    def point(x,y):return w(x,y,path(y))
    for actor,x,y,dx,dy,step,ph,pack,gesture in [
            (9,-2.318,-9.169,1.635,3.592,12.06,.152,True,''),
            (12,-3.29,-9.021,1.682,3.671,11.847,1.62,True,''),
            (7,-.111,-13.014,.211,4.127,11.753,.258,True,''),
            (4,4.894,-4.679,.543,-3.753,12.84,1.208,False,''),
            (14,-5.139,-4.555,.661,-3.656,13.721,.422,False,'carry'),
            (5,-10.837,-9.76,3.887,.476,13.13,.338,False,''),
            (11,5.201,-8.571,-3.071,2.274,12.949,.197,True,''),
            (15,-8.871,-11.471,3.754,.816,13.467,.681,False,'')]:
        # Two friends are mid-conversation as they approach.
        angle=(-.336 if actor==12 else .357 if actor==9 else .0)
        look=lambda f:(angle*(.118+.94*bell(f-24.-.48*actor,21.36))+.064*sin(f*.067+actor),.102+.059*cos(f*.039-.79*actor))
        slope.passing(where,actor,point(x,y),point(x+dx,y+dy),level,gesture=gesture,lod=0,phase=ph,period=step,pack=pack,look=look)
    for key,x,y,t in [(0,-5.337,-4.414,-.395),(6,6.092,-3.024,-.964),(1,6.254,-4.019,-2.886)]:
        if key==0:continue
        students.person(where,key,point(x,y),YAW+t,'stand','phone' if key==6 else '',0,False,phase=key*.288,look=(.02,.214))
    for key,x,y,dx,dy in [(13,-.086,4.553,.162,-3.954),(11,2.109,.163,-.633,3.183)]:
        students.passing(where,key,w(x,y,TOP),w(x+dx,y+dy,TOP),lod=0,phase=.66*key,period=12.02)
def ride(c,where):
    # Same bicycle and clothes seen along the cherry avenue earlier that day.
    t=lambda f:bicycles.PHASE+.483+(f-1.)/bicycles.PEDAL_COUNT
    cycle=bicycles.bike(where,turn=t,lod=0,col='267576')
    bicycles.rider(where,cycle,t,149)
    cycle.rotation_mode='QUATERNION'
    d=v(1.,.315,.315*D.slope).normalized()
    orientation=ROT@rotz(atan2(d.x,-d.y))@Q(X,-asin(d.z))
    y=curb(0)-6.895
    origin=w(-1.285,y-.315*1.285,asphalt(-1.285,y-.315*1.285))
    for f in range(-4,c.frames+6):
        q=Q(Y,.019*sin(tau*t(f)))
        channel(cycle,'rotation_quaternion',f,orientation@q)
        channel(cycle,'location',f,origin+(ROT@d)*(f-41)*bicycles.SPEED/24)
    linear(cycle)
    basket=students.bookmesh('813d32',w=.163,h=.219,layers=2)
    put(basket,'旧书 / 同一辆车',where,bicycles.BASKET+Z*.029,Q(Z,1.619)@Q(X,pi/2),parent=cycle)
def take(c):
    cine.sky('spring',az=-69.2,alt=56.951,sun=3.899,fill=2.491,ex=.845)
    scene=layer('桂园 / 食堂西门')
    house=asset('桂园餐厅 / 正面细部')
    facade(house);apron(house)
    put(house,'桂园食堂 · 餐厅',scene,C,YAW)
    floor=asset('桂园 / 一路与人行道')
    holes=street(floor)
    canopy_trees(floor,holes)
    # Shift early spring greens away from the yellow summer tint of the reference.
    for me in bpy.data.meshes:
        col=me.color_attributes.get('Tint')
        if not col or not any(m and m.name.startswith('leaf') for m in me.materials):continue
        rgba=np.empty((len(col.data),4),dtype=np.float32)
        col.data.foreach_get('color',rgba.ravel());rgba[:,:3]*=[.407,.619,.822]
        col.data.foreach_set('color',rgba.ravel())
    park(floor);put(floor,'校园 / 树阴与停车',scene,C,YAW)
    cast=layer('桂园 / 赶午饭')
    ride(c,cast);visitors(cast)
    cine.light('桂园 / 廊下补光','AREA',w(-2.427,-3.324,5.835),'f6debb',372,(5.21,1.057),w(-1.172,.79,1.209)).visible_glossy=False
    cine.light('桂园 / 餐厅','AREA',w(1.174,6.381,4.42),'fff2df',551,(7.23,3.811),w(.41,4.612,1.423)).visible_glossy=False
    cine.light('过街天光','AREA',w(-.81,-12.881,7.991),'e4eff7',3122.,(12.271,6.885),w(.208,-1.348,1.143)).visible_glossy=False
    air.mist(18.,188.,.087,(.35,.459,.513),.065)
    track(c,w(-4.72,-28.114,1.286),w(-4.079,-27.829,1.329),w(-.272,-4.385,2.612),w(.732,-4.26,2.521),lens=35.39,stop=4.13,focus=(18.132,19.349))
