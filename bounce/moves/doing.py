"""DOING: whole-body actions with a goal, body reactions to a face, and a livelier way to stand.

Why: a hero who only stands, turns and changes his face looks like a doll. A plan with "style": 2 at the top gets three things from this file:

1. VERBS: new words for "do" in plan.json (work in any plan):
     pickup   {"item", "from": "name of the prop on the floor", "hands": 2}   kneels, takes it, carries it level ("steady": false = loose arm)
     inspect  {"until"}                 lifts what he holds to his eyes, turns it, leans in
     hammer   {"until", "n"}            swings and hits, the body goes into every blow
     search   {"until"}                 bends, looks left, right, behind
     rattle   {"until"}                 shakes a door handle or a gate, then lets go
     push     {"until", "dist"}         leans in and shoves something forward (move the prop with a "path")
     tug      {"until", "dist"}         heaves backwards
     throw    {"item"}                  wind-up, throw, follow-through; the item leaves the hand
     recoil   {"dist"}                  jumps back from something
     stumble  {"dist"}                  trips forward and catches himself
     slump    {"until"} / sigh          the air goes out of him
     stomp, cheer {"n"}, laugh {"until"}, tremble {"until"}
     cover_mouth {"until"}, grab_knee {"until"}, think {"until"}, beckon
     kneel    {"until"}                 down on one knee (to a child, to something on the floor)
     talk     {"until", "mood": "calm" | "beg" | "angry" | "happy"}   hands, head and weight speak along
     slap {"side"}, hit {"side"}, collapse, tantrum {"n"}, play_dead     (existed in fall.py / jump.py / act.py)
2. react(a, t, face): a face change goes through the whole body.
3. alive(a, t0, t1): shifts weight from foot to foot, glances, breathes. No more dangling.

Every action has three parts: a small move the other way first, the action, and something after it. R6 bodies have no
elbows or knees: a kneel is a lunge, a bend is a bow at the hips, and hands meet things with straight arms.
Angles as in anim.py; all times in seconds.
"""
import math

import act as A
import anim
import fall as FL
import jump as J
import walk as W

F = anim.F30
ARMS0 = {"arms.swing": 0, "arms.raise": 3, "arms.twist": 0}
STAND = dict({"torso.pitch": 0, "torso.roll": 0, "torso.twist": 0, "head.nod": 0, "head.turn": 0, "head.tilt": 0,
              "legs.swing": 0, "legs.raise": 0}, **ARMS0)


# ------------------------------------------------------------------ helpers

def _bow(pitch, **more):
    """Lean forward at the hips with both feet planted."""
    return dict({"torso.pitch": pitch, "legs.swing": pitch}, **{k.replace("_", "."): v for k, v in more.items()})


def _lunge(pitch, split):
    """One knee down, R6 style: left leg forward, right leg back, the body sinks between them."""
    return {"torso.pitch": pitch, "lleg.swing": pitch + split, "rleg.swing": pitch - split}


def _step(a, t, dur, dist, side=0.0, ease="out"):
    """Move the feet `dist` studs along the facing (+ = forward) and `side` to the own right."""
    y = math.radians(a.value("root.yaw", t))
    x0, y0 = a.value("root.x", t), a.value("root.y", t)
    a.move(t, dur, {"root.x": x0 - math.sin(y) * dist + math.cos(y) * side,
                    "root.y": y0 + math.cos(y) * dist + math.sin(y) * side}, ease=ease)


def _arms(a, t, dur, pose, busy, ease="smooth"):
    """Key arm channels, leaving a busy hand ("r", "l" or "rl") alone."""
    pose = anim._expand(pose)
    pose = {c: v for c, v in pose.items() if not (c.startswith("rarm") and "r" in busy) and not (c.startswith("larm") and "l" in busy)}
    if pose:
        a.move(t, dur, pose, ease=ease)


def _rnd(a, k):
    """The same 'random' number 0..1 every time for this person and this k."""
    s = sum(ord(c) * (i + 7) for i, c in enumerate(a.name))
    return ((s * 2654435761 + int(k * 1000) * 40503) % 100003) / 100003.0


def back(a, t, dur=0.25, busy=""):
    """Everything back to standing."""
    p = {c: v for c, v in STAND.items() if not c.startswith("arms")}
    a.move(t, dur, p)
    _arms(a, t, dur, ARMS0, busy)
    return t + dur


# ------------------------------------------------------------------ actions with a goal

def kneel(a, t, t1=None, pitch=16.0, keep=False):
    W.release(a, t)
    a.move(t, 0.10, _bow(-6, head_nod=10))
    a.move(t + 0.10, 0.22, dict(_lunge(pitch, 58), **{"head.nod": 4, "larm.swing": pitch + 50, "rarm.swing": pitch + 6}))
    a.event(t + 0.34, "kneel")
    if keep or t1 is None:
        return t + 0.4
    return back(a, max(t + 0.5, t1 - 0.25))


def pickup(a, t, hands=2):
    """-> (time the hand closes on it, end). Ends holding it in front of him, looking at it."""
    W.release(a, t)
    a.move(t, 0.12, dict(_bow(-7), **{"arms.swing": (-14, -14), "head.nod": 24}))            # sees it, small wind-up
    a.move(t + 0.12, 0.20, dict(_lunge(46, 60), **{"rarm.swing": 58, "larm.swing": 58 if hands == 2 else 100,
                                                  "arms.twist": (8, 8), "head.nod": 14}))
    tg = t + 0.36
    a.event(tg, "grab")
    a.move(tg + 0.10, 0.22, dict(_bow(-9), **{"rarm.swing": 92, "larm.swing": 90 if hands == 2 else 0,
                                              "arms.twist": (12, 12) if hands == 2 else (0, 0), "head.nod": 6}))
    a.move(tg + 0.36, 0.18, dict(_bow(3), **{"rarm.swing": 86, "head.nod": 17}))
    return tg, tg + 0.56


def inspect(a, t, t1):
    a.move(t, 0.18, dict(_bow(9), **{"rarm.swing": 108, "rarm.twist": 26, "head.nod": 12, "head.tilt": 10}))
    k, tt = 0, t + 0.42
    while tt + 0.34 < t1:
        s = 1 if k % 2 else -1
        a.move(tt, 0.16, {"rarm.twist": 26 + 13 * s, "rarm.swing": 108 + 7 * s, "head.tilt": 11 * s, "head.turn": -7 * s,
                          "torso.twist": 7 * s})
        tt += 0.40
        k += 1
    a.move(t1 - 0.12, 0.14, dict(_bow(2), **{"rarm.swing": 88, "rarm.twist": 0, "head.tilt": 0, "head.turn": 0, "torso.twist": 0}))
    return t1


def hammer(a, t, t1, n=None):
    """-> list of the moments it hits."""
    n = max(1, int((t1 - t) / 0.40)) if n is None else n
    per = min(0.55, (t1 - t) / n)
    hits = []
    W.release(a, t)
    for k in range(n):
        q = t + k * per
        up = 146 + 14 * (k % 2)
        a.move(q, per * 0.45, dict(_bow(-6), **{"rarm.swing": up, "rarm.twist": 12, "larm.swing": 58, "larm.twist": 18,
                                              "torso.twist": -13, "head.nod": 14}), ease="out")
        a.move(q + per * 0.55, 0.075, dict(_bow(25), **{"rarm.swing": 74, "torso.twist": 11, "head.nod": 22}), ease="in")
        hits.append(q + per * 0.55 + 0.085)
        a.event(hits[-1], "blow")
    a.move(t + n * per, 0.2, dict(_bow(4), **{"rarm.swing": 40, "torso.twist": 0, "head.nod": 12}))
    return hits


def search(a, t, t1):
    """Bends and turns to a new spot about twice a second."""
    y0, k, tt = a.value("root.yaw", t), 0, t
    spots = ((34, 30, 20), (-38, 14, -30), (10, 36, 6), (-20, -6, 38), (44, 22, -16))
    W.release(a, t)
    while tt + 0.30 < t1:
        yw, p, h = spots[(k + int(_rnd(a, 1) * 5)) % 5]
        a.move(tt, 0.17, dict(_bow(p), **{"root.yaw": y0 + yw, "head.turn": h, "head.nod": 12 if p > 10 else -8,
                                         "arms.swing": (p + 18, p + 44) if k % 2 else (p + 50, p + 10),
                                         "arms.raise": (14, 8)}))
        _step(a, tt, 0.2, 0.25 if k % 2 else -0.2, side=0.45 if yw < 0 else -0.45)
        a.event(tt, "step")
        tt += 0.44
        k += 1
    a.move(tt, 0.2, {"root.yaw": y0})
    return back(a, tt, 0.2)


def rattle(a, t, t1):
    W.release(a, t)
    a.move(t, 0.12, dict(_bow(12), **{"arms.swing": (92, 92), "arms.twist": (14, 14), "head.nod": 8}))
    tt, k = t + 0.16, 0
    while tt < t1 - 0.32:
        s = 1 if k % 2 else -1
        a.move(tt, 0.065, dict(_bow(5 + 11 * s), **{"arms.swing": (90 - 9 * s, 90 - 9 * s), "head.nod": 6 + 6 * s,
                                                   "torso.roll": 3 * s}), ease="smooth")
        if k % 2 == 0:
            a.event(tt, "rattle")
        tt += 0.085
        k += 1
    a.move(t1 - 0.30, 0.12, dict(_bow(-10), **{"arms.swing": (44, 44), "arms.raise": (26, 26), "head.nod": -6, "torso.roll": 0}))
    return back(a, t1 - 0.12, 0.2)


def _shove(a, t, t1, dist, pitch, arm):
    W.release(a, t)
    a.move(t, 0.14, dict(_bow(pitch), **{"arms.swing": (arm, arm), "arms.twist": (8, 8), "head.nod": -pitch * 0.4}))
    beat, tt, k = 0.27, t + 0.14, 0
    n = max(1, int((t1 - 0.2 - tt) / beat))
    for k in range(n):                                      # heave and step, not a glide
        s = 1 if k % 2 else -1
        a.move(tt, 0.12, {"lleg.swing": pitch + 30 * s, "rleg.swing": pitch - 30 * s, "torso.pitch": pitch * 1.22,
                          "torso.roll": 4 * s}, ease="out")
        _step(a, tt, 0.17, dist / n, ease="out")
        a.move(tt + 0.13, 0.12, {"torso.pitch": pitch * 0.9})
        a.event(tt, "step")
        tt += beat
    return back(a, max(tt, t1 - 0.2), 0.22)


def push(a, t, t1, dist=3.0):
    return _shove(a, t, t1, dist, 27.0, 112.0)


def tug(a, t, t1, dist=1.6):
    return _shove(a, t, t1, -abs(dist), -20.0, 76.0)


def throw(a, t):
    """-> the moment it leaves the hand."""
    W.release(a, t)
    a.move(t, 0.17, dict(_bow(-15), **{"rarm.swing": 206, "larm.swing": 66, "torso.twist": -28, "head.nod": -8}), ease="out")
    a.move(t + 0.21, 0.08, dict(_lunge(24, 30), **{"rarm.swing": 100, "torso.twist": 24, "head.nod": 4, "larm.swing": -20}), ease="in")
    tr = t + 0.27
    a.event(tr, "throw")
    a.move(tr + 0.03, 0.12, {"rarm.swing": 44, "rarm.twist": 24}, ease="out")
    back(a, tr + 0.34, 0.24)
    return tr


def recoil(a, t, dist=1.1, busy=""):
    W.release(a, t)
    a.move(t, 0.06, _bow(9, head_nod=8))
    a.move(t + 0.06, 0.11, {"torso.pitch": -17, "lleg.swing": -17 + 24, "rleg.swing": -17 - 14, "head.nod": -10})
    _arms(a, t + 0.05, 0.10, {"arms.swing": (52, 46), "arms.raise": (34, 34)}, busy)
    _step(a, t + 0.06, 0.18, -dist)
    a.event(t + 0.2, "step")
    a.move(t + 0.34, 0.2, _bow(-4, head_nod=0))
    _arms(a, t + 0.46, 0.26, {"arms.swing": (14, 14), "arms.raise": (10, 10)}, busy)
    a.move(t + 0.7, 0.2, _bow(0))
    return t + 0.9


def stumble(a, t, dist=1.8):
    W.release(a, t)
    a.move(t, 0.10, dict(_lunge(34, 34), **{"arms.swing": (80, 34), "arms.raise": (46, 58), "head.nod": -16, "torso.roll": 9}))
    _step(a, t, 0.42, dist)
    a.event(t + 0.1, "step")
    a.move(t + 0.15, 0.12, {"torso.pitch": 40, "lleg.swing": 6, "rleg.swing": 74, "torso.roll": -10, "larm.swing": 20, "rarm.swing": 96})
    a.event(t + 0.27, "step")
    a.move(t + 0.32, 0.14, dict(_bow(-10), **{"arms.swing": (30, 30), "arms.raise": (30, 30), "head.nod": 6, "torso.roll": 0}))
    return back(a, t + 0.56, 0.22)


def slump(a, t, t1=None, busy=""):
    a.move(t, 0.12, _bow(-5, head_nod=-6))
    a.move(t + 0.12, 0.34, dict(_bow(17), **{"head.nod": 28, "head.tilt": 6}), ease="smooth")
    _arms(a, t + 0.14, 0.34, {"arms.swing": (19, 17), "arms.raise": (0, 0), "arms.twist": (12, 12)}, busy)
    if t1 is not None:
        return back(a, max(t + 0.7, t1 - 0.28), 0.28, busy)
    return t + 0.5


def stomp(a, t):
    W.release(a, t)
    a.move(t, 0.13, {"torso.pitch": -8, "rleg.swing": 52, "lleg.swing": -8, "arms.swing": (-16, -16), "arms.raise": (18, 18), "head.nod": -8})
    a.move(t + 0.17, 0.06, dict(_bow(15), **{"arms.swing": (8, 8), "arms.raise": (22, 22), "head.nod": 14}), ease="in")
    a.event(t + 0.24, "stomp")
    return back(a, t + 0.52, 0.2)


def cheer(a, t, n=2, busy=""):
    W.release(a, t)
    for k in range(n):
        q, s = t + k * 0.36, 1 if k % 2 else -1
        a.move(q, 0.07, _bow(9))
        _arms(a, q, 0.07, {"arms.swing": (24, 24), "arms.raise": (12, 12)}, busy)
        a.move(q + 0.07, 0.09, {"root.z": 0.75, "torso.pitch": -7, "torso.roll": 7 * s, "legs.swing": (12, -20) if k % 2 else (-20, 12),
                                "head.nod": -12}, ease="out")
        _arms(a, q + 0.07, 0.09, {"arms.swing": (166, 166), "arms.raise": (-30, -30)}, busy)
        a.move(q + 0.19, 0.08, {"root.z": 0.0, "legs.swing": 0, "torso.pitch": 0}, ease="in")
        a.event(q + 0.27, "land")
    return back(a, t + n * 0.36 + 0.08, 0.22, busy)


def laugh(a, t, t1, busy=""):
    a.move(t, 0.10, _bow(-12, head_nod=-16))
    _arms(a, t, 0.12, {"arms.swing": (62, 62), "arms.twist": (46, 46)}, busy)
    tt, k = t + 0.14, 0
    while tt < t1 - 0.25:
        s = 1 if k % 2 else -1
        a.move(tt, 0.075, dict(_bow(2 + 8 * s), **{"head.nod": -4 + 7 * s, "torso.roll": 4 * math.sin(k * 0.8)}))
        tt += 0.095
        k += 1
    return back(a, t1 - 0.2, 0.2, busy)


def tremble(a, t, t1):
    """Added on top of whatever he does."""
    def fn(actor, q):
        if not t < q < t1:
            return {}
        e = min(1.0, (q - t) / 0.15, (t1 - q) / 0.15)
        s, c = math.sin(q * 2 * math.pi * 9.5) * e, math.sin(q * 2 * math.pi * 7.3 + 1) * e
        return {"torso.roll": 1.8 * s, "arms.raise": (2.5 * c, -2.5 * c), "lleg.swing": 4 * s, "rleg.swing": -4 * s, "head.tilt": 2.2 * c}
    a.layer(fn)
    return t1


def cover_mouth(a, t, t1):
    a.move(t, 0.09, dict(_bow(-9), **{"arms.swing": (134, 134), "arms.twist": (38, 38), "head.nod": 3}))
    a.move(t + 0.28, 0.3, dict(_bow(6), **{"head.tilt": 8, "torso.twist": 9}))
    return back(a, max(t + 0.6, t1 - 0.22), 0.22)


def grab_knee(a, t, t1):
    W.release(a, t)
    a.move(t, 0.10, {"torso.pitch": 24, "lleg.swing": 24, "rleg.swing": 88, "arms.swing": (72, 72), "arms.twist": (16, 16), "head.nod": 14})
    tt, k = t + 0.18, 0
    while tt < t1 - 0.36:                                  # hops on the other leg
        a.move(tt, 0.08, {"root.z": 0.34, "torso.roll": 7 if k % 2 else -5}, ease="out")
        a.move(tt + 0.09, 0.08, {"root.z": 0.0}, ease="in")
        a.event(tt + 0.17, "step")
        _step(a, tt, 0.16, 0.12, side=0.3 if k % 2 else -0.26)
        tt += 0.27
        k += 1
    a.move(tt, 0.05, {"root.z": 0.0})
    return back(a, max(tt, t1 - 0.24), 0.24)


def think(a, t, t1, busy=""):
    _arms(a, t, 0.16, {"rarm.swing": 124, "rarm.twist": 38, "larm.swing": 50, "larm.twist": 52}, busy)
    a.move(t, 0.18, {"torso.roll": 5, "torso.twist": 9, "head.tilt": 11, "head.nod": -12, "head.turn": 14, "legs.raise": (5, -5)})
    if t1 - t > 1.0:
        a.move(t + (t1 - t) * 0.5, 0.18, {"torso.roll": -4, "torso.twist": -7, "head.tilt": -6, "head.turn": -16, "head.nod": 6, "legs.raise": (-4, 4)})
    return back(a, max(t + 0.5, t1 - 0.2), 0.2, busy)


def beckon(a, t, n=2):
    a.move(t, 0.12, {"rarm.swing": 98, "rarm.twist": -8, "torso.twist": -8, "torso.roll": 4, "head.tilt": 7})
    for k in range(n):
        a.move(t + 0.16 + k * 0.30, 0.12, dict(_bow(-5), **{"rarm.swing": 150, "head.nod": -8}))
        a.move(t + 0.31 + k * 0.30, 0.10, dict(_bow(6), **{"rarm.swing": 94, "head.nod": 5}))
    return back(a, t + 0.2 + n * 0.30, 0.2)


TALK = {     # hands (swing, raise, twist as left, right), lean, head nod, head tilt
    "calm": (((30, 66), (8, 4), (0, -14), 4, 6, 5), ((62, 62), (6, 6), (-16, -16), 6, 2, -5), ((12, 48), (6, 14), (0, -30), -2, -4, 8),
             ((58, 20), (6, 6), (-20, 0), 3, 7, -7)),
    "beg": (((84, 84), (0, 0), (26, 26), 15, 10, 8), ((100, 100), (0, 0), (30, 30), 21, 0, -8), ((74, 74), (0, 0), (22, 22), 9, 14, 4)),
    "angry": (((10, 98), (16, 0), (0, -6), 13, 9, 4), ((14, 72), (20, 0), (0, -4), 6, 2, -4), ((58, 58), (28, 28), (-10, -10), 15, 6, 0)),
    "happy": (((92, 92), (22, 22), (-24, -24), -6, -6, 7), ((60, 60), (30, 30), (-18, -18), 6, 5, -7), ((30, 128), (14, 0), (0, -10), -4, -9, 9)),
}


def talk(a, t, t1, mood="calm", busy="", feet=True):
    """A new gesture about every half second, with the head and the weight. A line is never said by a statue."""
    G = TALK[mood]
    tt, k, off = t, 0, int(_rnd(a, t) * len(G))
    while tt < t1 - 0.18:
        sw, ra, tw, lean, nod, tilt = G[(k + off) % len(G)]
        s = 1 if k % 2 else -1
        _arms(a, tt, 0.13, {"arms.swing": sw, "arms.raise": ra, "arms.twist": tw}, busy)
        body = {"head.nod": nod, "head.tilt": tilt, "torso.twist": 7 * s}
        if feet:
            body.update(_bow(lean), **{"torso.roll": 3.5 * s, "legs.raise": (3.5 * s, -3.5 * s)})
        a.move(tt + F, 0.14, body)
        a.move(tt + 0.22, 0.10, {"head.nod": nod - 6})
        tt += 0.42 + 0.14 * _rnd(a, tt + k)
        k += 1
    if feet:
        return back(a, t1 - 0.12, 0.22, busy)
    _arms(a, t1 - 0.1, 0.2, ARMS0, busy)
    a.move(t1 - 0.1, 0.2, {"head.nod": 0, "head.tilt": 0, "torso.twist": 0})
    return t1


# ------------------------------------------------------------------ a face goes through the whole body

FEEL = {"shock": "jolt", "scream": "jolt", "terror": "jolt", "worried": "shrink", "sad": "sink", "cry": "sink", "sob": "sink",
        "teary": "sink", "pain": "wince", "dizzy": "sway", "angry": "square", "furious": "square", "evil": "square", "happy": "lift",
        "joy": "lift", "grin": "lift", "love": "lift", "blushing": "shrink", "smug": "cock", "sus": "cock", "blank": "", "neutral": "",
        "talk": "", "sleep": ""}


def react(a, t, face, t1, busy="", feet=True):
    """Let the body follow a face change at t; back to rest before t1. feet False = sitting, riding: upper body only."""
    kind = FEEL.get(face, "")
    if not kind or t1 - t < 0.25:
        return t
    was = {c: a.value(c, t) for c in anim.ALL}                # what he goes back to (a kept pose stays kept)
    if kind == "jolt" and feet and t >= 0:
        return recoil(a, t, 0.55, busy)
    body, arms = {
        "jolt": (dict(_bow(-14), **{"head.nod": -8}), {"arms.swing": (60, 60), "arms.raise": (30, 30)}),
        "shrink": (dict(_bow(8), **{"head.nod": 9, "head.tilt": 9, "torso.twist": 8}), {"arms.swing": (58, 58), "arms.twist": (34, 34)}),
        "sink": (dict(_bow(14), **{"head.nod": 23, "head.tilt": 5}), {"arms.swing": (15, 15), "arms.raise": (0, 0), "arms.twist": (10, 10)}),
        "wince": (dict(_bow(16), **{"head.nod": 14, "head.tilt": 13, "torso.twist": -10}), {"arms.swing": (52, 52), "arms.twist": (40, 40)}),
        "sway": (dict(_bow(-4), **{"torso.roll": 10, "head.tilt": 16}), {"arms.raise": (26, 26)}),
        "square": (dict(_bow(10), **{"head.nod": 9}), {"arms.swing": (-6, -6), "arms.raise": (22, 22)}),
        "lift": (dict(_bow(-6), **{"head.nod": -9, "head.tilt": 7}), {"arms.swing": (34, 34), "arms.raise": (30, 30), "arms.twist": (-14, -14)}),
        "cock": ({"torso.roll": 7, "head.tilt": 11, "head.nod": -5, "legs.raise": (7, -7)}, {"arms.raise": (22, 6), "arms.twist": (18, 0)}),
    }[kind]
    if not feet:
        body = {c: v * 0.7 for c, v in anim._expand(body).items() if not c.startswith(("lleg", "rleg"))}
    slow = 0.30 if kind in ("sink", "shrink") else 0.10
    if kind == "lift" and feet:                               # joy leaves the ground for a moment
        a.move(t, 0.06, _bow(7))
        a.move(t + 0.06, 0.08, {"root.z": 0.38}, ease="out")
        a.move(t + 0.16, 0.08, {"root.z": 0.0}, ease="in")
        t += 0.06
    a.move(t, slow, body)
    _arms(a, t + F, slow, arms, busy)
    end = min(t1 - 0.05, max(t, 0.0) + (1.5 if kind in ("sink", "cock", "square") else 1.0))
    if end - 0.25 > t + slow:
        a.move(end - 0.25, 0.25, {c: was[c] for c in anim._expand(body) if not c.startswith("root")})
        _arms(a, end - 0.25, 0.25, {c: was[c] for c in was if c.startswith(("larm", "rarm"))}, busy)
    return end


# ------------------------------------------------------------------ standing like somebody who is alive

def alive(a, t0, t1, amount=1.0, feet=None):
    """Weight goes from foot to foot every 1.3-2.2 s, the head glances, the chest breathes. Adds to everything else;
    fades out while he travels, sits or lies. feet(t) -> False = no legs (sitting, riding), None = off."""
    marks, tt, k = [], t0 - 1.1 * _rnd(a, 3), 0
    while tt < t1 + 2.5:
        marks.append((tt, (1 if k % 2 else -1) * (0.7 + 0.5 * _rnd(a, k)), 26 * (_rnd(a, k + 50) - 0.5), 9 * (_rnd(a, k + 90) - 0.5)))
        tt += 1.3 + 0.9 * _rnd(a, k + 20)
        k += 1

    def at(t, dur, late=0.0):
        q = max([i for i, m in enumerate(marks) if m[0] + late <= t] + [0])
        m, prev = marks[q], marks[max(0, q - 1)]
        u = max(0.0, min(1.0, (t - m[0] - late) / dur))
        u = u * u * (3 - 2 * u)
        return tuple(prev[i] + (m[i] - prev[i]) * u for i in (1, 2, 3))

    def speed(actor, t):
        d = 0.05
        return math.hypot(actor.value("root.x", t + d) - actor.value("root.x", t - d), actor.value("root.y", t + d) - actor.value("root.y", t - d)) / (2 * d)

    @a.layer
    def _alive(actor, t):
        if t < t0 or t > t1 or getattr(actor, "only_acting", False):      # (motion_report counts real actions without this)
            return {}
        on_feet = True if feet is None else feet(t)            # None = lying, climbing: leave him alone
        if on_feet is None:
            return {}
        e = amount / (1.0 + 2.0 * speed(actor, t))
        w, _, _ = at(t, 0.34)
        _, turn, nod = at(t, 0.20, 0.28)
        br = math.sin(2 * math.pi * t / 2.3 + 6 * _rnd(actor, 9))
        out = {"torso.pitch": 1.1 * br * e, "head.nod": (nod - 1.0 * br) * e, "head.turn": turn * e, "head.tilt": -2.6 * w * e,
               "larm.swing": (4.0 * w + 1.5 * br) * e, "rarm.swing": (-4.0 * w + 1.5 * br) * e, "arms.raise": (1.6 * (1 + br) * e,) * 2}
        if on_feet:
            r = 4.2 * w * e
            out.update({"torso.roll": r, "lleg.raise": -r, "rleg.raise": r, "torso.twist": 3.0 * w * e,
                        "lleg.swing": (1.1 * br + 5.0 * max(0.0, w)) * e, "rleg.swing": (1.1 * br + 5.0 * max(0.0, -w)) * e})
        else:
            out["torso.roll"] = 2.2 * w * e
        return out
    return t1


# ------------------------------------------------------------------ the words for plan.json

VERBS = ("pickup", "inspect", "hammer", "search", "rattle", "push", "tug", "throw", "recoil", "stumble", "slump", "sigh", "stomp",
         "cheer", "laugh", "tremble", "cover_mouth", "grab_knee", "think", "beckon", "kneel", "talk", "slap", "hit", "collapse",
         "tantrum", "play_dead")
# these need the hands: something picked up is no longer carried level from there on
HANDS = ("inspect", "throw", "hammer", "eat", "give", "hold", "pose", "cheer", "wave", "point", "climb", "fall", "fall_back", "hit", "collapse",
         "play_dead", "cover_mouth", "tantrum", "slap", "push", "tug", "rattle", "stumble", "search", "selfie")
# how long each one lasts when the plan gives no "until"
LAST = dict(inspect=1.2, hammer=1.2, search=1.6, rattle=1.0, push=1.6, tug=1.4, laugh=1.2, tremble=1.0, cover_mouth=1.1, grab_knee=1.3,
            think=1.2, kneel=1.2, talk=1.4, slump=1.4)


def play(S, a, t, d, dur, at, beat, hold_item, busy=""):
    """Run one of VERBS from a plan. Returns the moment a camera should react to (or None)."""
    v = d["do"]
    t = max(0.0, t)
    t1 = min(dur + 0.4, at(d["until"]) if "until" in d else t + LAST.get(v, 1.0))
    xy = lambda q: (a.value("root.x", q), a.value("root.y", q))  # noqa: E731
    sfx = lambda q, name, gain: S.effect(q, "sfx", name=name, gain=gain)  # noqa: E731
    if d.get("face"):
        a.face(t, d["face"])
    if v == "pickup":
        tg, end = pickup(a, t, d.get("hands", 2))
        if d.get("item"):
            hold_item(a, d["item"], tg, at(d["drop"]) if "drop" in d else dur)
            if d.get("steady", True):                       # carried level in front of him, also while he runs
                free = [at(e.get("at", 0.0)) for e in beat.get("do", []) if e.get("who") == d.get("who") and e["do"] in HANDS]
                t2 = min([q for q in free if q > tg] + [at(d["drop"]) if "drop" in d else dur + 0.2])
                arm = {"rarm.swing": 90.0, "rarm.raise": -4.0, "rarm.twist": 0.0, "torso.pitch": 3.0}   # upright, or a cake tips
                if d.get("hands", 2) == 2:
                    arm.update({"larm.swing": 90.0, "larm.raise": -4.0, "larm.twist": 14.0, "rarm.twist": 14.0})
                if t2 > end:
                    a.pins = getattr(a, "pins", []) + [(end, t2, arm)]
        for pr in beat.get("props", []):                    # the thing on the floor is gone the moment he has it
            if d.get("from") and d["from"] in (pr.get("name"), pr.get("prop")):
                pr["hide"] = tg
        sfx(tg, "hit_soft_light", 0.5)
        return tg
    if v == "hammer":
        hs = hammer(a, t, t1, d.get("n"))
        for h in hs:
            sfx(h, d.get("sfx", "thud"), 0.55)
        return hs[0]
    if v == "throw":
        tr = throw(a, t)
        a.held = [[i, t0, min(t2, round(tr, 3))] if t0 < tr else [i, t0, t2] for i, t0, t2 in getattr(a, "held", [])]
        sfx(tr, "whoosh", 0.6)
        return tr
    if v == "rattle":
        rattle(a, t, t1)
        for e in [e for e in a.events if e["name"] == "rattle" and t <= e["t"] <= t1]:
            sfx(e["t"], "hit_soft_light", 0.4)
        return t
    if v == "stomp":
        stomp(a, t)
        S.effect(t + 0.24, "dust", pos=xy(t) + (0.0,), n=6, spread=1.4)
        sfx(t + 0.24, "thud", 0.7)
        return t + 0.24
    if v == "stumble":
        stumble(a, t, d.get("dist", 1.8))
        sfx(t + 0.1, "hit_soft_light", 0.5)
        return t + 0.1
    if v == "recoil":
        recoil(a, t, d.get("dist", 1.1), busy)
        sfx(t + 0.05, "whoosh", 0.35)
        return t + 0.1
    if v == "slap":
        A.slap(a, t, side=d.get("side", "r"))
        sfx(A.slap_contact(t), "punch_light", 0.8)
        return A.slap_contact(t)
    if v == "hit":
        FL.hit_react(a, t, side=d.get("side", 1), scene=S)
        return t
    if v == "collapse":
        FL.collapse_sit(a, t, scene=S)
        sfx(t + 0.05, "thud", 0.6)
        return t
    if v == "play_dead":
        FL.death_drop(a, t, scene=S)
        sfx(t + 0.13, "bodyfall", 0.8)
        return t + 0.13
    if v == "tantrum":
        J.tantrum_hops(a, t, n=d.get("n", 3), scene=S)
        return t
    if v == "talk":
        talk(a, t, t1, d.get("mood", "calm"), busy, d.get("feet", True))
        return None
    if v == "cheer":
        cheer(a, t, d.get("n", 2), busy)
        return t + 0.16
    if v == "sigh":
        slump(a, t, t + 1.3, busy)
        return None
    if v == "slump":
        slump(a, t, None if d.get("keep") else t1, busy)
        return None
    if v == "kneel":
        kneel(a, t, t1, keep=d.get("keep", False))
        return None
    if v == "beckon":
        beckon(a, t, d.get("n", 2))
        return None
    if v in ("push", "tug"):
        (push if v == "push" else tug)(a, t, t1, d.get("dist", 3.0 if v == "push" else 1.6))
        return t
    if v in ("laugh", "think"):
        (laugh if v == "laugh" else think)(a, t, t1, busy)
        return None
    {"inspect": inspect, "search": search, "tremble": tremble, "cover_mouth": cover_mouth, "grab_knee": grab_knee}[v](a, t, t1)
    return None
