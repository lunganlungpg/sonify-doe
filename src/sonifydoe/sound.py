"""From numbers to sound, and back again."""

import struct
import wave
from pathlib import Path

import numpy as np

from .metrics import Diagnosis, codes, diagnose

RATE = 44_100
ROOT = 110.0  # A2
FIFTH = np.log2(1.5)
TRITONE = 0.5
MAX_BEAT = 14.0  # Hz
PENTATONIC = (0, 3, 5, 7, 10)  # A minor pentatonic: no two notes clash
PARTIALS = (1.0, 0.5, 0.33, 0.25)


def pitch(t: int) -> float:
    """Frequency of treatment number t: pentatonic scale from A3 upwards."""
    return 220.0 * 2 ** (t // 5 + PENTATONIC[t % 5] / 12)


def interval(efficiency: float) -> float:
    """Frequency ratio of the drone: a pure fifth at 1, a tritone at 0."""
    e = min(max(efficiency, 0.0), 1.0)
    return 2 ** (TRITONE + e * (FIFTH - TRITONE))


def beat(clumping: float, plots: int) -> float:
    """Beats per second of the drone: 0 for a random layout or better, MAX_BEAT if all are alike."""
    base = -1 / (plots - 1)
    return MAX_BEAT * min(max((clumping - base) / (1 - base), 0.0), 1.0)


def rumble(evenness: float) -> float:
    """Loudness of the low rumble: 0 if all pairs of neighbours are equally frequent."""
    return 0.6 * (1 - min(max(evenness, 0.0), 1.0))


def _fade(n, edge):
    edge = max(1, min(edge, n // 2))
    w = np.ones(n)
    ramp = 0.5 - 0.5 * np.cos(np.pi * np.arange(edge) / edge)
    w[:edge], w[-edge:] = ramp, ramp[::-1]
    return w


def scan(g: np.ndarray) -> list[tuple[int, int, int]]:
    """(treatment, first plot, number of plots) row by row; equal neighbours become one long note.

    Places without a plot are left out: they become a pause.
    """
    flat, out, start = g.ravel(), [], 0
    for i in range(1, flat.size + 1):
        if i == flat.size or flat[i] != flat[start] or i % g.shape[1] == 0:
            if flat[start] >= 0:
                out.append((int(flat[start]), start, i - start))
            start = i
    return out


def sonify(grid, seconds: float = 5.0, melody: float = 0.6, drone: float = 0.8) -> np.ndarray:
    """The sound of a layout as a signal between -1 and 1 at 44 100 values per second."""
    g, _ = codes(grid)
    d = diagnose(grid)
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    y = np.zeros(n)
    if drone:
        half = beat(d.clumping, int((g >= 0).sum())) / 2
        for k, a in enumerate(PARTIALS, 1):
            y += a * 0.5 * np.sin(2 * np.pi * k * (ROOT - half) * t)
            y += a * 0.5 * np.sin(2 * np.pi * k * (ROOT + half) * t)
            y += a * np.sin(2 * np.pi * k * ROOT * interval(d.efficiency) * t)
        y += rumble(d.evenness) * np.sin(2 * np.pi * 41.2 * t)
        y *= drone * 0.3
    if melody:
        for treatment, first, length in scan(g):
            a, b = int(first / g.size * n), int((first + length) / g.size * n)
            s = np.arange(b - a) / RATE
            f = pitch(treatment)
            tone = np.sin(2 * np.pi * f * s) + 0.3 * np.sin(4 * np.pi * f * s)
            y[a:b] += melody * 0.35 * tone * np.exp(-1.5 * s) * _fade(b - a, 260)
    y *= _fade(n, 1500)
    return y / max(1.0, np.abs(y).max())


def sonify_pair(correlation: float, seconds: float = 1.5) -> np.ndarray:
    """Two columns of a design matrix as two voices: a fifth if orthogonal, a tritone if aliased."""
    t = np.arange(int(seconds * RATE)) / RATE
    y = sum(
        a
        * (
            np.sin(2 * np.pi * k * 220 * t)
            + np.sin(2 * np.pi * k * 220 * interval(1 - correlation) * t)
        )
        for k, a in enumerate(PARTIALS, 1)
    )
    return 0.24 * y * _fade(t.size, 1500)


def listen(y: np.ndarray) -> dict[str, float]:
    """Read the drone back from the signal: interval in cents and beats per second.

    It uses only the sound, so it shows that nothing gets lost on the way.
    """
    size = 2**21
    p = np.abs(np.fft.rfft(y * np.hanning(y.size), size))
    f = np.fft.rfftfreq(size, 1 / RATE)

    def peak(lo, hi):
        i = np.flatnonzero((f >= lo) & (f <= hi))
        return i[np.argmax(p[i])]

    top = peak(ROOT * 2**TRITONE - 2, ROOT * 1.5 + 2)
    left, right = peak(ROOT - MAX_BEAT / 2 - 1, ROOT), peak(ROOT, ROOT + MAX_BEAT / 2 + 1)
    gap = p[left : right + 1].min() / min(p[left], p[right]) if right > left else 1.0
    return {
        "cents": float(1200 * np.log2(f[top] / ROOT)),
        "beats": float(f[right] - f[left]) if gap < 0.7 else 0.0,
    }


def roughness(partials) -> float:
    """Sensory dissonance of a chord, given as (frequency, amplitude) pairs.

    Plomp and Levelt's curve in the form of Sethares (1993).
    """
    q = sorted(partials)
    total = 0.0
    for i, (f1, a1) in enumerate(q):
        for f2, a2 in q[i + 1 :]:
            x = 0.24 / (0.021 * f1 + 19) * (f2 - f1)
            total += min(a1, a2) * (np.exp(-3.5 * x) - np.exp(-5.75 * x))
    return float(total)


def drone_partials(d: Diagnosis, plots: int) -> list[tuple[float, float]]:
    half = beat(d.clumping, plots) / 2
    out = []
    for k, a in enumerate(PARTIALS, 1):
        out += [(k * (ROOT - half), a / 2), (k * (ROOT + half), a / 2)]
        out.append((k * ROOT * interval(d.efficiency), a))
    return out


def write_wav(path, y: np.ndarray) -> Path:
    path = Path(path)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    return path


def _length(n):
    out = [n & 127]
    while n := n >> 7:
        out.append((n & 127) | 128)
    return bytes(out[::-1])


def write_midi(path, grid, seconds: float = 5.0) -> Path:
    """The same music as a MIDI file: melody on channel 1, drone on channels 2 to 4.

    Pitch bend (two semitones each way) carries the detuning.
    """
    g, _ = codes(grid)
    d = diagnose(grid)
    ticks = 960 * seconds  # 480 per quarter note, 120 quarter notes per minute
    half = beat(d.clumping, int((g >= 0).sum())) / 2
    events = []

    def note(channel, f, start, stop, loud):
        exact = 69 + 12 * np.log2(f / 440)
        key = round(exact)
        bend = int(np.clip(8192 + 4096 * (exact - key), 0, 16383))
        events.append((start, 0, bytes([0xE0 | channel, bend & 127, bend >> 7])))
        events.append((start, 1, bytes([0x90 | channel, key, loud])))
        events.append((stop, -1, bytes([0x80 | channel, key, 0])))

    for c, f in ((1, ROOT - half), (2, ROOT + half), (3, ROOT * interval(d.efficiency))):
        events.append((0, -2, bytes([0xC0 | c, 48])))  # strings
        note(c, f, 0, int(ticks), 70)
    for treatment, first, length in scan(g):
        a, b = first / g.size, (first + length) / g.size
        note(0, pitch(treatment), int(a * ticks), int(b * ticks), 95)
    body, now = b"", 0
    for when, _, message in sorted(events, key=lambda e: (e[0], e[1])):
        body += _length(when - now) + message
        now = when
    body += b"\x00\xff\x2f\x00"
    path = Path(path)
    head = b"MThd" + struct.pack(">IHHH", 6, 0, 1, 480)
    path.write_bytes(head + b"MTrk" + struct.pack(">I", len(body)) + body)
    return path
