# AI Engineering Trials — вибростол, версия для соревнования (Blender 5.3, rigid body + breakable constraints).
# TOWER=файл.json PHASE=0|1|2 blender -b --factory-startup -P shake_table.py -- <out_dir> [render]
# ФИКСИРУЕТСЯ до отправки задания моделям: хеш файла записан в ../фиксация.md, после этого не менять.
# Башни читаются из towers/*.json: {"name", "nodes": [[x,y,z],...], "members": [[i,j],...], "roof": [i,...]}
# Единицы — метры, килограммы, секунды. Стол трясётся по X, ступени Level 1..N с пиковым ускорением PGA (g).
import bpy, json, math, os, sys, glob
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(ARGS[0] if ARGS else os.path.join(os.path.dirname(__file__), 'out'))
RENDER = 'render' in ARGS
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))

P = dict(
    fps=60, substeps=20, iters=60,
    stick=0.03, density=500.0,        # рейка 3x3 см, сосна
    roof_mass=float(os.environ.get('ROOF', 8.0)),
    thr=float(os.environ.get('THR', 0.15)),     # порог разрыва узла на растяжение/сдвиг (импульс за подшаг)
    thr_m=float(os.environ.get('THRM', 0.01)), # порог потери жёсткости узла на изгиб
    freq=2.0, level_s=6.0, ramp_s=0.5,
    pga=[round(0.1 * k, 2) for k in range(1, 31)],   # Level 1..30 = 0.1..3.0 g (до 12.12 было 15 ступеней, см. фиксацию)
    phase=[0.0, 2 * math.pi / 3, 4 * math.pi / 3][int(os.environ.get('PHASE', 0))],  # 3 прогона, медиана
    tail_s=3.0,                                       # после падения досчитываем 3 с и останавливаемся
    gap=1.6,
)
G = 9.81

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = P['fps']
    return sc

def mat(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*rgb, 1)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.6
    return m

def box(name, size, loc, material=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: o.data.materials.append(material)
    return o

def rb(o, kind='ACTIVE', mass=1.0, kinematic=False):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.rigidbody.object_add(type=kind)
    r = o.rigid_body; r.collision_shape = 'BOX'; r.collision_margin = 0.001
    r.friction = 0.6; r.restitution = 0.0
    r.linear_damping = 0.05; r.angular_damping = 0.1
    if kind == 'ACTIVE': r.mass = mass
    r.kinematic = kinematic
    o.select_set(False)
    return r

def _constraint(a, b, at, kind, thr, tag):
    e = bpy.data.objects.new(f'{tag}_{a.name}_{b.name}', None)
    bpy.context.collection.objects.link(e); e.location = at
    bpy.context.view_layer.objects.active = e; e.select_set(True)
    bpy.ops.rigidbody.constraint_add(type=kind)
    c = e.rigid_body_constraint
    c.object1, c.object2 = a, b
    c.disable_collisions = True
    c.use_override_solver_iterations = True; c.solver_iterations = 80
    if thr is not None:
        c.use_breaking = True; c.breaking_threshold = thr
    e.select_set(False)
    return e

def joint(a, b, at, thr, k=1.0):
    """Клеевой узел = шарнир (POINT: держит растяжение/сжатие/сдвиг, прочный)
    + жёсткость на изгиб (FIXED: слабый порог, ломается первым и превращает узел в шарнир)."""
    if thr is None:
        return _constraint(a, b, at, 'FIXED', None, 'JF')
    _constraint(a, b, at, 'FIXED', P['thr_m'] * k, 'JM')
    return _constraint(a, b, at, 'POINT', thr * k, 'JP')

def stick_between(name, p, q, material):
    p, q = Vector(p), Vector(q); d = q - p; L = d.length
    s = P['stick']
    o = box(name, (s, s, max(L - s, 0.01)), (p + q) / 2, material)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o, L

# ------------------------------------------------------------------- стол и тряска
def build_table(width):
    m = mat('table', (0.25, 0.27, 0.3))
    t = box('ShakeTable', (width, 1.2, 0.06), (0, 0, -0.03), m)
    rb(t, 'PASSIVE', kinematic=True)
    g = box('Ground', (width + 8, 8, 0.1), (0, 0, -0.5), mat('ground', (0.12, 0.12, 0.13)))
    rb(g, 'PASSIVE')
    return t

def table_x(t):
    """Смещение стола (м) в момент t. Ступень k: синус freq Гц с амплитудой из PGA, плавный разгон."""
    k = int(t // P['level_s'])
    w = 2 * math.pi * P['freq']
    if k >= len(P['pga']):                       # после последней ступени — плавное затухание за 1 с, без рывка
        u = min(1.0, (t - len(P['pga']) * P['level_s']) / 1.0); u = u * u * (3 - 2 * u)
        return P['pga'][-1] * G / w**2 * (1 - u) * math.sin(w * t + P['phase']), None
    tl = t - k * P['level_s']
    a_prev = P['pga'][k - 1] * G / w**2 if k > 0 else 0.0
    a_now = P['pga'][k] * G / w**2
    u = min(1.0, tl / P['ramp_s']); u = u * u * (3 - 2 * u)
    amp = a_prev + (a_now - a_prev) * u
    return amp * math.sin(w * t + P['phase']), k

def animate_table(tbl, frames):
    for f in range(1, frames + 1):
        x, _ = table_x((f - 1) / P['fps'])
        tbl.location.x = x
        tbl.keyframe_insert('location', index=0, frame=f)
    for fc in tbl.animation_data.action.fcurves if hasattr(tbl.animation_data.action, 'fcurves') else []:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ------------------------------------------------------------------- башня из JSON
def build_tower(spec, x0, tbl, color):
    wood = mat('wood_' + spec['name'], (0.72, 0.55, 0.33))
    N = [Vector(n) + Vector((x0, 0, 0)) for n in spec['nodes']]
    at_node = {i: [] for i in range(len(N))}
    sticks, total = [], 0.0
    for k, (i, j) in enumerate(spec['members']):
        o, L = stick_between(f"{spec['name']}_m{k:03d}", N[i], N[j], wood)
        rb(o, 'ACTIVE', mass=P['density'] * P['stick']**2 * L)
        sticks.append(o); total += L
        at_node[i].append(o); at_node[j].append(o)
    joints = []
    for i, objs in at_node.items():
        for a in range(len(objs)):
            for b in range(a + 1, len(objs)):
                joints.append((i, objs[a], objs[b], N[i].copy(), joint(objs[a], objs[b], N[i], P['thr'])))
        if N[i].z < 1e-6:                       # ноги приклеены к столу намертво
            for o in objs: joint(tbl, o, N[i], None)
    top = [N[i] for i in spec['roof']]
    c = sum(top, Vector()) / len(top)
    xs = [p.x for p in top]; ys = [p.y for p in top]
    roof = box(f"{spec['name']}_roof", (max(xs) - min(xs) + 0.04, max(ys) - min(ys) + 0.04, 0.04),
               c + Vector((0, 0, P['stick'] / 2 + 0.02)), mat('roof_' + spec['name'], color))
    rb(roof, 'ACTIVE', mass=P['roof_mass'])
    roof_x0 = roof.location.x - tbl.location.x
    for i in spec['roof']:
        for o in at_node[i]:
            joints.append((i, roof, o, N[i].copy(), joint(roof, o, N[i], P['thr'], 3.0)))
    # локальные координаты узла в каждой из двух деталей — чтобы потом видеть, разошёлся ли узел
    bpy.context.view_layer.update()
    jl = [(i, a, b, a.matrix_world.inverted() @ p, b.matrix_world.inverted() @ p) for i, a, b, p, e in joints]
    return dict(name=spec['name'], roof=roof, z0=roof.location.z, joints=jl, total_len=total, roof_x0=roof_x0,
                n_members=len(sticks), nodes0=[list(n) for n in spec['nodes']])

def canonical(spec):
    """Единый порядок узлов и реек: результат не зависит от того, в каком порядке модель их перечислила."""
    order = sorted(range(len(spec['nodes'])), key=lambda i: tuple(round(v, 4) for v in spec['nodes'][i][::-1]))
    new = {old: k for k, old in enumerate(order)}
    mem = sorted(tuple(sorted((new[i], new[j]))) for i, j in spec['members'])
    return dict(spec, nodes=[spec['nodes'][i] for i in order], members=[list(m) for m in mem],
                roof=sorted(new[i] for i in spec['roof']))

# ------------------------------------------------------------------- сцена
def main():
    sc = reset()
    files = [os.environ['TOWER']] if os.environ.get('TOWER') else \
        sorted(glob.glob(os.path.join(os.environ.get('TOWERS', os.path.join(HERE, 'towers')), '*.json')))
    specs = [canonical(json.load(open(f, encoding='utf-8'))) for f in files]   # TOWER=файл — одна башня в центре стола
    width = P['gap'] * len(specs) + 1.0
    tbl = build_table(width)
    colors = [(0.85, 0.35, 0.2), (0.2, 0.55, 0.85), (0.3, 0.75, 0.35), (0.8, 0.7, 0.2)]
    towers = [build_tower(s, (k - (len(specs) - 1) / 2) * P['gap'], tbl, colors[k % 4]) for k, s in enumerate(specs)]

    frames = int(len(P['pga']) * P['level_s'] * P['fps']) + P['fps']
    if os.environ.get('DBG'): frames = int(os.environ['DBG'])
    if os.environ.get('NOSHAKE'): P['pga'] = [0.0] * len(P['pga'])
    animate_table(tbl, frames)
    sc.frame_start, sc.frame_end = 1, frames
    w = sc.rigidbody_world
    w.substeps_per_frame = P['substeps']; w.solver_iterations = P['iters']
    w.point_cache.frame_start, w.point_cache.frame_end = 1, frames

    log = {t['name']: dict(members=t['n_members'], length_m=round(t['total_len'], 2), joints=len(t['joints']),
                           roof_z=[], broken=[], fail_level=None, fail_t=None, first_breaks=[],
                           max_sway_mm_by_level={}) for t in towers}
    seen = {t['name']: set() for t in towers}
    last = frames
    for f in range(1, frames + 1):
        if f > last: break
        sc.frame_set(f)
        t = (f - 1) / P['fps']; _, lvl = table_x(t)
        if f % 6: continue                              # пишем 10 раз в секунду
        for T in towers:
            L = log[T['name']]
            rp = T['roof'].matrix_world.translation
            z = rp.z
            L['roof_z'].append(round(z, 4))
            if lvl is not None and L['fail_level'] is None:   # раскачка крыши относительно стола, мм
                sway = abs(rp.x - tbl.matrix_world.translation.x - T['roof_x0']) * 1000
                key = str(lvl + 1); L['max_sway_mm_by_level'][key] = round(max(sway, L['max_sway_mm_by_level'].get(key, 0)), 1)
            nb = 0
            for k, (i, a, b, pa, pb) in enumerate(T['joints']):
                if ((a.matrix_world @ pa) - (b.matrix_world @ pb)).length > 0.02:
                    nb += 1
                    if lvl is not None and i not in seen[T['name']]:   # один раз на узел; после конца тряски не пишем
                        seen[T['name']].add(i)
                        if len(L['first_breaks']) < 8:
                            L['first_breaks'].append(dict(t=round(t, 1), level=(lvl + 1) if lvl is not None else None,
                                                          node=i, xyz=[round(v, 3) for v in T['nodes0'][i]],
                                                          roof_joint=(a is T['roof'] or b is T['roof'])))
            L['broken'].append(nb)
            if L['fail_level'] is None and z < 0.75 * T['z0']:
                L['fail_level'] = (lvl + 1) if lvl is not None else 'after'
                L['fail_t'] = round(t, 2)
                L['fail_pga_g'] = P['pga'][lvl] if lvl is not None else None
        if all(log[T['name']]['fail_level'] is not None for T in towers) and last == frames:
            last = min(frames, f + int(P['tail_s'] * P['fps']))
    for T in towers:
        L = log[T['name']]
        L['survived_levels'] = (L['fail_level'] - 1) if isinstance(L['fail_level'], int) else len(P['pga'])
    res = dict(params=P, towers=log)
    json.dump(res, open(os.path.join(OUT, 'result.json'), 'w', encoding='utf-8'), indent=1)
    for n, L in log.items():
        print(f"RESULT {n}: members={L['members']} len={L['length_m']}m fail_level={L['fail_level']} "
              f"t={L['fail_t']} broken_end={L['broken'][-1]}/{L['joints']}")

    if RENDER:
        cam_data = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_data)
        sc.collection.objects.link(cam); sc.camera = cam
        cam.location = (0, -5.2, 1.6); cam.rotation_euler = (math.radians(84), 0, 0); cam_data.lens = 35
        sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
        sun.data.energy = 3.5; sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(sun)
        wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
        wd.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.6, 0.68, 1)
        wd.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6
        sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = 960, 540
        marks = sorted({int((k * P['level_s'] + P['level_s'] - 0.5) * P['fps']) for k in range(len(P['pga']))})
        for f in [1] + marks:
            sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f'f{f:05d}.png')
            bpy.ops.render.render(write_still=True)

main()
