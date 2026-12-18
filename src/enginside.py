"""Working staircases around the five-level light well. Plan of rooms inferred.
The floor below the entrance lobby can be reached directly from the campus road.
"""
from hallstone import *
import cine
LEVELS=[D,H,H+P.beam-.058,H+P.transom-.079,CORN-.011]
def flight(g,x,k,z0,z1,y0,y1):
    w=1.364
    n=round((z1-z0)/.317)
    half=(z1-z0)*.5;run=n*.289
    coat=wash(3)
    for j in [0,1]:
        delta=half/n
        y=y0 if not j else y0+run
        t=1-2*j
        a=x-t*k*(w*.5+.078)
        for i in range(n):
            x0=y+.289*i*t;z=z0+j*half+(i+1)*delta
            g.block(coat,a-w*.5,a+w*.5,x0,x0+.289*t,z-.226,z-.028)
            g.block('base_stone',a-w*.5,a+w*.5,x0-.018*t,x0+.29*t,z-.033,z)
            g.box(RAIL,(a,x0+.031*t,z-.001),(w,.021,.005))
        for side in (-1,1):
            b=a+side*(w*.5-.041)
            g.beam(coat,(b,y,z0+j*half-.014),(b,y+run*t,z0+(j+1)*half-.117),.119,.28)
            g.cylinder(RAIL,(b,y,z0+j*half+.941),(b,y+run*t,z0+(j+1)*half+.941),.044,13)
            for i in range(n):
                y1a=y+.289*(i+.581)*t;z=z0+j*half+delta*(i+1)
                g.cylinder(METAL,(b,y1a,z-.092),(b,y1a,z+.876),.017,9)
    g.block(coat,x-w-.129,x+w+.129,y0+run,y1,z0+half-.201,z0+half)
    # A genuinely open well, slab edges guarded all the way around.
    for s in [-1,1]:
        x0=x+s*1.453
        g.cylinder(RAIL,(x0,y0,z1+.951),(x0,y1,z1+.951),.047,11)
        for y in np.linspace(y0,y1,27):
            g.cylinder(METAL,(x0,y,z1-.065),(x0,y,z1+.932),.016,9)
    rail(g,(x-1.486,y1,z1),(x+1.486,y1,z1),2,.164,1.003,False)
def slab(g,z,ground=False,full=False):
    # One large front circulation aisle and its opposite return.
    # Two symmetric 3.0 x 5.93 m stair openings, central court on the entrance level.
    m=wash(4);stone=('c4b8a3',.428)
    def floor(x0,x1,y0,y1):
        if x1-x0<.005 or y1-y0<.005:return
        g.block(m,x0,x1,C+y0,C+y1,z-.281,z-.021)
        g.block(stone,x0,x1,C+y0,C+y1,z-.023,z)
    if ground:
        floor(-B,B,-DEP,DEP);return
    w=4.693
    for s in [-1,1]:
        floor(-B,B,min(s*DEP,s*w),max(s*DEP,s*w))
        x0=9.567
        a=x0-1.439;b=x0+1.439
        def strip(u,v0,y0,y1):floor(min(s*u,s*v0),max(s*u,s*v0),y0,y1)
        strip(w,a,-w,w)
        strip(a,b,-w,-2.786);strip(a,b,3.268,w)
        strip(b,B,-w,w)
        if not full:
            rail(g,(s*w,C-w,z),(s*w,C+w,z),5,.207,1.002,True)
            rail(g,(-w,C+s*w,z),(w,C+s*w,z),5,.207,1.002,True,omit_ends=True)
    if full:
        floor(-w,w,-w,w)
        for r in [2.973,3.138,3.237]:
            g.ring(EDGE,(0,C,z+.002),Z,r,.017,112,6)
        for i in range(-4,5):
            for j in [-1,1]:
                x=i*.872
                g.box(TRIM,(x,C+7.836*j,z+.002),(.009,6.06,.005))
def rooms(g,z,ceil0,side,upper):
    """Simple offices around the central passage; keep the approach to stairs free."""
    wall=wash(4)
    for s in [-1,1]:
        off=C+side*7.316
        w=4.067;d=DEP-7.316
        x=8.048*s
        part=Mesh()
        opening=.621
        o.panel(part,wall,-w,w,0.,z,ceil0,[(-opening,opening,z,z+2.416)],.196)
        for a in [-1,1]:
            part.block(wall,a*w-.093,a*w+.093,.0,d-.36,z,ceil0)
            part.box(HARVEST,(a*(opening-.04),.069,z+1.216),(.081,.232,2.439))
            part.box(RAIL,(a*(w-.151),d*.5,z+.104),(.063,d-.85,.198))
        part.box(HARVEST,(0,.069,z+2.412),(2*opening+.107,.232,.112))
        panel_door(part,0,.098,z+.024,1.097,2.301,s,upper,True)
        for u in [-1,1]:
            xx=u*1.936;yy=d-2.078
            part.box(FLOOR,(xx,yy,z+.774),(2.126,.833,.074))
            for dx in [-.917,.917]:
                part.box(RAIL,(xx+dx,yy,z+.363),(.052,.674,.755))
            part.box(METAL,(xx,yy+.101,z+.959),(.066,.114,.318))
            part.box(SASH,(xx,yy+.124,z+1.162),(.623,.07,.381))
            part.box(RAIL,(xx,yy-.697,z+.469),(.534,.464,.056))
            part.box(HARVEST,(xx,yy-.893,z+.742),(.533,.063,.56))
            for m in [-1,1]:
                for n in [-1,1]:part.box(METAL,(xx+.191*m,yy-.702+n*.194,z+.23),(.036,.036,.463))
        g.join(part,v(x,off),rotz(pi if side<0 else 0))
def inside(detail):
    g=Mesh()
    # North archive entrance and outer foundation enclosure.
    o.panel(g,wash(4),-B,B,F,D-.143,H-.076,[(-1.717,1.717,D,D+2.4)],.419)
    for s in [-1,1]:
        g.block(wash(4),B*s,(B-.353)*s,F,C+DEP,D-.294,H-.212)
        g.block(wash(4),2.38*s,2.716*s,Y0,F+.091,D-.129,H-.211)
        g.block(wash(3),2.602*s,B*s,-2.224,F,D-.323,H-.142)
    g.block(wash(4),-B,B,C+DEP-.354,C+DEP,D-.104,H-.073)
    g.block('base_stone',-2.529,2.529,Y0,F+.009,D-.217,D)
    for i,z in enumerate(LEVELS):
        z1=LEVELS[i+1] if i<4 else E-.286
        slab(g,z,i==0,i==1)
        if i>0:
            for j in [-1,1]:
                flight(g,j*9.567,j,LEVELS[i-1],z,C-2.786,C+3.268)
        if i==4:
            for j in (-1,1):
                y=C-2.821;xx=j*9.567
                # The inside half of the opening has no next flight at roof level.
                for a,b in [(v(xx-j*1.463,y,z),v(xx+j*.118,y,z))]:
                    g.cylinder(RAIL,a+Z*1.046,b+Z*1.046,.046,13)
                    g.cylinder(RAIL,b+Z*1.046,b+Y*.035+Z*.941,.046,13)
                    g.cylinder(METAL,a+Z*.214,b+Z*.214,.026,9)
                    n=round((b-a).length/.146)
                    for k in range(n+1):
                        c=a.lerp(b,k/n)
                        g.cylinder(METAL,c-Z*.09,c+Z*1.042,.023 if k%5==0 else .015,8)
        if i>0 and not detail:
            for j in [-1,1]:
                if i<4:rooms(g,z,z1-.24,j,i%2==1)
        # Four piers at the corners of the void and eight intermediate bays.
        for u in (-1,1):
            for w in (-1,1):
                for x,y in [(5.059,5.03),(7.263,5.03),(5.059,10.11)]:
                    if y>8 and i and i<4:continue
                    c=v(x*u,C+y*w,z)
                    g.cylinder(wash(3),c,c+Z*.271,.417,8)
                    g.cylinder(wash(4),c+Z*.227,c+Z*(z1-z-.434),.303,16,.281)
                    g.cylinder(wash(2),c+Z*(z1-z-.494),c+Z*(z1-z-.264),.314,8,.464)
        if i>1:
            for j in [-1,1]:
                g.box(wash(3),(j*4.81,C,z-.32),(.487,10.337,.258))
                g.box(wash(3),(0,C+j*4.81,z-.32),(10.337,.49,.258))
    return g
def lamps(where):
    g=Mesh()
    for k,z in enumerate(LEVELS):
        for j in [-1,1]:
            z0=(LEVELS[k+1] if k<4 else E-.083)-.413;x=0.;y=C+j*8.119
            g.cylinder(BRASS,(x,y,z0-.091),(x,y,z0+.171),.327,24)
            g.cylinder(('light','fff1d3',2.075),(x,y,z0-.127),(x,y,z0-.088),.289,24)
            cine.light('工学院 / 过厅','AREA',point(x,y,z0-.143),'fff1d8',23.44,.582,look=point(x,y,z),where=where)
    cine.light('天井 / 高窗散射','AREA',point(0,C,QTOP-5.861),'fffbeb',179.4,7.641,look=point(0,C,H),where=where)
    g.done('厅内 / 吸顶灯',where,ORG,AZ)
