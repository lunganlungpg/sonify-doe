"""Layouts to listen to."""

import numpy as np

NAMES = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _named(g):
    return np.array([[NAMES[t] for t in row] for row in g])


def latin_square(n: int, rng=None) -> np.ndarray:
    """Cyclic square with rows, columns and letters in random order."""
    rng = np.random.default_rng(rng)
    g = np.add.outer(np.arange(n), np.arange(n)) % n
    return _named(rng.permutation(n)[g[rng.permutation(n)][:, rng.permutation(n)]])


def blocks(n: int, reps: int | None = None, rng=None) -> np.ndarray:
    """Randomised complete blocks, one block per row."""
    rng = np.random.default_rng(rng)
    return _named([rng.permutation(n) for _ in range(reps or n)])


def random_layout(n: int, reps: int | None = None, rng=None) -> np.ndarray:
    rng = np.random.default_rng(rng)
    r = reps or n
    return _named(rng.permutation(np.tile(np.arange(n), r)).reshape(r, n))


def diagonal(n: int) -> np.ndarray:
    """Systematic cyclic square: ABCD, BCDA, ... Not randomised."""
    return _named(np.add.outer(np.arange(n), np.arange(n)) % n)


def clustered(n: int) -> np.ndarray:
    """All plots of a treatment together, two rows by n/2 columns (or one row if n is odd)."""
    if n % 2:
        return _named(np.tile(np.arange(n)[:, None], (1, n)))
    g = np.empty((n, n), int)
    for t in range(n):
        r, c = divmod(t, 2)
        g[2 * r : 2 * r + 2, c * n // 2 : (c + 1) * n // 2] = t
    return _named(g)
