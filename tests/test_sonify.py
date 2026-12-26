import csv
import wave
from pathlib import Path

import numpy as np
import pytest

import sonifydoe as S

CASES = Path(__file__).parents[1] / "r" / "tests" / "cases.csv"


@pytest.mark.parametrize("n", [4, 5, 7, 12])
def test_latin_squares_lose_nothing_to_rows_and_columns(n):
    assert S.diagnose(S.latin_square(n, rng=n)).efficiency == pytest.approx(1)
    assert S.diagnose(S.diagonal(n)).efficiency == pytest.approx(1)


def test_efficiency_is_the_variance_ratio():
    """E = variance without rows and columns / variance with them, averaged over all pairs."""
    g, _ = S.codes(S.blocks(5, 6, rng=2))
    r, c = np.indices(g.shape)
    dummy = lambda x: (x.ravel()[:, None] == np.arange(x.max() + 1)).astype(float)  # noqa: E731
    X = np.hstack([dummy(g), dummy(r), dummy(c)])
    G = np.linalg.pinv(X.T @ X)[:5, :5]
    pairs = [(i, j) for i in range(5) for j in range(i)]
    mean = np.mean([G[i, i] + G[j, j] - 2 * G[i, j] for i, j in pairs])
    assert S.efficiency(g) == pytest.approx((2 / 6) / mean)


def test_lost_comparison_gives_zero():
    assert S.diagnose(S.clustered(5)).efficiency == 0


def test_clumping_is_the_scaled_share_of_like_neighbours():
    for seed in range(5):
        d = S.diagnose(S.random_layout(5, rng=seed))
        assert d.clumping == pytest.approx((d.neighbours_alike - 1 / 5) / (1 - 1 / 5), abs=0.08)
    # on a torus-free grid the identity is exact when all treatments sit equally often at the edges
    d = S.diagnose(S.diagonal(6))
    assert d.clumping == pytest.approx(-1 / 5)


def test_expected_clumping_of_a_random_layout():
    x = [S.diagnose(S.random_layout(4, rng=s)).clumping for s in range(4000)]
    assert np.mean(x) == pytest.approx(-1 / 15, abs=4 * np.std(x) / np.sqrt(4000))


def test_names_do_not_matter():
    g = S.random_layout(6, rng=3)
    swap = dict(zip("ABCDEF", "XQRZYW"))
    h = np.vectorize(swap.get)(g)
    a, b = S.diagnose(g), S.diagnose(h)
    assert (a.efficiency, a.clumping, a.evenness) == pytest.approx(
        (b.efficiency, b.clumping, b.evenness)
    )


def test_evenness_is_one_only_if_all_pairs_are_equally_frequent():
    # A-B, A-C and B-C are neighbours once each; C-C does not count
    assert S.diagnose([["A", "B"], ["C", "C"]]).evenness == pytest.approx(1)
    assert S.diagnose([["A", "B", "C"], ["C", "A", "B"]]).evenness < 1
    assert S.diagnose([["A", "B"], ["B", "A"]]).evenness == 1


def test_the_sound_carries_the_numbers():
    for g in (S.latin_square(6, 1), S.blocks(8, rng=1), S.clustered(6), S.clustered(9)):
        d = S.diagnose(g)
        heard = S.listen(S.sonify(g))
        assert heard["cents"] == pytest.approx(1200 * np.log2(S.interval(d.efficiency)), abs=0.7)
        assert heard["beats"] == pytest.approx(S.beat(d.clumping, g.size), abs=0.1)


def test_every_fault_makes_the_drone_rougher():
    rough = lambda e, c: S.roughness(S.drone_partials(S.Diagnosis(e, c, 1, 0, 4), 400))  # noqa: E731
    grid = np.linspace(0, 1, 21)
    assert (np.diff([rough(e, -1) for e in grid]) < 0).all()
    assert (np.diff([rough(1, c) for c in grid]) > 0).all()


def test_aliased_columns():
    a, b, c = np.array(np.meshgrid([-1, 1], [-1, 1], [-1, 1])).reshape(3, -1)
    R = S.column_correlations(np.column_stack([a, b, c, a * b, -a * b]))
    assert R[3, 4] == pytest.approx(1) and R[0, 3] == pytest.approx(0)
    assert S.interval(1 - R[0, 1]) == pytest.approx(1.5)
    with pytest.raises(ValueError):
        S.column_correlations(np.ones((4, 2)))


def test_percentiles():
    p = S.compare_with_random(S.latin_square(5, 1), draws=99, rng=1)
    assert p["efficiency"] <= 0.02 and p["clumping"] <= 0.05
    assert S.compare_with_random(S.clustered(5), draws=99, rng=1)["clumping"] == 1


def test_files(tmp_path):
    g = S.blocks(4, rng=1)
    with wave.open(str(S.write_wav(tmp_path / "a.wav", S.sonify(g, seconds=2)))) as f:
        assert (f.getnchannels(), f.getframerate(), f.getnframes()) == (1, 44100, 88200)
    raw = S.write_midi(tmp_path / "a.mid", g).read_bytes()
    assert raw[:4] == b"MThd" and raw[14:18] == b"MTrk"
    assert int.from_bytes(raw[18:22], "big") == len(raw) - 22
    assert raw.endswith(b"\xff\x2f\x00")
    assert raw.count(bytes([0x90])) >= 16  # one note for every plot of a block layout


def test_bad_input():
    with pytest.raises(ValueError):
        S.diagnose([["A", "B"]])
    with pytest.raises(ValueError):
        S.diagnose([["A", "A"], ["A", "A"]])


def test_same_numbers_as_in_r():
    rows = list(csv.DictReader(CASES.open()))
    assert len(rows) >= 8
    for r in rows:
        d = S.diagnose([list(x) for x in r["layout"].split("/")])
        assert (d.efficiency, d.clumping, d.evenness) == pytest.approx(
            tuple(float(r[k]) for k in ("efficiency", "clumping", "evenness")), abs=1e-7
        )


def test_places_without_a_plot():
    """An empty cell used to count as one more treatment."""
    full = [list("ABCD"), list("BADC"), list("CDAB"), list("DCBA")]
    hole = [list(r) for r in full]
    hole[2][2] = ""
    d = S.diagnose(hole)
    assert d.treatments == 4 and 0.9 < d.efficiency < 1
    g, _ = S.codes(hole)
    assert g[2, 2] == -1 and S.diagnose([[None if x == "" else x for x in r] for r in hole]) == d
    # the efficiency from least squares without the missing plot
    r, c = np.indices((4, 4))
    keep = g.ravel() >= 0
    Z = np.hstack([np.eye(4)[r.ravel()], np.eye(4)[c.ravel()]])[keep]
    X = np.eye(4)[g.ravel()[keep]]
    M = np.eye(keep.sum()) - Z @ np.linalg.pinv(Z)
    n = X.sum(0)
    e = np.linalg.eigvalsh(X.T @ M @ X / np.sqrt(np.outer(n, n)))[1:]
    assert d.efficiency == pytest.approx(3 / np.sum(1 / e))
    assert S.compare_with_random(hole, 50, 1)["efficiency"] > 0
    y = S.sonify(hole, drone=0)  # plot 11 of 16 is a pause
    assert np.abs(y[int(10.1 / 16 * y.size) : int(10.9 / 16 * y.size)]).max() < 1e-9


def test_command_line(tmp_path, capsys):
    from sonifydoe.cli import main

    layout = Path(__file__).parents[1] / "examples" / "layout.csv"
    wav, midi = tmp_path / "f.wav", tmp_path / "f.mid"
    assert main([str(layout), "--wav", str(wav), "--midi", str(midi), "--seconds", "1"]) == 0
    out = capsys.readouterr().out
    assert "4 x 4 plots, 4 treatments" in out and "clumping" in out
    assert wav.stat().st_size > 80_000 and midi.read_bytes()[:4] == b"MThd"
    f = tmp_path / "l.csv"
    f.write_text("A;B\nB;A\n", encoding="utf-8-sig")
    assert S.read_layout(f) == [["A", "B"], ["B", "A"]]
    f.write_text("A,B\nB\n")
    with pytest.raises(SystemExit):
        main([str(f)])
    assert "same number of cells" in capsys.readouterr().err
