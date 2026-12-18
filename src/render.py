"""Blender entry point. Idempotent, supports single frames, ranges, active areas and continuation.
blender -b --factory-startup --disable-autoexec shots/S18.blend --python-exit-code 17 -P src/render.py -- --width 1920 --samples 28
"""
import argparse,os,sys,json,struct,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geo import *
import cine
def selection(spec,first,last):
    if spec in ('all','',None):return list(range(first,last+1))
    result=[]
    for part in spec.split(','):
        if ':' in part:
            a,b,*s=part.split(':')
            result.extend(range(int(a or first),int(b or last)+1,int(s[0]) if s else 1))
        else:result.append(int(part))
    return sorted(set(i for i in result if first<=i<=last))
def complete(path,w,h):
    if not path.exists() or path.stat().st_size<256:return False
    try:
        with path.open('rb') as fh:
            header=fh.read(24);fh.seek(-8,2);last=fh.read(4)
        return header[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',header[16:24])==(w,h) and last==b'IEND'
    except (OSError,ValueError):return False
def run(argv):
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=1920);p.add_argument('--samples',type=int,default=26)
    p.add_argument('--frames',default='all');p.add_argument('--folder');p.add_argument('--depth',default='8',choices=['8','16'])
    p.add_argument('--replace',action='store_true');p.add_argument('--no-motion',action='store_true')
    p.add_argument('--threshold',type=float);p.add_argument('--burst',action='store_true')
    p.add_argument('--cpu',action='store_true',help='CPU Cycles and CPU denoiser, for concurrent test renders')
    args=p.parse_args(argv)
    s=bpy.context.scene
    if args.cpu:
        s.cycles.device='CPU'
        s.cycles.denoiser='OPENIMAGEDENOISE'
        s.cycles.denoising_use_gpu=False
        print('DEVICE: CPU',flush=True)
    else:use_device()
    shot=Path(bpy.data.filepath).stem.split('.')[0]
    if shot.split('_',1)[0] in ('S38','S39','S40','S41','S42'):
        import canopy_pack
        canopy_pack.share_static()
    folder=ROOT/(args.folder or 'build/frames/'+({1920:'1080',3840:'4K'}.get(args.width,str(args.width)))+'/'+shot)
    folder.mkdir(exist_ok=True,parents=True)
    cine.set_quality(args.width,args.samples,not args.no_motion)
    if args.threshold is not None:s.cycles.adaptive_threshold=args.threshold
    s.render.image_settings.color_depth=args.depth
    s.render.image_settings.compression=6 if args.depth=='8' else 3
    s.render.use_persistent_data=True
    s.render.use_file_extension=True
    w=s.render.resolution_x;h=s.render.resolution_y
    seq=selection(args.frames,s.frame_start,s.frame_end)
    log=folder/'times.jsonl'
    print('ORDER',shot,len(seq),w,h,args.samples,args.depth,flush=True)
    if not seq:raise RuntimeError('Frame selection outside shot')
    for i,f in enumerate(seq):
        target=folder/f'{f:04d}.png'
        if not args.replace and complete(target,w,h):continue
        s.frame_set(f)
        if not s.camera:raise ValueError(f'Missing camera at frame {f}')
        path=folder/f'.inprogress-{os.getpid()}-{f:04d}.png'
        s.render.filepath=str(path.absolute())
        t=time.time()
        bpy.ops.render.render(write_still=True)
        if not complete(path,w,h):raise IOError(f'Incomplete Cycles output {path}')
        os.replace(path,target)
        entry=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),shot=shot,frame=f,seconds=round(time.time()-t,3),camera=s.camera.name,width=w,height=h,samples=s.cycles.samples,threshold=s.cycles.adaptive_threshold,depth=args.depth,blur=s.render.use_motion_blur)
        print(f"OK {shot} {f:04d} {w} {args.samples} {entry['seconds']}s {s.camera.name}",flush=True)
        with log.open('a',encoding='utf8') as stream:stream.write(json.dumps(entry,ensure_ascii=False)+'\n')
    print('FINISHED',shot,len(seq),flush=True)
if __name__=='__main__':run(sys.argv[sys.argv.index('--')+1:])
