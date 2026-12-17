"""How it works: pitch, roll and yaw (an-axes). Three panels, each looking straight along one axis: the side view
pitches (elevator), the front view rolls (ailerons), the top view yaws (rudder). Then a turn: bank, a little nose up,
and the heading swinging round.

    python3 tools/drawings/lesson_axes.py
"""
import math

from lessonkit import N, SKIN, WING, NAC, FIN, BLUE, RUST, ORANGE, sky, labels, keep, step_css, force, wrap_svg, install

P1, P2, P3 = (170, 230), (500, 230), (833, 235)      # the axis of each panel, through the centre of gravity


def turn_arrow(cx, cy, r, a0, a1, color=RUST):
    """A curved double arrow round (cx, cy) from angle a0 to a1 (degrees, clockwise from the right)."""
    p = lambda a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    x0, y0 = p(a0)
    x1, y1 = p(a1)

    def head(a, sgn):
        x, y = p(a)
        tx, ty = -math.sin(math.radians(a)) * sgn, math.cos(math.radians(a)) * sgn
        bx, by = x - 11 * tx, y - 11 * ty
        nx, ny = -ty, tx
        return f'<path d="M{bx + 6 * nx:.1f},{by + 6 * ny:.1f} L{x:.1f},{y:.1f} L{bx - 6 * nx:.1f},{by - 6 * ny:.1f}" stroke="{color}" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"></path>'
    big = 1 if (a1 - a0) % 360 > 180 else 0
    return (f'<path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 {big} 1 {x1:.1f},{y1:.1f}" stroke="{color}" stroke-width="2.6" fill="none" stroke-linecap="round"></path>'
            + head(a1, 1) + head(a0, -1))


def axis_dot(cx, cy):
    return (f'<circle cx="{cx}" cy="{cy}" r="8" fill="#FFFFFF" stroke="{RUST}" stroke-width="2.6"></circle>'
            f'<circle cx="{cx}" cy="{cy}" r="2.6" fill="{RUST}"></circle>')


def side():
    """Side view, nose right; the elevator hinges at (60, 230)."""
    return ''.join([
        f'<path d="M66,224 L50,184 L68,184 L100,219 Z" fill="{FIN}" stroke="{N}" stroke-width="1.8"></path>',
        f'<path d="M62,226 C72,221 84,218 102,218 L252,218 C270,218 282,224 284,230 C282,236 270,242 252,242 L108,242 C86,242 72,236 62,230 Z" fill="{SKIN}" stroke="{N}" stroke-width="2"></path>',
        ''.join(f'<circle cx="{x}" cy="226" r="2.4" fill="{FIN}"></circle>' for x in range(118, 246, 11)),
        f'<path d="M256,224 L268,225 L273,230 L259,230 Z" fill="{FIN}"></path>',
        f'<path d="M60,228 L98,228 L101,232 L60,232 Z" fill="{FIN}" stroke="{N}" stroke-width="1.4"></path>',
        f'<g class="ax-elev"><path d="M60,228 L60,232 L36,231 Z" fill="{ORANGE}" stroke="{N}" stroke-width="1.4" stroke-linejoin="round"></path></g>',
        f'<path d="M140,240 C150,234 186,235 200,240 C186,244 150,245 140,240 Z" fill="{WING}" stroke="{N}" stroke-width="1.6"></path>',
        f'<rect x="150" y="244" width="44" height="16" rx="8" fill="{NAC}" stroke="{N}" stroke-width="1.6"></rect>'])


def front():
    """Front view, centred on (500, 230); the ailerons are near the tips."""
    cx, cy = P2
    w = lambda s: f'M{cx + s * 18},{cy + 6} L{cx + s * 128},{cy - 2} L{cx + s * 128},{cy + 4} L{cx + s * 18},{cy + 14} Z'
    ail = lambda s, cls: (f'<g class="{cls}"><rect x="{cx + s * 104 - (22 if s > 0 else 0)}" y="{cy - 2}" width="22" height="6" rx="1.5" fill="{ORANGE}" stroke="{N}" stroke-width="1.2"></rect></g>')
    return ''.join([
        f'<path d="M{cx - 3},{cy - 20} L{cx - 2},{cy - 74} L{cx + 2},{cy - 74} L{cx + 3},{cy - 20} Z" fill="{FIN}" stroke="{N}" stroke-width="1.6"></path>',
        f'<path d="M{cx - 46},{cy - 14} L{cx + 46},{cy - 14} L{cx + 46},{cy - 10} L{cx - 46},{cy - 10} Z" fill="{FIN}" stroke="{N}" stroke-width="1.4"></path>',
        f'<path d="{w(-1)}" fill="{WING}" stroke="{N}" stroke-width="1.8"></path><path d="{w(1)}" fill="{WING}" stroke="{N}" stroke-width="1.8"></path>',
        ail(-1, 'ax-ail ax-ailL'), ail(1, 'ax-ail ax-ailR'),
        ''.join(f'<circle cx="{cx + s * 50}" cy="{cy + 24}" r="11" fill="{NAC}" stroke="{N}" stroke-width="1.8"></circle><circle cx="{cx + s * 50}" cy="{cy + 24}" r="5" fill="{FIN}"></circle>' for s in (-1, 1)),
        f'<circle cx="{cx}" cy="{cy}" r="21" fill="{SKIN}" stroke="{N}" stroke-width="2"></circle>',
        f'<path d="M{cx - 11},{cy - 8} Q{cx},{cy - 14} {cx + 11},{cy - 8}" stroke="{FIN}" stroke-width="4" fill="none" stroke-linecap="round"></path>'])


def top():
    """Top view, nose up, centred on (833, 235); the rudder hinges at (833, 322)."""
    cx = P3[0]
    wing = lambda s: f'M{cx + s * 12},{212} L{cx + s * 100},{258} L{cx + s * 100},{266} L{cx + s * 12},{248} Z'
    stab = lambda s: f'M{cx + s * 10},{306} L{cx + s * 42},{322} L{cx + s * 42},{327} L{cx + s * 10},{322} Z'
    return ''.join([
        f'<path d="{wing(-1)}" fill="{WING}" stroke="{N}" stroke-width="1.8"></path><path d="{wing(1)}" fill="{WING}" stroke="{N}" stroke-width="1.8"></path>',
        f'<path d="{stab(-1)}" fill="{WING}" stroke="{N}" stroke-width="1.6"></path><path d="{stab(1)}" fill="{WING}" stroke="{N}" stroke-width="1.6"></path>',
        f'<rect x="{cx - 45}" y="226" width="12" height="26" rx="5" fill="{NAC}" stroke="{N}" stroke-width="1.4"></rect><rect x="{cx + 33}" y="226" width="12" height="26" rx="5" fill="{NAC}" stroke="{N}" stroke-width="1.4"></rect>',
        f'<path d="M{cx},128 C{cx + 9},128 {cx + 12},140 {cx + 12},152 L{cx + 12},300 C{cx + 12},312 {cx + 6},320 {cx},324 C{cx - 6},320 {cx - 12},312 {cx - 12},300 L{cx - 12},152 C{cx - 12},140 {cx - 9},128 {cx},128 Z" fill="{SKIN}" stroke="{N}" stroke-width="2"></path>',
        f'<path d="M{cx - 2},286 L{cx + 2},286 L{cx + 2},318 L{cx - 2},318 Z" fill="{FIN}"></path>',
        f'<g class="ax-rud"><path d="M{cx - 2.5},318 L{cx + 2.5},318 L{cx},342 Z" fill="{ORANGE}" stroke="{N}" stroke-width="1.2" stroke-linejoin="round"></path></g>'])


def svg():
    title = lambda x, k: f'<text x="{x}" y="46" text-anchor="middle">{{{{an.l.ax_{k}}}}}</text>'
    o = [sky(),
         ''.join(f'<path d="M{x},20 V420" stroke="#FFFFFF" stroke-width="2" opacity=".7"></path>' for x in (333, 667)),
         '<g class="ax-p1"><g class="ax-pitch">', side(), f'<g class="k1">{axis_dot(*P1)}{turn_arrow(*P1, 56, 200, 340)}</g>', '</g>',
         keep('ax', 170, 402, 'middle', 1, 'lat'), title(170, 'pitch'), '</g>',
         '<g class="ax-p2"><g class="ax-roll">', front(), f'<g class="k5">{force(500, 214, 500, 112, BLUE)}</g>',
         f'<g class="k1">{axis_dot(*P2)}{turn_arrow(*P2, 64, 40, 140)}</g>', '</g>',
         keep('ax', 500, 402, 'middle', 1, 'lon'), title(500, 'roll'), '</g>',
         '<g class="ax-p3"><g class="ax-yaw">', top(), f'<g class="k1">{axis_dot(*P3)}{turn_arrow(*P3, 58, -150, -30)}</g>', '</g>',
         keep('ax', 833, 402, 'middle', 1, 'ver'), title(833, 'yaw'), '</g>']
    L = [(170, 96, 'middle', 2, .6, 'nose'), (40, 290, 'start', 2, 1.2, 'elev'),
         (500, 96, 'middle', 3, .6, 'wings'), (500, 330, 'middle', 3, 1.2, 'ail'),
         (833, 96, 'middle', 4, .6, 'swing'), (850, 372, 'start', 4, 1.2, 'rud'),
         (170, 96, 'middle', 5, 1.4, 'up'), (500, 96, 'middle', 5, .6, 'bank'), (833, 96, 'middle', 5, 2.2, 'head')]
    o.append(labels('ax', L))
    return wrap_svg(''.join(o))


S = '.an.an-axes'
x1, y1 = P1
x2, y2 = P2
x3, y3 = P3
CSS = ''.join([
    step_css(S, 5),
    f'{S} .ax-pitch,{S} .ax-roll,{S} .ax-yaw,{S} .ax-elev,{S} .ax-rud,{S} .ax-ail{{transform-box:view-box}}',
    f'{S} .ax-pitch{{transform-origin:{x1}px {y1}px}}{S} .ax-roll{{transform-origin:{x2}px {y2}px}}{S} .ax-yaw{{transform-origin:{x3}px {y3}px}}',
    f'{S} .ax-elev{{transform-origin:60px 230px}}{S} .ax-rud{{transform-origin:{x3}px 318px}}',
    f'{S} .ax-p1,{S} .ax-p2,{S} .ax-p3{{transition:opacity .6s}}',
    f'{S}.c2 .ax-p2,{S}.c2 .ax-p3,{S}.c3 .ax-p1,{S}.c3 .ax-p3,{S}.c4 .ax-p1,{S}.c4 .ax-p2{{opacity:.35}}',
    # pitch: nose up with the elevator up, then nose down
    f'{S}.c2 .ax-pitch{{animation:ax-pt 4s ease-in-out infinite}}{S}.c2 .ax-elev{{animation:ax-el 4s ease-in-out infinite}}',
    '@keyframes ax-pt{0%,100%{transform:none}25%{transform:rotate(-14deg)}50%{transform:none}75%{transform:rotate(10deg)}}',
    '@keyframes ax-el{0%,100%{transform:none}10%,22%{transform:rotate(24deg)}36%,60%{transform:none}64%,76%{transform:rotate(-20deg)}88%{transform:none}}',
    # roll: right wing (on the viewer's left) down; its aileron goes up, the other one down
    f'{S}.c3 .ax-roll{{animation:ax-ro 4s ease-in-out infinite}}{S}.c3 .ax-ailL{{animation:ax-al 4s ease-in-out infinite}}{S}.c3 .ax-ailR{{animation:ax-ar 4s ease-in-out infinite}}',
    '@keyframes ax-ro{0%,100%{transform:none}25%{transform:rotate(-24deg)}50%{transform:none}75%{transform:rotate(24deg)}}',
    '@keyframes ax-al{0%,100%{transform:none}10%,22%{transform:translateY(-7px)}36%,60%{transform:none}64%,76%{transform:translateY(7px)}88%{transform:none}}',
    '@keyframes ax-ar{0%,100%{transform:none}10%,22%{transform:translateY(7px)}36%,60%{transform:none}64%,76%{transform:translateY(-7px)}88%{transform:none}}',
    # yaw: nose right with the rudder to the right, then left
    f'{S}.c4 .ax-yaw{{animation:ax-ya 4s ease-in-out infinite}}{S}.c4 .ax-rud{{animation:ax-ru 4s ease-in-out infinite}}',
    '@keyframes ax-ya{0%,100%{transform:none}25%{transform:rotate(16deg)}50%{transform:none}75%{transform:rotate(-16deg)}}',
    '@keyframes ax-ru{0%,100%{transform:none}10%,22%{transform:rotate(-28deg)}36%,60%{transform:none}64%,76%{transform:rotate(28deg)}88%{transform:none}}',
    # the turn: bank right and hold, a little nose up, the heading swinging round
    f'{S}.r5 .ax-roll{{transform:rotate(-25deg)}}{S}.c5 .ax-roll{{animation:ax-bk 1.6s ease-in-out both}}@keyframes ax-bk{{from{{transform:none}}to{{transform:rotate(-25deg)}}}}',
    f'{S}.r5 .ax-ailL{{transform:translateY(-3px)}}{S}.r5 .ax-ailR{{transform:translateY(3px)}}',
    f'{S}.r5 .ax-pitch{{transform:rotate(-4deg)}}{S}.r5 .ax-elev{{transform:rotate(10deg)}}{S}.c5 .ax-pitch{{animation:ax-nu 1.4s .8s ease-in-out both}}@keyframes ax-nu{{from{{transform:none}}to{{transform:rotate(-4deg)}}}}',
    f'{S}.c5 .ax-yaw{{animation:ax-hd 14s 1.6s linear infinite}}@keyframes ax-hd{{to{{transform:rotate(360deg)}}}}',
    f'{S}.r5 .ax-p1 .k1,{S}.r5 .ax-p2 .k1,{S}.r5 .ax-p3 .k1{{opacity:.25}}',
])

ENTRY = """{ id: 'axes', cls: 'an-axes', ms: 9000, words: ['roll-pitch-yaw', 'control-surfaces', 'centre-of-gravity', 'bank'], title: t('Pitch, roll and yaw'), steps: [
      [t('The three axes'), t('An aircraft can turn about three axes, all running through its centre of gravity. Each panel here looks straight along one of them: pitch from the side, roll from the front and yaw from above.')],
      [t('Pitch'), t('The elevators on the tail move up or down. When the pilot pulls back, they rise: the tail is pushed down and the nose comes up. Push forward and the nose drops.')],
      [t('Roll'), t('The ailerons near the wingtips move opposite ways: up on one wing, down on the other. The wing with the lowered aileron makes more lift and rises, so the aircraft rolls.')],
      [t('Yaw'), t('The rudder on the fin swings the nose left or right, like the rudder of a boat. Pilots work it with pedals, mostly on the runway, in a crosswind and if an engine fails.')],
      [t('Making a turn'), t('To turn, the pilot rolls into a bank. The lift of the wings now leans into the turn and pulls the aircraft round, while a little nose up keeps it from losing height. Airliners rarely bank more than about 25 degrees.')]] },"""

LABELS = ("ax_pitch: t('Pitch'), ax_roll: t('Roll'), ax_yaw: t('Yaw'), "
          "ax_lat: t('Lateral axis'), ax_lon: t('Longitudinal axis'), ax_ver: t('Vertical axis'), "
          "ax_nose: t('Nose up, nose down'), ax_elev: t('Elevator'), ax_wings: t('One wing up, one down'), ax_ail: t('Ailerons'), "
          "ax_swing: t('Nose left, nose right'), ax_rud: t('Rudder'), "
          "ax_up: t('A little nose up'), ax_bank: t('Bank: the lift leans over'), ax_head: t('The heading swings round')")

TERMS = [
    ('bank', 'Wings and controls', 'Bank', 'Tilting the wings to one side to turn. In a bank the lift of the wings leans into the turn and pulls the aircraft round. Airliners usually bank about 25 degrees, gently enough that a cup of coffee stays put.', None, ['bank', 'banks', 'banking', 'banked']),
]

DEEP = r"""{
      eqs: [
        ['n = 1 ÷ cos φ', t('Load factor in a level turn'), t('n equals one divided by cosine phi'),
          t('In a bank the lift leans over, so the wing must make more lift to hold the height. Everyone on board feels heavier by the same factor: n times their weight.')],
        ['R = V^2 ÷ (g tan φ)', t('Turn radius'), t('R equals V squared divided by g times tangent phi'),
          t('The sideways part of the lift pulls the aircraft round a circle. Twice the speed needs four times the room.')],
        ['ω = g tan φ ÷ V', t('Turn rate'), t('omega equals g times tangent phi divided by V'),
          t('How fast the heading changes. A full circle takes t = 2π ÷ ω. Pilots call 3° a second, two minutes for a full circle, a standard-rate turn.')],
        ['V_{S,turn} = V_S √n', t('Stall speed in a turn'), t('V S turn equals V S times the square root of n'),
          t('More load factor needs more lift, so the wing stalls at a higher speed: a steep turn close to the ground at low speed is dangerous.')]],
      sym: [['n', t('Load factor: lift divided by weight'), '–'], ['φ', t('Bank angle'), 'rad'], ['R', t('Turn radius'), 'm'], ['V', t('True airspeed'), 'm/s'],
        ['g', t('Acceleration due to gravity, 9.81'), 'm/s²'], ['ω', t('Turn rate'), 'rad/s'], ['V_S', t('Stall speed in level flight'), 'm/s']],
      words: t('Stability, in words: an aircraft is stable in pitch when its centre of gravity lies ahead of the neutral point, the point where the extra lift of a nose-up gust acts. Then a gust that lifts the nose makes a force behind the centre of gravity that pushes the nose back down. The distance between the two, the static margin, is why loading is checked before every flight: a centre of gravity too far aft makes the aircraft unstable.'),
      exH: t('Worked example: an airliner turning at 25° of bank'),
      ex: [t('An airliner turns at 250 kt (128.6 m/s) with 25° of bank, a usual bank angle in airline flying.'),
        t('Load factor: n = 1 ÷ cos 25° ≈ 1.10. Everyone on board feels 10% heavier.'),
        t('Radius: R = 128.6² ÷ (9.81 × tan 25°) ≈ 3 600 m, so the circle is more than 7 km across.'),
        t('Turn rate: ω = 9.81 × tan 25° ÷ 128.6 ≈ 0.036 rad/s, about 2.0° a second. A full circle takes about 2 min 57 s.'),
        t('A standard-rate turn, 3° a second, would need 34° of bank at this speed, so airliners fly them only at lower speeds. The stall speed in this turn is √1.10 ≈ 1.05 times its level-flight value.')],
      calc: { note: t('Change the bank angle and the speed. The values start at the worked example.'),
        inputs: [{ k: 'b', label: t('Bank angle'), min: 0, max: 60, step: 1, val: 25, unit: 'deg' }, { k: 'v', label: t('Speed'), min: 100, max: 500, step: 5, val: 250, unit: 'kt' }],
        run: (x, U) => { const v = x.v * 1.852 / 3.6, T = U.P.turn(v, x.b * Math.PI / 180), level = x.b < 0.5;
          const feel = tf(t('You feel {n} times your weight.'), { n: U.nf(T.n, 2) }) + ' ';
          return { rows: [[t('Load factor'), U.nf(T.n, 2)], [t('Turn radius'), level ? '–' : U.km(T.r)],
            [t('Turn rate'), level ? '–' : U.nf(T.w * 180 / Math.PI, 1) + ' °/s'], [t('Time for a full circle'), level ? '–' : U.mins(T.t360)],
            [t('Stall speed rises by'), U.pct(Math.sqrt(T.n) - 1)]], warn: x.b > 30,
            say: level ? t('Wings level: no turn, and the load factor is 1.')
              : feel + (x.b > 30 ? t('Airliners rarely bank more than about 30° in normal flying. At 60° the load factor is 2.')
              : t('A gentle, comfortable turn, as flown every day.')) }; } },
      src: [[t('NASA Glenn Research Center: Aircraft Rotations'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/aircraft-rotations/'],
        [t('FAA: Pilot’s Handbook of Aeronautical Knowledge (FAA-H-8083-25)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/phak', t('chapter 5, load factor in turns')],
        [t('FAA: Airplane Flying Handbook (FAA-H-8083-3)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/airplane_handbook', t('the chapter on the basic flight manoeuvres: turns')],
        [t('J. D. Anderson: Introduction to Flight (McGraw-Hill)'), '', t('the chapters on airplane performance and on stability')]] }"""


QUIZ = r"""[
  [t('Which control moves the nose up and down?'), t('The elevator, on the tail.'),
   [t('The ailerons.'), t('The rudder.'), t('The flaps.')],
   t('Moving the elevator changes the tail’s lift, so the aircraft pitches about its centre of gravity.'), 2],
  [t('How does an aircraft start a turn?'), t('It rolls with the ailerons, so the tilted lift pulls it round.'),
   [t('It steers with the rudder, like a boat.'), t('The engines push it round.'), t('It yaws with the elevator.')],
   t('Part of the tilted lift points into the turn; the rudder only keeps the turn tidy.'), 5],
  [t('In a level turn at 60° of bank, how heavy do the passengers feel?'), t('Twice their normal weight.'),
   [t('The same as usual.'), t('Lighter than usual.'), t('Six times their weight.')],
   t('The load factor is 1 ÷ cos 60° = 2.'), 5],
  [t('Why does the stall speed rise in a turn?'), t('The wing has to make more lift than the weight.'),
   [t('The air is thinner in a turn.'), t('The engines lose power.'), t('It doesn’t rise.')],
   t('More lift at the same angle needs more speed: the stall speed grows with the square root of the load factor.'), 5],
  [t('What does the rudder do?'), t('It swings the nose left or right (yaw).'),
   [t('It steers the aircraft in the air on its own.'), t('It rolls the aircraft.'), t('It slows the aircraft down.')],
   t('The rudder is the hinged back part of the fin; it turns the aircraft about its vertical axis.'), 4]]"""

if __name__ == '__main__':
    install('axes', svg(), CSS, ENTRY, LABELS, 5, TERMS, DEEP, quiz=QUIZ)
