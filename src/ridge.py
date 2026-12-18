"""Two volumes on the western ridge. The eastern club has a tall gabled hall above the old refectory."""
from geo import *
import roofs,ornament
from ornament import redwindow,framed,blocks,panel,sash
from campus import wg
def build(where,lod=2):
    import faculties
    faculties.surfaces()
    for j,name in enumerate(['老学生俱乐部','老樱园食堂']):
        e=wg.places[name];w,d,angle=e['oriented_box'];x,y=e['center']
        k=rotz(radians(angle));p=v(x,y,12.447 if j==0 else 11.08)
        sub=asset(name+' / 主体' if not j else '扩建段 / 示意外廓')
        main(sub,w,d,not j,lod)
        put(sub,name,where,p,k)
def main(where,w,d,front,lod):
    g=Mesh();roof=Mesh();lite=Mesh()
    b=d*.5;A=w*.5
    a=A-(4.853 if front else .532)
    z=5.039 if front else 4.439
    h=z+2.389 if front else z+1.16
    retreat=2.138 if front else 0.
    x=(a-A)*.5;W=a+A
    g.block('base_stone',-A,a,-b,b,-6.318,-.016)
    g.box('tilefloor',(x,0,z-.141),(W,d,.282))
    g.box('wetstone',(x,0,.005),(W+.312,d+.607,.149))
    r=random.Random(16191+int(front))
    for side in (-1,1):
        low=Mesh();high=Mesh();windows=Mesh();cuts=[];clerestory=[]
        count=13
        for i in range(count):
            xo=(i-6)*(W-.75)/count;bw=(W-.75)/count
            for j,(level,width,ht) in enumerate([(2.766,bw*.659,2.111),(z+1.694,bw*.698,1.158)]):
                if j and not front:continue
                if not j and i in (1,6,11):
                    level,ht=1.8,3.428
                    for s in [-1,1]:
                        sash(windows,xo+width*.25*s,.04,level,width*.5,ht,'oldred',0,-s,5,2,'darkglass')
                else:redwindow(windows,xo,.016,level,width,ht,(0,.174 if i in (3,9) else 0),hi=False,glass='darkglass')
                (cuts if j==0 else clerestory).append((xo-width*.5,xo+width*.5,level-ht*.5,level+ht*.5))
            if i>0:
                low.box('limestone',(xo-bw*.5,-.118,z*.47),(.237,.278,z*.982))
                low.box('granite',(xo-bw*.5,-.119,z-.211),(.433,.534,.214))
        panel(low,'brick',-W*.5,W*.5,0,-.246,z+.112,cuts,.351)
        if front:panel(high,'sandlime',-W*.5,W*.5,0,z-.285,h+.384,clerestory,.326)
        for z0 in [.619,z-.603]:
            panel(low,'granite',-W*.5,W*.5,-.101,z0,z0+.193,cuts,.143)
        q=rotz(pi if side==1 else 0)
        g.join(low,v(x,b*side,0),q)
        if front:
            high.verts=[v(u*(W-retreat)/W,t,r0) for u,t,r0 in high.verts]
            g.join(high,v(x-retreat*.5,(b-2.522)*side,0),q)
        for i,pt in enumerate(windows.verts):
            X0,y0,z0=pt
            if z0>z+.35:windows.verts[i]=v(X0*(W-retreat)/W-side*(-retreat*.5),y0+2.522,z0)
        lite.join(windows,v(x,b*side,0),q)
        if front:
            roofs.face_slope(roof,v(x,side*(b+1.338),z+.217),W+2.236,4.169,1.071,1,.859,.918,pi if side==1 else 0,.215,lod,True,False,True)
            roofs.face_slope(roof,v(x-retreat*.5,side*(b-1.387),h),W+2.418-retreat,b-1.387,3.163,1,.62,.692,pi if side==1 else 0,.211,lod,True,False,True)
    for sgn in [-1,1]:
        east=sgn>0;end=a if east else -A
        q=rotz(pi*.5*sgn)
        m=Mesh();wm=Mesh()
        panel(m,'brick',-b,b,0,.051,z+.264,[],.4)
        for s in [-1,1]:
            redwindow(wm,s*6.752,-.139,2.46,1.61,2.32,hi=False,glass='darkglass')
        if front:
            g.join(m,v(end,0,0),q);lite.join(wm,v(end,0,0),q)
            m=Mesh();wm=Mesh()
            end-=retreat if east else 0
            panel(m,'granite',-b+2.525,b-2.525,0,z-.115,h+.247,[(-1.013,1.013,z,z+2.252)],.345)
            m.extrude('limestone',[(-b+2.525,0,h+.147),(0,0,h+3.181),(b-2.525,0,h+.147)],Y*.235)
            for s in [-1,1]:
                sash(wm,s*.505,-.023,z+1.116,.986,2.207,'oldred',0,-s,2,1,'oldred')
                m.box('walnut',(s*1.082,-.056,z+1.153),(.141,.228,2.355))
                m.box('granite',(s*1.827,-.16,z+1.802),(.343,.14,.597))
                m.box('limestone',(s*3.637,-.022,z+2.876),(5.535,.192,.11))
                for k0 in range(3):
                    ornament.crown_scroll(m,s*(.153+.252*k0),-.116,h+2.463-.376*k0,.237,s)
            roofs.awning(m,(0,-.921,z+2.623),3.021,.959,.485,0,lod)
            m.box('cedar',(0,-.091,z+2.263),(2.339,.247,.128))
            for s in [-1,1]:
                m.box('granite',(s*2.191,-.198,z+1.538),(.571,.17,.648))
                m.box('oldred',(s*.514,-.137,z+1.656),(.982,.071,1.114))
                m.ring('walnut',(s*.514,-.204,z+1.661),Y,.384,.033,16)
                for j in range(-3,4):
                    m.box('cedar',(s*.514+j*.091,-.221,z+1.66),(.018,.029,.783))
                for j in [-1,1]:m.beam('walnut',(s*.514-.455,-.115,z+.287+j*.246),(s*.514+.455,-.115,z+.287-j*.246),.051)
                for j in (1,2,3):
                    m.box('walnut',(s*1.281,-.728+.19*j,z+2.281+j*.076),(.154,.55+j*.075,.118))
            for t in [-1,1]:
                roofs.face_slope(m,(t*(b*.5+.856),-3.814,z-.091),b-.676,3.934,1.161,1,.669,1.293,0,.221,lod,True,False,False)
        g.join(m,(end,0,0),q);lite.join(wm,(end,0,0),q)
    if front:
        roofs.crown(roof,(x-retreat*.5,0,h+3.135),W+1.761-retreat,scale=1.224)
        for yy in [-1,1]:
            for layer_no in [0,1]:
                x0=a-retreat-.193-layer_no*2.176
                cap=[]
                for j in range(26):
                    f=j/25
                    cap.append(v(x0,yy*f*9.744,h+3.544+layer_no*.72-3.526*(1-(1-f)**1.437)+.87*f**7))
                roof.grid('granite',[cap,[p-Z*.231 for p in cap]])
                roof.grid('base_stone',[cap,[p-X*.279 for p in cap]])
                roof.tube('limestone',cap,.155,8)
        # Two stepped upstands behind the lower gable, including the small return at each end.
        for j in range(2):
            xt=a-retreat-4.17-j*4.93
            arow=[]
            for s in (-1,1):
                cap=[]
                for f in np.linspace(0,1,33):
                    y=s*f*9.653
                    zz=h+4.483-j*.227-3.295*(1-(1-f)**1.543)+.54*f**8
                    cap.append(v(xt,y,zz))
                for u0,u1,m in [(0,-1.38,'granite'),(-.218,-1.169,'base_stone'),(-.301,-1.077,'granite')]:
                    off=(X*(.05-.192*u0))
                    roof.grid(m,[[p+off+Z*u0 for p in cap],[p+off+Z*u1 for p in cap]])
                roof.grid('granite',[cap,[p-X*.35 for p in cap]])
                for z0,t in [(.0,.137),(-.237,.062),(-1.193,.07),(-1.376,.093)]:
                    roof.tube('limestone',[p+X*.163+Z*z0 for p in cap],t,9)
                roof.box('granite',cap[-1]-X*.111-Z*.428,(.51,.613,1.634))
                roof.box('base_stone',cap[-1]-X*.111+Z*.332,(.63,.739,.112))
                for i in range(2):
                    roof.ring('granite',cap[-1]+X*.142+Y*(s*.15-.326*s*i)+Z*.419,X,.142,.094,13)
            roof.box('granite',(xt,0,h+4.465-j*.227),(.466,.438,.78))
        # East stairs meeting the upper club. Roof pitch, stage and former serving bays are inferred.
        a-=retreat
        deck=15.675-12.447
        g.block('granite',a-.014,a+3.818,-1.739,1.739,z-.276,z)
        for i in range(13):
            zz=z-(i+1)*(z-deck)/13
            g.box('step',(a+3.995+.355*i,0,zz-.133),(.358,2.908,.266))
        for s in [-1,1]:
            y=s*1.39
            for i in range(7):
                x0=a+i*.539
                for j in [-1,1]:g.beam('iron',(x0,y,z+.496+j*.419),(x0+.539,y,z+.496-j*.419),.028)
            g.beam('base_stone',(a+3.827,y,z-.266),(a+8.452,y,deck-.291),.284,.451)
            for t in [0.,3.817,6.127,8.448]:
                p=v(a+t,y,z-(z-deck)*max(0,t-3.817)/4.631)
                g.box('granite',p+Z*.513,(.164,.164,1.05))
                g.box('limestone',p+Z*1.073,(.213,.216,.093))
            for zz in (0,.583,.923):
                g.cylinder('unpainted',(a,y,z+zz),(a+3.817,y,z+zz),.024,7)
                g.cylinder('unpainted',(a+3.817,y,z+zz),(a+8.448,y,deck+zz),.024,7)
            for j in range(7):
                p=v(a+3.821+j*.661,y,z-(z-deck)*j/7)
                d=v(.661,0,-(z-deck)/7)
                for direction in [-1,1]:g.beam('iron',p+Z*(.46+.407*direction),p+d+Z*(.46-.407*direction),.031)
        g.block('wetstone',a+8.454,a+10.831,-5.64,5.64,deck-.463,deck-.002)
        # Low parapet on the SE deck; keep the fan of the stair entrance unobstructed.
        g.block('brick',a+3.452,a+8.61,-2.041,2.041,deck-1.436,deck-.05)
        g.block('wetstone',a+3.452,a+8.61,-2.171,2.172,deck-.059,deck-.001)
    else:
        roofs.hip(where,(x,0,z+.079),W+1.633,d+2.134,4.483,5.271,.957,lod)
    g.done('饭厅 / 石柱与上下两层',where)
    roof.done('俱乐部 / 叠檐与山墙起翘',where)
    lite.done('饭厅 / 朱格扇',where)
