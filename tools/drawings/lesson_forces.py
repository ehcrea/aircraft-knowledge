"""How it works: the four forces (an-forces). A detailed airliner over a moving landscape, with the forces drawn at
its centre of gravity, engine and tail. Each step adds one picture beside it: 1 the cabin, hold and tanks opened, their
small weights gathering at one point; 2 a wing in slow and in fast air; 3 the engine throwing air back; 4 the four
forces drawn to scale; 5 and 6 the forces along the path as bars, which balance once part of the weight is counted.

    python3 tools/drawings/lesson_forces.py
"""
import math

from lessonkit import N, NAC, FIN, BLUE, RED, GREEN, ORANGE, YELLOW, sky, cloud, labels, keep, step_css, force, arrow, naca, airfoil_path, beads, beads_css, wrap_svg, install

CX, CY, K = 440, 226, .62               # centre of gravity: the plane turns about it; K the scale of the airliner
CLOUDS = [(60, 60, 1.6), (330, 120, 1.1), (560, 40, 1.4), (800, 110, 1.0), (140, 330, 1.3), (430, 400, 1.7), (700, 340, 1.2), (930, 420, 1.0),
          (260, 470, 1.2), (880, 20, 1.2), (20, 200, .9), (620, 500, 1.3), (950, 250, 1.1), (450, -40, 1.3)]
CUT, DARK, CARD = '#C3CDD4', '#33495A', '#F7F9F9'
SHIRT = ['#4F7C98', '#B7713F', '#5E8A6B', '#8A6A92', '#C09A3E', '#6C7E8C']
FACE = ['#E8B993', '#8C5B3C', '#F0CBA8', '#C48B62', '#6F4630', '#DDA77F']
UP, DOWN = 1.5, .4                      # thrust in the climb and in the descent, with the drag as 1


def P(d, fill='none', st=N, w=2.2, extra=''):
    return f'<path d="{d}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{w}"' if w else '') + f' {extra}></path>'


def Q(x, y, w, h, fill, rx=0, sw=2, st=N, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{sw}"' if sw else '') + f' {extra}></rect>'


def C(x, y, r, fill, sw=2, st=N, extra=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{sw}"' if sw else '') + f' {extra}></circle>'


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    return ('<defs>' + lin('fftube', 1, (0, '#6F8290'), (.28, '#F4F7F8'), (.55, '#C2CDD4'), (1, '#64798A')) + lin('ffbody', 1, (0, '#E3E8EA'), (.25, '#FFFFFF'), (.6, '#EEEDE7'), (1, '#A3B2BB'))
            + lin('ffwing', 1, (0, '#E8EDEF'), (1, '#93A5B0')) + lin('fffin', 0, (0, '#27506B'), (1, '#152F42')) + lin('ffroom', 1, (0, '#FFFDF6'), (1, '#E9E4D6')) + lin('ffland', 1, (0, '#B4C3A8'), (1, '#8FA386')) + lin('fffar', 1, (0, '#BFD0D3'), (1, '#AFC2BE')) + '</defs>')


def land():
    far = 'M0,404 C80,388 150,392 230,400 S380,380 470,392 S640,410 720,396 S900,384 1000,404 V520 H0 Z'
    near = 'M0,420 C120,410 220,424 340,418 S560,408 680,418 S880,426 1000,420 V520 H0 Z'
    fields = ''.join(P(d, c, w=0) for d, c in (('M60,424 L150,420 L190,436 L80,440 Z', '#C9C48C'), ('M230,424 L320,421 L344,436 L250,440 Z', '#9DB58B'), ('M470,418 L560,414 L600,430 L500,434 Z', '#D4C98F'), ('M640,420 L716,420 L760,436 L670,438 Z', '#86A17C'), ('M810,424 L900,425 L930,438 L840,440 Z', '#C2C795')))
    twice = lambda s: s + f'<g transform="translate(1000,0)">{s}</g>'
    return f'<g class="ff-far">{twice(P(far, "url(#fffar)", w=0))}</g><g class="ff-near">{twice(P(near, "url(#ffland)", w=0) + fields)}</g>'


def plane():
    """The airliner in its own coordinates, x 188 to 764, y 104 to 326; its centre of gravity is at (450, 240)."""
    win = ''.join(Q(x, 222, 8, 13, FIN, 4, 0) for x in range(342, 676, 16) if x not in (502, 518))
    door = ''.join(Q(x, 214, 15, 34, 'none', 3, 1.4, '#7F929F') for x in (314, 682)) + Q(506, 217, 12, 22, 'none', 3, 1.2, '#7F929F')
    fus = P('M202,212 C240,196 290,192 340,192 H660 C710,192 752,216 764,240 C760,262 716,278 660,280 H380 C310,278 240,240 202,224 Z', 'url(#ffbody)', w=3.2)
    stripe = P('M208,228 C300,262 330,262 380,262 H680 C720,262 744,256 760,246', st='#5F8FB2', w=3)
    # step 1: cabin, hold and wing tank opened
    seats = ''.join(P(f'M{x - 6},228 l3,16 h11', st=DARK, w=3) + P(f'M{x - 2},230 h6 l1,9 h7 v4 h-13 Z', SHIRT[i % 6], w=0) + C(x + 1, 224, 4.6, FACE[i * 5 % 6], .8) for i, x in enumerate(range(338, 672, 19)))
    bags = ''.join(Q(x, 256, w, 17, c, 2, 1.2) for x, w, c in ((386, 28, '#B98F5E'), (418, 24, '#7E98A8'), (446, 26, '#A9B7BF'), (572, 28, '#A9B7BF'), (604, 24, '#B98F5E'), (632, 28, '#7E98A8')))
    cut = P('M322,204 H672 Q690,206 700,216 L704,250 Q690,272 660,274 H384 Q340,270 318,254 Z', 'url(#ffroom)', w=2) + P('M320,250 H703', w=3.4) + P('M326,212 H690', st='#CBC6B8', w=5) + seats + bags
    tail = P('M236,206 L196,104 H236 L312,198 Z', 'url(#fffin)', w=2.8) + P('M214,110 L252,202', st='#5C7C92', w=1.8)
    wing = (P('M392,262 L352,264 L324,286 L334,289 L376,274 Z', '#B9C6CE', w=2) + P('M522,270 L388,252 L352,257 L374,268 L472,284 Z', 'url(#ffwing)', w=2.6) + P('M396,257 L376,267 M432,262 L420,275', st='#7F929F', w=1.6) + P('M352,257 L334,232 L342,232 L366,254 Z', 'url(#fffin)', w=1.8))
    tank = f'<g class="ff-cut">{P("M506,270 L398,256 L384,266 L470,280 Z", YELLOW, w=1.6)}</g>'
    e = 470
    eng = (P(f'M{e + 20},282 L{e + 34},266 H{e + 84} L{e + 78},284 Z', NAC, w=2) + P(f'M{e - 16},297 L{e + 18},290 V318 L{e - 16},311 Z', '#7F929F', w=1.8) + P(f'M{e + 88},282 H{e + 24} Q{e + 4},284 {e},290 V316 Q{e + 4},324 {e + 24},326 H{e + 88} Q{e + 100},303 {e + 88},282 Z', 'url(#ffbody)', w=2.6)
           + P(f'M{e + 78},283 Q{e + 90},303 {e + 78},325 H{e + 88} Q{e + 100},303 {e + 88},282 Z', '#8FA1AD', w=1.8) + P(f'M{e + 46},283 V325', st='#9FB0BA', w=1.6))
    front = P('M706,204 L740,221 L729,232 L698,223 Z', FIN, w=1.8) + P('M722,213 L714,227', st='#E3E8EA', w=2) + P('M196,222 L262,219 L246,231 L188,231 Z', 'url(#ffwing)', w=2)
    return f'<g transform="translate({CX},{CY}) scale({K}) translate(-450,-240)">{tail}{fus}{stripe}{door}{win}<g class="ff-cut">{cut}</g>{wing}{tank}{eng}{front}</g>'


# ---- the pictures beside the airliner
def speeds():
    """Step 2: the same wing in slow and in fast air; twice the speed gives four times the lift."""
    def wing(y, h, cls):
        af = naca(0, 0, 118, t=.12)
        ways = [f'M990,{y - 14} C930,{y - 16} 912,{y - 36} 876,{y - 34} S806,{y - 12} 760,{y - 4}', f'M990,{y + 16} C930,{y + 15} 860,{y + 18} 760,{y + 26}']
        lines = ''.join(P(d, st='#A9C6D6', w=1.8) + beads(d, cls) for d in ways)
        return lines + f'<g transform="translate(934,{y}) scale(-1,1) rotate(5)">{P(airfoil_path(af), "url(#ffwing)", w=2.2)}</g>' + f'<g class="ff-grow" style="transform-origin: 888px {y - 12}px">{force(888, y - 12, 888, y - 12 - h, BLUE)}</g>'
    return Q(764, 62, 222, 344, CARD, 14, 2.6) + P('M780,192 H970', st='#C9D3DA', w=1.8) + f'<clipPath id="ffsp"><rect x="766" y="64" width="218" height="340" rx="12"></rect></clipPath><g clip-path="url(#ffsp)">{wing(134, 27, "")}{wing(338, 108, "fast")}</g>'


def engine():
    """Step 3: an engine cut open; air drawn in at the front is thrown out faster at the back."""
    x, y, r = 872, 316, 106
    vanes = ''.join(P(f'M{a},{y - h} V{y - 12} M{a},{y + 12} V{y + h}', st=c, w=4) for a, h, c in ((x + 24, 27, '#7F929F'), (x + 13, 25, '#7F929F'), (x + 2, 23, '#7F929F'), (x - 38, 23, '#B5703F'), (x - 48, 25, '#B5703F')))
    inner = (Q(x - r, y - r, 2 * r, 2 * r, '#DCE8EE', 0, 0) + ''.join(P(d, 'url(#ffbody)', w=2.4) for d in (f'M{x + 74},{y - 62} Q{x + 66},{y - 76} {x + 40},{y - 76} H{x - 20} L{x - 50},{y - 62} L{x + 40},{y - 58} Z', f'M{x + 74},{y + 62} Q{x + 66},{y + 76} {x + 40},{y + 76} H{x - 20} L{x - 50},{y + 62} L{x + 40},{y + 58} Z'))
             + P(f'M{x + 34},{y - 34} H{x - 50} L{x - 72},{y - 22} V{y + 22} L{x - 50},{y + 34} H{x + 34} Z', DARK, w=2) + P(f'M{x + 26},{y - 34} L{x + 20},{y - 59} M{x + 26},{y + 34} L{x + 20},{y + 59}', st='#7F929F', w=6) + vanes + Q(x - 28, y - 24, 24, 11, ORANGE, 4, 1.4) + Q(x - 28, y + 13, 24, 11, ORANGE, 4, 1.4) + Q(x - 66, y - 7, 120, 14, 'url(#fftube)', 3, 1.8)
             + P(f'M{x - 62},{y - 14} L{x - 88},{y} L{x - 62},{y + 14} Z', 'url(#fftube)', w=1.8) + f'<g class="ff-fan" style="transform-origin: {x}px {y}px">' + P(f'M{x + 50},{y - 57} L{x + 60},{y} L{x + 50},{y + 57} L{x + 41},{y} Z', 'url(#fftube)', w=2) + '</g>' + P(f'M{x + 54},{y - 13} Q{x + 78},{y} {x + 54},{y + 13} Z', 'url(#ffbody)', w=2)
             + ''.join(beads(f'M{x + 108},{y + s * 40} H{x + 60}', '') + beads(f'M{x + 34},{y + s * 46} H{x - 108}', 'fast') for s in (-1, 1)) + ''.join(arrow(x - 72, y + s * 46, x - 98, y + s * 46, color=BLUE, w=5, head=13) for s in (-1, 1)))
    return P(f'M486,286 L{x - 90},{y + 56}', w=1.6, extra='stroke-dasharray="6 5"') + f'<clipPath id="ffen"><circle cx="{x}" cy="{y}" r="{r}"></circle></clipPath><g clip-path="url(#ffen)">{inner}</g>' + C(x, y, r, 'none', 4)


def wake():
    """Step 3: air rubbing along the skin and swirling behind the tail."""
    rub = ''.join(f'<path class="flow" d="{d}" stroke="#5E93B4" stroke-width="2.6" fill="none"></path>' for d in ('M650,206 C625,192 600,185 570,185 H372 C340,185 322,186 300,190', 'M420,262 C370,262 330,244 286,226'))
    curl = lambda x, y, s: P(f'M{x},{y} c-14,-12 -34,-4 -32,9 c2,11 19,11 19,1 c0,-6 -8,-7 -10,-2', st='#5E93B4', w=2.8, extra=f'transform="rotate(0)" stroke-linecap="round" opacity="{s}"')
    return rub + f'<g class="ff-curl">{curl(258, 158, .9)}{curl(208, 152, .7)}{curl(258, 238, .9)}{curl(206, 246, .7)}{curl(154, 240, .5)}</g>'


def scale():
    """Step 4: the four forces to scale, lift about 17 times the drag."""
    x, y, u = 872, 226, 7
    tri = lambda a, b, c: P(f'M{a} L{b} L{c} Z', '#000', w=0)
    def bar(dx, dy, col):
        n = 17 * u if dy else u
        ex, ey = x + dx * (n + 9), y + dy * (n + 9)
        if dy:
            return P(f'M{x},{y + dy * 9} V{ey - dy * 18}', st=col, w=9) + P(f'M{x - 13},{ey - dy * 20} H{x + 13} L{x},{ey} Z', col, w=0)
        return P(f'M{x + dx * 9},{y - 8} V{y + 8} L{ex},{y} Z', col, w=0)
    return Q(764, 72, 216, 308, CARD, 14, 2.6) + bar(0, -1, BLUE) + bar(0, 1, RED) + bar(1, 0, GREEN) + bar(-1, 0, ORANGE) + C(x, y, 8, '#FFFFFF', 2.2)


def bars(climb):
    """Steps 5 and 6: the forces along the path, forward on the upper bar and backward on the lower."""
    x, y, u = 782, 206, 112
    T = UP if climb else DOWN
    row = lambda y0, parts: ''.join(Q(round(x + a * u, 1), y0, round(w * u, 1), 30, c, 4, 2) for a, w, c in parts)
    top, low = ([(0, T, GREEN)], [(0, 1, ORANGE), (1, T - 1, RED)]) if climb else ([(0, T, GREEN), (T, 1 - T, RED)], [(0, 1, ORANGE)])
    full, mid = max(T, 1), (1 + (T - 1) / 2) if climb else (T + (1 - T) / 2)
    lead = P(f'M{x + mid * u:.0f},{y + 78} V{y + 118}', w=1.8) if climb else P(f'M{x + mid * u:.0f},{y} V{y - 40}', w=1.8)
    return Q(764, y - 26, 216, 130, CARD, 14, 2.6) + row(y, top) + row(y + 46, low) + P(f'M{x + full * u:.0f},{y - 12} V{y + 90}', w=1.8, extra='stroke-dasharray="5 4"') + lead


def svg():
    tile = ''.join(cloud(x + off, y, s) for off in (-1000, 0, 1000, 2000) for x, y, s in CLOUDS)
    tx, ty, dx, dy = 514, 265, 276, 218
    small = ''.join(f'<g class="ff-small" style="--x: {CX - x}px; animation-delay: {-i % 3 * .16:.2f}s">{arrow(x, y, x, y + 30, color=RED, w=4.6, head=11)}</g>' for i, (x, y) in enumerate(((306, 246), (344, 254), (382, 262), (560, 256), (596, 254), (630, 246))))
    o = [sky(), defs(), f'<g class="ff-sky"><g class="ff-move">{tile}</g></g>', f'<g class="ff-land">{land()}</g>',
         f'<g class="ff-plane"><g class="ff-s3">{wake()}</g>', plane(),
         f'<g class="k2"><g class="ff-lift">{force(CX, CY - 10, CX, 66, BLUE)}</g></g>',
         f'<g class="k3"><g class="ff-thrust">{force(tx, ty, tx + 150, ty, GREEN)}</g>{force(dx, dy, dx - 150, dy, ORANGE)}</g>',
         f'<g class="ff-s5">{force(dx + 26, dy + 34, dx + 26 - 75, dy + 34, RED)}</g><g class="ff-s6">{force(646, 228, 736, 228, RED)}</g>',
         keep('ff', CX + 18, 108, 'start', 2, 'lift'), keep('ff', 560, 298, 'start', 3, 'thrust'), keep('ff', 88, 202, 'start', 3, 'drag'), '</g>',
         f'<g class="ff-s1">{small}</g>',
         f'<g class="k1">{force(CX, CY + 14, CX, 386, RED)}{C(CX, CY, 9, "#FFFFFF", 2.4)}<path d="M{CX},{CY - 9} A9,9 0 0 1 {CX + 9},{CY} H{CX} Z M{CX},{CY + 9} A9,9 0 0 1 {CX - 9},{CY} H{CX} Z" fill="{N}"></path></g>',
         keep('ff', CX + 18, 376, 'start', 1, 'weight'),
         f'<g class="ff-s2">{speeds()}</g><g class="ff-s3">{engine()}</g><g class="ff-s4">{scale()}</g><g class="ff-s5">{bars(True)}</g><g class="ff-s6">{bars(False)}</g>']
    o.append(P(f'M{CX},{CY - 10} V152', w=1.8, extra='class="ff-s1"'))
    L = [(CX, 142, 'middle', 1, 1.4, 'cg'), (875, 182, 'middle', 2, .6, 'slow'), (875, 394, 'middle', 2, 1.2, 'fast'), (440, 34, 'middle', 4, .6, 'bal'), (990, 60, 'end', 4, 1.2, 'scale'),
         (440, 34, 'middle', 5, 1.6, 'climb'), (872, 344, 'middle', 5, 2, 'part'), (440, 34, 'middle', 6, 1.6, 'desc'), (872, 158, 'middle', 6, 2, 'part')]
    o.append(labels('ff', L))
    return wrap_svg(''.join(o))


S = '.an.an-forces'
VB = 'transform-box:view-box;'
show = lambda cls, steps: f'{S} .{cls}{{opacity:0;visibility:hidden;transition:opacity .7s,visibility .7s}}' + ','.join(f'{S}.c{k} .{cls}' for k in steps) + '{opacity:1;visibility:visible}'
CSS = ''.join([
    step_css(S, 6), beads_css(S), show('ff-cut', [1]), *(show(f'ff-s{k}', [k]) for k in range(1, 7)),
    f'{S} .ff-sky,{S} .ff-plane,{S} .ff-thrust,{S} .ff-land{{{VB}transition:transform 1.8s ease-in-out}}',
    f'{S} .ff-sky,{S} .ff-plane{{transform-origin:{CX}px {CY}px}}{S} .ff-thrust{{transform-origin:514px 265px}}',
    f'{S} .ff-move{{animation:ff-move 9s linear infinite}}{S} .ff-far{{animation:ff-move 60s linear infinite}}{S} .ff-near{{animation:ff-move 30s linear infinite}}@keyframes ff-move{{to{{transform:translateX(-1000px)}}}}',
    # step 1: the small weights gather at the centre of gravity
    f'{S} .ff-small{{animation:ff-small 3.6s ease-in-out infinite}}@keyframes ff-small{{0%{{transform:none;opacity:0}}12%,40%{{transform:none;opacity:1}}80%{{transform:translateX(var(--x));opacity:.9}}90%,100%{{transform:translateX(var(--x));opacity:0}}}}',
    # step 2: lift grows with the speed
    f'{S} .ff-lift{{{VB}transform-origin:{CX}px {CY - 10}px}}{S}.c2 .ff-lift{{animation:ff-lift 2.6s ease-in both}}@keyframes ff-lift{{from{{transform:scaleY(.1)}}to{{transform:none}}}}',
    f'{S} .ff-grow{{{VB}}}{S}.c2 .ff-grow{{animation:ff-grow 2.4s ease-in-out infinite alternate}}@keyframes ff-grow{{from{{transform:scaleY(.94)}}to{{transform:scaleY(1.04)}}}}',
    f'{S} .ff-fan{{{VB}animation:ff-fan .3s ease-in-out infinite alternate}}@keyframes ff-fan{{to{{transform:scaleY(.5)}}}}',
    f'{S} .ff-curl{{animation:ff-curl 1.6s ease-in-out infinite alternate}}@keyframes ff-curl{{from{{transform:translate(6px,-2px)}}to{{transform:translate(-8px,3px)}}}}',
    # climb: more thrust, nose up, the land sinks away; descent: less thrust, nose down, the land comes closer
    f'{S}.r5 .ff-plane,{S}.r5 .ff-sky{{transform:rotate(-8deg)}}{S}.r5 .ff-thrust{{transform:scaleX({UP})}}{S}.r5 .ff-land{{transform:translateY(34px)}}',
    f'{S}.r6 .ff-plane,{S}.r6 .ff-sky{{transform:rotate(5deg)}}{S}.r6 .ff-thrust{{transform:scaleX({DOWN})}}{S}.r6 .ff-land{{transform:translateY(-16px)}}',
])

ENTRY = """{ id: 'forces', cls: 'an-forces', ms: 9000, words: ['lift', 'drag', 'thrust', 'centre-of-gravity'], title: t('The four forces'), steps: [
      [t('Weight'), t('Gravity pulls the aircraft down. Its whole weight, passengers, cargo and fuel included, can be thought of as acting at one point: the centre of gravity.')],
      [t('Lift'), t('The wings make lift, pushing up against the weight. The faster the aircraft flies, the more lift its wings make: at the same angle, twice the speed gives four times the lift.')],
      [t('Thrust and drag'), t('The engines make thrust, pulling the aircraft forward. The air rubbing and pushing against it makes drag, holding it back.')],
      [t('In balance'), t('In steady cruise the forces balance: lift equals weight and thrust equals drag. The aircraft keeps the same speed and height, even at more than 800 km/h. The two pairs are far from equal, though: lift is about 17 times the drag.')],
      [t('Climbing'), t('To climb, the pilots add thrust and raise the nose. The extra thrust is what carries the aircraft upwards, so a climb needs a lot more fuel than cruise.')],
      [t('Descending'), t('To descend, the pilots bring the thrust back, often to idle, and lower the nose a little. Weight now helps pull the aircraft forward and down, a long and gentle glide towards the airport.')]] },"""

LABELS = ("ff_weight: t('Weight'), ff_lift: t('Lift'), ff_thrust: t('Thrust'), ff_drag: t('Drag'), ff_cg: t('Centre of gravity'), "
          "ff_slow: t('Slower air'), ff_fast: t('Faster air'), ff_scale: t('Drawn to scale'), ff_part: t('Part of the weight'), ff_bal: t('Lift = weight, thrust = drag: steady flight'), ff_climb: t('More thrust, nose up: climbing'), "
          "ff_desc: t('Less thrust, nose down: descending')")

TERMS = [
    ('centre-of-gravity', 'Airframe', 'Centre of gravity', 'The point where all of the aircraft\'s weight can be thought to act. It has to stay within set limits, so passengers, cargo and fuel are loaded with care: too far forward or back and the aircraft gets hard to control.', None, ['centre of gravity', 'center of gravity']),
]

DEEP = r"""{
      eqs: [
        ['L = W,  T = D', t('Steady flight'), t('L equals W, and T equals D'),
          t('In steady, level flight nothing speeds up or slows down: lift balances the weight and thrust balances the drag.')],
        ['sin γ = (T − D) ÷ W', t('Climbing'), t('sine gamma equals T minus D, divided by W'),
          t('Thrust left over after the drag is what lifts the weight up a slope. The rate of climb is then V sin γ: speed times the steepness of the path.')],
        ['D = ½ ρ V^2 S C_D', t('The drag equation'), t('D equals one half times rho times V squared times S times C D'),
          t('The same form as the lift equation, with the drag coefficient in place of the lift coefficient.')],
        ['C_D = C_{D0} + C_{L}^2 ÷ (π e AR)', t('The drag polar'), t('C D equals C D zero plus C L squared divided by pi times e times A R'),
          t('Drag has two parts: zero-lift drag from skin friction and shape, and induced drag, the price of making lift. Long, slender wings (a high aspect ratio) make less induced drag.')],
        ['(L/D)_{max} = 1 ÷ (2 √(C_{D0} k))', t('The best lift-to-drag ratio'), t('L over D max equals one divided by two times the square root of C D zero times k'),
          t('Here k = 1 ÷ (π e AR). The best ratio comes where the two kinds of drag are equal, which happens at one particular lift coefficient: the square root of the zero-lift drag coefficient divided by k.')]],
      sym: [['T', t('Thrust'), 'N'], ['D', t('Drag'), 'N'], ['W', t('Weight: mass × g'), 'N'], ['γ', t('Flight-path angle: how steeply the aircraft climbs'), 'rad'],
        ['C_D', t('Drag coefficient'), '–'], ['C_{D0}', t('Zero-lift drag coefficient'), '–'], ['e', t('Oswald efficiency factor: how close the wing comes to the ideal lift distribution'), '–'],
        ['AR', t('Aspect ratio: span squared divided by wing area'), '–'], ['k', t('Induced drag factor, 1 ÷ (π e AR)'), '–']],
      exH: t('Worked example: the same airliner in cruise and in the climb'),
      ex: [t('In cruise the wing works at C_L ≈ 0.58 (the lift lesson). Typical figures for this size of aircraft are C_{D0} ≈ 0.020, e ≈ 0.8 and AR ≈ 9.5, so k = 1 ÷ (π × 0.8 × 9.5) ≈ 0.042.'),
        t('The drag coefficient is C_D ≈ 0.020 + 0.042 × 0.58² ≈ 0.020 + 0.014 = 0.034, so L/D = 0.58 ÷ 0.034 ≈ 17: each newton of thrust holds up 17 newtons of weight.'),
        t('The best possible ratio is 1 ÷ (2 √(0.020 × 0.042)) ≈ 17.3, at C_L ≈ 0.69: the cruise is close to it.'),
        t('Just after take-off, at 70 t, W ≈ 687 kN. With the flaps out, L/D is about 10, so the drag is about 69 kN. The engines give about 200 kN of thrust (typical figures, not the data of a particular aircraft).'),
        t('Then sin γ = (200 − 69) ÷ 687 ≈ 0.19, so γ ≈ 11°. At 160 kt (82 m/s) the rate of climb is 82 × 0.19 ≈ 15.7 m/s, about 3 100 ft/min.')],
      calc: { note: t('Change the thrust, the weight or the lift-to-drag ratio and see how steeply the aircraft can climb. The values start at the worked example.'),
        inputs: [{ k: 'm', label: t('Mass'), min: 1, max: 600, step: 1, val: 70, unit: 't' }, { k: 't', label: t('Thrust'), min: 0, max: 1500, step: 5, val: 200, unit: 'kN' },
          { k: 'ld', label: t('Lift-to-drag ratio'), min: 4, max: 25, step: 0.5, val: 10, unit: 'ld' }, { k: 'v', label: t('Speed'), min: 60, max: 350, step: 1, val: 160, unit: 'kt' }],
        run: (x, U) => { const W = x.m * 1000 * U.P.g, D = W / x.ld, T = x.t * 1000, ga = U.P.climb(T, D, W), v = x.v * 1.852 / 3.6, gr = Math.tan(ga);
          return { rows: [[t('Weight'), U.kN(W)], [t('Drag'), U.kN(D)], [t('Climb angle'), U.deg(ga)], [t('Climb gradient'), U.pct(gr)], [t('Rate of climb'), U.mss(v * Math.sin(ga))]],
            warn: T < D * 0.995 || (T > D && gr < 0.024),
            say: T < D * 0.995 ? t('Thrust is less than the drag: the aircraft cannot hold its height and has to descend.')
              : T <= D * 1.005 ? t('Thrust equals the drag: the aircraft holds its height but cannot climb.')
              : gr < 0.024 ? t('Below 2.4%: the least climb gradient a twin-engined airliner must still reach with one engine failed.')
              : t('Thrust is more than the drag: the spare thrust carries the aircraft up the slope.') }; } },
      src: [[t('NASA Glenn Research Center: Four Forces on an Airplane'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/four-forces-on-an-airplane/'],
        [t('NASA Glenn Research Center: The Drag Equation'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/drag-equation/'],
        [t('NASA Glenn Research Center: Induced Drag Coefficient'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/induced-drag-coefficient/'],
        [t('NASA Glenn Research Center: Lift to Drag Ratio'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/lift-to-drag-ratio/'],
        [t('FAA: Pilot’s Handbook of Aeronautical Knowledge (FAA-H-8083-25)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/phak', t('chapter 5, Aerodynamics of Flight')],
        [t('EASA CS-25 and FAA 14 CFR Part 25, section 25.121'), '', t('the climb an airliner must reach with one engine failed')],
        [t('J. D. Anderson: Introduction to Flight (McGraw-Hill)'), '', t('the chapter on airplane performance')]] }"""


QUIZ = r"""[
  [t('In steady, level cruise, how big is the thrust?'), t('The same as the drag.'),
   [t('Much bigger than the drag, or the aircraft would slow down.'), t('The same as the weight.'), t('Zero, because the aircraft glides.')],
   t('When the speed does not change, the forces balance: thrust equals drag and lift equals weight.'), 4],
  [t('In a steady climb, which is true?'), t('The thrust is bigger than the drag, and the extra carries the weight up the slope.'),
   [t('The lift is much bigger than the weight.'), t('The thrust equals the drag.'), t('The weight gets smaller.')],
   t('The climb angle comes from the spare thrust: sin γ = (T − D) ÷ W. The lift is in fact a little less than the weight.'), 5],
  [t('Where does an aircraft’s weight act?'), t('At its centre of gravity.'),
   [t('At the wings.'), t('At the landing gear.'), t('Everywhere evenly, so it has no single point.')],
   t('That is why the load is checked before every flight: the centre of gravity must stay within limits.'), 1],
  [t('What happens to the drag as an aircraft flies faster?'), t('Friction drag rises but the drag of making lift falls, so there is a best speed.'),
   [t('It always falls.'), t('It stays the same.'), t('It only depends on the engines.')],
   t('Added together they make a curve with a lowest point: the speed of the best lift-to-drag ratio.'), 3],
  [t('In a steady descent with the engines at idle, what pulls the aircraft forward?'), t('Part of its own weight, along the downward slope.'),
   [t('Nothing, so it slows down all the time.'), t('The lift.'), t('The wind.')],
   t('Like a ball rolling down a gentle hill, the weight makes up for the drag.'), 6]]"""

if __name__ == '__main__':
    install('forces', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
