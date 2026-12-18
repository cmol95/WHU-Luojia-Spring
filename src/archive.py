"""Wuhan University old library. Earlier and later states are intentionally distinguished.
24 three-metre tables and the 9.6 m clear height are reported dimensions. The placement
and stair rise are reconstructed. See docs/老图与讲坛.md for photographs and inference."""
from geo import *
from functools import lru_cache
import mats,ornament,oldlib,students,actors,kit,cine,weather,garden,avenue
from unit import track,roll
F=oldlib.FLOOR
D=F+.021
LEVELS=(F-3.456,F,F+3.416,F+6.833,F+10.249,F+13.667)
CX=4.76;CY=106.209
R=2.253
BRASS='brass'
@lru_cache(maxsize=1)
def surfaces():
    mats.interior_woods()
    mats.scans.update({
        'dark_oak':('american_walnut_veneer','a47c63',1.286,.409,.000593,False,False,.697,.815),
        'rail_wood':('oak_veneer_01','984b36',1.902,.326,.000447,False,False,.782,.896),
        'under':('white_plaster_02','c5beb2',1.78,.722,.00064,False,False,1.2,.398),
        'buff':('granular_concrete','f7ead3',1.045,.623,.000662,False,False,2.243,.329),
        'travertine':('granite_tile_03','d6b991',2.732,.405,.000271,True,False,2.467,.688),
        'pale':('granite_tile_03','e9e8db',2.732,.428,.000211,True,False,2.817,.412)
    })
    varnish()
    mats.define('jade',mats.plain('旋梯 / 青绿色铁栏杆','589984',.298,.229,**{'Coat Weight':.378}))
    mats.define('shoe',mats.plain('梯脚 / 玄色水磨石','2a302b',.318,.15))
    mats.define('benchtrim',mats.plain('椅钉 / 黄铜','988055',.296,.806))
def ringpt(a,r,h):return v(CX+cos(a)*r,CY+sin(a)*r,h)
def wedge(g,m,a,b,r0,r1,z,d,k=3):
    pts=[ringpt(t,r0,z) for t in np.linspace(a,b,k+1)]+[ringpt(t,r1,z) for t in np.linspace(b,a,k+1)]
    g.extrude(m,pts,-Z*d)
def spiral(where):
    # Broad clockwise winding flights, a level wedge at each storey, with a continuous
    # rounded wooden rail over turned green iron balusters.
    g=Mesh();rail=Mesh();shell=Mesh();metal=Mesh()
    a0=-pi/2.;gap=.426
    for k,z in enumerate(LEVELS):
        r0=.699;r1=R-.046
        wedge(g,'buff',a0-gap,a0+gap,r0,R+.002,z,.175,11)
        if k==0:
            wedge(g,'buff',a0+gap,a0+tau-gap,.001,R+.002,z-.01,.17,60)
            wedge(g,'buff',a0-gap,a0+gap,.001,r0+.016,z-.01,.17,14)
            g.cylinder('buff',(CX,CY,z-.121),(CX,CY,z-.012),.099,24)
        if k==len(LEVELS)-1:
            for x in [-1,1]:
                p=ringpt(a0+x*gap,r0+.025,z)
                rail.lathe('jade',p,[(.067,.0),(.074,.093),(.041,.13),(.04,.834),(.066,.939),(.053,1.004)],10)
                rail.ball('rail_wood',p+Z*.983,.0841,14,7)
            break
        count=20
        dz=(LEVELS[k+1]-z)/count
        delta=(tau-2*gap)/count
        def railing_pt(t,h,r):
            return ringpt(a0+gap+t*delta,r,z+t*dz+h)
        for j in range(count):
            a=a0+gap+delta*j
            h=z+dz*(j+1)
            wedge(g,'travertine',a,a+delta,r0,r1,h,.202)
            wedge(g,'pale',a-.005,a+.022,r0,r1,h+.001,.029)
            wedge(g,'shoe',a,a+delta,r0,r0+.073,h+.004,.174)
            wedge(g,'shoe',a,a+delta,r1-.082,R+.022,h+.087,.225)
            for t in [.175,.697]:
                p=railing_pt(j+t,(1.-t)*dz,.743)
                r=.021 if t<.5 else .014
                top=railing_pt(j+t,.95,.743)
                metal.cylinder('jade',p,top,r,9)
                metal.lathe('jade',p,[(r*1.571,0),(r*1.718,.045),(r,.073)],8)
                for h0 in (.261,.654):metal.ball('jade',p+Z*h0,(r*1.44,r*1.44,.033),9,5)
        for mat,h,r in [('jade',.247,.0161),('jade',.881,.024),('rail_wood',.953,.049)]:
            rail.tube(mat,[railing_pt(t,h,.742) for t in np.linspace(0,count,137)],r,12)
            rail.tube(mat,[ringpt(a,.742,z+h+count*dz) for a in np.linspace(a0-gap,a0+gap,26)],r,12)
        for t in np.linspace(-gap,gap,7):
            p=ringpt(t+a0,.742,z)
            metal.cylinder('jade',p,p+Z*.911,.024,9)
        # The brick stair drum opens to every landing.
        for j in range(36):
            a=a0+gap+j*delta*count/36;b=a0+gap+(j+1)*delta*count/36
            wedge(shell,'brick',a,b,R-.012,R+.163,z+(dz*count),dz*count,2)
        place=ringpt(.316,R-.09,z+2.31)
        shell.cylinder('brass',place-Z*.186,place+Z*.239,.017,12)
        shell.ball(('light','ffd99c',4.6),place,(.061,.061,.13),16,8)
        cine.light('旋梯 / 壁灯','POINT',place-X*.16,'ffd5a2',31.28,.18)
        cine.light('旋梯 / 天井散射','POINT',(CX,CY,z+1.668),'e9f1ff',24.37,.72)
        p=ringpt(pi*1.5,3.195,z+2.937)
        shell.box('brass',p,(.368,.368,.023))
        shell.box(('light','ffecd7',2.74),p-Z*.041,(.311,.311,.089))
        cine.light('旋梯 / 层间','AREA',p-Z*.086,'ffe0b6',29.78,(.331,.331),look=ringpt(pi*1.5,1.85,z+.51))
    for z in [LEVELS[0],LEVELS[-1]]:
        for mat,h,r in [('jade',.247,.0161),('jade',.881,.024),('rail_wood',.953,.049)]:
            if z==LEVELS[0]:rail.tube(mat,[ringpt(a,.742,z+h) for a in np.linspace(a0-gap,a0+gap,26)],r,12)
            else:rail.tube(mat,[ringpt(a,R+.01,z+h) for a in np.linspace(a0+gap,a0+tau-gap,106)],r,12)
        if z==LEVELS[-1]:
            for t in np.linspace(a0+gap,a0+tau-gap,66):
                p=ringpt(t,R+.01,z)
                metal.cylinder('jade',p,p+Z*.92,.019,9)
            for t in np.linspace(-gap,gap,7):
                p=ringpt(t+a0,.742,z)
                metal.cylinder('jade',p,p+Z*.911,.022,9)
    g.done('校史馆 / 螺旋踏步 · 每层二十步',where,edge=.0037)
    rail.done('老图 / 木扶手',where)
    metal.done('老图 / 形花栏杆',where)
    shell.done('老图 / 青砖梯间',where)
def rear_shell(g,where):
    surfaces()
    a=-26.34;b=25.926
    for i,z in enumerate(LEVELS):
        if i>=4:
            half=9.714
            lo=90.202+1.336*(i==4)
            hi=108.87
            al=-half;ar=half
        else:
            al=a;ar=b;lo=102.654;hi=116.37
        # Slabs meet the circular landing in one plane.
        xl,xr=CX-R,CX+R
        for x1,x2,y1,y2 in [(al,xl,lo,hi),(xr,ar,lo,hi),(xl,xr,lo,CY-R),(xl,xr,CY+R,hi)]:
            if i in (2,3,4) and x1<=-4.065 and x2>=-2.673 and y1<103.648 and y2>105.126:
                for u,vv,a1,b1 in [(x1,-4.065,y1,y2),(-2.673,x2,y1,y2),(-4.065,-2.673,y1,103.648),(-4.065,-2.673,105.126,y2)]:
                    g.block('parquet',u,vv,a1,b1,z-.193,z)
            else:g.block('parquet' if i>0 else 'floor',x1,x2,y1,y2,z-.193,z)
        for n in range(48):
            x=n*tau/48;y=(n+1)*tau/48
            square=lambda aa: R/max(abs(cos(aa)),abs(sin(aa)))
            pts=[ringpt(x,R-.001,z),ringpt(y,R-.001,z),ringpt(y,square(y),z),ringpt(x,square(x),z)]
            g.extrude('buff',pts,-Z*.143)
        for j in range(-6,7):
            for k in range(3):
                xx=CX+j*.477;yy=CY-R-(.5+k)*.477
                if yy<lo:continue
                g.box('pale' if (j+k)%2 else 'travertine',(xx,yy,z+.003),(.473,.473,.012))
        if i<4:
            holes=[(-5.719,-3.801,z,z+2.621),(3.801,5.719,z,z+2.621),(-12.322,-10.494,z,z+3.045),(10.494,12.322,z,z+3.045)] if i==1 else []
            top=LEVELS[i+1] if i<3 else z+1.46
            if i<3:
                for j in [-1,1]:
                    for x in range(6):
                        mid=j*20.51+(x-2.5)*1.735
                        holes.append((mid-.46,mid+.46,z+.21,z+2.42))
            ornament.panel(g,'cement',a,b,102.67,z,top,holes,.28)
            g.block('wall',a,b,116.081,116.37,z,top)
            for e in (a,b):
                g.box('cement',(e,109.51,(z+top)/2.),(.371,13.7,top-z))
            if i<=2:
                for ext in (-19.,-14.,-8.,0.,9.,14.,19.):
                    for yy in (105.722,111.491,115.693):
                        g.box('wall',(ext,yy,(top+z)/2),(.349,.41,top-z))
            if i<3:
                for s in (-1,1):
                    for q in range(5):
                        xx=(10.77+2.913*q)*s
                        for y in (105.78,111.624):
                            tall=1.982 if i==0 else 2.323
                            g.box('walnut',(xx,y,z+tall*.5),(.077,3.766,tall))
                            for k in range(7):g.box('dark_oak',(xx,y,z+.088+(tall-.136)*k/6),(.68,3.817,.032))
                            for k in [-1,1]:
                                g.box('oak',(xx,y+k*1.911,z+tall*.5),(.681,.046,tall))
    for x0,x1,u,vv in [(a,-7.46,102.596,116.124),(7.465,b,102.646,116.104),(-7.469,7.476,109.16,116.361)]:
        g.block('wall',x0,x1,u,vv,28.075,28.291)
    # Tower perimeter below the clerestory.
    plan=oldlib.oct_plan(9.74,5.833)
    for u,w in zip(plan,plan[1:]+plan[:1]):
        p=v(u[0],oldlib.CENTER+u[1],0);q=v(w[0],oldlib.CENTER+w[1],0)
        g.box('wall',(p+q)*.5+Z*30.236,((q-p).length+.073,.391,1.392),atan2(q.y-p.y,q.x-p.x))
    # A timber pulley and a rope beside the internal display.
    p=v(-3.369,104.239,32.391)
    g.cylinder('oak',p-X*.47,p+X*.47,.174,24)
    for sign in (-1,1):
        g.cylinder('walnut',p+X*sign*.425,p+X*sign*.48,.301,22)
        g.box('oak',p+v(sign*.554,.0,-1.276),(.11,.13,2.55))
    for sign in (-1,1):
        x=-3.369+sign*.685
        g.box('rail_wood',(x,104.394,32.367),(.117,1.546,.134))
        g.box('oak',(x-sign*.058,104.234,32.231),(.209,.191,.112))
        g.box('rail_wood',(x,104.394,29.892),(.129,1.531,.193))
        g.box('oak',(x-sign*.062,104.234,29.898),(.238,.188,.171))
    g.cylinder('oak',p+Y*.148,v(-3.369,104.387,F+1.958),.016,9)
    for x0 in (-4.054,-2.684):
        for y0 in (103.684,105.094):
            g.box('rail_wood',(x0,y0,26.107),(.072,.072,12.634))
    for z0 in LEVELS[1:5]:
        for sg in (-1,1):
            g.box('iron',(-3.369,104.387+sg*.711,z0+.412),(1.381,.024,.813))
            g.box('rail_wood',(-3.369,104.387+sg*.711,z0+.851),(1.397,.069,.068))
            g.box('rail_wood',(-3.369+sg*.684,104.387,z0+.851),(.064,1.451,.068))
            for i in range(9):
                g.box('iron',(-3.369+sg*.684,104.387+.155*(i-4),z0+.412),(.022,.028,.813))
    # A resting wooden book carriage and a bridle below the pulley.
    z0=F+.789
    g.box('oak',(-3.369,104.387,z0),(.941,.861,.073))
    for sg in [-1,1]:
        for sg1 in [-1,1]:
            p0=v(-3.369+sg*.458,104.387+sg1*.412,z0)
            g.cylinder('iron',p0,v(-3.369,104.387,z0+1.169),.009,12)
        g.box('walnut',(-3.369+sg*.451,104.387,z0+.129),(.022,.857,.217))
        g.box('walnut',(-3.369,104.387+sg*.417,z0+.129),(.901,.022,.217))
    spiral(layer('校史馆 / 旋梯与楼板开口',where))

@lru_cache(maxsize=6)
def antique_table(k=0):
    surfaces()
    g=Mesh();edge=Mesh();r=random.Random(37+k)
    where=asset('老图 / 三米长桌 · 笔槽 '+str(k))
    m='dark_oak'
    for sign in (-1,1):
        # Two equally wide boards separated by a cut-in, concave pen rest.
        edge.box('patina',(0,sign*.288,.756),(3.,.529,.052))
        edge.box(m,(0,sign*.527,.704),(2.976,.053,.056))
        for end in (-1,1):
            x=end*1.407;y=sign*.471
            g.box(m,(x,y,.37),(.088,.089,.689))
            g.box(m,(x,y,.048),(.097,.097,.052))
            g.box(m,(x,y,.641),(.108,.109,.137))
            g.box('benchtrim',(x,y,.017),(.092,.093,.034))
            g.box('rail_wood',(x,y,.571),(.095,.095,.012))
            g.box(m,(x*.995,y*.997,.128),(.098,.097,.083))
            for dx in (-.711,.706):
                g.box(m,(dx,y,.665),(1.396,.047,.113))
        g.box(m,(sign*1.409,0,.138),(.064,.901,.058))
        g.box(m,(sign*1.409,0,.639),(.077,.922,.114))
        edge.box(m,(sign*1.468,0,.754),(.059,.051,.052))
        for x in (-1.121,-.37,.37,1.124):
            g.box('benchtrim',(x,sign*.5,.654),(.076,.003,.024))
            for u in (-.026,.026):g.ball('bronze',(x+u,sign*.502,.654),.003,9,4)
    g.box(m,(0,0,.175),(2.804,.055,.063))
    g.box(m,(0,0,.676),(2.884,.06,.145))
    g.grid(m,[[v(x,.024*sin(t),.782-.0175*cos(t)) for t in np.linspace(-pi/2,pi/2,17)] for x in (-1.451,1.451)],False,True,True)
    g.box(m,(0,0,.755),(2.919,.048,.013))
    # Broken highlights where repeated use has dulled the lip.
    wear=Mesh()
    for i in range(83):
        at=r.uniform(-1.361,1.364);side=r.choice([-1,1])
        wear.cylinder('rail_wood',(at,side*.024,.781),(at+r.uniform(.016,.093),side*.0244,.7814),r.uniform(.00025,.00061),4)
    wear.done('桌面 / 边角磨损',where)
    g.done('桌下 / 榫头与横枨',where,edge=.0027)
    surface=edge.done('桌面 / 两扇与槽',where,edge=.0047)
    surface.modifiers[0].use_clamp_overlap=False
    return where
@lru_cache(maxsize=4)
def antique_chair(old=False):
    surfaces()
    where=asset('木椅 / 前排镂背' if old else '木椅 / 靠背')
    g=Mesh();m='dark_oak'
    def back(x,z):
        return v(x,-.194-.131*(z-.429)+.027*(x/.216)**2,z)
    for s in (-1,1):
        x=s*.187
        for j in (-1,1):
            g.beam(m,(x*1.072,j*.188,.0041),(x,j*.173,.424),.036,.034)
        g.box(m,(x,0,.189),(.019,.371,.024))
        g.box(m,(0,.177*s,.168),(.371,.024,.028))
        g.box(m,(s*.19,.007,.384),(.031,.412,.063))
        g.tube(m,curve([v(x,-.175,.365),back(x,.469),back(x,.683),back(x,.897)],4),[.0234]*13,18)
        g.box(m,(0,.183*s,.385),(.417,.037,.047))
        g.ball(m,back(x,.89),(.022,.021,.018),12,7)
    g.box(m,(0,.008,.433),(.438,.456,.039))
    wood=Mesh()
    path=[back(x,.9-.029*(x/.232)**2) for x in np.linspace(-.221,.221,35)]
    wood.tube(m,path,.0337,32)
    for qq in (-1,1):
        center=path[0 if qq<0 else -1]
        wood.ball(m,center,(.0137,.0337,.0337),24,13)
        wood.ball('rail_wood',center+v(qq*.0125,0,0),(.0016,.009,.009),20,9)
    wood.done('扶手 / 曲木椅背',where)
    g.tube(m,[back(x,.592-.014*(x/.207)**2) for x in np.linspace(-.189,.189,12)],.022,8)
    if old:
        # Two pierced backs in the middle of the front row. Motif extrapolated from fretwork.
        for sign in [-1,1]:
            for k in range(2):
                path=[(.172,.602),(.071,.624),(.048,.708),(.092,.742),(.126,.715),(.096,.688)]
                pts=[back(x*sign,z if k==0 else 1.474-z) for x,z in path]
                g.tube(m,curve(pts,5),.0122,16)
            g.tube(m,[back(.151*sign,z) for z in (.598,.884)],.0115,16)
        g.box(m,back(0,.741),(.036,.023,.283),Q(X,.13))
        g.ball('rail_wood',back(0,.748),(.047,.016,.064),16,9)
    else:
        for j in range(-2,3):
            p=back(j*.0611,.739)
            g.box(m,p,(.042,.024,.274),Q(X,.131))
    for s in [-1,1]:
        g.ball('benchtrim',back(s*.184,.882)-Y*.027,(.0064,.0058,.0064),10,5)
    g.done('木椅 / 横档与椅背',where,edge=.00484)
    return where
def table_layout(where):
    r=random.Random(3734)
    # The room now serves lectures. The chairs face the rostrum, with two historic chairs in front.
    for row in range(6):
        y=90.583+row*1.727
        for j,x in enumerate([-5.354,-2.093,2.093,5.354]):
            at=v(x,y,D)
            put(antique_table((row+j)%3),f'三米长桌 / {row+1:02}排 {j+1:02}列',where,at)
            for k in range(4):
                old=row==5 and (j,k) in [(1,3),(2,0)]
                p=at+v((k-1.5)*.711+r.uniform(-.024,.024),-.754+r.uniform(-.054,.044),0)
                if old:p.y-=.081
                put(antique_chair(old),'旧椅 · 第一排中间' if old else '礼堂 / 木椅',where,p,r.uniform(-.061,.061))
def chamber(where):
    g=Mesh();wood=Mesh();floor=Mesh()
    r=random.Random(768)
    # Warm terrazzo on the central aisle, pale flags on the flanks.
    pitch=.694
    for j in range(27):
        y=82.965+(j+.5)*pitch
        for i in range(-19,20):
            if abs(i)>13 and y<92.95:continue
            x=pitch*i
            mat='travertine' if i==0 or j==25 or abs(i)==18 else 'pale'
            floor.box((('tint',mat,r.choice([.934,1.,.967,1.048])) if i%4==0 else mat),(x,y,D-.0135),(pitch-.0036,pitch-.0036,.027))
    floor.box('floor',(0,96.99,D-.01),(26.836,12.303,.01))
    for q in [-1,1]:
        for x in (.403,.474,11.74,11.827):
            floor.box('shoe',(q*x,96.096,D+.001),(.033,12.201,.0032))
    floor.done('礼堂 / 石材拼花铺地',where,edge=.001)
    # Tall side windows, bronze mullions, ochre stone dado and a pale coved ceiling.
    for sg in [-1,1]:
        x=13.382*sg
        g.box('under',(x,97.772,D+9.143),(.213,10.292,.888))
        # End bays and the junction between the broader hall and the short vestibule.
        g.box('paint',(sg*11.658,92.974,D+4.77),(3.368,.167,9.568))
        g.box('under',(sg*11.658,93.109,D+1.542),(3.376,.119,3.084))
        g.box('buff',(sg*11.658,93.189,D+3.074),(3.401,.214,.146))
        g.box('walnut',(sg*11.656,93.237,D+.145),(3.397,.148,.298))
        for y in (93.244,102.168):
            g.box('paint',(sg*13.024,y,D+4.815),(.667,.729,9.601))
            g.box('buff',(sg*13.024,y,D+1.59),(.817,.886,3.212))
            for z,w in [(3.257,.161),(3.111,.099),(8.873,.184),(9.162,.296)]:
                g.box('wall',(sg*13.024,y,D+z),(.91,.943,w))
        g.box('paint',(sg*9.769,90.072,D+4.788),(.35,6.316,9.565))
        g.box('under',(sg*9.537,90.98,D+1.583),(.163,4.228,3.154))
        for j in range(4):
            yy=89.807+j*.801
            wood.box('walnut',(sg*9.353,yy,D+.144),(.241,.795,.278))
    # Close the clerestory behind the vestibule. Shallow arches above the door reveals.
    g.box('paint',(0,92.936,D+8.59),(27.,.281,2.011))
    g.box('paint',(0,89.388,D+5.504),(19.53,.315,4.516))
    for s in (-1,1):
        for x in (1.817,3.845,6.652,9.225):
            g.box('buff',(x*s,89.522,D+3.37),(.273,.221,6.722))
            g.box('wall',(x*s,89.539,D+3.206),(.411,.297,.139))
            g.box('wall',(x*s,89.511,D+.134),(.421,.287,.268))
        for x in (2.814,5.261,7.873):
            ornament.framed(g,'under',(x*s,89.574,D+4.943),(1.693,2.601),.126,.145)
    for hh in (3.137,6.514):g.box('wall',(0,89.561,D+hh),(19.351,.237,.146))
    for i in range(8):
        x=(i-3.5)*3.27
        for j in range(3):
            y=94.62+3.084*j
            g.box('paint',(x,y,D+9.509),(3.241,3.049,.138))
            for off in (-1,1):
                g.box('wall',(x+off*1.47,y,D+9.422),(.071,2.891,.051))
                g.box('wall',(x,y+off*1.405,D+9.422),(2.94,.076,.051))
    for i in range(-4,5):
        x=i*3.27
        g.box('under',(x,97.681,D+9.392),(.285,9.676,.199))
        g.box('paint',(x,97.681,D+9.258),(.201,9.597,.077))
    for yy in (93.152,96.169,99.242,102.361):
        g.box('paint',(0,yy,D+9.411),(26.59,.254,.268))
    for sg in [-1,1]:
        for z,w in ((8.843,.167),(9.012,.213),(9.26,.254)):
            g.box('paint',(0,97.761+sg*4.436,D+z),(26.167,w+.123,w))
    g.done('礼堂 / 窗楣与藻井',where,edge=.014)
    wood.done('踢脚',where,edge=.006)


def rostrum(where):
    g=Mesh();iron=Mesh()
    # Low stage with a shallow, clipped proscenium. A lecturer can enter by either door.
    for sign in (-1,1):
        x=sign*4.76
        ornament.panel(g,'under',min(sign*3.38,sign*13.319),max(sign*3.38,sign*13.319),102.222,D,D+3.235,
                       [(x-.963,x+.963,D,D+2.547),(sign*11.408-.917,sign*11.408+.917,D,D+3.015)],.346)
        arcade(g,sign*11.408,102.188,1)
        g.box('paint',(sign*8.34,102.338,D+6.383),(9.974,.412,6.369))
        g.box('buff',(sign*8.34,102.163,D+3.249),(9.994,.277,.152))
        g.box('walnut',(x,102.42,D+2.619),(2.168,.445,.217))
        for s in [-1,1]:
            g.box('walnut',(x+s*.944,102.43,D+1.25),(.095,.496,2.5))
            ornament.sash(g,x+s*.467,102.55,D+1.244,.926,2.454,'dark_oak',1.493 if sign>0 else 1.375,-s,2,1,'walnut',.083,.071)
        for off in (3.396,6.257,9.912):
            xx=sign*off
            g.box('under',(xx,102.142,D+4.724),(.304,.314,9.511))
            for h in (.204,3.162,8.219,8.517):
                g.box('buff',(xx,102.065,D+h),(.462,.417,.164))
        for xx in (7.088,9.017):
            ornament.framed(g,'buff',(sign*xx,102.184,D+1.626),(1.723,2.772),.071,.107)
        # Warm Art Deco sconces set into the stone dado.
        for xx in (3.567,8.382,12.362):
            p=v(sign*xx,101.961,D+2.102)
            g.box('brass',p,(.312,.158,.721))
            g.box(('light','ffb557',2.186),p-Y*.086,(.236,.033,.587))
            for dx in (-.078,0,.078):g.box('bronze',p+v(dx,-.111,0),(.012,.014,.611))
            cine.light('校史馆 / 低处的琥珀光','POINT',p-Y*.211,'ffd096',2.94,.204)
        # The historical portrait positions are reserved, without reproducing the exhibits.
        for x0,z0,w,h in [(4.842,5.179,1.42,1.884),(8.273,5.497,1.85,2.388),(11.563,5.632,1.94,2.591)]:
            xx=x0*sign
            g.box('buff',(xx,102.137,D+z0),(w,.078,h))
            ornament.framed(g,'walnut',(xx,102.086,D+z0),(w,h),.051,.104)
            g.box('under',(xx,102.076,D+z0+.062),(w*.816,.043,h*.764))

            exhibition(where,(xx,102.045,D+z0+.072),w*.803,h*.791,(0 if sign<0 else 3)+[4.842,8.273,11.563].index(x0))
        for h in range(3):
            g.box('dark_oak',(sign*2.753,100.738+.146*h,D+.088+.151*h),(1.032,.316,.174))
    # Clip two top corners as observed, with a recessed, dormant screen.
    g.box('dark_oak',(0,101.755,D+.235),(6.873,1.607,.47))
    g.box('dark_oak',(0,102.309,D+4.394),(6.54,.315,7.934))
    g.box('paint',(0,102.339,D+9.02),(6.998,.433,1.144))
    g.box('#1e2831',(0,102.105,D+4.293),(5.758,.072,4.582))
    for sg in [-1,1]:
        for j,mat in enumerate(('paint','buff','wall')):
            xx=sg*(3.227+.086*j);z=D+7.698
            g.beam(mat,v(xx,101.95,z),v(sg*(2.485+j*.054),101.95,D+8.456+.073*j),.212,.137)
            g.box(mat,(xx,101.95,D+4.05),(.101,.227,7.41))
        g.box('walnut',(sg*3.024,102.087,D+4.123),(.255,.207,7.343))
    g.box('buff',(0,101.95,D+8.56),(5.174,.255,.272))
    for j in range(-2,3):
        g.box('wall',(j*1.017,102.107,D+7.278),(.83,.042,.414))
        ornament.framed(g,'oak',(j*1.017,102.054,D+7.278),(.813,.368),.041,.089)
    g.box('walnut',(0,101.477,D+.934),(5.476,.643,.914))
    g.box('dark_oak',(0,101.5,D+1.412),(5.54,.733,.067))
    for x in [-1.937,-.956,0.,.956,1.937]:
        ornament.framed(g,'dark_oak',(x,101.149,D+.937),(.884,.706),.034,.036)
        pt=v(x,101.483,D+1.481)
        iron.ball('iron',pt,(.052,.068,.035),10,6)
        iron.tube('iron',curve([pt,pt+Z*.168,pt+v(.032,.074,.295),pt+v(.046,.14,.318)],7),.0057,7)
        iron.ball('iron',pt+v(.046,.14,.318),.019,8,5)
    ornament.label('珞珈讲坛','#cab18d',(0,102.059,D+4.362),.602,where,extrude=.0014,spacing=1.218)
    g.done('珞珈讲坛 / 讲台与两侧入口',where,edge=.008)
    iron.done('桌上的麦克风',where)
def passage(where):
    # Open entrance, two leaves at each threshold. Side returns remain opaque.
    g=Mesh();dark=Mesh()
    ornament.panel(g,'under',-9.618,9.618,89.124,D,D+4.454,[(-1.638,1.638,D,D+3.125),(-8.869,-7.035,D,D+3.015),(7.035,8.869,D,D+3.015)],.276)
    for s in (-1,1):
        arcade(g,s*7.952,89.063,-1)
        for x in (1.716,3.451,5.711,9.25):
            g.box('buff',(s*x,88.992,D+2.557),(.333,.317,5.151))
            g.box('buff',(s*x,88.984,D+.167),(.425,.44,.333))
            g.box('wall',(s*x,88.946,D+4.728),(.534,.453,.211))
        for y in (83.285,87.007):
            g.box('paint',(s*9.662,y,D+2.548),(.59,1.203,5.104))
        g.box('under',(s*9.712,86.278,D+2.63),(.342,6.612,5.32))
        for y in (84.323,85.648,86.973):
            p=v(s*3.017,y,D+.428)
            dark.box('dark_oak',p,(.067,.094,.854))
        dark.box('walnut',(s*3.017,85.611,D+.883),(.181,3.056,.075))
        dark.box('oak',(s*3.017,85.611,D+.55),(.079,3.023,.355))
        # Recessed, passable inner doors with dark timber panels and brass pulls.
        x=s*1.568
        q=rotz(s*1.487)
        p=v(x,89.109,D)
        def piece(m,x,y,z,w,b,h):
            dark.box(m,p+q@v(x*s,y,z),(w,b,h),q)
        for i in [-.062,-1.491]:piece('dark_oak',i,0.,1.521,.131,.108,3.04)
        for z0 in (.114,1.084,2.968):piece('dark_oak',-.78,0,z0,1.41,.121,.167)
        piece('walnut',-.78,.0,.589,1.264,.067,.841)
        piece('glass',-.78,0,2.025,1.281,.019,1.754)
        for j in [-.583,-.992]:piece('walnut',j,.0,2.028,.037,.055,1.812)
        for z0 in [1.547,2.137,2.578]:piece('walnut',-.781,.0,z0,1.298,.061,.048)
        for side in [-1,1]:
            piece('brass',-1.421,side*.115,1.146,.023,.026,.373)
            for z0 in [.965,1.324]:piece('brass',-1.421,side*.076,z0,.042,.093,.026)
        for z in [3.071,3.184]:g.box('dark_oak',(0.,89.112,D+z),(3.306,.531,.133))
        g.box('dark_oak',(s*1.602,89.148,D+1.487),(.123,.468,2.994))
        for j in range(3):
            p=v(s*(2.481+1.768*j),88.927,D+2.114)
            dark.box('walnut',p,(1.241,.079,2.059))
            dark.box('buff',p-Y*.047,(1.128,.035,1.928))
            exhibition(where,p-Y*.081,.946,1.648,j+4*(s>0))
    g.box('paint',(0,86.336,D+5.04),(19.7,7.09,.224))
    for j in range(-3,4):
        g.box('wall',(2.633*j,86.086,D+4.874),(.139,6.816,.182))
    for j in range(5):
        g.box('wall',(0,83.377+1.339*j,D+4.884),(19.861,.16,.162))
    for y in [83.955,86.631,87.984]:
        p=v(0,y,D+4.336)
        dark.cylinder('brass',p,p+Z*.661,.021,10)
        dark.lathe('bronze',p,[(.21,.017),(.266,.067),(.169,.126),(.098,.203),(.04,.258)],18)
        dark.ball(('light','ffe0a6',7.24),p-Z*.051,(.176,.176,.167),16,9)
        cine.light('门厅 / 吊灯','POINT',p-Z*.22,'ffda9c',29,.381)
    dark.box('walnut',(0,88.935,D+3.564),(3.49,.184,.599))
    ornament.label('武汉大学校史馆','#cdb789',(0,88.829,D+3.572),.323,where,spacing=1.166)
    g.done('前厅 / 方梁与抹灰墙面',where,edge=.012)
    dark.done('前厅 / 双扇木门',where,edge=.006)
def reading_room(where):
    surfaces()
    passage(where)
    chamber(where)
    table_layout(layer('保留的二十四张长桌',where))
    rostrum(where)
    galleries(layer('校史展 / 三层陈列示意',where))
    for s in [-1,1]:
        cine.light('礼堂 / 两侧高窗','AREA',(13.031*s,97.697,D+5.817),'fff3db' if s==1 else 'dbeaff',1124 if s>0 else 676,(7.,5.33),look=(2.337*s,96.289,D+1.197)).visible_glossy=False
    cine.light('书库 / 西侧入口','POINT',(-4.578,104.81,D+2.81),'ffdfb3',48,.41)
    for sig in (-1,1):
        for x0 in (7.724,11.217):
            cine.light('书库 / 陈列间','AREA',(sig*x0,105.812,F+2.97),'fff4e6',78,(1.164,.474),look=(sig*x0,106.911,F+.758))
    cine.light('书库 / 西藏书架','POINT',(-10.072,108.134,D+2.71),'ffe7cf',62,.624)
    # A focussed bounce through the tall windows. Frame and leaf silhouettes break the pool of light.
    soft=cine.light('礼堂 / 东窗斜射','AREA',(14.475,96.707,D+7.743),'ffebc6',1047,(1.383,.713),look=(.472,98.772,D+.766))
    soft.data.spread=radians(33.7)
    soft.data.specular_factor=.615
    soft.visible_glossy=True
    cine.light('礼堂 / 南壁反射','AREA',(-1.465,90.318,D+5.66),'d1e6ff',374,(4.862,2.89),look=(1.255,97.77,D+.473)).visible_glossy=False
    cine.light('礼堂 / 顶棚反光','AREA',(0.,96.283,D+8.489),'ffead0',492,(8.683,5.276),look=(0,97.111,D+1.932)).visible_glossy=False
    cine.light('前厅 / 反光','AREA',(0.,83.536,D+3.716),'fff7da',94.381,(2.,2.66),look=(-1.69,89.116,D+1.36)).visible_glossy=False

def room():
    surfaces()
    oldlib.build(lod=0,interior=True)
    oldlib.plaza(layer('平台 / 台基'),False,True)
    outside=layer('窗外 / 狮子山')
    avenue.terrace(outside,quality=2,perimeter=False)
    for sg in [-1,1]:
        for j,(x,y,k) in enumerate([(37.471,116.326,1.345),(31.424,110.572,1.273),(49.721,111.417,1.414),(58.223,97.381,1.515)]):
            put(garden.tree('camphor',433+sg+21*j,2,'spring',True),'高窗外 / 春日',outside,(sg*x,y,17.795),1.015*j+sg,k)
    where=layer('来访 / 周末')
    students.passing(where,2,(-8.456,95.166,D),(-8.041,98.912,D),period=15.343,phase=.132,lod=1)
    students.passing(where,8,(-8.192,94.232,D),(-7.777,97.792,D),period=14.62,phase=.529,lod=1,pack=False)
def take(c):
    cine.sky('blue',az=-52.86,alt=49.49,ex=1.94,fill=1.16,sun=4.183)
    room()
    if c.number==20:
        def path(f,t):
            u=ease_out(t,.194)
            p=v(.18-.31*u,86.34+4.32*u,D+1.52+.07*u)
            target=v(-.154-4.658*smooth((u-.072)/.934),100.4+.44*u,D+2.597+1.395*smooth(t))
            return p,target,mix(4.731,8.911,smooth((t-.13)*1.468)),19.68,.051-.086*u,2.016-.353*smooth(t)
        roll(c.slug,19.68,3.55,path)
    else:
        def path(f,t):
            t=ease_out(t,.184)
            p=v(-.82+.419*t,96.843+.598*t,D+1.124-.171*t)
            target=v(1.114,97.643+.798*t,D+.74+.114*smooth(t))
            axis=(target-p).normalized()
            detail=v(.967,98.136,D+.872)
            dist=mix(1.567+(1.671-1.567)*t,(detail-p).dot(axis),smooth((f-35)/26))
            return p,target,dist,47.38,.16-.23*t,1.414
        roll(c.slug,47.38,2.26,path)


def exhibition(where,center,w,h,k):
    """Original pen elevations for the display panels. No third-party pictures embedded."""
    g=Mesh()
    k=k%6
    c=V(center);ink='#574e44';shade='#8a7663';wash='#c6b292';light='#d6c5a9'
    seed=822+k
    r=random.Random(seed)
    def p(x,z,t=1):return c+v(x*w,-.00161*t,z*h)
    def plane(mat,x,z,b,d,j):
        g.box(mat,p(x,z,j),(b*w,.00186,d*h))
    def line(mat,x1,z1,x2,z2,size=.0054,j=12):
        g.cylinder(mat,p(x1,z1,j),p(x2,z2,j),w*size*.5,6)
    def arc2(mat,coords,width=.008,j=10):
        for (x,z),(y,t) in zip(coords,coords[1:]):line(mat,x,z,y,t,width,j)
    def house(center,z,d,h,n,roof=True,tall=False):
        plane(wash,center,z+h*.5,d,h,3)
        plane(shade,center,z+h*.844,d,.025,4)
        plane(ink,center,z+.011,d,.012,4)
        for i in range(n):
            x=center+d*((i+.5)/n-.5)
            plane(ink,x,z+h*.391,d/n*.56,h*.482,5)
            if tall:
                plane(shade,x,z+h*.623,d/n*.76,h*.251,6)
                plane(ink,x,z+h*.665,d/n*.51,h*.13,7)
            plane(light,x,z+h*.39,d/n*.08,h*.431,8)
        if roof:
            arc2(ink,[(center+d*x,z+h+u) for x,u in [(-.57,.028),(-.48,.001),(.48,.001),(.57,.028)]],.017,8)
            for i in range(8):
                f=i/7
                t=d*(1.063-f*.4)*.5
                line(shade,center-t,z+h+.009+.061*f,center+t,z+h+.009+.061*f,.012,7)
            plane(ink,center,z+h+.081,d*.759,.011,9)
        else:plane(ink,center,z+h,d*1.057,.014,6)
    plane('#e1cfb6',0,0,.995,.996,0)
    plane('#bba990',0,-.257,.924,.145,1)
    plane('#c7bdaa',0,.225,.924,.193,1)
    for i in range(14):
        y=.133+.014*i
        line(wash,r.uniform(-.461,.049),y,r.uniform(.082,.454),y,r.uniform(.002,.006),2)
    for j in range(7):
        a=-.427+j*.143
        line(shade,a,-.295,a*.74,-.187,.004,3)
    for j in range(12):
        a=-.298+j*.012
        line(shade,-.425+.018*j,a,.425-.018*j,a,.003,3)
    if k==0: # dormitory with the stair in the middle
        for sig in [-1,1]:
            for z in (-.215,-.099,.017):
                house(sig*.244,z,.289,.092,4,False)
            house(sig*.317,.12,.178,.092,2,True)
        house(0,-.179,.299,.316,3,True,True)
        plane(ink,0,-.09,.114,.198,12)
    if k==1:
        house(-.014,.069,.418,.149,7,True)
        for sig in (-1,1):house(sig*.29,-.214,.217,.218,3,True,True)
        house(0,-.176,.376,.306,3,True,True)
        for j in range(4):
            plane(light,(j-1.5)*.117,-.06,.015,.217,8)
        plane(ink,0,.322,.015,.107,9)
    if k==2:
        for sig in (-1,1):house(sig*.272,-.201,.196,.298,3,True)
        house(0,-.194,.371,.414,5,True,True)
        house(0,-.219,.292,.184,3,False)
    if k==3:
        for sig in [-1,1]:
            house(sig*.243,-.196,.254,.274,3,True)
            plane(ink,sig*.101,-.038,.021,.341,11)
        house(0,.054,.347,.139,4,True)
        plane(shade,0,.047,.201,.073,12)
    if k==4:
        house(0,-.19,.714,.126,11,False)
        for sig in [-1,1]:house(sig*.262,-.056,.187,.144,4,True)
        house(0,-.096,.317,.22,4,True)
        house(0,.204,.167,.066,3,True)
    if k==5:
        for sig in [-1,1]:house(sig*.307,-.201,.175,.378,3,True)
        house(0,-.211,.379,.189,5,True)
        for j in range(4):
            x=(j-1.5)*.093
            plane(ink,x,.123,.017,.171,4)
        plane(shade,0,.191,.445,.041,5)
    for sig in [-1,1]:
        for j in range(4):
            x=sig*r.uniform(.371,.447);z=r.uniform(-.138,.187)
            line(ink,x,-.242,x-sig*.021,z,.009,14)
            for a in range(18):
                h0=r.uniform(-.069,.069);x0=x+r.uniform(-.046,.031)
                d=r.uniform(.029,.086)
                line(shade if a%3 else ink,x0-d*.37,z+h0,x0+d*.36,z+h0+.015,.014,15)
    line(ink,-.283,-.418,.283,-.418,.004,17)
    plane('#985344',.328,-.399,.043,.039,16)
    g.done('画框 / 钢笔建筑小稿',where)
    names=['老斋舍','老图书馆','老理学院','大学牌坊','老文学院','宋卿体育馆']
    ornament.label(names[k],ink,p(0,-.364,18),w*.064,where,extrude=.00077,spacing=1.21)


def ease_out(t,width):
    u=1.-width/2
    return t/u if t<1.-width else 1.-.5*(1.-clamp(t))**2/(width*u)

def varnish():
    m,n=mats.make('老图 / 常年使用的深色桌板','735641')
    a=n.coord()
    col,he,ro=n.scan('american_walnut_veneer',1.31,a)
    grain=n.noise(n.scale(a,(5.,113.,47.)),1.,4,.58,.153)
    fine=n.noise(n.scale(a,(28.,586.,174.)),1.,2,.49,.08)
    scuff=n.noise(n.scale(a,(1.3,3.98,2.16)),3.47,4,.56,.173)
    high=n.ramp(scuff,.459,.88,0,1,'SMOOTHSTEP')
    color=n.tint(col,'956951')
    color=n.tint(color,(1.34,1.33,1.14),high)
    color=n.tint(color,(.516,.496,.502),n.ramp(grain,.23,.61,0,1))
    scratch=n.ramp(fine,.646,.925,0,1,'SMOOTHSTEP')
    color=n.mix(color,'b59979',n.mul(.282,n.mul(high,scratch)))
    rough=n.add(n.ramp(ro,.22,.94,.246,.639),n.mul(n.add(grain,scuff),.047))
    nor=n.bump(n.add(n.mul(fine,.28),grain),.00017,.52,n.bump(he,.00043,.56))
    n.output(n.pbr(color,n.add(rough,.118),nrm=nor,IOR=1.44,**{'Specular IOR Level':.211}))
    mats.define('patina',m)


def arcade(g,x,y,side):
    # Doorway cut into the partition with stone voussoirs and a higher corner keystone.
    rad=.916;h=D+2.057;dep=.613 if side>0 else .484
    def curve(a,r,dy):return v(x+cos(a)*r,y+dy,h+sin(a)*r)
    for k in range(36):
        a=k*pi/36;b=(k+1)*pi/36
        p=curve(a,rad,0);q=curve(b,rad,0)
        g.extrude('under',[p,q,v(q.x,y,D+3.017),v(p.x,y,D+3.017)],Y*dep)
    for j in range(19):
        a=j*pi/19+.00214;b=(j+1)*pi/19-.00214
        r=rad+(.186 if j!=9 else .234)
        g.extrude('buff',[curve(a,rad-.021,-.078),curve(a,r,-.078),curve(b,r,-.078),curve(b,rad-.021,-.078)],Y*(dep+.146))
    for sg in (-1,1):
        g.box('buff',(x+sg*(rad+.079),y+dep*.5,D+1.047),(.21,dep+.125,2.096))
        g.box('wall',(x+sg*(rad+.079),y+dep*.5,h),(.297,dep+.201,.112))
        g.box('wall',(x+sg*(rad+.079),y+dep*.5,D+.147),(.287,dep+.207,.294))
    g.box('pale',(x,y+dep*.5,D-.032),(1.91,dep+1.011,.061))


def galleries(where):
    """Exhibition circulation and original architectural vignettes. Not copies of exhibits."""
    def table(g,x,y,z,w=2.32):
        # Reading case with a low glazed surround and a few archival folders.
        g.box('dark_oak',(x,y,z+.342),(w-.254,.413,.684))
        g.box('bronze',(x,y,z+.073),(w-.149,.471,.138))
        g.box('walnut',(x,y,z+.741),(w,.719,.235))
        g.box('buff',(x,y,z+.856),(w-.022,.703,.024))
        for s in [-1,1]:
            g.box('glass',(x,y+s*.344,z+1.),(w,.008,.284))
            g.box('glass',(x+s*(w/2-.017),y,z+1.),(.01,.688,.284))
            g.box('bronze',(x,y+s*.344,z+1.149),(w,.017,.027))
            for q in [-1,1]:g.box('bronze',(x+s*(w/2-.015),y+q*.34,z+1.),(.019,.016,.312))
            j=x+s*.54;mat='#786044' if s>0 else '#57423c'
            g.box(mat,(j,y,z+.875),(.619,.428,.018),.05*s)
            for k in [-1,1]:
                g.box('paper',(j+.154*k,y,z+.901),(.293,.407,.042),Q(Y,.052*k))
                for line in range(16):
                    xx=k*.157+j
                    g.box('#958570',(xx,y+.134-line*.018,z+.923),(.214-.047*(line%5==0),.004,.002),Q(Y,k*.051))
        g.box('glass',(x,y,z+1.157),(w-.008,.697,.008))
    g=Mesh()
    # Public circulation in the rear of the hall. A lower light level keeps the stair lamps legible.
    for x in [-4.943,4.414]:
        table(g,x,112.092,F)
        table(g,x,112.092,LEVELS[0])
    for z0 in LEVELS[:3]:
        for x0 in [-4.64,5.266]:
            cine.light('校史馆 / 陈列上方','AREA',(x0,112.318,z0+3.138),'ffedcc',139,(1.573,.683),look=(x0,114.25,z0+.84)).visible_glossy=False
            g.box('bronze',(x0,112.178,z0+3.224),(1.674,.419,.085))
            g.box(('light','ffe9bf',3.14),(x0,112.178,z0+3.174),(1.613,.362,.024))
        for sig in [-1,1]:
            cine.light('书库 / 借阅道','AREA',(14.226*sig,108.45,z0+2.916),'fff1e1',184,(5.366,.862),look=(14.26*sig,108.2,z0+.5))
    for i,(z,name,p0) in enumerate([(LEVELS[0],'百年风华',115.716),(LEVELS[4],'群星璀璨',99.083),(LEVELS[5],'华章日新',99.083)]):
        g.box('dark_oak',(0,p0+.19,z+1.381),(11.51,.162,2.742))
        g.box('walnut',(0,p0+.103,z+1.349),(11.376,.067,2.573))
        for j in [-2,-1,1,2]:
            x=2.239*j
            g.box('bronze',(x,p0+.06,z+1.421),(1.548,.073,2.18))
            exhibition(where,(x,p0,z+1.421),1.446,2.067,(i*2+j+2)%6)
        ornament.label(name,'#ead5a6',(0,p0+.042,z+1.657),.434,where,spacing=1.244)
        ornament.label('武汉大学校史馆','#deccab',(0,p0+.039,z+1.227),.134,where,spacing=1.284)
        if i>0:
            table(g,0,96.411,z,2.407)
            for s in (-1,1):table(g,s*4.289,96.411,z,2.407)
        for s in (-1,1):
            cine.light('校史馆 / 陈列壁洗光','AREA',(s*2.975,p0-2.153,z+2.746),'fff2e4',127,(2.014,.361),look=(s*2.363,p0,z+1.391)).visible_glossy=False
    cine.light('校史馆 / 旧辘轳','AREA',(-.726,102.321,33.08),'ffecd3',112,(1.791,.605),look=(-3.379,104.39,31.872))
    for z in (LEVELS[4],LEVELS[5]):
        cine.light('上层 / 旋梯','AREA',(1.156,102.179,z+2.887),'ffe7cb',118,1.824,look=(3.721,104.67,z+.384))
    g.done('展柜与展墙 / 主题示意',where,edge=.003)
