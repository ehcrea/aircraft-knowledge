"""Double-deck airliner (SHIPS entry 'jumbo', group 'airliner'): side, top, front and rear views, its parts, and the
glossary terms it adds.

    python3 tools/drawings/jumbo.py

Writes the four drawings (<sc-if value="{{is.jumbo}}"> and jumboF, R, T) before <!--end drawings-->, the SHIPS
entry before /*end craft*/, its glossary terms before /*end gloss*/ and its length in LEN, all between markers, so
running it again replaces them. The drawing helpers and colours come from narrowbody.py.

A generic four-engine airliner with two full-length passenger decks, drawn for this site: no livery, no logos, not
traced from any drawing. Side view: nose to the right, 12.5 units to the metre. Top view: 4 units to the metre,
centred. Front and rear views: 11 units to the metre.
Where a part is the same as on the narrow-body or the wide-body, its text is the same word for word, so it shares
the translation.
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
KEY = 'jumbo'
CREAM = '#E2B13C'


# ====================================================================== side view
FUS = ('M58 212 C80 196 140 172 214 170 L838 170 C896 170 932 190 946 216 C956 238 954 256 942 266 '
       'C926 277 902 280 880 280 L345 280 C262 278 150 238 58 224 Z')
MAIN_DOORS = (856, 742, 560, 410, 236)
UPPER_DOORS = (800, 560, 330)


def engine(dx, dy):
    """The wide-body's engine, moved: pylon, nacelle with its fan cowl line, inlet lip and the core exhaust."""
    return (f'<g transform="translate({dx} {dy})">'
            + poly([(598, 260), (574, 248), (518, 250), (536, 262)], '#B9C3C9', N, 1.1)
            + path('M600 256 C606 268 606 290 600 302 L548 300 C524 298 512 294 504 290 L504 266 C512 262 524 258 548 256 Z', NAC, N, 1.4)
            + path('M548 256.5 L548 300', 'none', GREY, 1) + path('M520 260 L520 296', 'none', GREY, .8)
            + f'<ellipse cx="600" cy="279" rx="5" ry="23" fill="{LIP}" stroke="{N}" stroke-width="1.2"></ellipse>'
            + poly([(504, 270), (486, 274), (486, 286), (504, 290)], LIP, N, 1) + poly([(486, 276), (470, 280), (486, 284)], GREY, N, .8) + '</g>')


def bogie(cx, y=304):
    """A main gear leg with a six-wheel bogie, three wheels seen from the side."""
    return (rect(cx - 3, 280, 6, y - 288, GREY, N, .8) + rect(cx - 28, y - 9, 56, 4, GREY, N, .8)
            + ''.join(circ(cx + d, y, 10, DARK, N, 1) + circ(cx + d, y, 4, LG, N, .7) for d in (-22, 0, 22)))


def side():
    k = KEY
    o = ['<svg viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">', nb.sky(k, 316),
         '<path class="sk-bg" d="M190 330 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         '<ellipse class="sk-bg" cx="510" cy="318" rx="450" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop>'
         f'<stop offset="1" stop-color="{SKIN2}"></stop></linearGradient><clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # fin and rudder, behind the fuselage
    o += [poly([(264, 172), (134, 36), (98, 36), (108, 202)], FIN, N, 1.4),
          poly([(124, 37), (98, 36), (108, 202), (138, 199)], FIN2, N, 1),
          '<path d="M152 54 L240 150" stroke="#FFFFFF" stroke-opacity=".12" stroke-width="6"></path>']
    # fuselage, radome, flight deck windows, the two rows of cabin windows and their doors
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          path('M934 202 Q918 238 934 276 L975 276 L975 202 Z', '#D9DEE1', GREY, .9),
          poly([(884, 200), (906, 202), (908, 211), (884, 210)], INK, N, .8), poly([(911, 203), (924, 207), (928, 215), (913, 213)], INK, N, .8),
          '<path d="M62 242 L962 242" stroke="#C9D3DA" stroke-width="1"></path>', '<path d="M120 206 L900 206" stroke="#E3E7E9" stroke-width="1.4"></path>']
    for x in range(232, 846, 11):
        if not any(abs(x - d) < 16 for d in MAIN_DOORS):
            o.append(rect(x, 216, 4.5, 8, INK, 'none', 0, 2))
    for x in range(300, 830, 11):
        if not any(abs(x - d) < 16 for d in UPPER_DOORS):
            o.append(rect(x, 182, 4.5, 8, INK, 'none', 0, 2))
    for d in MAIN_DOORS:
        o += [rect(d - 8, 210, 16, 28, 'none', N, 1.2, 4), rect(d - 3, 214, 6, 7, INK, 'none', 0, 2)]
    for d in UPPER_DOORS:
        o += [rect(d - 8, 176, 16, 26, 'none', N, 1.2, 4), rect(d - 3, 180, 6, 7, INK, 'none', 0, 2)]
    o.append('</g>')
    # inside, dashed: the stairs between the decks, avionics bay, holds with containers, bulkhead, recorders, APU
    o += [path('M812 240 L812 232 L820 232 L820 224 L828 224 L828 216 L836 216 L836 208 L844 208', 'none', GREY, 1.4, ' ' + DASH),
          rect(882, 244, 40, 26, 'none', GREY, 1.2, 3, ' ' + DASH),
          rect(640, 246, 180, 30, 'none', GREY, 1.2, 4, ' ' + DASH),
          rect(296, 246, 124, 28, 'none', GREY, 1.2, 4, ' ' + DASH),
          rect(246, 248, 46, 24, 'none', GREY, 1.2, 4, ' ' + DASH)]
    o += [wb.container(646 + i * 34, 250, 28, 22) for i in range(5)] + [wb.container(302 + i * 38, 250, 30, 20) for i in range(3)]
    o += [rect(252 + i * 13, 262, 10, 7, '#B9C3C9', GREY, .7, 2) for i in range(3)]
    o += [path('M200 174 Q182 214 194 252', 'none', GREY, 1.6, ' ' + DASH),
          rect(168, 232, 20, 9, ORANGE, GREY, 1.1, 2, ' fill-opacity=".55" ' + DASH),
          rect(60, 214, 30, 8, 'none', GREY, 1.1, 2, ' ' + DASH),
          rect(53, 214, 6, 10, DARK, N, .8, 1.5)]
    # horizontal stabiliser (near side), seen edge-on
    o.append(poly([(212, 214), (112, 200), (82, 201), (126, 222)], WING, N, 1))
    # belly fairing and the main gear: a body gear and a wing gear on each side, six wheels each
    o += [path('M420 274 Q440 292 480 293 L620 293 Q656 292 672 274 Z', '#E2E6E3', N, 1.2), bogie(470), bogie(586)]
    # the near wing and its fence, then the outboard and the inboard engine under it
    o += [poly([(648, 276), (380, 252), (340, 249), (472, 284)], WING, N, 1.3),
          '<path d="M642 275 L386 253" stroke="#FFFFFF" stroke-opacity=".6" stroke-width="1.4"></path>',
          poly([(344, 250), (336, 229), (345, 228), (366, 252)], WING, N, 1.1), light(342, 248, GREEN, 2.6),
          engine(-118, -8), engine(22, 2)]
    # nose gear, beacons, antennas, pitot tubes
    o += [rect(870, 276, 6, 22, GREY, N, .8), path('M873 284 L883 292', 'none', GREY, 2),
          circ(866, 306, 9, DARK, N, 1), circ(866, 306, 3.5, LG, N, .8), circ(880, 306, 9, DARK, N, 1), circ(880, 306, 3.5, LG, N, .8),
          light(520, 170, RED, 3), light(700, 280, RED, 2.6),
          poly([(632, 170), (640, 154), (646, 154), (642, 170)], GREY, N, .8), poly([(756, 170), (761, 160), (765, 160), (763, 170)], GREY, N, .8),
          poly([(786, 280), (791, 289), (795, 289), (793, 280)], GREY, N, .8),
          path('M920 238 L936 240 M919 244 L934 247', 'none', N, 1.6),
          text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view
CY = 170


def LE(d):
    return 560 - (d - 14) * 0.65


def TE(d):
    return 492 - (d - 14) * 0.295


def Y(d, side):
    return CY - d if side < 0 else CY + d


def strip(d0, d1, edge, off0, off1, side, steps=6):
    ds = [d0 + (d1 - d0) * i / steps for i in range(steps + 1)]
    return [(edge(d) + off0, Y(d, side)) for d in ds] + [(edge(d) + off1, Y(d, side)) for d in reversed(ds)]


def wing_pts(side):
    return [(LE(14), Y(14, side)), (LE(160), Y(160, side)), (TE(160), Y(160, side)), (TE(14), Y(14, side))]


def stab_pts(side):
    return [(392, Y(4, side)), (360, Y(60, side)), (348, Y(60, side)), (356, Y(4, side))]


TOPFUS = 'M642 170 C642 159 634 156 616 156 L382 156 C368 156 356 164 350 167 L350 173 C356 176 368 184 382 184 L616 184 C634 184 642 181 642 170 Z'
ENG_D = (48, 88)


def top():
    o = ['<svg class="sk-turn" viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">',
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
         '<path class="sk-bg" d="' + ''.join(f'M{x} 0 V340 ' for x in range(50, 1000, 100)) + ''.join(f'M0 {y} H1000 ' for y in (20, 120, 220, 320))
         + '" stroke="#B3BBBE" stroke-width="1.2"></path>',
         '<path class="sk-bg" d="M0 170 H1000" stroke="#E2B13C" stroke-width="3"></path>']
    sh = ''.join(poly(wing_pts(s), '#000', 'none', 0) + poly(stab_pts(s), '#000', 'none', 0) for s in (-1, 1)) + path(TOPFUS, '#000', 'none', 0)
    o.append(f'<g class="sk-bg" transform="translate(12 14)" opacity=".13">{sh}</g>')
    for s in (-1, 1):
        o += [poly(stab_pts(s), WING, N, 1.2), poly([(361, Y(4, s)), (354, Y(58, s)), (348, Y(60, s)), (356, Y(4, s))], SURF, N, .9)]
    for s in (-1, 1):
        o.append(poly(wing_pts(s), WING, N, 1.4))
        o += [poly(strip(20, 44, LE, 0, -4, s, 3), SURF, N, .8), poly(strip(56, 156, LE, 0, -4, s), SURF, N, .8)]
        o += [poly(strip(16, 104, TE, 0, 8, s, 4), SURF, N, .8), poly(strip(108, 156, TE, 0, 6, s, 3), SURF2, N, .8)]
        for d0, d1 in ((22, 34), (36, 48), (52, 64), (66, 78), (80, 92), (94, 104)):
            o.append(poly(strip(d0, d1, TE, 9, 15, s, 2), '#B9C3C9', N, .7))
        o.append(poly([(TE(160) - 2, Y(158, s)), (LE(160) + 2, Y(158, s)), (LE(160) + 2, Y(162, s)), (TE(160) - 2, Y(162, s))], SURF2, N, .9))
    # fuel tanks on the right wing (dashed: inside the wing)
    ds = [14 + i * 126 / 8 for i in range(9)]
    o.append(poly([(LE(d) - 5, Y(d, 1)) for d in ds] + [(TE(d) + 17, Y(d, 1)) for d in reversed(ds)], CREAM, GREY, 1.2, f' fill-opacity=".25" {DASH}'))
    # four engines: the part ahead of the wing is seen, the rest is under the wing (dashed)
    for s in (-1, 1):
        for d in ENG_D:
            y0, y1 = Y(d + 6, s), Y(d - 6, s)
            top_, bot = min(y0, y1), max(y0, y1)
            x0, x1 = LE(d) - 14, LE(d) + 20
            o += [rect(x0, top_, LE(d) - x0, 12, 'none', GREY, 1.1, 4, ' ' + DASH),
                  path(f'M{f(LE(d + 6))} {f(y0)} L{f(x1 - 4)} {f(y0)} Q{f(x1)} {f(y0)} {f(x1)} {f(y0 - s * 4)} L{f(x1)} {f(y1 + s * 4)} Q{f(x1)} {f(y1)} {f(x1 - 4)} {f(y1)} L{f(LE(d - 6))} {f(y1)} Z', NAC, N, 1.2),
                  path(f'M{f(x1 - 2)} {f(top_ + 2)} L{f(x1 - 2)} {f(bot - 2)}', 'none', LIP, 2)]
    # fuselage, fin, windows, lights
    o += [path(TOPFUS, SKIN, N, 1.5), '<path d="M392 170 H612" stroke="#E3E7E9" stroke-width="12" stroke-linecap="round"></path>',
          path('M394 170 Q370 165 344 168 L344 172 Q370 175 394 170 Z', FIN, N, 1), path('M356 167 L356 173', 'none', '#7F98A8', 1),
          path('M622 160 Q632 162 637 166 L631 167 Q627 163 620 163 Z', INK, 'none', 0), path('M622 180 Q632 178 637 174 L631 173 Q627 177 620 177 Z', INK, 'none', 0),
          light(540, 170, RED, 2.8), light(LE(160) + 1, Y(160, -1) + 1, RED), light(LE(160) + 1, Y(160, 1) - 1, GREEN), light(350, 170, WHITE, 2.6),
          f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(706, 26, 4, RED, "none", 0)}<text x="716" y="30">LEFT</text>'
          f'{circ(706, 316, 4, GREEN, "none", 0)}<text x="716" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views
FCX, FCY, FRX, FRY = 500, 220, 39, 48


def wing_y(x):
    """Upper and lower surface of the wing at x (viewer's coordinates), dihedral included."""
    dx = abs(x - 500) - 40
    return 252 - dx / 400 * 40, 266 - dx / 400 * 50


def fan(cx, cy, r, rear):
    if rear:
        return circ(cx, cy, r, NAC, N, 1.5) + circ(cx, cy, r * .72, GREY, N, 1) + circ(cx, cy, r * .42, LIP, N, 1) + circ(cx, cy, r * .3, DARK, N, .8)
    blades = ''.join(f'<path d="M{f(cx + r * .24 * math.cos(a))} {f(cy + r * .24 * math.sin(a))} Q{f(cx + r * .56 * math.cos(a + .12))} {f(cy + r * .56 * math.sin(a + .12))} '
                     f'{f(cx + r * .76 * math.cos(a + .32))} {f(cy + r * .76 * math.sin(a + .32))}" stroke="#9FB0BA" stroke-width="2.4" fill="none" stroke-linecap="round"></path>'
                     for a in (i * math.pi / 10 for i in range(20)))
    return (circ(cx, cy, r, NAC, N, 1.5) + circ(cx, cy, r * .84, LIP, N, 1) + circ(cx, cy, r * .78, DARK, N, .8)
            + f'<g class="sk-prop" style="transform-origin: {f(cx)}px {f(cy)}px">{blades}{circ(cx, cy, r * .24, "#E2E6E3", N, .8)}</g>')


ENG_X = (165, 286)


def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = ['<svg class="sk-turn" viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">', nb.sky(k, 314),
         '<path class="sk-bg" d="M497 318 V340 M503 318 V340" stroke="#F3F0E8" stroke-width="2"></path>']
    o.append(poly([(496, 180), (498.5, 48), (501.5, 48), (504, 180)], FIN2 if rear else FIN, N, 1.1))
    for s in (-1, 1):
        o.append(poly([(500, 206), (500 + s * 165, 192), (500 + s * 165, 197), (500, 214)], WING, N, 1))
        if rear:
            o.append(poly([(500 + s * 44, 208), (500 + s * 165, 195), (500 + s * 165, 197), (500 + s * 44, 212.5)], SURF, N, .7))
    for s in (-1, 1):
        tip = 500 + s * 440
        o.append(poly([(500 + s * 40, 252), (tip, wing_y(tip)[0]), (tip, wing_y(tip)[1]), (500 + s * 40, 266)], WING, N, 1.3))
        o.append(poly([(tip - 2, wing_y(tip)[0] - 12), (tip + 2, wing_y(tip)[0] - 12), (tip + 2, wing_y(tip)[1] + 9), (tip - 2, wing_y(tip)[1] + 9)], WING, N, 1))
        if rear:
            for xa, xb, c in ((45, 260, SURF), (290, 420, SURF2)):
                a, b = 500 + s * xa, 500 + s * xb
                la, lb = wing_y(a)[1], wing_y(b)[1]
                o.append(poly([(a, la - 6), (b, lb - 4), (b, lb), (a, la)], c, N, .8))
    # pylons and the four engines
    for s in (-1, 1):
        for e in ENG_X:
            cx = 500 + s * e
            cy = wing_y(cx)[1] + 23
            o += [rect(cx - 5, wing_y(cx)[1] - 2, 10, 6, '#B9C3C9', N, 1), fan(cx, cy, 20, rear)]
    # belly fairing, fuselage, windows
    o += [f'<ellipse cx="500" cy="266" rx="66" ry="12" fill="#E2E6E3" stroke="{N}" stroke-width="1.2"></ellipse>',
          f'<ellipse cx="{FCX}" cy="{FCY}" rx="{FRX}" ry="{FRY}" fill="{"#EEF0EE" if rear else SKIN}" stroke="{N}" stroke-width="1.6"></ellipse>']
    if rear:
        o += [f'<ellipse cx="500" cy="208" rx="26" ry="32" fill="#E4E8EA" stroke="#B9C3C9" stroke-width="1"></ellipse>',
              circ(500, 204, 14, '#D5DBDF', '#AEBBC3', 1), circ(500, 202, 6, DARK, N, 1), light(500, 222, WHITE, 2.4)]
    else:
        o += [f'<ellipse cx="500" cy="244" rx="24" ry="20" fill="#D9DEE1" stroke="{GREY}" stroke-width=".9"></ellipse>',
              poly([(485, 206), (498, 206), (498, 215), (483, 216)], INK, N, .8), poly([(502, 206), (515, 206), (517, 216), (502, 215)], INK, N, .8),
              poly([(472, 209), (482, 207), (481, 216), (468, 218)], INK, N, .8), poly([(518, 207), (528, 209), (532, 218), (519, 216)], INK, N, .8),
              path('M463 240 L455 241 M537 240 L545 241', 'none', N, 1.6)]
    # landing gear: nose gear, two body gears and two wing gears
    o += [rect(497, 268, 6, 24, GREY, N, .8), rect(489, 292, 8, 22, DARK, N, .8, 3), rect(503, 292, 8, 22, DARK, N, .8, 3)]
    for gx in (440, 560, 404, 596):
        top_ = 266 if gx in (440, 560) else wing_y(gx)[1] - 2
        o += [rect(gx - 3, top_, 6, 292 - top_, GREY, N, .8), rect(gx - 14, 290, 10, 24, DARK, N, .8, 3), rect(gx + 4, 290, 10, 24, DARK, N, .8, 3)]
    o += [light(500, 172, RED, 2.8), light(500, 280, RED, 2.6),
          light(500 - 440, wing_y(60)[0] + 4, RED if rear else GREEN), light(940, wing_y(940)[0] + 4, GREEN if rear else RED),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
NBT = {n: p for n, _, p, _ in nb.PARTS}
WBT = wb.DESC
NBV = {v: {r[0]: r[7] for r in rows} for v, rows in nb.VIEWS.items()}
PARTS = [
    (1, 'Radome', NBT[1], (922, 205, 32, 62, (942, 236), None)),
    (2, 'Flight deck', 'Where the two pilots sit, between the two decks rather than on top: the nose is shaped so that they look out low over it. Their seats are about 8 m above the ground, as high as a second-floor window.',
     (876, 196, 56, 22, (900, 206), None)),
    (3, 'Pitot tubes', NBT[3], (916, 234, 24, 16, (958, 170), (928, 241))),
    (4, 'Avionics bay', NBT[4], (882, 244, 40, 26, (902, 257), None)),
    (5, 'Nose landing gear', NBT[5], (858, 276, 30, 40, (873, 296), None)),
    (6, 'Upper deck', 'A second passenger cabin above the main one, along the whole length of the fuselage. It usually holds the business and first class seats, or more economy seats, eight in a row with two aisles.',
     (296, 178, 510, 16, (690, 186), None)),
    (7, 'Main deck', 'The lower of the two passenger decks, with ten seats in a row and two aisles. Together the two decks have about half as much floor again as the biggest twin-engine wide-bodies.',
     (228, 212, 610, 16, (650, 220), None)),
    (8, 'Stairs between the decks', 'Wide stairs at the front, and a narrower one at the back, link the main deck with the upper deck, so passengers and crew can move between them in flight.',
     (808, 206, 40, 36, (828, 230), None)),
    (9, 'Passenger doors', 'Five doors on each side of the main deck and three on each side of the upper deck, sixteen in all, so that up to 850 people can get out within 90 seconds. The upper-deck slides are as long as a bus, because the doorsill is about 8 m above the ground.',
     (734, 208, 18, 32, (743, 224), None)),
    (10, 'Forward cargo hold', WBT[11], (640, 246, 180, 30, (730, 262), None)),
    (11, 'Aft cargo hold', NBT[12], (296, 246, 124, 28, (320, 256), None)),
    (12, 'Bulk cargo hold', WBT[13], (246, 248, 46, 24, (269, 260), None)),
    (13, 'Fuselage', 'The body of the aircraft, about 7 m wide and more than 8 m tall: taller than it is wide, to fit the two decks. Its oval shape is harder to build than a round tube, and the frames are made especially strong to hold it under pressure.',
     (480, 196, 120, 10, (540, 201), None)),
    (14, 'Wing', 'A huge wing, nearly 80 m from tip to tip and with about the area of two tennis courts. It holds most of the fuel and carries all four engines; at take-off it lifts well over 500 tonnes.',
     (340, 246, 120, 30, (300, 290), (362, 254))),
    (15, 'Wingtip fence', 'Small fins at the very tip of the wing, pointing both up and down. Like a winglet, they weaken the swirl of air that spills round the tip, saving a little fuel.',
     (332, 224, 36, 28, (318, 196), (340, 234))),
    (16, 'Engines (four turbofans)', 'Four turbofans, two under each wing. With four engines the aircraft can be very heavy and still climb safely if one stops; but four engines also burn more fuel than two big ones, which is why few are built today.',
     (526, 258, 98, 46, (596, 282), None)),
    (17, 'Engine pylon', NBT[17], (520, 248, 80, 14, (590, 240), (570, 254))),
    (18, 'Thrust reverser', NBT[18], (528, 262, 40, 40, (548, 286), None)),
    (19, 'Exhaust nozzle', NBT[19], (490, 272, 36, 24, (486, 322), (506, 284))),
    (20, 'Main landing gear', 'Four legs: two under the wings and two under the body. With twenty main wheels, spread on bogies of four and six, the weight of more than 500 tonnes is light enough for the runway and taxiways.',
     (444, 288, 166, 28, (440, 318), (470, 304))),
    (21, 'Wing-to-body fairing', NBT[21], (620, 278, 52, 16, (650, 288), None)),
    (22, 'Leading-edge slats', NBT[22], None),
    (23, 'Flaps', NBT[23], None),
    (24, 'Ailerons', NBT[24], None),
    (25, 'Spoilers', NBT[25], None),
    (26, 'Fuel tanks', 'The sealed wings are the tanks, about 250 tonnes of fuel in all: enough for some 15,000 km. Pumps move fuel from tank to tank in flight to keep the aircraft balanced.', None),
    (27, 'Horizontal stabiliser', NBT[27], (96, 199, 110, 18, (150, 208), None)),
    (28, 'Elevators', NBT[28], None),
    (29, 'Vertical stabiliser (fin)', NBT[29], (152, 70, 80, 90, (190, 120), None)),
    (30, 'Rudder', NBT[30], (100, 40, 34, 160, (114, 100), None)),
    (31, 'Auxiliary power unit (APU)', NBT[31], (52, 210, 42, 16, (68, 260), (74, 218))),
    (32, 'Aft pressure bulkhead', NBT[32], (184, 176, 22, 74, (194, 190), None)),
    (33, 'Flight recorders', NBT[33], (166, 230, 24, 13, (176, 236), None)),
    (34, 'Anti-collision beacons', NBT[34], (510, 160, 20, 16, (520, 134), (520, 170))),
    (35, 'Navigation lights', NBT[35], None),
    (36, 'Antennas', NBT[36], (630, 152, 20, 20, (640, 128), (640, 162))),
]
DESC = {n: p for n, _, p, _ in PARTS}

TOP = [
    (2, 616, 158, 26, 24, (740, 150), (630, 168), None),
    (13, 560, 160, 50, 20, (585, 170), None, None),
    (34, 532, 162, 16, 16, (600, 136), (540, 170), None),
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
    (35, 452, 322, 20, 14, (560, 322), (462, 330), NBV['top'][35]),
]
FRONT = [
    (29, 490, 60, 20, 116, (500, 120), None, None),
    (2, 466, 204, 68, 16, (500, 211), None, None),
    (1, 478, 226, 44, 38, (500, 248), None, None),
    (13, 520, 176, 22, 64, (530, 186), None, 'Seen from the front, the fuselage is an upright oval, taller than it is wide: the upper deck sits on top of the main deck, with the cargo hold underneath.'),
    (6, 462, 176, 76, 26, (476, 190), None, None),
    (5, 486, 272, 28, 42, (500, 302), None, None),
    (14, 120, 215, 200, 24, (200, 229), None, 'Seen from the front, the wing rises gently from the root to the tip, the dihedral; this keeps the aircraft steady in roll.'),
    (15, 56, 196, 14, 40, (90, 180), (62, 206), None),
    (35, 932, 200, 18, 20, (890, 180), (940, 216), NBV['front'][35]),
    (16, 766, 238, 40, 40, (786, 258), None, 'From ahead you see all four engines, two under each wing. The inner ones hang lower, because the wing rises towards the tips.'),
    (17, 329, 244, 12, 12, (336, 210), (335, 250), None),
    (20, 548, 268, 60, 48, (578, 300), None, None),
    (27, 560, 190, 100, 16, (610, 199), None, None),
    (34, 490, 164, 20, 14, (440, 150), (500, 172), None),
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
    (15, 930, 196, 14, 40, (900, 180), (938, 206), None),
    (34, 490, 266, 20, 20, (560, 306), (500, 280), None),
    (35, 50, 200, 20, 20, (100, 180), (60, 216), NBV['rear'][35]),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('double-deck', 'Airframe', 'Double-deck', 'An airliner with two passenger decks, one above the other, joined by stairs. It carries far more people from the same length of runway and the same parking space at the gate.', [KEY, 'front', 13], ['double-deck', 'upper deck', 'two decks']),
    ('wake-turbulence', 'Airport and safety', 'Wake turbulence', 'The two swirls of air that trail behind an aircraft\'s wingtips. Behind a very heavy aircraft they are so strong that the next aircraft has to wait longer before taking off or landing.', None, ['wake turbulence']),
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
    facts = [['Length', 'about 70 to 76 m'], ['Wingspan', 'about 68 to 80 m'], ['Height', 'about 19 to 24 m'], ['Passengers', 'about 400 to 850'],
             ['Engines', 'four turbofans'], ['Cruise speed', 'about 900 km/h (Mach 0.85)'], ['Range', 'about 13,000 to 15,000 km'],
             ['MTOW', 'about 400 to 575 t'], ['Examples', 'Airbus A380, Boeing 747']]
    js = lambda v: json.dumps(v, ensure_ascii=False)
    return (f"{{ id: '{KEY}', /*views*/views: {json.dumps(views, ensure_ascii=False, separators=(',', ':'))},/*end*/ group: 'airliner', "
            f"label: {js('Double-deck airliner')}, title: {js('Double-deck airliner')}, kicker: {js('Airliners')},\n"
            f"  intro: {js('The largest airliner of all: four engines and two passenger decks, one above the other, along the whole fuselage. It carries about 500 passengers, and up to 850 with economy seats only, between the busiest airports in the world on flights of up to about 16 hours.')},\n"
            f"  facts: {js(facts)},\n"
            f"  list: {js([x[1] for x in PARTS])},\n"
            "  spots: [\n" + ',\n'.join('  ' + js(z) for z in spots) + '] },')


check = None  # replaced below with the shared check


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
    items.append(f'{KEY}: [73]')
    s = s[:m.start()] + 'const LEN = { ' + ', '.join(items) + ' };' + s[m.end():]
    open(P, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    import turboprop
    turboprop.PARTS, turboprop.VIEWS, turboprop.TERMS = PARTS, VIEWS, TERMS
    bad = turboprop.check()
    install()
    print(f'{KEY} written: {len(PARTS)} parts, {sum(1 for p in PARTS if p[3])} on the side view, '
          + ', '.join(f'{len(r)} {v}' for v, r in VIEWS.items()) + f', {len(TERMS)} glossary terms' + (f'; {bad} problems' if bad else ''))
