"""2011 年与 1985 年总馆。局部 X 朝南，Y 沿门厅向山，Z 零点为西门外台地。"""
from geo import *
import mats,ornament,unit,cine,geoscene as site,garden,students,actors,bicycles
from campus import wg
import ebikes
ref=json.loads((ROOT/'reference/geography/library_cameras.json').read_text('utf8'))
matrix=Matrix(ref['axes']);org=matrix.translation;angle=atan2(matrix[1][0],matrix[0][0])-pi/2
ori=rotz(angle);right=ori@X;back=ori@Y
Ymid,PITCH,FL,HEAD,LOW,HIGH,TALL,L,M,H,WL,LT,MT,DEPTH,SOUTH,EDGE,THICK,ROOF,ER,STEP=ref['dimensions']
mid=-Ymid
def pos(x,y,z=0):return org+x*right+y*back+z*Z
def putmesh(g,desc,where,edge=0):return g.done(desc,where,org,ori,edge=edge)
def text(t,mat,p,size,where,**kw):return ornament.label(t,mat,pos(*p),size,where,angle=angle,**kw)
def anchor(x,y):
    x=x-org.x;y=y-org.y
    return (x*right.x+y*right.y,x*back.x+y*back.y)
def material():
    if 'libstone' in mats.CACHE:return
    m,n=mats.make('银灰 / 水刷石与细骨料','d8d1c1')
    a=n.coord(); x,y,z=n.split(a)
    fine=n.noise(a,172,3,.503); sky=n.noise(a,.37,3,.5)
    flow=n.noise(n.scale(a,(1,1,.083)),2.8,3.22,.52)
    cap=n.ramp(n.add(n.mul(flow,.65),n.mul(sky,.365)),.287,.742)
    clr=n.mix('c5bdae','e6e0d7',cap)
    clr=n.tint(clr,n.ramp(fine,.235,.787,.768,1.025))
    n.output(n.pbr(clr,n.ramp(sky,.29,.71,.65,.743),nrm=n.bump(fine,.00271,.708)))
    mats.define('libstone',m)
    m,n=mats.make('总馆 · 浅色幕墙','e1dfd4')
    p=n.coord()
    def age(x):return n.ramp(n.noise(p,x,2.8,.565),.21,.78)
    cl=n.mix('ccc7be','f6f0e3',n.add(n.mul(.574,age(1.71)),n.mul(.426,age(17.6))))
    n.output(n.pbr(n.tint(cl,n.add(.899,n.mul(.176,age(186)))),.512,.021,n.bump(age(146),.000871,.682),**{'Coat Weight':.156,'Coat Roughness':.396}))
    mats.define('libtrim',m)
    mats.define('libjoint',mats.plain('总馆 · 干挂缝','6b6459',.69))
    mats.define('libbar',mats.plain('总馆 · 深金属窗框','4d504e',.444,.63))
    mats.define('libcopper',mats.aged('总馆 · 铜门','bc7042',.302,.00037,.335))
    mats.define('libgold',mats.plain('匾额 · 金','e7ba62',.315,.747))
    mats.define('liblamp',mats.plain('石灯 · 压花玻璃','90a3a2',.366,.301))
    for i,col in enumerate(['31404c','43515c','2a3336','475359','303b44','495256']):
        m,n=mats.make('窗内 · '+col,col)
        normal=n.bump(n.noise(n.coord(),.435,2.8,.548),.012,.75)
        n.output(n.pbr(col,.157+.024*(i%2),.163,normal,**{'Coat Weight':.669,'Coat Roughness':.101,'IOR':1.463}))
        mats.define('libglass'+str(i),m)
def curtain(g,left,right,y,base,end,width=.854,dz=.688,ma='libtrim',out=.096):
    if right<=left or end<=base:return
    nx=max(1,round((right-left)/width));nz=max(1,round((end-base)/dz))
    sx=(right-left)/nx;sz=(end-base)/nz
    g.block('libjoint',left,right,y+.018,y+.34,base,end)
    for i in range(nx):
        for j in range(nz):
            x=left+(i+.5)*sx;z=base+(j+.5)*sz
            g.box(ma,(x,y+out*.5,z),(sx-.012,out,sz-.011))
def panes(g,x,y,z,w,h,cnt=2,rows=1,glass='libglass1',m='libbar',depth=.085,width=.048,high=True):
    g.box(glass,(x,y+.016,z),(w,.03,h))
    for i in range(cnt+1):g.box(m,(x+w*(i/cnt-.5),y-.011,z),(width,depth,h+.026))
    for i in range(rows+1):g.box(m,(x,y-.011,z+h*(i/rows-.5)),(w+.027,depth,width))
    if high:
        g.box('libtrim',(x,y-.053,z-h*.5-.057),(w+.177,.28,.098))
def tileband(g,x,y,z,w,d,rise=1.02,bend=.143,detail=True,cap=1.17):
    # Shallow return without historic brackets. Near elevations have rolled ends.
    g.box('libtrim',(x,y,z-.158),(w,d,.305))
    g.box('libjoint',(x,y,z-.332),(w-.326,d-.219,.059))
    g.box('libtrim',(x,y,z-.466),(w-.786,d-.612,.214))
    for dx,dy,span,rot in [(0,-d*.5,w,0),(w*.5,0,d,pi/2),(0,d*.5,w,pi),(-w*.5,0,d,-pi/2)]:
        if span<=2.4:continue
        a=v(x+dx,y+dy,z)
        q=rotz(rot);u=q@X;b=q@Y
        def plane(v0,t):return a+u*v0+b*t*cap+Z*(rise*t+bend*clamp((abs(v0)+t*cap-span*.401)/(.099*span))**2.967)
        corners=[plane(-span*.5,0),plane(span*.5,0),plane(span*.5-cap,1),plane(-span*.5+cap,1)]
        g.extrude('tiledark',corners,-Z*.143)
        g.beam('libtrim',corners[0]-Z*.016,corners[3],.16,.183)
        g.beam('libtrim',corners[2],corners[3],.164,.204)
        if detail:
            NN=round(span/.322);gap=span/NN
            for i in range(NN):
                dd=(i+.5)*gap-span*.5;t=min(1,(span*.5-abs(dd))/cap)
                if t<.09:continue
                low=plane(dd,0)+Z*.026;hi=plane(dd,t)+Z*.026
                g.cylinder(['tile','tilelight','tile','tile','tile','tiledark'][(i*37+int(dd*5.161))%6],low,hi,.101,8)
                g.cylinder('tile',low-(hi-low).normalized()*.049,low+(hi-low).normalized()*.031,.114,8)
                g.cylinder('tilelight',low-(hi-low).normalized()*.058,low-(hi-low).normalized()*.044,.067,8)
        if rot==0:
            for i in range(max(1,round(span/1.17))):
                g.box('libjoint',a+u*((i+.46)*1.17-span/2.)+b*.232-Z*.162,(.009,.485,.296),q)
    if w>2*cap and d>2*cap:
        g.box('cement',(x,y,z+.521*rise),(w-cap*2,d-cap*2,rise))
        for sign in [-1.,1.]:
            u=x+sign*(w/2-cap-.064);v0=y+sign*(d/2-cap-.064)
            g.box('libtrim',(u,y,z+rise+.203),(.177,d-cap*2,.417))
            g.box('libtrim',(x,v0,z+rise+.203),(w-cap*2,.177,.417))
            g.box('libjoint',(u,y,z+rise+.427),(.232,d-cap*2,.048))
            g.box('libjoint',(x,v0,z+rise+.427),(w-cap*2,.232,.048))
            if d>9:
                for t in range(1,int((w-2*cap)/4.11)):
                    g.box('granite',(x-w/2+cap+t*4.11,v0-sign*.32,z+rise+.144),(.206,.546,.321))
def lattice(g,x,y,z,w,h,n,m,detail=True):
    # Rectangular open fretwork. A second, darker plane is visible through the pierced screen.
    g.box('libglass2',(x,y+.245,z),(w,.059,h))
    for j in range(m+1):g.box('libtrim',(x,y,z-h*.5+h*j/m),(w,.21,.084))
    for i in range(n+1):g.box('libtrim',(x-w*.5+w*i/n,y,z),(.082,.195,h))
    sx=w/n;sz=h/m
    for i in range(n):
        for j in range(m):
            a=x-w*.5+sx*(i+.5);b=z-h*.5+sz*(j+.5)
            if not detail:
                g.box('libstone',(a,y,b),(sx*.37,.14,sz*.62));continue
            for side in [-1.,1.]:
                g.box('libtrim',(a+sx*.228*side,y,b),(.105,.171,sz*.55))
                g.box('libtrim',(a+sx*.117*side,y,b+sz*.239),(.31*sx,.165,.082))
                g.box('libtrim',(a+sx*.239*side,y,b-sz*.247),(.235*sx,.165,.089))
                g.box('libtrim',(a+sx*.319*side,y,b-sz*.13),(.067,.156,sz*.255))
            g.box('libtrim',(a,y,b+sz*.29),(.061,.158,sz*.354))
def screen(g,x0,x1,y,z0,z1,number,detail=True):
    w=x1-x0;ht=(z1-z0)/number
    g.block('libjoint',x0,x1,y+.128,y+.67,z0,z1)
    for i in range(number):
        x=(x0+x1)*.5;z=z0+ht*(i+.499)
        g.box('libtrim',(x,y-.127,z+ht*.456),(w+.208,.62,ht*.089))
        g.box('libtrim',(x,y-.11,z-ht*.451),(w+.208,.62,ht*.087))
        for side in [-1.,1.]:g.box('libtrim',(x+side*(w*.5-.073),y-.131,z),(.145,.687,ht*.945))
        lattice(g,x,y-.202,z,w-.41,ht*.776,3,5,detail)
def rising(where,detail=True,night=False):
    g=Mesh();rails=Mesh()
    x0=-50.54;x1=x0+.289*WL;x2=x0+.591*WL;x3=x0+WL
    end=DEPTH+THICK;front=DEPTH
    for i,(left,rgt,line,z,high)in enumerate([(x0,x1,front+STEP,LT,L),(x1,x2,front,MT,M),(x2,x3,front,MT,H)]):
        w=rgt-left;cx=(left+rgt)*.5
        g.block('libstone',left,rgt,line+.238,end,-1.29,z)
        # Front lattice panels alternate with narrow office windows.
        pnl=3.65 if not i else 3.31
        portion=w*.252 if i!=2 else w*.288
        center=cx+(1.13 if i==0 else .47 if i==1 else -.42)
        if i<2:
            for dx in ([0]if i==0 else [-2.534,2.534]):
                screen(rails,center+dx-pnl*.5,center+dx+pnl*.5,line-.07,10.913,z-.617,5 if i==1 else 5,detail)
            edge=6.42 if i==0 else 13.69
            aw=center
            tileband(rails,aw,line+.132,z-.616,edge,2.93,.655,.086,detail,.995)
        blockz=10.923
        bays=[[(-2.734,1.114),(2.764,1.12)],[(-5.027,1.164),(0,1.199),(5.027,1.164)],[(-3.261,.884),(-2.003,.648),(0.,2.559),(1.991,.723),(3.26,.941)]][i]
        for r,(dx,width)in enumerate(bays):
            for j in range(10):
                ht=(z-11.658)/10
                panes(rails,center+dx,line+.036,blockz+(j+.498)*ht,width,ht*.71,2 if width>1.711 else 1,1,'libglass'+str((2*j+3*r+i)%6),high=False)
                rails.box('libstone',(center+dx,line+.205,blockz+(j+.498)*ht),(width+.069,.18,ht*.96))
                if j%3==2:rails.box('libtrim',(center+dx,line-.022,blockz+(j+.331)*ht),(width+.037,.13,.083))
            for s in [-1,1]:rails.box('libstone',(center+dx+s*(width*.5+.117),line-.025,(z+10.8)/2),(.224,.551,z-10.8))
        for b in [left+.194,rgt-.194]:g.box('libstone',(b,line+.012,(z+12.3)*.5),(.498,.51,z-12.166))
        if detail:
            count=int((z-10.941)/.7)
            for j in range(count):
                for x,sign in [(left,1),(rgt,-1)]:
                    g.box('libjoint',(x+sign*.647,line+.231,11.32+j*.693),(1.291,.031,.009))
        g.block('libtrim',left+.558,rgt-.558,line+1.016,end-.75,z-.161,high-.34)
        w0=w-.7
        panes(rails,cx,line+1.,(z+high)*.5-.118,w0-.76,high-z-.85,max(4,round(w0/.811)),1,'libglass3',high=False)
        for k in range(5):g.box('libstone',(left+.77+k*(w-1.54)/4,line+.624,(z+high)/2),(.311,.8,high-z+.28))
        tileband(g,cx,(line+end)/2,high,w+.817,end-line+1.372,1.09,.186,detail)
    # Eaves on the top pavilion. The screen pattern changes on its side.
    xt=(x2+x3)*.5;zt=H+.335;st=front+1.23;et=front+THICK*.721
    g.block('libstone',x2+1.01,x3-1.01,st,et,zt,TALL-.437)
    panes(rails,xt,st-.04,(TALL+zt)*.5,x3-x2-2.514,TALL-zt-1.31,6,1,'libglass3',high=False)
    tileband(g,xt,(st+et)/2,TALL,x3-x2-1.041,et-st+2.212,1.712,.259,detail,2.486)
    for side,x in [(-1,x0),(1,x3)]:
        n0=front+(STEP if side<0 else 0)
        panesw=9
        for j in range(panesw):
            y=mix(n0,end,(j+.5)/panesw)
            for k in range(9):
                z=12.151+k*3.043
                g.box('libglass'+str((j+3*k)%6),(x+side*.043,y,z),(.084,1.13,1.871))
                g.box('libbar',(x+side*.08,y,z+.245),(.049,1.173,.058))
                for s in (-1.,1.):g.box('libtrim',(x+side*.195,y+s*.643,z),(.404,.157,2.14))
    for k in range(10):
        for j in range(16):g.box('libglass'+str((3*k+2*j)%6),(x0+1.53+j*2.58,end+.038,12.49+2.639*k),(1.291,.107,1.765))
    putmesh(g,'总馆 / 北塔三段退台和绿瓦',where)
    putmesh(rails,'北塔西侧 / 透空花格与窄窗',where)
def lantern(g,x,y,z):
    for i,(u,h0)in enumerate([(1.213,.11),(1.084,.117),(.984,.78),(1.13,.12)]):
        g.box('granite',(x,y,z+h0*.5),(u,u,h0));z+=h0
    g.box('liblamp',(x,y,z+.726),(.888,.888,1.46))
    for k in range(26):g.cylinder('liblamp',(x-.405+k*.0324,y-.444,z),(x-.405+k*.0324,y-.444,z+1.446),.0148,6)
    for i in (-1,1):
        for j in (-1,1):g.box('libbar',(x+i*.466,y+j*.466,z+.729),(.056,.054,1.47))
    z+=1.47
    g.box('libtrim',(x,y,z),(1.137,1.137,.136))
    for i in range(4):
        q=rotz(i*pi/2);P=v(x,y,z)
        g.face('joint',[P+q@v(-.697,-.697,.097),P+q@v(.697,-.697,.097),P+Z*.535])
        for j in range(13):
            a=q@v(-.697+j*.11618,-.697,.097)
            g.cylinder('libtrim',P+a,P+Z*.55,.0235,7)
        g.cylinder('libtrim',P+q@v(-.697,-.697,.087),P+q@v(.697,-.697,.087),.055,8)
    g.ball('granite',(x,y,z+.599),.082)
    g.cylinder('libbar',(x,y,z+.581),(x,y,z+.773),.057,8,.082)
def door(g,x,central):
    c='libcopper';z=FL
    for j in range(78):
        g.box(('tint','cedar',.537),(x,5.822,z+5.154+j*.063),(2.168,.2,.055))
    g.box(c,(x,5.783,z+4.566),(2.23,.287,1.079))
    g.box(c,(x,5.789,z+3.082),(2.238,.314,.481))
    panes(g,x,5.821,z+3.668,2.16,.691,3,1,'libglass1',c,high=False)
    for i in range(3):
        u=x+(i-1)*.715
        for k in (-1,1):
            for n in (-1,1):g.beam(c,(u+k*.292,5.761,z+3.668+n*.304),(u+k*.091,5.761,z+3.668+n*.091),.031)
        g.box(c,(u,5.753,z+3.668),(.162,.065,.162))
    for side in (-1,1):
        opening=(side<0 and central)
        a=v(x+side*1.089,5.825,z);q=rotz(-1.21 if opening else 0)
        def at(u,d,h):return a+q@v(-side*u,d,h)
        g.box(c,at(.538,0,.182),(1.043,.116,.363),q)
        g.box(c,at(.538,0,2.655),(1.077,.148,.369),q)
        for u in (.083,.989):g.box(c,at(u,0,1.409),(.161,.146,2.825),q)
        g.box('libglass1' if central else 'libglass0',at(.538,0,1.405),(.826,.042,2.25),q)
        for s in [-1.,1.]:g.box('brass',at(.538+s*.339,-.034,1.393),(.018,.015,2.052),q)
        for u in (.242,.84):
            a1=at(u,-.093,.384);b1=at(u,-.093,2.453)
            g.cylinder(c,a1,b1,.032,10)
            for k in range(4):g.box('brass',at(u,-.149,.573+k*.527),(.081,.078,.073),q)
        g.cylinder('brass',at(.896,-.156,.677),at(.896,-.156,1.514),.021,12)

def title(g):
    # Three brush outlines as seen from the west. Read right to left across the entrance.
    x=mid;z=HEAD+1.42
    g.box('libstone',(x,-.584,z),(3.193,.28,.967))
    g.box('libtrim',(x,-.73,z),(3.058,.038,.874))
    for s in (-1,1):
        g.box('libgold',(x+s*1.54,-.764,z),(.027,.033,.928))
        g.box('libgold',(x,-.763,z+s*.456),(3.117,.035,.026))
    def draw(dx,paths):
        for i,path in enumerate(paths):
            pts=curve([v(x+dx+.00713*(u-50),-.771,z+.00713*(50-t)) for u,t in path],4)
            g.tube('libgold',pts,[.009+.014*sin(t*pi/(len(pts)-1))+.006*sin(t*pi/(len(pts)-1)*4+i*.781)for t in range(len(pts))],8)
    draw(-.959,[[(18,12),(15,24),(6,43),(2,54)],[(15,33),(26,29),(23,41),(17,49)],[(18,45),(16,72),(21,69),(33,53)],[(30,27),(36,22),(38,43),(35,62),(29,79),(25,86)],[(29,44),(49,32),(44,45)],[(31,57),(47,43),(41,60),(53,68)],[(55,9),(63,23),(47,42)],[(70,20),(59,30),(52,41),(66,40),(86,29),(79,42),(72,49)],[(66,28),(58,56),(56,78),(72,74),(77,66)],[(66,51),(79,47),(72,60),(58,68),(80,64),(76,78),(66,77),(82,87)]])
    draw(0,[[(19,15),(35,27),(59,45),(76,57),(83,70),(83,85),(72,78)],[(52,21),(62,28),(53,42),(37,52),(20,70),(17,79),(31,68),(48,48),(68,37),(80,43),(72,51)],[(42,35),(51,54),(45,65),(39,82),(47,81),(56,71)],[(34,52),(62,38),(69,30)],[(67,61),(71,64)]])
    draw(.945,[[(24,25),(26,46),(29,76),(33,81)],[(33,19),(52,11),(70,9),(73,16),(76,57),(74,83),(67,91),(53,84)],[(37,82),(67,77)],[(40,28),(44,40),(63,27),(55,44),(41,56),(34,63)],[(40,38),(49,52),(62,59)],[(46,60),(55,62)],[(39,67),(62,69)]])
def entrance(where,detail=True):
    g=Mesh();stone=Mesh();metal=Mesh()
    w=PITCH*7+1.02
    left=mid-w*.5;end=mid+w*.5
    # Separate the exterior flights from the upper door platform.
    g.block('riser',left-1.04,end+1.04,-2.824,6.14,-.274,FL)
    for i in range(9):
        z=FL*i/9
        g.box('step',(mid,-6.044+.378*i,z+.5*FL/9),(PITCH*4.138,.393,FL/9),)
        g.box('libjoint',(mid,-6.237+.378*i,z+.848*FL/9),(PITCH*4.138,.02,.019))
    for sign in (-1,1):
        xl=mid+sign*(w*.25+PITCH*1.026)
        g.box('libstone',(xl,-4.437,.52*FL),(w*.5-PITCH*2.055,3.732,FL*1.03))
        for z0,dz,wid in [(FL+.144,.298,1.012),(FL+.366,.144,1.31)]:
            g.box('granite',(xl,-5.732,z0),(w*.5-PITCH*2.024,wid,dz))
        lantern(g,mid+sign*PITCH*2.226,-5.705,FL+.437)
    for i in range(8):
        x=mid+PITCH*(i-3.5)
        g.block('libjoint',x-.447,x+.447,-.43,.455,FL,LOW-.066)
        base=FL+.415
        for z,w1,t in [(FL+.113,1.233,.226),(FL+.286,1.067,.182),(FL+.398,.991,.057)]:
            g.box('libtrim',(x,0,z),(w1,w1,t))
        height=(LOW-base-.067)/14
        for k in range(14):
            g.box('libtrim',(x,0,base+height*(k+.5)),(.917,.908,height-.014))
        for z1 in [HEAD+.436,HEAD+1.043]:
            g.box('libtrim',(x,-.538,z1),(.413,.23,.397))
            g.box('libtrim',(x,-.673,z1),(.333,.066,.343))
        g.box('libtrim',(x,-.998,LOW-.421),(.379,1.836,.364))
        if i==7:continue
        q=x+PITCH*.5
        if i==3:
            curtain(g,x+.445,x+PITCH-.445,-.447,HEAD,LOW-.46,.968,.582)
        else:
            curtain(g,x+.445,x+PITCH-.445,-.447,HEAD,HEAD+1.056,.932,.539)
            g.box('libtrim',(q,.023,LOW-.731),(PITCH-.856,.9,.305))
            for s in (-1,1):
                for r in [.671,1.352]:g.box('libtrim',(q+s*r,-.106,HEAD+1.495),(.115,.329,.915))
            lattice(metal,q,-.244,HEAD+1.503,.677,.892,1,2,detail)
    for i in range(7):
        x=mid+PITCH*(i-3.)
        if 2<=i<=4:
            door(metal,x,i==3)
            for s in (-1,1):
                x0=x+1.112*s;x1=x+PITCH*.5*s
                curtain(stone,min(x0,x1),max(x0,x1),5.607,FL,LOW,.871,.671)
        else:
            for s in (-1,1):
                x0=x+.366*s;x1=x+PITCH*.5*s
                curtain(stone,min(x0,x1),max(x0,x1),5.607,FL,LOW)
            for h in [3.13,7.976]:panes(g,x,5.82,h,.759,2.131,1,1,'libglass0')
            for z1,z2 in [(FL,2.067),(4.18,6.91),(9.,LOW)]:curtain(stone,x-.368,x+.368,5.607,z1,z2)
    # Freestanding blocks shade the entrance, an open door looks all the way down the stack hall.
    g.block('libtrim',left,end,-.12,7.106,LOW-.797,LOW-.338)
    g.block('libtrim',left-.32,end+.32,5.59,11.061,LOW-.402,LOW+.184)
    for s in [-1.,1.]:
        g.box('libstone',(mid+s*8.202,11.6,FL+2.361),(.52,11.15,4.72))
        panes(metal,mid+s*6.721,6.33,FL+2.475,3.116,3.09)
    g.box(('e4dfd2',.246),(mid,11.26,FL-.076),(16.513,11.96,.152))
    g.box('wall',(mid,11.81,FL+4.862),(16.55,11.14,.273))
    g.box('libtrim',(mid,17.,FL+2.25),(16.57,.371,4.82))
    for k in range(7):
        g.box('steel',(mid+(k-3)*1.41,8.74,FL+.535),(.234,1.791,1.07))
        g.box('darkglass',(mid+(k-3)*1.41,8.74,FL+1.081),(.241,1.714,.054))
        g.box(('light','4bf8c6',.644),(mid+(k-3)*1.41,7.839,FL+.814),(.112,.021,.077))
    for i in range(9):
        for j in range(4):
            x=mid+(i-4)*1.831;y=7.45+j*2.568
            g.cylinder(('light','ffe9c6',5.426),(x,y,FL+4.706),(x,y,FL+4.754),.137)
    if detail:
        a=pos(mid,11.,FL+4.39)
        cine.light('大厅里的灯','AREA',a,'fff2da',685,(6.,8.),look=a-Z,where=where).visible_glossy=False
    tileband(g,mid,3.31,LOW,w+2.911,9.981,.872,.112,detail,1.47)
    g.block('libstone',mid-10.375,mid+10.375,1.55,9.862,LOW+.33,HIGH-.31)
    panes(g,mid,1.463,(LOW+HIGH)/2,20.27,2.102,19,1,'libglass3')
    for i in range(6):g.box('libtrim',(mid+(i-2.5)*4.016,1.377,(LOW+HIGH)/2),(.373,.76,3.19))
    tileband(g,mid,5.76,HIGH,23.421,11.30,.939,.136,detail,1.38)
    title(metal)
    putmesh(g,'西门 / 八柱七间·两进台阶与石灯',where,.007 if detail else 0)
    putmesh(stone,'银灰 / 入口分格',where,.006 if detail else 0)
    putmesh(metal,'西门 / 铜门·过梁与自书三字',where,.0027 if detail else 0)
def edges(where,detail=True):
    g=Mesh();m=Mesh()
    # Broken plan of both periods. Cut around both courtyards, including the staggered one at the back.
    volumes=[
        (-57.,-30.,6.388,19.098,12.56),(-50.51,-30.,19.093,49.9,12.21),(-50.5,-26.19,49.91,64.891,17.69),
        (-26.19,-8.19,18.93,74.56,15.723),(-57.98,-26.18,80.,116.94,15.08),(-26.19,-8.24,74.574,116.962,18.84),
        (-8.247,22.783,67.4,74.571,16.23),(-8.,22.811,94.494,103.,12.451),(9.49,60.916,102.945,131.,20.877),
        (22.809,38.18,6.423,81.369,12.19),(38.11,60.9,6.399,95.561,14.483),
        (60.915,94.59,6.41,95.57,17.56),(94.59,121.163,59.099,95.57,19.88),
        (-7.97,21.14,6.395,18.687,11.233),(21.144,57.38,.414,6.421,SOUTH-.371)]
    for i,(x0,x1,y0,y1,hz)in enumerate(volumes):
        g.block('libstone',x0,x1,y0,y1,-3.81,hz)
        g.block('riser',x0+.14,x1-.14,y0+.14,y1-.14,hz,hz+.14)
        for x in [x0+.164,x1-.164]:g.box('granite',(x,.5*(y0+y1),hz+.323),(.314,y1-y0,.691))
        for y in [y0+.164,y1-.164]:g.box('granite',(.5*(x0+x1),y,hz+.323),(x1-x0,.314,.692))
        nx=max(2,round((x1-x0)/3.47));ny=max(2,round((y1-y0)/3.65));nz=round((hz-1.24)/3.874)
        for j in range(nz):
            z=2.778+3.832*j
            for ix in range(nx):
                x=mix(x0,x1,(ix+.5)/nx)
                for y,sgn in [(y0,-1),(y1,1)]:
                    if i==13 and y==y0 and x< -2.11:continue
                    if sgn==-1 and i in [0,13,14,15]:
                        for s in [-1.,1.]:g.box('libtrim',(x+s*.954,y-.067,z),(.116,.255,2.737))
                        panes(m,x,y-.052,z,1.74,2.457,2,2,'libglass'+str((ix*11+j*3)%6),high=True)
                        g.box('libtrim',(x,y-.068,z+1.318),(2.116,.163,.113))
                    else:g.box('libglass'+str((ix*11+j*3)%6),(x,y+.034*sgn,z),(1.753,.091,2.171))
                    g.box('libtrim',(x,y+.175*sgn,z-1.112),(1.91,.351,.124))
            for iy in range(ny):
                y=mix(y0,y1,(iy+.5)/ny)
                for x,sgn in [(x0,-1),(x1,1)]:
                    g.box('libglass'+str((iy*3+j*2)%6),(x+.064*sgn,y,z),(.117,1.691,2.198))
                    g.box('libtrim',(x+.227*sgn,y,z-1.151),(.461,1.788,.173))
        if i in (0,2,3,4,6,8,10,12):
            tileband(g,.5*(x0+x1),.5*(y0+y1),hz+.359,x1-x0+1.17,y1-y0+1.121,.815,.126,detail and i==0)
    # West range and south wing face the plane trees of Century Plaza.
    for x in np.linspace(21.54,57.368,10):
        ornament.pilaster(g,x,.012,FL,SOUTH-.351,.83,.973,'libtrim')
    tileband(g,39.618,4.111,SOUTH,39.26,9.728,1.39,.134,detail)
    g.block('libstone',-7.98,24.981,4.419,15.66,11.21,HIGH-.096)
    panes(m,10.97,4.33,13.771,27.366,2.187,24,1)
    tileband(g,9.031,9.911,HIGH,32.373,12.79,.934,.141,detail)
    g.block('libstone',56.91,94.601,6.284,37.64,FL,EDGE)
    g.block('libtrim',60.94,90.38,6.064,37.89,EDGE,EDGE+1.611)
    for i in range(7):
        x=63.626+i*3.991
        for z in range(6):
            panes(m,x,6.019,2.828+z*3.712,2.317,2.677,2,1,'libglass'+str((z+3*i)%6))
        for s in [-1.,1.]:m.box('libtrim',(x+1.518*s,5.934,(EDGE+1.878)*.5),(.384,.815,EDGE+1.99))
    tileband(g,75.351,9.673,EDGE+2.073,29.33,7.238,.983,.135,detail)
    g.block('libstone',57.176,91.84,12.59,37.22,EDGE-.194,ROOF-.376)
    tileband(g,74.285,24.946,ROOF,36.111,27.24,1.282,.133,detail,1.883)
    for x,y,d,s,h in [(74.21,48.377,15.77,35.22,27.06),(75.096,78.55,29.281,37.,24.31),(42.,115.03,27.11,34.,23.512),(36.43,104.09,17.42,17.92,25.835)]:
        g.box('libstone',(x,y,h*.5),(s,d,h))
        for i in range(2):panes(m,x,y-d*.5-.041,h-1.53-i*3.64,s-.891,2.311,round(s/1.42),1,'libglass3',high=False)
        tileband(g,x,y,h,s+1.558,d+1.471,1.13,.13,detail,1.645)
    # Behind the west reading room, a wide service deck with a row of meter-high louvers.
    g.block('cement',22.97,56.12,12.09,46.98,12.21,13.561)
    for s in (-1,1):g.box('granite',(39.545+s*16.6,29.53,14.116),(.249,34.95,1.17))
    for x in (20.42,38.92):
        g.block('libstone',x-8.41,x+8.43,44.16,59.28,13.163,17.4)
        panes(m,x,44.074,15.773,14.617,2.07,9,1)
        tileband(g,x,51.708,17.91,17.766,16.023,.91,.128,detail,1.641)
    for x,y,span,depth,ht in [(0.,76.,16.63,28.57,20.55),(33.5,92.81,25.17,19.81,19.62),(-36.31,58.42,19.47,14.06,19.22)]:
        g.box('libstone',(x,y,ht*.5),(span,depth,ht))
        panes(m,x,y-depth*.5-.118,ht-1.719,span-.984,2.372,round(span/1.732),1,'libglass2',high=True)
        tileband(g,x,y,ht,span+1.71,depth+1.607,1.23,.271,detail,1.577)
    putmesh(g,'低廊与南北院 / 回字平面',where)
    putmesh(m,'世纪广场 / 南翼的竖窗',where)
def build(where,detail=True,night=False):
    material();rising(where,detail,night)
    entrance(where,detail);edges(where,detail)

def alt(x,y):
    # Lower landing joins the crown of 科技路. The map shows two individual short flights.
    return -1.657 if y< -21.098 else (-1.657+(y+21.098)/3.33*1.657 if y< -17.768 else 0.)
def floor_z(x,y):
    i,j=anchor(x,y)
    return org.z+alt(i,j)
def terrain(x,y,z):
    i,j=anchor(x,y)
    target=org.z-.171-1.657*np.clip((-j-17.366)/3.485,0,1)
    f=np.minimum(np.minimum((i+67)/12,(121.-i)/14),np.minimum((j+64)/17,(154.-j)/16))
    return z+(target-z)*np.clip(f,0,1)
def court(where):
    g=Mesh();r=Mesh();rng=random.Random(65573)
    colours=[('tint','granite',x)for x in (.77,.85,.91,.941,.993,1.03)]
    g.block('libjoint',-50.814,97.27,-17.77,7.122,-1.88,-.042)
    g.block('libjoint',-25.4,-5.,-31.12,-21.09,-2.255,-1.697)
    for i in range(127):
        x=-50.81+i*1.163
        for j in range(29):
            if x>53 and j>26:continue
            r.box(rng.choice(colours),(x+.5815,-17.77+.426+j*.85,-.05),(1.157,.844,.1))
    for i in range(10):
        y=-21.098+i*.333
        for j in range(16):g.box(rng.choice(colours),(-25.4+(j+.5)*1.275,y+.162,-1.657+.1657*i+.08285),(1.269,.342,.1657))
    for i in range(18):
        for j in range(14):
            r.box(rng.choice(colours),(-25.4+(i+.5)*20.4/18.,-21.098-(j+.5)*.72,-1.707),(1.128,.715,.1))
    # Low balustrade at the lower flight, stone return at its foot.
    for x in [-25.4,-5.]:
        for i in range(4):
            y=-21.07+i*1.128
            z=-1.657+i*.55233
            g.box('granite',(x,y,z+.351),(.31,.31,1.048))
            g.box('limestone',(x,y,z+.92),(.347,.347,.103))
        for dz in [.047,.68]:g.beam('riser',(x,-21.07,-1.657+dz),(x,-17.678,dz),.149,.166)
    g.block('road',-81.,149.,-40.889,-30.245,-2.03,-1.657)
    for i in range(42):
        g.box('limestone',(-79.13+i*5.218,-35.533,-1.655),(2.16,.132,.003))
    for i in range(7):g.box('limestone',(-18.7+i*1.04,-35.5,-1.653),(.523,10.,.004))
    g.block('riser',-54.3,97.,-45.193,-40.889,-2.22,-1.501)
    for x in [-2.45,-31.71,32.3,71.6]:
        p=v(x,-18.847,-1.914)
        g.cylinder('libbar',p,p+Z*7.291,.092,12,.076)
        g.tube('libbar',curve([p+Z*7.21,p+Z*7.969,p+Z*8.153+X*.335,p+Z*8.213+X*1.433],5),.078,10)
        g.box('libbar',p+Z*8.213+X*1.31,(1.192,.479,.121))
        g.box('liblamp',p+Z*8.139+X*1.31,(1.151,.409,.056))
    for side in [-1.,1.]:
        for i in range(18):
            x=-25.40-i*1.134-.567 if side<0 else -5.+i*1.134+.567
            for iz in range(3):
                r.box(('tint','granite',1.167),(x,-17.813,-.292-iz*.542),(1.119,.153,.533))
            r.box('limestone',(x,-17.781,-.053),(1.123,.371,.112))
    putmesh(g,'西阶 / 十级与科技路',where,.006)
    putmesh(r,'世纪广场 / 正门地坪',where)
def land(where):
    import west
    def mixed(x,y,z):
        a,b=anchor(x,y);weight=np.clip((69.+a)*-.144,0,1)
        t=terrain(x,y,z)
        return t+(west.terrain(x,y,z)-t)*weight
    site.ground(where,(-244,-381),span=2230,res=1,detail=193,adjust=mixed)
    site.buildings(where,origin=(-206,-397),radius=1331,skip=('r19725659','w103752732'),detail=255)
    def cut(x,y):
        i,j=anchor(x,y)
        s,t=west.area(x,y)
        return -60.<i<108 and -48.<j<138. or (-56.<t<67. and -63.<s<19.)
    site.roads(where,origin=(-214,-389),radius=973,skip=('w103642345',),exclude=cut,detail=145)
    site.population(where,(-222,-347),1373,cut=cut,lod3=92,lod4=258,density=.912)
    import wanlin
    wanlin.build(layer('万林 / 北塔左侧',where))
    west.yard(layer('万林 / 北广场',where))
def trees(where):
    r=random.Random(13247)
    for k,x0 in enumerate([-31.827,1.936]):
        side=-1 if not k else 1
        for i in range(6):
            p=pos(x0+side*r.uniform(-1.166,1.164)+side*i*5.76,-21.11+r.uniform(-1.32,1.41),-1.996)
            put(garden._tree('camphor' if i!=4 else 'plane',43+i%3+3*k,2 if i<2 else 3,'spring',i<2,clearance=1.73), '广场前 / 乔木',where,p,r.uniform(0,tau),r.uniform(1.171,1.576))
        for i in range(4):
            x0a=-29.7 if k==0 else -2.
            x=x0a+side*(1.418+i*6.)
            p=pos(x+(.69 if k and i==0 else 0),-27.14+r.uniform(-.67,.88),-2.07)
            put(garden._tree('camphor',91+i%2,2 if i<2 else 3,'spring',i<2,clearance=.506 if k==1 and i==0 else 0.),'科技路 / 香樟',where,p,r.uniform(0,tau),r.uniform(1.211,1.431))
    for i in range(11):
        p=pos(-67.441+i*2.,-8.29,-1.951)
        put(garden.tree('plane',63+i%2,3,wind=False),'万林南 / 高树',where,p,r.random()*tau,1.692)
    for i in range(8):
        p=pos(10.41+i*11.3,-28.38,-1.928)
        put(garden.tree('sequoia' if i%4 else 'cypress',63+i%2,3,wind=False),'科技路 / 针叶林',where,p,r.random()*tau,1.382)
def transit(where):
    rng=random.Random(98124)
    for i in range(41):
        if 17<=i<=22:continue
        x=mid+(i-20)*.921+rng.uniform(-.06,.06)
        q=pos(x,-8.072+rng.uniform(-.192,.178))
        a=angle+rng.uniform(-.165,.215)+(.0 if rng.random()<.294 else pi)
        if rng.random()<.382:bicycles.parked(where,q,a,rng.choice(['457066','934332','262935','a9b2b3','ddbe42']),2,phase=rng.random())
        else:ebikes.park(where,q,a,rng.randrange(26))
    for i,x,up in [(0,-17.53,True),(11,-14.46,False)]:
        ts=[(-6.044+.378*k,FL*(k+1)/9) for k in range(9)]
        if not up:ts.reverse()
        ts=ts[:]
        y0,z0=ts[0]
        path=actors.Steps([(abs(y-y0),z-z0)for y,z in ts],.378)
        path.pin=True;path.midshift=True;path.lip=.014
        students.person(where,i,pos(x,y0,z0),angle+pi*int(up),move='stairs',path=path,phase=1.615 if up else 1.031,gesture='' if up else 'book',period=14.06 if up else 13.53,rate=1,lod=1)
    for i,x,y,dx,dy,gesture in [(2,-17.919,-16.836,.686,4.133,'book'),(10,-20.781,-14.81,.431,3.953,''),(4,-12.712,-10.034,.181,-4.017,'carry'),(9,-11.824,-12.26,3.89,.427,''),(15,-7.13,-16.02,3.951,.035,''),(6,-20.42,-2.11,.21,3.53,'book')]:
        z=FL if y> -6.21 else 0.
        students.passing(where,i,pos(x,y,z),pos(x+dx,y+dy,z),gesture=gesture,period=13.31,phase=i*.177,lod=1,rate=1)
def take(c):
    cine.sky('afternoon',az=-144.5,alt=38.1,sun=3.628,fill=1.291,ex=.325)
    where=layer('文理学部 / 总馆')
    build(layer('西门到北塔',where))
    a=pos(mid,-5.94,6.55);b=pos(mid,6.,4.31)
    cine.light('台阶反光','AREA',a,'fff3e5',947,(23.9,7.183),look=b,where=where).visible_glossy=False
    land(layer('总馆后 / 珞珈山',where))
    court(layer('科技路和西阶',where))
    trees(layer('树阵 / 近景',where))
    a=pos(-10.42,-24.,2.1)
    cine.light('下阶 / 反射天光','AREA',a,'d6e6f8',519,(16.1,5.3),look=pos(-11.,-17.85,-.77),where=where).visible_glossy=False
    transit(layer('午后借还 / 交通与演员',where))
    unit.track(c,pos(-4.667,-30.112,-.104),pos(-3.768,-29.945,-.122),pos(-16.363,-1.03,5.259),pos(-16.142,-1.121,5.171),32.614,4.1,focus=(25.91,23.27))
