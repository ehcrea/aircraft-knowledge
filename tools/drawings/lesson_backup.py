"""How it works: backup systems (an-backup). Oil under pressure moves the big surfaces (step 1), three separate systems (2),
a leak in one of them (3), where the electricity comes from (4), the small propeller that swings out (5) and three
sensors that outvote a wrong one (6).

    python3 tools/drawings/lesson_backup.py

The layout is a general one: three systems of oil, two of them driven by the engines, as on many airliners.
"""
import math

import lesson_axes as ax
from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lessonkit import (N, SKIN, WING, FIN, NAC, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, GREY, sky, labels, step_css, show_css, arrow,
                       naca, wrap_svg, install)

S = '.an.an-backup'
CARD, STEEL, DARK, NIGHT, OFF = '#FFFDF8', '#B9C6CE', '#2A3F4E', '#0E1F2C', '#A9B3B8'
HIGH, LOW = '#E8843C', '#8DB9D6'                       # oil under pressure, oil on its way back
SYS = ('#2E9B62', '#3478C8', '#D9A014')                # the three systems: green, blue, yellow
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'
pipe = lambda d, c, w=9: P(d, st=N, w=w + 4, extra=ROUND) + P(d, st=c, w=w, extra=ROUND)
flow = lambda d, cls='': f'<path class="bk-flow {cls}" d="{d}" stroke="#FFFFFF" stroke-width="3" fill="none" stroke-linecap="round"></path>'
AF = naca(0, 0, 1, m=0, t=.13, n=24)


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    return ax.defs() + '<defs>' + lin('bkst', 1, (0, '#7D909D'), (.3, '#F4F7F8'), (.6, '#C2CDD4'), (1, '#64798A')) + '</defs>'


# ---------------------------------------------------------------- step 1: oil pushes a piston
HX, HY, HORN, CX0, CX1, CY = 770, 118, 124, 394, 652, 242     # hinge of the elevator, length of its horn, the cylinder


def one():
    c = 400                                               # chord of the tailplane
    X = lambda p: HX + c * (p[0] - .62)
    pts = lambda qs, ox=0, oy=HY: 'M' + ' L'.join(f'{X(u) - ox:.1f},{oy + c * u[1]:.1f}' for _, u, l in qs) + ' L' + ' L'.join(f'{X(l) - ox:.1f},{oy + c * l[1]:.1f}' for _, u, l in reversed(qs)) + ' Z'
    front, rear = [q for q in AF if q[0] <= .6], [q for q in AF if q[0] >= .61]
    o = [Q(16, 40, 968, 384, CARD, 16, 2.6)]
    # pipes from the pump to the valve, and from the valve to both ends of the cylinder
    o += [pipe(f'M196,360 H470', HIGH), flow('M196,360 H470', 'bk-pr'), pipe(f'M470,383 H196', LOW), flow('M470,383 H196', 'bk-pr')]
    for x, k in ((CX0 + 16, 'a'), (CX1 - 16, 'b')):
        d = f'M{500 if k == "a" else 546},340 V308 H{x} V{CY + 34}'
        o += [pipe(d, LOW), f'<g class="bk-h{k}">{P(d, st=HIGH, w=9, extra=ROUND)}</g>']
    o += [Q(464, 334, 118, 72, 'url(#bkst)', 8, 2.6), Q(478, 356, 90, 28, '#EAF1F4', 4, 2), f'<g class="bk-spool">{Q(486, 358, 18, 24, DARK, 3, 0)}{Q(540, 358, 18, 24, DARK, 3, 0)}{Q(500, 366, 44, 8, DARK, 0, 0)}</g>']
    # the cylinder, cut open
    o += [f'<clipPath id="bkcyl"><rect x="{CX0}" y="{CY - 30}" width="{CX1 - CX0}" height="60"></rect></clipPath>', Q(CX0 - 12, CY - 42, CX1 - CX0 + 24, 84, 'url(#bkst)', 8, 2.8)]
    o.append(f'<g clip-path="url(#bkcyl)">{Q(CX0, CY - 30, CX1 - CX0, 60, LOW, 0, 0)}<g class="bk-ha">{Q(CX0, CY - 30, CX1 - CX0, 60, HIGH, 0, 0)}</g><g class="bk-pist">{Q(526, CY - 30, 200, 60, LOW, 0, 0)}<g class="bk-hb">{Q(526, CY - 30, 200, 60, HIGH, 0, 0)}</g></g></g>')
    o.append(Q(CX0, CY - 30, CX1 - CX0, 60, 'none', 0, 2))
    o.append(f'<g class="bk-pist">{Q(526, CY - 8, HX - 526, 16, "url(#bkst)", 4, 2.2)}{Q(510, CY - 29, 26, 58, "url(#bkst)", 4, 2.4)}</g>' + Q(CX1 - 1, CY - 16, 16, 32, STEEL, 3, 2.2))
    # the tailplane: fixed in front, the elevator behind
    o.append(f'<g class="bk-elev" style="transform-origin:{HX}px {HY}px">{P(pts(rear), ORANGE, w=2.6)}{P(f"M{HX - 12},{HY} L{HX - 9},{HY + HORN + 8} H{HX + 9} L{HX + 12},{HY} Z", STEEL, w=2.4)}{C(HX, HY + HORN, 7, DARK, 2)}</g>')
    o += [P(pts(front), 'url(#axwing)', w=2.8), C(HX, HY, 7, '#FFFFFF', 2.4)]
    # the pilot's stick and the pump
    o += [Q(40, 116, 172, 142, '#EAF1F4', 12, 2), P('M212,190 H352 V347 H458', st=RUST, w=2.6, extra='stroke-dasharray="7 6"'), P('M450,340 L460,347 L450,354', st=RUST, w=2.6),
          f'<g transform="translate(-468,20) scale(.68)"><g transform="translate(-16,18)">{ax.grip("bk-grip")}</g></g>',
          C(150, 376, 38, 'url(#bkst)', 2.8), C(150, 376, 26, '#EAF1F4', 2), f'<g class="bk-pump" style="transform-origin:150px 376px">' + ''.join(f'<path transform="rotate({i * 60} 150 376)" d="M146,366 L144,354 H156 L154,366 Z" fill="{DARK}"></path>' for i in range(6)) + C(150, 376, 12, DARK, 0) + '</g>']
    return ''.join(o)


# ---------------------------------------------------------------- steps 2 and 3: three separate systems
def craft(fail):
    """The aircraft from above with its three systems of oil; with fail, the yellow one has leaked out."""
    k, cx, cy = 1.66, 296, 236
    T = lambda x, y: f'{cx + k * x:.1f},{cy + k * y:.1f}'
    o = [f'<g transform="translate({cx},{cy}) scale({k})"><g class="bk-top">{ax.top()}</g>']
    for i, s in enumerate((-1, 1)):                      # ailerons and elevators; the rudder is part of the drawing
        o.append(f'<g class="bk-ail{i}">{P(f"M{s * 70},22 L{s * 92},33 L{s * 90},38 L{s * 69},27 Z", ORANGE, w=1.1)}</g><g class="bk-el{i}">{P(f"M{s * 9},84 L{s * 39},89 L{s * 38},95 L{s * 9},92 Z", ORANGE, w=1.1)}</g>')
    o.append('</g>')
    routes = ((('M-37,-6 L-5,4 V88', 'M-5,14 L-78,26', 'M-5,14 L74,23', 'M-5,82 L-24,88', 'M-5,82 L20,86', 'M-5,-6 L-16,4')),
              (('M0,-44 V90', 'M0,22 L-84,31', 'M0,22 L84,31', 'M0,88 L-30,91', 'M0,88 L30,91')),
              (('M37,-6 L5,4 V88', 'M5,78 L-18,85', 'M5,78 L24,87', 'M5,-6 L16,4')))
    for i, ds in enumerate(routes):
        off = fail and i == 2
        c = OFF if off else SYS[i]
        pts = [' '.join(('ML'[j > 0] if q[0] in 'ML' else 'V') + (T(*map(float, q[1:].split(','))) if q[0] in 'ML' else f'{cy + k * float(q[1:]):.1f}') for j, q in enumerate(d.split())) for d in ds]
        o.append(''.join(P(d, st='#FFFFFF', w=7, extra=ROUND) for d in pts) + ''.join(P(d, st=c, w=4.4, extra=ROUND + (' stroke-dasharray="7 7"' if off else '')) for d in pts))
        if not off:
            o.append(''.join(flow(d, 'bk-sm') for d in pts))
        x, y = ((-37, -8), (0, -48), (37, -8))[i]
        X, Y = cx + k * x, cy + k * y
        o.append(C(round(X, 1), round(Y, 1), 13, c, 2.4) + f'<g class="{"" if off else "bk-pump"}" style="transform-origin:{X:.1f}px {Y:.1f}px">{P(f"M{X - 7:.1f},{Y:.1f} H{X + 7:.1f} M{X:.1f},{Y - 7:.1f} V{Y + 7:.1f}", st="#FFFFFF", w=3.4)}</g>')
    if fail:
        x, y = cx + 5 * k, cy + 48 * k
        o += [''.join(f'<path class="bk-drop bk-d{j}" d="M{x + dx:.1f},{y:.1f} q-6,10 0,14 q6,-4 0,-14 Z" fill="{SYS[2]}" stroke="{N}" stroke-width="1.4"></path>' for j, dx in enumerate((8, 18, 28))), C(round(x, 1), round(y, 1), 8, RED, 2), P(f'M{x + 10:.1f},{y:.1f} L436,{y:.1f}', w=1.6)]
    return ''.join(o)


USE = (('rud', '111'), ('el', '111'), ('ail', '110'), ('brk', '101'), ('gear', '100'))
ROWY = lambda i: 146 + 54 * i


def table(fail):
    o = [Q(596, 40, 388, 384, CARD, 16, 2.6)] + [C(876 + 38 * j, 98, 14, OFF if fail and j == 2 else SYS[j], 2.4) for j in range(3)] + [P('M612,120 H968', st=N, w=2)]
    if fail:
        o.append(P('M940,86 L964,110 M964,86 L940,110', st=RED, w=5, extra=ROUND))
    for i, (_, u) in enumerate(USE):
        y = ROWY(i)
        o.append(P(f'M612,{y + 27} H968', st='#D9DED9', w=1.6) if i < 4 else '')
        for j in range(3):
            if u[j] == '1':
                gone = fail and j == 2
                o.append(C(876 + 38 * j, y, 10, 'none' if gone else SYS[j], 2, OFF if gone else N))
    return ''.join(o)


two = lambda: Q(16, 40, 560, 384, '#E4EEF3', 16, 2.6) + craft(False) + table(False)
three = lambda: Q(16, 40, 560, 384, '#E4EEF3', 16, 2.6) + craft(True) + table(True)


# ---------------------------------------------------------------- step 4: where the electricity comes from
SRC = lambda i: 82 + 70 * i
ON = ((0, .22), (0, .42), (.42, .62), (.62, .8), (.8, 1))   # when each source works: two engines, tail engine, battery, small propeller


def icon(i, y):
    x = 60
    if i < 2:
        return P(f'M{x - 24},{y - 17} H{x + 14} L{x + 26},{y - 8} V{y + 8} L{x + 14},{y + 17} H{x - 24} Q{x - 18},{y} {x - 24},{y - 17} Z', NAC, w=2.2) + P(f'M{x - 20},{y - 14} Q{x - 13},{y} {x - 20},{y + 14}', st=DARK, w=5)
    if i == 2:
        return P(f'M{x - 26},{y - 14} L{x + 26},{y - 4} V{y + 4} L{x - 26},{y + 14} Z', SKIN, w=2.2) + C(x - 6, y, 7, STEEL, 2) + P(f'M{x + 4},{y} H{x + 20}', st=DARK, w=5)
    if i == 3:
        return Q(x - 22, y - 14, 44, 30, '#EAF1F4', 4, 2.4) + Q(x - 15, y - 20, 9, 6, DARK, 0, 1.6) + Q(x + 6, y - 20, 9, 6, DARK, 0, 1.6) + P(f'M{x - 16},{y + 1} H{x - 5} M{x + 5},{y + 1} H{x + 16} M{x + 10.5},{y - 5} V{y + 7}', st=N, w=3)
    return P(f'M{x},{y} L{x - 4},{y - 22} H{x + 4} Z M{x},{y} L{x + 17},{y + 15} L{x + 21},{y + 7} Z M{x},{y} L{x - 17},{y + 15} L{x - 21},{y + 7} Z', DARK, w=1.6) + C(x, y, 6, ORANGE, 2)


def screen(x, y, w, h, body):
    return Q(x, y, w, h, '#0A1319', 6, 2.6, '#53656F') + body


def four():
    o = [Q(16, 40, 550, 384, CARD, 16, 2.6), Q(586, 40, 398, 384, '#3B4E5B', 16, 2.6)]
    bx = 520
    o.append(P(f'M{bx},{SRC(0)} V{SRC(4)}', st=OFF, w=10, extra=ROUND) + P(f'M{bx},232 H630', st=OFF, w=10, extra=ROUND) + P(f'M{bx},{SRC(0)} V{SRC(4)} M{bx},232 H630', st=YELLOW, w=6, extra=ROUND))
    for i in range(5):
        y = SRC(i)
        o += [icon(i, y), P(f'M432,{y} H{bx}', st=OFF, w=6, extra=ROUND), C(432, y, 13, '#C9D0D2', 2.4), f'<g class="bk-src{i}">{P(f"M432,{y} H{bx}", st=YELLOW, w=6, extra=ROUND)}{C(432, y, 13, SYS[0], 2.4)}{P(f"M426,{y} L431,{y + 5} L439,{y - 5}", st="#FFFFFF", w=3.2, extra=ROUND)}</g>']
        if i < 4:
            o.append(f'<g class="bk-off{i}">{P(f"M424,{y - 8} L440,{y + 8} M440,{y - 8} L424,{y + 8}", st=RED, w=4.4, extra=ROUND)}</g>')
    # the pilots' screens: four at first, then only the two that matter most
    pfd = Q(622, 122, 146, 58, '#3C86C4', 0, 0) + Q(622, 180, 146, 48, '#8A5A32', 0, 0) + P('M622,180 H768', st='#FFFFFF', w=2.4) + P('M660,180 H684 V188 M730,180 H706 V188', st=LYEL, w=4) + C(695, 180, 3, LYEL, 0)
    radio = ''.join(Q(806, 138 + 32 * j, 88, 18, '#17303F', 3, 0) + P(f'M814,{147 + 32 * j} h{38 + 14 * (j % 2)}', st='#5FE08F', w=6) for j in range(3)) + C(926, 160, 13, STEEL, 2) + C(926, 200, 13, STEEL, 2)
    nav = P('M695,376 V300 L734,276', st='#C06BE0', w=3.4) + ''.join(f'<path d="M{695 - r},372 a{r},{r} 0 0 1 {2 * r},0" stroke="#9DB1BC" stroke-width="1.8" fill="none"></path>' for r in (36, 68)) + P('M695,362 L687,378 H703 Z', '#FFFFFF', w=0)
    eng = ''.join(f'<path d="M{x - 26},330 a26,26 0 1 1 44,18" stroke="#5FE08F" stroke-width="6" fill="none"></path>' + P(f'M{x},330 L{x + 17},314', st='#FFFFFF', w=3.4) for x in (838, 912))
    o += [screen(612, 112, 166, 126, f'{pfd}'), screen(796, 112, 166, 126, radio), screen(612, 260, 166, 130, f'<g class="bk-lux">{nav}</g>'), screen(796, 260, 166, 130, f'<g class="bk-lux">{eng}</g>')]
    return ''.join(o)


LYEL = '#FFD23F'


# ---------------------------------------------------------------- step 5: the small propeller that swings out
def five():
    o = [Q(16, 40, 470, 384, '#E4EEF3', 16, 2.6), Q(506, 40, 478, 384, '#E4EEF3', 16, 2.6)]
    k, cx, cy = .74, 236, 216
    X, Y = cx + 168 * k, cy + 40 * k
    o += [f'<g transform="translate({cx},{cy}) scale({k})">{ax.side()}</g>', P(f'M{X:.1f},{Y:.1f} v18', st=N, w=5) + f'<ellipse cx="{X:.1f}" cy="{Y + 20:.1f}" rx="3.4" ry="13" fill="{DARK}"></ellipse>', C(round(X, 1), round(Y + 12, 1), 25, 'none', 3.4, RUST),
          P(f'M{X + 20:.1f},{Y - 3:.1f} L506,70 M{X + 20:.1f},{Y + 27:.1f} L506,400', st=N, w=1.4, extra='stroke-dasharray="5 6"')]
    # close up: the belly cut open, the arm on its hinge, a pump and a generator behind the turbine
    bx = 720
    o += [f'<clipPath id="bkbel"><rect x="508" y="42" width="474" height="380" rx="14"></rect></clipPath><g clip-path="url(#bkbel)">']
    o += [Q(500, 40, 500, 146, '#F4F1E8', 0, 0), ''.join(P(f'M{x},40 V176', st='#C9D3DA', w=7) for x in (530, 900, 960)), P('M500,186 H536 M782,186 H1000', st=N, w=17) + P('M500,186 H534 M784,186 H1000', st='#D5DCE0', w=11)]
    o.append(''.join(f'<path class="flow" d="M990,{y} H{x}" stroke="{BLUE}" stroke-width="2.8" fill="none" opacity=".75"></path>' for y, x in ((222, 500), (262, 756), (304, 756), (348, 500))))
    o += [pipe(f'M{bx},122 V90 H560', SYS[0], 7), flow(f'M{bx},122 V90 H560', 'bk-ro'), pipe(f'M{bx + 12},122 V90 H890', YELLOW, 7), flow(f'M{bx + 12},122 V90 H890', 'bk-ro')]
    blades = f'<ellipse cx="22" cy="-29" rx="4.4" ry="29" fill="{DARK}"></ellipse>'
    o.append(f'<g transform="translate({bx},132)"><g class="bk-arm">{P("M-9,0 L-7,128 H7 L9,0 Z", "url(#bkst)", w=2.4)}{P("M-34,140 Q-34,122 -12,122 H10 Q20,128 20,140 Q20,152 10,158 H-12 Q-34,158 -34,140 Z", "url(#bkst)", w=2.6)}{P("M18,130 Q34,132 36,140 Q34,148 18,150 Z", ORANGE, w=2.2)}<g transform="translate(0,140)"><g class="bk-park">{blades}<g transform="scale(1,-1)">{blades}</g></g><g class="bk-spin"><ellipse cx="22" cy="0" rx="8" ry="60" fill="{GREY}" fill-opacity=".28"></ellipse><g class="bk-edge">{blades}<g transform="scale(1,-1)">{blades}</g></g></g></g></g>{C(0, 0, 17, STEEL, 2.6)}{C(0, 0, 6, DARK, 0)}</g>')
    o.append(f'<g class="bk-door">{P("M534,186 H784", st=N, w=17)}{P("M536,186 H782", st="#E9EDEE", w=11)}</g></g>' + Q(506, 40, 478, 384, 'none', 16, 2.6))
    return ''.join(o)


# ---------------------------------------------------------------- step 6: three sensors and a vote
AT = lambda v: -135 + 270 * v / 400


def dial(x, y, r, cls, v=250):
    t = ''.join(P(f'M{x + r * .86 * math.sin(math.radians(AT(u))):.1f},{y - r * .86 * math.cos(math.radians(AT(u))):.1f} L{x + r * .7 * math.sin(math.radians(AT(u))):.1f},{y - r * .7 * math.cos(math.radians(AT(u))):.1f}', st='#F3F0E8', w=2.4) for u in range(0, 401, 50))
    return C(x, y, r, '#1B2A35', 3.4) + t + f'<g class="{cls}" style="transform-origin:{x}px {y}px;transform:rotate({AT(v):.1f}deg)">{P(f"M{x - 4},{y + 9} L{x},{y - r * .72:.1f} L{x + 4},{y + 9} Z", ORANGE, w=0)}</g>' + C(x, y, 6, STEEL, 2)


def six():
    o = [Q(16, 40, 968, 384, CARD, 16, 2.6)]
    ys = (112, 232, 352)
    for i, y in enumerate(ys):
        bad = i == 2
        o += [P(f'M52,{y + 6} H120 V{y - 6} H52 Q40,{y - 6} 36,{y} Q40,{y + 6} 52,{y + 6} Z', 'url(#bkst)', w=2.2), P(f'M92,{y - 6} L104,{y - 26} H132 L128,{y - 6} Z', NAC, w=2), P(f'M128,{y} H168', st=N, w=6), dial(220, y, 50, f'bk-n{i}', 90 if bad else 250)]
        d = f'M276,{y} H400 L470,{232 + (i - 1) * 34} H520'
        o += [P(d, st=OFF, w=10, extra=ROUND), f'<g class="bk-w{i}">{P(d, st=SYS[0], w=6, extra=ROUND)}{flow(d, "bk-sm")}</g>']
    o.append(f'<g class="bk-x">{C(376, 352, 23, RED, 2.6)}{P("M366,342 L386,362 M386,342 L366,362", st="#FFFFFF", w=5.4, extra=ROUND)}</g>')
    o += [Q(520, 156, 168, 152, DARK, 14, 2.8), ''.join(P(f'M{x},{y0} v{h}', st=GREY, w=5) for x in range(544, 680, 24) for y0, h in ((144, 11), (309, 11)))]
    for i in range(3):                                   # the vote: two agree, one is left out
        x = 560 + 44 * i
        o.append(f'<g class="bk-v{i}">{C(x, 232, 17, SYS[0], 2.4)}{P(f"M{x - 7},232 L{x - 2},238 L{x + 8},226", st="#FFFFFF", w=3.8, extra=ROUND)}</g>')
        if i == 2:
            o.append(f'<g class="bk-x">{C(x, 232, 17, RED, 2.4)}{P(f"M{x - 6},226 L{x + 6},238 M{x + 6},226 L{x - 6},238", st="#FFFFFF", w=3.8, extra=ROUND)}</g>')
    o += [P('M688,232 H760', st=OFF, w=10) + P('M688,232 H760', st=SYS[0], w=6), flow('M688,232 H760', 'bk-sm'), dial(852, 232, 86, 'bk-out')]
    return ''.join(o)


def svg():
    o = [sky(), defs()] + [f'<g class="bk-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, three, four, five, six))]
    L = [(40, 98, 'start', 1, .4, 'stick'), (150, 328, 'middle', 1, .8, 'pump'), (374, 186, 'start', 1, 1.6, 'pist'), (604, 376, 'start', 1, 1.2, 'valve'), (880, 198, 'middle', 1, 2, 'elev'), (262, 342, 'middle', 1, 1, 'hot'), (300, 415, 'middle', 1, 1.4, 'cold'),
         (40, 70, 'start', 2, .4, 'three'), (612, 104, 'start', 2, .8, 'who'), (40, 70, 'start', 3, .4, 'leak'), (612, 104, 'start', 3, 1.6, 'left'), (444, 320, 'start', 3, .8, 'out')]
    L += [(612, ROWY(i) + 6, 'start', st, .9 + .15 * i, f'{k}') for st in (2, 3) for i, (k, _) in enumerate(USE)]
    L += [(102, SRC(i) + 6, 'start', 4, .3 + .2 * i, f's{i}') for i in range(5)] + [(785, 78, 'middle', 4, 1.6, 'scr'),
          (236, 74, 'middle', 5, .4, 'fall'), (596, 72, 'middle', 5, 1.4, 'oil'), (850, 72, 'middle', 5, 1.8, 'ele'), (850, 414, 'middle', 5, 1, 'wind'), (236, 400, 'middle', 5, .8, 'hid'),
          (320, 74, 'start', 6, .4, 'sens'), (300, 400, 'start', 6, 1, 'bad'), (604, 128, 'middle', 6, 1.6, 'vote'), (604, 344, 'middle', 6, 2, 'two'), (852, 126, 'middle', 6, 2.2, 'shown')]
    sm = {k: 'sm' for k in ('hot', 'cold', 'out', 'wind', 'hid', 'two', 'who', 'left')}
    sm.update(scr='bk-lt')
    o.append(labels('bk', L, sm))
    return wrap_svg(''.join(o))


D2 = math.pi / 180
mv = smooth((0, 0), (.08, 0), (.24, 1), (.4, 1), (.62, -1), (.8, -1), (.96, 0), (1, 0))     # 1: elevator up
goes = lambda t: (mv(min(1, t + .01)) - mv(max(0, t - .01))) * 9                             # which way the piston moves
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
wob = lambda t, a: a * math.sin(2 * math.pi * t)
on = lambda a, b: lambda t: f'opacity:{clamp((t - a) / .02 + (1 if a == 0 else 0)) * clamp((b - t) / .02 + (1 if b == 1 else 0)):.2f}'
arm = smooth((0, 88), (.1, 88), (.28, 0), (.94, 0), (1, 88))
bad = smooth((0, 250), (.16, 250), (.44, 90), (.92, 90), (1, 250))
xx = smooth((0, 0), (.34, 0), (.4, 1), (.92, 1), (.98, 0), (1, 0))
CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'bk-s{k}', [k]) for k in range(1, 7)), f'{S} text.bk-lt{{fill:#F3F0E8;stroke:{DARK}}}',
    f'{S} .bk-flow{{stroke-dasharray:2 16;animation:bk-run 1s linear infinite}}{S} .bk-sm{{stroke-width:2.4;stroke-dasharray:1 13;animation-duration:1.1s}}@keyframes bk-run{{to{{stroke-dashoffset:-54}}}}',
    f'{S} .bk-pump{{animation:bk-turn 2.4s linear infinite}}@keyframes bk-turn{{to{{transform:rotate(360deg)}}}}',
    loop('bk-pist', lambda t: f'transform:translateX({HORN * math.sin(18 * D2 * mv(t)):.1f}px)', .3, 9, 60), loop('bk-elev', lambda t: f'transform:rotate({-18 * mv(t):.1f}deg)', .3, 9, 60),
    loop('bk-ha', lambda t: f'opacity:{clamp(.5 + 3 * goes(t)) if abs(goes(t)) > .02 else (1 if mv(t) >= 0 else 0):.2f}', .3, 9, 60), loop('bk-hb', lambda t: f'opacity:{1 - (clamp(.5 + 3 * goes(t)) if abs(goes(t)) > .02 else (1 if mv(t) >= 0 else 0)):.2f}', .3, 9, 60),
    loop('bk-spool', lambda t: f'transform:translateX({9 * clamp(goes(t), -1, 1):.1f}px)', .3, 9, 60), loop('bk-grip', lambda t: f'transform:rotate({-15 * mv(min(1, t + .03)):.1f}deg)', .3, 9, 60, extra='transform-origin:868px 288px;'),
    ''.join(loop(f'bk-{n}{i}', lambda t, a=a: f'transform:translateY({wob(t, a):.2f}px)', .25, 4, 20) for n, a0 in (('ail', 2.2), ('el', 2)) for i, a in enumerate((a0, -a0 if n == 'ail' else a0))),
    f'{S} .bk-top .ax-rud{{transform-origin:0 84px;transform:rotate(10deg);animation:bk-rud 5s ease-in-out infinite alternate}}@keyframes bk-rud{{from{{transform:rotate(12deg)}}to{{transform:rotate(-12deg)}}}}',
    ''.join(f'{S} .bk-d{j}{{animation:bk-drop 1.5s {-j * .5}s ease-in infinite}}' for j in range(3)), '@keyframes bk-drop{0%{transform:translateY(-6px);opacity:0}20%{opacity:1}100%{transform:translateY(46px);opacity:0}}',
    ''.join(loop(f'bk-src{i}', on(*ON[i]), 0, 13, 100) for i in range(5)), ''.join(loop(f'bk-off{i}', on(ON[i][1], .985), 0, 13, 100) for i in range(4)), loop('bk-lux', lambda t: f'opacity:{1 - .94 * clamp((t - .62) / .02) * clamp((.995 - t) / .01):.2f}', 0, 13, 100),
    loop('bk-arm', lambda t: f'transform:rotate({arm(t):.1f}deg)', .5, 9, 60), loop('bk-door', lambda t: f'opacity:{clamp((.1 - t) / .06) + clamp((t - .985) / .015):.2f}', .5, 9, 60), loop('bk-spin', lambda t: f'opacity:{clamp((t - .28) / .04) * clamp((.95 - t) / .02):.2f}', .5, 9, 60), loop('bk-park', lambda t: f'opacity:{1 - clamp((t - .28) / .04) * clamp((.95 - t) / .02):.2f}', .5, 9, 60),
    f'{S} .bk-edge{{animation:bk-edge .5s linear infinite}}@keyframes bk-edge{{' + ''.join(f'{i * 10}%{{transform:scaleY({math.cos(2 * math.pi * i / 10):.3f})}}' for i in range(11)) + '}',
    loop('bk-ro', lambda t: f'opacity:{clamp((t - .34) / .05) * clamp((.94 - t) / .03):.2f}', .5, 9, 60, extra='stroke-dasharray:2 16;').replace(f'animation:bk-ro 9s linear infinite', 'animation:bk-ro 9s linear infinite,bk-run 1s linear infinite'),
    loop('bk-n2', lambda t: f'transform:rotate({AT(bad(t)):.1f}deg)', .6, 10, 60), ''.join(loop(f'bk-n{i}', lambda t, i=i: f'transform:rotate({AT(250 + 2.5 * math.sin(6 * math.pi * t + i)):.1f}deg)', 0, 10, 40) for i in (0, 1)), loop('bk-out', lambda t: f'transform:rotate({AT(250 + 2 * math.sin(6 * math.pi * t + .5)):.1f}deg)', 0, 10, 40),
    loop('bk-x', lambda t: f'opacity:{xx(t):.2f}', .6, 10, 60), loop('bk-w2', lambda t: f'opacity:{1 - xx(t):.2f}', .6, 10, 60), loop('bk-v2', lambda t: f'opacity:{1 - xx(t):.2f}', .6, 10, 60),
])

ENTRY = """{ id: 'backup', cls: 'an-backup', ms: 11000, words: ['hydraulics', 'actuator', 'redundancy', 'rat', 'apu', 'fly-by-wire'], title: t('Backup systems'), steps: [
      [t('Oil does the heavy work'), t('In flight, the air pushes against the control surfaces with the weight of several cars. No pilot could move them by hand. So a pump puts oil under high pressure. The pilot’s stick only opens a valve. The oil then pushes a piston, and the piston moves the surface.')],
      [t('Three systems, not one'), t('Many airliners have three separate systems of oil. Each has its own tank, pumps and pipes, and they never mix their oil. Every important surface is moved by at least two of them. Many of the pipes also run through different parts of the aircraft.')],
      [t('When one leaks'), t('Here the yellow system has lost its oil. Green and blue carry on, so all the surfaces still move. The pilots see a warning, follow a checklist and usually land at a suitable airport. And if the system for the wheels fails, their own weight can pull them down.')],
      [t('Electricity from many places'), t('Each engine turns a generator, and one is enough for everything important. If both stop, a small engine in the tail can take over. Batteries fill the gap at once. When power is short, only the things that matter most stay on, such as the main flight display and a radio.')],
      [t('The propeller of last resort'), t('If nearly all power is lost, a small propeller swings out of the belly or the wing. The wind of the flight turns it, like a windmill. It drives a pump or a generator, or both. That is enough to steer the aircraft while it glides or while the pilots start an engine again.')],
      [t('Ask three, trust two'), t('Backup also helps against wrong answers. Three separate sensors measure the same thing, such as the speed. Computers compare them all the time. If one says something quite different from the other two, it is left out. With only two sensors, nobody could tell which one was wrong.')]] },"""

LABELS = ("bk_stick: t('The pilot’s stick'), bk_pump: t('Pump'), bk_pist: t('The oil pushes a piston'), bk_valve: t('Valve'), bk_elev: t('Elevator'), bk_hot: t('High pressure'), bk_cold: t('Back to the tank'), "
          "bk_three: t('Three systems'), bk_who: t('Who moves what?'), bk_leak: t('Yellow is empty'), bk_left: t('What still works?'), bk_out: t('Leak'), "
          "bk_rud: t('Rudder'), bk_el: t('Elevators'), bk_ail: t('Ailerons'), bk_brk: t('Brakes'), bk_gear: t('Wheels up, down'), "
          "bk_s0: t('Left engine'), bk_s1: t('Right engine'), bk_s2: t('Engine in the tail'), bk_s3: t('Batteries'), bk_s4: t('Small propeller'), bk_scr: t('The pilots’ screens'), "
          "bk_fall: t('It swings out by itself'), bk_hid: t('Normally it is hidden inside'), bk_oil: t('Oil pressure'), bk_ele: t('Electricity'), bk_wind: t('The wind turns it'), "
          "bk_sens: t('Three speed sensors'), bk_bad: t('This one is wrong'), bk_vote: t('The computer votes'), bk_two: t('Two agree: they win'), bk_shown: t('Right speed')")

TERMS = [
    ('hydraulics', 'Systems', 'Hydraulics', 'Moving things with oil under high pressure. Pumps press the oil through pipes to pistons that move the control surfaces, the landing gear and the brakes.', None, ['hydraulics', 'hydraulic system', 'hydraulic systems']),
    ('actuator', 'Systems', 'Actuator', 'The part that turns pressure or electricity into movement, for example a cylinder with a piston that moves the rudder.', None, ['actuator', 'actuators']),
    ('redundancy', 'Systems', 'Redundancy', 'Having more than one of something important, so that the others carry on when one fails.', None, ['redundancy']),
]

DEEP = r"""{
      eqs: [
        ['F = p A', t('Force of a piston'), t('F equals p times A'),
          t('A small piston gives a large force when the pressure is high. Many airliners use 3,000 psi, which is about 200 times the pressure of the air around you.')],
        ['Q = A v', t('Oil needed each second'), t('Q equals A times v'),
          t('v is how fast the piston moves. A bigger piston pushes harder but needs more oil.')],
        ['P = p Q', t('Power the pump must give'), t('P equals p times Q'),
          t('It is the same as force times speed.')],
        ['P = ½ ρ V³ A η', t('Power from the small propeller'), t('P equals one half rho V cubed times A times eta'),
          t('A is the area of the circle that the blades sweep, and η is the share that is caught. At half the speed only an eighth of the power is left.')],
        ['p = p₁ p₂ p₃', t('The chance that all three fail'), t('p equals p one times p two times p three'),
          t('This holds only if nothing can hit all three at once. That is why the pipes are kept apart.')]],
      sym: [['p', t('Pressure, or the chance of a failure'), t('Pa or –')], ['A', t('Area'), 'm²'], ['F', t('Force'), 'N'], ['Q', t('Flow of oil'), 'm³/s'], ['v', t('Speed of the piston'), 'm/s'], ['P', t('Power'), 'W'], ['ρ', t('Air density'), 'kg/m³'], ['V', t('Airspeed'), 'm/s'], ['η', t('Efficiency'), '–']],
      words: t('For large aircraft the rules say that no single failure in a system may lead to a catastrophe, and that a catastrophe must be extremely unlikely. This is usually read as less than once in a billion flight hours. In 1989 an engine broke apart on an airliner, and its pieces cut the pipes of all three oil systems. The crew steered with the thrust of the two other engines, and more than half of the people on board survived. Since then, designers take even more care to protect the pipes from a single blow.'),
      exH: t('Worked example: a piston 60 mm across'),
      ex: [t('The area is A = π × 0.03² = 0.00283 m². The pressure is 3,000 psi, or 20.7 million Pa.'),
        t('F = 20.7 million × 0.00283 = 58,500 N. That is the weight of about 6 tonnes.'),
        t('Moving at 100 mm a second, it needs Q = 0.283 litres a second, or 17 litres a minute.'),
        t('The power is P = 58,500 × 0.1 = 5,850 W, or about 5.8 kW.'),
        t('Suppose each system fails once in 10,000 hours. All three in the same hour: 1 in 10,000 × 10,000 × 10,000, which is once in a million million hours.')],
      calc: { note: t('One piston, without friction. The values start at the worked example.'),
        inputs: [{ k: 'p', label: t('Pressure of the oil'), min: 500, max: 5000, step: 100, val: 3000, unit: 'psi' },
          { k: 'd', label: t('Width of the piston'), min: 20, max: 150, step: 5, val: 60, unit: 'mm' },
          { k: 'v', label: t('How far it moves in a second'), min: 10, max: 300, step: 10, val: 100, unit: 'mm' }],
        run: (x, U) => { const r = U.P.piston(x.p * 6894.757, x.d / 1000, x.v / 1000);
          return { rows: [[t('Force of the piston'), U.nf(r.f / 1000, 1) + ' kN'], [t('The same as the weight of'), U.nf(r.f / 9.81 / 1000, 1) + ' t'], [t('Oil needed'), U.nf(r.q * 60000, 1) + ' l/min'], [t('Power needed'), U.nf(r.w / 1000, 1) + ' kW']],
            say: tf('It would take {n} people, each pushing with 300 N.', { n: U.nf(r.f / 300) }) }; } },
      src: [[t('FAA: Aviation Maintenance Technician Handbook, Airframe, volume 2, chapter 12 (Hydraulic and Pneumatic Power Systems)'), 'https://www.faa.gov/sites/faa.gov/files/2022-06/amt_airframe_hb_vol_2.pdf', t('three systems, 3,000 psi, small propeller')],
        [t('US rules for large aircraft, section 25.1309'), 'https://www.ecfr.gov/current/title-14/section-25.1309', t('no single failure')],
        [t('FAA: System Design and Analysis (AC 25.1309-1B)'), 'https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_25.1309-1B.pdf', t('once in a billion flight hours')],
        [t('NTSB: loss of all three oil systems, 1989 (AAR-90/06)'), 'https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR-90-06.pdf', t('why the pipes must be protected')],
        [t('SKYbrary: Ram Air Turbine (RAT)'), 'https://skybrary.aero/articles/ram-air-turbine-rat', t('the small propeller')]] }"""

QUIZ = r"""[
  [t('What pushes the big control surfaces of an airliner?'), t('Oil under high pressure.'),
   [t('The pilot’s muscles.'), t('Warm air from the cabin.'), t('Long rubber bands.')],
   t('The stick only opens a valve. The oil does the heavy work.'), 1],
  [t('Why do the three oil systems never share their oil?'), t('So that a leak in one cannot empty the others.'),
   [t('Because the oils have different colours.'), t('To make the aircraft heavier.'), t('Because one pump is too noisy.')],
   t('Each has its own tank, pumps and pipes.'), 2],
  [t('One of three oil systems has a leak. What happens?'), t('The other two still move all the control surfaces.'),
   [t('The aircraft can only fly straight on.'), t('The engines stop.'), t('The cabin lights go out.')],
   t('Every important surface is connected to at least two systems.'), 3],
  [t('What turns the small propeller that swings out in an emergency?'), t('The wind of the flight.'),
   [t('A battery.'), t('The pilots, with a handle.'), t('The main engines.')],
   t('It works like a windmill and drives a pump or a generator.'), 5],
  [t('Why are three speed sensors better than two?'), t('If one is wrong, the other two show which one it is.'),
   [t('Three measure faster than two.'), t('The third is for the passengers.'), t('The aircraft flies faster with three.')],
   t('Two that disagree give no answer. With three, the majority wins.'), 6]]"""

if __name__ == '__main__':
    install('backup', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
