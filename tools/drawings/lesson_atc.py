"""How it works: air traffic control (an-atc). The chain of controllers along a flight (step 1), ground and tower at the
airport (2), an instruction and its read-back (3), radar and transponder (4), the distances between aircraft (5) and the
line of aircraft for landing (6).

    python3 tools/drawings/lesson_atc.py

Moving aircraft follow functions of time turned into keyframes. The base transform is a pose that shows the point of the
step, for readers who have animations switched off. The callsigns are invented.
"""
import math

from lessonkit import (N, SKIN, WING, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, GREY, sky, cloud, labels, step_css, show_css,
                       side_plane, top_plane, wrap_svg, install)

S = '.an.an-atc'
FIELD, TAR = '#B9CBA6', '#7F8B92'


def ease(*pts):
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


def line(*pts):
    """The same with straight pieces."""
    def f(t):
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if t <= b:
                return u + (v - u) * max(0, t - a) / (b - a)
        return pts[-1][1]
    return f


tr = lambda x, y, a=0: f'transform:translate({x:.1f}px,{y:.1f}px) rotate({a:.1f}deg)'


def move(cls, f, rest, dur=10, n=50):
    """The keyframes and the resting pose of one moving group. f(t) gives the CSS at moment t (0 to 1)."""
    k = ''.join(f'{100 * i / n:.4g}%{{{f(i / n)}}}' for i in range(n + 1))
    return f'{S} .{cls}{{{f(rest)};animation:{cls} {dur}s linear infinite}}@keyframes {cls}{{{k}}}'


def box(x, y, w, h, fill='#FFFDF8', st='#C9BFA9', r=12, sw=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{st}" stroke-width="{sw}"></rect>'


def tower(x, y, s=1.0):
    """A control tower standing on (x, y), about 150 high."""
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-14,0 L-10,-92 H10 L14,0 Z" fill="#E9DFC8" stroke="{N}" stroke-width="2.6" stroke-linejoin="round"></path>'
            f'<path d="M-10,-92 L-24,-104 H24 L10,-92 Z" fill="{GREY}" stroke="{N}" stroke-width="2.4" stroke-linejoin="round"></path><path d="M-24,-104 L-32,-132 H32 L24,-104 Z" fill="#8FC1DA" stroke="{N}" stroke-width="2.6" stroke-linejoin="round"></path>'
            f'<path d="M-9,-104 L-12,-132 M9,-104 L12,-132" stroke="{N}" stroke-width="2"></path><rect x="-36" y="-140" width="72" height="9" rx="3" fill="{FIN}" stroke="{N}" stroke-width="2"></rect><path d="M0,-140 V-160" stroke="{N}" stroke-width="3"></path></g>')


# ---------------------------------------------------------------- step 1: the chain of controllers
ZONES = [('g1', 16, 132, GREEN), ('t1', 132, 226, ORANGE), ('a1', 226, 356, BLUE), ('c', 356, 644, FIN), ('a2', 644, 774, BLUE), ('t2', 774, 868, ORANGE), ('g2', 868, 984, GREEN)]
GY = 336
fx = line((0, 40), (.1, 122), (.9, 878), (1, 960))
fy1 = lambda x: ease((166, GY - 9), (390, 108), (610, 108), (834, GY - 9))(x)


def fly1(t):
    x = fx(t)
    return x, fy1(x), math.degrees(math.atan2(fy1(x + 2) - fy1(x - 2), 4))


def chain():
    o = [cloud(470, 190, 1.0), cloud(280, 74, .8)]
    for k, a, b, c in ZONES:
        o.append(f'<rect x="{a}" y="52" width="{b - a}" height="{GY - 52}" fill="{c}" fill-opacity=".1"></rect><rect class="at-z at-z-{k}" x="{a}" y="52" width="{b - a}" height="{GY - 52}" fill="{c}" fill-opacity=".34"></rect>')
    o.append(f'<rect x="0" y="{GY}" width="1000" height="{440 - GY}" fill="{FIELD}"></rect>')
    for k, a, b, c in ZONES:
        o.append(f'<rect x="{a + 3}" y="{GY + 8}" width="{b - a - 6}" height="9" rx="4" fill="{c}"></rect>')
    o.append('<path d="M' + ' L'.join(f'{x},{fy1(x):.1f}' for x in range(40, 961, 10)) + f'" fill="none" stroke="{N}" stroke-width="2.6" stroke-dasharray="3 9" stroke-linecap="round"></path>')
    o.append(tower(196, GY, .62) + tower(804, GY, .62))
    o.append(f'<g class="at-fly"><circle class="at-ring" r="46" fill="none" stroke="{RUST}" stroke-width="3"></circle><circle class="at-ring" style="animation-delay:-.8s" r="46" fill="none" stroke="{RUST}" stroke-width="3"></circle>{side_plane(s=.95)}</g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 2: ground and tower
def taxi(t):
    """Taxi, wait at the holding point, line up and take off: x, y, heading (0 is up)."""
    d = ease((0, 0), (.40, 600 + 25 * math.pi))(t)
    if t < .56:
        if d <= 600:
            return 800 - d, 226, -90
        a = (d - 600) / 50
        return 200 - 50 * math.sin(a), 276 - 50 * math.cos(a), -90 - math.degrees(a)
    d = ease((.56, 0), (.72, 28 + 25 * math.pi))(t)
    if t < .72:
        if d <= 28:
            return 150, 276 + d, -180
        a = (d - 28) / 50
        return 200 - 50 * math.cos(a), 304 + 50 * math.sin(a), -180 - math.degrees(a)
    return 200 + 900 * ((t - .72) / .28) ** 2, 354, -270


land = lambda t: -70 + 1180 * max(0, min(1, (t - .24) / .28))


def airfield():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{FIELD}"></rect><rect x="560" y="0" width="440" height="200" fill="#C9D0D2"></rect>',
         f'<path d="M1000,200 H200 Q124,200 124,276 V328 H176 V276 Q176,252 200,252 H1000 Z" fill="#B4BDC1"></path><path d="M1000,200 H200 Q124,200 124,276 V312 H176 V276 Q176,252 200,252 H1000 Z M560,0 H1000 V200 H560 Z" fill="{GREEN}" fill-opacity=".2"></path>',
         f'<path d="M1000,226 H200 Q150,226 150,276 V304" fill="none" stroke="{YELLOW}" stroke-width="3"></path>',
         f'<rect x="0" y="328" width="1000" height="54" fill="#6F7C84"></rect><rect x="0" y="328" width="1000" height="54" fill="{ORANGE}" fill-opacity=".28"></rect><path d="M0,332 H1000 M0,378 H1000" stroke="#FFFFFF" stroke-width="2.4"></path><path d="M220,355 H1000" stroke="#FFFFFF" stroke-width="4" stroke-dasharray="34 24"></path>'
         + '<path d="' + ' '.join(f'M40,{y} H100' for y in (338, 345, 352, 359, 366, 373)) + '" stroke="#FFFFFF" stroke-width="3.4"></path>',
         f'<rect x="590" y="-10" width="420" height="72" rx="4" fill="#DDE4E7" stroke="{N}" stroke-width="2.6"></rect><path d="M600,46 H1000" stroke="#9CC3D8" stroke-width="10"></path>']
    for x in (650, 740, 920):
        o.append(f'<path d="M{x - 26},62 V96 L{x - 8},104" stroke="#9FB0BA" stroke-width="11" fill="none"></path><g transform="translate({x},118)">{top_plane(s=1.0)}</g>')
    o.append(tower(474, 186, 1.0))
    o.append(f'<path class="at-stop" d="M122,314 H178" stroke="#C8321F" stroke-width="7" stroke-linecap="round"></path><path class="at-go" d="M122,314 H178" stroke="#2E9E57" stroke-width="7" stroke-linecap="round"></path>')
    o.append(f'<g class="at-land">{top_plane(s=1.0)}</g><g class="at-taxi">{top_plane("#FFE9B8", 1.0)}</g>')
    for y, c in ((24, GREEN), (72, ORANGE)):
        o.append(box(20, y, 330, 40) + f'<rect x="30" y="{y + 10}" width="20" height="20" rx="4" fill="{c}"></rect>')
    return ''.join(o)


# ---------------------------------------------------------------- step 3: say it, say it back
def head(x, y, shirt, face):
    """A person with a headset from the side; face 1 looks right, -1 left."""
    return (f'<g transform="translate({x},{y}) scale({face},1)"><path d="M-44,84 C-44,40 -26,30 0,30 C26,30 40,42 42,84 Z" fill="{shirt}" stroke="{N}" stroke-width="3"></path><rect x="-10" y="16" width="20" height="22" fill="#E2BD98" stroke="{N}" stroke-width="2.4"></rect>'
            f'<circle r="27" cy="-4" fill="#E8C9A8" stroke="{N}" stroke-width="3"></circle><path d="M-27,-2 C-30,-34 14,-42 24,-18 C8,-20 -8,-18 -14,2 Z" fill="#5B4636" stroke="{N}" stroke-width="2.4" stroke-linejoin="round"></path>'
            f'<path d="M-4,-31 C-16,-28 -16,-14 -8,-6" fill="none" stroke="{N}" stroke-width="4"></path><circle cx="-5" cy="0" r="9" fill="{FIN}" stroke="{N}" stroke-width="2"></circle><path d="M-2,8 Q10,18 22,11" fill="none" stroke="{N}" stroke-width="3"></path><circle cx="23" cy="10" r="3.6" fill="{N}"></circle></g>')


def bubble(x, y, w, h, tail, c):
    """A speech bubble with its tail pointing down to the left (-1) or right (1)."""
    tx = x + (56 if tail < 0 else w - 56)
    return (f'<path d="M{x + 14},{y} H{x + w - 14} Q{x + w},{y} {x + w},{y + 14} V{y + h - 14} Q{x + w},{y + h} {x + w - 14},{y + h} H{max(tx - 14, tx + 14)} L{tx + tail * 34},{y + h + 24} L{min(tx - 14, tx + 14)},{y + h} H{x + 14} Q{x},{y + h} {x},{y + h - 14} V{y + 14} Q{x},{y} {x + 14},{y} Z" '
            f'fill="#FFFDF8" stroke="{c}" stroke-width="3.4" stroke-linejoin="round"></path>')


def talk():
    o = [f'<path d="M0,330 V170 L34,150 H226 L254,330 Z" fill="#CFE3EE" stroke="{N}" stroke-width="3"></path><path d="M0,150 H240 V136 H0 Z" fill="{FIN}" stroke="{N}" stroke-width="2.4"></path><path d="M70,150 V330 M150,150 V330" stroke="{N}" stroke-width="2" stroke-opacity=".35"></path>',
         head(104, 236, BLUE, 1), f'<path d="M0,318 H256 V352 H0 Z" fill="#46535C" stroke="{N}" stroke-width="2.6"></path><path d="M172,318 L184,276 H244 L236,318 Z" fill="#22323D" stroke="{N}" stroke-width="2.6"></path>',
         f'<path d="M1000,330 V150 H812 C776,172 754,220 744,270 L738,330 Z" fill="#DDE5E9" stroke="{N}" stroke-width="3"></path><path d="M812,164 H902 V250 H766 C774,214 790,184 812,164 Z" fill="#8FC1DA" stroke="{N}" stroke-width="2.6"></path>',
         head(896, 236, '#F3F0E8', -1), f'<path d="M742,318 H1000 V352 H734 Z" fill="#46535C" stroke="{N}" stroke-width="2.6"></path><path d="M760,318 L766,272 H820 L832,318 Z" fill="#22323D" stroke="{N}" stroke-width="2.6"></path>']
    o.append(f'<g class="at-b1">{bubble(40, 20, 420, 82, -1, BLUE)}</g><g class="at-b2">{bubble(540, 20, 420, 82, 1, RUST)}</g><g class="at-b3">{bubble(280, 200, 250, 54, -1, GREEN)}<path d="M302,226 l10,11 l20,-24" fill="none" stroke="{GREEN}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"></path></g>')
    for cls, x, s, c in (('at-w1', 560, 1, BLUE), ('at-w2', 690, -1, RUST)):
        o.append(f'<g class="{cls}">' + ''.join(f'<path d="M{x + s * i * 22},{150 - i * 7} q{s * (14 + i * 3)},{14 + i * 7} 0,{28 + i * 14}" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round"></path>' for i in range(3)) + '</g>')
    o.append('<rect x="0" y="352" width="1000" height="88" fill="#F3F0E8"></rect>')
    for i, w in enumerate(('Alfa', 'Bravo', 'Charlie', 'Delta', 'Echo', 'Foxtrot')):
        x = 262 + i * 121
        o.append(box(x, 366, 113, 60) + f'<rect x="{x}" y="366" width="34" height="60" rx="10" fill="{FIN}"></rect><text x="{x + 17}" y="403" text-anchor="middle" class="at-inv">{w[0]}</text><text x="{x + 73}" y="402" text-anchor="middle" class="sm at-word">{w}</text>')
    return ''.join(o)


# ---------------------------------------------------------------- step 4: radar and transponder
AX, AY, PX, PY = 118, 250, 440, 110
SX, SY, SR = 798, 206, 172


def waves(c):
    a = math.atan2(PY - AY, PX - AX)
    return ''.join(f'<path d="M{r * math.cos(a - .5):.1f},{r * math.sin(a - .5):.1f} A{r},{r} 0 0 1 {r * math.cos(a + .5):.1f},{r * math.sin(a + .5):.1f}" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round"></path>' for r in (18, 34, 50))


def tag(x, y, lines, dx=26, dy=-34, c='#BFE8C9'):
    return (f'<rect x="{x - 6}" y="{y - 6}" width="12" height="12" fill="none" stroke="{c}" stroke-width="3"></rect><path d="M{x + 7},{y - 7} L{x + dx - 3},{y + dy + 22}" stroke="{c}" stroke-width="2"></path>'
            + ''.join(f'<text x="{x + dx}" y="{y + dy + 17 * i}" class="at-tag">{s}</text>' for i, s in enumerate(lines)))


def radar():
    o = [cloud(250, 70, .8), f'<rect x="0" y="352" width="1000" height="88" fill="{FIELD}"></rect>',
         f'<path d="M{AX - 34},352 L{AX - 9},{AY + 14} H{AX + 9} L{AX + 34},352 M{AX - 24},318 H{AX + 24} M{AX - 17},288 H{AX + 17} M{AX - 28},336 L{AX + 19},294 M{AX + 28},336 L{AX - 19},294" fill="none" stroke="{N}" stroke-width="4.4" stroke-linecap="round"></path>',
         f'<g class="at-ant" style="transform-origin:{AX}px {AY}px"><rect x="{AX - 62}" y="{AY - 30}" width="124" height="30" rx="6" fill="{ORANGE}" stroke="{N}" stroke-width="3"></rect><path d="M{AX - 56},{AY - 15} H{AX + 56}" stroke="{N}" stroke-width="2"></path></g><rect x="{AX - 10}" y="{AY}" width="20" height="16" fill="{GREY}" stroke="{N}" stroke-width="2.6"></rect>',
         f'<path d="M{AX},{AY - 34} L{PX - 20},{PY + 10}" stroke="{N}" stroke-width="2" stroke-dasharray="4 9" stroke-opacity=".5"></path>',
         f'<g transform="translate({PX},{PY})">{side_plane(s=2.1)}</g>', f'<g class="at-ask">{waves(BLUE)}</g><g class="at-ans">' + f'<g transform="rotate(180)">{waves(RUST)}</g></g>']
    o.append(f'<rect x="{SX - 194}" y="8" width="388" height="396" rx="22" fill="#33424C" stroke="{N}" stroke-width="4"></rect><circle cx="{SX}" cy="{SY}" r="{SR}" fill="#12303A" stroke="{N}" stroke-width="4"></circle>'
             + ''.join(f'<circle cx="{SX}" cy="{SY}" r="{r}" fill="none" stroke="#3F7F78" stroke-width="1.8"></circle>' for r in (57, 114)) + f'<path d="M{SX - SR},{SY} H{SX + SR} M{SX},{SY - SR} V{SY + SR}" stroke="#3F7F78" stroke-width="1.4"></path>')
    a = math.radians(32)
    o.append(f'<g class="at-sweep" style="transform-origin:{SX}px {SY}px"><path d="M{SX},{SY} V{SY - SR + 3} A{SR - 3},{SR - 3} 0 0 0 {SX - (SR - 3) * math.sin(a):.1f},{SY - (SR - 3) * math.cos(a):.1f} Z" fill="#66D19E" fill-opacity=".22"></path><path d="M{SX},{SY} V{SY - SR + 3}" stroke="#8CF0BE" stroke-width="3.4"></path></g>')
    o.append(f'<g class="at-t1">{tag(SX - 66, SY - 26, ("PBL25", "080", "280"), c="#FFD27A")}</g><g class="at-t2">{tag(SX + 26, SY + 96, ("KTE7", "350", "450"))}</g><g class="at-t3">{tag(SX - 104, SY + 74, ("MRL41", "120", "310"))}</g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 5: keeping apart
R5 = 92
one = lambda t: (470 + 640 * t, 190)
two = lambda t: (ease((.12, 800), (.52, 654), (1, 640))(t), 440 - 360 * t)
assert min(math.dist(one(i / 200), two(i / 200)) for i in range(201)) > R5 + 4


def apart():
    o = ['<clipPath id="at-c1"><rect x="14" y="52" width="478" height="316" rx="12"></rect></clipPath><clipPath id="at-c2"><rect x="508" y="52" width="478" height="316" rx="12"></rect></clipPath>',
         box(14, 52, 478, 316, '#DDEAF1', '#8FB0C2'), '<g clip-path="url(#at-c1)">', cloud(60, 340, 1.3), cloud(330, 350, 1.2),
         f'<path d="M14,142 H492 M14,274 H492" stroke="{N}" stroke-width="2" stroke-dasharray="4 10" stroke-opacity=".55"></path><rect x="14" y="142" width="478" height="132" fill="{GREEN}" fill-opacity=".13"></rect>',
         f'<path d="M253,150 V266 M243,164 L253,150 L263,164 M243,252 L253,266 L263,252" fill="none" stroke="{RUST}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"></path>',
         f'<g class="at-up">{side_plane(s=1.5)}</g><g class="at-dn"><g transform="scale(-1,1)">{side_plane(s=1.5)}</g></g></g>',
         box(508, 52, 478, 316, '#DDEAF1', '#8FB0C2'), '<g clip-path="url(#at-c2)">',
         f'<path d="M508,190 H986" stroke="{N}" stroke-width="2.4" stroke-dasharray="4 10" stroke-opacity=".5"></path><path d="M800,368 V52" stroke="{GREY}" stroke-width="3" stroke-dasharray="10 9"></path>',
         '<path d="M' + ' L'.join(f'{two(i / 60)[0]:.1f},{two(i / 60)[1]:.1f}' for i in range(61)) + f'" fill="none" stroke="{RUST}" stroke-width="4"></path>',
         f'<g class="at-one"><circle r="{R5}" fill="{GREEN}" fill-opacity=".16" stroke="{GREEN}" stroke-width="3" stroke-dasharray="9 7"></circle><path d="M0,0 V-{R5}" stroke="{GREEN}" stroke-width="3"></path><g transform="rotate(90)">{top_plane()}</g></g><g class="at-two">{top_plane("#FFE9B8")}</g></g>']
    return ''.join(o)


def two_css(t):
    (x, y), (a, b), (c, d) = two(t), two(max(0, t - .01)), two(min(1, t + .01))
    return tr(x, y, math.degrees(math.atan2(c - a, b - d)))


# ---------------------------------------------------------------- step 6: lining up to land
DUR6, V6, FY = 14, 62, 232
QUEUE = [(.0, 1), (2.1, -1), (4.2, 1), (6.3, -1), (9.6, 1), (11.8, -1)]      # head start in seconds, side; the fifth is the large one
R6 = 90


def arrive(t, side):
    """In from above (1) or below (-1), a turn onto the line to the runway, and landing: x, y, heading, opacity."""
    d = V6 * DUR6 * t
    k = math.radians(60)
    L1, L2 = 150, R6 * k
    x0 = 330 - R6 * math.sin(k)                          # where the turn starts
    h = R6 * (1 - math.cos(k))
    if d < L1:
        x, y, a = x0 - (L1 - d) * math.cos(k), h + (L1 - d) * math.sin(k), k
    elif d < L1 + L2:
        a = k - (d - L1) / R6
        x, y = 330 - R6 * math.sin(a), R6 * (1 - math.cos(a))
    else:
        x, y, a = 330 + d - L1 - L2, 0, 0
    o = min(1, d / 40, max(0, (922 - x) / 40))        # off the runway before the next one arrives
    return x, FY - side * y, 90 + side * math.degrees(a), o


def queue():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{FIELD}"></rect><path d="M0,60 C160,20 260,90 420,40 S760,60 1000,20 V0 H0 Z M0,400 C200,360 380,430 560,392 S860,420 1000,380 V440 H0 Z" fill="#A3B98E"></path><path d="M520,440 C560,380 500,330 560,300 S600,180 540,120 560,40 590,0" fill="none" stroke="#9CC3D8" stroke-width="15" stroke-opacity=".8"></path>',
         f'<path d="M330,{FY} H800" stroke="{N}" stroke-width="3" stroke-dasharray="5 10"></path>']
    for s in (1, -1):
        pts = [arrive(i / 80, s)[:2] for i in range(24)]
        o.append('<path d="M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + f'" fill="none" stroke="{N}" stroke-width="3" stroke-dasharray="5 10"></path>')
    o.append(f'<rect x="800" y="{FY - 20}" width="190" height="40" fill="#6F7C84" stroke="#FFFFFF" stroke-width="2.4"></rect><path d="M840,{FY} H984" stroke="#FFFFFF" stroke-width="3.4" stroke-dasharray="20 14"></path><path d="' + ' '.join(f'M806,{y} H830' for y in range(FY - 14, FY + 15, 7)) + '" stroke="#FFFFFF" stroke-width="3"></path>')
    for i, (st, side) in enumerate(QUEUE):
        x, y, a, op = arrive(st / DUR6, side)
        o.append(f'<g class="at-q{"a" if side > 0 else "b"}" style="{tr(x, y, a)};opacity:{op:.2f};animation-delay:-{st}s">{top_plane("#FFE9B8" if i == 4 else SKIN, 1.25 if i == 4 else .78)}</g>')
    g = V6 * 3.3
    o.append(f'<g class="at-gap"><path d="M{-g + 24:.0f},46 H-6 M{-g + 24:.0f},36 V56 M-6,36 V56" stroke="{RUST}" stroke-width="5" stroke-linecap="round"></path></g>')
    o.append(f'<path d="M700,78 H820 A34,34 0 0 1 820,146 H700 A34,34 0 0 1 700,78 Z" fill="none" stroke="{BLUE}" stroke-width="4" stroke-dasharray="9 7"></path><g class="at-hold">{top_plane(s=.78)}</g>')
    return ''.join(o)


def hold(t):
    c = math.pi * 34
    d = (240 + 2 * c) * ((t + .1) % 1)
    if d < 120:
        return tr(700 + d, 78, 90)
    d -= 120
    if d < c:
        return tr(820 + 34 * math.sin(d / 34), 112 - 34 * math.cos(d / 34), 90 + math.degrees(d / 34))
    d -= c
    if d < 120:
        return tr(820 - d, 146, 270)
    d -= 120
    return tr(700 - 34 * math.sin(d / 34), 112 + 34 * math.cos(d / 34), 270 + math.degrees(d / 34))


def hold_css(t):
    """As hold, but the angle keeps growing across the loop so that the aircraft never spins back."""
    s = hold(t)
    return s if t + .1 < 1 else s.replace('rotate(90.0deg)', 'rotate(450.0deg)')


def svg():
    o = [sky(), ''.join(f'<g class="at-s{i + 1}">{f()}</g>' for i, f in enumerate((chain, airfield, talk, radar, apart, queue)))]
    mid = {k: (a + b) / 2 for k, a, b, c in ZONES}
    L = [(mid['g1'], 384, 'middle', 1, .3, 'ground'), (mid['t1'], 384, 'middle', 1, .8, 'tower'), (mid['a1'], 384, 'middle', 1, 1.3, 'app'), (500, 384, 'middle', 1, 1.8, 'area'),
         (mid['a2'], 384, 'middle', 1, 2.3, 'app'), (mid['t2'], 384, 'middle', 1, 2.8, 'tower'), (mid['g2'], 384, 'middle', 1, 3.3, 'ground'), (500, 36, 'middle', 1, .3, 'radio'),
         (62, 50, 'start', 2, .3, 'gjob'), (62, 98, 'start', 2, .8, 'tjob'), (192, 302, 'start', 2, 1.4, 'wait'), (500, 414, 'middle', 2, 2, 'clear'),
         (20, 402, 'start', 3, 1, 'abc'),
         (330, 236, 'middle', 4, .4, 'ask'), (330, 270, 'middle', 4, 1.2, 'ans'), (SX, 396, 'middle', 4, 1.8, 'tag'),
         (253, 34, 'middle', 5, .3, 'over'), (747, 34, 'middle', 5, 1.2, 'side'), (274, 216, 'start', 5, .8, 'ft'), (747, 398, 'middle', 5, 1.6, 'nm'), (253, 398, 'middle', 5, 1, 'both'),
         (760, 32, 'middle', 6, .3, 'hold'), (620, 330, 'middle', 6, 1, 'gap'), (895, 282, 'middle', 6, 1.4, 'rwy')]
    o.append(labels('at', L, {k: 'sm' for k in ('ground', 'tower', 'app', 'area', 'gjob', 'tjob', 'abc', 'both', 'ask', 'ans')} | {'tag': 'sm at-inv'}))
    o.append('<g class="at-b1">' + labels('at', [(250, 54, 'middle', 3, 0, 'name'), (250, 86, 'middle', 3, 0, 'say')]) + '</g><g class="at-b2">' + labels('at', [(750, 54, 'middle', 3, 0, 'back'), (750, 86, 'middle', 3, 0, 'name')]) + '</g><g class="at-b3">'
             + labels('at', [(344, 234, 'start', 3, 0, 'right')]) + '</g>')
    return wrap_svg(''.join(o))


def pop(cls, a, b):
    return f'{S} .{cls}{{animation:{cls} 10s linear infinite}}@keyframes {cls}{{0%,{a}%{{opacity:0}}{a + 3}%,{b}%{{opacity:1}}{min(b + 3, 100)}%,100%{{opacity:0}}}}'


def zone_css():
    out = ''
    for k, a, b, c in ZONES:
        on = [i / 200 for i in range(201) if a <= fx(i / 200) < b]
        u, v = on[0] * 100, on[-1] * 100
        out += f'{S} .at-z-{k}{{opacity:{1 if k == "c" else 0};animation:at-z-{k} 10s linear infinite}}@keyframes at-z-{k}{{0%,{max(0, u - 1):.1f}%{{opacity:{1 if u == 0 else 0}}}{u + .5:.1f}%,{v:.1f}%{{opacity:1}}{min(100, v + 1):.1f}%,100%{{opacity:{1 if v > 99 else 0}}}}}'
    return out


ux, uy = PX - AX, PY - AY
CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'at-s{k}', [k]) for k in range(1, 7)),
    move('at-fly', lambda t: tr(*fly1(t)) + f';opacity:{min(1, t / .03, (1 - t) / .03):.2f}', .5), zone_css(),
    f'{S} .at-ring{{opacity:0;animation:at-ring 1.6s linear infinite}}@keyframes at-ring{{from{{transform:scale(.5);opacity:.9}}to{{transform:scale(1.25);opacity:0}}}}',
    move('at-taxi', lambda t: tr(*taxi(t)) + f';opacity:{min(1, t / .03):.2f}', .41, n=80), move('at-land', lambda t: tr(land(t), 354, 90), .41, n=50),
    f'{S} .at-go{{opacity:0;animation:at-go 10s linear infinite}}@keyframes at-go{{0%,54%{{opacity:0}}55%,72%{{opacity:1}}74%,100%{{opacity:0}}}}{S} .at-stop{{animation:at-stop 10s linear infinite}}@keyframes at-stop{{0%,54%{{opacity:1}}55%,72%{{opacity:0}}74%,100%{{opacity:1}}}}',
    pop('at-b1', 2, 96), pop('at-b2', 34, 96), pop('at-b3', 66, 96), pop('at-w1', 4, 26), pop('at-w2', 36, 58),
    f'{S} .at-inv{{fill:#F3F0E8;stroke:none}}{S} .at-word{{stroke:none}}{S} text.at-tag{{fill:#E4F7E9;stroke:none;font-size:15px;font-weight:600}}',
    f'{S} .at-ant{{animation:at-ant 2.4s linear infinite}}@keyframes at-ant{{' + ''.join(f'{100 * i / 16:g}%{{transform:scaleX({math.copysign(max(.12, abs(math.cos(2 * math.pi * i / 16))), 1):.3f})}}' for i in range(17)) + '}',
    f'{S} .at-ask{{transform:translate({AX + ux * .34:.0f}px,{AY - 24 + uy * .34:.0f}px);animation:at-ask 3s linear infinite}}@keyframes at-ask{{0%{{transform:translate({AX}px,{AY - 24}px);opacity:0}}6%{{opacity:1}}36%{{opacity:1}}42%,100%{{transform:translate({AX + ux * .72:.0f}px,{AY - 24 + uy * .72:.0f}px);opacity:0}}}}',
    f'{S} .at-ans{{transform:translate({AX + ux * .7:.0f}px,{AY - 24 + uy * .7:.0f}px);animation:at-ans 3s linear infinite}}@keyframes at-ans{{0%,46%{{transform:translate({AX + ux * .82:.0f}px,{AY - 24 + uy * .82:.0f}px);opacity:0}}52%,84%{{opacity:1}}90%,100%{{transform:translate({AX + ux * .16:.0f}px,{AY - 24 + uy * .16:.0f}px);opacity:0}}}}',
    f'{S} .at-sweep{{transform:rotate(60deg);animation:at-sweep 5s linear infinite}}@keyframes at-sweep{{from{{transform:rotate(0)}}to{{transform:rotate(360deg)}}}}',
    # the marks on the screen jump once per turn of the antenna, as on a real one
    ''.join(f'{S} .at-t{i}{{animation:at-t{i} 20s step-end infinite}}@keyframes at-t{i}{{' + ''.join(f'{25 * k + o}%{{transform:translate({dx * k}px,{dy * k}px)}}' for k in range(4) for o in ([0] if k == 0 else [ph])) + '}'
            for i, dx, dy, ph in ((1, 9, -7, -4), (2, -12, 3, -14), (3, 6, 8, -9))),
    move('at-up', lambda t: tr(-60 + 620 * t, 142), .27), move('at-dn', lambda t: tr(560 - 620 * t, 274), .27),
    move('at-one', lambda t: tr(*one(t)), .42), move('at-two', two_css, .42),
    move('at-qa', lambda t: tr(*arrive(t, 1)[:3]) + f';opacity:{arrive(t, 1)[3]:.2f}', 0, DUR6, 70), move('at-qb', lambda t: tr(*arrive(t, -1)[:3]) + f';opacity:{arrive(t, -1)[3]:.2f}', 0, DUR6, 70),
    move('at-hold', hold_css, .1, 9, 60),
    move('at-gap', lambda t: tr(arrive((t + 9.6 / DUR6) % 1, 1)[0], FY) + f';opacity:{1 if 330 + V6 * 3.3 < arrive((t + 9.6 / DUR6) % 1, 1)[0] < 960 else 0}', 0, DUR6, 70),
    ''.join(f'{S}:not(.c{k}) .at-s{k} *{{animation:none}}' for k in range(1, 7)),
])

ENTRY = """{ id: 'atc', cls: 'an-atc', ms: 10000, words: ['atc', 'callsign', 'transponder', 'separation', 'holding-pattern', 'wake-turbulence'], title: t('Air traffic control'), steps: [
      [t('A flight is passed from hand to hand'), t('Air traffic controllers on the ground guide each airliner all the way. Each one looks after a piece of the ground or the sky: ground, tower, approach and area control. At the edge of a piece the pilot changes the radio frequency and greets the next controller.')],
      [t('Ground and tower'), t('The ground controller guides aircraft along the taxiways. The runway belongs to the tower. Before the runway every aircraft stops at a line, the holding point. It may only cross it when the tower says so, for example after another aircraft has landed.')],
      [t('Say it, and say it back'), t('Every flight has a name on the radio: its callsign. The pilot repeats each important instruction, and the controller listens for mistakes. Between countries they speak English, with fixed phrases, and spell letters with words: Alfa, Bravo, Charlie.')],
      [t('What the controller sees'), t('A turning radar antenna asks: who is there? The transponder in the aircraft answers with a code and its height. On the screen every aircraft gets a label with its name, its height in hundreds of feet and its speed in knots. 080 means 8,000 feet.')],
      [t('Keeping them apart'), t('Two aircraft must be far enough apart in height or to the side. Usually that is at least 1,000 feet, or 300 m, up or down. Otherwise it is often 5 nautical miles, about 9 km, to the side. If their paths would cross too closely, the controller turns one of them.')],
      [t('Lining up to land'), t('Near a busy airport the approach controller turns aircraft from all sides into one line for the runway, often 3 nautical miles or more apart. Behind a large aircraft the gap is bigger, because of the swirling air it leaves. If it gets too busy, aircraft fly ovals and wait their turn.')]] },"""

LABELS = ("at_ground: t('Ground'), at_tower: t('Tower'), at_app: t('Approach'), at_area: t('Area control'), at_radio: t('Always in touch by radio'), "
          "at_gjob: t('Ground: the taxiways'), at_tjob: t('Tower: the runway'), at_wait: t('Holding point'), at_clear: t('First the landing, then the take-off'), "
          "at_name: t('Pebble 25'), at_say: t('Climb to 8,000 feet'), at_back: t('Climbing to 8,000 feet'), at_right: t('Correct!'), at_abc: t('The radio alphabet'), "
          "at_ask: t('The radar asks'), at_ans: t('The transponder answers'), at_tag: t('Name, height, speed'), "
          "at_over: t('One above the other'), at_side: t('To the side, seen from above'), at_ft: t('1,000 ft (300 m)'), at_nm: t('5 nautical miles (9 km)'), at_both: t('One of the two is enough'), "
          "at_hold: t('Waiting in an oval'), at_gap: t('A bigger gap behind a large aircraft'), at_rwy: t('Runway')")

TERMS = [
    ('atc', 'Airport and safety', 'Air traffic control', 'The controllers on the ground who guide aircraft by radio and keep them safely apart, at the airport and in the air.', None, ['air traffic control', 'air traffic controller', 'air traffic controllers', 'ATC']),
    ('callsign', 'Airport and safety', 'Callsign', 'The name of a flight on the radio, often the name of the airline and a number. No two flights in the same area should have the same one.', None, ['callsign', 'callsigns']),
    ('separation', 'Airport and safety', 'Separation', 'The smallest distance that controllers keep between two aircraft, in height or to the side.', None, ['separation']),
    ('holding-pattern', 'Airport and safety', 'Holding pattern', 'An oval path that an aircraft flies again and again while it waits for its turn to land.', None, ['holding pattern', 'holding patterns']),
]

DEEP = r"""{
      eqs: [
        ['V_g = V − W', t('Ground speed on the approach'), t('V g equals V minus W'),
          t('Aircraft land into the wind. A headwind W lowers the speed over the ground, but not the airspeed.')],
        ['t = d ÷ V_g', t('Time between two landings'), t('t equals d divided by V g'),
          t('With both aircraft at the same speed. In strong headwinds the same distance takes longer, so fewer aircraft can land.')],
        ['N = 3600 ÷ t', t('Landings per hour on one runway'), t('N equals 3600 divided by t'),
          t('t is in seconds. This is the best case, with every gap exactly right.')],
        ['r = c Δt ÷ 2', t('Distance measured by radar'), t('r equals c times delta t divided by two'),
          t('The signal goes there and back, so the distance is half of the way it travels. The short, fixed delay in the transponder is taken off first.')],
        ['D ≈ 1.23 √h', t('How far the radio reaches'), t('D is about 1.23 times the square root of h'),
          t('D is in nautical miles and h in feet, for an antenna near the ground. These radio waves travel almost in straight lines, so the curve of the Earth sets the limit.')]],
      sym: [['V_g', t('Ground speed'), 'kt'], ['V', t('Airspeed'), 'kt'], ['W', t('Headwind'), 'kt'], ['d', t('Distance between two aircraft'), 'NM'], ['t', t('Time between two landings'), 's'], ['N', t('Landings per hour'), t('per hour')],
        ['r', t('Distance from the radar'), 'm'], ['c', t('Speed of light'), 'm/s'], ['Δt', t('Time until the answer arrives'), 's'], ['D', t('Reach of the radio'), 'NM'], ['h', t('Height of the aircraft'), 'ft']],
      words: t('The distances are not the same everywhere. They depend on the airspace, on the radar and on the rules of the country: 5 nautical miles is common on the way, 3 near airports, and over oceans without radar it can be much more. Above 29,000 feet 2,000 feet of height used to be needed, because altimeters are less exact in thin air. Aircraft with better altimeters may now use 1,000 feet up to 41,000 feet.'),
      exH: t('Worked example: landings with 4 nautical miles between them'),
      ex: [t('The aircraft fly at 140 kt into a headwind of 20 kt, so their ground speed is 120 kt, or 2 nautical miles a minute.'),
        t('4 ÷ 120 = 0.0333 hours = 120 seconds between two landings.'),
        t('3600 ÷ 120 = 30 landings per hour. Without wind it would be 35.'),
        t('Radar: for an aircraft 100 km away the signal needs 2 × 100,000 ÷ 300,000,000 ≈ 0.00067 s there and back.'),
        t('Radio: at 35,000 ft it reaches about 1.23 × √35,000 ≈ 230 nautical miles, or 426 km.')],
      calc: { note: t('All aircraft are at the same speed and the gaps are exactly right. The values start at the worked example.'),
        inputs: [{ k: 'd', label: t('Distance between two aircraft'), min: 3, max: 8, step: 0.5, val: 4, unit: 'nm' },
          { k: 'v', label: t('Airspeed'), min: 110, max: 160, step: 5, val: 140, unit: 'kt' },
          { k: 'w', label: t('Headwind'), min: 0, max: 40, step: 5, val: 20, unit: 'kt' }],
        run: (x, U) => { const r = U.P.landings(x.d, x.v, x.w);
          return { rows: [[t('Ground speed'), U.unit('kt', r.g)], [t('Time between two landings'), U.nf(r.t) + ' s'], [t('Landings per hour'), U.nf(r.n, 1)]],
            say: tf(t('Without wind it would be {n} landings per hour.'), { n: U.nf(3600 / U.P.landings(x.d, x.v, 0).t, 1) }) }; } },
      src: [[t('SKYbrary: How air traffic control works'), 'https://skybrary.aero/articles/how-air-traffic-control-works', t('who looks after which part of a flight')],
        [t('SKYbrary: Read-back or hear-back'), 'https://skybrary.aero/articles/read-back-or-hear-back', t('repeating instructions')],
        [t('SKYbrary: Secondary surveillance radar'), 'https://skybrary.aero/articles/secondary-surveillance-radar-ssr', t('the question and the answer')],
        [t('SKYbrary: Separation standards'), 'https://skybrary.aero/articles/separation-standards', t('distances in height')],
        [t('FAA: Radar separation (JO 7110.65, section 5-5)'), 'https://www.faa.gov/air_traffic/publications/atpubs/atc_html/chap5_section_5.html', t('3 and 5 miles, and more behind large aircraft')]] }"""

QUIZ = r"""[
  [t('Who decides when an aircraft may enter the runway?'), t('The tower.'),
   [t('The ground controller.'), t('The passengers.'), t('Area control.')],
   t('The ground controller guides aircraft on the taxiways. The runway belongs to the tower.'), 2],
  [t('Why does the pilot repeat an instruction?'), t('So that the controller can hear whether it was understood correctly.'),
   [t('To practise English.'), t('So that the passengers can hear it.'), t('Because the radio only works one way.')],
   t('A wrong height or a wrong runway can be put right at once.'), 3],
  [t('A label on the radar screen says 350. How high is the aircraft?'), t('35,000 feet.'),
   [t('350 feet.'), t('3,500 feet.'), t('350,000 feet.')],
   t('The height is shown in hundreds of feet, so add two zeros.'), 4],
  [t('Two aircraft cross exactly one above the other. When is that all right?'), t('When there are at least 1,000 feet between them.'),
   [t('Never.'), t('Only when they fly equally fast.'), t('Only when they can see each other.')],
   t('Enough distance in height or to the side: one of the two is enough.'), 5],
  [t('Why is the gap behind a large aircraft bigger?'), t('It leaves strong swirls in the air.'),
   [t('It lands more slowly.'), t('Its radio is louder.'), t('It needs two runways.')],
   t('The swirls behind the wing tips could roll a smaller aircraft, so it stays further back.'), 6]]"""

if __name__ == '__main__':
    install('atc', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
