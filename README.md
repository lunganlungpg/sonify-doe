![sonify-doe](assets/banner.svg)

[![tests](https://github.com/lunganlungpg/sonify-doe/actions/workflows/tests.yml/badge.svg)](https://github.com/lunganlungpg/sonify-doe/actions/workflows/tests.yml)

Turns a field layout or a design matrix into five seconds of sound. The treatments are the melody. A chord below them carries the faults: it goes out of tune when treatments are mixed up with rows and columns, and it beats when equal treatments lie in clumps. For teaching, and for a quick check of a layout without reading it plot by plot. In Python, in base R and in the browser.

**[Listen in the browser](https://lunganlungpg.github.io/sonify-doe/)** · [Maths](docs/methods.md) · Files: [Latin square](assets/latin.wav), [clustered](assets/clustered.wav), [MIDI](assets/clustered.mid)

![Three layouts and the waveforms of their drones](assets/sound.svg)

## Quick start

```bash
git clone https://github.com/lunganlungpg/sonify-doe
cd sonify-doe
pip install -e ".[dev]"
pytest
sonify-layout examples/layout.csv --wav field.wav    # your layout: a CSV file that looks like the field
python examples/run.py                               # rebuilds results/ and assets/, a few seconds
```

```python
import sonifydoe as S

field = S.blocks(6, rng=1)  # or your own: a list of rows with treatment names
print(S.diagnose(field))  # efficiency, clumping, evenness
print(S.compare_with_random(field))  # how unusual that is
S.write_wav("field.wav", S.sonify(field))
S.write_midi("field.mid", field)
```

```r
source("r/sonify.R")
design_df <- expand.grid(row = 1:4, col = 1:4)
design_df$treatment <- LETTERS[(design_df$row + design_df$col) %% 4 + 1]
sonify(design_df, "field.wav")
```

## What you hear

| Fault | Sound |
| --- | --- |
| Rows and columns hide part of the treatment differences | the pure fifth (702 cents) goes flat, down to a tritone (600 cents) |
| Equal treatments lie together | the low tone beats, up to 14 times per second, and notes get longer |
| Some treatments are neighbours more often than others | a low rumble |
| Two effects are aliased (`sonify_pair`) | tritone instead of a fifth |

## What came out

Averages of 1000 random layouts of each kind with 6 treatments and 6 replicates ([all sizes](results/survey.csv)):

| Layout | Kept after rows and columns | Chord, cents | Beats per second | Roughness |
| --- | ---: | ---: | ---: | ---: |
| Latin square | 100 % | 702 | 0.0 | 0.22 |
| Systematic diagonal | 100 % | 702 | 0.0 | 0.22 |
| Randomised blocks | 79 % | 680 | 0.0 | 0.26 |
| Completely random | 66 % | 667 | 0.3 | 0.28 |
| Clustered | 0 % | 600 | 9.1 | 0.47 |

- **Gross faults are unmistakable.** A clustered layout is rougher than every one of the random layouts. Half-clustered ones already beat 2.5 times per second.
- **Kinds of design differ, too.** A completely random layout is rougher than one in blocks in 81 % of the comparisons with 4 treatments, and in 99 % with 8.
- **You cannot hear whether a layout was randomised.** The systematic diagonal, which was never randomised, is as pure as a Latin square drawn at random. Only the rumble differs. And a random layout that is out of tune is not a failed randomisation. It is an ordinary result of a random draw.
- **Moran's I of treatment numbers is meaningless**, because treatments are names. The package uses the indicators, which gives the share of like neighbours on a fixed scale.

```mermaid
flowchart LR
  G[Layout] --> E[Efficiency after rows and columns] --> C[Chord]
  G --> I[Moran's I of the indicators] --> B[Beats]
  G --> H[Entropy of neighbour pairs] --> R[Rumble]
  G --> M[Melody, row by row]
  C & B & R & M --> S[WAV, MIDI, browser]
```

## Limits

- The roughness comes from a published model of hearing. **No listening test with people was done.**
- Small differences, such as 680 against 690 cents, need a trained ear or a direct comparison.
- Rectangular fields without empty plots, up to about 12 treatments in the melody.

## References

- Moran, P. A. P. (1950). Notes on continuous stochastic phenomena. *Biometrika* 37, 17–23.
- Plomp, R. and Levelt, W. J. M. (1965). Tonal consonance and critical bandwidth. *Journal of the Acoustical Society of America* 38, 548–560.
- Sethares, W. A. (1993). Local consonance and the relationship between timbre and scale. *Journal of the Acoustical Society of America* 94, 1218–1228.
- John, J. A. and Williams, E. R. (1995). *Cyclic and Computer Generated Designs*, 2nd ed. Chapman and Hall.

MIT licence. To cite, see [CITATION.cff](CITATION.cff).
