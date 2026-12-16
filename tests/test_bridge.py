from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from main import Lab
import model
import rednote as rn


class BridgeTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.lab = Lab(Path(tmp.name)/'session.json')
        self.book = self.lab.notebook
        self.args = dict(source='rednote', favorite='0', steps='30', repeats='2',
                         seed='42', rate='30', v='0')

    def test_sources_balanced(self):
        self.book.rows = [('收藏','学习')]*9 + [('点赞','娱乐')] + [('发现页','生活')]*20
        p = rn.interest_profile(self.book)
        self.assertEqual(p['total'], 10)
        self.assertEqual(p['weights'], [6,1,1,1,1,1,1,6,1,1])

    def test_single_record(self):
        self.book.rows = [('浏览记录','其他')]
        p = rn.interest_profile(self.book)
        self.assertEqual(p['top'],9)
        self.assertEqual(p['weights'],[1]*9+[11])

    def test_missing_or_exposure_only(self):
        for rows in [[], [('发现页','学习')]]:
            self.book.rows = rows
            self.assertIsNone(rn.interest_profile(self.book))
            with self.assertRaises(ValueError):
                self.lab.post('/run',self.args)

    def test_stale_profile(self):
        self.book.rows = [('收藏','学习')]
        self.lab.get('/lab')
        old = self.lab.rows
        with self.assertRaises(ValueError):
            self.lab.post('/run',dict(self.args,v='77'))
        self.assertIs(self.lab.rows,old)

    def test_ten_categories_and_exports(self):
        self.book.rows = [('点赞','其他')]
        self.lab.post('/run',dict(self.args,favorite=9))
        self.assertEqual(len(self.lab.rows),6)
        self.assertTrue(all(len(r['counts'])==10 for r in self.lab.rows))
        self.assertEqual(model.summary(self.lab.rows)[0][1],float(self.lab.rows[0]['equal_scores'].split()[0]))
        for path in ['/lab','/report','/learning.html','/results.csv','/chart.svg']:
            self.assertIn('其他',self.lab.get(path)[0])
        self.assertFalse(self.lab.path.exists())
        self.lab.post('/rednote',dict(action='clear',v='0',confirm='yes'))
        self.assertFalse(self.lab.rows)
        self.assertNotIn('小红书画像',self.lab.get('/learning.html')[0])

    def test_equal_control_and_switch_back(self):
        self.lab.post('/run',dict(self.args,source='equal10'))
        self.assertEqual(self.lab.rows[0]['start'],'2 2 2 2 2 2 2 2 2 2')
        self.lab.post('/run',dict(self.args,source='equal'))
        self.assertEqual(self.lab.rows[0]['start'],'1 1 1 1 1 1')
