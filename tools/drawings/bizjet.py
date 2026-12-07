"""Business jet (SHIPS entry 'bizjet', group 'regional'): side, top, front and rear views, its parts, and the
glossary terms it adds.

    python3 tools/drawings/bizjet.py

Writes the four drawings, the SHIPS entry, its glossary terms and its length between markers in the design file, as
the other aircraft generators do (the installer is helicopter.py's). Helpers and colours come from narrowbody.py;
the engine, pylon and T-tail texts and the fan drawing come from regionaljet.py, so they share the translation.

A generic long-range business jet with two engines on the rear fuselage and a T-tail, drawn for this site: no
livery, no logos, not traced from any drawing. Side view: nose to the right, about 26 units to the metre. Top view:
its own scale. Front and rear views: about 28 units to the metre.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrowbody as nb  # noqa: E402
import regionaljet as rj  # noqa: E402
import turboprop as tp  # noqa: E402
import helicopter as hc  # noqa: E402
from narrowbody import (f, path, poly, rect, circ, text, light, badge, sides,  # noqa: E402
                        N, INK, GREY, LG, DARK, SKIN, SKIN2, WING, SURF, SURF2, NAC, LIP, FIN, FIN2,
                        RED, GREEN, WHITE, ORANGE, CONCRETE, DASH)

KEY = 'bizjet'
SVG = hc.SVG
CREAM = '#E2B13C'


# ====================================================================== side view
FUS = ('M120 224 C150 214 200 208 260 208 L780 208 C840 208 880 220 905 240 C916 250 914 260 902 264 '
       'C880 270 850 270 820 270 L360 270 C290 268 190 244 120 234 Z')


def side():
    k = KEY
    o = [SVG.format(c=''), nb.sky(k, 316),
         '<path class="sk-bg" d="M260 330 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         '<ellipse class="sk-bg" cx="520" cy="318" rx="400" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop>'
         f'<stop offset="1" stop-color="{SKIN2}"></stop></linearGradient><clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # fin and rudder, T-tail with the satellite antenna fairing on top
    o += [poly([(290, 210), (196, 96), (158, 96), (138, 222)], FIN, N, 1.4),
          poly([(172, 96), (158, 96), (138, 220), (166, 214)], FIN2, N, 1),
          poly([(218, 96), (144, 86), (120, 88), (144, 102)], WING, N, 1.1),
          poly([(144, 86), (120, 88), (132, 96), (150, 96)], SURF, N, .8),
          f'<ellipse cx="176" cy="84" rx="24" ry="6" fill="#E2E6E3" stroke="{N}" stroke-width="1"></ellipse>']
    # fuselage, radome, flight deck windows, big oval cabin windows, airstair door, overwing exit
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          path('M898 234 Q886 252 900 268 L925 268 L925 234 Z', '#D9DEE1', GREY, .9),
          poly([(848, 218), (868, 219), (870, 228), (848, 228)], INK, N, .8), poly([(873, 220), (886, 224), (891, 232), (875, 230)], INK, N, .8),
          '<path d="M122 246 L910 246" stroke="#C9D3DA" stroke-width="1"></path>']
    for x in range(560, 780, 32):
        o.append(f'<ellipse cx="{x}" cy="232" rx="6" ry="8" fill="{INK}"></ellipse>')
    o += [rect(800, 214, 22, 48, 'none', N, 1.3, 5), path('M804 248 H818 M804 254 H818', 'none', GREY, .8),
          rect(532, 220, 14, 20, 'none', N, 1.1, 4), '</g>']
    # inside, dashed: galley, cabin with club seats and a sofa, toilet, baggage compartment, APU
    o += [rect(768, 216, 26, 46, 'none', GREY, 1.2, 3, ' ' + DASH),
          rect(470, 214, 294, 50, 'none', GREY, 1.2, 5, ' ' + DASH),
          ''.join(path(f'M{x} 262 L{x} 238 L{x + 14} 238 L{x + 14} 262', 'none', GREY, 1.2, ' ' + DASH) for x in (580, 616, 660, 696)),
          rect(484, 244, 50, 18, 'none', GREY, 1.2, 4, ' ' + DASH),
          rect(440, 218, 26, 44, 'none', GREY, 1.2, 3, ' ' + DASH),
          rect(380, 218, 56, 44, 'none', GREY, 1.2, 3, ' ' + DASH),
          rect(130, 222, 28, 8, 'none', GREY, 1.1, 2, ' ' + DASH), rect(118, 224, 6, 8, DARK, N, .8, 1.5)]
    # wing-to-body fairing, main gear, wing, winglet
    o += [path('M470 266 Q486 282 520 283 L600 283 Q626 282 640 266 Z', '#E2E6E3', N, 1.2),
          rect(557, 280, 6, 14, GREY, N, .8), circ(560, 302, 13, DARK, N, 1), circ(560, 302, 5, LG, N, .8),
          poly([(640, 268), (460, 248), (430, 246), (520, 276)], WING, N, 1.3),
          poly([(434, 247), (420, 214), (430, 213), (456, 249)], WING, N, 1.1), light(426, 216, RED, 2.4)]
    # the engine on the rear fuselage: pylon, nacelle with the thrust reverser band, inlet lip, exhaust
    o += [poly([(306, 224), (350, 224), (354, 231), (302, 231)], '#B9C3C9', N, 1),
          path('M390 192 C396 200 396 220 390 228 L290 226 C272 224 262 218 258 212 L258 206 C262 200 272 196 290 194 Z', NAC, N, 1.4),
          path('M340 193.5 L340 227', 'none', GREY, 1), path('M300 195 L300 225.5', 'none', GREY, .8),
          f'<ellipse cx="390" cy="210" rx="5" ry="18" fill="{LIP}" stroke="{N}" stroke-width="1.2"></ellipse>',
          poly([(258, 203), (242, 207), (242, 213), (258, 217)], LIP, N, 1)]
    # nose gear, beacons, antennas, pitot tubes
    o += [rect(849, 268, 6, 24, GREY, N, .8), circ(846, 304, 10, DARK, N, 1), circ(846, 304, 4, LG, N, .8),
          circ(860, 304, 10, DARK, N, 1), circ(860, 304, 4, LG, N, .8),
          light(600, 208, RED, 3), light(720, 270, RED, 2.6),
          poly([(640, 208), (646, 194), (651, 194), (648, 208)], GREY, N, .8),
          path('M876 246 L892 247', 'none', N, 1.6),
          text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view
CY = 170


def LE(d):
    return 575 - (d - 13) * 0.5


def TE(d):
    return 525 - (d - 13) * 0.22


Y = tp.Y


def strip(d0, d1, edge, off0, off1, s, steps=6):
    ds = [d0 + (d1 - d0) * i / steps for i in range(steps + 1)]
    return [(edge(d) + off0, Y(d, s)) for d in ds] + [(edge(d) + off1, Y(d, s)) for d in reversed(ds)]


def wing_pts(s):
    return [(LE(13), Y(13, s)), (LE(145), Y(145, s)), (TE(145), Y(145, s)), (TE(13), Y(13, s))]


def stab_pts(s):
    return [(374, Y(2, s)), (352, Y(48, s)), (338, Y(48, s)), (346, Y(2, s))]


TOPFUS = ('M680 170 C680 163 670 157 650 157 L420 157 C390 157 370 164 342 168 L340 170 L342 172 '
          'C370 176 390 183 420 183 L650 183 C670 183 680 177 680 170 Z')


def top():
    o = [SVG.format(c=' class="sk-turn"'),
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
         '<path class="sk-bg" d="' + ''.join(f'M{x} 0 V340 ' for x in range(50, 1000, 100)) + ''.join(f'M0 {y} H1000 ' for y in (20, 120, 220, 320))
         + '" stroke="#B3BBBE" stroke-width="1.2"></path>',
         '<path class="sk-bg" d="M0 170 H1000" stroke="#E2B13C" stroke-width="3"></path>']
    sh = ''.join(poly(wing_pts(s), '#000', 'none', 0) + poly(stab_pts(s), '#000', 'none', 0) for s in (-1, 1)) + path(TOPFUS, '#000', 'none', 0)
    o.append(f'<g class="sk-bg" transform="translate(12 14)" opacity=".13">{sh}</g>')
    for s in (-1, 1):
        o += [poly(wing_pts(s), WING, N, 1.4),
              poly(strip(15, 85, TE, 0, 8, s, 4), SURF, N, .8), poly(strip(90, 140, TE, 0, 6, s, 3), SURF2, N, .8)]
        for d0, d1 in ((30, 46), (48, 64), (66, 80)):
            o.append(poly(strip(d0, d1, TE, 9, 14, s, 2), '#B9C3C9', N, .7))
        o.append(poly([(TE(145) - 1, Y(143, s)), (LE(145) + 1, Y(143, s)), (LE(145) + 1, Y(147, s)), (TE(145) - 1, Y(147, s))], SURF2, N, .9))
    ds = [14 + i * 104 / 8 for i in range(9)]
    o.append(poly([(LE(d) - 5, Y(d, 1)) for d in ds] + [(TE(d) + 16, Y(d, 1)) for d in reversed(ds)], CREAM, GREY, 1.2, f' fill-opacity=".25" {DASH}'))
    o += [path(TOPFUS, SKIN, N, 1.5), '<path d="M420 170 H650" stroke="#E3E7E9" stroke-width="8" stroke-linecap="round"></path>']
    for s in (-1, 1):
        a, b = sorted((Y(18, s), Y(32, s)))
        o += [rect(398, min(Y(12, s), Y(19, s)), 24, 7, '#B9C3C9', N, 1),
              path(f'M384 {f(a + 3)} Q384 {f(a)} 390 {f(a)} L432 {f(a)} Q436 {f(a)} 436 {f(a + 4)} L436 {f(b - 4)} Q436 {f(b)} 432 {f(b)} '
                   f'L390 {f(b)} Q384 {f(b)} 384 {f(b - 3)} Z', NAC, N, 1.2),
              path(f'M434 {f(a + 2)} L434 {f(b - 2)}', 'none', LIP, 2)]
    o += [path('M420 170 Q390 166 342 168 L342 172 Q390 174 420 170 Z', FIN, N, 1)]
    for s in (-1, 1):
        o += [poly(stab_pts(s), WING, N, 1.2), poly([(352, Y(2, s)), (344, Y(47, s)), (338, Y(48, s)), (346, Y(2, s))], SURF, N, .9)]
    o += [f'<ellipse cx="362" cy="170" rx="16" ry="4" fill="#E2E6E3" stroke="{N}" stroke-width=".9"></ellipse>',
          path('M656 161 Q668 163 674 167 L667 168 Q663 164 655 164 Z', INK, 'none', 0), path('M656 179 Q668 177 674 173 L667 172 Q663 176 655 176 Z', INK, 'none', 0),
          light(580, 170, RED, 2.8), light(LE(145) + 1, Y(145, -1) + 1, RED), light(LE(145) + 1, Y(145, 1) - 1, GREEN), light(340, 170, WHITE, 2.4),
          f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(796, 26, 4, RED, "none", 0)}<text x="806" y="30">LEFT</text>'
          f'{circ(796, 316, 4, GREEN, "none", 0)}<text x="806" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views
def wing_y(x):
    dx = abs(x - 500) - 30
    return 266 - dx / 395 * 22, 274 - dx / 395 * 25


def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = [SVG.format(c=' class="sk-turn"'), nb.sky(k, 314),
         '<path class="sk-bg" d="M497 318 V340 M503 318 V340" stroke="#F3F0E8" stroke-width="2"></path>']
    # fin, T-tail and the satellite antenna fairing
    o += [poly([(495, 214), (498, 94), (502, 94), (505, 214)], FIN2 if rear else FIN, N, 1.1),
          poly([(380, 86), (620, 86), (620, 93), (380, 93)], WING, N, 1), circ(500, 85, 7, '#E2E6E3', N, 1)]
    if rear:
        o.append(poly([(390, 90), (610, 90), (610, 93), (390, 93)], SURF, N, .7))
    # wings with winglets; flaps and ailerons from behind
    for s in (-1, 1):
        tip = 500 + s * 425
        o += [poly([(500 + s * 30, 266), (tip, wing_y(tip)[0]), (tip, wing_y(tip)[1]), (500 + s * 30, 274)], WING, N, 1.3),
              poly([(tip - 2, wing_y(tip)[0] - 26), (tip + 2, wing_y(tip)[0] - 26), (tip + 2, wing_y(tip)[1]), (tip - 2, wing_y(tip)[1])], WING, N, 1)]
        if rear:
            for xa, xb, c in ((40, 250, SURF), (265, 400, SURF2)):
                a, b = 500 + s * xa, 500 + s * xb
                o.append(poly([(a, wing_y(a)[1] - 5), (b, wing_y(b)[1] - 4), (b, wing_y(b)[1]), (a, wing_y(a)[1])], c, N, .8))
    # landing gear, fuselage
    o += [rect(497, 284, 6, 12, GREY, N, .8), rect(490, 294, 8, 20, DARK, N, .8, 3), rect(502, 294, 8, 20, DARK, N, .8, 3)]
    for gx in (444, 556):
        t_ = wing_y(gx)[1] - 2
        o += [rect(gx - 3, t_, 6, 294 - t_, GREY, N, .8), rect(gx - 9, 290, 10, 24, DARK, N, .8, 3), rect(gx + 1, 290, 10, 24, DARK, N, .8, 3)]
    o += [f'<ellipse cx="500" cy="276" rx="46" ry="9" fill="#E2E6E3" stroke="{N}" stroke-width="1.2"></ellipse>',
          circ(500, 248, 35, '#EEF0EE' if rear else SKIN, N, 1.6)]
    if rear:
        o += [circ(500, 240, 14, '#E4E8EA', '#B9C3C9', 1), circ(500, 238, 4, DARK, N, .8), light(500, 250, WHITE, 2.4)]
    else:
        o += [f'<ellipse cx="500" cy="262" rx="16" ry="13" fill="#D9DEE1" stroke="{GREY}" stroke-width=".9"></ellipse>',
              poly([(488, 228), (498, 228), (498, 236), (486, 237)], INK, N, .8), poly([(502, 228), (512, 228), (514, 237), (502, 236)], INK, N, .8),
              poly([(476, 231), (484, 229), (483, 237), (472, 239)], INK, N, .8), poly([(516, 229), (524, 231), (528, 239), (517, 237)], INK, N, .8),
              path('M466 258 L458 259 M534 258 L542 259', 'none', N, 1.6)]
    for s in (-1, 1):
        cx = 500 + s * 70
        o += [rect(min(500 + s * 30, cx - s * 16), 212, 20, 8, '#B9C3C9', N, 1), rj.fan(cx, 212, 20, rear)]
    o += [light(500, 213, RED, 2.6), light(500, 284, RED, 2.4),
          light(75, wing_y(75)[0] + 4, RED if rear else GREEN), light(925, wing_y(925)[0] + 4, GREEN if rear else RED),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
NBT = {n: p for n, _, p, _ in nb.PARTS}
RJT = {n: p for n, _, p, _ in rj.PARTS}
PARTS = [
    (1, 'Radome', NBT[1], (888, 232, 30, 36, (950, 252), (904, 252))),
    (2, 'Flight deck', NBT[2], (840, 212, 56, 24, (862, 222), None)),
    (3, 'Airstair door', 'The main door, at the front on the left side. It folds down and its inside is the stairs, with a handrail, so passengers can board at any airport without steps or a jet bridge.',
     (800, 214, 22, 48, (811, 248), None)),
    (4, 'Cabin windows', 'Large oval windows, bigger than an airliner\'s and fewer, one beside each seat. On some business jets they are almost twice the size, to make the narrow cabin feel open.',
     (552, 222, 230, 20, (700, 195), (712, 232))),
    (5, 'Cabin', 'A private cabin for 8 to 19 people, laid out like a small lounge: wide leather seats in facing pairs, a table between them, a sofa that turns into a bed, and often a separate room at the back.',
     (470, 214, 294, 50, (680, 250), None)),
    (6, 'Galley', 'A small kitchen near the door, with an oven, a coffee maker and a fridge. On long flights a cabin attendant cooks and serves meals there.',
     (768, 216, 26, 46, (780, 232), None)),
    (7, 'Toilet', 'A washroom at the back of the cabin; the largest business jets even have a shower.', (440, 218, 26, 44, (453, 240), None)),
    (8, 'Baggage compartment', 'Behind the cabin, inside the pressurised and heated part of the fuselage, so passengers can reach their bags during the flight. A small outside door lets the crew load it.',
     (380, 218, 56, 44, (408, 240), None)),
    (9, 'Overwing emergency exit', 'One small exit on each side over the wing. In an emergency, passengers climb out onto the wing and slide down from its back edge.',
     (530, 218, 18, 24, (539, 180), (539, 228))),
    (10, 'Fuselage', 'A narrow tube, about 2.5 m wide, made for few people and for comfort. It flies higher than airliners, so it is built to hold a higher pressure inside, which keeps the cabin air like that at about 1,000 to 1,800 m.',
     (300, 208, 500, 62, (360, 250), None)),
    (11, 'Wing', 'A thin, swept wing low on the fuselage, with nothing hanging under it. It is made for fast cruise high up, close to the speed of sound, and still lets the jet land at short runways.',
     (430, 244, 212, 32, (470, 296), (500, 260))),
    (12, 'Winglet', NBT[15], (418, 212, 40, 38, (420, 190), (426, 222))),
    (13, 'Fuel tanks', NBT[26], None),
    (14, 'Flaps', NBT[23], None),
    (15, 'Spoilers', NBT[25], None),
    (16, 'Ailerons', NBT[24], None),
    (17, 'Engines (rear-mounted)', RJT[14], (258, 192, 138, 36, (360, 210), None)),
    (18, 'Engine pylon', RJT[15], (300, 222, 56, 12, (290, 262), (320, 228))),
    (19, 'Thrust reverser', NBT[18], (300, 194, 40, 32, (310, 160), (320, 200))),
    (20, 'Horizontal stabiliser (T-tail)', RJT[25], (120, 84, 100, 20, (260, 78), (200, 95))),
    (21, 'Elevators', NBT[28], (118, 84, 34, 14, (80, 70), (130, 90))),
    (22, 'Vertical stabiliser (fin)', NBT[29], (160, 100, 120, 110, (220, 160), None)),
    (23, 'Rudder', NBT[30], (138, 96, 34, 120, (156, 150), None)),
    (24, 'Auxiliary power unit (APU)', NBT[31], (116, 218, 44, 16, (100, 270), (126, 228))),
    (25, 'Main landing gear', NBT[20], (544, 278, 32, 38, (600, 304), (570, 300))),
    (26, 'Nose landing gear', NBT[5], (836, 268, 34, 46, (853, 303), None)),
    (27, 'Pitot tubes', NBT[3], (872, 240, 24, 12, (930, 210), (884, 246))),
    (28, 'Antennas', 'Blades on the fuselage for the radios and the transponder, and a dome on top of the tail for the satellite antenna, which gives the cabin internet and phone calls anywhere in the world.',
     (150, 76, 50, 14, (200, 50), (176, 82))),
    (29, 'Anti-collision beacons', NBT[34], (592, 200, 16, 16, (600, 175), (600, 208))),
    (30, 'Navigation lights', NBT[35], None),
]
DESC = {n: p for n, _, p, _ in PARTS}

TOP = [
    (10, 600, 163, 60, 14, (620, 170), None, None),
    (2, 652, 158, 24, 24, (720, 150), (666, 166), None),
    (29, 572, 162, 16, 16, (620, 210), (580, 170), None),
    (11, 500, 30, 50, 125, (600, 80), (530, 95), None),
    (12, 497, 20, 22, 10, (460, 22), (508, 25), None),
    (14, 505, 85, 20, 70, (470, 110), (519, 110), None),
    (16, 494, 30, 16, 52, (450, 60), (504, 60), None),
    (15, 524, 90, 14, 52, (600, 140), (531, 140), None),
    (13, 505, 185, 60, 100, (600, 260), (535, 240), None),
    (17, 384, 134, 52, 16, (420, 100), (410, 140), 'From above you see the two engines side by side at the back, close to the fuselage, and the wing in front of them clean.'),
    (18, 398, 148, 24, 9, (460, 150), (418, 153), None),
    (20, 338, 196, 36, 46, (320, 260), (356, 226), None),
    (21, 338, 124, 14, 44, (300, 110), (344, 140), None),
    (30, 500, 306, 22, 14, (560, 318), (510, 314), None),
]
FRONT = [
    (1, 482, 248, 36, 28, (500, 262), None, None),
    (2, 468, 224, 64, 16, (470, 150), (480, 230), None),
    (17, 548, 190, 44, 44, (640, 180), (586, 204), None),
    (11, 75, 240, 390, 36, (250, 257), None, None),
    (12, 68, 212, 14, 34, (60, 180), (76, 224), None),
    (20, 380, 84, 240, 10, (660, 80), (610, 89), None),
    (22, 494, 94, 12, 120, (540, 140), (503, 140), None),
    (28, 492, 77, 16, 16, (450, 60), (500, 84), 'From ahead, the satellite antenna is the round dome on top of the tail.'),
    (25, 434, 286, 30, 28, (400, 300), (444, 300), None),
    (26, 488, 286, 24, 28, (500, 302), None, None),
    (27, 456, 252, 88, 12, (380, 236), (464, 258), None),
]
REAR = [
    (14, 530, 244, 220, 30, (640, 292), (640, 264), None),
    (16, 765, 234, 140, 26, (830, 284), (830, 254), None),
    (23, 494, 94, 12, 120, (540, 140), (503, 140), None),
    (21, 380, 84, 240, 10, (660, 80), (610, 91), None),
    (17, 408, 190, 44, 44, (360, 180), (424, 206), 'From behind you see the round exhausts of the two engines high on the sides of the tail, well clear of the ground.'),
    (24, 488, 228, 24, 24, (600, 150), (504, 238), None),
    (12, 918, 212, 14, 34, (940, 180), (924, 224), None),
    (25, 540, 286, 30, 28, (600, 304), (556, 300), None),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('business-aviation', 'Airport and safety', 'Business aviation', 'Flying people on private or company aircraft, on their own schedule, often to smaller airports close to where they need to be. It has its own terminals, called FBOs, where passengers board in minutes.', None, ['business aviation', 'business jet', 'private jet']),
    ('service-ceiling', 'Size and speed', 'Service ceiling', 'The greatest height an aircraft can climb to and still keep climbing a little. Business jets reach about 13 to 15.5 km, above airliners, where the air is calmer and there is less traffic.', [KEY, 'side', 10], ['service ceiling', 'ceiling']),
    ('airstair', 'Airframe', 'Airstair', 'Stairs built into the aircraft, often into the door itself, so passengers can get on and off without stairs or a jet bridge from the airport.', [KEY, 'side', 3], ['airstair', 'airstairs']),
]


# ====================================================================== entry
def entry():
    return hc_entry(KEY, 'regional', 'Business jet', 'Business jet', 'Regional and business aircraft',
                    'A small, fast jet for a few passengers, flown on their own timetable. It cruises higher than airliners, close to the speed of sound, and the largest can fly non-stop between continents, about 14,000 km. Inside it is more like a lounge than a cabin.',
                    [['Length', 'about 30 m'], ['Wingspan', 'about 30 m'], ['Height', 'about 8 m'], ['Seats', '8 to 19 passengers, 2 or 3 crew'],
                     ['Engines', 'two turbofans'], ['Cruise speed', 'about Mach 0.85 (900 km/h)'], ['Range', 'about 11,000 to 14,000 km'],
                     ['Service ceiling', 'about 15,500 m'], ['MTOW', 'about 45 t'], ['Examples', 'Bombardier Global 7500, Gulfstream G650']],
                    PARTS, VIEWS, DESC)


def hc_entry(key, group, label, title, kicker, intro, facts, parts, views_, desc):
    """The SHIPS entry; shared by bizjet.py, waterbomber.py and floatplane.py."""
    spots = []
    for n, name, p, sp in parts:
        if sp:
            x, y, w, h, b, to = sp
            spots.append([n, 3, x, y, w, h, p, list(b)] + ([list(to)] if to else []))
    spots.sort(key=lambda z: -z[4] * z[5])
    views = {}
    for v, rows in views_.items():
        vs = []
        for n, x, y, w, h, b, to, txt in rows:
            side_has = any(z[0] == n for z in spots)
            ex = {'ch': 3, 'p': txt or desc[n]} if (txt or not side_has) else None
            vs.append([n, x, y, w, h, ex, list(b)] + ([list(to)] if to else []))
        vs.sort(key=lambda z: -z[3] * z[4])
        views[v] = vs
    js = lambda v: json.dumps(v, ensure_ascii=False)
    return (f"{{ id: '{key}', /*views*/views: {json.dumps(views, ensure_ascii=False, separators=(',', ':'))},/*end*/ group: '{group}', "
            f"label: {js(label)}, title: {js(title)}, kicker: {js(kicker)},\n"
            f"  intro: {js(intro)},\n"
            f"  facts: {js(facts)},\n"
            f"  list: {js([x[1] for x in parts])},\n"
            "  spots: [\n" + ',\n'.join('  ' + js(z) for z in spots) + '] },')


def run(key, side_, end_, top_, entry_, parts, views, terms, length):
    """Check the balloons and install an aircraft through helicopter.py's installer."""
    hc.KEY, hc.side, hc.end, hc.top, hc.entry, hc.TERMS = key, side_, end_, top_, entry_, terms
    tp.PARTS, tp.VIEWS, tp.TERMS = parts, views, terms
    bad = tp.check()
    hc.install(length)
    print(f'{key} written: {len(parts)} parts, {sum(1 for p in parts if p[3])} on the side view, '
          + ', '.join(f'{len(r)} {v}' for v, r in views.items()) + f', {len(terms)} glossary terms' + (f'; {bad} problems' if bad else ''))


if __name__ == '__main__':
    run(KEY, side, end, top, entry, PARTS, VIEWS, TERMS, 30)
