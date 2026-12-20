"""Local acceptance tests. No network, model downloads, Blender or private inputs."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import fetch


def load_module(folder):
    spec = importlib.util.spec_from_file_location('scratch_fetch', folder/'fetch.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha(data):
    return hashlib.sha256(data).hexdigest()


def compress(data):
    try:
        from compression import zstd
    except ImportError:
        import zstandard
        return zstandard.ZstdCompressor().compress(data)
    return zstd.compress(data)


def png(width=1, height=1, rgb=b'\x11\x57\x40'):
    def chunk(key, data):
        return (struct.pack('>I', len(data)) + key + data +
                struct.pack('>I', zlib.crc32(key + data)))
    header = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    rows = (b'\0' + rgb * width) * height
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header) +
            chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))


class Release(unittest.TestCase):
    def test_shots(self):
        self.assertEqual(fetch.shots('S18,02:4, S03,17'), ['S02','S03','S04','S17','S18'])
        for spec in ('S00','-1','S53','5-2','','s1,','0x2','A17'):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                fetch.shots(spec)

    def test_paths(self):
        for bad in ('assets/../escape.png', 'assets//a.png', 'assets/a.exe',
                    'shots/./S01.blend', '//outside/a.blend', 'shots/C:/x.blend',
                    'shots/.git/x.blend', 'shots/CON.blend', 'shots/COM1.obj',
                    'assets/aux.png', 'src/theme.png', 'local/music.mp3', r'assets\x.jpg'):
            with self.subTest(path=bad), self.assertRaises(ValueError):
                fetch.safe_path(bad)
        self.assertEqual(fetch.safe_path(fetch.CREST), ROOT/fetch.CREST)

    def test_release(self):
        manifest = fetch.index()
        blocks, files = fetch.layout()
        self.assertEqual(set(manifest['files']), set(files))
        self.assertEqual({i for i, _, _ in blocks}, set(range(len(manifest['packs']))))
        self.assertEqual(sum(n.endswith('.blend') for n in files), 58)
        self.assertEqual([n for n in files if n.startswith('local/')], [fetch.CREST])
        self.assertEqual([n for n in files if n.endswith(('.mp3','.wav','.mp4','.pt'))], [])
        for name in files:
            fetch.safe_path(name)
        for key in fetch.shots('1-52'):
            paths = fetch.select([key])
            self.assertIn('shots/'+key+'.blend', paths)
            self.assertEqual(fetch.CREST in paths, key in {'S04','S43','S52'})
        self.assertEqual(sum(n.endswith('.blend') for n in fetch.select(['master'])), 15)
        self.assertEqual(fetch.select(['audio']), ['assets/ambience/Lake.flac'])
        self.assertEqual(len(fetch.select(['foley'])), 14)
        self.assertEqual(len(fetch.select(['post'])), 6)


class Scratch(unittest.TestCase):
    """Generate a two-file, two-block miniature release and use the real restore code."""
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.directory = base/'还原测试'
        self.directory.mkdir()
        shutil.copyfile(ROOT/'fetch.py', self.directory/'fetch.py')
        self.m = load_module(self.directory)
        self.source = base/self.m.TAG
        self.source.mkdir()
        self.m.RECIPES.mkdir()
        self.scene = self.directory/'shots/S04.blend'
        self.badge = self.directory/self.m.CREST
        self.raw = [b'TEST-LUOJIA-1', png()]
        self.body = compress(b''.join(self.raw))
        self.name = 'luojia-0000-'+sha(b''.join(self.raw))[:10]+'.zst'
        self.pack = self.source/self.name
        self.pack.write_bytes(self.body)
        self.checks = self.source/'SHA256SUMS.txt'
        self.checks.write_text(sha(self.body)+'  '+self.name+'\n','utf8')
        files = ['shots/S04.blend',self.m.CREST]
        blocks = [[0,0,len(self.raw[0])],[0,len(self.raw[0]),len(self.raw[1])]]
        table = dict(blocks=blocks,files={k:[i] for i,k in enumerate(files)})
        blob = zlib.compress(json.dumps(table).encode())
        self.layout = self.m.RECIPES/'layout.zlib'
        self.layout.write_bytes(blob)
        self.index = self.m.RECIPES/'index.json'
        info = dict(format=1,repository=self.m.REPOSITORY,tag=self.m.TAG,
                    layout_sha256=sha(blob),groups={'S04':files},
                    files={k:dict(size=len(a),sha256=sha(a)) for k,a in zip(files,self.raw)},
                    packs=[dict(name=self.name,raw=sum(map(len,self.raw)),size=len(self.body),sha256=sha(self.body))])
        self.index.write_text(json.dumps(info),'utf8')
        # Every test is offline, including the simulated release endpoint.
        stop = patch('urllib.request.urlopen',side_effect=AssertionError('external request'))
        self.net = stop.start()
        self.addCleanup(stop.stop)

    def test_read_only(self):
        self.m.restore(plan=True)
        self.m.check_packs()
        with self.assertRaises(RuntimeError):
            self.m.restore(verify=True)
        self.assertFalse(self.m.CACHE.exists())
        self.assertFalse(self.scene.exists())
        self.assertFalse(self.badge.exists())

    def test_restore_and_preserve(self):
        self.m.restore(['S04'],offline=True)
        self.m.restore(verify=True)
        self.assertEqual(self.scene.read_bytes(),self.raw[0])
        self.assertEqual(self.badge.read_bytes(),self.raw[1])
        custom = png(3,3,b'\x10\x50\x30')
        self.badge.write_bytes(custom)
        self.m.restore(verify=True)
        self.assertEqual(self.badge.read_bytes(),custom)
        self.scene.write_bytes(b'user data')
        for verify in (True,False):
            with self.assertRaises(RuntimeError):
                self.m.restore(verify=verify)
        self.m.restore(edits=True)
        self.assertEqual(self.scene.read_bytes(),b'user data')

    def test_reject_bad_custom_image(self):
        self.badge.parent.mkdir(exist_ok=True)
        for bad in (b'not an image',png(1,2),png()[:24],png()[:-2]+b'!!'):
            self.badge.write_bytes(bad)
            with self.assertRaises(ValueError):
                self.m.restore(offline=True)
            self.assertFalse(self.scene.exists())
            self.assertEqual(self.badge.read_bytes(),bad)

    def test_broken_source(self):
        self.pack.write_bytes(bytes(len(self.body)))
        with self.assertRaises(ValueError):
            self.m.restore(source=self.source)
        self.assertFalse(self.scene.exists())
        self.assertFalse(self.badge.exists())

    def test_broken_layout(self):
        self.layout.write_bytes(b'bad')
        with self.assertRaises(ValueError):
            self.m.restore(offline=True)
        self.assertFalse(self.scene.exists())

    def test_checksums(self):
        self.checks.write_text('wrong\n','utf8')
        with self.assertRaises(ValueError):
            self.m.check_packs()

    def test_missing_in_offline_mode(self):
        self.checks.unlink()
        with self.assertRaises(ValueError):
            self.m.restore(offline=True)
        self.net.assert_not_called()

    def test_release_url_and_cache(self):
        self.checks.unlink()
        url = 'https://github.com/cmol95/WHU-Luojia-Spring/releases/download/'+self.m.TAG+'/'+self.name
        self.net.side_effect = None
        self.net.return_value = io.BytesIO(self.body)
        self.m.restore()
        self.net.assert_called_once_with(url, timeout=120)
        self.scene.unlink()
        self.m.restore(offline=True)
        self.assertEqual(self.scene.read_bytes(),self.raw[0])
        self.net.assert_called_once()

    def test_no_overwrite_on_race(self):
        self.scene.parent.mkdir()
        self.scene.write_bytes(b'keep')
        with self.assertRaises(FileExistsError):
            self.m.publish_file(self.pack, self.scene)
        self.assertEqual(self.scene.read_bytes(),b'keep')


if __name__=='__main__':
    unittest.main()
