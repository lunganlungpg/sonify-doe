"""sonify-layout field.csv [--wav field.wav] [--midi field.mid] [--seconds 5]"""

import argparse
import csv
import sys
from pathlib import Path

from .metrics import compare_with_random, diagnose
from .sound import sonify, write_midi, write_wav


def read_layout(path) -> list[list[str]]:
    """A CSV file that looks like the field: one line per row, one cell per plot, empty = no plot."""
    text = Path(path).read_text(encoding="utf-8-sig")
    mark = max(",;\t", key=text.split("\n", 1)[0].count)
    rows = [[c.strip() for c in r] for r in csv.reader(text.splitlines(), delimiter=mark)]
    rows = [r for r in rows if any(r)]
    if len({len(r) for r in rows}) != 1:
        raise ValueError("all rows of the layout need the same number of cells")
    return rows


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="sonify-layout", description=__doc__)
    p.add_argument("layout", help="CSV file that looks like the field")
    p.add_argument("--wav", help="write the sound to this file")
    p.add_argument("--midi", help="write the music to this file")
    p.add_argument("--seconds", type=float, default=5.0)
    a = p.parse_args(argv)
    try:
        grid = read_layout(a.layout)
        d, share = diagnose(grid), compare_with_random(grid, rng=0)
    except (OSError, ValueError) as e:
        p.error(str(e))
    print(f"{len(grid)} x {len(grid[0])} plots, {d.treatments} treatments")
    for name, x, word in (
        ("efficiency", d.efficiency, "rows and columns take nothing away at 1"),
        ("clumping", d.clumping, "no lumps of equal plots at 0 or below"),
        ("evenness", d.evenness, "all pairs are neighbours equally often at 1"),
    ):
        print(f"{name:11s}{x:6.2f}  {share[name]:4.0%} of random layouts are as good ({word})")
    if a.wav:
        print("sound:", write_wav(a.wav, sonify(grid, a.seconds)))
    if a.midi:
        print("music:", write_midi(a.midi, grid, a.seconds))
    return 0


if __name__ == "__main__":
    sys.exit(main())
