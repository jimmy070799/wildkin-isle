"""Wildkin Isle helpers on top of bl_kit. All coordinates here are three.js style: x right, y up, z forward."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl_kit import *
import bl_kit
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
LOW = 'low' in sys.argv; PREV = os.environ.get('PREV')
def P(x, y, z): return Vector((x, -z, y))
def T(p): return p.x, p.z, -p.y                      # blender point -> three coords
def B(r, x, y, z, sx=1, sy=None, sz=None, sub=3, m=None):
    sy = sx if sy is None else sy; sz = sx if sz is None else sz
    return ball('b', r, P(x, y, z), (sx, sz, sy), m, max(1, sub - (1 if LOW else 0)))
def TB(pts, radii, seg=10, m=None, flat=1.): return tube('t', [P(*p) for p in pts], radii, m, max(4, seg - (3 if LOW else 0)), None, flat)
def setmat(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o
def col(o, fn):
    "fn(x,y,z, nx,ny,nz) in three coords"
    return paint(o, lambda p, n: fn(*T(p), n.x, n.z, -n.y))
def flat(o, c): return paint(o, lambda p, n: c)
def ss(a, b, x):
    t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def nz(x, y, z, s=1): return noise.noise(Vector((x * s, y * s, z * s))) * .5 + .5
def node(name, loc=(0, 0, 0), parent=None):
    "loc is where the pivot sits in the whole model, whatever it is parented to."
    if parent: q = T(parent.matrix_world.translation); loc = [loc[i] - q[i] for i in range(3)]
    e = empty(name, P(*loc), parent); bpy.context.view_layer.update(); return e
def attach(objs, nd, name=None):
    "Geometry was modelled in world space; hang it on a pivot node without moving it."
    objs = objs if isinstance(objs, list) else [objs]
    ey = [o for o in objs if o.name.startswith('eyeobj')]        # eyes get their own pivot so they can blink
    if ey and len(ey) < len(objs):
        objs = [o for o in objs if o not in ey]; q = [T(v.co) for o in ey for v in o.data.vertices]; c = [(min(p[i] for p in q) + max(p[i] for p in q)) / 2 for i in range(3)]
        attach(ey, node(nd.name.split('__')[0] + '__eyes', c, nd))
    o = join(name or nd.name + '_m', objs) if len(objs) > 1 else objs[0]; o.name = name or nd.name + '_m'
    bpy.context.view_layer.update(); w = nd.matrix_world.translation
    for v in o.data.vertices: v.co -= w
    o.parent = nd; o.data.update(); return o
def leaves(surf, n, L, W, colfn, m, pred=None, lift=.35, seed=1, comb=None, fold=.15, soft=True, tri=False):
    """Scatter little leaf/fur cards over a surface. comb=(x,y,z) three-space direction they lie along."""
    r = random.Random(seed); me = surf.data; ps = list(me.polygons); cum = []; s = 0
    for p in ps: s += p.area; cum.append(s)
    import bisect
    V, F, N, C = [], [], [], []; tries = 0
    while len(F) < n * (1 if tri else 2) and tries < n * 12:
        tries += 1; p = ps[min(len(ps) - 1, bisect.bisect(cum, r.random() * s))]; vs = [me.vertices[i].co for i in p.vertices]
        a, b = r.random(), r.random(); a, b = (1 - a, 1 - b) if a + b > 1 else (a, b); c = vs[0] + (vs[1] - vs[0]) * a + (vs[2] - vs[0]) * b; nr = p.normal.copy()
        if pred and not pred(*T(c), nr.x, nr.z, -nr.y): continue
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))
        if comb: d = d * .35 + P(*comb) * 1.2
        d = (d - nr * d.dot(nr)).normalized(); side = nr.cross(d); k = .7 + r.random() * .6; l, w = L * k, W * k
        d = (d + nr * lift * (.5 + r.random())).normalized(); q = len(V); base = c - nr * .01
        V += [base, base + d * l * .5 + side * w * .5 + nr * fold * l, base + d * l, base + d * l * .5 - side * w * .5 + nr * fold * l] if not tri else [base - side * w * .5, base + d * l, base + side * w * .5]
        F += [(q, q + 1, q + 2), (q, q + 2, q + 3)] if not tri else [(q, q + 2, q + 1)]
        cc = colfn(*T(c), nr.x, nr.z, -nr.y, r.random()); cc = bl_kit._lin(cc) if isinstance(cc, str) else cc; kk = 3 if tri else 4
        C += [[x * .8 for x in cc]] + [cc] * (kk - 1); N += [(nr * (1 if soft else .3) + d * .15).normalized()] * kk
    o = mesh('leaves', V, F, m); at = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(C): at.data[i].color = (*c, 1)
    o.data.color_attributes.active_color = at
    for p in o.data.polygons: p.use_smooth = True
    o.data.normals_split_custom_set_from_vertices(N); return o
def shape(outline, bend=0, m=None, thick=0, name='s'):
    "Leaf/petal blade from (half width, length) profile along +Z local, returned in blender coords flat on XY."
    V, F = [], []
    for w, l in outline: V += [(-w, -l, bend * l * l), (0, -l, bend * l * l - w * .25), (w, -l, bend * l * l)]
    for i in range(len(outline) - 1):
        a = i * 3; F += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
    return smooth_(mesh(name, V, F, m))
def xf(o, loc=(0, 0, 0), rot=(0, 0, 0), sc=1):
    "three-space euler XYZ rotation (pitch,yaw,roll) then translate"
    from mathutils import Euler
    R = Matrix.Rotation(rot[1], 4, 'Z') @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Rotation(-rot[2], 4, 'Y')
    M = Matrix.Translation(P(*loc)) @ R @ Matrix.Scale(sc, 4); o.data.transform(M); o.data.update(); return o
def out(name, targets=None, **pv):
    bpy.context.view_layer.update(); export(f'{ROOT}/assets/{"low" if LOW else "high"}/{name}.glb', anim=False)
    if PREV and not LOW: preview(f'{PREV}/{name}.png', **pv)
def shadeAO(objs, strength=.5, dist=.3, rays=16, keep=('leaf',)):
    "AO bake that leaves foliage/fur cards alone (they would shadow themselves black)."
    sv = []
    for o in objs:
        ids = {i for i, s in enumerate(o.data.materials) if s and s.name.split('.')[0] in keep}; c = o.data.color_attributes.get('Col')
        if not c: continue
        vs = {v for p in o.data.polygons if p.material_index in ids for v in p.vertices}; sv.append((o, {v: tuple(c.data[v].color) for v in vs}))
    ao(objs, strength, dist, rays)
    for o, d in sv:
        c = o.data.color_attributes['Col']
        for v, k in d.items(): q = c.data[v].color; r_ = max(.0, min(1, q[0] / max(1e-4, k[0]))); f = .86 + .14 * r_; c.data[v].color = (k[0] * f, k[1] * f, k[2] * f, 1)
