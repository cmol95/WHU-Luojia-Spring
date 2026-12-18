"""Ground a walking character on a gently changing road profile, sole by sole."""
from geo import *
import actors,students
class Slope(actors.Steps):
    def __init__(self,origin,heading,height,stride):
        self.height=height;self.o=V(origin)
        self.q=rotz(heading)
        self.pin=True
        super().__init__(stride=stride)
    def alt(self,x,y):
        p=self.o+self.q@v(x,y)
        return self.height(p.x,p.y)-self.o.z
    def at(self,t):
        d=t*self.stride
        return d,self.alt(0,-d)
    def ankle(self,t,sign,base,run=False,sole=None):
        p,q=super().ankle(t,sign,base,run,sole)
        x,y,z=p
        h=self.alt(x,y)
        n=v(self.alt(x-.083,y)-self.alt(x+.083,y),self.alt(x,y-.083)-self.alt(x,y+.083),.166).normalized()
        align=Z.rotation_difference(n)
        foot=v(x,y,h+.00021)+n*z
        orient=align@q
        # A heel at a change of grade can straddle two different triangles.
        # Fit the support vertices against their actual landing heights.
        u=(t-(sign<0))%2;support=.76 if run else 1.136
        weight=1.-smooth(min(max(0.,u-support),2.-u)/.086)
        if sole is not None and weight>.0001:
            pts=sole[0]@np.array((orient@Q(X,-sole[1])).to_matrix()).T+np.array(foot)
            pts=pts[pts[:,2]<h+.039]
            if len(pts):
                gap=min(pz-self.alt(px,py) for px,py,pz in pts)
                foot.z+=(.00016-gap)*weight
        return foot,orient
def passing(where,cast,a,b,height,move='walk',gesture='',lod=1,phase=.126,period=None,pack=True,**params):
    end=bpy.context.scene.frame_end
    p=V(a);d=V(b)-p
    length=math.hypot(d.x,d.y)
    heading=atan2(d.x,-d.y)
    period=period or (8.34 if move=='run' else 13.52)
    stride=length*period/(end-1.)
    p-=rotz(heading)@v(0,-(phase-.51)*stride)
    pl=students.person(where,cast,p,heading,move,gesture,lod,pack,phase=phase,period=period,path=Slope(p,heading,height,stride),**params)
    return pl
