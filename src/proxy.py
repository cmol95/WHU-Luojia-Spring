"""Read only the CC0 MakeHuman system asset pack. No software code from MakeHuman is run.
The base coordinates are expressed in decimetres, Y-up. Exporter maps these to Z-up metres."""
import os,sys,re,json,math
from pathlib import Path
from functools import lru_cache
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'assets'/'figure'
@lru_cache(maxsize=64)
def meshfile(p,group=None):
    coords=[];texcoords=[];faces=[];uv=[];mats=[];groups=[];g=None;mt=''
    for line in Path(p).read_text('utf8',errors='ignore').splitlines():
        data=line.strip().split()
        if not data:continue
        tp=data[0]
        if tp=='v':coords.append(tuple(map(float,data[1:4])))
        elif tp=='vt':texcoords.append(tuple(map(float,data[1:3])))
        elif tp=='g':g=' '.join(data[1:])
        elif tp=='usemtl':mt=' '.join(data[1:])
        elif tp=='f' and (group is None or group==g):
            inds=[a.split('/') for a in data[1:]]
            faces.append(tuple(int(x[0])-1 for x in inds));mats.append(mt);groups.append(g)
            uv.extend([(int(x[1])-1) if len(x)>1 and x[1] else 0 for x in inds])
    return np.array(coords),faces,np.asarray(texcoords or [(0,0)])[uv],mats,groups
@lru_cache(maxsize=4)
def skeleton():
    return json.loads((BASE/'default.mhskel').read_text('utf8'))
def fit(sex='female',weights=(.08,.0,.12)):
    vs=meshfile(BASE/'base.obj','body')[0].copy()
    prefix='universal-'+sex+'-young-'
    for target,factor in [(f'asian-{sex}-young',1.),(prefix+'averagemuscle-averageweight',1.),(prefix+'minmuscle-minweight',weights[0]),(prefix+'averagemuscle-maxweight',weights[1]),(prefix+'maxmuscle-averageweight',weights[2])]:
        if not factor:continue
        dat=(BASE/(target+'.target')).read_text('utf8').strip().splitlines()
        if not any(l.strip() and not l.startswith('#') for l in dat):continue
        moves=np.loadtxt(dat,ndmin=2)
        vs[moves[:,0].astype(int)]+=moves[:,1:]*factor
    return vs
def landmarks(vs):
    j=skeleton();bs=j['bones']
    return {k:np.array([vs[j['joints'][b[part]]].mean(axis=0) for part in ('head','tail')]) for k,b in bs.items()}
def reshape(vs):
    return vs[..., [0,2,1]]*[1,-1,1]
@lru_cache(maxsize=2)
def baseweights(dex=False):
    result={}
    data=json.loads((BASE/'default_weights.mhw').read_text('utf8'))['weights']
    for nm,table in data.items():
        short=nm.split('.')[0];side=nm[len(short):]
        if short.startswith('upperleg'):dst='thigh'+side
        elif short.startswith('lowerleg'):dst='shin'+side
        elif short.startswith('toe') or short=='foot':dst='foot'+side
        elif short.startswith('upperarm'):dst='arm'+side
        elif short.startswith('lowerarm'):dst='fore'+side
        elif short.startswith('finger'):dst=nm if dex else ('thumb' if short.startswith('finger1') else 'digits')+side
        elif short.startswith('metacarpal') or short=='wrist':dst='palm'+side
        elif short in ('spine01','spine02','spine03','breast','clavicle','shoulder01'):dst='chest'
        elif short in ('spine04','spine05'):dst='waist'
        elif short in ('pelvis','root'):dst='pelvis'
        elif short.startswith('neck'):dst='neck'
        else:dst='head'
        if dst not in result:result[dst]=np.zeros(len(meshfile(BASE/'base.obj','body')[0]),np.float32)
        a=np.array(table)
        if len(a):result[dst][a[:,0].astype(int)]+=a[:,1].astype(np.float32)
    names=list(result);names.sort()
    w=np.array([result[k] for k in names]).T.copy()
    return names,w/np.maximum(w.sum(1,keepdims=True),.0001)
if __name__=='__main__':
    for sex in ['female','male']:
        vs=fit(sex)
        m=meshfile(BASE/'base.obj','body')
        mask=np.unique(np.array([q for f in m[1] for q in f]))
        w=baseweights()[1]
        print('Body',len(mask),mask.max(),len(m[1]),vs[mask].min(0),vs[mask].max(0),'zero weights:',np.sum(w[mask].sum(1)<.9))
        b=landmarks(vs)
        if sex=='female':
            for k in ('root','spine01','spine03','spine05','upperleg01.L','lowerleg01.L','foot.L','clavicle.L','upperarm01.L','lowerarm01.L','wrist.L','finger1-1.L','finger3-1.L','finger3-3.L','neck01','head'):
                print(k,reshape(b[k]).round(3).tolist())

@lru_cache(maxsize=128)
def find(name):
    root=BASE/'system'
    f=next(root.glob('*/'+name+'/*.mhclo'),None)
    if f is None:f=next(root.glob('*/'+name+'.mhclo'),None)
    if f is None:f=next((BASE/'extras').rglob(name+'.mhclo'),None)
    if f is None:raise FileNotFoundError(name)
    return f
@lru_cache(maxsize=128)
def definition(name):
    f=find(name);meta={};indices=[];mask=[];phase='meta'
    for line in f.read_text('utf8',errors='ignore').splitlines():
        parts=line.split()
        if not parts or parts[0]=='#':continue
        key=parts[0]
        if key.startswith('#'):continue
        if not key[0].isdigit():
            if key in ('verts','delete_verts','weights','faces'):phase=key
            meta[key]=parts[1:]
            continue
        if phase=='verts':
            if len(parts)==1:parts=[parts[0]]*3+[1,0,0,0,0,0]
            indices.append(list(map(float,parts[:9])))
        elif phase=='delete_verts':
            i=0
            while i<len(parts):
                if parts[i]=='-':
                    mask.extend(range(int(parts[i-1])+1,int(parts[i+1])+1));i+=2
                else:
                    mask.append(int(parts[i]));i+=1
    return f,meta,np.array(indices),np.array(mask,dtype=int)
def garment(name,vs,dex=False):
    f,meta,table,mask=definition(name)
    objpath=f.parent/' '.join(meta['obj_file'])
    if not objpath.exists():objpath=next(f.parent.glob('*.obj'))
    m=meshfile(objpath)
    ref=table[:,:3].astype(int);influence=table[:,3:6]
    scale=[]
    for i,k in enumerate('xyz'):
        vals=meta.get(k+'_scale')
        if vals:
            v1,v2,size=vals
            scale.append(abs((vs[int(v1),i]-vs[int(v2),i])/float(size)))
        else:scale.append(1.)
    off=table[:,6:9]*scale
    x=(vs[ref]*influence[:,:,None]).sum(1)+off
    w=(baseweights(dex)[1][ref]*influence[:,:,None]).sum(1)
    assert len(x)==len(m[0]),(name,len(x),len(m[0]))
    return x,m[1],m[2],w,mask
def surface(name):
    if name in ('male','female'):f=next((BASE/'system'/'skins'/('young_asian_'+name)).glob('*.mhmat'))
    elif name in ('high-poly','low-poly'):f=BASE/'system'/'eyes'/'materials'/'brown.mhmat'
    else:
        f,meta,_,_=definition(name)
        path=f.parent/' '.join(meta.get('material',[name+'.mhmat']))
        f=path if path.exists() else next(iter(f.parent.glob('*.mhmat')),None)
    if f is None:return {}
    values={}
    for ln in f.read_text('utf8',errors='ignore').splitlines():
        parts=ln.split()
        if len(parts)<2 or parts[0].startswith('#'):continue
        key,val=parts[0],' '.join(parts[1:])
        if key in ['diffuseTexture','normalmapTexture','aomapTexture','bumpmapTexture','specularmapTexture']:
            p=(f.parent/val).resolve()
            if p.is_file():values[key]=p
        elif key=='diffuseColor':values[key]=list(map(float,parts[1:4]))
    return values
def restrict(data,keep,all_=False):
    vertices,faces,uv,w,*_=data
    nf=[];at=0;ix=[]
    for f in faces:
        if (all if all_ else any)(keep[i] for i in f):
            nf.append(f)
            ix.extend(range(at,at+len(f)))
        at+=len(f)
    ids=np.unique([v for f in nf for v in f]);mp=np.full(len(vertices),-1,dtype=int)
    mp[ids]=np.arange(len(ids));mp=mp.tolist()
    return vertices[ids],[tuple(mp[j] for j in f) for f in nf],uv[ix],w[ids]
def prepare(sex,suit,shoe,hair,brow,lash,stature=1.70,bias=(.085,.026,.147),dex=False):
    vs=fit(sex,bias);labels,bw=baseweights(dex)
    x0,fc,uv,*_=meshfile(BASE/'base.obj','body')
    keep=np.ones(len(vs),bool)
    clothes={}
    for name in [*suit,shoe,hair,'high-poly',brow,lash,'teeth_base']:
        if not name:continue
        x,faces,tex,weights,delete=garment(name,vs,dex)
        keep[delete]=False
        if name in [hair,brow,lash,'high-poly','teeth_base']:
            weights=np.zeros_like(weights);weights[:,labels.index('head')]=1
        if name==shoe:
            # Solid sneaker soles, with a soft cuff above the ankle.
            for s in ['.L','.R']:
                q=weights[:,labels.index('shin'+s)]
                coef=np.minimum(1,np.maximum(.0,(x[:,1]-vs[:,1].min()-.76)/.74))
                d0=weights[:,labels.index('foot'+s)];d0[:]=d0+q*(1-coef);q[:]=q*coef
        weights=np.maximum(weights,0)
        sm=weights.sum(1)
        if np.any(sm<.3):
            weights[sm<.3,labels.index('pelvis')]=1.
        weights/=np.maximum(weights.sum(1,keepdims=True),.001)
        clothes[name]=(x,faces,tex,weights)
    # Inner mesh of the garment remains invisible even through large bends.
    # The masks are authored alongside the clothing by the system asset creators.
    clothes[sex]=restrict((vs,fc,uv,bw),keep)
    foot=clothes[shoe][0][:,1].min()
    scale=stature/(vs[:13380,1].max()-foot)
    def convert(x):return reshape(x-[0,foot,0])*scale
    joints={k:convert(l) for k,l in landmarks(vs).items()}
    clothes={k:(convert(x),f,tex,w) for k,(x,f,tex,w) in clothes.items()}
    return joints,clothes,labels
