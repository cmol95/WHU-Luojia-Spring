"""Procedural layered materials in linear colour. Units are metres."""
from geo import *
import functools
class Nodes:
    def __init__(self,tree):
        self.tree=tree;self.nodes=tree.nodes;self.links=tree.links
        self.nodes.clear()
        self.pos=None;self.b=None
    def n(self,key,label='',**kw):
        ob=self.nodes.new(key if key.startswith('Compositor') else 'ShaderNode'+key)
        for k,a in kw.items():setattr(ob,k,a)
        if label:ob.label=label
        return ob
    def wire(self,a,s):
        if isinstance(a,bpy.types.NodeSocket):self.links.new(a,s)
        elif isinstance(a,str):s.default_value=(*shade(a),1.)
        elif isinstance(a,(list,tuple)) and s.type=='RGBA':
            s.default_value=(*a,1) if len(a)==3 else a
        else:s.default_value=a
        return s
    def connect(self,node,items):
        for k,val in items.items():self.wire(val,node.inputs[k])
        return node
    def math(self,operation,a,b=0,c=0,sat=False):
        n=self.n('Math',operation=operation,use_clamp=sat)
        for i,x in enumerate((a,b,c)):self.wire(x,n.inputs[i])
        return n.outputs[0]
    def add(self,a,b):return self.math('ADD',a,b)
    def mul(self,a,b):return self.math('MULTIPLY',a,b)
    def ramp(self,v,lo,hi,from_=0,to=1,mode='LINEAR'):
        n=self.n('MapRange',clamp=True,interpolation_type=mode)
        self.connect(n,{0:v,1:lo,2:hi,3:from_,4:to})
        return n.outputs[0]
    def mix(self,a,b,f=.5,mode='MIX'):
        n=self.n('MixRGB',blend_type=mode)
        self.connect(n,{0:f,1:a,2:b});return n.outputs[0]
    def tint(self,a,b,f=1):return self.mix(a,b,f,'MULTIPLY')
    def vector(self,a,b,op='MULTIPLY'):
        n=self.n('VectorMath',operation=op)
        self.connect(n,{0:a,1:b});return n.outputs[0]
    def scale(self,a,x):
        return self.vector(a,(x,x,x) if isinstance(x,(int,float)) else x)
    def coord(self,space='Object'):
        if space=='World':return self.n('NewGeometry').outputs['Position']
        if space=='Object' and self.pos is not None:return self.pos
        n=self.n('TexCoord').outputs[space]
        if space=='Object':self.pos=n
        return n
    def split(self,coord):
        n=self.n('SeparateXYZ');self.wire(coord,n.inputs[0]);return n.outputs
    def noise(self,v,scale=1,detail=4,r=.58,dist=0):
        n=self.n('TexNoise')
        self.connect(n,{0:v,'Scale':scale,'Detail':detail,'Roughness':r,'Distortion':dist})
        return n.outputs[0]
    def tex(self,f,v=None,raw=False,box=True):
        img=bpy.data.images.load(str(f),check_existing=True)
        if raw:img.colorspace_settings.name='Non-Color'
        n=self.n('TexImage',image=img)
        if box:n.projection='BOX';n.projection_blend=.18
        if v is not None:self.wire(v,n.inputs[0])
        return n
    def scan(self,key,meter,coord=None,maps=('diff','disp','rough')):
        path=DATA/'tex';src=self.scale(coord if coord is not None else self.coord(),1/meter)
        if bpy.app.version[:2]>=(5,2):
            return [self.tex(next(path.glob(key+'_'+name+'_*')),src,name!='diff',True).outputs[0] for name in maps]
        # Pick the dominant local axis explicitly. Avoids the Cycles GPU box sampling
        # path that produced transient horizontal glints on this device.
        x,y,z=self.split(src)
        a,b,c=[self.math('ABSOLUTE',t) for t in self.split(self.coord('Normal'))]
        side=self.math('GREATER_THAN',a,self.math('MAXIMUM',b,c))
        top=self.math('GREATER_THAN',c,self.math('MAXIMUM',a,b))
        u=self.math('MULTIPLY_ADD',side,self.math('SUBTRACT',y,x),x)
        v1=self.math('MULTIPLY_ADD',top,self.math('SUBTRACT',y,z),z)
        src=self.connect(self.n('CombineXYZ','立面 / 地面投射'),{0:u,1:v1}).outputs[0]
        out=[]
        for name in maps:
            f=next(path.glob(key+'_'+name+'_*'))
            out.append(self.tex(f,src,name!='diff',False).outputs[0])
        return out
    def bump(self,h,scale=.005,amount=.55,normal=None):
        n=self.n('Bump')
        self.connect(n,{'Strength':amount,'Distance':scale,'Height':h})
        if normal is not None:self.wire(normal,n.inputs['Normal'])
        return n.outputs[0]
    def tintattr(self):return self.n('Attribute',attribute_name='Tint').outputs[0]
    def pbr(self,c,r=.5,metal=0,nrm=None,**fields):
        b=self.n('BsdfPrincipled')
        self.connect(b,{'Base Color':c,'Roughness':r,'Metallic':metal,**fields})
        if nrm is not None:self.wire(nrm,b.inputs['Normal'])
        self.b=b
        return b.outputs[0]
    def shader(self,name,**args):
        return self.connect(self.n(name),args).outputs[0]
    def thin(self,c,f=.32,r=.43,nrm=None,**fields):
        a=self.pbr(c,r,nrm=nrm,**fields)
        b=self.n('BsdfTranslucent')
        self.wire(c,b.inputs[0])
        if nrm is not None:self.wire(nrm,b.inputs['Normal'])
        return self.blend(a,b.outputs[0],f)
    def blend(self,a,b,f):
        return self.connect(self.n('MixShader'),{0:f,1:a,2:b}).outputs[0]
    def layout(self,last):
        count={};dist={last:0}
        for _ in range(len(self.nodes)):
            changed=False
            for lk in self.links:
                n=dist.get(lk.to_node)
                if n is not None and dist.get(lk.from_node,-1)<n+1:
                    dist[lk.from_node]=n+1;changed=True
            if not changed:break
        for n in reversed(list(self.nodes)):
            d=dist.get(n,0)
            n.location=(400-300*d,300-count.get(d,0))
            count[d]=count.get(d,0)+(640 if n.type=='BSDF_PRINCIPLED' else 410 if n.type.startswith('TEX_') else 310)
    def output(self,shader):
        out=self.n('OutputMaterial')
        self.wire(shader,out.inputs[0]);self.layout(out)

def make(name,display):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*shade(display),1)
    m.use_nodes=True
    return m,Nodes(m.node_tree)
def plain(name,c,r=.55,met=0,**props):
    m,n=make(name,c);n.output(n.pbr(c,r,met,**props));return m
def scanned(name,key,tint,meter,rough,bump,wet=False,weather=False,intensity=1,sat=.42):
    m,n=make(name,tint)
    a=n.coord()
    col,he,ro=n.scan(key,meter,a)
    gray=n.n('RGBToBW');n.wire(col,gray.inputs[0])
    base=n.mix(gray.outputs[0],col,sat)
    if key=='dark_brick_wall':
        base=n.mix((.076,.076,.076),n.scale(base,.61),.64,'ADD')
    tint=tuple(x*intensity for x in shade(tint))
    col=n.tint(base,tint)
    if key=='granular_concrete':
        # Uneven exposure and water-borne deposits on old granite instead of a clean tiled repeat.
        co=n.coord('World')
        large=n.noise(co,.147,5,.66,.245)
        chips=n.noise(co,15.13,4,.64,.316)
        dark=n.ramp(n.add(large,n.mul(chips,.47)),.692 if not wet else .624,.967,0,.80,'SMOOTHSTEP')
        col=n.tint(col,(.56,.59,.604),dark)
        col=n.tint(col,(1.23,1.23,1.222),n.ramp(chips,.442,.665))
        nrm=n.n('NewGeometry').outputs['Normal']
        low=n.ramp(n.split(nrm)[2],-.16,.401,.655,.045)
        if wet:
            z=n.split(co)[2];band=n.math('FRACT',n.mul(z,1/.165))
            base=n.ramp(n.add(band,n.mul(chips,.289)),.125,.52,1,0,'SMOOTHSTEP')
            stain=n.add(n.mul(base,.79),n.mul(n.ramp(chips,.3,.461,1,0),.37))
            col=n.tint(col,(.224,.245,.247),n.mul(stain,low))
    r=n.ramp(ro,.22,.94,max(.16,rough-.2),min(.96,rough+.18))
    fac=.66;extra={}
    if weather:
        # Thin oxidized mineral and algal streaks in the rain shadow.
        stain=n.noise(n.scale(a,(2.9,2.9,.42)),1,5,.64,.24)
        mottled=n.noise(a,.41,5,.67,.23)
        stain=n.ramp(n.add(stain,n.mul(mottled,.56)),.76,1.054,0,.58 if key=='granular_concrete' else .62,'SMOOTHSTEP')
        col=n.tint(col,(.39,.39,.36),stain)
        col=n.tint(col,(.79,.75,.68),n.ramp(mottled,.38,.74))
    if wet:
        a=n.coord('World')
        puddles=n.noise(a,.46,5,.55,.34)
        patch=n.noise(a,3.6,5,.55,.36)
        mask=n.add(puddles,n.mul(patch,.28))
        w=n.ramp(mask,.506,.796,0,1,'SMOOTHSTEP')
        pool=n.ramp(mask,.703,.739,0,1,'SMOOTHSTEP')
        r=n.mul(r,n.ramp(w,0,1,.98,.32))
        col=n.tint(col,(.56,.57,.60) if key!='asphalt_02' else (.409,.456,.512),w)
        fac=n.ramp(pool,0,1,.65,.035)
        extra={'Coat Weight':n.ramp(w,.1,1,.065,.82),'Coat Roughness':n.ramp(mask,.59,.721,.32,.048),'Coat IOR':1.333}
    nor=n.bump(he,bump,fac)
    if wet:extra['Coat Normal']=nor
    n.output(n.pbr(col,r,nrm=nor,**extra))
    return m
# image, tint, repeat scale, base roughness, displacement, wet, weathered, albedo gain, saturation
scans={
 'granite':('granular_concrete','eee9de',1.35,.67,.004,False,True,2.34,.24),
 'limestone':('granular_concrete','f0efe9',1.67,.66,.003,False,True,2.28,.27),
 'cement':('concrete_wall_006','e3e0d8',2.12,.67,.004,False,True,3.8,.25),
 'base_stone':('concrete_floor_worn_02','ccc9c1',1.6,.75,.004,False,True,1.62,.24),
 'worn':('dirty_concrete','c0bbae',2.15,.63,.008,False,True,1.22,.55),
 'brick':('dark_brick_wall','b9c0c9',1.21,.8,.005,False,True,2.14,.16),
 'wetstone':('concrete_floor_worn_02','e1e1de',2.31,.64,.004,True,False,1.636,.26),
 'riser':('granular_concrete','c3bfba',1.26,.787,.003,False,False,1.62,.24),
 'riserfoot':('granular_concrete','807e74',1.26,.762,.003,False,False,1.34,.24),
 'step':('granular_concrete','e2e3e4',1.26,.66,.003,True,False,1.94,.24),
 'road':('asphalt_02','dddad7',3.52,.63,.005,True,False,1.21,.36),
 'dampbase':('concrete_wall_006','cfcfca',2.11,.58,.005,True,True,2.6,.25),
 'tilefloor':('granite_tile_03','f1f0eb',2.67,.54,.002,True,False,2.46,.45),
 'floor':('concrete_floor_worn_02','e2dfdb',1.91,.64,.002,False,False,1.78,.6),
 'twig_detail':('sakura_bark','b3a5a1',.053,.57,.00062,False,True,.75,.71),
 'sakura':('sakura_bark','b7b4b1',.74,.69,.014,False,True,1.06,.61),
 'camphor':('japanese_camphor_bark','a59f98',1.34,.73,.019,False,True,.76,.48),
 'sequoia':('metasequoia_bark','e2d3c7',1.15,.75,.014,False,True,1.15,.66),
 'plane':('bark_platanus','e5e0d4',1.74,.78,.013,False,False,1.93,.73),
 'grass':('grass_ground','9dd286',2.75,.83,.012,False,False,1.02,.58),
 'loam':('forest_ground_04','9e9183',2.3,.86,.016,False,False,1,.77),
 'moss':('mossy_rock','879449',1.27,.84,.012,False,False,.8,.93)
}
basic={
 'bronze':('655342',.34,.74),'steel':('a0a09b',.26,.78),'iron':('2a2828',.52,.54),'brass':('c49849',.25,.72),
 'mahogany':('652f25',.44),'cedar':('50352a',.57),'oak':('a57552',.47),'walnut':('634534',.42),'oldred':('762f28',.56),
 'joint':('57524d',.87),'void':('161920',.84),'ink':('242226',.75),'paint':('e4dfd7',.63),'wall':('c9c4b8',.8),'paper':('e8e4d6',.7),
 'twig':('352327',.71),'budstem':('863844',.68),'sepal':('9c4c53',.68),'filament':('fff4d9',.45),'pollen':('e2a644',.56),'styles':('cace83',.51),
 'stalk':('845649',.62),'pit':('9d393f',.55),'bud':('eeabbc',.48),'young':('abc569',.43),'root':('463432',.74),
 'darkglass':('1b242a',.18,.37),'bluestone':('879398',.67),'clay':('a56246',.67),'waterline':('9f9158',.76),
}
def aged(name,c,rough,bump=.0008,coat=.13):
    m,n=make(name,c)
    p=n.coord()
    age=n.noise(p,5.16,4,.64);f=n.noise(p,110,3,.56)
    col=n.tint(c,n.mix((.46,.49,.53),(1.4,1.29,1.23),n.ramp(age,.25,.76)))
    col=n.mix(col,'bca584',n.ramp(n.add(f,n.mul(age,.42)),.974,1.08,0,.64))
    n.output(n.pbr(col,n.ramp(age,.3,.72,rough+.09,rough-.08),nrm=n.bump(f,bump,.42),**{'Coat Weight':coat,'Coat Roughness':rough*.82}))
    return m
def leaf(name,fac,rough,petal=False):
    m,n=make(name,'f7dee4' if petal else '628239')
    c=n.tintattr()
    if petal:
        a=n.coord()
        f=n.noise(a,630,3,.52)
        c=n.tint(c,n.mix((.86,.80,.83),(1.14,1.12,1.08),f))
        b=n.bump(f,.000034,.21)
        n.output(n.thin(c,fac,rough,nrm=b,**{'Sheen Weight':.14,'Coat Weight':.1,'Coat Roughness':.24,'IOR':1.39}))
    elif name=='flower':
        n.output(n.thin(c,fac,rough,**{'IOR':1.38,'Emission Color':c,'Emission Strength':.117}))
    else:n.output(n.thin(c,fac,rough,**{'IOR':1.41,'Emission Color':c,'Emission Strength':.059 if name=='leaf' else .013}))
    return m
def define(key,mat):
    CACHE[key]=mat
    return mat
def get(key):
    if isinstance(key,bpy.types.Material):return key
    if key in CACHE:return CACHE[key]
    if key in scans:m=scanned(key,*scans[key])
    elif key in basic:m=plain(key,*basic[key])
    elif isinstance(key,tuple):
        if key[0]=='light':
            _,c,p=key;m,n=make('灯 · '+c,c);n.output(n.shader('Emission',Color=c,Strength=p))
        elif key[0]=='thin':
            _,c,f=key;m,n=make('薄片 · '+c,c);n.output(n.thin(c,f))
        elif key[0]=='tint':
            base,f=key[1:];m=get(base).copy();m.name=f'{base} · {f}'
            n=m.node_tree;p=next(nd for nd in n.nodes if nd.type=='BSDF_PRINCIPLED');s=p.inputs['Base Color']
            if s.is_linked:
                a=s.links[0].from_socket;t=n.nodes.new('ShaderNodeMixRGB');t.blend_type='MULTIPLY'
                t.inputs[0].default_value=1;t.inputs[2].default_value=(f,f,f,1);t.location=p.location+V((-240,230))
                n.links.new(a,t.inputs[1]);n.links.new(t.outputs[0],s)
            else:s.default_value=tuple(x*f for x in s.default_value[:3])+(1,)
        else:m=plain(str(key),*key)
    elif key=='petal':m=leaf(key,.36,.42,True)
    elif key=='flower':m=leaf(key,.31,.48)
    elif key=='leaf':m=leaf(key,.287,.487)
    elif key=='grassblade':m=leaf(key,.18,.65)
    elif key=='tile':m=aged('孔雀蓝 · 筒瓦','25777b',.29,.00095,.58)
    elif key=='tilelight':m=aged('青碧 · 瓦当','47898a',.32,.001,.46)
    elif key=='tiledark':m=aged('绿釉 · 板瓦','21575a',.34,.001,.49)
    elif key=='lacquer':m=aged('朱漆 · 窗梃','80403d',.51,.0018,.15)
    elif key=='noglass':m=plain(key,'182031',.24,.47)
    elif key in ['glass','wglass','raindrop']:
        m,n=make(key,'687779')
        if key=='glass':
            gl=n.pbr('546367',.125,.22,**{'Coat Weight':.75,'Coat Roughness':.065})
            tr=n.shader('BsdfTransparent',Color='f3f2ec');n.output(n.blend(gl,tr,.665))
        else:
            out=n.pbr('faffff',.028,**{'Transmission Weight':1.,'IOR':1.333 if key=='raindrop' else 1.48})
            n.output(n.blend(out,n.shader('BsdfTransparent',Color='f5fafa'),n.n('LightPath').outputs['Is Shadow Ray']))
    elif key.startswith('#'):m=plain(key,key)
    else:raise KeyError('Unknown material '+str(key))
    return define(key,m)
CACHE={}
def reset():CACHE.clear()

def interior_woods():
    """Override generic distant colours in the shot being built, before allocating any meshes."""
    scans.update({
       'oak':('oak_veneer_01','f5ece2',1.02,.495,.000482,False,False,1.035,.814),
       'walnut':('american_walnut_veneer','f6e7d6',.985,.467,.000291,False,False,1.371,.796),
       'desktop':('wood_table_001','e9d9c8',1.542,.523,.000956,False,False,1.112,.702),
       'parquet':('herringbone_parquet','ddd0c7',3.476,.56,.0013,False,False,1.292,.854),
       'paint':('white_plaster_02','fdfaf5',1.439,.812,.000764,False,False,1.36,.336),
       'indigo':('denim_fabric','d8dce7',.131,.72,.000345,False,False,1.155,.851)
    })
