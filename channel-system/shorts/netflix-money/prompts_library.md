# Shorts library: more poses and reusable sets (ChatGPT / GPT Image)

## Poses

Same flat 2D cartoon style and the same costume as the existing poses (`assets/v_idle.png` for the viewer,
`assets/f_idle.png` for the friend: attach them as references). Every pose is **headless**: the body ends in
the same short neck stub at the same height and the same size as in the reference pose (the head is added
later). Arms and simple four-finger cartoon hands drawn in. Transparent background, square 1254x1254, front
view, centred like the reference. No text, no logos.

Viewer (seated, knees up, same framing as `v_idle.png`), save as `assets/poses/viewer/<name>.png`:
1. `v_think`: right hand on chin, left hand on knee.
2. `v_facepalm_arm`: right hand raised to where the forehead would be (palm toward the head), left on knee.
3. `v_count`: right hand raised at chest height showing three fingers, left on knee.
4. `v_phone`: both hands holding a smartphone at chest height, looking down at it.
5. `v_card`: right hand holding up a blank credit card at shoulder height, left on knee.
6. `v_cash`: both hands holding a fan of green banknotes at chest height.
7. `v_arms_crossed`: arms folded across the chest.
8. `v_present`: both hands open, palms up, to the right side as if presenting something.
9. `v_point_left`: left arm stretched out pointing to the left side of the image, right hand on knee.
10. `v_fist`: right fist raised in triumph, left on knee.

Friend (standing full body, same framing as `f_idle.png`), save as `assets/poses/friend/<name>.png`:
11. `f_point`: right arm pointing out to the right side.
12. `f_think`: right hand on chin, left arm across the waist.
13. `f_arms_crossed`: arms folded.
14. `f_phone`: holding a smartphone at chest height with both hands.
15. `f_card`: right hand holding up a blank credit card.
16. `f_cash`: both hands holding a fan of green banknotes.
17. `f_present`: both palms up to the left side, presenting.
18. `f_facepalm_arm`: right hand raised to where the forehead would be.
19. `f_fist`: right fist raised in triumph.
20. `f_walk`: mid-stride walking toward the right.
21. `f_point_left`: left arm pointing out to the left side.

## Sets (opaque, vertical 1080x1920)

Cinematic 3D-rendered sets like a high-end animated film still, **no people, no characters, no text, no
logos, no brand marks**, soft shallow depth of field, a clear empty area in the lower-middle where a cartoon
character will stand, warm practical light with a cool accent, vertical 9:16. Save as `assets/sets/<name>.png`.

22. `bank`: inside a grand bank hall: marble floor, teller counter with brass details in the back, tall windows, warm light.
23. `office`: a modern corporate office at dusk: glass walls, desk with a monitor, city skyline through the window.
24. `store`: inside a bright supermarket aisle: shelves of colourful generic packages (no readable labels), checkout lights in the back.
25. `street`: a city street at golden hour: shop fronts with blank signs, parked cars, trees, soft bokeh.
26. `trading`: a dark room with a wall of big screens showing green and red stock charts and candlesticks (no numbers or words), blue glow.
27. `boardroom`: an empty corporate boardroom: long table, leather chairs, a big blank screen on the end wall.
28. `vault`: a bank vault interior: a huge round steel vault door open, stacks of gold bars and cash on shelves.

## Message to type in the Codex thread

> Read C:\Users\user\Kadir\.claude\worktrees\studio-check-render-a49464\channel-system\shorts\netflix-money\prompts_library.md
> and make all 28 images it lists, in order, saving each as soon as it is made with exactly the given name
> under channel-system/shorts/netflix-money/ in that worktree.
