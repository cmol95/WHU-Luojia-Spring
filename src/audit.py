"""Read every selected Blender file in background and verify its real external references."""
import sys,json,bpy,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timeline import SHOTS, ROOT
import hashlib

index=json.loads((ROOT/'recipes/index.json').read_text('utf8'))
targets={c.file.relative_to(ROOT).as_posix():c for c in SHOTS}
master='shots/珞珈山_校园总图.blend'
rebuilt=os.environ.get('LJ_LINK_REBUILT')=='1'
expected={4:1,7:2,36:3,37:3,40:2,43:1,52:1}
def require(ok,*reason):
    if not ok:
        raise ValueError(' / '.join(map(str,reason)))

def inspect(name):
    path=ROOT/name
    if rebuilt:
        path=path.with_suffix('.rebuilt.blend')
    require(path.is_file(),'找不到文件',path.name)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    links=set()
    external=set()
    def check(asset,ref):
        require(ref.startswith('//'),name,'应使用相对路径',asset.name)
        p=Path(bpy.path.abspath(ref,library=asset.library)).resolve()
        require(p.is_relative_to(ROOT) and p.is_file(),name,'外链缺失',asset.name)
        k=p.relative_to(ROOT).as_posix()
        if rebuilt and k.endswith('.rebuilt.blend'):
            k=k.removesuffix('.rebuilt.blend')+'.blend'
        require(k in index['files'],name,'未登记的外链',k)
        external.add(k)
        return k
    require(not any(len(t) for t in (bpy.data.sounds,bpy.data.movieclips,bpy.data.cache_files,bpy.data.texts)),name,'非预期附加资源')
    require(all(not x.sequence_editor or not len(x.sequence_editor.strips) for x in bpy.data.scenes),name,'非预期剪辑条')
    for lib in bpy.data.libraries:
        links.add(check(lib,lib.filepath))
    for f in bpy.data.fonts:
        require(not f.filepath or f.filepath=='<builtin>' or not f.users,name,'有字体依赖')
    animated=set()
    for im in bpy.data.images:
        require(not im.packed_file and not im.packed_files,name,'不应有封装图片',im.name)
        if not im.filepath:
            require(im.source not in ('FILE','SEQUENCE'),name,im.name,'贴图路径为空')
            continue
        check(im,im.filepath)
        if im.source=='SEQUENCE':
            users=[node.image_user for mat in bpy.data.materials if mat.node_tree
                   for node in mat.node_tree.nodes if getattr(node,'image',None)==im]
            require(bool(users),name,'没有序列使用者')
            for u in users:
                require(u.frame_start==1 and u.frame_duration==60 and not u.frame_offset,name,'帧号与片长不符')
                old=u.frame_current
                for i in range(1,61):
                    u.frame_current=i
                    ref=im.filepath_from_user(image_user=u)
                    animated.add(check(im,bpy.path.relpath(ref) if Path(ref).is_absolute() else ref))
                u.frame_current=old
    if name in targets:
        c=targets[name]
        require(not links,name,'镜头依赖其他库')
        require(s.frame_start==1 and s.frame_end==c.frames and s.render.fps==24 and s.render.fps_base==1,name,'时长')
        require(s.unit_settings.system=='METRIC' and abs(s.unit_settings.scale_length-1)<1e-6,name,'尺度')
        require(s.render.engine=='CYCLES',name,'渲染器')
        require(len(animated)==(60 if c.number==13 else 0),name,'动画贴图')
        require(external|{name}==set(index['groups'][c.id]),name,'镜头依赖表不符',external.symmetric_difference(index['groups'][c.id]))
        for f in sorted({1,1+c.frames//2,c.frames}):
            s.frame_set(f)
            require(s.camera and s.camera.type=='CAMERA',name,'摄影机',f)
        plates=[o for o in bpy.data.objects if o.get('校徽中心') is not None]
        signs=[o for o in bpy.data.objects if o.get('字样')=='武汉大学']
        require(len(plates)==int(c.number in (4,43,52)) and len(signs)==expected.get(c.number,0),name,'标识位置')
        for ob in plates:
            tex=[n.image for m in ob.data.materials if m and m.node_tree for n in m.node_tree.nodes
                 if n.type=='TEX_IMAGE' and n.image and n.outputs[0].is_linked]
            require(len(tex)==1 and check(tex[0],tex[0].filepath)=='local/WHU-1893.png',name,'圆徽输入')
            require(tex[0].colorspace_settings.name=='sRGB' and tex[0].size[0]==tex[0].size[1]>0,name,'校徽纹理')
            mesh=ob.data
            d=ob['直径'];center=ob['校徽中心']
            uv=mesh.uv_layers.active.uv
            delta=max(abs(uv[i].vector[k]-.5-(mesh.vertices[l.vertex_index].co[axis]-center[axis])/d)
                      for i,l in enumerate(mesh.loops) for k,axis in enumerate((0,2)))
            require(delta<.0001 and not ob.hide_render and abs(d-.57074)<.0001,name,'圆徽映射')
    if name==master:
        require(len(links)==14 and s.frame_end==8 and len(s.timeline_markers)==8,name,'总图分区与视角')
        require(not any(x.is_missing for seq in (bpy.data.collections,bpy.data.meshes,bpy.data.objects,bpy.data.images) for x in seq),name,'总图丢失组件')
        require(external<=set(index['groups']['master']),name,'总图外链')
        cameras=set()
        for f in range(1,9):
            s.frame_set(f)
            require(s.camera is not None,name,'视点缺失',f)
            cameras.add(s.camera.name)
        require(len(cameras)==8,name,'视点重复')
    return dict(file=name,objects=len(bpy.data.objects),meshes=len(bpy.data.meshes),vertices=sum(len(m.vertices)for m in bpy.data.meshes),
                links=len(links),external=len(external),frames=s.frame_end,sequence=len(animated),cameras=len(bpy.data.cameras))

if __name__=='__main__':
    selection=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    names=(sorted(set(selection)) if selection else sorted(n for n in index['files'] if n.endswith('.blend')))
    if rebuilt and not selection:
        names=[*sorted(targets),master]
    results=[]
    for n in names:
        require(n in index['files'] and n.endswith('.blend'),n,'不在版本清单')
        print('OPEN',n,flush=True)
        results.append(inspect(n))
        print('PASS',n,results[-1]['external'],flush=True)
    out=ROOT/'build'/'reports'
    out.mkdir(exist_ok=True,parents=True)
    (out/(('rebuilt-' if rebuilt else '')+('scenes' if not selection else 'selection'))).with_suffix('.json').write_text(json.dumps(results,ensure_ascii=False,indent=1),'utf8')
    print('通过 Blender 检查',len(results),'个文件',flush=True)
