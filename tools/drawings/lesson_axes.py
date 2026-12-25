"""How it works: pitch, roll and yaw (an-axes). Step 1 the three axes side by side; steps 2 to 4 one movement each, with
the pilot's control, the surface it moves cut through in the air, and the aircraft answering; step 5 a turn, seen from
behind with the lift leaning over, and from above going round the circle.

Control, surface, force and aircraft are worked out from one table of moments (stick()), so they always agree. The
still picture (reduced motion) is the control held over and the aircraft answering it. Seen from behind and from above,
right is right on the screen.

    python3 tools/drawings/lesson_axes.py
"""
import math

from lessonkit import N, NAC, FIN, BLUE, RED, GREEN, RUST, ORANGE, sky, cloud, labels, step_css, force, naca, wrap_svg, install

CUT, DARK, CARD = '#C3CDD4', '#33495A', '#F7F9F9'
NS = 40                                 # samples in one round of the movement
SIDE, REAR, TOP = (400, 184), (360, 172), (330, 226)     # the centre of gravity in steps 2, 3 and 4
TURN = (770, 246, 128)                  # the circle of step 5


def P(d, fill='none', st=N, w=2.2, extra=''):
    return f'<path d="{d}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{w}"' if w else '') + f' {extra}></path>'


def Q(x, y, w, h, fill, rx=0, sw=2, st=N, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{sw}"' if sw else '') + f' {extra}></rect>'


def C(x, y, r, fill, sw=2, st=N, extra=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{sw}"' if sw else '') + f' {extra}></circle>'


# ---- the movement
def stick(t):
    """The control at moment t (0 to 1) of a round: over, back to the middle, over the other way for twice as long, and back."""
    K = [(0, 0), (.04, 0), (.09, 1), (.20, 1), (.25, 0), (.33, 0), (.38, -1), (.65, -1), (.70, 0), (.78, 0), (.83, 1), (.94, 1), (.99, 0), (1, 0)]
    for (a, u), (b, v) in zip(K, K[1:]):
        if t <= b:
            f = (t - a) / (b - a) if b > a else 0
            f = f * f * (3 - 2 * f)
            return u + (v - u) * f
    return 0


def banked(t, n=400):
    """Pitch and roll: the aircraft keeps turning while the control is over, and stays there when it is let go."""
    return sum(stick(t * (i + .5) / n) for i in range(n)) * t / n / .16


def swung(t, tau=.045, n=500):
    """Yaw: the nose follows the pedals, a little late, and comes back by itself."""
    y = 0
    for i in range(2 * n):
        s = i / n
        if s > 1 + t:
            break
        y += (stick(s % 1) - y) / (tau * n)
    return y


def anim(name, f, css):
    """Keyframes of css(value), sampled over one round."""
    out, last = [], None
    vals = [round(f(i / NS), 3) for i in range(NS + 1)]
    for i, v in enumerate(vals):
        if 0 < i < NS and vals[i - 1] == v == vals[i + 1]:
            continue
        out.append(f'{100 * i / NS:g}%{{transform:{css(v)}}}')
    return f'@keyframes {name}{{{"".join(out)}}}'


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    rad = lambda i, *st: f'<radialGradient id="{i}" cx=".42" cy=".35" r=".7">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</radialGradient>'
    return ('<defs>' + lin('axbody', 1, (0, '#E3E8EA'), (.25, '#FFFFFF'), (.6, '#EEEDE7'), (1, '#A3B2BB')) + lin('axbodyh', 0, (0, '#A9B7BF'), (.3, '#FFFFFF'), (.62, '#F1F0EB'), (1, '#A3B2BB')) + lin('axwing', 1, (0, '#E8EDEF'), (1, '#93A5B0'))
            + lin('axfin', 0, (0, '#27506B'), (1, '#152F42')) + lin('axgrip', 0, (0, '#1D2A33'), (.35, '#5C6D79'), (1, '#18232B')) + lin('axmetal', 0, (0, '#6F8290'), (.3, '#F4F7F8'), (1, '#64798A')) + rad('axtail', (0, '#FFFFFF'), (.6, '#E8E9E5'), (1, '#9FB0BA')) + '</defs>')


# ---- the aircraft, each drawn round its centre of gravity at (0, 0)
def side():
    """From the side, nose right, x -274 to 314. The elevator hinges at (-241, -14)."""
    win = ''.join(Q(x, 222, 8, 13, FIN, 4, 0) for x in range(342, 676, 16) if x not in (502, 518))
    door = ''.join(Q(x, 214, 15, 34, 'none', 3, 1.4, '#7F929F') for x in (314, 682))
    e = 470
    return ('<g transform="translate(-450,-240)">' + P('M236,206 L196,104 H236 L312,198 Z', 'url(#axfin)', w=2.6) + P('M216,108 L254,202', st='#5C7C92', w=1.8)
            + P('M202,212 C240,196 290,192 340,192 H660 C710,192 752,216 764,240 C760,262 716,278 660,280 H380 C310,278 240,240 202,224 Z', 'url(#axbody)', w=2.8) + P('M208,228 C300,262 330,262 380,262 H680 C720,262 744,256 760,246', st='#5F8FB2', w=3) + door + win
            + P('M392,262 L352,264 L324,286 L334,289 L376,274 Z', '#B9C6CE', w=1.8) + P('M522,270 L388,252 L352,257 L374,268 L472,284 Z', 'url(#axwing)', w=2.4) + P('M352,257 L334,232 L342,232 L366,254 Z', 'url(#axfin)', w=1.8)
            + P(f'M{e + 20},282 L{e + 34},266 H{e + 84} L{e + 78},284 Z', NAC, w=1.8) + P(f'M{e - 16},297 L{e + 18},290 V318 L{e - 16},311 Z', '#7F929F', w=1.8) + P(f'M{e + 88},282 H{e + 24} Q{e + 4},284 {e},290 V316 Q{e + 4},324 {e + 24},326 H{e + 88} Q{e + 100},303 {e + 88},282 Z', 'url(#axbody)', w=2.4)
            + P(f'M{e + 78},283 Q{e + 90},303 {e + 78},325 H{e + 88} Q{e + 100},303 {e + 88},282 Z', '#8FA1AD', w=1.6) + P('M706,204 L740,221 L729,232 L698,223 Z', FIN, w=1.6) + P('M722,213 L714,227', st='#E3E8EA', w=2)
            + '<g class="ax-elev">' + P('M209,221 L176,225 V228 L209,231 Z', ORANGE, w=1.8, extra='stroke-linejoin="round"') + '</g>' + P('M208,220 L266,218 L252,232 H208 Z', 'url(#axwing)', w=2) + '</g>')


def rear():
    """From behind, half span 130; right is the aircraft's right. Ailerons between 82 and 114 from the middle."""
    y = lambda x: 9 - 15 * (x - 18) / 110
    o = []
    for s in (-1, 1):
        o.append(P(f'M{s * 16},2 L{s * 126},{y(126) - 5:.1f} L{s * 131},{y(126) - 24:.1f} L{s * 133},{y(126) - 23:.1f} L{s * 129},{y(126) + 1:.1f} L{s * 16},{y(16) + 5:.1f} Z', 'url(#axwing)', w=1.6))
        o.append(P(f'M{s * 82},{y(82) - 1.5:.1f} L{s * 114},{y(114) - 2.5:.1f}', st=ORANGE, w=3.4))
        o.append(f'<g class="ax-ail{"R" if s > 0 else "L"}" style="transform-origin: {s * 98}px {y(98) - 2:.1f}px">' + P(f'M{s * 82},{y(82) - 2:.1f} L{s * 114},{y(114) - 3:.1f} L{s * 113},{y(114) - 15:.1f} L{s * 83},{y(82) - 14:.1f} Z', ORANGE, w=1.4) + '</g>')
        o.append(P(f'M{s * 47},4 V14', w=4) + C(s * 47, 22, 12.5, 'url(#axtail)', 1.6) + C(s * 47, 22, 8, DARK, 1) + C(s * 47, 22, 3.4, CUT, .8))
    o.append(C(0, 0, 22, 'url(#axtail)', 1.8) + ''.join(P(f'M{s * 8},-12 L{s * 50},-19 L{s * 51},-16 L{s * 8},-5 Z', 'url(#axwing)', w=1.5) for s in (-1, 1)) + P('M-4.5,-14 L-2,-80 H2 L4.5,-14 Z', 'url(#axfin)', w=1.6) + P('M0,-20 V-74', st='#5C7C92', w=1.2) + C(0, -5, 8, '#D5DCE0', 1.4) + C(0, -5, 3.4, DARK, 0))
    return ''.join(o)


def top():
    """From above, nose up, y -110 to 108. The rudder hinges at (0, 84)."""
    wing = lambda s: (P(f'M{s * 10},-26 L{s * 96},24 L{s * 101},33 L{s * 92},33 L{s * 40},17 L{s * 10},18 Z', 'url(#axwing)', w=1.6) + P(f'M{s * 16},12 L{s * 40},11 L{s * 88},27', st='#7F929F', w=1.1) + P(f'M{s * 66},19 L{s * 68},25 M{s * 40},11 V17', st='#7F929F', w=1.1)
                      + P(f'M{s * 32},-26 Q{s * 37},-30 {s * 42},-26 V-2 H{s * 32} Z', 'url(#axbodyh)', w=1.4) + P(f'M{s * 32},-21 H{s * 42}', st='#7F929F', w=1.4)
                      + P(f'M{s * 7},68 L{s * 40},86 L{s * 41},92 L{s * 7},87 Z', 'url(#axwing)', w=1.5) + P(f'M{s * 9},82 L{s * 39},88.5', st='#7F929F', w=1.1))
    return (wing(-1) + wing(1) + P('M0,-110 C8,-108 12,-96 12,-82 V56 C12,72 6,90 0,98 C-6,90 -12,72 -12,56 V-82 C-12,-96 -8,-108 0,-110 Z', 'url(#axbodyh)', w=1.8) + P('M-7,-97 Q0,-102 7,-97 L6,-91 Q0,-95 -6,-91 Z', FIN, w=1) + P('M0,-86 V48', st='#C9D3DA', w=1)
            + '<g class="ax-rud">' + P('M-2.6,84 H2.6 L.8,110 H-.8 Z', ORANGE, w=1.2, extra='stroke-linejoin="round"') + '</g>' + P('M-1,44 Q0,42 1,44 L3,85 H-3 Z', 'url(#axfin)', w=1.2))


def turn_arrow(cx, cy, r, a0, a1, color=RUST, w=2.8):
    """A curved double arrow round (cx, cy) from angle a0 to a1 (degrees, clockwise from the right)."""
    p = lambda a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1)

    def head(a, sgn):
        x, y = p(a)
        tx, ty = -math.sin(math.radians(a)) * sgn, math.cos(math.radians(a)) * sgn
        bx, by = x - 11 * tx, y - 11 * ty
        return P(f'M{bx - 6 * ty:.1f},{by + 6 * tx:.1f} L{x:.1f},{y:.1f} L{bx + 6 * ty:.1f},{by - 6 * tx:.1f}', st=color, w=w, extra='stroke-linecap="round" stroke-linejoin="round"')
    return P(f'M{x0:.1f},{y0:.1f} A{r},{r} 0 {1 if (a1 - a0) % 360 > 180 else 0} 1 {x1:.1f},{y1:.1f}', st=color, w=w, extra='stroke-linecap="round"') + head(a1, 1) + head(a0, -1)


def axis_dot(cx=0, cy=0, r=8):
    return C(cx, cy, r, '#FFFFFF', 2.6, RUST) + C(cx, cy, r * .33, RUST, 0)


at = lambda c, k, inner, cls, under='': f'<g transform="translate({c[0]},{c[1]})"><g class="{cls}">{under}<g transform="scale({k})">{inner}</g>{axis_dot()}</g></g>'


# ---- the controls and the close-ups
def grip(cls):
    """A sidestick on its box, seen from the side or from behind; it hinges at (868, 288)."""
    return (P('M806,316 L820,284 H916 L930,316 Z', 'url(#axwing)', w=2.4) + f'<g class="{cls}">' + P('M862,290 V252 H874 V290 Z', 'url(#axmetal)', w=1.8) + P('M852,256 C846,226 850,196 854,176 Q868,164 882,176 C886,196 890,226 884,256 Q868,264 852,256 Z', 'url(#axgrip)', w=2.4)
            + P('M852,206 Q868,212 884,206 M851,222 Q868,228 885,222 M851,238 Q868,244 885,238', st='#7C8E9A', w=2) + C(868, 184, 5.4, RED, 1.6) + '</g>' + P('M838,292 Q868,274 898,292 L904,300 H832 Z', DARK, w=2))


def pedals():
    foot = lambda s, cls: f'<g class="{cls}">' + P(f'M{868 + s * 40},294 V236', st=N, w=9) + P(f'M{868 + s * 40},294 V236', st=CUT, w=5) + Q(868 + s * 40 - 25, 180, 50, 66, 'url(#axgrip)', 8, 2.4) + P(''.join(f'M{868 + s * 40 - 16},{yy} h32 ' for yy in (194, 206, 218, 230)), st='#7C8E9A', w=3) + '</g>'
    return foot(-1, 'ax-pedL') + foot(1, 'ax-pedR') + Q(812, 276, 112, 38, 'url(#axwing)', 6, 2.4)


card = lambda inner: Q(756, 132, 224, 200, CARD, 14, 2.6) + inner


def section(x, y, r, cid, cls, arrows, turn=0, c=1.0):
    """A close-up: a surface cut through, its front to the right, the orange part hinged; streams of air pass it."""
    af = naca(0, 0, 128 * c, m=0, t=.17)
    cut = .56
    up = [u for k, u, l in af if k <= cut]
    lo = [l for k, u, l in af if k <= cut]
    X = lambda p: (64 * c - p[0], p[1])
    pts = [X(p) for p in reversed(up)] + [X(p) for p in lo[1:]]
    hx = 64 * c - 128 * c * (cut + .03)
    tail = [X(u) for k, u, l in af if k >= cut + .03] + [X(l) for k, u, l in reversed(af) if k >= cut + .03]
    path = lambda L: 'M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in L) + ' Z'
    h = r * .56
    wind = ''.join(f'<path class="flow" d="M{r},{s * h:.0f} H{-r}" stroke="#5E93B4" stroke-width="2.6" fill="none"></path>' for s in (-1, 1))
    return (f'<clipPath id="{cid}"><circle cx="{x}" cy="{y}" r="{r}"></circle></clipPath><g clip-path="url(#{cid})">' + C(x, y, r, '#DCE8EE', 0) + f'<g transform="translate({x},{y}) rotate({turn})">{wind}{arrows}'
            + f'<g class="{cls}" style="transform-origin: {hx:.1f}px 0px">' + P(path(tail), ORANGE, w=2.2, extra='stroke-linejoin="round"') + '</g>' + P(path(pts), 'url(#axwing)', w=2.4, extra='stroke-linejoin="round"') + C(round(hx, 1), 0, 4.4 * c, '#FFFFFF', 1.8) + '</g></g>' + C(x, y, r, 'none', 4))


dash = lambda d: P(d, w=1.6, extra='stroke-dasharray="6 5"')


def svg():
    o = [sky(), defs()]
    # step 1
    o.append('<g class="ax-s1">' + ''.join(P(f'M{x},20 V420', st='#FFFFFF', w=2, extra='opacity=".7"') for x in (333, 667))
             + at((166, 226), .44, side(), 'ax-g1') + turn_arrow(166, 226, 66, 205, 335) + at((500, 226), 1.1, rear(), 'ax-g2') + turn_arrow(500, 226, 70, 40, 140) + at((833, 226), 1.1, top(), 'ax-g3') + turn_arrow(833, 226, 66, -150, -30) + '</g>')
    clouds = lambda L: ''.join(cloud(*c) for c in L)
    # step 2
    o.append('<g class="ax-s2">' + clouds(((40, 80, 1.3), (610, 110, 1.2), (400, 360, 1.5), (600, 420, 1.1))) + at(SIDE, .92, side(), 'ax-pitch', dash('M-236,-8 L-268,154'))
             + section(132, 338, 90, 'axc2', 'ax-sec', f'<g class="ax-push">{force(-14, 8, -14, 78, BLUE)}</g>', c=1.2) + card(grip('ax-stickP')) + '</g>')
    # step 3: the lift on each wing in its own close-up, below that wing
    lift = lambda cls: f'<g class="{cls}">{force(8, -6, 8, -54, BLUE)}</g>'
    o.append('<g class="ax-s3">' + clouds(((30, 60, 1.2), (560, 60, 1.3), (330, 400, 1.2))) + at(REAR, 1.85, rear(), 'ax-roll')
             + section(140, 354, 74, 'axc3', 'ax-secL', lift('ax-liftL'), c=.98) + section(580, 354, 74, 'axc4', 'ax-secR', lift('ax-liftR'), c=.98) + card(grip('ax-stickR')) + '</g>')
    # step 4
    o.append('<g class="ax-s4">' + clouds(((60, 100, 1.4), (90, 360, 1.3), (500, 120, 1.2))) + at(TOP, 1.72, top(), 'ax-yaw', dash('M2,184 L288,120'))
             + section(618, 346, 84, 'axc5', 'ax-secY', f'<g class="ax-pushY">{force(-14, -8, -14, -76, BLUE)}</g>', turn=-90, c=1.1) + card(pedals()) + '</g>')
    # step 5
    bx, by, L, b = 232, 262, 158, math.radians(25)
    tx, ty = bx + L * math.sin(b), by - L * math.cos(b)
    cx, cy, r = TURN
    o.append('<g class="ax-s5">' + clouds(((20, 150, 1.2), (590, 90, 1.1))) + P(f'M{bx},{by} V{ty:.1f}', st=BLUE, w=3, extra='stroke-dasharray="7 6"') + at((bx, by), 1.3, rear(), 'ax-bank') + force(bx, by, tx, ty, BLUE) + force(bx, by + 10, bx, by + 10 + L * math.cos(b), RED)
             + force(bx, ty, tx - 2, ty, GREEN) + axis_dot(bx, by)
             + C(cx, cy, r, '#FFFFFF', 0, extra='opacity=".35"') + C(cx, cy, r, 'none', 3, '#FFFFFF', extra='stroke-dasharray="10 9"') + C(cx, cy, 5, GREEN, 0)
             + f'<g class="ax-round" style="transform-origin: {cx}px {cy}px">{force(cx - r + 14, cy, cx - r + 78, cy, GREEN)}<g transform="translate({cx - r},{cy}) scale(.5)">{top()}</g></g>'
             + P('M420,352 H590', st='#FFFFFF', w=2.4, extra='stroke-dasharray="7 6"') + f'<g transform="translate(505,352) rotate(-5) scale(.24)">{side()}</g></g>')
    title = [(166, 46, 'middle', 1, 0, 'pitch'), (500, 46, 'middle', 1, 0, 'roll'), (833, 46, 'middle', 1, 0, 'yaw'), (166, 402, 'middle', 1, .4, 'lat'), (500, 402, 'middle', 1, .8, 'lon'), (833, 402, 'middle', 1, 1.2, 'ver')]
    L = title + [(984, 72, 'end', 2, .6, 'nose'), (236, 412, 'start', 2, 1.2, 'elev'), (868, 362, 'middle', 2, 0, 'stick'),
                 (984, 72, 'end', 3, .6, 'wings'), (360, 362, 'middle', 3, 1.2, 'ail'), (868, 362, 'middle', 3, 0, 'stick'),
                 (984, 72, 'end', 4, .6, 'swing'), (714, 418, 'start', 4, 1.2, 'rud'), (868, 362, 'middle', 4, 0, 'ped'),
                 (232, 40, 'middle', 5, .6, 'bank'), (770, 40, 'middle', 5, 2.2, 'head'), (505, 410, 'middle', 5, 1.4, 'up')]
    o.append(labels('ax', L))
    return wrap_svg(''.join(o))


S = '.an.an-axes'
VB = 'transform-box:view-box;'
show = lambda cls, steps: f'{S} .{cls}{{opacity:0;visibility:hidden;transition:opacity .7s,visibility .7s}}' + ','.join(f'{S}.c{k} .{cls}' for k in steps) + '{opacity:1;visibility:visible}'
rot = lambda deg: (lambda v: f'rotate({v * deg:.2f}deg)')
STILL = .9                              # how far the aircraft has answered in the still picture


def move(step, cls, name, f, css, origin=None):
    """An element that follows the movement in its step; f is stick, banked or swung."""
    o = f'transform-origin:{origin[0]}px {origin[1]}px;' if origin else ''
    return (f'{S} .{cls}{{{VB}{o}}}{S}.c{step} .{cls}{{transform:{css(1 if f is stick else STILL)};animation:{name} 9s linear infinite}}' + anim(name, f, css))


CSS = ''.join([
    step_css(S, 5), *(show(f'ax-s{k}', [k]) for k in range(1, 6)),
    ''.join(f'{S} .ax-g{i}{{animation:ax-g 6s ease-in-out {-d}s infinite}}' for i, d in ((1, 0), (2, 2), (3, 4))) + '@keyframes ax-g{0%,50%,100%{transform:none}25%{transform:rotate(-9deg)}75%{transform:rotate(9deg)}}',
    f'{S} .ax-ailL,{S} .ax-ailR{{transform:scaleY(0)}}',
    # pitch: stick back, elevator up, tail pushed down, nose up
    move(2, 'ax-stickP', 'ax-kp', stick, rot(-17), (868, 292)), move(2, 'ax-elev', 'ax-ke', stick, rot(24), (209, 226)), move(2, 'ax-sec', 'ax-ks', stick, rot(22)),
    move(2, 'ax-push', 'ax-kf', stick, lambda v: f'scaleY({v:g})', (0, 0)), move(2, 'ax-pitch', 'ax-kn', banked, rot(-11), (0, 0)),
    # roll: stick right, right aileron up and left one down, less lift on the right
    move(3, 'ax-stickR', 'ax-kr', stick, rot(17), (868, 292)), move(3, 'ax-ailR', 'ax-ku', stick, lambda v: f'scaleY({v:g})'), move(3, 'ax-ailL', 'ax-kd', stick, lambda v: f'scaleY({-v:g})'),
    move(3, 'ax-secR', 'ax-ks2', stick, rot(20)), move(3, 'ax-secL', 'ax-ks3', stick, rot(-20)),
    move(3, 'ax-liftR', 'ax-kl', stick, lambda v: f'scaleY({.78 - .26 * v:.3f})', (0, 0)), move(3, 'ax-liftL', 'ax-km', stick, lambda v: f'scaleY({.78 + .26 * v:.3f})', (0, 0)),
    move(3, 'ax-roll', 'ax-kb', banked, rot(16), (0, 0)),
    # yaw: right pedal forward, rudder to the right, tail pushed left, nose right
    move(4, 'ax-pedR', 'ax-k1', stick, lambda v: f'translateY({-16 * v:.1f}px)'), move(4, 'ax-pedL', 'ax-k2', stick, lambda v: f'translateY({16 * v:.1f}px)'),
    move(4, 'ax-rud', 'ax-k3', stick, rot(-26), (0, 84)), move(4, 'ax-secY', 'ax-k4', stick, rot(-22)), move(4, 'ax-pushY', 'ax-k5', stick, lambda v: f'scaleY({v:g})', (0, 0)),
    move(4, 'ax-yaw', 'ax-k6', swung, rot(13), (0, 0)),
    # the turn
    f'{S} .ax-bank{{transform:rotate(25deg)}}{S}.c5 .ax-bank{{animation:ax-bk 1.6s ease-in-out both}}@keyframes ax-bk{{from{{transform:none}}to{{transform:rotate(25deg)}}}}',
    f'{S} .ax-round{{{VB}animation:ax-hd 16s linear infinite}}@keyframes ax-hd{{to{{transform:rotate(360deg)}}}}',
])

ENTRY = """{ id: 'axes', cls: 'an-axes', ms: 9000, words: ['roll-pitch-yaw', 'control-surfaces', 'centre-of-gravity', 'bank'], title: t('Pitch, roll and yaw'), steps: [
      [t('The three axes'), t('An aircraft can turn about three axes, all running through its centre of gravity. Each panel here looks straight along one of them: pitch from the side, roll from behind and yaw from above.')],
      [t('Pitch'), t('The elevators on the tail move up or down. When the pilot pulls back, they rise: the tail is pushed down and the nose comes up. Push forward and the nose drops.')],
      [t('Roll'), t('The ailerons near the wingtips move opposite ways: up on one wing, down on the other. The wing with the lowered aileron makes more lift and rises, so the aircraft rolls.')],
      [t('Yaw'), t('The rudder on the fin swings the nose left or right, like the rudder of a boat. Pilots work it with pedals, mostly on the runway, in a crosswind and if an engine fails.')],
      [t('Making a turn'), t('To turn, the pilot rolls into a bank. The lift of the wings now leans into the turn and pulls the aircraft round, while a little nose up keeps it from losing height. Airliners rarely bank more than about 25 degrees.')]] },"""

LABELS = ("ax_pitch: t('Pitch'), ax_roll: t('Roll'), ax_yaw: t('Yaw'), "
          "ax_lat: t('Lateral axis'), ax_lon: t('Longitudinal axis'), ax_ver: t('Vertical axis'), "
          "ax_nose: t('Nose up, nose down'), ax_elev: t('Elevator'), ax_wings: t('One wing up, one down'), ax_ail: t('Ailerons'), "
          "ax_swing: t('Nose left, nose right'), ax_rud: t('Rudder'), "
          "ax_stick: t('Sidestick'), ax_ped: t('Pedals'), ax_up: t('A little nose up'), ax_bank: t('Bank: the lift leans over'), ax_head: t('The heading swings round')")

TERMS = [
    ('bank', 'Wings and controls', 'Bank', 'Tilting the wings to one side to turn. In a bank the lift of the wings leans into the turn and pulls the aircraft round. Airliners usually bank about 25 degrees, gently enough that a cup of coffee stays put.', None, ['bank', 'banks', 'banking', 'banked']),
]

DEEP = r"""{
      eqs: [
        ['n = 1 ÷ cos φ', t('Load factor in a level turn'), t('n equals one divided by cosine phi'),
          t('In a bank the lift leans over, so the wing must make more lift to hold the height. Everyone on board feels heavier by the same factor: n times their weight.')],
        ['R = V^2 ÷ (g tan φ)', t('Turn radius'), t('R equals V squared divided by g times tangent phi'),
          t('The sideways part of the lift pulls the aircraft round a circle. Twice the speed needs four times the room.')],
        ['ω = g tan φ ÷ V', t('Turn rate'), t('omega equals g times tangent phi divided by V'),
          t('How fast the heading changes. A full circle takes t = 2π ÷ ω. Pilots call 3° a second, two minutes for a full circle, a standard-rate turn.')],
        ['V_{S,turn} = V_S √n', t('Stall speed in a turn'), t('V S turn equals V S times the square root of n'),
          t('More load factor needs more lift, so the wing stalls at a higher speed: a steep turn close to the ground at low speed is dangerous.')]],
      sym: [['n', t('Load factor: lift divided by weight'), '–'], ['φ', t('Bank angle'), 'rad'], ['R', t('Turn radius'), 'm'], ['V', t('True airspeed'), 'm/s'],
        ['g', t('Acceleration due to gravity, 9.81'), 'm/s²'], ['ω', t('Turn rate'), 'rad/s'], ['V_S', t('Stall speed in level flight'), 'm/s']],
      words: t('Stability, in words: an aircraft is stable in pitch when its centre of gravity lies ahead of the neutral point, the point where the extra lift of a nose-up gust acts. Then a gust that lifts the nose makes a force behind the centre of gravity that pushes the nose back down. The distance between the two, the static margin, is why loading is checked before every flight: a centre of gravity too far aft makes the aircraft unstable.'),
      exH: t('Worked example: an airliner turning at 25° of bank'),
      ex: [t('An airliner turns at 250 kt (128.6 m/s) with 25° of bank, a usual bank angle in airline flying.'),
        t('Load factor: n = 1 ÷ cos 25° ≈ 1.10. Everyone on board feels 10% heavier.'),
        t('Radius: R = 128.6² ÷ (9.81 × tan 25°) ≈ 3 600 m, so the circle is more than 7 km across.'),
        t('Turn rate: ω = 9.81 × tan 25° ÷ 128.6 ≈ 0.036 rad/s, about 2.0° a second. A full circle takes about 2 min 57 s.'),
        t('A standard-rate turn, 3° a second, would need 34° of bank at this speed, so airliners fly them only at lower speeds. The stall speed in this turn is √1.10 ≈ 1.05 times its level-flight value.')],
      calc: { note: t('Change the bank angle and the speed. The values start at the worked example.'),
        inputs: [{ k: 'b', label: t('Bank angle'), min: 0, max: 60, step: 1, val: 25, unit: 'deg' }, { k: 'v', label: t('Speed'), min: 100, max: 500, step: 5, val: 250, unit: 'kt' }],
        run: (x, U) => { const v = x.v * 1.852 / 3.6, T = U.P.turn(v, x.b * Math.PI / 180), level = x.b < 0.5;
          const feel = tf(t('You feel {n} times your weight.'), { n: U.nf(T.n, 2) }) + ' ';
          return { rows: [[t('Load factor'), U.nf(T.n, 2)], [t('Turn radius'), level ? '–' : U.km(T.r)],
            [t('Turn rate'), level ? '–' : U.nf(T.w * 180 / Math.PI, 1) + ' °/s'], [t('Time for a full circle'), level ? '–' : U.mins(T.t360)],
            [t('Stall speed rises by'), U.pct(Math.sqrt(T.n) - 1)]], warn: x.b > 30,
            say: level ? t('Wings level: no turn, and the load factor is 1.')
              : feel + (x.b > 30 ? t('Airliners rarely bank more than about 30° in normal flying. At 60° the load factor is 2.')
              : t('A gentle, comfortable turn, as flown every day.')) }; } },
      src: [[t('NASA Glenn Research Center: Aircraft Rotations'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/aircraft-rotations/'],
        [t('FAA: Pilot’s Handbook of Aeronautical Knowledge (FAA-H-8083-25)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/phak', t('chapter 5, load factor in turns')],
        [t('FAA: Airplane Flying Handbook (FAA-H-8083-3)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/airplane_handbook', t('the chapter on the basic flight manoeuvres: turns')],
        [t('J. D. Anderson: Introduction to Flight (McGraw-Hill)'), '', t('the chapters on airplane performance and on stability')]] }"""


QUIZ = r"""[
  [t('Which control moves the nose up and down?'), t('The elevator, on the tail.'),
   [t('The ailerons.'), t('The rudder.'), t('The flaps.')],
   t('Moving the elevator changes the tail’s lift, so the aircraft pitches about its centre of gravity.'), 2],
  [t('How does an aircraft start a turn?'), t('It rolls with the ailerons, so the tilted lift pulls it round.'),
   [t('It steers with the rudder, like a boat.'), t('The engines push it round.'), t('It yaws with the elevator.')],
   t('Part of the tilted lift points into the turn; the rudder only keeps the turn tidy.'), 5],
  [t('In a level turn at 60° of bank, how heavy do the passengers feel?'), t('Twice their normal weight.'),
   [t('The same as usual.'), t('Lighter than usual.'), t('Six times their weight.')],
   t('The load factor is 1 ÷ cos 60° = 2.'), 5],
  [t('Why does the stall speed rise in a turn?'), t('The wing has to make more lift than the weight.'),
   [t('The air is thinner in a turn.'), t('The engines lose power.'), t('It doesn’t rise.')],
   t('More lift at the same angle needs more speed: the stall speed grows with the square root of the load factor.'), 5],
  [t('What does the rudder do?'), t('It swings the nose left or right (yaw).'),
   [t('It steers the aircraft in the air on its own.'), t('It rolls the aircraft.'), t('It slows the aircraft down.')],
   t('The rudder is the hinged back part of the fin; it turns the aircraft about its vertical axis.'), 4]]"""

if __name__ == '__main__':
    install('axes', svg(), CSS, ENTRY, LABELS, 5, TERMS, DEEP, quiz=QUIZ)
