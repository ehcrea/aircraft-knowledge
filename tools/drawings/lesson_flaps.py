"""How it works: flaps, slats and spoilers (an-flaps). One wing section with a slat, a flap and a spoiler: clean for
cruise, a little out for take-off, fully out for landing, and the spoilers up after touchdown. Lift and drag arrows
grow and shrink with each setting.

    python3 tools/drawings/lesson_flaps.py
"""
from lessonkit import N, WING, SURF, AIR, BLUE, ORANGE, GROUND, sky, labels, keep, step_css, force, naca, airfoil_path, wrap_svg, install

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
    o = [sky(),
         f'<rect class="k4" x="0" y="414" width="1000" height="26" fill="{GROUND}"></rect>',
         ''.join(f'<path class="flow" d="{d}" stroke="{AIR}" stroke-width="2.2" fill="none"></path>' for d in [top(60), top(100), top(140), bot(300), bot(340), bot(380)]),
         f'<g class="fl-flap"><path d="{airfoil_path(af, FL, 1)}" fill="{SURF}" stroke="{N}" stroke-width="2"></path></g>',
         f'<path d="{main_path(af)}" fill="{WING}" stroke="{N}" stroke-width="2.2"></path>',
         f'<g class="fl-spoil"><path d="{spoiler}" fill="{SURF}" stroke="{N}" stroke-width="1.8"></path></g>',
         f'<g class="fl-slat"><path d="{airfoil_path(af, 0, SL)}" fill="{SURF}" stroke="{N}" stroke-width="2"></path></g>',
         f'<g class="fl-lift">{force(440, 186, 440, 76, BLUE)}</g>',
         f'<g class="fl-drag">{force(NOSE + C + 22, 222, NOSE + C + 142, 222, ORANGE)}</g>',
         keep('fl', 456, 172, 'start', 1, 'lift'), keep('fl', NOSE + C + 30, 206, 'start', 1, 'drag')]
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
    step_css(S, 4),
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

if __name__ == '__main__':
    install('flaps', SVG, CSS, ENTRY, LABELS, 4)
