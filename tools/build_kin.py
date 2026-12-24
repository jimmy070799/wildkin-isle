import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wk import *
from build_kin_eyes import eyes
def mats():
    return dict(fur=mat('fur', vcol=True, rough=.9), leaf=mat('leaf', vcol=True, rough=.8, double=True), wet=mat('wet', vcol=True, rough=.15),
      eye=mat('eye', vcol=True, rough=.08), hi=mat('hi', '#ffffff', emit='#ffffff'), crystal=mat('crystal', '#a8f6ff', rough=.15, emit='#38d6ff'), flame=mat('flame', '#ffd27a', emit='#ff8a20'),
      wing=mat('wing', vcol=True, double=True, emit='#806030'), bubble=mat('bubble', '#d8f6ff', rough=.05))
def D(n): return n * (.45 if LOW else 1)
def fused(objs, vox, ratio, sm=6): return fuse('skin', objs, vox * (1.35 if LOW else 1), sm, ratio * (.55 if LOW else 1))
def blush(o, *a): return o

def moss(X):
    g = node('moss'); b = node('moss__b', (0, 0, 0), g)
    body = fused([B(.4, 0, .36, 0, 1.06, .86, .98), B(.25, 0, .3, .2, 1.2, .8, .9), B(.13, -.2, .08, .16, 1, .75, 1.35), B(.13, .2, .08, .16, 1, .75, 1.35), B(.12, -.2, .08, -.18, 1, .7, 1.1), B(.12, .2, .08, -.18, 1, .7, 1.1), B(.09, 0, .33, .41, 1.5, .85, .8), TB([(0, .4, -.34), (0, .5, -.47)], [.1, .05])], .026, .33)
    setmat(body, X['fur'])
    def c(x, y, z, nx, ny, n_):
        face = ss(.36, .2, math.hypot(x * .95, (y - .36) * 1.15)) * ss(.12, .26, z)
        g_ = mix('#3f8a35', '#8fd45c', ss(-.6, .9, ny) * .8 + nz(x, y, z, 6) * .3); k = mix(g_, '#f5efbf', face)
        k = mix(k, '#ff9f8f', ss(.075, .03, math.hypot(abs(x) - .235, y - .285)) * ss(.2, .28, z) * .9)
        k = mix(k, '#7a5b3c', ss(.09, .03, y) * .8); return mix(k, '#4a3a2c', ss(.018, .008, abs(math.hypot(x, y - .335) - .055)) * ss(.33, .325, y) * ss(.38, .4, z))
    col(body, c)
    nose = B(.03, 0, .365, .475, 1.35, .85, .8, 2); flat(nose, '#5a3b30'); smooth_(setmat(nose, X['eye']))
    fz = leaves(body, int(D(520)), .13, .075, lambda x, y, z, a, b_, c_, r: mix('#4c9a38', '#b4ec6c', r * .6 + ss(.3, .8, y) * .5), X['leaf'], lambda x, y, z, nx, ny, n_: y > .2 and not (z > .15 and math.hypot(x * .95, (y - .36) * 1.1) < .3), .55, 3, (0, -.6, -.5))
    parts = [body, nose, fz] + eyes(X, .43, .335, .155, .078, '#3f9a5c')
    for i, (x, z, s) in enumerate(((-.12, -.1, 1.), (-.02, -.22, .7), (-.2, -.2, .55))):     # little mushrooms
        st = TB([(x, .64, z), (x + .01, .74 + .05 * s, z)], [.022 * s, .018 * s], 7); flat(st, '#fff3dc'); cap = B(.075 * s, x + .01, .745 + .055 * s, z, 1, .72, 1, 3)
        col(cap, lambda px, py, pz, *n: '#fff6e6' if nz(px, py, pz, 32) > .68 else mix('#c93a3a', '#ff7a5c', ss(.7, .86, py))); parts += [smooth_(setmat(st, X['fur'])), smooth_(setmat(cap, X['fur']))]
    for k in range(5):                                                                          # flower
        a = k * 2 * math.pi / 5; p = B(.05, .14 + math.cos(a) * .055, .755, .06 + math.sin(a) * .055, 1, .35, 1, 2); flat(p, '#ff9fd0'); parts.append(smooth_(setmat(p, X['fur'])))
    p = B(.032, .14, .775, .06, 1, .8, 1, 2); flat(p, '#ffe066'); parts.append(smooth_(setmat(p, X['fur'])))
    for s in (-1, 1):
        e = node('moss__ear' + ('L' if s < 0 else 'R'), (s * .22, .62, 0), b)
        l = shape([(.01, 0), (.07, .08), (.1, .18), (.085, .28), (.04, .37), (.002, .42)], -.9 * 1, X['leaf']); col(l, lambda x, y, z, *n: mix('#c8f58a' if abs(x) < .012 else '#5fb03c', '#d9ff9a', ss(.05, .42, z) * .7))
        xf(l, (s * .22, .62, 0), (-1.15, 0, 0)); xf(l, (0, 0, 0)); M = Matrix.Translation(P(s * .22, .62, 0)) @ Matrix.Rotation(s * .75, 4, 'Y') @ Matrix.Translation(-P(s * .22, .62, 0)); l.data.transform(M); attach(l, e)
    m = attach(parts, b); shadeAO([m], .5, .25, 16)

def puddle(X):
    g = node('puddle'); b = node('puddle__b', (0, 0, 0), g)
    pt = [B(.42, 0, .29, -.02, 1.1, .72, .95), B(.3, 0, .33, .16, 1.2, .72, .85), B(.14, -.2, .53, .13), B(.14, .2, .53, .13)]
    for s in (-1, 1): pt += [TB([(s * .26, .2, -.12), (s * .45, .16, -.02), (s * .4, .06, -.2)], [.13, .1, .05]), B(.1, s * .42, .035, -.08, 1.15, .32, 1.6), TB([(s * .24, .2, .2), (s * .33, .1, .28), (s * .33, .04, .34)], [.08, .055, .05])]
    for s in (-1, 1):
        for k in (-1, 0, 1): pt += [B(.038, s * .33 + k * .06, .03, .39 - abs(k) * .02, 1, .7, 1.3, 2), B(.045, s * .43 + k * .075, .03, .07 - abs(k) * .03, 1, .6, 1.3, 2)]
    body = fused(pt, .024, .3); setmat(body, X['wet'])
    def c(x, y, z, nx, ny, n_):
        bel = ss(.1, -.35, ny) * ss(.03, .1, y) + ss(.33, .2, y + abs(x) * .15) * ss(.12, .3, z); k = mix(mix('#1f7fc4', '#63d0f5', ss(.05, .55, y)), '#eafaff', bel)
        sp = min(math.hypot(x - a, z - q) - r for a, q, r in ((0, -.22, .08), (.2, -.12, .055), (-.21, -.1, .06), (.1, -.33, .045), (-.12, -.33, .05), (.3, .02, .035), (-.31, .03, .035)))
        k = mix(k, '#125a96', ss(.012, -.01, sp) * ss(.25, .4, y) * ss(.1, .4, ny)); k = mix(k, '#ff9fb0', ss(.06, .02, math.hypot(abs(x) - .28, y - .33)) * ss(.2, .27, z) * .8)
        return k
    col(body, c)
    ry = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); mp = []
    for i in range(13):
        x = -.24 + .04 * i; hit = ry.ray_cast(P(x, .325 + abs(x) ** 2 * 1.3, 1), P(0, 0, -1)); p = T(hit[1]); mp.append((p[0], p[1], p[2] + .001))
    mouth = TB(mp, [.003] + [.0085] * 11 + [.003], 6); flat(mouth, '#123a5e'); setmat(mouth, X['fur']); nost = []
    for s in (-1, 1): hit = ry.ray_cast(P(s * .045, .42, 1), P(0, 0, -1)); q = B(.012, *T(hit[1]), sub=1); flat(q, '#123a5e'); nost.append(setmat(q, X['fur']))
    parts = [body, mouth] + nost + eyes(X, .565, .205, .2, .098, '#ffb52e', .3, -.12, 1.05)
    pad = shape([(.02, -.17), (.12, -.13), (.17, -.03), (.165, .06), (.11, .14), (.02, .17)], .6, X['leaf']); col(pad, lambda x, y, z, *n: mix('#3c9c4a', '#a6e36a', ss(.0, .17, math.hypot(x, z)))); xf(pad, (.02, .63, -.03), (.12, .5, .12)); parts.append(pad)
    for k in range(7):
        a = k * 2 * math.pi / 7; q = B(.04, .02 + math.cos(a) * .035, .665, -.03 + math.sin(a) * .035, .6, 1, .6, 2); flat(q, '#fff0fa' if k % 2 else '#ffc0e0'); parts.append(smooth_(setmat(q, X['fur'])))
    q = B(.022, .02, .69, -.03, sub=2); flat(q, '#ffd84a'); parts.append(smooth_(setmat(q, X['fur'])))
    bub = node('puddle__bubble', (0, .2, .33), b); u = B(.135, 0, .2, .35, 1.15, .9, .9); attach(smooth_(setmat(u, X['bubble'])), bub)
    m = attach(parts, b); shadeAO([m], .45, .25, 16)

def limbo(X, pvt, parent, name, pts, radii, colf, extra=()):
    n = node(name, pvt, parent); t = fused([TB(pts, radii, 10)] + list(extra), .02, .35, 3); setmat(t, X['fur']); col(t, colf); return n, attach(t, n)

def ember(X):
    g = node('ember'); b = node('ember__b', (0, 0, 0), g)
    fur = lambda x, y, z: mix('#d9571a', '#ff9a45', nz(x, y, z, 7) * .5 + ss(.3, .62, y) * .5)
    body = fused([TB([(0, .42, -.3), (0, .47, -.16), (0, .45, .02), (0, .47, .2), (0, .58, .28)], [.1, .165, .155, .165, .11], 14), B(.13, 0, .42, .24, .95, 1.1, .8), B(.1, -.1, .4, -.2, .8, 1.2, 1.2), B(.1, .1, .4, -.2, .8, 1.2, 1.2)], .022, .4); setmat(body, X['fur'])
    col(body, lambda x, y, z, nx, ny, n_: mix(fur(x, y, z), '#fff0d2', max(ss(.05, -.5, ny), ss(.2, .32, z) * ss(.12, .04, abs(x)) * ss(.62, .5, y))))
    ruff = leaves(body, int(D(150)), .13, .05, lambda x, y, z, a, b_, c_, r: mix('#ffe0b0', '#fff8ea', r), X['leaf'], lambda x, y, z, nx, ny, n_: z > .17 and .34 < y < .6 and abs(x) < .15, .4, 5, (0, -1, .15))
    fl = leaves(body, int(D(170)), .11, .045, lambda x, y, z, a, b_, c_, r: mix('#e0621f', '#ffb060', r), X['leaf'], lambda x, y, z, nx, ny, n_: ny > .0 and z < .16, .22, 6, (0, -.25, -1))
    m1 = attach([body, ruff, fl], b); allm = [m1]
    for i, (x, z) in enumerate(((-.1, .2), (.1, .2), (-.1, -.2), (.1, -.2))):
        front = z > 0; pts = [(x, .44, z), (x, .27, z + (.0 if front else -.045)), (x, .13, z + (.01 if front else -.03)), (x, .05, z + .02)]
        _, o = limbo(X, (x, .38, z), b, f'ember__leg{i}', pts, [.075 if front else .095, .05, .04, .045], lambda x_, y, z_, *n: mix('#3b1d14', fur(x_, y, z_), ss(.17, .24, y)), [B(.055, x, .035, z + .045, .95, .65, 1.3)]); allm.append(o)
    h = node('ember__head', (0, .66, .3), b)
    hd = fused([B(.2, 0, .69, .32, 1.08, .92, .92), B(.12, -.1, .64, .36, 1.1, .8, .8), B(.12, .1, .64, .36, 1.1, .8, .8), TB([(0, .65, .42), (0, .635, .56)], [.1, .045], 12)], .02, .42); setmat(hd, X['fur'])
    def hc(x, y, z, nx, ny, n_):
        mask = max(ss(.66, .6, y + abs(x) * .1 - (z - .4) * .1), ss(.045, .02, math.hypot((abs(x) - .1) * 1, (y - .785) * 1.2)) * .8); k = mix(fur(x, y, z), '#fff0d6', mask * ss(.2, .36, z))
        k = mix(k, '#ff8f7a', ss(.05, .02, math.hypot(abs(x) - .165, y - .635)) * ss(.36, .44, z) * .7); k = mix(k, '#ffd98a', ss(.03, .01, abs(x)) * ss(.74, .82, y) * ss(.3, .44, z)); return k
    col(hd, hc); nose = B(.03, 0, .65, .6, 1.25, .85, .8, 2); flat(nose, '#241210'); smooth_(setmat(nose, X['eye']))
    ck = leaves(hd, int(D(80)), .12, .045, lambda x, y, z, a, b_, c_, r: mix('#ff9a4c', '#fff0d8', ss(.68, .6, y) * .8 + r * .2), X['leaf'], lambda x, y, z, nx, ny, n_: abs(x) > .13 and z < .42 and y < .74, .4, 7, (0, -.55, -.5))
    allm.append(attach([hd, nose, ck] + eyes(X, .715, .47, .095, .058, '#ff9a1f', .42, -.08, 1.2), h))
    for s in (-1, 1):
        e = node('ember__ear' + ('L' if s < 0 else 'R'), (s * .12, .83, .28), h); o_ = TB([(s * .11, .8, .28), (s * .145, .9, .275), (s * .175, 1.0, .265), (s * .19, 1.09, .255)], [.085, .075, .042, .006], 10, None, .5)
        col(o_, lambda x, y, z, nx, ny, n_: mix(mix(fur(x, y, z), '#ffd2b0', ss(.3, .7, n_) * ss(1.06, .96, y)), '#3b1d14', ss(1.0, 1.06, y))); attach(smooth_(setmat(o_, X['fur'])), e)
    t = node('ember__tail', (0, .5, -.3), b)
    tl = fused([TB([(0, .48, -.28), (0, .52, -.42), (0, .64, -.56), (0, .82, -.6), (0, .95, -.55)], [.05, .1, .135, .105, .05], 14)], .024, .5); setmat(tl, X['fur']); col(tl, lambda x, y, z, *n: mix(fur(x, y, z), '#ffd070', ss(.76, .92, y)))
    tf = leaves(tl, int(D(230)), .15, .06, lambda x, y, z, a, b_, c_, r: mix(mix('#e0621f', '#ff9a45', r), '#ffe08a', ss(.72, .9, y)), X['leaf'], None, .35, 8, (0, 1, 0)); allm.append(attach([tl, tf], t))
    f = node('ember__flame', (0, .98, -.55), t); fm = TB([(0, .9, -.55), (0, .98, -.55), (.015, 1.08, -.555), (-.01, 1.18, -.54), (.02, 1.29, -.56)], [.03, .085, .075, .04, .003], 10); attach(smooth_(setmat(fm, X['flame'])), f)
    shadeAO(allm, .5, .25, 14)

def thistle(X):
    g = node('thistle'); b = node('thistle__b', (0, 0, 0), g)
    fur = lambda x, y, z: mix('#a98f6e', '#dccbab', ss(.75, 1.12, y) * .5 + nz(x, y, z, 5) * .4)
    body = fused([TB([(0, .92, -.46), (0, .95, -.3), (0, .92, 0), (0, .96, .26), (0, 1.1, .42), (0, 1.32, .5)], [.12, .215, .2, .225, .15, .095], 16), B(.15, -.12, .85, -.32, .8, 1.35, 1.1), B(.15, .12, .85, -.32, .8, 1.35, 1.1), B(.14, 0, .86, .32, 1.1, 1.2, .9)], .03, .4); setmat(body, X['fur'])
    def c(x, y, z, nx, ny, n_):
        k = mix(fur(x, y, z), '#fbf4e4', ss(-.1, -.7, ny) * .9); d = min(math.hypot(z - a, y - q) for a, q in ((-.36, 1.04), (-.2, 1.08), (-.27, .98), (-.06, 1.06), (-.13, .97), (.08, 1.08), (.03, .97), (.2, 1.06)))
        return mix(k, '#e6fdff', ss(.036, .022, d) * ss(.06, .12, abs(x)))
    col(body, c)
    ruff = leaves(body, int(D(240)), .19, .06, lambda x, y, z, a, b_, c_, r: mix('#e8dcc2', '#ffffff', r), X['leaf'], lambda x, y, z, nx, ny, n_: z > .3 and y > .92 and y < 1.3, .35, 5, (0, -1, .1))
    fl = leaves(body, int(D(150)), .12, .045, lambda x, y, z, a, b_, c_, r: mix('#b39a78', '#e8dbc0', r), X['leaf'], lambda x, y, z, nx, ny, n_: ny > .35 and z < .32, .2, 6, (0, -.2, -1))
    cr = []
    for i in range(5): z = .22 - i * .13; q = TB([(0, 1.08, z), (0, 1.15, z - .02), (0, 1.24 - abs(i - 1) * .02, z - .07)], [.035, .04, .002], 5); cr.append(setmat(q, X['crystal']))
    allm = [attach([body, ruff, fl] + cr, b)]
    for i, (x, z) in enumerate(((-.13, .3), (.13, .3), (-.13, -.32), (.13, -.32))):
        fr = z > 0; pts = [(x, .88, z), (x, .62, z + (.01 if fr else .02)), (x, .42, z + (0 if fr else -.07)), (x, .2, z + (0 if fr else -.03)), (x, .06, z + .01)]
        _, o = limbo(X, (x, .78, z), b, f'thistle__leg{i}', pts, [.1 if fr else .13, .062, .046, .036, .045], lambda x_, y, z_, *n: mix(mix('#4b3a2e', '#f7efdf', ss(.09, .1, y)), fur(x_, y, z_), ss(.24, .4, y)), [TB([(x, .09, z + .01), (x, 0, z + .03)], [.045, .058], 8)]); allm.append(o)
    h = node('thistle__head', (0, 1.3, .45), b)
    hd = fused([B(.15, 0, 1.43, .53, .95, 1, 1.05), TB([(0, 1.41, .6), (0, 1.36, .74), (0, 1.335, .8)], [.115, .075, .06], 12), TB([(0, 1.25, .47), (0, 1.4, .5)], [.095, .11], 12)], .02, .42); setmat(hd, X['fur'])
    def hc(x, y, z, nx, ny, n_):
        k = mix(fur(x, y, z), '#fff8ea', max(ss(.68, .76, z) * .9, ss(.035, .015, abs(x)) * ss(.45, .6, z) * ss(1.4, 1.46, y), ss(-.2, -.7, ny))); return mix(k, '#ffb0a0', ss(.045, .02, math.hypot(abs(x) - .115, y - 1.38)) * ss(.56, .62, z) * .6)
    col(hd, hc); nose = B(.032, 0, 1.365, .845, 1.25, .8, .7, 2); flat(nose, '#33241f'); smooth_(setmat(nose, X['eye']))
    an = []
    for s in (-1, 1):
        A = [(s * .07, 1.54, .49), (s * .13, 1.68, .43), (s * .24, 1.82, .37), (s * .25, 1.99, .36), (s * .19, 2.12, .4)]; an.append(TB(A, [.034, .034, .03, .024, .002], 5))
        an.append(TB([A[1], (s * .13, 1.8, .54), (s * .11, 1.88, .6)], [.024, .02, .002], 5)); an.append(TB([A[2], (s * .35, 1.88, .33), (s * .42, 1.98, .33)], [.024, .021, .002], 5)); an.append(TB([A[3], (s * .31, 2.07, .28), (s * .33, 2.15, .25)], [.018, .016, .002], 5))
        an.append(B(.035, s * .07, 1.545, .49, sub=1))
    for a in an: setmat(a, X['crystal'])
    allm.append(attach([hd, nose] + eyes(X, 1.45, .605, .108, .05, '#2fb7d6', .75, 0, 1.2) + an, h))
    for s in (-1, 1):
        e = node('thistle__ear' + ('L' if s < 0 else 'R'), (s * .12, 1.5, .46), h); o_ = TB([(s * .11, 1.5, .46), (s * .19, 1.53, .45), (s * .28, 1.55, .43), (s * .34, 1.53, .42)], [.03, .055, .042, .004], 9, None, 1)
        o_.data.transform(Matrix.Translation(P(0, 0, .45)) @ Matrix.Scale(.5, 4, (0, 1, 0)) @ Matrix.Translation(-P(0, 0, .45))); col(o_, lambda x, y, z, nx, ny, n_: mix(fur(x, y, z), '#ffd8cc', ss(.3, .8, n_))); attach(smooth_(setmat(o_, X['fur'])), e)
    t = node('thistle__tail', (0, 1.0, -.5), b); q = B(.075, 0, .96, -.55, .8, 1.4, .8); flat(q, '#fffaf0'); q2 = leaves(q, int(D(50)), .11, .045, lambda *a: mix('#e8dcc2', '#ffffff', a[-1]), X['leaf'], None, .3, 9, (0, -1, -.3)); attach([smooth_(setmat(q, X['fur'])), q2], t)
    shadeAO(allm, .5, .35, 14)

def glim(X):
    g = node('glim'); b = node('glim__b', (0, 0, 0), g)
    body = fused([B(.15, 0, 0, 0, 1, 1, 1.15), B(.115, 0, -.02, -.16, 1, 1, 1.25), B(.075, 0, -.04, -.29, 1, 1, 1.2), B(.15, 0, .07, .17, 1.05, .98, .95)], .018, .4); setmat(body, X['fur'])
    def c(x, y, z, *n): return mix(mix('#fff6da', '#f2c76a', ss(.4, .8, .5 + .5 * math.sin(z * 55)) * ss(-.08, -.14, z)), '#ff9fa0', ss(.035, .012, math.hypot(abs(x) - .105, y - .025)) * ss(.22, .26, z) * .8)
    col(body, c)
    fz = leaves(body, int(D(300)), .1, .04, lambda x, y, z, a, b_, c_, r: mix('#ffe9b0', '#ffffff', r), X['leaf'], lambda x, y, z, nx, ny, n_: -.12 < z < .12, .55, 4, (0, -.2, -.6))
    parts = [body, fz] + eyes(X, .085, .285, .078, .058, '#a04fe0', .45, 0, 1.12)
    for s in (-1, 1):
        A = [(s * .05, .2, .2), (s * .09, .31, .25), (s * .16, .39, .27), (s * .24, .41, .25)]; st = TB(A, [.008, .007, .006, .004], 5); flat(st, '#c98a3a'); parts.append(setmat(st, X['fur']))
        for k in range(8):
            u = k / 7; i = min(2, int(u * 3)); f = u * 3 - i; q = [A[i][j] + (A[i + 1][j] - A[i][j]) * f for j in range(3)]; ln = .07 * math.sin(.5 + u * 2.4)
            for w in (-1, 1): v = mesh('f', [P(*q), P(q[0] + s * .012, q[1] + .004, q[2] + w * ln), P(q[0] + s * .024, q[1], q[2])], [(0, 1, 2)], X['leaf']); flat(v, '#ffd98a'); parts.append(v)
    for x, z in ((-.06, .08), (.06, .08), (-.06, -.03), (.06, -.03)): l = TB([(x, -.1, z), (x * 1.3, -.17, z + .01), (x * 1.2, -.21, z + .04)], [.02, .014, .008], 5); flat(l, '#e8b765'); parts.append(smooth_(setmat(l, X['fur'])))
    m = attach(parts, b); shadeAO([m], .35, .15, 12)
    def wing(name, root, R_, fore, s):
        n = node(name, root, b); V, F = [], []; A, K = (12, 6) if not LOW else (8, 4)
        for i in range(K + 1):
            for j in range(A + 1):
                u = j / A; a = (-.55 + 1.35 * u) if fore else (.35 + 1.45 * u); lob = (.72 + .28 * math.sin(u * math.pi) + (.18 * ss(.55, 0, u) if fore else .1 * math.sin(u * 9))); r = (.03 + (i / K) * lob * R_)
                V.append(P(s * (root[0] * s + math.cos(a) * r), root[1] + .035 * math.sin(i / K * 3), root[2] - math.sin(a) * r))
        for i in range(K):
            for j in range(A): q = i * (A + 1) + j; F.append((q, q + 1, q + A + 2, q + A + 1))
        o = mesh(name, V, F, X['wing']); at = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        for i in range(K + 1):
            for j in range(A + 1):
                k, u = i / K, j / A; q = mix(mix('#fff3c0', '#ffc24a', ss(.1, .6, k)), '#f0705a', ss(.6, .86, k)); q = mix(q, '#8a4fd6', ss(.86, .97, k)); d = math.hypot((k - .62) * 1.0, (u - .5) * 1.1); q = mix(q, '#7a3fd0', ss(.2, .15, d)); q = mix(q, '#d8fff6', ss(.1, .06, d)); at.data[i * (A + 1) + j].color = (*q, 1)
        o.data.color_attributes.active_color = at; smooth_(o); attach(o, n)
    for s, t in ((-1, 'L'), (1, 'R')): wing('glim__wingF' + t, (s * .08, .05, .06), .56, True, s); wing('glim__wingB' + t, (s * .07, .03, -.06), .4, False, s)

views = dict(moss=dict(dist=2.1, height=.6, target=(0, 0, .42)), puddle=dict(dist=2.1, height=.7, target=(0, 0, .35)), ember=dict(dist=2.6, height=.7, target=(0, .1, .6)), thistle=dict(dist=4.2, height=.9, target=(0, 0, 1.1)), glim=dict(dist=2.1, height=1., target=(0, 0, .05)))
for name in ('moss', 'puddle', 'ember', 'thistle', 'glim'):
    if os.environ.get('ONLY') and name not in os.environ['ONLY'].split(','): continue
    reset(); globals()[name](mats()); out('kin_' + name, **views[name])
