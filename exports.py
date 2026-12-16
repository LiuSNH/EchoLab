"""Server-rendered controls and self-contained SVG evidence charts."""

from html import escape as esc
from collections import Counter
from model import concentration, probabilities, summary

INK = "#172948"
COLORS = ["#5371d9", "#d25836", "#008577"]


def text(x, y, s, size=18, color=INK, anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}">{esc(str(s))}</text>'


def svg(body, height):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 {height}" width="980" height="{height}" font-family="Helvetica, Arial, sans-serif"><rect width="980" height="{height}" fill="#ffffff"/>{body}</svg>'


def profile(feed, names, rate):
    seen = [i for i, *_ in feed.history[-50:]]
    counts = Counter(seen)
    score = concentration(seen, len(names))
    label = "No observations" if score is None else f"{score:.1f} / 100"
    body = text(26, 42, "Exposure and the next recommendation", 26) + text(
        26,
        78,
        f"Concentration: {label}     |     Rated: {len(seen)} (last 50)     |     Topics: {len(counts)}/{len(names)}",
    )
    body += (
        text(26, 122, "Topic")
        + text(200, 122, "Observed share")
        + text(590, 122, "Next draw probability")
    )
    for i, (name, p) in enumerate(
        zip(names, probabilities(feed.weights, "Explore", rate))
    ):
        y = 166 + i * 44
        body += text(26, y, name[:16])
        for x, v, c in [
            (200, counts[i] / max(1, len(seen)), COLORS[0]),
            (590, p, COLORS[2]),
        ]:
            body += f'<rect x="{x}" y="{y-15}" width="265" height="15" fill="#ecf1f6"/><rect x="{x}" y="{y-15}" width="{265*v}" height="15" fill="{c}"/>'
            body += text(x + 277, y, f"{v:.1%}")
    return svg(body, y + 35)


def chart(rows):
    n = rows[0]["steps"]
    body = text(26, 40, "Concentration over time", 25) + text(
        26,
        72,
        f'First paired run (seed {rows[0]["seed"]})   /   Last 50 exposures   /   Higher means less variety',
        17,
    )
    for t in range(0, 101, 25):
        y = 335 - 2 * t
        body += f'<path d="M70 {y}H940" stroke="#dbe2ec"/>' + text(
            55, y + 6, t, 16, anchor="end"
        )
    for i, r in enumerate(rows[:3]):
        pts = " ".join(f"{70+870*t/n:.1f},{335-2*v:.2f}" for t, v in r["trace"])
        body += f'<polyline points="{pts}" stroke="{COLORS[i]}" stroke-width="3" stroke-dasharray="{["3 4","10 4","none"][i]}" fill="none"/>'
        body += text(72 + i * 270, 110, r["policy"], 18, COLORS[i])
        body += f'<circle cx="940" cy="{335-2*r["trace"][-1][1]}" r="4" fill="{COLORS[i]}"/>'
    for j in range(6):
        body += text(70 + j * 174, 360, round(n * j / 5), 16, anchor="middle")
    body += text(500, 389, "Round", 17, anchor="middle")
    body += text(
        26,
        439,
        f'Whole runs   /   {len(rows)//3} seeds   /   Exploration {rows[0]["rate"]:.0%}',
        23,
    )
    for x, s in zip(
        [26, 228, 420, 594, 784],
        ["Policy", "Mean score", "Score SD", "Likes", "Mean topics"],
    ):
        body += text(x, 482, s)
    for j, (p, m, sd, l, c) in enumerate(summary(rows)):
        for x, s in zip(
            [26, 228, 420, 594, 784],
            [p, f"{m:.2f}", f"{sd:.2f}", f"{l:.2f}%", f"{c:.2f}"],
        ):
            body += text(x, 522 + j * 39, s, 21, COLORS[j])
    if "origin" in rows[0]:
        r = rows[0]
        body += text(26, 648, f'{r["origin"]} / {r["topics"].split(" / ")[r["favorite"]]} / {r["topics"]}', 16)
        return svg(body, 680)
    return svg(body, 630)

