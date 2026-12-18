"""街边停车 / 不同车架、后座、前筐、雨披及把套。"""
from geo import *
from bicycles import enamel,tyre,radial
from functools import lru_cache
@lru_cache(maxsize=24)
def vehicle(code,scheme):
    g=Mesh();col=enamel(code)
    rubber=('242528',.54,.033)
    hub=('6c6c6a',.34,.531)
    foam=('342e2b',.572,.148)
    black=('2b2e30',.283,.471)
    rng=random.Random(int(code,16)+scheme);sport=scheme%3==1
    r=.237 if sport else .221
    f=v(0,-.573,r);b=v(0,.557,r)
    # Both tyres, spokes and calipers. The central stand and leaning variant differ.
    for j,p in enumerate([f,b]):
        g.ring(tyre(),p,X,r-.042,.042,40,10)
        g.ring(hub,p,X,r-.084,.015,36,8);g.ring('steel',p,X,r-.076,.007,36,6)
        g.cylinder(black,p-.047*X,p+.047*X,.103 if j else .064,20)
        for k in range(7):
            at=tau*k/7;u=radial(at,.051)
            g.beam('steel',p+u,p+radial(at+.297,r-.084),.021,.021)
        g.cylinder(hub,p-.071*X,p+.071*X,.025,12)
        g.cylinder('steel',p+.052*X,p+.063*X,.082,20)
        arcpts=[p+radial(t,r+.035) for t in np.linspace(.137 if not j else .237,2.41 if not j else 2.976,18)]
        g.tube(col if j==0 else black,arcpts,.015,7)
        g.grid(col if not j else rubber,[[p+radial(t,r+.032-.02*abs(s)**2,.074*s) for s in (-1,-.74,0,.74,1.)]for t in np.linspace(.136,2.54 if not j else 3.245,17)])
    for s in [-1,1]:
        g.tube('iron',[v(s*.077,.554,.222),v(s*.112,.09,.205),v(s*.134,-.28,.23),v(s*.131,-.427,.581),v(s*.071,-.431,.74)],.024,7)
        g.cylinder(hub,b+X*s*.082,b+X*s*.119-Y*.181+Z*.391,.021,10)
        g.tube(black,[p+v(s*.023,0,0) for p in curve([v(0,-.394,.919),v(s*.153,-.38,.968),v(s*.274,-.36,.967)],4)],.017,7)
        g.cylinder('steel',f+X*s*.07,v(s*.091,-.486,.588),.022,10)
        g.cylinder(black,f+X*s*.07,v(s*.087,-.524,.426),.031,10)
        g.cylinder(rubber,v(s*.237,-.36,.968),v(s*.367,-.314,.968),.022,10)
        g.cylinder('steel',v(s*.21,-.36,.958),v(s*.326,-.425,.95),.008)
        g.tube(hub,[v(s*.089,.178,.215),v(s*.101,.22,.09),v(s*.144,.257,.009)],.011,8)
        if sport or s>0:
            g.tube('steel',[v(s*.212,-.386,.963),v(s*.247,-.423,1.081),v(s*.325,-.411,1.161)],.008,7)
            g.ball(black,(s*.35,-.412,1.164),(.079,.026,.043),12,7,rotz(-.33*s))
            g.ball('steel',(s*.35,-.395,1.164),(.068,.022,.035),12,7,rotz(-.33*s))
    g.cylinder('iron',(0,-.458,.594),(0,-.39,.968),.045,12)
    g.box(col,(0,-.012,.203),(.35,.593,.086))
    g.box(black,(0,-.045,.246),(.34,.416,.023))
    g.ball(col,(0,.121,.401),(.191,.179,.226),13,8)
    g.box(col,(0,.234,.427),(.347,.26,.337))
    g.ball(col,(0,.353,.558),(.191,.373,.164),14,9)
    g.ball(black,(0,.261,.632),(.192,.241,.087),16,8)
    g.ball(foam,(0,.292,.713),(.186,.279,.069),16,8)
    g.ball(black,(0,.572,.696),(.168,.212,.064),14,8)
    g.ball(col,(0,-.452,.611),(.188,.093,.311),14,8,Q(X,-.23))
    if sport:
        g.ball(col,(0,-.412,.892),(.183,.111,.112),14,8)
        g.ball(('eeeada',.163,.287),(0,-.497,.902),(.152,.045,.068),14,8)
    else:
        g.ball(col,(0,-.462,.938),(.115,.104,.114),14,8)
        g.cylinder('steel',(0,-.533,.936),(0,-.571,.936),.085,16)
        g.cylinder('glass',(0,-.566,.936),(0,-.578,.936),.075,16)
    g.box(black,(0,.731,.491),(.207,.044,.184),Q(X,.18))
    g.box('#779756' if scheme%2 else '#8fb7bc',(0,.756,.488),(.193,.009,.115),Q(X,.18))
    for s in (-1,1):
        g.ball(('a8281c',.23,.122),(s*.081,.69,.596),(.066,.051,.041),9,6)
        g.tube(hub,[v(s*.116,.398,.628),v(s*.137,.58,.772),v(s*.131,.791,.747),v(0,.788,.747)],.013,8)
    if scheme in [1,2]:
        g.box(black,(0,.698,.79),(.323,.237,.086))
        g.ball(col,(0,.689,.882),(.209,.18,.123),14,8)
        g.ball(rubber,(0,.69,.932),(.205,.169,.09),16,8)
    if scheme in [0,3]:
        for k in range(4):
            path=[v(s*.194,-.683+t*.147,.538+k*.073)for s,t in [(-1,-1),(-1,1),(1,1),(1,-1),(-1,-1)]]
            g.tube('iron',path,.0062 if k!=3 else .009,7)
        for k in range(17):
            x=-.191+k*.024
            g.tube('iron',[v(x,-.83,.756),v(x,-.83,.54),v(x,-.536,.54),v(x,-.536,.752)],.0039,6)
        for k in range(10):
            y=-.825+k*.031
            for s in [-1,1]:g.cylinder('iron',v(.19*s,y,.54),v(.19*s,y,.753),.0038,6)
    if scheme==3:
        c=('586677',.655,.016)
        for s in [-1,1]:g.ball(c,(s*.287,-.363,.953),(.134,.135,.077),12,8)
        g.grid(c,[[v(.119*sin(t)*.38+.209*s,-.367+.264*t+.039*cos(9*s+t),.956-t*.65+.045*sin(s*12+t*3))for s in np.linspace(-1,1,15)] for t in np.linspace(0,1,14)])
    return g.mesh('校内小电驴 / '+code)
def park(where,p,theta,idx,tint=None):
    cols=['3e5257','ead9b1','e1e5e7','1c252d','c5d4d4','939bb1','37312e','ce6043','d69527','648a9a','625864','474355','3e4d61','988d71']
    return put(vehicle(tint or cols[idx%len(cols)],idx%4),'小电驴 / 停放',where,p,theta)
