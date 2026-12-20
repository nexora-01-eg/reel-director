"""
make_audio - the reel's soundtrack, synthesised from the storyboard.

No samples, no licensing: every sound is generated. The structure follows the
storyboard: a riser into the drop, a groove that runs to the turn, drums out at
the turn, a soft outro, and an impact + whoosh on every section cut so the
visual cuts land on real onsets.
"""
from __future__ import annotations

import math
import wave

import numpy as np

SR = 48000

NOTES = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5,
         "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def freq(name):
    """'D3' -> 146.83 Hz"""
    name = name.strip()
    letter = name[:-1]
    octave = int(name[-1])
    midi = 12 * (octave + 1) + NOTES[letter]
    return 440.0 * 2 ** ((midi - 69) / 12)


class Synth:
    def __init__(self, duration, seed=11):
        self.dur = duration
        self.n = int(SR * duration)
        self.buf = np.zeros((self.n, 2), dtype=np.float64)
        self.rng = np.random.default_rng(seed)

    def add(self, sig, t0, gain=1.0, pan=0.0):
        i = int(t0 * SR)
        if i >= self.n or i < 0:
            return
        m = min(len(sig), self.n - i)
        l = gain * (1 - max(pan, 0) * 0.5)
        r = gain * (1 + min(pan, 0) * 0.5)
        self.buf[i:i + m, 0] += sig[:m] * l
        self.buf[i:i + m, 1] += sig[:m] * r

    # ---- voices
    def kick(self, dur=0.45, f0=118, f1=44):
        n = int(dur * SR)
        t = np.arange(n) / SR
        f = f1 + (f0 - f1) * np.exp(-t * 22)
        ph = 2 * np.pi * np.cumsum(f) / SR
        body = np.sin(ph) * np.exp(-t * 7)
        click = self.rng.normal(0, 1, n) * np.exp(-t * 180) * 0.35
        return (body + click) * 0.95

    def sub_boom(self, dur=1.2, f=40):
        n = int(dur * SR)
        t = np.arange(n) / SR
        return np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2)

    def hat(self, dur=0.06, gain=1.0):
        n = int(dur * SR)
        t = np.arange(n) / SR
        s = self.rng.normal(0, 1, n)
        s = np.diff(np.diff(s, prepend=0), prepend=0)
        return s * np.exp(-t * 70) * 0.16 * gain

    def clap(self, dur=0.22):
        n = int(dur * SR)
        t = np.arange(n) / SR
        return self.rng.normal(0, 1, n) * np.exp(-t * 24) * 0.22

    def pluck(self, f, dur=0.7, gain=1.0):
        n = int(dur * SR)
        t = np.arange(n) / SR
        s = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) + 0.18 * np.sin(6 * np.pi * f * t)
        return s * np.exp(-t * 5.5) * gain * 0.16

    def pad(self, freqs, dur, attack=0.8, release=1.2, gain=1.0):
        n = int(dur * SR)
        s = np.zeros(n)
        for f in freqs:
            for d in (-0.003, 0.0, 0.0035):
                ph = (f * (1 + d)) * np.arange(n) / SR
                s += 2 * (ph % 1.0) - 1
        s /= max(1, len(freqs) * 3)
        e = np.ones(n)
        a = int(attack * SR)
        r = int(release * SR)
        if a < n:
            e[:a] = np.linspace(0, 1, a) ** 1.6
        if r < n:
            e[-r:] *= np.linspace(1, 0, r) ** 1.2
        return s * e * gain

    def riser(self, dur=1.6):
        n = int(dur * SR)
        s = self.rng.normal(0, 1, n)
        S = np.fft.rfft(s)
        f = np.fft.rfftfreq(n, 1 / SR)
        out = np.zeros(n)
        for i in range(6):
            cut = 300 + 6000 * (i / 6)
            out += np.fft.irfft(S * (1 / (1 + (f / cut) ** 2)), n=n)
        out /= 6
        e = np.linspace(0, 1, n) ** 2.2
        tone = np.sin(2 * np.pi * np.cumsum(np.linspace(180, 700, n)) / SR) * 0.12
        return (out * 0.5 + tone) * e

    def whoosh(self, dur=0.35):
        n = int(dur * SR)
        t = np.arange(n) / SR
        s = self.rng.normal(0, 1, n)
        S = np.fft.rfft(s)
        f = np.fft.rfftfreq(n, 1 / SR)
        s = np.fft.irfft(S * (1 / (1 + (f / 2500) ** 2)), n=n)
        return s * np.exp(-((t - dur * 0.6) / (dur * 0.25)) ** 2) * 0.5

    # ---- arrangement
    def build(self, spec):
        bpm = spec.get("bpm", 120)
        beat = 60.0 / bpm
        drop = spec["drop"]
        turn_start = spec["turn"][0]
        turn_end = spec["turn"][1]
        chords = [[freq(n) for n in c] for c in spec["chords"]]
        bass = [freq(n) for n in spec["bass"]]
        cuts = spec.get("cuts", [])

        # intro
        self.add(self.pad(chords[0], drop, attack=min(1.8, drop * 0.4), release=1.0, gain=0.20), 0.0)
        drone = np.sin(2 * np.pi * (bass[0] / 2) * np.arange(int(drop * SR)) / SR)
        self.add(drone * 0.10 * np.linspace(0, 1, int(drop * SR)), 0.0)
        t0 = beat * 2
        while t0 < drop - 0.2:
            self.add(self.kick(0.5, 90, 38), t0, 0.35)
            t0 += beat * 2
        t0 = drop * 0.58
        while t0 < drop - 0.1:
            self.add(self.hat(), t0, 0.7, pan=0.25)
            t0 += beat * 0.5
        self.add(self.riser(min(1.7, drop * 0.25)), drop - min(1.7, drop * 0.25), 0.42)
        self.add(self.whoosh(0.5), drop - 0.25, 0.5)

        # drop
        self.add(self.kick(), drop, 1.0)
        self.add(self.sub_boom(), drop, 0.55)

        # groove to the turn
        t = drop
        bar = 0
        bar_len = beat * 4
        while t < turn_start - 0.1:
            ch = chords[bar % len(chords)]
            b = bass[bar % len(bass)]
            self.add(self.pad(ch, bar_len + 0.05, attack=0.25, release=0.5, gain=0.15), t)
            for k in range(4):
                f = b * (2 if k % 2 == 0 else 1)
                self.add(self.pluck(f, 0.42, 1.4), t + k * beat * 0.5, 0.9)
            for k in (0.0, beat):
                if t + k < turn_start - 0.05:
                    self.add(self.kick(), t + k, 0.9)
            self.add(self.clap(), t + beat * 0.5, 0.55, pan=0.1)
            self.add(self.clap(), t + beat * 1.5, 0.55, pan=-0.1)
            k = 0.0
            while k < bar_len:
                self.add(self.hat(), t + k, 1.0 if abs(k % beat) < 1e-6 else 0.55, pan=0.3)
                k += beat * 0.5
            for i, f in enumerate(ch):
                self.add(self.pluck(f * 4, 0.35, 0.6), t + beat * 0.25 + i * beat, 0.5, pan=-0.2)
            t += bar_len
            bar += 1

        # cut impacts
        for c in cuts:
            self.add(self.whoosh(0.32), c - 0.30, 0.42)
            self.add(self.kick(0.35, 140, 50), c, 0.5)
            self.add(self.sub_boom(0.9, 45), c, 0.30)

        # the turn
        self.add(self.pad(chords[0], turn_end - turn_start + 0.2, attack=0.15, release=0.6, gain=0.26), turn_start)
        self.add(self.pluck(chords[0][0] * 2, 1.4, 1.0), turn_start, 0.7)
        self.add(self.pluck(chords[0][1], 1.4, 0.8), turn_start + 0.35, 0.5)
        self.add(self.pluck(chords[0][2], 1.6, 0.7), turn_start + 0.75, 0.4)

        # outro
        self.add(self.pad(chords[1 % len(chords)], 2.4, attack=0.5, release=1.0, gain=0.22), turn_end)
        self.add(self.pad(chords[0], max(2.0, self.dur - turn_end - 2.0), attack=0.8, release=1.6, gain=0.24),
                 turn_end + 2.0)
        self.add(self.pluck(chords[0][0], 1.6, 0.9), turn_end + 0.4, 0.5)
        self.add(self.pluck(chords[0][1], 1.8, 0.7), turn_end + 1.2, 0.4)
        self.add(self.pluck(chords[0][2], 2.0, 0.6), turn_end + 2.0, 0.35)
        t0 = turn_end + 1.0
        while t0 < self.dur - 1.0:
            self.add(self.kick(0.5, 90, 40), t0, 0.30)
            self.add(self.hat(), t0, 0.5)
            t0 += 2.0

        fade = np.ones(self.n)
        fl = int(1.6 * SR)
        fade[-fl:] = np.linspace(1, 0, fl) ** 1.5
        fi = int(0.4 * SR)
        fade[:fi] *= np.linspace(0, 1, fi)
        self.buf *= fade[:, None]
        self.buf = np.tanh(self.buf * 1.25) * 0.86
        peak = np.abs(self.buf).max()
        if peak > 0:
            self.buf = self.buf / peak * 0.92
        return self.buf


def write_wav(path, buf):
    pcm = (buf * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def render_audio(spec, out_path):
    s = Synth(spec.get("duration", 30.0))
    buf = s.build(spec)
    write_wav(out_path, buf)
    return out_path
