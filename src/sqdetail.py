"""Songqing. Long axis +X north. +Y looks towards the track.
Continuous reveal returns around vaulted glazing. See athletic_fit for scale."""
from geo import *
from functools import lru_cache
from types import SimpleNamespace
import ornament as o,roofs,mats
model=json.loads((ROOT/'reference/geography/athletic_cameras.json').read_text('utf8'))
D=SimpleNamespace(**model['dimensions']);M=Matrix(model['axes']);PT=M.translation;A=M.to_euler().z
def p(x=0,y=0,z=0):return M@v(x,y,z)
H=D.half;B=D.side;T=D.flat;F=D.ridge
RUB=('867f75',.622)
EDGE=('ddd9c9',.576)
SHADOW=('534f4a',.628)
TEAK=('5c362b',.482)
MAROON=('472a28',.442)
BRASS=('b5a585',.349,.65)
RAIL=('286565',.484,.387)
CREAM=('e1d9bf',.691)
TRUSS=('392f2a',.464,.278)
IRON=('514941',.519,.386)
JOINT=('3f403c',.708)
CONC=('a9a7a2',.6)
@lru_cache(None)
def rendercoat(kind=0):
    name,col,low,grime,stain=[('铅白','e4e1d8','8b8682','565850','85887c'),('水刷石','938675','71675b','46453c','585345'),('压顶','b2aea1','958d85','59564c','54544c'),('博风','d7d6cd','c2beb8','757466','5c574e')][kind]
    m,n=mats.make('宋卿 / '+name,col)
    co=n.coord()
    fine=n.noise(co,295,3,.698)
    spot=n.noise(co,47.8,4,.583)
    blotch=n.noise(n.scale(co,(1.,1.,.74)),.714,4,.52)
    wet=n.noise(n.scale(co,(1.234,1.531,.171)),4.37,4,.58)
    bleed=n.noise(n.scale(co,(1.144,1.185,.104)),13.61,2,.56)
    c=n.mix(low,col,n.ramp(spot,.21,.82,.371,.963))
    aged=n.mix(c,grime,n.ramp(blotch,.476,.741,.015,.191))
    c=n.mix(aged,stain,n.ramp(wet,.511,.756,0,.284 if not kind else .18))
    c=n.mix(c,grime,n.ramp(bleed,.634,.796,0,.14))
    tex,dep,rou=n.scan('granular_concrete',1.957,co)
    # Secondary mineral grain, water stains below horizontal lines and long rain streaks.
    cal=n.tint(tex,(2.26,2.26,2.26))
    c=n.tint(c,cal,.61 if kind!=1 else .699)
    veils=n.noise(n.scale(co,(2.108,2.111,.175)),1.791,4,.659,.047)
    runs=n.noise(n.scale(co,(1.717,1.527,.041)),11.42,3,.624)
    zz=n.split(co)[2]
    drift=n.add(veils,n.mul(runs,.42))
    c=n.tint(c,(.484,.534,.523),n.ramp(drift,.687,.982,.011,.71 if not kind else .492))
    if kind==0:
        cap=n.ramp(zz,8.534,9.054,.838,0.)
        streak=n.ramp(n.add(runs,n.mul(wet,.568)),.574,1.163,.0,.81)
        c=n.mix(c,'534c43',n.mul(cap,streak))
    n.output(n.pbr(c,n.ramp(rou,.196,.884,.361,.797),.019,nrm=n.bump(fine,.00056,.52,n.bump(dep,.0032,.563))))
    return m
@lru_cache(None)
def windowglass():
    m,n=mats.make('宋卿 / 旧玻璃','3d4040')
    co=n.coord();grain=n.noise(co,3.5,2,.568)
    glaze=n.pbr('34322e',.11,.315,nrm=n.bump(grain,.00092,.42),**{'Coat Weight':.215,'Coat Roughness':.119})
    clear=n.shader('BsdfTransparent',Color='faefe1')
    n.output(n.blend(glaze,clear,.789))
    return m
def raised(g,line,w=.101,d=.098,mat=None,y=0.):
    """Square-section fillet, extruded along the returns with a mitre at each bend."""
    pts=[v(x,y,z)for x,z in line];mat=mat or rendercoat(3)
    if len(pts)<2:return
    dirs=[(b-a).normalized() for a,b in zip(pts,pts[1:])]
    norm=[v(-d.z,0,d.x) for d in dirs]
    acc=[norm[0]]
    for a,b in zip(norm,norm[1:]):acc.append((a+b)/max(.555,1.+a.dot(b)))
    acc.append(norm[-1])
    rows=[]
    for pt,n in zip(pts,acc):
        m=n*(w/2);u=Y*(d/2);rows.append([pt-u-m,pt-u+m,pt+u+m,pt+u-m])
    g.grid(mat,rows,True,False,caps=True)
def meander(g,x,z,r,hand=1):
    """Stepped spiral on the exposed cement face, drawn in relief."""
    limestone=rendercoat(3)
    rr=[(-.9,-1),(.37,-1),(.37,-.89),(.745,-.89),(.745,-.722),(.886,-.722),(.886,-.317),(1,-.317),(1,.491),
        (.86,.491),(.86,.774),(.61,.774),(.61,.916),(-.19,.916),(-.19,.827),(-.536,.827),(-.536,.653),
        (-.714,.653),(-.714,.071),(-.602,.071),(-.602,-.248),(-.408,-.248),(-.408,-.459),(.267,-.459),(.267,.208),(.013,.208)]
    raised(g,[(x+u*r*hand,z+w*r) for u,w in rr],.096*r,.0585,limestone,-.025)
    for x1,z1,w,h in [(.154,-1.16,1.48,.114),(-1.17,.24,.08,.752),(-.154,1.186,1.039,.095)]:
        g.box(limestone,(x+x1*r*hand,-.029,z+z1*r),(.001+w*r,.069,h*r))
def lion(g,s):
    """Curled animal under the end of the eyebrow course."""
    m=rendercoat(2);enamel=rendercoat(3)
    def pt(x,z,y=-.211):return v(x*s,y,z)
    def stroke(coords,rad=.038,mat=enamel):
        pp=curve([pt(*p) for p in coords],5);g.tube(mat,pp,rad*.71,9)
    def spiral(x,z,w,sgn):
        pts=[]
        for j in range(52):
            a=j*.162;r=w*(1-.795*j/52)
            pts.append(pt(x+sgn*r*cos(a),z+r*sin(a),-.221-.011*j/52))
        g.tube(enamel,pts,.042,10)
    shape=[(5.49,8.94),(5.71,9.18),(5.91,9.28),(6.041,9.66),(5.862,9.802),(5.978,10.027),
        (6.29,10.27),(6.79,10.31),(7.05,9.96),(7.44,9.49),(7.467,9.14),(7.224,8.961)]
    g.extrude(m,[pt(x,z,-.199) for x,z in shape],(0,.224,0))
    for x,z,r,sgn in [(6.31,9.193,.238,1),(6.833,9.157,.192,-1),(5.976,9.096,.131,-1)]:spiral(x,z,r,sgn)
    g.ball(m,pt(6.381,9.922,-.176),(.41,.065,.232),18,9)
    g.ring(enamel,pt(6.302,9.993,-.233),Y,.102,.027,29,10)
    g.ball(enamel,pt(6.302,9.993,-.251),(.063,.047,.071),15,8)
    stroke([(5.88,10.053),(5.966,10.152),(6.333,10.188),(6.66,10.237),(6.72,10.282)],.049)
    stroke([(5.88,9.867),(5.965,9.864),(6.21,9.828),(6.39,9.744),(6.591,9.748)],.056)
    stroke([(5.868,9.011),(5.73,9.026),(5.773,9.218),(5.971,9.362),(6.044,9.68),(6.178,9.71)],.063)
    for i in range(5):
        stroke([(6.428+i*.05,9.603+i*.126),(6.74+i*.05,9.476+i*.127),(7.031+i*.02,9.484+i*.057),(7.167+i*.039,9.246)],.035)
    stroke([(7.167,9.008),(7.63,9.025),(7.691,9.256),(7.234,9.731),(6.996,10.071),(6.854,10.419)],.08)
    stroke([(5.851,9.916),(5.915,9.976),(6.037,9.927),(6.185,9.802),(6.604,9.642)],.026)
def archlight(g,x0,x1,z,cap,mullions,n=20):
    # Window that follows the concentric head, subdivided in wood on both faces.
    glass=windowglass()
    bottom=[v(mix(x0,x1,j/n),.106,z) for j in range(n+1)]
    upper=[v(u.x,u.y,cap(u.x)) for u in bottom]
    g.grid(glass,[bottom,upper],sm=False)
    raised(g,[(u.x,u.z-.043)for u in upper],.082,.109,MAROON,.106)
    for i in range(mullions+1):
        x=mix(x0+.043,x1-.043,i/mullions)
        g.box(MAROON,(x,.104,(cap(x)+z)/2),(.094,.142,cap(x)-z))
        if i==mullions:break
        for a in [.224,.494,.768]:
            x=mix(x0+.043,x1-.043,(i+a)/mullions)
            g.box(TEAK,(x,.113,(cap(x)+z)*.5),(.023,.052,cap(x)-z))
    k=z+.042
    while k<cap(clamp(0,x0,x1)):
        active=[u.x for u in upper if u.z>k]
        if len(active)>1:g.block(TEAK,min(active),max(active),.077,.158,k-.018,k+.019)
        k+=.2314
    g.block(EDGE,x0-.1,x1+.1,-.079,.306,z-.095,z-.018)
