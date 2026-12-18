"""S07 · The turn from Luojia Road toward Meiyuan at 07:30."""
from geo import *
import cine,junction as j
from unit import track,roll
def take(c):
    cine.sky('early',az=-11.37,alt=16.551,sun=4.811,fill=2.491,ex=1.747)
    base=j.setup()
    import shuttle
    shuttle.run(layer('校巴 / 往梅园方向'))
    key=cine.light('朝雾里透出的晨光','AREA',j.pt(314.,-7.,6.981),'ffdfad',897.,(7.112,5.42),j.pt(319.,.5,1.1))
    key.visible_glossy=False
    rim=cine.light('云隙 / 从北面映入车窗','AREA',j.pt(309.,5.379,5.53),'d7edfa',212.5,(14.322,2.314),j.pt(319.81,-1.281,1.48))
    rim.visible_diffuse=False;rim.visible_glossy=False
    rim.data.energy=86.073
    import air
    air.mist(start=10.41,depth=111.32,amount=.157,colour=(.197,.25,.282),filter_mist=0)
    crowd(c)
    a=j.pt(291.611,3.839,1.679);b=j.pt(292.76,3.651,1.684)
    start=j.pt(323.512,-.76,1.426)
    end=j.pt(9.316,1.164,1.407,j.branch)
    def follow(f,t):
        u=.114*t+.886*(max(0.,(t-.246)/.754)**1.74)
        pos=a.lerp(b,t)
        aim=start.lerp(end,u)
        focal=j.locate(j.drive,shuttle.distance(f)+3.54)
        return pos,aim,(pos-focal).length,66.32
    roll(c.slug,66.32,3.763,follow,rate=1)


def crowd(c):
    import slope,bicycles as bike,students
    where=layer('沿路 / 上学')
    r=random.Random(13)
    def walk(i,start,t,length,per,gesture='',lod=2,look=.014,route=j.highway):
        a=j.pt(start,t,0,route,True)
        b=j.pt(start+length,t+r.uniform(-.139,.139),0,route,True)
        pl=slope.passing(where,i,a,b,j.walkheight,gesture=gesture,lod=lod,period=per,phase=r.uniform(-.49,.45),rate=1,look=lambda f:(look+.084*sin(f*.04+start),.048))
        pl.ob['on_paving']=2
    walk(6,300.33,4.698,-3.692,13.62,lod=1)
    walk(2,314.98,4.008,-3.776,12.79,'carry',1,.185)
    walk(11,315.78,4.741,-4.021,12.41,look=-.231)
    walk(10,322.473,4.243,3.383,13.953,'phone')
    walk(0,331.138,-4.362,-3.586,14.611,'food')
    walk(8,337.597,4.312,-4.359,11.917)
    walk(12,345.366,-4.232,3.773,12.95)
    walk(15,352.947,3.831,4.031,12.783,'book')
    walk(7,358.381,4.733,-4.743,11.437)
    walk(4,368.573,-3.946,3.891,12.018)
    # Same turquoise commuter bicycle and rider as the later blossom close-up.
    turn=lambda f:bike.PHASE+(f-1.)/bike.PEDAL_COUNT
    root=bike.bike(where,turn=turn,lod=1,col='267576')
    root['on_bike']=True
    bike.rider(where,root,turn,0)
    mesh=students.bookmesh('813d32',w=.163,h=.219,layers=2)
    put(mesh,'车筐里 / 旧书',where,bike.BASKET+Z*.029,Q(Z,1.619)@Q(X,pi/2),parent=root)
    root.rotation_mode='QUATERNION'
    for f in range(-4,c.frames+6):
        s=300.822+(f-1.)*bike.SPEED/24.
        t=2.371+.084*sin(f*.052)
        front=j.pt(s-bike.FRONT,t);rear=j.pt(s-bike.REAR,t)
        d=front-rear
        q=rotz(atan2(d.x,-d.y))@Q(X,-atan2(d.z,math.hypot(d.x,d.y)))@Q(Y,.0169*sin(tau*turn(f)+.6))
        at=front.lerp(rear,-bike.FRONT/(bike.REAR-bike.FRONT))
        channel(root,'location',f,at)
        channel(root,'rotation_quaternion',f,q)
    linear(root)
