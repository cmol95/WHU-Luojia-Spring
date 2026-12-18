"""Terraces at the bends, plane trees against the western straight.
First riser traced from the four OpenStreetMap members of the sports ground."""
from hallstone import *
from rubble import wall
from terracing import floor,mat,YP,Z0,Z1,Y1,Y2,X0
import geoscene as site
LINE=('777873',.548,.146)
def xy(id):
    return [local(*xy,ORG.z) for xy in site.wg.objects['w'+str(id)]['xy']]
def profiles():
    # Abrupt offsets at the base of the historic flight are kept; the long
    # curves are interpolated through the digitised control points on the map.
    se=xy(1445859799)
    sw=xy(1445859797)
    ne=xy(1445854281)
    nw=xy(1445854289)
    return [(1,[v(X0+21.905,YP-.968)]+sw[12:0:-1],.681),
            (-1,[v(X0-21.905,YP-.968)]+se[27:40],.753),
            (1,ne[1:17],.681),(-1,nw[11:0:-1]+[v(62.113,-168.335)],.683)]
def bent(g,r,sg,path,depth,lod,base):
    pts=curve(path,3)
    normals=[]
    for j,p in enumerate(pts):
        u=(pts[min(len(pts)-1,j+1)]-pts[max(0,j-1)]).normalized()
        normals.append(sg*Z.cross(u))
    n=len(pts)
    def row(d,h):return [a+b*d+Z*h for a,b in zip(pts,normals)]
    def sheet(m,d0,h0,d1,h1):
        g.grid(m,[row(d0,h0),row(d1,h1)],sm=False,flip=sg<0)
    seats=5
    dh=1.835/seats
    for i in range(seats):
        high=(i+1)*dh
        x=i*depth;y=x+depth
        sheet(wash(3),x,high-dh-.061,x,high-.072)
        sheet('base_stone',x-.047,high-.078,x-.044,high-.016)
        sheet(wash(6),x-.044,high-.016,x-.027,high)
        sheet(mat(i),x-.027,high,y+.004,high)
        sheet(wash(5),x+.085,high+.001,x+.117,high+.001)
        for j in range(0,n,1):
            u=pts[j]+Z*(high+.002);t=normals[j]
            g.beam(('887568',.617),u+t*x,u+t*y,.008,.004)
        for end in [0,n-1]:
            p=pts[end];t=normals[end]
            g.face(wash(3),[p+t*x-Z*.013,p+t*y-Z*.013,p+t*y+Z*high,p+t*x+Z*high])
    # Small sloped base in front of the first riser.
    sheet('worn',-.257,-.007,-.247,.047)
    sheet(wash(5),-.247,.047,.034,.111)
    # High promenade behind the stone bleachers. A sloping bank rises above it.
    x=seats*depth
    sheet('wetstone',x,1.835,x+1.411,1.852)
    sheet('base_stone',x+1.411,1.852,x+1.411,3.583)
    sheet('worn',x+1.351,3.583,x+1.351,3.772)
    sheet('base_stone',x+1.351,3.772,x+2.331,3.814)
    sheet('moss',x+2.331,3.814,x+9.331,5.174)
    sheet('moss',x+9.331,5.174,x+16.778,4.62)
    sheet('moss',x+16.778,4.62,x+17.141,-1.22)
    u=row(x+1.369,3.606)
    for j in range(n-1):
        # Individual stones at the southern bend; relief is visible even in the
        # backlit running shot. Elsewhere the backing is pitted concrete.
        if u[j].y>-69.327:
            wall(g,r,u[j],u[j+1],1.834,out=sg,depth=.187,detail=lod,step=.312)
        g.beam(wash(2),u[j],u[j+1],.198,.056)
    # Guard rail in front of and next to terraces, dark stainless tubes.
    if not base:
        a=row(.516,.386)
        for j in range(1,n-1,16):
            for t in (0.,2.817):
                g.cylinder(LINE,a[j]+t*normals[j]+Z*t*.546,a[j]+t*normals[j]+Z*(t*.546+1.12),.033,8)
            g.cylinder(LINE,a[j]+Z*1.118,a[j]+2.817*normals[j]+Z*2.653,.039,8)
def side(g,sg,lod):
    # Bank between the shoulders of the main stair and the outer stands.
    p=lambda a,b,c:v(X0+a*sg,b,c)
    v0=p(21.91,YP-.969,Z0)
    v1=p(21.917,Y2-.945,Z1)
    v2=p(21.947,Y1,D)
    e=p(24.,Y1,D)
    a=p(22.898,-29.86,Z0)
    b=p(23.918,-28.506,Z1)
    wall(g,None,v0,a,-.044,out=sg)
    wall(g,None,a,v1,Z0-.09,out=sg)
    floor(g,[v0,a,b,v1],.0,Z0-.008,'wetstone')
    floor(g,[v1,b,e,v2],.1,Z1-.007,'wetstone')
    g.face('base_stone',[v0,v1,v2,p(21.947,Y1,.0),p(21.939,YP-.969,0)])
    g.face('base_stone',[v2,e,b,v1])
    g.face('base_stone',[v1,b,a,v0])
    for i in range(14):
        x=21.82+i*3.881;y=Y1-.117*max(0,x-25.421)**1.395
        x1=x+3.893;y1=Y1-.117*max(0,x1-25.421)**1.395
        h=mix(D-.05,5.012,smooth((x-26.124)/22.101));h1=mix(D-.05,5.012,smooth((x1-26.124)/22.101))
        a,b=p(x,y,h),p(x1,y1,h1)
        if i>0:wall(g,None,a,b,.275,out=sg,back='dampbase')
        c,d=p(x,y-5.709,h-2.995),p(x1,y1-5.709,h1-2.995)
        g.grid('moss',[[a,b],[c,d]],flip=sg>0)
        g.grid('moss',[[a,b],[p(x,-18.994,D-.184),p(x1,-18.994,D-.187)]],flip=sg<0)
    # Low chain barrier at the face of the stands.
    points=[p(14.71,YP-1.674,.0),p(16.731,YP-2.126,.0),p(18.468,YP-2.377,.0),p(21.657,YP-2.998,1.025)]
    for i,u in enumerate(points):
        g.cylinder(SILVER,u-Z*.031,u+Z*.813,.043,10)
        if i:
            prev=points[i-1]
            for z in [.282,.794]:
                g.cylinder(SILVER,prev+Z*z,u+Z*z,.032,8)
            if i==3:
                d=u-prev;d.z=0
                for j in range(6):
                    g.box('base_stone',prev+d*((j+.49)/6)+Y*.877+Z*((j+1)*.083),(.671,2.039,.178*(j+1)),sg*-.195)
def straight(g,lod):
    # west bench, grouped blocks with short access breaks; the front wall sits
    # behind the sycamores by the long-jump area.
    for j,(a,b) in enumerate([(-168.408,-142.876),(-141.247,-113.468),(-111.97,-87.77)]):
        for k in range(4):
            x=61.908+.817*k;h=.421*(k+1)
            g.block('dampbase',x,66.13,a,b,-.086,h-.064)
            for i in range(18):
                u=mix(a,b,i/18);w=mix(a,b,(i+1)/18)
                g.block(mat(i+k),x-.042,x+.822,u+.003,w-.003,h-.069,h)
                g.block(wash(3),x-.044,x+.101,u,w,h-.098,h-.044)
        g.block('worn',65.084,67.948,a,b,-.092,1.685)
        for i in range(15):
            y=mix(a+.071,b-.071,i/14)
            g.cylinder(SILVER,(66.37,y,1.617),(66.37,y,2.739),.034,8)
        for i in range(4):
            z=2.02+i*.238
            g.cylinder(SILVER,(66.37,a,z),(66.37,b,z),.043 if i==3 else .016,8)
        if j<2:
            for i in range(10):
                g.block('step',61.9+i*.33,67.834,b-.003,b+1.62,-.043,.1683*(i+1))
    g.block('base_stone',64.911,70.775,-181.422,-78.441,-.637,-.017)
    # side return where the northern field spills into the old science stair.
    g.block('dampbase',-74.65,-66.346,-162.921,-92.741,-.617,-.013)
    g.block('wetstone',-2.71,6.433,-244.521,-211.124,-.566,-.004)
    for j in range(18):
        y=-217.441-.32*j
        g.block(wash(3),-2.056,5.976,y-.336,y,.0,.1698*(j+1))
    g.block('wetstone',-2.056,5.976,-226.74,-223.175,-.033,3.057)
def floodlights(g):
    # Lacquered multi-head standards set beyond the two bends.
    for x,y in [(-45.231,-48.93),(44.38,-49.26),(-34.6,-202.23),(32.733,-203.46)]:
        q=rotz(atan2(y+124,x)-pi*.5)
        p=v(x,y,0.)
        g.cylinder(LINE,p,p+Z*13.759,.114,15,.077)
        g.cylinder(SILVER,p,p+Z*.889,.19,15)
        g.box(LINE,p+Z*13.621,(2.817,.191,.13),q)
        for j in range(5):
            place=p+Z*13.914+q@v(.53*(j-2),0)
            g.box(LINE,place,(.504,.25,.339),q@Q(X,.35))
            g.box(WARM,place+q@v(0,-.122,-.046),(.466,.042,.281),q@Q(X,.35))
def build(where,lod):
    g=Mesh();rock=Mesh()
    for i,(sg,pts,d) in enumerate(profiles()):
        bent(g,rock,sg,pts,d,lod,i<2)
    for s in [-1,1]:side(g,s,lod)
    straight(g,lod);floodlights(g)
    # Tight, smooth green track edge in front of the central stair.
    g.block(('909293',.682),-5.678,5.679,-32.885,-26.81,-.157,.002)
    for j in range(23):
        x=j*.398-4.522
        g.box(mat(j*7),(x,-31.956,.003),(.379,1.145,.019))
    g.done('观众席 / 四块弧形看台、梧桐下的直看台和灯柱',where)
    if rock.verts:rock.done('观众席 / 弧墙砌石',where)
