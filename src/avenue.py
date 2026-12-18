"""Sakura promenade section, cut-stone wall, asphalt and Shizishan courtyard gardens."""
from geo import *
from garden import tree,hedge,groundcover,ivy,NAMES
from sakura import cherry
from scatter import Grove, catalog
import dorm,oldlib,cine
from functools import lru_cache
axis=[(-172,-9.1),(-105,-7.82),(-67.528,-4.816),(-53.668,-3.258),(-40.74,-2.125),(-27.918,-1.116),(-11.169,-.314),(-3.3,0),(0,0),(19.545,.158),(43.382,.368),(72.926,.583),(93.327,.786),(109.133,.722),(113.258,.516),(128.218,-.414),(161.041,-3.578),(216.175,-9.665),(314.272,-19.061)]
def road_y(x):
    for (a,b),(c,d) in zip(axis,axis[1:]):
        if x<=c:return mix(b,d,(x-a)/(c-a))
    return axis[-1][1]-.094*(x-axis[-1][0])
def road_z(x):
    if -3.42<=x<=3.42:return 0
    if x<0:return max(-1.34,(x+3.42)*.0091)
    return (x-3.42)*.0031+.015*max(0,x-104)
def street(x,y=0,z=0):return v(x,road_y(x)+y,road_z(x)+z)
def paving(x,y):
    # Same metre-wide tessellation as body(). Keep the planted foot fixed in
    # world space as the opposite foot passes the crest of the avenue.
    i=floor(x)
    return mix(road_z(i),road_z(i+1),x-i)+.00019
def bed(x,y):
    # strip of irregular planted ground between the low retaining wall and the upper path
    t=clamp((y-road_y(x)-3.274)/(6.16-road_y(x)-3.274))
    return mix(road_z(x)+.424,1.319,t)+.11*sin(t*pi)*(.38+.47*sin(x*1.603+y*2.17)+.19*cos(x*6.29+y*1.089))
def cross(p,x,y):
    a=V(p);return a+v(x,y)
def avenue_grade(x,y):
    if y<road_y(x)+3.16:return road_z(x)
    if abs(x)<=3.21:return dorm.grade(y,True)
    if y<6.154:return bed(x,y)
    if y<9.14:return 1.32
    return 1.31
def retaining(g,a,b,r,near):
    x=a
    while x<b-.047:
        m=min(b,x+r.uniform(.51,1.11))
        t=(x+m)/2
        angle=atan2(road_y(m)-road_y(x),m-x)
        q=rotz(angle);p=street(t,3.307,.015)
        for j in range(2):
            left=-.5*(m-x)+.004;right=-left
            h=.207
            # Broken random polygonal joints in dark masonry, with a flat coping.
            if near:
                pts=[v(left,.0,j*h+.008),v(right,.0,j*h+.006),v(right,.0,j*h+.18),v(right*.5,.0,j*h+.213),v(left+.054,.0,j*h+.207),v(left,.0,j*h+.173)]
                g.extrude(r.choice(['worn','base_stone','dampbase',('tint','worn',.72)]),[p+q@a-Y*.162 for a in pts],q@Y*.186)
        g.box('base_stone',p+Z*.444,(m-x-.004,.324,.074),q)
        x=m
    g.grid('cement',[[street(x,3.162,h) for x in np.linspace(a,b,max(2,round((b-a)/.7)))] for h in [-.2,.433]],sm=False)
def body(where,radius=138):
    g=Mesh();paths=Mesh();h=Mesh();r=random.Random(22)
    xs=np.linspace(-radius,radius,round(radius*2)+1)
    g.grid('road',[[street(x,y) for x in xs] for y in (-3.19,3.17)],sm=False)
    g.grid('wetstone',[[street(x,y,z) for x in xs] for y,z in [(-5.09,.101),(-3.24,.101),(-3.198,.091),(-3.178,-.025)]],sm=False)
    g.grid('loam',[[street(x,y,z+sin(.17*x+.44*y)*min(.513,abs(y+5.09)*.03)) for x in xs] for y,z in [(-66,-4.),(-34,-2.82),(-17,-1.3),(-9,-.17),(-5.09,.087)]])
    for sign in (-1,1):
        g.grid(('#b9b6aa',.45),[[street(x,sign*(3.002+d),.0018) for x in xs] for d in (-.04,.04)])
    for k in range(round(-radius/3.54),round(radius/3.54)):
        x=k*3.54+.23;n=1.87
        a=atan2(road_y(x+n)-road_y(x),n)
        if abs(x)>4:
            # Match the two edge strips, including the break points of the actual road mesh.
            lo=x-.5*n*cos(a);hi=x+.5*n*cos(a)
            ends=[lo]+list(range(floor(lo)+1,ceil(hi)))+[hi]
            def vertex(t,off):
                j=floor(t)
                return v(t,mix(road_y(j),road_y(j+1),t-j)+off,paving(t,0)+.00101)
            paths.grid(('#d8b650',.449),[[vertex(t,off)for t in ends]for off in (-.0695,.0695)],sm=False)
        if k%2==0:
            for y in (-2.788,2.85):
                p=street(x,y);p.z=paving(x,y)-.0025
                slope=atan2(paving(x+.235,y)-paving(x-.235,y),.47)
                q=rotz(a)@Q(Y,-slope)
                paths.box('iron',p,(.47,.26,.008),q)
                for j in range(7):paths.box('joint',p+q@v(.057*(j-3),0,.004),(.025,.207,.004),q)
    for a,b in [(-radius,-57.14),(-50.39,-3.41),(3.41,51.503),(58.261,radius)]:
        xx=np.linspace(a,b,round((b-a)*2.5))
        rows=[]
        for f in np.linspace(0,1,12):
            row=[]
            for x in xx:
                y=mix(road_y(x)+3.3,6.16,f)
                row.append(v(x,y,bed(x,y)))
            rows.append(row)
        g.grid('grass',rows)
        retaining(h,a,b,r,min(abs(a),abs(b))<4)
        # The elevated east-west access path is level with the first landing.
        g.block('loam',a,b,6.148,15.85,-.49,1.24)
        for i,(start,end) in enumerate([(6.15,6.325),(6.325,8.923),(8.923,9.106)]):
            g.block('wetstone' if i==1 else 'granite',a,b,start,end,1.143,1.32 if i==1 else 1.338)
        g.block('grass',a,b,9.089,14.712,1.201,1.31)
        for x in range(ceil(a),floor(b),2):paths.box('joint',(x,7.625,1.3204),(.01,2.58,.002))
        for x,side in [(a,-1),(b,1)]:
            h.block('dampbase',x-side*.09,x+side*.024,road_y(x)+3.18,6.159,-1.626,.459)
            h.block('dampbase',x-side*.095,x+side*.013,6.15,13.73,-1.056,1.319)
            h.grid('base_stone',[[street(x,3.16,-.15),v(x,6.162,.203)],[street(x,3.16,.397),v(x,6.162,1.319)]])
    for x in (-53.79,0,54.87):
        h.block('dampbase',x-3.36,x+3.36,3.164,6.14,-1.013,-.023)
        h.block('dampbase',x-3.23,x+3.23,6.14,9.139,-1.003,1.092)
        h.block('dampbase',x-3.21,x+3.21,9.138,13.1,1.001,1.305)
        if x<-.1:
            # local apron, extending the approach where the road bends downhill
            h.grid('wetstone',[[street(a,3.157) for a in (x-3.36,x+3.36)],[v(a,3.161,-.017) for a in (x-3.36,x+3.36)]])
        for s in [-1,1]:
            h.box('dampbase',(x+s*3.26,7.63,.689),(.45,3.026,1.26))
    g.done('樱花大道 / 道路与分层花池',where)
    paths.done('路缘 · 分车线与雨箅',where)
    h.done('毛石挡墙 · 低阶基础',where,edge=.008)
def lanterngroup():
    g=Mesh()
    g.lathe('steel',(0,0,0),[(.115,.0),(.115,.42),(.084,.478),(.076,1.35),(.057,5.57)],12)
    g.tube('steel',curve([(0,0,5.546),(0,0,5.828),(0,-.34,6.15),(0,-.73,6.34),(0,-1.39,6.452)],6),.034,8)
    g.ball('steel',(0,-1.449,6.476),(.177,.379,.084),14,8)
    g.ball('wall',(0,-1.516,6.44),(.149,.261,.061),14,8)
    return g.mesh('林荫灯')
def garden(where,season='spring',quality=1,side=True,av=72,wind=True,window=False,aerial=False):
    import garden as flora
    r=random.Random(176)
    lamp=lanterngroup()
    for x in [-62,-38,-8.4,19.8,47,76.4,99.6]:
        if abs(x)>av:continue
        at=street(x,3.861)
        at.z=bed(x,at.y)
        put(lamp,'沿路 · 路灯',where,at)
    for a,b in [(-101,-57.2),(-50.28,-3.69),(3.68,51.402),(58.48,123)]:
        a=max(a,-av);b=min(b,av)
        if a>=b:continue
        pts=[street(x,3.666,.508) for x in np.linspace(a,b,ceil((b-a)/2.5)+1)]
        hedge(where,pts,'ilex',.827,.725,2 if quality<=1 and min(abs(a),abs(b))<6 else 3,37+round(b),season)
        ww=range(ceil(a)+1,floor(b),6)
        for x in ww:
            kind=r.choice(['photinia','privet','ilex'])
            if min(abs(x),abs(x+4))>20 and r.random()<.42:continue
            hedge(where,[v(x,9.966,1.317),v(min(b,x+4.99),9.966,1.317)],kind,1.275,1.05,2 if abs(x)<16 and quality==1 else 3,r.randrange(10000),season)
    if quality<=1:
        for s in [-1,1]:
            groundcover(where,(3.631*s,4.051,19.3*s,6.147),bed,1,season,17+s)
            groundcover(where,(3.411*s,9.139,15.545*s,11.993),1.307,1,season,23+s)
            for i in range(2):ivy(where,(s*(4.27+i*3.33),11.945,1.282),0,r.uniform(.715,1.946),1.97,seed=424+i+s)
    # Irregular rows interrupted by stair access. Older trees are staggered along the lower bed.
    for s in [-1,1]:
        x=5.27 if s<0 else 6.49
        i=0
        while x<av:
            a=s*x
            if min(abs(a+53.79),abs(a-54.87))>4.12:
                y=road_y(a)+r.uniform(4.27,5.12)
                z=bed(a,y)
                lod=clamp(1 if x<7 else 2 if x<17 else 3 if x<34 else 4,quality,4)
                if aerial:lod=3
                k=(31 if s==-1 else 82) if i==0 else (31+((i*17+43*s)%6)*9 if lod<4 else 19+(i*23%3)*11)
                size=(1.073 if s<0 else 1.05) if i==0 else r.uniform(.863,1.31)
                if i in (2,5,9):size*=.724 if s<0 else .807
                if i in (1,4,8) and s>0:size*=1.143
                q=rotz(r.uniform(-.43,.29))@Q(X,r.uniform(.084,.29))
                if aerial and abs(a)<9:
                    size*=.881
                    if a>0:q=rotz(-.572)@Q(X,.033);a+=.571
                put(cherry(k,lod,season,1.,True,wind and lod<=3),f'染井吉野 · {a:.2f}m',where,v(a,y,z),q,size)
                if i%2 and x<45:
                    put(cherry(38+(i%3)*4,max(quality,3),season,.91,False,wind and lod<=2),'上排樱',where,(a+2.43,10.911,1.307),r.uniform(-.41,.71),r.uniform(.78,1.23))
            i+=1;x+=r.uniform(4.36,6.643)
    for x in (-57,-27,-15.77,16.61,43.7,79.4,104.5):
        if abs(x)>av or abs(x+54)<3:continue
        if aerial:continue
        kind='ginkgo'
        near=window and x==16.61
        lod=2 if near else 3 if abs(x)<78 and quality<=2 else 4
        put(tree(kind,19 if x<10 else 39,lod,season,wind),NAMES[kind]+' / 樱花大道',where,(x,9.647 if near else 10.473,1.3),r.uniform(0,tau),r.uniform(1.63,2.02)*(.588 if near else 1.))
    if not side:return
    for k,(xx,y0) in enumerate([(-av,-10.215),(-av,-17.255),(-av,-30.703)]):
        while xx<av:
            kind=r.choice(['camphor','osmanthus','privet','camphor','camphor','privet'] if k<2 else ['camphor','cypress','ginkgo','sequoia'])
            lod=(max(quality,2) if k==0 and abs(xx)<10 else 3 if abs(xx)<78 and k<2 else 4)
            p=street(xx,y0+r.uniform(-1.45,.4),-.11-k*.76)
            put(tree(kind,r.choice([9,44,66]) if lod>=3 else 9,lod,season,wind and lod<=2),NAMES[kind],where,p,r.uniform(0,tau),r.uniform(.863,1.402)*(1+.35*k))
            xx+=r.uniform(4.53,7.16)
    if quality<=2:hedge(where,[street(x,-5.64,.054) for x in range(-av,av+1,3)],'privet',1.24,1.417,2,156,season)
def terrace(where,season='spring',quality=1,wind=True,perimeter=True):
    r=random.Random(375)
    if quality<=2:
        # Short lateral growth over the upper side wall, behind the roofed opening.
        from garden import sprays
        sr=random.Random(681)
        limb=Mesh();spr=Grove('迎风侧枝 / 圆柏',sprays('cypress',2,'spring'),.037 if wind else 0,3.546)
        for sign,level,span in [(-1,19.684,3.54),(1,19.993,3.118)]:
            base=v(sign*(5.523 if sign<0 else 5.97),58.985,level-.253)
            path=[base,base+v(-sign*.75,.124,-.091),base+v(-sign*span*.68,-.14,.117),base+v(-sign*span,-.364,.29)]
            limb.tube('camphor',path,[.086,.068,.032,.012],8)
            for j in range(20):
                t=(j+.34)/20
                p=arc(path,t)
                tip=p+v(sr.uniform(.24,.65)*-sign,sr.uniform(.12,.731)*(-1 if j%2 else 1),sr.uniform(-.302,.407))
                limb.tube('twig',[p,tip],[.022,.006],6)
                for k in range(7):
                    u=mix(p,tip,(k+1)/7)
                    d=(tip-p)*.62+Z*sr.uniform(.017,.73)+polar(sr.uniform(0,tau),.29)
                    spr.add(u,basis(d,sr.random()*tau),sr.uniform(.633,.929),sr.randrange(10))
        limb.done('樱顶 · 柏枝',where);spr.done(where)
    # Shoot-height silhouette and negative space are constrained by CC-66 / CC-13.
    trees=[('cypress',-10.41,72.51,1.077,63),('cypress',-12.52,74.444,1.012,172),('cypress',-9.066,75.89,1.026,30),
           ('cypress',10.561,72.615,1.138,27),('cypress',12.672,75.487,1.007,55),('cypress',9.128,75.08,1.039,11)]
    for i,(kind,x,y,k,seed) in enumerate(trees):
        ob=put(tree(kind,seed,max(quality,2),season,wind),NAMES[kind]+' / 馆前',where,(x,y,17.917),r.uniform(0,tau),(k*1.25,k*1.198,k))
    for s in [-1,1]:
        for j,(kind,a,y,k) in enumerate([('cypress',5.544 if s<0 else 5.949,58.986,.865 if s<0 else .69),('photinia',10.321,57.957,1.117),('osmanthus',17.13,58.442,1.116),('camphor',23.33,58.564,.96),('camphor',35.66,58.671,1.203),('photinia',19.13,74.216,.95),('camphor',27.302,73.707,1.08)]):
            lod=clamp((2 if j<=2 else 3) if quality<=2 else quality,quality,4)
            seed=[74,13,61,42][j%4]+s
            x=s*a
            scale=(1.536 if s<0 else 1.623,k,k) if j==0 else k
            angle=r.uniform(0,tau)
            q=Q(Y,(-s)*.087)@rotz(angle) if j==0 else rotz(angle)
            put(tree(kind,seed,lod,season,wind and lod<=2),NAMES[kind]+' / 南坡',where,(x,y,17.665 if y<61 else 17.857),q,scale)
        if quality<=2:
            hedge(where,[(s*5.96,56.99,17.78),(s*25.39,56.99,17.78)],'privet',.852,.797,2,101+s,season)
            groundcover(where,(s*5.682,56.68,s*17,60.932),17.793,2,season,472+s,23)
            ivy(where,(s*8.46,56.30,15.676),0,2.03,4.106,612+s)
        for k in range(12 if perimeter else 0):
            y=64+k*5.1
            kind=r.choice(['camphor','camphor','plane','ginkgo'])
            put(tree(kind,[9,44,66][k%3],4,season,False),NAMES[kind],where,(s*r.uniform(32,43),y,17.792),r.uniform(0,tau),r.uniform(.88,1.53))
def construct(quality=1,season='spring',full=True,extent=68,wind=True,interior=False):
    dorm.build(lod=0 if quality<=1 else 1,full=full,interior=interior)
    oldlib.build(lod=0 if quality<=1 else 1)
    oldlib.plaza(layer('北院 / 樱顶'),quality<=1)
    body(layer('实景 / 林荫道'))
    garden(layer('狮子山 / 樱花大道'),season,quality,full,extent,wind)
    terrace(layer('狮子山 / 樱顶 · 植被'),season,quality,wind)
def study(args):
    import campus
    s=bpy.context.scene;s.frame_start=1;s.frame_end=360
    cine.sky('spring',az=-61,alt=34,sun=3.75,fill=1.38,ex=.821)
    construct(quality=1,full=True)
    check={'reveal':((0,52.6,17.275),(0,95.,30.56),22),'facade':((0,55.,19.13),(0,81.,25.66),21),'road':((0,-3.45,1.61),(0,17.5,8.03),22),'above':((-.1,29,10.1),(0,47.,17.72),30),
      'east':((-11.43,-.92,1.52),(7.72,-1.35,3.56),37),'outside':((-4.10,-1.02,1.56),(-.74,5.145,3.51),26),'portrait':((-4.07,.46,1.6),(-3.02,4,2.721),58),
      'crossing':((.21,17.121,dorm.grade(17.121)+1.629),(-.094,27.12,10.51),26),'down':((.79,27.116,dorm.grade(27.116)+1.609),(0,9,2.991),28)}
    for k in [45.,47.,49.,51.,53.]:
        check['exit'+str(int(k))]=((.03,k,1.6+dorm.grade(k)),(0,96,30.732),22)
    cine.aim(cine.camera(lens=22),*check['road'][:2])
    dest=args[1] if len(args)>1 else 'avenue_01'
    save(ROOT/'shots'/'Gardens.blend')
    campus.test_views(dest,list(check)+['cc66r','cc13r','cc4','cc58r','cc11r','cc42r'],18,1312,check)
