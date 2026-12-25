"""Blender toon shot: the hero dodges the giant's fist in the cave (8.6 s @30fps, 258 frames).
Run: python cave_fist_v01.py OUTDIR PCT F0 F1 STEP
Background = Flow cave painting on a plane; hero + fist + ledge are 3D toon with Freestyle outlines."""
import bpy, math, sys, os, random
out = sys.argv[1]; pct = int(sys.argv[2]); f0, f1, step = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
BG = "/tmp/claude-0/s/176501027019/scratchpad/flow/cave.png"
SLAM = 118

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end, sc.render.fps = 1, 258, 30
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 8
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, pct
sc.view_settings.view_transform = 'Standard'
sc.render.use_freestyle = True
sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = 2.4
fs = sc.view_layers[0].freestyle_settings
ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("ink")
if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new("ink")
ls.select_crease = False; ls.select_border = False
ls.linestyle.color = (0.02, 0.02, 0.03)
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.03, 0.06, 1)

def toon(name, col, shade=0.45, rim=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; n.clear()
    o = n.new("ShaderNodeOutputMaterial"); d = n.new("ShaderNodeBsdfDiffuse"); s2r = n.new("ShaderNodeShaderToRGB")
    r = n.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = 'CONSTANT'
    r.color_ramp.elements[0].color = (col[0] * shade, col[1] * shade, col[2] * shade * 1.15, 1)
    r.color_ramp.elements[1].position = 0.3; r.color_ramp.elements[1].color = (*col, 1)
    e = n.new("ShaderNodeEmission")
    l.new(d.outputs[0], s2r.inputs[0]); l.new(s2r.outputs[0], r.inputs[0]); l.new(r.outputs[0], e.inputs[0]); l.new(e.outputs[0], o.inputs[0])
    return m

def flat(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; n.clear(); o = n.new("ShaderNodeOutputMaterial"); e = n.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*col, 1); m.node_tree.links.new(e.outputs[0], o.inputs[0]); return m

SKIN = toon("skin", (0.93, 0.68, 0.50)); RED = toon("tunic", (0.78, 0.12, 0.10)); BRONZE = toon("bronze", (0.50, 0.28, 0.06))
BROWN = toon("leather", (0.36, 0.22, 0.12)); INK = flat("ink", (0.02, 0.02, 0.02)); BEARD = toon("beard", (0.08, 0.06, 0.05))
GIANT = toon("giant", (0.17, 0.19, 0.23), shade=0.45); ROCK = toon("rock", (0.025, 0.045, 0.07), shade=0.55)
WOOD = toon("wood", (0.45, 0.30, 0.16)); STEEL = toon("steel", (0.75, 0.78, 0.82))

# ---------------------------------------------------------------- background painting
img = bpy.data.images.load(BG)
bgm = bpy.data.materials.new("bg"); bgm.use_nodes = True
n = bgm.node_tree.nodes; n.clear(); o = n.new("ShaderNodeOutputMaterial"); e = n.new("ShaderNodeEmission")
ti = n.new("ShaderNodeTexImage"); ti.image = img
bgm.node_tree.links.new(ti.outputs[0], e.inputs[0]); bgm.node_tree.links.new(e.outputs[0], o.inputs[0])
e.inputs[1].default_value = 0.9
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 40, 6.5), rotation=(math.pi / 2, 0, 0))
bg = bpy.context.object; bg.scale = (96, 54, 1); bg.data.materials.append(bgm)
bg.visible_shadow = False

# ---------------------------------------------------------------- foreground ledge
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 2, -0.6)); ledge = bpy.context.object
ledge.scale = (14, 5, 0.9)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=8); bpy.ops.object.mode_set(mode='OBJECT')
tex = bpy.data.textures.new("n", 'CLOUDS'); tex.noise_scale = 1.4
dm = ledge.modifiers.new("d", 'DISPLACE'); dm.texture = tex; dm.strength = 0.35
ledge.data.materials.append(ROCK)
random.seed(2)
for i in range(7):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.3, 0.8),
                                          location=(random.choice([-1, 1]) * random.uniform(3, 6), random.uniform(0.5, 4), 0.1))
    bpy.context.object.data.materials.append(ROCK)

# ---------------------------------------------------------------- hero (pivot hierarchy)
def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def part(prim, mat, parent, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), **kw):
    getattr(bpy.ops.mesh, prim)(location=(0, 0, 0), **kw)
    o = bpy.context.object; o.data.materials.append(mat)
    o.parent = parent; o.location = loc; o.scale = scale; o.rotation_euler = rot
    if prim in ("primitive_uv_sphere_add",): bpy.ops.object.shade_smooth()
    return o

root = empty("root", (0.6, 3.0, 0.0))
hips = empty("hips", (0, 0, 0.95), root)
torso = empty("torso", (0, 0, 0.05), hips)
part("primitive_cone_add", RED, torso, (0, 0, 0.42), (1, 0.75, 1), vertices=24, radius1=0.36, radius2=0.28, depth=0.85)
part("primitive_torus_add", BROWN, torso, (0, 0, 0.08), (1, 0.75, 0.6), major_radius=0.34, minor_radius=0.05)
part("primitive_cube_add", RED, torso, (0, 0.34, 0.35), (0.62, 0.06, 1.0), (math.radians(8), 0, 0), size=1)
neck = empty("neck", (0, 0, 0.88), torso)
head = empty("head", (0, 0, 0.0), neck)
part("primitive_uv_sphere_add", SKIN, head, (0, 0, 0.48), radius=0.5, segments=32, ring_count=16)
part("primitive_uv_sphere_add", BEARD, head, (0, -0.2, 0.2), (0.9, 0.7, 0.6), radius=0.32, segments=24, ring_count=12)
for sx in (-1, 1):
    part("primitive_uv_sphere_add", INK, head, (0.15 * sx, -0.45, 0.55), (1, 0.5, 1.3), radius=0.075, segments=12, ring_count=8)
    part("primitive_cube_add", INK, head, (0.17 * sx, -0.47, 0.68), (0.13, 0.02, 0.025), (0, 0.25 * sx, 0), size=1)
part("primitive_uv_sphere_add", BRONZE, head, (0, 0.02, 0.62), (1.06, 1.06, 0.8), radius=0.5, segments=32, ring_count=16)
part("primitive_cube_add", RED, head, (0, 0.05, 1.08), (0.1, 0.75, 0.32), size=1)
legs = {}
for sx, nm in ((-1, "L"), (1, "R")):
    sh = empty("sh" + nm, (0.42 * sx, 0, 0.72), torso)
    part("primitive_cylinder_add", SKIN, sh, (0, 0, -0.3), radius=0.09, depth=0.6)
    part("primitive_uv_sphere_add", SKIN, sh, (0, 0, -0.62), radius=0.11, segments=16, ring_count=8)
    hp = empty("hip" + nm, (0.15 * sx, 0, -0.02), hips)
    part("primitive_cylinder_add", BROWN, hp, (0, 0, -0.42), radius=0.1, depth=0.85)
    legs[nm] = (sh, hp)
shL, hipL = legs["L"]; shR, hipR = legs["R"]
spear = empty("spear", (0, 0, -0.62), shR)
part("primitive_cylinder_add", WOOD, spear, (0, 0, 0.3), radius=0.035, depth=2.4)
part("primitive_cone_add", STEEL, spear, (0, 0, 1.6), radius1=0.08, radius2=0.0, depth=0.3)
# blob shadow
bpy.ops.mesh.primitive_circle_add(vertices=32, radius=0.6, fill_type='NGON', location=(0, 0, 0.02)); blob = bpy.context.object
blob.parent = root; blob.scale = (1, 0.5, 1); blob.data.materials.append(flat("shadow", (0.03, 0.05, 0.08)))

# ---------------------------------------------------------------- giant fist
fist = empty("fist", (0.6, 3.6, 9.0))
part("primitive_uv_sphere_add", GIANT, fist, (0, 0, 0), (1.5, 1.2, 1.1), radius=1.0)
for i in range(4):
    part("primitive_uv_sphere_add", GIANT, fist, (-0.9 + i * 0.6, -0.95, -0.35), (0.38, 0.45, 0.45), radius=1.0)
part("primitive_uv_sphere_add", GIANT, fist, (1.35, -0.6, 0.2), (0.35, 0.5, 0.6), radius=1.0)
part("primitive_cylinder_add", GIANT, fist, (0, 0.3, 3.2), (1, 1, 1), radius=0.95, depth=5.0)

# dust puffs
dust = []
for i in range(14):
    a = i / 14 * 2 * math.pi
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.3, location=(0.6 + 0.6 * math.cos(a), 3.6 + 0.3 * math.sin(a), 0.1))
    d = bpy.context.object; d.data.materials.append(toon(f"dust{i}", (0.25, 0.30, 0.38))); d.scale = (0.01, 0.01, 0.01)
    dust.append((d, a))

# ---------------------------------------------------------------- lights + camera
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), math.radians(15), math.radians(25))); bpy.context.object.data.energy = 3
bpy.ops.object.light_add(type='POINT', location=(1, 8, 5)); pl = bpy.context.object; pl.data.energy = 800; pl.data.color = (1, 0.5, 0.15)
bpy.ops.object.camera_add(location=(0.3, -6.5, 2.2), rotation=(math.radians(86), 0, 0)); cam = bpy.context.object
cam.data.lens = 32; sc.camera = cam

# ---------------------------------------------------------------- animation helpers
def K(o, path, f, v):
    if path == "location": o.location = v
    elif path == "rotation_euler": o.rotation_euler = [math.radians(x) for x in v]
    elif path == "scale": o.scale = v
    o.keyframe_insert(path, frame=f)

def ease_all():
    for o in bpy.data.objects:
        if o.animation_data and o.animation_data.action:
            act = o.animation_data.action
            curves = getattr(act, "fcurves", None)
            if curves is None:  # Blender 5 layered actions
                curves = [fc for lyr in act.layers for strip in lyr.strips for cb in strip.channelbags for fc in cb.fcurves]
            for fc in curves:
                for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'

# idle breathing + looking up (1-100)
for f in range(1, 100, 20):
    K(torso, "rotation_euler", f, (2 if (f // 20) % 2 else -1, 0, 0))
K(neck, "rotation_euler", 1, (0, 0, 0)); K(neck, "rotation_euler", 40, (0, 0, 0)); K(neck, "rotation_euler", 70, (-28, 0, 0))
K(shL, "rotation_euler", 1, (0, -8, 0)); K(shR, "rotation_euler", 1, (-10, 8, 0))
K(shR, "rotation_euler", 70, (-25, 15, 0)); K(shL, "rotation_euler", 70, (10, -25, 0))
# anticipation crouch
K(hips, "location", 1, (0, 0, 0.95)); K(hips, "location", 95, (0, 0, 0.95)); K(hips, "location", 106, (0, 0, 0.75))
# dive left (106-122) and land rolled on the ground
K(root, "location", 1, (0.6, 3.0, 0)); K(root, "location", 104, (0.6, 3.0, 0)); K(root, "location", 116, (-1.2, 2.6, 0.5)); K(root, "location", 124, (-1.9, 2.4, 0.0))
K(root, "rotation_euler", 1, (0, 0, 0)); K(root, "rotation_euler", 104, (0, 0, 0)); K(root, "rotation_euler", 116, (0, -60, 0)); K(root, "rotation_euler", 124, (0, -85, 0))
K(shL, "rotation_euler", 106, (10, -25, 0)); K(shL, "rotation_euler", 114, (0, -140, 0))
# stays down, then gets up (124-200)
K(root, "location", 165, (-1.9, 2.4, 0.0)); K(root, "rotation_euler", 165, (0, -85, 0))
K(root, "location", 195, (-1.7, 2.4, 0.0)); K(root, "rotation_euler", 195, (0, 0, 0))
K(hips, "location", 124, (0, 0, 0.75)); K(hips, "location", 180, (0, 0, 0.6)); K(hips, "location", 205, (0, 0, 0.95))
K(neck, "rotation_euler", 124, (-10, 0, 0)); K(neck, "rotation_euler", 200, (-5, 0, 0)); K(neck, "rotation_euler", 225, (-22, 0, 25))
# spear raised defiantly (205-235)
K(shR, "rotation_euler", 124, (-30, 10, 0)); K(shR, "rotation_euler", 205, (-20, 15, 0)); K(shR, "rotation_euler", 232, (-10, 165, 0))
K(shL, "rotation_euler", 205, (5, -20, 0)); K(shL, "rotation_euler", 232, (10, -35, 0))
K(torso, "rotation_euler", 205, (0, 0, 0)); K(torso, "rotation_euler", 232, (-8, 0, 0))
# fist: shadow grows, slams at SLAM, sits, lifts slightly
K(fist, "location", 1, (0.6, 3.6, 12.0)); K(fist, "location", 95, (0.6, 3.6, 9.0)); K(fist, "location", SLAM - 4, (0.6, 3.6, 6.0))
K(fist, "location", SLAM, (0.6, 3.6, 1.0)); K(fist, "location", SLAM + 4, (0.6, 3.6, 1.15)); K(fist, "location", 190, (0.6, 3.6, 1.15))
K(fist, "location", 240, (0.6, 3.8, 3.0))
# dust burst
for d, a in dust:
    K(d, "scale", SLAM - 1, (0.01, 0.01, 0.01)); K(d, "location", SLAM - 1, (0.6 + 0.6 * math.cos(a), 3.6 + 0.3 * math.sin(a), 0.1))
    K(d, "scale", SLAM + 8, (1.4, 1.4, 1.1)); K(d, "location", SLAM + 30, (0.6 + 3.2 * math.cos(a), 3.6 + 1.2 * math.sin(a), 0.6 + 0.4 * abs(math.sin(a))))
    K(d, "scale", SLAM + 45, (0.01, 0.01, 0.01))
# camera: slow push, shake at slam, push in on the rise
K(cam, "location", 1, (0.3, -6.5, 2.2)); K(cam, "location", 100, (0.2, -5.6, 2.3))
for i, f in enumerate(range(SLAM, SLAM + 12, 2)):
    a = 0.25 * (1 - i / 6)
    K(cam, "location", f, (0.2 + a * (1 if i % 2 else -1), -5.6, 2.3 + a * (1 if i % 3 else -1)))
K(cam, "location", 190, (-0.6, -5.4, 2.0)); K(cam, "location", 245, (-1.4, -3.6, 1.9))
K(cam, "rotation_euler", 1, (86, 0, 0)); K(cam, "rotation_euler", 190, (86, 0, 3)); K(cam, "rotation_euler", 245, (89, 0, 5))
ease_all()

if f0 == 1 and "--save" in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "cave_fist_v01.blend"))
for f in range(f0, f1 + 1, step):
    sc.frame_set(f); sc.render.filepath = os.path.join(out, f"f_{f:04d}.png"); bpy.ops.render.render(write_still=True)
