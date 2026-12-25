"""Regional jet (SHIPS entry 'regionaljet', group 'regional'): side, top, front and rear views, its parts, and the
glossary terms it adds.

    python3 tools/drawings/regionaljet.py

Writes the four drawings (<sc-if value="{{is.regionaljet}}"> and regionaljetF, R, T) before <!--end drawings-->, the
SHIPS entry before /*end craft*/, its glossary terms before /*end gloss*/ and its length in LEN, all between markers,
so running it again replaces them. The drawing helpers and colours come from narrowbody.py.

A generic small jet airliner with its two engines on the rear fuselage and a T-tail, drawn for this site: no livery,
no logos, not traced from any drawing. Side view: nose to the right, about 24.5 units to the metre. Top view: 11 units
to the metre, centred. Front and rear views: 34 units to the metre.
Where a part is the same as on the narrow-body, its text is the same word for word, so it shares the translation.
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrowbody as nb  # noqa: E402
import widebody as wb  # noqa: E402
from narrowbody import (f, path, poly, rect, circ, text, light, badge, sides, gloss_line,  # noqa: E402
                        N, INK, GREY, LG, DARK, SKIN, SKIN2, WING, SURF, SURF2, NAC, LIP, FIN, FIN2,
                        RED, GREEN, WHITE, ORANGE, CONCRETE, DASH)

P = nb.P
KEY = 'regionaljet'
CREAM = '#E2B13C'


# ====================================================================== side view
FUS = ('M64 220 C90 212 150 206 220 206 L850 206 C900 206 930 220 944 240 C952 254 948 264 936 268 '
       'C920 272 900 272 880 272 L330 272 C260 270 150 240 64 230 Z')
DOORS = (840,)
EXITS = (520, 548)


def side():
    k = KEY
    o = ['<svg viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">', nb.sky(k, 316),
         '<path class="sk-bg" d="M190 330 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         '<ellipse class="sk-bg" cx="510" cy="318" rx="440" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop>'
         f'<stop offset="1" stop-color="{SKIN2}"></stop></linearGradient><clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # fin and rudder behind the fuselage, the T-tail stabiliser on top
    o += [poly([(250, 208), (156, 96), (118, 96), (98, 214)], FIN, N, 1.4),
          poly([(132, 96), (118, 96), (98, 214), (126, 212)], FIN2, N, 1),
          '<path d="M168 112 L234 190" stroke="#FFFFFF" stroke-opacity=".12" stroke-width="6"></path>',
          poly([(178, 96), (104, 86), (80, 88), (104, 102)], WING, N, 1.1),
          poly([(104, 86), (80, 88), (92, 96), (110, 96)], SURF, N, .8)]
    # fuselage, radome, flight deck windows, cabin windows, doors and overwing exits
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          path('M932 230 Q918 250 934 270 L975 270 L975 230 Z', '#D9DEE1', GREY, .9),
          poly([(884, 222), (904, 224), (906, 233), (884, 232)], INK, N, .8), poly([(909, 225), (922, 229), (926, 237), (911, 235)], INK, N, .8),
          '<path d="M66 246 L950 246" stroke="#C9D3DA" stroke-width="1"></path>']
    for x in range(412, 830, 14):
        if not any(abs(x - d) < 16 for d in DOORS) and not any(abs(x - d) < 9 for d in EXITS):
            o.append(rect(x, 224, 5, 9, INK, 'none', 0, 2.5))
    for d in DOORS:
        o += [rect(d - 9, 214, 18, 36, 'none', N, 1.2, 4), rect(d - 3, 219, 6, 8, INK, 'none', 0, 2)]
    for d in EXITS:
        o += [rect(d - 6, 220, 12, 18, 'none', N, 1.1, 3), rect(d - 2.5, 224, 5, 9, INK, 'none', 0, 2.5)]
    o.append('</g>')
    # inside, dashed: avionics bay, cargo holds, bulkhead, recorders, APU
    o += [rect(880, 248, 36, 18, 'none', GREY, 1.2, 3, ' ' + DASH),
          rect(640, 250, 170, 18, 'none', GREY, 1.2, 4, ' ' + DASH),
          rect(348, 250, 84, 18, 'none', GREY, 1.2, 4, ' ' + DASH),
          path('M232 208 Q218 238 230 262', 'none', GREY, 1.6, ' ' + DASH),
          rect(196, 238, 20, 8, ORANGE, GREY, 1.1, 2, ' fill-opacity=".55" ' + DASH),
          rect(68, 218, 28, 8, 'none', GREY, 1.1, 2, ' ' + DASH),
          rect(58, 220, 6, 9, DARK, N, .8, 1.5)]
    # wing-to-body fairing, wing, winglet, main gear
    o += [path('M440 266 Q456 282 490 283 L580 283 Q606 282 612 266 Z', '#E2E6E3', N, 1.2),
          rect(517, 280, 6, 14, GREY, N, .8), circ(520, 302, 13, DARK, N, 1), circ(520, 302, 5, LG, N, .8),
          poly([(612, 268), (430, 246), (400, 244), (494, 274)], WING, N, 1.3),
          '<path d="M606 267 L436 247" stroke="#FFFFFF" stroke-opacity=".6" stroke-width="1.4"></path>',
          poly([(404, 245), (392, 216), (402, 215), (426, 247)], WING, N, 1.1), light(400, 243, GREEN, 2.6)]
    # the engine on the rear fuselage: pylon, nacelle, inlet lip, core exhaust
    o += [poly([(306, 224), (350, 224), (354, 231), (302, 231)], '#B9C3C9', N, 1),
          path('M390 192 C396 200 396 220 390 228 L290 226 C272 224 262 218 258 212 L258 206 C262 200 272 196 290 194 Z', NAC, N, 1.4),
          path('M340 193.5 L340 227', 'none', GREY, 1), path('M300 195 L300 225.5', 'none', GREY, .8),
          f'<ellipse cx="390" cy="210" rx="5" ry="18" fill="{LIP}" stroke="{N}" stroke-width="1.2"></ellipse>',
          poly([(258, 203), (242, 207), (242, 213), (258, 217)], LIP, N, 1), poly([(242, 208), (230, 210), (242, 212)], GREY, N, .8)]
    # nose gear, beacons, antennas, pitot tubes
    o += [rect(877, 270, 6, 22, GREY, N, .8), path('M880 278 L890 286', 'none', GREY, 2),
          circ(874, 303, 9, DARK, N, 1), circ(874, 303, 3.5, LG, N, .8), circ(888, 303, 9, DARK, N, 1), circ(888, 303, 3.5, LG, N, .8),
          light(560, 206, RED, 3), light(700, 272, RED, 2.6),
          poly([(620, 206), (626, 192), (631, 192), (628, 206)], GREY, N, .8), poly([(760, 206), (764, 198), (768, 198), (766, 206)], GREY, N, .8),
          poly([(780, 272), (785, 281), (789, 281), (787, 272)], GREY, N, .8),
          path('M918 248 L934 250 M917 254 L932 257', 'none', N, 1.6),
          text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view
CY = 170


def LE(d):
    return 560 - (d - 15) * 0.5


def TE(d):
    return 505 - (d - 15) * 0.22


def Y(d, side):
    return CY - d if side < 0 else CY + d


def strip(d0, d1, edge, off0, off1, side, steps=6):
    ds = [d0 + (d1 - d0) * i / steps for i in range(steps + 1)]
    return [(edge(d) + off0, Y(d, side)) for d in ds] + [(edge(d) + off1, Y(d, side)) for d in reversed(ds)]


def wing_pts(side):
    return [(LE(15), Y(15, side)), (LE(137), Y(137, side)), (TE(137), Y(137, side)), (TE(15), Y(15, side))]


def stab_pts(side):
    return [(340, Y(2, side)), (318, Y(47, side)), (304, Y(47, side)), (312, Y(2, side))]


TOPFUS = ('M700 170 C700 161 692 155 676 155 L380 155 C350 155 330 163 306 168 L304 170 L306 172 '
          'C330 177 350 185 380 185 L676 185 C692 185 700 179 700 170 Z')


def top():
    o = ['<svg class="sk-turn" viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">',
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
         '<path class="sk-bg" d="' + ''.join(f'M{x} 0 V340 ' for x in range(50, 1000, 100)) + ''.join(f'M0 {y} H1000 ' for y in (20, 120, 220, 320))
         + '" stroke="#B3BBBE" stroke-width="1.2"></path>',
         '<path class="sk-bg" d="M0 170 H1000" stroke="#E2B13C" stroke-width="3"></path>']
    sh = ''.join(poly(wing_pts(s), '#000', 'none', 0) + poly(stab_pts(s), '#000', 'none', 0) for s in (-1, 1)) + path(TOPFUS, '#000', 'none', 0)
    o.append(f'<g class="sk-bg" transform="translate(12 14)" opacity=".13">{sh}</g>')
    for s in (-1, 1):
        o.append(poly(wing_pts(s), WING, N, 1.4))
        o += [poly(strip(30, 132, LE, 0, -3, s), SURF, N, .8),
              poly(strip(17, 80, TE, 0, 8, s, 4), SURF, N, .8), poly(strip(84, 132, TE, 0, 6, s, 3), SURF2, N, .8)]
        for d0, d1 in ((36, 50), (52, 66), (68, 80)):
            o.append(poly(strip(d0, d1, TE, 9, 14, s, 2), '#B9C3C9', N, .7))
        o.append(poly([(TE(137) - 1, Y(135, s)), (LE(137) + 1, Y(135, s)), (LE(137) + 1, Y(139, s)), (TE(137) - 1, Y(139, s))], SURF2, N, .9))
    ds = [16 + i * 104 / 8 for i in range(9)]
    o.append(poly([(LE(d) - 5, Y(d, 1)) for d in ds] + [(TE(d) + 16, Y(d, 1)) for d in reversed(ds)], CREAM, GREY, 1.2, f' fill-opacity=".25" {DASH}'))
    # fuselage, engines beside the rear fuselage on their pylons
    o += [path(TOPFUS, SKIN, N, 1.5), '<path d="M392 170 H668" stroke="#E3E7E9" stroke-width="10" stroke-linecap="round"></path>']
    for s in (-1, 1):
        y0, y1 = Y(20, s), Y(36, s)
        t_, b_ = min(y0, y1), max(y0, y1)
        o += [rect(366, min(Y(14, s), Y(21, s)), 28, 7, '#B9C3C9', N, 1),
              path(f'M352 {f(t_ + 3)} Q352 {f(t_)} 358 {f(t_)} L404 {f(t_)} Q408 {f(t_)} 408 {f(t_ + 4)} L408 {f(b_ - 4)} Q408 {f(b_)} 404 {f(b_)} '
                   f'L358 {f(b_)} Q352 {f(b_)} 352 {f(b_ - 3)} Z', NAC, N, 1.2),
              path(f'M406 {f(t_ + 2)} L406 {f(b_ - 2)}', 'none', LIP, 2)]
    # fin and the T-tail on top of it
    o += [path('M392 170 Q360 166 306 168 L306 172 Q360 174 392 170 Z', FIN, N, 1)]
    for s in (-1, 1):
        o += [poly(stab_pts(s), WING, N, 1.2), poly([(320, Y(2, s)), (311, Y(46, s)), (304, Y(47, s)), (312, Y(2, s))], SURF, N, .9)]
    o += [path('M680 160 Q690 162 695 166 L689 167 Q685 163 678 163 Z', INK, 'none', 0), path('M680 180 Q690 178 695 174 L689 173 Q685 177 678 177 Z', INK, 'none', 0),
          light(560, 170, RED, 2.8), light(LE(137) + 1, Y(137, -1) + 1, RED), light(LE(137) + 1, Y(137, 1) - 1, GREEN), light(304, 170, WHITE, 2.6),
          f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(706, 26, 4, RED, "none", 0)}<text x="716" y="30">LEFT</text>'
          f'{circ(706, 316, 4, GREEN, "none", 0)}<text x="716" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views
FCY, FR = 236, 46


def wing_y(x):
    """Upper and lower surface of the wing at x (viewer's coordinates), dihedral included."""
    dx = abs(x - 500) - 40
    return 262 - dx / 385 * 26, 272 - dx / 385 * 30


def fan(cx, cy, r, rear):
    if rear:
        return circ(cx, cy, r, NAC, N, 1.5) + circ(cx, cy, r * .72, GREY, N, 1) + circ(cx, cy, r * .42, LIP, N, 1) + circ(cx, cy, r * .3, DARK, N, .8)
    blades = ''.join(f'<path d="M{f(cx + r * .24 * math.cos(a))} {f(cy + r * .24 * math.sin(a))} Q{f(cx + r * .56 * math.cos(a + .12))} {f(cy + r * .56 * math.sin(a + .12))} '
                     f'{f(cx + r * .76 * math.cos(a + .32))} {f(cy + r * .76 * math.sin(a + .32))}" stroke="#9FB0BA" stroke-width="2.4" fill="none" stroke-linecap="round"></path>'
                     for a in (i * math.pi / 9 for i in range(18)))
    return (circ(cx, cy, r, NAC, N, 1.5) + circ(cx, cy, r * .84, LIP, N, 1) + circ(cx, cy, r * .78, DARK, N, .8)
            + f'<g class="sk-prop" style="transform-origin: {f(cx)}px {f(cy)}px">{blades}{circ(cx, cy, r * .24, "#E2E6E3", N, .8)}</g>')


def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = ['<svg class="sk-turn" viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">', nb.sky(k, 314),
         '<path class="sk-bg" d="M497 318 V340 M503 318 V340" stroke="#F3F0E8" stroke-width="2"></path>']
    # fin and T-tail
    o += [poly([(495, 196), (498, 92), (502, 92), (505, 196)], FIN2 if rear else FIN, N, 1.1),
          poly([(370, 88), (630, 88), (630, 95), (370, 95)], WING, N, 1)]
    if rear:
        o.append(poly([(380, 92), (620, 92), (620, 95), (380, 95)], SURF, N, .7))
    # wings with winglets, and flaps and ailerons from behind
    for s in (-1, 1):
        tip = 500 + s * 425
        o.append(poly([(500 + s * 40, 262), (tip, wing_y(tip)[0]), (tip, wing_y(tip)[1]), (500 + s * 40, 272)], WING, N, 1.3))
        o.append(poly([(tip - 2, wing_y(tip)[0] - 24), (tip + 2, wing_y(tip)[0] - 24), (tip + 2, wing_y(tip)[1]), (tip - 2, wing_y(tip)[1])], WING, N, 1))
        if rear:
            for xa, xb, c in ((45, 250, SURF), (270, 400, SURF2)):
                a, b = 500 + s * xa, 500 + s * xb
                la, lb = wing_y(a)[1], wing_y(b)[1]
                o.append(poly([(a, la - 5), (b, lb - 4), (b, lb), (a, la)], c, N, .8))
    # landing gear
    o += [rect(497, 280, 6, 14, GREY, N, .8), rect(490, 292, 8, 22, DARK, N, .8, 3), rect(502, 292, 8, 22, DARK, N, .8, 3)]
    for gx in (432, 568):
        top_ = wing_y(gx)[1] - 2
        o += [rect(gx - 3, top_, 6, 292 - top_, GREY, N, .8), rect(gx - 13, 290, 10, 24, DARK, N, .8, 3), rect(gx + 3, 290, 10, 24, DARK, N, .8, 3)]
    # belly fairing and fuselage
    o += [f'<ellipse cx="500" cy="272" rx="58" ry="10" fill="#E2E6E3" stroke="{N}" stroke-width="1.2"></ellipse>',
          circ(500, FCY, FR, '#EEF0EE' if rear else SKIN, N, 1.6)]
    if rear:
        o += [circ(500, 226, 20, '#E4E8EA', '#B9C3C9', 1), circ(500, 224, 9, '#D5DBDF', '#AEBBC3', 1), circ(500, 223, 3.5, DARK, N, .8), light(500, 236, WHITE, 2.4)]
    else:
        o += [f'<ellipse cx="500" cy="254" rx="22" ry="18" fill="#D9DEE1" stroke="{GREY}" stroke-width=".9"></ellipse>',
              poly([(486, 220), (498, 220), (498, 229), (484, 230)], INK, N, .8), poly([(502, 220), (514, 220), (516, 230), (502, 229)], INK, N, .8),
              poly([(473, 223), (482, 221), (481, 230), (469, 232)], INK, N, .8), poly([(518, 221), (527, 223), (531, 232), (519, 230)], INK, N, .8),
              path('M458 252 L450 253 M542 252 L550 253', 'none', N, 1.6)]
    # the engines on the rear fuselage, on short pylons
    for s in (-1, 1):
        cx = 500 + s * 78
        o += [rect(min(500 + s * 40, cx - s * 18), 212, 22, 8, '#B9C3C9', N, 1), fan(cx, 214, 22, rear)]
    o += [light(500, 190, RED, 2.8), light(500, 282, RED, 2.6),
          light(75, wing_y(75)[0] + 4, RED if rear else GREEN), light(925, wing_y(925)[0] + 4, GREEN if rear else RED),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
NBT = {n: p for n, _, p, _ in nb.PARTS}
NBV = {v: {r[0]: r[7] for r in rows} for v, rows in nb.VIEWS.items()}
PARTS = [
    (1, 'Radome', NBT[1], (926, 230, 30, 40, (944, 250), None)),
    (2, 'Flight deck', NBT[2], (880, 218, 50, 20, (900, 228), None)),
    (3, 'Pitot tubes', NBT[3], (914, 244, 22, 16, (960, 200), (926, 251))),
    (4, 'Avionics bay', NBT[4], (880, 248, 36, 18, (898, 261), None)),
    (5, 'Nose landing gear', NBT[5], (864, 270, 34, 44, (881, 296), None)),
    (6, 'Forward passenger door', 'The main door, at the front on the left side. On many regional jets the steps are built into the door itself, an airstair, so passengers can board at small airports with no jet bridge.',
     (831, 214, 18, 36, (840, 232), None)),
    (7, 'Passenger cabin', 'About 70 to 100 seats, four in a row with one aisle, two on each side. The cabin is narrow and the overhead bins small, so bigger bags often go in the hold at the aircraft door.',
     (410, 222, 410, 14, (700, 229), None)),
    (8, 'Overwing emergency exits', NBT[9], (512, 218, 44, 22, (534, 229), None)),
    (9, 'Forward cargo hold', NBT[11], (640, 250, 170, 18, (725, 259), None)),
    (10, 'Aft cargo hold', NBT[12], (348, 250, 84, 18, (390, 259), None)),
    (11, 'Fuselage', 'The long tube that is the body of the aircraft, only about 2.7 m wide: just room for four seats in a row. In flight it is pressurised, like a balloon, so that the passengers can breathe at cruising height.',
     (430, 208, 140, 12, (470, 214), None)),
    (12, 'Wing', 'A swept wing low on the fuselage, smaller than an airliner\'s, with nothing hanging under it. Because the engines are at the back, the wing is clean, which helps it give lift.',
     (440, 246, 150, 26, (420, 300), (500, 258))),
    (13, 'Winglet', NBT[15], (390, 214, 30, 30, (420, 180), (398, 226))),
    (14, 'Engines (rear-mounted)', 'Two turbofans on the sides of the rear fuselage instead of under the wings. They are high above the ground, safe from stones, and if one stops the other is close to the middle, so the aircraft hardly swings round.',
     (258, 192, 136, 36, (330, 210), None)),
    (15, 'Engine pylon', 'The short stub that holds each engine to the side of the rear fuselage. It carries the engine\'s weight and thrust into strong frames in the tail.',
     (300, 222, 56, 12, (300, 260), (328, 228))),
    (16, 'Thrust reverser', NBT[18], (300, 194, 40, 32, (350, 166), (320, 200))),
    (17, 'Exhaust nozzle', NBT[19], (230, 202, 30, 16, (240, 170), (246, 210))),
    (18, 'Main landing gear', NBT[20], (506, 280, 28, 36, (540, 306), (522, 300))),
    (19, 'Wing-to-body fairing', NBT[21], (580, 268, 34, 16, (600, 300), (596, 276))),
    (20, 'Leading-edge slats', NBT[22], None),
    (21, 'Flaps', NBT[23], None),
    (22, 'Ailerons', NBT[24], None),
    (23, 'Spoilers', NBT[25], None),
    (24, 'Fuel tanks', NBT[26], None),
    (25, 'Horizontal stabiliser (T-tail)', 'On this aircraft the horizontal stabiliser sits on top of the fin, a T-tail. With the engines at the back there is no room for it lower down, and up there it is out of the hot jets from the engines.',
     (80, 84, 100, 18, (140, 92), None)),
    (26, 'Elevators', NBT[28], None),
    (27, 'Vertical stabiliser (fin)', NBT[29], (150, 110, 70, 80, (186, 150), None)),
    (28, 'Rudder', NBT[30], (100, 96, 30, 116, (114, 140), None)),
    (29, 'Auxiliary power unit (APU)', NBT[31], (56, 214, 42, 16, (60, 260), (78, 222))),
    (30, 'Aft pressure bulkhead', NBT[32], (214, 206, 22, 60, (224, 244), None)),
    (31, 'Flight recorders', NBT[33], (194, 236, 24, 12, (190, 280), (206, 242))),
    (32, 'Anti-collision beacons', NBT[34], (550, 196, 20, 16, (560, 170), (560, 206))),
    (33, 'Navigation lights', NBT[35], None),
    (34, 'Antennas', NBT[36], (614, 188, 20, 20, (624, 162), (626, 198))),
]
DESC = {n: p for n, _, p, _ in PARTS}

TOP = [
    (11, 600, 162, 60, 16, (620, 170), None, None),
    (2, 676, 156, 22, 28, (740, 150), (690, 168), None),
    (32, 552, 162, 16, 16, (600, 136), (560, 170), None),
    (12, 500, 60, 40, 40, (470, 40), (520, 80), None),
    (13, 476, 30, 30, 8, (440, 22), (488, 34), None),
    (20, 520, 70, 16, 70, (600, 70), (532, 96), None),
    (22, 478, 40, 16, 50, (420, 60), (486, 66), None),
    (23, 490, 90, 18, 40, (430, 104), (498, 110), None),
    (21, 496, 104, 18, 50, (440, 150), (504, 136), None),
    (14, 352, 134, 56, 16, (380, 104), (380, 140), 'From above you see the two engines side by side at the back, close to the fuselage. The wing in front of them is left clean.'),
    (15, 366, 149, 28, 7, (360, 70), (380, 152), None),
    (25, 304, 196, 36, 40, (280, 250), (320, 216), None),
    (26, 304, 124, 16, 40, (290, 100), (310, 140), NBV['top'][28]),
    (24, 490, 190, 60, 100, (600, 260), (520, 240), None),
    (33, 494, 300, 16, 14, (560, 320), (503, 307), NBV['top'][35]),
]
FRONT = [
    (27, 490, 100, 20, 90, (500, 140), None, None),
    (25, 520, 84, 110, 16, (590, 92), None, None),
    (2, 466, 218, 68, 14, (500, 225), None, None),
    (1, 478, 238, 44, 36, (500, 256), None, None),
    (11, 458, 196, 30, 30, (470, 206), None, 'Seen from the front, the fuselage is a small circle, about 2.7 m across: a round tube holds the cabin pressure best, and it is just wide enough for four seats in a row.'),
    (5, 486, 280, 28, 34, (500, 300), None, None),
    (12, 140, 232, 220, 30, (260, 252), None, NBV['front'][14]),
    (13, 70, 210, 14, 30, (110, 196), (76, 222), None),
    (33, 915, 224, 20, 20, (880, 204), (925, 238), NBV['front'][35]),
    (14, 556, 192, 44, 44, (578, 214), None, NBV['front'][16]),
    (15, 528, 210, 24, 12, (546, 176), (540, 216), None),
    (18, 554, 280, 30, 36, (568, 304), None, None),
    (32, 490, 180, 20, 14, (440, 170), (500, 190), None),
]
REAR = [
    (28, 490, 100, 20, 90, (500, 140), None, NBV['rear'][30]),
    (29, 486, 214, 28, 22, (500, 214), None, None),
    (11, 456, 240, 20, 30, (466, 260), None, NBV['rear'][13]),
    (25, 372, 84, 110, 16, (410, 92), None, None),
    (26, 520, 88, 110, 10, (590, 92), None, NBV['rear'][28]),
    (21, 560, 244, 190, 24, (640, 252), None, None),
    (22, 120, 228, 120, 24, (180, 244), None, NBV['rear'][24]),
    (17, 400, 192, 44, 44, (422, 214), None, NBV['rear'][19]),
    (18, 418, 280, 30, 36, (432, 304), None, None),
    (13, 912, 210, 16, 30, (880, 196), (924, 222), None),
    (33, 60, 224, 20, 20, (100, 204), (75, 238), NBV['rear'][35]),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('rear-engines', 'Engines', 'Rear-mounted engines', 'Engines fixed to the sides of the rear fuselage instead of under the wings. The wing stays clean and the cabin is quieter at the front, but the tail must be strong and the horizontal stabiliser goes on top of the fin.', [KEY, 'side', 14], ['rear-mounted', 'rear fuselage']),
    ('deep-stall', 'Wings and controls', 'Deep stall', 'A dangerous kind of stall that a T-tail aircraft with engines at the back can get into: the stalled wing blankets the high tail, so the elevators no longer work. A stick pusher pushes the nose down before it can happen.', [KEY, 'side', 25], ['deep stall', 'stick pusher']),
    ('hub', 'Airport and safety', 'Hub', 'A big airport where an airline gathers its flights, so passengers can change planes there. Regional jets fly people from smaller cities to the hubs and back.', None, ['hub', 'hubs']),
]


# ====================================================================== entry and install
def entry():
    spots = []
    for n, name, p, sp in PARTS:
        if sp:
            x, y, w, h, b, to = sp
            spots.append([n, 3, x, y, w, h, p, list(b)] + ([list(to)] if to else []))
    spots.sort(key=lambda z: -z[4] * z[5])
    views = {}
    for v, rows in VIEWS.items():
        vs = []
        for n, x, y, w, h, b, to, txt in rows:
            side_has = any(z[0] == n for z in spots)
            ex = {'ch': 3, 'p': txt or DESC[n]} if (txt or not side_has) else None
            vs.append([n, x, y, w, h, ex, list(b)] + ([list(to)] if to else []))
        vs.sort(key=lambda z: -z[3] * z[4])
        views[v] = vs
    facts = [['Length', 'about 32 to 36 m'], ['Wingspan', 'about 23 to 28 m'], ['Height', 'about 7 to 8.5 m'], ['Passengers', 'about 70 to 100'],
             ['Engines', 'two turbofans, at the back'], ['Cruise speed', 'about 830 km/h (Mach 0.78)'], ['Range', 'about 2,500 to 3,000 km'],
             ['MTOW', 'about 33 to 46 t'], ['Examples', 'Bombardier CRJ700 and CRJ900, Fokker 100']]
    js = lambda v: json.dumps(v, ensure_ascii=False)
    return (f"{{ id: '{KEY}', /*views*/views: {json.dumps(views, ensure_ascii=False, separators=(',', ':'))},/*end*/ group: 'regional', "
            f"label: {js('Regional jet')}, title: {js('Regional jet')}, kicker: {js('Regional and business aircraft')},\n"
            f"  intro: {js('A small jet airliner for short routes between smaller cities and the big hubs: about 70 to 100 seats, four in a row, and two engines on the tail instead of under the wings. It is faster than a turboprop, so it suits flights of one to three hours.')},\n"
            f"  facts: {js(facts)},\n"
            f"  list: {js([x[1] for x in PARTS])},\n"
            "  spots: [\n" + ',\n'.join('  ' + js(z) for z in spots) + '] },')


def install():
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'<!--H:' + KEY + r'-->.*?<!--end H:' + KEY + r'-->\n', '', s, flags=re.S)
    block = ''.join(f'<sc-if value="{{{{is.{KEY}{suf}}}}}" hint-placeholder-val="{{{{ false }}}}">\n{svg}\n</sc-if>\n'
                    for suf, svg in (('', side()), ('F', end(False)), ('R', end(True)), ('T', top())))
    i = s.index('<!--end drawings-->')
    s = s[:i] + f'<!--H:{KEY}-->' + block + f'<!--end H:{KEY}-->\n' + s[i:]
    s = re.sub(r'/\*H:' + KEY + r'\*/.*?/\*end H:' + KEY + r'\*/\n', '', s, flags=re.S)
    i = s.index('/*end craft*/')
    s = s[:i] + f'/*H:{KEY}*/' + entry() + f'/*end H:{KEY}*/\n' + s[i:]
    s = re.sub(r'  /\*G:' + KEY + r'\*/.*?/\*end G:' + KEY + r'\*/\n', '', s, flags=re.S)
    i = s.index('  /*end gloss*/')
    s = s[:i] + f'  /*G:{KEY}*/\n' + '\n'.join(gloss_line(t) for t in TERMS) + f'\n  /*end G:{KEY}*/\n' + s[i:]
    m = re.search(r'const LEN = \{(.*?)\};', s)
    items = [x.strip() for x in m.group(1).split('],') if x.strip()]
    items = [x if x.endswith(']') else x + ']' for x in items if not x.startswith(KEY + ':')]
    items.append(f'{KEY}: [36]')
    s = s[:m.start()] + 'const LEN = { ' + ', '.join(items) + ' };' + s[m.end():]
    open(P, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    import turboprop
    turboprop.PARTS, turboprop.VIEWS, turboprop.TERMS = PARTS, VIEWS, TERMS
    bad = turboprop.check()
    install()
    print(f'{KEY} written: {len(PARTS)} parts, {sum(1 for p in PARTS if p[3])} on the side view, '
          + ', '.join(f'{len(r)} {v}' for v, r in VIEWS.items()) + f', {len(TERMS)} glossary terms' + (f'; {bad} problems' if bad else ''))
