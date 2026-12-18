"""One evening at the residence and a fixed-camera recollection in five separate weather states."""
from geo import *
import avenue,dorm,oldlib,weather,garden,sakura,students,cine,mats,air,actors,kit
from unit import locked,track,roll
def glow(name,tone,level,curtain=False,on=None):
    if name in mats.CACHE:return name
    m,n=mats.make('宿舍 / '+name,tone)
    p=n.coord('World')
    texture=n.noise(n.scale(p,(2.77 if curtain else .564,.713,.209 if curtain else 1.047)),2.2,5,.6)
    c=n.mix(n.scale(shade(tone),.39),tone,n.ramp(texture,.243,.7))
    if curtain:
        u=n.split(p)[0]
        d=n.math('SINE',n.mul(51,u))
        c=n.tint(c,n.mix('ad937b','fff6fa',n.ramp(d,-.93,.81)),.314)
    shader=n.shader('Emission',Color=c,Strength=level)
    if on:
        amp=shader.node.inputs['Strength']
        for f,value in [(on-2,.004),(on,.643),(on+4,1.),(on+8,.943),(on+12,1.)]:
            amp.default_value=level*value;amp.keyframe_insert(data_path='default_value',frame=f)
    n.output(n.blend(n.pbr('ab987f',.745),shader,.944))
    mats.define(name,m)
    return name
def dressing(g,x,front,z,w,h,xc,i,j):
    r=random.Random(6221+j+int(xc*283)+i*618)
    on=19 if (i,j)==(4,2) and xc>0 else 42 if (i,j)==(5,1) and xc>0 else 51 if (i,j)==(7,1) and xc<0 else None
    warm=on or r.random()<.379 or (xc>0 and (i,j) in [(0,2),(1,0),(3,1),(7,2)])
    tone=r.choice(['ffd197','ffe1bb','fbb66b','ffd892','ffe289','ffd896','f4f4e1','cedce9'])
    if (i,j)==(4,2) and xc>0:tone='ffe3ad'
    level=r.uniform(2.77,7.18)
    def fabric(dim,fold=False):
        if not warm:return r.choice(['#272328','#494443','#1e2220','#635748']) if not fold else '#a69a84'
        name=f'{tone} · {round(dim*level,2)} · {on or 0}'
        return glow(name,tone,dim*level,fold,on)
    g.box(fabric(1),(x,front+1.205,z),(w+2.247,.06,h+1.342))
    for sign in [-1,1]:
        extent=w*(r.uniform(.08,.21) if sign<0 else r.uniform(.062,.728))
        mid=x+sign*(w*.5-extent*.5)
        if r.random()<.793:
            curtain=[]
            for t in np.linspace(0,1,4):
                row=[]
                for a in np.linspace(-.5,.5,23):
                    row.append(v(mid+a*extent+.014*sin(7*t+1),front+.326+cos(a*30+sin(t*1.51))*.035,z+h*(.577-t*1.168)))
                curtain.append(row)
            g.grid(fabric(r.uniform(.148,.633),True),curtain)
        g.box('walnut',(x+sign*.946,front+.718,z),(.058,1.07,h+.618))
    g.box('walnut',(x,front+.507,z-h*.5+.087),(w+.181,.648,.096))
    if r.random()<.65:
        for k in range(r.randint(1,7)):
            g.box(r.choice(['#24272b','#455769','#303550','#83726a']),(x-w*.44+k*.064,front+.608,z-h*.5+.257),(.052,.207,r.uniform(.199,.337)))
    if r.random()>.6:
        p=v(x+w*.216,front+.604,z-h*.5+.114)
        g.cylinder('iron',p,p+Z*.258,.015,6)
        g.cylinder('iron',p+Z*.258,p+v(-.116,0,.428),.016,7)
        g.cylinder('oak',p+v(-.116,0,.443),p+v(-.147,0,.315),.057,10,.138)
    if warm and xc>0 and i<8:
        p=v(x+xc,front+.391,z+.046)
        lamp=cine.light('二舍 / 窗内余光','AREA',p,tone,9.682*(level/5.),(1.188,1.41),look=p-Y*2.-Z*.783)
        if on:
            for f,u in [(on-2,0),(on+3,1)]:
                channel(lamp.data,'energy',f,level*2*u)
def nightlights(where):
    for ob in list(bpy.data.objects):
        if '散射填光' in ob.name:
            ob.data.energy*=.182 if '底券' in ob.name else .026
            ob.data.color=shade('ffdfb0' if '底券' in ob.name else 'bacff1')
    for xc in [0.,54.87,-53.79]:
        glow0=cine.light('斋门 / 吊灯','POINT',(xc,16.937,10.831),'ffbf76',326,.141)
        for y,z in [(14.247,6.468),(23.861,8.557),(33.162,11.966),(39.622,14.328)]:
            p=v(xc-2.01,y,z)
            cine.light('斋门 / 值班灯','AREA',p,'ffcb98',24 if y>20 else 44,(1.032,.791),look=p+X*2.12-Z*1.39)
    for x in [-62,-38,-8.4,19.8,47]:
        p=avenue.street(x,3.861);p.z=avenue.bed(x,p.y)
        t=p+v(0,-1.513,6.374)
        g=Mesh();g.ball(('light','fff0c1',48),t,(.135,.244,.047),16,6)
        g.done('林荫灯 / 灯泡',where)
        cine.light('林荫道 / 路灯','AREA',t-Z*.09,'ffdd9e',892,.415,look=t-Z*4.73-Y*1.32)
        cine.light('樱树 / 路灯散射','POINT',t-Z*.208,'ffebcc',193,.294)
    # Diffuse bounce from the lit avenue.
    ob=cine.light('樱园 / 透过枝叶的暖光','AREA',(5.61,3.991,5.718),'ffce8c',438,(21.091,2.749),look=(6.973,13.,6.852))
    ob.visible_glossy=False
    cine.light('蓝调 / 屋面天光','AREA',(19.48,-2.15,24.7),'accfff',1283,21.639,look=(16.692,17.023,19.081))
def grade_base(where):
    # An undercroft below the first two landings prevents the night sky leaking under the coping.
    g=Mesh()
    for xc in (-53.79,0,54.87):
        for i,(y,n,d) in enumerate(dorm.RUNS[:3]):
            z=dorm.grade(y-.02,True)
            end=dorm.RUNS[i+1][0]
            g.extrude('dampbase',[(xc-3.378,y,-1.143),(xc-3.378,y,z-.134),(xc-3.378,y+n*d,z+n*dorm.TREAD-.199),
                       (xc-3.378,end+.041,z+n*dorm.TREAD-.201),(xc-3.378,end+.041,-1.143)],X*6.756)
    g.block('dampbase',-111.77,113.482,6.341,18.591,-1.225,.982)
    g.done('百步梯 / 首两段下的毛石基础',where)
def dusk(c):
    cine.sky('night',az=-121.73,alt=18.37,sun=.144,ex=.754,fill=1.48)
    where=layer('夜归 / 樱舍')
    grade_base(where)
    dorm.build(lod=0,full=True,window_dress=dressing)
    oldlib.build(lod=2)
    oldlib.plaza(where,False)
    avenue.body(where)
    avenue.garden(where,'spring',2,False,72,True)
    avenue.terrace(where,'spring',3,False)
    # Use lobed spring leaves at the nearest tree, retain the empty space between the crowns.
    for obj in list(where.objects):
        if obj.name.startswith('染井吉野') and 8.611<obj.location.x<20.637:
            obj.scale.x*=.834
        if obj.name.startswith('银杏 / 樱花大道') and 14<obj.location.x<18:
            obj.instance_collection=garden.tree('ginkgo',39,2,'spring',True)
            obj.scale.x*=.771;obj.scale.y*=.827;obj.scale.z*=.897
    nightlights(where)
    panes=Mesh()
    for i,(x,z,color,power) in enumerate([(-8.77,10.58,'ffc682',2.983),(8.77,7.50,'ffd786',3.275),(-1.985,14.041,'f4ce9c',.77),(1.985,14.041,'f4ce9c',.827)]):
        w=.714 if abs(x)<2 else 1.429
        y=12.629 if abs(x)<2 else 12.395
        panes.box(glow('灯帘 · '+str(i),color,power,True),(x,y,z),(w+.074,.013,1.87))
        for j in range(i%2+2):
            panes.box('#322b28',(x-w*.413+.118*j,y-.041,z-.758+j*.113),(.126,.04,.461))
    panes.done('夜归 / 券上双窗和两侧内窗',where)
    # Real silhouettes stand in their bay, behind the curtains.
    for k,i,dx,look in [(4,9,-.222,.55),(3,6,.252,-.731)]:
        p=v(27.4-15.87+3.174*(k+.5)+dx,15.259,8.918 if k==4 else 5.7005)
        a=students.person(where,i,p,-.873 if k==4 else .13,'stand','phone' if k==3 else '',1,False,phase=.91,look=(look,.33),rate=2)

    r=random.Random(432)
    for j,(x,y,k,d) in enumerate([(1.6,1.02,1,1),(.55,.24,0,1),(14.8,-1.41,5,-1),(16.3,-1.411,10,-1),(6.84,-.787,4,-1),(2.76,-1.578,8,-1)]):
        students.passing(where,k,avenue.street(x,y),avenue.street(x+d*4.161,y+.213),phase=r.random()*2,ground=avenue.paving,period=r.uniform(13.1,15.21),lod=2,rate=3)
    a=actors.Player(7,where,(-.526,0,0),pi,2)
    kit.style(a)
    a.animate('stairs',period=14.61,start=1,end=73,phase=6.231,path=actors.stair_path(),rate=2)
    for i in range(16):
        weather.drifting(where,(r.uniform(-9.,27.91),r.uniform(3.65,9.574),r.uniform(1.351,7.728)),r.randrange(1,73),1122+i,avenue.avenue_grade,(.412,.24),.62,1.057,lod=2)
    air.mist(11.3,84,.196,(.107,.128,.219))
    track(c,(24.043,-18.769,6.072),(22.208,-18.347,6.322),(12.54,14.33,9.332),(12.11,14.364,9.437),30.634,4.026,(33.21,32.983))


LOCK=((.246,-1.567,1.578),(.102,12.411,6.196),19.942)
def calendar(c):
    return ('spring','summer','autumn','winter','spring')[c.number-47]
def orchard(where,season):
    r=random.Random(2029)
    for i,(kind,x,y,s,seed) in enumerate([
        ('ginkgo',2.392,-7.16,1.583,172),('camphor',-6.041,-10.277,1.496,83),
        ('maple',-2.756,-6.73,1.342,88),('osmanthus',4.642,-6.79,1.035,97),
        ('osmanthus',-.962,-6.161,.926,244),('plane',10.631,-8.89,1.853,313),
        ('plane',-11.414,-10.73,1.656,135)]):
        put(garden.tree(kind,seed,2,season,True),garden.NAMES[kind]+' / 四季',where,avenue.street(x,y,-.084),r.uniform(-2.87,2.761),s)
    for j in range(44):
        x,y=r.uniform(-35,35),r.uniform(-46,-14)
        kind=r.choice(['camphor','sequoia','plane','osmanthus','camphor'])
        put(garden.tree(kind,23+j%3,4,season,False),'林深 / 斋前',where,avenue.street(x,y,-1.207),r.random()*tau,r.uniform(.94,1.891))
    for side in (-1,1):
        put(sakura.cherry(31 if side<0 else 46,2,season,.997,True,True),'花前 / 上侧',where,(side*(3.917 if side==1 else 4.981),9.844,1.313),rotz(.22 if side<0 else 2.478)@Q(Y,-side*.262),1.304 if side==1 else 1.15)
def take(c):
    season=calendar(c)
    if season=='spring':cine.sky('spring',az=-47.673 if c.number==47 else -68.32,alt=32.81 if c.number==47 else 41.227,ex=.721,fill=1.193,sun=4.623)
    if season=='summer':cine.sky('rain',az=-86.179,alt=59.34,sun=.588,fill=1.12,ex=.811)
    if season=='autumn':cine.sky('gold',az=-137.228,alt=22.434,sun=5.48,fill=1.71,ex=.716)
    if season=='winter':cine.sky('winter',az=-43.917,alt=26.713,sun=1.346,fill=1.41,ex=1.079)
    where=layer('岁时 / 樱园')
    grade_base(where)
    dorm.build(lod=0,full=False)
    avenue.body(where)
    avenue.garden(where,season,1,False,37,True)
    orchard(where,season)
    import year
    oldlib.build(lod=1)
    oldlib.plaza(where,False)
    avenue.terrace(where,season,3,True)
    year.seasons_edge(where,season)
    year.cast(where,c)
    if season=='spring':year.spring(where,c)
    if season=='summer':year.summer(where)
    if season=='autumn':year.autumn(where)
    if season=='winter':year.winter(where)
    p,t,l=LOCK
    locked(c,p,t,l,6.126)
