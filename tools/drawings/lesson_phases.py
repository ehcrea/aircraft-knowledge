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

if __name__ == '__main__':
    install('phases', svg(), CSS, ENTRY, LABELS, 6, TERMS)
