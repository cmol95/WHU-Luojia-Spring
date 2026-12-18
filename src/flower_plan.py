"""Capture the authored S11 shoot, retaining all positions chosen for the lens.
The same five primary branch lines and twelve flower clusters are used before
and after the close-up refinement. Wind and optics are authored separately.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geo import *
import sakura
class Drawing:
    def __init__(self):
        self.shoots=[];self.spurs=[];self.flowers=[]
    def shoot(self,pts,rd):
        self.shoots.append((pts,rd))
    def spur(self,base,d,count,stage):
        self.spurs.append((base,d,count,stage))
        self.current=[]
    def flower(self,ctrl,seg,p,d,bud,opening,state):
        # Replay just the measurable flower properties, without modifying
        # the stream that selects later flower centres and stalk lengths.
        r=random.Random();r.setstate(state)
        q=basis(d,r.random()*tau)
        size=r.uniform(.88,1.08)
        pink=clamp(r.betavariate(1.9,6)*.51+(1-opening)*.45)
        r.choice(range(4))
        for i in range(5):r.uniform(-.13,.13);r.choice(range(4))
        start=r.random()*pi
        self.current.append(p)
        index=len(self.spurs)
        self.flowers.append(dict(group=index,index=len(self.current),ctrl=ctrl,seg=seg,
                  p=p,d=d,q=q,bud=bud,opening=opening,size=size,pink=pink,turn=start))
def plan(seed=17):
    drawing=Drawing()
    sakura.hero(seed,portrait=True,record=drawing)
    # The lower lateral curves behind the hanging drop. Carry the entire
    # inflorescence at its fourth knot together, so the stamen and petal
    # poses remain relative to the stalk. Keep the top attachment fixed.
    offset=v(.0027,.0217,-.00124)
    path,radii=drawing.shoots[3]
    def bend(k):return offset*smooth((k-2.)/10.)
    drawing.shoots[3]=([p+bend(k) for k,p in enumerate(path)],radii)
    at,axis,count,stage=drawing.spurs[8]
    drawing.spurs[8]=(at+offset,axis,count,stage)
    for fl in drawing.flowers:
        if fl['group']==9:
            for prop in ('ctrl','seg','p'):fl[prop]=fl[prop]+offset
    return drawing
if __name__=='__main__':
    x=plan()
    d=dict(shoots=x.shoots,spurs=x.spurs,flowers=x.flowers)
    (ROOT/'cache/tmp/flower17.json').write_text(json.dumps(d,default=list,indent=2),'utf8')
    print('S11',len(x.shoots),len(x.spurs),len(x.flowers),'bud',sum(1 for f in x.flowers if f['bud']))
