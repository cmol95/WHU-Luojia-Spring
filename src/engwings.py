"""Four corner wings of the original College of Engineering.
The gables face the field. Width, front setbacks and ridge follow adm08 and adm06.
Interior finish and cross-wing rhythm are estimates, grouped separately from the hall."""
from hallstone import *
WX=P.sx-.893
WY=P.sy-1.509
APRON=H+1.108
EY=H+P.satellite_z
WY2=34.687
PORT=('64322b',.453)
def facade(g,width,front=True,rear=False,link=False):
    stone=wash(0);cap=wash(2);base=wash(5)
    openings=[]
    z1=EY-.612
    # Two narrow flanking lights on the end walls. A pair of red doors with
    # a glazed overlight recessed in a tall stone surround in the centre.
    if front:
        openings.append((-1.034,1.034,APRON,APRON+4.638))
        for s in [-1,1]:
            panel_door(g,s*.505,.205,APRON+.008,.995,2.612,s,False,True)
            frame(g,s*.509,.187,APRON+2.636,APRON+4.641,1.008,2,4,PORT,4,.072,.135,sill=False)
            for x0,x1,y0,zb,zt,mat in [(1.034,1.376,-.188,APRON-.031,APRON+4.914,cap),(1.342,1.764,-.082,APRON-.313,APRON+5.303,stone),(1.711,1.839,-.114,APRON-.554,EY-.584,base)]:
                g.block(mat,s*x0,s*x1,y0,.021,zb,zt)
            g.block(cap,s*1.117,s*1.257,-.264,-.121,APRON+.028,APRON+4.802)
        g.box(PORT,(0,.155,APRON+2.628),(2.137,.243,.151))
        g.box(cap,(0,-.064,APRON+4.853),(2.744,.342,.409))
        g.box(base,(0,-.037,APRON+5.086),(2.978,.452,.071))
        win=[-4.304,4.304];w=.962
        # H to a raised entrance. No false step above the threshold.
        g.block(base,-1.499,1.499,-.475,.38,H-.08,APRON)
        for i in range(7):
            y=-2.343+i*.269;top=mix(H,APRON,(i+1)/7)
            g.block(wash(3),-1.43,1.43,y,y+.273,H-.019,top)
            g.block(cap,-1.43,1.43,y-.025,y+.255,top-.041,top+.002)
        for s in [-1,1]:
            a=v(s*1.468,-2.29,H+.116);b=v(s*1.468,-.469,APRON)
            g.beam(wash(3),a,b,.224,.341)
            for p in [a,b]:g.box(wash(3),p+Z*.239,(.225,.225,.828))
            g.cylinder(IRON,a+Z*.732,b+Z*.732,.037,9)
            for p in [a,b]:g.cylinder(IRON,p+Z*.523,p+Z*.732,.041,9)
    else:
        win=[i*3.074 for i in range(-3,4)]
        w=1.717
        if link:
            win=[u for u in win if u< -1.];openings.append((.691,9.671,H,H+7.286))
    for i,x in enumerate(win):
        z=APRON+.937;t=APRON+4.398
        openings.append((x-w*.5,x+w*.5,z,t))
        frame(g,x,.161,z,t,w,2 if front else 3,6,SASH,4,.062,.117,i+97)
        if not front:
            openings.append((x-w*.5,x+w*.5,H+.141,APRON-.226))
            frame(g,x,.133,H+.141,APRON-.226,w,3,2,SASH,2,.049,.118,i+6)
            g.box(base,(x,-.058,t+.136),(w+.117,.214,.159))
    o.panel(g,stone,-width,width,.0,H-.108,EY+.061,openings,.401)
    o.panel(g,base,-width,width,-.106,H-.131,APRON+.103,openings,.118)
    for s in [-1,1]:g.box(stone,(s*(width-.173),-.061,(APRON+z1)*.5),(.347,.188,z1-APRON))
    for z,cover,d,mat in [(z1-.211,.068,.11,base),(z1-.137,.22,.157,cap),(z1+.017,.181,.284,base),(EY-.347,.318,.172,stone),(EY-.172,.391,.196,cap)]:
        g.block(mat,-width-cover,width+cover,-cover,.031,z,z+d)
    # Dark rectangular vents just under the eaves.
    for i in range(3 if front else 5):
        x0=4.21*(i-(1 if front else 2))
        g.box(IRON,(x0,-.203,z1+.174),(2.709,.033,.197))
        for k in range(15):g.box(TRIM,(x0+(k-7)*.178,-.228,z1+.167),(.021,.038,.214))
def wing(join=0):
    g=Mesh()
    for j in range(4):
        wall=Mesh()
        facade(wall,WY if j%2 else WX,not j%2,j==2,j==join and join>0)
        r=rotz(j*pi*.5)
        if j==3 and join==3:
            # inner side of the west wing has its connection on local -X
            g.join(wall,r@v(0,-WX),r.to_matrix()@Matrix.Diagonal((-1.,1.,1.)))
        else:g.join(wall,r@v(0,-WX if j%2 else -WY),r)
    for z in (APRON,EY-.216):
        g.block(wash(4),-WX+.183,WX-.183,-WY+.244,WY-.244,z-.177,z-.003)
    for s in [-1,1]:
        o.panel(g,wash(4),-WX+.256,WX-.256,s*5.871,APRON,EY-.1,[(-1.09,1.09,APRON,APRON+3.158)],.203)
        for k in range(4):
            g.box(HARVEST,(s*4.013,k*2.439-3.956,APRON+.749),(3.466,.753,.127))
            for j in [-1,1]:
                g.box(EDGE,(s*4.013+j*1.368,k*2.439-3.956,APRON+.354),(.174,.637,.716))
        for t in [-1,1]:
            g.cylinder(SASH,(s*(WX+.041),t*(WY-.418),H),(s*(WX+.041),t*(WY-.418),EY),.068,9)
    return g
def cross(g,lod):
    a=A-WX+.346;y=40.804;d=5.433
    # Balcony runs the distance between the rear wings. Main roof is taller here.
    for z in [H,APRON,EY-.676]:
        if z==APRON:
            g.block(wash(3),-a,a,35.619,y+d-.367,z-.241,z-.004)
            for s in [-1,1]:
                g.block(wash(3),s*2.566,s*a,32.366,35.625,z-.241,z-.004)
                rail(g,v(s*2.67,32.482,APRON),v(s*(B-.023),32.482,APRON),5,.137,.978)
                rail(g,v(s*2.661,32.482,APRON),v(s*2.661,35.535,APRON),2,.167,.968)
        else:g.block(wash(3),-a,a,32.366,y+d-.367,z-.241,z-.004)
    # Leave a landing behind the main leaf pair before rising into the rear link.
    for j in range(7):
        first=33.708+j*.273
        z=H+(APRON-H)*(j+1)/7
        g.block(wash(3),-2.563,2.563,first,first+.276,H-.043,z-.036)
        g.block('step',-2.565,2.565,first-.021,first+.276,z-.038,z)
    for s in [-1,1]:
        st=v(2.363*s,33.753,H+.163);nd=v(2.363*s,35.61,APRON+.014)
        g.cylinder(METAL,st+Z*.863,nd+Z*.863,.036,12)
        for u in [0.,.5,1.]:
            p=st.lerp(nd,u)
            g.cylinder(METAL,p-Z*.096,p+Z*.875,.021,10)
    for s in [-1,1]:
        for a0,a1 in [(32.31,35.486),(44.25,y+d-.202)]:
            g.block(wash(0),s*a,s*(a-.242),a0,a1,H-.052,EY-.57)
        rail(g,v(s*(B+.143),32.481,APRON),v(s*(a-.126),32.481,APRON),6,.194,1.04)
        for i in range(1,5):
            t=s*mix(B,a,i/4)
            g.box(wash(0),(t,32.624,(EY+APRON-.665)*.5),(.287,.343,EY-APRON-.556))
    for j in [0,1]:
        ng=Mesh();openings=[]
        for i in range(-8,9):
            t=i*3.128
            if j==0 and (abs(t)<B and (i%2 or i==0) or abs(i)==7):
                openings.append((t-1.113,t+1.113,APRON,APRON+3.819))
            else:
                openings.append((t-1.181,t+1.181,APRON+.877,APRON+3.943))
                frame(ng,t,.188,APRON+.877,APRON+3.943,2.363,4,5,SASH,2,.069,.11,i+36)
        o.panel(ng,wash(0),-a,a,0,H-.112,EY-.466,openings,.36)
        ng.box(wash(2),(0,-.092,EY-.627),(2*a,.312,.246))
        g.join(ng,v(0,y+(-1)**(1-j)*(d-.334)),rotz(j*pi))
    g.block(wash(5),-B,B,C+DEP-.132,35.769,H-.219,H)

def facade_peak(g,x,y,z,rise,w,ang,stone,lattice):
    # The north-facing triangles are set behind the pale stone verge.
    # Profiles from adm08 / adm07 and the uphill view in greatyard 018.
    q=rotz(ang)
    def p(t,h,a=0):return v(x,y,z)+q@v(t,-a,h)
    dark=('273439',.648)
    g.extrude(dark,[p(-w,0),p(0,rise),p(w,0)],q@Y*.21)
    for k in range(-13,14):
        t=k*w/14;h=(1-abs(t/w))*rise
        g.beam(('45525a',.514),p(t,0,.027),p(t,h,.027),.045)
    for k in range(1,6):
        h=rise*k/6;b=w*(1-h/rise)
        g.beam(('3b4c52',.557),p(-b,h,.041),p(b,h,.041),.043)
    for k in (-1,0,1):
        t=k*w*.397;h=(1-abs(t/w))*rise
        g.beam(wash(3),p(t,.007,.081),p(t,h-.163,.081),.187 if k else .219)
    for side in (-1,1):
        lo=p(side*w,0,.048);hi=p(0,rise,.048)
        g.beam('tiledark',lo-Z*.181,hi-Z*.181,.234)
        for j in range(21):
            c=mix(lo,hi,(j+.421)/21)-Z*.195
            a=q@v(.084*side,-.269,-.187)
            g.cylinder('tile',c,c+a,.106,9)
            g.cylinder('tilelight',c+a,c+a+q@v(.005*side,-.031,-.023),.099,9)
        g.beam(stone,p(side*w,0,.174),p(0,rise,.174),.21)
    g.beam(stone,p(-w,0),p(w,0),.231)

def build(where,lod):
    fw=wing().mesh('配楼 / 前排')
    for s,side in [(-1,'东'),(1,'西')]:
        for j,y in enumerate((P.sat_y,WY2)):
            body=fw if not j else wing(1 if s<0 else 3).mesh('后楼 / 连廊侧')
            put(body,side+('南' if j else '北')+'配楼 / 红色门扇和细长高窗',where,v(s*A,y,0))
            roofs.hip(where,(s*A,y,EY),2*P.sy,2*P.sx,P.sat_ridge-P.satellite_z-.437,P.sy-P.ridge_len,.516,lod=min(1,lod),angle=pi/2,stone=wash(2),brackets=False,pitch=.207,screen=facade_peak if j==0 else None)
    g=Mesh();cross(g,lod)
    for s in [-1,1]:
        g.block(wash(5),s*4.7,s*5.72,44.207,47.026,H-.031,EY+2.874)
        g.block(TRIM,s*4.58,s*5.89,44.021,47.204,EY+2.741,EY+2.982)
    g.done('连廊 / 回廊和后墙',where)
    roofs.hip(where,(0,40.804,EY-.447),2*(A-WX+2.347),11.097,2.428,1.632,.174,lod=min(1,lod),angle=0,stone=wash(2),brackets=False)
