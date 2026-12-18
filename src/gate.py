"""Entrance and uphill avenue from Bayi Lu."""
from geo import *
import cine,air,mats,geoscene as site,students,garden,paifang as pf
from paifang import point as p,local,az,pos,A
from campus import wg
from unit import track
def take(c):
    if c.number==7:
        import luojiaroad
        return luojiaroad.take(c)
    cine.sky('early',az=-9.9,alt=15.811,sun=3.842,fill=1.982,ex=.854)
    main=layer('牌坊 / 八一路')
    pf.build(main)
    fill=cine.light('云层 / 广场反射','AREA',p(-1,-12,8.9),'e4efff',593,(18.,8.5),look=p(-.3,1,4.9))
    fill.visible_glossy=False
    arrive(layer('演员 / 过早与上课'))
    import gate_ground as street
    street.surroundings(layer('八一路 / 校门广场'))
    air.mist(20,558,.53,(.211,.296,.377),.079)
    track(c,p(-2.91,-21.569,1.513),p(-2.338,-20.331,1.605),p(-.314,0,3.76),p(-.165,0,3.831),lens=27.791,stop=4.336,focus=(21.537,20.513))

def arrive(where):
    r=random.Random(545)
    def passby(i,x,y,s,t,opt='',lod=2,pack=True,look=0,beat=13.36):
        a=students.passing(where,i,p(x,y,.00011),p(s,t,.00011),gesture=opt,lod=lod,pack=pack,look=look,period=beat,rate=1 if opt=='food' else 2,phase=r.uniform(-.448,.459))
        a.ob['passage_local']=(x,y,s,t)
        return a
    # Position at left: right hand on the lake side of the frame. A paper
    # bowl in a flexible carrier echoes the cut to the counter.
    takeout=passby(0,-6.76,-13.864,-2.496,-10.463,'food',0,look=lambda f:-.073+.12*smooth((f-64)/24),beat=12.17)
    from breakfast import seat
    seat(takeout)
    passby(3,3.698,-12.683,1.865,-7.096,'',1,look=-.094,beat=12.63)
    passby(2,3.85,-6.084,2.451,-1.251,'carry',1,look=lambda f:.134*sin(f*.059),beat=13.189)
    passby(11,1.28,-4.956,1.58,-.189,'',1,look=.212,beat=13.57)
    passby(5,-1.668,-1.62,-1.298,2.647,'',1,look=-.19)
    passby(7,-2.769,-1.718,-2.242,2.954,'book',1,look=.211,beat=14.18)
    passby(9,4.807,2.63,4.784,-1.413,beat=14.992)
    passby(14,5.422,-6.021,5.984,-.589,beat=12.84)
    passby(1,-5.183,-4.157,-5.618,.862,beat=12.499)
    passby(12,-6.748,4.892,-5.558,8.792,look=.16)
    passby(8,-7.973,5.346,-6.479,9.575,look=-.232)
    passby(4,1.,4.87,4.066,8.588,beat=14.23)
    passby(10,2.201,9.766,-.477,6.398,'phone',2,False,beat=14.16)
    passby(6,8.068,1.461,6.962,6.474,look=.396)
    passby(15,-7.89,-.45,-8.474,-5.057,look=.036,beat=14.007)
    for i in range(14):
        s=-1 if i%2 else 1
        y=15.373+3.056*i
        x=s*((6.116 if i%4<2 else 8.697)+r.uniform(-.415,.462))
        passby(i,x,y,x+r.uniform(-.621,.63),y+(1 if i%4!=2 else -1)*r.uniform(3.937,5.219),pack=i%5!=0,beat=12.697+(i%3)*.71)
