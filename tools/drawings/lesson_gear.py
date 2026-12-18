"""How it works: landing gear and brakes (an-gear). Step 1 a main leg cut open, step 2 the legs folding away seen from the
front, steps 3 to 5 an airliner slowing down on the runway, step 6 a wheel cut open to show the brake discs.

    python3 tools/drawings/lesson_gear.py
"""
import math
import random

from lessonkit import N, SKIN, WING, SURF, NAC, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, GREY, sky, labels, step_css, arrow, force, wrap_svg, install

OIL, GAS, TYRE, TAR, HOT = '#D9A441', '#DCEAF2', '#2A333A', '#9AA4A8', '#F07A2B'


def dots(seed, n, x0, y0, x1, y1, col=BLUE, r=2.6):
    rnd = random.Random(seed)
    return ''.join(f'<circle cx="{rnd.uniform(x0, x1):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{r}" fill="{col}"></circle>' for _ in range(n))


def leg():
    """A main leg from the front, cut open; the aircraft (ge-sink) sinks on to the wheels, which stay on the runway."""
    c = 300
    tyre = lambda x: f'<rect x="{x}" y="274" width="46" height="116" rx="17" fill="{TYRE}" stroke="{N}" stroke-width="2"></rect><rect x="{x + 6}" y="306" width="34" height="52" rx="4" fill="{GREY}"></rect>'
    zx, zy, zr = 760, 214, 132
    return (f'<rect x="0" y="390" width="1000" height="50" fill="{TAR}"></rect>'
            f'<g class="ge-sink"><path d="M-10,-60 H600 C560,10 470,52 380,58 H220 C120,52 40,34 -10,20 Z" fill="{SKIN}" stroke="{N}" stroke-width="3"></path>'
            f'<rect x="{c - 39}" y="52" width="78" height="186" rx="6" fill="{SURF}" stroke="{N}" stroke-width="2.6"></rect><rect x="{c - 28}" y="64" width="56" height="174" fill="{GAS}"></rect>'
            f'<rect x="{c - 28}" y="150" width="56" height="88" fill="{OIL}"></rect><rect class="ge-oil" x="{c - 28}" y="112" width="56" height="38" fill="{OIL}"></rect>{dots(4, 16, c - 23, 69, c + 23, 98)}'
            f'<path d="M{c - 28},150 H{c - 6} M{c + 6},150 H{c + 28}" stroke="{N}" stroke-width="8"></path></g>'
            f'<rect x="{c - 27}" y="206" width="54" height="134" fill="#F3F6F7" stroke="{N}" stroke-width="2.4"></rect><rect x="{c - 96}" y="324" width="192" height="16" rx="5" fill="{GREY}" stroke="{N}" stroke-width="2"></rect>{tyre(c - 112)}{tyre(c + 66)}'
            # the small hole, enlarged
            f'<path d="M330,160 L{zx - 120},{zy - 54} M330,172 L{zx - 120},{zy + 54}" stroke="{N}" stroke-width="1.6" stroke-dasharray="6 5"></path><clipPath id="gezm"><circle cx="{zx}" cy="{zy}" r="{zr}"></circle></clipPath>'
            f'<g clip-path="url(#gezm)"><rect x="{zx - zr}" y="{zy - zr}" width="{2 * zr}" height="{2 * zr}" fill="{GAS}"></rect>{dots(9, 34, zx - zr, zy - zr, zx + zr, zy - 74, r=4)}<rect x="{zx - zr}" y="{zy - 62}" width="{2 * zr}" height="{zr + 62}" fill="{OIL}"></rect>'
            f'<path d="M{zx - zr},{zy + 20} H{zx - 18} M{zx + 18},{zy + 20} H{zx + zr}" stroke="{N}" stroke-width="22"></path>'
            + ''.join(f'<path class="flow" d="M{zx + s * 70},{zy + 108} Q{zx + s * 8},{zy + 70} {zx + s * 6},{zy + 20} Q{zx + s * 6},{zy - 26} {zx + s * 46},{zy - 48}" stroke="#FFFFFF" stroke-width="4" fill="none"></path>' for s in (-1, 1))
            + f'</g><circle cx="{zx}" cy="{zy}" r="{zr}" fill="none" stroke="{N}" stroke-width="4"></circle>')


def front():
    """The aircraft from the front, its legs folding up and down, and the three lights."""
    c, y = 390, 176
    main = lambda s: (f'<g class="ge-leg{"L" if s < 0 else "R"}" style="transform-origin: {c + s * 122}px 222px"><path d="M{c + s * 122},222 V316 M{c + s * 100},226 L{c + s * 120},276" stroke="{GREY}" stroke-width="10" stroke-linecap="round"></path>'
                      f'<rect x="{c + s * 122 - 25}" y="286" width="18" height="54" rx="7" fill="{TYRE}"></rect><rect x="{c + s * 122 + 7}" y="286" width="18" height="54" rx="7" fill="{TYRE}"></rect></g>')
    wing = lambda s: (f'<path d="M{c + s * 60},206 L{c + s * 372},150 L{c + s * 372},158 L{c + s * 60},246 Z" fill="{WING}" stroke="{N}" stroke-width="2.4"></path>'
                      f'<circle cx="{c + s * 212}" cy="236" r="38" fill="{NAC}" stroke="{N}" stroke-width="2.4"></circle><circle cx="{c + s * 212}" cy="236" r="28" fill="{FIN}"></circle><circle cx="{c + s * 212}" cy="236" r="7" fill="{GREY}"></circle>')
    lamp = lambda x, yy: f'<circle cx="{x}" cy="{yy}" r="17" fill="#22303A" stroke="{GREY}" stroke-width="3"></circle><circle class="ge-lamp" cx="{x}" cy="{yy}" r="14" fill="#4FD07F"></circle>'
    return (main(-1) + main(1)
            + f'<g class="ge-legN" style="transform-origin: {c}px 250px"><path d="M{c},250 V322" stroke="{GREY}" stroke-width="8"></path><rect x="{c - 17}" y="298" width="13" height="42" rx="5" fill="{TYRE}"></rect><rect x="{c + 4}" y="298" width="13" height="42" rx="5" fill="{TYRE}"></rect></g>'
            + f'<path d="M{c - 4},92 L{c - 3},20 H{c + 3} L{c + 4},92 Z" fill="{FIN}"></path><path d="M{c - 130},112 H{c + 130}" stroke="{N}" stroke-width="5"></path>' + wing(-1) + wing(1)
            + f'<circle cx="{c}" cy="{y}" r="88" fill="{SKIN}" stroke="{N}" stroke-width="3"></circle><path d="M{c - 48},150 Q{c},122 {c + 48},150 L{c + 40},170 Q{c},156 {c - 40},170 Z" fill="{FIN}"></path>'
            + f'<rect x="800" y="206" width="164" height="140" rx="14" fill="#2B3A45" stroke="{N}" stroke-width="3"></rect>' + lamp(882, 244) + lamp(842, 302) + lamp(922, 302))


def runway():
    """An airliner rolling to the right, about 520 long, with its wheels on the runway at y = 356."""
    w = lambda x, r: f'<circle cx="{x}" cy="{356 - r}" r="{r}" fill="{TYRE}" stroke="{N}" stroke-width="2"></circle><circle cx="{x}" cy="{356 - r}" r="{r * .45:.0f}" fill="{GREY}"></circle>'
    return (f'<rect x="0" y="352" width="1000" height="88" fill="{TAR}"></rect><path class="ge-dash" d="M0,404 H1000" stroke="#FFFFFF" stroke-width="7" stroke-dasharray="60 40"></path>'
            '<g class="ge-smoke">' + ''.join(f'<circle class="ge-puff" style="animation-delay: {d}s" cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF"></circle>' for x, y, r, d in ((392, 336, 20, 0), (366, 328, 26, .4), (336, 318, 32, .8), (300, 308, 36, 1.2))) + '</g>'
            f'<path d="M424,268 V336 M690,276 V338" stroke="{GREY}" stroke-width="9"></path>{w(414, 19)}{w(440, 19)}{w(690, 14)}'
            f'<path d="M236,206 L196,104 H236 L312,198 Z" fill="{FIN}" stroke="{N}" stroke-width="2.4"></path>'
            f'<path d="M202,212 C240,196 290,192 340,192 H660 C710,192 752,216 764,240 C760,262 716,278 660,280 H380 C310,278 240,240 202,224 Z" fill="{SKIN}" stroke="{N}" stroke-width="3"></path>'
            f'<path d="M706,206 L738,222 L728,232 L698,224 Z" fill="{FIN}"></path>' + ''.join(f'<rect x="{x}" y="222" width="9" height="14" rx="4" fill="{FIN}"></rect>' for x in range(330, 680, 24))
            + f'<path d="M196,222 L262,220 L246,232 L190,232 Z" fill="{WING}" stroke="{N}" stroke-width="2"></path>'
            f'<path d="M520,268 L384,252 L350,258 L372,268 L470,282 Z" fill="{WING}" stroke="{N}" stroke-width="2.4"></path><g class="ge-spoil" style="transform-origin: 452px 260px"><path d="M452,260 L404,254" stroke="{ORANGE}" stroke-width="8" stroke-linecap="round"></path></g>'
            f'<rect x="470" y="280" width="98" height="46" rx="20" fill="{NAC}" stroke="{N}" stroke-width="2.6"></rect><path d="M556,284 Q570,303 556,322" stroke="{N}" stroke-width="3" fill="none"></path>')


def wet():
    """The tyre lifted by a wedge of water, enlarged."""
    x, y, r = 846, 150, 116
    return (f'<rect x="0" y="348" width="1000" height="10" fill="{BLUE}" opacity=".7"></rect>' + ''.join(f'<path class="flow" d="M{a},350 q-40,-26 -84,-20" stroke="{BLUE}" stroke-width="4" fill="none"></path>' for a in (398, 680))
            + f'<path d="M456,334 L{x - 92},{y + 72}" stroke="{N}" stroke-width="1.6" stroke-dasharray="6 5"></path><clipPath id="gewz"><circle cx="{x}" cy="{y}" r="{r}"></circle></clipPath><g clip-path="url(#gewz)"><rect x="{x - r}" y="{y - r}" width="{2 * r}" height="{2 * r}" fill="#EEF3F5"></rect>'
            f'<rect x="{x - r}" y="{y + 72}" width="{2 * r}" height="60" fill="{TAR}"></rect><path d="M{x - r},{y + 62} H{x - 20} L{x + 62},{y + 44} H{x + r} V{y + 72} H{x - r} Z" fill="{BLUE}"></path>'
            f'<circle cx="{x - 4}" cy="{y - 36}" r="94" fill="{TYRE}" stroke="{N}" stroke-width="3"></circle><circle cx="{x - 4}" cy="{y - 36}" r="44" fill="{GREY}"></circle>'
            f'{arrow(x - 4, y + 68, x - 4, y + 18, color="#FFFFFF", w=5, head=14)}</g><circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{N}" stroke-width="4"></circle>')


def brake():
    """A wheel cut through its axle, with the stack of brake discs, and a whole wheel glowing on the right."""
    cx, cy = 300, 222
    half = lambda s: (f'<g transform="translate({cx},{cy}) scale(1,{s})"><path d="M-84,-104 C-112,-150 -84,-186 0,-186 C84,-186 112,-150 84,-104 Z" fill="{TYRE}" stroke="{N}" stroke-width="3"></path><path d="M-64,-112 C-84,-146 -58,-166 0,-166 C58,-166 84,-146 64,-112 Z" fill="{GAS}"></path>'
                      f'<path d="M-88,-118 H-76 V-104 H76 V-118 H88 V-90 H70 L62,-26 H40 L46,-90 H-88 Z" fill="{SURF}" stroke="{N}" stroke-width="2.4"></path><rect x="50" y="-114" width="12" height="26" rx="3" fill="{YELLOW}" stroke="{N}" stroke-width="2"></rect>'
                      + ''.join(f'<rect class="ge-hot" x="{-62 + i * 13}" y="{-84 if i % 2 == 0 else -76}" width="10" height="{52 if i % 2 == 0 else 56}" fill="{HOT if i % 2 == 0 else "#C9531E"}" stroke="{N}" stroke-width="1.2"></rect>' for i in range(8))
                      + f'<rect x="-112" y="-70" width="34" height="32" rx="4" fill="{GREY}" stroke="{N}" stroke-width="2"></rect><path class="ge-push" d="M-78,-54 H-64" stroke="{N}" stroke-width="10"></path></g>')
    wx, wy = 760, 214
    return (half(1) + half(-1) + f'<rect x="{cx - 150}" y="{cy - 20}" width="226" height="40" rx="8" fill="{WING}" stroke="{N}" stroke-width="2.6"></rect><path d="M{cx - 170},{cy} H{cx + 100}" stroke="{N}" stroke-width="1.4" stroke-dasharray="14 5 3 5"></path>'
            f'<circle cx="{wx}" cy="{wy}" r="150" fill="{TYRE}" stroke="{N}" stroke-width="3"></circle><circle cx="{wx}" cy="{wy}" r="94" fill="{SURF}" stroke="{N}" stroke-width="3"></circle>'
            + ''.join(f'<circle class="ge-hot" cx="{wx + 62 * math.cos(a):.0f}" cy="{wy + 62 * math.sin(a):.0f}" r="15" fill="{HOT}" stroke="{N}" stroke-width="2"></circle>' for a in (i * math.pi / 4 for i in range(8)))
            + f'<circle cx="{wx}" cy="{wy}" r="28" fill="{GREY}" stroke="{N}" stroke-width="2.4"></circle>'
            + ''.join(f'<path class="ge-heat" style="animation-delay: {i * .4}s" d="M{wx - 60 + i * 60},58 q-10,-10 0,-20 q10,-10 0,-20" stroke="{ORANGE}" stroke-width="4" fill="none" stroke-linecap="round"></path>' for i in range(3)))


def svg():
    o = [sky(), f'<g class="ge-s1">{leg()}</g>', f'<g class="ge-s2">{front()}</g>',
         f'<g class="ge-s3">{runway()}',
         f'<g class="ge-w">{force(427, 128, 427, 182, RUST)}<path d="M566,170 L434,230" stroke="{N}" stroke-width="1.6" stroke-dasharray="6 5"></path></g>',
         f'<g class="ge-f">{force(402, 376, 290, 376, RUST)}{force(398, 238, 300, 238, ORANGE)}' + ''.join(arrow(566, y, 650, y + d, color=BLUE, w=4, head=13) for y, d in ((290, -8), (304, 0), (318, 8))) + '</g>',
         f'<g class="ge-wet">{wet()}</g></g>', f'<g class="ge-s6">{brake()}</g>']
    L = [(356, 92, 'start', 1, .6, 'gas'), (760, 180, 'middle', 1, 1.2, 'oil'), (760, 380, 'middle', 1, 1.8, 'hole'),
         (390, 388, 'middle', 2, .4, 'fold'), (882, 190, 'middle', 2, 1, 'green'),
         (120, 300, 'middle', 3, .4, 'puff'), (427, 112, 'middle', 3, 1.6, 'weight'), (572, 172, 'start', 3, .9, 'spoil'),
         (276, 382, 'end', 4, .4, 'brakes'), (190, 262, 'middle', 4, 1, 'drag'), (664, 310, 'start', 4, 1.6, 'rev'),
         (846, 292, 'middle', 5, .6, 'lift'), (440, 60, 'middle', 5, 1.2, 'slip'),
         (300, 432, 'middle', 6, .4, 'discs'), (404, 106, 'start', 6, 1, 'plug'), (760, 404, 'middle', 6, 1.6, 'glow')]
    o.append(labels('ge', L))
    return wrap_svg(''.join(o))


S = '.an.an-gear'
show = lambda cls, steps: f'{S} .{cls}{{opacity:0;transition:opacity .7s}}' + ','.join(f'{S}.c{k} .{cls}' for k in steps) + '{opacity:1}'
CSS = ''.join([
    step_css(S, 6),
    show('ge-s1', [1]), show('ge-s2', [2]), show('ge-s3', [3, 4, 5]), show('ge-s6', [6]), show('ge-smoke', [3]), show('ge-w', [3]), show('ge-f', [4]), show('ge-wet', [5]),
    f'{S} .ge-sink{{transform:translateY(12px);animation:ge-sink 4.5s ease-in-out infinite}}@keyframes ge-sink{{0%,12%{{transform:translateY(0)}}34%{{transform:translateY(40px)}}56%{{transform:translateY(16px)}}72%,88%{{transform:translateY(24px)}}100%{{transform:translateY(0)}}}}',
    f'{S} .ge-oil{{transform-box:fill-box;transform-origin:50% 100%;animation:ge-oil 4.5s ease-in-out infinite}}@keyframes ge-oil{{0%,12%,100%{{transform:scaleY(.3)}}34%{{transform:scaleY(1.2)}}56%{{transform:scaleY(.66)}}72%,88%{{transform:scaleY(.84)}}}}',
    ''.join(f'{S} .ge-leg{k}{{transform-box:view-box;animation:ge-leg{k} 8s ease-in-out infinite}}@keyframes ge-leg{k}{{0%,16%,88%,100%{{transform:none}}40%,62%{{transform:{v}}}}}' for k, v in (('L', 'rotate(-90deg)'), ('R', 'rotate(90deg)'), ('N', 'scaleY(0)'))),
    f'{S} .ge-lamp{{animation:ge-lamp 8s linear infinite}}@keyframes ge-lamp{{0%,16%,89%,100%{{opacity:1}}18%,87%{{opacity:0}}}}',
    f'{S} .ge-dash{{animation:ge-dash .7s linear infinite}}{S}.c4 .ge-dash{{animation-duration:1.4s}}@keyframes ge-dash{{to{{stroke-dashoffset:100}}}}',
    f'{S} .ge-puff{{transform-box:fill-box;transform-origin:50% 50%;animation:ge-puff 1.8s ease-out infinite both}}@keyframes ge-puff{{0%{{transform:scale(.3);opacity:0}}25%{{opacity:.9}}100%{{transform:translate(-60px,-14px) scale(1.3);opacity:0}}}}',
    f'{S} .ge-spoil{{transform-box:view-box;transform:none;transition:transform .9s .5s ease-out}}{S}.r3 .ge-spoil{{transform:rotate(44deg)}}',
    f'{S} .ge-hot{{animation:ge-hot 2.4s ease-in-out infinite alternate}}@keyframes ge-hot{{from{{opacity:.55}}to{{opacity:1}}}}',
    f'{S} .ge-push{{animation:ge-push 1.6s ease-in-out infinite alternate}}@keyframes ge-push{{from{{transform:translateX(-5px)}}to{{transform:none}}}}',
    f'{S} .ge-heat{{animation:ge-heat 1.8s ease-in-out infinite}}@keyframes ge-heat{{0%{{transform:translateY(8px);opacity:0}}50%{{opacity:1}}100%{{transform:translateY(-8px);opacity:0}}}}',
])

ENTRY = """{ id: 'gear', cls: 'an-gear', ms: 9500, words: ['landing-gear', 'shock-absorber', 'anti-skid', 'reverse-thrust', 'aquaplaning'], title: t('Landing gear and brakes'), steps: [
      [t('Legs that give'), t('Each leg is a tube sliding inside another tube, with gas and oil inside. On touchdown the gas is squeezed like a spring, and the oil, forced through a small hole, stops the aircraft bouncing.')],
      [t('Folding away'), t('Wheels in the wind make a lot of drag, so hydraulics fold them into bays after take-off. Three green lights tell the pilots that every leg is down and locked. If the hydraulics fail, the legs can still drop by their own weight.')],
      [t('Touchdown'), t('The tyres go from standing still to landing speed in a moment, which is the puff of smoke you see. The spoilers rise at once, so the weight moves from the wings to the wheels and the brakes can grip.')],
      [t('Three ways to slow down'), t('The wheel brakes do most of the work. The spoilers add drag, and reverse thrust turns part of the engines’ air forward, which helps most at high speed. Anti-skid eases a brake just before its wheel locks.')],
      [t('A wet runway'), t('At speed, water can lift the tyre off the surface, like a water-ski. The brakes then do almost nothing. Grooves in the tyres and in many runways let the water out.')],
      [t('Hot brakes'), t('Most of the energy of movement turns to heat in the brake discs. After a hard stop they can glow, so crews let them cool. If a wheel gets too hot, plugs in it melt and let the tyre down gently before it can burst.')]] },"""

LABELS = ("ge_gas: t('Gas: the spring'), ge_oil: t('Oil'), ge_hole: t('Forced through a small hole'), ge_fold: t('The legs fold into the belly'), ge_green: t('Down and locked'), "
          "ge_puff: t('Tyres spin up'), ge_weight: t('Weight on the wheels'), ge_spoil: t('Spoilers up'), ge_brakes: t('Wheel brakes'), ge_drag: t('Spoiler drag'), ge_rev: t('Reverse thrust'), "
          "ge_lift: t('Water lifts the tyre'), ge_slip: t('No grip, no braking'), ge_discs: t('Brake discs, pressed together'), ge_plug: t('Plug that melts'), ge_glow: t('Movement turned to heat')")

TERMS = [
    ('shock-absorber', 'Systems', 'Shock absorber', 'The part of a landing gear leg that softens the touchdown: one tube slides in another, squeezing gas like a spring while oil passes through a small hole and stops the bounce.', ['narrowbody', 'side', 20], ['shock absorber', 'shock absorbers']),
    ('anti-skid', 'Systems', 'Anti-skid', 'A system that feels when a braked wheel is about to lock and eases that brake for a moment, so the tyre keeps its grip.', None, ['anti-skid']),
    ('reverse-thrust', 'Engines', 'Reverse thrust', 'Engine air turned forward after touchdown to help slow the aircraft. On a turbofan, usually only the bypass air is turned.', None, ['reverse thrust']),
    ('aquaplaning', 'Airport and safety', 'Aquaplaning', 'When a tyre rides up on a layer of water and loses its grip. It can happen at high speed on a wet runway. Also called hydroplaning.', None, ['aquaplaning', 'hydroplaning']),
]
DEEP = r"""{
      eqs: [
        ['E = ½ m V^2', t('Energy to take out'), t('E equals one half m V squared'),
          t('The energy grows with the square of the speed, so a landing 10% faster must lose 21% more energy.')],
        ['d = V^2 ÷ (2 a)', t('Stopping distance'), t('d equals V squared divided by 2 a'),
          t('For a steady deceleration a. The distance on the runway also grows with the square of the speed.')],
        ['F_{max} = μ (W − L)', t('The most the brakes can do'), t('F max equals mu times W minus L'),
          t('Only the weight pressing on the braked wheels gives grip. Lift still left on the wings takes it away.')],
        ['V_p ≈ 9 √p', t('Aquaplaning speed'), t('V p is about 9 times the square root of p'),
          t('The speed is in knots and the tyre pressure p in psi. It is an estimate for a rolling tyre on standing water; a wheel that is not yet turning can start to slide at a lower speed.')]],
      sym: [['E', t('Energy of movement'), 'J'], ['m', t('Landing mass'), 'kg'], ['V', t('Touchdown speed'), 'm/s'], ['a', t('Deceleration'), 'm/s²'], ['μ', t('Grip between tyre and runway'), '—'],
        ['W, L', t('Weight, and lift still left'), 'N'], ['p', t('Tyre pressure'), 'psi']],
      words: t('Reverse thrust and autobrake: the published landing distances for a dry runway normally leave reverse thrust out, so using it gives an extra margin. With autobrake the system holds a chosen deceleration. Adding reverse thrust then does not shorten the stop; it lets the brakes do less and stay cooler.'),
      exH: t('Worked example: a 66 t narrow-body touches down at 135 kt'),
      ex: [t('135 kt is 69.4 m/s. E = ½ × 66,000 × 69.4^2 ≈ 159 MJ, as much as 275 cars of 1.5 t driving at 100 km/h.'),
        t('Slowing at a steady 2 m/s² takes 35 s and about 1,206 m, and needs an average force of 132 kN.'),
        t('Take μ = 0.4, a round figure for a dry runway, and 92% of the weight on the braked main wheels. With no lift left, the brakes can give about 238 kN.'),
        t('While the wings still carry 80% of the weight, they can give only about 48 kN. That is what the spoilers are for.'),
        t('With a tyre pressure of 200 psi, V_p ≈ 9 × √200 ≈ 127 kt: on standing water the first part of the roll has little grip.')],
      calc: { note: t('A steady deceleration from touchdown to a stop. The values start at the worked example.'),
        inputs: [{ k: 'm', label: t('Landing mass'), min: 40, max: 400, step: 1, val: 66, unit: 't' },
          { k: 'v', label: t('Touchdown speed'), min: 100, max: 170, step: 1, val: 135, unit: 'kt' },
          { k: 'a', label: t('Deceleration'), min: 1, max: 4, step: 0.1, val: 2, unit: 'ms2' },
          { k: 'p', label: t('Tyre pressure'), min: 100, max: 240, step: 5, val: 200, unit: 'psi' }],
        run: (x, U) => { const r = U.P.stop(x.m * 1000, x.v * 1852 / 3600, x.a), car = 0.5 * 1500 * Math.pow(100 / 3.6, 2), vp = U.P.aqua(x.p), over = x.v > vp;
          const rows = [[t('Energy to take out'), U.nf(r.e / 1e6) + ' MJ'], [t('The same as cars at 100 km/h'), U.nf(r.e / car)], [t('Stopping distance'), U.nf(r.d) + ' m'], [t('Time to stop'), U.nf(r.t) + ' s'],
            [t('Average force'), U.kN(r.f)], [t('Aquaplaning speed'), U.nf(vp) + ' kt']];
          return { rows, warn: over,
            say: over ? t('The touchdown is above the aquaplaning speed: with standing water on the runway, the first part of the roll has little grip.')
              : t('The touchdown is below the aquaplaning speed, so the tyres should cut through the water. A wet runway is still more slippery than a dry one.') }; } },
      src: [[t('NASA TN D-2056: Phenomena of Pneumatic Tire Hydroplaning (Horne and Dreher)'), 'https://ntrs.nasa.gov/citations/19640000612', t('where the 9 √p rule comes from')],
        [t('FAA: Aviation Maintenance Technician Handbook—Airframe (FAA-H-8083-31B)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/FAA-H-8083-31B_Aviation_Maintenance_Technician_Handbook.pdf', t('a large PDF; the chapter on landing gear systems')],
        [t('FAA: Airplane Flying Handbook (FAA-H-8083-3)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/airplane_handbook', t('spoilers, brakes and reverse thrust on landing')]] }"""

QUIZ = r"""[
  [t('Why do the spoilers rise right after touchdown?'), t('To put the weight on the wheels so the brakes can grip.'),
   [t('To cool the brakes.'), t('To lift the nose.'), t('To make more lift.')],
   t('While the wings still carry the weight, the tyres have little grip and the brakes can do very little.'), 3],
  [t('An aircraft lands at twice the speed. How much more energy must be taken out?'), t('Four times as much.'),
   [t('Twice as much.'), t('The same.'), t('Eight times as much.')],
   t('The energy of movement grows with the square of the speed, and most of it ends up as heat in the brakes.'), 6],
  [t('What does anti-skid do?'), t('It eases a brake just before its wheel locks.'),
   [t('It spreads sand on the runway.'), t('It steers the nose wheel.'), t('It warms the tyres.')],
   t('A rolling tyre grips better than a sliding one, and it does not wear flat.'), 4],
  [t('How can the wheels come down if the hydraulics fail?'), t('The locks are released and the legs drop by their own weight.'),
   [t('They cannot come down.'), t('The passengers push them down.'), t('The engines blow them down.')],
   t('Once the locks let go, the heavy legs fall and lock in place.'), 2],
  [t('When does reverse thrust help most?'), t('Just after touchdown, at high speed.'),
   [t('When the aircraft has nearly stopped.'), t('In the cruise.'), t('While parked at the gate.')],
   t('At high speed the brakes have the least grip and reverse thrust has the most effect.'), 4]]"""

if __name__ == '__main__':
    install('gear', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
