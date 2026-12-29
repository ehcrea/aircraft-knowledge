"""How it works: what aircraft are made of (an-materials). Four rods that carry the same (step 1), a wing box opening up (2),
a sheet that buckles and one that does not (3), metals in their places (4), layers of carbon and an autoclave (5) and the mix (6).

    python3 tools/drawings/lesson_materials.py

To scale: the thickness and the mass of the four rods of step 1 (see DEEP) and the bars of step 6.
"""
import math

import lesson_axes as ax
from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lessonkit import (N, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, GREY, sky, cloud, labels, step_css, show_css, wrap_svg, install)

S = '.an.an-materials'
CARD, DARK = '#FFFDF8', '#2A3F4E'
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
pts = lambda ps: 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in ps) + ' Z'
# breaking strength in MPa and density in kg/m3; the order of the columns
MAT = (('al', 460, 2780), ('st', 990, 7850), ('ti', 950, 4430), ('cf', 600, 1600))
FORCE = 1e5


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    rod = lambda i, a, b, c: lin(i, 0, (0, b), (.3, a), (.65, b), (1, c))
    return (ax.defs() + '<defs>' + rod('maal', '#FFFFFF', '#CBD6DC', '#8FA1AD') + rod('mast', '#C9D2D8', '#7E8F9B', '#4A5B67') + rod('mati', '#F1E4D2', '#B9A283', '#7F6B4F') + rod('macf', '#6D7C88', '#36444F', '#1B252D')
            + lin('mask', 1, (0, '#F7FAFB'), (1, '#C2CED5')) + lin('macfv', 1, (0, '#7A8994'), (.5, '#4C5B67'), (1, '#2C3943')) + lin('mashell', 1, (0, '#EEF3F5'), (.3, '#C3CFD6'), (1, '#7D8F9A')) + lin('mahall', 1, (0, '#E9EEF0'), (1, '#D3DCE0'))
            + '<radialGradient id="mahot"><stop offset="0" stop-color="#F2A24A" stop-opacity=".9"></stop><stop offset="1" stop-color="#F3CB66" stop-opacity="0"></stop></radialGradient></defs>')


def rods():
    """(id, area in mm2, mass in kg) of a rod 1 m long that just carries 100 kN."""
    return [(k, FORCE / s, FORCE / s * 1e-6 * d) for k, s, d in MAT]


COLX = (140, 380, 620, 860)


def one():
    o = [Q(0, 0, 1000, 440, 'url(#mahall)', 0, 0), Q(40, 50, 920, 20, '#6C818E', 4, 2.4)]
    for x, (k, a, m) in zip(COLX, rods()):
        w = math.sqrt(a) * 2.4
        body = Q(round(x - w / 2, 1), 70, round(w, 1), 146, f'url(#ma{k})', 0, 2.2) + P(f'M{x - 26},70 H{x + 26} L{x + 18},84 H{x - 18} Z M{x - 30},214 H{x + 30} V226 H{x - 30} Z', '#8797A2', w=2)
        block = P(f'M{x - 58},226 H{x + 58} L{x + 66},300 H{x - 66} Z', DARK, w=2.4, extra=ROUND) + P(f'M{x - 50},234 H{x + 50}', st='#5B7384', w=3)
        o.append(f'<g class="ma-sway" style="transform-origin:{x}px 70px;animation-delay:{-x / 200:.1f}s">{body}{block}</g>')
        o += [Q(x - 95, 346, 190, 22, '#FFFFFF', 6, 1.4, GREY), f'<g class="ma-bar" style="transform-origin:{x - 95}px 0">{Q(x - 95, 346, round(190 * m / .8, 1), 22, f"url(#ma{k})", 6, 1.8)}</g>']
    return ''.join(o)


# ---------------------------------------------------------------- step 2: a wing is a hollow box
def pr(s, c, h):
    """s along the span (0 root, 1 tip), c from the front to the back, h from the bottom to the top."""
    k = 1 - .42 * s
    return 96 + 690 * s + 190 * c * k, 382 - 74 * s - 112 * c * k - h * (62 - 30 * s)


def quad(s0, s1, c0, c1, h0, h1, fill, w=2.2):
    if s0 == s1:
        ps = [pr(s0, c0, h0), pr(s0, c1, h0), pr(s0, c1, h1), pr(s0, c0, h1)]
    elif c0 == c1:
        ps = [pr(s0, c0, h0), pr(s1, c0, h0), pr(s1, c0, h1), pr(s0, c0, h1)]
    else:
        ps = [pr(s0, c0, h0), pr(s1, c0, h0), pr(s1, c1, h0), pr(s0, c1, h0)]
    return P(pts(ps), fill, w=w, extra=ROUND)


def oval(s, c, rc, rh, fill):
    return P(pts([pr(s, c + rc * math.cos(a), .5 + rh * math.sin(a)) for a in (2 * math.pi * i / 20 for i in range(20))]), fill, w=1.6)


def two():
    o = [Q(0, 0, 1000, 440, 'url(#mahall)', 0, 0), P('M60,408 H960', st='#B7C3C9', w=10, extra=ROUND)]
    o += [quad(0, 1, 0, 1, 0, 0, '#B4C2CA'), quad(0, 1, 1, 1, 0, 1, '#A3B3BD')]
    n = 7
    for i in range(n, -1, -1):
        s = i / n
        if i < n:
            o.append(P(pts([pr(s, 0, .62), pr(s + 1 / n, 0, .62), pr(s + 1 / n, 1, .62), pr(s, 1, .62)]), '#EDB07B', w=1, st='#C98147') + f'<g class="ma-slosh">{P(pts([pr(s + .03, .3, .62), pr(s + .1, .3, .62), pr(s + .1, .36, .62), pr(s + .03, .36, .62)]), "#F8D3AE", w=0)}</g>')
        o.append(quad(s, s, 0, 1, 0, 1, '#DCE4E8') + ''.join(oval(s, c, .1, .27, '#EDB07B' if i < n else '#8FA1AD') for c in (.22, .5, .78)))
    o.append(quad(0, 1, 0, 0, 0, 1, 'url(#mask)', 2.6) + ''.join(P(f'M{pr(i / n, 0, .1)[0]:.1f},{pr(i / n, 0, .1)[1]:.1f} L{pr(i / n, 0, .9)[0]:.1f},{pr(i / n, 0, .9)[1]:.1f}', st='#8FA1AD', w=1.8) for i in range(1, n)))
    lid = P(pts([pr(-.01, -.04, 1), pr(1.01, -.04, 1), pr(1.01, 1.04, 1), pr(-.01, 1.04, 1)]), 'url(#maskin)', w=2.8, extra=ROUND) + ''.join('<path d="M{:.1f},{:.1f} L{:.1f},{:.1f}" stroke="#9FB0BA" stroke-width="2" stroke-dasharray="7 6" fill="none"></path>'.format(*pr(0, c, 1), *pr(1, c, 1)) for c in (.2, .4, .6, .8))
    o.append(f'<g class="o2" style="--d: 1.8s">{Q(170, 418, 18, 14, "#EDB07B", 3, 1.6)}</g>')
    o.append(f'<g class="ma-lid">{lid.replace("url(#maskin)", "#EEF3F5")}</g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 3: thin, but stiff
def press(x, y, d, cls=''):
    """A block that pushes against the end of a sheet; d: 1 pushes right, -1 pushes left."""
    b = Q(x - (46 if d > 0 else 0), y - 48, 46, 96, '#6C818E', 5, 2.4) + P(f'M{x - d * 128},{y} H{x - d * 66} M{x - d * 66},{y} l{-d * 17},-14 M{x - d * 66},{y} l{-d * 17},14', st=ORANGE, w=9, extra=ROUND)
    return f'<g class="{cls}">{b}</g>' if cls else b


X3, W3 = 178, 400


def three():
    o = [Q(0, 0, 1000, 440, 'url(#mahall)', 0, 0), P('M20,222 H980', st='#B7C3C9', w=2.4, extra='stroke-dasharray="3 10" stroke-linecap="round"')]
    wave = 'M' + ' L'.join(f'{X3 + W3 * i / 60:.1f},{118 - 38 * math.sin(3 * math.pi * i / 60):.1f}' for i in range(61))
    o.append(f'<g class="ma-buck" style="transform-origin:{X3}px 118px"><path d="{wave}" stroke="{N}" stroke-width="11" fill="none" vector-effect="non-scaling-stroke"></path><path d="{wave}" stroke="#D5DFE4" stroke-width="6" fill="none" vector-effect="non-scaling-stroke"></path></g>')
    o += [press(X3, 118, 1), press(X3 + W3, 118, -1, 'ma-push')]
    o += [Q(X3, 326, W3, 20, '#9FB4C0', 0, 2.2), Q(X3, 316, W3, 11, '#D5DFE4', 0, 2.2), press(X3, 326, 1), f'<g class="ma-try">{press(X3 + W3, 326, -1)}</g>']
    for y in (118, 326):
        o.append(Q(736, y - 82, 244, 164, CARD, 14, 2.4))
    o.append(P('M762,122 H954', st=N, w=11, extra='stroke-linecap="square"') + P('M762,122 H954', st='#D5DFE4', w=6, extra='stroke-linecap="square"'))
    hats = ' '.join(f'M{x - 27},308 h13 l6,34 h26 l6,-34 h13' for x in (796, 854, 912))
    o.append(P(hats, st=N, w=12, extra='stroke-linejoin="round"') + P(hats, st='#9FB4C0', w=7, extra='stroke-linejoin="round"') + P('M762,301 H946', st=N, w=11, extra='stroke-linecap="square"') + P('M762,301 H946', st='#D5DFE4', w=6, extra='stroke-linecap="square"'))
    return ''.join(o)


# ---------------------------------------------------------------- step 4: the right metal in the right place
def four():
    o = [sky(), P('M0,372 H1000 V440 H0 Z', '#C3CACC', w=0), P('M0,372 H1000', st='#97A5AC', w=2.4)]
    wheel = lambda x, y, r: C(x, y, r, '#2C3A45', 2.4) + C(x, y, round(r * .5, 1), '#C9D3DA', 1.8)
    leg = lambda x, y0, y1, w: P(f'M{x},{y0} V{y1}', st=N, w=w + 5) + P(f'M{x},{y0} V{y1}', st='#90A1AC', w=w) + P(f'M{x},{(y0 + y1) / 2:.0f} V{y1}', st='#E8EEF1', w=w - 4)
    o.append('<g transform="translate(330,216) scale(.98)">' + leg(-14, 30, 128, 13) + leg(212, 24, 134, 9) + ax.side() + wheel(-34, 138, 21) + wheel(8, 138, 21) + wheel(212, 143, 16) + '<circle class="ma-heat" cx="116" cy="60" r="52" fill="url(#mahot)"></circle></g>')
    cards = ((20, 'al'), (160, 'ti'), (300, 'st'))
    spot = ((452, 172), (446, 268), (318, 312))
    for (y, k), (sx, sy) in zip(cards, spot):
        o.append(P(f'M{sx},{sy} L690,{y + (106 if k == 'ti' else 60)}', st=RUST, w=2.6, extra='stroke-dasharray="7 6"') + f'<circle class="ma-spot" cx="{sx}" cy="{sy}" r="11" fill="none" stroke="{RUST}" stroke-width="4"></circle>' + Q(690, y, 292, 120, CARD, 14, 2.6))
    # a bent sheet, a bracket in the heat, a leg
    o.append(P('M712,112 Q704,62 734,50 L786,42 Q758,56 766,104 Z', 'url(#maal)', w=2.4, extra=ROUND) + P('M712,112 Q704,62 734,50 M766,104 Q758,56 786,42', w=2.2))
    o.append(P('M714,266 V206 L738,190 H780 V210 H748 L738,220 V266 Z', 'url(#mati)', w=2.4, extra=ROUND) + C(726, 250, 5, CARD, 1.8) + C(764, 200, 5, CARD, 1.8) + f'<g class="ma-flick">{P("M758,268 q-10,-14 0,-26 q10,-12 0,-24 M776,268 q-10,-14 0,-26 q10,-12 0,-24", st=ORANGE, w=4, extra=ROUND)}</g>')
    o.append(f'<g class="ma-squash">{Q(735, 314, 22, 40, "url(#mast)", 3, 2.4)}</g>' + Q(730, 346, 32, 36, 'url(#mast)', 3, 2.4) + wheel(724, 394, 17) + wheel(768, 394, 17))
    return ''.join(o)


# ---------------------------------------------------------------- step 5: layers, then heat and pressure
LAY, DIRS = 5, (0, 45, 90, -45, 0)


def layer(i, a):
    """One sheet, seen at a slant, with its fibres in direction a."""
    r = math.radians(a)
    L = ''.join(f'M{120 + 18 * k * math.sin(r) - 200 * math.cos(r):.1f},{95 - 18 * k * math.cos(r) - 200 * math.sin(r):.1f} L{120 + 18 * k * math.sin(r) + 200 * math.cos(r):.1f},{95 - 18 * k * math.cos(r) + 200 * math.sin(r):.1f} ' for k in range(-11, 12))
    return (f'<g transform="translate(128,{344 - i * 60})"><g class="ma-l{i}"><g transform="matrix(1,0,.62,-.4,0,0)">' + Q(0, 0, 240, 190, ('#54636F', '#3E4C57')[i % 2], 4, 2.4)
            + f'<g clip-path="url(#maclip)"><path d="{L}" stroke="#A9B8C2" stroke-width="4" fill="none"></path></g><rect x="0" y="0" width="240" height="190" rx="4" fill="none" stroke="{N}" stroke-width="2.6"></rect></g></g></g>')


def five():
    o = [Q(0, 0, 1000, 440, 'url(#mahall)', 0, 0), '<clipPath id="maclip"><rect x="0" y="0" width="240" height="190"></rect></clipPath>', P('M70,352 L190,276 H510 L390,352 Z', '#B08350', w=2.4, extra=ROUND) + P('M70,352 H390 V364 H70 Z M390,352 L510,276 V288 L390,364 Z', '#8E6638', w=2.4, extra=ROUND)]
    o += [layer(i, a) for i, a in enumerate(DIRS)]
    # the oven, cut open
    o.append(''.join(P(f'M{x},340 L{x - 14},392 H{x + 34} L{x + 20},340 Z', '#6C818E', w=2.2) for x in (640, 860)))
    o.append(P('M610,96 H900 Q976,110 976,226 Q976,342 900,356 H610 Q594,356 594,340 V112 Q594,96 610,96 Z', 'url(#mashell)', w=3) + P('M620,120 H890 Q952,132 952,226 Q952,320 890,332 H620 Z', '#FBE3C2', w=2.4))
    o.append('<ellipse class="ma-heat" cx="780" cy="226" rx="172" ry="104" fill="url(#mahot)"></ellipse>')
    o.append(P('M640,306 H924 M664,306 V282 M896,306 V282', st='#6C818E', w=8) + P('M648,268 Q780,196 912,268 V282 H648 Z', '#9A8567', w=2.4, extra=ROUND) + P('M650,264 Q780,192 910,264', st=N, w=15, extra=ROUND) + P('M650,264 Q780,192 910,264', st='#4C5B67', w=9, extra=ROUND))
    ar = lambda x, y, dx, dy: P(f'M{x - 40 * dx:.0f},{y - 40 * dy:.0f} L{x},{y} M{x},{y} L{x - 14 * dx - 9 * dy:.1f},{y - 14 * dy + 9 * dx:.1f} M{x},{y} L{x - 14 * dx + 9 * dy:.1f},{y - 14 * dy - 9 * dx:.1f}', st=BLUE, w=6, extra=ROUND)
    o.append('<g class="ma-squeeze" style="transform-origin:780px 226px">' + ar(780, 206, 0, 1) + ar(714, 218, .25, .97) + ar(846, 218, -.25, .97) + ar(660, 238, .5, .86) + ar(900, 238, -.5, .86) + '</g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 6: a mix
def six():
    o = [sky(), cloud(60, 60, 1.6), cloud(410, 250, 1.4)]
    dark = ax.side().replace('url(#axbody)', 'url(#macfv)').replace('url(#axwing)', '#51606C').replace(f'fill="{FIN}"', 'fill="#E6EEF1"').replace('url(#axfin)', '#36444F')
    metal = ax.side().replace('url(#axfin)', '#D3DDE2').replace('url(#axwing)', '#C9D3DA')
    for y, art, v, d in ((128, dark, .5, 0), (326, metal, .1, 1)):
        o.append(f'<g transform="translate(248,{y})"><g class="ma-hov" style="animation-delay:{-d * 1.3}s"><g transform="scale(.76)">{art}</g></g></g>')
        o += [Q(530, y - 82, 452, 168, CARD, 16, 2.6), Q(556, y - 18, 400, 44, 'url(#maal)', 8, 2.2), f'<g class="ma-mix" style="transform-origin:556px 0">{Q(556, y - 18, round(400 * v), 44, "url(#macfv)", 8, 2.2)}</g>']
    return ''.join(o)


def svg():
    o = [sky(), defs()] + [f'<g class="ma-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, three, four, five, six))]
    L = [(500, 34, 'middle', 1, .4, 'same')] + [(x, 330, 'middle', 1, .7 + i * .3, k) for i, (x, k) in enumerate(zip(COLX, ('al', 'st', 'ti', 'cf')))] + [(x, 396, 'middle', 1, 1 + i * .3, 'm' + k) for i, (x, k) in enumerate(zip(COLX, ('al', 'st', 'ti', 'cf')))] + [(x, 272, 'middle', 1, .4, 'ten') for x in COLX]
    L += [(24, 40, 'start', 2, .4, 'skin'), (660, 402, 'start', 2, 1, 'spar'), (198, 431, 'start', 2, 1.8, 'fuel'), (992, 200, 'end', 2, 1.4, 'rib')]
    L += [(378, 40, 'middle', 3, .4, 'thin'), (378, 270, 'middle', 3, 1.2, 'stiff'), (858, 80, 'middle', 3, .8, 'cut1'), (858, 274, 'middle', 3, 1.6, 'cut2')]
    L += [(804, 74, 'start', 4, .4, 'al'), (804, 104, 'start', 4, .5, 'body'), (804, 214, 'start', 4, 1, 'ti'), (804, 244, 'start', 4, 1.1, 'hot'), (804, 354, 'start', 4, 1.6, 'st'), (804, 384, 'start', 4, 1.7, 'blow')]
    L += [(290, 420, 'middle', 5, .4, 'dirs'), (784, 82, 'middle', 5, 1, 'oven'), (786, 150, 'middle', 5, 1.5, 'press'), (786, 424, 'middle', 5, 2, 'heat')]
    L += [(556, 82, 'start', 6, .4, 'new'), (556, 184, 'start', 6, .9, 'half'), (556, 280, 'start', 6, 1.4, 'old'), (556, 382, 'start', 6, 1.9, 'tenth')]
    o.append(labels('ma', L, {k: 'sm' for k in ('mal', 'mst', 'mti', 'mcf', 'body', 'hot', 'blow', 'cut1', 'cut2')} | {'ten': 'ma-wt', 'half': 'sm', 'tenth': 'sm'}))
    return wrap_svg(''.join(o))


clamp = lambda v, a=0., b=1.: max(a, min(b, v))
lift = smooth((0, 0), (.1, 0), (.3, 1), (.88, 1), (1, 0))
buck = smooth((0, 0), (.12, 0), (.5, 1), (.8, 1), (1, 0))
lay = smooth((0, 1), (.4, 1), (.62, 0), (.78, 0), (1, 1))
cyc = lambda t: .5 - .5 * math.cos(2 * math.pi * t)
CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'ma-s{k}', [k]) for k in range(1, 7)), f'{S} text.ma-wt{{fill:#FFFFFF;stroke:{DARK}}}',
    f'{S} .ma-sway{{animation:ma-sway 2.8s ease-in-out infinite alternate}}@keyframes ma-sway{{from{{transform:rotate(-1.2deg)}}to{{transform:rotate(1.2deg)}}}}',
    loop('ma-bar', lambda t: f'transform:scaleX({max(.001, clamp((t - .05) / .15)):.3f})', .9, 11, 50), loop('ma-mix', lambda t: f'transform:scaleX({max(.001, clamp((t - .05) / .15)):.3f})', .9, 11, 50),
    loop('ma-lid', lambda t: f'transform:translateY({-112 * lift(t):.1f}px)', .5, 9, 50), f'{S} .ma-slosh{{animation:ma-slosh 1.7s ease-in-out infinite alternate}}@keyframes ma-slosh{{from{{transform:translate(-6px,0)}}to{{transform:translate(8px,-1px)}}}}',
    loop('ma-buck', lambda t: f'transform:scale({1 - .065 * buck(t):.4f},{.02 + .98 * buck(t):.3f})', .6, 6, 40), loop('ma-push', lambda t: f'transform:translateX({-W3 * .065 * buck(t):.1f}px)', .6, 6, 40), loop('ma-try', lambda t: f'transform:translateX({-2.5 * cyc(3 * t):.1f}px)', 0, 6, 40),
    f'{S} .ma-spot{{animation:ma-spot 1.1s ease-in-out infinite alternate}}@keyframes ma-spot{{from{{stroke-width:3}}to{{stroke-width:7}}}}',
    f'{S} .ma-heat{{animation:ma-heat 1.4s ease-in-out infinite alternate}}@keyframes ma-heat{{from{{opacity:.55}}to{{opacity:1}}}}', f'{S} .ma-flick{{animation:ma-flick .7s ease-in-out infinite alternate}}@keyframes ma-flick{{from{{transform:translateY(3px)}}to{{transform:translateY(-4px)}}}}',
    loop('ma-squash', lambda t: f'transform:translateY({8 * math.exp(-6 * t) * abs(math.cos(9 * t)):.1f}px)', .9, 2.4, 30),
    ''.join(loop(f'ma-l{i}', lambda t, i=i: f'transform:translateY({i * 50 * (1 - lay(t)):.1f}px)', .2, 9, 45) for i in range(LAY)),
    f'{S} .ma-squeeze{{animation:ma-squeeze 1s ease-in-out infinite alternate}}@keyframes ma-squeeze{{from{{transform:scale(1.03)}}to{{transform:scale(.97)}}}}',
    f'{S} .ma-hov{{animation:ma-hov 2.6s ease-in-out infinite alternate}}@keyframes ma-hov{{from{{transform:translateY(-4px)}}to{{transform:translateY(4px)}}}}',
])

ENTRY = """{ id: 'materials', cls: 'an-materials', ms: 10000, words: ['aluminium', 'titanium', 'composite', 'carbon-fibre', 'autoclave', 'spar-rib', 'wing-box'], title: t('What aircraft are made of'), steps: [
      [t('Light and strong'), t('An aircraft must lift its own weight on every flight. So the question is not only how strong a material is, but how strong it is for its weight. These four rods can all carry the same load, yet one weighs only a third as much as another.')],
      [t('A wing is a hollow box'), t('Long beams called spars run from the body to the tip. Ribs join them and give the wing its shape. A thin skin closes the box and helps to carry the load. In most airliners the space inside holds the fuel.')],
      [t('Thin, but stiff'), t('Push on the ends of a thin sheet and it buckles. Long stiffeners on the inside, called stringers, stop that, just as folds make cardboard stiff. So the skin can stay thin and light.')],
      [t('The right metal in the right place'), t('Aluminium is light and easy to shape, so it is used for skin and ribs. Strong steel takes the hard blows in the landing gear. Titanium stays strong where it is hot, near the engines.')],
      [t('Layers of carbon'), t('Carbon fibres are very strong, but only along their length. So thin sheets of fibre and resin are laid on top of each other in different directions. In an autoclave, a large oven, heat and pressure turn them into one hard piece.')],
      [t('Always a mix'), t('In the newest large airliners about half of the weight of the structure is composite, mostly carbon fibre. In a large airliner of the 1990s it was only about a tenth. No material is best everywhere, so every aircraft is a mix.')]] },"""

LABELS = ("ma_same: t('Each rod can just carry 10 tonnes'), ma_al: t('Aluminium'), ma_st: t('Steel'), ma_ti: t('Titanium'), ma_cf: t('Carbon fibre'), ma_mal: t('Rod: 0.60 kg'), ma_mst: t('Rod: 0.79 kg'), ma_mti: t('Rod: 0.47 kg'), ma_mcf: t('Rod: 0.27 kg'), ma_ten: t('10 t'), "
          "ma_skin: t('Skin with stringers'), ma_spar: t('Front spar'), ma_rib: t('Ribs'), ma_fuel: t('Fuel in the space between'), "
          "ma_thin: t('A thin sheet buckles'), ma_stiff: t('With stringers it stays straight'), ma_cut1: t('Cut across: flat'), ma_cut2: t('Cut across: stiffened'), "
          "ma_body: t('Skin and ribs'), ma_hot: t('Hot places'), ma_blow: t('Landing gear'), "
          "ma_dirs: t('Each layer in its own direction'), ma_oven: t('Autoclave, cut open'), ma_press: t('Pressure'), ma_heat: t('Heat hardens the resin'), "
          "ma_new: t('One of the newest airliners'), ma_half: t('About half composite'), ma_old: t('An airliner of the 1990s'), ma_tenth: t('About a tenth composite')")

TERMS = [
    ('aluminium', 'Airframe', 'Aluminium', 'A light metal that is easy to shape and does not rust like steel. Aircraft use alloys, mixed with a little copper or zinc to make them stronger.', None, ['aluminium']),
    ('titanium', 'Airframe', 'Titanium', 'A strong metal that weighs little more than half as much as steel and stays strong when it is hot. It is expensive and hard to work with.', None, ['titanium']),
    ('carbon-fibre', 'Airframe', 'Carbon fibre', 'Threads of carbon, thinner than a hair and very strong along their length. Set in resin they make a light, stiff composite.', None, ['carbon fibre', 'carbon fibres']),
    ('autoclave', 'Airframe', 'Autoclave', 'A large oven that also works under pressure. In it, layers of carbon fibre and resin become one hard piece.', None, ['autoclave']),
    ('spar-rib', 'Airframe', 'Spars and ribs', 'The skeleton of a wing. Spars are the long beams from the body to the tip. Ribs run across them and give the wing its shape.', None, ['spars', 'ribs', 'spar']),
]

DEEP = r"""{
      eqs: [
        ['A = F / σ', t('Area the rod needs'), t('A equals F divided by sigma'),
          t('A stronger material needs a thinner rod for the same force.')],
        ['m = ρ A L', t('Mass of the rod'), t('m equals rho times A times L'),
          t('What counts is the strength divided by the density: a thin rod of a heavy material can still be heavy.')]],
      sym: [['F', t('Force on the rod'), 'kN'], ['σ', t('Breaking strength'), 'MPa'], ['A', t('Area of the cross-section'), 'mm²'], ['ρ', t('Density'), 'kg/m³'], ['L', t('Length'), 'm']],
      words: t('Strength is only one side. A part must also be stiff, take blows, stand heat and damp, and last for many thousands of flights. Metal shows damage as a dent or a crack. A blow can hurt composite on the inside while the outside looks fine, so it is checked with sound. One common aircraft resin is hardened at 180 °C and 7 bar for two hours.'),
      exH: t('Worked example: a rod for 10 tonnes'),
      ex: [t('A rod of 1 metre must just carry 100 kN, about the weight of 10 tonnes.'),
        t('Aluminium breaks at about 460 MPa. The rod needs 217 mm² and weighs 0.60 kg.'),
        t('Strong steel breaks at about 990 MPa. The rod is much thinner, 101 mm², but weighs 0.79 kg.'),
        t('Titanium, about 950 MPa: 105 mm² and 0.47 kg.'),
        t('Carbon fibre with threads in two directions, about 600 MPa: 167 mm² and only 0.27 kg.'),
        t('A real part would be thicker, because it must never come close to breaking. There are also much stronger steels.')],
      calc: { note: t('A straight rod that is only pulled. The numbers are typical values, not those of one product.'),
        inputs: [{ k: 'f', label: t('Force on the rod'), min: 10, max: 1000, step: 10, val: 100, unit: 'kN' },
          { k: 'l', label: t('Length'), min: 0.5, max: 5, step: 0.1, val: 1, unit: 'mr' },
          { k: 's', label: t('Breaking strength'), min: 100, max: 2000, step: 10, val: 600, unit: 'MPa' },
          { k: 'd', label: t('Density'), min: 1000, max: 8000, step: 10, val: 1600, unit: 'kg/m³' }],
        run: (x, U) => { const r = U.P.rod(x.f, x.l, x.s, x.d), a = U.P.rod(x.f, x.l, 460, 2780);
          return { rows: [[t('Area of the cross-section'), U.nf(r.a) + ' mm²'], [t('Mass of the rod'), U.nf(r.m, 2) + ' kg'], [t('The same rod in aluminium'), U.nf(a.m, 2) + ' kg']],
            say: r.m < a.m * 0.95 ? t('Lighter than aluminium.') : r.m > a.m * 1.05 ? t('Heavier than aluminium.') : t('About as heavy as aluminium.') }; } },
      src: [[t('Performance Composites: Strength of carbon fibre, steel and aluminium'), 'https://www.performance-composites.com/carbonfibre/mechanicalproperties_2.asp', t('breaking strengths')],
        [t('Hexcel: Data sheet of an aircraft resin'), 'https://hexcel.com/wp-content/uploads/2025/12/HexPly_8552_eu_DataSheet1.pdf', t('180 °C, 7 bar')],
        [t('Wikipedia: Materials of a modern airliner'), 'https://en.wikipedia.org/wiki/Boeing_787_Dreamliner', t('about half composite by weight, with sources')]] }"""

QUIZ = r"""[
  [t('What matters most in a material for an aircraft?'), t('How strong it is for its weight.'),
   [t('Its colour.'), t('That it is as heavy as possible.'), t('That it never bends at all.')],
   t('Every extra kilogram has to be lifted on every flight.'), 1],
  [t('Where do most airliners carry their fuel?'), t('Inside the hollow wings.'),
   [t('Under the seats.'), t('In the nose.'), t('In the wheels.')],
   t('The space between the spars and ribs is closed by the skin.'), 2],
  [t('Why does thin skin have stringers?'), t('So that it does not buckle.'),
   [t('To hold the paint.'), t('To keep the fuel warm.'), t('To make it look better.')],
   t('They work like the folds in cardboard.'), 3],
  [t('Where is titanium most useful?'), t('In hot places near the engines.'),
   [t('In the seats.'), t('In the windows.'), t('In the tyres.')],
   t('It stays strong at temperatures that make aluminium soft.'), 4],
  [t('Why do the layers of carbon fibre lie in different directions?'), t('Fibres are strong only along their length.'),
   [t('To look nicer.'), t('To save resin.'), t('So that rain runs off.')],
   t('Loads come from many sides, so some fibres must point each way.'), 5]]"""

if __name__ == '__main__':
    install('materials', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
