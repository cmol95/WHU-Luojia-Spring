
"""Gym, gallery and three roof tiers at the base of Lion Hill."""
from sqdetail import *
def gable():
    g=Mesh();co=rendercoat(0);trim=rendercoat(3);patina=rendercoat(2)
    r=D.window;w=D.wing;f=D.fen;z0=D.beam-.136
    def head(x):return D.lintel-10.29+sqrt(10.29**2-x*x)
    def brow(x):return D.gable-11.14+sqrt(11.14**2-x*x)
    holes=[(-w,-r-.956),(-r,r),(r+.956,w)]
    edges=[-B,-w,-r-.956,-r,r,r+.956,w,B]
    # The sill is continuous. A solid spandrel follows each curved aperture.
    g.block(co,-B,B,0.,.442,z0,f)
    for x0,x1 in zip(edges,edges[1:]):
        if (x0,x1) in holes:
            contour=[(mix(x0,x1,j/20),head(mix(x0,x1,j/20)))for j in range(21)]
            g.extrude(co,[v(x,0,z)for x,z in contour+[(x1,11.847),(x0,11.847)]],v(0,.442,0))
            archlight(g,x0,x1,f,head,3 if x0<0<x1 else 2)
        elif max(abs(x0),abs(x1))<w+.01:
            g.block(co,x0,x1,0.,.442,f,11.847)
    for y1,z,h,dep in [(-.071,D.beam,.126,.52),(-.039,D.beam+.24,.095,.37),(-.077,f-.102,.058,.239)]:
        g.block(trim,-B,B,y1,y1+dep,z-.5*h,z+.5*h)
    prof=[(i*6.01/30,F-.854*((i/30)**1.71)-.954*(i/30)**1.203-.984)for i in range(31)]
    prof.extend([(6.106,13.183),(6.315,13.164),(6.315,12.95),(6.515,12.95),(6.515,12.781),(6.672,12.781),
        (6.672,13.322),(6.898,13.322),(6.898,13.541),(7.069,13.541),(7.069,13.692),
        (7.826,13.692),(7.826,13.533),(8.044,13.533),(8.044,13.292),(8.221,13.292),(8.221,12.151)])
    prof.extend([(8.221+1.557*(1.-cos(pi/2*j/23)),12.151-1.773*sin(pi/2*j/23)) for j in range(1,24)])
    prof.extend([(9.778,10.182),(9.916,10.182),(9.916,10.012),(10.061,10.012),
        (10.061,10.443),(10.24,10.443),(10.24,10.555),(11.036,10.555),(11.036,10.43),
        (11.188,10.43),(11.188,10.252),(11.288,10.252),(11.288,D.beam+.32),(B,D.beam+.32)])
    for s in [-1,1]:
        coords=[(s*x,z) for x,z in prof]+[(s*B,f-.014),(s*w,f-.014),(s*w,11.847),(0,11.847)]
        g.extrude(co,[v(x,0,z)for x,z in coords],Y*.451)
        raised(g,[(x*s,z-.01)for x,z in prof],.141,.641,trim,.164)
        raised(g,[(x*s,z-.127)for x,z in prof],.072,.322,patina,.015)
        x=s*D.finial_y
        for zz,sz,hh in [(13.722,.557,.16),(13.841,.423,.113),(13.954,.391,.145),(14.082,.543,.157),(14.536,.819,.764),(14.957,.706,.082)]:
            g.box(trim,(x,.166,zz),(sz,sz*.934,hh))
        for j in range(4):
            a=pi*.5*j+.7854
            g.ball(patina,(x+.102*cos(a),-.22,14.555+.102*sin(a)),(.061,.016,.051),9,6)
        g.ring(trim,(x,-.217,14.555),Y,.108,.011,19,6)
        meander(g,x,12.847,.475,s);meander(g,s*10.562,9.894,.497,s)
        meander(g,s*9.688,9.445,.203,-s);meander(g,s*6.406,12.534,.201,-s)
        # Masonry bend, a second fillet, then the splayed arch return.
        seq=[(8.034,11.988),(8.139,11.335),(8.401,10.834),(8.794,10.49),(9.243,10.27),(9.41,10.122),(9.41,9.921)]
        raised(g,[(x*s,z)for x,z in seq],.078,.086,trim,-.039)
        raised(g,[(x*s,z)for x,z in [(5.63,8.976),(7.72,8.976),(7.72,9.121),(7.921,9.121),(7.921,9.465),
            (7.684,9.465),(7.684,9.602),(7.463,9.602),(7.463,9.791),(7.224,9.791),(7.224,10.018),(7.02,10.018),(6.77,10.52)]],.081,.102,trim,-.044)
        lion(g,s)
    raised(g,[(i*.125,head(i*.125)+.719)for i in range(-49,50)],.074,.135,patina,-.048)
    for k,depth,dz,width in [(-.033,.276,-.831,.387),(-.161,.437,-.553,.226),(-.284,.611,-.413,.111),(-.317,.617,-.299,.147)]:
        raised(g,[(i*.131,brow(i*.131)+dz)for i in range(-50,51)],width,depth,trim,k)
    for i in range(-24,25):
        x=i*.269;h=brow(x)
        end=v(x,-.735,h-.379);root=v(x,.039,h+.018)
        g.cylinder('tile',end,root,.104,12)
        g.cylinder('tilelight',end+v(0,-.058,-.012),end+Y*.069,.123,16)
        g.ring('tile',end+v(0,-.058,-.012),Y,.086,.012,15,6)
        g.ball('tile',end+v(0,-.061,-.012),.036,7,5)
        if i!=24:
            u=x+.269
            g.face('tiledark',[root,end,v(u,-.735,brow(u)-.384),v(u,.039,brow(u)+.018)])
    for x in (-6.579,-2.217,2.217,6.579):
        z=brow(x)
        g.beam(trim,(x,-.857,z-.341),(x,0,z+.137),.177,.219)
        g.ball(trim,(x,-.806,z-.189),(.084,.143,.134),10,6)
        g.beam(patina,(x,-.019,z-1.211),(x,-.753,z-.472),.144,.177)
    # The ridge meets a single flashing in the centre.
    g.block(trim,-.144,.144,-.265,.487,F-1.179,F+.162)
    for z in [F-1.061,F-1.004,F-.91,F-.798,F-.74]:
        g.box(patina,(0.,-.151,z),(.368,.47,.039))
    return g
def lights(g,x0,x1,y,z0,z1,count=4,narrow=False,dado=0,angle=0):
    # Framed windows share the same material on both sides of an occupied facade.
    # The sill panel may be extended to make entrance doors. y is the face.
    w=(x1-x0)/count;h=z1-z0
    for i in range(count):
        a=x0+w*i;b=a+w
        window=Mesh()
        for x in [0,w]:window.box(MAROON,(x,0,h/2),(.054,.103,h))
        for z in [.045,h-.046]:
            window.box(MAROON,(w*.5,0,z),(w,.082,.092))
        if dado:
            window.block(TEAK,0.,w,-.037,.036,0,dado)
            window.block(MAROON,.077,w-.077,-.043,.044,.067,dado-.075)
            window.block(TEAK,.116,w-.116,-.047,.048,.106,dado-.113)
            window.box(MAROON,(w*.5,0,dado+.016),(w,.1,.067))
            if i%2==0:
                window.cylinder(BRASS,(w-.108,-.107,.878),(w-.108,-.107,1.221),.015,10)
                for z in [.889,1.21]:window.cylinder(BRASS,(w-.108,-.108,z),(w-.108,-.035,z),.014)
        window.face(windowglass(),[(0,.009,dado),(w,.009,dado),(w,.009,h),(0,.009,h)])
        # Embellished band along the top lights.
        for z in ([h*.333,h*.667] if narrow else [dado+(h-dado)*s for s in [.241,.512,.706,.873]]):
            window.box(TEAK,(.5*w,0,z),(w,.055,.036 if z>h*.6 else .028))
        for x in [.173,.803]+([.487] if w>.845 else []):
            window.box(TEAK,(x*w,0,dado+(h-dado)*.5),(.026,.048,h-dado))
        if narrow:
            for zz in [h*.167,h*.827]:
                window.box(MAROON,(.5*w,0,zz),(w*.618,.052,.024))
                for x in [.331,.652]:window.box(MAROON,(x*w,0,zz),(.019,.05,.31*h))
        g.join(window,v(a,y,z0),rotz(angle if i==count-1 else 0.))
    for x in (x0,x1):g.box(MAROON,(x,y,z0+.5*h),(.092,.197,h))
    for z in (z0,z1):g.box(MAROON,((x0+x1)/2,y,z),(x1-x0+.1,.194,.088))


def roofset(where,detail=0):
    g=Mesh();trim=rendercoat(3);co=rendercoat()
    U=D.top_y;VY=D.middle_y;W=D.eave_y;L=D.eave_x
    t=D.top;m=D.middle;h=D.eave;half=D.half_top;b=D.half_middle
    def tile(x,y,w,d,z,z1,a=0.,**kw):
        return roofs.face_slope(g,(x,y,z),w,d,z1-z,angle=a,stone=trim,pitch=.234,lod=detail,brackets=False,ridge=False,mixed_glaze=True,**kw)
    roofz=F-.413
    # The two narrow strips of light stand on raised cheeks on the long sides.
    for s in [-1,1]:
        a=0. if s==-1 else pi
        valys=[(-U,.653,t,t-D.cliff,half,.672),(-VY,.714,m,m-D.edge,b,.845)]
        for y,ext,top,base,extreme,bay in valys:
            fr=Mesh();face=y+ext
            holes=[]
            for k in range(5):
                x1=(-.998+2*(k+.0)/5)*extreme+.293;x2=x1+extreme*.4-.602
                holes.append((x1,x2,base,top-.13))
                lights(fr,x1,x2,face+.103,base,top-.13,4,True)
            o.panel(fr,co,-extreme,extreme,face,base-.229,top-.017,holes,.31)
            fr.box(EDGE,(0.,face,base-.048),(extreme*2.,.315,.077))
            fr.box(MAROON,(0.,face,top-.075),(extreme*2.,.349,.086))
            g.join(fr,ORIGIN,rotz(a))
        tile(0,s*U,half*2,U,t,roofz,a)
        tile(0,s*VY,b*2,VY-U+.789,m,t-D.cliff-.124,a)
        # Outer continuous overhang and hipped corners.
        def eavez(yy):
            d=(W-yy)/(W-B);return h+(D.beam-h)*(.53*d+.47*d*d)
        zlip=D.beam
        tile(0,s*W,2*L,W-B,h,zlip,a,ret=L-H,lift=D.lift)
        tile(s*L,0,2*W,L-H,h,zlip,pi*.5*s,ret=W-B,lift=D.lift)
        # Side sheets when viewed from either end. Continue beneath gable flashings.
        tile(0,s*B,2*b,B-VY+.889,zlip,m-D.edge-.068,a)
        for q in [-1,1]:
            xi=(H+b-.226)*.5*q
            tile(xi,s*B,H-b-.174,3.055,zlip,11.089,a,lift=0.)
            tile(xi,s*(B-3.055),H-b-.174,3.176,11.089,13.34,a,lift=0.)
            tile(xi,s*(B-6.231),H-b-.174,B-6.231,13.34,roofz-.36,a,lift=0.)
            # The apron passes the two clerestories. Close their triangular attic returns.
            def underside(y):
                for hi,lo,zv,zu in [(B,B-3.055,zlip,11.089),(B-3.055,B-6.231,11.089,13.34),(B-6.231,0.,13.34,roofz-.36)]:
                    if y>=lo:
                        t=clamp((hi-y)/(hi-lo));return mix(zv,zu,.194*t+.806*t**1.72)
                return roofz-.36
            ys=[B,B-3.055,B-6.231,0.]
            for iy,(y_hi,y_lo) in enumerate(zip(ys,ys[1:])):
                for k in range(12):
                    d0=mix(y_hi,y_lo,k/12);d1=mix(y_hi,y_lo,(k+1)/12)
                    # This fillet stays inside both roof skins, below the exposed tile face.
                    zmin=lambda y:min(underside(y)-.092,13.58-.0495*y*y)
                    x=q*(b-.201)
                    g.extrude(CREAM,[v(x,s*d0,zmin(d0)-.021),v(x,s*d1,zmin(d1)-.021),
                                   v(x,s*d1,underside(d1)-.057),v(x,s*d0,underside(d0)-.057)],v(.302*q,0,0))
            # End walls of the two clerestories. These sit inside the parapets.
            # A vertical ray alone misses the triangular openings exposed by raking light.
            for k,(y0,y1,x0,z0,z1,depth) in enumerate([(0.,U,half,roofz,t,U),(U-.687,B,b,t-D.cliff-.124,m,VY-U+.789)]):
                arc=[]
                for j in range(48):
                    y=mix(y0,y1,j/47)
                    f=clamp(((VY if k else U)-y)/depth)
                    z=mix(z1,z0,.194*f+.806*f**1.72)+.568*(1-f)**.78
                    arc.append(v(q*(x0-.046),s*y,z-.018))
                under=[v(a.x,a.y,min(a.z-.073,13.436-.0495*a.y*a.y-.106,underside(abs(a.y))-.212))for a in arc]
                g.extrude(CREAM,arc+under[::-1],X*.158*q)
            joint=[v(q*L,s*W,h+D.lift+.037)]
            for i in range(1,26):
                u=i/25
                # Same rise along both hip faces.
                y=W-(W-B)*u
                px=L-(L-H)*u
                lift=D.lift*(1.-u)**3.98
                joint.append(v(q*px,s*y,h+(.194*u+.806*u**1.72)*(zlip-h)+lift+.068))
            g.tube(trim,joint,.091,10)
            g.tube(patina:=rendercoat(2),[pt+Z*.095 for pt in joint],.047,9)
            for j in [3,6,9,12,15,18]:
                at=joint[j]+Z*.16
                g.ball(trim,at,(.046,.054,.103),9,6)
                g.ball(trim,at+v(.05*q,.05*s,.084),(.056,.046,.051),7,5)
            g.tube(trim,curve([joint[1]+Z*.063,joint[0]+Z*.128,joint[0]+v(.044*q,.044*s,.198)],5),.083,9)
            g.ball(trim,joint[0]+Z*.218,(.12,.094,.095),10,6)
            # Narrow parapets on each raised sheet.
            for y0,z0,y1,z1,x0,lip in [(VY,m,U-.616,t-D.cliff,b,.231),(U,t,0.,roofz,half,.243)]:
                cont=[(y0,z0),(y0,z0+.566),(y0-.219,z0+.634),(y0-.348,z0+.614),(y0-.417,z0+.387)]
                cont+=[(y0+(y1-y0)*j/17,z0+(z1-z0)*(.194*j/17+.806*(j/17)**1.72)+lip)for j in range(3,18)]
                # Inner wall closes the triangular return where it meets the lower roof.
                right=[v(q*(x0-.094),s*y,z) for y,z in cont]
                lower=[v(q*(x0-.094),s*y1,z1-1.115),v(q*(x0-.094),s*y0,z0-.471)]
                g.extrude(trim,right+lower,v(q*.227,0,0))
                g.tube(trim,[u+v(q*.112,0,0)for u in right],.106,8)
                g.ball(trim,right[2]+v(q*.093,0,.154),(.159,.16,.194),10,6)
    for x0,x1,z in [(-H,-half,F-.452),(-half,half,F-.074),(half,H,F-.452)]:
        g.block(trim,x0,x1,-.109,.109,z-.382,z+.064)
        g.box(trim,((x0+x1)*.5,0.,z-.224),(x1-x0,.507,.076))
        for j in range(1+round((x1-x0)/.465)):
            g.box(patina,(x0+j*.465,0,z-.099),(.022,.257,.274))
    g.done('三道飞檐 / 两道高窗和嵌入式边山',where)
    for i in [-1,1]:
        gable().done('宋卿 / 轮舵山墙与兽纹 '+('北' if i>0 else '南'),where,(i*H,0,0),i*pi/2,edge=.0065)


def carved(g,x0,x1,y,z,form=1):
    w=x1-x0;x=(x0+x1)/2
    edge=rendercoat(3)
    g.box(edge,(x,y+.064,z+.215),(w+.264,.251,.452))
    for j in [-1,1]:
        loc=x+j*(w/2-.319)
        g.extrude(edge,[v(x+j*(w/2+.043),y-.054,z+.074),v(x+j*(w/2+.043),y-.054,z-.32),
            v(x+j*(w/2-.102),y-.054,z-.302),v(x+j*(w/2-.212),y-.054,z-.222),
            v(x+j*(w/2-.286),y-.054,z-.114),v(x+j*(w/2-.311),y-.054,z+.052)],Y*.251)
        g.tube(RUB,[v(loc+.152*cos(a*tau/19),y-.066,z+.198+.107*sin(a*tau/19))for a in range(20)],.012,6)
        for q in [-1,1]:
            g.ball(edge,(loc+q*.096,y-.072,z+.199),(.079,.017,.05),8,5)
    if form:
        xx=w/2-.775
        seq=[(x+s*xx,z+.053) for s in [-1,1]]
        for s0 in [1,-1]:
            raised(g,[(x+s0*(xx-.183),z+.079),(x+s0*xx,z+.079),(x+s0*(xx+.093),z+.141),
                    (x+s0*(xx+.008),z+.202),(x+s0*(xx+.093),z+.263),(x+s0*xx,z+.332),(x+s0*(xx-.183),z+.332)],.013,.023,RUB,y-.072)
        for zz in [.079,.332]:g.box(RUB,(x,y-.072,z+zz),(2*xx,.021,.014))
def sidewall(west=False):
    """East lower vestibule, five full-height gallery lights and the low corner boxes."""
    g=Mesh();rough=rendercoat(1);edge=rendercoat(3);seal=rendercoat(2)
    d=D.deep;b=D.bay;h=D.lower
    holes=[];upper=[]
    for j in range(-2,3):
        x=b*j;start=h if not j else h+.883;w=D.wall
        x0=x-w;x1=x+w
        holes.append((x0,x1,start,D.porch))
        lights(g,x0,x1,-d+.163,start,D.porch,4,dado=.824 if not j else 0,angle=-1.515 if not j and not west else 0.)
        carved(g,x0,x1,-d-.025,D.porch)
        x0+=.085;x1-=.085;start=T+.163
        upper.append((x0,x1,start,T+1.791))
        lights(g,x0,x1,-B+.163,start,T+1.791,4)
        carved(g,x0,x1,-B-.027,T+1.812)
        g.box(EDGE,(x,-B-.031,start-.043),(2*w-.044,.317,.087))
    for j in [-1,1]:
        x=j*15.474
        x0=x-.936;x1=x+.936
        upper.append((x0,x1,T+1.167,T+1.674))
        lights(g,x0,x1,-B+.103,T+1.167,T+1.674,2)
    o.panel(g,rough,-14.344,14.344,-d,.023,T-.129,holes,.487)
    o.panel(g,rough,-H,H,-B,T-.253,D.beam+.021,upper,.424)
    # Inner face shares the actual holes and carries reflected court light.
    o.panel(g,CREAM,-H+.335,H-.335,-B+.411,T-.19,D.beam+.03,upper,.038)
    o.panel(g,CREAM,-14.31,14.31,-d+.476,.111,T-.165,holes,.029)
    g.box(seal,(0,-d-.016,T-.291),(28.65,.538,.334))
    g.box(SHADOW,(0,-d-.101,T-.088),(28.69,.527,.12))
    g.box(CONC,(0,-d-.073,T+.045),(28.68,.521,.146))
    g.box(seal,(0,-B+.101,T+.044),(2*H,.437,.176))
    o.panel(g,seal,-14.353,14.353,-d-.061,-.174,.602,[holes[2]],.136)
    for j in range(-3,3):
        x=(j+.5)*b
        # The hangers drop below the eave and continue below as the posts of the internal balcony.
        roofs.dougong(g,v(x,-B-.263,D.eave-.88),k=.712,m=edge)
        z=5.584;w=.166
        g.box(edge,(x,-B-.123,z+.619),(w*2,.337,1.252))
        for i in range(5):
            g.box(edge,(x,-B-.226,z+.35+i*.159),(.354+.016*i,.337+.182*i,.153))
        meander(g0:=Mesh(),0,0,.133)
        g.join(g0,v(x,-B-.389,z+.154))
    for off,ht,depth in [(.031,-.337,.464),(.27,-.216,.33),(.664,-.144,.293)]:
        g.box(edge,(0,-B-off,D.eave+ht),(2*H+.147,depth,.122))
    # Entrance threshold. Both exterior and inner landings stay on the same datum.
    if west:
        # Guard the French windows above the sunken rear court.
        g.block(seal,-2.578,2.578,-d-.968,-d+.175,h-.232,h)
        for z in [h+.18,h+.932,h+1.069]:
            g.cylinder(RAIL,(-2.485,-d-.871,z),(2.485,-d-.871,z),.028,10)
            for s in [-1,1]:g.cylinder(RAIL,(2.485*s,-d-.871,z),(2.485*s,-d,z),.026,10)
        for i in range(41):g.cylinder(RAIL,(-2.485+i*.12425,-d-.871,h),(-2.485+i*.12425,-d-.871,h+1.062),.017,8)
        for s in [-1,1]:
            for i in range(7):
                g.cylinder(RAIL,(2.485*s,-d-i*.126,h),(2.485*s,-d-i*.126,h+1.062),.017,8)
            for x in [1.141,2.265]:
                g.beam(seal,(s*x,-d+.129,h-1.029),(s*x,-d-.819,h-.193),.198)
    else:
        for i in range(2):
            g.block(seal,-2.326,2.326,-d-.667+.321*i,-d+.168,.004,h*(i+1)*.5)
            g.block(EDGE,-2.326,2.326,-d-.685+.321*i,-d-.318+.321*i,h*(i+1)*.5-.023,h*(i+1)*.5)
    # Raised cornice with incised returns.
    for j in range(-5,6):
        meander(acc:=Mesh(),j*2.544,T-.336,.106)
        g.join(acc,v(0.,-d-.272,0.))
    return g
def corner():
    g=Mesh();co=rendercoat(1);edge=rendercoat(3);mat=rendercoat(2)
    a=14.291;x=25.039;b=6.494;y=18.109
    g.block(co,a,x,-y,-y+.423,-.218,T-.184)
    g.block(co,a,a+.36,-y,-D.deep+.385,-.218,T-.184)
    g.block(co,x-.38,x,-y,-b,-.218,T-.184)
    g.block(co,22.568,x,-b-.278,-b,-.218,T-.184)
    g.block(co,H-.072,18.256,-b-.278,-b,-.218,T-.184)
    # Rectangular opening over the stairs. Trim every course where it turns into this well.
    for x0,x1,yp,yq in [(a,H,-y,-D.deep+.031),(H,18.264,-y,-b),(18.264,22.554,-y,-12.349),(22.554,x,-y,-b)]:
        g.block(mat,x0,x1,yp,yq,T-.296,T-.046)
        rows=ceil((x1-x0)/.873);cols=ceil((yq-yp)/.84)
        for j in range(rows):
            for i in range(cols):
                g.block(('tint',mat,.87+.061*((i+3*j)%3)),mix(x0,x1,j/rows)+.003,mix(x0,x1,(j+1)/rows)-.003,
                    mix(yp,yq,i/cols)+.003,mix(yp,yq,(i+1)/cols)-.003,T-.05,T)
    for x0,x1,yp,yq in [(18.256,22.555,-12.377,-12.287),(18.256,18.326,-12.34,-6.589),(22.457,22.543,-12.34,-6.589)]:
        g.block(mat,x0,x1,yp,yq,T-.09,T+.736)
        g.block(EDGE,x0-.033,x1+.033,yp-.031,yq+.034,T+.719,T+.793)
    for q,r in [(v(a,-y,0),v(x,-y,0)),(v(a,-y,0),v(a,-D.deep,0)),(v(x,-y,0),v(x,-b,0)),(v(22.538,-b,0),v(x,-b,0))]:
        for z,w,h,m in [(T-.345,.25,.285,mat),(T-.215,.304,.109,RUB),(T-.058,.451,.113,mat),
                (T+.113,.29,.296,mat),(T+.293,.341,.096,SHADOW),(T+.34,.362,.063,mat),(.227,.144,.455,mat)]:
            g.beam(m,q+Z*z,r+Z*z,w,h)
        for k in range(6):
            pos=q+(r-q)*k/5
            g.box(mat,pos+Z*(T+.169),(.349,.353,.408))
            g.box(edge,pos+Z*(T+.386),(.389,.357,.053))
    return g
def endwall():
    g=Mesh();co=rendercoat(1);trim=rendercoat(3);holes=[];lower=[]
    for j in [-1,0,1]:
        x=4.347*j;w=1.907 if not j else 1.319
        holes.append((x-w,x+w,T+.076,T+2.598));lower.append((x-w,x+w,D.lower,D.lower+2.462))
        lights(g,x-w,x+w,-H+.14,T+.076,T+2.598,4 if not j else 3,dado=.349,angle=1.502 if not j else 0.)
        lights(g,x-w,x+w,-H+.169,D.lower,D.lower+2.462,4 if not j else 3,dado=.711,angle=-1.513 if not j else 0.)
        if j:carved(g,x-w,x+w,-H-.06,T+2.61,False)
    openings=holes+lower
    o.panel(g,co,-B,B,-H,-.313,D.beam-.045,openings,.442)
    o.panel(g,CREAM,-B+.165,B-.165,-H+.423,.043,D.beam-.057,openings,.047)
    g.box(rendercoat(2),(0,-H,T-.081),(B*2,.529,.277))
    for i in [-1,1]:
        for a in [2.533,6.27,9.497]:
            x=i*a
            roofs.dougong(g,(x,-H-.562,D.eave-.89),k=.724,m=trim)
            g.box(trim,(x,-H-.418,D.eave-.63),(.382,.742,.436))
    for k in range(2):
        g.box(trim,(0,-H-.647-.73*k,D.eave-.376+.09*k),(2*B+.162,.673,.214))
    return g


def court(where):
    """The timber court, wall skirting, upper observer gallery, six spanning arches.
    A lower room is set into the slope at the west side."""
    g=Mesh();h=D.lower;b=D.bay;seal=rendercoat(2)
    maple=('c7a569',.215);ochre=('935234',.386);stencil=('f2e8cc',.317);ink=('a4442c',.388)
    g.block(TRUSS,-H-.066,H+.066,-B-.044,B+.044,h-.338,h-.027)
    rr=random.Random(31972)
    for j in range(157):
        y=mix(-B,B,j/157);yn=mix(-B,B,(j+1)/157)
        x=-H
        while x<H:
            u=min(H,x+rr.uniform(.814,2.013))
            g.block(('tint',maple,rr.choice([.81,.925,1.,1.084,1.11])),x+.00056,u-.00056,y+.00075,yn-.00075,h-.032,h)
            x=u
    def mark(pts,tint=stencil,w=.048):
        for (x,y),(xx,yy) in zip(pts,pts[1:]):g.box(tint,((x+xx)/2,(y+yy)/2,h+.002),(math.hypot(xx-x,yy-y)+.002,w,.004),atan2(yy-y,xx-x))
    for x in [-14.,.0,14.]:g.box(stencil,(x,0,h+.002),(.048,15.,.004))
    for y in [-7.5,7.5]:g.box(stencil,(0,y,h+.002),(28.,.048,.004))
    mark([(1.794*cos(j*tau/84),1.794*sin(j*tau/84))for j in range(85)])
    for s in [-1,1]:
        mark([(14*s,-2.45),(8.2*s,-2.45),(8.2*s,2.45),(14*s,2.45)])
        mark([((8.2+1.8*cos(pi/2+j*pi/43))*s,1.8*sin(pi/2+j*pi/43))for j in range(44)])
        mark([(14*s,-6.61),(10.94*s,-6.61)]+[((12.425+6.745*cos(1.793+j*(tau-3.586)/95))*s,-6.745*sin(1.793+j*(tau-3.586)/95))for j in range(96)]+[(10.94*s,6.61),(14*s,6.61)])
        low,top=min(s*B,s*D.deep),max(s*B,s*D.deep)
        strips=[(-H,H,low,top)] if s==-1 else [(-H,-12.854,low,top),(-7.525,7.525,low,top),(12.854,H,low,top),(-12.854,-7.525,low,11.417),(-12.854,-7.525,13.275,top),(7.525,12.854,low,11.417),(7.525,12.854,13.275,top)]
        for lft,rt,p0,p1 in strips:
            g.block(EDGE,lft,rt,p0,p1,h-.311,h-.033)
            g.block(CREAM,lft,rt,p0,p1,h-.037,h)
        g.block(CREAM,-H,H,min(s*8.316,s*D.deep),max(s*8.316,s*D.deep),T-.317,T)
        for j in range(-3,3):
            x=(j+.5)*b
            g.box(ochre,(x,s*8.812,h+.76),(.845,.937,1.53))
            g.box(CREAM,(x,s*8.812,h+2.47),(.84,.93,1.916))
            g.box(CREAM,(x,s*8.812,T-.483),(1.056,1.062,.347))
        g.box(CREAM,(0,s*8.852,T-.413),(2*H,.862,.295))
        wallspan=H-2.39
        for c0 in [T+.127,T+.776,T+.883]:
            g.cylinder(RAIL,(-wallspan,s*8.375,c0),(wallspan,s*8.375,c0),.029,10)
        for j in range(95):
            x=mix(-wallspan,wallspan,j/94)
            g.cylinder(RAIL,(x,s*8.375,T),(x,s*8.375,T+.879),.022 if not j%4 else .0135,9)
            if j==94:continue
            u=x+wallspan/94
            g.tube(RAIL,[v(u+.145*cos(a*tau/19),s*8.375,T+.441+.304*sin(a*tau/19))for a in range(20)],.011,6)
        # Open door between the gallery and its cantilevered platform.
        g.box(CREAM,(s*(H-1.196),0,T-.146),(2.491,16.664,.292))
        for a in [-1,1]:
            g.block(CREAM,s*(H-.132),s*18.246,a*6.42,a*10.148,T-.296,T-.004)
        for z in [T+.169,T+.901]:
            g.cylinder(RAIL,(s*(H-2.39),-8.374,z),(s*(H-2.39),8.374,z),.023)
        for j in range(84):
            y=mix(-8.362,8.362,j/83);u=s*(H-2.39)
            g.cylinder(RAIL,(u,y,T),(u,y,T+.893),.014,8)
        # Short returns from the two side galleries meet the end deck.
        for a in [-1,1]:
            g.box(CREAM,(s*(H-1.152),a*7.378,T-.239),(2.359,.32,.406))
        # Supported overhead goal, rim at 3.05 m.
        frame=12.797*s;rim=12.426*s
        for a in [-1,1]:
            g.beam(RAIL,(frame,0,h+3.85),(13.316*s,1.324*a,13.318),.111)
            g.box(ink,(frame,a*.895,h+3.493),(.046,.052,1.064))
            g.box(ink,(frame,0,h+3.493+a*.525),(.046,1.8,.054))
        g.face(windowglass(),[(frame,-.873,h+2.971),(frame,.873,h+2.971),(frame,.873,h+4.016),(frame,-.873,h+4.016)])
        g.ring(ink,(rim,0,h+3.05),Z,.22414,.0095,48,8)
        g.box(ink,(s*12.694,0,h+3.043),(.166,.159,.024))
        for l in range(12):
            for j in [-1,1]:
                a=tau*l/12;g.tube(stencil,[v(rim,0,h+3.05-.388*t/9)+polar(a+j*.755*t/9,.221-.095*sin(t*.242))for t in range(10)],.0028,6)
    g.done('球场 / 枫木、边线与篮架',where)
    g=Mesh()
    for i in range(-3,3):
        x=(i+.5)*b
        path=[v(x,y,13.296-.0495*y*y)for y in np.linspace(-10.346,10.346,47)]
        for q,t in zip(path,path[1:]):
            g.beam(TRUSS,q,t,.224,.29)
            g.beam(TRUSS,q+Z*.158,t+Z*.158,.388,.049)
            g.beam(TRUSS,q-Z*.158,t-Z*.158,.388,.049)
        for sg in [-1,1]:
            g.cylinder(IRON,(x-.212,sg*10.187,8.104),(x+.212,sg*10.187,8.104),.19,24)
            g.box(CREAM,(x,sg*10.32,7.564),(.513,.499,.953))
            g.beam(IRON,(x,sg*5.294,8.122),(x,sg*5.294,11.939),.024)
        g.cylinder(IRON,(x-.224,0,13.296),(x+.224,0,13.296),.174,24)
        g.cylinder(TRUSS,(x,-10.263,8.121),(x,10.263,8.121),.029,12)
    for y in [0,2.23,4.444,6.659,8.932]:
        for s in [-1,1]:
            if s==1 and not y:continue
            g.box(CREAM,(0,y*s,13.680-.0495*y*y),(2*D.half_top-.26,.201,.321))
            if y>8.:
                for j in range(-10,11):
                    g.box(TRUSS,(1.185*j,y*s,9.549),(.326,.317,.069))
                    g.box(('light','fff3de',2.21),(1.185*j,y*s,9.508),(.235,.219,.034))
    g.done('三铰拱 / 六榀与水平拉杆',where)
    g=Mesh()
    # Score panel on one end wall and a clock at the centre of the long gallery.
    rim=H-.596
    g.box(TRUSS,(rim,0,7.981),(.169,7.262,2.116))
    g.box(('282d2a',.428),(rim-.092,0,7.981),(.024,7.104,1.944))
    for j in range(12):
        g.box(('32372f',.45),(rim-.107,0,7.129+j*.155),(.009,7.032,.016))
    for j in [-1,1]:
        g.beam(IRON,(rim,j*3.114,8.716),(H-.466,j*3.114,8.911),.09)
    for s in [-1,1]:
        y=(B-.533)*s;m=MAROON
        g.cylinder(m,(0,y+s*.123,7.16),(0,y,7.16),.474,62)
        g.cylinder(('f0dfba',.445),(0,y,7.16),(0,y-s*.044,7.16),.429,62)
        for j in range(12):
            n=v(sin(j*pi/6),0,cos(j*pi/6))
            g.beam(m,v(0,y-s*.048,7.16)+n*.327,v(0,y-s*.048,7.16)+n*.398,.021,.018)
        for a,r in [(.875*tau,.276),(.5*tau,.373)]:
            x=v(0,y-s*(.051+r*.037),7.16)
            g.beam(TRUSS,x,x+v(-s*r*sin(a),0,r*cos(a)),.025,.023)
        for q in [-1,1]:
            g.box(ochre,(s*(H-.512),q*8.716,h+.549),(.111,2.753,1.099))
            g.box(TEAK,(s*(H-.512),q*8.716,h+.043),(.133,2.753,.089))
        for j in [-2,-1,1,2]:
            g.box(ochre,(j*b,s*(D.deep-.532),h+.389),(4.955,.123,.776))
            g.box(TEAK,(j*b,s*(D.deep-.531),h+.036),(4.94,.149,.074))
    g.done('钟与记分牌 / 场边护壁',where)



def westwall(where):
    """Service level below the court, exposed to the west. Inferred from the slope."""
    g=Mesh();coat=rendercoat(1)
    z=D.lower-3.106
    g.block(CONC,-H,H,-B,D.deep,z-.204,z)
    for s in [-1,1]:
        g.box(coat,(s*(H-.223),1.,(z-.01)/2),(.45,D.deep+B,z*-1))
    g.box(coat,(0.,-B,(z-.01)/2),(2*H,.431,z*-1))
    for x in [-2*D.bay,-D.bay,0,D.bay,2*D.bay]:
        for y in [-6.,-1.,4.,9.]:g.box(EDGE,(x,y,z*.5),(.531,.522,-z))
    wall=Mesh()
    holes=[]
    for i in range(-3,4):
        x=i*4.622;b=z if not i else z+.931
        holes.append((x-1.67,x+1.67,b,-.319))
        lights(wall,x-1.67,x+1.67,-D.deep+.12,b,-.319,4,dado=0 if i else .76,angle=-1.539 if i==0 else .0)
    o.panel(wall,coat,-H,H,-D.deep,z-.24,.024,holes,.441)
    g.join(wall,ORIGIN,rotz(pi))
    for k in [-1,1]:
        # Lower stairs under outer landing. Dry side stringers.
        for n in range(18):
            u=12.854-(n+1)*(5.329/18);zz=mix(z,D.lower,(n+1)/18)
            g.block(seal:=rendercoat(2),k*u,k*(u+5.329/18),11.441,13.251,zz-.216,zz)
            g.block(CONC,k*(u-.019),k*(u+5.329/18),11.427,13.266,zz-.024,zz)
        for y in [11.452,13.238]:
            g.beam(CONC,(12.866*k,y,z-.077),(7.444*k,y,D.lower-.12),.237,.243)
            g.cylinder(RAIL,(12.754*k,y,z+1.001),(7.52*k,y,D.lower+.943),.024)
            g.cylinder(RAIL,(12.797*k,y,D.lower+.925),(7.59*k,y,D.lower+.925),.029)
            for i in range(15):
                x=mix(7.591,12.795,i/14)*k
                g.cylinder(RAIL,(x,y,D.lower-.07),(x,y,D.lower+.91),.016,8)
        g.box(RAIL,(12.885*k,12.364,D.lower+.471),(.081,1.892,.968))
    # South-west grade. Two lower paths reach a central entrance landing.
    g.block(seal,-14.28,14.28,D.deep,20.929,z-.423,z)
    for s in [-1,1]:
        top=-.028
        for i in range(17):
            x0=mix(8.58,14.741,i/17);x1=mix(8.58,14.741,(i+1)/17);zz=mix(z,top,(i+1)/17)
            g.block(seal,x0*s,x1*s,18.529,20.772,z-.194,zz)
            g.block(CONC,(x0-.013)*s,x1*s,18.525,20.778,zz-.027,zz+.003)
        for y in [18.519,20.799]:
            g.beam(coat,(s*14.754,y,top+.453),(s*8.514,y,z+.435),.971,.268)
            g.beam(EDGE,(s*14.754,y,top+.971),(s*8.514,y,z+.953),.087,.317)
    g.done('坡下 / 下层健身空间与西侧入口',where)
def endterrace():
    g=Mesh();coat=rendercoat(1);cap=rendercoat(2);trim=rendercoat(3)
    # Looking north at the gallery. Open stair on the inside of each corner platform.
    b=6.518;l=20.693
    g.block(cap,-b,b,-l,-H,T-.219,T+.06)
    for i in range(18):
        x0=mix(-b,b,i/18);x1=mix(-b,b,(i+1)/18)
        for j in range(4):
            y0=mix(-l,-H,j/4);y1=mix(-l,-H,(j+1)/4)
            g.block(('tint','base_stone',.899+.044*((i+2*j+13)%4)),x0+.003,x1-.003,y0+.003,y1-.003,T+.055,T+.076)
    for z,m,w,h in [(T+.09,coat,.261,.18),(T+.588,SHADOW,.244,.083),(T+.656,cap,.309,.095),(T+.761,cap,.367,.114)]:
        g.box(m,(0,-l,z),(2*b,w,h))
    for i in range(78):
        g.box(cap,(mix(-b,b,i/77),-l,T+.37),(.079 if i%11 else .183,.167,.432))
    g.box(EDGE,(0,-l+.115,T-.091),(13.513,.522,.288))
    for x in [-4.39,0.,4.39]:
        carved(g,x-2.051,x+2.051,-l-.015,2.891)
    g.block(cap,-b,b,-l,-H,.0,D.lower)
    g.block(cap,-6.631,6.631,-22.35,-l,.165,D.lower)
    g.block(seal:=rendercoat(2),-b,b,-l-.335,-l,.0,D.lower*.5)
    # Return flights from lower vestibule to the upper platform along the sides.
    for s in [-1,1]:
        for x in [2.164,6.461]:
            g.box(coat,(x*s,-l+.226,(T-.07)/2),(.328,.491,T-.03))
        for i in range(13):
            dx=6.615+i*.283
            z=mix(D.lower,T+.058,(i+1)/24)
            g.block(seal,dx*s,(dx+.283)*s,-20.361,-18.447,z-.232,z)
            g.block(trim,dx*s,(dx+.291)*s,-20.378,-18.424,z-.033,z)
        h=mix(D.lower,T+.058,13/24)
        g.block(seal,10.291*s,12.17*s,-22.37,-18.44,h-.236,h)
        for i in range(11):
            dx=10.301-i*.301;z=mix(h,T+.058,(i+1)/11)
            g.block(seal,dx*s,(dx-.301)*s,-22.371,-20.473,z-.246,z)
            g.block(trim,dx*s,(dx-.313)*s,-22.386,-20.454,z-.032,z)
        g.block(seal,5.954*s,7.01*s,-22.428,-19.906,T-.311,T+.058)
        g.block(seal,6.301*s,6.652*s,-20.44,-18.271,.194,D.lower)
        g.beam(cap,(6.31*s,-20.417,D.lower+.632),(10.261*s,-20.417,h+.531),1.061,.164)
        g.beam(cap,(10.416*s,-22.377,h+.572),(6.854*s,-22.377,T+.58),1.153,.184)
    g.box(('25546e',.409),(6.992,-H-.178,T+.986),(.747,.052,.391))
    for j in range(2):
        for i in range(6):g.box(EDGE,(6.726+.101*i,-H-.21,T+.942+.101*j),(.054,.018,.047))
    g.cylinder(IRON,(6.992,-H-.158,T),(6.992,-H-.158,T+1.027),.026)
    return g
@lru_cache(None)
def hall(detail=0):
    where=asset('宋卿体育馆 / 1930年代主体与修缮后现状')
    ends=endwall();corner0=corner();terr=endterrace()
    # Four exterior roof decks are pierced by return stairs. The parapet continues around them.
    for s in [-1,1]:
        u=0. if s==-1 else pi
        sidewall(s==1).done('宋卿 / 回廊与入口 '+('东'if s<0 else '西'),where,ORIGIN,u,edge=.01)
        ends.done('宋卿 / 端厅排门',where,ORIGIN,u+pi/2,edge=.009)
        terr.done('宋卿 / 山墙下的小露台',where,ORIGIN,u+pi/2,edge=.009)
        for t in [-1,1]:
            # A mirror is applied to the mesh to avoid inverted instance normals at render time.
            h=Mesh();h.join(corner0)
            if t==-1:
                h.verts=[(-x,y,z) for x,y,z in h.verts]
                h.faces=[tuple(reversed(f))for f in h.faces]
            h.done('角楼 / 观景台',where,ORIGIN,u,edge=.008)
    westwall(where);court(where);roofset(where,detail)
    return where
