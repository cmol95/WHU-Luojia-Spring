"""Read the film's projected geographic references from ordinary Python or Blender.
No dependencies. Coordinates are metres, +Y up the stairs and +Z vertical.
"""
from pathlib import Path
import json,math
ROOT=Path(__file__).resolve().parent
def read_json(name):
    with (ROOT/name).open(encoding='utf8') as f:return json.load(f)
d=read_json('campus.json')
objects=d['objects']
places={key:objects[id] for key,id in d['aliases'].items()}
grid=read_json('terrain.json')
far=read_json('terrain_far.json')
water=grid['water_z']
pond=grid['luoying_pond_z']
def bilinear(g,x,y):
    i=(x-g['x0'])/g['step'];j=(y-g['y0'])/g['step']
    if not 0<=i<=g['width']-1 or not 0<=j<=g['height']-1:return None
    u=min(int(i),g['width']-2);v=min(int(j),g['height']-2)
    a,b=i-u,j-v
    p,q=g['z'][v],g['z'][v+1]
    return (p[u]*(1-a)+p[u+1]*a)*(1-b)+(q[u]*(1-a)+q[u+1]*a)*b
def height(x,y):
    z=bilinear(grid,x,y)
    if z is None:z=bilinear(far,x,y)
    if z is None:raise ValueError(f'Outside campus reference: {x},{y}')
    return z
def path3d(e,spacing=3,offset=0):
    """Densify road vertices before draping. Skip stairs, tunnels and bridges that need separate levels."""
    pt=e['xy'];res=[]
    for p,q in zip(pt,pt[1:]):
        n=max(1,math.ceil(math.dist(p,q)/spacing))
        for i in range(n):
            u=i/n
            x,y=p[0]*(1-u)+q[0]*u,p[1]*(1-u)+q[1]*u
            res.append((x,y,height(x,y)+offset))
    x,y=pt[-1];res.append((x,y,height(x,y)+offset))
    return res
def mesh(g=grid,stride=1,box=None):
    """Return upward-facing triangles; box is optionally (xmin,ymin,xmax,ymax)."""
    start=0;stop=g['width'];lo=0;hi=g['height']
    if box is not None:
        a,b,c,d=box
        step=g['step'];x0=g['x0'];y0=g['y0']
        start=max(0,math.floor((a-x0)/step));stop=min(stop,math.ceil((c-x0)/step)+1)
        lo=max(0,math.floor((b-y0)/step));hi=min(hi,math.ceil((d-y0)/step)+1)
    verts=[];faces=[]
    w=len(range(start,stop,stride))
    for j in range(lo,hi,stride):
        for i in range(start,stop,stride):
            k=len(verts)
            verts.append((g['x0']+i*g['step'],g['y0']+j*g['step'],g['z'][j][i]))
            if i>start and j>lo:faces.extend(((k-1-w,k-w,k),(k-1-w,k,k-1)))
    return verts,faces
if __name__=='__main__':
    for name in ('老图书馆','老文学院','九一二操场','行政楼','珞珈山','凌波门','武汉大学牌楼'):
        x,y=places[name]['center'];print(name,round(x,1),round(y,1),round(height(x,y),2))
    v,f=mesh(box=(-10,-5,10,100))
    assert len(v)==5*22 and len(f)==2*4*21
