#!/usr/bin/env python3
"""20 s stereo 48 kHz test signal: kicks, snares (noise bursts), hats, a saw chord pad,
a sine sweep and a 'vocal' formant buzz -> exercises onsets, pitch, granulator, looper, vocoder."""
import sys, wave
import numpy as np

sr, dur = 48000, 20.0
n = int(sr * dur)
t = np.arange(n) / sr
rng = np.random.default_rng(1)
x = np.zeros(n)

def env(start, length, decay):
    e = np.zeros(n); i0 = int(start * sr); m = min(int(length * sr), n - i0)
    e[i0:i0 + m] = np.exp(-np.arange(m) / (decay * sr)); return e

beat = 0.5
for k in range(int(dur / beat)):
    s = k * beat
    if k % 2 == 0:  # kick
        e = env(s, 0.4, 0.08); f = 50 + 120 * env(s, 0.4, 0.02)
        x += 0.7 * e * np.sin(2 * np.pi * np.cumsum(f) / sr)
    else:           # snare
        x += 0.4 * env(s, 0.3, 0.05) * rng.standard_normal(n)
    x += 0.15 * env(s + beat / 2, 0.08, 0.01) * rng.standard_normal(n)  # hat

chord = [110, 138.6, 164.8, 220]
pad = sum(2 * ((t * f) % 1.0) - 1 for f in chord) / len(chord)
x += 0.2 * pad * (0.5 + 0.5 * np.sin(2 * np.pi * 0.1 * t))
sweep_f = 200 * (2 ** (5 * (t % 5) / 5))
x += 0.1 * np.sin(2 * np.pi * np.cumsum(sweep_f) / sr)
vib = 150 + 30 * np.sin(2 * np.pi * 0.3 * t)
buzz = np.sign(np.sin(2 * np.pi * np.cumsum(vib) / sr))
x += 0.08 * buzz * (np.sin(2 * np.pi * 0.25 * t) > 0)

x = x / np.max(np.abs(x)) * 0.5  # ~ -6 dBFS peak
st = np.stack([x, np.roll(x, 240)], axis=1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((st * 32767).astype("<i2").tobytes())
