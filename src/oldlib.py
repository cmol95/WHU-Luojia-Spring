"""Library at the crown of Shizishan. Local axes from OSM, facade proportions
after the historic southern elevation preserved by the Wuhan University Archives."""
from geo import *
from ornament import *
from roofs import *
from dorm import stairs
import cine
Z0=17.795
FLOOR=19.783
CENTER=99.093
EAVE=37.276
def oct_plan(a,b):
    return [(-b,-a),(b,-a),(a,-b),(a,b),(b,a),(-b,a),(-a,b),(-a,-b)]
def oct_ring(g,m,a,b,z0,z1):
    g.extrude(m,[v(x,CENTER+y,z0) for x,y in oct_plan(a,b)],Z*(z1-z0))
def tower(where,lod,interior=False):
    g=Mesh();w=Mesh();rim=Mesh()
    # Clerestory drum. Each of the four broad elevations has five recessed lights.
    def ring(m,a,b,z0,z1):
        if not interior:return oct_ring(g,m,a,b,z0,z1)
        # Hollow drum. Keep the octagonal envelope and leave the upper floor usable.
        wall=oct_plan(a,b)
        for i,(x,y) in enumerate(wall):
            u,w=wall[(i+1)%8];L=(v(x-u,y-w)).length
            q=atan2(w-y,u-x)
            g.box(m,v((x+u)/2,CENTER+(y+w)/2,(z0+z1)/2)+rotz(q)@v(0,.208),(L+.086,.426,z1-z0),q)
    ring('cement',10.017,5.98,30.91,33.841)
    ring('granite',10.197,6.107,33.75,33.952)
    ring('limestone',10.088,6.043,33.952,34.11)
    ring('granite',9.962,5.991,34.105,34.677)
    plan=oct_plan(9.87,5.94)
    for i,(a,b) in enumerate(zip(plan,plan[1:]+plan[:1])):
        A=v(a[0],CENTER+a[1],0);B=v(b[0],CENTER+b[1],0)
        rot=atan2((B-A).y,(B-A).x);q=rotz(rot)
        length=(A-B).length
        c=Mesh();nn=5 if i%2==0 else 2
        dx=length/nn
        c.box('glass' if interior else 'darkglass',(length*.5,.184,35.159),(length,.027 if interior else .431,1.145))
        for j in range(nn):
            x=(j+.5)*dx
            framed(c,'bronze',(x,-.085,35.219),(dx-.357,.885),.042,.071)
            for sign in [-1,1]:
                c.box('bronze',(x+sign*dx*.214,-.11,35.196),(.037,.066,.837))
                c.box('bronze',(x,-.11,35.218+sign*.17),(dx-.34,.061,.043))
            c.box('granite',(x,-.16,34.617),(dx+.041,.582,.195))
            relief(c,x,-.302,35.932,dx-.014,.505)
            if lod<=1:
                for cnt in [-.223,.223]:c.box('granite',(x+cnt,-.23,32.814),(.265,.214,.24))
        for j in range(nn):
            c.box('limestone',(j*dx,-.112,35.181),(.528,.689,1.296))
            for z in [34.65,35.738]:c.box('granite',(j*dx,-.11,z),(.592,.768,.143))
        c.box('granite',(length*.5,-.061,36.026),(length,.448,.555))
        c.box('granite',(length*.5,-.117,36.211),(length,.629,.104))
        c.box('base_stone',(length*.5,.043,36.716),(length,.356,.916))
        g.join(c,A,q)
        row=Mesh()
        for k in range(3 if not i%2 else 1):
            x=length/2+1.249*(k-(1 if not i%2 else 0))
            row.box('void',(x,-.198,32.887),(1.107,.11,.348))
            for t in range(7):row.box('granite',(x+.152*(t-3),-.279,32.886),(.048,.068,.365))
        w.join(row,A,q)
        for k in range(nn):dougong(rim,mix(A,B,k/nn)-Y*.001-q@Y*1.015+Z*36.323,rot,.862,'granite')
    oct_ring(g,'granite',10.526,6.512,36.94,37.152)
    g.done('八角楼冠 · 高侧窗与短斜面',where,edge=.011 if lod==0 else 0)
    w.done('十字风孔',where);rim.done('檐下斗拱',where)
    octagon_roof(where,(0,CENTER,EAVE),12.36,7.345,6.007,3.76,lod)
    fin=Mesh()
    # The conspicuous ventilating stack, built as annular louvres with a narrow cap.
    zz=EAVE+6.98
    fin.cylinder('base_stone',(0,CENTER,zz-1.21),(0,CENTER,zz),.721,28)
    fin.lathe('base_stone',(0,CENTER,zz),[(.75,-.15),(.796,.18),(.627,.327),(.559,.473),(.371,.65),(.351,3.291)],25)
    for j in range(9):
        r=.58-.014*abs(j-4)
        fin.lathe('granite',(0,CENTER,zz+.61+j*.331),[(r-.114,0),(r,.036),(r,.094),(r-.169,.195)],32)
    fin.lathe('bronze',(0,CENTER,zz),[(.348,3.18),(.443,3.325),(.44,3.621),(.525,3.671),(.49,3.747),(.25,3.84),(.087,3.862)],32)
    fin.done('老图塔刹 / 叠环烟囱',where,edge=.014)
def architrave(g,cx,y,z,w,h):
    g.box('limestone',(cx,y,z),(w,.34,h))
    g.box('granite',(cx,y-.17,z+h*.438),(w+.095,.219,.096))
    g.box('granite',(cx,y-.17,z-h*.435),(w+.076,.238,.084))
    relief(g,cx,y-.217,z,w-.21,h*.76)
def southern_window(g,center,width,panes,detail,stone=True):
    x,y,z=center
    if stone:g.box('base_stone',(x,y+.037,z),(width,.242,6.685))
    dx=(width-.24)/panes
    for j in range(panes):
        xx=x+dx*(j-(panes-1)/2)
        for dz,hh in [(-1.35,2.73),(.994,1.514),(2.721,.795)]:
            stone_window(g,xx,y-.195,z+dz,dx-.035,hh,'bronze',detail,'darkglass')
        g.box('granite',(xx+dx*.5,y-.197,z-.168),(.128,.24,5.026))
    architrave(g,x,y-.225,z+2.041,width,.478)
    g.box('granite',(x,y-.164,z-2.816),(width+.112,.34,.208))
    g.box('granite',(x,y-.149,z+3.316),(width+.136,.274,.164))
def main_front(where,lod,interior=False):
    g=Mesh();stairs_mesh=Mesh();trim=Mesh()
    # Historic south elevation: front spans 39.6 m. 3 deep openings, built-out end rooms.
    stairs(stairs_mesh,76.221,11,2.949/11,Z0,(FLOOR-Z0)/11,19.67,.46,'step','granite')
    stairs_mesh.block('wetstone',-10.34,10.34,79.17,92.7,FLOOR-.216,FLOOR)
    stairs_mesh.block('dampbase',-10.68,10.68,79.122,92.7,Z0-.12,FLOOR-.162)
    for side in [-1,1]:
        x=side*9.77
        stairs_mesh.extrude('base_stone',[(x,76.231,Z0-.06),(x,76.23,Z0+.15),(x,79.21,FLOOR-.034),(x,79.21,Z0-.06)],X*(side*.511))
        for j in range(2):stairs_mesh.beam('granite',(x+side*(.14+j*.17),76.227,Z0+.163),(x+side*(.14+j*.17),79.2,FLOOR+.095),.204,.144)
        stairs_mesh.box('granite',(side*10.46,79.128,18.627),(.392,.36,2.466))
    stairs_mesh.done('门前十一阶与前廊',where,edge=.011)
    for sign in (-1,1):
        xx=sign*15.303
        g.box('dampbase',(xx,85.952,18.527),(9.332,13.96,2.252))
        step_mould(g,(xx,85.952,19.395),9.469,.416,14.119)
        g.box('base_stone',(xx,86,23.545),(9.134,13.81,7.79))
        southern_window(trim,(xx,78.932,23.926),5.319,3,lod<=1)
        for off in [-1,1]:
            for ds in [3.054,4.212]:pilaster(trim,xx+off*ds,78.83,FLOOR-.126,27.579,.691,.747)
        # Five narrow latticed window units on the returns.
        side=Mesh()
        southern_window(side,(0,.0,23.926),8.278,5,lod<=1)
        for v0 in [-1,1]:
            for a in (4.72,5.783):pilaster(side,v0*a,0,FLOOR-.145,27.677,.714,.624)
        trim.join(side,v(sign*19.91,85.991,0),rotz(sign*pi/2))
        for j in [0,1]:
            x=sign*(10.946-j*1.057)
            g.box('granite',(x,80.453,23.59),(.579,3.083,7.689))
        g.box('base_stone',(xx,86.08,27.485),(9.581,14.589,.694))
        g.box('granite',(xx,86.08,27.776),(9.731,14.81,.245))
        # Cross gables project over the two flanking groups of windows.
        hip(where,(xx+sign*.591 if interior else xx,84.526 if interior else 85.63,28.021),15.793 if interior else 17.984,11.178 if interior else 12.36,4.587,2.639,.921,lod,angle=pi/2,tip=.613)
    # The colonnade is modelled through to the entrance doors, without a blocking box.
    for xx in [-10.176,-3.592,3.592,10.176]:
        pilaster(trim,xx,79.074,FLOOR-.021,27.805,.997,.968)
        g.box('base_stone',(xx,80.761,25.415),(.738,3.241,.645))
    for i,(l,r) in enumerate([(-10.174,-3.592),(-3.592,3.592),(3.592,10.174)]):
        c=(l+r)*.5
        architrave(g,c,79.019,25.124,r-l-.799,.568)
        for sgn in [-1,1]:
            # Incised corner fret below the frieze.
            xx=c+sgn*((r-l)*.5-.503)
            for j in range(5):
                yy=79.011-j*.011
                g.box('granite',(xx-sgn*(.105+j*.089),yy,24.451+j*.088),(.245+j*.122,.339,.142))
        for j in range(3):stone_window(trim,c+((r-l)-.887)*(j-1)/3,78.883,25.973,(r-l-.942)/3,.927,'bronze',True)
        architrave(g,c,79.008,26.859,r-l-.756,.621)
    g.box('granite',(0,79.016,27.02),(21.11,.644,.58))
    g.box('base_stone',(0,85.94,27.623),(39.37,13.892,.928))
    g.box('paint',(0,80.962,24.99),(19.944,3.98,.247))
    for i in range(-19,20):g.box('granite',(i*.512,81.03,24.828),(.041,3.873,.075))
    for j in range(8):g.box('granite',(0,79.446+j*.468,24.816),(19.922,.057,.097))
    # Recess, moulded door returns and the wooden threshold.
    panel(g,'granite',-10.23,10.23,82.741,FLOOR,27.21,[(-2.014,2.014,FLOOR,23.716)],.392)
    for sign in [-1,1]:
        for k in range(3):g.box('limestone',(sign*(2.11+.177*k),82.622-.085*k,21.965),(.192,.235,4.395))
        framed(trim,'granite',(sign*6.456,82.54,22.128),(5.77,4.171),.185,.285)
        trim.box('bronze',(sign*5.58,82.269,21.587),(.724,.131,.956))
    for i in range(3):g.box('limestone',(0,82.472-i*.091,23.887+.188*i),(4.287+.38*i,.239,.221))
    for sgn in [-1,1]:
        sash(trim,sgn*.987,82.723,21.269,1.961,2.974,'walnut',1.38,-sgn,3,2,'glass',.134,.115)
    trim.box('cedar',(0,82.738,22.821),(4.047,.282,.194))
    for sign in (-1,1):
        stone_window(trim,sign*.994,82.63,23.25,1.981,.777,'bronze',True)
    # Carved vertical plaque, attached under ridge on the central axis.
    plaque=Mesh()
    plaque.box('granite',(0,0,0),(1.06,.158,2.107))
    framed(plaque,'granite',(0,-.093,0),(.868,1.868),.052,.073)
    for j in range(11):
        for side in [-1,1]:
            plaque.ball('granite',(side*.495,-.027,(j-5)*.182),(.117,.091,.146),8,4)
            if j%2==1:crown_scroll(plaque,side*.489,-.135,(j-5)*.182,.07,side)
    for p in [-1,1]:
        plaque.ball('granite',(0,-.032,p*1.033),(.46,.108,.139),16,5)
    plaque.done('图书馆 · 竖匾',where,(0,77.483,26.721),Q(X,.165))
    label('圖書館','#39392a',(0,77.351,26.706),.511,where,0,True,.02,'simkai.ttf',1.03,.165)
    g.done('南立面 / 三开间门廊',where,edge=.021 if lod<2 else 0)
    trim.done('山花窗棂 · 石雕与铜构件',where,edge=.008 if lod==0 else 0)
    # Two continuous pitches between the perpendicular end ridges, without lateral gables.
    planes=Mesh()
    for sign in [-1,1]:
        run=6.748 if sign>0 and interior else 8.591
        face_slope(planes,(0,85.81+sign*run,27.976),30.47,run,4.517,.0,0,0,pi if sign>0 else 0,.222,lod,False,False,False)
        if sign>0 and interior:continue
        for j in range(-6,7):dougong(planes,v(j*1.648,85.81+sign*7.553,26.894),pi if sign>0 else 0,.947)
    planes.box('granite',(0,85.81,32.657),(30.67,.363,.407))
    planes.box('granite',(0,85.81,32.927),(30.651,.448,.173))
    planes.done('两纵脊间横坡 · 正脊收于交角',where)
def rear(where,lod,interior=False):
    s=Mesh()
    if interior:
        import archive
        archive.rear_shell(s,where)
    else:
        s.block('dampbase',-26.727,26.09,102.66,116.589,16.22,19.89)
        s.block('cement',-26.339,25.925,102.76,116.37,19.89,28.196)
    for sign in (-1,1):
        f=Mesh()
        for i in range(7):
            x=(i-3)*1.778
            for j in [0,1,2]:
                stone_window(f,x,0,20.978+j*2.743,1.098,2.162,'bronze',False)
            f.box('granite',(x+.858,.02,23.821),(.418,.468,8.609))
            stone_window(f,x,.005,18.554,.891,1.094)
        f.box('granite',(0,-.027,19.422),(14.469,.475,.336))
        f.box('granite',(0,-.047,28.073),(14.751,.449,.514))
        s.join(f,v(-.223+sign*26.32,109.637,0),rotz(sign*pi/2))
        g=Mesh()
        for i in range(6):
            x=(i-2.5)*1.735
            for j in range(3):
                stone_window(g,x,0,20.978+j*2.743,1.071,2.114)
            g.box('granite',(x+.876,.02,23.84),(.406,.412,8.531))
        s.join(g,v(sign*20.51,102.52,0))
    for i in range(26):
        x=(i-12.5)*1.943
        for j in range(3):s.box('darkglass',(x,116.451,21.04+j*2.738),(1.064,.23,2.081))
    if interior:
        for sign in (-1,1):
            hip(where,(-.345+sign*17.899,110.648,28.306),21.041,15.112,4.02,4.18,.792,max(lod,1),tip=.542)
        hip(where,(-.345,113.63,28.306),21.,9.148,3.084,2.6,.661,max(lod,1),tip=.427)
    else:hip(where,(-.345,109.619,28.306),56.839,17.17,4.02,4.18,.792,max(lod,1),tip=.542)
    s.done('后翼 / 书库',where)
def middle(where,lod,interior=False):
    h=Mesh();window=Mesh()
    h.block('dampbase',-13.62,13.702,91.412,102.66 if interior else 104.654,17.168,FLOOR-.123)
    h.block('floor',-13.604,13.715,82.93,102.66 if interior else 105.124,FLOOR-.142,FLOOR)
    for sign in (-1,1):
        po=v(sign*13.682,97.791,0)
        q=rotz(sign*pi/2)
        c=Mesh()
        panel(c,'cement',-6.947,6.947,0,FLOOR-.16,32.114,[(-4.51,4.51,FLOOR,28.646)],.461)
        high_window(c,sign,lod,interior)
        for j in range(2):
            b=(j-.5)*11.196
            pilaster(c,b,0,FLOOR-.45,32.094,.486,.488)
        c.box('granite',(0,-.114,29.016),(9.734,.427,.358))
        c.box('granite',(0,-.126,31.42),(13.789,.448,.365))
        for j in range(9):
            c.box('void',((j-4)*1.094,-.074,30.445),(.886,.15,.284))
        c.box('granite',(0,.007,32.175),(13.906,.49,.33))
        h.join(c,po,q)
        h.lathe('granite',(sign*12.116,100.063,32.31),[(.597,-.45),(.536,1.021),(.777,1.188),(.777,1.513),(.562,1.594),(.57,2.114),(.704,2.167),(.724,2.441)],8)
    if interior:
        h.block('wall',-13.41,13.41,90.923,102.66,29.39,29.594)
        h.block('cement',-13.71,13.71,90.922,102.66,29.57,29.984)
        for sg in [-1,1]:h.block('cement',sg*9.23,sg*13.71,91.29,104.416,29.569,32.27)
    else:
        h.box('wall',(0,98.15,29.543),(25.873,14.22,.356))
        h.box('cement',(0,98.52,30.934),(27.283,14.256,2.724))
    if interior:
        for sg in [-1,1]:h.block('granite',sg*9.161,sg*13.941,91.245,104.76,32.268,32.506)
    else:h.box('granite',(0,98.52,32.385),(27.805,14.551,.234))
    h.done('高窗厅 · 两侧转折与飘廊',where)
def build(where=None,lod=1,interior=False):
    where=where or layer('狮子山 / 老图书馆')
    main_front(layer('老图 / 入口与前厅',where),lod,interior)
    tower(layer('老图 / 八角塔楼',where),lod,interior)
    rear(layer('老图 / 书库',where),lod,interior)
    middle(layer('老图 / 高窗厅',where),lod,interior)
    if interior:reading_room(layer('老图 / 阅览厅 · 校史馆',where))
def reading_room(where):
    import archive
    archive.reading_room(where)
def plaza(where,detail=True,interior=False,courts=False):
    ground=Mesh();cl=Mesh();r=random.Random(10)
    if interior:
        for m in ['base_stone','tilefloor']:
            z,t=(15.018,17.784) if m=='base_stone' else (17.779,17.795)
            for a,b,u,w in [(-113,115,61.125,102.64),(-113,115,116.592,126.975),(-113,-26.38,102.64,116.592),(26.06,115,102.64,116.592)]:ground.block(m,a,b,u,w,z,t)
    else:ground.block('base_stone',-113,115,61.125,126.975,15.018,17.784)
    # Alternating stretcher bond, paving inferred from the southeast oblique.
    if interior:pass
    elif detail:
        ground.block('tilefloor',-113,-29,61.125,126.97,17.779,17.795)
        ground.block('tilefloor',29,115,61.125,126.97,17.779,17.795)
        ground.block('tilefloor',-29,29,84,126.97,17.779,17.795)
        for j in range(76):
            for i in range(-43,44):
                x=i*.68+(j%2)*.34;y=61.155+.305*(j+.5)
                if abs(x)>8 and 70.762<y<77.97: continue
                cl.box(r.choice(['step','step',('tint','step',1.08),('tint','step',.898),('tint','step',1.19)]),(x,y,17.772+r.uniform(0,.002)),(.674,.299,.046))
        cl.done('樱顶 / 拼石地坪',where)
    elif not interior:ground.block('tilefloor',-113,115,61.125,126.97,17.778,17.795)
    for sign in (-1,1):
        ground.box('grass',(sign*19.02,74.445,17.849),(21.28,7.39,.211))
        for x in (8.43,29.69):
            ground.box('granite',(sign*x,74.411,17.853),(.193,7.563,.331))
        for y in [70.721,78.098]:ground.box('granite',(sign*19.026,y,17.806),(21.33,.194,.368))
    if courts:
        ground.verts=[(clamp(x,-54.61,57.393),y,z) for x,y,z in ground.verts]
    ground.done('樱顶 / 草地和石边界',where)


def foyer(where,night=False):
    # The rear doors and the wall display are inferred, deliberately passable.
    g=Mesh()
    for sign in [-1,1]:
        g.box('wall',(sign*9.73,86.877,23.485),(.33,8.33,7.776))
        for j in range(4):
            xx=sign*(1.46+j*2.186)
            g.box('cedar',(xx,89.452,21.843),(.124,.32,4.29))
            if j:framed(g,'walnut',(xx-sign*1.094,89.507,22.808),(2.175,2.093),.103,.22)
        g.box('walnut',(sign*5.557,89.426,20.548),(8.265,.268,1.495))
        for j in range(3):
            p=v(sign*3.743,83.812+2.437*j,23.817)
            g.cylinder('bronze',p+Z*.088,p+Z*1.17,.022)
            g.lathe('bronze',p,[(.249,.0),(.284,.029),(.182,.142),(.083,.179),(.064,.291)],24)
            g.ball(('light','ffd59c',4.22),p-Z*.049,(.174,.174,.122),16,8)
        for i in range(4):
            g.box('walnut',(sign*1.95,83.79+1.26*i,19.977),(.104,.071,.425))
        g.box('oak',(sign*1.95,85.74,20.206),(.337,4.19,.119))
        g.box('cedar',(sign*1.95,85.74,20.402),(.091,4.134,.426))
        g.box('walnut',(sign*1.74,85.99,22.436),(.22,.27,5.303))
    g.box('paint',(0,86.896,25.06),(19.4,8.291,.192))
    g.box('oak',(0,89.744,24.561),(19.6,.61,1.154))
    for i in range(-2,3):
        g.box('walnut',(2.98*i,86.9,24.877),(.116,8.33,.193))
    for j in range(7):g.box('cedar',(0,83.74+j*1.07,24.873),(19.43,.112,.207))
    for y in [84.28,86.414,88.551]:
        g.box(('light','ffcd93',3.76),(0,y,24.801),(.801,.577,.046))
        cine.light('门厅 / 乳玻璃','AREA',(0,y,24.69),'ffdaa1',74 if night else 9.3,.88,look=(0,y,19.871))
    for i in range(-6,7):
        x=i*1.78
        g.box('walnut',(x,102.231,22.041),(1.804,.193,4.732))
        g.box('cedar',(x,102.102,22.072),(1.668,.127,4.386))
        framed(g,'bronze',(x,101.986,22.118),(1.451,3.616),.043,.082)
        g.box('walnut',(x,101.783,20.339),(1.77,.626,1.16))
    g.box('bronze',(0,101.786,22.317),(3.723,.09,.907))
    label('武汉大学校史馆','#ead098',(0,101.717,22.342),.476,where)
    g.done('老图 / 门厅木隔扇',where,edge=.009)
    cine.light('门厅 / 高窗回光','AREA',(-4.837,94.601,27.135),'fff1db',94 if night else 128,4.28,look=(1.51,103.,21.069))
    cine.light('门厅 / 门侧天光','AREA',(0,81.472,23.516),'fff1da',25 if night else 16.75,2.613,look=(.381,89.368,20.771))


def high_window(g,sign,lod,interior):
    """CC14 and CC15. A five-by-five light, clipped haunches and three pairs of doors."""
    z=FLOOR+.021;step=1.802
    bars=(0.,2.247,3.894,5.541,7.188,8.835)
    for row in range(5):
        bottom,top=bars[row:row+2]
        h=top-bottom;cz=z+(bottom+top)*.5
        for col in range(5):
            cx=(col-2)*step
            if row==0 and 1<=col<=3:
                for sg in (-1,1):
                    # Open the middle pair for public access. The two outer pairs are glazed and shut.
                    angle=1.375 if col==2 and interior else 0.
                    sash(g,cx+sg*.425,.028,z+1.114,.843,2.216,'bronze',angle,-sg,3,1,'glass',.079,.078)
                    p=v(cx+sg*.846,.028,z)
                    swing=rotz(sg*angle)
                    g.box('buff' if interior else 'granite',p+swing@v(-sg*.424,-.008,.234),(.796,.071,.432),swing)
                    for off in [-1,1]:
                        g.cylinder('brass',p+swing@v(-sg*.724,.108*off,.906),p+swing@v(-sg*.724,.108*off,1.308),.012,9)
                        for hh in (.927,1.286):
                            g.cylinder('brass',p+swing@v(-sg*.724,.029*off,hh),p+swing@v(-sg*.724,.108*off,hh),.011,9)
                continue
            g.box('glass' if lod<=1 or interior else 'darkglass',(cx,.031,cz),(step-.086,.019,h-.075))
            for j in range(1,4):
                g.box('bronze',(cx+(j-2)*(step-.096)/4,.004,cz),(.024,.058,h-.054))
                g.box('bronze',(cx,.004,cz+(j-2)*(h-.077)/4),(step-.086,.058,.022))
            if row==0:
                g.box('granite',(cx,.01,z+.238),(step,.131,.477))
            if row==4 and col in (0,4):
                s=1 if col==4 else -1
                a=v(cx+s*.91,-.152,cz-h*.5);b=v(cx-s*.907,-.152,cz+h*.5);c=v(a.x,a.y,b.z)
                g.extrude('granite',[a,b,c],Y*.422)
                g.beam('granite',a-Y*.019,b-Y*.019,.122,.111)
    for col in range(6):
        cx=(col-2.5)*step
        g.box('granite',(cx,-.064,z+4.396),(.108,.302,8.914))
        g.box('bronze',(cx,.103,z+4.383),(.101,.077,8.853))
        for s in [-1,1]:g.box('bronze',(cx+s*.061,-.097,z+4.376),(.019,.072,8.847))
    for row,b in enumerate(bars[1:]):
        g.box('granite',(0,-.077,z+b),(9.132,.274,.107))
        g.box('bronze',(0,.117,z+b),(9.108,.126,.087))
    # Stone platform under three doors. The uncovered central gap leads onto the steps.
    g.box('step',(0,-1.047,z-.101),(9.066,2.018,.199))
    for s in (-1,1):
        cx=3.371*s
        g.box('base_stone',(cx,-1.126,(Z0+z)*.5), (2.309,1.753,z-Z0-.031))
        g.box('granite',(cx,-2.034,z-.216),(2.32,.167,.287))
        g.box('granite',(cx,-2.036,Z0+.201),(2.32,.161,.402))
        g.box('joint',(cx,-2.018,Z0+.884),(1.033,.052,.886))
        for u in [-1,1]:
            g.box('base_stone',(cx+u*.828,-2.061,Z0+.974),(.646,.151,1.176))
        for q in range(16):
            a=pi*q/16;b=pi*(q+1)/16
            def pt(t,d):return v(cx+.512*d*cos(t),-2.106,Z0+1.062+.302*d*sin(t))
            g.extrude('limestone',[pt(a,1),pt(b,1),pt(b,1.39),pt(a,1.39)],Y*.121)
            g.extrude('joint',[v(cx,-2.055,Z0+1.061),pt(a,1)+Y*.051,pt(b,1)+Y*.051],Y*.047)
        for j in range(-3,4):
            g.box('iron',(cx+j*.137,-2.091,Z0+.826),(.033,.039,.826))
        for xx in [2.206,3.343,4.458]:
            g.box('granite',(s*xx,-1.951,z+.412),(.162,.194,.816))
            g.box('granite',(s*xx,-1.951,z+.838),(.213,.227,.088))
        g.cylinder('bronze',(s*2.207,-1.951,z+.752),(s*4.433,-1.951,z+.752),.041,10)
        g.cylinder('bronze',(s*4.433,-1.951,z+.752),(s*4.433,-.156,z+.752),.041,10)
        for j in range(3):
            g.cylinder('iron',(s*4.433,-1.427+j*.517,z),(s*4.433,-1.427+j*.517,z+.738),.017,8)
    g.block('base_stone',-2.223,2.223,-2.04,0,Z0-.156,z-.184)
    # Eleven treads in the model. The count is an estimate from the current reference views.
    a=-2.043
    dh=(z-Z0)/11
    for i in range(11):
        g.block('step',-2.202,2.202,a-(i+1)*.312,a-i*.312,Z0-.041,z-dh*i)
    for s in (-1,1):
        x=s*2.21
        g.extrude('base_stone',[(x,a,Z0-.056),(x,a,z+.321),(x,a-3.432,Z0+.394),(x,a-3.432,Z0-.056)],X*(s*.285))
        g.beam('granite',(x+s*.137,a,z+.331),(x+s*.137,a-3.432,Z0+.395),.322,.143)
