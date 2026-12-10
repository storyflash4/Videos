# Softbody-Weihnachtsvideo: weiche Christbaumkugeln fallen auf ein Gitter und quetschen sich durch.
# Aufruf: python soft_v.py <varianten.json> <name> <ausgabeordner> <modus: frame|proben|all> [bild]
import bpy, sys, math, os, random, json
V = json.load(open(sys.argv[1]))[sys.argv[2]]
out, modus = sys.argv[3], sys.argv[4]
bild = int(sys.argv[5]) if len(sys.argv) > 5 else 60
FPS, N = 30, V.get('N', 450)
random.seed(V.get('seed', 7))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end, sc.render.fps = 1, N, FPS
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.engine = 'CYCLES'; sc.cycles.samples = 6; sc.render.resolution_percentage = 67; sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 1; sc.cycles.transmission_bounces = 1; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.use_adaptive_sampling = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.render.use_persistent_data = True; sc.cycles.use_denoising = True
sc.cycles.device = 'CPU'; sc.render.threads_mode = 'AUTO'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'

def mat(name, col, rough=0.25, metal=0.0, coat=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 3
    return m

# Welt: dunkles Studio mit warmem Licht
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.01, 0.012, 0.02, 1)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -3.2))
boden = bpy.context.object; boden.data.materials.append(mat('boden', (0.05, 0.06, 0.08), 0.35))
boden.modifiers.new('c', 'COLLISION')
boden.location.z = -1.6
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 6, 0), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(mat('wand', tuple(V.get('wand', (0.03, 0.035, 0.05))), 0.6))
for loc, e, c in [((-4, -4, 6), 900, (1, .85, .7)), ((5, -2, 3), 500, (.7, .8, 1)), ((0, 4, 5), 600, (1, .6, .4))]:
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.object
    L.data.energy, L.data.size, L.data.color = e, 4, c
    L.rotation_euler = (0, 0, 0); d = L.constraints.new('TRACK_TO'); d.target = boden
# Lichterkette im Hintergrund (unscharf)
for i in range(40):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(random.uniform(-6, 6), 5.5, random.uniform(-2, 6)))
    bpy.context.object.data.materials.append(mat(f'l{i}', (0, 0, 0), emit=random.choice([(1, .7, .3), (1, .2, .2), (.3, 1, .4)])))

# Gitter: goldene Stäbe, Lücke 0.42 (Kugeln Radius 0.5)
gold = mat('gold', (1, .75, .35), 0.18, 1.0)
gitter = []
for g in V['gitter']:
    ab, z, anz = g['abstand'], g['z'], g.get('anz', 3)
    for r in range(-anz, anz + 1):
        for rot in [(0, math.radians(90), 0), (math.radians(90), 0, 0)]:
            loc = (0, r * ab, z) if rot[0] == 0 else (r * ab, 0, z)
            bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=2 * anz * ab + 0.4, vertices=16, location=loc, rotation=rot)
            s = bpy.context.object; s.data.materials.append(gold); s.modifiers.new('c', 'COLLISION')
            s.collision.thickness_outer = 0.02; s.collision.cloth_friction = 2; gitter.append(s)
for t in V.get('trichter', []):
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=t['oben'], radius2=t['unten'], depth=t['hoehe'], end_fill_type='NOTHING', location=(0, 0, t['z']), rotation=(math.pi, 0, 0))
    tr = bpy.context.object; bpy.ops.object.shade_smooth()
    m = mat('glas', (.9, .95, 1), 0.05); m.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1
    tr.data.materials.append(m); tr.modifiers.new('c', 'COLLISION'); tr.collision.thickness_outer = 0.02; tr.collision.cloth_friction = 1
kugeln = []
for i, K in enumerate(V['kugeln']):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=K.get('sub', 3), radius=K['r'], location=(K['x'], K['y'], K.get('z', 5.0)))
    k = bpy.context.object; bpy.ops.object.shade_smooth(); k.name = K['name']
    k.data.materials.append(mat(f'k{i}', tuple(K['farbe']), 0.12, K.get('metall', 0.35), 1.0))
    cl = k.modifiers.new('cloth', 'CLOTH'); s = cl.settings
    s.quality = 8; s.mass = K.get('masse', 0.9); s.tension_stiffness = s.compression_stiffness = K.get('steif', 4); s.bending_stiffness = 0.2
    s.use_pressure = True; s.uniform_pressure_force = K['druck']; s.air_damping = 0.5
    cl.collision_settings.use_collision = True; cl.collision_settings.distance_min = 0.012
    cl.collision_settings.use_self_collision = False
    cl.point_cache.frame_start, cl.point_cache.frame_end = K['start'], N
    k.modifiers.new('sub', 'SUBSURF').levels = 1
    kugeln.append(k)

# Kamera: leicht von oben schräg, nah
C = V.get('kamera', {'a': [0, -6.0, 2.2], 'b': [0, -5.4, 1.8], 'rx': 73, 'lens': 30})
bpy.ops.object.camera_add(location=C['a'], rotation=(math.radians(C['rx']), 0, 0))
cam = bpy.context.object; sc.camera = cam; cam.data.lens = C['lens']
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = abs(C['a'][1]) + 0.3; cam.data.dof.aperture_fstop = 2.8
cam.keyframe_insert('location', frame=1); cam.location = C['b']; cam.keyframe_insert('location', frame=N)

sc.render.image_settings.file_format = 'PNG'
zeiten = {}
def messe(f):
    dg = bpy.context.evaluated_depsgraph_get()
    for g_i, g in enumerate(V['gitter']):
        for k in kugeln:
            if (k.name, g_i) in zeiten: continue
            me = k.evaluated_get(dg).to_mesh(); zs = [k.matrix_world @ v.co for v in me.vertices]
            mz = max(p.z for p in zs); k.evaluated_get(dg).to_mesh_clear()
            if mz < g['z'] - 0.05: zeiten[(k.name, g_i)] = round(f / FPS, 2)
if modus in ('sim', 'all', 'frame'):
    for f in range(1, (bild if modus == 'frame' else N) + 1):
        sc.frame_set(f)
        if modus != 'frame': messe(f)
    json.dump({f'{a}|{b}': t for (a, b), t in zeiten.items()}, open(os.path.join(out, 'zeiten.json'), 'w'))
if modus == 'frame':
    sc.render.filepath = os.path.join(out, f'probe_{bild:04d}.png'); bpy.ops.render.render(write_still=True)
if modus == 'proben':
    sc.render.resolution_percentage = 40; sc.cycles.samples = 8
    for f in range(1, N + 1):
        sc.frame_set(f); messe(f)
        if f % (N // 5) == 0:
            sc.render.filepath = os.path.join(out, f'p_{f:04d}.png'); bpy.ops.render.render(write_still=True)
if modus == 'all':
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
    sc.render.filepath = os.path.join(out, 'f_'); sc.render.use_overwrite = False
    bpy.ops.render.render(animation=True)
json.dump({f'{a}|{b}': t for (a, b), t in zeiten.items()}, open(os.path.join(out, 'zeiten.json'), 'w'))
print('fertig', zeiten)
