"""S38 · Faculty of Science. Main hall, central dome, four labs and four ties.
Building axes, material definitions and clerestory in scicoat, landscape in scisite."""
from scicoat import *
def frame(g,x,y,z0,z1,w=1.569,cols=3,rows=2,fine=True,seed=1,curtain=False,tint=MAROON):
    """Timber casement, clear transom, internal curtain and granite reveals."""
    e=finish(0);c=finish(3)
    h=z1-z0;z=(z0+z1)/2
    o.framed(g,tint,(x,y+.144,z),(w,h),.093,.112)
    o.framed(g,OX,(x,y+.174,z),(w-.151,h-.147),.044,.106)
    g.box(c,(x,y+.086,z0-.024),(w+.099,.424,.056))
    g.box(e,(x,y+.089,z1+.008),(w+.064,.217,.039))
    width=(w-.192)/cols;unit=(h-.185)/rows
    for j in range(cols):
        q=x+(j-.5*(cols-1))*width
        for i in range(rows):
            t=z0+.091+(i+.5)*unit
            k=seed*173+i+j*7
            o.sash(g,q,y+.196,t,width,unit,tint,.134 if fine and not k%37 and i==0 else 0.,
                   side=1,bars=(2 if unit>1.52 else 1),multi=1,glass=glass(k%2),width=.026 if fine else .039,depth=.041,
                   hardware=fine and i==0 and not j%2)
    if curtain:
        # Folded drapes and non-repeating pull positions.
        rr=random.Random(seed)
        for s in (-1,1):
            dx=w*rr.uniform(.104,.447)
            n=round(dx/.046)+1
            g.cylinder(IRON,(x-w*.54,y+.424,z1-.126),(x+w*.54,y+.424,z1-.126),.018,8)
            pp=[[v(x+s*(w*.48-dx*j/n)*(1-.024*sin(i*pi/10)),y+.46+.031*cos(j*2.761)+sin(i*.878+j*.367)*.012,
                   z1-.144-(h-.323)*i/9+.023*sin(j*3.56+i*.561)) for j in range(n+1)]for i in range(10)]
            g.grid(rr.choice([CLOTH,PUTTY,('beb9a3',.712)]),pp)
def tall(g,x,y,start=S,end=U,w=0,cols=3,seed=103):
    w=w or 2*D.half_light;lo=F-.286
    frame(g,x,y,start,lo,w,cols,2,True,seed,seed%3!=1)
    frame(g,x,y,F,end,w,cols,1,True,seed+33)
    g.box(finish(),(x,y+.197,(lo+F)*.5),(w+.018,.396,F-lo))
def coping(g,x0,x1,y,z=H,plain=False):
    """Two recessed aprons with a shallow incised band below the cap."""
    co=finish(0);cap=finish(3);x=(x0+x1)*.5;w=x1-x0
    for zz,up,d,k in [(.0,.085,.39,co),(.079,.196,.368,cap),(.251,.055,.374,co),(.288,.37,.352,cap),
                       (.646,.137,.361,cap),(.791,.082,.386,co),(.876,.044,.152,cap)]:
        g.box(k,(x,y+.271-d*.5,z-zz-.5*up),(w+.036,d,up))
    if plain:return
    count=round(w/.219)
    for j in range(count):
        xx=mix(x0,x1,(j+.5)/count)
        g.box(co,(xx,y-.116,z-.18),(.069,.049,.153))
        g.box(co,(xx+.052,y-.113,z-.132),(.073,.034,.048))
        if not j%5:g.box(cap,(xx-.079,y-.111,z-.167),(.038,.034,.089))
    for j in range(1,max(1,round(w/1.223))):
        xx=mix(x0,x1,j/round(w/1.223))
        g.box(('tint',cap,.624),(xx,y-.084,z-.461),(.009,.008,.347))
def south():
    g=Mesh();e=finish();inner=finish(4)
    door=D.door/2;y=-L;r=D.flank
    holes=[(-door,door,T,T+D.opening),(-door,door,T+D.opening+.184,F-.265),(-door,door,F,U)]
    g.box(e,(0,y-.032,U+.064),(6.493,.119,.103))
    for j in [-1,1]:
        x=j*r;u=.772
        holes.extend([(x-u,x+u,S,F-.286),(x-u,x+u,F,U)])
        tall(g,x,y,w=1.544,seed=13+j)
        g.block(e,x-u-.128,x+u+.128,y-.062,y+.163,S-.133,S-.086)
    # Set the top light back into the deep surround. Vertical guard over lower panes.
    frame(g,0,y,F,U,door*2,7,1,True,247)
    for j in range(-5,6):
        g.cylinder(IRON,(j*.189,y+.034,F+.061),(j*.189,y+.034,F+.468),.0125,8)
    g.cylinder(IRON,(-door,y+.034,F+.466),(door,y+.034,F+.466),.017,8)
    o.panel(g,e,-B,B,y,.116,H-.143,holes,.463)
    o.panel(g,inner,-B+.23,B-.23,y+.437,.15,H-.824,holes,.063)
    coping(g,-B,B,y)
    # The front door has a paired carved leaf and fan-scale lattice above it.
    z0=T+D.opening+.184;z1=F-.265
    frame(g,0,y+.036,z0,z1,door*2,2,1)
    for i in range(10):
        for j in range(-5,6):
            xx=j*.212+(i%2)*.106;zz=z0+.093+i*.1531
            if abs(xx)>door-.123:continue
            g.tube(PUTTY,[v(xx+.106*cos(pi*k/9),y+.122,zz+.101*sin(pi*k/9))for k in range(10)],.013,6)
    o.framed(g,OX,(.0,y+.169,T+D.opening*.5),(2*door,D.opening),.113,.284)
    g.block(e,-door-.138,door+.138,y-.12,y+.356,z0-.195,z0-.072)
    for j in range(-17,18):g.box(finish(3),(j*.066,y-.046,z0-.193),(.029,.053,.046))
    for j in [-1,1]:
        # The left leaf is open towards the vestibule, matching the archival front view.
        d=door-.101;local=Mesh();x=-.5*j*d;h=D.opening-.129
        local.box(OX,(x,0,h*.5),(d,.076,h))
        for y1 in [-.046,.046]:
            for k in range(4):
                z=.098+(k+.5)*(h-.171)*.25;w=d-.172;t=(h-.214)/4-.051
                o.framed(local,MAROON,(x,y1,z),(w,t),.047,.023)
                local.box(MAROON,(x,y1,z),(w-.118,.028,t-.116))
                pts=[v(x+u*w*.412,y1*1.362,z+v1*t*.416) for u,v1 in [(0,-1),(-1,0),(0,1),(1,0),(0,-1)]]
                for a,b in zip(pts,pts[1:]):local.beam(OX,a,b,.033,.03)
            local.cylinder(GOLD,(-j*(d-.086),y1*2.45,1.164),(-j*(d-.086),y1*2.45,1.476),.015)
            for z in [1.182,1.451]:local.cylinder(GOLD,(-j*(d-.086),y1,z),(-j*(d-.086),y1*2.45,z),.013)
        g.join(local,v(j*d,y+.186,T+.015),rotz(1.276 if j==-1 else -.031))
    # A freestanding schedule flanks the entrance. Place the paper notice on the actual
    # right-hand door leaf, rotated about the corresponding outer stile.
    x=.517
    for dx in [-.397,.398]:
        g.cylinder(IRON,(x+dx,y-.693,T+.031),(x+dx,y-.693,T+1.391),.019)
        g.cylinder(IRON,(x+dx,y-.932,T+.051),(x+dx,y-.481,T+.051),.026)
    g.box(('315856',.408),(x,y-.69,T+.839),(.894,.056,1.109))
    o.framed(g,FRAME,(x,y-.708,T+.84),(.917,1.132),.032,.049)
    g.box(PAPER,(x,y-.727,T+.829),(.821,.009,.837))
    for j in range(7):
        z=T+.566+j*.104
        g.box(('788582',.521),(x,y-.732,z),(.74,.001,.0027))
    for a in (-.37,-.232,.19,.37):g.box(('788582',.52),(x+a,y-.732,T+.878),(.0027,.001,.624))
    ang=-.031
    g.box(PAPER,v(d,y+.186,T+.015)+rotz(ang)@v(-.529,-.096,1.82),(.254,.004,.353),ang)
    return g
def notes(c):
    x=.517;y=-L-.734
    ink=('223d40',.63)
    # Contents invented to suggest an ordinary teaching day in March.
    def txt(s,p,sz,mat=ink,ang=0):
        o.label(s,mat,p,sz,c,angle=ang,extrude=.00032,fname='msyh.ttc')
    txt('阶 梯 教 室   ·   春 季 课 表',(x,-L-.724,T+1.299),.054,PAPER)
    for i,row in enumerate([('节次','课程','教室'),('一 二','高等数学','101'),('三 四','大学物理','103'),('五 六','概率论','102'),('七 八','力学','101'),('晚间','自主学习','103')]):
        for j,val in enumerate(row):
            txt(val,(x+[-.301,-.019,.278][j],y,T+1.1355-.104*i),.041 if j==1 else .036)
    txt('请提前十分钟入场',(x,y,T+.483),.036)
    a=-.031
    for i,q in enumerate(['温馨提示','轻声慢步','请勿喧哗']):
        txt(q,v(D.door/2-.101,-L+.186,T+.015)+rotz(a)@v(-.529,-.09886,1.913-i*.082),.038 if i else .043,MAROON if i==0 else ink,a)
def flanks():
    """Four splayed masonry faces below the circular drum, three windows per face."""
    g=Mesh();co=finish();c=finish(3);w=2**.5*(W-B);holes=[]
    for j in [-1,0,1]:
        x=j*1.906;hw=D.half_light
        holes.append((x-hw,x+hw,S,U))
        tall(g,x,0,seed=113+5*j)
    o.panel(g,co,-w*.5-.021,w*.5+.021,0,-.328,H-.099,holes,.449)
    o.panel(g,finish(4),-w*.5,w*.5,.412,.0,H-.863,holes,.097)
    coping(g,-w*.5,w*.5,.0)
    # The blue cover sits below a strip of slanted, glazed roof lights.
    d=D.hood
    roofs.face_slope(g,(0,-d,E),w+.567,.911,.423,lift=.04,pitch=.233,lod=0,brackets=False,
                     edge=False,stone=c,ridge=False,mixed_glaze=True)
    for xx in np.linspace(-2.283,2.283,4):
        g.box(c,(xx,-.211,E-.123),(.147,.546,.281))
        g.beam(c,(xx,-.444,E-.097),(xx,.037,E-.523),.094,.123)
    for j in range(8):
        a=mix(-w*.48,w*.48,j/8);b=mix(-w*.48,w*.48,(j+1)/8)
        g.face(('78939c',.178,.437),[(a,-.397,E+.216),(b,-.397,E+.216),(b,.052,E+1.127),(a,.052,E+1.127)])
        g.beam(PUTTY,(a,-.433,E+.176),(a,.043,E+1.129),.04)
    for s in [-1,1]:
        x=s*(w*.5-.074)
        g.cylinder(FRAME,(x,-.08,T),(x,-.08,E),.053,14)
        for z in [4.001,5.744,7.378,9.611,E-.225]:g.ring(PUTTY,(x,-.08,z),Z,.055,.012,12,6)
    return g

def return_bay(length,side=1,front=True):
    """Each re-entrant corner includes a single tall red window facing the court."""
    g=Mesh();width=length-W-(.493 if length==D.tail else .219);x=.0;u=D.half_light-.074
    rear_link=(not front and length==L)
    outside=(12.627-(W+L-.219)*.5)*side
    holes=[(-u,u,S,U)]if not rear_link else [(outside-1.02,outside+1.02,T,T+2.784),(-u,u,T+4.067,U)]
    if side and not front:holes.extend([(-.42,.42,1.319,2.739)])
    o.panel(g,finish(),-width*.5,width*.5,0,-.183,H-.105,holes,.395)
    o.panel(g,finish(4),-width*.5,width*.5,.381,-.13,H-.681,holes,.068)
    if rear_link:
        frame(g,0,0,T+4.067,U,w=u*2,cols=2,rows=2,seed=36+side)
        for k in [-1,1]:
            g.box(OX,(outside+k*.992,.156,T+1.375),(.101,.264,2.767))
            g.box(MAROON,(outside+k*.954,.871,T+1.363),(.072,1.014,2.712))
        g.box(OX,(outside,.175,T+2.752),(2.102,.248,.094))
    else:tall(g,x,0,w=u*2,cols=2,seed=int(35+(length-W)*10+side))
    if len(holes)>1:frame(g,0,0,1.319,2.739,.84,2,2,False)
    coping(g,-width*.5,width*.5,0)
    g.block(finish(3),-width*.5,width*.5,-.108 if rear_link else -.063,.298,T-.17,T+.022)
    return g
def half_stair(s):
    g=Mesh()
    wall=finish(0);m=finish(3)
    # Coordinate of the round stair hall in the east/west arm. Corner observations
    # and the OSM plan disagree on projection, keep its axis locked to the drum.
    x=D.tail;rad=D.lodge-.393;d=x-.03
    g.block(wall,-B-.011,B+.011,-d,-d+.470,D.low-.202,H-.088)
    coping(g,-B,B,-d)
    for j in [-1,1]:
        a=rad*j;b=(B+.012)*j
        g.block(wall,a,b,-d+.003,-d+.47,-.189,D.low-.201)
        g.block(m,a,b,-d-.091,-d+.335,T-.164,T+.013)
        inner=mix(a,b,.51)
        frame0=Mesh()
        frame0.block(m,-.127,.127,-.18,.034,T,T+3.061)
        g.join(frame0,v(inner,-d,0))
    # Tangent bays with true apertures under the semicircular cornice.
    arc=10
    for i in range(arc):
        a=-pi/2+pi*(i+.5)/arc
        q=rotz(a)
        h=rad*math.tan(pi/(2*arc));bay=Mesh()
        low=T+1.147;high=D.low-1.431
        holes=[]
        if i in [1,3,6,8]:
            holes=[(-.462,.462,low,high)]
            frame(bay,0.,0.,low,high,.924,2,3,True,seed=i*29)
        if i in [2,7]:holes.append((-.348,.348,1.469,2.72));frame(bay,0,0,1.469,2.72,.696,2,2,False)
        if i in [4,5]:
            holes.append((-h-.011,h+.011,T,T+2.782))
            holes.append((-h-.011,h+.011,.161,2.711))
            for bottom,top in [(T,T+2.782),(.161,2.711)]:
                if bottom==T:
                    # Pair of opened leaves. The hinge is at the outer jamb of each bay.
                    side=-1 if i==4 else 1
                    o.sash(bay,0,.148,(bottom+top)/2.,2*h-.061,top-bottom-.065,OX,-1.507,-side,5,3,glass(),.083,.094)
                else:o.sash(bay,0,.148,(bottom+top)/2.,2*h,top-bottom,OX,0.,1,5,3,glass(),.083,.094)
        o.panel(bay,wall,-h-.006,h+.006,.0,-.238,D.low-.184,holes,.318)
        bay.block(m,-h-.072,h+.067,-.067,.187,T-.113,T+.006)
        for k in [-1,1]:
            z0=T+2.764 if (i,k)in ((4,1),(5,-1))else (.319 if i in (4,5)else T+.064)
            bay.block(m,k*h-.069,k*h+.069,-.065,.176,z0,D.low-.223)
        g.join(bay,v(0,-d,0)+q@v(0,-rad,0),q)
    def half(z,r):
        return [v(sin(ang)*r,-d-cos(ang)*r,z)for ang in np.linspace(-pi/2,pi/2,91)]
    for z,r,w,mat in [(D.low-.324,rad+.133,.257,m),(D.low-.127,rad+.306,.106,wall),(.0,rad,.139,'base_stone'),(T,rad,.212,m)]:
        g.extrude(mat,half(z,r),-Z*w)
    g.grid(m,[half(D.low-.118,rad+.265),half(D.low+.067,rad+.115),half(D.low+.115,rad+.024),half(D.low+.269,.124)])
    g.tube(PUTTY,half(D.low+.069,rad+.106),.049,10)
    # Linked, double-flight stair in the adjacent rectangular return. Space is
    # inferred. The corridor along the portico shares the same finished datum.
    for j in range(12):
        x0=1.897-j*.304;z=T*(j+1)/24
        g.block('step',x0-.305,x0,-d+.188,-d+1.805,z-.189,z)
    g.block(m,-3.44,-1.751,-d+.181,-d+3.491,T*.5-.17,T*.5)
    for j in range(12):
        x0=-1.751+j*.304;z=T*(j+13)/24.
        g.block('step',x0,x0+.305,-d+1.788,-d+3.634,z-.184,z)
    for x0,x1,y0,y1 in [(-3.44,-3.44,.107,3.621),(1.962,1.962,.113,1.794),(-3.44,1.962,.084,.084),(-3.417,1.925,3.682,3.682)]:
        a=v(x0,-d+y0,T);b=v(x1,-d+y1,T)
        for z,m,k in [(.981,WOOD,.037),(.136,IRON,.02)]:
            g.cylinder(m,a+Z*z,b+Z*z,k,14)
        n=ceil((b-a).length/.167)
        for i in range(n+1):
            foot=a.lerp(b,i/n)
            g.cylinder(IRON,foot-Z*.025,foot+Z*.969,.013 if i%5 else .023,9)
    for j in [0,1]:
        q=1-2*j
        g.cylinder(IRON,(q*1.873,-d+1.794,T*j*.5+.901),(-q*1.751,-d+1.794,T*(j+1)*.5+.987),.032)
        for n in range(12):
            x0=mix(q*1.873,-q*1.751,(n+.5)/12);z=T*(j*.5+(n+1)/24)
            g.cylinder(IRON,(x0,-d+1.794,z-.112),(x0,-d+1.794,z+.898),.018,9)
    return g
def cruciform(x=(B,W,D.tail,L)):
    a,b,c,d=x
    return [(-a,-d),(a,-d),(a,-b),(b,-a),(c,-a),(c,a),(b,a),(a,b),(a,d),(-a,d),(-a,b),(-b,a),(-c,a),(-c,-a),(-b,-a),(-a,-b)]
def plate(g,m,pg,z,thick,inner):
    """Continuous annulus around the oculus, including reentrant corners."""
    pieces=[]
    for j,(x,y) in enumerate(pg):
        a=v(x,y,z);b=v(*pg[(j+1)%len(pg)],z)
        pieces+=[a.lerp(b,i/20)for i in range(20)]
    rim=[p.xy.to_3d().normalized()*inner+v(0,0,z)for p in pieces]
    g.grid(m,[pieces,rim,[u-Z*thick for u in rim],[u-Z*thick for u in pieces],pieces],True,sm=False)
def wings():
    g=Mesh();diag=flanks()
    c0=(B+W)*.5
    for s in [-1,1]:
        for u in [-1,1]:
            g.join(diag,v(s*c0,u*c0),rotz(atan2(s,-u)))
            g.join(return_bay(D.tail,s,u<0),v(s*(W+D.tail-.493)*.5,u*B),rotz(pi if u>0 else 0.))
            g.join(return_bay(L,s,u<0),v(s*B,u*(W+L-.219)*.5),rotz(s*pi*.5))
        g.join(half_stair(s),ORIGIN,rotz(s*pi*.5))
        # Horizontal roof joints and drainage between projecting arms.
        for k in [1.706,2.23]:
            g.box(JOINT,(k*s,-13.439,H-.84),(.044,4.594,.054))
        for j in [-1,1]:
            g.cylinder(IRON,(s*B-.289*s,j*(L-.251),H-.016),(s*B-.289*s,j*(L-.251),H+.234),.055,10)
    pg=cruciform()
    g.extrude('base_stone',[v(x,y,0.)for x,y in pg],-Z*.311)
    plate(g,finish(3),[(x*.992,y*.992)for x,y in pg],H-D.crown-.047,.271,R-.443)
    # The ring below the upper windows continues to the coffered ceiling.
    annulus(g,finish(4),R-.303,R-.491,H-D.crown-.429,D0+.125,168)
    annulus(g,finish(3),R-.113,R-.486,H-D.crown-.065,D0+.126,168)
    # Rectangular patches of flat roofing felt stop before the parapets.
    for j in range(4):
        f=Mesh()
        f.block(('4b4f50',.623),-B+.473,B-.473,-L+.367,-9.614,H-D.crown-.047,H-D.crown-.023)
        for k in range(9):
            f.box(('737269',.472),(-B+.696+1.295*k,-12.399,H-D.crown-.013),(.032,5.418,.027))
        for k in [-1,1]:
            f.box(IRON,(k*3.964,-12.947,H-D.crown+.111),(1.103,2.44,.272))
            f.box(PUTTY,(k*3.964,-12.947,H-D.crown+.257),(1.024,2.397,.059))
        g.join(f,ORIGIN,rotz(j*pi/2))
    return g
def back():
    """The north block and its enclosed stair. Front is kept open to the hall."""
    g=Mesh();z=D.back;co=finish(0);m=finish(3)
    for j in [-1,1]:
        part=Mesh()
        h=(23.76-15.82)*.5
        holes=[]
        for i in [-1,0,1]:
            for k in range(4):
                bottom=1.244+k*3.562;end=bottom+2.127
                holes.append((i*1.972-.532,i*1.972+.532,bottom,end))
                frame(part,i*1.972,0,bottom,end,1.064,2,2,False,i+k)
        o.panel(part,co,-h,h,0.,-.58,z-.16,holes,.364)
        coping(part,-h,h,0,z,True)
        g.join(part,v(j*D.gap,19.79,0),rotz(j*pi*.5))
        g.block(co,j*(B-.334),j*D.gap,L-.082,16.178,-.261,z-.154)
        for k in range(3):
            for i in range(11):
                y=17.44+i*.281;h0=(k+(i+1)/22)*T
                g.block('step',j*(B-.128),j*(B+1.093),y,y+.281,h0-.184,h0)
                z1=(k+.5+(11-i)/22)*T
                g.block('step',j*(B+1.192),j*(B+2.384),y,y+.281,z1-.184,z1)
            g.block(m,j*(B-.148),j*(B+2.461),20.53,21.756,T*(k+.5)-.196,T*(k+.5))
            for a in (0,1):
                x=(B+1.143)*j
                start=17.44;end=20.531
                z0=T*(k+a*.5);z1=z0+T*.5
                if a:z0,z1=z1,z0
                g.cylinder(WOOD,(x,start,z0+.953),(x,end,z1+.953),.043,14)
                for i in range(11):
                    y=start+(i+.5)*.281
                    rail_z=mix(z0,z1,(i+.5)/11)
                    g.cylinder(IRON,(x,y,rail_z-.104),(x,y,rail_z+.956),.016,10)
            x=(B+1.141)*j
            g.beam(finish(4),(x,17.386,T*k+.157),(x,20.584,T*(k+.5)-.01),.16,.151)
            g.beam(finish(4),(x,17.386,T*(k+1)-.043),(x,20.584,T*(k+.5)+.154),.16,.151)
    rear=Mesh();holes=[]
    for i in range(-3,4):
        for j in range(4):
            x=i*2.235;br=1.216+j*3.611
            if i==0 and j==0:br=.011
            e=br+(2.11 if i or j else 3.107)
            holes.append((x-.752,x+.752,br,e))
            frame(rear,x,-23.76,br,e,1.504,3,2,False,i)
    o.panel(rear,co,-D.gap,D.gap,-23.76,-.81,z-.127,holes,.373)
    coping(rear,-D.gap,D.gap,-23.76,z)
    g.join(rear,ORIGIN,rotz(pi))
    g.block(co,-B,B,L-.071,16.138,H-.128,z-.136)
    for h in (0,T,T*2,T*3,z-.443):
        if h!=z-.443:
            g.block(finish(4),-D.gap,D.gap,L-.05,17.442,h-.231,h)
            g.block(finish(4),-D.gap,D.gap,21.75,23.76,h-.231,h)
            g.block(finish(4),-B+.107,B-.107,17.426,21.76,h-.231,h)
        else:g.block(('66615a',.628),-D.gap,D.gap,15.779,23.76,h-.284,h)
    coping(g,-D.gap,D.gap,15.773,z)
    return g

def boundary(g,start,end,high=.953,n=None):
    """Squared stone posts with caps and pierced stepping on the lintel."""
    start,end=V(start),V(end);t=end-start;dist=t.length
    q=rotz(atan2(t.y,t.x));m=finish(3);cap=finish(0)
    n=n or max(1,round(dist/2.16))
    for i in range(n+1):
        b=start+t*i/n
        for w,d,h,z,k in [(.368,.375,.172,.086,m),(.284,.311,high-.109,high*.5,m),(.336,.338,.148,high-.091,cap),
            (.316,.317,.039,high-.004,cap),(.241,.243,.036,high+.029,m)]:
            g.box(k,b+Z*z,(w,d,h),q)
        if i<n:
            a=Mesh();L=dist/n
            for z,y,w in [(.092,.26,.183),(.209,.203,.063),(.556,.136,.086),(.621,.169,.051)]:
                a.box(m,(.5*L,0,z),(L,y,w))
            for side in (-1,1):
                u=.237 if side==-1 else L-.237
                a.box(m,(u,0,.419),(.155,.147,.301))
                a.box(m,(u-side*.086,0,.49),(.141,.149,.111))
                a.box(m,(u-side*.069,0,.286),(.115,.15,.095))
            a.box(m,(L*.5,0,.367),(.061,.133,.283))
            g.join(a,b,q)
def terrace():
    g=Mesh();granite=finish(3);plaster=finish(0);low=finish(5)
    # Side stairs face outwards. A second, narrower flight leads to the lower door.
    for s in [-1,1]:
        b=10.386 if s<0 else 11.149
        outer=16.873 if s<0 else 17.66
        inc=(outer-b)/22.
        # A solid sandstone base flanks the staircase with high-set basement lights.
        x=17.111 if s<0 else 17.512
        y0=-17.644;y1=-10.852
        part=Mesh();slots=[]
        loc=-2.554*s
        slots.append((loc-.626,loc+.626,.984,3.271))
        for j in [-1,1]:
            o.sash(part,loc+j*.309,.101,2.129,.624,2.286,OX,0.,1,2,1,OX,.082,.079)
        for i in range(5):
            t=((i-2)*1.021+.773)*s;slots.append((t-.207,t+.207,2.084,3.402))
            frame(part,t,0.,2.084,3.402,.414,1,1,True,i+41)
        o.blocks(part,granite,(y0-y1)/2,(y1-y0)/2,0.,-.34,T-.172,slots,1.093,.621,.008,.169)
        o.panel(part,low,(y0-y1)/2,(y1-y0)/2,.144,-.352,T-.141,slots,.254)
        g.join(part,v(x*s,(y0+y1)*.5,0),rotz(s*pi/2))
        for k in [-21.39,-17.49]:
            g.block(granite,b*s,outer*s,k-.103,k+.126,-.241,.153)
        # The upper stone floor and the slender flared corner.
        g.block(granite,B*s,x*s,y0,y1,T-.213,T-.071)
        g.block('wetstone',b*s,x*s,y0,-L,T-.078,T)
        g.block('wetstone',B*s,x*s,-L,y1,T-.078,T)
        g.block(granite,b*s,x*s,y0-.159,y0+.183,-.226,T-.19)
        o.blocks(g,granite,min(b*s,x*s),max(b*s,x*s),y0-.207,-.056,T-.172,dx=1.194,dz=.567,depth=.064,seams=False)
        g.block(granite,x*s,(x-.312)*s,y0,y1,T-.236,T+.016)
        g.block(granite,s*(b-.32),s*b,-21.323,y0,-.233,T-.054)
        for i in range(22):
            start=outer-inc*i;end=start-inc;z=(i+1)*T/22.
            g.block(granite,s*start,s*end,-21.278,y0,-.133,z-.034)
            g.block(('tint','wetstone',.94+.041*(i%4)),s*(start+.018),s*end,-21.319,y0-.003,z-.041,z)
        # Pierced parapet wrapping three sides.
        boundary(g,(s*x,y1-.011,T),(s*x,y0-.014,T),n=3)
        boundary(g,(s*x,y0-.014,T),(s*b,y0-.014,T),n=3)
        boundary(g,(s*x,y1-.011,T),(63.34*s,y1-.011,T),n=20)
        for y in [-21.383,y0-.021]:
            for i in range(22):
                a=s*(outer-inc*i);b0=s*(outer-inc*(i+1));z=(i+1)*T/22.
                g.block(granite,a,b0,y-.099,y+.099,z-.316,z+.173)
            g.cylinder(FRAME,(outer*s,y,.886),(b*s,y,T+.823),.031,12)
            for k in range(6):
                a=mix(outer,b,k/5)
                g.cylinder(FRAME,(a*s,y,T*k/5+.048),(a*s,y,T*k/5+.896-.047*k/5),.023,10)
        # Small crimson door in the return beside the abutment.
        for k in range(6):
            g.block(granite,(x+k*.316)*s,(x+.316*(k+1))*s,y0+.084,y0+1.571,-.235,.164*(6-k))
        # Rainwater downpipe, cleanout and apron.
        spout=-15.148 if s>0 else -15.842
        g.cylinder(('a3a19a',.437,.24),(s*(x+.189),spout,.023),(s*(x+.189),spout,T-.153),.077,16)
        for z in [.327,1.041,1.882,3.27]:g.ring(PUTTY,v(s*(x+.189),spout,z),Z,.078,.016,12,6)
        g.cylinder(PUTTY,(s*(x+.142),spout,.141),(s*(x+.36),spout,.141),.082,12)
        # Low wall and piers under the auxiliary laboratory path.
        g.block(granite,s*x,63.34*s,-10.887,-10.5,-.417,T-.033)
        o.blocks(g,granite,min(s*x,63.34*s),max(s*x,63.34*s),-10.924,-.064,T-.207,dx=1.231,dz=.55,gap=.009,depth=.067,seed=313+s,seams=False)
        g.block(granite,s*x,63.34*s,-11.006,-10.713,T-.311,T-.162)
        for a in [x+4.114,28.643,42.774,53.297]:
            g.cylinder(PUTTY,(a*s,-11.052,.036),(a*s,-11.052,T-.195),.069,14)
            g.cylinder(FRAME,(a*s,-11.051,.098),(a*s,-11.301,.074),.081,12)
            for z in [.199,.664,2.191,3.049]:g.ring(IRON,(a*s,-11.051,z),Z,.071,.008,16,6)
        g.block(granite,s*x,63.34*s,-10.936,-10.663,T-.125,T+.015)
        g.block(granite,s*x,63.21*s,-10.788,8.477,T-.243,T-.059)
        g.block('base_stone',s*x,63.21*s,-10.791,8.491,T-.061,T)
        g.extrude('wetstone',[v(s*u,b,T)for u,b in [(B,-10.852),(x,-10.852),(x,-B),(W,-B),(B,-W)]],-Z*.231)
        g.extrude('wetstone',[v(s*u,b,T)for u,b in [(W,B),(x,B),(x,8.427),(B+W-8.427,8.427)]],-Z*.231)
        g.block(granite,63.32*s,63.13*s,-10.842,8.356,-.657,T-.094)
    g.block(granite,-10.386,11.149,-21.502,-21.061,-.736,T-.081)
    o.blocks(g,granite,-10.386,11.149,-21.565,-.149,T-.249,dx=1.048,dz=.563,gap=.01,depth=.098,seed=134,seams=False)
    g.block(granite,-10.386,11.149,-21.644,-21.198,T-.307,T-.141)
    for i in range(11):
        x=-9.368+i*1.971
        g.cylinder(JOINT,(x,-21.573,.377),(x,-21.622,.377),.037,12)
        g.ring(IRON,v(x,-21.622,.377),Y,.044,.009,12,6)
    g.block(granite,-10.386,11.149,-21.498,-L+.026,T-.319,T-.093)
    for i in range(19):
        x0=mix(-10.386,11.149,i/19);x1=mix(-10.386,11.149,(i+1)/19)
        for j in range(8):
            y=-21.496+.732*j
            g.block(('tint','wetstone',(.95,1.,1.101,.929)[(i**2+j*3)%4]),x0+.004,x1-.004,y+.004,min(-L,y+.727),T-.104,T)
    boundary(g,(-10.381,-21.406,T),(11.147,-21.406,T),n=10)
    # Edge nearest the gallery and one landing in front of the fanlight.
    g.block('base_stone',-1.54,1.54,-16.557,-L,T,T+.025)
    return g


def lab():
    """Two long laboratories with a recessed clerestory and a hipped blue roof."""
    g=Mesh();w=D.span;d=5.361;u=w-D.stepin;m=finish();cap=finish(3)
    h0=D.side-2.434;hw=D.wcover
    # The side elevation has a plinth, deep reveals and tall rectangular openings.
    for kind,dist,end,nb in [(0,d,w,13),(1,w,d,4)]:
        face=Mesh();holes=[]
        for j in range(nb):
            a=(j-(nb-1)*.5)*(end*2-2.72)/nb
            for i,(z,h) in enumerate([(1.132,1.907),(6.431,3.542)]):
                if kind and j in [1,2] and not i:continue
                holes.append((a-.651,a+.651,z,z+h))
                frame(face,a,0.,z,z+h,1.302,cols=2,rows=3 if i else 2,fine=False,seed=j+i*87,curtain=j%4==1 and i)
        if kind:
            holes.append((-1.151,1.151,T,T+2.478))
            for k in [-1,1]:o.sash(face,k*.561,.143,T+1.243,1.084,2.437,OX,-1.513,-k,4,2,glass(),.069,.121)
        o.panel(face,m,-end,end,.0,-1.871,h0-.117,holes,.473)
        for z,dz,dep in [(T-.426,.163,.128),(T-.207,.169,.18),(h0-.648,.084,.112),(h0-.412,.152,.143),(h0-.206,.224,.219)]:
            face.box(cap,(0,.087-dep*.5,z),(end*2+.154,dep+.176,dz))
        for j in range(nb+1):
            a=(j-nb*.5)*(end*2-2.72)/nb
            face.box(m,(a,-.097,7.701),(.398,.278,5.495))
            face.box(cap,(a,-.115,10.404),(.472,.331,.19))
            face.box(cap,(a,-.144,4.98),(.53,.399,.187))
            face.box(m,(a,.0,4.417),(.561,.386,1.048))
        for j in [-1,1]:
            g.join(face,v(0,j*dist,0) if not kind else v(j*dist,0,0),rotz((0 if j<0 else pi)if not kind else j*pi*.5))
    for z in [0.,T,h0-.066]:g.block(finish(4),-w,w,-d,d,z-.237,z)
    for sign in [-1,1]:
        # East and west ends project beyond the roof. A low coping returns around them.
        g.block(cap,sign*w,sign*(w-.262),-d,d,h0-.237,h0+.394)
        for j in [-1,1]:g.block(cap,sign*w,sign*u,j*d,j*(d-.207),h0-.297,h0+.318)
        for end,dist,n in [(u-.595,hw-.828,20),(hw-.828,u-.595,7)]:
            face=Mesh()
            for k in range(n):
                a=mix(-end,end,(k+.5)/n);l=end/n
                glaze=glass(k%2)
                o.sash(face,a,0.,(h0+D.side-.118)/2,2*l,D.side-h0-.041,OX,0.,1,2,3,glaze,.066,.096,False)
                if k%5==4:face.box(m,(a+l,-.043,(h0+D.side-.093)/2),(.176,.321,D.side-h0-.069))
            if n==20:g.join(face,v(0.,sign*dist,0),rotz(0. if sign==-1 else pi))
            else:g.join(face,v(sign*dist,0.,0),rotz(sign*pi/2.))
        for n in range(19):
            a=mix(-u+.491,u-.491,n/18)
            g.box(IRON,(a,sign*(hw-.859),D.side-.231),(.141,.573,.368))
            g.box(PUTTY,(a,sign*(hw-.639),D.side-.162),(.164,.537,.137))
        opts=dict(lift=.372,brackets=False,stone=cap,pitch=.221,lod=0,mixed_glaze=True,ridge=False)
        roofs.face_slope(g,v(0,sign*hw,D.side),2*u,hw,D.height,ret=hw,angle=0. if sign==-1 else pi,**opts)
        roofs.face_slope(g,v(sign*u,0.,D.side),2*hw,hw,D.height,ret=hw,angle=sign*pi*.5,**opts)
        for j in [-1,1]:
            path=[]
            for k in range(29):
                t=k/28
                z=D.side+D.height*(.194*t+.806*t**1.72)+.371*(1.-t)**6
                path.append(v(j*(u-t*hw),sign*(1-t)*hw,z+.126))
            g.tube(cap,path,.16,10)
            g.tube(PUTTY,[pt+Z*.124 for pt in path],.069,9)
            g.tube(cap,curve([path[2]+Z*.111,path[0]+Z*.113,path[0]+v(j*.136,sign*.129,.349)],3),.086,8)
    g.box(cap,(0,0,D.side+D.height),(2*(u-hw)+.173,.369,.393))
    g.box(PUTTY,(0,0,D.side+D.height+.221),(2*(u-hw)+.325,.467,.072))
    return g
def rear():
    """Laboratory addition, roof slabs and the ends of its stair cores."""
    g=Mesh();w=(63.163-23.881)/2;d=(33.966-D.slope)/2
    m=finish();cap=finish(3);h=D.rear;framecolor=('53493e',.445,.124)
    for side in [-1,1]:
        for n,k,e in ((11,d,w),(5,w,d)):
            f=Mesh();pitches=2*(e-1.079)/n;holes=[]
            for i in range(n):
                x=mix(-e+1.079,e-1.079,(i+.5)/n)
                for j,z in enumerate([1.137,4.933,8.982]):
                    a=x-pitches*.371;b=x+pitches*.371
                    h0=2.081 if j!=2 else 2.533
                    holes.append((a,b,z,z+h0))
                    frame(f,x,0.,z,z+h0,b-a,4,2,fine=False,seed=i+35*j,tint=framecolor)
                f.box(m,(x-.49*pitches,-.089,(h-.456)/2),(.192,.326,h-.466))
            o.panel(f,m,-e,e,0,-6.112,h-.151,holes,.483)
            for z,dz,q in [(h-.448,.171,.477),(h-.253,.247,.562),(h-.083,.063,.747),(8.131,.148,.396),(3.931,.149,.415)]:
                f.box(cap,(0,.0,z),(e*2+.354,q,dz))
            g.join(f,v(0,side*k,0) if n==11 else v(side*k,0,0),rotz((0 if side<0 else pi) if n==11 else side*pi/2.))
    tar=('4c4846',.712)
    for z in [.154,3.893,8.012,h-.244]:g.block(tar if z>10 else PUTTY,-w,w,-d,d,z-.223,z)
    for x in [-w,w]:
        g.block(IRON,x-.246,x+.246,-d,d,h-.216,h+.037)
    for i in range(-6,7):
        g.box(('615f5a',.603),(0,i*1.312,h-.236),(2*w,.043,.026))
    for x in [-9.867,11.994]:
        g.box(m,(x,0,h+.177),(1.349,1.763,.917))
        g.box(tar,(x,0,h+.671),(1.476,1.841,.126))
        for j in [-1,1]:g.cylinder(IRON,(x+j*.946,0,h-.301),(x+j*.946,0,h+.741),.106,16)
    return g
def passages():
    g=Mesh()
    for s in [-1,1]:
        # Covered connection to the semicircular stair tower and rear teaching ranges.
        for x0,x1,y,w,h in [(D.tail+D.lodge-.659,43.193-D.span,-.474,3.161,T+3.163),
                (B+.086,24.241,12.221,3.292,8.354),(10.629,24.019,8.079,3.133,7.313)]:
            u=Mesh();L=x1-x0;n=ceil(L/2.745)
            u.block('wetstone',0,L,-w/2,w/2,T-.291,T)
            for j in [-1,1]:
                for i in range(n+1):
                    t=mix(.057,L-.057,i/n)
                    u.box(finish(0),(t,j*(w*.5-.148),(h-.264)/2),(.29,.311,h-.264))
                u.box(finish(3),(L/2,j*(w*.5-.169),h-.376),(L,.289,.347))
                roofs.face_slope(u,(L*.5,j*(w*.5+.261),h),L+.19,w*.5+.262,.958,lift=.0,angle=0. if j<0 else pi,lod=1,brackets=False,ridge=False)
            u.box(finish(3),(L*.5,0,h+.981),(L+.149,.206,.243))
            g.join(u,v(s*x0,y,0),rotz(0 if s>0 else pi))
        # Short landing between gallery runs. Keep the earth side open to view.
        g.block(finish(3),s*10.876,s*13.862,9.635,10.602,T-.211,T-.002)
        for x0 in [10.876,13.862]:
            for y0 in [9.628,10.596]:g.cylinder(IRON,(s*x0,y0,T-.037),(s*x0,y0,T+.961),.023)
            g.cylinder(WOOD,(s*x0,9.63,T+.96),(s*x0,10.598,T+.96),.031,14)
        # Short perpendicular way across the rear court.
        x=24.895*s
        g.block(finish(3),x-1.657,x+1.618,3.676,D.slope+.056,T-.179,T)
        for j in [-1,1]:
            for y0,y1 in [(3.974,6.77),(9.403,10.698),(13.331,15.432)]:
                g.block(finish(0),x+j*1.439-.137,x+j*1.439+.137,y0,y1,T-.014,T+3.315)
            g.block(finish(0),x+j*1.439-.137,x+j*1.439+.137,3.982,15.427,T+2.823,T+3.283)
            roofs.face_slope(g,v(x+1.756*j,9.791,T+3.304),11.729,1.755,.724,angle=j*pi*.5,lift=.01,lod=1,brackets=False,ridge=False)
    return g


def room(g,x,y,w,d,height,orient,rows,cols,tier=.113):
    """A stepped lecture room, a blackboard on the teaching wall and two aisles."""
    r=Mesh();cream=finish(4);h=height;chair=('7e3622',.35);stain=('a5734d',.399)
    r.block(cream,-w,w,d-.196,d,-.1,h)
    r.block(cream,-w,-w+.14,-d,d,0.,h)
    r.block(cream,w-.14,w,-d,d,0.,h)
    holes=[(-w+.31,-w+1.291,0,2.448),(w-1.291,w-.31,0,2.448)]
    o.panel(r,cream,-w,w,-d,.0,h,holes,.198)
    for s in [-1,1]:
        b=s*(w-.8005)
        for side in [-1,1]:r.box(OX,(b+.465*side,-d+.091,1.204),(.053,.217,2.408))
        r.box(OX,(b,-d+.091,2.423),(1.013,.219,.067))
        r.box(WOOD,(b+s*.44,-d-.438,1.198),(.058,.903,2.36))
        r.box(OX,(b+s*.44,-d-.731,1.071),(.121,.055,.181))
        r.cylinder(GOLD,(b+s*.493,-d-.752,1.066),(b+s*.493,-d-.609,1.066),.017,9)
        n=5 if rows>5 else 3
        rise=(rows-1)*tier/n
        start=-d+.286
        for j in range(n):
            y0=start+j*.278
            top=(j+1)*rise
            r.block('step',(w-1.349)*s,(w-.151)*s,y0,y0+.279,-.046,top)
            r.block(WOOD,(w-1.347)*s,(w-.163)*s,y0-.009,y0+.02,top-.023,top+.001)
        # Return the edge of the timber stands so that the aisles are stepped throughout.
        if n*.278+.286<1.195:
            r.block('step',(w-1.349)*s,(w-.151)*s,start+n*.278,-d+1.195,-.046,(rows-1)*tier)
    r.box(WOOD,(0.,d-.239,1.661),(2*w-1.617,.154,1.651))
    r.box(('243f35',.74),(.0,d-.325,1.661),(2*w-1.822,.033,1.479))
    r.box(IRON,(0,d-.456,.881),(2*w-1.643,.164,.061))
    r.box(stain,(0,d-1.223,.438),(1.711,.625,.889))
    r.box(stain,(0,d-1.223,.918),(1.831,.731,.081))
    step=(2*d-3.152)/rows
    for i in range(rows):
        y0=d-1.957-i*step;z=tier*i
        extent=w-.141
        if i==rows-1 and rows>5:
            # Cut the last riser away on both sides; the new approach flights occupy it.
            extent=w-1.349
            for s in [-1,1]:
                r.block(('85634a',.529),s*extent,s*(w-.141),-d+.286+5*.278,y0,-.08,z)
        r.block(('85634a',.529),-extent,extent,y0-step,y0,-.08,z)
        y1=y0-.581*step
        for k in range(cols):
            j=k-(cols-1)*.5;xx=j*.602
            for q in [-1,1]:
                r.cylinder(IRON,(xx+.19*q,y1-.059,z),(xx+.19*q,y1-.066,z+.45),.026,8)
                r.cylinder(IRON,(xx+.188*q,y1+.188,z),(xx+.188*q,y1+.203,z+.724),.022,8)
            r.box(chair,(xx,y1-.052,z+.427),(.461,.397,.038))
            r.box(chair,(xx,y1-.241,z+.696),(.472,.033,.558))
            r.box(stain,(xx,y1+.242,z+.741),(.551,.27,.036))
    g.join(r,v(x,y,0.),rotz(orient))
def lobby():
    g=Mesh();wall=finish(4)
    # Bottom floor. Stairs at each end are open all the way up to the return landings.
    w=D.tail-3.628
    for j in [-1,1]:
        g.block(wall,w*j,D.tail*j,-B*j,-3.524*j,T-.217,T)
        g.block(wall,w*j,D.tail*j,1.893*j,B*j,T-.217,T)
        # Span across to the rear arm. The stair holes are centred on Y=0.
    shape=cruciform((B,W,w,L))
    g.extrude(wall,[v(x,y,T)for x,y in shape],-Z*.248)
    # Three first-storey tiered rooms. Hallways between the rooms, notional floor plan.
    room(g,0,1.663,4.344,6.039,T-.197,0.,9,10,.099)
    for j in [-1,1]:room(g,8.534*j,.844,3.584,3.417,T-.211,0.,4,7,.127)
    for j in [-1,1]:
        g.block(wall,j*4.634-.1655,j*4.634+.1655,-15.2535,-5.862,-.0035,3.3555)
        g.box(PUTTY,(j*4.634,-10.661,3.317),(.536,9.979,.218))
    for k in range(8):
        a=tau*k/8+pi/8
        u=polar(a,8.331,T)
        g.cylinder(finish(3),u,u+Z*.588,.462,12)
        g.cylinder(wall,u+Z*.529,u+Z*8.47,.347,24,.311)
        g.cylinder(finish(3),u+Z*8.231,u+Z*8.582,.464,12)
        g.cylinder(finish(3),u+Z*8.525,u+Z*8.696,.591,12)
    # Flooring, ceiling and high gallery through the drum.
    g.cylinder(('a9a28d',.383),v(0,0,T),v(0,0,T+.009),6.581,112)
    for j in [3.61,3.72,6.39]:g.ring(('5a5650',.426),v(0,0,T+.009),Z,j,.012,104,6)
    g.cylinder(wall,v(0,0,T+4.418),v(0,0,T+4.659),8.369,112)
    # Upper level landing and the corridor towards the north stair.
    g.block(wall,-B,B,10.472,L+.46,T+3.5,2*T)
    for i in range(7):
        a=10.479-.365*i
        g.block('base_stone',-2.573,2.573,a-.365,a,T+3.473,T+(T+(4.659-T)*(i+1)/7))
    for s in [-1,1]:
        for z in [T+.007]:
            for i in range(2,6):
                t=2.163*i
                g.box(WOOD,(s*5.197,13.41-t,z+.23),(.631,1.864,.452))
                g.box(OX,(s*5.461,13.41-t,z+.489),(.071,1.846,.704))
    return g
@lru_cache(None)
def building(detail=0):
    c=asset('老理学院 / 科学会堂与四幢配楼')
    g=Mesh();dome(g);clerestory(g)
    g.done('科学会堂 / 穹顶、采光口、24扇高窗及扶壁',c,edge=.004 if detail==0 else 0.)
    south().done('理学院 / 南门、菱格和鱼鳞花窗',c,edge=.006 if detail==0 else 0.)
    wings().done('理学院 / 折面、两侧半圆梯间',c,edge=.007 if detail==0 else 0.)
    back().done('理学院 / 北侧门厅和楼梯',c,edge=.007)
    terrace().done('理学院 / 入户前台基与折转石阶',c,edge=.009)
    if detail==0:lobby().done('理学院 / 三个阶梯教室与门厅（推演）',c,edge=.004)
    if detail==0:notes(c)
    font=DATA/'fonts/MaShanZheng/MaShanZheng-Regular.ttf'
    for j,ch in enumerate('理学院'):
        o.label(ch,('39231b',.547,.183),((j-1)*1.478,-L-.015,D.label),.977,c,extrude=.015,fname=str(font))
    for f,label,pos in [(lab,'理学院 / 庑殿顶附楼',(43.193,-.96,0)),(rear,'理学院 / 后排实验楼',((63.163+23.881)/2,(33.966+D.slope)/2,0))]:
        g=f()
        for s,st in [(-1,'西'),(1,'东')]:g.done(label+' '+st,c,(pos[0]*s,pos[1],pos[2]),edge=.006 if detail==0 else 0.)
    passages().done('纵横连廊 / 东西向过道',c)
    return c
def take(c):
    import scisite
    scisite.take(c)


def lamps(where):
    import cine
    # Linear fixtures with broad diffusion. Mount all room lighting to the local grid.
    g=Mesh();face=('light','fff5df',2.831)
    loc=[(0,1.663,2.721,3,2),(-8.534,.844,1.81,2,2),(8.534,.844,1.81,2,2)]
    for x,y,pitch,n,m in loc:
        for j in range(n):
            for i in range(m):
                a=x+(i-(m-1)/2)*3.391;b=y+(j-(n-1)/2)*pitch
                g.box(IRON,(a,b,T-.413),(1.367,.311,.086))
                for dx in [-.531,.531]:
                    g.cylinder(IRON,(a+dx,b,T-.417),(a+dx,b,T-.21),.009)
                for dy in [-.089,.089]:
                    g.box(face,(a,b+dy,T-.463),(1.273,.116,.022))
                cine.light('阶梯教室 / 灯管','AREA',p(a,b,T-.492),'fff5e3',10.541,(1.275,.28),
                           look=p(a,b+.016,.426),where=where)
    for x,y in [(0.,-12.),(0.,-6.144),(-6.608,-4.091),(6.608,-4.091),(13.821,3.614),(-13.821,-3.618),(0.,11.62)]:
        g.box(IRON,(x,y,T-.271),(1.594,.341,.093))
        g.box(face,(x,y,T-.331),(1.514,.298,.034))
        cine.light('理学院 / 底层走道','AREA',p(x,y,T-.364),'fff7ec',14.961,(1.456,.334),look=p(x,y,.376),where=where)
    for x,y,z in [(0,-9.836,7.389),(0,2.554,7.311),(14.6,.944,7.218),(-14.6,.944,7.218)]:
        g.cylinder(PUTTY,(x,y,z-.054),(x,y,z+.035),.326,32)
        g.cylinder(face,(x,y,z-.064),(x,y,z-.053),.293,32)
        g.cylinder(IRON,(x,y,z+.021),(x,y,8.152 if abs(y)<4. and abs(x)<7. else 12.359),.027,8)
        cine.light('理学院 / 过道','AREA',p(x,y,z-.081),'fff2d7',37.4,.592,look=p(x,y,T),where=where)
    for j in [-1,1]:
        for k in range(3):
            x=j*(B+1.191);y=17.017;z=(k+1)*T-.31
            g.box(IRON,(x,y,z),(1.153,.296,.127))
            g.box(face,(x,y,z-.071),(1.109,.256,.034))
            cine.light('北楼 / 梯灯','AREA',p(x,y,z-.106),'fff4e7',11.744,(1.09,.231),look=p(x,19.426,k*T+.488),where=where)
    cine.light('天窗 / 漫射','AREA',p(0,0,D.crest-.537),'fffbf6',184.,2.911,look=p(0,0,T),where=where)
    g.done('阶梯教室 / 悬灯',where,PT,A)
