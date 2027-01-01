"""HUSS HUSS HUSS: the hard-breathing chant of the "In this town" videos.

- Write it in the script wherever somebody goes all out: "HUSS HUSS HUSS!" (three = one burst, six = two bursts).
- The narrator never reads it: make_voice.py leaves those words out, and vo_prep.py puts this sound in their place.
- Every HUSS is a word like any other in timings.json, so captions and plan.json ("w0", "w1", "w2") land right on it.

The sound is assets/sfx/huss.wav, made for this project. To use your own, record "huss huss huss" once and save it as
assets/sfx/my_huss.wav (or .mp3 / .m4a). Never rip it from somebody else's video. A second one, my_huss_2.wav, is used
for every other burst, so two in a row are not the same.
"""
import json
import math
import os
import re
import subprocess

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFX = os.path.join(ROOT, "assets", "sfx")
SR = 48000
LOUDER_DB = 5.0             # over the narrator, as measured on videos of this kind
LEAD, TAIL = 0.05, 0.10     # a short breath before the first and after the last HUSS (s)
PAUSE = 0.18                # at least this much silence after the narrator's last word (s)
BREATH = 0.03               # the soft "h" before the loud "u": the word starts there
NEXT_BURST = 0.95           # from the start of one HUSS HUSS HUSS to the start of the next (s)
MADE = "vo_made.json"       # make_voice.py leaves this next to a voice it made


def is_huss(word):
    return bool(re.fullmatch(r"(huss)+", re.sub(r"[^a-z]", "", word.lower())))


def without(text):
    """The script as the narrator reads it."""
    return " ".join(w for w in text.split() if not is_huss(w))


def machine_made(raw):
    """True if make_voice.py made this voice file (so HUSS is not in it yet). Your own recording: False."""
    p = os.path.join(os.path.dirname(raw), MADE)
    if not os.path.exists(p):
        return False
    m = json.load(open(p, encoding="utf8"))
    return m.get("file") == os.path.basename(raw) and m.get("bytes") == os.path.getsize(raw)


def _level(x):
    """Loudness (RMS) of the parts that are not silence."""
    x = x[np.abs(x) > 0.01]
    return float(np.sqrt(np.mean(x * x))) if len(x) else 1e-6


def _loudness_curve(x, hop):
    return np.sqrt(np.convolve(x * x, np.ones(4 * hop) / (4 * hop), "same"))[::hop]


def sounds():
    """-> one or two different HUSS HUSS HUSS, each like _read gives it."""
    own = [next((p for p in (os.path.join(SFX, n + e) for e in (".wav", ".mp3", ".m4a")) if os.path.exists(p)), None)
           for n in ("my_huss", "my_huss_2")]
    return [_read(p) for p in own if p] if own[0] else [_read(os.path.join(SFX, "huss.wav"))]


def _read(path):
    """-> (one HUSS HUSS HUSS at 48 kHz, the time each of the three gets loud)."""
    from scipy.signal import butter, sosfiltfilt
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"],
                       capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32).astype(np.float64)
    hop = SR // 200                                                 # 5 ms
    e = _loudness_curve(sosfiltfilt(butter(3, [200, 3000], "band", fs=SR, output="sos"), x), hop)      # the "hu", not the "ss"
    loud = np.nonzero(e > 0.3 * e.max())[0]
    starts = [loud[0]] + [b for a, b in zip(loud, loud[1:]) if b - a > 6]
    a = max(0, loud[0] * hop - int(0.03 * SR))                      # cut the silence at both ends
    b = min(len(x), loud[-1] * hop + int(0.20 * SR))
    x, starts = x[a:b], [(s * hop - a) / SR for s in starts]
    if len(starts) != 3:                                            # a recording that runs together: share it equally
        starts = [starts[0] + k * (len(x) / SR - starts[0]) / 3 for k in range(3)]
    return x, starts


def _burst(n, takes, first=0):
    """n husses in a row, every three a burst, taking turns between the takes -> (sound, start time of each)."""
    longest = max(len(x) for x, _ in takes)
    step = max(NEXT_BURST, longest / SR + 0.15)
    groups = math.ceil(n / 3)
    y, at = np.zeros(int((LEAD + (groups - 1) * step + TAIL) * SR) + longest), []
    for g in range(groups):
        x, starts = takes[(first + g) % len(takes)]
        m = min(3, n - 3 * g)
        part = x if m == 3 else x[:int(starts[m] * SR)]
        i = int((LEAD + g * step) * SR)
        y[i:i + len(part)] += part
        at += [i / SR + s for s in starts[:m]]
    return y, at


def seconds(words):
    """About how much longer the video gets from the HUSS words in this script."""
    runs = [len(r.split()) for r in re.findall(r"(?:1 )+", "".join("1 " if is_huss(w) else "0 " for w in words))]
    if not runs:
        return 0.0
    takes = sounds()
    return sum(len(_burst(n, takes)[0]) for n in runs) / SR


def _quiet_spot(vo, a, b):
    """Middle of the longest quiet stretch between two words (a, b in seconds) -> sample number."""
    hop = SR // 200
    i0, i1 = max(0, int((a - 0.05) * SR)), min(len(vo), int((b + 0.05) * SR))
    e = 20 * np.log10(_loudness_curve(vo[i0:i1], hop) + 1e-5)
    quiet = np.append(e <= e.min() + 8, False)
    best, s = (0, 0), None
    for i, q in enumerate(quiet):
        if q and s is None:
            s = i
        if not q and s is not None:
            best, s = max(best, (i - s, s)), None
    return min(len(vo), i0 + int((best[1] + best[0] / 2) * hop))


def add(vo, words, times, louder_db=LOUDER_DB):
    """Put HUSS into a finished narration.

    vo     the voice without the HUSS words (48 kHz mono)
    words  every word of the script
    times  [start, end] of each word the narrator says, in order
    -> (new sound, [start, end] of every word of the script, how many bursts were added)"""
    takes = [(x * min(_level(vo) * 10 ** (louder_db / 20) / _level(x), 0.98 / np.abs(x).max()), s) for x, s in sounds()]
    fade = int(0.004 * SR)
    out, T, pos, shift, i, k, bursts = [], [], 0, 0.0, 0, 0, 0
    while k < len(words):
        if not is_huss(words[k]):
            T.append([times[i][0] + shift, times[i][1] + shift])
            i, k = i + 1, k + 1
            continue
        n = 1
        while k + n < len(words) and is_huss(words[k + n]):
            n += 1
        cut = 0 if i == 0 else len(vo) if i == len(times) else _quiet_spot(vo, times[i - 1][1], times[i][0])
        y, at = _burst(n, takes, bursts)
        if i:                                                       # let the word before it land first
            wait = max(0.0, PAUSE - LEAD - (cut / SR - times[i - 1][1]))
            y, at = np.concatenate([np.zeros(int(wait * SR)), y]), [s + wait for s in at]
        out += [vo[pos:cut], y]
        t0 = cut / SR + shift
        T += [[t0 + s - BREATH, t0 + min(e - BREATH, s + 0.17)] for s, e in zip(at, at[1:] + [at[-1] + 1])]
        pos, shift, k, bursts = cut, shift + len(y) / SR, k + n, bursts + math.ceil(n / 3)
    out.append(vo[pos:])
    for p in out[::2]:                                              # the narrator's pieces: no clicks where it was cut
        if len(p) > 2 * fade:
            p[:] = p * np.minimum(1, np.minimum(np.arange(len(p)), np.arange(len(p))[::-1]) / fade)
    return np.concatenate(out), T, bursts
