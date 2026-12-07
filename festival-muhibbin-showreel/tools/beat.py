"""Percussion-only track, 120 BPM, 164 beats (82 s), synced to the showreel's scene events."""
import numpy as np, wave, sys
SR = 48000; B = 0.5; BEATS = 164; N = int(SR * BEATS * B)
out = np.zeros(N); rng = np.random.default_rng(11)
def add(sig, beat, g=1.0):
    i0 = int(round(beat * B * SR)); n = min(len(sig), N - i0)
    if n > 0 and i0 >= 0: out[i0:i0 + n] += sig[:n] * g
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def kick(g=1):
    n = int(.45 * SR); t = np.arange(n) / SR; f = 48 + 110 * np.exp(-t * 38)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .2) + .25 * rng.standard_normal(n) * env(n, .0005, .004)) * g
def clap(g=1):
    n = int(.3 * SR); nz = rng.standard_normal(n); nz = np.diff(np.concatenate([[0], nz]))
    e = np.zeros(n)
    for d in (0, .01, .02): k = int(d * SR); e[k:] += env(n - k, .0005, .05 if d == .02 else .008)
    return nz * e * .6 * g
def hat(g=1):
    n = int(.06 * SR); nz = rng.standard_normal(n); nz = np.diff(np.concatenate([[0], nz])); return nz * env(n, .0005, .012) * g
def tok(f=900, g=1):
    n = int(.25 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t)) * env(n, .001, .05) * g
def hit(g=1):   # big impact: sub + noise
    n = int(1.4 * SR); t = np.arange(n) / SR; f = 38 + 90 * np.exp(-t * 14)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .45)
    nz = rng.standard_normal(n); nz = np.convolve(nz, np.ones(8) / 8, 'same')
    return (s + .5 * nz * env(n, .001, .12)) * g
def swell(beats, g=1):
    n = int(beats * B * SR); x = np.linspace(0, 1, n); nz = rng.standard_normal(n)
    nz = np.convolve(nz, np.ones(30) / 30, 'same') * 4
    return nz * x ** 2.5 * np.minimum(1, (1 - x) * 60) * g
def whoosh(g=1):
    n = int(.35 * SR); x = np.linspace(0, 1, n); nz = rng.standard_normal(n); nz = np.convolve(nz, np.ones(12) / 12, 'same') * 3
    return nz * np.sin(np.pi * x) ** 2 * g

def groove(b0, b1, full=True, half=False):
    for b in range(b0, b1):
        if not half or b % 2 == 0: add(kick(1 if b % 4 == 0 else .85), b)
        if full:
            if b % 2 == 1: add(clap(.8), b)
            for h in (0, .25, .5, .75): add(hat(.35 if h == .5 else .18), b + h)
# --- structure ---
add(hit(1.2), 0); add(tok(1400, .6), .75)
add(swell(2.2, .7), 1.8)
groove(4, 10, full=False)
for i in range(8): add(tok(700 + 60 * i, .5), 4 + i * .22)
add(hit(.9), 6); add(whoosh(.7), 6.9)
for k in range(3): add(kick(.9), 8 + k * .33); add(tok(500, .4), 8 + k * .33)
for k in range(6): add(hit(.55), 10 + k); add(hat(.4), 10.5 + k)
add(whoosh(.6), 15.6)
groove(16, 24, half=True); add(tok(1200, .5), 18.2); [add(tok(900, .45), 19 + k * .5) for k in range(3)]
add(swell(1.4, .6), 22.6); add(hit(.9), 24)
groove(24, 40); [add(hit(.6), 24 + 4 * k) for k in range(3)]; [add(whoosh(.5), 27.4 + 4 * k) for k in range(2)]
for k in range(10): add(tok(1000 + 30 * k, .25), 36.3 + k * .16)
groove(40, 52); [add(tok(1300, .5), 42 + k) for k in range(4)]
add(swell(1, .5), 51); add(hit(.7), 52)
groove(52, 64); [add(tok(800 + k * 40, .15), 52 + k * .08) for k in range(30)]
add(hit(.8), 54.5); add(whoosh(.8), 63.4)
groove(64, 112)
for k in range(4):
    L = 64 + 12 * k; add(hit(.6), L)
    for i in range(4): add(tok(900 + 100 * i, .45), L + 2 + i)
    if k < 3: add(whoosh(.9), L + 11.6)
add(whoosh(.9), 111.4)
groove(112, 132); [add(tok(1600, .12), 112 + k * .06) for k in range(25)]
[add(kick(.8), 114.5 + k * .5) for k in range(3)]
[add(hit(.75), 120 + 2 * k) for k in range(6)]
groove(132, 140, full=True, half=True); [add(whoosh(.6), 133.2 + k * .6) for k in range(3)]
add(hit(.6), 140)
for b in range(140, 150): add(hat(.12), b + .5)
add(swell(2, .6), 148); add(hit(1.3), 150); add(tok(1500, .5), 152)
[add(hat(.1), b + .5) for b in range(150, 160)]
# --- master ---
out = np.tanh(out * 1.15); fade = np.ones(N); fl = int(1.2 * SR); fade[-fl:] = np.linspace(1, 0, fl); out *= fade
out /= np.max(np.abs(out)) / .89
pcm = (np.stack([out, out], 1) * 32767).astype('<i2')
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', N / SR)
