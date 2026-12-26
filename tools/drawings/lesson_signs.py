"""How it works: runway signs, lights and markings (an-signs). The runway numbers (step 1), the white paint (2), the red and
white glide path lights (3), the lights at night (4), signs along the taxiways (5) and the stop before the runway (6).

    python3 tools/drawings/lesson_signs.py

Lengths follow a 3,000 m runway in step 4. The glide path of step 3 is drawn much steeper than the real 3 degrees.
"""
import math

from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lessonkit import (N, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, GREY, sky, cloud, labels, step_css, show_css, arrow,
                       side_plane, top_plane, wrap_svg, install)

S = '.an.an-signs'
CARD, TAR, TAXI, GRASS, NIGHT = '#FFFDF8', '#56636B', '#8C979C', '#B9C9A8', '#0E1F2C'
WHITE, LRED, LGREEN, LYEL, LBLUE = '#FFFFFF', '#F0443A', '#3FD07C', '#FFC93C', '#3F8CFF'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
paint = lambda x, y, w, h: Q(round(x, 1), round(y, 1), round(w, 1), round(h, 1), WHITE, 0, 0)
dot = lambda x, y, r, c: C(round(x, 1), round(y, 1), r, c, 0)


def word(x, y, s, size, fill=WHITE, rot=0, cls=''):
    """Paint or lettering that is part of the scene: it keeps its size on a phone."""
    r = f' transform="rotate({rot} {x} {y})"' if rot else ''
    return f'<text class="sg-w {cls}" x="{x}" y="{y}" dy=".36em" text-anchor="middle" data-mx="{size}" style="font-size:{size}px;fill:{fill}"{r}>{s}</text>'


def glow(x, y, r, c):
    return C(x, y, round(r * 1.6, 1), c, 0, extra='fill-opacity=".28"') + C(x, y, r, c, 0)


# ---------------------------------------------------------------- step 1: the numbers
def one():
    cx, cy, R = 288, 228, 142
    o = [Q(16, 40, 544, 384, CARD, 16, 2.6), Q(580, 40, 404, 384, CARD, 16, 2.6), C(cx, cy, R, '#EAF1F4', 2.6)]
    for a in range(0, 360, 10):
        s, c = math.sin(math.radians(a)), -math.cos(math.radians(a))
        big = a % 90 == 0
        o.append(P(f'M{cx + R * s:.1f},{cy + R * c:.1f} L{cx + (R - (16 if big else 9)) * s:.1f},{cy + (R - (16 if big else 9)) * c:.1f}', st=RUST if a in (90, 270) else N, w=4 if a in (90, 270) else 2.6 if big else 1.6))
    o += [word(cx, cy - R + 30, '360°', 16, N), word(cx, cy + R - 30, '180°', 16, N)]
    x0, x1, h = cx - 116, cx + 116, 52
    o.append(Q(x0, cy - h / 2, x1 - x0, h, TAR, 2, 2.2))
    for i in range(6):
        y = cy - h / 2 + 5 + i * 7.4
        o += [paint(x0 + 5, y, 17, 4), paint(x1 - 22, y, 17, 4)]
    o += [word(x0 + 38, cy, '09', 25, rot=90), word(x1 - 38, cy, '27', 25, rot=-90)] + [paint(cx - 48 + i * 27, cy - 1.8, 15, 3.6) for i in range(4)]
    o += [f'<g class="sg-e"><g transform="rotate(90)">{top_plane(s=.86)}</g></g>', f'<g class="sg-w2"><g transform="rotate(-90)">{top_plane(s=.86)}</g></g>']
    # two runways side by side, seen by a pilot who comes from below
    for x, l in ((690, 'L'), (874, 'R')):
        o += [Q(x - 48, 92, 96, 250, TAR, 2, 2.4)] + [paint(x - 41 + i * 14.4, 304, 8, 30) for i in range(6)]
        o += [word(x, 218, '27', 46), word(x, 268, l, 42)] + [paint(x - 3, y, 6, 30) for y in (102, 148)]
    o.append(f'<g class="sg-up"><g transform="translate(690,380)">{top_plane(s=.95)}</g></g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 2: the white paint
AIM = 370


def two():
    y0, h = 94, 108
    m = y0 + h / 2
    o = [Q(16, 40, 968, 208, CARD, 16, 2.6), Q(40, y0, 942.5, h, TAR, 0, 0), P(f'M982,{y0} H40 V{y0 + h} H982', w=2.4), paint(44, y0 + 3, 938, 3), paint(44, y0 + h - 6, 938, 3)]
    for i in range(12):
        o.append(paint(54, y0 + 9 + i * 7.6 + (3 if i > 5 else -1), 46, 4.4))
    o += [word(132, m, '09', 44, rot=90)] + [paint(x, m - 2, 30, 4) for x in range(170, 970, 58)]
    for x, n in ((218, 3), (490, 2), (632, 2), (774, 1), (912, 1)):          # touchdown zone: 3, 2, 2, 1, 1 bars
        for i in range(n):
            o += [paint(x, m - 17 - i * 9, 36, 5), paint(x, m + 12 + i * 9, 36, 5)]
    o += [f'<g class="sg-aim">{paint(AIM - 30, m - 36, 74, 19)}{paint(AIM - 30, m + 17, 74, 19)}</g>']
    g = 396
    o += [Q(16, 258, 968, 166, '#E4EEF3', 16, 2.6), P(f'M17.3,{g} H982.7 V408 Q982.7,422.7 968,422.7 H32 Q17.3,422.7 17.3,408 Z', TAR, w=0), P(f'M17,{g} H983', st=WHITE, w=3),
          P(f'M{AIM},206 V{g}', st=RUST, w=2, extra='stroke-dasharray="6 6"'), P(f'M60,{g - 94} L{AIM},{g - 8}', st=ORANGE, w=2.4, extra='stroke-dasharray="9 7"'),
          f'<g class="sg-land">{side_plane(s=1.35)}</g>', f'<g class="sg-puff">{C(AIM - 8, g - 6, 7, WHITE, 1)}{C(AIM - 22, g - 9, 9, WHITE, 1)}{C(AIM - 38, g - 7, 6, WHITE, 1)}</g>']
    for x, y, u, v in ((76, 76, 76, 98), (AIM + 7, 76, AIM + 7, 108), (741, 76, 741, m - 6), (132, 222, 132, 178), (508, 222, 508, m + 28)):
        o.append(P(f'M{x},{y} L{u},{v}', w=1.6) + C(u, v, 3, ORANGE, 1.2))
    return ''.join(o)


# ---------------------------------------------------------------- step 3: red and white glide path lights
PX, PY, ANG = 520, 372, (13, 18, 23, 28)
ROW = lambda i: 82 + 66 * i


def ray(a, r):
    return f'{PX - r * math.cos(math.radians(a)):.1f},{PY - r * math.sin(math.radians(a)):.1f}'


def three():
    o = [Q(16, 40, 560, 384, '#E4EEF3', 16, 2.6), Q(596, 40, 388, 384, NIGHT, 16, 2.6)]
    edges = (3,) + ANG + (34,)
    for i, f in enumerate(('#E4756B', '#EFA59D', '#FBE3B5', '#FBF3F0', '#FFFFFF')):
        o.append(P(f'M{PX},{PY} L{ray(edges[i], 480)} A480,480 0 0 1 {ray(edges[i + 1], 480)} Z', f, w=0, extra='fill-opacity=".9"'))
    o.append(''.join(P(f'M{PX},{PY} L{ray(a, 480)}', st=GREY, w=1.3) for a in ANG) + P(f'M{PX},{PY} L{ray(20.5, 480)}', st=GREEN, w=3, extra='stroke-dasharray="10 7"'))
    o += [P(f'M17.3,380 H574.7 V408 Q574.7,422.7 560,422.7 H32 Q17.3,422.7 17.3,408 Z', GRASS, w=0), Q(410, 380, 165, 12, TAR, 0, 0), P('M17,380 H575', w=2)]
    o.append(Q(PX - 14, 362, 28, 14, ORANGE, 3, 2) + P(f'M{PX - 8},376 V381 M{PX + 8},376 V381', w=3))
    o.append(f'<g class="sg-pp">{side_plane(s=1.25)}</g>')
    o.append(f'<g class="sg-row">{Q(606, ROW(0) - 28, 368, 56, "#24425A", 12, 2.6, LYEL)}</g>')
    for i in range(5):                                   # from much too high to much too low; the runway is on the right
        o += [glow(636 + 36 * j, ROW(i), 11, WHITE if j < 4 - i else LRED) for j in range(4)]
    return ''.join(o)


# ---------------------------------------------------------------- step 4: the lights at night
X0, X1, KM = 196, 936, 740 / 3000


def four():
    y0, y1 = 132, 214
    m = (y0 + y1) / 2
    end = lambda d: X1 - d * KM
    o = [Q(16, 40, 968, 384, NIGHT, 16, 2.6), Q(X0, y0, X1 - X0, y1 - y0, '#1D303D', 0, 0)]
    for i in range(6):                                   # approach lights, with one wider row
        x = 40 + i * 25
        o += [dot(x, m + d, 3, WHITE) for d in (-6, 0, 6)]
        o.append(f'<g class="sg-f sg-f{i}">{glow(x, m, 8, WHITE)}</g>')
    o += [dot(115, m + d, 3, WHITE) for d in (-34, -27, -20, 20, 27, 34)]
    o += [dot(X0, y0 + i * (y1 - y0) / 10, 3.8, LGREEN) for i in range(11)] + [dot(X1, y0 + i * (y1 - y0) / 10, 3.8, LRED) for i in range(11)]
    k = 40
    for i in range(1, k):
        x = X0 + (X1 - X0) * i / k
        c = LYEL if x > end(600) else WHITE
        o += [dot(x, y0 - 3, 3.4, c), dot(x, y1 + 3, 3.4, c)]
        o.append(dot(x, m, 2.8, LRED if x > end(300) or (x > end(900) and i % 2) else WHITE))
    o.append(f'<g class="sg-roll"><path d="M22,0 L120,-22 V22 Z" fill="#FFF3C9" fill-opacity=".22"></path><g transform="rotate(90)">{top_plane(s=.62)}</g></g>')
    bar = lambda a, b, y, c: P(f'M{end(a):.1f},{y} H{end(b):.1f}', st=c, w=5) + P(f'M{end(a):.1f},{y - 8} V{y + 8} M{end(b):.1f},{y - 8} V{y + 8}', st=c, w=2.4)
    o += [bar(600, 0, 246, LYEL), bar(900, 300, 306, '#F29C95'), bar(300, 0, 366, LRED)]
    # what the pilots see on the way in
    vx, vy = 143, 292
    pt = lambda d, x: (vx + x * 330 / (330 + d), vy + 82 * 330 / (330 + d), 330 / (330 + d))
    o.append(Q(36, 246, 214, 162, '#0A1722', 10, 1.8, GREY) + P(f'M37,{vy - 12} H249', st='#2C4657', w=1.6))
    (a, ya, _), (b, yb, _) = pt(0, 58), pt(3000, 58)
    o.append(P(f'M{a:.1f},{ya:.1f} L{b:.1f},{yb:.1f} H{2 * vx - b:.1f} L{2 * vx - a:.1f},{ya:.1f} Z', '#1D303D', w=0))
    for d in range(3000, -1, -100):
        for x in (-58, 0, 58):
            X, Y, k = pt(d, x)
            c = (LRED if d > 2700 or (d > 2100 and d // 100 % 2) else WHITE) if x == 0 else LYEL if d > 2400 else WHITE
            o.append(dot(X, Y, round(.8 + 2 * k, 1), c))
    o += [dot(*pt(0, x)[:2], 2.6, LGREEN) for x in range(-58, 59, 12)] + [dot(*pt(-d, 0)[:2], 3, WHITE) for d in (22, 45, 66)]
    return ''.join(o)


# ---------------------------------------------------------------- step 5: signs along the taxiways
def board(x, y, w, s, bg, fg, h=52, size=32, arrow_=False):
    o = P(f'M{x - w / 2 + 12},{y + h / 2} v12 M{x + w / 2 - 12},{y + h / 2} v12', w=5) + Q(x - w / 2, y - h / 2, w, h, bg, 5, 2.8)
    if bg == '#15191C':
        o += Q(x - w / 2 + 5, y - h / 2 + 5, w - 10, h - 10, 'none', 3, 2.4, fg)
    o += word(x - (16 if arrow_ else 0), y, s, size, fg)
    return o + (P(f'M{x + 8},{y + 13} L{x + 30},{y - 11} M{x + 15},{y - 12} H{x + 31} V{y + 4}', st=fg, w=5) if arrow_ else '')


TY, BX = 306, 640
PATH = [(-60, TY), (BX - 60, TY)] + [(BX - 60 + 60 * math.sin(a * math.pi / 20), TY - 60 + 60 * math.cos(a * math.pi / 20)) for a in range(1, 11)] + [(BX, 196)]
SEG = [math.dist(a, b) for a, b in zip(PATH, PATH[1:])]


def along(u):
    """Place and heading (0 up, 90 right) at fraction u of the way."""
    d = u * sum(SEG)
    for (a, b), s in zip(zip(PATH, PATH[1:]), SEG):
        if d <= s + 1e-9:
            break
        d -= s
    f = min(1, d / s)
    x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
    h = 90 if x <= BX - 60 else 0 if y <= TY - 60 else 90 - math.degrees(math.asin(min(1, max(0, (x - (BX - 60)) / 60))))
    return x, y, h


def five():
    o = [Q(16, 40, 968, 384, GRASS, 16, 2.6)]
    o += [Q(17.3, 56, 965.4, 62, TAR, 0, 0), P('M17,59 H983 M17,115 H983', st=WHITE, w=2.4)] + [paint(x, 85, 34, 4) for x in range(40, 960, 66)]
    o += [P(f'M17.3,{TY - 27} H{BX - 62} Q{BX - 27},{TY - 27} {BX - 27},{TY - 62} V118 H{BX + 27} V{TY - 62} Q{BX + 27},{TY - 27} {BX + 62},{TY - 27} H982.7 V{TY + 27} H17.3 Z', TAXI, w=0)]
    o += [P(f'M17,{TY} H983 M{BX - 60},{TY} Q{BX},{TY} {BX},{TY - 60} V118', st=LYEL, w=3.4), P(f'M{BX - 27},150 H{BX + 27} M{BX - 27},156 H{BX + 27}', st=LYEL, w=2.6), P(f'M{BX - 27},138 H{BX + 27} M{BX - 27},144 H{BX + 27}', st=LYEL, w=2.6, extra='stroke-dasharray="7 5"')]
    o += [glow(x, TY + 34, 4, LBLUE) for x in range(44, 970, 52)] + [glow(x, TY - 34, 4, LBLUE) for x in list(range(44, 570, 52)) + list(range(720, 970, 52))] + [glow(BX + s * 34, y, 4, LBLUE) for s in (-1, 1) for y in (170, 206, 242)]
    o += [f'<g class="sg-b1">{board(130, 176, 76, "A", "#15191C", LYEL)}</g>', f'<g class="sg-b2">{board(400, 176, 104, "B", LYEL, "#15191C", arrow_=True)}</g>', f'<g class="sg-b3">{board(800, 176, 142, "09-27", "#C8322B", WHITE)}</g>']
    o.append(f'<g class="sg-taxi">{top_plane(s=.92)}</g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 6: stop before the runway
def six():
    o = [Q(16, 40, 968, 384, GRASS, 16, 2.6), Q(17.3, 62, 965.4, 104, TAR, 0, 0), P('M17,66 H983 M17,162 H983', st=WHITE, w=3)] + [paint(x, 111.5, 46, 5) for x in range(36, 950, 88)]
    o += [P('M404,166 V422.7 H596 V166 Z', TAXI, w=0), P('M500,422 V166', st=LYEL, w=4)]
    o += [P('M404,262 H596 M404,253 H596', st=LYEL, w=4.6), P('M404,244 H596 M404,235 H596', st=LYEL, w=4.6, extra='stroke-dasharray="16 11"')]
    o += [board(330, 212, 116, '09-27', '#C8322B', WHITE, 46, 27), board(670, 212, 116, '09-27', '#C8322B', WHITE, 46, 27)]
    o += [f'<g class="sg-stop">' + ''.join(glow(416 + i * 24, 278, 6, LRED) for i in range(8)) + '</g>', f'<g class="sg-go">' + ''.join(glow(500, y, 5.5, LGREEN) for y in (228, 204, 180)) + '</g>']
    o += [f'<g class="sg-cross"><g transform="rotate(90)">{top_plane(s=1.35)}</g></g>', f'<g class="sg-wait">{top_plane(s=1.6)}</g>']
    for x, y, u, v in ((236, 356, 406, 262), (764, 356, 584, 278)):
        o.append(P(f'M{x},{y} L{u},{v}', w=1.6) + C(u, v, 3.4, ORANGE, 1.2))
    return ''.join(o)


def svg():
    o = [sky()] + [f'<g class="sg-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, three, four, five, six))]
    L = [(288, 70, 'middle', 1, .4, 'two'), (134, 233, 'end', 1, 1, 'd09'), (442, 233, 'start', 1, 1.4, 'd27'), (288, 406, 'middle', 1, 1.8, 'ten'), (782, 72, 'middle', 1, 2.2, 'pair'), (782, 406, 'middle', 1, 2.6, 'lr'),
         (40, 68, 'start', 2, .4, 'thr'), (AIM + 7, 68, 'middle', 2, .8, 'aim'), (741, 68, 'middle', 2, 1.2, 'cl'), (132, 238, 'middle', 2, 1.6, 'num'), (560, 238, 'middle', 2, 2, 'tdz'), (AIM + 20, 292, 'start', 2, 2.4, 'touch'),
         (296, 72, 'middle', 3, .4, 'fan'), (296, 410, 'middle', 3, 1, 'box')] + [(782, ROW(i) + 6, 'start', 3, .6 + .3 * i, k) for i, k in enumerate(('w4', 'w3', 'w2', 'w1', 'w0'))] + [
         (40, 76, 'start', 4, .4, 'flash'), (X0, 112, 'middle', 4, .8, 'green'), (566, 112, 'middle', 4, 1.2, 'edge'), (966, 112, 'end', 4, 1.6, 'end'),
         (776, 252, 'end', 4, 2, 'yel'), (702, 312, 'end', 4, 2.4, 'mix'), (850, 372, 'end', 4, 2.8, 'red'),
         (130, 238, 'middle', 5, .4, 'here'), (400, 238, 'middle', 5, 1, 'way'), (800, 238, 'middle', 5, 1.6, 'rwy'), (250, 382, 'middle', 5, 2, 'blue'), (740, 382, 'middle', 5, 2.4, 'line'),
         (210, 376, 'middle', 6, .8, 'solid'), (790, 376, 'middle', 6, 1.4, 'bar'), (210, 402, 'middle', 6, 1, 'solid2'), (790, 402, 'middle', 6, 1.6, 'bar2')]
    lt = {k: 'sg-lt' for k in ('w4', 'w3', 'w2', 'w1', 'w0', 'flash', 'green', 'edge', 'end', 'yel', 'mix', 'red')}
    for k in ('d09', 'd27', 'num', 'tdz', 'touch', 'fan', 'box', 'solid2', 'bar2', 'blue', 'line', 'lr'):
        lt[k] = 'sm'
    o.append(labels('sg', L, lt))
    return wrap_svg(''.join(o))


tr = lambda x, y, r=0: f'transform:translate({x:.1f}px,{y:.1f}px)' + (f' rotate({r:.1f}deg)' if r else '')
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
fade = lambda t, a, b, c=.03: clamp((t - a) / c) * clamp((b - t) / c)
east = lambda t: tr(178 + 282 * clamp(t / .46), 228) + f';opacity:{fade(t, .02, .44, .06):.2f}'
west = lambda t: tr(398 - 282 * clamp((t - .5) / .46), 228) + f';opacity:{fade(t, .52, .94, .06):.2f}'
up = lambda t: tr(0, -250 * smooth((0, 0), (.15, 0), (.8, 1), (1, 1))(t)) + f';opacity:{1 - clamp((t - .7) / .1) + clamp((t - .95) / .05):.2f}'


def land(t):
    if t < .5:
        f = t / .5
        return tr(62 + (AIM - 62) * f, 302 + 85.5 * f, 8 if f < .9 else 8 * (1 - f) / .1 + .01) + f';opacity:{clamp(t / .05):.2f}'
    f = (t - .5) / .5
    return tr(AIM + 560 * (1.4 * f - .4 * f * f), 387.5) + f';opacity:{clamp((.98 - t) / .05):.2f}'


gp = smooth((0, 20.5), (.1, 20.5), (.24, 31), (.34, 31), (.5, 20.5), (.58, 20.5), (.72, 8.5), (.84, 8.5), (1, 20.5))
row = lambda t: sum(gp(t) < a for a in ANG)
taxi = smooth((0, 0), (.8, 1), (1, 1))


def wait(t):
    a = smooth((0, 0), (.5, 0), (.76, 1), (1, 1))(t)
    b = smooth((0, 0), (.74, 0), (.97, 1), (1, 1))(t)
    return tr(500 + 420 * b * b, 344 - 228 * a, 90 * clamp(b * 3)) + f';opacity:{clamp((.98 - t) / .03) + clamp((t - .995) / .005) if t > .9 else 1:.2f}'


cross = lambda t: tr(-60 + 1120 * clamp((t - .06) / .36), 114)
stop = lambda t: f'opacity:{1 if t < .47 or t > .99 else .12}'
go = lambda t: f'opacity:{0 if t < .48 or t > .985 else 1}'
CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'sg-s{k}', [k]) for k in range(1, 7)),
    f'{S} .sg-w{{font-weight:800;stroke:none}}{S} text.sg-lt{{fill:#F3F0E8;stroke:{NIGHT}}}',
    loop('sg-e', east, .23, 10, 50), loop('sg-w2', west, 0, 10, 50), loop('sg-up', up, .66, 10, 40),
    loop('sg-land', land, .28, 8, 60), loop('sg-puff', lambda t: f'opacity:{fade(t, .49, .66, .05):.2f}', 0, 8, 60),
    f'{S}.c2 .sg-aim{{animation:sg-blink 1.6s ease-in-out infinite alternate}}@keyframes sg-blink{{from{{opacity:1}}to{{opacity:.45}}}}',
    loop('sg-pp', lambda t: tr(PX - 400 * math.cos(math.radians(gp(t))), PY - 400 * math.sin(math.radians(gp(t))), 6), 0, 12, 60),
    loop('sg-row', lambda t: f'transform:translateY({66 * row(t)}px)', 0, 12, 120),
    ''.join(f'{S} .sg-f{i}{{opacity:0;animation:sg-flash 1.1s {i * .12:.2f}s linear infinite}}' for i in range(6)), '@keyframes sg-flash{0%,9%{opacity:1}14%,100%{opacity:0}}',
    loop('sg-roll', lambda t: tr(20 + 838 * smooth((0, 0), (.9, 1), (1, 1))(t), 173) + f';opacity:{fade(t, .02, .93, .05):.2f}', .5, 10, 50),
    loop('sg-taxi', lambda t: tr(*along(taxi(t))) + f';opacity:{fade(t, .01, .97, .03):.2f}', .3, 11, 80),
    ''.join(loop(f'sg-b{i}', lambda t, a=a: f'transform:scale({1 + .13 * fade(t, a, a + .16, .05):.3f})', 0, 11, 60, extra=f'transform-box:fill-box;transform-origin:50% 60%;') for i, a in ((1, .18), (2, .36), (3, .72))),
    loop('sg-cross', cross, .16, 11, 60), loop('sg-wait', wait, 0, 11, 80), loop('sg-stop', stop, 0, 11, 100), loop('sg-go', go, 0, 11, 100),
])

ENTRY = """{ id: 'signs', cls: 'an-signs', ms: 11000, words: ['runway-number', 'threshold', 'papi', 'taxiway', 'stop-bar'], title: t('Runway signs, lights and markings'), steps: [
      [t('The number is a direction'), t('A runway is named after the way it points on a compass. Leave out the last zero, and 090° becomes 09. From the other end you fly the opposite way, 270°, so the same runway is called 27 there. Two runways side by side get an L for left and an R for right.')],
      [t('What the white paint says'), t('A row of stripes marks the threshold, where the part for landing begins. After it come the number and the centre line. Two thick blocks are the aiming point: pilots aim at them on the way down. The smaller bars show how much of the landing zone is behind them.')],
      [t('Red and white: high or low?'), t('Four lights stand beside the runway. Each one looks white from above and red from below, but each changes at a slightly different angle. Two white and two red mean that you are on the right path. More white means too high, and more red means too low.')],
      [t('A runway at night'), t('Flashing lights lead the way in, and green lights show where the runway begins. White lights mark its edges and its middle. Near the far end the colours change to yellow and red, so pilots know how much runway is left even when they cannot see its end.')],
      [t('Signs along the way'), t('Taxiways have letters. A black sign tells you where you are, and a yellow sign shows the way to somewhere else. A red sign with white letters is a warning: a runway is right ahead. Taxiways have blue lights at the edges and a yellow line to follow.')],
      [t('Stop before the runway'), t('Four yellow lines cross the taxiway before every runway: two solid and two dashed. If the solid lines are on your side, you must stop until the tower lets you pass. Large airports add a row of red lights. Nobody drives over red lights, even if the runway looks empty.')]] },"""

LABELS = ("sg_two: t('One runway, two names'), sg_d09: t('Fly 090°'), sg_d27: t('Fly 270°'), sg_ten: t('090° is 09, and 270° is 27'), sg_pair: t('Two side by side'), sg_lr: t('L is left, R is right'), "
          "sg_thr: t('Threshold'), sg_aim: t('Aiming point'), sg_cl: t('Centre line'), sg_num: t('Runway number'), sg_tdz: t('Bars of the landing zone'), sg_touch: t('The wheels touch down near here'), "
          "sg_fan: t('Drawn much steeper than it is'), sg_box: t('Four lights beside the runway'), sg_w4: t('Much too high'), sg_w3: t('A bit too high'), sg_w2: t('Just right'), sg_w1: t('A bit too low'), sg_w0: t('Much too low'), "
          "sg_flash: t('Flashes lead in'), sg_green: t('Runway begins'), sg_edge: t('White edges'), sg_end: t('Red: the end'), sg_yel: t('Yellow edges: last 600 m'), sg_mix: t('Middle red and white: from 900 m'), sg_red: t('Middle all red: last 300 m'), "
          "sg_here: t('You are on A'), sg_way: t('This way to B'), sg_rwy: t('Runway ahead'), sg_blue: t('Blue lights: the edges'), sg_line: t('Yellow line: follow it'), "
          "sg_solid: t('Solid lines: stop'), sg_solid2: t('until the tower says go'), sg_bar: t('Red lights: stop'), sg_bar2: t('Green ones: go on')")

TERMS = [
    ('runway-number', 'Airport and safety', 'Runway number', 'The compass direction of a runway without its last zero: a runway that points to 090° is number 09.', None, ['runway number', 'runway numbers']),
    ('threshold', 'Airport and safety', 'Threshold', 'The beginning of the part of a runway that can be used for landing. A row of white stripes marks it, and green lights at night.', None, ['threshold']),
    ('papi', 'Airport and safety', 'Glide path lights (PAPI)', 'Four lights beside a runway that show red or white, depending on whether an aircraft is below or above the right path. PAPI stands for precision approach path indicator.', None, ['PAPI', 'glide path lights']),
    ('taxiway', 'Airport and safety', 'Taxiway', 'A road for aircraft between the stands and the runways. It has a yellow centre line and is named with letters.', None, ['taxiway', 'taxiways']),
    ('stop-bar', 'Airport and safety', 'Stop bar', 'A row of red lights across a taxiway in front of a runway. No aircraft may cross it while it is lit.', None, ['stop bar', 'stop bars']),
]

DEEP = r"""{
      eqs: [
        ['N = ψ ÷ 10', t('Runway number'), t('N equals psi divided by ten'),
          t('Round to the nearest whole number. ψ is measured from magnetic north, because pilots compare it with their compass.')],
        ['N₂ = N ± 18', t('The number at the other end'), t('N two equals N plus or minus eighteen'),
          t('The opposite direction is 180° away. Choose plus or minus so that the result lies between 01 and 36.')],
        ['tan γ = h ÷ d', t('Angle to the lights'), t('the tangent of gamma equals h divided by d'),
          t('h is the height above the lights and d the distance to them along the ground. The usual path is 3° steep.')],
        ['w = V tan γ', t('Rate of descent on the path'), t('w equals V times the tangent of gamma'),
          t('V is the speed over the ground. A faster aircraft must sink faster to stay on the same path.')]],
      sym: [['N', t('Runway number'), '–'], ['ψ', t('Magnetic direction of the runway'), '°'], ['γ', t('Angle of the path'), '°'], ['h', t('Height above the lights'), 'm'], ['d', t('Distance to the lights'), 'm'], ['w', t('Rate of descent'), 'm/s'], ['V', t('Speed over the ground'), 'm/s']],
      words: t('On a usual 3° path, the four lights change colour at 2.5°, about 2.8°, about 3.2° and 3.5°. The difference between two of them is only a third of a degree. Runway numbers can change too: magnetic north moves slowly, so after some decades an airport may have to paint new numbers. In the United States, single numbers are painted without the zero: 9 instead of 09.'),
      exH: t('Worked example: three nautical miles out'),
      ex: [t('An aircraft is 3 NM from the lights, which is 5,556 m. The 3° path is 5,556 × tan 3° = 291 m high there, or 955 ft.'),
        t('The aircraft is at 1,100 ft, which is 335 m. tan γ = 335 ÷ 5,556, so γ = 3.45°.'),
        t('That is above 2.5°, 2.8° and 3.2°, but below 3.5°. The pilots see three white lights and one red: a bit too high.'),
        t('At 140 kt over the ground (72 m/s), the 3° path needs w = 72 × tan 3° = 3.8 m/s, or about 740 ft a minute.')],
      calc: { note: t('For a 3° path. Distance and height are measured from the lights. The values start at the worked example.'),
        inputs: [{ k: 'd', label: t('Distance to the lights'), min: 0.5, max: 8, step: 0.1, val: 3, unit: 'nm' },
          { k: 'h', label: t('Height above the lights'), min: 100, max: 3000, step: 20, val: 1100, unit: 'ft' }],
        run: (x, U) => { const r = U.P.papi(x.d * 1852, x.h * 0.3048), w = r.white;
          return { rows: [[t('Angle to the lights'), U.nf(r.a, 2) + '°'], [t('White lights'), U.nf(w)], [t('Red lights'), U.nf(4 - w)], [t('Height of the 3° path here'), U.nf(r.path) + ' m · ' + U.nf(r.path / 0.3048) + ' ft']],
            warn: w === 0, say: w === 0 ? t('Four red lights: much too low. Stop descending at once.') : w === 1 ? t('One white, three red: a bit too low.') : w === 2 ? t('Two white, two red: on the right path.') : w === 3 ? t('Three white, one red: a bit too high.') : t('Four white lights: much too high.') }; } },
      src: [[t('FAA: Aeronautical Information Manual, chapter 2, section 1 (Airport Lighting Aids)'), 'https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_1.html', t('colours of the lights')],
        [t('FAA: Aeronautical Information Manual, chapter 2, section 3 (Airport Marking Aids and Signs)'), 'https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_3.html', t('paint and signs')],
        [t('FAA: Pilot’s Handbook of Aeronautical Knowledge, chapter 14 (Airport Operations)'), 'https://www.faa.gov/sites/faa.gov/files/16_phak_ch14.pdf', t('runway numbers and glide path lights')],
        [t('SKYbrary: Runway Lighting'), 'https://skybrary.aero/articles/runway-lighting', t('the international rules')]] }"""

QUIZ = r"""[
  [t('What does the number 09 on a runway mean?'), t('It points to about 090° on the compass, which is east.'),
   [t('It is the ninth runway of the airport.'), t('It is 9 kilometres long.'), t('Only nine aircraft a day may use it.')],
   t('Add a zero to the number and you have the direction.'), 1],
  [t('Where do pilots aim on the way down to the runway?'), t('At the two thick white blocks, the aiming point.'),
   [t('At the very first stripe.'), t('At the number.'), t('At the far end.')],
   t('This leaves a safe stretch of runway behind them if they come in a little low.'), 2],
  [t('You see four red lights beside the runway. What does that mean?'), t('You are much too low.'),
   [t('You are much too high.'), t('The runway is closed.'), t('You are too fast.')],
   t('All four look red only from below the right path.'), 3],
  [t('On a runway at night, the lights in the middle are all red. How much is left?'), t('300 metres or less.'),
   [t('Exactly half.'), t('Three kilometres.'), t('Nothing: the runway starts here.')],
   t('First red and white take turns, from 900 metres before the end. The last 300 metres are all red.'), 4],
  [t('What does a red sign with white letters tell a pilot on a taxiway?'), t('A runway is right ahead: do not go on without permission.'),
   [t('The way to the terminal.'), t('The name of this taxiway.'), t('The speed limit.')],
   t('Black signs say where you are, and yellow signs show the way.'), 5]]"""

if __name__ == '__main__':
    install('signs', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
