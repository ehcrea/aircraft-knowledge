"""How it works: from gate to gate (an-phases). A flight profile from one airport to another: taxi out, take-off,
climb, cruise, descent and approach, landing and taxi in. The aircraft moves along the route step by step and each
leg is drawn in as it is reached.

    python3 tools/drawings/lesson_phases.py
"""
from lessonkit import N, GROUND, GREY, FIN, sky, cloud, labels, keep, step_css, k_css, side_plane, wrap_svg, install

SEGS = ['M60,376 L150,376',
        'M150,376 L250,376 C280,376 305,366 330,350',
        'M330,350 C400,300 450,112 540,110',
        'M540,110 L700,110',
        'M700,110 C760,110 790,220 820,290 L866,376',
        'M866,376 L950,376']
# where the aircraft sits at each step: x, y, rotation
POS = {1: (130, 371, 0), 2: (318, 350, -22), 3: (438, 203, -32), 4: (640, 103, 0), 5: (826, 283, 34), 6: (940, 371, 0)}


def svg():
    o = [sky(),
         ''.join(cloud(x, y, s) for x, y, s in ((190, 150, 1.3), (610, 220, 1.0), (880, 70, 1.1), (440, 320, .8), (60, 250, .9))),
         f'<rect x="0" y="382" width="1000" height="58" fill="{GROUND}"></rect>',
         f'<rect x="110" y="378" width="200" height="6" fill="{N}" opacity=".55"></rect><rect x="790" y="378" width="160" height="6" fill="{N}" opacity=".55"></rect>',
         f'<path d="M14,382 V356 H74 V382 Z M954,382 V356 H996 V382 Z" fill="{FIN}" opacity=".85"></path>',
         f'<path d="{" ".join(SEGS)}" stroke="{GREY}" stroke-width="2" stroke-dasharray="5 6" fill="none"></path>',
         ''.join(f'<path class="rope k{i}" pathLength="100" d="{d}" stroke="{N}" stroke-width="3.4" fill="none" stroke-linecap="round"></path>' for i, d in enumerate(SEGS, 1)),
         f'<g class="ph-plane">{side_plane(s=1.15)}</g>',
         keep('ph', 100, 414, 'middle', 1, 'taxi'), keep('ph', 250, 414, 'middle', 2, 'to'), keep('ph', 404, 262, 'end', 3, 'climb'),
         keep('ph', 620, 92, 'middle', 4, 'cruise'), keep('ph', 822, 196, 'start', 5, 'desc'), keep('ph', 880, 414, 'middle', 6, 'land')]
    L = [(610, 268, 'middle', k, 1.2, f'f{k}') for k in range(1, 7)]
    o.append(labels('ph', L))
    return wrap_svg(''.join(o))


S = '.an.an-phases'
CSS = ''.join([
    step_css(S, 6), k_css(S, 6, 6),
    f'{S} .ph-plane{{transform-box:view-box;transform-origin:0 0;transition:transform 2.4s ease-in-out}}',
    ''.join((f'{S} .ph-plane' if k == 1 else f'{S}.r{k} .ph-plane') + f'{{transform:translate({x}px,{y}px) rotate({a}deg)}}' for k, (x, y, a) in POS.items()),
])

ENTRY = """{ id: 'phases', cls: 'an-phases', ms: 9000, words: ['taxiing', 'cruising-altitude', 'high-lift', 'landing-gear'], title: t('From gate to gate'), steps: [
      [t('Taxi out'), t('After pushback from the gate the engines start, and the aircraft taxis along the taxiways to the runway, following the ground controllers. The flaps are set for take-off on the way.')],
      [t('Take-off'), t('Cleared for take-off, the pilots set take-off thrust and the aircraft speeds down the runway. At about 250 to 300 km/h the pilot raises the nose and it lifts off. The landing gear comes up seconds later.')],
      [t('Climb'), t('The aircraft climbs at high thrust, tucking the flaps away as it speeds up. Reaching the cruising altitude, 10 to 12 km up, takes about 20 minutes.')],
      [t('Cruise'), t('In cruise the aircraft flies level at about 900 km/h through thin, cold air, where it burns the least fuel for the distance. Most of a long flight is spent here.')],
      [t('Descent and approach'), t('About 150 to 200 km from the airport the thrust comes back and the long descent begins. Near the airport, controllers line the aircraft up with the runway, and the flaps and the landing gear come down for the final approach.')],
      [t('Landing and taxi in'), t('The aircraft touches down at about 250 km/h. Spoilers, reverse thrust and brakes slow it down, then it taxis to the gate, where a jet bridge or stairs are waiting.')]] },"""

LABELS = ("ph_taxi: t('Taxi'), ph_to: t('Take-off'), ph_climb: t('Climb'), ph_cruise: t('Cruise'), ph_desc: t('Descent'), ph_land: t('Landing'), "
          "ph_f1: t('Gate to runway: a few minutes'), ph_f2: t('Lift-off at about 280 km/h'), ph_f3: t('About 20 minutes to the top'), "
          "ph_f4: t('10 to 12 km up, about 900 km/h'), ph_f5: t('The descent starts about 200 km out'), ph_f6: t('Touchdown at about 250 km/h')")

TERMS = [
    ('cruising-altitude', 'Size and speed', 'Cruising altitude', 'The height an airliner flies at for most of a trip, usually 10 to 12 km. The air there is thin, so there is less drag and the engines burn less fuel for the distance; it is also above most of the weather.', None, ['cruising altitude', 'cruise altitude']),
]

DEEP = r"""{
      eqs: [
        ['T = 288.15 − 0.0065 h', t('Temperature in the standard atmosphere'), t('T equals 288.15 minus 0.0065 times h'),
          t('From 15 °C at sea level the air cools by 6.5 °C for every kilometre up, to −56.5 °C at 11 km. Above that, in the lower stratosphere, it stays the same.')],
        ['p = 101 325 (T ÷ 288.15)^{5.2559}', t('Pressure in the standard atmosphere'), t('p equals 101 325 times T over 288.15 to the power 5.2559'),
          t('Pressure falls with height, faster than the temperature: at 11 km it is less than a quarter of the sea-level value.')],
        ['ρ = p ÷ (R T)', t('Air density'), t('rho equals p divided by R times T'),
          t('The gas law gives the density from the pressure and the temperature. This is the density the lift and flaps calculators use.')],
        ['R = (V ÷ (g c)) × (L/D) × ln(W_0 ÷ W_1)', t('The Breguet range equation'), t('Range equals V over g c, times L over D, times the natural log of W 0 over W 1'),
          t('How far a jet can fly: fast, efficient engines (a low c), a clean aircraft (a high L/D) and a large share of fuel in the take-off weight all add range.')]],
      sym: [['h', t('Height above sea level'), 'm'], ['T', t('Air temperature'), 'K'], ['p', t('Air pressure'), 'Pa'], ['R', t('Gas constant of air, 287.05'), 'J/(kg K)'], ['R', t('Range, in the Breguet equation'), 'm'],
        ['V', t('Cruise speed'), 'm/s'], ['c', t('Thrust-specific fuel consumption: fuel burned each second for each newton of thrust'), 'kg/(N s)'],
        ['L/D', t('Lift-to-drag ratio'), '–'], ['W_0', t('Weight at take-off'), 'N'], ['W_1', t('Weight at landing, after the fuel is burned'), 'N']],
      exH: t('Worked example: how far a wide-body airliner can fly'),
      ex: [t('At 11 km the standard atmosphere gives T = 288.15 − 0.0065 × 11 000 = 216.65 K (−56.5 °C), p ≈ 22 600 Pa and ρ ≈ 0.364 kg/m³: the air the lift lesson’s airliner cruises in.'),
        t('A long-haul wide-body cruises at about V = 250 m/s (900 km/h) with L/D ≈ 18. Its modern engines burn about c = 1.56 × 10⁻⁵ kg of fuel per newton of thrust each second (0.55 lb/(lbf h)).'),
        t('Fuel makes up 35% of its take-off weight, so W_0 ÷ W_1 = 1 ÷ 0.65 and ln(1 ÷ 0.65) ≈ 0.431.'),
        t('Range: R = (250 ÷ (9.81 × 1.56 × 10⁻⁵)) × 18 × 0.431 ≈ 12 700 km.'),
        t('That is an estimate. Real flights burn more in the climb, fly part of the way lower and slower, and land with fuel to spare for reserves, so the airline’s figure is lower.')],
      calc: { note: t('Change the aircraft and its engines and see how far it can fly. The values start at the worked example.'),
        inputs: [{ k: 'ld', label: t('Lift-to-drag ratio'), min: 10, max: 22, step: 0.5, val: 18, unit: 'ld' }, { k: 'v', label: t('Cruise speed'), min: 500, max: 1000, step: 10, val: 900, unit: 'kmh' },
          { k: 'c', label: t('Fuel consumption of the engines'), min: 12, max: 28, step: 0.1, val: 15.6, unit: 'tsfc' }, { k: 'f', label: t('Fuel share of the take-off weight'), min: 0, max: 45, step: 1, val: 35, unit: 'pct' }],
        run: (x, U) => { const R = U.P.range(x.v / 3.6, x.c * 1e-6, x.ld, 1, 1 - x.f / 100), h = R / (x.v / 3.6) / 3600;
          return { rows: [[t('Range'), U.nf(Math.round(R / 1e5) * 100) + ' km'], [t('Time in the air'), x.f > 0 ? tf(t('about {h} hours'), { h: U.nf(h, 1) }) : '–']], warn: x.c > 22,
            say: x.f <= 0 ? t('No fuel, no range.')
              : x.c > 22 ? t('Engines this thirsty are like the first jet engines of the 1950s: modern turbofans burn about 15 g/(kN·s).')
              : R < 3000e3 ? t('A short- or medium-haul range, enough for flights within a continent.')
              : R < 9000e3 ? t('A long-haul range, enough to cross an ocean.')
              : t('An ultra-long range: halfway round the world is about 20 000 km.') }; } },
      src: [[t('NASA Glenn Research Center: Earth Atmosphere Model'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/earth-atmosphere-equation-metric/', t('the standard atmosphere, after ICAO Doc 7488, the Manual of the ICAO Standard Atmosphere')],
        [t('MIT Unified Engineering: Aircraft Range, the Breguet Range Equation'), 'https://web.mit.edu/16.unified/www/FALL/thermodynamics/notes/node98.html'],
        [t('NASA Glenn Research Center: Lift to Drag Ratio'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/lift-to-drag-ratio/'],
        [t('J. D. Anderson: Introduction to Flight (McGraw-Hill)'), '', t('the chapter on airplane performance, for the range equation')]] }"""


QUIZ = r"""[
  [t('Why do airliners cruise at 10–12 km?'), t('The thin air means less drag, so less fuel for each kilometre.'),
   [t('To fly above the birds.'), t('Because the engines need cold air to start.'), t('To be closer to the satellites.')],
   t('The wings and engines are designed for this thin air, where the aircraft burns the least fuel for the distance.'), 4],
  [t('How cold is the air at 11 km in the standard atmosphere?'), t('About −56 °C.'),
   [t('About 0 °C.'), t('About −20 °C.'), t('About −100 °C.')],
   t('It cools by 6.5 °C for each kilometre: 15 − 6.5 × 11 ≈ −56.'), 4],
  [t('Why does the landing gear come up soon after lift-off?'), t('To cut drag, so the aircraft climbs better.'),
   [t('To make the aircraft lighter.'), t('So the tyres can cool down.'), t('Only because the rules say so.')],
   t('The wheels and legs make a lot of drag; tucked away, they leave more thrust for climbing.'), 2],
  [t('In the Breguet range equation, what does a higher lift-to-drag ratio give?'), t('More range from the same fuel.'),
   [t('A higher top speed.'), t('A shorter take-off.'), t('Room for more passengers.')],
   t('Range grows in step with L/D: a wing with less drag for its lift flies further on each tonne of fuel.'), 4],
  [t('Why does an airliner start its descent so far from the airport?'), t('To come down gently with the engines near idle, which saves fuel.'),
   [t('To see the airport better.'), t('Because the fuel is heavy.'), t('Only because of air traffic rules.')],
   t('A long, shallow descent trades height for distance with almost no thrust.'), 5]]"""

if __name__ == '__main__':
    install('phases', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
