"""Three aircraft that fly without a pilot on board (group 'uav'): ANKA, Bayraktar TB2 and Bayraktar AKINCI. Side, top,
front and rear views, their parts, and the glossary terms they add.

    python3 tools/drawings/uav.py

Each aircraft is one table of measurements in metres (SPEC): x forward from the tail, y above the ground, z to the right.
The four drawings are worked out from it here, and the same table is written into tools/models/model3d.js (between the
/*uav*/ markers), whose uav() builds the 3D model from it, so the drawings and the models always agree. Run model3d.py
afterwards.

They are drawn for this site from the published sizes (ANKA 8.6 x 17.5 x 3.25 m, TB2 6.4 x 12 x 2.2 m, AKINCI 12.2 x 20 x
4.1 m) and their general shape: schematics, not traced, with no livery or markings, and without weapons.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import narrowbody as nb  # noqa: E402
import bizjet as bj  # noqa: E402
import helicopter as hc  # noqa: E402
from narrowbody import (f, path, poly, rect, circ, text, light, badge, sides,  # noqa: E402
                        N, GREY, LG, DARK, SKIN2, WING, SURF, SURF2, LIP, FIN, FIN2,
                        RED, GREEN, WHITE, ORANGE, CONCRETE, DASH)
from hurkus import curve, outline  # noqa: E402

NBT = {n: p for n, _, p, _ in nb.PARTS}
GROUND = 316
lerp = lambda a, b, u: a + (b - a) * u

# ====================================================================== the three aircraft, in metres
# body: x, top, bottom, half-width. wing, tail: from the root out: z, leading edge x, trailing edge x, y, half-thickness.
# flap, ail: from z to z. props: x, y, z, radius, blades, spinner [x, r]. wheels: x, z, radius, width, and where the leg starts.
SPEC = {
    'anka': dict(
        u=82, x0=147, length=8.6, span=17.5, nose=8.6, cut=[0.7, 8.3],
        body=[(.40, 1.92, 1.54, .19), (.8, 1.98, 1.42, .28), (1.5, 2.04, 1.25, .37), (2.5, 2.07, 1.10, .43), (3.7, 2.09, 1.0, .46), (4.8, 2.12, .96, .48),
              (5.5, 2.22, .95, .49), (6.1, 2.42, .95, .5), (6.7, 2.55, .96, .5), (7.2, 2.5, .98, .49), (7.7, 2.3, 1.03, .455), (8.1, 2.02, 1.12, .38), (8.4, 1.76, 1.24, .26), (8.55, 1.58, 1.35, .13), (8.6, 1.48, 1.45, .02)],
        wing=[(0, 4.82, 3.62, 1.98, .085), (.46, 4.82, 3.62, 1.99, .085), (8.55, 4.42, 3.84, 2.2, .035), (8.75, 4.3, 3.9, 2.205, .02)], flap=[.7, 4.2], ail=[4.4, 8.3], chord=.73,
        tail=[(.12, 1.95, .98, 1.98, .06), (1.5, 1.32, .72, 3.2, .03), (1.56, 1.22, .76, 3.25, .02)], tailhinge=.66,
        booms=[], nac=[], fin=None,
        props=[(.27, 1.73, 0, .92, 3, [(0, .01), (.06, .08), (.16, .14), (.3, .175), (.42, .19)])],
        gear=[dict(k='nose', x=7.05, z=0, r=.19, w=.13, top=(7.2, 1.05, 0)), dict(k='main', x=3.72, z=1.18, r=.23, w=.15, top=(4.0, 1.12, .34))],
        ball=(7.95, .87, .235, 1.12), scoop=[(.75, 1.98, 1.9, .05), (1.1, 2.18, 1.9, .13), (1.6, 2.33, 1.95, .17), (2.05, 2.36, 1.98, .165), (2.12, 2.34, 2.02, .15)],
        belly=[(5.0, 1.0, .94, .05), (5.25, 1.0, .82, .24), (5.7, 1.0, .72, .32), (6.15, 1.0, .75, .3), (6.45, 1.0, .85, .2), (6.6, 1.0, .94, .05)],
        dish=(6.62, 2.0, .36), radar=None, tank=(4.25, 5.35, 1.22, 1.9, .3), wtank=None, engine=(.72, 1.75), avionics=(7.1, 7.75, 1.2, 1.62, .26), batt=(6.2, 6.8, 1.08, 1.4, .24),
        blades=[(5.1, 2.12, 2.42), (3.0, 1.06, .82)], pitot=(8.0, 1.62, .36), glow=[(7.55, .0)]),
    'tb2': dict(
        u=122, x0=110, length=6.4, span=12, nose=6.28, cut=[1.75, 6.1],
        body=[(1.60, 1.24, .92, .165), (1.85, 1.29, .85, .24), (2.3, 1.33, .77, .33), (2.9, 1.345, .70, .42), (3.6, 1.335, .665, .47), (4.3, 1.27, .665, .46), (4.9, 1.175, .69, .39),
              (5.4, 1.075, .72, .29), (5.8, .995, .755, .195), (6.1, .935, .79, .11), (6.24, .90, .82, .055), (6.28, .87, .85, .01)],
        wing=[(0, 4.45, 2.72, .87, .11), (.42, 4.2, 2.72, .875, .1), (.85, 3.66, 2.76, .895, .07), (5.85, 3.38, 2.92, 1.19, .026), (6.0, 3.28, 2.98, 1.2, .015)], flap=[1.1, 3.1], ail=[3.3, 5.7], chord=.72,
        tail=[(0, .52, .0, 2.17, .055), (.05, .54, .01, 2.12, .055), (.78, 1.0, .2, .98, .05)], tailhinge=.66,
        booms=[(.8, [(.12, .97, .87, .03), (.3, .985, .855, .06), (1.2, .985, .85, .068), (2.6, .98, .84, .075), (3.3, .965, .855, .06), (3.66, .93, .89, .02)])], nac=[], fin=None,
        props=[(1.48, 1.08, 0, .63, 2, [(1.24, .01), (1.29, .06), (1.38, .115), (1.5, .15), (1.62, .165)])],
        gear=[dict(k='nose', x=5.2, z=0, r=.145, w=.1, top=(5.28, .74, 0)), dict(k='main', x=3.05, z=.78, r=.165, w=.11, top=(3.16, .76, .3))],
        ball=(4.62, .52, .17, .7), scoop=[(1.95, 1.29, 1.24, .03), (2.15, 1.38, 1.24, .09), (2.45, 1.435, 1.26, .12), (2.72, 1.435, 1.28, .115), (2.76, 1.42, 1.3, .1)],
        belly=None, dish=None, radar=None, tank=(2.95, 4.05, 1.0, 1.27, .33), wtank=None, engine=(1.75, 2.5), avionics=(4.75, 5.35, .8, 1.02, .2), batt=(4.5, 4.71, .8, 1.02, .24),
        blades=[(4.0, 1.3, 1.46), (3.75, .67, .54)], pitot=None, probe=(6.24, 6.4, .86), tailcam=(.5, 2.13), glow=[]),
    'akinci': dict(
        u=65, x0=103, length=12.2, span=20, nose=12.2, cut=[.8, 11.6],
        body=[(0, 1.95, 1.77, .05), (.5, 2.0, 1.62, .16), (1.5, 2.07, 1.42, .31), (2.8, 2.18, 1.23, .45), (4.4, 2.34, 1.09, .57), (6.0, 2.5, 1.03, .65), (7.4, 2.62, 1.02, .69), (8.5, 2.62, 1.03, .68),
              (9.5, 2.46, 1.05, .635), (10.4, 2.16, 1.09, .54), (11.2, 1.82, 1.14, .4), (11.8, 1.57, 1.2, .245), (12.1, 1.43, 1.26, .12), (12.2, 1.35, 1.33, .02)],
        wing=[(0, 7.75, 5.35, 1.5, .16), (.62, 7.7, 5.35, 1.55, .15), (1.95, 7.2, 5.4, 2.03, .13), (2.4, 7.1, 5.42, 2.07, .12), (8.9, 6.55, 5.62, 2.24, .045), (9.3, 6.42, 5.6, 2.32, .038), (9.7, 6.12, 5.55, 2.52, .028), (10, 5.8, 5.5, 2.78, .015)],
        flap=[2.65, 5.5], ail=[5.7, 8.7], chord=.74,
        tail=[(.08, 1.85, .62, 1.76, .06), (2.5, 1.3, .66, 1.62, .03), (2.6, 1.15, .7, 1.615, .02)], tailhinge=.64,
        booms=[], nac=[(1.95, [(4.95, 2.08, 1.95, .04), (5.4, 2.2, 1.82, .17), (6.2, 2.33, 1.66, .28), (7.0, 2.37, 1.58, .315), (7.7, 2.32, 1.62, .29), (8.05, 2.25, 1.72, .22), (8.12, 2.22, 1.78, .2)])],
        fin=dict(fin=[(2.75, 2.12), (1.42, 4.02), (1.32, 4.1), (.72, 4.1), (.86, 1.95)], rud=[(.72, 4.02), (.34, 4.02), (.3, 1.98), (.85, 2.02)], hw=.05),
        props=[(8.24, 2.0, 1.95, 1.02, 5, [(8.12, .2), (8.25, .19), (8.4, .14), (8.52, .07), (8.57, .01)])],
        gear=[dict(k='nose', x=10.15, z=0, r=.25, w=.17, top=(10.05, 1.12, 0)), dict(k='main', x=5.85, z=1.35, r=.34, w=.2, top=(6.3, 1.62, .95))],
        ball=(9.15, .86, .26, 1.1), scoop=None, belly=None, dish=(8.35, 2.08, .42), radar=(11.32, 1.47, .27), tank=(4.9, 7.1, 1.74, 2.28, .44), wtank=[2.7, 6.0], engine=(6.35, 7.95), avionics=(9.7, 10.7, 1.3, 1.72, .32), batt=None,
        blades=[(5.2, 2.41, 2.68), (3.6, 1.16, .92), (7.0, 2.6, 2.86)], pitot=(11.35, 1.62, .37), glow=[]),
}


def at(tab, v, i=0):
    """A row of a table at the value v of its first column."""
    tab = sorted(tab)
    v = max(tab[0][0], min(tab[-1][0], v))
    for a, b in zip(tab, tab[1:]):
        if v <= b[0]:
            u = (v - a[0]) / ((b[0] - a[0]) or 1)
            return [lerp(p, q, u) for p, q in zip(a[1:], b[1:])]
    return list(tab[-1][1:])


class Draw:
    """The four views of one aircraft."""

    def __init__(self, key):
        self.k, self.s = key, SPEC[key]
        s = self.s
        self.U = s['u']
        self.X, self.Y = lambda x: s['x0'] + s['u'] * x, lambda y: GROUND - s['u'] * y
        self.tu = 316 / s['span']                       # the top view: the span fills the height
        self.tx0 = 500 - self.tu * s['length'] / 2
        self.eu = min(884 / s['span'], 262 / 3.6)       # the front and rear views: the span fills the width
        self.shapes = {'side': [], 'top': [], 'front': [], 'rear': []}

    S = lambda t, pts: [(t.X(x), t.Y(y)) for x, y in pts]
    P = lambda t, x, z: (t.tx0 + t.tu * x, 170 + t.tu * z)
    T = lambda t, pts, s=1: [t.P(x, z * s) for x, z in pts]
    E = lambda t, pts, s=1: [(500 + s * t.eu * z, 314 - t.eu * y) for z, y in pts]

    def keep(self, view, pts):
        self.shapes[view].append(pts)

    def pl(self, view, pts, fill, st=N, sw=1.2, extra='', d=None):
        """A polygon (or the smooth path d along the same points) that balloons should stay clear of."""
        self.keep(view, pts)
        return path(d, fill, st, sw, extra) if d else poly(pts, fill, st, sw, extra)

    def body_side(self, tab, fill, sw=1.5):
        a, b = self.S([(r[0], r[1]) for r in tab]), self.S([(r[0], r[2]) for r in tab])
        return self.pl('side', a + b[::-1], fill, N, sw, d=outline(a, b))

    def body_top(self, tab, z, fill, sw=1.3):
        a, b = [self.P(r[0], z - r[3]) for r in tab], [self.P(r[0], z + r[3]) for r in tab]
        return self.pl('top', a + b[::-1], fill, N, sw, d=outline(a, b))

    def wing_strip(self, tab, z0, z1, u0, u1, n=6):
        """The part of a wing from z0 to z1 and from u0 to u1 of its chord, as (x, y, z)."""
        zs = sorted({z0, z1} | {r[0] for r in tab if z0 < r[0] < z1})
        row = lambda u: [(lerp(at(tab, z)[0], at(tab, z)[1], u), at(tab, z)[2], z) for z in zs]
        return row(u0) + row(u1)[::-1]

    # ------------------------------------------------------------------ side
    def side(self):
        s, k, U, X, Y = self.s, self.k, self.U, self.X, self.Y
        o = [hc.SVG.format(c=''), nb.sky(k, GROUND),
             '<path class="sk-bg" d="M190 330 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
             f'<ellipse class="sk-bg" cx="{f(X(s["length"] / 2))}" cy="318" rx="{f(U * s["length"] * .46)}" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
             f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="#E9EDEF"></stop><stop offset="1" stop-color="#B7C2C8"></stop></linearGradient>'
             f'<linearGradient id="nac{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F6F8F8"></stop><stop offset=".5" stop-color="#D5DCE0"></stop><stop offset="1" stop-color="#9FACB4"></stop></linearGradient>'
             f'<radialGradient id="ball{k}" cx=".38" cy=".3" r=".8"><stop offset="0" stop-color="#8FA0AB"></stop><stop offset=".5" stop-color="#55656F"></stop><stop offset="1" stop-color="#26333C"></stop></radialGradient>'
             f'<clipPath id="fus{k}"><path d="{outline(self.S([(r[0], r[1]) for r in s["body"]]), self.S([(r[0], r[2]) for r in s["body"]]))}"></path></clipPath></defs>']
        push = not s['nac']
        if push:
            o += self.prop_side(*s['props'][0], True)
        # AKINCI's fin and rudder stand behind the body's top line
        if s['fin']:
            F = s['fin']
            o += [self.pl('side', self.S(F['fin']), FIN, N, 1.4), self.pl('side', self.S(F['rud']), FIN2, N, 1.1)]
            for u in (.25, .5, .75):
                (ax, ay), (bx, by) = F['rud'][0], F['rud'][3]
                x, y = lerp(ax, bx, u), lerp(ay, by, u)
                o.append(path('M{} {} L{} {}'.format(*map(f, (X(x + .1), Y(y), X(x - .2), Y(y)))), 'none', '#0B2233', 1, ' stroke-opacity=".6"'))
        if s['belly']:
            o.append(self.body_side(s['belly'], MATT, 1.1))
        if s['scoop']:
            o += [self.body_side(s['scoop'], f'url(#nac{k})', 1.1), f'<ellipse cx="{f(X(s["scoop"][-1][0]))}" cy="{f(Y((s["scoop"][-1][1] + s["scoop"][-1][2]) / 2))}" rx="3" ry="{f(U * (s["scoop"][-1][1] - s["scoop"][-1][2]) * .42)}" fill="{DARK}" stroke="{N}" stroke-width=".8"></ellipse>']
        # the body, its shaded belly and its panel lines
        o += [self.body_side(s['body'], f'url(#skin{k})', 1.7), f'<g clip-path="url(#fus{k})">']
        lines = [r[0] for r in s['body'][2:-3:2]]
        o.append(path(' '.join(f'M{f(X(x))} {f(Y(at(s["body"], x)[0]))} V{f(Y(at(s["body"], x)[1]))}' for x in lines), 'none', '#A9B4BA', .8))
        mid = self.S([(r[0], lerp(r[1], r[2], .62)) for r in s['body'][1:-1]])
        o += [path(f'M{f(mid[0][0])} {f(mid[0][1])} ' + curve(mid), 'none', '#B9C3C8', .9), '</g>']
        hi = self.S([(r[0], lerp(r[1], r[2], .16)) for r in s['body'][len(s['body']) // 2:-3]])
        o.append(path(f'M{f(hi[0][0])} {f(hi[0][1])} ' + curve(hi), 'none', '#FFFFFF', 2.4, ' stroke-opacity=".8" stroke-linecap="round"'))
        o += self.inside('side')
        # the near wing, seen nearly edge on: it rises a little, so its underside shows
        for z, tab in s['booms']:
            o.append(self.body_side(tab, f'url(#nac{k})', 1.1))
        W = s['wing']
        z0 = next(r[0] for r in W if r[0] >= .4)
        for a, b, fill in ((z0, W[-1][0], WING),):
            pts = self.S([(p[0], p[1]) for p in self.wing_strip(W, a, b, 0, 1)])
            o.append(self.pl('side', pts, fill, N, 1.2))
        for a, b, fill in ((*s['flap'], SURF), (*s['ail'], SURF2)):
            o.append(poly(self.S([(p[0], p[1]) for p in self.wing_strip(W, a, b, s['chord'], 1)]), fill, N, .7))
        o += [self.foil(W, z0, U, WING)]
        for (z, tab), pr in zip(s['nac'], s['props']):
            o += [self.body_side(tab, f'url(#nac{k})', 1.3), *self.nac_side(tab)]
            o += self.prop_side(*pr, False)
        # a V-tail's near half
        if not s['fin'] or True:
            T_ = s['tail']
            pts = self.S([(p[0], p[1]) for p in self.wing_strip(T_, T_[0][0], T_[-1][0], 0, 1)])
            if s['fin']:
                o += [self.foil(T_, T_[0][0], U, WING), self.pl('side', pts, WING, N, 1), poly(self.S([(p[0], p[1]) for p in self.wing_strip(T_, .2, 2.45, s['tailhinge'], 1)]), SURF, N, .7)]
            else:
                hinge = self.S([(p[0], p[1]) for p in self.wing_strip(T_, T_[0][0] + .06, T_[-1][0] - .06, s['tailhinge'], 1)])
                o += [self.pl('side', pts, FIN, N, 1.3), poly(hinge, FIN2, N, .9)]
                tip = T_[-1] if T_[-1][3] > T_[0][3] else T_[0]
                o.append(path('M{} {} L{} {}'.format(*map(f, (X(tip[1]), Y(tip[3]), X(tip[2]), Y(tip[3])))), 'none', ORANGE, 3.4, ' stroke-linecap="round"'))
        o += self.gear_side()
        o += self.ball_side()
        for x, a, b in s['blades']:
            d = .09 if b > a else -.09
            o.append(poly(self.S([(x + .1, a - d * .3), (x - .14, a - d * .3), (x - .2, b), (x - .06, b)]), GREY, N, .8))
        if s['pitot']:
            x, y, z = s['pitot']
            o.append(path(f'M{f(X(x))} {f(Y(y))} L{f(X(x + .08))} {f(Y(y - .05))} H{f(X(x + .36))}', 'none', N, 2, ' stroke-linecap="round"'))
        if s.get('probe'):
            a, b, y = s['probe']
            o.append(path(f'M{f(X(a))} {f(Y(y))} H{f(X(b))}', 'none', N, 2.4, ' stroke-linecap="round"'))
        if s.get('tailcam'):
            x, y = s['tailcam']
            o += [rect(X(x) - 3, Y(y) - 1, 13, 8, DARK, N, .8, 2.5), circ(X(x) + 9, Y(y) + 3, 2.4, '#7FA3B8', N, .6)]
        w = at(W, W[-1][0])
        o += [light(X(w[0]) - 2, Y(w[2]), GREEN, 2.6), text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
        return ''.join(o)

    def foil(self, tab, z, U, fill):
        """The section of a wing at z, seen from its end."""
        le, te, y, t = at(tab, z)
        c, up, dn = le - te, [(0, 0), (.02, .45), (.12, .92), (.35, 1), (.65, .62), (1, 0)], [(1, 0), (.6, .3), (.3, .45), (.08, .36), (0, 0)]
        pts = self.S([(le - u * c, y + t * v) for u, v in up] + [(le - u * c, y - t * v) for u, v in dn])
        return path(f'M{f(pts[0][0])} {f(pts[0][1])} ' + curve(pts[:6]) + ' ' + curve(pts[5:]) + ' Z', fill, N, 1)

    def prop_side(self, x, y, z, r, nb_, spin, aft):
        U, X, Y = self.U, self.X, self.Y
        o = [f'<ellipse cx="{f(X(x))}" cy="{f(Y(y))}" rx="7" ry="{f(U * r)}" fill="#8E9CA5" fill-opacity=".22"></ellipse>']
        self.keep('side', [(X(x) - 7, Y(y - r)), (X(x) + 7, Y(y - r)), (X(x) + 7, Y(y + r)), (X(x) - 7, Y(y + r))])
        for sg in (1, -1):
            R = lambda v: Y(y + sg * v)
            o += [path(f'M{f(X(x) - 4)} {f(R(.12 * r))} C{f(X(x) - 9)} {f(R(.5 * r))} {f(X(x) - 6)} {f(R(.85 * r))} {f(X(x))} {f(R(r))} C{f(X(x) + 6)} {f(R(.8 * r))} {f(X(x) + 6)} {f(R(.45 * r))} {f(X(x) + 4)} {f(R(.12 * r))} Z', DARK, N, .7),
                  path(f'M{f(X(x) - 4.4)} {f(R(.88 * r))} Q{f(X(x) - 2)} {f(R(.97 * r))} {f(X(x))} {f(R(r))} Q{f(X(x) + 3)} {f(R(.94 * r))} {f(X(x) + 4.2)} {f(R(.88 * r))} Z', '#E2E6E3', 'none', 0)]
        a, b = self.S([(p, y + q) for p, q in spin]), self.S([(p, y - q) for p, q in spin])
        o.append(self.pl('side', a + b[::-1], '#C9D2D7', N, 1.1, d=outline(a, b)))
        return o

    def nac_side(self, tab):
        """The intake under the spinner, the exhaust and the panel lines of an engine nacelle."""
        X, Y, U = self.X, self.Y, self.U
        x1 = tab[-1][0]
        return [path(f'M{f(X(x1 - .02))} {f(Y(1.75))} L{f(X(x1 - .05))} {f(Y(1.5))} C{f(X(x1 - .5))} {f(Y(1.42))} {f(X(x1 - .9))} {f(Y(1.5))} {f(X(x1 - 1.3))} {f(Y(1.62))} Z', SKIN2, N, 1),
                f'<ellipse cx="{f(X(x1 - .04))}" cy="{f(Y(1.625))}" rx="3" ry="{f(U * .1)}" fill="{DARK}" stroke="{N}" stroke-width=".9"></ellipse>',
                path(f'M{f(X(7.0))} {f(Y(2.36))} V{f(Y(1.6))} M{f(X(6.2))} {f(Y(2.32))} V{f(Y(1.68))}', 'none', '#8E9CA5', .8),
                path(f'M{f(X(7.62))} {f(Y(1.9))} l-{f(U * .3)} {f(U * .04)} v{f(U * .13)} l{f(U * .26)} {f(U * -.02)} Z', '#A58A72', N, .9),
                f'<ellipse cx="{f(X(7.32))}" cy="{f(Y(1.795))}" rx="2.6" ry="4.4" fill="{DARK}"></ellipse>']

    def gear_side(self):
        X, Y, o = self.X, self.Y, []
        for g in self.s['gear']:
            x, r, (tx, ty, tz) = g['x'], g['r'], g['top']
            cx, cy, R, mx, my = X(x), Y(r), r * self.U, X(lerp(tx, x, .62)), Y(lerp(ty, r, .62))
            self.keep('side', [(cx - R, cy - R), (cx + R, cy - R), (cx + R, cy + R), (cx - R, cy + R)])
            w = max(4.5, .062 * self.U)
            o += [path(f'M{f(X(tx))} {f(Y(ty))} L{f(mx)} {f(my)}', 'none', N, w + 2, ' stroke-linecap="round"'), path(f'M{f(X(tx))} {f(Y(ty))} L{f(mx)} {f(my)}', 'none', LIP, w, ' stroke-linecap="round"'),
                  path(f'M{f(mx)} {f(my)} L{f(cx)} {f(cy)}', 'none', N, w * .62 + 1.6), path(f'M{f(mx)} {f(my)} L{f(cx)} {f(cy)}', 'none', '#D9E0E4', w * .62),
                  path(f'M{f(lerp(X(tx), mx, .5))} {f(lerp(Y(ty), my, .5))} L{f(X(tx - (.42 if g["k"] == "main" else .36)))} {f(Y(ty + .02))}', 'none', GREY, 2.4),
                  circ(cx, cy, R, DARK, N, 1.1), circ(cx, cy, R * .52, LG, N, .8), circ(cx, cy, R * .16, GREY, 'none', 0)]
        return o

    def ball_side(self):
        x, y, r, top = self.s['ball']
        X, Y, R = self.X, self.Y, self.s['ball'][2] * self.U
        self.keep('side', [(X(x) - R, Y(y) - R), (X(x) + R, Y(y) - R), (X(x) + R, Y(y) + R), (X(x) - R, Y(y) + R)])
        return [path(f'M{f(X(x) - R * .92)} {f(Y(top))} L{f(X(x) - R * .98)} {f(Y(y + r * .3))} H{f(X(x) + R * .98)} L{f(X(x) + R * .92)} {f(Y(top))} Z', '#C9D2D7', N, 1),
                circ(X(x), Y(y), R, f'url(#ball{self.k})', N, 1.2), path(f'M{f(X(x) - R * .98)} {f(Y(y) - R * .22)} H{f(X(x) + R * .98)}', 'none', '#0E1A22', 1),
                f'<ellipse cx="{f(X(x) + R * .52)}" cy="{f(Y(y) + R * .2)}" rx="{f(R * .27)}" ry="{f(R * .34)}" fill="#16242E" stroke="#B9C6CD" stroke-width="1"></ellipse>',
                f'<ellipse cx="{f(X(x) + R * .5)}" cy="{f(Y(y) + R * .1)}" rx="{f(R * .1)}" ry="{f(R * .12)}" fill="#7FB2CC"></ellipse>',
                circ(X(x) + R * .02, Y(y) + R * .34, R * .15, '#6B3A2A', '#B9C6CD', .8)]

    def inside(self, view):
        """What the skin hides, dashed: the tank, the engine, the computers, the batteries, the dish and the radar."""
        s, d = self.s, ' ' + DASH
        o, U = [], self.U if view == 'side' else self.tu
        def bx(x0, x1, y0, y1, w, rx, fill, op):
            if view == 'side':
                return rect(self.X(x0), self.Y(y1), (x1 - x0) * U, (y1 - y0) * U, fill, GREY, 1.1, rx, f' fill-opacity="{op}"' + d)
            a = self.P(x0, -w)
            return rect(a[0], a[1], (x1 - x0) * U, 2 * w * U, fill, GREY, .9, rx * .5, f' fill-opacity="{op}"' + d)
        x0, x1, y0, y1, w = s['tank']
        o.append(bx(x0, x1, y0, y1, w, 9, '#E2B13C', .3))
        x0, x1, y0, y1, w = s['avionics']
        o.append(bx(x0, x1, y0, y1, w, 2, '#3FA36B', .22))
        if view == 'side':
            for i in (1, 2):
                xx = self.X(lerp(x0, x1, i / 3))
                o.append(path(f'M{f(xx)} {f(self.Y(y1))} V{f(self.Y(y0))}', 'none', GREY, .9, d))
        if s['batt']:
            x0, x1, y0, y1, w = s['batt']
            o.append(bx(x0, x1, y0, y1, w, 2, '#3B79A8', .22))
        if view == 'side':
            e0, e1 = s['engine']
            if s['nac']:
                pass
            else:
                yc, h = s['props'][0][1], .22 if self.k == 'anka' else .17
                X, Y = self.X, self.Y
                n = 4 if self.k == 'anka' else 2
                o += [rect(X(e0 + .12), Y(yc + h * .62), (e1 - e0 - .12) * U, h * 1.3 * U, 'none', GREY, 1.2, 4, d), path(f'M{f(X(s["props"][0][0]))} {f(Y(yc))} H{f(X(e0 + .12))}', 'none', GREY, 2, d)]
                cw = (e1 - e0 - .3) / n
                for i in range(n):
                    o.append(rect(X(e0 + .22 + i * cw), Y(yc + h * 1.05), cw * .7 * U, h * .5 * U, 'none', GREY, 1, 1.5, d))
            if s['dish']:
                x, y, r = s['dish']
                X, Y, R = self.X, self.Y, r * U
                o += [path(f'M{f(X(x) - R * .8)} {f(Y(y) - R * .62)} Q{f(X(x) + R * .2)} {f(Y(y) + R * .62)} {f(X(x) + R * .96)} {f(Y(y) - R * .2)}', 'none', '#3B79A8', 2.6, d),
                      path(f'M{f(X(x) + R * .12)} {f(Y(y) + R * .12)} V{f(Y(y) + R * .75)} M{f(X(x) - R * .3)} {f(Y(y) + R * .78)} h{f(R * .85)}', 'none', GREY, 1.6, d), path(f'M{f(X(x) + R * .12)} {f(Y(y) + R * .05)} l{f(R * -.02)} {f(R * -.55)}', 'none', GREY, 1.2, d)]
            if s['radar']:
                x, y, r = s['radar']
                o += [path(f'M{f(self.X(x))} {f(self.Y(y + r))} L{f(self.X(x + .06))} {f(self.Y(y - r))}', 'none', '#3B79A8', 4, d), rect(self.X(x - .28), self.Y(y + .1), .26 * U, .2 * U, 'none', GREY, 1, 1, d)]
        elif s['dish']:
            x, y, r = s['dish']
            o.append(circ(*self.P(x, 0), r * U, 'none', '#3B79A8', 1.4, d))
        return o

    # ------------------------------------------------------------------ top
    def top(self):
        s, k, P, T_ = self.s, self.k, self.P, self.T
        W, L = s['wing'], s['tail']
        flat = lambda tab, a, b, u0, u1: [(p[0], p[2]) for p in self.wing_strip(tab, a, b, u0, u1)]
        o = [hc.SVG.format(c=' class="sk-turn"'),
             f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
             '<path class="sk-bg" d="' + ''.join(f'M{x} 0 V340 ' for x in range(50, 1000, 100)) + ''.join(f'M0 {y} H1000 ' for y in (20, 120, 220, 320))
             + '" stroke="#B3BBBE" stroke-width="1.2"></path>', '<path class="sk-bg" d="M0 170 H1000" stroke="#E2B13C" stroke-width="3"></path>',
             f'<defs><linearGradient id="tp{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B9C4CA"></stop><stop offset=".5" stop-color="#FFFFFF"></stop><stop offset="1" stop-color="#B9C4CA"></stop></linearGradient></defs>']
        full = lambda tab: flat(tab, tab[0][0], tab[-1][0], 0, 1)
        sh = ''.join(poly(T_(full(t), g), '#000', 'none', 0) for g in (-1, 1) for t in (W, L)) + path(outline([P(r[0], -r[3]) for r in s['body']], [P(r[0], r[3]) for r in s['body']]), '#000', 'none', 0)
        o.append(f'<g class="sk-bg" transform="translate(9 11)" opacity=".15">{sh}</g>')
        def prop(x, y, z, r, n, spin):
            a, b = [P(p, z - q) for p, q in spin], [P(p, z + q) for p, q in spin]
            cx, cy = P(x, z)
            self.keep('top', [(cx - 4, cy - r * self.tu), (cx + 4, cy - r * self.tu), (cx + 4, cy + r * self.tu), (cx - 4, cy + r * self.tu)])
            return [f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="3" ry="{f(r * self.tu)}" fill="#8E9CA5" fill-opacity=".35"></ellipse>', path(f'M{f(cx)} {f(cy - r * self.tu)} V{f(cy + r * self.tu)}', 'none', DARK, 2.2, ' stroke-linecap="round"'), path(outline(a, b), '#D3DADE', N, .8)]
        low = k == 'tb2'
        def wings():
            q = []
            for g in (-1, 1):
                q += [self.pl('top', T_(full(W), g), WING, N, 1.1), poly(T_(flat(W, *s['flap'], s['chord'], 1), g), SURF, N, .7), poly(T_(flat(W, *s['ail'], s['chord'], 1), g), SURF2, N, .7),
                      poly(T_(flat(W, W[-2][0], W[-1][0], 0, 1), g), ORANGE, N, .8), path('M{} {} L{} {}'.format(*map(f, (*T_([(at(W, .9)[0] - .06, .9)], g)[0], *T_([(at(W, W[-2][0])[0] - .05, W[-2][0])], g)[0]))), 'none', '#8E9CA5', 1.6)]
                if s['wtank']:
                    q.append(poly(T_(flat(W, *s['wtank'], .16, .62), g), '#E2B13C', GREY, .9, f' fill-opacity=".28" {DASH}'))
            return q
        if s['props'][0][2] == 0:
            o += prop(*s['props'][0])
        body = [self.body_top(s['body'], 0, f'url(#tp{k})', 1.3)]
        o += wings() if low or k == 'akinci' else []
        for z, tab in s['booms']:
            o += [self.body_top([(a, b, c, w) for a, b, c, w in tab], g * z, f'url(#tp{k})', .9) for g in (-1, 1)]
        for g in (-1, 1):
            for (z, tab), pr in zip(s['nac'], s['props']):
                o += [self.body_top(tab, g * z, f'url(#tp{k})', 1), *prop(pr[0], pr[1], g * z, *pr[3:])]
        o += body + (wings() if k == 'anka' else [])
        if k == 'anka':      # the high wing's middle is inside the body, whose back covers it
            r = s['body']
            seg = [(x, *at(r, x)) for x in (3.4, 3.7, 4.2, 4.8, 5.1)]
            a, b = [P(q[0], -q[3] * .8) for q in seg], [P(q[0], q[3] * .8) for q in seg]
            o.append(path(outline(a, b), f'url(#tp{k})', '#9AA7AE', .7))
        o += self.inside('top')
        if s['scoop']:
            o.append(self.body_top(s['scoop'], 0, '#D5DCE0', .9))
        for g in (-1, 1):
            o += [self.pl('top', T_(full(L), g), WING if s['fin'] else FIN, N, 1), poly(T_(flat(L, L[0][0] + .05, L[-1][0] - .08, s['tailhinge'], 1), g), SURF if s['fin'] else FIN2, N, .7)]
        if s['fin']:
            xs = [p[0] for p in s['fin']['fin']]
            o += [poly(T_([(max(xs), 0), (2.0, .05), (.86, .05), (.86, -.05), (2.0, -.05)]), FIN, N, .8), poly(T_([(.86, .05), (.3, .03), (.3, -.03), (.86, -.05)]), FIN2, N, .7)]
        for x, a, b in s['blades']:
            if b > a:
                o.append(poly(T_([(x + .12, 0), (x, .05), (x - .16, 0), (x, -.05)]), GREY, N, .7))
        tip = W[-1]
        o += [light(*P(tip[1] - .1, -tip[0]), RED, 2.6), light(*P(tip[1] - .1, tip[0]), GREEN, 2.6),
              f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(700, 26, 4, RED, "none", 0)}<text x="710" y="30">LEFT</text>'
              f'{circ(700, 316, 4, GREEN, "none", 0)}<text x="710" y="320">RIGHT</text></g>',
              text(16, 330, 'dashed: hidden from view', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
        return ''.join(o)

    # ------------------------------------------------------------------ front and rear
    def end(self, rear):
        s, u, E = self.s, self.eu, self.E
        k, v = self.k + ('R' if rear else 'F'), 'rear' if rear else 'front'
        W, L = s['wing'], s['tail']
        o = [hc.SVG.format(c=' class="sk-turn"'), nb.sky(k, 314), '<path class="sk-bg" d="M497 318 V340 M503 318 V340" stroke="#F3F0E8" stroke-width="2"></path>',
             f'<defs><linearGradient id="bd{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="#E6EAEC"></stop><stop offset="1" stop-color="#A9B5BC"></stop></linearGradient>'
             f'<radialGradient id="ball{k}" cx=".4" cy=".32" r=".75"><stop offset="0" stop-color="#8FA0AB"></stop><stop offset=".5" stop-color="#55656F"></stop><stop offset="1" stop-color="#26333C"></stop></radialGradient></defs>']

        def ell(r, z=0, fill=None, st=N, sw=1.3):
            (cx, cy), rx, ry = E([(z, (r[1] + r[2]) / 2)])[0], r[3] * u, (r[1] - r[2]) / 2 * u
            self.keep(v, [(cx - rx, cy - ry * .7), (cx, cy - ry), (cx + rx, cy - ry * .7), (cx + rx, cy + ry * .7), (cx, cy + ry), (cx - rx, cy + ry * .7)])
            return f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill or f"url(#bd{k})"}" stroke="{st}" stroke-width="{sw}"></ellipse>'

        def foil(tab, fill, sw=1.1, a=None, b=None):
            q = []
            for g in (-1, 1):
                rows = [r for r in tab if (a is None or r[0] >= a)]
                up, dn = [(r[0], r[3] + max(r[4], .02)) for r in rows], [(r[0], r[3] - max(r[4], .02) * .55) for r in rows]
                q.append(self.pl(v, E(up + dn[::-1], g), fill, N, sw))
            return q

        def tail():
            if s['fin']:
                F = s['fin']
                return [*foil(L, SURF if rear else WING, 1), self.pl(v, E([(-.06, 1.95), (-.035, 4.1), (.035, 4.1), (.06, 1.95)]), FIN2 if rear else FIN, N, 1)]
            q = foil(L, FIN2 if rear else FIN, 1.1)
            hi = max(L, key=lambda r: r[3])
            for g in ((-1, 1) if hi[0] else (1,)):
                (x, y), = E([(hi[0], hi[3])], g)
                q.append(circ(x, y, 3, ORANGE, N, .8))
            return q

        def prop(x, y, z, r, n, spin, g):
            (cx, cy), R = E([(z, y)], g)[0], r * u
            one = f'M-{f(R * .05)} -{f(R * .16)} C-{f(R * .11)} -{f(R * .4)} -{f(R * .1)} -{f(R * .7)} -{f(R * .05)} -{f(R * .94)} Q0 -{f(R * 1.02)} {f(R * .05)} -{f(R * .94)} C{f(R * .08)} -{f(R * .7)} {f(R * .08)} -{f(R * .4)} {f(R * .05)} -{f(R * .16)} Z'
            bl = ''.join(f'<g transform="translate({f(cx)} {f(cy)}) rotate({f(i * 360 / n + (90 if n == 2 else 18))})">' + path(one, DARK, N, .7) + path(f'M-{f(R * .075)} -{f(R * .86)} L-{f(R * .05)} -{f(R * .94)} Q0 -{f(R * 1.02)} {f(R * .05)} -{f(R * .94)} L{f(R * .066)} -{f(R * .86)} Z', '#E2E6E3', 'none', 0) + '</g>' for i in range(n))
            self.keep(v, [(cx + R * math.cos(i * math.pi / 5), cy + R * math.sin(i * math.pi / 5)) for i in range(10)])
            cc = '' if rear else ' ccw'
            return [f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(R)}" fill="#8E9CA5" fill-opacity=".14"></circle><g class="sk-prop{cc}" style="transform-origin: {f(cx)}px {f(cy)}px">{bl}</g>', circ(cx, cy, max(q[1] for q in spin) * u, '#D3DADE', N, 1), circ(cx, cy, 2, '#FFFFFF', 'none', 0)]

        def gear():
            q = []
            for g_ in s['gear']:
                x, z, r, w, (tx, ty, tz) = g_['x'], g_['z'], g_['r'], g_['w'], g_['top']
                for g in ((-1, 1) if z else (1,)):
                    (ax, ay), (bx, by) = E([(tz, ty), (z, r)], g)
                    q += [path(f'M{f(ax)} {f(ay)} L{f(bx)} {f(by)}', 'none', N, .085 * u + 1.8, ' stroke-linecap="round"'), path(f'M{f(ax)} {f(ay)} L{f(bx)} {f(by)}', 'none', LIP, .085 * u, ' stroke-linecap="round"'),
                          rect(bx - w * u / 2, by - r * u, w * u, 2 * r * u, DARK, N, 1, w * u * .32)]
                    self.keep(v, [(bx - w * u / 2, by - r * u), (bx + w * u / 2, by - r * u), (bx + w * u / 2, by + r * u), (bx - w * u / 2, by + r * u)])
            return q

        def ball():
            x, y, r, tp = s['ball']
            (cx, cy), R = E([(0, y)])[0], r * u
            self.keep(v, [(cx - R, cy - R), (cx + R, cy - R), (cx + R, cy + R), (cx - R, cy + R)])
            q = [circ(cx, cy, R, f'url(#ball{k})', N, 1.1)]
            return q if rear else q + [circ(cx - R * .3, cy + R * .12, R * .36, '#16242E', '#B9C6CD', .9), circ(cx - R * .36, cy + R * .04, R * .12, '#7FB2CC', 'none', 0), circ(cx + R * .42, cy + R * .14, R * .22, '#6B3A2A', '#B9C6CD', .8)]

        big = max(s['body'], key=lambda r: r[1] - r[2])
        rings = [ell(r, 0, 'none', '#B9C3C8', .9) for r in (s['body'][:6] if rear else s['body'][-6:-1]) if r is not big][:4]
        extra = ([ell(s['scoop'][-2])] if s['scoop'] else [])
        if s['scoop'] and not rear:
            r = s['scoop'][-1]
            extra.append(ell((r[0], r[1] - .04, max(r[2], at(s['body'], r[0])[0] - .02), r[3] * .8), 0, DARK, '#E2E7EA', 1.2))
        bel = [ell((0, 1.0, .72, .32), 0, MATT)] if s['belly'] else []
        nac = lambda: [e for g in (-1, 1) for (z, tab), pr in zip(s['nac'], s['props']) for e in
                       (([] if not rear else prop(*pr, g)) + [ell(tab[3], g * z)] + ([] if rear else [ell((0, 1.72, 1.52, .13), g * z, DARK, '#E2E7EA', 1.6), *prop(*pr, g)]))]
        boom = lambda: [ell(tab[2], g * z) for z, tab in s['booms'] for g in (-1, 1)]
        pus = prop(*s['props'][0], 1) if s['props'][0][2] == 0 else []
        surf = []
        if rear:
            for a, b, c in ((*s['flap'], SURF), (*s['ail'], SURF2)):
                for g in (-1, 1):
                    zs = [a] + [r[0] for r in W if a < r[0] < b] + [b]
                    surf.append(poly(E([(z, at(W, z)[2] + .01) for z in zs] + [(z, at(W, z)[2] - max(.03, at(W, z)[3] * .5)) for z in zs[::-1]], g), c, N, .7))
        wing = foil(W, WING, 1.2) + surf
        body = [ell(big)] + rings
        if rear:
            o += ball() + bel + gear() + nac() + wing + body + extra + boom() + tail() + pus
        else:
            o += pus + tail() + boom() + extra + (wing + body if k.startswith('tb2') or True else []) + nac() + bel + gear() + ball()
        tip = W[-1]
        (lx, ly), (rx, ry) = E([(tip[0], tip[3])], -1)[0], E([(tip[0], tip[3])])[0]
        o += [light(lx, ly, RED if rear else GREEN, 3), light(rx, ry, GREEN if rear else RED, 3), sides(300, 700, rear),
              badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
        return ''.join(o)


MATT = '#4A5A66'


# ====================================================================== the parts
# key: name, text. {…} are filled in for each aircraft by its own texts below.
COMMON = dict(
    ball=('Camera turret', 'A ball that turns in every direction and stays steady while the aircraft moves. Inside are a daylight camera, a heat camera that also sees in the dark, and a laser that measures how far away something is.'),
    fus=('Body (fuselage)', 'A light shell of carbon fibre. There is no cockpit, no window and no door for people, so all the room is used for fuel and equipment.'),
    comp=('Flight computers', 'The computers that fly the aircraft. They read the sensors many times a second and move the control surfaces. {comp}'),
    dish=('Satellite antenna', 'A dish under the bulge of the nose. It turns to keep pointing at a satellite, so the crew on the ground can stay in touch when the aircraft is far beyond the horizon. The skin above it lets radio waves pass.'),
    tank=('Fuel tank', 'The fuel sits in the middle of the aircraft, close to the wing, so the balance hardly changes as it is used up. {tank}'),
    wing=('Wing', 'Very long and narrow, like the wing of a glider. It makes the lift with little drag, which is why the aircraft can stay up for so many hours. {wing}'),
    flap=('Flaps', NBT[23]),
    ail=('Ailerons', NBT[24]),
    pitot=('Pitot tube', 'A small tube that feels the oncoming air. The computers work out the speed from it. It is heated, so ice cannot block it.'),
    ant=('Data link antennas', 'Small blades that send the pictures down to the crew on the ground and receive their orders. This radio link works as long as nothing stands in between{link}.'),
    ngear=('Nose landing gear', 'The front wheel, which steers the aircraft on the ground. {ngear}'),
    mgear=('Main landing gear', 'The two wheels that carry most of the weight on the ground and hold the brakes. The legs stand wide apart, so the long wings do not tip to one side. {mgear}'),
    light=('Navigation lights', 'Green on the right wingtip and red on the left, as on every aircraft. Other pilots can see at night which way it is flying.'),
)

TEXT = {
    'anka': dict(
        order=['ball', 'pitot', 'comp', 'dish', 'batt', 'fus', 'ngear', 'belly', 'tank', 'wing', 'flap', 'ail', 'light', 'mgear', 'ant', 'scoop', 'eng', 'prop', 'tail', 'rudv'],
        fill=dict(comp='There are two sets, so one can take over if the other fails.', tank='Full, it lasts up to 30 hours.', wing='It is 17.5 m from tip to tip, twice as long as the aircraft itself. Its front edge can be cleared of ice.',
                  link=', up to about 250 km away', ngear='It folds up after take-off, out of the way of the camera.', mgear='They fold up in flight, which also cuts the drag.'),
        batt=('Batteries', 'If the generator on the engine stops, these take over and keep the computers, the radio and the controls working, so the aircraft can still come home.'),
        belly=('Ground radar', 'A radar under a smooth cover. It draws a picture of the ground with radio waves, so it can see through cloud, smoke and darkness.'),
        scoop=('Air intake', 'An opening on the back, between the two halves of the tail. It leads air to the engine in the tail, to burn the fuel and to cool the engine.'),
        eng=('Engine', 'A piston engine of about 170 hp that burns diesel or jet fuel. It is a cousin of the engine in a diesel car, and it uses very little fuel. A turbocharger helps it breathe in the thin air high up.'),
        prop=('Pusher propeller', 'Three blades at the very back that push the aircraft instead of pulling it. The nose is left free for the cameras and the antennas.'),
        tail=('V-tail', 'Two surfaces in the shape of a V do the work of three: the fin and both halves of the tailplane. There is less surface in the air, so there is less drag.'),
        rudv=('Ruddervators', 'The hinged back edges of the V-tail. Moved the same way, they raise or lower the nose, like elevators. Moved opposite ways, they swing the nose left or right, like a rudder.')),
    'tb2': dict(
        order=['pitot', 'comp', 'ball', 'ngear', 'batt', 'fus', 'tank', 'wing', 'flap', 'ail', 'light', 'mgear', 'ant', 'scoop', 'eng', 'prop', 'boom', 'tail', 'rudv', 'tcam'],
        fill=dict(comp='There are three, and they check each other: if one gives a different answer, the other two outvote it. They can taxi, take off, land and park without help.', tank='It is petrol, about 300 litres, in flexible bags inside the body.',
                  wing='It is 12 m from tip to tip, and it runs smoothly into the body.', link='', ngear='', mgear=''),
        batt=('Batteries', 'Lithium-ion batteries, the same kind as in a phone or an electric car. Three generators make the electricity; if they stop, the batteries keep the computers and the controls working.'),
        scoop=('Engine cover', 'The hump on the back is part of the cover over the engine. Air goes in here to keep the engine cool.'),
        eng=('Engine', 'A piston engine of about 100 hp, no stronger than the engine of a small car. It burns petrol and sits at the back of the body.'),
        prop=('Pusher propeller', 'Two blades between the tail booms that push the aircraft forward. The angle of the blades can change, like the gears of a bicycle: one angle for take-off, another for cruising.'),
        boom=('Tail booms', 'Two thin beams that run back from the wing and carry the tail. They leave room in the middle for the propeller.'),
        tail=('Inverted V-tail', 'Two surfaces that lean together and meet at the top. They do the work of a fin and a tailplane, and they tie the two booms together, which makes the tail stiff.'),
        rudv=('Ruddervators', 'The hinged back edges of the tail. Moved together, they raise or lower the nose. Moved opposite ways, they swing the nose left or right.'),
        tcam=('Tail camera', 'A small heated camera at the top of the tail. It looks forward over the whole aircraft, so the crew on the ground can see what a pilot on board would see.')),
    'akinci': dict(
        order=['radar', 'pitot', 'comp', 'ngear', 'ball', 'dish', 'fus', 'wing', 'tip', 'flap', 'ail', 'light', 'tank', 'eng', 'intake', 'exh', 'prop', 'mgear', 'ant', 'fin', 'rud', 'stab', 'elev'],
        fill=dict(comp='There are three, and they check each other: if one gives a different answer, the other two outvote it.', tank='More fuel is inside the wings. Together they last for more than 20 hours.', wing='It is 20 m from tip to tip. It rises from the body to the engines, which keeps the propellers clear of the ground.',
                  link='. Beyond the horizon, the satellite antenna takes over', ngear='It folds into the body after take-off.', mgear='They fold away in flight.'),
        radar=('Nose radar', 'A flat radar with hundreds of small antennas behind the nose cone. It steers its beam without moving. It can warn of bad weather ahead and draw a picture of the ground through cloud.'),
        tip=('Upswept wingtips', 'The ends of the wing curve upwards. They weaken the whirl of air that forms at the tips, so less energy is wasted.'),
        eng=('Turboprop engines', 'Two small gas turbines, one on each wing, each turning a propeller. There are versions with 450, 750 or 850 hp for each engine. If one stops, the other can keep the aircraft flying.'),
        intake=('Air intakes', 'Openings under the spinners. The air for the engines goes in here.'),
        exh=('Exhausts', 'The hot gas from each turbine leaves through a short pipe on the side of the engine cover.'),
        prop=('Propellers', 'Five blades on each side that pull the aircraft forward. The computers change the angle of the blades to suit the speed.'),
        fin=('Vertical stabiliser (fin)', NBT[29]), rud=('Rudder', 'The hinged back part of the fin. It swings the nose left or right, and it keeps the aircraft straight if one engine stops.'),
        stab=('Horizontal stabiliser', 'The small wing at the tail. It keeps the nose from pitching up and down by itself.'),
        elev=('Elevators', 'Hinged surfaces on the back of the horizontal stabiliser. They move up to raise the nose and down to lower it.')),
}


def boxes(k):
    """Where each part is in each view: {view: {part: (a0, a1, b0, b1)}} in metres; a trailing True puts the balloon inside."""
    s, W, L = SPEC[k], SPEC[k]['wing'], SPEC[k]['tail']
    B = {'side': {}, 'top': {}, 'front': {}, 'rear': {}}
    body = lambda x: at(s['body'], x)
    span = s['span'] / 2
    def put(p, side=None, top=None, front=None, rear=None):
        for v, b in (('side', side), ('top', top), ('front', front), ('rear', rear)):
            if b:
                B[v][p] = b
    x, y, r, tp = s['ball']
    put('ball', (x - r, x + r, y - r, y + r), None, (-r, r, y - r, y + r))
    fx = {'anka': (2.3, 3.3), 'tb2': (5.42, 5.95), 'akinci': (2.6, 4.2)}[k]
    m = body(sum(fx) / 2)
    put('fus', (*fx, m[1] + .1, m[0] - .1, True), {'anka': (2.2, 3.3, -.3, .3), 'tb2': (5.4, 5.9, -.15, .15), 'akinci': (2.4, 4.4, -.35, .35)}[k])
    a = s['avionics']
    put('comp', (a[0], a[1], a[2], a[3]), (a[0], a[1], -a[4], a[4]))
    a = s['tank']
    put('tank', (a[0], a[1], a[2], a[3], True), (a[0], a[1], -a[4], a[4]))
    if s['batt']:
        a = s['batt']
        put('batt', (a[0], a[1], a[2], a[3]), (a[0], a[1], -a[4], a[4]))
    if s['dish']:
        x, y, r = s['dish']
        put('dish', (x - r, x + r, y - r * .8, y + r * .6), (x - r, x + r, -r, r))
    z0 = {'anka': .47, 'tb2': .85, 'akinci': 2.4}[k]
    le, te, wy, t = at(W, z0)
    put('wing', (te + .1, le - .02, wy - t * .6, wy + t), None, (span * .42, span * .5, at(W, span * .46)[2] - .1, at(W, span * .46)[2] + .1), (span * .5, span * .58, at(W, span * .5)[2] - .1, at(W, span * .5)[2] + .1))
    zz = {'anka': (4.6, 6.4), 'tb2': (2.4, 3.6), 'akinci': (6.2, 8.2)}[k]
    q = at(W, sum(zz) / 2)
    B['top']['wing'] = (lerp(q[0], q[1], .65), q[0], -zz[1], -zz[0])
    for p in ('flap', 'ail'):
        a, b = s[p]
        q0, q1 = at(W, a), at(W, b)
        put(p, None, (min(q0[1], q1[1]), lerp(q0[0], q0[1], s['chord']), a, b), None, (lerp(a, b, .2), lerp(a, b, .8), min(q0[2], q1[2]) - .07, max(q0[2], q1[2]) + .05))
    tip = W[-1]
    put('light', (tip[1] - .12, tip[1] + .08, tip[3] - .08, tip[3] + .08), (tip[1] - .3, tip[1] + .1, span - .25, span + .1), (span - .12, span + .1, tip[3] - .12, tip[3] + .12), (-span - .1, -span + .12, tip[3] - .12, tip[3] + .12))
    for p, g in zip(('ngear', 'mgear'), s['gear']):
        z, r, w = g['z'], g['r'], g['w']
        put(p, (g['x'] - r, g['x'] + r, 0, 2 * r + .12), None, (z - .12, z + .12, 0, 2 * r + .1), (z - .12, z + .12, 0, 2 * r + .1) if z else None)
    x, a, b = s['blades'][0]
    put('ant', (x - .2, x + .1, min(a, b), max(a, b)), (x - .16, x + .12, -.08, .08))
    if s['pitot']:
        x, y, z = s['pitot']
        put('pitot', (x, x + .36, y - .1, y + .04))
    else:
        a, b, y = s['probe']
        put('pitot', (a, b, y - .04, y + .04), (a - .05, b, -.06, .06))
    if s['scoop']:
        q = s['scoop']
        put('scoop', (q[1][0], q[-1][0] + .05, q[2][2], q[2][1]), (q[1][0], q[-1][0], -.13, .13), (-.15, .15, q[-1][2], q[-2][1]))
    if s['belly']:
        put('belly', (5.1, 6.5, .72, .95), None, (.12, .32, .74, .94))
    P = s['props'][0]
    if not s['nac']:
        e = s['engine']
        put('eng', (e[0] + .1, e[1], P[1] - .16, P[1] + .22), (e[0], e[1], -.18, .18))
        put('prop', (P[0] - .1, P[0] + .08, P[1] - P[3], P[1] + P[3]), (P[0] - .08, P[0] + .08, -P[3], P[3]), None, (-P[3] * .7, P[3] * .7, P[1] - P[3] * .7, P[1] + P[3] * .7))
    else:
        z = P[2]
        put('eng', (6.0, 7.35, 1.95, 2.3), (5.6, 7.9, z - .3, z + .3), None, (-z - .3, -z + .3, 1.6, 2.35))
        put('prop', (P[0] - .1, P[0] + .1, P[1] - P[3], P[1] + P[3]), (P[0] - .1, P[0] + .1, -z - P[3], -z + P[3]), (z - .8, z + .8, P[1] - .8, P[1] + .8))
        put('intake', (7.75, 8.1, 1.5, 1.74), None, (-z - .13, -z + .13, 1.52, 1.72))
        put('exh', (7.3, 7.64, 1.7, 1.9))
        x, y, r = s['radar']
        put('radar', (x - .1, x + .2, y - r, y + r), (11.1, 11.7, -.25, .25))
        put('tip', (5.6, 6.3, 2.52, 2.78), (5.5, 6.15, -span, -span + .35), (-span, -span + .6, 2.3, 2.75), (span - .6, span, 2.3, 2.75))
    if s['booms']:
        z = s['booms'][0][0]
        put('boom', (.55, 1.35, .85, .98), (1.2, 2.5, z - .08, z + .08), None, (z - .09, z + .09, .84, 1.0))
        x, y = s['tailcam']
        put('tcam', (x - .03, x + .13, y - .06, y + .03), (x - .05, x + .15, -.06, .06), (-.08, .08, y - .08, y + .08))
    if s['fin']:
        put('fin', (.95, 1.9, 2.3, 3.7, True), (.9, 2.4, -.06, .06), (-.08, .08, 2.8, 4.0))
        put('rud', (.36, .82, 2.1, 3.9), (.32, .84, -.05, .05), None, (-.08, .08, 2.7, 4.0))
        a, b = at(L, 1.6), at(L, 2.4)
        put('stab', (lerp(L[0][1], L[0][2], .6), L[0][1], 1.62, 1.8), (1.1, 1.65, -2.3, -.6), (-2.4, -1.4, 1.55, 1.72))
        put('elev', (.64, 1.0, 1.62, 1.78), (.62, 1.0, .4, 2.3), None, (1.0, 2.3, 1.58, 1.72))
    else:
        lo, hi = min(r[3] for r in L), max(r[3] for r in L)
        za, zb = (.7, 1.3) if k == 'anka' else (.2, .55)
        yy = sorted((at(L, za)[2], at(L, zb)[2]))
        if k == 'anka':
            put('tail', (1.2, 1.65, 2.2, 3.0), (1.15, 1.7, -1.3, -.5), (za, zb, *yy), (-zb, -za, *yy))
            put('rudv', (.8, 1.2, 2.1, 3.1), (.75, 1.15, .4, 1.4), None, (za, zb, *yy))
        else:
            put('tail', (.35, .85, 1.1, 2.0, True), (.3, .85, -.7, -.15), (za, zb, *yy), (-zb, -za, *yy))
            put('rudv', (.08, .3, 1.15, 2.05), (.05, .32, .15, .7), None, (za, zb, *yy))
    return B


def place(d, view, rows):
    """Put each balloon where it stands clear: off the aircraft, away from the others, with leaders that do not cross."""
    import random
    shapes = d.shapes[view]
    inside = lambda p, q: sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(q, q[1:] + q[:1])) % 2
    def dist(p, a, b):
        l = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
        u = max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / l)) if l else 0
        return math.hypot(p[0] - a[0] - u * (b[0] - a[0]), p[1] - a[1] - u * (b[1] - a[1]))
    side = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    cross = lambda a, b, c, e: side(a, b, c) * side(a, b, e) < 0 and side(c, e, a) * side(c, e, b) < 0
    solid = lambda p: any(inside(p, q) or any(dist(p, a, b) < 15 for a, b in zip(q, q[1:] + q[:1])) for q in shapes)
    free = {}
    for x in range(20, 984, 11):
        for y in range(18 if view != 'top' else 20, 300 if view != 'top' else 324, 11):
            if (x < 268 and y < 76 and view != 'side') or (view == 'top' and ((690 < x < 780 and (y < 46 or y > 296)) or (x < 190 and y > 306))):
                continue
            if not solid((x, y)):
                free[(x, y)] = 1
    gap = 36
    out = {n: b for n, _, b, i in rows if i}
    todo = [(n, b) for n, _, b, i in rows if not i]
    cand = {}
    for n, (x, y, w, h) in todo:
        to = (x + w / 2, y + h / 2)
        cand[n] = (to, sorted((math.hypot(p[0] - to[0], p[1] - to[1]), p) for p in free if 24 < math.hypot(p[0] - to[0], p[1] - to[1]) < 230)[:260])
    fixed = [(b[0] + b[2] / 2, b[1] + b[3] / 2) for b in out.values()]
    best, rng = None, random.Random(7)
    for t in range(260):
        order = [n for n, _ in todo]
        rng.shuffle(order)
        put, cost = {}, 0
        for n in order:
            to, cs = cand[n]
            pick = None
            for dd, p in cs:
                if pick and dd >= pick[0]:
                    break
                if any(math.hypot(p[0] - q[0], p[1] - q[1]) < gap for q in fixed + [v[0] for v in put.values()]):
                    continue
                c = dd
                for q, tq in put.values():
                    c += 400 * cross(p, to, q, tq) + 200 * (dist(q, p, to) < 15) + 200 * (dist(p, q, tq) < 15)
                c += 200 * sum(dist(q, p, to) < 15 for q in fixed)
                if not pick or c < pick[0]:
                    pick = (c, p)
            if not pick:
                cost += 5000
                continue
            put[n] = (pick[1], to)
            cost += pick[0]
        if best is None or cost < best[0]:
            best = (cost, put)
    if best[0] > 5000:
        print(d.k, view, 'balloons without room')
    return {n: (p, to) for n, (p, to) in best[1].items()}


def parts_views(k):
    """PARTS and VIEWS in the shape the other generators use, with the balloons placed."""
    d, T_ = Draw(k), TEXT[k]
    d.side(), d.top(), d.end(False), d.end(True)
    name = {p: (T_[p] if p in T_ else COMMON[p]) for p in T_['order']}
    txt = {p: re.sub(r' +', ' ', t.format(**T_['fill']) if '{' in t else t).strip() for p, (_, t) in name.items()}
    num = {p: i + 1 for i, p in enumerate(T_['order'])}
    px = {'side': (d.X, d.Y), 'top': (lambda x: d.P(x, 0)[0], lambda z: d.P(0, z)[1]), 'front': (lambda z: 500 + d.eu * z, lambda y: 314 - d.eu * y)}
    px['rear'] = px['front']
    res = {}
    for v, bs in boxes(k).items():
        fx, fy = px[v]
        rows = []
        for p, b in bs.items():
            xs, ys = sorted((fx(b[0]), fx(b[1]))), sorted((fy(b[2]), fy(b[3])))
            w, h = max(16, xs[1] - xs[0]), max(16, ys[1] - ys[0])
            rows.append((num[p], p, (round(sum(xs) / 2 - w / 2), round(sum(ys) / 2 - h / 2), round(w), round(h)), len(b) > 4))
        at_ = place(d, v, rows)
        res[v] = {n: (*b, (round(b[0] + b[2] / 2), round(b[1] + b[3] / 2)) if i else tuple(map(round, at_[n][0])), None if i else tuple(map(round, at_[n][1]))) for n, p, b, i in rows}
    PARTS = [(num[p], name[p][0], txt[p], res['side'].get(num[p])) for p in T_['order']]
    VIEWS = {v: [(n, *r, None) for n, r in sorted(res[v].items())] for v in ('top', 'front', 'rear')}
    return d, num, PARTS, VIEWS


# ====================================================================== glossary and pages
TERMS = {
    'anka': [
        ('v-tail', 'Wings and controls', 'V-tail', 'A tail with two slanted surfaces instead of a fin and a tailplane. Their hinged parts move together to pitch and in opposite ways to yaw.', ['anka', 'side', 'tail'], ['V-tail']),
        ('ruddervator', 'Wings and controls', 'Ruddervator', 'A control surface on a V-tail that works as a rudder and an elevator at the same time.', ['anka', 'side', 'rudv'], ['ruddervators', 'ruddervator']),
        ('satellite-link', 'Systems', 'Satellite link', 'A radio connection that goes up to a satellite and down again, so it also works far beyond the horizon.', ['anka', 'side', 'dish'], ['satellite link']),
        ('endurance', 'Size and speed', 'Endurance', 'How long an aircraft can stay in the air without refuelling. Range is how far it can go.', ['anka', 'side', 'tank'], ['endurance']),
    ],
    'tb2': [
        ('pusher-propeller', 'Engines', 'Pusher propeller', 'A propeller behind the engine that pushes the aircraft. Most propellers are in front and pull.', ['tb2', 'side', 'prop'], ['pusher propeller', 'pusher propellers']),
        ('tail-boom', 'Airframe', 'Tail booms', 'Long, thin beams that carry the tail when the body itself is short.', ['tb2', 'side', 'boom'], ['tail booms', 'tail boom']),
        ('ground-control-station', 'Airport and safety', 'Ground control station', 'The room or cabin on the ground with the screens and controls from which a crew flies an aircraft without a pilot on board.', None, ['ground control station']),
    ],
    'akinci': [],
}

PAGE = {
    'anka': ('V-tail drone', 'V-tail drone: ANKA', 8.6,
             'ANKA is a large drone made in Türkiye by Turkish Aerospace (TUSAŞ), named after a mythical bird, the phoenix. Nobody sits on board: a crew flies it from a ground control station, and it can take off and land by itself. It can stay in the air for more than a day to watch the land and the sea. Armed forces use it, and it can also carry weapons; it is drawn here without them.',
             [['Length', '8.6 m'], ['Wingspan', '17.5 m'], ['Height', '3.25 m'], ['Crew', 'nobody on board; a crew on the ground'], ['Engine', 'one piston engine, about 170 hp'], ['Top speed', 'about 217 km/h'],
              ['Stays in the air for', 'up to 30 hours'], ['Highest altitude', 'about 9,100 m'], ['Radio range', 'more than 250 km; more than 2,500 km by satellite'], ['MTOW', '1.7 t'], ['First flight', '30 December 2010']]),
    'tb2': ('Twin-boom drone', 'Twin-boom drone: Bayraktar TB2', 6.4,
            'Bayraktar TB2 is a drone made in Türkiye by Baykar. It weighs less than a small car, yet its wings are 12 m wide, and it once stayed in the air for 27 hours and 3 minutes. A crew flies it from a ground control station. Armed forces in many countries use it, and it can also carry weapons; it is drawn here without them. After the earthquakes of 2023 in Türkiye, these drones helped the rescue teams to see where help was needed.',
            [['Length', '6.4 m'], ['Wingspan', '12 m'], ['Height', '2.2 m'], ['Crew', 'nobody on board; a crew on the ground'], ['Engine', 'one piston engine, about 100 hp'], ['Cruise speed', 'about 167 km/h'], ['Top speed', 'about 204 km/h'],
             ['Stays in the air for', 'more than 18 hours'], ['Highest altitude', 'about 6,100 m'], ['MTOW', '700 kg'], ['First flight', '2014']]),
    'akinci': ('Twin-engine drone', 'Twin-engine drone: Bayraktar AKINCI', 12.2,
               'Bayraktar AKINCI is one of the largest drones made in Türkiye, built by Baykar. Two turboprop engines carry it higher than most airliners fly, and it has reached 13,752 m. A crew flies it from a ground control station, by radio or by satellite link. Armed forces use it, and it can also carry weapons; it is drawn here without them.',
               [['Length', '12.2 m'], ['Wingspan', '20 m'], ['Height', '4.1 m'], ['Crew', 'nobody on board; a crew on the ground'], ['Engines', 'two turboprops, 450 to 850 hp each'], ['Cruise speed', 'about 278 km/h'], ['Top speed', 'about 444 km/h'],
                ['Stays in the air for', 'more than 20 hours'], ['Range', 'about 6,000 km'], ['Highest altitude', 'about 12,200 m'], ['MTOW', '6 t'], ['First flight', '6 December 2019']]),
}


def main():
    model = {}
    for k in SPEC:
        d, num, PARTS, VIEWS = parts_views(k)
        label, title, length, intro, facts = PAGE[k]
        terms = [(*t[:4], [t[4][0], t[4][1], num[t[4][2]]] if t[4] else None, t[5]) for t in TERMS[k]]
        desc = {n: p for n, _, p, _ in PARTS}
        bj.run(k, d.side, d.end, d.top, lambda: bj.hc_entry(k, 'uav', label, title, 'Large drones', intro, facts, PARTS, VIEWS, desc), PARTS, VIEWS, terms, length)
        pts = [p for q in d.shapes['side'] for p in q]
        print('   BOX', k, [round(min(p[0] for p in pts)), round(min(p[1] for p in pts)), round(max(p[0] for p in pts)), GROUND])
        model[k] = dict(SPEC[k], p=num)
    P = os.path.join(HERE, '..', 'models', 'model3d.js')
    s = open(P, encoding='utf-8').read()
    js = ',\n'.join(f'    {k}: ' + json.dumps(v, separators=(',', ':')) for k, v in model.items())
    s = re.sub(r'(/\*uav\*/).*?(/\*end uav\*/)', lambda m: m.group(1) + '{\n' + js + ' }' + m.group(2), s, flags=re.S)
    open(P, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    main()
