"""Meiyuan lunchtime choreography. Breakfast and lunch use opposite sides of the same counter."""
from geo import *
from hall import A,AZ,P
import actors,students,kit
from dataclasses import replace
from functools import lru_cache
CROCK=('f5f6ed',.319);MELAMINE=('80b841',.277)
# Local wrist offsets measured on the deformed characters, in metres.
CLEAR=json.loads((ROOT/'assets/meal_clearance.json').read_text('utf8'))
def ricebowl(g,c,dish=0,kind=0):
    r=random.Random(87104+34*kind+dish)
    s=.819 if not dish else .856
    g.lathe(MELAMINE,c,[(.043*s,0),(.052*s,.003),(.077*s,.033),(.078*s,.044),(.074*s,.045)],24)
    g.lathe(CROCK,c,[(.078*s,.042),(.078*s,.047),(.072*s,.049),(.071*s,.043),(.059*s,.02),(.011*s,.009)],24)
    tints=[('fbf5df','ffeeca','fbf8ef'),('923b1e','ad391b','d67832','54812d'),('68893e','7ea434','c1c449','a1b238'),('efc157','fcdf7c','efecb4','d49d31'),('ecdeac','d8c4a2','b97339','c94815')][dish]
    g.ball(('#'+tints[0]),c+Z*.035,(.056,.056,.023),13,7)
    for i in range(33 if dish else 72):
        h=r.random()**.54*.052
        a=r.random()*tau
        p=c+polar(a,h,.066-8.465*h*h)
        col=(r.choice(tints),.453)
        if not dish:g.ball(col,p,(.00673,.00348,.0034),6,4,a)
        elif dish==2:g.ball(col,p,(.0162,.0081,.0071),7,4,a)
        else:g.box(col,p,(.014,.015,.013),Euler((r.random(),r.random(),a)).to_quaternion())
@lru_cache(None)
def tray(j):
    g=Mesh();m=(['db6322','ee7521','e5641d','e06938','d97221'][j%5],.31)
    ring=lambda z,x,y:[v(p.x,-p.z,z) for p in students.rounded(0,0,0,x,0,y,.0231)]
    g.grid(m,[ring(z,x,y) for z,x,y in [(0,.378,.205),(.004,.388,.218),(.019,.414,.248),(.022,.403,.246),(.021,.395,.232),(.006,.377,.213)]],True,True,False,True)
    g.box(m,v(0,0,.0043),(.366,.191,.0066))
    for i,t in enumerate([0,1+j%2,3+j%2]):
        ricebowl(g,v((i-1)*.129,.024*(-1 if i==1 else 1),.008),t,j)
    if j%2:
        g.box(('e9e5d9',.576),v(-.106,-.069,.009),(.122,.058,.002),-.11)
        g.ball(('317124',.564),v(-.084,-.074,.012),(.01,.0023,.002),7,4,.43)
    return g.mesh('三色小碗菜 / 橙色餐盘')
@lru_cache(None)
def pair():
    g=Mesh()
    for s in [-1,1]:g.cylinder(('e1ba82',.48),v(-.0107*s,0,-.087),v(-.0028*s,0,.159),.00371,16,.00221)
    return g.mesh('竹筷')
def pinch(actor,stick):
    # Contact is limited to skin within one chopstick radius of a bamboo shaft.
    ob=next(c for c in actor.ob.children if c.name.rsplit(' / ',1)[-1].split('.')[0] in ('male','female'))
    hand={g.index for g in ob.vertex_groups if g.name.endswith('.R') and g.name.startswith(('palm','finger'))}
    ids=[i.index for i in ob.data.vertices if any(t.group in hand and t.weight>.003 for t in i.groups)]
    pad=ob.vertex_groups.new(name='右手 / 扶筷')
    if not ids:raise RuntimeError('Missing digit groups for '+ob.name)
    pad.add(ids,1.,'REPLACE')
    weight=ob.modifiers.new('持筷 / 接触范围','VERTEX_WEIGHT_PROXIMITY')
    weight.vertex_group=pad.name;weight.target=stick
    weight.proximity_mode='GEOMETRY';weight.proximity_geometry={'FACE'}
    weight.min_dist=.0056;weight.max_dist=.00382;weight.falloff_type='SMOOTH'
    grip=ob.modifiers.new('持筷 / 指腹','SHRINKWRAP')
    grip.target=stick;grip.offset=.000153;grip.vertex_group=pad.name
    grip.wrap_method='NEAREST_SURFACEPOINT';grip.wrap_mode='OUTSIDE'

def eating(where,seat,index,at,angle,tray_center,lod,mood,rng):
    actor=actors.Player(index,where,P(*at),AZ+angle,lod)
    kit.style(actor,False,True)
    put(tray(rng.randrange(10)),'一餐',where,P(*tray_center),AZ+angle)
    delay=rng.uniform(-1.,2.9);speed=rng.uniform(.78,1.18)
    turn=rng.uniform(-.242,.249);tilt=rng.uniform(.298,.634)
    lean=rng.uniform(.764,1.177)
    col,row,side,place=seat
    mode=(col+row*2+(side>0)*2+(place>0))%3
    # The bowl and table are stationary as the student looks across the table.
    tray_local=rotz(-angle)@(v(*tray_center)-at)
    def hand(which,aim,span,tips):
        bone=lambda name:actor.rest[name+which][0]
        palm=actors.align(bone('finger3-1')-bone('palm'),aim,bone('finger2-1')-bone('finger5-1'),span)
        return palm,tips
    def action(f):
        t=(f-1.)/24.*speed+delay
        beat=bell(((t-.36+2.01)%4.02)-2.01,.583)
        if mood==0:beat*=.092
        if mood==2:beat*=.273
        return t,beat
    def observe(f):
        t,a=action(f)
        pan=turn+sin(1.481*t-.175)*.135
        if mood==0:return (pan+.21*sin(1.417*t),.194+.067*cos(2.77*t))
        return (mix(pan,-.091,a),tilt+.142*a+.122*sin(t*2.39))
    def eat(f):
        t,a=action(f)
        def controls(p,q,ch,rot):
            # Different supporting gestures. Use local coordinates on the
            # tray so a tilted chair does not rotate the hands off the dish.
            ripple=.0032*sin(t*3.04+mode)
            elbow=(.272,.711,-.735)
            if mode==0:
                # Relaxed palm resting on the table beside the orange tray.
                sleeve=.006 if seat==(7,2,-1,1) else 0.
                left=tray_local+v(.258,.171,.060+ripple*.25+sleeve)
                v0=v(.005,-1,-.225-sleeve*9.41);up=v(-1,.04,.022)
                digits={1:[v(-.936,-.351,-.072),v(-.117,-.965,-.247),v(.204,-.72,-.255)]}
                for i in range(2,6):
                    spread=(i-3.65)*.087
                    digits[i]=[v(spread,-.931,-.401),v(spread,-.86,-.331),v(spread,-.981,-.108)]
            elif mode==1:
                # Palm on the outside of a small bowl, fingers around its side.
                left=tray_local+v(.236,.169,.071+ripple*.58)
                v0=v(-.13,-1,.023);up=v(-.121,-.01,1)
                digits={1:[v(-.912,-.421,.479),v(-.391,-.917,.177),v(-.26,-.871,-.184)]}
                for i in range(2,6):
                    e=(i-3.5)*.075
                    digits[i]=[v(-.042,-1,-.137-e),v(-.216,-.926,-.161-e),v(-.527,-.82,-.087-e)]
            else:
                # A quieter pause, fingers loosely curled at the near rim.
                left=tray_local+v(.167,.249,.062+.008*cos(t*1.6))
                v0=v(-.357,-.941,.043);up=v(-.586,.223,.637)
                digits={1:[v(-.852,-.301,.437),v(-.454,-.867,.044),v(.024,-.783,-.352)]}
                for i in range(2,6):
                    e=(i-3.5)*.044
                    digits[i]=[v(-.433,-.761,-.257-e),v(-.34,-.126,-.537-e),v(.131,.632,-.344-e)]
                elbow=(.339,.746,-.73)
            dx,dz=CLEAR.get(','.join(map(str,seat)),(.011,.037))
            left+=v(dx,0,dz)
            lead=hand('.L',v0,up,digits)
            right=v(-.247+.017*sin(4.71*t),-.31+.023*cos(t*4.72),.949+.011*sin(t*7.42))
            if mood==0:right+=v(.028,.014,-.004+.018*cos(4.571*t))
            elif mode==1:right+=v(.035,-.005,-.024)
            lip=p+q@v(-.018,-.132,.022)
            right=mix(right,lip+v(-.201,-.024,-.039),a)
            if seat==(4,1,1,-1):right+=v(0,.019,.023)
            fwd=v(.691+.072*a,-.766+.358*a,.023+.227*a)
            cross=v(.441,.16,.911)
            grip={1:[v(.831,-.315,.44),v(.44,-.926,-.246),v(.074,-.701,-.68)]}
            for i in range(2,6):
                k=(i-2)/3.
                grip[i]=[v(.811,-.568,.047-.359*k),v(.826,.26,-.455-.077*k),v(.073,.89,-.545+.579*k)]
            return {'.L':left,'.R':right,'hand.L':lead,'hand.R':hand('.R',fwd,cross,grip),
                'pole.L':elbow,'pole.R':(-.288,.739,-.821),'grip':.571}
        return {'pose':controls,'dining':lean*((.128 if mood==0 else .271)+.055*sin(1.461*t)+.132*a)}
    stick=put(pair(),'手里的竹筷',where)
    def gesture(f,t,h,p,q,sol):
        u,a=action(f)
        p=mix(sol['finger2-3.R'][0],sol['finger1-3.R'][0],.512)+v(.002,.002,.001)
        head,r=sol['head']
        lip=head+r@v(.004,-.135,.017)
        tip=tray_local+v(-.116+.021*sin(u*3.652)+(.112 if mode==1 else 0),.007+.012*cos(u*3.613),.078+.008*sin(7.513*u))
        if mood==0:tip=p+v(.094,-.066,-.083)
        vec=(mix(tip,lip,a)-p).normalized()
        return p,vec.to_track_quat('Z','Y')
    actor.attach('palm.R',stick,v(0,0,0),motion=gesture)

    actor.animate('sit',phase=rng.uniform(-1.,1.),chair=.452,rate=3 if lod==1 else 6,custom=eat,look=observe)
    pinch(actor,stick)
    actor.ob['seated']=list(seat)
    actor.ob['supporting_hand']=mode
    actor.ob['dining_action']=mood
    actor.ob['tray_xyz']=list(P(*tray_center))
    return actor
def porter(where,k,index,x,y,y1,delay,x1=None):
    # Trays follow both palms while the feet advance on the ground.
    p=P(x,y,0);q=P(x1 if x1 is not None else x,y1,0);yaw=atan2((q-p).x,-(q-p).y)
    period=15.154;stride=(q-p).length*period/71
    actor=actors.Player(replace(actors.member(index),fingers=True),where,p-rotz(yaw)@v(0,-(delay-.51)*stride,0),yaw,0 if k==3 else 1)
    kit.style(actor,bool(k%2),True)
    ob=put(tray(k+2),'端托盘',where)
    def carry(f):
        def controls(head,hq,ch,tq):
            c=ch+v(.0,-.305,.096)
            out={'pole.L':(.414,.652,-.828),'pole.R':(-.414,.652,-.828),'grip':.218}
            for sign,side in [(1,'.L'),(-1,'.R')]:
                j=lambda name:actor.rest[name+side][0]
                d=j('finger3-1')-j('palm')
                across=j('finger2-1')-j('finger5-1')
                qc=actors.align(d,v(-sign*.725,-.673,.162),across,v(sign*.671,-.713,.11))
                out[side]=c+v(sign*.179,-.015,-.009)-qc@d
                directions={}
                for i in (2,3,4,5):
                    directions[i]=[v(-sign*xx,yy+(i-3)*.044,zz) for xx,yy,zz in [(.813,-.572,.028),(.738,-.585,-.032),(.783,-.551,-.058)]]
                directions[1]=[v(-sign*d,b,h) for d,b,h in [(-.21,-.818,.482),(.021,-.946,.201),(.393,-.855,-.019)]]
                out['hand'+side]=(qc,directions)
            return out
        return {'pose':controls}
    def attach(f,t,h,p,q,sol):
        c=(sol['digits.L'][0]+sol['digits.R'][0])*.5
        return c+v(0,-.022,.027),Q(X,.003*cos(tau*h))
    actor.attach('chest',ob,motion=attach)
    actor.animate('walk',period=period,phase=delay,stride=stride,look=lambda f:(.146*sin(.064*f+k)-(.121 if k==3 else 0),.186+.163*sin(f*.07)),custom=carry,rate=1)
    ob['tray']=k;actor.ob['porter']=k
@lru_cache(None)
def variant(key,q):
    a=actors.member(key)
    if q==0:return a
    r=random.Random(q*10628+key)
    colour=r.choice(['86362a','c9933e','cbc9bc','285156','597997','938d72','55352d','efeada','dfcfb1','454247','30444d','778897','dbc39c','96a388','7d8f61','d47744'])
    return replace(a,jacket=colour,style=r.uniform(.728,.987),stature=a.stature+r.uniform(-.039,.034),width=a.width*r.uniform(.962,1.043),glasses=not a.glasses if q==1 else a.glasses,
        name=a.name+' · '+str(q),tint=r.choice(['352623','291913','181111','231816','120e0d']),bias=(r.uniform(.037,.197),r.uniform(.028,.136),r.uniform(.063,.156)))
def crowd(where,seats):
    from canteen import FIRST,SPACE
    rng=random.Random(97329)
    r=layer('演员 / 聚餐与闲谈',where)
    stat=0;stamp=[];used={}
    # Stagger the nearest clusters to leave a clear view of the aisle.
    for (n,row,a,b),(p,s) in seats.items():
        if n<2 or n>12:continue
        if n>8+row*1.48 or n>6 and row==0:continue
        if row==0 and n in [6]:continue
        if n==2 and row<2:continue
        if (n,row,a,b) in [(4,0,-1,-1),(4,0,1,-1),(3,0,1,1),(4,0,1,1)]:continue
        if rng.random()<(.136 if row<=2 else .257):continue
        key=rng.randrange(16)
        for _ in range(42):
            if all((p-p1).length>4.231 or key!=k for k,p1 in stamp):break
            key=rng.randrange(16)
        if n==4 and row in [0,1]:
            key=(3 if a<0 else 6) if row==0 else ({(1,-1):1,(1,1):0,(-1,-1):12,(-1,1):11}[a,b])
        if n==5 and row==0 and a>0:key=5 if b>0 else 4
        stamp.append((key,p))
        used[key]=used.get(key,-1)+1
        key=variant(key,used[key]%3)
        if row==0 and n==5 and a>0:key=replace(key,jacket='415753' if b>0 else 'a14328',style=.973,glasses=False,name=key.name+' · 桌边')
        lod=1 if (p-v(28.,1.83,0)).length<8.6 else 2
        c=v(FIRST+n*SPACE,.0,.747)
        c.x+=a*.149;c.y=p.y+b*.011
        if abs(s-(-pi*.5 if a>0 else pi*.5))>.04:s=mix(s,-pi*.5 if a>0 else pi*.5,.27)
        mood=rng.randrange(3)
        if row==0:mood={(1,1):1,(1,-1):0,(-1,-1):2,(-1,1):1}[a,b]
        f=eating(r,(n,row,a,b),key,p,s,c,lod,mood,rng)
        stat+=1
    # Open cross-aisle. Tables at 6 and 12 are suppressed by the floor plan.
    x=FIRST+6*SPACE
    for k,(index,y,y1,d,offset) in enumerate([(10,6.994,9.693,.449,-.337),(13,11.626,8.719,.263,.583)]):
        porter(r,k,index,x+offset,y,y1,d)
    porter(r,3,replace(actors.member(2),jacket='dcb87e',pack='445151',name='寻桌'),33.085,6.381,6.315,.61,x1=30.113)
    for j,(index,x,y,x1,accessory) in enumerate([(11,36.34,12.127,33.134,'phone'),(15,28.26,12.151,31.994,''),(10,21.047,12.05,24.896,'')]):
        students.passing(r,index,P(x,y),P(x1,y),period=13.97,lod=2,phase=.51+j*.761,gesture=accessory,rate=2)
    print('LUNCH: occupied',stat,flush=True)
    settle()


def settle():
    """Seat the tray on two deformed palms. First sample the original action, then bake the offsets."""
    s=bpy.context.scene;deps=bpy.context.evaluated_depsgraph_get()
    chairs=[o for o in s.objects if o.type=='ARMATURE' and 'porter' in o]
    pairs=[(rig,next(c for c in rig.children if 'tray' in c),next(c for c in rig.children if c.name.rsplit(' / ',1)[-1].split('.')[0] in ('male','female'))) for rig in chairs]
    positions=[]
    for f in range(-1,s.frame_end+3):
        s.frame_set(f)
        for rig,t,b in pairs:
            e=b.evaluated_get(deps)
            co=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',co.ravel())
            M=np.array(t.matrix_world.inverted()@e.matrix_world)
            p=co@M[:3,:3].T+M[:3,3]
            x,y,z=p.T
            delta=np.maximum(.0,np.maximum(np.abs(x)-.189,np.abs(y)-.1025))
            h=np.minimum(.019,delta*1.009)
            ok=(abs(y)<.115)&(abs(x)<.2045)&(abs(z)<.097)&(delta<.0151)
            values=[]
            for side in [-1,1]:
                gate=ok&(x*side>.103)
                values.append(float((z-h)[gate].max()) if np.any(gate) else -.019)
            angle=clamp((values[0]-values[1])/.353,-.068,.068)
            dy=max(values[0]-.143*angle,values[1]+.143*angle)+.00023
            positions.append((t,f,t.location.copy()+t.rotation_quaternion@v(0,0,dy+.00008),t.rotation_quaternion@Q(Y,angle)))
    for t,f,p,q in positions:
        channel(t,'location',f,p)
        channel(t,'rotation_quaternion',f,q)
    for _,t,_ in pairs:linear(t)
    s.frame_set(1)
