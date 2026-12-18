"""The last bead of water on the S11 blossom shoot.
Parented only while attached. At the neck break follow the tip velocity and
gravity in world space. The outer volume is normalised at every profile key.
"""
from geo import *
# X, Y relative to the camera-axis rotation in hill.macro. Speeds in m/s.
BREAK=44.104
SPEED=v(-.008,-.024,0.)
RADIUS=2.779
N=38
def volume(rows):
    """Volume of the actual N-sided mesh in mm^3, including the two flat end caps."""
    a=np.array(rows)
    w=a[:,0];d=a[:,1]
    return abs(N*.5*sin(tau/N)*np.sum(np.diff(d)*(w[1:]**2+w[1:]*w[:-1]+w[:-1]**2)/3.))
def profile(f):
    # z is downwards. The cap remaining on the branch is a separate, attached meniscus.
    grow=smooth((f-3.)/37.2)
    r=RADIUS*(.431+.569*grow)
    stretch=smooth((f-37.)/7.1)
    pull=smooth((f-42.3)/1.81)
    neck=1.-.747*pull
    template=np.array([(.27*neck,-1.01),(.321*neck,-.978),(.361*neck,-.895),(.429*neck,-.798),
                       (.493*(.63+.37*neck),-.704),(.622,-.608),(.759,-.472),(.867,-.322),(.953,-.144),
                       (.982,-.016),(.989,.096),(.974,.203),(.938,.363),(.885,.492),
                       (.792,.606),(.688,.709),(.513,.815),(.362,.872),(.169,.917),(.035,.937)])
    # At separation the neck retracts into the same drop. Drop height vibrates briefly.
    template[:,1]*=1.048+.386*stretch
    t=max(0.,f-BREAK)
    rebound=1.0+.102*np.exp(-t*.886)*np.cos(4.55*t)
    theta=np.linspace(-pi/2+.015,pi/2-.015,len(template))
    sphere=np.column_stack([np.cos(theta),np.sin(theta)*rebound])
    profile=mix(template,sphere,smooth(t/.746))*r
    target=4./3.*pi*r**3
    profile[:,0]*=sqrt(target/volume(profile))
    return profile
def offset(f):
    first=profile(f)[0][1]
    return (-first+.277+smooth((f-37)/7.)*.153)*.001
def start_velocity(head,orient,point,base,q):
    def at(f):return head+orient(f)@(point-base)-Z*offset(f)
    at_release=at(BREAK)
    tip=(at(BREAK)-at(BREAK-.02))*1200.
    return at_release,tip+q@SPEED
def centre(f,head,orient,point,base,q,params=None):
    if f<=BREAK:return head+orient(f)@(point-base)-Z*offset(f)
    if params is None:params=start_velocity(head,orient,point,base,q)
    origin,speed=params
    t=(f-BREAK)/24.
    return origin+speed*t-Z*(4.905*t*t)
def lathe(rows):
    g=Mesh()
    g.lathe('raindrop',ORIGIN,[(r*.001,z*.001)for r,z in rows],N,basis(-Z))
    return g
def film(where,main,point,base,head,q,orient,frames):
    fixed=Mesh()
    fixed.lathe('raindrop',point-base,[(.000886,-.000276),(.000942,-.000083),(.000714,.000319),
        (.000397,.000498),(.000311,.000587),(.000071,.000641)],N,basis(-Z))
    lip=fixed.done('雨水 / 留在树皮上的一滴',where,parent=main)
    grid=[-3,2,7,12,17,21,26,31,35,37,38,39,40,41,42,42.5,43,43.5,44,BREAK,44.25,44.43,44.63,44.81,
          45.,45.25,45.5,45.75,46.,46.25,46.5,46.75,47.,47.25,47.5,47.75,48.,48.5,49.,50.,52.,56.]
    ob=lathe(profile(grid[0])).done('雨水 / 枝尖的水珠与落体',where)
    ob['释放帧']=BREAK;ob['半径 mm']=RADIUS;ob['分离时体积 mm³']=float(volume(profile(BREAK)))
    ob.shape_key_add(name='初始')
    m=ob.data
    for i,t in enumerate(grid[1:],1):
        key=ob.shape_key_add(name=f'{t:06.2f} 帧')
        vs=np.array(lathe(profile(t)).verts,dtype='float32')
        key.data.foreach_set('co',vs.ravel())
        channel(key,'value',grid[i-1],0.)
        channel(key,'value',t,1.)
        if i<len(grid)-1:channel(key,'value',grid[i+1],0.)
    linear(m.shape_keys)
    params=start_velocity(head,orient,point,base,q)
    # Key ballistic positions at fractional frames. Avoid a spurious blur on the break frame.
    for f in [-3]+list(range(-2,43))+sorted(set([BREAK]+[i/16. for i in range(43*16,49*16+1)]))+list(range(50,frames+5)):
        channel(ob,'location',f,centre(f,head,orient,point,base,q,params))
    linear(ob)
    ob.cycles.motion_steps=3
    return ob
