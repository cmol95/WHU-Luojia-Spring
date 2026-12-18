"""From the red track to the old Faculty. Stairs are made tread by tread.
Heights are from the shared bundle and are not survey elevations."""
from hallstone import *
from rubble import wall
X0=P.basex;Y1=-P.tread;Y2=-P.ramp
Z1=P.bases;Z0=P.under
FLY=Y1-P.landing
YP=-P.hip
RA=2.341
def p(s,x,y,z):return v(X0+x*s,y,z)
def mat(i):
    return ('tint','wetstone',(1.,.971,.923,1.066,1.007,1.112,.892,.99,1.062)[i%9])
def floor(g,pts,z0,z1,m='base_stone'):
    g.extrude(m,[v(t[0],t[1],z0)for t in pts],Z*(z1-z0))
def faceflight(g,a,b,k,n,base,h0=0.,edg=0.):
    """k is a vector across the flight. a-b is the outer string."""
    up=V(b)-V(a);step=(up-Z*up.z)/n
    for i in range(n):
        f=a+up*(i/n)+Z*(up.z/n);c=f+k
        lo=base
        g.extrude(wash(3),[f,c,c+step,f+step],-Z*max(.019,f.z-lo))
        g.extrude(mat(7*i+5),[f-step*.054,c-step*.054,c+step,f+step],-Z*.071)
        if i%4==2:g.beam(('827565',.58),f+Z*.001+step*.11,c+Z*.001+step*.11,.012,.005)
    for offset in (0.,1.):
        w=k*offset
        g.beam(wash(3),a+w-Z*.083,b+w-Z*.111,.218,.351)
    if edg:rail(g,a+Z*.061,b+Z*.061,edg,.245,.933,False)
def faces(s):
    # Shallow turn of both lower flights is visible from the field.
    bot=p(s,P.toe+4.21,YP-1.496,.002)
    lower=p(s,P.toe,YP-.53,Z0)
    elbow=p(s,P.lock,YP,Z0)
    a=p(s,4.773,YP+1.433,Z0)
    b=p(s,3.418,Y2,Z1)
    k=v(s*2.389,1.139)
    return bot,lower,elbow,a,b,k
def upper(g,rock,s,lod):
    bot=p(s,P.arm,FLY,Z1)
    top=p(s,P.west,FLY,D)
    k=Y*P.landing;out=s
    faceflight(g,bot,top,k,27,Z1-.066,edg=3)
    wall(g,rock,bot,top,Z1-.072,out=out,detail=lod)
    side=p(s,P.west+2.613,FLY,D)
    wall(g,rock,top,side,Z1-.071,out=out,detail=lod)
    wall(g,rock,side,side+k,Z1-.071,out=out,detail=lod)
    rail(g,top,side,1,.249,.942)
    rail(g,side,side+k,1,.254,.942)
    floor(g,[top,side,side+k,top+k],Z1-.101,D,mat(0))
    for a,b in ((-.411,-.319),(-.184,-.019)):
        g.beam(wash(2),side+Z*a,top+Z*a,.164,b-a)
        g.beam(wash(3),side+Z*a,side+k+Z*a,.171,b-a)
    # Shadowed opening under the outside of the upper walkway.
    g.beam(wash(7),bot+Z*.127,top+Z*.113,.329,.141)
    g.beam(wash(3),bot-Z*.074,top-Z*.071,.357,.109)
def lower(g,rock,s,lod):
    bot,lower,elbow,a,b,k=faces(s)
    k0=v(.485*s,2.327)
    # North edge of first flight, low landing, then the skew flight.
    faceflight(g,bot,lower,k0,13,-.102,edg=2)
    wall(g,rock,bot,lower,-.06,out=-s,detail=lod)
    rail(g,lower,elbow,2,.25,.974)
    wall(g,rock,lower,elbow,-.06,out=-s,detail=lod)
    wall(g,rock,elbow,a,-.06,out=-s,detail=lod)
    rail(g,elbow,a,1,.248,.958)
    for x,y in [(elbow,lower),(elbow,a),(bot,lower)]:
        g.beam(wash(3),x-Z*.071,y-Z*.071,.318,.186)
        g.beam(wash(2),x-Z*.201,y-Z*.201,.283,.083)
    # No stacked opaque boxes across the passage.
    v0=a+k;v1=b+k
    floor(g,[elbow,lower,lower+k0,v0,a],-.04,Z0,mat(2))
    faceflight(g,a,b,k,10,-.081)
    wall(g,rock,a,b,-.106,out=-s,detail=lod)
    wall(g,rock,a+k,b+k,Z0-.098,out=s,detail=lod)

    for w in [v(),k]:
        g.beam(wash(3),a+w+Z*.05,b+w+Z*.054,.192,.261)
        g.beam(wash(2),a+w+Z*.233,b+w+Z*.257,.208,.066)
        g.cylinder(AL,a+w+Z*.841,b+w+Z*.825,.043,13)
        for t in [0.,1.]:
            pos=a.lerp(b,t)+w
            g.box(wash(2),pos+Z*.367,(.227,.239,.992),atan2(k.y,k.x))
    wall(g,rock,p(s,RA+.358,Y2,Z1),b,-.052,out=s,detail=lod)
    rail(g,p(s,0,Y2+.014,Z1),b,3,.228,1.041)
    # Extruded side walls meet the broad landing and the curved terraces.
    j=p(s,21.922,Y2-.948,Z1)
    off=p(s,11.62,Y2+.518,Z1)
    for c,d in [(v1,off),(off,j)]:
        wall(g,rock,c,d,Z0-.041,out=s,detail=lod)
        g.beam(wash(3),c-Z*.058,d-Z*.058,.246,.139)
        g.beam(wash(2),c+Z*.007,d+Z*.007,.259,.037)
    aj=p(s,22.019,YP-2.647,Z0)
    ac=p(s,21.922,YP-.968,Z0)
    af=p(s,14.936,YP+.368,Z0)
    aj0=p(s,16.883,YP-1.749,0.)
    e0=lower+k0
    e1=bot+k0+Z*(Z0-bot.z)
    floor(g,[v0,e0,e1,ac,j,off,v1],.031,Z0,mat(5))

    wall(g,rock,e0,e1,-.068,out=s,detail=lod)
    wall(g,rock,e1,ac,-.067,out=s,detail=lod)
    for x,y in [(e0,e1),(e1,ac)]:
        g.beam(wash(2),x-Z*.019,y-Z*.019,.269,.145)
    # Setback next to the flight. The stone steps terminate at track height.
    floor(g,[b,v1,off,j,p(s,21.922,Y1,D),p(s,3.229,Y1,D)],-.054,Z1,'base_stone')
    for i in range(11):
        x=X0+s*mix(3.084,21.722,i/11)
        u=X0+s*mix(3.084,21.722,(i+1)/11)
        def front(xx):
            t=abs(xx-X0)
            return float(np.interp(t,[3.08,3.418,5.807,11.62,21.922],[Y2,Y2,v1.y,off.y,j.y]))+.083
        cuts=[x]+[X0+s*v for v in (3.418,5.807,11.62) if abs(x-X0)<v<abs(u-X0)]+[u]
        for a_,b_ in zip(cuts,cuts[1:]):
            floor(g,[(a_,front(a_)),(b_,front(b_)),(b_,-25.008),(a_,-25.008)],Z1-.072,Z1+.009,mat(i+4))
    for u in [4.914,8.701,11.872,15.762,20.07]:
        vmin=front(X0+s*u)+.06
        g.box(('928572',.492),(X0+s*u,(vmin-25.063)*.5,Z1+.012),(.029,-25.063-vmin,.006))
    for i in range(3):
        g.box(('73665a',.688),(X0+s*3.418,Y2+.088,.732+i*.779),(.32,.225,.06))
def tunnel(g):
    stone=wash(6);white=('e8dfd3',.576);wall=wash(5)
    rise=P.portal-.138
    def at(t,rad,z=.0):
        return v(X0+(RA+rad)*cos(t),Y2+z,.138+(rise+rad)*sin(t))
    for i in range(57):
        t=i*pi/57;u=(i+1)*pi/57;r=at(t,0);j=at(u,0)
        g.extrude(wall,[r,j,v(j.x,j.y,Z1-.111),v(r.x,r.y,Z1-.111)],Y*2.707)
        g.extrude(white,[at(t,0,-.057),at(u,0,-.057),at(u,.295,-.057),at(t,.295,-.057)],Y*.16)
    for s in [-1,1]:
        g.block(wall,X0+RA*s,X0+3.481*s,Y2+.036,Y2+2.748,-.091,Z1-.078)
        g.block(white,X0+RA*s,X0+(RA+.293)*s,Y2-.059,Y2+.113,-.04,.15)
    g.block(wall,X0-3.417,X0+3.417,Y2,-21.772,Z1-.16,Z1)
    g.block(wall,X0-3.416,X0+3.416,Y2+2.682,Y1+.206,-.029,Z1-.108)
    for i in range(5):
        g.block(wash(3),X0-3.46,X0+3.46,Y2-.064,Y2+.159,Z1-.396+.079*i,Z1-.316+.079*i)
    for j in range(9):
        for k in range(8):
            x=X0+(j-4)*.741;y=Y2+(k+.5)*.696
            g.box(mat(11*j+3*k),(x,y,Z1-.033),(.735,.691,.079))
    g.block(wash(3),X0-2.499,X0+2.477,Y2-.022,Y2+2.746,-.182,.004)
    # Studded red service door under the first landing, independent recessed reveals.
    for s in [-1,1]:
        g.block(('7e2723',.463),X0+.009*s,X0+2.351*s,Y2+.993,Y2+1.054,-.12,2.418)
        for i in range(8):
            x=X0+s*(.177+.278*i)
            g.box(('501f1b',.561),(x-s*.134,Y2+.988,1.227),(.014,.031,2.485))
            for j in range(7):g.ball(BRASS,(x,Y2+.944,.247+.294*j),(.041,.041,.041),8,5)
        g.block(wash(2),X0+1.207*s,X0+1.544*s,Y2+.825,Y2+1.049,-.029,2.411)
        for j in range(7):
            g.box(('37312d',.641),(X0+1.37*s,Y2+.822,.321+j*.271),(.177,.015,.199))
        g.ring(BRASS,(X0+s*.151,Y2+.848,1.123),Y,.083,.013,19,7)
        g.box(BRASS,(X0+.153*s,Y2+.938,1.204),(.123,.179,.071))
def terraces(where,lod):
    g=Mesh();rock=Mesh()
    wall(g,rock,p(-1,24.,Y1,D),p(1,24.,Y1,D),Z1-.12,detail=lod)
    rail(g,p(-1,P.west,Y1+.102,D),p(1,P.west,Y1+.102,D),10,.262,.958)
    for z,h,d in [(D-.111,.16,.372),(D-.262,.106,.301),(D-.431,.052,.178)]:
        g.box(wash(3),(X0,Y1,z),(47.977,d,h))
    for s in [-1,1]:
        rail(g,p(s,P.west+2.613,Y1+.102,D),p(s,24.,Y1+.102,D),4,.269,.941)
        lower(g,rock,s,lod);upper(g,rock,s,lod)
    tunnel(g)
    g.box(wash(6),(X0-4.105,Y1-.087,5.981),(.637,.109,.79))
    for j in range(9):
        g.box(('685e52',.611),(X0-4.096,Y1-.144,6.196-j*.057),(.387+.032*cos(7*j),.015,.016))
    g.done('主入口 / 低券红门、双折石阶及高平台',where,edge=.005 if not lod else 0)
    if rock.verts:rock.done('主入口 / 逐块切分的毛石、留缝及受潮带',where)

def precinct(where,lod):
    g=Mesh();rock=Mesh()
    # Campus road behind the headwall. Tarmac sits below both pavements.
    g.block('road',-104.222,106.113,-19.313,-10.725,D-.341,D-.124)
    g.block('base_stone',-104.11,106.114,Y1,-19.197,D-.543,D-.006)
    g.block('base_stone',-104.11,106.114,-10.836,-8.814,D-.316,D-.042)
    g.block('dampbase',-102.729,105.408,-19.472,-10.575,D-1.35,D-.321)
    g.block('wetstone',-B-.614,B+.614,-8.889,F+.403,D-.354,D-.008)
    stone=('b5aaa1',.592)
    for x in range(-100,99,6):
        g.box(('cdb186',.616),(x+1.532,-15.022,D-.121),(3.062,.107,.003))
    for y in [-19.211,-10.826]:
        for i in range(-98,98):g.box(mat(i+4),(i+.498,y,D-.107),(.991,.197,.22))
        g.box(('e4d7c9',.468),(0,y+.237*(-1 if y>-15 else 1),D-.121),(198.549,.101,.004))
    for x in [-32.131,32.297]:
        for i in range(10):
            y=-18.629+.806*i
            g.box(('e8e5db',.674),(x,y,D-.12),(3.939,.444,.003))
    for j in range(6):
        y=Y1+.203+j*.413
        for i in range(-61,61):
            x=.823*(i+.5*(j%2));g.box(mat(i*2-j),(x,y,D-.043),(.818,.41,.088))
    for j in range(3):
        y=-10.441+j*.643
        for i in range(-58,59):
            x=.928*(i+.5*(j%2));g.box(mat(i*3-j),(x,y,D-.037),(.924,.641,.073))
    g.box(('a0835e',.639),(0.,-20.372,D+.003),(139.631,.248,.006))
    for j in range(4):
        g.box(('b79872',.66),(0.,-20.462+.059*j,D+.009),(139.574,.029,.009))
    # North face of the two side courts. Narrow walks climb either side.
    for s in [-1,1]:
        g.block('base_stone',s*14.215,s*42.363,-9.526,46.47,D-.128,H-.031)
        wall(g,rock,v(s*14.143,-9.541,H),v(s*42.381,-9.541,H),D-.031,out=s,detail=lod,step=.266)
        g.block(wash(2),s*14.103,s*42.51,-9.651,-9.201,H-.204,H)
        g.block(wash(5),s*13.693,s*14.262,-3.668,C+DEP,D-.106,H-.004)
        g.block('wetstone',s*13.726,s*42.5,-9.431,46.744,H-.218,H-.002)
        for u0,u1 in [(14.586,31.952),(37.132,42.194)]:
            rail(g,v(s*u0,-9.266,H),v(s*u1,-9.266,H),round((u1-u0)/2.4),.202,.814,False,False)
        x=s*43.441
        for j in range(18):
            y=-10.505+j*.288;z=mix(D,H,(j+1)/18)
            g.box('step',(x,y+.141,z-.122),(2.049,.297,.246))
            g.box('riser',(x,y+.163,(D+z-.08)*.5),(2.049,.281,z-D+.076))
        for dx in [-.989,.989]:
            a=v(x+dx,-10.514,D+.111);b=v(x+dx,-5.317,H)
            g.beam(wash(3),a,b,.162,.247)
            g.cylinder(SILVER,a+Z*.812,b+Z*.812,.036,12)
            for i in range(5):
                pos=a.lerp(b,i/4)
                g.cylinder(SILVER,pos-Z*.031,pos+Z*.81,.022,9)
        g.block('base_stone',s*42.375,s*44.468,-5.352,52.479,D-.132,H-.011)
        g.block('road',s*44.466,s*88.012,-5.371,56.349,D-.658,H-.12)
        # A brick spine crosses the courts under both sets of steps.
        g.block(('aa826b',.66),14.928*s,42.944*s,16.385,21.369,H-.129,H+.013)
        for y in (16.428,18.401,19.234,21.311):
            g.box(stone,(s*28.881,y,H+.015),(28.142,.171,.021))
        for i in range(44):
            x=(14.968+.629*i)*s
            g.box(('84675a',.632),(x,18.895,H+.014),(.017,4.778,.007))
        for y0,y1 in [(-8.971,-4.127),(-2.426,16.189),(21.544,31.548)]:
            x0,x1=(15.1,30.786) if y0<-4 else (16.991,25.129)
            g.block('moss',s*x0,s*x1,y0,y1,H-.17,H+.11)
            for x in [x0,x1]:g.block('limestone',s*x-.052,s*x+.052,y0,y1,H-.042,H+.148)
            for y in [y0,y1]:g.block('limestone',s*x0,s*x1,y-.054,y+.054,H-.058,H+.157)
    g.block('base_stone',-43.88,43.87,C+DEP-.128,52.64,D-.244,H-.031)
    g.block('wetstone',-12.95,12.95,-9.316,-2.685,D-.126,D-.002)
    g.block('road',-106.501,109.214,52.578,60.941,D-.11,H-.087)
    for i in range(27):
        x=(i-13)*.619
        g.box(('bba491',.601),(x,-9.831,D+.005),(.614,1.102,.011))
    g.done('珞珈山路 / 斑马线、两侧人行道与前院',where)
    if rock.verts:rock.done('楼前下沿 / 护坡石',where)
