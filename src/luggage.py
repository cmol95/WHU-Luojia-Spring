"""Local tailoring; the bag face and side pouches are not part of the shoulder rig."""
from geo import *
from kit import textile,softcase,piping
def button(g,p,r=.0063,m='bronze'):
    g.cylinder(m,p-Y*.004,p+Y*.002,r,13)
    g.cylinder('brass',p,p+.0025*Y,r*.43,9)
def line(g,path,colour,radius=.0012):
    g.tube(colour,path,radius,6)
def backpack(g,spec,r,p,size,lod):
    w,b,h=size
    canvas=textile(spec.pack)
    rim=textile('9c7e59' if spec.name=='晴' else '71553e')
    lining=textile('b19973' if spec.name=='晴' else '758f88')
    shell=softcase(g,canvas,p,(w*.984,b*.943,h*.961),r,lod)
    # Boxed bottom, then a cotton envelope pocket with a folded-over flap.
    base=p+v(0,.006,-.143)
    softcase(g,lining,base,(.145,.074,.064),r,lod)
    pocket=softcase(g,textile('c0ab86' if spec.name=='晴' else spec.pack),v(.002,.225,.063),(.119,.038,.074),r,lod)
    flap=softcase(g,canvas,v(.002,.25,.103),(.125,.022,.037),r,lod)
    piping(g,[flap(a,-.351) for a in np.linspace(.044,3.087,48)],lining,.0025,True)
    # The top rolls down in front. Stitch through both layers.
    hat=softcase(g,canvas,v(0,.211,.271),(.136,.043,.064),r,lod)
    piping(g,[hat(a,-.612) for a in np.linspace(.056,3.083,65)],lining,.0023,True)
    for sg in [-1,1]:
        for x,z,y,w,h in [(sg*.085,.195,.25,.019,.119),(sg*.078,.069,.275,.016,.069)]:
            c=v(x,y,z)
            g.box(rim,c,(w,.008,h))
            for a in (-1,1):
                end=c+v(a*w*.379,.0045,-h*.391)
                line(g,[end,end+Z*(h*.797)],lining,.000611)
            button(g,c+Y*.006-Z*(h*.233))
            if z>.1:
                mid=c+Y*.007
                for d in (-1,1):
                    line(g,[mid-X*.014+Z*d*.011,mid+X*.014+Z*d*.011],'bronze',.00223)
                    line(g,[mid-Z*.011+X*d*.014,mid+Z*.011+X*d*.014],'bronze',.00223)
                g.box('bronze',mid,(.029,.004,.0046))
        path=[shell(.562 if sg>0 else pi-.562,mix(-1.289,1.029,i/44)) for i in range(45)]
        piping(g,path,lining,.0036,True)
    # Small embroidered spring blossom on a plain cotton patch.
    ctr=v(.006,.258,.274)
    g.cylinder(('936e51',.748),ctr-Y*.004,ctr+Y*.001,.0224,28)
    g.cylinder(('ddc9a7',.79),ctr,ctr+Y*.0016,.021,28)
    for i in range(5):
        ang=tau*i/5+.27
        g.ball(('b06863',.756),ctr+Y*.0029+Q(Y,ang)@Z*.0089,(.005,.0019,.00802),10,5,Q(Y,ang))
    g.ball('stalk',ctr+Y*.004,(.0031,.001,.0031),10,4)
def commuter(g,spec,r,p,size,lod):
    body=textile(spec.pack);black=textile('233538');satin=textile('344c50');flax=textile('766550')
    a=softcase(g,body,p,(size[0],.082,.222),r,lod)
    gusset=softcase(g,satin,p+v(.003,.054,-.015),(.142,.048,.198),r,lod)
    for i in (-1,1):
        main=.386 if i>0 else pi-.386
        path=[a(main,j)for j in np.linspace(-.922,1.55,51)]
        piping(g,path,black,.00321,True)
        zip0=path[37 if i==1 else 29]
        g.box('iron',zip0,(.012,.012,.017))
        g.tube('walnut',[zip0+X*i*.004,zip0+v(i*.007,.009,-.021),zip0+v(i*.006,.012,-.052)],.0022,7)
        g.cylinder('bronze',zip0+v(i*.006,.012,-.052),zip0+v(i*.007,.011,-.031),.004,9)
    pth=[gusset(t,.0)for t in np.linspace(.325,2.826,77)]
    for j,x in enumerate(pth):
        x.z+=.075*(.5-j/76.)-.028
        x.y-=.00172*abs(sin(pi*j/76))
    piping(g,pth,black,.00483,True)
    pt=pth[12]
    g.box('iron',pt,(.023,.006,.009))
    g.tube('iron',[pt+Y*.002,pt+v(.004,.009,-.018),pt+v(.009,.016,-.035),pt+v(.014,.014,-.021),pt+X*.007],.0018,6)
    g.box(textile('965d3c'),pt+v(.009,.014,-.035),(.012,.006,.028),Q(Y,-.274))
    for x in (-1,1):
        q=.708 if x>0 else pi-.705
        line(g,[gusset(q,t) for t in np.linspace(-1.126,1.373,41)],black,.002)
    # Narrow reflective bias tape, two bartacks and a side keeper.
    for k in range(3):
        pt=v(-.068-3.e-3*k,.2693,.204+.009*k)
        g.box(('a4aea4',.459,.329),pt,(.036,.002,.0037),Q(Y,-.084))
    for k in range(5):
        x=.072
        z0=.155+k*.022; y=.27-.041*(z0-.155)
        for dx in (-.009,.009):
            line(g,[v(x+dx,y,z0),v(x+dx,y-.001,z0+.022)],black,.00136)
        g.box(black,(x,y+.001,z0),(.021,.005,.011))
    g.box(flax,(-.011,.263,-.009),(.039,.008,.014))
def pockets(g,spec,r,canvas,trim,light):
    cloth=textile('b8a784' if spec.name=='晴' else '1f353a')
    for sg in [-1,1]:
        x=.141*sg
        tube=[]
        for j,(z,rad)in enumerate([(-.018,.029),(-.007,.036),(.008,.039),(.077,.038),(.09,.041),(.1,.039)]):
            row=[]
            for i in range(44):
                a=tau*i/44.
                d=rad+(.00125+.001*sin(j))*sin(16*a+1.9*j)
                row.append(v(x+.897*d*cos(a),.168+1.189*d*sin(a),z+.00282*sin(4.19*a)))
            tube.append(row)
        g.grid(canvas,tube,True,True)
        g.face(cloth,list(reversed(tube[0])))
        line(g,tube[-1]+tube[-1][:1],cloth,.00343)
        line(g,tube[-2]+tube[-2][:1],cloth,.00126)
        if spec.name=='晴' and sg>0:
            # A folded travel umbrella; alternate valleys at the top are real folds.
            for j in range(9):
                q=rotz(j*tau/9)
                g.cylinder(textile('536f68'),v(x,.167,.068)+q@X*.011,v(x,.167,.194-.004*sin(j*.872))+q@X*.018,.011,9,.0095)
            g.cylinder('iron',v(x,.167,.11),v(x,.167,.208),.007,12)
            g.cylinder('walnut',v(x,.167,.196),v(x,.167,.225),.021,18)
            g.ring('bronze',v(x,.167,.218),Z,.021,.0017,18,7)
        if spec.name!='晴' and sg<0:
            p=v(x,.167,.072)
            g.lathe(('617372',.431,.354),p,[(.029,0),(.03,.107),(.029,.115),(.026,.121),(.017,.128)],23)
            g.lathe('ink',p,[(.022,.125),(.024,.127),(.023,.151),(.019,.156)],24)
            for z in [.108,.116,.139]:g.ring('steel',p+Z*z,Z,.023 if z>.131 else .029,.00125,18,5)
