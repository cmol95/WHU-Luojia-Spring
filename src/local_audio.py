"""Build the soundtrack exclusively from the reviewed non-musical ambience and optional user input."""
from pathlib import Path
import json
import hashlib
import os
import numpy as np
import soundfile as sf
from timeline import ROOT, TOTAL
from audio_core import SR, OUTPUT, END, silent, sec, fade, gain, level, rate, render_gain
import music_cues as cue

KNOWN = '40c3a9a55447d7dbacbd1c42f2a28cfad52bf3d1bb5970ef65381530edfe8728'
DEFAULT = ROOT/'local/music.mp3'
BED = ROOT/'assets/ambience/Lake.flac'


def sha(p):
    with Path(p).open('rb') as src:
        return hashlib.file_digest(src, 'sha256').hexdigest()


def straight(path, offset):
    """No stretching or looping if a track is shorter than the cut."""
    music = silent()
    begin, end = sec(cue.IN), sec(cue.OUT)
    with sf.SoundFile(path) as src:
        if offset < 0 or offset*src.samplerate >= len(src):
            raise ValueError('音乐起点超出录音时长')
        src.seek(round(offset*src.samplerate))
        pcm = src.read(int((cue.OUT-cue.IN+1)*src.samplerate), dtype='float32', always_2d=True)
        data = rate(pcm, SR/src.samplerate)[:end-begin]
    if data.shape[1] == 1:
        data = np.repeat(data, 2, axis=1)
    if data.shape[1] != 2 or len(data) < sec(.25) or not np.isfinite(data).all() or not abs(data).max():
        raise ValueError('音乐过短、静音或声道不匹配')
    attack = min(1.28, len(data)/SR/4)
    release = min(4.117, len(data)/SR/3)
    music[begin:begin+len(data)] = fade(level(data, -23.5, maximum=16.), attack, release, 1.56)
    return music


def inputs(args):
    p = Path(args.music).expanduser().resolve() if args.music else DEFAULT
    if args.ambience_only or args.silent:
        return None, 'silent' if args.silent else 'ambience'
    if not p.is_file():
        if args.music or args.preset == 'hezhao' or args.offset or args.vocal:
            raise FileNotFoundError('没有找到自备音乐。请指定 --music 或把文件放在 local/music.mp3')
        return None, 'ambience'
    if p.suffix.lower() != '.mp3' or sf.info(p).format != 'MP3':
        raise ValueError('请提供可解码的本地 MP3 文件')
    kind = args.preset
    if kind == 'auto':
        kind = 'hezhao' if sha(p) == KNOWN and not args.offset else 'straight'
    if kind == 'hezhao':
        s = sf.info(p)
        if s.duration <= 304.25 or s.samplerate != 44100 or s.channels != 2 or args.offset:
            raise ValueError('原剪点需要 44.1 kHz 立体声且长于 304.25 秒的同版录音，不能叠加 --offset')
    if args.vocal and (kind != 'hezhao' or sha(p) != KNOWN):
        raise ValueError('人声增强仅适用于匹配的原剪点版本')
    return p, kind


def mix(args, span=None):
    file, mode = inputs(args)
    if mode == 'silent':
        print('无声输出')
        return None
    location, sr = sf.read(BED, dtype='float32', always_2d=True)
    if sr != SR or location.shape != (TOTAL*2000, 2):
        raise ValueError('环境声轨的长度或采样率有误')
    if file is None:
        print('只用校园环境声')
        source = location
    else:
        print('使用本地音乐，剪辑方式', mode)
        music = cue.record(file) if mode == 'hezhao' else straight(file, args.offset)
        if args.vocal:
            import vocal_balance
            vocal_balance.rebalance(music, location, file, cue.record)
        source = location + music*gain(args.music_gain)
    master = render_gain(source, -18.80 if file else -22.0, -2.21)
    if span is not None:
        start, end = span
        master = master[2000*start:2000*end].copy()
    duration = len(master)/SR
    length = min(sec(.25),len(master)//2)
    ramp = .5-.5*np.cos(np.linspace(0,np.pi,length))
    master[:length] *= ramp[:,None]
    master[-length:] *= ramp[::-1,None]
    if not np.isfinite(master).all() or abs(master).max() >= 1.:
        raise ValueError('混音存在非有限值或削波')
    name = (f'{span[0]}-{span[1]}-' if span else '') + mode + ('-vocal' if args.vocal else '')
    dest = OUTPUT/(name+'.wav')
    pending = OUTPUT/(name+'.part.wav')
    sf.write(pending, master, SR, subtype='PCM_24')
    os.replace(pending, dest)
    report = {'mode':mode, 'frames':len(master)//2000,'samples':len(master),'sr':SR,'channels':2,
              'gain_db':args.music_gain if file else 0, 'vocal':bool(args.vocal), 'sha256':sha(dest)}
    dest.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n','utf8')
    print('本地混音',dest.relative_to(ROOT),duration,'秒')
    return dest


def rebuild_ambience():
    import foley
    from audio_core import envelope, wav
    foley.soundtrack()
    out = silent()
    for name,curve in [('field',cue.FIELD),('campus',cue.DIALOGUE),('foley',cue.FX)]:
        x = wav(OUTPUT/'stems'/(name+'.wav'))
        out += envelope(x, curve, True)
    out = fade(out, .035, .769, 1.33)
    if not np.isfinite(out).all() or abs(out).max() >= 1.:
        raise ValueError('环境声生成失败')
    path = OUTPUT/'Lake.flac'
    sf.write(path, out, SR, subtype='PCM_24')
    print('重新生成的环境声',path.relative_to(ROOT),sha(path))
    return path
