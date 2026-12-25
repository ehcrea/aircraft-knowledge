"""Regional turboprop (SHIPS entry 'turboprop', group 'regional'): side, top, front and rear views, its parts, and
the glossary terms it adds.

    python3 tools/drawings/turboprop.py

Writes the four drawings (<sc-if value="{{is.turboprop}}"> and turbopropF, R, T) before <!--end drawings-->, the
SHIPS entry before /*end craft*/, its glossary terms before /*end gloss*/ and its length in LEN, all between
markers, so running it again replaces them. The drawing helpers and colours come from narrowbody.py.

A generic high-wing twin turboprop of about 70 seats with a T-tail, drawn for this site: no livery, no logos,
not traced from any drawing. Side view: nose to the right, 32 units to the metre. Top view: 11 units to the
metre, centred. Front and rear views: 32 units to the metre.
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
                        N, INK, GREY, LG, DARK, SKIN, SKIN2, WING, SURF, SURF2, NAC, LIP,
                        RED, GREEN, WHITE, ORANGE, CONCRETE, DASH)

P = nb.P
KEY = 'turboprop'
FINW = '#D8DFE3'     # light fin, so the dark de-icing boot on its leading edge shows
BOOT = '#22323D'


# ====================================================================== side view
FUS = ('M60 200 C90 192 150 183 210 183 L860 183 C900 183 926 196 940 214 C950 228 950 248 940 258 '
       'C926 272 900 277 870 277 L360 277 C280 274 160 226 60 212 Z')


def side():
    k = KEY
    o = ['<svg viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">', nb.sky(k, 310),
         '<path class="sk-bg" d="M190 326 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         '<ellipse class="sk-bg" cx="500" cy="312" rx="430" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop>'
         f'<stop offset="1" stop-color="{SKIN2}"></stop></linearGradient><clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # fin with its dorsal fillet, rudder and the de-icing boot on the leading edge; T-tail stabiliser on top
    o += [path('M336 184 Q296 170 254 176 L262 187 Z', FINW, N, 1.1),
          poly([(262, 187), (140, 66), (96, 66), (84, 208)], FINW, N, 1.4),
          poly([(112, 66), (96, 66), (84, 208), (106, 206)], '#C9D3DA', N, 1),
          path('M260 185 L141 68', 'none', BOOT, 3, ' stroke-linecap="round"'),
          poly([(150, 66), (84, 57), (58, 59), (80, 72)], WING, N, 1.1),
          poly([(84, 57), (58, 59), (70, 66), (90, 66)], '#C9D3DA', N, .8),
          path('M150 66 L140 63', 'none', BOOT, 4, ' stroke-linecap="round"')]
    # fuselage, radome, flight deck windows, cabin windows and doors
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          path('M928 196 Q914 232 930 268 L975 268 L975 196 Z', '#D9DEE1', GREY, .9),
          poly([(872, 198), (898, 199), (900, 210), (872, 210)], INK, N, .8), poly([(903, 200), (918, 206), (922, 215), (905, 212)], INK, N, .8),
          '<path d="M62 240 L948 240" stroke="#C9D3DA" stroke-width="1"></path>']
    for x in range(296, 792, 23):
        o.append(rect(x, 207, 9, 13, INK, 'none', 0, 4))
    o += [rect(242, 196, 24, 50, 'none', N, 1.3, 5), rect(250, 204, 8, 10, INK, 'none', 0, 3),
          rect(814, 196, 36, 48, 'none', N, 1.3, 4), path('M818 238 L846 238', 'none', GREY, 1), '</g>']
    # inside, dashed: avionics bay, rear baggage compartment, bulkhead, recorders
    o += [rect(885, 236, 38, 24, 'none', GREY, 1.2, 3, ' ' + DASH),
          rect(184, 202, 50, 44, 'none', GREY, 1.2, 4, ' ' + DASH),
          path('M178 186 Q166 216 176 248', 'none', GREY, 1.6, ' ' + DASH),
          rect(112, 206, 22, 9, ORANGE, GREY, 1.1, 2, ' fill-opacity=".55" ' + DASH),
          light(60, 206, WHITE, 2.4)]
    # landing gear fairing with the main gear, nose gear
    o += [path('M530 268 Q526 290 500 292 L420 292 Q396 290 392 272 Z', '#E2E6E3', N, 1.2),
          rect(453, 284, 6, 12, GREY, N, .8), circ(456, 296, 14, DARK, N, 1), circ(456, 296, 5.5, LG, N, .8),
          rect(858, 270, 6, 20, GREY, N, .8), path('M861 276 L870 284', 'none', GREY, 2),
          circ(861, 299, 11, DARK, N, 1), circ(861, 299, 4, LG, N, .8)]
    # nacelle hanging under the wing, exhaust, spinner and propeller (seen edge-on: a blur with two blades)
    o += [path('M440 184 Q470 170 520 168 Q570 169 592 184 Z', '#E2E6E3', N, 1.1),
          path('M628 188 C612 182 596 176 576 174 L500 174 C484 178 470 192 462 210 C470 228 490 236 520 238 L590 238 '
               'C610 238 622 236 628 232 Z', NAC, N, 1.4),
          path('M596 177 L596 238', 'none', GREY, .9),
          f'<ellipse cx="618" cy="233" rx="7" ry="4" fill="{DARK}"></ellipse>',
          f'<ellipse cx="477" cy="216" rx="8" ry="5" fill="{DARK}" stroke="{N}" stroke-width=".8"></ellipse>',
          f'<ellipse cx="633" cy="210" rx="7" ry="63" fill="#8E9CA5" fill-opacity=".25"></ellipse>',
          f'<ellipse cx="633" cy="176" rx="3.5" ry="30" fill="{DARK}"></ellipse><ellipse cx="633" cy="244" rx="3.5" ry="30" fill="{DARK}"></ellipse>',
          path('M628 192 C640 196 650 204 654 210 C650 216 640 224 628 228 Z', '#E2E6E3', N, 1.1)]
    # high wing seen end-on: its airfoil on the roof fairing, the boot on the leading edge, the wingtip light
    o += [path('M476 176 C500 167 538 159 560 162 C572 164 573 177 562 180 C532 183 500 181 476 176 Z', WING, N, 1.3),
          path('M478 176 L492 176', 'none', SURF, 3),
          path('M563 163 C571 166 572 175 563 179', 'none', BOOT, 3.5, ' stroke-linecap="round"'),
          light(556, 162, GREEN, 2.6)]
    # beacons, antennas, pitot tubes
    o += [light(380, 183, RED, 3), light(600, 277, RED, 2.6),
          poly([(694, 183), (700, 170), (705, 170), (703, 183)], GREY, N, .8), poly([(326, 183), (331, 174), (335, 174), (333, 183)], GREY, N, .8),
          poly([(756, 277), (761, 286), (765, 286), (763, 277)], GREY, N, .8),
          path('M904 228 L920 230 M903 234 L918 237', 'none', N, 1.6),
          text(16, 330, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view
CY = 170


def LE(d):
    return 518.45 - d * 0.03


def TE(d):
    return 489.4 + d * 0.053


def Y(d, side):
    return CY - d if side < 0 else CY + d


def strip(d0, d1, edge, off0, off1, side, steps=6):
    ds = [d0 + (d1 - d0) * i / steps for i in range(steps + 1)]
    return [(edge(d) + off0, Y(d, side)) for d in ds] + [(edge(d) + off1, Y(d, side)) for d in reversed(ds)]


def wing_pts():
    return [(LE(148), Y(148, -1)), (LE(0), CY), (LE(148), Y(148, 1)), (TE(148), Y(148, 1)), (TE(0), CY), (TE(148), Y(148, -1))]


def stab_pts(side):
    return [(380.5, Y(2, side)), (376, Y(40, side)), (362, Y(40, side)), (358.5, Y(2, side))]


TOPFUS = ('M650 170 C650 160 640 154.5 622 154.5 L400 154.5 C380 154.5 365 162 352 166 L352 174 C365 178 380 185.5 400 185.5 '
          'L622 185.5 C640 185.5 650 180 650 170 Z')


def nacelle(s):
    y0, y1 = Y(38.5, s), Y(51.5, s)
    top_, bot = min(y0, y1), max(y0, y1)
    return [path(f'M470 {f(top_ + 3)} Q470 {f(top_)} 476 {f(top_)} L540 {f(top_)} Q545 {f(top_)} 545 {f(top_ + 4)} L545 {f(bot - 4)} '
                 f'Q545 {f(bot)} 540 {f(bot)} L476 {f(bot)} Q470 {f(bot)} 470 {f(bot - 3)} Z', NAC, N, 1.2),
            path(f'M545 {f(Y(42, s))} Q553 {f(Y(45, s))} 545 {f(Y(48, s))} Z', '#E2E6E3', N, .9),
            f'<ellipse cx="549" cy="{f(Y(45, s))}" rx="2.5" ry="21.6" fill="#8E9CA5" fill-opacity=".35"></ellipse>',
            path(f'M549 {f(Y(45, s) - 21)} L549 {f(Y(45, s) + 21)}', 'none', DARK, 2.6, ' stroke-linecap="round"')]


def top():
    o = ['<svg class="sk-turn" viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">',
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
         '<path class="sk-bg" d="' + ''.join(f'M{x} 0 V340 ' for x in range(50, 1000, 100)) + ''.join(f'M0 {y} H1000 ' for y in (20, 120, 220, 320))
         + '" stroke="#B3BBBE" stroke-width="1.2"></path>',
         '<path class="sk-bg" d="M0 170 H1000" stroke="#E2B13C" stroke-width="3"></path>']
    sh = poly(wing_pts(), '#000', 'none', 0) + ''.join(poly(stab_pts(s), '#000', 'none', 0) for s in (-1, 1)) + path(TOPFUS, '#000', 'none', 0)
    o.append(f'<g class="sk-bg" transform="translate(12 14)" opacity=".13">{sh}</g>')
    # fuselage, then the high wing over it
    o += [path(TOPFUS, SKIN, N, 1.5), '<path d="M410 170 H612" stroke="#E3E7E9" stroke-width="10" stroke-linecap="round"></path>',
          path('M626 159 Q636 161 640 166 L634 167 Q630 163 624 162 Z', INK, 'none', 0), path('M626 181 Q636 179 640 174 L634 173 Q630 177 624 178 Z', INK, 'none', 0),
          poly(wing_pts(), WING, N, 1.4)]
    for s in (-1, 1):
        o += [poly(strip(18, 95, TE, 0, 8, s, 4), SURF, N, .8), poly(strip(98, 140, TE, 0, 6, s, 3), SURF2, N, .8),
              poly(strip(16, 148, LE, 0, -3, s, 4), BOOT, 'none', 0)]
    ds = [15 + i * 95 / 6 for i in range(7)]
    o.append(poly([(LE(d) - 3, Y(d, 1)) for d in ds] + [(TE(d) + 3, Y(d, 1)) for d in reversed(ds)], '#E2B13C', GREY, 1.2, f' fill-opacity=".25" {DASH}'))
    for s in (-1, 1):
        o += nacelle(s)
    # fin and T-tail on top of everything at the back
    o += [poly([(398, 170), (356, 167), (352, 170), (356, 173)], FINW, N, 1)]
    for s in (-1, 1):
        o += [poly(stab_pts(s), WING, N, 1.2), poly([(364, Y(2, s)), (365, Y(38, s)), (362, Y(40, s)), (358.5, Y(2, s))], SURF, N, .8),
              poly(strip(3, 40, lambda d: 380.5 - (d - 2) * 0.118, 0, -2.5, s, 2), BOOT, 'none', 0)]
    o += [light(457, 170, RED, 2.8), light(LE(148) - 2, Y(148, -1) + 1, RED), light(LE(148) - 2, Y(148, 1) - 1, GREEN), light(352, 170, WHITE, 2.6),
          f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(706, 26, 4, RED, "none", 0)}<text x="716" y="30">LEFT</text>'
          f'{circ(706, 316, 4, GREEN, "none", 0)}<text x="716" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views
def wing_y(x):
    dx = abs(x - 500)
    return 186 - dx / 432 * 14, 198 - dx / 432 * 18


def prop(cx, cy, ccw=False):
    """Both propellers turn clockwise seen from behind, as on the ATR 72 and Dash 8-400: so seen from ahead they turn
    counter-clockwise (ccw)."""
    blades = ''.join(path(f'M{f(cx + 8 * math.cos(a - .12))} {f(cy + 8 * math.sin(a - .12))} L{f(cx + 60 * math.cos(a - .04))} {f(cy + 60 * math.sin(a - .04))} '
                          f'L{f(cx + 61 * math.cos(a + .03))} {f(cy + 61 * math.sin(a + .03))} L{f(cx + 8 * math.cos(a + .14))} {f(cy + 8 * math.sin(a + .14))}',
                          DARK, 'none', 0) for a in (i * math.pi / 3 + .3 for i in range(6)))
    return (f'<circle cx="{cx}" cy="{cy}" r="63" fill="#8E9CA5" fill-opacity=".18"></circle>'
            f'<g class="sk-prop{" ccw" if ccw else ""}" style="transform-origin: {cx}px {cy}px">{blades}</g>' + circ(cx, cy, 9, '#E2E6E3', N, 1))


def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = ['<svg class="sk-turn" viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">', nb.sky(k, 314),
         '<path class="sk-bg" d="M497 318 V340 M503 318 V340" stroke="#F3F0E8" stroke-width="2"></path>']
    # fin and T-tail
    o += [poly([(496, 192), (498, 76), (502, 76), (504, 192)], '#C9D3DA' if rear else FINW, N, 1.1),
          poly([(383, 70), (617, 70), (617, 76), (383, 76)], WING, N, 1)]
    if rear:
        o.append(poly([(392, 73), (608, 73), (608, 76), (392, 76)], SURF, N, .7))
    else:
        o.append(poly([(386, 70.5), (614, 70.5), (614, 72.5), (386, 72.5)], BOOT, 'none', 0))
    # propellers are behind the nacelles when seen from the rear
    if rear:
        o += [prop(369, 206), prop(631, 206)]
    # fuselage, sponsons and gear
    o += [f'<ellipse cx="450" cy="272" rx="22" ry="14" fill="#E2E6E3" stroke="{N}" stroke-width="1.1"></ellipse>',
          f'<ellipse cx="550" cy="272" rx="22" ry="14" fill="#E2E6E3" stroke="{N}" stroke-width="1.1"></ellipse>',
          circ(500, 237, 45, '#EEF0EE' if rear else SKIN, N, 1.6)]
    for gx in (434, 566):
        o += [rect(gx - 3, 278, 6, 14, GREY, N, .8), rect(gx - 13, 290, 10, 24, DARK, N, .8, 3), rect(gx + 3, 290, 10, 24, DARK, N, .8, 3)]
    o += [rect(497, 282, 6, 10, GREY, N, .8), rect(489, 292, 8, 22, DARK, N, .8, 3), rect(503, 292, 8, 22, DARK, N, .8, 3)]
    if rear:
        o += [circ(500, 232, 24, '#E4E8EA', '#B9C3C9', 1), circ(500, 230, 10, '#D5DBDF', '#AEBBC3', 1), light(500, 228, WHITE, 2.4)]
    else:
        o += [f'<ellipse cx="500" cy="252" rx="28" ry="24" fill="#D9DEE1" stroke="{GREY}" stroke-width=".9"></ellipse>',
              poly([(484, 206), (498, 206), (498, 217), (482, 218)], INK, N, .8), poly([(502, 206), (516, 206), (518, 218), (502, 217)], INK, N, .8),
              poly([(468, 210), (480, 208), (479, 219), (464, 221)], INK, N, .8), poly([(520, 208), (532, 210), (536, 221), (521, 219)], INK, N, .8),
              path('M456 238 L448 239 M544 238 L552 239', 'none', N, 1.6)]
    # high wing on the roof, with flaps and ailerons (rear) or the boots (front)
    o.append(f'<ellipse cx="500" cy="192" rx="40" ry="12" fill="#E2E6E3" stroke="{N}" stroke-width="1.1"></ellipse>')
    for s in (-1, 1):
        o.append(poly([(500, 186), (500 + s * 432, 172), (500 + s * 432, 180), (500, 198)], WING, N, 1.3))
        if rear:
            for xa, xb, c in ((60, 300, SURF), (310, 400, SURF2)):
                a, b = 500 + s * xa, 500 + s * xb
                la, lb = wing_y(a)[1], wing_y(b)[1]
                o.append(poly([(a, la - 4), (b, lb - 3), (b, lb), (a, la)], c, N, .8))
        else:
            o.append(poly([(500 + s * 30, 189), (500 + s * 428, 174.5), (500 + s * 428, 177), (500 + s * 30, 192.5)], BOOT, 'none', 0))
    # nacelles; the propellers are in front of them seen from ahead
    for cx in (369, 631):
        o.append(f'<ellipse cx="{cx}" cy="214" rx="19" ry="24" fill="{NAC}" stroke="{N}" stroke-width="1.4"></ellipse>')
        if rear:
            o.append(f'<ellipse cx="{cx}" cy="222" rx="9" ry="7" fill="{DARK}" stroke="{N}" stroke-width=".8"></ellipse>')
        else:
            o.append(f'<ellipse cx="{cx}" cy="232" rx="9" ry="5" fill="{DARK}"></ellipse>')
    if not rear:
        o += [prop(369, 206, True), prop(631, 206, True)]
    o += [light(68, 176, RED if rear else GREEN), light(932, 176, GREEN if rear else RED),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
NBT = {n: p for n, _, p, _ in nb.PARTS}
NBV = {v: {r[0]: r[7] for r in rows} for v, rows in nb.VIEWS.items()}
PARTS = [
    (1, 'Radome', NBT[1], (925, 200, 36, 58, (943, 232), None)),
    (2, 'Flight deck', NBT[2], (870, 190, 54, 26, (898, 203), None)),
    (3, 'Pitot tubes', NBT[3], (900, 224, 24, 16, (930, 170), (910, 232))),
    (4, 'Avionics bay', NBT[4], (885, 236, 40, 26, (905, 250), None)),
    (5, 'Nose landing gear', NBT[5], (848, 262, 26, 48, (861, 290), None)),
    (6, 'Forward cargo door', 'A large door on the left side, just behind the flight deck, into the baggage compartment at the front. On this kind of aircraft the bags go in at the front and the passengers board at the back, so both can happen at the same time.',
     (812, 192, 40, 58, (832, 222), None)),
    (7, 'Passenger cabin', 'About 70 seats, four in a row with one aisle down the middle. The cabin is narrow and the ceiling low, and the windows sit under the wing, so most seats look out past the propellers.',
     (290, 204, 500, 20, (700, 214), None)),
    (8, 'Fuselage', NBT[13], (660, 230, 110, 28, (715, 244), None)),
    (9, 'Wing', 'A straight wing on top of the fuselage, a high wing. It keeps the engines and propellers well above the ground, away from stones on short or rough runways. It is not swept back: at about 500 km/h there is no need, and a straight wing gives more lift at low speed.',
     (474, 158, 100, 26, (515, 170), None)),
    (10, 'De-icing boots', 'Black rubber strips along the leading edges of the wings and the tail. In icing conditions they are blown up with air and let down again in turns, cracking off the ice before it can spoil the shape of the wing.',
     (558, 158, 18, 24, (595, 150), (568, 170))),
    (11, 'Engine (turboprop)', 'A gas turbine that turns the propeller through a gearbox instead of blowing a fast jet. At the speeds of regional flights it burns much less fuel than a jet engine, which is why it suits short hops of an hour or two.',
     (464, 184, 164, 54, (560, 214), None)),
    (12, 'Propeller', 'Six blades, each a small twisted wing, that pull the aircraft forward. The angle of the blades, their pitch, changes all the time: fine for take-off, coarse for cruise, reversed after landing to help brake, and feathered, edge-on, if the engine stops.',
     (626, 146, 30, 128, (646, 160), None)),
    (13, 'Engine exhaust', 'Where the hot gas leaves the engine after it has driven the turbines. It comes out fairly slowly and gives only a little thrust: the propeller does nearly all the work.',
     (466, 208, 22, 16, (477, 216), None)),
    (14, 'Main landing gear', 'Two legs with two wheels each, folding into fairings on the sides of the fuselage. The gear is short because the fuselage sits low, so passengers and bags can be loaded without a jet bridge or a big loader.',
     (436, 280, 42, 30, (456, 296), None)),
    (15, 'Landing gear fairing', 'A streamlined bulge on each side of the lower fuselage that holds the main gear when it is folded up. It keeps the gear out of the high wing, which would need very long legs to reach the ground.',
     (484, 264, 44, 26, (505, 276), None)),
    (16, 'Flaps', NBT[23], None),
    (17, 'Ailerons', NBT[24], None),
    (18, 'Fuel tanks', 'The fuel is carried in the wings: the sealed space between the spars is the tank. About 5 tonnes is enough for some 1,500 km.', None),
    (19, 'Rear passenger door', 'The main door, at the back on the left side. Steps fold out of it, an airstair, so passengers can board at small airports with no jet bridge or stairs truck.',
     (240, 194, 30, 56, (255, 222), None)),
    (20, 'Rear baggage compartment', 'A second compartment behind the cabin for more bags and freight, loaded by hand through a door on the right side.',
     (182, 200, 54, 48, (208, 236), None)),
    (21, 'Aft pressure bulkhead', NBT[32], (166, 186, 20, 64, (176, 214), None)),
    (22, 'Vertical stabiliser (fin)', NBT[29], (150, 90, 90, 90, (170, 140), None)),
    (23, 'Rudder', NBT[30], (86, 70, 26, 135, (99, 120), None)),
    (24, 'Horizontal stabiliser (T-tail)', 'On this aircraft the horizontal stabiliser sits on top of the fin, a T-tail. High up, it is out of the stream of air blown back by the propellers, and the fin works better with a plate on top.',
     (58, 55, 92, 18, (128, 63), None)),
    (25, 'Elevators', NBT[28], None),
    (26, 'Flight recorders', NBT[33], (110, 204, 26, 13, (122, 211), None)),
    (27, 'Anti-collision beacons', NBT[34], (370, 175, 20, 14, (380, 150), (380, 183))),
    (28, 'Navigation lights', NBT[35], None),
    (29, 'Antennas', NBT[36], (690, 168, 20, 16, (700, 150), (700, 177))),
]
DESC = {n: p for n, _, p, _ in PARTS}

TOP = [
    (2, 620, 158, 28, 24, (740, 150), (634, 170), None),
    (8, 560, 160, 50, 20, (585, 170), None, None),
    (9, 490, 80, 28, 20, (504, 90), None, None),
    (11, 470, 118, 76, 14, (535, 125), None, None),
    (12, 545, 103, 8, 46, (630, 70), (548, 110), None),
    (17, 490, 30, 14, 42, (420, 50), (497, 50), None),
    (16, 488, 76, 12, 38, (420, 100), (494, 95), None),
    (24, 358, 132, 22, 34, (300, 110), (368, 145), None),
    (25, 356, 174, 10, 36, (300, 230), (362, 195), NBV['top'][28]),
    (27, 449, 162, 16, 16, (420, 205), (457, 170), None),
    (10, 512, 200, 10, 100, (640, 250), (516, 250), None),
    (18, 492, 190, 24, 90, (620, 290), (504, 240), None),
    (28, 494, 308, 26, 16, (560, 322), (505, 316), NBV['top'][35]),
]
FRONT = [
    (22, 490, 80, 20, 110, (500, 140), None, None),
    (24, 383, 64, 234, 16, (440, 72), None, None),
    (2, 462, 202, 76, 20, (500, 212), None, None),
    (1, 474, 230, 52, 46, (500, 252), None, None),
    (8, 526, 215, 18, 40, (535, 234), None, 'Seen from the front, the fuselage is narrow, under 3 m across: just room for four seats and an aisle, with a low ceiling.'),
    (5, 486, 282, 28, 32, (500, 302), None, None),
    (9, 150, 172, 200, 20, (250, 183), None, 'Seen from the front, the wing sits on top of the fuselage, a high wing. The engines hang under it, so the propellers stay well clear of the ground.'),
    (12, 568, 143, 126, 126, (600, 160), None, 'From ahead you look straight into the spinning disc of the propeller. Each blade is shaped like a small twisted wing: it makes lift pointing forward, which pulls the aircraft along.'),
    (11, 612, 190, 38, 50, (631, 228), None, None),
    (14, 548, 262, 40, 52, (566, 302), None, None),
    (15, 528, 258, 44, 26, (552, 268), None, None),
    (10, 700, 168, 200, 18, (800, 181), None, 'Seen from the front you look at the leading edges, where the de-icing boots run along the whole wing and the tail.'),
    (28, 58, 166, 22, 16, (100, 140), (68, 176), NBV['front'][35]),
]
REAR = [
    (23, 490, 80, 20, 110, (500, 140), None, NBV['rear'][30]),
    (24, 383, 64, 117, 16, (440, 72), None, None),
    (25, 500, 64, 117, 16, (560, 72), None, NBV['rear'][28]),
    (8, 526, 215, 18, 40, (535, 234), None, 'From behind, the fuselage narrows to a cone ending in the white tail light. There is no APU in the tail: on the ground the right engine can run with its propeller held still by a brake, giving power and air conditioning.'),
    (16, 200, 176, 240, 20, (330, 189), None, 'From behind you see the flaps along the inner part of the trailing edge, on both sides of the engines. They slide back and down on tracks hidden inside the wing.'),
    (17, 100, 168, 90, 20, (145, 179), None, NBV['rear'][24]),
    (13, 612, 190, 38, 50, (631, 228), None, 'From behind you see the exhaust of each engine under the wing. The gas leaves fairly slowly; the propeller in front gives nearly all the thrust.'),
    (12, 568, 143, 126, 126, (600, 160), None, None),
    (14, 412, 262, 40, 52, (434, 302), None, None),
    (28, 58, 166, 22, 16, (100, 140), (68, 176), NBV['rear'][35]),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('t-tail', 'Airframe', 'T-tail', 'A tail with the horizontal stabiliser on top of the fin, so that seen from behind it looks like the letter T. It keeps the stabiliser out of the air blown back by propellers or engines.', [KEY, 'side', 24], ['T-tail']),
    ('high-wing', 'Wings and controls', 'High wing', 'A wing mounted on top of the fuselage. It keeps engines and propellers far from the ground and leaves the view down from the cabin clear; most turboprops and cargo aircraft have one.', [KEY, 'front', 9], ['high wing']),
    ('turboprop', 'Engines', 'Turboprop', 'A gas turbine that drives a propeller through a gearbox. Up to about 600 km/h it is more economical than a jet engine, so it powers most regional aircraft.', [KEY, 'side', 11], ['turboprop', 'turboprops', 'gas turbine']),
    ('prop-pitch', 'Engines', 'Propeller pitch', 'The angle of the blades. A fine pitch takes small bites of air for take-off; a coarse pitch takes big bites for cruise; a reverse pitch pushes the air forward to brake after landing.', [KEY, 'front', 12], ['their pitch', 'propeller pitch', 'blade pitch']),
    ('feathering', 'Engines', 'Feathering', 'Turning the blades of a stopped engine edge-on to the airflow, so the propeller no longer windmills and holds the aircraft back.', [KEY, 'side', 12], ['feathered', 'feathering']),
    ('icing', 'Airport and safety', 'Icing', 'Ice building up on an aircraft that flies through cloud or rain at temperatures around freezing. It spoils the shape of the wing, so aircraft melt it with warm air or crack it off with boots, and on the ground they are sprayed with de-icing fluid.', [KEY, 'side', 10], ['icing', 'de-icing']),
    ('airstair', 'Airport and safety', 'Airstair', 'Steps built into the door of an aircraft, so passengers can board where there is no jet bridge or stairs truck.', [KEY, 'side', 19], ['airstair']),
    ('apron', 'Airport and safety', 'Apron', 'The paved area of an airport where aircraft park to board passengers, load bags and take on fuel. At small airports passengers walk across it to the aircraft.', None, ['apron']),
    ('regional', 'Size and speed', 'Regional aircraft', 'A small airliner, with about 30 to 100 seats, that links smaller cities with each other and with the big hub airports on flights of an hour or two.', [KEY, 'side', 7], ['regional']),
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
    facts = [['Length', 'about 27 to 33 m'], ['Wingspan', 'about 27 to 28 m'], ['Height', 'about 7.5 to 8.5 m'], ['Passengers', 'about 50 to 90'],
             ['Engines', 'two turboprops'], ['Cruise speed', 'about 510 to 660 km/h'], ['Range', 'about 1,500 to 2,000 km'],
             ['MTOW', 'about 23 to 30 t'], ['Examples', 'ATR 72, De Havilland Dash 8-400']]
    js = lambda v: json.dumps(v, ensure_ascii=False)
    return (f"{{ id: '{KEY}', /*views*/views: {json.dumps(views, ensure_ascii=False, separators=(',', ':'))},/*end*/ group: 'regional', "
            f"label: {js('Regional turboprop')}, title: {js('Regional turboprop')}, kicker: {js('Regional and business aircraft')},\n"
            f"  intro: {js('The workhorse of short regional routes: a high-wing aircraft with two propeller engines and about 70 seats, four in a row. It links smaller airports with the big hubs on flights of an hour or two, and on such short hops it burns much less fuel than a jet.')},\n"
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
    s = open(P, encoding='utf-8').read()
    used = set(re.findall(r"\{ id: \"([^\"]+)\", cat:", s)) - {t[0] for t in TERMS}
    for t in TERMS:
        if t[0] in used:
            print('glossary id already used', t[0]); bad += 1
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
    items.append(f'{KEY}: [27.2]')
    s = s[:m.start()] + 'const LEN = { ' + ', '.join(items) + ' };' + s[m.end():]
    open(P, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    bad = check()
    install()
    print(f'{KEY} written: {len(PARTS)} parts, {sum(1 for p in PARTS if p[3])} on the side view, '
          + ', '.join(f'{len(r)} {v}' for v, r in VIEWS.items()) + f', {len(TERMS)} glossary terms' + (f'; {bad} problems' if bad else ''))
