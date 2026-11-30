# Art for the Coca-Cola Short

**Done on 30 Nov 2026.** All 23 pictures below are in this folder. They were generated with Canva's image generator from these
descriptions, with nine of the channel's existing pictures as the style reference, four objects to a sheet on a white ground, and
cut apart with `python -I coca-cola-dollar/film3d/cut_sheet.py <sheet.png> 2x2 name1,name2,name3,name4` (it removes the ground by
a flood fill from the border, so a white shirt or label stays). Torsos must be asked for as SLEEVELESS: a torso drawn with sleeves
doubles the puppet's ink arms. To redo one picture, generate it again and cut it the same way, then run `prep.py`.

Make each image below and save it as a PNG with a transparent background, with exactly the file name given, into this folder:

`channel-system\shorts\coca-cola-dollar\assets\art`

Some PNGs are already in that folder (hero_torso, hero_beanie, bill_body, banker_hat, banker_mustache, owner_glasses and others). Do not change or overwrite them. Look at them first: the new images must match their style exactly.

Until a picture exists, the film uses a plain code-drawn stand-in with the same job (`film3d/draw_parts.py`), so the film runs with any number of these done. After adding pictures run `python -I coca-cola-dollar/film3d/prep.py`.

## Style for every image

- The same flat painted cartoon style as the existing PNGs: a thick, even, dark navy outline (#0E1228), flat colour with one soft shadow tone and one small highlight, slightly wobbly hand-drawn edges. Friendly, simple, readable when small on a phone.
- Straight front view unless a line says otherwise, centred, the subject filling about 85% of a square 1024 x 1024 canvas.
- Fully transparent background. No floor, no cast shadow, no frame.
- No text, no letters, no numbers, no logos, no brand marks anywhere. Nothing may look like a real company's logo, bottle or lettering: no script writing, no red disc, no curved "contour" bottle.
- The story is set in the United States around 1900: clothes and objects of that time.
- These are separate parts for paper-puppet characters. Where a line says "no head, no arms, no legs", draw only the garment: the head, hands, arms and legs are added later in code.

## Images

1. `boss_torso.png`: the body of a proud soda-company owner of 1899. A cream linen three-piece suit, a white shirt, a red bow tie, gold buttons and a gold watch chain across the waistcoat. Stout. No head, no neck, no arms, no legs.
2. `boss_hat.png`: a straw boater hat with a red band, seen from the front. Hat only.
3. `boss_mustache.png`: a big brown walrus moustache. Moustache only.
4. `lawyer_a_torso.png`: the body of a tall thin lawyer of 1899. A brown wool suit with a waistcoat, a high white collar and a dark tie. Tall and narrow. No head, no neck, no arms, no legs.
5. `lawyer_a_hat.png`: a brown bowler hat with a tan band, front view. Hat only.
6. `lawyer_a_glasses.png`: small round wire spectacles. Glasses only.
7. `lawyer_b_torso.png`: the body of a short round lawyer of 1899. A navy suit with a waistcoat, a high white collar and a dark tie, a pocket handkerchief. No head, no neck, no arms, no legs.
8. `lawyer_b_hat.png`: a navy bowler hat with a gold band, front view. Hat only.
9. `judge_torso.png`: the body of a judge in a plain black robe with a white collar. No head, no neck, no arms, no legs.
10. `judge_hair.png`: an old man's hair seen from the front: a bald crown with two puffs of grey-white hair at the sides. Hair only, the face area left empty and transparent, shaped to sit on a round head.
11. `judge_glasses.png`: half-moon reading glasses. Glasses only.
12. `jerk_torso.png`: the body of a soda-fountain clerk of 1899. A pale blue striped shirt with sleeve garters, a black bow tie and a long white apron. No head, no neck, no arms, no legs.
13. `jerk_hat.png`: a white paper soda-jerk cap with one red stripe, front view. Hat only.
14. `bottle_plain.png`: a plain straight-sided glass bottle of dark brown soda with a metal cap and a blank cream paper label. Straight sides, a short neck: NOT a curved bottle. No words, no marks on the label.
15. `syrup_jug.png`: a brown stoneware jug with a cork and a handle, a blank cream label.
16. `sugar_sack.png`: a white cloth sack tied at the neck, three sugar cubes drawn on its front.
17. `padlock.png`: a brass padlock, closed, front view.
18. `gavel.png`: a wooden judge's gavel with brass bands, side view.
19. `money_sack.png`: a canvas money sack tied with a red cord, one gold coin drawn on its front. No currency sign.
20. `scissors.png`: a pair of steel scissors with red handles, open, side view.
21. `map_slice.png`: a cut-out piece of an old parchment map, an irregular four-sided slice with a few faint lines on it. No words.
22. `shed.png`: a small bottling works of 1900: a cream brick shed with a red roof, a wooden door and a brick chimney, front view.
23. `truck_red.png`: a modern red delivery truck, side view, facing right, with one large blank white panel on its side. No words, no logo.

When they are saved, write a file named `DONE.txt` in the same folder that lists the file names you saved.
