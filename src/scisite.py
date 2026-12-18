"""Old School of Science seen across the old stadium. Keep the central axis open."""
from scicoat import *
from campus import wg
import science as li,cedar,garden,sakura,cine,unit,air,geoscene as site
inv=M.inverted()
def xy(n):
    return [(inv@v(x,y,0)).xy for x,y in wg.objects['w144407'+str(n)]['xy']]
def level(x,y):
    if y<=-46.31 and y>=-52.11:return -4.692
    if y>=-24.982 and y<=31.5:
        return 0. if abs(x)<=63.412 else mix(.0,wg.height(*p(x,y).xy)-PT.z,smooth((abs(x)-63.412)/12.))
    if y<=-24.982 and y>-46.31:
        a=clamp((-y-24.982)/2.681);b=clamp((-y-27.671)/8.96)
        return -1.051*a-3.496*b
    return wg.height(*p(x,y).xy)-PT.z
def apron(where):
    g=Mesh()
    g.grid('grass',[[v(x,y,level(x,y)-.143)for x in range(-89,91,2)]for y in range(-58,58)])
    # Upper court. North links and lower access between the southern flights.
    for j in range(11):
        x0=mix(-21.118,21.592,j/11);x1=mix(-21.118,21.592,(j+1)/11)
        g.block(('tint','base_stone',1.+.068*sin(j*2.13)),x0+.007,x1-.006,-24.994,-17.485,-.226,.0)
    for k in [-1,1]:
        g.block('loam',k*17.21,k*63.317,-17.519,-10.785,-.227,-.049)
        g.block('loam',k*21.537,k*63.317,-24.953,-17.487,-.247,-.082)
        g.block('wetstone',k*23.641,k*21.386,-13.76,-10.85,-.217,-.017)
        for i in range(32):
            x=k*(5.129+i*1.684)
            g.block('dampbase',x,x+1.686*k,-40.18,-36.61,-4.952,-4.526)
    # The maintenance path at the basement door, and a short return of fretwork.
    for j in [-1,1]:
        x=17.111 if j<0 else 17.512
        g.block('dampbase',j*x,j*(x+3.013),-17.512,-15.832,-.246,-.006)
        g.block('wetstone',j*(x+1.865),j*(x+2.998),-19.822,-15.81,-.237,.008)
        g.block('base_stone',j*(x+.027),j*(x+.447),-15.821,-11.139,-.122,-.011)
        g.block('base_stone',j*x,j*(x+13.727),-11.324,-10.875,-.184,-.007)
        li.boundary(g,(j*(x+.102),-22.79,.0),(j*(x+3.237),-22.79,-.01),.873,n=2)
        for i in range(3):
            u=-12.211-i*1.547
            g.block(IRON,j*(x+.051),j*(x+.417),u-.296,u+.304,-.038,-.009)
            for a in range(10):g.box(FRAME,(j*(x+.221),u-.27+.06*a,-.004),(.361,.016,.017))
    for k in [6118,6120,6119]:
        ps=site.path(xy(k),.291,level)
        site.strip(g,ps,1.765,'wetstone',.014,.216,fn=level)
    # Two stone stair flights ascending from the east-west ridge path.
    for start,end,depth,up,num in [(-36.726,-27.688,-4.547,-1.051,22),(-27.673,-24.973,-1.051,.0,7)]:
        for i in range(num):
            a=mix(start,end,i/num);b=mix(start,end,(i+1)/num);h=mix(depth,up,(i+1)/num)
            g.block('riser',-4.466,3.353,a,b+.022,h-.351,h-.033)
            for j in range(5):
                x=mix(-4.466,3.353,j/5)
                g.block(('tint','wetstone',.916+.04*((i+j*2)%5)),x+.003,x+1.56,a-.026,b+.009,h-.042,h)
        for x in [-4.577,3.462]:
            g.beam('base_stone',(x,start,depth+.141),(x,end,up+.092),.289,.511)
            g.cylinder(IRON,(x,start,depth+1.002),(x,end,up+.892),.029)
            for i in range(6):
                a=mix(start,end,i/5);h=mix(depth,up,i/5)
                g.cylinder(IRON,(x,a,h-.067),(x,a,h+.98),.022,9)
    g.block('wetstone',-5.271,4.512,-40.12,-36.715,-4.932,-4.545)
    g.block('road',-141.,141.,-46.291,-40.05,-4.942,-4.604)
    g.block('wetstone',-122,128,-49.116,-46.334,-4.887,-4.524)
    g.done('理学院 / 南面两段石阶和沿山步道',where,PT,A)
def grove(where):
    r=random.Random(358)
    # Two incomplete rows of cypresses. The slit looking towards the half-open
    # door is narrower on the west. Heights and taper were read from sci09/19.
    trees=asset('理学院门前 / 圆柏和雪松')
    for i,(x,y,sx,sy) in enumerate([(-6.131,-26.457,1.012,1.148),(-4.963,-28.318,1.286,1.061),
            (-9.081,-28.689,1.103,.998),(-13.922,-26.593,1.163,1.168),(-16.175,-27.952,1.148,1.39),
            (-20.773,-28.127,1.311,1.129),(-23.936,-28.902,1.209,1.318),(-27.898,-26.914,.983,.931),
            (4.144,-27.019,1.202,1.135),(7.027,-27.931,1.173,.947),(11.554,-26.072,1.037,1.011),
            (14.728,-28.636,1.409,.983),(18.836,-29.489,1.286,1.278),(22.157,-28.441,1.174,1.057),
            (29.611,-27.068,1.041,.947),(35.726,-28.527,1.201,1.333),(37.419,-24.743,1.314,.843)]):
        put(garden.tree('cypress',[119,81,234,63,51,163][i%6],2),'圆柏 / 垂直分枝',trees,
            v(x,y,level(x,y)-.163),r.uniform(0.,tau),(sx,sx*.964,sy))
    for s in [-1,1]:
        for i in range(8):
            x=s*(39.231+i*4.04+r.uniform(-1.881,1.84));y=r.uniform(-24.33,-17.57)
            put(garden.tree(r.choice(['camphor','privet','cypress','plane']),41+i%2,3),'边坡 / 林下',trees,
                v(x,y,level(x,y)-.122),r.uniform(-pi,pi),r.uniform(.788,1.186))
        for i in range(6):
            x=s*(5.244+7.611*i)+r.uniform(-.41,.577);y=-32.887+r.uniform(-2.176,1.24)
            put(sakura.cherry([31,13,26,63,57][(i+s)%5],lod=2,mass=.953,wind=True),'行道樱 / 理学院',trees,
                v(x,y,level(x,y)-.063),r.uniform(0,tau),r.uniform(1.217,1.478))
        for i in range(9):
            x=s*r.uniform(63.,83.);y=r.uniform(-38.23,34.552)
            put(garden.tree(r.choice(['camphor','plane','cypress']),131+i%2,3),'林缘',trees,v(x,y,level(x,y)-.13),
                r.uniform(0,tau),r.uniform(.941,1.587))
    for j,x in enumerate([-27.156,-20.929,-12.539,-6.016,5.071,14.749,24.375]):
        y=-36.455+r.uniform(-.023,.266)
        put(sakura.cherry([23,13,42][j%3],lod=2,mass=.984,wind=True),'落英 / 樱树',trees,
             v(x,y,level(x,y)-.09),r.uniform(-pi,pi),r.uniform(1.087,1.491))
    for x,y,size,i in [(-7.413,-33.489,.781,1),(-17.279,-31.622,.922,0),
             (10.584,-31.279,1.068,1),(15.317,-33.782,1.016,2),(38.461,-18.533,1.176,1)]:
        put(garden.tree('privet' if i<2 else 'camphor',60+i,2),'下木 / 樟与女贞',trees,
                v(x,y,level(x,y)-.113),r.uniform(0,tau),size)
    # Weight of the lower, inward-splaying boughs along the two flights.
    for x,y,j,yaw,sx,sz in [(-5.046,-31.668,98,1.317,1.32,1.03),(3.944,-30.816,103,2.317,1.25,.953),
            (22.356,-22.81,98,-.123,.917,.776),(28.091,-15.39,81,-.719,.742,.723),
            (-23.617,-18.113,98,.014,1.113,1.12)]:
        put(garden.tree('cypress',j,2),'侧柏 / 台阶两旁',trees,v(x,y,level(x,y)-.245),yaw,(sx,sx*.86,sz))
    # The projecting lower boughs make the opening slightly asymmetrical.
    put(cedar.tree(263),'雪松 / 探出柏树的一枝',trees,v(8.894,-51.571,-4.962),.147,(1.039,1.067,1.198))
    put(cedar.tree(263),'雪松 / 北侧密林',trees,v(-37.764,-19.67,-.174),.407,(1.,.991,.876))
    for x,y,s0 in [(-37.454,-47.731,.984)]:
        y=-49.874 if y<-40. else y
        put(garden.tree('sequoia',91,2),'树梢 / 针叶',trees,v(x,y,level(x,y)-.114),.616,(s0,s0,.976))
    for j in [-1,1]:
        garden.groundcover(trees,(j*19.594,-15.619,j*32.484,-11.372),-.047,lod=2,seed=93+j,rate=61)
        garden.groundcover(trees,(j*17.917,-15.674,j*19.53,-11.447),-.049,lod=1,seed=16+j,rate=94)
        garden.groundcover(trees,(j*5.09,-36.553,j*24.682,-25.582),lambda x,y:level(x,y)-.14,lod=2,seed=715+j,rate=39)
        for i in range(3):
            garden.ivy(trees,(j*(6.414+1.793*i),-21.574,.0),h=.674+sin(i*1.27)*.793,width=2.927,seed=131+i+j*31)
            garden.ivy(trees,(j*(19.321+2.193*i),-10.923,-.017),h=1.14+.341*sin(3*i),width=2.019,seed=441+i+j*31)
        # Small shrubs below the east and west basement windows.
        x=(17.111 if j<0 else 17.512)+.871
        for n in range(5):
            y=r.uniform(-15.094,-11.579)
            garden.hedge(trees,[(j*(x+.781*sin(n*4.171)),y,-.043),(j*x,y+.282,-.032)],width=.537,h=r.uniform(.162,.674),lod=2,seed=939+j*27+n)
    put(trees,'理学楼 / 春日的柏树',where,PT,A)
def perspective(where):
    """A measured campus backdrop, followed by an approximate skyline inferred from sci19.
    City silhouettes are real geometry. No photographic plates in the render."""
    def dress(X,Y,z):
        lx=(X-PT.x)*M[0][0]+(Y-PT.y)*M[1][0]
        ly=(X-PT.x)*M[0][1]+(Y-PT.y)*M[1][1]
        return z-site.plate(lx,ly,-86,86,-54.,52.,9.)*5.451
    site.ground(where,PT.xy,span=4860,res=7,detail=568,adjust=dress)
    site.lakeflat(where,span=5450)
    def include(x,y,d):
        a,b,_=inv@v(x,y)
        return b>41 or abs(a)>78 and b>-33
    site.buildings(where,PT.xy,radius=4750.,skip=['老理学院'],accept=include,detail=437)
    def height(x,y,k,f):
        a,b,_=inv@v(x,y)
        return min(1.,(1.144 if k!='sequoia' else .928)/max(f,.1)) if 39<b<132 and abs(a)<36 else 1.
    site.population(where,PT.xy,span=1634,accept=include,lod2=53,lod3=164,lod4=638,density=.984,rescale=height)
    site.roads(where,PT.xy,radius=581,accept=include,detail=186.)
    city(where)
def city(where):
    # Recede in three groups, separated by haze instead of a uniform wall.
    r=random.Random(12347);g=Mesh()
    for i in range(33):
        ax=[-28.44,-25.216,-21.965,-18.143,-16.286,-14.039,-11.991,-9.834,-7.129,-3.263,
            -.673,1.423,3.241,5.697,7.071,9.419,11.271,13.356,15.67,18.441,20.829,23.982,26.637,
            -26.931,-15.342,-10.127,-4.376,.147,5.333,9.857,16.56,21.4,26.28][i]
        y=r.uniform(2153.,3265.)if i<23 else r.uniform(3646.,4057.)
        proj=r.choice([20.473,19.378,17.991,22.361,23.263,25.71,27.354])+.43*sin(i*2.7)
        # Vary the positions of narrow towers relative to the dome. These are apparent
        # heights on the science hall's plane as seen from the science/stadium axis.
        proj=[22.64,21.99,19.25,29.56,19.57,23.65,18.63,19.53,23.57,21.37,
            21.81,20.98,22.74,21.35,24.43,23.14,20.66,19.63,23.92,28.53,
            19.81,18.46,21.59,19.72,23.32,21.12,19.42,21.6,22.71,19.29,
            19.54,21.03,18.5][i]+.173*sin(i*5.19)
        ztop=19.325+(proj-19.325)*(y+272.)/272.
        z=round(ztop/3.36)*3.36
        x=ax*(y+272.)/272.
        levels=round((z+23.)/3.36)
        if levels<5:continue
        t=Mesh();w=r.uniform(10.8,18.3);d=r.uniform(8.421,15.633)
        co=r.choice(['#c9beb1','#b3aaa1','#abb2b0','#8d8276','#d7cfc4','#959292'])
        glass0=r.choice([('606d77',.399),('677375',.496),('7d837f',.433)])
        t.block(co,-w,w,-d,d,-51.,z)
        t.block('#a79c92',-w-.41,w+.41,-d-.461,d+.461,z-.53,z+.044)
        t.box(co,(w*.211,1.37,z+2.511),(w*.721,d*.938,5.281))
        for k in [-1,1]:
            t.box(co,(.697*k*w,.414*d,z+1.27),(.424*w, .576*d, 2.624))
            if i%4==3:
                t.box(co,(.911*k*w,-.191*d,z*.5-11.),(.219*w,2*d,z+23.149))
                t.box(glass0,(.904*k*w,-1.21*d,z*.5-11.),(.124*w,.366,z+22.349))
        if i%5==0:
            t.box(co,(.311*w,-.628*d,z+1.038),(1.149*w,.369*d,2.411))
            t.box(IRON,(.316*w,-.631*d,z+2.34),(1.291*w,.38*d,.27))
        if i%4==1:t.cylinder(IRON,(0,2.,z+4.),(0,2.,z+15.128),.138,6)
        if i%3==1 and i%4!=3:
            t.block(glass0,-w+.49,w-.49,-d-.182,-d,-19.,z-.482)
            for j in range(14):t.box(co,(mix(.41-w,w-.41,j/13),-d-.261,(z-19)/2),(.297,.422,z+19.001))
        else:
            n=round(w*.552)
            for k in range(levels):
                tz=z-1.827-k*3.36
                for j in range(n):
                    t.box(glass0,(mix(1.515-w,w-1.515,j/(n-1)),-d-.062,tz),(2.087,.178,1.96+.304*sin(i*2.743)))
                if (k+1)%5==3:t.box(co,(0,-d-.076,tz-1.44),(2*w,.482,.361))
                if i%3==2 and k>0:
                    t.box(glass0,(.41*w,-d-.181,tz),(.578*w,.431,2.496))
                    t.box(co,(.41*w,-d-.223,tz-.812),(.594*w,.514,.726))
            for s in [-1,1]:
                for j in range(5):
                    t.box(glass0,(s*(w+.031),mix(2.-d,d-2.,j/4),(z-17.)*.5),(.132,1.39,z+16.931))
        g.join(t,v(x,y,0),rotz(r.uniform(-.736,.716)))
    g.done('对岸 / 取自远景轮廓的推演',where,PT,A)
def take(c):
    cine.sky('afternoon',az=-165.63,alt=33.78,sun=5.583,fill=1.827,ex=.461)
    w=layer('理学院 / 主楼和四座附楼')
    put(li.building(),'理学院 / 建筑组',w,PT,A)
    li.lamps(w)
    print('SCIENCE BUILT',flush=True)
    apron(w);grove(layer('理学楼前 / 行道树与侧柏'))
    perspective(layer('北望 / 湖滨与对岸'))
    print('SCIENCE SITE',flush=True)
    air.mist(139.,2916.,.768,(.358,.488,.531),.144,filter_mist=3)
    unit.track(c,p(-2.193,-271.81,19.113),p(.317,-270.31,19.542),p(.183,-9.696,10.163),p(.03,-9.883,10.392),
               lens=146.9,stop=3.126,focus=(257.06,256.201))
