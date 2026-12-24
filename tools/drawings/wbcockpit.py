"""Aircraft structure: the flight deck of an airliner (SHIPS entry 'wbcockpit', group 'struct'), and its
glossary terms.

    python3 tools/drawings/wbcockpit.py

Writes the drawing (<sc-if value="{{is.wbcockpit}}">) before <!--end drawings-->, the SHIPS entry before /*end craft*/,
the glossary terms before /*end gloss*/ and the drawing's words in SVGT, all between markers, so running it again
replaces them. Run it after wbsection.py, so the flight deck follows the fuselage section in the list.

Seen from behind the pilots' seats, looking forward: the captain sits on the left, the first officer on the right,
either side of the centre line at x = 500. A generic layout with sidesticks and six screens, drawn for this site, not
any one aircraft's. The pedestal is tipped up, so its top shows. The 3D model is wbcockpit() in tools/models/model3d.js.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from narrowbody import f, path, poly, rect, circ, text, badge, N, DARK, FONT  # noqa: E402
from wbsection import check, install, mirror  # noqa: E402

KEY = 'wbcockpit'
WORDS = ['FLIGHT DECK', 'from behind, looking forward', 'dashed: hidden from view']
WALL, PANEL, SUB, SCREEN, BROW = '#C5CCCB', '#5F7482', '#33414B', '#0B141B', '#262F36'
CONS, FAB, FAB2, LIGHT, KNOB = '#74848E', '#3D5A70', '#2F4759', '#E9ECEE', '#AEB9BF'
GRN, AMB, CYA, MAG, WHT = '#4FD08A', '#F2B33E', '#58C4E8', '#D86AD8', '#F2F5F6'
WIN = {'front': 'M494 38 Q494 33 488 32 L402 27 Q394 27 390 34 L364 80 Q361 88 370 88 L487 84 Q494 84 494 77 Z',
       'side': 'M378 27 Q384 28 380 35 L354 82 Q351 88 343 88 L240 95 Q231 95 233 87 L250 42 Q253 34 262 33 Z',
       'aft': 'M236 36 Q242 36 240 42 L223 90 Q220 97 212 98 L158 105 Q148 106 152 97 L176 52 Q180 44 188 42 Z'}


def flip(o):
    return f'<g transform="translate(1000 0) scale(-1 1)">{o}</g>'


def line(d, c, w=1, extra=''):
    return path(d, 'none', c, w, extra) if extra else path(d, 'none', c, w)


def knob(x, y, r=3):
    return circ(x, y, r, KNOB, N, .6) + line(f'M{f(x)} {f(y)} L{f(x)} {f(y - r * .8)}', SUB, .9)


def btn(x, y, w=5, h=3.4, lit=None):
    return rect(x, y, w, h, '#1E272E', '#0F1519', .4, rx=.7) + (rect(x + w * .2, y + h * .35, w * .6, h * .3, lit, sw=0) if lit else '')


def screen(x, y, s, o):
    """A square screen with a bezel; o is drawn in a square of 60 units."""
    return (rect(x - 2, y - 2, s + 4, s + 4, '#1A2228', N, 1, rx=4) + rect(x, y, s, s, SCREEN, sw=0, rx=2)
            + f'<g transform="translate({f(x)} {f(y)}) scale({s / 60:.3f})">{o}</g>')


def pfd():
    o = rect(15, 13, 30, 16, '#2F80D0', sw=0) + rect(15, 29, 30, 16, '#8F5B2E', sw=0) + line('M15 29 L45 29', WHT, .8)
    for y, w in ((25, 3), (21, 6), (33, 3), (37, 6)):
        o += line(f'M{30 - w} {y} L{30 + w} {y}', WHT, .5)
    o += line('M18 19 A15 15 0 0 1 42 19', WHT, .6) + poly([(30, 14.4), (28.4, 17), (31.6, 17)], AMB, 'none', 0)
    o += line('M19 29 L25 29 L25 31 M41 29 L35 29 L35 31', '#101010', 2.4) + line('M19 29 L25 29 L25 31 M41 29 L35 29 L35 31', AMB, 1.3) + rect(29.2, 28.2, 1.6, 1.6, AMB, sw=0)
    o += line('M25 27 L35 27 M31.5 23 L31.5 34', GRN, .8)
    for x, side in ((4, 1), (48, -1)):
        o += rect(x, 13, 8, 32, '#4A565E', sw=0) + ''.join(line(f'M{x + (5 if side > 0 else 0)} {y} L{x + (8 if side > 0 else 3)} {y}', WHT, .5) for y in range(15, 45, 4))
        o += rect(x - .6, 26.4, 9.2, 5.2, SCREEN, '#F2F5F6', .5) + rect(x + 1.6, 28.2, 4.8, 1.6, WHT if side > 0 else GRN, sw=0)
    o += rect(15, 50, 30, 5, '#4A565E', sw=0) + ''.join(line(f'M{x} 50 L{x} 52', WHT, .5) for x in range(17, 45, 4))
    return o + ''.join(rect(6 + 13 * i, 5, 8, 1.8, c, sw=0) for i, c in enumerate((GRN, CYA, GRN, CYA)))


def nd():
    o = line('M4 25 A36 36 0 0 1 56 25', WHT, .9) + ''.join(line(f'M{x1} {y1} L{x2} {y2}', WHT, .7) for x1, y1, x2, y2 in ((12, 19, 10.8, 16.8), (21, 15.2, 20.4, 12.8), (30, 14, 30, 11.4), (39, 15.2, 39.6, 12.8), (48, 19, 49.2, 16.8)))
    o += f'<g stroke-dasharray="3 2.4">{line("M14 36 A22 22 0 0 1 46 36", WHT, .6)}{line("M21 45 A12 12 0 0 1 39 45", WHT, .6)}</g>'
    o += path('M12 29 q4 -7 9 -4 q4 5 -2 8 q-7 2 -7 -4 Z', '#3FA36B', 'none', 0) + path('M15 28.4 q2 -3 4 -1.6 q1.4 2 -1 3 q-3 .4 -3 -1.4 Z', AMB, 'none', 0)
    o += line('M30 47 L31.5 35 L38 26 L39 16', MAG, 1.1) + ''.join(poly([(x, y - 2), (x + 2, y), (x, y + 2), (x - 2, y)], SCREEN, WHT, .7) for x, y in ((31.5, 35), (38, 26)))
    o += line('M30 45 L30 54 M25.5 49 L34.5 49 M28 53 L32 53', AMB, 1.2)
    return o + rect(4, 4, 11, 1.7, WHT, sw=0) + rect(4, 7, 8, 1.5, GRN, sw=0) + rect(45, 4, 11, 1.7, GRN, sw=0) + rect(48, 7, 8, 1.5, WHT, sw=0)


def ewd():
    o = ''
    for y, a in ((14, (4.6, -4.4)), (29, (2.6, -5.6))):
        for x in (17, 43):
            o += line(f'M{x - 7} {y + 1.6} A7 7 0 1 1 {x + 6.6} {y + 2.4}', WHT, .7) + line(f'M{x + 6.9} {y - 1.4} A7 7 0 0 1 {x + 5} {y + 4.8}', '#E0483C', 1.1)
            o += line(f'M{x} {y} L{x + a[0]} {y + a[1]}', GRN, 1) + rect(x - 1, y + 2.4, 6, 2.4, GRN, sw=0)
        o += rect(28, y - 2, 4, 1.4, WHT, sw=0)
    o += line('M3 38.4 L57 38.4', WHT, .5)
    for i in range(4):
        o += rect(5, 42 + 4 * i, (20, 15, 23, 12)[i], 1.7, (AMB, WHT, GRN, GRN)[i], sw=0) + rect(35, 42 + 4 * i, (13, 18, 10, 15)[i], 1.7, GRN, sw=0)
    return o


def sd():
    """The hydraulic systems, side by side: reservoir, pump and pressure."""
    o = rect(4, 4, 15, 1.8, WHT, sw=0) + line('M3 53 L57 53', WHT, .5)
    for x in (13, 30, 47):
        o += line(f'M{x} 17 L{x} 26 M{x} 33 L{x} 42', GRN, .9) + rect(x - 5, 9.4, 10, 4, '#4A565E', sw=0) + rect(x - 3.4, 10.6, 6.8, 1.6, WHT, sw=0)
        o += rect(x - 3.6, 26, 7.2, 7, 'none', GRN, .9) + line(f'M{x} 27.6 L{x} 31.4', GRN, 1) + poly([(x, 14.4), (x - 1.9, 17.6), (x + 1.9, 17.6)], GRN, 'none', 0)
        o += rect(x - 3.4, 42, 6.8, 6.4, '#4A565E', sw=0) + rect(x - 2.2, 44.4, 4.4, 2.4, GRN, sw=0) + rect(x - 5, 55, 10, 1.6, GRN, sw=0)
    return o + line('M17 21.4 L26 21.4', WHT, .7) + poly([(20.4, 19.8), (17.6, 21.4), (20.4, 23)], WHT, 'none', 0)


def side_half():
    """Everything the two pilots each have, drawn for the left side."""
    o = [path('M0 210 L150 214 Q226 216 236 226 L262 340 L0 340 Z', CONS, N, 1.4), line('M0 219 L148 223 Q218 225 228 232', '#91A0A8', 1)]
    # tablet on its arm, tiller, sidestick, armrest, oxygen mask box
    o.append(line('M108 216 L112 180', SUB, 4) + rect(98, 212, 22, 6, SUB, N, .8, rx=3))
    o.append(poly([(72, 134), (140, 142), (140, 190), (72, 190)], '#1A2228', N, 1.2) + poly([(76, 138.6), (136, 145.6), (136, 186), (76, 186)], '#EEF3F2', 'none', 0) + poly([(76, 138.6), (136, 145.6), (136, 150), (76, 144)], '#2F6FA0', 'none', 0)
             + line('M84 180 L126 155', '#8C999F', 4.4) + line('M84 180 L126 155', WHT, .7) + line('M80 168 L118 151 M100 184 L94 164 M116 182 L108 160', '#C9B88A', 2) + rect(118, 172, 12, 8, '#C9D3DA', sw=0))
    o.append(path('M152 236 a22 8 0 0 0 44 0 l0 4 a22 8 0 0 1 -44 0 Z', BROW, 'none', 0) + f'<ellipse cx="174" cy="236" rx="22" ry="8" fill="#39454E" stroke="{N}" stroke-width="1"></ellipse><ellipse cx="174" cy="235" rx="15" ry="5" fill="none" stroke="#8E9CA5" stroke-width="1"></ellipse>'
             + line('M160 231 L160 224', '#C9D3DA', 2) + circ(160, 221, 4, LIGHT, N, .8))
    o.append(path('M196 262 Q198 254 208 254 L238 254 Q246 254 248 262 L252 282 Q252 288 244 288 L200 288 Q192 288 193 281 Z', SUB, N, 1)
             + path('M206 274 Q208 266 214 263 L230 263 Q237 266 239 274 Q222 281 206 274 Z', '#141B20', N, .8)
             + path('M214 265 Q211 250 213 238 Q212 226 218 219 Q226 214 232 220 Q236 227 232 238 Q229 250 231 265 Q222 269 214 265 Z', '#2A343B', N, 1.1)
             + line('M217 244 Q223 247 229 244 M216.6 251 Q223 254 229.4 251', '#4B5A64', 1) + circ(223.5, 221.5, 2.8, '#D0453A', N, .7))
    o.append(path('M196 300 Q197 294 204 294 L250 294 Q257 294 258 300 L266 336 Q266 340 262 340 L194 340 Z', FAB2, N, 1.1))
    o.append('<g transform="translate(0 -14)">' + poly([(60, 266), (146, 266), (142, 252), (70, 252)], '#8C999F', N, 1) + poly([(60, 266), (146, 266), (144, 306), (56, 306)], '#5B6972', N, 1) + line('M103 252 L102 306', N, 1) + rect(90, 274, 26, 10, '#D0453A', N, .8, rx=3) + rect(68, 294, 16, 2.4, GRN, sw=0) + '</g>')
    # loudspeaker, reading light knobs, the two screens on their panel
    o.append(circ(258, 140, 13, '#2E3940', N, 1) + ''.join(line(f'M{f(258 - w)} {y} L{f(258 + w)} {y}', '#151C21', 1.4) for y, w in ((133, 8), (137, 10.6), (141, 11), (145, 9.8), (149, 6))) + knob(246, 164) + knob(258, 164) + knob(270, 164))
    o.append(rect(278, 121, 124, 61, '#53666F', '#46565F', 1, rx=5) + screen(284, 125, 53, pfd()) + screen(343, 125, 53, nd()))
    # the folding table, the rudder pedals behind the seat, the seat
    o.append(poly([(292, 194), (390, 194), (398, 212), (284, 212)], '#A7B1B5', N, 1.1) + poly([(284, 212), (398, 212), (398, 216), (284, 216)], '#7F8B91', N, .8) + poly([(312, 197), (372, 197), (376, 209), (308, 209)], '#F3F0E8', 'none', 0)
             + line('M318 200 L362 200 M316 203 L352 203 M314 206 L366 206', '#7B8890', .9))
    c = 341
    o.append(line(f'M{c - 12} 250 L{c - 12} 236 M{c + 12} 250 L{c + 12} 236', '#C9D3DA', 3))
    o.append(path(f'M{c - 62} 340 L{c - 57} 262 Q{c - 56} 247 {c - 42} 246 Q{c} 241 {c + 42} 246 Q{c + 56} 247 {c + 57} 262 L{c + 62} 340 Z', FAB, N, 1.4)
             + path(f'M{c - 47} 340 L{c - 43} 268 Q{c - 42} 257 {c - 32} 256 Q{c} 252 {c + 32} 256 Q{c + 42} 257 {c + 43} 268 L{c + 47} 340 Z', '#4B5A64', N, .9)
             + line(f'M{c - 39} 330 L{c - 36} 270 Q{c - 35} 263 {c - 28} 262 Q{c} 259 {c + 28} 262 Q{c + 35} 263 {c + 36} 270 L{c + 39} 330', '#61717B', 1))
    o.append(path(f'M{c - 30} 224 Q{c - 29} 217 {c - 21} 217 Q{c} 214 {c + 21} 217 Q{c + 29} 217 {c + 30} 224 L{c + 31} 235 Q{c + 30} 242 {c + 22} 242 Q{c} 245 {c - 22} 242 Q{c - 30} 242 {c - 31} 235 Z', FAB2, N, 1.3) + line(f'M{c - 24} 222 Q{c} 219 {c + 24} 222', '#54718A', 1.2))
    for x in (c - 78, c + 63):
        o.append(rect(x, 290, 15, 50, '#2A353D', N, 1.1, rx=5))
    o.append(''.join(rect(c + dx, 278, 20, 30, 'none', '#DDE3E6', 1.3, rx=3, extra=' stroke-dasharray="4 3"') for dx in (-27, 7)))
    return ''.join(o)


def svg():
    o = ['<svg viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">',
         f'<defs><linearGradient id="sky{KEY}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8DB4CF"></stop><stop offset=".8" stop-color="#E6EEF0"></stop><stop offset="1" stop-color="#B9C4B4"></stop></linearGradient>'
         f'<linearGradient id="wal{KEY}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8E9BA1"></stop><stop offset=".45" stop-color="#B9C2C3"></stop><stop offset="1" stop-color="#8E9BA1"></stop></linearGradient></defs>']
    # the round wall of the fuselage: its frames bend in towards the ceiling
    o.append(rect(0, 0, 1000, 340, f'url(#wal{KEY})', sw=0))
    ribs = ''.join(line(f'M{x} 340 Q{x - 26} 130 {x + 118} 0', '#7D8A91', 1) for x in (30, 78))
    o.append(ribs + flip(ribs))
    # floor and the dark space ahead of the pedals
    o.append(rect(236, 180, 528, 160, '#36424B', sw=0))
    # windows in deep frames, the wipers and the post between the windshields
    wins = ''.join(path(d, '#2B353D', '#2B353D', 9) + path(d, f'url(#sky{KEY})', N, 1.4) for d in WIN.values()) + line('M410 40 L378 78 M424 36 L386 82', '#FFFFFF', 2, ' opacity=".35"')
    o.append(wins + flip(wins))
    wip = line('M474 85 L456 70', '#1D262C', 3) + line('M466 77 L420 50', '#0F1519', 2) + circ(475, 86, 3.4, '#1D262C', N, .6)
    o.append(wip + flip(wip))
    # overhead panel: three columns of small panels with buttons, the fire panel in the middle
    o.append(path('M372 0 L628 0 L618 23 Q616 27 610 27 L390 27 Q384 27 382 23 Z', PANEL, N, 1.4))
    for x0, x1 in ((386, 456), (544, 614)):
        for j, y in enumerate((1.6, 9.8, 18)):
            o.append(rect(x0, y, x1 - x0, 7, SUB, sw=0, rx=1.4) + ''.join(btn(x0 + 4 + 8 * i, y + 1.8, 5.4, 3.4, {0: CYA, 3: GRN}.get((i * 3 + j * 2) % 7)) if j < 2 else (knob(x0 + 7 + 8 * i, y + 3.6, 2.2) if i % 2 else line(f'M{x0 + 7 + 8 * i} {y + 5.4} L{x0 + 7 + 8 * i} {y + 1.8}', LIGHT, 1.8)) for i in range(8)))
    o.append(rect(460, 1.6, 80, 7, SUB, sw=0, rx=1.4) + ''.join(btn(464 + 8 * i, 3.4, 5.4, 3.4, GRN if i in (2, 6) else None) for i in range(9)))
    o.append(rect(460, 10.4, 80, 14.6, '#2A343B', '#8E9CA5', .8, rx=2) + ''.join(rect(x, 13, 18, 9.4, '#C93A30', '#F0B9B2', 1, rx=2) + rect(x + 4, 16.6, 10, 2, '#FFE9E4', sw=0) for x in (466, 491, 516)))
    # standby compass
    o.append(rect(497, 28, 6, 8, '#2B353D', sw=0) + rect(488, 35, 24, 18, '#1D262C', N, 1, rx=4) + rect(491.5, 39, 17, 9.6, '#E8E2D0', sw=0, rx=2) + line('M494 45 L494 42.4 M497 45 L497 42.4 M503 45 L503 42.4 M506 45 L506 42.4', SUB, .8) + line('M500 40 L500 48', '#D0453A', 1.2))
    # main panel, wider in the middle
    o.append(path('M232 112 L768 112 L764 176 Q762 188 750 188 L598 188 L594 222 L406 222 L402 188 L250 188 Q238 188 236 176 Z', PANEL, N, 1.4))
    half = side_half()
    o.append(half + flip(half).replace(pfd(), flip_back(pfd())).replace(nd(), flip_back(nd())))
    # the glareshield and the panels on its face
    o.append(path('M214 110 Q216 101 240 98 Q500 84 760 98 Q784 101 786 110 L784 115 Q782 118 774 118 L226 118 Q218 118 216 115 Z', BROW, N, 1.4) + line('M226 104 Q500 88 774 104', '#46535C', 1.2))
    o.append(rect(426, 97, 148, 20, PANEL, N, 1, rx=3) + rect(430, 99.4, 140, 7, SCREEN, sw=0, rx=1.6))
    for x, w in ((440, 14), (471, 14), (516, 19), (547, 15)):
        o.append(''.join(rect(x + i * w / 3, 101, w / 3 - 1.4, 3.8, '#F2A33E', sw=0) for i in range(3)) + knob(x + w / 2 - .7, 111.6, 3))
    o.append(btn(460, 110, 6, 3.6, WHT) + btn(490, 110, 5.4, 3.6, GRN) + btn(497, 110, 5.4, 3.6, GRN) + btn(504, 110, 5.4, 3.6, GRN) + btn(538, 110, 6, 3.6, WHT))
    for x0 in (362, 582):
        o.append(rect(x0, 98, 56, 19, PANEL, N, 1, rx=3) + rect(x0 + 4, 100.4, 13, 5.4, SCREEN, sw=0, rx=1) + rect(x0 + 6, 101.8, 8, 2.6, '#F2A33E', sw=0) + ''.join(btn(x0 + 20 + 6.6 * i, 101, 5, 3.4, GRN if i == 1 else None) for i in range(5)) + knob(x0 + 10, 111.6, 2.8) + knob(x0 + 28, 111.6, 3.2) + knob(x0 + 44, 111.6, 3.2))
    for x, c in ((326, '#E0483C'), (340, AMB), (650, AMB), (664, '#E0483C')):
        o.append(rect(x, 103, 11, 9, '#141B20', N, .6, rx=1.6) + rect(x + 1.8, 104.8, 7.4, 5.4, c, sw=0, rx=.8))
    # the centre screens, the standby instrument, the landing gear lever
    o.append(screen(475.5, 121, 49, ewd()))
    o.append(screen(477.5, 175.5, 45, sd()))
    o.append(rect(415, 126, 40, 38, '#1A2228', N, 1, rx=4) + rect(418.4, 129, 33.2, 28, SCREEN, sw=0, rx=1.5) + rect(426, 131, 18, 12, '#2F80D0', sw=0) + rect(426, 143, 18, 12, '#8F5B2E', sw=0) + line('M428 143 L433 143 M437 143 L442 143', AMB, 1.6) + line('M432 138 L438 138 M432 148 L438 148', WHT, .6)
             + rect(420, 131, 4, 24, '#4A565E', sw=0) + rect(446, 131, 4, 24, '#4A565E', sw=0) + ''.join(btn(420 + 8 * i, 158.6, 5, 3) for i in range(4)))
    o.append(rect(543, 122, 40, 62, SUB, N, 1, rx=3) + ''.join(rect(x, 125, 9, 8, '#10181D', sw=0, rx=1) + poly([(x + 1.8, 126.8), (x + 7.2, 126.8), (x + 4.5, 131.4)], GRN, 'none', 0) for x in (546.5, 558.5, 570.5))
             + rect(560, 137, 6, 40, '#0F1519', sw=0, rx=3) + line('M563 158 L563 168', '#C9D3DA', 3.4) + circ(563, 172, 8, LIGHT, N, 1.1) + circ(563, 172, 3.2, '#8E9CA5', N, .7) + btn(547, 142, 7, 5, GRN) + btn(572, 142, 7, 5, CYA))
    # ---- the pedestal, seen from above
    o.append(poly([(414, 224), (586, 224), (602, 340), (398, 340)], CONS, N, 1.4) + poly([(419, 226), (581, 226), (595, 340), (405, 340)], PANEL, '#4E616D', 1))
    for x0 in (421, 505):
        rows = ''.join(rect(x0 + 11, 231 + 2.7 * i, (14, 9, 11, 7, 12)[i], 1.4, GRN if i % 2 else WHT, sw=0) + rect(x0 + 63 - (6, 10, 7, 12, 8)[i], 231 + 2.7 * i, (6, 10, 7, 12, 8)[i], 1.4, CYA if i % 2 else GRN, sw=0) for i in range(5))
        keys = ''.join(rect(x0 + 5 + 7.2 * i, 247.6 + 3.8 * j, 5.6, 2.8, '#8C999F' if i < 3 and j > 1 else '#6B7A84', '#1E272E', .3, rx=.6) for j in range(4) for i in range(9))
        o.append(rect(x0, 227.4, 74, 36.6, SUB, N, 1, rx=2.4) + rect(x0 + 9, 229.4, 56, 16, SCREEN, sw=0, rx=1) + rows + ''.join(rect(x0 + q, 231 + 2.7 * i, 3.4, 1.7, '#8C999F', sw=0, rx=.4) for q in (3, 67.6) for i in range(5)) + keys)
    for x0 in (412, 548):
        o.append(rect(x0, 268, 40, 32, SUB, N, 1, rx=2.4) + rect(x0 + 3, 270, 34, 6.6, SCREEN, sw=0, rx=1) + ''.join(rect(x0 + 5.4 + 3.6 * i + (3 if i > 3 else 0), 271.6, 2.4, 3.4, '#F2A33E', sw=0) for i in range(8))
                 + ''.join(btn(x0 + 4 + 8.4 * i, 278.6, 6, 3.4, GRN if i == 0 else None) for i in range(4)) + knob(x0 + 31, 290.4, 5) + ''.join(circ(x0 + 7 + 6.4 * i, 286.4 + 7 * j, 2.2, '#C9D3DA', N, .5) for i in range(3) for j in range(2)))
    # trim wheels and thrust levers
    for x in (458, 532):
        o.append(rect(x, 267, 10, 35, '#1A2228', N, 1, rx=3) + ''.join(rect(x + 1, 269 + 8 * i, 8, 4, '#DDE3E6', sw=0) for i in range(4)))
    o.append(rect(472, 267, 56, 35, '#46545E', N, 1.1, rx=5) + rect(484, 270, 5, 29, '#0F1519', sw=0, rx=2) + rect(511, 270, 5, 29, '#0F1519', sw=0, rx=2))
    for x in (486.5, 513.5):
        o.append(line(f'M{x} 288 L{x} 276', '#B9C3C8', 4) + rect(x - 10, 268, 20, 11, '#DDE3E6', N, 1, rx=5) + rect(x - 4, 263.6, 8, 5, '#C0473A', N, .7, rx=1.6))
    # speed brake, engine switches, flap lever, the back of the pedestal
    for x, h in ((408, 'sb'), (560, 'fl')):
        o.append(rect(x, 303.6, 32, 34, SUB, N, 1, rx=2.4) + rect(x + 13, 306.6, 4.4, 28, '#0A0F13', sw=0, rx=2) + ''.join(line(f'M{x + 20.6} {y} L{x + 26} {y}', LIGHT, .9) for y in (309, 315, 321, 327, 333)))
        o.append(line(f'M{x + 15.2} 319 L{x + 15.2} 313', '#C9D3DA', 3) + (rect(x + 5, 307.6, 20.4, 7, LIGHT, N, .9, rx=3) if h == 'sb' else rect(x + 4, 307, 22.4, 8, LIGHT, N, .9, rx=1.6)))
    o.append(rect(444, 303.6, 112, 19, SUB, N, 1, rx=2.4))
    for x in (468, 532):
        o.append(rect(x - 9, 306.4, 18, 14, '#141B20', sw=0, rx=2) + rect(x - 5, 307, 10, 2, AMB, sw=0) + line(f'M{x} 318 L{x} 312.6', '#C9D3DA', 3) + rect(x - 4, 310, 8, 4.4, LIGHT, N, .8, rx=2))
    o.append(circ(500, 313, 6.6, '#8E9CA5', N, .9) + line('M500 313 L500 307.6', SUB, 1.4))
    o.append(rect(444, 325, 54, 13, SUB, N, 1, rx=2.4) + knob(456, 331.6, 4) + rect(470, 328, 20, 7, '#C0473A', N, .7, rx=2) + rect(502, 325, 54, 13, SUB, N, 1, rx=2.4) + rect(506, 327.6, 22, 7.6, SCREEN, sw=0, rx=1) + ''.join(rect(508.6 + 4.6 * i, 329, 3, 4.8, GRN, sw=0) for i in range(4)) + ''.join(btn(531 + 7 * i, 329.6, 5.4, 3.6) for i in range(3)))
    # labels
    o.append(f'<text x="986" y="332" text-anchor="end" fill="{N}" {FONT} font-weight="600" font-size="11">dashed: hidden from view</text>')
    o.append('<g transform="translate(-2 292) scale(.8)">' + badge('FLIGHT DECK', 'from behind, looking forward', 'rear') + '</g>')
    o.append('</svg>')
    return ''.join(o)


def flip_back(o):
    """The right-hand screens read the same way round as the left-hand ones."""
    return f'<g transform="translate(60 0) scale(-1 1)">{o}</g>'


# (n, name, purpose, (x, y, w, h), balloon, leader end or None)
PARTS = [
    (1, 'Windshield', 'The two big front windows, made of layers of glass and plastic several centimetres thick. They are heated from inside, so no ice can form and the glass stays tough enough to stop a large bird at full speed.',
     (362, 26, 134, 63), (430, 58), None),
    (2, 'Side windows', 'Windows to the side and further back, for a wide view when taxiing and turning. On many airliners the window next to each pilot slides open on the ground, and in an emergency the pilots can climb out through it on a rope.',
     (150, 26, 232, 80), (300, 62), None),
    (3, 'Windshield wipers', 'Like a car\'s, but stronger, to sweep heavy rain off the windshield at take-off and landing speed. They are only used low down: above the clouds there is no rain to wipe.',
     (500, 48, 82, 42), (560, 60), (530, 73)),
    (4, 'Overhead panel', 'The panel above the pilots\' heads, full of switches for the aircraft\'s systems: fuel pumps, electrics, hydraulics, air conditioning, pressurisation, anti-ice and lights. The switches are laid out like a map of each system, and when all is well no warning light is on.',
     (372, 0, 256, 28), (420, 13), None),
    (5, 'Standby compass', 'A small magnetic compass on the centre window post, like a hiker\'s compass. It needs no power at all, so it still shows the heading if every screen goes dark.',
     (487, 28, 26, 26), (500, 44), None),
    (6, 'Glareshield', 'The brow above the instrument panel. It shades the screens from the sun, so they stay easy to read, and it carries the autopilot controls and the warning lights, right in front of the pilots\' eyes.',
     (214, 86, 572, 33), (290, 108), None),
    (7, 'Autopilot control panel', 'The panel in the middle of the glareshield where the pilots set what the autopilot should do: the speed, heading, altitude and rate of climb. Turn a knob here, and the aircraft smoothly follows the new value.',
     (426, 96, 148, 22), (500, 107), None),
    (8, 'EFIS control panels', 'One panel in front of each pilot to set up their own screens: the range of the map, what it shows, such as weather, airports or other traffic, and the air pressure for the altimeter.',
     (362, 97, 56, 21), (390, 107), None),
    (9, 'Primary flight display', 'The most important screen, right in front of each pilot. In the middle is the artificial horizon, which shows how the aircraft is pitched and banked; around it are the speed, altitude, heading and rate of climb or descent. It replaced half a dozen round dials.',
     (282, 123, 57, 57), (310, 151), None),
    (10, 'Navigation display', 'The moving map next to each primary flight display. It shows the planned route in magenta, the waypoints, the weather radar picture and other aircraft nearby, all seen from above, with the aircraft at the bottom.',
     (341, 123, 57, 57), (369, 151), None),
    (11, 'Engine and warning display', 'The upper screen in the middle, shared by both pilots. It shows how hard each engine is working, its temperatures and the fuel, and lists any warnings and cautions, in red and amber, with the steps to deal with them.',
     (473, 119, 54, 53), (500, 145), None),
    (12, 'Standby instrument', 'A small screen with its own battery that shows the attitude, speed and altitude. If the main screens fail, the pilots can still fly the aircraft safely with it.',
     (414, 125, 42, 40), (435, 144), None),
    (13, 'Landing gear lever', 'The lever that raises and lowers the landing gear. Its handle is shaped like a little wheel, so the pilots know it by touch alone. Three green lights next to it show that every leg is down and locked.',
     (542, 121, 42, 64), (563, 172), None),
    (14, 'Sidesticks', 'A small stick at each pilot\'s side, on the left for the captain and on the right for the first officer. Pull back to raise the nose, push to lower it, tilt it to roll. It sends electrical signals to the flight computers. Other airliners have a control yoke, a kind of wheel on a column, in front of each pilot instead.',
     (192, 213, 62, 76), (223, 242), None),
    (15, 'Rudder pedals', 'Two pedals at each pilot\'s feet, hidden here behind the seats. They move the rudder, and on the ground they also steer the nose wheels a little. Pressing the top of a pedal works the brakes on that side.',
     (312, 276, 58, 34), (341, 293), None),
    (16, 'Centre pedestal', 'The console between the pilots, within reach of both. It holds the engine and flight controls they share, the keypads of the flight computer and the radios.',
     (398, 223, 204, 117), (620, 270), (591, 270)),
    (17, 'Thrust levers', 'One lever for each engine. Forward for more thrust, back for idle; pulled back further after landing, or with small extra levers, they open the thrust reversers. With the autothrottle on, some airliners move them by themselves; in others they stay in a notch while the computers set the thrust.',
     (472, 262, 56, 41), (500, 285), None),
    (18, 'Speed brake lever', 'Raises the spoilers on top of the wings, to slow down or to come down faster. Armed before landing, it raises them by itself as soon as the wheels touch the runway, so the wings stop lifting and the brakes can grip.',
     (407, 303, 34, 36), (384, 322), (412, 322)),
    (19, 'Flap lever', 'Sets the flaps and slats, one step at a time, for take-off and landing. The lever moves in a gate with notches, so each setting has its own place and none can be skipped by mistake.',
     (559, 303, 34, 36), (618, 322), (588, 322)),
    (20, 'Flight management keypads', 'Two keypads with small screens, one for each pilot, to set up the flight management system: the route, the weights and the speeds for take-off. With that, the aircraft can find its own way across the world.',
     (420, 227, 160, 38), (458, 240), None),
    (21, 'Radio panels', 'Panels to tune the radios and to choose which ones each pilot hears. The pilots talk to air traffic control on one frequency and keep the next one ready on standby. The transponder, which tells the radar who the aircraft is, sits further back.',
     (411, 267, 42, 34), (432, 284), None),
    (22, 'Nosewheel tiller', 'A small handwheel on the side console next to each pilot. While taxiing it turns the nose wheels much further than the pedals can, so the aircraft can turn tightly on the ground.',
     (150, 215, 48, 30), (174, 236), None),
    (23, 'Electronic flight bag', 'A tablet on an arm by the side window instead of a heavy bag of paper: airport maps, charts, manuals and the sums for take-off and landing.',
     (70, 132, 72, 60), (106, 164), None),
    (24, 'Pilot seats', 'The captain sits on the left, the first officer on the right. The seats slide and rise electrically until each pilot\'s eyes are at the same fixed point, from which they see both the instruments and the runway.',
     (262, 214, 158, 126), (341, 326), None),
    (25, 'System display', 'The lower screen in the middle. It draws one aircraft system at a time as a simple diagram, such as the hydraulics, the fuel, the electrics or the doors. If something fails, the right page comes up by itself.',
     (475, 173, 50, 50), (500, 198), None),
    (26, 'Engine master switches', 'One switch for each engine, behind the thrust levers. They turn the fuel on to start an engine and cut it off to stop it. The pilot has to lift the switch before it moves, so nobody stops an engine by accident.',
     (444, 303, 112, 20), (532, 313), None),
    (27, 'Folding tables', 'With a sidestick there is no column in the way, so each pilot can pull out a small table from under the screens, for papers, a checklist or lunch.',
     (283, 193, 116, 24), (380, 205), None),
    (28, 'Oxygen mask box', 'A mask each pilot can put on with one hand in a few seconds. If the cabin loses its pressure, or there is smoke, the pilots put on their masks first, so they can bring the aircraft down safely.',
     (56, 237, 91, 56), (80, 270), None),
    (29, 'Fire panel', 'One guarded switch for each engine, and one for the small engine in the tail. Pressing it shuts off the fuel, air and hydraulics to that engine and readies the fire extinguishers.',
     (460, 10, 80, 15), (525, 18), None),
    (30, 'Pitch trim wheels', 'Two wheels beside the thrust levers that set the angle of the tailplane, so the aircraft holds its attitude without a constant push or pull. They normally turn by themselves, and the pilots can turn them by hand if the electric trim fails.',
     (456, 266, 14, 37), (463, 285), None),
]

TERMS = [
    ('glass-cockpit', 'Systems', 'Glass cockpit', 'A flight deck where screens show the flight instruments instead of rows of round dials. The screens can show only what matters at each moment.', [KEY, 'side', 9], ['glass cockpit']),
    ('autopilot', 'Systems', 'Autopilot', 'A system that flies the aircraft by itself, holding or changing the heading, altitude and speed the pilots set. The pilots watch it and can take over at any moment.', [KEY, 'side', 7], ['autopilot']),
    ('fms', 'Systems', 'Flight management system', 'The flight computer that holds the route and the aircraft\'s performance. It works out the best speeds and heights and steers the autopilot along the route.', [KEY, 'side', 20], ['flight management system', 'FMS']),
]


def entry():
    spots = [[n, 3, x, y, w, h, p, list(b)] + ([list(to)] if to else []) for n, name, p, (x, y, w, h), b, to in PARTS]
    spots.sort(key=lambda z: -z[4] * z[5])
    facts = [['Crew', 'two pilots'], ['Main screens', 'six'], ['Flight controls', 'sidesticks (others have yokes)'],
             ['Seats', 'two, plus one or two for observers'], ['Examples', 'Airbus A320, Airbus A330']]
    js = lambda v: json.dumps(v, ensure_ascii=False)
    return (f"{{ id: '{KEY}', group: 'struct', label: {js('Flight deck')}, title: {js('Flight deck: the cockpit of an airliner')}, kicker: {js('Aircraft structure')},\n"
            f"  intro: {js('The flight deck of a modern airliner, seen from behind the pilots’ seats, looking forward. Almost everything the two pilots need is within reach without getting up: the screens in front, the systems overhead, and the engine controls and the flight computer between them.')},\n"
            f"  facts: {js(facts)},\n"
            f"  list: {js([x[1] for x in PARTS])},\n"
            "  spots: [\n" + ',\n'.join('  ' + js(z) for z in spots) + '] },')


if __name__ == '__main__':
    bad = check(PARTS, TERMS, KEY)
    install(KEY, svg(), entry(), TERMS, WORDS)
    print(f'{KEY} written: {len(PARTS)} parts, {len(TERMS)} glossary terms' + (f'; {bad} problems' if bad else ''))
