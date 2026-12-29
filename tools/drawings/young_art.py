"""The pictures of "Young explorers": one moving scene for each stop, 800 x 480 with no words in it, and the small still
drawings of its experiment, 240 x 150: one for each step and a last one for what you see. All our own simple drawings.
"""
import math

import lesson_axes as ax
import lesson_balloon as bl
import lesson_heli as he
import lesson_seaplane as sea
from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lessonkit import N, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, cloud

S = '.yg-sc'
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'
SKIN, SLEEVE, METAL, WATER, PAPER, WOOD = '#E8B993', '#4F7C98', '#C3CFD6', '#6FB1D0', '#FFFDF8', '#B08350'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)


def lin(i, *st):
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'


def defs(base=ax.defs):
    return base() + '<defs>' + lin('ygsky', (0, '#8EC3E0'), (1, '#E4F1F6')) + lin('ygpod', (0, '#F7FAFB'), (.5, '#D5DEE3'), (1, '#93A4AF')) + '</defs>'


def sky(land=True):
    o = ['<rect x="0" y="0" width="800" height="480" fill="url(#ygsky)"></rect>']
    if land:
        o += [P('M0,420 C160,384 300,414 460,398 S700,384 800,404 V480 H0 Z', '#A8C48F', w=0), P('M0,446 C200,424 420,454 800,434 V480 H0 Z', '#8DB073', w=0)]
    return ''.join(o)


def clouds(cls, L):
    return f'<g class="{cls}">' + ''.join(cloud(x + d, y, k) for d in (0, 800) for x, y, k in L) + '</g>'


def dots(cls, d, c=BLUE, w=11, gap=34):
    return f'<path class="{cls}" d="{d}" stroke="{c}" stroke-width="{w}" stroke-dasharray="0 {gap}" stroke-linecap="round" fill="none"></path>'


def arrow(x, y, deg, k=1.0, c=GREEN):
    return f'<g transform="translate({x},{y}) rotate({deg}) scale({k})">{P("M-40,-11 H8 V-28 L44,0 L8,28 V11 H-40 Z", c, w=3, extra=ROUND)}</g>'


# ---------------------------------------------------------------- the scenes
def wing():
    """The aircraft flies; the air that meets it level leaves it going down, and the aircraft is held up."""
    o = [sky(), clouds('yg-far', ((60, 90, 1.5), (420, 60, 1.2), (640, 130, 1.0)))]
    o += [dots('yg-air', d) for d in ('M830,140 C620,140 520,130 400,146 C260,166 150,220 -30,262', 'M830,196 C700,190 640,176 560,172', 'M830,318 C640,320 520,318 420,330 C270,350 150,384 -30,416')]
    o += [f'<g transform="translate(400,250)"><g class="yg-hover"><g transform="scale(1.16)">{ax.side()}</g></g></g>', '<g class="yg-lift">' + arrow(400, 96, -90, 1.1) + '</g>', arrow(118, 330, 104, .8, BLUE)]
    return ''.join(o)


def push():
    """One engine under a wing: air goes in at the front and out at the back, faster."""
    o = [sky(False), clouds('yg-fast', ((90, 70, 1.4), (380, 420, 1.6), (600, 100, 1.2)))]
    o.append(P('M96,104 Q330,40 560,36 Q676,36 690,70 Q692,104 600,108 Q380,114 96,104 Z', 'url(#ygpod)', w=3, extra=ROUND) + P('M330,106 L372,166 H500 L540,104 Z', 'url(#ygpod)', w=3))
    o.append(P('M560,152 Q600,250 560,348 L300,342 Q250,330 214,300 V200 Q250,170 300,158 Z', 'url(#ygpod)', w=3.4) + P('M548,176 Q576,250 548,324 L310,318 Q262,308 230,286 V214 Q262,192 310,182 Z', '#38505F', w=2.6))
    o.append(P('M548,250 Q520,226 470,226 H330 Q260,236 206,250 Q260,264 330,274 H470 Q520,274 548,250 Z', 'url(#ygpod)', w=2.4))
    o.append(f'<g class="yg-fan">{P("M512,232 L506,184 Q520,180 530,184 L526,238 Z M512,268 L506,316 Q520,320 530,316 L526,262 Z", "#C3CFD6", w=2)}</g>')
    o.append(''.join(f'<g class="yg-fire" style="transform-origin:380px {y}px">{P(f"M392,{y} Q350,{y - 15} 292,{y} Q350,{y + 15} 392,{y} Z", "#F08A2C", w=0)}{P(f"M386,{y} Q356,{y - 7} 326,{y} Q356,{y + 7} 386,{y} Z", "#FFE9A8", w=0)}</g>' for y in (206, 294)))
    o += [dots('yg-in', d) for d in ('M840,150 C720,170 640,200 540,206', 'M840,250 H560', 'M840,350 C720,330 640,300 540,294')]
    o += [dots('yg-out', d, ORANGE, 12, 40) for d in ('M214,216 C140,210 60,196 -30,186', 'M200,250 H-30', 'M214,284 C140,290 60,304 -30,314')]
    return ''.join(o) + '<g class="yg-go">' + arrow(690, 432, 0, 1.15) + '</g>'


def steer():
    """The aircraft from behind. A flap goes up on one wing and down on the other, then the aircraft leans and slides that way."""
    return sky() + clouds('yg-slow', ((40, 110, 1.4), (330, 60, 1.1), (600, 140, 1.5))) + f'<g transform="translate(400,232)"><g class="yg-slide"><g class="yg-bank"><g transform="scale(2.3)">{ax.rear()}</g></g></g></g>'


def tree(x, y, k=1.0):
    return f'<g transform="translate({x},{y}) scale({k})">' + Q(-4, -22, 8, 24, '#7A5B38', 0, 1.6) + C(0, -46, 27, '#5F8F5A', 2) + C(-7, -53, 9, '#86B07C', 0) + '</g>'


def church(x, y):
    return (f'<g transform="translate({x},{y})">' + Q(0, -44, 84, 46, '#F1E6D2', 0, 2) + P('M-6,-44 L12,-74 H74 L90,-44 Z', '#B4603C', w=2, extra=ROUND) + Q(-30, -88, 34, 90, '#F7EFE0', 0, 2) + P('M-35,-88 L-13,-140 L9,-88 Z', '#5C7383', w=2, extra=ROUND)
            + C(-13, -70, 8, '#FFFFFF', 1.6) + P('M-13,-75 V-70 H-9', w=1.6) + P('M-21,2 V-18 Q-13,-28 -5,-18 V2 Z', '#7A5B38', w=1.6) + ''.join(P(f'M{a},-14 V-28 Q{a + 6},-36 {a + 12},-28 V-14 Z', '#7FA9BF', w=1.4) for a in (16, 38, 60)) + '</g>')


def rise():
    """The burner lights and the balloon goes up past a church and trees, then sinks back a little."""
    o = [sky(), clouds('yg-slow', ((70, 90, 1.3), (520, 70, 1.5), (660, 170, 1.0))), church(130, 418), tree(262, 420, .9), tree(632, 414, 1.15), tree(690, 424, .85), tree(590, 424, .7)]
    return ''.join(o) + f'<g transform="translate(420,288)"><g class="yg-rise"><g transform="translate(136,-10)">{arrow(0, 0, -90, .95)}</g>{bl.balloon(78)}</g></g>'


def spin():
    """A helicopter stands still in the air: its blades push the air down, and the grass below bends outwards."""
    o = [sky(), clouds('yg-slow', ((60, 80, 1.2), (560, 60, 1.4)))]
    o += [dots('yg-down', d) for d in ('M300,120 C292,220 270,330 210,380 C170,408 90,412 -20,414', 'M380,120 C376,240 366,330 330,404', 'M560,120 C562,240 570,330 604,404', 'M640,120 C648,220 670,330 726,384 C756,404 790,410 830,412')]
    grass = ''.join(f'<g class="yg-g{0 if x < 465 else 1}" style="transform-origin:{x}px {y}px">' + P(f'M{x - 7},{y} Q{x - 9},{y - 14} {x - 14},{y - 22} M{x},{y} V{y - 28} M{x + 7},{y} Q{x + 9},{y - 14} {x + 14},{y - 22}', st='#4E7D49', w=4, extra=ROUND) + '</g>' for x, y in ((60, 436), (130, 456), (205, 434), (280, 462), (350, 440), (560, 442), (630, 464), (705, 436), (770, 458)))
    return ''.join(o) + grass + f'<g transform="translate(470,128)"><g class="yg-hover"><g transform="scale(.76)">{he.side()}</g></g></g>'


def water():
    """A floatplane skims over a lake on its two floats, lifts off and comes down again."""
    hills = ''.join(P(f'M{d},332 Q{d + 90},250 {d + 200},292 Q{d + 330},220 {d + 470},300 Q{d + 600},262 {d + 700},306 Q{d + 760},322 {d + 800},332 Z', '#9DBE93', w=0) + tree(d + 560, 332, .6) + tree(d + 610, 334, .75) + tree(d + 180, 334, .7) for d in (0, 800))
    o = [sky(False), clouds('yg-far', ((90, 80, 1.4), (420, 120, 1.1), (640, 60, 1.3))), f'<g class="yg-shore">{hills}</g>', Q(0, 330, 800, 150, '#6FA5C2', 0, 0), P('M0,330 H800', st='#D6ECF5', w=3)]
    o += [f'<path class="yg-wave" d="M830,{y} H-60" stroke="#B9DCEA" stroke-width="5" stroke-linecap="round" stroke-dasharray="{a} {200 - a}" stroke-dashoffset="{b}" fill="none"></path>' for y, a, b in ((366, 46, 20), (402, 70, 120), (440, 90, 60))]
    foam = ''.join(f'<ellipse class="yg-foam" style="animation-delay:{-.13 * i:.2f}s" cx="{318 - 34 * i}" cy="{344 - (i % 2) * 7}" rx="{24 + 3 * i}" ry="{9 + i}" fill="#FFFFFF" fill-opacity="{.95 - .12 * i:.2f}"></ellipse>' for i in range(5))
    return ''.join(o) + f'<g class="yg-off"><g transform="translate(396,346) scale(.64) translate(-560,-298)">{sea.floatplane()}</g></g><g class="yg-spl">{foam}<path d="M196,350 H596" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" stroke-dasharray="60 16"></path></g>'


SCENES = {'wing': wing, 'push': push, 'steer': steer, 'float': rise, 'spin': spin, 'water': water}
DEFS = {'float': bl.defs, 'spin': lambda: ax.defs() + he.defs()}

bank = smooth((0, 0), (.08, 0), (.24, 1), (.38, 1), (.62, -1), (.8, -1), (.96, 0), (1, 0))
ail = smooth((0, 0), (.03, 0), (.09, 1), (.19, 1), (.25, 0), (.34, 0), (.41, -1), (.55, -1), (.63, 0), (.75, 0), (.82, 1), (.9, 1), (.96, 0), (1, 0))
slide = smooth((0, 0), (.12, 0), (.46, 120), (.88, -120), (1, 0))
up = smooth((0, 0), (.08, 0), (.52, 1), (.62, 1), (.95, 0), (1, 0))
burn = smooth((0, .15), (.03, 1), (.4, 1), (.45, .15), (.88, .15), (.93, 1), (1, .15))
off = smooth((0, 0), (.3, 0), (.52, 1), (.7, 1), (.9, 0), (1, 0))
CSS = ''.join([
    loop('yg-rise', lambda t: f'transform:translateY({-150 * up(t):.0f}px)', .4, 14, 50), loop('yg-burn', lambda t: f'transform:scaleY({burn(t):.2f})', .2, 14, 60, sel='bl-fl'),
    loop('yg-off', lambda t: f'transform:translateY({-118 * off(t):.0f}px) rotate({-6 * off(t):.1f}deg)', .1, 12, 50, extra='transform-origin:396px 346px;'), loop('yg-spl', lambda t: f'opacity:{max(0, 1 - 5 * off(t)):.2f}', .1, 12, 50),
    f'{S} .yg-down{{animation:yg-air .7s linear infinite}}{S} .yg-g0{{transform:rotate(-24deg);animation:yg-g0 .9s ease-in-out infinite alternate}}{S} .yg-g1{{transform:rotate(24deg);animation:yg-g1 .9s ease-in-out infinite alternate}}@keyframes yg-g0{{from{{transform:rotate(-16deg)}}to{{transform:rotate(-32deg)}}}}@keyframes yg-g1{{from{{transform:rotate(16deg)}}to{{transform:rotate(32deg)}}}}',
    f'{S} .he-bs{{animation:yg-bs .8s ease-in-out infinite alternate}}@keyframes yg-bs{{from{{transform:scaleX(1)}}to{{transform:scaleX(-1)}}}}{S} .he-tail{{animation:yg-tail .6s linear infinite}}@keyframes yg-tail{{to{{transform:rotate(360deg)}}}}',
    f'{S} .yg-shore{{animation:yg-drift 16s linear infinite}}{S} .yg-wave{{animation:yg-wave 1.1s linear infinite}}@keyframes yg-wave{{to{{stroke-dashoffset:-200}}}}{S} .yg-foam{{animation:yg-foam .6s linear infinite alternate}}@keyframes yg-foam{{from{{transform:translateY(3px)}}to{{transform:translateY(-6px)}}}}{S} .se-prop{{transform-origin:922px 170px;animation:yg-fan .12s linear infinite alternate}}',
    f'{S}{{display:block;width:100%;height:auto}}{S} .yg-air,{S} .yg-in{{animation:yg-air 1s linear infinite}}@keyframes yg-air{{to{{stroke-dashoffset:-34}}}}',
    f'{S} .yg-out{{animation:yg-out .34s linear infinite}}@keyframes yg-out{{to{{stroke-dashoffset:-40}}}}',
    ''.join(f'{S} .yg-{c}{{animation:yg-drift {d}s linear infinite}}' for c, d in (('far', 26), ('fast', 14), ('slow', 60))) + '@keyframes yg-drift{to{transform:translateX(-800px)}}',
    f'{S} .yg-hover{{animation:yg-hover 3s ease-in-out infinite alternate}}@keyframes yg-hover{{from{{transform:translateY(6px)}}to{{transform:translateY(-6px)}}}}',
    f'{S} .yg-lift{{animation:yg-lift 1.5s ease-in-out infinite alternate}}@keyframes yg-lift{{from{{transform:translateY(6px)}}to{{transform:translateY(-8px)}}}}',
    f'{S} .yg-go{{animation:yg-go 1.2s ease-in-out infinite alternate}}@keyframes yg-go{{from{{transform:translateX(-10px)}}to{{transform:translateX(12px)}}}}',
    f'{S} .yg-fan{{transform-origin:518px 250px;animation:yg-fan .22s linear infinite alternate}}@keyframes yg-fan{{from{{transform:scaleY(1)}}to{{transform:scaleY(.35)}}}}',
    f'{S} .yg-fire{{animation:yg-fire .35s ease-in-out infinite alternate}}@keyframes yg-fire{{from{{transform:scale(.9,.85)}}to{{transform:scale(1.06,1.1)}}}}',
    loop('yg-bank', lambda t: f'transform:rotate({18 * bank(t):.1f}deg)', .3, 12, 60), loop('yg-slide', lambda t: f'transform:translateX({slide(t):.0f}px)', .1, 12, 48),
    loop('yg-ar', lambda t: f'transform:scaleY({ail(t):.2f})', .14, 12, 60, sel='ax-ailR'), loop('yg-al', lambda t: f'transform:scaleY({-ail(t):.2f})', .14, 12, 60, sel='ax-ailL'),
    f'{S}.paused *{{animation-play-state:paused!important}}@media (prefers-reduced-motion:reduce){{{S} *{{animation:none!important}}}}',
])


# ---------------------------------------------------------------- the experiments
def hand(x, y, deg=0, flip=1):
    """A mitten-like hand that reaches to (x, y) from the right; the sleeve runs off behind it."""
    return (f'<g transform="translate({x},{y}) rotate({deg}) scale({flip},1)">' + Q(38, -15, 70, 30, SLEEVE, 6, 2.2) + P('M44,-13 H26 Q6,-14 -4,-8 Q-9,-4 -4,0 Q4,2 12,0 Q-2,6 4,12 Q14,16 30,14 H44 Z', SKIN, w=2.2, extra=ROUND) + '</g>')


def tap(stream):
    return P('M60,0 V22 Q60,34 74,34 H104 Q118,34 118,46 V54 H138 V44 Q138,14 108,14 H82 V0 Z', METAL, w=2.4, extra=ROUND) + Q(84, 2, 30, 7, METAL, 3, 2) + P('M99,9 V14', w=5) + P(stream, st=WATER, w=9, extra='stroke-linecap="round"') + P(stream, st='#D6ECF5', w=2.4, extra='stroke-linecap="round"')


def spoon(x, y, deg=0):
    """A spoon seen from its side, hanging from (x, y); the round back is on the left."""
    return f'<g transform="translate({x},{y}) rotate({deg})">' + P('M-2,0 L-1,58 M2,0 L1,58', w=2) + P('M-3,0 H3 L2,60 Q4,64 3,72 Q2,92 -1,98 Q-16,92 -16,78 Q-15,66 -2,60 Z', METAL, w=2.4, extra=ROUND) + '</g>'


def balloon(x, y, k=1.0, open_=False):
    """A blown-up balloon, its neck at the left."""
    return f'<g transform="translate({x},{y}) scale({k})">' + P('M0,-4 Q14,-10 22,-20 Q40,-36 70,-30 Q100,-20 100,0 Q100,20 70,30 Q40,36 22,20 Q14,10 0,4 Z', '#E8663F', w=2.4, extra=ROUND) + P('M66,-20 Q82,-15 86,-5', st='#FFD2BF', w=4, extra=ROUND) + (P('M0,-4 L-9,-7 V7 L0,4 Z', '#C94B28', w=2, extra=ROUND)) + '</g>'


chair = lambda: P('M32,62 V136 M32,100 H6 V136', st=WOOD, w=7, extra=ROUND)
line = lambda: P('M32,72 H208', st='#6C5A44', w=2.4) + chair() + f'<g transform="translate(240,0) scale(-1,1)">{chair()}</g>'
straw = lambda x: Q(x, 67, 62, 10, '#FFFFFF', 3, 2) + ''.join(P(f'M{x + d},68 L{x + d + 6},76', st=RUST, w=3) for d in (8, 24, 40))
tape = lambda x: Q(x, 64, 12, 26, '#F3D99A', 2, 1.6)


def dart(x, y, k, l, r):
    """A paper dart from behind; l and r: how the back edges are bent, 1 up, -1 down, 0 flat."""
    o = [P('M0,2 L-7,46 L0,52 L7,46 Z', '#DDD8CB', w=2.2, extra=ROUND) + P('M0,4 V50', w=1.4), P('M0,2 L-92,-20 L-90,-15 L0,8 L90,-15 L92,-20 Z', PAPER, w=2.2, extra=ROUND)]
    for s, b in ((-1, l), (1, r)):
        if b:
            y1, y2 = -8 - 1, -18
            o.append(P(f'M{s * 26},{y1 + 3} L{s * 78},{y2 + 3} L{s * 75},{y2 + 3 - b * 24} L{s * 29},{y1 + 3 - b * 24} Z', ORANGE, w=2.2, extra=ROUND))
            o.append(f'<g transform="translate({s * 112},{-14}) rotate({-90 * b}) scale(.42)">{P("M-40,-11 H8 V-28 L44,0 L8,28 V11 H-40 Z", GREEN, w=5, extra=ROUND)}</g>')
    return f'<g transform="translate({x},{y}) scale({k})">' + ''.join(o) + '</g>'


def side_dart(x, y, deg, k=1.0):
    return f'<g transform="translate({x},{y}) rotate({deg}) scale({k})">' + P('M-26,-4 L30,0 L-24,12 Z', '#DDD8CB', w=2, extra=ROUND) + P('M-28,-8 L30,0 L-26,-1 Z', PAPER, w=2, extra=ROUND) + '</g>'


def folds():
    """Three stages of folding a paper dart: the sheet, the pointed end, the finished dart."""
    st = 'stroke-dasharray="5 5"'
    return (Q(14, 34, 50, 82, PAPER, 1, 2.2) + P('M39,34 V116', w=1.6, extra=st) + P('M39,34 L14,62 M39,34 L64,62', w=1.6, extra=st) + P('M72,75 H88 M88,75 l-7,-6 M88,75 l-7,6', st=GREEN, w=4, extra=ROUND)
            + P('M122,28 L98,72 V116 H146 V72 Z', PAPER, w=2.2, extra=ROUND) + P('M122,28 V116 M98,72 H122 M146,72 H122', w=1.6) + P('M154,75 H170 M170,75 l-7,-6 M170,75 l-7,6', st=GREEN, w=4, extra=ROUND)
            + P('M204,24 L180,118 L202,112 Z M204,24 L228,118 L206,112 Z', PAPER, w=2.2, extra=ROUND) + P('M204,24 L202,112 L204,120 L206,112 Z', '#DDD8CB', w=1.8, extra=ROUND))


def throws():
    """What the three darts do: up, down, and round to one side."""
    tr = lambda d: P(d, st=BLUE, w=3.4, extra='stroke-dasharray="1 9" stroke-linecap="round"')
    return (tr('M14,62 Q70,60 100,34') + side_dart(120, 20, -34, .8) + tr('M14,76 Q70,74 100,108') + side_dart(120, 128, 40, .8)
            + tr('M134,76 Q176,74 196,58') + f'<g transform="translate(206,48) rotate(28) scale(.3)">{dart(0, 0, 1, 0, 0)}</g>')


def scissors(x, y, deg=0, k=1.0):
    return f'<g transform="translate({x},{y}) rotate({deg}) scale({k})">' + P('M0,0 L34,14 M0,0 M0,14 L34,0', st='#7F929F', w=5, extra=ROUND) + C(42, -2, 8, 'none', 5, RUST) + C(42, 16, 8, 'none', 5, RUST) + '</g>'


def flat_spiral():
    pts = [(120 + (56 - 5.6 * a / 57.3) * math.cos(a / 57.3), 76 + (56 - 5.6 * a / 57.3) * math.sin(a / 57.3)) for a in range(0, 500, 12)]
    return C(120, 76, 58, PAPER, 2.4) + P('M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts), st=RUST, w=2.4, extra='stroke-dasharray="6 5"')


def hung(x, y, k=1.0):
    """The cut spiral hanging open on its thread, its middle at (x, y): rings that grow wider downwards, the far half of each first."""
    at = lambda a: (x + k * (4 + 9.5 * a / 360) * math.sin(a / 57.3), y + k * (12.5 * a / 360 + (4 + 9.5 * a / 360) * .3 * math.cos(a / 57.3)))
    o = [P(f'M{x},{y - 40 * k:.0f} V{y + 2 * k:.0f}', st='#6C5A44', w=2)]
    for far in (True, False):
        for h in range(0, 7):
            if (h % 2 == 1) == far:
                a0, a1 = (max(0, 180 * h - 90), 180 * h + 90)
                d = 'M' + ' L'.join('%.1f,%.1f' % at(a) for a in range(a0, a1 + 1, 10))
                o.append(P(d, w=9.5 * k, extra='stroke-linejoin="round"' + ('' if far else ' stroke-linecap="round"')) + P(d, st='#DDD8CB' if far else PAPER, w=6 * k, extra=ROUND))
    return ''.join(o)


radiator = lambda y=112: Q(62, y + 4, 116, 5, '#93A4AF', 0, 1.6) + ''.join(Q(66 + 18 * i, y, 15, 36, '#F3F5F5', 6, 2) for i in range(6))
warm = lambda y: ''.join(P(f'M{x},{y} q-6,-8 0,-15 t0,-15', st='#E07B2A', w=3.4, extra=ROUND) for x in (72, 90, 150, 168))
clip = lambda x, y: P(f'M{x - 4},{y - 12} V{y + 8} Q{x},{y + 14} {x + 4},{y + 8} V{y - 8} Q{x + 1},{y - 13} {x - 1},{y - 8} V{y + 5}', st=RUST, w=2.6, extra=ROUND)


def copter(x, y, k=1.0, clipped=True):
    """The paper helicopter: two blades bent out, one to the front and one to the back, and a stem."""
    return (f'<g transform="translate({x},{y}) scale({k})">' + P('M0,0 L62,-14 L66,4 L0,12 Z', '#E9E4D6', w=2.2, extra=ROUND) + P('M-15,0 H15 V66 H-15 Z', PAPER, w=2.2, extra=ROUND) + P('M0,0 L-62,-14 L-66,4 L-15,12 L0,10 Z', PAPER, w=2.2, extra=ROUND) + (clip(0, 60) if clipped else '') + '</g>')


def boat(x, w, h, coins=0, sink=0):
    """A foil boat from the side, cut open; the water stands at y 92."""
    y = 92 - h + sink
    b = P(f'M{x - w / 2},{y} L{x - w / 2 + 9},{y + h + 12} H{x + w / 2 - 9} L{x + w / 2},{y}', '#E3E9EC', w=0) + P(f'M{x - w / 2},{y} L{x - w / 2 + 9},{y + h + 12} H{x + w / 2 - 9} L{x + w / 2},{y}', st=N, w=6, extra=ROUND) + P(f'M{x - w / 2},{y} L{x - w / 2 + 9},{y + h + 12} H{x + w / 2 - 9} L{x + w / 2},{y}', st='#C3CFD6', w=2.8, extra=ROUND)
    per = max(1, int((w - 26) // 21))
    return b + ''.join(Q(x - (per * 21) / 2 + 21 * (i % per) + 1, y + h + 1 - 8 * (i // per), 19, 7, YELLOW, 3, 1.6) for i in range(coins))


def bowl(inner):
    return P('M22,92 H218 L204,140 H36 Z', '#8FC4DC', w=0) + inner + P('M16,70 L36,142 H204 L224,70', st=N, w=5, extra=ROUND) + P('M22,92 H218', st='#D6ECF5', w=0)


coin = lambda x, y: C(x, y, 9, YELLOW, 2) + C(x, y, 5, 'none', 1.2)

STEPS = {
    'float': [lambda: flat_spiral() + scissors(176, 74, 0, 1.0), lambda: hung(120, 56, 1.55) + Q(111, 47, 18, 11, '#F3D99A', 2, 1.6), lambda: radiator() + hung(120, 44, .9) + f'<g transform="translate(120,16)">{hand(0, 0, 0)}</g>',
              lambda: radiator() + warm(106) + hung(120, 34, .9) + P('M94,92 Q120,102 146,92 M146,92 l-10,-3 M146,92 l-7,8', st=GREEN, w=5, extra=ROUND)],
    'spin': [lambda: Q(98, 50, 44, 94, PAPER, 1, 2.4) + P('M120,56 V98', st=RUST, w=2.6, extra='stroke-dasharray="6 5"') + scissors(114, 56, -90, .85), lambda: copter(120, 52, 1.1, False) + P('M66,24 Q56,14 44,18 M44,18 l8,-6 M44,18 l8,6 M174,24 Q184,14 196,18 M196,18 l-8,-6 M196,18 l-8,6', st=GREEN, w=4, extra=ROUND),
             lambda: copter(120, 48, 1.1), lambda: copter(112, 34, .8) + f'<g transform="translate(118,70)">{hand(0, 0, 24)}</g>' + arrow(52, 112, 90, .55),
             lambda: copter(120, 50, .9) + ''.join(P(f'M{x},142 V84', st=BLUE, w=5, extra='stroke-dasharray="0 13" stroke-linecap="round"') for x in (54, 78, 162, 186)) + P('M74,24 Q120,4 166,24 M166,24 l-13,-1 M166,24 l-7,-11', st=GREEN, w=5, extra=ROUND)],
    'water': [lambda: bowl(boat(120, 76, 24)), lambda: bowl(boat(120, 76, 24, 3, 6)) + coin(112, 20) + coin(126, 44) + arrow(158, 32, 90, .42), lambda: bowl(boat(120, 144, 24)), lambda: bowl(boat(120, 144, 24, 14, 6))],
    'wing': [lambda: tap('M128,58 V146'), lambda: spoon(120, 44) + hand(122, 40, -8), lambda: tap('M128,58 V146') + spoon(160, 40, 0) + hand(162, 36, -8),
             lambda: tap('M128,58 V84 C129,98 124,112 128,118 Q134,130 156,142') + spoon(144, 34, 0) + hand(146, 30, -8) + arrow(186, 104, 180, .5)],
    'push': [lambda: line() + straw(90), lambda: balloon(96, 74, 1.1) + f'<g transform="translate(92,74) scale(-1,1)">{hand(0, 0)}</g>',
             lambda: line() + straw(96) + balloon(76, 104, .95) + tape(104) + tape(134) + f'<g transform="translate(74,104) scale(-1,1) scale(.7)">{hand(0, 0)}</g>',
             lambda: line() + straw(76) + balloon(56, 104, .95) + tape(84) + tape(114) + f'<g transform="translate(40,120) scale(-1,1) rotate(24) scale(.6)">{hand(0, 0)}</g>' + arrow(186, 104, 0, .5),
             lambda: line() + straw(124) + balloon(100, 104, .95) + tape(132) + tape(162) + ''.join(P(f'M{86 - i * 4},{104 + dy} L{46 - i * 4},{104 + dy * 2.4:.0f}', st=BLUE, w=4, extra='stroke-dasharray="1 10" stroke-linecap="round"') for i, dy in enumerate((-5, 0, 5)))],
    'steer': [folds, lambda: dart(120, 74, .95, 1, 1), lambda: dart(120, 74, .95, -1, -1), lambda: dart(120, 74, .95, -1, 1), throws],
}


def scene(i):
    return f'<svg class="{{{{yg.cls}}}}" viewBox="0 0 800 480" role="img" aria-label="{{{{yg.alt}}}}">{defs(DEFS.get(i, ax.defs))}{SCENES[i]()}</svg>'


def steps(i):
    return [f'<svg viewBox="0 0 240 150" aria-hidden="true">{f()}</svg>' for f in STEPS[i]]
