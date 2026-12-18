"""Shared beats. Skeleton-local prop motions use the actual animated digits positions."""
from geo import *
from functools import lru_cache
import actors,kit,mats
def rounded(x,y,z,w,d,h,r=.006,num=4):
    return [v(x+sx*(w/2-r)+r*cos(angle),y-d/2,z+sz*(h/2-r)+r*sin(angle))
            for i,(sx,sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])
            for angle in (pi/2*(i+k/num) for k in range(num+1))]
@lru_cache(maxsize=12)
def mobile(col='335550',screen=None):
    g=Mesh();c=(col,.384,.318)
    g.extrude(c,rounded(0,0,0,.0751,.0101,.1557,.0105,8),v(0,.0101))
    g.extrude(('101217',.184,.213),rounded(0,.0051,0,.0732,.001,.1537,.0097,8),v(0,.0011))
    g.extrude('darkglass',rounded(-.0182,-.0062,.055,.0295,.003,.035,.0075),v(0,.003))
    g.box('steel',(.0377,0,.026),(.0014,.0032,.023))
    for xx,zz in [(-.024,.064),(-.024,.046),(-.012,.055)]:
        g.cylinder('steel',(xx,-.0077,zz),(xx,-.0094,zz),.00558,16)
        g.cylinder(('0d213a',.101,.498),(xx,-.009,zz),(xx,-.0097,zz),.00468,16)
    m=('light','99bddd',.29)
    if screen:
        m,n=mats.make('手机取景 / 寝室前','181b1f')
        uv=n.split(n.coord("Generated"))
        coord=n.connect(n.n('CombineXYZ'),{0:n.ramp(uv[2],.187,.912,1.,0.),1:n.ramp(uv[0],.033,.957,1.,0.)}).outputs[0]
        pic=n.tex(screen,coord,False,False)
        n.output(n.pbr('07080a',.226,.12,**{'Emission Color':pic.outputs[0],'Emission Strength':1.615,'Coat Weight':.19,'Coat Roughness':.133}))
    g.box(m,(0,.00604,.0078),(.0704,.00022,.1126))
    bright=('light','fff9ea',1.158)
    for i in range(2):
        r=.00861 if i==0 else .0051
        x=0 if i==0 else .022
        g.tube(bright,[v(x+r*cos(t),.00647,-.062+r*sin(t)) for t in np.linspace(0,tau,37)],.00076,6)
    g.cylinder(bright,(0,.0062,-.062),(0,.00667,-.062),.00721,24)
    g.cylinder(bright,(-.021,.00641,-.062),(-.021,.00661,-.062),.00411,20)
    for i in range(4):g.box(bright,(-.024+i*.0158,.00642,.069),(.0044,.00028,.00213))
    g.cylinder('iron',(0,.00624,.073),(0,.00648,.073),.002,20)
    return g.mesh('晴天 / 拍照手机')
def phone(person,colour='204d47',screen=None,level=True):
    ob=put(mobile(colour,screen),'手机 / 取景框',person.where)
    def locate(f,t,h,p,q,sol):
        a,b=(sol['digits.'+side][0] for side in ('L','R'))
        midpoint=(a+b)*.5
        tilt=-.212 if level else .44
        return midpoint+v(0.,-.0148,.0118),rotz(.021*sin(3*t)+.039)@Q(X,tilt+.011*sin(4*t))@Q(Y,.035*cos(2*t))
    person.attach('digits.L',ob,motion=locate);return ob
@lru_cache(maxsize=24)
def bookmesh(colour='803b28',dz=.023,w=.183,h=.252,layers=2):
    g=Mesh();r=random.Random(380)
    for j in range(layers):
        size=1.-j*.04
        z0=(j-(layers-1)*.5)*dz
        c=('#'+colour) if j==0 else r.choice(['#c09c56','#45606e','#30615b'])
        g.box('paper',(j*.008,z0,0),(w*size-.003,dz-.004,h*size-.006))
        for s in [-1,1]:g.box(c,(j*.008,z0+s*(dz/2-.001),0),(w*size,.0019,h*size))
        g.box(c,(w*size*.5+j*.008,z0,0),(.003,dz,h*size))
        for k in range(4):g.box('brass',(w*size*.47+j*.008,z0-dz*.5-.0003,h*size*.42-.012*k),(.0076,.00053,.002))
        for i in range(3):
            g.box('#eadfbc',(w*size*.1+j*.008,z0-dz*.5-.0003,(.199-.063*i)*h*size),((.536-.123*i)*w,.00062,.003))
    return g.mesh('借来的书')
def books(person,colour='833936',layers=2):
    ob=put(bookmesh(colour,layers=layers),'怀里的书',person.where)
    person.attach('chest',ob,(.027,-.214 if person.spec.uniform=='male_casualsuit02' else -.189,.123),Q(Z,.041)@Q(Y,-.156)@Q(X,-.047))
    return ob
def person(where,i,p,yaw=0,move='walk',gesture='',lod=1,pack=True,eyewear=True,**params):
    a=actors.Player(i,where,p,yaw,lod)
    kit.style(a,pack,eyewear)
    if gesture in ['camera','phone']:phone(a,level=gesture=='camera')
    if gesture=='food':
        import breakfast
        breakfast.hand(a)
    if gesture in ['book','carry']:
        books(a,layers=2 if gesture=='book' else 1)
        if 'custom' not in params:params['custom']={'hold':-.252 if a.spec.uniform=='male_casualsuit02' else -.236}
    a.animate(move,gesture=gesture,**params)
    return a
def passing(where,cast,a,b,move='walk',gesture='',lod=1,phase=0,period=None,ground=None,stride=None,pack=True,**params):
    frames=bpy.context.scene.frame_end
    if period is None:period=8.32 if move=='run' else 13.5
    p=V(a);delta=V(b)-p
    dis=math.hypot(delta.x,delta.y)
    yaw=atan2(delta.x,-delta.y)
    stride=stride or dis*period/(frames-1)
    p-=rotz(yaw)@v(0,-(phase-.51)*stride)
    identity=params.pop('continuity',None)
    if callable(ground) or b[2]!=a[2]:
        from slope import Slope
        def gradient(x,y):
            return a[2]+((x-a[0])*delta.x+(y-a[1])*delta.y)*delta.z/max(.00001,delta.x**2+delta.y**2)
        path=Slope(p,yaw,ground if callable(ground) else gradient,stride)
    else:path=actors.Steps(stride=stride)
    if identity is not None:path.identity=identity
    pl=person(where,cast,p,yaw,move,gesture,lod,pack,phase=phase,period=period,path=path,**params)
    return pl


def embrace(a,colour='643028',margin=.19778):
    """Carry two volumes. Fingers rest on their covers, wrists clear of the spine."""
    pivot=v(.007,-margin,.117)
    ori=Q(Z,.012)@Q(Y,-.114)@Q(X,-.021)
    ob=put(bookmesh(colour,layers=2),'怀里的书',a.where)
    a.attach('chest',ob,pivot,ori)
    def resolve(hp,h,c,q):
        ctr=c+q@pivot
        tab=q@ori
        d={}
        for sign,sd in [(1,'.L'),(-1,'.R')]:
            j=lambda name:a.rest[name+sd][0]
            fore=j('finger3-1')-j('palm')
            axis=j('finger2-1')-j('finger5-1')
            rot=actors.align(fore,v(-sign*.888,-.388,.197 if sign>0 else -.019),axis,Z)
            qc=tab@rot
            knuckle=v(.087,-.0489,-.069) if sign>0 else v(-.086,-.0491,.064)
            wrist=knuckle-rot@fore
            d[sd]=ctr+tab@wrist
            d['pole'+sd]=v(.86*sign,.516,-1.077)
            dirs={}
            for i in range(2,6):
                k=(3.38-i)*.114+(.128 if sign>0 else -.245)
                tip=knuckle+rot@(j('finger%d-1'%i)-j('finger3-1'))
                dirs[i]=[]
                for ix,y in enumerate([-.039,-.034,-.031]):
                    key='finger%d-%d'%(i,ix+1)
                    l=(a.rest[key+sd][1]-j(key)).length
                    dy=clamp((y-tip.y)/l,-.441,.512)
                    vec=v(-sign,0,k+.06*ix).normalized()*sqrt(1-dy*dy)+Y*dy
                    tip+=vec*l
                    dirs[i].append(tab@vec)
            dirs[1]=[tab@v(-sign*x,y,z) for x,y,z in [(.922,-.109,.363),(.703,-.518,.511),(.952,.064,.301)]]
            d['hand'+sd]=(qc,dirs)
        return d
    return {'pose':resolve,'carry_lean':.124}
