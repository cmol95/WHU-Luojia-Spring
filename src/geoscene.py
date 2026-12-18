"""Coordinate-consistent terrain, roads, ancillary buildings and vegetation for the campus-wide views."""
from geo import *
from campus import wg
import mats,garden,cine
from scatter import Grove,catalog
from functools import lru_cache
D=ROOT/'reference'/'geography'/'layout'
NAMES=wg.d['aliases']
YING=['中门楼','西门楼','东门楼','樱园一舍','樱园二舍','樱园三舍','樱园四舍','老文学院','老法学院','老图书馆','w1488493449']
SCI=['老理学院','宋卿体育馆','行政楼','行政楼东北附楼','行政楼西北附楼','行政楼东门塔','行政楼西门塔']
WEST=['万林艺术博物馆','武汉大学图书馆','武汉大学牌楼']
NORTH=['工学部第一教学楼','工学部图书馆','工学部体育馆']
RIDGE=['老樱园食堂','老学生俱乐部']
KINDS=['camphor','plane','sequoia','privet','ginkgo','maple','osmanthus','cypress','photinia','willow']
def ids(labels):return {NAMES.get(t,t) for t in labels}
@lru_cache(maxsize=2)
def source(key):return json.loads((D/(key+'.json')).read_text('utf8'))
@lru_cache(maxsize=1)
def grids():
    far2=np.load(D/'beyond.npz')
    return [(np.array(r['z'],'f'),r['step'],r['x0'],r['y0']) for r in [wg.grid,wg.far]]+[(far2['z'],25.,-7350.,-7350.)]
@lru_cache(maxsize=1)
def shore():
    data=np.load(D/'shore.npz')
    return data['z'],data['trees'],data['xy0']
def shorefix(x,y):
    z,_,(x0,y0,dx)=shore()
    a=(x-x0)/dx;b=(y-y0)/dx
    h,w=z.shape
    i=np.clip(a.astype(int),0,w-2);j=np.clip(b.astype(int),0,h-2)
    u=np.clip(a-i,0,1);v0=np.clip(b-j,0,1)
    return np.where((a>=0)&(b>=0)&(a<w-1)&(b<h-1),(z[j,i]*(1-u)+z[j,i+1]*u)*(1-v0)+(z[j+1,i]*(1-u)+z[j+1,i+1]*u)*v0,0.)
def smoothv(t):return np.square(np.clip(t,0,1))*(3-2*np.clip(t,0,1))
def altitude(x,y):
    a,b=np.broadcast_arrays(np.asarray(x,dtype=np.float64),np.asarray(y,dtype=np.float64))
    old=None
    for arr,sp,x0,y0 in grids()[::-1]:
        X=(a-x0)/sp;Y=(b-y0)/sp
        h,w=arr.shape
        ix=np.clip(X.astype(int),0,w-2);iy=np.clip(Y.astype(int),0,h-2)
        u=np.clip(X-ix,0,1);v=np.clip(Y-iy,0,1)
        z=(arr[iy,ix]*(1-u)+arr[iy,ix+1]*u)*(1-v)+(arr[iy+1,ix]*(1-u)+arr[iy+1,ix+1]*u)*v
        if old is None:old=z
        else:
            weight=smoothv(np.minimum(np.minimum(X,w-1-X),np.minimum(Y,h-1-Y))*sp/57.)
            old+=weight*(z-old)
    return old+shorefix(a,b)
def plate(X,Y,x0,x1,y0,y1,fade=6):
    return smoothv(np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y))/fade+1)
def low_terrain(X,Y,z):
    # Keep the DEM under the dressed face of the slope and below the walkable planes.
    z=np.where(np.isfinite(z),z,-29.)
    w=plate(X,Y,-108.25,105.8,10.36,50.131,6)
    floor=np.interp(Y,[5.,13.,21.,36.,46.,51.],[-.28,.63,2.21,6.12,10.,14.48])
    z=np.minimum(z,z*(1-w)+floor*w)
    low=plate(X,Y,-106,112,49.1,115,7)
    z=np.minimum(z,z*(1-low)+14.989*low)
    # Downhill side of the club refectory is below the upper floor: shorten the datum towards the west.
    west=plate(X,Y,-190,-100.54,48.175,99.,5.)
    return np.minimum(z,z*(1-west)+11.741*west)
def skip_hill(x,y):return (-107<x<106 and 8.9<y<56.72) or (-113<x<120 and 56.36<=y<121.512)
def production_ground(x,y):
    if -113<x<114 and 49<y<115:return min(wg.height(x,y),14.987)
    return wg.height(x,y)
def terrain_mat():
    if 'campus_land' in mats.CACHE:return
    m,n=mats.make('珞珈 / 地被与土壤','617134')
    p=n.coord('World')
    h=n.noise(p,.034,5,.59,.62)
    c=n.mix('4d5236','899348',n.ramp(h,.26,.746))
    f=n.noise(p,.753,3,.637,.18);c=n.tint(c,n.mix('848770','dfdfa9',f),.457)
    bump=n.bump(f,.123,.629)
    n.output(n.pbr(c,.868,0,bump))
    mats.define('campus_land',m)
class Surface:
    """Drape points on the two triangles of each actually drawn terrain cell."""
    def __init__(self,x,y,z):
        self.x=x;self.y=y;self.z=z
    def floor(self,points):
        x,y=points[:,0],points[:,1]
        col=np.searchsorted(self.x,x,'right').clip(1,len(self.x)-1)-1
        row=np.searchsorted(self.y,y,'right').clip(1,len(self.y)-1)-1
        u=(x-self.x[col])/(self.x[col+1]-self.x[col])
        t=(y-self.y[row])/(self.y[row+1]-self.y[row])
        z=self.z
        q=np.minimum(u,t)
        height=(1.-np.maximum(u,t))*z[row,col]+(u-q)*z[row,col+1]+q*z[row+1,col+1]+(t-q)*z[row+1,col]
        return np.where((u<0)|(u>1)|(t<0)|(t>1),points[:,2],height)
def ground(where,center=(0,0),span=6550,res=5,detail=1020,adjust=low_terrain,mat='campus_land',pond=True,as_surface=False):
    terrain_mat()
    x0=round(center[0]/res)*res;y0=round(center[1]/res)*res
    def axis(v0):
        t=[0];off=0
        while off<span:
            off+=res if off<detail else max(8,res) if off<1690 else max(15,res) if off<2025 else max(30,res) if off<3600 else max(55,res)
            t.append(off)
        return v0+np.asarray([-x for x in t[:0:-1]]+t)
    x=axis(x0);y=axis(y0)
    X,Y=np.meshgrid(x,y)
    z=altitude(X,Y)
    if adjust:z=adjust(X,Y,z)
    m=bpy.data.meshes.new('校园 / 高程网格')
    points=np.stack((X,Y,z),-1).reshape(-1,3).astype('f')
    n=len(x);a=np.arange(n*n).reshape(n,n)[:-1,:-1].ravel()
    ff=np.stack([a,a+1,a+1+n,a+n],1)
    m.from_pydata(points.tolist(),[],ff.tolist())
    m.materials.append(mats.get(mat))
    m.polygons.foreach_set('use_smooth',np.ones(len(ff),np.bool_))
    m.update()
    ob=put(m,'珞珈 / 高程地表',where)
    ob['内区间距']=res;ob['主轴旋转']=12.75;ob['地形数据']='Copernicus DEM GLO-30 / OpenStreetMap contributors / terrace corrections'
    if pond:
        p0=wg.places['落英湖']['xy']
        g=Mesh();g.face(('#325958',.195),[v(*t,wg.pond) for t in p0[:-1]])
        g.done('落英湖 / 局部水位',where)
    return Surface(x,y,z) if as_surface else ob
def lakeflat(where,span=7550,z=None,ripples=False):
    if ripples and 'far_lake' not in mats.CACHE:
        m,n=mats.make('东湖 / 湖湾的风纹','536b68')
        w=n.coord('World')
        gusts=n.ramp(n.noise(n.scale(w,(.0063,.0118,.001)),1.,4,.608,.571),.321,.705)
        line=n.noise(n.scale(w,(.017,.083,.008)),1.,3,.571,.542)
        fine=n.noise(n.scale(w,(.119,.842,.071)),1.06,3,.664,.228)
        long_normal=n.bump(line,.22,.43)
        bump=n.bump(fine,.132,.649,long_normal)
        c=n.mix('2e4641','355653',gusts)
        c=n.tint(c,n.mix('c3d7dd','ffffff',line),.554)
        rough=n.add(.152,n.mul(gusts,.137))
        n.output(n.pbr(c,rough,.083,bump,**{'IOR':1.332,'Coat Weight':.602,'Coat Roughness':n.add(.084,n.mul(.165, gusts))}))
        mats.define('far_lake',m)
    if 'far_lake' not in mats.CACHE:
        m,n=mats.make('东湖 / 远水','435e69')
        v0=n.scale(n.coord('World'),(.226,.594,1))
        h=n.noise(v0,1.058,4,.576,.15)
        b=n.bump(h,.155,.72)
        n.output(n.pbr('365655',.237,.123,b,**{'Coat Weight':.692,'Coat Roughness':.162}))
        mats.define('far_lake',m)
    z=wg.water if z is None else z
    g=Mesh();g.face('far_lake',[(-span,-span,z),(span,-span,z),(span,span,z),(-span,span,z)])
    return g.done('东湖 / 岸线以下',where)
def townmat(night=False):
    if 'villages' in mats.CACHE:return
    m,n=mats.make('建筑 / 按层数及开间生成窗带','bca68f')
    u,v,w=n.split(n.coord('UV'))
    def frame(a):
        r=n.math('FRACT',a)
        return n.math('ABSOLUTE',n.add(r,-.50))
    x=frame(u);z=frame(v)
    def lt(a,b):return n.math('LESS_THAN',a,b)
    def gt(a,b):return n.math('GREATER_THAN',a,b)
    noise=n.noise(n.coord('World'),.109,2,.6)
    border=n.mul(lt(x,.349),lt(z,.328))
    hole=n.mul(lt(x,.312),lt(z,.296))
    glass=n.mul(hole,n.mul(gt(x,.012),gt(n.math('ABSOLUTE',n.add(n.math('FRACT',v),-.674)),.008)))
    wall=n.tint(n.tintattr(),n.mix('aa9d91','fffef4',noise),.519)
    wall=n.mix(wall,'eee4d2',gt(z,.482))
    frame_col=n.mix(wall,'6c6559',border)
    col=n.mix(frame_col,n.mix('1d2e34','84908b',noise),glass)
    f=gt(n.noise(n.coord('World'),.047,1,.43),.586)
    lit=n.mul(glass,f)
    n.output(n.pbr(col,n.add(.691,n.mul(glass,-.45)),n.mul(.331,glass),**{'Emission Color':'ffc077','Emission Strength':n.mul(lit,1.92 if night else .028)}))
    mats.define('villages',m)
    mats.define('blindwall',mats.plain('屋檐 / 投影线','81796c',.613))
TINTS=['e9e0cd','c4b4a1','b8b7af','d1c1a9','c6b595','d9d9c9','b99585','babbb3']
def buildings(where,origin=(0,0),radius=5500,skip=(),accept=None,night=False,detail=533,dress=True):
    townmat(night);ignore=ids(skip)
    g=Mesh();base=Mesh();trim=Mesh()
    r=random.Random(5673);count=0;tagged=0
    for key,x,y,z,H,levels,k,roof,far,evidence,pts,ends,faces in source('city')['buildings']:
        if key in ignore:continue
        d=math.hypot(x-origin[0],y-origin[1])
        if d>radius or (accept and not accept(x,y,d)):continue
        count+=1;tagged+=int(evidence>0)
        if key=='w1485862587' and not evidence:levels=2;H=11.64 # Sports hall, clear height inferred
        va=[v(a,b,z+H) for a,b in pts]
        near=d<detail and not far
        start=base.points(va)
        tile='tile' if roof==1 else '#775545' if roof==2 else ['#928b7a','#847d72','#999a91','#a39f91','#948d80','#949687'][k%6]
        for tri in faces:base.f(tile,(start+j for j in tri))
        color=V(shade(TINTS[k]))*r.uniform(.833,1.104)
        old=0
        for end in ends:
            for j in range(old,end):
                a=va[j];b=va[old if j==end-1 else j+1]
                ln=(b-a).length
                if ln<.014:continue
                height=H+max(5.,.41*H if H<15 else 6.)
                if near:
                    try:height=max(height,z+H-min(wg.height(a.x,a.y),wg.height(b.x,b.y))+1.17)
                    except:pass
                low=height-H
                if ln<1.945 or roof==3:
                    base.face('#c7bcaa',[a-Z*height,b-Z*height,b,a])
                else:
                    span=round(ln/(3.342 if k%3 else 4.051)) or 1
                    j0=g.points([a-Z*H,b-Z*H,b,a])
                    g.f('villages',range(j0,j0+4));g.colors.extend([color]*4)
                    g.uv.extend([(0.,.0),(span,.0),(span,levels),(0,levels)])
                    base.face('#8f8773',[a-Z*height,b-Z*height,b-Z*H,a-Z*H])
                if near and dress:
                    tangent=(b-a).normalized();norm=tangent.cross(Z)
                    trim.beam('granite',a+norm*.07+Z*.034,b+norm*.07+Z*.034,.23,.186)
                    if ln>2.99 and d<detail*.47:
                        for level in range(levels):
                            u=Z*(H*(level+.764)/max(1,levels))
                            trim.beam('limestone',a+norm*.109-u,b+norm*.109-u,.196,.141)
                    if ln>15 and j%3==0:
                        at=(a+b)*.5-norm*2.326+Z*.844
                        trim.box('cement',at,(3.354,2.248,1.706),atan2(tangent.y,tangent.x))
                        trim.box('base_stone',at+Z*.934,(3.619,2.425,.184),atan2(tangent.y,tangent.x))
            old=end
    for a,t in [(g,'附属楼与远城 / 窗带'),(base,'附属楼与远城 / 屋顶、基座'),(trim,'楼檐 / 中景细节')]:
        if a.faces:a.done(t,where)
    where['建筑轮廓']=count;where['有高度或层数标记']=tagged
    return count


@lru_cache(maxsize=1)
def canopies():return np.load(D/'canopy.npz')['data']
def population(where,center=(0,0),span=2500,accept=None,season='spring',cut=None,lod2=0,lod3=62,lod4=268,wind=False,density=1.,seed=7147,level3=True,priority=None,rescale=None,packs=False,surface=None):
    rows=canopies();r=random.Random(seed)
    dist=np.sqrt((rows[:,0]-center[0])**2+(rows[:,1]-center[1])**2)
    mask=dist<=span
    groups={};variants={};trees={};logs=[0]*6
    subset=rows[mask]
    if surface is not None:
        subset[:,2]=np.minimum(subset[:,2],surface.floor(subset))
        gaps=np.maximum(0.,rows[mask,2]-subset[:,2])
        where['贴地调整超过25厘米']=int((gaps>.25).sum())
        where['最大贴地量']=float(gaps.max(initial=0))
    for row,dist0 in zip(subset,dist[mask]):
        x,y,z,i,k,theta,num=row.tolist();i=int(i);d=float(dist0);num=int(num)
        if cut and cut(x,y) or accept and not accept(x,y,d):continue
        if density<1 and r.random()>density:continue
        lod=2 if d<lod2 else 3 if d<lod3 and level3 else 4 if d<lod4 else 5
        kind=KINDS[i]
        if d>690 and kind in ('privet','photinia','willow'):kind='camphor' if i!=8 else 'maple'
        if d>810 and num%4==0 and d>1330:continue
        if d>1307 and num%2:continue
        if lod<=3 and kind in ('sequoia','cypress') and d>124:lod=4
        if priority is not None:lod=priority(x,y,z,kind,k,lod)
        if lod>=4 and kind in ('privet','photinia','osmanthus'):k*=.824
        if rescale is not None:k*=rescale(x,y,kind,k)
        var=(kind,lod,num%(2 if lod==5 else 3 if lod==4 else 1))
        if var not in variants:
            variants[var]=len(trees)
            trees[var]=(garden._tree(kind,31+var[2]*71+i*23,lod,season,wind and lod<=2,packs=True)
                        if packs and lod in (2,3) else garden.tree(kind,31+var[2]*71+i*23,lod,season,wind and lod<=2))
        logs[lod]+=1
        sz=k*(.82 if kind=='sequoia' else 1.)
        groups.setdefault(lod,[]).append((v(x,y,z-.172),theta,(k,k*r.uniform(.877,1.148),sz*r.uniform(.838,1.159)),variants[var]))
    if trees:
        lib=catalog('校园树库 / '+where.name,list(trees.values()))
        for level,plants in groups.items():
            g=Grove('树林 / '+where.name+' L'+str(level),lib)
            for p,t,s,j in plants:g.add(p,t,s,j)
            ob=g.done(where);ob['LOD']=level
    print('CANOPY L2-5',logs[2:]);return logs
def outerwood(where,seed=733,sector=None,span=4700):
    # Patchy transition beyond mapped parcels. Mask the lake and occupied grid squares.
    r=np.random.default_rng(seed)
    X,Y=np.meshgrid(np.arange(-span,span,20.),np.arange(-span,span,20.))
    X+=r.uniform(-7,7,X.shape);Y+=r.uniform(-7,7,Y.shape)
    sel=((X< -1695)|(X>1415)|(Y< -1092)|(Y>1010))&(X*X+Y*Y<span*span)
    sel&=(r.random(X.shape)<.47+.13*np.sin(X*.017)*np.cos(Y*.021))
    X,Y=X[sel],Y[sel]
    z=altitude(X,Y);sel=(z>wg.water+1.31)&(z<150.)
    X,Y,z=[i[sel] for i in (X,Y,z)]
    lib=catalog('林相 / 远郊', [garden.tree('camphor' if j%2 else 'plane',j+129,5,'spring',False) for j in range(4)])
    instances=Grove('湖外 / 林冠',lib)
    for x0,y0,z0 in zip(X.tolist(),Y.tolist(),z.tolist()):
        if sector and not sector(x0,y0,math.hypot(x0,y0)):continue
        k=r.uniform(1.14,3.029)
        instances.add((x0,y0,z0-1.274),float(r.uniform(0,6.28)),(k,k,k*.672),int(r.integers(0,4)))
    for x0,y0,z0,k in shore()[1].tolist():
        d=math.hypot(x0,y0)
        if d>span or (sector and not sector(x0,y0,d)):continue
        instances.add((x0,y0,z0-1.638),float(r.uniform(0,6.28)),(k,k,k*.733),int(r.integers(0,4)))
    instances.done(where)
def path(xys,step=3.,fn=wg.height):
    pts=[]
    for a,b in zip(xys,xys[1:]):
        a,b=V(a),V(b);t=(b-a).length
        if t<.012:continue
        n=ceil(t/step)
        for j in range(n):
            p=mix(a,b,j/n)
            try:z=fn(*p)
            except ValueError:continue
            pts.append(v(*p,z))
    if len(pts):
        try:pts.append(v(*xys[-1],fn(*xys[-1])))
        except ValueError:pass
    return pts
def normal_edges(pts):
    end=len(pts)-1
    direction=[(Z.cross(p-q)).normalized() for p,q in zip(pts[1:],pts[:-1])]
    for j,p in enumerate(pts):
        a=direction[max(0,j-1)];b=direction[min(end-1,j)]
        t=(a+b).normalized()
        if t.length<.05:t=b
        yield p,t/min(1,max(.679,t.dot(b)))
def strip(g,pts,width,mat,off=.1,thick=.261,fn=wg.height,edges=False,paint=False):
    if len(pts)<2:return
    a=[];b=[]
    for p,t in normal_edges(pts):
        for sign,line in [(1,a),(-1,b)]:
            x,y,_=p+sign*t*width*.5
            try:z=fn(x,y)
            except (ValueError,TypeError):z=p.z
            line.append(v(x,y,z+off))
    g.grid(mat,[b,[p+Z*off for p in pts],a],sm=True)
    if thick:
        for s in (a,b):
            g.grid(mat,[s,[p-Z*thick for p in s]],sm=False,flip=s is b)
    if edges:
        for s,i in [(a,.96),(b,.04)]:
            l=[mix(p,q,i)+Z*.044 for p,q in zip(b,a)]
            g.grid('limestone',[[p+Z*.045 for p in s],l],sm=False)
            g.grid('granite',[s,[p+Z*.045 for p in s]],sm=False)
    if paint:
        g.grid('#d7cfae',[[mix(p,q,.5+u/width)+Z*.009 for p,q in zip(a,b)] for u in (-.063,.063)],sm=False)
def roads(where,origin=(0,0),radius=1440.,skip=(),exclude=None,height=wg.height,detail=267.,accept=None,sports=True):
    area=source('transport');r=random.Random(133)
    g=Mesh();count=0;omit=ids(skip)
    for key,kind,w in area['roads']:
        if key in omit:continue
        e=wg.objects[key];x,y=e['center']
        ds=math.hypot(x-origin[0],y-origin[1])
        if ds>radius or (accept and not accept(x,y,ds)):continue
        if exclude and exclude(x,y):continue
        pts=path(e['xy'],1.469 if ds<detail else 4.,height)
        if len(pts)<2:continue
        count+=1
        if kind==2 and ds<detail and abs(pts[-1].z-pts[0].z)>.369:
            for p,q in zip(pts,pts[1:]):
                n=max(1,round(abs(q.z-p.z)/.162))
                a=q-p;ang=atan2(a.y,a.x);ln=sqrt(a.x**2+a.y**2)
                for j in range(n):
                    c=mix(p,q,(j+.5)/n)
                    g.box('step',c-Z*.093,(ln/n+.011,w,.452),ang)
            continue
        m=['road' if ds<detail else '#6e6c61','#aaa492','#a0947e','#605f59'][kind]
        strip(g,pts,w,m,.134+(2-kind)*.023+r.random()*.018,fn=height,edges=ds<detail and kind in (0,3),paint=kind==3)
    if sports:
        for key,pts,ends,ff in area['fields']:
            if key in omit:continue
            e=wg.objects[key];x,y=e['center'];u=e['tags'].get('sport')
            if e.get('name')=='凌波门游泳池' or (exclude and exclude(x,y)):continue
            ds=math.hypot(x-origin[0],y-origin[1])
            if ds>radius or accept and not accept(x,y,ds):continue
            m={'soccer':'#577547','basketball':'#97776b','tennis':'#488077','running':'#ac5e50'}.get(u,'#647d69')
            if e['tags'].get('leisure')=='swimming_pool':m='#5eabb1'
            try:P=g.points([v(a,b,height(a,b)+.147) for a,b in pts])
            except ValueError:continue
            for face in ff:g.f(m,[P+j for j in face])
    where['道路分段']=count
    if g.faces:g.done('路网 / 车道、坡路与步道',where)
    print('ROADS',count)
