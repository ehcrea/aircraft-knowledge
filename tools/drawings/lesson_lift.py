"""How it works: how a wing makes lift (an-lift). An airfoil in a stream of air: faster air and lower pressure on top,
air pushed down behind it, more lift with a higher angle of attack, and the stall when the angle gets too steep.

    python3 tools/drawings/lesson_lift.py
"""
from lessonkit import N, AIR, BLUE, ORANGE, RED, RUST, GREY, sky, labels, step_css, arrow, force, naca, airfoil_path, wrap_svg, install, cloud, wing_defs, wing_inside, beads, beads_css

PX, PY, C = 400, 228, 380          # pivot (about a third of the chord back) and chord; the nose is at x 250
NOSE = 250

# streamlines: A smooth (steps 1 to 3), B at a higher angle of attack (step 4), C stalled (step 5)
A_TOP = ['M0,80 C250,80 330,62 430,66 C540,70 700,96 1000,112',
         'M0,122 C230,122 320,104 430,110 C540,116 690,148 1000,166',
         'M0,170 C170,170 240,160 330,164 C430,168 560,190 640,212 C720,232 850,244 1000,250']
A_BOT = ['M0,262 C200,262 300,256 420,256 C540,256 620,250 700,252 C800,256 900,266 1000,272',
         'M0,306 C300,306 600,300 1000,314', 'M0,350 C300,350 600,346 1000,358']
B_TOP = ['M0,80 C250,80 330,56 430,60 C540,64 700,100 1000,124',
         'M0,122 C230,122 320,96 430,102 C540,110 690,160 1000,186',
         'M0,166 C160,166 230,150 330,156 C430,162 560,200 650,238 C730,266 850,280 1000,288']
B_BOT = ['M0,268 C200,268 320,266 440,270 C560,276 640,282 720,288 C820,294 900,300 1000,304',
         'M0,316 C300,316 600,318 1000,332', 'M0,358 C300,358 600,358 1000,370']
C_TOP = ['M0,80 C250,80 360,44 500,46 C640,48 800,70 1000,80',
         'M0,124 C200,124 280,92 400,92 C560,94 800,110 1000,118',
         'M0,170 C170,170 230,142 300,130 C380,118 480,118 560,128 C680,142 840,150 1000,152']
C_BOT = ['M0,270 C200,270 380,284 520,302 C620,314 760,322 1000,328',
         'M0,330 C300,330 600,342 1000,352', 'M0,370 C300,370 600,378 1000,386']
EDDIES = [(470, 170, 13), (545, 192, 15), (620, 220, 17), (705, 244, 16), (790, 262, 14)]


def lines(top, bot, cls):
    return (f'<g class="{cls}">' + ''.join(f'<path class="flow lf-fast" d="{d}" stroke="{AIR}" stroke-width="2.4" fill="none"></path>' for d in top)
            + ''.join(f'<path class="flow lf-slow" d="{d}" stroke="{AIR}" stroke-width="2.4" fill="none"></path>' for d in bot)
            + ''.join(beads(d, 'fast') for d in top) + ''.join(beads(d, '') for d in bot) + '</g>')


def eddy(x, y, r):
    return (f'<g class="lf-eddy" style="transform-origin: {x}px {y}px"><path d="M{x + r},{y} A{r},{r} 0 1 1 {x},{y - r} A{r * 0.6:.1f},{r * 0.6:.1f} 0 1 1 {x - r * 0.4:.1f},{y + r * 0.3:.1f}" '
            f'stroke="{AIR}" stroke-width="2.4" fill="none" stroke-linecap="round"></path></g>')


def svg():
    af = naca(NOSE, PY, C)
    sign = lambda x, y, txt, col: (f'<g><circle cx="{x}" cy="{y}" r="13" fill="{col}"></circle>'
                                   f'<path d="M{x - 6},{y} H{x + 6}' + (f' M{x},{y - 6} V{y + 6}' if txt == '+' else '') + '" stroke="#FFFFFF" stroke-width="2.6"></path></g>')
    glow = lambda gid, col: f'<radialGradient id="{gid}"><stop offset="0" stop-color="{col}" stop-opacity=".62"></stop><stop offset="1" stop-color="{col}" stop-opacity="0"></stop></radialGradient>'
    o = [sky(), wing_defs(PY - 10, 34, 'lfskin'), '<defs>' + glow('lflow', BLUE) + glow('lfhigh', ORANGE) + '</defs>',
         cloud(110, 70, 1.5), cloud(820, 60, 1.9), cloud(690, 400, 1.3),
         ''.join(arrow(18, y, 58, y, color=GREY, w=2) for y in (100, 180, 300, 380)),
         lines(A_TOP, A_BOT, 'lf-A'), lines(B_TOP, B_BOT, 'lf-B'),
         '<g class="lf-C">' + lines(C_TOP, C_BOT, '') + ''.join(eddy(*e) for e in EDDIES) + '</g>',
         # the airflow's direction, to measure the angle of attack against
         f'<path class="k4" d="M{NOSE - 40},{PY} H{PX + 60}" stroke="{N}" stroke-width="1.6" stroke-dasharray="6 5" fill="none"></path>',
         '<g class="lf-wing">',
         f'<g class="k2 lf-press"><ellipse cx="410" cy="178" rx="200" ry="74" fill="url(#lflow)"></ellipse><ellipse cx="400" cy="262" rx="170" ry="50" fill="url(#lfhigh)"></ellipse></g>',
         f'<path d="{airfoil_path(af)}" fill="url(#lfskin)" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path>', wing_inside(af, (0.2, 0.62)),
         f'<path class="k4" d="M{NOSE - 40},{PY} H{NOSE + C}" stroke="{RUST}" stroke-width="1.8" stroke-dasharray="6 5" fill="none"></path>',
         '<g class="k2 lf-press">' + ''.join(sign(x, y, '-', BLUE) for x, y in ((330, 168), (420, 164), (510, 178))) + ''.join(sign(x, y, '+', ORANGE) for x, y in ((340, 262), (460, 260))) + '</g>',
         '</g>',
         f'<g class="k3"><g class="lf-lift">{force(420, 196, 420, 64, BLUE)}</g></g>',
         f'<g class="k3 lf-dw">{arrow(680, 236, 770, 288, color=RUST, w=3, head=11)}</g>']
    L = [(NOSE - 14, PY + 36, 'end', 1, 1, 'le'), (NOSE + C + 14, PY + 32, 'start', 1, 2, 'te'), (500, 418, 'middle', 1, 3, 'air'),
         (500, 36, 'middle', 2, 1, 'fast'), (500, 412, 'middle', 2, 3, 'slow'),
         (440, 78, 'start', 3, 1, 'lift'), (988, 312, 'end', 3, 2.5, 'down'),
         (NOSE - 50, PY + 6, 'end', 4, 2, 'aoa'), (440, 50, 'start', 4, 2.5, 'more'),
         (500, 36, 'middle', 5, 2, 'stall'), (440, 150, 'start', 5, 3.5, 'lost')]
    o.append(labels('lf', L))
    return wrap_svg(''.join(o))


S = '.an.an-lift'
CSS = ''.join([
    step_css(S, 5), beads_css(S),
    f'{S} .lf-fast{{animation-duration:.3s}}{S} .lf-slow{{animation-duration:.85s}}',
    f'{S} .lf-wing,{S} .lf-lift{{transform-box:view-box}}{S} .lf-wing{{transform-origin:{PX}px {PY}px}}{S} .lf-lift{{transform-origin:420px 196px}}',
    # step 4: a higher angle of attack, more lift
    f'{S}.r4 .lf-wing{{transform:rotate(8deg)}}{S}.c4 .lf-wing{{animation:lf-a4 1.6s ease-in-out both}}@keyframes lf-a4{{from{{transform:none}}to{{transform:rotate(8deg)}}}}',
    f'{S}.r4 .lf-lift{{transform:scaleY(1.25)}}{S}.c4 .lf-lift{{animation:lf-l4 1.6s ease-in-out both}}@keyframes lf-l4{{from{{transform:none}}to{{transform:scaleY(1.25)}}}}',
    # step 5: the stall
    f'{S}.r5 .lf-wing{{transform:rotate(17deg)}}{S}.c5 .lf-wing{{animation:lf-a5 2s ease-in-out both}}@keyframes lf-a5{{from{{transform:rotate(8deg)}}to{{transform:rotate(17deg)}}}}',
    f'{S}.r5 .lf-lift{{transform:scaleY(.45)}}{S}.c5 .lf-lift{{animation:lf-l5 1.4s 2.4s ease-in both}}@keyframes lf-l5{{from{{transform:scaleY(1.25)}}to{{transform:scaleY(.45)}}}}',
    f'{S}.r5 .lf-press,{S}.r5 .lf-dw{{opacity:0}}',
    # which streamlines show
    f'{S}.r4 .lf-A{{opacity:0}}{S} .lf-B,{S} .lf-C{{opacity:0}}{S}.r4 .lf-B{{opacity:1}}{S}.c4 .lf-B{{animation:an-fade 1s 1.4s both}}',
    f'{S}.r5 .lf-B{{opacity:0}}{S}.r5 .lf-C{{opacity:1}}{S}.c5 .lf-C{{animation:an-fade 1s 1.8s both}}',
    # the old streamlines stay until the new ones fade in
    f'{S}.c4 .lf-A{{animation:an-fade 1s 1.4s reverse both}}{S}.c5 .lf-B{{animation:an-fade 1s 1.8s reverse both}}',
    f'{S} .lf-eddy{{transform-box:view-box;animation:lf-spin 1.4s linear infinite}}@keyframes lf-spin{{to{{transform:rotate(360deg)}}}}',
])

ENTRY = """{ id: 'lift', cls: 'an-lift', ms: 9000, words: ['airfoil', 'lift', 'angle-of-attack', 'stall', 'leading-trailing'], title: t('How a wing makes lift'), steps: [
      [t('The airfoil'), t('Cut through a wing and you see its airfoil: rounded at the front, thin and sharp at the back, and more curved on top than underneath. As the aircraft moves, air flows past it, above and below.')],
      [t('Faster on top, lower pressure'), t('The air going over the curved top speeds up, and faster air presses less: the pressure above the wing drops. Underneath, the air is slower and presses a little harder. The difference pushes the wing up.')],
      [t('Pushing air down'), t('The wing also bends the airflow downwards behind it. Pushing all that air down pushes the wing up: action and reaction. Both are ways of describing the same force, lift.')],
      [t('Angle of attack'), t('Tilting the wing a little more into the airflow, a higher angle of attack, makes more lift. Pilots raise the nose to climb, and an aircraft flying slowly needs a higher angle to carry its weight.')],
      [t('The stall'), t('Tilt the wing too far, about 15 degrees or more, and the air can no longer follow the curved top. It breaks away in swirls, the lift drops suddenly and the wing stalls. To recover, the pilot lowers the nose so the air flows smoothly again.')]] },"""

LABELS = ("lf_le: t('Leading edge'), lf_te: t('Trailing edge'), lf_air: t('Air flowing past the wing'), "
          "lf_fast: t('Faster air above: lower pressure'), lf_slow: t('Slower air below: higher pressure'), "
          "lf_lift: t('Lift'), lf_down: t('Air pushed down'), lf_aoa: t('Angle of attack'), lf_more: t('More lift'), "
          "lf_stall: t('Too steep: the air breaks away'), lf_lost: t('Lift is lost')")

TERMS = [
    ('airfoil', 'Wings and controls', 'Airfoil', 'The shape of a wing seen in cross-section: rounded at the leading edge, sharp at the trailing edge and usually more curved on top. Propeller blades and tail surfaces have airfoils too.', None, ['airfoil', 'airfoils', 'aerofoil']),
    ('angle-of-attack', 'Wings and controls', 'Angle of attack', 'The angle between the wing and the air flowing towards it. A bigger angle makes more lift, up to the stall, when the airflow breaks away from the top of the wing.', None, ['angle of attack']),
]

# The Go deeper panel (see the app's deepView()). Worked example checked by tools/tests/deep.test.mjs.
DEEP = r"""{
      eqs: [
        ['L = ½ ρ V^2 S C_L', t('The lift equation'), t('L equals one half times rho times V squared times S times C L'),
          t('Lift grows with the air density, the wing area and the lift coefficient, and with the square of the speed: twice as fast gives four times the lift.')],
        ['p + ½ ρ V^2 = constant', t('Bernoulli’s equation'), t('p plus one half rho V squared is constant'),
          t('Along a streamline, where the air moves faster its pressure is lower. The faster air over the top of the wing has a lower pressure than the slower air below it.')],
        ['C_L ≈ 2π α', t('Thin airfoil theory'), t('C L is about two pi times alpha'),
          t('For a thin airfoil at a small angle of attack, with α in radians: about 0.11 more lift coefficient per degree. A real wing gets somewhat less, and past the stall angle the rule no longer holds.')]],
      sym: [['L', t('Lift'), 'N'], ['ρ', t('Air density'), 'kg/m³'], ['V', t('True airspeed'), 'm/s'], ['S', t('Wing area'), 'm²'],
        ['C_L', t('Lift coefficient: how hard the wing works, set by its shape and the angle of attack'), '–'], ['p', t('Static pressure'), 'Pa'], ['α', t('Angle of attack'), 'rad']],
      exH: t('Worked example: an A320-size airliner in cruise'),
      ex: [t('The aircraft has a mass of 70 t, so its weight is W = 70 000 kg × 9.81 m/s² ≈ 687 kN. In level flight the lift must equal the weight: L = 687 kN.'),
        t('It cruises at 11 000 m, where the standard atmosphere gives ρ ≈ 0.364 kg/m³, at about 230 m/s (828 km/h, 447 kt). The wing area is S = 122.6 m².'),
        t('The dynamic pressure is ½ ρ V² = 0.5 × 0.364 × 230² ≈ 9 630 Pa.'),
        t('So the lift coefficient needed is C_L = L ÷ (½ ρ V² S) = 687 000 ÷ (9 630 × 122.6) ≈ 0.58.'),
        t('That is well below the about 1.5 at which a clean wing stalls. The thin, cold air high up is made up for by the high speed.')],
      calc: { note: t('Change one value at a time and see whether the lift still carries the weight. The values start at the worked example.'),
        inputs: [{ k: 'v', label: t('Speed'), min: 150, max: 1000, step: 2, val: 828, unit: 'kmh' }, { k: 'h', label: t('Height'), min: 0, max: 13000, step: 100, val: 11000, unit: 'm' },
          { k: 's', label: t('Wing area'), min: 10, max: 850, step: 0.1, val: 122.6, unit: 'm2' }, { k: 'cl', label: t('Lift coefficient'), min: 0.1, max: 2.5, step: 0.01, val: 0.58, unit: '' },
          { k: 'm', label: t('Mass'), min: 1, max: 600, step: 1, val: 70, unit: 't' }],
        run: (x, U) => { const rho = U.P.rho(x.h), L = U.P.lift(rho, x.v / 3.6, x.s, x.cl), W = x.m * 1000 * U.P.g, r = L / W;
          return { rows: [[t('Air density'), U.nf(rho, 3) + ' kg/m³'], [t('Lift'), U.kN(L)], [t('Weight'), U.kN(W)], [t('Lift ÷ weight'), U.nf(r, 2)]], warn: x.cl > 1.5,
            say: x.cl > 1.5 ? t('A clean wing stalls at a lift coefficient of about 1.5: this much needs flaps and slats.')
              : r > 1.02 ? t('Lift is more than the weight: the aircraft climbs, or it could carry more.')
              : r < 0.98 ? t('Lift is less than the weight: the aircraft sinks, unless it flies faster or raises its nose for a higher lift coefficient.')
              : t('Lift equals the weight: steady level flight.') }; } },
      src: [[t('NASA Glenn Research Center: The Lift Equation'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/lift-equation/'],
        [t('NASA Glenn Research Center: Bernoulli’s Equation'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/bernoullis-equation/'],
        [t('NASA Glenn Research Center: Earth Atmosphere Model'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/earth-atmosphere-equation-metric/', t('the air density at each height, after ICAO Doc 7488, the Manual of the ICAO Standard Atmosphere')],
        [t('FAA: Pilot’s Handbook of Aeronautical Knowledge (FAA-H-8083-25)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/phak', t('chapter 5, Aerodynamics of Flight')],
        [t('J. D. Anderson: Introduction to Flight (McGraw-Hill)'), '', t('the chapter on airfoils and wings, for thin airfoil theory')]] }"""

QUIZ = r"""[
  [t('Why does the air over the top of a wing go faster?'), t('The wing’s shape and angle bend the flow, which lowers the pressure above it.'),
   [t('It has to meet the air from underneath again at the trailing edge.'), t('The top is longer, so the air has further to go in the same time.'), t('The engines blow air over it.')],
   t('In fact the air over the top reaches the trailing edge first: nothing makes the two streams meet again.'), 2],
  [t('A wing pushes air down behind it. What does that do to the wing?'), t('The air pushes the wing up: action and reaction.'),
   [t('Nothing, only the pressure counts.'), t('It slows the aircraft down but makes no lift.'), t('It only happens at take-off.')],
   t('The lower pressure on top and the air pushed down are two ways of describing the same lift.'), 3],
  [t('An aircraft slows down but must keep its height. What must the pilot do?'), t('Raise the nose a little, for a bigger angle of attack.'),
   [t('Lower the nose to keep the speed up.'), t('Nothing, because lift does not depend on speed.'), t('Retract the flaps.')],
   t('Slower air gives less lift, so the wing must meet it at a steeper angle to carry the same weight.'), 4],
  [t('What is a stall?'), t('The air breaks away from the top of the wing and the lift drops suddenly.'),
   [t('The engine stops.'), t('The aircraft flies too slowly for its engines.'), t('Ice forms on the wing.')],
   t('A stall is about the angle of attack, not the engines, and it can happen at any speed.'), 5],
  [t('How does a pilot recover from a stall?'), t('Lower the nose, so the air flows smoothly over the wing again.'),
   [t('Pull the nose up to climb away.'), t('Bank hard to one side.'), t('Lower the flaps fully at once.')],
   t('Only a smaller angle of attack lets the air follow the wing again; then the pilot adds power and climbs away.'), 5]]"""

if __name__ == '__main__':
    install('lift', svg(), CSS, ENTRY, LABELS, 5, TERMS, DEEP, quiz=QUIZ)
