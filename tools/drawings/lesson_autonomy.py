"""How it works: flying without a pilot on board (an-autonomy). The aircraft, the link and the people (step 1), remote
control, automatic and autonomous (2), sense, decide, act (3), seeing others (4), a lost link (5) and good uses (6).

    python3 tools/drawings/lesson_autonomy.py

One small survey aircraft of our own design: a long wing, two tail booms and a propeller behind the body. Civil work only.
"""
import math

import lesson_axes as ax
from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lessonkit import (N, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, GREY, sky, cloud, labels, step_css, show_css, wrap_svg, install)

S = '.an.an-autonomy'
CARD, STEEL, DARK = '#FFFDF8', '#B9C6CE', '#2A3F4E'
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
flow = lambda d, c='#FFFFFF', cls='', w=3.4: f'<path class="au-flow {cls}" d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round"></path>'
clamp = lambda v, a=0., b=1.: max(a, min(b, v))


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    return (ax.defs() + '<defs>' + lin('aust', 1, (0, '#7D909D'), (.3, '#F4F7F8'), (.6, '#C2CDD4'), (1, '#64798A')) + lin('aubo', 1, (0, '#FFFFFF'), (.5, '#EEEDE7'), (1, '#9FB0BA')) + lin('auland', 1, (0, '#A9BA9B'), (1, '#8FA386')) + '</defs>')


def ua_side():
    """The survey aircraft from the side, nose right, about 270 wide."""
    prop = f'<ellipse cx="-78" cy="-4" rx="5" ry="40" fill="{GREY}" fill-opacity=".25"></ellipse><g class="au-pr" style="transform-origin:-78px -4px">{P("M-80,-4 L-82,-42 Q-78,-47 -74,-42 L-76,-4 L-74,34 Q-78,39 -82,34 Z", DARK, w=1.2)}</g>'
    return (prop + P('M-150,-22 L-172,-66 H-150 L-126,-22 Z', ORANGE, w=2.2) + P('M-70,-8 L-60,-18 V10 L-70,2 Z', '#33495A', w=1.8)
            + P('M-62,-14 Q-58,-28 -20,-30 H44 Q88,-28 104,-6 Q100,12 62,18 H-34 Q-62,14 -62,-14 Z', 'url(#aubo)', w=2.6) + P('M-60,2 Q0,14 103,-1 Q98,12 62,18 H-34 Q-60,14 -60,2 Z', '#9FB0BA', w=0, extra='opacity=".4"')
            + P('M-168,-24 Q-100,-31 -10,-31 V-22 Q-100,-20 -168,-18 Z', '#DDE4E7', w=2) + P('M-40,-28 Q-30,-40 6,-40 Q34,-38 44,-28 Q0,-24 -40,-28 Z', ORANGE, w=2.2)
            + Q(-22, -12, 40, 16, '#DDE5E8', 4, 1.4) + C(58, 22, 13, '#33495A', 2.2) + C(62, 24, 6, '#7FB4D6', 1.4) + P('M30,-30 V-50', w=2.2) + C(30, -52, 3, RUST, 0))


def ua_top(sc=1.):
    """The survey aircraft from above, nose to the right."""
    s = (''.join(P(f'M-6,{y - 4} H-104 V{y + 4} H-6 Z', '#DDE4E7', w=2) for y in (-34, 34)) + P('M-112,-44 H-94 V44 H-112 Q-116,0 -112,-44 Z', ORANGE, w=2.2)
         + f'<ellipse cx="-50" cy="0" rx="4" ry="24" fill="{DARK}" fill-opacity=".5"></ellipse>' + P('M18,-150 L22,-146 L26,-20 V20 L22,146 L18,150 H0 L-8,20 V-20 L0,-150 Z', '#F4F6F6', w=2.4) + P('M18,-150 L22,-146 L23,-118 H-2 L0,-150 Z M18,150 L22,146 L23,118 H-2 L0,150 Z', ORANGE, w=1.6)
         + P('M-46,-12 Q0,-20 44,-14 Q66,-8 70,0 Q66,8 44,14 Q0,20 -46,12 Z', 'url(#aubo)', w=2.4) + Q(-20, -7, 34, 14, '#C2CDD4', 4, 1.4))
    return f'<g transform="scale({sc})">{s}</g>'


def person(x, y, shirt, h=1.0):
    return (P(f'M{x - 3 * h},{y - 14 * h} V{y} M{x + 3 * h},{y - 14 * h} V{y}', st=DARK, w=4 * h) + P(f'M{x - 6 * h},{y - 28 * h} L{x - 9 * h},{y - 15 * h} M{x + 6 * h},{y - 28 * h} L{x + 9 * h},{y - 15 * h}', st=shirt, w=4 * h, extra=ROUND)
            + Q(x - 6 * h, y - 31 * h, 12 * h, 19 * h, shirt, 4, 0) + C(x, y - 38 * h, 6 * h, '#C48B62', 0))


def pylon(x, y, h):
    """A power line mast standing on (x, y)."""
    w = h * .16
    return (P(f'M{x - w},{y} L{x - 3},{y - h} H{x + 3} L{x + w},{y}', w=2.4) + ''.join(P(f'M{x - w * (1 - k) - 3 * k:.1f},{y - h * k:.1f} L{x + w * (1 - k - .22) + 3 * k:.1f},{y - h * (k + .22):.1f} M{x + w * (1 - k) + 3 * k:.1f},{y - h * k:.1f} L{x - w * (1 - k - .22) - 3 * k:.1f},{y - h * (k + .22):.1f}', w=1.4) for k in (0, .22, .44, .66))
            + P(f'M{x - h * .26},{y - h * .84} H{x + h * .26} M{x - h * .2},{y - h * .66} H{x + h * .2}', w=2.4))


def storm(x, y, s=1.):
    return f'<g transform="translate({x},{y}) scale({s})">{P("M-52,18 Q-74,14 -66,-6 Q-62,-24 -40,-22 Q-30,-46 0,-42 Q26,-46 36,-24 Q62,-26 64,-4 Q68,16 50,18 Z", "#6B7F8D", w=2.2)}<g class="au-bolt">{P("M-6,10 L-20,40 H-6 L-14,64 L16,30 H2 L10,10 Z", YELLOW, w=1.8)}</g></g>'


# ---------------------------------------------------------------- step 1: the aircraft, the link, the people
def one():
    o = [cloud(560, 70, 1.1), cloud(60, 60, .9), P('M0,330 Q150,280 330,320 T660,322 T1000,316 V440 H0 Z', '#B5C8B4', w=0), P('M0,366 Q260,344 520,364 T1000,362 V440 H0 Z', 'url(#auland)', w=0) + P('M0,366 Q260,344 520,364 T1000,362', w=2)]
    o += [pylon(x, y, 118) for x, y in ((70, 362), (270, 356), (470, 362))]
    o += [P(f'M{a - 30 * k},{ya} Q{(a + b) / 2},{(ya + yb) / 2 + 20} {b - 30 * k},{yb}', w=1.5) for k in (-1, 1) for a, b, ya, yb in ((70, 270, 263, 257), (270, 470, 257, 263), (-130, 70, 263, 263))]
    # van with a dish, a table with screens, two people
    o += [P('M806,384 V312 Q806,300 818,300 H914 Q928,300 936,316 L952,342 Q968,344 970,356 V384 Z', 'url(#aubo)', w=2.6), P('M914,308 Q924,310 930,320 L942,342 H906 V308 Z', 'url(#axfin)', w=1.8), Q(806, 356, 164, 8, ORANGE, 0, 0), ''.join(C(x, 386, 15, DARK, 2.4) + C(x, 386, 6, STEEL, 1.4) for x in (838, 936))]
    o += [P('M846,300 V262', w=4.4), f'<g transform="rotate(-24 846 256)">{P("M824,246 Q846,276 868,246 Z", "url(#aust)", w=2.4)}{P("M846,262 V236", w=2.4)}{C(846, 234, 4, RUST, 0)}</g>']
    o += [Q(652, 350, 116, 8, '#8A6A4C', 2, 2), P('M664,358 V398 M756,358 V398', w=3.4), Q(668, 306, 44, 36, DARK, 3, 2.2) + Q(716, 306, 44, 36, DARK, 3, 2.2), Q(672, 310, 36, 28, '#9CC4A6', 1, 0) + P('M674,330 L684,320 L694,326 L706,314', st='#FFFFFF', w=2) + Q(720, 310, 36, 28, '#8FC1DA', 1, 0) + P('M720,328 H756', st='#8A6A4C', w=2) + P('M690,342 V350 M738,342 V350', w=3), person(638, 398, '#D9601E', 1.2), person(786, 400, '#4F7C98', 1.2)]
    o += [P('M322,146 L828,234', st=N, w=7, extra='stroke-linecap="round" opacity=".14"'), flow('M322,146 L828,234', GREEN, w=4.4), flow('M828,246 L322,158', BLUE, w=4.4)]
    o.append(f'<g class="au-bob"><g transform="translate(236,150)">{ua_side()}</g><path d="M284,184 L236,300 H352 Z" fill="{YELLOW}" fill-opacity=".22"></path></g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 2: three different things
FX = (16, 345, 674)
ZIG = ((40, 268), (40, 126), (110, 126), (110, 268), (180, 268), (180, 126), (250, 126), (250, 268))
curve = lambda t: (155 + 98 * math.sin(2 * math.pi * t), 204 + 66 * math.sin(4 * math.pi * t))


def along(pts, t):
    """The place and heading at part t of the way along a line of points."""
    d = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    s = t * sum(d)
    for a, b, l in zip(pts, pts[1:], d):
        if s <= l or b == pts[-1]:
            u = clamp(s / l)
            return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        s -= l


def bez(p, t):
    """A smooth line through the points p (Catmull-Rom), at part t."""
    n = len(p) - 1
    i = min(n - 1, int(t * n))
    u = t * n - i
    a, b, c, d = p[max(0, i - 1)], p[i], p[i + 1], p[min(n, i + 2)]
    f = lambda k: .5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u * u + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u ** 3)
    return f(0), f(1)


ROUTE3 = ((28, 236), (76, 236), (104, 266), (155, 276), (206, 266), (234, 236), (282, 236))


def two():
    o = []
    for x in FX:
        o += [Q(x, 40, 310, 384, CARD, 16, 2.6), Q(x + 14, 94, 282, 212, '#C6D6BE', 8, 2), Q(x + 14, 94, 96, 212, '#B5C8AC', 8, 0), Q(x + 206, 94, 90, 130, '#D6E0C6', 8, 0), P(f'M{x + 14},262 Q{x + 120},232 {x + 296},268', st='#8DB9D6', w=8)]
    a, b, c = FX
    o += [P('M' + ' L'.join(f'{a + p[0]:.1f},{p[1]:.1f}' for p in [curve(k / 60) for k in range(61)]), st='#FFFFFF', w=3, extra='opacity=".8"')]
    o += [P('M' + ' L'.join(f'{b + x},{y}' for x, y in ZIG), st=BLUE, w=3.4, extra='stroke-dasharray="9 7"'), ''.join(C(b + x, y, 6, '#FFFFFF', 2.4) for x, y in ZIG)]
    o += [P(f'M{c + 28},236 H{c + 282}', st=BLUE, w=3.4, extra='stroke-dasharray="9 7"'), C(c + 28, 236, 6, '#FFFFFF', 2.4), C(c + 282, 236, 6, '#FFFFFF', 2.4), P('M' + ' L'.join(f'{c + x:.1f},{y:.1f}' for x, y in [bez(ROUTE3, k / 40) for k in range(41)]), st=GREEN, w=4.4), storm(c + 155, 180, .86)]
    o += [f'<g class="au-m{i}">{ua_top(.17)}</g>' for i in range(3)]
    # what steers: a stick and a hand, a list, a small computer that thinks
    o += [Q(a + 126, 386, 58, 20, DARK, 5, 2), f'<g class="au-stick" style="transform-origin:{a + 155}px 388px">{P(f"M{a + 155},388 V350", w=8, extra=ROUND)}{C(a + 155, 344, 11, RUST, 2.2)}</g>']
    o += [Q(b + 128, 332, 54, 72, '#FFFFFF', 4, 2.4)] + [C(b + 139, 346 + 15 * i, 4, BLUE, 0) + P(f'M{b + 148},{346 + 15 * i} H{b + 172}', st=GREY, w=3) for i in range(4)]
    o += [Q(c + 129, 342, 52, 52, '#1B2A35', 5, 2.2)] + [P(f'M{c + 138 + 11 * i},334 v8 M{c + 138 + 11 * i},394 v8 M{c + 121},{351 + 11 * i} h8 M{c + 181},{351 + 11 * i} h8', st=GREY, w=3) for i in range(4)] + [P(f'M{c + 142},368 h10 l7,-10 h12 M{c + 152},368 l7,10 h12', st='#5FE08F', w=2.8), C(c + 142, 368, 3.6, '#5FE08F', 0)]
    return ''.join(o)


# ---------------------------------------------------------------- step 3: sense, decide, act
TRI = ((806, 122), (900, 316), (712, 316))


def three():
    o = [cloud(70, 330, 1.0), P('M0,404 Q160,384 330,398 T1000,396 V440 H0 Z', 'url(#auland)', w=2)]
    sat = lambda x, y, r: f'<g transform="translate({x},{y}) rotate({r})">{Q(-9, -11, 18, 22, STEEL, 3, 2)}{Q(-42, -7, 30, 14, "#2F5F96", 1, 1.6)}{Q(12, -7, 30, 14, "#2F5F96", 1, 1.6)}{P("M0,11 V20", w=2)}</g>'
    o += [sat(110, 74, -18), sat(330, 58, 8), sat(520, 84, 22)] + [f'<path class="au-flow" d="M{a},{b} L{c},{d}" stroke="{BLUE}" stroke-width="2.8" fill="none" stroke-linecap="round" opacity=".75"></path>' for a, b, c, d in ((122, 100, 300, 198), (330, 84, 316, 194), (510, 108, 332, 198))]
    o.append(f'<path d="M346,272 L262,398 H444 Z" fill="{YELLOW}" fill-opacity=".3" stroke="{ORANGE}" stroke-width="1.6" stroke-dasharray="6 6"></path>')
    o.append(''.join(f'<path class="au-ring" style="animation-delay:{-.7 * i}s" d="M412,216 Q432,246 412,276" stroke="{RUST}" stroke-width="4" fill="none" stroke-linecap="round"></path>' for i in range(3)))
    o.append(f'<g class="au-bob"><g transform="translate(286,248)">{ua_side()}</g></g>')
    o += [Q(628, 40, 356, 384, CARD, 16, 2.6)]
    for i in range(3):
        (x0, y0), (x1, y1) = TRI[i], TRI[(i + 1) % 3]
        d = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        a, b, c, e = x0 + ux * 62, y0 + uy * 62, x1 - ux * 66, y1 - uy * 66
        o += [P(f'M{a:.0f},{b:.0f} L{c:.0f},{e:.0f}', st=N, w=6, extra=ROUND), P(f'M{c + ux * 14:.0f},{e + uy * 14:.0f} L{c - uy * 11:.0f},{e + ux * 11:.0f} L{c + uy * 11:.0f},{e - ux * 11:.0f} Z', N, w=0)]
    for i, (x, y) in enumerate(TRI):
        o += [C(x, y, 48, '#EAF1F4', 2.6), f'<circle class="au-t{i}" cx="{x}" cy="{y}" r="48" fill="#FBD9BE" stroke="{ORANGE}" stroke-width="5"></circle>']
    (a, b), (c, d), (e, f) = TRI
    o += [P(f'M{a - 30},{b} Q{a},{b - 30} {a + 30},{b} Q{a},{b + 30} {a - 30},{b} Z', '#FFFFFF', w=2.6), C(a, b, 11, BLUE, 2.2), C(a, b, 4.5, DARK, 0)]
    o += [Q(c - 19, d - 19, 38, 38, '#1B2A35', 4, 2)] + [P(f'M{c - 12 + 12 * i},{d - 27} v8 M{c - 12 + 12 * i},{d + 19} v8 M{c - 27},{d - 12 + 12 * i} h8 M{c + 19},{d - 12 + 12 * i} h8', st=GREY, w=3) for i in range(3)] + [C(c, d, 6, '#5FE08F', 0)]
    o += [P(f'M{e - 32},{f + 2} Q{e - 26},{f - 12} {e + 4},{f - 8} V{f + 8} H{e - 28} Q{e - 33},{f + 6} {e - 32},{f + 2} Z', 'url(#aubo)', w=2.2), f'<g class="au-fl" style="transform-origin:{e + 6}px {f}px">{P(f"M{e + 4},{f - 8} L{e + 32},{f - 1} V{f + 3} L{e + 4},{f + 8} Z", ORANGE, w=2.2)}</g>']
    return ''.join(o)


# ---------------------------------------------------------------- step 4: seeing others, from above
def light_top():
    """A light aircraft from above, nose to the left."""
    return (P('M-22,-92 L-4,-90 L2,-14 V14 L-4,90 L-22,92 Q-28,0 -22,-92 Z', '#F4F6F6', w=2.4) + P('M66,-30 H82 V30 H66 Q62,0 66,-30 Z', '#F4F6F6', w=2.2) + P('M-52,-9 Q-20,-15 10,-12 L78,-4 V4 L10,12 Q-20,15 -52,9 Q-58,0 -52,-9 Z', 'url(#axbodyh)', w=2.4)
            + P('M-34,-9 H-14 L-8,-8 V8 L-14,9 H-34 Q-38,0 -34,-9 Z', 'url(#axfin)', w=1.6) + P('M54,0 H84', st=BLUE, w=5) + f'<ellipse cx="-59" cy="0" rx="3.5" ry="28" fill="{DARK}" fill-opacity=".5"></ellipse>')


Y4 = 176
off4 = smooth((0, 0), (.22, 0), (.42, 1), (.62, 1), (.84, 0), (1, 0))
ux4 = lambda t: 70 + 800 * t
lx4 = lambda t: 1010 - 900 * t
uy4 = lambda t: Y4 + 156 * off4(t)


def four():
    o = [P('M0,0 H1000 V440 H0 Z', '#CFDCCB', w=0), ''.join(P(d, c, w=0) for d, c in (('M0,0 H190 L150,440 H0 Z', '#C3D3BD'), ('M430,0 H700 L660,440 H400 Z', '#D8E1CC'), ('M860,0 H1000 V440 H890 Z', '#C3D3BD'))), P('M0,392 Q260,350 520,396 T1000,372', st='#9CC1DA', w=16)]
    o += [P(f'M70,{Y4} H930', st=N, w=2.4, extra='stroke-dasharray="4 9" opacity=".5"'), P('M' + ' L'.join(f'{ux4(k / 60):.1f},{uy4(k / 60):.1f}' for k in range(61)), st=GREEN, w=4.4, extra='stroke-dasharray="12 9"')]
    o.append(f'<g class="au-l4"><circle r="86" fill="{RED}" fill-opacity=".1" stroke="{RED}" stroke-width="2.6" stroke-dasharray="9 8"></circle>' + ''.join(f'<circle class="au-sig" style="animation-delay:{-.8 * i}s" r="60" fill="none" stroke="{BLUE}" stroke-width="3"></circle>' for i in range(3)) + f'<g transform="scale(.8)">{light_top()}</g></g>')
    o.append(f'<g class="au-u4"><path class="au-see" d="M36,0 L330,-78 Q352,0 330,78 Z" fill="{YELLOW}" fill-opacity=".38"></path>{ua_top(.37)}</g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 5: the link is lost
HOME, FAR = (150, 336), (560, 150)
OUT5 = ((150, 336), (260, 250), (400, 180), (560, 150))
BACK5 = ((560, 150), (590, 232), (500, 312), (330, 350), (150, 336))


def pos5(t):
    if t < .36:
        return bez(OUT5, t / .36)
    if t < .66:                                            # two turns of waiting, starting where it lost the link
        a = 4 * math.pi * (t - .36) / .3
        return 560 + 46 * math.sin(a), 150 + 46 - 46 * math.cos(a)
    if t < .94:
        return bez(BACK5, (t - .66) / .28)
    return HOME


def head5(t):
    t = min(t, .935)
    (a, b), (c, d) = pos5(t), pos5(t + .004)
    return math.degrees(math.atan2(d - b, c - a))


def unwrap(f, n):
    """Angles at 0..n without jumps of a full turn, so that the aircraft never spins round between two frames."""
    v = [f(0)]
    for i in range(1, n + 1):
        a = f(i / n)
        v.append(a + 360 * round((v[-1] - a) / 360))
    return v


def five():
    o = [P('M0,0 H1000 V440 H0 Z', '#CFDCCB', w=0), ''.join(P(d, c, w=0) for d, c in (('M0,0 H250 L200,210 L0,250 Z', '#C3D3BD'), ('M470,0 H760 L720,200 L440,170 Z', '#D8E1CC'), ('M300,440 L360,250 L640,280 L700,440 Z', '#C3D3BD'))), P('M640,440 Q700,300 800,250 T1000,150', st='#9CC1DA', w=22)]
    houses = ''.join(Q(x, y, 24, 18, '#E4D3BE', 2, 1.8) + P(f'M{x},{y + 9} h24', st=RUST, w=2.4) for x, y in ((846, 306), (884, 322), (922, 300), (860, 346), (902, 360), (944, 340), (828, 374), (938, 384)))
    o += [houses, P('M52,60 H720 L760,150 L700,250 L620,400 H52 Z', st=RUST, w=3.6, extra='stroke-dasharray="14 9" stroke-linejoin="round"')]
    o += [P('M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in [bez(OUT5, k / 30) for k in range(31)]), st=BLUE, w=3.4, extra='stroke-dasharray="9 7"'), C(560, 196, 46, 'none', 3.4, st=ORANGE), P('M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in [bez(BACK5, k / 30) for k in range(31)]), st=GREEN, w=4, extra='stroke-dasharray="9 7"')]
    pad = lambda x, y, c: C(x, y, 30, c, 2.6) + C(x, y, 22, 'none', 2.4, st='#FFFFFF')
    o += [pad(*HOME, '#4F6B7C'), P('M140,346 V332 L150,322 L160,332 V346 Z', '#FFFFFF', w=0), pad(420, 96, '#5E8A6B'), P('M410,96 l8,9 l14,-18', st='#FFFFFF', w=4.6, extra=ROUND)]
    # the link: a line from home to the aircraft, green while it works
    o.append(f'<g class="au-lk"><path class="au-flow" d="M0,0 H100" stroke="{GREEN}" stroke-width="4" fill="none" vector-effect="non-scaling-stroke"></path></g>')
    o.append(f'<g class="au-x5"><g transform="translate(330,232)">{C(0, 0, 21, "#FFFFFF", 3, st=RED)}{P("M-9,-9 L9,9 M9,-9 L-9,9", st=RED, w=5, extra=ROUND)}</g></g>')
    o.append(f'<g class="au-u5">{ua_top(.3)}</g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 6: good uses, and how much proof
def six():
    o = []
    X = [16 + 246 * i for i in range(4)]
    for i, x in enumerate(X):
        o += [Q(x, 40, 230, 188, CARD, 14, 2.6), f'<clipPath id="auc{i}"><rect x="{x + 10}" y="50" width="210" height="132" rx="7"></rect></clipPath><g clip-path="url(#auc{i})">', Q(x + 10, 50, 210, 132, '#CFE0EA', 0, 0)]
        if i == 0:
            o += [Q(x + 10, 160, 210, 24, '#A9BA9B', 0, 0), pylon(x + 58, 164, 86), pylon(x + 178, 164, 86)] + [P(f'M{x + 58 + d},{92} Q{x + 118 + d},108 {x + 178 + d},92', w=1.4) for d in (-22, 22)]
        if i == 1:
            o += [P(f'M{x + 10},112 L{x + 90},100 L{x + 220},118 V184 H{x + 10} Z', '#B5C8AC', w=0), P(f'M{x + 90},100 L{x + 220},118 V150 L{x + 70},140 Z', '#E0D7A8', w=0), P(f'M{x + 10},150 L{x + 70},140 L{x + 150},148 L{x + 120},184 H{x + 10} Z', '#8FB08A', w=0)] + [P(f'M{x + 40 + 26 * k},112 V184', st='#FFFFFF', w=1.4, extra='opacity=".7"') for k in range(7)] + [P(f'M{x + 10},{128 + 18 * k} H{x + 220}', st='#FFFFFF', w=1.4, extra='opacity=".7"') for k in range(4)]
        if i == 2:
            o += [P(f'M{x + 10},150 L{x + 70},116 L{x + 130},146 L{x + 180},122 L{x + 220},142 V184 H{x + 10} Z', '#8FA386', w=0)] + [P(f'M{x + a},168 l11,-28 l11,28 Z', '#5E7F5F', w=1.4) for a in (24, 44, 66, 168, 190)] + [f'<g class="au-fire" style="transform-origin:{x + 126}px 170px">{P(f"M{x + 106},170 Q{x + 98},148 {x + 114},140 Q{x + 116},124 {x + 128},116 Q{x + 132},134 {x + 142},140 Q{x + 156},152 {x + 146},170 Z", ORANGE, w=1.6)}{P(f"M{x + 116},170 Q{x + 114},154 {x + 126},144 Q{x + 138},156 {x + 136},170 Z", YELLOW, w=0)}</g>'] + [f'<circle class="au-smk" style="animation-delay:{-.8 * k}s" cx="{x + 130}" cy="112" r="10" fill="#6B7F8D" fill-opacity=".5"></circle>' for k in range(4)]
        if i == 3:
            o += [Q(x + 10, 164, 210, 20, '#A9BA9B', 0, 0), Q(x + 134, 116, 66, 48, '#F7F5EF', 2, 2), P(f'M{x + 128},116 H{x + 206}', w=3.4), Q(x + 158, 124, 18, 18, '#FFFFFF', 2, 1.2), P(f'M{x + 167},127 v12 M{x + 161},133 h12', st=RED, w=4), Q(x + 160, 148, 14, 16, FIN, 0, 0)]
            o.append(f'<g class="au-box"><path d="M{x + 60},104 L{x + 44},82 Q{x + 60},66 {x + 76},82 Z" fill="{ORANGE}" stroke="{N}" stroke-width="1.6"></path><path d="M{x + 44},82 L{x + 54},106 M{x + 76},82 L{x + 66},106" stroke="{N}" stroke-width="1.2"></path>{Q(x + 51, 104, 18, 14, "#FFFFFF", 1, 1.6)}{P(f"M{x + 60},107 v8 M{x + 56},111 h8", st=RED, w=2.6)}</g>')
        o += [f'<g class="au-f{i}"><g transform="translate({x + 100},78) scale(.3)">{ua_side()}</g></g>', '</g>', Q(x + 10, 50, 210, 132, 'none', 7, 2)]
    o += [Q(16, 246, 968, 178, CARD, 14, 2.6)]
    for i, (x, h) in enumerate(((236, 26), (520, 62), (804, 112))):
        o += [Q(x, 390 - h, 56, h, (GREEN, YELLOW, RUST)[i], 4, 2.4), P(f'M{x - 40},390 H{x + 150}', w=2.4)]
        k = (1, 3, 6)[i]
        o += [person(x + 76 + 14 * j, 389, ('#4F7C98', '#B7713F', '#5E8A6B', '#8A6A92', '#C09A3E', '#6C7E8C')[j], .78) for j in range(k)]
    return ''.join(o)


def svg():
    o = [sky(), defs()] + [f'<g class="au-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, three, four, five, six))]
    a, b, c = (x + 155 for x in FX)
    L = [(236, 72, 'middle', 1, .4, 'ua'), (580, 166, 'middle', 1, 1, 'link'), (900, 286, 'middle', 1, 1.6, 'gs'), (690, 426, 'middle', 1, 2.2, 'rp'),
         (a, 76, 'middle', 2, .4, 'rc'), (b, 76, 'middle', 2, .9, 'auto'), (c, 76, 'middle', 2, 1.4, 'auton'), (a, 330, 'middle', 2, .7, 'rc2'), (b, 326, 'middle', 2, 1.2, 'auto2'), (c, 326, 'middle', 2, 1.7, 'auton2'),
         (220, 40, 'middle', 3, .4, 'sat'), (452, 392, 'start', 3, .9, 'cam'), (436, 206, 'start', 3, 1.4, 'rad'), (806, 66, 'middle', 3, .6, 'sense'), (900, 390, 'middle', 3, 1.1, 'dec'), (712, 390, 'middle', 3, 1.6, 'act'),
         (30, 46, 'start', 4, .4, 'look'), (250, 374, 'middle', 4, 1, 'aside'), (970, 46, 'end', 4, 1.6, 'free'),
         (150, 392, 'middle', 5, .4, 'home'), (624, 200, 'start', 5, 1.2, 'wait'), (470, 370, 'middle', 5, 1.6, 'back'), (420, 52, 'middle', 5, 2, 'land'), (776, 130, 'start', 5, 2.4, 'fence'),
         (131, 212, 'middle', 6, .3, 'j1'), (377, 212, 'middle', 6, .6, 'j2'), (623, 212, 'middle', 6, .9, 'j3'), (869, 212, 'middle', 6, 1.2, 'j4'), (36, 276, 'start', 6, 1.5, 'proof'), (276, 412, 'middle', 6, 1.8, 'p1'), (560, 412, 'middle', 6, 2.1, 'p2'), (844, 412, 'middle', 6, 2.4, 'p3')]
    o.append(labels('au', L, {k: 'sm' for k in ('rc2', 'auto2', 'auton2', 'j1', 'j2', 'j3', 'j4', 'p1', 'p2', 'p3', 'sat', 'cam', 'rad', 'home', 'wait', 'back', 'land', 'fence')}))
    o.append('<g class="au-x5">' + labels('au', [(330, 280, 'middle', 5, 0, 'lost')]) + '</g>')
    return wrap_svg(''.join(o))


on = lambda a, b, e=.03: lambda t: f'opacity:{(clamp((t - a) / e) if a > 0 else 1) * (clamp((b - t) / e) if b < 1 else 1):.2f}'
H5, H1 = unwrap(head5, 90), unwrap(lambda t: math.degrees(math.atan2(curve(t + .002)[1] - curve(t)[1], curve(t + .002)[0] - curve(t)[0])), 60)


def m1(t):
    x, y = curve(t)
    return f'transform:translate({FX[0] + x:.1f}px,{y:.1f}px) rotate({H1[round(t * 60)]:.1f}deg)'


def zig(t):
    x, y, _ = along(ZIG, clamp(t / .94))
    n = 80
    return x, y


ZH = unwrap(lambda t: sum(along(ZIG, clamp((t + d) / .94, 0, .9999))[2] for d in (-.008, 0, .008)) / 3, 90)


def m2(t):
    x, y = zig(t)
    return f'transform:translate({FX[1] + x:.1f}px,{y:.1f}px) rotate({ZH[round(t * 90)]:.1f}deg);opacity:{clamp(t / .03) * clamp((1 - t) / .03):.2f}'


def m3(t):
    u = clamp(t / .94)
    (x, y), (p, q) = bez(ROUTE3, min(u, .99)), bez(ROUTE3, min(u, .99) + .01)
    return f'transform:translate({FX[2] + x:.1f}px,{y:.1f}px) rotate({math.degrees(math.atan2(q - y, p - x)):.1f}deg);opacity:{clamp(t / .03) * clamp((1 - t) / .03):.2f}'


def link5(t):
    x, y = pos5(t)
    dx, dy = x - HOME[0], y - HOME[1]
    return f'transform:translate({HOME[0]}px,{HOME[1]}px) rotate({math.degrees(math.atan2(dy, dx)) if t < .9 else 0:.2f}deg) scaleX({max(.01, (math.hypot(dx, dy) - 30) / 100):.3f});opacity:{clamp((.36 - t) / .015) * clamp((t - .03) / .02):.2f}'


hd4 = lambda t: math.degrees(math.atan2(uy4(min(1, t + .01)) - uy4(max(0, t - .01)), 16))

CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'au-s{k}', [k]) for k in range(1, 7)),
    f'{S} .au-flow{{stroke-dasharray:12 10;animation:au-run 1s linear infinite}}@keyframes au-run{{to{{stroke-dashoffset:-44}}}}',
    f'{S} .au-pr{{animation:au-pr .5s linear infinite}}@keyframes au-pr{{' + ''.join(f'{i * 10}%{{transform:scaleY({math.cos(2 * math.pi * i / 10):.3f})}}' for i in range(11)) + '}',
    f'{S} .au-bob{{animation:au-bob 6s ease-in-out infinite alternate}}@keyframes au-bob{{from{{transform:translateY(-5px)}}to{{transform:translateY(6px)}}}}',
    loop('au-m0', m1, .1, 9, 60), loop('au-m1', m2, .4, 11, 90), loop('au-m2', m3, .5, 8, 50),
    loop('au-stick', lambda t: f'transform:rotate({22 * math.cos(2 * math.pi * t * 2 + .6):.1f}deg)', .1, 9, 40), f'{S} .au-bolt{{animation:au-bolt 3s linear infinite}}@keyframes au-bolt{{0%,8%,16%,100%{{opacity:1}}4%,12%{{opacity:.25}}}}',
    f'{S} .au-ring{{animation:au-ring 2.1s linear infinite}}@keyframes au-ring{{0%{{transform:translateX(0);opacity:0}}15%{{opacity:.9}}100%{{transform:translateX(120px);opacity:0}}}}{S} .au-ring:nth-of-type(2){{transform:translateX(26px)}}{S} .au-ring:nth-of-type(3){{transform:translateX(52px)}}',
    ''.join(loop(f'au-t{i}', lambda t, i=i: f'opacity:{clamp(min((t - i / 3) / .04, ((i + 1) / 3 - t) / .04)):.2f}', .15, 4.5, 48) for i in range(3)), loop('au-fl', lambda t: f'transform:rotate({-22 * math.sin(math.pi * clamp((t - .66) / .34)):.1f}deg)', .15, 4.5, 40),
    loop('au-u4', lambda t: f'transform:translate({ux4(t):.1f}px,{uy4(t):.1f}px) rotate({.8 * hd4(t):.1f}deg);opacity:{clamp(t / .03) * clamp((1 - t) / .03):.2f}', .34, 10, 70), loop('au-l4', lambda t: f'transform:translate({lx4(t):.1f}px,{Y4}px);opacity:{clamp(t / .03) * clamp((1 - t) / .03):.2f}', .34, 10, 40),
    loop('au-see', on(.0, .5), .34, 10, 40), f'{S} .au-sig{{opacity:.3;animation:au-sig 2.4s linear infinite}}@keyframes au-sig{{0%{{transform:scale(.3);opacity:.8}}100%{{transform:scale(2.4);opacity:0}}}}',
    loop('au-u5', lambda t: f'transform:translate({pos5(t)[0]:.1f}px,{pos5(t)[1]:.1f}px) rotate({H5[round(t * 90)]:.1f}deg);opacity:{clamp(t / .02) * clamp((1 - t) / .02):.2f}', .5, 14, 90), loop('au-lk', link5, .5, 14, 90), loop('au-x5', on(.36, .95, .02), .5, 14, 60),
    f'{S} .au-fire{{animation:au-fire .7s ease-in-out infinite alternate}}@keyframes au-fire{{from{{transform:scale(1,.92)}}to{{transform:scale(.97,1.08)}}}}{S} .au-smk{{animation:au-smk 3.2s linear infinite}}@keyframes au-smk{{0%{{transform:translateY(10px);opacity:0}}20%{{opacity:.6}}100%{{transform:translate(34px,-60px);opacity:0}}}}',
    ''.join(loop(f'au-f{i}', lambda t, d=d: f'transform:translateX({-150 + 330 * ((t + d) % 1):.0f}px);opacity:{clamp(((t + d) % 1) / .04) * clamp((1 - (t + d) % 1) / .04):.2f}', r, 9, 50) for i, (d, r) in enumerate(((0, .5), (.3, .2), (.15, .2), (.45, .15)))),
    loop('au-box', lambda t: f'transform:translateY({-26 + 62 * clamp(t / .8):.1f}px);opacity:{clamp(t / .06) * clamp((1 - t) / .06):.2f}', .4, 5, 40),
])

ENTRY = """{ id: 'autonomy', cls: 'an-autonomy', ms: 11000, words: ['uas', 'remote-pilot', 'autonomous', 'detect-and-avoid', 'lost-link', 'geofence', 'autopilot'], title: t('Flying without a pilot on board'), steps: [
      [t('No pilot on board, but someone in charge'), t('The aircraft, the ground station and the radio link between them work as one system. On the ground a remote pilot watches over the flight, sometimes from very far away. The pilot and the operator stay responsible, just as if someone sat in the cockpit.')],
      [t('Three different things'), t('With remote control, a person steers. An automatic aircraft follows a plan made beforehand, like an autopilot. An autonomous one can choose for itself what to do when something unexpected happens, such as a storm in its way.')],
      [t('Sense, decide, act'), t('Satellites tell the aircraft where it is. Cameras, radar and other sensors tell it what is around it. The computer compares all this with the plan and moves the controls. Then it starts again, many times a second.')],
      [t('Seeing others'), t('A pilot looks out of the window and gives way. An aircraft without a pilot on board needs another way. It listens for the signals of other aircraft, looks for them with its sensors and moves aside in time.')],
      [t('If the link is lost'), t('The aircraft must know beforehand what to do. It may wait for a while, fly back or land in a safe place. It also has a line on the map that it must not cross. A weak battery or a failed motor needs a plan too.')],
      [t('Trust has to be earned'), t('Long, dull or dangerous jobs suit these aircraft well: checking power lines, mapping, watching fires, bringing medicine. The more people could be hurt if something goes wrong, the more proof the authorities ask for.')]],
    now: { when: t('Checked in December 2026'), items: [
      [2, t('Mapping, checking power lines and watching fires. Many of these flights need a special permit.')],
      [2, t('Medicine carried by small uncrewed aircraft, in some countries.')],
      [1, t('Cargo aircraft without a pilot on board.')],
      [1, t('Long flights out of the pilot’s sight as an everyday thing. In several countries the rules for them are still being made.')],
      [0, t('Airliners full of passengers and without a pilot.')]] } },"""

LABELS = ("au_ua: t('Uncrewed aircraft'), au_link: t('Radio link'), au_gs: t('Ground station'), au_rp: t('Remote pilot'), "
          "au_rc: t('Remote control'), au_auto: t('Automatic'), au_auton: t('Autonomous'), au_rc2: t('A person steers'), au_auto2: t('It follows a plan'), au_auton2: t('It finds a new way'), "
          "au_sat: t('Satellites'), au_cam: t('Camera'), au_rad: t('Radar'), au_sense: t('Sense'), au_dec: t('Decide'), au_act: t('Act'), "
          "au_look: t('It looks and listens'), au_aside: t('It moves aside'), au_free: t('This space stays free'), "
          "au_home: t('Home'), au_lost: t('Link lost'), au_wait: t('It waits'), au_back: t('It flies back'), au_land: t('Safe landing place'), au_fence: t('Never past this line'), "
          "au_j1: t('Power lines'), au_j2: t('Maps'), au_j3: t('Watching fires'), au_j4: t('Medicine'), au_proof: t('Proof needed'), au_p1: t('Hardly anyone near'), au_p2: t('Some people near'), au_p3: t('Many people near')")

TERMS = [
    ('uas', 'Airframe', 'Uncrewed aircraft system', 'An aircraft without a pilot on board, together with its ground station and the link between them. Often shortened to UAS.', None, ['uncrewed aircraft system', 'UAS']),
    ('remote-pilot', 'Airport and safety', 'Remote pilot', 'The person on the ground who is in charge of an aircraft without a pilot on board.', None, ['remote pilot', 'remote pilots']),
    ('autonomous', 'Systems', 'Autonomous', 'Able to choose for itself what to do when something unexpected happens. An automatic system only follows the plan it was given.', None, ['autonomous']),
    ('detect-and-avoid', 'Airport and safety', 'Detect and avoid', 'The way an aircraft without a pilot on board finds others and moves out of their way. It replaces the pilot who looks out.', None, ['detect and avoid']),
    ('lost-link', 'Airport and safety', 'Lost link', 'When the radio link between the ground and an uncrewed aircraft breaks. The aircraft then follows a plan made beforehand.', None, ['lost link']),
    ('geofence', 'Systems', 'Geofence', 'A line on the map, stored in the aircraft’s computer, that the aircraft must not cross.', None, ['geofence']),
]

DEEP = r"""{
      eqs: [
        ['t = d / (v_1 + v_2)', t('Time until they meet'), t('t equals d divided by v one plus v two'),
          t('When two aircraft fly towards each other, their speeds add up.')],
        ['s = ½ a t²', t('How far it moves aside'), t('s equals one half times a times t squared'),
          t('Twice the time gives four times the distance. So seeing the other aircraft early helps a lot.')],
        ['t = √(2 s / a)', t('Time for a move aside'), t('t equals the square root of two s divided by a'),
          t('a is how hard it can turn or climb. For a gentle turn it is about 2 m/s².')],
        ['t = 2 h / c', t('Shortest delay through a satellite'), t('t equals two h divided by c'),
          t('Radio waves travel at the speed of light, 300,000 km a second. They go up to the satellite and down again.')]],
      sym: [['t', t('Time'), 's'], ['d', t('Distance between the aircraft'), 'm'], ['v_1, v_2', t('Speeds of the two aircraft'), 'm/s'], ['s', t('Distance aside'), 'm'], ['a', t('Sideways acceleration'), 'm/s²'], ['h', t('Height of the satellite'), 'm'], ['c', t('Speed of light'), 'm/s']],
      words: t('Engineers like simple rules that can be checked. A computer that always does the same thing in the same situation is easier to test than one that has learned from examples. That is why the parts that keep people safe are often kept simple, while clever software helps with things like finding a cracked insulator in a picture.'),
      exH: t('Worked example: a drone at 25 m/s meets a light aircraft at 60 m/s, head on'),
      ex: [t('They come closer by 25 + 60 = 85 m every second. Seen from 2 km away, that leaves 2,000 ÷ 85 = 23.5 s.'),
        t('Finding the other aircraft, deciding and starting to turn takes, say, 5 s. That leaves 18.5 s.'),
        t('Moving 150 m aside at 2 m/s² takes √(2 × 150 ÷ 2) = 12.2 s. That is enough.'),
        t('Seen from only 1 km away, there are 11.8 s, and after the first 5 s only 6.8 s. That is too little.'),
        t('Through a satellite 35,786 km up, a command needs at least 2 × 35,786 ÷ 300,000 = 0.24 s, and the answer needs as long again. So the aircraft must keep itself steady.')],
      calc: { note: t('Two aircraft fly straight towards each other. The 150 m aside is an example, not a rule.'),
        inputs: [{ k: 'a', label: t('Speed of the drone'), min: 5, max: 60, step: 1, val: 25, unit: 'm/s' },
          { k: 'b', label: t('Speed of the other aircraft'), min: 20, max: 120, step: 5, val: 60, unit: 'm/s' },
          { k: 'd', label: t('It sees the other aircraft from'), min: 0.5, max: 8, step: 0.1, val: 2, unit: 'km' },
          { k: 'w', label: t('Time to notice and decide'), min: 1, max: 20, step: 1, val: 5, unit: 's' }],
        run: (x, U) => { const r = U.P.avoid(x.a, x.b, x.d * 1000, x.w, 2);
          return { rows: [[t('Time until they meet'), U.nf(r.t, 1) + ' s'], [t('Time left to move'), U.nf(r.left, 1) + ' s'], [t('It gets aside by'), U.nf(r.s) + ' m']],
            say: r.s >= 150 ? t('That is more than 150 m: enough room.') : t('That is less than 150 m: too close. It must see farther or decide faster.') }; } },
      src: [[t('NASA: Detect and avoid, work on uncrewed aircraft among others (2018)'), 'https://ntrs.nasa.gov/api/citations/20180007352/downloads/20180007352.pdf', t('sensors replace the pilot’s eyes')],
        [t('NASA: What happens when the link is lost (2024)'), 'https://ntrs.nasa.gov/api/citations/20240007906/downloads/Initial_Assessment_of_LC2L_Procedures.pdf', t('the plan is stored in the aircraft')],
        [t('EASA: drone flights that need a permit (specific category)'), 'https://www.easa.europa.eu/en/domains/drones-air-mobility/operating-drone/specific-category-civil-drones', t('more risk, more proof')]] }"""

QUIZ = r"""[
  [t('What is the difference between automatic and autonomous?'), t('An autonomous aircraft can choose what to do when something unexpected happens.'),
   [t('There is none.'), t('Automatic aircraft have no computer.'), t('Autonomous aircraft are always larger.')],
   t('An automatic aircraft only follows the plan it was given.'), 2],
  [t('What should an uncrewed aircraft do if the radio link is lost?'), t('Follow a plan made beforehand.'),
   [t('Switch off its motor.'), t('Climb until someone finds it.'), t('Fly on for ever.')],
   t('It may wait, fly back or land in a safe place.'), 5],
  [t('Why is it hard for an uncrewed aircraft to give way to others?'), t('Nobody on board can look out.'),
   [t('It is not allowed to use a radio.'), t('It always flies too slowly.'), t('Other aircraft are invisible.')],
   t('It must find the others by their signals and with its own sensors.'), 4],
  [t('Who is responsible for a flight without a pilot on board?'), t('The remote pilot and the operator.'),
   [t('Nobody.'), t('The satellite.'), t('The people below.')],
   t('Someone is always in charge, even if that person is far away.'), 1],
  [t('Which job suits an uncrewed aircraft well?'), t('Checking long power lines.'),
   [t('Serving meals.'), t('Repairing engines.'), t('Selling tickets.')],
   t('Long, dull or dangerous jobs suit it best.'), 6]]"""

if __name__ == '__main__':
    install('autonomy', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
