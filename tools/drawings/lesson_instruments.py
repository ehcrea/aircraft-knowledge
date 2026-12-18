"""How it works: the flight instruments (an-inst). On the right, the six round dials of a light aircraft, which turn into
an airliner's screen in the last step; on the left, what each of them feels: the pitot tube and static port, the air
thinning with height, and a gyro that holds still while the aircraft banks.

    python3 tools/drawings/lesson_instruments.py
"""
import math

from lessonkit import N, SKIN, WING, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, GROUND, GREY, sky, cloud, labels, keep, step_css, k_css, arrow, wrap_svg, install

FACE, CREAM, PANEL = '#14212B', '#F3F0E8', '#2B3A45'
R = 78
DX, DY = [485, 680, 875], [112, 312]
POS = {'asi': (0, 0), 'ai': (1, 0), 'alt': (2, 0), 'tc': (0, 1), 'hi': (1, 1), 'vsi': (2, 1)}
at = lambda k: (DX[POS[k][0]], DY[POS[k][1]])
pol = lambda x, y, r, a: (x + r * math.sin(math.radians(a)), y - r * math.cos(math.radians(a)))


def ticks(x, y, angles, r0=R - 14, r1=R - 6, w=2):
    return '<path d="' + ' '.join('M{:.1f},{:.1f} L{:.1f},{:.1f}'.format(*pol(x, y, r0, a), *pol(x, y, r1, a)) for a in angles) + f'" stroke="{CREAM}" stroke-width="{w}"></path>'


def num(x, y, a, s, r=R - 27):
    px, py = pol(x, y, r, a)
    return f'<text x="{px:.1f}" y="{py + 5:.1f}" text-anchor="middle" class="in-n">{s}</text>'


def arc(x, y, a0, a1, color, r=R - 4):
    (x0, y0), (x1, y1) = pol(x, y, r, a0), pol(x, y, r, a1)
    return f'<path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 {int(a1 - a0 > 180)} 1 {x1:.1f},{y1:.1f}" stroke="{color}" stroke-width="5" fill="none"></path>'


def needle(x, y, cls, ln=R - 20, w=4, color=CREAM):
    return (f'<g class="{cls}" style="transform-origin: {x}px {y}px"><path d="M{x - w},{y + 12} L{x},{y - ln} L{x + w},{y + 12} Z" fill="{color}"></path></g>'
            f'<circle cx="{x}" cy="{y}" r="6" fill="{GREY}"></circle>')


def small_plane(x, y, cls, w=52):
    """An aircraft from behind, as a symbol."""
    return f'<g class="{cls}" style="transform-origin: {x}px {y}px"><path d="M{x - w},{y} H{x + w} M{x},{y} V{y - 18}" stroke="{CREAM}" stroke-width="5" stroke-linecap="round"></path><circle cx="{x}" cy="{y}" r="8" fill="{CREAM}"></circle></g>'


def dial(k, inner, ring):
    x, y = at(k)
    return (f'<g class="in-d in-{k}"><circle cx="{x}" cy="{y}" r="{R + 6}" fill="{ring}"></circle><circle cx="{x}" cy="{y}" r="{R}" fill="{FACE}"></circle>{inner}</g>')


def dials():
    o = []
    x, y = at('asi')
    ang = lambda v: 30 + (v - 40) * 2.5
    o.append(dial('asi', ticks(x, y, [ang(v) for v in range(40, 161, 10)]) + ''.join(num(x, y, ang(v), v) for v in (40, 70, 100, 130, 160))
                  + arc(x, y, ang(45), ang(85), CREAM, R - 9) + arc(x, y, ang(50), ang(125), GREEN) + arc(x, y, ang(125), ang(155), YELLOW) + arc(x, y, ang(155), ang(157), '#E0402E', R - 8) + needle(x, y, 'in-na'), BLUE))
    x, y = at('ai')
    o.append(dial('ai', f'<clipPath id="inai"><circle cx="{x}" cy="{y}" r="{R - 4}"></circle></clipPath><g clip-path="url(#inai)"><g class="in-hor" style="transform-origin: {x}px {y}px">'
                  f'<rect x="{x - 140}" y="{y - 160}" width="280" height="160" fill="#5B9BC8"></rect><rect x="{x - 140}" y="{y}" width="280" height="160" fill="#9A6A43"></rect><path d="M{x - 140},{y} H{x + 140} M{x - 18},{y - 22} H{x + 18} M{x - 18},{y + 22} H{x + 18}" stroke="#FFFFFF" stroke-width="2.5"></path></g></g>'
                  f'<path d="M{x - 46},{y} H{x - 18} L{x - 10},{y + 8} M{x + 46},{y} H{x + 18} L{x + 10},{y + 8}" stroke="{YELLOW}" stroke-width="5" fill="none" stroke-linecap="round"></path><circle cx="{x}" cy="{y}" r="4" fill="{YELLOW}"></circle>', ORANGE))
    x, y = at('alt')
    o.append(dial('alt', ticks(x, y, [a * 36 for a in range(10)]) + ''.join(num(x, y, a * 36, a) for a in (0, 1, 2, 3, 4, 6, 7, 8, 9))
                  + f'<rect x="{x - 24}" y="{y + 22}" width="48" height="20" rx="3" fill="{CREAM}"></rect><text x="{x}" y="{y + 37}" text-anchor="middle" class="in-k">1013</text>'
                  + needle(x, y, 'in-ns', R - 42, 6) + needle(x, y, 'in-nl', R - 16, 3), BLUE))
    x, y = at('tc')
    o.append(dial('tc', ticks(x, y, (90, 110, 250, 270), w=4) + small_plane(x, y - 8, 'in-tcp')
                  + f'<path d="M{x - 34},{y + 38} Q{x},{y + 50} {x + 34},{y + 38}" stroke="{CREAM}" stroke-width="13" fill="none" stroke-linecap="round"></path><circle cx="{x}" cy="{y + 44}" r="6.5" fill="{N}"></circle>', ORANGE))
    x, y = at('hi')
    card = ticks(x, y, range(0, 360, 30)) + ''.join(f'<g transform="rotate({a} {x} {y})"><text x="{x}" y="{y - R + 33}" text-anchor="middle" class="in-n">{s}</text></g>' for a, s in ((0, 'N'), (90, 'E'), (180, 'S'), (270, 'W')))
    o.append(dial('hi', f'<g class="in-card" style="transform-origin: {x}px {y}px">{card}</g><path d="M{x},{y - 26} V{y + 24} M{x - 24},{y} H{x + 24} M{x - 10},{y + 20} H{x + 10}" stroke="{YELLOW}" stroke-width="5" stroke-linecap="round"></path>', ORANGE))
    x, y = at('vsi')
    o.append(dial('vsi', ticks(x, y, [270 + a * 22.5 for a in range(-7, 8)]) + ''.join(num(x, y, 270 + s * a, v) for s in (1, -1) for a, v in ((45, 5), (90, 10), (135, 15))) + num(x, y, 270, 0) + needle(x, y, 'in-nv'), BLUE))
    return ''.join(o)


def screen():
    """An airliner's primary flight display, and the standby instrument beside it."""
    x0, y0, w, h = 412, 30, 380, 372
    cx, cy = x0 + w / 2, y0 + 170
    tape = lambda x, vals, a, tx: ''.join(f'<path d="M{x},{cy - 66 + i * 44:.0f} h{8 * a}" stroke="{CREAM}" stroke-width="2"></path><text x="{tx}" y="{cy - 60 + i * 44:.0f}" text-anchor="middle" class="in-n">{v}</text>' for i, v in enumerate(vals))
    s = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="14" fill="#05090C" stroke="{GREY}" stroke-width="4"></rect>',
         f'<clipPath id="inpfd"><rect x="{cx - 95}" y="{cy - 110}" width="190" height="220" rx="16"></rect></clipPath><g clip-path="url(#inpfd)"><g class="in-phor" style="transform-origin: {cx}px {cy}px"><rect x="{cx - 220}" y="{cy - 240}" width="440" height="240" fill="#3F8CC4"></rect><rect x="{cx - 220}" y="{cy}" width="440" height="240" fill="#8A5A36"></rect>'
         f'<path d="M{cx - 220},{cy} H{cx + 220} M{cx - 30},{cy - 36} H{cx + 30} M{cx - 30},{cy + 36} H{cx + 30} M{cx - 44},{cy - 72} H{cx + 44}" stroke="#FFFFFF" stroke-width="2.5"></path></g></g>',
         f'<path d="M{cx - 72},{cy} h40 v10 M{cx + 72},{cy} h-40 v10" stroke="{YELLOW}" stroke-width="6" fill="none"></path><rect x="{cx - 4}" y="{cy - 4}" width="8" height="8" fill="{YELLOW}"></rect>',
         f'<rect x="{x0 + 14}" y="{cy - 110}" width="66" height="220" fill="#26323B"></rect>' + tape(x0 + 80, (290, 280, '', 260), -1, x0 + 40),
         f'<rect x="{x0 + w - 84}" y="{cy - 110}" width="70" height="220" fill="#26323B"></rect>' + tape(x0 + w - 84, (340, 320, '', 280), 1, x0 + w - 44),
         ''.join(f'<rect x="{x}" y="{cy - 2}" width="{ww}" height="32" fill="#05090C" stroke="{YELLOW}" stroke-width="2"></rect><text x="{x + ww / 2}" y="{cy + 20}" text-anchor="middle" class="in-n">{v}</text>' for x, ww, v in ((x0 + 12, 60, 270), (x0 + w - 78, 66, 'FL300'))),
         f'<path d="M{cx - 110},{y0 + h - 14} A150,150 0 0 1 {cx + 110},{y0 + h - 14}" fill="#26323B" stroke="{CREAM}" stroke-width="2"></path><path d="M{cx},{y0 + h - 60} v16" stroke="{YELLOW}" stroke-width="4"></path><text x="{cx}" y="{y0 + h - 22}" text-anchor="middle" class="in-n">312°</text>']
    x, y = 884, 196
    s.append(f'<rect x="{x - 68}" y="{y - 68}" width="136" height="136" rx="12" fill="{FACE}" stroke="{GREY}" stroke-width="4"></rect><clipPath id="insby"><circle cx="{x}" cy="{y}" r="52"></circle></clipPath><g clip-path="url(#insby)"><g class="in-phor" style="transform-origin: {x}px {y}px"><rect x="{x - 80}" y="{y - 80}" width="160" height="80" fill="#5B9BC8"></rect><rect x="{x - 80}" y="{y}" width="160" height="80" fill="#9A6A43"></rect></g></g>'
             f'<path d="M{x - 34},{y} H{x - 12} M{x + 34},{y} H{x + 12}" stroke="{YELLOW}" stroke-width="5"></path>')
    return ''.join(s)


def trainer(s=1.0):
    """The trainer from the side, nose right, centred on (0, 0), about 220 long."""
    return (f'<g transform="scale({s})"><path d="M-104,-12 L-112,-52 L-92,-52 L-70,-14 Z" fill="{FIN}"></path><path d="M-112,-8 H-72" stroke="{N}" stroke-width="5"></path>'
            f'<path d="M-108,-12 C-70,-18 -44,-30 -26,-40 H24 L50,-16 C80,-14 98,-10 100,2 C98,16 84,22 56,24 H-8 C-40,20 -80,4 -108,-4 Z" fill="{SKIN}" stroke="{N}" stroke-width="2.4"></path>'
            f'<path d="M-14,-34 H20 L40,-15 H-14 Z" fill="#BFD6E2" stroke="{N}" stroke-width="1.6"></path><path d="M-34,-46 H40 L34,-38 H-30 Z" fill="{WING}" stroke="{N}" stroke-width="2"></path>'
            f'<path d="M6,20 L-6,44 M72,20 V42" stroke="{N}" stroke-width="4"></path><circle cx="-6" cy="48" r="10" fill="{N}"></circle><circle cx="72" cy="46" r="9" fill="{N}"></circle><ellipse cx="104" cy="2" rx="3" ry="40" fill="{GREY}" opacity=".6"></ellipse></g>')


def behind():
    """The trainer from behind, centred on (0, 0)."""
    return (f'<path d="M-128,-26 H128 L124,-18 H-124 Z" fill="{WING}" stroke="{N}" stroke-width="2"></path><path d="M-24,14 L-76,-18 M24,14 L76,-18" stroke="{N}" stroke-width="3"></path>'
            f'<ellipse cx="0" cy="4" rx="28" ry="32" fill="{SKIN}" stroke="{N}" stroke-width="2.4"></ellipse><path d="M-4,0 L-3,-58 H3 L4,0 Z" fill="{FIN}"></path><path d="M-48,0 H48" stroke="{N}" stroke-width="6" stroke-linecap="round"></path>'
            f'<path d="M-18,30 L-34,50 M18,30 L34,50" stroke="{N}" stroke-width="4"></path><circle cx="-35" cy="54" r="9" fill="{N}"></circle><circle cx="35" cy="54" r="9" fill="{N}"></circle>')


def svg():
    o = [sky(), cloud(40, 78, 1.2), cloud(250, 120, .9),
         # step 1: the aircraft and its two openings, with pipes to the panel
         f'<g class="in-s1"><g transform="translate(172,196)">{trainer(1.2)}</g><path d="M186,150 h44" stroke="{BLUE}" stroke-width="7" stroke-linecap="round"></path><circle cx="96" cy="194" r="6" fill="{GREEN}" stroke="{N}" stroke-width="1.5"></circle>'
         f'<path class="flow" d="M186,150 C186,290 280,300 392,290" stroke="{BLUE}" stroke-width="3" fill="none"></path><path class="flow" d="M96,194 C96,330 280,330 392,306" stroke="{GREEN}" stroke-width="3" fill="none"></path></g>',
         # step 2: the pitot tube cut open
         f'<g class="in-s2"><path d="M60,196 H250 Q276,212 250,228 H60 Z" fill="{WING}" stroke="{N}" stroke-width="2.4"></path><path d="M60,206 H262 V218 H60 Z" fill="#FFFFFF" stroke="{BLUE}" stroke-width="2"></path>'
         + ''.join(f'<g class="in-ram">{arrow(356, y, 280, y, color=BLUE, w=3.4, head=11)}</g>' for y in (190, 212, 234))
         + f'<rect x="60" y="316" width="250" height="14" fill="{SKIN}" stroke="{N}" stroke-width="2"></rect><rect x="176" y="314" width="16" height="18" fill="{GREEN}"></rect><path class="flow" d="M184,332 V372" stroke="{GREEN}" stroke-width="3" fill="none"></path></g>',
         # steps 3 and 4: the air thinning with height
         '<g class="in-s3">' + f'<rect x="0" y="412" width="366" height="28" fill="{GROUND}"></rect>'
         + ''.join(f'<path d="M20,{400 - i * 62} H346" stroke="{N}" stroke-width="{4.5 - i * .75:.2f}" opacity="{.5 - i * .07:.2f}"></path>' for i in range(6))
         + f'<g class="in-up"><g class="in-tilt">{trainer(.62)}</g></g></g>',
         # step 5: the gyro stays, the aircraft banks
         f'<g class="in-s5"><path d="M14,196 H352" stroke="{GREEN}" stroke-width="2.5" stroke-dasharray="8 7"></path><g transform="translate(183,190)"><g class="in-bank">{behind()}</g></g>'
         f'<g transform="translate(183,346)"><g class="in-bank"><circle r="56" fill="none" stroke="{GREY}" stroke-width="6"></circle><path d="M-70,0 H-56 M56,0 H70" stroke="{GREY}" stroke-width="8"></path></g><path d="M0,-50 V50" stroke="{N}" stroke-width="4"></path><ellipse rx="42" ry="13" fill="{YELLOW}" stroke="{N}" stroke-width="2.4"></ellipse><path class="in-spin" d="M-42,0 A42,13 0 0 0 42,0" stroke="{RUST}" stroke-width="5" fill="none" stroke-dasharray="14 10"></path></g></g>',
         # step 6: the airliner's nose
         f'<g class="in-s6"><path d="M-10,170 H150 C230,170 300,206 322,246 C330,268 300,286 240,290 H-10 Z" fill="{SKIN}" stroke="{N}" stroke-width="3"></path><path d="M196,182 L262,208 L236,226 L176,212 Z" fill="#BFD6E2" stroke="{N}" stroke-width="2"></path><path d="M250,262 h30" stroke="{BLUE}" stroke-width="6" stroke-linecap="round"></path>'
         + ''.join(f'<rect x="{x}" y="206" width="14" height="22" rx="6" fill="{FIN}"></rect>' for x in (20, 56, 92)) + '</g>',
         f'<rect x="384" y="12" width="604" height="412" rx="20" fill="{PANEL}" stroke="{N}" stroke-width="3"></rect>',
         f'<g class="in-six">{dials()}']
    for k in POS:
        x, y = at(k)
        o.append(f'<text x="{x}" y="{y + R + 25}" text-anchor="middle" class="in-t in-l-{k}">{{{{an.l.in_{k}}}}}</text>')
    o.append('</g>')
    o.append(f'<g class="in-pfd">{screen()}<text x="884" y="290" text-anchor="middle" class="in-t">{{{{an.l.in_sby}}}}</text></g>')
    L = [(183, 36, 'middle', 1, .4, 'air3'), (183, 392, 'middle', 1, 1.2, 'gyro3'), (240, 130, 'middle', 1, .6, 'pit'), (8, 232, 'start', 1, .9, 'stat'),
         (183, 170, 'middle', 2, .3, 'pit2'), (183, 300, 'middle', 2, .9, 'stat2'), (183, 36, 'middle', 2, 1.6, 'diff'),
         (183, 30, 'middle', 3, .4, 'thin'), (183, 432, 'middle', 3, .8, 'thick'), (183, 30, 'middle', 4, .4, 'climb'),
         (183, 36, 'middle', 5, .4, 'banks'), (183, 430, 'middle', 5, 1.2, 'still'), (183, 150, 'middle', 6, .4, 'one')]
    o.append(labels('in', L, {'air3': 'in-bl', 'gyro3': 'in-or', 'pit': 'in-bl sm', 'stat': 'in-gr sm', 'pit2': 'in-bl', 'stat2': 'in-gr'}))
    return wrap_svg(''.join(o))


S = '.an.an-inst'
DIALS = {2: 'asi', 3: 'alt', 4: 'vsi'}
show = lambda cls, steps: (f'{S} .{cls}{{opacity:0;transition:opacity .7s}}' + ','.join(f'{S}.c{k} .{cls}' for k in steps) + '{opacity:1}')
rot = lambda cls, base, states: f'{S} .{cls}{{transform-box:view-box;transform:rotate({base}deg);transition:transform 2.5s ease-in-out}}' + ''.join(f'{S}.r{k} .{cls}{{transform:rotate({v}deg)}}' for k, v in states)
CSS = ''.join([
    step_css(S, 6),
    f'{S} .in-n{{font-size:15px;font-weight:700;fill:{CREAM};stroke:none}}{S} .in-k{{font-size:14px;font-weight:700;fill:{N};stroke:none}}{S} .in-t{{font-size:15px;fill:{CREAM};stroke:{PANEL}}}',
    f'{S} text.in-bl{{fill:#2A6592}}{S} text.in-gr{{fill:#2E7049}}{S} text.in-or{{fill:{RUST}}}',
    f'@media (max-width:600px){{{S} .in-t{{font-size:19px}}{S} .in-n{{font-size:18px}}{S} .in-k{{font-size:16px}}}}',
    show('in-s1', [1]), show('in-s2', [2]), show('in-s3', [3, 4]), show('in-s5', [5]), show('in-s6', [6]), show('in-pfd', [6]),
    f'{S} .in-six{{transition:opacity .7s}}{S}.c6 .in-six{{opacity:0}}',
    f'{S} .in-d{{transition:opacity .7s}}',
    ''.join(f'{S}.c{k} .in-d:not(.in-{d}){{opacity:.28}}' for k, d in DIALS.items()),
    f'{S}.c5 .in-asi,{S}.c5 .in-alt,{S}.c5 .in-vsi{{opacity:.28}}',
    rot('in-na', 130, [(2, 180)]), rot('in-nl', 0, [(3, 720)]), rot('in-ns', 36, [(3, 108)]), rot('in-nv', 270, [(4, 315), (5, 270)]),
    f'{S}.c3 .in-nl,{S}.c3 .in-ns,{S}.c3 .in-up{{transition-duration:7s;transition-timing-function:linear}}',
    rot('in-card', -40, [(5, -100)]), f'{S}.c5 .in-card{{transition-duration:7s}}',
    rot('in-tcp', 0, [(5, 20), (6, 0)]), rot('in-hor', 0, [(5, -20), (6, 0)]), rot('in-phor', 0, [(6, -8)]),
    f'{S} .in-bank{{transform:rotate(0deg);transition:transform 2.5s ease-in-out}}{S}.r5 .in-bank{{transform:rotate(20deg)}}',
    f'{S} .in-up{{transform:translate(183px,350px);transition:transform 2s ease-in-out}}{S}.r3 .in-up{{transform:translate(183px,170px)}}{S}.r4 .in-up{{transform:translate(183px,110px)}}{S}.c4 .in-up{{transition-duration:8s;transition-timing-function:linear}}',
    f'{S} .in-tilt{{transform:rotate(-7deg)}}',
    f'{S} .in-ram{{animation:in-ram 1s linear infinite}}@keyframes in-ram{{from{{transform:translateX(16px);opacity:.2}}50%{{opacity:1}}to{{transform:translateX(-8px);opacity:.2}}}}',
    f'{S} .in-spin{{animation:in-spin .5s linear infinite}}@keyframes in-spin{{to{{stroke-dashoffset:-24}}}}',
])

ENTRY = """{ id: 'instruments', cls: 'an-inst', ms: 9500, words: ['pitot', 'altimeter', 'artificial-horizon', 'gyro', 'glass-cockpit'], title: t('Reading the instruments'), steps: [
      [t('Six dials'), t('Most light aircraft have six basic instruments. Three feel the air through small openings outside; the other three use spinning wheels called gyros. Together they tell the pilot what the aircraft is doing, even inside a cloud.')],
      [t('Airspeed'), t('The pitot tube faces the wind; the static port in the side feels only the still air around it. The faster the aircraft flies, the bigger the difference in pressure, and the dial shows it as speed. The coloured arcs mark the safe ranges.')],
      [t('Height'), t('The air gets thinner as you climb, so the altimeter is really a pressure gauge marked in feet. The pressure at sea level changes with the weather, so pilots set the value of the day in the small window.')],
      [t('Climbing or sinking'), t('The vertical speed indicator shows how fast the pressure is changing. Here it reads 5, for a climb of 500 feet a minute, a gentle one for a light aircraft. It needs several seconds to settle, so pilots do not chase the needle.')],
      [t('The gyros'), t('A fast-spinning wheel keeps its direction while the aircraft moves around it. That drives the artificial horizon, which shows whether the nose is up or down and the wings are level, the heading indicator and the turn coordinator.')],
      [t('Screens, and a spare'), t('An airliner shows all this on one screen: the horizon in the middle, the speed on the left, the height on the right and the heading below. A separate standby instrument stays ready in case the screens fail.')]] },"""

LABELS = ("in_asi: t('Airspeed'), in_ai: t('Artificial horizon'), in_alt: t('Altimeter'), in_tc: t('Turn coordinator'), in_hi: t('Heading'), in_vsi: t('Vertical speed'), in_sby: t('Standby'), "
          "in_air3: t('Blue rings: feel the air'), in_gyro3: t('Orange rings: use a gyro'), in_pit: t('Pitot tube'), in_stat: t('Static port'), in_pit2: t('Pitot tube: rushing air'), in_stat2: t('Static port: still air'), "
          "in_diff: t('The difference is the speed'), in_thin: t('Thin air: low pressure'), in_thick: t('Thick air: high pressure'), in_climb: t('Climbing 500 feet a minute'), "
          "in_banks: t('The aircraft banks'), in_still: t('The gyro stays level'), in_one: t('One screen for everything')")

TERMS = [
    ('altimeter', 'Systems', 'Altimeter', 'The instrument that shows height. It measures the air pressure outside, which falls as the aircraft climbs, and must be set to the sea-level pressure of the day.', ['trainer', 'side', 7], ['altimeter', 'altimeters']),
    ('artificial-horizon', 'Systems', 'Artificial horizon', 'The instrument that shows whether the nose is up or down and whether the wings are level, even when the real horizon is hidden by cloud. Also called the attitude indicator.', ['trainer', 'side', 7], ['artificial horizon', 'attitude indicator']),
    ('gyro', 'Systems', 'Gyro', 'A wheel that spins so fast that it keeps pointing the same way while the aircraft turns around it. Modern aircraft use sensors with laser light or tiny vibrating parts for the same job.', None, ['gyro', 'gyros']),
]
DEEP = r"""{
      eqs: [
        ['q = p_t − p_s = ½ ρ V^2', t('What the pitot tube measures'), t('q equals p t minus p s, equals one half rho V squared'),
          t('The pitot tube feels the total pressure, the static port the still air. The difference is the dynamic pressure, the same one that lifts the wing.')],
        ['V_{IAS} = √(2 q ÷ ρ_0)', t('Indicated airspeed'), t('V I A S equals the square root of 2 q divided by rho zero'),
          t('The dial is marked as if the air always had its sea-level density.')],
        ['V_{TAS} ≈ V_{IAS} √(ρ_0 ÷ ρ)', t('True airspeed'), t('V T A S is about V I A S times the square root of rho zero divided by rho'),
          t('In thinner air the aircraft must fly faster to give the same reading. Pilots use a rule of thumb: add about 2% for every 1,000 ft.')],
        ['tan φ = V ω ÷ g', t('Bank for a standard turn'), t('tangent phi equals V times omega divided by g'),
          t('A standard turn is 3° every second, a full circle in two minutes. The faster the aircraft, the steeper it must bank.')]],
      sym: [['q', t('Dynamic pressure'), 'Pa'], ['p_t, p_s', t('Total pressure and static pressure'), 'Pa'], ['ρ, ρ_0', t('Air density, here and at sea level'), 'kg/m³'], ['V', t('Speed through the air'), 'm/s'],
        ['φ', t('Bank angle'), '°'], ['ω', t('Turn rate'), 'rad/s'], ['g', t('Gravity'), 'm/s²']],
      words: t('Why pilots fly by indicated airspeed: the wing feels the same dynamic pressure as the pitot tube, so at a given weight the stall comes at nearly the same indicated speed at any height. When an opening is blocked, the dials mislead. With a blocked static port, for example, the altimeter freezes and the vertical speed stays at zero, which is why many aircraft have a spare static source.'),
      exH: t('Worked example: a trainer at 10,000 ft'),
      ex: [t('At 3,048 m (10,000 ft) the air density is 0.905 kg/m³, against 1.225 kg/m³ at sea level. The airspeed indicator shows 100 kt.'),
        t('V_{TAS} ≈ 100 × √(1.225 ÷ 0.905) ≈ 116 kt. The rule of thumb gives 120 kt, close enough for a quick check.'),
        t('A low comes in and the sea-level pressure falls to 993 hPa, but the altimeter is still set to 1013 hPa. When it shows 3,000 ft, the aircraft is really at about 2,450 ft: 550 ft lower, on the dangerous side.'),
        t('That is why pilots say: from high to low, look out below. Near sea level, 1 hPa is about 27 ft.'),
        t('A standard turn at 100 kt: tan φ = 51.4 × 0.0524 ÷ 9.81, so the bank is about 15°.')],
      calc: { note: t('The altimeter here is left at 1013 hPa. See how the real height and speed differ from the dials.'),
        inputs: [{ k: 'v', label: t('Indicated airspeed'), min: 40, max: 250, step: 5, val: 100, unit: 'kt' },
          { k: 'h', label: t('Height on the altimeter'), min: 0, max: 20000, step: 500, val: 10000, unit: 'ft' },
          { k: 'p', label: t('Real sea-level pressure'), min: 960, max: 1050, step: 1, val: 993, unit: 'hPa' }],
        run: (x, U) => { const ms = x.v * 1852 / 3600, h = x.h * 0.3048, tas = U.P.tas(ms, h), er = (U.P.isaH(101300) - U.P.isaH(x.p * 100)) / 0.3048, real = x.h + er, e = Math.round(Math.abs(er) / 10) * 10;
          const rows = [[t('Dynamic pressure'), U.nf(0.5 * 1.225 * ms * ms) + ' Pa'], [t('True airspeed'), U.spd(tas)], [t('Real height above sea level'), U.unit('ft', Math.round(real / 10) * 10)],
            [t('Altimeter error'), (e === 0 ? '' : er < 0 ? '+' : '−') + U.nf(e) + ' ft'], [t('Bank for a standard turn'), U.deg(U.P.bankFor(tas, Math.PI / 60), 0)]];
          return { rows, warn: er < -50,
            say: real < 0 ? t('The altimeter shows a height the aircraft cannot have: the ground is in the way.')
              : e === 0 ? t('The pressure is standard, so the altimeter is right.')
              : er < 0 ? tf(t('The aircraft is about {n} ft lower than the altimeter says. Setting the pressure of the day puts it right.'), { n: U.nf(e) })
              : tf(t('The aircraft is about {n} ft higher than the altimeter says: safer, but still wrong for keeping apart from others.'), { n: U.nf(e) }) }; } },
      src: [[t('FAA: Pilot’s Handbook of Aeronautical Knowledge (FAA-H-8083-25)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/phak', t('the chapter on flight instruments')],
        [t('FAA: Instrument Flying Handbook (FAA-H-8083-15B)'), 'https://www.faa.gov/sites/faa.gov/files/regulations_policies/handbooks_manuals/aviation/FAA-H-8083-15B.pdf', t('the flight instruments and standard-rate turns')]] }"""

QUIZ = r"""[
  [t('What does an altimeter really measure?'), t('Air pressure.'),
   [t('The distance to the ground, by radar.'), t('The time since take-off.'), t('The temperature outside.')],
   t('Pressure falls with height, so a pressure gauge can be marked in feet.'), 3],
  [t('The pressure drops and the pilot does not reset the altimeter. What is wrong?'), t('The aircraft is lower than the altimeter says.'),
   [t('The aircraft is higher than the altimeter says.'), t('The altimeter stops.'), t('Only the airspeed is wrong.')],
   t('From high to low, look out below: 20 hPa makes about 550 ft of difference.'), 3],
  [t('Why does the airspeed indicator need two openings?'), t('It compares the rushing air with the still air.'),
   [t('One is a spare.'), t('One is for each pilot.'), t('One measures the height.')],
   t('The difference between the pressure in the pitot tube and at the static port grows with the speed.'), 2],
  [t('Inside a cloud, which instrument shows whether the wings are level?'), t('The artificial horizon.'),
   [t('The altimeter.'), t('The airspeed indicator.'), t('The vertical speed indicator.')],
   t('Without a horizon to look at, your sense of balance can fool you, so pilots trust the gyro.'), 5],
  [t('Why does an airliner full of screens keep a standby instrument?'), t('It works on its own if the screens fail.'),
   [t('It is there for the passengers.'), t('Screens cannot show the height.'), t('It is only for decoration.')],
   t('The instruments that matter most always have a separate back-up.'), 6]]"""

if __name__ == '__main__':
    install('instruments', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
