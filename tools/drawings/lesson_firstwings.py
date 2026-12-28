"""How it works: the first wings (an-firstwings). A legend (step 1), a wing that need not flap (2), learning by gliding (3),
a wind tunnel (4), control (5) and 17 December 1903 (6). With the time strip of the history lessons under the drawing.

    python3 tools/drawings/lesson_firstwings.py

The aircraft are our own simple drawings, not copies of a plan. Step 6 is to scale: 3.4 units for a metre, so the first
flight of 37 m is 126 long, the last one of the day (260 m) 884, and an airliner of 73 m 248.
"""
import math

import lesson_axes as ax
from lesson_balloon import head
from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lessonkit import (N, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, GREY, STRIP_H, sky, cloud, labels, step_css, show_css, strip, wrap_svg, install)

S = '.an.an-firstwings'
CARD, STEEL, DARK, CLOTH, WOOD = '#FFFDF8', '#B9C6CE', '#2A3F4E', '#F3EAD3', '#B08350'
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
flow = lambda d, c=BLUE, cls='', w=4: f'<path class="fw-flow {cls}" d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round"></path>'


def arrow(x1, y1, x2, y2, c, w=9, cls=''):
    a = math.atan2(y2 - y1, x2 - x1)
    h, ca, sa = w * 2.1, math.cos(a), math.sin(a)
    bx, by = x2 - h * ca, y2 - h * sa
    g = f'<path d="M{x1:.1f},{y1:.1f} L{bx:.1f},{by:.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"></path><path d="M{bx - h * .7 * sa:.1f},{by + h * .7 * ca:.1f} L{x2:.1f},{y2:.1f} L{bx + h * .7 * sa:.1f},{by - h * .7 * ca:.1f} Z" fill="{c}"></path>'
    return f'<g class="{cls}">{g}</g>' if cls else g


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    return (ax.defs() + '<defs>' + lin('fwcl', 1, (0, '#FFFBEF'), (1, '#D9CBA8')) + lin('fwwood', 1, (0, '#D9AE78'), (.4, '#B98A55'), (1, '#8A5F33')) + lin('fwhill', 1, (0, '#A9BD98'), (1, '#86A17C')) + lin('fwsand', 1, (0, '#EADCB6'), (1, '#D3BE8C')) + lin('fwsea', 1, (0, '#8FB6CB'), (1, '#6C9BB5'))
            + lin('fwpL', 0, (0, '#F1E3C2'), (.85, '#EAD8B0'), (1, '#B99F6C')) + lin('fwpR', 0, (0, '#B99F6C'), (.15, '#EAD8B0'), (1, '#F1E3C2')) + lin('fwtable', 1, (0, '#8A5F3C'), (1, '#5F3F26'))
            + '<radialGradient id="fwsil" cx=".36" cy=".3" r=".85"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="#D5DDE2"></stop><stop offset="1" stop-color="#8797A2"></stop></radialGradient></defs>')


# ---------------------------------------------------------------- step 1: a story in an old book
INK = '#5B4024'
glide1 = lambda u: (330 + 410 * u, 128 + 156 * u - 34 * math.sin(math.pi * u))


def one():
    ink = lambda d, w=2, f='none', x='': P(d, f, INK, w, x + ' ' + ROUND)
    o = ['<rect x="0" y="0" width="1000" height="440" fill="url(#fwtable)"></rect>'] + [P(f'M0,{y} Q500,{y + d} 1000,{y}', st='#4F3420', w=2, extra='opacity=".5"') for y, d in ((58, 8), (128, -6), (330, 10), (410, -7))]
    o += [P('M96,66 Q300,28 500,64 Q700,28 904,66 V404 Q700,368 500,404 Q300,368 96,404 Z', '#7A3B22', w=3), P('M112,56 Q306,22 500,58 V392 Q306,356 112,390 Z', 'url(#fwpL)', w=2), P('M888,56 Q694,22 500,58 V392 Q694,356 888,390 Z', 'url(#fwpR)', w=2)]
    # the drawing on its pages: hills, water, a tower, the far shore
    o += [ink('M140,300 Q190,238 250,250 Q330,254 372,308 L392,330 H140 Z', 2, '#D9C08C'), ink('M640,306 Q700,286 760,292 Q830,296 862,284 V332 H610 Z', 2, '#D9C08C')]
    o += [ink(f'M{x},{y} q8,-7 16,0 q8,7 16,0') for x, y in ((404, 326), (448, 318), (520, 324), (566, 316), (424, 346), (540, 344), (300, 348), (660, 350), (210, 350), (760, 348))]
    house = lambda x, y, k=1.: ink(f'M{x},{y} v{-14 * k:.0f} h{20 * k:.0f} v{14 * k:.0f} Z M{x - 3},{y - 14 * k:.0f} L{x + 10 * k:.0f},{y - 24 * k:.0f} L{x + 20 * k + 3:.0f},{y - 14 * k:.0f} Z', 1.8, '#EAD8B0')
    o += [house(x, y) for x, y in ((156, 296), (184, 274), (214, 262), (344, 296), (684, 296), (712, 300), (812, 298), (838, 292))]
    o.append(ink('M756,300 V282 Q776,258 796,282 V300 Z M776,268 V256', 1.8, '#EAD8B0') + ink('M746,300 V256 L749,246 L752,256 V300 M800,300 V256 L803,246 L806,256 V300', 1.6, '#EAD8B0'))
    o.append(ink('M284,262 V166 H328 V262 Z', 2.2, '#EAD8B0') + ink('M278,166 V150 H334 V166 Z', 2.2, '#E2CB9A') + ink('M282,150 L306,98 L330,150 Z', 2.2, '#C98F5C') + ink('M306,98 V84 M284,196 H328 M284,228 H328', 1.8) + ''.join(ink(f'M{x},{y} v-9 q4,-6 8,0 v9 Z', 1.6, '#A98A55') for x, y in ((288, 164), (302, 164), (316, 164), (302, 218), (302, 188), (302, 252))))
    o.append(P('M' + ' L'.join('%.0f,%.0f' % glide1(k / 24) for k in range(25)), st=INK, w=2.4, extra='stroke-dasharray="2 9" stroke-linecap="round"'))
    wing = 'M0,-2 Q-16,-26 -46,-24 Q-38,-16 -36,-8 Q-28,-12 -24,-2 Q-16,-8 -12,2 Z'
    man = ink(wing, 2, '#F6EDD6') + f'<g transform="scale(-1,1)">{ink(wing, 2, "#F6EDD6")}</g>' + ink('M-5,-4 Q0,-8 5,-4 L4,16 L8,32 M-4,16 L-2,34 L-5,-4 M4,16 H-4', 2.2, '#C98F5C') + C(0, -13, 6, '#EAD8B0', 2, INK) + ink('M-7,-15 Q0,-26 7,-15 Z', 1.8, '#F6EDD6')
    o.append(f'<g class="fw-leg"><g class="fw-tilt">{man}</g></g>')
    o += [ink(f'M{x},{y} H{x + w}', 1.6, x='opacity=".35"') for x, y, w in ((150, 84, 110), (150, 98, 90), (560, 84, 270), (580, 98, 240))]
    return ''.join(o)


# ---------------------------------------------------------------- step 2: stop flapping
flap = lambda t: math.sin(2 * math.pi * t)


def two():
    o = [cloud(60, 90, 1), P('M0,396 C160,384 340,402 520,394 S860,388 1000,398 V440 H0 Z', 'url(#fwhill)', w=0)]
    wing = lambda s, c: f'<g class="fw-flap{"" if s > 0 else "b"}" style="transform-origin:{250 + 10 * s}px 226px">{P(f"M{250 + 8 * s},222 C{250 + 60 * s},176 {250 + 130 * s},176 {250 + 190 * s},206 Q{250 + 160 * s},214 {250 + 146 * s},238 Q{250 + 118 * s},222 {250 + 98 * s},244 Q{250 + 70 * s},226 {250 + 52 * s},246 Q{250 + 30 * s},234 {250 + 8 * s},240 Z", c, w=2.6, extra=ROUND)}{P(f"M{250 + 10 * s},226 C{250 + 60 * s},186 {250 + 130 * s},182 {250 + 184 * s},206 M{250 + 80 * s},194 L{250 + 98 * s},240 M{250 + 124 * s},188 L{250 + 146 * s},234", st=WOOD, w=3, extra=ROUND)}</g>'
    man = head(250, 262, 0, 1.6) + P('M246,262 L240,296 M254,262 L262,296', st=DARK, w=6, extra=ROUND)
    o.append(f'<g class="fw-hop">{wing(-1, "url(#fwcl)")}{wing(1, "url(#fwcl)")}{man}</g>')
    o.append(f'<g class="fw-x">{P("M414,70 L462,118 M462,70 L414,118", st=RED, w=10, extra=ROUND)}</g>')
    # the silver disc with the new idea
    cx, cy = 744, 214
    o += [C(cx, cy, 190, 'url(#fwsil)', 3), C(cx, cy, 176, 'none', 1.6, '#7D909D')]
    craft = (P('M-116,-44 Q-40,-74 96,-52 L92,-44 Q-30,-60 -112,-36 Z', 'url(#fwcl)', w=2.6) + P('M-40,-54 L-22,14 M44,-56 L30,14', st=WOOD, w=3.4) + P('M-66,14 H62 Q54,46 18,48 H-34 Q-58,42 -66,14 Z', 'url(#fwwood)', w=2.6) + head(6, 18, 1, 1.35)
             + P('M-64,20 L-128,8', st=WOOD, w=3.4) + P('M-124,8 L-164,-24 L-158,12 L-166,36 Z', ORANGE, w=2.4) + P('M-4,14 L-34,34', st=WOOD, w=4, extra=ROUND))
    o.append(f'<g class="fw-disc"><g transform="translate({cx},{cy + 12})">{craft}</g></g>' + f'<g class="fw-a">{arrow(cx + 2, cy - 58, cx + 2, cy - 126, GREEN, 11)}</g>' + f'<g class="fw-b">{arrow(cx + 72, cy + 38, cx + 158, cy + 38, BLUE, 11)}</g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 3: learning by gliding
HILL = lambda x: 150 + 236 * smooth((0, 0), (1, 1))(clamp((x - 90) / 700))
run3 = smooth((0, 0), (1, 1))


def path3(t):
    u = clamp(t / .9)
    x = 120 + 720 * u
    return x, HILL(x) - 62 - 74 * math.sin(math.pi * u)


sway = lambda t: 13 * math.sin(2 * math.pi * 3 * t) * clamp(t / .12) * clamp((.9 - t) / .12)


def glider():
    """The hang glider from the front quarter, going right: two curved wings, a tail and a pilot below. (0, 0) is where he holds it."""
    w = P('M-14,-20 C-50,-58 -110,-62 -146,-34 Q-104,-40 -84,-22 Q-52,-30 -14,-12 Z', '#E2D3AD', w=2.4) + ''.join(P(f'M-14,-18 Q{x},{y - 14} {x - 18},{y}', st=WOOD, w=2) for x, y in ((-48, -30), (-78, -30), (-100, -34)))
    near = P('M10,-20 C52,-66 126,-70 172,-34 Q124,-42 98,-20 Q56,-32 10,-10 Z', 'url(#fwcl)', w=2.6) + ''.join(P(f'M12,-16 Q{x},{y - 18} {x + 22},{y}', st=WOOD, w=2.2) for x, y in ((50, -28), (84, -28), (116, -32)))
    tail = P('M-6,-14 L-116,8', st=WOOD, w=3.4) + P('M-110,8 L-150,-26 L-146,12 Z', ORANGE, w=2.2) + P('M-104,8 L-156,14 L-140,24 Z', 'url(#fwcl)', w=2.2)
    man = f'<g class="fw-legs" style="transform-origin:0px 0px">{P("M-3,6 L-9,46 L-20,70 M4,6 L3,46 L-4,72", st=DARK, w=7, extra=ROUND)}{P("M-8,-6 H8 L6,24 H-7 Z", "#4F7C98", w=1.6)}</g>'
    return tail + w + man + near + P('M-18,-10 H20', st=WOOD, w=5, extra=ROUND) + C(2, -20, 8, '#E8B993', 1.6) + P('M-5,-23 Q2,-33 9,-23 Z', '#5B4024', w=1.2)


def three():
    o = [cloud(520, 80, 1.1), cloud(800, 120, .9), P('M560,440 C660,360 820,340 1000,330 V440 Z', '#BFD0C4', w=0)]
    o.append(P('M0,150 H90 ' + ' '.join(f'L{x},{HILL(x):.1f}' for x in range(90, 800, 20)) + ' L1000,388 V440 H0 Z', 'url(#fwhill)', w=2.4))
    o += [P(f'M{x},{HILL(x) + 12:.0f} l5,-9 l4,9 M{x + 9},{HILL(x) + 13:.0f} l5,-7', st='#6E8A66', w=2) for x in (150, 230, 320, 410, 520, 640, 740)] + [flow(f'M{x},{y} H{x - 120}', '#FFFFFF', w=4) for x, y in ((960, 196), (760, 60), (980, 280), (420, 50))]
    o += [head(30, 152, 2, 1.2), head(58, 152, 4, 1.2)]
    o.append(P('M' + ' L'.join('%.0f,%.0f' % path3(k / 40 * .9) for k in range(41)), st=N, w=2.4, extra='stroke-dasharray="3 9" stroke-linecap="round" opacity=".55"'))
    o.append(f'<g class="fw-gl"><g class="fw-bank"><g transform="scale(.82)">{glider()}</g></g></g>')
    # how he steers
    o.append(Q(690, 172, 292, 40, CARD, 10, 2.2))
    return ''.join(o)


# ---------------------------------------------------------------- step 4: the wind tunnel
aoa = smooth((0, 0), (.1, 0), (.45, 13), (.62, 13), (.72, 20), (.84, 20), (1, 0))
lift = lambda a: a / 13 if a <= 13 else 1 - .5 * clamp((a - 13) / 7)


def curved(c, h, w=3.4, f='none'):
    return P(f'M{-c / 2},0 Q{-c * .16:.0f},{-h * 2} {c / 2},0', f, w=w, extra=ROUND)


def four():
    o = [Q(0, 0, 1000, 440, '#E9E2D2', 0, 0), ''.join(P(f'M{x},0 V322', st='#D8CFBA', w=2) for x in range(60, 1000, 92)), Q(0, 322, 1000, 118, 'url(#fwtable)', 0, 2.4)]
    # the box, its front open; the fan blows from the left
    o += [Q(150, 92, 560, 196, 'url(#fwwood)', 6, 3), Q(168, 110, 524, 160, '#F4F6F2', 2, 2.4), P('M190,288 L176,322 M670,288 L684,322', st=DARK, w=9, extra=ROUND)]
    o += [P('M150,106 L96,72 V308 L150,274 Z', 'url(#axmetal)', w=2.6), Q(60, 184, 36, 14, 'url(#axmetal)', 3, 2), f'<g transform="translate(110,190)"><ellipse rx="11" ry="98" fill="{GREY}" fill-opacity=".3"></ellipse><g class="fw-ed">{P("M-3,-94 Q9,-50 0,0 Q-9,50 3,94 Q15,50 5,0 Q3,-50 -3,-94 Z", DARK, w=0)}</g></g>', C(110, 190, 9, STEEL, 2)]
    o.append(''.join(P(f'M{x},112 V268', st='#9FB0BA', w=2) for x in (186, 194, 202)))
    ys = (128, 146, 164, 214, 234, 252)
    o.append(''.join(flow(f'M210,{y} C330,{y} 370,{y + (-9 if y < 190 else 4)} 430,{y + (-12 if y < 190 else 6)} S560,{y + 4} 690,{y + 5}', BLUE, w=3.4) for y in ys))
    # the small wing on its balance
    o.append(P('M430,268 V206', st=DARK, w=5) + f'<g class="fw-rise"><g transform="translate(430,196)"><g class="fw-aoa">{curved(116, 13, 7)}{C(0, -8, 5, YELLOW, 2)}</g></g></g>')
    o.append('<g class="fw-lft" style="transform-origin:430px 176px">' + arrow(430, 176, 430, 114, GREEN, 9) + '</g>')
    # the dial under the box
    o.append(P('M430,288 V334', st=DARK, w=4) + P('M340,424 A90,90 0 0 1 520,424 Z', CARD, w=2.8) + ''.join(P(f'M{430 - 80 * math.cos(math.radians(a)):.1f},{424 - 80 * math.sin(math.radians(a)):.1f} L{430 - 68 * math.cos(math.radians(a)):.1f},{424 - 68 * math.sin(math.radians(a)):.1f}', w=2.4) for a in range(15, 180, 25)) + f'<g class="fw-needle" style="transform-origin:430px 424px">{P("M430,424 V356", st=RUST, w=5, extra=ROUND)}</g>' + C(430, 422, 8, DARK, 0))
    # the shelf with the other little wings
    o += [Q(744, 40, 240, 248, CARD, 12, 2.6)]
    shapes = ((92, 6), (92, 14), (92, 24), (60, 10), (120, 9), (74, 0), (108, 18), (50, 20))
    for i, (c, h) in enumerate(shapes):
        x, y = 806 + 116 * (i % 2), 116 + 46 * (i // 2)
        o.append(f'<g class="fw-pick{i if i in (1, 4) else ""}" transform="translate({x},{y})">{curved(min(c, 96), h, 5)}</g>')
        if i % 2:
            o.append(P(f'M760,{y + 12} H968', st=WOOD, w=5, extra=ROUND))
    return ''.join(o)


# ---------------------------------------------------------------- step 5 and 6: the two-winged aircraft
def bside(prop='fw-pr'):
    """From the side, nose right, about 300 long: (0, 0) between the wings. The elevator stands in front, the rudder behind."""
    o = [P('M-34,-46 L-142,-22 M-34,34 L-142,14 M40,34 L128,2 M40,-46 L128,-12 M34,40 L112,12', st=WOOD, w=3.4, extra=ROUND)]
    o.append(P('M-70,50 H72 Q104,48 124,22', st=WOOD, w=5, extra=ROUND) + P('M-34,38 V50 M10,38 V50 M44,38 V50', st=WOOD, w=3))
    o.append(f'<g class="fw-rud"><g>{P("M-140,-34 H-166 V24 H-140 Z", "url(#fwcl)", w=2.4)}{P("M-153,-34 V24", st=WOOD, w=1.8)}</g></g>')
    o.append(P('M-40,-50 V34 M-4,-54 V30 M38,-50 V34', st=WOOD, w=3.4) + P('M-40,-48 L38,32 M38,-48 L-40,32', st='#7D8F9A', w=1.2))
    o.append(P('M-26,8 H8 V32 H-26 Z', '#7D8F9A', w=2) + P('M-20,8 V0 M-11,8 V0 M-2,8 V0', st=DARK, w=4) + P('M-26,18 H-62', st=DARK, w=3))
    o.append(P('M-22,24 Q0,16 30,24 L34,30 H-26 Z', '#3C5364', w=1.6) + C(42, 22, 7, '#E8B993', 1.6) + P('M35,18 Q42,9 49,18 Z', DARK, w=1))
    for y in (-52, 34):
        o.append(P(f'M-54,{y + 5} Q10,{y - 13} 52,{y + 1} Q56,{y + 5} 50,{y + 6} Q8,{y - 4} -54,{y + 7} Z', 'url(#fwcl)', w=2.4))
    o.append(f'<g class="fw-el" style="transform-origin:130px -4px">{P("M108,-15 Q130,-23 152,-12 L150,-8 Q130,-17 108,-11 Z M108,5 Q130,-3 152,8 L150,12 Q130,3 108,9 Z", ORANGE, w=2)}{P("M118,-15 V4 M142,-15 V6", w=2)}</g>')
    o.append(f'<g transform="translate(-64,-10)"><ellipse rx="4" ry="50" fill="{GREY}" fill-opacity=".3"></ellipse><g class="{prop}">{P("M-2,-48 Q5,-26 0,0 Q-5,26 2,48 Q8,26 3,0 Q1,-26 -2,-48 Z", "#8A5F33", w=0)}</g></g>')
    return ''.join(o)


def brear():
    """From behind, half span 116."""
    o = [P(f'M{x},-30 V26', st=WOOD, w=3) for x in (-108, -72, -36, 36, 72, 108)] + [P(f'M{a},-28 L{a + 36},24 M{a + 36},-28 L{a},24', st='#7D8F9A', w=1) for a in (-108, -72, 36, 72)]
    mid = lambda y: P(f'M-66,{y} H66 V{y + 6} H-66 Z', 'url(#fwcl)', w=1.8)
    tip = lambda s, y: f'<g class="fw-tw{"R" if s > 0 else "L"}">{P(f"M{s * 66},{y} H{s * 116} V{y + 6} H{s * 66} Z", ORANGE, w=1.8)}</g>'
    o += [mid(-34) + mid(24)] + [tip(s, y) for s in (-1, 1) for y in (-34, 24)]
    o += [f'<g transform="translate({x},-4)"><circle r="27" fill="{GREY}" fill-opacity=".22" stroke="{GREY}" stroke-opacity=".5" stroke-width="1.4"></circle></g>' for x in (-42, 42)]
    o += [P('M-9,-22 V22 M9,-22 V22', st=CLOTH, w=6) + P('M-12,-24 V24 M12,-24 V24', w=1.6), Q(-20, 10, 40, 14, '#3C5364', 5, 1.6), P('M-30,30 V40 M30,30 V40 M-38,41 H-22 M22,41 H38', st=WOOD, w=3.4)]
    return ''.join(o)


def btop():
    """From above, nose up, half span 100."""
    return (P('M-14,-20 L-26,-92 M14,-20 L26,-92 M-12,16 L-8,84 M12,16 L8,84', st=WOOD, w=3) + P('M-100,-22 Q-104,0 -98,20 H98 Q104,0 100,-22 Z', 'url(#fwcl)', w=2.4) + ''.join(P(f'M{x},-21 V19', st='#C9B88F', w=1.4) for x in range(-84, 90, 14))
            + P('M-46,-110 Q0,-116 46,-110 L46,-88 Q0,-94 -46,-88 Z', 'url(#fwcl)', w=2.2) + f'<g class="fw-ru" style="transform-origin:0px 82px">{P("M-9,80 L-7,116 M9,80 L11,116", st=ORANGE, w=6, extra=ROUND)}</g>')


def five():
    o = []
    for i in range(3):
        o.append(Q(16 + 326 * i, 24, 316, 392, CARD, 16, 2.6))
    cy = 200
    o += [f'<g transform="translate(166,{cy})"><g class="fw-pi">{ax.turn_arrow(0, 0, 124, -118, -62)}<g transform="scale(.84)">{bside()}</g></g></g>', f'<g transform="translate(500,{cy})"><g class="fw-ro"><g transform="scale(1.16)">{brear()}</g></g>{ax.turn_arrow(0, 0, 108, -118, -62)}</g>', f'<g transform="translate(826,{cy + 20})"><g class="fw-ya">{btop()}</g>{ax.turn_arrow(0, 0, 134, -114, -66)}</g>']
    return ''.join(o)


K6 = 3.4


def liner(L):
    """An airliner from the side, L long, standing on y = 0, nose right, tail at x = 0."""
    k = L / 588
    return f'<g transform="scale({k:.4f}) translate(274,-94)">{ax.side()}</g>'


def six():
    o = [cloud(90, 70, 1.1), cloud(700, 56, 1), P('M0,214 H1000 V260 H0 Z', 'url(#fwsea)', w=0), P('M0,250 C140,226 260,250 420,238 S720,226 1000,246 V440 H0 Z', 'url(#fwsand)', w=0)]
    o += [P(f'M{x},{y} l4,-15 M{x + 4},{y} l9,-13 M{x + 2},{y} l-5,-12', st='#9A8B52', w=2) for x, y in ((40, 262), (930, 262), (120, 254), (860, 266))] + [flow(f'M{x},{y} H{x - 130}', '#FFFFFF', w=4) for x, y in ((980, 110), (720, 96), (330, 128), (960, 180), (250, 60))]
    o += [P('M60,256 H330', st=WOOD, w=6, extra=ROUND) + ''.join(P(f'M{x},256 V263', st=WOOD, w=4) for x in range(76, 330, 40))]
    o += [f'<g transform="translate(884,262)">{head(0, 0, 0, 1.5)}{P("M8,-14 L20,-34", st="#4F7C98", w=5, extra=ROUND)}</g>']
    o.append(f'<g class="fw-first"><g class="fw-bob6"><g transform="scale(.72)">{bside()}</g></g></g>')
    # to scale
    o += [Q(16, 284, 968, 146, CARD, 14, 2.6)]
    x0, y = 50, 404
    o += [P(f'M{x0},{y} H{x0 + 884}', st='#D5CDB8', w=10, extra=ROUND), f'<g class="fw-g2" style="transform-origin:{x0}px 0">{P(f"M{x0},{y} H{x0 + 260 * K6:.0f}", st=BLUE, w=10, extra=ROUND)}</g>', f'<g class="fw-g1" style="transform-origin:{x0}px 0">{P(f"M{x0},{y} H{x0 + 36.6 * K6:.0f}", st=ORANGE, w=12, extra=ROUND)}</g>']
    o.append(f'<g transform="translate({x0},{y - 9})">{liner(73 * K6)}</g>' + Q(310, 340, 16, 12, ORANGE, 3, 0) + Q(310, 368, 16, 12, BLUE, 3, 0))
    return ''.join(o)


STEPS = ((1633, '{{an.l.fw_old}}'), (1799, '1799'), (1893, '1893'), (1901, '1901'), (1902, '1902'), (1903, '1903'))
BAND, BCSS = strip(S, STEPS)


def svg():
    o = [sky(), defs()] + [f'<g class="fw-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, three, four, five, six))]
    L = [(500, 430, 'middle', 1, .5, 'story'),
         (250, 44, 'middle', 2, .4, 'flap'), (250, 426, 'middle', 2, .8, 'tired'), (744, 74, 'middle', 2, 1.4, 'lift'), (806, 322, 'middle', 2, 1.8, 'push'), (744, 428, 'middle', 2, 1, 'disc'),
         (980, 34, 'end', 3, .4, 'many'), (836, 198, 'middle', 3, 1.2, 'body'), (980, 428, 'end', 3, 2, 'far'),
         (440, 80, 'middle', 4, .4, 'box'), (30, 34, 'start', 4, .8, 'fan'), (864, 74, 'middle', 4, 1.2, 'small'), (534, 408, 'start', 4, 1.8, 'dial'),
         (174, 62, 'middle', 5, .4, 'pitch'), (174, 384, 'middle', 5, .6, 'elev'), (500, 62, 'middle', 5, 1, 'roll'), (500, 384, 'middle', 5, 1.2, 'warp'), (826, 62, 'middle', 5, 1.6, 'yaw'), (826, 384, 'middle', 5, 1.8, 'rud'),
         (20, 34, 'start', 6, .4, 'day'), (980, 34, 'end', 6, .8, 'wind'), (310, 324, 'start', 6, 1.2, 'now'), (334, 352, 'start', 6, 1.6, 'one'), (334, 380, 'start', 6, 2, 'four')]
    o.append(labels('fw', L, {k: 'sm' for k in ('elev', 'warp', 'rud', 'dial', 'now', 'tired')}))
    o.append(BAND)
    return wrap_svg(''.join(o), STRIP_H)


def gl(t):
    x, y = path3(t)
    x2, y2 = path3(min(t + .02, .9))
    a = math.degrees(math.atan2(y2 - y, max(1, x2 - x))) * .6 if t < .88 else 0
    return f'transform:translate({x:.1f}px,{y:.1f}px) rotate({a:.1f}deg);opacity:{clamp(t / .03) * clamp((1 - t) / .04):.2f}'


def first(t):
    u = clamp((t - .08) / .8)
    x = 170 + 560 * u ** 1.35
    y = 218 - 62 * math.sin(math.pi * clamp((u - .28) / .72)) ** 1.1 + 8 * clamp((u - .3) / .7)
    a = -5 * math.sin(2 * math.pi * clamp((u - .28) / .72))
    return f'transform:translate({x:.1f}px,{y:.1f}px) rotate({a:.1f}deg);opacity:{clamp(t / .04) * clamp((1 - t) / .04):.2f}'


wob = lambda n, a: loop(n, lambda t: f'transform:rotate({a * math.sin(2 * math.pi * t):.2f}deg)', .2, 6, 24)
CSS = ''.join([
    step_css(S, 6), BCSS, ''.join(show_css(S, f'fw-s{k}', [k]) for k in range(1, 7)),
    f'{S} .fw-flow{{stroke-dasharray:16 12;animation:fw-run .9s linear infinite}}@keyframes fw-run{{to{{stroke-dashoffset:-56}}}}',
    ''.join(f'{S} .{c}{{animation:fw-ed .5s linear infinite}}' for c in ('fw-ed', 'fw-pr')) + '@keyframes fw-ed{' + ''.join(f'{i * 10}%{{transform:scaleY({math.cos(2 * math.pi * i / 10):.3f})}}' for i in range(11)) + '}',
    loop('fw-leg', lambda t: 'transform:translate(%.1fpx,%.1fpx);opacity:%.2f' % (*glide1(clamp(t / .9)), clamp(t / .04) * clamp((1 - t) / .05)), .4, 12, 40), f'{S} .fw-tilt{{animation:fw-tilt 2.4s ease-in-out infinite alternate}}@keyframes fw-tilt{{from{{transform:rotate(2deg)}}to{{transform:rotate(16deg)}}}}',
    loop('fw-flap', lambda t: f'transform:rotate({22 * flap(t) + 6:.1f}deg)', 0, 1.1, 16), loop('fw-flapb', lambda t: f'transform:rotate({-22 * flap(t) - 6:.1f}deg)', 0, 1.1, 16), loop('fw-hop', lambda t: f'transform:translateY({96 - 16 * max(0, flap(t - .12)):.1f}px)', 0, 1.1, 16),
    f'{S} .fw-a{{animation:fw-a 1.6s ease-in-out infinite alternate}}@keyframes fw-a{{from{{transform:translateY(5px)}}to{{transform:translateY(-5px)}}}}{S} .fw-b{{animation:fw-b 1.6s ease-in-out infinite alternate}}@keyframes fw-b{{from{{transform:translateX(-5px)}}to{{transform:translateX(5px)}}}}',
    loop('fw-gl', gl, .42, 12, 80), loop('fw-legs', lambda t: f'transform:rotate({2.1 * sway(t):.1f}deg)', .42, 12, 80), loop('fw-bank', lambda t: f'transform:rotate({.55 * sway(t - .02):.1f}deg)', .42, 12, 80),
    loop('fw-aoa', lambda t: f'transform:rotate({-aoa(t):.1f}deg)', .5, 11, 60), loop('fw-lft', lambda t: f'transform:scaleY({max(.01, .2 + .8 * lift(aoa(t))):.3f})', .5, 11, 60), loop('fw-needle', lambda t: f'transform:rotate({-58 + 112 * lift(aoa(t)):.1f}deg)', .5, 11, 60),
    wob('fw-pi', 8), wob('fw-ro', 11), wob('fw-ya', 10), loop('fw-el', lambda t: f'transform:rotate({-16 * math.cos(2 * math.pi * t):.1f}deg)', .02, 6, 24), loop('fw-ru', lambda t: f'transform:rotate({-20 * math.cos(2 * math.pi * t):.1f}deg)', .02, 6, 24),
    loop('fw-twR', lambda t: f'transform:translateY({5 * math.cos(2 * math.pi * t):.1f}px)', .02, 6, 24), loop('fw-twL', lambda t: f'transform:translateY({-5 * math.cos(2 * math.pi * t):.1f}px)', .02, 6, 24),
    loop('fw-first', first, .62, 12, 70), f'{S} .fw-bob6{{animation:fw-bob6 1.7s ease-in-out infinite alternate}}@keyframes fw-bob6{{from{{transform:translateY(-3px)}}to{{transform:translateY(3px)}}}}',
    loop('fw-g1', lambda t: f'transform:scaleX({max(.001, clamp((t - .16) / .5)):.3f})', .8, 12, 40), loop('fw-g2', lambda t: f'transform:scaleX({max(.001, clamp((t - .3) / .56)):.3f})', .9, 12, 40),
])

ENTRY = """{ id: 'firstwings', cls: 'an-firstwings', ms: 11000, words: ['wind-tunnel', 'biplane', 'wing-warping', 'control-surfaces', 'roll-pitch-yaw'], title: t('The first wings'), steps: [
      [t('Dreams and legends'), t('People long tried to copy birds. In Istanbul they still tell of Hezârfen Ahmed Çelebi, who is said to have glided from the Galata Tower in the 1600s. Only one old book tells the story, so nobody knows how much of it is true.')],
      [t('Stop flapping'), t('In 1799 George Cayley drew a new idea on a small silver disc. A machine need not flap like a bird: a fixed wing can lift it, and something else can push it. Aeroplanes still work that way.')],
      [t('Learning by gliding'), t('From 1891 Otto Lilienthal made about 2,000 flights in gliders he built himself. He steered by moving his body. In 1896 his glider stalled and he fell to his death. What he had written down helped those who came after him.')],
      [t('Measuring instead of guessing'), t('The gliders of the brothers Orville and Wilbur Wright lifted much less than they had calculated. So in 1901 they built a wind tunnel and tested up to 200 small wings in it. Now they knew which shapes worked.')],
      [t('The missing piece: control'), t('Others mostly looked for stronger engines. The Wright brothers first learned to steer: nose up and down, wings left and right, nose left and right. Aeroplanes are still steered in these three ways.')],
      [t('17 December 1903'), t('Into a strong headwind Orville Wright flew 37 metres in 12 seconds. It was the first controlled flight of an aeroplane with an engine and a pilot. Many airliners are longer than that. Later that day Wilbur flew 260 metres.')]] },"""

LABELS = ("fw_old: t('1600s'), fw_story: t('A story from an old book'), fw_flap: t('Flapping like a bird'), fw_tired: t('Too heavy, too tiring'), fw_lift: t('The wing lifts'), fw_push: t('This pushes'), fw_disc: t('Two jobs, two parts'), "
          "fw_many: t('About 2,000 flights'), fw_body: t('He steers with his body'), fw_far: t('Up to 250 metres'), "
          "fw_box: t('A small wing in the wind'), fw_fan: t('This makes the wind'), fw_small: t('Up to 200 shapes'), fw_dial: t('This shows the lift'), "
          "fw_pitch: t('Nose up and down'), fw_elev: t('the elevator, in front'), fw_roll: t('Wings left and right'), fw_warp: t('the wing tips twist'), fw_yaw: t('Nose left and right'), fw_rud: t('the rudder, at the back'), "
          "fw_day: t('17 December 1903'), fw_wind: t('Strong headwind'), fw_now: t('An airliner of today: 73 m'), fw_one: t('First flight: 37 m'), fw_four: t('Fourth flight: 260 m')")

TERMS = [
    ('wind-tunnel', 'Wings and controls', 'Wind tunnel', 'A tube with a fan that blows air over a model, so people can measure lift and drag without flying.', None, ['wind tunnel', 'wind tunnels']),
    ('biplane', 'Size and speed', 'Biplane', 'An aeroplane with two wings, one above the other. Struts and wires between them make them light and stiff.', None, ['biplane', 'biplanes']),
    ('wing-warping', 'Wings and controls', 'Wing warping', 'Steering by twisting the tips of a flexible wing. Later aircraft use ailerons instead.', None, ['wing warping']),
]

DEEP = r"""{
      eqs: [
        ['L = ½ ρ v² S C_L', t('Lift'), t('L equals one half rho v squared S C L'),
          t('The lift grows with the square of the airspeed. The lift coefficient tells how well the shape and the angle of the wing work.')],
        ['v = v_g + v_w', t('Airspeed with a headwind'), t('v equals v g plus v w'),
          t('The wing only feels the air. A headwind is added to the speed over the ground.')],
        ['C_L = W / (½ ρ v² S)', t('Lift coefficient needed'), t('C L equals W divided by one half rho v squared S'),
          t('In level flight the lift equals the weight. A simple wing reaches about 1.5 before it stalls.')]],
      sym: [['L', t('Lift'), 'N'], ['W', t('Weight: mass times 9.81'), 'N'], ['ρ', t('Air density'), 'kg/m³'], ['v', t('Airspeed'), 'm/s'], ['v_g', t('Speed over the ground'), 'm/s'], ['v_w', t('Headwind'), 'm/s'], ['S', t('Wing area'), 'm²'], ['C_L', t('Lift coefficient'), '–']],
      words: t('For their calculations the Wright brothers had used old tables. Their glider of 1901 made only a third of the lift they expected. In the wind tunnel they found that long, narrow wings lift better than short, wide ones. They also found that more angle gives more lift only up to a point. After that the wing stalls.'),
      exH: t('Worked example: 17 December 1903'),
      ex: [t('With its pilot the aircraft weighed about 340 kg, or 3,340 N. Its two wings together measured about 47 m².'),
        t('The first flight covered 36.6 m in 12 s. That is only 3 m/s over the ground.'),
        t('But the wind blew at 27 miles an hour, which is 12 m/s. The wings met the air at about 15 m/s.'),
        t('In cold air of 1.27 kg/m³ the wings then needed a lift coefficient of 3,340 ÷ (½ × 1.27 × 15² × 47) = 0.5. That is easy for a curved wing.'),
        t('At 3 m/s without wind they would have needed 12. No wing can do that.')],
      calc: { note: t('Level flight in cold air near the ground, 1.27 kg/m³.'),
        inputs: [{ k: 'm', label: t('Mass with the pilot'), min: 60, max: 1000, step: 10, val: 340, unit: 'kg' },
          { k: 's', label: t('Wing area'), min: 8, max: 60, step: 1, val: 47, unit: 'm²' },
          { k: 'g', label: t('Speed over the ground'), min: 1, max: 30, step: 1, val: 3, unit: 'm/s' },
          { k: 'w', label: t('Headwind'), min: 0, max: 20, step: 1, val: 12, unit: 'm/s' }],
        run: (x, U) => { const v = x.g + x.w, c = U.P.needcl(x.m, x.s, v, 1.27);
          return { rows: [[t('Airspeed'), U.nf(v) + ' m/s'], [t('Lift coefficient needed'), U.nf(c, 2)]],
            say: c > 1.5 ? t('Too slow: no simple wing can lift that much.') : t('Fast enough: the wing can carry the weight.') }; } },
      src: [[t('US National Park Service: The first flight'), 'https://www.nps.gov/wrbr/learn/historyculture/thefirstflight.htm', t('distances, times and wind')],
        [t('NASA Glenn: 1901 wind tunnel tests'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/1901-wind-tunnel-tests/', t('why the brothers built a tunnel, and what they found')],
        [t('NASA: Control of the 1902 glider'), 'https://www.nasa.gov/aeronautics/aeronautics-stem/bga/aircraft-control-1902-glider/', t('elevator, wing warping and rudder')]] }"""

QUIZ = r"""[
  [t('What was George Cayley’s new idea?'), t('A fixed wing lifts, and something else pushes.'),
   [t('Wings must flap like a bird’s.'), t('Hot air must lift the machine.'), t('A machine can fly without wings.')],
   t('Two jobs, two parts. Aeroplanes still work that way.'), 2],
  [t('How did Otto Lilienthal steer his gliders?'), t('By moving his body.'),
   [t('With a steering wheel.'), t('With an engine.'), t('He couldn’t steer at all.')],
   t('He hung below the wings, so moving his body moved the centre of gravity.'), 3],
  [t('Why did the Wright brothers build a wind tunnel?'), t('Their gliders lifted less than they had calculated.'),
   [t('To cool their engine.'), t('To dry the cloth on the wings.'), t('To make wind for the take-off.')],
   t('In the tunnel they could measure small wings one after another.'), 4],
  [t('What did the Wright brothers learn before they added an engine?'), t('How to steer.'),
   [t('How to flap the wings.'), t('How to fly very high.'), t('How to land on water.')],
   t('They practised with gliders that they could steer in three ways.'), 5],
  [t('Why did a headwind help on 17 December 1903?'), t('More air flowed over the wings.'),
   [t('It pushed the aircraft from behind.'), t('It made the aircraft lighter.'), t('It turned the propellers.')],
   t('The wing only feels the air. The headwind is added to the speed over the ground.'), 6]]"""

if __name__ == '__main__':
    install('firstwings', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
