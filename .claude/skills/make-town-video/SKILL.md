---
name: make-town-video
description: Make a finished vertical "In this town..." Roblox-style story Short from an idea or a script, start to finish (script, characters, staging, voice, checks, render). Use when the user says "make a video", "make the voice", "make the pictures", "make the final video", gives an "in this town / in this world" idea, pastes a script, or says "render it". Talks to the user like a beginner and does all the commands for them.
---

# Make a town story video

The user talks; you do the work. Keep them posted in short, friendly lines ("Writing the script...", "Now drawing
the video, this part takes a while"). Never show them JSON or code unless they ask.

## 0. Ready?

If `settings.json` is missing or a command says something isn't installed, use the `setup` skill first.

## 1. The story

- **They pasted a script:** use it word for word. Only change it if they ask. If a line names something the engine
  can't show (see step 3), tell them which line and suggest a small rewording.
- **They gave an idea:** write the script with the `viral-town-script` skill (stories over 60 s: together with `town-story-scripts`). Show them the script (just the text,
  plus the title) and ask "Want me to make this, or change anything?" Wait for a yes.
- **They have nothing:** use `viral-town-script` to pitch 3 ideas (or as many as they ask for) and let them pick.
- **Length:** for a first video suggest 45-60 seconds (renders faster). Default otherwise ~90 s.
- Pick a short folder name: lowercase, underscores (`nose_grows`).

## 2. Start it

```
python make_video.py new <name> --text "<the whole script>"
python make_video.py cast
```

That makes `bounce/clips/<name>/` with `script.txt` and a starter `plan.json` (one beat per sentence).
The hero (`main_character` in `settings.json`) is already in the plan as `hero` and plays the story's "I" in every video.
Look at `assets/cast_lineup.jpg` to choose the others. Ask the user only if they care ("Want to pick the
characters, or should I?"). Need someone who doesn't exist (a coach, a robot kid)? Use the `new-character` skill.

## 3. Stage it: write plan.json

Before the first video in a session, read:
1. `bounce/STORY_PIPELINE.md` (all rules: hooks, sets, props, verbs, checks): the whole file.
2. The docstring at the top of `bounce/tools/plan_story.py` (the plan.json format and every verb).
3. `examples/demo/plan.json` (a small working example of the format, in the older, simpler camera style) and
   `examples/cookie_house/plan.json` (a whole film with the newer moving camera, growing people and a house that breaks).
4. The skill `camera-and-acting`: how people act and how the camera moves in every new video. Where it differs from
   the pipeline file, it wins.

Then fill in every beat:
- `"cast"`: role -> character name. Keep `hero` as `new` wrote it, add the others (`{"hero": "jax", "mia": "mia"}`).
- Each beat: `"set"` (the place the line names: school_front, school_hall, cafeteria, bedroom, driveway, park,
  playground, dining_room, doctor_office, north_pole, baseplate, ...), `"place"` (where everyone stands:
  `[x, y, yaw]`, yaw 0 faces the camera), `"do"` (actions on words: `"at": "w3"` = the 4th word of that beat).
- **Beat 1 is the hook:** the rule happening with big motion from the first frame (run, fall, crash, crowd...).
- Every object, place and action a line names must be on screen (props, `hold`, verbs). See STORY_PIPELINE.
- **Join lines that play in one place into one beat** (up to about 10 s), so the camera can travel instead of cutting.
- Write the `"shots"` yourself: two to four travelling shots (`"ride"`) in every video, the rest short. Automatic shots are
  only for drafts. Look at every beat with `python bounce/tools/boxview.py bounce/clips/<name> <beat>` first. Sizes are `wide`, `medium`, `close`, `xclose`.
- Busy places get extras automatically; `"life": [walkers, groups]` changes it (`[0, 0]` = nobody).
- If no set fits a place in the script, you can build one (STORY_PIPELINE "Making and keeping new sets"), or pick
  the closest set. Tell the user which.

## 4. Voice

```
python make_video.py voice <name> --target <seconds>
```

Uses the voice in settings.json (free Microsoft voice by default; falls back to free Kokoro if that fails).
`--target` is the length they wanted. If the user recorded their own voice, put it at
`bounce/clips/<name>/audio/vo_raw.mp3` first; it always wins. `--redo` makes a fresh voice after a script change.

## 5. Check and fix (repeat until 0 problems)

```
python make_video.py check <name>
```

Fix **every** problem it lists in plan.json, then run it again. What the tags mean and how to fix each is in
STORY_PIPELINE section 5 (PICTURE, BACK, BLOCK, INSIDE, EDGE, TINY, CLIP, HOOK). Typical fixes: turn people to face
the camera, move them apart, give a shot a different `az` or size, fewer extras (`life`).

## 6. Preview and look

Tell the user: "Making a quick preview so I can check how it looks (a minute or two)."

```
python make_video.py preview <name>
```

Then **look at the contact sheets yourself**: `bounce/clips/<name>/sheet_01.jpg`, `sheet_02.jpg`, ... (one row = a
few seconds). Check: the right place for each line, faces visible, nobody tiny or cut off, no camera inside a wall,
the hook moves. Fix what's wrong in plan.json, then check + preview again. One or two rounds is normal.

You can offer the preview to the user too: `bounce/clips/<name>/out.mp4` (small, quick quality).

## 7. Final

Tell the user: "Now drawing the full-quality video. This is the slow part: roughly 5-30 minutes depending on the
length and your computer. I'll tell you when it's done."

```
python make_video.py final <name>
```

Run it in the background if you can. If the computer struggles, set `"render_jobs": 1` in settings.json.

## 8. Done!

- Tell them the file: `bounce/clips/<name>/out.mp4` (1080x1920, ready for YouTube Shorts / TikTok). Open the
  folder for them if you can.
- Say what you checked (the pictures) and what you could not (you can't hear it): ask them to listen to the voice and the
  music.
- **Music:** the town tune (`music/town_music.mp3`) is under every video by itself, quieter than the voice. Another song for
  one video: save it as `bounce/clips/<name>/audio/music.mp3` (no singing!). For all videos: put the file in `music/` and its
  path in `settings.json` under `"music"`. Louder or quieter: `"music_db"` (14; bigger = quieter). To loop only a part of a song on the
  beat: `python audio_tools/loop_music.py <song> <from s> <to s> <out.wav> <length s>`. Then `python make_video.py post <name>`.
- Want changes? Small sound/caption changes: `post`. Picture changes: edit plan.json, `check`, then `final` again.
