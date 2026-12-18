"""Length constrained paper strips. The profile is integrated from a tangent field,
not blended between flat poses. Geometry in metres along the text (+x right, +y heading).
Spine and free edges are shared across the two editorial cuts."""
import numpy as np
from math import pi
WIDTH=.147
LENGTH=.205
THICK=.000091
LEVEL=.00739
GAP=.000127
PEN=(.1814,-.006)
A=np.linspace(0,1,77);B=np.linspace(-.5,.5,19)
D=(A[1:]+A[:-1])*.5
U,V=np.meshgrid(D,B)
SX=WIDTH*D
def t_smooth(t):
    x=np.clip(t,0,1)
    return x*x*(3-2*x)
def tangent(f,page):
    base=.239*np.exp(-U*13.76)-.0162+.0043*np.cos(U*4.649+1.373)
    if page==0:return np.pi-base
    if page==3:return base
    k=page-1
    # Gust, decelerating sweep through the air, edge tap and damped rebound.
    t=(f-(4.75+30.834*k))/(38.872+7.725*k)
    bow=np.sin(t_smooth(t)*pi)
    corner=(V*.35+V*V*.24)*(-1 if k else 1)
    phase=t+(.43*(U-.373)+.046*corner)*bow
    p=t_smooth(phase)
    ripple=np.sin((.34*f+.74)*1.258+U*3.36+V*.093+2*k)
    bend=(.318*np.sin(4.21*U+1.528)+.086*ripple+.128*np.cos(t*8.0+U*2.76))
    a=base+(pi-2*base)*p+np.sin(np.pi*p)*bend
    tremble=(.039-k*.012)*np.exp(-((t-.125)*11)**2)*U**2.74
    # The free edge of the second leaf never dives into the solid block below it.
    a+=tremble*(.68+.31*np.sin(.977*f+U*5))
    if t>.889:
        q=max(0,t-.889)
        a-=.116*U**.676*(1-np.cos(38.*q))*np.exp(-18.*q)
    return a
def positions(f,page):
    angle=tangent(f,page)
    s,c=np.sin(angle),np.cos(angle)
    def integrate(a):return np.pad(np.cumsum(a*WIDTH/len(D),axis=1),((0,0),(1,0)))
    x,z=integrate(c),integrate(s)+LEVEL
    y=np.broadcast_to(B[:,None]*LENGTH,x.shape)
    cosv=np.pad(c,((0,0),(0,1)),mode='edge')
    sinv=np.pad(s,((0,0),(0,1)),mode='edge')
    if page in (1,2):
        d=(1.5-page)*GAP
        x=x-sinv*d;z=z+cosv*d
    else:
        z-=GAP*1.5
        x+=(-1 if page==0 else 1)*.000032
    return np.stack((x,y,z),axis=2).astype('f')
def floor_z(x):
    x=np.array(x)
    pos=positions(0,3)[0]
    return np.interp(np.abs(x),pos[:,0],pos[:,2])+(x<0)*(2*GAP)
def uv_block():
    return [(x,y+.5) for y in B for x in A]
