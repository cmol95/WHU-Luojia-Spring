"""总馆 / 19:30. Desk coordinates are centred on the resting reader."""
from geo import *
from dataclasses import replace
from functools import lru_cache
import actors, cine, unit, mats, lake
SEAT=.441
TABLE=.753
EDGE=-.412
def style(spec,joints,parts):
    import numpy as np
    x,faces,_,_=parts[spec.haircut]
    origin=joints['head'][0]
    a=x-origin
    parent=list(range(len(x)))
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for i,*rest in faces:
        for j in rest:parent[root(j)]=root(i)
    indices=np.array(list(map(root,range(len(x)))))
    mask=np.isin(indices,np.unique(indices[a[:,2]<-.097]))
    raw=a[mask]
    t=np.clip((.09-raw[:,2])/.322,0.,1.1)
    theta=np.pi*.65+t*7.67
    r=.0225+.005*np.sin(t*np.pi)+raw[:,0]*.912
    shift=raw[:,1]-np.interp(t,[0,.18,.31,.54,.7,.87,1.],[.116,.121,.129,.134,.14,.138,.134])
    a[mask,0]=r*np.cos(theta)
    a[mask,1]=.114+.019*t+shift*.856
    a[mask,2]=.065+r*np.sin(theta)
    x[mask]=origin+a[mask]
    for side,sign in [('.L',1),('.R',-1)]:
        ctr=joints['eye'+side][0]
        for feature in ('female','eyelashes01','high-poly'):
            pts=parts[feature][0]
            dx,dy,dz=(pts-ctr).T*1000
            u=(dx*sign-1.2)/14.8
            band=np.clip((1.28-np.abs(u))*4.6,0,1)*np.clip((-dy+1.)/6.,0,1)
            fall=np.clip((15.-abs(dz))/10.,0,1)**1.23
            line=-2.48+.86*u+1.91*(u*u)
            if feature=='high-poly':
                pts[:,1]+=np.clip((.048-np.abs(dx/1000.))/.024,0,1)*.004
                continue
            if feature=='eyelashes01':
                pts[:,2]+=band*(line+.126*(dz-1)-dz)*.001
            else:
                seam=dz-(-.32+1.1*u)
                target=line+.16*seam-.81*np.sign(seam)
                pts[:,2]+=band*fall*(target-dz)*.001
                pts[:,1]+=band*fall*fall*np.where(seam>0,.00026,-.001268)

def doze(player,f):
    t=(f-1)/24
    a=sin(t*1.388-1.76)
    rest=player.rest
    rib=rotz(.022)@Q(X,.913+a*.0038)
    face=Q(X,1.4242-.01435*a)@rotz(.831)@Q(Y,.047)
    outline=dict(offset=.099,hips=Q(X,.138),spine=Q(X,.73-a*.00458),rib=rib,face=face,tail=face)
    ctl={'resting':outline,'grip':.192}
    for side,s in [('.L',1),('.R',-1)]:
        p=(.033,-.526,.7863) if s>0 else (-.034,-.645,.7851)
        pole=(1.,-.819,-.116) if s>0 else (-.773,-1.734,-.332)
        ctl['pole'+side]=rib.inverted()@v(*pole)
        ctl[side]=p
        i=lambda j:rest[j+side][0]
        axis=i('finger3-1')-i('palm')
        thumb=i('finger2-1')-i('finger5-1')
        palm=v(-s,-.036*s,-.13 if s>0 else -.126)
        q=actors.align(axis,palm,thumb,v(-.04,1.,.028))
        fingers={}
        for k in range(1,6):
            y=.067*(3-k)-.036*s
            if k==1:fingers[k]=[v(-s,.538,-.234),v(-s,.667,-.116),v(-s,.538,-.046)]
            else:fingers[k]=[v(-s,y,-.112),v(-s,y,-.218),v(-s,y,-.069)]
        ctl['hand'+side]=[q,fingers]
    return ctl
def limit_table(pl):
    # Actor-space SDF. Compress the undersides of the cuffs on the last 4mm
    # of contact; ignore legs and any geometry behind the near side of the table.
    g=bpy.data.node_groups.new('阅览桌 / 袖口与掌心','GeometryNodeTree')
    for mode in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=mode,socket_type='NodeSocketGeometry')
    def node(name,x,y):
        n=g.nodes.new(name);n.location=(x,y);return n
    def wire(a,b):
        if isinstance(a,(float,int)):b.default_value=a
        else:g.links.new(a,b)
    def fn(t,a,b,x,y):
        n=node('ShaderNodeMath',x,y);n.operation=t
        wire(a,n.inputs[0]);wire(b,n.inputs[1]);return n.outputs[0]
    inn=node('NodeGroupInput',-165,530)
    out=node('NodeGroupOutput',1340,332)
    point=node('GeometryNodeInputPosition',-936,42)
    xyz=node('ShaderNodeSeparateXYZ',-747,49)
    wire(point.outputs[0],xyz.inputs[0])
    distance=fn('SUBTRACT',TABLE+.00012,xyz.outputs[2],-495,170)
    hold=fn('MAXIMUM',distance,0.,-306,170)
    avg=fn('ABSOLUTE',distance,0.,-306,-67)
    t=fn('MAXIMUM',0.,fn('SUBTRACT',1.,fn('MULTIPLY',avg,231.,-107,-66),85,-60),270,-55)
    rise=fn('ADD',hold,fn('MULTIPLY',.0011,fn('MULTIPLY',t,t,451,-50),632,-45),825,124)
    isTop=fn('GREATER_THAN',xyz.outputs[2],.661,-482,-287)
    inTable=fn('LESS_THAN',xyz.outputs[1],EDGE+.008,-482,-476)
    ok=fn('MULTIPLY',isTop,inTable,-263,-327)
    off=node('ShaderNodeCombineXYZ',1006,130)
    wire(rise,off.inputs[2])
    op=node('GeometryNodeSetPosition',1172,414)
    wire(inn.outputs[0],op.inputs[0]);wire(ok,op.inputs['Selection'])
    wire(off.outputs[0],op.inputs['Offset']);wire(op.outputs[0],out.inputs[0])
    for o in pl.ob.children:
        if 'casual' in o.name or o.name.endswith(' / female'):
            m=o.modifiers.new('袖口 / 软接触','NODES');m.node_group=g
def sleeper(where):
    spec=replace(actors.member('晴'),pack='',fingers=True,sleeping=True,name='歇一会儿',jacket='576c73')
    pl=actors.Player(spec,where,lod=0)
    pl.ob['resting']=True
    styling(pl,where)
    pl.animate('sleep',chair=SEAT,custom=lambda f:doze(pl,f),rate=2)
    lake.settle(pl,SEAT)
    limit_table(pl)
    for k,(p,q) in pl.history[1].items():
        if k.startswith(('head','neck','chest','fore','arm','palm','finger3-1','tail')):print('sleeper',k, *(round(z,4) for z in p))
    return pl

def styling(pl,where):
    # Discrete stray hairs caught by raking light. The hair pin, tie and petal move with the skull.
    import sakura
    r=random.Random(8845)
    g=Mesh()
    for col in ['171719','241814','2e201d','221716','362223','47302a']:
        mats.define('wisp'+col,mats.plain('蓬松发丝 / '+col,col,.448,.029,**{'Coat Weight':.424,'Coat Roughness':.33}))
    def color():return r.choice(['wisp171719','wisp241814','wisp2e201d','wisp221716','wisp362223','wisp47302a'])
    cap_hairs(pl,where,color)
    for i in range(145):
        a=r.random()*tau
        zeta=r.random()*tau
        lift=r.uniform(.001,.008);t=r.uniform(.0074,.0168)
        line=[];rs=[]
        for j in range(22):
            u=j/21;theta=a+u*3.84
            k=theta*1.88+zeta
            d=.025+(t+lift)*cos(k)
            line.append(v(d*cos(theta),.124+(t+lift)*sin(k),.065+d*sin(theta)))
            rs.append(.000225*(.32+.68*sin(pi*u)**.31))
        g.tube(color(),line,rs,5)
    for i in range(15):
        s=(-1)**i
        w=r.uniform(-.009,.009);y=r.uniform(-.005,.005)
        line=curve([(s*.032,.098,.079+y),(s*.062,.063,.085+w),(s*.075,.018+y,.063+w),
                    (s*(.071+w*.24),-.017+y,.043+w),(s*.066,-.032+y,.019+w),
                    (s*(.068+w*.4),-.037+y,.004+w),(s*(.063+w*.52),-.031+y,.002+w)],4)
        g.tube(color(),line,[.00019*(1.-(j/(len(line)-1))**6)+.000013 for j in range(len(line))],5)
    for s in [-1,1]:
        for i in range(6):
            a=i*.397
            nodes=curve([(s*.061,.039,.043),(s*(.063+.002*sin(a)),.033,.019),(s*(.059+.007*cos(a)),.025-.009*cos(a),-.011),
                         (s*(.057+.006*cos(a)),.009-.012*cos(a),-.035),(s*(.06+.014*cos(a)),-.022-.012*cos(a),-.057)],3)
            g.tube(color(),nodes,[.000176*(1.-(j/len(nodes))**3)+.000015 for j in range(len(nodes))],4)
    g.ball(('211b1b',.46),(.0,.119,.064),(.034,.029,.031),24,16)
    g.tube(('736048',.36,.42),[v(.027*cos(a*tau/32),.109,.062+.029*sin(a*tau/32)) for a in range(33)],.0031,8)
    for i in range(2):
        g.tube(('99815c',.296,.75),[v(.053,.081+i*.006,.072),v(.063,.072+i*.006,.086),v(.059,.054+i*.006,.107)],.00127,8)
    ob=g.done('鬓角与发夹',where)
    pl.attach('head',ob)
    g=Mesh()
    sakura.petal(g,r,v(0,0,0),Q(X,-pi/2),size=.01471,half=.00575,bend=.0018,level=0,pink=.344,free=True)
    card=g.done('花瓣 / 在发结间',where)
    pl.attach('head',card,v(.0345,.1361,.0698),Q(Y,.457)@Q(X,.073))

# Desk co-ordinates. -X points west to the glazed exterior plane, +Y north.
# This is the same 3.6236 m grid as the southernmost western elevation in S32.
BAY=(57.38-21.144)/10
LIBX=40.48
LIBY=1.638
FLOOR=4.56
GLAZING=.414-.036-LIBY
CENTER=LIBX-(21.144+BAY*5.5)
PITCH=3.832
SILL=(2.778+PITCH-FLOOR)-2.457*.5
D0=-.672
D1=1.099
FAR=EDGE-1.173
def palette():
    mats.interior_woods()
    for k,c,r,m in [
        ('reader_slip','eee8d9',.72,0),('reader_rim','3c4643',.299,.644),
        ('reader_steel','5c6767',.332,.86),('reader_brass','bc9761',.292,.804),
        ('reader_table','bbbdaf',.649,.412),('reader_spacer','8a8b82',.522,.14),
        ('reader_cream','e5dfd2',.509,.086),('reader_shade','2b473f',.281,.612),
        ('reader_silver','b0b7b7',.412,.83),('reader_cable','242522',.723,.078),
        ('reader_glue','d4c7a7',.794,0),('reader_label','f0ebe1',.612,.0),
        ('reader_mark','396687',.537,.0),('reader_foot','414948',.342,.32),
        ('reader_chair','d7dbd0',.493,.183),('reader_can','518484',.273,.64)]:
        mats.define(k,mats.plain('晚自习 / '+k,c,r,m))
    m,n=mats.make('暮色 / 窗玻璃','445260')
    rough=n.noise(n.coord(),87,3.2,.46)
    tint=n.pbr('8499b0',.103,.683,n.bump(rough,.00013,.3),**{'Coat Weight':.6})
    gl=n.shader('BsdfTransparent',Color='dfeff9')
    n.output(n.blend(tint,gl,.841))
    mats.define('reader_window',m)
    m,n=mats.make('书口 / 纸浆层','e9e2d4')
    y=n.noise(n.scale(n.coord(),(.007,.007,1.)),1745,1.9,.641)
    n.output(n.pbr(n.mix('b9a384','fcf3e9',n.ramp(y,.012,.877)),.891,nrm=n.bump(y,.000041,.745)))
    mats.define('reader_pages',m)
def chair_prototype():
    g=Mesh()
    for s in (-1,1):
        p=v(s*.184,0,0)
        for j in (-1,1):
            g.cylinder('reader_steel',p+v(s*.013,j*.181,.013),p+v(0,j*.149,SEAT-.027),.0115,14)
            g.cylinder('reader_foot',p+v(s*.013,j*.181,0),p+v(s*.013,j*.181,.019),.013,14)
        g.cylinder('reader_steel',p+v(0,.148,.362),p+v(0,.227,.824),.0113,14)
        g.cylinder('reader_steel',p+v(0,-.151,SEAT-.041),p+v(0,.16,SEAT-.041),.0113,14)
    g.box('reader_chair',(0,.021,SEAT-.016),(.453,.384,.032))
    for i in (0,1,2,3):
        g.box('reader_chair',(0,.192+.011*i,.663+.059*i),(.393,.029,.057),Q(X,-.177))
    return g
def tabletop():
    g=Mesh()
    g.block('oak',D0,D1,FAR,EDGE,TABLE-.041,TABLE)
    for x0 in [D0+.068,D1-.068]:
        for y in (FAR+.077,EDGE-.077):
            g.box('reader_table',(x0,y,(TABLE-.041)*.5),(.047,.059,TABLE-.041))
            g.cylinder('reader_foot',v(x0,y,0.),v(x0,y,.024),.027)
        g.box('reader_table',(x0,(FAR+EDGE)*.5,TABLE-.079),(.042,EDGE-FAR-.109,.076))
    for y in [FAR+.134,EDGE-.134]:
        g.block('reader_table',D0+.079,D1-.079,y-.018,y+.018,TABLE-.103,TABLE-.048)
    return g
def room(stage):
    import main_library as lib, garden
    lib.material()
    sc=bpy.context.scene
    sc['library_anchor']=tuple(lib.pos(LIBX,LIBY,FLOOR))
    sc['local_to_campus_degrees']=degrees(lib.angle+pi/2)
    sc['window_grid_m']=BAY
    win=layer('西窗 / 青灰蓝调',stage)
    g=Mesh();w=Mesh()
    plane=GLAZING
    y0=LIBX-57.38;y1=LIBX-21.144
    base=plane+.061;cap=plane+.346
    for i in range(10):
        cy=LIBX-(21.144+BAY*(i+.5))
        z=SILL+2.457
        g.block('paint',base,cap,cy-BAY*.5,cy-.868,0.,3.503)
        g.block('paint',base,cap,cy+.868,cy+BAY*.5,0.,3.503)
        g.block('paint',base,cap,cy-.868,cy+.868,0.,SILL)
        g.block('paint',base,cap,cy-.868,cy+.868,z,3.503)
        g.box('reader_spacer',(cap-.156,cy,SILL-.024),(.439,1.894,.051))
        g.box('reader_steel',(cap+.043,cy,3.368),(.088,1.946,.073))
        for j in [-1.,0.,1.]:
            w.box('reader_rim',(plane-.026,cy+.87*j,SILL+1.2285),(.143,.048,2.492))
            w.box('reader_rim',(plane-.026,cy,SILL+1.2285*(j+1.)),(.143,1.765,.049))
        for j in [.5,1.5]:
            for k in [-1,1]:
                w.box('reader_window',(plane,cy+.435*k,SILL+j*1.2285),(.004,.844,1.201))
                w.box('reader_foot',(plane+.024,cy+.435*k,SILL+j*1.2285-.582),(.038,.814,.016))
        for k in [-1,1]:
            w.cylinder('reader_rim',(plane+.076,cy+.061*k,1.291),(plane+.143,cy+.061*k,1.291),.0151,12)
            w.cylinder('reader_rim',(plane+.134,cy+.061*k,1.191),(plane+.134,cy+.061*k,1.291),.0107)
        dy=(.21,.46,.72,.558,.31,.35,.584,.301,.384,.59)[i]
        g.box('reader_cream',(cap+.043,cy,3.382-dy*.5),(.014,1.893,dy))
        g.box('reader_spacer',(cap+.045,cy,3.38-dy),(.021,1.915,.026))
        w.cylinder('reader_cream',(cap+.058,cy+.941,3.286),(cap+.058,cy+.941,1.713),.0027,6)
        w.cylinder('reader_cream',(cap+.085,cy+.941,3.286),(cap+.085,cy+.941,1.713),.0027,6)
        w.ball('reader_cream',(cap+.071,cy+.941,1.711),(.018,.006,.009))
    g.box('reader_rim',(cap+.008,.5*(y0+y1),.072),(.024,y1-y0,.144))
    g.block('granite',plane,19.,y0,y1,-.061,0)
    g.block('paint',plane,19.,y0,y1,3.468,3.548)
    for y in [y0,y1]:g.block('paint',base,19.,y-.094,y+.094,0.,3.524)
    g.block('paint',18.89,19.,y0,y1,0.,3.524)
    for i in range(-27,32):w.box('reader_spacer',(9.,i*.6,3.463),(20.371,.014,.014))
    for i in range(-1,31):w.box('reader_spacer',(i*.6,1.2,3.463),(.014,36.,.014))
    for i in range(5):
        cy=CENTER+(i-2)*BAY*2
        g.box('paint',(5.,cy,1.736),(.576,.576,3.482))
    for x in [0.,3.6,7.2,10.8,14.4]:
        for i in range(-4,5):
            y=.9+i*3.6
            w.box('reader_spacer',(x,y,3.434),(.596,1.198,.063))
            w.box(('light','ffe9cf',2.467),(x,y,3.405),(.512,1.097,.029))
    g.done('窗洞、墙裙、卷帘',win,edge=.006)
    w.done('框料、把手与拉链',win,edge=.0018)
    world=layer('记忆里的西窗 / 树丛',stage)
    g=Mesh();r=random.Random(321)
    g.block(('26332a',.91),-85.,-1.37,-51.,51.,-5.88,-4.7)
    for i in range(10):
        x=-22.-r.random()*10
        y=-36+i*7.3;h=r.uniform(2.8,10.)
        g.box('libstone',(x-4,y,-5+h*.5),(7.2,8.3,h))
        for j in range(3):
            for k in range(4):
                if r.random()<.338:continue
                p=(x-.366,y+(k-1.5)*1.73,-3.+3*j)
                if p[2]>h-5.:continue
                g.box(('light',r.choice(['f8b97b','fdc479','f0c793','b0d9f2']),r.uniform(3.,8.41)),p,(.146,1.024,1.127))
        for z in range(2):
            t=v(r.uniform(-17.,-12.) if z else r.uniform(-10.,-6.),y+r.uniform(-1.34,1.72),-4.847)
            put(garden.tree('camphor' if z==1 else 'plane',32+(i+z*9)%4,3 if z else 2),'树影',world,t,r.random()*tau,r.uniform(.57,.916))
        for j in [0,1]:
            pos=v(-13.-6*j,y+r.uniform(-2.08,2.28),r.uniform(-1.42,-.107))
            g.cylinder('reader_rim',v(pos.x,pos.y,-4.75),pos,.056)
            g.ball(('light',r.choice(['e9c78c','fff3c8','bad9f9']),r.uniform(5,14)),pos,.091)
    g.done('西窗外 / 路灯和远楼推演',world)


BOOKS=['7c443b','415660','757c6c','9c783e','c6c1a9','943329','30403c','2a3338','dcd3b8','885442','b1a891','5c6d75','40535d','38535e','4c5548','47575b']
def stacks(where):
    shelves=[]
    for k in range(4):
        g=Mesh();r=random.Random(78+k)
        for x in [-.439,.439]:
            g.box('reader_table',(x,0,1.086),(.029,.604,2.172))
            for j in range(27):
                for y in [-.228,.228]:g.box('reader_spacer',(x+.015,y,.215+j*.068),(.006,.008,.021))
        for z in range(7):
            h=.138+.324*z
            g.box('reader_table',(0,0,h),(.87,.582,.029))
            g.box('reader_spacer',(0,0,h+.028),(.87,.01,.027))
            if z==6:break
            for s in [-1,1]:
                x=-.418
                while x<.378:
                    a=r.uniform(.0111,.0371);b=r.uniform(.154,.236);d=r.uniform(.197,.279)
                    mat=(r.choice(BOOKS),.533,.072)
                    count=r.randrange(1,8)
                    for i in range(count):
                        if x+a>.414:break
                        p=v(x+.5*a,s*(b*.5+r.uniform(.018,.035)),h+.015+.5*d)
                        g.box(mat,p,(a,b,d))
                        g.box('reader_label',p+v(0,s*(b*.5+.001),-.5*d+.045),(a*.972,.003,.025))
                        for j in [-1,1]:
                            g.box('reader_mark',p+v(0,s*(b*.5+.003),-.5*d+.045+j*.0105),(a*.972,.0015,.0022))
                        if i%2==0:g.box('reader_glue',p+v(0,s*(b*.5+.001),.224*d),(a*.29,.0018,.057))
                        x+=a+.00135
                    x+=r.uniform(.002,.024)
        shelves.append(g.mesh('A3 / 语言文字 第%d列'%k))
    for i in range(4):
        for j in range(3):
            for k in range(-2,3):
                pos=v(i*3.8+2.41,4.14+5.89*j+.913*k,0.)
                put(shelves[(i*11+j*3+k)%4],'总馆 / 双面书架',where,pos,pi/2)
def desk_rows(where):
    top=tabletop().done('阅览桌 / 1',where,edge=.0038)
    chair=chair_prototype().done('阅览椅 / 1',where,edge=.0074)
    r=random.Random(86252)
    for i in range(-3,4):
        for j in range(3 if i<1 else 1):
            org=v(3.584*j,3.737*i,0)
            if (i,j)!=(0,0):put(top,'阅览桌',where,org)
            for k in range(2):
                for h in range(2):
                    if i==j==k==h==0:continue
                    p=org+v(.763*h+r.uniform(-.072,.034),(FAR+EDGE)*k+(-1)**k*r.uniform(.06,.214),0.)
                    put(chair,'阅览椅',where,p,pi*k+r.uniform(-.095,.131))
            if i or j:
                for h in range(2):
                    p=org+v(r.uniform(-.421,.79),r.uniform(FAR+.27,EDGE-.27),0.)
                    stack(where,p.xy,r.randrange(2,5),251+i*4+j*3+h)
def stack(where,xy,count,seed,theta=0,top=TABLE):
    r=random.Random(seed)
    for i in range(count):
        g=Mesh()
        x,y=xy
        a=r.uniform(.132,.195);b=a*r.uniform(1.284,1.485);h=r.uniform(.018,.045)
        c=(r.choice(BOOKS),.526,.042)
        g.box('reader_pages',(0,0,h*.5),(a-.005,b-.004,h-.0026))
        for z in [.00068,h-.00068]:
            g.box(c,(0,0,z),(a,b,.00136))
        g.box(c,(-.5*a,0,h*.5),(.0054,b,h-.001))
        g.box('reader_label',(-.5*a-.0025,-.5*b+.032,h*.5),(.0011,.028,h*.98))
        g.box('reader_mark',(-.5*a-.003,-.5*b+.022,h*.5),(.0011,.003,h*.98))
        if r.random()<.47:
            y=r.uniform(-.31,.33)*b;z=h*r.uniform(.49,.84)
            size=r.uniform(.0046,.0086)
            g.grid((r.choice(['bb946a','bf796a','507a6d','b2a67a']),.721),[[(a*.5+x,y+j*size,z-d) for x,d in [(-.004,0.),(.002,0.),(.006,.0007),(.009,.0029)]] for j in [-.5,.5]])
        g.done('开架 / 书脊与索引贴',where,v(x+r.uniform(-.011,.012),y+r.uniform(-.009,.009),top),theta+r.uniform(-.144,.16),edge=.00048)
        top+=h
    return top
def desk_lamp(where,p):
    stem='reader_brass';green='reader_shade';c='reader_cable'
    g=Mesh()
    g.lathe(green,ORIGIN,[(.089,0),(.091,.003),(.091,.011),(.087,.018),(.06,.022),(.038,.029),(.028,.036)],52)
    g.lathe(stem,ORIGIN,[(.091,.005),(.092,.007),(.091,.009)],52)
    g.lathe(stem,ORIGIN,[(.021,.029),(.021,.051),(.013,.054),(.009,.069),(.009,.365),(.014,.372)],32)
    g.lathe(green,ORIGIN,[(.016,.092),(.016,.339)],32)
    g.tube(stem,curve([(0,0,.362),(0,0,.419),(.021,0,.46),(.072,0,.49),(.149,0,.481),(.189,0,.443),(.19,0,.413)],7),.008,12)
    g.lathe(green,(.19,0,.441),[(.119,-.113),(.118,-.107),(.08,-.054),(.066,-.035),(.042,-.026),(.028,-.024),(.026,-.011),(.013,-.009)],48)
    g.lathe('reader_cream',(.19,0,.441),[(.115,-.114),(.113,-.105),(.078,-.054),(.061,-.036),(.041,-.028)],48)
    g.lathe(stem,(.19,0,.441),[(.119,-.116),(.12,-.115),(.12,-.111)],64)
    g.lathe(('light','ffe1a7',1.656),(.19,0,.441),[(.110,-.113),(.112,-.11)],48)
    g.cylinder(stem,(.015,.02,.033),(.015,.02,.051),.006)
    g.done('阅览灯 / 按键和搪瓷灯罩',where,p)
    g=Mesh()
    g.tube(c,curve([(-.04,0,.003),(-.127,-.023,.003),(-.18,-.055,.004),(-.23,-.067,.002),(-.252,-.067,-.024),(-.253,-.068,-.19),(-.223,-.078,-.354)],7),.00249,7)
    g.done('灯线',where,p)
    l=cine.light('阅览灯 / 纸上的暖光','AREA',p+v(.19,0,.323),'ffdda9',6.556,.195,
                 look=p+v(.402,.309,0),where=where)
    l.visible_glossy=False
    l.data.spread=radians(141)
    return p
def thermos(where,base):
    g=Mesh()
    g.lathe('reader_can',v(),[(.035,.001),(.0368,.003),(.0368,.164),(.0345,.172),(.032,.175),(.032,.188)],36)
    g.lathe('reader_silver',v(),[(.035,.0),(.0368,.001),(.0368,.006)],36)
    g.lathe('reader_silver',v(),[(.033,.177),(.033,.18)],36)
    g.lathe(('374e50',.37,.19),v(),[(.0328,.181),(.036,.182),(.0364,.222),(.0347,.225),(.028,.228)],40)
    g.box(('4b6260',.31,.17),(.024,0,.229),(.018,.038,.007))
    g.done('水杯 / 旋盖',where,base,edge=.0019)
PHOTO=v(.322,-.877,TABLE)
ANGLE=1.047
def photo(where):
    # Printed from the original shot through the phone's camera. The geometry of
    # the tilted print is independent of the live screen and has no screen controls.
    g=Mesh()
    g.block('walnut',-.045,.045,-.016,.016,0,.023)
    g.lathe('reader_brass',v(),[(.012,.023),(.011,.027),(.006,.03)],18)
    g.cylinder('reader_brass',v(0,0,.029),v(0,0,.048),.00144,8)
    for j in range(2):
        g.tube('reader_brass',[v(.008*cos(tau*i/24),j*.002-.001,.055+.008*sin(tau*i/24)) for i in range(25)],.00129,8)
    g.done('纪念照 / 黄铜夹',where,PHOTO,ANGLE,edge=.0008)
    anchor=PHOTO+rotz(ANGLE)@v(0,-.001,.05)
    q=rotz(ANGLE)@Q(X,-.1155)
    g=Mesh()
    g.box('reader_slip',(0,0,.0443),(.145,.00041,.0951))
    g.done('相纸 / 三月',where,anchor,q,edge=.00017)
    m,n=mats.make('早晨的取景框 / 留念','a68876')
    tex=n.tex(DATA/'props'/'handset'/'live06'/'s0042.png',n.n('TexCoord').outputs['UV'],box=False)
    n.output(n.pbr(n.tint(tex.outputs[0],(1.281,1.264,1.234)),.514,.02,**{'Coat Weight':.083,'Coat Roughness':.21}))
    g=Mesh()
    g.grid(m,[[(i*.0684,-.000244,.004+j*.0855) for i in [-1,1]] for j in [0,1]],sm=False)
    g.uv=[(0,0),(1,0),(0,1),(1,1)]
    ob=g.done('照片 / 两个人爬百步梯',where,anchor,q)
    ob['photographed_in']='S13'
    extra=cine.light('相纸反光 / 桌面跳光','AREA',PHOTO+v(.289,-.154,.146),'ffeada',.239,(.173,.146),
                look=PHOTO+Z*.088,where=where)
    extra.data.spread=radians(39);extra.visible_glossy=False
def spread(where,p):
    g=Mesh()
    for side in [-1,1]:
        g.box(('38443e',.614),(side*.071,0,.001),(.143,.212,.002))
        g.box('reader_pages',(side*.071,0,.0065),(.138,.207,.009))
        path=[];band=[]
        def hi(x):return .011+.0067*sin(.88*pi*x)**.48-.0026*x
        for j in range(8):
            path.append([v(side*(.001+.139*i/30),.206*(j/7-.5),hi(i/30)) for i in range(31)])
        g.grid('reader_slip',path,flip=side==-1)
        for j in range(24):
            y=.077-j*.0061
            first=3 if j%7 else 5;last=28 if j%7!=6 else 20
            for k in range(first,last):
                if (j*7+k*29)%37==0:continue
                x=k/30
                band.append(v(side*(.001+.139*x),y,hi(x)))
                a=v(side*(.001+.139*(k+.936)/30),y,hi((k+.936)/30))
                g.beam(('675f54',.813),band[-1],a,.00008,.00136 if j>0 else .0023)
    g.done('书 / 翻到一半',where,p,-.112)
    g=Mesh()
    g.lathe('reader_rim',ORIGIN,[(.00042,0),(.003,.012),(.004,.035),(.0043,.086),(.005,.091),(.005,.129),(.004,.131)],14,Q(Y,pi/2))
    for u in (.023,.037,.09,.128):g.cylinder('reader_brass',(u,0,0),(u+.0012,0,0),.0049,14)
    g.box('reader_brass',(.109,0,.006),(.035,.0028,.0012))
    g.done('笔 / 书页间',where,p+v(-.044,-.016,.02145),-.47)
def lightplot(stage):
    import main_library as lib
    cine.sky('night',az=-165,alt=4.,sun=.047,fill=1.8,ex=1.32,rotation=-degrees(lib.angle+pi/2))
    for loc,col,pow,size,aim,name in [
        ((-1.71,.24,1.66),'87bafb',76.24,(1.97,1.86),(0,-.51,.94),'水蓝窗光'),
        ((.11,1.93,3.28),'f2e9de',14.81,(1.16,.54),(0,1.,.24),'室内长灯'),
        ((2.67,-1.91,2.77),'dfe8ff',17.85,(.98,.53),(.65,-.51,.86),'开架阅览'),
        ((2.36,4.12,3.39),'ffe9cc',62.2,(3.7,1.),(1.36,4.14,.77),'过道长灯'),
        ((-.06,-.28,2.27),'fff5e2',5.08,1.486,(.165,-.455,.744),'书桌余光')]:
        l=cine.light(name,'AREA',loc,col,pow,size,look=aim,where=stage)
        if name in ['书桌余光','开架阅览','水蓝窗光']:l.visible_glossy=False
def take(c):
    palette()
    stage=layer('总馆 / 靠西窗')
    room(stage)
    desk_rows(layer('桌椅',stage))
    stacks(layer('总馆 / 书架区',stage))
    pl=sleeper(layer('歇一会儿',stage))
    props=layer('桌面 / 晨间记忆',stage)
    desk_lamp(props,v(-.441,-.974,TABLE))
    thermos(props,v(-.48,-.823,TABLE))
    photo(props)
    spread(props,v(.032,-.837,TABLE))
    stack(props,(.56,-.555),2,182,-pi/2+.19)
    stack(props,(-.373,-1.335),2,292)
    rim=cine.light('灯罩 / 上沿反光','AREA',(-.365,-.896,1.467),'fbc982',1.86,.386,look=(.049,-.526,.882),where=props)
    rim.visible_glossy=False
    stack(props,(.881,-1.434),2,718,-pi/2+.098)
    lightplot(layer('灯与反射',stage))
    def path(f,t):
        u=.26*t+.74*smooth(t)
        pos=mix(v(1.832,-1.256,1.097),v(1.773,-1.497,1.089),u)
        at=mix(v(.115,-.662,.88),v(.095,-.589,.901),u)
        focus=mix(PHOTO+Z*.094,v(.094,-.555,.866),smooth((f-20)/35.))
        return pos,at,focus,61.,0.
    unit.roll(c.slug,61,3.36,path,rate=1)


def cap_hairs(pl,where,color):
    """Comb on the head's actual upper mesh, keeping the shaped hair line."""
    from mathutils.bvhtree import BVHTree
    hair=next(o for o in pl.ob.children if 'ponytail01' in o.name)
    sub=hair.modifiers.new('发片 / 压柔接缝','SUBSURF')
    sub.levels=1;sub.render_levels=1
    raw=hair.data
    jt=pl.rest['head'][0]
    pts=[pt.co-jt for pt in raw.vertices]
    f=[list(face.vertices) for face in raw.polygons]
    groups=list(range(len(pts)))
    def root(i):
        while groups[i]!=i:groups[i]=groups[groups[i]];i=groups[i]
        return i
    for face in f:
        for j in face[1:]:groups[root(j)]=root(face[0])
    top=root(min(range(len(pts)),key=lambda i:(pts[i]-v(0,-.087,.101)).length_squared))
    plane=BVHTree.FromPolygons(pts,[face for face in f if root(face[0])==top])
    r=random.Random(8138)
    g=Mesh();base=v(0,.008,.05)
    outline=[(0,-.087,.101),(.012,-.087,.101),(.021,-.086,.101),(.036,-.082,.097),(.049,-.074,.086),
             (.055,-.07,.075),(.062,-.063,.062),(.067,-.053,.044),(.070,-.039,.025),
             (.072,-.026,.027),(.076,-.011,.036),(.075,.006,.034),(.071,.010,.018),
             (.066,.019,.006),(.051,.030,-.007),(.043,.035,-.022),(.03,.04,-.045)]
    for sign in [-1,1]:
        for k in range(765):
            j=r.randrange(len(outline)-1)
            pt=mix(v(*outline[j]),v(*outline[j+1]),r.random())
            pt.x*=sign
            from_=pt-base
            phase=r.uniform(-.81,.82);ta=atan2(sqrt(from_.x**2+from_.z**2),from_.y)
            az=atan2(from_.x,from_.z)
            curvepts=[];radii=[]
            bulb=r.uniform(.0001,.0028) if k%19 else r.uniform(.0028,.0065)
            bend=r.uniform(-.092,.117)
            topAngle=.102+r.random()*.139
            for l in range(25):
                u=l/24
                theta=mix(ta,topAngle,u)
                psi=az+bend*sin(pi*u)+phase*.081*sin(2*pi*u)
                dr=v(sin(theta)*sin(psi),cos(theta),sin(theta)*cos(psi)).normalized()
                loc,norm,idx,d=plane.ray_cast(base+dr*.195,-dr,.177)
                if loc is not None:
                    target=loc
                elif u<.9:
                    target=base+dr*mix(from_.length,.099,u)
                else:break
                target+=dr*(.00075+bulb*(sin(pi*u)**.58))-.0016*bell(u,.045)*dr
                curvepts.append(target)
                radii.append(.000203*(.23+.77*sin(pi*u)**.4))
            if len(curvepts)<6:continue
            smoothline=[curvepts[0]]+[(a+2*b+c)*.25 for a,b,c in zip(curvepts,curvepts[1:],curvepts[2:])]+[curvepts[-1]]
            g.tube(color(),smoothline,radii,4)
    for sign in [-1,1]:
        for i in range(14):
            shift=r.uniform(-.008,.009)
            path=curve([(sign*.068,-.043,.081),(sign*.074,-.047+shift,.066),(sign*(.074+shift*.302),-.049+shift,.04),
                        (sign*(.071+shift*.22),-.051+shift,.016),(sign*(.062+shift*.152),-.058+shift,-.004)],5)
            g.tube(color(),path,[.00016*(1-(i/len(path))**3) for i in range(len(path))],4)
    ob=g.done('发丝 / 从鬓角到发髻',where)
    pl.attach('head',ob)
