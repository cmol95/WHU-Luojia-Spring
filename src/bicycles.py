"""Road bicycles. All parts use a common wheel, crank and chain clock, measured in metres."""
from geo import *
from functools import lru_cache
from dataclasses import replace
import actors,kit,weather,mats,students,avenue,cine
from unit import roll,track
R=.332
REAR=.292
FRONT=-.762
BB=-.154
BZH=.288
CR=.166
WIDTH=.116
SEAT=.856
REARTEETH=18
RINGTEETH=41
GEAR=RINGTEETH/REARTEETH
SPEED=3.501
PHASE=.217
LENGTH=tau*R*GEAR
PEDAL_COUNT=24*LENGTH/SPEED
TYRE='#222429'
RUBBER='#312d2c'
EDGING='#bfab83'
SHIFT='#47372f'
RIM=(''+'#b8b6ae',.274)
@lru_cache(maxsize=24)
def enamel(col):
    return mats.plain('烤漆 · '+col,col,.282,.325,**{'Coat Weight':.639,'Coat Roughness':.138})
@lru_cache(maxsize=7)
def tyre():
    m,n=mats.make('车轮 / 湿胶','1b1d1c')
    src=n.coord()
    g=n.noise(src,526,2.4,.686,.231)
    small=n.noise(src,39,3,.559,.26)
    c=n.mix('141618','383635',n.ramp(small,.211,.737))
    n.output(n.pbr(c,n.ramp(g,.15,.8,.216,.554),0,n.bump(g,.000328,.337),**{'Coat Weight':.263}))
    return m
def radial(a,r,x=0):return v(x,cos(a)*r,sin(a)*r)
def gear(g,n,off,lod):
    radius=.0127*n/tau
    P=lambda a,d:off+radial(a,d)
    g.ring('steel',off,X,radius-.003,.0049,64 if lod<2 else 26,6)
    g.ring('iron',off,X,radius-.010,.0031,54 if lod<2 else 20,5)
    for j in range(5):
        phi=tau*j/5
        g.beam('iron',P(phi,.0078),P(phi+.27,radius-.004),.007,.0116)
        g.ball('steel',P(phi+.208,radius-.0081),.00443,8,5)
    if lod<=1:
        for j in range(n):
            phi=tau*j/n
            g.box('iron',P(phi,radius+.0004),(.00386,.00651,.0097),Q(X,phi+pi/2))
@lru_cache(maxsize=12)
def wheel(rear=False,lod=1):
    g=Mesh();n=[128,80,48,24][lod]
    g.ring(tyre(),v(),X,.312,.02,n,14 if lod<=1 else 9)
    # Machined brake faces, rim tape, a gum sidewall and raised rain tread.
    g.ring('steel',v(),X,.289,.0108,n,8)
    g.ring('#35393b',v(),X,.278,.0047,n,6)
    if lod<=1:
        for side in [-1,1]:
            g.ring(EDGING,X*side*.0179,X,.307,.0026,n,5)
            g.ring('#464444',X*side*.0181,X,.319,.00131,n,4)
            g.ring('#f2e5c3',X*side*.0182,X,.303,.00098,n,4)
        if lod==0:
            for i in range(156):
                a=tau*i/156
                for sign in [-1,1]:
                    path=[radial(a+.018*t,.3313-.0064*t*t,sign*(.0017+.0134*t)) for t in np.linspace(0,1,4)]
                    g.tube(tyre(),path,.00132,5,caps=True)
                    if i%2==0:g.cylinder(TYRE,radial(a,.326,sign*.014),radial(a+.008,.319,sign*.0185),.00122,5)
    g.cylinder('iron',-.071*X,.071*X,.0076,12)
    g.cylinder('steel',-.042*X,.042*X,.0178,18)
    for s in [-1,1]:
        g.cylinder('steel',s*X*.027,s*X*.032,.0274,15)
        g.cylinder('iron',s*X*.054,s*X*.073,.01166,6)
        g.cylinder('steel',s*X*.068,s*X*.078,.0076,7)
    # Tangential three-cross lacing, alternating between the flanges.
    count=36 if lod<3 else 16
    for j in range(count):
        a=tau*j/count
        b=a+(1 if j%4<2 else -1)*tau*6/count
        sg=1 if j%2 else -1
        p=radial(b,.024,.0301*sg)
        q=radial(a,.284,.0042*sg)
        g.cylinder('steel',p,q,.00093 if lod<=1 else .00122,5 if lod==0 else 3)
        if lod<=1:g.cylinder('iron',mix(p,q,.939),q,.00194,6)
    g.cylinder('steel',radial(.092,.279),radial(.092,.247),.00261,7)
    g.cylinder(RUBBER,radial(.092,.248),radial(.092,.242),.00352,7)
    for angle in (-1.36,1.36+pi/5):
        g.box('iron',radial(angle,.197),(.009,.032,.069),Q(X,angle))
        for side in [-1,1]:
            g.box('#dba04b',radial(angle,.197,side*.0047),(.002,.026,.064),Q(X,angle))
            if lod<=1:
                for j in range(8):
                    g.box('#f2c76e',radial(angle,.197,side*.0055)+radial(angle+pi/2,.00735*(j-3.5)),(.001,.0229,.0012),Q(X,angle))
    if rear:gear(g,REARTEETH,-.049*X,lod)
    return g.mesh('后轮 / 18 齿飞轮' if rear else '前轮 / 交织辐条')
def guard(g,m,p,left,right,lod):
    rows=[];ps=[]
    for a in np.linspace(left,right,60 if lod<2 else 20):
        rows.append([p+radial(a,R+.016-.012*(1-cos(t)),.026*sin(t)) for t in np.linspace(-1.71,1.71,11)])
        ps.append(p+radial(a,R+.0164))
    g.grid(m,rows,False,True,True)
    for j in (0,-1):g.tube('steel',[row[j] for row in rows],.0028,6)
    g.tube(m,ps,.00267,5)
    for a in (left+.199,right-.257):
        for sign in [-1,1]:
            end=p+radial(a,R+.006,.027*sign)
            g.cylinder('steel',p+X*sign*.054,end,.00245,7)
            g.ball('steel',end,.0045,7,4)
def saddle(g,height=SEAT):
    # Raised rear corners, shallow central channel, rounded nose and rail springs.
    pts=[]
    for t in np.linspace(0,1,33):
        width=.021+.063*exp(-((t-.784)/.242)**2)
        width*=sqrt(max(.0,1-abs(2*t-1)**12))+.031
        row=[]
        for a in np.linspace(0,tau,24,endpoint=False):
            z=height-.021+.026*kit.spow(sin(a),.438)+.014*max(0,t-.62)**1.5+.012*(1.-t)**7
            if sin(a)>0:z-=.0084*exp(-((cos(a))/.242)**2)
            row.append(v(width*kit.spow(cos(a),.696),-.176+.276*t,z))
        pts.append(row)
    g.grid('#392c24',pts,True,True,False,caps=True)
    for sign in [-1,1]:
        g.tube(EDGING,[row[0 if sign==1 else 12] for row in pts],.00187,5)
        q=[v(sign*.014,-.105,height-.041),v(sign*.021,-.047,height-.074),v(sign*.028,.031,height-.079),v(sign*.038,.055,height-.04)]
        g.tube('iron',curve(q,3),.0041,6)
    g.cylinder('iron',v(-.036,-.025,height-.074),v(.036,-.025,height-.074),.014,10)
def bar(g,lod,m):
    start=v(0,-.529,.939)
    for sg in (-1,1):
        elbow=v(sg*.163,-.593,.985)
        points=curve([start,v(sg*.096,-.538,.956),v(sg*.129,-.594,.985),elbow,v(sg*.241,-.548,.998),v(sg*.319,-.521,.997)],5)
        g.tube('steel',points,.0119,12)
        d=v(sg,.349,.003).normalized()
        a=v(sg*.258,-.543,.998)
        g.cylinder(SHIFT,a-d*.067,a+d*.065,.01843,17,.01731)
        for j in range(13 if lod<2 else 2):
            g.ring('iron' if j==0 or j==12 else '#654939',a+d*((j/(12 if lod<2 else 1)-.5)*.118),d,.0182,.00086,12,4)
        g.ball('iron',a+d*.065,.0168,12,6)
        g.cylinder('iron',elbow,elbow+d*.044,.0193,10)
        g.tube('iron',curve([elbow,elbow+v(0,-.037,-.018),elbow+v(sg*.034,-.051,-.037),elbow+v(sg*.109,-.011,-.039)],5),.00458,7)
        g.ball('iron',elbow+v(sg*.109,-.011,-.039),.0073,7,4)
        cord=curve([elbow,elbow+v(-sg*.096,-.113,-.011),v(-sg*.077,-.733,.857),v(-sg*.067,-.674,.719),v(-sg*.021,-.587,.699)],6)
        g.tube('iron',cord,.00292,6)
        if sg==-1:
            c=elbow+v(.002,.013,.041)
            g.cylinder('iron',elbow,c,.0093,10)
            g.ball('brass',c,(.0312,.0312,.024),22,10)
            g.ring('iron',c-Z*.008,Z,.0295,.0026,21,5)
            g.cylinder('iron',c,c+v(-.034,.046,.006),.0034,8)
            g.box(RUBBER,c+v(-.034,.046,.006),(.014,.027,.016),-.56)
            g.ball('steel',c+Z*.024,.0042,8,5)


BASKET=v(0,-.837,.728)
def front_basket(g,lod):
    def at(a,u):
        x=kit.spow(cos(a),.421)*(.156+.041*u)
        y=kit.spow(sin(a),.414)*(.109+.024*u)-.013*u
        return BASKET+v(x,y,.211*u)
    for t in (0.,.051,.426,.816,.968,1.):
        if t not in (0.,.426,1.) and lod>=2:continue
        g.tube('iron',[at(a,t) for a in np.linspace(0,tau,64 if lod>1 else 107)],.0049 if t==1 else .00206,7)
    for i in range(56 if lod<=1 else 28):
        a=(i+.5)*tau/(56 if lod<=1 else 28)
        x0=at(a,0);x1=at(a,1.)
        g.cylinder('iron',x0,x1,.00136 if lod<=1 else .00197,5)
        if lod<=1:g.cylinder('iron',x0,at(a+.104,1),.00076,4)
    for x in np.linspace(-.147,.147,23 if lod<2 else 11):
        g.cylinder('iron',BASKET+v(x,-.106),BASKET+v(x,.106),.00185,5)
    g.box('iron',BASKET+v(.0,.0,.0016),(.26,.188,.0021))
    for sign in (-1,1):
        a=v(sign*.064,FRONT,R)
        g.tube('iron',curve([a,v(sign*.047,FRONT-.099,.596),BASKET+v(sign*.064,-.053,-.006),BASKET+v(sign*.101,-.027,-.003)],3),.00437,7)
        g.beam('iron',BASKET+v(sign*.065,.113,.124),v(0,-.583,.803),.008,.015)
    g.box('iron',(0,-.984,.85),(.121,.006,.037))
    g.box('#9c7344',(0,-.989,.85),(.114,.004,.031))
    for xx in (-.047,.047):g.ball('steel',(xx,-.993,.85),.0036,8,4)
    for j,w in enumerate((.056,.033)):
        g.box(EDGING,(0,-.993,.854-.007*j),(w,.0016,.00178))
def rack(g,lod=1):
    for x in [-.059,-.025,.025,.059]:
        g.cylinder('iron',(x,.072,.726),(x,.496,.726),.0051,7)
    for y in np.linspace(.075,.491,6):
        g.cylinder('iron',(-.062,y,.726),(.062,y,.726),.0051,7)
    for sign in [-1,1]:
        b=v(.062*sign,REAR,R)
        for y in (.169,.451):g.cylinder('iron',b,(sign*.058,y,.722),.00546,7)
        g.tube('iron',[v(0.,-.036,.697),v(sign*.061,.034,.719),v(sign*.061,.102,.726)],.0054,6)
    g.box(RUBBER,(0,.491,.698),(.091,.035,.051))
    g.box('#ba3024',(0,.514,.7),(.074,.018,.034))
    g.box('#e86e41',(0,.524,.703),(.061,.005,.006))
@lru_cache(maxsize=20)
def frame(col,lod,basket=True,rack_=True,height=SEAT):
    m=enamel(col);g=Mesh();n=16 if lod<=1 else 9
    a=v(0,BB,BZH);b=v(0,-.041,.688);h=v(0,-.622,.675);top=v(0,-.557,.86)
    g.cylinder(m,a-X*.043,a+X*.043,.036,20)
    g.cylinder(m,a,b,.021,n,.0173)
    g.cylinder('steel',b,v(0,-.015,height-.074),.0131,n)
    g.cylinder('iron',b-Z*.021,b+Z*.011,.0195,n)
    g.cylinder(m,h,top,.022,n)
    for l,k,r in [(-.017,.012,.0248),(.141,.18,.0238),(.195,.256,.0151)]:
        d=(top-h).normalized()
        g.cylinder('steel',h+d*l,h+d*k,r,n)
    g.cylinder('steel',top,v(0,-.528,.94),.015,n)
    g.ball('iron',(0,-.529,.94),.018,12,7)
    # A low step-through twin downtube.
    path=curve([a,v(0,-.263,.332),v(0,-.393,.39),v(0,-.492,.502),h+v(0,.022,.055)],6)
    g.tube(m,path,.0274,n)
    for j in [3,5,16,17]:
        g.cylinder('#e4cf9e' if j!=16 else '#866248',path[j],path[j+1],.02786,n)
    path=curve([mix(a,b,.429),v(0,-.281,.497),v(0,-.441,.623),top-Z*.057],5)
    g.tube(m,path,.0142,n)
    for s in (-1,1):
        g.cylinder(m,v(s*.056,REAR,R),v(s*.031,BB,BZH),.0115,n,.0154)
        g.cylinder(m,v(s*.051,REAR,R),b+v(s*.009,0,-.037),.0086,n,.0123)
        g.tube(m,curve([h,v(s*.046,-.647,.644),v(s*.047,-.716,.421),v(s*.044,FRONT,R)],7),[mix(.0171,.0083,j/21) for j in range(22)],n)
        for y in [REAR,FRONT]:
            a1=v(s*.052,y,R)
            g.ball(m,a1,(.0087,.021,.024),10,6)
            g.cylinder('iron',a1+X*s*.007,a1+X*s*.022,.0115,6)
        g.tube('iron',curve([h+v(.006*s,-.026,.014),v(.037*s,-.67,.632),v(.032*s,-.688,.588)],5),.005,6)
        g.box('iron',(s*.02,-.68,.604),(.029,.025,.039))
    guard(g,m,v(0,REAR,R),.131,2.88,lod)
    guard(g,m,v(0,FRONT,R),.646,2.435,lod)
    if rack_:rack(g,lod)
    if basket:front_basket(g,lod)
    else:
        g.cylinder('steel',(0,-.611,.759),(0,-.667,.762),.031,16)
        g.ball('#e3ddc9',(0,-.667,.762),(.029,.014,.029),16,9)
    saddle(g,height)
    bar(g,lod,m)
    return g.mesh('通学车 / '+col+' · '+str(lod))
@lru_cache(maxsize=8)
def crank(lod):
    g=Mesh()
    gear(g,RINGTEETH,-.049*X,lod)
    g.cylinder('iron',-.072*X,.072*X,.0116,12)
    for sign in [-1,1]:
        p=v(.071*sign)
        g.cylinder('steel',p,p+Y*sign*CR,.0138,10,.0093)
        g.ball('iron',p,.0142,12,7)
        g.cylinder('iron',p+Y*sign*CR,p+v(.073*sign,CR*sign),.00577,9)
        g.cylinder('steel',p,p+X*(sign*.015),.0082,6)
    return g.mesh('脚踏 · 曲柄')
@lru_cache(maxsize=6)
def tread(lod):
    g=Mesh()
    g.box(RUBBER,(0.,0.,-.002),(.088,.072,.017))
    for sign in [-1,1]:
        g.box('iron',(0,.036*sign,.0),(.086,.008,.022))
        g.box('#d98628',(0,.04*sign,.0),(.072,.003,.013))
    g.cylinder('steel',-X*.045,X*.045,.00643,10)
    for x in np.linspace(-.036,.036,7):
        g.box('#25221e',(x,0,.009),(.0046,.067,.005))
    return g.mesh('防滑踏板')
class Chain:
    def __init__(self):
        # External tangents between pitch circles. Hold a constant arc length per tooth.
        a=v(-.049,BB,BZH);b=v(-.049,REAR,R)
        r=.0127*RINGTEETH/tau;s=.0127*REARTEETH/tau
        end=(b-a);angle=atan2(end.z,end.y)
        d=acos((r-s)/end.length)
        arc1=2*(pi-d)*r
        arc2=2*d*s
        line=sqrt(end.length_squared-(r-s)**2)
        self.cuts=(line,arc1,arc2,d,angle,r,s,a,b)
        self.length=line*2+arc1+arc2
    def coord(self,t):
        t=t%self.length
        line,arc1,arc2,d,angle,r,s,a,b=self.cuts
        if t<arc1:return a+radial(angle+d+t/r,r)
        t-=arc1
        if t<line:return mix(a+radial(angle-d,r),b+radial(angle-d,s),t/line)
        t-=line
        if t<arc2:return b+radial(angle-d+t/s,s)
        return mix(b+radial(angle+d,s),a+radial(angle+d,r),(t-arc2)/line)
    def build(self,where,parent,turn,lod):
        g=Mesh()
        n=round(self.length/.0127);pitch=self.length/n
        for k in [-1,1]:g.tube('iron',[self.coord(t)+X*.00216*k for t in np.linspace(0,self.length,n+1)],.0019,5)
        g.done('链条 · 轻响',where,parent=parent)
        if lod>=2:return
        piece=Mesh();piece.cylinder('steel',-X*.0041,X*.0041,.0034,8)
        for s in (-1,1):piece.box('#544f48',(s*.00343,.00635,0),(.0012,.01274,.0056))
        data=piece.mesh('链节')
        schedule=range(-2,bpy.context.scene.frame_end+4) if turn else (1,)
        for j in range(n):
            obj=put(data,'链销',where,parent=parent)
            prev=None
            for f in schedule:
                t=j*pitch+(turn(f)*RINGTEETH*.0127 if turn else 0.)
                here=self.coord(t)
                vec=self.coord(t+pitch)-here
                phi=atan2(vec.z,vec.y)
                if prev is not None:phi+=round((prev-phi)/tau)*tau
                prev=phi
                if turn:
                    channel(obj,'location',f,here);channel(obj,'rotation_euler',f,(phi,0.,0.))
                else:obj.location=here;obj.rotation_euler=(phi,0,0)
            if turn:linear(obj)


def pedal(phase,s):
    angle=tau*phase+(pi if s<0 else 0.)
    p=v(WIDTH*s,BB+CR*cos(angle),BZH+CR*sin(angle))
    pitch=.117+.126*cos(angle-.34)
    return p,Q(X,pitch)
def bike(where,origin=v(),orientation=0,turn=None,col='2d7476',lod=1,basket=True,rack_=True,height=SEAT,phase=.159):
    root=empty('骑行 / 通学车',where,origin,orientation)
    put(frame(col,lod,basket,rack_,height),'车架',where,parent=root)
    axes=[]
    for rear,y in [(False,FRONT),(True,REAR)]:
        axes.append(put(wheel(rear,lod),'飞轮 / 后轮' if rear else '转向 / 前轮',where,(0.,y,R),parent=root))
    gearshaft=put(crank(lod),'传动轴',where,(0,BB,BZH),parent=root)
    pedals={sg:put(tread(lod),'脚踏',where,parent=root) for sg in (1,-1)}
    frames=bpy.context.scene.frame_end
    for f in range(-4,frames+6) if turn else (1,):
        u=turn(f) if turn else phase
        for i,ax in enumerate(axes):
            r=(tau*u*GEAR+i*.59,0,0)
            if turn:channel(ax,'rotation_euler',f,r)
            else:ax.rotation_euler=r
        r=(tau*u,0.,0.)
        if turn:channel(gearshaft,'rotation_euler',f,r)
        else:gearshaft.rotation_euler=r
        for sg,x in pedals.items():
            p,q=pedal(u,sg)
            x.rotation_mode='QUATERNION'
            if turn:channel(x,'location',f,p);channel(x,'rotation_quaternion',f,q)
            else:x.location=p;x.rotation_quaternion=q
    for ob in axes+[gearshaft]+list(pedals.values()):linear(ob)
    Chain().build(where,root,turn,lod)
    return root
def parked(where,p,orientation=0,col='455b61',lod=2,phase=.159,basket=True,rack_=True):
    # A deployed stand and a slight lean towards the side of the road.
    q=rotz(orientation)@Q(Y,.0945)
    root=bike(where,p,q,None,col,lod,basket,rack_,SEAT,phase)
    g=Mesh()
    u=v(.043,-.061,.269);b=v(.172,.028,.0236)
    g.cylinder('iron',u,b,.0076,7);g.box(RUBBER,b,(.018,.037,.0147))
    g.done('边撑',where,parent=root)
    return root
def soleoffset(a,sd):
    raw,neutral=a.soles[sd]
    points=raw@np.array(Q(X,-neutral).to_matrix()).T
    # Pedal directly under the ball of the foot.
    x=np.mean(points[:,0])
    y=-.096
    sel=(np.abs(points[:,1]-y)<.0365)&(np.abs(points[:,0]-x)<.043)
    return v(x,y,points[sel,2].min() if sel.any() else points[:,2].min())
def rider(where,root,turn,first):
    c=replace(actors.CAST[1],name='松',pack='6f613d',jacket='425c6f',bottom='33383c',fingers=True)
    a=actors.Player(c,where,v(),0,0)
    a.ob.parent=root
    kit.style(a)
    sole={sd:soleoffset(a,sd) for sd in ['.L','.R']}
    def pose(f):
        u=turn(f)
        d={'feet':{},'grip':1.05}
        for sign,sd in [(1,'.L'),(-1,'.R')]:
            at,q=pedal(u,sign)
            d['feet'][sd]=(at+q@(Z*.01153-sole[sd]),q)
            rest=a.rest
            j=lambda k:rest[k+sd][0]
            kn=j('finger3-1')-j('palm')
            pole=j('finger2-1')-j('finger5-1')
            p=v(sign*.255,-.543,.998)
            tangent=v(-sign,-.349,0).normalized()
            vec=v(sign*.016,-1,-.241)
            qc=actors.align(kn,vec,pole,tangent)
            wrist=p+v(0.,-.0134,.0312)-qc@kn
            d[sd]=wrist
            fingers={}
            for k in range(2,6):
                lift=(3.3-k)*.037
                fingers[k]=[v(.021*sign,-.69+lift,-.743),v(.018*sign,.373,-1.006),v(-sign*.024,.872,-.156)]
            ring=bell(first+f-21.34,2.65) if sign<0 else 0.
            fingers[1]=[v(-.893*sign,.118,-.567),v(.078,-.257-.1*ring,-.857),v(sign*.37,-.784,-.215)]
            d['hand'+sd]=(qc,fingers)
        return d
    a.animate('cycle',period=PEDAL_COUNT,phase=turn(1),chair=SEAT,custom=pose,rate=1,look=lambda f:(-.061+.109*sin((f+first)/20.),.029))
    # Foot and hand contact diagnostics before keying the world translation.
    for sign,sd in [(1,'.L'),(-1,'.R')]:
        err=[];werr=[]
        for f in range(1,bpy.context.scene.frame_end+1):
            stance=a.history[f]
            pf,qf=stance['foot'+sd];at,q=pedal(turn(f),sign)
            err.append((pf+qf@sole[sd]-at-q@(Z*.01153)).length)
            werr.append((stance['palm'+sd][0]-pose(f)[sd]).length)
        print('骑行 / 接触残差 mm',sd,'踏板',round(max(err)*1000,3),'把手',round(max(werr)*1000,3))
    return a
def street(f):
    x=-17.938+(f-1)*SPEED/24.
    return avenue.street(x,-.612+.16*sin(f*.017))
def road_pose(f):
    # Two contact patches on the triangulated pavement. Keep the smooth
    # camera spline separate from the bike crossing the short grade transition.
    d=street(f+3.)-street(f-3.);p=street(f)
    yaw=atan2(d.x,-d.y)
    def height(y):return avenue.paving(p.x-y*sin(yaw),0)-.00019
    zf=height(FRONT);zr=height(REAR)
    pitch=asin(clamp((zr-zf)/(REAR-FRONT),-.999,.999))
    p.z=zf-FRONT*sin(pitch)
    return p,rotz(yaw)@Q(X,pitch)@Q(Y,.0184*sin(tau*(f/PEDAL_COUNT+.3)))
def orientation(f):return road_pose(f)[1]
def advance(where,c):
    first=84 if c.number==10 else 0
    turn=lambda f:PHASE+(first+f-1.)/PEDAL_COUNT
    root=bike(where,turn=turn,lod=0,col='267576')
    rider(where,root,turn,first)
    root.rotation_mode='QUATERNION'
    for f in range(-4,c.frames+6):
        p,rot=road_pose(f+first)
        channel(root,'location',f,p)
        channel(root,'rotation_quaternion',f,rot)
    linear(root)
    books=students.bookmesh('813d32',w=.163,h=.219,layers=2)
    item=put(books,'车筐里 / 旧书',where,BASKET+Z*.02624,Q(Z,1.619)@Q(X,pi/2),parent=root)
    for j in range(4):
        put(weather.loose(j+2,0),'粘在书上的花瓣',where,BASKET+v(.082*sin(j*4.),.046*cos(j*1.274),.04926),rotz(j*1.273),parent=root)
    # A blossom catches the inside of the basket as it passes.
    petal=put(weather.loose(8,0),'相遇 / 落到车篮',where,scale=1.103)
    contact=57
    def to_world(f,a):
        p,q=road_pose(f)
        return p+q@a
    landing=BASKET+v(-.14,-.132,.21623)
    target=to_world(contact,landing)
    for f in range(-4,c.frames+5):
        u=f+first;time=(u-contact)/24.
        free=target+v(.326*time+.05*sin(time*8.1),.186*time,-.596*time+.027*sin(time*13.17)**2)
        pt=free if u<contact else to_world(u,landing)
        channel(petal,'location',f,pt)
        caught=orientation(u)@Q(Y,.45)@rotz(.04)
        flight=Q(Y,-.711*sin(time*9.71))@Q(X,1.836*sin(time*6.68))@rotz(.487-2.18*time)
        r=flight.slerp(caught,smooth(1.+time*6.)) if u<contact else caught
        petal.rotation_mode='QUATERNION'
        channel(petal,'rotation_quaternion',f,r)
    linear(petal)
    return root


def wake(where,c):
    # Rubber contact, pressure gust, tumble and settlement. The wake follows
    # the rear hub, so the gust cannot move the flowers before the tyre arrives.
    r=random.Random(501)
    litter=[]
    for j in range(1084):
        f=r.uniform(-12,81)
        ctr=street(f+84)
        p=ctr+v(-REAR,r.choice([-1,1])*r.uniform(.054,1.548))
        p.z=avenue.paving(*p.xy)-.00049+r.uniform(0,.00017)
        litter.append(p)
    weather.deposit(where,1944,litter,0)
    hero={}
    for j in range(60):
        on=r.uniform(-3,46)
        y=r.uniform(-.237,.144)
        ct=street(84+on)
        base=ct+v(-REAR,y,0)
        base.z=avenue.road_z(base.x)+.00141
        power=1-clamp(abs(y)*2.93)
        span=r.uniform(.5,1.154)*power+.088
        zmax=r.uniform(.079,.381)*power
        end=v(r.uniform(.25,.87),r.uniform(-.646,.27))*span
        size=r.uniform(.779,1.176)
        if j>=53:
            k=j-53
            on=32.04+k*.966
            base=street(84+on)+v(-REAR,-.052+.018*k)
            base.z=avenue.road_z(base.x)+.00174
            zmax=[.153,.263,.229,.317,.176,.209,.292][k]
            end=v(.671-.058*k,-.287+.053*k)
            span=[.921,1.216,1.032,1.354,1.219,.903,1.346][k]
            size=r.uniform(1.08,1.221)
        obj=put(weather.loose(r.randrange(9),0),'车轮卷起的花瓣',where,scale=size)
        omega=r.choice([-1,1])*r.uniform(7.16,18.691)
        rot=r.uniform(-pi,pi)
        for f in range(-4,c.frames+4):
            t=clamp((f-on)/(span*24))
            pt=base+end*(1.-(1.-t)**1.557)+v(.036*sin(t*10.787+rot),.063*sin(t*6.1+rot),0)*sin(pi*t)
            z=zmax*sin(pi*t)**.793*(1.33-.724*t+.143*sin(t*8.6+rot))
            pt.z=avenue.paving(*pt.xy)+.000032+z
            if j==56:hero[f]=pt.copy()
            channel(obj,'location',f,pt)
            fade=sin(pi*t)**.44
            channel(obj,'rotation_euler',f,(fade*sin(t*15.4+rot)*2.39,fade*cos(t*9.7)*1.37,rot+t*omega*.36))
        linear(obj)
    return hero
def take(c):
    cine.sky('early',az=-19.34,alt=13.79,ex=.912,fill=1.513,sun=3.886)
    avenue.construct(1,'spring',False,42,True)
    where=layer('早八 / 自行车')
    weather.stair_petals(where)
    import garden,dorm
    if c.number==9:
        side=layer('西舍 / 端景')
        dorm.portal(side,-53.79,2)
        dorm.wing(side,-79.10,2.722,-.102,2,False,15)
        for k in range(11):
            put(garden.tree('camphor' if k%2 else 'privet',39+k%3,3,'spring',False),'樱园西端',side,(-43.26-3.21*k,8.4+1.57*sin(k*2.61),1.28),k*1.81,1.+.37*cos(k*4.137))
    for x,y,seed,k in [(-.835,-6.648,63,1.124),(7.691,-7.543,13,.759),(17.165,-9.637,34,.893)]:
        put(garden.tree('camphor',seed,2,'spring',True),'步道南侧 / 香樟',where,(x,y,-.157),.76+.137*seed,k)
    root=advance(where,c)
    r=random.Random(8721)
    for j in range(94):
        p=avenue.street(r.uniform(-20,11),r.uniform(-2.74,3.37),r.uniform(.31,3.9))
        weather.drifting(where,p,r.uniform(1.,c.frames),356+j,avenue.avenue_grade,(.646,-.12),.512,r.uniform(.932,1.174))
    for j,(x,y,n,sg) in enumerate([(-21.,.937,0,1),(-19.71,1.768,1,1),(-12.,2.642,10,-1),(-9.797,1.257,5,1),(-9.1,2.118,3,1),(-2.11,2.31,4,1),(1.603,.568,13,-1),(4.627,1.061,11,1)]):
        t=13.18+.764*cos(3.76*j)
        sp=sg*.58/t;f0=84 if c.number==10 else 0
        a=avenue.street(x+sp*f0,y);b=avenue.street(x+sp*(f0+c.frames-1),y)
        students.passing(where,n,a,b,ground=avenue.paving,continuity=j,period=t,phase=j*.17+f0/t,lod=1,gesture='carry' if j==3 else '',rate=2)
    for j,x in enumerate([-14.781,-13.973,-12.69,-11.926]):
        parked(where,v(x,7.98,1.32),-.377-.25*sin(5*j),['873930','58747a','c8b077','345967'][j],2,.35+.587*j)
    if c.number==9:
        shade(where)
        cine.light('晴 / 墙面反射','AREA',(-12.17,-5.386,2.46),'fff0d8',231,3.73,look=(-12.13,-.966,1.02))
        def path(f,t):
            obj=street(f)
            p=v(-12.96+4.089*t,-6.648+.631*t,1.146+.182*t)
            aim=obj+v(1.31-.764*t,.108,1.005+.035*sin(pi*t))
            return p,aim,obj+v(0,-.046,1.196),35.126-2.821*sin(pi*t),.348-.526*t
        roll(c.slug,35.126,1.974,path,rate=1)
    else:
        hero=wake(where,c)
        cine.light('落花 / 地面回光','AREA',(.373,-1.082,2.956),'ffead4',101,1.6,look=(-.38,-.581,.111)).visible_glossy=False
        cine.light('落花 / 透亮','AREA',(.151,.657,.956),'ffe7d3',39.7,.861,look=(-.45,-.543,.137)).visible_glossy=False
        bpy.context.scene.render.motion_blur_shutter=.284
        def path(f,t):
            vslow=clamp((f-25)/21.)
            brake=smooth((f-25)/26.)
            chase=84+min(f,25)+21*(vslow-.968*vslow*vslow*.5)+.032*max(0,f-46)
            obj=street(chase)
            p=obj+v(-.652+.339*brake,-2.291+.22*t+1.061*brake,.247-.074*t-.061*brake)
            aim=obj+v(-.138+.164*brake,.01-.106*t,.321-.074*t-.093*brake)
            focus=obj+v(-.207+.264*brake,-.057-.089*t,.237-.061*brake)
            focus=mix(focus,hero[f],smooth((f-43)/10))
            return p,aim,focus,42.75+8.51*brake,.13*sin(pi*t)
        roll(c.slug,46.,3.054,path,rate=1)


def shade(where):
    # One low lateral from a tree beside the southern footpath.
    from scatter import Grove
    import sakura
    r=random.Random(739)
    sprays=Grove('清晨近景 / 掠过的花枝',sakura.twigs(1,'spring'),.031,1.91)
    g=Mesh()
    trunk=[v(-14.39,-8.731,3.251),v(-13.771,-6.813,3.014),v(-12.483,-5.973,2.631),v(-11.94,-5.29,2.218),v(-10.761,-4.594,2.241),v(-10.33,-4.26,1.837)]
    sakura.trunk_surface(g,r,trunk,.071,.005,1)
    for i in range(12):
        p=arc(trunk,.346+i*.052)
        branch=[p,p+v(.166,.14,-.03),p+v(r.uniform(.279,.766),.308,r.uniform(-.226,.117))]
        branch.append(branch[-1]+v(.216,.184,r.uniform(-.263,.16)))
        g.tube('twig',branch,[.014,.008,.005,.0018],7)
        for j in range(10):
            q=arc(branch,.19+.09*j)
            d=polar(r.random()*tau,.818,r.uniform(-1.01,.35))
            sprays.add(q,basis(d),r.uniform(.743,1.04),j%5)
    g.done('南侧 / 掠镜枝',where);sprays.done(where)
