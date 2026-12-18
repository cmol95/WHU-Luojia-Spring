"""World-units blocking of the 84-frame eastbound shot in the engineering quad.
Also runs before rendering to check the action in gate and moving vehicle frames.
"""
from math import *
def smooth(t):
    t=max(0.,min(1.,t))
    return t*t*(3.-2.*t)
def camera(f):
    t=(f-1.)/83.
    u=smooth(t)
    pos=(2.756+.793*t,-69.883+.094*t,5.906+.813*smooth((t-.731)/.33))
    target=(-10.736+3.884*u,-11.99,7.501-1.962*smooth((t+.112)/.551)+2.962*smooth((t-.719)/.323))
    focus=1./(1./56.+(1./14.636-1./56.)*(smooth((f+3)/26)-smooth((f-58)/22)))
    return pos,target,focus,33.316
def position(f):
    t=(f-1.)/83
    return -8.932+22.296*t-.118*sin(tau*t+.319)
def view(f):
    import numpy as np
    p,t,focus,lens=camera(f)
    p=np.array(p);a=np.array(t)-p
    a/=np.linalg.norm(a)
    right=np.cross(a,(0.,0.,1.))
    right/=np.linalg.norm(right)
    up=np.cross(right,a)
    def proj(x,y,z):
        q=np.array([x,y,z])-p
        scale=lens/(a@q)/36.
        return (.5+scale*float(q@right),.5-scale*float(q@up)*3840/1608)
    return proj
def report():
    import numpy as np
    for f in [1,8,16,22,29,35,41,52,59,65,70,73,76,78,80,84]:
        pr=view(f)
        x=position(f)
        u=[pr(x+t,-54.973+side,5)[0]for side in [-1.04,1.04] for t in [-3.205,2.79]]
        v=[pr(x+t,-55.875,3.487+.0072*x)[1]for t in (-1.65,1.65)]
        h=pr(0.,-1.46,20.513);g=pr(0.,-6.,.47)
        print('%d  x=%.2f  width %.2f to %.2f bottom %.3f top %.3f gate %.3f %.3f'%(f,x,min(u),max(u),max(v),h[1],*g))
if __name__=='__main__':report()
