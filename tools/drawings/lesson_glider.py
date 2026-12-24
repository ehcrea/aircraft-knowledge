"""How it works: how a glider stays up (an-glider). The glider in its shallow glide (step 1), the glide drawn to scale and
the swirls at the wing tips (2), a thermal from the side (3) and from above (4), a ridge with waves behind it (5) and a
flight across country (6). The numbers come from a two-seat training glider: 34 to 1 at 90 km/h.

    python3 tools/drawings/lesson_glider.py
"""
import math

from lessonkit import (N, SKIN, WING, SURF, FIN, CLOUD, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, GREY, sky, cloud, labels, step_css,
                       show_css, arrow, force, side_plane, wrap_svg, install)
import glider as gd

FIELD, FIELD2, FIELD3 = '#B9CBA6', '#A3B98E', '#D9CFA0'


def side(s, x=0, y=0, rot=0):
    """The site's glider from the side, nose right, its middle at (x, y)."""
    p = lambda pts, fill, w=2.4: '<path d="M' + ' L'.join(f'{a},{b}' for a, b in pts) + f' Z" fill="{fill}" stroke="{N}" stroke-width="{w}" stroke-linejoin="round"></path>'
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s}) translate(-600,-215)">'
            + p([(300, 214), (200, 60), (150, 60), (130, 226)], FIN) + p([(236, 62), (156, 52), (126, 54), (152, 66)], WING)
            + f'<path d="{gd.FUS}" fill="{SKIN}" stroke="{N}" stroke-width="3"></path><path d="M640,262 C700,270 760,274 800,272 C850,270 890,260 902,244 C870,254 760,262 640,262 Z" fill="#C9D3DA" fill-opacity=".7"></path>'
            f'<path d="M650,194 C680,168 790,158 874,200 C820,194 720,192 650,194 Z" fill="{FIN}" stroke="{N}" stroke-width="2.4"></path><path d="M838,178 L816,175" stroke="{RED}" stroke-width="3.4" stroke-linecap="round"></path>'
            f'<path d="M540,196 C560,186 610,180 650,182 C662,184 662,194 650,196 C610,200 570,200 540,196 Z" fill="{WING}" stroke="{N}" stroke-width="2.6"></path></g>')


def top(s=1.0):
    """The glider from above, nose up, its middle at (0, 0), wings 240 across."""
    return (f'<g transform="scale({s})"><path d="M-4,-9 L-70,-7 L-120,-1 L-120,3 L-70,5 L-4,7 Z M4,-9 L70,-7 L120,-1 L120,3 L70,5 L4,7 Z" fill="{WING}" stroke="{N}" stroke-width="2"></path>'
            f'<path d="M-24,66 L24,66 L22,73 L-22,73 Z" fill="{WING}" stroke="{N}" stroke-width="1.8"></path>'
            f'<path d="M0,-44 C7,-44 8,-30 8,-18 C8,0 5,10 3,26 L2,74 H-2 L-3,26 C-5,10 -8,0 -8,-18 C-8,-30 -7,-44 0,-44 Z" fill="{SKIN}" stroke="{N}" stroke-width="2.2"></path>'
            f'<path d="M0,-37 C5,-36 5,-24 4,-14 H-4 C-5,-24 -5,-36 0,-37 Z" fill="{FIN}"></path></g>')


def swirl(x, y, r, d):
    """A tip vortex: a small spiral, turning towards d (1 or -1)."""
    pts = [(x + d * r * (1 - i / 40) * math.cos(i / 40 * 4.4 * math.pi - math.pi / 2), y + r * (1 - i / 40) * math.sin(i / 40 * 4.4 * math.pi - math.pi / 2)) for i in range(38)]
    return '<path d="M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + f'" stroke="{BLUE}" stroke-width="2.6" fill="none" stroke-linecap="round"></path>'


def front(x, y, span, thick):
    """An aircraft from the front: only its body and its wings."""
    return (f'<path d="M{x - span},{y - span * .05:.1f} L{x},{y + thick / 2} L{x + span},{y - span * .05:.1f} L{x},{y - thick / 2} Z" fill="{WING}" stroke="{N}" stroke-width="2.2" stroke-linejoin="round"></path>'
            f'<ellipse cx="{x}" cy="{y + 2}" rx="13" ry="17" fill="{SKIN}" stroke="{N}" stroke-width="2.4"></ellipse><path d="M{x - 9},{y - 2} a9,9 0 0 1 18,0 Z" fill="{FIN}"></path>')


def ground(y):
    return (f'<rect x="0" y="{y}" width="1000" height="{440 - y}" fill="{FIELD}"></rect><path d="M0,{y} H210 L150,440 H0 Z" fill="{FIELD2}"></path>'
            f'<path d="M560,{y} H1000 V440 H640 Z" fill="{FIELD2}"></path>')


def rise(xs, y0, y1, cls='gl-up'):
    return ''.join(f'<g class="{cls}" style="animation-delay: {-i * .45:.2f}s">{arrow(x, y0, x, y1, color=RUST, w=4.5, head=13)}</g>' for i, x in enumerate(xs))


def slope():
    """Step 2: 1 km up and 34 km along, at the same scale (26 px for 1 km), with two other aircraft."""
    x0, k, y = 58, 26, 392
    o = [f'<rect x="0" y="{y}" width="1000" height="{440 - y}" fill="{FIELD}"></rect>']
    for ld, c in ((9, GREY), (17, BLUE), (34, RUST)):
        o.append(f'<path d="M{x0},{y - k} L{x0 + ld * k},{y}" stroke="{c}" stroke-width="{5 if ld == 34 else 3.4}" fill="none" stroke-linecap="round"></path><circle cx="{x0 + ld * k}" cy="{y}" r="6" fill="{c}" stroke="{N}" stroke-width="1.6"></circle>')
    o.append(f'<path d="M{x0 - 14},{y} V{y - k} M{x0 - 20},{y} h12 M{x0 - 20},{y - k} h12" stroke="{N}" stroke-width="2"></path>')
    o.append(f'<g class="gl-far">{side(.075, x0, y - k - 8, 2)}</g>')
    o.append(front(290, 150, 220, 11) + swirl(66, 128, 13, -1) + swirl(514, 128, 13, 1))
    o.append(front(790, 150, 92, 21) + swirl(684, 136, 33, -1) + swirl(896, 136, 33, 1))
    return ''.join(o)


def thermal():
    o = [ground(372), f'<path d="M330,372 H640 L700,440 H290 Z" fill="{FIELD3}"></path>',
         f'<circle cx="80" cy="64" r="30" fill="{YELLOW}" stroke="{ORANGE}" stroke-width="3"></circle>' + ''.join(f'<path class="flow" d="M{112 + 14 * i},{92 + 4 * (2 - i)} L{370 + 74 * i},362" stroke="{ORANGE}" stroke-width="2.6" fill="none" stroke-opacity=".75"></path>' for i in range(3)),
         '<path d="M420,366 C446,280 418,200 400,112 H600 C582,200 556,280 578,366 Z" fill="#E9A26B" fill-opacity=".28"></path>', rise((446, 500, 552), 350, 292), rise((436, 500, 562), 236, 172, 'gl-up gl-late'),
         f'<path d="M352,112 C330,92 352,58 392,66 C400,28 462,20 486,46 C512,14 584,24 590,62 C634,54 660,90 640,112 Z" fill="{CLOUD}" stroke="#AEBBC3" stroke-width="2.4"></path><path d="M352,112 H640" stroke="#8E9CA5" stroke-width="5" stroke-linecap="round"></path>',
         f'<path d="M392,318 C440,344 580,336 606,306 C626,280 420,276 396,252 C380,226 580,222 602,196" stroke="{N}" stroke-width="2.4" stroke-dasharray="8 7" fill="none"></path>',
         f'<g class="gl-spiral">{side(.17, 602, 184, -3)}</g>',
         arrow(790, 306, 790, 186, color=RUST, w=8, head=20) + arrow(846, 186, 846, 226, color=BLUE, w=8, head=16) + arrow(918, 306, 918, 226, color=GREEN, w=8, head=20)]
    return ''.join(o)


def circling():
    rings = ''.join(f'<circle cx="330" cy="224" r="{r}" fill="#E07A3E" fill-opacity="{a}"></circle>' for r, a in ((196, .12), (146, .16), (92, .24), (46, .34)))
    ticks = ''.join(f'<path d="M{770 + 84 * math.cos(a):.1f},{214 - 84 * math.sin(a):.1f} L{770 + 100 * math.cos(a):.1f},{214 - 100 * math.sin(a):.1f}" stroke="#F3F0E8" stroke-width="4"></path>' for a in (math.pi + i * math.pi / 5 for i in range(-4, 5)))
    beep = ''.join(f'<path class="gl-beep" style="animation-delay: {i * .18:.2f}s" d="M{908 + 15 * i},{180 - 9 * i} q{16 + 4 * i},{34 + 9 * i} 0,{68 + 18 * i}" stroke="{RUST}" stroke-width="5" fill="none" stroke-linecap="round"></path>' for i in range(3))
    return (f'<rect width="1000" height="440" fill="{FIELD}"></rect><path d="M0,0 H240 L170,440 H0 Z" fill="{FIELD2}"></path><path d="M620,0 H1000 V440 H560 Z" fill="#C6D5B5"></path>{rings}'
            f'<circle cx="330" cy="224" r="112" fill="none" stroke="{N}" stroke-width="2.4" stroke-dasharray="9 8"></circle><g class="gl-turn" style="transform-origin: 330px 224px"><g transform="translate(218,224)">{top(.62)}</g></g>'
            f'<path d="M134,428 H526 M134,421 v14 M526,421 v14" stroke="{N}" stroke-width="2.4"></path>'
            f'<circle cx="770" cy="214" r="122" fill="#22323D" stroke="{N}" stroke-width="5"></circle><circle cx="770" cy="214" r="110" fill="none" stroke="#46535C" stroke-width="3"></circle>{ticks}'
            f'<g class="gl-needle" style="transform-origin: 770px 214px"><path d="M786,214 L680,207 V221 Z" transform="rotate(58 770 214)" fill="{ORANGE}"></path></g><circle cx="770" cy="214" r="13" fill="#F3F0E8"></circle>{beep}')


def ridge():
    line = lambda dy, a: (f'M0,{300 - dy} C120,{300 - dy} 190,{290 - dy} 290,{150 - dy * a} C350,{84 - dy * a} 420,{100 - dy * a} 490,{190 - dy * .7:.0f} C540,{250 - dy * .7:.0f} 590,{226 - dy * .7:.0f} 650,{160 - dy * .7:.0f} '
                          f'C710,{104 - dy * .7:.0f} 750,{130 - dy * .7:.0f} 800,{180 - dy * .7:.0f} C850,{222 - dy * .7:.0f} 910,{190 - dy * .7:.0f} 1000,{140 - dy * .7:.0f}')
    return (f'<rect x="0" y="372" width="1000" height="68" fill="{FIELD}"></rect><path d="M150,372 C250,360 300,210 366,176 C410,160 450,250 500,310 C540,356 580,370 640,372 Z" fill="{FIELD2}" stroke="{N}" stroke-width="2.4"></path>'
            + ''.join(f'<path class="flow" d="{line(d, .62)}" stroke="{BLUE}" stroke-width="3.4" fill="none"></path>' for d in (0, 50, 100))
            + ''.join(f'<path d="M{x - 74},{y} C{x - 40},{y - 26} {x + 40},{y - 26} {x + 74},{y} C{x + 34},{y + 9} {x - 34},{y + 9} {x - 74},{y} Z" fill="{CLOUD}" stroke="#AEBBC3" stroke-width="2.2"></path>' for x, y in ((700, 48), (700, 24)))
            + f'<g class="gl-bob">{side(.2, 262, 118, -3)}</g><g class="gl-bob">{side(.13, 610, 92, -3)}</g>')


def country():
    cl = lambda x, s: f'<g transform="translate({x},78) scale({s})"><path d="M-104,0 C-120,-18 -102,-42 -74,-36 C-66,-66 -18,-70 0,-48 C20,-74 72,-66 76,-36 C108,-42 126,-16 110,0 Z" fill="{CLOUD}" stroke="#AEBBC3" stroke-width="2.4"></path><path d="M-104,0 H110" stroke="#8E9CA5" stroke-width="4"></path></g>'
    col = lambda x: f'<path d="M{x - 40},372 C{x - 24},280 {x - 44},180 {x - 56},80 H{x + 56} C{x + 44},180 {x + 24},280 {x + 40},372 Z" fill="#E9A26B" fill-opacity=".24"></path>{rise((x,), 338, 288)}'
    return (ground(372) + col(150) + col(490) + cl(150, .85) + cl(490, .85)
            + f'<path d="M150,300 C200,284 200,270 150,262 C100,254 100,238 150,228 C200,218 200,200 150,190 C100,180 110,152 170,136 L470,282 C530,270 530,254 484,246 C440,236 440,220 490,210 C540,200 530,176 486,166 C450,154 470,138 520,132 L926,356" stroke="{N}" stroke-width="2.8" stroke-dasharray="9 7" fill="none"></path>'
            f'<g class="gl-run">{side(.16, 0, 0, 4)}</g><g transform="translate(742,238)">' + ''.join(f'<path class="gl-drop" style="animation-delay: {-i * .21:.2f}s" d="M{-14 - 17 * (i % 4)},{14 + 5 * (i // 4)} q-5,9 0,12 q5,-3 0,-12 Z" fill="{BLUE}"></path>' for i in range(8)) + side(.2, 14, 0, 6) + '</g>'
            f'<rect x="850" y="366" width="140" height="13" rx="3" fill="#8DA878" stroke="{N}" stroke-width="1.6"></rect><path d="M976,366 V330 l-26,7 26,8" fill="{ORANGE}" stroke="{N}" stroke-width="2"></path>')


def svg():
    flows = ''.join(f'<path class="flow" d="M{980 - 0},{y + 68} L20,{y}" stroke="{BLUE}" stroke-width="2.6" fill="none" stroke-opacity=".6"></path>' for y in (60, 118, 300, 352))
    o = [sky(), f'<g class="gl-s1">{cloud(90, 60, 1.2)}{cloud(800, 78, 1.1)}{flows}<path d="M60,176 L960,240" stroke="{N}" stroke-width="2.2" stroke-dasharray="10 9"></path><path d="M960,240 l-18,-8 -1,14 Z" fill="{N}"></path>'
         f'<g class="gl-bob">{side(.74, 470, 205, 4)}{force(500, 246, 500, 392, RUST)}{force(720, 226, 822, 233, GREEN)}</g></g>',
         f'<g class="gl-s2">{slope()}</g>', f'<g class="gl-s3">{thermal()}</g>', f'<g class="gl-s4">{circling()}</g>', f'<g class="gl-s5">{ridge()}</g>', f'<g class="gl-s6">{country()}</g>']
    L = [(520, 408, 'start', 1, .4, 'weight'), (984, 206, 'end', 1, 1.2, 'pull'), (300, 340, 'middle', 1, 2, 'slope'),
         (290, 216, 'middle', 2, .4, 'long'), (790, 216, 'middle', 2, 1.2, 'short'), (930, 380, 'end', 2, 2, 'g34'), (560, 424, 'middle', 2, 2.6, 'g17'), (250, 424, 'middle', 2, 3.2, 'g9'), (24, 354, 'start', 2, 1.6, 'km1'), (976, 330, 'end', 2, 3.6, 'scale'),
         (124, 60, 'start', 3, .4, 'sun'), (470, 420, 'middle', 3, 1, 'warm'), (990, 88, 'end', 3, 1.8, 'cloud'), (780, 336, 'middle', 3, 2.4, 'air'), (846, 170, 'middle', 3, 2.8, 'sink'), (930, 336, 'middle', 3, 3.2, 'climb'),
         (330, 232, 'middle', 4, .4, 'core'), (330, 410, 'middle', 4, 1.2, 'wide'), (770, 374, 'middle', 4, 2, 'vario'),
         (24, 336, 'start', 5, .4, 'wind'), (24, 72, 'start', 5, 1.2, 'ridge'), (760, 296, 'middle', 5, 2, 'wave'),
         (150, 402, 'middle', 6, .4, 'up'), (335, 122, 'middle', 6, 1.2, 'glide'), (724, 304, 'end', 6, 2, 'water'), (890, 408, 'middle', 6, 2.8, 'home')]
    o.append(labels('gl', L, {k: 'sm' for k in ('g34', 'g17', 'g9', 'km1', 'scale', 'air', 'sink', 'climb')}))
    return wrap_svg(''.join(o))


S = '.an.an-glider'
CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'gl-s{k}', [k]) for k in range(1, 7)),
    f'{S} .gl-bob{{animation:gl-bob 5s ease-in-out infinite}}@keyframes gl-bob{{50%{{transform:translateY(8px)}}}}',
    f'{S} .gl-up{{animation:gl-up 1.8s linear infinite}}{S} .gl-late{{animation-duration:2.1s}}@keyframes gl-up{{from{{transform:translateY(16px);opacity:.1}}50%{{opacity:1}}to{{transform:translateY(-18px);opacity:.1}}}}',
    f'{S} .gl-far{{animation:gl-far 9s linear infinite}}@keyframes gl-far{{0%,6%{{transform:none}}94%,100%{{transform:translate(868px,26px)}}}}{S}:not(.c2) .gl-far{{animation:none}}',
    f'{S} .gl-spiral{{animation:gl-spiral 8s ease-in-out infinite}}@keyframes gl-spiral{{0%{{transform:translate(-200px,124px)}}30%{{transform:translate(0,110px)}}62%{{transform:translate(-206px,60px)}}94%,100%{{transform:none}}}}{S}:not(.c3) .gl-spiral{{animation:none}}',
    f'{S} .gl-turn{{transform-box:view-box;animation:gl-turn 9s linear infinite}}@keyframes gl-turn{{to{{transform:rotate(360deg)}}}}',
    f'{S} .gl-needle{{transform-box:view-box;animation:gl-needle 4.5s ease-in-out infinite}}@keyframes gl-needle{{50%{{transform:rotate(-26deg)}}}}',
    f'{S} .gl-beep{{animation:an-pulse .5s linear infinite}}',
    f'{S} .gl-run{{transform:translate(170px,130px);animation:gl-run 10s linear infinite}}@keyframes gl-run{{0%{{transform:translate(150px,300px)}}9%{{transform:translate(188px,275px)}}18%{{transform:translate(112px,244px)}}27%{{transform:translate(188px,208px)}}36%{{transform:translate(170px,130px)}}60%{{transform:translate(470px,276px)}}70%{{transform:translate(520px,262px)}}78%{{transform:translate(450px,232px)}}87%{{transform:translate(528px,190px)}}100%{{transform:translate(520px,126px)}}}}{S}:not(.c6) .gl-run{{animation:none}}',
    f'{S} .gl-drop{{animation:gl-drop .9s linear infinite}}@keyframes gl-drop{{from{{transform:none;opacity:.9}}to{{transform:translate(-34px,30px);opacity:0}}}}',
    f'@media (max-width:600px){{{S} text.sm{{font-size:17px}}}}',
])

ENTRY = """{ id: 'glider', cls: 'an-glider', ms: 10000, words: ['aerotow', 'glide-ratio', 'sink-rate', 'thermal', 'variometer', 'ridge-lift'], title: t('How a glider stays up'), steps: [
      [t('Always going down'), t('A glider has no engine. A small plane or a winch pulls it up; after that it slides gently downhill through the air, and its weight does the work an engine would do.')],
      [t('A very flat slope'), t('A good training glider goes about 34 m forward for each metre it sinks. From 1 km up it can glide about 34 km in still air. Long, thin wings make this possible, because they waste little energy at their tips.')],
      [t('Air that rises'), t('The sun warms some ground more than the rest. Warm air rises from it in a column, a thermal, often with a white, puffy cloud on top. If the air goes up faster than the glider sinks, the glider climbs.')],
      [t('Circling'), t('Thermals are narrow, often 150 to 300 m across, and strongest in the middle. The pilot banks and circles there. The variometer beeps faster as the climb gets better.')],
      [t('Hills and mountains'), t('Wind that meets a slope has to go up, so gliders can fly along the windy side of a ridge. Behind mountains the air can swing up and down in waves that have carried gliders above 14 km.')],
      [t('Going somewhere'), t('Climb, glide to the next cloud, climb again. Between thermals pilots fly faster, to leave sinking air sooner. Some gliders carry water in the wings to glide faster, and drop it before landing.')]] },"""

LABELS = ("gl_weight: t('Weight'), gl_pull: t('Part of it pulls forward'), gl_slope: t('A gentle slope down'), "
          "gl_long: t('Long, thin wings: small swirls'), gl_short: t('Short wings: big swirls'), gl_g34: t('Glider: 34 km'), gl_g17: t('Airliner: about 17 km'), gl_g9: t('Light plane: about 9 km'), gl_km1: t('1 km up'), gl_scale: t('Height and distance to the same scale'), "
          "gl_sun: t('The sun warms the ground'), gl_warm: t('Warm air rises'), gl_cloud: t('A cloud marks the top'), gl_air: t('Air: 3 m/s up'), gl_sink: t('Sinks 1 m/s'), gl_climb: t('Climbs 2 m/s'), "
          "gl_core: t('Strongest here'), gl_wide: t('150 to 300 m'), gl_vario: t('The variometer shows the climb'), "
          "gl_wind: t('Wind'), gl_ridge: t('The hill pushes the air up'), gl_wave: t('Waves behind the mountain'), "
          "gl_up: t('Climb'), gl_glide: t('Glide to the next cloud'), gl_water: t('Dropping the water'), gl_home: t('Landing')")

TERMS = [
    ('ridge-lift', 'Size and speed', 'Ridge lift', 'Air that rises because the wind meets a slope and has to go over it. Gliders can fly along a ridge in it for hours, as long as the wind blows.', None, ['ridge lift']),
    ('sink-rate', 'Size and speed', 'Sink rate', 'How fast an aircraft loses height, in metres per second. A training glider sinks at about 0.7 m/s in still air, slower than you walk.', None, ['sink rate']),
]
DEEP = r"""{
      eqs: [
        ['E = L ÷ D = V ÷ w', t('Glide ratio'), t('E equals L divided by D, which equals V divided by w'),
          t('In still air it is also the distance divided by the height. V ÷ w is exact along the path, and very nearly so along the ground, because the slope is so flat.')],
        ['V_c = V_a − w', t('Climb in rising air'), t('V c equals V a minus w'),
          t('The glider always sinks through the air. It gains height only when the air goes up faster.')],
        ['E_g = (V − V_w) ÷ (w − V_a)', t('Glide over the ground'), t('E g equals V minus V w, divided by w minus V a'),
          t('A headwind makes the glide steeper over the ground, and so does sinking air, which counts as rising air below zero.')],
        ['V_2 = V_1 √(m_2 ÷ m_1)', t('Best glide speed with water ballast'), t('V two equals V one times the square root of m two divided by m one'),
          t('A heavier glider has the same best glide ratio, only at a higher speed. It also sinks faster and needs wider circles, so it climbs worse in a thermal.')]],
      sym: [['E', t('Glide ratio'), t('no unit')], ['L', t('Lift'), 'N'], ['D', t('Drag'), 'N'], ['V', t('Airspeed'), 'm/s'], ['w', t('Sink rate through the air'), 'm/s'], ['V_a', t('Speed of the air upwards'), 'm/s'],
        ['V_c', t('Rate of climb'), 'm/s'], ['V_w', t('Headwind'), 'm/s'], ['m', t('Mass'), 'kg']],
      words: t('The polar curve, in words: every glider has a curve that shows how fast it sinks at each speed. The least sink comes at a low speed, just above the stall; the best glide comes at a somewhat higher speed. Faster than that, the drag grows quickly and the glide gets steeper. Pilots circle near the first speed and travel at the second or faster.'),
      exH: t('Worked example: a two-seat training glider, 600 kg, best glide 34 at 90 km/h'),
      ex: [t('90 km/h is 25 m/s, so it sinks at 25 ÷ 34 ≈ 0.74 m/s. Its weight is 5,886 N, so the drag is only about 173 N.'),
        t('The weight therefore does the work of an engine giving about 4.3 kW, about what two electric kettles use.'),
        t('In air rising at 3 m/s, circling with a sink rate of about 1 m/s, it climbs at 2 m/s: 1,000 m in a little over 8 minutes.'),
        t('Against a 30 km/h wind it reaches only about 23 km from 1 km up, not 34.'),
        t('In air sinking at 1 m/s, the same 90 km/h gives a glide ratio of only about 14.')],
      calc: { note: t('The glide ratio is taken as fixed; in a real glider it falls away from the best speed. The values start at the worked example.'),
        inputs: [{ k: 'h', label: t('Height'), min: 300, max: 3000, step: 100, val: 1000, unit: 'm' },
          { k: 'e', label: t('Glide ratio'), min: 15, max: 60, step: 1, val: 34, unit: 'ld' },
          { k: 'v', label: t('Airspeed'), min: 70, max: 200, step: 5, val: 90, unit: 'kmh' },
          { k: 'w', label: t('Headwind (below zero: tailwind)'), min: -40, max: 60, step: 5, val: 0, unit: 'kmh' },
          { k: 'a', label: t('Rising air (below zero: sinking)'), min: -3, max: 5, step: 0.5, val: 0, unit: 'mps' }],
        run: (x, U) => { const r = U.P.soar(x.h, x.e, x.v / 3.6, x.w / 3.6, x.a);
          const rows = [[t('Sink rate through the air'), U.nf(r.sink, 2) + ' m/s'], [r.up > 0 ? t('Climbs at') : t('Loses height at'), U.nf(Math.abs(r.up), 2) + ' m/s'],
            [t('Distance over the ground'), r.d === Infinity ? t('no limit while the air rises') : U.km(r.d)], [t('Glide over the ground'), r.d === Infinity ? '–' : U.nf(r.d / x.h, 1) + ' : 1']];
          return { rows, say: r.d === Infinity ? t('The air goes up at least as fast as the glider sinks, so it does not come down.') : r.d === 0 ? t('The wind is as fast as the glider: it comes down without moving forward.')
            : tf(t('It reaches the ground after {m}.'), { m: U.mins(-x.h / r.up) }) }; } },
      src: [[t('FAA: Glider Flying Handbook (FAA-H-8083-13B, 2024; a 56 MB file)'), 'https://www.faa.gov/sites/faa.gov/files/Glider-Flying-Handbook.pdf', t('glide ratio, the polar curve, ballast, thermals, slope lift and waves')],
        [t('Alexander Schleicher: ASK 21'), 'https://www.alexander-schleicher.de/en/flugzeuge/ask-21/', t('the glide ratio and least sink of a common training glider')]] }"""

QUIZ = r"""[
  [t('A glider is climbing. What is really happening?'), t('The air around it rises faster than the glider sinks.'),
   [t('It has a hidden engine.'), t('It has become lighter than air.'), t('The pilot is pulling hard on the stick.')],
   t('A glider always sinks through the air. It climbs only when the air itself goes up faster.'), 3],
  [t('Why are a glider’s wings so long and thin?'), t('They waste less energy at their tips.'),
   [t('To carry more people.'), t('To make the glider heavier.'), t('So they can fold up.')],
   t('Air curls round every wing tip and takes energy with it. On a long, thin wing that loss is small.'), 2],
  [t('Why does a glider pilot fly in circles?'), t('To stay in the narrow column of rising air.'),
   [t('To slow down.'), t('To see the airfield better.'), t('To charge the battery.')],
   t('A thermal is often only 150 to 300 m across, and it is strongest in the middle.'), 4],
  [t('Why do some gliders carry water in their wings?'), t('To glide faster at the same angle.'),
   [t('To cool the wings.'), t('For the pilot to drink.'), t('To glide more steeply.')],
   t('More weight means the same best glide ratio at a higher speed. The water is dropped before landing.'), 6],
  [t('On which side of a hill does the wind lift a glider?'), t('The side it blows against.'),
   [t('The sheltered side.'), t('Both sides the same.'), t('Only at the very bottom.')],
   t('The slope pushes the wind up. On the sheltered side close to the hill, the air sinks.'), 5]]"""

if __name__ == '__main__':
    install('glider', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
