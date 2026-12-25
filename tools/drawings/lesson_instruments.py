"""How it works: the flight instruments (an-inst). On the right, the six round dials of a light aircraft, which turn into
an airliner's screen in the last step; on the left, what they feel, cut open: the pitot tube, static port and the metal
capsules that swell and shrink with the pressure, and a gyro that holds still while the aircraft banks.

    python3 tools/drawings/lesson_instruments.py
"""
import math
import random

from lesson_forces import P, Q, C
from lessonkit import N, NAC, BLUE, RUST, ORANGE, YELLOW, GREEN, GREY, sky, labels, step_css, arrow, wrap_svg, install

FACE, CREAM, PANEL, DARK, BRASS = '#14212B', '#F3F0E8', '#2B3A45', '#33495A', '#C9963B'
R = 78
DX, DY = [485, 680, 875], [112, 312]
POS = {'asi': (0, 0), 'ai': (1, 0), 'alt': (2, 0), 'tc': (0, 1), 'hi': (1, 1), 'vsi': (2, 1)}
at = lambda k: (DX[POS[k][0]], DY[POS[k][1]])
pol = lambda x, y, r, a: (x + r * math.sin(math.radians(a)), y - r * math.cos(math.radians(a)))


def defs():
    st = lambda s: ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{p[0]}"' if p else '') + '></stop>' for o, c, *p in s)
    lin = lambda i, v, *s: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">{st(s)}</linearGradient>'
    diag = lambda i, *s: f'<linearGradient id="{i}" x1="0" y1="0" x2="1" y2="1">{st(s)}</linearGradient>'
    rad = lambda i, *s: f'<radialGradient id="{i}">{st(s)}</radialGradient>'
    tube = ((0, '#6F8290'), (.28, '#F4F7F8'), (.55, '#C2CDD4'), (1, '#64798A'))
    return ('<defs>' + lin('intube', 1, *tube) + lin('intubev', 0, *tube) + lin('inbody', 1, (0, '#E3E8EA'), (.25, '#FFFFFF'), (.6, '#EEEDE7'), (1, '#A3B2BB')) + lin('inwing', 1, (0, '#E8EDEF'), (1, '#93A5B0'))
            + lin('infin', 0, (0, '#27506B'), (1, '#152F42')) + lin('inglass', 1, (0, '#CDE6F1'), (1, '#6E9FB8')) + lin('inbrass', 1, (0, '#F1D28C'), (.5, '#D9AC50'), (1, '#9C6F22'))
            + lin('inpanel', 1, (0, '#43545F'), (.12, '#33434E'), (1, '#222F38')) + lin('insky', 1, (0, '#2F78B5'), (1, '#8FC4E6')) + lin('inearth', 1, (0, '#B07A4C'), (1, '#5F3D22'))
            + lin('inland', 1, (0, '#B4C3A8'), (1, '#8FA386')) + diag('inbez', (0, '#8D9BA5'), (.45, '#2C3942'), (1, '#0E161C')) + diag('inshine', (0, '#FFFFFF', .24), (.42, '#FFFFFF', .05), (.5, '#FFFFFF', 0))
            + rad('inshade', (0, '#000000', 0), (.8, '#000000', 0), (1, '#000000', .5)) + rad('inpuff', (0, '#FFFFFF', .9), (.6, '#FFFFFF', .5), (1, '#FFFFFF', 0)) + rad('inglow', (0, '#8FD0F5', .9), (1, '#8FD0F5', 0)) + '</defs>')


# ---- the six dials
def ticks(x, y, angles, r0=R - 14, r1=R - 6, w=2):
    return '<path d="' + ' '.join('M{:.1f},{:.1f} L{:.1f},{:.1f}'.format(*pol(x, y, r0, a), *pol(x, y, r1, a)) for a in angles) + f'" stroke="{CREAM}" stroke-width="{w}"></path>'


def num(x, y, a, s, r=R - 27):
    px, py = pol(x, y, r, a)
    return f'<text x="{px:.1f}" y="{py + 5:.1f}" text-anchor="middle" class="in-n">{s}</text>'


def arc(x, y, a0, a1, color, r=R - 4, w=5):
    (x0, y0), (x1, y1) = pol(x, y, r, a0), pol(x, y, r, a1)
    return f'<path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 {int(a1 - a0 > 180)} 1 {x1:.1f},{y1:.1f}" stroke="{color}" stroke-width="{w}" fill="none"></path>'


def hub(x, y):
    return C(x, y, 8, 'url(#inbez)', 1.4, '#0A1015') + C(x - 2, y - 2, 2, '#FFFFFF', 0, extra='opacity=".5"')


def needle(x, y, cls, ln=R - 20, w=4, color=CREAM):
    shape = f'M{x - w * .6},{y + 20} L{x - w},{y - ln * .55:.0f} L{x},{y - ln} L{x + w},{y - ln * .55:.0f} L{x + w * .6},{y + 20} Z'
    return f'<g class="{cls}" style="transform-origin: {x}px {y}px">' + P(shape, '#000000', w=0, extra='opacity=".35" transform="translate(3,4)"') + P(shape, color, '#0A1015', .8) + '</g>'


def dial(k, inner, ring):
    x, y = at(k)
    screws = ''.join(C(x + a * 75, y + b * 71, 6, 'url(#inbez)', 1, '#0A1015') + P(f'M{x + a * 75 - 3},{y + b * 71 - 3 * a * b} l6,{6 * a * b}', st='#0A1015', w=1.6) for a in (-1, 1) for b in (-1, 1))
    return (f'<g class="in-d in-{k}">{screws}' + C(x, y, R + 11, 'url(#inbez)', 1.6, '#0A1015') + C(x, y, R + 5, ring, 0) + C(x, y, R, FACE, 2, '#0A1015') + inner
            + C(x, y, R, 'url(#inshade)', 0) + C(x, y, R - 1, 'url(#inshine)', 0) + '</g>')


def horizon(x, y, w, h, ladder, cls):
    """Sky, ground and the pitch marks, turning about (x, y)."""
    far = f'M{x - w},{y} L{x - w * .6:.0f},{y - 5} L{x - w * .3:.0f},{y - 1} L{x - w * .05:.0f},{y - 7} L{x + w * .3:.0f},{y - 1} L{x + w * .65:.0f},{y - 6} L{x + w},{y} Z'
    lines = ' '.join(f'M{x - L},{y + d} H{x + L}' for d, L in ladder)
    return (f'<g class="{cls}" style="transform-origin: {x}px {y}px">' + Q(x - w, y - h, 2 * w, h, 'url(#insky)', 0, 0) + Q(x - w, y, 2 * w, h, 'url(#inearth)', 0, 0) + P(far, '#7E9B73', w=0)
            + P(f'M{x - w},{y} H{x + w}', st='#FFFFFF', w=3) + P(lines, st='#FFFFFF', w=2) + P(' '.join(f'M{x},{y} L{x + t},{y + h}' for t in (-150, -80, -34, 34, 80, 150)), st='#4A2F1A', w=1, extra='opacity=".6"') + '</g>')


def dials():
    o = []
    x, y = at('asi')
    ang = lambda v: 30 + (v - 40) * 2.5
    o.append(dial('asi', ticks(x, y, [ang(v) for v in range(40, 161, 5)], R - 13, R - 7, 1.4) + ticks(x, y, [ang(v) for v in range(40, 161, 10)], R - 17, R - 7, 2.4) + ''.join(num(x, y, ang(v), v, R - 30) for v in (40, 70, 100, 130, 160))
                  + arc(x, y, ang(45), ang(85), '#FFFFFF', R - 9, 4) + arc(x, y, ang(50), ang(125), '#3FA868') + arc(x, y, ang(125), ang(155), '#F0C23C') + arc(x, y, ang(154), ang(157), '#E0402E', R - 9, 14) + needle(x, y, 'in-na') + hub(x, y), BLUE))
    x, y = at('ai')
    bank = P(' '.join('M{:.1f},{:.1f} L{:.1f},{:.1f}'.format(*pol(x, y, R - 14, a), *pol(x, y, R - 4, a)) for a in (-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60)), st='#FFFFFF', w=2.2)
    o.append(dial('ai', f'<clipPath id="inai"><circle cx="{x}" cy="{y}" r="{R - 1}"></circle></clipPath><g clip-path="url(#inai)">{horizon(x, y, 140, 160, ((-14, 10), (-28, 22), (14, 10), (28, 22)), "in-hor")}'
                  + P(f'M{x - R},{y - R} H{x + R} V{y} H{x + R - 16} A{R - 16},{R - 16} 0 0 0 {x - R + 16},{y} H{x - R} Z', '#2F78B5', w=0) + P(f'M{x - 52},{y + R} L{x - 24},{y + 52} H{x + 24} L{x + 52},{y + R} Z', '#1B2831', '#0A1015', 1.4) + '</g>' + bank
                  + f'<g class="in-hor" style="transform-origin: {x}px {y}px">' + P(f'M{x},{y - R + 15} l-7,13 h14 Z', '#FFFFFF', '#0A1015', 1) + '</g>'
                  + P(f'M{x - 50},{y} H{x - 18} L{x - 10},{y + 9} M{x + 50},{y} H{x + 18} L{x + 10},{y + 9}', st='#0A1015', w=8, extra='stroke-linecap="round"') + P(f'M{x - 50},{y} H{x - 18} L{x - 10},{y + 9} M{x + 50},{y} H{x + 18} L{x + 10},{y + 9}', st='#FFC83D', w=5, extra='stroke-linecap="round"') + C(x, y, 4.4, '#FFC83D', 1.2, '#0A1015'), ORANGE))
    x, y = at('alt')
    o.append(dial('alt', ticks(x, y, [a * 7.2 for a in range(50)], R - 11, R - 6, 1.3) + ticks(x, y, [a * 36 for a in range(10)], R - 17, R - 6, 2.4) + ''.join(num(x, y, a * 36, a, R - 28) for a in (0, 1, 2, 3, 4, 6, 7, 8, 9))
                  + Q(x - 25, y + 20, 50, 23, CREAM, 3, 1.6, '#0A1015') + f'<text x="{x}" y="{y + 37}" text-anchor="middle" class="in-k">1013</text>'
                  + needle(x, y, 'in-ns', R - 40, 7) + needle(x, y, 'in-nl', R - 14, 3.6) + hub(x, y) + C(x - 62, y + 62, 10, 'url(#inbez)', 1.4, '#0A1015'), BLUE))
    x, y = at('tc')
    plane = P(f'M{x - 56},{y - 11} H{x - 9} Q{x},{y - 20} {x + 9},{y - 11} H{x + 56} V{y - 5} H{x + 9} Q{x},{y + 4} {x - 9},{y - 5} H{x - 56} Z M{x - 2.5},{y - 14} L{x - 2},{y - 32} H{x + 2} L{x + 2.5},{y - 14} Z M{x - 18},{y - 28} H{x + 18} V{y - 25} H{x - 18} Z', '#FFFFFF', '#0A1015', .8)
    o.append(dial('tc', ''.join(P('M{:.1f},{:.1f} L{:.1f},{:.1f}'.format(*pol(x, y - 8, 62, a), *pol(x, y - 8, 73, a)), st='#FFFFFF', w=5) for a in (90, 110, 250, 270)) + f'<g class="in-tcp" style="transform-origin: {x}px {y - 8}px">{plane}</g>'
                  + P(f'M{x - 38},{y + 34} Q{x},{y + 48} {x + 38},{y + 34}', st='#0A1015', w=21, extra='stroke-linecap="round"') + P(f'M{x - 38},{y + 34} Q{x},{y + 48} {x + 38},{y + 34}', st='#E6EDC9', w=16, extra='stroke-linecap="round"')
                  + P(f'M{x - 10},{y + 32} v18 M{x + 10},{y + 32} v18', st='#0A1015', w=2) + C(x, y + 41, 7.4, '#0F171D', 1) + C(x - 2, y + 39, 2, '#FFFFFF', 0, extra='opacity=".7"'), ORANGE))
    x, y = at('hi')
    card = ticks(x, y, range(0, 360, 10), R - 12, R - 5, 1.4) + ticks(x, y, range(0, 360, 30), R - 16, R - 5, 2.4) + ''.join(f'<g transform="rotate({a} {x} {y})"><text x="{x}" y="{y - R + 33}" text-anchor="middle" class="in-n"' + (f' style="fill:#FFC83D"' if len(s) == 1 and s in 'NESW' else '') + f'>{s}</text></g>'
                                                                                                                       for a, s in ((0, 'N'), (30, '3'), (60, '6'), (90, 'E'), (120, '12'), (150, '15'), (180, 'S'), (210, '21'), (240, '24'), (270, 'W'), (300, '30'), (330, '33')))
    shape = f'M{x},{y - 27} C{x + 4},{y - 24} {x + 4},{y - 14} {x + 4},{y - 8} L{x + 27},{y - 1} V{y + 5} L{x + 4},{y + 3} L{x + 3},{y + 17} L{x + 11},{y + 21} V{y + 25} H{x - 11} V{y + 21} L{x - 3},{y + 17} L{x - 4},{y + 3} L{x - 27},{y + 5} V{y - 1} L{x - 4},{y - 8} C{x - 4},{y - 14} {x - 4},{y - 24} {x},{y - 27} Z'
    o.append(dial('hi', f'<g class="in-card" style="transform-origin: {x}px {y}px">{card}</g>' + P(shape, '#FFC83D', '#0A1015', 1.2) + P(f'M{x},{y - R + 1} l-6,-1 l6,13 l6,-13 Z', '#FFC83D', '#0A1015', 1), ORANGE))
    x, y = at('vsi')
    o.append(dial('vsi', ticks(x, y, [270 + a * 4.5 for a in range(-35, 36)], R - 11, R - 6, 1.2) + ticks(x, y, [270 + a * 22.5 for a in range(-7, 8)], R - 17, R - 6, 2.4) + ''.join(num(x, y, 270 + s * a, v) for s in (1, -1) for a, v in ((45, 5), (90, 10), (135, 15))) + num(x, y, 270, 0)
                  + P(f'M{x + 18},{y - 10} v-16 m-5,6 l5,-7 l5,7 M{x + 18},{y + 10} v16 m-5,-6 l5,7 l5,-7', st='#9FB0BA', w=2.2) + needle(x, y, 'in-nv') + hub(x, y), BLUE))
    return ''.join(o)


def screen():
    """An airliner's primary flight display, and the standby instrument beside it."""
    x0, y0, w, h = 412, 30, 380, 372
    cx, cy = int(x0 + w / 2), y0 + 170
    TXT = lambda x, y, s, c=CREAM, a='middle': f'<text x="{x}" y="{y}" text-anchor="{a}" class="in-n" style="fill:{c}">{s}</text>'
    tape = lambda x, vals, a, tx: P(' '.join(f'M{x},{cy - 110 + i * 11} h{(9 if i % 4 == 0 else 5) * a}' for i in range(21)), st=CREAM, w=1.8) + ''.join(TXT(tx, cy - 60 + i * 44, v) for i, v in enumerate(vals))
    bank = P(' '.join('M{:.1f},{:.1f} L{:.1f},{:.1f}'.format(*pol(cx, cy, 96, a), *pol(cx, cy, 96 + r, a)) for a, r in ((-45, 8), (-30, 12), (-20, 8), (-10, 8), (10, 8), (20, 8), (30, 12), (45, 8))), st='#FFFFFF', w=2.2)
    rx, ry = cx, y0 + h + 48
    rose = ''.join('M{:.1f},{:.1f} L{:.1f},{:.1f} '.format(*pol(rx, ry, 124, a), *pol(rx, ry, 124 - (12 if a % 10 == 0 else 7), a)) for a in range(-50, 51, 5))
    s = [Q(x0 - 7, y0 - 7, w + 14, h + 14, 'url(#inbez)', 18, 2.4, '#0A1015') + Q(x0, y0, w, h, '#05090C', 12, 2, '#000000'),
         ''.join(Q(x0 + 34 + i * 82, y0 + h - 1, 30, 6, '#0A1015', 2, 0) for i in range(4)),
         f'<clipPath id="inpfd"><rect x="{cx - 95}" y="{cy - 112}" width="190" height="224" rx="18"></rect></clipPath><g clip-path="url(#inpfd)">{horizon(cx, cy, 220, 240, ((-18, 12), (-36, 30), (-54, 12), (-72, 44), (18, 12), (36, 30), (54, 12), (72, 44)), "in-phor")}</g>',
         f'<clipPath id="inpf2"><rect x="{cx - 95}" y="{cy - 112}" width="190" height="112" rx="18"></rect></clipPath><g clip-path="url(#inpf2)">{bank}<g class="in-phor" style="transform-origin: {cx}px {cy}px">' + P(f'M{cx},{cy - 95} l-8,14 h16 Z', st='#FFC83D', w=2.6) + '</g></g>' + P(f'M{cx},{cy - 97} l-7,-11 h14 Z', '#FFC83D', w=0),
         P(f'M{cx - 76},{cy - 4} h46 v16 h-8 v-8 h-38 Z M{cx + 76},{cy - 4} h-46 v16 h8 v-8 h38 Z', '#0A1015', '#FFC83D', 2.6) + Q(cx - 5, cy - 5, 10, 10, '#0A1015', 0, 2.6, '#FFC83D'),
         Q(x0 + 14, cy - 112, 66, 224, '#26323B', 2, 0) + tape(x0 + 80, (290, 280, '', 260), -1, x0 + 40) + P(f'M{x0 + 80},{cy - 112} V{cy - 70}', st='#E0402E', w=6, extra='stroke-dasharray="7 6"') + P(f'M{x0 + 88},{cy + 14} V{cy - 26} m-5,7 l5,-8 l5,8', st='#5BE08A', w=2.6),
         Q(x0 + w - 84, cy - 112, 70, 224, '#26323B', 2, 0) + tape(x0 + w - 84, (340, 320, '', 280), 1, x0 + w - 44),
         ''.join(Q(x, cy - 2, ww, 32, '#05090C', 3, 2.2, '#FFC83D') + TXT(x + ww / 2, cy + 20, v, '#7DF0A2') for x, ww, v in ((x0 + 12, 60, 270), (x0 + w - 78, 66, 'FL300'))),
         Q(x0 + w - 12, cy - 70, 9, 140, '#26323B', 2, 0) + P(f'M{x0 + w - 3},{cy} L{x0 + w - 14},{cy - 6}', st='#5BE08A', w=3),
         f'<clipPath id="inros"><rect x="{x0 + 8}" y="{cy + 118}" width="{w - 16}" height="{y0 + h - cy - 124}"></rect></clipPath><g clip-path="url(#inros)">' + C(rx, ry, 124, '#26323B', 2.2, CREAM) + P(rose, st=CREAM, w=2) + P(f'M{rx},{ry - 122} V{ry}', st='#C36BE0', w=3) + '</g>' + P(f'M{rx},{ry - 122} l-7,-11 h14 Z', '#FFC83D', w=0),
         Q(cx - 27, y0 + h - 40, 54, 26, '#05090C', 3, 2, '#FFC83D') + TXT(cx, y0 + h - 21, '312°', '#7DF0A2'),
         ''.join(TXT(x, y0 + 28, t, c) for x, t, c in ((x0 + 46, 'SPD', '#7DF0A2'), (cx, 'NAV', '#7DF0A2'), (x0 + w - 48, 'ALT', '#7DF0A2'))) + P(f'M{cx - 60},{y0 + 12} v22 M{cx + 60},{y0 + 12} v22', st='#7F929F', w=1.6),
         P(f'M{x0 + 2},{y0 + 2} H{x0 + 200} L{x0 + 70},{y0 + h - 2} H{x0 + 2} Z', '#FFFFFF', w=0, extra='opacity=".035"')]
    x, y = 884, 196
    s.append(''.join(C(x + a * 58, y + b * 58, 5, 'url(#inbez)', 1, '#0A1015') for a in (-1, 1) for b in (-1, 1)) + Q(x - 68, y - 68, 136, 136, 'url(#inbez)', 14, 2, '#0A1015') + Q(x - 58, y - 58, 116, 116, '#05090C', 8, 2, '#000000')
             + f'<clipPath id="insby"><rect x="{x - 32}" y="{y - 52}" width="64" height="104" rx="4"></rect></clipPath><g clip-path="url(#insby)">{horizon(x, y, 90, 100, ((-14, 8), (-28, 16), (14, 8), (28, 16)), "in-phor")}</g>'
             + P(f'M{x - 24},{y} h13 v6 M{x + 24},{y} h-13 v6', st='#FFC83D', w=4) + ''.join(P(' '.join(f'M{x + a * 36},{y - 48 + i * 12} h{a * 7}' for i in range(9)), st=CREAM, w=1.6) + P(f'M{x + a * 36},{y} l{a * 9},-6 v12 Z', '#FFC83D', w=0) for a in (-1, 1)) + C(x + 50, y + 82, 10, 'url(#inbez)', 1.6, '#0A1015'))
    return ''.join(s)


# ---- the aircraft
def wheel(x, y, r):
    return C(x, y, r, '#2A333A', 2) + C(x, y, round(r * .5, 1), 'url(#intube)', 1.2)


def trainer(cut=False):
    """The trainer from the side, nose right, centred on (0, 0), about 240 long; cut: the cabin opened."""
    glass = P('M-24,-35 H22 L44,-12 L38,-8 H-30 Z', 'url(#inglass)', w=1.8) + P('M-1,-35 V-8 M22,-35 L26,-8', w=1.6)
    if cut:
        glass = (P('M-34,-36 H24 L46,-12 V16 H-26 Q-40,4 -34,-36 Z', '#FFFBEF', w=2) + P('M-34,16 H46', st=DARK, w=3) + P('M-14,14 L-16,-8 H-10 L-6,6 H10 V14 Z', '#4F7C98', w=1.4)
                 + P('M-10,4 C-14,-8 -10,-14 -2,-12 L4,0 L18,2 L22,14 H16 L12,8 H-4 Z', '#B7713F', w=1.4) + P('M0,-8 L20,-4', st='#E8B993', w=3.4) + C(-3, -20, 7.4, '#E8B993', 1.4) + P('M-10,-21 Q-9,-29 -1,-28 Q5,-27 5,-22 Z', DARK, w=0)
                 + P('M30,-12 L44,-10 V10 H34 Z', PANEL, w=1.6) + ''.join(C(33, yy, 2.4, CREAM, 0) for yy in (-6, 1)) + P('M20,-4 H30', st=DARK, w=3))
    return (P('M-96,-6 L-118,-10 L-120,-5 L-96,1 Z', 'url(#inwing)', w=1.8) + P('M-108,-10 L-120,-54 H-101 L-70,-16 Z', 'url(#infin)', w=2.2) + P('M-107,-52 L-94,-14', st='#5C7C92', w=1.6)
            + P('M4,22 L-14,46 M70,20 L74,40', st='#7F929F', w=5) + wheel(-14, 50, 11) + wheel(75, 47, 10)
            + P('M-112,-10 C-76,-18 -52,-28 -34,-38 H24 L48,-14 C76,-13 94,-9 98,2 C96,16 84,23 58,25 H-6 C-40,22 -84,6 -112,-2 Z', 'url(#inbody)', w=2.6) + P('M-106,-4 C-60,8 -30,14 0,15 H92', st=RUST, w=3) + glass
            + P('M58,-13 V24 M74,8 h14 M74,12 h12', st='#7F929F', w=1.6) + P('M8,20 L20,-38', st='#7F929F', w=4)
            + P('M-46,-44 C-30,-53 20,-54 46,-45 L42,-38 H-38 Z', 'url(#inwing)', w=2.4)
            + '<ellipse cx="104" cy="2" rx="4" ry="44" fill="#7F929F" opacity=".28"></ellipse>' + P('M96,-7 Q108,-5 110,2 Q108,9 96,11 Z', 'url(#infin)', w=1.8) + P('M104,-4 C99,-18 101,-34 104,-41 C108,-34 109,-18 106,-4 Z M104,8 C99,22 101,38 104,45 C108,38 109,22 106,8 Z', '#2A333A', w=1.2))


def behind():
    """The trainer from behind, centred on (0, 0)."""
    return (P('M-18,26 L-36,48 M18,26 L36,48', st='#7F929F', w=5) + Q(-44, 44, 13, 24, '#2A333A', 5, 1.8) + Q(31, 44, 13, 24, '#2A333A', 5, 1.8) + P('M-22,12 L-82,-24 M22,12 L82,-24', st='#7F929F', w=4.4)
            + P('M-24,-22 C-32,-8 -32,16 -20,28 C-8,36 8,36 20,28 C32,16 32,-8 24,-22 Z', 'url(#inbody)', w=2.6) + P('M-19,-20 H19 L23,-4 H-23 Z', 'url(#inglass)', w=1.6)
            + P('M-142,-30 Q-140,-38 -128,-38 H128 Q140,-38 142,-30 L138,-24 H-138 Z', 'url(#inwing)', w=2.4) + P('M-132,-24 V-31 M-66,-24 V-33 M66,-24 V-33 M132,-24 V-31', st='#7F929F', w=1.6) + C(-140, -31, 3.6, '#D8412F', 1) + C(140, -31, 3.6, '#3FA868', 1)
            + P('M-54,2 H54 L52,9 H-52 Z', 'url(#inwing)', w=2.2) + C(0, 6, 9, 'url(#inbody)', 1.8) + P('M-4,2 L-3,-60 Q0,-64 3,-60 L4,2 Z', 'url(#infin)', w=1.8) + C(0, -62, 2.6, '#D8412F', .8))


def land(y=404, c='url(#inland)'):
    return P(f'M0,{y - 22} L60,{y - 40} L130,{y - 18} L210,{y - 46} L300,{y - 20} L384,{y - 38} V440 H0 Z', '#BFD0D3', w=0) + P(f'M0,{y} C90,{y - 10} 190,{y + 6} 384,{y - 6} H1000 V440 H0 Z', c, w=0)


def puffs(*c):
    return ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .42:.0f}" fill="url(#inpuff)"></ellipse>' for x, y, r in c)


def dots(seed, n, x0, y0, x1, y1, col, r=3, cls='in-dot'):
    rnd = random.Random(seed)
    return ''.join(f'<circle class="{cls}" style="animation-delay: {-rnd.uniform(0, 3):.1f}s" cx="{rnd.uniform(x0, x1):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{r}" fill="{col}"></circle>' for _ in range(n))


def capsule(n, x, y, k=1.0, fill='url(#inbrass)'):
    """A flat metal capsule from the side whose lid moves a rod, a lever and a pointer; the CSS moves it in step n."""
    half = 'C-60,{a} -52,{b} -42,{a} S-26,{b} -16,{a} S8,{b} 16,{a} S34,{b} 42,{a} S60,{a} 64,0'
    body = 'M-64,0 ' + half.format(a=-15, b=-21) + ' C60,15 52,21 42,15 S26,21 16,15 S-8,21 -16,15 S-34,21 -42,15 S-60,15 -64,0 Z'
    return (f'<g transform="translate({x},{y}) scale({k})"><g class="in-rod in-m{n}">' + P('M0,-8 V-52', st='#5B7182', w=5) + C(0, -52, 4, GREY, 1.6) + '</g>'
            f'<g class="in-cap in-m{n}">' + P(body, fill, w=2.4) + P('M-56,0 H56', st='#7B561A', w=1.6) + '</g>'
            f'<g class="in-lev in-m{n}">' + P('M0,-52 H72', st='#7F929F', w=5) + P('M72,-52 L98,-86', st=RUST, w=4.4, extra='stroke-linecap="round"') + '</g>' + C(72, -52, 9, 'url(#inbrass)', 1.8) + C(72, -52, 2.6, N, 0) + P('M46,-92 A48,48 0 0 1 118,-66', st='#5B7182', w=2, extra='stroke-dasharray="2 7"') + '</g>')


def close(n, x, y, r, inner):
    return f'<clipPath id="incl{n}"><circle cx="{x}" cy="{y}" r="{r}"></circle></clipPath>' + C(x, y, r, '#F4F8F9', 0) + f'<g clip-path="url(#incl{n})">{inner}</g>' + C(x, y, r, 'none', 3.6)


def step1():
    pipe = lambda d, c: P(d, st=N, w=7) + P(d, st=c, w=4.4) + P(d, st='#FFFFFF', w=2, extra='class="flow"')
    # blue: pitot tube to the airspeed dial; green: static port to the three blue-ringed dials
    return (puffs((70, 90, 70), (300, 120, 60)) + land() + f'<g transform="translate(176,206) scale(1.3)">{trainer(True)}</g>'
            + P('M231,166 L268,112', w=1.6) + P('M196,156 v14 h30', st=N, w=9) + P('M196,156 v14 h30', st='url(#intube)', w=5) + C(228, 170, 5, BLUE, 1.8) + C(104, 206, 7, GREEN, 2)
            + pipe('M196,170 V262 Q196,290 224,290 H384', BLUE) + pipe('M104,206 V290 Q104,318 132,318 H384', GREEN))


def step2():
    box = Q(58, 258, 268, 132, 'url(#intube)', 18, 3) + Q(70, 270, 244, 108, '#EAF3EC', 10, 2)
    tube = (P('M30,96 H262 Q292,102 296,118 Q292,134 262,140 H30 Z', 'url(#inwing)', w=2.8) + P('M30,109 H296 V127 H30 Z', '#EAF4FA', BLUE, 2.2) + P('M150,96 L138,76 H172 L190,96 Z', 'url(#inwing)', w=2.2) + dots(3, 13, 44, 113, 286, 123, BLUE, 3.2, 'in-push'))
    wind = ''.join(f'<g class="in-ram">{arrow(366, y, 312, y, color=BLUE, w=3.6, head=12)}</g>' for y in (100, 118, 136))
    port = Q(206, 196, 160, 15, 'url(#intube)', 3, 2) + Q(281, 194, 14, 19, '#EAF3EC', 0, 0) + P('M280,195 V212 M296,195 V212', st=GREEN, w=3) + P('M282,212 V270 M294,212 V270', w=2) + Q(283, 212, 10, 60, '#CFE6D6', 0, 0) + ''.join(P(f'M{a},188 H{a + 34}', st=BLUE, w=2.4, extra='class="flow"') for a in (212, 256, 306))
    pipe = P('M30,118 H26 Q14,118 14,132 V318 Q14,332 28,332 H86', w=16) + P('M34,118 H26 Q14,118 14,132 V318 Q14,332 28,332 H96', st='#CFE4F2', w=11) + P('M34,118 H26 Q14,118 14,132 V318 Q14,332 28,332 H96', st=BLUE, w=2.6, extra='class="flow"')
    return puffs((110, 60, 90), (320, 50, 60)) + tube + wind + pipe + box + dots(6, 26, 80, 280, 304, 370, GREEN, 3) + port + P('M66,332 H100', w=16) + P('M60,332 H104', st='#CFE4F2', w=11) + capsule(2, 158, 338, .82, '#BBD8EB')


def step34():
    rnd = random.Random(11)
    air = ''.join(f'<circle class="in-dot" style="animation-delay: {-rnd.uniform(0, 3):.1f}s" cx="{rnd.uniform(8, 376):.0f}" cy="{398 - min(355, rnd.expovariate(1 / 120)):.0f}" r="3" fill="#5E93B5"></circle>' for _ in range(150))
    x, y, r = 298, 304, 76
    box = lambda c: Q(x - 62, y - 62, 124, 120, c, 10, 2.4)
    leak = (box('#EAF3EC') + dots(9, 26, x - 54, y - 54, x + 54, y + 50, GREEN, 2.6) + capsule(4, x - 14, y + 22, .56, '#CFE6D6') + Q(x + 50, y + 26, 24, 12, '#F4F8F9', 0, 0) + P(f'M{x + 62},{y - 60} V{y + 26} M{x + 62},{y + 36} V{y + 56}', w=3)
            + P(f'M{x + 40},{y + 31} H{x + 76}', st=GREEN, w=3, extra='class="flow"'))
    return (puffs((90, 70, 80), (300, 130, 80), (60, 220, 60)) + land() + '<g class="in-air">' + air + '</g><g class="in-up"><g class="in-tilt"><g transform="scale(.7)">' + trainer() + '</g></g></g>'
            + '<g class="in-c3">' + close(3, x, y, r, box('#E3EEF4') + capsule(3, x - 16, y + 26, .62)) + '</g><g class="in-c4">' + close(4, x, y, r, leak) + '</g>')


def step5():
    x, y = 190, 326
    ring = C(0, 0, 66, 'none', 13, '#0A1015') + C(0, 0, 66, 'none', 9, 'url(#intube)') + P('M-88,0 H-70 M70,0 H88', st='#0A1015', w=12) + P('M-88,0 H-70 M70,0 H88', st=GREY, w=8) + Q(-104, -14, 18, 28, 'url(#intube)', 3, 2) + Q(86, -14, 18, 28, 'url(#intube)', 3, 2)
    rotor = (P('M0,-56 V56', st='#0A1015', w=9) + P('M0,-56 V56', st='#C2CDD4', w=5) + C(0, -58, 6, 'url(#inbrass)', 1.8) + C(0, 58, 6, 'url(#inbrass)', 1.8)
             + P('M-50,-7 V8 A50,15 0 0 0 50,8 V-7 Z', 'url(#inbrass)', w=2.4) + '<ellipse cx="0" cy="-7" rx="50" ry="15" fill="#F1D28C" stroke="#0B2233" stroke-width="2.4"></ellipse><ellipse cx="0" cy="-7" rx="33" ry="9" fill="#D9AC50" stroke="#7B561A" stroke-width="1.6"></ellipse>' + C(0, -8, 5, 'url(#intube)', 1.4)
             + '<path class="in-spin" d="M-50,1 A50,15 0 0 0 50,1" stroke="#7B561A" stroke-width="9" fill="none" stroke-dasharray="4 14"></path>')
    turn = P('M-32,-30 A40,12 0 0 1 34,-28 m-11,-6 l12,7 l-13,5', st=RUST, w=3.4)
    return (puffs((70, 80, 70), (320, 96, 60)) + P('M0,206 L50,186 L110,204 L190,180 L270,202 L330,184 L384,204 V440 H0 Z', '#BFD0D3', w=0) + P('M0,214 C120,206 260,220 384,210 H1000 V440 H0 Z', 'url(#inland)', w=0, extra='opacity=".55"') + P('M10,180 H374', st=GREEN, w=3, extra='stroke-dasharray="9 8"')
            + f'<g transform="translate({x},174)"><g class="in-bank"><g transform="scale(1.06)">{behind()}</g></g></g>'
            + C(x, y, 88, '#F4F8F9', 3.2) + f'<g transform="translate({x},{y})"><g class="in-bank"><g transform="scale(.86)">{ring}</g></g><g transform="scale(.86)">{rotor}{turn}</g></g>')


def step6():
    win = ''.join(Q(x, 206, 16, 25, 'url(#infin)', 7, 1.4) for x in (14, 48))
    glow = '<ellipse cx="246" cy="222" rx="44" ry="34" fill="url(#inglow)"></ellipse>'
    room = (P('M116,184 H196 L262,212 L272,226 V262 H116 Z', '#33424C', w=2.4) + glow + P('M116,262 H272', st='#0A1015', w=4)
            + P('M150,260 L146,214 H154 L162,244 H184 V260 Z', '#4F7C98', w=1.8) + P('M158,240 C154,222 158,210 170,212 L180,232 L204,234 L212,258 H202 L196,244 H164 Z', '#F4F7F8', w=1.8) + P('M172,218 L206,222 L218,228', st='#E8B993', w=5) + C(169, 201, 10, '#E8B993', 1.8) + P('M158,200 Q159,188 170,188 Q180,189 180,197 Z', DARK, w=1.2) + P('M162,200 a8,8 0 0 1 4,-8', st='#0A1015', w=3)
            + P('M232,216 L246,212 L262,258 H240 Z', '#1B2831', w=2) + Q(234, 218, 5, 13, '#8FD0F5', 1, 0) + Q(238, 235, 5, 13, '#7DF0A2', 1, 0) + P('M222,204 L252,210', w=5))
    nose = 'M-10,166 H150 C224,166 292,198 330,238 C346,258 318,284 240,290 H-10 Z'
    return (puffs((80, 90, 90), (310, 110, 70), (140, 380, 120)) + P(nose, 'url(#inbody)', w=3.2) + P('M-10,248 H96 C120,250 122,274 240,276 C290,272 322,262 334,250', st='#5F8FB2', w=4) + win + Q(84, 198, 22, 62, 'none', 5, 1.8, '#7F929F') + room
            + P('M196,184 L262,211', st='#BFE0EE', w=5) + P('M290,206 C304,222 304,264 288,279', st='#7F929F', w=2) + P('M300,236 q18,2 26,8 M304,256 q12,0 20,-3', st=DARK, w=2)
            + ''.join(P(f'M{x},{yy} v8 h26', w=8) + P(f'M{x},{yy} v8 h26', st='#C2CDD4', w=4.4) + C(x + 27, yy + 8, 3.4, BLUE, 1.2) for x, yy in ((254, 288), (206, 291))) + C(130, 276, 5, GREEN, 1.8))


def svg():
    o = [sky(), defs()] + [f'<g class="in-s{k}">{g}</g>' for k, g in ((1, step1()), (2, step2()), (3, step34()), (5, step5()), (6, step6()))]
    o.append(Q(384, 12, 604, 412, 'url(#inpanel)', 20, 3) + P('M404,14 H968', st='#7F929F', w=2, extra='opacity=".5"') + ''.join(C(x, y, 5, 'url(#inbez)', 1, '#0A1015') for x in (400, 972) for y in (28, 408)))
    o.append(f'<g class="in-six">{dials()}')
    for k in POS:
        x, y = at(k)
        o.append(f'<text x="{x}" y="{y + R + 27}" text-anchor="middle" class="in-t in-l-{k}">{{{{an.l.in_{k}}}}}</text>')
    o.append('</g>')
    o.append(f'<g class="in-pfd">{screen()}<text x="884" y="306" text-anchor="middle" class="in-t">{{{{an.l.in_sby}}}}</text></g>')
    L = [(190, 36, 'middle', 1, .4, 'air3'), (190, 428, 'middle', 1, 1.2, 'gyro3'), (376, 106, 'end', 1, .6, 'pit'), (8, 262, 'start', 1, .9, 'stat'),
         (190, 64, 'middle', 2, .3, 'pit2'), (190, 180, 'middle', 2, .9, 'stat2'), (190, 32, 'middle', 2, 1.6, 'diff'), (190, 420, 'middle', 2, 2.2, 'cap2'),
         (190, 32, 'middle', 3, .4, 'thin'), (190, 430, 'middle', 3, .8, 'thick'), (376, 214, 'end', 3, 1.6, 'cap3'), (190, 32, 'middle', 4, .4, 'climb'), (190, 404, 'middle', 4, 1.6, 'leak'),
         (190, 36, 'middle', 5, .4, 'banks'), (190, 434, 'middle', 5, 1.2, 'still'), (190, 140, 'middle', 6, .4, 'one')]
    o.append(labels('in', L, {'air3': 'in-bl', 'gyro3': 'in-or', 'pit': 'in-bl sm', 'stat': 'in-gr sm', 'pit2': 'in-bl', 'stat2': 'in-gr'}))
    return wrap_svg(''.join(o))


S = '.an.an-inst'
DIALS = {2: 'asi', 3: 'alt', 4: 'vsi'}
show = lambda cls, steps: (f'{S} .{cls}{{opacity:0;transition:opacity .7s}}' + ','.join(f'{S}.c{k} .{cls}' for k in steps) + '{opacity:1}')
rot = lambda cls, base, states: f'{S} .{cls}{{transform-box:view-box;transform:rotate({base}deg);transition:transform 2.5s ease-in-out}}' + ''.join(f'{S}.r{k} .{cls}{{transform:rotate({v}deg)}}' for k, v in states)


def moves(n, a, b, t, ease='ease-in-out'):
    """The capsule of step n swells from size a to size b: its lid lifts the rod and the lever follows."""
    up = lambda k: 15 * (k - 1)
    pose = lambda sel, k: (f'{sel} .in-cap.in-m{n}{{transform:scaleY({k})}}{sel} .in-rod.in-m{n}{{transform:translateY({-up(k):.1f}px)}}{sel} .in-lev.in-m{n}{{transform:rotate({math.degrees(math.atan2(up(k), 72)):.1f}deg)}}')
    return f'{S} .in-m{n}{{transition:transform {t}s {ease}}}{S} .in-lev.in-m{n}{{transform-origin:72px -52px}}' + pose(S, a) + pose(f'{S}.r{n}', b)


CSS = ''.join([
    step_css(S, 6),
    f'{S} .in-n{{font-size:15px;font-weight:700;fill:{CREAM};stroke:none}}{S} .in-k{{font-size:14px;font-weight:700;fill:{N};stroke:none}}{S} .in-t{{font-size:15px;fill:{CREAM};stroke:{PANEL}}}',
    f'{S} text.in-bl{{fill:#2A6592}}{S} text.in-gr{{fill:#2E7049}}{S} text.in-or{{fill:{RUST}}}',
    f'@media (max-width:600px){{{S} .in-t{{font-size:19px}}{S} .in-n{{font-size:17px}}{S} .in-k{{font-size:18px}}}}',
    show('in-s1', [1]), show('in-s2', [2]), show('in-s3', [3, 4]), show('in-c3', [3]), show('in-c4', [4]), show('in-s5', [5]), show('in-s6', [6]), show('in-pfd', [6]),
    f'{S} .in-six{{transition:opacity .7s}}{S}.c6 .in-six{{opacity:0}}',
    f'{S} .in-d{{transition:opacity .7s}}',
    ''.join(f'{S}.c{k} .in-d:not(.in-{d}){{opacity:.28}}' for k, d in DIALS.items()),
    f'{S}.c5 .in-asi,{S}.c5 .in-alt,{S}.c5 .in-vsi{{opacity:.28}}',
    rot('in-na', 130, [(2, 180)]), rot('in-nl', 0, [(3, 720)]), rot('in-ns', 36, [(3, 108)]), rot('in-nv', 270, [(4, 315), (5, 270)]),
    f'{S}.c3 .in-nl,{S}.c3 .in-ns,{S}.c3 .in-up{{transition-duration:7s;transition-timing-function:linear}}',
    rot('in-card', -40, [(5, -100)]), f'{S}.c5 .in-card{{transition-duration:7s}}',
    rot('in-tcp', 0, [(5, 20), (6, 0)]), rot('in-hor', 0, [(5, -20), (6, 0)]), rot('in-phor', 0, [(6, -8)]),
    moves(2, .5, 1.5, 2.5), moves(3, .5, 1.6, 7, 'linear'), moves(4, 1.4, .6, 2.5),
    f'{S} .in-bank{{transform:rotate(0deg);transition:transform 2.5s ease-in-out}}{S}.r5 .in-bank{{transform:rotate(20deg)}}',
    f'{S} .in-up{{transform:translate(118px,350px);transition:transform 2s ease-in-out}}{S}.r3 .in-up{{transform:translate(118px,132px)}}{S}.r4 .in-up{{transform:translate(118px,88px)}}{S}.c4 .in-up{{transition-duration:8s;transition-timing-function:linear}}',
    f'{S} .in-tilt{{transform:rotate(-7deg)}}',
    f'{S} .in-dot{{animation:in-dot 3s ease-in-out infinite alternate}}@keyframes in-dot{{from{{transform:translate(-4px,3px)}}to{{transform:translate(4px,-3px)}}}}',
    f'{S} .in-push{{animation:in-push 1.6s linear infinite}}@keyframes in-push{{from{{transform:translateX(12px);opacity:0}}40%{{opacity:1}}to{{transform:translateX(-14px);opacity:0}}}}',
    f'{S} .in-ram{{animation:in-ram 1s linear infinite}}@keyframes in-ram{{from{{transform:translateX(12px);opacity:.2}}50%{{opacity:1}}to{{transform:translateX(-10px);opacity:.2}}}}',
    f'{S} .in-spin{{animation:in-spin .5s linear infinite}}@keyframes in-spin{{to{{stroke-dashoffset:-18}}}}',
])

ENTRY = """{ id: 'instruments', cls: 'an-inst', ms: 9500, words: ['pitot', 'altimeter', 'artificial-horizon', 'gyro', 'glass-cockpit'], title: t('Reading the instruments'), steps: [
      [t('Six dials'), t('Most light aircraft have six basic instruments. Three feel the air through small openings outside; the other three use spinning wheels called gyros. Together they tell the pilot what the aircraft is doing, even inside a cloud.')],
      [t('Airspeed'), t('The pitot tube faces the wind; the static port in the side feels only the still air around it. The faster the aircraft flies, the bigger the difference in pressure, and the dial shows it as speed. The coloured arcs mark the safe ranges.')],
      [t('Height'), t('The air gets thinner as you climb, so the altimeter is really a pressure gauge marked in feet. The pressure at sea level changes with the weather, so pilots set the value of the day in the small window.')],
      [t('Climbing or sinking'), t('The vertical speed indicator shows how fast the pressure is changing. Here it reads 5, for a climb of 500 feet a minute, a gentle one for a light aircraft. It needs several seconds to settle, so pilots do not chase the needle.')],
      [t('The gyros'), t('A fast-spinning wheel keeps its direction while the aircraft moves around it. That drives the artificial horizon, which shows whether the nose is up or down and the wings are level, the heading indicator and the turn coordinator.')],
      [t('Screens, and a spare'), t('An airliner shows all this on one screen: the horizon in the middle, the speed on the left, the height on the right and the heading below. A separate standby instrument stays ready in case the screens fail.')]] },"""

LABELS = ("in_asi: t('Airspeed'), in_ai: t('Artificial horizon'), in_alt: t('Altimeter'), in_tc: t('Turn coordinator'), in_hi: t('Heading'), in_vsi: t('Vertical speed'), in_sby: t('Standby'), "
          "in_air3: t('Blue rings: feel the air'), in_gyro3: t('Orange rings: use a gyro'), in_pit: t('Pitot tube'), in_stat: t('Static port'), in_pit2: t('Pitot tube: rushing air'), in_stat2: t('Static port: still air'), "
          "in_diff: t('The difference is the speed'), in_thin: t('Thin air: low pressure'), in_thick: t('Thick air: high pressure'), in_climb: t('Climbing 500 feet a minute'), "
          "in_banks: t('The aircraft banks'), in_still: t('The gyro stays level'), in_one: t('One screen for everything'), in_cap2: t('The capsule swells with speed'), in_cap3: t('A sealed capsule swells'), in_leak: t('A tiny hole slows the air')")

TERMS = [
    ('altimeter', 'Systems', 'Altimeter', 'The instrument that shows height. It measures the air pressure outside, which falls as the aircraft climbs, and must be set to the sea-level pressure of the day.', ['trainer', 'side', 7], ['altimeter', 'altimeters']),
    ('artificial-horizon', 'Systems', 'Artificial horizon', 'The instrument that shows whether the nose is up or down and whether the wings are level, even when the real horizon is hidden by cloud. Also called the attitude indicator.', ['trainer', 'side', 7], ['artificial horizon', 'attitude indicator']),
    ('gyro', 'Systems', 'Gyro', 'A wheel that spins so fast that it keeps pointing the same way while the aircraft turns around it. Modern aircraft use sensors with laser light or tiny vibrating parts for the same job.', None, ['gyro', 'gyros']),
]
DEEP = r"""{
      eqs: [
        ['q = p_t − p_s = ½ ρ V^2', t('What the pitot tube measures'), t('q equals p t minus p s, equals one half rho V squared'),
          t('The pitot tube feels the total pressure, the static port the still air. The difference is the dynamic pressure, the same one that lifts the wing.')],
        ['V_{IAS} = √(2 q ÷ ρ_0)', t('Indicated airspeed'), t('V I A S equals the square root of 2 q divided by rho zero'),
          t('The dial is marked as if the air always had its sea-level density.')],
        ['V_{TAS} ≈ V_{IAS} √(ρ_0 ÷ ρ)', t('True airspeed'), t('V T A S is about V I A S times the square root of rho zero divided by rho'),
          t('In thinner air the aircraft must fly faster to give the same reading. Pilots use a rule of thumb: add about 2% for every 1,000 ft.')],
        ['tan φ = V ω ÷ g', t('Bank for a standard turn'), t('tangent phi equals V times omega divided by g'),
          t('A standard turn is 3° every second, a full circle in two minutes. The faster the aircraft, the steeper it must bank.')]],
      sym: [['q', t('Dynamic pressure'), 'Pa'], ['p_t, p_s', t('Total pressure and static pressure'), 'Pa'], ['ρ, ρ_0', t('Air density, here and at sea level'), 'kg/m³'], ['V', t('Speed through the air'), 'm/s'],
        ['φ', t('Bank angle'), '°'], ['ω', t('Turn rate'), 'rad/s'], ['g', t('Gravity'), 'm/s²']],
      words: t('Why pilots fly by indicated airspeed: the wing feels the same dynamic pressure as the pitot tube, so at a given weight the stall comes at nearly the same indicated speed at any height. When an opening is blocked, the dials mislead. With a blocked static port, for example, the altimeter freezes and the vertical speed stays at zero, which is why many aircraft have a spare static source.'),
      exH: t('Worked example: a trainer at 10,000 ft'),
      ex: [t('At 3,048 m (10,000 ft) the air density is 0.905 kg/m³, against 1.225 kg/m³ at sea level. The airspeed indicator shows 100 kt.'),
        t('V_{TAS} ≈ 100 × √(1.225 ÷ 0.905) ≈ 116 kt. The rule of thumb gives 120 kt, close enough for a quick check.'),
        t('A low comes in and the sea-level pressure falls to 993 hPa, but the altimeter is still set to 1013 hPa. When it shows 3,000 ft, the aircraft is really at about 2,450 ft: 550 ft lower, on the dangerous side.'),
        t('That is why pilots say: from high to low, look out below. Near sea level, 1 hPa is about 27 ft.'),
        t('A standard turn at 100 kt: tan φ = 51.4 × 0.0524 ÷ 9.81, so the bank is about 15°.')],
      calc: { note: t('The altimeter here is left at 1013 hPa. See how the real height and speed differ from the dials.'),
        inputs: [{ k: 'v', label: t('Indicated airspeed'), min: 40, max: 250, step: 5, val: 100, unit: 'kt' },
          { k: 'h', label: t('Height on the altimeter'), min: 0, max: 20000, step: 500, val: 10000, unit: 'ft' },
          { k: 'p', label: t('Real sea-level pressure'), min: 960, max: 1050, step: 1, val: 993, unit: 'hPa' }],
        run: (x, U) => { const ms = x.v * 1852 / 3600, h = x.h * 0.3048, tas = U.P.tas(ms, h), er = (U.P.isaH(101300) - U.P.isaH(x.p * 100)) / 0.3048, real = x.h + er, e = Math.round(Math.abs(er) / 10) * 10;
          const rows = [[t('Dynamic pressure'), U.nf(0.5 * 1.225 * ms * ms) + ' Pa'], [t('True airspeed'), U.spd(tas)], [t('Real height above sea level'), U.unit('ft', Math.round(real / 10) * 10)],
            [t('Altimeter error'), (e === 0 ? '' : er < 0 ? '+' : '−') + U.nf(e) + ' ft'], [t('Bank for a standard turn'), U.deg(U.P.bankFor(tas, Math.PI / 60), 0)]];
          return { rows, warn: er < -50,
            say: real < 0 ? t('The altimeter shows a height the aircraft cannot have: the ground is in the way.')
              : e === 0 ? t('The pressure is standard, so the altimeter is right.')
              : er < 0 ? tf(t('The aircraft is about {n} ft lower than the altimeter says. Setting the pressure of the day puts it right.'), { n: U.nf(e) })
              : tf(t('The aircraft is about {n} ft higher than the altimeter says: safer, but still wrong for keeping apart from others.'), { n: U.nf(e) }) }; } },
      src: [[t('FAA: Pilot’s Handbook of Aeronautical Knowledge (FAA-H-8083-25)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/phak', t('the chapter on flight instruments')],
        [t('FAA: Instrument Flying Handbook (FAA-H-8083-15B)'), 'https://www.faa.gov/sites/faa.gov/files/regulations_policies/handbooks_manuals/aviation/FAA-H-8083-15B.pdf', t('the flight instruments and standard-rate turns')]] }"""

QUIZ = r"""[
  [t('What does an altimeter really measure?'), t('Air pressure.'),
   [t('The distance to the ground, by radar.'), t('The time since take-off.'), t('The temperature outside.')],
   t('Pressure falls with height, so a pressure gauge can be marked in feet.'), 3],
  [t('The pressure drops and the pilot does not reset the altimeter. What is wrong?'), t('The aircraft is lower than the altimeter says.'),
   [t('The aircraft is higher than the altimeter says.'), t('The altimeter stops.'), t('Only the airspeed is wrong.')],
   t('From high to low, look out below: 20 hPa makes about 550 ft of difference.'), 3],
  [t('Why does the airspeed indicator need two openings?'), t('It compares the rushing air with the still air.'),
   [t('One is a spare.'), t('One is for each pilot.'), t('One measures the height.')],
   t('The difference between the pressure in the pitot tube and at the static port grows with the speed.'), 2],
  [t('Inside a cloud, which instrument shows whether the wings are level?'), t('The artificial horizon.'),
   [t('The altimeter.'), t('The airspeed indicator.'), t('The vertical speed indicator.')],
   t('Without a horizon to look at, your sense of balance can fool you, so pilots trust the gyro.'), 5],
  [t('Why does an airliner full of screens keep a standby instrument?'), t('It works on its own if the screens fail.'),
   [t('It is there for the passengers.'), t('Screens cannot show the height.'), t('It is only for decoration.')],
   t('The instruments that matter most always have a separate back-up.'), 6]]"""

if __name__ == '__main__':
    install('instruments', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
