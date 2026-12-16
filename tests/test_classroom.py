"""Regression tests for the classroom learning activities."""
from pathlib import Path
import tempfile
import unittest
import model
from main import Lab
from views import report_page
from xml.etree import ElementTree
from posters import poster


class ClassroomTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.lab = Lab(Path(tmp.name) / "session.json")

    def like(self):
        self.lab.post("/act", {"action": "like", "v": "0", "prediction": "maybe"})

    def test_prediction(self):
        self.like()
        html = self.lab.get("/")[0]
        self.assertIn("猜对了", html)
        self.assertIn("16.7% → 44.4%", html)
        self.assertIn("Science", html)

    def test_change_in_rate_does_not_rewrite_history(self):
        self.like()
        self.lab.post("/rate", {"rate": "30"})
        result = model.feedback_effect(self.lab.feed, .3)
        self.assertAlmostEqual(result["after"], 4/9)
        self.assertAlmostEqual(result["now"], 0.7 * 4/9 + 0.3/6)

    def test_undo_restores_disk(self):
        self.like()
        self.lab.post("/undo", {"v": "1"})
        self.assertFalse(Lab(self.lab.path).feed.history)
        self.assertIsNone(self.lab.prediction)

    def test_invalid_undo(self):
        with self.assertRaises(ValueError):
            self.lab.post("/undo", {"v": "0"})

    def test_starting_profiles(self):
        self.like()
        self.lab.get("/lab")
        self.assertEqual(self.lab.rows[0]["start"], "1 1 1 1 1 1")
        args = dict(favorite=0, steps=300, seed=42, rate=30, repeats=20)
        self.lab.post("/run", dict(args,source="live"))
        self.assertEqual(self.lab.rows[0]["start"], "1 1 1 4 1 1")
        self.assertEqual(len(self.lab.feed.history),1)
        self.lab.post("/run", dict(args,source="equal"))
        self.assertIn("42.70", self.lab.get("/lab")[0])

    def test_paired_comparison_and_counts(self):
        runs = model.experiment([1]*6)
        self.assertTrue(all(sum(r["counts"]) == 300 for r in runs))
        self.assertTrue(all(len(r["first_topics"])==30 for r in runs))
        for rate, target in ((0,1),(100,0)):
            result=model.experiment([1]*6,rate=rate,steps=10,repeats=2)
            self.assertEqual(result[2]["first_topics"],result[target]["first_topics"])
        drop, likes, wins, n = model.paired_comparison(runs[::-1])
        self.assertEqual((round(drop,2),round(likes,2),wins,n),(42.70,-18.47,20,20))

    def test_quiz_and_review(self):
        self.like()
        self.lab.get("/lab")
        self.lab.post("/quiz",dict(q0=1,q1=1,q2=2))
        html = self.lab.get("/learning.html")[0]
        for expected in ("2 / 3","再想一想","100% 探索","42.70","18.47","初次预测"):
            self.assertIn(expected, html)
        self.assertNotIn('type="radio"', html)
        self.lab.post("/quiz",dict(q0=1,q1=0,q2=2))
        self.assertIn("3 / 3", self.lab.get("/report")[0])
        self.lab.post("/reset",{})
        self.assertIsNone(self.lab.answers)

    def test_invalid_quiz(self):
        with self.assertRaises(ValueError):
            self.lab.post("/quiz",dict(q0=9,q1=1,q2=1))
        self.assertIsNone(self.lab.answers)

    def test_recent_window(self):
        for _ in range(54):
            self.lab.feed.react(0,'skip')
        self.assertIn('最近 50 条', self.lab.get('/report')[0])

    def test_artwork(self):
        for name in self.lab.names:
            self.assertTrue(ElementTree.fromstring(poster(name,0)).tag.endswith("svg"))
