"""Prepare an external voiceover: tighten pauses, speed to a target length, force-align every word.

    python bounce/tools/vo_prep.py <clip_dir> <script.txt> [target_seconds=89] [max_pause=0.22]

Reads <clip_dir>/audio/vo_raw.(mp3|wav). Writes <clip_dir>/audio/vo.wav (48 kHz mono) and
<clip_dir>/timings.json = {"words": [...], "times": [[start, end], ...]}.
HUSS HUSS HUSS in the script gets its own sound here, at an exactly known time (audio_tools/huss.py). In your own
recording you say it yourself, so then nothing is added.
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
import huss as H  # noqa: E402
import narrate as N  # noqa: E402

clip, script = sys.argv[1], sys.argv[2]
target = float(sys.argv[3]) if len(sys.argv) > 3 else 89.0
maxp = float(sys.argv[4]) if len(sys.argv) > 4 else 0.22
A = os.path.join(clip, "audio")
raw = [os.path.join(A, f) for f in os.listdir(A) if f.startswith("vo_raw")][0]
SR = N.SR


def read(path, sr):
    tmp = os.path.join(A, "_tmp.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", str(sr), "-ac", "1", tmp], check=True)
    f = wave.open(tmp)
    a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    f.close()
    return a


def write(path, a, sr):
    w = wave.open(path, "w")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()


toks = open(script, encoding="utf8").read().split()
said = [t for t in toks if not H.is_huss(t)] if H.machine_made(raw) else toks     # the words that are in the voice file
a = read(raw, SR)
a = N.tidy(a, SR, maxp)
d0 = len(a) / SR
room = target - (H.seconds(toks) if len(said) < len(toks) else 0.0)
speed = min(1.25, max(1.0, d0 / max(1.0, room)))
tight = os.path.join(A, "_tight.wav")
write(tight, a, SR)
out48 = os.path.join(A, "vo.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tight, "-filter:a", "atempo=%.4f" % speed, "-ar", "48000",
                "-ac", "1", out48], check=True)
a = read(out48, SR)
dur = len(a) / SR
T = N.aligner()(a, said)
miss = sum(1 for x in T if x is None)
T = N.fill(T, said, dur)
bursts = 0
if len(said) < len(toks):
    v, T, bursts = H.add(read(out48, 48000), toks, T)
    write(out48, v, 48000)
    dur = len(v) / 48000
json.dump(dict(words=toks, times=[[round(s, 3), round(e, 3)] for s, e in T], duration=round(dur, 3)),
          open(os.path.join(clip, "timings.json"), "w"), indent=0)
print("raw %.1fs  tidy %.1fs  speed %.3f  final %.1fs  words %d  unaligned %d" % (
    len(read(raw, SR)) / SR, d0, speed, dur, len(said), miss))
if bursts:
    print("HUSS HUSS HUSS put in %d time(s)" % bursts)
elif any(H.is_huss(t) for t in toks):
    print("HUSS: this voice file counts as your own recording, so nothing was added: you say it yourself in it. "
          "If the computer made this voice, run the voice step again with --redo")
