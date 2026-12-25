"""Wide-body airliner (SHIPS entry 'widebody', group 'airliner'): side, top, front and rear views, its parts, and
the glossary terms it adds.

    python3 tools/drawings/widebody.py

Writes the four drawings (<sc-if value="{{is.widebody}}"> and widebodyF, R, T) before <!--end drawings-->, the
SHIPS entry before /*end craft*/, its glossary terms before /*end gloss*/ and its length in LEN, all between
markers, so running it again replaces them. The drawing helpers and colours come from narrowbody.py.

A generic long-haul twin with two aisles, drawn for this site: no livery, no logos, not traced from any
drawing. Side view: nose to the right, 13.5 units to the metre. Top view: 5 units to the metre, centred, with
the numbers on leader lines. Front and rear views: 14 units to the metre.
Where a part is the same as on the narrow-body, its text is the same word for word, so it shares the translation.
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrowbody as nb  # noqa: E402
from narrowbody import (f, path, poly, rect, circ, text, light, badge, sides, gloss_line,  # noqa: E402
                        N, INK, GREY, LG, DARK, SKIN, SKIN2, WING, SURF, SURF2, NAC, LIP, FIN, FIN2,
                        RED, GREEN, WHITE, ORANGE, CONCRETE, DASH)

P = nb.P
KEY = 'widebody'
CREAM = '#E2B13C'


# ====================================================================== side view
FUS = ('M58 216 C80 206 140 194 200 194 L850 194 C898 194 928 204 944 220 C955 232 957 250 947 260 '
       'C934 272 912 275 890 275 L345 275 C262 273 150 238 58 226 Z')
DOORS = (852, 720, 410, 228)


def container(x, y, w, h):
    """A cargo container (ULD) seen from the side: the lower corner is cut off to follow the curved floor."""
    return poly([(x, y), (x + w, y), (x + w, y + h), (x + 7, y + h), (x, y + h - 7)], CREAM, GREY, .9, f' fill-opacity=".22" {DASH}')


def side():
    k = KEY
    o = ['<svg viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">', nb.sky(k, 310),
         '<path class="sk-bg" d="M190 326 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         '<ellipse class="sk-bg" cx="510" cy="312" rx="440" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop>'
         f'<stop offset="1" stop-color="{SKIN2}"></stop></linearGradient><clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # fin and rudder, behind the fuselage
    o += [poly([(262, 196), (132, 72), (96, 72), (108, 208)], FIN, N, 1.4),
          poly([(122, 73), (96, 72), (108, 208), (136, 205)], FIN2, N, 1),
          '<path d="M150 88 L238 176" stroke="#FFFFFF" stroke-opacity=".12" stroke-width="6"></path>']
    # fuselage, radome, flight deck windows, cabin windows and doors
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          path('M932 206 Q917 240 932 272 L975 272 L975 206 Z', '#D9DEE1', GREY, .9),
          poly([(880, 207), (902, 208), (904, 217), (880, 216)], INK, N, .8), poly([(907, 209), (920, 213), (924, 221), (909, 219)], INK, N, .8),
          '<path d="M62 238 L962 238" stroke="#C9D3DA" stroke-width="1"></path>']
    for x in range(246, 836, 11):
        if any(abs(x - d) < 16 for d in DOORS):
            continue
        o.append(rect(x, 210, 4.5, 8, INK, 'none', 0, 2))
    for d in DOORS:
        o += [rect(d - 8, 203, 16, 30, 'none', N, 1.2, 4), rect(d - 3, 208, 6, 7, INK, 'none', 0, 2)]
    o.append('</g>')
    # inside the fuselage, dashed: crew rest, avionics bay, holds with their containers, bulkhead, recorders, APU
    o += [rect(790, 197, 46, 9, 'none', GREY, 1.1, 2, ' ' + DASH),
          rect(880, 238, 40, 26, 'none', GREY, 1.2, 3, ' ' + DASH),
          rect(640, 242, 190, 30, 'none', GREY, 1.2, 4, ' ' + DASH),
          rect(300, 242, 120, 28, 'none', GREY, 1.2, 4, ' ' + DASH),
          rect(250, 244, 46, 24, 'none', GREY, 1.2, 4, ' ' + DASH)]
    o += [container(646 + i * 36, 246, 30, 22) for i in range(5)] + [container(306 + i * 37, 246, 30, 20) for i in range(3)]
    o += [rect(256 + i * 13, 258, 10, 7, '#B9C3C9', GREY, .7, 2) for i in range(3)]
    o += [path('M198 196 Q184 222 194 248', 'none', GREY, 1.6, ' ' + DASH),
          rect(168, 232, 20, 9, ORANGE, GREY, 1.1, 2, ' fill-opacity=".55" ' + DASH),
          rect(60, 216, 30, 8, 'none', GREY, 1.1, 2, ' ' + DASH),
          rect(53, 216, 6, 10, DARK, N, .8, 1.5)]
    # horizontal stabiliser (near side), seen edge-on
    o.append(poly([(205, 222), (120, 212), (88, 213), (124, 228)], WING, N, 1))
    # wing-to-body fairing with the stowed ram air turbine (dashed), main gear on its bogie
    o += [path('M420 270 Q440 288 480 289 L600 289 Q636 288 652 270 Z', '#E2E6E3', N, 1.2),
          circ(436, 279, 6, 'none', GREY, 1.1, ' ' + DASH), path('M430 279 L442 279 M436 273 L436 285', 'none', GREY, 1.1, ' ' + DASH),
          rect(461, 280, 6, 16, GREY, N, .8), rect(444, 294, 40, 4, GREY, N, .8),
          circ(452, 300, 10, DARK, N, 1), circ(452, 300, 4, LG, N, .7), circ(478, 300, 10, DARK, N, 1), circ(478, 300, 4, LG, N, .7)]
    # near wing with its raked tip
    o += [poly([(612, 268), (360, 229), (326, 226), (452, 274)], WING, N, 1.3),
          '<path d="M606 267 L366 230" stroke="#FFFFFF" stroke-opacity=".6" stroke-width="1.4"></path>',
          light(330, 226, GREEN, 2.6)]
    # pylon, engine and its exhaust
    o += [poly([(598, 260), (574, 250), (518, 252), (536, 262)], '#B9C3C9', N, 1.1),
          path('M600 256 C606 268 606 290 600 302 L548 300 C524 298 512 294 504 290 L504 266 C512 262 524 258 548 256 Z', NAC, N, 1.4),
          path('M548 256.5 L548 300', 'none', GREY, 1), path('M520 260 L520 296', 'none', GREY, .8),
          f'<ellipse cx="600" cy="279" rx="5" ry="23" fill="{LIP}" stroke="{N}" stroke-width="1.2"></ellipse>',
          poly([(504, 270), (486, 274), (486, 286), (504, 290)], LIP, N, 1), poly([(486, 276), (470, 280), (486, 284)], GREY, N, .8)]
    # nose gear, beacons, antennas, pitot tubes
    o += [rect(866, 272, 6, 22, GREY, N, .8), path('M869 280 L879 288', 'none', GREY, 2),
          circ(869, 301, 9, DARK, N, 1), circ(869, 301, 3.5, LG, N, .8),
          light(520, 194, RED, 3), light(628, 286, RED, 2.6),
          poly([(632, 194), (640, 178), (646, 178), (642, 194)], GREY, N, .8), poly([(756, 194), (761, 184), (765, 184), (763, 194)], GREY, N, .8),
          poly([(786, 275), (791, 284), (795, 284), (793, 275)], GREY, N, .8),
          path('M918 236 L934 238 M917 242 L932 245', 'none', N, 1.6),
          text(16, 330, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view
CY = 170


def LE(d):
    return 540 - (d - 15) * 0.625 if d <= 130 else 468.1 - (d - 130) * 1.2


def TE(d):
    if d <= 55:
        return 480 - (d - 15) * 0.15
    return 474 - (d - 55) * 0.42 if d <= 130 else 442.5 - (d - 130) * 0.18


def Y(d, side):
    return CY - d if side < 0 else CY + d


def strip(d0, d1, edge, off0, off1, side, steps=6):
    ds = [d0 + (d1 - d0) * i / steps for i in range(steps + 1)]
    return [(edge(d) + off0, Y(d, side)) for d in ds] + [(edge(d) + off1, Y(d, side)) for d in reversed(ds)]


def wing_pts(side):
    return ([(LE(15), Y(15, side)), (LE(130), Y(130, side)), (LE(155), Y(155, side)), (TE(130), Y(130, side)), (TE(55), Y(55, side)),
             (TE(15), Y(15, side))])


def stab_pts(side):
    return [(384, Y(8, side)), (356, Y(50, side)), (346, Y(50, side)), (352, Y(8, side))]


TOPFUS = 'M665 170 C665 160 657 155 640 155 L375 155 C360 155 345 163 335 167 L335 173 C345 177 360 185 375 185 L640 185 C657 185 665 180 665 170 Z'


def top():
    o = ['<svg class="sk-turn" viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">',
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
         '<path class="sk-bg" d="' + ''.join(f'M{x} 0 V340 ' for x in range(50, 1000, 100)) + ''.join(f'M0 {y} H1000 ' for y in (20, 120, 220, 320))
         + '" stroke="#B3BBBE" stroke-width="1.2"></path>',
         '<path class="sk-bg" d="M0 170 H1000" stroke="#E2B13C" stroke-width="3"></path>']
    sh = ''.join(poly(wing_pts(s), '#000', 'none', 0) + poly(stab_pts(s), '#000', 'none', 0) for s in (-1, 1)) + path(TOPFUS, '#000', 'none', 0)
    o.append(f'<g class="sk-bg" transform="translate(12 14)" opacity=".13">{sh}</g>')
    for s in (-1, 1):
        o += [poly(stab_pts(s), WING, N, 1.2), poly([(357, Y(8, s)), (350, Y(48, s)), (346, Y(50, s)), (352, Y(8, s))], SURF, N, .9)]
    for s in (-1, 1):
        o.append(poly(wing_pts(s), WING, N, 1.4))
        o += [poly(strip(22, 42, LE, 0, -4, s, 3), SURF, N, .8), poly(strip(58, 128, LE, 0, -4, s), SURF, N, .8)]
        o += [poly(strip(15, 55, TE, 0, 8, s, 3), SURF, N, .8), poly(strip(60, 105, TE, 0, 7, s, 4), SURF, N, .8),
              poly(strip(108, 128, TE, 0, 6, s, 3), SURF2, N, .8)]
        for d0, d1 in ((28, 38), (40, 50), (62, 72), (74, 84), (86, 96)):
            o.append(poly(strip(d0, d1, TE, 9, 15, s, 2), '#B9C3C9', N, .7))
    # fuel tanks, drawn on the right wing only (dashed: inside the wing)
    ds = [15 + i * 105 / 8 for i in range(9)]
    tank = [(LE(d) - 5, Y(d, 1)) for d in ds] + [(TE(d) + 17, Y(d, 1)) for d in reversed(ds)]
    o.append(poly(tank, CREAM, GREY, 1.2, f' fill-opacity=".25" {DASH}'))
    # engines: the part ahead of the wing is seen, the rest is under the wing (dashed)
    for s in (-1, 1):
        y0, y1 = Y(58.5, s), Y(41.5, s)
        top_, bot = min(y0, y1), max(y0, y1)
        o += [rect(500, top_, 35, 17, 'none', GREY, 1.1, 5, ' ' + DASH),
              path(f'M{f(LE(58.5))} {f(y0)} L530 {f(y0)} Q535 {f(y0)} 535 {f(y0 - s * 5)} L535 {f(y1 + s * 5)} Q535 {f(y1)} 530 {f(y1)} L{f(LE(41.5))} {f(y1)} Z', NAC, N, 1.2),
              path(f'M532.5 {f(top_ + 2)} L532.5 {f(bot - 2)}', 'none', LIP, 2.2)]
    # fuselage, fin, windows, lights
    o += [path(TOPFUS, SKIN, N, 1.5), '<path d="M385 170 H635" stroke="#E3E7E9" stroke-width="12" stroke-linecap="round"></path>',
          path('M386 170 Q362 165 338 168 L338 172 Q362 175 386 170 Z', FIN, N, 1), path('M350 167 L350 173', 'none', '#7F98A8', 1),
          path('M646 159 Q656 161 660 166 L654 167 Q650 163 644 162 Z', INK, 'none', 0), path('M646 181 Q656 179 660 174 L654 173 Q650 177 644 178 Z', INK, 'none', 0),
          light(560, 170, RED, 2.8), light(LE(155) + 1, Y(155, -1) + 1, RED), light(LE(155) + 1, Y(155, 1) - 1, GREEN), light(335, 170, WHITE, 2.6),
          f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(706, 26, 4, RED, "none", 0)}<text x="716" y="30">LEFT</text>'
          f'{circ(706, 316, 4, GREEN, "none", 0)}<text x="716" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views
def wing_y(x):
    """Upper and lower surface of the wing at x (viewer's coordinates), dihedral included."""
    dx = abs(x - 500) - 38
    return 256 - dx / 386 * 37, 270 - dx / 386 * 47


def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = ['<svg class="sk-turn" viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">', nb.sky(k, 314),
         '<path class="sk-bg" d="M497 318 V340 M503 318 V340" stroke="#F3F0E8" stroke-width="2"></path>']
    o.append(poly([(496, 198), (498.5, 68), (501.5, 68), (504, 198)], FIN2 if rear else FIN, N, 1.1))
    for s in (-1, 1):
        o.append(poly([(500, 226), (500 + s * 140, 214), (500 + s * 140, 219), (500, 234)], WING, N, 1))
        if rear:
            o.append(poly([(500 + s * 46, 228), (500 + s * 140, 217), (500 + s * 140, 219), (500 + s * 46, 232.5)], SURF, N, .7))
    # wings with raked tips (no winglets)
    for s in (-1, 1):
        o.append(poly([(500 + s * 38, 256), (500 + s * 424, 219), (500 + s * 436, 219.5), (500 + s * 424, 223), (500 + s * 38, 270)], WING, N, 1.3))
        if rear:
            for xa, xb, c in ((45, 250, SURF), (270, 360, SURF2)):
                a, b = 500 + s * xa, 500 + s * xb
                la, lb = wing_y(a)[1], wing_y(b)[1]
                o.append(poly([(a, la - 6), (b, lb - 4), (b, lb), (a, la)], c, N, .8))
            for xc in (120, 190, 240):
                cx = 500 + s * xc
                o.append(f'<ellipse cx="{f(cx)}" cy="{f(wing_y(cx)[1] + 5)}" rx="4.5" ry="8" fill="{WING}" stroke="{N}" stroke-width=".9"></ellipse>')
    # pylons and engines
    for cx in (360, 640):
        o += [rect(cx - 6, 252, 12, 9, '#B9C3C9', N, 1), circ(cx, 283, 24, NAC, N, 1.5)]
        if rear:
            o += [circ(cx, 283, 17.5, GREY, N, 1), circ(cx, 283, 10, LIP, N, 1), circ(cx, 283, 7.5, DARK, N, .8), circ(cx, 283, 4, '#B9C3C9', N, .8)]
        else:
            blades = ''.join(f'<path d="M{f(cx + 5.5 * math.cos(a))} {f(283 + 5.5 * math.sin(a))} Q{f(cx + 13 * math.cos(a + .12))} {f(283 + 13 * math.sin(a + .12))} '
                             f'{f(cx + 18 * math.cos(a + .32))} {f(283 + 18 * math.sin(a + .32))}" stroke="#9FB0BA" stroke-width="2.8" fill="none" stroke-linecap="round"></path>'
                             for a in (i * math.pi / 11 for i in range(22)))
            o += [circ(cx, 283, 20, LIP, N, 1), circ(cx, 283, 18.5, DARK, N, .8),
                  f'<g class="sk-prop" style="transform-origin: {cx}px 283px">{blades}{circ(cx, 283, 5.5, "#E2E6E3", N, .8)}'
                  f'<path d="M{cx - 3} 283 a3 3 0 0 1 6 0" fill="none" stroke="{DARK}" stroke-width="1.2"></path></g>']
    # belly fairing, fuselage and its details
    o += [f'<ellipse cx="500" cy="276" rx="60" ry="12" fill="#E2E6E3" stroke="{N}" stroke-width="1.2"></ellipse>',
          circ(500, 236, 42, '#EEF0EE' if rear else SKIN, N, 1.6)]
    if rear:
        o += [circ(500, 222, 28, '#E4E8EA', '#B9C3C9', 1), circ(500, 219, 16, '#D5DBDF', '#AEBBC3', 1), circ(500, 216, 6, DARK, N, 1),
              light(500, 229, WHITE, 2.4)]
    else:
        o += [f'<ellipse cx="500" cy="252" rx="26" ry="22" fill="#D9DEE1" stroke="{GREY}" stroke-width=".9"></ellipse>',
              poly([(484, 214), (498, 214), (498, 224), (482, 225)], INK, N, .8), poly([(502, 214), (516, 214), (518, 225), (502, 224)], INK, N, .8),
              poly([(470, 217), (481, 215), (480, 225), (466, 227)], INK, N, .8), poly([(519, 215), (530, 217), (534, 227), (520, 225)], INK, N, .8),
              path('M460 246 L452 247 M540 246 L548 247', 'none', N, 1.6)]
    # landing gear: the nose gear and two bogies, each showing a pair of wide tyres
    o += [rect(497, 278, 6, 14, GREY, N, .8), rect(489, 292, 8, 22, DARK, N, .8, 3), rect(503, 292, 8, 22, DARK, N, .8, 3)]
    for gx in (423, 577):
        o += [rect(gx - 3, wing_y(gx)[1] - 2, 6, 292 - wing_y(gx)[1], GREY, N, .8), rect(gx - 15, 290, 11, 24, DARK, N, .8, 3), rect(gx + 4, 290, 11, 24, DARK, N, .8, 3)]
    # beacons and navigation lights: red on the left wingtip, green on the right
    o += [light(500, 193, RED, 2.8), light(500, 288, RED, 2.6),
          light(66, 220, RED if rear else GREEN), light(934, 220, GREEN if rear else RED),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
NBT = {n: p for n, _, p, _ in nb.PARTS}   # narrow-body texts, reused word for word where they fit
PARTS = [
    (1, 'Radome', NBT[1], (918, 210, 38, 58, (943, 240), None)),
    (2, 'Flight deck', NBT[2], (870, 200, 60, 22, (898, 212), None)),
    (3, 'Pitot tubes', NBT[3], (912, 232, 26, 16, (930, 170), (924, 239))),
    (4, 'Avionics bay', NBT[4], (880, 238, 40, 26, (900, 251), None)),
    (5, 'Nose landing gear', NBT[5], (856, 268, 26, 42, (869, 288), None)),
    (6, 'Forward passenger door', NBT[6], (842, 200, 20, 36, (852, 226), None)),
    (7, 'Crew rest compartment', 'A small room with bunks above the ceiling, behind the flight deck, reached through a locked door and a narrow stair. On flights of 12 hours or more the pilots take turns to sleep there; the cabin crew have their own bunks further back.',
     (788, 195, 50, 13, (813, 201), None)),
    (8, 'Passenger cabin', 'Seats for about 250 to 400 passengers, usually nine or ten in a row with two aisles. The two aisles are what make this a wide-body airliner, and they let the crew serve and the passengers get out faster.',
     (246, 206, 590, 16, (650, 214), None)),
    (9, 'Passenger doors', 'Four doors on each side, spread along the cabin, so that everyone can get out within 90 seconds in an emergency, the test every airliner has to pass. Each has an escape slide; here the slides are long, because the doorsill is about 5 m above the ground.',
     (710, 200, 20, 36, (720, 226), None)),
    (10, 'Rear passenger door', NBT[10], (218, 200, 20, 36, (228, 226), None)),
    (11, 'Forward cargo hold', 'The lower deck ahead of the wing, wide enough for two rows of standard containers side by side. Bags, mail and freight are packed into them in the terminal and rolled in on rollers through a big door on the right side.',
     (640, 242, 190, 30, (735, 258), None)),
    (12, 'Aft cargo hold', NBT[12], (300, 242, 120, 28, (372, 258), None)),
    (13, 'Bulk cargo hold', 'A small hold at the very back of the lower deck for loose items that do not fit in a container: late bags, pushchairs, animals in their boxes. It is heated and loaded by hand.',
     (248, 244, 48, 24, (272, 256), None)),
    (14, 'Fuselage', 'The long tube that is the body of the aircraft, about 6 m across. On the newest wide-bodies much of it is made of composite, carbon fibre set in resin, which is lighter than aluminium and does not corrode. In flight it is pressurised, like a balloon.',
     (480, 224, 100, 14, (530, 231), None)),
    (15, 'Wing', 'A long, slender wing that holds well over 100 tonnes of fuel. It is swept back for fast cruising, and it is flexible: in flight the tips bend up by several metres, which is normal and planned for.',
     (390, 236, 90, 30, (430, 252), None)),
    (16, 'Raked wingtip', 'Instead of turning up like a winglet, the end of the wing sweeps back more steeply. It also weakens the wingtip vortex, and on long flights, where most of the time is spent cruising, it saves fuel.',
     (322, 220, 46, 16, (345, 229), None)),
    (17, 'Engine (turbofan)', 'One of the largest jet engines in service: its fan alone is about 3 m across, almost as wide as the fuselage of a small airliner. Most of its air flows round the core, which makes it quiet and thrifty enough for flights of 15 hours.',
     (548, 256, 52, 46, (574, 279), None)),
    (18, 'Engine pylon', NBT[17], (518, 246, 80, 14, (585, 236), (560, 253))),
    (19, 'Thrust reverser', NBT[18], (506, 260, 42, 40, (527, 280), None)),
    (20, 'Exhaust nozzle', NBT[19], (468, 268, 36, 24, (478, 248), (486, 280))),
    (21, 'Main landing gear', 'Two legs, each ending in a bogie with four wheels in two pairs. Eight main wheels spread a weight of more than 250 tonnes, so the runway is not damaged; after take-off each leg folds sideways into the belly.',
     (440, 278, 50, 32, (466, 298), None)),
    (22, 'Wing-to-body fairing', NBT[21], (606, 272, 46, 18, (628, 281), None)),
    (23, 'Ram air turbine (RAT)', 'A small propeller hidden in the belly. If every engine and the APU stop, it drops out into the airflow, and the air spinning it makes enough power for the flight controls and the main instruments.',
     (426, 268, 22, 20, (405, 300), (436, 279))),
    (24, 'Leading-edge slats', NBT[22], None),
    (25, 'Flaps', NBT[23], None),
    (26, 'Ailerons', NBT[24], None),
    (27, 'Spoilers', NBT[25], None),
    (28, 'Fuel tanks', NBT[26], None),
    (29, 'Horizontal stabiliser', NBT[27], (100, 211, 100, 16, (130, 219), None)),
    (30, 'Elevators', NBT[28], None),
    (31, 'Vertical stabiliser (fin)', NBT[29], (150, 100, 70, 80, (185, 145), None)),
    (32, 'Rudder', NBT[30], (98, 76, 30, 120, (112, 130), None)),
    (33, 'Auxiliary power unit (APU)', NBT[31], (52, 212, 42, 16, (76, 220), None)),
    (34, 'Aft pressure bulkhead', NBT[32], (186, 196, 20, 52, (196, 208), None)),
    (35, 'Flight recorders', NBT[33], (166, 230, 24, 13, (174, 236), None)),
    (36, 'Anti-collision beacons', NBT[34], (510, 184, 20, 16, (520, 150), (520, 194))),
    (37, 'Navigation lights', NBT[35], None),
    (38, 'Antennas', NBT[36], (630, 176, 20, 20, (640, 150), (640, 186))),
]
DESC = {n: p for n, _, p, _ in PARTS}
NBV = {v: {r[0]: r[7] for r in rows} for v, rows in nb.VIEWS.items()}   # narrow-body texts for each view

TOP = [
    (2, 640, 157, 26, 26, (740, 150), (652, 168), None),
    (14, 570, 160, 60, 20, (600, 170), None, None),
    (36, 552, 162, 16, 16, (630, 140), (560, 170), None),
    (15, 482, 124, 36, 14, (630, 104), (500, 131), None),
    (17, 500, 111, 35, 18, (700, 74), (528, 120), None),
    (24, 484, 72, 16, 18, (630, 40), (490, 80), None),
    (16, 436, 13, 34, 28, (400, 20), (450, 24), None),
    (26, 448, 42, 16, 22, (400, 58), (455, 52), None),
    (27, 468, 76, 14, 22, (405, 96), (474, 87), None),
    (25, 474, 118, 14, 34, (410, 134), (481, 135), None),
    (29, 350, 124, 28, 30, (320, 110), (362, 138), None),
    (31, 340, 166, 46, 8, (300, 170), (360, 170), None),
    (30, 346, 186, 12, 30, (320, 240), (352, 200), NBV['top'][28]),
    (28, 476, 196, 44, 84, (625, 255), (495, 230), None),
    (37, 430, 316, 20, 16, (560, 322), (440, 324), NBV['top'][35]),
]
FRONT = [
    (31, 490, 70, 20, 120, (500, 130), None, None),
    (2, 466, 210, 68, 18, (500, 219), None, None),
    (1, 476, 232, 48, 40, (500, 256), None, None),
    (14, 526, 228, 16, 40, (534, 250), None, 'Seen from the front, the fuselage is round and about 6 m wide: room for nine or ten seats and two aisles on the main deck, and two rows of cargo containers on the lower deck.'),
    (5, 486, 278, 28, 36, (500, 300), None, None),
    (15, 150, 226, 200, 24, (250, 240), None, NBV['front'][14]),
    (16, 900, 212, 36, 14, (930, 190), (928, 220), None),
    (37, 56, 212, 22, 16, (100, 186), (66, 220), NBV['front'][35]),
    (17, 614, 258, 52, 50, (640, 283), None, NBV['front'][16]),
    (18, 348, 250, 24, 12, (362, 226), (360, 256), None),
    (21, 560, 264, 34, 50, (577, 298), None, None),
    (29, 548, 210, 96, 16, (600, 219), None, None),
    (36, 490, 186, 20, 12, (440, 160), (500, 193), None),
]
REAR = [
    (32, 490, 70, 20, 120, (500, 130), None, NBV['rear'][30]),
    (33, 484, 204, 32, 30, (500, 216), None, None),
    (14, 526, 228, 16, 40, (534, 252), None, NBV['rear'][13]),
    (29, 356, 210, 96, 16, (400, 219), None, None),
    (30, 548, 210, 96, 16, (600, 219), None, NBV['rear'][28]),
    (25, 250, 238, 200, 22, (340, 251), None, NBV['rear'][23]),
    (26, 140, 220, 90, 20, (185, 230), None, NBV['rear'][24]),
    (20, 614, 258, 52, 50, (640, 283), None, NBV['rear'][19]),
    (21, 406, 264, 34, 50, (423, 298), None, None),
    (16, 900, 212, 36, 14, (930, 190), (928, 220), None),
    (36, 490, 182, 20, 14, (440, 160), (500, 193), None),
    (37, 56, 212, 22, 16, (100, 186), (66, 220), NBV['rear'][35]),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('wide-body', 'Airframe', 'Wide-body', 'An airliner with two aisles in the cabin and seven to ten seats in a row. Its fuselage is about 5 to 6.5 m across, with room for cargo containers side by side under the floor.', [KEY, 'front', 14], ['wide-body', 'wide-bodies', 'two aisles']),
    ('composite', 'Airframe', 'Composite', 'Carbon fibres set in a hard resin. For the same strength it is lighter than aluminium and does not corrode, so the newest airliners build much of the fuselage and wings from it.', [KEY, 'side', 14], ['composite', 'carbon fibre']),
    ('raked-wingtip', 'Wings and controls', 'Raked wingtip', 'A wingtip that sweeps back more steeply than the rest of the wing instead of turning up. Like a winglet it weakens the wingtip vortex; it suits long flights, where the wing spends most of its time cruising.', [KEY, 'top', 16], ['raked']),
    ('bogie', 'Systems', 'Bogie', 'A frame at the bottom of a landing gear leg that carries four or six wheels in pairs. Spreading the weight over many tyres keeps a heavy aircraft from damaging the runway.', [KEY, 'side', 21], ['bogie', 'bogies']),
    ('rat', 'Systems', 'Ram air turbine', 'A small propeller that swings out into the airflow if all the engines and the APU stop. The passing air turns it, and it makes enough electric and hydraulic power to keep the aircraft under control.', [KEY, 'side', 23], ['ram air turbine']),
    ('crew-rest', 'Systems', 'Crew rest', 'Bunks hidden above the ceiling or under the floor, where the pilots and the cabin crew sleep in turns on long flights.', [KEY, 'side', 7], ['crew rest', 'bunks']),
    ('fly-by-wire', 'Systems', 'Fly-by-wire', 'Control through computers: the pilot\'s stick or yoke sends electrical signals to flight computers, which move the control surfaces and keep the aircraft within safe limits.', [KEY, 'side', 2], ['fly-by-wire']),
    ('uld', 'Airport and safety', 'ULD', 'Unit load device: a standard container or pallet shaped to fit the curved lower deck. Bags and freight are packed into them in the terminal, so loading the aircraft takes minutes.', [KEY, 'side', 11], ['ULD', 'standard containers', 'cargo containers']),
    ('etops', 'Airport and safety', 'ETOPS', 'Rules that let twin-engine airliners fly long routes far from any airport, over oceans or deserts, as long as they stay within a set flying time, such as three hours, of an airport where they could land on one engine.', None, ['ETOPS']),
    ('long-haul', 'Size and speed', 'Long-haul', 'A flight of more than about six hours, often across an ocean. Wide-bodies fly most long-haul routes; short flights of an hour or two use narrow-bodies.', [KEY, 'side', 8], ['long-haul']),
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
    facts = [['Length', 'about 57 to 74 m'], ['Wingspan', 'about 60 to 65 m'], ['Height', 'about 17 to 19 m'], ['Passengers', 'about 250 to 400'],
             ['Engines', 'two large turbofans'], ['Cruise speed', 'about 900 km/h (Mach 0.85)'], ['Range', 'about 12,000 to 15,000 km'],
             ['MTOW', 'about 220 to 350 t'], ['Examples', 'Airbus A350, Boeing 787, Boeing 777']]
    js = lambda v: json.dumps(v, ensure_ascii=False)
    return (f"{{ id: '{KEY}', /*views*/views: {json.dumps(views, ensure_ascii=False, separators=(',', ':'))},/*end*/ group: 'airliner', "
            f"label: {js('Wide-body airliner')}, title: {js('Wide-body airliner')}, kicker: {js('Airliners')},\n"
            f"  intro: {js('The long-haul airliner: a big twin-engine jet with two aisles in the cabin. It carries about 250 to 400 passengers, their bags and many tonnes of freight non-stop across oceans, on flights of up to about 17 hours.')},\n"
            f"  facts: {js(facts)},\n"
            f"  list: {js([x[1] for x in PARTS])},\n"
            "  spots: [\n" + ',\n'.join('  ' + js(z) for z in spots) + '] },')


def check():
    bad = 0
    names = {n for n, *_ in PARTS}
    views = {'side': [(n, *sp[:4], sp[4], sp[5]) for n, _, _, sp in PARTS if sp]}
    for v, rows in VIEWS.items():
        views[v] = [(n, x, y, w, h, b, to) for n, x, y, w, h, b, to, _ in rows]
    for v, rows in views.items():
        gap = 34 if v == 'top' else 30
        for i, a in enumerate(rows):
            for b in rows[i + 1:]:
                d = math.hypot(a[5][0] - b[5][0], a[5][1] - b[5][1])
                if d < gap:
                    print(f'{v}: balloons too close', a[0], b[0], round(d)); bad += 1
            n, x, y, w, h, b, to = a
            if n not in names:
                print(f'{v}: unknown part', n); bad += 1
            if not to and not (x <= b[0] <= x + w and y <= b[1] <= y + h):
                print(f'{v}: balloon outside its part', n); bad += 1
            if to and not (x - 2 <= to[0] <= x + w + 2 and y - 2 <= to[1] <= y + h + 2):
                print(f'{v}: leader does not end on its part', n); bad += 1
            if not (13 <= b[0] <= 987 and 13 <= b[1] <= 327):
                print(f'{v}: balloon off the drawing', n); bad += 1
        ns = [r[0] for r in rows]
        if len(ns) != len(set(ns)):
            print(f'{v}: a part twice'); bad += 1
    for n in names - {r[0] for rows in views.values() for r in rows}:
        print('part on no drawing', n); bad += 1
    have = {t[0] for t in nb.TERMS}
    for t in TERMS:
        if t[0] in have:
            print('glossary id already used by the narrow-body', t[0]); bad += 1
        if t[4] and not any(r[0] == t[4][2] for r in views[t[4][1]]):
            print('glossary term points at a part not on that view', t[0], t[4]); bad += 1
    return bad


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
    items.append(f'{KEY}: [66]')
    s = s[:m.start()] + 'const LEN = { ' + ', '.join(items) + ' };' + s[m.end():]
    open(P, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    bad = check()
    install()
    print(f'{KEY} written: {len(PARTS)} parts, {sum(1 for p in PARTS if p[3])} on the side view, '
          + ', '.join(f'{len(r)} {v}' for v, r in VIEWS.items()) + f', {len(TERMS)} glossary terms' + (f'; {bad} problems' if bad else ''))
