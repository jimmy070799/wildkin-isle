from wk import *
def eyes(X, y, z, sep, r, iris, yaw=.35, tilt=0., sq=1.15):
    "Big glossy eyes: dark pupil, coloured lower iris, two highlights"
    o = []
    for s in (-1, 1):
        e = B(r, 0, 0, 0, 1, sq, .62, 3); e.name = 'eyeobj'
        def c(x, yy, zz, *_):
            d = math.hypot(x, yy * .87) / r; low = ss(.1, -.9, yy / r)
            return mix(mix('#0b0a10', iris, ss(.35, .75, d) * (.35 + .65 * low) + low * .35), '#07060a', ss(.86, .97, d))
        col(e, c); smooth_(setmat(e, X['eye'])); xf(e, (s * sep, y, z), (tilt, s * yaw, 0)); o.append(e)
        for dx, dy, k in ((-.28, .42, .3), (.3, -.38, .14)):
            h = B(r * k, 0, 0, 0, 1, 1, .5, 2); h.name = 'eyeobj'; setmat(h, X['hi']); f = Vector((math.sin(s * yaw), -math.cos(s * yaw)))
            xf(h, (s * sep + dx * r + math.sin(s * yaw) * r * .47, y + dy * r, z + math.cos(yaw) * r * .47), (0, s * yaw, 0)); smooth_(h); o.append(h)
    return o
