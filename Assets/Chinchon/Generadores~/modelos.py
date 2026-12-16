"""Modela Mesa, Silla y Carta en Blender (bpy), exporta FBX para Unity y renderiza una vista previa.
Uso: python modelos.py <Assets/Chinchon> <preview.png>
Convención (verificada para FBX -Z forward / Y up + Apply Transform):
  Blender +Z -> Unity +Y,  Blender -Y -> Unity +Z (frente de la silla / parte superior de la carta).
"""
import sys, os, math, random
import bpy, bmesh
from mathutils import Vector

ROOT = sys.argv[1]
PREVIEW = sys.argv[2] if len(sys.argv) > 2 else None
MODELS = os.path.join(ROOT, "Models")
TEX = os.path.join(ROOT, "Textures")

# medidas (metros)
CARD_W, CARD_L, CARD_T, CARD_R = 0.062, 0.0961, 0.0004, 0.0034
MESA_LADO, MESA_ALTO = 1.10, 0.76            # superficie del tapete a 0.76 m
TAPETE_Y = MESA_ALTO


def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(nombre, color, tex=None):
    m = bpy.data.materials.get(nombre) or bpy.data.materials.new(nombre)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = 0.6
    if tex:
        n = m.node_tree.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(tex, check_existing=True)
        m.node_tree.links.new(n.outputs["Color"], bsdf.inputs["Base Color"])
        if n.image.depth == 32 or n.image.channels == 4:
            m.node_tree.links.new(n.outputs["Alpha"], bsdf.inputs["Alpha"])
    return m


MATS_ACTUALES = []


def preparar(o):
    for m in MATS_ACTUALES:
        o.data.materials.append(m)


def caja(nombre, size, loc, mat_idx=0, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    preparar(o)
    o.name = nombre
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = o.modifiers.new("bev", "BEVEL"); mod.width = bevel; mod.segments = 3
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for p in o.data.polygons:
        p.material_index = mat_idx
    return o


def cilindro(nombre, r1, r2, h, loc, verts=20, mat_idx=0):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=h, location=loc)
    o = bpy.context.active_object
    preparar(o)
    o.name = nombre
    for p in o.data.polygons:
        p.material_index = mat_idx
    bpy.ops.object.shade_smooth()
    return o


def unir(objs, nombre, mats, uv_cube=1.0):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = nombre
    o.data.name = nombre
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=uv_cube, scale_to_bounds=False, correct_aspect=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    return o


def uv_planar_top(o, mat_idx, x0, x1, y0, y1):
    """UV 0..1 en planta para las caras de un material (p.ej. el tapete)."""
    uv = o.data.uv_layers.active.data
    for p in o.data.polygons:
        if p.material_index != mat_idx:
            continue
        for li in p.loop_indices:
            v = o.data.vertices[o.data.loops[li].vertex_index].co
            uv[li].uv = ((v.x - x0) / (x1 - x0), (v.y - y0) / (y1 - y0))


# ------------------------------------------------------------------ MESA
def crear_mesa(mats):
    MATS_ACTUALES[:] = mats
    L = MESA_LADO
    partes = []
    marco_w, marco_h = 0.07, 0.016
    tablero_top = TAPETE_Y - 0.004
    partes.append(caja("tablero", (L - 0.02, L - 0.02, 0.035), (0, 0, tablero_top - 0.0175), 0, 0.004))
    # tapete (material 1), ligeramente hundido respecto al marco
    inner = L - 2 * marco_w
    partes.append(caja("tapete", (inner, inner, 0.004), (0, 0, TAPETE_Y - 0.002), 1))
    # marco de madera alrededor del tapete
    for sx, sy, w, d in [(0, 1, L, marco_w), (0, -1, L, marco_w), (1, 0, marco_w, inner), (-1, 0, marco_w, inner)]:
        pos = (sx * (L - marco_w) / 2, sy * (L - marco_w) / 2, tablero_top + marco_h / 2)
        partes.append(caja("marco", (w, d, marco_h), pos, 0, 0.006))
    # faldón
    ap_h, ap_t = 0.09, 0.025
    off = L / 2 - 0.09
    for sx, sy, w, d in [(0, 1, 2 * off, ap_t), (0, -1, 2 * off, ap_t), (1, 0, ap_t, 2 * off), (-1, 0, ap_t, 2 * off)]:
        partes.append(caja("faldon", (w, d, ap_h), (sx * off, sy * off, tablero_top - 0.035 - ap_h / 2), 0, 0.003))
    # patas torneadas
    pata_h = tablero_top - 0.035
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (off), sy * (off)
            partes.append(cilindro("pata", 0.026, 0.034, pata_h * 0.55, (x, y, pata_h * 0.275)))
            partes.append(cilindro("pata", 0.034, 0.03, pata_h * 0.45, (x, y, pata_h * 0.775)))
            partes.append(cilindro("anillo", 0.042, 0.042, 0.03, (x, y, pata_h * 0.55)))
            partes.append(caja("dado", (0.07, 0.07, 0.1), (x, y, pata_h - 0.05), 0, 0.004))
    o = unir(partes, "Mesa", mats)
    uv_planar_top(o, 1, -inner / 2, inner / 2, -inner / 2, inner / 2)
    return o


# ------------------------------------------------------------------ SILLA (frente hacia -Y)
def crear_silla(mats):
    MATS_ACTUALES[:] = mats
    partes = []
    s, h = 0.44, 0.45
    partes.append(caja("asiento", (s, s, 0.03), (0, 0, h - 0.015), 0, 0.004))
    partes.append(caja("cojin", (s - 0.04, s - 0.04, 0.035), (0, 0, h + 0.017), 1, 0.012))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (s / 2 - 0.03), sy * (s / 2 - 0.03)
            partes.append(cilindro("pata", 0.016, 0.02, h - 0.03, (x, y, (h - 0.03) / 2), 16))
    # respaldo (atrás = +Y)
    yb = s / 2 - 0.03
    for sx in (-1, 1):
        partes.append(caja("poste", (0.035, 0.035, 0.48), (sx * (s / 2 - 0.03), yb, h + 0.24), 0, 0.004))
    for z in (h + 0.2, h + 0.33, h + 0.45):
        partes.append(caja("listón", (s - 0.03, 0.02, 0.06 if z < h + 0.4 else 0.08), (0, yb, z), 0, 0.004))
    for sx in (-1, 1):  # travesaños
        partes.append(caja("trav", (0.02, s - 0.06, 0.02), (sx * (s / 2 - 0.03), 0, 0.15), 0))
    return unir(partes, "Silla", mats)


# ------------------------------------------------------------------ CARTA (frente = +Z, parte superior = -Y)
def crear_carta(mats):
    me = bpy.data.meshes.new("Carta")
    bm = bmesh.new()
    hw, hl, r, seg = CARD_W / 2, CARD_L / 2, CARD_R, 8
    pts = []
    for cx, cy, a0 in [(hw - r, hl - r, 0), (-hw + r, hl - r, 90), (-hw + r, -hl + r, 180), (hw - r, -hl + r, 270)]:
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    t = CARD_T / 2
    top = [bm.verts.new((x, y, t)) for x, y in pts]
    bot = [bm.verts.new((x, y, -t)) for x, y in pts]
    ct = bm.verts.new((0, 0, t)); cb = bm.verts.new((0, 0, -t))
    n = len(pts)
    caras = []
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((ct, top[i], top[j])); f.material_index = 0; caras.append(f)
        f = bm.faces.new((cb, bot[j], bot[i])); f.material_index = 1; caras.append(f)
        f = bm.faces.new((top[j], top[i], bot[i], bot[j])); f.material_index = 2
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            x, y, z = lp.vert.co
            if f.material_index == 0:      # frente: arriba de la carta en -Y, vista desde +Z
                lp[uv].uv = (0.5 - x / CARD_W, 0.5 - y / CARD_L)
            elif f.material_index == 1:    # reverso, vista desde -Z
                lp[uv].uv = (0.5 + x / CARD_W, 0.5 - y / CARD_L)
            else:
                lp[uv].uv = (0.5, 0.5)
    bm.normal_update()
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("Carta", me)
    bpy.context.collection.objects.link(o)
    for m in mats:
        me.materials.append(m)
    return o


def exportar(o, nombre):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    path = os.path.join(MODELS, nombre + ".fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"},
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                             axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                             mesh_smooth_type="FACE", use_mesh_modifiers=True, path_mode="STRIP",
                             embed_textures=False, add_leaf_bones=False, bake_anim=False)
    print("exportado", path)


# ------------------------------------------------------------------ main
limpiar()
os.makedirs(MODELS, exist_ok=True)
m_madera = material("Madera", (0.45, 0.28, 0.16), os.path.join(TEX, "Entorno", "Madera.png"))
m_tapete = material("Tapete", (0.1, 0.35, 0.2), os.path.join(TEX, "Entorno", "Tapete.png"))
m_tela = material("Tela", (0.5, 0.1, 0.12), os.path.join(TEX, "Entorno", "Tela.png"))
m_frente = material("CartaFrente", (1, 1, 1), os.path.join(TEX, "Cartas", "oros_01.png"))
m_reverso = material("CartaReverso", (1, 1, 1), os.path.join(TEX, "Cartas", "reverso.png"))
m_canto = material("CartaCanto", (0.95, 0.93, 0.88))

mesa = crear_mesa([m_madera, m_tapete])
for p in mesa.data.polygons: pass
silla = crear_silla([m_madera, m_tela])
carta = crear_carta([m_frente, m_reverso, m_canto])
for o, nm in [(mesa, "Mesa"), (silla, "Silla"), (carta, "Carta")]:
    exportar(o, nm)

if not PREVIEW:
    sys.exit(0)

# ------------------------------------------------------------------ escena de vista previa
random.seed(3)
dist = 0.78
for k, (x, y, rz) in enumerate([(0, -dist, 0), (dist, 0, 90), (0, dist, 180), (-dist, 0, 270)]):
    c = silla.copy(); c.data = silla.data
    bpy.context.collection.objects.link(c)
    c.location = (x, y, 0)
    c.rotation_euler = (0, 0, math.radians(rz + 180))  # frente (-Y) mirando a la mesa
silla.hide_render = True
carta.hide_render = True

cartas_tex = sorted(f for f in os.listdir(os.path.join(TEX, "Cartas")) if f[0] in "obce" and "_" in f and "comodin" not in f)


def poner_carta(tex, loc, rot_z, boca_arriba=True, tilt=0.0):
    c = carta.copy(); c.data = carta.data.copy()
    bpy.context.collection.objects.link(c)
    c.hide_render = False
    if tex:
        m = m_frente.copy()
        m.node_tree.nodes["Image Texture"].image = bpy.data.images.load(os.path.join(TEX, "Cartas", tex), check_existing=True)
        c.data.materials[0] = m
    c.location = loc
    c.rotation_euler = (tilt, 0 if boca_arriba else math.pi, math.radians(rot_z))
    return c


y0 = TAPETE_Y + CARD_T / 2
# mazo en el centro
for i in range(30):
    poner_carta(None, (-0.05 + random.uniform(-0.001, 0.001), 0.0, y0 + i * CARD_T * 1.05), random.uniform(-2, 2), False)
# descarte
poner_carta("copas_07.png", (0.06, 0.0, y0), 8)
# mano del jugador sur, en abanico boca arriba (de cara a la cámara)
mano = ["oros_01.png", "oros_02.png", "oros_03.png", "espadas_12.png", "copas_12.png", "bastos_12.png", "copas_11.png"]
for i, t in enumerate(mano):
    a = (i - 3) * 9
    px = math.sin(math.radians(a)) * 0.12
    py = -0.42 + math.cos(math.radians(a)) * 0.12 - 0.12
    poner_carta(t, (px, py, y0 + 0.001 + i * 0.0006), 180 - a, True)
# manos boca abajo de los rivales
for (cx, cy, rz) in [(0.36, 0, 90), (0, 0.36, 180), (-0.36, 0, 270)]:
    for i in range(7):
        off = (i - 3) * 0.035
        dx, dy = (0, off) if rz in (90, 270) else (off, 0)
        poner_carta(None, (cx + dx, cy + dy, y0 + i * 0.0006), rz + (i - 3) * 2, False)

# suelo, luces y cámara
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
suelo = bpy.context.active_object
suelo.data.materials.append(material("Suelo", (0.33, 0.25, 0.2)))
bpy.ops.object.light_add(type="AREA", location=(0.3, -0.6, 2.4))
luz = bpy.context.active_object; luz.data.energy = 45; luz.data.size = 1.6
bpy.ops.object.light_add(type="SUN", location=(2, -2, 3))
sol = bpy.context.active_object; sol.data.energy = 1.5; sol.rotation_euler = (math.radians(50), 0, math.radians(35))
bpy.ops.object.camera_add(location=(0.0, -1.45, 1.55))
cam = bpy.context.active_object
cam.data.lens = 30
d = Vector((0, -0.05, TAPETE_Y)) - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
bpy.context.scene.camera = cam
w = bpy.data.worlds.new("w"); bpy.context.scene.world = w
w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.25, 0.25, 0.28, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1280, 800
sc.view_settings.view_transform = "Standard"
sc.render.filepath = PREVIEW
bpy.ops.render.render(write_still=True)
print("render ok")
