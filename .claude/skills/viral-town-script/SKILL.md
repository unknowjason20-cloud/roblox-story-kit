---
name: viral-town-script
description: Write a short (30-60 s) "In this town..." story script using patterns found in 76 real YouTube hit and flop scripts. Use this first when the user asks for a script, a hook, video ideas, or "make it viral", or wants a script checked or improved. For stories over 60 s, use it together with town-story-scripts.
---

# Viral town script

Built from research: 33 hit and 43 flop scripts from 9 YouTube channels. A hit got 2x or more of
its channel's usual views, a flop got half or less.

These are patterns, not proof. Never promise views. Talk to the user in short, plain sentences.

## Step 1. Read what already happened

Read `my-notes/what-works.md`. The user's own results beat everything below.

## Step 2. Pick the idea (this matters most)

One channel used nearly the same script twice with a different creature: 1.59M views against 12K.
So never start writing from a weak idea. If the user has none, offer 3 and let them choose.

A good idea says yes to all five:

1. **One breath.** A child can repeat the rule after hearing it once. No levels, missions, points or lore.
2. **It costs something.** Someone is taken, forgotten, banned, hurt or found out.
3. **It touches normal life.** School, mom, bedtime, a pet, a crush, a best friend, a birthday.
4. **It hits me.** I can finish: "But my ___ ..." or "Everyone except me."
5. **It hides a wrong belief.** Something everyone in town believes turns out to be false.

Say no, or rework it, when the idea is:

- only a place ("everyone lives in the desert") or only a cute effect ("laughs earn seashells")
- a list of jokes with no problem for the narrator
- a retelling of a known show or game (4 of inmytown's 6 flops retold Ninjago or Naruto)
- a close copy of an earlier video, even the user's own. Four close copies flopped in the research. A true next
  episode that moves the story on can work.
- about lying. Very crowded.

Search YouTube for the rule in two or three wordings if you can. Say what you checked.

## Step 2b. The story recipe (wins over the rest of this file)

- **The user's own idea or memory first.** Ask. Only then offer three, each with a different feeling: one funny, one scary, one
  adventure. Say which feeling the last video had and don't repeat it.
- **One big thing you can see**: a giant, a hole, a string, the sea leaving. If the idea cannot be drawn as one picture, drop it.
- **One wish in one sentence** ("I want to save my brother's birthday"), said or shown in the first 10 s.
- **A clock**: a time, a number that runs out, something coming closer.
- **Two or three tries that fail**, each for a different reason, each making it worse. Between two events fits "so" or "but",
  never "and then".
- **A small early detail solves the end.** It is his own odd habit or thing, not luck and not a grown-up.
- **The end changes how the start looks.** Never say the lesson out loud.
- **Don't repeat yourself:** not the same twist, feeling or first picture as the last two videos.
- **Every line is something a body can do.** Write the verb next to each line. Two "is/feels/looks" lines in a row: rewrite.
- **Length follows the story**: mostly 45 to 60 s. One test of 75 to 120 s, if the story has enough tries. Longer is not proven
  to work better.
- The beats below are one shape, not the law.

## Step 3. Write these six beats

Times are for 45 s. Budget about 4.2 words a second: 30 s = 125 words, 45 s = 190, 60 s = 250.

| Beat | Time | Job |
|---|---|---|
| 1. Rule | 0-4 s | "In this town, [rule]." Then the cost, at once. First sentence 11 words or fewer. |
| 2. Proof | 4-9 s | One quick example of the rule hitting somebody. Funny or creepy, very exact. |
| 3. But me | 9-15 s | The rule now threatens me or someone I love. |
| 4. Try | 15-28 s | I do something. It gets worse. Two people talk, and one asks a question. |
| 5. Flip | 28-40 s | What the town believed was wrong. Use something the viewer already saw. |
| 6. Last line | 40-45 s | Shows what the flip means. Then stop. No moral. |

**HUSS HUSS HUSS (a choice).** If the story has somebody going all out, write it as its own sentence, exactly `HUSS HUSS HUSS!`, where
somebody goes all out:

- twice in a row right after beat 1 ("Ring one, and you're taken. HUSS HUSS HUSS! HUSS HUSS HUSS!");
- once or twice in beats 4 and 5, when somebody runs, pulls, pushes or climbs ("I pulled. HUSS HUSS HUSS! It was stuck.");
- once as the very last thing, after the last line, if somebody could be running.

Never in a quiet or sad moment. The words don't count for the word budget, but each `HUSS HUSS HUSS!` takes about a
second: at 45 s with five of them, write 170 words instead of 190.

Flips that worked (learn the shape, never reuse the story):

- the danger was the protector, or the protector was the danger
- the person I trusted already knew
- the thing that made me weak is the only thing that works
- the rule exists to hide one person's secret

## Step 4. Line rules

- "I" is always the channel's main character (`main_character` in `settings.json`): the same kid in every video. Never
  write a different narrator. The town, the rule and the other people change.
- Sentences of about 8 words. One picture per sentence.
- Exact details: "40 steps", "a gold car", "smelling like strawberries". Not "something strange".
- Give one line or object early and let it mean something new at the end.
- Real talk between characters, with at least one question.
- At most three named people.
- Kid-safe. Original names, creatures and plot. Never copy a line from the research scripts.
- Everything named must be possible to show. Check `bounce/STORY_PIPELINE.md`. If something must be built, say so.

## Step 5. First picture

Write one line: what moves in the very first frame? It is this story's own most striking moment, and it looks different from the
last two videos. It must show the rule happening. Not an ordinary street, not a kid standing still, not a black or blurry frame.

## Step 6. Check it

Save to `scripts/<name>.md` with the narration under a `## Script` heading, then run:

    python .claude/skills/viral-town-script/check_script.py scripts/<name>.md

It checks the countable things only. Then judge these yourself, honestly:

- Can I say the rule in one breath?
- By a third of the way in, is it personal?
- Does the flip surprise, and does it make sense looking back?
- Would I be sad to lose any sentence? If not, cut it.
- What does he want, what is the clock, which tries fail? One line each. If one is missing, it is not a story yet.
- Is the feeling, the twist and the first picture different from the last two videos?

Fix the weak spots before showing the user.

## Step 7. Show the user

Give the title, the script as plain text, the first picture and anything that must be built. Then ask whether to
change something or make the video. Do not start the video without a yes.

## What did not matter in the research

Don't fix these to "make it viral": talking faster, making it longer or shorter, saying "I" sooner, repeating the
first line at the end, or adding a giant monster. Hits and flops had them about equally.

The fast, high voice and HUSS HUSS HUSS are the same: they are how this kind of video sounds,
but flops have the voice too and few hits have HUSS. Be honest about that if they ask why a video did not take off.

## After posting

Ask for the views after 7 days and add them to `my-notes/what-works.md` under "My own videos".
