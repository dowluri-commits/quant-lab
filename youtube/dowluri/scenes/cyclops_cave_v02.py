"""Cyclops cave 3D shot (toon). Run: python cyclops_cave_v01.py OUTDIR [scale_pct]
Frames 1-90: camera pushes into the cave past Odysseus. 91-150: the giant eye opens and glows."""
import bpy, math, sys, os
out = sys.argv[1]; pct = int(sys.argv[2]) if len(sys.argv) > 2 else 100
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 150
sc.render.fps = 30
sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 8
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, pct
sc.render.use_freestyle = True
sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = 2.6
fs = sc.view_layers[0].freestyle_settings
ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("ink")
if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new("ink")
ls.select_crease = False; ls.select_border = False
ls.linestyle.color = (0.01, 0.01, 0.02)
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = os.path.join(out, "f_")

world = bpy.data.worlds.new("w"); sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.008, 0.02, 1)

def toon(name, col, shadow, emit=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links; n.clear()
    o = n.new("ShaderNodeOutputMaterial")
    d = n.new("ShaderNodeBsdfDiffuse")
    s2r = n.new("ShaderNodeShaderToRGB")
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].color = (*shadow, 1)
    ramp.color_ramp.elements[1].position = 0.35
    ramp.color_ramp.elements[1].color = (*col, 1)
    l.new(d.outputs[0], s2r.inputs[0]); l.new(s2r.outputs[0], ramp.inputs[0])
    if emit:
        e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (*emit, 1); e.inputs[1].default_value = strength
        add = n.new("ShaderNodeAddShader")
        em = n.new("ShaderNodeEmission"); l.new(ramp.outputs[0], em.inputs[0])
        l.new(em.outputs[0], add.inputs[0]); l.new(e.outputs[0], add.inputs[1]); l.new(add.outputs[0], o.inputs[0])
        m["emit_node"] = e.name
    else:
        em = n.new("ShaderNodeEmission"); l.new(ramp.outputs[0], em.inputs[0]); l.new(em.outputs[0], o.inputs[0])
    return m

rock = toon("rock", (0.10, 0.17, 0.32), (0.025, 0.04, 0.09))
rock2 = toon("rock2", (0.07, 0.12, 0.24), (0.02, 0.03, 0.07))
skin = toon("giant", (0.16, 0.20, 0.30), (0.03, 0.04, 0.07))
black = toon("ink", (0.03, 0.03, 0.04), (0.0, 0.0, 0.0))
eyem = toon("eye", (0.55, 0.25, 0.05), (0.3, 0.12, 0.02), emit=(1.0, 0.45, 0.08), strength=0.0)

# cave tunnel: inverted, displaced cylinder
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=6, depth=60, location=(0, 22, 3), rotation=(math.pi / 2, 0, 0))
cave = bpy.context.object
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=10); bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode='OBJECT')
tex = bpy.data.textures.new("n", 'CLOUDS'); tex.noise_scale = 2.2
dm = cave.modifiers.new("d", 'DISPLACE'); dm.texture = tex; dm.strength = 1.6
cave.data.materials.append(rock)
# floor
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 20, -1.2)); fl = bpy.context.object
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=30); bpy.ops.object.mode_set(mode='OBJECT')
dm = fl.modifiers.new("d", 'DISPLACE'); dm.texture = tex; dm.strength = 0.6
fl.data.materials.append(rock2)
# boulders
import random; random.seed(4)
for i in range(16):
    x = random.choice([-1, 1]) * random.uniform(2.2, 4.8); y = random.uniform(2, 34)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=random.uniform(0.5, 1.4), location=(x, y, -0.8))
    b = bpy.context.object; b.scale = (1, random.uniform(0.8, 1.4), random.uniform(0.6, 1.0))
    b.data.materials.append(rock2)

# Odysseus: round-headed silhouette, foreground left, looking into the cave
bpy.ops.mesh.primitive_cylinder_add(radius=0.2, depth=0.8, location=(-2.3, 4.5, -0.55)); body = bpy.context.object
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.32, location=(-2.3, 4.5, 0.25)); head = bpy.context.object
bpy.ops.mesh.primitive_cone_add(radius1=0.06, radius2=0.0, depth=1.6, location=(-2.0, 4.5, -0.1), rotation=(0, 0.25, 0)); spear = bpy.context.object
for o in (body, head, spear): o.data.materials.append(black)

# the giant: huge dark head at the end of the tunnel, one eye
bpy.ops.mesh.primitive_uv_sphere_add(radius=5.5, location=(0, 40, 4)); gh = bpy.context.object; gh.data.materials.append(skin)
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.5, location=(0, 34.9, 5.0)); eye = bpy.context.object; eye.data.materials.append(eyem)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.55, location=(0, 33.55, 5.0)); pupil = bpy.context.object; pupil.data.materials.append(black)
pupil.scale = (1, 0.4, 1.4)
# eyelids (two half-boxes that slide apart)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 34.6, 6.6)); lid_t = bpy.context.object; lid_t.scale = (2.0, 0.9, 1.2)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 34.6, 3.4)); lid_b = bpy.context.object; lid_b.scale = (2.0, 0.9, 1.2)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 34.4, 7.6)); brow = bpy.context.object; brow.scale = (3.2, 1.2, 0.8); brow.rotation_euler = (0.2, 0, 0)
brow.data.materials.append(skin)
for o in (lid_t, lid_b): o.data.materials.append(skin)

# lights: cold moonlight from the entrance + the eye's own glow
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(60), 0, math.radians(10))); sun = bpy.context.object
sun.data.energy = 2.5; sun.data.color = (0.55, 0.7, 1.0)
bpy.ops.object.light_add(type='POINT', location=(0, 31, 5)); glow = bpy.context.object
glow.data.color = (1.0, 0.55, 0.15); glow.data.shadow_soft_size = 2

# camera
bpy.ops.object.camera_add(location=(-2.6, -2.0, 1.2), rotation=(math.radians(88), 0, math.radians(-4))); cam = bpy.context.object
sc.camera = cam; cam.data.lens = 28

def key(obj, path, f, v):
    setattr(obj, path, v) if not isinstance(v, tuple) else None
    if isinstance(v, tuple):
        getattr(obj, path)[:] = v
    obj.keyframe_insert(path, frame=f)

key(cam, "location", 1, (-2.6, -2.0, 1.2)); key(cam, "location", 90, (0.0, 22.0, 3.6)); key(cam, "location", 150, (0.0, 25.5, 4.6))
key(cam, "rotation_euler", 1, (math.radians(88), 0, math.radians(-4))); key(cam, "rotation_euler", 90, (math.radians(89), 0, 0)); key(cam, "rotation_euler", 150, (math.radians(90), 0, 0))
key(lid_t, "location", 95, (0, 34.6, 5.6)); key(lid_t, "location", 125, (0, 34.6, 6.9))
key(lid_b, "location", 95, (0, 34.6, 4.4)); key(lid_b, "location", 125, (0, 34.6, 3.1))
glow.data.energy = 0; glow.data.keyframe_insert("energy", frame=95)
glow.data.energy = 1800; glow.data.keyframe_insert("energy", frame=125)
en = eyem.node_tree.nodes[eyem["emit_node"]].inputs[1]
en.default_value = 0.0; en.keyframe_insert("default_value", frame=95)
en.default_value = 4.0; en.keyframe_insert("default_value", frame=125)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "cyclops_cave_v02.blend"))
f0 = int(sys.argv[3]) if len(sys.argv) > 3 else 1; f1 = int(sys.argv[4]) if len(sys.argv) > 4 else 150
step = int(sys.argv[5]) if len(sys.argv) > 5 else 1
for f in range(f0, f1 + 1, step):
    sc.frame_set(f); sc.render.filepath = os.path.join(out, f"f_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
