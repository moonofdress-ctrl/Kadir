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
  `film3d/film.py` has all five sets, six puppets and every shot, blocked on a DRAFT timeline (no voice yet).
  `python -I coca-cola-dollar/film3d/prep.py` makes the textures and the draft timeline; `python -I coca-cola-dollar/film3d/check.py`
  renders 21 check stills onto `build/sheet_1.jpg` (last one kept as `storyboard_draft.jpg`).
  Owed: the user's `audio/voice_arthur.wav` and `audio/asides_dylan.wav` (texts beside them), then align, pace, `build_audio.py`,
  re-check every shot on the real clock, second angles (`ins`), frames, `film_post.py` (its caption key words and output name
  are still the credit card's). Painted art is optional: `assets/art/prompts_art.md`; code-drawn stand-ins are used until then.
  Before publishing, open a source for the one-dollar price (script.md, Check before you publish).
- State: credit card Short uploaded by the user on 30 Nov; Netflix Short had a last polish pass the same day
  (city insert at line 6, close-up in aside 3, wider tower insert).
