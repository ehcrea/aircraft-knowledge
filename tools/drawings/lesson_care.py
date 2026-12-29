"""How it works: looked after for life (an-care). The walk around before a flight (step 1), small and large checks (2), an aircraft
opened up (3), sound that finds a hidden crack (4), one fault that everybody hears about (5) and what happens at the end (6).

    python3 tools/drawings/lesson_care.py

Not to scale. In step 4 the sound is slowed down about a hundred thousand times.
"""
import math

import lesson_assembly as asm
from lesson_assembly import CARD, DARK, STEEL, ROUND, clamp
from lesson_balloon import head
from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lesson_tags import person
from lessonkit import (N, FIN, NAC, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, sky, cloud, labels, step_css, show_css, wrap_svg, install)

S = '.an.an-care'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
craft = lambda gear=True, engine=True: asm.fin() + (asm.GEAR() if gear else '') + asm.body() + asm.wing() + asm.tailplane() + (asm.engine() if engine else '')
at = lambda x, y, k, s, c='': f'<g{f" class={chr(34)}{c}{chr(34)}" if c else ""} transform="translate({x},{y}) scale({k}) translate(-480,-240)">{s}</g>'
tick = lambda x, y, c='', r=14, col=GREEN: f'<g{f" class={chr(34)}{c}{chr(34)}" if c else ""}>{C(x, y, r, col, 2.4)}' + P(f'M{x - r * .5:.1f},{y} l{r * .36:.1f},{r * .42:.1f} l{r * .64:.1f},{-r * .84:.1f}', st='#FFFFFF', w=round(r * .26, 1), extra=ROUND) + '</g>'
hall = lambda y=378: Q(0, 0, 1000, 440, 'url(#ashall)', 0, 0) + ''.join(P(f'M{x},14 l-46,110 h92 Z', '#FFFFFF', w=0, extra='opacity=".4"') for x in range(110, 1000, 195)) + Q(0, 0, 1000, 14, STEEL, 0, 0) + Q(0, y, 1000, 440 - y, '#B7C3C9', 0, 0) + P(f'M0,{y} H1000', st='#97A5AC', w=2.4)


# ---------------------------------------------------------------- step 1: the walk around
SPOTS = ((664, 340), (560, 303), (440, 340), (300, 262))            # nose wheel, engine, main wheels, tail


def one():
    o = [Q(0, 0, 1000, 440, 'url(#cadawn)', 0, 0), P('M0,330 Q240,290 520,318 T1000,300 V390 H0 Z', '#5E7F86', w=0), Q(0, 378, 1000, 62, '#7F8C93', 0, 0), P('M0,378 H1000', st='#DDE3E5', w=3)]
    # the bridge at the door
    o.append(P('M930,120 V378 M960,120 V378', st=DARK, w=9) + Q(716, 196, 284, 74, '#DCE3E6', 6, 2.6) + ''.join(Q(x, 212, 36, 30, '#F6D48A', 4, 1.6) for x in (764, 818, 872, 926)) + Q(700, 188, 26, 90, STEEL, 5, 2.4))
    o.append(craft())
    o.append(f'<g class="ca-walk"><g transform="translate(0,410)">{person(0, 0, .84, P("M4,-92 L-26,-78", st=N, w=11, extra=ROUND) + P("M4,-92 L-26,-78", st=YELLOW, w=7, extra=ROUND) + P("M-28,-82 l-12,-6", st=N, w=8, extra=ROUND) + P("M-42,-90 L-124,-150 L-140,-104 Z", "#FFF3C4", w=0, extra="opacity=" + chr(34) + ".6" + chr(34)))}</g></g>')
    o.append(''.join(tick(x, y, f'ca-t{i}', 15) for i, (x, y) in enumerate(SPOTS)))
    # the list
    o.append(Q(26, 60, 144, 176, CARD, 10, 2.6) + Q(70, 48, 56, 22, STEEL, 6, 2.4))
    o.append(''.join(Q(44, 92 + 34 * i, 18, 18, '#FFFFFF', 4, 2.2) + P(f'M76,{101 + 34 * i} H{(150, 138, 154, 130)[i]}', st='#A9B7C0', w=6, extra=ROUND) + f'<g class="ca-t{i}">{P(f"M47,{101 + 34 * i} l5,6 l9,-13", st=GREEN, w=4, extra=ROUND)}</g>' for i in range(4)))
    return ''.join(o)


# ---------------------------------------------------------------- step 2: small and large checks
def two():
    o = [hall(330)]
    o.append('<g transform="translate(20,-48)">' + craft() + '</g>')
    # the dock around the aircraft during the large check
    dock = ''.join(P(f'M{x},330 V{y} H{x + w} V330 M{x},{(330 + y) / 2:.0f} H{x + w} M{x},330 L{x + w},{(330 + y) / 2:.0f} M{x + w},{(330 + y) / 2:.0f} L{x},{y}', st=ORANGE, w=4) + Q(x - 6, y - 7, w + 12, 9, YELLOW, 2, 2) for x, y, w in ((94, 126, 84), (806, 150, 84)))
    o.append(f'<g class="ca-dock">{dock}{head(138, 119, 1, 2)}{head(848, 143, 3, 2)}{head(596, 330, 4, 2.2)}</g>')
    o.append(f'<g class="ca-lamp">{head(372, 330, 0, 2.2)}{P("M384,300 L436,262 L446,296 Z", "#FFF3C4", w=0, extra="opacity=" + chr(34) + ".8" + chr(34))}</g>')
    # the years as a line: many small checks, few large ones
    o.append(P('M90,384 H930', st=N, w=5, extra=ROUND) + ''.join(P(f'M{x},376 V392', st=N, w=3) for x in range(120, 910, 30)) + ''.join(C(x, 384, 14, ORANGE, 2.6) for x in (330, 660)))
    o.append(f'<g class="ca-now">{P("M0,366 l-12,-20 h24 Z", RUST, w=2.4, extra=ROUND)}</g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 3: opened up
def three():
    o = [hall()]
    y0 = 150
    # the body, long and close, its skin panels lifted off in the middle
    o.append(Q(-20, y0, 1040, 176, 'url(#asbar)', 0, 2.8))
    o.append(Q(210, y0 + 6, 580, 164, '#3A4C58', 0, 2.4))
    o.append(''.join(P(f'M{x},{y0 + 6} V{y0 + 170}', st=N, w=13) + P(f'M{x},{y0 + 6} V{y0 + 170}', st='#C9B27A', w=8) for x in range(238, 790, 58)) + ''.join(P(f'M210,{y} H790', st=N, w=7) + P(f'M210,{y} H790', st='#DCC992', w=3.6) for y in (y0 + 26, y0 + 60, y0 + 146)))
    o.append(Q(210, y0 + 104, 580, 12, STEEL, 0, 2.2) + ''.join(P(f'M210,{y} H790', st=c, w=4) for y, c in ((y0 + 124, RUST), (y0 + 131, BLUE), (y0 + 138, YELLOW))))
    o.append(''.join(Q(x, y0 + 48, 24, 36, FIN, 11, 2) for x in (30, 88, 146, 830, 888, 946)))
    # seats come out, the skin is lifted away, the floor too
    seat = P('M-14,-34 Q4,-40 8,-22 L12,8 H-10 Z M-14,8 H18 Q26,10 24,22 H-14 Z M-8,22 V34 M16,22 V34', '#4F7C98', w=2.6, extra=ROUND)
    o.append(''.join(f'<g transform="translate({x},{y0 + 68})"><g class="ca-seat">{seat}</g></g>' for x in range(264, 780, 74)))
    o.append(f'<g class="ca-skin">{Q(210, y0 + 3, 580, 170, "url(#asbar)", 0, 2.6)}{"".join(Q(x, y0 + 48, 24, 36, FIN, 11, 2) for x in range(236, 770, 58))}{"".join(P(f"M{x},{y0 + 3} v170", st="#9AA9B2", w=1.6) for x in (326, 442, 558, 674))}</g>')
    # someone with a lamp looks at a frame
    o.append(f'<g class="ca-look">{P("M618,302 L560,196 L520,262 Z", "#FFF3C4", w=0, extra="opacity=" + chr(34) + ".65" + chr(34))}{person(640, 410, .9, P("M-6,-94 L-26,-116", st=N, w=11, extra=ROUND) + P("M-6,-94 L-26,-116", st=YELLOW, w=7, extra=ROUND))}</g>')
    o.append(f'<g class="ca-look">{C(530, 226, 30, "none", 5, RED)}{P("M524,214 q8,8 2,14 t6,14", st=RED, w=3.4, extra=ROUND)}</g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 4: sound finds a crack
X0, X1, CR, TOP, BACK, CY = 110, 500, 330, 168, 368, 270                 # the probe's way, the crack, the metal, the crack's depth
probe = smooth((0, 0), (.08, 0), (.42, .56), (.62, .56), (.95, 1), (1, 1))
px = lambda t: X0 + (X1 - X0) * probe(t)
over = lambda t: clamp((44 - abs(px(t) - CR)) / 14)


def four():
    o = [hall(400), Q(60, TOP, 500, BACK - TOP, 'url(#cametal)', 4, 3)]
    o.append(P(f'M{CR - 34},{CY} q12,-8 22,1 t22,-1 t24,2 q-12,5 -24,3 t-22,1 t-22,-6 Z', N, w=2.4))
    o.append(f'<clipPath id="cablk"><rect x="61" y="{TOP}" width="498" height="{BACK - TOP}"></rect></clipPath><g clip-path="url(#cablk)"><g class="ca-px">')
    wave = lambda c: f'<g class="{c}">' + ''.join(P(f'M{-w},{-9 * i} Q0,{7 - 9 * i} {w},{-9 * i}', st=BLUE, w=4, extra=ROUND) for i, w in ((0, 26), (1, 21), (2, 16))) + '</g>'
    back = lambda c: f'<g class="{c}">' + ''.join(P(f'M{-w},{9 * i} Q0,{-7 + 9 * i} {w},{9 * i}', st=RUST, w=4, extra=ROUND) for i, w in ((0, 26), (1, 21), (2, 16))) + '</g>'
    o.append(f'<g class="ca-far">{wave("ca-dn")}{back("ca-up")}</g><g class="ca-near">{wave("ca-dc")}{back("ca-uc")}</g></g></g>')
    o.append(f'<g class="ca-px">{P("M0,130 C10,60 180,60 420,60", st=DARK, w=5, extra="opacity=" + chr(34) + "0" + chr(34))}{Q(-27, TOP - 48, 54, 40, BLUE, 7, 2.6)}{Q(-22, TOP - 10, 44, 10, "#E8D9A0", 2, 2)}{P(f"M0,{TOP - 48} V{TOP - 70}", st=DARK, w=7, extra=ROUND)}</g>')
    # the screen
    o.append(Q(610, 84, 360, 266, DARK, 16, 2.8) + Q(626, 100, 328, 208, '#0F2E3A', 6, 0) + ''.join(P(f'M{x},104 V304', st='#2B5566', w=1.4) for x in range(680, 950, 54)) + ''.join(P(f'M630,{y} H950', st='#2B5566', w=1.4) for y in (152, 204, 256)) + ''.join(C(x, 330, 7, c, 1.8) for x, c in ((650, GREEN), (676, YELLOW), (702, RED))))
    pk = lambda x, h, c: P(f'M{x - 13},286 L{x},{286 - h} L{x + 13},286', st=c, w=5, extra=ROUND)
    o.append(P('M636,286 H944', st='#7FE0A8', w=4) + pk(662, 120, '#7FE0A8') + f'<g class="ca-far">{pk(910, 104, "#7FE0A8")}</g><g class="ca-near">{pk(794, 84, ORANGE)}</g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 5: everybody hears about it
FLEET = ((640, 76), (850, 76), (640, 196), (850, 196), (640, 316), (850, 316))


def five():
    o = [sky(), cloud(520, 420, 1.6)]
    o.append(at(140, 120, .38, craft(), '') + C(158, 122, 24, 'none', 5, RED) + P('M154,112 q7,6 2,11 t5,11', st=RED, w=3.2, extra=ROUND))
    # the maker and the authority
    o.append(Q(318, 176, 132, 116, '#E9E3D3', 4, 2.6) + P('M306,178 L384,128 L462,178 Z', FIN, w=2.6, extra=ROUND) + ''.join(Q(x, 192, 18, 84, '#FFFFFF', 3, 2) for x in (332, 362, 392, 422)) + Q(308, 284, 152, 14, STEEL, 2, 2.4))
    o.append(P('M158,170 Q170,262 300,250', st=RUST, w=4, extra=ROUND + ' stroke-dasharray="2 12"') + f'<g class="ca-m0">{Q(-19, -13, 38, 26, CARD, 3, 2.4)}{P("M-19,-12 L0,4 L19,-12", st=N, w=2.4, extra=ROUND)}</g>')
    o.append(''.join(P(f'M468,232 Q520,{(232 + y) / 2 + (y - 232) * .3:.0f} {x - 118},{y}', st=RUST, w=3, extra=ROUND + ' stroke-dasharray="2 12"') for x, y in FLEET if x < 700))
    for i, (x, y) in enumerate(FLEET):
        o.append(at(x, y, .3, craft()) + tick(x + 66, y - 28, f'ca-f{i}', 15))
    o.append(''.join(f'<g class="ca-m{i + 1}">{Q(-16, -11, 32, 22, CARD, 3, 2.2)}{P("M-16,-10 L0,4 L16,-10", st=N, w=2.2, extra=ROUND)}</g>' for i in range(3)))
    return ''.join(o)


# ---------------------------------------------------------------- step 6: at the end
def six():
    o = [sky(), cloud(200, 60, 1.4), cloud(760, 50, 1.2), P('M0,330 Q250,300 520,322 T1000,310 V440 H0 Z', '#D9C79B', w=0), Q(0, 352, 1000, 88, '#CDB987', 0, 0)]
    # the old aircraft, without its engine; the outline shows where it was
    old = asm.fin('#8FA0AA') + asm.GEAR() + asm.body() + asm.wing() + asm.tailplane() + f'<path d="M{asm.e + 88},282 H{asm.e + 24} Q{asm.e + 4},284 {asm.e},290 V316 Q{asm.e + 4},324 {asm.e + 24},326 H{asm.e + 88} Q{asm.e + 100},303 {asm.e + 88},282 Z" fill="none" stroke="{RUST}" stroke-width="4" stroke-dasharray="9 7"></path>'
    o.append(at(250, 268, .72, old))
    # its engine flies on
    o.append(at(812, 120, .46, craft(False)) + f'<g class="ca-eng"><g transform="scale(.6) translate({-asm.e - 45},-304)">{asm.engine()}</g></g>')
    o.append(P('M330,318 C420,330 520,240 590,200 S700,160 770,150', st=BLUE, w=4, extra=ROUND + ' stroke-dasharray="2 13"') + P('M770,150 l-17,-5 M770,150 l-11,14', st=BLUE, w=4, extra=ROUND))
    # the metal is melted and becomes new sheets
    o.append(P('M470,384 H560', st=GREEN, w=5, extra=ROUND) + P('M560,384 l-13,-9 M560,384 l-13,9', st=GREEN, w=5, extra=ROUND))
    o.append(P('M590,344 H680 L668,412 H602 Z', DARK, w=2.8, extra=ROUND) + f'<ellipse class="ca-hot" cx="635" cy="346" rx="42" ry="10" fill="{ORANGE}" stroke="{N}" stroke-width="2.4"></ellipse>')
    o.append(''.join(f'<g class="ca-scrap" style="animation-delay:{-i * .7:.1f}s">{P(d, "url(#asbar)", w=2, extra=ROUND)}</g>' for i, d in enumerate(('M614,296 l22,-8 l8,16 l-20,8 Z', 'M640,290 l18,6 l-6,16 l-20,-6 Z', 'M624,286 h24 l-6,14 h-20 Z'))))
    o.append(P('M704,384 H772 M772,384 l-13,-9 M772,384 l-13,9', st=GREEN, w=5, extra=ROUND))
    o.append(''.join(P(f'M{802 + 6 * i},{408 - 17 * i} h118 l22,-13 h-118 Z', 'url(#asbar)', w=2.2, extra=ROUND) + P(f'M{802 + 6 * i},{408 - 17 * i} v6 h118 l22,-13 v-6 l-22,13 Z', '#A9B8C1', w=2, extra=ROUND) for i in range(3)))
    return ''.join(o)


def defs():
    lin = lambda i, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    return asm.defs() + '<defs>' + lin('cadawn', (0, '#8FB4CF'), (.55, '#F3DDBE'), (.8, '#F7C98F')) + lin('cametal', (0, '#F3F6F7'), (.1, '#D2DCE1'), (1, '#AEBCC5')) + '</defs>'


def svg():
    o = [sky(), defs()] + [f'<g class="ca-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, three, four, five, six))]
    L = [(98, 262, 'middle', 1, .4, 'list'), (500, 40, 'middle', 1, .9, 'every')]
    L += [(500, 40, 'middle', 2, .4, 'years'), (100, 424, 'start', 2, .8, 'small'), (660, 424, 'middle', 2, 1.4, 'large')]
    L += [(24, 58, 'start', 3, 2.6, 'seats'), (24, 356, 'start', 3, 3.2, 'skin'), (700, 356, 'start', 3, 3.8, 'hidden')]
    L += [(60, 398, 'start', 4, .8, 'metal'), (CR, 306, 'middle', 4, 1.6, 'crack'), (790, 66, 'middle', 4, .4, 'screen'), (794, 190, 'middle', 4, 4.2, 'early'), (24, 60, 'start', 4, .4, 'probe')]
    L += [(24, 34, 'start', 5, .4, 'found'), (368, 326, 'middle', 5, 1.2, 'maker'), (745, 424, 'middle', 5, 2.2, 'all')]
    L += [(60, 424, 'start', 6, .4, 'old'), (812, 214, 'middle', 6, 1.2, 'fly'), (635, 434, 'middle', 6, 1.8, 'melt'), (890, 434, 'middle', 6, 2.2, 'new')]
    o.append(labels('ca', L, {k: 'sm' for k in ('crack', 'early', 'list')}))
    return wrap_svg(''.join(o))


walk = smooth((0, 850), (.04, 850), (.14, 744), (.22, 744), (.34, 640), (.42, 640), (.56, 520), (.64, 520), (.78, 370), (.9, 370), (1, 370))
seen = lambda a, z=.97: (lambda t: f'opacity:{clamp((t - a) / .03) * clamp((z + .03 - t) / .03):.2f}')
now = lambda t: 120 + 780 * min(t / .94, 1)
small = lambda t: 0 if min(abs(now(t) - 330), abs(now(t) - 660)) < 52 else 1
lift = smooth((0, 0), (.08, 0), (.24, 1), (.92, 1), (1, 0))
seats = smooth((0, 0), (.24, 0), (.42, 1), (.88, 1), (.94, 0), (1, 0))
go = lambda pts, a, b: (lambda t: (lambda u: 'transform:translate({:.0f}px,{:.0f}px);opacity:{:.2f}'.format(*[(1 - u) ** 2 * p + 2 * u * (1 - u) * q + u * u * r for p, q, r in zip(*pts)], clamp((t - a) / .03 + (.001 if t >= a else -1)) * clamp((b + .03 - t) / .03)))(clamp((t - a) / (b - a))))
# one pulse: down, then up again; T is where it turns
down = lambda T: (lambda t: f'transform:translateY({TOP + 12 + (T - TOP - 24) * clamp(t / .46):.0f}px);opacity:{1 if t < .48 else 0}')
up = lambda T: (lambda t: f'transform:translateY({T - 14 - (T - TOP - 24) * clamp((t - .5) / .46):.0f}px);opacity:{1 if .5 < t < .97 else 0}')
PATHS = [((468, 232), (520, 116), (524, 76)), ((468, 232), (520, 204), (524, 196)), ((468, 232), (520, 310), (524, 316))]


def engine_way(t):
    u = smooth((0, 0), (.1, 0), (.75, 1), (1, 1))(t)
    a, b, c, d = (330, 318), (470, 320), (580, 180), (800, 148)
    x, y = [(1 - u) ** 3 * p + 3 * u * (1 - u) ** 2 * q + 3 * u * u * (1 - u) * r + u ** 3 * s for p, q, r, s in zip(a, b, c, d)]
    return f'transform:translate({x:.0f}px,{y:.0f}px);opacity:{clamp(t / .05) * clamp((.8 - t) / .04):.2f}'


CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'ca-s{k}', [k]) for k in range(1, 7)), f'{S} .as-elev{{animation:none}}',
    loop('ca-walk', lambda t: f'transform:translateX({walk(t):.0f}px)', .7, 11, 60), ''.join(loop(f'ca-t{i}', seen(a), .92, 11, 60) for i, a in enumerate((.2, .4, .62, .86))),
    loop('ca-now', lambda t: f'transform:translateX({now(t):.0f}px)', .27, 11, 40), loop('ca-dock', lambda t: f'opacity:{1 - small(t)}', .27, 11, 80), loop('ca-lamp', lambda t: f'opacity:{small(t)}', .27, 11, 80),
    loop('ca-skin', lambda t: f'transform:translateY({-330 * lift(t):.0f}px)', .7, 11, 50), loop('ca-seat', lambda t: f'transform:translateY({-148 * seats(t):.0f}px)', .7, 11, 50), loop('ca-look', seen(.46, .84), .7, 11, 50),
    loop('ca-px', lambda t: f'transform:translateX({px(t):.0f}px)', .5, 11, 60), loop('ca-near', lambda t: f'opacity:{over(t):.2f}', .5, 11, 80), loop('ca-far', lambda t: f'opacity:{1 - .85 * over(t):.2f}', .5, 11, 80),
    loop('ca-dn', down(BACK), .3, 1.6, 40), loop('ca-up', up(BACK), .8, 1.6, 40), loop('ca-dc', down(CY), .1, 1.6, 40), loop('ca-uc', up(CY), .75, 1.6, 40),
    loop('ca-m0', go(((158, 170), (170, 262), (300, 250)), .04, .28), .18, 11, 60), ''.join(loop(f'ca-m{i + 1}', go(p, .36, .58), .48, 11, 60) for i, p in enumerate(PATHS)),
    ''.join(loop(f'ca-f{i}', seen(.6 + .05 * i), .92, 11, 60) for i in range(6)),
    loop('ca-eng', engine_way, .4, 9, 60), f'{S} .ca-hot{{animation:ca-hot 1.1s ease-in-out infinite alternate}}@keyframes ca-hot{{from{{fill:{ORANGE}}}to{{fill:{YELLOW}}}}}',
    loop('ca-scrap', lambda t: f'transform:translateY({-26 + 70 * t * t:.0f}px);opacity:{clamp(t / .1) * clamp((.92 - t) / .1):.2f}', .5, 2.1, 20),
])

ENTRY = """{ id: 'care', cls: 'an-care', ms: 11000, words: ['inspection', 'maintenance-check', 'corrosion', 'ultrasonic-testing', 'airworthiness', 'metal-fatigue'], title: t('Looked after for life'), steps: [
      [t('Before every flight'), t('Somebody walks all the way around the aircraft and looks at the tyres, the wings and the engines, and for leaks. Anything that is wrong is written down and dealt with before the aircraft leaves.')],
      [t('Small and large checks'), t('Every few hundred flight hours there is a small check, often at night. Every two years or so the aircraft goes into a hangar for days or weeks. Hours, flights and time decide when a check is due.')],
      [t('Opened up'), t('After some years comes the largest check. Seats, panels and floors come out, so that people can look at places nobody normally sees. They search for cracks and for corrosion.')],
      [t('Seeing inside metal'), t('A probe sends sound into the metal. It comes back from the far side as an echo. If an echo comes back too early, something is hidden inside, perhaps a crack. Nothing has to be cut open.')],
      [t('Learning together'), t('If a dangerous fault turns up in one aircraft, the maker and the authority warn everyone who flies that type. They say what must be checked or changed, and by when.')],
      [t('And at the end'), t('Passenger aircraft usually retire after about 25 years. Engines and other good parts can fly on in other aircraft, once they have been checked. Most of the metal is melted and used again.')]] },"""

LABELS = ("ca_list: t('The list'), ca_every: t('Before every flight'), "
          "ca_years: t('The years go by'), ca_small: t('Many small checks'), ca_large: t('A few large ones'), "
          "ca_seats: t('Seats come out'), ca_skin: t('Panels are taken off'), ca_hidden: t('A hidden crack'), "
          "ca_metal: t('Metal, cut open'), ca_crack: t('Crack'), ca_screen: t('What the screen shows'), ca_early: t('Too early!'), ca_probe: t('The probe sends sound'), "
          "ca_found: t('A fault is found'), ca_maker: t('Maker and authority'), ca_all: t('All aircraft of that type are checked'), "
          "ca_old: t('After about 25 years'), ca_fly: t('The engine flies on'), ca_melt: t('Melted'), ca_new: t('New metal')")

TERMS = [
    ('inspection', 'Airport and safety', 'Inspection', 'Looking carefully at a part, with the eyes or with instruments, to see whether it is still good.', None, ['inspection', 'inspections']),
    ('maintenance-check', 'Airport and safety', 'Maintenance check', 'A fixed list of work on an aircraft. Small checks come often, large ones take weeks.', None, ['maintenance check', 'large check', 'small check']),
    ('corrosion', 'Airframe', 'Corrosion', 'Metal that is slowly eaten away by water, salt and air. On steel it is called rust; aluminium gets a white powder.', None, ['corrosion']),
    ('ultrasonic-testing', 'Airframe', 'Ultrasonic testing', 'Looking inside a part with sound that is too high to hear. An echo shows where something is hidden.', None, ['ultrasonic', 'ultrasound']),
    ('airworthiness', 'Airport and safety', 'Airworthiness', 'An aircraft is airworthy when it still matches its approved design and is safe to fly.', None, ['airworthiness', 'airworthy']),
]

DEEP = r"""{
      eqs: [
        ['d = v t / 2', t('Depth of the echo'), t('d equals v times t divided by 2'),
          t('The sound travels there and back, so only half of the time counts for the depth.')],
        ['N = n × 365 × Y', t('Flights in a life'), t('N equals n times 365 times Y'),
          t('Every flight fills the cabin with air once and empties it again. That is why flights are counted as well as hours.')]],
      sym: [['d', t('Depth'), 'mm'], ['v', t('Speed of sound in the metal'), 'm/s'], ['t', t('Time until the echo'), 'µs'], ['N', t('Flights in a life'), '–'], ['n', t('Flights a day'), '–'], ['Y', t('Years in service'), '–']],
      words: t('Sound needs smooth contact, so there is a thin layer of gel under the probe. It finds cracks that lie across its path best; one that points straight at the probe is easy to miss. That is why other methods are used as well: coloured liquid that creeps into cracks, magnetism for steel, electric currents near the surface, and X-rays. No single method finds everything.'),
      exH: t('Worked example: looking for a crack with sound'),
      ex: [t('In aluminium, sound travels at about 6,300 m/s, over 18 times as fast as in air.'),
        t('The plate is 25 mm thick. The echo from the far side comes back after 2 × 25 mm ÷ 6,300 m/s = 7.9 µs, or 7.9 millionths of a second.'),
        t('But another echo is there after only 4 µs. In that time the sound has travelled 25.2 mm, there and back.'),
        t('So something is hidden 12.6 mm below the surface, about halfway down.')],
      calc: { note: t('Speed of sound: about 6,300 m/s in aluminium, 6,100 in titanium and 5,900 in steel.'),
        inputs: [{ k: 'v', label: t('Speed of sound in the metal'), min: 2000, max: 7000, step: 50, val: 6300, unit: 'm/s' },
          { k: 't', label: t('Time until the echo'), min: 0.5, max: 20, step: 0.1, val: 4, unit: 'µs' },
          { k: 'n', label: t('Flights a day'), min: 1, max: 10, step: 1, val: 5, unit: '' },
          { k: 'y', label: t('Years in service'), min: 1, max: 40, step: 1, val: 25, unit: '' }],
        run: (x, U) => { const d = U.P.echo(x.v, x.t);
          return { rows: [[t('Depth of the echo'), U.nf(d, 1) + ' mm'], [t('Echo from a plate of 25 mm'), U.nf(50 / x.v * 1000, 1) + ' µs'], [t('Flights in a life'), U.nf(x.n * 365 * x.y)]],
            say: d > 25.3 ? t('Deeper than a plate of 25 mm.') : d > 24.6 ? t('In a plate of 25 mm this is simply the far side.') : t('In a plate of 25 mm something is hidden before the far side.') }; } },
      src: [[t('PolyU: Finding cracks without cutting'), 'https://www.polyu.edu.hk/aae/AAEVirtualLab/modules/health-monitoring-ndt/ndt.html', t('sound, electric currents and other methods')],
        [t('SKYbrary: The largest check'), 'https://skybrary.aero/articles/d-check-0', t('up to several weeks')],
        [t('EASA: What happens to old aircraft'), 'https://www.easa.europa.eu/en/light/topics/sustainability-end-life-phase-aircraft', t('25 to 30 years for passenger aircraft, parts and recycling')]] }"""

QUIZ = r"""[
  [t('What decides when an aircraft check is due?'), t('Hours, flights and time.'),
   [t('The weather.'), t('The number of passengers.'), t('The colour of the aircraft.')],
   t('An aircraft that flies a lot is checked more often.'), 2],
  [t('Why are seats, panels and floors taken out in the largest check?'), t('To look at hidden places.'),
   [t('To make the aircraft lighter.'), t('To sell them.'), t('To play music in the cabin.')],
   t('Cracks and corrosion often begin where nobody normally looks.'), 3],
  [t('What does an echo mean that comes back too early?'), t('Something is hidden in the metal.'),
   [t('The metal is too thick.'), t('The probe is cold.'), t('All is well.')],
   t('The sound turned back before it reached the far side.'), 4],
  [t('What happens when a dangerous fault is found in one aircraft?'), t('Everyone who flies that type is told.'),
   [t('It is kept secret.'), t('All aircraft are scrapped.'), t('Nothing.')],
   t('In this way one discovery makes thousands of flights safer.'), 5],
  [t('What happens to good parts of an old aircraft?'), t('They can fly on in other aircraft.'),
   [t('They are buried.'), t('They are thrown into the sea.'), t('They are given to passengers.')],
   t('They are checked first and must come with their papers.'), 6]]"""

if __name__ == '__main__':
    install('care', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
