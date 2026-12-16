import csv
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError
from main import HTTPServer, Handler, Lab


class LocalRun(unittest.TestCase):
    def test_browser_routes(self):
        with tempfile.TemporaryDirectory() as tmp, HTTPServer(
            ("127.0.0.1", 0), Handler
        ) as server:
            server.lab = Lab(Path(tmp) / "history.json")
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            self.addCleanup(thread.join)
            self.addCleanup(server.shutdown)

            def visit(path, form=None):
                data = urlencode(form).encode() if form else None
                with urlopen(
                    f"http://127.0.0.1:{server.server_port}" + path, data, timeout=10
                ) as resp:
                    return resp.read().decode()

            self.assertIn("Design", visit("/"))
            self.assertIn("44.4%", visit("/act", dict(v=0, action="like")))
            self.assertIn("Rated: 1", visit("/profile.svg"))
            visit("/reset", dict(confirm=1))
            args = dict(favorite=0, steps=300, seed=42, rate=30, repeats=20)
            self.assertIn("32.45", visit("/run", args))
            self.assertIn("75.15", visit("/chart.svg"))
            self.assertEqual(
                len(list(csv.DictReader(visit("/results.csv").splitlines()))), 60
            )
            with self.assertRaises(HTTPError) as error:
                visit("/run", dict(args, steps=-1))
            self.assertEqual(error.exception.code, 400)
            self.assertIn("32.45", visit("/lab"))
