"""Hear the faults of a field layout."""

from .cli import read_layout
from .layouts import blocks, clustered, diagonal, latin_square, random_layout
from .metrics import (
    Diagnosis,
    clumping,
    codes,
    column_correlations,
    compare_with_random,
    diagnose,
    efficiency,
    evenness,
)
from .sound import (
    RATE,
    beat,
    drone_partials,
    interval,
    listen,
    pitch,
    roughness,
    sonify,
    sonify_pair,
    write_midi,
    write_wav,
)

__version__ = "0.1.0"
__all__ = [
    "RATE",
    "Diagnosis",
    "beat",
    "blocks",
    "clumping",
    "clustered",
    "codes",
    "column_correlations",
    "compare_with_random",
    "diagnose",
    "diagonal",
    "drone_partials",
    "efficiency",
    "evenness",
    "interval",
    "latin_square",
    "listen",
    "pitch",
    "random_layout",
    "read_layout",
    "roughness",
    "sonify",
    "sonify_pair",
    "write_midi",
    "write_wav",
]
