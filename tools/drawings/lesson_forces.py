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

if __name__ == '__main__':
    install('forces', svg(), CSS, ENTRY, LABELS, 6, TERMS)
