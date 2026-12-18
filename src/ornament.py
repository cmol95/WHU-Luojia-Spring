"""Stone panels, wooden casements, library railings and exterior ornaments.
Local elevations face -Y. All sizes are in metres."""
from geo import *
from functools import lru_cache
def framed(g,m,c,size,width=.08,depth=.07):
    x,y,z=c;w,h=size
    g.box(m,(x-w*.5+width*.5,y,z),(width,depth,h))
    g.box(m,(x+w*.5-width*.5,y,z),(width,depth,h))
    g.box(m,(x,y,z-h*.5+width*.5),(w-2*width,depth,width))
    g.box(m,(x,y,z+h*.5-width*.5),(w-2*width,depth,width))
def panel(g,m,x0,x1,y,z0,z1,holes=(),d=.3):
    # Wall with real through openings. Any overlaps are merged in a strip.
    xx=sorted(set([x0,x1]+[clamp(w,x0,x1) for h in holes for w in h[:2]]))
    for u,w in zip(xx,xx[1:]):
        if w-u<1e-5:continue
        old=z0
        for i,j,b,t in sorted(holes,key=lambda t:t[2]):
            if i<(u+w)*.5<j:
                if b>old:g.block(m,u,w,y,y+d,old,min(z1,b))
                old=max(t,old)
                if old>z1:break
        if old<z1:g.block(m,u,w,y,y+d,old,z1)
def blocks(g,m,x0,x1,y,z0,z1,holes=(),dx=1.24,dz=.61,gap=.008,depth=.095,seed=15,seams=True):
    """Chisel-cut ashlar, visible mortar and slight variation in weathering."""
    r=random.Random(seed)
    nx=max(1,round((x1-x0)/dx));nz=max(1,round((z1-z0)/dz))
    dx=(x1-x0)/nx;dz=(z1-z0)/nz
    if seams:panel(g,'base_stone',x0,x1,y+.019,z0,z1,holes,depth+.075)
    for j in range(nz):
        z=z0+j*dz
        for i in range(nx+(j&1)):
            l=x0+(i-(j&1)*.5)*dx
            left=max(l,x0);right=min(l+dx,x1)
            fringes=[(left,right,z,z+dz)]
            for a,b,c,d in holes:
                if a>=right or b<=left or c>=z+dz or d<=z:continue
                result=[]
                for l1,r1,bot,top in fringes:
                    if a>=r1 or b<=l1 or c>=top or d<=bot:
                        result.append((l1,r1,bot,top));continue
                    if l1<a:result.append((l1,a,bot,top))
                    if r1>b:result.append((b,r1,bot,top))
                    if bot<c:result.append((max(l1,a),min(r1,b),bot,c))
                    if top>d:result.append((max(l1,a),min(r1,b),d,top))
                fringes=result
            k=r.choice([m,m,('tint',m,.89),('tint',m,1.09),('tint',m,.955)])
            for l1,r1,b1,t1 in fringes:
                if min(r1-l1,t1-b1)>gap*1.2:g.block(k,l1+gap*.5,r1-gap*.5,y+r.uniform(-.002,.002),y+depth,b1+gap*.5,t1-gap*.5)
def sash(g,x,y,z,w,h,m='lacquer',openangle=0,side=1,bars=4,multi=1,glass='glass',width=.053,depth=.052,hardware=True,divisions=None):
    q=rotz(-side*openangle)
    pivot=v(x-side*w*.5,y,z)
    def box(mat,x0,d,z0,b,a,c):
        g.box(mat,pivot+q@v(x0+side*w*.5,d,z0),(b,a,c),q)
    for s in [-1,1]:
        box(m,s*(w-width)*.5,0,0,width,depth,h)
        box(m,0,0,s*(h-width)*.5,w-width*2,depth,width)
    for t in divisions if divisions is not None else [i/bars for i in range(1,bars)]:box(m,0,0,-h*.5+h*t,w-width*2,depth*.65,width*.52)
    for i in range(1,multi):box(m,-w*.5+w*i/multi,0,0,width*.58,depth*.62,h-width*2)
    if glass:box(glass,0,.009,0,w-width*1.72,.005,h-width*1.78)
    if hardware:
        for s in [-1,1]:
            j=pivot+q@v(0,-.035,s*h*.32)
            g.cylinder('iron',j-Z*.046,j+Z*.046,.011,7)
        box('brass',side*(w*.5-.043),-.032,-.11,.016,.02,.121)
def redwindow(g,x,y,z,w=1.28,h=1.67,angle=(0,0),m='lacquer',n=2,dressed=False,hi=True,glass='glass',recess=.064,divisions=None):
    if dressed:
        # Buff soldier bricks on both jambs and a lintel.
        for j in range(2):
            for i in range(5):g.box('base_stone',(x+(j-.5)*(w+.175),y-.022,z+(i-2)*h/5),(.165,.13,h/5-.005))
        for i in range(10):g.box('granite',(x+(i-4.5)*(w+.34)/10,y-.022,z+h*.5+.092),((w+.34)/10-.006,.143,.178))
    g.box('granite',(x,y-.019,z-h*.5-.047),(w+.21,.267,.103))
    framed(g,m,(x,y+recess,z),(w+.042,h+.036),.065,.112)
    if isinstance(angle,(int,float)):angle=[angle]*n
    wid=(w-.08)/n
    for i in range(n):
        a=angle[i%len(angle)]
        sash(g,x+(i-(n-1)*.5)*wid,y+recess-.041,z,wid-.006,h-.085,m,a,1 if i%2==0 else -1,4,1,glass,.049,.055,hi,divisions)
def stone_window(g,x,y,z,w=1.38,h=2.35,m='bronze',ornate=False,pane='darkglass'):
    framed(g,'granite',(x,y+.026,z),(w+.14,h+.16),.123,.166)
    framed(g,m,(x,y+.064,z),(w-.055,h-.068),.038,.063)
    if pane:g.box(pane,(x,y+.106,z),(w-.105,.016,h-.108))
    for s in (-1,1):
        g.box(m,(x+s*w*.285,y+.066,z),(.026,.055,h-.11))
        g.box(m,(x,y+.069,z+s*(h*.32)),(w-.115,.048,.028))
    if ornate:
        framed(g,m,(x,y+.036,z),(w*.72,h*.78),.021,.044)
        for s in (-1,1):
            for t in (-1,1):
                framed(g,m,(x+w*.33*s,y+.015,z+h*.351*t),(w*.16,h*.155),.022,.031)
    else:
        g.box(m,(x,y+.057,z),(.033,.045,h-.12))
        g.box(m,(x,y+.061,z),(w-.12,.035,.031))
def step_mould(g,p,w,h,d,mat='granite',extra=.065):
    x,y,z=p
    g.box(mat,(x,y,z+h*.5),(w,d,h))
    g.box(mat,(x,y,z+h*.84),(w+extra,d+extra,h*.24))
    g.box(mat,(x,y,z+h),(w+extra*1.7,d+extra*1.7,h*.12))
def pilaster(g,x,y,z0,z1,w=.62,d=.52,m='granite',square=True):
    g.box(m,(x,y,(z0+z1)*.5),(w,d,z1-z0))
    step_mould(g,(x,y,z0),w+.085,.32,d+.075,m)
    step_mould(g,(x,y,z0+.32),w+.06,.125,d+.048,m)
    step_mould(g,(x,y,z1-.3),w+.045,.288,d+.052,m,.112)
    if square:
        for s in (-1,1):
            g.box(m,(x+s*(w*.5-.057),y-d*.5-.021,(z0+z1)*.5),(.064,.056,z1-z0-.86))
        framed(g,m,(x,y-d*.5-.05,z1-.7),(w*.68,.46),.038,.042)
        g.box(m,(x,y-d*.5-.061,z1-.7),(w*.44,.051,.31))
def railing(g,a,b,h=.94,span=1.85,m='granite',solid=False):
    a,b=V(a),V(b);d=b-a;n=max(1,round(d.length/span))
    for i in range(n+1):
        p=a+d*i/n
        g.box(m,p+Z*(h*.51),(.242,.242,h*1.02))
        g.box(m,p+Z*(h*.93),(.275,.275,.085))
        g.box(m,p+Z*(h*1.03),(.21,.21,.127))
        g.box(m,p+Z*.103,(.288,.288,.206))
    g.beam(m,a+Z*.087,b+Z*.087,.196,.175)
    g.beam(m,a+Z*h*.87,b+Z*h*.87,.151,.122)
    g.beam(m,a+Z*h*.245,b+Z*h*.245,.117,.114)
    if solid:g.beam(m,a+Z*h*.5,b+Z*h*.5,.168,h*.8)
    else:
        for i in range(n):
            for j in range(1,7):
                p=a+d*((i+j/7)/n)
                g.box(m,p+Z*(h*.55),(.096,.096,h*.61))
                for zz in (.34,.73):g.box(m,p+Z*(h*zz),(.119,.119,.09))
def relief(g,x,y,z,w,h,kind=0,m='granite'):
    framed(g,m,(x,y,z),(w,h),min(.053,h*.103),.085)
    if kind==0:
        # Scroll-shouldered lozenge and stepped end bars
        for sign in [-1,1]:
            g.box(m,(x+sign*w*.418,y-.026,z),(.072,.08,h*.93))
            pts=[v(x+sign*(.28*w+(.058*w if (j+1)%2 else 0)),y-.06,z+(j-2)*h*.174) for j in range(5)]
            g.tube(m,pts,.028,4)
        r=min(h*.311,w*.143)
        pts=[v(x+cos(tau*i/24)*r*1.51*(1+.095*cos(tau*i/6)),y-.058,z+sin(tau*i/24)*r*(1+.095*cos(tau*i/6))) for i in range(25)]
        g.tube(m,pts,.026,6)
    elif kind==1:
        n=max(1,round(w/.55))
        for j in range(n):
            c=x-w*.5+w*(j+.5)/n
            pts=[v(c+u*w/n,y-.058,z+v_*h) for u,v_ in [(-.51,-.31),(-.38,-.31),(-.38,.31),(.38,.31),(.38,-.31),(-.136,-.31),(-.136,.05),(.121,.05)]]
            for a,b in zip(pts,pts[1:]):g.beam(m,a,b,.064)
def crown_scroll(g,x,y,z,r,side=1,m='granite'):
    pts=[]
    for i in range(26):
        t=i/25;a=t*tau*1.05-.46;rr=r*(.09+.9*t)
        pts.append(v(x+side*rr*sin(a),y,z-rr*cos(a)))
    g.tube(m,pts,[r*(.083+.098*i/25) for i in range(26)],7)
def arch(g,x,y,z,r,top,d,mat='granite',carve=True):
    """Circular Roman arch and sculpted frame. z is the springing line."""
    n=54
    def point(a,R,at):return v(x+R*cos(a),at,z+R*sin(a))
    for i in range(n):
        lo=i*pi/n;hi=(i+1)*pi/n;a=point(lo,r,y);b=point(hi,r,y)
        g.extrude(mat,[a,b,v(b.x,y,top),v(a.x,y,top)],Y*d)
    for yy,s in [(y,-1),(y+d,1)]:
        rows=[]
        for i in range(n+1):
            a=i*pi/n
            rows.append([point(a,r+du,yy+s*h) for du,h in [(-.026,-.004),(-.026,.093),(.046,.125),(.083,.145),(.115,.12),(.562,.105),(.61,.154),(.661,.121),(.694,-.011)]])
        g.grid(mat,rows,sm=False,flip=s<0)
        if not carve:continue
        for sign in [-1,1]:
            # Paired ruyi ferns at the crown and on the springing stones
            crown_scroll(g,x+sign*.365,yy+s*.147,z+r+.341,.189,sign,mat)
            crown_scroll(g,x+sign*(r+.306),yy+s*.142,z+.23,.255,sign,mat)
            for xx,zz,k in [(0.,r+.15,.91),(r+.14,.23,.83)]:
                if xx==0:
                    coords=[(.015,.32),(.202,.452),(.668,.448),(.89,.301),(.98,.103),(.886,-.052),(.77,-.018)]
                else:coords=[(.14,.37),(.051,.554),(-.144,.697),(-.33,.91),(-.32,1.04),(-.21,1.1)]
                path=curve([v(x+sign*(xx+u*k),yy+s*.16,z+zz+h*k) for u,h in coords],4)
                g.tube(mat,path,[.014+.052*(sin(pi*t/(len(path)-1))**.4) for t in range(len(path))],7)
            for t1,t2 in [(.035,.39),(.414,.837),(.941,1.383)]:
                for delta in (.017,.074):
                    ps=[point((mix(t1,t2,i/16) if sign>0 else pi-mix(t1,t2,i/16)),r+.086+delta,yy+s*.135) for i in range(17)]
                    g.tube(mat,ps,.018 if delta<.05 else .011,6)
            for a,length in [(.568,.245),(.982,.186),(1.274,.224)]:
                f=a if sign>0 else pi-a
                p1=point(f,r+.415,yy+s*.13)
                d=v(-sign*sin(f),0,sign*cos(f))
                up=v(cos(f),0,sin(f))
                for k in [-1,1]:
                    ps=curve([p1+d*u*length+up*w*k for u,w in [(-1.51,-.017),(-.491,.091),(.184,.025),(.616,-.013),(1.018,-.067)]],3)
                    g.tube(mat,ps,[.009+.026*sin(pi*i/(len(ps)-1)) for i in range(len(ps))],7)
            g.ball(mat,v(x+sign*(r+.33),yy+s*.04,z+.05),(.35,.115,.26),16,8)
        g.ball(mat,v(x,yy+s*.145,z+r+.294),(.136,.096,.118),16,8)
        g.ring(mat,(x,yy+s*.19,z+r+.295),Y,.145,.029,16,5)
def grille(g,x,y,z,w=1.82,h=2.52,ajar=False):
    for sign in [-1,1]:
        p=v(x+sign*(w/2-.035),y,z)
        q=rotz(-sign*(1.45 if ajar else .06))
        for i in range(8):g.box('iron',p+q@v(-sign*w*(i/16+.022),0,h*.5),(.026,.038,h))
        for f in [.04,.32,.69,.947]:g.box('iron',p+q@v(-sign*w*.25,0,h*f),(w*.5,.067,.054))
        for i in range(4):
            c=p+q@v(-sign*w*(i/8+.056),0,h*.83)
            g.ring('iron',c,q@Y,.079,.011,12,4)
def light_fixture(g,x,y,z,h=.74):
    g.cylinder('iron',(x,y,z-h),(x,y,z),.014,8)
    g.lathe('iron',(x,y,z-h),[(.245,-.072),(.225,-.038),(.129,.024),(.084,.082),(.084,.165),(.038,.211)],24)
    g.ring('iron',(x,y,z-h-.072),Z,.243,.014,24)
    g.ball(('light','fff0cf',1.12),(x,y,z-h-.109),(.083,.083,.109),16,10)
    for i in range(6):
        a=tau*i/6
        g.tube('iron',[v(x,y,z-h)+polar(a,r,t) for r,t in [(.121,-.06),(.102,-.173),(.039,-.23),(0,-.23)]],.004,4)
@lru_cache(maxsize=None)
def font(fname):
    system=Path(os.environ.get('WINDIR',''))/'Fonts'
    candidates=([Path(fname)] if Path(fname).is_absolute() else [])
    if os.name=='nt':candidates.extend([system/fname,system/'simkai.ttf',system/'msyh.ttc'])
    candidates.extend([ROOT/'assets/fonts/MaShanZheng/MaShanZheng-Regular.ttf',ROOT/'assets/fonts/SourceHanSerifCN/SourceHanSerifCN-Medium.otf'])
    for f in candidates:
        if f.exists():return bpy.data.fonts.load(str(f),check_existing=True)
    return bpy.data.fonts[0]
def label(text,mat,p,size,where,angle=0,vertical=False,extrude=.002,fname='simkai.ttf',spacing=1.,tilt=0,parent=None):
    import mats
    c=bpy.data.curves.new('铭文 · '+text[:12],'FONT');c.font=font(fname)
    c.body='\n'.join(text) if vertical else text
    c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.space_line=spacing;c.space_character=spacing;c.extrude=extrude
    c.resolution_u=5
    c.materials.append(mats.get(mat))
    return put(c,'题字 · '+text[:12],where,p,rotz(angle)@Q(X,pi/2+tilt),parent=parent)
