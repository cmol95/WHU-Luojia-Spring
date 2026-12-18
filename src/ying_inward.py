"""樱园天井侧。2026-03-07 Slowdown-X 实拍 01:27–02:12 可见进门左侧的一列家具。
未经展示的另一侧按双人间镜像推演，房间在楼内的具体位置没有实测。
This is the inward room set. The front, two-window sample room stays in ying_room.py.
"""
from geo import *
from math import copysign
import cine,mats,furnish,kit,ornament,cell,ying_room
from unit import track
P=v(27.4+1.536,27.127,10.735-1.555)
def loc(x=0,y=0,z=0):return P+v(x,y,z)
W='red_elm'
D='edge_elm'
L='inlaid_elm'
WINDOW=('652228',.268,.09)
GRIP=('8b653c',.323,.714)
RAIL=('512b29',.274,.274)
BONE=('f4eee2',.658,.04)
CONCRETE=('a39d94',.777,.025)
def trim(g,base,q,n,r,mat=D):
    # S-scroll cut shallowly into the cornice of the chair, shelf and bed.
    for j in range(n):
        p=V(base)+q@v((j-(n-1)*.5)*r*1.97,0,0)
        ring=lambda a:p+q@v(cos(a)*r*.924,0,sin(a)*r*.782)
        g.tube(mat,[ring(t)for t in np.linspace(0,tau,17)],r*.131,6)
        for s in (-1,1):
            g.tube(mat,[p+q@v((.52*t-.295*(1-.64*t)*cos(6.*t))*r*s,.00086,sin(5.6*t)*r*.525*s) for t in np.linspace(.01,1.,13)],r*.084,6)
def handle(g,p,q,span=.124):
    for d in [-1,1]:
        c0=p+q@v(d*span*.5,0,0)
        g.ball(GRIP,c0,(.012,.008,.012),14,7,q)
        g.cylinder(GRIP,c0,c0+q@v(0,.017,0),.0065,12)
    g.tube(GRIP,[p+q@v(.5*t*span,.017+.012*(1-t*t),-.008*(1-t*t))for t in np.linspace(-1,1,17)],.00633,10)
def tilemat():
    m,n=mats.make('细砂灰白 / 寝室地砖','d3cfc3');p=n.coord()
    broad=n.noise(p,3.7,3,.43);grain=n.noise(p,91.,3,.511)
    c=n.mix('c5c4b8','d7d3c8',n.ramp(broad,.239,.737))
    n.output(n.pbr(n.tint(c,n.mix('f0efe8','fffefb',grain)),.391,nrm=n.bump(grain,.00025,.349)))
    return m
def walls(where):
    g=Mesh();w=Mesh();d=Mesh();f=Mesh()
    mat=ying_room.cleanwall();base=tilemat()
    ornament.panel(g,mat,-1.536,1.536,0.,0.,3.14,[(-.721,.721,.677,2.441)],.356)
    for s in [-1,1]:
        g.box(mat,(s*1.567,2.502,1.569),(.121,5.035,3.14))
        g.box(CONCRETE,(s*1.504,2.533,.067),(.021,4.673,.135))
        g.box(WINDOW,(s*.682,.141,1.559),(.08,.123,1.779))
    g.box(CONCRETE,(0,.366,.069),(3.017,.021,.137))
    g.box(mat,(0,2.461,3.078),(3.125,5.04,.123))
    g.box('joint',(0,2.399,-.067),(3.134,5.171,.134))
    for h in range(9):
        for j in range(5):
            f.box(base,((j-2)*.602,h*.601+.3,.003),(.601,.6,.005))
    h0=.703;h1=2.413
    for z in (.708,2.41):w.box(WINDOW,(0,.142,z),(1.379,.125,.063))
    g.box(('cebca9',.336,.053),(0,.258,.654),(1.502,.329,.056))
    # Through-mullion central stay and rotating brass cremone latch.
    for j,(s,ang) in enumerate([(-1,.267),(1,1.062)]):
        pivot=v(.646*s,.121,1.556)
        q=rotz(s*ang)
        def at(u,y,z):return pivot+q@v(-s*u,y,z)
        for x in (.024,.619):
            w.box(WINDOW,at(x,0.,0),(.048,.051,1.653),q)
            w.box(WINDOW,at(x,.031,0),(.022,.012,1.651),q)
        for z in (-.803,-.454,-.213,.514,.802):
            w.box(WINDOW,at(.321,0.,z),(.551,.056,.044 if abs(z)>.7 else .028),q)
        for z,span in ((-.622,.307),(.651,.256)):w.box(WINDOW,at(.321,0.,z),(.027,.046,span),q)
        w.box('glass',at(.321,-.009,0),(.565,.0049,1.581),q)
        for z in (-.566,.566):
            w.cylinder('bronze',at(.005,.032,z-.053),at(.005,.032,z+.053),.011,16)
        a=.623
        if s<0:
            w.cylinder('bronze',at(a,.041,-.764),at(a,.041,.764),.006,13)
            for z in [-.68,-.22,.22,.672]:w.box('bronze',at(a,.046,z),(.024,.023,.032),q)
        w.box('bronze',at(a,.041,-.112),(.036,.023,.179),q)
        for z in (-.225,.0):
            w.ball(GRIP,at(a,.051,z),(.016,.009,.028),13,7,q)
            w.ball('brass',at(a,.064,z),.0042)
        w.cylinder(GRIP,at(a,.059,-.108),at(a,.091,-.108),.014,20)
        w.ring(GRIP,at(a,.081,-.124),q@Y,.027,.0043,29)
    for z in (.716,1.132):w.box(RAIL,(0,.293,z),(1.423,.036,.038))
    for i in range(12):w.box(RAIL,((i-5.5)*.125,.296,.924),(.017,.022,.396))
    # A spare curtain rail, hung high as in the walk-through.
    w.cylinder(('ded8c9',.321,.36),(-1.223,.473,2.813),(1.218,.473,2.813),.0126,21)
    for side in [-1,1]:
        w.cylinder('steel',(side*1.111,.337,2.815),(side*1.111,.493,2.815),.013,16)
        w.ball(BONE,(side*1.223,.473,2.813),.024,16,7)
    # Entry door opens against the right-hand partition. AC grille above.
    ornament.panel(g,mat,-1.513,1.513,4.712,0,3.019,[(-.502,.502,0,2.238)],.127)
    ornament.framed(g,WINDOW,(0,4.741,1.081),(1.139,2.359),.078,.215)
    g.box('paint',(0,4.695,2.681),(.862,.054,.221))
    g.box('#303432',(0,4.668,2.681),(.801,.012,.161))
    for j in range(26):d.box(BONE,((j-12.5)*.031,4.654,2.681),(.007,.017,.156))
    for k in (-1,1):d.box(BONE,(0,4.65,2.684+k*.032),(.812,.016,.007))
    a=rotz(-1.712);pivot=v(-.483,4.679,0)
    d.box(WINDOW,pivot+a@v(.481,0,1.084),(.956,.051,2.174),a)
    for s in [-1,1]:
        for z in (.421,1.119,1.822):
            d.box(WINDOW,pivot+a@v(.484,.028*s,z),(.75,.02,.531),a)
        handle(d,pivot+a@v(.8,.041*s,.916),a if s>0 else a@rotz(pi))
    for side in (-1,1):
        d.box(('e9e6d7',.373,.02),(1.494*side,2.611,1.112),(.032,.184,.091))
        for k in range(5):d.box('#454349',(1.473*side,2.605+.033*k-.066,1.118),(.009,.009,.02))
    f.done('浅灰地面 / 六百方砖',where,P,edge=.00034)
    g.done('内庭寝室 / 单开间、窗揭、门楣风口',where,P,edge=.00219)
    w.done('朱漆外开格扇 / 矮栏与古铜插销',where,P,edge=.00137)
    d.done('木门与五金',where,P,edge=.0027)

def bed(where,s):
    r=random.Random(21+int(s));f=Mesh();g=Mesh();d=Mesh()
    p=loc(s*1.017,1.475,0)
    # The 85 × 195 cm measurement is the occupant's estimate, not a construction survey.
    g.box(W,(0,0,.225),(.911,2.021,.367))
    for i in [-1,1]:
        for j in [-1,1]:
            g.box(W,(.429*i,.981*j,.216),(.071,.071,.426))
            g.box(D,(.431*i,.979*j,.041),(.071,.071,.069))
        g.box(L,(i*.437,.0,.402),(.041,2.028,.063))
    for j in range(3):
        y=.638*(j-1)
        g.box(D,(-.46*s,y,.214),(.012,.621,.28))
        g.box(W,(-.473*s,y,.214),(.017,.597,.252))
        handle(g,v(-.488*s,y,.278),rotz(pi*.5*s))
    g.box(W,(0,-1.008,.618),(.913,.057,.558))
    g.box('joint',(0,-.976,.661),(.818,.013,.289))
    g.box(L,(0,-.967,.659),(.797,.017,.273))
    g.box(D,(0,-.968,.851),(.821,.023,.061))
    trim(g,(0,-.949,.851),rotz(0),11,.0361,L)
    g.box(W,(0,-1.007,.9),(.929,.077,.031))
    g.box(W,(0,1.007,.348),(.924,.05,.189))
    g.box(L,(0,1.005,.448),(.928,.063,.028))
    g.done('单人床 / 回纹床头、床箱',where,p,edge=.0033)
    cm=furnish.linen('9bbac9' if s>0 else 'c7cbbd',.054)
    hem=furnish.linen('c3d4d6' if s>0 else 'efe4d1',.046)
    fold=furnish.linen('e6c796' if s>0 else '5b7b84',.056)
    kit.softcase(f,cm,(0,0,.467),(.451,.971,.062),r,0)
    def surface(t,u):
        x=.443*u*s
        y=t*.965
        z=.535-.022*u**14-.021*t**14+.0033*sin(12.54*u+9.21*t)*cos(2.9*t+3.71*u)
        z+=.0048*bell(abs(u)-.919,.167)*cos(21*t+4.71*u)
        return v(x,y,z)
    f.grid(cm,[[surface(t,u) for u in np.linspace(-1.,1.,58)]for t in np.linspace(-1.,1.,102)],False,True,s<0)
    for sign in (-1,1):f.tube(hem,[surface(t,sign*.987)for t in np.linspace(-1.,1.,103)],.0032,7)
    pillow=kit.softcase(f,furnish.linen('809f9f' if s>0 else 'e1d7ca',.046),(.0145,-.707,.598),(.317,.192,.072),r,0)
    f.tube(hem,[pillow(t,.01)for t in np.linspace(0,tau,111)],.0041,8)
    # A folded quilt occupies the wall side, leaving the blue sheet in view.
    mid=.224*s if s>0 else -.058
    y=-.056 if s>0 else .586
    sx=.212 if s>0 else .369;sy=.414 if s>0 else .286
    # Thin, partly compressed quilt. Long uneven seams and a rolled-over end.
    def quilt(a,t,j):
        def sp(x,n): return copysign(abs(x)**n,x)
        u=sp(cos(a),.187);b=sp(sin(a),.184)
        edge=sp(cos(t),.248);zi=sp(sin(t),.617)
        x=mid-.008*j+(sx-.009*j)*u*edge
        dy=(sy-.011*j)*b*edge
        x+=.009*cos(17*dy+j)*edge+.011*dy
        z=.562+.057*j+.0312*zi
        z+=.0037*cos(34*x+8*dy)*sin(14*dy+1.31)+.0039*cos(18*dy+2*x)
        z+=.0017*zi*cos(48.71*x+3*dy)+.0038*u*edge
        z-=.005*abs(b)**12+.002*abs(u)**20
        return v(x,y+.014*j+dy+.009*sin(8*x+1.31*j),z)
    for j in range(3):
        angles=np.arange(120)*(tau/120)
        ts=np.linspace(-pi/2+.00001,pi/2-.00001,23)
        f.grid(fold if j>0 else hem,[[quilt(a,t,j) for a in angles]for t in ts],True,True,caps=True)
        f.tube(hem if j else fold,[quilt(a,-.131,j)for a in np.linspace(0,tau,129)],.0019,7)
    # Solve the Lp corner parameter so each stitch keeps a constant x on the quilt.
    for u in (-.47,.082,.579):
        line=[]
        for t in np.linspace(-.925,.925,93):
            radius=(abs(u)**(2/.187)+abs(t)**(2/.184))**(.187/2)
            ang=atan2(copysign(abs(t)**(1/.184),t),copysign(abs(u)**(1/.187),u))
            line.append(quilt(ang,acos(min(.99999,radius**(1/.248))),2)+Z*.00065)
        f.tube(fold,line,.00121,5)
    f.done('浅蓝床单与折被' if s>0 else '茶白床单与折被',where,p)
    # Shared light, separate cabinets. A small walnut plinth supports each on the tile.
    h=v(-.655*s,-.731,0)
    d.box(D,h+Z*.047,(.316,.357,.084))
    d.box(W,h+Z*.315,(.36,.39,.496))
    d.box(L,h+Z*.586,(.389,.412,.041))
    for j in range(2):
        x=h+Z*(.215+.216*j)
        d.box(D,x+Y*.202,(.321,.024,.199))
        d.box(W,x+Y*.216,(.297,.019,.177))
        handle(d,x+Y*.226,rotz(0))
    if s>0:
        d.box(('b2c0be',.443),(h.x,h.y,.657),(.202,.113,.096))
        d.box('paper',(h.x,h.y,.708),(.188,.097,.009))
        d.box('#728c8d',(h.x,h.y,.714),(.113,.023,.004))
        d.grid('paper',[[h+v(.05*u*(1-.126*t),.008*sin(5*u+t*3)+.0213*t,.709+.078*t-.014*u*t+.007*sin(u*7.)*t)for u in np.linspace(-1,1,16)]for t in np.linspace(0,1,11)])
    else:
        for i in range(2):
            k=rotz(.17*i)
            d.box('#6c837d' if not i else '#a8594c',h+Z*(.621+i*.033),(.173,.211,.028),k)
            d.box('paper',h+Z*(.621+i*.033)+Y*.006,(.169,.212,.024),k)
        furnish.vessel(d,h+Y*.016+Z*.669,'d7e2dc',.039,.086)
    d.done('双抽床头柜 / 锻铜拉手',where,p,edge=.0027)
def student_chair(where,p,s):
    g=Mesh();f=Mesh();u=rotz((pi*.5-.059)*s)
    def pt(x,y,z):return v(x,y,z)
    for a in [-1,1]:
        for b in [-1,1]:
            g.beam(W,pt(.197*a,b*.199,.029),pt(a*.181,b*.166,.455),.043,.037)
            g.ball(L,pt(.197*a,b*.199,.029),(.029,.03,.022),17,8)
        g.beam(W,pt(.179*a,.171,.404),pt(.191*a,.252,.902),.037,.043)
        g.beam(W,pt(.182*a,-.146,.435),pt(.182*a,-.137,.635),.03,.034)
        g.tube(W,curve([pt(.184*a,.211,.662),pt(.189*a,.099,.658),pt(.182*a,-.093,.645),pt(.181*a,-.183,.634)],5),.0224,13)
    for x in np.linspace(-.147,.147,7):g.beam(W,(x,.179,.451),(x,.247,.867),.021,.021)
    g.box(W,(0,0,.425),(.434,.421,.057))
    g.box(L,(0,.252,.886),(.424,.047,.099),Q(X,-.141))
    g.done('扶手书椅',where,p,u,edge=.0064)
    cotton=furnish.linen('99b9b7' if s>0 else 'cabbab',.052)
    k=kit.softcase(f,cotton,(0,-.021,.493),(.19,.188,.045),random.Random(32),0)
    f.tube(furnish.linen('f3eee2',.083),[k(a,.0) for a in np.linspace(0,tau,83)],.004,7)
    pillow=Mesh()
    k=kit.softcase(pillow,cotton,(0,0,0),(.171,.166,.046),random.Random(85),0)
    pillow.tube(furnish.linen('e9ecdc',.058),[k(a,.0) for a in np.linspace(0,tau,87)],.004,7)
    f.join(pillow,(0,.156,.673),Q(X,1.44))
    f.done('棉麻坐垫',where,p,u)

def desk(where,s):
    # Local -Y is the long wall behind the monitor.
    q=rotz(pi*.5*s);p=loc(1.179*s,3.079,0)
    f=Mesh();d=Mesh();r=random.Random(328+s)
    f.box(W,(0,0,.763),(1.12,.609,.043))
    f.box(L,(0,0,.786),(1.129,.618,.011))
    for a in [-1,1]:
        for b in [-1,1]:
            # Chamfered through legs with turned feet.
            x=.502*a;y=.236*b
            f.box(W,(x,y,.449),(.064,.062,.596))
            f.lathe(L,(x,y,.006),[(.039,0),(.042,.012),(.039,.036),(.028,.055),(.028,.125),(.045,.137),(.038,.173)],13)
            f.box(L,(x,y,.175),(.068,.069,.033))
        f.box(W,(a*.524,-.176,1.13),(.039,.206,.693))
        f.box(D,(a*.52,-.192,1.452),(.047,.231,.04))
    f.box(W,(0,-.271,1.147),(1.038,.037,.718))
    for z in (1.048,1.445):
        f.box(W,(0,-.16,z),(1.063,.239,.023))
        f.box(L,(0,-.049,z), (1.069,.028,.022))
    f.box(W,(0,-.062,1.451),(1.093,.056,.066))
    trim(f,(0,-.031,1.453),rotz(0),17,.0318,D)
    f.box(W,(0,-.232,.554),(1.011,.04,.389))
    f.box(W,(0,.227,.681),(.912,.091,.128))
    for i in (-1,1):
        f.box(D,(i*.225,.276,.68),(.427,.024,.117))
        f.box(W,(i*.225,.291,.68),(.402,.018,.099))
        handle(f,v(i*.225,.302,.683),rotz(0))
    # Cobalt desk mat, lifted page, edge binding. The shelf remains distinct from the desk.
    f.box('#345980' if s>0 else '#5f7165',(0,.079,.794),(.929,.43,.004))
    for i in range(6):d.box('#b7cfd3',(-.361+.066*i,.269,.7962),(.049,.002,.0007))
    for i in range(3):
        a=rotz(.074*i-.181)
        u=v(.342,.106,.812+.032*i)
        d.box(['#c7b8a2','#894334','#7fa29c'][i],u,(.147,.189,.031),a)
        d.box('paper',u+Y*.003,(.143,.192,.024),a)
    # Personal notebooks, thesis binders and an enamel tumbler.
    for i in range(11 if s>0 else 17):
        w0=.032;wd=r.uniform(.126,.184);h=r.uniform(.191,.277)
        x=.476-i*.041
        col=r.choice(['#dbd7cd','#42736f','#967051','#243d56','#b77c51','#9ca4a4'])
        d.box(col,(x,-.163,1.062+h*.5),(w0,wd,h))
        d.box('paper',(x,-.167,1.064+h*.5),(w0-.005,wd-.011,h-.001))
        for j in range(4):d.box('#efebdd' if i%4 else '#4f5c67',(x,-.161+wd/2,1.033+h-.013*j),(.017,.002,.006))
    furnish.vessel(d,(-.397,.018,.796),'d7e2db' if s>0 else '527b8f',.043,.119,True,False)
    # Tiny clock and frame on the shelf.
    d.box(W,(-.216,-.128,1.143),(.149,.017,.156),Q(X,.152))
    d.box('#394e5f',(-.216,-.113,1.143),(.136,.009,.137),Q(X,.152))
    for j in range(12):
        t=tau*j/12
        d.ball('#e6d7be',(-.216+.051*cos(t),-.094,1.143+.051*sin(t)),.0037,9,5)
    d.beam('paper',(-.216,-.092,1.143),(-.219,-.092,1.178),.0028,.003)
    d.beam('paper',(-.216,-.092,1.143),(-.174,-.092,1.165),.0026,.003)
    if s==1:
        casing=('c0c0b9',.303,.734);keyboard=('#22272e')
        d.box(casing,(-.046,.112,.805),(.344,.232,.016))
        d.box(keyboard,(-.046,.069,.813),(.33,.125,.003))
        for j in range(6):
            for i in range(15):
                d.box('#474d55',(-.193+.021*i,.02*j+.019,.815),(.019,.0177,.003))
        d.box(('aaa9a1',.37,.62),(-.046,.178,.815),(.135,.067,.003))
        a=Q(X,.208);o=v(-.046,.005,.812)
        def at(x,y,z):return o+a@v(x,y,z)
        d.box(casing,at(0,0,.112),(.344,.006,.224),a)
        d.box('ink',at(0,.0036,.113),(.342,.002,.221),a)
        d.box(('151d29',.221,.412),at(0,.005,.114),(.332,.001,.2),a)
        d.tube('#384953',curve([(.123,.047,.805),(.191,.051,.801),(.18,-.081,.825),(.454,-.133,.827),(.514,-.022,.804),(.575,-.012,.771),(.582,-.059,.596)],6),.0023,7)
    else:
        d.box(W,(0,.123,.808),(.343,.228,.023),-.098)
        for j in [-1,1]:
            d.box('paper',(.082*j,.123,.82-.009*j),(.169,.227,.014),Q(Y,.072*j))
        d.cylinder('#4b777c',(-.145,.023,.844),(-.077,.192,.844),.0053,10)
    f.done('写字桌 / 雕边书架与两抽屉',where,p,q,edge=.0035)
    d.done('床脚桌面 / 书、钟与笔记本电脑',where,p,q,edge=.00074)
    student_chair(where,loc(s*(.54 if s>0 else .589),3.088+.077*s,.001),s)
    # Tall wardrobe near the door.
    f=Mesh();p=loc(s*1.187,4.146,0)
    f.box(W,(0,0,1.018),(.912,.543,1.996))
    for i in [-1,1]:
        f.box(D,(i*.219,.283,1.042),(.42,.033,1.843))
        for z,h in [(.518,.638),(1.438,.907)]:
            f.box(L,(i*.219,.301,z),(.359,.029,h))
            f.box(W,(i*.219,.318,z),(.32,.031,h-.061))
        handle(f,v(i*.059,.348,.997),Q(Y,pi*.5),.173)
    f.box(W,(0,0,2.041),(.935,.605,.087))
    trim(f,(0,.311,2.037),rotz(0),14,.033,D)
    f.box(D,(0,.002,2.092),(.943,.629,.028))
    f.box(('343735',.517,.22),(.023,.011,2.284),(.77,.464,.344))
    for i in [-1,1]:f.box('iron',(.241*i,.011,2.284),(.043,.476,.352))
    f.done('门边衣柜 / 箱包',where,p,q,edge=.0054)

def court(where):
    # Opposite corridor with a continuous high sill, columns, drain and a clothes line.
    g=Mesh();f=Mesh()
    for level in [-1,0,1]:
        z=level*3.171
        g.box('granite',(0,-5.294,z-.107),(18.018,1.865,.217))
        g.box('brick',(0,-6.347,z+1.55),(18.038,.325,3.114))
        g.box(('ada692',.782),(0,-4.431,z-.184),(18.031,.198,.271))
        for i in range(-3,4):
            x=i*3.072-.391
            for side in [-1,1]:
                f.box('cement',(x+side*1.504,-4.648,z+1.57),(.126,.267,3.132))
            f.box(WINDOW,(x,-6.147,z+1.108),(1.025,.166,2.322))
            f.box(D,(x,-6.029,z+.341),(.819,.081,.405))
            f.box(WINDOW,(x,-6.035,z+1.338),(.856,.043,1.227))
            f.box('darkglass',(x,-6.018,z+2.112),(.895,.058,.239))
            for dx in np.arange(-.37,.44,.147):f.box(WINDOW,(x+dx,-5.982,z+2.132),(.028,.048,.239))
            handle(f,v(x+.347,-5.985,z+.928),rotz(0))
            f.box(BONE,(x-.682,-6.167,z+1.622),(.224,.026,.152))
            f.box('darkglass',(x+1.119,-6.123,z+1.626),(.673,.155,1.676))
            ornament.framed(f,WINDOW,(x+1.119,-6.034,z+1.626),(.737,1.722),.057,.051)
            for j in range(4):f.box(WINDOW,(x+1.119,-6.037,z+.963+.393*j),(.681,.042,.022))
        for z1 in [.16,.95]:f.box('iron',(0,-4.547,z+z1),(18.01,.048,.042))
        for i in range(-70,71):f.box('iron',(i*.126,-4.547,z+.541),(.017,.021,.817))
        f.cylinder('steel',(-9.,-4.164,z+2.312),(9.,-4.164,z+2.312),.0135,13)
    f.cylinder(('b1b4ae',.53,.184),(.791,-4.287,-3.26),(.791,-4.287,5.19),.064,22)
    for z in np.arange(-2.46,5.,1.436):
        f.cylinder('steel',(.791,-4.287,z),(.791,-4.287,z+.073),.071,22)
    g.box('wetstone',(0,-2.36,-3.21),(13.61,4.69,.145))
    f.done('回廊 / 红门与檐口落水管',where,P,edge=.003)
    g.done('天井另一侧 / 走廊与砖墙',where,P)
    for j,x in enumerate([-1.248,.789,1.691,2.652]):
        cell.tshirt(where,loc(x,-4.164,2.309),.152*j-.29,['afc3cc','e5d4cc','a5a299','4c606d'][j],6*j+15,.885+.029*j,wind=.101)
def lived(where):
    g=Mesh();f=Mesh()
    # The original plaster finish continues behind the bed and coat hooks.
    for j,y in enumerate([1.891,2.122,2.357]):
        g.box(('eceade',.535),(1.492,y,2.013),(.031,.041,.074))
        g.tube('steel',curve([(1.479,y,2.012),(1.451,y,1.972),(1.414,y,1.961),(1.396,y,1.996)],6),.0048,9)
    cell.tshirt(where,loc(1.365,1.906,1.988),pi*.5-.106,'414952',71,1.056,wind=.026)
    g.cylinder('bronze',(1.473,1.891,1.982),(1.349,1.906,1.982),.007,14)
    cell.tshirt(where,loc(1.162,2.234,1.994),pi*.5+.106,'d8d5c9',57,.893,wind=.047)
    g.cylinder('bronze',(1.471,2.359,1.983),(1.146,2.231,1.985),.007,14)
    # Leave the strip below the window in view. Occupants bring their own luggage.
    # Pinned film stills on the side opposite the doorway.
    for i,k in enumerate(('S12','S43','S19')):
        q=rotz(-pi/2)@Q(Y,.109-.112*i)
        p=v(-1.494,1.155+i*.233,1.423+.053*sin(i*2.604))
        f.box('paper',p,(.183,.002,.167),q)
        card=Mesh()
        m,n=mats.make('樱园内庭 / '+k,'e5d6c7')
        n.output(n.pbr(n.tex(DATA/'props'/'ying'/(k+'.png'),box=False).outputs[0],.529))
        card.face(m,[v(a,.0013,z+.016) for a,z in ((.079,-.057),(-.079,-.057),(-.079,.057),(.079,.057))])
        card.uv=[(.21,0),(.79,0),(.79,1),(.21,1)]
        card.done('从春天收来的照片',where,P+p,q)
        f.box(('c8b28a',.763),p+q@v(0,.003,.08),(.058,.0021,.019),q)
    g.done('倚墙衣物与挂钩',where,P,edge=.004)
    f.done('床边挂画与和纸胶带',where,P)
    furnish.pothos(where,loc(-.411,.18,.689),57,.661,'d7d4bc',.431,ledge=.172)
def build(c):
    mats.interior_woods()
    mats.scans.update({
       W:('american_walnut_veneer','b16a47',.939,.329,.000369,False,False,.766,.934),
       D:('american_walnut_veneer','885033',.719,.388,.000264,False,False,.772,.933),
       L:('american_walnut_veneer','cd8557',1.042,.345,.000311,False,False,.815,.869)})
    cine.sky('high',az=-75.2,alt=44.3,ex=.846,fill=1.046,sun=3.77)
    bpy.context.scene['实拍']='https://www.douyin.com/video/7614437893901946468'
    bpy.context.scene['实拍时间']='2026-03-07 / 房间 01:27–02:12'
    bpy.context.scene['布置']='天井侧寝室，按该层常见的双人间布局推演。作者估计床宽 0.85 m、长 1.95 m。右侧未入画，按同款木家具推演。'
    a=layer('樱园 / 天井侧寝室')
    walls(a)
    for s in [-1,1]:
        k=layer(('窗左 / 实拍结构' if s>0 else '窗右 / 同型推演'),a)
        bed(k,s);desk(k,s)
    lived(a)
    court(layer('樱园 / 天井对侧廊道'))
    def light(name,pos,col,e,w,t):
        cine.light(name,'AREA',loc(*pos),col,e,w,look=loc(*t)).visible_glossy=False
    light('天井 / 窗前反光',(0,-.717,1.909),'e7f2ff',152,(1.285,2.113),(0,1.469,.59))
    light('门边 / 走廊暖光',(.385,4.208,2.734),'fff1d8',38.426,(1.77,1.173),(.328,.86,.931))
    light('天花 / 漫反照',(-.735,2.299,2.841),'fff2dd',23.41,1.849,(1.385,1.713,1.12))
    light('云隙 / 檐口下的阳光',(-.927,-1.321,2.889),'ffdfaa',429.8,.301,(1.481,1.713,.853))
    track(c,loc(-.212,4.548,1.291),loc(-.073,4.149,1.255),loc(.571,1.289,1.136),loc(.315,1.244,1.106),21.08,3.631,focus=(loc(.84,2.231,.951),loc(.731,.73,.889)))
