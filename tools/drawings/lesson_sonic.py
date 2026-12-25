"""How it works: faster than sound (an-sonic). Sound spreading in rings (step 1), the rings at three speeds (2), the shock
waves round a fighter with the air drawn as dots (3), the sonic boom sweeping over the ground (4), wings inside and
outside the shock cone and the drag peak (5), and the afterburner and supercruise (6).

    python3 tools/drawings/lesson_sonic.py

Everything moves in the aircraft's own frame unless the ground is shown. Rings: a ring of radius r has its middle M x r
behind the aircraft, so one keyframe does every speed. Air dots: the same number per second before and after the shock,
closer together behind it. Without animation each drawing stands in a pose that shows its point.
"""
import math

from lessonkit import (N, SKIN, WING, SURF, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, GREY, sky, cloud, labels, step_css,
                       show_css, arrow, wrap_svg, install)
import fighter as f

FIELD, FIELD2 = '#B9CBA6', '#A3B98E'
PI = math.pi


def P(pts, fill, w=2.2, x=''):
    return '<path d="M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + f' Z" fill="{fill}" stroke="{N}" stroke-width="{w}" stroke-linejoin="round"{x}></path>'


def jet(s, x=0, y=0, w=2.6, inside=''):
    """The fighter from the side, wheels up, nose right; the tip of its nose at (x, y)."""
    return (f'<g transform="translate({x},{y}) scale({s}) translate(-952,-211)">'
            + P([(337, 174), (240, 101), (154, 101), (222, 177)], '#16303F', w) + f'<path d="M160,185 L128,190 V218 L160,223 Z" fill="{GREY}" stroke="{N}" stroke-width="{w}"></path>'
            + f'<path d="{f.FUS}" fill="{SKIN}" stroke="{N}" stroke-width="{w + .6}"></path><path d="M944,213 L900,209 L556,206 L152,206 V221 C180,232 220,242 300,246 L640,247 C760,247 870,236 944,213 Z" fill="#AEBBC3" fill-opacity=".65"></path>' + inside
            + P([(752, 207), (722, 210), (716, 247), (744, 246)], '#22323D', w * .7)
            + f'<path d="M816,177 C796,160 772,139 741,138 C730,137 720,138 713,139 L709,172 C750,176 790,178 816,177 Z" fill="#5E8CA8" stroke="{N}" stroke-width="{w}"></path>'
            + P([(556, 204), (384, 199), (305, 200), (274, 207), (384, 211)], WING, w) + P([(262, 206), (170, 202), (84, 202), (72, 207), (134, 212)], WING, w)
            + P([(345, 181), (248, 99), (160, 99), (230, 185)], FIN, w) + '</g>')


def rings(x, y, m, R, n, col, dur, w=2.6):
    """Rings of sound from a source at (x, y) moving right at Mach m, seen from the source; R is the largest radius."""
    return (f'<g transform="translate({x},{y})">' + ''.join(
        f'<circle class="sn-ring" r="{R}" style="--m:{-m * R:.0f}px;--p:{(i + .5) / n:.3f};animation-delay:{-(i + .5) / n * dur:.2f}s;animation-duration:{dur}s" fill="none" stroke="{col}" stroke-width="{w}" vector-effect="non-scaling-stroke"></circle>'
        for i in range(n)) + '</g>')


def man(x, y, c=BLUE, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-6,0 L-4,-24 H4 L6,0" stroke="{N}" stroke-width="6" fill="none" stroke-linecap="round"></path><rect x="-9" y="-50" width="18" height="30" rx="8" fill="{c}" stroke="{N}" stroke-width="2"></rect>'
            f'<circle cy="-60" r="9" fill="#E8C9A8" stroke="{N}" stroke-width="2"></circle></g>')


def card(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#FFFDF8" stroke="#C9BFA9" stroke-width="2"></rect>'


# ---------------------------------------------------------------- step 1: sound, and how fast it is
def sound():
    k = lambda v: 60 + v * .44  # km/h to x
    y = 372
    o = [f'<rect x="0" y="262" width="1000" height="178" fill="{FIELD}"></rect><rect x="0" y="306" width="1000" height="134" fill="#FFFDF8"></rect>',
         '<g clip-path="url(#sn-c1)">' + rings(250, 196, 0, 460, 7, BLUE, 5.6, 3) + '</g>',
         f'<path d="M250,262 V210" stroke="{N}" stroke-width="7"></path><path d="M226,180 h22 l34,-26 v84 l-34,-26 h-22 Z" fill="{ORANGE}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path>',
         man(640, 262), f'<path d="M625,196 q-10,6 0,14" stroke="{RUST}" stroke-width="3.4" fill="none" stroke-linecap="round"></path>',
         f'<path d="M60,{y} H968" stroke="{N}" stroke-width="4" stroke-linecap="round"></path>']
    for v, c in ((100, GREY), (850, BLUE), (1060, RUST), (1225, RUST), (1900, N)):
        o.append(f'<circle cx="{k(v):.0f}" cy="{y}" r="8" fill="{c}" stroke="{N}" stroke-width="2"></circle>')
    o.append(f'<path d="M{k(1060):.0f},{y} H{k(1225):.0f}" stroke="{RUST}" stroke-width="9" stroke-opacity=".5"></path>')
    return ''.join(o)


# ---------------------------------------------------------------- step 2: three speeds
def three():
    o = []
    for i, (m, x) in enumerate(((.5, 190), (1, 262), (2, 270))):
        x0 = 14 + i * 329
        o.append(f'<clipPath id="sn-p{i}"><rect x="{x0}" y="52" width="314" height="306" rx="12"></rect></clipPath>'
                 f'<rect x="{x0}" y="52" width="314" height="306" rx="12" fill="#DDEAF1" stroke="#8FB0C2" stroke-width="2"></rect><g clip-path="url(#sn-p{i})">')
        px, R = x0 + x, (150, 170, 150)[i]
        if m == 2:
            c = 280
            o.append(f'<path d="M{px},205 L{px - c},{205 - c * math.tan(PI / 6):.0f} V{205 + c * math.tan(PI / 6):.0f} Z" fill="#E9A26B" fill-opacity=".3"></path>')
        o.append(rings(px, 205, m, R, 6, BLUE, 4.8))
        if m == 1:
            o.append(f'<path d="M{px + 2},100 V310" stroke="{RUST}" stroke-width="6" stroke-linecap="round"></path>')
        if m == 2:
            o.append(f'<path d="M{px - c},{205 - c * math.tan(PI / 6):.0f} L{px},205 L{px - c},{205 + c * math.tan(PI / 6):.0f}" fill="none" stroke="{RUST}" stroke-width="5" stroke-linejoin="round"></path>')
        o.append(jet(.085, px, 205, 14) + '</g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 3: the shock wave close up
NX, NY, MU = 640, 196, math.radians(38)
TX = NX - 446


def shocked(x0, dy, sgn=1):
    return x0 - abs(dy) / math.tan(MU)


def dots():
    o = []
    for i in range(12):
        y = 18 + i * 37
        a, b, off = shocked(NX, y - NY), shocked(TX, y - NY), 0.0
        for x1, x2, gap, col in ((1010, a, 46, '#6D97AE'), (a, b, 31, RUST), (b, -10, 46, '#6D97AE')):
            x2 = max(x2, -10)
            if x1 <= x2:
                break
            o.append(f'<path class="sn-dot" d="M{x1:.1f},{y} H{x2:.1f}" style="--o:{off * gap:.1f}px;--g:{gap}px" stroke="{col}" stroke-width="7" stroke-dasharray="0 {gap}" stroke-linecap="round" fill="none"></path>')
            off = (off + (x1 - x2) / gap) % 1
    return ''.join(o)


def shock():
    o = [dots()]
    for x0, w in ((NX, 6), (TX, 5)):
        h1, h2 = NY + 30, 440 - NY + 30
        o.append(f'<path d="M{x0 - h1 / math.tan(MU):.0f},{-30} L{x0},{NY} L{x0 - h2 / math.tan(MU):.0f},470" fill="none" stroke="{N}" stroke-width="{w}" stroke-linejoin="round" stroke-opacity=".85"></path>')
    o.append(jet(.507, NX, NY, 4))
    for i, m in enumerate((1.2, 2)):
        x, mu = 706 + i * 146, math.asin(1 / m)
        o.append(card(x, 268, 134, 150))
        L = 92
        dx, dy = (L * math.cos(mu), L * math.sin(mu)) if m == 2 else (56 / math.tan(mu), 56)
        if m == 2:
            dx, dy = 92, 92 * math.tan(mu)
        o.append(f'<path d="M{x + 112 - dx:.0f},{330 - dy:.0f} L{x + 112},330 L{x + 112 - dx:.0f},{330 + dy:.0f}" fill="none" stroke="{RUST}" stroke-width="4" stroke-linejoin="round"></path>' + jet(.075, x + 112, 330, 14))
    return ''.join(o)


# ---------------------------------------------------------------- step 4: the boom on the ground
JY, GY, BMU = 176, 368, math.radians(33)
BDX = (GY - JY) / math.tan(BMU)
PEOPLE = (220, 500, 780)


def boom():
    tail = 143
    up = (JY + 20) / math.tan(BMU)
    o = [cloud(560, 60, .9), cloud(860, 96, .8), f'<rect x="0" y="{GY}" width="1000" height="{440 - GY}" fill="{FIELD}"></rect>',
         f'<g transform="translate(330,{GY})"><rect x="-34" y="-44" width="68" height="44" fill="#E9DFC8" stroke="{N}" stroke-width="2.4"></rect><path d="M-44,-42 L0,-76 L44,-42 Z" fill="{RUST}" stroke="{N}" stroke-width="2.4" stroke-linejoin="round"></path><rect x="-9" y="-26" width="18" height="26" fill="{FIN}"></rect></g>']
    for i, x in enumerate(PEOPLE):
        o.append(man(x, GY + 26, (BLUE, GREEN, ORANGE)[i]))
    o.append(f'<g class="sn-fly"><path d="M0,{JY} L{-BDX:.0f},{GY} H{-BDX - tail:.0f} L{-tail},{JY} Z" fill="#E07A3E" fill-opacity=".22"></path><path d="M{-up:.0f},-20 L0,{JY} L{-BDX:.0f},{GY}" fill="none" stroke="{RUST}" stroke-width="5" stroke-linejoin="round"></path>'
             f'<path d="M{-up - tail:.0f},-20 L{-tail},{JY} L{-BDX - tail:.0f},{GY}" fill="none" stroke="{RUST}" stroke-width="4" stroke-linejoin="round"></path>'
             f'<path d="M{-BDX - tail:.0f},{GY + 3} H{-BDX:.0f}" stroke="{RUST}" stroke-width="8" stroke-linecap="round"></path>{jet(.1625, 0, JY, 7)}</g>')
    for i, x in enumerate(PEOPLE):
        star = ''.join(f'<path d="M{x + 24 * math.cos(a):.0f},{GY - 36 + 24 * math.sin(a):.0f} L{x + 40 * math.cos(a):.0f},{GY - 36 + 40 * math.sin(a):.0f}" stroke="{RUST}" stroke-width="5" stroke-linecap="round"></path>' for a in (-2.9, -2.35, -1.57, -.8, -.25))
        o.append(f'<g class="sn-bang sn-b{i}">{star}</g>')
    o.append(card(20, 20, 262, 112) + f'<path d="M36,80 H266" stroke="#C9BFA9" stroke-width="2"></path><path d="M36,80 H92 V46 L200,114 V80 H266" fill="none" stroke="{RUST}" stroke-width="4" stroke-linejoin="round"></path>')
    return ''.join(o)


# ---------------------------------------------------------------- step 5: shapes, and the drag peak
def shapes():
    mu = math.asin(1 / 1.5)
    o = []
    for i, cx in enumerate((168, 502)):
        x0 = cx - 154
        o.append(f'<clipPath id="sn-q{i}"><rect x="{x0}" y="46" width="308" height="318" rx="12"></rect></clipPath><rect x="{x0}" y="46" width="308" height="318" rx="12" fill="#DDEAF1" stroke="#8FB0C2" stroke-width="2"></rect><g clip-path="url(#sn-q{i})">')
        t = 300 * math.tan(mu)
        o.append(f'<path d="M{cx},72 L{cx - t:.0f},372 H{cx + t:.0f} Z" fill="#E9A26B" fill-opacity=".28"></path>')
        if i == 0:
            for s in (-1, 1):
                o.append(P([(cx + s * 14, 150), (cx + s * 134, 154), (cx + s * 134, 196), (cx + s * 14, 206)], WING) + P([(cx + s * 7, 296), (cx + s * 54, 300), (cx + s * 54, 324), (cx + s * 7, 328)], WING))
                o.append(f'<path class="sn-hot" d="M{cx + s * 96},146 L{cx + s * 146},150" stroke="{RUST}" stroke-width="7" stroke-linecap="round"></path>')
            o.append(f'<path d="M{cx},72 C{cx + 24},80 {cx + 24},110 {cx + 22},150 C{cx + 20},230 {cx + 12},300 {cx + 4},338 H{cx - 4} C{cx - 12},300 {cx - 20},230 {cx - 22},150 C{cx - 24},110 {cx - 24},80 {cx},72 Z" fill="{SKIN}" stroke="{N}" stroke-width="2.6"></path><ellipse cx="{cx}" cy="136" rx="10" ry="22" fill="#5E8CA8" stroke="{N}" stroke-width="2"></ellipse>')
        else:
            k = .29
            Q = lambda pts, s=1: [(cx + s * z * k, 72 + (952 - x) * k) for x, z in pts]
            for s in (-1, 1):
                o.append(P(Q(f.STAB, s), WING) + P(Q(f.WINGP, s), WING))
            o.append(P(Q(f.HALF) + Q(f.HALF[::-1], -1), SKIN, 2.4))
            for s in (-1, 1):
                o.append(P(Q(f.FINP, s), FIN, 1.8))
            o.append(P(Q([(818, 0), (795, 20), (750, 23), (710, 21), (710, -21), (750, -23), (795, -20)]), '#5E8CA8', 1.8))
        o.append(f'<path d="M{cx - t:.0f},372 L{cx},72 L{cx + t:.0f},372" fill="none" stroke="{RUST}" stroke-width="4.5" stroke-linejoin="round"></path></g><path d="M{cx - 34},412 h68" stroke="{(GREY, RUST)[i]}" stroke-width="6" stroke-linecap="round"></path>')
    # drag coefficient against Mach number, a sketch: M 0.6 to 2 along x
    X = lambda m: 716 + (m - .6) * 182
    o.append(card(676, 46, 312, 318) + f'<path d="M716,80 V314 H976" fill="none" stroke="{N}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"></path><path d="M{X(1):.0f},96 V314" stroke="{GREY}" stroke-width="2" stroke-dasharray="6 6"></path>')
    for hi, lo, w, c, cls in ((186, 118, .07, GREY, ''), (92, 54, .06, RUST, '')):
        pts = []
        for j in range(57):
            m = .6 + j * .025
            base = 30
            s = 1 / (1 + math.exp(-(m - .97) / .028))
            pts.append((X(m), 314 - base - s * ((hi - lo) * math.exp(-max(0, m - 1.06) / .42) + lo - base)))
        o.append(f'<path d="M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + f'" fill="none" stroke="{c}" stroke-width="5" stroke-linejoin="round"></path>')
    return ''.join(o)


# ---------------------------------------------------------------- step 6: afterburner and supercruise
def dial():
    A = lambda m: math.radians(210 - (m - .6) * 200)  # Mach 0.6 to 1.8, clockwise
    cx, cy = 868, 116
    o = [f'<circle cx="{cx}" cy="{cy}" r="92" fill="#22323D" stroke="{N}" stroke-width="5"></circle><circle cx="{cx}" cy="{cy}" r="82" fill="none" stroke="#46535C" stroke-width="2"></circle>']
    arc = [(cx + 74 * math.cos(A(1 + i * .1)), cy - 74 * math.sin(A(1 + i * .1))) for i in range(9)]
    o.append('<path d="M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in arc) + f'" fill="none" stroke="{ORANGE}" stroke-width="7"></path>')
    for i in range(7):
        m = .6 + i * .2
        a = A(m)
        o.append(f'<path d="M{cx + 68 * math.cos(a):.1f},{cy - 68 * math.sin(a):.1f} L{cx + 80 * math.cos(a):.1f},{cy - 80 * math.sin(a):.1f}" stroke="#F3F0E8" stroke-width="3.4"></path>')
    o.append(f'<text x="{cx + 52 * math.cos(A(1)):.0f}" y="{cy - 52 * math.sin(A(1)) + 7:.0f}" text-anchor="middle" class="sm sn-inv">1</text>')
    a = math.degrees(A(1.4))
    o.append(f'<g class="sn-needle" style="transform-origin:{cx}px {cy}px"><path d="M{cx - 12},{cy - 5} L{cx + 62},{cy} L{cx - 12},{cy + 5} Z" transform="rotate({-a:.1f} {cx} {cy})" fill="{ORANGE}"></path></g><circle cx="{cx}" cy="{cy}" r="9" fill="#F3F0E8"></circle>')
    return ''.join(o)


def power():
    nx, ny, s = 740, 250, .62
    ex = lambda x: nx + (x - 952) * s
    inside = (f'<path d="M250,186 H446 V224 H250 Z" fill="#9FB0BA" stroke="{N}" stroke-width="3"></path>' + ''.join(f'<path d="M{x},187 V223" stroke="{N}" stroke-width="3"></path>' for x in (266, 282, 300, 400, 416, 432))
              + f'<rect x="318" y="194" width="66" height="22" rx="8" fill="{YELLOW}" stroke="{ORANGE}" stroke-width="3"></rect><path d="M250,188 H152 V220 H250 Z" fill="#5B4636" stroke="{N}" stroke-width="3"></path><path class="sn-ab" d="M244,204 L150,190 V218 Z" fill="{ORANGE}"></path><path class="sn-ab" d="M236,196 v16 M224,196 v16" stroke="{YELLOW}" stroke-width="4"></path>')
    o = [''.join(f'<path class="sn-rush" style="animation-delay:{-i * .37:.2f}s;--i:{(i * 271) % 900}px" d="M0,{y} h{90 + 20 * (i % 3)}" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"></path>' for i, y in enumerate((40, 96, 150, 318, 352, 392, 420))),
         f'<g class="sn-cone"><path d="M{nx - 330},{-6} L{nx},{ny} L{nx - 250},446" fill="none" stroke="{RUST}" stroke-width="5" stroke-linejoin="round" stroke-opacity=".8"></path></g>']
    x0, y0 = ex(128), ny - 4
    o.append(f'<g class="sn-ab"><g class="sn-flick"><path d="M{x0},{y0 - 9} C{x0 - 70},{y0 - 15} {x0 - 130},{y0 - 5} {x0 - 196},{y0} C{x0 - 130},{y0 + 5} {x0 - 70},{y0 + 15} {x0},{y0 + 9} Z" fill="{ORANGE}" fill-opacity=".85"></path>'
             + ''.join(f'<ellipse cx="{x0 - 26 - 34 * i:.0f}" cy="{y0}" rx="{13 - 2 * i}" ry="{6 - i}" fill="#FFF3C4"></ellipse>' for i in range(4)) + '</g></g>')
    o.append(jet(s, nx, ny, 3.4, inside) + dial())
    return ''.join(o)


def svg():
    o = [sky(), '<clipPath id="sn-c1"><rect x="0" y="0" width="1000" height="262"></rect></clipPath>',
         f'<g class="sn-s1">{cloud(820, 70, 1.0)}{sound()}</g>', f'<g class="sn-s2">{three()}</g>', f'<g class="sn-s3">{shock()}</g>', f'<g class="sn-s4">{boom()}</g>', f'<g class="sn-s5">{shapes()}</g>', f'<g class="sn-s6">{power()}</g>']
    L = [(250, 44, 'middle', 1, .3, 'push'), (664, 190, 'start', 1, 1, 'hear'), (104, 348, 'middle', 1, 1.6, 'car'), (434, 348, 'middle', 1, 2, 'liner'), (562, 410, 'middle', 1, 2.4, 'sound'), (988, 348, 'end', 1, 3, 'jet'),
         (171, 34, 'middle', 2, .3, 'm05'), (500, 34, 'middle', 2, 1.2, 'm1'), (829, 34, 'middle', 2, 2.1, 'm2'), (171, 392, 'middle', 2, .6, 'ahead'), (500, 392, 'middle', 2, 1.5, 'pile'), (829, 392, 'middle', 2, 2.4, 'cone'),
         (986, 60, 'end', 3, .3, 'calm'), (300, 330, 'middle', 3, 1.1, 'dense'), (773, 404, 'middle', 3, 2, 'c12'), (919, 404, 'middle', 3, 2.4, 'c2'),
         (151, 38, 'middle', 4, .3, 'trace'), (104, 102, 'start', 4, 1, 'nose'), (252, 70, 'end', 4, 1.4, 'tail'), (976, 424, 'end', 4, 1.8, 'sweep'),
         (168, 34, 'middle', 5, .3, 'old'), (502, 34, 'middle', 5, 1, 'new'), (168, 394, 'middle', 5, .6, 'out'), (502, 394, 'middle', 5, 1.3, 'in'), (832, 70, 'middle', 5, 1.8, 'drag'), (789, 340, 'middle', 5, 2, 'x1'), (964, 340, 'end', 5, 2, 'x2'),
         (868, 164, 'middle', 6, .3, 'mach')]
    o.append(labels('sn', L, {k: 'sm' for k in ('car', 'liner', 'sound', 'jet', 'trace', 'nose', 'tail', 'c12', 'c2', 'x1', 'x2', 'drag', 'mach')} | {'mach': 'sm sn-inv'}, {'nose': 19, 'tail': 19}))
    o.append('<g class="sn-on">' + labels('sn', [(330, 396, 'middle', 6, .3, 'on')]) + '</g><g class="sn-off">' + labels('sn', [(330, 396, 'middle', 6, .3, 'off')]) + '</g>')
    return wrap_svg(''.join(o))


FLY0, FLY1 = -60, 1000 + BDX + 150


def bangs():
    out, span = '', FLY1 - FLY0
    for i, x in enumerate(PEOPLE):
        a, b = (x + BDX - FLY0) / span * 100, (x + BDX + 143 - FLY0) / span * 100
        out += (f'@keyframes sn-bang{i}{{0%,{a:.1f}%{{opacity:0}}{a + .4:.1f}%{{opacity:1}}{a + 4:.1f}%{{opacity:.1}}{b:.1f}%{{opacity:.1}}{b + .4:.1f}%{{opacity:1}}{b + 5:.1f}%,100%{{opacity:0}}}}{S} .sn-b{i}{{animation:sn-bang{i} 8s linear infinite}}')
    return out


S = '.an.an-sonic'
CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'sn-s{k}', [k]) for k in range(1, 7)),
    f'{S} .sn-ring{{transform:translateX(calc(var(--m)*var(--p))) scale(var(--p));animation:sn-ring 5s linear infinite}}@keyframes sn-ring{{from{{transform:translateX(0) scale(0);opacity:1}}70%{{opacity:.9}}to{{transform:translateX(var(--m)) scale(1);opacity:.1}}}}',
    f'{S} .sn-dot{{stroke-dashoffset:var(--o);animation:sn-dot .8s linear infinite}}@keyframes sn-dot{{from{{stroke-dashoffset:var(--o)}}to{{stroke-dashoffset:calc(var(--o) - var(--g))}}}}',
    f'{S} .sn-fly{{transform:translateX({PEOPLE[1] + BDX:.0f}px);animation:sn-fly 8s linear infinite}}@keyframes sn-fly{{from{{transform:translateX({FLY0}px)}}to{{transform:translateX({FLY1:.0f}px)}}}}',
    f'{S} .sn-bang{{opacity:0}}{S} .sn-b1{{opacity:1}}', bangs(),
    f'{S} .sn-hot{{animation:an-pulse .8s linear infinite}}',
    f'{S} .sn-inv{{fill:#F3F0E8;stroke:#22323D}}',
    f'{S} .sn-rush{{transform:translateX(var(--i));animation:sn-rush 1.5s linear infinite}}@keyframes sn-rush{{from{{transform:translateX(1040px)}}to{{transform:translateX(-160px)}}}}',
    f'{S} .sn-flick{{transform-box:fill-box;transform-origin:100% 50%;animation:sn-flick .16s linear infinite alternate}}@keyframes sn-flick{{to{{transform:scaleX(.9)}}}}',
    # one 10 s story: dry power at Mach 0.9, afterburner through Mach 1 to 1.5, then off and steady at Mach 1.4
    f'{S} .sn-ab,{S} .sn-on{{opacity:0;animation:sn-ab 10s linear infinite}}@keyframes sn-ab{{0%,8%{{opacity:0}}11%,58%{{opacity:1}}61%,100%{{opacity:0}}}}',
    f'{S} .sn-off{{animation:sn-off 10s linear infinite}}@keyframes sn-off{{0%,60%{{opacity:0}}64%,97%{{opacity:1}}100%{{opacity:0}}}}',
    f'{S} .sn-cone{{animation:sn-cone 10s linear infinite}}@keyframes sn-cone{{0%,24%{{opacity:0}}30%,97%{{opacity:1}}100%{{opacity:0}}}}',
    f'{S} .sn-needle{{transform-box:view-box;animation:sn-needle 10s ease-in-out infinite}}@keyframes sn-needle{{0%,10%{{transform:rotate(-100deg)}}56%{{transform:rotate(20deg)}}66%,97%{{transform:none}}100%{{transform:rotate(-100deg)}}}}',
    ''.join(f'{S}:not(.c{k}) .sn-s{k} *{{animation:none}}' for k in range(1, 7)),
])

ENTRY = """{ id: 'sonic', cls: 'an-sonic', ms: 10000, words: ['mach', 'supersonic', 'shock-wave', 'sonic-boom', 'afterburner', 'supercruise'], title: t('Faster than sound'), steps: [
      [t('Sound has a speed'), t('Sound is a small push that travels from air to air, like a ripple on a pond. Near the ground it covers about 1,225 km/h. High up the air is colder and sound is slower, about 1,060 km/h. That speed is called Mach 1.')],
      [t('Catching up with your own sound'), t('An aircraft sends its sound out in all directions. Below Mach 1 the sound runs ahead. At Mach 1 the aircraft keeps up with it and the pushes pile up at the nose. Above Mach 1 it leaves its sound behind, inside a cone.')],
      [t('The shock wave'), t('Faster than sound, nothing warns the air ahead. It is squeezed all at once, in a layer thinner than a hair: a shock wave. Behind it the air is denser, warmer and slower. The faster the aircraft, the narrower the cone.')],
      [t('The sonic boom'), t('The cone sweeps over the ground behind the aircraft. You see the jet pass in silence, and when the cone reaches you, you hear a bang, often a double one: from the nose and from the tail. It booms all the way, not only when it passes Mach 1.')],
      [t('A shape for speed'), t('Shock waves cost a lot of energy, so drag jumps close to Mach 1. Fast jets have a sharp nose, thin wings and swept edges, so that the wings stay inside the cone from the nose. A thick, straight wing makes strong shock waves of its own.')],
      [t('Power to get through'), t('Many jets light the afterburner to push through the high drag near Mach 1, and burn fuel several times as fast. A few have engines strong enough to stay supersonic without it. That is called supercruise.')]] },"""

LABELS = ("sn_push: t('Small pushes of air'), sn_hear: t('Heard a moment later'), sn_car: t('Car: 100 km/h'), sn_liner: t('Airliner: 850 km/h'), sn_sound: t('Sound: 1,060 km/h high up, 1,225 km/h near the ground'), sn_jet: t('Fast fighter: 1,900 km/h'), "
          "sn_m05: t('Mach 0.5'), sn_m1: t('Mach 1'), sn_m2: t('Mach 2'), sn_ahead: t('The sound runs ahead'), sn_pile: t('It piles up at the nose'), sn_cone: t('It stays inside a cone'), "
          "sn_calm: t('Undisturbed air'), sn_dense: t('Squeezed air'), sn_c12: t('Mach 1.2'), sn_c2: t('Mach 2'), "
          "sn_trace: t('Air pressure at your ear'), sn_nose: t('Bang!'), sn_tail: t('Bang!'), sn_sweep: t('The boom travels with the jet'), "
          "sn_old: t('Straight, thick wings'), sn_new: t('Thin, swept wings'), sn_out: t('Wing tips outside the cone'), sn_in: t('Wings inside the cone'), sn_drag: t('Drag coefficient'), sn_x1: t('Mach 1'), sn_x2: t('Mach 2'), "
          "sn_mach: t('Mach'), sn_on: t('Afterburner on: through Mach 1'), sn_off: t('Afterburner off: supercruise')")

TERMS = [
    ('shock-wave', 'Size and speed', 'Shock wave', 'A very thin layer in which air is suddenly squeezed, warmed and slowed down. It forms where something moves through the air faster than sound.', None, ['shock wave', 'shock waves']),
    ('sonic-boom', 'Size and speed', 'Sonic boom', 'The bang you hear when the shock waves of a supersonic aircraft pass over you. It follows the aircraft along its whole supersonic flight, and often sounds like two bangs close together.', None, ['sonic boom', 'boom']),
]

DEEP = r"""{
      eqs: [
        ['a = √(γ R T)', t('Speed of sound'), t('a equals the square root of gamma times R times T'),
          t('In air it depends only on the temperature, not on the pressure. γ is 1.4 and R is 287 J/(kg·K).')],
        ['M = V ÷ a', t('Mach number'), t('M equals V divided by a'),
          t('The same speed is a higher Mach number in cold air.')],
        ['sin μ = 1 ÷ M', t('Mach angle'), t('sine of mu equals one divided by M'),
          t('Half the opening of the cone for a very slender aircraft. Close to a real aircraft the shock wave is a little steeper.')],
        ['x = h √(M^2 − 1)', t('How far behind the aircraft the boom lands'), t('x equals h times the square root of M squared minus one'),
          t('Taken with the same speed of sound all the way down. In real air, which is warmer below, the path of the sound bends.')],
        ['T_0 = T (1 + 0.2 M^2)', t('Temperature where the air is stopped'), t('T zero equals T times one plus 0.2 M squared'),
          t('Air brought to rest at the nose heats up. Above about Mach 2.2 ordinary aluminium alloys get too warm to stay strong for long.')]],
      sym: [['a', t('Speed of sound'), 'm/s'], ['γ', t('Ratio of specific heats of air'), t('no unit')], ['R', t('Gas constant of air'), 'J/(kg·K)'], ['T', t('Temperature of the air'), 'K'], ['T_0', t('Temperature of the stopped air'), 'K'],
        ['M', t('Mach number'), t('no unit')], ['V', t('Airspeed'), 'm/s'], ['μ', t('Mach angle'), '°'], ['h', t('Height above the ground'), 'm'], ['x', t('Distance behind the aircraft'), 'm']],
      words: t('How wide the boom is: NASA gives a rule of thumb of about 1 mile of width on the ground for every 1,000 feet of height. A jet at 15 km therefore draws a strip about 80 km wide along its whole supersonic path. This is why flying supersonic over land has long been restricted, and why the airliners that flew at Mach 2 did it over the sea. NASA is now flying a long, thin test aircraft that is meant to turn the bang into a soft thump.'),
      exH: t('Worked example: a jet at Mach 1.8, 12 km up'),
      ex: [t('The air there is at 216.65 K (−56.5 °C), so sound travels at √(1.4 × 287 × 216.65) ≈ 295 m/s.'),
        t('Its speed is 1.8 × 295 ≈ 531 m/s, about 1,912 km/h.'),
        t('sin μ = 1 ÷ 1.8 = 0.556, so the Mach angle is about 33.7°.'),
        t('The boom lands 12 × √(1.8^2 − 1) ≈ 18 km behind the jet: you hear it about 34 seconds after the jet has passed overhead.'),
        t('Where the air is stopped it reaches 216.65 × 1.648 ≈ 357 K, about 84 °C, although it is −56.5 °C outside.')],
      calc: { note: t('Standard air. The delay is worked out with the speed of sound at the height of the aircraft all the way down. The values start at the worked example.'),
        inputs: [{ k: 'm', label: t('Mach number'), min: 1.05, max: 3, step: 0.05, val: 1.8, unit: 'x' },
          { k: 'h', label: t('Height'), min: 1000, max: 18000, step: 500, val: 12000, unit: 'm' }],
        run: (x, U) => { const r = U.P.sonic(x.m, x.h);
          return { rows: [[t('Speed of sound'), U.spd(r.a)], [t('Airspeed'), U.spd(r.v)], [t('Mach angle'), U.deg(r.mu)], [t('The boom lands behind the aircraft by'), U.km(r.x)], [t('Temperature where the air is stopped'), U.nf(r.t0 - 273.15) + ' °C']],
            say: tf(t('You hear the boom {s} seconds after the jet has passed overhead.'), { s: U.nf(r.t) }) }; } },
      src: [[t('NASA Glenn: Mach angle'), 'https://www.grc.nasa.gov/WWW/BGH/machang.html', t('the cone and its angle')],
        [t('NASA Glenn: Mach number'), 'https://www.grc.nasa.gov/WWW/BGH/mach.html', t('the speed of sound and temperature')],
        [t('NASA: Sonic booms (fact sheet FS-016)'), 'https://www.nasa.gov/centers/dryden/pdf/120274main_FS-016-DFRC.pdf', t('the double bang and the width of the boom')],
        [t('NASA: first supersonic flight of the X-59'), 'https://www.nasa.gov/aeronautics/x-59-first-supersonic-flight/', t('the quiet test aircraft')]] }"""

QUIZ = r"""[
  [t('A supersonic jet flies over you. When do you hear the boom?'), t('After it has passed.'),
   [t('Before it arrives.'), t('Exactly when it is overhead.'), t('Only when it lands.')],
   t('The jet is faster than its own sound. The cone trails behind it and reaches you later.'), 4],
  [t('Why does sound travel more slowly at cruising height?'), t('The air is colder there.'),
   [t('The aircraft are louder there.'), t('There is more wind.'), t('Clouds hold it back.')],
   t('In air, the speed of sound depends only on the temperature.'), 1],
  [t('What happens to the cone when the jet flies faster?'), t('It gets narrower.'),
   [t('It gets wider.'), t('It disappears.'), t('It turns round and points forward.')],
   t('At a higher Mach number the jet gets further ahead before the sound has spread.'), 3],
  [t('When does a supersonic jet make its boom?'), t('All the time it flies faster than sound.'),
   [t('Only at the moment it passes Mach 1.'), t('Only when the afterburner is lit.'), t('Only when it slows down.')],
   t('The cone travels along with the jet, so people all along its path hear the boom one after the other.'), 4],
  [t('Why do many jets light the afterburner near Mach 1?'), t('Drag jumps there, so they need extra thrust.'),
   [t('To warm the wings.'), t('To make less noise.'), t('To save fuel.')],
   t('Shock waves take a lot of energy. Once past the peak, some jets can carry on without the afterburner.'), 6]]"""

if __name__ == '__main__':
    install('sonic', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
