"""How it works: flaps, slats and spoilers (an-flaps). One wing section with a slat, a flap and a spoiler: clean for
cruise, a little out for take-off, fully out for landing, and the spoilers up after touchdown. Lift and drag arrows
grow and shrink with each setting.

    python3 tools/drawings/lesson_flaps.py
"""
from lessonkit import N, SURF, AIR, BLUE, ORANGE, GROUND, sky, labels, keep, step_css, force, naca, airfoil_path, wrap_svg, install, cloud, wing_defs, wing_inside, beads, beads_css

NOSE, PY, C = 200, 214, 540
SL, FL, SH, SP0, SP1 = 0.12, 0.80, 0.87, 0.56, 0.76      # slat back edge, flap front edge, end of the shroud, spoiler front and back


def at(af, x, side):
    """The point on the upper (side 1) or lower (side 2) surface nearest chord fraction x."""
    return min(af, key=lambda r: abs(r[0] - x))[side]


def main_path(af):
    """The fixed part of the wing: from the slat to the flap, its upper skin running on over the flap's nose (the shroud)."""
    up = [u for x, u, l in af if SL - 1e-9 <= x <= SH + 1e-9]
    lo = [l for x, u, l in af if SL - 1e-9 <= x <= FL + 1e-9]
    ex, ey = up[-1]
    pts = up + [(ex, ey + 4)] + list(reversed(lo))
    return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + ' Z'


def svg():
    af = naca(NOSE, PY, C, m=0.045, t=0.12, n=80)
    slat_p, flap_p = at(af, SL, 1), at(af, FL, 1)
    up = [u for x, u, l in af if SP0 <= x <= SP1]
    spoiler = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in up) + ' L' + ' L'.join(f'{x:.1f},{y + 6:.1f}' for x, y in reversed(up)) + ' Z'
    top = lambda y: f'M0,{y} C300,{y} 400,{y - 18} 520,{y - 14} C640,{y - 10} 780,{y + 14} 1000,{y + 26}'
    bot = lambda y: f'M0,{y} C300,{y} 600,{y + 4} 1000,{y + 14}'
    air = [top(60), top(100), top(140)], [bot(300), bot(340), bot(380)]
    o = [sky(), wing_defs(PY - 10, 46, 'flskin'), cloud(90, 60, 1.6), cloud(850, 330, 1.8),
         f'<rect class="k4" x="0" y="414" width="1000" height="26" fill="{GROUND}"></rect>',
         ''.join(f'<path class="flow" d="{d}" stroke="{AIR}" stroke-width="2.2" fill="none"></path>' for d in air[0] + air[1]),
         ''.join(beads(d, 'fast') for d in air[0]) + ''.join(beads(d, '') for d in air[1]),
         f'<g class="fl-flap"><path d="{airfoil_path(af, FL, 1)}" fill="{SURF}" stroke="{N}" stroke-width="2"></path></g>',
         f'<path d="{main_path(af)}" fill="url(#flskin)" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path>', wing_inside(af, (0.2, 0.54)),
         f'<g class="fl-spoil"><path d="{spoiler}" fill="{SURF}" stroke="{N}" stroke-width="1.8"></path></g>',
         f'<g class="fl-slat"><path d="{airfoil_path(af, 0, SL)}" fill="{SURF}" stroke="{N}" stroke-width="2"></path></g>',
         f'<g class="fl-lift">{force(440, 186, 440, 76, BLUE)}</g>',
         f'<g class="fl-drag">{force(NOSE + C + 22, 222, NOSE + C + 142, 222, ORANGE)}</g>',
         keep('fl', 422, 128, 'end', 1, 'lift'), keep('fl', NOSE + C + 30, 206, 'start', 1, 'drag')]
    sx, sy = at(af, 0.04, 2)
    L = [(500, 36, 'middle', 1, .6, 'clean'), (sx - 6, sy + 40, 'middle', 1, 1.4, 'slat'), (NOSE + C * 0.92, 290, 'middle', 1, 2, 'flap'),
         ((up[0][0] + up[-1][0]) / 2, up[0][1] - 34, 'middle', 1, 2.6, 'spoiler'),
         (500, 36, 'middle', 2, 1.4, 'to'), (500, 36, 'middle', 3, 1.6, 'ld'), (500, 404, 'middle', 3, 2.6, 'slot'),
         (500, 36, 'middle', 4, 1.2, 'sp')]
    o.append(labels('fl', L))
    # remember the hinge points for the CSS
    global HINGES
    HINGES = {'slat': at(af, SL, 1), 'flap': at(af, FL, 2), 'spoil': up[0]}
    return wrap_svg(''.join(o))


SVG = svg()
S = '.an.an-flaps'
(slx, sly), (fx, fy), (spx, spy) = HINGES['slat'], HINGES['flap'], HINGES['spoil']
SLAT = {2: 'translate(-8px,5px) rotate(-8deg)', 3: 'translate(-14px,10px) rotate(-16deg)'}
FLAP = {2: 'translate(10px,4px) rotate(10deg)', 3: 'translate(20px,10px) rotate(28deg)'}
LIFT = {1: 'none', 2: 'scaleY(1.2)', 3: 'scaleY(1.45)', 4: 'scaleY(.3)'}
DRAG = {1: 'scaleX(.35)', 2: 'scaleX(.6)', 3: 'scaleX(1)', 4: 'scaleX(1.25)'}
CSS = ''.join([
    step_css(S, 4), beads_css(S),
    f'{S} .fl-slat,{S} .fl-flap,{S} .fl-spoil,{S} .fl-lift,{S} .fl-drag{{transform-box:view-box;transition:transform 1.8s ease-in-out}}',
    f'{S} .fl-slat{{transform-origin:{slx:.1f}px {sly:.1f}px}}{S} .fl-flap{{transform-origin:{fx:.1f}px {fy:.1f}px}}{S} .fl-spoil{{transform-origin:{spx:.1f}px {spy:.1f}px}}',
    f'{S} .fl-lift{{transform-origin:440px 186px}}{S} .fl-drag{{transform-origin:{NOSE + C + 22}px 222px}}',
    ''.join(f'{S}.r{k} .fl-slat{{transform:{v}}}' for k, v in SLAT.items()),
    ''.join(f'{S}.r{k} .fl-flap{{transform:{v}}}' for k, v in FLAP.items()),
    ''.join(f'{S}.r{k} .fl-lift{{transform:{v}}}' for k, v in LIFT.items()),
    ''.join(f'{S}.r{k} .fl-drag{{transform:{v}}}' for k, v in DRAG.items()),
    f'{S}.r4 .fl-spoil{{transform:rotate(-40deg)}}{S}.c4 .fl-lift{{transition-delay:.6s}}',
    f'{S}.c1 .fl-slat path,{S}.c1 .fl-flap path,{S}.c1 .fl-spoil path,{S}.c2 .fl-slat path,{S}.c2 .fl-flap path,{S}.c3 .fl-slat path,{S}.c3 .fl-flap path,{S}.c4 .fl-spoil path{{fill:#E9A26B}}',
])

ENTRY = """{ id: 'flaps', cls: 'an-flaps', ms: 9000, words: ['high-lift', 'stall', 'drag', 'control-surfaces'], title: t('Flaps, slats and spoilers'), steps: [
      [t('A clean wing'), t('In cruise the wing is clean: the slats at the front, the flaps at the back and the spoilers on top all lie flush. Slim and slippery, it suits high speed, but on its own it would need a very fast take-off and landing.')],
      [t('Take-off'), t('For take-off the slats slide forward and the flaps run out a little. The wing gets bigger and more curved, so it makes enough lift at a lower speed, without too much extra drag.')],
      [t('Landing'), t('For landing the slats and flaps run out fully and the flaps droop steeply. The wing makes the most lift at low speed, and the extra drag lets the aircraft come down slowly and steeply. Air rushing through the gaps keeps the flow on the wing and puts off the stall.')],
      [t('Spoilers'), t('The moment the wheels touch down, the spoilers spring up. They spoil the airflow over the wing and dump the lift, so the weight presses on the wheels and the brakes can grip. In flight, raised a little, they work as speed brakes.')]] },"""

LABELS = ("fl_lift: t('Lift'), fl_drag: t('Drag'), fl_clean: t('Clean wing: fast cruise'), fl_slat: t('Slat'), fl_flap: t('Flap'), "
          "fl_spoiler: t('Spoiler'), fl_to: t('Take-off: more lift, a little more drag'), fl_ld: t('Landing: most lift, lots of drag'), "
          "fl_slot: t('Air through the gaps keeps the flow on the wing'), fl_sp: t('Spoilers up: lift dumped, the brakes grip')")

# The Go deeper panel (see the app's deepView()). Worked example checked by tools/tests/deep.test.mjs.
DEEP = r"""{
      eqs: [
        ['V_S = √(2W ÷ (ρ S C_{L,max}))', t('Stall speed'), t('V S equals the square root of two W divided by rho times S times C L max'),
          t('Set lift equal to weight at the highest lift coefficient the wing can reach, and solve for the speed. Below this speed the wing cannot carry the weight.')],
        ['V_{flaps} ÷ V_{clean} = √(C_{L,max,clean} ÷ C_{L,max,flaps})', t('What flaps buy'), t('V flaps over V clean equals the square root of C L max clean over C L max flaps'),
          t('The stall speed falls with the square root of the gain in maximum lift coefficient: nearly doubling it cuts the stall speed by about a quarter.')],
        ['V_{app} ≈ 1.3 V_S', t('Approach speed'), t('V app is about 1.3 times V S'),
          t('Pilots fly the final approach at about 1.3 times the stall speed in the landing configuration, a margin for gusts and turns.')]],
      sym: [['V_S', t('Stall speed'), 'm/s'], ['W', t('Weight: mass × g'), 'N'], ['ρ', t('Air density'), 'kg/m³'], ['S', t('Wing area'), 'm²'],
        ['C_{L,max}', t('Maximum lift coefficient, just before the stall'), '–'], ['V_{app}', t('Approach speed'), 'm/s']],
      exH: t('Worked example: an A320-size airliner landing'),
      ex: [t('The aircraft lands with a mass of 64 t, so W = 64 000 kg × 9.81 m/s² ≈ 628 kN. At sea level ρ = 1.225 kg/m³, and the wing area is S = 122.6 m².'),
        t('With a clean wing, C_{L,max} ≈ 1.5: V_S = √(2 × 627 840 ÷ (1.225 × 122.6 × 1.5)) ≈ 74.7 m/s, that is 269 km/h or 145 kt.'),
        t('With slats and flaps fully out, C_{L,max} ≈ 2.8: V_S ≈ 54.6 m/s, that is 197 km/h or 106 kt, 0.73 times the clean stall speed.'),
        t('The approach speed is then about 1.3 × 54.6 ≈ 71 m/s, 256 km/h or 138 kt, instead of 97 m/s, 349 km/h or 189 kt with a clean wing.'),
        t('Landing about 90 km/h slower needs a much shorter runway: the energy the brakes must take in goes with the square of the speed.')],
      calc: { note: t('An A320-size wing of 122.6 m². The maximum lift coefficients are typical values: about 1.5 clean, 2.2 for take-off and 2.8 for landing. Speeds are true airspeeds.'),
        inputs: [{ k: 'm', label: t('Mass'), min: 40, max: 78, step: 1, val: 64, unit: 't' },
          { k: 'f', label: t('Slats and flaps'), min: 0, max: 2, step: 1, val: 2, unit: 'list', names: [t('Clean'), t('Take-off'), t('Landing')] },
          { k: 'h', label: t('Airport height'), min: 0, max: 4000, step: 50, val: 0, unit: 'm' }],
        run: (x, U) => { const CL = [1.5, 2.2, 2.8], rho = U.P.rho(x.h), W = x.m * 1000 * U.P.g, vs = U.P.vstall(W, rho, 122.6, CL[x.f]), vc = U.P.vstall(W, rho, 122.6, CL[0]);
          return { rows: [[t('Maximum lift coefficient'), U.nf(CL[x.f], 1)], [t('Stall speed'), U.spd(vs)], [t('Approach speed'), U.spd(1.3 * vs)]],
            say: x.f ? tf('With a clean wing the stall speed would be {v}.', { v: U.spd(vc) }) + (x.h > 1000 ? ' ' + t('The thin air of a high airport raises every speed.') : '')
              : t('No aircraft lands like this in normal service: the approach would be far too fast for the runway.'), warn: !x.f }; } },
      src: [[t('FAA: Pilot’s Handbook of Aeronautical Knowledge (FAA-H-8083-25)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/phak', t('chapter 5, Aerodynamics of Flight, and chapter 6, Flight Controls')],
        [t('FAA: Airplane Flying Handbook (FAA-H-8083-3)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/airplane_handbook', t('the approach at about 1.3 times the stall speed')],
        [t('NASA Glenn Research Center: The Lift Equation'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/lift-equation/'],
        [t('J. D. Anderson: Introduction to Flight (McGraw-Hill)'), '', t('the sections on stall speed and high-lift devices')]] }"""

QUIZ = r"""[
  [t('Why are the flaps lowered for landing?'), t('They let the wing make enough lift at a lower speed.'),
   [t('To make the aircraft faster.'), t('To save fuel.'), t('To hold the aircraft on the runway.')],
   t('Flaps raise the wing’s highest lift coefficient, so the stall speed falls and the aircraft can land slower.'), 3],
  [t('Why use less flap for take-off than for landing?'), t('Full flap adds a lot of drag, which would slow the climb.'),
   [t('Flaps don’t work at take-off.'), t('The wing is too heavy.'), t('The rules forbid it.')],
   t('A little flap gives extra lift for a shorter run without too much drag.'), 2],
  [t('The flaps raise the wing’s highest lift coefficient from 1.5 to 2.8. What happens to the stall speed?'), t('It falls by about a quarter.'),
   [t('It halves.'), t('It doubles.'), t('It doesn’t change.')],
   t('The stall speed goes with the square root: √(1.5 ÷ 2.8) ≈ 0.73.'), 3],
  [t('What do the spoilers do after touchdown?'), t('They spoil the lift, so the weight presses on the wheels and the brakes work.'),
   [t('They make more lift.'), t('They push the aircraft backwards.'), t('They cool the brakes.')],
   t('Without lift, the full weight rests on the tyres, so the brakes can grip.'), 4],
  [t('What is a clean wing?'), t('A wing with the flaps and slats tucked away, as in cruise.'),
   [t('A wing that has just been washed.'), t('A wing without engines.'), t('A wing with the flaps fully down.')],
   t('In cruise the aircraft is fast enough without extra lift, and a clean wing has the least drag.'), 1]]"""

if __name__ == '__main__':
    install('flaps', SVG, CSS, ENTRY, LABELS, 4, deep=DEEP, quiz=QUIZ)
