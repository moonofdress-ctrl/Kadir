# Expression sheets (ChatGPT / GPT Image): one PNG per expression, per character

Goal: replace the code-drawn faces with drawn ones in the style of bold, readable cartoon explainer Shorts:
big expressive eyes with thick outlines and eyelids, mouths drawn as filled shapes (dark mouth interior,
white teeth, pink tongue where open), bold eyebrows. Clean, simple, very readable at phone size.

**Every image:**
- Use the existing head as the exact base: `assets/viewer_head.png` for the viewer, `assets/friend_head.png`
  for the friend. Keep the same head shape, size, outline weight, hair, ears and (friend) beard. Change only
  the face.
- The same framing in every image: square 1254x1254 PNG, **transparent background**, front view, the head
  centred and the same size and position as in the base head image. Head only, no neck, no body.
- Flat 2D cartoon, thick dark-navy outline, flat colours. No text, no logo, no watermark.
- Face features: two large oval eyes (white with dark pupils and a small white glint), bold dark eyebrows,
  a small simple nose line or none, the mouth as described. Cheeks may get a soft pink blush where noted.

Save into `assets/faces/` with these exact names: `<who>_<expression>.png`, where `<who>` is `viewer` or `friend`.

## The 13 expressions (draw each for both characters = 26 images)

1. `neutral`: calm, eyes open looking at the viewer, small closed straight mouth.
2. `happy`: friendly closed-mouth smile, relaxed brows, light blush.
3. `grin`: wide open grin showing the top row of white teeth, eyes squinted happily into upward arcs, blush.
4. `laugh`: eyes shut as happy upward arcs, mouth wide open laughing (dark inside, pink tongue), blush.
5. `shock`: eyes wide and round with tiny pupils, brows shot high, mouth a tall open oval.
6. `worried`: brows tilted up in the middle, eyes a bit wide, wobbly small frown, one blue sweat drop at the temple.
7. `sly`: half-closed smug eyelids, one brow raised, lopsided smirk to one side.
8. `side_eye`: eyes looking hard to the side (pupils at the corner), flat unimpressed mouth, lids half down.
9. `angry`: brows slanted down hard toward the nose, gritted teeth showing in a wide clenched mouth.
10. `confused`: one brow up one brow down, eyes looking up to the side, small mouth pushed to one side.
11. `talk_a`: neutral talking face, mouth open in a medium rounded "ah" shape (dark inside, a little tongue).
12. `talk_b`: neutral talking face, mouth half open in a smaller "oh/ee" shape, showing a few top teeth.
13. `blink`: like `neutral` but both eyes closed (two curved lines).

## Message to type in the Codex thread

> Read `channel-system/shorts/netflix-money/prompts_faces.md` and make all 26 images it lists, using
> `assets/viewer_head.png` and `assets/friend_head.png` as the base heads. Save them as transparent PNGs in
> `channel-system/shorts/netflix-money/assets/faces/` with exactly those file names. Keep the head, hair and
> framing identical across a character's images; change only the face.
