"""One shared recommendation model for the live feed and controlled replay."""

from collections import Counter
from dataclasses import dataclass, field
from math import log2
from random import Random
from statistics import mean, stdev

POLICIES = ("Random", "Interest", "Explore")


def integer(value, low, high, label):
    if (
        isinstance(value, bool)
        or not str(value).isascii()
        or not str(value).isdigit()
        or len(str(value)) > 10
    ):
        raise ValueError(f"{label} must be an integer ({low}–{high}).")
    number = int(value)
    if not low <= number <= high:
        raise ValueError(f"{label} must be between {low} and {high}.")
    return number


def concentration(items, k):
    """Empty history has no score. Normalize by the whole catalogue."""
    if not items:
        return None
    counts = Counter(items)
    if k < 2 or len(counts) > k:
        raise ValueError("Invalid category count")
    shares = (n / len(items) for n in counts.values())
    return max(0.0, 100 * (1 + sum(p * log2(p) for p in shares) / log2(k)))


def probabilities(weights, policy, rate):
    if policy not in POLICIES or not 0 <= rate <= 1 or not weights or min(weights) <= 0:
        raise ValueError("Invalid policy, exploration rate or weights")
    mix = {"Random": 1.0, "Interest": 0.0, "Explore": rate}[policy]
    total = sum(weights)
    return [(1 - mix) * w / total + mix / len(weights) for w in weights]


def choose(probs, u):
    for i, p in enumerate(probs):
        u -= p
        if u < 0:
            return i
    return len(probs) - 1  # floating-point residue


def update(weights, i, action):
    if action not in ("like", "skip", "less"):
        raise ValueError("Unknown feedback")
    weights[i] = max(1, weights[i] + {"like": 3, "skip": 0, "less": -2}[action])


@dataclass
class Feed:
    size: int
    seed: int = 42
    history: list = field(default_factory=list)
    weights: list = field(init=False)

    def __post_init__(self):
        self.weights = [1] * self.size

    def preview(self, rate):
        probs = probabilities(self.weights, "Explore", rate)
        i = choose(probs, Random(self.seed + len(self.history)).random())
        return i, probs[i]

    def react(self, rate, action):
        i, p = self.preview(rate)
        update(self.weights, i, action)
        self.history.append((i, action, p, rate))


def replay(start, favorite, steps, seed, rate, policy):
    """Two common draws per round keep the three branches paired."""
    rng = Random(seed)
    weights = start.copy()
    shown, likes, trace = [], 0, []
    for t in range(1, steps + 1):
        i = choose(probabilities(weights, policy, rate), rng.random())
        liked = rng.random() < (0.85 if i == favorite else 0.12)
        update(weights, i, "like" if liked else "skip")
        shown.append(i)
        likes += liked
        if t % 10 == 0 or t == steps:
            trace.append((t, concentration(shown[-50:], len(start))))
    counts = Counter(shown)
    return dict(
        policy=policy,
        seed=seed,
        steps=steps,
        rate=rate,
        favorite=favorite,
        start=" ".join(map(str, start)),
        score=concentration(shown, len(start)),
        like_pct=100 * likes / steps,
        coverage=len(set(shown)),
        trace=trace,
        first_topics=shown[:30],
        counts=[counts[i] for i in range(len(start))],
    )


def experiment(start, favorite=0, steps=300, seed=42, rate=30, repeats=20):
    n = integer(steps, 10, 1000, "Rounds")
    first = integer(seed, 0, 999999, "Seed")
    f = integer(favorite, 0, len(start) - 1, "Topic")
    e = integer(rate, 0, 100, "Exploration") / 100
    count = integer(repeats, 2, 30, "Repeats")
    return [
        replay(start, f, n, s, e, p)
        for s in range(first, first + count)
        for p in POLICIES
    ]


def summary(rows):
    result = []
    for policy in POLICIES:
        group = [r for r in rows if r["policy"] == policy]
        scores = [r["score"] for r in group]
        result.append(
            (
                policy,
                mean(scores),
                stdev(scores),
                mean(r["like_pct"] for r in group),
                mean(r["coverage"] for r in group),
            )
        )
    return result


def feedback_effect(feed, rate):
    """Reconstruct the last rating before/after pair at a constant exploration rate."""
    if not feed.history:
        return None
    original = Feed(feed.size, seed=feed.seed)
    for _, action, _, earlier_rate in feed.history[:-1]:
        original.react(earlier_rate, action)
    index, action, before, previous = feed.history[-1]
    after = probabilities(feed.weights, 'Explore', previous)[index]
    now = probabilities(feed.weights, 'Explore', rate)[index]
    return dict(index=index, action=action, before=before, after=after,
                previous=previous, now=now, old_weight=original.weights[index])


def paired_comparison(rows):
    """Compare matched seeds, independent of record ordering."""
    pairs = {}
    for row in rows:
        pairs.setdefault(row['seed'], {})[row['policy']] = row
    changes = [group['Interest']['score'] - group['Explore']['score']
               for group in pairs.values()]
    likes = [group['Explore']['like_pct'] - group['Interest']['like_pct']
             for group in pairs.values()]
    return mean(changes), mean(likes), sum(v > 1e-10 for v in changes), len(changes)
