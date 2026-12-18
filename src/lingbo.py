"""Lingbo Gate. Relief, wrought iron and brickwork reconstructed from WHU's front view (2023).
Coordinates in elevation are right-positive from outside, normal toward the viewer."""
from geo import *
import mats,ornament
import dock
import school_mark
def ironwork(width=3.54,open_side=True,detail=2):
    g=Mesh();f=width/2;mat=('262624',.334,.68)
    def top(x):return 1.935+.405*(1.-smooth(abs(x)/f))
    def rail(a,b,r=.0141):g.cylinder(mat,a,b,r,9)
    def path(xs,offset=0):
        return [v(x,0,top(x)+offset) for x in xs]
    for i in (-1,1):
        xx=np.linspace(i*.045,(f-.023)*i,46)
        for z,rad in [(0,.0283),(-.179,.021)]:
            g.tube(mat,path(xx,z),rad,11)
        for z in (.056,.39):
            g.box(mat,(i*f*.5,0,z),(f-.05,.061,.052))
        for xc in (.04,f-.041):
            h=top(xc)
            g.box(mat,(xc*i,0,(h+.033)*.5),(.054,.088,h-.023))
        for u in np.linspace(.144,f-.176,12):
            h=top(u);x=u*i
            half=.446*sqrt(max(0,1.-(u/1.373)**2))
            if half<.022:rail(v(x,0,.056),v(x,0,h-.186),.0132)
            else:
                rail(v(x,0,.056),v(x,0,1.032-half),.0132)
                rail(v(x,0,1.032+half),v(x,0,h-.186),.0132)
            rail(v(x,0,h+.019),v(x,0,h+.063),.0112)
            g.ball(mat,v(x,0,h+.064),(.025,.019,.031),7,5)
            g.cylinder(mat,v(x,0,h+.073),v(x,0,h+.136),.0239,6,.001)
            g.ring(mat,v(x,0,h-.085),Y,.06,.0078,17,5)
            for t in (.134,.294):
                g.ring(mat,v(x+.027,0,t),Y,.039,.0074,15,5)
                g.ring(mat,v(x-.027,0,t),Y,.039,.0074,15,5)
        for u in (.135,f-.136):
            g.box(mat,(i*u,-.024,1.04),(.018,.029,1.839))
        for a,b in ((.485,.065),(1.586,-.066)):
            g.tube(mat,[v(xx*i,-.027,a+b*sin(pi*xx/f)) for xx in np.linspace(.046,f-.036,39)],.016,8)
    # Interlocking volutes, one oval and mirrored central diamond
    for sx in (-1,1):
        for t0 in (.259,.544,.838,1.102,1.218):
            for sign in (1,-1):
                points=[]
                for t in np.linspace(0.,1.,28):
                    a=t*7.6
                    points.append(v(sx*(t0+.147*(1-.753*t)*cos(a)),-.056,1.033+sign*.172*(1-.53*t)*sin(a)))
                g.tube(mat,points,.0107,6)
        for i in range(5):
            p=v(sx*(.168+i*.244),-.019,.578)
            g.tube(mat,[p+v(.107*cos(t),0,.169*sin(t)) for t in np.linspace(0,tau,23)],.0113,6)
        for pair in (-1,1):
            for j in range(8):
                u=(j+.5)*.162+.037
                z0=1.029+pair*.363*sqrt(max(.0,1-(u/1.384)**2))
                g.tube(mat,[v(sx*(u+.093*(1-.783*t)*cos(7.89*t)),-.067,z0+.072*pair*(1-.681*t)*sin(7.89*t)) for t in np.linspace(0,1,17)],.0088,6)
            g.tube(mat,[v(sx*(.686+.377*cos(t)),-.074,1.02+pair*.195*sin(2*t)) for t in np.linspace(0,tau,55)],.014,7)
        for u in [.086,1.677]:
            for tt in np.arange(.464,1.781,.131):
                g.tube(mat,[v(sx*(u+.038*cos(t)),-.053,tt+.059*sin(t)) for t in np.linspace(0,tau,13)],.009,6)
    for i in (0,.048):
        for s0 in (-1,1):
            g.tube(mat,[v(s0*(1.373-i)*cos(t),-.066,1.032+(.446-i)*sin(t)) for t in np.linspace(-1.542,1.542,54)],.0135,7)
    # The two leaves have a real seam. Each receives its own black hinge straps.
    for s0 in (-1,1):
        for z in (.463,1.734):
            g.box(mat,(s0*1.828,.037,z),(.261,.068,.048))
            g.cylinder(mat,(1.819*s0,.06,z-.077),(1.819*s0,.06,z+.077),.042,12)
    return g
def gate(where,level=3.025):
    lib=asset('湖滨 / 凌波门模型')
    s=1.771
    g=Mesh();course=Mesh();face=Mesh()
    brick=mats.aged('湖滨 / 淡赭条砖','b88566',.72,.0016,.01)
    tile=mats.aged('湖滨 / 浅灰花岗岩','d8d6d0',.55,.00087,.026)
    rng=random.Random(7336)
    blocks=[mats.aged('陶条砖 / '+str(i),col,.617,.00112,.016) for i,col in enumerate(['bd9075','b9896a','d5a486','b88369','d09c78'])]
    def grout(center,w,h,z,y,depth=.018):
        num=round(w/.059)
        for ix in range(num):
            course.box(rng.choice(blocks),(center-w/2+(ix+.5)*w/num,y-.014-rng.uniform(0,.003),z+h/2),(w/num-.009,depth+.016,h-.013))
    for sign,width,height in [(-1,1.62,5.032),(1,1.159,4.277)]:
        x=sign*(s+width/2);h=height
        g.box('joint',(x,.679,(h-.517)*.5+.005),(width-.023,1.239,h-.523))
        for z,wid,y1,dep,hei in [(.0,width+.311,-.126,1.557,.233),(.233,width+.192,-.057,1.43,.085),(.319,width-.015,.018,1.261,.532),(.851,width+.024,-.008,1.306,.196)]:
            g.box(brick,(x,y1+.5*dep,z+hei/2),(wid,dep,hei))
            if hei>.37:
                for course0 in range(7):
                    n=7 if sign<0 else 5
                    w0=(wid-.14)/n
                    for j in range(n):
                        course.box(rng.choice(blocks),(x+(j-(n-1)*.5)*w0,y1-.014,z+hei*(course0+.5)/7),(w0-.007,.041,hei/7-.009))
            elif hei>.19:grout(x,wid,hei,z,y1-.0054)
        h0=1.052;h1=h-.738
        slabs=6 if sign<0 else 5
        for i in range(slabs):
            a=mix(h0,h1,i/slabs);b=mix(h0,h1,(i+1)/slabs)
            face.box(tile,(x-sign*.147,.633,(a+b)/2),(width-.262,1.383,b-a-.014))
        for y0 in (.694,.12,1.18):
            for z in np.arange(h0+.131,h1,.26):
                g.box(brick,(x+sign*(width/2-.135),y0,z),(.286,.533,.247))
        for row in range(11):
            a=mix(h0,h1,row/11);b=mix(h0,h1,(row+1)/11)
            grout(x+sign*(width/2-.139),.286,b-a,a,-.137,.034)
            g.box(brick,(x+sign*(width/2-.139),-.02,(a+b)*.5),(.276,.207,b-a-.012))
        for ix in range(3):
            a=mix(h1,h,ix/3);b=mix(h1,h,(ix+1)/3)
            retreat=.155 if ix else 0.
            grout(x+sign*retreat*.5,width-retreat,b-a,a,-.036+retreat*.786,.051)
            g.box(brick,(x+sign*retreat*.5,.655+retreat*.396,(a+b)*.5),(width-retreat,1.322-retreat*.802,b-a-.014))
        g.box('base_stone',(x+sign*.0775,.716,h+.006),(width-.15,1.21,.018))
        # 2024 widening. The left lintel spans a lane to its island.
        # Its depth and the service room behind the right wicket are inferred.
        length=2.143 if sign>0 else 3.156
        ext=sign*(s+width+length/2)
        g.box('joint',(ext,.519,2.869),(length,.892,.623))
        for m0 in (0,1):grout(ext,length,.298,2.561+.308*m0,.048,.074)
        if sign>0:
            for z in (2.045,2.217):g.box(brick,(ext,.707,z),(2.117,.541,.159))
            g.box('joint',(ext,.591,2.388),(2.097,.385,.273))
            g.box(brick,(ext+sign*.899,.32,1.26),(.333,.664,2.526))
            for ix in range(13):
                x0=ext-.926+ix*.148
                g.box('iron',(x0,.437,.98),(.022,.039,1.904))
                g.ring('iron',(x0,.412,1.779),Y,.065,.0091,12,6)
                g.ring('iron',(x0,.412,.159),Y,.061,.0081,12,6)
            for ht in (.259,1.664,1.886):g.box('iron',(ext,.437,ht),(1.879,.055,.036))
            for rad in (.291,.206):g.ring('iron',(ext,.39,1.039),Y,rad,.016,38,8)
            for ix in range(9):
                g.ring('iron',(ext+.194*cos(tau*ix/9),.381,1.039+.194*sin(tau*ix/9)),Y,.082,.012,15,7)
            wingx=ext+6.058
        else:
            outer=ext-length/2
            g.box(brick,(outer,.698,1.306),(.298,.689,2.604))
            for i in range(10):grout(outer,.298,.259,.259*i,.345,.021)
            g.box('iron',(ext,.492,2.583),(length,.754,.127))
            g.box('paint',(ext,.087,2.556),(length*.538,.07,.085))
            wingx=-15.541
        for z in (.36,.58,1.916):g.box('iron',(wingx,.517,z),(10.51,.063,.048))
        g.box('base_stone',(wingx,.481,-.094),(10.45,.347,.812))
        for ix in range(70):
            tx=wingx+(ix-34.5)*.147
            g.box('iron',(tx,.511,1.166),(.026,.054,1.76))
        if sign==-1:
            school_mark.crest(lib,v(x+.123,-.073,3.347))
            school_mark.gate_name(lib,x)
        else:
            a=v(x-.147,-.085,2.284)
            for i,(col,rx,rz) in enumerate([('#20463f',.358,.645),('paint',.344,.632),('#30594f',.318,.6),('paint',.293,.559),('#224842',.279,.536)]):
                rx*=.904;rz*=.947;wy=.079;dy=.083
                pts=[v(x,-.0055*i,z)+a for x,z in ((-rx,-rz+dy),(-rx,rz-dy),(-rx+wy,rz),(rx-wy,rz),(rx,rz-dy),(rx,-rz+dy),(rx-wy,-rz),(-rx+wy,-rz))]
                g.extrude(col,pts,-Y*.0049)
            ornament.label('凌波门','paint',a-Y*.04,.281,lib,vertical=True,extrude=.005,fname='simkai.ttf',spacing=1.031)
    iron=ironwork()
    for side in [-1,1]:
        part=Mesh()
        for faceids,idx,sm in zip(iron.faces,iron.indices,iron.smooths):
            pts=[iron.verts[ii] for ii in faceids]
            if sum(pt[0]for pt in pts)*side<=0:continue
            part.face(('262624',.335,.68),[v(pt[0]*.91,pt[1],pt[2]) for pt in pts],sm)
        part.done('对开镂铁 / 卷草纹'+('左' if side<0 else '右'),lib,(0,.045,.035))
    g.done('门墩与两翼',lib,edge=.0077)
    course.done('细竖纹砖',lib,edge=.0016)
    face.done('浅石分缝',lib,edge=.0041)
    g=Mesh();g.box('granite',(.872,.691,-.073),(8.377,3.772,.18))
    g.box('riser',(.887,.697,-.182),(8.591,4.052,.096))
    g.box(('9caba6',.531),(2.715,3.44,1.461),(2.212,3.861,2.923))
    g.box('darkglass',(2.755,1.501,1.84),(1.947,.04,1.473))
    for j in range(5):
        g.box('iron',(1.781+j*.488,1.461,1.849),(.045,.053,1.497))
    g.box('iron',(2.618,3.316,3.052),(2.725,4.147,.146))
    g.box('steel',(2.618,3.316,3.127),(2.764,4.162,.055))
    g.box('darkglass',(1.593,3.161,1.84),(.04,2.926,1.51))
    for i in range(8):g.box('iron',(1.562,1.698+i*.412,1.842),(.038,.033,1.566))
    for z in (1.,1.066,2.604,2.712):g.box('iron',(1.56,3.44,z),(.066,3.843,.047))
    # Behind the ironwork, a light gate canopy and a set of offset pedestrian readers.
    for x in (-1.407,1.407):
        for y in (2.853,5.386):
            g.box('iron',(x,y,1.531),(.086,.086,3.074))
            g.box('steel',(x,y,.387),(.123,.123,.756))
    g.box('iron',(0,4.16,3.089),(2.963,2.968,.081))
    g.box('steel',(0,4.16,3.145),(2.994,3.006,.038))
    for y in (2.91,5.292):
        g.box(('light','daeae3',.288),(0,y,3.035),(.859,.032,.015))
    for x in (-1.211,0,1.211):
        g.box('steel',(x,3.741,.501),(.182,1.187,.996))
        g.box('iron',(x,3.741,1.017),(.184,1.187,.062))
        g.box('iron',(x,3.279,1.2),(.037,.061,.311))
        g.box('iron',(x,3.261,1.396),(.156,.077,.233),Q(X,-.117))
        g.box(('light','668782',.672),(x,3.221,1.391),(.135,.008,.194),Q(X,-.117))
    g.box('#3d6588',(-1.15,1.649,1.507),(.683,.046,.469))
    for i in range(6):g.box('paint',(-1.16,1.624,1.643-i*.055),(.485 if not i else .507,.003,.011))
    g.done('门房 / 台基',lib,edge=.0127)
    return put(lib,'凌波门 / 朝东湖',where,dock.world(-69.611,-56.,level),dock.A+pi+.087)
