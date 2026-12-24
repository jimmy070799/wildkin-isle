import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wk import *
def D(n): return int(n * (.3 if LOW else 1))
def canopy(blobs, n, L, W, dark, mid, light, m, core, seed=1, comb=None, pred=None):
    "Soft leafy mass: dark core volume plus leaf cards that share its smooth normals."
    c = fuse('c', [B(r, x, y, z, 1, .82, 1, 3) for x, y, z, r in blobs], .3 if LOW else .2, 5, .12 if LOW else .2); rough(c, .16, 1.1, seed); setmat(c, core)
    lo = min(v.co.z for v in c.data.vertices); hi = max(v.co.z for v in c.data.vertices); rr = max(math.hypot(v.co.x, v.co.y) for v in c.data.vertices)
    def shade(x, y, z, nx, ny, n_, r=.5): t = ss(lo, hi, y) * .5 + ss(-.5, .9, ny) * .4 + (r - .5) * .35 + (nz(x, y, z, .9) - .5) * .5; return mix(mix(dark, mid, ss(0, .5, t)), light, ss(.5, 1.05, t))
    col(c, lambda x, y, z, nx, ny, n_: [k * .66 for k in shade(x, y, z, nx, ny, n_)])
    lv = leaves(c, n, L, W, shade, m, pred, .45, seed, comb, .12); return [c, lv]
def trunkc(a, b, h): return lambda x, y, z, nx, ny, n_: mix(mix(a, b, nz(x * 3, y * .7, z * 3, 3) * .8 + ss(0, h, y) * .25), '#5f8f3a', ss(.35, 0, y) * ss(.45, .7, nz(x, y, z, 4)) * .7)
def broad(seed):
    r = random.Random(seed); X = mat('foliage', vcol=True, rough=.85, double=True); K = mat('bark', vcol=True, rough=.95); lean = (r.random() - .5) * .5
    pts = [(0, -.35, 0), (0, .25, 0), (lean * .3, 1.2, .05), (lean * .7, 2.2, -.04), (lean, 3.3, 0)]; parts = [TB(pts, [.42, .3, .2, .17, .12], 9)]
    for i in range(3 if LOW else 5): a = i * 1.256 + seed; parts.append(TB([(math.cos(a) * .12, .42, math.sin(a) * .12), (math.cos(a) * .4, .08, math.sin(a) * .4), (math.cos(a) * .72, -.2, math.sin(a) * .72)], [.13, .1, .03], 6))
    bl = [(lean, 4.3, 0, 1.25)]
    for i in range(5):
        a = i * 1.256 + seed * 2.1; d = 1.05 + r.random() * .35; y = 3.2 + r.random() * .9; bl.append((lean + math.cos(a) * d, y, math.sin(a) * d, .85 + r.random() * .3)); parts.append(TB([(lean * .6, 2.0 + i * .12, 0), (lean + math.cos(a) * d * .5, 2.7 + i * .08, math.sin(a) * d * .5), (lean + math.cos(a) * d * .9, y, math.sin(a) * d * .9)], [.09, .07, .04], 5))
    tk = join('tk', parts); setmat(tk, K); col(tk, trunkc('#4a3222', '#8a6544', 3)); smooth_(tk)
    pal = [('#1f5520', '#4f9630', '#b5e05a'), ('#2a5a1c', '#6aa52f', '#d3e85e'), ('#17502c', '#3f8f45', '#9bdc6a')][seed % 3]
    o = join(f'broad{seed}', [tk] + canopy(bl, D(620), .42, .27, *pal, X, X, seed)); shadeAO([o], .55, 1.4, 12, ('foliage',)); return o
def pine(seed):
    r = random.Random(seed); X = mat('foliage', vcol=True, rough=.85, double=True); K = mat('bark', vcol=True, rough=.95); tk = TB([(0, -.35, 0), (0, .2, 0), (0, 2.5, 0), (0, 5.6, 0)], [.36, .24, .14, .03], 8); setmat(tk, K); col(tk, trunkc('#3d2a1e', '#7a5a40', 3)); smooth_(tk); O = [tk]
    tiers = 5 if LOW else 7
    for t in range(tiers):
        k = t / (tiers - 1); R_ = 1.75 * (1 - k) ** .85 + .28; y = 1.15 + k * 4.0; n = 9 if LOW else 14; V, F, N, C = [], [], [], []
        for i in range(n):
            a = 2 * math.pi * (i + r.random() * .3 + t * .5) / n; q = R_ * (.85 + r.random() * .3); w = q * math.tan(math.pi / n) * 1.5; ca, sa = math.cos(a), math.sin(a); dn = .42 * q; b_ = len(V)
            V += [P(0, y + .62 + .2 * (1 - k), 0), P(ca * q * .55 - sa * w * .75, y + .1 - dn * .1, sa * q * .55 + ca * w * .75), P(ca * q, y - dn * .75, sa * q), P(ca * q * .55 + sa * w * .75, y + .1 - dn * .1, sa * q * .55 - ca * w * .75), P(ca * q * .6, y + .28 - dn * .1, sa * q * .6)]
            F += [(b_, b_ + 1, b_ + 4), (b_ + 1, b_ + 2, b_ + 4), (b_ + 2, b_ + 3, b_ + 4), (b_ + 3, b_, b_ + 4)]; c1, c2 = mix('#123a2a', '#1d5a38', k), mix('#3f8a4c', '#8fc466', r.random() * .5 + k * .4); C += [mix(c1, c2, .15), mix(c1, c2, .5), c2, mix(c1, c2, .5), mix(c1, c2, .7)]; N += [P(ca * .5, .85, sa * .5), P(ca * .8, .5, sa * .8), P(ca, .15, sa), P(ca * .8, .5, sa * .8), P(ca * .6, .8, sa * .6)]
        o = mesh('t', V, F, X); at = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        for i, c in enumerate(C): at.data[i].color = (*c, 1)
        o.data.color_attributes.active_color = at
        for p in o.data.polygons: p.use_smooth = True
        o.data.normals_split_custom_set_from_vertices([v.normalized() for v in N]); O.append(o)
    return join(f'pine{seed}', O)
def palm():
    r = random.Random(4); X = mat('foliage', vcol=True, rough=.7, double=True); K = mat('bark', vcol=True, rough=.95); n = 7 if LOW else 14; pts = [(ss(0, 1, i / n) * 1.1, -.3 + 4.8 * i / n, .15 * math.sin(i)) if 0 else (1.1 * (i / n) ** 1.8, -.3 + 4.8 * i / n, 0) for i in range(n + 1)]
    tk = TB(pts, [(.24 - .1 * i / n) * (1.12 if i % 2 else .92) for i in range(n + 1)], 9); setmat(tk, K); col(tk, lambda x, y, z, *q: mix('#7a5c3e', '#c4a47a', .5 + .5 * math.sin(y * 9) * .7)); smooth_(tk, 50); O = [tk]; top = pts[-1]
    for i in range(3): a = i * 2.1; b_ = B(.15, top[0] + math.cos(a) * .17, top[1] - .1, math.sin(a) * .17, sub=2, m=K); flat(b_, '#6b4426'); O.append(smooth_(b_))
    for i in range(9 if LOW else 12):
        a = i * 2 * math.pi / (9 if LOW else 12) + r.random() * .25; up = .5 + (i % 3) * .38; L_ = 2.0 + r.random() * .4; seg = 5 if LOW else 9; V, F = [], []
        for k in range(seg + 1):
            u = k / seg; d = L_ * (u - .12 * u * u); y = top[1] + .1 + up * u * 1.4 - (1.15 + up * .75) * u * u * 1.35; w = .44 * math.sin(math.pi * min(1, u * .88 + .1)) ** .7 * (1 if LOW else (1 if k % 2 else .62)); ca, sa = math.cos(a), math.sin(a)
            for sd, dy in ((-1, -w * .5), (0, 0), (1, -w * .5)): V.append(P(top[0] + ca * d - sa * w * sd, y + dy, sa * d + ca * w * sd))
        for k in range(seg): q = k * 3; F += [(q, q + 1, q + 4, q + 3), (q + 1, q + 2, q + 5, q + 4)]
        o = mesh('f', V, F, X); col(o, lambda x, y, z, *q: mix(mix('#2c7a35', '#7cc24a', ss(top[1] - .9, top[1] + .7, y)), '#e0e070', ss(1.5, 2.3, math.hypot(x - top[0], z)) * .5)); O.append(smooth_(o))
    o = join('palm', O); shadeAO([o], .5, 1, 10, ('foliage',)); return o
def bush():
    X = mat('foliage', vcol=True, rough=.85, double=True); bl = [(0, .42, 0, .55), (.45, .34, .18, .42), (-.42, .34, -.15, .42), (.05, .32, -.42, .4), (-.1, .32, .42, .38)]
    return join('bush', canopy(bl, D(260), .24, .17, '#1c5a26', '#45983a', '#a4dc5c', X, X, 5))
def rock(i):
    r = random.Random(i * 7 + 2); K = mat('rock', vcol=True, rough=.95); parts = []
    for j in range(1 if i == 2 else 3):
        o = B(1 if j == 0 else .5 + r.random() * .15, 0 if j == 0 else math.cos(j * 2.4 + i) * .8, .25 if j == 0 else .05, 0 if j == 0 else math.sin(j * 2.4 + i) * .8, 1, .85 if i != 2 else 1.25, 1, 3)
        for k in range(9):      # chop planes for crisp facets
            n = Vector((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0, .8)))).normalized(); c = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices); R_ = max((v.co - c).length for v in o.data.vertices) * (.62 + r.random() * .2)
            for v in o.data.vertices:
                h = (v.co - c).dot(n) - R_
                if h > 0: v.co -= n * h * .94
        parts.append(o)
    o = join(f'rock{i}', parts); rough(o, .035, 2.2, i); mod(o, 'DECIMATE', ratio=.16 if LOW else .42); setmat(o, K); smooth_(o, 28)
    col(o, lambda x, y, z, nx, ny, n_: mix(mix(mix('#6b6660', '#b0a899', nz(x, y * 2, z, 2.2) * .9 + ny * .15), '#d8d0bd', ss(.72, .85, nz(x, y, z, 5)) * .5), mix('#4f8a30', '#9ccc50', nz(x, y, z, 6)), ss(.45, .8, ny + (nz(x, y, z, 3) - .5) * .7) * .9)); shadeAO([o], .5, .8, 14); return o
def flower(i):
    X = mat('foliage', vcol=True, rough=.7, double=True); O = []; st = TB([(0, 0, 0), (.015, .16, 0), (0, .3, 0)], [.012, .01, .008], 4); flat(st, '#3f7d2c'); O.append(setmat(st, X)); n = 5 if i == 0 else 8
    for k in range(n):
        a = k * 2 * math.pi / n; l = shape([(.012, 0), (.045 if i == 0 else .028, .05), (.04 if i == 0 else .022, .09), (.004, .115)], -2.2 if i else 1.6, X); xf(l, (0, .3, 0), (0, a, 0)); col(l, lambda x, y, z, *q: mix('#c8c8c8', '#ffffff', ss(.02, .08, math.hypot(x, z)))); O.append(l)
    c = B(.026, 0, .31, 0, 1, .7, 1, 2); flat(c, '#ffd23f' if i else '#fff0b0'); O.append(smooth_(setmat(c, X)))
    for s in (-1, 1): l = shape([(.004, 0), (.022, .06), (.003, .15)], 2, X); xf(l, (0, .03, 0), (0, s * 1.3, 0)); flat(l, '#4f9635'); O.append(l)
    return join(f'flower{i}', O)
def fern():
    X = mat('foliage', vcol=True, rough=.8, double=True); O = []
    for i in range(6 if LOW else 9): l = shape([(.01, 0), (.09, .15), (.11, .32), (.07, .5), (.004, .68)], -1.0, X); l.data.transform(Matrix.Rotation(-.95 - (i % 3) * .12, 4, 'X')); xf(l, (0, .02, 0), (0, i * .7 + (i % 2) * .2, 0), .8 + (i % 3) * .15); col(l, lambda x, y, z, *q: mix('#22642c', '#8ccc52', ss(.05, .5, y))); O.append(l)
    return join('fern', O)
if __name__ == '__main__':
    reset(3); allo = [broad(0), broad(1), broad(2), pine(0), pine(1), palm(), bush(), rock(0), rock(1), rock(2), flower(0), flower(1), fern()]
    for o in allo: print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
    out('nature')
    if PREV:
        x = -11
        for o in allo: w = 3.6 if o.name[:2] in ('br', 'pi', 'pa') else 2.4 if o.name[0] in 'br' else 1.4; x += w / 2; o.location = P(x, 0, 0); x += w / 2
        bpy.context.view_layer.update(); preview(f'{PREV}/nature{"_low" if LOW else ""}.png', dist=33, height=7, target=(2.5, 0, 1.5), angle=0, size=1700)
