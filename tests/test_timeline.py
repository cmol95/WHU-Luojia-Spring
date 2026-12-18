"""Checks for the published edit sheet. Only the standard library is required."""
import csv
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import film
from film import timeline as t, quality


class Timeline(unittest.TestCase):
    def test_clock(self):
        self.assertEqual((len(t.SHOTS), len(t.CUTS), t.FPS, t.TOTAL), (52, 53, 24, 4320))
        self.assertEqual((t.CUTS[0].start,t.END.end,t.END.frames), (0,4320,72))
        self.assertEqual(sum(c.frames for c in t.SHOTS if c.location=='内'),44*24)
        self.assertEqual(sum(c.frames for c in t.SHOTS if c.location=='外'),133*24)
        self.assertEqual(t.shot(18).start,55*24)
        self.assertEqual(t.shot(18).frames,360)
        self.assertEqual(t.shot(28).start+36,98*24)
        self.assertEqual(sum(t.shot(i).frames for i in range(47,52)),240)
        for c,d in zip(t.CUTS,t.CUTS[1:]):
            self.assertEqual(c.end,d.start)

    def test_edit_list(self):
        saved = json.loads((ROOT/'docs/cut.json').read_text('utf8'))
        expected = [dict(c.__dict__,id=c.id,end=c.end) for c in t.CUTS]
        self.assertEqual(saved, expected)

    def test_titles(self):
        with (ROOT/'docs/地标题字.csv').open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.reader(f))[1:]
        self.assertEqual(len(rows),33)
        covered = set()
        for a,u,b,v,title,note,pos,color in rows:
            c,d = t.shot(a),t.shot(b)
            self.assertTrue(1<=int(u)<=c.frames and 1<=int(v)<=d.frames and title and pos and color)
            start, end = c.start+int(u)-1, d.start+int(v)
            self.assertLess(start,end)
            times = set(range(start,end))
            self.assertFalse(covered & times)
            covered.update(times)
            if '|' in note:
                self.assertEqual(len(note.split('|')),d.number-c.number+1)
        self.assertEqual(len(covered),2230)
        self.assertTrue(max(covered)<t.END.start)
        data = (ROOT/'docs/又到珞珈春_地点.srt').read_text('utf-8-sig').strip()
        blocks = re.split(r'\n\s*\n',data)
        self.assertEqual(len(blocks),37)
        def clock(v):
            h,m,s,ms=map(int,re.split('[:,]',v))
            return round((h*3600+m*60+s+ms/1000)*24)
        actual = set()
        for i,block in enumerate(blocks,1):
            number, cue, *label = block.splitlines()
            self.assertEqual(int(number),i)
            self.assertTrue(label[0].strip())
            start,end=map(clock,cue.split(' --> '))
            actual.update(range(start,end))
        self.assertEqual(actual,covered)

    def test_frame_request(self):
        for spec in ('1,6:8,12:29:3','all',':48:6','3:'):
            film.validate_frames(spec,[t.shot(11)])
        for spec in ('-1','',',','73','6:4','NaN','1:99999999','1:4:0','1:2:3:4'):
            with self.subTest(spec=spec),self.assertRaises(ValueError):
                film.validate_frames(spec,[t.shot(11)])

    def test_review_budget(self):
        for n,(count,threshold) in quality.REVIEW.items():
            self.assertGreater(threshold,0)
            self.assertEqual(quality.budget(t.shot(n),1920),count)
            self.assertEqual(quality.budget(t.shot(n),3840),count)


if __name__=='__main__':
    unittest.main()
