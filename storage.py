import csv
import io
import json
from pathlib import Path
from model import Feed, integer

ROOT = Path(__file__).resolve().parent


def catalogue(path=ROOT / "samples/topics.json"):
    data = json.loads(path.read_text(encoding="utf8"))
    if (
        not isinstance(data, dict)
        or not 2 <= len(data) <= 12
        or not all(
            k.strip()
            and isinstance(v, list)
            and v
            and all(isinstance(x, str) and x.strip() for x in v)
            for k, v in data.items()
        )
    ):
        raise ValueError("Provide 2–12 named topics with nonempty title lists.")
    return data


def restore(path, names):
    feed = Feed(len(names))
    if path.exists():
        obj = json.loads(path.read_text(encoding="utf8"))
        if (
            not isinstance(obj, dict)
            or obj.get("topics") != names
            or not isinstance(obj.get("events"), list)
        ):
            raise ValueError(
                "Saved topics changed or history is invalid. Back up and move the session file."
            )
        for event in obj["events"]:
            if not isinstance(event, list) or len(event) != 2:
                raise ValueError("Invalid saved event")
            rate, action = event
            feed.react(integer(rate, 0, 100, "Rate") / 100, action)
    return feed


def save(path, names, feed):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    events = [[round(rate * 100), a] for _, a, _, rate in feed.history]
    temp.write_text(json.dumps(dict(topics=names, events=events)), encoding="utf8")
    temp.replace(path)


def export(rows):
    out = io.StringIO()
    keys = [k for k in rows[0] if k != "trace"] + ["rolling_50"]
    writer = csv.DictWriter(out, fieldnames=keys)
    writer.writeheader()
    for row in rows:
        data = row.copy()
        data["rolling_50"] = json.dumps(data.pop("trace"))
        writer.writerow(data)
    return out.getvalue()
