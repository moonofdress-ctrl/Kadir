"""Storyboard for the credit card Short: one blocked still per script line, on the real 3D sets.

Run from channel-system/shorts:
  python -I credit-card-money/test3d/draw_board_parts.py credit-card-money/build/test3d/tex
  blender --background --factory-startup --python credit-card-money/test3d/board.py -- [ids, e.g. 1,5a,8]
Stills land in credit-card-money/build/test3d/board. It reuses the sets, cast and helpers of scene.py (everything above its timeline).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "scene.py"), encoding="utf-8").read().split("# ------------------------------------------------------------------ the 11 seconds")[0]
__file__ = os.path.join(HERE, "scene.py")
exec(compile(src, __file__, "exec"))
WANT = [a for a in sys.argv[sys.argv.index("--") + 1:]][0].split(",") if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 1 else None
BOARD = os.path.join(OUT, "board"); os.makedirs(BOARD, exist_ok=True)
XS, XK, XV = 80.0, 120.0, 160.0
rr = random.Random(3)
def bill(n, w, loc, kind="run", flip=False):
    q = quad(n, w, w * 440 / 520, img_mat(T(f"bill_{kind}.png"), emit=0.35), loc=loc)
    if flip: q.scale.x = -1
    return q
def coin(n, loc, rot=(0, 0, 0)): return cyl(n, 0.045, 0.012, loc, M_GOLD, rot=rot, verts=20)
PARK = (0, -60, -20)

# ------------------------------------------------------------------ extra props in the bank and the shop
SACK = quad("sack", 0.42, 0.48, img_mat(T("sack.png")), loc=PARK)
OWNER.faces["worried"] = quad("owner_face_worried", 0.66, 0.66, img_mat(T("owner_worried.png"), emit=0.3), parent=OWNER.neck, loc=(0, 0, 0.66 * 0.44))
AMT100 = bpy.data.objects["register_amt"]
AMT98 = text3d("register_amt98", "$98", 0.1, mat("M_amt98", (1, 0.2, 0.2), 0.4, emit=5, emit_col=(1, 0.15, 0.15)), (X0 + 1.6, 1.171, 1.185), rot=(R(90 - 18), 0, 0))
DRAWER = box("drawer", (0.36, 0.26, 0.07), (X0 + 1.6, 1.06, 0.93), M_DARK, bevel=0.01)
box("exit_door", (1.0, 0.08, 2.1), (X0 + 2.55, 3.46, 1.05), M_DARK)
text3d("exit_sign", "EXIT", 0.13, mat("M_exit", (0.2, 1, 0.4), 0.4, emit=6, emit_col=(0.2, 1, 0.4)), (X0 + 2.55, 3.4, 2.3))
TAG = box("price_tag", (0.2, 0.012, 0.11), PARK, mat("M_tag", (0.97, 0.96, 0.92), 0.7, emit=1.2))
TAGTXT = text3d("price_tag_txt", "$102", 0.06, mat("M_tagtxt", (0.85, 0.1, 0.12), 0.5, emit=0.6), PARK)
GUN = box("price_gun", (0.13, 0.03, 0.09), PARK, mat("M_gun", (0.95, 0.75, 0.1), 0.5), bevel=0.01)
CUST = Char("cust", {"happy": HEAD("friend", "happy")}, T("torso_apron.png"), T("limb_cream.png"), T("limb_grey.png"), T("shoe_black.png"))
CARD2 = quad("card2", 0.16, 0.1, img_mat(T("card.png"), emit=0.5), loc=PARK)

# ------------------------------------------------------------------ SET 3: the street at dusk, the bank at its far end
def build_street():
    M_ROAD = mat("M_road", (0.035, 0.04, 0.06), 0.55); M_WALK = mat("M_walk", (0.16, 0.16, 0.2), 0.7)
    M_SKY = mat("M_sky", (0.1, 0.06, 0.2), 1, emit=0.55, emit_col=(0.42, 0.16, 0.38)); M_BANKW = mat("M_bankw", (0.4, 0.4, 0.42), 0.6)
    M_WARM = mat("M_shopglow", (1, 0.7, 0.35), 0.4, emit=4.5, emit_col=(1, 0.66, 0.3)); M_DOORGLOW = mat("M_doorglow", (0.1, 0.16, 0.3), 0.4, emit=0.55, emit_col=(0.4, 0.62, 1.0))
    box("st_road", (8, 52, 0.1), (XS, 12, -0.05), M_ROAD)
    for sx in (-1, 1): box(f"st_walk_{sx}", (2.6, 52, 0.16), (XS + sx * 3.7, 12, 0.03), M_WALK)
    for y in range(-8, 30, 4): box(f"st_dash_{y}", (0.16, 1.6, 0.012), (XS, y, 0.006), mat(f"M_dash{y}", (0.8, 0.7, 0.3), 0.6))
    for y in (-16, 52): box(f"st_sky_{y}", (90, 0.1, 50), (XS, y, 20), M_SKY)
    cols = [(0.55, 0.2, 0.16), (0.16, 0.3, 0.38), (0.5, 0.36, 0.14), (0.28, 0.2, 0.42), (0.2, 0.36, 0.24), (0.45, 0.16, 0.26)]
    aw = [(0.9, 0.3, 0.2), (0.15, 0.6, 0.55), (0.95, 0.75, 0.2), (0.6, 0.3, 0.7), (0.3, 0.7, 0.4), (0.9, 0.4, 0.5)]
    for sx in (-1, 1):
        for i in range(7):
            y = -6 + i * 5.2; h = 4.6 + rr.random() * 2.4; k = (i + (0 if sx < 0 else 3)) % 6
            box(f"st_shop_{sx}_{i}", (2.0, 5.0, h), (XS + sx * 6.0, y, h / 2), mat(f"M_fac_{sx}_{i}", cols[k], 0.8))
            box(f"st_win_{sx}_{i}", (0.06, 2.4, 1.5), (XS + sx * 4.98, y - 0.7, 1.5), M_WARM)
            box(f"st_door_{sx}_{i}", (0.06, 0.95, 2.0), (XS + sx * 4.98, y + 1.6, 1.08), M_DARK)
            box(f"st_awn_{sx}_{i}", (1.3, 4.4, 0.1), (XS + sx * 4.5, y, 2.75), mat(f"M_awn_{sx}_{i}", aw[k], 0.7), rot=(0, sx * R(18), 0))
            box(f"st_win2_{sx}_{i}", (0.06, 1.0, 0.9), (XS + sx * 4.98, y - 1.2, 3.9), M_WARM if i % 2 else M_DARK)
            if i % 2 == 0:
                cyl(f"st_lamp_{sx}_{i}", 0.05, 3.4, (XS + sx * 2.7, y + 2.6, 1.7), M_DARK, verts=12)
                sphere(f"st_lampb_{sx}_{i}", 0.2, (XS + sx * 2.7, y + 2.6, 3.5), M_GLOW)
                light(f"st_lampl_{sx}_{i}", 'POINT', (XS + sx * 2.5, y + 2.6, 3.2), 110, (1, 0.72, 0.42), 0.3)
    # the bank
    box("bk_body", (11, 4, 8), (XS, 34, 4), M_BANKW); box("bk_steps", (9, 1.6, 0.3), (XS, 31.4, 0.15), M_BANKW)
    box("bk_steps2", (8, 0.9, 0.3), (XS, 31.7, 0.45), M_BANKW)
    for x in (-3.3, -1.3, 1.3, 3.3):
        cyl(f"bk_col_{x}", 0.38, 5.0, (XS + x, 31.5, 3.1), M_CREAM); box(f"bk_cap_{x}", (0.95, 0.95, 0.2), (XS + x, 31.5, 5.7), M_CREAM)
    box("bk_ent", (9.6, 1.5, 1.1), (XS, 31.6, 6.35), M_BANKW)
    text3d("bk_sign", "BANK", 0.75, M_BRASS, (XS, 30.82, 6.35), extrude=0.03)
    box("bk_door", (1.9, 0.1, 3.3), (XS, 31.98, 2.25), M_DOORGLOW)
    light("bk_doorl", 'POINT', (XS, 31.0, 2.2), 90, (0.5, 0.75, 1.0), 0.6)
    k = light("street_key", 'AREA', (XS - 6, 6, 12), 1500, (0.6, 0.7, 1.0), 6); aim(k, (XS, 14, 0))
    f2 = light("street_fill2", 'AREA', (XS + 4, 22, 7), 300, (1.0, 0.6, 0.45), 5); aim(f2, (XS, 20, 0))
build_street()

# ------------------------------------------------------------------ SET 4: the kitchen
def build_kitchen():
    M_KW = mat("M_kwall", (0.5, 0.42, 0.2), 0.85); M_KF = checker_mat("M_kfloor", (0.2, 0.12, 0.08), (0.26, 0.16, 0.1), 2.0, 0.5)
    M_CAB = mat("M_cab", (0.12, 0.3, 0.3), 0.5); M_FR = mat("M_fridge", (0.75, 0.78, 0.8), 0.3, 0.6)
    box("k_floor", (9, 9, 0.1), (XK, 0.5, -0.05), M_KF); box("k_back", (9, 0.3, 5), (XK, 3.1, 2.5), M_KW)
    box("k_left", (0.3, 9, 5), (XK - 3.2, 0.5, 2.5), M_KW); box("k_right", (0.3, 9, 5), (XK + 3.2, 0.5, 2.5), M_KW)
    box("k_ceil", (9, 9, 0.2), (XK, 0.5, 4.4), M_KW)
    box("k_cab", (3.2, 0.7, 0.9), (XK + 1.5, 2.6, 0.45), M_CAB, bevel=0.02); box("k_cabtop", (3.3, 0.78, 0.06), (XK + 1.5, 2.6, 0.93), M_SHELF)
    box("k_upper", (2.2, 0.45, 0.8), (XK + 1.9, 2.75, 2.5), M_CAB, bevel=0.02)
    box("k_fridge", (0.9, 0.8, 2.0), (XK - 2.5, 2.55, 1.0), M_FR, bevel=0.04); box("k_fridge_h", (0.04, 0.04, 0.5), (XK - 2.15, 2.13, 1.3), M_DARK)
    box("k_win", (1.5, 0.05, 1.2), (XK - 0.9, 2.94, 2.2), mat("M_kwin", (0.03, 0.06, 0.2), 0.3, emit=0.8, emit_col=(0.15, 0.3, 0.9)))
    for dx in (-0.78, 0, 0.78): box(f"k_wm_{dx}", (0.07, 0.08, 1.3), (XK - 0.9 + dx, 2.92, 2.2), M_SHELF)
    box("k_wsill", (1.7, 0.16, 0.07), (XK - 0.9, 2.9, 1.57), M_SHELF)
    box("k_table", (1.9, 0.95, 0.07), (XK, 0.9, 0.72), M_WOOD2, bevel=0.015)
    for sx in (-0.85, 0.85):
        for sy in (0.52, 1.28): box(f"k_leg_{sx}_{sy}", (0.07, 0.07, 0.7), (XK + sx, sy, 0.35), M_WOOD)
    box("k_chair_seat", (0.5, 0.5, 0.06), (XK + 1.45, 0.95, 0.46), M_WOOD); box("k_chair_back", (0.5, 0.06, 0.7), (XK + 1.45, 1.2, 0.8), M_WOOD)
    for sx in (-0.2, 0.2):
        for sy in (0.75, 1.15): box(f"k_cl_{sx}_{sy}", (0.05, 0.05, 0.45), (XK + 1.45 + sx, sy, 0.22), M_WOOD)
    quad("k_jacket", 0.5, 0.58, img_mat(T("jacket.png")), loc=(XK + 1.45, 1.16, 0.95))
    quad("k_calendar", 0.62, 0.72, img_mat(T("calendar.png")), loc=(XK + 0.55, 2.93, 2.25))
    q = quad("k_page", 0.56, 0.5, img_mat(T("calendar.png")), loc=(XK + 0.95, 2.6, 1.85)); q.rotation_euler = (R(25), R(30), R(-20))
    quad("k_bill", 0.82, 1.1, img_mat(T("paper_bill.png"), emit=0.25), loc=(XK + 0.4, 0.86, 1.31))
    cyl("k_pend", 0.3, 0.2, (XK, 0.9, 2.5), M_BRASS); sphere("k_pendb", 0.1, (XK, 0.9, 2.42), M_GLOW); cyl("k_pendrod", 0.01, 1.8, (XK, 0.9, 3.5), M_DARK, verts=8)
    k = light("kitchen_key", 'SPOT', (XK, 0.9, 2.38), 1400, (1, 0.8, 0.5), 0.2, rot=(0, 0, 0), spot=120)
    f2 = light("kitchen_fill2", 'AREA', (XK - 2.5, -2.5, 2.2), 160, (0.4, 0.55, 1.0), 3); aim(f2, (XK, 0.9, 1.0))
    light("kitchen_win", 'AREA', (XK - 0.9, 2.7, 2.2), 40, (0.4, 0.6, 1.0), 1.2, rot=(R(90), 0, 0))
build_kitchen()

# ------------------------------------------------------------------ SET 5: the vault, open
def build_vault():
    M_IN = mat("M_vin", (0.16, 0.18, 0.22), 0.4, 0.8)
    wall = box("v_wall", (12, 0.4, 7), (XV, 4.2, 3.5), M_WALL)
    cutter = cyl("v_cut", 1.5, 2.0, (XV, 4.2, 2.0), M_WALL, rot=(R(90), 0, 0), verts=64); cutter.hide_render = True; cutter.display_type = 'WIRE'
    b = wall.modifiers.new("hole", 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = cutter
    box("v_floor", (14, 20, 0.1), (XV, 4, -0.05), M_FLOOR)
    box("v_wainscot_l", (4.1, 0.1, 1.0), (XV - 3.7, 3.97, 0.5), M_WOOD); box("v_wainscot_r", (4.1, 0.1, 1.0), (XV + 3.7, 3.97, 0.5), M_WOOD)
    torus("v_frame", 1.56, 0.12, (XV, 3.98, 2.0), M_DSTEEL, rot=(R(90), 0, 0))
    # the door, swung open on its hinge to the right
    hinge = empty("v_hinge", (XV + 1.7, 3.8, 2.0)); hinge.rotation_euler = (0, 0, R(-112))
    cyl("v_door", 1.5, 0.34, (-1.6, 0, 0), M_STEEL, rot=(R(90), 0, 0), parent=hinge, verts=64)
    torus("v_door_ring", 1.0, 0.04, (-1.6, -0.19, 0), M_DSTEEL, rot=(R(90), 0, 0), parent=hinge)
    torus("v_door_wheel", 0.5, 0.05, (-1.6, -0.3, 0), M_BRASS, rot=(R(90), 0, 0), parent=hinge)
    for i in range(3): cyl(f"v_door_sp_{i}", 0.035, 1.0, (-1.6, -0.3, 0), M_BRASS, rot=(0, R(60 * i), 0), parent=hinge, verts=12)
    # inside
    box("v_in_back", (7, 0.2, 7), (XV, 9.0, 3.5), M_IN); box("v_in_l", (0.2, 5, 7), (XV - 3.2, 6.6, 3.5), M_IN)
    box("v_in_r", (0.2, 5, 7), (XV + 3.2, 6.6, 3.5), M_IN); box("v_in_top", (7, 5, 0.2), (XV, 6.6, 5.2), M_IN)
    for z in (1.2, 2.4, 3.6): box(f"v_in_rib_{z}", (6.6, 0.1, 0.12), (XV, 8.88, z), M_DSTEEL)
    for i in range(170):                                           # the pile
        a = rr.random() * math.tau; r = rr.random() ** 0.6 * 1.5; h = max(0.02, 0.95 - r * 0.6) * rr.random()
        coin(f"v_pile_{i}", (XV + 0.15 + r * math.cos(a), 6.3 + r * math.sin(a) * 0.8, 0.03 + h), rot=(rr.uniform(-0.5, 0.5), rr.uniform(-0.5, 0.5), 0))
    for i in range(9): box(f"v_bar_{i}", (0.34, 0.15, 0.09), (XV - 1.0 + 0.36 * (i % 3), 5.4 + 0.02 * i, 0.05 + 0.1 * (i // 3)), M_GOLD, rot=(0, 0, R(rr.uniform(-6, 6))), bevel=0.015)
    # the two pipes: a thin steady one from the shops, a wide one from the kitchen tables
    cyl("v_pipe_thin", 0.12, 1.5, (XV - 0.75, 6.2, 4.4), M_BRASS); cyl("v_pipe_thin_lip", 0.17, 0.1, (XV - 0.75, 6.2, 3.65), M_BRASS)
    cyl("v_pipe_wide", 0.42, 1.5, (XV + 0.65, 6.4, 4.4), M_BRASS); cyl("v_pipe_wide_lip", 0.5, 0.12, (XV + 0.65, 6.4, 3.65), M_BRASS)
    quad("v_sign_shop", 0.5, 0.42, img_mat(T("sign_shop.png"), emit=0.5), loc=(XV - 0.75, 5.9, 3.2))
    quad("v_sign_table", 0.62, 0.52, img_mat(T("sign_table.png"), emit=0.5), loc=(XV + 0.65, 5.85, 3.15))
    for i in range(6): coin(f"v_trickle_{i}", (XV - 0.75 + rr.uniform(-0.03, 0.03), 6.2, 2.8 - i * 0.42), rot=(rr.random() * 3, rr.random() * 3, 0))
    for i in range(46):
        p = (XV + 0.65 + rr.uniform(-0.3, 0.3), 6.4 + rr.uniform(-0.25, 0.25), 3.5 - rr.random() * 3.0)
        if i % 3 == 0:
            q = bill(f"v_flood_b_{i}", 0.34, p, "run", flip=rr.random() < 0.5); q.rotation_euler = (0, rr.uniform(-1, 1), 0)
        else: coin(f"v_flood_{i}", p, rot=(rr.random() * 3, rr.random() * 3, 0))
    light("vault_in_glow", 'POINT', (XV, 6.2, 2.6), 420, (1, 0.75, 0.35), 0.8)
    light("vault_in_glow2", 'POINT', (XV, 5.0, 0.9), 160, (1, 0.7, 0.3), 0.5)
    k = light("vaultset_key", 'AREA', (XV - 3.0, -3.0, 4.0), 300, (0.75, 0.85, 1.0), 2.5); aim(k, (XV, 3.5, 1.2))
    f2 = light("vaultset_fill2", 'AREA', (XV + 3.2, -2.0, 1.8), 80, (0.5, 0.7, 1.0), 3); aim(f2, (XV, 3.5, 1.0))
build_vault()

# street runners (built once, placed for the street frames)
RUNNERS = []
for i in range(46):
    side = -1 if i % 2 else 1; y = rr.uniform(-4, 29)
    x = XS + rr.uniform(-2.2, 2.2) if rr.random() < 0.7 else XS + side * rr.uniform(3.0, 4.6)
    q = bill(f"runner_{i}", rr.uniform(0.42, 0.56), (x, y, 0.27 + (0.16 if abs(x - XS) > 2.5 else 0) + 0.06 * rr.random()), "run", flip=rr.random() < 0.5)
    q.rotation_euler = (0, rr.uniform(-0.2, 0.2), 0); RUNNERS.append(q)
HERO = [bill("hero_a", 0.5, PARK, "run"), bill("hero_b", 0.46, PARK, "run", flip=True)]
TIP = [bill("tip_a", 0.2, PARK, "tiptoe"), bill("tip_b", 0.2, PARK, "tiptoe", flip=True)]
PEEK = [bill("peek_a", 0.2, PARK, "peek"), bill("peek_b", 0.2, PARK, "peek", flip=True)]
AIRCOINS = [coin(f"air_{i}", PARK) for i in range(6)]

# ------------------------------------------------------------------ frames
cam_d = bpy.data.cameras.new("CAM"); cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 36; cam_d.clip_start = 0.05; cam_d.clip_end = 300
cam_d.dof.use_dof = True
CAMO = bpy.data.objects.new("CAM", cam_d); COL.objects.link(CAMO); S.camera = CAMO
ALLCH = (YOU, BANKER, OWNER, CUST)

def put(ch, pos, pose, face, cam):
    yaw = math.atan2(cam[0] - pos[0], -(cam[1] - pos[1])) * 0.85
    if cam[1] > pos[1]: yaw = math.atan2(-(cam[0] - pos[0]), (cam[1] - pos[1])) * 0.85      # camera behind: show the same drawn side
    ch.root.location = pos; ch.root.rotation_euler = (0, 0, yaw)
    ch.body.location = (0, 0, pose.get("bob", 0)); ch.body.rotation_euler = (0, R(-pose["lean"]), 0)
    ch.neck.rotation_euler = (0, R(-pose["tilt"]), 0)
    for side in ("l", "r"):
        j = ch.j[side]
        j["sh"].rotation_euler = (0, -R(pose["s" + side]), 0); j["el"].rotation_euler = (0, -R(pose["e" + side]), 0)
        j["hip"].rotation_euler = (0, -R(pose["h" + side]), 0); j["hip"].scale = (1, 1, 1 - 0.3 * pose.get("lift" + side, 0))
    for n, q in ch.faces.items(): q.hide_render = (n != face)
    return yaw

def frame(fid, cam, tgt, lens, focus, fstop, cast, props=()):
    for ch in ALLCH: ch.root.location = PARK
    for o in [SACK, TAG, TAGTXT, GUN, CARD, CARD2] + HERO + TIP + PEEK + AIRCOINS + COINS: o.location = PARK; o.rotation_euler = (0, 0, 0)
    AMT100.hide_render = False; AMT98.hide_render = True; RING.hide_render = True
    for q in RUNNERS: q.hide_render = False
    M_LED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0
    yaws = {}
    for ch, pos, pose, face in cast: yaws[ch.name] = (put(ch, pos, pose, face, cam), pos, pose)
    for fn in props: fn(yaws)
    CAMO.location = cam; aim(CAMO, tgt); cam_d.lens = lens; cam_d.dof.focus_distance = focus; cam_d.dof.aperture_fstop = fstop
    for o in bpy.data.objects:                                       # only the lights of the set in view
        if o.type == 'LIGHT': o.hide_render = abs(o.location.x - cam[0]) > 18
    S.render.resolution_percentage = 50; S.render.image_settings.file_format = 'PNG'
    S.render.filepath = os.path.join(BOARD, f"{fid}.png"); S.frame_set(1); bpy.ops.render.render(write_still=True)

def hand(ch, side, yaws):
    yaw, pos, pose = yaws[ch.name]; return ch.hand_world(side, pose, pos, yaw)

FRAMES = {}
def F(fid):
    def deco(fn): FRAMES[fid] = fn; return fn
    return deco

@F("1")
def f1():
    cam = (-0.5, -1.9, 1.0)
    def props(y):
        h = hand(BANKER, "l", y); CARD.location = (h.x - 0.06, h.y - 0.04, h.z + 0.03); CARD.rotation_euler = (0, R(18), 0)
        h2 = hand(BANKER, "r", y)
        for i, c in enumerate(AIRCOINS[:4]): c.location = (h2.x + 0.01 * (i % 2), h2.y - 0.03, h2.z + 0.07 + 0.014 * i)
        SACK.location = (1.02, 2.3, 0.74)
    frame("1", cam, (-0.2, 1.6, 0.92), 32, 3.4, 2.8,
          [(YOU, (-0.85, 0.9, 0), P(sl=-10, el=-20, sr=58, er=24, tilt=4), "happy"),
           (BANKER, (0.5, 2.15, 0), P(sl=-74, el=-8, sr=50, er=88, lean=-5, tilt=-3), "grin")], [props])

@F("2")
def f2():
    cam = (X0 + 0.15, -1.9, 1.15)
    def props(y):
        h = hand(YOU, "r", y); CARD.location = (h.x + 0.03, h.y - 0.03, h.z + 0.05); CARD.rotation_euler = (0, R(-12), 0)
        M_LED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 12.0
        RING.hide_render = False; RING.scale = (1.5,) * 3
    frame("2", cam, (X0 + 0.35, 1.0, 1.02), 28, 2.95, 2.4,
          [(YOU, (X0 - 0.42, 1.0, 0), P(sl=-8, el=-10, sr=104, er=16, lean=4, tilt=3), "laugh"),
           (OWNER, (X0 + 1.2, 1.95, 0), P(sl=-40, el=-95, sr=40, er=95, tilt=4), "grin")], [props])

@F("3")
def f3():
    cam = (X0 + 1.3, -0.7, 1.2)
    def props(y): AMT100.hide_render = True; AMT98.hide_render = False
    frame("3", cam, (X0 + 1.25, 1.5, 1.1), 34, 2.3, 2.8,
          [(OWNER, (X0 + 0.95, 1.95, 0), P(sl=-30, el=-120, sr=62, er=30, tilt=-8, lean=3), "worried")], [props])

@F("4")
def f4():
    cam = (X0 + 0.7, -0.05, 1.04)
    def props(y):
        TIP[0].location = (X0 + 1.2, 1.0, 0.86 + 0.085); TIP[1].location = (X0 + 1.47, 1.05, 0.965 + 0.07); TIP[1].rotation_euler = (0, R(-12), 0)
    frame("4", cam, (X0 + 1.4, 1.2, 0.98), 42, 1.25, 2.8,
          [(OWNER, (X0 + 0.55, 1.95, 0), P(sl=-18, el=-70, sr=18, er=70, tilt=-6), "neutral")], [props])

@F("5a")
def f5a():
    cam = (XS + 1.3, 15.0, 0.4)
    def props(y):
        HERO[0].location = (XS + 0.45, 12.3, 0.24); HERO[1].location = (XS + 1.2, 11.6, 0.22)
        for q in RUNNERS:
            if (q.location - Vector(cam)).length < 3.6 or (abs(q.location.x - XS - 0.8) < 0.9 and 9.5 < q.location.y < 15): q.hide_render = True
    frame("5a", cam, (XS - 0.6, 5.0, 1.5), 24, 2.6, 4.0, [], [props])

@F("5b")
def f5b():
    cam = (X0 + 0.7, -0.35, 1.1)
    def props(y):
        TAG.location = (X0 + 0.83, 1.06, 0.98); TAG.rotation_euler = (0, R(-10), 0)
        TAGTXT.location = (X0 + 0.83, 1.05, 0.98); TAGTXT.rotation_euler = (R(90), R(-10), 0)
        h = hand(OWNER, "l", y); GUN.location = (h.x - 0.05, h.y - 0.03, h.z)
    frame("5b", cam, (X0 + 0.82, 1.4, 1.08), 50, 1.5, 2.8,
          [(OWNER, (X0 + 1.18, 1.95, 0), P(sl=-62, el=-40, sr=20, er=60, tilt=6, lean=-4), "grin")], [props])

@F("6")
def f6():
    cam = (XS - 1.9, 25.2, 0.95)
    def props(y):
        a = hand(BANKER, "l", y); b = hand(YOU, "r", y)
        for i, c in enumerate(AIRCOINS):
            u = (i + 0.5) / 6; p = a.lerp(b, u); p.z += 1.0 * 4 * u * (1 - u); c.location = p; c.rotation_euler = (u * 7, u * 4, 0)
        HERO[0].location = (XS - 0.1, 29.9, 0.24); HERO[1].location = (XS + 0.55, 30.4, 0.24)
    frame("6", cam, (XS + 0.2, 31.0, 1.9), 26, 4.2, 4.0,
          [(YOU, (XS - 1.15, 28.0, 0), P(sl=-20, el=-40, sr=70, er=70, tilt=6, bob=0.02), "laugh"),
           (BANKER, (XS + 0.9, 31.2, 0.6), P(sl=-96, el=-10, sr=20, er=70, lean=-5), "sly")], [props])

@F("7")
def f7():
    cam = (XK + 0.35, -2.4, 1.3)
    frame("7", cam, (XK + 0.35, 1.0, 1.2), 26, 3.3, 2.8,
          [(YOU, (XK - 0.6, 1.5, 0), P(sl=-150, el=-20, sr=150, er=20, tilt=-6, bob=0.02), "shock" if "shock" in YOU.faces else "worried")], [])

@F("8")
def f8():
    cam = (XV - 0.25, 0.3, 1.4)
    frame("8", cam, (XV + 0.0, 6.0, 2.15), 24, 5.0, 5.6,
          [(YOU, (XV - 1.55, 2.6, 0), P(sl=-150, el=-25, sr=40, er=20, tilt=8), "shock" if "shock" in YOU.faces else "confused"),
           (BANKER, (XV + 1.5, 2.2, 0), P(sl=-24, el=-96, sr=24, er=96, tilt=-4), "sly")], [])

@F("9")
def f9():
    cam = (X0 + 0.85, -1.3, 1.1)
    def props(y):
        h = hand(CUST, "r", y); CARD2.location = (h.x + 0.03, h.y - 0.03, h.z + 0.05); CARD2.rotation_euler = (0, R(-12), 0)
        M_LED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 12.0
        PEEK[0].location = (X0 + 1.52, 1.0, 0.965 + 0.02); PEEK[1].location = (X0 + 1.7, 1.02, 0.965 + 0.0)
    frame("9", cam, (X0 + 0.9, 1.0, 1.02), 26, 2.3, 2.8,
          [(CUST, (X0 - 0.42, 1.0, 0), P(sl=-8, el=-10, sr=104, er=16, lean=4), "happy"),
           (OWNER, (X0 + 1.05, 1.95, 0), P(sl=-18, el=-70, sr=18, er=70, tilt=3), "happy")], [props])

for fid, fn in FRAMES.items():
    if WANT is None or fid in WANT: fn()
print("board frames done")
