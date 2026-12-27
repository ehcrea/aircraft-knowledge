"""How it works: air taxis (an-airtaxi). Straight up (step 1), the rotors tilt (2), along on the wing (3), what the battery
is used for (4), many motors and quiet blades (5) and the city around it (6).

    python3 tools/drawings/lesson_airtaxi.py

One air taxi of our own design: a wing above the cabin, six tilting rotors and four seats. The numbers behind the drawings:
2,200 kg, 512 kW to hover, 157 kW to cruise; of 150 kWh, 17 go to hovering, 36 to 50 km and 52 stay as a reserve.
"""
import math

import lesson_axes as ax
from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lessonkit import (N, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, GREY, sky, cloud, labels, step_css, show_css, wrap_svg, install)

S = '.an.an-airtaxi'
CARD, STEEL, DARK = '#FFFDF8', '#B9C6CE', '#2A3F4E'
SHIRT = ['#4F7C98', '#B7713F', '#5E8A6B', '#8A6A92', '#C09A3E', '#6C7E8C']
FACE = ['#E8B993', '#8C5B3C', '#F0CBA8', '#C48B62', '#6F4630', '#DDA77F']
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
flow = lambda d, c='#FFFFFF', cls='', w=3.4: f'<path class="tx-flow {cls}" d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round"></path>'
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
HOV, CRU = 1., 157 / 512


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    return (ax.defs() + '<defs>' + lin('txst', 1, (0, '#7D909D'), (.3, '#F4F7F8'), (.6, '#C2CDD4'), (1, '#64798A')) + lin('txbo', 1, (0, '#FFFFFF'), (.5, '#EEEDE7'), (1, '#9FB0BA')) + lin('txgl', 1, (0, '#BFE0EF'), (1, '#6FA6C4'))
            + lin('txland', 1, (0, '#A9BA9B'), (1, '#8FA386')) + lin('txroof', 1, (0, '#C9D0D3'), (1, '#8C9AA3')) + '</defs>')


# ---- the air taxi from the side, nose right; a rotor stands on a pod that tilts with the class `cls`
R = 42


def pod(x, y, cls, far=False):
    """A rotor and its motor pod, pointing up; the group is turned about (x, y) to point forward."""
    o = (f'<ellipse cx="{x}" cy="{y - 34}" rx="{R}" ry="4" fill="{BLUE}" fill-opacity=".25"></ellipse><g transform="translate({x},{y - 34})"><g class="tx-ed">{P(f"M-{R},-1.6 Q-20,-5 0,-3 Q20,-5 {R},-1.6 V1.4 Q0,5 -{R},1.4 Z", DARK, w=0)}</g></g>'
         + P(f'M{x - 9},{y + 16} Q{x},{y + 26} {x + 9},{y + 16} V{y - 22} Q{x},{y - 40} {x - 9},{y - 22} Z', 'url(#axwing)' if far else 'url(#aubo_)', w=2).replace('url(#aubo_)', 'url(#txbo)') + Q(x - 9, y - 20, 18, 5, ORANGE, 0, 1))
    return f'<g class="{cls}" style="transform-origin:{x}px {y}px">{o}</g>'


def seat(x, y, i):
    """Someone in a seat, facing right; (x, y) is the seat."""
    return P(f'M{x - 8},{y - 26} L{x - 5},{y} H{x + 12}', st=DARK, w=5, extra=ROUND) + P(f'M{x - 4},{y - 20} Q{x + 4},{y - 24} {x + 7},{y - 16} L{x + 8},{y - 4} H{x + 18} V{y + 10} H{x + 12} V{y + 2} H{x - 3} Z', SHIRT[i], w=0) + C(x + 3, y - 29, 7, FACE[i], 1)


def taxi(cls='tx-hv', door=False):
    """The whole air taxi; `cls` turns all its rotors (tx-hv up, tx-cr forward, tx-tl tilting)."""
    far = pod(52, -76, cls, True) + pod(-176, -72, cls, True)
    body = (P('M-70,-24 Q-130,-30 -196,-40 L-200,-28 Q-130,-6 -64,14 Z', 'url(#txbo)', w=2.4) + P('M-196,-38 L-214,-84 H-190 L-160,-32 Z', ORANGE, w=2.4)
            + P('M-84,-8 Q-80,-44 -30,-50 H34 Q92,-48 124,2 Q130,22 104,34 Q60,44 -20,42 Q-78,38 -84,-8 Z', 'url(#txbo)', w=2.8)
            + P('M-60,-12 Q-54,-36 -26,-40 H32 Q74,-38 102,2 Q98,8 84,8 H-52 Q-62,4 -60,-12 Z', 'url(#txgl)', w=2.2) + seat(-34, 4, 0) + seat(-6, 4, 2) + seat(28, 4, 1) + seat(54, 4, 3)
            + P('M14,-40 V8 M-60,-12 Q-54,-36 -26,-40 H32 Q74,-38 102,2 Q98,8 84,8 H-52 Q-62,4 -60,-12 Z', w=2.2) + P('M-82,4 Q0,24 125,10 Q124,28 104,34 Q60,44 -20,42 Q-76,38 -82,4 Z', '#9FB0BA', w=0, extra='opacity=".35"') + P('M-76,20 Q20,32 120,20', st=ORANGE, w=4)
            + ''.join(P(f'M{x},40 V54', w=4) + C(x, 60, 8, DARK, 2) + C(x, 60, 3, STEEL, 0) for x in (-44, 72)))
    wing = P('M-16,-48 L-10,-62 H26 L34,-49 Z', 'url(#txst)', w=2) + P('M-34,-62 Q-24,-76 14,-74 Q42,-72 50,-64 Q30,-56 -34,-62 Z', 'url(#axwing)', w=2.4)
    return far + body + wing + pod(30, -68, cls) + pod(-200, -80, cls)


def top(stopped=True):
    """The air taxi from above, nose up, with its six rotors; the front right one stands still."""
    o = [P('M-190,-34 Q-196,-20 -190,2 L-30,18 H30 L190,2 Q196,-20 190,-34 L30,-30 H-30 Z', '#F4F6F6', w=2.6), P('M-90,128 Q-94,140 -88,152 H88 Q94,140 90,128 Z', '#F4F6F6', w=2.4), P('M-26,-70 Q0,-124 26,-70 Q34,-10 24,44 L10,148 H-10 L-24,44 Q-34,-10 -26,-70 Z', 'url(#axbodyh)', w=2.6), P('M-20,-66 Q0,-104 20,-66 L18,-6 Q0,2 -18,-6 Z', 'url(#txgl)', w=1.8), P('M0,-86 V0', w=1.6)]
    for i, (x, y) in enumerate(((-184, -48), (-84, -46), (84, -46), (184, -48), (-88, 118), (88, 118))):
        dead = stopped and i == 2
        c = GREY if dead else BLUE
        b = P('M5,-4 L16,-7 Q34,-7 44,-3 Q46,0 44,3 Q30,4 16,4 L5,4 Z', DARK, w=0)
        o.append(f'<g transform="translate({x},{y})"><circle r="46" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-opacity=".6" stroke-width="2"></circle>' + ('' if dead else '<circle class="tx-more" r="46" fill="' + GREEN + '" fill-opacity=".34"></circle>')
                 + f'<g class="{"tx-stop" if dead else ("tx-cw" if i % 2 else "tx-ccw")}">' + ''.join(f'<g transform="rotate({a})">{b}</g>' for a in (0, 120, 240)) + f'</g>{P("M-7,-10 Q0,-18 7,-10 V22 Q0,28 -7,22 Z", "url(#axbodyh)", w=1.8)}' + (f'<g class="tx-x">{P("M-26,-26 L26,26 M26,-26 L-26,26", st=RED, w=7, extra=ROUND)}</g>' if dead else '') + '</g>')
    return ''.join(o)


def city(y, seed=0, op=1., h=1.):
    """A row of buildings, 1000 wide, that repeats when moved by 1000."""
    o, x, k = [], 0, seed
    while x < 1000:
        k = (k * 37 + 17) % 101
        w = min(52 + k % 38, 1000 - x)
        t = (46 + k * 1.1) * h
        o.append(Q(x, round(y - t), w, round(t), ('#C3CCD1', '#D3D8D6', '#B4C1C8', '#CFC8BA')[k % 4], 0, 1.8, '#7D909D') + ''.join(Q(x + 9 + 14 * c, round(y - t + 10 + 17 * r), 7, 9, '#F1E9C9' if (r * 3 + c + k) % 4 else '#8FA9B8', 0, 0) for c in range(int((w - 14) // 14)) for r in range(int((t - 14) // 17))))
        x += w
    return f'<g opacity="{op}">{"".join(o)}</g>'


def gauge(cls, mark=False):
    """The power meter on the right: a tall bar that grows from its foot."""
    o = [Q(812, 40, 172, 384, CARD, 16, 2.6), Q(866, 92, 64, 276, '#E4E9EA', 8, 0), f'<g class="{cls}" style="transform-origin:0 368px">{Q(866, 92, 64, 276, ORANGE, 8, 0)}</g>'] + [P(f'M866,{368 - 69 * k} h14', w=2) for k in range(1, 4)] + [Q(866, 92, 64, 276, 'none', 8, 2.6)]
    return ''.join(o)


arrow = lambda cls, x, y, ln, c, up=True, w=10: (lambda s: f'<g class="{cls}" style="transform-origin:{x}px {y}px"><path d="M{x},{y} V{y + s * (ln - 16)}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"></path><path d="M{x - 14},{y + s * (ln - 18)} L{x},{y + s * ln} L{x + 14},{y + s * (ln - 18)} Z" fill="{c}"></path></g>')(-1 if up else 1)


# ---------------------------------------------------------------- step 1: straight up
def one():
    o = [cloud(70, 90, 1.2), cloud(640, 70, 1.0), f'<g transform="translate(0,30)">{city(410, 5, .55, .8)}</g>', P('M130,440 V372 H700 V440 Z', 'url(#txroof)', w=2.6), P('M110,360 H720 V374 H110 Z', '#E9EDEE', w=2.6), P('M250,366 H560', st=ORANGE, w=5), Q(612, 322, 26, 38, '#E9EDEE', 4, 2.2) + Q(617, 328, 16, 11, '#5FE08F', 2, 1.2) + P('M612,346 Q596,350 598,360', w=3)]
    o.append(f'<g class="tx-up"><g transform="translate(420,0)">' + ''.join(flow(f'M{x},{-60} V{y}', BLUE, 'tx-dn', 3.6) for x, y in ((-226, 40), (-176, 44), (4, -52), (56, -52), (-120, 40))[:2]) + taxi() + arrow('tx-l1', 30, -114, 66, BLUE) + arrow('tx-l1', -200, -126, 54, BLUE) + '</g></g>')
    o.append('<clipPath id="txup"><rect x="0" y="0" width="800" height="358"></rect></clipPath><g clip-path="url(#txup)"><g class="tx-up">' + ''.join(flow(f'M{420 + x},76 V130', BLUE, 'tx-dn', 3.6) for x in (-12, 14, 40)) + '</g></g>')
    o.append(gauge('tx-g1'))
    return ''.join(o)


# ---------------------------------------------------------------- step 2: the rotors tilt, the wing takes over
def two():
    o = [f'<g class="tx-cl0">{cloud(300, 90, 1.2)}</g><g class="tx-cl1">{cloud(640, 60, 1.0)}</g>', f'<g class="tx-mv"><g>{city(440, 9, .6, .55)}</g><g transform="translate(1000,0)">{city(440, 9, .6, .55)}</g></g>']
    o.append(f'<g class="tx-bob"><g transform="translate(420,222)">{taxi("tx-tl")}{arrow("tx-wl", 8, -78, 92, GREEN, w=12)}</g></g>')
    o += [Q(120, 334, 580, 90, CARD, 14, 2.6), Q(140, 384, 540, 24, BLUE, 6, 0), f'<g class="tx-sh" style="transform-origin:680px 0">{Q(140, 384, 540, 24, GREEN, 6, 0)}</g>', Q(140, 384, 540, 24, 'none', 6, 2.4)]
    o.append(gauge('tx-g2'))
    return ''.join(o)


# ---------------------------------------------------------------- step 3: along on the wing
def three():
    o = [f'<g class="tx-cl0">{cloud(300, 90, 1.2)}</g><g class="tx-cl1">{cloud(640, 60, 1.0)}</g>', f'<g class="tx-mv"><g>{city(440, 3, 1, .82)}</g><g transform="translate(1000,0)">{city(440, 3, 1, .82)}</g></g>']
    o.append(f'<g class="tx-bob"><g transform="translate(420,206)">{taxi("tx-cr")}{arrow("tx-l3", 8, -80, 84, GREEN, w=12)}' + ''.join(flow(f'M{a},{b} H{c}', '#FFFFFF', w=3.4) for a, b, c in ((-250, -50, -330), (-250, -10, -350), (-230, 26, -320))) + '</g></g>')
    o += [gauge('tx-g3'), P('M850,92 H946', st=N, w=3, extra='stroke-dasharray="7 6"')]
    return ''.join(o)


# ---------------------------------------------------------------- step 4: where the battery goes
SEG = ((17, RUST), (36, BLUE), (52, YELLOW), (45, GREEN))
E0, K4 = 50, 6.0


def path4(t):
    """The trip above the bar: up, across, down."""
    u = clamp(t)
    if u < .16:
        return 130, 226 - 116 * smooth((0, 0), (1, 1))(u / .16)
    if u > .84:
        return 870, 110 + 116 * smooth((0, 0), (1, 1))((u - .84) / .16)
    return 130 + 740 * smooth((0, 0), (1, 1))((u - .16) / .68), 110


def four():
    o = [cloud(780, 34, 1.0), P('M0,264 H1000 V440 H0 Z', 'url(#txland)', w=0) + P('M0,264 H1000', w=2)]
    o += [Q(24, 226, 84, 38, '#F4F1E8', 2, 2), ''.join(Q(x, 238, 11, 10, FIN, 1, 0) for x in range(34, 100, 16)), P('M4,264 V180 H20 V264 Z', '#E9EDEE', w=2) + P('M-4,180 L1,158 H25 L29,180 Z', 'url(#axfin)', w=2), P('M112,258 H168', st=ORANGE, w=6)]
    o += [f'<svg x="780" y="112" width="220" height="152" viewBox="0 288 220 152">{city(440, 21, 1, 1.0)}</svg>'.replace('<svg', '<g transform="translate(780,-176)"').split(' x="')[0] + '>' + ''.join(Q(x, 440 - h, w, h, c, 0, 1.8, '#7D909D') + ''.join(Q(x + 8 + 14 * i, 450 - h + 17 * r, 7, 9, '#F1E9C9' if (r + i) % 3 else '#8FA9B8', 0, 0) for i in range((w - 8) // 14) for r in range((h - 12) // 17)) for x, w, h, c in ((4, 40, 92, '#C3CCD1'), (124, 44, 118, '#B4C1C8'), (168, 48, 76, '#CFC8BA'))) + Q(52, 416, 66, 24, '#D3D8D6', 0, 2) + P('M56,416 H114', st=ORANGE, w=6) + '</g>']
    o += [P('M130,206 V110 H870 V190', st=N, w=2.6, extra='stroke-dasharray="4 9" stroke-linejoin="round" opacity=".6"')]
    o.append(f'<g class="tx-t4"><g transform="scale(.3)"><g class="tx-h4">{taxi("tx-hv")}</g><g class="tx-c4">{taxi("tx-cr")}</g></g></g>')
    o += [Q(20, 282, 960, 142, CARD, 14, 2.6), Q(950, 340, 10, 24, STEEL, 2, 2)]
    x = E0
    for i, (e, c) in enumerate(SEG):
        o.append(Q(x, 326, e * K4, 52, '#E4E9EA', 0, 0) + f'<g class="tx-e{i}" style="transform-origin:{x + e * K4:.0f}px 0">{Q(x, 326, e * K4, 52, c, 0, 0)}</g>' + P(f'M{x},326 V378', w=2.2))
        x += e * K4
    o.append(Q(E0, 326, 900, 52, 'none', 7, 3))
    return ''.join(o)


# ---------------------------------------------------------------- step 5: many motors, quiet blades
def five():
    o = [P('M0,0 H1000 V440 H0 Z', '#CFDCCB', w=0), ''.join(P(d, c, w=0) for d, c in (('M0,0 H210 L160,440 H0 Z', '#C3D3BD'), ('M400,0 H640 L600,440 H350 Z', '#D8E1CC'))), f'<g transform="translate(272,200)"><g class="tx-sway">{top()}</g></g>', Q(560, 40, 424, 384, CARD, 16, 2.6), P('M580,232 H964', st=GREY, w=2)]
    for i, (y, r, c, n) in enumerate(((146, 44, RUST, 5), (338, 62, GREEN, 2))):
        x = 664
        o += [C(x, y, r, '#EAF1F4', 2), f'<g transform="translate({x},{y})"><g class="tx-n{i}">' + ''.join(f'<g transform="rotate({a})">{P(f"M5,-4 L{r * .35:.0f},-7 Q{r * .8:.0f},-7 {r - 3},-3 Q{r},0 {r - 3},3 Q{r * .6:.0f},5 5,4 Z", DARK, w=0)}{C(r - 4, 0, 5, c, 1.4)}</g>' for a in ((0, 180) if i == 0 else (0, 90, 180, 270))) + '</g></g>', C(x, y, 8, STEEL, 2)]
        o += [f'<path class="tx-w{i}" style="animation-delay:{-(1.6 if i == 0 else 2.6) / n * k:.2f}s" d="M{x + r + 14},{y - 34} Q{x + r + 34},{y} {x + r + 14},{y + 34}" stroke="{c}" stroke-width="{5 if i == 0 else 3}" fill="none" stroke-linecap="round"></path>' for k in range(n)]
        ex, w = 922, (4 if i == 0 else 2)
        o += [P(f'M{ex - 12},{y + 24} Q{ex - 20},{y + 6} {ex - 18},{y - 8} Q{ex - 14},{y - 32} {ex + 8},{y - 30} Q{ex + 28},{y - 26} {ex + 24},{y - 4} Q{ex + 18},{y + 10} {ex + 8},{y + 18} Q{ex},{y + 36} {ex - 12},{y + 24} Z', '#E8B993', w=2.4), P(f'M{ex - 6},{y - 4} Q{ex - 4},{y - 20} {ex + 8},{y - 18} Q{ex + 18},{y - 12} {ex + 8},{y - 2} Q{ex + 2},{y + 4} {ex + 2},{y + 12}', w=2.4)]
    return ''.join(o)


# ---------------------------------------------------------------- step 6: more than an aircraft
def person(x, y, i, h=1.):
    c = SHIRT[i % 6]
    return P(f'M{x - 3 * h},{y - 14 * h} V{y} M{x + 3 * h},{y - 14 * h} V{y}', st=DARK, w=4 * h) + P(f'M{x - 6 * h},{y - 28 * h} L{x - 9 * h},{y - 15 * h} M{x + 6 * h},{y - 28 * h} L{x + 9 * h},{y - 15 * h}', st=c, w=4 * h, extra=ROUND) + Q(x - 6 * h, y - 31 * h, 12 * h, 19 * h, c, 4, 0) + C(x, y - 38 * h, 6 * h, FACE[i % 6], 0)


A6, B6 = (300, 96), (1060, 60)
fly6 = lambda t: (-60 + 1120 * t, 108 - 34 * math.sin(math.pi * t))
bak6 = lambda t: (1060 - 1120 * t, 178 - 34 * math.sin(math.pi * (1 - t)))


def six():
    o = [cloud(120, 50, .9), cloud(760, 44, 1.0), city(424, 13, .55, 1.0)]
    for f, c in ((fly6, BLUE), (bak6, GREEN)):
        for d in (-26, 26):
            o.append(P('M' + ' L'.join(f'{f(k / 30)[0]:.0f},{f(k / 30)[1] + d:.1f}' for k in range(31)), st=c, w=2.6, extra='stroke-dasharray="10 9"'))
    o += [f'<g class="tx-a6"><g transform="scale(.23)">{taxi("tx-cr")}</g></g><g class="tx-b6"><g transform="scale(-.23,.23)">{taxi("tx-cr")}</g></g>']
    # the landing place on a roof: one taxi at the charger, people waiting
    o += [P('M190,440 V350 H830 V440 Z', 'url(#txroof)', w=2.6), ''.join(Q(x, 372, 26, 34, '#DCE7EC' if (x // 40) % 3 else '#F1E9C9', 1, 1.6) for x in range(214, 810, 40)), P('M170,338 H850 V352 H170 Z', '#E9EDEE', w=2.6), P('M300,344 H500', st=ORANGE, w=5), f'<g transform="translate(410,304) scale(.52)">{taxi("tx-hv tx-rest")}</g>']
    o += [Q(214, 284, 30, 54, '#E9EDEE', 4, 2.4) + Q(219, 291, 20, 14, '#1B2A35', 2, 1.2) + P('M231,293 l-6,6 h7 l-5,6', st='#5FE08F', w=2), P('M244,318 Q270,318 280,304 T316,302', st=N, w=5, extra=ROUND) + P('M244,318 Q270,318 280,304 T316,302', st=YELLOW, w=2.4), flow('M244,318 Q270,318 280,304 T316,302', RUST, w=2.6)]
    o += [P('M604,338 V286 H824 V338', '#F4F6F6', w=2.4) + P('M592,286 L606,272 H822 L836,286 Z', ORANGE, w=2.4)] + [person(622 + 27 * i, 338, i, .9) for i in range(8)]
    return ''.join(o)


def svg():
    o = [sky(), defs()] + [f'<g class="tx-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, three, four, five, six))]
    L = [(560, 60, 'middle', 1, .4, 'rot'), (794, 300, 'end', 1, 1, 'air'), (415, 404, 'middle', 1, 1.6, 'pad'), (898, 74, 'middle', 1, .7, 'pow'), (898, 402, 'middle', 1, 2, 'most'),
         (792, 90, 'end', 2, .4, 'tilt'), (140, 366, 'start', 2, 1, 'byr'), (680, 366, 'end', 2, 1.4, 'byw'), (898, 74, 'middle', 2, .7, 'pow2'), (898, 402, 'middle', 2, 2, 'falls'),
         (792, 90, 'end', 3, .4, 'wing'), (898, 74, 'middle', 3, .8, 'hov'), (898, 402, 'middle', 3, 1.4, 'third'),
         (500, 66, 'middle', 4, .4, 'trip'), (40, 312, 'start', 4, .8, 'sg0'), (260, 406, 'middle', 4, 1.2, 'sg1'), (524, 312, 'middle', 4, 1.6, 'sg2'), (815, 406, 'middle', 4, 2, 'sg3'),
         (272, 40, 'middle', 5, .4, 'stop'), (272, 410, 'middle', 5, 1, 'rest'), (580, 76, 'start', 5, 1.4, 'fast'), (580, 262, 'start', 5, 2, 'slow'),
         (500, 208, 'middle', 6, .4, 'way'), (229, 264, 'middle', 6, .9, 'chg'), (400, 426, 'middle', 6, 1.4, 'port'), (714, 260, 'middle', 6, 1.9, 'who')]
    o.append(labels('tx', L, {k: 'sm' for k in ('sg0', 'sg1', 'sg2', 'sg3', 'most', 'falls', 'third', 'byr', 'byw', 'air', 'chg', 'who')}))
    return wrap_svg(''.join(o))


on = lambda a, b, e=.03: lambda t: f'opacity:{(clamp((t - a) / e) if a > 0 else 1) * (clamp((b - t) / e) if b < 1 else 1):.2f}'
up1 = smooth((0, 0), (.12, 0), (.6, 1), (.88, 1), (1, 0))
pw1 = smooth((0, .12), (.06, .12), (.16, 1), (.88, 1), (.97, .12), (1, .12))
til = smooth((0, 0), (.14, 0), (.66, 1), (.92, 1), (1, 0))
used = [0, 17 / 105 * 1.0, 1, 1]
half = smooth((0, 0), (1, 1))


def seg4(i):
    def f(t):
        u = clamp(t / .9)
        if i == 0:
            v = 1 - .5 * clamp(u / .16) - .5 * clamp((u - .84) / .16)
        elif i == 1:
            v = 1 - clamp((u - .16) / .68)
        else:
            v = 1
        return f'transform:scaleX({max(.001, v if t < .97 else 1):.3f})'
    return f


def fly(f, back=False):
    return lambda t: 'transform:translate(%.1fpx,%.1fpx)' % f(t)


CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'tx-s{k}', [k]) for k in range(1, 7)),
    f'{S} .tx-flow{{stroke-dasharray:12 10;animation:tx-run .8s linear infinite}}@keyframes tx-run{{to{{stroke-dashoffset:-44}}}}',
    f'{S} .tx-ed{{animation:tx-ed .5s linear infinite}}@keyframes tx-ed{{' + ''.join(f'{i * 10}%{{transform:scaleX({math.cos(2 * math.pi * i / 10):.3f})}}' for i in range(11)) + '}',
    f'{S} .tx-rest .tx-ed{{animation:none}}{S} .tx-cr{{transform:rotate(90deg)}}',
    f'{S} .tx-cw{{animation:tx-cw .7s linear infinite}}{S} .tx-ccw{{animation:tx-cw .7s linear infinite reverse}}@keyframes tx-cw{{to{{transform:rotate(360deg)}}}}',
    f'{S} .tx-bob{{animation:tx-bob 6s ease-in-out infinite alternate}}@keyframes tx-bob{{from{{transform:translateY(-4px)}}to{{transform:translateY(5px)}}}}{S} .tx-sway{{animation:tx-sway 7s ease-in-out infinite alternate}}@keyframes tx-sway{{from{{transform:rotate(-2deg)}}to{{transform:rotate(2deg)}}}}',
    loop('tx-up', lambda t: f'transform:translateY({292 - 72 * up1(t):.1f}px)', .7, 10, 50), loop('tx-g1', lambda t: f'transform:scaleY({pw1(t):.3f})', .7, 10, 50), loop('tx-l1', lambda t: f'transform:scaleY({clamp((pw1(t) - .1) / .9, .01):.3f})', .7, 10, 50), loop('tx-dn', lambda t: f'opacity:{clamp((pw1(t) - .3) / .7):.2f}', .7, 10, 50),
    loop('tx-tl', lambda t: f'transform:rotate({90 * til(t):.1f}deg)', .4, 11, 60), loop('tx-sh', lambda t: f'transform:scaleX({max(.001, til(t)):.3f})', .4, 11, 60), loop('tx-wl', lambda t: f'transform:scaleY({max(.001, til(t)):.3f})', .4, 11, 60), loop('tx-g2', lambda t: f'transform:scaleY({HOV + (CRU - HOV) * til(t):.3f})', .4, 11, 60),
    f'{S} .tx-g3{{transform:scaleY({CRU:.3f})}}',
    f'{S} .tx-mv{{animation:tx-mv 16s linear infinite}}@keyframes tx-mv{{to{{transform:translateX(-1000px)}}}}{S} .tx-cl0{{animation:tx-cl0 24s linear infinite}}@keyframes tx-cl0{{from{{transform:translateX(700px)}}to{{transform:translateX(-500px)}}}}{S} .tx-cl1{{animation:tx-cl1 31s linear infinite}}@keyframes tx-cl1{{from{{transform:translateX(420px)}}to{{transform:translateX(-840px)}}}}',
    loop('tx-t4', lambda t: 'transform:translate(%.1fpx,%.1fpx);opacity:%.2f' % (*path4(t / .9), clamp((1 - t) / .03) * clamp(t / .03)), .45, 13, 90), loop('tx-h4', lambda t: f'opacity:{1 - clamp((t / .9 - .17) / .02) * clamp((.83 - t / .9) / .02):.2f}', .45, 13, 90), loop('tx-c4', lambda t: f'opacity:{clamp((t / .9 - .17) / .02) * clamp((.83 - t / .9) / .02):.2f}', .45, 13, 90),
    ''.join(loop(f'tx-e{i}', seg4(i), .05, 13, 90) for i in range(2)),
    loop('tx-x', on(.2, .94), .5, 9, 40), loop('tx-more', on(.24, .94), .5, 9, 40), loop('tx-stop', lambda t: f'transform:rotate({1080 * (1 - (1 - clamp(t / .24)) ** 2):.0f}deg)', .5, 9, 60),
    f'{S} .tx-n0{{animation:tx-cw .45s linear infinite}}{S} .tx-n1{{animation:tx-cw 2.4s linear infinite}}{S} .tx-w0{{opacity:.5;animation:tx-w0 1.6s linear infinite}}{S} .tx-w1{{opacity:.4;animation:tx-w1 2.6s linear infinite}}@keyframes tx-w0{{0%{{transform:translateX(0);opacity:0}}12%{{opacity:1}}100%{{transform:translateX(156px);opacity:.5}}}}@keyframes tx-w1{{0%{{transform:translateX(0);opacity:0}}12%{{opacity:.8}}100%{{transform:translateX(120px);opacity:0}}}}',
    loop('tx-a6', fly(fly6), .7, 14, 40), loop('tx-b6', fly(bak6), .45, 17, 40),
])

ENTRY = """{ id: 'airtaxi', cls: 'an-airtaxi', ms: 11000, words: ['evtol', 'transition', 'vertiport', 'disk-loading', 'distributed-propulsion', 'tiltrotor'], title: t('Air taxis'), steps: [
      [t('Up like a helicopter'), t('An air taxi needs no runway. Several electric rotors push air down and lift it straight up. This takes more power than any other part of the flight.')],
      [t('Changing over'), t('On this one the rotors tilt forward. On others, extra propellers push from behind. The aircraft speeds up, air flows over the wing, and the wing takes over the weight bit by bit.')],
      [t('Along like an aeroplane'), t('Now the wing carries the whole weight, and the rotors only pull forward. That needs far less power than hovering, here less than a third.')],
      [t('Every minute counts'), t('The battery must be enough for going up, flying and coming down. It must also keep a reserve in case the landing place is closed. That leaves short trips, such as from an airport to the city.')],
      [t('Many motors, one safe flight'), t('With several rotors, one can stop and the others carry on. The rotors can also turn more slowly than on a helicopter. Slow blade tips make less noise, and that matters above houses.')],
      [t('More than an aircraft'), t('An air taxi also needs landing places, chargers, a way through busy skies, and rules. Will it be useful to many people, or only an expensive ride for a few? Nobody knows yet.')]],
    now: { when: t('Checked in December 2026'), items: [
      [1, t('Test flights by several makers, some with a pilot on board.')],
      [1, t('Permission to carry passengers. China has approved one small type without a pilot. The authorities in Europe and the United States have not approved any yet.')],
      [0, t('Air taxis as a normal part of city traffic.')]] } },"""

LABELS = ("tx_rot: t('The rotors lift it'), tx_air: t('Air pushed down'), tx_pad: t('No runway needed'), tx_pow: t('Power'), tx_most: t('The most power'), "
          "tx_tilt: t('The rotors tilt'), tx_byr: t('Carried by the rotors'), tx_byw: t('Carried by the wing'), tx_pow2: t('Power'), tx_falls: t('It needs less'), "
          "tx_wing: t('The wing carries it'), tx_hov: t('Hovering'), tx_third: t('Under a third'), "
          "tx_trip: t('50 km from the airport to the city'), tx_sg0: t('Up and down'), tx_sg1: t('Cruise'), tx_sg2: t('Reserve'), tx_sg3: t('Left over'), "
          "tx_stop: t('One rotor stops'), tx_rest: t('The others work harder'), tx_fast: t('Fast tips: loud'), tx_slow: t('Slow tips: quieter'), "
          "tx_way: t('A way through the sky'), tx_chg: t('Charger'), tx_port: t('Landing place'), tx_who: t('For many, or for a few?')")

TERMS = [
    ('evtol', 'Airframe', 'eVTOL', 'An electric aircraft that takes off and lands straight up and down. Air taxis are of this kind.', None, ['eVTOL']),
    ('transition', 'Wings and controls', 'Transition', 'The change from hovering on the rotors to flying on the wing, and back again.', None, ['transition']),
    ('vertiport', 'Airport and safety', 'Vertiport', 'A landing place for aircraft that go straight up and down, with chargers and a place to wait.', None, ['vertiport', 'vertiports']),
    ('disk-loading', 'Size and speed', 'Disc loading', 'The weight of an aircraft divided by the area its rotors sweep. A low number means hovering takes less power.', None, ['disc loading']),
    ('distributed-propulsion', 'Engines', 'Distributed propulsion', 'Many small motors spread over the aircraft in place of one or two large ones.', None, ['distributed propulsion']),
]

DEEP = r"""{
      eqs: [
        ['P_h = W √(W / (2 ρ A)) / 0.65', t('Power for hovering'), t('P h equals W times the square root of W over two rho A, divided by 0.65'),
          t('A is the area of all the rotors together. About 65% of the power becomes lift in this example.')],
        ['P_c = W V / ((L/D) η)', t('Power in cruise'), t('P c equals W times V divided by L over D times eta'),
          t('A good wing gives many newtons of lift for each newton of drag.')],
        ['W / A', t('Disc loading'), t('W divided by A'),
          t('Large rotors hover on less power, but they are heavier and take up more space.')],
        ['E = P t', t('Energy used'), t('E equals P times t'),
          t('Every minute of hovering costs as much energy as more than three minutes in cruise.')]],
      sym: [['W', t('Weight: mass times 9.81'), 'N'], ['ρ', t('Air density'), 'kg/m³'], ['A', t('Area of all the rotors'), 'm²'], ['P_h, P_c', t('Power for hovering and in cruise'), 'W'], ['V', t('Speed'), 'm/s'], ['L/D', t('Lift divided by drag'), '–'], ['η', t('Efficiency'), '–'], ['E', t('Energy'), 'J'], ['t', t('Time'), 's']],
      words: t('Every design is a compromise. Tilting rotors do two jobs, but the tilting parts must never jam. Separate propellers for lifting and pushing are simpler, but the ones for lifting are dead weight in cruise. And some small air taxis have no wing at all: they are simple, but every minute costs as much as hovering, so they can only fly very short trips.'),
      exH: t('Worked example: 2,200 kg, six rotors 2.8 m across and a battery of 150 kWh'),
      ex: [t('The six rotors cover 6 × π × 1.4² = 37 m². Hovering takes about 512 kW.'),
        t('At 60 m/s on the wing, with a glide ratio of 11 and an efficiency of 75%, it needs 21,600 × 60 ÷ (11 × 0.75) = 157 kW. That is less than a third.'),
        t('Two minutes of hovering use 17 kWh, 50 km in cruise 36 kWh and a reserve of 20 minutes 52 kWh. Together that is 105 kWh.'),
        t('The reserve is the largest part. Without it the range would look much better, but there would be no way out if the landing place were closed.'),
        t('One large rotor 11 m across, as on a helicopter, would hover on about 320 kW.')],
      calc: { note: t('An example, not a real aircraft. It allows two minutes of hovering, 65% efficiency in the hover and 75% in cruise.'),
        inputs: [{ k: 'm', label: t('Weight with people on board'), min: 600, max: 4000, step: 50, val: 2200, unit: 'kg' },
          { k: 'a', label: t('Area of all the rotors'), min: 8, max: 100, step: 1, val: 37, unit: 'm²' },
          { k: 'q', label: t('Glide ratio'), min: 4, max: 18, step: 1, val: 11, unit: ': 1' },
          { k: 'b', label: t('Battery'), min: 30, max: 300, step: 10, val: 150, unit: 'kWh' },
          { k: 'r', label: t('Reserve'), min: 0, max: 45, step: 5, val: 20, unit: 'min' }],
        run: (x, U) => { const r = U.P.taxi(x.m, x.a, 60, x.q, x.b, 2, x.r);
          const far = Math.max(0, x.b - r.eh - r.ph * x.r / 6e4) * 3.6e6 / r.ph * 60 / 1000;
          return { rows: [[t('Power for hovering'), U.nf(r.ph / 1000) + ' kW'], [t('Power in cruise'), U.nf(r.pc / 1000) + ' kW'], [t('Kept as a reserve'), U.nf(r.er) + ' kWh'], [t('Farthest it can fly'), U.nf(r.d / 1000) + ' km']],
            say: r.left <= 0 ? t('The battery is not enough for take-off, landing and the reserve.') : far < 1 ? t('Without a wing it would have to hover all the way, and the battery would not even cover the reserve.') : tf('Without a wing it would hover all the way: only {n} km.', { n: U.nf(far) }) }; } },
      src: [[t('NASA: Concept vehicles for air taxis (2021)'), 'https://ntrs.nasa.gov/api/citations/20210026170/downloads/1521_Johnson%20%26%20Silva_122721%20.pdf', t('disc loading, power and noise of several designs')]] }"""

QUIZ = r"""[
  [t('When does an air taxi need the most power?'), t('When it hovers and climbs straight up.'),
   [t('In cruise.'), t('While it is parked.'), t('When it glides.')],
   t('The rotors must then carry the whole weight without help from the wing.'), 1],
  [t('Why does this air taxi have a wing at all?'), t('It carries the weight for far less power.'),
   [t('To store luggage.'), t('To look like an aeroplane.'), t('To land on water.')],
   t('In cruise it needs less than a third of the power for hovering.'), 3],
  [t('Why are air taxi trips short?'), t('The battery must also keep a reserve.'),
   [t('The seats are too hard.'), t('It can’t fly round corners.'), t('The rotors get tired.')],
   t('In our example the reserve is the largest part of the energy it needs.'), 4],
  [t('What is an advantage of having many rotors?'), t('If one stops, the others carry on.'),
   [t('They need no power.'), t('They make no sound at all.'), t('They replace the battery.')],
   t('One failed motor must not end the flight.'), 5],
  [t('How can an air taxi be made quieter?'), t('With slower blade tips.'),
   [t('With smaller, faster rotors.'), t('With a louder radio.'), t('By flying lower.')],
   t('Fast blade tips make most of the noise.'), 5]]"""

if __name__ == '__main__':
    install('airtaxi', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
