"""《又到珞珈春》· restore, rebuild, render, finish, and check the film locally."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys

import fetch

ROOT = fetch.ROOT
SRC = ROOT / 'src'
sys.path.insert(0, str(SRC))
import timeline
import quality
import film_cast


def run(cmd, env):
    subprocess.run(list(map(str,cmd)), env=env, cwd=ROOT, check=True)


def blender(args, script, options, file=None, extra=None):
    name = args.blender or os.environ.get('BLENDER_EXE') or shutil.which('blender')
    if not name:
        raise RuntimeError('请安装 Blender 5.2 并设置 BLENDER_EXE，或用 --blender 指定程序')
    if Path(name).is_file():
        name = str(Path(name).resolve())
    env = dict(os.environ, PYTHONUTF8='1', PYTHONUNBUFFERED='1', BLENDER_EXE=name,
               LJ_GENERATED='1', LJ_CPU=str(int(args.cpu)), LJ_LINK_REBUILT=str(int(args.rebuilt)))
    if args.mcp and script == 'build.py':
        run([sys.executable,'-u',SRC/'launch.py',*options],env)
        return
    cmd = [name, '-b', '--factory-startup', '--disable-autoexec']
    if script=='assembly.py' and not file:
        cmd += ['--app-template','Video_Editing']
    if args.threads:
        cmd += ['-t',args.threads]
    if file:
        cmd.append(file)
    cmd += ['--python-exit-code',17,'-P',SRC/script,'--',*options]
    run(cmd,env)


def ensure(a, groups):
    fetch.restore(groups, source=a.source, offline=a.offline, edits=True, classic=a.classic)


def assign(a, c):
    return not a.classic and c.number in film_cast.ALL


def cast(a, items):
    # Load a fresh Blender process per shot. Saving never touches the source.
    selected = [c for c in items if assign(a, c)]
    if not selected:
        raise ValueError('这些镜头没有替换人物，请直接打开基础场景')
    ensure(a, ['build'] if a.rebuilt else [c.id for c in selected])
    for c in selected:
        file = c.file.with_suffix('.rebuilt.blend') if a.rebuilt else c.file
        dest = c.file.with_suffix('.cast.blend')
        if not file.is_file():
            raise FileNotFoundError(f'请先重建 {c.id}')
        if dest.exists() and not a.replace:
            raise FileExistsError(f'{dest.name} 已存在，请先另存修改。需要重做可加 --replace')
    for c in selected:
        file = c.file.with_suffix('.rebuilt.blend') if a.rebuilt else c.file
        dest = c.file.with_suffix('.cast.blend')
        opts = [c.id, 'save'] + (['--replace'] if a.replace else [])
        blender(a, 'cast/prepare.py', opts, file)
        blender(a, 'cast/prepare.py', [c.id, 'verify'], dest)
        print('已装配并复开',dest.name,flush=True)


def rebuild(a, items):
    groups = ['build']
    if a.master and not a.rebuilt:
        groups.append('master')
    ensure(a, groups)
    if a.master:
        items = [None]
    for c in items:
        key = c.id if c else '珞珈山_校园总图'
        dest = ROOT/'shots'/(key+'.rebuilt.blend')
        if dest.exists() and not a.replace:
            raise FileExistsError(f'{dest.name} 已存在，另存你的修改后加 --replace 可重建此副本')
        if dest.is_symlink():
            raise RuntimeError('请使用普通的输出文件')
        before = dest.stat().st_mtime_ns if dest.exists() else None
        blender(a, 'build.py', ['build',c.id] if c else ['campus_master'])
        if not dest.is_file() or dest.stat().st_mtime_ns == before:
            raise RuntimeError('生成器没有更新目标文件 '+key)
        print('完成场景',dest,flush=True)


def signature(c, file, width, samples, threshold, depth, rebuilt, people=False, prepared=False):
    stamp = lambda p: [p.stat().st_size, p.stat().st_mtime_ns]
    linked = fetch.select([c.id], classic=not people)
    versions = {name:stamp(ROOT/name) for name in linked if not name.endswith('.blend')}
    spec = dict(scene=fetch.digest(file),width=width,samples=samples,threshold=threshold,
                depth=depth,manual=rebuilt,links=versions,code=fetch.digest(SRC/'render.py'))
    if people:
        code = sorted((SRC/'cast').glob('*.py')) + [SRC/'film_cast.py']
        spec['cast'] = [fetch.digest(p) for p in code]
        spec['prepared'] = prepared
        if not prepared:
            spec['face'] = fetch.digest(ROOT/'assets/cast/face.blend')
    return hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()


def validate_frames(selection, items):
    """Reject malformed, empty or out-of-range requests before downloading or opening Blender."""
    if selection=='all':
        return
    end = min(c.frames for c in items)
    for token in selection.split(','):
        if not re.fullmatch(r'(?:\d{1,5}|\d{0,5}:\d{0,5}(?::\d{1,5})?)',token):
            raise ValueError('帧号示例 1,5,20:24 或 1:36:3')
        fields = token.split(':')
        first = int(fields[0] or '1')
        last = first if len(fields)==1 else int(fields[1] or end)
        stride = int(fields[2]) if len(fields)==3 else 1
        if not (1<=first<=last<=end and stride>0):
            raise ValueError(f'请选 1 至 {end} 范围内的帧，步长须为正数')


def render(a, items):
    validate_frames(a.frames,items)
    ensure(a, ['build'] if a.rebuilt else [c.id for c in items])
    for c in items:
        file = c.file.with_suffix('.rebuilt.blend') if a.rebuilt else c.file
        if not file.is_file():
            raise FileNotFoundError(f'请先重建 {c.id}')
        people = assign(a, c)
        if people and a.prepared:
            file = c.file.with_suffix('.cast.blend')
            if not file.is_file():
                raise FileNotFoundError(f'请先运行 python film.py cast --shot {c.id}')
        limit = a.samples or quality.budget(c,a.width)
        review = quality.REVIEW.get(c.number) if a.width in (1920,3840) else None
        if people and a.width in (1920,3840):
            review = film_cast.unpack(c.number)[2:]
        if review and a.samples is None:
            limit = review[0]
        depth = '16' if review or a.width == 3840 else '8'
        threshold = review[1] if review else None
        selected = str(1+c.frames//2) if a.sample else a.frames
        sig = signature(c,file,a.width,limit,threshold,depth,a.rebuilt,people,a.prepared)
        # Tests and frames with custom sample counts never poison the final negative.
        folder = ROOT/'build'/('samples' if a.sample else 'frames')/bucket(a)/c.id
        folder.mkdir(exist_ok=True,parents=True)
        log = folder/'settings.json'
        saved = json.loads(log.read_text('utf8')) if log.is_file() else {}
        if saved.get('signature') != sig and any(folder.glob('????.png')):
            if not a.replace and not a.sample:
                raise RuntimeError('现有底片来自其他参数或模型。请另存后用 --replace 重新渲染 '+c.id)
            if selected != 'all' and not a.sample:
                raise RuntimeError('参数或素材已变，请用 --replace 重算整镜，避免混用底片')
        if a.replace and selected=='all' and not a.sample:
            # Invalidating the entire directory first allows an interrupted replacement to resume.
            import time
            if any(folder.glob('????.png')):
                saved_at = ROOT/'build'/'previous'/str(time.time_ns())/c.id
                saved_at.parent.mkdir(parents=True,exist_ok=True)
                folder.rename(saved_at)
                folder.mkdir(parents=True)
        options = ['--width',a.width,'--samples',limit,'--frames',selected,'--depth',depth,
                   '--folder',folder.relative_to(ROOT).as_posix()]
        if threshold is not None:
            options.extend(['--threshold',threshold])
        if a.cpu:
            options.append('--cpu')
        if a.replace or a.sample:
            options.append('--replace')
        log.write_text(json.dumps(dict(signature=sig,scene=file.name,samples=limit,depth=depth),indent=2),'utf8')
        if people:
            mode = 'prepared' if a.prepared else 'render'
            blender(a, 'cast/prepare.py', [c.id,mode,*options], file)
        else:
            blender(a,'render.py',options,file)
        print('底片',folder.relative_to(ROOT),flush=True)


def bucket(a):
    scale = {1920:'1080',3840:'4K'}.get(a.width,str(a.width))
    if not a.classic:
        scale += '-prepared' if a.prepared else '-v2'
    return scale + (f'-s{a.samples}' if a.samples else '') + ('-rebuilt' if a.rebuilt else '')


def sound(a, items, full):
    if a.silent:
        return None
    ensure(a,['audio'])
    import local_audio
    return local_audio.mix(a,None if full else (items[0].start,items[-1].end))


def check_movie(path, count, width, audio):
    import av
    from fractions import Fraction
    with av.open(str(path)) as stream:
        vid = stream.streams.video[0]
        if (vid.average_rate!=24 or vid.frames!=count or vid.width!=width or
                vid.height!=round(width*9/16) or vid.time_base*vid.duration!=Fraction(count,24)):
            raise RuntimeError('画幅、帧长或时基不符')
        fmt = vid.codec_context
        if tuple(map(int, (fmt.colorspace, fmt.color_primaries, fmt.color_trc, fmt.color_range))) != (1,1,1,1):
            raise RuntimeError('视频色彩标志与 BT.709 不符')
        if bool(stream.streams.audio) != audio:
            raise RuntimeError('音轨状态与选项不一致')
        if audio:
            track = stream.streams.audio[0]
            if track.sample_rate!=48000 or track.channels!=2 or track.time_base*track.duration!=Fraction(count,24):
                raise RuntimeError('音轨不同步')
        number = 0
        for number,frame in enumerate(stream.decode(video=0),1):
            if frame.pts*frame.time_base!=Fraction(number-1,24):
                raise RuntimeError('画面时码有跳帧')
        if number!=count:
            raise RuntimeError('解码帧数不符')
    print('通过解码检查',path.name,count,'帧',flush=True)


def compose(a,items,full):
    if not full and any(c.end!=d.start for c,d in zip(items,items[1:])):
        raise ValueError('合成时镜号必须连续')
    ensure(a,['post'])
    import finish, places
    cuts = list(timeline.CUTS if full else items)
    name = 'Luojia-Spring' if full else items[0].id+('-'+items[-1].id if len(items)>1 else '')
    audio = sound(a,items,full)
    w = a.width
    folder = ROOT/'build'/'frames'/bucket(a)
    cache = ROOT/'build'/'cut'/bucket(a)
    out = ROOT/'build'/'exports'
    source = finish.make_frame
    finish.path_for = lambda c,width,f:folder/c.id/f'{f:04d}.png'
    frame_hash = {}
    for c in items:
        if not a.remux:
            missing = [f for f in range(1,c.frames+1) if not finish.path_for(c,w,f).is_file()]
            if missing:
                raise FileNotFoundError(f'{c.id} 缺少 {len(missing)} 帧，先运行 render 或 produce')
            frame_hash[c.id] = [finish.path_for(c,w,f).stat().st_mtime_ns for f in range(1,c.frames+1)]
    step = lambda img,c,f: places.place(img,c,f)
    styles = ('clean','places') if a.style=='both' else [a.style]
    fonts = [fetch.digest(ROOT/n) for n in fetch.index()['groups']['post']]
    for style in styles:
        library = cache/style
        library.mkdir(exist_ok=True,parents=True)
        finish.segment = lambda c,width:library/(c.id+'.mp4')
        records = library/'encode.json'
        saved = json.loads(records.read_text('utf8')) if records.is_file() else {}
        for c in cuts:
            path = finish.segment(c,w)
            marked = style=='places' and places.active(c)
            if a.remux:
                if not finish.exact(path,c.frames,w):
                    raise FileNotFoundError('本机没有对应的已调色镜头，先去掉 --remux 合成一次')
                continue
            meta = [frame_hash.get(c.id),c.slug,c.start,c.hour,c.frames,a.quality,fonts,fetch.digest(SRC/'finish.py')]
            if marked:
                meta.extend([fetch.digest(SRC/'places.py'), [repr(t) for t in places.LOCATIONS if t.start<c.end and t.end>c.start]])
            sig = hashlib.sha256(json.dumps(meta).encode()).hexdigest()
            if saved.get(c.id)==sig and not a.replace and finish.exact(path,c.frames,w):
                continue
            if style=='places' and 'clean' in styles and not marked:
                candidate = cache/'clean'/path.name
                shutil.copyfile(candidate,path.with_suffix('.copy'))
                os.replace(path.with_suffix('.copy'),path)
            else:
                finish.make_frame = (lambda q,u,f:step(source(q,u,f),q,f)) if marked else source
                finish.encode(c,w,a.quality,True,a.jobs)
            saved[c.id] = sig
            temp = records.with_suffix('.tmp')
            temp.write_text(json.dumps(saved,indent=2),'utf8')
            os.replace(temp,records)
        label = f'{name}_{style}_{bucket(a)}_{"silent" if audio is None else audio.stem}.mp4'
        dest = finish.mux(cuts,w,out/label,audio,library=library,cast=any(assign(a,c) for c in items))
        check_movie(dest,sum(c.frames for c in cuts),w,audio is not None)
    if full:
        places.srt(out/'Luojia-Spring.srt')


def edit(a, items, full):
    """Create a timestamp-free first edit. Each repeat gets a separate media folder."""
    if any(c.end!=d.start for c,d in zip(items,items[1:])):
        raise ValueError('剪辑时间线需要连续镜号')
    ensure(a,['post'])
    import finish, places
    cuts = list(timeline.CUTS if full else items)
    first = cuts[0].start
    count = cuts[-1].end-first
    cache = ROOT/'build'/'cut'/bucket(a)
    copies = {}
    lines = []
    for c in cuts:
        record = dict(id=c.id, name=c.slug, start=c.start-first+1, frames=c.frames,
                      channel=4 if c.unit=='end' else 3 if c.location=='内' else 2, tc=timeline.tc(c.start))
        styles = ['places'] if a.style=='places' else ['clean']
        if a.style=='both' and places.active(c):
            styles.append('places')
        for i,variant in enumerate(styles):
            p = cache/variant/(c.id+'.mp4')
            if not finish.exact(p,c.frames,a.width):
                raise RuntimeError(f'请先用相同参数合成 {variant}/{c.id}')
            dest = f'media/{variant}/{c.id}.mp4'
            copies[dest] = p
            record['title' if i else 'movie'] = dest
            if i:
                labels = [' · '.join(x for x in t.lines(max(c.start,t.start)) if x)
                          for t in places.LOCATIONS if c.start<t.end and c.end>t.start]
                record['caption'] = c.id+'  '+' / '.join(labels)
        lines.append(record)
    audio = sound(a,items,full)
    if audio:
        copies['media/mix.wav'] = audio
    parent = ROOT/'build'/'edit'
    parent.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(parent).free < sum(p.stat().st_size for p in copies.values())+64*1024**2:
        raise OSError('磁盘空间不足以另存此剪辑')
    scope = 'Luojia-Spring' if full else cuts[0].id+('-'+cuts[-1].id if len(cuts)>1 else '')
    label = scope+'_'+bucket(a)+'_'+a.style+'_'+(audio.stem if audio else 'silent')
    suffix = 1
    output = parent/label
    while output.exists():
        suffix += 1
        output = parent/f'{label}-{suffix}'
    output.mkdir()
    for name,path in copies.items():
        target = output/name
        target.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(path,target)
    plan = dict(id=scope,frames=count,width=a.width,height=round(a.width*9/16),fps=24,
                audio='media/mix.wav' if audio else None,cuts=lines)
    (output/'timeline.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n','utf8')
    project = output/'又到珞珈春.blend'
    blender(a,'assembly.py',['create',output])
    blender(a,'assembly.py',['check',output],file=project)
    print('可移动剪辑目录',output,flush=True)


def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=['check','cast','rebuild','render','audio','foley','compose','produce','edit'])
    g=p.add_mutually_exclusive_group()
    g.add_argument('--shot',help='镜号，例如 S18、03-05 或 S04,S28')
    g.add_argument('--master',action='store_true',help='适用于 check 或 rebuild')
    p.add_argument('--width',type=int,choices=[384,640,960,1280,1920,3840],default=1920)
    p.add_argument('--samples',type=int,help='自选采样数，底片另存')
    g=p.add_mutually_exclusive_group()
    g.add_argument('--frames',default='all',help='仅限 render，镜内帧号，例 1,7,11:21')
    g.add_argument('--sample',action='store_true',help='仅渲染镜头中间的单帧')
    p.add_argument('--blender',help='指定 Blender 可执行文件路径')
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--threads',type=int,default=0,help='Blender CPU 线程数，0 表示自动')
    p.add_argument('--mcp',action='store_true',help='重建时使用本机 Blender MCP')
    g=p.add_mutually_exclusive_group()
    g.add_argument('--classic',action='store_true',help='使用第一版角色和第一版底片目录')
    g.add_argument('--prepared',action='store_true',help='使用已装配的 .cast.blend，保留手动修改')
    p.add_argument('--rebuilt',action='store_true',help='改用重建的场景副本')
    p.add_argument('--replace',action='store_true',help='重算指定帧或重建的副本')
    p.add_argument('--style',choices=['clean','places','both'],default='both',help='净画、地标或二者')
    p.add_argument('--quality',type=int,default=14,choices=range(0,36),metavar='CRF')
    p.add_argument('--jobs',type=int,default=2,help='调色工作线程数，建议 1 到 4')
    p.add_argument('--remux',action='store_true',help='保留本地调色和字幕片段，仅更换声音')
    g=p.add_mutually_exclusive_group()
    g.add_argument('--music',help='本地 MP3 文件')
    g.add_argument('--ambience-only',action='store_true',help='只用环境声')
    g.add_argument('--silent',action='store_true',help='视频中无音轨')
    p.add_argument('--preset',choices=['auto','hezhao','straight'],default='auto')
    p.add_argument('--offset',type=float,default=0,help='普通音乐起点，单位秒')
    p.add_argument('--music-gain',type=float,default=0,help='音乐相对增益，单位 dB')
    p.add_argument('--vocal',action='store_true',help='使用已在本机生成的人声估计')
    p.add_argument('--source',type=Path,help='本地分包目录')
    p.add_argument('--offline',action='store_true',help='禁止下载')
    return p


def main():
    p=parser()
    a=p.parse_args()
    if a.task=='cast' and (a.prepared or a.classic):
        p.error('cast 从基础镜头或 --rebuilt 副本装配，无需 --classic 或 --prepared')
    if a.rebuilt and a.prepared:
        p.error('请在 --prepared 人物副本和 --rebuilt 基础副本中选择一种')
    if (a.prepared or a.classic) and a.task not in ('render','produce','compose','edit'):
        p.error('版本选项只用于 render、produce、compose 和 edit')
    if a.shot == '':
        p.error('请给出镜号')
    if a.rebuilt and a.task=='rebuild' and not a.master:
        p.error('请用 rebuild --shot 创建副本，选择副本渲染时再加 --rebuilt')
    if a.master and a.task not in ('check','rebuild'):
        p.error('--master 只适用于 check 或 rebuild')
    if (a.frames!='all' or a.sample) and a.task!='render':
        p.error('只有 render 可以指定帧号或 --sample')
    if a.remux and a.task!='compose':
        p.error('--remux 只适用于 compose')
    if a.mcp and a.task!='rebuild':
        p.error('--mcp 只适用于 rebuild')
    if a.silent and a.task=='audio':
        p.error('生成 WAV 请取消 --silent')
    if a.vocal and (a.ambience_only or a.silent):
        p.error('--vocal 需要自备音乐')
    if (not math.isfinite(a.offset) or a.offset < 0 or not -48 <= a.music_gain <= 18
            or a.threads<0 or not 1<=a.jobs<=8 or (a.samples is not None and a.samples<1)):
        p.error('请核对起点、增益、采样数和线程数')
    items = [timeline.shot(k) for k in fetch.shots(a.shot)] if a.shot is not None else timeline.SHOTS
    full = not a.shot
    if a.task=='check':
        names = (['shots/珞珈山_校园总图.blend'] if a.master else [f'shots/{c.id}.blend' for c in items] if a.shot else [])
        ensure(a,['build'] if a.rebuilt else ['master'] if a.master else [c.id for c in items] if a.shot else [])
        blender(a,'audit.py',names)
    elif a.task=='cast':
        cast(a,items)
    elif a.task=='rebuild':
        rebuild(a,items)
    elif a.task=='edit':
        edit(a,items,full)
    elif a.task=='foley':
        import local_audio
        ensure(a,['foley'])
        local_audio.rebuild_ambience()
    elif a.task=='audio':
        sound(a,items,full)
    else:
        if a.task=='produce':
            import local_audio
            local_audio.inputs(a)
            if any(c.end!=d.start for c,d in zip(items,items[1:])):
                p.error('produce 使用连续镜号')
        if a.task in ('render','produce'):
            render(a,items)
        if a.task in ('compose','produce'):
            compose(a,items,full)


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,RuntimeError,subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
