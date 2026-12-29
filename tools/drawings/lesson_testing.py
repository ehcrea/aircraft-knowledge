"""How it works: tested to the limit (an-testing). Computer, wind tunnel and test pieces (step 1), the wing bent until it carries half
as much again as the worst load expected (2), a lifetime of flights in a hall (3), heat, frost, water and the bird test (4), everybody
out in 90 seconds (5) and test flights that go a little further each time (6).

    python3 tools/drawings/lesson_testing.py

Not to scale. The bird test is shown with a plain round test body.
"""
import math

import lesson_assembly as asm
from lesson_assembly import CARD, DARK, STEEL, ROUND, clamp
from lesson_balloon import head
from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lessonkit import (N, FIN, NAC, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, sky, cloud, labels, step_css, show_css, wrap_svg, install)

S = '.an.an-testing'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
hall = lambda: Q(0, 0, 1000, 440, 'url(#ashall)', 0, 0) + Q(0, 384, 1000, 56, '#B7C3C9', 0, 0) + P('M0,384 H1000', st='#97A5AC', w=2.4)
craft = lambda gear=True: asm.fin() + (asm.GEAR() if gear else '') + asm.body() + asm.wing() + asm.tailplane() + asm.engine()
at = lambda x, y, k, s, c='': f'<g{f" class={chr(34)}{c}{chr(34)}" if c else ""} transform="translate({x},{y}) scale({k}) translate(-480,-240)">{s}</g>'


# ---------------------------------------------------------------- step 1: computer, wind tunnel, test piece
def one():
    o = [hall()]
    # the computer: the aircraft as a mesh
    o.append(Q(24, 74, 300, 216, DARK, 14, 2.6) + Q(38, 88, 272, 178, '#12314A', 6, 0) + P('M150,290 L142,330 H206 L198,290 Z', STEEL, w=2.4) + Q(112, 328, 124, 12, STEEL, 5, 2.2))
    lines = ''.join(P(f'M{x},212 V280', st='#7FD0F0', w=1.6) for x in range(300, 740, 40)) + ''.join(P(f'M212,{y} H756', st='#7FD0F0', w=1.6) for y in (224, 240, 256, 270))
    o.append(f'<clipPath id="tsmesh"><path d="{asm.BODY}"></path></clipPath><g transform="translate(174,178) scale(.44) translate(-480,-216)">' + ''.join(P(d, '#1C4A68', '#7FD0F0', 3) for d in (asm.FINP, asm.BODY)) + f'<g clip-path="url(#tsmesh)">{lines}<rect class="ts-heat" x="380" y="206" width="180" height="80" fill="{ORANGE}" opacity=".75"></rect></g>' + P('M522,270 L388,252 L352,257 L374,268 L472,284 Z', '#2A6486', '#7FD0F0', 3) + '</g>')
    # the wind tunnel: a small model on a rod
    o.append(P('M350,96 H376 L420,122 H596 L640,96 H652 V312 H640 L596,286 H420 L376,312 H350 Z', '#E9F1F4', w=2.8, extra=ROUND) + ''.join(f'<path class="ts-air" d="M352,{y} C420,{y + d} 440,{y + e} 500,{y + f} S600,{y + d} 650,{y}" fill="none" stroke="{BLUE}" stroke-width="3" stroke-linecap="round" stroke-dasharray="26 20" opacity=".75"></path>' for y, d, e, f in ((136, 4, 0, -4), (164, 0, -10, -20), (252, 0, 10, 20), (274, -4, 0, 4))))
    o.append(P('M505,214 V330 M470,332 H540', st=DARK, w=6, extra=ROUND) + f'<g transform="translate(1004,0) scale(-1,1)">{at(502, 204, .26, craft(False))}</g>')
    # a piece pulled in a machine
    o.append(Q(690, 74, 286, 22, STEEL, 6, 2.6) + Q(690, 350, 286, 24, STEEL, 6, 2.6) + ''.join(Q(x, 96, 16, 254, '#DDE5E9', 0, 2.2) for x in (704, 946)))
    o.append(Q(806, 96, 54, 50, DARK, 5, 2.4) + '<g class="ts-pull">' + Q(806, 294, 54, 58, DARK, 5, 2.4) + '</g>' + f'<g class="ts-bar" style="transform-origin:833px 146px">{P("M812,146 H854 V170 Q842,180 842,200 V240 Q842,260 854,270 V294 H812 V270 Q824,260 824,240 V200 Q824,180 812,170 Z", "url(#asriv)", w=2.4)}</g>')
    o.append(f'<g class="ts-pull">{P("M770,300 V336 M770,336 l-10,-13 M770,336 l10,-13 M896,300 V336 M896,336 l-10,-13 M896,336 l10,-13", st=RUST, w=6, extra=ROUND)}</g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 2: the wing, bent (seen from the front)
NSEG, SEG, A15 = 10, 41, 3.1                    # pieces of a wing, their length, degrees for each piece at 150%
ROOT = (548, 262)
load = smooth((0, 0), (.06, 0), (.3, 1), (.44, 1), (.6, 1.5), (.86, 1.5), (.97, 0), (1, 0))
bend = lambda t: A15 * load(t) / 1.5


def chain(fill, dw, extra=lambda i: ''):
    o = ''
    for i in reversed(range(NSEG)):
        w = 26 - 1.9 * i
        o = f'<g transform="translate({SEG if i else 0},0)"><g class="ts-seg">' + P(f'M0,0 H{SEG}', st=fill, w=round(w + dw, 1), extra='stroke-linecap="round"') + extra(i) + o + '</g></g>'
    return o


def reach(k, a):
    """Where the end of piece k is when each piece is turned by a degrees more than the one before."""
    x = y = 0
    for i in range(k):
        x, y = x + SEG * math.cos(math.radians(a * (i + 1))), y - SEG * math.sin(math.radians(a * (i + 1)))
    return x, y


CAB = (3, 5, 7, 9)


def two():
    o = [hall(), Q(40, 26, 920, 20, STEEL, 5, 2.6), Q(40, 46, 16, 338, '#C4CFD5', 0, 2.4), Q(944, 46, 16, 338, '#C4CFD5', 0, 2.4)]
    pod = lambda i: (P('M20,8 V26', st=N, w=9) + C(20, 46, 23, 'url(#axbody)', 2.4) + C(20, 46, 15, DARK, 1.8) + C(20, 46, 5, '#DDE5E9', 0)) if i == 2 else ''
    wing = f'<g transform="translate({ROOT[0]},{ROOT[1]})">' + chain(N, 5, pod) + chain('#D5DFE4', 0) + chain('#F6F9FA', -9) + '</g>'
    ropes = ''.join(f'<g class="ts-rope{k}">{P("M0,-10 V-420", st=DARK, w=3)}{Q(-9, -14, 18, 12, ORANGE, 3, 2)}</g>' for k in CAB)
    side = f'<clipPath id="tsup"><rect x="0" y="46" width="1000" height="400"></rect></clipPath><g clip-path="url(#tsup)">{ropes}</g>' + wing
    o.append(side + f'<g transform="translate(1000,0) scale(-1,1)">{side}</g>')
    o.append(P('M494,214 L497,112 H503 L506,214 Z', 'url(#axfin)', w=2.2) + P('M500,218 L404,210 V216 L500,232 L596,216 V210 Z', 'url(#axwing)', w=2.2))
    o.append(P('M470,310 L452,384 M530,310 L548,384 M462,346 H538', st=YELLOW, w=9, extra=ROUND) + C(500, 262, 56, 'url(#axbody)', 2.8) + P('M462,240 Q500,214 538,240 L530,252 Q500,234 470,252 Z', FIN, w=1.8) + P('M500,226 V244', st='#E3E8EA', w=2))
    # how much load: up to 100 %, then up to 150 %
    o.append('<g transform="translate(0,-5)">' + Q(290, 398, 420, 18, CARD, 9, 2.4) + f'<clipPath id="tsbar"><rect x="292" y="400" width="416" height="14" rx="7"></rect></clipPath><g clip-path="url(#tsbar)"><rect x="290" y="399" width="280" height="16" fill="{ORANGE}"></rect><rect x="570" y="399" width="140" height="16" fill="{RED}"></rect><rect class="ts-load" x="290" y="398" width="430" height="18" fill="{CARD}"></rect></g>' + P('M570,392 V421', w=3))
    o.append(f'<g class="ts-ok">{C(740, 407, 14, GREEN, 2.4)}{P("M733,407 l5,6 l9,-12", st="#FFFFFF", w=3.6, extra=ROUND)}</g></g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 3: a lifetime in a hall
def three():
    o = [hall()]
    o.append(Q(70, 40, 860, 16, STEEL, 4, 2.4) + ''.join(Q(x, 56, 14, 328, '#C4CFD5', 0, 2.2) for x in (78, 908)))
    o.append('<g transform="translate(20,-24)"><g class="ts-breath" style="transform-origin:480px 246px">' + asm.fin() + asm.body() + '</g>' + asm.wing() + asm.tailplane())
    o.append(''.join(f'<path class="ts-in" style="transform-origin:{x}px 246px" d="M{x},246 v{-16 * d} m0,0 l-7,{9 * d} m7,{-9 * d} l7,{9 * d}" stroke="{RUST}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none"></path>' for x, d in ()) + '</g>')
    # jacks pushing the wing and pulling on the body
    for x, c in ((384, 'a'), (450, 'b')):
        o.append(Q(x - 13, 326, 26, 58, STEEL, 4, 2.4) + f'<g class="ts-j{c}">{P(f"M{x},258 V336", st=N, w=12)}{P(f"M{x},258 V336", st="#E8EEF1", w=7)}{Q(x - 15, 250, 30, 9, ORANGE, 3, 2)}</g>' + Q(x - 13, 334, 26, 50, STEEL, 4, 2.4))
    for x in (300, 620):
        o.append(P(f'M{x},56 V170', st=DARK, w=3) + Q(x - 10, 82, 20, 52, STEEL, 4, 2.2) + Q(x - 15, 180, 30, 9, ORANGE, 3, 2) + P(f'M{x},134 V182', st=N, w=9) + P(f'M{x},134 V182', st='#E8EEF1', w=5))
    # the pump that fills the cabin with air
    o.append(P('M812,330 V268 Q812,224 776,222', st=N, w=14, extra=ROUND) + P('M812,330 V268 Q812,224 776,222', st='#8FC1DA', w=9, extra=ROUND) + f'<path class="ts-hose" d="M812,330 V268 Q812,224 776,222" stroke="#FFFFFF" stroke-width="4" stroke-dasharray="7 14" stroke-linecap="round" fill="none"></path>' + Q(776, 326, 84, 58, BLUE, 8, 2.6) + C(818, 355, 17, CARD, 2.2) + f'<g class="ts-fan" style="transform-origin:818px 355px">{P("M818,342 V368 M805,355 H831", st=DARK, w=4)}</g>')
    o.append(head(148, 384, 1, 2.2))
    # three lives, one after the other
    o += [Q(x, 402, 190, 18, CARD, 9, 2.4) + f'<clipPath id="tslf{i}"><rect x="{x + 2}" y="404" width="186" height="14" rx="7"></rect></clipPath><g clip-path="url(#tslf{i})"><rect class="ts-life{i}" style="transform-origin:{x}px 0" x="{x}" y="402" width="190" height="18" fill="{(GREEN, BLUE, ORANGE)[i]}"></rect></g>' for i, x in enumerate((372, 578, 784))]
    return ''.join(o)


# ---------------------------------------------------------------- step 4: heat, frost, a bird, water
def four():
    o = [sky()]
    cards = ((20, '#FBE3BE'), (347, '#DCECF4'), (674, '#EEF2F3'))
    for i, (x, c) in enumerate(cards):
        o.append(Q(x, 18, 306, 184, c, 14, 2.6) + f'<clipPath id="tsc{i}"><rect x="{x + 2}" y="20" width="302" height="180" rx="12"></rect></clipPath><g clip-path="url(#tsc{i})">')
        if i < 2:
            o.append(Q(x, 178, 306, 30, ('#E0BC86', '#F7FBFC')[i], 0, 0) + at(x + 150, 141, .34, craft()))
        if i == 0:
            o.append(f'<g class="ts-sun">{C(x + 262, 62, 20, YELLOW, 2.2)}' + ''.join(P(f'M{x + 262 + 27 * math.cos(a):.0f},{62 + 27 * math.sin(a):.0f} l{9 * math.cos(a):.0f},{9 * math.sin(a):.0f}', st=ORANGE, w=4, extra=ROUND) for a in (k * math.pi / 4 for k in range(8))) + '</g>')
        if i == 1:
            fl = lambda a, b, r: P(' '.join(f'M{a - r * math.cos(k * math.pi / 3):.1f},{b - r * math.sin(k * math.pi / 3):.1f} L{a + r * math.cos(k * math.pi / 3):.1f},{b + r * math.sin(k * math.pi / 3):.1f}' for k in range(3)), st='#6FA9C6', w=2.4, extra=ROUND)
            o.append('<g class="ts-snow">' + ''.join(fl(x + a, b + d, r) for d in (0, -200) for a, b, r in ((28, 80, 7), (84, 60, 6), (150, 76, 6), (214, 56, 7), (270, 92, 6), (50, 160, 6), (120, 190, 7), (190, 150, 6), (280, 180, 7))) + '</g>')
        if i == 2:
            # a round test body meets a windscreen in its frame
            o.append(P(f'M{x + 196},190 L{x + 232},72 H{x + 310} V204 H{x + 196} Z', 'url(#asbar)', w=2.6) + P(f'M{x + 208},158 L{x + 230},84 H{x + 280} L{x + 262},158 Z', '#A9D3E6', w=3, extra=ROUND) + P(f'M{x + 224},146 L{x + 242},94', st='#FFFFFF', w=5, extra=ROUND))
            o.append(Q(x - 8, 108, 62, 34, STEEL, 5, 2.4) + Q(x + 54, 112, 12, 26, DARK, 3, 2) + f'<g class="ts-ball">{P(f"M{x + 42},116 h-24 M{x + 38},125 h-30 M{x + 42},134 h-24", st="#8FA1AD", w=3, extra=ROUND + chr(32) + "class=" + chr(34) + "ts-trail" + chr(34))}{C(x + 60, 125, 12, ORANGE, 2.4)}</g>')
        o.append('</g>')
    # the pool on the runway
    o.append(Q(0, 398, 1000, 42, '#8C979C', 0, 0) + P('M0,398 H1000', st='#E9EDEE', w=3) + Q(150, 396, 700, 11, '#7DB9D6', 5, 2))
    o.append(at(500, 325, .56, craft()))
    X, Y = (lambda v: 500 + (v - 480) * .56), 397
    fan = lambda x, n, k: ''.join(f'<path class="ts-spray" style="transform-origin:{x:.0f}px {Y}px;animation-delay:{-i * .11:.2f}s" d="M{x:.0f},{Y} q{-30 * k - 9 * i:.0f},{-14 - 9 * i} {-74 * k - 15 * i:.0f},{-8 - 5 * i}" stroke="{("#FFFFFF", "#BFE0EE")[i % 2]}" stroke-width="{7 - i}" stroke-linecap="round" fill="none"></path>' for i in range(n))
    o.append(fan(X(664) - 6, 5, .8) + fan(X(408) - 8, 6, 1.1))
    o.append(''.join(P(f'M{x},{y} h-46', st='#FFFFFF', w=4, extra=ROUND + ' class="ts-dash"') for x, y in ((250, 270), (220, 320), (270, 350))))
    return ''.join(o)


# ---------------------------------------------------------------- step 5: everybody out (seen from above, in the dark)
DOORS = ((230, -1), (376, 1), (640, -1), (770, 1))


def five():
    top, bot, mid = 166, 262, 214
    o = [Q(0, 0, 1000, 440, '#1B2C3A', 0, 0), P('M438,170 L330,-10 H396 L560,170 Z M438,258 L330,450 H396 L560,258 Z', '#54697A', w=2.4)]
    o.append(P('M156,196 L96,120 H128 L208,190 Z M156,232 L96,308 H128 L208,238 Z', '#54697A', w=2.4))
    o.append(P(f'M110,{mid} Q150,{top + 6} 240,{top} H800 Q880,{top + 8} 916,{mid} Q880,{bot - 8} 800,{bot} H240 Q150,{bot - 6} 110,{mid} Z', '#DDE5E9', w=2.8) + P(f'M190,{top + 12} H800 Q850,{top + 16} 868,{mid} Q850,{bot - 16} 800,{bot - 12} H190 Q176,{mid} 190,{top + 12} Z', '#F3EBDA', w=1.6))
    seats = ''.join(Q(x, y, 13, 11, '#4F7C98', 3, 1) for x in range(204, 800, 22) if not any(abs(x + 6 - d) < 24 for d, _ in DOORS) for y in (182, 194, 224, 236))
    o.append(seats + f'<path class="ts-floor" d="M196,{mid} H820" stroke="{GREEN}" stroke-width="3" stroke-dasharray="3 9"></path>')
    for x, d in DOORS:
        e, s = (top, bot) if d < 0 else (bot, top)
        o.append(Q(x - 17, e + (0 if d < 0 else 0) + d * 4 - (92 if d < 0 else 0), 34, 92, YELLOW, 6, 2.2) + P(f'M{x - 10},{e + d * 10} V{e + d * 90} M{x + 10},{e + d * 10} V{e + d * 90}', st='#B9862A', w=2.4))
        o.append(Q(x - 15, e - 5, 30, 10, GREEN, 2, 1.8) + Q(x - 15, s - 5, 30, 10, RED, 2, 1.8) + P(f'M{x - 6},{s - 6 - d * 14} l12,12 m0,-12 l-12,12', st=RED, w=3.6, extra=ROUND))
    ways = [(204, 230, -1), (290, 230, -1), (310, 376, 1), (500, 376, 1), (510, 640, -1), (700, 640, -1), (712, 770, 1), (826, 770, 1)]
    for i, (a, x, d) in enumerate(ways):
        e = top if d < 0 else bot
        off = -5 if a < x else 5
        o.append(f'<path class="ts-ppl" style="animation-delay:{-i * .37:.2f}s" d="M{a},{mid} H{x + off} V{e + d * 96} l{off * 6},{d * 34}" stroke="{("#F2C9A4", "#F5E1C8", "#D9A77E", "#FFFFFF")[i % 4]}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0 24" fill="none"></path>')
    # the clock: 90 seconds
    o.append(C(930, 366, 40, CARD, 3) + f'<circle class="ts-clock" cx="930" cy="366" r="29" fill="none" stroke="{ORANGE}" stroke-width="13" stroke-dasharray="183" transform="rotate(-90 930 366)"></circle>' + C(930, 366, 4, N, 0))
    return ''.join(o)


# ---------------------------------------------------------------- step 6: a little further each time
def six():
    o = [sky(), cloud(560, 300, 1.8), cloud(820, 70, 1.5), cloud(480, 90, 1.1)]
    o.append(Q(24, 24, 372, 330, CARD, 16, 2.6) + P('M70,300 V62 M70,62 l-7,12 M70,62 l7,12 M70,300 H366 M366,300 l-12,-7 M366,300 l-12,7', st=N, w=3, extra=ROUND))
    for i, (w, h, c) in enumerate(((258, 212, '#D5E8D8'), (194, 158, '#B5D8BC'), (130, 104, '#8FC49B'), (70, 54, '#63AC76'))):
        o.append(f'<g class="ts-env{3 - i}">' + P(f'M72,298 L{72 + w * .22:.0f},{298 - h * .5:.0f} Q{72 + w * .36:.0f},{298 - h} {72 + w * .6:.0f},{298 - h} H{72 + w * .72:.0f} Q{72 + w},{298 - h * .9:.0f} {72 + w},{298 - h * .5:.0f} V298 Z', c, GREEN, 2.4) + '</g>')
    o.append(f'<g class="ts-dot">{C(0, 0, 9, ORANGE, 2.6)}</g>')
    o.append(f'<g class="ts-fly">{at(700, 210, .7, craft(False))}{P("M508,186 Q470,190 430,204", st=N, w=2)}{P("M430,198 l-16,-4 v22 l16,-6 Z", ORANGE, w=2)}</g>')
    o.append(f'<g class="ts-cert">{P("M720,316 H924 V424 H720 Z", CARD, w=2.8, extra=ROUND)}{P("M742,372 H846 M742,388 H824", st="#A9B7C0", w=5, extra=ROUND)}{P("M876,394 l-8,30 l14,-8 l14,8 l-8,-30 Z", RUST, w=2)}{C(882, 382, 19, YELLOW, 2.6)}{P("M873,382 l7,8 l12,-15", st=N, w=4, extra=ROUND)}</g>')
    return ''.join(o)


def svg():
    o = [sky(), asm.defs()] + [f'<g class="ts-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, three, four, five, six))]
    L = [(174, 54, 'middle', 1, .4, 'comp'), (501, 54, 'middle', 1, .9, 'tunnel'), (833, 54, 'middle', 1, 1.4, 'piece'), (501, 412, 'middle', 1, 2, 'early')]
    L += [(570, 433, 'middle', 2, .6, 'l100'), (276, 408, 'end', 2, .4, 'force'), (764, 408, 'start', 2, 2, 'hold'), (500, 80, 'middle', 2, .8, 'jacks')]
    L += [(500, 29, 'middle', 3, .5, 'never'), (764, 362, 'end', 3, 1.2, 'air'), (356, 417, 'end', 3, .8, 'lives'), (500, 306, 'start', 3, 1.7, 'push')]
    L += [(38, 48, 'start', 4, .4, 'heat'), (365, 48, 'start', 4, .8, 'frost'), (692, 48, 'start', 4, 1.2, 'bird'), (500, 430, 'middle', 4, 1.7, 'water')]
    L += [(24, 420, 'start', 5, .4, 'dark'), (930, 314, 'middle', 5, 1, 's90'), (980, 40, 'end', 5, 1.5, 'half'), (640, 304, 'middle', 5, 2, 'shut')]
    L += [(210, 336, 'middle', 6, .5, 'fast'), (82, 56, 'start', 6, .7, 'high'), (210, 388, 'middle', 6, 1.2, 'step'), (742, 350, 'start', 6, 2, 'cert')]
    s = labels('ts', L, {k: 'sm' for k in ('push', 'fast', 'high', 'cert', 'shut')}, mx={'cert': 176})
    o.append(s)
    return wrap_svg(''.join(o))


out = lambda k: (lambda t: 'transform:translate({:.1f}px,{:.1f}px)'.format(*(lambda p: (ROOT[0] + p[0], ROOT[1] + p[1]))(reach(k, bend(t)))))
pullx = smooth((0, 0), (.1, 0), (.7, 1), (.9, 1), (1, 0))
lives = lambda i: (lambda t: f'transform:scaleX({clamp((t - .04 - .29 * i) / .28, .001):.3f})')
ball = lambda t: (lambda x, y, op: f'transform:translate({x:.0f}px,{y:.0f}px);opacity:{op:.2f}')(*((150 * t / .3, 0, 1) if t < .3 else (150 - 95 * (t - .3) / .35, -62 * math.sin(math.pi * .62 * (t - .3) / .35) + 78 * ((t - .3) / .35) ** 2, 1) if t < .65 else (55, 21, clamp((.8 - t) / .1))))
GOAL = ((92, 270), (120, 248), (160, 216), (206, 176), (262, 130))


def dot(t):
    u = min(t / .8, .999) * 4
    i, f = int(u), u % 1
    a, b = GOAL[i], GOAL[i + 1]
    # out to a new point and back a little: gentle first, further each time
    return f'transform:translate({a[0] + (b[0] - a[0]) * f + 14 * math.sin(2 * math.pi * f):.0f}px,{a[1] + (b[1] - a[1]) * f + 16 * math.sin(2 * math.pi * f):.0f}px)'


CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'ts-s{k}', [k]) for k in range(1, 7)),
    f'{S} .as-elev{{animation:none}}{S}.c5 text{{fill:#FFFFFF;stroke:#1B2C3A}}',
    f'{S} .ts-heat{{animation:ts-heat 3s ease-in-out infinite alternate}}@keyframes ts-heat{{from{{opacity:.15}}to{{opacity:.75}}}}',
    f'{S} .ts-air{{animation:ts-air .9s linear infinite}}@keyframes ts-air{{to{{stroke-dashoffset:-46}}}}',
    loop('ts-pull', lambda t: f'transform:translateY({5 * pullx(t):.1f}px)', .8, 5, 30), loop('ts-bar', lambda t: f'transform:scaleY({1 + .034 * pullx(t):.4f})', .8, 5, 30),
    loop('ts-seg', lambda t: f'transform:rotate({-bend(t):.3f}deg)', .7, 11, 50), ''.join(loop(f'ts-rope{k}', out(k), .7, 11, 50) for k in CAB),
    loop('ts-load', lambda t: f'transform:translateX({420 * load(t) / 1.5:.1f}px)', .7, 11, 50), loop('ts-ok', lambda t: f'opacity:{clamp((t - .8) / .03) * clamp((.96 - t) / .03):.2f}', .87, 11, 50),
    loop('ts-breath', lambda t: f'transform:scaleY({1 + .022 * math.sin(math.pi * t) ** 2:.4f})', 0, 1.4, 16), loop('ts-ja', lambda t: f'transform:translateY({-5 * math.sin(2 * math.pi * t):.1f}px)', 0, 1.4, 16), loop('ts-jb', lambda t: f'transform:translateY({-3 * math.sin(2 * math.pi * t):.1f}px)', 0, 1.4, 16),
    f'{S} .ts-hose{{animation:ts-hose .7s linear infinite}}@keyframes ts-hose{{to{{stroke-dashoffset:-21}}}}{S} .ts-fan{{animation:ts-fan .8s linear infinite}}@keyframes ts-fan{{to{{transform:rotate(360deg)}}}}',
    ''.join(loop(f'ts-life{i}', lives(i), .95, 11, 40) for i in range(3)),
    f'{S} .ts-snow{{animation:ts-snow 5s linear infinite}}@keyframes ts-snow{{to{{transform:translateY(200px)}}}}{S} .ts-sun{{animation:ts-sun 1.4s ease-in-out infinite alternate}}@keyframes ts-sun{{from{{opacity:.7}}to{{opacity:1}}}}',
    loop('ts-ball', ball, .15, 3.4, 40), f'{S} .ts-spray{{animation:ts-spray .5s ease-out infinite}}@keyframes ts-spray{{from{{transform:scale(.55,.5);opacity:1}}to{{transform:scale(1.15,1.2);opacity:.25}}}}',
    f'{S} .ts-dash{{animation:ts-dash .6s linear infinite}}@keyframes ts-dash{{from{{transform:translateX(50px);opacity:0}}50%{{opacity:.9}}to{{transform:translateX(-120px);opacity:0}}}}',
    f'{S} .ts-ppl{{animation:ts-ppl .5s linear infinite}}@keyframes ts-ppl{{to{{stroke-dashoffset:-24}}}}{S} .ts-floor{{animation:ts-ppl 1.2s linear infinite}}',
    loop('ts-clock', lambda t: f'stroke-dashoffset:{183 * (1 - clamp(t / .92)):.0f}px', .92, 11, 40),
    ''.join(loop(f'ts-env{i}', lambda t, i=i: f'opacity:{clamp((t - .19 * i) / .06, .08):.2f}', .85, 11, 40) for i in range(4)), loop('ts-dot', dot, .8, 11, 60),
    loop('ts-fly', lambda t: f'transform:translate({6 * math.sin(2 * math.pi * t):.1f}px,{8 * math.cos(2 * math.pi * t):.1f}px)', .25, 6, 24), loop('ts-cert', lambda t: f'opacity:{clamp((t - .8) / .06) * clamp((1 - t) / .02):.2f};transform:translateY({24 * (1 - clamp((t - .8) / .08)):.0f}px)', .95, 11, 50),
])

ENTRY = """{ id: 'testing', cls: 'an-testing', ms: 11000, words: ['prototype', 'wind-tunnel', 'limit-load', 'ultimate-load', 'safety-factor', 'metal-fatigue', 'type-certificate'], title: t('Tested to the limit'), steps: [
      [t('First on a computer, then small'), t('Engineers calculate every part and try small models in a wind tunnel. Then they pull, press and bend test pieces, then larger and larger parts. A mistake that is found early is easy to put right.')],
      [t('Bending the wing'), t('In a test hall, jacks pull the wings up as hard as the worst moment expected in service. Then they add half as much again. The wing must hold that for at least three seconds.')],
      [t('A lifetime in a few years'), t('Another airframe never flies. Machines push and pull it and fill it with air, as if it took off and landed again and again. That shows where cracks could begin, long before they do in an aircraft with passengers.')],
      [t('Heat, frost, birds and water'), t('Test aircraft stand in great heat and hard frost. They race through a pool on the runway, to see that the engines keep running in the spray. And after hitting a bird, an airliner must still be able to land safely.')],
      [t('Everybody out in 90 seconds'), t('A full airliner must be empty within 90 seconds, in the dark and with only half of the exits, because in a real emergency some may be blocked. Nobody on board knows beforehand which ones will open.')],
      [t('Then in the air'), t('Test pilots begin gently and go a little further each time: faster, higher, slower. Only when the authority is satisfied does the type get its certificate. Then airlines may carry passengers with it.')]] },"""

LABELS = ("ts_comp: t('Calculated'), ts_tunnel: t('Wind tunnel'), ts_piece: t('Pulled until it breaks'), ts_early: t('From small to large'), "
          "ts_l100: t('Worst load expected'), ts_force: t('Load on the wing'), ts_hold: t('Hold 3 seconds'), ts_jacks: t('Jacks pull the wings up'), "
          "ts_never: t('This one never flies'), ts_air: t('Air in and out'), ts_lives: t('One life, two, three'), ts_push: t('Pushed and pulled'), "
          "ts_heat: t('Great heat'), ts_frost: t('Hard frost'), ts_bird: t('Bird test, with a round body'), ts_water: t('Through a pool on the runway'), "
          "ts_dark: t('In the dark'), ts_s90: t('90 seconds'), ts_half: t('Half of the exits open'), ts_shut: t('Shut'), "
          "ts_fast: t('Faster'), ts_high: t('Higher'), ts_step: t('A little further each time'), ts_cert: t('Type certificate')")

TERMS = [
    ('prototype', 'Airframe', 'Prototype', 'The first aircraft of a new type. It is built to be tested, not to carry passengers.', None, ['prototype', 'prototypes', 'test aircraft']),
    ('limit-load', 'Airframe', 'Limit load', 'The greatest load an aircraft is expected to meet in all its years of service. It must carry it without lasting damage.', None, ['limit load']),
    ('ultimate-load', 'Airframe', 'Ultimate load', 'The limit load and half as much again. In a test the aircraft must hold it for at least three seconds.', None, ['ultimate load']),
    ('safety-factor', 'Airframe', 'Safety factor', 'How much stronger something is made than it strictly needs to be. For aircraft it is usually 1.5.', None, ['safety factor']),
    ('type-certificate', 'Airport and safety', 'Type certificate', 'The paper with which an authority says that a new type of aircraft meets the safety rules.', None, ['certificate', 'type certificate']),
]

DEEP = r"""{
      eqs: [
        ['F = m g n', t('Limit load'), t('F equals m times g times n'),
          t('n is the load factor: how many times its own weight the wing must carry. For large airliners the rules ask for at least 2.5.')],
        ['Fᵤ = 1.5 F', t('Ultimate load'), t('F ultimate equals 1.5 times F'),
          t('Half as much again, for whatever nobody has thought of: a slightly weaker piece, a stronger gust, a small error.')]],
      sym: [['F', t('Limit load'), 'kN'], ['Fᵤ', t('Ultimate load'), 'kN'], ['m', t('Mass of the aircraft'), 't'], ['g', t('Gravity'), '9.81 m/s²'], ['n', t('Load factor'), '–']],
      words: t('These numbers are from the rules for large airliners; small aircraft have other rules. A factor of 1.5 is small: many bridges and lifts use more. An aircraft cannot, because every extra kilogram must be lifted. Instead, its loads are known very well, every piece is checked and the aircraft is inspected all its life. The bird in the rules weighs 1.8 kg, and 3.6 kg for the tail.'),
      exH: t('Worked example: an airliner of 70 tonnes'),
      ex: [t('In level flight the wings carry its weight: 70 × 9.81 = 687 kN.'),
        t('In the hardest pull-up in the rules it is 2.5 times that: 1,717 kN. This is the limit load.'),
        t('Times 1.5 is the ultimate load: 2,575 kN.'),
        t('That is as if the wings carried 263 tonnes, almost four of these aircraft.'),
        t('On an ordinary flight the load stays close to once the weight, so there is much to spare.')],
      calc: { note: t('The load on both wings together, without the weight of the wings themselves.'),
        inputs: [{ k: 'm', label: t('Mass of the aircraft'), min: 1, max: 560, step: 1, val: 70, unit: 't' },
          { k: 'n', label: t('Load factor'), min: 1, max: 4, step: 0.1, val: 2.5, unit: '' },
          { k: 'j', label: t('Safety factor'), min: 1, max: 2, step: 0.05, val: 1.5, unit: '' }],
        run: (x, U) => { const r = U.P.ultimate(x.m, x.n, x.j);
          return { rows: [[t('Weight in level flight'), U.nf(r.w) + ' kN'], [t('Limit load'), U.nf(r.lim) + ' kN'], [t('Ultimate load'), U.nf(r.ult) + ' kN'], [t('As if it weighed'), U.nf(r.t) + ' t']],
            say: x.j < 1.495 ? t('Less than the rules for airliners ask for.') : x.n < 2.495 ? t('Large airliners must be able to carry at least 2.5 times their weight.') : t('Enough for the rules for large airliners.') }; } },
      src: [[t('US rules: Strength and the three seconds'), 'https://www.law.cornell.edu/cfr/text/14/25.305', '14 CFR 25.305'],
        [t('US rules: Safety factor of 1.5'), 'https://www.law.cornell.edu/cfr/text/14/25.303', '14 CFR 25.303'],
        [t('US rules: Load factor of at least 2.5'), 'https://www.law.cornell.edu/cfr/text/14/25.337', '14 CFR 25.337'],
        [t('US rules: Fatigue and birds'), 'https://www.law.cornell.edu/cfr/text/14/25.571', '14 CFR 25.571, 25.631'],
        [t('US rules: How the 90 seconds are tested'), 'https://www.law.cornell.edu/cfr/text/14/appendix-J_to_part_25', t('in the dark, one exit of each pair')]] }"""

QUIZ = r"""[
  [t('How much more than the worst expected load must a wing hold in the test?'), t('Half as much again.'),
   [t('Nothing more.'), t('Ten times as much.'), t('A hundred times as much.')],
   t('That is the safety factor of 1.5, and it must hold for at least three seconds.'), 2],
  [t('Why does one airframe go through so many flights in a hall?'), t('To find where cracks could begin.'),
   [t('To train the pilots.'), t('To use up old parts.'), t('To keep the hall warm.')],
   t('Then those places can be made stronger or checked in time.'), 3],
  [t('Why does a test aircraft race through water?'), t('To see that the engines keep running.'),
   [t('To wash it.'), t('To see if it floats.'), t('To cool the tyres.')],
   t('On a wet runway the wheels throw up a lot of water.'), 4],
  [t('Why does the 90-second test use only half of the exits?'), t('In an emergency some may be blocked.'),
   [t('To save the slides.'), t('The others have just been painted.'), t('To make it more fun.')],
   t('There may be fire, water or damage on one side.'), 5],
  [t('How do test pilots try out a new aircraft?'), t('A little further each time.'),
   [t('At top speed on the first day.'), t('Only at night.'), t('With passengers on board.')],
   t('After each flight people study what was measured before they go on.'), 6]]"""

if __name__ == '__main__':
    install('testing', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
