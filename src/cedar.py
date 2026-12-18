"""Mature spreading cedar for the central view across the old stadium.
Long thin leaders crook down at the ends. Rosettes grow around two-year-old spurs."""
from geo import *
from functools import lru_cache
from scatter import Grove,catalog
from sakura import col,store_colors,trunk_surface,pad
import garden
NEEDLES=['536747','3f553a','445644','69734a','365537','374d35','435e42','546947']
def spur(seed):
    r=random.Random(seed);g=Mesh()
    # X runs along the mass of the branch, Y spans the lateral twigs.
    c=garden.tint(r,NEEDLES);length=r.uniform(.593,.864);fall=-r.uniform(.181,.418)
    stalk=[v(length*t,r.uniform(-.026,.026),fall*t*t+.078*sin(3.81*t))for t in np.linspace(0,1,7)]
    stalk[0]=v();g.tube('twig',stalk,[.009,.007,.006,.005,.0034,.0022,.0012],6)
    for j in range(14):
        sign=(-1 if j%2 else 1)
        t=(j+.4)/14
        root=arc(stalk,t)
        w=r.uniform(.201,.432)*(1.-.561*t*t)
        d=v(.61+r.uniform(-.31,.43),sign,r.uniform(-.16,.59)).normalized()
        mid=root+d*.59*w+Z*.041
        tip=root+d*w-Z*r.uniform(.018,.14)
        shoot=[root,mid,tip]
        g.tube('twig',shoot,[.00284,.00189,.00094],4,caps=False)
        for k in range(10):
            pt=arc(shoot,(k+.537)/10)
            u=Z.cross(d).normalized();axis=d.cross(u)
            tone=c*r.uniform(.859,1.286)
            if k>7:tone=tone.lerp(col('97a874'),.211)
            # A narrow folded blade on each side of the rosette. Separate silhouettes.
            for i in range(11):
                a=tau*(i+.424*k)/11;v1=cos(a)*u+sin(a)*axis
                branch=(v1+r.uniform(.215,1.23)*d+Z*.121).normalized()
                side=d.cross(v1)*r.uniform(.0022,.0046)
                ln=r.uniform(.037,.069);h=pt+branch*ln
                idx=len(g.verts)
                g.points([pt-side*.36,pt+side*.36,pt+branch*(.537*ln)+side,h,pt+branch*(.61*ln)-side])
                g.f('leaf',[idx,idx+1,idx+2,idx+3,idx+4],True)
                store_colors(g,idx,[tone*.416,tone*.519,tone*1.167,tone*1.284,tone*.843])
    pad(g);return g
@lru_cache(None)
def sprays():
    return catalog('雪松 / 小枝和簇生针叶',[spur(422+i*783)for i in range(9)])
@lru_cache(None)
def tree(seed=31):
    r=random.Random(seed)
    obj=asset('雪松 / 披垂与平展 '+str(seed))
    g=Mesh();inst=Grove('雪松 / 当年及二年枝',sprays(),.035,1.6)
    def woody(pts,r1,r2,level=2):
        trunk_surface(g,r,pts,r1,r2,level,wood='camphor')
    trunk=[v(),v(.06,.09,.64),v(-.145,.021,2.127),v(-.22,-.07,3.86),v(-.16,-.17,5.613),
        v(-.072,-.016,7.461),v(-.261,.233,9.184),v(-.387,.228,10.543),v(-.258,.442,11.892),
        v(-.391,.513,13.482),v(-.427,.598,14.34),v(-.337,.655,14.971)]
    trunk[0].z=-.342
    woody(trunk,.412,.024)
    angle=r.random()*tau
    for idx in range(65):
        angle+=r.uniform(1.843,2.693)
        a=angle;d=polar(a);side=Z.cross(d)
        j=(5*(idx//5)+r.random()*1.088)/64;t=.196+j*.799
        p=arc(trunk,t)
        rise=r.uniform(-.047,.481)+.476*j+.243*sin(1.581*(idx//5))
        reach=(2.128+3.612*(1.-j**1.53))*r.uniform(.701,1.203)
        if idx>54:reach*=mix(1.,.209,(idx-54)/11)
        dip=r.uniform(-.991,.443)*(1.-j*.66)
        path=[]
        for k in range(9):
            u=k/8
            q=p+d*reach*u+side*(.216*sin(u*3.81)+r.uniform(-.159,.161)*u)
            q.z+=rise*sqrt(u)+dip*u*u+.173*sin(4.581*u)+r.uniform(-.13,.13)*u
            path.append(q)
        woody(path,.078*(1-j*.724),.008)
        for k in range(13):
            u=(k+.097+r.random()*.493)/13
            root=arc(path,.218+.78*u)
            s=1 if k%2 else -1
            out=Q(Z,s*r.uniform(.378,1.628))@d
            ln=reach**.54*r.uniform(.193,.697)*(1.-u*.441)
            axis=out+v(0,0,r.uniform(-.314,.199))
            shift=axis*ln;tip=root+shift-Z*r.uniform(.08,.366)
            path2=[root,root+shift*.426+Z*.061,root+shift*.729+Z*.094,tip]
            woody(path2,.019,.003,3)
            for h in range(4):
                at=arc(path2,[.14,.564,.799,.913][h])
                orient=a+.39*s+r.uniform(-.992,.964)
                q=rotz(orient)@Q(Y,r.uniform(-.387,.176))@Q(X,r.uniform(-.41,.405))
                inst.add(at,q,r.uniform(.741,1.496),r.randrange(9))
    g.done('雪松 / 干与轮生大枝',obj);inst.done(obj)
    return obj
