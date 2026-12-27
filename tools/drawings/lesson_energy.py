"""How it works: new energy for flight (an-energy). Jet fuel burns away on the way (step 1), a balance with the same energy
in fuel and in batteries (2), the space hydrogen needs (3), burning it or using a fuel cell (4), a solar aircraft through a
day and a night (5) and which energy suits which distance (6).

    python3 tools/drawings/lesson_energy.py

The numbers behind the drawings: 43 MJ/kg for jet fuel, 120 MJ/kg and 71 kg/m³ for liquid hydrogen, 250 Wh/kg for a battery.
"""
import math

import lesson_axes as ax
from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lessonkit import (N, FIN, NAC, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, GREY, sky, cloud, labels, step_css, show_css, arrow, side_plane, wrap_svg, install)

S = '.an.an-energy'
CARD, STEEL, DARK, H2, FUEL = '#FFFDF8', '#B9C6CE', '#2A3F4E', '#8CCBE6', '#E2B13C'
SHIRT = ['#4F7C98', '#B7713F', '#5E8A6B', '#8A6A92', '#C09A3E', '#6C7E8C']
FACE = ['#E8B993', '#8C5B3C', '#F0CBA8', '#C48B62', '#6F4630', '#DDA77F']
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
pipe = lambda d, c, w=8: P(d, st=N, w=w + 4, extra=ROUND) + P(d, st=c, w=w, extra=ROUND)
flow = lambda d, c='#FFFFFF', cls='', w=3.4: f'<path class="en-flow {cls}" d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round"></path>'


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    rad = lambda i, *st: f'<radialGradient id="{i}">' + ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"></stop>' for o, c, a in st) + '</radialGradient>'
    return (ax.defs() + '<defs>' + lin('enst', 1, (0, '#7D909D'), (.3, '#F4F7F8'), (.6, '#C2CDD4'), (1, '#64798A')) + lin('enh2', 1, (0, '#D8F0FA'), (.35, '#A9DBEF'), (1, '#4E9CC0')) + lin('enfu', 1, (0, '#F6DA8E'), (1, '#CF9422'))
            + lin('enbat', 1, (0, '#6FC08E'), (1, '#2F7A50')) + lin('enday', 1, (0, '#6FAED6'), (.7, '#CFE4EE'), (1, '#F4E6CF')) + lin('ennig', 1, (0, '#0B1B33'), (.75, '#243A5C'), (1, '#4A5676')) + lin('encell', 1, (0, '#2F5F96'), (1, '#16335C'))
            + lin('enland', 1, (0, '#A9BA9B'), (1, '#8FA386')) + rad('ensun', (0, '#FFF6D0', 1), (.32, '#FFE48A', 1), (.4, '#FFD867', .5), (1, '#FFD867', 0)) + rad('enfl', (0, '#FFFFFF', 1), (.45, '#BFE6FF', .9), (1, '#5AA9E0', 0)) + '</defs>')


# ---------------------------------------------------------------- step 1: the fuel burns away
def one():
    o = [f'<g class="en-cl{i}">{cloud(x, y, s)}</g>' for i, (x, y, s) in enumerate(((880, 70, 1.4), (120, 96, 1.1), (560, 396, 1.5)))]
    o.append(''.join(f'<circle class="en-co en-co{i}" cx="398" cy="278" r="{7 + i % 3 * 2}" fill="#7C8A92"></circle>' for i in range(8)))
    tank = P('M506,270 L398,256 L384,266 L470,280 Z', FUEL, w=1.6)
    o.append(f'<g transform="translate(400,204) scale(1.15)">{ax.side()}<g transform="translate(-450,-240)">{tank}</g></g>')
    o += [Q(630, 296, 354, 132, CARD, 14, 2.6)]
    for y, c, k in ((334, 'url(#enfu)', 'en-fu'), (392, BLUE, 'en-wt')):
        o += [Q(652, y, 310, 18, '#E4E9EA', 5, 0), f'<g class="{k}" style="transform-origin:652px 0">{Q(652, y, 310, 18, c, 5, 0)}</g>', Q(652, y, 310, 18, 'none', 5, 2)]
    return ''.join(o)


# ---------------------------------------------------------------- step 2: the same energy on a balance
PX, PY_, ARM, TILT = 372, 118, 236, 13


def battery(x, y, w, h, cls='', fill='url(#enbat)'):
    """A battery standing up, with its level in a group that can shrink."""
    return (Q(x + w * .3, y - 11, w * .4, 14, STEEL, 3, 2.2) + Q(x, y, w, h, '#DDE5E8', 9, 2.8)
            + f'<g class="{cls}" style="transform-origin:0 {y + h - 6}px">{Q(x + 6, y + 6, w - 12, h - 12, fill, 5, 0)}</g>' + Q(x, y, w, h, 'none', 9, 2.8))


def two():
    o = [Q(16, 40, 718, 384, CARD, 16, 2.6), Q(752, 40, 232, 384, CARD, 16, 2.6)]
    o += [P(f'M{PX - 9},{PY_} L{PX - 14},392 H{PX + 14} L{PX + 9},{PY_} Z', 'url(#axmetal)', w=2.4), P(f'M{PX - 84},406 Q{PX - 80},390 {PX - 40},390 H{PX + 40} Q{PX + 80},390 {PX + 84},406 Z', 'url(#enst)', w=2.4)]
    pan = lambda s: P(f'M0,0 L-104,122 M0,0 L104,122', w=1.8) + P('M-112,122 H112 Q96,142 0,142 Q-96,142 -112,122 Z', 'url(#enst)', w=2.4) + s
    can = P('M-34,122 V62 Q-34,54 -26,54 H8 L26,68 Q34,74 34,82 V122 Z', 'url(#enfu)', w=2.6) + P('M-24,54 V42 H0 V54', w=5, extra=ROUND) + P('M12,56 L22,44 L34,54 L26,66 Z', DARK, w=2) + P('M-20,74 L20,112 M20,74 L-20,112', st='#A9761A', w=3)
    pile = ''.join(f'<g class="en-row{r}">' + ''.join(Q(-86 + 22 * c, 108 - 14 * r, 18, 13, 'url(#enbat)', 3, 1.3) + Q(-86 + 22 * c + 18, 112 - 14 * r, 2.4, 5, N, 0, 0) for c in range(8)) + '</g>' for r in range(6))
    o.append(f'<g class="en-beam" style="transform-origin:{PX}px {PY_}px">{P(f"M{PX - ARM - 8},{PY_ - 5} L{PX},{PY_ - 13} L{PX + ARM + 8},{PY_ - 5} V{PY_ + 5} L{PX},{PY_ + 13} L{PX - ARM - 8},{PY_ + 5} Z", "url(#enst)", w=2.4)}</g>')
    o += [f'<g class="en-pl"><g transform="translate({PX - ARM},{PY_})">{pan(can)}</g></g>', f'<g class="en-pr"><g transform="translate({PX + ARM},{PY_})">{pan(pile)}</g></g>', C(PX, PY_, 11, YELLOW, 2.6)]
    # a battery that runs down on a scale whose needle doesn't move
    o += [battery(824, 124, 88, 118, 'en-lev'), P('M790,252 H946 V264 H790 Z', 'url(#enst)', w=2.4), P('M806,264 H930 L944,372 H792 Z', 'url(#enst)', w=2.6), C(868, 318, 38, '#FFFFFF', 2.6)]
    o += [''.join(P(f'M{868 + 32 * math.sin(a):.1f},{318 - 32 * math.cos(a):.1f} L{868 + 25 * math.sin(a):.1f},{318 - 25 * math.cos(a):.1f}', w=2) for a in [math.radians(d) for d in range(-120, 121, 30)]), P('M864,322 L886,296 L872,324 Z', RED, w=0), C(868, 318, 5, DARK, 0)]
    return ''.join(o)


# ---------------------------------------------------------------- step 3: light, but it needs space
def cube(x, y, a, fill, side, top):
    d = a * .34
    return P(f'M{x},{y} h{a} v{a} h-{a} Z', fill, w=2.4) + P(f'M{x},{y} l{d:.1f},{-d:.1f} h{a} l{-d:.1f},{d:.1f} Z', top, w=2.4) + P(f'M{x + a},{y} l{d:.1f},{-d:.1f} v{a} l{-d:.1f},{d:.1f} Z', side, w=2.4)


def three():
    o = [cloud(700, 84, 1.3), cloud(880, 402, 1.2), Q(16, 40, 292, 384, CARD, 16, 2.6)]
    a = 54
    b = a * (43 * .8 / (120 * .071)) ** (1 / 3)              # four times the volume
    o += [cube(110, 120, a, 'url(#enfu)', '#B98222', '#F9E4AC'), cube(96, 262, round(b, 1), 'url(#enh2)', '#4E9CC0', '#E6F6FC')]
    seats = ''.join(P(f'M{x - 6},228 l3,16 h11', st=DARK, w=3) + P(f'M{x - 2},230 h6 l1,9 h7 v4 h-13 Z', SHIRT[i % 6], w=0) + C(x + 1, 224, 4.6, FACE[i * 5 % 6], .8) for i, x in enumerate(range(540, 676, 19)))
    tanks = ''.join(Q(x, 200, 96, 70, '#EEF2F3', 33, 2.6) + Q(x + 7, 207, 82, 56, '#E6F6FC', 27, 1.6, '#5F8FB2') + f'<clipPath id="enk{x}"><rect x="{x + 7}" y="207" width="82" height="56" rx="27"></rect></clipPath><g clip-path="url(#enk{x})"><path class="en-wave" d="M{x - 40},224 q10,-5 20,0 t20,0 t20,0 t20,0 t20,0 t20,0 t20,0 t20,0 V270 H{x - 40} Z" fill="url(#enh2)"></path></g>' for x in (330, 430))
    cut = P('M316,204 H672 Q690,206 700,216 L704,250 Q690,272 660,274 H384 Q340,270 316,254 Z', '#F6F1E4', w=2) + P('M532,196 V276', w=3) + P('M534,250 H703', w=3.2) + P('M540,212 H690', st='#CBC6B8', w=5) + seats + tanks
    o.append(f'<g transform="translate(638,268) scale(1.14)">{ax.side()}<g transform="translate(-450,-240)">{cut}</g></g>')
    o += [P('M560,196 L556,224', w=1.6, extra='class="ld"'), P('M846,196 L832,226', w=1.6, extra='class="ld"')]
    return ''.join(o)


# ---------------------------------------------------------------- step 4: burn it, or a fuel cell
def four():
    o = [Q(16, 40, 474, 384, CARD, 16, 2.6), Q(510, 40, 474, 384, CARD, 16, 2.6)]
    # a jet engine cut open, air from left to right
    y = 262
    half = lambda s: (P(f'M66,{y + s * 92} Q90,{y + s * 116} 160,{y + s * 116} H290 Q330,{y + s * 110} 352,{y + s * 84} L300,{y + s * 88} H120 Q86,{y + s * 84} 66,{y + s * 92} Z', 'url(#axwing)', w=2.4)
                      + P(f'M150,{y + s * 48} Q190,{y + s * 58} 250,{y + s * 60} H300 Q360,{y + s * 52} 400,{y + s * 34} L396,{y + s * 28} Q350,{y + s * 40} 300,{y + s * 46} H250 Q196,{y + s * 42} 152,{y + s * 40} Z', 'url(#enst)', w=2.2)
                      + ''.join(P(f'M{x},{y + s * 14} L{x + 7},{y + s * h}', st=N, w=5) + P(f'M{x},{y + s * 14} L{x + 7},{y + s * h}', st='#DCE4E8', w=2.4) for x, h in ((166, 38), (182, 38), (198, 37), (214, 36), (322, 38), (340, 36), (358, 33)))
                      + f'<ellipse class="en-fire" cx="268" cy="{y + s * 30}" rx="34" ry="12" fill="url(#enfl)"></ellipse>')
    o += [''.join(f'<path class="flow" d="M36,{y + d} H{x}" stroke="{BLUE}" stroke-width="2.8" fill="none" opacity=".7"></path>' for d, x in ((-70, 440), (70, 440), (-28, 150), (28, 150)))]
    o += [half(1), half(-1), Q(110, y - 9, 280, 18, 'url(#enst)', 6, 2), P(f'M92,{y} Q100,{y - 22} 128,{y - 24} V{y + 24} Q100,{y + 22} 92,{y} Z', 'url(#axfin)', w=2.2), P(f'M392,{y - 16} L430,{y} L392,{y + 16} Z', 'url(#enst)', w=2)]
    o.append(''.join(f'<g class="en-fan" style="transform-origin:134px {y}px;animation-delay:{-.12 * i}s">{P(f"M130,{y} L128,{y - 84} H140 L138,{y} Z", "url(#axmetal)", w=1.6)}</g>' for i in range(5)))
    o += [''.join(f'<path class="flow en-hot" d="M400,{y + d} Q430,{y + d * 1.1:.0f} 474,{y + d * 1.5:.0f}" stroke="#6FA9CC" stroke-width="4" fill="none"></path>' for d in (-24, 24)), pipe(f'M268,112 V{y - 48}', H2, 7), flow(f'M268,112 V{y - 48}')]
    # the fuel cell: hydrogen left, air right, the current goes round through the motor
    X, Y = 716, 288
    o += [Q(X - 74, Y - 74, 58, 132, '#D8F0FA', 6, 2.4), Q(X + 16, Y - 74, 58, 132, '#EAF1F4', 6, 2.4), Q(X - 16, Y - 74, 32, 132, '#F0D79A', 0, 2.4), Q(X - 26, Y - 74, 10, 132, '#5E707C', 0, 1.6), Q(X + 16, Y - 74, 10, 132, '#5E707C', 0, 1.6)]
    o += [pipe(f'M530,{Y} H{X - 76}', H2, 9), flow(f'M530,{Y} H{X - 76}'), pipe(f'M968,{Y - 40} H{X + 76}', '#EAF1F4', 9), flow(f'M968,{Y - 40} H{X + 76}', BLUE)]
    o.append(''.join(f'<circle class="en-pr1" style="animation-delay:{-.45 * i}s" cx="{X - 44}" cy="{Y - 52 + 26 * i}" r="6" fill="{ORANGE}" stroke="{N}" stroke-width="1.4"></circle>' for i in range(5)))
    w = f'M{X - 21},{Y - 74} V146 H{X - 6} M{X + 46},146 H{X + 88} V{Y - 92} H{X + 21} V{Y - 74}'
    o += [P(w, st=N, w=6), P(w, st=YELLOW, w=3), flow(w, RUST, w=4)]
    o += [Q(X - 12, 122, 62, 48, 'url(#enst)', 8, 2.6), ''.join(P(f'M{X + v},126 V166', st='#7F929F', w=2) for v in (2, 13, 24, 36)), Q(X - 40, 141, 30, 10, 'url(#enst)', 2, 2)]
    o.append(f'<ellipse cx="{X - 42}" cy="146" rx="6" ry="54" fill="{GREY}" fill-opacity=".25"></ellipse><g class="en-fan" style="transform-origin:{X - 42}px 146px;animation-duration:.5s">{P(f"M{X - 45},146 L{X - 47},94 Q{X - 42},88 {X - 37},94 L{X - 39},146 L{X - 37},198 Q{X - 42},204 {X - 47},198 Z", DARK, w=1.4)}</g>' + P(f'M{X - 40},138 Q{X - 58},140 {X - 60},146 Q{X - 58},152 {X - 40},154 Z', 'url(#axfin)', w=2))
    drop = f'M{X + 46},{Y + 62} q-9,14 0,20 q9,-6 0,-20 Z'
    o.append(pipe(f'M{X + 46},{Y + 58} v10', '#8DB9D6', 9) + ''.join(f'<g class="en-drop" style="animation-delay:{-.6 * i}s">{P(drop, "#5AA0C8", w=1.6)}</g>' for i in range(3)))
    return ''.join(o)


# ---------------------------------------------------------------- step 5: a day and a night on sunlight
def solar():
    """Seen from above at an angle: a very long, narrow wing covered in cells, four motors and a thin body, nose down."""
    cells = ''.join(Q(x, -19, 22, 34, 'url(#encell)', 1, .8, '#8FB4DC') for x in range(-372, 372, 24) if not -14 < x + 11 < 14)
    wing = P('M-398,-16 Q-390,-24 -372,-24 H372 Q390,-24 398,-16 L396,10 Q388,20 372,20 H-372 Q-388,20 -396,10 Z', '#F4F6F6', w=2) + cells
    pods = ''.join(P(f'M{x - 7},-10 V34 Q{x},46 {x + 7},34 V-10 Z', '#E9EDEE', w=1.8) + f'<ellipse cx="{x}" cy="42" rx="30" ry="3.4" fill="{DARK}" fill-opacity=".3"></ellipse><g class="en-sp" style="transform-origin:{x}px 42px">{P(f"M{x - 29},42 Q{x},37 {x + 29},42 Q{x},47 {x - 29},42 Z", DARK, w=0)}</g>' for x in (-250, -110, 110, 250))
    body = P('M-9,52 Q0,74 9,52 V-20 L4,-196 H-4 L-9,-20 Z', '#F4F6F6', w=2) + Q(-72, -204, 144, 22, '#F4F6F6', 5, 1.8) + ''.join(Q(x, -201, 15, 16, 'url(#encell)', 1, .7, '#8FB4DC') for x in (-68, -51, -34, 19, 36, 53)) + P('M-7,46 Q0,64 7,46 V28 H-7 Z', 'url(#axfin)', w=1.4)
    return body + wing + pods


def five():
    o = [Q(0, 0, 1000, 440, 'url(#enday)', 0, 0), f'<g class="en-sun"><circle cx="0" cy="0" r="86" fill="url(#ensun)"></circle></g>', f'<g class="en-dark">{Q(0, 0, 1000, 440, "url(#ennig)", 0, 0)}' + ''.join(C(x, y, r, '#FFFFFF', 0) for x, y, r in ((60, 50, 1.6), (150, 118, 1.2), (236, 40, 1.8), (330, 88, 1.2), (420, 30, 1.6), (520, 74, 1.3), (618, 36, 1.9), (700, 104, 1.3), (790, 52, 1.6), (872, 94, 1.2), (948, 38, 1.8), (90, 190, 1.2), (930, 180, 1.3))) + P('M842,66 a26,26 0 1 0 26,34 a21,21 0 1 1 -26,-34 Z', '#F5F1DC', w=0) + '</g>']
    haze = lambda y, a: f'<path d="M0,{y} q60,-26 120,-6 q50,-34 120,-4 q70,-24 130,2 q60,-30 130,-2 q70,-28 130,2 q60,-26 120,-2 q60,-28 130,4 q60,-20 120,6 V440 H0 Z" fill="#FFFFFF" fill-opacity="{a}"></path>'
    o += [f'<g class="en-hz">{haze(352, .5)}<g transform="translate(1000,0)">{haze(352, .5)}</g></g>', haze(392, .55)]
    o.append(f'<g class="en-bob"><g transform="translate(500,240) matrix(1 0 -.22 .62 0 0)">{solar()}</g></g>')
    o += [Q(24, 332, 296, 92, CARD, 14, 2.6), Q(44, 372, 232, 36, '#DDE5E8', 8, 2.6), Q(276, 382, 9, 16, STEEL, 2, 2), f'<g class="en-chg" style="transform-origin:50px 0">{Q(50, 378, 220, 24, "url(#enbat)", 4, 0)}</g>']
    return ''.join(o)


# ---------------------------------------------------------------- step 6: which energy for which journey
GY = lambda x: 326 + ((x - 500) / 500) ** 2 * 46
TRIPS = ((90, 268, 64), (90, 560, 150), (90, 914, 262))


def on_arc(t, trip):
    a, b, h = trip
    y = lambda u: GY(a + (b - a) * u) - 8 - h * 4 * u * (1 - u) * (1 - .12 * u)
    u = min(1, max(0, t))
    x0, y0, y1 = a + (b - a) * u, y(u), y(min(1, u + .01))
    return x0, y0, math.degrees(math.atan2(y1 - y0, (b - a) * .01)) if u < .99 else 0


def six():
    o = [cloud(700, 60, 1.2), cloud(200, 84, 1.1)]
    o.append(P('M0,' + f'{GY(0):.0f} ' + ' '.join(f'L{x},{GY(x):.1f}' for x in range(20, 1001, 20)) + ' V440 H0 Z', 'url(#enland)', w=2.4) + P(f'M330,{GY(330):.0f} ' + ' '.join(f'L{x},{GY(x):.1f}' for x in range(340, 500, 20)) + f' Q410,{GY(410) + 50:.0f} 330,{GY(330):.0f} Z', '#8DB9D6', w=0) + P(f'M640,{GY(640):.0f} ' + ' '.join(f'L{x},{GY(x):.1f}' for x in range(650, 860, 20)) + f' Q750,{GY(750) + 50:.0f} 640,{GY(640):.0f} Z', '#8DB9D6', w=0))
    for i, tr in enumerate(TRIPS):
        pts = [on_arc(k / 30, tr) for k in range(31)]
        o.append(P('M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y, _ in pts), st=(GREEN, BLUE, RUST)[i], w=3, extra='stroke-dasharray="3 9" stroke-linecap="round"'))
    tower = lambda x: P(f'M{x - 5},{GY(x) - 1:.0f} v-26 h10 v26 Z', '#E9EDEE', w=1.8) + P(f'M{x - 9},{GY(x) - 27:.0f} l3,-11 h12 l3,11 Z', 'url(#axfin)', w=1.8) + Q(x + 8, round(GY(x) - 14), 30, 13, '#F4F1E8', 1, 1.8)
    o += [tower(x) for x in (60, 292, 586, 938)]
    fills = ('#CDE6D5', '#D3ECF7', '#F7F5EF')
    for i, sc in enumerate((.62, .8, 1.05)):
        o.append(f'<g class="en-t{i}">{side_plane(fills[i], sc)}</g>')
    # what each one carries
    o += [battery(247, 362, 26, 30, '', 'url(#enbat)').replace('rx="9"', 'rx="4"').replace('stroke-width="2.8"', 'stroke-width="2"'), Q(530, 362, 60, 28, 'url(#enh2)', 14, 2.2), P('M896,392 V368 q0,-5 5,-5 h16 l10,9 v20 Z', 'url(#enfu)', w=2.2) + P('M903,363 v-6 h9 v6', w=2.4)]
    return ''.join(o)


def svg():
    o = [sky(), defs()] + [f'<g class="en-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, three, four, five, six))]
    L = [(652, 324, 'start', 1, .4, 'fuel'), (652, 382, 'start', 1, .8, 'mass'), (150, 330, 'middle', 1, 1.2, 'co2'),
         (372, 80, 'middle', 2, .4, 'same'), (136, 292, 'middle', 2, .8, 'kg1'), (608, 356, 'middle', 2, 1.6, 'kg48'), (868, 76, 'middle', 2, 2, 'goes'), (868, 404, 'middle', 2, 2.4, 'stays'),
         (162, 72, 'middle', 3, .4, 'same3'), (190, 160, 'start', 3, .8, 'jet'), (162, 384, 'middle', 3, 1.2, 'hyd'), (162, 408, 'middle', 3, 1.6, 'four'), (560, 188, 'middle', 3, 1.8, 'tank'), (860, 188, 'middle', 3, 2.2, 'seat'), (640, 420, 'middle', 3, 2.6, 'cold'),
         (40, 74, 'start', 4, .4, 'burn'), (534, 74, 'start', 4, .8, 'cell'), (284, 124, 'start', 4, 1, 'h2a'), (474, 408, 'end', 4, 1.4, 'vap'), (530, 262, 'start', 4, 1.2, 'h2b'), (964, 228, 'end', 4, 1.4, 'air'), (834, 134, 'start', 4, 1.8, 'cur'), (782, 380, 'start', 4, 2, 'wat'),
         (44, 360, 'start', 5, .4, 'bat'),
         (268, 416, 'middle', 6, .6, 'near'), (560, 416, 'middle', 6, 1.2, 'mid'), (984, 416, 'end', 6, 1.8, 'far')]
    o.append(labels('en', L, {k: 'sm' for k in ('co2', 'h2a', 'h2b', 'air', 'cur', 'wat', 'vap', 'jet', 'four', 'tank', 'seat', 'cold', 'near', 'mid', 'far')}))
    o.append('<g class="en-dl">' + labels('en', [(976, 412, 'end', 5, 0, 'day')]) + '</g><g class="en-nl">' + labels('en', [(976, 412, 'end', 5, 0, 'night')]) + '</g>')
    return wrap_svg(''.join(o))


clamp = lambda v, a=0., b=1.: max(a, min(b, v))
burn = lambda t: 1 - .88 * clamp(t / .86) if t < .94 else .12 + .88 * (t - .94) / .06
tip = smooth((0, 0), (.06, 0), (.42, 1), (.93, 1), (1, 0))
drain = smooth((0, 1), (.08, 1), (.8, .06), (.93, .06), (1, 1))
night = smooth((0, 0), (.44, 0), (.54, 1), (.9, 1), (1, 0))
chg = smooth((0, .22), (.06, .24), (.44, .96), (.52, .96), (1, .22))
sunx = lambda t: 40 + 920 * clamp(t / .5)
suny = lambda t: 330 - 250 * math.sin(math.pi * clamp(t / .5))
beam = lambda t: math.radians(TILT * tip(t))


def trip(i, dur, wait):
    def f(t):
        x, y, a = on_arc(t / (1 - wait), TRIPS[i])
        sc = clamp(t / .03) * clamp((1 - t) / .03)
        return f'transform:translate({x:.1f}px,{y - 5:.1f}px) rotate({a:.1f}deg);opacity:{sc:.2f}'
    return loop(f'en-t{i}', f, .45, dur, 60)


CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'en-s{k}', [k]) for k in range(1, 7)),
    f'{S} .en-flow{{stroke-dasharray:1 13;animation:en-run .9s linear infinite}}@keyframes en-run{{to{{stroke-dashoffset:-42}}}}',
    loop('en-fu', lambda t: f'transform:scaleX({burn(t):.3f})', .55, 10, 50), loop('en-wt', lambda t: f'transform:scaleX({.78 + .22 * burn(t):.3f})', .55, 10, 50),
    f'{S} .en-co{{transform-origin:398px 278px;opacity:.45;animation:en-co 3.2s linear infinite}}' + ''.join(f'{S} .en-co{i}{{transform:translate({-i * 38}px,{(i % 3 - 1) * 8}px);animation-delay:{-i * .4}s}}' for i in range(8)) + '@keyframes en-co{0%{transform:translate(0,0) scale(.5);opacity:0}12%{opacity:.75}70%{opacity:.45}100%{transform:translate(-330px,26px) scale(2.8);opacity:0}}',
    ''.join(loop(f'en-cl{i}', lambda t, a=a: f'transform:translateX({a - (a + b) * t:.0f}px)', r, d, 1) for i, (a, b, r, d) in enumerate(((140, 1080, .15, 26), (900, 330, .7, 21), (460, 760, .4, 16)))),
    loop('en-beam', lambda t: f'transform:rotate({TILT * tip(t):.2f}deg)', .7, 9, 50),
    loop('en-pl', lambda t: f'transform:translate({ARM * (1 - math.cos(beam(t))):.1f}px,{-ARM * math.sin(beam(t)):.1f}px)', .7, 9, 50), loop('en-pr', lambda t: f'transform:translate({-ARM * (1 - math.cos(beam(t))):.1f}px,{ARM * math.sin(beam(t)):.1f}px)', .7, 9, 50),
    ''.join(loop(f'en-row{r}', lambda t, r=r: f'opacity:{clamp((t - .06 - .055 * r) / .03) * clamp((.96 - t) / .03):.2f}', .7, 9, 60) for r in range(6)), loop('en-lev', lambda t: f'transform:scaleY({drain(t):.3f})', .45, 9, 50),
    f'{S} .en-wave{{animation:en-wave 3s linear infinite}}@keyframes en-wave{{to{{transform:translateX(40px)}}}}',
    f'{S} .en-fan{{animation:en-edge .6s linear infinite}}@keyframes en-edge{{' + ''.join(f'{i * 10}%{{transform:scaleY({math.cos(2 * math.pi * i / 10):.3f})}}' for i in range(11)) + '}',
    f'{S} .en-fire{{animation:en-fire .5s ease-in-out infinite alternate}}@keyframes en-fire{{from{{opacity:.8}}to{{opacity:1}}}}',
    f'{S} .en-pr1{{transform:translateX(44px);animation:en-pr1 2.2s linear infinite}}@keyframes en-pr1{{0%{{transform:translateX(0);opacity:0}}15%,85%{{opacity:1}}100%{{transform:translateX(88px);opacity:0}}}}',
    f'{S} .en-drop{{animation:en-drop 1.8s ease-in infinite}}@keyframes en-drop{{0%{{transform:translateY(-6px);opacity:0}}20%{{opacity:1}}100%{{transform:translateY(38px);opacity:0}}}}',
    f'{S} .en-sp{{animation:en-sp .4s linear infinite}}@keyframes en-sp{{0%,100%{{transform:scaleX(1)}}25%,75%{{transform:scaleX(.1)}}50%{{transform:scaleX(-1)}}}}',
    loop('en-sun', lambda t: f'transform:translate({sunx(t):.0f}px,{suny(t):.0f}px);opacity:{clamp(t / .03) * clamp((.53 - t) / .05):.2f}', .3, 14, 60), loop('en-dark', lambda t: f'opacity:{night(t):.2f}', .3, 14, 50), loop('en-chg', lambda t: f'transform:scaleX({chg(t):.3f})', .3, 14, 50),
    loop('en-dl', lambda t: f'opacity:{1 - night(t):.2f}', .3, 14, 50), loop('en-nl', lambda t: f'opacity:{night(t):.2f}', .3, 14, 50),
    f'{S} .en-bob{{animation:en-bob 7s ease-in-out infinite alternate}}@keyframes en-bob{{from{{transform:translateY(-5px)}}to{{transform:translateY(6px)}}}}{S} .en-hz{{animation:en-hz 40s linear infinite}}@keyframes en-hz{{to{{transform:translateX(-1000px)}}}}',
    trip(0, 5, .12), trip(1, 8, .1), trip(2, 13, .06),
])

ENTRY = """{ id: 'energy', cls: 'an-energy', ms: 11000, words: ['energy-density', 'fuel-cell', 'liquid-hydrogen', 'solar-cell', 'saf'], title: t('New energy for flight'), steps: [
      [t('Jet fuel is hard to beat'), t('Jet fuel packs a lot of energy into little weight and little space. It also burns away on the way, so the aircraft gets lighter and flies more easily. But burning it adds carbon dioxide to the air, and that warms the planet. That is why people are looking for something else.')],
      [t('Batteries: clean but heavy'), t('A battery holds nearly 50 times less energy than the same weight of jet fuel. Electric motors waste much less of it than engines do, but the gap stays large. And an empty battery weighs just as much as a full one: the aircraft carries it all the way.')],
      [t('Hydrogen: light but bulky'), t('A kilogram of hydrogen holds almost three times the energy of a kilogram of jet fuel. But even as a liquid at −253 °C it needs about four times the space. The thick, round tanks don’t fit into thin wings, so they would take up room in the fuselage.')],
      [t('Two ways to use hydrogen'), t('A changed jet engine can burn it. Or a fuel cell joins it with oxygen from the air, and that makes electricity for motors and leaves only water. Neither makes carbon dioxide in flight. How clean it really is depends on how the hydrogen was made.')],
      [t('Flying on sunlight'), t('By day, solar cells drive the motors and charge the batteries. At night the batteries take over. But the sun gives little power for each square metre. So a solar aircraft needs huge wings, must be very light, flies slowly and can carry almost nothing.')],
      [t('The right energy for each journey'), t('Batteries suit short hops. Hydrogen may one day suit medium distances. Long flights will probably need a liquid fuel for many years to come. It doesn’t have to come from oil: it can also be made from waste, or from carbon dioxide and clean electricity.')]],
    now: { when: t('Checked in December 2026'), items: [
      [2, t('Small training aircraft with batteries. They stay up for about 50 minutes, plus a reserve.')],
      [2, t('Solar aircraft that carry very little. In 2025 one without a crew stayed in the air for 67 days.')],
      [2, t('Jet fuel made from waste or plants, mixed with normal jet fuel. It is still only a small share.')],
      [1, t('Hydrogen. In 2023 a small aircraft with people on board flew on liquid hydrogen for more than three hours.')],
      [0, t('A large airliner that flies on hydrogen.')]] } },"""

LABELS = ("en_fuel: t('Fuel in the tanks'), en_mass: t('Weight of the aircraft'), en_co2: t('Carbon dioxide'), en_same: t('The same energy'), en_kg1: t('1 kg of jet fuel'), en_kg48: t('About 48 kg of batteries'), "
          "en_goes: t('The charge goes'), en_stays: t('The weight stays'), en_same3: t('The same energy'), en_jet: t('Jet fuel'), en_hyd: t('Liquid hydrogen'), en_four: t('4 times the space'), en_tank: t('Thick, round tanks'), en_seat: t('Fewer seats'), en_cold: t('−253 °C in the tanks'), "
          "en_burn: t('Burn it'), en_cell: t('Fuel cell'), en_h2a: t('Hydrogen'), en_h2b: t('Hydrogen'), en_vap: t('Mostly water vapour'), en_air: t('Air'), en_cur: t('Electricity'), en_wat: t('Water'), "
          "en_bat: t('Batteries'), en_day: t('By day: fly and charge'), en_night: t('By night: on batteries'), en_near: t('Short: batteries'), en_mid: t('Medium: perhaps hydrogen'), en_far: t('Long: liquid fuel')")

TERMS = [
    ('energy-density', 'Size and speed', 'Energy density', 'How much energy something holds for its weight or for its size. Jet fuel holds a lot for both. Hydrogen holds a lot for its weight but little for its size.', None, ['energy density']),
    ('fuel-cell', 'Systems', 'Fuel cell', 'A device that joins hydrogen with oxygen from the air without a flame. It makes electricity, and only water is left over.', None, ['fuel cell', 'fuel cells']),
    ('liquid-hydrogen', 'Systems', 'Liquid hydrogen', 'Hydrogen cooled to −253 °C so that it becomes a liquid and takes less space. It must be kept in thick, well-insulated tanks.', None, ['liquid hydrogen']),
    ('solar-cell', 'Systems', 'Solar cell', 'A thin plate that turns sunlight into electricity.', None, ['solar cell', 'solar cells']),
    ('saf', 'Systems', 'Sustainable aviation fuel', 'Jet fuel that is not made from oil, but for example from waste or plants, or from carbon dioxide and clean electricity. Today’s aircraft can use it mixed with normal jet fuel.', None, ['sustainable aviation fuel', 'SAF']),
]

DEEP = r"""{
      eqs: [
        ['E = m e', t('Energy on board'), t('E equals m times e'),
          t('e is the energy in each kilogram: 43 MJ for jet fuel, 120 MJ for hydrogen and about 0.9 MJ for a good battery.')],
        ['V = m / ρ', t('Space it needs'), t('V equals m divided by rho'),
          t('A litre of jet fuel weighs about 0.8 kg. A litre of liquid hydrogen weighs only 0.071 kg.')],
        ['R = e η (L/D) (m_b / m) / g', t('How far a battery aircraft flies'), t('R equals e times eta times L over D times m b over m, divided by g'),
          t('Its weight never changes, so this is simpler than for fuel. Twice as good a battery means twice as far.')],
        ['P = I A η', t('Power from the sun'), t('P equals I times A times eta'),
          t('At noon under a clear sky, about 1,000 W falls on each square metre. Good solar cells turn a little over a fifth of it into electricity.')]],
      sym: [['E', t('Energy'), 'J'], ['e', t('Energy in each kilogram'), 'J/kg'], ['m', t('Mass'), 'kg'], ['m_b', t('Mass of the battery'), 'kg'], ['V', t('Volume'), 'm³'], ['ρ', t('Density'), 'kg/m³'], ['R', t('Range'), 'm'], ['η', t('Efficiency'), '–'], ['L/D', t('Lift divided by drag'), '–'], ['I', t('Sunlight on each square metre'), 'W/m²'], ['A', t('Area of the solar cells'), 'm²'], ['P', t('Power'), 'W']],
      words: t('No choice is perfect. When hydrogen burns, the hot flame still makes some nitrogen oxides, and the water vapour can form trails in the sky that also warm the air. Batteries slowly lose capacity as they age. And today most hydrogen is made from natural gas, which gives off carbon dioxide. It is clean only when it is made with clean electricity.'),
      exH: t('Worked example: 5 tonnes of jet fuel for a short flight'),
      ex: [t('Jet fuel: 5,000 kg × 43 MJ = 215,000 MJ. It fills about 6.3 m³.'),
        t('Hydrogen with the same energy: 215,000 ÷ 120 = 1,790 kg. As a liquid it fills 1,790 ÷ 71 = 25 m³, four times as much. The tank adds weight of its own.'),
        t('Suppose a jet engine turns 35% of the energy into useful work: 75,000 MJ. An electric drive manages about 85%, so it needs only 88,500 MJ.'),
        t('A battery with 250 Wh/kg holds 0.9 MJ in each kilogram. It would weigh 88,500 ÷ 0.9 = 98,000 kg, or 98 tonnes. That is more than the whole aircraft.'),
        t('Solar cells on 120 m² of wing give 1,000 × 120 × 0.23 = 28 kW at noon. In cruise the aircraft needs about 9,000 kW.')],
      calc: { note: t('An aircraft with batteries, in still air and without a reserve. A real flight must keep a reserve, so it is shorter.'),
        inputs: [{ k: 'e', label: t('Energy in each kilogram of battery'), min: 150, max: 600, step: 10, val: 250, unit: 'Wh/kg' },
          { k: 'f', label: t('Battery’s share of the weight'), min: 10, max: 50, step: 1, val: 30, unit: '%' },
          { k: 'q', label: t('Glide ratio'), min: 10, max: 30, step: 1, val: 18, unit: ': 1' },
          { k: 'n', label: t('Efficiency from battery to thrust'), min: 60, max: 90, step: 1, val: 75, unit: '%' }],
        run: (x, U) => { const r = U.P.erange(x.e, x.n / 100, x.q, x.f / 100), fuel = U.P.erange(43e6 / 3600, 0.35, x.q, x.f / 100);
          return { rows: [[t('Farthest it can fly'), U.nf(r / 1000) + ' km'], [t('Time at 300 km/h'), U.nf(r / 1000 / 300 * 60) + ' min']],
            say: tf('The same weight of jet fuel would take it at least {n} km.', { n: U.nf(Math.round(fuel / 1e5) * 100) }) }; } },
      src: [[t('NASA: Cryogenic Fuel Aviation, challenges and opportunities (2025)'), 'https://ntrs.nasa.gov/api/citations/20250010867/downloads/AIAA2026_Lvovich.pdf', t('energy and density of hydrogen and jet fuel, page 2')],
        [t('NASA: Turboelectric and hybrid electric aircraft drives (2018)'), 'https://ntrs.nasa.gov/api/citations/20180005327/downloads/20180005327.pdf', t('electric drive and batteries, page 3')],
        [t('Hydrogen in Aviation (2024)'), 'https://arxiv.org/pdf/2412.15137', t('space needed by hydrogen, page 3')]] }"""

QUIZ = r"""[
  [t('Why do long flights not use batteries?'), t('They would be far too heavy.'),
   [t('They work only on the ground.'), t('Electric motors make too much noise.'), t('They would fall out in a turn.')],
   t('A battery holds nearly 50 times less energy than the same weight of jet fuel.'), 2],
  [t('What is hard about using hydrogen as a fuel?'), t('It needs a lot of space, even as a very cold liquid.'),
   [t('It is much heavier than jet fuel.'), t('It holds almost no energy.'), t('It makes the wings freeze.')],
   t('It needs about four times the space of jet fuel with the same energy.'), 3],
  [t('What is left over in a hydrogen fuel cell?'), t('Water.'),
   [t('Carbon dioxide.'), t('Smoke.'), t('Jet fuel.')],
   t('Hydrogen joins with oxygen from the air, and that makes water and electricity.'), 4],
  [t('Why is a solar aircraft so large and so light?'), t('The sun gives little power for each square metre.'),
   [t('So that it can carry more people.'), t('So that it can fly faster than a jet.'), t('So that it gives shade.')],
   t('It needs a large area for its cells and must get by with very little power.'), 5],
  [t('Why does an aircraft with jet fuel fly more easily towards the end of a flight?'), t('It has burned fuel and become lighter.'),
   [t('The engines have warmed up.'), t('The wings have grown.'), t('The air pushes it from behind.')],
   t('A battery aircraft doesn’t have this advantage: an empty battery is as heavy as a full one.'), 1]]"""

if __name__ == '__main__':
    install('energy', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
