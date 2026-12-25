"""How it works: from gate to gate (an-phases). One flight in six scenes. Step 1 looks down on the airport: pushback, taxi
and lining up. From step 2 one airliner, seen from the side, stays on screen while the world moves past it: take-off,
climb, cruise, descent and approach, landing and the gate. A speed dial or a height scale stands beside it, and a line
at the bottom shows the height through the flight.

Every movement is a function of the moment t (0 to 1) in its step, sampled into keyframes by anim(), and each step
starts where the one before ends. The still picture (reduced motion) is the end of each step.

    python3 tools/drawings/lesson_phases.py
"""
import math
import random

import lesson_axes as ax
from lessonkit import N, NAC, FIN, RUST, ORANGE, YELLOW, RED, BLUE, sky, cloud, labels, keep, step_css, k_css, arrow, wrap_svg, install

P, Q, C = ax.P, ax.Q, ax.C
K, PX, HIGH, LOW, FLOOR = .8, 400, 165, 230, 323      # the airliner: scale, x, its height in flight and on the runway, the runway
CUT, DARK, CARD = '#C3CDD4', '#33495A', '#F7F9F9'
NS = 45


def curve(*pts):
    """A smooth function through (moment, value) points, level at each of them."""
    def f(t):
        if t <= pts[0][0]:
            return pts[0][1]
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if t <= b:
                s = (t - a) / (b - a)
                return u + (v - u) * s * s * (3 - 2 * s)
        return pts[-1][1]
    return f


def distance(v, total):
    """How far the ground has gone by at moment t, for a speed v(t): 0 to total."""
    n = 400
    acc = [0]
    for i in range(n):
        acc.append(acc[-1] + v((i + .5) / n))
    return lambda t: total * acc[round(t * n)] / acc[-1]


SPEED2 = curve((0, 0), (.02, 0), (.54, 280), (1, 330))
SPEED6 = curve((0, 255), (.14, 250), (.48, 34), (.56, 30), (.72, 26), (.8, 0))
GO2, GO6 = distance(SPEED2, 2600), distance(SPEED6, 2600)
GEAR = {2: curve((.72, 1), (.86, 0)), 3: lambda t: 0, 4: lambda t: 0, 5: curve((.7, 0), (.84, 1)), 6: lambda t: 1}
FLAP = {2: lambda t: .6, 3: curve((.12, .6), (.32, 0)), 4: lambda t: 0, 5: curve((.5, 0), (.68, 1)), 6: curve((.56, 1), (.72, 0))}
HEIGHT = {3: curve((0, .6), (1, 11)), 4: lambda t: 11, 5: curve((0, 11), (1, .4))}


def pose(step, t):
    """The airliner in steps 2 to 6: x, y of its centre of gravity and its angle (minus is nose up)."""
    if step == 2:
        a = curve((.46, 0), (.60, 10), (1, 12))(t)
        r = math.radians(a)
        wx, wy = -18, FLOOR - LOW                       # the main wheels, about which the nose comes up
        x, y = PX + wx - (wx * math.cos(r) + wy * math.sin(r)), FLOOR - (wy * math.cos(r) - wx * math.sin(r))
        up = curve((.56, 0), (1, 1))(t)
        return x + (PX - x) * up, y + (HIGH - y) * up, -a
    if step == 3:
        return PX, HIGH, curve((0, -12), (.8, -12), (1, -2))(t)
    if step == 4:
        return PX, HIGH + 4 * math.sin(2 * math.pi * t), -2
    if step == 5:
        return PX, HIGH, curve((0, -2), (.14, 3), (.5, 3), (.68, -3))(t)
    return PX, curve((0, HIGH), (.14, LOW))(t), curve((0, -3), (.12, -4), (.24, 0))(t)


def anim(name, f, n=NS):
    """Keyframes from f(t), which returns the CSS for a moment."""
    v = [f(i / n) for i in range(n + 1)]
    return f'@keyframes {name}{{' + ''.join(f'{100 * i / n:.4g}%{{{v[i]}}}' for i in range(n + 1) if i in (0, n) or not v[i - 1] == v[i] == v[i + 1]) + '}'


def move(step, cls, f, n=NS):
    name = f'ph-{cls[3:]}{step}'
    return f'{S}.c{step} .{cls}{{{f(1)};animation:{name} 9s linear both}}' + anim(name, f, n)


tr = lambda x, y=0, a=None: f'transform:translate({x:.1f}px,{y:.1f}px)' + ('' if a is None else f' rotate({a:.1f}deg)')


# ---- step 1: the airport from above
def route(t):
    """Pushback, taxi and lining up: x, y, heading (0 is up, minus is to the left)."""
    if t < .06:
        return 704, 124, 0
    if t < .24:                                         # backwards, the tail swinging to the right
        s = curve((.06, 0), (.24, 1))(t)
        if s < .45:
            return 704, 124 + 56 * s / .45, 0
        a = (s - .45) / .55 * math.pi / 2
        return 704 + 42 * (1 - math.cos(a)), 180 + 42 * math.sin(a), -math.degrees(a)
    s = curve((.29, 0), (.94, 1))(t)
    L1, L2, L3 = 746 - 150, math.pi * 42, 70
    d = s * (L1 + L2 + L3)
    if d < L1:
        return 746 - d, 222, -90
    if d < L1 + L2:
        a = (d - L1) / 42
        return 150 - 42 * math.sin(a), 264 - 42 * math.cos(a), -90 - math.degrees(a)
    return 150 + d - L1 - L2, 306, -270


def airport():
    small = lambda x, y, r, k=.42, extra='': f'<g transform="translate({x},{y}) rotate({r}) scale({k})"{extra}>{ax.top()}</g>'
    bridge = lambda x: Q(x - 40, 62, 13, 40, '#9FB0BA', 2, 1.6) + P(f'M{x - 40},92 L{x - 9},84 L{x - 7},95 L{x - 34},106 Z', '#C3CDD4', w=1.6)
    cars = ''.join(Q(x, y, 13, 8, c, 2, 1) for x, y, c in ((612, 132, YELLOW), (628, 132, CUT), (644, 132, CUT), (360, 128, YELLOW), (376, 128, CUT), (816, 142, '#FFFFFF')))
    return (Q(0, 0, 1000, 356, '#A9BC9A', 0, 0) + Q(150, 40, 850, 206, '#C9D0D2', 0, 0) + P('M150,198 H1000 V246 H150 Q86,246 86,300 V330 H132 V290 Q132,262 150,246 Z M150,198 Q86,198 86,262 V300 H132 L150,246 Z', '#B4BDC1', w=0)
            + Q(0, 281, 1000, 50, '#6F7C84', 0, 0) + P('M0,284 H1000 M0,328 H1000', st='#FFFFFF', w=2) + P('M150,306 H1000', st='#FFFFFF', w=4, extra='stroke-dasharray="34 24"') + P(''.join(f'M20,{y} H70 ' for y in (290, 296, 302, 310, 316, 322)), st='#FFFFFF', w=3)
            + P('M1000,222 H150 Q108,222 108,264 Q108,306 150,306 M704,222 V96 M470,222 V96 M236,222 V96 M930,222 V96', st='#E2B13C', w=2.4) + P('M88,272 H130 M88,277 H130', st='#E2B13C', w=2)
            + P('M170,0 H1000 V58 H880 L866,66 H760 L748,58 H640 L628,66 H520 L508,58 H400 L388,66 H290 L278,58 H170 Z', '#DDE4E7', w=2.4) + P('M184,22 H1000 M184,40 H1000', st='#A9B8C1', w=2) + ''.join(Q(x, 8, 34, 8, '#7FA6BE', 2, 1) for x in range(200, 990, 56))
            + ''.join(bridge(x) for x in (236, 470, 930)) + f'<g class="ph-jet">{bridge(704)}</g>' + small(236, 124, 0) + small(470, 124, 0) + small(930, 124, 0) + cars
            + f'<g class="ph-taxi"><g class="ph-tug">{P("M0,-46 V-60", w=3)}{Q(-7, -76, 14, 17, YELLOW, 3, 1.6)}{Q(-5, -73, 10, 5, DARK, 1, 0)}</g><g transform="scale(.42)">{ax.top()}</g></g>')


# ---- steps 2 to 6: the airliner, seen from the side
def wheel(x, y, r):
    return C(x, y, r, '#2C353B', 1.6) + C(x, y, round(r * .5, 1), CUT, 1.2) + C(x, y, round(r * .16, 1), DARK, 0)


def airliner():
    main = P('M-28,30 V92', st=N, w=11) + P('M-28,30 V92', st='#DDE5E9', w=6.5) + P('M-26,62 L6,32', st=N, w=5) + wheel(-37, 96, 20) + wheel(-8, 96, 20)
    nose = P('M240,30 V96', st=N, w=9) + P('M240,30 V96', st='#DDE5E9', w=5) + wheel(240, 101, 15)
    over = (f'<g class="ph-flap" style="transform-origin: -76px 24px">{P("M-74,20 L-112,40 L-114,46 L-70,30 Z M-16,36 L-52,56 L-54,62 L-10,44 Z", ORANGE, w=1.6)}</g>'
            + f'<g class="ph-spoil" style="transform-origin: 0px 14px">{P("M-18,18 L-52,-4 L-48,-10 L-10,12 Z M22,24 L-10,2 L-6,-4 L30,18 Z", ORANGE, w=1.6)}</g>')
    rev = '<g class="ph-rev">' + ''.join(arrow(66, yy, 128, yy + d, color=ORANGE, w=6, head=16) for yy, d in ((36, -8), (90, 8))) + '</g>'
    return f'<g class="ph-plane"><g transform="scale({K})"><g class="ph-gear" style="transform-origin: 0px 30px">{main}{nose}</g>{ax.side()}{over}{rev}</g></g>'


def hills(y=318, c1='#BFD0D3', c2='#A9BC9A'):
    return P(f'M0,{y - 22} C120,{y - 44} 220,{y - 40} 340,{y - 24} S560,{y - 50} 700,{y - 32} S900,{y - 48} 1000,{y - 22} V480 H0 Z', c1, w=0) + P(f'M0,{y - 6} C140,{y - 18} 260,{y - 4} 420,{y - 10} S700,{y - 16} 1000,{y - 6} V480 H0 Z', c2, w=0)


twice = lambda s: s + f'<g transform="translate(1000,0)">{s}</g>'
tar = lambda: Q(0, 318, 1000, 40, '#7F8B92', 0, 0) + P('M0,319 H1000', st='#DDE3E5', w=2.4)


def scatter(seed, n, y0, y1, x1=1900):
    r = random.Random(seed)
    return ''.join(cloud(round(x1 * (i + r.random() * .6) / n), round(r.uniform(y0, y1)), round(r.uniform(.9, 1.9), 1)) for i in range(n))


def terminal():
    """Where the ground of step 6 comes to rest: the gate, its bridge reaching the door on the far side."""
    glass = ''.join(Q(x, 196, 34, 74, '#9CC3D8', 3, 1.8) for x in range(730, 1010, 46))
    return (P('M700,150 L760,120 H1100 V322 H700 Z', '#DDE4E7', w=2.6) + P('M688,152 L756,116 H1100', st=DARK, w=7) + glass + P('M700,284 H1100', st='#A9B8C1', w=2) + Q(720, 292, 40, 30, DARK, 2, 1.6)
            + f'<g class="ph-bridge">{P("M588,238 V318 M578,318 H598", st=DARK, w=6)}{Q(560, 182, 180, 48, "url(#axwing)", 3, 2.4)}{P("M590,184 V228 M626,184 V228 M662,184 V228", st="#7F929F", w=2)}{Q(552, 176, 30, 60, CUT, 3, 2.2)}</g>' + P('M700,150 V322', w=2.6))


def dial():
    x, y, r = 896, 128, 62
    ang = lambda v: math.radians(135 + v / 350 * 270)
    ticks = ''.join(P(f'M{x + (r - 5) * math.cos(ang(v)):.1f},{y + (r - 5) * math.sin(ang(v)):.1f} L{x + (r - (16 if v % 100 == 0 else 11)) * math.cos(ang(v)):.1f},{y + (r - (16 if v % 100 == 0 else 11)) * math.sin(ang(v)):.1f}', st='#FFFFFF', w=3 if v % 100 == 0 else 1.6) for v in range(0, 351, 50))
    nums = ''.join(f'<text x="{x + 31 * math.cos(ang(v)):.0f}" y="{y + 34 * math.sin(ang(v)) + 5:.0f}" text-anchor="middle" class="ph-n" data-mx="18">{v}</text>' for v in (100, 200, 300))
    return ('<g class="ph-dial">' + Q(x - 78, y - 78, 156, 156, '#2B3A45', 16, 3) + C(x, y, r, '#141E26', 3, CUT) + ticks + nums + P(f'M{x + 46 * math.cos(ang(240)):.1f},{y + 46 * math.sin(ang(240)):.1f} A46,46 0 0 1 {x + 46 * math.cos(ang(290)):.1f},{y + 46 * math.sin(ang(290)):.1f}', st='#4FD07F', w=5)
            + f'<g class="ph-needle" style="transform-origin: {x}px {y}px">' + P(f'M{x - 12},{y - 3} L{x + 50},{y} L{x - 12},{y + 3} Z', ORANGE, w=0) + '</g>' + C(x, y, 7, CUT, 1.6) + '</g>')


def tape():
    x, y, u = 856, 172, 44
    marks = ''.join(P(f'M{x + 6},{y - k * u} H{x + 24}', w=2.4) + (f'<text x="{x + 104}" y="{y - k * u + 5}" text-anchor="end" class="sm">{k} km</text>' if k % 2 == 0 or k == 11 else '') + P(f'M{x + 6},{y - k * u - u / 2:.0f} H{x + 16}', w=1.4) for k in range(0, 13))
    return (Q(x, 50, 120, 250, CARD, 12, 2.6) + f'<clipPath id="phtp"><rect x="{x + 2}" y="52" width="116" height="246" rx="10"></rect></clipPath><g clip-path="url(#phtp)"><g class="ph-tape">{Q(x, y, 120, 300, "#A9BC9A", 0, 0)}{marks}</g></g>'
            + P(f'M{x - 16},{y - 11} L{x + 4},{y} L{x - 16},{y + 11} Z', RUST, w=1.8))


# ---- the height line at the bottom
EDGE = [24, 130, 270, 480, 620, 800, 976]


def line_y(x):
    return curve((250, 396), (480, 368), (620, 368), (800, 396))(x)


def strip():
    seg = lambda a, b: 'M' + ' L'.join(f'{a + (b - a) * i / 14:.0f},{line_y(a + (b - a) * i / 14):.1f}' for i in range(15))
    o = [Q(0, 356, 1000, 84, CARD, 0, 0), P('M0,356 H1000', w=2.4), P(seg(24, 976), st='#A9B8C1', w=2.4, extra='stroke-dasharray="5 6"')]
    o += [f'<path class="rope k{i}" pathLength="100" d="{seg(EDGE[i - 1], EDGE[i])}" stroke="{N}" stroke-width="4" fill="none" stroke-linecap="round"></path>' for i in range(1, 7)]
    return ''.join(o) + f'<g class="ph-dot">{C(0, 0, 8, ORANGE, 2.2)}</g>'


def svg():
    far = lambda: ''.join(cloud(*c) for c in ((60, 90, 1.4), (330, 60, 1.1), (640, 110, 1.3)))
    dash = lambda a, b, st='#FFFFFF': P(f'M{a},340 H{b}', st=st, w=5, extra='stroke-dasharray="70 50"')
    shade = f'<ellipse class="ph-shade" cx="{PX}" cy="326" rx="190" ry="5" fill="{N}" opacity=".25"></ellipse>'
    puff = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" opacity="{o}"></circle>' for x, y, r, o in ((366, 314, 12, .9), (346, 308, 16, .8), (322, 303, 19, .65), (294, 299, 22, .45)))
    papi = ''.join(C(690 + i * 13, 312, 4.5, c, 1.2) for i, c in enumerate(('#FFFFFF', '#FFFFFF', RED, RED)))
    o = [sky(), ax.defs(), '<defs><linearGradient id="phhigh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2E6A9C"></stop><stop offset="1" stop-color="#A9CCE2"></stop></linearGradient><linearGradient id="phtrail" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0"></stop><stop offset="1" stop-color="#FFFFFF" stop-opacity=".95"></stop></linearGradient></defs>',
         Q(0, 0, 1000, 360, 'url(#phhigh)', 0, 0, extra='class="ph-dark"'),
         f'<g class="ph-s1">{airport()}</g>',
         f'<g class="ph-s2">{far()}<g class="ph-land"><g class="ph-hill">{twice(hills())}</g>{tar()}<g class="ph-run">{dash(0, 3700)}</g>{shade}</g></g>',
         f'<g class="ph-s3"><g class="ph-drop">{hills(300)}</g><g class="ph-up">{scatter(4, 26, -760, 330)}</g></g>',
         f'<g class="ph-s4">{C(120, 78, 30, "#FFF3C9", 0)}{C(120, 78, 46, "#FFF3C9", 0, extra="opacity=.35")}<g class="ph-deck">{twice("".join(cloud(x, y, s) for x, y, s in ((-20, 350, 3.2), (130, 338, 2.6), (300, 352, 3.4), (480, 340, 2.8), (640, 354, 3.3), (820, 342, 2.9), (930, 356, 2.4))))}</g><rect x="0" y="342" width="1000" height="16" fill="#FFFFFF" opacity=".85"></rect><g class="ph-trail"><rect x="0" y="202" width="392" height="7" rx="3" fill="url(#phtrail)"></rect><rect x="0" y="213" width="392" height="5" rx="2" fill="url(#phtrail)" opacity=".6"></rect></g></g>',
         f'<g class="ph-s5"><g class="ph-down">{scatter(9, 24, 0, 900)}</g><g class="ph-rise">{twice(hills(326))}<g class="ph-near">{P("M740,326 H2000 V346 H700 Z", "#7F8B92", w=1.6)}{P("M760,336 H2000", st="#FFFFFF", w=4, extra=chr(34).join(["stroke-dasharray=", "40 30", ""]))}{papi}</g></g><g class="ph-path">{P("M424,176 L742,324", st=RUST, w=3, extra=chr(34).join(["stroke-dasharray=", "9 7", ""]))}</g></g>',
         f'<g class="ph-s6">{far()}{hills()}{tar()}<g class="ph-back">{dash(-2700, -520)}{P("M-480,340 H1100", st=YELLOW, w=3.4)}{terminal()}</g>{shade}<g class="ph-puff">{puff}</g></g>',
         f'<g class="ph-sx">{airliner()}</g>', f'<g class="ph-sv">{dial()}</g>', f'<g class="ph-sh">{tape()}</g>', strip()]
    o += [keep('ph', x, 428, 'middle', i, k) for i, (x, k) in enumerate(((77, 'taxi'), (200, 'to'), (372, 'climb'), (550, 'cruise'), (712, 'desc'), (888, 'land')), 1)]
    L = [(410, 336 if k == 1 else 34, 'middle', k, .8, f'f{k}') for k in range(2, 7)] + [(560, 272, 'middle', 1, .8, 'f1')]
    o.append(labels('ph', L))
    return wrap_svg(''.join(o))


S = '.an.an-phases'
show = lambda cls, steps: f'{S} .{cls}{{opacity:0;visibility:hidden;transition:opacity .7s,visibility .7s}}' + ','.join(f'{S}.c{k} .{cls}' for k in steps) + '{opacity:1;visibility:visible}'
op = lambda f: (lambda t: f'opacity:{f(t):.2f}')
CSS = ''.join([
    step_css(S, 6), k_css(S, 6, 6), *(show(f'ph-s{k}', [k]) for k in range(1, 7)), show('ph-sx', [2, 3, 4, 5, 6]), show('ph-sv', [2, 6]), show('ph-sh', [3, 4, 5]),
    ','.join(f'{S} .ph-{c}' for c in ('taxi', 'plane', 'gear', 'flap', 'spoil', 'needle', 'tape', 'dot', 'bridge', 'puff')) + '{transform-box:view-box}' + f'{S} .ph-taxi,{S} .ph-plane,{S} .ph-dot{{transform-origin:0 0}}{S} .ph-puff{{transform-origin:366px 320px}}',
    # the line at the bottom
    ''.join(move(k, 'ph-dot', lambda t, a=EDGE[k - 1], b=EDGE[k]: tr(a + (b - a) * t, line_y(a + (b - a) * t)), 20) for k in range(1, 7)),
    # step 1
    move(1, 'ph-taxi', lambda t: tr(*route(t)), 90), move(1, 'ph-tug', op(curve((.25, 1), (.28, 0)))), move(1, 'ph-jet', op(curve((.01, 1), (.05, .35), (1, .35)))),
    # the airliner
    f'{S} .ph-n{{fill:#fff;stroke:none;font-size:13px}}@media (max-width:600px){{{S} .ph-n{{font-size:18px}}{S} text.sm{{font-size:23px}}}}',
    f'{S} .ph-spoil{{transform:scale(0)}}{S} .ph-rev{{opacity:0}}{S} .ph-dark{{opacity:0}}',
    ''.join(move(k, 'ph-plane', lambda t, k=k: tr(*pose(k, t))) for k in range(2, 7)),
    ''.join(move(k, 'ph-gear', lambda t, k=k: f'transform:scaleY({GEAR[k](t):.3f})') + move(k, 'ph-flap', lambda t, k=k: f'transform:scale({FLAP[k](t):.3f})') for k in range(2, 7)),
    ''.join(move(k, 'ph-needle', lambda t, f=f: f'transform:rotate({135 + f(t) / 350 * 270:.1f}deg)') for k, f in ((2, SPEED2), (6, SPEED6))),
    ''.join(move(k, 'ph-tape', lambda t, k=k: tr(0, HEIGHT[k](t) * 44)) for k in (3, 4, 5)),
    ''.join(move(k, 'ph-dark', op(lambda t, k=k: max(0, HEIGHT[k](t) - 2) / 9)) for k in (3, 4, 5)),
    # step 2
    move(2, 'ph-run', lambda t: tr(-GO2(t))), move(2, 'ph-hill', lambda t: tr(-GO2(t) * .12)), move(2, 'ph-land', lambda t: tr(0, curve((.56, 0), (1, 30))(t))), move(2, 'ph-shade', op(curve((.56, .25), (.8, 0)))),
    # step 3
    move(3, 'ph-drop', lambda t: tr(0, curve((0, 30), (.4, 130))(t))), move(3, 'ph-up', lambda t: tr(-900 * t, 760 * t)),
    # step 4
    f'{S} .ph-deck{{animation:ph-deck 14s linear infinite}}@keyframes ph-deck{{to{{transform:translateX(-1000px)}}}}{S} .ph-trail{{animation:ph-tr 1.6s ease-in-out infinite alternate}}@keyframes ph-tr{{from{{opacity:.7}}to{{opacity:1}}}}',
    # step 5
    move(5, 'ph-down', lambda t: tr(-900 * t, -620 * t)), move(5, 'ph-rise', lambda t: tr(0, curve((.4, 130), (1, 0))(t))), move(5, 'ph-near', lambda t: tr(curve((.5, 900), (1, 0))(t))), move(5, 'ph-path', op(curve((.8, 0), (.95, 1)))),
    # step 6
    move(6, 'ph-back', lambda t: tr(2600 - GO6(t))), move(6, 'ph-shade', op(curve((0, .05), (.14, .25)))), move(6, 'ph-spoil', lambda t: f'transform:scale({curve((.15, 0), (.19, 1), (.5, 1), (.58, 0))(t):.2f})'),
    move(6, 'ph-rev', op(curve((.18, 0), (.22, 1), (.42, 1), (.48, 0)))), move(6, 'ph-puff', lambda t: f'opacity:{curve((.13, 0), (.15, 1), (.27, 0))(t):.2f};transform:translateX({-160 * max(0, t - .14):.1f}px) scale({1 + 3 * max(0, min(t, .3) - .14):.2f})'),
    move(6, 'ph-dial', op(curve((.8, 1), (.86, 0)))), move(6, 'ph-bridge', lambda t: tr(curve((.82, 150), (.96, 0))(t))),
])

ENTRY = """{ id: 'phases', cls: 'an-phases', ms: 9000, words: ['taxiing', 'cruising-altitude', 'high-lift', 'landing-gear'], title: t('From gate to gate'), steps: [
      [t('Taxi out'), t('After pushback from the gate the engines start, and the aircraft taxis along the taxiways to the runway, following the ground controllers. The flaps are set for take-off on the way.')],
      [t('Take-off'), t('Cleared for take-off, the pilots set take-off thrust and the aircraft speeds down the runway. At about 250 to 300 km/h the pilot raises the nose and it lifts off. The landing gear comes up seconds later.')],
      [t('Climb'), t('The aircraft climbs at high thrust, tucking the flaps away as it speeds up. Reaching the cruising altitude, 10 to 12 km up, takes about 20 minutes.')],
      [t('Cruise'), t('In cruise the aircraft flies level at about 900 km/h through thin, cold air, where it burns the least fuel for the distance. Most of a long flight is spent here.')],
      [t('Descent and approach'), t('About 150 to 200 km from the airport the thrust comes back and the long descent begins. Near the airport, controllers line the aircraft up with the runway, and the flaps and the landing gear come down for the final approach.')],
      [t('Landing and taxi in'), t('The aircraft touches down at about 250 km/h. Spoilers, reverse thrust and brakes slow it down, then it taxis to the gate, where a jet bridge or stairs are waiting.')]] },"""

LABELS = ("ph_taxi: t('Taxi'), ph_to: t('Take-off'), ph_climb: t('Climb'), ph_cruise: t('Cruise'), ph_desc: t('Descent'), ph_land: t('Landing'), "
          "ph_f1: t('Gate to runway: a few minutes'), ph_f2: t('Lift-off at about 280 km/h'), ph_f3: t('About 20 minutes to the top'), "
          "ph_f4: t('10 to 12 km up, about 900 km/h'), ph_f5: t('The descent starts about 200 km out'), ph_f6: t('Touchdown at about 250 km/h')")

TERMS = [
    ('cruising-altitude', 'Size and speed', 'Cruising altitude', 'The height an airliner flies at for most of a trip, usually 10 to 12 km. The air there is thin, so there is less drag and the engines burn less fuel for the distance; it is also above most of the weather.', None, ['cruising altitude', 'cruise altitude']),
]

DEEP = r"""{
      eqs: [
        ['T = 288.15 − 0.0065 h', t('Temperature in the standard atmosphere'), t('T equals 288.15 minus 0.0065 times h'),
          t('From 15 °C at sea level the air cools by 6.5 °C for every kilometre up, to −56.5 °C at 11 km. Above that, in the lower stratosphere, it stays the same.')],
        ['p = 101 325 (T ÷ 288.15)^{5.2559}', t('Pressure in the standard atmosphere'), t('p equals 101 325 times T over 288.15 to the power 5.2559'),
          t('Pressure falls with height, faster than the temperature: at 11 km it is less than a quarter of the sea-level value.')],
        ['ρ = p ÷ (R T)', t('Air density'), t('rho equals p divided by R times T'),
          t('The gas law gives the density from the pressure and the temperature. This is the density the lift and flaps calculators use.')],
        ['R = (V ÷ (g c)) × (L/D) × ln(W_0 ÷ W_1)', t('The Breguet range equation'), t('Range equals V over g c, times L over D, times the natural log of W 0 over W 1'),
          t('How far a jet can fly: fast, efficient engines (a low c), a clean aircraft (a high L/D) and a large share of fuel in the take-off weight all add range.')]],
      sym: [['h', t('Height above sea level'), 'm'], ['T', t('Air temperature'), 'K'], ['p', t('Air pressure'), 'Pa'], ['R', t('Gas constant of air, 287.05'), 'J/(kg K)'], ['R', t('Range, in the Breguet equation'), 'm'],
        ['V', t('Cruise speed'), 'm/s'], ['c', t('Thrust-specific fuel consumption: fuel burned each second for each newton of thrust'), 'kg/(N s)'],
        ['L/D', t('Lift-to-drag ratio'), '–'], ['W_0', t('Weight at take-off'), 'N'], ['W_1', t('Weight at landing, after the fuel is burned'), 'N']],
      exH: t('Worked example: how far a wide-body airliner can fly'),
      ex: [t('At 11 km the standard atmosphere gives T = 288.15 − 0.0065 × 11 000 = 216.65 K (−56.5 °C), p ≈ 22 600 Pa and ρ ≈ 0.364 kg/m³: the air the lift lesson’s airliner cruises in.'),
        t('A long-haul wide-body cruises at about V = 250 m/s (900 km/h) with L/D ≈ 18. Its modern engines burn about c = 1.56 × 10⁻⁵ kg of fuel per newton of thrust each second (0.55 lb/(lbf h)).'),
        t('Fuel makes up 35% of its take-off weight, so W_0 ÷ W_1 = 1 ÷ 0.65 and ln(1 ÷ 0.65) ≈ 0.431.'),
        t('Range: R = (250 ÷ (9.81 × 1.56 × 10⁻⁵)) × 18 × 0.431 ≈ 12 700 km.'),
        t('That is an estimate. Real flights burn more in the climb, fly part of the way lower and slower, and land with fuel to spare for reserves, so the airline’s figure is lower.')],
      calc: { note: t('Change the aircraft and its engines and see how far it can fly. The values start at the worked example.'),
        inputs: [{ k: 'ld', label: t('Lift-to-drag ratio'), min: 10, max: 22, step: 0.5, val: 18, unit: 'ld' }, { k: 'v', label: t('Cruise speed'), min: 500, max: 1000, step: 10, val: 900, unit: 'kmh' },
          { k: 'c', label: t('Fuel consumption of the engines'), min: 12, max: 28, step: 0.1, val: 15.6, unit: 'tsfc' }, { k: 'f', label: t('Fuel share of the take-off weight'), min: 0, max: 45, step: 1, val: 35, unit: 'pct' }],
        run: (x, U) => { const R = U.P.range(x.v / 3.6, x.c * 1e-6, x.ld, 1, 1 - x.f / 100), h = R / (x.v / 3.6) / 3600;
          return { rows: [[t('Range'), U.nf(Math.round(R / 1e5) * 100) + ' km'], [t('Time in the air'), x.f > 0 ? tf(t('about {h} hours'), { h: U.nf(h, 1) }) : '–']], warn: x.c > 22,
            say: x.f <= 0 ? t('No fuel, no range.')
              : x.c > 22 ? t('Engines this thirsty are like the first jet engines of the 1950s: modern turbofans burn about 15 g/(kN·s).')
              : R < 3000e3 ? t('A short- or medium-haul range, enough for flights within a continent.')
              : R < 9000e3 ? t('A long-haul range, enough to cross an ocean.')
              : t('An ultra-long range: halfway round the world is about 20 000 km.') }; } },
      src: [[t('NASA Glenn Research Center: Earth Atmosphere Model'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/earth-atmosphere-equation-metric/', t('the standard atmosphere, after ICAO Doc 7488, the Manual of the ICAO Standard Atmosphere')],
        [t('MIT Unified Engineering: Aircraft Range, the Breguet Range Equation'), 'https://web.mit.edu/16.unified/www/FALL/thermodynamics/notes/node98.html'],
        [t('NASA Glenn Research Center: Lift to Drag Ratio'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/lift-to-drag-ratio/'],
        [t('J. D. Anderson: Introduction to Flight (McGraw-Hill)'), '', t('the chapter on airplane performance, for the range equation')]] }"""


QUIZ = r"""[
  [t('Why do airliners cruise at 10–12 km?'), t('The thin air means less drag, so less fuel for each kilometre.'),
   [t('To fly above the birds.'), t('Because the engines need cold air to start.'), t('To be closer to the satellites.')],
   t('The wings and engines are designed for this thin air, where the aircraft burns the least fuel for the distance.'), 4],
  [t('How cold is the air at 11 km in the standard atmosphere?'), t('About −56 °C.'),
   [t('About 0 °C.'), t('About −20 °C.'), t('About −100 °C.')],
   t('It cools by 6.5 °C for each kilometre: 15 − 6.5 × 11 ≈ −56.'), 4],
  [t('Why does the landing gear come up soon after lift-off?'), t('To cut drag, so the aircraft climbs better.'),
   [t('To make the aircraft lighter.'), t('So the tyres can cool down.'), t('Only because the rules say so.')],
   t('The wheels and legs make a lot of drag; tucked away, they leave more thrust for climbing.'), 2],
  [t('In the Breguet range equation, what does a higher lift-to-drag ratio give?'), t('More range from the same fuel.'),
   [t('A higher top speed.'), t('A shorter take-off.'), t('Room for more passengers.')],
   t('Range grows in step with L/D: a wing with less drag for its lift flies further on each tonne of fuel.'), 4],
  [t('Why does an airliner start its descent so far from the airport?'), t('To come down gently with the engines near idle, which saves fuel.'),
   [t('To see the airport better.'), t('Because the fuel is heavy.'), t('Only because of air traffic rules.')],
   t('A long, shallow descent trades height for distance with almost no thrust.'), 5]]"""

if __name__ == '__main__':
    install('phases', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
