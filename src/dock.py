"""Former open-air swimming stage and two rings, looking toward Lingbo Gate.
Coordinates in metres. Local y is the long axis going into the lake."""
from geo import *
from campus import wg
import mats
tie=json.loads((ROOT/'reference/geography/lake_cameras.json').read_text('utf8'))
P=V(tie['origin_xyz']);A=radians(tie['rotation_deg']);Q0=rotz(A);C,S=cos(A),sin(A)
D=1.215;K=1.536;END=35.508;DX=.063
U=(-83.67,-51.709,.198,51.987,81.82)
INNER=.351;OUT=26.043
B=.997;M=2.395;J=1.748;W=5.796
def world(x,y,z=0):return P+Q0@v(x,y,z)
def uv(x,y):
    a=x-P.x;b=y-P.y
    return C*a+S*b,C*b-S*a
def footprint(key):
    a=np.array(wg.objects.get(key,wg.places.get(key))['xy'])
    return np.column_stack(uv(a[:,0],a[:,1]))
def scene(where,name='凌波门 / 内外栈道'):
    data=asset(name+' · 原点')
    ob=put(data,name,where,P,A)
    ob['资料']='reference/geography/lake_cameras.json'
    return data
def patina():
    # coordinate is local metres even under the collection instance
    m,n=mats.make('水尺 / 白色混凝土与藻痕','d7ddd7')
    p=n.coord();z=n.split(p)[2]
    grain=n.noise(p,32,4,.548)
    b=n.noise(n.scale(p,(3.7,3.7,.67)),1.75,4,.62)
    ring=n.add(z,n.add(n.mul(grain,.109),n.mul(b,.14)))
    tone=n.mix('474832','89907a',n.ramp(ring,.207,.319))
    tone=n.mix(tone,'d4d5c9',n.ramp(ring,.358,.545))
    fade=n.noise(p,5.116,6,.672,.08)
    tone=n.tint(tone,n.mix((.43,.471,.419),(1.174,1.132,1.08),n.ramp(n.add(grain,b),.592,1.206)))
    weather=n.ramp(fade,.622,.805)
    shade=n.mix(tone,'889086',weather)
    bump=n.bump(grain,.00185,.651,n.bump(fade,.0024,.438))
    n.output(n.pbr(shade,n.ramp(ring,.203,.846,.254,.726),nrm=bump,**{'Coat Weight':n.ramp(ring,.49,.68,.328,.018)}))
    return m
def build(where):
    deck=scene(where)
    op=Mesh();pl=Mesh();rails=Mesh()
    m=patina()
    surf=mats.scanned('水磨水泥 / 暖黄','concrete_floor_worn_02','eda45c',1.73,.597,.00126,False,False,1.824,.339)
    strip=mats.aged('修补过的水泥边','e4e3d7',.48,.0019,.04)
    def run(a,b,width,n,twins=False,s0=0,s1=0,mat=surf,z=D,thick=.207):
        a,b=V(a).to_3d(),V(b).to_3d()
        u=(b-a).normalized();p=v(-u.y,u.x);angle=atan2(u.y,u.x)
        a+=u*s0;b-=u*s1;span=(b-a).length
        op.box(m,(a+b)*.5+Z*(z-thick*.5-.026),(span,width,thick-.049),angle)
        for i in range(n):
            pt=a.lerp(b,(i+.5)/n)
            # A scored, ochre, wood-grain concrete course on the white old beam.
            divisions=max(3,round(span/n/.253))
            unitstep=span/n/divisions
            op.box(strip,pt+Z*(z-.041),(span/n-.008,width-.076,.07),angle)
            for j in range(divisions):
                pu=pt+u*((j-(divisions-1)*.5)*unitstep)
                op.box(mat,pu+Z*(z-.012),(unitstep-.003,width-.077,.024),angle)
            for sign in (-1,1):
                op.box(strip,pt+Z*(z-.032)+p*sign*(width*.5-.018),(span/n-.0057,.04,.062),angle)
        offs=[-.34*width,.34*width] if twins else [0.]
        for i in range(n+1):
            if (i==n and s1>=.2 or i==0 and s0>=.2):continue
            pt=a.lerp(b,i/n)+u*(.185 if i==0 else -.185 if i==n else 0)
            for off in offs:
                col=pt+p*off
                pl.box(m,col+Z*((z-.182-2.5)*.5),(.272,.263 if twins else .304,z+2.5-.182),angle)
                pl.box(m,col+Z*(z-.276),(.341,.336,.144),angle)
            if twins:
                pl.box(m,pt+Z*(z-.234),(.294,width-.145,.186),angle)
                if min(abs(pt.x-a0) for a0 in U[1:4])<.734 and min(abs(pt.y-a0) for a0 in (INNER,OUT))<.993:
                    pl.box(m,pt+Z*.111,(.174,width*.683,.126),angle)
    # Avoid coincident top faces at each T. The outer ring overhangs its columns.
    run((U[0]-B*.5,INNER),(U[4]+B*.5,INNER),B,55)
    run((U[0],-25.54),(U[0],INNER),B,8,s1=B*.5)
    run((U[4],-36.076),(U[4],INNER),B,12,s1=B*.5)
    run((U[1]-J*.5,OUT),(U[3]+J*.5,OUT),J,35,True)
    for u in U[1:4:2]:run((u,INNER),(u,OUT),J,8,True,s0=B*.5,s1=J*.5)
    run((U[2],-23.55),(U[2],INNER),M,8,True,s1=B*.5)
    run((U[2],INNER),(U[2],OUT),M,8,True,s0=B*.5,s1=J*.5)
    # Wider middle landing at the former pool and a two-riser threshold.
    head=Mesh();front=OUT+J*.5+.39
    for i in range(3):
        x=DX+W*(i-1)/3
        for j in range(4):
            t=(END-front)/4
            y=front+(j+.5)*t
            for j0 in range(9):
                head.box(surf,(x,y+(j0-4)*t/9,K-.033),(W/3-.0045,t/9-.0045,.066))
            head.box(m,(x,y,K-.16),(W/3-.0028,t-.0028,.196))
    for u in (DX-W*.5+.192,DX,DX+W*.5-.192):
        for y in [front+.21,front+.354*(END-front),front+.651*(END-front),END-.219]:
            pl.box(m,(u,y,K*.5-1.015),(.351,.356,K+1.79))
            pl.box(m,(u,y,K-.298),(.411,.425,.169))
    for y in [front+.21,front+.354*(END-front),front+.651*(END-front),END-.219]:
        pl.box(m,(DX,y,K-.301),(W-.201,.284,.176))
    op.box(m,(DX,front-.195,D-.026),(W-.036,.39,.37))
    op.box(surf,(DX,front-.195,D+.145),(W-.034,.38,.03))
    for i in (-1,1):
        end=OUT+J*.5+.002
        pl.box(m,(DX+i*1.47,end,-.7325),(.352,.379,3.535))
    # Iron swim ladders with curved rails and anti-slip rungs.
    inox=('696461',.273,.77)
    def ladder(x,y,yaw):
        q=rotz(yaw);p0=v(x,y,D)
        def point(*coords):return p0+q@v(*coords)
        for sign in (-.287,.287):
            pts=[point(sign,-.22,.012),point(sign,-.13,.019),point(sign,0,.016),point(sign,.111,-.009),point(sign,.16,-.064),point(sign,.196,-.182),point(sign,.203,-1.94)]
            rails.tube(inox,curve(pts,4),.022,12)
            for Y0 in (-.184,-.079):
                pt=point(sign,Y0,.003)
                rails.cylinder(inox,pt,pt+Z*.053,.036,12)
        for i in range(7):
            h=-.181-.288*i
            rails.cylinder(inox,point(-.29,.2,h),point(.29,.2,h),.0228,10)
    # Light swimming hand rail, running along the outside of the three posts by a ladder.
    for x in (-48.7,-38.15,-13.59,-3.92,17.661,36.89):
        ladder(x,OUT+J*.5,0)
        a0=U[1]-J*.5;dx=(U[3]+J*.5-a0)/35
        k0=min(34,max(1,round((x-a0)/dx)))
        def pt(k):return v(a0+dx*k+(.185 if k==0 else -.185 if k==35 else 0),OUT+J*.34+.148,.111)
        rails.cylinder(inox,pt(k0-1)-X*.071,pt(k0+1)+X*.071,.027,14)
        for k in range(k0-1,k0+2):
            rails.cylinder(inox,pt(k)-Y*.042,pt(k)+Y*.033,.044,14)
    for x in (-44.2,-13.29,12.73,42.619):ladder(x,INNER-B*.5,pi)
    for x in U[1],U[3]:ladder(x-J*.5,13.968,pi/2)
    rings=Mesh()
    def buoy(x,y,z,axis):
        pt=v(x,y,z);n=V(axis).normalized()
        red=('e5532d',.475)
        rings.ring(red,pt,n,.316,.071,54,11)
        rings.ring('oak',pt,n,.4,.008,52,7)
        a=X if abs(n.x)<.9 else Y;a=n.cross(a).normalized();b=n.cross(a)
        for j in range(4):
            sj=.247+pi*.5*j
            rings.tube('paint',[pt+.316*(a*cos(t)+b*sin(t)) for t in np.linspace(sj-.155,sj+.155,7)],.0723,12)
    buoy(U[1]-.481,OUT+.492,.163,(.47,.34,1))
    buoy(U[3]+.827,OUT-.31,.775,(1,-.225,.22))
    buoy(DX+W*.5+.108,front+.65,K-.44,(1,.07,-.08))
    buoy(-83.67,.928,.82,(0,1,-.19))
    op.done('原色水泥栈道 / 面层与伸缩缝',deck,edge=.0043)
    pl.done('水下 / 方柱与承梁',deck,edge=.0094)
    head.done('旧泳台 / 外伸 8.59 米',deck,edge=.006)
    rails.done('铁梯 / 弯管扶手',deck)
    rings.done('救生圈',deck)
    return deck
