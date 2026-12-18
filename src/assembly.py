"""Create a self-contained Blender VSE edit from locally composed media."""
from pathlib import Path
import bpy
import json
import sys


def create(root, plan, target):
    scene = bpy.context.scene
    scene.name = '又到珞珈春 · '+plan['id']
    scene.frame_start = 1
    scene.frame_end = plan['frames']
    scene.sync_mode = 'AUDIO_SYNC'
    r = scene.render
    r.fps, r.fps_base = 24, 1.
    r.resolution_percentage = 100
    r.resolution_x, r.resolution_y = plan['width'], plan['height']
    r.use_sequencer, r.use_compositing = True, False
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.sequencer_colorspace_settings.name = 'sRGB'
    r.image_settings.media_type = 'VIDEO'
    r.image_settings.file_format = 'FFMPEG'
    r.ffmpeg.format = 'MPEG4'
    r.ffmpeg.codec = 'H264'
    r.ffmpeg.constant_rate_factor = 'PERC_LOSSLESS'
    r.ffmpeg.audio_codec = 'AAC' if plan['audio'] else 'NONE'
    r.ffmpeg.audio_bitrate = 320
    r.ffmpeg.audio_mixrate = 48000
    r.ffmpeg.audio_channels = 'STEREO'
    r.filepath = '//另剪.mp4'
    ed = scene.sequence_editor_create()
    if len(ed.strips):
        raise ValueError('请从空的剪辑场景开始')
    for i, name in enumerate(('本地混音', '室外', '室内', '片尾题字', '地标 · 关闭此轨看净画'), 1):
        ed.channels[i].name = name
    if plan['audio']:
        path = plan['audio']
        sound = ed.strips.new_sound('环境声与本机配乐',str(root/path),1,1)
        sound.sound.filepath = '//'+path
        sound.show_waveform = True
        sound.select = False
    for cut in plan['cuts']:
        scene.timeline_markers.new(cut['name'],frame=cut['start']).select = False
        for key, ch in (('movie',cut['channel']),('title',5)):
            if key not in cut:
                continue
            path = cut[key]
            name = cut['name'] if key=='movie' else cut['caption']
            strip = ed.strips.new_movie(name,str(root/path),ch,cut['start'],fit_method='FIT')
            if strip.duration != cut['frames'] or abs(strip.fps-24)>.0001:
                raise ValueError('视频时间不符 '+path)
            strip.filepath = '//'+path
            strip.color_tag = f'COLOR_{ch:02d}'
            strip.select = False
            strip['原片时码'] = cut['tc']
            strip['镜号'] = cut['id']
    scene.frame_set(min(163,plan['frames']//2+1))
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True, relative_remap=False)


def check(root, plan):
    scene = bpy.context.scene
    r = scene.render
    if (r.resolution_x,r.resolution_y,r.fps,r.fps_base,scene.frame_start,scene.frame_end)!=(
            plan['width'],plan['height'],24,1.,1,plan['frames']):
        raise ValueError('剪辑工程规格不符')
    expected = {}
    pos = 1
    for cut in plan['cuts']:
        if cut['start']!=pos:
            raise ValueError('剪辑时码不连续')
        expected[(pos,cut['channel'])] = (cut['movie'],cut['frames'])
        if 'title' in cut:
            expected[(pos,5)] = (cut['title'],cut['frames'])
        pos += cut['frames']
    if pos != plan['frames']+1:
        raise ValueError('总时长不符')
    if plan['audio']:
        expected[(1,1)] = (plan['audio'],plan['frames'])
    for strip in scene.sequence_editor.strips:
        path, frames = expected.pop((strip.left_handle,strip.channel))
        link = strip.sound.filepath if strip.type=='SOUND' else strip.filepath
        actual = Path(bpy.path.abspath(link)).resolve()
        if (strip.mute or not link.startswith('//') or not actual.is_file()
                or actual!=(root/path).resolve() or strip.duration!=frames):
            raise ValueError('素材链接或长度不符 '+path)
    if expected:
        raise ValueError('缺少剪辑条')
    print('复开校验通过', len(plan['cuts']), '个片段', plan['frames'], '帧',flush=True)


if __name__=='__main__':
    task, folder = sys.argv[sys.argv.index('--')+1:]
    root = Path(folder).resolve()
    plan = json.loads((root/'timeline.json').read_text('utf8'))
    if task=='create':
        create(root, plan, root/'又到珞珈春.blend')
    elif task=='check':
        check(root, plan)
    else:
        raise ValueError('请选择 create 或 check')
