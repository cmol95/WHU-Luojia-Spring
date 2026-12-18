"""万林。按七张照片拟合的折面，采用樱花大道米制坐标。未测部分见西区说明。"""
from geo import *
import mats,ornament
D=json.loads((ROOT/'reference/geography/museum_cameras.json').read_text('utf8'))
h=D['base_z']
W={k:V(p)+Z*h for k,p in D['corners'].items()}
A,B,C,D1,E,F,G,H,a,b,c,d,e,P,L,p,l=[W[k]for k in 'ABCDEFGHabcdePQpq']
U=(p-l);U.z=0;U.normalize()
T=U.cross(Z);O=(l+p)*.5;O.z=h
R=atan2(U.y,U.x)
def local(x,y=0,z=0):return O+x*U+y*T+Z*z
def w(x,y,z=0):return v(x,y,h+z)
def flat(pt,z=0):return v(pt.x,pt.y,h+z)
def frame(n):
    u=Z.cross(n).normalized()
    return u,n.cross(u).normalized()
def axes(x,y,z):return Matrix((x,y,z)).transposed().to_quaternion()
def finish():
    if 'wan_cast' in mats.CACHE:return
    # Grout, tiny height offsets and hammer impressions are evaluated at real size.
    m,n=mats.make('银屑 / 手工锤纹与板缝','c7c8c6')
    uv=n.coord('UV')
    u1,u2,_=n.split(uv)
    def border(u):return n.math('ABSOLUTE',n.add(n.math('FRACT',u),-.5))
    dist=n.math('MAXIMUM',border(u1),border(u2))
    seam=n.ramp(dist,.488,.499,0,1)
    identifier=n.vector(uv,(0,0,0),'FLOOR')
    white=n.connect(n.n('TexWhiteNoise'),{0:identifier}).outputs[0]
    dent=n.connect(n.n('TexVoronoi',feature='SMOOTH_F1'),{'Vector':n.coord(),'Scale':18.1,'Smoothness':.57}).outputs['Distance']
    grain=n.noise(n.coord(),30.7,2.3,.45)
    pitch=n.noise(n.coord(),2.73,3.4,.52)
    sat=n.math('MULTIPLY_ADD',white,.42,n.add(n.mul(pitch,.77),-.092),sat=True)
    tint=n.mix('959696','babec3',sat)
    tint=n.tint(tint,n.ramp(n.add(grain,n.mul(.67,dent)),.52,1.04,.63,1.18))
    tint=n.mix(tint,'514f53',n.mul(.86,seam))
    peen=n.add(n.mul(grain,.61),n.mul(dent,.39))
    pitted=n.bump(peen,.0164,.849)
    soft=n.bump(pitch,.015,.633,pitted)
    rib=n.bump(n.add(n.mul(white,.25),n.mul(-.9,seam)),.0032,.74,soft)
    rough=n.add(n.ramp(peen,.14,.76,.237,.433),n.mul(.081,white))
    n.output(n.pbr(tint,rough,.837,rib,**{'Coat Weight':.08,'Coat Roughness':.39}))
    mats.define('wan_cast',m)
    mats.define('wan_bar',mats.plain('氟碳漆 · 外窗','91958e',.34,.45))
    mats.define('wan_tint',mats.plain('折面 · 包边','a6a398',.37,.555))
    mats.define('wan_plinth',mats.plain('玄灰 · 壁脚','3a3934',.4,.4))
    mats.define('wan_ink',mats.plain('黑钛 · 悬挑上的字','2a2b2a',.39,.64))
    m,n=mats.make('夹层玻璃 · 低铁膜','84969a')
    tr=n.shader('BsdfTransparent',Color='dbeaec')
    glass=n.pbr('527072',.048,.64,**{'Coat Weight':.51,'Coat Roughness':.038})
    fres=n.connect(n.n('Fresnel'),{'IOR':1.5}).outputs[0]
    n.output(n.blend(tr,glass,n.add(.222,n.mul(fres,.65))))
    mats.define('wan_gl',m)
def plate(g,pts,ang=-31.6,side=1.08,height=.749,base=None,zup=False):
    normal=(pts[1]-pts[0]).cross(pts[-1]-pts[0]).normalized()
    q=base if base is not None else pts[0]
    if zup or abs(normal.z)>.94:
        u=U-U.dot(normal)*normal;u.normalize()
    else:
        u=Z.cross(normal).normalized()
        if u.x>.9 and normal.y<-.7:u=-u
    u=Q(normal,radians(ang))@u
    k=normal.cross(u)
    g.face('wan_cast',pts)
    g.uv.extend([((t-q).dot(u)/side,(t-q).dot(k)/height) for t in pts])
def sign(where):
    n=(b-B).cross(C-B).normalized()
    if n.x>0:n=-n
    right,up=frame(n);g=Mesh();r=axes(right,up,n)
    p0=W['V'];sh,off,li,span,hei,_,_=D['lettering']
    # The two overlapping chevrons are cut from strip, with a V-shaped crease.
    def xy(x,y,d=0):return p0+right*x*span+up*y*hei+n*d
    segs=[((-.624,.497),(-.36,-.497)),((-.36,-.497),(-.179,.497)),((-.179,.497),(.094,-.497)),((.094,-.497),(.278,.497)),((.278,.497),(.537,-.497))]
    for i,((x,y),(u,t)) in enumerate(segs):
        thick=.093
        for j in (-1,1):
            g.extrude('wan_ink',[xy(x,y,.016),xy(x+j*thick,y),xy(u+j*thick,t),xy(u,t,.016)],n*(-.081))
        for j in range(-5,6):
            g.beam('#343435',xy(x+thick*j/6,y,.017-.016*abs(j)/6),xy(u+thick*j/6,t,.017-.016*abs(j)/6),.006)
    for k,sz,txt,font,spacing,width in [('W',.864,'Wanlin Art Museum','arialbd.ttf',1.,6.4),('X',.48,'万林艺术博物馆','msyhbd.ttc',1.24,4.57)]:
        name=ornament.label(txt,'wan_ink',W[k],sz,where,extrude=.056,fname=font,spacing=spacing)
        bpy.context.view_layer.update();name.scale.x*=width/max(.1,name.dimensions.x)
        name.rotation_mode='QUATERNION';name.rotation_quaternion=r
        for j in range(9):
            t=W[k]+right*((j-4)*width*.096)
            g.cylinder('wan_ink',t,t-n*.22,.015)
    g.done('馆标 · 交错双折线与挂钉',where)
def seam(g,m,a,b,wid,thk=None):g.beam(m,a,b,wid,thk)
def glazed(g,topl,topr,footl,footr,N,bar=.06,deep=.136,mid=.5,mat='wan_gl'):
    # Single-sided thin film lets the sky enter, even with the exterior sun grazing the soffit.
    g.face(mat,[footl,footr,topr,topl])
    g.beam('wan_bar',footl,footr,bar*1.18,deep)
    g.beam('wan_bar',topl,topr,bar*1.18,deep)
    if mid:g.beam('wan_bar',mix(footl,topl,mid),mix(footr,topr,mid),bar*.85,deep*.53)
    for j in range(N+1):
        bot=mix(footl,footr,j/N);top=mix(topl,topr,j/N)
        g.beam('wan_bar',bot,top,bar,deep)
def tip(where):
    g=Mesh();r=Mesh()
    sight=(B-A).cross(a-A).normalized()
    # The north-facing aperture narrows towards its sill.
    def inset(s,t):return mix(mix(A,B,s),mix(a,b,s),t)
    for poly in [[A,B,inset(1,.07),inset(0,.07)],[inset(0,.932),inset(1,.932),b,a],[inset(0,.07),inset(.035,.07),inset(.035,.932),inset(0,.932)],[inset(.965,.07),inset(1,.07),inset(1,.932),inset(.965,.932)]]:
        plate(g,poly,1.5,base=A)
    t1,t2,b1,b2=[inset(s,t) for s,t in [(.035,.07),(.965,.07),(.035,.932),(.965,.932)]]
    for x,y in [(t1,t2),(b1,t1),(b2,b1),(t2,b2)]:
        r.extrude('wan_tint',[x,y,y+.46*sight,x+.46*sight],(x-y).normalized().cross(sight)*.067)
    glazed(r,*[q+sight*.39 for q in [t1,t2,b1,b2]],16,bar=.061,deep=.181,mid=.482)
    # Finishes are set behind the glass. The forward point is genuinely open inside the gallery.
    for j in range(15):
        f=(j+1)/16
        bot=mix(b1,b2,f);top=mix(t1,t2,f)
        r.beam('wan_bar',bot+.505*sight,top+.505*sight,.023,.166)
    g.done('北窗 · 切角与凹入的收边',where)
    r.done('迎湖斜窗 · 十六跨',where)
def entrance(where):
    g=Mesh()
    # Vestibule is delimited by a swept V-shaped canopy and two inclined glass curtains.
    head=O+Z*2.924
    for i in (-1,1):
        for k in range(2):
            t1=U*(k*1.014*i);t2=U*((k+1)*1.014*i)
            hinge=O+t2
            dxy=Q(Z,i*(.719 if k==0 and i==-1 else .004))@(t1-t2)
            leaf=hinge+dxy
            glazed(g,hinge+Z*2.906,leaf+Z*2.906,hinge,leaf,1,.052,.107,0)
            for d0 in (-1,1):
                start=leaf-.135*dxy+.731*Z+T*.157*d0
                g.cylinder('wan_bar',start,start+Z*1.081,.019,12)
                for z in (.097,.962):g.cylinder('wan_bar',start+Z*z,start-T*.156*d0+Z*z,.016)
    for i,lower,upper in [(-1,l,L),(1,p,P)]:
        s=O+U*i*2.061
        glazed(g,s+Z*4.55,upper,s,lower,3,.058,.137,0)
        g.beam('wan_bar',s,s+Z*4.56,.109,.179)
    glazed(g,head+Z*1.628-U*2.06,head+Z*1.628+U*2.06,head-U*2.06,head+U*2.06,5,.049,.088,0)
    g.box('wan_bar',head,(4.35,.46,.166),R)
    g.box('wan_plinth',O+T*.885+Z*.009,(4.417,1.60,.018),R)
    g.box('wan_plinth',O-T*.931+Z*.009,(4.34,.84,.018),R)
    for i in (-1,1):
        pos=local(i*3.1,-1.07)
        g.cylinder('wan_bar',pos,pos+Z*.67,.083,16)
        g.ball('wan_tint',pos+Z*.67,.083)
    # Tapered light well on either side of the foyer, visually continuous to the folded edge.
    M=w(-148.58,-269.5,4.36);m=w(-148.58,-269.5)
    glazed(g,L,M,l,m,11,.068,.197,.813)
    g.face('wan_gl',[m,M,c]);g.beam('wan_bar',c,M,.126);g.beam('wan_bar',c,m,.115)
    N=w(-128.498,-272.184,4.55);o=flat(N)
    glazed(g,P,N,p,o,16,.067,.149,0)
    r=Mesh()
    for poly in [[b,c,M,L],[a,b,L,P],[P,N,a]]:
        plate(r,poly,4.7)
    r.done('连缀的斜面 · 门厅以上的锤纹天花',where)
    g.face('paint',[L,P,N,M])
    for x,y in [(M,mix(M,N,.274)),(mix(M,N,.492),N)]:
        g.face('wall',[x,y,flat(y),flat(x)])
    g.face('wall',[mix(M,N,.273),mix(M,N,.493),flat(mix(M,N,.493),3.76),flat(mix(M,N,.273),3.76)])
    for i in range(5):
        for j in range(4):
            org=mix(mix(L,M,i*.198+.076),mix(P,N,i*.198+.076),.115+j*.235)-Z*.083
            g.cylinder(('light','ffeac8',4),org,org+Z*.06,.099,12)
    g.done('首层门斗 / 对开扇·门拉手·斜向玻璃',where)
def roof(where):
    g=Mesh();r=Mesh()
    # Projected from cc147w. The hidden side of the cafe is drawn from the map perimeter.
    bench=[w(*pair,17.444)for pair in [(-131.274,-234.36),(-145.40,-241.58),(-143.71,-261.32),(-148.67,-270.12),(-157.34,-284.91),(-145.11,-282.04),(-138.32,-302.12),(-154.66,-315.72),(-121.89,-279.06),(-126.74,-245.05)]]
    x,y,z,t,u,j,k,f,i,o=bench
    # Roof edges turn into the terrace and its cafe, not a coplanar cap.
    for s in ([A,B,y,x],[B,C,u,t,z,y],[C,D1,u],[D1,E,j,u],[E,f,j],[A,x,o],[o,i,H,A],[x,o,i],[y,z,t,j,i,o,x],[t,u,j]):
        if s[0] in (x,y,t):r.face('cedar' if s[0] in (x,y) else '#a59883',s)
        else:plate(g,s,-7.4,base=A,zup=True)
    # Backs of the high roof wrap around a glazed cafe.
    high_k=k+Z*5.42;high_f=f+Z*3.75;high_i=i+Z*1.1
    for s in ([F,G,high_k,high_f],[E,F,high_f,f],[G,H,high_i,high_k],[H,i,high_i]):
        plate(g,s,7,zup=True)
    glazed(r,high_i,high_k,i,k,21,.073,.19,.762)
    glazed(r,high_k,high_f,k,f,14,.073,.194,.816)
    r.face('base_stone',[i,k,f,j])
    for m,n in [(x,y),(y,z),(z,t),(t,u),(u,j),(j,k),(o,x),(o,i)]:
        glazed(r,m+Z*1.221,n+Z*1.221,m,n,math.ceil((m-n).length/1.427),.028,.028,0)
    for ii in range(11):
        m=mix(k,f,(ii+.51)/11)+v(-.66,2.12,0)
        r.cylinder('wan_ink',m,m+Z*.658,.048)
        r.cylinder('oak',m+Z*.658,m+Z*.706,.46,20)
        for dy in (-1.,1.):
            b0=m+U*dy*.781
            r.cylinder('wan_bar',b0,b0+Z*.444,.041)
            r.cylinder('cedar',b0+Z*.444,b0+Z*.495,.224)
    g.done('高处的天台 · 顶板收折',where)
    r.done('咖啡座及露台 / 沿远山打开',where)
def build(where):
    finish();shell=layer('万林 / 斜墙与顶板',where)
    g=Mesh()
    f=w(-146.627,-319.47);i=w(-127.5,-315.225);j=w(-122.112,-298.56)
    for poly in [[B,b,c,C],[C,c,d,D1],[D1,d,e,E],[E,e,f,F],[F,f,i,G],[G,i,j,H],[A,H,j,w(-128.498,-272.184,4.55),a]]:
        plate(g,poly,-28.44 if poly[0]!=A else 8.37)
    r=Mesh()
    for x,y in [(A,B),(B,C),(C,D1),(D1,E),(E,F),(A,H),(H,G),(G,F),(B,b),(C,c),(D1,d),(E,e),(b,c),(c,d),(d,e)]:
        r.beam('wan_tint',x,y,.033,.033)
    g.done('锤纹铝板 / 馆名所在的西北折面',shell)
    r.done('折角收边',shell)
    entrance(shell);tip(shell);sign(shell);roof(shell)
    level=layer('万林 / 夹层与楼板',where);g=Mesh()
    import wan_gallery
    wan_gallery.floors(level)
    g.extrude('paint',[flat(t,16.991) for t in [a,b,c,w(-150,-288),w(-142,-308),w(-132,-311),w(-123,-298)]],-Z*.272)
    g.done('二层展厅 / 迎向湖光',level)

    return level
