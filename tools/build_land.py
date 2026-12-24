import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wk import *
sys.argv_ = sys.argv
import importlib
def D(n): return int(n * (.35 if LOW else 1))
def mats(): return dict(wood=mat('wood', vcol=True, rough=.95), stone=mat('stone', vcol=True, rough=.92), foliage=mat('foliage', vcol=True, rough=.85, double=True), cloth=mat('cloth', vcol=True, rough=.9, double=True), rune=mat('rune', '#565060', emit='#ffffff', strength=.2), crystal=mat('crystal', '#a0a0b0', rough=.2), metal=mat('metal', vcol=True, rough=.4, metal=.6), dormant=mat('dormant', vcol=True, rough=.85, double=True), bloom=mat('bloom', vcol=True, rough=.8, double=True), glow=mat('glow', '#ffd9a0', emit='#ffb060'))
def woodc(a, b, s=1): return lambda x, y, z, nx, ny, n_: mix(mix(a, b, nz(x * 2, y * 2, z * 9, s) * .9), '#5f8a42', ss(.62, .78, nz(x, y, z, 2.3)) * ss(.2, .7, ny) * .6)
def stonec(x, y, z, nx, ny, n_): return mix(mix(mix('#6f6a72', '#bdb4a6', nz(x, y, z, 2.6) * .8 + ny * .2), '#e2dac6', ss(.7, .82, nz(x, y, z, 6)) * .4), mix('#4d8232', '#93c24c', nz(x, y, z, 7)), ss(.5, .85, ny + (nz(x, y, z, 2.5) - .5) * 1.1) * .85)
def chip(o, amt=.03): mod(o, 'SUBSURF', levels=1 if LOW else 2, subdivision_type='SIMPLE'); rough(o, amt, 2.4, len(o.name)); mod(o, 'DECIMATE', ratio=.4); return smooth_(o, 35)
def board(X, a, b, w, t, c1='#6d5038', c2='#a98a64', tw=0):
    A, B_ = Vector(a), Vector(b); L = (B_ - A).length; o = box('bd', (w, L, t), (0, 0, 0), None, .012)
    for v in o.data.vertices:
        if abs(v.co.y) > L * .48: v.co.y += (random.random() - .5) * .09
    d = P(*B_) - P(*A); q = d.to_track_quat('Y', 'Z'); o.data.transform(Matrix.Translation((P(*A) + P(*B_)) / 2) @ q.to_matrix().to_4x4() @ Matrix.Rotation(tw, 4, 'Y')); setmat(o, X['wood']); col(o, woodc(c1, c2, 3)); return smooth_(o, 30)
def ship(X):
    root = node('ship'); random.seed(8); O = []; L = 3.6
    def hull(u, v):   # u -1 stern..1 bow, v 0 keel..1 gunwale : returns half width, height
        w = 1.35 * (1 - max(0, u) ** 2.6) * (1 - max(0, -u) ** 4 * .35); return w * math.sin(v * math.pi * .5) ** .62, .05 + v * 1.25 + abs(u) ** 2.4 * .55 * v + max(0, u) ** 3 * .25
    rows = 7
    for s in (-1, 1):
        for i in range(rows):
            v0, v1 = i / rows, (i + 1.12) / rows; u = -1.0
            while u < .99:
                du = .34 + random.random() * .22; u1 = min(1, u + du); hole = s > 0 and -.35 < u + du / 2 < .3 and 1 < i < 6 or (i > 4 and random.random() < .35) or (s < 0 and i > 5 and u > .2)
                if not hole:
                    n = 3; V, F = [], []
                    for k in range(n + 1):
                        q = u + (u1 - u - .008) * k / n
                        for v in (v0, v1):
                            w, h = hull(q, v); V.append(P(s * w, h, q * L)); V.append(P(s * (w - .07), h, q * L))
                    for k in range(n): a = k * 4; F += [(a, a + 4, a + 6, a + 2), (a + 1, a + 3, a + 7, a + 5), (a + 2, a + 6, a + 7, a + 3), (a, a + 1, a + 5, a + 4)]
                    F += [(0, 2, 3, 1), (n * 4, n * 4 + 1, n * 4 + 3, n * 4 + 2)]; o = mesh('pl', V, F, X['wood']); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); k_ = random.random() * .25; red = i == rows - 2
                    col(o, lambda x, y, z, *q: mix(mix('#5a3f2b' if not red else '#8f3b2c', '#9a7650' if not red else '#c9604a', nz(x, y * 3, z * .8, 5) * .7 + k_), '#4f7a44', ss(.5, 0, y) * .5)); O.append(o)
                u = u1
    for i in range(9):   # ribs
        u = -.85 + i * .2; pts = []
        for k in range(9): v = abs(k - 4) / 4; w, h = hull(u, v); pts.append((math.copysign(w - .09, k - 4) if k != 4 else 0, h + .05, u * L))
        if 2 < i < 6: pts = pts[:7]
        o = TB(pts, [.06] * len(pts), 5); setmat(o, X['wood']); col(o, woodc('#4c3524', '#7d5e40')); O.append(o)
    k = TB([(0, 1.95, L * 1.06), (0, .9, L * 1.02), (0, .1, L * .8), (0, .02, 0), (0, .1, -L * .9), (0, 1.5, -L * 1.02)], [.07, .1, .11, .11, .11, .09], 6); setmat(k, X['wood']); col(k, woodc('#4c3524', '#86623f')); O.append(k)
    for u in (-.62, -.5, -.38, .42, .55): w = hull(u, .8)[0]; O.append(board(X, (-w, 1.05, u * L), (w, 1.05, u * L), .34, .05))
    m = TB([(0, .1, .5), (.25, 1.6, .55), (.62, 3.4, .5), (.7, 3.75, .5)], [.12, .11, .08, .04], 8); setmat(m, X['wood']); col(m, woodc('#5e432d', '#a07c54')); O.append(smooth_(m)); O.append(smooth_(setmat(col(TB([(-.75, 2.55, .15), (.45, 2.95, .53), (1.6, 3.2, .9)], [.045, .055, .035], 6), woodc('#5e432d', '#a07c54')), X['wood'])))
    n = 7; V, F = [], []
    for i in range(n + 1):
        for j in range(n + 1): u, v = i / n, j / n; V.append(P(-.75 + 2.2 * u, 2.55 + .62 * u - v * (1.5 + .35 * math.sin(u * 9) + (.3 if i % 2 else 0) * ss(.8, 1, v)), .15 + .7 * u + .35 * math.sin(v * 2.4) + .08 * math.sin(u * 14)))
    for i in range(n):
        for j in range(n):
            if (i, j) in ((3, 3), (3, 4), (4, 4), (6, 6), (0, 6)): continue
            q = i * (n + 1) + j; F.append((q, q + 1, q + n + 2, q + n + 1))
    s = mesh('sail', V, F, X['cloth']); col(s, lambda x, y, z, *q: mix(mix('#cfc3a4', '#fbf4e0', nz(x, y, z, 2)), '#e2572c', ss(.23, .19, abs(((x + .75) / 2.2) - .5)) * .85)); O.append(smooth_(s))
    for (x, z, r_, tip) in ((1.95, 1.0, .3, 1), (2.45, -.2, .27, 0)):   # barrels
        b_ = lathe('br', [(.8 * r_, -.42), (.98 * r_, -.2), (1.05 * r_, 0), (.98 * r_, .2), (.8 * r_, .42), (.001, .42)], None, 12); b_.data.transform(Matrix.Translation(P(x, .3 if tip else .42, z)) @ (Matrix.Rotation(1.45, 4, 'X') @ Matrix.Rotation(.5, 4, 'Y') if tip else Matrix.Identity(4))); setmat(b_, X['wood']); col(b_, lambda x_, y, z_, *q: mix('#6d4a2c', '#b98a58', nz(x_ * 4, y, z_ * 4, 3))); O.append(smooth_(b_, 40))
    c = box('cr', (.7, .7, .6), P(2.1, .28, -1.3), None, .03); c.data.transform(Matrix.Translation(P(2.1, .28, -1.3)) @ Matrix.Rotation(.5, 4, 'Z') @ Matrix.Rotation(.12, 4, 'X') @ Matrix.Translation(-P(2.1, .28, -1.3))); setmat(c, X['wood']); col(c, woodc('#7a5a3a', '#c09a68', 4)); O.append(smooth_(c, 30))
    o = attach(O, root); shadeAO([o], .65, 1.2, 14, ('cloth',)); return root
def drift(X):
    root = node('drift'); O = [TB([(-1.5, .12, 0), (-.7, .24, .1), (.2, .2, -.05), (1.1, .3, .1), (1.7, .55, .0)], [.13, .2, .19, .14, .05], 9), TB([(.3, .25, 0), (.6, .6, .3), (.7, .95, .35)], [.1, .07, .015], 6), TB([(-.6, .3, .1), (-.9, .65, -.1), (-1.2, .8, -.1)], [.08, .06, .012], 6)]; o = join('dw', O); setmat(o, X['wood']); o = o if LOW else mod(o, 'SUBSURF', levels=1); rough(o, .04, 3); col(o, woodc('#93826c', '#dccdb2', 3)); attach(smooth_(o), root); shadeAO([o], .5, .6, 12); return root
def shrine(X):
    root = node('shrine'); O = []; random.seed(5)
    for r_, h, y, n in ((2.55, .5, .0, 10), (1.95, .42, .42, 10), (1.35, .4, .8, 8)):   # stepped ring of fitted slabs
        for k in range(n):
            a0, a1 = 2 * math.pi * (k + .03) / n, 2 * math.pi * (k + .97) / n; q = r_ * (.97 + random.random() * .05); yy = y + (random.random() - .5) * .05; V = []
            for yv in (yy - (1.3 if r_ > 2.5 else .3), yy + h):
                for a, rr in ((a0, q), ((a0 + a1) / 2, q * 1.02), (a1, q), (a1, .3), (a0, .3)): V.append(P(math.cos(a) * rr, yv, math.sin(a) * rr))
            o = mesh('sl', V, [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5)], X['stone']); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.035, segments=1, affect='EDGES'); bm.to_mesh(o.data); bm.free(); O.append(smooth_(o, 25))
    for s in (0, 1, 2):          # three tusks of stone cradle the Spark
        a = s * 2 * math.pi / 3 + .5; ca, sa = math.cos(a), math.sin(a); t = TB([(ca * r_, y, sa * r_) for r_, y in ((1.0, .9), (1.22, 1.6), (1.28, 2.5), (1.12, 3.4), (.72, 4.25), (.42, 4.7))], [.36, .32, .27, .21, .12, .02], 7); O.append(smooth_(setmat(t, X['stone']), 35))
    for k in range(4):
        a = k * math.pi / 2 + .15; h = 1.5 + (k % 2) * .75; ca, sa = math.cos(a) * 2.75, math.sin(a) * 2.75; o = box('st', (.62, .34, h + 1), (0, 0, 0), None, .05)
        for v in o.data.vertices:
            if v.co.z > 0: v.co.x *= .72; v.co.z += v.co.x * .35
        lean = (random.random() - .5) * .2; o.data.transform(Matrix.Translation(P(ca, h / 2 - .7, sa)) @ Matrix.Rotation(-a + math.pi / 2, 4, 'Z') .inverted() @ Matrix.Rotation(lean, 4, 'Y')); chip(o, .035); O.append(setmat(o, X['stone']))
    st = join('st', O); col(st, stonec); R_ = []
    for k in range(3):           # glowing channels in the steps + tusks
        a = k * 2 * math.pi / 3 + .5; ca, sa = math.cos(a), math.sin(a); pts = [(ca * r_, y, sa * r_) for r_, y in ((1.58, 1.5), (1.62, 2.4), (1.38, 3.35), (.9, 4.2))]; R_.append(TB([(p[0] * .985, p[1], p[2] * .985) for p in pts], [.035, .05, .045, .02], 5))
    ring = [(math.cos(a) * .85, 1.215, math.sin(a) * .85) for a in [2 * math.pi * k / 24 for k in range(25)]]; R_.append(TB(ring, [.045] * 25, 5)); ring = [(math.cos(a) * 1.68, .85, math.sin(a) * 1.68) for a in [2 * math.pi * k / 30 for k in range(31)]]; R_.append(TB(ring, [.035] * 31, 5)); rn = join('rn', R_); setmat(rn, X['rune'])
    bow = lathe('bw', [(.32, 1.15), (.4, 1.3), (.3, 1.5), (.24, 1.8), (.34, 2.1), (.62, 2.35), (.66, 2.45), (.5, 2.42), (.001, 2.3)], X['stone'], 12); col(bow, stonec); smooth_(bow, 40)
    m = attach([st, bow], root); shadeAO([m], .65, .9, 16); attach(rn, node('shrine__rune', (0, 0, 0), root))
    c = node('shrine__crystal', (0, 3.2, 0), root); Q = []
    for x, z, s, t in ((0, 0, 1, 0), (.24, .08, .6, .35), (-.2, .14, .55, -.35), (.02, -.24, .5, .2)):
        q = lathe('q', [(.001, -.55 * s), (.2 * s, -.25 * s), (.24 * s, .25 * s), (.001, .75 * s)], X['crystal'], 6); q.data.transform(Matrix.Translation(P(x, 3.2 + (0 if s == 1 else -.1), z)) @ Matrix.Rotation(t, 4, 'Y')); Q.append(q)
    q = join('q', Q); active(q); bpy.ops.object.shade_flat(); attach(q, c); return root
def heart(X):
    root = node('heart'); random.seed(11); O = []
    for i in range(5):           # trunk of braided strands with a hollow
        a0 = i * 2 * math.pi / 5; pts = []; rr = []
        for k in range(9): t = k / 8; a = a0 + t * 2.0; q = 1.15 * (1 - t) ** 1.4 + .42 + .25 * ss(.7, 1, t); pts.append((math.cos(a) * q, -.4 + t * 7.4, math.sin(a) * q)); rr.append(.72 - .3 * t)
        O.append(TB(pts, rr, 10))
    O.append(TB([(0, -.3, 0), (0, 3, 0), (0, 7, 0)], [1.3, .75, .6], 12))
    for i in range(9):
        a = i * 2 * math.pi / 9 + .2; l = 2.8 + random.random() * 1.6; b_ = random.random() * .6 - .3; O.append(TB([(math.cos(a) * .9, 1.0, math.sin(a) * .9), (math.cos(a + b_ * .3) * 1.8, .45, math.sin(a + b_ * .3) * 1.8), (math.cos(a + b_ * .7) * l * .8, .22, math.sin(a + b_ * .7) * l * .8), (math.cos(a + b_) * l, -.35, math.sin(a + b_) * l)], [.55, .36, .22, .06], 8))
    ends = []
    for i in range(8):
        a = i * 2 * math.pi / 8 + .3; q = 3.4 + (i % 3) * .8; y = 9.3 + (i % 2) * 1.5; ends.append((math.cos(a) * q, y, math.sin(a) * q)); O.append(TB([(0, 6.0 + (i % 3) * .3, 0), (math.cos(a) * q * .4, 7.7, math.sin(a) * q * .4), (math.cos(a + .15) * q * .75, 8.7 + (i % 2) * .6, math.sin(a + .15) * q * .75), ends[-1]], [.5, .34, .22, .08], 8))
    tk = fuse('tk', O, .17 if LOW else .12, 4, .16 if LOW else .28); rough(tk, .09, 1.6, 3); setmat(tk, X['wood']); col(tk, lambda x, y, z, nx, ny, n_: mix(mix(mix('#4c3b3a', '#9c8272', nz(x * 2, y * .6, z * 2, 2.4)), '#c9b49c', ss(.68, .8, nz(x * 3, y, z * 3, 2)) * .5), '#6f9a48', ss(.45, .8, ny + nz(x, y, z, 2) * .4 - .2) * ss(3.5, .5, y)))
    m = attach(tk, root); hl = B(.62, 0, 2.55, 1.32, .72, 1.25, .5, 3); smooth_(setmat(hl, X['glow'])); attach(hl, node('heart__hollow', (0, 2.55, 1.32), root)); shadeAO([m], .6, 1.6, 14)
    from build_nature import canopy
    bl = [(0, 12.2, 0, 2.4)] + [(x, y + .5, z, 1.55 + (i % 3) * .25) for i, (x, y, z) in enumerate(ends)]
    sm = [(x, y, z, r * .68) for x, y, z, r in bl]
    d = attach(canopy(sm, D(900), .55, .32, '#4a4458', '#7d7590', '#b8afc4', X['dormant'], X['dormant'], 21), node('heart__dormant', (0, 9, 0), root))
    b1 = attach(canopy([(x, y, z, r * 1.3) for x, y, z, r in bl], D(2600), .5, .36, '#c2417f', '#ff94c8', '#fff0c8', X['bloom'], X['bloom'], 22), node('heart__bloom', (0, 9, 0), root))
    return root
def fire(X):
    root = node('fire'); O = []; random.seed(2)
    for i in range(10): a = i * 2 * math.pi / 10; o = B(.17 + random.random() * .04, math.cos(a) * .68, .07, math.sin(a) * .68, 1, .75, 1, 2); rough(o, .05, 5, i); O.append(smooth_(setmat(col(o, stonec), X['stone']), 35))
    for i in range(6): a = i * 2 * math.pi / 6 + .2; o = TB([(math.cos(a) * .55, .05, math.sin(a) * .55), (math.cos(a) * .22, .36, math.sin(a) * .22), (-math.cos(a) * .05, .62, -math.sin(a) * .05)], [.075, .07, .055], 7); O.append(smooth_(setmat(col(o, lambda x, y, z, *n: mix(mix('#1c1310', '#ff7a2a', ss(.55, .75, nz(x, y, z, 11)) * .8), mix('#5b3a22', '#96683f', nz(x, y, z, 7)), ss(.12, .42, math.hypot(x, z)))), X['wood']), 50))
    z = 1.35; O.append(smooth_(setmat(col(TB([(-.75, .2, z), (0, .22, z + .06), (.75, .2, z)], [.2, .22, .2], 10), lambda x, y, z_, *n: mix('#5b3f2a', '#8f6a47', nz(x, y * 3, z_ * 3, 4))), X['wood']), 40))
    for s in (-1, 1): e = TB([(s * .74, .2, z), (s * .765, .2, z)], [.175, .17], 10); O.append(smooth_(setmat(col(e, lambda *a: '#e2bf86'), X['wood']), 40))
    m = attach(O, root); shadeAO([m], .5, .4, 12); return root
V = dict(ship=dict(dist=11, height=4, target=(0, 0, 1.3), angle=55), drift=dict(dist=5, height=1.5, target=(0, 0, .4)), shrine=dict(dist=11, height=2.5, target=(0, 0, 2.0)), heart=dict(dist=34, height=2, target=(0, 0, 7)), fire=dict(dist=4, height=1.8, target=(0, 0, .3)))
if __name__ == '__main__':
    for n in ('ship', 'drift', 'shrine', 'heart', 'fire'):
        if os.environ.get('ONLY') and n not in os.environ['ONLY'].split(','): continue
        reset(); globals()[n](mats()); bpy.context.view_layer.update()
        if n == 'heart' and PREV and not LOW:
            bl = [o for o in bpy.data.objects if 'bloom' in o.name and o.type == 'MESH'][0]; bl.hide_render = True; preview(f'{PREV}/heart_dormant.png', **V[n]); bl.hide_render = False
        out('land_' + n, **V[n])
