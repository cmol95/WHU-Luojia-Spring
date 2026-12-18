"""Entrance from Luojia Road to the raised podium. Twin small domes and paired
exterior staircases frame the passage to the lower floor, not the entrance above."""
from hallstone import *
def oldlead():
    m,n=mats.make('行政楼 / 双门塔灰金属鳞片','5c5959')
    co=n.coord()
    chalk=n.noise(n.scale(co,(.61,.703,1.19)),2.87,5,.64,.136)
    grain=n.noise(co,125.,3,.63)
    color=n.mix('373a3d','706e63',n.ramp(chalk,.137,.831))
    color=n.mix(color,'4e6862',n.ramp(n.noise(co,7.77,3,.671),.49,.782,.0,.374))
    n.output(n.pbr(color,n.ramp(chalk,.261,.728,.271,.529),.272,nrm=n.bump(grain,.00074,.447)))
    return m
def drum(g,rad,z):
    m=oldlead();trim=wash(3);seat=wash(2)
    # Downstands and two small drip mouldings, diminishing rows at the crown.
    for a,h,r,m0 in [(0.,.092,rad+.029,trim),(.084,.071,rad+.041,seat),(.15,.127,rad-.149,m),
            (.262,.046,rad-.13,BRASS),(.296,.039,rad-.173,m)]:
        g.cylinder(m0,(0,0,z+a),(0,0,z+a+h),r,64)
    h0=z+.328;H0=P.round-.309;wide=rad-.207
    def globe(a,t,d=0):
        u=pi*.5*t
        return polar(a,(wide+d)*cos(u),h0+(H0+d)*sin(u))
    bays=16
    for k in range(bays):
        p=k/bays;q=(k+1)/bays
        n=max(7,round(44*cos(.5*pi*p)))
        if k==0:g.ring(METAL,(0,0,h0),Z,wide+.017,.029,96,9)
        for j in range(n):
            a=tau*(j+(k%2)*.48)/n
            b=a+tau/n
            rows=[]
            for t in [p,(p+q)*.5,q]:
                rows.append([globe(mix(a,b,i/6),t,mix(.013,-.002,(t-p)/(q-p)))for i in range(7)])
            g.grid(m,rows)
            g.tube(('534e47',.481,.227),[globe(a,t,.009)for t in [p,(p+q)*.5,q]],.008,6)
            g.tube(('3e3e3e',.48,.23),[globe(mix(a,b,i/6),p,.002)for i in range(7)],.011,6)
    g.grid(m,[[globe(tau*j/64,t,-.044)for j in range(64)]for t in np.linspace(0,1,21)],True)
    g.cylinder(m,(0,0,h0+H0-.064),(0,0,h0+H0+.023),.214,42)
def lookout():
    g=Mesh()
    a=P.toed;b=P.fringe;wall=wash(0);cap=wash(3);carved=wash(2)
    base=D+P.brow
    for j in range(4):
        n=Mesh()
        x,y=(a,b)if j%2==0 else (b,a)
        w=x-.593
        holes=[]
        if j==0:
            holes=[(-.79,.79,base,T-1.547)]
            for k in [-1,1]:
                m=k*.291
                holes.append((m-.123,m+.123,D+1.023,D+2.331))
                frame(n,m,.139,D+1.023,D+2.331,.246,1,1,mat=METAL,pane=4,width=.036,sill=False)
                frame(n,k*.331,.138,base+.018,T-1.712,.686,3,3,mat=SASH,pane=4,width=.057,sill=False)
                n.block(carved,k*.811,k*.649,-.11,.266,base-.096,T-1.471)
                n.block(cap,k*.826,k*.938,-.118,.147,base-.133,T-1.367)
                # Paired carved consoles under the small balcony.
                for j1 in [0,1]:
                    u=.874*k+j1*.182*k
                    n.beam(carved,(u,.079,base-.717),(u,-.792,base-.249),.159,.317)
                n.box(carved,(k*.892,-.473,base+.353),(.167,.941,.71))
                n.box(carved,(k*.891,-.462,base+.818),(.189,1.031,.152))
                n.box(carved,(k*1.017,-.171,base+.594),(.185,.274,1.306))
                for z in np.linspace(.773,1.183,3):
                    o.crown_scroll(n,k*1.016,-.328,base+z,.103,k,cap)
            n.box(carved,(0,-.091,T-1.514),(1.752,.297,.174))
            n.box(cap,(0,-.038,T-1.367),(1.912,.237,.113))
            n.block(carved,-1.122,1.122,-1.039,.137,base-.242,base+.003)
            n.block(cap,-1.179,1.179,-1.068,.038,base-.307,base-.191)
            rail(n,(-.892,-.989,base),(.892,-.989,base),1,.178,1.021,True)
            for u in np.linspace(-.53,.53,9):
                n.cylinder(IRON,(u,.015,base+.053),(u,.015,T-2.21),.013,7)
        if j in [1,3]:
            holes=[(-.223,.223,D+5.015,D+6.341)]
            frame(n,0.,.16,D+5.015,D+6.341,.446,1,2,pane=2,sill=False)
        if j==2:
            holes=[(-.587,.587,H,H+2.241)]
            panel_door(n,0,.179,H+.012,1.113,2.198,-1,False)
        o.panel(n,wall,-w,w,.0,D-.232,T-.104,holes,.394)
        for z,dz,cover,mm in [(D+.193,.329,.135,cap),(D+.441,.121,.103,carved),
                (base-.382,.089,.241,cap),(base-.302,.147,.164,carved),
                (base-.147,.136,.072,cap),(base+.048,.049,.056,cap),
                (T-.408,.087,.098,cap),(T-.297,.079,.167,carved)]:
            if z>base-.7 and z<T-.6:
                if not j or j==2:
                    for k in [-1,1]:n.block(mm,k*1.031,k*w,-cover,.109,z,z+dz)
                    continue
            n.block(mm,-w-.054,w+.054,-cover,.018,z,z+dz)
        for k in [-1,1]:
            x0=k*(w-.254)
            n.block(wall,x0-.261,x0+.261,-.071,.17,D+.479,T-.329)
            n.box(cap,(k*(w-.517),-.084,base+.347),(.052,.062,1.346))
            n.box(carved,(k*(w-.517),-.117,base+.947),(.118,.122,.131))
        g.join(n,rotz(j*pi*.5)@v(0,-y),rotz(j*pi*.5))
    for s in [-1,1]:
        for j in [-1,1]:
            u=polar(atan2(j,s));t=v(s*(a-.301),j*(b-.301))
            q=rotz(atan2(j,s)+pi/2)
            g.box(wall,t-u*.233+Z*((D+T)*.5),(.956,.573,T-D-.11),q)
            for z,dz,off,m in [(D+.237,.354,.076,cap),(base-.277,.196,.121,carved),(T-.33,.154,.119,cap)]:
                g.box(m,t-u*.016+Z*z,(1.056,.227+off,dz),q)
            g.box(carved,t-u*.177+Z*(T+.094),(.839,.724,.351),q)
            for k in [-1,1]:
                g.ball(cap,t-u*.367+Z*(T+.231)+q@v(k*.166,0),(.137,.227,.122),12,7,q)
    for z,width,depth,cut,dz,m in [(D-.141,2*a+.246,2*b+.268,.683,.276,cap),(H-.194,2*a-.512,2*b-.532,.531,.194,wash(4)),
                (T-.236,2*a+.406,2*b+.424,.711,.274,carved),
                (T+.027,2*a+.284,2*b+.3,.635,.091,cap)]:
        band(g,m,0,0,z,width,depth,dz,cut)
    # The string course under the balcony is not a full slab through the tower.
    g.block(wall,-a+.418,a-.418,-b+.112,-b+.467,base-.162,base-.013)
    g.block(wash(4),-1.274,1.274,b-.534,b+.583,H-.237,H)
    drum(g,2.814,T+.071)
    return g
def podium():
    g=Mesh();wall=wash(5);trim=wash(2)
    # The upper deck forms a roof over the exhibition entrance from the road.
    g.block(wash(4),-B,B,Y0,F+.059,H-.293,H-.007)
    dx=B*2/22;dy=(F-Y0)/8
    for k in range(22):
        for j in range(8):
            x=-B+k*dx;y=Y0+j*dy
            g.block(('tint','wetstone',[.926,.97,1.08,1.][(j*k+7*k+2*j)%4]),x+.002,x+dx-.003,y+.002,y+dy-.004,H-.097,H)
    # Red-grey grooved border and fine inlaid dark band.
    for s in [-1,1]:
        t=v(4.881*s,2.901,H+.001);c=v(6.201*s,.271,H+.001)
        g.beam(EDGE,t,c,.114,.014)
        g.box(EDGE,(9.981*s,.27,H+.002),(7.597,.164,.006))
        for z in [H-.232,H-.127,H-.019]:
            g.block(trim,EN*s,AX*s,Y0-.082,Y0+.14,z-.061,z+.016)
        g.block(wall,AX*s,B*s,Y0,F-.024,D-.149,H-.137)
    throat=EN;radius=2.38
    # Flatter than a semicircle. Chamfer at either springing.
    def point(j,w):
        a=pi*j/72
        return v((radius+w)*cos(a),Y0-.086,D+1.359+(.918+w)*sin(a))
    for j in range(72):
        a=point(j,0);b=point(j+1,0)
        g.extrude(wall,[a,b,v(b.x,a.y,H-.161),v(a.x,a.y,H-.161)],Y*1.11)
        g.extrude(trim,[a-Y*.059,b-Y*.059,point(j+1,.139)-Y*.059,point(j,.139)-Y*.059],Y*.084)
    for s in [-1,1]:
        g.block(wall,radius*s,throat*s,Y0-.082,Y0+1.183,D-.168,H-.158)
        g.block(wall,radius*s,s*2.867,Y0+.19,.731,D-.086,H-.132)
        g.block(wall,2.79*s,throat*s,.446,F+.129,D-.294,H-.134)
        for j in range(3):
            g.box(trim,(s*(radius-.046*j),Y0+.098,D+1.242-.093*j),(.193-.043*j,.469,.12))
        g.box(wash(3),(s*(EN-.072),Y0-.048,D+.567),(.151,.322,1.222))
        # Stepped brass edge on each of the twenty risers.
        left=EN+.182;right=AX-P.toed-.111
        for i in range(20):
            z=mix(D,H,(i+1)/20)
            y=mix(-P.foot,Y0,i/20);b=mix(-P.foot,Y0,(i+1)/20)
            g.block(wall,s*(left-.043),s*(right+.081),y,b+.012,D-.11,z-.027)
            g.block(('tint','wetstone',1.+.057*sin(1.68*i)),s*left,s*right,y-.024,b+.002,z-.042,z)
            g.box(('796f5c',.459),(s*(left+right)/2,y+.027,z+.002),(right-left,.013,.0031))
        for x0 in [left-.163,right+.072]:
            a=v(x0*s,-P.foot,D+.071);b=v(x0*s,Y0,H+.026)
            g.beam(wall,a,b,.244,.284)
            g.beam(trim,a+Z*.161,b+Z*.164,.276,.091)
            for i in range(3):
                h=a.lerp(b,i*.5)
                g.box(wall,h+Z*.341,(.244,.268,1.031))
            g.cylinder(trim,a+Z*.781,b+Z*.817,.082,12)
        # Five globes on a tapered dark cast lamp post.
        lamp(g,s*4.069,-9.301,D)
    g.block(wash(1),-EN-.11,EN+.11,Y0-.169,Y0+.097,H-.205,H-.011)
    rail(g,(-EN+.081,Y0+.115,H),(EN-.082,Y0+.115,H),5,.246,1.138,True)
    g.box(IRON,(-3.374,Y0-.109,D+1.791),(.592,.079,.342))
    return g
def lamp(g,x,y,z):
    iron=('342e2c',.431,.516)
    center=v(x,y,z)
    g.lathe(iron,center,[(.201,0),(.208,.179),(.159,.259),(.116,.374),(.081,.921),(.062,3.141),(.123,3.179),
                         (.114,3.257),(.076,3.364),(.067,3.781)],19)
    for k in range(5):
        a=tau*k*.25+.14
        top=center+polar(a,.411 if k<4 else 0.,3.401 if k<4 else 3.827)
        if k<4:g.tube(iron,curve([center+Z*2.945,center+polar(a,.332,3.115),top-Z*.056],5),.027,8)
        g.cylinder(BRASS,top-Z*.112,top-Z*.064,.109,14)
        g.ball(WARM,top+Z*.101,.188 if k<4 else .213,18,10)
def entry(where,lod):
    tower=lookout()
    for s,st in [(-1,'东'),(1,'西')]:
        tower.done(st+'门塔 / 圆顶与挑台',where,(s*AX,-WR,0.),edge=.005 if not lod else 0.)
    podium().done('行政楼 / 二十级双梯和低券入口',where,edge=.006 if not lod else 0.)
