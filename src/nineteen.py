"""Nineteenth house, Luojia south-east slope. +Y points into the hillside.
Two projecting arcades surveyed against cc415. Interior partitions, staircases,
roof space and return elevations are conjectural. No photographic billboards.
"""
from geo import *
from ornament import panel,blocks,framed,sash,label
import mats
from functools import lru_cache
from types import SimpleNamespace
META=json.loads((ROOT/'reference/geography/residence_cameras.json').read_text('utf8'))
D=SimpleNamespace(**META['dimensions'])
B,P,DY=D.bay,D.pier,D.projection
R=D.arc_width
W=9.618;DEP=8.34
L,U,H=D.lower,D.upper,D.wall
A=radians(4.7944)
PT=V([r[3]for r in META['axes'][:3]])
def world(x=0.,y=0.,z=0.):return PT+rotz(A)@v(x,y,z)
def surface():
    for key,c in [('kilnfired','575962'),('spandrel','5d5e60'),('limebond','95938b'),('waxed','6a2e29'),
                  ('oldcap','8b8274'),('slate19','773c2e'),('crest19','5b362a'),('post19','776e60')]:
        if key not in mats.CACHE:mats.define(key,mats.aged('山居 / '+key,c,.572 if key not in ('waxed','slate19') else .407,.00121,.165 if key=='waxed' else .07))
    m,n=mats.make('山居 / 旧玻璃映树','404747')
    a=n.coord()
    nm=n.bump(n.noise(n.scale(a,(1.5,1.21,.914)),3.21,3,.57),.00042,.17)
    pane=n.pbr('313838',.094,.319,nrm=nm,**{'Coat Weight':.84,'Coat Roughness':.043})
    n.output(n.blend(pane,n.shader('BsdfTransparent',Color='d2e3e3'),.241))
    mats.define('oldpane',m)
    mats.define('duplex19',mats.scanned('十八栋 / 清水灰砖','dark_brick_wall','b4b0ab',1.349,.644,.005,False,True,2.506,.124))
def door(g,x,y,z,w=1.259,h=2.433,ajar=0,material='waxed'):
    framed(g,material,(x,y+.124,z+.5*h),(w+.029,h+.014),.074,.152)
    top=h-.466
    g.box(material,(x,y+.121,z+top),(w-.044,.094,.072))
    for i in (-1,1):
        sash(g,x+(w-.16)*.25*i,y+.115,z+top+.209,(w-.16)*.5,.362,material,bars=1,multi=2,glass='glass',width=.024,hardware=False)
        span=(w-.143)*.5;hinge=v(x+i*span,y+.105,z+.016)
        q=rotz(-i*ajar)
        def place(m,c,b,a,l,d,k):g.box(m,hinge+q@v(-i*c,b,a),(l,d,k),q)
        place(material,span*.5,0,top*.5,span-.006,.043,top-.04)
        for o in (-1,1):place('mahogany',span*.5+o*(span*.5-.052),-.021,top*.5,.099,.034,top-.04)
        for centre,height in [(.39,.71),(top*.5+.37,top-.893)]:
            place('oldred',span*.5,-.027,centre,span-.23,.029,height-.127)
        for hh in [.122,.788,top-.139]:place(material,span*.5,-.029,hh,span-.18,.023,.098)
        place('brass',span-.054,-.073,.973,.023,.052,.145)
    g.box('floor',(x,y-.037,z-.037),(w+.082,.482,.074))
def doublelight(g,x,y,z,w,h,low=False,open1=.0,shade=False):
    framed(g,'waxed',(x,y+.118,z),(w+.034,h+.043),.061,.109)
    for i in (-1,1):
        split=(h-.118)*(.721 if not low else .728)
        u=x+(w-.127)*i*.25
        sash(g,u,y+.084,z-h*.5+.062+.5*split,(w-.132)*.5,split,'waxed',open1 if i<0 else .0,-i,
             3 if not low else 2,1,'oldpane',.045,.054)
        sash(g,u,y+.084,z-.5*h+.062+split+.5*(h-.126-split),(w-.132)*.5,h-.128-split,'waxed',
             0,1,1,1,'oldpane',.047,.05,False)
    if not low and abs(z-h*.5-L-D.offset)>.01:g.box('oldcap',(x,y-.016,z-.5*h-.064),(w+.243,.318,.128))
    for j in range(round(w/.0723)):
        pitch=(w+.093)/round(w/.0723)
        g.box('spandrel',(x-w*.5-.0465+(j+.5)*pitch,y-.006,z+h*.5+.119),(pitch-.005,.031,.237))
    if shade:
        for sign in (-1,1):
            drape=[[v(x+sign*(.522-.015*t-.37*s+.08*sin(pi*t))*w,y+.443+.04*cos(44*s+.7*t),z+(t-.5)*(h+.082))
                    for s in np.linspace(0,1,42)]for t in np.linspace(0,1,11)]
            g.grid('wall',drape)
def brickface(g,x0,x1,y,z0,z1,holes=(),high=True,seed=501):
    panel(g,'limebond' if high else 'duplex19',x0,x1,y+.014 if high else y,z0,z1,holes,.329)
    if high:blocks(g,'kilnfired',x0,x1,y,z0,z1,holes,.254,.0722,.0074,.034,seed,False)
def front(where):
    """Two short pairs at garden level, two double lights on each upper storey."""
    g=Mesh();wood=Mesh();trim=Mesh()
    holes=[]
    for side in [-1,1]:
        for a in [-1,1]:
            x=side*(D.lowpair+a*.5*D.pitch);z=D.sill+D.lowheight*.5
            holes.append((x-D.lowwidth*.5,x+D.lowwidth*.5,D.sill,D.sill+D.lowheight))
            doublelight(wood,x,0,z,D.lowwidth,D.lowheight,True)
        trim.box('oldcap',(side*D.lowpair,-.037,D.sill-.088),(D.lowwidth+D.pitch+.382,.357,.176))
        for k,(z,h)in enumerate([(L,D.offset),(U,D.top_sill)]):
            x=side*D.win
            holes.append((x-D.width*.5,x+D.width*.5,z+h,z+h+D.height))
            doublelight(wood,x,0,z+h+D.height*.5,D.width,D.height,False,0,k==0 and side>0)
        for j,z in enumerate([.237,L+.025,U+.023]):
            x=(B+P+.5*R)*side
            if j==0 and side<0:
                holes.append((x-.495,x+.495,1.293,2.562))
                doublelight(wood,x,0,1.9275,.99,1.269,True)
                wood.box('oldcap',(x,.023,1.246),(1.16,.312,.092))
                continue
            h=2.287 if j==0 else 2.64
            holes.append((x-.655,x+.655,z,z+h))
            door(wood,x,0,z,1.31,h,.963 if j==1 and side<0 else .0)
        x=side*(W-1.064)
        z=L+1.821
        holes.append((x-.449,x+.449,z-.852,z+.852))
        doublelight(wood,x,0,z,.898,1.704,shade=True)
        pt=v(side*3.89,-.044,.3)
        trim.cylinder('iron',pt,pt-Y*.041,.018,12)
    brickface(g,-W,W,0,.537,H,holes)
    panel(g,'dampbase',-W,W,-.035,-.817,.581,holes,.415)
    trim.box('oldcap',(0,-.036,L+D.offset-.086),(2*B,.238,.172))
    g.done('十九栋 / 正立面逐皮错缝砖与砂浆',where)
    trim.done('十九栋 / 压顶腰线与两道窗台',where,edge=.006)
    wood.done('十九栋 / 朱红双扇窗与廊门',where,edge=.0025)
def gallery_arch(g,w,dep,rise,thick=.329,openZ=.215):
    # The voussoirs meet in radial joints aligned to the springing line.
    rad=w/2;axis=rise-rad
    path=[v(rad*cos(t),0,axis+rad*sin(t)) for t in np.linspace(0,pi,57)]
    crown=path+[v(-rad,0,L-.122),v(rad,0,L-.122)]
    g.extrude('duplex19',crown,Y*dep)
    for j in range(43):
        arc=[]
        for u,r in [(j+.018,rad),(j+.015,rad+.262),(j+.985,rad+.262),(j+.982,rad)]:
            arc.append(v(r*cos(u*pi/43),-.016,axis+r*sin(u*pi/43)))
        g.extrude('spandrel' if j%4 else 'kilnfired',arc,Y*.051)
    for k in (-1,1):
        g.box('post19',((rad+.132)*k,dep*.5,axis-.038),(.281,dep+.034,.076))
def bal(g,x0,x1,y,z,h,num=13):
    g.box('oldcap',(.5*(x0+x1),y,z+.056),(x1-x0+.28,.348,.124))
    g.box('oldcap',(.5*(x0+x1),y,z+h-.073),(x1-x0+.176,.338,.146))
    for j in range(num):
        x=mix(x0,x1,(j+.5)/num)
        g.box('oldcap',(x,y,z+h*.5),((x1-x0)/(num)*.54,.188,h-.131))
def ports(where):
    for side in (-1,1):
        g=Mesh();brick=Mesh();edge=Mesh()
        center=side*(B+P+.5*R)
        for h in (-1,1):
            x=center+h*(.5*R+.5*P)
            g.box('dampbase',(x,-DY+.5*P,.28),(P+.028,P+.027,.727))
            # Leave the perpendicular mortar panels inside the face brick.
            g.box('limebond',(x,-DY+.5*P,(.637+U+D.rail-.081)*.5),(P-.029,P-.029,U+D.rail-.081-.637))
            for angle in (0.,pi/2.,pi,pi*1.5):
                a=Mesh()
                blocks(a,'kilnfired',-P*.5,P*.5,-P*.5,.637,U+D.rail-.081,(),.236,.0717,.0068,.032,int(abs(x*6+angle)),False)
                brick.join(a,v(x,-DY+.5*P),rotz(angle))
            for z in (L+D.rail,U,U+D.rail):
                edge.box('oldcap',(x,-DY+P*.5,z-.074),(P+.076,P+.076,.148))
            x1=x+h*P*.5
            arc=Mesh()
            archspan=DY-P-.279
            if h==-side:
                gallery_arch(arc,archspan,.339,2.634)
                g.join(arc,v(x1,-.5*archspan-.279),rotz(pi/2.*h))
                g.box('duplex19',(x1-h*.168,-.14,L*.5),(.342,.281,L))
            else:
                # The two lateral vaults face the court. Each outer cheek is
                # solid at garden level, with an open balcony above it.
                span=DY-P
                g.box('limebond',(x1-h*P*.5,-.5*span,L*.5),(P-.036,span-.005,L-.032))
                for i in (-1,1):
                    face=Mesh()
                    blocks(face,'kilnfired',-.5*span,.5*span,0,.635,L-.018,(),.236,.0717,.0068,.034,int(107+26*h+3*i),False)
                    face.box('dampbase',(0,.027,.332),(span,.064,.61))
                    brick.join(face,v(x1-h*P*.5+i*.5*P,-.5*span),rotz(pi/2.*i))
            if h==1:bal(edge,center-R*.5,center+R*.5,-DY+.118,L,D.rail,12)
            for z in (L,U):
                a=Mesh();bal(a,-.5*archspan-.199,.5*archspan+.17,0,z,D.rail,11)
                edge.join(a,v(x1-h*.107,-.5*archspan-.279),rotz(pi/2))
        a=Mesh();gallery_arch(a,R,.341,D.arch)
        g.join(a,v(center,-DY))
        for z in (L,U):
            edge.block('oldcap',center-.5*R,center+.5*R,-DY,-DY+.277,z-.216,z-.017)
            edge.box('paint',(center,-DY*.49,z-.127),(R+P*1.72,DY-.087,.194))
            edge.box('floor',(center,-DY*.49,z+.011),(R+P*1.72,DY-.094,.023))
            lid=v(center,-DY*.604,z-.249)
            edge.cylinder('iron',lid+Z*.053,lid-Z*.021,.213,32)
            edge.ball('paint',lid-Z*.021,(.196,.196,.043),26,9)
            edge.ball('bronze',lid-Z*.066,(.022,.022,.013),11,6)
        g.box('floor',(center,-DY*.495,.104),(R+2*P,DY+.021,.248))
        g.box('step',(center,-DY-.185,.062),(R+.144,.425,.153))
        bal(edge,center-R*.5,center+R*.5,-DY+.118,U,D.rail,12)
        x=center-side*(R+P)*.5
        plaque=('a38c5b',.352,.744)
        edge.box(plaque,(x,-DY-.039,2.375),(.779,.036,.525))
        for sx in (-1,1):
            for sz in (-1,1):
                q=v(x+.345*sx,-DY-.057,2.375+sz*.213)
                edge.ball('bronze',q,(.009,.004,.009),10,5)
        pos=v(x,-DY-.061,2.36)
        if side<0:
            for text,z,size in [('全国重点文物保护单位',.139,.055),('武汉大学早期建筑',.046,.067),('周 恩 来 故 居',-.048,.077)]:
                label(text,'bronze',pos+Z*z,size,where,extrude=.001)
        else:label('周恩来故居','oldred',pos,.087,where,spacing=1.24)
        outer=center+side*.5*(R+P)
        if side<0:
            for i in [-1,1]:
                q=v(outer+i*.256,-DY-.039,2.378)
                edge.box(('8c744b',.407,.61) if i<0 else ('786845',.428,.628),q,(.492,.036,.415))
                if i>0:label('湖北省爱国主义教育基地','oldred',q-Y*.022,.039,where)
                else:label('武汉大学','bronze',q-Y*.022,.047,where)
        else:
            # Earthenware pot visible in the shadow of the blank cheek.
            pot=v(center+.5*R-.24,-1.187,.229)
            edge.lathe('clay',pot,[(.107,0),(.14,.201),(.154,.207),(.154,.238),(.135,.238),(.119,.196)],18)
            edge.cylinder('loam',pot+Z*.18,pot+Z*.201,.119,17)
            for j in range(17):
                q=polar(2.39*j);o=pot+Z*.201
                edge.tube(('495a35',.63),[o,o+q*.043+Z*.133,o+q*.158+Z*(.264+.06*cos(j))],[.002,.009,.0002],5)
        g.done('双门廊 / 砌筑弧券',where)
        brick.done('双门廊 / 砖墩',where)
        edge.done('双门廊 / 两层压顶和石栏',where,edge=.0045)


def back(where):
    g=Mesh();ret=Mesh()
    for side in (-1,1,0):
        sidewall=bool(side)
        w=DEP*.5-.32 if sidewall else W
        gl=Mesh();holes=[]
        rows=[(-2.663,.788),(0,1.076),(2.649,.917)] if sidewall else [(-8.,1.2),(-4.83,1.102),(-2.14,1.285),(2.14,1.285),(4.83,1.102),(8.,1.2)]
        for j,(z,h)in enumerate([(.23,1.20),(L,.996),(U,.962)]):
            if j==0 and not sidewall:continue
            for k,(x,dx)in enumerate(rows):
                if j==1 and not sidewall and k in (1,4):
                    holes.append((x-.706,x+.706,L,L+2.549));door(gl,x,0,L,1.412,2.549);continue
                if j==0 and k==1:continue
                hh=1.48 if j==0 else 1.862
                holes.append((x-dx*.5,x+dx*.5,z+h,z+h+hh))
                doublelight(gl,x,0,z+h+hh*.5,dx,hh,j==0,.179 if side==1 and k==2 else 0.,j==1 and k==0)
        brickface(gl,-w,w,0,-.713,H,holes,False)
        panel(gl,'oldcap',-w,w,-.044,L+D.rail-.165,L+D.rail,holes,.079)
        panel(gl,'dampbase',-w,w,-.049,-1.127,.574,holes,.363)
        loc=v(side*W,DEP*.5) if sidewall else v(0,DEP)
        if sidewall:
            gl.extrude('duplex19',[(-DEP*.5,0,H-.003),(0,0,H+1.958),(DEP*.5,0,H-.003)],Y*.332)
        g.join(gl,loc,rotz(side*pi/2. if side else pi))
    for x in (-4.83,4.83):
        ret.box('step',(x,DEP+.843,L-.172),(2.219,1.693,.333))
        ret.box('step',(x,DEP+1.824,L-.316),(2.279,.293,.341))
    g.done('十九栋 / 山墙与北侧高台出入口 · 推演',where,edge=.002)
    ret.done('十九栋 / 后门小平台',where,edge=.016)
def landing(g,x,z,top):
    dy=.271;step=(top-z)/20.
    for flight in (0,1):
        side=1 if not flight else -1
        x0=x-side*.637
        z0=z+flight*step*10
        start=3.509+flight*dy*10.
        for j in range(10):
            y=start+side*(j+.5)*dy
            height=z0+step*(j+1)
            g.box('walnut',(x0,y,height-.029),(1.227,dy+.038,.058))
            g.box('cedar',(x0,y-side*dy*.463,height-.093),(1.196,.031,step))
            for d in [-1,1]:
                a=v(x0+d*.583,y-side*.112,height)
                g.cylinder('mahogany',a,a+Z*.868,.022,8)
        for s in [-1,1]:
            startpt=v(x0+s*.583,start,z0+step+.868)
            endpt=startpt+v(0,10*dy*side,10*step)
            g.beam('mahogany',startpt,endpt,.078,.063)
            g.beam('cedar',startpt-Z*1.053,endpt-Z*1.053,.073,.118)
    g.box('walnut',(x,6.993,z+step*10-.105),(2.59,1.556,.21))
    for sign in [-1,1]:
        g.box('paint',(x+sign*1.351,5.646,(z+top)*.5),(.141,4.294,top-z))
def inset(where):
    g=Mesh();oak=Mesh()
    g.block('floor',-W,W,0,DEP,-.718,.232)
    g.box('wall',(0,DEP*.5,5.057),(.302,DEP-.618,9.742))
    for sign in [-1,1]:
        x=3.26*sign
        for base,top in [(.232,L+.025),(L+.025,U+.023),(U+.023,H-.048)]:
            landing(oak,x,base,top)
            for u,w,y0,y1 in [(0,W-.128,.181,3.509),(0,1.968,3.509,7.785),(4.552,W-.128,3.509,7.785),(0,W-.128,7.785,DEP-.109)]:
                g.box('walnut' if base>.5 else 'floor',v(sign*(u+w)*.5,(y0+y1)*.5,top-.117),(w-u,y1-y0,.233))
            wall=Mesh()
            cuts=[(-2.185,-1.078,base,base+2.135),(.579,1.771,base,base+2.135)]
            panel(wall,'paint',-3.817,3.811,0,base,top-.175,cuts,.139)
            for left,right,b,h in cuts:
                framed(wall,'mahogany',((left+right)*.5,0,(b+h)*.5),(right-left+.079,h-b+.132),.061,.191)
            g.join(wall,v(sign*5.348,4.132),rotz(pi/2))
            x0=7.136*sign
            for dx in (-.681,.681):
                for dy in (-.324,.324):
                    oak.box('cedar',(x0+dx,4.705+dy,base+.351),(.079,.079,.702))
            oak.box('oak',(x0,4.705,base+.742),(1.512,.821,.074))
            for i in range(3):oak.box('walnut',(x0-.243,4.718,base+.801+.036*i),(.249,.317,.036),.076*i)
            # Window seats on the shaded return.
            for a in (-1,1):
                p=v(x0+.177*a,4.705+.74*a,base)
                oak.box('mahogany',p+Z*.449,(.452,.441,.059))
                for i in (-1,1):
                    for j in (-1,1):oak.box('walnut',p+v(i*.187,j*.174,.213),(.038,.041,.426))
            if base>.5:
                oak.cylinder('iron',v(x0,4.71,top-.265),v(x0,4.71,top-.803),.006,6)
                oak.ball('paint',v(x0,4.71,top-.814),(.149,.149,.122),14,8)
    g.done('十九栋 / 双户三层与阁楼 · 室内格局推演',where)
    oak.done('十九栋 / 折返梯与木桌椅 · 推演',where,edge=.0035)
def roof(where):
    tile=Mesh();g=Mesh();others=Mesh()
    run=DEP*.5+D.eave
    width=2*W+D.eave*2
    rise=2.112
    pos=v(0,DEP*.5,H+.057)
    rng=random.Random(325)
    for side in (-1,1):
        src=pos+v(0,run*side,.061)
        target=pos+Z*rise
        vec=(target-src).normalized()
        width0=width*.5
        q=Q(X,-side*atan2(rise-.061,run))
        length=(target-src).length
        g.box('cedar',(target+src)*.5,(width-.036,length,.098),q)
        g.box('crest19',src,(width,.098,.198))
        g.box('mahogany',src+v(0,side*.069,-.058),(width+.061,.064,.076))
        for x in np.linspace(.126-width*.5,width*.5-.126,48):
            g.box('walnut',(target+src)*.5+v(x,0,-.118),(.088,length+.004,.152),q)
        for i in range(20):
            for j in range(89):
                k=i*89+j
                x=mix(-width0,width0,(j+.5)/89)
                c=mix(src,target,(i+.5)/20)+v(x,0,.097+rng.uniform(-.004,.006))
                t=q@Q(X,.066*side)
                m=rng.choice(['slate19',('tint','slate19',.826),('tint','slate19',.731),('tint','slate19',1.176)])
                tile.box(m,c,(width/89-.002,length/20+.052,.042),t)
                tile.cylinder(m,c-X*.096-vec*.139+Z*.016,c-X*.096+vec*.14+Z*.026,.034,7,.028)
        for s in (-1,1):
            g.box('mahogany',(target+src)*.5+v(s*(width0-.064),0,-.042),(.103,length+.034,.212),q)
    for i in range(76):
        c=pos+v((i-37.5)*width/76.,0,rise+.142)
        g.cylinder('crest19',c-X*.141,c+X*.141,.111,9,.122)
    for i in (-1,1):
        pt=pos+v(i*4.221,.247,.833)
        others.box('duplex19',pt+Z*1.13,(.824,.597,2.431))
        others.box('oldcap',pt+Z*2.362,(.943,.686,.142))
        others.box('void',pt+Z*2.433,(.534,.321,.016))
    g.done('山居 / 出挑檩木与山墙封檐',where,edge=.006)
    tile.done('山居 / 两坡逐行红褐色屋瓦',where)
    others.done('山居 / 屋脊砖烟囱 · 推演',where,edge=.018)
@lru_cache(None)
def house():
    surface()
    dst=asset('第一区 / 十九栋')
    front(dst);ports(dst);back(dst);inset(dst);roof(dst)
    return dst


@lru_cache(None)
def neighbour(number):
    """Flanking houses. 18 and 20 have different entrances and sill heights."""
    import ornament
    if 'kilnfired' not in mats.CACHE:surface()
    dst=asset('林中 / '+str(number)+'栋')
    spec={18:(8.694,4.858),20:(8.455,4.529),21:(6.348,2.796),17:(7.687,2.95)}
    w,d=spec[number]
    g=Mesh();trim=Mesh();roofing=Mesh()
    is20=number==20
    a=2.79 if is20 else 3.17
    b=a+3.401
    e=b+3.283
    g.box('dampbase',(0,0,-1.12),(2*w+.03,2*d+.03,2.72))
    for side in range(4):
        q=rotz(side*pi/2)
        x0,y0=(w,d) if side%2==0 else (d,w)
        face=Mesh();holes=[]
        for j,z in enumerate((0,a,b)):
            if side%2:
                pattern=[-1.192,1.179] if number!=20 else [0.]
            else:pattern=[x0*(k-2)*.369 for k in range(5)]
            for n,x in enumerate(pattern):
                entrance=side==0 and ((number==18 and n==2 and j==1) or (n==1 and j==0 and number!=18) or (n==4 and j==0 and number==18))
                if entrance:
                    holes.append((x-.777,x+.777,z,z+2.452))
                    door(face,x,0,z+.034,1.55,2.417,.22)
                else:
                    sill=z+(.756 if j==0 else .922);hi=1.299 if j==0 else 1.683
                    w1=1.41 if n%2==0 else .995
                    if number==20 and j==1 and side==0 and n==0:w1=2.818
                    holes.append((x-w1*.5,x+w1*.5,sill,sill+hi))
                    doublelight(face,x,0,sill+hi*.5,w1,hi,j==0,.187 if (j+n)%4==1 else .0,True)
        brickface(face,-x0,x0,0,0,e,holes,False)
        panel(face,'oldcap',-x0,x0,-.058,a+.088,a+.18,holes,.109)
        if side%2:
            face.extrude('duplex19',[(-x0,0,e),(0,0,e+1.89),(x0,0,e)],Y*.334)
        if side==0:
            if number==18:
                for h in (a,b):
                    face.block('riser',w-2.94,w,-1.384,.04,h-.164,h)
                    bal(face,w-2.817,w-.12,-1.276,h,.983,10)
                for xx in (w-2.94,w-.139):
                    face.box('duplex19',(xx,-1.186,e*.501),(.311,.313,e))
                for j in range(18):
                    face.box('riser',(0,-.971-j*.278,a-(j+.5)*a/18),(1.911,.284,a/18+.128))
                face.box('floor',(0,-.41,a-.112),(1.908,.826,.224))
                for s in (-1,1):
                    face.cylinder('iron',v(s*.905,-.88,a+.9),v(s*.905,-5.96,.885),.033,8)
                face.cylinder('noglass',v(.31*w,-.016,b+1.462),v(.31*w,-.064,b+1.462),.269,26)
                label('18','paint',v(.31*w,-d-.073,b+1.462),.316,dst)
            if number==20:
                for s in (-1,1):
                    for z in [.874,4.82]:
                        pt=v(4.793*s,-.225,z)
                        face.box('paint',pt,(.877,.445,.674))
                        for j in range(9):face.box('steel',pt+v(0,-.239,.047*(j-4)),(.737,.024,.022))
                        face.cylinder('iron',pt+v(.456,-.034,0),pt+v(.483,-.034,-.484),.031,7)
        g.join(face,q@v(0,-y0),q)
    for x in (-1,1):
        th=atan2(1.927,d+.67)
        c=v(0,x*(d+.67)*.5,e+.948);q=Q(X,-x*th)
        ln=(d+.67)/cos(th)
        g.box('mahogany',c,(w*2+1.327,ln,.159),q)
        for k in range(17):
            roofp=c+q@v(0,x*ln*((k+.5)/17.-.5),.114)
            roofing.box(('tint','slate19',1.+.072*sin(7.*k)),roofp,(w*2+1.352,ln/17+.026,.069),q@Q(X,x*.088))
        for i in range(77):
            pt=c+q@v((w+.67)*(i-38)/38,0,.143)
            roofing.cylinder('slate19',pt-q@Y*(ln*.5+.021),pt+q@Y*(ln*.5+.021),.056,7)
        trim.box('duplex19',(x*3.421,.124,e+1.04),(.982,.688,4.481))
        trim.box('oldcap',(x*3.421,.124,e+3.32),(1.081,.778,.122))
    for z in (0,a,b,e):
        g.box('cedar',(0,0,z-.099),(2*w-.26,2*d-.26,.199))
    g.done('山墙与正立面 / '+str(number),dst)
    roofing.done('叠瓦与檐口',dst)
    trim.done('烟道',dst,edge=.009)
    return dst
