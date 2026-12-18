"""湖滨入口重做。平面从 campus.json 的行人、车辆入口及凌波路中心线取样。
所有折线均在 dock 局部米制坐标内，+Y 朝湖。第 46 轮复核有平面与实景依据。
"""
from geo import *
import dock,garden,ornament,mats
def profile(y):
    return np.interp(y,[-121,-106,-97,-83,-73,-65,-62.55,-55.994,-53.1,-50.67,-47.45],
                        [5.033,4.626,4.359,3.911,3.505,3.109,2.988,2.979,2.945,2.827,2.824])
def flatten(u,t,surface):
    # 3.5 m terrain grid overlaps the edges, so depress the entire road prism,
    # including the corner vertices beyond the visible kerb. Keep DEM away from the path.
    low=-71.24+np.maximum(0,-t-56)*.1147
    high=-56.92+np.maximum(0,-t-58)*.1412
    a0=np.clip((u-low+5.)/2.2,0,1)*np.clip((high+5.-u)/2.2,0,1)
    a0*=np.clip((-t-49.)/2,0,1)*np.clip((119.+t)/6.3,0,1)
    return np.minimum(surface,profile(t)-.193+dock.P.z)*a0+(1.-a0)*surface
def way(lib,n):
    g=Mesh();d=Mesh();w=Mesh()
    metal=('526064',.363,.686)
    graphite=('3a4041',.372,.401)
    stainless=('afb8b3',.304,.68)
    line=('e9e3d3',.63,.018)
    ochre=('f6b447',.518,.062)
    def foot(y):return np.interp(y,[-108.23,-104.17,-62.55,-59.43,-56,-51.2],[-62.62,-63.42,-69.05,-69.31,-69.60,-70.21])
    def lane(y):return np.interp(y,[-109.,-90.,-76.53,-55.54,-43.642],[-53.458,-57.547,-60.877,-63.065,-64.211])
    def strip(m,fn,a,b,start,end,dz=.0,depth=0.,step=1.14):
        y=np.linspace(start,end,max(2,round(abs(start-end)/step)+1))
        p=lambda t,s:v(fn(t)+s,t,float(profile(t))+dz)
        aa=[p(t,a)for t in y];bb=[p(t,b)for t in y]
        g.grid(m,[aa,bb],False,False,end>start)
        if depth:
            for side,ln in enumerate([aa,bb]):
                g.grid(m,[ln,[p-Z*depth for p in ln]],False,False,side==0)
            for j in (0,-1):
                u,v0=aa[j],bb[j]
                g.face(m,[u,v0,v0-Z*depth,u-Z*depth])
    strip('road',lane,-3.516,3.516,-108.94,-47.6,.006,.42)
    strip('wetstone',foot,-1.584,1.572,-108.1,-56.13,.009,.46)
    for j in (-1,1):
        strip('granite',foot,j*1.418,j*1.561,-107.96,-58.42,.014,.095)
        strip('limestone',lane,min(j*3.389,j*3.48),max(j*3.389,j*3.48),-108.17,-58.61,.061,.195)
        strip(line,lane,j*3.236,j*3.356,-108.,-54.,.011)
        strip(ochre,lane,j*.082,j*.178,-107.65,-56.62,.009)
    strip('granite',lane,-.207,.207,-63.75,-54.27,.121,.181)
    strip('wetstone',foot,-3.741,2.928,-58.51,-50.66,.002,.35)
    # Access plinth. Main pedestrian path aligns with mapped entrance, not the car lane.
    for y in np.arange(-104.01,-60.1,.762):
        x=float(foot(y));z=profile(y)+.012
        g.box('joint',(x,y,z),(2.82,.005,.004),.126)
    for y in np.arange(-99.,-63.51,2.6):
        x=foot(y)-1.608;z=profile(y)
        g.cylinder(metal,(x,y,z-.07),(x,y,z+.76),.029,12)
        g.ball(stainless,(x,y,z+.76),.038,10,7)
    for z in (.357,.758):
        g.tube(metal,[v(foot(y)-1.608,y,profile(y)+z)for y in np.linspace(-99.,-65.23,44)],.016,10)
    # Neighbouring vehicle controls occupy the island, not the footway. Two wings, separate lane arms.
    for sign,x,y in [(-1,-65.05,-55.71),(1,-61.08,-55.37)]:
        y+=.922 if sign<0 else 0.
        x+=-.094 if sign<0 else 0.
        z=profile(y)
        x0=x-sign*1.693;pt=v(x0,y,z+.04)
        a=rotz(.091)
        d.box(graphite,pt+Z*.554,(.309,.424,1.075),a)
        d.box(stainless,pt+Z*.558+Y*.188,(.264,.074,1.058),a)
        d.box(graphite,pt+Z*1.065,(.328,.418,.119),a)
        h=pt+Y*(.214*sign)+Z*.911
        d.cylinder(graphite,h-.081*Y,h+.081*Y,.143,24)
        d.box(line,h+a@v(sign*1.51,0.,0),(3.094,.048,.088),a)
        for i in range(6):
            d.box(('ba4f45',.41,.087),h+a@v(sign*(.35+.472*i),0,0),(.229,.052,.089),a)
        # One matte head / indicator at the side of each lane.
        k=pt-Y*.745
        d.cylinder(graphite,k-Z*.03,k+Z*1.676,.0417,16)
        d.box(graphite,k+Z*1.634,(.306,.278,.19),a)
        d.box('darkglass',k+Z*1.643+Y*.141,(.219,.013,.138),a)
        d.box(('light','ff9370',.724),k+Z*.711,(.086,.087,.029),a)
        for i in range(3):
            w.box(line,(x+sign*.738-.18+i*.145,y+.557,profile(y+.557)+.015),(.067,.548,.009),a@Q(X,-.018))
    for y in (-66.43,-77.23,-90.29):
        pt=v(lane(y)-1.757,y,profile(y)+.014)
        w.box(line,pt+Y*.417,(.142,1.892,.004),.115)
        for sign in [-1,1]:w.beam(line,pt-Y*1.021,pt-Y*.376+X*.412*sign,.148,.003)
    # Broad planting gap between hubin 9 and the old entrance in the 2024 panorama.
    for i,(u,t,k,sp) in enumerate([
        (-76.814,-60.881,.84,'camphor'),(-74.763,-68.318,1.233,'camphor'),(-73.512,-73.257,1.171,'plane'),
        (-72.216,-79.117,1.289,'camphor'),(-69.99,-85.157,1.318,'plane'),(-68.51,-91.134,1.214,'camphor'),
        (-66.986,-97.774,1.621,'camphor'),(-66.417,-102.76,1.317,'plane'),(-60.613,-108.672,1.392,'camphor'),
        (-55.82,-62.111,.976,'plane'),(-56.6,-71.16,1.076,'camphor'),(-53.394,-78.95,1.27,'plane'),(-51.78,-88.13,1.231,'camphor')]):
        kind=sp;deg=(1 if i in (0,1,2,9,10) else 2) if n==4 else 3
        ob=garden.tree(kind,[39,183,85,177,178][i%5],deg,'spring',False)
        put(ob,'凌波路 / 悬铃木与香樟',lib,(u,t,profile(t)-.491),i*.817,(k,k,k*.963))
    for sign in (-1,1):
        for j in range(6):
            y=-62.41-j*2.573
            u=foot(y)-1.91 if sign<0 else lane(y)+4.082
            put(garden.tree('privet',11+j%3,2 if n==4 else 3,'spring',False),'门内 / 低绿篱',lib,(u,y,profile(y)-.322),2.387*j,.419)
    g.done('凌波路 / 随坡步道与行车道',lib)
    d.done('凌波路 / 车辆道闸和指示灯',lib,edge=.0044)
    w.done('凌波路 / 地面标线',lib)
