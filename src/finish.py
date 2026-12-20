"""Offline finishing pipeline. No synthetic inbetween frames or resolution upscaling.
Each edit unit is a self-contained native 24 fps H.264 segment with a closed GOP.
Use 'python film.py --help' for individual shots, the film and clean review stills.
"""
from timeline import *
from pathlib import Path
from PIL import ImageFont, ImageDraw, Image
import cv2,sys,argparse,subprocess,os,time,threading,queue,functools
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe()
cv2.setNumThreads(2)
OUT=ROOT/'build'/'exports';OUT.mkdir(exist_ok=True,parents=True)
def smooth(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)
def cmd(args,**opts):
    return subprocess.run([FF,'-v','error','-hide_banner','-nostdin','-y']+list(map(str,args)),check=True,**opts)
def camera_space(width):return (width,{3840:1608,1920:804,1440:602,1280:536,1080:452,960:402,768:322}.get(width,round(width/4.78)*2))
def scale(width):return '1080' if width==1920 else '4K' if width==3840 else str(width)
def read_frame(filename):
    if not Path(filename).is_file():raise FileNotFoundError(filename)
    data=cv2.imdecode(np.fromfile(str(filename),dtype=np.uint8),cv2.IMREAD_UNCHANGED)
    if data is None:raise IOError(filename)
    return data
def path_for(shot,width,f):
    return ROOT/'build'/'frames'/scale(width)/shot.id/('%04d.png'%f)
def load(shot,width,f):
    file=path_for(shot,width,f)
    data=read_frame(file)
    shape=camera_space(width)
    if data.shape[:2]!=shape[::-1]:raise RuntimeError(f'{file} is {data.shape}, expected {shape[::-1]}')
    if data.dtype==np.uint16:return data[:,:,:3].astype(np.float32)*(255./65535.)
    return data[:,:,:3]
@functools.lru_cache(maxsize=2)
def step_grade(width):
    a,b=(cv2.resize(load(shot(18),width,i).astype(np.float32),(256,107),interpolation=cv2.INTER_AREA) for i in [225,226])
    d=cv2.GaussianBlur(a-b,(0,0),sigmaX=8.5,sigmaY=3.75)
    return .782*np.clip(cv2.resize(d,camera_space(width),interpolation=cv2.INTER_CUBIC),-36.,36.)
@functools.lru_cache(maxsize=4)
def corners(width):
    w,h=camera_space(width)
    x=(np.arange(w,dtype='float32')-w*.5)/(w*.5)
    y=(np.arange(h,dtype='float32')-h*.5)/(h*.5)
    return (1.-.047*(x[None,:]**2+.415*y[:,None]**2)**1.546).astype(np.float32)
@functools.lru_cache(maxsize=32)
def lut(tag):
    # Direct AgX output is our display-referred negative. Gentle shoulder and a blue toe.
    x=[0,12,27,47,91,129,162,197,227,246,255]
    r=[3,12.2,26.8,46.68,92.64,132.86,166.74,201.11,230.72,247.44,254]
    g=[5,14.1,29.4,49.21,94.2,133.73,166.36,200.48,229.79,246.1,252.83]
    b=[7.1,16.5,31.5,51.11,95.77,133.94,164.83,198.38,227.32,243.97,251.]
    strength={'06:00':(.93,.42,-1.29),'17:00':(-2.57,.0,2.13),'18:30':(-1.23,.12,2.1),'19:30':(2.15,.65,.0)}.get(tag,(0,0,0))
    values=np.arange(256)
    return np.stack([np.interp(values,x,curve)+adjust*np.sin(np.pi*values/255) for curve,adjust in zip([b,g,r],strength)],axis=1).reshape(256,1,3).astype(np.float32)
def reader_fill(bgr,f,width):
    """Reduce just the orange return from the tabletop under the reader's chin.
    The tracking points follow the photographed rack-focus and the breathing action.
    Apply a constant colour correction from frame 1 to avoid a visible switch."""
    t=(1,10,20,30,40,50,60,70,80,84)
    x=np.interp(f,t,(1284.5,1276.8,1261.1,1240.4,1217.1,1193.8,1173.3,1156.8,1146.5,1144.2))
    y=np.interp(f,t,(447.7,450.5,457.5,465.5,474.6,484.1,491.2,496.8,500.6,500.9))
    k=width/1920.
    l,r,b,e=[int(round(z*k))for z in (x-49,x+49,y-64,y+64)]
    chip=bgr[b:e,l:r]
    xx=(np.arange(l,r,dtype='f')+.5)/k-x
    yy=(np.arange(b,e,dtype='f')+.5)/k-y
    oval=np.square((xx[None,:]+yy[:,None]*.082)/38.)+np.square(yy[:,None]/54.)
    mask=smooth((1.1-oval)*1.85)
    B,G,R=cv2.split(chip)
    mask*=smooth((R-99.)/65.)*smooth((G-56.)/43.)*smooth((R-B-28.)/54.)
    mask=cv2.GaussianBlur(mask.astype('f'),(0,0),max(.52,1.74*k))[:,:,None]
    gray=(B*.0722+G*.7152+R*.2126)[:,:,None]
    chip[:]+=(gray-chip)*(.174*mask)
    chip[:]*=1.-(1.-2.**(-.74/2.2))*mask
def grade(picture,shotdata,f,width,seed=0):
    img=picture
    if shotdata.number==18 and 226<=f<=237:
        # Limit the match to local illumination. Never blend two images of the petal.
        img=np.clip(img+step_grade(width)*np.float32(1-smooth((f-226)/11.)),0,255)
    table=lut(shotdata.hour)
    if img.dtype==np.uint8:rgb=cv2.LUT(img,table)
    else:
        frac=(img%1.).astype(np.float32)
        floor=img.astype(np.uint8)
        rgb=cv2.LUT(floor,table)*(1.-frac)+cv2.LUT(np.minimum(floor,254)+1,table)*frac
    w,h=width,rgb.shape[0]
    if shotdata.number==45:reader_fill(rgb,f,width)
    if shotdata.number==48:
        # Summer rain. Pick out the dark umbrella and lower steps without
        # lifting the opening or the corners of this stationary composition.
        yy=(np.arange(h,dtype='f')[:,None]+.5)/h
        xx=(np.arange(w,dtype='f')[None,:]+.5)/w
        pool=np.exp(-((yy-.811)/.374)**2-((xx-.494)/.174)**2)
        dark=np.clip((211.-cv2.cvtColor(rgb,cv2.COLOR_BGR2GRAY))/108.,0.,1.)
        rgb*=(1.+np.float32(2**(.325/2.2)-1)*pool*dark)[:,:,None]
    if shotdata.number==44:
        # Compress the bright reflection without darkening the jeans.
        peak=np.maximum(np.max(rgb,axis=2)-208.,0.)
        rgb*=(1.-np.float32(.034)*(peak/48.)**2)[:,:,None]
    # A trace of lens diffusion. HDR values here have already passed the display transform.
    small=cv2.resize(rgb,(480,201),interpolation=cv2.INTER_AREA)
    light=cv2.cvtColor(small,cv2.COLOR_BGR2GRAY)
    key=np.maximum(light-166,0)
    halo=cv2.GaussianBlur(key,(21,21),4.55)*.074+cv2.GaussianBlur(key,(7,7),1.31)*.049
    low=cv2.resize(halo,(w,h),interpolation=cv2.INTER_LINEAR)
    diff=cv2.cvtColor(rgb,cv2.COLOR_BGR2GRAY)
    rgb*=.98
    rgb+=(diff*.02)[:,:,None]
    rgb*=corners(width)[:,:,None]
    rng=np.random.default_rng(seed+177398+shotdata.start+f)
    grain=rng.standard_normal((h,w),dtype=np.float32)
    # A small acutance boost on the denoised luma, no hard RGB sharpening.
    fine=diff-cv2.GaussianBlur(diff,(5,5) if width<=1920 else (7,7),.647 if width<=1920 else .983)
    fine*=.075 if width<=1920 else .111
    fine+=grain*(.497+.559*np.minimum(1,np.maximum(0,1-abs(diff-126.)/110.)))
    fine+=low*(1.-diff/276.)
    rgb+=fine[:,:,None]
    return np.clip(rgb+.5,0,255).astype(np.uint8)
def chinese(font,size):
    name=ROOT/'assets'/'fonts'/font/(font+'-Regular.ttf')
    return ImageFont.truetype(str(name),max(8,int(size)))
@functools.lru_cache(maxsize=5)
def inscription(width,closing=False):
    w,h=camera_space(width);unit=w/1920
    if closing:
        font=chinese('MaShanZheng',32*unit*2.)
        im=Image.new('L',(w*2,h*2))
        draw=ImageDraw.Draw(im)
        pitch=35*unit*2
        for i,char in enumerate(WORDS):
            draw.text((w+pitch*(i-(len(WORDS)-1)/2),h*1.014),char,fill=255,anchor='mm',font=font)
        a=np.asarray(im.resize((w,h),Image.Resampling.LANCZOS),dtype=np.float32)
        return (a[...,None]*np.float32([.838,.88,.925])).astype(np.uint8)
    # XL size and hand-tuned spacing from the original OFL Zhi Mang Xing outlines.
    im=Image.new('L',(round(877*unit*2),round(332*unit*2)))
    draw=ImageDraw.Draw(im)
    for i,(char,dx,dy,size) in enumerate(zip('又到珞珈春',[147,278,423,568,711],[171,163,161,163,151],[161,171,158,159,190])):
        draw.text((dx*unit*2,dy*unit*2),char,fill=255,anchor='mm',font=chinese('ZhiMangXing',size*unit*2.))
    a=np.asarray(im.resize((im.width//2,im.height//2),Image.Resampling.LANCZOS),dtype=np.float32)/255.
    rng=np.random.default_rng(889)
    noise=rng.standard_normal(a.shape,dtype=np.float32)
    a=np.clip(a*(.957+noise*.043),0,1)
    y,x=np.indices(a.shape,dtype=np.float32)
    grain=cv2.GaussianBlur(noise,(0,0),1.671*unit)
    t=(x/unit-68)*.0541+(y/unit-128)*.026+grain*5
    return a,t
def head(img,frame,width):
    if frame<=6 or frame>115:return img
    glyph,t=inscription(width)
    alpha=glyph*smooth((frame-9.-t)/21.24)*smooth((115.-frame)/20.)
    h,w=glyph.shape
    x=(width-w)//2;y=int(img.shape[0]*.5-h*.5)
    dst=img[y:y+h,x:x+w]
    shadow=cv2.GaussianBlur(alpha,(0,0),5.43*width/1920.)
    colour=np.float32([226,240,250])
    dst[:]=dst*(1-.421*shadow[:,:,None])*(1-alpha[:,:,None])+alpha[:,:,None]*colour
    return img
def make_frame(c,width,f):
    if c.unit=='end':return inscription(width,True)
    im=grade(load(c,width,f),c,f,width)
    if c.number==1 and f<12:im=cv2.convertScaleAbs(im,alpha=smooth((f+.7)/12))
    if c.number==2:im=head(im,f,width)
    if c.number==52 and f>c.frames-33:im=cv2.convertScaleAbs(im,alpha=smooth((c.frames-f)/33.))
    return im
def segment(c,width):return ROOT/'build'/'cut'/scale(width)/(c.id+'.mp4')
def exact(file,frames,width):
    import av
    try:
        with av.open(str(file)) as data:
            s=data.streams.video[0]
            return s.width==width and s.height==round(width*9/16) and s.frames==frames and s.average_rate==24 and abs(float(s.duration*s.time_base)-frames/24)<.001
    except Exception:return False
def encode(c,width,quality=15,replace=False,jobs=2):
    file=segment(c,width)
    file.parent.mkdir(parents=True,exist_ok=True)
    if not replace and file.exists() and exact(file,c.frames,width):
        timestamp=file.stat().st_mtime_ns
        # A changed negative must invalidate the old H.264 segment.
        if c.unit=='end' or not any(p.is_file() and p.stat().st_mtime_ns>timestamp
             for p in (path_for(c,width,i) for i in range(1,c.frames+1))):return file
    temp=file.with_name('.building-'+file.name)
    w,h=camera_space(width);container=round(w*9/16)
    vf=f'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,pad={w}:{container}:0:{(container-h)//2}:black,setsar=1'
    argv=[FF,'-hide_banner','-nostdin','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','24','-i','-','-an','-vf',vf,'-vcodec','libx264','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-profile:v','high','-level:v','5.1' if width>1920 else '4.1','-crf',str(quality),'-preset','medium','-tune','film','-threads','10','-g','96','-x264-params','open-gop=0:aq-mode=3:aq-strength=0.78','-movflags','+faststart','-video_track_timescale','24000',str(temp)]
    start=time.time()
    ff=subprocess.Popen(argv,stdin=subprocess.PIPE)
    try:
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            todo={};ahead=jobs+1
            for i in range(1,c.frames+1):
                for j in range(i,min(i+ahead,c.frames+1)):
                    if j not in todo:todo[j]=pool.submit(make_frame,c,width,j)
                img=todo.pop(i).result()
                ff.stdin.write(memoryview(np.ascontiguousarray(img)))
                if i%36==1: print('ENCODE',width,c.id,i,c.frames,round(time.time()-start,2),flush=True)
    finally:
        ff.stdin.close()
        rc=ff.wait()
    if rc or not exact(temp,c.frames,width):raise IOError(f'Invalid segment {file} / code {rc}')
    os.replace(temp,file);print('READY',file,round(time.time()-start,2),flush=True)
    return file
def metadata(audio=None,cast=False):
    lines=(ROOT/'reference'/'geography'/'NOTICE.txt').read_text('utf-8-sig').splitlines()
    result=' · '.join([lines[2],lines[3],next(x for x in lines if x.startswith('produced using'))])
    if cast:
        result += (' · Alina Ip, realistic Asian woman (Animated) by Jungle Jim, CC BY 4.0, adapted head and hair'
                   ' · Infinite by Lee Perry-Smith, CC BY 3.0, remapped skin textures'
                   ' · https://github.com/cmol95/WHU-Luojia-Spring/blob/sources-v2/CREDITS.md')
    return result
def mux(cuts,width,dest,audio=None,export=True,library=None,cast=False):
    work=segment(cuts[0],width).parent
    work.mkdir(exist_ok=True,parents=True)
    paths=[(Path(library)/(c.id+'.mp4') if library else segment(c,width)) for c in cuts]
    duration=sum(q.frames for q in cuts)/24
    for c,file in zip(cuts,paths):
        if not exact(file,c.frames,width):raise RuntimeError(f'请先合成 {c.id}')
    target=Path(dest)
    target.parent.mkdir(exist_ok=True,parents=True)
    temp=target.with_name('.mux-'+target.name)
    if len(paths)>1:
        manifest=work/('concat-'+str(os.getpid())+'.txt')
        manifest.write_text('ffconcat version 1.0\n'+''.join("file '"+Path(os.path.relpath(p,work)).as_posix()+"'\n" for p in paths),encoding='utf8')
        sequence=['-f','concat','-safe','0','-i',str(manifest)]
    else:sequence=['-i',str(paths[0])]
    if audio:
        sequence.extend(['-i',str(audio),'-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','320k','-ar','48000'])
    else:sequence.append('-an')
    sequence.extend(['-c:v','copy',*['-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-movflags','+faststart+write_colr'],'-video_track_timescale','24000','-metadata','title=又到珞珈春'+(' · '+cuts[0].label if len(cuts)==1 else ''),'-metadata','comment='+metadata(audio,cast),'-t',f'{duration:.6f}',str(temp)])
    try:cmd(sequence)
    finally:
        if len(paths)>1:manifest.unlink(missing_ok=True)
    if not exact(temp,round(duration*24),width):raise RuntimeError(f'Frame count or duration mismatch {temp}')
    os.replace(temp,target)
    if export:(target.parent/'地形与地图署名.txt').write_bytes((ROOT/'reference'/'geography'/'NOTICE.txt').read_bytes())
    print('DELIVER',target,duration,'s',flush=True)
    return target
