"""Curved, reflexed petals for the S11 macro shot. Internally use mm.
For each blade the normal at the root, primary veins, asymmetry and natural
curl are sampled once. The contact fitter may change only the pose, overall
width/length, and midrib curvature. Neither random seed changes per frame.
"""
from geo import *
from dataclasses import dataclass
from functools import lru_cache
import sakura
from flower_plan import plan
@lru_cache(None)
def grid(detail):
    nx,ny=[(13,20),(26,44),(40,82)][detail]
    t=1.-(1.-np.linspace(0,1,nx+1))**1.358
    # Keep an extra line at each vascular branch; concentrate points near the curved tip and sides.
    u=np.sin(np.linspace(-pi/2,pi/2,ny+1))
    return t[:,None],u[None,:]
def s(a):
    t=np.clip(a,0.,1.);return t*t*(3.-2*t)
def rgb(c):return np.array(shade(c),np.float64)[None,None,:]
def blend(a,b,f):return a+(b-a)*f[...,None]
def vein(t,u,ph):
    """A fan. Secondary veins leave each primary pair at staggered heights."""
    u=u+.036*np.sin(t*3.+ph)+.031*np.sin(u*11.-t*5.3+ph)
    y=(u*3.25)*(1.21-.235*t)
    rib=np.exp(-((y-np.rint(y))/.112)**2)*(.87-.44*t)
    # Fork the longitudinal veins. Limit graph visibility towards the petal lip.
    f=(y-np.rint(y))
    w=np.abs(f)-s((t-.24-.082*np.sin(4*y+ph))/.61)*.49
    side=np.exp(-(w/.071)**2)*s((t-.26)*6.)
    return np.minimum(1.,(rib+side*.52)*s(t*9.)*s((1.-t)*3.4))
@dataclass
class Blade:
    name:str
    flower:dict
    centre:object
    base:object
    phase:float
    length:float
    width:float
    tip:float
    tilt:float
    pink:float
    bend:float
    drift:float
    handed:float
    skew:float
    @property
    def blossom(self):return self.name.rsplit('.',1)[0]
    def geom(self,pose=None,detail=2,decor=False):
        # bend in mm; roll, yaw in radians. scale, width are dimensionless.
        bend,roll,yaw,scale,width=pose if pose is not None else (0.,0.,0.,1.,1.)
        t,u=grid(detail)
        ph=self.phase
        xlen=self.length*scale
        notch=self.tip*np.exp(-((u+self.drift)/.137)**2)
        wobble=.0083*np.sin(u*11.26+ph+t*4)+.0038*np.sin(u*23.-2.4*ph+t*.76)+.00173*np.cos(54.2*u-1.1*ph)
        x=xlen*(t-.334*(1.-np.sqrt(np.maximum(0.,1.-u*u)))*t**2.076-notch*t**5+wobble*t**3)
        f=x/xlen
        width=width*self.width*(.142+.858*np.sin(np.minimum(1.,t*1.25)*pi*.5)**.993)
        y=width*u+self.skew*f*f+.25*np.sin(ph+t*5.12)*f
        r=vein(t,u,ph)
        z=self.bend*(1.44*f-.516*f*f+.202*np.sin(t*3.15))+self.tilt*x
        z+=self.handed*y+(1.26+.21*np.sin(ph))*u*u*(t**.645)
        z+=.32*np.sin(u*7.5+ph+1.89*t)*t+.112*np.sin(u*17.23+ph)*t*t+.069*np.cos(u*36.-.64*ph)*t**4
        z+=r*.061+.022*np.sin(52.*u-6.37*t)*t**2
        z+=(1.-self.flower['opening'])*self.length*(.53*t+.33*t*t)
        z+=bend*(.43*f+.57*f*f)
        q=self.base@rotz(yaw)@Q(X,roll)
        mat=np.asarray(q.to_matrix(),np.float64)
        xyz=np.stack((x,y,z),axis=-1)@mat.T+self.centre
        if not decor:return xyz
        rou=s((t-.53)*2.12)
        edge=np.maximum(s((t-.903)*9.65),s((np.abs(u)-.815)*5.2)*s(t*2.))
        root=blend(rgb('e78096'),rgb('ffd3d5'),np.array(.384+.16*cos(ph)))
        outer=blend(rgb('fffcfb'),rgb('ffc3d6'),np.array(self.pink*.729))
        colour=blend(root,outer,s((t+.073)/.512))
        colour=blend(colour,rgb('fffdfa'),rou*.846)
        light=.983+.016*np.sin(11.75*u+ph+t*2.)+.0075*np.sin(29*u-3.4*t)+.037*r
        colour=colour*light[...,None]
        return xyz,colour,edge,r
def blades(d):
    out={}
    for fl in d.flowers:
        if fl['bud']:continue
        index=100*fl['group']+fl['index']
        rng=random.Random(277149+index)
        swirl=rng.uniform(.138,.226)*rng.choice([-1,1])
        for j in range(5):
            # One flower has lost an outer petal in the rain.
            if index==1002 and j==3:continue
            angle=fl['turn']+j*tau/5+rng.uniform(-.063,.069)
            q=fl['q']@rotz(angle)
            centre=np.array(fl['p'])*1000.+np.array(q@v(1.427,0.,.17+.031*(j%2)))
            factor=fl['size']*(.52+.48*fl['opening'])
            sid='%02d.%d.%d'%(fl['group'],fl['index'],j+1)
            out[sid]=Blade(sid,fl,centre,q,rng.random()*tau,rng.uniform(15.48,16.81)*factor,
                rng.uniform(6.819,7.861)*factor,rng.uniform(.04,.081),rng.uniform(-.106,.117),
                fl['pink'],rng.uniform(1.19,4.53)*factor,rng.uniform(-.056,.056),
                swirl+rng.uniform(-.045,.04),rng.uniform(-.852,.946))
    return out
def flower_mesh(g,b,pose):
    xyz,colours,edges,rib=b.geom(pose,2,True)
    count=len(g.verts)
    g.grid('薄樱 / 逆光脉络',[[V(p*.001)for p in row]for row in xyz],sm=True,flip=True)
    sakura.store_colors(g,count,colours.reshape(-1,3))
    for k,arr in [('Lip',edges),('Vein',rib)]:
        buf=g.attributes.setdefault(k,[])
        buf.extend([0.]*(count-len(buf)))
        buf.extend(arr.ravel())
    return xyz
def complete(g):
    for buf in g.attributes.values():buf.extend([0.]*(len(g.verts)-len(buf)))
    sakura.pad(g)
    return g
