"""Three buildings east of 912, the specimen building and Luojia guest house.
This asset is in the Administration Hall / track frame. For the map IDs,
reference sight lines, and unobserved portions see review/42_东侧三栋.md.
"""
from hallstone import *
import garden,geoscene as site
REPLACE=('w103753736','w103940632','r9602997','w103751594','w103940636')
import hillside as hill
WALL=('c3c3be',.691)
IVORY=('d3cfc6',.659)
SKY=('abafaa',.696)
PIER=('9fa49e',.782)
SILL=('ccc5b5',.717)
CAP=('726c60',.59)
GREY=('777576',.717)
DARK=('41403e',.5)
SAND=('887864',.589)
TEAL=('356560',.388,.109)
SLATE=('536b72',.497,.116)
FELT=('756f63',.841)
SILVER=('bcbdb7',.362,.487)
RAIL=('727775',.482,.483)
TINT=[('354349',.236,.511),('445858',.277,.431),('516160',.284,.41),('746e62',.346,.232),('2b3434',.311,.443)]
def pitched(g,x,y,z,w,d,h,a,mat=GREY,end=IVORY,hip=0.,seams=.394):
    # x is the ridge direction before rotation. Bevelled bargeboards hide
    # the ends of the independent ridge tiles.
    t=Mesh();l=w/2;b=d/2;j=l-hip
    if hip<.01:
        for s in [-1,1]:
            t.extrude(end,[v(s*(l-.477),-b,-.33),v(s*(l-.477),b,-.33),v(s*(l-.477),0,h-.031)],X*s*.293)
            for k in [-1,1]:
                t.beam(IVORY,v(s*l,-k*b,-.052),v(s*l,0,h+.057),.271,.338)
    for s in [-1,1]:
        t.extrude(mat,[v(-l,s*b,0),v(l,s*b,0),v(j,0,h),v(-j,0,h)],-Z*.218)
        for i in range(-int(l/seams),int(l/seams)+1):
            u=i*seams
            f=clamp((l-abs(u))/max(.001,hip))
            if f<.08:continue
            t.beam(mat,v(u,s*b,.018),v(u,s*b*(1.-f),h*f+.029),.069,.057)
        t.box(end,(0,s*b,-.169),(w+.126,.16,.271))
        t.box(CAP,(0,s*(b+.081),-.044),(w+.166,.112,.118))
        if hip:
            t.extrude(mat,[v(s*l,-b,0),v(s*l,b,0),v(s*j,0,h)],-Z*.219)
            for k in [-1,1]:t.beam(end,v(s*l,k*b,.051),v(s*j,0,h+.062),.209,.197)
    t.beam(mat,v(-j-.11,0,h+.079),v(j+.11,0,h+.079),.223,.274)
    g.join(t,v(x,y,z),rotz(a))
def ac(g,ax,ay,z,ang=0.):
    t=Mesh()
    t.box(PIER,(0.,0.,.224),(1.316,.961,.418))
    t.box(SKY,(0.,.02,.985),(1.178,.892,1.241))
    t.cylinder(GREY,(0.,.0,1.598),(0.,.0,1.713),.374,11)
    for j in range(4):t.box(DARK,(.0,-.44,.68+.196*j),(.973,.063,.061))
    g.join(t,v(ax,ay,z),rotz(ang))
def physics(where):
    g=Mesh()
    h=hill.block(g,'w103753736',8.393,13.765,3,'物理')
    # Central block runs along the field, at a slight angle to the touchline.
    pitched(g,-119.999,-51.145,h+.514,47.446,20.037,4.094,pi*.5-.0626,GREY,IVORY,0.)
    for x,y,span in [(-141.41,-17.715,40.001),(-144.422,-80.032,30.961)]:
        g.box(('86827c',.841),(x,y,h+.039),(span,12.76,.072),-.061)
        for i in range(3):g.box(SKY,(x-11.623+10.221*i,y,h+.118),(.154,12.863,.102),-.061)
        for j in range(3):ac(g,x-8.6+1.511*j,y-.7,h+.14,-.061)
    g.box(SAND,(-110.629,-51.145,11.998),(3.643,10.482,.463),-.065)
    for p in (-4.417,4.417):
        g.box(SILL,(-109.361+.063*p,-51.145+p,10.123),(.44,.427,3.579))
    g.box(WALL,(-159.428,-13.547,h+1.194),(5.721,5.672,2.37),-.066)
    g.box(IVORY,(-159.428,-13.547,h+2.487),(6.137,6.035,.271),-.066)
    g.done('老物理系 / 浅灰双坡、东西向两翼和入口雨篷',where)
def screen(g,x0,x1,y0,y1,z0,z1,n,style,openway=False):
    """Recessed windows, rendered in profile in the mountain view."""
    center=v((x0+x1)*.5,(y0+y1)*.5,z0)
    depth=y1-y0;span=x1-x0;height=z1-z0;dh=height/n
    body=WALL if style in (0,1) else SKY
    if not openway:g.block(body,x0,x1,y0,y1,z0,z1)
    else:
        clear=3.712
        g.block(body,x0,x1,y0,y0+clear,z0,z1)
        g.block(body,x0,x1,y1-clear,y1,z0,z1)
        g.block(body,x0,x1,y0+clear,y1-clear,z0+dh*1.118,z1)
        g.block(CAP,x0-.111,x1+.112,y0+clear,y1-clear,z0+dh,z0+dh*1.118)
    for c,(side,width,a) in enumerate([(depth,span,0.),(span,depth,pi*.5),(depth,span,pi),(span,depth,1.5*pi)]):
        t=Mesh();m=max(2,round(width/(3.24 if style==0 else 4.07)))
        for level in range(n):
            z=(level+.517)*dh
            if not level and openway:
                if c%2:continue
            if style==1:
                t.box(TINT[1],(0.,-.038,z),(width-.792,.11,dh*.52))
            for i in range(m):
                u=(i+.5-m/2)*width/m
                if openway and level==0 and c%2:continue
                w=width/m*(.711 if style==0 else .832 if style==1 else .416)
                if style!=1:t.box(TINT[(i*13+c*7+level)%5],(u,-.062,z),(w,.142,dh*.546))
                t.box(SILVER,(u,-.168,z),(.057,.093,dh*.538))
                if style==0:
                    if not level:t.box(IVORY,(u-width/m*.5,-.117,height*.5),(.166,.268,height))
                    t.box(SILL,(u,-.14,z-.299*dh),(w+.22,.312,.122))
            t.box(SKY,(0.,-.098,z+.402*dh),(width+.06,.225,.246))
        t.box(WALL,(0.,.0,height+.232),(width+.176,.246,.47))
        t.box(SILL,(0.,.0,height+.451),(width+.311,.327,.156))
        g.join(t,center-rotz(a)@Y*(side*.5),rotz(a))
    g.block(FELT,x0+.168,x1-.168,y0+.168,y1-.168,z1,z1+.053)
def humanities(where):
    g=Mesh()
    # Plinth and east wing use the contour, western terraces descend eastwards.
    z=hill.block(g,'w103940632',.768,8.213,2,'人文')
    for ya,yb in ((-157.662,-147.774),(-139.702,-119.816)):
        screen(g,-186.698,-164.518,ya,yb,z,13.087,1,0)
    screen(g,-163.631,-147.441,-177.773,-110.094,z,17.823,2,0,True)
    # The transverse west front reads as 山. Leave a place to look through
    # under the bridge, with the columns kept clear of its centre line.
    for y0,y1 in [(-177.86,-159.793),(-127.875,-109.962)]:
        screen(g,-150.652,-129.456,y0,y1,z,23.254,4,0)
        cy=(y0+y1)*.5
        screen(g,-141.461,-129.703,cy-5.546,cy+5.546,23.254,26.69,1,2)
        pitched(g,-135.6,cy,27.19,12.387,11.575,1.062,0.,TEAL,IVORY,3.13)
        g.box(IVORY,(-129.406,cy,18.352),(.384,7.536,17.495))
        for i in range(4):g.box(TINT[0],(-129.18,cy,12.32+3.796*i),(.199,1.117,1.872))
    for y0,y1 in [(-159.624,-152.05),(-135.391,-128.05)]:
        screen(g,-147.26,-131.504,y0,y1,z,25.86,4,1)
    screen(g,-147.32,-129.49,-151.966,-135.478,z,30.903,5,1,True)
    g.box(IVORY,(-129.322,-143.724,23.667),(.737,16.581,5.711))
    g.cylinder(PIER,(-128.935,-143.724,23.779),(-128.871,-143.724,23.779),1.932,24)
    for x in (-147.175,-129.531):
        for y in (-151.702,-135.774):g.box(IVORY,(x,y,20.914),(.927,.987,23.885))
        g.box(IVORY,(x,-143.743,30.779),(.732,16.596,.614))
    pitched(g,-138.432,-143.714,31.434,18.733,17.293,1.471,0.,TEAL,IVORY,4.772)
    # Narrow green hips on top of the lower east roofs. Between them,
    # planted parapets leave the roof gardens visible from above.
    for x,y,s,t,b in [(-175.543,-135.57,21.32,5.18,13.636),(-155.828,-121.981,12.71,6.413,18.401),(-155.828,-165.141,12.747,6.176,18.401)]:
        pitched(g,x,y,b,s,t,1.074,0.,TEAL,IVORY,2.71)
    for i in range(6):ac(g,-162.236+i*1.71,-147.731,17.891)
    r=random.Random(921529)
    for x,y0,y1,h in [(-184.961,-156.62,-120.416,13.15),(-170.776,-157.2,-139.916,13.15),(-162.109,-176.346,-111.412,17.882)]:
        for lo,hi in ((y0,min(-147.77,y1)),(max(-139.7,y0),y1)):
            if x>-164.:lo,hi=y0,y1
            if hi-lo>.1:g.box(('9c927a',.756),(x,(lo+hi)/2,h+.18),(1.435,hi-lo,.381))
            if x>-164.:break
        for a in range(round(y1-y0)):
            y=y0+a
            if x<-164. and -148.4<y<-139.4:continue
            g.ball(r.choice([('50643b',.71),('4e6336',.765),('768148',.677)]),(x+r.uniform(-.25,.263),y,h+.704),
                   (r.uniform(.618,1.306),1.358,r.uniform(.536,1.062)),8,4)
    g.done('逸夫人文馆 / 西高东低、架空廊与屋顶花园',where)
def press(where):
    g=Mesh();z=hill.block(g,'r9602997',7.528,12.964,3,'新闻')
    for x in (-141.943,-170.432):
        for y in (-253.,-208.762):
            g.box(PIER,(x,y,z+.937),(5.131,5.307,1.936))
            g.box(FELT,(x,y,z+1.972),(5.387,5.681,.168))
    for i in range(8):ac(g,-180.108,-217.421-i*3.536,z)
    g.box(SAND,(-132.035,-231.5,11.16),(3.608,11.168,.338))
    g.done('佩松楼 / 天井与入口凹进',where)
def hotel(where):
    g=Mesh();z=hill.block(g,'w103751594',19.241,12.217,3,'山庄')
    # Profile and location of the pale-blue rooftop entrance seen in 007.
    screen(g,-161.133,-116.885,204.051,219.872,z,35.263,1,0)
    screen(g,-153.18,-141.187,183.034,197.489,z,36.904,1,1)
    pitched(g,-147.231,190.258,37.337,13.313,15.55,2.695,-.0713,SLATE,SILL,4.622)
    for y in [187.684,191.311,195.486]:
        g.box(IVORY,(-140.866,y,34.523),(.61,.449,6.221))
    for j in range(4):ac(g,-188.116+j*1.983,200.428,z+.013)
    for i,(x,y,span) in enumerate([(-144.901,181.653,44.05),(-205.393,200.851,32.3)]):
        pitched(g,x,y,z+.556,span,2.452,1.383,-.0713 if not i else -.15,SLATE,IVORY,1.26)
    g.done('珞珈山庄 / 前排三层和退台',where)
def build(where):
    physics(where);humanities(where);press(where);hotel(where);specimen(where)

def specimen(where):
    """The long light-stone block by the natural sciences building. Camera cc59.
    Six roof marks determine the shallow pitched band. Lower storeys are masked.
    Use true map coordinates; the residual shift in that photograph stays in the report.
    """
    g=Mesh()
    l=52.47/2;b=13.35/2;e=23.11709
    cap=('d2c8ad',.683);wall=('c9bfa5',.788)
    crease=('726956',.825)
    step=e/5.
    g.box(wall,v(0,0,(e-2.63)*.5),(2*l-.074,2*b-.091,e+2.63))
    for side in [-1,1]:
        wall_y=b*side
        for k in range(5):
            z=e-step*(5-k)
            g.box(cap,v(0,wall_y,z+.098),(2*l,.269,.222))
            for j in range(15):
                xc=(-7+j)*3.413
                wd=1.067 if j not in [5,6] else 1.179
                g.box(crease,(xc,wall_y,z+2.901),(wd+.418,.113,2.747))
                g.box(TINT[(j+k)%5],(xc,wall_y+side*.064,z+2.915),(wd+.073,.023,2.487))
                for dx in [-1,1]:
                    g.box(cap,(xc+dx*(wd*.5+.132),wall_y+side*.078,z+2.872),(.201,.296,2.774))
                g.box(SAND,(xc,wall_y+side*.119,z+3.703),(wd+.14,.058,.083))
                g.box(IVORY,(xc,wall_y+side*.082,z+1.596),(wd+.454,.384,.114))
                g.box(DARK,(xc,wall_y+side*.084,z+.902),(1.263,.208,1.128))
                for n in range(6):
                    g.box(CAP,(xc,wall_y+side*.213,z+.47+.178*n),(1.127,.063,.035))
            for y in (-1.588,1.588):
                if y<0 and side<0:continue
                g.box(wall,(side*l,y,z+2.52),(.186,1.638,2.594))
                g.box(TINT[k%5],(side*(l+.1),y,z+2.52),(.048,1.166,2.046))
                g.box(CAP,(side*(l+.133),y,z+2.884),(.056,1.271,.092))
                g.box(cap,(side*(l+.179),y,z+1.442),(.571,1.691,.126))
        for dx in (-2.03,-1.84):
            g.box(crease,(dx,wall_y+side*.083,e*.5),(.081,.134,e))
    # A flat service court remains between the four narrow bands of glazed tiles.
    r=3.27496;rise=2.30266
    h=e+rise;ll=l+.79;bb=b+.79
    g.box(cap,(0,0,e-.14),(2*ll,2*bb,.293))
    g.box(FELT,(0,0,e+.522),((ll-r)*2+.18,(bb-r)*2+.18,1.129))
    g.box(('847b6e',.7),(0,0,h-.333),(2*(ll-r)+.19,2*(bb-r)+.19,.381))
    for j in range(4):
        q=rotz(pi*.5*j);w,d=(ll,bb) if j%2==0 else (bb,ll)
        a,b0,c,f=[q@v(*point) for point in [(-w,-d,e),(w,-d,e),(w-r,-d+r,h),(-w+r,-d+r,h)]]
        g.face(TEAL,[a,b0,c,f])
        g.beam(cap,f,c,.208)
        g.beam(IVORY,a,f,.203)
        for i in range(1,int(w/.185)):
            px=-w+i*.369
            if px>=w:continue
            frac=min(1.,(w-abs(px))/r)
            g.cylinder(('396a69',.368,.088),q@v(px,-d,e),q@v(px,-d+r*frac,e+rise*frac),.039,6)
        if j==2:
            for i in range(52):
                px=mix(-w+r,w-r,i/51.)
                g.box(DARK,q@v(px,-d+r,h+.37),(.089,.142,.744))
                g.beam(RAIL,q@v(px,-d+r,h),q@v(px-.781,-d+r,h+.637),.055)
            g.beam(cap,f+Z*.725,c+Z*.725,.175)
    g.box(IVORY,(1.2,10.77,12.51),(8.5,8.2,29.18))
    for k in range(5):
        g.box(PIER,(1.2,14.898,step*(k+.55)),(5.88,.092,2.951))
        for dx in [-1,0,1]:g.box(TINT[k],(1.2+dx*1.653,14.961,step*(k+.55)),(1.362,.033,2.46))
    g.box(SILL,(1.2,10.77,27.107),(8.818,8.535,.254))
    g.done('标本楼 / 十五开间与天台',where,local(317.934,32.836,2.45),radians(-5.8417)-AZ)
