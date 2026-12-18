"""The north slope of Luojia behind the old engineering hall.
OSM footprints are localised in the same axes as the 912 field. Architectural
infill uses 007 and 008 (wscience), the tender of 14 Jan 2025 and roof lines.
Preserve the orientation of every courtyard polygon when placing walls.
"""
from hallstone import *
import geoscene as site,garden,cedar,sakura,eastbank
SUBSTITUTE=('w103751600','r19078057','w103752743','w1493545715')+eastbank.REPLACE
STONE=('a89f90',.739)
SKIRT=('847c6e',.654)
JOINT=('9c9184',.704)
PALE=('c6c3b8',.604)
SNOW=('e6dfd3',.44,.159)
SLAB=('787a76',.827)
WING=('978473',.684)
BAND=('6d665f',.558)
DARK=('403f3e',.52,.274)
PEARL=('b8b2a6',.544)
GLASS=[('394444',.29,.402),('47565b',.331,.474),('546462',.271,.427),('534c45',.388,.259),('828881',.471,.279)]
def sash(g,x,z,w,h,i,lab):
    metal=RED if lab else SNOW
    g.box(GLASS[i%len(GLASS)],(x,.183,z+h*.5),(w,.123,h))
    for u in [-.5,.5,0.]:
        g.box(metal,(x+u*w,.105,z+h*.5),(.074,.16,h+.073))
    for off in [0.,.689,1.]:
        g.box(metal,(x,.094,z+h*off),(w+.12,.137,.068))
    g.box(PALE,(x,-.053,z),(w+.367,.415,.106))
    if not lab and i%6 in (3,5):
        # Sunshades, a few wall-mounted air conditioners, and cast brackets.
        g.box(PEARL,(x+.61,-.226,z-.551),(.857,.474,.558))
        g.cylinder(SLATE,(x+.684,-.444,z-.536),(x+.684,-.474,z-.536),.213,14)
        for a in (-.29,.29):g.box(SASH,(x+.61+a,-.251,z-.853),(.046,.549,.056))
SLATE=('665f53',.629)
def face(g,a,b,ground,high,n,i,kind='双院'):
    lab=kind=='试验所';court=kind=='双院'
    ax=b-a;length=ax.length;rot=rotz(atan2(ax.y,ax.x))
    width=3.51 if lab else 3.386 if court else 3.745
    m=max(1,round(length/width)) if length>2.7 else 0
    h=(high-ground)/n
    wall=wash(0) if lab else STONE if court else ('c7c6bc',.71) if kind in ('物理','人文','山庄') else ('aea9a0',.696)
    panel=Mesh();holes=[]
    path=(court and abs((a.x+b.x)*.5)<3.976 and abs(ax.x)>3.)
    if path:holes.append((.0,length,ground,high-1.419))
    for j in range(m if not path else 0):
        along=(j+.5)*length/m
        if court and length>6.02:
            for x in [j*length/m+.107]:
                panel.box(JOINT,(x,-.068,(high+ground)/2),(.23,.217,high-ground))
        for k in range(n):
            door=(k==0 and m>=5 and j==m//2)
            w=min(length/m-.51,2.381 if door else 1.739 if lab or court else 2.085)
            start=ground+k*h+(.041 if door else h*.222)
            end=ground+(k+.826)*h
            holes.append((along-w/2,along+w/2,start,end))
            sash(panel,along,start,w,end-start,7*j+23*k+i,lab)
    o.panel(panel,wall,0,length,0.,ground-.257,high,holes,.389)
    panel.block(SKIRT,0,length,.018,.531,ground-7.06,ground-.254)
    for p in [ground-.113,high-.196]:
        panel.box(PALE,(length*.5,-.044,p),(length,.391,.239))
    if not lab:
        panel.block(BAND,-.062,length+.061,-.053,.279,high-.014,high+.46)
        panel.block(PALE,-.073,length+.078,-.105,.346,high+.45,high+.54)
        # Blue glazed drip edge, with the tiled return kept below the parapet.
        if length>.696:
            wid=.859 if court else .638
            rise=.553 if court else .399
            roofs.face_slope(panel,(length/2,-wid,high-rise-.046),length+.158,wid+.13,rise,0.,0.,.161,0,.246,2,
                              ridge=False,brackets=False,edge=False)
    g.join(panel,a,rot)
def block(g,key,ground,height,storeys=3,kind='双院'):
    rec=next(p for p in site.source('city')['buildings']if p[0]==key)
    pts,ends,fs=rec[-3:]
    pos=[v(*local(*p).xy) for p in pts]
    high=ground+height
    start=0
    for end in ends:
        bnd=pos[start:end]
        area=sum(a.x*b.y-a.y*b.x for a,b in zip(bnd,bnd[1:]+bnd[:1]))
        if bool(area>0)!=bool(start==0):bnd=bnd[::-1]
        for j,(a,b) in enumerate(zip(bnd,bnd[1:]+bnd[:1])):
            face(g,a,b,ground,high,storeys,start+j,kind)
        start=end
    for level in range(storeys+1):
        k=g.points([p+Z*(ground+height*level/storeys) for p in pos])
        for tri in fs:
            i,j,t=tri
            mat=SLAB if level<storeys else ('867f72',.765) if kind in ('物理','人文','山庄','新闻') else ('abaaa4',.846) if kind!='双院' else (('b1aea9',.823)if (pos[i].x+pos[j].x+pos[t].x)<-4. else ('887e70',.779))
            g.f(mat,[k+i,k+j,k+t])
    return high
def lab(where):
    # Short end wings run at right angles to the long tiled ridge.
    # Eave height 7.22 m. The nominal ridge height includes the ridge cap.
    base=14.54;eave=base+7.22
    g=Mesh()
    block(g,'w103752743',base,7.19,2,'试验所')
    g.done('华中水工试验所 / 南北长窗及砌体',where)
    old=asset('试验所 / 主脊东西向')
    roofs.hip(old,(-.921,146.759,eave),65.214,23.91,4.869,ret=1.882,lift=.426,lod=2,angle=-.0135,tip=.381,brackets=False)
    for x,y,length,width in [(-34.833,145.758,27.11,12.592),(33.641,147.729,23.052,12.486)]:
        roofs.hip(old,(x,y,eave+.013),length,width,3.211,ret=1.641,lift=.474,lod=2,angle=pi*.5-.0135,tip=.393,brackets=False)
    g=Mesh()
    for x in [-10.018,12.817]:
        g.box('granite',(x,146.757-.0135*x,base+12.537),(.231,.617,.398))
    g.done('脊上 / 两道分缝',old)
    ob=put(old,'华中水工试验所 / 青瓦长脊、两端山花',where)
    ob['2025修缮招标檐高']=7.22;ob['2025修缮招标脊高']=12.53;ob['地坪推测']=base
    g=Mesh()
    block(g,'w1493545715',13.85,6.049,2,'附属')
    for y in [132.771,143.139]:
        g.block(SLAB,-52.34,-44.918,y,y+3.416,19.889,20.967)
        g.block(BAND,-52.57,-44.68,y-.189,y+3.57,20.966,21.113)
    g.done('枫园路口 / 试验所东侧附属用房',where)
def meiyuan(where):
    g=Mesh()
    h=block(g,'r19078057',7.63,12.441)
    # Walkways and exposed roofing seams. The wall heights differ in 008.
    for x0,x1,y0,y1 in [(-41.133,-4.23,63.96,80.261),(3.696,41.184,64.402,80.144),
                            (-38.812,-4.748,97.034,110.772),(3.311,34.924,97.526,110.808)]:
        for t in (.31,.63):
            g.box(PEARL,(mix(x0,x1,t),(y0+y1)/2,h+.062),(.188,y1-y0,.129))
        g.box(PEARL,((x0+x1)/2,(y0+y1)/2,h+.054),(x1-x0,.159,.11))
    for x0 in [2.938,-4.027]:
        for y in [70.431,75.682,101.717,106.918]:
            g.box(JOINT,(x0,y,14.216),(.551,.64,11.471))
    g.done('四方楼 / 东西两院与三层窗带',where)
    g=Mesh()
    h=block(g,'w103751600',37.33,11.572,3,'后坡')
    for x,y in [(-84.,236.),(-49.8,232.)]:
        g.box(STONE,(x,y,h+.481),(4.181,3.427,1.036),-.044)
        g.box(SKIRT,(x,y,h+1.069),(4.645,3.892,.183),-.044)
    g.done('珞珈山北坡 / 观澜楼推测轮廓',where)
def planted(where):
    g=asset('东侧 / 从人文路到梅园二路')
    r=random.Random(81321)
    def tree(obj,name,x,y,k):
        gx,gy=point(x,y).xy
        h=site.wg.height(gx,gy)-ORG.z
        put(obj,name,g,(x,y,h-.214),r.uniform(-pi,pi),(k*r.uniform(.889,1.117),k,k*r.uniform(.914,1.084)))
    # Centre median and outer pavement are distinct lanes on the map.
    flowers=[sakura.cherry(seed,3,'spring',.989,seed%2==0,False) for seed in [24,41,48,83,106]]
    for side in [-1,1]:
        for i in range(15):
            y=i*7.535+2.941+r.uniform(-.66,1.231)
            if abs(y-55.)<4.6 or side<0 and abs(y-18.38)<3.88:continue
            x=(-90.12+.05246*y if side<0 else -73.948+.0461*y)
            tree(r.choice(flowers),'人文路 / 沿街樱花',x+r.uniform(-.398,.311),y,r.uniform(1.393,1.711))
    for x,y in [(-73.,118.866),(-65.528,120.546),(-58.386,121.893),(-53.452,114.3),(-80.652,122.33)]:
        tree(r.choice(flowers),'梅园 / 转角樱花',x,y,r.uniform(.857,1.152))
    for j,x in enumerate([-38,-29,-24,-17,-9.4,7.8,13.2,18.3,25.9]):
        y=max(129.216,128.727+.106*x)+r.uniform(.152,2.515)
        tree(cedar.tree(23+(j%3)*177),'试验所 / 檐前雪松',x,y,r.uniform(.809,1.273))
    for x,y in [(-70.41,203.1),(-65.168,191.371),(-90.727,201.207),(-78.759,208.7),(-47.41,207.24),(-44.633,195.443)]:
        kind=r.choice(['camphor','plane','camphor'])
        tree(garden.tree(kind,r.choice([137,391]),2,'spring',True),'北坡 / 成熟乔木',x,y,r.uniform(1.857,2.41))
    put(g,'坡路 / 青瓦外的白樱和常绿林',where)
def without(x,y):
    a,b,_=local(x,y)
    return (-96.57<a<-58.09 and -25.1<b<114.79) or (-42.<a<33. and 126.<b<141.) or (-94.<a<-39. and 185.<b<216.)
def build(where):
    patch=asset('北坡 / 屋脊与树冠')
    lab(patch);meiyuan(patch);planted(patch);eastbank.build(patch)
    put(patch,'梅园 / 行政楼背后的山坡',where,ORG,AZ)
