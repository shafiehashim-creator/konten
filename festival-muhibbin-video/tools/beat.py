"""Percussion-only track at 100 BPM, 128 beats (76.8 s), synced to the film's events.
Tails wrap around so the track loops cleanly with the video."""
import numpy as np, wave, sys
SR = 48000; B = 0.6; N = int(SR * 128 * B)
out = np.zeros(N)
rng = np.random.default_rng(7)

def add(sig, beat, gain=1.0):
    i0 = int(round(beat * B * SR))
    idx = (np.arange(len(sig)) + i0) % N
    np.add.at(out, idx, sig * gain)

def env(n, a, d):  # attack (s), exp decay (s)
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

def dum(g=1):      # low frame-drum hit
    n = int(.5 * SR); t = np.arange(n) / SR
    f = 62 + 70 * np.exp(-t * 30)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .16)
    s += .15 * rng.standard_normal(n) * env(n, .001, .01)
    return s * g

def tak(g=1):      # rim / skin slap
    n = int(.25 * SR); t = np.arange(n) / SR
    nz = rng.standard_normal(n); nz = np.diff(np.concatenate([[0], nz]))  # brighter
    s = .5 * nz * env(n, .001, .035) + .6 * np.sin(2 * np.pi * 410 * t) * env(n, .001, .05)
    return s * g

def shk(g=1):      # shaker
    n = int(.09 * SR); nz = rng.standard_normal(n)
    nz = nz - np.convolve(nz, np.ones(6) / 6, 'same')
    return nz * env(n, .012, .025) * g

def tok(f=900, g=1):  # wooden accent for landings
    n = int(.3 * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t)) * env(n, .001, .06)
    return s * g

def click(g=1):
    n = int(.03 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2600 * t) * env(n, .0003, .004) + .4 * rng.standard_normal(n) * env(n, .0003, .002)) * g

def swell(dur, g=1, rise=True):  # filtered-noise swell for shoots / floods
    n = int(dur * SR); t = np.linspace(0, 1, n)
    nz = rng.standard_normal(n)
    k = 40; nz = np.convolve(nz, np.ones(k) / k, 'same') * 4
    shape = (t ** 2) if rise else (1 - t) ** 2
    return nz * shape * np.minimum(1, (1 - t) * 40) * g

# ---- groove ----
for b in range(128):
    bar_pos = b % 4
    full = 4 <= b < 118           # groove body
    lite = (b < 4) or (b >= 118)
    if full:
        if bar_pos in (0, 2): add(dum(1.0 if bar_pos == 0 else .8), b)
        if bar_pos in (1, 3): add(tak(.55), b)
        if bar_pos == 3: add(dum(.45), b + .5)          # pickup
        for h in (0, .5): add(shk(.22 if h else .15), b + h)
    elif lite:
        if bar_pos == 0: add(dum(.55), b)
        add(shk(.12), b + .5)
# breathe out under the end card: drop the dum, keep shaker
# (already handled by 'full' ending at 118)

# ---- sync accents ----
add(click(1.0), 2)                                       # cursor click
add(tok(1200, .5), 2.05)
for bt_, f in [(6.6, 1100), (14, 900), (16, 1000), (18, 1100), (23, 800), (26, 1200),
               (37, 900), (38, 1000), (39, 1100), (109, 1300), (124.5, 1000)]:
    add(tok(f, .55), bt_)
for bt_ in (28, 29, 30, 92, 95, 98, 101):                 # facts / impact numbers
    add(tok(700, .35), bt_)
add(tok(1500, .7), 41)                                   # graph peak
add(swell(.6, .5), 47.4); add(swell(1.5, .6), 50)        # shoot + gold flood
for bt_ in (52, 54, 58, 64, 70): add(dum(.7), bt_); add(tok(600, .3), bt_)   # shape changes
add(swell(1.5, .6), 71)                                  # dark flood
for k in range(8): add(tok(1000 + 60 * k, .28), 76.2 + k * .45)  # orbit arrivals
for bt_ in (82, 84, 86): add(tak(.5), bt_)
add(swell(2.0, .55), 88)                                 # letters burst out
add(swell(1.2, .6), 104.8); add(dum(1.1), 106)           # halftone grow + flip
add(swell(1.2, .45), 119.8); add(swell(.8, .4), 121)     # return trip

# ---- master ----
out = np.tanh(out * 1.1) * .8
out /= np.max(np.abs(out)) / .89
st = np.stack([out, out], 1)
pcm = (st * 32767).astype('<i2')
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', N / SR)
