"""No actual social account or personal records are used in these tests."""
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import main
import rednote as r

ROWS = [('发现页', '学习'), ('发现页', '旅行'), ('收藏', '学习')]


class ObservationTests(unittest.TestCase):
    def test_export_import_preserves_order_and_duplicates(self):
        repeated = ROWS + ROWS
        self.assertEqual(r.parse_csv(r.encode_csv(repeated)), repeated)
        self.assertEqual(r.parse_csv('来源,类别\n\n 点赞 , 学习\n'), [('点赞','学习')])

    def test_score_and_missing_values(self):
        self.assertIsNone(r.describe([])["score"])
        self.assertTrue(all(x is None for x in r.describe([])["shares"]))
        self.assertEqual(r.describe(['运动'])["score"], 100)
        self.assertAlmostEqual(r.describe(r.TOPICS)["score"], 0)

    def test_source_specific_denominators(self):
        book = r.Notebook(rows=ROWS.copy())
        a, b = [r.describe(book.items(s)) for s in r.SOURCES[:2]]
        self.assertEqual((a["n"], b["n"]), (2, 1))
        self.assertIn("高 50.0 个百分点", r.compare(a,b,"收藏"))
        self.assertIn("相同", r.compare(a,a,"收藏"))
        self.assertIsNone(r.compare(a, r.describe([]), "收藏"))

    def test_undo_selected_source(self):
        book = r.Notebook(rows=ROWS.copy())
        book.apply(dict(action="undo", v="0"))
        self.assertEqual(book.rows, [ROWS[0],ROWS[2]])
        book.apply(dict(action="source", source="浏览记录", v="1"))
        self.assertEqual(book.other, "浏览记录")
        with self.assertRaises(ValueError):
            book.apply(dict(action="undo", v="2"))
        book.apply(dict(action="add", topic="科技", v="2"))
        self.assertEqual(book.items('浏览记录'), ['科技'])

    def test_reject_private_columns_and_partial_import(self):
        book = r.Notebook(rows=ROWS.copy())
        for invalid in ('来源,类别,账号\n发现页,美食,test', '来源,类别\n收藏,美食\n点赞,=1+2',
                        '来源,类别\n关注,美妆', '来源,类别\n', '来源,类别\n"发现页,美食',
                        '来源,类别\n发现页,学习,', '来源,类别\n,'):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                book.apply(dict(action='import', v='0', csv=invalid, replace='yes'))
            self.assertEqual(book.rows, ROWS)
            self.assertEqual(book.version, 0)

    def test_version_and_confirmation(self):
        book = r.Notebook(rows=ROWS.copy())
        for action in (dict(action="add", v="1", topic="学习"),
                       dict(action="clear", v="0"),
                       dict(action="import", csv=r.encode_csv(ROWS), v="0")):
            with self.assertRaises(ValueError):
                book.apply(action)
            self.assertEqual(book.rows, ROWS)
        book.apply(dict(action="clear", confirm="yes", v="0"))
        self.assertEqual(book.rows, [])

    def test_file_size_and_number_of_records(self):
        self.assertEqual(len(r.parse_csv(r.encode_csv(ROWS*1000))), r.MAX_ROWS)
        for data in (r.encode_csv(ROWS*1001), 'x' * (r.MAX_BYTES+1)):
            with self.assertRaises(ValueError):
                r.parse_csv(data)

    def test_demo_and_simulation_separate_from_notebook(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'session.json'
            lab = main.Lab(path)
            self.assertIn('虚构示例',lab.get('/rednote')[0])
            self.assertEqual(lab.notebook.rows, [])
            lab.post('/rednote',dict(v='0',action='import',csv=r.encode_csv(ROWS)))
            self.assertFalse(path.exists())
            self.assertEqual(lab.feed.history, [])
            self.assertIn('38.0%', lab.get('/rednote')[0])
            self.assertFalse(main.Lab(path).notebook.rows)
            lab.post('/reset', {})
            self.assertEqual(lab.notebook.rows, ROWS)
            self.assertNotIn("50.0 个百分点",lab.get('/learning.html')[0])

    def test_http_roundtrip_and_invalid_import(self):
        with tempfile.TemporaryDirectory() as tmp, main.HTTPServer(("127.0.0.1", 0), main.Handler) as server:
            server.lab = main.Lab(Path(tmp)/"session.json")
            base = f"http://127.0.0.1:{server.server_port}"
            th = threading.Thread(target=server.serve_forever, daemon=True)
            th.start()
            try:
                def fetch(path, fields=None, headers=None):
                    payload = urlencode(fields).encode() if fields else None
                    with urlopen(Request(base + path, data=payload, headers=headers or {}),timeout=5) as res:
                        self.assertEqual(res.headers['Cache-Control'], 'no-store')
                        return res.read().decode()
                text = r.encode_csv(ROWS*1000)
                self.assertIn('共 3000 条', fetch('/rednote',dict(action='import',v='0',csv=text)))
                self.assertEqual(fetch('/rednote.csv'), text)
                self.assertEqual(fetch('/rednote-template.csv'), r.encode_csv([]))
                with self.assertRaises(HTTPError) as ex:
                    fetch('/rednote',dict(action='import',v='1',csv='bad',replace='yes'))
                self.assertEqual(ex.exception.code, 400)
                self.assertEqual(fetch('/rednote.csv'), text)
                with self.assertRaises(HTTPError):
                    fetch('/rednote',dict(action='clear',v='1',confirm='yes'),{'Origin':'https://example.org'})
                self.assertEqual(fetch('/rednote.csv'), text)
            finally:
                server.shutdown()
                th.join()
