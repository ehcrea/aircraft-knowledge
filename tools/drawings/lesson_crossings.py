"""How it works: across the oceans (an-crossings). The first airline (step 1), over the Atlantic (2), an aircraft built in a
workshop (3), three women pilots (4), metal instead of wood and cloth (5) and flying above the weather (6).

    python3 tools/drawings/lesson_crossings.py

The map of step 2 is drawn from latitudes and longitudes with distances true from its middle (50° N, 37° W), 0.137 units
for a kilometre; the two routes are great circles. The aircraft are our own simple drawings.
"""
import math

import lesson_axes as ax
from lesson_balloon import head, house
from lesson_firstwings import bside
from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lessonkit import (N, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, GREY, STRIP_H, sky, cloud, labels, step_css, show_css, strip, wrap_svg, install)

S = '.an.an-crossings'
CARD, STEEL, DARK, CLOTH, WOOD = '#FFFDF8', '#B9C6CE', '#2A3F4E', '#F3EAD3', '#B08350'
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
wind = lambda x, y, w=110: f'<path class="cr-flow" d="M{x},{y} H{x - w}" stroke="#FFFFFF" stroke-width="4" fill="none" stroke-linecap="round"></path>'


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    return (ax.defs() + '<defs>' + lin('fwcl', 1, (0, '#FFFBEF'), (1, '#D9CBA8')) + lin('crsea', 1, (0, '#9CC0D2'), (1, '#6596B2')) + lin('crmap', 1, (0, '#A9C8D8'), (1, '#8DB4C8')) + lin('crwood', 1, (0, '#D9AE78'), (.4, '#B98A55'), (1, '#8A5F33'))
            + lin('crcloth', 1, (0, '#FFFBEF'), (.5, '#F0E5CA'), (1, '#C9B98F')) + lin('crmetal', 1, (0, '#F7FAFB'), (.35, '#DCE4E8'), (.7, '#AEBCC5'), (1, '#7D8F9A')) + lin('crred', 1, (0, '#E27B5C'), (.5, '#C2412F'), (1, '#8C2B20')) + lin('crfuel', 1, (0, '#F3CB66'), (1, '#D29A2C'))
            + lin('crhill', 1, (0, '#A9BD98'), (1, '#86A17C')) + lin('crstorm', 1, (0, '#6F8494'), (1, '#93A5B1')) + lin('crhigh', 1, (0, '#5E93BC'), (1, '#CFE2EC')) + '</defs>')


def propeller(x, y, r, c='#8A5F33'):
    return f'<g transform="translate({x},{y})"><ellipse rx="4" ry="{r}" fill="{GREY}" fill-opacity=".3"></ellipse><g class="cr-ed">{P(f"M-2,{-r} Q5,{-r * .5:.0f} 0,0 Q-5,{r * .5:.0f} 2,{r} Q8,{r * .5:.0f} 3,0 Q1,{-r * .5:.0f} -2,{-r} Z", c, w=0)}</g></g>'


def mono(fill, cut=False, pilot=1):
    """A high-winged aircraft from the side, nose right, about 260 long; (0, 0) in the middle of the body. cut: open, to show the tanks."""
    o = [P('M34,30 L46,64 M66,28 L50,64 M-112,20 L-118,36', st=DARK, w=4, extra=ROUND), C(48, 66, 14, DARK, 2), C(48, 66, 6, STEEL, 1.4), C(-119, 38, 4, DARK, 0)]
    o.append(P('M-128,-6 L-150,-50 Q-138,-60 -122,-50 L-92,-10 Z', fill, w=2.4) + P('M-126,-52 L-104,-10', w=1.6))
    body = 'M-138,-2 Q-60,-22 20,-26 H84 Q104,-24 112,-6 Q112,18 94,26 H20 Q-50,22 -138,8 Z'
    o.append(P(body, fill, w=2.8))
    if cut:
        o.append(P('M-96,-5 Q-50,-16 20,-20 H76 V20 H20 Q-40,17 -96,8 Z', '#FFFDF8', w=1.8) + Q(-28, -14, 42, 31, 'url(#crfuel)', 6, 2) + Q(17, -18, 34, 36, 'url(#crfuel)', 6, 2) + Q(54, -16, 20, 32, 'url(#crfuel)', 5, 2) + f'<g transform="translate(-56,14) scale(.95)">{head(0, 0, pilot, 1)}</g>' + P('M-68,16 H-44', w=3))
    else:
        o.append(P('M22,-24 H66 L78,-6 H18 Z', '#8FB9CE', w=2) + P('M44,-24 V-6', w=1.6) + head(40, -5, pilot, .72))
    o.append(P('M112,-14 Q124,-8 124,0 Q124,8 112,12 Z', DARK, w=1.6) + P('M84,-26 V26', w=1.6))
    o.append(P('M-34,-30 Q10,-46 66,-36 Q72,-32 66,-28 Q10,-30 -34,-26 Z', fill, w=2.4) + P('M26,-30 L36,14', st=WOOD, w=3.4))
    o.append(P('M-150,-2 L-108,-8 V-2 L-150,4 Z', fill, w=2) + propeller(127, 0, 38))
    return ''.join(o)


# ---------------------------------------------------------------- step 1: one passenger across the bay
def boat():
    """A small flying boat with two wings: an open boat with two seats side by side, the propeller pushing behind."""
    o = [P('M-30,-6 L-122,-30 M-30,-50 L-122,-34', st=WOOD, w=3.4), P('M-118,-60 H-140 V-6 H-120 Z', 'url(#crcloth)', w=2.2) + P('M-130,-32 L-96,-36 V-30 L-130,-26 Z', 'url(#crcloth)', w=1.8)]
    o.append(P('M-34,-62 V-8 M2,-64 V-10 M34,-60 V-8', st=WOOD, w=3.4) + P('M-34,-60 L34,-12 M34,-60 L-34,-12', st='#7D8F9A', w=1.2) + Q(-26, -44, 34, 16, DARK, 4, 1.6) + propeller(-32, -36, 24))
    o.append(head(36, -2, 0, 1.) + head(58, -1, 2, 1.) + P('M-70,-8 H88 Q104,-6 112,4 Q92,22 44,24 H8 L2,16 H-54 Z', 'url(#crwood)', w=2.6) + P('M-54,4 H100', st='#8A5F33', w=1.8))
    o += [P(f'M-50,{y + 6} Q6,{y - 9} 48,{y + 1} Q52,{y + 5} 46,{y + 6} Q6,{y - 1} -50,{y + 8} Z', 'url(#crcloth)', w=2.2) for y in (-66, -14)]
    return ''.join(o)


def town(x, seed):
    cs = ('#E3C9A2', '#D9B48C', '#C98F6A', '#E9DCC0', '#B9C4BE')
    o, k = [], 0
    for i in range(4):
        w, h = 34 + 9 * ((i * 3 + seed) % 3), 34 + 12 * ((i * 2 + seed) % 3)
        o.append(P(f'M{x + k},300 V{300 - h} L{x + k + w / 2},{300 - h - 18} L{x + k + w},{300 - h} V300 Z', cs[(i + seed) % 5], w=2) + Q(x + k + w / 2 - 5, 300 - h + 8, 10, 12, '#5E7E92', 1, 1.2))
        k += w + 3
    return ''.join(o)


fly1 = lambda t: (150 + 690 * clamp((t - .04) / .86), 300 - 78 * smooth((0, 0), (.24, 0), (.42, 1), (.66, 1), (.84, 0), (1, 0))(t))


def one():
    o = [cloud(260, 70, 1.1), cloud(700, 50, .9), P('M0,282 C120,268 200,276 236,300 H0 Z M1000,276 C900,264 800,276 768,300 H1000 Z', 'url(#crhill)', w=0), town(14, 0), town(824, 2), Q(0, 298, 1000, 142, 'url(#crsea)', 0, 0), P('M0,298 H1000', st='#4C7D98', w=2)]
    o.append(''.join(P(f'M{x},{y} q10,-7 20,0 q10,7 20,0', st='#CFE2EC', w=2.4, extra='opacity=".7"') for x, y in ((90, 350), (240, 392), (330, 338), (470, 384), (560, 346), (700, 398), (790, 350), (900, 386))))
    pier = lambda x, w: P(f'M{x},318 H{x + w}', st=WOOD, w=8) + ''.join(P(f'M{x + i},318 V344', st='#8A5F33', w=5) for i in range(8, w, 26))
    o += [pier(0, 88), pier(912, 88), head(40, 314, 3, 1.1), head(62, 314, 4, 1.1), head(944, 314, 1, 1.1), head(966, 314, 5, 1.1)]
    o.append(P('M' + ' L'.join('%.0f,%.0f' % (x, y - 20) for x, y in (fly1(k / 50) for k in range(51))), st=N, w=2.2, extra='stroke-dasharray="3 9" stroke-linecap="round" opacity=".5"'))
    o.append(f'<g class="cr-boat"><g class="cr-spray">{P("M-66,24 Q-104,4 -130,20 Q-104,16 -84,30 Z M-40,26 Q-80,14 -112,34 Q-78,26 -40,32 Z", "#FFFFFF", w=0)}</g><g class="cr-nose">{boat()}</g></g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 2: the map
K, LAT0, LON0 = .137, 50., -37.


def m(lon, lat):
    """Longitude and latitude to the drawing: true distance and direction from the middle of the map."""
    a, b, d = math.radians(LAT0), math.radians(lat), math.radians(lon - LON0)
    c = math.acos(math.sin(a) * math.sin(b) + math.cos(a) * math.cos(b) * math.cos(d))
    k = 1 if c < 1e-9 else c / math.sin(c)
    return 500 + 6371 * K * k * math.cos(b) * math.sin(d), 212 - 6371 * K * k * (math.cos(a) * math.sin(b) - math.sin(a) * math.cos(b) * math.cos(d))


def circle(a, b, n=40):
    v = lambda p: (math.cos(math.radians(p[1])) * math.cos(math.radians(p[0])), math.cos(math.radians(p[1])) * math.sin(math.radians(p[0])), math.sin(math.radians(p[1])))
    A, B = v(a), v(b)
    w = math.acos(sum(i * j for i, j in zip(A, B)))
    out = []
    for i in range(n + 1):
        f = i / n
        s, t = math.sin((1 - f) * w) / math.sin(w), math.sin(f * w) / math.sin(w)
        x, y, z = (s * i + t * j for i, j in zip(A, B))
        out.append(m(math.degrees(math.atan2(y, x)), math.degrees(math.asin(z))))
    return out, w * 6371


LANDS = [
    [(-84, 28), (-81, 31), (-76, 35), (-75.5, 37.5), (-74, 40.5), (-72, 41), (-70, 41.8), (-70.7, 43), (-67, 44.7), (-64.8, 45.4), (-66, 43.7), (-63.5, 44.5), (-61, 45.3), (-60, 46.2), (-61, 46.9), (-64, 46.3), (-65, 48), (-64.3, 49), (-67, 49.2), (-66, 50.2), (-60, 50.3), (-57, 51.5), (-55.7, 52.6), (-58, 54.8), (-61.5, 57), (-64.5, 60.3), (-70, 61), (-78, 62.5), (-100, 60), (-100, 28)],
    [(-59.3, 47.7), (-55.8, 46.9), (-53.3, 46.7), (-52.7, 47.6), (-53.5, 48.6), (-55.5, 49.5), (-55.5, 51.5), (-57, 51), (-58.3, 49)],
    [(-56, 74), (-54, 68), (-51.5, 63), (-48, 60.9), (-44, 59.9), (-42.5, 61.5), (-40, 65), (-30, 68), (-22, 70.5), (-20, 74)],
    [(-22.5, 64), (-19, 63.4), (-14, 64.5), (-15, 66.2), (-20, 66), (-24, 65.6)],
    [(-10, 51.6), (-6.3, 52.2), (-6, 54), (-5.6, 54.7), (-7.5, 55.3), (-8.5, 54.4), (-10, 54.2), (-9.5, 53.2), (-10.3, 52.2)],
    [(-5.6, 50.1), (-3.5, 50.4), (1.3, 51.2), (.5, 51.5), (1.7, 52.6), (.2, 53), (-1.5, 55), (-3, 56), (-2, 57.6), (-4, 57.6), (-3, 58.6), (-5, 58.6), (-6, 56.6), (-5, 55.3), (-3, 54.9), (-3.2, 53.4), (-4.5, 53.2), (-4.2, 52.3), (-5.2, 51.8), (-3, 51.4)],
    [(-6, 35), (-9.2, 37), (-9.4, 38.8), (-8.8, 41), (-9.2, 43), (-7.7, 43.8), (-1.8, 43.4), (-1.2, 45), (-2.2, 47), (-4.7, 48), (-4.6, 48.6), (-1.6, 48.7), (-1.8, 49.7), (.2, 49.7), (1.6, 50.6), (4, 51.6), (4.8, 53), (8, 53.7), (8.2, 56), (10, 57.6), (24, 60), (30, 34)],
]
NYC, PAR, NFL, IRL = (-73.6, 40.7), (2.4, 48.9), (-52.7, 47.6), (-10, 53.45)
LONG, KM27 = circle(NYC, PAR)
SHORT, KM19 = circle(NFL, IRL)


def at(route, f):
    i = min(len(route) - 2, int(f * (len(route) - 1)))
    u = f * (len(route) - 1) - i
    (x, y), (x2, y2) = route[i], route[i + 1]
    return x + u * (x2 - x), y + u * (y2 - y), math.degrees(math.atan2(y2 - y, x2 - x))


TOP = 'M20,0 Q18,-4 8,-4 L-2,-4 L-1,-22 H-9 L-10,-3 L-22,-2 L-22,-9 H-27 V9 H-22 V2 L-10,3 L-9,22 H-1 L-2,4 L8,4 Q18,4 20,0 Z'


def two():
    o = [Q(0, 0, 1000, 440, 'url(#crmap)', 0, 0)]
    o.append(''.join(P('M' + ' L'.join('%.1f,%.1f' % m(lon, lat) for lat in range(28, 78, 3)), st='#C7DCE6', w=1.4) for lon in range(-90, 21, 10)) + ''.join(P('M' + ' L'.join('%.1f,%.1f' % m(lon, lat) for lon in range(-94, 26, 4)), st='#C7DCE6', w=1.4) for lat in (30, 40, 50, 60, 70)))
    o += [P('M' + ' L'.join('%.1f,%.1f' % m(*p) for p in l) + ' Z', '#E6DCC0', w=2, extra='stroke-linejoin="round"') for l in LANDS]
    path = lambda r: 'M' + ' L'.join('%.1f,%.1f' % p for p in r)
    o += [P(path(LONG), st=RUST, w=4, extra='stroke-dasharray="2 10" stroke-linecap="round"'), P(path(SHORT), st=BLUE, w=4, extra='stroke-dasharray="2 10" stroke-linecap="round"')]
    o += [C(*(round(v, 1) for v in m(*p)), 7, c, 2.2) for p, c in ((NYC, RUST), (PAR, RUST), (NFL, BLUE), (IRL, BLUE))]
    o += [f'<g class="cr-r{k}">{P(TOP, c, w=2)}</g>' for k, c in ((1, '#7FB0D0'), (2, '#F3EAD3'))]
    # the inset: an aircraft full of fuel
    o += [Q(352, 286, 390, 146, CARD, 14, 2.6), f'<g transform="translate(566,360) scale(.86)">{mono("url(#crmetal)", True, 2)}</g>']
    return ''.join(o)


# ---------------------------------------------------------------- step 4: three women pilots
def pilots():
    o = [cloud(180, 330, 1.2), cloud(520, 360, 1.3), cloud(860, 330, 1.1)]
    for i, (x, c) in enumerate(((172, '#DCE9EF'), (500, '#E9E2D2'), (828, '#DDE7DB'))):
        o.append(Q(x - 156, 26, 312, 388, c, 16, 2.6) + P(f'M{x - 155},330 Q{x - 60},300 {x + 20},318 T{x + 155},306 V398 Q{x + 155},413 {x + 140},413 H{x - 140} Q{x - 155},413 {x - 155},398 Z', 'url(#crhill)' if i != 1 else 'url(#crsea)', w=0))
    fly = lambda x, y, k, g, i: f'<g transform="translate({x},{y}) scale({k})"><g class="cr-hov{i}">{g}</g></g>'
    o += [fly(176, 208, .84, bside('cr-ed'), 1), fly(502, 214, .92, mono('url(#crred)', pilot=2), 2), fly(828, 214, .9, biplane('url(#crcloth)'), 3)]
    return ''.join(o)


def biplane(fill, k=''):
    """A training aircraft with two wings and an open cockpit, nose right."""
    o = [P('M34,24 L46,56 M64,22 L50,56', st=DARK, w=4, extra=ROUND), C(48, 58, 13, DARK, 2), C(48, 58, 5, STEEL, 1.4), P('M-112,-4 L-134,-42 Q-122,-52 -108,-42 L-82,-10 Z', ORANGE, w=2.4)]
    o += [head(-14, -10, 1, .95) + P('M-26,-12 L-2,-14', w=0)]
    o.append(P('M-122,-6 Q-40,-20 30,-20 H76 Q92,-16 96,-2 Q94,14 78,20 H20 Q-50,18 -122,4 Z', fill, w=2.8) + P('M72,-20 V20', w=1.6) + P('M2,-19 L10,-32 L14,-19 Z', '#8FB9CE', w=1.6))
    o.append(P('M8,-50 L2,16 M56,-52 L50,18', st=WOOD, w=3.4) + P('M8,-48 L50,16 M56,-50 L4,14', st='#7D8F9A', w=1.2))
    o += [P(f'M{x},{y + 5} Q{x + 44},{y - 9} {x + 78},{y} Q{x + 83},{y + 4} {x + 76},{y + 6} Q{x + 40},{y - 1} {x},{y + 7} Z', fill, w=2.2) for x, y in ((-8, -58), (-14, 12))]
    return ''.join(o) + P('M-134,-4 L-96,-8 V-3 L-134,2 Z', fill, w=2) + propeller(99, 0, 34)


# ---------------------------------------------------------------- step 3: a workshop
def workshop():
    o = [Q(0, 0, 1000, 440, '#B59C79', 0, 0), ''.join(P(f'M{x},0 V340', st='#A28963', w=2) for x in range(40, 1000, 62)), P('M0,340 H1000 V440 H0 Z', '#A98558', w=2.4), ''.join(P(f'M{x},340 L{x + (x - 500) * .24:.0f},440', st='#94724A', w=1.8) for x in range(20, 1000, 80))]
    # the open door with the sea, and roof beams
    o += [Q(706, 116, 262, 224, '#DCEBF2', 0, 3), Q(708, 236, 258, 54, 'url(#crsea)', 0, 0), P('M708,290 H966 V338 H708 Z', '#D9CBA0', w=0), P('M748,236 q0,-26 8,-34 q14,12 16,34 Z M756,236 V198', '#FFFFFF', w=1.6), P('M740,238 h42 l-7,10 h-28 Z', '#8A5F33', w=1.6), cloud(860, 160, .7), P('M706,116 H968 V340 M706,116 V340', st='#7A5630', w=9), P('M0,66 H1000 M210,0 V66 M500,0 V66 M790,0 V66', st='#8A6238', w=15), P('M210,66 L262,14 M500,66 L552,14 M790,66 L842,14', st='#8A6238', w=9)]
    # planks and tools on the wall
    o += [''.join(P(f'M{26 + 13 * i},340 L{42 + 13 * i},{118 + 9 * (i % 3)}', st=c, w=9, extra=ROUND) for i, c in enumerate(('#E9C48F', '#D9AE78', '#F0D09E', '#D9AE78'))), P('M120,112 H214', st='#7A5630', w=5), P('M134,112 V150 M126,150 H142 V160 H126 Z', STEEL, w=2), P('M160,114 L176,116 L172,164 L164,164 Z', STEEL, w=1.8), P('M196,112 V138 M188,138 h16 l-4,22 h-8 Z', STEEL, w=2)]
    # the aircraft: front finished, back a frame of wood
    cx, cy = 420, 244
    f = [P('M232,340 L252,268 L272,340 M556,340 L574,272 L592,340 M240,312 H264 M564,312 H584', st='#7A5630', w=8, extra=ROUND)]
    top, bot = (lambda x: -8 - 24 * clamp((x + 210) / 210) ** .8), (lambda x: 10 + 20 * clamp((x + 210) / 210) ** .8)
    xs = list(range(-200, 21, 28))
    f.append(f'<g transform="translate({cx},{cy})">' + P('M' + ' L'.join(f'{x},{top(x):.1f}' for x in xs) + ' M' + ' L'.join(f'{x},{bot(x):.1f}' for x in xs), st='#F2D3A0', w=7, extra=ROUND) + ''.join(P(f'M{x},{top(x):.1f} V{bot(x):.1f}', st='#E3BC82', w=6) for x in xs) + ''.join(P(f'M{a},{top(a):.1f} L{b},{bot(b):.1f}', st='#E3BC82', w=4) for a, b in zip(xs, xs[1:]))
             + P('M-196,-6 L-226,-62 H-196 L-166,-14 M-212,-38 H-182', st='#F2D3A0', w=6, extra=ROUND)
             + P('M20,-32 H150 Q176,-26 182,0 Q178,24 150,30 H20 Z', 'url(#crcloth)', w=2.8) + P('M134,-32 V30', w=1.8) + P('M34,-32 Q54,-46 78,-32 Z', '#8FB9CE', w=2) + P('M186,-34 Q194,-16 188,0 Q182,16 190,34 Q198,16 193,0 Q195,-16 186,-34 Z', '#8A5F33', w=1.8) + C(189, 0, 8, STEEL, 2)
             + P('M100,30 L112,74 M136,28 L118,74', st=DARK, w=5) + C(115, 78, 17, DARK, 2) + C(115, 78, 7, STEEL, 1.6)
             + P('M-10,-62 H146 M-10,-50 H146', st='#F2D3A0', w=6, extra=ROUND) + ''.join(P(f'M{x},-64 V-48', st='#E3BC82', w=5) for x in range(0, 150, 24)) + P('M12,-48 V-32 M116,-48 V-32', st='#E3BC82', w=5) + '</g>')
    o.append(''.join(f))
    man = lambda x, i, arm: f'<g transform="translate({x},352)">{P("M-7,0 L-5,-40 M7,0 L5,-40", st=DARK, w=9, extra=ROUND)}{head(0, -36, i, 2)}{arm}</g>'
    o.append(man(196, 0, f'<g class="cr-ham" style="transform-origin:8px -60px">{P("M8,-60 L34,-66", st="#4F7C98", w=8, extra=ROUND)}{P("M34,-54 V-90", st="#8A5F33", w=4)}{P("M24,-96 H46 V-86 H24 Z", STEEL, w=1.8)}</g>'))
    o.append(man(648, 3, P('M-8,-60 L-34,-70', st='#8A6A92', w=8, extra=ROUND)))
    return ''.join(o)


# ---------------------------------------------------------------- step 5: metal, wheels and radio
def metal():
    """A smooth metal aircraft with two engines, nose right; the wheels fold."""
    o = [f'<g class="cr-leg" style="transform-origin:16px 22px">{P("M16,22 V62", st=DARK, w=6)}{C(16, 66, 15, DARK, 2)}{C(16, 66, 6, STEEL, 1.4)}</g>']
    o.append(P('M-150,-8 L-184,-66 Q-166,-78 -146,-64 L-102,-20 Z', 'url(#crmetal)', w=2.6))
    o.append(P('M-176,-4 Q-80,-34 20,-36 H98 Q142,-34 158,-4 Q146,24 98,28 H10 Q-90,24 -176,6 Z', 'url(#crmetal)', w=2.8) + P('M100,-34 L124,-32 L142,-16 L104,-14 Z', '#5E8CA8', w=2) + ''.join(Q(x, -18, 15, 15, FIN, 4, 0) for x in range(-84, 90, 25)) + P('M-120,8 Q0,18 150,4', st='#8395A0', w=1.6))
    return ''.join(o) + P('M-180,-6 L-128,-14 V-7 L-180,2 Z', 'url(#crmetal)', w=2) + P('M-46,14 Q10,2 78,10 Q84,16 74,20 Q8,26 -46,18 Z', 'url(#crmetal)', w=2.4) + P('M-4,6 Q20,0 66,3 Q76,14 66,25 H14 Q-2,20 -4,6 Z', 'url(#crmetal)', w=2.4) + propeller(72, 14, 34, DARK)


def five():
    o = [P('M0,372 C180,350 420,384 640,362 S900,356 1000,372 V440 H0 Z', 'url(#crhill)', w=0), cloud(90, 70, 1), cloud(560, 66, .9)] + [wind(x, y) for x, y in ((960, 150), (470, 210), (980, 260), (200, 300))]
    o.append(f'<g transform="translate(190,196) scale(1.02)"><g class="cr-hov1">{biplane("url(#crcloth)")}</g></g>')
    o.append(P('M330,176 C372,166 392,166 424,176 M424,176 l-15,-12 M424,176 l-17,9', st=N, w=4, extra=ROUND))
    o.append(f'<g transform="translate(640,206) scale(1.06)"><g class="cr-hov2">{metal()}</g></g>')
    # the radio mast
    o.append(P('M888,378 L910,250 L932,378 M893,350 L928,350 M898,320 L925,350 M922,320 L893,350 M898,320 H922 M903,290 H917 M903,290 L922,320 M917,290 L898,320', st=DARK, w=3.4, extra=ROUND) + ''.join(f'<circle class="cr-ring" cx="910" cy="248" r="70" fill="none" stroke="{RUST}" stroke-width="3" style="animation-delay:{-i * .8:.1f}s;--r:{(i + 1) / 3:.2f}"></circle>' for i in range(3)) + C(910, 248, 6, RUST, 1.6))
    return ''.join(o)


# ---------------------------------------------------------------- step 6: above the weather
def above():
    """A round-bodied airliner with four engines, cut open to the cabin."""
    seat = lambda x, i: P(f'M{x - 8},-18 q-3,0 -3,4 l4,18 h16 M{x - 4},4 V10', st=DARK, w=3) + P(f'M{x - 5},2 V-10 Q{x},-16 {x + 5},-10 V2 Z', ('#4F7C98', '#B7713F', '#5E8A6B', '#8A6A92', '#C09A3E')[i % 5], w=.8) + C(x, -18, 4.6, ('#E8B993', '#8C5B3C', '#F0CBA8', '#C48B62')[i % 4], 1)
    o = [P('M-186,-12 L-214,-92 Q-196,-106 -172,-92 L-118,-26 Z', 'url(#crmetal)', w=2.6), P('M-214,-4 Q-110,-44 0,-46 H120 Q172,-42 184,-2 Q170,36 120,38 H-6 Q-120,32 -214,8 Z', 'url(#crmetal)', w=2.8)]
    o.append(P('M-128,-18 Q-60,-34 0,-36 H112 V12 H-120 Z', '#FBEFD3', w=2) + ''.join(Q(x, -28, 13, 11, '#BFD9E6', 3, 1.2) for x in range(-92, 104, 28)) + ''.join(seat(x, i) for i, x in enumerate(range(-100, 104, 28))) + P('M-122,12 H112', w=3.4))
    o.append(P('M122,-42 L150,-32 L168,-14 L126,-14 Z', '#5E8CA8', w=2) + P('M-222,-4 L-160,-14 V-6 L-222,4 Z', 'url(#crmetal)', w=2) + P('M-60,24 Q20,10 104,20 Q112,26 100,31 Q10,38 -60,29 Z', 'url(#crmetal)', w=2.4))
    o += [P(f'M{x},{y} Q{x + 20},{y - 6} {x + 56},{y - 3} Q{x + 64},{y + 8} {x + 56},{y + 18} H{x + 12} Q{x},{y + 14} {x},{y} Z', 'url(#crmetal)', w=2.2) + propeller(x + 62, y + 8, 28, DARK) for x, y in ((-40, 18), (50, 26))]
    return ''.join(o)


def six():
    o = [Q(0, 0, 1000, 440, 'url(#crhigh)', 0, 0), P('M0,262 H1000 V440 H0 Z', 'url(#crstorm)', w=0)]
    o.append(P('M0,440 V430 H1000 V440 Z', '#7E9577', w=0))
    o.append(''.join(f'<path class="cr-rain" d="M{x},{y} l-9,26" stroke="#DCE8EE" stroke-width="2.6" stroke-linecap="round"></path>' for x, y in ((i * 47 + 20 * (j % 2), 306 + j * 32) for j in range(4) for i in range(22))))
    puff = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}"></ellipse>' for c, dy in (('#8FA1AD', 14), ('#F7FAFB', 0)) for x, y, rx, ry in ((40 + i * 104, 262 + dy + 8 * ((i * 5) % 3), 82, 32 + 7 * (i % 3)) for i in range(10)))
    o.append(puff + ''.join(f'<ellipse cx="{x}" cy="296" rx="96" ry="36" fill="#A9B8C2"></ellipse>' for x in range(30, 1020, 118)))
    o.append(f'<g class="cr-bolt">{P("M764,300 L742,342 H760 L744,384 L786,330 H766 L784,300 Z", YELLOW, w=1.8)}</g>')
    o += [wind(x, y, 130) for x, y in ((960, 60), (190, 200), (980, 190), (260, 60))]
    o.append(f'<g transform="translate(560,130) scale(.98)"><g class="cr-calm">{above()}</g></g>')
    o.append(f'<g transform="translate(250,368) scale(.66)"><g class="cr-bump">{metal().replace("cr-leg", "cr-up")}</g></g>')
    return ''.join(o)


STEPS = ((1914, '1914'), (1927, '1919–1927'), (1930, '1925–1930'), (1932, '1932'), (1935, '{{an.l.cr_thirties}}'), (1940, '1940'))
BAND, BCSS = strip(S, STEPS)


def svg():
    o = [sky(), defs()] + [f'<g class="cr-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, workshop, pilots, five, six))]
    ny, pa, nf, ir = (m(*p) for p in (NYC, PAR, NFL, IRL))
    L = [(20, 34, 'start', 1, .4, 'bay'), (980, 34, 'end', 1, 1, 'min'), (500, 428, 'middle', 1, 1.6, 'one'),
         (ny[0] - 12, ny[1] + 28, 'middle', 2, .4, 'ny'), (pa[0] + 4, pa[1] + 30, 'middle', 2, .4, 'paris'), (20, 34, 'start', 2, .8, 'alcock'), (980, 206, 'end', 2, 1.4, 'lind'), (366, 312, 'start', 2, 2, 'fuel'),
         (172, 66, 'middle', 4, .4, 'y1'), (172, 94, 'middle', 4, .5, 'laroche'), (172, 394, 'middle', 4, .7, 'licence'), (500, 66, 'middle', 4, 1, 'y2'), (500, 94, 'middle', 4, 1.1, 'earhart'), (500, 394, 'middle', 4, 1.3, 'alone'), (828, 66, 'middle', 4, 1.6, 'y3'), (828, 94, 'middle', 4, 1.7, 'gokmen'), (828, 394, 'middle', 4, 1.9, 'turkiye'),
         (322, 140, 'middle', 3, .4, 'wood'), (572, 140, 'middle', 3, 1, 'clothl'), (970, 424, 'end', 3, 1.6, 'vecihi'),
         (184, 116, 'middle', 5, .4, 'old'), (640, 116, 'middle', 5, 1, 'new'), (656, 330, 'middle', 5, 1.5, 'fold'), (980, 420, 'end', 5, 2, 'radio'),
         (20, 34, 'start', 6, .4, 'smooth'), (560, 214, 'middle', 6, 1, 'cabin'), (980, 420, 'end', 6, 1.6, 'rough')]
    L = [(round(a, 1), round(b, 1), *r) for a, b, *r in L]
    o.append(labels('cr', L, {k: 'sm' for k in ('ny', 'paris', 'laroche', 'licence', 'earhart', 'alone', 'gokmen', 'turkiye', 'fold')}))
    o.append(BAND)
    return wrap_svg(''.join(o), STRIP_H)


def boatpos(t):
    x, y = fly1(t)
    return f'transform:translate({x:.1f}px,{y:.1f}px);opacity:{clamp(t / .03) * clamp((1 - t) / .04):.2f}'


wet = lambda t: clamp((.3 - t) / .05) * clamp((t - .06) / .06) + clamp((t - .82) / .03) * clamp((.93 - t) / .05)


def going(route):
    def f(t):
        x, y, a = at(route, clamp(t / .9))
        return f'transform:translate({x:.1f}px,{y:.1f}px) rotate({a:.1f}deg);opacity:{clamp(t / .03) * clamp((1 - t) / .05):.2f}'
    return f


CSS = ''.join([
    step_css(S, 6), BCSS, ''.join(show_css(S, f'cr-s{k}', [k]) for k in range(1, 7)),
    f'{S} .cr-flow{{stroke-dasharray:16 12;animation:cr-run .9s linear infinite}}@keyframes cr-run{{to{{stroke-dashoffset:-56}}}}',
    f'{S} .cr-ed{{animation:cr-ed .5s linear infinite}}@keyframes cr-ed{{' + ''.join(f'{i * 10}%{{transform:scaleY({math.cos(2 * math.pi * i / 10):.3f})}}' for i in range(11)) + '}',
    loop('cr-boat', boatpos, .5, 13, 80), loop('cr-spray', lambda t: f'opacity:{wet(t):.2f}', .5, 13, 80), loop('cr-nose', lambda t: f'transform:rotate({(fly1(min(1, t + .02))[1] - fly1(max(0, t - .02))[1]) * .32:.1f}deg)', .5, 13, 80),
    loop('cr-r1', going(SHORT), .5, 11, 40), loop('cr-r2', going(LONG), .62, 16, 60),
    ''.join(f'{S} .cr-hov{i}{{animation:cr-hov {2.2 + .5 * i}s ease-in-out infinite alternate}}' for i in (1, 2, 3)) + '@keyframes cr-hov{from{transform:translateY(-5px) rotate(-1.2deg)}to{transform:translateY(5px) rotate(1.2deg)}}',
    f'{S} .cr-ham{{animation:cr-ham .8s ease-in infinite alternate}}@keyframes cr-ham{{from{{transform:rotate(-34deg)}}to{{transform:rotate(8deg)}}}}',
    loop('cr-leg', lambda t: f'transform:rotate({88 * smooth((0, 0), (.3, 0), (.5, 1), (.8, 1), (1, 0))(t):.1f}deg)', .1, 8, 40),
    f'{S} .cr-up{{display:none}}',
    f'{S} .cr-ring{{transform-box:fill-box;transform-origin:center;transform:scale(var(--r));animation:cr-ring 2.4s linear infinite}}@keyframes cr-ring{{from{{transform:scale(.08);opacity:1}}to{{transform:scale(1);opacity:0}}}}',
    f'{S} .cr-rain{{animation:cr-rain .6s linear infinite}}@keyframes cr-rain{{from{{transform:translate(4px,-12px);opacity:0}}40%{{opacity:.9}}to{{transform:translate(-5px,16px);opacity:0}}}}',
    loop('cr-bolt', lambda t: f'opacity:{1 if .5 < t < .56 or .6 < t < .68 else 0}', .52, 4, 50),
    f'{S} .cr-calm{{animation:cr-calm 4s ease-in-out infinite alternate}}@keyframes cr-calm{{from{{transform:translateY(-3px)}}to{{transform:translateY(3px)}}}}',
    loop('cr-bump', lambda t: f'transform:translateY({12 * math.sin(2 * math.pi * 3 * t) + 7 * math.sin(2 * math.pi * 7 * t):.1f}px) rotate({4 * math.sin(2 * math.pi * 5 * t + 1):.1f}deg)', 0, 4, 40),
])

ENTRY = """{ id: 'crossings', cls: 'an-crossings', ms: 11000, words: ['flying-boat', 'monoplane', 'biplane', 'pressurisation'], title: t('Across the oceans'), steps: [
      [t('From show to transport'), t('In 1914 a small flying boat began to carry passengers across a bay in Florida, one at a time. The trip took 23 minutes. It was the first airline to fly aeroplanes to a timetable. It lasted only four months.')],
      [t('Over the Atlantic'), t('In 1919 John Alcock and Arthur Brown flew from Newfoundland to Ireland without stopping, in about 16 hours. In 1927 Charles Lindbergh flew alone from New York to Paris in 33 and a half hours. Such aircraft carried mostly fuel. A headwind could make it too little.')],
      [t('Built in a workshop'), t('Vecihi Hürkuş built his own aircraft in İzmir. Nobody there was qualified to check it, so on 28 January 1925 he flew it without permission. He was punished for it. In 1930 he built the next one in a rented timber workshop in Istanbul.')],
      [t('Women in the cockpit'), t('In 1910 Raymonde de Laroche was the first woman to receive a pilot’s licence. In 1932 Amelia Earhart was the first woman to fly across the Atlantic alone. In the early 1930s Bedriye Tahir Gökmen learned to fly in Istanbul, at the school of Vecihi Hürkuş.')],
      [t('Metal, wheels and radio'), t('In the 1930s smooth metal wings replaced wood and cloth. The wheels folded away, so there was less drag. Radio helped crews to find the way in cloud. Two world wars also made aircraft develop much faster.')],
      [t('Above the weather'), t('In 1940 the first airliner with a pressurised cabin began to carry passengers. High up there is less bad weather, but the air is too thin to breathe. Now passengers could breathe easily up there.')]] },"""

LABELS = ("cr_thirties: t('1930s'), cr_bay: t('Across the bay'), cr_min: t('23 minutes'), cr_one: t('One passenger beside the pilot'), "
          "cr_ny: t('New York'), cr_paris: t('Paris'), cr_alcock: t('1919: about 16 hours'), cr_lind: t('1927: 33 and a half hours'), cr_fuel: t('Mostly fuel'), "
          "cr_y1: '1910', cr_laroche: 'Raymonde de Laroche', cr_licence: t('First licence for a woman'), cr_y2: '1932', cr_earhart: 'Amelia Earhart', cr_alone: t('Alone over the Atlantic'), cr_y3: t('Early 1930s'), cr_gokmen: 'Bedriye Tahir Gökmen', cr_turkiye: t('Learned to fly in Istanbul'), "
          "cr_wood: t('A frame of wood'), cr_clothl: t('Covered with cloth'), cr_vecihi: t('Istanbul, 1930'), "
          "cr_old: t('Wood and cloth'), cr_new: t('Smooth metal'), cr_fold: t('The wheels fold away'), cr_radio: t('Radio shows the way'), "
          "cr_smooth: t('High up: calm air'), cr_cabin: t('Air to breathe in the cabin'), cr_rough: t('Down here: rain and bumps')")

TERMS = [
    ('flying-boat', 'Size and speed', 'Flying boat', 'An aeroplane whose body floats like a boat, so it can take off from water and land on it.', None, ['flying boat', 'flying boats']),
    ('monoplane', 'Size and speed', 'Monoplane', 'An aeroplane with one pair of wings. Almost all aeroplanes today are monoplanes.', None, ['monoplane', 'monoplanes']),
]

DEEP = r"""{
      eqs: [
        ['t = F / f', t('Hours in the air'), t('t equals F divided by f'),
          t('The fuel in the tanks divided by what the engine burns in an hour.')],
        ['v_g = v − w', t('Speed over the ground'), t('v g equals v minus w'),
          t('A headwind takes speed away. A tailwind adds it.')],
        ['d = v_g · t', t('Distance without stopping'), t('d equals v g times t'),
          t('The aircraft must land with some fuel left, so the real distance is shorter.')]],
      sym: [['F', t('Fuel in the tanks'), 'L'], ['f', t('Fuel burned in an hour'), 'L/' + t('h')], ['t', t('Time in the air'), t('h')], ['v', t('Airspeed'), t('km/h')], ['w', t('Headwind'), t('km/h')], ['v_g', t('Speed over the ground'), t('km/h')], ['d', t('Distance'), 'km']],
      words: t('At the start a long-range aircraft is heavy with fuel, so it needs more lift and more power. As the fuel burns it gets lighter and needs less. That is why the last hours cost less fuel than the first. The simple sum here uses one average for the whole flight.'),
      exH: t('Worked example: New York to Paris, 1927'),
      ex: [t('The flight covered about 5,810 km in 33.5 hours. That is 173 km/h on average.'),
        t('The tanks held about 1,700 L. If the engine burned 42 L an hour, that is enough for about 40 hours.'),
        t('At 173 km/h that gives about 7,000 km. So there were almost 1,200 km to spare.'),
        t('With 20 km/h more headwind it would have been about 6,200 km.'),
        t('With 40 km/h more headwind only about 5,400 km. Then Paris would have been out of reach.')],
      calc: { note: t('New York to Paris is about 5,810 km. The 42 L an hour is an example value.'),
        inputs: [{ k: 'v', label: t('Airspeed'), min: 100, max: 900, step: 1, val: 173, unit: t('km/h') },
          { k: 'w', label: t('Headwind (below zero: tailwind)'), min: -100, max: 100, step: 5, val: 0, unit: t('km/h') },
          { k: 'F', label: t('Fuel in the tanks'), min: 200, max: 3000, step: 50, val: 1700, unit: 'L' },
          { k: 'f', label: t('Fuel burned in an hour'), min: 20, max: 200, step: 1, val: 42, unit: 'L/' + t('h') }],
        run: (x, U) => { const r = U.P.ocean(x.v, x.w, x.F, x.f);
          return { rows: [[t('Time in the air'), U.nf(r.t, 1) + ' ' + t('h')], [t('Speed over the ground'), U.nf(r.g) + ' ' + t('km/h')], [t('Distance without stopping'), U.nf(Math.round(r.d / 10) * 10) + ' km']],
            say: r.g <= 0 ? t('The headwind is as fast as the aircraft, so it gets nowhere.') : r.d >= 5810 ? tf('Paris is within reach, with {n} km to spare.', { n: U.nf(Math.round((r.d - 5810) / 10) * 10) }) : tf('The fuel runs out {n} km before Paris.', { n: U.nf(Math.round((5810 - r.d) / 10) * 10) }) }; } },
      src: [[t('IATA: Flying 100 years'), 'https://www.iata.org/en/about/history/flying-100-years/', t('the first airline with a timetable, 1914')],
        [t('Smithsonian: Spirit of St. Louis'), 'https://airandspace.si.edu/collection-objects/charles-lindbergh-spirit-st-louis/nasm_A19280021000', t('the aircraft of 1927')],
        [t('Wikipedia: Vecihi Hürkuş'), 'https://en.wikipedia.org/wiki/Vecihi_H%C3%BCrku%C5%9F', t('his aircraft of 1925 and 1930, with sources')]] }"""

QUIZ = r"""[
  [t('What did the first aircraft over the Atlantic mostly carry?'), t('Fuel.'),
   [t('Passengers.'), t('Food.'), t('Water.')],
   t('There was nowhere to land and refuel on the way.'), 2],
  [t('Why can a headwind be dangerous on a long flight over the sea?'), t('The fuel may run out before land.'),
   [t('The aircraft gets heavier.'), t('The engine stops.'), t('The wings lift less.')],
   t('The aircraft moves more slowly over the ground but burns just as much fuel each hour.'), 2],
  [t('Why did Vecihi Hürkuş fly without permission in 1925?'), t('Nobody there was qualified to check his aircraft.'),
   [t('He had forgotten to ask.'), t('Flying was forbidden.'), t('His aircraft had no engine.')],
   t('He trusted his work and flew. He was punished for it, but he went on building aircraft.'), 3],
  [t('Why do the wheels of fast aircraft fold away?'), t('To make less drag.'),
   [t('To make the aircraft lighter.'), t('To keep the tyres warm.'), t('To make more lift.')],
   t('Wheels in the airflow hold the aircraft back.'), 5],
  [t('Why does an airliner have a pressurised cabin?'), t('So people can breathe easily high up.'),
   [t('To make the aircraft lighter.'), t('To keep out the noise.'), t('To carry more fuel.')],
   t('High up there is less bad weather, but the air is too thin to breathe.'), 6]]"""

if __name__ == '__main__':
    print('km', round(KM27), round(KM19))
    install('crossings', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
