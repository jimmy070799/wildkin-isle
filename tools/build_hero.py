import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wk import *
from build_kin_eyes import eyes
reset(); C = dict(cloth=mat('cloth', vcol=True, rough=.85), leaf=mat('leaf', vcol=True, rough=.9, double=True), eye=mat('eye', vcol=True, rough=.08), hi=mat('hi', '#ffffff', emit='#ffffff'), metal=mat('metal', vcol=True, rough=.35, metal=.6))
def fused(objs, vox, ratio, sm=5): return setmat(fuse('s', objs, vox * (1.3 if LOW else 1), sm, ratio * (.55 if LOW else 1)), C['cloth'])
def part(o, c, m='cloth'):
    (flat(o, c) if isinstance(c, str) else col(o, c)); smooth_(setmat(o, C[m])); return o
SK, JK, PT, BT = '#f3bf90', '#e2572c', '#40546e', '#5b3a26'
root = node('hero'); body = node('hero__body', (0, 0, 0), root); P_ = []
jk = fused([TB([(0, .74, 0), (0, .84, 0), (0, 1.0, 0), (0, 1.18, 0), (0, 1.34, 0), (0, 1.42, 0)], [.235, .215, .185, .205, .185, .09], 16, None, .8), B(.1, -.2, 1.32, 0), B(.1, .2, 1.32, 0)], .022, .4)
def jc(x, y, z, nx, ny, n_):
    k = mix('#c4431f', '#f2703c', ss(.8, 1.35, y) * .7 + nz(x, y, z, 9) * .25); k = mix(k, '#ffd9a0', ss(.022, .012, abs(x)) * ss(.05, .1, z) * .9); return mix(k, '#8d2f17', ss(.8, .775, y))
P_.append(col(jk, jc)); P_.append(part(TB([(0, .935, 0), (0, .985, 0)], [.2, .2], 18, None, .82), BT)); P_.append(part(box('bk', (.075, .03, .06), P(0, .96, .165), None, .008), '#e8c25a', 'metal'))
for s in (-1, 1): P_.append(part(box('pk', (.09, .03, .08), P(s * .1, .855, .175), None, .012), '#a83a1a')); P_.append(part(TB([(s * .13, 1.37, .06), (s * .135, 1.25, .165), (s * .14, 1.05, .165), (s * .15, .98, .05)], [.022] * 4, 6, None, .5), '#6b4630'))
P_.append(part(TB([(0, .72, 0), (0, .8, 0)], [.17, .2], 14, None, .8), PT))
# scarf with a flying tail
sc = fused([TB([(math.cos(a) * .125, 1.42 + math.sin(a * 2) * .012, math.sin(a) * .115) for a in [k * math.pi / 6 for k in range(13)]], [.052] * 13, 8), B(.05, .07, 1.4, .13)], .018, .5, 3); P_.append(col(sc, lambda x, y, z, *n: mix('#f0a92a', '#ffdf73', nz(x, y * 3, z, 9))))
nb = len(P_)   # head parts from here on are enlarged a little
# head
hd = fused([B(.2, 0, 1.68, 0, 1.0, 1.02, .97), B(.13, 0, 1.585, .055, 1.1, .7, .95), B(.05, -.2, 1.66, 0, .5, 1, .8, 2), B(.05, .2, 1.66, 0, .5, 1, .8, 2), TB([(0, 1.4, 0), (0, 1.55, 0)], [.07, .075], 10)], .018, .45)
P_.append(col(hd, lambda x, y, z, *n: mix(SK, '#ff8a70', ss(.055, .015, math.hypot(abs(x) - .115, y - 1.615)) * ss(.1, .15, z) * .55)))
P_.append(part(B(.022, 0, 1.645, .2, 1, .9, .9, 2), '#efac7e')); P_.append(part(TB([(-.045, 1.592, .176), (0, 1.578, .186), (.045, 1.592, .176)], [.004, .008, .004], 6), '#8a3b2c'))
P_ += eyes(C, 1.675, .165, .082, .036, '#5a9a4a', .3, 0, 1.3)
for s in (-1, 1): P_.append(part(TB([(s * .045, 1.737, .185), (s * .085, 1.75, .178), (s * .125, 1.737, .155)], [.004, .01, .004], 6), '#5a3520'))
# hair: tufts under the hat
r = random.Random(3)
for k in range(11 if LOW else 17):
    a = math.pi * (.0 + k / (10 if LOW else 16)) + math.pi; x, z = math.cos(a) * .18, math.sin(a) * .17; q = TB([(x * .9, 1.8, z * .9), (x * 1.18, 1.72, z * 1.18), (x * 1.22, 1.6 - r.random() * .05, z * 1.24)], [.05, .05, .004], 6); P_.append(part(q, lambda x_, y, z_, *n: mix('#5a3520', '#9a6138', ss(1.58, 1.8, y))))
for k, (x, d) in enumerate(((-.13, .0), (-.06, .02), (.03, .03), (.12, 0))): P_.append(part(TB([(x * .8, 1.83, .13), (x, 1.79, .195), (x * 1.15 + .02, 1.735 + d * .4, .2 - abs(x) * .3)], [.045, .036, .004], 6), lambda x_, y, z_, *n: mix('#6a3f26', '#a86a3e', ss(1.72, 1.82, y))))
# straw hat, tipped back slightly
hat = lathe('h', [(.355, -.012), (.37, 0), (.3, .022), (.2, .03), (.19, .06), (.18, .14), (.13, .185), (.05, .2), (.001, .2)], C['cloth'], 28 if not LOW else 14)
hat.data.transform(Matrix.Translation(P(0, 1.815, -.015)) @ Matrix.Rotation(-.12, 4, 'X')); P_.append(part(hat, lambda x, y, z, *n: mix('#c99a4e', '#f2d58c', .5 + .5 * math.sin(math.hypot(x, z) * 120) * .5 + (nz(x, y, z, 30) - .5) * .6)))
bd = lathe('b', [(.2, .032), (.204, .05), (.196, .078), (.18, .08)], C['cloth'], 24); bd.data.transform(Matrix.Translation(P(0, 1.815, -.015)) @ Matrix.Rotation(-.12, 4, 'X')); P_.append(part(bd, '#b8402a'))
lf = shape([(.004, 0), (.03, .05), (.035, .1), (.02, .16), (.002, .2)], .8, C['leaf']); col(lf, lambda *a: '#7cc456'); xf(lf, (.19, 1.87, 0), (.9, 1.2, 0)); P_.append(lf)
for o in P_[nb:]:
    o.data.transform(Matrix.Translation(P(0, 1.5, 0)) @ Matrix.Scale(1.2, 4) @ Matrix.Translation(P(0, -1.5, 0)))
# backpack, bedroll, little lantern
bp = fused([box('bp', (.36, .2, .4), P(0, 1.14, -.27)), box('bp2', (.24, .1, .2), P(0, 1.05, -.38))], .02, .3, 7); P_.append(col(bp, lambda x, y, z, *n: mix(mix('#3f6b34', '#6f9f4a', ss(.95, 1.35, y)), '#2c4a26', ss(.02, .008, abs(y - 1.24)))))
P_.append(part(TB([(-.22, 1.42, -.27), (.22, 1.42, -.27)], [.085, .085], 14), lambda x, y, z, *n: mix('#b0603a', '#e8a070', ss(.03, .02, abs(abs(x) - .13)))))
for s in (-1, 1): P_.append(part(TB([(s * .1, 1.2, -.385), (s * .1, 1.34, -.375), (s * .1, 1.45, -.36)], [.012] * 3, 5), '#6b4630')); P_.append(part(box('bu', (.035, .015, .03), P(s * .1, 1.19, -.392)), '#e8c25a', 'metal'))
B_ = attach(P_, body); allm = [B_]
tail = node('hero__scarf', (.08, 1.4, -.1), body); st = mesh('st', [P(.03 + (k % 2) * .11, 1.4 - (k // 2) * .1, -.12 - (k // 2) * .035) for k in range(10)], [(i, i + 1, i + 3, i + 2) for i in range(0, 8, 2)], C['leaf']); col(st, lambda x, y, z, *n: mix('#ffd35a', '#e88a2a', ss(1.1, 1.0, y))); attach(smooth_(st), tail)
for s, t in ((-1, 'L'), (1, 'R')):
    l = node('hero__leg' + t, (s * .12, .78, 0), body); q = part(TB([(s * .115, .82, 0), (s * .12, .6, .005), (s * .12, .39, 0)], [.115, .1, .08], 12), PT); allm.append(attach(q, l)); k = node('hero__knee' + t, (s * .12, .42, 0), l)
    sh = part(TB([(s * .12, .45, 0), (s * .12, .3, -.005), (s * .12, .22, 0)], [.08, .078, .07], 12), PT); bt = fused([TB([(s * .12, .27, -.005), (s * .12, .12, 0), (s * .12, .06, 0)], [.088, .075, .08], 12), B(.085, s * .12, .055, .06, .95, .75, 1.6)], .018, .4, 3); col(bt, lambda x, y, z, *n: mix(mix('#2d1d14', BT, ss(.02, .035, y)), '#c79a6a', ss(.225, .235, y))); allm.append(attach([sh, bt], k))
    a = node('hero__arm' + t, (s * .27, 1.35, 0), body); q = part(TB([(s * .2, 1.405, 0), (s * .235, 1.38, 0), (s * .27, 1.3, 0), (s * .29, 1.22, 0), (s * .3, 1.12, 0)], [.03, .078, .086, .078, .066], 12), lambda x, y, z, *n: mix('#d24f27', '#f2703c', nz(x, y, z, 9))); allm.append(attach(q, a)); e = node('hero__elbow' + t, (s * .3, 1.13, 0), a)
    fa = part(TB([(s * .3, 1.16, 0), (s * .305, 1.05, .005), (s * .31, .97, .01)], [.066, .066, .074], 12), lambda x, y, z, *n: mix('#ffd9a0', '#ea6231', ss(.985, 1.0, y))); hn = fused([B(.06, s * .31, .905, .012, .8, 1.1, 1), B(.024, s * .285, .915, .065, 1, 1.5, 1, 2)], .014, .5, 2); flat(hn, SK); allm.append(attach([fa, hn], e))
ax = node('hero__axe', (.31, .9, .02), bpy.data.objects['hero__elbowR'])
hl = part(TB([(.31, .9, -.14), (.31, .9, .12), (.31, .91, .4)], [.016, .018, .02], 7), lambda x, y, z, *n: mix('#6b4630', '#b98650', nz(x, y, z, 12))); hd = mesh('hd', [P(.31 + dx, .91 + y, .35 + z) for y, z, dx in ((.07, -.035, .02), (.07, .035, .02), (-.05, -.04, .022), (-.05, .04, .022), (-.17, -.09, 0), (-.17, .1, 0), (.07, -.035, -.02), (.07, .035, -.02), (-.05, -.04, -.022), (-.05, .04, -.022))], [(0, 1, 3, 2), (2, 3, 5, 4), (7, 6, 8, 9), (9, 8, 4, 5), (0, 6, 7, 1), (0, 2, 8, 6), (2, 4, 8), (1, 7, 9, 3), (3, 9, 5)]); col(hd, lambda x, y, z, *n: mix('#eaf2f5', '#7e8a92', ss(.74, .83, y))); setmat(hd, C['metal']); attach([hl, hd], ax)
shadeAO(allm, .5, .3, 16); out('hero', dist=3.6, height=.6, target=(0, 0, .98), angle=28)
if PREV and not LOW: preview(f'{PREV}/hero_back.png', dist=3.6, height=.9, target=(0, 0, .98), angle=205)
