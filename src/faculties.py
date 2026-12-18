"""East and West courts. Local coordinates start on the south face of each building.
Survey basis and the inferred lower corridors are described in docs/樱顶东西院.md."""
from geo import *
from dataclasses import dataclass
from functools import lru_cache
import mats,cine,ornament,roofs,avenue,oldlib,dorm,garden,weather,students
from ornament import panel,blocks,framed,sash,label
from unit import track,roll
@dataclass(frozen=True)
class Court:
    law:bool
    x:float
    y:float
    w:float
    d:float
    ori:float
    well_x:float
    well_y:float
    well_w:float
    well_d:float
    east:bool=False
    @property
    def name(self):return '老法学院' if self.law else '老文学院'
    @property
    def anchor(self):return v(self.x,self.y,dorm.TOP)
    @property
    def mid(self):return -.607 if self.law else 1.2715 if self.east else 0.
    @property
    def q(self):return rotz(self.ori)
    def at(self,x,y,z=0):return self.anchor+self.q@v(x,y,z)
    def well(self):
        return (self.well_x-self.well_w*.5,self.well_x+self.well_w*.5,self.well_y-self.well_d*.5,self.well_y+self.well_d*.5)
ART=Court(False,84.47,55.617,32.09,40.147,-.008180358,.063,20.336,11.743,16.328)
LAW=Court(True,-77.514,57.588,34.38,39.441,-.132339591,-.407,20.375,11.741,16.324)
TOP=11.135
BELT=8.252
SCREENS=(2.643,4.444,5.997,7.657,9.276)
NOTE='recorder'
@lru_cache(maxsize=2)
def surfaces():
    mats.interior_woods()
    mats.scans.update({
        'sandlime':('white_plaster_02','ecdcba',2.372,.715,.00098,False,False,1.027,.387),
        'goldstone':('granular_concrete','ead2a7',1.916,.63,.00188,False,True,2.281,.437),
        'stonebrick':('dark_brick_wall','aca38f',1.064,.729,.0031,False,True,1.455,.487),
        'condenser':('white_plaster_02','bbb8a9',1.092,.449,.000218,False,False,.981,.262),
    })
    mats.define('unpainted',mats.plain('文法 / 铸铁旧格栅','464541',.414,.513))
    mats.define('lowtint',mats.plain('文法 / 灰蓝窗','273237',.192,.376,**{'Coat Weight':.423}))
    mats.define('charcoal',mats.plain('隔墙 / 旧色','38342e',.782))
    mats.define('leaded',mats.plain('灰铜 / 窗','6b5f4e',.322,.34))
    return None
def condense(g,x,z,side=1,lod=1):
    p=v(x,-.311,z)
    g.box('condenser',p,(.844,.358,.605))
    g.box('condenser',p+v(0,0,.309),(.856,.362,.018))
    c=p+v(-.076,-.189,.008)
    g.cylinder('joint',c,c-Y*.028,.249,15)
    if lod<=1:
        for j in range(1,12):g.ring('condenser',c-Y*.029,Y,.0228*j,.0046,20,4)
        for j in range(3):
            a=v(.24*cos(j*pi/3),0,.24*sin(j*pi/3))
            g.cylinder('condenser',c-a-Y*.035,c+a-Y*.035,.007,5)
        for a in [-.288,.273]:
            g.box('steel',p+v(a,.032,-.329),(.04,.567,.031))
            g.beam('steel',p+v(a,.013,-.331),p+v(a,.32,-.626),.021)
        g.box('#485266',p+v(.277,-.183,.179),(.155,.019,.067))
        g.box('#ac473a',p+v(.277,-.183,.12),(.155,.018,.033))
        start=p+v(.394,0,-.179)
        g.tube('steel',curve([start,start+v(.093,0,-.019),start+v(.19,.108,-.333),start+v(.183,.372,-.338)],4),.021,7)
def lattice(g,x,y,z,w,h,high=False,inner=False,div=2,trans='glass',bars=0,lod=1):
    # Deep stone reveal carries a second narrow frame on the inside.
    c=v(x,y,z);m='leaded' if high or inner else 'unpainted'
    framed(g,'goldstone' if not inner else 'granite',c+Y*.054,(w+.091,h+.075),.079,.236)
    framed(g,m,c+Y*.101,(w-.034,h-.038),.043,.096)
    g.box('base_stone',c-v(0,.004,h*.5-.012),(w+.171,.356,.081))
    g.box(trans,c+Y*.114,(w-.077,.009,h-.081))
    for k in range(1,div):g.box(m,c+v((k/div-.5)*w,.083,0),(.049,.071,h-.068))
    if not high:
        g.box(m,c+v(0,.09,h*.224),(w-.071,.066,.036))
    if lod<2:
        for j in range(div):
            a=x+w*((j+.5)/div-.5)
            framed(g,m,(a,y+.073,z),(w/div-.06,h-.103),.017,.035)
            g.box('brass',(a+w/div*.331,y+.043,z-.079),(.009,.021,.078))
        for j in range(bars):g.box(m,c+v(((j+1)/(bars+1)-.5)*w,-.067,0),(.019,.025,h-.045))
        if bars:
            for q in [-1,1]:g.box(m,c+v(0,-.077,q*h*.283),(w,.023,.02))
def lintel(g,x,y,z,w=.83,h=.32):
    for k in range(3):g.box('goldstone',(x,y-k*.047,z+k*.043),(w+.198*k,.197+.068*k,h/(k+1)))
def opening(g,detail,where,court,lod):
    x=court.mid
    for sg in [-1,1]:
        g.box('base_stone',(x+sg*1.137,-.102,1.618),(.473,.586,3.321))
        g.box('granite',(x+sg*1.079,-.164,3.91),(.43,.131,.437))
        g.box('goldstone',(x+sg*.869,-.143,1.41),(.103,.177,2.542))
        g.box('walnut',(x+sg*.833,.051,1.416),(.095,.281,2.433))
        if sg==-1:
            detail.box('cedar',(x-.401,.013,1.406),(.771,.121,2.412))
            for zz in [.526,1.355,2.188]:
                framed(detail,'oldred',(x-.401,-.061,zz),(.669,.633),.04,.05)
            detail.box('#b5574a',(x-.422,-.096,1.352),(.628,.023,.915))
            detail.box('paper',(x-.422,-.111,1.354),(.58,.015,.798))
            for j in range(8):
                detail.box('#715c52',(x-.453,-.124,1.627-j*.071),(.312+(j%3)*.031,.006,.014))
            detail.box('brass',(x-.089,-.084,1.246),(.032,.11,.318))
        else:sash(detail,x+.411,.072,1.404,.804,2.416,'cedar',-1.372,-1,3,1,'oldred',.062,.111)
    g.box('base_stone',(x,-.103,2.955),(2.762,.586,.718))
    g.box('granite',(x,-.11,3.548),(1.969,.348,.537))
    g.box('unpainted',(x,-.273,2.769),(1.943,.109,.089))
    g.box('oak',(x,.011,2.646),(1.79,.29,.149))
    g.box('step',(x,-.244,.091),(2.246,.81,.182))
    if lod<2 and not court.east:
        label('文學院' if not court.law else '法學院','#826e5c',(x,-.293,3.54),.318,where,extrude=.007,spacing=1.174)
        g.box('granite',(x-1.129,-.413,1.604),(.379,.054,2.677))
        g.box('paper',(x-1.129,-.461,1.603),(.336,.049,2.59))


def south(c,where,lod=1,inside=True):
    low=Mesh();g=Mesh();hardware=Mesh();edges=Mesh()
    a=c.w*.5;xm=c.mid;grit='sandlime';layered=inside or lod<=1
    panes=[];holes=[(xm-.904,xm+.904,.089,2.752)]
    r=random.Random(4051+int(c.law))
    def window(x,z,w,h,k,lite=2,bars=0):
        holes.append((x-w/2,x+w/2,z-h/2,z+h/2))
        panes.append((x,z,w,h,k,lite,bars))
    # Side pairs rise the full height of the stairs. Two rows have a half-landing.
    nwin=8 if c.law else 14 if c.east else 10
    for j in range(3):
        for k in range(nwin):
            x=xm+(k-(nwin-1)/2)*1.498
            if (j==0 and abs(x-xm)<1):continue
            window(x,SCREENS[j],1.017,1.116 if j<2 else 1.061,0,2,7 if j==0 else 3)
    if not c.law and not c.east:
        for sign in [-1,1]:window(xm+sign*.753,7.592,.962,.916,0)
    for sg in (-1,1):
        # Mullioned stair lights are separate from the square casements.
        for j in range(4):
            x=sg*(a-(3.891 if c.law else 3.744)-j*(.947 if c.law else 1.004))
            window(x,2.497,.571,1.584,0,1,2)
            window(x,5.968,.559,1.874,0,1,2)
        # Reveal, cap and Greek-key relief on the stone piers.
        for x,w in [(sg*(a-1.527),3.038),(sg*(a-(8.423 if c.law else 7.945)),2.299 if c.law else 1.197)]:
            if lod<=1:
                blocks(g,'granite',x-w/2,x+w/2,-.159,1.136,8.016,dx=1.136,dz=.571,depth=.154,gap=.008)
            else:g.box('granite',(x,-.061,4.618),(w,.197,7.194))
            g.box('base_stone',(x,-.127,.376),(w+.131,.421,.772))
            g.box('limestone',(x,-.09,.98),(w+.159,.35,.455))
            g.box('granite',(x,-.077,3.691),(w+.053,.23,.13))
            g.box('goldstone',(x,-.037,8.186),(w+.191,.357,.329))
        x=sg*(a-5.236)
        g.box('goldstone',(x,-.071,1.507),(3.947,.389,.193))
        if lod<=1:
            for j in range(5):
                p=x+(j-2)*.701
                lines=[(-.343,.307),(.307,.307),(.307,-.299),(-.189,-.299),(-.189,.19),(.166,.19),(.166,-.151),(-.038,-.151),(-.038,.029)]
                for pa,pb in zip(lines,lines[1:]):
                    g.beam('limestone',(p+pa[0],-.092,7.771+pa[1]),(p+pb[0],-.092,7.771+pb[1]),.046)
        g.box('base_stone',(sg*(a*.5+1.),-.034,.267),(a-2.,.139,.542))
        g.box('goldstone',(sg*(a*.5+1.),-.043,1.318),(a-2.,.124,.047))
        g.box('granite',(sg*(a*.5+1.),-.048,1.669),(a-2.,.126,.085))
    # Top row. Dark grey brick behind the warm mineral finish of the storeys below.
    for x,w,lite in ([(xm-15.389,2.476,3),(xm+15.099,2.428,3)] if c.east else [])+[(xm-11.492,2.466,3),(xm-7.773,2.425,3),(xm-3.842,3.834,5),(xm,2.692,3),
                     (xm+3.842,3.834,5),(xm+7.773,2.425,3),(xm+11.492,2.466,3)]:
        window(x,9.254,w,1.467,1,lite,8 if abs(x-xm)<.2 else 0)
        g.box('goldstone',(x,-.012,10.086),(w+.306,.247,.264))
        g.box('granite',(x,-.113,8.439),(w+.207,.303,.168))
        if lod<2:
            g.box('joint',(x,-.035,10.289),(w-.028,.091,.326))
            for j in [-1,1]:
                g.box('bronze',(x,-.108,10.285+j*.134),(w,.072,.04))
                ornament.crown_scroll(g,x+j*(w*.5-.073),-.109,10.197,.116,j)
    for x in [-9.297,-6.192,-1.641,1.641,6.192,9.297]:
        g.box('goldstone',(x+xm,-.047,9.618),(.352,.287,2.796))
    panel(low,grit,-a,a,0,-.543,BELT,holes,.349)
    panel(low,'stonebrick',-a,a,.014,BELT,TOP,holes,.339)
    for x,z,w,h,k,lite,bars in panes:
        lattice(hardware,x,.007,z,w,h,k,False,lite,'glass' if layered else 'lowtint',bars,lod)
        if not layered or (k and lod>0):
            hardware.box('charcoal',(x,.572,z),(w+.226,.036,h+.208))
        elif r.random()<.427:
            for sg in [-1,1]:
                k0=r.uniform(.17,.519)
                hardware.box(r.choice(['#aa9d84','#8d8a7f','#8c98a0']),(x+sg*(.49-k0*.5)*w,.438,z),(k0*w,.036,h+.061))
    opening(g,hardware,where,c,lod)
    if c.east:
        for x,z in [(-9.685,3.424),(-1.171,3.622),(8.091,3.336),(10.638,8.035),(7.625,8.082)]:condense(hardware,x+xm,z,lod=lod)
    if lod<=1:
        for x,z in [(-6.713,8.226),(-2.445,8.105),(5.403,8.219),(-5.511,1.828 if not c.law else 3.563),(5.949,3.581)]:
            condense(hardware,x+xm,z,lod=lod)
        if c.law:condense(hardware,-8.039,3.551,lod=lod)
        for sg in [-1,1]:
            x=sg*(a-6.666)
            zz=3.525 if c.law else 1.712
            hardware.tube('iron',[v(x*.49,-.225,zz),v(x*.527,-.184,zz+.133),v(x,-.221,zz+.166),v(sg*a,-.255,zz+.153)],.013,7)
        hardware.cylinder('brass',(xm,0,5.522),(xm,-.51,5.817),.043,10)
        hardware.ball('condenser',(xm,-.565,5.862),(.135,.216,.089),11,6)
    low.done(c.name+' / 南檐下',where)
    g.done(c.name+' / 石柱和窗楣',where,edge=.008 if lod<2 else 0)
    hardware.done(c.name+' / 窗扇、门与挂件',where,edge=.0021 if lod==0 else 0)


def saddle(c,where,lod):
    # Outer and inward pitches around an open court. Mitres run to a continuous rectangular ridge.
    over=1.145 if c.law else 1.637
    width=c.w+2*over;depth=c.d+2*over
    run=5.868+over;rw=width-2*run;rd=depth-2*run
    rise=6.016 if not c.law else 5.744
    lift=.791 if c.law else 1.684
    z=TOP+rise
    base=Mesh();tiles=Mesh();inside=Mesh()
    A=c.w/2+over
    # Front and rear, then right and left.
    for key,st,ang,w in [(0,v(0,-over,TOP),0,width),(1,v(0,c.d+over,TOP),pi,width),
                         (2,v(A,c.d/2,TOP),pi/2,depth),(3,v(-A,c.d/2,TOP),-pi/2,depth)]:
        roofs.face_slope(tiles,st,w,run,rise,1.,run,lift,ang,.228 if key<2 else .239,lod,True,False,False)
        q=rotz(ang)
        p=st+q@v(0.,run,rise);d=w-2*run
        cap=Mesh()
        cap.box('granite',(0,0,.209),(d+.171,.441,.489))
        cap.box('granite',(0,0,.51),(d+.252,.462,.094))
        cap.box('limestone',(0,0,.575),(d+.184,.349,.057))
        for sg in [-1,1]:
            x=(d*.5-.766)*sg
            cap.box('granite',(x,0,.632),(1.594,.473,.277))
            cap.box('limestone',(x+sg*.395,0,.802),(.764,.413,.161))
            if lod<=2:
                for jj in range(3):
                    a=(x+sg*.407)-sg*.424*jj
                    ornament.crown_scroll(cap,a,-.254,.409-.074*jj,.407-.077*jj,sg)
        for xx in (-1.559,1.559):
            cap.box('granite',(xx,0,.294),(.454,.655,.643))
            ornament.crown_scroll(cap,xx,-.367,.291,.218,1)
        cap.box('limestone',(0,0,.604),(2.644,.543,.059))
        for x1 in np.linspace(-w/2+.187,w/2-.187,max(3,round(w/.24))):
            f=clamp((abs(x1)-w/2+run*1.2)/(run*1.2))**3.2
            base.beam('goldstone',st+q@v(x1,.103,lift*f-.246),st+q@v(x1,1.721,.367+lift*f*.734),.097,.162)
        tiles.join(cap,p,q)
    # A narrow attic gallery above an inward-facing tiled skirt. No solid top on the courtyard.
    xo,xp,yo,yp=c.well()
    ri=[(-rw/2,run-over),(rw/2,run-over),(rw/2,c.d+over-run),(-rw/2,c.d+over-run)]
    throat=[(xo+.571,yo+.614),(xp-.571,yo+.614),(xp-.571,yp-.614),(xo+.571,yp-.614)]
    for k in range(4):
        other=(k+1)%4
        # The ridge looks onto a band of attic lights. A shallower return drains into the open well.
        a,b=V(ri[k]),V(ri[other]);delta=b-a
        W=delta.length;theta=atan2(delta.y,delta.x)+pi
        origin=v(*mix(a,b,.5),0)
        panel_band=Mesh();holes=[];n=round(W/3.341);sill=z-2.262;ceiling=z-.524
        for i in range(n):
            x=W*((i+.5)/n-.5)
            wt=W/n*.702
            holes.append((x-wt*.5,x+wt*.5,sill,ceiling))
            lattice(panel_band,x,-.042,(sill+ceiling)*.5,wt,ceiling-sill,True,True,4,'lowtint',lod=max(1,lod))
            panel_band.box('charcoal',(x,.231,(sill+ceiling)*.5),(wt+.057,.024,ceiling-sill+.032))
        panel(panel_band,'goldstone',-W*.5,W*.5,-.031,z-2.657,z+.105,holes,.228)
        panel_band.box('granite',(0,-.025,sill-.192),(W+.136,.38,.224))
        panel_band.box('granite',(0,-.025,z-.021),(W+.095,.396,.255))
        panel_band.box('goldstone',(0,-.033,z-.336),(W+.041,.237,.289))
        inside.join(panel_band,origin,rotz(theta))
        lip=TOP+.94
        r0,r1=throat[k],throat[other]
        base.beam('granite',v(*r0,TOP+.296),v(*r1,TOP+.296),.286,1.267)
        base.beam('limestone',v(*r0,TOP-.174),v(*r1,TOP-.174),.389,.214)
        def pos(t,s):
            a=V((*mix(V(throat[k]),V(throat[other]),t),lip))
            b=V((*mix(V(ri[k]),V(ri[other]),t),z-2.567))
            p=mix(a,b,s);p.z=lip+(z-lip-2.567)*(.52*s+.48*s**1.871)
            return p
        slopes=[[pos(t,s) for t in (0,1)] for s in np.linspace(0,1,15)]
        inside.grid('tiledark',slopes,flip=True)
        inside.grid('base_stone',[[p-Z*.144 for p in line] for line in slopes])
        inside.tube('granite',[pos(0,s)+Z*.1 for s in np.linspace(0,1,14)],.117,8)
        if lod<=2:
            num=round((V(ri[k])-V(ri[other])).length/.232)
            for tt in np.linspace(0,1,num):
                inside.tube('tile',[pos(tt,s)+Z*.044 for s in np.linspace(.001,.998,10)],.059,6)
        base.beam('limestone',pos(0,0)-Z*.088,pos(1,0)-Z*.088,.238,.247)
    base.done(c.name+' / 内檐沟与外挑椽',where)
    tiles.done(c.name+' / 孔雀蓝围脊',where)
    inside.done(c.name+' / 天井屋面',where)
def return_face(c,side,where,lod):
    # In the lightwell view closed room doors still have deep masonry returns.
    back=side==0
    w=c.w if back else c.d
    y=c.d if back else c.d/2.
    x=0 if back else c.w*side/2
    theta=pi if back else side*pi/2
    g=Mesh();glass=Mesh();holes=[]
    pend=0 if back else ((20.243 if c.law else 21.345)-c.d*.5)*side
    center=False if back else (side==1 if c.law else side==-1)
    door=center or (not back and c.law)
    r=random.Random(641+side)
    a=w/2
    d0=2.832 if door else 0.
    # The returning elevations share the module. Number of bays is estimated from the obliques.
    for jx,s in enumerate([-1,1]):
        left,right=sorted([s*d0,s*(a-1.148)])
        span=right-left
        n=5 if not back else 4
        for j in range(n):
            xx=left+(j+.5)*(span/n)+(pend*.46 if abs(pend)>.05 else 0)
            if c.law and back and abs(xx)<6.22:continue
            for iz,h in enumerate([2.762,5.916,9.157]):
                b=(span/n)*(.601 if iz<2 else .719)
                hh=1.446 if iz==0 else 1.711 if iz==1 else 1.612
                if iz==0:h=2.674
                if center and iz==0 and min(abs(xx),999)<12.211:
                    hh=.88;h=2.936
                holes.append((xx-b/2,xx+b/2,h-hh/2,h+hh/2))
                lattice(glass,xx,.017,h,b,hh,True,False,3,'glass' if lod<=1 else 'lowtint',lod=lod)
                if lod>=1 or r.random()<.38:glass.box('charcoal',(xx,.532,h),(b+.093,.049,hh+.088))
            if lod<2 and (jx+j)%2==0:condense(glass,xx+.469,4.432,lod=lod)
        for xx in [a-.776,a-5.981]:
            if xx<a-1.1:continue
            blocks(g,'granite',s*xx-.723,s*xx+.723,-.12,.056,8.137,dx=1.05,dz=.582,depth=.192)
    if back and c.law:
        for z0 in (.18,3.689,7.173):holes.append((-1.043,2.053,z0,z0+2.721))
    if door:
        level=2.782
        e=pend
        holes.append((e-1.222,e+1.222,level,level+2.81))
        for t in [-1,1]:
            sash(glass,e+t*.598,.067,level+1.38,1.19,2.76,'cedar',-1.311,-t,3,2,'glass',.072,.089)
            g.box('granite',(e+t*1.627,-.12,5.412),(.643,.755,5.43))
            g.box('limestone',(e+t*1.627,-.12,5.812),(.926,.912,.236))
            g.box('base_stone',(e+t*1.627,-.014,2.741),(.868,.759,.423))
        g.box('goldstone',(e,-.095,6.118),(4.463,1.006,.412))
        g.box('granite',(e,-.17,6.443),(4.611,1.251,.295))
        for j in [-1,0,1]:roofs.dougong(g,v(e+j*1.365,-.018,6.487),0,.617)
        roofs.awning(g,(e,-1.737,7.177),4.94,1.801,.788,0,lod)
        g.box('step',(e,-.295,2.437),(4.147,.618,.69))
        for j in range(4):
            g.box('step',(e,-.633-.401*j,2.407-j*.08275),(4.124,.427,.75-j*.166))
    panel(g,'sandlime',-a,a,0,-.55,BELT,holes,.34)
    panel(g,'stonebrick',-a,a,.014,BELT,TOP,holes,.367)
    for h,d in [(1.149,.161),(1.633,.082),(8.226,.245),(10.697,.161)]:
        if back and c.law and h<10.5:
            for x0,x1 in [(-a,-1.043),(2.053,a)]:g.block('goldstone',x0,x1,-.097,.095,h-d*.5,h+d*.5)
        else:g.box('goldstone',(0,-.001,h),(w,.192,d))
    g.done(c.name+' / 侧立面',where,(x,y,0),theta)
    glass.done(c.name+' / 藏框推窗',where,(x,y,0),theta)


def light_court(c,where,lod):
    x0,x1,y0,y1=c.well()
    g=Mesh();fac=Mesh();window=Mesh();frame=Mesh()
    cx=c.well_x;cy=c.well_y
    g.box('wetstone',(cx,cy,.061),(c.well_w+.053,c.well_d+.042,.237))
    levels=LEVELS
    for i,z0 in enumerate((*levels,ATTIC)):
        sections=[(-c.w*.5,c.w*.5,0,y0),(x0-0.001,c.w/2,y1,c.d),(-c.w/2,x0,y0,c.d),(x1,c.w/2,y0,y1)]
        cut=[]
        if i>0:cut=[(x-1.493,x+1.493,6.667,11.183) for x in stair_x(c)]
        if i==1:
            for s in ([-1,1] if c.law else [-1]):
                a=c.w*.5;y=20.243 if c.law else 21.345
                cut.append((*sorted((s*a,s*(a-2.82))),y-1.238,y+1.238))
        for rect in sections:slab(g,'tilefloor' if i==0 else 'parquet',rect,cut,z0)
    # A perimeter curb, leaving a continuous space under the roof.
    for y in (y0,y1):
        g.box('granite',(cx,y,TOP+.247),(c.well_w+.43,.357,1.49))
        g.box('limestone',(cx,y,TOP+.814),(c.well_w+.71,.896,.217))
    for x in (x0,x1):
        g.box('granite',(x,cy,TOP+.247),(.348,c.well_d+.172,1.49))
        g.box('limestone',(x,cy,TOP+.814),(.858,c.well_d+.432,.21))
    # The short links into the mapped inner court come from the east and west.
    for side,angle,o,w in [(0,pi,v(cx,y0,0),c.well_w),(1,0,v(cx,y1),c.well_w),(-1,pi/2,v(x0,cy),c.well_d),(2,-pi/2,v(x1,cy),c.well_d)]:
        wall=Mesh();f=Mesh()
        n=(5 if side in (0,1) else 7) if c.law else (3 if side in (0,1) else 5)
        holes=[]
        for i,h in enumerate(levels):
            for j in range(n):
                b=(w-.864)/n
                x=(j-(n-1)/2)*b
                if i==0 and j==n//2 and side in (-1,2):
                    holes.append((x-.964,x+.964,h,h+2.612))
                    for s in [-1,1]:sash(f,x+s*.48,.056,h+1.276,.938,2.536,'walnut',1.38,-s,3,2)
                else:
                    ht=1.789 if c.law else .923
                    dz=h+1.75 if c.law else (2.645,5.426,8.147)[i]
                    hw=b*.322 if c.law else b*.374
                    holes.append((x-hw,x+hw,dz-ht*.5,dz+ht*.5))
                    lattice(f,x,0,dz,2*hw,ht,True,True,3 if c.law else 4,'glass' if lod<2 else 'lowtint',lod=lod)
                    if not c.law and i==2:
                        h2=10.061
                        holes.append((x-hw,x+hw,h2-.375,h2+.375))
                        lattice(f,x,0,h2,2*hw,.75,True,True,4,'glass',lod=lod)
                        if (j+side)%2==1:condense(f,x+.307,9.213,lod=lod)
            if c.law:wall.box('granite',(0,-.074,h+2.98),(w,.173,.171))
        for sg in [-1,1]:
            wall.cylinder('iron',(sg*(w*.5-.248),-.133,.167),(sg*(w*.5-.248),-.133,TOP),.066,10)
        panel(wall,'brick' if c.law else 'sandlime',-w*.5,w*.5,.012,.095,TOP,holes,.274)
        fac.join(wall,o,rotz(angle));window.join(f,o,rotz(angle))
    r=random.Random(1165+int(c.law))
    for sg in ([-1,1] if c.law else []):
        x=c.well_x+sg*2.673
        for s in [-1,1]:
            y=c.well_y+s*4.631
            g.box('loam',(x,y,.334),(2.389,2.872,.294))
            for d in [-1,1]:
                g.box('granite',(x+1.243*d,y,.342),(.133,3.144,.353))
                g.box('granite',(x,y+1.496*d,.342),(2.458,.133,.353))
            k=3 if lod<2 else 4
            put(garden.tree('osmanthus' if s!=sg else 'camphor',114 if s!=sg else 169,k,'spring',False),'天井 / 花木',where,(x,y,.45),r.random()*tau,.485 if s==sg else .663)
    g.done(c.name+' / 地坪和楼板',where)
    fac.done(c.name+' / 天井',where)
    window.done(c.name+' / 天井采光',where)
def college(c,lod=1,inside=True):
    surfaces()
    where=asset(c.name+' / 院落原型')
    south(c,where,lod,inside)
    for j in [-1,0,1]:
        if j==1 and not c.law:
            from dataclasses import replace
            wall=asset('老文学院 / 东面')
            south(replace(c,w=c.d,east=True),wall,lod,inside)
            put(wall,'老文学院 / 东侧门厅',where,v(c.w*.5,c.d*.5,0),pi/2)
        else:return_face(c,j,where,lod)
    light_court(c,where,lod)
    if inside:rooms(c,where,lod)
    if c.law:annex(c,where,lod)
    else:classroom(c,where,lod)
    saddle(c,where,lod)
    return where
def wing(c,where,lod=1,inside=True):
    return put(college(c,lod,inside),c.name,where,c.anchor,c.q)
def dome(c):
    cine.sky('blue',az=-52.86,alt=49.49,ex=.768,fill=1.194,sun=4.391)
def campus_courts(where,lod=1,inside=True):
    wing(ART,where,lod,inside);wing(LAW,where,max(1,lod),inside)
def take(c):
    dome(c)
    where=layer('樱顶 / 两座学院')
    campus_courts(where,0,True)
    dorm.build(lod=1,full=True,courts=True)
    site(layer('两院 / 标高过渡'))
    ridgeplant(layer('庭前 / 老柏与树架'))
    eastcourt(layer('文院 / 东前庭'))
    college_life(layer('樱顶 / 课间'))
    oldlib.build(lod=1)
    oldlib.plaza(layer('樱顶 / 老图前院'),False,courts=True)
    avenue.terrace(layer('樱顶 / 庭前'),quality=2,perimeter=False)
    def path(f,t):
        p=ART.at(-3.541+3.764*t,-25.51+.53*t,1.519-.051*t)
        target=ART.at(-.644+.829*t,1.924,4.648+.174*t)
        return p,target,25.534-.549*t,15.624,.074-.131*t
    roll(c.slug,15.624,3.124,path)


def site(where,isolated=True):
    g=Mesh();top=dorm.TOP;high=17.795
    for s in [-1,1]:
        if isolated:g.block('grass',s*104.46,s*218,37.62,147.91,9.541,14.891)
        for j in range(13):
            x=s*(109.07+(j*9.331%14.26));y=43+j*1.842
            if (s>0 and y>53.8) or (s<0 and not isolated and y>47.52):continue
            put(garden.tree('privet' if j%2 else 'osmanthus',223+j%3,3,'spring',False),'坡边 / 桂',where,(x,y,14.765),j*.99,.879+.37*sin(j*11))
    for j in range(6):
        put(garden.tree('camphor',329+j%2,3,'spring',False),'斜坡 / 香樟',where,(36.13+j*7.31,91.916+j%2*5,17.632),1.79*j,1.547)
    # The two southern thresholds share the lower level of the ridge. They do not sit on the library podium.
    for s,j,x0,x1 in [(-1,-53.15,50.92,54.61),(1,55.041,52.689,57.393)]:
        xedge=(113 if isolated else 99.142) if s<0 else 111
        g.block('wetstone',s*x0,s*xedge,56.34,126.88,14.384,top)
        if s>0 or isolated:g.block('wetstone',s*104.86,s*xedge,49.91,56.34,14.72,top-.013)
        else:
            g.block('base_stone',-99.164,-98.795,56.409,63.817,11.634,top+.266)
            g.block('granite',-99.219,-98.741,56.409,63.817,top+.266,top+.338)
            g.block('brick',-106.721,-99.112,56.137,56.36,11.492,top+.492)
            g.block('granite',-106.772,-99.139,56.134,56.408,top+.492,top+.583)
            g.block('granite',-103.225,-99.126,53.488,53.742,top,top+.661)
            g.block('limestone',-103.243,-99.11,53.487,53.799,top+.657,top+.722)
            g.block('base_stone',-99.281,-98.992,50.125,53.703,top-.04,top+.693)
            g.block('granite',-99.298,-98.977,50.116,53.726,top+.692,top+.76)
        w=3.89 if s<0 else 4.268
        dorm.stairs(g,56.318,13,4.816/13.,top,(high-top)/13,w,.249,x=j)
        for zz in [-1,1]:
            xx=j+zz*(w*.5+.232)
            g.extrude('base_stone',[(xx,56.314,top-.156),(xx,61.134,top-.156),(xx,61.134,high),(xx,56.314,top+.041)],-X*.232*zz)
        c=LAW if s<0 else ART
        # Wing terraces splay to the two side entrances; taper to ground to the south.
        if s>0:
            plan=[(57.39,61.125),(64.726,68.543),(68.525,70.433),(68.776,95.019),(57.39,95.077)]
            gap=[(57.39,56.4),(64.726,65.794),(68.525,68.779)]
        else:
            plan=[(-54.61,61.125),(-58.739,68.674),(-55.243,94.109),(-54.61,94.142)]
            gap=[(-56.03,56.74),(-60.061,65.123)]
        g.extrude('tilefloor',[(x,y,high) for x,y in plan],-Z*2.132)
        for a,b in zip(plan[:len(gap)-1],plan[1:len(gap)]):
            g.beam('granite',(*a,high+.097),(*b,high+.097),.186,.217)
        for i in range(len(gap)-1):
            lowa,lowb=gap[i:i+2];a,b=plan[i:i+2]
            g.grid('grass',[[v(*a,high-.108),v(*b,high-.108)],[v(*lowa,top+.224),v(*lowb,top+.224)]],flip=s>0)
            g.beam('base_stone',(*lowa,top+.094),(*lowb,top+.094),.243,.244)
    # Vapour stains on the back parapet and squat skylight ventilators over the stairwells.
    for c in (ART,LAW):
        for x,y in ([(-10.54,-11.99),(3.043,-10.688)] if c.law else [(-6.94,-6.71),(11.16,-6.923)]):
            p=c.at(x,y,-.013)
            q=c.q
            g.box('granite',p+Z*.384,(2.164,1.361,.768),q)
            g.box('joint',p+q@v(0,-.677,.379),(1.963,.031,.504),q)
            for j in range(7):
                g.box('limestone',p+q@v(0,-.726,.147+j*.074),(1.952,.124,.022),q@Q(X,-.343))
            for j in [-1,1]:
                g.box('base_stone',p+q@v(.998*j,-.658,.39),(.116,.172,.76),q)
                g.box('joint',p+q@v(1.084*j,0,.379),(.015,1.117,.479),q)
                for k in range(6):g.box('granite',p+q@v(1.098*j,0,.195+k*.07),(.049,1.106,.024),q)
            g.box('granite',p+Z*.781,(2.31,1.538,.112),q)
            for s in (-1,1):
                g.face('granite',[p+q@v(x,y,z) for x,y,z in [(-s*1.151,-s*.764,.827),(s*1.151,-s*.764,.827),(s*.331,0,1.169),(-s*.331,0,1.169)]])
                g.face('granite',[p+q@v(x,y,z) for x,y,z in [(s*1.151,-s*.764,.827),(s*1.151,s*.764,.827),(s*.331,0,1.169)]])
    g.done('樱顶 / 横向步道与东西短梯',where,edge=.005)


def fork(c,where,x,y,r,lod,phase,leaders,props):
    # The temple-like silhouette comes from mature multiple leaders and propped boughs.
    q=c.q;p=c.at(x,y)
    g=Mesh()
    col='camphor';span=len(leaders)
    rad=.227+.039*span
    if lod<4:
        g.box('loam',(0,0,.009),(1.487,1.172,.043))
        for i in [-1,1]:
            g.box('base_stone',(.746*i,0,.035),(.079,1.296,.057))
            g.box('base_stone',(0,.607*i,.035),(1.501,.068,.057))
        for j in range(7):
            a=j*.89+r.uniform(-.23,.26)
            foot=polar(a,.481,.032)
            g.tube(col,[foot*1.36,foot,polar(a,rad*.8,.274),polar(a+.12,rad*.64,1.21)],[.021,.107,.139,.071],7)
    trunk=[v(0,0,-.052),v(.029,0,.749),v(-.067,.019,1.142),v(.062,.032,1.929)]
    g.tube(col,trunk,[rad*1.41,rad*1.095,rad,rad*.752],13,irregular=.011)
    for j,(dx,dy,sz,stout,lean) in enumerate(leaders):
        orig=v(.036,.024,1.593+j*.067)
        b=v(dx,dy,(2.203+.718*abs(dx)))
        g.tube(col,curve([orig,orig+(b-orig)*.382+v(-.129,r.uniform(-.116,.145),.327 if j==0 else -.097),b,b+Z*.287],3),
               [.191*(1.031-.051*k) for k in range(10)],9)
        rot=q@Q(Y,lean)@Q(Z,phase+j*1.784)
        put(garden._tree('cypress',49+(j+int(phase*10))%6,lod,'spring',lod<=2,True),'龙柏 / 分梢',where,p+q@b,rot,(stout,stout,sz))
        if lod<3:
            for k in range(4):
                a=r.uniform(0,6.28)
                a0=mix(orig,b,r.uniform(.39,.921));a1=a0+polar(a,r.uniform(.08,.22),r.uniform(.133,.478))
                g.cylinder(col,a0,a1,.071,8,.043)
                g.cylinder('oak',a1,a1+.009*(a1-a0).normalized(),.039,8)
    for bx,by,j in props:
        dx,dy,sz,stout,lean=leaders[j]
        b=v(dx+lean*1.563,dy,3.773+.718*abs(dx))
        foot=v(bx,by,.01)
        g.cylinder('#224438',foot,b,.064,10,.049)
        for k in range(6):
            start=mix(foot,b,(k+.312)*.158)
            g.cylinder('#ddc169',start,mix(foot,b,(k+.891)*.158),.067,8)
        g.cylinder('base_stone',foot-Z*.062,foot+Z*.054,.136,9)
        for j in [-1,1]:g.cylinder('steel',b-Z*.195,b+v(j*.26,0,.131),.028,6)
    g.done('老柏 / 树基、铁撑和剪口',where,p,q)

def ridgeplant(where,lod=2,isolated=True):
    r=random.Random(69452)
    for n,(c,x,y,leaders,braces) in enumerate([
        (ART,-11.343,-4.346,[(-.603,.045,1.378,1.103,-.022),(1.921,-.045,1.127,.872,.062),(-1.861,.223,1.164,.972,-.141)],[(-3.339,-1.426,2),(-1.202,-1.525,0)]),
        (ART,6.872,-4.769,[(-.582,.037,1.19,1.01,-.021),(-2.687,.055,.689,.747,-.069),(1.837,.138,1.296,1.179,.061)],[(1.049,-1.702,0),(2.957,-1.52,0)]),
        (ART,12.417,-3.672,[(-.218,.199,1.186,1.07,-.091),(-1.414,.033,.827,1.091,.023)],[]),
        (LAW,-3.391,-6.286,[(-.145,.05,.719,1.028,.016),(-1.639,.097,.506,.848,-.02),(1.728,.244,.673,1.059,.117)],[(1.592,-1.862,0)]),
        (LAW,4.439,-4.671,[(.299,.077,.985,1.088,.051),(-1.277,.274,.756,.918,-.041)],[]),
        (LAW,12.339,-3.884,[(.313,.346,.941,.943,-.074),(2.002,-.218,.912,.854,-.064)],[])]):
        fork(c,where,x,y,r,(min(4,lod+1) if c.law else lod),n*.661,leaders,braces)
    c=ART
    for j,x in enumerate([-2.96,2.806]):
        q=c.q
        p=c.at(x,-4.738-.146*j,.018)
        sapling(where,p,q,j,1.0,lod)
        g=Mesh()
        g.box('loam',p,(1.441,1.08,.052),c.q)
        g.done('双桐 / 树池',where)
    g=Mesh()
    for j in range(107):
        x=r.choice([-4.278,-1.451,-2.72,6.319,9.041])
        y=r.uniform(-5.97,-4.944)
        p=v(x+r.uniform(-.396,.387),y,.051)
        d=polar(r.random()*tau,r.uniform(.042,.219),r.uniform(.04,.239))
        g.ball(r.choice(['#697437','#737834','#a4a250','#717637']),p+d*.424,(.049,.032,d.length*.6),6,3,basis(d))
    if lod<=3:
        # Bent white mast with its service box and a rain hood. The inscription cannot be resolved.
        p=v(-6.69,-4.357,0)
        for m,z0,z1,s0,s1 in [('base_stone',0,.374,.309,.231),('condenser',.26,5.09,.13,.103),('iron',1.213,1.288,.135,.128),('condenser',5.,5.19,.152,.112)]:
            g.cylinder(m,p+Z*z0,p+Z*z1,s0,10,s1)
        g.box('condenser',p+v(0,-.169,2.623),(.418,.276,.569))
        g.box('limestone',p+v(0,-.166,2.94),(.496,.391,.075))
        g.box('leaded',p+v(.105,-.305,2.639),(.027,.016,.121))
        t=p+v(-2.735,-.289,5.386)
        g.tube('condenser',curve([p+Z*4.942,p+v(-1.873,-.175,6.242),p+v(-2.384,-.25,6.365),t],5),.062,8)
        g.cylinder('iron',t-Z*.155,t+Z*.041,.092,8)
        g.cylinder('condenser',t-Z*.311,t-Z*.117,.142,10,.083)
        g.ball('lowtint',t-Z*.34,.117,10,6)
        p=v(9.748,-5.431,.63)
        for sign in [-1,1]:
            g.box('base_stone',p+v(sign*.649,0,-.068),(.132,.246,1.102))
            g.box('granite',p+v(0,0,sign*.361),(1.428,.14,.093))
        g.box('lowtint',p,(1.181,.088,.658))
        for j in range(8):g.box('#9a9284',p+v(-.034,-.047,.186-.048*j),(r.uniform(.548,.972),.008,.009))
        for j in range(10):g.box('bronze',v(-1.128,-.491,2.521-j*.178),(.137,.018,.106))
        for x in [5.737,8.385,-6.069]:
            y=-.441
            g.tube('#59483f',[v(x,y,3.662),v(x+.125,y,.233),v(x+.147,y-.279,.181)],.01,5)
    g.done('东院 / 照明和树下的旧铭牌',where,c.anchor,c.q)
    for side in [-1,1]:
        for i in range(32 if isolated else 0):
            kind=r.choice(['camphor','sequoia','plane','ginkgo','osmanthus','camphor'])
            x=r.uniform(105,138)*side;y=r.uniform(23,127)
            if i<12:x=r.uniform(46,116)*side;y=r.uniform(111,145)
            if side>0 and y<102.7 and y>52.33:continue
            put(garden.tree(kind,49+i%3,max(3 if i<6 else 4,lod),'spring',False),'院外 / '+garden.NAMES[kind],where,(x,y,12.26+r.uniform(-2,2)),r.random()*tau,r.uniform(1.15,1.811))
    for c,x,y,u in [(ART,15.25,-3.41,1.096),(ART,22.961,3.75,1.583),(ART,-23.218,1.792,1.39),(LAW,-22.216,-.129,1.803)]:
        angle=r.uniform(.55,2.06)
        if c.law and not isolated:x=-13.254;y=-6.835
        sapling(where,c.at(x,y),c.q@Q(Z,angle),int(x+27),u*1.445,lod)
    for x,y in [(26,-5.7),(-36.82,2.609),(23.9,-3.78)]:
        put(garden.tree('camphor',53+int(x),2 if lod<=2 else lod,'spring',False),'山缘 / 香樟',where,ART.at(x,y,2.078 if x<0 else -3.),r.random()*tau,1.674 if x<0 else 2.197)

def college_life(where):
    for c,j,x,y,t,pace,gesture in [(ART,5,-5.391,-2.693,3.352,14.17,'book'),(ART,9,-6.194,-1.842,3.635,13.327,''),(ART,1,3.664,-1.699,-3.389,14.68,'phone'),(LAW,4,-12.178,-5.126,-3.725,12.92,''),(LAW,11,-10.117,-2.282,3.282,15.324,'carry')]:
        students.passing(where,j,c.at(x,y,.002),c.at(x+t,y+.228,.002),gesture=gesture,period=pace,lod=1 if not c.law else 2,phase=j*.453,look=(.142 if j==9 else -.173,.129 if gesture=='phone' else .036),rate=2)


def sapling(where,p,q,j,k,lod):
    r=random.Random(4313+118*j)
    g=Mesh();tips=Mesh()
    a=.646 if j%2==0 else -1.423
    line=[v(0,0,-.085),v(.04,0,.591),v(.36*a,.041,1.542),v(.823*a,.15,2.731),v(a,.128,3.941),v(1.11*a,.49,4.731)]
    garden.trunk_surface(g,r,line,.112,.034,lod,True,wood='plane')
    num=11 if lod<3 else 8
    for i in range(num):
        origin=arc(line,.527+.399*i/num)
        phi=2.391*i+.227*j
        d=polar(phi,r.uniform(.35,1.074),r.uniform(.45,1.319))
        shoot=garden.crooked(r,origin,d,r.uniform(1.363,2.573),6,.446,.129)
        garden.trunk_surface(g,r,shoot,r.uniform(.025,.063),.008,lod,False,'camphor')
        for t in range(6):
            h=arc(shoot,(t+.819)/7.22)
            di=d+polar(phi+(1 if t%2 else -1)*r.uniform(.604,1.829),1.652,r.uniform(-.68,1.73))
            b=garden.crooked(r,h,di,r.uniform(.506,1.307),5,.341,.145)
            garden.trunk_surface(g,r,b,.016,.0026,3,False,'twig')
            for u in range(3 if lod>2 else 6):
                at=arc(b,(u+r.random())/6.)
                vec=polar(r.uniform(0,tau),r.uniform(.113,.377),r.uniform(.06,.618))
                end=at+vec
                g.tube('twig',[at,at+vec*.34+v(.062,.021,.04),end],[.0064,.0041,.0017],4)
                if r.random()<.67:
                    for k1 in range(3+(j>1)*4):
                        v0=mix(at,end,r.uniform(.36,.999))
                        for mode in range(2):
                            w=polar(phi+u+mode*3.001,r.uniform(.05,.118),r.uniform(-.032,.091))
                            garden.blade(tips,r,v0,w,w.length*.441,garden.col(r.choice(['a9b45a','a3bc63','958543','73772c','7b8f36'])),'plane',2)
    g.done('萌芽 / 斜干',where,p,q,k)
    tips.done('萌芽 / 浅叶',where,p,q,k)


def stair_x(c):return [x if c.law else x*.94 for x in (-8.288,8.672)]
def slab(g,material,rect,cut,level):
    xa,xb,ya,yb=rect
    if xb<=xa or yb<=ya:return
    for i,(x0,x1,y0,y1) in enumerate(cut):
        if x0>=xb or x1<=xa or y0>=yb or y1<=ya:continue
        x0=max(x0,xa);x1=min(x1,xb);y0=max(y0,ya);y1=min(y1,yb)
        for b in [(xa,xb,ya,y0),(xa,xb,y1,yb),(xa,x0,y0,y1),(x1,xb,y0,y1)]:
            slab(g,material,b,cut[i+1:],level)
        return
    g.block(material,xa,xb,ya,yb,level-.221,level)
def return_stair(g,x,lo,hi):
    a=6.667;b=9.507;r=(hi-lo)/20.
    # Each flight has ten equal risers and a continuous handrail over the return.
    for j in [0,1]:
        s=2*j-1
        y0=a if not j else b
        h=lo+10*r*j
        cx=x+s*.758
        for i in range(10):
            y=y0-s*(i+.5)*.284;z=h+(i+1)*r
            g.box('step',(cx,y,z-.168),(1.431,.285,.336))
            g.box('granite',(cx,y+s*.127,z-.024),(1.448,.052,.05))
            for side in [-1,1]:
                foot=v(cx+side*.675,y+s*.109,z-.007)
                g.cylinder('unpainted',foot,foot+Z*.896,.016,7)
        for side in [-1,1]:
            x0=cx+side*.675
            u=v(x0,y0,h+.905+r);t=v(x0,y0-s*2.84,h+.905+11*r)
            g.cylinder('walnut',u,t,.044,9)
            if side==s:
                if j:g.cylinder('walnut',u,u+Y*1.638,.044,9)
                else:g.cylinder('walnut',t,t+Y*1.638,.044,9)
                for m in range(11):
                    foot=v(x0,b+.159*m,lo+r*10-.009)
                    g.cylinder('unpainted',foot,foot+Z*(.905+r),.016,7)
    g.block('step',x-1.493,x+1.493,b,11.183,lo+10*r-.211,lo+10*r)
    for side in [-1,1]:
        g.box('paint',(x+side*1.564,8.927,(lo+hi)*.5),(.144,4.607,hi-lo+.004))
    g.box('paint',(x,11.231,(lo+hi)*.5),(3.166,.108,hi-lo+.002))
def room_wall(g,p,angle,w,level,h,openings,material='paint',direction=1):
    m=Mesh();cuts=[]
    for x,wide,door in openings:
        cuts.append((x-wide*.5,x+wide*.5,-.031,2.462))
        if not door:continue
        for s in [-1,1]:m.box('oak',(x+s*wide*.49,.055,1.251),(.064,.195,2.51))
        m.box('walnut',(x,.059,2.46),(wide+.11,.198,.082))
        sash(m,x,.052+.104*direction,1.188,wide-.081,2.346,'walnut',-1.416*direction,1,3,1,'oak',.071,.061)
        m.box('iron',(x+wide*.678,-.018,1.63),(.213,.052,.108))
    panel(m,material,0,w,0,0,h,cuts,.113)
    panel(m,'base_stone',0,w,-.016,0,.144,cuts,.139)
    g.join(m,v(*p,level),rotz(angle))


LEVELS=(.18,3.689,7.173)
ATTIC=10.755
def rooms(c,where,lod):
    a=c.w*.5;d=c.d
    L,R=(-11.638,12.21) if c.law else (-11.055,11.293)
    lower,upper=5.447,33.615+(0 if c.law else .458)
    g=Mesh();lights=Mesh()
    for x in stair_x(c):
        for lo,hi in zip(LEVELS,(*LEVELS[1:],ATTIC)):return_stair(g,x,lo,hi)
        g.box('unpainted',(x-.748,6.698,ATTIC+.618),(1.496,.069,1.242))
        g.box('walnut',(x-.748,6.69,ATTIC+1.231),(1.497,.104,.075))
    for n,z in enumerate(LEVELS):
        h=(*LEVELS[1:],ATTIC)[n]-z-.184
        # Approximation of the negative-level centreline. No evidence for a stair count or classroom contents.
        xc=c.mid
        room_wall(g,(-a,lower-1.18),0,c.w,z,h,[(a+xc,2.551,False)]+[(a+t,1.142,True) for t in [-12.35,-5.57,5.337,12.759]],direction=-1)
        for sx in [-1,1]:
            for x in [sx*1.355+xc,sx*8.986]:room_wall(g,(x,.316),pi/2,lower-1.464,z,h,[])
        room_wall(g,(-a,upper+1.166),0,c.w,z,h,[(a+xc,2.517,False)]+[(a+t,1.21,True) for t in [-12.265,-5.48,5.853,12.]])
        for x in [-8.477,xc-1.515,xc+1.515,8.48]:room_wall(g,(x,upper+1.264),pi/2,d-upper-1.619,z,h,[])
        # Doors opening away from the line of travel.
        room_wall(g,(-6.141,lower+1.145),0,12.282,z,h,[(2.32,1.168,True),(10.103,1.243,True)])
        room_wall(g,(.092,lower+1.255),pi/2,5.528,z,h,[])
        room_wall(g,(-8.012,upper-1.267),0,16.024,z,h,[(2.274,1.277,True),(13.61,1.257,True)],direction=-1)
        room_wall(g,(.019,28.571),pi/2,upper-29.805,z,h,[])
        for sx,tx in [(-1,L),(1,R)]:
            inset=tx-sx*1.087
            y=20.243 if c.law else 21.345
            openings=[(c.well_y-11.306,2.715,False),(3.113,1.137,True),(15.416,1.124,True)]
            room_wall(g,(inset,11.306),pi/2,upper-12.508,z,h,openings,direction=sx)
            for yy in (c.well_y-1.364,c.well_y+1.364):
                l,u=sorted((c.well_x+sx*c.well_w*.5,inset))
                room_wall(g,(l,yy),0,u-l,z,h,[])
            out=tx+sx*1.18
            openout=[(3.318,1.118,True),(11.282,1.127,True),(22.643,1.143,True)]
            if c.law or sx<0 or n==0:
                openout.append((y-6.634,2.565,False))
            room_wall(g,(out,6.634),pi/2,upper-7.797,z,h,openout,direction=-sx)
            for yy in [6.584,13.173,y-1.305,y+1.305,26.828,upper-1.165]:
                l,u=sorted((out,sx*(a-.323)))
                room_wall(g,(l,yy),0,u-l,z,h,[])
            if n==1 and (c.law or sx<0):
                # The exterior step arrives at a split landing. The indoor six steps enter the 3.689-m level.
                g.box('step',(sx*(a-.462),y,2.686),(.928,2.478,.192))
                for j in range(6):
                    h0=mix(2.782,3.689,(j+1)/6)
                    g.box('step',(sx*(a-.924-.316*(j+.5)),y,h0-.148),(.317,2.478,.296))
                for sy in [-1,1]:
                    g.beam('oak',(sx*(a-1.032),y+sy*1.144,3.794),(sx*(a-2.949),y+sy*1.144,4.713),.056)
        for x,y in [(xc,2.167),(xc,lower),(-8.302,lower),(8.617,lower),(xc,upper),(-8.552,upper),(8.681,upper)]+[(x,y) for x in (L,R) for y in (9,15,21,27)]:
            lights.box('iron',(x,y,z+h-.157),(.212,.854,.205))
            if lod<=1:
                cine.light('两院 / 内廊壁灯','AREA',(x,y,z+h-.302),'fff0cc',14.12,(.31,1.112),where=where).visible_glossy=False
            lights.box(('light','fff1cf',6.42),(x,y,z+h-.278),(.206,.824,.039))
        if lod<=1:
            for x in stair_x(c):
                cine.light('两院 / 折梯转角','POINT',(x,10.74,z+h-.46),'ffdeae',21.,.251,where=where).visible_glossy=False
        # Seminar tables, desk fronts and wood wall rails in the two wings.
        for side in [-1,1]:
            for yy in (2.453,9.405,upper+3.282):
                x=side*4.279
                g.box('walnut',(x,yy,z+.768),(2.742,1.165,.069))
                for tt in [-1,1]:
                    g.box('oak',(x+1.135*tt,yy,z+.371),(.106,1.042,.744))
                    for i in [-1,1]:
                        p=v(x+i*.581,yy+.817*tt,z)
                        g.box('oak',p+Z*.441,(.449,.432,.056))
                        g.box('walnut',p+v(0,tt*.202,.743),(.472,.046,.256))
                        for u in [-1,1]:
                            for w in [-1,1]:
                                hh=.918 if w==tt else .439
                                g.box('walnut',p+v(u*.185,w*.189,hh*.5),(.041,.045,hh))
    loft(c,g,where,lod,L,R,lower,upper)
    g.done(c.name+' / 内廊、折返梯与分室',where,edge=.004 if lod==0 else 0)
    lights.done(c.name+' / 走道灯',where)
def annex(c,where,lod):
    g=Mesh();a=-6.432;b=5.407
    w=b-a;d=9.353;y=c.d;x=(a+b)*.5
    for z in LEVELS:g.block('parquet',a,b,y,y+d,z-.221,z)
    for q,st,width in [(pi,v(b,y+d,0),w),(-pi/2,v(a,y+d,0),d),(pi/2,v(b,y,0),d)]:
        m=Mesh();holes=[]
        for z in LEVELS:
            for j in range(3):
                xo=width*(j+.5)/3
                holes.append((xo-.899,xo+.899,z+.82,z+2.57))
                lattice(m,xo,.018,z+1.695,1.798,1.75,True,True,3,'glass',lod=lod)
        panel(m,'granite',0,width,0,-.31,10.516,holes,.322)
        for z in (3.661,7.011,10.417):m.box('limestone',(width*.5,0,z),(width+.23,.285,.196))
        g.join(m,st,rotz(q))
    g.block('paint',a,b,y,y+d,10.207,10.505)
    g.done('老法 / 北侧附翼',where)
    roofs.hip(where,v(x,y+d*.5+.623,10.548),w+1.653,d+1.239,2.894,2.63,.468,lod)
    # The west door has a narrower lower approach than the one facing the library.
    m=Mesh()
    m.block('step',-.019,3.188,-2.062,2.062,-.02,2.12)
    for j in range(13):
        m.box('step',(3.361+j*.346,0,1.06-(j+1)*(1.06/13)-.022),(.348,3.211,2.164-(j+1)*(2.12/13)))
    for s in (-1,1):
        m.extrude('base_stone',[(3.189,1.63*s,-.029),(7.693,1.63*s,-.029),(7.693,1.63*s,.192),(3.189,1.63*s,2.364)],s*Y*.188)
        m.beam('granite',(3.169,1.733*s,2.342),(7.723,1.733*s,.207),.205,.094)
    m.done('老法 / 西短梯',where,(-c.w*.5,20.243,0),pi)


def loft(c,g,where,lod,L,R,lower,upper):
    # Hypothetical occupiable roof bay above the three courses of windows.
    # Loads and timber sections are design approximations for visualisation.
    for sx,x in [(-1,L),(1,R)]:
        for yy in [6.283,11.913,16.455,21.552,26.292,31.925]:
            foot=v(x+sx*1.307,yy,ATTIC)
            roof=v(sx*(c.w*.5-5.875),yy,TOP+(5.477 if c.law else 5.759))
            g.beam('oak',foot,foot+Z*2.477,.137,.165)
            g.beam('oak',foot+Z*2.447,roof,.144,.209)
            g.beam('cedar',foot+Z*2.322,roof-Z*2.342,.134,.138)
        for y in [lower,13.01,22.76,upper]:
            if lod<=1:cine.light('阁层 / 檐内','POINT',(x,y,ATTIC+2.384),'ffe5c0',43.,.37,where=where).visible_glossy=False
    for yy in [lower,upper]:
        side=-1 if yy==lower else 1
        for x in [-10.063,-6.47,-2.811,1.578,6.363,10.23]:
            p=v(x,yy+side*1.356,ATTIC)
            top=v(x,5.859 if side<0 else c.d-5.859,TOP+5.438)
            g.beam('walnut',p,p+Z*2.382,.119,.132)
            g.beam('oak',p+Z*2.362,top,.163,.156)
        for x in (-4.641,4.728):
            if lod<=1:cine.light('阁层 / 梁下','POINT',(x,yy,ATTIC+2.384),'ffe5c0',33.,.4,where=where).visible_glossy=False


def classroom(c,where,lod):
    # The map marks a 6.95 by 10.30 m addition in the court. A photograph shows a raised strip of glazing.
    centre=v(.103,20.381,0);q=rotz(-.01534)
    g=Mesh();hardware=Mesh();r=random.Random(78216)
    w=6.946;d=10.302
    g.block('tilefloor',-w*.5,w*.5,-d*.5,d*.5,.084,.186)
    for s in [-1,1]:
        m=Mesh()
        cuts=[(-1.022,1.022,.168,2.674)]
        for t in [-1,1]:
            x=t*3.227
            for z,hh in ((1.912,1.742),(3.863,1.285)):
                cuts.append((x-1.263,x+1.263,z-hh*.5,z+hh*.5))
                lattice(m,x,-.05,z,2.526,hh,True,True,4,'glass',lod=lod)
            sash(m,t*.519,.076,1.419,.98,2.424,'oldred',1.534,-t,3,2,'glass',.064,.071)
        panel(m,'sandlime',-d*.5,d*.5,0,.165,4.902,cuts,.229)
        for a in [-1,1]:m.box('walnut',(a*1.078,-.011,1.454),(.111,.339,2.587))
        m.box('base_stone',(0,-.062,2.732),(2.491,.364,.144))
        g.join(m,v(w*.5*s,0,0),rotz(s*pi/2))
        m=Mesh()
        panel(m,'paint',-w*.5,w*.5,0,.165,4.902,[],.226)
        m.box('#244441',(0,.271,1.928),(4.686,.063,1.51))
        framed(m,'walnut',(0,.275,1.928),(4.806,1.607),.078,.107)
        m.box('oak',(0,.325,1.126),(4.841,.175,.061))
        g.join(m,v(0,s*d*.5,0),rotz(pi if s==1 else 0))
    # Central transverse aisle is kept clear between the two existing court entrances.
    for j in range(5):
        y=-3.747+.889*j if j<=2 else 1.742+.901*(j-3)
        for s in [-1,1]:
            x=s*1.481
            g.box('oak',(x,y,.957),(2.162,.424,.062))
            g.box('walnut',(x,y,.632),(2.031,.054,.539))
            for t in [-1,1]:
                g.box('steel',(x+t*.915,y,.552),(.047,.271,.736))
            for k in range(3):
                px=x+.657*(k-1)
                g.box('oak',(px,y+.396,.619),(.473,.364,.053))
                g.box('walnut',(px,y+.565,.943),(.452,.043,.26))
                for t in [-1,1]:
                    g.box('steel',(px+t*.193,y+.536,.639),(.033,.033,.906))
                    g.box('steel',(px+t*.193,y+.368,.212),(.034,.411,.048))
    for sign in [-1,1]:
        a=v(sign*1.317,0,.942)
        hardware.box('paper',a+v(0,1.714,.059),(.32,.192,.033))
    # Pitched felt roof with concealed gutter and raised rooflight.
    low=[(-w/2-.096,-d/2-.077),(w/2+.096,-d/2-.077),(w/2+.096,d/2+.077),(-w/2-.096,d/2+.077)]
    high=[(-1.349,-2.576),(1.596,-2.576),(1.596,2.584),(-1.349,2.584)]
    for i in range(4):
        j=(i+1)%4
        a,b=[v(*k,4.941) for k in (low[i],low[j])]
        u,t=[v(*k,6.124) for k in (high[i],high[j])]
        g.grid('joint',[[a,b],[u,t]])
        g.grid('paint',[[a-Z*.101,b-Z*.101],[u-Z*.101,t-Z*.101]],flip=True)
        g.beam('base_stone',a,b,.147,.129)
        for f in np.linspace(.005,.995,1+round((b-a).length/.719)):
            hardware.beam('iron',mix(a,b,f),mix(u,t,f),.024,.055)
        v0=t-u;angle=atan2(v0.y,v0.x);ln=v0.length
        band=Mesh();holes=[]
        for h in range(2 if i%2==0 else 3):
            n=2 if i%2==0 else 3
            x=ln*(h+.5)/n;ww=ln/n-.126
            holes.append((x-ww*.5,x+ww*.5,.051,1.211))
            sash(band,x,.034,.631,ww,1.16,'cedar',0,1,1,4,'glass',.038,.045,False)
            for s in [-1,1]:band.box('cedar',(x,.008,.631+s*.309),(ww,.038,.022))
        panel(band,'sandlime',0,ln,0,-.079,1.503,holes,.117)
        band.box('base_stone',(ln*.5,0,1.504),(ln+.194,.286,.192))
        g.join(band,u,rotz(angle))
    g.box('wetstone',(.122,.002,7.652),(3.284,5.53,.208))
    for x in [-1.307,1.411]:
        hardware.cylinder('condenser',(x,-2.614,7.648),(x,-2.874,7.55),.043,9)
    for i in range(3):
        for side in [-1,1]:
            hardware.box(('light','fff3d8',3),(side*2.733,(i-1)*2,5.069),(.145,1.267,.061))
    if lod<=1:
        for y in (-2.512,2.667):cine.light('增设教室 / 吊灯','AREA',centre+Y*y+Z*4.634,'fff4dd',29,2.7,where=where)
    g.done('老文学院 / 天井加建教室',where,centre,q,edge=.006 if lod<2 else 0)
    hardware.done('老文学院 / 加建教室屋面与排水',where,centre,q)

def eastcourt(where):
    c=ART;g=Mesh()
    # A level forecourt, lectern-like stone terrace and pollarded plane trees.
    g.block('tilefloor',16.026,37.834,.746,40.394,-1.216,.003)
    for i,(x,y) in enumerate([(19.72,2.053),(24.12,10.583),(20.273,14.283),(20.462,27.924),(30.648,35.17)]):
        g.box('loam',(x,y,.021),(1.482,1.618,.048))
        for s in [-1,1]:
            g.box('granite',(x+s*.784,y,.062),(.128,1.759,.114))
            g.box('granite',(x,y+s*.834,.062),(1.499,.118,.11))
        sapling(where,c.at(x,y,.035),c.q@Q(Z,.361+1.312*i),19+i,1.572,3)
    h=v(25.837,27.836,.092)
    g.box('step',h,(7.35,4.174,.213))
    g.box('granite',h+Z*.224,(3.951,2.724,.31))
    g.box('granite',h+Z*.576,(3.196,2.107,.432))
    g.box('base_stone',h+Z*1.085,(2.108,1.857,1.13))
    g.box('granite',h+Z*1.694,(2.207,1.791,.142))
    g.done('东院 / 平台与树穴',where,c.anchor,c.q)
    garden.hedge(where,[c.at(22,34.241),c.at(31.821,34.241)],'ilex',1.13,.974,3)
