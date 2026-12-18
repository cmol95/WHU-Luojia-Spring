"""A classroom, the wind, paper and a sleeper. Time is local to the shot."""
from geo import *
import unit, cine, ornament, mats, fifth as h
from fifth import L2,FRONT,BACK,ROOM_Y,DESK
def bank():
    mats.interior_woods()
    m,n=mats.make('教室 / 白色乳胶漆','e3e2d8')
    p=n.coord()
    col=n.mix('cec9c3','edece1',n.noise(p,7,3,.538))
    n.output(n.pbr(col,.863,nrm=n.bump(n.noise(p,429,3,.57),.000073,.36)))
    mats.define('five_wall',m)
    for n,c,r,b in [('five_chalk','163831',.76,.36e-3),('five_floor','b9b6ab',.576,.9e-3),('five_trim','c1bfb8',.53,.182e-3)]:
        mats.define(n,mats.aged(n,c,r,b))
def seating(where,root):
    # Two or three fixed seats under a shared tabletop; all points refer to the same z datum.
    for k in [2,3]:
        g=Mesh();d=Mesh()
        W=.597*k
        g.box('oak',(0,0,.728),(.41,W,.034))
        g.box('walnut',(0,0,.7),(.34,W-.009,.026))
        g.box('oak',(.17,0,.603),(.019,W-.055,.194))
        for side in [1,-1]:
            y=side*(W/2-.094)
            for sx in [-.103,.052]:d.box('five_rim',(sx,y,.351),(.046,.039,.68))
            d.box('five_rim',(.003,y,.036),(.326,.081,.066))
            d.box('void',(.003,y,.008),(.36,.087,.017))
            d.box('five_tube',(-.257,y,.336),(.633,.04,.058))
            d.beam('five_rim',(-.326,y,.346),(-.151,y,.182),.028,.023)
        for i in range(k):
            y=.597*(i-(k-1)*.5)
            d.box('five_rim',(-.471,y,.397),(.287,.043,.076))
            g.box('oak',(-.443,y,.446),(.365,.462,.027))
            for s in [-1,1]:
                d.beam('five_cap',(-.584,y+s*.155,.386),(-.691,y+s*.155,.793),.039,.023)
                d.box('five_tube',(-.489,y+s*.085,.346),(.06,.323,.04))
            g.box('oak',(-.646,y,.733),(.022,.478,.318),Q(Y,-.135))
            for s in [-1,1]:d.cylinder('five_tube',(-.68,y+s*.155,.758),(-.629,y+s*.155,.758),.012,12)
        gm=g.mesh('浅色榉木 / 桌板与靠背');dm=d.mesh('灰钢 / 桌椅支架')
        for i in range(12):
            x=DESK.x+.969*(1-i)
            if x-.79<BACK:continue
            for y in ([DESK.y+.597*.5,ROOM_Y-(DESK.y+.597*.5)] if k==2 else [ROOM_Y/2]):
                pos=(x,y,L2)
                ob=put(gm,'教五 · 第%02d排 / %d人'%(i+1,k),where,pos,parent=root);bevel(ob,.0102,3)
                put(dm,'桌下',where,pos,parent=root)


def envelope(where,root,c):
    u=FRONT;l=BACK;y=ROOM_Y;z=L2
    g=Mesh()
    tile=.799
    for i in range(ceil((u-l)/tile)):
        for j in range(ceil((y-.31)/tile)):
            x=l+i*tile;b=.33+j*tile
            if b>=y:continue
            g.block('five_floor',x+.0008,min(u,x+tile)-.0008,b+.0008,min(y,b+tile)-.0008,z-.049,z+.002)
    for x in [u+.08,l-.08]:
        g.box('five_wall',(x,(y+.33)/2,z+h.FH*.5),(.16,y-.33,h.FH))
        g.box('five_rim',(x,(y+.33)/2,z+.068),(.179,y-.33,.136))
    for x in [l+.238,l+7.59,u-.217]:
        g.box('five_wall',(x,.419,z+h.FH*.5),(.41,.211,h.FH))
    gaps=[];td='five_cap'
    for x in [u-1.38,l+1.21]:
        gaps.append((x-.782,x+.782,z,z+2.558))
        ornament.framed(g,'five_cap',(x,y+.047,z+1.267),(1.555,2.55),.076,.139)
        for s in [-1,1]:
            a=x+s*.353
            if s>0 and x<u-3:continue
            g.box('oak',(a,y+.056,z+.586),(.694,.071,1.172))
            ornament.framed(g,'walnut',(a,y+.052,z+1.842),(.694,1.351),.105,.081)
            g.box('glass',(a,y+.051,z+1.835),(.51,.005,1.218))
            g.cylinder('five_tube',(a-.236*s,y-.111,z+.925),(a-.236*s,y+.194,z+.925),.032,16)
    ornament.panel(g,'five_wall',l,u,y,z,z+h.FH,gaps,.193)
    g.box('wall',((l+u)*.5,y+2.72,z+1.98),(u-l,.16,3.96))
    g.box('five_wall',((l+u)*.5,(y+.341)*.5,z+h.FH-.364),(u-l,y-.341,.132))
    for j in range(16):g.box('five_sill',((l+u)*.5,.358+j*.6,z+h.FH-.44),(u-l,.016,.023))
    for j in range(26):g.box('five_sill',(l+.626+j*.6,(y+.343)/2,z+h.FH-.44),(.015,y-.35,.022))
    g.done('教五 · 空教室 / 地砖、墙裙和顶棚',where,parent=root)

    g=Mesh()
    # board and projector, paused clock, attendance clipboard and filter vents
    g.box('walnut',(u-.769,y*.5,z+.083),(1.501,6.453,.166))
    g.box('oak',(u-.769,y*.5,z+.171),(1.506,6.473,.015))
    g.box('five_chalk',(u-.066,y*.5,z+1.888),(.081,5.013,1.823))
    for i in [1,-1]:
        g.box('five_tube',(u-.115,y*.5+i*2.517,z+1.888),(.076,.07,1.865))
        g.box('five_tube',(u-.115,y*.5,z+1.888+i*.908),(.076,5.081,.056))
    g.box('five_sill',(u-.187,y*.5,z+.944),(.178,5.083,.053))
    for i in range(4):g.box('paper',(u-.222,2.7+i*.15,z+.978),(.015,.073,.015))
    g.box('five_cap',(u-.314,y*.5,z+3.115),(.224,4.012,.175))
    g.box('five_trim',(u-.294,y*.5,z+2.773),(.122,3.84,.532))
    g.box('five_cap',(u-.3,y*.5,z+2.519),(.135,3.874,.032))
    for i in [-1,1]:
        p=(u-.167,y*.5+i*3.168,z+2.974)
        g.box('five_sill',p,(.225,.347,.522))
        for j in range(22):g.box('five_rim',(u-.283,p[1],p[2]-.203+j*.02),(.012,.276,.008))
    g.box('walnut',(u-.818,6.016,z+.689),(.645,1.004,1.056))
    g.box('oak',(u-.816,6.016,z+1.247),(.697,1.102,.087))
    g.box('five_rim',(u-.738,6.016,z+1.43),(.082,.493,.369),Q(Y,-.41))
    g.cylinder('#152122',(u-.889,6.488,z+1.287),(u-.916,6.342,z+1.609),.013,8)
    g.ball('ink',(u-.916,6.342,z+1.609),(.024,.041,.037))
    # Two rows of signature ceiling fans near light battens.
    for x in np.arange(l+1.311,u,2.554):
        for b in [1.312,4.436,7.56]:
            g.box('five_trim',(x,b,z+3.59),(.248,1.335,.146))
            for d in [-1,1]:
                g.cylinder('paper',(x+d*.066,b-.656,z+3.491),(x+d*.066,b+.656,z+3.491),.022,9)
                g.cylinder('five_rim',(x,b+d*.515,z+3.564),(x,b+d*.515,z+3.787),.012,7)
    for x in [l+2.78,l+7.244,l+12.44]:
        for y0 in [2.969,6.074]:
            p=v(x,y0,z+3.116)
            g.cylinder('five_trim',p,p+Z*.599,.018,8)
            g.cylinder('five_trim',p-Z*.052,p+Z*.109,.158,24)
            for i in range(3):
                a=x*.44+y0+i*tau/3.;g.box('five_trim',p+polar(a,.397),(.58,.117,.013),rotz(a)@Q(X,.113))
    g.done('黑板与讲台 / 两列吊扇',where,parent=root,edge=.003)
    chalk='d7d7c2'
    for i,txt in enumerate(['第三讲    建筑与环境','通风与采光','作业    画出校园的一段剖面']):
        ornament.label(txt,('#dbdcca',.88),(u-.112,4.349,z+2.319-i*.402),.195,where,angle=-pi/2,parent=root,fname=str(DATA/'fonts/LongCang/LongCang-Regular.ttf'))
    ornament.label('3 . 25     星期三',('#dcdccc',.822),(u-.112,6.03,z+2.271),.108,where,angle=-pi/2,parent=root)
def take(c):
    if c.number==45:
        import windowseat
        return windowseat.take(c)
    real=c.number==29
    bank();h.style()
    scene=layer('文理学部 / 第五教学楼');root=h.parent(scene,real)
    h.build(scene,root);h.yard(scene,root,real)
    room=layer('第二层 / 南侧临窗教室');envelope(room,root,c);seating(room,root)
    curtains(room,root,c);props(room,root)
    lighting(c)
    import studybook
    studybook.action(c,room,root)
    if real:
        cine.sky('high',az=-103,alt=52,ex=1.571,sun=4.03,fill=1.163)
        timetable(room,root,c);timetable_cam(c)
    else:
        cine.sky('afternoon',az=-104.5,alt=37.46,ex=.238,sun=3.794,fill=1.018).data.angle=radians(.82)



def printed(name):
    m,n=mats.make('教务 / 课表','ede9df')
    col=n.tex(DATA/'props'/'classroom'/(name+'.png'),box=False).outputs[0]
    n.output(n.pbr(col,.71))
    return m
FLAP=BACK+1.894
def timetable(where,root,c):
    g=Mesh()
    u=FLAP;y=ROOM_Y-.348;z=L2
    angle=-.082
    g.box('oak',(u,y,z+1.213),(.065,.688,2.406))
    g.box('five_rim',(u-.039,y,z+1.57),(.022,.537,.431))
    g.box('five_chalk',(u-.055,y,z+1.57),(.018,.515,.418))
    for a in [-1,1]:
        g.box('walnut',(u,y+a*.322,z+1.226),(.073,.049,2.429))
    g.cylinder('five_tube',(u-.179,y-.255,z+.976),(u+.142,y-.255,z+.976),.025,21)
    g.box('five_tube',(u-.117,y-.212,z+.976),(.044,.178,.035))
    for i in [-1,1]:
        g.cylinder('#b85234',(u-.066,y+.174*i,z+1.694),(u-.081,y+.174*i,z+1.694),.009,19)
    g.done('后门 / 课表夹与图钉',where,parent=root,edge=.003)
    g=Mesh()
    U=np.linspace(0,1,24);V1=np.linspace(0,1,42)
    def surface(f):
        arr=[];dy=ROOM_Y-.348
        gust=.023*bell(f-19,5)-.004*bell(f-25.5,3.15)+.008*bell(f-31.,5.5)+.0037*bell(f-41,3.)
        for t in V1:
            row=[]
            for a in U:
                length=.297*(1-t)
                dx=(.006+gust*(.52+a*.91))*(1-t)**2.41+.000476*sin(14*a+.15*f)*(1-t)+.00017*cos(15*a)
                row.append(v(-dx,.42*(.5-a),-length+dx*dx/max(.01,1.19*length)))
            arr.append(row)
        return arr
    g.grid(printed('schedule'),surface(1))
    g.uv=[(a,t) for t in V1 for a in U]
    ob=g.done('春季学期 / 教五 207（虚构）',where,p=(u-.067,y,z+1.721),parent=root)
    ob.shape_key_add(name='固定上缘')
    for f in range(-2,c.frames+5,2):
        k=ob.shape_key_add(name='门缝的风 / '+str(f),from_mix=False)
        k.data.foreach_set('co',np.array(surface(f),dtype=np.float32).ravel())
        for a in [-2,0,2]:channel(k,'value',f+a,float(a==0))
    linear(ob.data.shape_keys)
    md=ob.modifiers.new('厚 0.094 mm','SOLIDIFY');md.thickness=.000094
def lighting(c):
    real=c.number==29
    def l(i,a,b,size,power,colour):
        convert=(lambda p:h.G(*p)) if real else lambda p:V(p)-DESK
        ob=cine.light('漫射 / '+i,'AREA',convert(a),colour,power,size,convert(b))
        ob.visible_glossy=False
    # Soft secondary source on window wall and from opposing corridor
    for i in range(2):
        x=h.WC-i*2.5*h.run
        l('树冠明部',(x,.533,L2+2.054),(x,4.189,L2+1.175),(5.94,2.284),121 if real else 55,'d6e2ff')
    if real:
        l('教室平顶',(BACK+7.217,5.966,L2+3.481),(BACK+7.839,5.899,L2+1.56),(10.572,3.887),78,'ffe6c7')
        l('走廊散射',(BACK+.162,7.733,L2+2.144),(FLAP,8.299,L2+1.523),(1.1,1.56),15,'e5f1ee')
        l('板书',(FRONT-1.323,4.319,L2+2.95),(FRONT,4.144,L2+1.69),(4.1,.84),16,'f0efde')
def timetable_cam(c):
    def path(f,t):
        t=.192*t+.808*smooth(t)
        a=h.G(BACK+.66+.147*t,8.591-.416*t,L2+1.553+.066*t)
        b=h.G(FRONT-.237,3.872-.364*t,L2+1.538+.11*t)
        book=h.G(FLAP-.073,ROOM_Y-.348,L2+1.581)
        front=(book-a).dot((b-a).normalized())
        far=(b-a).length*.801
        u1=smooth((f-18.6)/31.1)
        return a,b,1.0/mix(1./front,1./far,u1)
    unit.roll(c.slug,32,2.63,path,rate=1)


def curtains(where,root,c):
    """Lifted selvedge and phase lag from the open centre sash to the folds."""
    rng=random.Random(77)
    m,n=mats.make('窗幔 / 青灰棉布','969c9d')
    p=n.coord()
    wa=n.noise(p,12,3,.58)
    ht=n.noise(p,727,2,.581)
    col=n.mix('858f8c','cac9b7',n.ramp(wa,.21,.88,.24,.75))
    surf=n.pbr(col,.887,nrm=n.bump(ht,.00011,.43),**{'Sheen Weight':.165})
    n.output(n.blend(surf,n.shader('BsdfTranslucent',Color=col),.257))
    trim=Mesh()
    for j in range(2):
        wc=h.WC-j*2.5*h.run
        rod=h.WW+.407;z=L2+3.424
        trim.box('five_tube',(wc,.572,z),(rod,.057,.052))
        for i in [-1,0,1]:trim.box('five_tube',(wc+i*rod*.464,.45,z+.016),(.077,.353,.034))
        for sign in [1,-1]:
            edge=wc+sign*rod/2
            w0=rng.uniform(.79,1.21)
            if j==0 and sign==-1:w0=1.261
            a0=rng.random()*3.;lng=3.194+rng.random()*.06;amplitude=rng.uniform(.065,.104)
            for r in range(11):
                q=edge-sign*w0*r/10
                trim.tube('five_tube',[(q,.569,z),(q,.565,z-.038),(q,.554,z-.073)],.008,5)
            def surface(f):
                f+=96*(c.number==34);arg=f-4.25*j-2.7*sign
                arr=[]
                for k in range(30):
                    t=k/29;line=[]
                    for i in range(70):
                        u=i/69
                        phase=u*9*pi+a0
                        blow=(.128+.22*bell(arg-16-t*13,14)+.147*bell(arg-45-t*9,9)+.11*bell(arg-74-t*10,13)
                             +.036*sin(arg*.107-t*2.63+u*.388))
                        b=(.55+.45*u)*blow*t**1.45
                        x=edge-sign*(u*w0+.107*t*u+.046*t*sin(1.57*t+.073*arg+phase*.186))
                        x+=sign*.038*t*sin(phase*.71-t-.365)
                        y=.565+amplitude*sin(phase+.19*t*sin(5.136*u-t*1.76))*(.34+1.17*t)+b+.035*t*cos(7.03*u+f*.092)
                        # Hem stops short of the first row. The window itself is open.
                        y-=smooth((t-.445)/.253)*max(0,y-.682)
                        y=max(y,.46,max(.554-.57*max(0,abs(x-p)-.254) for p in (BACK+.238,BACK+7.59,FRONT-.217)))
                        x=clamp(x,BACK+.028,FRONT-.025)
                        line.append(v(x,y,z-.048-lng*t+.174*b*b+.011*t*sin(.922*phase)))
                    arr.append(line)
                return arr
            d=Mesh();d.grid(m,surface(1),flip=sign==-1);ob=d.done('帘 / '+str(j+1)+('左' if sign==1 else '右'),where,parent=root)
            ob.shape_key_add(name='悬挂')
            for f in range(-4,c.frames+8,4):
                k=ob.shape_key_add(name='风动 / '+str(f),from_mix=False)
                k.data.foreach_set('co',np.array(surface(f),dtype=np.float32).ravel())
                for a in [-4,0,4]:channel(k,'value',f+a,float(a==0))
            linear(ob.data.shape_keys)
    trim.done('窗帘导轨',where,parent=root)
def props(where,root):
    rng=random.Random(339)
    g=Mesh()
    for k,(j,y) in enumerate([(1,3.881),(4,4.98),(7,7.457),(5,1.616),(8,1.122),(9,4.381)]):
        x=DESK.x+.969*(1-j)
        z=L2+.745
        for a in range(rng.choice([1,2,2,3])):
            an=rng.uniform(-.16,.16)
            p=v(x+rng.uniform(-.024,.024),y+rng.uniform(-.013,.012),z)
            b,t,u=.24,.171,rng.uniform(.009,.022)
            g.box('paper',p+Z*(u*.5),(b,t,u),an)
            g.box(rng.choice(['#32493f','#9b5737','#374658','#5c7d78','#c29046','#cfbe95']),p+Z*(u+.0007),(b+.003,t+.007,.0014),an)
            g.box('#e0e0d3',p+rotz(an)@v(.059,.02,u+.00149),(.028,.084,.00029),an)
            z+=u+.0015
        if k in [3,5]:
            p=v(x-.031,y-.218,L2+.745)
            g.lathe(('5d8186' if k==3 else '825438',.362,.31),p,[(.034,0),(.036,.006),(.036,.174),(.034,.181),(.029,.19)],24)
            g.cylinder('five_rim',p+Z*.19,p+Z*.215,.034,24)
    # Edge of a dark schoolbag and its shoulder straps
    for j,y in [(4,4.481),(2,.991),(8,7.463)]:
        x=DESK.x+.969*(1-j)
        p=v(x-.504,y,L2+.465)
        g.box('#3c4950',p+Z*.169,(.138,.303,.335),Q(Y,-.145))
        g.box('ink',p+Z*.163+X*.056,(.075,.262,.181))
        for s in [-1,1]:
            g.tube('ink',[p+v(-.05,s*.11,.085),p+v(-.112,s*.125,.221),p+v(-.121,s*.119,.29),p+v(-.033,s*.093,.327)],.015,7)
        g.tube('#252932',[p+v(-.02,s*.098,.324+.059*abs(cos(s*pi/2))) for s in np.linspace(-1,1,10)],.009,6)
    g.done('课间 / 忘在课桌上的水壶与书',where,parent=root,edge=.0034)
