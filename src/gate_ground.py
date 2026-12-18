"""Entrance concourse, lamp rhythm, the median and rows of trees.
All layout is placed in the same local GIS frame as the hill and lake."""
from geo import *
from campus import wg
import mats,geoscene as site,garden,paifang as pf
from paifang import point as p,local,pos,A,az
from ornament import label
from functools import lru_cache
@lru_cache(None)
def paving(tone=1):
    m,n=mats.make('八一路 / 花岗岩铺地 · '+str(tone),'987f72')
    at=n.coord();dif,disp,rough=n.scan('concrete_floor_worn_02',2.612,at)
    # Sporadic wheel-worn, newly dried flagstones share one continuous map of standing water.
    raw=n.noise(n.scale(at,(.83,.52,1)),.463,5,.603,.456)
    chip=n.noise(at,6.23,4,.717);minor=n.noise(at,237,2,.76)
    key=n.add(raw,n.mul(chip,.285))
    water=n.ramp(key,.691,.733,.0,1.,'SMOOTHSTEP')
    wet=n.ramp(key,.507,.70,.04,.976)
    c=n.tint(dif,(tone*1.89,tone*1.856,tone*1.815))
    c=n.tint(c,n.mix('bab3a9','fff7ef',n.ramp(minor,.16,.564)))
    c=n.tint(c,(.475,.48,.477),wet)
    r=n.add(n.mul(n.ramp(rough,.13,.9,.28,.5),n.ramp(water,0.,1.,1.,.111)),.051)
    nrm=n.bump(n.add(n.mul(disp,.81),n.mul(minor,.19)),.0026,n.ramp(water,0.,1.,.547,.032),n.bump(raw,.0035,.65))
    n.output(n.pbr(c,r,.013,nrm,**{'Coat Weight':n.mul(water,.65),'Coat Roughness':.084}))
    return m
def level(x,y):
    return (wg.height(*p(x,y).xy)-pos.z+.08)*max(smooth((y-49)/22),smooth((-y-40)/16))
def roadmat(x,y):return p(x,y,level(x,y))
def plaza(where):
    r=random.Random(8003)
    g=Mesh();g.block('#463f39',-11.83,11.83,-43.,49.,-.331,-.012)
    # Central ashlar joint on the symmetry axis. Darker inset bands follow the lines of the pillars.
    tones=[paving(x) for x in [.632,.783,.906,.943,.961,1.,1.086]]
    w=.845;d=1.126
    for i in range(-14,14):
        x=(i+.5)*w;stripe=abs(i+.5) in (5.5,12.5)
        for j in range(-38,60):
            y=(j+.21)*d
            z=level(x,y)
            a=r.choice([0,1,2] if stripe else [2,3,4,5,5,6,6])
            if j in (-2,1) and stripe:a=3
            if y<49.5:
                g.box(tones[a],(x,y,z-.072),(.841,d-.0045,.144))
            else:
                row=[v(x+u*.421,y+q*d*.499,level(x+u*.421,y+q*d*.499)) for u,q in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                g.extrude(tones[a],row,-Z*.21)
    g.done('校前广场 / 铺地与水洼',where,pos,az,edge=.00164)
    g=Mesh()
    for side in [-1,1]:
        x=side*w*14
        for j in range(-42,63):
            y=j+.5
            g.box('granite',(x+.074*side,y,level(x,y)+.012),(.148,.995,.179))
            if j>2 and not j%7:
                g.box('iron',(x-.269*side,y,level(x,y)+.002),(.386,.552,.004))
                for k in range(16):
                    g.box('#807974',(x-.269*side,y+(k-7.5)*.034,level(x,y)+.006),(.381,.015,.004))
    # The axis widens as it reaches the central drive, which then curves to screen left.
    def mapheight(x,y):
        x1,y1,_=local(x,y);return pos.z+level(x1,y1)-.023
    g.done('广场收边 / 雨箅与路缘',where,pos,az)
    g=Mesh()
    pts=site.path([p(0.,65.51).xy,p(2.014,81.28).xy,p(3.66,90.75).xy],1.32,mapheight)
    site.strip(g,pts,21.548,'road',.012,fn=mapheight,edges=True)
    for side,key in [(-1,'w1383203263'),(1,'w123838955')]:
        src=wg.objects[key]['xy']
        pts=site.path(src if side>0 else src[::-1],2.157)
        site.strip(g,pts,8.87,'road',.22,edges=True)
        site.strip(g,pts,.104,'#e1dcc0',.238,.0)
        # Crosswalk at the bus stop, dashed lane guide and corner curbs.
        for a,t in list(site.normal_edges(pts))[::5]:
            if a is pts[-1]:continue
            g.box('#efe7cf',a+Z*.248+t*3.925,(.11,1.164,.023),atan2(t.y,t.x))
    g.done('自强大道 / 车道与路缘',where)
@lru_cache(None)
def lamp():
    g=Mesh();m='limestone';d='granite'
    for a,b,sz,q in [(0,.112,.265,m),(.112,.226,.242,d),(.226,.305,.227,m),(.305,2.462,.207,m),(2.462,2.674,.222,d),(2.674,2.76,.219,m)]:
        g.lathe(q,v(),[(sz,a),(sz,b)],8,rotz(pi/8),False)
    for j in range(8):
        t=pi*j/4;n=polar(t)
        for h in [-.057,.057]:
            g.box('#9f9d97',n*.192+Z*2.568+polar(t+pi/2,h),(.014,.007,.119),t)
        g.box('#c1bfbc',n*.192+Z*2.517,(.013,.108,.012),t)
    g.cylinder('wglass',Z*2.719,Z*3.428,.127,24)
    g.cylinder('#cec6af',Z*2.713,Z*3.433,.088,23)
    for i in range(5):
        g.cylinder(d,Z*(2.766+i*.164),Z*(2.805+i*.164),.199,16)
        if i<4:
            for j in range(2):
                g.cylinder(m,Z*(2.755+i*.164)+polar(i*pi/2+j*pi,.147),Z*(2.789+(i+1)*.164)+polar((i+1)*pi/2+j*pi,.156),.039,5)
    return g.mesh('广场照明 / 石灯柱')
def lights(where):
    for s in (-1,1):
        for y in np.arange(-36,65,8.6):
            put(lamp(),'弦纹灯',where,roadmat(s*10.594,y),az)
    g=Mesh()
    for x in (-13.21,13.21):
        for y in [-27.1,1.7,31.7,58.21]:
            o=v(x,y,level(x,y))
            g.cylinder('iron',o-Z*.39,o+Z*4.16,.072,8,.05)
            g.box('iron',o+Z*3.877,(1.189,.085,.074))
            for side in (-1,1):
                base=o+Z*4.124+X*(.41*side)
                g.box('iron',base,(.36,.12,.223),Q(X,.56))
                g.box('#c8c0b0',base+v(0,-.066,-.047),(.331,.023,.201),Q(X,.56))
    g.done('晚间照明 / 泛光灯',where,pos,az,edge=.007)
def median(where):
    g=Mesh()
    # Stone flower stand and seasonal planting follow w1442839107.
    # Twin bevels and an inclined two-line inscription, as in photographs
    # of the Dec 2013 school motto stone looking in from Bayi Lu.
    cx=.13
    for x in (cx-2.892,cx+2.892):
        panel=Mesh()
        panel.lathe('granite',v(),[(.537,.012),(.602,.048),(.771,.314),(.767,.349),(.685,.353)],8,rotz(pi/8.),False)
        panel.done('校训石 / 左右矮花槽',where,p(x,15.919),az,(1.63,1.66,1.),edge=.0037)
        g.box('#513c2f',(x,15.944,.322),(1.578,1.473,.072))
        garden.hedge(where,[p(x-.564,15.91,.331),p(x+.533,15.91,.331)],'ilex',width=1.359,h=.369,lod=2)
    y0=14.662
    shape=[(0.,0.),(0.,.251),(.065,.319),(.131,.319),(1.263,1.058),(1.331,1.062),(1.482,.987),(1.627,0.)]
    g.extrude('limestone',[v(cx-2.003,y0+u,z) for u,z in shape],X*4.006)
    base=v(cx,y0+.697,.687)
    pitch=math.atan2(.739,1.132)
    q=Q(X,pitch)
    g.box('granite',base,(3.96,1.333,.043),q)
    g.box('limestone',base+q@(Z*.026),(3.581,1.23,.018),q)
    g.box('granite',(cx,y0+.09,.136),(4.019,.213,.218))
    for k,word in enumerate(('自强  弘毅','求是  拓新')):
        t=base+q@v(0,.263-.529*k,.038)
        label(word,('222930',.697,.138),p(*t),.384,where,az,spacing=1.608,tilt=pitch-pi/2)
    steel=('9fa39f',.32,.79)
    for x in [-2.223,-.748,.761,2.244]:
        x+=cx
        g.lathe(steel,v(x,14.012,0),[(.149,.002),(.147,.019),(.028,.032),(.019,.059),(.018,.774),(.027,.746),(.028,.806)],14)
        g.ball(steel,v(x,14.012,.813),.028,8,5)
    for x in [-2.223,-.748,.761]:
        g.tube(('#903738',.58,.05),[v(x+cx+1.492*i/12,14.01,.752-.029*sin(i*pi/12)) for i in range(13)],.0158,6)
    # Stone edging follows the measured skew of the median bed rather than aligning with the lintel.
    for x in (-1.669,3.738):
        g.beam('granite',v(x,17.57,.138),v(x+.98,54.85,.137),.219,.383)
    g.box('#564331',(1.487,35.98,.087),(5.39,37.797,.308),-.0263)
    g.done('花坛 / 校训石',where,pos,az,edge=.015)
    for x in [-.84,.906,2.719]:
        garden.hedge(where,[p(x,17.196,.131),p(x+.954,54.83,.262)],kind='photinia',width=1.73,h=.65,lod=3,seed=347+round(x*23))
    garden.hedge(where,[p(-2.84,16.64,.622),p(4.71,16.63,.622)],'photinia',width=.79,h=.547,lod=2)
    med=[roadmat(x,y) for x,y in [(3.918,101.26),(4.042,126.),(3.44,144.),(1.531,160.),(-2.768,179.),(-8.422,198),(-15.613,215.),(-27.71,237.5)]]
    for i in (-1,1):garden.hedge(where,[q+i*1.02*(A@X) for q in med],'ilex',width=1.316,h=.793,lod=3,seed=259+i)
def plant(where):
    r=random.Random(13543)
    for side in (-1,1):
        for j in range(-7,14):
            y=6.087*j+r.uniform(-.46,.46)
            x=side*(13.59+r.uniform(-.386,.88))
            kind='camphor' if j%4 else ('plane' if j%3 else 'privet')
            k=r.uniform(.805,1.086)
            tree=garden.tree(kind,67+j%5*28+side*7,lod=1 if j in (-2,-1,0) else 2 if -29<y<27 else 3,wind=abs(y)<21.)
            put(tree,'校前林 / '+kind,where,roadmat(x,y)-Z*.031,r.random()*tau,(k*1.188,k*1.178,k*.944))
        for j in range(-5,11):
            y=8.134*j+r.uniform(-.93,1.46)
            k=r.uniform(.79,1.387)
            tree=garden.tree(['plane','camphor','sequoia','camphor','privet'][j%5],227+j%3*16+side,lod=2 if abs(y)<24.8 else 3,wind=False)
            put(tree,'校前林 / 第二层',where,roadmat(side*r.uniform(18.177,22.46),y),r.random()*tau,(k,k,k*.787))
        for y0,y1 in [(-41.,-10.5),(-6.8,39.1),(44.,62.)]:
            garden.hedge(where,[roadmat(side*15.55,y0),roadmat(side*15.41,y1)],'ilex',width=2.13,h=.798,lod=3,seed=r.randrange(500))
        for j in range(19):
            x=(-11.414 if side<0 else 17.08)-max(j-6,0)**1.805*.309
            y=93.52+7.993*j
            t=garden.tree('camphor' if j%4<3 else 'ginkgo',j%3*151+42,3,wind=False)
            put(t,'行道树 / 向山',where,roadmat(x,y),r.random()*tau,r.uniform(.885,1.24))
def cut(x,y):
    a,b,_=local(x,y)
    if abs(a)<23.9 and -56<b<88:return True
    if 83.<b<253:
        axis=3.52-max(0,b-140.2)**1.761*.0101
        return abs(a-axis)<14.91
    return False
def lower(x,y,z):
    z=site.low_terrain(x,y,z)
    a=(x-pos.x)*cos(az)+(y-pos.y)*sin(az)
    b=(y-pos.y)*cos(az)-(x-pos.x)*sin(az)
    r=site.smoothv((22.1-np.abs(a))/8)*site.smoothv((82.-b)/32.)*site.smoothv((61.+b)/18)
    return z+r*(pos.z-.098-z)
def surroundings(where):
    offset=tuple(pos.xy)
    site.ground(where,offset,span=3400,res=3,detail=326,adjust=lower,pond=False)
    site.roads(where,origin=offset,radius=782.,skip=['w123838955','w1383203263','w1383220162','w1442839110','w1442839111','w1442839112','w366939501'],exclude=cut)
    site.buildings(where,origin=offset,radius=1725.,skip=['w1389860246','w104450814'],detail=332.)
    facing_town(where)
    def street_profile(x,y,kind,k):
        a,b,_=local(x,y)
        if 22.<a<42. and 6.<b<33.:return min(1.,.845/k)
        if kind=='ginkgo' and 23.<a<27. and 53<b<59:return .628
        if abs(a)<47 and 139<b<392:return min(1.,1.064/k)
        return 1.
    site.population(layer('八一路 / 林冠'),center=offset,span=713,cut=cut,lod3=142.,lod4=387.,rescale=street_profile,priority=lambda x,y,z,k,t,l:2 if (x-pos.x)**2+(y-pos.y)**2<46.**2 and y<pos.y+10 else l)
    plaza(where)
    median(where)
    lights(where)
    plant(layer('牌坊 / 行道树'))

def facing_town(where):
    """Street-facing shell of the Kaiwu tower. Estimate from the OSM podium and
    the sightline in the reverse 2024 view, not a surveyed office elevation."""
    g=Mesh();shell='limestone';band=('425263',.251,.141);gl=('3a6480',.224,.337)
    # Footprint is a wider retail plinth. The upper slab is set in.
    pts=wg.objects['w104450814']['xy']
    corner=[local(x,y) for x,y in pts[:-1]]
    g.extrude(shell,[(x,y,-4.) for x,y,z in corner],Z*21.331)
    for a,b in zip(corner,corner[1:]+corner[:1]):
        a.z=0;b.z=0
        for j in range(3):g.beam(gl,a+Z*(2.87+4.878*j),b+Z*(2.87+4.878*j),.46,3.633)
    e=v(-.9308,-.3655,0.).normalized()
    normal=e.cross(Z).normalized()
    o=v(-37.313,-108.92,0)
    # Twenty narrow louvres on pale masonry and a long blue return.
    def wall(a,b,n,cols):
        d=(b-a).normalized();w=(b-a).length;ang=atan2(d.y,d.x)
        g.box(band,(a+b)/2+Z*57.737,(w,.74,81.257),ang)
        for i in range(cols+1):
            z=a+d*(w*i/cols)
            g.box(shell,z+n*.47+Z*57.682,(.57,.624,81.345),ang)
            if i%4==0 and i<cols:g.box(shell,z+n*.672+Z*17.76,(.91,.73,2.14),ang)
        for j in range(12):
            z=18.26+j*6.566
            g.box(shell,(a+b)/2+Z*z+n*.499,(w,.494,.586),ang)
            g.box(('#95a5a8',.43),(a+b)/2+Z*(z+3.341)+n*.377,(w,.224,.284),ang)
        g.box(shell,(a+b)/2+Z*97.772+n*.272,(w+.2,.965,1.188),ang)
    def flank(a,d,n):
        w=d.length;t=d.normalized();ang=atan2(d.y,d.x)
        g.box(shell,a+d*.5+Z*56.298,(w,.838,79.361),ang)
        for x in [1.45,16.2]:
            g.box(gl,a+t*x+n*.436+Z*56.265,(2.59,.414,78.187),ang)
        for i in range(23):
            g.box(band,a+t*10.43+n*.449+Z*(19.436+i*3.312),(4.358,.311,1.924),ang)
    u=e*40.5;b=o+u;d=-normal*18.411
    wall(o,b,normal,20);wall(b+d,o+d,-normal,20)
    flank(o,d,-e);flank(b,d,e)
    g.box(shell,o+u*.5+d*.5+Z*96.793,(u.length,d.length,2.153),atan2(e.y,e.x))
    g.done('珞珈山路 / 中科开物大厦·街面推演',where,pos,az)
