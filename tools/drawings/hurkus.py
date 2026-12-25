"""Military trainer (SHIPS entry 'hurkus', group 'cargo'): side, top, front and rear views, its parts, and the glossary
terms it adds.

    python3 tools/drawings/hurkus.py

Writes the four drawings, the SHIPS entry, its glossary terms and its length between markers in the design file, as
the other aircraft generators do (through bizjet.py's run() and helicopter.py's installer).

The aircraft is the new generation HÜRKUŞ of Turkish Aerospace, drawn for this site from its published size (11.35 m
long, 10.86 m span, 3.53 m high) and its general shape: a schematic, not traced, with no livery or markings. It is the
trainer, so no weapons are drawn or named. Side view: nose to the right, 75 units to the metre, the ground at y = 316.
The front and rear views have the same scale; the top view is 0.39 of it, in true proportion. The 3D model
(model3d.js) uses the same units: x and y of the side view, z across.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrowbody as nb  # noqa: E402
import bizjet as bj  # noqa: E402
import helicopter as hc  # noqa: E402
from narrowbody import (f, path, poly, rect, circ, text, light, badge, sides,  # noqa: E402
                        N, INK, GREY, LG, DARK, SKIN, SKIN2, WING, SURF, SURF2, LIP, FIN, FIN2,
                        RED, GREEN, WHITE, ORANGE, CONCRETE, DASH)

KEY = 'hurkus'
SVG = hc.SVG
CREAM, GLASS, MATT, SEATC = '#E2B13C', '#8FB0C4', '#3A4650', '#5B6B58'

# the fuselage: x, top, bottom, half-width (the 3D model has the same table)
ST = [(139, 190, 205, 3), (170, 181, 211, 9), (215, 172, 218, 15), (300, 157, 228, 23), (380, 139, 238, 30), (440, 122, 245, 34),
      (475, 112.5, 249, 35.5), (520, 105, 251.5, 36), (565, 103, 252.5, 36), (610, 107.5, 252.5, 36), (650, 119, 252, 36), (690, 137, 251, 35),
      (727, 157, 249.5, 34), (760, 164.5, 247.5, 33), (800, 170.5, 244.5, 31), (840, 176.5, 240, 28), (870, 181.5, 235, 25), (890, 186.5, 229, 21), (896, 189, 225, 18)]


def curve(pts):
    """A smooth line through points (Catmull-Rom as Bezier curves), without the first M."""
    o = []
    for i in range(1, len(pts)):
        p0, p1, p2, p3 = pts[max(0, i - 2)], pts[i - 1], pts[i], pts[min(len(pts) - 1, i + 1)]
        o.append(f'C{f(p1[0] + (p2[0] - p0[0]) / 6)} {f(p1[1] + (p2[1] - p0[1]) / 6)} {f(p2[0] - (p3[0] - p1[0]) / 6)} {f(p2[1] - (p3[1] - p1[1]) / 6)} {f(p2[0])} {f(p2[1])}')
    return ' '.join(o)


def outline(a, b):
    """A closed smooth outline: along the points a, across, and back along b."""
    return f'M{f(a[0][0])} {f(a[0][1])} {curve(a)} L{f(b[-1][0])} {f(b[-1][1])} {curve(b[::-1])} Z'


FUS = outline([(x, t) for x, t, b, w in ST], [(x, b) for x, t, b, w in ST])
CANOPY = 'M728 157 C706 146 684 134 650 119 C622 108 594 103 565 103 C530 103 500 106 471 113.5 Q478 134 492 151 C560 157 640 165 704 173 Q720 168 728 157 Z'
FINP = [(213, 176), (204, 51), (217, 51), (250, 118), (266, 131), (310, 140), (358, 144.5), (300, 160)]
RUDP = [(204, 51), (170, 52), (168, 180), (213, 176)]


def seat(x, y, s=1):
    """An ejection seat with a pilot in it, seen from the side: x the back's foot, y the pan."""
    return [poly([(x - 2, y + 8), (x - 14, y - 62), (x - 6, y - 65), (x + 8, y)], DARK, N, .8),
            rect(x - 16, y - 76, 11, 16, '#4A5A66', N, .8, 3), path(f'M{x - 11} {y - 72} l5 0', 'none', ORANGE, 2),
            rect(x - 1, y, 34, 9, '#4A5A66', N, .8, 3), path(f'M{x + 30} {y - 2} q5 -5 0 -8', 'none', CREAM, 2.2),
            # the pilot: legs, body, arm, helmet with a dark visor
            path(f'M{x + 8} {y - 4} L{x + 38} {y - 6} L{x + 48} {y + 20}', 'none', '#4C5A49', 9, ' stroke-linecap="round"'),
            path(f'M{x + 6} {y - 2} Q{x - 6} {y - 34} {x + 3} {y - 46} Q{x + 14} {y - 48} {x + 16} {y - 30} L{x + 16} {y - 2} Z', SEATC, N, .8),
            path(f'M{x + 9} {y - 38} L{x + 20} {y - 18} L{x + 36} {y - 17}', 'none', '#6C7D68', 5.5, ' stroke-linecap="round"'),
            circ(x + 8, y - 55, 9.5, '#E4E9EB', N, .9), path(f'M{x + 11} {y - 62} a9.5 9.5 0 0 1 6.4 9 l-8 1 Z', '#2A3A46', N, .6)]


# ====================================================================== side view
def side():
    k = KEY
    o = [SVG.format(c=''), nb.sky(k, 316),
         '<path class="sk-bg" d="M190 330 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         '<ellipse class="sk-bg" cx="510" cy="318" rx="420" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".6" stop-color="{SKIN}"></stop><stop offset="1" stop-color="#C6CFD4"></stop></linearGradient>'
         f'<linearGradient id="gl{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7FA3B8"></stop><stop offset="1" stop-color="#CFE0E8"></stop></linearGradient>'
         f'<linearGradient id="sp{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3F5F6"></stop><stop offset=".5" stop-color="#B4BEC4"></stop><stop offset="1" stop-color="#7B8890"></stop></linearGradient>'
         f'<clipPath id="fus{k}"><path d="{FUS}"></path></clipPath><clipPath id="can{k}"><path d="{CANOPY}"></path></clipPath></defs>']
    # the far wing's tip with its winglet, the far main wheel, the ventral fin
    o += [rect(601, 236, 6, 48, GREY, N, .7), circ(602, 293, 17, '#3A464F', N, 1),
          poly([(238, 214), (186, 207), (186, 222), (235, 227)], FIN2, N, 1)]
    # the fin with its long fillet, and the rudder
    o += [path('M213 176 L204 51 L217 51 L250 118 Q256 130 270 132 L358 144.5 L300 162 Z', FIN, N, 1.4), poly(RUDP, FIN2, N, 1.2), path('M210 150 L169 152', 'none', '#0B2233', .8, ' stroke-opacity=".5"')]
    # the legs, behind the body
    o += [rect(796.5, 238, 7, 40, LIP, N, .8), rect(798, 270, 4, 18, '#D3DADE', N, .7), path('M803 254 L820 242', 'none', GREY, 2.4)]
    # the body, with the matt dark panel in front of the canopy
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          path('M896 180 L896 194 C840 184 780 178 722 171 L735 150 Z', MATT, 'none', 0),
          path('M745 158 V252', 'none', GREY, .9), path('M745 226 C800 224 850 220 896 212', 'none', GREY, .7, ' stroke-opacity=".6"'),
          path('M139 199 C260 206 380 214 505 226', 'none', '#B9C3C8', 1), path('M300 157 V230 M380 139 V240 M440 121 V246', 'none', '#B9C3C8', .8),
          rect(398, 176, 34, 26, 'none', '#A9B4BA', .9, 3), '</g>']
    # hidden inside: the engine (air in at the back, gas out at the front), the firewall, the control rods to the tail
    o += [rect(758, 190, 40, 38, 'none', GREY, 1.1, 5, ' ' + DASH), rect(798, 192, 40, 34, 'none', GREY, 1.1, 3, ' ' + DASH), rect(838, 188, 30, 40, 'none', GREY, 1.1, 5, ' ' + DASH),
          poly([(868, 194), (892, 200), (892, 213), (868, 222)], 'none', GREY, 1.1, ' ' + DASH), path('M766 192 V227 M774 191 V228 M782 191 V228', 'none', GREY, .8, ' ' + DASH),
          path('M745 160 V249', 'none', '#7A5A3A', 2.4, ' ' + DASH)]
    # the cockpits seen through the canopy: two ejection seats, two instrument panels; the floor and legs are hidden
    o += [path(CANOPY, f'url(#gl{k})', N, 1.5), f'<g clip-path="url(#can{k})">',
          '<g opacity=".96">', *seat(614, 186), *seat(507, 183), '</g>',
          poly([(696, 178), (690, 160), (706, 154), (724, 160), (720, 178)], DARK, N, .8), poly([(684, 152), (690, 142), (692, 142), (690, 156)], '#BFD9E6', N, .6),
          poly([(574, 166), (568, 144), (588, 138), (598, 146), (598, 168)], DARK, N, .8), '</g>',
          path('M612 186 L645 186 M654 186 L664 208 H676 M505 183 L539 183 M547 184 L556 202 H566', 'none', GREY, 1.1, ' ' + DASH),
          rect(690, 160, 8, 28, 'none', GREY, 1.1, 1, ' ' + DASH), rect(568, 146, 8, 30, 'none', GREY, 1.1, 1, ' ' + DASH), path('M486 206 H575 V214 H690', 'none', GREY, 1.1, ' ' + DASH),
          path('M572 103.5 Q566 132 571 159', 'none', '#D7DEE2', 5), path('M572 103.5 Q566 132 571 159', 'none', N, .7),
          path(CANOPY, 'none', '#D7DEE2', 3), path(CANOPY, 'none', N, 1),
          path('M700 146 C664 126 630 113 590 109', 'none', '#FFFFFF', 2.4, ' stroke-opacity=".7" stroke-linecap="round"'), path('M548 108.5 C530 108.5 510 110 492 114', 'none', '#FFFFFF', 2.2, ' stroke-opacity=".6" stroke-linecap="round"')]
    # the exhaust pipe on this side, bent back
    o += [path('M870 196 C866 188 858 187 850 188 L843 189 L843 206 L852 206 C862 207 868 204 870 196 Z', '#A58A72', N, 1.2), f'<ellipse cx="843" cy="197.5" rx="4" ry="8.5" fill="{DARK}" stroke="{N}" stroke-width=".9"></ellipse>']
    # the air intake under the spinner
    o += [path('M888 222 L888 237 C872 241 850 243 826 242 C846 238 866 230 888 222 Z', SKIN2, N, 1.1), f'<ellipse cx="887" cy="230" rx="3" ry="7" fill="{DARK}" stroke="{N}" stroke-width=".9"></ellipse>']
    # antennas on the back and the belly
    o += [poly([(446, 121), (430, 104), (423, 104), (428, 126)], GREY, N, .8), path('M396 135 L389 118', 'none', N, 1.2), poly([(478, 249), (466, 262), (460, 262), (464, 247)], GREY, N, .8)]
    # the near wing: it rises towards the tip, so its underside shows; the winglet, the flap and aileron, the probe
    o += [poly([(663, 243), (643, 205), (578, 206), (505, 246), (580, 252)], WING, N, 1.4),
          poly([(505, 246), (545, 224.5), (567, 225), (536, 248.5)], SURF, N, .8), poly([(546, 223.6), (575, 208), (591, 208), (569, 224)], SURF2, N, .8),
          path('M640 206 L684 210', 'none', N, 1.8), poly([(643, 206), (606, 183), (590, 183), (578, 206.5)], ORANGE, N, 1.2), light(636, 205, GREEN, 2.6),
          path('M530 240 L520 250 L506 252 M556 226 L548 234 L538 235', 'none', GREY, 2)]
    # the tailplane seen edge on, behind the fin, with the elevator
    o += [poly([(172, 190), (146, 187.5), (100, 188), (80, 190.5), (100, 193.5), (150, 194.5)], WING, N, 1.2), poly([(118, 188), (100, 188), (80, 190.5), (100, 193.5), (118, 194)], SURF, N, .9)]
    # the near main leg with its door, and the wheels
    o += [rect(604, 238, 8, 34, LIP, N, .9), rect(606, 266, 4, 20, '#D3DADE', N, .7), path('M608 282 L601 296', 'none', LIP, 5), path('M612 256 L628 244', 'none', GREY, 2.6),
          poly([(612, 238), (632, 236), (630, 276), (614, 276)], SKIN2, N, .9),
          circ(601, 297, 19, DARK, N, 1.1), circ(601, 297, 9, LG, N, .8), circ(601, 297, 2.6, GREY, 'none', 0),
          path('M800 284 L794 300', 'none', LIP, 5), circ(796, 300, 16, DARK, N, 1.1), circ(796, 300, 7.5, LG, N, .8), circ(796, 300, 2.2, GREY, 'none', 0),
          poly([(690, 249), (792, 243), (792, 254), (692, 260)], SKIN2, N, .9)]
    # the propeller seen from the side (a blur with two of its five blades) and the spinner
    o += [f'<ellipse cx="906" cy="206" rx="8" ry="91" fill="#8E9CA5" fill-opacity=".22"></ellipse>',
          path('M904 192 C898 160 900 134 907 115 C913 136 913 164 909 192 Z', DARK, N, .7), path('M904 220 C899 248 901 276 907 297 C913 276 913 248 909 220 Z', DARK, N, .7),
          path('M902 134 Q904 124 907 115 Q911 124 912 134 Z M902 279 Q904 289 907 297 Q911 289 912 279 Z', '#E2E6E3', 'none', 0),
          path('M896 188.5 C912 190 923 199 930 206 C923 213 912 222 896 224 Z', f'url(#sp{k})', N, 1.2),
          text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view (true proportion)
TS = .39


def tp_(x, z):
    return (round(500 + (x - 505) * TS, 1), round(170 + z * TS, 1))


T = lambda pts, s=1: [tp_(x, z * s) for x, z in pts]
WINGP = [(688, 30), (664, 48), (640, 390), (628, 400), (584, 400), (578, 394), (505, 48), (470, 28)]
STAB = [(200, 12), (172, 16), (148, 155), (138, 165), (104, 165), (92, 14)]


def wx(z):
    """The wing's leading and trailing edge at z."""
    u = (z - 48) / 342
    return 664 - 24 * u, 505 + 73 * u


def strip(z0, z1, u0, u1):
    (a0, b0), (a1, b1) = wx(z0), wx(z1)
    return [(a0 + (b0 - a0) * u0, z0), (a1 + (b1 - a1) * u0, z1), (a1 + (b1 - a1) * u1, z1), (a0 + (b0 - a0) * u1, z0)]


def top():
    k = KEY
    body = outline([tp_(x, -w) for x, t, b, w in ST], [tp_(x, w) for x, t, b, w in ST])
    o = [SVG.format(c=' class="sk-turn"'),
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
         '<path class="sk-bg" d="' + ''.join(f'M{x} 0 V340 ' for x in range(50, 1000, 100)) + ''.join(f'M0 {y} H1000 ' for y in (20, 120, 220, 320))
         + '" stroke="#B3BBBE" stroke-width="1.2"></path>',
         '<path class="sk-bg" d="M0 170 H1000" stroke="#E2B13C" stroke-width="3"></path>',
         f'<defs><linearGradient id="tp{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C2CBD0"></stop><stop offset=".5" stop-color="#FFFFFF"></stop><stop offset="1" stop-color="#C2CBD0"></stop></linearGradient></defs>']
    sh = ''.join(poly(T(p, s), '#000', 'none', 0) for s in (-1, 1) for p in (WINGP, STAB)) + path(body, '#000', 'none', 0)
    o.append(f'<g class="sk-bg" transform="translate(10 12)" opacity=".15">{sh}</g>')
    for s in (-1, 1):
        o += [poly(T([(870, 18), (866, 40), (846, 58), (840, 48), (854, 34), (852, 18)], s), '#A58A72', N, .9),
              poly(T(STAB, s), WING, N, 1.2), poly(T([(122, 14), (114, 158), (102, 158), (92, 14)], s), SURF, N, .8),
              poly(T(WINGP, s), WING, N, 1.4), poly(T(strip(50, 232, .76, 1), s), SURF, N, .8), poly(T(strip(238, 386, .76, 1), s), SURF2, N, .8),
              poly(T(strip(52, 78, .14, .62), s), MATT, 'none', 0), poly(T([(640, 390), (628, 400), (584, 400), (578, 394)], s), ORANGE, N, .9),
              path('M{} {} L{} {}'.format(*tp_(636, 384 * s), *tp_(690, 384 * s)), 'none', N, 1.4)]
    o += [poly(T(strip(86, 300, .14, .62)), CREAM, GREY, 1.1, f' fill-opacity=".25" {DASH}'),
          path(body, f'url(#tp{k})', N, 1.5),
          poly(T([(896, 13), (735, 20), (724, 0), (735, -20), (896, -13)]), MATT, 'none', 0),
          path('M{} {} Q{} {} {} {} L{} {} Q{} {} {} {} L{} {} Q{} {} {} {} L{} {} Q{} {} {} {} Z'.format(
              *tp_(730, 0), *tp_(726, 24), *tp_(700, 29), *tp_(560, 31), *tp_(500, 31), *tp_(480, 25), *tp_(471, 0), *tp_(480, -25), *tp_(500, -31), *tp_(560, -31), *tp_(700, -29), *tp_(726, -24), *tp_(730, 0)), GLASS, N, 1.1)]
    for x in (622, 500):
        o += [rect(*tp_(x - 18, -13), 32 * TS, 26 * TS, DARK, 'none', 0, 2), circ(*tp_(x, 0), 3.6, '#E4E9EB', N, .8)]
    o += [path('M{} {} L{} {}'.format(*tp_(571, -31), *tp_(571, 31)), 'none', '#E9ECEE', 2.4),
          poly(T([(358, 0), (266, 2.4), (204, 3), (204, -3), (266, -2.4)]), FIN, N, .9), poly(T([(204, 3), (168, 1.6), (168, -1.6), (204, -3)]), FIN2, N, .8),
          poly(T([(446, 0), (432, 3.5), (422, 0), (432, -3.5)]), GREY, N, .7),
          f'<ellipse cx="{tp_(906, 0)[0]}" cy="170" rx="3" ry="{91 * TS:.1f}" fill="#8E9CA5" fill-opacity=".3"></ellipse>',
          path('M{} {} L{} {}'.format(*tp_(906, -89), *tp_(906, 89)), 'none', DARK, 2.8, ' stroke-linecap="round"'),
          path('M{} {} Q{} {} {} {} Q{} {} {} {} Z'.format(*tp_(896, -18), *tp_(920, -12), *tp_(930, 0), *tp_(920, 12), *tp_(896, 18)), '#D3DADE', N, 1),
          light(*tp_(634, -396), RED, 2.8), light(*tp_(634, 396), GREEN, 2.8),
          f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(706, 26, 4, RED, "none", 0)}<text x="716" y="30">LEFT</text>'
          f'{circ(706, 316, 4, GREEN, "none", 0)}<text x="716" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views (the side view's scale)
def prop(cx, cy, ccw):
    """Five blades; they turn clockwise seen from the cockpit, so counter-clockwise (ccw) seen from ahead."""
    one = 'M-5 -14 C-9 -34 -10 -56 -6 -84 Q-2 -91 3 -90 C7 -66 7 -36 5 -14 Z'
    blades = ''.join(f'<g transform="translate({cx} {cy}) rotate({i * 72 + 14}){" scale(-1 1)" if ccw else ""}">' + path(one, DARK, N, .7)
                     + path('M-6.6 -76 L-6 -84 Q-2 -91 3 -90 L4.6 -76 Z', '#E2E6E3', 'none', 0) + '</g>' for i in range(5))
    return f'<circle cx="{cx}" cy="{cy}" r="91" fill="#8E9CA5" fill-opacity=".14"></circle><g class="sk-prop{" ccw" if ccw else ""}" style="transform-origin: {cx}px {cy}px">{blades}</g>'


def end(rear):
    k = KEY + ('R' if rear else 'F')
    M = lambda pts, s: [(500 + s * z, y) for z, y in pts]
    wy = lambda z: 243 - 36 * z / 398
    o = [SVG.format(c=' class="sk-turn"'), nb.sky(k, 314),
         '<path class="sk-bg" d="M497 318 V340 M503 318 V340" stroke="#F3F0E8" stroke-width="2"></path>',
         f'<defs><linearGradient id="bd{k}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#B9C4CA"></stop><stop offset=".5" stop-color="#FFFFFF"></stop><stop offset="1" stop-color="#B9C4CA"></stop></linearGradient>'
         f'<radialGradient id="sp{k}" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset="1" stop-color="#8E9CA5"></stop></radialGradient></defs>']
    fin = [poly([(497, 176), (498.4, 51), (501.6, 51), (503, 176)], FIN2 if rear else FIN, N, 1.1)]
    stab = [poly(M([(0, 188), (165, 189.4), (165, 192.4), (0, 195)], s), SURF if rear else WING, N, 1.1) for s in (-1, 1)]
    if rear:
        o.append(prop(500, 206, False))
    else:
        o += fin + stab
    for s in (-1, 1):
        # the wing rising to its tip, the winglet, the probe, flaps and ailerons from behind
        o += [poly(M([(26, wy(26) - 11), (396, wy(396) - 3), (396, wy(396) + 2), (26, wy(26) + 6)], s), WING, N, 1.4),
              poly(M([(396, wy(396) - 3), (408, 183), (400, wy(396) + 2)], s), ORANGE, N, 1.1), rect(500 + s * 384 - 2.5, 207, 5, 5, DARK, N, .6, 2)]
        if rear:
            o += [poly(M([(50, wy(50) - 2), (232, wy(232) - 1), (232, wy(232) + 3), (50, wy(50) + 5)], s), SURF, N, .8), poly(M([(238, wy(238) - 1), (386, wy(386) - 1), (386, wy(386) + 2), (238, wy(238) + 3)], s), SURF2, N, .8)]
        for z, h in ((112, 14), (196, 10)):
            o.append(rect(500 + s * z - 3, wy(z) + 3, 6, h, SURF, N, .8, 3))
        # the main leg, its door and wheel
        g = 500 + s * 135
        o += [rect(g - 4, 234, 8, 36, LIP, N, .9), rect(g - 2.5, 264, 5, 26, '#D3DADE', N, .7), poly([(g + s * 15, 233), (g + s * 18, 233), (g + s * 16, 276), (g + s * 13, 276)], SKIN2, N, .8), rect(g - s * 5 - 7, 278, 14, 38, DARK, N, 1, 5), path(f'M{g - s * 5 - 3} 280 V314 M{g - s * 5 + 3} 280 V314', 'none', '#4A5A66', .9)]
        # the wing root's fillet
        o.append(poly(M([(24, 206), (36, 226), (62, wy(62) - 9), (62, wy(62) + 5), (20, 250)], s), '#D3DADE', N, 1))
    o += [rect(496.5, 246, 7, 34, LIP, N, .9), rect(493, 284, 14, 32, DARK, N, 1, 5)]
    for s in (-1, 1):
        o.append(poly(M([(9, 249), (12, 249), (14, 262), (11, 262)], s), SKIN2, N, .8))
    # the body: a tall oval, the canopy on top of it
    o.append(path('M500 103 C523 103 536 132 536 178 C536 226 526 252.5 500 252.5 C474 252.5 464 226 464 178 C464 132 477 103 500 103 Z', f'url(#bd{k})', N, 1.6))
    if rear:
        o += [path('M500 157 C514 157 523 170 523 192 C523 214 514 228 500 228 C486 228 477 214 477 192 C477 170 486 157 500 157 Z', 'none', '#B9C3C8', 1),
              *[poly(M([(26, 190), (44, 190), (56, 193), (56, 204), (44, 204), (26, 204)], s), '#A58A72', N, 1) for s in (-1, 1)], *[f'<ellipse cx="{500 + s * 52}" cy="198" rx="7.5" ry="8.5" fill="{DARK}" stroke="{N}" stroke-width="1"></ellipse>' for s in (-1, 1)],
              *[poly(M([(8, 214), (11, 214), (15, 227), (12, 227)], s), FIN2, N, .8) for s in (-1, 1)], circ(500, 197.5, 8, '#D5DBDF', GREY, 1), *fin, *stab, light(500, 197.5, WHITE, 2.6)]
    else:
        o += [path('M500 103 C520 103 532 126 535 160 Q518 171 500 171 Q482 171 465 160 C468 126 480 103 500 103 Z', GLASS, N, 1.3),
              path('M485 160 Q486 141 500 141 Q514 141 515 160 Z', SEATC, 'none', 0), circ(500, 132, 9.5, '#E4E9EB', N, .9), path('M491 131 A9.5 9.5 0 0 1 509 131 L507 137 H493 Z', '#2A3A46', N, .6), rect(494, 143, 12, 14, 'none', '#DCEBF2', 1.2, 2),
              path('M472 152 C474 128 482 112 494 107', 'none', '#FFFFFF', 2.6, ' stroke-opacity=".75" stroke-linecap="round"'),
              path('M466 164 Q500 178 534 164 C530 172 526 180 524 190 Q500 178 476 190 C474 180 470 172 466 164 Z', MATT, N, .8),
              path('M500 181 C516 181 526 192 526 208 C526 228 516 241 500 241 C484 241 474 228 474 208 C474 192 484 181 500 181 Z', f'url(#bd{k})', N, 1.2),
              f'<ellipse cx="500" cy="231" rx="13" ry="6.5" fill="{DARK}" stroke="#E2E7EA" stroke-width="2.4"></ellipse><ellipse cx="500" cy="231" rx="14.4" ry="7.9" fill="none" stroke="{N}" stroke-width=".9"></ellipse>',
              *[path(f'M{500 + s * 24} 191 L{500 + s * 46} 190 Q{500 + s * 58} 191 {500 + s * 58} 198 Q{500 + s * 58} 205 {500 + s * 46} 206 L{500 + s * 24} 206 Z', '#A58A72', N, 1.1) for s in (-1, 1)],
              prop(500, 206, True), circ(500, 206, 18, f'url(#sp{k})', N, 1.2), circ(500, 206, 3, '#FFFFFF', 'none', 0, ' fill-opacity=".8"')]
    o += [light(103, 204, RED if rear else GREEN), light(897, 204, GREEN if rear else RED),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
NBT = {n: p for n, _, p, _ in nb.PARTS}
NBV = {v: {r[0]: r[7] for r in rows} for v, rows in nb.VIEWS.items()}
PARTS = [
    (1, 'Propeller', 'Five blades that turn at a nearly steady speed. A governor changes their angle instead: fine for take-off, coarse for fast flight. If the engine stops, the blades turn edge-on to the wind, so they hold the aircraft back as little as possible.',
     (897, 115, 18, 182, (906, 146), None)),
    (2, 'Spinner', 'The pointed cap over the middle of the propeller. It covers the parts that turn the blades and guides the air smoothly round the nose.', (912, 188, 20, 36, (962, 236), (922, 208))),
    (3, 'Air intake', 'An opening under the spinner that catches fresh air for the engine. It lies low on the nose, and the air is led to the back of the engine before it goes in.', (866, 222, 24, 20, (862, 276), (880, 234))),
    (4, 'Engine (turboprop)', 'A small gas turbine of about 1,200 kW, about ten times as strong as the engine of a two-seat club trainer. Most of its power turns the propeller. In this kind of engine the air goes in at the back and flows forward, the opposite way from an airliner\'s engine.',
     (758, 188, 78, 40, (800, 208), None)),
    (5, 'Exhaust pipes', 'Two short bent pipes, one on each side. They are near the front because the hot gas leaves the engine there. They point backward, so the gas gives a little extra push.', (840, 186, 30, 22, (846, 142), (856, 192))),
    (6, 'Anti-glare panel', 'The top of the nose is painted matt and dark. A shiny or light nose would reflect the sun into the pilots\' eyes.', (740, 160, 80, 22, (790, 134), (780, 172))),
    (7, 'Firewall', 'A metal wall between the engine and the front cockpit. If the engine catches fire, it keeps the flames away from the pilots.', (740, 160, 10, 90, (726, 282), (745, 236))),
    (8, 'Canopy', 'One long clear cover over both cockpits. It gives the pilots a view all round, and it is strengthened to withstand hitting a bird.', (471, 103, 257, 70, (540, 74), (552, 110))),
    (9, 'Front cockpit (student)', 'The student sits in front and sees the same as the pilot of a single-seat jet. The stick, the throttle and the screens are laid out like those of a fighter, which makes the next step easier.',
     (640, 150, 50, 64, (664, 194), None)),
    (10, 'Rear cockpit (instructor)', 'The instructor sits behind and a little higher, to see over the student\'s head. Both cockpits have full controls, so the instructor can take over at any moment.', (520, 145, 50, 62, (546, 192), None)),
    (11, 'Ejection seats', 'Each pilot sits on a seat with a rocket under it. If the aircraft cannot be saved, it fires the pilot clear and a parachute opens by itself. It works even from the ground, standing still.', (598, 108, 32, 88, (640, 78), (610, 128))),
    (12, 'Cockpit displays', 'Screens in both cockpits show speed, height, the map and the engine. In front of the student, a sheet of glass can show the most important numbers against the sky: a head-up display, as in a fighter.', (688, 156, 20, 32, (742, 116), (697, 162))),
    (13, 'Wing', 'A straight wing at the bottom of the fuselage, a low wing. It leaves the view up and to the sides free, and it is strong enough for loops, rolls and tight turns, in which it carries up to 7 times the aircraft\'s weight.',
     (505, 206, 158, 44, (560, 238), None)),
    (14, 'Winglets', 'The wingtips bend up into small fins. They weaken the swirl of air at the tip, which lowers the drag.', (578, 183, 64, 24, (500, 212), (590, 190))),
    (15, 'Flaps', NBT[23], None),
    (16, 'Ailerons', NBT[24], None),
    (17, 'Fuel tanks', 'About 490 kg of fuel is carried in the wings, enough for a flight of about 1,150 km.', None),
    (18, 'Walkway', 'A dark, rough strip on each wing, next to the fuselage. The pilots step there when they climb into the cockpits; the rest of the wing is smooth and slippery.', None),
    (19, 'Pitot tubes', 'A thin tube at each wingtip, pointing forward into undisturbed air, far from the propeller. It measures the airspeed.', (642, 203, 44, 10, (700, 236), (676, 209))),
    (20, 'Nose landing gear', 'One wheel under the nose that steers the aircraft on the ground. After take-off the leg folds up and doors close behind it.', (780, 244, 40, 72, (760, 296), (788, 300))),
    (21, 'Main landing gear', 'Two legs set wide apart, which keeps the aircraft steady on the ground. They are built for hard landings, as students make a lot of them, and fold inward into the wings.', (582, 252, 42, 64, (650, 292), (614, 292))),
    (22, 'Fuselage', 'A slim body, only 96 cm wide: just enough for one seat behind the other. That makes less drag than two seats side by side. The cockpits are pressurised, so the crew can fly high.', (300, 150, 150, 80, (400, 214), None)),
    (23, 'Vertical stabiliser (fin)', NBT[29], (206, 52, 150, 112, (236, 142), None)),
    (24, 'Rudder', 'The hinged back part of the fin, moved with pedals. A strong propeller tries to swing the nose to one side at take-off; the student learns to hold it straight with the rudder.', (168, 51, 42, 128, (188, 110), None)),
    (25, 'Horizontal stabiliser', 'The small wing at the tail. It keeps the nose from pitching up and down by itself. It sits behind the fin, so the fin and rudder stay in clean air and still work in a spin.', (118, 186, 54, 10, (110, 154), (138, 189))),
    (26, 'Elevators', NBT[28], (80, 186, 38, 9, (62, 222), (96, 191))),
    (27, 'Ventral fins', 'Two small fins under the tail. They help to keep the aircraft straight when it flies with its nose high.', (186, 207, 52, 20, (212, 262), (212, 220))),
    (28, 'Antennas', 'Blades and a thin rod on the back and under the belly, for the radios, navigation and the transponder, which answers the radar of air traffic control.', (422, 103, 26, 22, (402, 82), (432, 110))),
    (29, 'Navigation lights', NBT[35], None),
]
DESC = {n: p for n, _, p, _ in PARTS}


def R(x0, x1, z0, z1):
    (a, b), (c, d) = tp_(x0, z0), tp_(x1, z1)
    return round(a), round(b), round(c - a), round(d - b)


I = lambda x, z: tuple(map(round, tp_(x, z)))
TOP = [
    (1, *R(898, 914, -91, 91), (720, 130), I(906, -60), 'From above, the propeller is a thin line across the nose.'),
    (5, *R(838, 872, 18, 58), (640, 236), I(850, 48), 'From above you see both pipes, bent outward and back.'),
    (6, *R(740, 890, -18, 18), (640, 112), I(800, -6), None),
    (8, *R(471, 730, -31, 31), (536, 170), None, None),
    (13, *R(590, 655, -340, -200), (554, 70), None, None),
    (14, *R(578, 640, -401, -390), (480, 26), I(590, -396), None),
    (15, *R(506, 570, -232, -50), (444, 108), I(535, -150), 'From above, the flaps are on the inner half of the back edge of each wing.'),
    (16, *R(548, 600, -386, -238), (460, 62), I(570, -320), 'From above, the ailerons are on the outer half of the back edge of each wing.'),
    (17, *R(565, 645, 86, 300), (541, 246), None, None),
    (18, *R(566, 640, 52, 78), (610, 280), I(600, 66), None),
    (19, *R(640, 692, 380, 388), (620, 318), I(684, 384), None),
    (22, *R(300, 450, -28, 28), (450, 170), None, None),
    (23, *R(204, 358, -8, 8), (420, 214), I(290, 2), 'From above the fin is a thin line, in front of the tailplane.'),
    (24, *R(168, 204, -8, 8), (370, 246), I(186, 1), None),
    (25, *R(122, 170, -160, -20), (330, 90), I(140, -100), 'From above you see that the tailplane sits at the very end, behind the fin.'),
    (26, *R(92, 122, 16, 160), (296, 214), I(108, 80), NBV['top'][28]),
    (29, *R(622, 646, -404, -388), (600, 30), I(634, -396), NBV['top'][35]),
]
FRONT = [
    (1, 409, 115, 182, 182, (572, 262), (529, 268), 'From ahead you see all five blades. Here they turn anticlockwise; from the cockpit they turn clockwise.'),
    (2, 482, 188, 36, 36, (500, 206), None, None),
    (3, 484, 222, 32, 18, (440, 276), (490, 233), 'From ahead the air intake is the oval opening under the spinner.'),
    (5, 524, 188, 36, 20, (600, 160), (552, 194), 'From ahead the two exhaust pipes stick out like short arms beside the nose.'),
    (8, 465, 103, 70, 66, (410, 110), (478, 126), None),
    (13, 130, 206, 220, 40, (250, 222), None, 'From ahead you see that the wings rise a little towards the tips. That helps the aircraft to level itself after a bump.'),
    (14, 892, 182, 18, 28, (930, 160), (904, 192), None),
    (19, 880, 206, 9, 8, (862, 262), (884, 210), None),
    (20, 492, 246, 16, 70, (530, 300), (506, 300), None),
    (21, 616, 234, 40, 82, (690, 292), (636, 298), None),
    (23, 496, 51, 8, 54, (560, 70), (501, 74), None),
    (25, 336, 187, 74, 8, (320, 150), (350, 191), None),
    (29, 95, 196, 16, 16, (80, 160), (103, 204), NBV['front'][35]),
]
REAR = [
    (15, 270, 218, 180, 24, (350, 232), None, None),
    (16, 114, 204, 148, 20, (190, 262), (190, 216), None),
    (24, 496, 51, 8, 125, (560, 80), (501, 100), None),
    (26, 336, 187, 160, 9, (350, 150), (380, 191), 'From behind you see the elevators along the whole back edge of the tailplane.'),
    (27, 484, 213, 32, 15, (560, 290), (513, 224), None),
    (5, 440, 188, 34, 20, (420, 262), (446, 202), 'From behind you look into the open ends of the two pipes.'),
    (14, 90, 182, 18, 28, (70, 160), (96, 192), None),
    (21, 616, 234, 40, 82, (690, 292), (636, 298), None),
    (29, 889, 196, 16, 16, (930, 170), (897, 204), NBV['rear'][35]),
    (22, 464, 104, 72, 60, (516, 146), None, 'From behind you see how slim and tall the body is.'),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('tandem-seats', 'Airframe', 'Tandem seats', 'Two seats one behind the other, as on a tandem bicycle. The aircraft can be slimmer than with seats side by side, and both pilots see well to both sides.', [KEY, 'side', 10], ['tandem seats', 'tandem']),
    ('basic-trainer', 'Airport and safety', 'Basic trainer', 'An aircraft in which air force students learn to fly after their first lessons: aerobatics, flying in formation and flying on instruments. After it they move on to a jet trainer.', [KEY, 'side', 9], ['basic trainer', 'military trainer']),
]


# ====================================================================== entry
def entry():
    return bj.hc_entry(KEY, 'cargo', 'Military trainer', 'Military trainer: HÜRKUŞ', 'Cargo and military aircraft',
                       'HÜRKUŞ is a two-seat aircraft made in Türkiye by Turkish Aerospace (TUSAŞ). Air force students learn aerobatics, formation and instrument flying in it before they move on to jets. It is named after Vecihi Hürkuş, a pilot who built aircraft in Türkiye in the 1920s; the name means "free bird". The first version flew on 29 August 2013. This page shows the new generation, which first flew on 30 December 2024.',
                       [['Length', '11.35 m'], ['Wingspan', '10.86 m'], ['Height', '3.53 m'], ['Crew', 'two, student and instructor'],
                        ['Engine', 'one turboprop, 1,600 hp (about 1,200 kW)'], ['Top speed', '593 km/h'], ['Highest altitude', 'about 9,100 m'], ['Range', 'about 1,150 km'],
                        ['Climbs at up to', '19 m per second'], ['Turns at up to', '7 g'], ['MTOW', '3.3 t']],
                       PARTS, VIEWS, DESC)


if __name__ == '__main__':
    bj.run(KEY, side, end, top, entry, PARTS, VIEWS, TERMS, 11.35)
