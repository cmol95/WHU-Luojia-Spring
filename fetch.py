"""Restore selected resources for Luojia Spring from a verified release or a local folder."""
from __future__ import annotations
import argparse
import hashlib
import json
import mmap
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import struct
import sys
import tempfile
import time
import binascii
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

ROOT = Path(__file__).resolve().parent
REPOSITORY = 'cmol95/WHU-Luojia-Spring'
BASE_TAG = 'sources-v1'
TAG = 'sources-v2'
TAGS = (BASE_TAG, TAG)
BASE = 'https://github.com/' + REPOSITORY + '/releases/download/'
RECIPES = ROOT / 'recipes'
CACHE = ROOT / '.sources' / TAG
CREST = 'local/WHU-1893.png'
MIB = 1 << 20
SUFFIXES = {'.blend', '.png', '.jpg', '.hdr', '.json', '.npz', '.npy', '.csv', '.flac', '.otf', '.ttf',
            '.mhskel', '.mhmat', '.mhclo', '.mhw', '.obj', '.target'}


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def safe_path(name, root=ROOT):
    """Accept only canonical paths in the asset tree, even on Windows."""
    key = PurePosixPath(name)
    if (not key.parts or key.is_absolute() or name != key.as_posix() or '\\' in name or ':' in name
            or key.suffix.lower() not in SUFFIXES
            or (key.parts[0] not in ('shots', 'assets', 'reference') and name != CREST)
            or any(p in ('.', '..') or p[-1] in '. ' or p.startswith('.') or
                   re.fullmatch(r'(?i:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])', p.split('.')[0].rstrip(' '))
                   for p in key.parts)):
        raise ValueError('分包目标路径不符合要求 ' + name)
    current = root
    for part in key.parts:
        current = current / part
        if current.is_symlink() or (os.name == 'nt' and current.exists() and
                                   current.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ValueError('请将素材放在普通目录中 ' + name)
    if not current.resolve().is_relative_to(root.resolve()):
        raise ValueError('目标路径超出工程 ' + name)
    return current


def png_size(p):
    """Validate PNG container and chunk CRCs without requiring Pillow for fetch.py."""
    problem = '请使用完整的正方形 PNG，或移走本地自备的校徽文件'
    w = 0
    has_image = False
    with p.open('rb') as stream:
        if stream.read(8) != b'\x89PNG\r\n\x1a\n':
            raise ValueError(problem)
        while True:
            header = stream.read(8)
            if len(header) != 8:
                raise ValueError(problem)
            remaining, kind = struct.unpack('>I4s', header)
            crc = binascii.crc32(kind)
            if not w:
                if kind != b'IHDR' or remaining != 13:
                    raise ValueError(problem)
                data = stream.read(remaining)
                if len(data) != remaining:
                    raise ValueError(problem)
                crc = binascii.crc32(data, crc)
                w, h = struct.unpack('>II', data[:8])
                if not 0 < w == h <= 16384:
                    raise ValueError('校徽应为不超过 16384 像素的正方形 PNG')
                remaining = 0
            elif kind in (b'IHDR', b'acTL'):
                raise ValueError('请使用单张静态 PNG')
            elif kind == b'IDAT' and remaining:
                has_image = True
            elif kind == b'IEND' and (not has_image or remaining):
                raise ValueError(problem)
            while remaining:
                part = stream.read(min(remaining, MIB))
                if not part:
                    raise ValueError(problem)
                crc = binascii.crc32(part, crc)
                remaining -= len(part)
            if stream.read(4) != struct.pack('>I', crc):
                raise ValueError(problem)
            if kind == b'IEND':
                return w


def matches(p, meta):
    return p.is_file() and p.stat().st_size == meta['size'] and digest(p) == meta['sha256']


def append_upgrade(manifest, base):
    """Keep v1 block IDs and previously downloaded files intact."""
    patch = json.loads((RECIPES / 'upgrade.json').read_text('utf8'))
    if (patch.get('format') != 1 or patch.get('base') != BASE_TAG or patch.get('tag') != TAG
            or hashlib.sha256(base.strip()).hexdigest() != patch.get('base_sha256')):
        raise ValueError('人物分包和校园基础清单不一致，请使用同一提交中的文件')
    if set(patch['files']) & manifest['files'].keys():
        raise ValueError('人物增量包不能替换已有的文件')
    if any(not k.startswith('assets/cast/') for k in patch['files']):
        raise ValueError('增量包只允许包含人物素材')
    for pack in manifest['packs']:
        pack['release'] = BASE_TAG
    manifest['packs'].extend(patch['packs'])
    manifest['tag'] = TAG
    manifest['files'].update(patch['files'])
    groups = manifest['groups']
    groups.update(patch['groups'])
    groups['upgrade'] = sorted(patch['files'])
    for shot, required in patch['shots'].items():
        groups[shot] = sorted(set(groups[shot]).union(*(groups[k] for k in required)))
    for name in ('film', 'build'):
        groups[name] = sorted(set(groups[name]).union(groups['upgrade'], groups['cast']))


@lru_cache(maxsize=1)
def index():
    base = (RECIPES / 'index.json').read_bytes()
    manifest = json.loads(base)
    if manifest.get('tag') == BASE_TAG:
        append_upgrade(manifest, base)
    if (manifest.get('format') != 1 or manifest.get('tag') != TAG or
            manifest.get('repository') != REPOSITORY):
        raise ValueError('还原脚本和版本清单不一致')
    packs = manifest['packs']
    for item in packs:
        if (item.get('release', TAG) not in TAGS
                or not re.fullmatch(r'luojia-\d{4}-[0-9a-f]{10}\.zst', item['name'])
                or not 0 < item['raw'] <= 128*MIB or not 0 < item['size'] <= 130*MIB
                or not re.fullmatch('[0-9a-f]{64}', item['sha256'])):
            raise ValueError('分包索引损坏')
    if len(set(item['name'] for item in packs)) != len(packs):
        raise ValueError('分包索引重名')
    files = manifest['files']
    if len(set(name.casefold() for name in files)) != len(files):
        raise ValueError('文件名大小写冲突')
    for key, meta in files.items():
        if (not re.fullmatch('[0-9a-f]{64}', meta['sha256']) or not 0 < meta['size'] <= 4*1024*MIB):
            raise ValueError('素材验证信息无效 ' + key)
    for group, names in manifest['groups'].items():
        if not names or len(set(names)) != len(names) or not set(names) <= files.keys():
            raise ValueError('素材组清单不一致 ' + group)
    return manifest


@lru_cache(maxsize=1)
def layout():
    raw = (RECIPES / 'layout.zlib').read_bytes()
    if hashlib.sha256(raw).hexdigest() != index()['layout_sha256']:
        raise ValueError('还原表校验失败，请重新获取相同版本的代码')
    table = json.loads(zlib.decompress(raw))
    blocks, seq = table['blocks'], table['files']
    packs = index()['packs']
    for i, pack in enumerate(packs):
        if 'entries' not in pack:
            continue
        start = 0
        for key in pack['entries']:
            if key in seq or key not in index()['files']:
                raise ValueError('人物增量包文件重名或缺少记录')
            size = index()['files'][key]['size']
            seq[key] = [len(blocks)]
            blocks.append([i, start, size])
            start += size
        if start != pack['raw']:
            raise ValueError('人物分包长度不符')
    if seq.keys() != index()['files'].keys():
        raise ValueError('文件清单不一致')
    for i, start, size in blocks:
        if not 0 <= i < len(packs) or not 0 <= start < start + size <= packs[i]['raw']:
            raise ValueError('分块范围异常')
    for key, ids in seq.items():
        if (any(n < 0 or n >= len(blocks) for n in ids) or
                sum(blocks[n][2] for n in ids) != index()['files'][key]['size']):
            raise ValueError('分块长度与清单不一致 ' + key)
    return blocks, seq


def shots(spec):
    if not spec:
        raise ValueError('请指定镜号，例如 S18 或 03-05,28')
    result = set()
    for part in spec.upper().split(','):
        found = re.fullmatch(r'S?(\d{1,2})(?:[-:]S?(\d{1,2}))?', part.strip())
        if not found:
            raise ValueError('无效镜号 ' + part)
        a, b = int(found[1]), int(found[2] or found[1])
        if not 1 <= a <= b <= 52:
            raise ValueError('镜头范围为 S01 到 S52，片尾题字在合成时生成')
        result.update(f'S{i:02d}' for i in range(a, b+1))
    return sorted(result)


def select(groups, classic=False):
    m = index()
    if classic:
        m = json.loads((RECIPES / 'index.json').read_text('utf8'))
    if not groups or 'all' in groups:
        return sorted(m['files'])
    if not set(groups) <= m['groups'].keys():
        raise ValueError('未知的素材组')
    return sorted({name for g in groups for name in m['groups'][g]})


def folder_for(source, tag=TAG):
    # A mirror contains either both sibling release directories or one flat set.
    if tag not in TAGS:
        raise ValueError('未知的分包版本')
    if source:
        path = Path(source).expanduser().resolve()
        if not path.is_dir():
            raise FileNotFoundError('找不到分包目录 ' + str(path))
        if (path/tag).is_dir():
            return path/tag
        if path.name in TAGS and path.name != tag and (path.parent/tag).is_dir():
            return path.parent/tag
        return path
    local = ROOT.parent / tag
    if (local / 'SHA256SUMS.txt').is_file():
        return local
    return None


def download(meta, source, offline):
    name = meta['name']
    tag = meta.get('release', TAG)
    folder = folder_for(source, tag)
    cache = CACHE.parent / tag
    if (cache.parent.is_symlink() or cache.is_symlink() or
            not cache.resolve().is_relative_to(ROOT)):
        raise ValueError('缓存目录不能是指向外部的链接')
    path = (folder or cache) / name
    if path.is_symlink():
        raise ValueError('拒绝符号链接 ' + name)
    if matches(path, meta):
        return path
    if folder or offline:
        raise ValueError(('分包校验失败 ' if path.exists() else '缺少分包 ') + name)
    if path.exists():
        raise ValueError('下载缓存校验失败，请移走此文件后重试 ' + str(path))
    cache.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='get-', dir=cache) as tmp:
        draft = Path(tmp) / name
        for attempt in range(4):
            try:
                print('下载', name, flush=True)
                with urllib.request.urlopen(BASE + tag + '/' + name, timeout=120) as req, draft.open('wb') as dst:
                    total = 0
                    while buf := req.read(MIB):
                        total += len(buf)
                        if total > meta['size']:
                            raise ValueError('下载长度异常 ' + name)
                        dst.write(buf)
                if not matches(draft, meta):
                    raise ValueError('校验失败 ' + name)
                if not path.exists():
                    os.replace(draft, path)
                if not matches(path, meta):
                    raise ValueError('缓存写入失败 ' + name)
                return path
            except (OSError, ValueError) as exc:
                if attempt == 3:
                    raise RuntimeError(f'无法获取 {name}。可用 --source 指向本地 {tag} 分包目录。{exc}') from exc
                time.sleep(1 + 2*attempt)


def decompress(body, size):
    try:
        from compression import zstd
    except ImportError:
        try:
            import zstandard
        except ImportError as exc:
            raise RuntimeError('还原资源需要 zstandard，运行 python -m pip install zstandard==0.26.0') from exc
        data = zstandard.ZstdDecompressor().decompress(body, max_output_size=size)
    else:
        data = zstd.decompress(body)
    if len(data) != size:
        raise ValueError('分包展开长度异常')
    return data


def publish_file(draft, path):
    """Create exclusively. Even an edit appearing during extraction is preserved."""
    if path.exists() or path.is_symlink():
        raise FileExistsError('已存在，保留本机文件 ' + str(path))
    try:
        os.link(draft, path)
        return
    except FileExistsError:
        raise
    except OSError:
        pass
    with draft.open('rb') as src, path.open('xb') as dst:
        shutil.copyfileobj(src, dst, 2*MIB)


def restore(groups=(), *, source=None, offline=False, verify=False, plan=False, edits=False, jobs=3, classic=False):
    info = index()
    names = select(groups, classic=classic)
    missing, changed = [], []
    for name in names:
        path = safe_path(name)
        if plan or not path.exists():
            missing.append(name)
        elif not path.is_file():
            raise ValueError('文件位置被目录占用 ' + name)
        elif name == CREST:
            png_size(path)
            if not matches(path, info['files'][name]):
                print('保留自备校徽', name, flush=True)
        elif not matches(path, info['files'][name]):
            changed.append(name)
    if changed:
        print('本地改动，保留原文件', len(changed), '，'.join(changed[:8]))
    if verify and missing:
        print('缺少文件', len(missing), '，'.join(missing[:8]))
    if (changed and (verify or not edits)) or (verify and missing):
        raise RuntimeError('校验发现差异，未改动任何文件。请在新的工作副本还原，或备份后移走上述文件。')
    if not missing:
        print('已核对', len(names), '项。本地改动', len(changed), '项。', flush=True)
        return names
    blocks, seq = layout()
    used = sorted({blocks[b][0] for name in missing for b in seq[name]})
    packs = {i: info['packs'][i] for i in used}
    origins = {tag: folder_for(source, tag) for tag in TAGS}
    download_size = sum(p['size'] for p in packs.values())
    volume = sum(info['files'][k]['size'] for k in missing)
    raw = sum(p['raw'] for p in packs.values())
    by_tag = {tag: sum(p['size'] for p in packs.values() if p.get('release', TAG) == tag)
              for tag in TAGS}
    for tag, size in by_tag.items():
        if size:
            print(f'{tag} 素材 {size/MIB:.1f} MiB')
    needed = raw + volume + sum(vol for tag, vol in by_tag.items() if not origins[tag])
    print(f'涉及 {len(used)} 个分包，合计 {download_size/MIB:.1f} MiB。还原 {len(missing)} 个文件，'
          f'合计 {volume/MIB:.1f} MiB。建议预留 {needed/(1024*MIB)+.25:.2f} GiB。', flush=True)
    if plan:
        return names
    if CACHE.parent.is_symlink() or CACHE.is_symlink() or not CACHE.resolve().is_relative_to(ROOT):
        raise ValueError('缓存目录不能是指向外部的链接')
    CACHE.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(CACHE).free < needed + 64*MIB:
        raise OSError('磁盘空间不足，可先只取回一个镜头')
    with ThreadPoolExecutor(max_workers=max(1,min(6,jobs))) as pool:
        sources = list(pool.map(lambda i: download(packs[i], source, offline), used))
    # Verify all packs before writing any reconstructed scene. Temporary data go away on exit.
    with tempfile.TemporaryDirectory(prefix='restore-', dir=CACHE) as tmp, tempfile.TemporaryFile(dir=tmp) as backing:
        starts = {}
        for i, src in zip(used, sources):
            body = src.read_bytes()
            if hashlib.sha256(body).hexdigest() != packs[i]['sha256']:
                raise ValueError('分包在校验后有改动 ' + src.name)
            starts[i] = backing.tell()
            backing.write(decompress(body, packs[i]['raw']))
        backing.flush()
        with mmap.mmap(backing.fileno(), 0, access=mmap.ACCESS_READ) as view:
            for name in missing:
                dst = safe_path(name)
                dst.parent.mkdir(parents=True, exist_ok=True)
                temp = Path(tmp) / 'restoring'
                h = hashlib.sha256()
                with temp.open('xb') as fp:
                    for b in seq[name]:
                        i, start, size = blocks[b]
                        pos = starts[i]+start
                        chunk = view[pos:pos+size]
                        h.update(chunk)
                        fp.write(chunk)
                if h.hexdigest() != info['files'][name]['sha256']:
                    raise ValueError('还原失败 ' + name)
                publish_file(temp, dst)
                temp.unlink()
                if name.endswith('.blend'):
                    print('还原', name, flush=True)
    print('完成', len(missing), '项，逐件校验 SHA-256。', flush=True)
    return names


def check_packs(groups=(), source=None, jobs=3):
    """Read-only verification, including a complete release prior to publication."""
    info = index()
    blocks, seq = layout()
    names = select(groups)
    used = sorted({blocks[n][0] for name in names for n in seq[name]})
    packs = [info['packs'][i] for i in used]
    if not groups and len(packs) != len(info['packs']):
        raise ValueError('清单含未使用分包')
    with ThreadPoolExecutor(max_workers=max(1, min(6, jobs))) as pool:
        list(pool.map(lambda p: download(p, source, True), packs))
    for tag in {item.get('release', TAG) for item in packs}:
        folder = folder_for(source, tag) or CACHE.parent/tag
        checksum = folder/'SHA256SUMS.txt'
        if checksum.is_file():
            rows = checksum.read_text('utf-8-sig').splitlines()
            expected = sorted(p['sha256']+'  '+p['name'] for p in info['packs']
                              if p.get('release', TAG) == tag)
            if sorted(rows) != expected:
                raise ValueError(f'{tag} 的 SHA256SUMS.txt 与当前版本清单不符')
    print('分包校验通过', len(packs), '件，共', sum(p['size'] for p in packs), '字节')
    return [p['name'] for p in packs]


def parser():
    p = argparse.ArgumentParser(description='按需还原《又到珞珈春》模型、贴图和声音。无选择时还原全部。')
    g = p.add_mutually_exclusive_group()
    for name, note in [('master','总图与 14 个关联镜头'),('film','全部拍摄镜头、字体和环境声'),
                       ('post','合成用字体'),('audio','只有无音乐环境声'),('foley','原始拟音素材'),
                       ('upgrade','只取 sources-v2 的人物增量'),('cast','人物装配素材，不含手机底片'),
                       ('build','程序化建模输入'),('libraries','四个独立素材工程')]:
        g.add_argument('--'+name, dest='group', action='store_const', const=name, help=note)
    g.add_argument('--shot',help='指定镜号，例如 S18 或 03-05,28')
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--check-packs',action='store_true',help='只检查本地分包，支持按组选择')
    mode.add_argument('--verify', action='store_true',help='只读检查，不下载或覆盖')
    mode.add_argument('--plan', action='store_true',help='只计算完整体量，不下载')
    p.add_argument('--source',type=Path,help='包含 sources-v1 和 sources-v2 的目录，指定后不联网')
    p.add_argument('--offline',action='store_true',help='仅使用本地分包或已验证缓存')
    p.add_argument('--jobs',type=int,default=3,help='下载并发数，1 到 6')
    return p


def main():
    p = parser()
    a = p.parse_args()
    if not 1 <= a.jobs <= 6:
        p.error('并发数范围为 1 至 6')
    if a.shot == '':
        p.error('请给出镜号')
    groups = shots(a.shot) if a.shot else [a.group] if a.group else []
    if a.check_packs:
        check_packs(groups, a.source, a.jobs)
        return
    restore(groups, verify=a.verify, source=a.source, plan=a.plan, offline=a.offline, jobs=a.jobs)


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, OSError, ValueError) as exc:
        sys.exit(str(exc))
