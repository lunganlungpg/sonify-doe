"""Three faults of a field layout as numbers, and their size among random layouts."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Diagnosis:
    """What the sound is made of. `efficiency` and `evenness` are best at 1, `clumping` at 0 or below."""

    efficiency: float
    clumping: float
    evenness: float
    neighbours_alike: float
    treatments: int


def codes(grid) -> tuple[np.ndarray, list]:
    """Integer codes of a rectangular layout and the treatment labels.

    Empty cells ("", None or NaN) are places without a plot. They get the code -1.
    """
    g = np.asarray(grid, dtype=object)
    if g.ndim != 2 or min(g.shape) < 2:
        raise ValueError("a layout needs at least two rows and two columns")
    text = [["" if x is None or x != x else str(x).strip() for x in row] for row in g]
    labels = sorted({x for row in text for x in row if x})
    if len(labels) < 2:
        raise ValueError("a layout needs at least two treatments")
    index = {t: i for i, t in enumerate(labels)}
    index[""] = -1
    return np.array([[index[x] for x in row] for row in text]), labels


def _dummies(x, n):
    return (x[:, None] == np.arange(n)).astype(float)


def efficiency(g: np.ndarray) -> float:
    """Average efficiency factor of the treatments after removing rows and columns.

    1: rows and columns take nothing away. 0: some comparison is lost completely.
    """
    rows, cols = np.indices(g.shape)
    X = _dummies(g.ravel(), g.max() + 1)
    Z = np.hstack([_dummies(rows.ravel(), g.shape[0]), _dummies(cols.ravel(), g.shape[1])])
    there = g.ravel() >= 0
    X, Z = X[there], Z[there]
    X = X / np.sqrt(X.sum(0))
    Q = np.linalg.svd(Z, full_matrices=False)
    U = Q[0][:, Q[1] > 1e-9]
    M = X - U @ (U.T @ X)
    e = np.linalg.eigvalsh(M.T @ M)[1:]  # one eigenvalue is 0 for the overall mean
    return 0.0 if e[0] < 1e-9 else float(len(e) / np.sum(1 / e))


def _joins(g):
    a = np.concatenate([g[:, :-1].ravel(), g[:-1].ravel()])
    b = np.concatenate([g[:, 1:].ravel(), g[1:].ravel()])
    both = (a >= 0) & (b >= 0)
    return a[both], b[both]


def clumping(g: np.ndarray) -> float:
    """Moran's I of the treatment indicators, averaged with their variances as weights.

    Treatments are names, so Moran's I of the codes would mean nothing. Over the indicators it
    reduces to the share of neighbouring plots with the same treatment, on a scale where 1 is
    'always alike'. A random layout of n plots has expectation -1/(n - 1).
    """
    a, b = _joins(g)
    v = g.max() + 1
    if not len(a):
        return 0.0
    p = np.bincount(g[g >= 0], minlength=v) / (g >= 0).sum()
    total = 0.0
    for t in range(v):
        za, zb = (a == t) - p[t], (b == t) - p[t]
        total += np.mean(za * zb)
    return float(total / np.sum(p * (1 - p)))


def evenness(g: np.ndarray) -> float:
    """Entropy of the unlike neighbour pairs, divided by its maximum. 1: every pair equally often."""
    a, b = _joins(g)
    v = g.max() + 1
    keep = a != b
    if not keep.any():
        return 0.0
    if v == 2:
        return 1.0
    pair = np.minimum(a, b)[keep] * v + np.maximum(a, b)[keep]
    q = np.bincount(pair)
    q = q[q > 0] / keep.sum()
    return float(-(q * np.log(q)).sum() / np.log(v * (v - 1) / 2))


def diagnose(grid) -> Diagnosis:
    g, labels = codes(grid)
    a, b = _joins(g)
    return Diagnosis(efficiency(g), clumping(g), evenness(g), float(np.mean(a == b)), len(labels))


def compare_with_random(grid, draws: int = 499, rng=None) -> dict[str, float]:
    """Share of completely random layouts of the same treatments that are at least as good."""
    rng = np.random.default_rng(rng)
    g, _ = codes(grid)
    own = (efficiency(g), -clumping(g), evenness(g))
    count = np.zeros(3)
    for _ in range(draws):
        h = g.copy()
        h[g >= 0] = rng.permutation(g[g >= 0])  # empty places stay empty
        count += np.array([efficiency(h), -clumping(h), evenness(h)]) >= np.array(own) - 1e-12
    share = (count + 1) / (draws + 1)
    return dict(zip(("efficiency", "clumping", "evenness"), map(float, share)))


def column_correlations(X) -> np.ndarray:
    """Absolute correlations between the columns of a design matrix. 1: the two are aliased."""
    X = np.asarray(X, float)
    X = X - X.mean(0)
    s = np.sqrt((X**2).sum(0))
    if (s < 1e-12).any():
        raise ValueError("a constant column cannot be compared")
    return np.abs((X / s).T @ (X / s)).clip(0, 1)
