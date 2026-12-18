"""Glazed rolls, drip ends, flared corners and bracket sets.
Slopes are individually tiled, including the gable returns."""
from geo import *
from ornament import relief
from functools import lru_cache
def dougong(g,p,angle=0,k=1,m='granite'):
    q=rotz(angle)
    def box(x,y,z,w,d,h,material=m):
        g.box(material,V(p)+q@v(x*k,y*k,z*k),(w*k,d*k,h*k),q)
    box(0,0,0,.34,.35,.19)
    box(0,-.025,.128,.42,.43,.096)
    for j in range(3):
        extent=.35+j*.19
        at=-.16-.24*j;z=.226+j*.217
        box(0,at,z,.166,.54,.119)
        box(0,at-.21,z+.062,.194,.163,.128)
        box(0,at,z+.104,extent*2,.154,.119)
        box(0,at,z+.163,extent*1.58,.154,.075)
        for s in (-1,1):
            box(extent*s*.82,at,z+.209,.16,.195,.149)
            box(extent*s*.82,at,z+.288,.219,.213,.047)
def crown(g,center,length,m='granite',scale=1):
    x,y,z=center
    g.box(m,(x,y,z+.12*scale),(length,.365*scale,.39*scale))
    g.box(m,(x,y,z+.352*scale),(length+.1,.409*scale,.101*scale))
    g.box(m,(x,y,z+.02*scale),(length+.06,.448*scale,.096*scale))
    for s in (-1,1):
        # Geometric chiwen terminal with raised centre, mortise and incised return.
        xx=x+s*(length*.5-.33*scale)
        side=[(-.69,-.025),(-.69,.43),(-.42,.43),(-.36,.55),(-.14,.55),(-.014,.73),(.39,.73),(.54,.55),(.54,.052),(.32,.052),(.23,.23),(.05,.23),(-.11,.052)]
        g.extrude(m,[(xx+s*a*scale,y-.22*scale,z+b*scale) for a,b in side],Y*.44*scale)
        for t in (-1,1):
            a=[(-.53,.36),(-.16,.37),(-.08,.51),(.24,.51),(.24,.32),(.118,.32),(.118,.39)]
            ps=[v(xx+s*u*scale,y+t*.244*scale,z+w*scale) for u,w in a]
            for p,q in zip(ps,ps[1:]):g.beam(m,p,q,.052*scale)
def face_slope(g,origin,width,depth,rise,tip=0,ret=0,lift=.66,angle=0,pitch=.224,lod=1,ridge=True,edge=True,brackets=True,stone='granite',gable=False,mixed_glaze=False):
    """Local -Y eave at origin, run toward +Y. ret is reduction in half-width."""
    o=V(origin);rot=rotz(angle);u=rot@X;n=rot@Y
    maxx=width*.5
    N=(12 if lod<=1 else 7) if depth>2.4 else (7 if lod<=1 else 4)
    def pos(x,s):
        ax=abs(x);d=depth*s
        f=(.194*s+.806*s**1.72)
        c=clamp((ax-maxx+max(1,ret*1.2,width*.146))/max(1,ret*1.2,width*.146))**3.2
        h=rise*f+lift*c*(1-s)**.78
        return o+u*x+n*d+Z*h
    def half(s):return maxx-ret*(min(1,s/tip) if tip else s)
    nwide=36 if width>8 else 16
    rows=[[pos(half(s)*(2*i/nwide-1),s) for i in range(nwide+1)] for s in [j/N for j in range(N+1)]]
    g.grid('tiledark',rows)
    g.grid('base_stone',[[p-Z*.163 for p in row] for row in rows],flip=True)
    g.grid(stone,[[p-Z*t for p in rows[0]] for t in (.165,.026,0)])
    for sign in (-1,1):
        ps=[pos(sign*half(s),s) for s in [j/N for j in range(N+1)]]
        g.grid(stone,[ps,[p-Z*.166 for p in ps]])
        if ridge:
            if tip and tip<1:
                ps=[pos(sign*half(s),s) for s in [tip*j/9 for j in range(10)]+[tip+(1-tip)*j/8 for j in range(1,9)]]
            g.tube(stone,[p+Z*.098 for p in ps],.162 if width>9 else .101,8)
            g.tube(stone,[p+Z*.246 for p in ps],.079 if width>9 else .05,7)
            # Eave finials at the upturned hip.
            if edge and width>4:
                a=ps[0]
                q=.92 if width>7 else .62
                wing=[a+Z*(.16*q)+n*(.31*q),a+Z*(.24*q)+n*(.054*q),a+Z*(.4*q)-n*(.12*q),a+Z*(.61*q)-n*(.121*q)]
                g.tube(stone,curve(wing,3),[q*(.18-.009*i) for i in range(10)],8)
                g.ball(stone,wing[-1],(.143*q,.101*q,.107*q),9,5,rot)
                for t in [.07,.126,.182,.238,.29][:5 if width>9 else 2]:
                    at=pos(sign*half(t),t)+Z*.327*q
                    g.ball(stone,at,(.056*q,.07*q,.132*q),7,4,rot)
                    g.ball(stone,at+Z*.113*q-n*.046*q,.068*q,7,4)
    count=max(3,round(width/pitch));dx=width/count
    rng=random.Random(1701+count)
    if lod<=2:
        for j in range(count+1):
            x=-maxx+j*dx
            end=1 if ret<.001 or abs(x)<=maxx-ret else (tip or 1)*(maxx-abs(x))/ret
            if end<.007:continue
            ns=max(2,round(N*end))
            path=[pos(x,end*k/ns)+Z*.039 for k in range(ns+1)]
            path[0]-=n*.102
            mt=rng.choice(['tile']*5+[('tint','tile',.83),('tint','tile',1.17)])
            if mixed_glaze and lod==0:
                # Short interlocking rolls, packed with older, darker replacement pieces.
                ntiles=max(1,round(end*depth/.394))
                rowgain=rng.choice([.73,.86,.91,1.,1.,1.13,1.18])
                for k in range(ntiles):
                    tone=rowgain*rng.choice([.67,.9,.954,1.,1.,1.,1.067,1.121,1.276])
                    mm=('tint','tile',round(tone*8)*.125)
                    a=end*k/ntiles;bb=end*(k+1)/ntiles
                    root=pos(x,a)+Z*.04
                    nxt=pos(x,bb)+Z*.04
                    if k==0:root-=n*.102
                    vec=(nxt-root).normalized()
                    g.cylinder(mm,root-.012*vec,nxt+.008*vec,dx*.273,10)
                    g.cylinder(mm,root-.016*vec,root+.019*vec,dx*.301,10)
            else:g.tube(mt,path,dx*.273,8 if lod==0 else 6,caps=True)
            if lod<=1:
                g.cylinder('tilelight',path[0]-n*.025,path[0]+n*.04,dx*.32,10)
                if lod==0:
                    g.ring('tile',path[0]-n*.026,n,.227*dx,.008,10,4)
                    g.ball('tilelight',path[0]-n*.031,dx*.082,6,4)
                    if j<count:
                        a=pos(x+.5*dx,0)-n*.076
                        g.extrude('tile',[a-u*(dx*.31),a+u*(dx*.31),a+u*(dx*.25)-Z*.066,a-Z*.09,a-u*(dx*.25)-Z*.066],n*.18)
                    for k in range(1,0 if mixed_glaze else round(end*depth/.44)):
                        t=k*.44/depth;center=pos(x,t)+Z*.039
                        vec=(pos(x,t+.01)-pos(x,t-.01)).normalized()
                        g.cylinder(mt,center-.016*vec,center+.013*vec,dx*.296,6)
            if j<count and lod<=2:
                a=pos(x+dx*.5,0)-Z*.197
                b=pos(x+dx*.5,min(.85,1.51/depth,.84*end))-Z*.218
                g.beam(stone,a-n*.044,b,.094,.106)
    if edge:
        for h in (.135,.216):
            g.tube(stone,[p-Z*h+n*.093 for p in rows[0]],.074 if h<.2 else .055,6)
    if brackets and width>5:
        a=-maxx+.77;b=maxx-.77
        nn=max(2,round((b-a)/1.65))
        for i in range(nn+1):
            x=mix(a,b,i/nn)
            tower=18.8<width<19.0
            dougong(g,pos(x,0)+n*(1.54 if tower else 1.235)-Z*(.961 if tower else 1.055),angle,.789 if tower else .925,stone)
        for ht,th in [(.49,.124),(.37,.15),(.266,.16)]:
            g.box(stone,o+n*(1.246 if 18.8<width<19.0 else .91)-Z*ht,(width-1.11,.31,th),rot)
    return pos
def gable_screen(g,x,y,z,rise,w,ang,stone='granite',lattice=True):
    q=rotz(ang)
    def pt(side,h,depth=0):return v(x,y,z)+q@v(side,depth,h)
    pts=[pt(-w,0),pt(0,rise),pt(w,0)]
    g.extrude('base_stone',pts,q@Y*.21)
    if lattice:
        for i in range(1,16):
            p=mix(-w,w,i/16);h=(1-abs(p/w))*rise
            g.beam(stone,pt(p,0,-.052),pt(p,h,-.052),.081)
        for i in range(1,round(rise/.28)):
            h=.28*i;b=w*(1-h/rise)
            g.beam(stone,pt(-b,h,-.052),pt(b,h,-.052),.081)
    for s in [-1,1]:g.beam(stone,pt(s*w,0,-.11),pt(0,rise,-.11),.185)
    g.beam(stone,pt(-w,0),pt(w,0),.27)
@lru_cache(maxsize=None)
def hip_mesh(w,d,rise,ret=0,lift=.78,lod=1,pitch=.226,brackets=True,stone='granite',tip=.49,screen=None):
    """Hip-and-gable roof around origin. Eave soffit nominally just below z=0."""
    g=Mesh();ret=ret or min(w*.21,d*.246);ret=min(ret,w*.48)
    B=d*.5;A=w*.5
    zhip=rise*(.194*tip+.806*tip**1.72)
    for s in [-1,1]:
        face_slope(g,(0,B*s,0),w,B,rise,tip,ret,lift,pi if s>0 else 0,pitch,lod,brackets=brackets,stone=stone)
        if ret>.08:
            ang=s*pi*.5
            pos=face_slope(g,(s*A,0,0),d,ret,zhip,1.,B*tip,lift,ang,pitch,lod,False,brackets=brackets,stone=stone)
            if tip<.995:
                (screen if screen and s<0 else gable_screen)(g,s*(A-ret),0,zhip,rise-zhip,B*(1-tip),ang,stone,lod<2)
    crown(g,(0,0,rise),w-2*ret,stone,clamp(w/13,.46,1.18))
    return g.mesh('歇山 · %.1f × %.1f'%(w,d))
def hip(where,center,w,d,rise,ret=0,lift=.78,lod=1,angle=0,**kw):
    return put(hip_mesh(w,d,rise,ret,lift,lod,**kw),'歇山 / 脊吻与斗拱',where,center,angle)
def octagon_roof(where,center,half=12.3,cardinal=7.12,high=7.15,ridge_half=3.78,lod=1):
    """Clipped octagon with four glazed main planes and four pierced diagonal gables."""
    g=Mesh()
    a=half;b=cardinal;c=ridge_half
    for i in range(4):
        angle=pi*i/2;q=rotz(angle);o=q@v(0,-a,0)
        face_slope(g,o,2*b,a-c,high,.55,b-c,1.04,angle,.229,lod,True,True,True)
        # Lattice makes the oblique faces read as gables instead of a pyramid.
        diag=angle+pi*.25
        extent=(a-b)/sqrt(2);offset=(a+b)/sqrt(2)
        apex=(a-c)*.55
        zhip=high*(.194*.55+.806*.55**1.72)
        d0=rotz(diag)@v(0,-offset,0)
        face_slope(g,d0,2*extent,offset-(a-apex+c)/sqrt(2),zhip,1.,extent-(a-apex-c)/sqrt(2),1.04,diag,.232,lod,False,True,True)
        # Vertical diagonal lattice: oriented triangle from the return to the ridge's corner.
        l=q@v(c,-a+apex,zhip);r=q@v(a-apex,-c,zhip);t=q@v(c,-c,high)
        g.extrude('base_stone',[l,r,t],-Z*.19)
        g.beam('granite',l,r,.28)
        for j in range(1,13):
            f=j/13
            g.beam('granite',mix(l,r,f),mix(l,t,f*2) if f<=.5 else mix(t,r,f*2-1),.11)
        for j in range(1,9):g.beam('granite',mix(l,t,j/9),mix(r,t,j/9),.11)
        side=Mesh();crown(side,(0,-c,high),c*2,'granite',1.06)
        g.join(side,ORIGIN,q)
    g.box('tiledark',(0,0,high-.10),(c*2,c*2,.18))
    return g.done('十字歇山 · 四面山花与飞檐',where,center)
def awning(g,start,width,depth=1.25,rise=.69,angle=0,lod=1,pitch=.208,stone='granite'):
    p=V(start)
    face_slope(g,p,width,depth,rise,.5,0,.035,angle,pitch,lod,False,False,False,stone)
    g.box(stone,p+rotz(angle)@Y*(depth-.051)+Z*rise,(width+.08,.19,.23),rotz(angle))
    for s in [-1,1]:
        a=p+rotz(angle)@X*(width/2*s)
        g.tube(stone,[a+rotz(angle)@Y*(depth*t)+Z*(rise*(.22*t+.78*t**1.7)+.08) for t in (.0,.24,.49,.75,1)],.084,7)
        g.ball(stone,a+Z*.061,.11,8,4)
