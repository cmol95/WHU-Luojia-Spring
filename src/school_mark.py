"""The three gates share one optional local enamel map. No embedded crest.
The campus lettering is independent, using extruded geometry in metres."""
from geo import *
import mats
from functools import lru_cache
BASE=DATA/'identity'
SOURCE=ROOT/'local'/'WHU-1893.png'
STANDARD='https://www.whu.edu.cn/xxgk/wdbs.htm'
def check():
    if not SOURCE.is_file():raise FileNotFoundError('请先运行 python fetch.py --build')
def crest(where,p):
    check()
    body=Mesh()
    body.cylinder('iron',p+Y*.023,p-Y*.046,.302,160)
    body.cylinder('steel',p-Y*.045,p-Y*.0548,.293,160)
    body.cylinder(('115740',.334,.102),p-Y*.053,p-Y*.067,.2854,192)
    body.ring('steel',p-Y*.055,Y,.2909,.0031,192,11)
    body.done('湖滨 / 校徽金属背板',where,edge=.0012)
    m,n=mats.make('武大校徽 / 珞珈蓝与珞珈绿','115740')
    t=n.tex(SOURCE,box=False)
    t.interpolation='Linear'
    t.extension='EXTEND'
    t.image.alpha_mode='STRAIGHT'
    t.image.colorspace_settings.name='sRGB'
    n.output(n.pbr(t.outputs[0],.384,.012,**{'Coat Weight':.144,'Coat Roughness':.284,'Specular IOR Level':.305}))
    # A tessellated circular face with Cartesian UVs, never mirrored or stretched.
    g=Mesh();centre=p-Y*.0675;r=.28537
    num=256
    xy=[(0.,0.)]+[(cos(tau*j/num),sin(tau*j/num)) for j in range(num)]
    g.points([centre+v(x*r,0,z*r) for x,z in xy])
    g.uv=[(.5+x*.5,.5+z*.5) for x,z in xy]
    for i in range(num):g.f(m,(0,1+i,1+(i+1)%num))
    ob=g.done('武汉大学 / 双色校徽',where)
    ob['源文件']='local/WHU-1893.png'
    ob['标识规范']=STANDARD
    ob['蓝绿']='002554 / 115740'
    ob['校徽中心']=list(centre);ob['直径']=r*2
    return ob
@lru_cache(None)
def characters():
    d=json.loads((BASE/'school-name.json').read_text('utf8'))
    return d['glyphs']
def sign(where,name,centres,heights,mat,rot=0,depth=.027,parent=None):
    """One connected master asset per inscription. Centre coordinates are the rear faces.
    Normal is -Y before rotation. Left to right on the outside of each physical face.
    """
    q=rotz(rot) if isinstance(rot,(int,float))else rot
    g=Mesh()
    for ch,o,h in zip('武汉大学',centres,heights):
        d=characters()[ch]
        pts=[V(o)+q@v(h*u,0,h*w) for u,w in d['verts']]
        j=g.points(pts);k=g.points([p-q@Y*depth for p in pts])
        for aa,bb,cc in d['front']:
            g.f(mat,(k+aa,k+bb,k+cc))
            g.f(mat,(j+cc,j+bb,j+aa))
        for a,b in d['edges']:
            g.f(mat,(j+a,j+b,k+b,k+a))
    ob=g.done(name,where,parent=parent,edge=min(.00138,depth*.12,min(heights)*.0023) if depth>.002 else 0.)
    ob['字样']='武汉大学'
    ob['字形依据']='校徽中的毛体校名，逐字还原为立体轮廓'
    return ob
def gate_name(where,x):
    sign(where,'凌波门 / 毛体校名',[(x+u,-.0582,z) for u,z in ((.132,2.71),(.122,2.255),(.133,1.891),(.134,1.534))],
         (.449,.404,.209,.382),('b20819',.343,.13),depth=.054)
