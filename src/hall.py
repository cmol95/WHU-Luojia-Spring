"""Meiyuan student canteen. Shared floor and real scale for the breakfast & lunch inserts."""
from geo import *
from campus import wg
import cine,mats
from unit import roll,track
C=wg.places['梅园食堂'];anchor=v(*C['center'],-4.97);AZ=radians(C['oriented_box'][2]);A=rotz(AZ)
def P(x=0,y=0,z=0):return anchor+A@v(x,y,z)
def breakfast(c):
    import hot
    shell=layer('梅园 / 临窗早点')
    at=P(21.182,-4.765,.918)
    R=rotz(AZ+pi)
    def q(x=0,y=0,z=0):return at+R@v(x,y,z)
    dish=put(hot.make(),'过早 / 莫放葱',shell,at,R,.84)
    g=Mesh()
    hot.prep(shell,at,R)
    g.box(hot.brushed(),v(0.,0.,-.026),(16.,1.385,.052))
    g.box('wall',v(0.,0.,-.523),(16.,1.351,.961))
    g.box('void',v(0.,.684,1.513),(16.,.147,5.7))
    g.box('darkglass',v(0.,0.,1.864),(16.,4.47,.15))
    g.done('早餐档 / 拉丝钢台',shell,at,R,edge=.002)
    cine.light('朝向窗户','AREA',q(-.472,-.37,.442),'c8deff',2.04,(.38,.563),q(0,0,.064))
    cine.light('晨光','AREA',q(-.441,.353,.481),'ffebbe',7.922,(.176,.306),q(0,0,.068))
    cine.light('灯池','AREA',q(.61,-.324,.717),'fff0de',2.43,(.573,.311),q(0,0,0))
    cine.light('侧光','AREA',q(.489,.142,.427),'cde1ff',1.62,(.056,.373),q(.0,0,.06))
    track(c,q(.181,-.494,.476),q(.076,-.423,.438),q(-.022,.006,.086),q(-.009,.002,.087),lens=81.381,stop=7.523,focus=(.665,.557))
def start(c):
    cine.sky('early',az=-9.9,alt=15.81,fill=1.836,sun=3.65,ex=.433)
    breakfast(c)

def take(c):
    if c.number==6:return start(c)
    cine.sky('high',az=-80.11,alt=59.167,sun=3.516,fill=2.079,ex=.27)
    if c.number==26:
        import sidedishes
        return sidedishes.dishline(c)
    import canteen
    seats=canteen.room(layer('梅园 / 学生食堂'))
    import lunchtime
    lunchtime.crowd(layer("演员 / 梅园"),seats)
    lamp=cine.light('北窗 / 午后一道柔光','AREA',P(32.1,8.173,3.044),'ffedcd',108.,(3.44,.863),P(31.8,6.321,1.124))
    lamp.visible_camera=False;lamp.visible_glossy=False
    track(c,P(30.986,1.914,1.449),P(28.417,1.879,1.361),P(32.777,6.354,1.349),P(29.988,6.321,1.317),lens=59.66,stop=1.421,focus=(4.731,4.623))
