"""Compare two equivalent entropy implementations on a fixed synthetic input."""

from math import isclose, log2
from random import Random
from statistics import median
from timeit import repeat
import platform
from model import concentration


def baseline(items, k):
    if not items:
        return None
    shares = [items.count(i) / len(items) for i in range(k)]
    return max(0.0, 100 * (1 + sum(p * log2(p) for p in shares if p) / log2(k)))


if __name__ == "__main__":
    rng = Random(42)
    items = rng.choices(range(6), weights=[10, 1, 1, 1, 1, 1], k=1000)
    print(platform.system(), platform.machine(), platform.python_version())
    print(
        "1000 labels, six topics, seed 42. Seven batches of 500 calls. Times in ms per batch."
    )
    assert isclose(baseline(items, 6), concentration(items, 6), abs_tol=1e-10)
    for func in (baseline, concentration):
        times = [1000 * t for t in repeat(lambda: func(items, 6), repeat=7, number=500)]
        print(
            func.__name__,
            "score",
            func(items, 6),
            "median",
            round(median(times), 3),
            "batches",
            [round(t, 3) for t in times],
        )
