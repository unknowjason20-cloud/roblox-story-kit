"""Loop one part of a song under the video: python loop_music.py <song> <from s> <to s> <out.wav> [length s]
Moves both cuts a little (at most 0.35 s) to where the music after the cut is most like the music at the start."""
import subprocess, sys, wave, numpy as np
SR = 48000; song, A, B, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; D = float(sys.argv[5]) if len(sys.argv) > 5 else 55.13
r = subprocess.run(["ffmpeg", "-v", "error", "-i", song, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
x = np.frombuffer(r.stdout, np.float32).astype(float)
H = 480; W = 2048; win = np.hanning(W); n = (len(x) - W) // H                       # 10 ms steps
S = np.log1p(30 * np.array([np.abs(np.fft.rfft(x[i * H:i * H + W] * win))[2:400:2] for i in range(n)]))
on = np.maximum(0, np.diff(S, axis=0, prepend=S[:1])).sum(1); on = on - np.convolve(on, np.ones(50) / 50, "same")
F = S - S.mean(0); F /= np.linalg.norm(F, axis=1, keepdims=True) + 1e-9
# the beat: the short step (0.25-0.5 s) whose multiples all fall on hits; the loop is a multiple of 8 of them
seg = on[int(max(0, A - 1) * 100):int((B + 3) * 100)]; ac = np.correlate(seg, seg, "full")[len(seg) - 1:]; ac = ac / ac[0]
at = lambda t: np.interp(t * 100, np.arange(len(ac)), ac)
steps = np.arange(.25, .5, .0005); beat = steps[np.argmax([np.mean([at(u * k) for k in range(1, 17)]) for u in steps])]
rounds = 8 * max(1, round((B - A) / beat / 8)); LEN = rounds * beat
best = []
for a in range(int((A - .35) * 100), int((A + .35) * 100) + 1):
    for d in range(-6, 7):
        b = a + int(round(LEN * 100)) + d; k = np.arange(-30, 150)
        if b + 150 >= n: continue
        sim = (F[a + k] * F[b + k]).sum(1).mean(); o = np.corrcoef(on[a + k], on[b + k])[0, 1]
        start = on[a:a + 4].max() / on.max()                                         # begin on a hit
        best.append((sim + .6 * o + .3 * start - .15 * abs(a / 100 - A) - 2 * abs(d) / 100, a, b, sim, o))
sc, a, b, sim, o = max(best); a, b = a * H, b * H
m = int(.05 * SR); ref = x[a - m:a + m]                                               # fine: line the waves up
c = [np.dot(ref, x[b + d - m:b + d + m]) / (np.linalg.norm(ref) * np.linalg.norm(x[b + d - m:b + d + m]) + 1e-9) for d in range(-240, 241)]
b += int(np.argmax(c)) - 240
X = int(.03 * SR); u = np.linspace(0, 1, X); one = x[a:b].copy(); y = np.zeros(int(D * SR) + (b - a) + X); p = 0; joins = []
while p < D * SR:                                                                    # every round fades into the next in 30 ms
    q = x[a:b + X].copy(); q[-X:] *= np.cos(u * np.pi / 2)
    if p: q[:X] *= np.sin(u * np.pi / 2); joins.append(round(p / SR, 2))
    y[p:p + len(q)] += q; p += b - a
y = y[:int(D * SR)]
w = wave.open(out, "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print("cut %.2f -> %.2f s (%.2f s, %.2f beats of %.2f s), likeness %.2f, beat match %.2f, wave match %.2f, repeats at %s" % (a / SR, b / SR, (b - a) / SR, (b - a) / SR / beat, beat, sim, o, max(c), joins))
j = lambda t: np.abs(np.diff(y[int((t - .01) * SR):int((t + .04) * SR)])).max()
print("biggest jump at the joins %.3f, anywhere %.3f" % (max(map(j, joins)), np.abs(np.diff(y)).max()))
print("level each second of one round (dB):", [round(20 * np.log10(np.sqrt((one[i:i + SR] ** 2).mean()) + 1e-6)) for i in range(0, len(one) - SR // 2, SR)])
