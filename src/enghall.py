"""The former College of Engineering. Windows project as glazed bays. The
roof encloses the light well, with a continuous exterior terrace below it."""
from hallstone import *
import engroof
RIDGE=H+P.sat_ridge
def bay(g,k,y,style=0,lod=0):
    """Three vertical windows either side of a panelled entrance, with narrow side returns."""
    cover=wash(2);metal=AL;trim=wash(3)
    a=min(k*J,k*K);b=max(k*J,k*K)
    front=y-P.bay;z0=H+P.sill;z1=H+P.cornice
    g.block(wash(5),a,b,front,y+.164,H-.141,z0+.03)
    g.block(trim,a-.053,b+.057,front-.049,y+.189,z0-.075,z0+.054)
    for j in range(3):g.box(wash(3),((a+b)*.5,front-.006,H+(j+1)*.519),(b-a,.009,.011))
    for z in (z0,H+P.beam,H+P.transom,z1):
        deep=.106 if z<z1 else .197
        g.block(trim,a-.064,b+.066,front-.111,y+.264,z-deep,z+.041)
        g.box(metal,((a+b)/2,front-.08,z+.027),(b-a+.113,.217,.052))
        if not lod:
            for i in range(19):g.box(SASH,(mix(a,b,(i+.48)/19),front-.113,z-.064),(.009,.052,.026))
    for i in range(4):
        x=mix(a+.064,b-.063,i/3)
        g.block(cover,x-.107,x+.107,front-.078,front+.091,z0,z1-.053)
        g.box(metal,(x,front-.083,(z1+z0)*.5),(.172,.039,z1-z0))
        if not lod:
            for s in [-1,1]:g.box(wash(3),(x+s*.08,front-.108,(z0+z1)*.5),(.018,.019,z1-z0-.103))
    for j,(low,high,n) in enumerate([(z0,H+P.beam,3),(H+P.beam,H+P.transom,5),(H+P.transom,z1,4)]):
        start=low+.046;end=high-(.19 if j==2 else .126)
        for i in range(3):
            x=mix(a+.066,b-.067,(i+.5)/3)
            w=(b-a-.133)/3-.172
            frame(g,x,front+.007,start,end,w,4 if i==1 else 3,n,mat=SASH,pane=[2,0,4][(i+j+k+style)%3],
                  width=.034,depth=.084,seed=i+j*7+21+k,sill=False)
            if j==1 and not lod:
                o.framed(g,METAL,(x,front-.07,(start+end)*.5),(w*.576,(end-start)*.612),.023,.042)
            if j==0 and (i+k)%3==1:
                for m in range(4):
                    g.cylinder(IRON,(x-w*.5,front-.116,start+.128+m*.107),(x+w*.5,front-.116,start+.128+m*.107),.009,6)
        for x,side in [(a,-1),(b,1)]:
            part=Mesh();frame(part,0,0,start,end,P.bay-.109,2,n,mat=SASH,pane=2,width=.038,sill=False)
            g.join(part,v(x+.006*side,(front+y)*.5),rotz(side*pi/2))
    # A narrow sheet-metal cap over each bay.
    g.block(('605d5b',.471,.354),a-.071,b+.071,front-.157,y+.103,z1+.039,z1+.131)
    for u in np.linspace(.04,.96,9):
        x=mix(a,b,u)
        g.box(SILVER,(x,(front+y)/2,z1+.145),(.022,P.bay+.286,.042))
def plaque(g,y,h):
    a=J-.086
    g.block(wash(2),-a,a,y-.219,y+.166,h-1.171,h+1.214)
    o.framed(g,wash(3),(0,y-.254,h),(2*a+.062,2.565),.081,.094)
    o.framed(g,wash(3),(0,y-.25,h),(2*a-.622,1.997),.044,.084)
    # Continuous meander across four sides of the tablet.
    for side in [-1,1]:
        for j in range(22):
            x=mix(-a+.226,a-.226,(j+.5)/22)
            for u,v0 in [(-.071,.062),(.077,.052),(0,-.021)]:g.box(wash(3),(x+u,y-.266,h+side*(1.112+v0)),(.022,.083,.111))
            g.box(wash(3),(x,y-.265,h+side*1.173),(.186,.083,.023))
            g.box(wash(3),(x-.041,y-.265,h+side*1.053),(.099,.083,.021))
        for j in range(7):
            z=h+(j-3)*.277
            o.framed(g,wash(3),(side*(a-.186),y-.267,z),(.148,.171),.023,.083)
            g.box(wash(3),(side*(a-.186),y-.271,z),(.049,.087,.054))
def door(g,y):
    h=H+P.lobby
    # Subtle cream door surround, layered architrave and small Ionic-like capitals.
    for k in [-1,1]:
        x=k*(DOOR+.264)
        for u in [-.165,.163]:
            g.cylinder(wash(2),(x+u,y-.281,H+.283),(x+u,y-.281,h+.101),.144,18,.123)
            g.lathe(wash(3),(x+u,y-.281,h-.188),[(.128,0),(.184,.064),(.217,.095),(.181,.182),(.221,.234)],17)
            o.crown_scroll(g,x+u,y-.489,h-.01,.105,k,wash(2))
        g.box(wash(3),(x,y-.245,H+.183),(.681,.582,.366))
        o.step_mould(g,(x,y-.235,H+.354),.669,.149,.52,wash(2))
        g.box(wash(3),(x,y-.214,h+.11),(.694,.527,.117))
    g.block(wash(2),-DOOR-.145,DOOR+.145,y-.278,y+.362,H+2.781,H+2.954)
    g.block(METAL,-DOOR-.096,DOOR+.096,y-.3,y+.244,H+2.925,H+2.989)
    for k in [-1,1]:
        for i in (0,1):
            s=k*DOOR*(.25+.5*i)
            panel_door(g,s,y-.149,H+.017,DOOR*.5-.012,2.719,k,i==0,True)
    frame(g,0,y-.085,H+2.983,h-.053,DOOR*2,6,7,mat=METAL,width=.051,pane=3,sill=False)
    for i in range(3):
        for j in range(6):
            z=H+3.639+1.199*i;x=mix(-DOOR,DOOR,(j+.5)/6)
            for s in (-1,1):g.beam(SILVER,(x-.28,y-.172,z-.443*s),(x+.28,y-.172,z+.443*s),.017)
            g.ring(TRIM,(x,y-.19,z),Y,.146,.016,12,6)
    plaque(g,y,H+P.plaque)
def elevation(width,center=False,front=False,side=0,lod=0):
    g=Mesh();m=wash(0);e=wash(3);inside=wash(4);y=0.
    holes=[]
    for k in [-1,1]:holes.append((min(k*J,k*K),max(k*J,k*K),H+P.sill,H+P.cornice))
    if center:holes.append((-DOOR,DOOR,H,H+P.lobby))
    else:
        for y0,y1 in [(P.sill,P.beam-.41),(P.beam+.479,P.transom-.45),(P.transom+.32,P.cornice-.097)]:
            holes.append((-.691,.691,H+y0,H+y1))
            frame(g,0,.114,H+y0,H+y1,1.382,2,3,pane=2)
    # Small reveal into the upper balcony. Light reaches the room through the bay.
    o.panel(g,m,-width,width,0,H-.357,CORN+.014,holes,.542)
    o.panel(g,inside,-width+.429,width-.429,.511,H-.138,CORN,holes,.099)
    for z0 in [H+P.beam,H+P.transom]:
        for x0,x1 in [(-width,-K),(K,width)]:
            g.block(e,x0,x1,-.009,.131,z0-.019,z0+.019)
    for k in [-1,1]:
        bay(g,k,y,side,lod)
        # Drain eyes at the bases of the projecting windows.
        for x0 in [J+.197,K-.194]:
            x=k*x0
            g.cylinder(METAL,(x,-P.bay-.006,H+.133),(x,-P.bay-.037,H+.133),.056)
    if center:door(g,y)
    return g
def fascia(g):
    # Soft bevels on the square at the level of the gallery balustrade.
    m=wash(1)
    outline=[(B+.058,DEP+.058,.372,CORN-.07),(B-.971,DEP-.971,.923,CORN+.716),
        (B-1.21,DEP-1.21,1.016,CORN+.752),(B-1.27,DEP-1.27,1.186,CORN+1.427)]
    rings=[octo(0,C,x0,y0,k,z) for x0,y0,k,z in outline]
    g.grid(m,rings,True,False)
    seal(g,wash(3),0,C,B-1.112,DEP-1.112,.927,CORN+.002,1.45,(11.382,10.938,.18))
    for j in range(4):
        a=j*pi/2;part=Mesh();w,depth=(B,DEP) if j%2==0 else (DEP,B)
        n=7;x0=w-3.158;y=.592;z0=CORN+1.21;top=E-.498
        for l in range(n):
            x=mix(-x0,x0,(l+.5)/n);gap=2*x0/n
            frame(part,x,2.134,z0+.036,top,gap-.231,4,3,mat=SASH,pane=3,sill=False)
        for l in range(n+1):
            x=mix(-x0,x0,l/n)
            part.box(wash(2),(x,1.944,(top+z0)*.5),(.312,.57,top-z0+.221))
            part.box(m,(x,1.643,CORN+.562),(.231,.503,.181))
            roofs.dougong(part,(x,1.839,E-1.152),0,.862,wash(3))
        for s in [-1,1]:
            part.block(m,s*(x0+.079),s*(w-1.587),1.852,2.396,z0,top+.044)
        # Raised stone sill cantilevers beyond the arcade. The metal frames
        # belong to the recessed gallery, separated by a deep shadow line.
        sill=CORN+1.764
        for yy,d,dz,h0,ma in [(.884,1.423,1.348,.322,wash(1)),(.541,1.472,1.527,.126,wash(3)),(.495,1.49,1.636,.128,wash(2))]:
            part.block(ma,-w+1.619,w-1.619,yy,yy+d,CORN+dz,CORN+dz+h0)
        for k in range(8):
            xx=mix(-x0,x0,k/7)
            part.block(wash(2),xx-.134,xx+.134,.508,1.451,CORN+.844,sill+.024)
        rail(part,(-x0,y,sill),(x0,y,sill),7,.237,1.254,True)
        for s in [-1,1]:
            rail(part,(s*x0,y,sill),(s*(w-1.788),y,sill),1,.206,1.185,False,omit_ends=True)
            if j%2==0:rail(part,(s*(w-1.788),y,sill),(s*(w-.592),1.788,sill),1,.193,1.18,False)
            pa=[(s*(w-2.08),.473,CORN+1.484),(s*(w-1.624),.471,CORN+1.484),
                 (s*(w-.47),1.633,CORN+1.484),(s*(w-.473),2.08,CORN+1.484),(s*(w-2.081),2.081,CORN+1.484)]
            if j%2==0:part.extrude(wash(2),pa,Z*.279)
        part.box(wash(3),(0,2.091,top+.132),(2*w-3.017,.793,.273))
        for i in range(22):
            x=mix(-x0-.91,x0+.91,i/21)
            part.box(wash(2),(x,1.414,E-.369),(.234,.721,.178))
        g.join(part,v(0,C,0)+rotz(a)@v(0,-depth,0),rotz(a))
    # Square roof deck with opening right through to the glass cap.
    seal(g,m,0,C,B-1.03,DEP-1.03,.374,E-.376,.241,(8.247,8.247,.119))
    seal(g,wash(3),0,C,B-1.059,DEP-1.059,.367,E-.232,.357,(8.171,8.171,.083))
    seal(g,wash(1),0,C,8.385,8.385,.047,E-.214,TOP-1.151-(E-.214),(8.101,8.101,.08))
    for x in [-1,1]:
        for y in [-1,1]:
            g.box(m,(x*(B-2.056),C+y*(DEP-2.049),.5*(E+CORN+1.153)),(.951,.931,E-CORN-1.335))
def skin(lod):
    g=Mesh()
    for j in range(4):
        angle=j*pi/2
        width,dep=(B,DEP) if j%2==0 else (DEP-.271,B)
        g.join(elevation(width,j in (0,2),j==0,j,lod),v(0,C,0)+rotz(angle)@v(0,-dep,0),rotz(angle))
    fascia(g)
    return g
def marks(where):
    import school_mark
    # Paint faces the track and the hillside. The third glyph is smaller on the actual plaque.
    for side in (-1,1):
        centres=[(-x*side,C+side*(DEP+.2175),H+P.plaque+.028+dz)
                 for x,dz in zip((-1.876,-.658,.648,1.818),(.014,.003,.024,-.009))]
        school_mark.sign(where,'行政楼 / 立体校名'+('北' if side<0 else '南'),centres,
                         (1.097,1.055,.571,1.016),('a32419',.358,.21),0 if side<0 else pi,.081)
