"""Meiyuan open-air cinema. Facing the stage, +X is right, +Y upstage.
Locally fitted at the apron using stage_fit.py, backs and seating are estimated.
Keep the temporary festival banners off the permanent shell in a March shot.
"""
from geo import *
import geoscene as site,numpy as np,garden,mats
ORIGIN_PT=v(57.772,-95.412,-5.69)
ANGLE=radians(14.2575)
MASK=('w103753738','w358205730','w1443347863','w1443347843','w1443347849','w1443347850')
PEARL='cinema_walls';LIGHT='cinema_fascia';BLUE='cinema_side'
CONC=('878078',.711);LIP=('928c85',.595);ROOF=('75706b',.607)
GREEN=('314449',.38,.374);ALLOY=('98978e',.414,.372)
GREY=('434344',.524);DARK=('18191d',.429);WOOD=('7f573d',.612)
HEM=('73202b',.638);CURTAIN=('571221',.752)
def xy(X,Y):
    a=X-ORIGIN_PT.x;b=Y-ORIGIN_PT.y
    return a*cos(ANGLE)+b*sin(ANGLE),-a*sin(ANGLE)+b*cos(ANGLE)
def cut(X,Y,Z_):
    x,y=xy(X,Y)
    k=site.plate(x,y,-38.9,43.5,-86.75,9.2,6.3)
    u=site.plate(x,y,39.,55.42,-40.18,8.311,4.86)
    k=np.maximum(k,u)
    q=ORIGIN_PT.z-.652+np.clip((-y-48.612)*.263,0.,10.)
    return Z_*(1.-k)+k*q
def exclude(X,Y):
    x,y=xy(X,Y)
    return (-39.01<x<40. and -87.1<y<10.8 or 37<x<55.8 and -42.<y<11.)
def wall(g,sign):
    def part(m,x,X,y,Y,z,h):g.box(m,(sign*(x+X)/2,(y+Y)/2,(z+h)/2),(X-x,Y-y,h-z))
    part(PEARL,15.759,19.545,-9.22,10.76,.0,13.501)
    part(PEARL,12.154,15.76,-9.15,10.76,.021,13.49)
    part(BLUE,11.276,13.021,-9.347,-7.584,3.918,11.811)
    part(PEARL,9.815,12.459,-5.9,10.76,1.04,11.881)
    part(CONC,10.842,19.55,-9.23,10.78,-1.,.331)
    part(LIGHT,15.6,19.62,-9.359,10.815,13.355,13.572)
    part(CONC,12.32,19.21,-7.2,10.48,13.51,13.552)
    # Sloping returns of the six limestone treads.
    g.extrude(LIGHT,[v(sign*10.868,-11.218,-.034),v(sign*10.868,-11.218,1.393),
        v(sign*10.868,-9.15,2.137),v(sign*10.868,-9.15,-.034)],X*sign*2.236)
    for u,h in [(3.535,1.114),(11.062,.877)]:
        part(GREY,14.215,15.407,-9.281,-9.214,u,u+h)
        for i in range(6):
            z=u+i*h/5
            part(ALLOY,14.156,15.454,-9.424,-9.264,z,z+.071)
    part(LIGHT,14.257,15.471,-9.311,-9.218,6.702,8.491)
    part(GREEN,14.452,15.291,-9.331,-9.304,6.82,8.36)
    part(ALLOY,14.831,14.882,-9.399,-9.315,6.807,8.383)
    # Suspended speakers, with rigged supports.
    for x in (12.287,13.086):
        g.cylinder(GREY,v(sign*x,-10.178,10.253),v(sign*x,-10.178,11.578),.038,6)
    for i in range(4):
        z=7.54+.717*i
        part(DARK,12.035,13.397,-10.44,-9.55,z,z+.692)
        part(GREY,12.08,13.353,-10.462,-10.433,z+.04,z+.652)
    # Two gathered house drapes, without temporary festival decorations.
    for i in range(28):
        t=i/27.
        r=.14+.061*sin(pi*t)
        p=sign*(8.033+1.771*t)
        g.cylinder((CURTAIN if i%3 else HEM),v(p-.312*sign*sin(t*pi),-5.01+.176*cos(i*.61),1.099),
            v(p+.073*sign,-5.19+.143*sin(i*.63),10.124),r,9,.115)
    for y in (-6.,-1.,4.,8.):
        for z in (3.04,7.38):
            part(LIGHT,19.538,19.661,y-1.063,y+1.063,z,z+1.873)
            part(GREEN,19.648,19.678,y-.932,y+.932,z+.141,z+1.79)
            part(ALLOY,19.678,19.739,y-.045,y+.045,z+.14,z+1.79)
def stage(where):
    g=Mesh()
    for s in (-1,1):wall(g,s)
    g.block('cement',-12.284,12.284,-9.183,10.82,-1.631,1.041)
    g.block('step',-10.926,10.926,-9.197,10.51,1.041,1.09)
    for i in range(6):
        y=-11.218+.341*i;h=(i+1)*1.09/6
        g.box('step',(0.,y+.2,h-.141),(21.745,.404,.281))
        g.box(PEARL,(0.,y-.043,h-.029),(21.758,.115,.057))
    g.block(PEARL,-12.316,12.316,10.515,10.795,.0,12.636)
    g.block(('aea69b',.86),-8.266,8.266,9.97,10.15,1.61,9.34)
    g.block(CURTAIN,-9.763,9.763,-5.847,-5.143,8.556,10.337)
    g.block(GREY,-9.867,9.867,-5.912,-5.512,10.34,10.911)
    g.block(PEARL,-11.447,11.447,-5.875,10.7,10.906,11.55)
    # Four soffit wells, two visible beams and a shallow gable beyond.
    g.block(PEARL,-14.689,14.689,-10.805,10.784,11.871,13.514)
    g.block(LIGHT,-14.689,14.689,-10.805,10.784,11.445,11.871)
    for x in (-6.21,-1.199,1.199,6.21):
        g.box(('aaa296',.82),(x,-8.677,11.426),(2.119,2.455,.061))
        g.box(CONC,(x,-9.902,11.371),(2.121,.051,.144))
    for x in (-13.676,13.676):g.box(LIGHT,(x,-8.18,11.256),(.56,5.25,.522))
    for s in (-1,1):
        g.box(PEARL,(s*14.532,-.05,13.91),(.324,21.5,1.081))
        g.beam(ROOF,v(0.,.31,15.261),v(s*14.338,.31,13.521),.245,20.877)
    g.block(LIGHT,-14.683,14.683,-10.807,-10.376,11.482,14.447)
    g.block(ALLOY,-14.718,14.718,-10.851,-10.457,12.776,12.919)
    g.block(LIGHT,-14.683,14.683,10.37,10.778,11.516,14.447)
    for y in (-10.402,10.391):
        g.extrude(PEARL,[v(-9.,y,14.017),v(9.,y,14.017),v(0.,y,15.241)],Y*.082)
    for j in (0.,3.,-3.):g.box(DARK,(j,-6.063,10.271),(.726,.494,.266))
    g.done('大舞台 / 台口、侧塔、回折幕和六级石阶',where,edge=.022)
def fabric():
    for key,c,shade in ((PEARL,'c0bdb6',.68),(LIGHT,'d7d6d3',.607),(BLUE,'7386a0',.578)):
        m,n=mats.make(key,c)
        u=n.coord()
        age=n.noise(u,3.51,4,.533)
        small=n.noise(u,99.2,3,.49)
        c0=n.tint(c,n.mix((.71,.76,.82),(1.091,1.096,1.085),n.ramp(age,.143,.827)))
        c1=n.mix(c0,'80786e',n.ramp(n.noise(n.scale(u,(.96,.97,.151)),2.116,4,.585),.622,.771,.0,.314))
        n.output(n.pbr(c1,shade,nrm=n.bump(small,.00084,.26)))
        mats.define(key,m)
    for j,c in enumerate(('8b8884','908c8a','97948f','898380')):
        m,n=mats.make('梅操 / 小方砖 '+str(j),c)
        u=n.coord();x,y,_=n.split(n.scale(u,(8.655,8.547,1)))
        def joint(v):
            f=n.math('FRACT',v)
            return n.ramp(n.math('MINIMUM',f,n.math('SUBTRACT',1.,f)),.002,.032)
        t=n.math('MINIMUM',joint(x),joint(y))
        age=n.noise(u,2.77,4,.55)
        water=n.ramp(n.noise(u,.339,5,.651,.016),.512,.617)
        col=n.tint(n.mix('474346',c,t),n.mix((.618,.716,.832),(1.2,1.29,1.27),age))
        col=n.tint(col,(.518,.593,.701),water)
        n.output(n.pbr(col,n.ramp(water,.05,.92,.639,.193),nrm=n.bump(n.add(t,n.mul(.21,age)),.0027,.419),**{'Coat Weight':n.mul(.317,water),'Coat Roughness':.178}))
        mats.define('cinema_g'+str(j),m)
def floor(where):
    g=Mesh();r=random.Random(50119)
    g.block(CONC,-38.2,38.,-49.,8.36,-2.8,-.036)
    pattern=['cinema_g'+str(j)for j in range(4)]
    for j in range(24):
        y=-47.995+j*2.34
        for i in range(33):
            x=-37.039+i*2.311
            if y>-7. and abs(x)<18.62:continue
            g.box(r.choice(pattern),(x,y,-.028),(2.292,2.32,.056))
        if j%2==1:g.box(('9c665f',.54),(-.054,y,.003),(76.23,.122,.013))
    for i in range(-8,9):
        g.box(('99605f',.54),(4.622*i,-29.076,.006),(.169,39.611,.018))
        for a in (-.279,.279):g.box(('ba9d72',.678),(4.622*i+a,-29.074,.004),(.067,39.61,.016))
    g.done('梅操 / 广场红格砖',where)
def benches(where):
    r=random.Random(293884)
    g=Mesh()
    for j in range(38):
        z=.263*(j+1);y=-48.964-j*1.008
        g.box((CONC,LIP,CONC)[j%3],(.11,y,z-.778),(76.569,1.009,1.554))
        g.box(PEARL,(.11,y+.462,z-.056),(76.572,.11,.12))
        for x in (-36.7,-24.6,-12.41,.0,12.41,24.6,36.7):
            g.box(PEARL,(x,y+.704,z-.199),(1.68,.413,.135))
        if j in (0,1,12,21,22,37):continue
        for x in (-30.63,-18.351,-6.18,6.18,18.351,30.63):
            if abs(x)<10. and 8<=j<=19:continue
            if j%4 and abs(x)>27 and r.random()<.32:continue
            beam=r.choice([WOOD,('74553d',.603),('856348',.643),('926341',.622)])
            for offset in (-.158,.048):
                g.box(beam,(x,y+offset,z+.44),(9.511,.185,.073))
            for off in (-4.141,-1.39,1.39,4.141):g.box(GREY,(x+off,y-.067,z+.194),(.087,.342,.398))
    # Projection booth looks down the seating rake. Slit paired with a service door.
    g.block(PEARL,-2.338,6.311,-65.717,-58.312,2.19,7.167)
    g.block(ROOF,-2.609,6.593,-65.913,-58.043,7.167,7.375)
    g.block(CONC,-2.683,6.659,-65.947,-58.012,7.037,7.149)
    for x in (-.876,1.472,3.813):
        g.box(GREEN,(x,-58.301,5.763),(1.462,.106,.824))
        g.box(GREY,(x,-58.182,6.214),(1.736,.421,.078))
    g.box(GREEN,(6.33,-63.26,5.155),(.069,1.448,2.287))
    for s in (-1,1):
        for y in (-12.,-29.,-47.,-64.,-82.):
            p=v(36.588*s,y,max(0.,(-y-46.989)*.263))
            g.cylinder(GREY,p,p+Z*6.87,.123,8,.073)
            for j in (-1,1):
                b=p+Y*.394*j+Z*6.849
                g.beam(ALLOY,p+Z*6.27,b,.069,.075)
                g.ball(LIGHT,b,(.21,.18,.231),8,5)
    g.done('梅操 / 阶梯、木凳和放映室',where)
def service(where):
    g=Mesh()
    for x,y,s,t in [(50.43,-18.781,9.764,43.25),(46.46,6.791,17.733,7.62)]:
        g.box(PEARL,(x,y,.863),(s,t,5.115))
        g.box(ROOF,(x,y,3.522),(s+.253,t+.184,.211))
    for j in range(16):g.box(GREEN,(45.56,-39.+j*2.69,2.31),(.106,1.711,.933))
    g.done('广场东侧 / 服务房',where)
def build(where):
    patch=asset('梅园 / 小操场和放映台')
    fabric();stage(patch);floor(patch);benches(patch);service(patch)
    r=random.Random(108716)
    for s in (-1.,1.):
        for j in range(5):
            x=s*(27.26+j*3.491);y=r.uniform(6.44,9.492)
            size=r.uniform(2.141,2.431)
            put(garden.tree(r.choice(('camphor','plane','privet')),92+j%2,2,'spring',False),'梅操 / 幕后林',patch,v(x,y,-.421),r.random()*tau,size)
    for i,x in enumerate([-23.72,-17.67,-9.225,-2.381,6.39,12.217,19.727]):
        put(garden.tree('plane' if i%4==0 else 'camphor',201+i%3,2,'spring',False),'梅操 / 北侧树冠',patch,
            v(x,24.859+r.uniform(-.771,1.235),1.259),r.uniform(0,tau),(1.416,1.144,r.uniform(2.717,3.45)))
    for i,x in enumerate([-36.6,-24.52,-12.38,.15,12.499,24.628,36.811]):
        for j in (3,12,22,33):
            if i==3 and j==12:continue
            y=-49.-1.008*j
            put(garden.tree('camphor' if (j+i)%4 else 'plane',212+i%2,2,'spring',False),'梅操 / 看台树影',patch,
                v(x+.832,y,.263*(j+1)-.22),r.random()*tau,r.uniform(.764,1.082))
    return put(patch,'梅园露天电影院',where,ORIGIN_PT,ANGLE)
