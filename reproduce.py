"""Generate new evidence in results/ without overwriting the submitted records."""

import csv
from pathlib import Path
from statistics import mean
import model
import storage
import views


def generate(out):
    out.mkdir(parents=True, exist_ok=True)
    names = list(storage.catalogue())
    feed = model.Feed(len(names))
    feed.react(0, "like")
    (out / "profile.svg").write_text(views.profile(feed, names, 0), encoding="utf8")
    rows = model.experiment([1] * len(names))
    (out / "chart.svg").write_text(views.chart(rows), encoding="utf8")
    (out / "results.csv").write_text(storage.export(rows), encoding="utf8")
    with (out / "sweep.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "explore_pct",
                "mean_score",
                "sample_sd",
                "mean_like_pct",
                "mean_topics",
                "lower_than_interest_out_of_20",
                "paired_mean_drop",
            ]
        )
        for rate in (0, 10, 30, 50, 75, 100):
            runs = model.experiment([1] * len(names), rate=rate)
            _, score, sd, likes, coverage = model.summary(runs)[2]
            delta = [a["score"] - b["score"] for a, b in zip(runs[1::3], runs[2::3])]
            writer.writerow(
                [
                    rate,
                    score,
                    sd,
                    likes,
                    coverage,
                    sum(d > 0 for d in delta),
                    mean(delta),
                ]
            )
    for row in model.summary(rows):
        print(row)


if __name__ == "__main__":
    generate(Path(__file__).resolve().parent / "results")
