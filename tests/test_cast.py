"""No Blender or network required. Test the film edit and release boundaries."""
import csv
import json
from pathlib import Path
import sys
import unittest

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE), str(BASE / 'src')]

import fetch
import film
import film_cast
import timeline


class Fittings(unittest.TestCase):
    def test_shot_assignments(self):
        self.assertEqual(len(film_cast.ALL), 29)
        self.assertEqual(sum(timeline.shot(n).frames for n in film_cast.ALL), 2472)
        actors = set()
        expected = []
        for n in sorted(film_cast.ALL):
            c = timeline.shot(n)
            f, roles, samples, threshold = film_cast.unpack(n)
            self.assertTrue(1 <= f <= c.frames)
            self.assertTrue(60 <= samples <= 88)
            self.assertTrue(0 < threshold <= .023)
            self.assertEqual(len({r for _, r, _ in roles}), len(roles))
            for uid, rig, retain in roles:
                actors.add(uid)
                expected.append((c.id, uid, rig, retain))
        self.assertEqual(actors, {f'F{x:02d}' for x in range(1, 11)} |
                                 {f'M{x:02d}' for x in range(1, 9)})
        self.assertEqual(len(expected), 99)
        self.assertEqual(sum(v[-1] for v in expected), 33)
        with (BASE / 'docs/人物出镜表.csv').open('r', encoding='utf-8-sig', newline='') as file:
            actual = [(r['镜号'], r['人物'], r['动作位'], r['服装']=='原服装') for r in csv.DictReader(file)]
        self.assertEqual(actual, expected)

    def test_continuity(self):
        def ids(n):
            return [uid for uid, _, keep in film_cast.unpack(n)[1]]
        self.assertEqual(ids(15), ['F01', 'M03'])
        self.assertTrue(all('M06' in ids(n) for n in (7, 9, 10, 27)))
        self.assertEqual(ids(18).count('M02'), 2)
        self.assertEqual(set(ids(13)) & set(ids(45)), {'F04'})
        self.assertEqual(ids(43), ids(52))

    def test_editions(self):
        parser = film.parser()
        for args, name in [
            ([], '1080-v2'), (['--prepared'], '1080-prepared'),
            (['--classic'], '1080'), (['--rebuilt'], '1080-v2-rebuilt'),
            (['--width','3840'], '4K-v2'), (['--samples','3','--width','640'], '640-v2-s3')]:
            for task in ('compose', 'render', 'produce', 'edit'):
                a = parser.parse_args([task] + args)
                self.assertEqual(film.bucket(a), name)
                self.assertEqual(film.assign(a, timeline.shot(15)), not a.classic)
                self.assertFalse(film.assign(a, timeline.shot(11)))


class Upgrade(unittest.TestCase):
    def test_patch(self):
        v1 = json.loads((BASE/'recipes/index.json').read_text('utf8'))
        v2 = fetch.index()
        self.assertEqual((v1['tag'], v2['tag']), ('sources-v1','sources-v2'))
        self.assertEqual((len(v2['packs']), len(v2['files'])), (175,575))
        self.assertEqual({k:v2['files'][k] for k in v1['files']}, v1['files'])
        for old, current in zip(v1['packs'], v2['packs'][:170], strict=True):
            self.assertEqual(dict(old,release='sources-v1'), current)
        added = [item for item in v2['packs'] if 'release' not in item]
        self.assertEqual(len(added), 5)
        self.assertEqual(sum(p['size'] for p in added), 271283597)
        upgrade = set(fetch.select(['upgrade']))
        self.assertEqual(upgrade, v2['files'].keys() - v1['files'].keys())
        self.assertEqual(len(upgrade), 67)
        self.assertTrue(all(k.startswith('assets/cast/') for k in upgrade))
        self.assertFalse(any(k.endswith(('.wav','.mp3','.mp4','.m4a','.flac','.py')) for k in upgrade))
        self.assertNotIn(fetch.CREST, upgrade)
        self.assertEqual([k for k in upgrade if k.endswith('.blend')], ['assets/cast/face.blend'])
        blocks, sequences = fetch.layout()
        indices = {blocks[i][0] for k in upgrade for i in sequences[k]}
        self.assertEqual(indices, set(range(170, 175)))

    def test_local_sources(self):
        affected = {f'S{i:02d}' for i in film_cast.ALL}
        screen = set(fetch.select(['screen']))
        self.assertEqual(len(screen), 60)
        photo = 'assets/cast/screen/s0042.png'
        self.assertEqual(fetch.select(['photo']), [photo])
        for sid in fetch.shots('01-52'):
            edition = set(fetch.select([sid]))
            earlier = set(fetch.select([sid],classic=True))
            self.assertLessEqual(earlier,edition)
            self.assertEqual('assets/cast/face.blend' in edition, sid in affected)
            self.assertEqual(screen & edition,screen if sid == 'S13' else {photo} if sid == 'S45' else set())
            if sid not in affected:
                self.assertEqual(edition,earlier)
        self.assertEqual(set(fetch.select(['master'])),set(fetch.select(['master'],classic=True)))
        self.assertTrue(set(fetch.select(['cast'])) <= set(fetch.select(['film'])))

    def test_base_guard(self):
        raw = (BASE / 'recipes/index.json').read_bytes()
        with self.assertRaises(ValueError):
            fetch.append_upgrade(json.loads(raw), raw+b'changed')


if __name__ == '__main__':
    unittest.main()
