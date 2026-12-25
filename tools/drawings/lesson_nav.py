"""How it works: finding the way (an-nav). A map seen from above: a route of waypoints, a crosswind that makes heading
and track differ, satellites and the inertial system telling the aircraft where it is, and the ILS beams that guide
it down to the runway.

    python3 tools/drawings/lesson_nav.py
"""
import math
import random

from lessonkit import N, BLUE, ORANGE, RUST, GREY, AIR, FIN, labels, step_css, top_plane, side_plane, arrow, wrap_svg, install

W1, W2, W3, T = (90, 360), (330, 170), (610, 230), (840, 320)
NAMES = ['ODRAK', 'BELVO', 'KAROS']


def bearing(a, b):
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))


def mid(a, b, f=.5):
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)


B1, B2, B3 = bearing(W1, W2), bearing(W2, W3), bearing(W3, T)
CRAB = 14                                       # the wind comes from the north: the nose points a little left of the track
d = ((T[0] - W3[0]), (T[1] - W3[1]))
u = (d[0] / math.hypot(*d), d[1] / math.hypot(*d))
R2 = (T[0] + 90 * u[0], T[1] + 90 * u[1])      # far end of the runway, where the localizer stands


def rot(v, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def satellite(x, y, tilt=0):
    """Two solar wings, a body in gold foil and a dish that looks down."""
    wing = lambda x0: (f'<rect x="{x0}" y="-9" width="34" height="18" rx="1.5" fill="url(#nvsol)" stroke="{N}" stroke-width="1.4"></rect>'
                       f'<path d="M{x0 + 11.3},-9 V9 M{x0 + 22.6},-9 V9 M{x0},0 H{x0 + 34}" stroke="#BFD6E8" stroke-width=".9" opacity=".8"></path>')
    return (f'<g transform="translate({x},{y}) rotate({tilt})"><path d="M-14,0 H14" stroke="{N}" stroke-width="3"></path>{wing(-48)}{wing(14)}'
            f'<rect x="-10" y="-12" width="20" height="22" rx="3" fill="#E9B95C" stroke="{N}" stroke-width="1.6"></rect><path d="M-10,-4 H10" stroke="#FFF1CC" stroke-width="2"></path>'
            f'<path d="M-9,14 Q0,24 9,14 Z" fill="#F7F5EF" stroke="{N}" stroke-width="1.5"></path></g>')


def jet():
    """An airliner from above, nose up, centred on (0, 0): swept wings, two engines, shaded round."""
    half = (f'<path d="M4,-10 L45,16 L45,21 L18,14 L4,13 Z" fill="url(#nvwing)" stroke="{N}" stroke-width="1.2" stroke-linejoin="round"></path>'
            f'<path d="M22,14.6 L43,20" stroke="#8E9CA5" stroke-width="1"></path>'
            f'<rect x="13.2" y="-8" width="6.6" height="15" rx="3" fill="#E3E8EA" stroke="{N}" stroke-width="1.1"></rect><path d="M13.4,-5 Q16.5,-8.6 19.6,-5" stroke="{N}" stroke-width="1.4" fill="none"></path>'
            f'<path d="M2,31 L17,40 L17,43 L2,39 Z" fill="url(#nvwing)" stroke="{N}" stroke-width="1.1" stroke-linejoin="round"></path>')
    return (half + f'<g transform="scale(-1,1)">{half}</g>'
            f'<path d="M0,-44 C4,-44 5.4,-37 5.4,-31 L5.4,22 C5.4,32 2.4,42 0,45 C-2.4,42 -5.4,32 -5.4,22 L-5.4,-31 C-5.4,-37 -4,-44 0,-44 Z" fill="url(#nvbody)" stroke="{N}" stroke-width="1.5"></path>'
            f'<path d="M-3.6,-36.5 Q0,-40.5 3.6,-36.5 L3,-34 Q0,-36.6 -3,-34 Z" fill="{N}"></path><path d="M0,24 V45" stroke="{FIN}" stroke-width="3" stroke-linecap="round"></path>')


SHADOW = 'M0,-44 L5,-31 L5,-9 L45,16 L45,21 L18,14 L5,13 V32 L17,40 V43 L0,42 L-17,43 V40 L-5,32 V13 L-18,14 L-45,21 V16 L-5,-9 V-31 Z'
COAST = 'M640,0 C700,40 760,30 800,70 C850,120 930,110 1000,150'
RIVER = 'M238,0 C250,40 210,64 236,100 C262,136 214,168 232,206 C250,246 330,262 390,300 C440,332 430,392 470,440'


def country():
    """The land below: fields, woods, hills with contour lines, a river, towns, roads, the coast and an airport."""
    rnd = random.Random(7)
    o = ['<rect x="0" y="0" width="1000" height="440" fill="#DDE6D3"></rect>']
    # fields, laid like a loose patchwork
    for i in range(11):
        for j in range(5):
            x, y = i * 94 - 20 + rnd.uniform(-9, 9), j * 92 - 10 + rnd.uniform(-9, 9)
            w, h, sk = rnd.uniform(62, 88), rnd.uniform(52, 80), rnd.uniform(-12, 12)
            c = rnd.choice(['#D3DFC4', '#E6E3C2', '#CBDABD', '#E0E6CE', '#DCD9B4', '#D7E2CB'])
            o.append(f'<path d="M{x:.0f},{y:.0f} l{w:.0f},{sk:.0f} l{-sk:.0f},{h:.0f} l{-w:.0f},{-sk * .6:.0f} Z" fill="{c}"></path>')
            if rnd.random() < .4:
                o.append(f'<path d="M{x + 8:.0f},{y + h * .3:.0f} l{w - 18:.0f},{sk * .8:.0f} M{x + 6:.0f},{y + h * .55:.0f} l{w - 18:.0f},{sk * .8:.0f}" stroke="#B9C9A6" stroke-width="1" opacity=".7"></path>')
    # hills, north-west
    for k, (rx, ry, c) in enumerate(((118, 66, '#CBD3B2'), (84, 45, '#C2C8A2'), (48, 25, '#B9BB92'))):
        o.append(f'<ellipse cx="{98 + k * 5}" cy="{128 - k * 7}" rx="{rx}" ry="{ry}" transform="rotate(-14 98 128)" fill="{c}" stroke="#A7AA82" stroke-width="1"></ellipse>')
    # river and coast
    o.append(f'<path d="{RIVER}" stroke="#A9C8DA" stroke-width="9" fill="none"></path><path d="{RIVER}" stroke="#C6DCE8" stroke-width="5" fill="none"></path>')
    o.append(f'<path d="{COAST}" stroke="#EFE6C6" stroke-width="16" fill="none"></path><path d="{COAST} V0 Z" fill="#B9D5E4"></path>'
             '<path d="M690,0 C750,24 800,20 836,56 C880,98 950,88 1000,120 V0 Z" fill="#A9CADD"></path><path d="M770,0 C820,10 850,20 872,40 C910,72 960,62 1000,84 V0 Z" fill="#9BC0D6"></path>')
    # roads
    o.append('<g fill="none"><path d="M0,250 C120,236 180,270 300,246 S520,330 640,352 S760,392 1000,420 M640,352 C660,250 700,170 742,64 M300,246 C296,320 250,380 240,440" stroke="#FFFFFF" stroke-width="5"></path>'
             '<path d="M0,250 C120,236 180,270 300,246 S520,330 640,352 S760,392 1000,420 M640,352 C660,250 700,170 742,64 M300,246 C296,320 250,380 240,440" stroke="#C9B98F" stroke-width="2"></path></g>')
    # woods
    for cx, cy, n, r in ((452, 352, 20, 44), (884, 214, 26, 52), (556, 150, 16, 36), (160, 300, 14, 32), (36, 408, 14, 34), (392, 44, 14, 34)):
        for _ in range(n):
            a, q = rnd.uniform(0, 6.28), r * math.sqrt(rnd.random())
            x, y = cx + q * 1.5 * math.cos(a), cy + q * .7 * math.sin(a)
            o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(6, 9):.1f}" fill="{rnd.choice(["#8FAE86", "#9DB992", "#84A47D"])}"></circle>')
    # towns
    for cx, cy, n in ((300, 262, 15), (738, 104, 12), (648, 342, 11)):
        for _ in range(n):
            x, y = cx + rnd.uniform(-34, 34), cy + rnd.uniform(-18, 18)
            o.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{rnd.uniform(6, 12):.0f}" height="{rnd.uniform(5, 9):.0f}" fill="{rnd.choice(["#C98B6B", "#EFEBDF", "#B7A48F", "#DDB79B"])}" stroke="#8C7C6B" stroke-width=".7"></rect>')
    return ''.join(o)


def airport():
    """The runway along the last leg, with its numbers' end, taxiway, apron and terminal."""
    ln = math.hypot(R2[0] - T[0], R2[1] - T[1])
    a = math.degrees(math.atan2(u[1], u[0]))
    bars = ''.join(f'<path d="M5,{y} H15" stroke="#FFFFFF" stroke-width="1.7"></path>' for y in (-7, -3.6, 3.6, 7))
    lights = ''.join(f'<circle cx="{-10 - 12 * i}" cy="0" r="2.2" fill="#FFF6D8" stroke="{N}" stroke-width=".8"></circle>' for i in range(5))
    return (f'<g transform="translate({T[0]},{T[1]}) rotate({a:.1f})"><rect x="-8" y="-46" width="{ln + 18:.0f}" height="66" rx="8" fill="#C3D3B4"></rect>'
            f'<path d="M8,0 V-24 H{ln - 8:.0f} V0 M{ln / 2:.0f},0 V-24" stroke="#8D989E" stroke-width="5" fill="none"></path><rect x="22" y="-40" width="46" height="17" fill="#A8B1B5"></rect>'
            f'<rect x="26" y="-52" width="38" height="11" rx="2" fill="#F7F5EF" stroke="{N}" stroke-width="1.2"></rect><path d="M30,-46.5 H60" stroke="{BLUE}" stroke-width="2.4"></path>'
            f'<rect x="0" y="-10" width="{ln:.0f}" height="20" fill="#3B4850" stroke="{N}" stroke-width="1.2"></rect>{bars}'
            f'<path d="M20,0 H{ln - 6:.0f}" stroke="#FFFFFF" stroke-width="1.7" stroke-dasharray="8 6"></path>{lights}</g>')


PANEL = (30, 282, 320, 140)


def panel(cls, inner, style=''):
    x, y, w, h = PANEL
    return (f'<g class="{cls}"{style}><rect x="{x + 3}" y="{y + 5}" width="{w}" height="{h}" rx="14" fill="{N}" opacity=".16"></rect>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#FFFDF8" stroke="{GREY}" stroke-width="1.4"></rect>{inner}</g>')


def screen():
    """Step 1: the route in the flight computer; the next waypoint lights up."""
    rows = ''.join(f'<rect class="nv-r{i}" x="42" y="{y - 17}" width="176" height="25" rx="4" fill="#1F5A48"></rect><path d="M56,{y - 11} l6,11 h-12 Z" fill="none" stroke="#7FE3B4" stroke-width="1.8"></path>'
                   f'<text x="76" y="{y + 1}" class="nv-scr">{n}</text>' for i, (y, n) in enumerate(((47, NAMES[0]), (76, NAMES[1]), (105, NAMES[2]))))
    return (f'<g class="o1"><rect x="26" y="16" width="208" height="112" rx="12" fill="#2C3A44" stroke="{N}" stroke-width="1.6"></rect><rect x="36" y="24" width="188" height="96" rx="6" fill="#0E1B22"></rect>{rows}</g>')


def rose():
    """Step 2: a compass with both directions on it: blue where the nose points, orange where the aircraft goes."""
    cx, cy, r = 190, 352, 56
    t = ''.join(f'<path d="M{cx + (r - (9 if k % 9 == 0 else 5)) * math.sin(math.radians(10 * k)):.1f},{cy - (r - (9 if k % 9 == 0 else 5)) * math.cos(math.radians(10 * k)):.1f} '
                f'L{cx + r * math.sin(math.radians(10 * k)):.1f},{cy - r * math.cos(math.radians(10 * k)):.1f}" stroke="{N}" stroke-width="{2 if k % 9 == 0 else 1}"></path>' for k in range(36))
    need = lambda b, c: arrow(cx, cy, cx + (r - 12) * math.sin(math.radians(b)), cy - (r - 12) * math.cos(math.radians(b)), color=c, w=4, head=11)
    p = lambda b, q: (cx + q * math.sin(math.radians(b)), cy - q * math.cos(math.radians(b)))
    a, b = p(B2 - CRAB, r - 12), p(B2, r - 12)
    return panel('o2', f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#EEF3F5" stroke="{N}" stroke-width="2.4"></circle>{t}<path d="M{cx},{cy - r - 9} l6,10 h-12 Z" fill="{RUST}"></path>'
                 f'<path d="M{cx},{cy} L{a[0]:.1f},{a[1]:.1f} A{r - 12},{r - 12} 0 0 1 {b[0]:.1f},{b[1]:.1f} Z" fill="{ORANGE}" fill-opacity=".25"></path>{need(B2, ORANGE)}{need(B2 - CRAB, BLUE)}<circle cx="{cx}" cy="{cy}" r="4.5" fill="{N}"></circle>'
                 f'<g transform="translate(76,352) rotate({B2 - CRAB:.1f}) scale(.72)">{jet()}</g><g transform="translate(296,352)">{arrow(0, -34, 0, 34, color=AIR, w=5, head=14)}</g>')


def gyro():
    """Step 3: the inertial system: a spinning wheel in rings that stays level while the box around it tilts."""
    cx, cy = 190, 352
    return panel('o3', f'<g transform="translate({cx},{cy})"><g class="nv-box"><rect x="-74" y="-44" width="148" height="88" rx="10" fill="#DCE3E7" stroke="{N}" stroke-width="2"></rect>'
                 + ''.join(f'<circle cx="{x}" cy="{y}" r="3" fill="#8E9CA5"></circle>' for x in (-65, 65) for y in (-35, 35))
                 + f'</g><ellipse rx="38" ry="38" fill="#F7F5EF" stroke="{BLUE}" stroke-width="4"></ellipse><ellipse rx="38" ry="12" fill="none" stroke="{ORANGE}" stroke-width="3"></ellipse>'
                 f'<path d="M0,-32 V32" stroke="{N}" stroke-width="3" stroke-linecap="round"></path><ellipse rx="22" ry="7" cy="4" fill="#8A6A2C" stroke="{N}" stroke-width="1.4"></ellipse><ellipse rx="22" ry="7" fill="#E9B95C" stroke="{N}" stroke-width="1.4"></ellipse>'
                 f'<ellipse class="nv-spin" rx="16" ry="4.6" fill="none" stroke="#FFF6DD" stroke-width="2.4" stroke-dasharray="9 7"></ellipse></g>', ' style="--d: 1.4s"')


def tri(x, y):
    return f'<path d="M{x},{y - 9} L{x + 8},{y + 6} L{x - 8},{y + 6} Z" fill="#FFFFFF" stroke="{N}" stroke-width="2"></path>'


P3 = mid(W2, W3)
GS0, GS1 = (60, 318), (300, 404)                # the glide slope in the side-view inset


def svg():
    a, b = rot((-u[0], -u[1]), 4), rot((-u[0], -u[1]), -4)
    wedge = f'M{R2[0]:.1f},{R2[1]:.1f} L{R2[0] + 430 * a[0]:.1f},{R2[1] + 430 * a[1]:.1f} L{R2[0] + 430 * b[0]:.1f},{R2[1] + 430 * b[1]:.1f} Z'
    gs_a = math.degrees(math.atan2(GS1[1] - GS0[1], GS1[0] - GS0[0]))
    route = f'M{W1[0]},{W1[1]} L{W2[0]},{W2[1]} L{W3[0]},{W3[1]} L{T[0]},{T[1]}'
    sats = ((262, 52, -14), (520, 38, 0), (786, 56, 14))
    fog = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#nvfog)"></ellipse>' for x, y, rx, ry in ((560, 236, 150, 60), (700, 300, 170, 66), (840, 262, 130, 52), (740, 214, 120, 44)))
    o = [f'<defs><linearGradient id="nvbody" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#C9D1D6"></stop><stop offset=".45" stop-color="#FFFFFF"></stop><stop offset="1" stop-color="#D3D9DC"></stop></linearGradient>'
         '<linearGradient id="nvwing" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E4E9EC"></stop><stop offset="1" stop-color="#B4C0C8"></stop></linearGradient>'
         '<linearGradient id="nvsol" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2D5F8E"></stop><stop offset="1" stop-color="#5E9ACB"></stop></linearGradient>'
         '<radialGradient id="nvfog"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".72"></stop><stop offset=".6" stop-color="#FFFFFF" stop-opacity=".4"></stop><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"></stop></radialGradient></defs>',
         country(), airport(), f'<g class="o4">{fog}</g>',
         f'<path class="o4" d="{wedge}" fill="{BLUE}" fill-opacity=".26" stroke="{BLUE}" stroke-width="2" style="--d: .6s"></path>',
         f'<path d="{route}" stroke="#FFFDF8" stroke-width="7" stroke-opacity=".8" fill="none" stroke-linejoin="round"></path><path d="{route}" stroke="{N}" stroke-width="3" fill="none" stroke-linejoin="round"></path>',
         f'<path class="o2" d="M{W2[0]},{W2[1]} L{W3[0]},{W3[1]}" stroke="{ORANGE}" stroke-width="6" fill="none" stroke-linecap="round"></path>',
         ''.join(tri(*w) + f'<text x="{x}" y="{y}" text-anchor="{a}" class="sm">{n}</text>' for w, n, x, y, a in ((W1, NAMES[0], 104, 382, 'start'), (W2, NAMES[1], 322, 152, 'end'), (W3, NAMES[2], 622, 212, 'start'))),
         screen(), rose(),
         # step 2: wind from the north
         '<g class="o2">' + ''.join(f'<g class="nv-wind" style="animation-delay: {i * -0.5}s">{arrow(x, 24, x, 80, color="#5F8CA6", w=4, head=12)}</g>' for i, x in enumerate((420, 520, 620, 720, 820))) + '</g>',
         # step 3: satellites and their signals
         '<g class="o3">' + ''.join(f'<path class="flow" d="M{x},{y + 20} L{P3[0]:.1f},{P3[1]:.1f}" stroke="{BLUE}" stroke-width="2.6" fill="none"></path>' for x, y, _ in sats)
         + ''.join(satellite(*q) for q in sats)
         + f'<circle class="nv-fix" cx="{P3[0]:.1f}" cy="{P3[1]:.1f}" r="52" fill="none" stroke="{RUST}" stroke-width="2.8"></circle></g>', gyro(),
         # step 4: the glide slope seen from the side
         panel('o4', f'<path d="M44,400 Q70,378 104,392 T168,396 L200,406 H44 Z" fill="#A9BD9C"></path><path d="M44,406 H336" stroke="{N}" stroke-width="2"></path><path d="M286,406 H336" stroke="#3B4850" stroke-width="8"></path>'
               f'<path d="M318,402 V386 M313,388 H323" stroke="{RUST}" stroke-width="2.4"></path>'
               f'<path d="M{GS1[0] + 16},{GS1[1] - 4} L{GS0[0] - 12},{GS0[1] - 14} L{GS0[0] - 12},{GS0[1] + 12} Z" fill="{BLUE}" fill-opacity=".2"></path>'
               f'<path d="M{GS0[0]},{GS0[1]} L{GS1[0]},{GS1[1]}" stroke="{BLUE}" stroke-width="2.4" stroke-dasharray="7 5"></path>'
               f'<g class="nv-gs"><g transform="rotate({gs_a:.1f})">{side_plane(s=.7)}</g></g>', ' style="--d: 1.4s"'),
         f'<g class="nv-shade"><path d="{SHADOW}" fill="{N}" opacity=".2"></path></g>',
         '<g class="nv-plane">', f'<g class="o2"><path d="M0,-46 V-190" stroke="{BLUE}" stroke-width="3.4" stroke-dasharray="9 6"></path></g>', jet(), '</g>']
    L = [(560, 408, 'middle', 1, 1, 'wp'),
         (480, 128, 'middle', 2, 1.2, 'hdg'), (660, 404, 'middle', 2, 1.8, 'trk'), (840, 56, 'start', 2, .6, 'wind'),
         (520, 100, 'middle', 3, 1, 'gps'), (368, 404, 'start', 3, 1.8, 'ins'),
         (368, 412, 'start', 4, 1, 'loc'), (368, 368, 'start', 4, 1.8, 'gs')]
    o.append(labels('nv', L, cls={'hdg': 'nv-b', 'trk': 'nv-o'}))
    return wrap_svg(''.join(o))


def tr(p, deg):
    return f'translate({p[0]:.1f}px,{p[1]:.1f}px) rotate({deg:.1f}deg)'


S = '.an.an-nav'
CSS = ''.join([
    step_css(S, 4),
    f'{S} .nv-plane,{S} .nv-shade g,{S} .nv-shade path,{S} .nv-gs{{transform-box:view-box;transform-origin:0 0}}',
    # where the aircraft stands without motion, and how it moves while each step is current
    f'{S} .nv-shade{{transform:translate(9px,13px)}}{S} text.nv-b{{fill:#1F5C8C}}{S} text.nv-o{{fill:{RUST}}}{S} text.nv-scr{{font-size:17px;fill:#BFF3DA;stroke:none;letter-spacing:1px}}',
    f'{S} .nv-r0,{S} .nv-r1,{S} .nv-r2{{opacity:0}}{S}.r1 .nv-r1{{opacity:1}}{S}.c1 .nv-r1{{animation:nv-r1 9s linear infinite}}{S}.c1 .nv-r2{{animation:nv-r2 9s linear infinite}}@keyframes nv-r1{{0%,46%{{opacity:1}}48%,100%{{opacity:0}}}}@keyframes nv-r2{{0%,46%{{opacity:0}}48%,100%{{opacity:1}}}}',
    f'{S} .nv-box{{animation:nv-box 5s ease-in-out infinite}}@keyframes nv-box{{0%,100%{{transform:rotate(-9deg)}}50%{{transform:rotate(9deg)}}}}{S} .nv-spin{{animation:nv-spin .5s linear infinite}}@keyframes nv-spin{{to{{stroke-dashoffset:-16}}}}',
    f'{S}.r1 .nv-plane,{S}.r1 .nv-shade path{{transform:{tr(mid(W1, W2), B1)}}}{S}.r2 .nv-plane,{S}.r2 .nv-shade path{{transform:{tr(mid(W2, W3), B2 - CRAB)}}}',
    f'{S}.r3 .nv-plane,{S}.r3 .nv-shade path{{transform:{tr(P3, B2)}}}{S}.r4 .nv-plane,{S}.r4 .nv-shade path{{transform:{tr(mid(W3, T), B3)}}}',
    f'{S}.c1 .nv-plane,{S}.c1 .nv-shade path{{animation:nv-route 9s linear infinite}}@keyframes nv-route{{0%{{transform:{tr(W1, B1)}}}45%{{transform:{tr(W2, B1)}}}52%{{transform:{tr(W2, B2)}}}100%{{transform:{tr(W3, B2)}}}}}',
    f'{S}.c2 .nv-plane,{S}.c2 .nv-shade path{{animation:nv-crab 7s linear infinite}}@keyframes nv-crab{{from{{transform:{tr(W2, B2 - CRAB)}}}to{{transform:{tr(W3, B2 - CRAB)}}}}}',
    f'{S}.c4 .nv-plane,{S}.c4 .nv-shade path{{animation:nv-final 7s linear infinite}}@keyframes nv-final{{from{{transform:{tr(W3, B3)}}}to{{transform:{tr(T, B3)}}}}}',
    f'{S} .nv-gs{{transform:translate({GS0[0]}px,{GS0[1] - 6}px)}}{S}.c4 .nv-gs{{animation:nv-gs 7s linear infinite}}@keyframes nv-gs{{from{{transform:translate({GS0[0]}px,{GS0[1] - 6}px)}}to{{transform:translate({GS1[0] - 30}px,{GS1[1] - 17}px)}}}}',
    f'{S} .nv-wind{{animation:nv-wind 2s linear infinite}}@keyframes nv-wind{{from{{transform:translateY(-14px);opacity:0}}30%{{opacity:1}}to{{transform:translateY(22px);opacity:0}}}}',
    f'{S} .nv-fix{{transform-box:fill-box;transform-origin:50% 50%;animation:nv-fix 1.8s ease-out infinite}}@keyframes nv-fix{{from{{transform:scale(.3);opacity:1}}to{{transform:scale(1.3);opacity:0}}}}',
])

ENTRY = """{ id: 'nav', cls: 'an-nav', ms: 9000, words: ['waypoint', 'heading-track', 'ils', 'avionics'], title: t('Finding the way'), steps: [
      [t('Waypoints'), t('Airliners fly along routes made of waypoints: named points on the map, joined by straight legs like a dot-to-dot. The pilots load the route into the flight computer, which then steers the aircraft from one to the next.')],
      [t('Heading and track'), t('In a crosswind the aircraft points a little into the wind, so it does not drift off the line. Its heading, where the nose points, then differs from its track, the line it really follows over the ground.')],
      [t('Where am I?'), t('The aircraft knows its position from satellites (GPS), to within a few metres, and from its inertial system: gyros and accelerometers that feel every movement and need no outside help at all. Each one checks the other.')],
      [t('The ILS'), t('In cloud or fog, an instrument landing system guides the aircraft down. One radio beam, the localizer, lines it up with the runway; another, the glide slope, keeps it on a path about 3 degrees steep. Many airliners can even land themselves this way.')]] },"""

LABELS = ("nv_wp: t('Waypoints joined by straight legs'), nv_hdg: t('Heading: where the nose points'), nv_trk: t('Track: where it really goes'), "
          "nv_wind: t('Wind'), nv_gps: t('Satellites: GPS position'), nv_ins: t('Inertial: gyros feel every move'), "
          "nv_loc: t('Localizer: left and right'), nv_gs: t('Glide slope: about 3 degrees')")

TERMS = [
    ('waypoint', 'Systems', 'Waypoint', 'A named point on the map, often five letters long like a made-up word, that routes are built from. The flight computer flies the aircraft from one waypoint to the next.', None, ['waypoint', 'waypoints']),
    ('heading-track', 'Directions', 'Heading and track', 'Heading is where the nose points; track is the path the aircraft really makes over the ground. In a crosswind they differ, and the aircraft flies a little crabbed into the wind.', None, ['heading', 'crabbed']),
    ('ils', 'Airport and safety', 'Instrument landing system (ILS)', 'Radio beams from the runway that guide an aircraft down in cloud or fog. The localizer shows left and right of the centre line, the glide slope above or below a path about 3 degrees steep.', None, ['ILS', 'instrument landing system', 'localizer', 'glide slope']),
]
DEEP = r"""{
      eqs: [
        ['a = sin^2(Δφ ÷ 2) + cos φ_{1} cos φ_{2} sin^2(Δλ ÷ 2)', t('Great-circle distance, step 1'), t('a equals sine squared of delta phi over 2, plus cosine phi 1 times cosine phi 2 times sine squared of delta lambda over 2'),
          t('The haversine formula. The shortest way between two places on a sphere is part of a great circle, a circle with the same centre as the Earth. This first step works out a number between 0 and 1 from the two latitudes and longitudes.')],
        ['d = 2 R asin(√a)', t('Great-circle distance, step 2'), t('d equals 2 R times the arcsine of the square root of a'),
          t('The second step turns that number into a distance along the Earth’s surface. On a flat map the great circle looks curved, and its course changes along the way.')],
        ['sin WCA = W sin(θ_{w} − TC) ÷ TAS', t('The wind triangle: the correction'), t('sine of W C A equals W times sine of theta w minus T C, divided by T A S'),
          t('To stay on its course in a crosswind the aircraft points a little into the wind. Heading = TC + WCA.')],
        ['GS = TAS cos WCA − W cos(θ_{w} − TC)', t('The wind triangle: the ground speed'), t('G S equals T A S times cosine W C A minus W times cosine of theta w minus T C'),
          t('A headwind slows the aircraft over the ground and a tailwind speeds it up. The airspeed stays the same.')],
        ['y ≈ d × ε ÷ 60', t('The 1-in-60 rule'), t('y is about d times epsilon divided by 60'),
          t('Fly 1° off course and after 60 NM you are about 1 NM off to the side. Pilots use it to work out corrections in their heads.')],
        ['h = d tan 3°', t('The 3° glide path'), t('h equals d times the tangent of 3 degrees'),
          t('On an ILS approach the aircraft is about 318 ft above the runway for every nautical mile, which pilots round to 300. The rate of descent in feet per minute is about 5 times the ground speed in knots.')]],
      sym: [['φ', t('Latitude'), '°'], ['λ', t('Longitude'), '°'], ['R', t('Radius of the Earth, 6,371 km'), 'm'], ['d', t('Distance'), 'm, NM'], ['a', t('An in-between value, from 0 to 1'), '–'],
        ['TC', t('True course: the direction of the line on the map'), '°'], ['WCA', t('Wind correction angle'), '°'], ['θ_{w}', t('Direction the wind blows from'), '°'], ['W', t('Wind speed'), 'kt'],
        ['TAS', t('True airspeed'), 'kt'], ['GS', t('Ground speed'), 'kt'], ['y', t('Distance off course, to the side'), 'NM'], ['ε', t('Course error'), '°'], ['h', t('Height above the runway'), 'ft']],
      exH: t('Worked example: Istanbul to Amsterdam'),
      ex: [t('Istanbul Airport lies at about 41.3° N, 28.8° E, and Amsterdam Schiphol at about 52.3° N, 4.8° E. The great circle between them is 2,184 km (1,179 NM) long, and the course at the start is about 312°.'),
        t('The aircraft cruises at a true airspeed of 450 kt, with the wind from 270° at 80 kt: sin WCA = 80 × sin(270° − 312°) ÷ 450, so WCA ≈ −6.8°. The heading is about 305°: the nose points 7° left of the course.'),
        t('Ground speed: GS = 450 × cos 6.8° − 80 × cos 42° ≈ 447 − 59 ≈ 387 kt. Most of the wind blows against the aircraft.'),
        t('The flight takes about 3 h 3 min in the air instead of 2 h 37 min with no wind. That is the cruise only; with taxiing, climb and descent the real flight is longer.'),
        t('Along a great circle the course slowly changes, and real routes follow airways from waypoint to waypoint, so the distance flown is a little longer than 2,184 km.')],
      calc: { note: t('Change the airspeed, the course and the wind. The values start at the worked example; the time is for the Istanbul–Amsterdam distance.'),
        inputs: [{ k: 'tas', label: t('True airspeed'), min: 100, max: 550, step: 5, val: 450, unit: 'kt' },
          { k: 'tc', label: t('Course'), min: 0, max: 359, step: 1, val: 312, unit: 'hdg' },
          { k: 'wd', label: t('Wind from'), min: 0, max: 355, step: 5, val: 270, unit: 'hdg' },
          { k: 'ws', label: t('Wind speed'), min: 0, max: 150, step: 5, val: 80, unit: 'kt' }],
        run: (x, U) => { const W = U.P.wind(x.tas, x.tc, x.wd, x.ws), D = U.P.gc(41.275, 28.752, 52.308, 4.764).d;
          if (!W.ok) return { rows: [[t('Heading'), '–'], [t('Wind correction'), '–'], [t('Ground speed'), '–'], [t('Time, Istanbul–Amsterdam'), '–']],
            warn: true, say: t('The wind is too strong to hold this course.') };
          const time = D / (W.gs * 1852 / 3600), calm = D / (x.tas * 1852 / 3600), head = x.ws * Math.cos((x.wd - x.tc) * Math.PI / 180), a = Math.abs(W.wca);
          const corr = a < 0.05 ? '0°' : U.nf(a, 1) + '° ' + (W.wca < 0 ? t('left') : t('right'));
          return { rows: [[t('Heading'), U.hdg(W.hdg)], [t('Wind correction'), corr], [t('Ground speed'), U.nf(W.gs) + ' kt · ' + U.nf(W.gs * 1.852) + ' ' + t('km/h')],
            [t('Time, Istanbul–Amsterdam'), U.hm(time)]], warn: false,
            say: head > 50 ? tf(t('A headwind of {w} kt: the flight takes {m} min longer than with no wind.'), { w: U.nf(head), m: U.nf((time - calm) / 60) })
              : head < -50 ? tf(t('A tailwind of {w} kt: the flight takes {m} min less than with no wind.'), { w: U.nf(-head), m: U.nf((calm - time) / 60) })
              : a < 0.05 ? t('No crosswind: the aircraft points straight along its course.')
              : tf(t('The aircraft points {a}° into the wind to stay on its track.'), { a: U.nf(a, 1) }) }; } },
      src: [[t('FAA: Pilot’s Handbook of Aeronautical Knowledge (FAA-H-8083-25)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/phak', t('the chapter on navigation: the wind triangle')],
        [t('FAA: Instrument Flying Handbook (FAA-H-8083-15B)'), 'https://www.faa.gov/sites/faa.gov/files/regulations_policies/handbooks_manuals/aviation/FAA-H-8083-15B.pdf', t('a large PDF; the ILS and the 3° glide path')],
        [t('Movable Type Scripts: Calculate distance and bearing between two latitude/longitude points'), 'https://www.movable-type.co.uk/scripts/latlong.html', t('the haversine formula')]] }"""


QUIZ = r"""[
  [t('What is a waypoint?'), t('A named point on the map that a route is made of.'),
   [t('A radio mast the aircraft must fly over.'), t('A place to refuel.'), t('The centre line of the runway.')],
   t('Routes join waypoints with straight legs, and the flight computer steers from one to the next.'), 1],
  [t('With the wind from the left, where does the nose point?'), t('A little left of the track, into the wind.'),
   [t('Right of the track.'), t('Straight along the track.'), t('Straight into the wind.')],
   t('Pointing slightly into the wind cancels the drift: this is the wind correction angle.'), 2],
  [t('The aircraft flies into a headwind. What changes?'), t('The ground speed falls; the airspeed stays the same.'),
   [t('The airspeed falls.'), t('Nothing.'), t('The aircraft climbs.')],
   t('The wings feel only the air around them; the wind just carries that air over the ground.'), 2],
  [t('How does an airliner know where it is?'), t('From satellites (GPS) and its inertial system, working together.'),
   [t('Only from the compass.'), t('Only from radio beacons.'), t('Air traffic control tells it all the time.')],
   t('GPS is very accurate, and the inertial system keeps working if the satellite signals are lost.'), 3],
  [t('On a 3° glide path, how high is the aircraft 3 NM from the runway?'), t('About 950 ft.'),
   [t('About 3,000 ft.'), t('About 300 ft.'), t('About 9,000 ft.')],
   t('A 3° path drops about 318 ft for each nautical mile: 3 × 318 ≈ 950 ft.'), 4]]"""

if __name__ == '__main__':
    install('nav', svg(), CSS, ENTRY, LABELS, 4, TERMS, DEEP, quiz=QUIZ)
