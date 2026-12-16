"""Run a single-user offline classroom app with Python 3.10+."""

import argparse
import webbrowser
from copy import deepcopy
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
import model
import storage
import views
import rednote
import rednote_view


class Lab:
    def __init__(self, path):
        self.notebook = rednote.Notebook()
        self.data = storage.catalogue()
        self.names = list(self.data)
        self.path = path
        self.feed = storage.restore(path, self.names)
        self.rows = []
        self.rate = self.version = 0
        self.source = 'equal'
        self.answers = None
        self.prediction = None

    def post(self, path, form):
        if path == "/rednote":
            self.notebook.apply(form)
            if self.source == 'rednote' and form.get('action') != 'source':
                self.rows, self.source = [], 'equal' 
            return "/rednote"
        if path == "/quiz":
            self.answers = [model.integer(form[f"q{i}"], 0, len(q[1])-1, "Choice")
                            for i,q in enumerate(views.QUIZ)]
            return "/report"
        if path == "/run":
            source = form.get("source", "live")
            if source not in ("equal", "live", "rednote", "equal10"):
                raise ValueError("Unknown starting profile")
            start = self.feed.weights if source == "live" else [1]*len(self.names)
            if source == "rednote":
                profile = rednote.interest_profile(self.notebook)
                if not profile or form.get("v") != str(self.notebook.version):
                    raise ValueError("画像为空或已更新，请回到小红书观察重新生成。")
                start = profile["weights"]
            elif source == "equal10":
                start = [2]*len(rednote.TOPICS)
            params = {k: form[k] for k in ("favorite", "steps", "seed", "rate", "repeats")}
            rows = model.experiment(start, **params)
            if source in ("rednote", "equal10"):
                for row in rows:
                    row.update(origin=source, topics=" / ".join(rednote.TOPICS))
            if source == "rednote":
                baseline = model.experiment([2]*len(rednote.TOPICS), **params)
                scores = " ".join(str(x[1]) for x in model.summary(baseline))
                for row in rows:
                    row['equal_scores'] = scores
            self.rows = rows
            self.source = source
            return "/lab"
        if path == "/rate":
            self.rate = model.integer(form["rate"], 0, 100, "Exploration")
        elif path == "/undo":
            if form["v"] != str(self.version) or not self.feed.history:
                raise ValueError("No current action to undo.")
            previous = model.Feed(len(self.names))
            for _, action, _, rate in self.feed.history[:-1]:
                previous.react(rate,action)
            storage.save(self.path,self.names,previous)
            self.feed = previous
            if not previous.history:
                self.prediction = None
        elif path in ("/act", "/reset"):
            candidate = model.Feed(len(self.names))
            if path == "/act":
                if form["v"] != str(self.version):
                    raise ValueError("This card changed. Reload the feed.")
                candidate = deepcopy(self.feed)
                candidate.react(self.rate / 100, form["action"])
            storage.save(self.path, self.names, candidate)
            if path == "/reset":
                self.prediction = None
            elif not self.feed.history and form["action"] == "like" and form.get("prediction") in ("yes", "maybe"):
                self.prediction = form["prediction"]
            self.feed = candidate
            if path == "/reset":
                self.rows, self.rate, self.answers = [], 0, None
        else:
            raise ValueError("Unknown action")
        self.version += 1
        return "/"

    def get(self, path):
        if path == "/rednote":
            return rednote_view.page(self.notebook), "text/html"
        if path == "/rednote-template.csv":
            return rednote.encode_csv([]), "text/csv"
        if path == "/rednote.csv" and self.notebook.rows:
            return rednote.encode_csv(self.notebook.rows), "text/csv"
        if path == "/":
            return (
                views.feed_page(self.feed, self.data, self.rate, self.version, self.prediction),
                "text/html",
            )
        if path == "/lab":
            if not self.rows:
                self.rows = model.experiment([1]*len(self.names))
                self.source = "equal"
            return views.lab_page(self.names, self.rows, self.source, self.notebook), "text/html"
        if path in ("/report","/learning.html"):
            return views.report_page(self.names,self.feed,self.rows,self.answers,
                                     offline=path=="/learning.html", prediction=self.prediction), "text/html"
        if path == "/profile.svg":
            return (
                views.profile(self.feed, self.names, self.rate / 100),
                "image/svg+xml",
            )
        if self.rows and path == "/results.csv":
            return storage.export(self.rows), "text/csv"
        if self.rows and path == "/chart.svg":
            return views.chart(self.rows), "image/svg+xml"
        raise LookupError("Run an experiment first or return to the feed.")


class Handler(BaseHTTPRequestHandler):
    def send_body(self, status, body, mime="text/html"):
        payload = body.encode("utf8")
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        if mime in ("text/csv", "image/svg+xml") or self.path == "/learning.html":
            self.send_header(
                "Content-Disposition", 'attachment; filename="' + self.path[1:] + '"'
            )
        self.end_headers()
        self.wfile.write(payload)

    def problem(self, status, message):
        self.send_body(
            status,
            views.page(
                "<h1>请检查输入</h1>"
                + views.esc(str(message))
                + '<p><a href="/">返回信息流</a> · <a href="/lab">返回实验室</a></p>'
            ),
        )

    def do_GET(self):
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
            self.problem(400, "请使用终端显示的本机地址。")
            return
        try:
            self.send_body(200, *self.server.lab.get(self.path))
        except LookupError as exc:
            self.problem(404, exc)

    def do_POST(self):
        try:
            host = f"127.0.0.1:{self.server.server_port}"
            if (
                self.headers.get("Host") != host
                or self.headers.get("Origin", "http://" + host) != "http://" + host
            ):
                raise ValueError("Open the local address printed by the program.")
            limit = 3 * rednote.MAX_BYTES + 512 if self.path == "/rednote" else 4096
            length = model.integer(
                self.headers.get("Content-Length"), 1, limit, "Request size"
            )
            fields = parse_qs(
                self.rfile.read(length).decode(), strict_parsing=True, max_num_fields=10
            )
            dest = self.server.lab.post(self.path, {k: v[0] for k, v in fields.items()})
        except (KeyError, ValueError, OSError) as exc:
            if self.path == "/rednote":
                self.send_body(400, str(exc), "text/plain")
            else:
                self.problem(400, exc)
            return
        self.send_response(303)
        self.send_header("Location", dest)
        self.end_headers()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    try:
        with HTTPServer(("127.0.0.1", args.port), Handler) as server:
            server.lab = Lab(storage.ROOT / "data/session.json")
            url = f"http://127.0.0.1:{server.server_port}/rednote"
            print("EchoLab:", url, "  Ctrl+C to stop", flush=True)
            if not args.no_browser:
                webbrowser.open(url)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, OverflowError) as exc:
        parser.exit(
            1,
            f"Cannot start EchoLab: {exc}\nCheck samples/topics.json, data/session.json and port.\n",
        )


if __name__ == "__main__":
    main()
