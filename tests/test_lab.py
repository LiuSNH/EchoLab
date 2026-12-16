import csv
import tempfile
import unittest
from pathlib import Path
from main import Lab
import model as m
import storage as s


class Checks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "state.json"
        self.lab = Lab(self.path)

    def test_empty(self):
        self.assertIsNone(m.concentration([], 6))

    def test_uniform(self):
        self.assertAlmostEqual(m.concentration(list(range(6)), 6), 0)

    def test_one(self):
        self.assertEqual(m.concentration([1] * 50, 6), 100)

    def test_two_of_four(self):
        self.assertAlmostEqual(m.concentration([0, 1], 4), 50)

    def test_floor(self):
        w = [1]
        m.update(w, 0, "less")
        self.assertEqual(w, [1])

    def test_like_restore(self):
        self.lab.post("/act", dict(v="0", action="like"))
        self.assertEqual(Lab(self.path).feed.weights, [1, 1, 1, 4, 1, 1])

    def test_stale(self):
        self.lab.post("/rate", dict(rate="50"))
        with self.assertRaises(ValueError):
            self.lab.post("/act", dict(v="0", action="like"))

    def test_bad_action(self):
        with self.assertRaises(ValueError):
            self.lab.post("/act", dict(v="0", action="bad"))
        self.assertFalse(self.path.exists())

    def test_bad_catalogue(self):
        self.path.write_text("{}")
        with self.assertRaises(ValueError):
            s.catalogue(self.path)

    def test_corrupt_history(self):
        self.path.write_text("{")
        with self.assertRaises(ValueError):
            Lab(self.path)

    def test_mix(self):
        self.assertEqual(m.probabilities([3, 1], "Explore", 0.5), [0.625, 0.375])

    def test_invalid(self):
        for key, val in [
            ("steps", -1),
            ("steps", 1001),
            ("rate", 101),
            ("rate", "x"),
            ("favorite", 6),
            ("repeats", 1),
            ("seed", -1),
        ]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                m.experiment([1] * 6, **{key: val})

    def test_endpoints(self):
        for rate, idx in [(0, 1), (100, 0)]:
            rows = m.experiment([1] * 6, rate=rate, repeats=2)
            for k in ("trace", "score", "like_pct", "coverage"):
                self.assertEqual(rows[2][k], rows[idx][k])

    def test_replay(self):
        w = [1] * 6
        self.assertEqual(m.experiment(w), m.experiment(w))
        self.assertEqual(w, [1] * 6)

    def test_limits(self):
        for n in (10, 1000):
            r = m.experiment([1] * 6, steps=n, repeats=2)
            self.assertEqual(r[0]["trace"][-1][0], n)
            self.assertEqual(len(list(csv.DictReader(s.export(r).splitlines()))), 6)

    def test_reset(self):
        self.lab.post("/act", dict(v="0", action="like"))
        self.lab.post("/reset", {})
        self.assertEqual(Lab(self.path).feed.history, [])

    def test_missing_export(self):
        with self.assertRaises(LookupError):
            self.lab.get("/results.csv")

    def test_skip(self):
        self.lab.feed.react(0, "skip")
        self.assertEqual(self.lab.feed.weights, [1] * 6)
