"""How it works: lighter than air (an-balloon). Why a balloon rises (step 1), Paris in 1783 (2), airships (3), up and down
(4), going with the wind (5) and balloons today (6). The first of the history lessons, with the time strip under the drawing.

    python3 tools/drawings/lesson_balloon.py

The numbers behind the drawings: at 10 °C outside and 100 °C inside, a cubic metre of air weighs 1.25 and 0.95 kg, so the
two boxes of step 1 hold 25 and 19 dots.
"""
import math
import random

import lesson_axes as ax
from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lessonkit import (N, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, GREY, STRIP_H, sky, cloud, labels, step_css, show_css, strip, wrap_svg, install)

S = '.an.an-balloon'
CARD, STEEL, DARK, CREAM = '#FFFDF8', '#B9C6CE', '#2A3F4E', '#F6EFDD'
SHIRT = ['#4F7C98', '#B7713F', '#5E8A6B', '#8A6A92', '#C09A3E', '#6C7E8C']
FACE = ['#E8B993', '#8C5B3C', '#F0CBA8', '#C48B62', '#6F4630', '#DDA77F']
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
flow = lambda d, c=BLUE, cls='', w=4: f'<path class="bl-flow {cls}" d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round"></path>'


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a[0]}"' if a else '') + '></stop>' for o, c, *a in st) + '</linearGradient>'
    rad = lambda i, *st: f'<radialGradient id="{i}" cx=".36" cy=".3" r=".8">' + ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"></stop>' for o, c, a in st) + '</radialGradient>'
    return (ax.defs() + '<defs>' + rad('blsh', (0, '#FFFFFF', .5), (.45, '#FFFFFF', 0), (1, '#0B2233', .34)) + lin('blwk', 0, (0, '#8A5A2E'), (.35, '#D9A768'), (1, '#8A5A2E')) + lin('blwarm', 1, (0, '#F6B26B'), (1, '#FBE3BE'))
            + lin('bldawn', 1, (0, '#8FB4CF'), (.5, '#F3D9B4'), (.85, '#F4B27C')) + lin('blland', 1, (0, '#B4C3A8'), (1, '#8FA386')) + lin('blship', 1, (0, '#C9D3D9'), (.25, '#FFFFFF'), (.6, '#E2E6E6'), (1, '#8C9FAB')) + lin('blriver', 1, (0, '#A9C8D8'), (1, '#7FA9BF')) + '</defs>')


# ---- a balloon: (0, 0) is the middle of the envelope, r its radius; the mouth is at 1.42 r, the basket below it
def shape(r, k=1., top=1.):
    m = .2 * r * k
    a = r * k
    return (f'M{-m:.1f},{1.42 * r:.1f} C{-.5 * a:.1f},{1.06 * r:.1f} {-a:.1f},{.62 * r:.1f} {-a:.1f},0 C{-a:.1f},{-.58 * r:.1f} {-.56 * a:.1f},{-r * top:.1f} 0,{-r * top:.1f} '
            f'C{.56 * a:.1f},{-r * top:.1f} {a:.1f},{-.58 * r:.1f} {a:.1f},0 C{a:.1f},{.62 * r:.1f} {.5 * a:.1f},{1.06 * r:.1f} {m:.1f},{1.42 * r:.1f} Z')


def envelope(r, c1, c2, w=2.6, bands=True):
    o = [P(shape(r), c1, w=0)] + [P(shape(r, k), c, w=0) for k, c in ((.82, c2), (.52, c1), (.18, c2))]
    if bands:
        o.append(''.join(P(shape(r, k), st=N, w=w * .3, extra='opacity=".35"') for k in (.82, .52, .18)))
    return ''.join(o) + P(shape(r), 'url(#blsh)', w=w)


def flame(y, h, cls='bl-fl'):
    return f'<g class="{cls}" style="transform-origin:0 {y}px">{P(f"M0,{y - h} Q{h * .34:.1f},{y - h * .42:.1f} {h * .2:.1f},{y - 2} Q0,{y + 4} {-h * .2:.1f},{y - 2} Q{-h * .34:.1f},{y - h * .42:.1f} 0,{y - h} Z", "#F08A2C", w=0)}{P(f"M0,{y - h * .66:.1f} Q{h * .17:.1f},{y - h * .3:.1f} {h * .1:.1f},{y - 2} Q0,{y + 2} {-h * .1:.1f},{y - 2} Q{-h * .17:.1f},{y - h * .3:.1f} 0,{y - h * .66:.1f} Z", "#FFE9A8", w=0)}</g>'


def head(x, y, i, h=1.):
    return P(f'M{x - 6 * h:.1f},{y} V{y - 13 * h:.1f} Q{x:.1f},{y - 19 * h:.1f} {x + 6 * h:.1f},{y - 13 * h:.1f} V{y} Z', SHIRT[i % 6], w=0) + C(x, round(y - 22 * h, 1), round(5.4 * h, 1), FACE[i % 6], 1)


def basket(r, fl='bl-fl', crew=(0, 1)):
    """Ropes, burner, people and basket under a balloon of radius r."""
    k, y0, y1 = r / 100, 1.42 * r, 1.86 * r
    b = 15 * k
    o = [P(f'M{-.2 * r:.1f},{y0:.1f} L{-b:.1f},{y1:.1f} M{.2 * r:.1f},{y0:.1f} L{b:.1f},{y1:.1f} M{-.07 * r:.1f},{y0:.1f} L{-b * .5:.1f},{y1:.1f} M{.07 * r:.1f},{y0:.1f} L{b * .5:.1f},{y1:.1f}', w=max(1, 1.5 * k))]
    o.append(flame(round(1.6 * r, 1), round(.34 * r, 1), fl) + Q(round(-6 * k, 1), round(1.6 * r, 1), round(12 * k, 1), round(7 * k, 1), DARK, 1, 0))
    o += [head((-7 if j == 0 else 7) * k, round(y1 + 3 * k, 1), i, k) for j, i in enumerate(crew)]
    o.append(P(f'M{-b - k:.1f},{y1:.1f} H{b + k:.1f} L{b - 1.5 * k:.1f},{y1 + 23 * k:.1f} Q0,{y1 + 26 * k:.1f} {-b + 1.5 * k:.1f},{y1 + 23 * k:.1f} Z', 'url(#blwk)', w=max(1.2, 2 * k)) + P(f'M{-b:.1f},{y1 + 7 * k:.1f} H{b:.1f} M{-b + k:.1f},{y1 + 14 * k:.1f} H{b - k:.1f}', st='#6E451F', w=max(.8, 1.1 * k)) + P(f'M{-b - 2 * k:.1f},{y1:.1f} H{b + 2 * k:.1f}', st='#6E451F', w=3.4 * k, extra=ROUND))
    return ''.join(o)


balloon = lambda r, c1=RUST, c2=CREAM, fl='bl-fl', crew=(0, 1): envelope(r, c1, c2) + basket(r, fl, crew)


def dots(n, ok, box, gap, seed, r=5, c=BLUE, cls='bl-j'):
    """n dots of air inside ok(x, y), at least gap apart."""
    rnd, out, t = random.Random(seed), [], 0
    while len(out) < n and t < 40000:
        t += 1
        x, y = rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3])
        if ok(x, y) and all((x - a) ** 2 + (y - b) ** 2 > gap * gap for a, b in out):
            out.append((x, y))
    assert len(out) == n, (len(out), n)
    return ''.join(f'<circle class="{cls}{i % 3}" cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{c}"></circle>' for i, (x, y) in enumerate(out))


def inside(x, y, r, pad=0):
    """Is (x, y) inside the envelope of radius r?"""
    if y <= 0:
        return (x / (r - pad)) ** 2 + (y / (r - pad)) ** 2 < 1
    if y > 1.42 * r - pad:
        return False
    return abs(x) < r * (1 - .8 * (y / (1.42 * r)) ** 1.75) - pad


# ---------------------------------------------------------------- step 1: why it rises
def one():
    r, cx, cy = 136, 292, 160
    o = [f'<g transform="translate({cx},{cy})">']
    o.append(dots(118, lambda x, y: not inside(x, y, r, -14) and not (abs(x) < 50 and y > 1.3 * r) and not (y < -104 and abs(x) > 100) and not (x > 175 and -40 < y < 20), (-280, -150, 330, 268), 27, 3))
    o.append(P(shape(r), 'url(#blwarm)', w=0) + dots(26, lambda x, y: inside(x, y, r, 16), (-r, -r, r, 1.4 * r), 31, 8, c=RUST, cls='bl-k'))
    o.append(P(shape(r), st=RUST, w=8) + P(shape(r), st=N, w=1.6, extra='opacity=".5"') + basket(r) + '</g>')
    o.append(f'<g class="bl-lift">{P(f"M{cx - 176},208 V112", st=GREEN, w=13, extra=ROUND)}{P(f"M{cx - 198},116 L{cx - 176},82 L{cx - 154},116 Z", GREEN, w=0)}</g>')
    # the card: two boxes of the same size on a balance
    o += [Q(640, 30, 344, 384, CARD, 16, 2.6)]
    px, py = 812, 236
    o += [P(f'M{px - 8},384 L{px - 5},{py} H{px + 5} L{px + 8},384 Z', 'url(#axmetal)', w=2) + P(f'M{px - 60},384 H{px + 60}', w=6, extra=ROUND)]
    beam = P(f'M{px - 92},{py} H{px + 92}', st=N, w=9, extra=ROUND)
    ok = lambda x, y: True
    bx = lambda dx, n, c, f, sd, cl: f'<g transform="translate({px + dx},{py})"><g class="bl-hang">{P("M0,0 V26", w=2.4)}{Q(-62, 26, 124, 104, f, 6, 2.6)}{dots(n, ok, (-52, 36, 52, 120), 17.5, sd, 5, c, cl)}</g></g>'
    o.append(f'<g class="bl-beam" style="transform-origin:{px}px {py}px">{beam}{bx(-92, 25, BLUE, "#E3EFF5", 5, "bl-j")}{bx(92, 19, RUST, "#FBE3BE", 9, "bl-k")}</g>' + C(px, py, 9, YELLOW, 2.4))
    return ''.join(o)


# ---------------------------------------------------------------- step 2: Paris, 21 November 1783
def house(x, w, h, c, k):
    y = 392 - h
    o = Q(x, y, w, h, c, 0, 1.8, '#5F6F79') + P(f'M{x - 2},{y} L{x + 6},{y - 24} H{x + w - 6} L{x + w + 2},{y} Z', '#5C7383', w=1.8, st='#3F525E')
    o += ''.join(Q(x + 8 + 17 * i, y + 10 + 24 * j, 8, 14, '#5F7E90' if (i + j * 2 + k) % 4 else '#F1D995', 1, .8, '#5F6F79') for i in range(int((w - 8) // 17)) for j in range(int((h - 6) // 24)))
    return o + Q(x + w * .62, y - 38, 8, 18, '#A5694B', 0, 1.4, '#5F6F79')


def hat(x, y, i, h=1.):
    """Someone in the crowd, seen from behind, looking up."""
    return P(f'M{x - 11 * h:.0f},{y} Q{x - 11 * h:.0f},{y - 24 * h:.0f} {x:.0f},{y - 25 * h:.0f} Q{x + 11 * h:.0f},{y - 24 * h:.0f} {x + 11 * h:.0f},{y} Z', ('#3C5364', '#6B4A5C', '#4B5E46', '#7A5B38')[i % 4], w=0) + C(x, round(y - 31 * h), round(7 * h, 1), FACE[i % 6], 0) + P(f'M{x - 14 * h:.0f},{y - 35 * h:.0f} Q{x:.0f},{y - 30 * h:.0f} {x + 14 * h:.0f},{y - 35 * h:.0f} Q{x:.0f},{y - 50 * h:.0f} {x - 14 * h:.0f},{y - 35 * h:.0f} Z', '#22323D', w=0)


def old(r=74):
    """The balloon of 1783: blue and gold, a gallery round its mouth, a fire in the middle, one man on each side."""
    e = envelope(r, '#2F5F8C', '#3B6FA0', 2.4)
    orn = ''.join(P(f'M{-r * w:.0f},{y * r:.0f} Q0,{(y + .13) * r:.0f} {r * w:.0f},{y * r:.0f}', st='#E8C15A', w=4) for y, w in ((-.52, .84), (.36, .95)))
    orn += ''.join(C(round(x * r), round((-.06 + .05 * (1 - abs(x))) * r), round(r * .13 * (1 - .35 * abs(x)), 1), '#E8C15A', 1.4) + C(round(x * r), round((-.06 + .05 * (1 - abs(x))) * r), round(r * .05, 1), '#2F5F8C', 0) for x in (-.72, -.26, .26, .72))
    y = 1.42 * r
    gal = P(f'M{-.36 * r:.0f},{y - 6:.0f} H{.36 * r:.0f} L{.33 * r:.0f},{y + 15:.0f} H{-.33 * r:.0f} Z', '#E8C15A', w=2) + ''.join(P(f'M{x * r:.0f},{y - 5:.0f} V{y + 14:.0f}', st='#A8842F', w=1.6) for x in (-.24, -.12, 0, .12, .24))
    men = head(-.3 * r, y - 4, 0, .62) + head(.3 * r, y - 4, 3, .62)
    return P(f'M{-.3 * r:.0f},{y - 6:.0f} L{-.18 * r:.0f},{1.36 * r:.0f} M{.3 * r:.0f},{y - 6:.0f} L{.18 * r:.0f},{1.36 * r:.0f}', w=1.4) + e + orn + men + flame(y - 4, 20) + gal


def two():
    o = [cloud(110, 92, 1.1), cloud(770, 70, 1.2)]
    far = ''.join(Q(x, 372 - h, 34, h + 20, '#B4C1C8', 0, 0) + P(f'M{x},{372 - h} L{x + 17},{356 - h} L{x + 34},{372 - h} Z', '#93A5B0', w=0) for x, h in zip(range(0, 1000, 34), (30, 44, 26, 38, 52, 34, 28, 46, 36, 30, 48, 40, 26, 36, 50, 32, 44, 28, 38, 46, 30, 42, 34, 50, 28, 40, 36, 30, 46, 34)))
    church = Q(470, 262, 36, 130, '#D9D3C3', 0, 2) + Q(538, 262, 36, 130, '#D9D3C3', 0, 2) + Q(506, 296, 32, 96, '#CFC8B6', 0, 2) + C(522, 322, 11, '#7E98A8', 2) + ''.join(P(f'M{x},{y} V{y - 24} Q{x + 5},{y - 32} {x + 10},{y - 24} V{y} Z', '#5F7E90', w=1.4) for x in (476, 490, 544, 558) for y in (300, 348)) + P('M512,392 V366 Q522,352 532,366 V392 Z', '#6E4B31', w=1.6) + P('M466,262 H510 M534,262 H578', w=4)
    o += [f'<g opacity=".75">{far}</g>', church] + [house(x, w, h, c, k) for k, (x, w, h, c) in enumerate(((0, 74, 92, '#E5DCC6'), (76, 62, 70, '#D8C9AC'), (140, 80, 104, '#EBE3D0'), (222, 58, 78, '#DCCFB6'), (282, 72, 96, '#E5DCC6'), (356, 88, 66, '#D8C9AC'), (598, 72, 84, '#EBE3D0'), (672, 60, 108, '#DCCFB6'), (734, 82, 74, '#E5DCC6'), (818, 66, 98, '#D8C9AC'), (886, 114, 82, '#EBE3D0')))]
    o += [P('M0,392 H1000 V440 H0 Z', 'url(#blriver)', w=0) + P('M0,392 H1000', st='#8C8672', w=6) + ''.join(P(f'M{x},{y} h{w}', st='#FFFFFF', w=2, extra='opacity=".6"') for x, y, w in ((60, 410, 60), (240, 404, 44), (420, 414, 70), (610, 405, 50), (800, 412, 66), (930, 404, 40)))]
    o.append(f'<g class="bl-paris"><g class="bl-bob">{P("M4,82 C-30,74 -50,96 -92,84 S-150,96 -176,84", st="#8E9CA5", w=7, extra=ROUND + " opacity=" + chr(34) + ".35" + chr(34))}{old()}</g></g>')
    o.append(''.join(hat(x, 446, i, 1.15) for i, x in enumerate((36, 78, 116, 176, 214, 700, 742, 800, 838, 884, 940, 976))))
    return ''.join(o)


# ---------------------------------------------------------------- step 3: an airship steers, a balloon drifts
def airship():
    """Nose right, 470 long, the middle at (0, 0): cut open to show the gas bags, with two cars and three propellers."""
    hull = 'M-236,4 C-190,-44 -90,-62 20,-62 C140,-62 222,-36 238,0 C222,36 140,62 20,62 C-90,62 -190,46 -236,4 Z'
    o = [P('M-226,-6 L-262,-62 H-220 L-160,-34 Z M-226,14 L-262,66 H-220 L-160,40 Z', ORANGE, w=2.6), P(hull, 'url(#blship)', w=3)]
    o.append(f'<clipPath id="blhc"><path d="{hull}"></path></clipPath><g clip-path="url(#blhc)">' + ''.join(P(f'M{x},-70 Q{x + (x - 10) * .05:.0f},0 {x},70', st='#8C9FAB', w=1.8) for x in range(-190, 230, 42)) + P('M-236,-20 Q20,-34 238,-10 M-236,24 Q20,34 238,12', st='#A9B7BF', w=1.4) + '</g>')
    cut = 'M-92,-46 H92 Q104,-46 104,-34 V28 Q104,42 90,42 H-90 Q-104,42 -104,28 V-34 Q-104,-46 -92,-46 Z'
    o.append(P(cut, '#EAF1F4', w=2.4) + ''.join(P(f'M{x - 26},-38 Q{x},-46 {x + 26},-38 Q{x + 34},-4 {x + 26},32 Q{x},40 {x - 26},32 Q{x - 34},-4 {x - 26},-38 Z', '#F3D28A', w=2) + dots(5, lambda a, b: True, (x - 20, -30, x + 20, 26), 19, x + 300, 4, '#B7871F', 'bl-k') for x in (-66, 0, 66)))
    o.append(P('M-214,8 L-262,-4 V16 Z', ORANGE, w=2.2) + '<g class="bl-rud" style="transform-origin:-246px 6px">' + P('M-246,-10 L-278,-14 V26 L-246,22 Z', '#E9A26B', w=2.2) + '</g>')
    for x in (-116, 128):
        y = 74 if x < 0 else 73
        o.append(P(f'M{x - 26},{y - 22} L{x - 20},{y} M{x + 26},{y - 22} L{x + 20},{y}', w=2) + P(f'M{x - 32},{y} H{x + 32} L{x + 24},{y + 24} H{x - 24} Z', FIN, w=2) + ''.join(Q(x - 20 + 15 * i, y + 5, 10, 8, '#BFE0EF', 1, 0) for i in range(3)) + f'<g transform="translate({x - 38},{y + 12})"><ellipse rx="3" ry="24" fill="{GREY}" fill-opacity=".35"></ellipse><g class="bl-ed">{P("M-2,-23 Q3,-12 0,0 Q-3,12 2,23 Q6,12 2,0 Q-1,-12 -2,-23 Z", DARK, w=0)}</g></g>')
    return ''.join(o)


def three():
    o = [cloud(700, 84, 1.1), P('M0,398 C160,382 300,404 480,394 S820,384 1000,398 V440 H0 Z', 'url(#blland)', w=0)] + [Q(x, 380, 22, 16, '#EDE6D4', 0, 1.2) + P(f'M{x - 3},380 L{x + 11},369 L{x + 25},380 Z', '#B7603C', w=1.2) for x in (90, 124, 600, 884)]
    o += [flow(f'M{x},{y} H{x - 130}', '#FFFFFF', w=4) for x, y in ((980, 40), (640, 52), (300, 34), (990, 330), (560, 356), (250, 340), (960, 214), (180, 210))]
    o.append(f'<g class="bl-drift"><g class="bl-bob"><g transform="scale(.4)">{balloon(100, BLUE, CREAM, "bl-off")}</g></g></g>')
    o.append(f'<g class="bl-ship"><g class="bl-bob">{airship()}</g></g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 4: up and down
heat = smooth((0, .2), (.08, .2), (.34, 1), (.5, 1), (.58, .9), (.78, 0), (.94, .2), (1, .2))
alt = smooth((0, 0), (.16, 0), (.56, 1), (.66, 1), (.96, 0), (1, 0))
burn = lambda t: clamp((t - .07) / .02) * clamp((.4 - t) / .02)
vent = lambda t: clamp((t - .57) / .03) * clamp((.8 - t) / .03)


def four():
    o = [cloud(560, 80, 1.1), cloud(60, 150, .9), P('M0,404 C200,392 420,410 1000,400 V440 H0 Z', 'url(#blland)', w=0)]
    r = 76
    top = f'<g class="bl-lid">{P(f"M-20,{-r + 3} Q0,{-r - 9} 20,{-r + 3} Q0,{-r + 9} -20,{-r + 3} Z", YELLOW, w=2)}</g>'
    hot = ''.join(flow(f'M{x},{-r - 6} C{x},{-r - 26} {x * 1.8:.0f},{-r - 34} {x * 2.2:.0f},{-r - 58}', RUST, w=4) for x in (-12, 0, 12))
    o.append(f'<g class="bl-alt"><g transform="translate(300,0)"><g class="bl-hot">{hot}</g>{envelope(r, ORANGE, CREAM)}{P(f"M-20,{-r + 3} Q0,{-r + 11} 20,{-r + 3} Q0,{-r - 3} -20,{-r + 3} Z", DARK, w=1.6)}{top}{P(f"M12,{-r + 6} Q26,20 9,{1.86 * r:.0f}", st=RED, w=1.8)}<g class="bl-burn">{flame(round(1.6 * r), 44)}</g>{basket(r, "bl-off")}</g></g>')
    # the thermometer
    o += [Q(690, 30, 294, 384, CARD, 16, 2.6), Q(812, 72, 40, 264, '#E4E9EA', 20, 0), C(832, 352, 34, RUST, 0), f'<g class="bl-heat" style="transform-origin:0 344px">{Q(818, 86, 28, 258, RUST, 6, 0)}</g>', P('M812,330 V92 Q812,72 832,72 Q852,72 852,92 V330 A34,34 0 1 1 812,330 Z', w=2.8)] + [P(f'M856,{y} h14', w=2.2) for y in (110, 164, 218, 272)]
    return ''.join(o)


# ---------------------------------------------------------------- step 5: with the wind
W5 = ((60, 150, GREEN, 1), (180, 270, BLUE, -1), (300, 390, YELLOW, 1))
hx = smooth((0, 0), (.06, 0), (.16, 0), (1, 0))


def way5(t):
    """Up from the left on the low wind, higher into the opposite one, and down again near the start."""
    u = clamp(t / .92)
    pts = ((0, 150, 352), (.1, 176, 330), (.3, 470, 322), (.42, 600, 220), (.5, 610, 118), (.72, 330, 100), (.8, 246, 130), (.9, 214, 268), (1, 262, 344))
    for (a, x0, y0), (b, x1, y1) in zip(pts, pts[1:]):
        if u <= b:
            s = (u - a) / (b - a)
            return x0 + (x1 - x0) * s, y0 + (y1 - y0) * (s if 0 < a else s * s * (3 - 2 * s))
    return pts[-1][1:]


def way(t, k=.035):
    """way5 with its corners rounded off."""
    q = [way5(clamp(t + k * (j / 6 - 1))) for j in range(13)]
    return sum(a for a, b in q) / 13, sum(b for a, b in q) / 13


def five():
    o = [f'<rect x="0" y="34" width="1000" height="150" fill="{BLUE}" fill-opacity=".16"></rect><rect x="0" y="262" width="1000" height="140" fill="{GREEN}" fill-opacity=".16"></rect>', P('M0,400 C200,388 420,406 1000,396 V440 H0 Z', 'url(#blland)', w=0)]
    o += [flow(f'M{x},{y} H{x - 110}', BLUE, w=5) + P(f'M{x - 104},{y - 9} L{x - 122},{y} L{x - 104},{y + 9} Z', BLUE, w=0) for x, y in ((980, 66), (760, 100), (930, 150), (520, 60), (180, 72))]
    o += [flow(f'M{x},{y} H{x + 110}', GREEN, w=5) + P(f'M{x + 104},{y - 9} L{x + 122},{y} L{x + 104},{y + 9} Z', GREEN, w=0) for x, y in ((700, 300), (850, 350), (640, 372), (20, 296))]
    o.append(P('M' + ' L'.join('%.0f,%.0f' % way(k / 60 * .92) for k in range(61)), st=N, w=2.8, extra='stroke-dasharray="3 9" stroke-linecap="round" opacity=".7"'))
    o.append(f'<g class="bl-way"><g transform="scale(.42) translate(0,-40)">{balloon(100, RUST, YELLOW)}</g></g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 6: at sunrise
def cone(x, h, w, c='#D8B48C'):
    """A pillar of soft rock with a dark cap."""
    y = 440
    return (P(f'M{x - w},{y} C{x - w * .6:.0f},{y - h * .3:.0f} {x - w * .5:.0f},{y - h * .6:.0f} {x - w * .3:.0f},{y - h * .84:.0f} H{x + w * .3:.0f} C{x + w * .5:.0f},{y - h * .6:.0f} {x + w * .62:.0f},{y - h * .3:.0f} {x + w},{y} Z', c, w=2, st='#8C6A4A')
            + P(f'M{x + w * .16:.0f},{y - h * .78:.0f} C{x + w * .3:.0f},{y - h * .5:.0f} {x + w * .4:.0f},{y - h * .25:.0f} {x + w * .62:.0f},{y}', st='#B78F66', w=6, extra='opacity=".6"')
            + P(f'M{x - w * .46:.0f},{y - h * .8:.0f} Q{x - w * .3:.0f},{y - h * .98:.0f} {x},{y - h * 1.12:.0f} Q{x + w * .3:.0f},{y - h * .98:.0f} {x + w * .46:.0f},{y - h * .8:.0f} Q{x},{y - h * .74:.0f} {x - w * .46:.0f},{y - h * .8:.0f} Z', '#8F7059', w=2, st='#6B4F3A'))


def six():
    o = ['<rect x="0" y="0" width="1000" height="440" fill="url(#bldawn)"></rect>', C(720, 330, 74, '#FFF3CF', 0, extra='opacity=".55"'), C(720, 330, 46, '#FFF8E4', 0), P('M0,350 C120,316 240,344 360,326 S640,346 800,322 S940,334 1000,326 V440 H0 Z', '#C9A98C', w=0, extra='opacity=".75"'), P('M0,384 C160,356 300,384 460,370 S800,384 1000,362 V440 H0 Z', '#C39C78', w=0)]
    B = ((150, 170, .62, RUST, CREAM, 0), (330, 118, .36, BLUE, YELLOW, 1), (468, 226, .5, GREEN, CREAM, 2), (610, 150, .3, '#8A6A92', CREAM, 1), (880, 196, .7, ORANGE, YELLOW, 0), (776, 92, .24, RED, CREAM, 2), (256, 262, .22, YELLOW, RUST, 1), (690, 262, .2, BLUE, CREAM, 0))
    for x, y, k, a, b, c in sorted(B, key=lambda v: v[2]):
        o.append(f'<g transform="translate({x},{y})"><g class="bl-f{c}"><g transform="scale({k})">{balloon(100, a, b, "bl-puff" + str(c))}</g></g></g>')
    o += [cone(x, h, w) for x, h, w in ((46, 96, 44), (112, 66, 34), (352, 74, 38), (560, 60, 34), (632, 92, 42), (770, 66, 36), (964, 88, 44))]
    # the instrument balloon, very high
    o.append(f'<g transform="translate(500,58)"><g class="bl-f1">{P("M-3,30 C-26,12 -26,-22 0,-24 C26,-22 26,12 3,30 Z", "#FFFFFF", w=2.2, extra="fill-opacity=" + chr(34) + ".85" + chr(34))}{P("M0,30 V54", w=1.6)}{Q(-8, 54, 16, 13, "#F4F6F6", 2, 2)}{P("M-4,67 V74 M4,67 V74", w=1.4)}</g></g>')
    return ''.join(o)


STEPS = ((1783, '1783'), (1783, '1783'), (1900, '1900'), (2026, '{{an.l.bl_now4}}'), (2026, '{{an.l.bl_now5}}'), (2026, '{{an.l.bl_now6}}'))
BAND, BCSS = strip(S, STEPS)


def svg():
    o = [sky(), defs()] + [f'<g class="bl-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, three, four, five, six))]
    L = [(20, 32, 'start', 1, .4, 'cool'), (292, 146, 'middle', 1, .8, 'warm'), (20, 240, 'start', 1, 1.2, 'up'), (812, 64, 'middle', 1, 1.6, 'same'), (812, 90, 'middle', 1, 1.6, 'cube'), (720, 408, 'middle', 1, 2, 'w1'), (904, 408, 'middle', 1, 2, 'w2'),
         (20, 34, 'start', 2, .4, 'date'), (980, 34, 'end', 2, 1, 'fire'),
         (20, 34, 'start', 3, .4, 'gas'), (980, 34, 'end', 3, 1.4, 'wind'), (500, 428, 'middle', 3, 1.9, 'cars'),
         (20, 34, 'start', 4, .4, 'vent'), (20, 428, 'start', 4, 1, 'late'), (837, 58, 'middle', 4, 1.4, 'air'), (878, 116, 'start', 4, 1.8, 'hot'), (878, 278, 'start', 4, 1.8, 'cold'),
         (980, 28, 'end', 5, .4, 'high'), (980, 258, 'end', 5, .8, 'low'), (500, 428, 'middle', 5, 1.3, 'find'),
         (20, 34, 'start', 6, .4, 'calm'), (536, 64, 'start', 6, 1, 'inst')]
    o.append(labels('bl', L, {k: 'sm' for k in ('w1', 'w2', 'hot', 'cold', 'cube', 'inst')}))
    o.append(BAND)
    return wrap_svg(''.join(o), STRIP_H)


paris = lambda t: 'transform:translate(%.1fpx,%.1fpx)' % (-130 + 1260 * t, 150 - 26 * math.sin(math.pi * t))
CSS = ''.join([
    step_css(S, 6), BCSS, ''.join(show_css(S, f'bl-s{k}', [k]) for k in range(1, 7)),
    f'{S} .bl-flow{{stroke-dasharray:16 12;animation:bl-run 1.1s linear infinite}}@keyframes bl-run{{to{{stroke-dashoffset:-56}}}}',
    f'{S} .bl-off{{display:none}}',
    ''.join(f'{S} .bl-j{i}{{animation:bl-j{i} {2.6 + .5 * i}s ease-in-out infinite alternate}}{S} .bl-k{i}{{animation:bl-j{i} {.7 + .16 * i:.2f}s ease-in-out infinite alternate}}@keyframes bl-j{i}{{from{{transform:translate({a}px,{b}px)}}to{{transform:translate({-a}px,{-b}px)}}}}' for i, (a, b) in enumerate(((4, 2), (-2, 4), (3, -3)))),
    f'{S} .bl-fl,{S} .bl-burn .bl-fl{{animation:bl-fl .28s ease-in-out infinite alternate}}@keyframes bl-fl{{from{{transform:scale(1,.86)}}to{{transform:scale(.88,1.08)}}}}',
    ''.join(loop(f'bl-puff{i}', (lambda i: lambda t: f'opacity:{1 if (t * 3 + i * .34) % 1 < .3 else 0}')(i), 0 if i else .05, 9, 30) for i in range(3)),
    f'{S} .bl-lift{{animation:bl-lift 1.5s ease-in-out infinite alternate}}@keyframes bl-lift{{from{{transform:translateY(8px)}}to{{transform:translateY(-6px)}}}}',
    f'{S} .bl-beam{{transform:rotate(-7deg);animation:bl-beam 3s ease-in-out infinite alternate}}@keyframes bl-beam{{from{{transform:rotate(-6deg)}}to{{transform:rotate(-8deg)}}}}{S} .bl-hang{{transform:rotate(7deg);animation:bl-hang 3s ease-in-out infinite alternate}}@keyframes bl-hang{{from{{transform:rotate(6deg)}}to{{transform:rotate(8deg)}}}}',
    f'{S} .bl-bob{{animation:bl-bob 5s ease-in-out infinite alternate}}@keyframes bl-bob{{from{{transform:translateY(-5px)}}to{{transform:translateY(5px)}}}}',
    loop('bl-paris', paris, .26, 26, 30), f'{S} .bl-paris{{animation-delay:-5s}}',
    loop('bl-ship', lambda t: f'transform:translate({-330 + 1660 * t:.0f}px,176px)', .5, 26, 2), loop('bl-drift', lambda t: f'transform:translate({1080 - 1160 * ((t + .1) % 1):.0f}px,{314}px);opacity:{0 if abs(t - .9) < .012 else 1}', .02, 21, 80),
    f'{S} .bl-ed{{animation:bl-ed .5s linear infinite}}@keyframes bl-ed{{' + ''.join(f'{i * 10}%{{transform:scaleY({math.cos(2 * math.pi * i / 10):.3f})}}' for i in range(11)) + '}',
    f'{S} .bl-rud{{animation:bl-rud 4s ease-in-out infinite alternate}}@keyframes bl-rud{{from{{transform:skewY(-9deg)}}to{{transform:skewY(9deg)}}}}',
    loop('bl-alt', lambda t: f'transform:translateY({248 - 118 * alt(t):.1f}px)', .56, 15, 60), loop('bl-heat', lambda t: f'transform:scaleY({.3 + .6 * heat(t):.3f})', .56, 15, 60), loop('bl-burn', lambda t: f'opacity:{burn(t):.2f}', .2, 15, 100), loop('bl-hot', lambda t: f'opacity:{vent(t):.2f}', .2, 15, 100), loop('bl-lid', lambda t: f'transform:translate({16 * vent(t):.1f}px,{-9 * vent(t):.1f}px)', .2, 15, 100),
    loop('bl-way', lambda t: 'transform:translate(%.1fpx,%.1fpx);opacity:%.2f' % (*way(min(t, .92)), clamp((1 - t) / .03) * clamp(t / .02)), .5, 20, 90), f'{S} .bl-ship{{animation-delay:-9s}}{S} .bl-drift{{animation-delay:-2s}}',
    ''.join(f'{S} .bl-f{i}{{animation:bl-f{i} {6 + 1.7 * i}s ease-in-out infinite alternate}}@keyframes bl-f{i}{{from{{transform:translate(-{4 + 2 * i}px,{7 - i}px)}}to{{transform:translate({5 + i}px,-{8 - i}px)}}}}' for i in range(3)),
])

ENTRY = """{ id: 'balloon', cls: 'an-balloon', ms: 11000, words: ['buoyancy', 'envelope', 'burner', 'airship'], title: t('Lighter than air'), steps: [
      [t('Why a balloon rises'), t('Warm air spreads out, so less of it fits into the same space. The balloon with its warm air weighs less than the cool air it pushes aside. That cool air lifts it, just as water lifts a cork.')],
      [t('Paris, 1783'), t('On 21 November 1783 two men, Pilâtre de Rozier and the Marquis d’Arlandes, flew over Paris in a balloon built by the Montgolfier brothers. A fire kept the air warm. They landed safely after about 25 minutes.')],
      [t('Balloons with engines'), t('A balloon goes only where the wind takes it. Around 1900 large airships could choose their own way. They had a long shape, a light gas, propellers and a rudder. Hydrogen lifts well but burns easily. Today airships use helium, which doesn’t burn.')],
      [t('Climbing and descending'), t('In a modern balloon the pilot lights a gas burner. The air gets warmer and the balloon climbs. To come down, the pilot waits, or opens a vent at the top. A balloon answers slowly, so the pilot must think ahead.')],
      [t('Going with the wind'), t('A hot-air balloon can’t steer. But the wind often blows in different directions at different heights. So the pilot climbs or descends to find a wind that goes the right way.')],
      [t('Still flying'), t('Today balloons carry people for fun, often at sunrise, when the air is cool and calm. Others lift instruments high above the clouds to measure the weather. The idea is the same as in 1783.')]] },"""

LABELS = ("bl_cool: t('Cool air'), bl_warm: t('Warm air'), bl_up: t('Lifted up'), bl_same: t('The same space'), bl_cube: t('one cubic metre of air'), bl_w1: t('10 °C: 1.25 kg'), bl_w2: t('100 °C: 0.95 kg'), "
          "bl_date: t('21 November 1783'), bl_fire: t('A fire keeps the air warm'), "
          "bl_gas: t('Bags of light gas'), bl_wind: t('Wind'), bl_cars: t('The airship flies against the wind, the balloon drifts with it'), "
          "bl_vent: t('Open the vent to descend'), bl_late: t('It answers slowly'), bl_air: t('The air inside'), bl_hot: t('It climbs'), bl_cold: t('It descends'), "
          "bl_high: t('High up: wind to the left'), bl_low: t('Lower down: wind to the right'), bl_find: t('Change height to change direction'), "
          "bl_calm: t('Sunrise: cool, calm air'), bl_inst: t('Instruments for the weather'), bl_now4: t('Today'), bl_now5: t('Today'), bl_now6: t('Today')")

TERMS = [
    ('buoyancy', 'Wings and controls', 'Buoyancy', 'The upward push that air or water gives to something lighter than the amount it pushes aside. It lifts balloons and keeps ships afloat.', None, ['buoyancy', 'lighter than air']),
    ('envelope', 'Airframe', 'Envelope', 'The large bag of a balloon or airship that holds the warm air or the light gas.', None, ['envelope']),
    ('burner', 'Engines', 'Burner', 'The strong gas flame above the basket of a hot-air balloon. It heats the air inside.', None, ['gas burner']),
    ('airship', 'Size and speed', 'Airship', 'A long aircraft filled with a light gas, with engines and a rudder, so it can go where the pilot wants.', None, ['airship', 'airships']),
]

DEEP = r"""{
      eqs: [
        ['ρ = p / (R T)', t('Density of air'), t('rho equals p divided by R T'),
          t('Warm air of the same pressure is less dense. T is counted from absolute zero, −273 °C.')],
        ['m = (ρ_out − ρ_in) V', t('Mass a balloon can lift'), t('m equals rho out minus rho in, times V'),
          t('This has to cover everything: the envelope, the basket, the gas bottles and the people.')]],
      sym: [['ρ', t('Air density'), 'kg/m³'], ['p', t('Air pressure'), 'Pa'], ['R', t('Gas constant of air: 287'), 'J/(kg·K)'], ['T', t('Temperature: °C plus 273.15'), 'K'], ['V', t('Volume of the balloon'), 'm³'], ['m', t('Mass'), 'kg']],
      words: t('The balloon is open at the bottom, so the pressure inside and outside is nearly the same. Only the temperature makes the difference. Higher up the air is thinner, and the same balloon lifts less. A gas balloon is closed instead: its gas expands on the way up, so there must be room for it.'),
      exH: t('Worked example: a balloon of 2,200 m³ at 10 °C, near sea level'),
      ex: [t('The cool air outside weighs 101,325 ÷ (287 × 283) = 1.25 kg for each cubic metre.'),
        t('Inside, at 100 °C, it is 101,325 ÷ (287 × 373) = 0.95 kg.'),
        t('The difference, 0.30 kg, times 2,200 m³ lifts about 660 kg in all.'),
        t('At 80 °C inside it is only about 540 kg.'),
        t('Helium lifts about 1.07 kg for each cubic metre, more than three times as much as this warm air.')],
      calc: { note: t('Near sea level, with dry air. The lifted mass includes the balloon itself.'),
        inputs: [{ k: 'v', label: t('Volume of the balloon'), min: 500, max: 10000, step: 100, val: 2200, unit: 'm³' },
          { k: 'o', label: t('Temperature outside'), min: -10, max: 35, step: 1, val: 10, unit: '°C' },
          { k: 'i', label: t('Temperature inside'), min: 20, max: 120, step: 5, val: 100, unit: '°C' }],
        run: (x, U) => { const r = U.P.balloon(x.v, x.o, x.i);
          return { rows: [[t('Air outside'), U.nf(r.out, 2) + ' kg/m³'], [t('Air inside'), U.nf(r.in, 2) + ' kg/m³'], [t('Mass it can lift'), U.nf(r.m) + ' kg']],
            say: r.m <= 0 ? t('The air inside is not warmer than the air outside, so the balloon stays on the ground.') : tf('The same balloon filled with helium would lift {n} kg.', { n: U.nf(r.he) }) }; } },
      src: [[t('Hong Kong PolyU Virtual Lab: Hot-air balloon'), 'https://www.polyu.edu.hk/aae/AAEVirtualLab/modules/hot-air-balloon/', t('the equations for density and lift')],
        [t('NASA Glenn: Hot-air balloon'), 'https://www.grc.nasa.gov/WWW/K-12/TRC/Aeronautics/Hot_Air_Balloon.html', t('why warm air rises, with an experiment to do with an adult')]] }"""

QUIZ = r"""[
  [t('Why does warm air lift a balloon?'), t('It weighs less than the same amount of space filled with cool air.'),
   [t('Smoke pushes it up.'), t('Warm air has no weight.'), t('The fire works like a rocket.')],
   t('The heavier cool air outside pushes the lighter balloon up.'), 1],
  [t('How does a balloon pilot choose a direction?'), t('By climbing or descending into another wind.'),
   [t('With a rudder.'), t('By leaning out of the basket.'), t('By turning the burner.')],
   t('The wind often blows in different directions at different heights.'), 5],
  [t('Why do balloons often fly at sunrise?'), t('The air is cool and calm.'),
   [t('The sun is closer.'), t('The air is thinner.'), t('The birds are still asleep.')],
   t('In cool air the balloon lifts more, and calm air makes the landing gentle.'), 6],
  [t('What can an airship do that a balloon can’t?'), t('Choose its own way.'),
   [t('Rise into the air.'), t('Carry people.'), t('Float without moving.')],
   t('Propellers push it and a rudder steers it.'), 3],
  [t('Why do airships use helium today and not hydrogen?'), t('Helium doesn’t burn.'),
   [t('Helium lifts more.'), t('Helium is heavier than air.'), t('Helium is warmer.')],
   t('Hydrogen lifts a little more, but it catches fire easily.'), 3]]"""

if __name__ == '__main__':
    install('balloon', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
