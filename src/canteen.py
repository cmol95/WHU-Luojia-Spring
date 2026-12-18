"""Plum Garden · campus dining hall. One continuous building, shot-aligned in hall.py."""
from geo import *
from hall import C,anchor,AZ,A,P
from ornament import label
from functools import lru_cache
import cine,mats
CF=json.loads((ROOT/'reference/geography/civic_cameras.json').read_text('utf8'))['mei']
H=CF['ceiling'];PX=CF['xp'];STEP=CF['xstep'];CY=CF['ybar'];SY=CF['span']
FIRST=CF['xb'];SPACE=CF['spacing'];W=CF['width'];D=CF['depth']
GLAZE=('f1efe6',.256);STEEL=('383938',.27,.732);WHITE=('f2f1ea',.423);WARM=('light','ffe9bf',4.7);LED=('light','e3f6ff',5.1)
CXT=17.346
def local(g,name,where,edge=0.):return g.done(name,where,anchor,A,edge=edge)
def edge(x):
    line=[(-23.01,9.97),(-16.47,9.74),(-11.46,11.15),(-5.96,13.37),(.19,15.45),(5.05,16.66),(10.74,17.6),(15.5,18.19),(20.82,18.14),(28.87,17.66),(38.91,16.76),(56.87,14.)]
    i=max(0,min(len(line)-2,len([1 for u,y in line if u<x])-1))
    (a,y),(b,z)=line[i:i+2];return mix(y,z,(x-a)/(b-a))
def shine(c):return (c,.195,.031)
@lru_cache(None)
def daylight():
    m,n=mats.make('窗吧 / 透光窗','a9c1c4')
    low=n.pbr('b3c9d3',.079,.166,**{'Coat Weight':.43})
    tr=n.shader('BsdfTransparent',Color='f9faff')
    shader=n.blend(low,tr,.913)
    n.output(shader)
    return m
def mount(where):
    shell=layer('梅园 / 外壳与出入口',where);g=Mesh()
    # OSM footprint retained even on the sheltered staff wing.
    xy=[A.inverted()@(v(*xy,0)-v(*C['center'],0)) for xy in C['xy'][:-1]]
    from plum_annex import make,crop
    g.extrude('paint',[r-Z*1.242 for r in xy],Z*1.191)
    make(g,xy)
    def soffit(m,shape,z,d):
        # U stair cut-out reaches the back of the slab. Keep across both the ceiling and upper floor.
        out=[]
        for u,t in zip(shape,shape[1:]+shape[:1]):
            out.append(u)
            if u.x<43.415 and t.x>46.591 and u.y<-9.:
                left=mix(u.y,t.y,(43.415-u.x)/(t.x-u.x))
                right=mix(u.y,t.y,(46.591-u.x)/(t.x-u.x))
                out.extend([v(43.415,left),v(43.415,-5.324),v(46.591,-5.324),v(46.591,right)])
        g.extrude(m,[q+Z*z for q in out],Z*d)
    soffit('paint',xy,H+.11,.53)
    def flank(a,b,w=.337,kind='paint',height=H+.21):
        a=V(a);b=V(b);dist=(b-a).length
        g.box(kind,(a+b)*.5+Z*((height-.058)*.5),(dist+.048,w,height+.058),atan2(b.y-a.y,b.x-a.x))
    for a,b in zip(xy,xy[1:]+xy[:1]):
        mid=(a+b)*.5
        if max(a.x,b.x)>=-22.972 and (mid.y<-7.41 or mid.x>55.61):
            if a.x<-22.973:a=a.lerp(b,(-22.97-a.x)/(b.x-a.x))
            if b.x<-22.973:b=b.lerp(a,(-22.97-b.x)/(a.x-b.x))
            flank(a,b,height=12.05)
    g.block('wall',-21.85,54.954,-12.95,-10.73,-.079,12.092)
    g.block('paint',-22.05,-21.677,-18.51,-10.73,-.088,12.062)
    g.block('paint',54.754,55.08,-12.916,-10.73,-.081,12.05)
    for x in (-21.85,54.932):
        g.block('paint',x-.16,x+.16,-10.78,edge(x),-.188,12.072)
        g.block('joint',x-.18,x+.18,-10.79,edge(x),-.08,.141)
    for x0,x1,level in [(-21.85,10.833,0),(21.87,54.94,0),(-21.85,54.94,4.23),(-21.85,54.94,8.166)]:
        n=round((x1-x0)/(2.78 if not level else 2.147))
        for i in range(n):
            l=mix(x0,x1,i/n);u=mix(x0,x1,(i+1)/n)
            p=v(l,edge(l),level);q=v(u,edge(u),level);t=(p+q)*.5
            L=(p-q).length;r=rotz(atan2(q.y-p.y,q.x-p.x))
            def part(m,xx,y,z,xs,ys,zs):
                g.box(m,t+r@v(xx,y,z),(xs,ys,zs),r)
            for z,w in [(-.019,.352),(.25,.242),(3.461,.692),(3.946,.492)]:part('paint',0,0,z,L+.044,.4,w)
            part('granite',0,.101,.129,L+.012,.285,.295)
            strip= .613 if level else (.435 if i%2 else .198)
            if i>0 and i%4==0 and not level:strip=1.51
            part('paint',-L*.5+strip*.5,0,1.755,strip,.42,3.327)
            w=L-strip;cx=strip*.5
            pane='darkglass' if level else daylight()
            part(pane,cx,0,1.732,w,.014,2.837)
            for h in [.343,1.061,2.644,3.134]:part(STEEL,cx,0,h,w,.083,.046)
            for k in [-1,0,1]:
                part(STEEL,cx+k*(w*.5-.025),0,1.734,.052,.088,2.803)
            if level:
                part('paint',cx,.22,3.158,w+.148,.28,.154)
                part('paint',cx,.21,.398,w+.129,.213,.128)
                for k in (-1,1):part('paint',cx+k*w*.5,.216,1.781,.14,.155,2.861)
                for k in (-1,1):
                    part('iron',cx+k*.306*w,.11,1.722,.022,.037,2.841)
                    part('iron',cx+k*.201*w,.108,1.722,.022,.037,2.841)
            elif i%4==0:
                part(STEEL,-L*.5+strip*.5,-.216,1.744,.286,.058,3.372)
                for z in [1.13,1.764,2.389]:part('steel',-L*.5+strip*.5,-.252,z,.281,.016,.022)
    for x0,x1 in [(10.833,14.989),(19.70,21.87)]:g.block('paint',x0,x1,17.94,18.31,0.,8.097)
    g.block('paint',10.833,21.87,17.94,18.31,3.053,4.606)
    for x in [15.33,16.361,17.396,18.432,19.461]:
        g.box('darkglass',v(x,18.077,5.598),(.844,.344,2.1))
        for sx in [-.34,0,.34]:g.box('iron',v(x+sx,18.32,5.598),(.064,.091,2.108))
        for z in [4.54,5.119,6.013,6.58]:g.box('iron',v(x,18.32,z),(.717,.08,.052))
        for sx in [-.444,.444]:g.box('paint',v(x+sx,18.189,5.606),(.167,.541,2.16))
    g.block('paint',12.031,20.826,17.99,18.33,6.61,7.87)
    g.block('paint',11.831,21.933,17.943,18.64,6.749,6.912)
    g.block('paint',11.831,21.933,17.943,18.64,7.721,7.927)
    g.block('paint',12.316,13.642,17.615,18.722,0,7.081)
    local(g,'梅园食堂 / 建筑边界与临街窗廊',shell,.009)
    door(shell)
def door(where):
    g=Mesh();f=CXT;ht=CF['topdoor'];y=18.122
    for x in [f-2.359,f+2.359]:
        g.box(STEEL,v(x,y,1.522),(.16,.23,3.079))
    g.box('darkglass',v(f,y,ht-.339),(4.724,.32,.697))
    g.box(('262428',.36,.21),v(f,y+.164,ht-.362),(4.643,.023,.645))
    label('梅 园 学 生 食 堂',('eee2ce',.361,.2),P(f,y+.193,ht-.339),.389,where,AZ+pi,extrude=.009)
    for i in range(6):
        turn=(-1 if i<3 else 1)
        x=f+(i-2.5)*.768
        if i in [2,3]:
            r=rotz(turn*1.403)
            mid=v(x+turn*.384,y,0)+r@v(-turn*.384,0,0)
        else:r=rotz(0);mid=v(x,y,0)
        def panel(m,p,d):g.box(m,mid+r@V(p),d,r)
        panel('glass',(0,0,1.193),(.748,.018,2.352))
        for side in [-1,1]:
            panel(STEEL,(side*.365,0,1.193),(.042,.073,2.352))
            if i in [2,3]:panel('steel',(-turn*.318,side*.114,1.184),(.033,.028,1.153))
        for z in [.07,2.32]:panel(STEEL,(0,0,z),(.767,.084,.115))
        panel(('869449',.444),(0,0,1.026),(.727,.025,.064))
    g.block('granite',10.66,21.9,18.16,20.223,-.431,.001)
    for n in range(2):g.block('step',14.782,19.95,20.19+n*.35,20.54+n*.35,-.481,-.138*(n+1))
    g.block(('ab2225',.813),14.839,19.89,17.549,20.246,.004,.017)
    for side in [-1,1]:
        x=f+side*CF['pier']
        for z0,z1,w,m in [(-.433,.078,1.354,'base_stone'),(.078,.168,1.143,'paint'),(.168,.477,1.,'paint'),(.477,.561,1.089,'paint'),(.56,2.327,.853,'paint'),(2.328,2.427,1.066,'paint'),(2.426,2.91,.84,'paint'),(2.91,3.016,1.109,'paint'),(3.016,3.18,1.232,'paint')]:
            g.box(m,v(x,19.727,(z0+z1)*.5),(w,w,z1-z0))
        for k in [-.316,0,.316]:g.box('paint',v(x+k,20.18,2.653),(.157,.142,.534))
    g.block('paint',f-4.071,f+4.071,17.942,20.447,3.147,3.302)
    g.block('paint',f-4.176,f+4.176,17.932,20.568,3.236,3.303)
    a1=v(f,18.079,4.344);a2=v(f,20.505,3.316)
    g.extrude(('456177',.359),[a1-X*3.42,a1+X*3.42,a2+X*4.063,a2-X*4.063],Z*.044)
    for j in range(57):
        s=j/28.-1.;q=a1+X*(3.42*s);t=a2+X*(4.066*s)
        g.cylinder(('385971',.229),q+Z*.052,t+Z*.052,.047,10)
    for j in range(9):
        t=j/8.;o=a1.lerp(a2,t)+.061*Z;w=mix(3.426,4.063,t)
        g.cylinder(('456784',.287),o-w*X,o+w*X,.022,7)
    g.box('paint',v(11.95,18.445,3.284),(3.238,.626,7.319))
    for x in [10.715,13.191]:
        for h in [.563,5.978]:
            for k in [0,1,2]:
                w=.271-.092*k
                for s in [-1,1]:g.box('paint',v(x+s*w,18.774,h),(.041,.059,w*2))
                for s in [-1,1]:g.box('paint',v(x,18.779,h+s*w),(w*2+.042,.058,.047))
    label('梅园','paint',P(11.887,18.799,3.345),1.611,where,AZ+pi,vertical=True,extrude=.039,spacing=1.356)
    label('武漢大學','paint',P(13.028,18.791,1.967),.273,where,AZ+pi,vertical=True,extrude=.023)
    g.box(('b74c45',.572),v(11.001,18.781,3.76),(.24,.067,.291))
    g.box(('a52d2c',.485),v(13.03,18.785,1.209),(.189,.072,.196))
    for z in [3.111,3.124]:g.cylinder('steel',v(f,19.247,z),v(f,19.247,z+.035),.294,32)
    g.cylinder(('light','fbeedd',1.47),v(f,19.247,3.105),v(f,19.247,3.12),.253,32)
    for x in [15.281,19.365]:
        g.cylinder('steel',v(x,20.166,.019),v(x,20.166,.998),.022,12)
        g.cylinder('steel',v(x,20.166,.016),v(x,20.166,.059),.177,14,.14)
        g.ball('steel',v(x,20.166,1.003),.043,13,7)
    g.block('step',-23.5,57.,18.,35.,-1.44,-.386)
    g.block('step',-67.,-22.7,15.211,28.741,-1.44,-.411)
    g.block('step',-67.,-53.89,-14.417,16.001,-1.52,-.622)
    g.block('step',-23.4,56.961,9.697,18.501,-1.404,-.396)
    g.block('step',-23.3,56.8,12.552,18.1,-.411,-.372)
    for j in range(17):g.block('joint',-23.,57.,18.21+j,18.216+j,-.42,-.416)
    for j in range(76):g.block('joint',-21.2+j,-21.193+j,18.,35.,-.421,-.4162)
    local(g,'门廊 / 双柱与灰蓝色坡檐',where,.006)
    g=Mesh();g.box(WHITE,v(20.051,18.714,.947),(.606,.116,.69))
    for x in [19.852,20.25]:g.box('oak',v(x,18.712,.712),(.038,.04,1.391))
    for i in range(9):g.box(('#294862' if i==0 else '#697686'),v(20.063,18.784,1.221-.054*i),(.512 if i%3 else .386,.006,.031 if i==0 else .014))
    local(g,'门口 / 当日公告',where)
    o=cine.light('北檐天光','AREA',P(20.001,25.,8.),'e6f2ff',936.,(10.,6.),P(16.,18.,2.),where);o.visible_glossy=False
def columns(where):
    # Clear lacquered round supports and laser-cut dot lights, denser toward the soffit.
    g=Mesh();r=random.Random(882)
    g.cylinder(('eeeef0',.258,.084),v(),Z*(H-.013),.433,64)
    g.cylinder('joint',v(),Z*.103,.442,42)
    g.cylinder(WARM,Z*(H-.061),Z*(H-.012),.574,48)
    g.cylinder('paint',Z*(H-.013),Z*(H+.027),.637,48)
    for i in range(146):
        a=r.random()*tau;z=H-.073-r.random()**1.434*1.272
        d=r.uniform(.011,.032)
        m=WARM if i%3 else LED
        g.cylinder(m,polar(a,.428,z),polar(a,.434,z),d,7)
    c=g.mesh('梅园 / 透光圆柱')
    for j in range(-7,4):
        x=PX+STEP*j
        for y in [CY-SY*.5,CY+SY*.5]:
            if y>edge(x)-1.181 or (y>6.55 and j==-2):continue
            put(c,'顶光 / 点阵式柱饰',where,P(x,y,0),A@rotz(j*.738))
def floor(where):
    g=Mesh()
    # Edge splay repeated from the georeferenced outline.
    pts=[(-21.77,-11.451),(54.871,-11.451)]+[(x,edge(x)) for x in [54.871,38.91,28.87,20.82,15.5,10.74,5.05,.19,-5.96,-11.46,-16.47,-21.77]]
    g.extrude(shine('dedbd0'),[v(x,y,-.079) for x,y in pts],Z*.079)
    g.extrude(('c7c8ca',.507),[v(x,y,H+.034) for x,y in [pts[0],(43.41,-11.451),(43.41,-5.32),(46.6,-5.32),(46.6,-11.451)]+pts[1:]],Z*.128)
    for i in range(85):
        x=-21.23+.9*i
        g.block('wall',x,x+.004,-6.55,edge(x),-.002,.00011)
    for j in range(27):
        y=-6.+j*.9
        g.block('wall',-20.97 if y<9.76 else (-5.4 if y<13.3 else 14.92),54.39 if y<14.3 else (39.38 if y<16.36 else 26.98),y,y+.005,-.003,.00013)
    for i in range(-12,15,2):
        x=FIRST+(i-.5)*SPACE
        g.block(shine('343436'),x-.111,x+.111,-5.,edge(x)-.24,-.017,.0014)
    for y in [1.677,2.991,-3.971,-1.691]:g.block(shine('2a2d2b'),-21.74,54.8,y-.102,y+.102,-.024,.0017)
    local(g,'厅堂 / 抛光地砖与横纹',where)
def lights(where):
    g=Mesh();w=Mesh()
    for j in range(498):
        x=-21.71+j*.154
        if x>54.71:break
        for y0,y1 in [(-3.71,1.317),(3.325,min(12.119,edge(x)-.36))]:
            g.block(('e7e7e7',.32,.169),x,x+.106,y0,y1,H-.041,H+.073)
    for y in [-4.573,2.348,12.91]:
        for j in range(76):
            x=j-21.64
            if y<edge(x)-.1:g.block(WHITE,x,x+1.01,y-1.026,y+1.03,H-.007,H+.043)
    for j in range(20):
        x=-20.738+j*3.881
        for y in [-4.706,1.636,3.016,12.41,13.75]:
            if y>edge(x)-.21:continue
            g.cylinder(STEEL,v(x,y,H-.015),v(x,y,H+.051),.092,18)
            g.cylinder(LED,v(x,y,H-.019),v(x,y,H),.0754,15)
        for y in [-1.087,4.636,7.661,10.2]:
            g.box(('8b8c84',.31,.053),v(x,y,H-.045),(.462,.188,.046))
            for i in range(4):
                g.box(LED,v(x-.162+i*.107,y,H-.061),(.075,.122,.023))
        g.box(('light','f0f4ff',5.38),v(x,-1.247,H-.038),(.334,4.93,.076))
        if j%2==0:
            for yc in [-1.117,7.698]:
                cx=x+1.886
                g.box(WHITE,v(cx,yc,H-.053),(.979,.979,.118))
                for i in range(7):
                    for s in [-1,1]:
                        g.box(('5b605a',.449),v(cx+s*(.286+i*.019),yc,H-.115),(.009,.776,.017))
                        g.box(('5b605a',.449),v(cx,yc+s*(.286+i*.019),H-.114),(.588,.008,.014))
    g.block(WHITE,-20.946,54.821,2.263,2.406,H-.048,H+.143)
    local(g,'顶棚 / 铝格栅、暗藏灯带和通风口',where)
    for x in [-11.,1.,13.,24.,34.,44.,52.]:
        for y,energy,span in [(-1.263,177,(8.04,4.942)),(6.859,103.,(7.817,4.88))]:
            o=cine.light('天花漫射灯','AREA',P(x,y,H-.154),'fff0d9' if y>0 else 'ecefff',energy,span,P(x,y,0),where)
            o.rotation_quaternion=A;o.rotation_mode='QUATERNION';o.visible_glossy=False
        if x>0.:
            z=edge(x)
            o=cine.light('北窗 / 漫射天光','AREA',P(x,z-.369,1.905),'d5e4ff',881.,(7.61,2.829),P(x+1.151,z-7.,1.072),where);o.visible_glossy=False


@lru_cache(None)
def veneer(c,w):
    m,n=mats.make('餐厅 / 木纹 '+c,c)
    coord=n.coord()
    p=n.scale(coord,(1.,.024,.631))
    a=n.noise(p,w,3,.578,.158);b=n.noise(p,28.16,3,.667)
    col=n.tint(c,n.mix((.451,.348,.284),(1.106,1.096,1.11),n.ramp(n.add(a,n.mul(b,.536)),.432,.945)))
    n.output(n.pbr(col,.337,0.,n.bump(a,.000078,.148),**{'Coat Weight':.423,'Coat Roughness':.275}))
    return m
def chair(high=False):
    # Bent plywood back and cantilevered rear legs. Local occupant faces -Y.
    z=.706 if high else .438
    m=veneer('592615' if not high else '996840',154.624)
    g=Mesh()
    rows=[]
    for zz,w,pos in [(z+.137,.189,.231),(z+.126,.217,.239),(z+.174,.221,.242),(z+.272,.224,.251),(z+.321,.225,.26),(z+.331,.211,.266)]:
        if high:zz=z+(zz-z)*.674
        rows.append([v(w*t,pos-.05*t*t,zz+.019*t*t) for t in np.linspace(-1,1,12)])
    g.grid(m,rows,False,True)
    back=[[r+v(0,.017,.0006) for r in row] for row in rows]
    g.grid(m,back,False,True,True)
    for k in [0,-1]:
        g.grid(m,[rows[k],back[k]])
        g.grid(m,[[r[k] for r in rows],[r[k] for r in back]])
    g.box(m,v(0,.004,z-.012),(.431,.409,.028))
    for i in (-1,1):
        for j in (-1,1):
            h=v(i*.167,j*.168,z-.031);foot=v(i*.194,j*.198,.01)
            g.beam(STEEL if high else m,foot,h,.028,.03)
            g.cylinder('iron',foot-Z*.01,foot+Z*.012,.018,7)
        g.beam(m,v(i*.167,.168,z-.047),v(i*.166,.228,z+.21*(.68 if high else 1.)),.025,.023)
        g.box(m,v(i*.174,0,z-.049),(.03,.385,.057))
        g.box(m,v(0,i*.174,z-.048),(.33,.038,.052))
    if high:
        for s in [-1,1]:
            g.box('steel',v(0,s*.191,.238),(.361,.022,.022))
            g.box('steel',v(s*.191,0,.238),(.022,.365,.022))
    return g.mesh('临窗高凳' if high else '曲木椅')
def table():
    g=Mesh();top=veneer('e3c88e',192.5)
    w=W*.5;d=D*.5
    pts=[]
    for i in range(4):
        a=i*pi*.5
        center=v((d-.041)*(1 if i in [0,3] else -1),(w-.041)*(1 if i<2 else -1),.695)
        pts.extend([center+polar(a+t*.5*pi,.041) for t in [0,.31,.72,1]])
    g.extrude(top,pts,Z*.052)
    g.box(STEEL,v(0,0,.682),(.469,.981,.043))
    g.box('iron',v(0,0,.342),(.11,.138,.655))
    g.box(STEEL,v(0,0,.012),(.451,.597,.024))
    for y in (-1,1):
        g.box(STEEL,v(-.173,.586*y,.7473),(.065,.068,.0019))
        for i in (0,1):g.box(WHITE,v(-.178,.586*y+.01*i,.7482),(.037,.004,.00078))
    return g.mesh('一桌四席 / 白蜡木饰面')
def positions():
    for n in range(-16,16):
        x=FIRST+n*SPACE
        for row,y in enumerate([8.101-CF['right']-W*.5,8.101-W*.5-.008,8.101+W*.5+.008,8.101+CF['right']+W*.5]):
            if y+W*.5>edge(x)-.617 or (15.1<x<20.86 and row==3) or x<1.05 and row==3:continue
            if n in [-11,-4,6,12] and row!=0:continue
            yield n,x,row,y
def settings(where):
    g=Mesh();stand=chair(True);low=chair(False);tbl=table()
    rng=random.Random(951)
    seats={}
    for n,x,row,y in positions():
        put(tbl,'四人桌',where,P(x,y),A)
        for a in [-1,1]:
            for b in [-1,1]:
                yaw=pi*.5 if a<0 else -pi*.5
                p=v(x+a*(.611+rng.uniform(-.009,.022)),y+b*.314+rng.uniform(-.023,.021))
                if (n,row,a,b)==(4,1,1,-1):p.x+=.041
                if (n,row,a,b)==(5,2,1,-1):p.x+=.019
                s=yaw+rng.uniform(-.048,.052)
                seats[(n,row,a,b)]=(p,s)
                put(low,'曲木椅',where,P(*p),A@rotz(s))
    for left,right in [(-6.,10.17),(22.63,28.417),(29.831,38.343),(39.22,46.004)]:
        start=v(left,edge(left)-.752,.94);end=v(right,edge(right)-.752,.94)
        delta=end-start;theta=atan2(delta.y,delta.x)
        g.box(veneer('d4b677',145.),(start+end)*.5,(delta.length,.571,.046),theta)
        for j in range(1+int(delta.length/1.82)):
            c=mix(start,end,(j+.403)/(1+int(delta.length/1.82)))
            g.box('iron',c-v(0,0,.482),(.092,.112,.917))
            g.box('iron',c-v(0,0,.927),(.396,.381,.026))
        for j in range(round(delta.length/.764)):
            u=mix(start,end,(j+.5)/round(delta.length/.764))
            p=v(u.x,u.y-.551,0.)
            if abs(((u.x-PX+STEP*.5)%STEP)-STEP*.5)<.721 and abs(p.y-CY-SY*.5)<.916:continue
            put(stand,'窗前的高脚凳',where,P(*p),A@rotz(pi+theta+rng.uniform(-.076,.154)))
    local(g,'临街 / 通长窗吧台',where,.007)
    return seats
def plants(where):
    g=Mesh();r=random.Random(277)
    plugs=[]
    for j in range(4):
        h=Mesh()
        for k in range(122):
            m=r.choice([('thin',c,.288) for c in ['59842f','6e9636','789633','85ad33','3d661c','448321','427624','537337']])
            a=k*2.3997+j+r.random()*.434
            size=r.uniform(.076,.16);p=polar(a,r.uniform(.024,.224),r.uniform(-.056,.008))
            q=rotz(a+r.gauss(0,.561))@Q(Y,r.uniform(-1.119,.21))@Q(X,r.uniform(-.853,.321))
            base=mix(p,Z*.118,.594)+v(r.uniform(-.038,.029),0,r.uniform(-.061,.076))
            h.cylinder('#7c9a40',p,base,.003,5)
            rows=[]
            for u in [0.,.152,.318,.517,.732,.889,1.]:
                b=abs(sin(pi*u))**.623*(1-u*.491)
                rows.append([base+q@v(size*(u-.206*(1.-u)*b*abs(t)),t*size*b*.514,size*(.091*sin(u*pi)-.366*u**2+.209*t*t*b)) for t in [-1,-.2,0,.25,1]])
            h.grid(m,rows)
        plugs.append(h.mesh('绿萝 / 叶簇'))
    for j in range(-6,4):
        x=PX+j*STEP+.757
        for left,right in [(x,x+1.984),(x+2.101,x+3.976)]:
            if j in [-3,1] and left>x:continue
            if right>54.714:continue
            y=CY-SY*.5+.129
            g.block(GLAZE,left,right,y-.283,y+.283,0.,.998)
            g.block('iron',left+.03,right-.03,y-.245,y+.245,.998,1.013)
            for k in range(6):
                put(r.choice(plugs),'绿萝',where,P(mix(left,right,(k+.54)/6),y,1.038),A@rotz(r.random()*tau),r.uniform(.892,1.142))
    for i in range(7):
        x=54.092 if i<4 else -20.976
        y=(5.12,8.21,11.19,13.213,5.,6.,8.)[i]
        p=v(x,y)
        g.lathe(WHITE,p,[(.192,0),(.238,.052),(.262,.398),(.293,.434),(.276,.472),(.251,.423)],21)
        g.cylinder('cedar',p+Z*.39,p+Z*1.287,.036,10,.014)
        for k in range(12):
            z=1.05+k*.058
            tip=p+polar(k*2.39,.298,z)
            g.cylinder('twig',p+Z*(z-.361),tip,.011,6,.003)
            put(r.choice(plugs),'室内观叶',where,P(*tip),A@rotz(k*2.391),1.184)
    local(g,'绿植 / 餐区隔断',where,.006)
def order(where):
    g=Mesh()
    import hot
    m=hot.brushed()
    label('文明用餐　光盘行动',('704834',.36),P(54.727,8.144,2.414),.44,where,AZ-pi/2,extrude=.012)
    for y in [7.562,8.636]:g.box(WHITE,v(54.731,y,1.887),(.021,.904,.739))
    for t in range(-2,14):
        x=20.191+(t-6)*4.447
        if x<-16.751 or x>52.19:continue
        g.box(m,v(x,-4.765,.892),(4.447,1.385,.052))
        g.box('paint',v(x,-4.765,.399),(4.447,1.351,.963))
        g.box(('303435',.135,.463),v(x,-3.998,.947),(4.447,.294,.058))
        g.box('joint',v(x,-4.08,.104),(4.443,.047,.174))
        for j in range(6):g.box(m,v(x-2.201+j*.741,-4.078,.462),(.021,.051,.79))
        g.box(('e4dcc9',.384,.201),v(x,-5.262,3.333),(4.447,.429,.575))
        for side in [-1,1]:
            c=x+1.11175*side
            g.box('glass',v(c,-5.097,2.287),(2.144,.027,1.43))
            for z in [1.594,2.976]:g.box(STEEL,v(c,-5.083,z),(2.224,.074,.077))
            for u in [c-1.108,c,c+1.108]:g.box(STEEL,v(u,-5.087,1.96),(.049,.081,2.135))
            g.box(('283233',.374),v(c,-5.03,1.622),(2.169,.134,.24))
            g.box(('light','ffeabe',6.74),v(c,-4.984,1.491),(2.087,.051,.023))
            if side>0:
                caption=['荤素小炒','风味面点','家常菜','热干面','粉面汤','小碗菜','瓦罐汤','米饭'][t%8 if t!=6 else 3]
                label(caption,'paper',P(c,-4.953,1.637),.15,where,AZ+pi,extrude=.002)
            g.box(STEEL,v(c,-4.287,1.183),(.363,.346,.527))
            g.box(('1f5c6d',.23),v(c,-4.112,1.304),(.293,.017,.123))
            g.box(('light','7bc6fd',2.12),v(c,-4.108,1.08),(.114,.015,.011))
            for k in range(3):
                p=v(c+(k-1)*.329,-4.727,.918)
                g.lathe(WHITE,p,[(.047,0),(.061,.001),(.084,.036),(.091,.057),(.085,.057),(.053,.029)],18)
                g.ball(['#b5652a','#8ba13d','#dbb36e','#9f4431'][(t+k)%4],p+Z*.041,(.073,.071,.024),10,5)
        for z in [1.01,1.614,2.187]:
            g.box(m,v(x,-8.16,z),(4.447,.629,.047))
            for j in range(9):g.cylinder(GLAZE,v(x-1.969+j*.484,-8.12,z+.027),v(x-1.969+j*.484,-8.12,z+.308),.132,14)
    for x in [-17.843,43.248]:
        g.box('paint',v(x,-7.734,1.82),(.223,4.314,3.64))
    # Staff stairs at the rear edge use two flights joined by a landing.
    for k in range(2):
        a,b=44.197+k*1.613,-9.872 if k==0 else -6.602
        for i in range(12):
            g.box('step',v(a,b+(1-2*k)*.278*i,.178*(12*k+i)+.076),(1.513,.281,.178))
        g.cylinder('steel',v(a-.728,b,.962+.178*12*k),v(a-.728,b+(1-2*k)*.278*11,.962+.178*(12*k+11)),.028,10)
    g.block('step',43.415,46.591,-6.729,-5.362,1.887,2.126)
    local(g,'配餐窗口 / 拉丝台与后厨通道',where,.004)
def trees(where):
    import garden
    g=Mesh();r=random.Random(819)
    g.block(('839645',.78),-80.,96.,17.815,86.,-3.,-.921)
    for i in range(7):
        x=5.413*i-4.231
        g.box('paint',v(x,49.34,6.51),(5.413,9.1,15.26))
        for n in range(4):
            for dx in [-1.121,1.121]:
                g.box('darkglass',v(x+dx,44.72,1.778+3.384*n),(1.586,.119,1.931))
    local(g,'窗外 / 枝叶后的宿舍',where)
    kinds=['camphor','plane','osmanthus','privet']
    types=[garden.tree(k,372+i,lod=3,season='spring',wind=False) for i,k in enumerate(kinds)]
    for j in range(53):
        x=r.uniform(-25,55);y=r.uniform(24.,45.)
        if 5.<x<23. and y<32.:continue
        if 35.7<x<48.3 and y<38.2 and j%5!=2:continue
        put(r.choice(types),'梅园 / 窗外',where,P(x,y,-.978),A@rotz(r.random()*tau),r.uniform(.626,1.18))
    for x in (33.,42.,51.):
        ob=cine.light('北窗外 / 树叶漫射','AREA',P(x,22.245,5.611),'fff9cd',8744.,(8.3,4.916),P(x+4.88,34.1,2.893),where)
        ob.visible_camera=False;ob.visible_glossy=False
        ob=cine.light('北窗外 / 草地反射','AREA',P(x,30.06,7.634),'f6feea',5364.,(9.,8.),P(x,32.,-.9),where)
        ob.visible_camera=False
def room(where):
    mats.interior_woods();mats.scans.pop('paint',None)
    mount(where);floor(where)
    columns(where);lights(where)
    seats=settings(layer('梅园 / 就餐区与窗吧台',where))
    order(layer('梅园 / 取餐区',where))
    plants(layer('梅园 / 绿萝隔断',where));trees(layer('梅园 / 窗外',where))
    return seats
