"""Two campus buses sighted in the WHU April 2024 gallery.
The local +Y axis points to the front and X to the passenger door side.
Vehicle frame starts on pavement, halfway between axles.
"""
from geo import *
from dataclasses import replace
from functools import lru_cache
from types import SimpleNamespace
import actors,kit,ornament,cine,mats,bicycles
from ornament import label
from math import copysign
PHOTO=json.loads((ROOT/'reference/geography/shuttle_cameras.json').read_text('utf8'))
WHITE,CREAM='white','cream'
# Adopt the short XMQ6606 proportions for the reconstructed diesel vehicle.
# This is an engineering reference, not the fleet registration.
HYP=json.loads((ROOT/'reference/geography/shuttle_hypotheses.json').read_text('utf8'))
PHOTO[CREAM]=HYP['XMQ6606DYD6D']['reprojections']
BLACK=('16181d',.428,.104)
STEEL=('b6b5b2',.287,.747)
RIM=('d3d6d8',.264,.715)
CHROME=('bdc2c6',.114,.903)
TAPE=('adabad',.431,.667)
BLUE=('70b3e6',.247,.132)
LAMP=('f5ecda',.251,.641)
VIOLET=('373943',.319,.573)
RUBBER=('202124',.673,.047)
ORANGE=('dc7922',.255,.327)
RED=('9c1c2a',.352,.12)
CURTAIN=('264cb1',.674,.018)
MIRROR=('70838b',.068,.892)
@lru_cache(None)
def fit(which):
    d=SimpleNamespace(**PHOTO[which]['dimensions']);d.white=which==WHITE
    d.axle=d.wheelbase*.5
    d.w=d.width*.5
    d.track=(d.w-d.shoulder-.086) if d.white else .85
    return d
@lru_cache(None)
def enamel(which):
    colour='edeef1' if which==WHITE else 'd6c4a7'
    m,n=mats.make('珞珈校巴 / '+('瓷白' if which==WHITE else '香槟色'),colour)
    p=n.coord()
    h=n.split(p)[2]
    dust=n.noise(n.scale(p,(1,.58,1.56)),9.783,4,.627,.107)
    speckle=n.noise(p,164.,2,.651)
    trace=n.mul(n.ramp(h,.306,.784,.52,.016),n.ramp(dust,.358,.741,0.,.782))
    paint=n.mix(colour,'826754',trace)
    n.output(n.pbr(paint,n.ramp(dust,.306,.767,.293,.442),.194 if which==WHITE else .268,
        nrm=n.bump(speckle,.000057,.16),**{'Coat Weight':.784,'Coat Roughness':.131,'Coat IOR':1.504}))
    return m
@lru_cache(None)
def laminate(tint,trans,rough):
    m,n=mats.make('胶合玻璃 / '+tint,tint)
    p=n.coord()
    z=n.bump(n.noise(n.scale(p,(.914,1.124,1.713)),1.143,3,.544),.00117,.113)
    paint=n.pbr(tint,rough,.253,nrm=z,**{'Coat Weight':.753,'Coat Roughness':.058})
    direct=n.shader('BsdfTransparent',Color='e8f1f2')
    w=n.n('LayerWeight');n.wire(.22,w.inputs['Blend'])
    strength=n.ramp(w.outputs['Facing'],.119,.891,trans,.194)
    n.output(n.blend(paint,direct,strength))
    return m
def glass():return laminate('12191f',.244,.069)
def windscreen():return laminate('3c494d',.831,.046)
def clear():return laminate('959a97',.86,.081)
@lru_cache(None)
def indicator():
    m,n=mats.make('珞珈山路 / 方向灯','d98514')
    amount=n.n('Value')
    for i in range(5):
        for a,v0 in [(0,.025),(1,3.44),(2,8.52),(8,6.31),(9,1.117),(10,.025),(16,.025)]:
            channel(amount.outputs[0],'default_value',i*17+a-3,v0)
    n.output(n.pbr('ca6712',.218,.212,**{'Emission Color':'ff930e','Emission Strength':amount.outputs[0]}))
    return m
def profile(w,front,back,z,r=.146):
    return [v(sx*(w-r)+cos(t)*r,(front if sy>0 else -back)-sy*r+sin(t)*r,z)
        for i,(sx,sy)in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
        for t in np.linspace(i*pi/2,(i+1)*pi/2,11)]
def shell(g,m,d,levels,cap=False):
    rows=[profile(d.w-k,d.front-f,d.rear-b,z,r) for z,k,f,b,r in levels]
    if not d.white:
        # Separate the tangent faces at the four corners to keep the long
        # side highlight from stretching diagonally across the entire roof.
        def extra(row):
            result=[]
            for i,pt in enumerate(row):
                result.append(pt)
                if i%11==10:
                    right=row[(i+1)%len(row)]
                    for t in (.021,.121,.34,.661,.88,.979):result.append(mix(pt,right,t))
            return result
        rows=[extra(row) for row in rows]
    g.grid(m,rows,wrap=True,sm=True)
    if cap:g.face(m,rows[-1])
def bez(a,b,c,t):
    return mix(mix(a,b,t),mix(b,c,t),t)
def arcbox(w,h,r,samples=7):
    return [(sx*(w/2-r)+r*cos(t),sy*(h/2-r)+r*sin(t))
        for i,(sx,sy)in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
        for t in np.linspace(i*pi/2,(i+1)*pi/2,samples)]
def raised(g,m,c,u,z,width,height,radius,thickness=.022):
    n=u.cross(z)
    pts=[c+u*x+z*h for x,h in arcbox(width,height,radius)]
    g.extrude(m,pts,n*thickness)
def plate(g,where,car,d,front=True):
    side=1 if front else -1
    y=d.front+.017 if front else -d.rear-(.019 if d.white else .038)
    p=v(0,y,.448 if d.white else (.504 if front else .868))
    size=.477 if d.white else .444
    g.box(BLACK,p,(size+.075,.043,.196))
    g.box(('7cbd71',.369,.145) if d.white else ('ddb944',.33,.204),p+side*Y*.024,(size,.009,.149))
    g.box(('#afd4ae' if d.white else '#eaca6c'),p+side*Y*.031+Z*.043,(size-.01,.003,.055))
    for sign in (-1,1):
        g.cylinder(STEEL,p+X*sign*(size*.411)+Y*side*.029+Z*.057,p+X*sign*(size*.411)+Y*side*.036+Z*.057,.006,7)
    # Made-up registration, softened under the lens.
    label('鄂A·D01893' if d.white else '鄂A·W1893',BLACK,p+Y*side*.0345,.084,where,pi if front else 0,extrude=.0004,
        fname='simhei.ttf',spacing=.971 if d.white else 1.025,parent=car)
def base(g,d,m):
    f,b,r,w=d.front,d.rear,d.wheel_radius,d.w
    top=d.sill if d.white else .955;rim=d.arch
    footer=d.apron
    tail=b-.184;head=f-.189
    for sg in (-1,1):
        x=w*sg
        for axle in [-d.axle,d.axle]:
            # A real cut-out with room for the steered tyre and a return lip.
            exponent=1. if d.white else .704
            def shoulder(t):return copysign(abs(t)**exponent,t)
            path=[v(x,axle-rim,footer-.011)]+[v(x,axle-rim*shoulder(cos(t)),r+rim*shoulder(sin(t)))for t in np.linspace(0.,pi,49)]+[v(x,axle+rim,footer-.011)]
            arch=path[1:-1]
            g.grid(m,[arch,[v(x,p.y,.894) for p in arch]],sm=False,flip=sg<0)
            g.grid(RUBBER,[path,[p-X*sg*(.489 if not d.white and axle<0 else .398) for p in path]],flip=sg<0)
            g.tube(m,[p+X*sg*.006 for p in path],.022,8)
            g.tube(BLACK,[p-X*sg*.007 for p in path],.014,8)
            g.box(RUBBER,(sg*(w-.148),axle-rim-.031,.302),(.215,.034,.287))
        # Keep the wheels out of the sill. Sides are described in their true
        # fore-and-aft coordinates, including the unequal overhangs.
        for a,k in [(-tail,-d.axle-rim),(-d.axle+rim,d.axle-rim),(d.axle+rim,head)]:
            g.block(m,min(x,x-sg*.037),max(x,x-sg*.037),a,k,footer,.895)
            band=.594 if d.white else .724
            g.box(TAPE,v(x+sg*.003,(a+k)*.5,band),(.009,k-a,.047))
            g.box(STEEL,v(x+sg*.006,(a+k)*.5,band-.027),(.01,k-a,.006))
            g.box(('tint',m,.805),v(x-sg*.017,(a+k)*.5,footer+.023),(.04,k-a,.047))
        g.block(m,min(x,x-sg*.034),max(x,x-sg*.034),-tail,head,.8945,top+.001)
        if d.white:
            for dy in [-.977,.969]:
                g.box(TAPE,v(x+sg*.0024,dy,.425),(.004,.004,.278))
                for h in [.319,.526]:g.cylinder(STEEL,v(x,dy+.03,h),v(x+sg*.005,dy+.03,h),.006,9)
        for dy in [f-.598,-b+.42]:
            if not d.white or (dy>0 and sg==1):continue
            g.ball(TAPE,v(x,dy,.477),(.023,.097,.032),13,7)
            g.ball(ORANGE,v(x+sg*.018,dy,.477),(.013,.074,.021),14,7)
        g.box(BLACK,(sg*(d.track-.164),0,.366),(.094,2.16,.164))
    # Radiused corners, bottom skirts and closure across the ends.
    for end in (-1,1):
        if d.white and end>0:continue
        y=f if end>0 else -b
        levels=[(footer,.087),(footer+.018,.048),(footer+.063,.012),(.478,.002),(.665,.0),(.829,.0)]
        if not d.white:
            # The face progressively returns around the front and rear jambs.
            # Recess both light assemblies into the cladding.
            for side in [-1,1]:
                rows=[]
                for z,cut in levels[:3]+[(.477,0.),(.566,.0),(.596,.0),(.632,.0),(.725,.0),(.867,.0),(.904,.0),(.929,.0),(.956,.0)]:
                    row=[]
                    for x in (*np.linspace(0,.536,6),.579,.604,.661,.724,.788,.836,.862,*[.862+(.183-cut)*sin(k) for k in np.linspace(.156,pi/2,16)]):
                        yc=max(0.,x-.862)
                        inset=max(0.,min(1.,(z-.566)/.031,(.943-z)/.032,(x-.524)/.061))
                        depth=.183-math.sqrt(max(.0,(.183-cut)**2-yc*yc))
                        row.append(v(x*side,y-end*(depth+inset*.048),z))
                    rows.append(row)
                g.grid(m,rows,flip=side*end>0)
            continue
        for side in [-1,1]:
            path=[[v(side*(w-.183+(.183-cut)*sin(t)),y+end*((.183-cut)*cos(t)-.183),z)for t in np.linspace(0,pi/2,15)]for z,cut in levels]
            path.extend([[v(side*(w-.183+.183*sin(t)),y+end*(.183*cos(t)-.183),top+.001)for t in np.linspace(0,pi/2,15)]])
            g.grid(m,path,flip=end*side>0)
            g.box(m,(side*(w-.035),y-end*.187,(top+footer)*.5),(.063,.059,top-footer))
        path=[[v(t*(w-.183),y-end*cut,z)for t in [-1.,1.]]for z,cut in levels+[(top+.001,.0)]]
        g.grid(m,path,flip=end>0)
    if not d.white:
        for sg in [-1,1]:
            g.box(BLACK,v(sg*.436,-.124,.334),(.094,5.304,.119))
            for dy in (-d.axle,d.axle):
                path=[v(sg*.468,dy+.612*t,.273+.095*t*t) for t in np.linspace(-1.,1.,14)]
                for pa,pb in zip(path,path[1:]):g.beam(BLACK,pa,pb,.088,.034)
        g.box(VIOLET,(.119,.014,.344),(.497,1.316,.235))
        g.ball(SEAL0,(0.,-d.axle,.36),(.148,.236,.19),21,9)
        g.cylinder(SILL0,v(.48,-.59,.332),v(.48,-2.908,.299),.038,18)
        g.cylinder(BLACK,v(-.626,-d.axle,.358),v(.626,-d.axle,.358),.079,18)
        for y0,y1 in [(-2.977,-2.19),(-1.121,1.101),(2.195,2.559)]:g.block(BLACK,-.723,.723,y0,y1,.316,.541)
    else:
        for y0,y1,w0 in [(-2.561,d.axle-.529,1.462),(d.axle-.529,d.axle+.529,1.201),(d.axle+.529,2.561,1.446)]:
            g.block(BLACK,-w0/2,w0/2,y0,y1,.325,.541)
def mirror(g,d,sg):
    if not d.white:return coach_mirrors(g,d,sg)
    w=d.w;side=sg
    # Long curb-side arm clears the door. The driver's mirror is closer.
    y=d.front-.028
    off=.238 if sg<0 else .373
    h=1.234
    a=v(sg*(w-.115),y,h)
    b=a+v(sg*off,.094,.108)
    c=b+Y*(.068 if sg<0 else .216)+Z*.143
    g.tube(BLACK,[a,a+v(.006*sg,.091,0),b-Z*.082,b,c],.017,9)
    g.cylinder(BLACK,a+Z*.07,b+Z*.026,.014,8)
    q=rotz(.167*sg)
    raised(g,BLACK,c-q@Y*.043,-(q@X),Z,.196,.363,.066,.087)
    raised(g,MIRROR,c-q@Y*.044,(q@X),Z,.168,.331,.051,.003)
    g.cylinder(BLACK,c-Z*.19,c-Z*.084,.023,9)
    raised(g,BLACK,a-Y*.086,-X,Z,.13,.128,.028,.118)
    g.ball(BLACK,b+Z*.003+X*sg*.096,(.065,.035,.066),15,10,q)
    g.ball(MIRROR,b-Y*.027+X*sg*.097,(.057,.017,.055),15,10,q)
def pane(g,d,sg,points,offset,material,shrink):
    # Points lie in the side elevation (Y, Z); follow the body taper.
    g.face(material,[v(sg*(d.w+offset-shrink(z)),y,z) for y,z in points][::sg])
def line(g,m,d,sg,a,b,r,shrink,offset=.012):
    fn=lambda y,z:v(sg*(d.w+offset-shrink(z)),y,z)
    g.cylinder(m,fn(*a),fn(*b),r,7)
def wipers(g,d,y0,y1,z):
    for side in [-1,1]:
        a=v(.373*side+.256,y0,z)
        b=v(.395*side-.189,y1,z+.121)
        g.cylinder(BLACK,a,b,.011,8)
        g.cylinder(BLACK,b+X*.019,b+v(.007,.023,.028),.017,7)
        axis=v(.348,0,.027)
        g.beam(BLACK,b-axis,b+axis,.025,.018)
        g.beam(BLACK,b-axis-Y*.015,b+axis-Y*.015,.012,.024)
def condenser(g,p):
    # Short vented cowls as in the cherry-season profile.
    for sg in (-1,1):
        row=[(-.342,.017),(-.342,.142),(-.321,.167),(-.111,.208),(0,.224),(.235,.216),(.328,.177),(.342,.138),(.342,.019)]
        body=[p+v(.462*sg,y,z) for y,z in row]
        if sg<0:g.extrude('paint',body,X*.924)
        for i in range(18):
            y=-.231+i*.0271
            a=p+v(.464*sg,y,.058)
            g.box(('393b43',.575),a+Z*(.044+.02*cos(y*10)),(.005,.013,.089+.038*cos(y*9.6)))
        for dx in np.linspace(.0,.336,9):
            a=p+v((dx+.07)*sg,.342,.087)
            g.box(TAPE,a,(.027,.004,.071))
    g.box(VIOLET,p+v(0,0,.016),(.764,.617,.023))
def lettering(where,car,d):
    for side in (-1,1):
        scriptwork(where,car,d,side)
        z=1.024 if d.white else 1.096
        tag='福建校友会赠' if d.white else ('山西校友会赠' if side==-1 else '赠会友校西山')
        label(tag,RED,v(side*(d.w+.0051),(-2.59 if d.white else -2.591),z-.014),
              .064 if d.white else .105,where,side*pi/2,extrude=.0007,fname='simhei.ttf',parent=car)
        if not d.white:
            label('核载18人',BLACK,v(side*(d.w+.005),1.063,1.036),.112,where,side*pi/2,extrude=.00067,parent=car,fname='msyh.ttc')

def windface(g,d,mat):
    # Slightly bowed front laminate. Black ceramic frit at its head and foot.
    f=d.front
    def nose(x,z,pad=.0):
        drop=max(0.,z-1.176)
        return v(x*(1.-drop*.039),f+.064-.131*drop**1.47-.067*x**2-.049*abs(x)**10+pad,z)
    width=.949
    def level(x,t):
        lo=1.044+.037*x*x+.197*(abs(x/width)**7.1)
        return mix(lo,2.413-.069*x**6,t)
    def patch(m,a,b,pad):
        g.grid(m,[[nose(x,level(x,t),pad)for x in np.linspace(-width,width,43)]for t in np.linspace(a,b,6)],flip=True)
    patch(BLACK,.0,.104,.0)
    patch(windscreen(),.1039,.951,.0)
    patch(BLACK,.951,1.,.0)
    for s in (-1.,1.):
        g.grid(BLACK,[[nose(s*x,level(x,t),.006)for x in [.882,.916,.941]] for t in np.linspace(0,1,18)],flip=s==1)
    g.tube(BLACK,[nose(x,level(x,0),.005) for x in np.linspace(-width,width,51)],.013,8)
    # The blank factory styling view shows a small tapered centre panel.
    # Retain dark pockets as photographed on the WHU version.
    front=f+.012
    ring=arcbox(.271,.151,.047,9)
    for mat0,q,y0 in [(mat,1.19,.0),(STEEL,1.049,.009),(SEAL0,1.,.012)]:
        pts=[v(x*q*(1.+1.208*z),front+y0,.735+z*q)for x,z in ring]
        g.extrude(mat0,pts,Y*.0097)
    for i in range(9):
        g.box(('252a2e',.553),(-.094+.0235*i,front+.022,.737),(.012,.005,.096))
    g.cylinder(('848c95',.31,.577),v(0,front-.007,.909),v(0,front+.009,.909),.031,24)
    g.ring(STEEL,v(0,front+.009,.909),Y,.031,.003,23,6)
    # A shallow white licence plate recess on the continuous lower valance.
    raised(g,mat,v(0,front-.009,.439),-X,Z,.715,.261,.068,.012)
    g.tube(('tint',mat,.766),[v(x,front+.011,.536+.026*(1.-(x/.303)**2))for x in np.linspace(-.303,.303,17)],.0075,9)
    white_nose(g,d,mat)
    wipers(g,d,f+.078,f+.086,1.143)
def whitebus(g,d,m):
    w=d.w;front=d.front;back=d.rear;s=d.sill;z=d.header;h=d.roof
    glass_side=glass()
    # Continuous black belt and pilasters. Lower edge at 1.3 m above deck datum.
    def inset(z):return max(0,z-s)*.034
    # Rear glass, and the corner return panels. Side lights have a second layer
    # at the sliding window only. Keep the driver visible from the street.
    for u in [-1,1]:
        x=u*w
        Z0=s+.029
        def turn(hh):
            amt=max(0.,hh-(z-.284))/.284
            return 1.-sqrt(max(0.,1.-amt*amt))
        def near(z):return front-.192-.13*max(0,z-s)**1.58-.221*turn(z)
        def tail(z):return -back+.126+.068*max(0,z-s)+.206*turn(z)
        hhs=sorted(set([s]+list(np.linspace(s,z-.281,19))+[z-.284+.284*sin(a)for a in np.linspace(.01,pi/2,24)]+[z]))
        for end in [-1,1]:
            sheets=[]; trim=[]
            for hh in hhs:
                t=(hh-s)/(z-s)
                if end>0:
                    a=v(u*(w-inset(hh)),near(hh),hh)
                    b=v(u*(w-.014-inset(hh)),front-.021-.133*t**1.66,hh)
                    c=v(u*(.898-inset(hh)),front-.028-.134*t**1.66,hh)
                else:
                    a=v(u*(w-inset(hh)),tail(hh),hh)
                    b=v(u*(w-.033-inset(hh)),-back+.068*(hh-s),hh)
                    c=v(u*(w-.211-inset(hh)),-back-.005+.068*(hh-s),hh)
                sheets.append([bez(a,b,c,k)for k in np.linspace(0,1,14)])
                trim.append(a+v(.008*u,0,0))
            g.grid(m,sheets,flip=u*end<0)
            g.tube(m,trim,.032,9)
            if end>0:g.tube(m,[trim[-1]-Y*.167,trim[-1],trim[-3],trim[-6]],.031,9)
            g.tube(TAPE,[p+v(u*.025,end*.013,0)for p in trim],.012,9)
            if end>0:
                g.grid(BLACK,[[row[-1]+Y*.005,row[-6]+Y*.008]for row in sheets if row[0].z<2.365])
        g.box(TAPE,(x+u*.002,.0,s-.017),(.012,front+back-.294,.031))
        g.box(BLACK,(x,.0,s+.013),(.014,front+back-.341,.036))
        split=[-1.908,-.988,-.051,.904,1.849] if u<0 else [-1.918,-.844,.189,1.181,1.981]
        # Single-span windows and the metal cover strip at every mullion.
        for i in range(len(split)+1):
            def lo(hh):return split[i-1]if i else tail(hh)
            def hi(hh):return split[i]if i<len(split) else near(hh)
            g.grid(glass_side if i!=5 else windscreen(),
                [[v(u*(w-inset(hh)),y,hh)for y in (lo(hh),hi(hh))]for hh in hhs],flip=u<0)
            for k in [lo,hi]:
                if k is lo and i>0:continue
                right=(k is hi and i==5);left=(k is lo and i==0)
                if right or left:
                    g.tube(BLACK,[v(u*(w-inset(hh)-.013),k(hh)+(-.039 if right else .039),hh) for hh in hhs],.032,8)
                else:
                    line(g,BLACK,d,u,(k(s),s),(k(z),z),.021,inset,-.009)
                    line(g,TAPE,d,u,(k(s),s),(k(z),z),.0057,inset,.0124)
            for zz,h1,h2 in [(z,z-.063,z),(s,s,s+.031)]:
                pane(g,d,u,[(lo(h1),h1),(hi(h1),h1),(hi(h2),h2),(lo(h2),h2)],.006,BLACK,inset)
            if (u==-1 and i==5) or (u==1 and i==1):
                y1,y2=(1.987,2.591) if i==5 else (lo(s)+.124,hi(s)-.117)
                for v0 in (y1,y2,(y1+y2)*.5):
                    line(g,BLACK,d,u,(v0,1.434),(v0,2.266),.019,inset,.018)
                for h0 in [1.451,2.261]:
                    line(g,BLACK,d,u,(y1,h0),(y2,h0),.021,inset,.017)
                line(g,STEEL,d,u,(y1,1.459),(y2,1.459),.004,inset,.04)
        # White face fillet. Bring the bright, rounded silhouette back to
        # the lower apron along both vertical seams.
        for x1,t0 in [(front-.205,1),(-back+.094,-1)]:
            if t0<0:g.tube(TAPE,[v(x+u*.002,-back+.121,h1)for h1 in [.305,.352,.847,s]],.023,8)
        g.ball(indicator() if u>0 else ORANGE,v(x,front-1.01,.914),(.017,.079,.034),16,8)
        g.ball(RED,v(x-u*.072,-back+.048,.958),(.021,.042,.082),14,8)
    # Entrance in the right-hand front bay, as indicated by the internal handrail.
    for k in [.189,.685,1.181]:
        g.tube(BLACK,[v(w+.013-inset(q),k,q)for q in [.336,s,z-.051]],.027,8)
    for k in [.436,.932]:
        g.box(BLACK,(w+.015,k,.886),(.036,.465,1.026))
        raised(g,('222930',.075,.583),v(w+.036,k,.865),Y,Z,.424,.927,.042,.007)
        g.box(STEEL,(w+.043,k,.421),(.006,.362,.008))
    # Rear glazing and rear lamps.
    g.grid(glass_side,[[v(x,-back-.005+.068*(hh-s),hh)for x in (-(w-.182),w-.182)] for hh in [s,z]])
    for sg in [-1,1]:
        a=v(sg*.825,-back-.009,1.019)
        g.ball(RED,a,(.098,.033,.183),17,9)
        g.ball(ORANGE,a-Z*.18,(.096,.025,.043),17,9)
    g.box(BLACK,(0,-back-.015,.889),(1.106,.029,.347))
    for k in range(8):g.box('joint',(0,-back-.029,.734+.043*k),(1.093,.02,.012))
    for k in [-1,1]:
        y=1.591 if k>0 else -1.228
        condenser(g,v(0,y,h+.002))
    # Round the front and back caps separately from the centre of the roof.
    white_cap(g,d,m)
    windface(g,d,m)
    for sg in [-1,1]:mirror(g,d,sg)

def bus(where,which,inside=True):
    d=fit(which);m=enamel(which)
    car=empty('校园巴士 / 车身',where);car.rotation_mode='QUATERNION'
    g=Mesh();base(g,d,m)
    (whitebus if d.white else cream)(g,d,m)
    plate(g,where,car,d);plate(g,where,car,d,False)
    lettering(where,car,d)
    g.done('瓷白 / 福建校友会赠' if d.white else '米色 / 山西校友会赠',where,parent=car,edge=.0045)
    car['photo_keys']=', '.join(PHOTO[which]['cameras'])
    car['bus_type']=which
    if inside:interior(where,car,d)
    return car


def white_nose(g,d,m):
    """Four recessed optical cells. Each bezel shares a boundary with the shell."""
    f=d.front;ap=d.apron;w=d.w;z1=d.sill
    def face(x,z):
        k=abs(x)/w
        roll=max(0.,(.457-z)/(.457-ap))
        return v(x,f+.007-.022*k*k-.175*k**12-.061*roll**2.6+.008*math.exp(-((z-.58)/.023)**2),z)
    for side in (-1,1):
        for low in (False,True):
            za,zb=(ap,.578) if low else (.578,z1+.002)
            ux=.739 if low else .727;uz=.425 if low else .797
            # sample from each straight boundary to a rounded triangular aperture
            perimeter=[]
            N=25
            for a,b in [((0,za),(w,za)),((w,za),(w,zb)),((w,zb),(0,zb)),((0,zb),(0,za))]:
                perimeter.extend([(mix(a[0],b[0],k/N),mix(a[1],b[1],k/N))for k in range(N)])
            rim=[]
            for x,z in perimeter:
                t=atan2((z-uz)*(.178 if low else .151),(x-ux)*(.115 if low else .152))
                h=1.-.152*cos(3*t)
                if low:h=1.-.101*cos(4*t)-.039*cos(3*t)
                rim.append((ux+.181*h*cos(t),uz+(.113 if low else .15)*h*sin(t)+.013*cos(t)))
            def bevel(pair,s=1.,dep=0.):
                x,z=pair
                p=face(side*(ux+s*(x-ux)),uz+s*(z-uz))
                return p-dep*Y
            g.grid(m,[[face(side*mix(x,x1,k),mix(z,z0,k))for (x,z),(x1,z0)in zip(perimeter,rim)]
                  for k in (0,.156,.345,.53,.684,.897,1.)]+[[bevel(p,k,q) for p in rim]
                  for k,q in [(.977,.003),(.92,.019),(.85,.047),(.844,.053)]],True,flip=side>0)
            g.grid(BLACK,[[bevel(p,k,q) for p in rim]for k,q in [(.846,.052),(.824,.059),(.791,.079),(.686,.1),(.03,.11)]],True,flip=side>0,caps=False)
            pos=v(side*(ux+.007),f-.073,uz)
            q=Q(Z,-side*.089);n=q@Y
            if low:
                for j in range(-2,3):
                    g.box(VIOLET,pos+Z*.023*j,(.217-.009*j*j,.011,.009),q)
                c=pos+X*side*.044
                g.cylinder(CHROME,c,c+n*.032,.045,18)
                g.cylinder(LAMP,c+n*.031,c+n*.034,.034,16)
                g.ball(clear(),c+n*.034,(.038,.01,.038),17,9,q)
            else:
                # Dark, almost flush, unlit headlights with a clear cover.
                c=pos+Z*.006
                g.cylinder(SEAL0,c-n*.059,c,.099,34)
                body=[[c+q@v(r*cos(t),a,r*sin(t)) for t in np.linspace(0,tau,41)]for r,a in [(.093,0),(.088,.013),(.073,.006),(.046,.011),(.032,.017)]]
                g.grid(CHROME,body)
                g.cylinder(LAMP,c,c+n*.019,.038,22)
                g.ball(clear(),c+n*.016,(.082,.018,.082),25,11,q)
                g.ring(RIM,c+n*.014,n,.088,.0051,37,6)
                g.ball(indicator() if side==1 else ORANGE,c-X*side*.101-Z*.039,(.023,.014,.019),14,9,q)
        # Lower pan and quarter return.
        g.grid(m,[[face(side*x,ap)+Z*h-Y*t for x in np.linspace(0,w,35)]for h,t in [(0,0),(-.005,.024),(.004,.135),(.017,.376)]])
        path=[(d.front-.353,ap), (d.front-.295,ap+.013),(d.front-.237,ap+.044),(d.front-.203,ap+.099),(d.front-.189,ap+.156),(d.front-.189,.624),(d.front-.189,z1)]
        g.tube(TAPE,[v(side*(w-.001),y,h)for y,h in path],.029,10)
        g.grid(m,[[face(side*w,z),v(side*w,f-.238,z)] for z in np.linspace(ap,z1,18)],flip=side>0)
    for x in [-.362,.362]:
        g.cylinder(TAPE,v(x,f,.425),v(x,f+.009,.425),.019,13)
SEAL0=('171d24',.254,.179)
def white_cap(g,d,m):
    """Continuous roof radii, rolled over the front splash of sky-blue paint."""
    w=d.w;f=d.front;b=d.rear
    z=d.header;h=d.roof
    roof=[(z-.004,.039,.51,.332,.092),(z+.031,.043,.521,.358,.116),
          (h-.061,.059,.558,.38,.148),(h-.026,.106,.605,.405,.184),
          (h-.007,.161,.667,.471,.216),(h,.211,.699,.519,.259)]
    shell(g,m,d,roof,True)
    for sg in [-1,1]:
        for end in [-1,1]:
            a=f if end>0 else -b
            def boundary(z):
                amt=max(0.,z-(d.header-.284))/.284
                bend=1.-sqrt(max(0.,1.-amt*amt))
                return a-end*((.192+.13*max(0,z-d.sill)**1.58+.221*bend) if end>0 else .126+.068*max(0,z-d.sill)+.206*bend)
            z0=2.346 if end>0 else 2.362
            def curve0(k):
                hh=z0+(h-z0)*sin(k*pi/2)
                advance=(.066 if end>0 else .026)+(.58 if end>0 else .499)*(1.-cos(k*pi/2))
                return hh,advance
            outer=[]
            for k in np.linspace(0,1,25):
                hh,amt=curve0(k)
                outer.append([v(t*sg*(w-.176*k**2-.038),a-end*(amt+.069*t**8),hh+.006)for t in np.linspace(0.,1.,21)])
            g.grid(BLUE if end>0 else m,outer,flip=sg*end>0)
            # A separate rolled shoulder closes the small triangular side between
            # windscreen and rain gutter instead of exposing a vertical end cut.
            border=[]
            for row in outer:
                hh=row[-1].z
                pt=row[-1]
                h0=min(d.header,hh)
                t=max(0.,(hh-d.header)/(h-d.header))
                left=v(sg*(w-.034*(h0-d.sill)-.14*t**2),boundary(h0)-end*(.033+.153*t),hh)
                control=v(sg*(w-.023-.167*t*t),pt.y,hh)
                border.append([bez(left,control,pt,u)for u in np.linspace(0.,1.,11)])
            g.grid(BLUE if end>0 else m,border,flip=sg*end<0)


@lru_cache(None)
def weave():
    m,n=mats.make('校巴 / 人字纹提花织物','4d518c')
    co=n.coord()
    x,y,z=n.split(co)
    a=n.math('ABSOLUTE',n.math('FRACT',n.mul(x,9.156)))
    tooth=n.math('ABSOLUTE',n.add(a,-.5))
    yz=n.add(n.mul(y,12.536),n.mul(z,12.254))
    b=n.math('FRACT',n.add(yz,n.mul(tooth,-1.126)))
    trace=n.noise(co,122.,2,.653,.843)
    ink=n.mix('25264a','484d8a',n.ramp(b,.193,.372))
    layer=n.mix(ink,'5389ae',n.ramp(n.add(n.mul(trace,.231),b),.828,.968))
    tufts=n.noise(co,534.,2,.673)
    shade=n.mix(layer,'9993ac',n.ramp(tufts,.412,.735,.006,.503))
    n.output(n.pbr(shade,.696,.057,nrm=n.bump(tufts,.00064,.487),**{'Sheen Weight':.21}))
    return m
HANDLE=('e89817',.343,.091);VINYL=('929597',.463,.063)
POLE=('b8b9bb',.334,.329)
def floors(d):
    base=.696 if d.white else .736
    step=.147 if d.white else .156
    # longitudinal and transverse limits of the tread plates
    return base,step,[(0.,.987,-d.rear+.1,-.902),(.277,.978,1.164 if d.white else 1.085,d.front-.163)]
def seats(d):
    # x, y of the support, passenger, transfer case / driver seat
    if d.white:
        return [
        (-.523,2.174,'司机',True),
        (-.638,1.098,'河',False),(-.666,.182,'晴',False),
        (-.628,-.713,'竹',False),(-.666,-1.613,'辛',False),
        (.666,-.103,'',False),(.666,-.967,'文',False),(.604,-1.816,'枫',False),
        (-.677,-2.657,'佳',False),(-.226,-2.657,'',False),(.226,-2.657,'晨',False),(.677,-2.657,'',False)]
    return [
        (-.525,1.877,'司机',True),(.123,1.887,'',False),(.666,1.887,'',False),
        (-.624,.923,'河',False),(-.06,.923,'',False),(.666,.923,'文',False),
        (-.624,.043,'磊',False),(-.06,.043,'佳',False),
        (-.624,-.844,'',False),(-.06,-.844,'晨',False),(.666,-.844,'晴',False),
        (-.617,-1.748,'竹',False),(-.06,-1.748,'',False),(.666,-1.748,'舒',False),
        (-.677,-2.681,'辛',False),(-.226,-2.681,'',False),(.226,-2.681,'枫',False),(.677,-2.681,'',False)]
def cushion(g,d,x,y,base,driver):
    # Cushion top used by the seating solver and check_coach.
    h=base+.458
    fabric=weave() if d.white and not driver else ('716959',.766) if not driver else ('484b50',.642)
    q=Q(X,.147)
    plastic=VINYL if not driver else BLACK
    p=v(x,y-.161,base+.744)
    g.box(plastic,p-q@Y*.032,(.429,.072,.677),q)
    g.box(fabric,p+q@Y*.032,(.374,.072,.588),q)
    g.box(fabric,v(x,y+.071,h-.053),(.429,.429,.106))
    g.box(plastic,v(x,y+.074,h-.117),(.441,.443,.041))
    lift=next((floors(d)[1]for lo,hi,a,b in floors(d)[2] if lo<abs(x)<hi and a<y+.091<b),0.)
    for sg in [-1,1]:
        g.box(POLE,(x+sg*.165,y+.018,base+.174+lift*.5),(.024,.262,.314-lift))
        g.box(TAPE,(x+sg*.165,y+.018,base+.012+lift),(.056,.327,.024))
        for sy in [-.119,.156]:
            g.cylinder(STEEL,v(x+sg*.165,y+sy,base+.011+lift),v(x+sg*.165,y+sy,base+.03+lift),.012,6)
    c=v(x,y-.189,base+1.053)
    if d.white and not driver:
        # Two real openings per grip, with yoke and rounded edge at the top.
        g.box(plastic,c-q@Z*.059,(.412,.086,.08),q)
        row=[]
        for l in np.linspace(-1,1,29):row.append(c+q@v(l*.19,-.009,.098-.019*l*l-.042*l**10))
        g.tube(HANDLE,row,.0206,10)
        g.tube(HANDLE,[p-q@Z*.106 for p in row],.0172,9)
        for k in [-1,0,1]:
            e=row[14*(1+k)]
            g.tube(HANDLE,[e-q@Z*.118,e,e+q@Z*.006],.021,10)
    else:
        g.box(('d9d0be',.733) if not driver else fabric,c,(.417,.133,.228),q)
        g.box(fabric,c+q@Z*.131,(.328,.126,.119),q)
def rider(where,car,d,x,y,name,driver,index):
    base,step,decks=floors(d)
    who=replace(actors.member(11),uniform='male_casualsuit05',name='司机',jacket='3b6597',pack='',glasses=False) if driver else replace(actors.member(name),pack='')
    # Avoid duplicating coats of students on the pavement outside.
    outer={'晴':'7e4739','枫':'56596c','辛':'a17a64','竹':'68745d','舒':'d2afa7','文':'655e55','佳':'805566','晨':'927a63','河':'9facae'}
    if not driver:who=replace(who,jacket=outer.get(name,who.jacket))
    shift={'佳':.04,'文':.035,'磊':.019,'枫':.014,'晴':.008,'辛':.005,'司机':.026}.get(who.name,0)
    r={'晨':.0088,'河':.0058,'辛':.0246,'枫':.0134,'佳':.0291,'竹':.008,'磊':.0175,'文':.02472,'晴':.0241,'舒':.0097,'司机':.012}[name]
    r+={'司机':.02003,'佳':.01622,'文':.0012,'辛':-.00299,'枫':.00076,'晴':.01662,'河':.00023}.get(name,.0)
    if not d.white:r+={'司机':.00127,'晴':.0,'河':.00038,'文':-.00134,'佳':-.01693,'舒':.0031,'枫':.00059,'竹':.00034,'辛':.00021}.get(name,.0)
    person=actors.Player(who,where,v(x,y+.049+shift,base),pi,0);person.ob.parent=car
    kit.style(person,False)
    high=any(hi>abs(x)>lo and a<y+.421<b for lo,hi,a,b in decks)
    if high:r-=.00785 if d.white else .00872
    feet=step if high else .0
    person.ob['seated_on_bus']=[float(x),float(y),float(high),float(base),float(feet),float(driver)]
    p={'dining':.054+.019*(index%5),'grip':.293,'footdeck':feet}
    gesture=''
    if driver:
        p.update({'.L':v(.214,-.354,.819),'.R':v(-.216,-.358,.811),'dir.L':(-.31,-.36,.67),'dir.R':(.31,-.36,.67),'grip':.945,'dining':.093})
        look=lambda f:(-.077+.138*sin(f*.036+.8),.054)
        defaults=p
        p=lambda f:drive_pose(person,d,defaults,f)
    elif name in (['晴','文','佳'] if d.white else ['文']):
        import students
        students.phone(person,'6f4943' if name=='晴' else '263448',level=False)
        gesture='phone'
        look=lambda f:(.027*sin(.026*f+index),.367+.062*cos(.054*f+index))
        p['dining']=.146
    else:
        p['knees']=(.513+.208*(index%3)*.5,.778-.13*(index%2))
        look=lambda f:(.437*cos(.014*f+index*2.746),.115+.158*sin(.023*f+index))
        if not d.white and name=='晴':look=lambda f:(-.599+.21*cos(.033*f),-.073+.075*cos(.037*f+.3))
    person.animate('sit',chair=.451+r,look=look,custom=p,gesture=gesture)
def handholds(g,d,base):
    roof=d.roof
    for side in [-1,1]:
        x=side*.385
        p=v(x,-2.338,roof-.266)
        g.cylinder(POLE,p,p+Y*3.701,.017,11)
        for y in [-2.313,-1.227,-.219,.858,1.33]:
            c=v(x,y,p.z)
            g.cylinder(POLE,c,c+Z*.208,.014,11)
            g.cylinder(STEEL,c+Z*.144,c+Z*.211,.026,12)
            g.ring(TAPE,c,Y,.019,.008,11,6)
        for i in range(10):
            y=1.191-i*.356
            c=v(x,y,p.z)
            g.cylinder(VINYL,c-Y*.021,c+Y*.021,.029,11)
            grip=c-Z*.134
            g.box(VINYL,c-Z*.052,(.014,.033,.096))
            path=[grip+v(0,u,z)for u,z in arcbox(.139,.082,.021,5)]
            g.tube(clear(),path+[path[0]],.011,9)
    # Guard by the entry and divider at the driver's seat.
    x=.391
    for y in [.18,1.204]:
        a=v(x,y,base)
        g.cylinder(POLE,a,a+Z*(roof-base-.101),.021,12)
        g.cylinder(STEEL,a,a+Z*.112,.032,12)
        g.cylinder(POLE,a+Z*.752,v(.967,y,base+.752),.019,12)
    if d.white:
        g.box(('cfcecb',.254,.146),v(.681,.193,base+.358),(.556,.031,.655))
    for y in [1.591,-1.228]:
        g.box(VINYL,v(.0,y,roof-.127),(.412,.262,.052))
        for j in range(4):g.box(BLACK,v(.0,y-.043+j*.023,roof-.154),(.171,.011,.009))
@lru_cache(None)
def pleats():
    m,n=mats.make('山西号 / 背光褶帘','eee4b2')
    co=n.coord()
    p=n.split(co)[1]
    stripe=n.math('SINE',n.mul(n.add(p,2.686),105.72))
    effect=n.mix('817255','f6e6a6',n.ramp(stripe,-.977,.937))
    c=n.mix(effect,'d4c891',n.ramp(n.noise(co,215.,2,.621),.248,.725,0.,.408))
    n.output(n.thin(c,.314,.785,**{'Emission Color':effect,'Emission Strength':.258,'Sheen Weight':.26}))
    return m
def interior(where,car,d):
    g=Mesh();f=d.front;b=d.rear
    base,rise,decks=floors(d)
    well=d.arch+.016
    for a0,b0 in [(-b+.15,-d.axle-well),(-d.axle+well,d.axle-well),(d.axle+well,f-.203)]:
        g.block(('575458',.62),-.978,.978,a0,b0,base-.164,base)
    for sy in [-1,1]:
        core=.524 if not d.white and sy<0 else .559
        g.block(('575458',.62),-core,core,sy*d.axle-well,sy*d.axle+well,base-.134,base)
    for sg in [-1,1]:
        for sy in [-1,1]:
            g.box(RUBBER,v(sg*(.538 if not d.white and sy<0 else .575),sy*d.axle,.581),(.027,2*well,.513))
    for x0,x1,ya,yb in decks:
        for sg in [-1,1]:
            g.box(('716e74',.611),v(sg*(x0+x1)*.5,(ya+yb)*.5,base+rise-.009),((x1-x0),yb-ya,.018))
            xi=(x0+x1)*.5*sg
            for y0 in (ya+.009,yb-.009):g.box(('595c5f',.582),v(xi,y0,base+rise*.5),(x1-x0,.017,rise))
            if x0>.0:g.box(('595c5f',.582),v(x0*sg,(ya+yb)*.5,base+rise*.5),(.017,yb-ya,rise))
    cabin_origin=(f-b)/2-(.074 if d.white else .294)
    fascia=f+b-(1.168 if d.white else 1.563)
    g.box(('d1d0c7',.67),v(0,cabin_origin,d.roof-.092),(d.width-.386,fascia-.091,.042))
    for side in [-1,1]:
        g.box(('e2dfd6',.407),v(side*.811,cabin_origin,d.roof-.138),(.219,fascia,.092))
        g.box(('light','f3f1e5',.357),v(side*.779,cabin_origin,d.roof-.187),(.044,fascia-.015,.014))
    # Windshield base, wheel, instrument hood and fare terminal.
    turn=seats(d)[0]
    a,axis=helm(d)
    offset=.0 if d.white else .093
    g.box(('363d44',.579),v(.0,f-.219-offset,base+.548),(1.685,.284,.211))
    g.ball(('212831',.541),v(turn[0],f-.306-offset,base+.624),(.343,.222,.114),19,9)
    g.cylinder(BLACK,a-.382*axis,a,.047,18)
    steering_gear(where,car,d)
    g.box(('343844',.516),v(.095,f-.496,base+.642),(.139,.181,.218),Q(X,.371))
    g.box(('326856',.437),v(.094,f-.513,base+.734),(.113,.081,.031),Q(X,.371))
    for side in [-1,1]:
        positions=([-2.095,-.919,-.06,1.874] if side<0 else [-2.106,-.88,.081,1.361]) if d.white else ([-2.882,-1.573,-.081,1.184] if side<0 else [-2.686,-1.283,-.267,.827])
        for i,along in enumerate(positions):
            sheets=[]
            for h in [d.sill+.027,d.sill+.143,d.sill+.308,d.sill+.395,d.sill+.567,d.header-.046]:
                gather=1.006-.46*math.exp(-((h-d.sill-.373)/.128)**2)
                if d.white:
                    sheets.append([v(side*(.948+.014*cos(k*1.347)),along+gather*(k*.014-.119),h+.006*sin(k*1.16)) for k in range(18)])
                else:
                    shift=1.0 if side>0 and i<2 else gather*.316
                    sheets.append([v(side*(.971+.017*cos(k*1.163)),along+shift*(k*.011-.214),h+.006*sin(k*1.074)) for k in range(40)])
            g.grid(CURTAIN if d.white else pleats() if side>0 and i<2 else ('cabe8a',.697),sheets,sm=True)
            if d.white or side<0 or i>1:g.box(('365399',.623) if d.white else ('948d66',.624),v(side*.952,along,d.sill+.366),(.052,.133,.064))
    if d.white:handholds(g,d,base)
    for i,(x,y,name,driver) in enumerate(seats(d)):
        cushion(g,d,x,y,base,driver)
        if name:rider(where,car,d,x,y,name,driver,i)
    g.done('织物座椅 / 乘车人与吊环',where,parent=car,edge=.012)
    cabin=cine.light('校巴 / 天光反弹','AREA',v(-.156,-.48,2.361),'fff6ed',14.837,(.672,3.147),v(-.277,-.249,1.116),where)
    cabin.parent=car;cabin.visible_glossy=False


def cream(g,d,m):
    # The 18-place combustion bus. The two photographs show opposite flanks.
    f,b,s,w,z,h=d.front,d.rear,d.sill,d.w,d.header,d.roof
    lo=.955
    def pull(hh):return .053*max(.0,hh-s)**1.34
    def fore(hh):return f-.041-.303*max(0,hh-lo)**1.33
    def aft(hh):return -b+.049*max(0,hh-lo)**1.24
    def side_f(hh):return fore(hh)-.142
    def side_b(hh):return aft(hh)+.217
    for sg in [-1,1]:
        x=w*sg
        def axial(y,h,pad=0):return v(sg*(w-pull(h)+pad),y,h)
        # Horizontal lower body with pressed swage over the wheel.
        upper=[(-b+.177,s),(1.442,s),(1.576,1.407),(2.142,1.077),(2.301,1.032),(f-.177,1.003)]
        g.grid(m,[[axial(y,hh) for y,hh in row]for row in [[(y,lo-.009)for y,k in upper],upper]],flip=sg<0)
        g.tube(m,[axial(y,h1-.087,.006)for y,h1 in upper],.012,9)
        for e in [-1,1]:
            mid=d.axle*e
            lip=[(mid-.791,.889),(mid-.595,.889),(mid-.527,.92),(mid-.417,.982),(mid-.237,1.022),(mid-.024,1.034),(mid+.181,1.031),(mid+.375,.999),(mid+.527,.925),(mid+.603,.891),(mid+.791,.891)]
            g.grid(m,[[axial(y,k+dh,dp) for y,k in lip]for dh,dp in [(.014,.0),(.0,.016),(-.019,.016),(-.034,.0)]],flip=sg>0)
        for a,bb in [(-b+.273,-2.417),(-.979,.936),(2.361,2.541)]:
            g.tube(m,[axial(a,.88,.006),axial(bb,.88,.006)],.014,8)
        for ya,end in [(side_f,1),(side_b,-1)]:
            grid=[]
            for hh in np.linspace(lo,z,31):
                y=ya(hh)
                x0=w-pull(hh)
                c0=v(sg*x0,y,hh)
                if end>0:
                    c1=v(sg*(x0-.016),fore(hh),hh)
                    c2=v(sg*(x0-.172),fore(hh),hh)
                else:
                    c1=v(sg*(x0-.025),aft(hh),hh)
                    c2=v(sg*(x0-.246),aft(hh),hh)
                grid.append([bez(c0,c1,c2,k)for k in np.linspace(0.,1.,14)])
            g.grid(m,grid,flip=sg*end<0)
            g.tube(m,[r[0] for r in grid],.024 if end==1 else .041,10)
        # Side windows with softly rounded black ceramic frit. Geometry and
        # handles on the two sides are intentionally asymmetric.
        bars=[None,-1.584,-.081,1.432] if sg==-1 else [None,-1.62,-.114,.746,1.425]
        for i,(yl,yr) in enumerate(zip(bars,bars[1:])):
            def a(hh):return side_b(hh) if yl==None else yl
            zs=[s,s+.081,z-.279,z-.107,z]
            g.grid(laminate('121f22',.529,.046),[[axial(y,hh)for y in (a(hh),yr)]for hh in zs],flip=sg<0)
            for hh,p in [(s+.018,.067),(z-.037,.151)]:
                line(g,BLACK,d,sg,(a(hh),hh),(yr,hh),p*.501,pull,-p*.405)
            for y,delta in ((a,.017),(lambda h:yr,.0)):
                width=.054 if i>0 or delta<.012 else .046
                g.tube(BLACK,[axial(y(hh)+delta,hh,-.021)for hh in zs],width,9)
            if i==0 or (sg<0 and i==1) or (sg==1 and i==1):
                y0,y1=a(s)+.103,yr-.081
                z0=(1.761 if i==0 else 1.579)
                for dy in [y0,y1,(y0+y1)*.5]:
                    line(g,BLACK,d,sg,(dy,z0),(dy,z-.116),.021,pull,.015)
                for ht in [z0,z-.105]:
                    line(g,BLACK,d,sg,(y0,ht),(y1,ht),.028,pull,.015)
                line(g,STEEL,d,sg,(y0,z0+.01),(y1,z0+.01),.0034,pull,.043)
            if not i:
                shape=[(a(z),z),(a(z)+.184,z)]+[(a(z)+.179-.179*cos(t),z-.162+.160*sin(t))for t in np.linspace(pi/2,0,12)]
                pane(g,d,sg,shape,.011,BLACK,pull)
        # Driver and forward passenger glass, raked down to the cowl.
        corner=[(1.432,s),(1.57,1.405),(2.141,1.078),(2.304,1.027),(side_f(1.008),1.008)]
        if sg==1:
            # Small lower curb-view window in the otherwise black mask.
            pane(g,d,sg,corner+[(side_f(s),s)],.003,laminate('192627',.539,.048),pull)
            upper0=[corner[0],(1.771,1.274),(1.951,1.342),(2.387,1.35),(2.421,1.041),(side_f(1.008),1.008),(side_f(s),s)]
            pane(g,d,sg,upper0,.007,BLACK,pull)
            g.tube(BLACK,[axial(y,h,.004)for y,h in ((1.92,1.34),(2.36,1.34),(2.39,1.101),(2.24,1.139),(1.932,1.317))],.026,8)
        else:pane(g,d,sg,corner+[(side_f(s),s)],.003,BLACK,pull)
        g.grid(windscreen(),[[axial(y,hh) for y in [1.431,side_f(hh)]]for hh in np.linspace(s,z,21)],flip=sg<0)
        g.tube(BLACK,[axial(y,hh,.004)for y,hh in corner],.014,8)
        g.tube(BLACK,[axial(side_f(hh)-.034,hh,-.007)for hh in np.linspace(1.007,z,20)],.041,9)
        for hh in [s+.006,z-.045]:
            line(g,BLACK,d,sg,(1.423,hh),(side_f(hh),hh),.068,pull,-.036)
        shape=[(1.421,z-.021),(side_f(z),z),(side_f(z-.28),z-.281),(side_f(z-.225)-.106,z-.184),(side_f(z-.17)-.19,z-.152),(1.421,z-.152)]
        pane(g,d,sg,shape,.014,BLACK,pull)
        for h0 in [s+.071,z-.206]:
            line(g,BLACK,d,sg,(1.487,h0),(side_f(h0),h0),.026,pull,.011)
        line(g,BLACK,d,sg,(1.942,s+.053),(1.942,z-.197),.023,pull,.014)
        g.box(TAPE,(x+sg*.013,.999,1.168),(.027,.147,.072))
        g.box(ORANGE,(x+sg*.03,.999,1.169),(.022,.114,.051))
        # Fine raised rubber seals and latches at the doors.
        def seam(points):
            g.tube(('433f36',.491),[axial(y,hh,.021)for y,hh in points],.0056,8)
        def latch(y,h0):
            p=axial(y,h0,.012)
            raised(g,BLACK,p,Y*sg,Z,.207,.071,.034,.019)
            g.box(('39373a',.289),p+X*sg*.02+Z*.009,(.027,.167,.018))
        if sg<0:
            seam([(1.52,.921),(1.438,1.075),(1.438,s),(1.438,z-.012)])
            latch(1.601,1.166)
            # Side cooling intake in the skirt, just ahead of the rear axle.
            p=v(-w-.006,.222,.565)
            raised(g,TAPE,p,-Y,Z,.796,.242,.015,.007)
            for i in range(3):
                c=p+Y*(i-1)*.253-X*.007
                raised(g,BLACK,c,-Y,Z,.223,.197,.01,.007)
                for k in range(7):g.box(STEEL,c+Z*(k-3)*.026-X*.012,(.009,.231,.007))
                for k in range(10):g.box(SILL0,c+Y*(k-4.5)*.022-X*.014,(.012,.004,.198))
        else:
            for dy in [-.114,.746]:seam([(dy,d.apron),(dy,.876),(dy,1.447),(dy,z-.01)])
            for dy in [-.114,.746]:line(g,TAPE,d,sg,(dy,1.45),(dy,z-.012),.0047,pull,.048)
            latch(.149,1.191)
            g.box(BLACK,(x+.016,.139,1.188),(.029,.158,.128))
            g.box(('1d5e46',.436),(x+.008,-.459,1.152),(.016,.168,.097))
            g.cylinder(('d2b750',.347),v(x,-.29,1.164),v(x+.026,-.29,1.164),.059,15)
            g.cylinder(RED,v(x+.027,-.29,1.164),v(x+.033,-.29,1.164),.027,15)
            g.box(('ab2b4a',.364),(x+.013,-.189,1.311),(.015,.063,.077))
        fy=-2.368 if sg<0 else -.613
        fz=.832 if sg<0 else .594
        g.box(STEEL,(x+.016*sg,fy,fz),(.035,.191,.164))
        g.box(m,(x+.034*sg,fy,fz),(.014,.181,.147))
        g.box(('2e74b4',.357),(x+.041*sg,fy+.023,fz),(.014,.061,.108))
        mirror(g,d,sg)
    # End windows. The precise frontal grille is not visible in the two views.
    for end in [-1,1]:
        fn=fore if end>0 else aft
        def pos(t,hh,k=0.):
            return v((w-pull(hh)-(.158 if end>0 else .21))*t,fn(hh)+end*(k+.047*(1.-t*t)),hh)
        ranges=[(lo-.004,1.043,BLACK),(1.043,1.295,laminate('141b21',.061,.054)),(1.295,z-.071,windscreen()),(z-.071,z,BLACK)] if end>0 else [(lo-.006,s,m),(s,s+.047,BLACK),(s+.047,z-.07,glass()),(z-.07,z,BLACK)]
        for h1,h2,col in ranges:
            g.grid(col,[[pos(t,hh)for t in np.linspace(-1,1,22)]for hh in np.linspace(h1,h2,10)],flip=end>0)
        for sg in [-1,1]:
            g.grid(BLACK,[[pos(sg*t,hh,.004)for t in [.956,1.014]] for hh in np.linspace(1.044 if end>0 else s,z,20)],flip=sg*end>0)
        p=v(0,f+.018 if end>0 else -b-.021,.401)
        raised(g,('tint',m,.944),p-Y*.042*end,-X*end,Z,1.764,.124,.052,.032)
    wipers(g,d,fore(1.139)+.069,fore(1.259)+.079,1.139)
    kinglong_trim(g,d,m)
    # High primrose roof with no white rooftop modules.
    ytop=f-fore(z);ytail=b+aft(z)
    levels=[(z-.022,.044,ytop+.046,ytail+.017,.151),(z-.003,.041,ytop-.023,ytail-.016,.149),(z+.019,.043,ytop-.025,ytail-.015,.148),
       (z+.083,.047,ytop+.032,ytail-.004,.169),(h-.142,.061,ytop+.118,ytail+.041,.186),
       (h-.072,.095,ytop+.177,ytail+.108,.221),(h-.025,.161,ytop+.287,ytail+.186,.277),
       (h-.004,.235,ytop+.373,ytail+.258,.291),(h,.312,ytop+.462,ytail+.347,.343)]
    shell(g,m,d,levels,True)
    for sg in [-1,1]:
        g.tube(('tint',m,.81),[v(sg*(w-.038),y,z+.014)for y in (side_b(z)+.018,side_f(z)+.037)],.011,8)
SILL0=('898783',.46,.624)


# Same outlines as the red name on the left pylon. In the cream bus photograph
# the characters progress from the front to the back on BOTH sides. Each glyph keeps its handedness.
def scriptwork(where,car,d,side):
    import school_mark
    ys=([-.954,-1.355,-1.81,-2.16] if side<0 else [-2.16,-1.81,-1.355,-.954]) if d.white else ([-.748,-1.214,-1.63,-2.060] if side<0 else [-.769,-1.203,-1.649,-2.031])
    zs=([1.073,1.081,1.078,1.074] if d.white else [1.189,1.182,1.157,1.192])
    heights=([.278,.277,.151,.266] if d.white else [.282,.281,.143,.264])
    centres=[v(side*(d.w+.0058),y,z) for y,z in zip(ys,zs)]
    school_mark.sign(where,'车身烤漆 / 毛体校名'+('门侧' if side>0 else '驾驶侧'),centres,heights,
                     ('a11a29',.415,.136),rot=side*pi/2,depth=.00036,parent=car)

def helm(d):
    row=seats(d)[0]
    return v(row[0],row[1]+.461,floors(d)[0]+.849),v(0,-.632,.775).normalized()
@lru_cache(None)
def steercurve(white):
    # Bicycle-model angle at the front axle, smoothed for the steering column.
    if not white:return {i:0. for i in range(-12,112)}
    import shuttle as ch
    raw={}
    for f in range(-12,89):
        s=ch.distance(f);g=ch.geometry(s)
        q=ch.geometry(s-.29);r=ch.geometry(s+.29)
        body=sum((g[1,k][0]-g[0,k][0] for k in (-1,1)),v())
        direct=sum((r[1,k][0]-q[1,k][0]for k in (-1,1)),v())
        raw[f]=atan2(body.cross(direct).z,body.dot(direct))
    return {k:12.56*sum(w*raw[k+j]for j,w in enumerate((1,3,5,7,9,7,5,3,1),-4))/41 for k in range(-8,85)}
def drive_pose(actor,d,prop,f):
    params=dict(prop)
    a,axis=helm(d)
    steering=steercurve(d.white)[f]
    radius=.197
    # Alternate push-pull grip. A returning hand opens and slides over the
    # lacquer while the other hand turns the rim.
    a0=.805
    u=-steering*pi/(2*a0)
    push=math.asin(.961*sin(u))*a0*2/pi
    rest=actor.rest
    for sg,side in [(1,'.L'),(-1,'.R')]:
        phase=pi-.165-push if sg>0 else .165+push
        arm=Q(axis,phase)@X
        slip=(1.-sg*cos(u))*.5 if d.white else .084
        center=a+arm*radius
        rot=rotz(pi)
        n=rot@axis;r=rot@arm
        pd=rot@(center-actor.ob.location)
        span=rest['finger2-1'+side][0]-rest['finger5-1'+side][0]
        dc=rest['finger3-1'+side][0]-rest['palm'+side][0]
        align=actors.align(dc,-n*.927+.477*r,span,sg*r.cross(n))
        # The wheel has a 36 mm section. Each finger needs a different reach.
        align=Q(n.cross(r),.087)@align
        release_slip=smooth((slip-.477)/.591) if d.white else 0.
        point=pd+r*(.05234+.002*release_slip)+n*.022
        params[side]=point-align@dc
        params['pole'+side]=v(sg*.554,.413,-.794)
        finger={}
        for i,curves in enumerate([(10,46,94.11),(10,58,106.58),(12,44,85.62),(17,24,44.44)],2):
            release=(0,6,20)
            angles=[radians(t-u*release_slip)for t,u in zip(curves,release)]
            finger[i]=[-n*cos(a)-r*sin(a)for a in angles]
        # Rest the thumb across the face near the index finger so the spokes
        # pass behind the thumb on the return stroke, even at full lock.
        lateral=sg*r.cross(n)
        finger[1]=[-.861*n-.522*r+.092*lateral,-.724*n-(.691+.083*release_slip)*r+.191*lateral,
                   -(.028-.211*release_slip)*n+.023*r+.977*lateral]
        params['hand'+side]=(align,finger)
    return params
def steering_gear(where,car,d):
    a,axis=helm(d)
    g=Mesh()
    g.ring(BLACK,v(),axis,.197,.018,128,24)
    g.cylinder(BLACK,-axis*.05,.013*axis,.076,24)
    g.cylinder(STEEL,.013*axis,.014*axis,.034,18)
    for j in range(3):
        u=Q(axis,j*tau/3)@X
        # The blade is wide in the plane of the wheel. Keep the narrow
        # edge in the normal direction and dish it gently towards the hub.
        v0=axis.cross(u)
        def spoke(pt,width,half):
            return [pt+v0*width+axis*half,pt-v0*width+axis*half,pt-v0*width-axis*half,pt+v0*width-axis*half]
        g.grid(BLACK,[spoke(u*.041-axis*.008,.027,.009),spoke(u*.114-axis*.004,.021,.008),
            spoke(u*.167-axis*.001,.013,.006),spoke(u*.191,.013,.006)],True,False,caps=True)
        g.grid(RIM,[spoke(u*.067+axis*.004,.009,.002),spoke(u*.157+axis*.007,.007,.002)],True,False,caps=True)
    wheel=g.done('方向盘 / 随前轴转动',where,p=a,parent=car,edge=.0039)
    wheel.rotation_mode='QUATERNION'
    for f,angle in steercurve(d.white).items():channel(wheel,'rotation_quaternion',f,Q(axis,angle))
    linear(wheel)


def coach_mirrors(g,d,sg):
    # King's short stalk at the driver's window and longer split stalk over
    # the curb, with the blind-spot mirror above it. Parts plate 82-1151.
    x=d.w;f=d.front
    p=v(sg*(x-.037),f-.268,1.272)
    q=rotz(.301*sg)
    raised(g,BLACK,p-Y*.078,Y*sg,Z,.164,.201,.047,.062)
    a=p+v(sg*.158,.043,.036)
    b=a+v(sg*.048 if sg<0 else sg*.099,.049 if sg<0 else .34,.033)
    g.tube(BLACK,curve([p-Z*.021,a,b,b+Z*.105],6),.021,12)
    g.tube(CHROME,curve([p+Z*.028,a+Z*.03,b+Z*.036],6),.012,9)
    c=b+Z*.188
    u=q@X;n=q@Y
    raised(g,BLACK,c-.029*n,-u,Z,.185,.285,.053,.064)
    raised(g,RIM,c+.011*n,-u,Z,.191,.293,.059,.037)
    raised(g,MIRROR,c-.036*n,u,Z,.164,.251,.036,.007)
    if sg<0:return
    a=v(sg*(x-.057),f-.583,2.122);tip=a+v(.103,.513,.036)
    raised(g,BLACK,a+.007*X,Y,Z,.086,.158,.017,.036)
    g.tube(BLACK,[a+Z*.063,a+v(.059,.033,.092),tip+v(0,-.162,.047),tip],.013,9)
    g.tube(BLACK,[a-Z*.057,a+v(.079,.076,-.034),tip],.014,9)
    g.ball(BLACK,tip,(.134,.096,.039),23,12,Q(X,-.214))
    g.ball(MIRROR,tip-Z*.017-Y*.012,(.119,.081,.024),21,11,Q(X,-.231))
def kinglong_trim(g,d,m):
    """Front and rear detail after the unlettered short series (catalogue 54,
    82 and the two oblique photographs), preserving the WHU silver side rub strip.
    """
    f=d.front;w=d.w;b=d.rear
    # Chrome-bounded diagonal mesh grille.
    p=v(0,f+.002,.785)
    raised(g,CHROME,p,-X,Z,1.123,.211,.032,.009)
    raised(g,BLACK,p+.01*Y,-X,Z,1.099,.196,.028,.006)
    for k in range(6):
        for i in range(19):
            u=(i-9)*.055+(k%2-.5)*.027
            c=p+v(u,.018,(k-2.5)*.029)
            g.box(RIM,c,(.023,.009,.014),Q(Y,.397))
    # Paired reflectors and a separate row of running lights under one lens.
    for sg in (-1,1):
        q=rotz(-sg*.092)
        u=q@X*sg;n=q@Y
        c=v(.792*sg,f-.050,.777)
        def outline(r):
            points=[(.218,.162),(-.206,.126),(-.214,.042),(-.193,-.068),(-.112,-.146),(-.023,-.164),(.108,-.164),(.208,-.149),(.219,-.067),(.219,.069)]
            return [(x*r,y*r) for x,y in points]
        def lensband(material,lo,hi,r):
            ring=[]
            for xx,zz in outline(r):
                a=c+u*xx+Z*zz
                ring.append(a-Y*(.066*max(.0,(abs(a.x)-.855)/.171)**2.45))
            g.extrude(material,[q+n*lo for q in ring],n*(hi-lo))
        lensband(m,-.083,.013,1.122)
        lensband(BLACK,-.052,.025,1.025)
        lensband(RIM,.026,.032,.994)
        lensband(SILL0,.033,.038,.949)
        for j,r0 in enumerate([-.111,.013,.147]):
            a=c+n*(.039-.012*(j==2))+u*r0+Z*.038
            g.cylinder(RIM,a,a+n*.014,.067 if j!=2 else .046,18)
            g.cylinder(BLACK,a+n*.015,a+n*.016,.047 if j!=2 else .032,18)
            g.ring(CHROME,a+n*.016,n,.046 if j!=2 else .035,.009,23,6)
            g.ball(ORANGE if j==2 else LAMP,a+n*.016,(.029,.012,.033),13,8,q)
        for i in range(7):
            a=c+n*.038+Z*(-.081-.014*sin(i*.484))+u*(.048*i-.123)
            g.cylinder(CHROME,a,a+n*.017,.019,14)
            g.cylinder(LAMP,a+n*.018,a+n*.02,.013,14)
        lensband(clear(),.061,.065,.981)
        # Rounded bezel wraps to the return at the side.
        xx=np.linspace(-.214,.221,17)
        def curved(x,z,offset=0.):
            a=c+u*x+Z*z
            return a+n*(.057+offset)-Y*(.066*max(.0,(abs(a.x)-.855)/.171)**2.45)
        pts=[curved(x,.127+.033*(x+.214)/.435)for x in xx]
        pts+=[curved(.221,z)for z in np.linspace(.149,-.145,15)]
        pts+=[curved(x,-.158+.039*max(0.,(-.105-x)*10.)**2) for x in xx[-2::-1]]
        pts+=[curved(-.211,z)for z in np.linspace(-.092,.112,9)]
        g.tube(CHROME,pts+pts[:1],.008,8)
        # Lateral silver return on both front corners.
        a=v(sg*(w-.057),f-.154,.777)
        g.box(('9a9d9b',.258,.528),a,(.099,.143,.268),Q(Z,-.052*sg))
        g.box(clear(),a+sg*X*.052,(.011,.135,.243),Q(Z,-.052*sg))
        for k in range(9):
            g.box(RIM,a+sg*X*.053+Y*(k-4)*.016,(.009,.003,.215))
        g.tube(BLACK,[a+sg*X*.047-Y*.101+Z*t for t in [-.218,.231]],.005,7)
        # Inset lower fog/auxiliary lights.
        outline0=[(.198,.071),(-.187,.081),(-.197,-.074),(.266,-.066)]
        p=v(.484*sg,f+.009,.524)
        g.extrude(BLACK,[p+z*Z+x*u for x,z in outline0],n*.012)
        for j in range(3):g.box(SEAL0,p+n*.015+Z*(j-1)*.039,(.368,.012,.011),q)
        a=p+n*.024+u*.092
        g.cylinder(CHROME,a,a+n*.022,.044,16);g.cylinder(LAMP,a+.021*n,a+.024*n,.031,16)
        # Rear aluminium hatch with flush combination lamps wrapping the ends.
        a=v(sg*.811,-b+.031,.775)
        raised(g,BLACK,a,X,Z,.376,.266,.025,.012)
        raised(g,RED,a-Y*.013,X,Z,.364,.251,.023,.017)
        raised(g,('cb2a32',.15,.27),a-Y*.031+Z*.036,X,Z,.347,.152,.029,.013)
        for z in [-.112,-.087]:
            g.box(ORANGE,a-Y*.031+Z*z,(.342,.029,.019))
        g.box(RED,(sg*(w-.056),-b+.09,.776),(.114,.169,.241),Q(Z,.174*sg))
        g.box(('bf2734',.167,.304),(sg*(w-.023),-b+.112,.793),(.043,.157,.174),Q(Z,.214*sg))
        g.box(ORANGE,(sg*(w-.021),-b+.115,.681),(.041,.149,.026),Q(Z,.218*sg))
        g.box(RED,(.756*sg,-b-.029,.464),(.171,.024,.047))
    # Real grille badge silhouette at model scale, no fictional fleet data.
    for sign in (-1,1):
        a=v(0,f+.047,.998) if sign==1 else v(0,-b-.027,1.185)
        g.cylinder(BLACK,a,a+sign*Y*.009,.079,31)
        g.ring(CHROME,a+sign*Y*.011,Y,.077,.0061,33,8)
        t=[v(sign*x,.016*sign,h)for x,h in [(.052,-.034),(.009,.006),(-.037,.047),(-.012,.012),(-.053,-.034)]]
        g.tube(CHROME,[a+c for c in t],.008,8)
    hatchcenter=v(0,-b-.021,.924)
    g.tube(('5e564d',.414),[hatchcenter+v(x,0,z)for x,z in arcbox(1.19,.744,.041)+[arcbox(1.19,.744,.041)[0]]],.0064,7)
    raised(g,CHROME,hatchcenter-Y*.009+Z*.132,X,Z,1.107,.084,.034,.024)
    raised(g,BLACK,hatchcenter-Y*.012-Z*.271,X,Z,.09,.037,.012,.014)
    # Cant rail over the windscreen and shallow header above the two wipers.
    def strip(t,he,off):
        y=f-.041-.303*(he-.955)**1.33+.05*(1.-t*t)
        return v(.811*t,y+.014+off+.029*smooth((he-2.275)/.083),he)
    g.grid(BLACK,[[strip(t,h,.0)for t in np.linspace(-1,1,35)]for h in [2.291,2.327,2.358,2.393,2.422,2.452]],flip=True)
    g.tube(SEAL0,[strip(t,2.452,.0)for t in np.linspace(-1,1,37)],.011,8)
    for sy in [-1,1]:
        g.tube(BLACK,[strip(sy,z,.0) for z in np.linspace(1.007,2.415,24)],.027,11)
    g.box(RED,(0,-b+.043,2.276),(.463,.031,.058))
    g.cylinder(STEEL,v(.737,-1.356,.29),v(1.034,-1.11,.276),.036,17)
    # A small terminal warning plate at the side of the vent.
    for sg in [-1,1]:
        if sg<0:
            g.box(('376787',.316),(-w-.009,-.245,.635),(.018,.106,.097))
            g.box(ORANGE,(-w-.021,-.245,.651),(.011,.084,.027))
