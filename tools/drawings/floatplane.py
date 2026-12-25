"""Floatplane, a bush plane on floats (SHIPS entry 'floatplane', group 'light'): side, top, front and rear views,
its parts, and the glossary terms it adds.

    python3 tools/drawings/floatplane.py

Writes the drawings, the SHIPS entry, the glossary terms and its length between markers in the design file, through
bizjet.run() and helicopter.py's installer. Helpers and colours come from narrowbody.py; the top-view wing, the
propeller and the texts of the parts it shares with the trainer come from trainer.py.

A generic high-wing utility aircraft on two floats, drawn for this site: no markings, not traced from any drawing.
Side view: nose to the right, about 80 units to the metre. Top view: its own scale. Front and rear views: about 60
units to the metre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrowbody as nb  # noqa: E402
import trainer as tr  # noqa: E402
import bizjet as bj  # noqa: E402
from narrowbody import (f, path, poly, rect, circ, text, light, badge, sides,  # noqa: E402
                        N, INK, GREY, LG, DARK, SKIN, SKIN2, WING, SURF, SURF2, FIN, FIN2,
                        RED, GREEN, WHITE, DASH)

KEY = 'floatplane'
SVG = bj.SVG
Y = tr.Y
WATER = '#5E8FB0'
FLOAT = '#E3E1D8'
STRIPE = tr.STRIPE


def water(y):
    return (f'<rect class="sk-bg" x="0" y="{y}" width="1000" height="{340 - y}" fill="{WATER}"></rect>'
            f'<path class="sk-bg" d="M0 {y + 14} Q125 {y + 10} 250 {y + 14} T500 {y + 14} T750 {y + 14} T1000 {y + 14}" stroke="#86ADC6" stroke-width="2" fill="none"></path>')


# ====================================================================== side view
FUS = ('M170 150 L200 146 C360 132 480 118 560 112 L600 100 L760 100 C780 110 800 124 812 136 L880 140 '
       'C904 144 914 158 914 170 C912 188 900 204 880 208 L800 214 C740 222 660 226 600 226 C470 216 300 184 172 166 Z')
FLT = ('M862 258 C856 250 836 248 810 248 L310 250 C286 251 268 255 262 260 L300 278 L560 290 L560 298 L790 298 '
       'C830 296 858 280 862 258 Z')


def side():
    k = KEY
    o = [SVG.format(c=''), nb.sky(k, 300), water(296),
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop>'
         f'<stop offset="1" stop-color="{SKIN2}"></stop></linearGradient><clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # fin and rudder, the rudder cable down to the water rudder
    o += [poly([(300, 160), (220, 50), (184, 50), (172, 166)], FIN, N, 1.4),
          poly([(206, 50), (184, 50), (172, 166), (196, 164)], FIN2, N, 1),
          path('M190 160 L268 262', 'none', GREY, 1, ' stroke-dasharray="3 3"')]
    # fuselage: windscreen, side windows, pilot door, cargo door, painted stripe
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          f'<path d="M160 176 C300 200 520 222 920 186" stroke="{STRIPE}" stroke-width="6" fill="none"></path>',
          poly([(762, 104), (806, 140), (776, 144), (748, 114)], INK, N, 1),
          rect(708, 114, 44, 40, INK, N, 1, 3), rect(660, 114, 40, 40, INK, N, 1, 3), rect(584, 118, 56, 36, INK, N, 1, 3),
          rect(530, 124, 36, 30, INK, N, 1, 3),
          path('M704 108 L760 108 L760 214 L704 214 Z', 'none', N, 1.3), path('M576 112 L650 112 L650 222 L576 222 Z', 'none', N, 1.3),
          path('M812 136 L812 210', 'none', GREY, 1.2), '</g>']
    # inside, dashed: engine
    o += [rect(826, 146, 70, 48, 'none', GREY, 1.2, 6, ' ' + DASH), ''.join(circ(844 + i * 17, 170, 7, 'none', GREY, 1, ' ' + DASH) for i in range(3))]
    # horizontal stabiliser and elevator, edge-on
    o += [poly([(310, 168), (190, 160), (166, 162), (196, 176)], WING, N, 1.1), poly([(190, 160), (166, 162), (176, 170), (198, 170)], SURF, N, .8)]
    # float struts and spreader bars, then the float with its step, compartments, pump-out cups, cleats and water rudder
    o += [path('M700 220 L704 250 M480 222 L474 250 M700 220 L480 250', 'none', GREY, 4), path('M700 220 L704 250 M480 222 L474 250 M700 220 L480 250', 'none', N, .7),
          path(FLT, FLOAT, N, 1.4), path('M300 264 L860 264', 'none', '#C9C6BA', 1),
          ''.join(path(f'M{x} 252 L{x} {f(min(296, 278 + (x - 300) * 0.04) if x < 560 else 296)}', 'none', GREY, 1, ' ' + DASH) for x in (360, 440, 520, 620, 700, 780)),
          ''.join(circ(x, 250, 2.2, DARK, 'none', 0) for x in (400, 480, 570, 660, 740)),
          circ(474, 252, 4, LG, N, .8), circ(704, 252, 4, LG, N, .8),
          rect(818, 243, 10, 5, DARK, N, .6, 1.5), rect(318, 245, 10, 5, DARK, N, .6, 1.5),
          poly([(262, 262), (258, 286), (268, 286), (272, 266)], DARK, N, .8)]
    # the high wing end-on with the strut; cowling front, exhaust, spinner and the big propeller
    o += [poly([(646, 222), (654, 222), (692, 104), (684, 104)], WING, N, 1.1),
          path('M560 100 C590 88 650 82 700 82 C726 82 736 90 734 96 C732 104 700 106 670 106 C620 108 590 106 560 102 Z', WING, N, 1.3),
          path('M564 101 L600 102', 'none', SURF, 3), light(726, 92, GREEN, 2.6),
          f'<ellipse cx="910" cy="170" rx="6" ry="34" fill="#E2E6E3" stroke="{N}" stroke-width="1"></ellipse>',
          path('M846 208 L852 220 L860 220 L856 207 Z', GREY, N, .9),
          f'<ellipse cx="922" cy="170" rx="7" ry="102" fill="#8E9CA5" fill-opacity=".22"></ellipse>',
          f'<g class="sk-prop" style="transform-origin: 922px 170px"><ellipse cx="922" cy="118" rx="4" ry="50" fill="{DARK}"></ellipse>'
          f'<ellipse cx="922" cy="222" rx="4" ry="50" fill="{DARK}"></ellipse></g>',
          path('M914 154 C930 158 942 166 946 170 C942 174 930 182 914 186 Z', '#E2E6E3', N, 1.1)]
    o += [light(196, 50, RED, 3), light(172, 166, WHITE, 2.4),
          poly([(500, 120), (508, 102), (513, 102), (508, 120)], GREY, N, .8),
          text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view
def top():
    o = [SVG.format(c=' class="sk-turn"'),
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{WATER}"></rect>',
         '<path class="sk-bg" d="M0 80 Q250 70 500 80 T1000 80 M0 260 Q250 250 500 260 T1000 260" stroke="#86ADC6" stroke-width="3" fill="none"></path>']
    sh = poly(tr.wing_pts(), '#000', 'none', 0) + ''.join(poly(tr.stab_pts(s), '#000', 'none', 0) for s in (-1, 1)) + path(tr.TOPFUS, '#000', 'none', 0)
    o.append(f'<g class="sk-bg" transform="translate(12 14)" opacity=".13">{sh}</g>')
    # floats with their water rudders, the spreader bars between them (under the fuselage, dashed)
    for s in (-1, 1):
        c = Y(27, s)
        o += [path(f'M470 {f(c - 6)} L640 {f(c - 8)} Q656 {f(c - 6)} 660 {f(c)} Q656 {f(c + 6)} 640 {f(c + 8)} L470 {f(c + 6)} Z', FLOAT, N, 1.2),
              path(f'M556 {f(c - 7)} L556 {f(c + 7)}', 'none', GREY, 1), rect(463, c - 2, 8, 4, DARK, N, .6, 1),
              circ(636, c - 4, 1.8, DARK, 'none', 0), circ(596, c, 1.8, DARK, 'none', 0)]
    o.append(path('M500 149 L500 191 M610 149 L610 191', 'none', GREY, 2, ' ' + DASH))
    for s in (-1, 1):
        o += [poly(tr.stab_pts(s), WING, N, 1.2), poly([(408, Y(3, s)), (408, Y(45, s)), (400, Y(46, s)), (400, Y(3, s))], SURF, N, .9)]
    o += [path(tr.TOPFUS, SKIN, N, 1.5), path('M600 157 L612 158 C618 160 621 165 622 170 C621 175 618 180 612 182 L600 183 Z', '#E9ECEA', GREY, .9),
          poly([(440, 170), (404, 168), (398, 170), (404, 172)], FIN, N, 1),
          path('M562 158 L578 157 L582 170 L578 183 L562 182 Z', INK, N, .8)]
    o.append(poly(tr.wing_pts(), WING, N, 1.4))
    for s in (-1, 1):
        o += [poly(tr.strip(16, 78, tr.TE, 0, 9, s, 2), SURF, N, .8), poly(tr.strip(84, 142, tr.TE, 0, 7, s, 3), SURF2, N, .8)]
    o.append(poly([(556, Y(18, 1)), (556, Y(62, 1)), (532, Y(62, 1)), (532, Y(18, 1))], tr.CREAM, GREY, 1.2, f' fill-opacity=".25" {DASH}'))
    o += [path('M622 165 Q630 170 622 175 Z', '#E2E6E3', N, .9),
          '<ellipse cx="627" cy="170" rx="2.5" ry="30" fill="#8E9CA5" fill-opacity=".35"></ellipse>',
          path('M627 141 L627 199', 'none', DARK, 2.6, ' stroke-linecap="round"'),
          light(424, 170, RED, 2.6), light(tr.LE(148) - 1, Y(148, -1) + 1, RED), light(tr.LE(148) - 1, Y(148, 1) - 1, GREEN), light(398, 170, WHITE, 2.4),
          f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="#F3F0E8">{circ(796, 26, 4, RED, "none", 0)}<text x="806" y="30">LEFT</text>'
          f'{circ(796, 316, 4, GREEN, "none", 0)}<text x="806" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11, fill='#F3F0E8'), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views
def wing_y(x):
    dx = abs(x - 500)
    return 104 - dx / 440 * 8, 116 - dx / 440 * 9


def prop(cx, cy):
    import math
    blades = ''.join(path(f'M{f(cx + 8 * math.cos(a - .14))} {f(cy + 8 * math.sin(a - .14))} L{f(cx + 76 * math.cos(a - .05))} {f(cy + 76 * math.sin(a - .05))} '
                          f'L{f(cx + 78 * math.cos(a + .02))} {f(cy + 78 * math.sin(a + .02))} L{f(cx + 8 * math.cos(a + .14))} {f(cy + 8 * math.sin(a + .14))}',
                          DARK, 'none', 0) for a in (i * 2 * math.pi / 3 + .4 for i in range(3)))
    return (f'<circle cx="{cx}" cy="{cy}" r="80" fill="#8E9CA5" fill-opacity=".18"></circle>'
            f'<g class="sk-prop" style="transform-origin: {cx}px {cy}px">{blades}</g>')


def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = [SVG.format(c=' class="sk-turn"'), nb.sky(k, 300), water(296)]
    if rear:
        o.append(prop(500, 170))
    # fin and stabiliser
    o += [poly([(496, 140), (498.5, 60), (501.5, 60), (504, 140)], FIN2 if rear else FIN, N, 1.1),
          rect(380, 136, 240, 7, WING, N, 1)]
    if rear:
        o.append(rect(386, 140, 228, 3, SURF, N, .6))
    # wing struts, float struts, spreader bars, floats with water rudders
    for s in (-1, 1):
        o += [poly([(500 + s * 30, 222), (500 + s * 240, wing_y(500 + s * 240)[1] - 1), (500 + s * 240, wing_y(500 + s * 240)[1] + 5), (500 + s * 30, 228)], WING, N, 1.1),
              path(f'M{500 + s * 28} 222 L{500 + s * 78} 256', 'none', GREY, 4)]
    o.append(rect(441, 258, 118, 6, LG, N, .8, 2))
    for cx in (419, 581):
        o += [path(f'M{cx - 22} 260 Q{cx - 22} 254 {cx - 16} 254 L{cx + 16} 254 Q{cx + 22} 254 {cx + 22} 260 L{cx + 22} 284 L{cx} 302 L{cx - 22} 284 Z', FLOAT, N, 1.3),
              circ(cx - 12, 254, 2, DARK, 'none', 0)]
        if rear:
            o.append(rect(cx - 2, 296, 4, 14, DARK, N, .6))
    # fuselage end-on
    o.append(path('M461 140 C461 126 476 120 500 120 C524 120 539 126 539 140 L541 210 C541 224 524 230 500 230 C476 230 459 224 459 210 Z',
                  '#EEF0EE' if rear else SKIN, N, 1.6))
    o.append(f'<path d="M460 196 C474 202 526 202 540 196" stroke="{STRIPE}" stroke-width="6" fill="none"></path>')
    if rear:
        o.append(light(500, 150, WHITE, 2.4))
    else:
        o += [poly([(466, 106), (534, 106), (534, 128), (466, 128)], INK, N, 1),
              circ(500, 170, 40, '#E9ECEA', N, 1.3), circ(500, 170, 28, DARK, N, 1),
              ''.join(circ(500 + 20 * __import__('math').cos(i * .698), 170 + 20 * __import__('math').sin(i * .698), 4, GREY, N, .6) for i in range(9))]
    # the wing on the roof; flaps and ailerons from behind
    o.append(f'<ellipse cx="500" cy="118" rx="40" ry="8" fill="#E2E6E3" stroke="{N}" stroke-width="1.1"></ellipse>')
    for s in (-1, 1):
        tip = 500 + s * 438
        o.append(poly([(500, 104), (tip, wing_y(tip)[0]), (tip, wing_y(tip)[1]), (500, 116)], WING, N, 1.3))
        if rear:
            for xa, xb, c in ((40, 220, SURF), (240, 430, SURF2)):
                a, b = 500 + s * xa, 500 + s * xb
                o.append(poly([(a, wing_y(a)[1] - 4), (b, wing_y(b)[1] - 3.5), (b, wing_y(b)[1]), (a, wing_y(a)[1])], c, N, .8))
    if not rear:
        o += [prop(500, 170), circ(500, 170, 12, '#E2E6E3', N, 1.1)]
    o += [light(500, 60, RED, 2.8), light(62, wing_y(62)[0] + 6, RED if rear else GREEN), light(938, wing_y(938)[0] + 6, GREEN if rear else RED),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
TRT = {n: p for n, _, p, _ in tr.PARTS}
NBT = {n: p for n, _, p, _ in nb.PARTS}
PARTS = [
    (1, 'Floats', 'Two long, hollow, boat-shaped floats instead of wheels, each longer than the fuselage. Together they hold up the aircraft, its load and its fuel with plenty to spare, so it rides high on the water.',
     (262, 248, 600, 50, (420, 266), None)),
    (2, 'Float step', 'A notch across the bottom of each float, near the middle. Speeding up, the plane rises onto the front part of the floats, "on the step"; behind the step the water breaks away, so there is far less drag and it can reach take-off speed.',
     (552, 284, 16, 16, (560, 322), (560, 294))),
    (3, 'Float compartments and pump-out cups', 'Each float is split inside into several watertight rooms, so one leak cannot sink it. A small cup on top of each room is opened before every flight to pump out any water that has seeped in.',
     (600, 250, 200, 44, (650, 272), None)),
    (4, 'Spreader bars', 'Bars across between the two floats that keep them apart and parallel, so the whole frame is stiff when the floats hit waves.',
     (466, 244, 16, 16, (430, 230), (474, 252))),
    (5, 'Float struts', 'A frame of steel tubes joining the floats to the fuselage. It carries the whole weight of the aircraft on the water and the blows of a landing on rough water.',
     (474, 220, 232, 32, (590, 236), None)),
    (6, 'Water rudders and their cable', 'A small blade at the back of each float, linked by cables to the rudder pedals. The pilot lowers them to steer on the water at low speed and raises them for take-off and landing.',
     (256, 256, 20, 32, (230, 300), (266, 272))),
    (7, 'Cleats', 'Small fittings on top of the floats for the ropes that tie the plane to a dock or a buoy, the same as on a boat.',
     (816, 241, 14, 10, (880, 236), (824, 246))),
    (8, 'Wing', 'A straight, high wing on top of the fuselage, with a big area for its size. It lifts a heavy load at low speed, so the plane can take off from a short lake, and keeps it clear of waves and docks.',
     (560, 80, 176, 28, (600, 58), (620, 92))),
    (9, 'Wing struts', TRT[13], (646, 104, 48, 118, (672, 170), None)),
    (10, 'Flaps', NBT[23], None),
    (11, 'Ailerons', NBT[24], None),
    (12, 'Engine', 'A powerful piston engine, often a radial with its cylinders in a ring, or a turboprop on newer aircraft. It needs a lot of power to pull the heavy floats out of the water.',
     (826, 146, 70, 48, (860, 170), None)),
    (13, 'Propeller', 'A large propeller, about 2.6 m across, turning slowly to give a strong pull at low speed. On the water the pilot keeps its tips out of the spray, which would wear them down.',
     (914, 66, 16, 208, (950, 110), (922, 110))),
    (14, 'Engine cowling', TRT[3], (812, 136, 104, 76, (840, 200), None)),
    (15, 'Cabin', 'Room for the pilot and five to nine passengers, or for cargo instead: the seats fold or come out. It carries people, mail, food and tools to lakes and coasts with no road.',
     (520, 110, 280, 110, (540, 180), None)),
    (16, 'Cabin doors', 'Doors on both sides at the front, for the pilot and a passenger. Pilots step out onto the floats to dock, so there is a step and a handle.',
     (704, 108, 56, 106, (732, 190), None)),
    (17, 'Cargo door', 'A wide door at the back of the cabin, large enough for a canoe, barrels of fuel or a stretcher, loaded from the float or the dock.',
     (576, 112, 74, 110, (612, 190), None)),
    (18, 'Fuel tanks', TRT[14], None),
    (19, 'Vertical stabiliser (fin)', TRT[24], (172, 50, 128, 116, (240, 120), None)),
    (20, 'Rudder', TRT[25], (166, 50, 40, 118, (190, 90), None)),
    (21, 'Horizontal stabiliser', TRT[21], (164, 158, 148, 20, (330, 200), (280, 170))),
    (22, 'Elevators', NBT[28], (164, 158, 34, 16, (120, 190), (176, 166))),
    (23, 'Navigation lights', NBT[35], (718, 84, 16, 16, (760, 60), (726, 92))),
    (24, 'Anti-collision beacon', TRT[26], (188, 42, 16, 16, (240, 30), (196, 50))),
    (25, 'Windscreen', TRT[8], (748, 102, 60, 44, (776, 124), None)),
]
DESC = {n: p for n, _, p, _ in PARTS}

TOP = [
    (8, 522, 250, 36, 60, (546, 290), None, None),
    (1, 470, 189, 190, 16, (700, 230), (640, 198), 'From above you see both floats side by side under the fuselage, longer than the fuselage itself and reaching ahead of the propeller.'),
    (6, 460, 139, 14, 10, (430, 110), (467, 143), None),
    (10, 520, 96, 12, 56, (480, 110), (526, 120), None),
    (11, 520, 32, 14, 52, (480, 70), (526, 60), None),
    (18, 532, 206, 24, 44, (600, 270), (544, 226), None),
    (13, 622, 140, 10, 60, (660, 186), (627, 182), None),
    (14, 600, 157, 22, 26, (640, 136), (608, 164), None),
    (25, 560, 156, 24, 28, (572, 170), None, None),
    (21, 400, 214, 26, 34, (380, 260), (412, 236), None),
    (22, 400, 128, 8, 38, (360, 128), (404, 144), None),
    (24, 416, 164, 16, 12, (460, 210), (424, 172), None),
    (23, 552, 18, 12, 12, (600, 28), (558, 24), None),
]
FRONT = [
    (1, 397, 254, 44, 50, (419, 278), None, 'From ahead the floats are narrow and pointed underneath, like the hull of a boat, so they cut through the water.'),
    (4, 441, 256, 118, 10, (500, 316), (500, 262), None),
    (5, 440, 222, 30, 34, (370, 240), (455, 240), None),
    (8, 62, 96, 380, 22, (200, 109), None, None),
    (9, 260, 108, 210, 120, (300, 180), (370, 172), None),
    (13, 422, 92, 156, 156, (640, 220), (560, 200), None),
    (14, 460, 130, 80, 80, (540, 140), None, 'Seen from ahead, the round cowling shows the engine\'s cylinders set in a ring, a radial engine, cooled by the air flowing past them.'),
    (25, 466, 104, 68, 24, (430, 80), (480, 116), None),
    (23, 52, 100, 20, 20, (60, 70), (62, 110), None),
    (24, 492, 52, 16, 16, (540, 40), (500, 60), None),
    (19, 494, 60, 12, 60, (580, 80), (503, 90), None),
]
REAR = [
    (10, 530, 108, 190, 12, (620, 150), (620, 116), None),
    (11, 740, 100, 190, 14, (840, 150), (840, 110), None),
    (20, 494, 60, 12, 80, (560, 80), (503, 90), None),
    (22, 380, 136, 240, 8, (380, 100), (400, 141), None),
    (6, 410, 294, 18, 18, (370, 316), (419, 304), 'From behind you see the water rudders under the back of the floats, lowered for steering on the water.'),
    (1, 559, 254, 44, 50, (581, 278), None, None),
    (24, 492, 52, 16, 16, (450, 40), (500, 60), None),
    (23, 928, 100, 20, 20, (940, 70), (938, 110), None),
    (4, 441, 256, 118, 10, (500, 316), (500, 262), None),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('float', 'Airframe', 'Float', 'A long, hollow, boat-shaped pontoon that an aircraft rests on instead of wheels, so it can take off and land on water. Most floatplanes have two.', [KEY, 'side', 1], ['float', 'floats', 'floatplane']),
    ('water-rudder', 'Wings and controls', 'Water rudder', 'A small rudder at the back of a float, worked by the rudder pedals, for steering on the water at low speed. It is raised for take-off and landing.', [KEY, 'side', 6], ['water rudder', 'water rudders']),
    ('step-taxiing', 'Airport and safety', 'Step taxiing', 'Moving fast across the water with the aircraft riding on the front part of its floats, ahead of the step, like a speedboat. It is how a floatplane speeds up for take-off, and a quick way to cross a lake.', [KEY, 'side', 2], ['step taxiing', 'step taxi']),
]


def entry():
    return bj.hc_entry(KEY, 'light', 'Floatplane', 'Floatplane (bush plane on floats)', 'Light aircraft and gliders',
                       'A sturdy high-wing aircraft standing on two floats instead of wheels, so it takes off and lands on lakes, rivers and calm sea. It carries people and supplies to places with no road and no runway, from the lakes of Canada to the islands of the Maldives.',
                       [['Length', 'about 9 to 11 m'], ['Wingspan', 'about 14 to 16 m'], ['Seats', '6 to 10, with the pilot'],
                        ['Engine', 'one piston or turboprop engine, about 330 to 500 kW'], ['Take-off run', 'about 300 to 500 m on water'],
                        ['Cruise speed', 'about 200 km/h'], ['Range', 'about 700 to 1,200 km'],
                        ['Examples', 'de Havilland Canada Beaver and Otter, Cessna Caravan on floats']],
                       PARTS, VIEWS, DESC)


if __name__ == '__main__':
    bj.run(KEY, side, end, top, entry, PARTS, VIEWS, TERMS, 9)
