"""How it works: red tags, pins and covers (an-tags). What "Remove before flight" is for: gear pins (step 2), pitot covers (3),
control locks (4), intake covers, chocks and seat pins (5), and counting them back before the flight (6).

    python3 tools/drawings/lesson_tags.py

The words on the red streamers stay in English in every language, as they do on real ones.
"""
import math

import lesson_axes as ax
import trainer as tr
from lesson_forces import P, Q, C
from lesson_prop import art, loop as _loop, smooth
from lessonkit import (N, SKIN, WING, FIN, NAC, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, GREY, sky, cloud, labels, step_css, show_css,
                       arrow, naca, wrap_svg, install)

S = '.an.an-tags'
CARD, STEEL, DARK, TAR, TAG = '#FFFDF8', '#B9C6CE', '#2A3F4E', '#8C979C', '#C8322B'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
AF = naca(0, 0, 1, m=0, t=.12, n=20)


def streamer(x, y, ang=60, k=1.0, words=False, n=4, amp=7, hook=True):
    """A red ribbon from (x, y), flying in the direction ang (0 right, 90 down). Each piece turns a little on the one before."""
    w, h = (64, 26) if words else (17, 9)
    txt = ('REMOVE', 'BEFORE', 'FLIGHT', '') if words else ('',) * n
    o = ''
    for i in reversed(range(n)):
        t = txt[i]
        end = f'M0,{-h / 2} H{w + 1.5} V{h / 2} H0 Z' if i < n - 1 else f'M0,{-h / 2} H{w * (.55 if words else 1)} l{-h * .4:.1f},{h / 2} l{h * .4:.1f},{h / 2} H0 Z'
        one = P(end, TAG, w=0) + (f'<text class="tg-w" x="{w / 2}" y="5.5" text-anchor="middle">{t}</text>' if t else '')
        o = f'<g{f" transform=%stranslate({w},0)%s" % (chr(34), chr(34)) if i else ""}><g class="tg-r{i % 4}" style="--a:{amp}deg">{one}{o}</g></g>'
    return f'<g transform="translate({x},{y})">' + (C(0, 0, 4.5 if not words else 9, 'none', 2.2 if not words else 4, STEEL) if hook else '') + f'<g transform="rotate({ang}) scale({k}) translate({4 if not words else 10},0)">{o}</g></g>'


def pin(x, y, ang=60, k=1.0):
    """A pin seen end-on with its ribbon."""
    return streamer(x, y, ang, k) + C(x, y, 7 * k, TAG, 2) + C(x, y, 2.4 * k, '#FFFFFF', 0)


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    return ax.defs() + '<defs>' + lin('tgst', 0, (0, '#7D909D'), (.3, '#F4F7F8'), (.6, '#C2CDD4'), (1, '#64798A')) + lin('tgsth', 1, (0, '#7D909D'), (.3, '#F4F7F8'), (.6, '#C2CDD4'), (1, '#64798A')) + lin('tgbody', 1, (0, '#FFFFFF'), (.6, '#EEF1F0'), (1, '#B9C6CE')) + '</defs>'


ground = lambda y, x0=0, x1=1000: Q(x0, y, x1 - x0, 440 - y, TAR, 0, 0) + P(f'M{x0},{y} H{x1}', st='#E9EDEE', w=3)


def wheel(x, y, r):
    return C(x, y, r, '#2A333A', 2) + C(x, y, round(r * .52, 1), '#DDE5E9', 1.8) + C(x, y, round(r * .16, 1), DARK, 0)


def trainer(x, y, k, tag):
    return f'<g transform="translate({x},{y}) scale({k})">{art(tr.side(), tag)}</g>'


def person(x, y, k=1.0, arm='', vest=YELLOW):
    """Ground crew in a bright vest, feet at (x, y); arm is drawn from the shoulder at (0, -96)."""
    return (f'<g transform="translate({x},{y}) scale({k})">' + P('M-7,-52 L-10,-3 M7,-52 L11,-3', st=N, w=13, extra='stroke-linecap="round"') + P('M-7,-52 L-10,-3 M7,-52 L11,-3', st='#3E5668', w=9, extra='stroke-linecap="round"')
            + P('M-12,-1 H-2 M7,-1 H18', st=N, w=7, extra='stroke-linecap="round"') + P('M-15,-102 Q0,-110 15,-102 L14,-50 H-14 Z', vest, w=2.2) + P('M-14,-72 H14 M-14,-64 H14', st='#FFFFFF', w=3)
            + C(0, -122, 13, '#E3B48F', 2.2) + P('M-14,-124 Q-13,-140 0,-140 Q13,-140 15,-124 Z', '#FFFFFF', w=2) + C(-3, -121, 5.5, ORANGE, 1.8) + arm + '</g>')


# ---------------------------------------------------------------- step 1: a parked aircraft
def one():
    x, y, k = 14, 128, .66
    X, Y = lambda v: x + v * k, lambda v: y + v * k
    o = [cloud(60, 70, 1.1), cloud(420, 60, .9), ''.join(f'<path class="flow" d="M{b},{a} C{b - 60},{a - 8} {b - 120},{a + 8} {b - 190},{a}" stroke="#FFFFFF" stroke-width="3" fill="none" opacity=".8"></path>' for a, b in ((112, 330), (150, 700), (96, 620))),
         ground(333), trainer(x, y, k, 'ta')]
    # plugs in the cowling, a cover on the pitot tube, a lock on the rudder, chocks
    o += [Q(X(918), Y(184), 12, 15, TAG, 4, 1.8), Q(X(918), Y(214), 12, 13, TAG, 4, 1.8), streamer(X(918), Y(222), 130, .9, amp=6)]
    o += [Q(X(726), Y(127), 20, 7, TAG, 3, 1.6), streamer(X(728), Y(137), 118, .8, amp=6)]
    o += [Q(X(122), Y(86), 26, 9, TAG, 3, 1.8), streamer(X(126), Y(96), 145, .9, amp=6)]
    for wx in (621, 870):
        o += [P(f'M{X(wx) - 30},333 L{X(wx) - 17},318 L{X(wx) - 13},333 Z M{X(wx) + 30},333 L{X(wx) + 17},318 L{X(wx) + 13},333 Z', YELLOW, w=1.8)]
    o += [Q(686, 40, 298, 216, CARD, 16, 2.6), Q(702, 104, 26, 40, 'url(#tgst)', 5, 2.2), streamer(730, 124, 3, .98, True, amp=2.5)]
    return ''.join(o)


# ---------------------------------------------------------------- step 2: the pin in the leg
AX, BX, BY, LP, LN = 0, 138, 6, 112, 178                 # top of the leg, the brace's fixed end, where it meets the leg, leg length
L2 = math.hypot(BX, LP - BY) / 2 + .3


def brace(a):
    """Leg swung by a degrees towards the brace: the angle of the upper link, and of the lower link in the leg's own frame."""
    t = math.radians(a)
    px, py = LP * math.sin(t), LP * math.cos(t)
    d = math.hypot(px - BX, py - BY)
    mx, my, h = (px + BX) / 2, (py + BY) / 2, math.sqrt(max(0, L2 * L2 - d * d / 4))
    nx, ny = (py - BY) / d, -(px - BX) / d
    if ny < 0:
        nx, ny = -nx, -ny
    ex, ey = mx + nx * h, my + ny * h
    up = math.degrees(math.atan2(ey - BY, ex - BX))
    lo = math.degrees(math.atan2(ey - py, ex - px)) + a
    return up % 360, lo


def gear(cls, tag):
    link = lambda c, x, y: f'<g transform="translate({x},{y})"><g class="{c}">{P(f"M0,0 H{L2:.1f}", st=N, w=15, extra=chr(39).join(("stroke-linecap=", "round", "")))}{P(f"M0,0 H{L2:.1f}", st=ORANGE, w=9.5, extra=chr(39).join(("stroke-linecap=", "round", "")))}{C(round(L2, 1), 0, 8, STEEL, 2)}{tag if c.endswith("u") else ""}</g></g>'
    leg = Q(-10, 0, 20, 96, 'url(#tgst)', 4, 2.4) + Q(-6.5, 92, 13, LN - 92, 'url(#tgst)', 2, 2) + Q(-14, LP - 8, 28, 16, STEEL, 4, 2) + wheel(0, LN, 34)
    return (P('M-90,-44 H220 V-18 C200,-10 180,-6 160,-6 H-90 Z', 'url(#tgbody)', w=2.6) + P('M-90,-6 V-18 H-26 V-6 Z', NAC, w=2) + link(f'{cls}u', BX, BY)
            + f'<g class="{cls}a">{leg}{link(f"{cls}l", 0, LP)}{C(0, LP, 7, STEEL, 2)}</g>' + C(BX, BY, 8, DARK, 2) + C(0, 0, 11, DARK, 2.4))


def two():
    o = [Q(16, 40, 474, 384, CARD, 16, 2.6), Q(510, 40, 474, 384, CARD, 16, 2.6), Q(17.5, 340, 471, 26, TAR, 0, 0), P('M17,340 H489', st='#6E7A80', w=2.4)]
    u0, l0 = brace(0)
    o.append(f'<g transform="translate(176,128)">{gear("tg-n", "")}</g>')
    ex, ey = 176 + BX + L2 * math.cos(math.radians(u0)), 128 + BY + L2 * math.sin(math.radians(u0))
    o.append(pin(round(ex, 1), round(ey, 1), 58, 1.25))
    o.append(P(f'M306,320 Q262,322 236,306', st=GREY, w=5, extra='stroke-linecap="round"') + P('M250,302 L236,306 L244,320', st=GREY, w=5, extra='stroke-linecap="round" stroke-linejoin="round"') + P('M262,294 L288,330 M288,294 L262,330', st=RED, w=7, extra='stroke-linecap="round"'))
    o.append(f'<g transform="translate(660,128)">{gear("tg-f", "")}</g>')
    o.append(''.join(f'<path class="flow" d="M{x},{y} H{x - 90}" stroke="{BLUE}" stroke-width="2.6" fill="none" opacity=".55"></path>' for x, y in ((960, 250), (930, 290), (966, 330), (640, 320))))
    return ''.join(o)


# ---------------------------------------------------------------- step 3: the pitot cover
def gauge(x, y, cls=''):
    at = lambda v: math.radians(-140 + 280 * v / 200)
    t = ''.join(P(f'M{x + 52 * math.sin(at(v)):.1f},{y - 52 * math.cos(at(v)):.1f} L{x + 43 * math.sin(at(v)):.1f},{y - 43 * math.cos(at(v)):.1f}', st='#F3F0E8', w=2.6) for v in range(0, 201, 40))
    n = ''.join(f'<text class="tg-n" x="{x + 26 * math.sin(at(v)):.0f}" y="{y - 30 * math.cos(at(v)) + 5:.0f}" text-anchor="middle" data-mx="18">{v}</text>' for v in (0, 80, 160))
    ned = P(f'M{x - 4},{y + 10} L{x},{y - 44} L{x + 4},{y + 10} Z', ORANGE, w=0)
    return C(x, y, 62, '#1B2A35', 4) + t + n + f'<g class="{cls}" style="transform-origin:{x}px {y}px">{ned}</g>' + C(x, y, 7, STEEL, 2)


def probe(y, cover):
    """A pitot tube cut open, its mouth to the right, and the pipe up to the dial."""
    o = P(f'M236,{y - 16} H560 Q600,{y - 14} 622,{y - 6} V{y + 6} Q600,{y + 14} 560,{y + 16} H236 Z', 'url(#tgsth)', w=2.4) + P(f'M250,{y - 6} H622 V{y + 6} H250 Z', '#DCEBF4', w=1.8)
    o += P(f'M330,{y - 14} L302,{y - 58} H376 L396,{y - 15} Z', NAC, w=2.2)
    dots = ''.join(f'<circle cx="{270 + i * 31}" cy="{y + (-2 if i % 2 else 2)}" r="{3 if not cover else 2.4}" fill="{BLUE}"></circle>' for i in range(11 if not cover else 5))
    if not cover:
        dots = f'<g class="tg-press">{dots}</g>'
    air = ''
    for i, d in enumerate((-46, -26, 0, 26, 46)):
        if d:
            s = 1 if d > 0 else -1
            air += f'<path class="flow" d="M960,{y + d} H700 C660,{y + d} 640,{y + s * (abs(d) + 6)} 590,{y + s * (abs(d) + 8)} H250" stroke="{BLUE}" stroke-width="2.6" fill="none" opacity=".7"></path>'
        else:
            air += f'<path class="flow" d="M960,{y} H{630 if not cover else 668}" stroke="{BLUE}" stroke-width="3" fill="none"></path>'
    pipe = P(f'M250,{y} H206 Q188,{y} 176,{y}', st=N, w=9) + P(f'M250,{y} H206 Q188,{y} 170,{y}', st='#DCEBF4', w=5)
    cov = (P(f'M520,{y - 20} H610 Q646,{y - 18} 654,{y} Q646,{y + 18} 610,{y + 20} H520 Z', TAG, w=2.4) + P(f'M532,{y - 20} V{y + 20}', st='#8F1F1A', w=3) + streamer(540, y + 22, 166, 1.4, amp=8, hook=False)) if cover else ''
    return air + pipe + o + dots + cov


def three():
    o = [Q(16, 16, 968, 200, CARD, 16, 2.6), Q(16, 226, 968, 200, CARD, 16, 2.6), probe(128, True), gauge(108, 114, 'tg-zero'), probe(338, False), gauge(108, 324, 'tg-ias')]
    return ''.join(o)


# ---------------------------------------------------------------- step 4: control locks
def tailplane(x, y, c, cls, tag=''):
    """A tailplane cut through, nose to the right; its elevator (the rear 35%) turns in its own group."""
    up = lambda a, b, s: ' L'.join(f'{x + c * (.65 - p[0]):.1f},{y - s * c * p[1][1]:.1f}' for p in [(q[0], q[1]) for q in AF] if a <= p[0] <= b)
    front = [q for q in AF if q[0] <= .66]
    rear = [q for q in AF if q[0] >= .64]
    pts = lambda qs: 'M' + ' L'.join(f'{c * (.65 - q[0]):.1f},{-(q[1][1]) * c:.1f}' for q in qs) + ' L' + ' L'.join(f'{c * (.65 - q[0]):.1f},{q[1][1] * c:.1f}' for q in reversed(qs)) + ' Z'
    return (f'<g transform="translate({x},{y})"><g class="{cls}">{P(pts(rear), ORANGE, w=2.4)}</g>{P(pts(front), "url(#tgsth)", w=2.4)}{C(0, 0, 5, STEEL, 2)}{tag}</g>')


def four():
    o = [Q(16, 40, 446, 184, CARD, 16, 2.6), Q(16, 240, 446, 184, CARD, 16, 2.6), Q(484, 40, 500, 384, CARD, 16, 2.6)]
    for y in (142, 340):                                  # wind from behind, as on a parked aircraft
        o.append(''.join(f'<path class="flow" d="M34,{y + d} C90,{y + d - 8} 130,{y + d + 8} 190,{y + d}" stroke="{BLUE}" stroke-width="3" fill="none"></path>' for d in (-40, -14, 14, 40)))
    o += [tailplane(236, 142, 280, 'tg-bang'), tailplane(236, 340, 280, 'tg-still', Q(-36, -27, 62, 9, TAG, 3, 2) + Q(-36, 18, 62, 9, TAG, 3, 2) + P('M-6,-20 V20', st=TAG, w=5) + streamer(8, 28, 12, 1.05, hook=False))]
    # the check: the wheel in the cockpit moves, and the elevator follows
    o += [Q(485.5, 330, 497, 60, TAR, 0, 0), P('M485,330 H983', st='#6E7A80', w=2.4), trainer(488, 172, .50, 'tb')]
    o.append(f'<g class="tg-check" style="transform-origin:548px 269px">{P("M549,266 L521,267.5 L521,271 L549,273 Z", ORANGE, w=1.8)}</g>')
    o.append(C(904, 142, 60, '#E9EEF0', 2.6) + P('M812,250 L862,184', w=1.6, extra='stroke-dasharray="5 6"')
             + f'<g class="tg-yoke">{P("M890,142 H868", st=N, w=12)}{P("M890,142 H868", st=STEEL, w=7)}{P("M890,142 m0,-30 q12,0 12,12 v36 q0,12 -12,12", st=N, w=12, extra="stroke-linecap=" + chr(34) + "round" + chr(34))}{P("M890,142 m0,-30 q12,0 12,12 v36 q0,12 -12,12", st=DARK, w=7, extra="stroke-linecap=" + chr(34) + "round" + chr(34))}</g>'
             + P('M944,120 V164 M936,128 L944,118 L952,128', st=GREY, w=0))
    return ''.join(o)


# ---------------------------------------------------------------- step 5: covers, chocks, seat pins
def five():
    o = [Q(16, 40, 308, 384, CARD, 16, 2.6), Q(346, 40, 308, 384, CARD, 16, 2.6), Q(676, 40, 308, 384, CARD, 16, 2.6)]
    # an engine from the front: the cover comes off and the fan can turn
    x, y = 170, 210
    fan = ''.join(f'<g transform="rotate({i * 20})">{P("M-4,-22 Q-14,-58 -3,-86 L9,-85 Q4,-56 5,-22 Z", "#7F95A3", w=1.3)}</g>' for i in range(18))
    o += [P(f'M{x - 22},{y - 104} L{x - 28},86 H{x + 28} L{x + 22},{y - 104} Z', NAC, w=2.2), C(x, y, 112, 'url(#tgbody)', 3), C(x, y, 92, '#1D2E3A', 2.6), f'<g transform="translate({x},{y})"><g class="tg-fan">{fan}</g>{C(0, 0, 23, STEEL, 2.2)}{P("M0,-14 a14,14 0 0 1 13,18", st="#FFFFFF", w=4)}</g>',
          f'<g class="tg-cover">{C(x, y, 95, TAG, 2.8)}{C(x, y, 82, "none", 2, "#E8857F")}{Q(x - 26, y - 7, 52, 14, "#8F1F1A", 7, 2)}{streamer(x + 40, y + 60, 78, 1.35, hook=False)}</g>']
    # a wheel between its chocks
    x = 500
    o += [Q(347.5, 330, 305, 28, TAR, 0, 0), P('M347,330 H653', st='#6E7A80', w=2.4), Q(x - 11, 92, 22, 150, 'url(#tgst)', 3, 2.4), P(f'M{x},196 L{x + 74},96', st=N, w=10) + P(f'M{x},196 L{x + 74},96', st=STEEL, w=6), P('M380,70 H620 V92 H380 Z', 'url(#tgbody)', w=2.4), wheel(x, 268, 62)]
    for s in (-1, 1):
        o.append(P(f'M{x + s * 34},330 L{x + s * 62},292 L{x + s * 74},292 L{x + s * 92},330 Z', YELLOW, w=2.4) + P(f'M{x + s * 48},330 L{x + s * 66},304 M{x + s * 66},330 L{x + s * 76},310', st=N, w=5))
    o.append(P(f'M{x - 80},304 C{x - 40},340 {x + 40},340 {x + 80},304', st='#D9A441', w=4))
    # a seat that can be fired out, with the pin in its handle
    o += [P('M760,82 L752,366 H770 L778,82 Z M790,82 L782,366', STEEL, w=2.2),
          P('M786,96 Q782,84 796,84 H820 Q832,84 830,98 L826,140 H782 Z', DARK, w=2.4), P('M780,142 H824 L818,292 H774 Z', '#5F7482', w=2.4), P('M786,150 H816 L812,284 H782 Z', '#8E9F7C', w=1.8), P('M774,292 H902 Q912,292 910,304 L906,326 H772 Z', '#5F7482', w=2.4), P('M790,276 H894 Q904,278 902,292 H786 Z', '#8E9F7C', w=1.8),
          P('M772,326 H906 V352 H770 Z', DARK, w=2.2), P('M888,276 q0,-34 16,-34 q16,0 14,34', st=N, w=10, extra='stroke-linecap="round"') + '<path d="M888,276 q0,-34 16,-34 q16,0 14,34" fill="none" stroke="#F2C230" stroke-width="6" stroke-dasharray="9 7"></path>',
          pin(890, 262, 60, 1.35)]
    return ''.join(o)


# ---------------------------------------------------------------- step 6: counting them back
SLOT = [(706 + 92 * (i % 3), 118 + 142 * (i // 3)) for i in range(6)]


def six():
    o = [cloud(560, 60, .8), ground(372), f'<g transform="translate(120,214) scale(1.5)">{P("M-28,30 V92", st=N, w=11)}{P("M-28,30 V92", st="#DDE5E9", w=6.5)}{wheel(-37, 90, 15)}{wheel(-8, 90, 15)}{P("M150,30 V92", st=N, w=8)}{P("M150,30 V92", st="#DDE5E9", w=4.5)}{wheel(150, 92, 13)}</g>']
    o.append(f'<g transform="translate(60,222) scale(1.46)">{ax.side()}</g>')
    arm = '<g class="tg-arm">' + P('M10,-96 L40,-116 L52,-146', st=N, w=12, extra='stroke-linecap="round" stroke-linejoin="round"') + P('M10,-96 L40,-116 L52,-146', st=YELLOW, w=8, extra='stroke-linecap="round" stroke-linejoin="round"') + C(52, -150, 6.5, '#E3B48F', 2) + ''.join(streamer(54 + d, -150, 92 + d * 3, .9, hook=False, amp=7) for d in (-6, 6)) + '</g>'
    o.append(person(546, 398, 1.12, arm))
    o.append(Q(656, 34, 328, 338, '#3B4E5B', 14, 3) + Q(668, 46, 304, 314, '#EDE6D6', 8, 2))
    for i, (x, y) in enumerate(SLOT):
        o.append(f'<path d="M{x},{y + 4} v72" stroke="#B8AE98" stroke-width="13" stroke-dasharray="5 4"></path>' + C(x, y - 6, 6, STEEL, 2) + f'<g class="tg-c{i}">{C(x, y, 9, "none", 3.4, DARK)}{streamer(x, y + 4, 90, 1.12, hook=False, amp=2)}</g>')
    return ''.join(o)


def svg():
    o = [sky(), defs()] + [f'<g class="tg-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, three, four, five, six))]
    L = [(835, 72, 'middle', 1, .4, 'red'), (835, 200, 'middle', 1, 1, 'say'), (835, 228, 'middle', 1, 1, 'say2'), (122, 168, 'start', 1, 1.6, 'lock'), (520, 196, 'start', 1, 2, 'pit'), (676, 300, 'start', 1, 2.4, 'plug'), (430, 366, 'middle', 1, 2.8, 'chock'),
         (253, 72, 'middle', 2, .4, 'gnd'), (253, 398, 'middle', 2, 1, 'stay'), (747, 72, 'middle', 2, 1.4, 'air'), (747, 398, 'middle', 2, 2, 'fold'), (352, 262, 'start', 2, .8, 'pin'),
         (500, 46, 'middle', 3, .4, 'on'), (500, 256, 'middle', 3, 1.2, 'off'), (108, 203, 'middle', 3, .8, 'zero'), (108, 413, 'middle', 3, 1.6, 'right'), (690, 196, 'start', 3, .6, 'bug'),
         (239, 68, 'middle', 4, .4, 'free'), (239, 268, 'middle', 4, 1.2, 'held'), (734, 72, 'middle', 4, 1.8, 'check'), (734, 414, 'middle', 4, 2.2, 'check2'),
         (170, 72, 'middle', 5, .4, 'cover'), (500, 398, 'middle', 5, 1, 'chocks'), (830, 72, 'middle', 5, 1.6, 'seat'), (170, 398, 'middle', 5, .6, 'cover2'), (830, 398, 'middle', 5, 1.8, 'seat2'),
         (820, 76, 'middle', 6, .4, 'board'), (440, 130, 'middle', 6, 1, 'show'), (820, 408, 'middle', 6, 1.8, 'all')]
    o.append(labels('tg', L, {k: 'sm' for k in ('say', 'say2', 'lock', 'pit', 'plug', 'chock', 'bug', 'check2', 'cover2', 'seat2', 'pin', 'zero', 'right')}))
    return wrap_svg(''.join(o))


FOLD = smooth((0, 0), (.12, 0), (.42, 88), (.62, 88), (.9, 0), (1, 0))
shake = lambda t: .9 * math.sin(t * 2 * math.pi * 14) * (1 if .12 < t < .4 else 0)
bang = lambda t: 25 * math.tanh(3.2 * math.sin(2 * math.pi * t) + 1.4 * math.sin(6 * math.pi * t + .6))
chk = smooth((0, 0), (.08, 0), (.25, 1), (.35, 1), (.6, -1), (.7, -1), (.88, 0), (1, 0))
cover = smooth((0, 0), (.3, 0), (.5, 1), (.92, 1), (.96, 1), (1, 0))
CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'tg-s{k}', [k]) for k in range(1, 7)),
    f'{S} .tg-w{{font-size:15px;font-weight:800;fill:#FFFFFF;stroke:none}}{S} .tg-n{{font-size:13px;fill:#F3F0E8;stroke:none}}',
    ''.join(f'{S} .tg-r{i}{{transform:rotate(calc(var(--a) * {(-.5, .6, .5, -.6)[i]}));animation:tg-wave 1.5s {-1.5 + i * .27:.2f}s ease-in-out infinite alternate}}' for i in range(4)), '@keyframes tg-wave{from{transform:rotate(calc(var(--a) * -1))}to{transform:rotate(var(--a))}}',
    ''.join(loop(f'tg-{n}{p}', lambda t, f=f, g=g: f'transform:rotate({g(f(t)):.2f}deg)', r, 8, 60) for n, f, r in (('f', FOLD, .27),) for p, g in (('a', lambda a: -a), ('u', lambda a: brace(a)[0]), ('l', lambda a: brace(a)[1]))),
    ''.join(f'{S} .tg-n{p}{{transform:rotate({g:.2f}deg)}}' for p, g in (('a', 0), ('u', brace(0)[0]), ('l', brace(0)[1]))),
    f'{S} .tg-zero{{transform:rotate(-140deg)}}', loop('tg-ias', lambda t: f'transform:rotate({-140 + 280 * smooth((0, 0), (.08, 0), (.6, 130), (.92, 130), (1, 0))(t) / 200:.1f}deg)', .7, 8),
    f'{S} .tg-press{{animation:tg-press .5s ease-in-out infinite alternate}}@keyframes tg-press{{to{{transform:translateX(-5px)}}}}',
    loop('tg-bang', lambda t: f'transform:rotate({bang(t):.1f}deg)', .25, 3.2), loop('tg-check', lambda t: f'transform:rotate({26 * chk(t):.1f}deg)', .3, 6), loop('tg-yoke', lambda t: f'transform:translateX({-16 * chk(t):.1f}px)', .3, 6),
    f'{S} .tg-fan{{animation:tg-fan 5s linear infinite}}@keyframes tg-fan{{to{{transform:rotate(360deg)}}}}', loop('tg-cover', lambda t: f'transform:translate({100 * cover(t):.1f}px,{108 * cover(t):.1f}px) scale({1 - .62 * cover(t):.3f})', .42, 9, extra='transform-origin:170px 210px;'),
    loop('tg-arm', lambda t: f'transform:rotate({4 * math.sin(2 * math.pi * t):.1f}deg)', 0, 3, extra='transform-origin:10px -96px;'),
    ''.join(loop(f'tg-c{i}', lambda t, a=.06 + i * .1: f'opacity:{smooth((0, 0), (a, 0), (a + .04, 1), (.95, 1), (1, 0))(t):.2f}', .8, 9) for i in range(6)),
    ''.join(f'{S}:not(.c{k}) .tg-s{k} *{{animation:none}}' for k in range(1, 7)),
])

ENTRY = """{ id: 'tags', cls: 'an-tags', ms: 10000, words: ['remove-before-flight', 'gear-pin', 'gust-lock', 'chocks', 'walk-around'], title: t('Red tags, pins and covers'), steps: [
      [t('Red means: take it off'), t('A parked aircraft wears covers, plugs and pins that protect it or keep it from moving. Each one has a long red ribbon that says “Remove before flight”. It flutters in the wind, so nobody can miss it. The words are in English all over the world.')],
      [t('Pins in the landing gear'), t('On the ground, a steel pin goes through the brace of a leg, so the leg cannot fold by accident while the aircraft is towed or repaired. If a pin is forgotten, the wheels will not come up after take-off, and the pilots usually have to turn back.')],
      [t('Covers on the speed tubes'), t('The pitot tubes measure the speed. Insects like to nest in them, and dust and rain can block them too, so they get covers. If a cover stays on, no moving air gets in and the speed dial shows far too little, or nothing at all.')],
      [t('Locks on the controls'), t('Wind can slam the rudder and the elevator from side to side and break them. A lock holds them still. With the lock on, the pilot cannot raise the nose for take-off. That is why pilots move every control all the way before they go.')],
      [t('Covers, chocks and seat pins'), t('Covers keep birds, leaves and rain out of the engines. Chocks stop the wheels rolling. In a military jet, pins make the ejection seat safe on the ground, so that nobody can fire it by accident.')],
      [t('Counting them back'), t('Before the flight, somebody walks round the aircraft and takes everything off. The pins are counted and go back to their own place. On many airliners the ground crew hold them up for the pilots to see. One empty place on the board means: stop and look for it.')]] },"""

LABELS = ("tg_red: t('A red ribbon'), tg_say: t('“Remove before flight”:'), tg_say2: t('take this off before you fly'), tg_lock: t('Rudder lock'), tg_pit: t('Pitot cover'), tg_plug: t('Engine plugs'), tg_chock: t('Chocks'), "
          "tg_gnd: t('On the ground: pin in'), tg_stay: t('The leg cannot fold'), tg_air: t('In the air: pin out'), tg_fold: t('The leg folds up'), tg_pin: t('Gear pin'), "
          "tg_on: t('Cover left on: no air gets in'), tg_off: t('Cover off: the air presses in'), tg_zero: t('No speed'), tg_right: t('Right speed'), tg_bug: t('Keeps out insects, dust and rain'), "
          "tg_free: t('No lock: the wind slams it'), tg_held: t('Locked: it stays still'), tg_check: t('Lock off: move every control'), tg_check2: t('Pull the wheel: the elevator goes up'), "
          "tg_cover: t('Engine cover'), tg_cover2: t('Off before the engine starts'), tg_chocks: t('Chocks hold the wheel'), tg_seat: t('Ejection seat'), tg_seat2: t('The pin blocks the handle'), "
          "tg_board: t('A place for every pin'), tg_show: t('Shown to the pilots'), tg_all: t('All six are back: ready')")

TERMS = [
    ('remove-before-flight', 'Airport and safety', 'Remove before flight', 'The words on the red ribbons of covers, pins and locks that must come off before an aircraft flies.', None, ['Remove before flight', 'red ribbon']),
    ('gear-pin', 'Airport and safety', 'Gear pin', 'A steel pin pushed through a landing gear leg on the ground, so that the leg cannot fold by accident.', None, ['gear pin', 'gear pins']),
    ('gust-lock', 'Airport and safety', 'Gust lock', 'A lock that holds the rudder, elevator or ailerons still on a parked aircraft, so that the wind cannot slam them about.', None, ['gust lock', 'control lock']),
    ('chocks', 'Airport and safety', 'Chocks', 'Blocks put in front of and behind a wheel to stop a parked aircraft from rolling.', None, ['chocks']),
]

DEEP = r"""{
      eqs: [
        ['q = ½ ρ V²', t('Pressure of the wind'), t('q equals one half rho V squared'),
          t('Twice the wind speed gives four times the pressure. This is why a gust can break a surface that a breeze only moves.')],
        ['F = q S C', t('Force on a control surface'), t('F equals q times S times C'),
          t('S is the area of the surface. C is about 1.2 when the wind hits a flat plate square on.')],
        ['M = F d', t('Turning force at the hinge'), t('M equals F times d'),
          t('d is the distance from the hinge to the middle of the force. The lock has to hold this turning force.')],
        ['V = √(2 Δp ÷ ρ)', t('Speed from the pitot tube'), t('V equals the square root of two delta p divided by rho'),
          t('Δp is the difference between the pressure in the pitot tube and the still air outside. With a cover on, Δp stays close to zero, and so does the speed shown.')],
        ['p = p₁ p₂ p₃', t('The chance that every check misses'), t('p equals p one times p two times p three'),
          t('This holds only when the checks do not depend on each other. If one person trusts the other to have looked, the second check is worth little.')]],
      sym: [['q', t('Pressure of the wind'), 'Pa'], ['ρ', t('Air density'), 'kg/m³'], ['V', t('Wind speed or airspeed'), 'm/s'], ['F', t('Force'), 'N'], ['S', t('Area of the surface'), 'm²'], ['C', t('Force coefficient'), '–'],
        ['M', t('Turning force at the hinge'), 'N·m'], ['d', t('Distance from the hinge'), 'm'], ['Δp', t('Pressure difference'), 'Pa'], ['p', t('Chance of missing something'), '–']],
      words: t('Forgotten covers and pins have caused real incidents, some of them with large airliners. Afterwards, investigators often find the same thing: the item was easy to see, but every person thought that somebody else had checked. So good procedures count the items, write them down and let a second person look separately.'),
      exH: t('Worked example: a gust on a parked trainer'),
      ex: [t('A gust of 45 kt is 23.2 m/s. At sea level q = ½ × 1.225 × 23.2² = 328 Pa.'),
        t('The rudder has an area of 1.1 m². F = 328 × 1.1 × 1.2 = 433 N, about the weight of 44 kg.'),
        t('The force acts 0.25 m behind the hinge, so M = 433 × 0.25 = 108 N·m.'),
        t('At 90 kt all of this would be four times as large: 433 N·m.')],
      calc: { note: t('Wind square on to the surface, at sea level, with C = 1.2. The force acts halfway between the hinge and the edge. The values start at the worked example.'),
        inputs: [{ k: 'v', label: t('Gust'), min: 10, max: 100, step: 5, val: 45, unit: 'kt' },
          { k: 's', label: t('Area of the surface'), min: 0.5, max: 10, step: 0.1, val: 1.1, unit: 'm2' },
          { k: 'c', label: t('Depth of the surface, front to back'), min: 0.3, max: 2, step: 0.1, val: 0.5, unit: 'mr' }],
        run: (x, U) => { const r = U.P.gust(x.v * 1852 / 3600, x.s, x.c);
          return { rows: [[t('Pressure of the wind'), U.nf(r.q, 0) + ' Pa'], [t('Force on the surface'), U.nf(r.f, 0) + ' N'], [t('The same as the weight of'), U.nf(r.f / 9.81, 0) + ' kg'], [t('Turning force at the hinge'), U.nf(r.m, 0) + ' N·m']],
            warn: r.m > 300, say: r.m > 300 ? t('Far more than a person can hold with the controls. The lock has to do it.') : r.m > 60 ? t('Hard to hold by hand. A lock is needed.') : t('A gentle load, but it can still swing a free surface to and fro.') }; } },
      src: [[t('ATSB: pitot probe covers left on an airliner, 2018 (AO-2018-053)'), 'https://www.atsb.gov.au/sites/default/files/media/5780947/ao-2018-053-final.pdf', t('no airspeed after take-off')],
        [t('ATSB: landing gear pins not removed, 2021 (AO-2021-026)'), 'https://atsb.gov.au/sites/default/files/media/5780412/ao-2021-026-final.pdf', t('two of five pins stayed in')],
        [t('NTSB: take-off with the gust lock on, 2014 (ERA14MA271)'), 'https://www.ntsb.gov/investigations/Pages/ERA14MA271.aspx', t('the control check was not done')],
        [t('FAA: Pilot’s Handbook of Aeronautical Knowledge, chapter 8 (Flight Instruments)'), 'https://www.faa.gov/sites/faa.gov/files/10_phak_ch8.pdf', t('blocked pitot tubes')]] }"""

QUIZ = r"""[
  [t('What does a red ribbon on a parked aircraft mean?'), t('Take this off before the flight.'),
   [t('The aircraft is sold.'), t('The paint is wet.'), t('The aircraft has won a race.')],
   t('It marks covers, pins and locks that must not fly along.'), 1],
  [t('What does a gear pin do?'), t('It stops a landing gear leg from folding on the ground.'),
   [t('It holds the tyre on the wheel.'), t('It locks the brakes.'), t('It fixes the seat to the floor.')],
   t('If it stays in, the leg cannot fold after take-off either.'), 2],
  [t('What happens if the covers stay on the pitot tubes?'), t('The speed dials show far too little or nothing.'),
   [t('The engines stop.'), t('The wheels will not come up.'), t('The radio does not work.')],
   t('The dials need the pressure of the moving air, and the cover keeps it out.'), 3],
  [t('Why do pilots move every control all the way before take-off?'), t('To be sure that no lock is left on and all controls are free.'),
   [t('To warm up their arms.'), t('To greet the ground crew.'), t('To save fuel.')],
   t('With a lock on, the nose cannot be raised for take-off.'), 4],
  [t('Why are the pins counted before a flight?'), t('So that none is left on the aircraft.'),
   [t('Because they are made of gold.'), t('To know how many wheels there are.'), t('To choose the runway.')],
   t('One empty place on the board shows at once that a pin is missing.'), 6]]"""

if __name__ == '__main__':
    install('tags', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
