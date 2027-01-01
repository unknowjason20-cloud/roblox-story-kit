---
name: camera-and-acting
description: How to stage a town story video so the camera flows and the characters really act ("style" 2, every new video). Use when writing or fixing plan.json shots and actions, when a video feels like random cuts, stiff, dangling or lifeless, or when the user asks for better camera or animation.
---

# Flowing camera, real acting

Two things make this kind of video look cheap: random cuts, and a hero who only stands there and dangles. Successful story Shorts
use about 1.2 s a shot, but with several long travelling shots between the short ones. Better movement makes the video better. It is
not a promise of views: the idea does more.

`"style": 2` at the top of plan.json switches it on (`make_video.py new` writes it). Old plans without it stay exactly as they were.

## Plan the video in this order

1. **Per scene: what does he want, what does he DO about it, what happens to him?** Write one verb per line of the script. "Is sad"
   and "looks" are not verbs. If a line has none, change the picture (or tell the user the line is weak).
2. **Join lines that happen in one place into one beat**, up to about 10 s. One beat = one possible unbroken shot in one place. Another place needs a new beat.
3. **Choose the 2 to 4 long shots** of the video (2 to 8 s each): the chase, the big reveal, two people who want different things.
   The rest are shorter normal shots.
4. **Give every camera move one reason**: follow somebody, go from the doer to the one who reacts, show how big it is, or hide a
   change of place. No reason = `"move": "hold"`.
5. Look at it: `python bounce/tools/boxview.py bounce/clips/<name> <beat numbers>` draws a beat as blocks in seconds. Fix the
   staging there before any real preview.
6. `make_video.py check` ends with ACTING AND CAMERA. Fix every LOOK, unless the story needs it.

## Acting

Words for `"do"` (all options: top of `bounce/moves/doing.py`):

| he wants to | words |
|---|---|
| handle a thing | `pickup` (item, from), `inspect`, `throw`, `give`, `eat`, `hold` |
| work, force | `hammer`, `push`, `tug`, `rattle` (door), `search`, `climb`, `huss` |
| talk | `talk` with `"mood": "calm" / "beg" / "angry" / "happy"`, `point`, `beckon`, `kneel` (to a child), `wave` |
| react | `recoil`, `stumble`, `slump`, `sigh`, `cover_mouth`, `tremble`, `stomp`, `laugh`, `cheer`, `think`, `grab_knee` |
| get hit | `hit`, `slap`, `collapse`, `play_dead`, `tantrum`, `fall`, `fall_back` |

- **Every action gets a reaction** from somebody else 0.1 to 0.3 s later. He takes the cake, Ben recoils.
- **Something real at least every 2 s** while the hero is in the picture.
- Whoever speaks or is spoken about gets `talk` for the length of the words, not a face and a stare.
- `face` now moves the body by itself (sad sinks, joy hops, shock jumps back). `"body": false` keeps it to the face.
- Walk to things, take them, carry them. Nobody appears next to a thing already holding it.
- Two people never do the same thing at the same moment, except as a joke.
- Bodies have no elbows or knees. Avoid drinking, typing, crossed arms and hands on hips in close-up.

## Camera

**The travelling shot** (`ride`): a list of stops, one shot, no cuts. The camera glides through them and keeps following the
people by itself.

```
"shots": [{"at": 0, "ride": [
  {"at": 0,        "on": "ben",          "size": 0.36, "az": 10,  "world_az": true, "height": "chest"},
  {"at": "w3",     "on": ["ben", "jax"], "size": 0.5,  "az": 0,   "world_az": true, "height": "shoulder"},
  {"at": "w8",     "on": "ben",          "size": 0.62, "az": 20,  "world_az": true, "height": "chest"},
  {"at": "w16",    "on": "jax",          "size": 0.5,  "az": -22, "world_az": true, "height": "shoulder"},
  {"at": "w22",    "on": ["ben", "jax"], "size": 0.4,  "az": -62, "world_az": true, "height": "chest"},
  {"at": "w24+.5", "on": ["ben", "jax"], "size": 0.24, "az": -40, "world_az": true, "el": 24}]}]
```

(What it shows: a close look at Ben, back to both of them, Ben begging, Jax grabbing something, then the chase from further away: one
shot, no cuts.)

- `world_az`: 0 looks from the open side (+y), minus = from the left, plus = from the right. Use it in rides, so a turning body
  does not turn the camera. Change it by at most about 60 degrees a second.
- `size` = part of the picture height the person fills. 0.24 wide, 0.4-0.5 medium, 0.62 close, 0.8 face.
- `on` can also be `"prop:cake"` or a spot `{"x": 4, "y": 2, "w": 3, "h": 4}`.
- Two stops with the same numbers = the camera rests. After a fast travel give it 0.4 s or more on the face.
- Look at the whole ride with `boxview.py --mp4` before drawing it.
- At most one stop every 0.35 s, usually 0.6 to 1.2 s.
- Give each person room: 4 studs or more apart, or the camera brushes past a shoulder.

Other shots:

| want | write |
|---|---|
| calm normal shot (default now) | nothing: it creeps in 6 % and drifts, no lunge |
| pull back: he is alone, it is bigger than we thought | `"move": "pull", "amount": 0.3` |
| circle a decision or a discovery | `"move": "orbit"` |
| run along | `"follow": true` |
| past one person's shoulder at the other | `"over": "jax", "on": "ben"` |
| go to another place in one fast turn | `"out": "right"` on the last shot, `"in": "right"` on the first shot of the next beat |
| nervous, chased | `"handheld": 1` |
| a real hit | `"kick"` / `"punch"`, or `"jump_in": true` (the old lunge). Two or three times a video, not every cut |

**Rules**
- 5 to 9 cuts in 10 s on average. Short shots (0.6-1 s) for jokes and lists, long ones for chases and feelings. Never the
  same length three times in a row.
- Cut on a movement, not on a pause.
- Whoever runs to the right keeps running to the right in the next shot. Two people who talk keep their sides.
- Not everything from the front: a third of the shots from the side, over a shoulder or from behind. `"back_ok": true` when
  we should see his back.
- Not more than 60 % pushes. End a scene with a pull back or a travel now and then.
- Start of a move, middle and end must all be good pictures: look at all three in boxview.

## Opening

Start with this story's own most striking moment, already moving on frame 1. A different opening in every video.
`"swoop": {"from": [x, y, z], "look": [x, y, z], "dur": 0.8}` on a normal shot flies the camera in from that spot. The places in this
kit are small, so stay low (z under about 20) and look at the preview: from too high you see where the set ends.
