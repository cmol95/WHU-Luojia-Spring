"""Yingyuan and its climbing section. Three independent pass-through arches.
The 95 counted treads, not the unverified subdivisions, are the documentary anchor."""
from geo import *
from ornament import *
from roofs import *
from functools import lru_cache
TOP=15.675
PARA=16.62
TREAD=.165
RUNS=((3.16,8,.36),(9.137,5,.395),(12.81,11,.332),(18.68,18,.3173333333333333),
      (27.47,14,.286),(33.67,14,.3045714285714286),(41.33,25,.33408))
assert sum(n for y,n,t in RUNS)==95
def grade(y,actual=False):
    n=0
    for origin,count,depth in RUNS:
        f=(y-origin)/depth
        n+=clamp((floor(f)+1) if actual else f+.5,0,count)
    return TREAD*n
def tread_data():
    return [(start+dep*(i+.5),grade(start+dep*(i+.5),True),dep) for start,count,dep in RUNS for i in range(count)]
def stairs(g,y0,n,depth,h0,step,w=4.3,edges=.51,m='step',band='wetstone',wear=False,x=0):
    half=w*.5
    r=random.Random(round(y0*13))
    for i in range(n):
        a=y0+depth*i;z=h0+(i+1)*step
        material=r.choice([m,m,m,('tint',m,.965),('tint',m,.91),('tint',m,1.07)])
        if wear:
            # A rounded weathered arris with chipped sections. The contact surface remains flat.
            count=124
            chips=[(r.random(),r.uniform(.009,.045),r.uniform(.005,.039)) for _ in range(r.randint(1,5))]
            rows=[]
            for j in range(count+1):
                u=j/count;xx=x-half+u*w
                chip=sum(bell(u-c,d)*amount for c,d,amount in chips)
                dy=chip+r.uniform(-.004,.0051);dz=.602*chip+r.uniform(.0,.0053)
                prof=[(depth+.005,-step-.028),(.004,-step-.028),(.002,-.054),(dy,-.019-dz),(dy+.005,-.008-dz),(dy+.013,-.002-dz),(dy+.03,-dz*.33),(.097,.0),(depth+.005,0)]
                rows.append([v(xx,a+y,z+h) for y,h in prof])
            # Deliberately smooth only the worn arris. Keep tread and riser flat.
            g.grid(material,[row[2:8] for row in rows],False,True,True,False)
            if y0==RUNS[-1][0] and i>=16:
                # From below, what reads is the vertical riser, not sky reflection on a tread.
                # A slightly darker dry face with a damp seam where two stones meet.
                g.grid(material,[row[7:]+row[:2] for row in rows],False,False,True,False)
                base=[v(row[1].x,a+.00205,z-step+.026) for row in rows]
                g.grid('riserfoot',[[row[1],lo] for row,lo in zip(rows,base)],False,False,True,False)
                g.grid(('tint','riser',[.955,1.071,.983,.923,1.057][i%5]),[[lo,row[2]] for row,lo in zip(rows,base)],False,False,True,False)
            else:
                g.grid(material,[row[7:]+row[:3] for row in rows],False,False,True,False)
            for j in (0,-1):
                a=g.points(rows[j])
                g.f(material,range(a,a+len(rows[j])) if j==0 else range(a+len(rows[j])-1,a-1,-1))
        else:g.block(material,x-half,x+half,a,a+depth+.004,z-step-.029,z)
    if edges:
        for sign in (-1,1):
            xx=x+sign*(half-.013)
            shape=[(xx,y0-.008,h0-.071),(xx,y0-.008,h0+step*.95),(xx,y0+n*depth,h0+step*n+.027),(xx,y0+n*depth,h0+step*n-.225)]
            g.extrude(band,shape,X*edges*sign)
            g.beam('base_stone',v(xx,y0+.014,h0+.075),v(xx,y0+n*depth,h0+step*n-.018),.026,.029)
def stairway(where,xc,lod=0):
    g=Mesh();pad=Mesh()
    z=0
    for j,(y0,n,dp) in enumerate(RUNS):
        w=5.48 if j<2 else 4.38
        stairs(g,y0,n,dp,z,TREAD,w,.59 if j>=2 else .52,wear=lod==0)
        z+=n*TREAD
        a=y0+n*dp;b=RUNS[j+1][0] if j+1<len(RUNS) else 50.05
        pad.block('wetstone',-3.24 if j<2 else -2.75,3.24 if j<2 else 2.75,a,b+.002,z-.231,z)
        if 2<=j<=5:
            for s in [-1,1]:
                pad.box('iron',(s*2.07,(a+b)*.5,z+.0007),(.57,.49,.005))
                pad.box('base_stone',(s*2.07,(a+b)*.5,z+.005),(.516,.439,.008))
                for k in range(7):
                    pad.box('joint',(s*2.07+.049*(k-3),(a+b)*.5,z+.01),(.014,.313,.004))
        if j<2:
            for s in [-1,1]:
                start=v(s*3.21,y0,z-TREAD*n)
                end=v(s*3.21,a,z)
                pad.extrude('base_stone',[start-Z*.129,end-Z*.092,end+Z*.125,start+Z*.125],X*.21*s)
    # Cross-check from both directions (2012 cc42 and 2016/2024 photos).
    # Only two slim round members. No panel, track, shoe plate across the path or threshold.
    dz=grade(39.77)-10.89
    if xc==0:
        pins=Mesh()
        for x in (-1.24,1.24):
            pins.cylinder('iron',(x,41.14,grade(40)),(x,41.14,13.03+dz),.019,16)
            pins.cylinder('bronze',(x,41.14,grade(40)),(x,41.14,grade(40)+.021),.034,16)
        pins.done('横廊 / 两根圆杆 · 中间敞开',where)
    g.done('百步梯 / 95 级 · '+str(xc),where,(xc,0,0),edge=0 if lod==0 else .008)
    pad.done('平台 · 护边 · 落水口',where,(xc,0,0),edge=.012 if lod==0 else 0)
    c=Mesh()
    c.box('wall',(0,39.77,13.101),(5.58,2.98,.18))
    for s in (-1,1):
        a=39.77+s*1.52
        awning(c,(0,a,13.29),5.43,1.524,.843,0 if s<0 else pi,lod,.237)
    c.box('granite',(0,39.77,14.137),(5.49,.224,.224))
    c.box('bronze',(0,38.25,13.105),(5.55,.09,.14))
    for s in (-1,1):
        c.box('cement',(0,39.77+s*1.32,13.029),(5.46,.15,.086))
    c.done('末段横廊 / 青筒瓦',where,(xc,0,dz))
def doorway(g,x,y,z,w,h,r,hi=True,open_=False):
    m='granite'
    for s in [-1,1]:
        g.box(m,(x+s*(w/2+.101),y-.103,z+(h-.29)*.5),(.226,.224,h-.29))
        g.beam(m,(x+s*(w*.5+.1),y-.094,z+h-.33),(x+s*(w*.5-.245),y-.094,z+h+.022),.235,.232)
        g.extrude(m,[(x+s*w*.5,y,z+h-.367),(x+s*w*.5,y,z+h),(x+s*(w*.5-.367),y,z+h)],Y*.325)
    g.box(m,(x,y-.108,z+h+.064),(w-.39,.222,.238))
    g.box('walnut',(x,y-.243,z+h+(.064 if h>2.24 else -.071)),(.676,.045,.203))
    g.box('base_stone',(x,y-.228,z+.023),(w+.16,.426,.072))
    if hi:grille(g,x,y+.056,z,w,h-.117,open_)
    else:g.box('iron',(x,y+.068,z+h*.5),(w,.073,h))
    if hi:
        g.box('bronze',(x-w*.5-.384,y-.038,z+1.5),(.265,.091,.398))
        g.box('#336275',(x-w*.5-.384,y-.091,z+1.5),(.217,.022,.341))
        for i in range(2):g.box('paper',(x-w*.5-.384,y-.11,z+1.537+i*.061),(.135,.012,.015))
def random_casement(r,rate=.42):
    return [0 if r.random()>rate else r.uniform(.37,1.62) for _ in range(2)]
def passage(where,xc,side,lod=0):
    q=rotz(-side*pi/2)
    p=v(xc+2.738*side,0,0)
    r=random.Random(1807+abs(round(xc))+side)
    g=Mesh();w=Mesh();detail=Mesh()
    def at(a):return -side*a
    def interval(a,b):return sorted((at(a),at(b)))
    # Three storeys visible at different heights along the uphill side.
    door_y=[17.71,26.25,32.52,39.77]
    widths=[1.61,1.84,1.55,2.21]
    panes=[(14.00,[5.18,8.41]),(15.82,[5.18,8.41]),(19.87,[6.32,9.19]),
           (23.07,[8.26,13.75]),(24.67,[8.26,13.75]),(28.52,[10.36,13.75]),(30.41,[10.36,13.75]),
           (32.56,[13.75]),(34.61,[13.75]),(36.54,[13.75])]
    holes=[];windows=[]
    for y,row in panes:
        for k,z in enumerate(row):
            width=1.075 if y<26 else 1.16;h=1.63 if z<13 else 1.715
            x=at(y)
            holes.append((x-width*.5,x+width*.5,z-h*.5,z+h*.5))
            windows.append((x,z,width,h,y<21.67))
    for j,(y,width) in enumerate(zip(door_y,widths)):
        x=at(y);base=grade(y)
        door_h=2.07 if j==3 else 2.58
        holes.append((x-width*.5,x+width*.5,base,base+door_h))
        doorway(detail,x,0,base,width,door_h,r,hi=lod==0,open_=(j in [1,3]))
        if lod==0:
            for off in [-1,1]:
                detail.box('wall',(x+off*1.275,2.36,base+1.438),(.178,4.5,2.894))
            detail.box('floor',(x,3.18,base-.092),(2.63,6.4,.164))
            detail.box('paint',(x,2.33,base+2.932),(2.63,4.68,.183))
            # Low warm ceiling light and notice board through the real portal
            detail.box(('light','fff0d9',1.23),(x,2.42,base+2.783),(.19,.97,.065))
            detail.box('walnut',(x+.982,1.77,base+1.64),(.088,1.28,.71))
            for k in range(4):
                detail.box(r.choice(['paper','#dfcad0','#cadccf']),(x+.922,1.47+k*.205,base+1.63),(.01,.171,.283))
            label(('天字斋','地字斋','玄字斋','黄字斋')[j] if side==1 and xc>0 else
                  ('宇字斋','宙字斋','洪字斋','荒字斋')[j] if side>0 else ('日字斋','月字斋','盈字斋','昃字斋')[j] if xc==0 else ('辰字斋','宿字斋','列字斋','张字斋')[j],
                  '#e7d8a9',p+q@v(x,-.275,base+door_h+(.064 if j<3 else -.071)),.129,where,-side*pi/2)
    # Between exposed grey-brick bays there are full-height granite wall piers.
    bounds=[12.651,16.81,18.64,22.22,25.32,27.46,31.59,33.67,37.91,41.313,50.05]
    for j,(a,b) in enumerate(zip(bounds,bounds[1:])):
        lo,hi=interval(a,b)
        start=grade(a)-.31;top=12.48 if b<21.8 else PARA
        k=j%2==0 and j<9
        mid=clamp(max(grade(b)+.91,grade(a)+2.82),start+.29,top)
        if a<=19 and b>21:top=PARA
        if j==3:k=True
        if b>22:mid=min(top,mid+.35)
        if k:
            panel(g,'dampbase',lo,hi,0,start,mid,holes,.292)
            panel(g,'brick',lo,hi,0,mid,top,holes,.297)
            if b>22 and j<9:
                awning(detail,((lo+hi)*.5,-.606,15.61),hi-lo+.042,.67,.353,lod=lod,pitch=.205)
        else:
            if lod==0:blocks(g,'granite',lo,hi,-.016,start,top,holes,dx=1.78,dz=.653,gap=.005)
            else:panel(g,'granite',lo,hi,0,start,top,holes,.37)
        if b>22:
            g.block('granite',lo,hi,-.046,.374,PARA-.168,PARA)
    for x,z,width,h,inside in windows:
        angle=random_casement(r,.48 if inside else .23)
        redwindow(w,x,0,z,width,h,angle,dressed=True,hi=lod==0,glass='glass' if lod==0 else 'darkglass')
        if lod==0:
            # Curtains sit 15–30 cm behind the glazing, open sashes have a darker interior.
            w.box(r.choice(['void','#262128','#373739']),(x,.765,z),(width+.035,.052,h+.055))
            if r.random()<.66:
                width0=width*r.uniform(.17,.83)
                sign=r.choice((-1,1))
                for k in range(11):
                    w.box(r.choice(['#aaa392','#8c8a79','#a79d93']),(x+sign*((k+.5)*width0/11-width*.5),.37+.035*(k%2),z),(width0/10,.061,h-.068))
            if r.random()<.135:
                w.box('clay',(x,-.116,z-h/2+.068),(.224,.156,.147))
                for u in range(11):
                    a=polar(u*2.399,.066)
                    w.ball(r.choice(['#618137','#82a140','#386439']),v(x,-.109,z-h*.5+.197)+a,(.024,.022,r.uniform(.066,.172)),7,4,basis((a+Z*.081).normalized()))
    if lod==0:
        # Electrical conduit, course breaks and streaked fixtures.
        for a in [13.815]:
            xx=at(a)
            detail.cylinder('base_stone',(xx,-.072,grade(a)+.18),(xx,-.072,15.89 if a>21 else 11.82),.028,9)
            for k in range(5):
                z=grade(a)+.45+k*1.62
                detail.box('iron',(xx,-.073,z),(.078,.115,.023))
        detail.tube('steel',[v(at(y),-.042,h) for y,h in [(26,7.15),(26,11.89),(26.11,12.04),(31.53,12.04)]],.015,8)
    g.done('侧墙 · 清水砖与石材',where,p,q,edge=.006 if lod==0 else 0)
    w.done('朱窗 · 合页与开扇',where,p,q,edge=.003 if lod==0 else 0)
    detail.done('四个入斋口 · 檐口与走廊',where,p,q)
def portal(where,xc=0,lod=0):
    # Central prominent pavilion. The outer wings belong to the adjacent dorms.
    front=12.411;back=21.704
    u=Mesh();wood=Mesh();stone=Mesh();dec=Mesh()
    r=random.Random(507+int(xc))
    zarch=8.78
    for face in [0,1]:
        # Two real arch diaphragms. The rear is viewed in local -Y via a half turn.
        y=front if face==0 else back
        q=rotz(face*pi);po=v(xc,y,0)
        g=Mesh();sashg=Mesh();trim=Mesh()
        rad=2.314 if face else 2.738
        arch(g,0,0,9.671 if face else zarch,rad,12.84,1.12 if face else .637,'granite',True)
        holes=[]
        for sign in [-1,1]:
            x=sign*(1.985 if not face else 1.57);w=.695 if not face else 1.17
            holes.append((x-w/2,x+w/2,13.147,14.936))
            redwindow(sashg,x,0,14.0415,w,1.789,random_casement(r,.61),n=1 if not face else 2,dressed=False,hi=lod==0)
            sashg.box('void',(x,.392,14.04),(w+.029,.06,1.86))
        blocks(g,'granite',-3.308,3.308,-.004,12.84,PARA,holes,dx=1.241,dz=.606,depth=.194)
        for sign in (-1,1):
            a,b=sorted([sign*(rad-.004),sign*3.34])
            g.block('granite',a,b,-.001,.34,grade(front)-.35,12.84)
            if face:
                g.block('base_stone',a,b,.22,1.135,grade(20.31)-.28,9.69)
                g.box('granite',(sign*(rad+.23),-.033,9.55),(.54,.12,.176))
            a,b=sorted([sign*3.28,sign*7.83])
            if not face:
                blocks(g,'granite',a,b,-.264,1.12,PARA,(),dx=1.32,dz=.63,gap=.009)
                g.block('base_stone',a,b,-.322,.026,.714,3.042)
                g.block('dampbase',a,b,-.373,.193,.51,1.78)
                g.box('granite',((a+b)/2,-.309,1.843),(b-a+.056,.285,.139))
                g.box('granite',((a+b)/2,-.214,3.111),(b-a+.08,.38,.173))
                g.box('granite',((a+b)/2,-.24,3.245),(b-a+.09,.412,.099))
                g.box('granite',((a+b)/2,-.245,PARA-.13),(b-a+.13,.536,.268))
                relief(trim,(a+b)/2,-.32,PARA-.62,b-a-.07,.618,1)
                trim.box('granite',(sign*3.37,-.303,(PARA+2.21)*.5),(.168,.213,PARA-2.21))
                if lod==0:
                    trim.box('base_stone',(sign*4.62,-.384,3.352),(1.31,.101,.729))
                    framed(trim,'granite',(sign*4.62,-.447,3.352),(1.44,.84),.088,.106)
                    trim.box('limestone',(sign*4.62,-.462,3.352),(1.27,.024,.686))
            else:
                g.block('granite',a,b,0,.25,11.982,PARA)
        g.done('券拱 · '+('前' if not face else '后'),where,po,q)
        trim.done('回纹与壁柱',where,po,q,edge=.008 if lod==0 else 0)
        sashg.done('券上窄窗',where,po,q)
    for sign in [-1,1]:
        # Four dressing windows arranged vertically in the extension of each pier.
        ga=Mesh();holes=[]
        for z in (4.43,7.50,10.58,13.96):
            xx=sign*8.77
            holes.append((xx-.71,xx+.71,z-.89,z+.89))
            redwindow(wood,xx,front-.297,z,1.42,1.78,random_casement(r,.43),dressed=False,hi=lod==0)
            wood.box('void',(xx,front+.23,z),(1.53,.047,1.88))
        x0,x1=sorted([sign*7.83,sign*11.275])
        blocks(ga,'limestone',x0,x1,front-.26,1.1,PARA,holes,dx=1.72,dz=.67,depth=.21)
        ga.block('granite',x0,x1,front-.324,front+.428,PARA-.211,PARA)
        ga.block('cement',sign*11.021,sign*11.275,front-.19,14.56,1.22,PARA)
        ga.block('cement',sign*7.804,sign*8.006,front+.32,back,1.32,PARA)
        ga.block('floor',sign*2.74,sign*11.275,front,back,TOP-.175,TOP)
        ga.done('翼墙与竖窗带',where,(xc,0,0))
        if lod==0:
            q=rotz(-sign*pi/2);pos=v(xc+sign*2.736,13.332,3.136)
            slab=Mesh();slab.box('limestone',(0,-.028,0),(.759,.077,1.137))
            slab.done('石刻',where,pos,q,edge=.011)
            if sign>0:
                for i,text in enumerate(('中華民國十','九年國立武','漢大學建')):
                    label(text,'ink',pos+q@v(.186-i*.186,-.071,.072 if i==2 else 0),.152,where,-sign*pi/2,True,.00093,'simkai.ttf',1.06)
            elif abs(xc)<1:
                label('六一慘案遺址','ink',pos+q@v(.009,-.07,.0),.126,where,-sign*pi/2,True)
    # Flat lintelled ceiling inside the 9.3 m passage.
    u.block('paint',-2.79,2.79,front+.43,back-.79,12.238,12.536)
    for y in (13.15,15.24,17.18,19.395,21.03):u.box('wall',(0,y,12.18),(5.497,.19,.137))
    light_fixture(dec,0,16.986,12.206,.996)
    if lod==0:
        import cine
        for name,y,z,width,power,c in [('底券',16.74,11.32,6.4,176,'ffefd8'),('后券',24.38,17.92,5.0,311,'e6eeff'),('井口',31.47,18.51,12.1,1090,'edf5ff'),('横廊',39.72,grade(39.77)+2.038,2.5,54,'ffefda')]:
            ob=cine.light(name+' · 散射填光','AREA',(xc,y,z),c,power,(4.58,width),look=(xc,y,0))
            ob.data.specular_factor=.15
            ob.visible_glossy=False
            ob.visible_transmission=False
        cine.light('门灯 · 反射','POINT',(xc,16.98,10.39),'ffddb2',14,.12)
    u.block('floor',-7.85,7.85,front,back,TOP-.23,TOP)
    # Upper pavilion. Three, three, four, three, three panes.
    n=[3,3,4,3,3];coords=[-7.65,-4.672,-1.714,1.714,4.672,7.65]
    for face in range(2):
        p=v(xc,front+.09 if face==0 else back-.09,0);q=rotz(pi*face)
        w=Mesh()
        for j in range(5):
            c=(coords[j]+coords[j+1])*.5;ww=coords[j+1]-coords[j]
            redwindow(w,c,0,17.59,ww-.348,2.025,random_casement(r,.09),n=n[j],hi=False,glass='darkglass')
            w.box('wall',(c,.047,18.976),(ww,.39,.661))
            relief(w,c,-.146,18.984,ww-.09,.462)
        for xx in coords:
            pilaster(w,xx,.0,16.307,19.282,.323,.39,square=False)
        w.box('granite',(0,.01,16.525),(15.79,.45,.171))
        w.box('granite',(0,-.49,18.945),(.872,.224,1.354))
        framed(w,'base_stone',(0,-.625,18.945),(.694,1.176),.071,.076)
        for j in [-1,1]:
            w.ball('granite',(0,-.52,18.945+j*.636),(.428,.167,.122),12,5)
            crown_scroll(w,j*.347,-.665,19.432,.117,j)
        w.done('亭阁 · 十六扇窗',where,p,q)
    for sign in (-1,1):
        u.block('limestone',sign*7.48,sign*7.71,front+.08,back-.06,TOP,19.058)
    u.box('granite',(0,17.052,19.068),(15.975,9.569,.31))
    u.box('base_stone',(0,17.052,19.362),(16.116,9.709,.293))
    u.done('门楼重梁与券顶',where,(xc,0,0))
    wood.done('斋舍开窗',where,(xc,0,0))
    dec.done('吊灯',where,(xc,0,0))
    hip(where,(xc,17.053,20.076),18.86,12.12,4.194,2.96,1.194,lod,tip=.526)
    stairway(where,xc,lod)
    for j in [-1,1]:passage(where,xc,j,lod)

def laundry(g,x,y,z,r):
    # Two sleeves and a loose front panel, modelled as moving cloth folds.
    material=r.choice(['#aaa4ac','#b4c8d2','#eadbc7','#23293d','#e6e4d8','#c58b7e','#8f9ab0','#435570'])
    ln=r.uniform(.54,.79);wd=r.uniform(.37,.55)
    for i in [-1,1]:
        g.beam('steel',(x,y,z+.043),(x+i*wd*.51,y,z-.14),.011)
    phase=r.random()*tau
    for s in [-1,1]:
        rows=[]
        for k in range(7):
            t=k/6;row=[]
            for j in range(12):
                w=j/11
                u=(w-.5)*wd*(1+t*.13)
                yy=y+s*(.017+.052*t+.031*sin(w*6*pi+phase+t*.75))
                row.append(v(x+u,yy,z-.077-ln*t-.04*abs(w-.5)+.014*cos(w*11+t*.9+phase)))
            rows.append(row)
        g.grid(material,rows,flip=s<0)
        g.beam(material,(x+wd*.42*s,y,z-.164),(x+s*wd*.711,y,z-.372),.127,.147)
def dorm_room(where,origin,angle=0):
    """A 3.17×4.50 m furniture bay. Inferred fitted storage, bunk, desk and linen."""
    g=Mesh()
    g.box('oak',(.7,-.65,.77),(1.54,.64,.063))
    for dx in [-.66,.66]:
        for dy in [-.24,.24]:g.box('iron',(.7+dx,-.65+dy,.365),(.041,.041,.735))
    for sign in [-1,1]:
        for x in [-.41,.41]:
            g.cylinder('steel',(-.956+x,-2.67+sign*1.028,.01),(-.956+x,-2.67+sign*1.028,2.1),.022,7)
    for h in [.45,1.82]:
        g.box('walnut',(-.96,-2.67,h),(.89,2.12,.087))
        g.box('#b8bab0',(-.96,-2.67,h+.115),(.863,2.064,.14))
        g.box('#488491',(-.96,-2.98,h+.21),(.871,1.202,.133))
        g.box('paper',(-.96,-1.961,h+.198),(.604,.389,.13))
    g.box('oak',(1.06,-3.18,1.024),(.926,.647,2.046))
    for i in range(2):
        g.box('walnut',(.816+i*.473,-2.86,1.024),(.448,.038,2.012))
        g.box('brass',(.994+i*.092,-2.82,1.01),(.014,.04,.153))
    for j in range(4):g.box(['paper','#467275','#776d5e','#aaa183'][j],(1.237,-.64,.82+j*.038),(.249,.323,.034),.05*j)
    g.done('樱舍 · 一间寝室 / 推演',where,origin,angle,edge=.012)
def wing(where,xc,ym=0,angle=0,lod=1,interior=False,seed=4,back_bays=False,window_dress=None):
    # Openings and courtyards are in local panel coordinates.
    q=rotz(angle);p=v(xc,ym,0)
    g=Mesh();d=Mesh();w=Mesh();terr=Mesh();r=random.Random(seed)
    span=31.74;x0=-span/2;x1=span/2
    front=14.46;holes=[]
    for i in range(10):
        x=x0+span/10*(i+.5)
        for j,zc in enumerate((4.01,7.252,10.439)):
            wid=1.304;h=1.874 if not j else 1.673
            holes.append((x-wid*.5,x+wid*.5,zc-h*.5,zc+h*.5))
            panes=random_casement(r,.42)
            open_bay=interior and j==1 and i in (0,1)
            if open_bay:
                import ying_room
                panes=(1.157,1.394) if i==0 else (1.274,.974)
                ying_room.sashes(w,x,front,zc,wid,h,panes)
            else:redwindow(w,x,front,zc,wid,h,panes,dressed=True,hi=lod<2,glass='glass' if lod==0 or open_bay else 'darkglass')
            if window_dress and lod==0 and not open_bay:
                window_dress(w,x,front,zc,wid,h,xc,i,j)
            elif lod<2 and not open_bay:
                w.box(r.choice(['#242628','#45423e','#29232a']),(x,front+1.13,zc),(wid+.26,.048,h+.25))
                if r.random()<.39:w.box(r.choice(['#cbc0b1','#acc0c3','#949385']),(x+r.uniform(-.32,.36),front+.45,zc),(.653,.074,h+.04))
            if j==0 and r.random()>.58:
                d.box('clay',(x,front-.095,zc-h*.5+.096),(.323,.224,.174))
                for k in range(22):
                    v0=polar(k*2.4,r.uniform(.03,.13),r.uniform(.043,.251))
                    d.ball(r.choice(['#6e9038','#618e41','#477038']),v(x,front-.094,zc-h*.5+.125)+v0,(.029,.017,.082),6,4,basis(v0))
        if i:
            step_mould(d,(x-span/20,front-.055,2.84),.217,8.918,.193,'granite')
    panel(g,'brick',x0,x1,front,2.86,12.73,holes,.37)
    g.block('dampbase',x0,x1,front-.09,front+.53,.47,2.903)
    for z,size in [(1.679,.136),(2.866,.196),(5.624,.136),(8.808,.136),(11.963,.113),(12.125,.175)]:
        d.box('granite',(0,front-.063,z),(span,.27,size))
    for i in range(0,11,2):
        x=x0+span*i*.1
        g.block('wall',x-.083,x+.083,front+.3,19.13,2.24,12.42)
    for j in range(4):g.box('floor',(0,17.735,2.365+j*3.216),(span,6.52,.239))
    if interior:
        wallbase=5.7005
        panel(g,'wall',x0,x1,18.9765,2.3335,12.3145,[(x0+2.446,x0+3.493,wallbase,wallbase+2.241)],.159)
    else:g.box('wall',(0,19.056,7.324),(span,.159,9.981))
    awning(d,(0,13.77,12.307),span+.061,1.98,1.62,0,lod,.23)
    g.box('cement',(0,15.585,13.076),(span,.443,1.692))
    g.box('wetstone',(0,17.64,13.016),(span,4.227,.188))
    # Recessed courts make the parapet at the very top continuous without a false roof slab.
    for j,(a,b) in enumerate([(19.978,22.469),(27.4,32.318),(37.393,39.84)]):
        if j!=0:g.block('wall',-19.106,19.106,a,b,2.7+j*3.08,TOP-.13)
        else:g.block('wall',-19.106,19.106,a,b,2.726,TOP-.13)
        terr.block('wetstone',-19.106,19.106,a,b,TOP-.193,TOP)
        for yy in (a,b):
            terr.box('base_stone',(0,yy,TOP+.306),(38.13,.189,.695))
            terr.box('granite',(0,yy,TOP+.714),(38.198,.26,.141))
        # Each room row retains its own window bays and the gallery floor.
        for i in range(12):
            x=(i-5.5)*3.072
            for k in range(2 if j<2 else 1):
                z=13.959-k*3.224
                if back_bays and j==2:
                    # The capping covers the recessed upper light in the north-facing dorm court.
                    # Red paired sash continues up to the lintel, close to the course under the roof.
                    redwindow(w,x,a-.243,z+.627,1.177,1.975,random_casement(r,.18),n=2,dressed=False,hi=True,glass='darkglass')
                    w.box('lacquer',(x,a-.275,z+1.647),(3.081,.174,.079))
                    w.box('lacquer',(x,a-.267,z+.735),(1.304,.134,.047))
                    w.box('brick',(x+1.536,a-.152,z+.403),(1.91,.207,2.363))
                    w.box('limestone',(x+.949,a-.264,z+1.384),(.459,.067,.294))
                elif lod<=1:
                    redwindow(w,x,a-.273,z,1.467,1.771,random_casement(r,.24),n=2,dressed=False,hi=False,glass='darkglass')
                else:
                    w.box('darkglass',(x,a-.065,z),(1.493,.215,1.791))
                    framed(w,'lacquer',(x,a-.19,z),(1.594,1.885),.096,.083)
                    w.box('lacquer',(x,a-.192,z),(.068,.1,1.812))
            if j==0 and r.random()<.571:laundry(d,x+r.uniform(-.59,.74),16.86,14.945,r)
    for a,b,z in [(22.47,27.41,7.095),(32.317,37.4,9.406)]:
        g.block('wetstone',-19.1,19.1,a,b,z-.22,z)
    for s in (-1,1):
        # A dry corridor accessible from each stepped portal.
        a=s*19.093;b=s*24.268
        terr.block('wetstone',a,b,21.69,48.355,TOP-.162,TOP)
        g.block('cement',a,s*19.299,21.68,41.023,1.956,TOP-.157)
        terr.box('granite',(s*19.096,31.61,TOP+.436),(.225,19.435,.857))
        g.block('cement',s*15.683,s*18.963,14.43,21.712,1.741,TOP-.126)
        g.box('steel',(s*15.325,16.86,14.149),(.047,.046,2.16))
    g.box('steel',(0,16.86,14.954),(30.689,.031,.028))
    # Lower gallery at the rear, rooftop walkable from Y 40 to the open belvedere.
    g.block('cement',-24.265,24.265,40.834,48.33,11.818,TOP-.19)
    terr.block('wetstone',-24.265,24.265,39.812,50.08,TOP-.212,TOP)
    if interior:
        import cell
        cell.bay(layer('二舍 / 过道与寝室',where),p+q@v(x0+span/20,14.46,5.7005),q)
        # Split out a demonstration bay under the western end of the platform.
        c=Mesh()
        c.block('floor',-15.975,15.975,22.47,27.41,7.027,7.094)
        for i in range(11):
            x=x0+span*i*.1
            c.box('paint',(x,24.151,8.546),(.119,3.32,2.9))
            if i<10:c.box('wall',(x+1.107,25.651,8.55),(2.214,.174,2.933))
        c.box('paint',(0,24.923,10.021),(span,4.93,.156))
        c.done('陡坡内庭 / 样板居室',where,p,q)
        for i in [4,5]:dorm_room(where,p+q@v(x0+span*(i+.5)/10,26.456,7.101),angle)
    g.done('斋舍 / 分层体量 '+str(xc),where,p,q)
    terr.done('屋顶平台与天井 '+str(xc),where,p,q,edge=.018 if lod==0 else 0)
    w.done('十轴三排 · 宿舍窗 '+str(xc),where,p,q,edge=.004 if lod==0 else 0)
    d.done('檐下与晾衣 '+str(xc),where,p,q)
def plateau(where,courts=False):
    g=Mesh()
    # Ridge promenade transverse to the three stairs.
    g.block('wetstone',-115,112,50.05,56.34,15.026,TOP)
    for a,b in [(-103,-56.57),(-51.01,-2.778),(2.778,52.091),(57.647,107)]:g.block('cement',a,b,48.19,50.05,14.534,TOP-.027)
    for sign in (-1,1):
        limit=50.92 if sign<0 else 52.689
        upper=limit if courts else 112
        g.block('base_stone',sign*3.476,sign*upper,56.32,61.196,12.364,17.681)
        g.block('grass',sign*5.451,sign*(limit if courts else 110),56.462,60.995,17.666,17.794)
        g.block('granite',sign*3.514,sign*5.502,56.31,61.125,17.626,17.82)
        g.block('granite',sign*5.412,sign*(limit if courts else 111),56.27,56.606,17.596,17.946)
        g.block('wetstone',sign*36,sign*103,48.144,50.234,14.899,TOP)
    stairs(g,56.32,13,4.845/13,TOP,(17.795-TOP)/13,6.918,.5)
    for x in [-54,0,54.94]:
        for s in [-1,1]:
            g.box('granite',(x+s*2.795,49.064,16.086),(.27,1.972,.914))
            g.box('granite',(x+s*2.795,49.064,16.575),(.332,2.017,.142))
    g.done('樱顶平台 / 北短梯',where,edge=.008)
def build(where=None,lod=1,full=True,interior=False,courts=False,window_dress=None):
    where=where or layer('狮子山 / 樱园斋舍')
    for i,xc in enumerate([-53.79,0,54.87]):
        if i!=1 and not full:continue
        portal(layer('樱园 · '+'西中东'[i]+'门楼',where),xc,lod if i==1 else 2)
    for i,xc in enumerate([-79.10,-26.91,27.40,81.60]):
        if i in [0,3] and not full:continue
        wing(layer('樱园 · '+'四三二一'[i]+'舍',where),xc,2.722 if i==0 else 0,-.102 if i==0 else .002 if i==3 else 0,
             lod if i in [1,2] else 2,interior and i==2,15+13*i,courts,window_dress)
    plateau(where,courts)

def end_wall(where,side):
    """Stone end bays beyond the two outside wings, visible at the east/west turn."""
    s=side;g=Mesh();edges=Mesh();windows=Mesh();r=random.Random(3772+7*s)
    front=12.541;a=15.634;b=24.266;mid=(a+b)*.5
    p=v(-79.10,2.722,0) if s<0 else v(81.60,0,0)
    angle=-.102 if s<0 else .002
    x1=s*(b-.259)
    cuts=[]
    for j,z in enumerate([2.292,5.672,8.866,12.187]):
        x=mid*s
        w=1.137
        cuts.append((x-w*.5,x+w*.5,z-.876,z+.876))
        redwindow(windows,x,front-.019,z,w,1.752,(.32 if j==1 else .001,.012),n=2,hi=False,glass='darkglass')
    u,vv=sorted([s*a,s*b])
    blocks(g,'granite',u,vv,front,.088,16.19,cuts,dx=1.22,dz=.615,depth=.294,seed=741)
    panel(g,'base_stone',u,vv,front+.375,-.487,16.12,cuts,.35)
    for sg in [-1,1]:
        for z,sz in [(2.6,.143),(7.355,.116),(15.966,.148),(16.186,.194)]:
            edges.box('limestone',(s*mid+sg*2.479,front-.03,z),(3.712,.216,sz))
    edges.box('granite',(s*mid,front-.012,16.384),(8.743,.497,.249))
    edges.box('limestone',(s*mid,front+.053,16.56),(8.88,.571,.103))
    for j in [0,1]:
        edges.box('granite',(s*mid,front- .011,14.516+j*.142),(1.547,.244,.134))
    edges.box('base_stone',(s*mid,front-.012,14.107),(1.251,.166,.674))
    for xx in [-1,1]:
        edges.box('granite',(s*mid+xx*.408,front-.199,14.146),(.219,.206,.441))
    for j,y in enumerate([16.543,19.637,23.297,26.571,30.152,33.484,36.879,40.23,43.788,46.55]):
        h=3 if j<3 else 2 if j<6 else 1
        for i in range(h):
            z=13.574-i*3.379
            m=Mesh()
            redwindow(m,0,-.017,z,.996,1.52,(.464 if r.random()<.275 else .016,0),n=2,hi=False,glass='darkglass')
            windows.join(m,v(x1+s*.297,y,0),rotz(s*pi/2))
    faces=Mesh()
    for t,u in [(front,21.698),(21.698,32.323),(32.323,43.067),(43.067,48.31)]:
        depth=max(.651,(t-12.4)*.267)
        faces.box('cement',(s*(b-.186),(t+u)*.5,(depth+TOP)*.5),(.364,u-t,TOP-depth))
        faces.box('granite',(s*(b-.109),(t+u)*.5,TOP+.252),(.249,u-t,.716))
        faces.box('limestone',(s*(b-.118),(t+u)*.5,TOP+.731),(.384,u-t,.147))
        faces.box('base_stone',(s*(b-.342),(t+u)*.5,depth+.026),(.813,u-t,.601))
    g.join(faces)
    g.block('wetstone',s*a,s*b,front,21.909,TOP-.214,TOP)
    g.block('base_stone',s*(a-.038),s*(a+.227),front,21.924,.179,TOP+.329)
    edges.box('granite',(s*(a+.042),17.295,TOP+.592),(.376,9.473,.182))
    g.done('斋舍 / '+('东' if s>0 else '西')+'端封墙',where,p,angle)
    edges.done('斋舍 / 花岗石压顶',where,p,angle)
    windows.done('斋舍 / 端墙窄窗',where,p,angle)
def line_dry(where):
    # A few damp laundry and bedding bays also mark the height of the recessed front terrace.
    for k,(xc,y0,a) in enumerate([(-79.10,2.722,-.102),(-26.91,0,0),(27.4,0,0),(81.6,0,.002)]):
        g=Mesh();r=random.Random(k*82+3)
        for j in range(7):
            x=-15.292+j*5.087
            g.cylinder('steel',(x,16.12,13.1),(x,16.12,15.037),.026,6)
            g.cylinder('oldred',(x,16.14,13.1),(x,16.14,14.983),.023,6)
            g.box('base_stone',(x,16.133,13.23),(.371,.381,.264))
            if j<6:g.cylinder('steel',(x,16.124,14.976),(x+5.086,16.124,14.976),.017,5)
        for i in range(25):
            if r.random()<(.604 if k in (0,3) else .424):continue
            x=i*1.201-14.366
            if i%3:
                laundry(g,x,16.121,14.969,r)
                continue
            color=r.choice(['#e1dacb','#cadcdd','#e4e2da','#b3c2ce','#e9bbb1','#e7bab4','#873f48','#e7dbbc','#7b8dae'])
            length=r.uniform(.825,1.403);wd=r.uniform(.8,1.154)
            for side in [-1,1]:
                rows=[]
                for t in np.linspace(0,1,8):
                    row=[]
                    for u in np.linspace(0,1,15):
                        x0=(u-.5)*wd
                        row.append(v(x+x0,16.121+side*(.026+t*.088)+sin(27*u+t)*.067*t,15.001-t*length*(1 if side<0 else .741)+sin(u*3.205)*t*.048))
                    rows.append(row)
                g.grid(color,rows,flip=side>0)
            g.box(color,(x,16.121,14.996),(wd,.057,.035))
            for sign in [-1,1]:g.box('oak',(x+sign*.336,16.121,15.019),(.022,.049,.093))
        g.done('斋舍 / 晾晒平台',where,(xc,y0,0),a)
