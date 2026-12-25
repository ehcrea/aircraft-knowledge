"""Wide-body freighter (SHIPS entry 'freighter', group 'cargo'): side, top, front and rear views, its parts, and the
glossary terms it adds.

    python3 tools/drawings/freighter.py

Writes the four drawings, the SHIPS entry, its glossary terms and its length between markers in the design file, as
the other aircraft generators do (through bizjet.py's run() and helicopter.py's installer).

A generic four-engine freighter with a short upper deck in a hump and a nose that swings up, drawn for this site:
no livery, no logos, not traced from any drawing. The wing, engines, tail and top view come from jumbo.py; the
fuselage, the main deck and the nose door are new. Side view: nose to the right, about 11.8 units to the metre.
Where a part is the same as on the narrow-body, the wide-body or the double-deck airliner, its text is the same
word for word, so it shares the translation.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrowbody as nb  # noqa: E402
import widebody as wb  # noqa: E402
import jumbo as jm  # noqa: E402
import bizjet as bj  # noqa: E402
import helicopter as hc  # noqa: E402
from narrowbody import (path, poly, rect, circ, text, light, badge, sides,  # noqa: E402
                        N, INK, GREY, LG, DARK, SKIN, SKIN2, WING, SURF, SURF2, NAC, LIP, FIN, FIN2,
                        RED, GREEN, WHITE, ORANGE, DASH)

KEY = 'freighter'
SVG = hc.SVG
CREAM = '#E2B13C'
PALLET = '#D8C9A4'


# ====================================================================== side view
FUS = ('M60 214 C90 204 150 198 230 197 L610 197 C650 197 672 166 716 164 L862 164 C902 164 930 182 946 208 '
       'C958 232 956 256 942 268 C926 278 902 280 880 280 L345 280 C262 278 150 240 60 226 Z')
NOSE = 'M886 204 Q920 204 946 210 C958 232 956 256 942 268 C926 278 902 280 880 280 L886 279 Q880 240 886 204 Z'


def bogie(cx, y=304):
    """A main gear leg with a four-wheel bogie, two wheels seen from the side."""
    return (rect(cx - 3, 280, 6, y - 288, GREY, N, .8) + rect(cx - 22, y - 9, 44, 4, GREY, N, .8)
            + ''.join(circ(cx + d, y, 10, DARK, N, 1) + circ(cx + d, y, 4, LG, N, .7) for d in (-12, 12)))


def pallet(x, y=204, w=40, h=40):
    """A cargo pallet with its load, the top corners cut to the curve of the fuselage."""
    return (path(f'M{x} {y + h} L{x} {y + 8} L{x + 6} {y} L{x + w - 6} {y} L{x + w} {y + 8} L{x + w} {y + h} Z', PALLET, GREY, 1, ' fill-opacity=".55" ' + DASH)
            + path(f'M{x} {y + h * .5} H{x + w} M{x + w * .5} {y} V{y + h}', 'none', GREY, .6, ' stroke-opacity=".6"'))


def side():
    k = KEY
    o = [SVG.format(c=''), nb.sky(k, 316),
         '<path class="sk-bg" d="M190 330 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         '<ellipse class="sk-bg" cx="510" cy="318" rx="450" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop>'
         f'<stop offset="1" stop-color="{SKIN2}"></stop></linearGradient><clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # fin and rudder, behind the fuselage
    o += [poly([(284, 199), (144, 40), (106, 40), (108, 208)], FIN, N, 1.4),
          poly([(132, 41), (106, 40), (108, 208), (140, 205)], FIN2, N, 1),
          '<path d="M164 60 L254 160" stroke="#FFFFFF" stroke-opacity=".12" stroke-width="6"></path>']
    # fuselage, radome, flight deck windows, a few upper-deck windows, the crew door and the side cargo door
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          path('M936 208 Q920 240 936 278 L975 278 L975 208 Z', '#D9DEE1', GREY, .9),
          poly([(896, 174), (912, 179), (913, 187), (896, 184)], INK, N, .8), poly([(916, 183), (926, 189), (928, 197), (917, 192)], INK, N, .8),
          '<path d="M62 247 L960 247" stroke="#C9D3DA" stroke-width="1"></path>', '<path d="M690 196 L880 196" stroke="#E3E7E9" stroke-width="1.4"></path>']
    o += [rect(x, 176, 4.5, 8, INK, 'none', 0, 2) for x in (760, 790, 820)]
    o += [rect(848, 170, 14, 24, 'none', N, 1.2, 4), rect(852, 174, 6, 7, INK, 'none', 0, 2),
          rect(236, 200, 56, 44, 'none', N, 1.4, 3), path('M240 222 H288', 'none', GREY, .8)]
    # the nose door: its seam, and the hinge above it
    o += [path('M886 279 Q880 240 886 204 Q920 204 946 210', 'none', N, 1.3), '</g>', circ(888, 205, 3.2, LG, N, 1)]
    # inside, dashed: pallets on the main deck, rollers, the barrier net, the courier area, the holds, bulkhead, APU
    o += [pallet(300 + i * 46) for i in range(12)]
    o += [circ(x, 245, 1.6, GREY, 'none', 0) for x in range(304, 870, 12)]
    o += [rect(x, 243, 10, 4, ORANGE, GREY, .6, 1) for x in (360, 500, 640, 780)]
    o.append(path('M866 200 V246 M872 200 V246 M878 200 V246 M864 208 H880 M864 218 H880 M864 228 H880 M864 238 H880', 'none', GREY, .9, ' ' + DASH))
    o += [rect(752, 172, 92, 22, 'none', GREY, 1.1, 3, ' ' + DASH), rect(756, 184, 30, 7, 'none', GREY, .9, 2, ' ' + DASH)]
    o += [path(f'M{x} 192 L{x} 182 Q{x} 178 {x + 4} 178 L{x + 8} 178', 'none', GREY, 1.1, ' ' + DASH) for x in (796, 814, 832)]
    o += [rect(640, 250, 186, 27, 'none', GREY, 1.2, 4, ' ' + DASH), rect(296, 250, 124, 26, 'none', GREY, 1.2, 4, ' ' + DASH)]
    o += [wb.container(646 + i * 36, 253, 30, 21) for i in range(5)] + [wb.container(302 + i * 38, 253, 30, 20) for i in range(3)]
    o += [path('M214 200 Q198 230 206 256', 'none', GREY, 1.6, ' ' + DASH),
          rect(60, 214, 30, 8, 'none', GREY, 1.1, 2, ' ' + DASH), rect(53, 214, 6, 10, DARK, N, .8, 1.5)]
    # the nose door swung up, dashed: where it goes when the main deck is loaded from the front
    o.append(f'<g transform="rotate(-78 888 205)">{path(NOSE, "none", GREY, 1.3, " " + DASH)}</g>')
    # horizontal stabiliser (near side), seen edge-on
    o.append(poly([(212, 214), (112, 200), (82, 201), (126, 222)], WING, N, 1))
    # belly fairing and the main gear
    o += [path('M420 274 Q440 292 480 293 L620 293 Q656 292 672 274 Z', '#E2E6E3', N, 1.2), bogie(470), bogie(586)]
    # the near wing, then the outboard and the inboard engine under it
    o += [poly([(648, 276), (380, 252), (340, 249), (472, 284)], WING, N, 1.3),
          '<path d="M642 275 L386 253" stroke="#FFFFFF" stroke-opacity=".6" stroke-width="1.4"></path>',
          light(342, 250, GREEN, 2.6), jm.engine(-118, -8), jm.engine(22, 2)]
    # nose gear, beacons
    o += [rect(870, 276, 6, 22, GREY, N, .8), path('M873 284 L883 292', 'none', GREY, 2),
          circ(866, 306, 9, DARK, N, 1), circ(866, 306, 3.5, LG, N, .8), circ(880, 306, 9, DARK, N, 1), circ(880, 306, 3.5, LG, N, .8),
          light(520, 197, RED, 3), light(700, 280, RED, 2.6),
          text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view
def top():
    """The double-deck airliner's top view, with the side cargo door and the nose door seam added."""
    s = jm.top()
    add = (rect(406, 154, 20, 4, '#E3E7E9', N, 1, 1) + path('M626 158 Q630 170 626 182', 'none', GREY, 1))
    i = s.index('<text x="16" y="330"')
    return s[:i] + add + s[i:]


# ====================================================================== front and rear views
wing_y, fan, ENG_X = jm.wing_y, jm.fan, jm.ENG_X


def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = [SVG.format(c=' class="sk-turn"'), nb.sky(k, 314),
         '<path class="sk-bg" d="M497 318 V340 M503 318 V340" stroke="#F3F0E8" stroke-width="2"></path>']
    o.append(poly([(496, 190), (498.5, 48), (501.5, 48), (504, 190)], FIN2 if rear else FIN, N, 1.1))
    for s in (-1, 1):
        o.append(poly([(500, 206), (500 + s * 165, 192), (500 + s * 165, 197), (500, 214)], WING, N, 1))
        if rear:
            o.append(poly([(500 + s * 44, 208), (500 + s * 165, 195), (500 + s * 165, 197), (500 + s * 44, 212.5)], SURF, N, .7))
    for s in (-1, 1):
        tip = 500 + s * 440
        o.append(poly([(500 + s * 40, 252), (tip, wing_y(tip)[0]), (tip, wing_y(tip)[1]), (500 + s * 40, 266)], WING, N, 1.3))
        if rear:
            for xa, xb, c in ((45, 260, SURF), (290, 420, SURF2)):
                a, b = 500 + s * xa, 500 + s * xb
                la, lb = wing_y(a)[1], wing_y(b)[1]
                o.append(poly([(a, la - 6), (b, lb - 4), (b, lb), (a, la)], c, N, .8))
    for s in (-1, 1):
        for e in ENG_X:
            cx = 500 + s * e
            cy = wing_y(cx)[1] + 23
            o += [rect(cx - 5, wing_y(cx)[1] - 2, 10, 6, '#B9C3C9', N, 1), fan(cx, cy, 20, rear)]
    # belly fairing, the hump of the upper deck, the round main fuselage
    body = '#EEF0EE' if rear else SKIN
    o += [f'<ellipse cx="500" cy="266" rx="66" ry="12" fill="#E2E6E3" stroke="{N}" stroke-width="1.2"></ellipse>',
          f'<ellipse cx="500" cy="194" rx="24" ry="24" fill="{body}" stroke="{N}" stroke-width="1.4"></ellipse>',
          f'<ellipse cx="500" cy="232" rx="40" ry="40" fill="{body}" stroke="{N}" stroke-width="1.6"></ellipse>',
          path('M477 200 Q500 190 523 200', 'none', body, 3)]
    if rear:
        o += [f'<ellipse cx="500" cy="214" rx="26" ry="32" fill="#E4E8EA" stroke="#B9C3C9" stroke-width="1"></ellipse>',
              circ(500, 204, 14, '#D5DBDF', '#AEBBC3', 1), circ(500, 202, 6, DARK, N, 1), light(500, 222, WHITE, 2.4)]
    else:
        o += [f'<ellipse cx="500" cy="246" rx="24" ry="20" fill="#D9DEE1" stroke="{GREY}" stroke-width=".9"></ellipse>',
              circ(500, 238, 33, 'none', GREY, 1),
              poly([(487, 180), (498, 180), (498, 188), (485, 189)], INK, N, .8), poly([(502, 180), (513, 180), (515, 189), (502, 188)], INK, N, .8),
              poly([(477, 184), (484, 182), (483, 190), (474, 192)], INK, N, .8), poly([(516, 182), (523, 184), (526, 192), (517, 190)], INK, N, .8)]
    # landing gear: nose gear, two body gears and two wing gears
    o += [rect(497, 268, 6, 24, GREY, N, .8), rect(489, 292, 8, 22, DARK, N, .8, 3), rect(503, 292, 8, 22, DARK, N, .8, 3)]
    for gx in (440, 560, 404, 596):
        top_ = 266 if gx in (440, 560) else wing_y(gx)[1] - 2
        o += [rect(gx - 3, top_, 6, 292 - top_, GREY, N, .8), rect(gx - 14, 290, 10, 24, DARK, N, .8, 3), rect(gx + 4, 290, 10, 24, DARK, N, .8, 3)]
    o += [light(500, 169, RED, 2.8), light(500, 274, RED, 2.6),
          light(500 - 440, wing_y(60)[0] + 4, RED if rear else GREEN), light(940, wing_y(940)[0] + 4, GREEN if rear else RED),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
NBT = {n: p for n, _, p, _ in nb.PARTS}
NBV = {v: {r[0]: r[7] for r in rows} for v, rows in nb.VIEWS.items()}
JMT = jm.DESC
PARTS = [
    (1, 'Radome', NBT[1], (930, 210, 28, 58, (975, 236), (950, 236))),
    (2, 'Flight deck', 'Where the two pilots sit, up in the hump above the main deck rather than in the nose. That leaves the nose free to open, so the whole length of the main deck can be loaded from the front.',
     (880, 168, 52, 30, (800, 135), (904, 182))),
    (3, 'Nose cargo door', 'The whole nose, radar and all, swings up like a visor and leaves the front of the main deck open. Long loads, such as pipes, aircraft engines or a racing yacht, slide straight in along the floor.',
     (888, 206, 60, 72, (914, 250), None)),
    (4, 'Nose door hinges', 'Strong hinges at the top of the nose door, just below the flight deck. Electric motors lift the door on them in a few minutes and lock it shut with latches all round before take-off.',
     (880, 198, 16, 14, (868, 112), (888, 205))),
    (5, 'Nose landing gear', NBT[5], (858, 276, 30, 40, (905, 312), (873, 290))),
    (6, 'Upper deck', 'The short deck in the hump behind the flight deck. On a freighter it is for people only: the crew and a few couriers who travel with the cargo, such as grooms with racehorses.',
     (700, 166, 160, 30, (730, 182), None)),
    (7, 'Courier seats and crew bunks', 'A few airline seats, bunks for the crew to sleep in on long flights, a small galley and a toilet. Pilots swap turns at the controls, so on a long flight one of them rests here.',
     (752, 172, 92, 22, (800, 186), None)),
    (8, 'Main deck', 'The big deck where passengers sit on an airliner, here with no seats and no windows. It is one long, empty room for cargo, from the nose to the tail, about 6 m wide.',
     (240, 200, 640, 46, (450, 214), None)),
    (9, 'Cargo pallets', 'Flat aluminium plates about 2.4 by 3 m. Freight is stacked on them in the warehouse, shaped to fit the curve of the fuselage and held down with a net, then rolled aboard in one piece.',
     (300, 204, 552, 40, (660, 214), None)),
    (10, 'Rollers and power drive units', 'The floor is covered with rollers and balls, so a pallet of several tonnes can be pushed by hand. Small motorised wheels, the power drive units, pop up through the floor and drive the pallets into place.',
     (300, 241, 570, 8, (760, 306), (760, 245))),
    (11, '9 g barrier net', 'A strong net, or a wall, across the front of the main deck, between the cargo and the crew. If the aircraft stopped very suddenly, it would hold back the cargo, nine times as heavy in such a jolt.',
     (862, 200, 18, 46, (834, 230), (870, 230))),
    (12, 'Side cargo door', 'A big door behind the wing on the left side, more than 3 m tall and wide. Loads too tall for the nose door come in here, and the nose and side doors can be used at the same time.',
     (236, 200, 56, 44, (264, 214), None)),
    (13, 'Fuselage', 'The body of the aircraft, a round tube about 6.5 m wide with a hump on top for the flight deck. A freighter has a stronger floor and frames than an airliner, to carry heavy pallets.',
     (380, 196, 200, 6, (440, 168), (440, 199))),
    (14, 'Wing', 'A large swept wing about 68 m from tip to tip. It holds most of the fuel and carries all four engines; at take-off it lifts about 450 tonnes, aircraft, fuel and cargo together.',
     (340, 246, 120, 30, (300, 290), (362, 254))),
    (15, 'Lower-deck holds', 'Under the main deck there are holds ahead of and behind the wing, as on an airliner. Here they carry containers of freight and mail instead of bags.',
     (640, 250, 186, 27, (730, 264), None)),
    (16, 'Engines (four turbofans)', JMT[16], (526, 258, 98, 46, (596, 282), None)),
    (17, 'Engine pylon', NBT[17], (520, 248, 80, 14, (590, 236), (570, 254))),
    (18, 'Thrust reverser', NBT[18], (528, 262, 40, 40, (548, 286), None)),
    (19, 'Exhaust nozzle', NBT[19], (490, 272, 36, 24, (486, 322), (506, 284))),
    (20, 'Main landing gear', 'Four legs, two under the wings and two under the body, each with four wheels. Sixteen main wheels spread the weight of up to about 450 tonnes, so the runway and taxiways can carry it.',
     (444, 288, 166, 28, (440, 318), (470, 304))),
    (21, 'Wing-to-body fairing', NBT[21], (620, 278, 52, 16, (650, 290), None)),
    (22, 'Leading-edge slats', NBT[22], None),
    (23, 'Flaps', NBT[23], None),
    (24, 'Ailerons', NBT[24], None),
    (25, 'Spoilers', NBT[25], None),
    (26, 'Fuel tanks', 'The wings and the centre of the fuselage between them are the tanks, about 190 tonnes of fuel in all. With a full load of cargo that is enough for about 8,000 km.', None),
    (27, 'Horizontal stabiliser', NBT[27], (96, 199, 110, 18, (150, 208), None)),
    (28, 'Elevators', NBT[28], None),
    (29, 'Vertical stabiliser (fin)', NBT[29], (160, 80, 70, 90, (192, 126), None)),
    (30, 'Rudder', NBT[30], (104, 44, 30, 160, (118, 100), None)),
    (31, 'Auxiliary power unit (APU)', NBT[31], (52, 210, 42, 16, (68, 260), (74, 218))),
    (32, 'Aft pressure bulkhead', NBT[32], (196, 200, 22, 56, (207, 232), None)),
    (33, 'Anti-collision beacons', NBT[34], (510, 188, 20, 16, (520, 150), (520, 197))),
    (34, 'Navigation lights', NBT[35], (334, 240, 20, 18, (322, 226), (342, 250))),
]
DESC = {n: p for n, _, p, _ in PARTS}

TOP = [
    (2, 616, 158, 26, 24, (740, 150), (630, 168), None),
    (13, 560, 160, 50, 20, (585, 170), None, None),
    (33, 532, 162, 16, 16, (600, 136), (540, 170), None),
    (14, 470, 40, 40, 30, (440, 30), (490, 56), None),
    (16, 520, 76, 42, 16, (660, 70), (560, 82), None),
    (22, 506, 112, 14, 18, (620, 104), (516, 120), None),
    (24, 446, 16, 16, 40, (400, 40), (452, 40), None),
    (25, 470, 80, 18, 34, (420, 92), (480, 96), None),
    (23, 474, 120, 20, 34, (420, 130), (486, 140), None),
    (27, 356, 116, 30, 40, (320, 104), (370, 134), None),
    (29, 344, 166, 48, 8, (300, 170), (360, 170), None),
    (28, 348, 186, 14, 40, (320, 236), (356, 206), NBV['top'][28]),
    (26, 478, 190, 50, 100, (640, 270), (510, 240), None),
    (12, 404, 150, 24, 10, (366, 62), (416, 155), 'From above, the side cargo door is on the left side of the fuselage, behind the wing.'),
    (34, 452, 322, 20, 14, (560, 322), (462, 330), NBV['top'][35]),
]
FRONT = [
    (29, 490, 60, 20, 116, (500, 110), None, None),
    (2, 472, 176, 56, 18, (440, 140), (492, 184), 'From ahead you see the flight deck windows high up in the hump, well above the nose door.'),
    (1, 478, 226, 44, 38, (500, 250), None, None),
    (3, 467, 205, 66, 66, (470, 222), None, 'From ahead, a thin seam runs round the nose: the whole nose, radar and all, swings up on hinges at the top of it.'),
    (13, 520, 200, 20, 60, (530, 216), None, 'Seen from the front, the fuselage is round, with the smaller hump of the upper deck on top.'),
    (5, 486, 272, 28, 42, (500, 302), None, None),
    (14, 120, 215, 200, 24, (200, 229), None, 'Seen from the front, the wing rises gently from the root to the tip, the dihedral; this keeps the aircraft steady in roll.'),
    (34, 932, 200, 18, 20, (890, 180), (940, 216), NBV['front'][35]),
    (16, 766, 238, 40, 40, (786, 258), None, 'From ahead you see all four engines, two under each wing. The inner ones hang lower, because the wing rises towards the tips.'),
    (17, 329, 244, 12, 12, (336, 210), (335, 250), None),
    (20, 548, 268, 60, 48, (578, 300), None, None),
    (27, 560, 190, 100, 16, (620, 199), None, None),
    (33, 490, 160, 20, 14, (560, 150), (500, 169), None),
]
REAR = [
    (30, 490, 60, 20, 116, (500, 120), None, NBV['rear'][30]),
    (31, 486, 190, 28, 26, (500, 202), None, None),
    (13, 526, 196, 16, 60, (534, 240), None, NBV['rear'][13]),
    (27, 350, 190, 100, 16, (400, 199), None, None),
    (28, 556, 190, 100, 16, (610, 199), None, NBV['rear'][28]),
    (23, 260, 236, 200, 26, (420, 254), None, NBV['rear'][23]),
    (24, 100, 214, 110, 24, (150, 228), None, NBV['rear'][24]),
    (19, 645, 254, 40, 40, (665, 274), None, NBV['rear'][19]),
    (20, 392, 268, 60, 48, (422, 300), None, None),
    (33, 490, 264, 20, 20, (650, 312), (500, 274), None),
    (34, 50, 200, 20, 20, (100, 180), (60, 216), NBV['rear'][35]),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('pallet', 'Airframe', 'Pallet', 'A flat aluminium plate that freight is stacked on and strapped down with a net, so a whole load can be rolled on and off an aircraft in one piece. Like containers, pallets fit the floor locks of the hold.', [KEY, 'side', 9], ['pallet', 'pallets']),
    ('main-deck', 'Airframe', 'Main deck', 'The deck of the fuselage above the floor of the holds. On an airliner the passengers sit there; on a freighter it is one long room for cargo pallets.', [KEY, 'side', 8], ['main deck', 'main-deck']),
    ('nose-door', 'Airport and safety', 'Nose door', 'A nose that swings up to open the front of a freighter, so long loads can be pushed straight in along the main deck. The pilots sit above it, in the hump.', [KEY, 'side', 3], ['nose door', 'visor']),
]


# ====================================================================== entry
def entry():
    return bj.hc_entry(KEY, 'cargo', 'Freighter', 'Wide-body freighter with a nose door', 'Cargo and military aircraft',
                       'A big four-engine jet with no passengers and no windows: its main deck is one long room for cargo pallets. Its nose swings up, so long loads can slide straight in, and it flies freight such as phones, medicines, fresh flowers and machines between continents overnight.',
                       [['Length', 'about 76 m'], ['Wingspan', 'about 68 m'], ['Height', 'about 19 m'], ['Crew', 'two pilots'],
                        ['Engines', 'four turbofans'], ['Payload', 'about 120 to 140 t'], ['Cruise speed', 'about 900 km/h (Mach 0.85)'],
                        ['Range', 'about 8,000 km fully loaded'], ['MTOW', 'about 450 t'], ['Examples', 'Boeing 747-8F']],
                       PARTS, VIEWS, DESC)


if __name__ == '__main__':
    bj.run(KEY, side, end, top, entry, PARTS, VIEWS, TERMS, 76)
