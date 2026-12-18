"""One petal at dawn. The 0.02 m petal and specular waves use a rebased origin to preserve vertex precision."""
from geo import *
import cine,sakura,windlake,water,weather,garden,dock
from unit import roll
HIT=60.52
def base(x,y,t):
    return .507*(.00056*np.sin(18.84*x+13.09*y-t*2.351)+.000312*np.cos(46.185*y-19.19*x-t*3.2171)+
        .000143*np.sin(96.15*x+33.543*y-t*3.428)+.00022*np.sin(31.59*x-21.548*y-t*4.342))
def drift(t):
    return v(.019*t+.015*(1.-exp(-t*1.78)),.0027*t+.0021*sin(4.*t))
def pose(f):
    t=(f-HIT)/24
    if t>=0:
        p=drift(t)
        a=-.477+.341*t+.036*sin(t*5.626)
        q=rotz(a)@Q(X,.044*cos(11*t)*exp(-3.495*t))@Q(Y,.041*sin(13.44*t)*exp(-1.825*t))
        p.z=base(p.x,p.y,f/24)+float(water.profile(math.hypot(p.x,p.y),t,.000861,1.152,True))-.000204
        return p,q
    u=-t
    x=-.124*u+.028*sin(5.438*u)+.0052*sin(16.36*u)+.013*exp(-((u-1.02)/.234)**2)
    y=-.232*u-.0117*sin(4.94*u)+.022*(cos(7.391*u)-1)-.044*exp(-((u-.854)/.238)**2)+.019*exp(-((u-.417)/.154)**2)
    z=.274*u+.018*sin(6.281*u)**2+.009*sin(10.011*u)
    a=-.477+2.723*u+.622*sin(4.675*u)
    settle=smooth(u/.221)
    q=rotz(a)@Q(X,.044+settle*(.683*sin(12.138*u)-.227))@Q(Y,settle*(1.94*u+.34*sin(7.17*u)))
    return v(x,y,z+base(x,y,f/24)-.0001),q
def impulse(x,y,f):
    z=base(x,y,f/24)
    if f>=HIT:
        t=(f-HIT)/24;p=drift(t)
        r=np.hypot(x-p.x,y-p.y)
        z-=.000247*np.exp(-np.square(r/.00893))*(1-exp(-55.*t))
        z+=.0001647*np.exp(-np.square((r-.0098)/.0027))*(1-exp(-55.*t))
    return z
def petal(c):
    s=bpy.context.scene
    s['rebase_m']=tuple(dock.world(-53.312,-16.343))
    s['lake_bearing']=dock.A
    cine.sky('dawn',az=53,alt=9.5,sun=.998,fill=1.53,ex=.59)
    loc=layer('片头 / 初落')
    xs=[0.]
    while xs[-1]<3.:
        h=xs[-1];xs.append(h+max(.00191,(h/.117)**2*.002))
    xs=np.r_[-np.array(xs[1:][::-1]),xs]
    ob,co=windlake.mesh(xs,xs,'水纹 / 凌波门近岸',loc,windlake.material(.3,True),v(),0)
    water.animate_surface(ob,[(0.,0.,HIT,.000861,1.152,True)],1,c.frames,impulse)
    p=put(weather.loose(7,0),'第一瓣 / 凌波门',loc,scale=1.104)
    p.rotation_mode='QUATERNION'
    for f in range(-2,c.frames+5):
        xyz,q=pose(f)
        channel(p,'location',f,xyz)
        channel(p,'rotation_quaternion',f,q)
    linear(p)
    # Real flowers, branch forks and sky above the water are seen only in reflection.
    pad=cine.light('天光 / 云缝','AREA',(-.51,.09,1.07),'fff0dc',16.7,.51,look=v(),where=loc)
    pad.visible_glossy=False
    f=garden.tree('camphor',64,3,'spring',True)
    put(f,'香樟 / 倒影',loc,(-3.591,3.366,-.19),.324,.632)
    g=Mesh()
    g.block('#303d36',-3,3,-3,3,-1.2,-1.11)
    g.tube('sakura',curve([v(-.75,.325,.639),v(-.51,.527,.328),v(-.242,.629,.376),v(-.063,.703,.445),v(.057,.814,.579)]),[.0173,.0172,.0167,.0161,.0158,.0156,.0152,.0142,.0138,.0134,.0126,.0122,.0117,.0113,.0107,.0102,.0097],14)
    g.done('临水 / 斜枝',loc)
    branch=sakura.hero(86).mesh('樱 / 逆光')
    for i,(x,y,z,a) in enumerate([(-.124,.634,.418,-.372),(.163,.765,.64,-.16),(-.273,.727,.426,.857)]):
        o=put(branch,'花簇 / 风',loc,(x,y,z),Q(X,.157+i*.512)@rotz(a),1.13)
        for t in range(1,c.frames+6,5):
            channel(o,'location',t,v(x+.0041*sin(t*.0623),y+.0021*i*cos(t*.077),z+.0031*sin(t*.042+i)))
    def path(f,u):
        h=smooth((f-6)/73)
        p=v(-.137+.264*h,-.755+.343*h,.719-.338*h)
        t=v(-.101+.111*h,-.075+.08*h,.073*(1-h))
        a=pose(f)[0]
        pull=smooth((f-10.)/19.)
        lens=mix(63.23,83.238,h)
        axis=(t-p).normalized()
        dist=mix(1.796,max(.226,(a-p).dot(axis)),pull)
        return p,t,dist,lens
    roll(c.slug,45.,8.1,path,rate=1)
