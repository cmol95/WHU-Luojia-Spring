"""The reverse on the two friends at the edge of lane one.
S42 continues the movement of the bob-haired student's hand from S41."""
from sideline import *
import sportswear
def palm(pl,side,forward,thumb,curl,spread=.09):
    def j(k):return pl.rest[k+side][0]
    q=actors.align(j('finger3-1')-j('palm'),forward,j('finger2-1')-j('finger5-1'),thumb)
    up=forward.normalized()
    inward=(thumb-up*thumb.dot(up)).normalized()
    front=up.cross(inward).normalized()*(1 if side=='.L'else -1)
    dirs={}
    for i in range(1,6):
        ds=[]
        for k in range(3):
            if i==1:d=inward*(.819-.22*k)+up*.54+front*(.181+.161*k+.349*curl)
            else:
                a=atan2(.073*(i-2),1.)+(.238*curl+.052)*(.397+1.071*k)
                s=(3.175-i)*spread
                d=up*cos(a)+front*sin(a)+inward*s
            ds.append(d.normalized())
        dirs[i]=ds
    return q,dirs
def wrist(f,t,h,pose,gain=1.):
    # Smooth out extreme bends when the line of the lower arm changes
    # from almost horizontal to upright. Keep the wrist pivot fixed.
    for side in ['.L','.R']:
        center=pose['palm'+side][0]
        fore=(center-pose['fore'+side][0]).normalized()
        mid=(pose['finger3-1'+side][0]-center).normalized()
        a=degrees(fore.angle(mid))
        if a<24.:continue
        end=24.+16.9*math.tanh((a-24.)/16.9)
        q=mid.rotation_difference(fore)
        fix=actors.identity().slerp(q,gain*(a-end)/a)
        for k,(p,r) in pose.items():
            if k.endswith(side) and k.startswith(('finger','digits','thumb','palm')):
                pose[k]=center+fix@(p-center),fix@r
def salute_curves(pl):
    feet=seat_feet(pl)
    def actions(f):
        # Wrist leads the first wave and the fingertips lag the return.
        reach=smooth((f-4.72)/17.371)*(1.-smooth((f-35.46)/22.86))
        push=smooth((f-.256)/18.46)
        lag=smooth((f-5.661)/14.713)*(1.-smooth((f-39.76)/22.79))
        a=bell(f-27.74,12.706)
        oscill=sin((f-16.)*.527)*a
        drop=smooth((f-39.)/22.)
        near=v(-.1657,-.3537,.33555)
        low=mix(near,v(-.147,-.391,.323),drop)
        high=v(-.284+.053*oscill-.0243*bell(f-31.38,3.74),-.243-.017*cos(f*.57),.852-.016*oscill*oscill)
        hand=mix(low,high,reach)+v(-.137*sin(pi*reach),-.077*sin(pi*reach),.008*oscill)
        u=mix(v(-.051,-.943,-.413),v(.471*a*sin((f-17.43)*.527),-.183,1.),lag)
        u.x+=.574*drop
        dex=palm(pl,'.R',u,v(1.,-.031,.115),.956-.798*lag,.045+.062*lag)
        return {'seat_feet':feet,'dining':.409-.359*push+.036*oscill+.097*drop,'knees':(.688,.621),'lap.L':.00204,
            '.R':hand,'pole.R':v(-.682,.431,-.786),'hand.R':dex}
    def looking(f):
        return (-.556+.88*smooth((f+5)/46.)+.284*smooth((f-48.)/24.),
                .073-.361*bell(f-26.,22.656)+.024*sin(.386*f))
    return actions,looking
def salute(pl):
    actions,looking=salute_curves(pl)
    pl.animate('sit',phase=.85,chair=-.00209,custom=actions,look=looking,sub=wrist)
def calling(pl):
    # A cupped hand beside the cheek, lowering as the call tails off.
    feet=seat_feet(pl,1.)
    def actions(f):
        x=smooth((f-7.15)/16.61)*(1.-smooth((f-38.52)/19.465))
        y=smooth((f-8.51)/17.03)*(1.-smooth((f-40.051)/22.82))
        bump=bell(f-28.59,5.)+.58*bell(f-37.92,3.94)
        def pose(head,q,chest,torso):
            w= head+q@v(-.109,-.148,-.076)
            low=v(-.216,-.321,.429)
            hand=mix(low,w,x)+v(-.136*sin(pi*x),-.041*sin(pi*x),.012*bump)
            up=mix(v(.071,-.8,-.453),q@v(.037,-.558,.818),y)
            thumb=mix(v(.971,.15,.12),q@v(.235,.673,.354),y)
            return {'knees':(.837,.698),'lap.L':.01139-.00071*x,'.R':hand,'pole.R':v(-.675,-.268,-.938),
                'hand.R':palm(pl,'.R',up,thumb,1.-.457*y,.066-.054*y)}
        return {'seat_feet':feet,'pose':pose,'dining':.234-.152*x-.044*bump+.015*sin(f*.191)}
    def looking(f):
        return (-.765+.912*smooth(f/42.)-.79*smooth((f-47.)/22.),
                -.107-.151*bell(f-28.47,9.87)+.098*smooth((f-54.)/16.))
    # pose_actor switches to view-space targets after the spine solve.
    def controls(f):
        d=actions(f)
        follow=d['pose']
        def complete(*args):return dict(follow(*args),seat_feet=feet)
        d['pose']=complete
        return d
    pl.animate('sit',phase=1.361,chair=-.0004,look=looking,custom=controls,sub=wrist)
def seated():
    place=layer('场边 / 两声加油')
    a=actors.Player(replace(actors.member(2),pack='',glasses=False,clubshirt=True),place,xs(BX-.478,BY-.438,.003),TH+pi)
    sportswear.tailor(a,True)
    sportswear.locks(a)
    elastic(a);salute(a)
    b=actors.Player(replace(actors.member(0),pack='',glasses=False),place,xs(BX-1.347,BY-.438,.003),TH+pi)
    sportswear.tailor(b,False)
    sportswear.locks(b,True)
    calling(b)
    return place,a,b
def take(c):
    place,a,b=seated()
    import garden
    put(garden.tree('camphor',275,1,'spring',True),'阳光下的树梢',place,xs(-18.193,76.261,4.032),.671,(.863,.827,.795))
    base=empty('水瓶 / 静置在跑道外',place,xs(BX,BY,BZ),rotz(TH))
    shell(place,base)
    for ob in base.children:
        if ob.type=='MESH' and ob.data.shape_keys:
            ob.data.shape_keys.animation_data_clear()
            for k in ob.data.shape_keys.key_blocks:k.value=0.
    label(place,base)
    edge_litter(place)
    # The third runner, seen just behind the two friends.
    runners.straight(place,c,2,5,22.161-216*1.157/8.312,8.312,1.157,(.047+216/8.312)%2)
    sun=cine.light('树缝的金光 / 球场','AREA',xs(BX-2.693,38.016,1.866),'ffc279',
                   44.6,(1.12,.417),look=xs(BX-.846,BY-.47,.686))
    sun.visible_camera=False
    def path(f,t):
        u=.371*t+.629*smooth(t)
        p=xs(BX-.553-.089*u,BY-4.413-.253*u,.056+.053*u)
        target=xs(BX-.707-.067*u,BY-.301,.846-.097*u)
        front=xs(BX-.583,BY-.392,.763)
        return p,target,(front-p).dot((target-p).normalized()),62.983,0,.806+.143*u
    unit.roll(c.slug,62.983,2.237,path,rate=2)
    bpy.context.scene.render.motion_blur_shutter=.398
