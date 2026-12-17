"""How it works: the four forces (an-forces). An airliner seen from the side, clouds streaming past: weight, lift,
thrust and drag, balanced in cruise, then a climb (more thrust, nose up) and a descent (less thrust, nose down).

    python3 tools/drawings/lesson_forces.py
"""
from lessonkit import N, SKIN, WING, NAC, FIN, BLUE, RED, GREEN, ORANGE, sky, cloud, labels, keep, step_css, force, naca, airfoil_path, wrap_svg, install

CX, CY = 510, 224          # centre of gravity: the plane turns about it
CLOUDS = [(60, 60, 1.6), (330, 120, 1.1), (560, 40, 1.4), (800, 110, 1.0), (140, 330, 1.3), (430, 400, 1.7), (700, 340, 1.2), (930, 420, 1.0),
          (260, 470, 1.2), (880, 20, 1.2), (20, 200, .9), (620, 500, 1.3), (950, 250, 1.1), (450, -40, 1.3)]


def plane():
    o = [f'<path d="M322,206 L298,138 L326,138 L374,201 Z" fill="{FIN}" stroke="{N}" stroke-width="2"></path>',
         f'<path d="M318,206 C330,203 350,200 380,200 L660,200 C700,200 722,212 727,222 C722,233 700,240 660,240 L390,240 C352,240 332,232 318,222 Z" fill="{SKIN}" stroke="{N}" stroke-width="2.2"></path>',
         f'<path d="M306,213 L362,213 L368,219 L312,219 Z" fill="{FIN}" stroke="{N}" stroke-width="1.6"></path>',
         f'<path d="M690,209 L708,211 L716,218 L696,218 Z" fill="{FIN}"></path>',
         ''.join(f'<circle cx="{x}" cy="213" r="3.4" fill="{FIN}"></circle>' for x in range(400, 660, 16)),
         f'<path d="{airfoil_path(naca(452, 238, 128, t=.11))}" fill="{WING}" stroke="{N}" stroke-width="2"></path>',
         f'<path d="M520,240 L528,247 L548,247 L544,240 Z" fill="{NAC}" stroke="{N}" stroke-width="1.6"></path>',
         f'<rect x="498" y="245" width="70" height="24" rx="11" fill="{NAC}" stroke="{N}" stroke-width="2"></rect>',
         f'<path d="M566,249 V265" stroke="{N}" stroke-width="2"></path>']
    return ''.join(o)


def svg():
    tile = ''.join(cloud(x + off, y, s) for off in (-1000, 0, 1000) for x, y, s in CLOUDS)
    o = [sky(),
         f'<g class="ff-sky"><g class="ff-move">{tile}</g></g>',
         '<g class="ff-plane">', plane(),
         f'<g class="k2"><g class="ff-lift">{force(CX, CY - 12, CX, 64, BLUE)}</g></g>',
         f'<g class="k3"><g class="ff-thrust">{force(572, 257, 748, 257, GREEN)}</g>{force(316, 216, 150, 216, ORANGE)}</g>',
         keep('ff', CX + 16, 82, 'start', 2, 'lift'), keep('ff', 640, 290, 'start', 3, 'thrust'), keep('ff', 150, 200, 'start', 3, 'drag'),
         '</g>',
         f'<g class="k1">{force(CX, CY + 18, CX, 396, RED)}<circle cx="{CX}" cy="{CY}" r="9" fill="#FFFFFF" stroke="{N}" stroke-width="2.4"></circle>'
         f'<path d="M{CX},{CY - 9} A9,9 0 0 1 {CX + 9},{CY} H{CX} Z M{CX},{CY + 9} A9,9 0 0 1 {CX - 9},{CY} H{CX} Z" fill="{N}"></path></g>',
         keep('ff', CX + 16, 384, 'start', 1, 'weight')]
    L = [(CX + 22, 186, 'start', 1, 1.4, 'cg'), (500, 34, 'middle', 4, 1, 'bal'), (500, 34, 'middle', 5, 1.6, 'climb'), (500, 34, 'middle', 6, 1.6, 'desc')]
    o.append(labels('ff', L))
    return wrap_svg(''.join(o))


S = '.an.an-forces'
CSS = ''.join([
    step_css(S, 6),
    f'{S} .ff-sky,{S} .ff-plane,{S} .ff-thrust{{transform-box:view-box;transition:transform 1.8s ease-in-out}}',
    f'{S} .ff-sky,{S} .ff-plane{{transform-origin:{CX}px {CY}px}}{S} .ff-thrust{{transform-origin:572px 257px}}',
    f'{S} .ff-move{{animation:ff-move 7s linear infinite}}@keyframes ff-move{{to{{transform:translateX(-1000px)}}}}',
    # climb: more thrust, nose up, the clouds slide down past; descent: less thrust, nose down
    f'{S}.r5 .ff-plane,{S}.r5 .ff-sky{{transform:rotate(-8deg)}}{S}.r5 .ff-thrust{{transform:scaleX(1.5)}}',
    f'{S}.r6 .ff-plane,{S}.r6 .ff-sky{{transform:rotate(5deg)}}{S}.r6 .ff-thrust{{transform:scaleX(.4)}}',
])

ENTRY = """{ id: 'forces', cls: 'an-forces', ms: 9000, words: ['lift', 'drag', 'thrust', 'centre-of-gravity'], title: t('The four forces'), steps: [
      [t('Weight'), t('Gravity pulls the aircraft down. Its whole weight, passengers, cargo and fuel included, can be thought of as acting at one point: the centre of gravity.')],
      [t('Lift'), t('The wings make lift, pushing up against the weight. The faster the aircraft flies, the more lift its wings make.')],
      [t('Thrust and drag'), t('The engines make thrust, pulling the aircraft forward. The air rubbing and pushing against it makes drag, holding it back.')],
      [t('In balance'), t('In steady cruise the forces balance: lift equals weight and thrust equals drag. The aircraft keeps the same speed and height, even at more than 800 km/h.')],
      [t('Climbing'), t('To climb, the pilots add thrust and raise the nose. The extra thrust is what carries the aircraft upwards, so a climb needs a lot more fuel than cruise.')],
      [t('Descending'), t('To descend, the pilots bring the thrust back, often to idle, and lower the nose a little. Weight now helps pull the aircraft forward and down, a long and gentle glide towards the airport.')]] },"""

LABELS = ("ff_weight: t('Weight'), ff_lift: t('Lift'), ff_thrust: t('Thrust'), ff_drag: t('Drag'), ff_cg: t('Centre of gravity'), "
          "ff_bal: t('Lift = weight, thrust = drag: steady flight'), ff_climb: t('More thrust, nose up: climbing'), "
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
