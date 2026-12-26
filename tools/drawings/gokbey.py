"""Utility helicopter (SHIPS entry 'gokbey', group 'rotor'): side, top, front and rear views, its parts and its text.

    python3 tools/drawings/gokbey.py

Writes the four drawings, the SHIPS entry and its length between markers in the design file, as the other aircraft
generators do (through bizjet.py's run() and helicopter.py's installer).

The aircraft is the T625 GÖKBEY of Turkish Aerospace, drawn for this site from its published size (15.87 m long with
the rotors turning, main rotor 13.20 m) and its general shape: a schematic, not traced, with no livery or markings. The
body is the one of the helicopter in Let's fly! (fly.js, HE): the tables below are in metres from the main rotor's axis,
x forward, y up, z to the right. Side, front and rear views: 54 units to the metre, the ground at y = 316; top view:
23.5 units to the metre. The 3D model (gokbey() in model3d.js) uses the same table and the side view's units.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrowbody as nb  # noqa: E402
import bizjet as bj  # noqa: E402
import helicopter as hc  # noqa: E402
from narrowbody import (f, path, poly, rect, circ, text, light, badge, sides,  # noqa: E402
                        N, INK, GREY, LG, DARK, SKIN, SKIN2, WING, LIP, FIN, FIN2,
                        RED, GREEN, WHITE, ORANGE, CONCRETE, DASH)

KEY = 'gokbey'
SVG = hc.SVG
BLUR, CREAM, PIPE, BLADE, YEL = '#8E9CA5', '#E2B13C', '#8A9197', '#3A444C', '#E2B33C'
PI = math.pi

# the body: x, top, bottom, half width; its sections are a little squarer than an ellipse
ST = [(-7.5, .84, .52, .1), (-7.2, .86, .46, .17), (-6.2, .88, .34, .24), (-5, .92, .16, .32), (-4, .98, -.12, .45), (-3.2, 1.05, -.5, .68), (-2.5, 1.12, -.88, .94),
      (-1.8, 1.18, -1.12, 1.12), (-1, 1.2, -1.22, 1.2), (1.4, 1.2, -1.25, 1.2), (2.2, 1.14, -1.24, 1.18), (2.9, .98, -1.2, 1.12), (3.5, .7, -1.13, 1.01), (4.1, .3, -1.03, .84),
      (4.6, -.04, -.93, .62), (4.95, -.26, -.82, .38), (5.12, -.4, -.7, .18), (5.18, -.5, -.6, .05)]
# the engines' housing on the roof: x, top, half width
COW = [(-3.7, 1.04, .2), (-3.3, 1.2, .42), (-2.6, 1.46, .72), (-1.7, 1.72, .92), (-.6, 1.84, .98), (.5, 1.82, .95), (1.2, 1.66, .86), (1.8, 1.42, .66), (2.15, 1.24, .4), (2.28, 1.14, .15)]
# the windows in the side view, corners: front bottom, front top, back top, back bottom
PILOT = [(3.36, -.28), (2.66, .56), (2.18, .72), (2.18, -.28)]
CABW = [[(1.62, -.2), (1.62, .74), (.76, .75), (.76, -.2)], [(.44, -.2), (.44, .75), (-.42, .75), (-.42, -.2)], [(-.92, -.2), (-.92, .74), (-1.74, .7), (-1.74, -.16)]]
FEET = [(4.5, -.66), (4.42, -.42), (3.82, -.42), (3.86, -.72)]
FINP = [(-6.35, .5), (-6.62, .85), (-7.1, 1.4), (-7.62, 2), (-7.98, 2.42), (-8.14, 2.5), (-8.74, 2.5), (-8.72, 2.42), (-8.48, 2), (-8.12, 1.4), (-7.72, .8), (-7.5, .56)]
# where the lighter upper colour meets the grey belly
BELLY = [(-7.6, .56), (-5.4, .42), (-4, .1), (-3, -.36), (-2, -.58), (0, -.58)]
HUB, TAIL, R, RT = (0, 2.24), (-7.95, 1.75, .42), 6.6, 1.3


def row(T, x):
    """A smooth line through a table's rows, without overshooting (the same as smoothRow in fly.js)."""
    i = 1
    while i < len(T) - 1 and T[i][0] < x:
        i += 1
    a, b, p, n = T[i - 1], T[i], T[max(0, i - 2)], T[min(len(T) - 1, i + 1)]
    h = b[0] - a[0]
    u = max(0, min(1, (x - a[0]) / h))
    out = []
    for k in range(1, len(a)):
        s = (b[k] - a[k]) / h
        lim = lambda m: math.copysign(min(abs(m), 3 * abs(s)), s) if s else 0
        sa = s if a is p else lim(((a[k] - p[k]) / (a[0] - p[0]) + s) / 2)
        sb = s if b is n else lim(((n[k] - b[k]) / (n[0] - b[0]) + s) / 2)
        out.append((2 * u ** 3 - 3 * u * u + 1) * a[k] + (u ** 3 - 2 * u * u + u) * h * sa + (3 * u * u - 2 * u ** 3) * b[k] + (u ** 3 - u * u) * h * sb)
    return out


pw = lambda v: math.copysign(abs(v) ** .86, v)


def skin(x, a):
    """A point on the body: x and the angle round it (0 on the right side, pi / 2 on top)."""
    t, b, w = row(ST, x)
    return x, (t + b) / 2 + (t - b) / 2 * pw(math.sin(a)), w * pw(math.cos(a))


def ang(x, y):
    t, b, w = row(ST, x)
    v = max(-1, min(1, (y - (t + b) / 2) / ((t - b) / 2)))
    return math.asin(math.copysign(abs(v) ** (1 / .86), v))


BL = [(x, row(BELLY, x)[0]) for x in [-7.6 + .2 * i for i in range(39)]]
U, X0, Y0 = 54, 572, 221.5
S = lambda x, y: (round(X0 + U * x, 1), round(Y0 - U * y, 1))            # side view
SP = lambda pts: [S(x, y) for x, y in pts]
B = lambda x0, x1, y0, y1: (round(X0 + U * x0), round(Y0 - U * y1), round(U * (x1 - x0)), round(U * (y1 - y0)))
steps = lambda a, b, n: [a + (b - a) * i / n for i in range(n + 1)]
d_ = lambda pts, close=True: 'M' + ' L'.join(f'{f(x)} {f(y)}' for x, y in pts) + (' Z' if close else '')


def pane(C, grow=0, n=36):
    """A window with rounded corners between four corners, in metres."""
    c = [sum(q[k] for q in C) / 4 for k in (0, 1)]
    Q = [[c[k] + (q[k] - c[k]) * (1 + grow / max(.2, abs(q[k] - c[k]))) for k in (0, 1)] for q in C]
    out = []
    for j in range(n):
        a = j / n * 2 * PI
        e = lambda v: .5 + .5 * math.copysign(abs(v) ** .36, v)
        u, v = e(math.cos(a)), e(math.sin(a))
        out.append(tuple(u * (1 - v) * Q[0][k] + u * v * Q[1][k] + (1 - u) * v * Q[2][k] + (1 - u) * (1 - v) * Q[3][k] for k in (0, 1)))
    return out


def screen(m=10):
    """The windscreen's outline on the right side, as points on the skin (x, y, z)."""
    lo, hi = .42, PI / 2 - .055
    x1 = lambda v: 4.05 + .42 * math.sin(v * PI / 2)
    x0 = lambda v: 3.12 - .05 * v
    at = lambda u, v: skin(x0(v) + (x1(v) - x0(v)) * u, lo + (hi - lo) * v)
    # u runs forward along the lower edge (v = 0), v up to the middle post
    return ([at(u, 0) for u in steps(0, 1, m)] + [at(1, v) for v in steps(0, 1, m)][1:] + [at(u, 1) for u in steps(1, 0, m)][1:] + [at(0, v) for v in steps(1, 0, m)][1:-1])


XS = steps(-7.5, -4, 14) + steps(-4, 2, 24)[1:] + steps(2, 5, 24)[1:] + [5.05, 5.1, 5.14, 5.17, 5.18]
FUS = [(x, row(ST, x)[0]) for x in XS] + [(x, row(ST, x)[1]) for x in XS[::-1]]
CX = steps(-3.7, 2.28, 40)
HUMP = [(x, max(row(COW, x)[0], row(ST, x)[0])) for x in CX] + [(x, row(ST, x)[0] - .16 * math.sin(PI * i / 40)) for i, x in reversed(list(enumerate(CX)))]


def tyre(x, y, r):
    cx, cy = S(x, y)
    q = r * U
    return [circ(cx, cy, q, DARK, N, 1.1), circ(cx, cy, q * .8, 'none', '#59646C', .8), circ(cx, cy, q * .5, LG, N, .8), circ(cx, cy, q * .16, GREY, 'none', 0)]


def seat(x, y):
    """A seat seen from the side, dashed: x the back's foot, y the floor (metres)."""
    return path(d_(SP([(x, y + .42), (x - .16, y + 1.12), (x - .28, y + 1.1), (x - .12, y + .34), (x - .06, y + .3), (x + .5, y + .32), (x + .52, y + .46)])), 'none', GREY, 1.1, ' ' + DASH)


# ====================================================================== side view
def side():
    k = KEY
    line = lambda pts, c, w, ex='': path(d_(SP(pts), False), 'none', c, w, ex)
    bar = lambda pts, c, w: line(pts, N, w + 1.6, ' stroke-linecap="round" stroke-linejoin="round"') + line(pts, c, w, ' stroke-linecap="round" stroke-linejoin="round"')
    hx, hy = S(*HUB)
    tx, ty = S(*TAIL[:2])
    o = [SVG.format(c=''), nb.sky(k, 316),
         '<ellipse class="sk-bg" cx="560" cy="318" rx="330" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop><stop offset="1" stop-color="#D3DADE"></stop></linearGradient>'
         f'<linearGradient id="cow{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset="1" stop-color="#D9DFE2"></stop></linearGradient>'
         f'<linearGradient id="gl{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3E5C70"></stop><stop offset="1" stop-color="#16303F"></stop></linearGradient>'
         f'<linearGradient id="fn{k}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2C5068"></stop><stop offset="1" stop-color="{FIN}"></stop></linearGradient>'
         f'<clipPath id="fus{k}"><path d="{d_(SP(FUS))}"></path></clipPath></defs>']
    # the fin, its foot inside the end of the boom; the bumper below; the far tailplane tip hides behind the near one
    o += [bar([(-7.05, .5), (-7.3, .12), (-7.6, -.3)], DARK, 2), path(d_(SP(FINP)), f'url(#fn{k})', N, 1.4)]
    # the body: a lighter upper part and a grey belly, seams and doors
    door = lambda pts: line(pts, '#7D8A93', 1)
    o += [path(d_(SP(FUS)), f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          path(d_(SP([*BL, (5.3, -.58), (5.3, -1.4), (-7.6, -1.4)])), '#AEBAC1', 'none', 0, ' fill-opacity=".75"'),
          line([*BL, (5.3, -.58)], '#8E9CA5', .8),
          line([(-3.1, 1.1), (-3.1, -.6)], '#B9C3C8', .9), line([(-5.4, .95), (-5.4, .2)], '#B9C3C8', .9), line([(4.62, .1), (4.72, -.95)], '#A9B4BA', .9),
          door([(3.66, -.36), (3.58, -.98), (1.98, -1.02), (1.98, .84), (2.62, .78), (2.78, .68), (3.66, -.36)]), '</g>',
          path(d_(SP(pane([(1.84, -1.02), (1.84, .92), (-.64, .92), (-.64, -1.02)], n=60))), 'none', '#5F6C75', 1.2),
          line([(-.7, 1), (-2.6, .94)], GREY, 2.6), line([(2.4, -.55), (2.14, -.55)], DARK, 2.4, ' stroke-linecap="round"'), line([(1.66, -.55), (1.4, -.55)], DARK, 2.4, ' stroke-linecap="round"')]
    # the windows: the two front panes seen from the side, the pilots' door, the small one by the feet, three in the cabin
    glass = lambda P: path(d_(SP(P)), f'url(#gl{k})', '#5F6C75', 2)
    scr = [(x, y) for x, y, z in screen()]
    o += [glass(scr), glass(pane(PILOT)), glass(pane(FEET)), *[glass(pane(C)) for C in CABW]]
    o += [line([(x0 + .1, .62), (x0 + .34, .62)], '#FFFFFF', 2, ' stroke-opacity=".45" stroke-linecap="round"') for x0 in (.84, -.34, -1.62)]
    o += [line([(2.3, .56), (2.62, .5)], '#FFFFFF', 2, ' stroke-opacity=".45" stroke-linecap="round"'), line([(3.35, .52), (3.8, .3)], '#FFFFFF', 2, ' stroke-opacity=".45" stroke-linecap="round"')]
    # hidden inside: seats, the two controls, the panel, tanks under the floor
    o += [path(d_(SP([(4.1, -.78), (1.95, -.78), (-2.05, -.78)]), False), 'none', GREY, 1.1, ' ' + DASH), seat(2.36, -.78), seat(1.16, -.78), seat(.1, -.78), seat(-1.06, -.78),
          line([(3.2, -.78), (3.12, -.2)], GREY, 2, ' ' + DASH), line([(2.42, -.56), (2.86, -.36)], GREY, 2, ' ' + DASH),
          path(d_(SP([(3.72, -.06), (3.6, .1), (3.44, .1), (3.54, -.42), (3.66, -.42)])), 'none', GREY, 1.1, ' ' + DASH),
          path(d_(SP(pane([(1.5, -1.14), (1.5, -.84), (-1.3, -.84), (-1.3, -1.12)], n=40))), 'none', GREY, 1.2, ' ' + DASH)]
    # the engines' housing on the roof: the air intake, cooling slots, the exhaust
    o += [path(d_(SP(HUMP)), f'url(#cow{k})', N, 1.4), line([(-.62, 1.83), (-.7, 1.12)], '#A9B4BA', .9), line([(.86, 1.75), (.92, 1.12)], '#A9B4BA', .9)]
    o += [line([(-.82 - i * .13, 1.62), (-.86 - i * .13, 1.34)], GREY, 1.3) for i in range(5)]
    ix, iy = S(1.52, 1.4)
    o += [f'<ellipse cx="{ix}" cy="{iy}" rx="17" ry="10" transform="rotate(20 {ix} {iy})" fill="{DARK}" stroke="{LIP}" stroke-width="2.6"></ellipse>',
          f'<ellipse cx="{ix}" cy="{iy}" rx="18.4" ry="11.4" transform="rotate(20 {ix} {iy})" fill="none" stroke="{N}" stroke-width=".8"></ellipse>']
    # hidden under it: engine, gearbox, and the shaft to the tail
    o += [path(d_(SP([(-1.62, 1.22), (-1.62, 1.56), (-.95, 1.6), (-.86, 1.54), (-.5, 1.54), (-.5, 1.2), (-1.0, 1.18)])), 'none', GREY, 1.2, ' ' + DASH),
          path(d_(SP([(-.42, 1.18), (-.42, 1.5), (-.24, 1.72), (.3, 1.72), (.52, 1.5), (.52, 1.18)])), 'none', GREY, 1.3, ' ' + DASH),
          line([(-.44, 1.08), (-3.4, .98), (-6.7, .76), (-7.88, 1.66)], GREY, 1.6, ' ' + DASH)]
    ex = SP([(-1.75, 1.52), (-2.3, 1.62), (-2.56, 1.68), (-2.62, 1.42), (-2.3, 1.3), (-1.75, 1.24)])
    exx, exy = S(-2.59, 1.55)
    o += [path(d_(ex), PIPE, N, 1.2), f'<ellipse cx="{exx}" cy="{exy}" rx="4.4" ry="7.6" transform="rotate(8 {exx} {exy})" fill="#1E2327" stroke="{N}" stroke-width=".9"></ellipse>']
    # the mast, the swashplate with its rods, the hub; the blades seen from the side, a little higher at the tips
    o += [poly(SP([(-.26, 1.78), (-.2, 1.9), (.2, 1.9), (.26, 1.78)]), GREY, N, .9), poly(SP([(-.09, 1.88), (-.09, 2.18), (.09, 2.18), (.09, 1.88)]), LG, N, .8),
          rect(hx - 15, S(0, 2.0)[1] - 3, 30, 6, GREY, N, .9, 2.5), line([(-.23, 1.98), (-.3, 2.2)], N, 1.4), line([(.23, 1.98), (.3, 2.2)], N, 1.4)]
    o += [f'<ellipse cx="{hx}" cy="{hy - 5}" rx="{R * U:.0f}" ry="7" fill="{BLUR}" fill-opacity=".22"></ellipse>']
    for s in (1, -1):
        tip = [(s * .8, 2.3), (s * 6.0, 2.44), (s * 6.6, 2.455), (s * 6.6, 2.435), (s * 6.0, 2.38), (s * .8, 2.2)]
        o += [poly(SP(tip), BLADE, N, .5), poly(SP([(s * 5.95, 2.437), (s * 6.3, 2.448), (s * 6.3, 2.408), (s * 5.95, 2.382)]), YEL, 'none', 0), bar([(s * .2, 2.24), (s * .82, 2.255)], GREY, 5)]
    o += [bar([(.1, 2.26), (.34, 2.29)], LG, 7), rect(hx - 13, hy - 8, 26, 12, DARK, N, 1, 4), rect(hx - 7, hy - 12, 14, 5, GREY, N, .8, 2)]
    # the tailplane, seen end on with its upright tip, and the tail rotor in front of the fin
    o += [path(d_(SP([(-5.72, .3), (-5.6, .4), (-5.5, .72), (-5.72, 1.12), (-5.84, 1.2), (-6.36, 1.2), (-6.36, 1.12), (-6.28, .72), (-6.24, .36), (-6.2, .3)])), WING, N, 1.2),
          poly(SP([(-5.62, 1.0), (-5.84, 1.2), (-6.36, 1.2), (-6.33, 1.0)]), ORANGE, N, .8), line([(-5.52, .72), (-6.27, .72)], GREY, 1),
          f'<circle cx="{tx}" cy="{ty}" r="{RT * U:.0f}" fill="{BLUR}" fill-opacity=".2"></circle>']
    one = f'M-2.4 -8 L-4 -20 L-6 -23 L-6 -{RT * U - 4:.0f} L-3.6 -{RT * U:.0f} L4.8 -{RT * U - 1:.0f} L4.8 -23 L2.4 -20 L2.4 -8 Z'
    o += [f'<g class="sk-prop" style="transform-origin: {tx}px {ty}px">' + ''.join(
        f'<g transform="translate({tx} {ty}) rotate({i * 90 + 24})">{path(one, BLADE, N, .6)}{rect(-6, -64, 10.8, 9, YEL, "none", 0)}</g>' for i in range(4)) + '</g>',
        circ(tx, ty, 8, GREY, N, 1), circ(tx, ty, 3.6, LG, N, .8)]
    # the main wheel's pod, leg and wheel; the two nose wheels; the step
    pod = [(-2.95, -.86), (-2.6, -.73), (-1.9, -.69), (-1.1, -.71), (-.5, -.82), (-.25, -.94), (-.5, -1.06), (-1.1, -1.17), (-1.9, -1.16), (-2.6, -1.03), (-2.95, -.89)]
    o += [bar([(-1.34, -1.05), (-1.66, -1.38)], GREY, 2.4), bar([(-1.7, -1.05), (-1.7, -1.45)], LIP, 5.4), path(hk_smooth(SP(pod)), '#C2CBD0', N, 1.2),
          *tyre(-1.7, -1.45, .3), bar([(3.12, -1.12), (3.46, -1.42)], GREY, 2.2), bar([(3.5, -1.12), (3.5, -1.53)], LIP, 5), *tyre(3.5, -1.53, .22),
          rect(*S(2.3, -1.33), .65 * U, 3, DARK, N, .6, 1), line([(2.38, -1.2), (2.38, -1.33)], N, 1.4), line([(2.87, -1.2), (2.87, -1.33)], N, 1.4)]
    # pitot tubes, antennas, lights
    o += [bar([(4.42, -.86), (4.5, -.98), (4.86, -.98)], LG, 1.4), poly(SP([(-4.5, .94), (-4.66, 1.24), (-4.76, 1.24), (-4.72, .92)]), GREY, N, .8),
          poly(SP([(.5, -1.24), (.4, -1.42), (.28, -1.42), (.28, -1.24)]), GREY, N, .8),
          light(*S(-3.3, 1.22), RED, 2.8), light(*S(-.1, -1.27), RED, 2.6), light(*S(-5.52, .74), GREEN, 2.6), light(*S(-8.74, 2.46), WHITE, 2.6),
          f'<ellipse cx="{S(4.22, -1.03)[0]}" cy="{S(4.22, -1.03)[1]}" rx="5" ry="3.6" fill="#F6E7B0" stroke="{N}" stroke-width=".8"></ellipse>',
          text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


def hk_smooth(pts):
    """A closed smooth outline through points (Catmull-Rom as Bezier curves)."""
    n = len(pts)
    o = [f'M{f(pts[0][0])} {f(pts[0][1])}']
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        o.append(f'C{f(p1[0] + (p2[0] - p0[0]) / 6)} {f(p1[1] + (p2[1] - p0[1]) / 6)} {f(p2[0] - (p3[0] - p1[0]) / 6)} {f(p2[1] - (p3[1] - p1[1]) / 6)} {f(p2[0])} {f(p2[1])}')
    return ' '.join(o) + ' Z'


# ====================================================================== top view (true proportion)
TS = 23.5
T = lambda x, z: (round(500 + (x + 1.33) * TS, 1), round(170 + z * TS, 1))
TP = lambda pts, s=1: [T(x, z * s) for x, z in pts]


def top():
    k = KEY
    body = d_([T(x, -row(ST, x)[2]) for x in XS] + [T(x, row(ST, x)[2]) for x in XS[::-1]])
    cow = d_([T(x, -row(COW, x)[1]) for x in CX] + [T(x, row(COW, x)[1]) for x in CX[::-1]])
    cx, cy = T(0, 0)
    fin = [(-6.62, 0), (-7.1, .1), (-8.1, .06), (-8.74, 0), (-8.1, -.06), (-7.1, -.1)]
    stab = [(-5.32, .1), (-5.42, .9), (-5.54, 1.72), (-6.24, 1.72), (-6.2, .9), (-6.2, .1)]
    o = [SVG.format(c=' class="sk-turn"'), f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
         f'<circle class="sk-bg" cx="{cx}" cy="170" r="164" fill="none" stroke="{CREAM}" stroke-width="3"></circle>',
         f'<defs><linearGradient id="tp{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C2CBD0"></stop><stop offset=".5" stop-color="#FFFFFF"></stop><stop offset="1" stop-color="#C2CBD0"></stop></linearGradient></defs>',
         f'<g class="sk-bg" transform="translate(12 14)" opacity=".14">{path(body, "#000", "none", 0)}{poly(TP(stab), "#000", "none", 0)}{poly(TP(stab, -1), "#000", "none", 0)}</g>']
    for s in (-1, 1):
        w = T(-1.7, 1.55 * s)
        o += [poly(TP(stab, s), WING, N, 1.1), poly(TP([(-5.5, 1.66), (-5.5, 1.78), (-6.36, 1.76), (-6.36, 1.68)], s), ORANGE, N, .8),
              rect(w[0] - 7, w[1] - 2.7, 14, 5.4, DARK, N, .7, 2), path(hk_smooth(TP([(-2.95, 1.0), (-2.4, 1.22), (-1.6, 1.38), (-.8, 1.32), (-.25, 1.1), (-1.6, .9)], s)), '#AEBAC1', N, .9)]
    o += [path(body, f'url(#tp{k})', N, 1.5)]
    # windscreen, the two windows in the roof line, the sliding doors' rails
    for s in (-1, 1):
        o += [path(d_([T(x, z * s) for x, y, z in screen()]), INK, N, .8), path('M{} {} L{} {}'.format(*T(-.7, 1.0 * s), *T(-2.6, .72 * s)), 'none', GREY, 1.4)]
    o += [path(cow, '#EEF1F2', N, 1.1)]
    for s in (-1, 1):
        a, b, c, e = T(1.62, .62 * s), T(-1.75, .7 * s), T(-2.62, 1.06 * s), T(-2.3, .78 * s)
        o += [f'<ellipse cx="{a[0]}" cy="{a[1]}" rx="8" ry="3.4" transform="rotate({-22 * s} {a[0]} {a[1]})" fill="{DARK}" stroke="{LIP}" stroke-width="1.4"></ellipse>',
              path(f'M{b[0]} {b[1]} Q{e[0]} {e[1]} {c[0]} {c[1]}', 'none', N, 10.4), path(f'M{b[0]} {b[1]} Q{e[0]} {e[1]} {c[0]} {c[1]}', 'none', PIPE, 8.6),
              f'<ellipse cx="{c[0]}" cy="{c[1]}" rx="2.4" ry="4.4" transform="rotate({-42 * s} {c[0]} {c[1]})" fill="#1E2327" stroke="{N}" stroke-width=".7"></ellipse>']
    tr = T(TAIL[0], TAIL[2])
    o += [path('M{} {} L{} {}'.format(*T(-3.7, 0), *T(-6.7, 0)), 'none', '#A9B4BA', 1), poly(TP(fin), FIN, N, .9),
          poly([T(-7.86, .02), T(-7.86, .4), T(-8.04, .4), T(-8.04, .02)], GREY, N, .7),
          f'<ellipse cx="{tr[0]}" cy="{tr[1]}" rx="{RT * TS:.1f}" ry="3" fill="{BLUR}" fill-opacity=".35"></ellipse>',
          path('M{} {} L{} {}'.format(*T(TAIL[0] - 1.28, TAIL[2]), *T(TAIL[0] + 1.28, TAIL[2])), 'none', BLADE, 2.6, ' stroke-linecap="round"'),
          light(*T(-3.3, 0), RED, 2.6), light(*T(-5.5, -1.72), RED, 2.6), light(*T(-5.5, 1.72), GREEN, 2.6), light(*T(-8.74, 0), WHITE, 2.2)]
    # the main rotor: its disc, five blades with swept tips, the hub
    one = [(.3, -.05), (.95, -.06), (1.1, -.16), (6.05, -.16), (6.4, -.08), (6.6, .1), (6.6, .3), (1.1, .26), (.95, .08), (.3, .05)]
    bl = ''
    for i in range(5):
        a = i * 2 * PI / 5 + .3
        q = lambda P: [(cx + TS * (r * math.cos(a) - u * math.sin(a)), cy + TS * (r * math.sin(a) + u * math.cos(a))) for r, u in P]
        bl += poly(q(one), BLADE, N, .5) + poly(q([(5.7, -.16), (6.05, -.16), (6.05, .29), (5.7, .29)]), YEL, 'none', 0) + poly(q([(.2, -.11), (.95, -.09), (.95, .09), (.2, .11)]), LG, N, .6)
    o += [f'<circle cx="{cx}" cy="{cy}" r="{R * TS:.0f}" fill="{BLUR}" fill-opacity=".14" stroke="{GREY}" stroke-width="1.2" {DASH}></circle>',
          f'<g class="sk-prop ccw" style="transform-origin: {cx}px {cy}px">{bl}{circ(cx, cy, 8.5, DARK, N, 1)}{circ(cx, cy, 4, GREY, N, .7)}</g>',
          f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(796, 26, 4, RED, "none", 0)}<text x="806" y="30">LEFT</text>'
          f'{circ(796, 316, 4, GREEN, "none", 0)}<text x="806" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: the circle the blade tips sweep', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views (the side view's scale)
def end(rear):
    k = KEY + ('R' if rear else 'F')
    side_ = 1 if rear else -1                       # the aircraft's right: the viewer's right from behind, left from ahead
    E = lambda z, y: (round(500 + side_ * U * z, 1), round(Y0 - U * y, 1))
    M = lambda pts, s=1: [E(z * s, y) for z, y in pts]
    ln = lambda pts, c, w, ex='': path(d_(pts, False), 'none', c, w, ex)
    bar = lambda pts, c, w: ln(pts, N, w + 1.6, ' stroke-linecap="round" stroke-linejoin="round"') + ln(pts, c, w, ' stroke-linecap="round" stroke-linejoin="round"')
    ring = lambda x, n=64: [E(skin(x, a)[2], skin(x, a)[1]) for a in (2 * PI * i / n for i in range(n))]
    widest = ring(0)
    hump = [E(.98 * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), .84 + math.sin(a) ** .8) for a in steps(0, PI, 30)]
    o = [SVG.format(c=' class="sk-turn"'), nb.sky(k, 314),
         f'<defs><linearGradient id="bd{k}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#B4BFC6"></stop><stop offset=".5" stop-color="#FFFFFF"></stop><stop offset="1" stop-color="#B4BFC6"></stop></linearGradient>'
         f'<linearGradient id="gl{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4A6A7F"></stop><stop offset="1" stop-color="#16303F"></stop></linearGradient>'
         f'<clipPath id="b{k}"><path d="{d_(widest)}"></path></clipPath></defs>']
    fin = [poly(M([(-.13, .5), (-.06, 2.42), (-.03, 2.5), (.03, 2.5), (.06, 2.42), (.13, .5)]), FIN2 if rear else FIN, N, 1.1)]
    tr = E(TAIL[2], TAIL[1])
    trot = [bar(M([(0, 1.75), (.36, 1.75)]), GREY, 7), f'<ellipse cx="{tr[0]}" cy="{tr[1]}" rx="4.4" ry="{RT * U:.0f}" fill="{BLUR}" fill-opacity=".35"></ellipse>',
            rect(tr[0] - 2.2, tr[1] - RT * U, 4.4, 2 * RT * U, BLADE, N, .5, 2), rect(tr[0] - 2.2, tr[1] - 64, 4.4, 9, YEL, 'none', 0), rect(tr[0] - 2.2, tr[1] + 55, 4.4, 9, YEL, 'none', 0), circ(*tr, 5, LG, N, .9)]
    stab = []
    for s in (1, -1):
        stab += [poly(M([(.1, .77), (1.72, .75), (1.72, .69), (.1, .64)], s), WING, N, 1.1), poly(M([(1.68, .3), (1.66, .72), (1.69, 1.2), (1.75, 1.2), (1.78, .72), (1.76, .3)], s), WING, N, 1),
                 poly(M([(1.672, 1), (1.69, 1.2), (1.75, 1.2), (1.768, 1)], s), ORANGE, 'none', 0), light(*E(1.72 * s, .74), GREEN if s > 0 else RED, 2.6)]
    gear = []
    for s in (1, -1):
        w = E(1.55 * s, -1.45)
        gear += [bar(M([(1.22, -1.0), (1.27, -1.45), (1.5, -1.45)], s), LIP, 4.6), rect(w[0] - 6.2, w[1] - 16.2, 12.4, 32.4, DARK, N, 1, 5), ln([(w[0], w[1] - 14), (w[0], w[1] + 14)], '#59646C', 1),
                 path(d_([E(s * (1.14 + .25 * math.cos(a)), -.93 + .24 * math.sin(a)) for a in steps(0, 2 * PI, 28)[:-1]]), '#C2CBD0', N, 1.1)]
    nose = [bar(M([(0, -1.05), (0, -1.53)]), LIP, 5), bar(M([(-.16, -1.53), (.16, -1.53)]), LIP, 2.6)]
    for z in (.17, -.17):
        w = E(z, -1.53)
        nose += [rect(w[0] - 3.6, w[1] - 12, 7.2, 24, DARK, N, .9, 3)]
    rx, ry = E(0, 2.26)
    rotor = [poly(M([(-.26, 1.78), (-.2, 1.9), (.2, 1.9), (.26, 1.78)]), GREY, N, .9), rect(rx - 4.6, ry + 2, 9.2, 20, LG, N, .8), rect(rx - 15, E(0, 2.0)[1] - 3, 30, 6, GREY, N, .9, 2.5),
             f'<ellipse cx="500" cy="{ry - 4}" rx="{R * U:.0f}" ry="7" fill="{BLUR}" fill-opacity=".22"></ellipse>']
    for s in (1, -1):
        rotor += [poly(M([(.8, 2.3), (6.0, 2.44), (6.6, 2.455), (6.6, 2.435), (6.0, 2.38), (.8, 2.2)], s), BLADE, N, .5), poly(M([(5.95, 2.437), (6.3, 2.448), (6.3, 2.408), (5.95, 2.382)], s), YEL, 'none', 0),
                  bar(M([(.2, 2.24), (.82, 2.255)], s), GREY, 5)]
    rotor += [rect(rx - 13, ry - 7, 26, 12, DARK, N, 1, 4), rect(rx - 7, ry - 11, 14, 5, GREY, N, .8, 2)]
    belly = f'<g clip-path="url(#b{k})">{poly(M([(-1.4, -.58), (1.4, -.58), (1.4, -1.4), (-1.4, -1.4)]), "#AEBAC1", "none", 0, " fill-opacity=" + chr(34) + ".75" + chr(34))}{ln(M([(-1.4, -.58), (1.4, -.58)]), "#8E9CA5", .8)}</g>'
    shell = [path(d_(hump), f'url(#bd{k})', N, 1.4), path(d_(widest), f'url(#bd{k})', N, 1.6), belly]
    if rear:
        o += [*rotor, *nose, *gear, *shell]
        for s in (1, -1):
            c = E(1.0 * s, 1.55)
            o += [circ(*c, 12, PIPE, N, 1.1), circ(*c, 9, '#1E2327', N, .7), ln(M([(1.16, .96), (1.02, .6)], s), GREY, 2)]
        # the body narrows to the boom: rings, then the boom's end, the tail
        o += [path(d_(ring(x)), 'none', '#A9B4BA', .9) for x in (-2.2, -3)]
        o += [path(d_(ring(-4)), f'url(#bd{k})', '#8E9CA5', .9), path(d_(ring(-6.2)), '#E9EDEF', N, 1.1), *stab, *fin, *trot, light(*E(0, 2.5), WHITE, 2.6)]
    else:
        o += [*fin, *trot, *stab, *shell[:1]]
        for s in (1, -1):
            c = E(.62 * s, 1.42)
            o += [f'<ellipse cx="{c[0]}" cy="{c[1]}" rx="16" ry="10" transform="rotate({side_ * s * 24} {c[0]} {c[1]})" fill="{DARK}" stroke="{LIP}" stroke-width="2.6"></ellipse>']
        o += [*shell[1:], *gear, *nose, path(d_(ring(3.6)), 'none', '#B9C3C8', .9), path(d_(ring(4.55)), 'none', '#B9C3C8', .9)]
        for s in (1, -1):
            o += [path(d_([E(z * s, y) for x, y, z in screen()]), f'url(#gl{k})', '#5F6C75', 2), path(d_([E(skin(x, ang(x, y))[2] * s, y) for x, y in pane(FEET)]), f'url(#gl{k})', '#5F6C75', 1.6),
                  path(d_([E(skin(x, ang(x, y))[2] * s, y) for x, y in pane(PILOT)]), f'url(#gl{k})', '#5F6C75', 1.4),
                  bar(M([(.42, -.86), (.46, -.98)], s), LG, 1.6), circ(*E(.46 * s, -.98), 2, DARK, 'none', 0),
                  ln(M([(.16, .62), (.44, .56)], s), '#FFFFFF', 2, ' stroke-opacity=".4" stroke-linecap="round"')]
        lx, ly = E(0, -1.0)
        o += [f'<ellipse cx="{lx}" cy="{ly + 1}" rx="5" ry="4" fill="#F6E7B0" stroke="{N}" stroke-width=".8"></ellipse>', *rotor]
    o += [sides(300, 700, rear), badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
HT = hc.DESC
NBT = hc.NBT
NBV = {v: {r[0]: r[-1] for r in rows} for v, rows in nb.VIEWS.items()}
PARTS = [
    (1, 'Main rotor blades', 'Five long, thin wings that spin above the cabin and sweep a circle 13.2 m across. More blades share the weight between them, so each one works less hard and the cabin shakes less.',
     (*B(-6.6, 6.6, 2.34, 2.5), (380, 60), S(-3.4, 2.4))),
    (2, 'Rotor hub and mast', HT[2], (*B(-.9, .9, 2.1, 2.45), (640, 56), S(.5, 2.26))),
    (3, 'Swashplate', HT[3], (*B(-.34, .34, 1.88, 2.08), (510, 74), S(-.26, 2.0))),
    (4, 'Main gearbox', HT[4], (*B(-.44, .54, 1.16, 1.74), S(.06, 1.46), None)),
    (5, 'Engines (turboshaft)', 'Two gas turbines side by side on the roof, about 1,000 kW each. All their power turns shafts that drive the gearbox, not a jet of air. Türkiye has developed an engine of its own for this helicopter, the TS1400, which first flew in it in April 2023.',
     (*B(-1.66, -.48, 1.16, 1.62), S(-1.06, 1.4), None)),
    (6, 'Air intakes', HT[6], (*B(1.16, 1.9, 1.16, 1.64), (716, 96), S(1.68, 1.4))),
    (7, 'Exhausts', HT[7], (*B(-2.7, -1.72, 1.22, 1.72), (400, 104), S(-2.4, 1.52))),
    (8, 'Cockpit', 'Two pilots sit side by side behind large windows. An autopilot can steer the helicopter in four ways: nose up and down, leaning left and right, turning, and climbing. One pilot can fly it alone.',
     (*B(1.95, 4.5, -1.1, 1.0), (760, 262), S(3.3, -.92))),
    (9, 'Windscreen', HT[9], (*B(3.07, 4.5, .0, .95), S(3.86, .32), None)),
    (10, 'Cyclic and collective', HT[10], (*B(2.38, 3.24, -.8, -.18), S(2.76, -.5), None)),
    (11, 'Cockpit displays', 'Two wide touchscreens, each about half a metre across, show the horizon, speed, height, map and engines. The pilots change what they see with a finger, as on a tablet.',
     (*B(3.4, 3.76, -.44, .14), (836, 176), S(3.62, -.02))),
    (12, 'Cabin', 'A wide, flat space behind the pilots for up to 12 people. The seats can come out to make room for stretchers, cargo or rescue equipment.',
     (*B(-2.1, 1.9, -1.2, 1.1), S(-.06, -.6), None)),
    (13, 'Cabin windows', 'Large windows with rounded corners along the cabin. Round corners spread the load around the opening, so the edge does not crack.',
     (*B(-1.78, 1.66, -.22, .78), S(-1.34, .28), None)),
    (14, 'Sliding door', HT[12], (*B(-.66, 1.86, -1.04, .94), S(1.1, .3), None)),
    (15, 'Fuel tanks', 'Drawn here under the cabin floor, where helicopters of this kind often carry them: low down and close to the rotor\'s axis, so the balance hardly changes as the fuel is used.',
     (*B(-1.34, 1.54, -1.16, -.82), S(.66, -1.0), None)),
    (16, 'Main landing gear', 'One wheel on each side, on a leg from a smooth pod beside the cabin. A spring leg filled with gas and oil soaks up the landing, so the helicopter can be set down firmly on a rough field or a ship\'s deck.',
     (*B(-2.95, -.25, -1.76, -.68), (400, 292), S(-1.94, -1.5))),
    (17, 'Nose landing gear', 'Two small wheels under the nose. With wheels instead of skids, a helicopter can roll along the ground like an aeroplane instead of hovering, and it is easy to tow into a hangar.',
     (*B(3.05, 3.76, -1.76, -1.1), (824, 296), S(3.68, -1.56))),
    (18, 'Tail boom', HT[14], (*B(-7.5, -2.6, -.7, 1.1), S(-4.1, .42), None)),
    (19, 'Tail rotor drive shaft', HT[15], (*B(-6.8, -2.8, .78, 1.12), (300, 128), S(-4.6, .9))),
    (20, 'Tail rotor', 'Four blades high up on the right side of the fin, pushing sideways. They stop the helicopter from spinning the opposite way to the main rotor. Up there they stay clear of people and bushes. With the pedals the pilot changes their push, to turn the nose.',
     (*B(-9.25, -6.65, .45, 3.05), (92, 84), S(-8.6, 2.6))),
    (21, 'Tail gearbox', HT[17], (*B(-8.12, -7.78, 1.58, 1.92), (222, 92), S(-7.86, 1.78))),
    (22, 'Vertical fin', 'The tail turns up and leans back into a fin. It lifts the tail rotor high above the ground, and in fast flight it keeps the nose pointing ahead.',
     (*B(-8.74, -6.35, .5, 2.52), (110, 210), S(-7.72, .72))),
    (23, 'Horizontal stabiliser', HT[19], (*B(-6.3, -5.32, .64, .8), (252, 226), S(-5.6, .7))),
    (24, 'End plates', 'Small upright plates at both tips of the stabiliser. They help the fin to keep the helicopter flying straight.',
     (*B(-6.38, -5.48, .28, 1.22), (222, 246), S(-6.02, .4))),
    (25, 'Pitot tubes', NBT[3], (*B(4.4, 4.9, -1.02, -.84), (872, 268), S(4.82, -.98))),
    (26, 'Antennas', HT[25], (*B(-4.8, -4.46, .9, 1.26), (336, 104), S(-4.7, 1.16))),
    (27, 'Lights', 'A red flashing beacon on top and one underneath, a green light on the right side of the tail, a red one on the left and a white one at the back. A strong light under the nose shows the landing place at night.',
     (*B(-3.4, -3.2, 1.14, 1.3), (430, 136), S(-3.3, 1.22))),
]
DESC = {n: p for n, _, p, _ in PARTS}
TB = lambda x0, x1, z0, z1: (round(500 + (x0 + 1.33) * TS), round(170 + z0 * TS), round((x1 - x0) * TS), round((z1 - z0) * TS))
I = lambda x, z: tuple(map(round, T(x, z)))
TOP = [
    (1, *TB(-6.6, 6.6, -6.6, 6.6), (440, 70), None, 'From above, the five blades sweep a circle 13.2 m across, almost as wide as the body is long.'),
    (2, *TB(-.9, .9, -.9, .9), (560, 112), I(.1, -.1), None),
    (6, *TB(1.2, 2, -.95, .95), (610, 210), I(1.62, .62), None),
    (7, *TB(-2.8, -1.7, -1.25, 1.25), (450, 226), I(-2.4, .9), 'From above you see both pipes bend outward, so the hot gas passes the tail boom on both sides.'),
    (9, *TB(3.07, 4.5, -.95, .95), (670, 170), I(4.1, .1), 'From above the windscreen is in two halves, with a post in the middle.'),
    (12, *TB(-2, 1.9, -1.2, 1.2), (520, 250), I(-.6, 1.08), None),
    (16, *TB(-2.95, -.25, -1.7, 1.7), (470, 100), I(-1.7, -1.5), None),
    (18, *TB(-7.5, -2.8, -.6, .6), (424, 170), None, None),
    (20, *TB(-9.25, -6.65, .3, .56), (320, 226), I(-8.6, .42), 'From above the tail rotor is a thin line on the right side of the fin.'),
    (21, *TB(-8.06, -7.84, .02, .44), (360, 240), I(-7.94, .22), None),
    (22, *TB(-8.74, -6.62, -.14, .14), (344, 122), I(-7.4, -.04), None),
    (23, *TB(-6.24, -5.32, -1.72, 1.72), (398, 126), I(-5.8, -.9), None),
    (24, *TB(-6.38, -5.48, -1.8, -1.64), (370, 86), I(-6.1, -1.72), None),
    (27, *TB(-5.62, -5.38, 1.6, 1.84), (420, 264), I(-5.5, 1.72), 'The green light on the right tip of the stabiliser and the red one on the left show others which way the helicopter is flying.'),
]
FB = lambda z0, z1, y0, y1: (round(500 - U * z1), round(Y0 - U * y1), round(U * (z1 - z0)), round(U * (y1 - y0)))
FI = lambda z, y: (round(500 - U * z), round(Y0 - U * y))
RB = lambda z0, z1, y0, y1: (round(500 + U * z0), round(Y0 - U * y1), round(U * (z1 - z0)), round(U * (y1 - y0)))
RI = lambda z, y: (round(500 + U * z), round(Y0 - U * y))
FRONT = [
    (1, *FB(-6.6, 6.6, 2.34, 2.5), (330, 56), FI(3.1, 2.4), None),
    (2, *FB(-.9, .9, 2.1, 2.45), (560, 56), FI(-.5, 2.26), None),
    (6, *FB(-1, 1, 1.18, 1.66), (590, 120), FI(-.7, 1.44), 'From ahead you see one intake for each engine, left and right of the gearbox.'),
    (9, *FB(-1.02, 1.02, .0, 1.0), FI(-.5, .4), None, None),
    (14, *FB(-1.22, -1.1, -.9, .8), (610, 226), FI(-1.19, -.2), None),
    (16, *FB(1.0, 1.7, -1.76, -.68), (360, 270), FI(1.56, -1.4), 'The main wheels stand wide apart, about 3 m, so the helicopter does not tip over easily.'),
    (17, *FB(-.26, .26, -1.76, -1.05), (540, 304), FI(-.2, -1.55), None),
    (20, *FB(.36, .5, .45, 3.05), (440, 44), FI(.42, 2.7), 'From ahead the tail rotor is a thin line, on the left as you look at the helicopter: that is its right side.'),
    (22, *FB(-.13, .13, 1.9, 2.52), (470, 34), FI(0, 2.48), None),
    (23, *FB(-1.72, -1.2, .64, .8), (640, 180), FI(-1.45, .72), None),
    (24, *FB(1.64, 1.8, .28, 1.22), (370, 160), FI(1.72, .9), None),
    (25, *FB(-.5, -.4, -1.02, -.84), (590, 280), FI(-.46, -.96), None),
]
REAR = [
    (1, *RB(-6.6, 6.6, 2.34, 2.5), (330, 56), RI(-3.1, 2.4), None),
    (7, *RB(-1.24, 1.24, 1.3, 1.8), (400, 104), RI(-1.0, 1.55), None),
    (16, *RB(-1.7, -1.0, -1.76, -.68), (360, 270), RI(-1.56, -1.4), None),
    (18, *RB(-.45, .45, -.12, .98), RI(-.02, .3), None, 'From behind you see how thin the boom is at its end, compared with the cabin in front of it.'),
    (20, *RB(.36, .5, .45, 3.05), (570, 44), RI(.42, 2.7), 'From behind you see that the tail rotor stands well clear of the fin, on its right side.'),
    (21, *RB(0, .36, 1.62, 1.9), (590, 116), RI(.24, 1.75), None),
    (22, *RB(-.13, .13, .5, 2.52), (450, 60), RI(-.05, 2.2), None),
    (23, *RB(-1.7, 1.7, .64, .8), (640, 190), RI(1.3, .71), None),
    (24, *RB(-1.8, -1.64, .28, 1.22), (370, 160), RI(-1.72, .9), None),
    (27, *RB(1.66, 1.78, .68, .8), (640, 146), RI(1.72, .74), 'From behind the green light is on the right and the red one on the left, with the white one between them on top of the fin.'),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}
TERMS = [
    ('utility-helicopter', 'Airport and safety', 'Utility helicopter', 'A helicopter made for many jobs instead of one. The same cabin can carry passengers, stretchers, cargo or a rescue team.', [KEY, 'side', 12], ['utility helicopter']),
]


# ====================================================================== entry
def entry():
    return bj.hc_entry(KEY, 'rotor', 'Utility helicopter', 'Utility helicopter: GÖKBEY', 'Helicopters',
                       'GÖKBEY is a helicopter made in Türkiye by Turkish Aerospace (TUSAŞ), and its full name is T625 GÖKBEY. It is built for many jobs: carrying people or cargo, flying patients to hospital, searching for lost people and flying out to sea. It first flew on 6 September 2018, and the first one was handed over in October 2024.',
                       [['Length', '15.87 m with the rotors turning'], ['Rotor diameter', '13.20 m'], ['Seats', 'two pilots and up to 12 passengers'],
                        ['Engines', 'two turboshafts, about 1,000 kW each'], ['Top speed', '306 km/h'], ['Cruise speed', '278 km/h'], ['Range', 'about 740 km'],
                        ['Highest altitude', 'about 6,100 m'], ['Stays in the air for', '3 hours 48 minutes'], ['MTOW', '6.05 t']],
                       PARTS, VIEWS, DESC)


if __name__ == '__main__':
    bj.run(KEY, side, end, top, entry, PARTS, VIEWS, TERMS, 15.87)
