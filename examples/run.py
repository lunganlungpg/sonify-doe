"""Rebuild results/ and assets/: python examples/run.py [--quick]"""

import sys
from pathlib import Path

import figstyle as fs
import matplotlib.pyplot as plt
import numpy as np

import sonifydoe as S

QUICK = "--quick" in sys.argv
DRAWS = 20 if QUICK else 1000
rng = np.random.default_rng(1)

KINDS = {
    "Latin square": lambda n: S.latin_square(n, rng),
    "randomised blocks": lambda n: S.blocks(n, rng=rng),
    "completely random": lambda n: S.random_layout(n, rng=rng),
}
ONE = {"systematic diagonal": S.diagonal, "clustered": S.clustered}


def rough(d, plots):
    return S.roughness(S.drone_partials(d, plots))


def survey():
    """What do ordinary layouts sound like?"""
    rows, keep = [], {}
    for n in (4, 6, 8, 12):
        for kind, make in {**KINDS, **ONE}.items():
            k = DRAWS if kind in KINDS else 1
            d = [S.diagnose(make(n)) for _ in range(k)]
            r = np.array([rough(x, n * n) for x in d])
            keep[n, kind] = r
            rows.append(
                {
                    "size": n,
                    "layout": kind,
                    "efficiency": float(np.mean([x.efficiency for x in d])),
                    "clumping": float(np.mean([x.clumping for x in d])),
                    "evenness": float(np.mean([x.evenness for x in d])),
                    "cents": float(np.mean([1200 * np.log2(S.interval(x.efficiency)) for x in d])),
                    "beats": float(np.mean([S.beat(x.clumping, n * n) for x in d])),
                    "roughness": float(r.mean()),
                }
            )
    fs.table("survey", rows, 3)
    return keep


def separation(keep):
    """Chance that the first kind sounds rougher than the second one, drawn at random."""
    rows = []
    for n in (4, 6, 8, 12):
        for a, b in (
            ("clustered", "completely random"),
            ("completely random", "Latin square"),
            ("completely random", "randomised blocks"),
            ("randomised blocks", "Latin square"),
            ("systematic diagonal", "Latin square"),
        ):
            x, y = keep[n, a][:, None], keep[n, b][None]
            p = float(np.mean((x > y + 1e-9) + 0.5 * (abs(x - y) <= 1e-9)))
            rows.append({"size": n, "rougher": a, "than": b, "probability": p})
    fs.table("separation", rows, 3)


def dose():
    """Push a random 8 x 8 layout towards clusters by swaps, and follow the sound."""
    rows = []
    goal, _ = S.codes(S.clustered(8))
    for share in (0, 0.25, 0.5, 0.75, 1):
        out = []
        for _ in range(DRAWS // 4):
            g, _ = S.codes(S.clustered(8))
            loose = rng.random(64) >= share
            f = goal.ravel().copy()
            f[loose] = rng.permutation(f[loose])
            d = S.diagnose(f.reshape(g.shape))
            out.append((d.efficiency, S.beat(d.clumping, 64), rough(d, 64)))
        e, b, r = np.mean(out, 0)
        rows.append({"share_clustered": share, "efficiency": e, "beats": b, "roughness": r})
    fs.table("dose", rows, 3)


def picture():
    show = {
        "Latin square": S.latin_square(6, 4),
        "Randomised blocks": S.blocks(6, rng=4),
        "Clustered": S.clustered(6),
    }
    fig, ax = plt.subplots(2, 3, figsize=(11, 5.6), height_ratios=[1.5, 1])
    for j, (name, g) in enumerate(show.items()):
        d = S.diagnose(g)
        codes, _ = S.codes(g)
        fs.layout(ax[0, j], g, name, strength=0.1 + 0.8 * codes / codes.max())
        y = S.sonify(g, melody=0)
        t = np.arange(y.size) / S.RATE
        i = (t > 1) & (t < 2)
        ax[1, j].plot(t[i][::12], y[i][::12], color=fs.BLUE, lw=0.5)
        cents = 1200 * np.log2(S.interval(d.efficiency))
        ax[1, j].set(
            xlabel="seconds",
            ylim=(-1, 1),
            title=f"interval {cents:.0f} cents, {S.beat(d.clumping, 36):.1f} beats per second",
        )
        ax[1, j].title.set_fontsize(10)
    ax[1, 0].set_ylabel("drone")
    fs.save(fig, "sound")


def r_cases():
    import csv

    path = fs.ROOT / "r" / "tests" / "cases.csv"
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["layout", "efficiency", "clumping", "evenness"])
        g = [S.latin_square(4, 1), S.blocks(5, rng=1), S.random_layout(6, rng=1), S.clustered(6)]
        g += [S.diagonal(7), S.clustered(5), S.blocks(3, 8, rng=2), S.random_layout(2, 6, rng=3)]
        for x in g:
            d = S.diagnose(x)
            text = "/".join("".join(row) for row in x)
            w.writerow([text, *(f"{v:.10f}" for v in (d.efficiency, d.clumping, d.evenness))])


if __name__ == "__main__":
    kept = survey()
    separation(kept)
    dose()
    if not QUICK:
        picture()
        r_cases()
        Path(fs.ROOT / "assets").mkdir(exist_ok=True)
        S.write_wav(fs.ROOT / "assets" / "latin.wav", S.sonify(S.latin_square(6, 4)))
        S.write_wav(fs.ROOT / "assets" / "clustered.wav", S.sonify(S.clustered(6)))
        S.write_midi(fs.ROOT / "assets" / "clustered.mid", S.clustered(6))
