"""Replay T01–T12 in temporary state. Print a Markdown record for each run."""
from pathlib import Path
from tempfile import TemporaryDirectory
import platform
import model
import rednote
from main import Lab

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "docs/evidence/testing"


def record(number, given, expected, actual):
    feature = ["Observation", "Feed", "Experiment", "Quiz/report"][(number-1)//3]
    kind = ["Normal Input", "Boundary Case", "Invalid Input"][(number-1)%3]
    status = "PASS" if actual == expected else "FAIL"
    print(f"| T{number:02} | {feature} | {kind} | {given} | {expected} | {actual} | {status} |")
    if actual != expected:
        raise AssertionError(f"T{number:02} failed")


def reject(lab, path, form):
    try:
        lab.post(path, form)
    except ValueError as error:
        return type(error).__name__
    return "Accepted"


def run(folder):
    print("# EchoLab test record\n")
    print(f"Python {platform.python_version()}. Run `python3 -B verify_cases.py` at the repository root.")
    print("Direct Python calls with temporary state. Quiz choices are one-based except for the raw invalid field in T12.\n")
    print("| ID | Feature | Type | Input | Expected | Actual | Result |")
    print("|---|---|---|---|---|---|---|")
    lab = Lab(folder / 'session.json')
    sample = (ROOT / "samples/demo.csv").read_text(encoding="utf-8-sig")
    lab.post("/rednote", dict(action="import", v="0", csv=sample))
    book = lab.notebook
    shares = [rednote.describe(book.items(s))["shares"][0] for s in ("发现页", "浏览记录")]
    record(1, "demo.csv, Study in Discover and History", "40 rows, 20.0% / 70.0%",
           f"{len(book.rows)} rows, {shares[0]:.1f}% / {shares[1]:.1f}%")
    data = rednote.encode_csv([("发现页", "学习")]*3000)
    record(2, "3,000 valid CSV rows", 3000, len(rednote.parse_csv(data)))
    before = book.rows.copy()
    bad = (EVIDENCE / 'invalid-topic.csv').read_text(encoding='utf-8-sig')
    error = reject(lab, "/rednote", dict(action="import", v=str(book.version), csv=bad, replace="yes"))
    record(3, "Unknown topic on line 3", "ValueError, unchanged=True",
           f"{error}, unchanged={book.rows == before}")

    lab.post("/act", dict(action="like", v="0", prediction="maybe"))
    page = lab.get("/")[0]
    record(4, "One Design Like at 0% exploration", "4, 16.7% → 44.4%",
           f"{lab.feed.weights[3]}, " + ("16.7% → 44.4%" if "16.7% → 44.4%" in page else "display mismatch"))
    weights = [1]
    model.update(weights, 0, "less")
    record(5, "Less at weight 1", 1, weights[0])
    fresh = Lab(folder / "fresh.json")
    error = reject(fresh, "/act", dict(v="0", action="bad"))
    record(6, "action=bad", "ValueError, saved=False", f"{error}, saved={fresh.path.exists()}")

    args = dict(source="equal", favorite=0, steps=300, seed=42, rate=30, repeats=20)
    lab.post("/run", args)
    record(7, "3 policies × 20 seeds (42–61) × 300 rounds, Science, 30%", (60, 18000),
           (len(lab.rows), sum(sum(row["counts"]) for row in lab.rows)))
    matches = []
    for rate, target in [(0, 1), (100, 0)]:
        rows = model.experiment([1]*6, rate=rate)
        keys = ("counts", "first_topics", "trace", "score", "like_pct", "coverage")
        matches.append(sum(all(rows[i+2][k] == rows[i+target][k] for k in keys)
                           for i in range(0, len(rows), 3)))
    record(8, "0% vs Interest, 100% vs Random (20 paired seeds each)", [20, 20], matches)
    old = lab.get("/results.csv")[0]
    error = reject(lab, "/run", dict(args, steps=-1))
    record(9, "steps=-1", "ValueError, CSV unchanged=True",
           f"{error}, CSV unchanged={old == lab.get('/results.csv')[0]}")
    for n, choice, grade in [(10, 2, 2), (11, 1, 3)]:
        lab.post("/quiz", dict(q0=1, q1=choice-1, q2=2))
        scores = [next((i for i in range(4) if f"{i} / 3" in lab.get(path)[0]), None)
                  for path in ["/report", "/learning.html"]]
        record(n, f"Choices 2, {choice}, 3 (web and offline scores out of 3)", [grade]*2, scores)
    error = reject(fresh, "/quiz", dict(q0=9, q1=1, q2=1))
    record(12, "q0=9 outside 0–2", "ValueError, answers=None", f"{error}, answers={fresh.answers}")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        run(Path(directory))
