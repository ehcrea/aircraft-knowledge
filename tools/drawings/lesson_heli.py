"""How it works: how a helicopter flies (an-heli). The helicopter from the side (steps 1, 5, 6) and from above (2, 4), and
its rotor head with the three controls (3). Seen from above the main rotor turns anticlockwise, so the body wants to turn
clockwise and the tail rotor, on the left side, pushes the tail to the right. The helicopter page is drawn the same way.

    python3 tools/drawings/lesson_heli.py
"""
import math

from lessonkit import N, SKIN, WING, SURF, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, GROUND, GREY, sky, cloud, labels, step_css, show_css, arrow, force, wrap_svg, install

DARK, BLUR = '#2A333A', '#8E9CA5'


def side(arrows=''):
    """The helicopter from the side, nose right: rotor head at (0, 0), 300 from there to the blade tips."""
    return (f'<g transform="translate(-661,-97)"><path d="M262,194 L206,118 H184 L192,212 Z" fill="{FIN}" stroke="{N}" stroke-width="2"></path>'
            f'<path d="M640,270 L630,304 M830,268 L842,304 M560,304 H870 Q890,304 896,290" stroke="{N}" stroke-width="6" fill="none" stroke-linecap="round"></path>'
            f'<path d="M905,214 C900,180 870,156 820,152 H600 C570,150 556,160 550,168 L300,190 L196,196 L190,210 L300,212 L552,230 C560,258 580,272 610,272 H860 C890,268 908,244 905,214 Z" fill="{SKIN}" stroke="{N}" stroke-width="3"></path>'
            f'<path d="M796,160 H838 C868,166 890,184 898,206 L860,210 H796 Z" fill="{FIN}"></path><rect x="676" y="170" width="70" height="38" rx="5" fill="{FIN}"></rect><rect x="604" y="170" width="46" height="38" rx="5" fill="{FIN}"></rect>'
            f'<path d="M588,151 L598,126 C620,118 740,116 762,122 L772,151 Z" fill="{WING}" stroke="{N}" stroke-width="2.4"></path><rect x="654" y="96" width="14" height="26" fill="{GREY}" stroke="{N}" stroke-width="2"></rect>'
            f'<circle cx="200" cy="150" r="46" fill="{BLUR}" fill-opacity=".25"></circle><path class="he-tail" style="transform-origin: 200px 150px" d="M200,106 V194" stroke="{N}" stroke-width="5"></path></g>'
            f'<ellipse cx="0" cy="0" rx="300" ry="9" fill="{BLUR}" fill-opacity=".4"></ellipse><path class="he-edge" d="M-300,0 H300" stroke="{N}" stroke-width="5"></path><rect x="-18" y="-7" width="36" height="13" rx="4" fill="{N}"></rect>{arrows}')


def above():
    """The helicopter from above, nose right, its rotor hub at (0, 0), 170 to the blade tips."""
    return (f'<path d="M122,0 C122,-18 110,-32 90,-33 H-30 C-54,-32 -64,-22 -70,-10 L-262,-5 L-268,0 L-262,5 L-70,10 C-64,22 -54,32 -30,33 H90 C110,32 122,18 122,0 Z" fill="{SKIN}" stroke="{N}" stroke-width="3"></path>'
            f'<path d="M80,-28 L98,-28 C112,-22 117,-10 117,0 C117,10 112,22 98,28 L80,28 Z" fill="{FIN}"></path><path d="M-216,-36 H-196 V36 H-216 Z" fill="{WING}" stroke="{N}" stroke-width="2"></path><rect x="-272" y="-4" width="46" height="8" rx="3" fill="{FIN}"></rect>'
            f'<rect x="-290" y="-19" width="58" height="7" rx="3" fill="{DARK}"></rect>'
            f'<circle r="170" fill="{BLUR}" fill-opacity=".16" stroke="{GREY}" stroke-width="1.6" stroke-dasharray="8 6"></circle><g class="he-rot">' + ''.join(f'<rect x="10" y="-5" width="160" height="10" rx="3" fill="{DARK}" transform="rotate({a})"></rect>' for a in (45, 135, 225, 315))
            + f'</g><circle r="13" fill="{GREY}" stroke="{N}" stroke-width="2.4"></circle>')


def arc_arrow(r, a0, a1, color, w=7):
    """An arrow round (0, 0) from angle a0 to a1 in degrees, screen directions (y down)."""
    p = lambda a, rr=r: (rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    s = 1 if a1 > a0 else -1
    (b1, c1), (b2, c2) = p(a1, r - 13), p(a1, r + 13)
    tip = p(a1 + s * math.degrees(22 / r))
    return (f'<path d="M{x0:.0f},{y0:.0f} A{r},{r} 0 {int(abs(a1 - a0) > 180)} {int(s > 0)} {x1:.0f},{y1:.0f}" stroke="{color}" stroke-width="{w}" fill="none"></path>'
            f'<path d="M{b1:.0f},{c1:.0f} L{b2:.0f},{c2:.0f} L{tip[0]:.0f},{tip[1]:.0f} Z" fill="{color}"></path>')


def head():
    """The rotor head with its swashplate, and the three controls."""
    # each blade is cut through near its end; the cut faces are turned towards us, noses outwards
    blade = lambda s, cls: (f'<path d="M{300 + s * 18},120 H{300 + s * 150}" stroke="{DARK}" stroke-width="12"></path><circle cx="{300 + s * 212}" cy="120" r="64" fill="#EEF3F5" stroke="{N}" stroke-width="3"></circle>'
                            f'<g class="{cls}" style="transform-origin: {300 + s * 212}px 120px"><path transform="translate({300 + s * 212},120) scale({-s},1)" d="M-50,0 C-50,-17 -16,-20 50,0 C-10,8 -50,12 -50,0 Z" fill="{SURF}" stroke="{N}" stroke-width="2.6"></path></g>')
    ctl = lambda y, cls, art: f'<rect x="640" y="{y}" width="330" height="112" rx="14" fill="{SKIN}" stroke="{GREY}" stroke-width="2"></rect><g class="{cls}">{art}</g>'
    return (f'<rect x="289" y="96" width="22" height="300" fill="{GREY}" stroke="{N}" stroke-width="2.4"></rect>'
            f'<g class="he-swash" style="transform-origin: 300px 270px"><path d="M222,262 V122 M378,262 V122" stroke="{N}" stroke-width="5"></path><rect x="204" y="256" width="192" height="18" rx="8" fill="{ORANGE}" stroke="{N}" stroke-width="2.4"></rect><rect x="204" y="276" width="192" height="18" rx="8" fill="{YELLOW}" stroke="{N}" stroke-width="2.4"></rect><path d="M236,294 V412 M364,294 V412" stroke="{N}" stroke-width="5"></path></g>' + blade(-1, 'he-bl') + blade(1, 'he-br') + f'<rect x="262" y="104" width="76" height="32" rx="8" fill="{DARK}"></rect>'
            f'<path d="M150,396 H450 V440 H150 Z" fill="{WING}" stroke="{N}" stroke-width="2.4"></path>'
            + ctl(36, 'he-hi1', f'<path d="M664,124 H726" stroke="{N}" stroke-width="5"></path><g class="he-lever" style="transform-origin: 672px 120px"><path d="M672,120 L724,86" stroke="{RUST}" stroke-width="12" stroke-linecap="round"></path></g>')
            + ctl(162, 'he-hi2', f'<path d="M664,258 H726" stroke="{N}" stroke-width="5"></path><g class="he-stick" style="transform-origin: 695px 254px"><path d="M695,254 V188" stroke="{RUST}" stroke-width="11" stroke-linecap="round"></path></g>')
            + ctl(288, 'he-hi3', f'<path d="M664,386 H726" stroke="{N}" stroke-width="5"></path><g class="he-ped1"><rect x="668" y="334" width="20" height="38" rx="4" fill="{RUST}"></rect></g><g class="he-ped2"><rect x="702" y="334" width="20" height="38" rx="4" fill="{RUST}"></rect></g>'))


def down(xs, y0, y1, color=BLUE, w=5):
    return ''.join(f'<g class="he-dn" style="animation-delay: {-i * .3:.1f}s">{arrow(x, y0, x, y1, color=color, w=w, head=14)}</g>' for i, x in enumerate(xs))


def svg():
    bar = lambda x, h, key: f'<rect x="{x}" y="{330 - h}" width="54" height="{h}" rx="4" fill="{RUST if h > 150 else ORANGE}" stroke="{N}" stroke-width="2"></rect><text x="{x + 27}" y="352" text-anchor="middle" class="sm">{{{{an.l.he_{key}}}}}</text>'
    o = [sky(), f'<g class="he-c1">{cloud(60, 90, 1.2)}</g><g class="he-c2">{cloud(860, 70, 1.1)}</g>',
         # step 1
         f'<g class="he-s1"><g transform="translate(650,170) scale(.92)">{down((-270, -200, -135, 266), 24, 190)}<g class="he-bob">{side()}</g></g>{force(650, 152, 650, 62, GREEN)}<circle cx="112" cy="306" r="88" fill="#EEF3F5" stroke="{N}" stroke-width="4"></circle>'
         f'<path d="M44,316 C46,284 84,278 180,318 C124,330 46,334 44,316 Z" fill="{SURF}" stroke="{N}" stroke-width="3"></path><path d="M170,236 L380,174" stroke="{N}" stroke-width="1.6" stroke-dasharray="6 5"></path>{arrow(104, 276, 104, 236, color=GREEN, w=5, head=13)}</g>',
         # step 2
         f'<g class="he-s2"><g transform="translate(500,222)">{above()}{arc_arrow(192, -20, -78, ORANGE)}{arc_arrow(192, 160, 102, ORANGE)}{arc_arrow(86, -62, 40, RUST)}{arc_arrow(86, 118, 220, RUST)}{force(-261, -92, -261, -26, GREEN)}<path d="M176,108 L90,36" stroke="{N}" stroke-width="1.6" stroke-dasharray="6 5"></path></g></g>',
         f'<g class="he-s3">{head()}</g>',
         # step 4
         f'<g class="he-s4"><g transform="translate(460,222)">{above()}</g>{force(640, 420, 300, 420, ORANGE)}{force(370, 28, 555, 28, BLUE)}'
         + ''.join(f'<path class="flow he-wind" d="M980,{y} H690" stroke="{BLUE}" stroke-width="3" fill="none"></path>' for y in (130, 190, 250, 310)) + '</g>',
         # step 5
         f'<g class="he-s5"><g transform="translate(350,130) scale(.66)">{down((-270, -200, -135, 266), 24, 250, w=8)}{side()}</g><path d="M660,330 H970" stroke="{N}" stroke-width="3"></path>{bar(684, 220, "high")}{bar(788, 176, "low")}{bar(892, 128, "fwd")}</g>',
         # step 6
         f'<g class="he-s6"><rect x="0" y="404" width="1000" height="36" fill="{GROUND}"></rect><g class="he-fall"><g transform="translate(420,104) scale(.8)">{"".join(arrow(x, 210, x, 30, color=BLUE, w=6, head=15) for x in (-270, -200, -135, 266))}{side()}</g></g>'
         f'<g transform="translate(884,196)"><g class="he-seed"><path d="M0,0 C20,-34 66,-40 88,-18 C66,2 30,10 0,0 Z" fill="{YELLOW}" stroke="{N}" stroke-width="2.4"></path><circle r="11" fill="{RUST}" stroke="{N}" stroke-width="2.4"></circle></g></g></g>']
    L = [(24, 428, 'start', 1, 1.2, 'wing'), (674, 60, 'start', 1, .4, 'lift'), (650, 428, 'middle', 1, 1.8, 'air'),
         (770, 110, 'middle', 2, .4, 'rotor'), (770, 340, 'middle', 2, 1.2, 'body'), (200, 116, 'middle', 2, 2, 'tail'),
         (744, 98, 'start', 3, .4, 'col'), (744, 224, 'start', 3, 1.2, 'cyc'), (744, 350, 'start', 3, 2, 'ped'), (300, 34, 'middle', 3, .8, 'angle'),
         (662, 426, 'start', 4, .4, 'fast'), (578, 34, 'start', 4, 1.2, 'slow'),
         (812, 64, 'middle', 5, .4, 'power'), (340, 400, 'middle', 5, 1.2, 'throw'),
         (170, 40, 'middle', 6, .4, 'up'), (846, 336, 'middle', 6, 1.4, 'seed')]
    o.append(labels('he', L))
    return wrap_svg(''.join(o))


S = '.an.an-heli'
CSS = ''.join([
    step_css(S, 6),
    ''.join(show_css(S, f'he-s{k}', [k]) for k in range(1, 7)), show_css(S, 'he-c1', [1, 2, 4, 5]), show_css(S, 'he-c2', [2, 6]),
    f'{S} .he-rot{{animation:he-rot 2s linear infinite}}@keyframes he-rot{{to{{transform:rotate(-360deg)}}}}',
    f'{S} .he-tail{{transform-box:view-box;animation:he-tail .3s linear infinite}}@keyframes he-tail{{to{{transform:rotate(360deg)}}}}',
    f'{S} .he-edge{{animation:he-edge .22s ease-in-out infinite alternate}}@keyframes he-edge{{from{{transform:none}}to{{transform:scaleX(.8)}}}}',
    f'{S} .he-bob{{animation:he-bob 4s ease-in-out infinite}}@keyframes he-bob{{50%{{transform:translateY(-10px)}}}}',
    f'{S} .he-dn{{animation:he-dn 1.2s linear infinite}}@keyframes he-dn{{from{{transform:translateY(-12px);opacity:.1}}50%{{opacity:1}}to{{transform:translateY(16px);opacity:.1}}}}',
    # step 3, one round of 9 s: the collective, then the cyclic, then the pedals
    ''.join(f'{S} .{c}{{transform-box:view-box;animation:{c} 9s ease-in-out infinite}}' for c in ('he-bl', 'he-br', 'he-swash', 'he-lever', 'he-stick')),
    '@keyframes he-bl{0%,4%,30%,40%,62%,100%{transform:none}14%,22%{transform:rotate(12deg)}48%,56%{transform:rotate(-7deg)}}',
    '@keyframes he-br{0%,4%,30%,40%,62%,100%{transform:none}14%,22%,48%,56%{transform:rotate(-12deg)}}',
    '@keyframes he-swash{0%,4%,30%,40%,62%,100%{transform:none}14%,22%{transform:translateY(-9px)}48%,56%{transform:rotate(-6deg)}}',
    '@keyframes he-lever{0%,4%,30%,100%{transform:none}14%,22%{transform:rotate(-20deg)}}@keyframes he-stick{0%,40%,62%,100%{transform:none}48%,56%{transform:rotate(16deg)}}',
    f'{S} .he-ped1{{animation:he-ped1 9s ease-in-out infinite}}{S} .he-ped2{{animation:he-ped2 9s ease-in-out infinite}}@keyframes he-ped1{{0%,70%,96%,100%{{transform:none}}80%,88%{{transform:translateY(-14px)}}}}@keyframes he-ped2{{0%,70%,96%,100%{{transform:none}}80%,88%{{transform:translateY(10px)}}}}',
    f'{S} .he-wind{{animation-duration:.35s}}',
    f'@media (max-width:600px){{{S} .he-s5 .sm{{font-size:19px}}}}',
    f'{S} .he-fall{{animation:he-fall 8s ease-in-out infinite}}@keyframes he-fall{{0%{{transform:translateY(-40px)}}70%,100%{{transform:translateY(134px)}}}}{S}:not(.c6) .he-fall{{animation:none}}',
    f'{S} .he-seed{{animation:he-seed 1.1s linear infinite}}@keyframes he-seed{{to{{transform:rotate(-360deg)}}}}',
])

ENTRY = """{ id: 'heli', cls: 'an-heli', ms: 10000, words: ['swashplate', 'collective', 'cyclic', 'torque', 'hover', 'ground-effect', 'autorotation'], title: t('How a helicopter flies'), steps: [
      [t('Wings that spin'), t('Each rotor blade is a thin wing. An aeroplane must move forward to make lift; a helicopter moves its wings instead, so it can rise straight up and stay over one spot.')],
      [t('Why there is a tail rotor'), t('The engine turns the rotor one way, so the body wants to turn the other way. The small tail rotor pushes sideways to stop it. The pedals change that push, and so turn the nose.')],
      [t('Three controls'), t('The collective lever changes the angle of all the blades together, to go up or down. The cyclic stick changes each blade’s angle as it goes round, which tilts the rotor and moves the helicopter that way. The pedals turn the nose.')],
      [t('Flying forward'), t('The blade moving forward meets faster air than the one moving back, so one side would lift more. The blades rise and fall on hinges, or by bending, to even it out. This also limits how fast a helicopter can go.')],
      [t('Hovering is hard work'), t('Staying still takes a lot of power, because the rotor must throw air down all the time. Close to the ground, or flying forward at a moderate speed, it needs less.')],
      [t('If the engine stops'), t('The pilot lowers the collective at once. Air now flows up through the rotor and keeps it spinning, like a falling maple seed. Near the ground the pilot raises the lever again and uses that spin to land softly.')]] },"""

LABELS = ("he_wing: t('A blade is a wing'), he_lift: t('Lift'), he_air: t('Air is pushed down'), he_rotor: t('The rotor turns'), he_body: t('The body wants to turn back'), he_tail: t('The tail rotor pushes'), "
          "he_col: t('Collective'), he_cyc: t('Cyclic'), he_ped: t('Pedals'), he_angle: t('The blade angle changes'), he_fast: t('Faster air'), he_slow: t('Slower air'), "
          "he_power: t('Power needed'), he_throw: t('Throwing air down all the time'), he_high: t('High'), he_low: t('Low'), he_fwd: t('Forward'), he_up: t('Air flows up'), he_seed: t('Like a maple seed')")

TERMS = [
    ('collective', 'Wings and controls', 'Collective', 'The lever at a helicopter pilot’s left hand. It changes the angle of all the main rotor blades at the same time, to climb or descend.', ['helicopter', 'side', 10], ['collective']),
    ('cyclic', 'Wings and controls', 'Cyclic', 'The stick in front of a helicopter pilot. It changes the angle of each blade as it goes round, so the rotor tilts and the helicopter moves that way.', ['helicopter', 'side', 10], ['cyclic']),
    ('ground-effect', 'Airport and safety', 'Ground effect', 'Close to the ground, the air cannot be pushed down as freely, so a rotor or a wing needs less power for the same lift.', None, ['ground effect']),
]
DEEP = r"""{
      eqs: [
        ['v = √(T ÷ (2 ρ A))', t('Air speed through the rotor'), t('v equals the square root of T divided by 2 rho A'),
          t('In the hover the thrust T equals the weight. Further down, the air ends up moving twice as fast.')],
        ['P = T v', t('The least power to hover'), t('P equals T times v'),
          t('A perfect rotor would need only this. A real one also has drag on its blades and needs about P ÷ 0.7.')],
        ['Q = P ÷ Ω', t('Torque on the body'), t('Q equals P divided by omega'),
          t('A slowly turning rotor needs more torque for the same power.')],
        ['F = Q ÷ l', t('Push of the tail rotor'), t('F equals Q divided by l'),
          t('The further back the tail rotor sits, the less it must push.')]],
      sym: [['T', t('Rotor thrust; in the hover it equals the weight'), 'N'], ['ρ', t('Air density'), 'kg/m³'], ['A', t('Area the blades sweep'), 'm²'], ['v', t('Air speed through the rotor'), 'm/s'],
        ['P', t('Power'), 'W'], ['Q', t('Torque'), 'N·m'], ['Ω', t('Turning speed of the rotor'), 'rad/s'], ['l', t('Distance from the rotor to the tail rotor'), 'm']],
      words: t('Autorotation, in words: the helicopter gives up height, and the air coming up through the rotor drives it, so the rotor stays at its normal speed. It comes down slowest at a moderate forward speed, often around 50 to 60 kt, and faster when it falls straight down. Near the ground the pilot first slows down by raising the nose and then uses up the energy stored in the rotor to cushion the landing.'),
      exH: t('Worked example: a 3.5 t helicopter with an 11 m rotor'),
      ex: [t('At sea level the rotor sweeps 95 m² and must lift 34.3 kN: about 361 N on each square metre.'),
        t('v ≈ √(34,300 ÷ (2 × 1.225 × 95)) ≈ 12 m/s through the rotor, and about 24 m/s further down.'),
        t('The least power is about 417 kW. With a real rotor it is nearer 600 kW, and the tail rotor needs some more.'),
        t('Take 390 turns a minute, a round value for this size: the torque is about 14.6 kN·m. With the tail rotor 6.6 m behind, it must push with about 2.2 kN.'),
        t('The blade tips move at about 225 m/s. At 240 km/h the tip going forward meets air at 291 m/s and the one going back at 158 m/s: at the same angle, 3.4 times the lift. That is what the hinges must even out.')],
      calc: { note: t('A helicopter in the hover, away from the ground. The values start at the worked example.'),
        inputs: [{ k: 'm', label: t('Mass'), min: 0.5, max: 20, step: 0.1, val: 3.5, unit: 't1' },
          { k: 'd', label: t('Rotor diameter'), min: 6, max: 30, step: 0.5, val: 11, unit: 'm1' },
          { k: 'h', label: t('Height'), min: 0, max: 5000, step: 100, val: 0, unit: 'm' }],
        run: (x, U) => { const r = U.P.hover(x.m * 1000, x.d, x.h), r0 = U.P.hover(x.m * 1000, x.d, 0), big = U.P.hover(x.m * 1000, x.d * 1.2, x.h);
          const rows = [[t('Area the blades sweep'), U.nf(r.A, 1) + ' m²'], [t('Load on each m²'), U.nf(r.load) + ' N'], [t('Air speed through the rotor'), U.nf(r.v, 1) + ' m/s'],
            [t('The least power to hover'), U.nf(r.p / 1000) + ' kW'], [t('With a real rotor, about'), U.nf(r.real / 1000) + ' kW']];
          return { rows, say: x.h > 0 ? tf(t('The thinner air here takes {p} more power than at sea level, and the engines give less.'), { p: U.pct(r.p / r0.p - 1) })
            : tf(t('A rotor 20% wider would need {p} less power. That is why helicopters have long blades.'), { p: U.pct(1 - big.p / r.p) }) }; } },
      src: [[t('FAA: Helicopter Flying Handbook (FAA-H-8083-21)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/helicopter_flying_handbook/', t('how helicopters fly, the controls and autorotation')],
        [t('Hong Kong PolyU Virtual Lab: Rotorcraft'), 'https://www.polyu.edu.hk/aae/AAEVirtualLab/modules/rotorcraft/', t('the equations for the hover')],
        [t('J. G. Leishman: Principles of Helicopter Aerodynamics (Cambridge University Press)'), '', t('how real rotors compare with the perfect one')]] }"""

QUIZ = r"""[
  [t('What would happen without a tail rotor?'), t('The body would spin the opposite way to the main rotor.'),
   [t('The helicopter could not climb.'), t('The main rotor would stop.'), t('Nothing would change.')],
   t('The engine pushes the rotor round, and the rotor pushes back on the body.'), 2],
  [t('How does a helicopter start to move forward?'), t('The rotor tilts forward, and part of its lift pulls it along.'),
   [t('The tail rotor pushes it.'), t('The engines blow backwards.'), t('Small wheels drive it.')],
   t('The cyclic stick changes each blade’s angle as it goes round, and that tilts the rotor.'), 3],
  [t('The engine stops in flight. What keeps the rotor turning?'), t('Air flowing up through it as the helicopter comes down.'),
   [t('A large battery.'), t('Nothing, it stops at once.'), t('The tail rotor.')],
   t('This is called autorotation, and pilots practise it.'), 6],
  [t('Which of these needs the most power?'), t('Hovering high above the ground.'),
   [t('Flying at a moderate speed.'), t('Hovering just above the ground.'), t('They all need the same.')],
   t('Forward speed brings fresh air to the rotor, and the ground helps to hold the air up.'), 5],
  [t('Why can’t a helicopter fly as fast as a jet?'), t('The blades going back meet air that is too slow, and those going forward meet air that is too fast.'),
   [t('It is too heavy.'), t('The doors would open.'), t('The tail is too long.')],
   t('The faster it flies, the bigger the difference between the two sides of the rotor.'), 4]]"""

if __name__ == '__main__':
    install('heli', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
