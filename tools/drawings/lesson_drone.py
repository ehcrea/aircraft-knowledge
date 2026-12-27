"""How it works: how a drone flies (an-drone). The parts (step 1), up, hover and down (2), tilting to move (3), turning on the
spot with the twist of the rotors (4), the computer that keeps it level (5) and flying it safely (6).

    python3 tools/drawings/lesson_drone.py

One drone of our own design with four rotors in an X. Orange rotors turn clockwise seen from above, blue ones the other way.
"""
import math

import lesson_axes as ax
from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lessonkit import (N, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, GREY, sky, cloud, labels, step_css, show_css, side_plane, wrap_svg, install)

S = '.an.an-drone'
CARD, STEEL, DARK, BODY = '#FFFDF8', '#B9C6CE', '#2A3F4E', '#F7F5EF'
CW, CCW = ORANGE, BLUE
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
flow = lambda d, c='#FFFFFF', cls='', w=3.4: f'<path class="dr-flow {cls}" d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round"></path>'


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    return (ax.defs() + '<defs>' + lin('drst', 0, (0, '#6F8290'), (.3, '#F4F7F8'), (.6, '#C2CDD4'), (1, '#64798A')) + lin('drbo', 1, (0, '#FFFFFF'), (.5, '#EEEDE7'), (1, '#9FB0BA')) + lin('drarm', 1, (0, '#5C6D79'), (.4, '#3A4D5B'), (1, '#1E2D38'))
            + lin('drbat', 0, (0, '#6FC08E'), (1, '#2F7A50')) + lin('drland', 1, (0, '#A9BA9B'), (1, '#8FA386')) + '</defs>')


def tip_arrow(cls, x, y, ln, color, up=True, w=9):
    """A thick arrow from (x, y) that can grow: the group is scaled from its foot."""
    s = -1 if up else 1
    return (f'<g class="{cls}" style="transform-origin:{x}px {y}px"><path d="M{x},{y} V{y + s * (ln - 16)}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"></path>'
            f'<path d="M{x - 13},{y + s * (ln - 18)} L{x},{y + s * ln} L{x + 13},{y + s * (ln - 18)} Z" fill="{color}"></path></g>')


# ---- the drone at an angle: a point (x, y, z) of the drone becomes (x - .3 y, .4 y - z); nose right
SK, KY = -.3, .5
pt = lambda x, y, z=0: (x + SK * y, KY * y - z)
AX = 175                                                  # a rotor stands at (±AX, ±AX)
BL = 88                                                   # length of a blade


def blade2(color, r=BL):
    b = f'M6,-5 L20,-9 Q{r * .6:.0f},-9 {r - 4},-4 Q{r},0 {r - 4},4 Q{r * .6:.0f},5 20,5 L6,5 Z'
    return P(b, DARK, w=1) + P(f'M{r - 18},-6 L{r - 4},-4 Q{r},0 {r - 4},4 L{r - 18},5 Z', color, w=0)


def rotor(x, y, color, cw, z=40):
    X, Y = pt(x, y, z)
    turn = 'dr-cw' if cw else 'dr-ccw'
    mir = '' if cw else ' transform="scale(1,-1)"'
    return (P(f'M{X - 13:.1f},{Y + 4:.1f} V{Y + 30:.1f} Q{X:.1f},{Y + 40:.1f} {X + 13:.1f},{Y + 30:.1f} V{Y + 4:.1f} Z', 'url(#drst)', w=2) + f'<ellipse cx="{X:.1f}" cy="{Y + 4:.1f}" rx="13" ry="5" fill="#DDE5E9" stroke="{N}" stroke-width="1.8"></ellipse>'
            + f'<g transform="translate({X:.1f},{Y:.1f}) matrix(1 0 {SK} {KY} 0 0)"><circle r="{BL}" fill="{color}" fill-opacity=".13" stroke="{color}" stroke-opacity=".55" stroke-width="2"></circle><g class="{turn}"><g{mir}>{blade2(color)}<g transform="rotate(180)">{blade2(color)}</g></g></g></g>'
            + f'<ellipse cx="{X:.1f}" cy="{Y - 1:.1f}" rx="7" ry="4" fill="{STEEL}" stroke="{N}" stroke-width="1.6"></ellipse>')


def arm(x, y):
    (a, b), (c, d) = pt(x * .2, y * .2, 6), pt(x, y, 8)
    return P(f'M{a:.1f},{b:.1f} L{c:.1f},{d:.1f}', st=N, w=17, extra=ROUND) + P(f'M{a:.1f},{b:.1f} L{c:.1f},{d:.1f}', st='#3A4D5B', w=12, extra=ROUND) + P(f'M{a:.1f},{b - 3:.1f} L{c:.1f},{d - 3:.1f}', st='#7D8F9B', w=3, extra=ROUND)


def leg(x, y):
    (a, b), (c, d) = pt(x, y, 0), pt(x * 1.25, y * 1.25, -56)
    return P(f'M{a:.1f},{b:.1f} L{c:.1f},{d:.1f}', st=N, w=9, extra=ROUND) + P(f'M{a:.1f},{b:.1f} L{c:.1f},{d:.1f}', st='#7D8F9B', w=5, extra=ROUND)


def oblique(open_=False):
    far = arm(AX, -AX) + arm(-AX, -AX) + rotor(AX, -AX, CCW, False) + rotor(-AX, -AX, CW, True)
    near = arm(AX, AX) + arm(-AX, AX) + rotor(AX, AX, CW, True) + rotor(-AX, AX, CCW, False)
    legs = lambda s: leg(52, 34 * s) + leg(-58, 34 * s)
    body = P('M-92,-6 Q-92,-34 -58,-38 L40,-40 Q86,-38 96,-8 Q98,14 74,26 Q40,36 -56,34 Q-90,30 -92,-6 Z', 'url(#drbo)', w=2.8) + P('M-90,4 Q0,18 97,2 Q94,18 74,26 Q40,36 -56,34 Q-86,30 -90,4 Z', '#9FB0BA', w=0, extra='opacity=".45"') + P('M58,-36 Q84,-32 93,-10 L66,-8 Q58,-22 48,-36 Z', 'url(#axfin)', w=1.8)
    if open_:
        body += P('M-72,-24 L40,-28 L48,-2 L-68,6 Z', '#33495A', w=2.2) + Q(-64, -20, 62, 22, 'url(#drbat)', 3, 1.8, extra='transform="skewY(-2)"') + Q(8, -23, 30, 20, '#1B5E46', 2, 1.6, extra='transform="skewY(-2)"') + Q(16, -18, 13, 10, '#1B2A35', 1, 0, extra='transform="skewY(-2)"') + ''.join(P(f'M{x},-26 v3 M{x},-4 v3', st=YELLOW, w=1.6) for x in (12, 19, 26, 33))
    cam = C(96, 16, 13, '#33495A', 2.2) + C(100, 16, 6.5, '#7FB4D6', 1.6) + P('M84,2 L94,6', w=5)
    return far + legs(-1) + body + cam + legs(1) + near


# ---- the drone from the side, nose right: rotors edge on at (±128, -34)
SX = 128


def edge(x, color, i):
    b = f'M-{BL - 8},-2 Q-40,-5 0,-3 Q40,-5 {BL - 8},-2 L{BL - 8},1 Q0,5 -{BL - 8},1 Z'
    return (f'<ellipse cx="{x}" cy="-36" rx="{BL - 6}" ry="5" fill="{color}" fill-opacity=".28"></ellipse><g transform="translate({x},-36)"><g class="dr-ed" style="animation-delay:{-.11 * i}s">{P(b, DARK, w=0)}</g></g>' + Q(x - 11, -34, 22, 26, 'url(#drst)', 4, 2) + Q(x - 5, -41, 10, 8, STEEL, 2, 1.6))


def side(i=0):
    return (P(f'M-{SX},-8 H{SX}', st=N, w=15, extra=ROUND) + P(f'M-{SX},-8 H{SX}', st='#3A4D5B', w=10, extra=ROUND) + P(f'M-{SX},-10 H{SX}', st='#7D8F9B', w=2.6, extra=ROUND) + ''.join(P(f'M{s * 34},14 L{s * 52},48 M{s * 40},48 H{s * 64}', st=N, w=8, extra=ROUND) + P(f'M{s * 34},14 L{s * 52},48 M{s * 40},48 H{s * 64}', st='#7D8F9B', w=4, extra=ROUND) for s in (-1, 1))
            + P('M-66,0 Q-66,-24 -38,-27 H34 Q62,-24 70,0 Q66,20 40,22 H-40 Q-64,20 -66,0 Z', 'url(#drbo)', w=2.8) + P('M42,-25 Q60,-20 67,-3 L48,-3 Q44,-14 34,-26 Z', 'url(#axfin)', w=1.6) + C(66, 18, 10, '#33495A', 2) + C(70, 18, 5, '#7FB4D6', 1.4) + edge(-SX, CCW, 0 + i) + edge(SX, CW, 1 + i))


# ---------------------------------------------------------------- step 1: the parts
def one():
    o = [cloud(560, 40, .9), f'<ellipse cx="390" cy="398" rx="220" ry="22" fill="{N}" fill-opacity=".1"></ellipse>', f'<g class="dr-bob"><g transform="translate(372,240)">{oblique(True)}</g></g>']
    # close up: one motor, two fixed blades, and how fast it turns
    o += [Q(742, 40, 242, 384, CARD, 16, 2.6)]
    big = lambda s: P(f'M{s * 14},-7 Q{s * 40},-15 {s * 96},-7 L{s * 96},2 Q{s * 40},7 {s * 14},6 Z', DARK, w=1.4) + P(f'M{s * 78},-10 L{s * 96},-7 V2 L{s * 78},4 Z', ORANGE, w=0)
    o += [Q(833, 172, 60, 62, 'url(#drst)', 6, 2.6), ''.join(P(f'M{x},184 V224', st='#B87333', w=5) for x in (846, 856, 866, 876)), Q(857, 144, 12, 30, 'url(#drst)', 2, 2), f'<ellipse cx="863" cy="144" rx="100" ry="10" fill="{ORANGE}" fill-opacity=".2"></ellipse>', f'<g transform="translate(863,144)"><g class="dr-ed" style="animation-duration:.9s">{big(1)}{big(-1)}</g></g>', C(863, 141, 9, STEEL, 2)]
    o += [P('M793,356 A70,70 0 0 1 933,356', st='#DDE5E8', w=16) + P('M793,356 A70,70 0 0 1 933,356', st=ORANGE, w=16, extra='pathLength="100" stroke-dasharray="100" class="dr-arc"'), f'<g class="dr-needle" style="transform-origin:863px 356px">{P("M858,356 L863,300 L868,356 Z", DARK, w=0)}</g>', C(863, 356, 9, DARK, 0)]
    return ''.join(o)


# ---------------------------------------------------------------- step 2: up, hover, down
def two():
    o = [f'<g class="dr-c0">{cloud(66, 110, 1.2)}</g>', cloud(880, 96, 1.1), P('M0,404 H1000 V440 H0 Z', 'url(#drland)', w=0) + P('M0,404 H1000', w=2)]
    o += [P('M212,70 V400', w=3)] + [P(f'M212,{y} h{16 if i % 2 == 0 else 9}', w=2.4) for i, y in enumerate(range(70, 401, 33))]
    o.append(f'<g class="dr-y2"><path d="M200,0 l-18,-9 v18 Z" fill="{RUST}"></path><g transform="translate(470,0)">' + side() + tip_arrow('dr-th', -SX, -50, 82, BLUE) + tip_arrow('dr-th', SX, -50, 82, BLUE) + tip_arrow('dr-wt', 0, 30, 100, RUST, up=False, w=12) + '</g></g>')
    o += [Q(688, 128, 300, 196, CARD, 14, 2.6)] + [f'<g class="dr-r{i}">{Q(696, 146 + 56 * i, 284, 48, "#FBE4D3", 10, 2.4, ORANGE)}</g>' for i in range(3)]
    o += [P(f'M{712},{y} v-22 M704,{y - 13} l8,-10 l8,10', st=GREEN, w=4, extra=ROUND) for y in (181,)] + [P('M702,226 h20', st=N, w=4, extra=ROUND), P('M712,270 v22 M704,283 l8,10 l8,-10', st=RUST, w=4, extra=ROUND)]
    return ''.join(o)


# ---------------------------------------------------------------- step 3: tilt to move
def three():
    hills = P('M0,392 Q120,352 250,384 T500,378 T750,388 T1000,392 V440 H0 Z', '#B5C8B4', w=0)
    trees = ''.join(P(f'M{x},404 v-14', w=3) + C(x, 382, 11, '#7E9E78', 1.6) for x in (80, 236, 420, 610, 790, 930))
    o = [cloud(180, 90, 1.2), cloud(800, 120, 1.1), hills, P('M0,404 H1000 V440 H0 Z', 'url(#drland)', w=0) + P('M0,404 H1000', w=2), trees]
    o.append('<g class="dr-x3"><g class="dr-tilt3">' + side(2) + tip_arrow('dr-bk', -SX, -50, 76, BLUE) + tip_arrow('dr-fr', SX, -50, 76, BLUE) + '</g>' + f'<g class="dr-pull" style="transform-origin:86px 6px"><path d="M86,6 H176" stroke="{GREEN}" stroke-width="10" stroke-linecap="round"></path><path d="M172,-8 L196,6 L172,20 Z" fill="{GREEN}"></path></g></g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 4: turning on the spot, seen from above
def ring(r, a0, a1, color, cls=''):
    """An arrow round (0, 0), degrees clockwise from the right."""
    p = lambda a, q=r: (q * math.cos(math.radians(a)), q * math.sin(math.radians(a)))
    s = 1 if a1 > a0 else -1
    (x0, y0), (x1, y1), (b, c), (d, e), (f, g) = p(a0), p(a1), p(a1, r - 11), p(a1, r + 11), p(a1 + s * math.degrees(19 / r))
    return f'<g class="{cls}"><path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 {int(abs(a1 - a0) > 180)} {int(s > 0)} {x1:.1f},{y1:.1f}" stroke="{color}" stroke-width="7" fill="none"></path><path d="M{b:.1f},{c:.1f} L{d:.1f},{e:.1f} L{f:.1f},{g:.1f} Z" fill="{color}"></path></g>'


def above():
    o = []
    A = 102
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        o.append(P(f'M{sx * 14},{sy * 14} L{sx * A},{sy * A}', st=N, w=17, extra=ROUND) + P(f'M{sx * 14},{sy * 14} L{sx * A},{sy * A}', st='#3A4D5B', w=12, extra=ROUND))
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        cw = sx == sy                                      # the pair on this diagonal turns clockwise
        col, k = (CW, 'a') if cw else (CCW, 'b')
        r = 72
        inner = blade2(col, r) + f'<g transform="rotate(180)">{blade2(col, r)}</g>'
        o.append(f'<g transform="translate({sx * A},{sy * A})"><circle r="{r}" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".5" stroke-width="2"></circle><circle class="dr-g{k}" r="{r}" fill="{col}" fill-opacity=".34"></circle><g class="{"dr-cw" if cw else "dr-ccw"}"><g{"" if cw else " transform=" + chr(34) + "scale(1,-1)" + chr(34)}>{inner}</g></g>{C(0, 0, 12, "url(#drst)", 2)}{C(0, 0, 5, STEEL, 1.4)}'
                 + ring(r + 13, *{(True, 1): (-55, 55), (True, -1): (125, 235), (False, 1): (55, -55), (False, -1): (235, 125)}[cw, sx], col) + '</g>')
    o.append(P('M0,-70 Q26,-66 30,-34 L32,40 Q28,64 0,66 Q-28,64 -32,40 L-30,-34 Q-26,-66 0,-70 Z', 'url(#axbodyh)', w=2.6) + P('M-22,-46 Q0,-74 22,-46 L18,-30 Q0,-42 -18,-30 Z', 'url(#axfin)', w=1.6) + Q(-15, -14, 30, 48, '#C2CDD4', 5, 1.8) + P('M-8,-4 h16 M-8,6 h16 M-8,16 h16', st='#7D8F9B', w=2.4))
    return ''.join(o)


def four():
    o = [P('M0,0 H1000 V440 H0 Z', '#CFDCCB', w=0), ''.join(P(d, c, w=0) for d, c in (('M0,0 H210 L160,440 H0 Z', '#C3D3BD'), ('M470,0 H720 L690,440 H420 Z', '#D8E1CC'))), f'<g transform="translate(300,222) scale(.86)"><g class="dr-yaw">{above()}</g></g>']
    o += [Q(610, 40, 374, 384, CARD, 16, 2.6)]
    for i, (c, k) in enumerate(((CW, 'a'), (CCW, 'b'))):
        y = 132 + 92 * i
        o += [Q(632, y, 330, 26, '#E4E9EA', 6, 0), f'<g class="dr-b{k}" style="transform-origin:632px 0">{Q(632, y, 330, 26, c, 6, 0)}</g>', Q(632, y, 330, 26, 'none', 6, 2.2), P(f'M797,{y - 5} V{y + 31}', w=2.4, extra='stroke-dasharray="4 4"')]
    o += [f'<g transform="translate(690,352)">{C(0, 0, 44, "#EAF1F4", 2.4)}<g class="dr-yaw">{P("M0,-32 L15,18 L0,8 L-15,18 Z", FIN, w=2)}</g></g>']
    return ''.join(o)


# ---------------------------------------------------------------- step 5: the computer keeps it level
def five():
    o = [cloud(520, 72, 1.0), f'<g transform="translate(310,176)"><g class="dr-tilt5">{side(4)}{tip_arrow("dr-l5", -SX, -50, 70, BLUE)}{tip_arrow("dr-r5", SX, -50, 70, BLUE)}</g></g>']
    o.append('<g class="dr-gust">' + ''.join(f'<path class="dr-flow" d="M20,{y} H{x} q22,0 22,-14 q0,-13 -13,-13 q-10,0 -11,9" stroke="#4E86A6" stroke-width="3.6" fill="none" stroke-linecap="round"></path>' for y, x in ((166, 62), (204, 78), (242, 66))) + '</g>')
    # sensors, computer, motors: round and round
    y = 318
    o += [Q(24, y - 6, 584, 112, CARD, 14, 2.6)]
    for a, b in ((190, 246), (386, 442)):
        o += [P(f'M{a},{y + 40} H{b}', st=N, w=7, extra=ROUND) + P(f'M{a},{y + 40} H{b}', st=YELLOW, w=3.4) + flow(f'M{a},{y + 40} H{b}', RUST)]
    o += [Q(48, y + 10, 140, 60, '#EAF1F4', 10, 2.4), Q(246, y + 10, 140, 60, '#EAF1F4', 10, 2.4), Q(444, y + 10, 140, 60, '#EAF1F4', 10, 2.4)]
    o += [C(118, y + 40, 22, '#FFFFFF', 2.2) + f'<g class="dr-lvl" style="transform-origin:118px {y + 40}px">{P(f"M98,{y + 40} H138", st=RUST, w=4)}{C(118, y + 40, 5, RUST, 0)}</g>',
          Q(294, y + 18, 44, 44, '#1B2A35', 4, 2) + ''.join(P(f'M{x},{y + 13} v5 M{x},{y + 62} v5', st=GREY, w=3) for x in (302, 311, 320, 329)) + ''.join(P(f'M289,{v} h5 M338,{v} h5', st=GREY, w=3) for v in (y + 27, y + 36, y + 45, y + 54)) + f'<circle class="dr-led" cx="316" cy="{y + 40}" r="6" fill="#5FE08F"></circle>',
          Q(502, y + 34, 24, 30, 'url(#drst)', 4, 2) + f'<ellipse cx="514" cy="{y + 30}" rx="46" ry="5" fill="{ORANGE}" fill-opacity=".28"></ellipse><g transform="translate(514,{y + 30})"><g class="dr-ed">{P("M-44,-2 Q0,-4 44,-2 V2 Q0,4 -44,2 Z", DARK, w=0)}</g></g>']
    # the tilt with and without the computer
    o += [Q(632, 40, 352, 384, CARD, 16, 2.6), P('M668,92 V392 M668,242 H964', w=2.4)]
    px = lambda t: 668 + 292 * t
    good = 'M' + ' L'.join(f'{px(t / 100):.1f},{242 - 58 * (fall5(t / 100)):.1f}' for t in range(0, 101, 2))
    bad = 'M' + ' L'.join(f'{px(t / 100):.1f},{242 - min(140, (9 * math.exp((t / 100 - .14) * 7.2) - 9) if t > 14 else 0):.1f}' for t in range(0, 57, 2))
    o += [P(bad, st=RED, w=4.4, extra=ROUND + ' stroke-dasharray="9 9" class="dr-bad"'), f'<g class="dr-good">{P(good, st=GREEN, w=5, extra=ROUND + " pathLength=" + chr(34) + "100" + chr(34) + " stroke-dasharray=" + chr(34) + "100" + chr(34) + " class=" + chr(34) + "dr-line" + chr(34))}</g>']
    return ''.join(o)


def fall5(t):
    """The tilt after a gust at t = .14, caught by the computer: a quick swing that dies away (peak about 1)."""
    if t < .14:
        return 0.
    u = (t - .14) / .86
    return 1.75 * math.exp(-7 * u) * math.sin(2 * math.pi * 1.9 * u)


# ---------------------------------------------------------------- step 6: fly it safely
def person(x, y, shirt, h=1.0, up=False):
    arms = f'M{x - 5 * h},{y - 27 * h} L{x + 10 * h},{y - 24 * h}' if up else f'M{x - 6 * h},{y - 28 * h} L{x - 9 * h},{y - 15 * h} M{x + 6 * h},{y - 28 * h} L{x + 9 * h},{y - 15 * h}'
    return P(f'M{x - 3 * h},{y - 14 * h} V{y} M{x + 3 * h},{y - 14 * h} V{y}', st=DARK, w=4 * h) + P(arms, st=shirt, w=4 * h, extra=ROUND) + Q(x - 6 * h, y - 31 * h, 12 * h, 19 * h, shirt, 4, 0) + C(x, y - 38 * h, 6 * h, '#C48B62', 0)


def six():
    o = [cloud(560, 52, 1.0), cloud(60, 60, .9), P('M0,392 Q160,360 330,384 T640,380 T1000,386 V440 H0 Z', '#B5C8B4', w=0), P('M0,396 H1000 V440 H0 Z', 'url(#drland)', w=0) + P('M0,396 H1000', w=2)]
    # the 120 m line and its scale
    o += [P('M24,124 H690', st=RUST, w=3.4, extra='stroke-dasharray="12 9"'), P('M40,124 V396 M32,124 H48 M32,396 H48', w=2.8)]
    # an airport and a crowd, each under a red dome
    dome = lambda x, r, h: P(f'M{x - r},396 Q{x - r},{396 - h} {x},{396 - h} Q{x + r},{396 - h} {x + r},396 Z', RED, w=2.6, st=RED, extra='fill-opacity=".14" stroke-dasharray="8 7"')
    o += [dome(846, 146, 262), Q(738, 396, 230, 12, DARK, 2, 0), P('M752,402 H956', st='#FFFFFF', w=2.4, extra='stroke-dasharray="14 10"'), P('M912,396 V340 H928 V396 Z', '#E9EDEE', w=2) + P('M902,340 L907,318 H933 L938,340 Z', 'url(#axfin)', w=2), Q(768, 370, 96, 26, '#F4F1E8', 2, 2), ''.join(Q(x, 377, 10, 10, FIN, 1, 0) for x in range(776, 856, 16))]
    o.append(f'<g class="dr-jet"><g transform="scale(1.1)">{side_plane()}</g></g>')
    o += [dome(560, 92, 116)] + [person(x, 396 + d, c, .8) for x, d, c in ((508, 0, '#4F7C98'), (528, 4, '#B7713F'), (546, 0, '#8A6A92'), (566, 5, '#5E8A6B'), (584, 0, '#C09A3E'), (604, 4, '#6C7E8C'), (620, 0, '#B7713F'))]
    # the pilot, the line of sight and the drone
    o += [''.join(f'<path class="dr-si{i}" d="M150,350 L{x:.0f},{y:.0f}" stroke="{GREEN}" stroke-width="3" stroke-dasharray="8 7" fill="none"></path>' for i, (x, y) in enumerate(())), '<g class="dr-sight"><path d="M0,0 H100" stroke="' + GREEN + '" stroke-width="3" stroke-dasharray="7 6" fill="none" vector-effect="non-scaling-stroke"></path></g>',
          person(144, 398, '#D9601E', 1.25, True), Q(155, 362, 16, 9, DARK, 2, 1.2), P('M166,362 l5,-12', w=2)]
    o.append(f'<g class="dr-d6"><g transform="scale(.36)">{side(6)}</g></g>')
    return ''.join(o)


D6 = lambda t: (300 + 74 * math.sin(2 * math.pi * t), 214 + 40 * math.sin(4 * math.pi * t + .6))
EYE = (146, 349)


def sight(t):
    x, y = D6(t)
    dx, dy = x - EYE[0], y - EYE[1]
    return f'transform:translate({EYE[0]}px,{EYE[1]}px) rotate({math.degrees(math.atan2(dy, dx)):.2f}deg) scaleX({(math.hypot(dx, dy) - 26) / 100:.3f})'


def svg():
    o = [sky(), defs()] + [f'<g class="dr-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, three, four, five, six))]
    lead = lambda *d: ''.join(P(x, w=1.6, extra='class="o1 ld" style="--d: .6s"') for x in d)
    o.append(lead('M128,82 L190,108', 'M92,372 L132,318', 'M344,74 L342,222', 'M446,112 L398,216'))
    L = [(110, 72, 'middle', 1, .4, 'rot'), (84, 392, 'middle', 1, .8, 'mot'), (344, 62, 'middle', 1, 1.2, 'bat'), (452, 100, 'middle', 1, 1.6, 'com'), (863, 76, 'middle', 1, 1, 'fix'), (863, 268, 'middle', 1, 2, 'spd'), (863, 400, 'middle', 1, 2.4, 'only'),
         (236, 62, 'start', 2, .4, 'hei'), (730, 176, 'start', 2, .8, 'up'), (730, 232, 'start', 2, 1.2, 'eq'), (730, 288, 'start', 2, 1.6, 'dn'), (838, 112, 'middle', 2, .6, 'all'),
         (632, 78, 'start', 4, .4, 'who'), (632, 120, 'start', 4, .8, 'pa'), (632, 212, 'start', 4, 1.2, 'pb'), (752, 346, 'start', 4, 1.8, 'nose'), (752, 370, 'start', 4, 2.2, 'high'),
         (24, 116, 'start', 5, .4, 'gust'), (118, 410, 'middle', 5, .8, 'sens'), (316, 410, 'middle', 5, 1.1, 'cpu'), (514, 410, 'middle', 5, 1.4, 'mots'), (680, 78, 'start', 5, .8, 'tilt'), (970, 78, 'end', 5, 2.4, 'wo'), (970, 292, 'end', 5, 1.8, 'wi'), (962, 412, 'end', 5, 1, 'time'),
         (60, 112, 'start', 6, .4, 'lim'), (192, 368, 'start', 6, 1, 'see'), (560, 268, 'middle', 6, 1.6, 'crowd'), (846, 122, 'middle', 6, 2.2, 'apt')]
    o.append(labels('dr', L, {k: 'sm' for k in ('only', 'nose', 'high', 'time', 'wo', 'wi', 'crowd', 'sens', 'cpu', 'mots', 'up', 'eq', 'dn', 'tilt')}))
    for i, k in enumerate(('p1', 'p2', 'p3')):             # step 3: what happens now
        o.append(f'<g class="dr-n{i}">' + labels('dr', [(500, 64, 'middle', 3, 0, k)]) + '</g>')
    return wrap_svg(''.join(o))


clamp = lambda v, a=0., b=1.: max(a, min(b, v))
on = lambda a, b, e=.03: lambda t: f'opacity:{(clamp((t - a) / e) if a > 0 else 1) * (clamp((b - t) / e) if b < 1 else 1):.2f}'
h2 = smooth((0, 0), (.1, 0), (.36, 1), (.58, 1), (.84, 0), (1, 0))            # step 2: height, 0 to 1
v2 = lambda t: (h2(min(1, t + .015)) - h2(max(0, t - .015))) / .03             # how fast it climbs, about -5.8 to 5.8
t3 = smooth((0, 0), (.1, 0), (.2, 1), (.44, 1), (.56, -1), (.72, -1), (.84, 0), (1, 0))   # step 3: tilt
x3 = smooth((0, 246), (.1, 246), (.8, 750), (.93, 750), (1, 246))
fast4 = smooth((0, 0), (.08, 0), (.16, 1), (.84, 1), (.92, 0), (1, 0))
yaw4 = smooth((0, 0), (.1, 0), (.9, -180), (1, -180))
needle = smooth((0, -40), (.2, -40), (.42, 58), (.62, 58), (.84, -66), (1, -40))
line5 = lambda t: 100 * (1 - clamp(t / .82))
d5 = lambda t: fall5(clamp(t / .82))

CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'dr-s{k}', [k]) for k in range(1, 7)),
    f'{S} .dr-flow{{stroke-dasharray:12 10;animation:dr-run 1s linear infinite}}@keyframes dr-run{{to{{stroke-dashoffset:-44}}}}',
    f'{S} .dr-cw{{transform:rotate(24deg);animation:dr-cw .7s linear infinite}}{S} .dr-ccw{{transform:rotate(-34deg);animation:dr-ccw .7s linear infinite}}@keyframes dr-cw{{from{{transform:rotate(0)}}to{{transform:rotate(360deg)}}}}@keyframes dr-ccw{{from{{transform:rotate(0)}}to{{transform:rotate(-360deg)}}}}',
    f'{S} .dr-ed{{animation:dr-ed .5s linear infinite}}@keyframes dr-ed{{' + ''.join(f'{i * 10}%{{transform:scaleX({math.cos(2 * math.pi * i / 10):.3f})}}' for i in range(11)) + '}',
    f'{S} .dr-bob{{animation:dr-bob 5s ease-in-out infinite alternate}}@keyframes dr-bob{{from{{transform:translateY(-5px)}}to{{transform:translateY(6px)}}}}',
    loop('dr-needle', lambda t: f'transform:rotate({needle(t):.1f}deg)', .5, 7, 50), loop('dr-arc', lambda t: f'stroke-dashoffset:{100 - (needle(t) + 90) / 1.8:.1f}', .5, 7, 50),
    loop('dr-y2', lambda t: f'transform:translateY({272 - 104 * h2(t):.1f}px)', .5, 11, 60), loop('dr-th', lambda t: f'transform:scaleY({.8 + .06 * v2(t):.3f})', .5, 11, 60),
    ''.join(loop(f'dr-r{i}', f, r, 11, 60) for i, (f, r) in enumerate(((on(.12, .34), .5), (lambda t: f'opacity:{1 - clamp((t - .09) / .03) * clamp((.37 - t) / .03) - clamp((t - .57) / .03) * clamp((.85 - t) / .03):.2f}', .5), (on(.6, .82), .5)))),
    loop('dr-x3', lambda t: f'transform:translate({x3(t):.1f}px,238px);opacity:{clamp((.95 - t) / .02) + clamp((t - .98) / .02):.2f}', .36, 11, 70), loop('dr-tilt3', lambda t: f'transform:rotate({17 * t3(t):.1f}deg)', .36, 11, 70),
    loop('dr-bk', lambda t: f'transform:scaleY({.84 + 1.6 * (t3(min(1, t + .01)) - t3(max(0, t - .01))):.3f})', .36, 11, 70), loop('dr-fr', lambda t: f'transform:scaleY({.84 - 1.6 * (t3(min(1, t + .01)) - t3(max(0, t - .01))):.3f})', .36, 11, 70),
    loop('dr-pull', lambda t: f'transform:translateX({-172 * clamp(-t3(t) * 40):.0f}px) scaleX({t3(t) if abs(t3(t)) > .03 else .001:.3f});opacity:{clamp(abs(t3(t)) * 5):.2f}', .36, 11, 70),
    loop('dr-n0', on(0, .18), .36, 11, 60), loop('dr-n1', on(.2, .46), .36, 11, 60), loop('dr-n2', on(.48, .94), .36, 11, 60),
    loop('dr-yaw', lambda t: f'transform:rotate({yaw4(t):.1f}deg)', .4, 11, 60), loop('dr-ga', lambda t: f'opacity:{fast4(t):.2f}', .4, 11, 50), loop('dr-gb', lambda t: f'opacity:0', .4, 11, 1),
    loop('dr-ba', lambda t: f'transform:scaleX({.5 + .24 * fast4(t):.3f})', .4, 11, 50), loop('dr-bb', lambda t: f'transform:scaleX({.5 - .24 * fast4(t):.3f})', .4, 11, 50),
    loop('dr-tilt5', lambda t: f'transform:rotate({15 * d5(t):.2f}deg)', .2, 8, 90), loop('dr-lvl', lambda t: f'transform:rotate({22 * d5(t):.2f}deg)', .2, 8, 90),
    loop('dr-l5', lambda t: f'transform:scaleY({.85 - .4 * d5(t):.3f})', .2, 8, 90), loop('dr-r5', lambda t: f'transform:scaleY({.85 + .4 * d5(t):.3f})', .2, 8, 90),
    loop('dr-gust', on(.07, .24), .2, 8, 60), loop('dr-line', lambda t: f'stroke-dashoffset:{line5(t):.1f}', 1, 8, 50), loop('dr-bad', on(.3, .97), .9, 8, 50),
    f'{S} .dr-led{{animation:an-pulse .3s linear infinite}}',
    loop('dr-d6', lambda t: 'transform:translate(%.1fpx,%.1fpx)' % D6(t), .1, 12, 60), loop('dr-sight', sight, .1, 12, 60),
    loop('dr-jet', lambda t: f'transform:translate({1080 - 330 * t:.0f}px,{150 + 200 * t:.0f}px) scaleX(-1) rotate(14deg);opacity:{clamp((1 - t) / .2):.2f}', .52, 9, 20),
])

ENTRY = """{ id: 'drone', cls: 'an-drone', ms: 11000, words: ['quadcopter', 'flight-controller', 'gyroscope', 'roll-pitch-yaw', 'return-to-home'], title: t('How a drone flies'), steps: [
      [t('Four rotors, few moving parts'), t('Each rotor has fixed blades and sits right on an electric motor. There is no rudder, there are no ailerons, and the blades don’t change their angle as on a helicopter. The drone does everything with one trick: it changes how fast each motor turns.')],
      [t('Up, down and hover'), t('When all four rotors turn faster, the drone climbs. When all four turn slower, it descends. In between there is a speed at which they push up with exactly the drone’s weight. Then it hovers and stays at the same height.')],
      [t('Tilt to move'), t('To fly forward, the back rotors turn faster for a moment and the front ones slower. The drone tilts, and now part of the thrust pulls it forward. To stop, it tilts the other way. It flies sideways in just the same way.')],
      [t('Turning on the spot'), t('Every rotor twists the drone a little the other way. Two rotors turn clockwise and two anticlockwise, so the twists cancel out. If one pair speeds up and the other slows down, the drone turns. Together they still push up just as hard, so it stays at the same height.')],
      [t('A computer that never rests'), t('A drone like this can’t balance by itself. Tiny sensors feel every tilt. The computer compares it with what the pilot wants and corrects the four motors, hundreds of times a second. The pilot only says where to go.')],
      [t('Fly it safely'), t('Keep the drone where you can see it. Stay well away from airports, and never fly over crowds. In much of Europe small drones must stay below 120 m, so that aircraft with people on board have the sky above. The rules differ from country to country, so check yours before you fly.')]],
    now: { when: t('Checked in December 2026'), items: [
      [2, t('Drones that film, check bridges and power lines, or spray fields.')],
      [2, t('Deliveries of medicine and parcels, in some places.')],
      [1, t('Everyday flights far beyond the pilot’s sight. In many countries they still need a special permit.')]] } },"""

LABELS = ("dr_rot: t('Rotor'), dr_mot: t('Motor'), dr_bat: t('Battery'), dr_com: t('Computer'), dr_fix: t('Blades at a fixed angle'), dr_spd: t('Speed of the motor'), dr_only: t('Only this changes'), "
          "dr_hei: t('Height'), dr_all: t('All four rotors'), dr_up: t('Faster: it climbs'), dr_eq: t('Just right: it hovers'), dr_dn: t('Slower: it descends'), "
          "dr_p1: t('Hovering'), dr_p2: t('It tilts forward and speeds up'), dr_p3: t('It tilts back and stops'), "
          "dr_who: t('How fast do they turn?'), dr_pa: t('Clockwise'), dr_pb: t('Anticlockwise'), dr_nose: t('The drone turns'), dr_high: t('Its height stays the same'), "
          "dr_gust: t('Gust of wind'), dr_sens: t('Sensors'), dr_cpu: t('Computer'), dr_mots: t('Motors'), dr_tilt: t('Tilt'), dr_wo: t('Without: it tips over'), dr_wi: t('With the computer'), dr_time: t('Time'), "
          "dr_lim: t('120 m: the limit in much of Europe'), dr_see: t('Keep it in sight'), dr_crowd: t('Not over crowds'), dr_apt: t('Not near airports')")

TERMS = [
    ('quadcopter', 'Airframe', 'Quadcopter', 'A drone or other aircraft with four rotors. It is steered only by changing how fast each rotor turns.', None, ['quadcopter', 'quadcopters']),
    ('flight-controller', 'Systems', 'Flight controller', 'The small computer in a drone. It reads the sensors and sets the speed of every motor, hundreds of times a second.', None, ['flight controller']),
    ('gyroscope', 'Systems', 'Gyroscope', 'A sensor that feels how fast something turns or tilts. Older ones have a spinning wheel, those in drones are tiny chips.', None, ['gyroscope', 'gyroscopes']),
    ('return-to-home', 'Systems', 'Return to home', 'What many drones do by themselves when they lose the radio signal or the battery runs low: they fly back to where they took off.', None, ['return to home']),
]

DEEP = r"""{
      eqs: [
        ['T = m g / 4', t('Thrust of each rotor in a hover'), t('T equals m times g divided by four'),
          t('The four rotors share the weight.')],
        ['v = √(4 T / (2 ρ A))', t('Speed of the air pushed down'), t('v equals the square root of four T divided by two rho A'),
          t('A is the area of all four circles together. Bigger rotors move more air, more slowly.')],
        ['P = m g v / η', t('Power for hovering'), t('P equals m times g times v divided by eta'),
          t('η takes in the losses of the rotors, the motors and the electronics.')],
        ['F = m g tan θ', t('Pull forward in a tilt'), t('F equals m times g times the tangent of theta'),
          t('This holds when the drone stays at the same height. At 20° it is a little over a third of the weight.')]],
      sym: [['T', t('Thrust of one rotor'), 'N'], ['m', t('Mass'), 'kg'], ['g', t('Gravity, 9.81'), 'm/s²'], ['ρ', t('Air density'), 'kg/m³'], ['A', t('Area of all the rotors'), 'm²'], ['v', t('Speed of the air through the rotors'), 'm/s'], ['P', t('Power'), 'W'], ['η', t('Efficiency'), '–'], ['θ', t('Angle of tilt'), '°']],
      words: t('Why do helicopters change the angle of their blades instead of their speed? A big rotor is heavy and keeps turning at almost the same speed, so changing it takes too long. The rotors of a drone are small and light, and electric motors react in a fraction of a second. That is why this simple way of steering works best for small aircraft.'),
      exH: t('Worked example: a drone of 1.4 kg with rotors 24 cm across'),
      ex: [t('It weighs 1.4 × 9.81 = 13.7 N, so each rotor pushes with 3.4 N.'),
        t('The four circles together cover A = 4 × π × 0.12² = 0.18 m².'),
        t('The air goes down through them at v = √(13.7 ÷ (2 × 1.225 × 0.18)) = 5.6 m/s.'),
        t('That takes at least 13.7 × 5.6 = 76 W. With an efficiency of 50% it is 153 W.'),
        t('A battery of 70 Wh, 85% of it used, lasts 70 × 0.85 ÷ 153 = 0.39 hours, or about 23 minutes.')],
      calc: { note: t('A drone that hovers in still air near the ground, with an efficiency of 50% and 85% of the battery used.'),
        inputs: [{ k: 'm', label: t('Weight of the drone'), min: 0.25, max: 25, step: 0.05, val: 1.4, unit: 'kg' },
          { k: 'd', label: t('Width of each rotor'), min: 8, max: 80, step: 1, val: 24, unit: 'cm' },
          { k: 'n', label: t('Number of rotors'), min: 4, max: 8, step: 2, val: 4, unit: '' },
          { k: 'w', label: t('Battery'), min: 10, max: 1000, step: 10, val: 70, unit: 'Wh' }],
        run: (x, U) => { const r = U.P.hoverp(x.m, x.d / 100, x.n, 0.5), min = x.w * 0.85 / r.p * 60;
          return { rows: [[t('Thrust of each rotor'), U.nf(r.t, 1) + ' N'], [t('Speed of the air through the rotors'), U.nf(r.v, 1) + ' m/s'], [t('Power needed'), U.nf(r.p) + ' W'], [t('Time in the air'), U.nf(min) + ' min']],
            say: min < 3 ? t('That is too much power for this battery. Try bigger rotors.') : tf('With rotors twice as wide it would need only {n} W.', { n: U.nf(r.p / 2) }) }; } },
      src: [[t('EASA: flying a small drone (open category)'), 'https://www.easa.europa.eu/en/domains/drones-air-mobility/operating-drone/open-category-low-risk-civil-drones', t('120 m, classes and where you may fly')],
        [t('State space system modelling of a quad copter (2019)'), 'https://arxiv.org/pdf/1908.07401', t('how different speeds turn the drone, page 3')]] }"""

QUIZ = r"""[
  [t('How does a drone with four rotors turn on the spot?'), t('One pair of rotors speeds up and the other slows down.'),
   [t('It moves its rudder.'), t('It stops one motor.'), t('It pushes against the ground.')],
   t('Then the twists of the two pairs no longer cancel out.'), 4],
  [t('Why do two of a drone’s four rotors turn the other way?'), t('So that their twisting effects cancel out.'),
   [t('So that they make less noise.'), t('To cool the motors.'), t('Because it looks better.')],
   t('If all four turned the same way, the drone itself would spin round.'), 4],
  [t('How does a drone start to move forward?'), t('The back rotors speed up, so it tilts forward.'),
   [t('The front rotors speed up.'), t('A small propeller pushes from behind.'), t('The blades change their angle.')],
   t('When it is tilted, part of the thrust pulls it forward.'), 3],
  [t('Why does a drone need a computer to fly?'), t('It can’t balance by itself.'),
   [t('To charge its battery.'), t('To make its motors stronger.'), t('To count its flights.')],
   t('The computer corrects the motors hundreds of times a second.'), 5],
  [t('A drone hovers. Then all four rotors turn faster. What happens?'), t('It climbs.'),
   [t('It turns.'), t('It flies backwards.'), t('It descends.')],
   t('The rotors now push up with more than its weight.'), 2]]"""

if __name__ == '__main__':
    install('drone', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
