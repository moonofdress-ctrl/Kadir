# Cutout Billions Shorts

About 55-second vertical "how X makes money" Shorts: cartoon characters (drawn heads with 13 expressions,
15 poses each) in cinematic 3D-rendered sets, made by our own shot-list engine. The how-to is the skill
`cutout-billions-shorts` (`~/.claude/skills/cutout-billions-shorts/SKILL.md`); this folder holds the work.

- `engine/`: `make.py` (one command: align, pace, plan, build, sheet, render, finish, mix, captions, encode),
  `timeline.py` (cues -> times, checks), `build.py` (Blender scene), `stills.py`, `finish.py` (film finish,
  from ESCAPEMENT, MIT), `library.py` (measures poses and faces). The skill's `scripts/` is an installed copy:
  after changing the engine here, copy it there (`cp engine/*.py ~/.claude/skills/cutout-billions-shorts/scripts/`).
- `library/`: characters (`viewer`, `friend`), sets (apartment five + bank, office, store, street, trading,
  boardroom, vault), props, sound effects.
- `<slug>/`: one Short: `script.md`, `shotlist.json`, `audio/`, `assets/`, `prompts_*.md`; `build/` and
  `renders/` are not in git.

Run from this folder: `python -I engine/make.py <slug>` (all steps) or name steps:
`python -I engine/make.py netflix-money plan build sheet`.
Render speed: about 3.5 s a frame (Eevee, depth of field, motion blur): 55 s of film is about 90 minutes.

Shorts so far: `netflix-money` (v4, the first through the engine), `credit-card-money`, `coca-cola-dollar` (in work).

## Where we are (30 Nov 2026): the two finished Shorts use the film scripts, not the engine

Both finished Shorts are single Blender scripts where every frame is a function of time:
`credit-card-money/test3d/film.py` (credit card; the Netflix film exec's its first part) and
`netflix-money/film3d/film.py`. Voice is Higgsfield Arthur at 1.25x; a Short is never shorter than 61 s.

- Stills (look first, never render "to see"): `blender --background --factory-startup --python <film.py> -- stills 12.5,30.2 40`
- Frames: `-- events`, then `-- anim 0 64` (skips frames that exist; delete changed ranges with
  `python -I credit-card-money/test3d/drop_ranges.py <episode> 34.5-38.1 ...`). One Blender process at a time.
  Env: `FILM_RT=0`, `FILM_SAMPLES=16` (8 for stills); for Netflix also `SHORT_EP=<full path of netflix-money>`.
- Finish (grade, captions, sound, MP4): `python -I credit-card-money/test3d/film_post.py <episode> frames <episode>`
- Check without watching: `python -I credit-card-money/test3d/audit.py <episode> <mp4> [sheet.jpg]`
- Second angles inside a shot are `ins(t0, t1, camera keys, fstop)` near the end of each film.py.
- Not in git: `build/` (frames, about 7 GB an episode) and `renders/` (the MP4s). A new PC renders all frames
  again (about 1.5 hours an episode) before it can change one part.
- Third Short, `coca-cola-dollar` (branch `shorts/coca-cola-contract`, started 30 Nov on the second PC): script approved by the user;
  `film3d/film.py` has all six sets, six puppets, every shot and three second angles, blocked on a DRAFT timeline (no voice yet).
  All 23 painted pictures are in `assets/art` (how they were made: the top of `assets/art/prompts_art.md`).
  `python -I coca-cola-dollar/film3d/prep.py` makes the textures and the draft timeline; `python -I coca-cola-dollar/film3d/check.py`
  renders 21 check stills onto `build/sheet_1.jpg` (the last one is kept as `storyboard_draft.jpg`).
  Owed: the user's `audio/voice_arthur.wav` and `audio/asides_dylan.wav` (texts beside them), then align, pace, `build_audio.py`,
  `check.py` again on the real clock (every shot, and more second angles where a view holds over three seconds), frames,
  `film_post.py coca-cola-dollar frames coca-cola-dollar` with `FILM_KEYWORDS` set for this script's key words.
  The one-dollar price is sourced (script.md, Check before you publish).
- State: credit card Short uploaded by the user on 30 Nov; Netflix Short had a last polish pass the same day
  (city insert at line 6, close-up in aside 3, wider tower insert).

## Lessons from the Coca-Cola Short (30 Nov 2026; copy into the skill's SKILL.md on the PC that has it)

Each of these cost a render round. The first still sheet of a new film had every one of them.

- **A box that moves is made at the origin.** `box()` without a parent bakes its place into the mesh, so a later
  `o.location = ...` puts it somewhere else and it silently vanishes. Make it at `(0, 0, 0)` (or give it a parent) and move it per frame.
- **Paper is not lit by its own picture.** A near-white texture (a page, a scroll, a label) with `img_mat(..., emit=0.4)` burns out
  to plain white under the key light. Use `emit` about 0.08 for paper and keep the set's key under about 200 W near it.
- **The frame is narrow.** At a 30 mm lens the picture is about two thirds as wide as the camera is far. Two people side by side
  need the camera 4 m back or the people within 1.4 m of each other; three need a 28 mm lens and 4.5 m. Place the cast for the
  frame first, then the furniture.
- **Someone behind a counter or a bench stands on a hidden step**, high enough that the chest clears the top; otherwise only a
  hat shows.
- **Nothing crosses what must be read.** A window that something is seen through has no bars in the middle; a number or a word
  is not placed over a face or a busy map.
- **The top half of a wide shot is never one flat colour.** Give the set a wall with a rail and lamps hanging in the frame.
- **An action is not started on the last word of a line.** The next line's shot begins about half a second later, so it is cut
  off. Start it one or two words earlier and let it land on the word.
- **Words are looked up with alternatives.** Whisper writes numbers its own way ("$1", "12", "1,000"): `wm(line, "twelve", "12")`.
- **Check stills are named by words, not seconds** (`film3d/check.py`), so the same check works on the draft timeline and the real one.
- **A torso is asked for without sleeves.** A generated torso with sleeves doubles the puppet's ink arms. A puppet's torso takes
  its height from its picture (`th()` in the Coca-Cola film), not from a fixed number: painted art is not shaped like the stand-ins.
- **Generated art comes four to a sheet on white**, and `film3d/cut_sheet.py` cuts it apart by a flood fill from the border.
  A global white key (what `compose_art.py` does when a picture has no transparency) eats shirts, labels and lenses.
- **Frame one is the whole idea.** The first draft opened on a man at a desk; the fix was to put the three things the first
  sentence is about (the dollar, the seller, the country) in the first frame, with the number on screen before it is spoken.
- **One place is used for at most two lines.** A third visit reads as a repeat; the biggest number of the film gets a set of its own.
- **Each set has its own wall colour**, and it is not the colour of the furniture: a brown room with brown wood and a brown jug is one blob.
- **`-- preview [t0 t1] [scale%]`** renders every third frame small into `film/preview`: look at motion there, never in full frames.
