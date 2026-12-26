"""How it works: propellers (an-prop). A blade is a wing that goes round (step 1), why it is twisted (2), fine and coarse
pitch (3), the hub that turns the blades by itself (4), why the nose pulls to one side (5) and feathering (6).

    python3 tools/drawings/lesson_prop.py

The aircraft come from trainer.py and turboprop.py. Angles follow the worked example in the Go deeper part: a propeller of
1.9 m at 2,400 turns a minute, at 110 kt. The base transforms show the point of each step with animations switched off.
"""
import math
import re

import trainer as tr
import turboprop as tp
from lesson_forces import P, Q, C
from lessonkit import (N, SKIN, WING, FIN, NAC, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, GREY, sky, cloud, labels, step_css, show_css,
                       arrow, force, naca, wrap_svg, install)

S = '.an.an-prop'
CARD, STEEL, BLADE = '#FFFDF8', '#B9C6CE', '#2A3F4E'
AF = naca(0, 0, 1, m=.045, t=.12, n=24)
VT, V = math.pi * 1.9 * 40, 110 * 1852 / 3600          # tip speed and airspeed of the example, m/s
phi = lambda r: math.degrees(math.atan2(V, VT * r))   # the angle of the path of a blade section at r (0 to 1)


def art(svg, tag):
    """The aircraft of a drawing without its ground, hidden parts, words and propeller; ids get their own names."""
    s = svg[svg.index('>') + 1:svg.rindex('</svg>')]
    s = re.sub(r'<g class="sk-prop".*?</g>', '', s, flags=re.S)
    s = re.sub(r'<g class="sk-bg"[^>]*>.*?</g>', '', s, flags=re.S)
    s = re.sub(r'<(\w+)[^>]*class="sk-bg[^"]*"[^>]*></\1>', '', s)
    s = re.sub(r'<(rect|path|circle|polygon|ellipse)[^>]*stroke-dasharray[^>]*></\1>', '', s)
    s = re.sub(r'<g [^>]*font[^>]*>(?:(?!</g>).)*<text.*?</g>', '', s, flags=re.S)
    s = re.sub(r'<text.*?</text>', '', s, flags=re.S)
    for i in set(re.findall(r'id="([^"]+)"', s)):
        s = s.replace(f'id="{i}"', f'id="{tag}{i}"').replace(f'url(#{i})', f'url(#{tag}{i})')
    return s


def section(cx, cy, c, beta, fill='url(#prst)', st=N, w=2.2, extra=''):
    """A blade cut through. It moves down and the aircraft to the right; its nose points down, turned forward by beta."""
    b = math.radians(beta)
    ux, uy, nx, ny = math.sin(b), math.cos(b), math.cos(b), -math.sin(b)
    pt = lambda p: (cx + c * (ux * (.4 - p[0]) - nx * p[1]), cy + c * (uy * (.4 - p[0]) - ny * p[1]))
    pts = [pt(u) for _, u, l in reversed(AF)] + [pt(l) for _, u, l in AF[1:]]
    return P('M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + ' Z', fill, st, w, extra)


def blade(r, w, fill='url(#prbl)', tip=YELLOW):
    """One blade seen from the front, pointing up from (0, 0), r long."""
    y = lambda k: f'{-r * k:.1f}'
    return (P(f'M{-w * .3:.1f},{y(.08)} C{-w * .5:.1f},{y(.25)} {-w * .62:.1f},{y(.4)} {-w * .55:.1f},{y(.7)} L{-w * .36:.1f},{y(.95)} Q0,{y(1.03)} {w * .3:.1f},{y(.95)} C{w * .42:.1f},{y(.7)} {w * .42:.1f},{y(.4)} {w * .3:.1f},{y(.08)} Z', fill, w=2)
            + (P(f'M{-w * .43:.1f},{y(.86)} L{-w * .36:.1f},{y(.95)} Q0,{y(1.03)} {w * .3:.1f},{y(.95)} L{w * .36:.1f},{y(.86)} Z', tip, w=1.6) if tip else ''))


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    return ('<defs>' + lin('prst', 0, (0, '#8FA1AD'), (.5, '#EEF2F4'), (1, '#A9B8C1')) + lin('prbl', 0, (0, '#1E3341'), (.45, '#5A7180'), (1, '#223744'))
            + lin('prtube', 1, (0, '#7D909D'), (.3, '#F4F7F8'), (.6, '#C2CDD4'), (1, '#64798A')) + lin('prspin', 1, (0, '#C2CDD4'), (.35, '#FFFFFF'), (1, '#8296A3')) + '</defs>')


def small(x, y, k, cls='', rot=0):
    """The trainer from the side with its propeller blur; (x, y) is the middle of the propeller."""
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({k}) translate(-944,-203)">{art(tr.side(), "pr")}</g>'


def edge(x, y, r, cls):
    """A turning propeller seen from the side: two blades that shorten and stretch."""
    b = f'<ellipse cx="0" cy="{-r / 2}" rx="{r * .045:.1f}" ry="{r / 2}" fill="{BLADE}"></ellipse>'
    return (f'<g transform="translate({x},{y})"><ellipse rx="{r * .07:.1f}" ry="{r}" fill="{GREY}" fill-opacity=".3"></ellipse><g class="{cls}">{b}<g transform="scale(1,-1)">{b}</g></g></g>')


# ---------------------------------------------------------------- step 1: a wing that goes round
def one():
    k, px, py = .6, 560, 236
    o = [cloud(70, 90, 1.2), cloud(420, 70, 1)]
    for i in range(7):                                   # the stream narrows and runs faster behind the propeller
        d = -54 + 18 * i
        o.append(f'<path class="bead" d="M700,{py + d * 1.5:.0f} C640,{py + d * 1.45:.0f} 600,{py + d * 1.15:.0f} {px},{py + d}" stroke="#4E86A6" stroke-width="5.5" fill="none" stroke-linecap="round"></path>'
                 f'<path class="bead fast" d="M{px},{py + d} C500,{py + d * .84:.0f} 420,{py + d * .8:.0f} 20,{py + d * .8:.0f}" stroke="#4E86A6" stroke-width="5.5" fill="none" stroke-linecap="round"></path>')
    o += [small(px, py, k), edge(px, py, 58, 'pr-edge'), P(f'M{px + 9},{py - 4} L{px + 14},{py} L{px + 9},{py + 4}', w=1), force(px + 16, py, px + 104, py, RUST)]
    # the cut-through blade in the card
    o += [Q(716, 40, 268, 360, CARD, 16, 2.6), P(f'M{px + 4},{py - 40} L716,84 M{px + 4},{py - 34} L716,372', st=N, w=1.4, extra='stroke-dasharray="5 6"')]
    o += [arrow(782, 112, 782, 206, color=BLUE, w=5, head=16), section(832, 232, 168, 31), force(850, 226, 946, 200, RUST)]
    o.append(''.join(f'<path class="flow" d="M{x},{370 - i * 2} C{x + 2},320 {x + 2 + e},280 {x + 14 + e},{230} S{x - 6 + e},150 {x - 14 + e},118" stroke="{BLUE}" stroke-width="2.6" fill="none"></path>' for i, (x, e) in enumerate(((876, 26), (900, 28)))))
    return ''.join(o)


# ---------------------------------------------------------------- step 2: twist
RR = ((.25, BLUE), (.5, GREEN), (1, RUST))


def two():
    cx, cy, r = 236, 226, 176
    o = [cloud(40, 70, 1), Q(478, 40, 506, 360, CARD, 16, 2.6)]
    arc = ''
    for k, c in RR:                                      # the way three points of a blade cover in the same moment
        R, a = r * k, math.radians(62)
        x, y = -R * math.sin(a), -R * math.cos(a)
        arc += P(f'M{x:.1f},{y:.1f} A{R},{R} 0 0 1 0,{-R}', st=c, w=8, extra='stroke-linecap="round"') + C(0, f'{-R:.1f}', 8, c, 2.4)
    o += [f'<g transform="translate({cx},{cy})">' + ''.join(f'<circle r="{r * k}" fill="none" stroke="{c}" stroke-width="1.6" stroke-dasharray="4 7"></circle>' for k, c in RR)
          + f'<g class="pr-disc">{blade(r, 36)}<g transform="rotate(180)">{blade(r, 36)}</g>{arc}</g>' + C(0, 0, 21, 'url(#prspin)', 2.6) + '</g>']
    for i, (k, c) in enumerate(RR):
        x, y = 574 + i * 156, 214
        f, L = math.radians(phi(k)), 40 + 62 * k
        dx, dy = math.sin(f), math.cos(f)
        o.append(P(f'M{x - dx * 104:.1f},{y - dy * 104:.1f} L{x + dx * 92:.1f},{y + dy * 92:.1f}', st=c, w=2.4, extra='stroke-dasharray="4 7"') + section(x, y, 118, phi(k) + 4)
                 + arrow(x + dx * 58, y + dy * 58, x + dx * (58 + L * .55), y + dy * (58 + L * .55), color=c, w=6, head=16))
        if i:
            o.append(P(f'M{x - 78},84 V372', st='#D9D2C2', w=2))
    return ''.join(o)


# ---------------------------------------------------------------- step 3: fine and coarse pitch
LANES = ((112, 92, 14, 'a'), (322, 214, 32, 'b'))
X0 = 262


def three():
    o = [cloud(420, 60, .8), cloud(820, 250, .9)]
    for y, lam, beta, n in LANES:
        A, W = 58, 3 * lam
        pts = [(X0 + W * i / 150, y + A * math.cos(2 * math.pi * 3 * i / 150)) for i in range(151)]
        o += [C(96, y, 74, CARD, 3), P(f'M96,{y - 60} V{y + 62}', st=GREY, w=2, extra='stroke-dasharray="4 6"'), section(96, y, 108, beta),
              P('M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts), st='#FFFFFF', w=7), P(f'M{X0},{y} H{X0 + W}', st=GREY, w=2, extra='stroke-dasharray="4 8"'),
              f'<path class="pr-coil-{n}" d="M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + f'" pathLength="100" stroke-dasharray="100 100" fill="none" stroke="{RUST if n == "b" else BLUE}" stroke-width="5" stroke-linecap="round"></path>',
              P(f'M{X0},{y + 76} H{X0 + lam} M{X0},{y + 68} V{y + 84} M{X0 + lam},{y + 68} V{y + 84}', w=3),
              f'<g class="pr-go-{n}">{small(0, y, .15)}{edge(0, y, 58, "pr-slow")}</g>']
    return ''.join(o)


# ---------------------------------------------------------------- step 4: the hub that turns the blades
def four():
    cx, cy = 372, 220
    bl = lambda: ('<g class="pr-wide">' + P('M-26,-62 C-40,-96 -46,-130 -44,-240 H36 C42,-140 38,-96 26,-62 Z', 'url(#prbl)', w=2.4) + '</g>' + Q(-15, -44, 30, 32, 'url(#prst)', 4, 2.2) + Q(-24, -74, 48, 34, 'url(#prst)', 5, 2.4) + P('M-30,-52 H30 M-30,-46 H30', w=2))
    o = [cloud(30, 80, 1),
         P(f'M0,{cy - 30} H262 V{cy + 30} H0 Z', 'url(#prtube)', w=2.6), P(f'M0,{cy - 9} H300 V{cy + 9} H0 Z', '#E5A94F', w=2), f'<path class="pr-oil" d="M0,{cy} H300" stroke="#FFF1CF" stroke-width="4" stroke-dasharray="4 16" stroke-linecap="round"></path>',
         f'<g transform="translate({cx},{cy})">{bl()}<g transform="scale(1,-1)">{bl()}</g></g>',
         P(f'M262,{cy - 48} H446 C540,{cy - 46} 590,{cy - 20} 604,{cy} C590,{cy + 20} 540,{cy + 46} 446,{cy + 48} H262 Z', '#DCE4E8', w=3), P(f'M274,{cy - 37} H444 C520,{cy - 36} 566,{cy - 18} 582,{cy} C566,{cy + 18} 520,{cy + 36} 444,{cy + 37} H274 Z', '#F6F3EA', w=1.8),
         # the oil pushes the piston forward against a spring; the rod turns the pins at the foot of each blade
         Q(430, cy - 30, 116, 60, '#FBFAF5', 5, 2.4), f'<rect class="pr-fill" x="432" y="{cy - 28}" width="56" height="56" fill="#E5A94F"></rect>', P(f'M300,{cy - 7} H432 V{cy + 7} H300 Z', '#E5A94F', w=1.6),
         f'<g class="pr-spring">{P("M488," + str(cy - 20) + "".join(f" L{493 + 7 * i},{cy + (20 if i % 2 == 0 else -20)}" for i in range(8)), st=GREY, w=3.4)}</g>',
         f'<g class="pr-pist">{Q(478, cy - 29, 14, 58, STEEL, 3, 2.4)}{P(f"M480,{cy - 17} H372 M480,{cy + 17} H372", st=N, w=8)}{P(f"M480,{cy - 17} H372 M480,{cy + 17} H372", st=STEEL, w=4)}{C(372, cy - 17, 7, ORANGE, 2)}{C(372, cy + 17, 7, ORANGE, 2)}</g>']
    # the rev counter and the way the aircraft flies
    gx, gy, r = 846, 122, 82
    at = lambda v: math.radians(-130 + 260 * v / 30)
    tick = ''.join(P(f'M{gx + (r - 8) * math.sin(at(v)):.1f},{gy - (r - 8) * math.cos(at(v)):.1f} L{gx + (r - 20) * math.sin(at(v)):.1f},{gy - (r - 20) * math.cos(at(v)):.1f}', st='#F3F0E8', w=3) for v in range(0, 31, 5))
    o += [C(gx, gy, r, '#1B2A35', 4), tick, P(f'M{gx + 66 * math.sin(at(21)):.1f},{gy - 66 * math.cos(at(21)):.1f} A66,66 0 0 1 {gx + 66 * math.sin(at(27)):.1f},{gy - 66 * math.cos(at(27)):.1f}', st='#4FD07F', w=6),
          f'<g class="pr-rev" style="transform-origin:{gx}px {gy}px">{P(f"M{gx - 5},{gy + 12} L{gx},{gy - 58} L{gx + 5},{gy + 12} Z", "#F3F0E8", w=0)}</g>', C(gx, gy, 8, STEEL, 2),
          Q(706, 252, 280, 148, CARD, 14, 2.6), f'<clipPath id="prc4"><rect x="708" y="254" width="276" height="144" rx="12"></rect></clipPath><g clip-path="url(#prc4)">{P("M706,372 Q780,352 846,370 T990,362 V400 H706 Z", "#B9CBA6", w=0)}<g class="pr-att" style="transform-origin:846px 322px">{small(912, 324, .15)}{edge(912, 324, 15, "pr-edge")}</g></g>']
    return ''.join(o)


# ---------------------------------------------------------------- step 5: the nose pulls to one side
def five():
    o = [cloud(40, 110, 1.1), cloud(330, 380, 1), cloud(470, 110, .8)]
    air = art(tr.top(), 'pt')
    # seen from above, nose up
    o.append(f'<path d="M300,430 V20" stroke="{GREY}" stroke-width="2.6" stroke-dasharray="10 10"></path><g transform="translate(300,236)"><g class="pr-yaw"><g transform="rotate(-90) scale(1.28) translate(-520,-170)">{air}'
             f'<g class="pr-rud" style="transform-origin:404px 170px">{P("M404,167 H380 L382,173 H404 Z", ORANGE, w=1.6)}</g><rect x="625.5" y="143" width="3" height="54" rx="1.5" fill="{BLADE}"></rect></g>'
             + force(-24, -140, -24, -176, BLUE) + force(24, -140, 24, -206, RUST) + '</g></g>')
    o.append('<g class="pr-left">' + P('M262,40 Q214,52 184,88', st=RUST, w=6, extra='stroke-linecap="round"') + P('M186,66 L182,90 L206,86', st=RUST, w=6, extra='stroke-linecap="round" stroke-linejoin="round"') + '</g>')
    # the disc as the pilot sees it, and the climbing aircraft
    cx, cy, r = 800, 172, 112
    o += [Q(610, 22, 374, 380, CARD, 16, 2.6), P(f'M{cx},{cy - r} A{r},{r} 0 0 1 {cx},{cy + r} Z', RUST, w=0, extra='fill-opacity=".34"'), P(f'M{cx},{cy - r} A{r},{r} 0 0 0 {cx},{cy + r} Z', BLUE, w=0, extra='fill-opacity=".16"'),
          C(cx, cy, r, 'none', 2.4), f'<g transform="translate({cx},{cy})"><g class="pr-disc">{blade(r, 26)}<g transform="rotate(180)">{blade(r, 26)}</g></g>{C(0, 0, 15, "url(#prspin)", 2.4)}</g>']
    for s, a0, a1, c in ((1, 62, 112, RUST), (-1, 242, 292, BLUE)):
        pt = lambda a, q=r + 16: (cx + q * math.sin(math.radians(a)), cy - q * math.cos(math.radians(a)))
        (x0, y0), (x1, y1), (hx, hy), (ix, iy) = pt(a0), pt(a1), pt(a1 - 8, r + 5), pt(a1 - 8, r + 27)
        o.append(P(f'M{x0:.1f},{y0:.1f} A{r + 16},{r + 16} 0 0 1 {x1:.1f},{y1:.1f} M{hx:.1f},{hy:.1f} L{x1:.1f},{y1:.1f} L{ix:.1f},{iy:.1f}', st=c, w=6, extra='stroke-linecap="round" stroke-linejoin="round"'))
    return ''.join(o)


# ---------------------------------------------------------------- step 6: feathering
def six():
    o = [cloud(30, 80, 1), cloud(400, 410, 1)]
    X, Y = 45 * 1.16, -29 * 1.16                         # the propellers: the left one has stopped pulling
    props = (Q(X - 26, Y - 2.5, 52, 5, BLADE, 2.5, 0) + force(X, Y - 8, X, Y - 84, BLUE) + f'<g class="pr-m">{Q(-X - 26, Y - 2.5, 52, 5, RED, 2.5, 0)}{force(-X, Y + 100, -X, Y + 186, RED)}</g>'
             + f'<g class="pr-f">{Q(-X - 3, Y - 7, 6, 14, GREEN, 3, 0)}{force(-X, Y + 100, -X, Y + 126, GREEN)}</g>')
    o.append(f'<g transform="translate(270,220)"><g class="pr-swing"><g transform="rotate(-90) scale(1.16) translate(-520,-170)">{art(tp.top(), "pu")}</g>{props}</g></g>')
    for i, (y, beta, c) in enumerate(((30, 14, RED), (228, 88, GREEN))):
        cy = y + 104
        o.append(Q(560, y, 424, 182, CARD, 14, 2.6) + f'<clipPath id="prc6{i}"><rect x="562" y="{y + 2}" width="420" height="178" rx="12"></rect></clipPath><g clip-path="url(#prc6{i})">')
        for d in (-62, -42, -21, 0, 21, 42, 62):
            if i == 0:
                e = math.copysign(max(0, 66 - abs(d)) * .8 + abs(d), d or 1)
                o.append(f'<path class="flow" d="M984,{cy + d} H880 C830,{cy + d} 810,{cy + e:.0f} 770,{cy + e:.0f} C720,{cy + e:.0f} 690,{cy + e * 1.02:.0f} 556,{cy + e * 1.04:.0f}" stroke="{BLUE}" stroke-width="2.8" fill="none"></path>')
            else:
                e = math.copysign(max(0, 16 - abs(d) * .2) + abs(d), d or 1)
                o.append(f'<path class="flow" d="M984,{cy + d} H880 C840,{cy + d} 820,{cy + e:.0f} 772,{cy + e:.0f} C720,{cy + e:.0f} 700,{cy + d} 556,{cy + d}" stroke="{BLUE}" stroke-width="2.8" fill="none"></path>')
        if i == 0:
            o.append(''.join(f'<path class="pr-eddy" style="animation-delay:-{k * .5}s" d="M{740 - k * 44},{cy + (18 if k % 2 else -18)} m-13,0 a13,13 0 1 1 13,13 a8,8 0 1 1 6,-13" fill="none" stroke="{BLUE}" stroke-width="3" stroke-linecap="round"></path>' for k in range(4)))
        o.append(section(772, cy, 116, beta) + (force(752, cy, 610, cy, c) if i == 0 else force(700, cy, 660, cy, c)) + '</g>')
    return ''.join(o)


def svg():
    steps = (one, two, three, four, five, six)
    o = [sky(), defs()] + [f'<g class="pr-s{i + 1}">{f()}</g>' for i, f in enumerate(steps)]
    L = [(664, 206, 'middle', 1, .4, 'pull'), (250, 372, 'middle', 1, 1, 'back'), (850, 70, 'middle', 1, 1.4, 'cut'), (900, 180, 'middle', 1, 2, 'lift'), (782, 100, 'middle', 1, 1.8, 'turn'),
         (731, 72, 'middle', 2, .4, 'same'), (574, 356, 'middle', 2, .8, 'root'), (730, 356, 'middle', 2, 1.4, 'mid'), (886, 356, 'middle', 2, 2, 'tip'), (574, 382, 'middle', 2, .8, 'v1'), (730, 382, 'middle', 2, 1.4, 'v2'), (886, 382, 'middle', 2, 2, 'v3'), (236, 430, 'middle', 2, .3, 'time'),
         (620, 100, 'start', 3, .4, 'fine'), (620, 128, 'start', 3, .8, 'fine2'), (96, 210, 'middle', 3, .3, 'small'), (96, 420, 'middle', 3, 1.2, 'big'), (314, 424, 'start', 3, 1.4, 'turn1'), (982, 230, 'end', 3, 1.2, 'coarse'),
         (24, 176, 'start', 4, .4, 'oil'), (512, 306, 'middle', 4, 1, 'pist'), (440, 42, 'start', 4, 1.6, 'blade'), (846, 232, 'middle', 4, 2.2, 'rpm'),
         (164, 36, 'end', 5, 1.4, 'nose'), (800, 324, 'middle', 5, .4, 'down'), (800, 351, 'middle', 5, .8, 'view'), (322, 430, 'start', 5, 2, 'rud'), (800, 384, 'middle', 5, 1.2, 'when'),
         (772, 56, 'middle', 6, .4, 'mill'), (772, 254, 'middle', 6, 1.4, 'feat'), (270, 32, 'middle', 6, .8, 'stop')]
    o.append(labels('pr', L, {k: 'sm' for k in ('v1', 'v2', 'v3', 'turn', 'cut', 'view', 'when', 'fine2', 'turn1', 'small', 'big')}))
    o.append('<g class="pr-p1">' + labels('pr', [(846, 390, 'middle', 4, 0, 'climb')]) + '</g><g class="pr-p2">' + labels('pr', [(846, 390, 'middle', 4, 0, 'dive')]) + '</g>')
    return wrap_svg(''.join(o))


def loop(name, f, rest, dur, n=40, sel=None, extra=''):
    k = ''.join(f'{100 * i / n:.4g}%{{{f(i / n)}}}' for i in range(n + 1))
    return f'{S} .{sel or name}{{{extra}{f(rest)};animation:{name} {dur}s linear infinite}}@keyframes {name}{{{k}}}'


def smooth(*pts):
    def f(t):
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if t <= b:
                s = max(0, (t - a) / (b - a))
                return u + (v - u) * s * s * (3 - 2 * s)
        return pts[-1][1]
    return f


edgef = lambda t: f'transform:scaleY({math.cos(2 * math.pi * t):.3f})'
att = smooth((0, 0), (.08, 0), (.2, 1), (.44, 1), (.6, -1), (.88, -1), (1, 0))      # 1 climbing, -1 diving
rev = lambda t: 24 + 1.5 * (att(max(0, t - .05)) - att(t))                          # hundreds of turns a minute: it dips, then comes back
yaw = smooth((0, 0), (.12, 0), (.4, -15), (.56, -15), (.8, 0), (1, 0))
rud = smooth((0, 0), (.5, 0), (.62, 24), (.86, 12), (1, 0))
swing = smooth((0, 0), (.1, 0), (.28, -9), (.5, -9), (.72, -1.5), (.96, -1.5), (1, 0))
go = lambda t: min(1, t / .84)
CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'pr-s{k}', [k]) for k in range(1, 7)),
    f'{S} .bead{{stroke-dasharray:0 34;animation:pr-bead 1.1s linear infinite}}{S} .bead.fast{{stroke-dasharray:0 52;animation:pr-fast .9s linear infinite}}@keyframes pr-bead{{to{{stroke-dashoffset:-34}}}}@keyframes pr-fast{{to{{stroke-dashoffset:-104}}}}',
    loop('pr-edge', edgef, .04, .7, 20), loop('pr-slow', edgef, .04, 2.8, 20),
    f'{S} .pr-disc{{transform:rotate(58deg);animation:pr-disc 9s linear infinite}}@keyframes pr-disc{{from{{transform:rotate(0)}}to{{transform:rotate(360deg)}}}}',
    ''.join(f'{S} .pr-coil-{n}{{stroke-dashoffset:0;animation:pr-coil 10s linear infinite}}' + loop(f'pr-go-{n}', lambda t, w=3 * lam: f'transform:translateX({X0 + w * go(t):.1f}px)', 1, 10, 25) for y, lam, b, n in LANES), '@keyframes pr-coil{0%{stroke-dashoffset:100}84%,100%{stroke-dashoffset:0}}',
    f'{S} .pr-oil{{animation:pr-oil 1.6s linear infinite}}@keyframes pr-oil{{to{{stroke-dashoffset:-40}}}}',
    loop('pr-wide', lambda t: f'transform:scaleX({.52 - .3 * att(t):.3f})', .3, 10), loop('pr-pist', lambda t: f'transform:translateX({-24 * att(t):.1f}px)', .3, 10),
    loop('pr-fill', lambda t: f'transform:scaleX({(48 - 24 * att(t)) / 56:.3f})', .3, 10, extra='transform-box:fill-box;transform-origin:0 50%;'),
    loop('pr-spring', lambda t: f'transform:scaleX({(54 + 24 * att(t)) / 56:.3f})', .3, 10, extra='transform-box:view-box;transform-origin:545px 220px;'),
    loop('pr-rev', lambda t: f'transform:rotate({-130 + 260 * rev(t) / 30:.1f}deg)', .3, 10, 80), loop('pr-att', lambda t: f'transform:rotate({-15 * att(t):.1f}deg)', .3, 10),
    loop('pr-p1', lambda t: f'opacity:{1 if att(t) > .5 else 0}', .3, 10), loop('pr-p2', lambda t: f'opacity:{1 if att(t) < -.5 else 0}', .3, 10),
    loop('pr-yaw', lambda t: f'transform:rotate({yaw(t):.1f}deg)', .45, 10), loop('pr-rud', lambda t: f'transform:rotate({-rud(t):.1f}deg)', .45, 10), loop('pr-left', lambda t: f'opacity:{1 if .14 < t < .58 else 0}', .45, 10),
    loop('pr-m', lambda t: f'opacity:{1 if t < .56 else 0}', .4, 11), loop('pr-f', lambda t: f'opacity:{0 if t < .56 else 1}', .4, 11),
    loop('pr-swing', lambda t: f'transform:rotate({swing(t):.1f}deg)', .4, 11),
    f'{S} .pr-eddy{{opacity:.7;animation:pr-eddy 2s linear infinite}}@keyframes pr-eddy{{from{{transform:translateX(30px);opacity:0}}30%{{opacity:.9}}to{{transform:translateX(-30px);opacity:0}}}}',
    ''.join(f'{S}:not(.c{k}) .pr-s{k} *{{animation:none}}' for k in range(1, 7)),
])

ENTRY = """{ id: 'prop', cls: 'an-prop', ms: 10500, words: ['prop-pitch', 'constant-speed', 'p-factor', 'windmilling', 'feathering', 'piston-engine'], title: t('How a propeller works'), steps: [
      [t('A wing that goes round'), t('Cut through a propeller blade and you see the shape of a wing. As the blade turns, it makes lift too, but this lift points forward. That is the thrust. The blades push air backwards, and the air pushes the aircraft forwards.')],
      [t('Why the blades are twisted'), t('In one turn the tip has to go much further than the part near the hub, so it moves much faster. The aircraft moves forward just as fast everywhere. So every part of the blade meets the air from a different side. The twist gives each part the right angle.')],
      [t('Small bites and big bites'), t('With a fine pitch the blades are nearly flat to the direction they turn in and take small bites of air, like the low gear of a bicycle. That suits take-off. With a coarse pitch the aircraft moves further with every turn, like in a high gear. That suits cruise.')],
      [t('Blades that change their angle'), t('On many aircraft the blades can turn in the hub. In this one, oil pushes a piston that turns them. A governor keeps the number of turns steady: when the aircraft climbs, it makes the pitch finer, and in a dive it makes it coarser. The pilot chooses the speed with a lever.')],
      [t('Why the nose pulls to one side'), t('With the nose high and full power, the blade going down meets the air at a bigger angle than the blade going up, so that side pulls harder. Seen from the seat most propellers turn clockwise, so the nose swings left. The pilot pushes the right pedal. The turning force of the engine and the swirling air behind the propeller add to it.')],
      [t('When an engine stops'), t('The air keeps turning the propeller of a stopped engine, like a windmill. That makes a lot of drag and pulls the aircraft to that side. So the blades are turned edge-on to the air, which is called feathering. The propeller stops and slips through the air.')]] },"""

LABELS = ("pr_pull: t('Thrust'), pr_back: t('The air is pushed back'), pr_cut: t('A blade, cut through'), pr_lift: t('Lift, forwards'), pr_turn: t('Turning'), "
          "pr_same: t('Forwards: 204 km/h everywhere'), pr_root: t('Near the hub'), pr_mid: t('Middle'), pr_tip: t('Tip'), pr_v1: t('215 km/h round'), pr_v2: t('430 km/h round'), pr_v3: t('860 km/h round'), pr_time: t('How far each part goes in the same time'), "
          "pr_fine: t('Fine pitch: for take-off'), pr_fine2: t('Both propellers turn equally fast'), pr_coarse: t('Coarse pitch: for cruise'), pr_small: t('Small angle'), pr_big: t('Large angle'), pr_turn1: t('One turn'), "
          "pr_oil: t('Oil from the engine'), pr_pist: t('Piston and spring'), pr_blade: t('The blades turn in the hub'), pr_rpm: t('Turns a minute: steady'), pr_climb: t('Climb: finer pitch'), pr_dive: t('Dive: coarser pitch'), "
          "pr_nose: t('Nose to the left'), pr_down: t('Going down: a bigger bite'), pr_view: t('Seen from the seat'), pr_rud: t('Right pedal: straight again'), pr_when: t('Most at low speed with full power'), "
          "pr_mill: t('Windmilling: a lot of drag'), pr_feat: t('Feathered: little drag'), pr_stop: t('The left engine has stopped')")

TERMS = [
    ('constant-speed', 'Engines', 'Constant-speed propeller', 'A propeller whose blades change their angle by themselves, so that the engine keeps turning at the speed the pilot has chosen.', None, ['constant-speed', 'governor']),
    ('p-factor', 'Engines', 'P-factor', 'The uneven pull of a propeller when the nose is high: the blade going down meets the air at a bigger angle and pulls harder than the blade going up, so the nose swings to one side.', None, ['P-factor']),
    ('windmilling', 'Engines', 'Windmilling', 'When the passing air turns the propeller or fan of a stopped engine, like a windmill. It makes a lot of drag.', None, ['windmilling', 'windmills', 'like a windmill']),
]

DEEP = r"""{
      eqs: [
        ['V_t = π D n', t('Speed of the blade tips'), t('V t equals pi times D times n'),
          t('In one turn the tip goes once round a circle of diameter D. n is the number of turns per second.')],
        ['φ = arctan(V ÷ (2π r n))', t('Angle of the path of a blade'), t('phi equals the arctangent of V divided by two pi r n'),
          t('Near the hub r is small, so the path is steep. At the tip it is nearly flat. The blade is twisted to follow it.')],
        ['J = V ÷ (n D)', t('Advance ratio'), t('J equals V divided by n times D'),
          t('How far the aircraft moves in one turn, compared with the diameter. Each blade angle works best at one value of J.')],
        ['M_t = √(V² + V_{t}²) ÷ a', t('Mach number of the tips'), t('M t equals the square root of V squared plus V t squared, divided by a'),
          t('The tip moves forward and round at the same time. Near the speed of sound a propeller gets very loud and loses thrust.')],
        ['T = η P ÷ V', t('Thrust from engine power'), t('T equals eta times P divided by V'),
          t('With the same power the thrust falls as the aircraft gets faster. That is why propellers pull best at low speed.')]],
      sym: [['V_t', t('Speed of the blade tips'), 'm/s'], ['D', t('Diameter of the propeller'), 'm'], ['n', t('Turns per second'), '1/s'], ['φ', t('Angle of the path'), '°'], ['V', t('Airspeed'), 'm/s'], ['r', t('Distance from the middle'), 'm'],
        ['J', t('Advance ratio'), '–'], ['M_t', t('Mach number of the tips'), '–'], ['a', t('Speed of sound'), 'm/s'], ['T', t('Thrust'), 'N'], ['η', t('Propeller efficiency'), '–'], ['P', t('Engine power'), 'W']],
      words: t('The blade angle is a little larger than the angle of the path. The difference is the angle of attack, only a few degrees, just as on a wing. A fixed propeller has the right angle at one speed only. A propeller that changes its angle stays close to the best value over a wide range of speeds, up to about 85% efficiency.'),
      exH: t('Worked example: a small trainer at 110 kt'),
      ex: [t('D = 1.9 m, 2,400 turns a minute, so n = 40 per second. V = 110 kt = 56.6 m/s.'),
        t('V_t = π × 1.9 × 40 = 239 m/s, or 860 km/h.'),
        t('φ at the tip = arctan(56.6 ÷ 239) = 13.3°. Halfway along the blade it is arctan(56.6 ÷ 119) = 25.4°.'),
        t('J = 56.6 ÷ (40 × 1.9) = 0.74, so the aircraft moves 1.41 m in every turn.'),
        t('M_t = √(56.6² + 239²) ÷ 340 = 0.72.'),
        t('T = 0.8 × 80,000 ÷ 56.6 = 1,130 N with 80 kW of power.')],
      calc: { note: t('At sea level in the standard atmosphere. The values start at the worked example.'),
        inputs: [{ k: 'd', label: t('Diameter of the propeller'), min: 1.5, max: 4, step: 0.1, val: 1.9, unit: 'mr' },
          { k: 'n', label: t('Turns per minute'), min: 800, max: 2800, step: 50, val: 2400, unit: 'rpm' },
          { k: 'v', label: t('Airspeed'), min: 0, max: 300, step: 5, val: 110, unit: 'kt' }],
        run: (x, U) => { const r = U.P.prop(x.d, x.n, x.v * 1852 / 3600);
          return { rows: [[t('Speed of the blade tips'), U.spd(r.vt)], [t('Mach number of the tips'), U.nf(r.m, 2)], [t('Path angle at the tip'), U.deg(r.tip)], [t('Path angle halfway'), U.deg(r.mid)], [t('Forwards in one turn'), U.nf(r.step, 2) + ' m'], [t('Advance ratio J'), U.nf(r.j, 2)]],
            warn: r.m >= 0.85, say: r.m >= 1 ? t('The tips would be faster than sound: very loud, and with much less thrust.') : r.m >= 0.85 ? t('The tips are close to the speed of sound. A larger propeller has to turn more slowly.') : t('The tips stay well below the speed of sound.') }; } },
      src: [[t('FAA: Pilot’s Handbook of Aeronautical Knowledge, chapter 5 (Aerodynamics of Flight)'), 'https://www.faa.gov/sites/faa.gov/files/07_phak_ch5_0.pdf', t('twist, torque and P-factor')],
        [t('FAA: Pilot’s Handbook of Aeronautical Knowledge, chapter 7 (Aircraft Systems)'), 'https://www.faa.gov/sites/faa.gov/files/09_phak_ch7.pdf', t('fixed and constant-speed propellers')],
        [t('FAA: Aviation Maintenance Technician Handbook, chapter 7 (Propellers)'), 'https://www.faa.gov/sites/faa.gov/files/09_amtp_ch7.pdf', t('the hub, the governor and feathering')],
        [t('NASA: Propeller thrust'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/propeller-thrust/', t('thrust from the change in air speed')],
        [t('SKYbrary: P Factor'), 'https://skybrary.aero/articles/p-factor', t('the uneven pull')]] }"""

QUIZ = r"""[
  [t('What is a propeller blade most like?'), t('A small wing whose lift points forward.'),
   [t('A screw that drills into the air.'), t('An oar that beats the air.'), t('A fan that cools the engine.')],
   t('Cut through a blade and you see the same shape as a wing.'), 1],
  [t('Why is a propeller blade twisted?'), t('The tip moves much faster than the part near the hub.'),
   [t('To make it stronger.'), t('To make it lighter.'), t('It bends like that in flight.')],
   t('Each part meets the air from a different side, so each part needs its own angle.'), 2],
  [t('Which pitch is best for take-off?'), t('A fine pitch: small bites of air.'),
   [t('A coarse pitch: big bites of air.'), t('Feathered blades.'), t('It makes no difference.')],
   t('It works like the low gear of a bicycle: the engine can turn fast at low speed.'), 3],
  [t('What does the governor of a propeller do?'), t('It changes the blade angle to keep the number of turns steady.'),
   [t('It steers the aircraft.'), t('It starts the engine.'), t('It cools the oil.')],
   t('In a climb it makes the pitch finer, in a dive coarser.'), 4],
  [t('Why are the blades of a stopped engine feathered?'), t('So that they slip through the air with little drag.'),
   [t('To make the engine start faster.'), t('To make more lift.'), t('To keep them warm.')],
   t('A propeller turned by the air makes a lot of drag on that side.'), 6]]"""

if __name__ == '__main__':
    install('prop', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
