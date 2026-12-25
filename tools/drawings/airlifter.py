"""Military transport, an airlifter (SHIPS entry 'airlifter', group 'cargo'): side, top, front and rear views, its
parts, and the glossary terms it adds.

    python3 tools/drawings/airlifter.py

Writes the four drawings (<sc-if value="{{is.airlifter}}"> and airlifterF, R, T) before <!--end drawings-->, the
SHIPS entry before /*end craft*/, its glossary terms before /*end gloss*/ and its length in LEN, all between markers,
so running it again replaces them. Helpers and colours come from narrowbody.py, the top-view wing from turboprop.py.

A generic high-wing transport with four turboprops, a T-tail and a rear ramp, drawn for this site: no markings, no
weapons, not traced from any drawing. Side view: nose to the right, 25 units to the metre. Top view: its own scale,
as for the airliners. Front and rear views: about 21.6 units to the metre.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrowbody as nb  # noqa: E402
import turboprop as tp  # noqa: E402
import helicopter as hc  # noqa: E402
from narrowbody import (f, path, poly, rect, circ, text, light, badge, sides,  # noqa: E402
                        N, INK, GREY, LG, DARK, SKIN, SKIN2, WING, SURF, SURF2, NAC, FIN, FIN2,
                        RED, GREEN, WHITE, ORANGE, CONCRETE, DASH)

KEY = 'airlifter'
SVG = hc.SVG
LE, TE, Y, strip, wing_pts = tp.LE, tp.TE, tp.Y, tp.strip, tp.wing_pts
CY = tp.CY


def prop(cx, cy, r, ccw=False, n=6):
    a0 = [i * 2 * math.pi / n + .3 for i in range(n)]
    blades = ''.join(path(f'M{f(cx + 6 * math.cos(a - .14))} {f(cy + 6 * math.sin(a - .14))} L{f(cx + (r - 3) * math.cos(a - .05))} {f(cy + (r - 3) * math.sin(a - .05))} '
                          f'L{f(cx + (r - 2) * math.cos(a + .03))} {f(cy + (r - 2) * math.sin(a + .03))} L{f(cx + 6 * math.cos(a + .14))} {f(cy + 6 * math.sin(a + .14))}',
                          DARK, 'none', 0) for a in a0)
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#8E9CA5" fill-opacity=".18"></circle>'
            f'<g class="sk-prop{" ccw" if ccw else ""}" style="transform-origin: {cx}px {cy}px">{blades}</g>' + circ(cx, cy, 7, '#E2E6E3', N, 1))


# ====================================================================== side view
FUS = ('M880 236 C880 204 860 184 826 179 L790 176 L380 176 C300 176 200 160 112 146 L104 156 L150 170 '
       'L390 288 L820 288 C856 288 880 266 880 236 Z')


def side():
    k = KEY
    o = [SVG.format(c=''), nb.sky(k, 316),
         '<path class="sk-bg" d="M330 330 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         '<ellipse class="sk-bg" cx="560" cy="318" rx="360" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop>'
         f'<stop offset="1" stop-color="{SKIN2}"></stop></linearGradient><clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # fin with the rudder, and the T-tail stabiliser with its elevator on top
    o += [path('M380 176 Q330 162 300 150 L316 176 Z', FIN, N, 1.1),
          poly([(340, 176), (200, 40), (150, 40), (126, 152)], FIN, N, 1.4),
          poly([(164, 40), (144, 40), (124, 150), (146, 152)], FIN2, N, 1),
          poly([(214, 42), (130, 33), (104, 35), (128, 46)], WING, N, 1.1),
          poly([(130, 33), (104, 35), (116, 42), (134, 42)], SURF, N, .8)]
    # fuselage, radome, flight deck windows, ramp and upper door, crew and paratroop doors
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          path('M868 194 Q854 236 868 278 L885 278 L885 194 Z', '#D9DEE1', GREY, .9),
          poly([(826, 190), (850, 188), (852, 204), (826, 206)], INK, N, .8), poly([(856, 189), (866, 193), (871, 205), (858, 205)], INK, N, .8),
          poly([(844, 234), (858, 232), (860, 246), (846, 248)], INK, N, .8),
          poly([(390, 288), (290, 239), (296, 231), (396, 281)], SKIN2, N, 1),
          poly([(290, 239), (190, 190), (196, 183), (296, 231)], '#DDE2E5', N, 1),
          path('M300 244 L306 236 M380 284 L386 276', 'none', GREY, 1),
          rect(790, 214, 22, 56, 'none', N, 1.3, 3), rect(795, 220, 12, 12, INK, 'none', 0, 3),
          rect(410, 202, 22, 68, 'none', N, 1.3, 3), rect(415, 210, 12, 12, INK, 'none', 0, 3),
          '</g>']
    # inside, dashed: cargo hold, cargo deck with rollers and tie-down rings, a truck, the ramp lowered
    o += [rect(398, 186, 390, 90, 'none', GREY, 1.2, 6, ' ' + DASH),
          path('M396 276 L788 276', 'none', GREY, 1.6, ' ' + DASH),
          ''.join(circ(x, 272, 2.6, 'none', GREY, .9) for x in range(446, 786, 34)),
          ''.join(circ(x, 266, 1.8, GREY, 'none', 0) for x in range(463, 786, 68)),
          rect(560, 214, 112, 58, 'none', GREY, 1.3, 3, ' ' + DASH),
          path('M676 272 L676 238 L698 238 L708 254 L708 272 Z', 'none', GREY, 1.3, ' ' + DASH),
          ''.join(circ(x, 272, 8, 'none', GREY, 1.2, ' ' + DASH) for x in (584, 650, 694)),
          path('M390 288 L262 316', 'none', GREY, 2, ' ' + DASH),
          rect(636, 266, 18, 14, 'none', GREY, 1.1, 2, ' ' + DASH)]
    # sponson with the main gear, nose gear
    o += [path('M470 290 L470 272 Q478 258 520 258 L622 258 Q654 260 662 278 L662 290 Q660 298 640 298 L490 298 Q470 298 470 290 Z', '#E2E6E3', N, 1.2),
          f'<ellipse cx="664" cy="282" rx="3" ry="4" fill="{DARK}"></ellipse>',
          rect(521, 286, 6, 10, GREY, N, .8), circ(524, 300, 16, DARK, N, 1), circ(524, 300, 6, LG, N, .8),
          rect(587, 286, 6, 10, GREY, N, .8), circ(590, 300, 16, DARK, N, 1), circ(590, 300, 6, LG, N, .8),
          rect(833, 284, 6, 12, GREY, N, .8), circ(836, 303, 13, DARK, N, 1), circ(836, 303, 5, LG, N, .8)]
    # the high wing end-on on its roof fairing, then the near engine nacelle and propeller
    o += [path('M500 178 Q540 164 600 160 Q660 160 700 178 Z', '#E2E6E3', N, 1.1),
          path('M540 172 C566 164 610 156 650 156 C668 157 672 168 660 172 C626 178 580 178 540 172 Z', WING, N, 1.3),
          path('M542 172 L560 172', 'none', SURF, 3), light(664, 160, GREEN, 2.6),
          path('M720 194 C712 182 698 176 680 176 L626 176 C612 180 604 196 606 210 C620 216 650 218 680 216 L712 212 Z', NAC, N, 1.4),
          path('M690 178 L690 215', 'none', GREY, .9), f'<ellipse cx="626" cy="207" rx="8" ry="5" fill="{DARK}" stroke="{N}" stroke-width=".8"></ellipse>',
          f'<ellipse cx="728" cy="195" rx="7" ry="56" fill="#8E9CA5" fill-opacity=".25"></ellipse>',
          f'<ellipse cx="728" cy="167" rx="3.5" ry="26" fill="{DARK}"></ellipse><ellipse cx="728" cy="223" rx="3.5" ry="26" fill="{DARK}"></ellipse>',
          path('M718 182 C732 186 740 192 744 195 C740 198 732 204 718 208 Z', '#E2E6E3', N, 1.1)]
    # refuelling probe, pitot tubes, lights, antennas
    o += [path('M796 177 C830 168 870 166 918 166', 'none', GREY, 4, ' stroke-linecap="round"'),
          path('M796 177 C830 168 870 166 918 166', 'none', N, .8), circ(918, 166, 3, DARK, N, .6),
          path('M848 222 L870 223', 'none', N, 1.8),
          light(500, 176, RED, 3), light(700, 288, RED, 2.6), light(106, 152, WHITE, 2.4),
          poly([(438, 177), (444, 163), (449, 163), (447, 177)], GREY, N, .8), poly([(756, 288), (761, 297), (765, 297), (763, 288)], GREY, N, .8),
          text(16, 334, 'dashed: hidden from view, and the ramp lowered', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view
TOPFUS = ('M662 170 C662 160 652 154 634 154 L420 154 C390 154 370 162 344 166 L344 174 C370 178 390 186 420 186 '
          'L634 186 C652 186 662 180 662 170 Z')


def stab_pts(s):
    return [(386, Y(2, s)), (378, Y(56, s)), (362, Y(56, s)), (356, Y(2, s))]


def nacelle(d, s):
    a, b = sorted((Y(d - 6.5, s), Y(d + 6.5, s)))
    c = Y(d, s)
    return [path(f'M472 {f(a + 3)} Q472 {f(a)} 478 {f(a)} L540 {f(a)} Q545 {f(a)} 545 {f(a + 4)} L545 {f(b - 4)} '
                 f'Q545 {f(b)} 540 {f(b)} L478 {f(b)} Q472 {f(b)} 472 {f(b - 3)} Z', NAC, N, 1.2),
            path(f'M545 {f(c - 3)} Q553 {f(c)} 545 {f(c + 3)} Z', '#E2E6E3', N, .9),
            f'<ellipse cx="549" cy="{f(c)}" rx="2.5" ry="15" fill="#8E9CA5" fill-opacity=".35"></ellipse>',
            path(f'M549 {f(c - 15)} L549 {f(c + 15)}', 'none', DARK, 2.4, ' stroke-linecap="round"')]


def top():
    o = [SVG.format(c=' class="sk-turn"'),
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
         '<path class="sk-bg" d="' + ''.join(f'M{x} 0 V340 ' for x in range(50, 1000, 100)) + ''.join(f'M0 {y} H1000 ' for y in (20, 120, 220, 320))
         + '" stroke="#B3BBBE" stroke-width="1.2"></path>',
         '<path class="sk-bg" d="M0 170 H1000" stroke="#E2B13C" stroke-width="3"></path>']
    sh = poly(wing_pts(), '#000', 'none', 0) + ''.join(poly(stab_pts(s), '#000', 'none', 0) for s in (-1, 1)) + path(TOPFUS, '#000', 'none', 0)
    o.append(f'<g class="sk-bg" transform="translate(12 14)" opacity=".13">{sh}</g>')
    # sponsons, fuselage, flight deck windows, refuelling probe, then the high wing over it
    o += [rect(468, 148, 96, 44, '#E2E6E3', N, 1.1, 10),
          path(TOPFUS, SKIN, N, 1.5), '<path d="M420 170 H620" stroke="#E3E7E9" stroke-width="10" stroke-linecap="round"></path>',
          path('M636 158 Q648 160 654 166 L646 167 Q642 163 634 162 Z', INK, 'none', 0), path('M636 182 Q648 180 654 174 L646 173 Q642 177 634 178 Z', INK, 'none', 0),
          path('M630 158 L680 158', 'none', GREY, 3.5, ' stroke-linecap="round"'), path('M630 158 L680 158', 'none', N, .7),
          poly(wing_pts(), WING, N, 1.4)]
    for s in (-1, 1):
        o += [poly(strip(18, 95, TE, 0, 8, s, 4), SURF, N, .8), poly(strip(100, 142, TE, 0, 6, s, 3), SURF2, N, .8)]
    ds = [15 + i * 95 / 6 for i in range(7)]
    o.append(poly([(LE(d) - 3, Y(d, 1)) for d in ds] + [(TE(d) + 3, Y(d, 1)) for d in reversed(ds)], '#E2B13C', GREY, 1.2, f' fill-opacity=".25" {DASH}'))
    for s in (-1, 1):
        o += nacelle(45, s) + nacelle(95, s)
    # fin, then the T-tail on top of it
    o += [poly([(420, 170), (350, 167), (344, 170), (350, 173)], FIN, N, 1)]
    for s in (-1, 1):
        o += [poly(stab_pts(s), WING, N, 1.2), poly([(364, Y(2, s)), (366, Y(54, s)), (362, Y(56, s)), (356, Y(2, s))], SURF, N, .8)]
    o += [light(560, 170, RED, 2.8), light(LE(148) - 2, Y(148, -1) + 1, RED), light(LE(148) - 2, Y(148, 1) - 1, GREEN), light(344, 170, WHITE, 2.4),
          f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(796, 26, 4, RED, "none", 0)}<text x="806" y="30">LEFT</text>'
          f'{circ(796, 316, 4, GREEN, "none", 0)}<text x="806" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views
ENG = (273, 392, 608, 727)


def wing_y(x):
    dx = abs(x - 500)
    return 186 - dx / 432 * 14, 198 - dx / 432 * 18


def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = [SVG.format(c=' class="sk-turn"'), nb.sky(k, 314),
         '<path class="sk-bg" d="M497 318 V340 M503 318 V340" stroke="#F3F0E8" stroke-width="2"></path>']
    # fin and T-tail
    o += [poly([(495, 200), (498, 64), (502, 64), (505, 200)], FIN2 if rear else FIN, N, 1.1),
          poly([(327, 58), (673, 58), (673, 66), (327, 66)], WING, N, 1)]
    if rear:
        o.append(poly([(340, 62), (660, 62), (660, 66), (340, 66)], SURF, N, .7))
        o += [prop(x, 210, 44, False) for x in ENG]
    # sponsons and gear, fuselage
    o += [f'<ellipse cx="444" cy="278" rx="24" ry="16" fill="#E2E6E3" stroke="{N}" stroke-width="1.1"></ellipse>',
          f'<ellipse cx="556" cy="278" rx="24" ry="16" fill="#E2E6E3" stroke="{N}" stroke-width="1.1"></ellipse>']
    for gx in (432, 568):
        o += [rect(gx - 3, 288, 6, 6, GREY, N, .8), rect(gx - 12, 292, 10, 22, DARK, N, .8, 3), rect(gx + 2, 292, 10, 22, DARK, N, .8, 3)]
    o.append(path('M454 214 C454 204 470 198 500 198 C530 198 546 204 546 214 L546 276 C546 288 530 292 500 292 C470 292 454 288 454 276 Z',
                  '#EEF0EE' if rear else SKIN, N, 1.6))
    o += [rect(497, 290, 6, 8, GREY, N, .8), rect(489, 294, 8, 20, DARK, N, .8, 3), rect(503, 294, 8, 20, DARK, N, .8, 3)]
    if rear:
        o += [path('M466 204 L534 204 L536 238 L464 238 Z', '#E4E8EA', N, 1.1),
              path('M462 240 L538 240 L538 284 C520 288 480 288 462 284 Z', '#DDE2E5', N, 1.2),
              path('M470 252 H530 M470 264 H530 M470 276 H530', 'none', GREY, .8), light(500, 216, WHITE, 2.4)]
    else:
        o += [f'<ellipse cx="500" cy="258" rx="30" ry="26" fill="#D9DEE1" stroke="{GREY}" stroke-width=".9"></ellipse>',
              poly([(482, 210), (498, 210), (498, 222), (480, 223)], INK, N, .8), poly([(502, 210), (518, 210), (520, 223), (502, 222)], INK, N, .8),
              poly([(466, 214), (478, 212), (477, 224), (462, 226)], INK, N, .8), poly([(522, 212), (534, 214), (538, 226), (523, 224)], INK, N, .8),
              path('M456 242 L446 243 M544 242 L554 243', 'none', N, 1.6),
              circ(530, 196, 4, GREY, N, 1)]
    # the high wing on the roof, flaps and ailerons from behind
    o.append(f'<ellipse cx="500" cy="196" rx="44" ry="10" fill="#E2E6E3" stroke="{N}" stroke-width="1.1"></ellipse>')
    for s in (-1, 1):
        o.append(poly([(500, 186), (500 + s * 432, 172), (500 + s * 432, 180), (500, 198)], WING, N, 1.3))
        if rear:
            for xa, xb, c in ((50, 330, SURF), (340, 420, SURF2)):
                a, b = 500 + s * xa, 500 + s * xb
                la, lb = wing_y(a)[1], wing_y(b)[1]
                o.append(poly([(a, la - 4), (b, lb - 3), (b, lb), (a, la)], c, N, .8))
    for cx in ENG:
        y = wing_y(cx)[1]
        o.append(f'<ellipse cx="{cx}" cy="{f(y + 16)}" rx="15" ry="20" fill="{NAC}" stroke="{N}" stroke-width="1.3"></ellipse>')
        if rear:
            o.append(f'<ellipse cx="{cx}" cy="{f(y + 26)}" rx="7" ry="5" fill="{DARK}" stroke="{N}" stroke-width=".8"></ellipse>')
    if not rear:
        o += [prop(x, 210, 44, True) for x in ENG]
    o += [light(68, 176, RED if rear else GREEN), light(932, 176, GREEN if rear else RED), light(500, 56, RED, 2.6),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
NBT = {n: p for n, _, p, _ in nb.PARTS}
TPT = {n: p for n, _, p, _ in tp.PARTS}
PARTS = [
    (1, 'Radome', NBT[1], (856, 196, 26, 80, (940, 250), (874, 250))),
    (2, 'Flight deck', 'Two pilots sit up front, high above the hold. Extra windows low down beside their feet show the ground right under the nose, which helps when landing on a short, rough strip.',
     (800, 180, 72, 40, (836, 200), None)),
    (3, 'Refuelling probe', 'A long tube above the nose. In flight the aircraft pushes it into a hose trailed behind a tanker aircraft, takes on fuel and flies on without landing.',
     (796, 160, 124, 18, (930, 130), (912, 166))),
    (4, 'Crew door', 'A door on the left side behind the flight deck, for the crew. On many transports it opens down and has the steps built into it.',
     (790, 214, 22, 56, (801, 250), None)),
    (5, 'Cargo hold', 'One long room with no seats fixed in it, about 3 m wide and as high, and as long as a city bus. It can carry vehicles, pallets, about 90 soldiers on fold-down seats along the walls, or stretchers for the injured.',
     (398, 186, 390, 90, (500, 205), None)),
    (6, 'Cargo deck', 'A very strong floor with rows of rollers that can be flipped up, so pallets slide in and out easily, and rings every half metre to tie the load down. It sits only about 1 m above the ground, the height of a truck bed.',
     (396, 266, 392, 14, (760, 272), None)),
    (7, 'Vehicle', 'Trucks, ambulances and other vehicles drive straight in up the ramp and are chained to the floor, so they cannot shift when the aircraft brakes or turns.',
     (560, 214, 148, 64, (610, 244), None)),
    (8, 'Rear ramp', 'The back of the hold opens down to the ground and becomes a ramp, so vehicles drive in and out and loads roll off. It can also be opened in flight, level with the floor, to drop loads by parachute.',
     (290, 239, 100, 49, (300, 300), (340, 264))),
    (9, 'Upper ramp door', 'The door above the ramp. It swings up into the tail to make the opening tall enough for big vehicles and for loads that leave by parachute.',
     (190, 190, 100, 49, (230, 260), (240, 214))),
    (10, 'Paratroop doors', 'A door on each side at the back of the hold, just ahead of the ramp. Parachutists jump through them in a line, one every second or so; a deflector in front of the door shields them from the airflow.',
     (408, 200, 24, 70, (420, 235), None)),
    (11, 'Wing', 'A straight wing on top of the fuselage, a high wing. It keeps the engines and propellers high above stones and dust on rough strips, and leaves the hold one long, low tube underneath.',
     (540, 154, 134, 24, (600, 120), (600, 164))),
    (12, 'Engines (turboprop)', 'Four gas turbines, each turning a propeller through a gearbox. Turboprops pull hard at low speed, which lets a heavy aircraft take off from a short strip, and they burn less fuel than jets on the way there.',
     (604, 174, 116, 44, (660, 196), None)),
    (13, 'Propellers', 'Six to eight curved blades on each engine, made of composite. Their angle changes in flight to keep the engine at its best speed, and on landing they reverse to stop the aircraft in a short distance.',
     (720, 138, 16, 114, (760, 130), (730, 150))),
    (14, 'Fuel tanks', TPT[18], None),
    (15, 'Flaps', NBT[23], None),
    (16, 'Ailerons', NBT[24], None),
    (17, 'Main landing gear', 'Two rows of big, soft tyres one behind the other on each side. They spread the weight, so the aircraft can land on grass, sand or gravel without sinking in.',
     (504, 282, 106, 34, (557, 300), None)),
    (18, 'Landing gear sponsons', 'Bulges on the lower sides of the fuselage that hold the main gear when it folds up. Keeping the gear outside the hold leaves the floor flat and low.',
     (470, 258, 192, 40, (500, 276), None)),
    (19, 'Nose landing gear', 'Two wheels under the flight deck, steered from the cockpit. Like the main gear it is built strong enough for bumpy, unpaved strips.',
     (822, 284, 28, 32, (880, 306), (840, 300))),
    (20, 'Vertical stabiliser (fin)', NBT[29], (150, 40, 190, 136, (230, 110), None)),
    (21, 'Rudder', 'The hinged back part of the fin, moved with pedals. It swings the nose left or right. It is large on a four-engine propeller aircraft, to keep it straight if an outer engine stops.',
     (124, 40, 40, 112, (148, 100), None)),
    (22, 'Horizontal stabiliser (T-tail)', 'On this aircraft the horizontal stabiliser sits on top of the fin, a T-tail. Up there it is clear of the turbulent air from the wing and propellers, and clear of the open ramp and of loads leaving the hold.',
     (104, 30, 110, 18, (260, 30), (200, 41))),
    (23, 'Elevators', NBT[28], (102, 30, 34, 14, (60, 30), (112, 37))),
    (24, 'Auxiliary power unit (APU)', 'A small turbine in the front of the left sponson. It gives electricity and air on the ground, starts the engines, and powers the ramp and the cargo systems at airfields with no help on the ground.',
     (634, 262, 24, 22, (690, 300), (646, 272))),
    (25, 'Pitot tubes', NBT[3], (846, 216, 26, 12, (900, 200), (858, 222))),
    (26, 'Anti-collision beacons', TPT[27], (490, 166, 20, 20, (480, 140), (500, 176))),
    (27, 'Navigation lights', NBT[35], (98, 144, 16, 16, (60, 90), (106, 152))),
    (28, 'Antennas', TPT[29], (434, 160, 18, 18, (420, 140), (442, 170))),
    (29, 'Fuselage', 'The body of the aircraft, almost square inside to fit vehicles, with the floor low and the back swept up to make room for the ramp. It is pressurised, but the hold is often kept cooler and noisier than an airliner cabin.',
     (300, 176, 490, 112, (350, 200), None)),
]
DESC = {n: p for n, _, p, _ in PARTS}

TOP = [
    (11, 486, 20, 36, 130, (505, 45), None, None),
    (14, 486, 185, 36, 95, (505, 240), None, None),
    (15, 488, 80, 16, 72, (470, 110), (496, 110), None),
    (16, 492, 28, 14, 44, (460, 40), (498, 48), None),
    (12, 472, 118, 74, 14, (560, 100), (530, 125), None),
    (13, 544, 58, 10, 34, (590, 50), (549, 66), None),
    (22, 354, 113, 34, 114, (330, 100), (370, 130), None),
    (23, 354, 172, 14, 56, (330, 240), (360, 210), None),
    (18, 468, 186, 96, 8, (600, 230), (530, 190), 'From above, the sponsons stick out a little on each side of the fuselage, under the wing.'),
    (3, 628, 154, 54, 8, (700, 130), (676, 158), None),
    (2, 632, 156, 24, 28, (680, 200), (648, 178), None),
    (26, 552, 162, 16, 16, (600, 170), (560, 170), None),
    (27, 504, 16, 16, 16, (560, 24), (512, 23), None),
    (29, 344, 154, 318, 32, (430, 170), None, None),
    (1, 650, 158, 14, 24, (720, 170), (660, 170), None),
]
FRONT = [
    (1, 470, 232, 60, 52, (500, 262), None, None),
    (2, 460, 206, 80, 22, (440, 150), (476, 216), None),
    (3, 522, 188, 16, 16, (560, 150), (530, 196), 'Seen from ahead, the refuelling probe is a short tube above the flight deck, on the left side.'),
    (11, 60, 166, 380, 34, (150, 179), None, None),
    (13, 348, 166, 88, 88, (330, 280), (370, 240), 'Seen from ahead, the four propellers are discs of spinning blades, wider than the fuselage is tall. The inner and outer pairs never overlap.'),
    (17, 418, 288, 30, 26, (380, 300), (432, 300), None),
    (18, 532, 262, 50, 34, (620, 290), (576, 280), None),
    (19, 486, 288, 28, 26, (500, 304), None, None),
    (22, 327, 56, 346, 12, (380, 34), (380, 62), None),
    (20, 494, 64, 12, 132, (540, 110), (503, 110), None),
    (27, 58, 166, 20, 20, (60, 130), (68, 176), None),
]
REAR = [
    (8, 462, 240, 76, 46, (500, 262), None, 'From behind you see the ramp, closed, and the upper door above it. Together they are the back wall of the hold, and both open in flight for airdrops.'),
    (9, 464, 204, 72, 34, (560, 150), (520, 220), None),
    (15, 170, 168, 280, 24, (300, 130), (300, 184), None),
    (16, 80, 166, 90, 20, (110, 130), (120, 180), None),
    (23, 340, 58, 320, 10, (380, 34), (380, 64), None),
    (21, 494, 64, 12, 132, (540, 110), (502, 110), None),
    (12, 590, 190, 36, 48, (660, 290), (608, 222), None),
    (13, 683, 166, 88, 88, (800, 270), (740, 240), None),
    (17, 552, 288, 30, 26, (600, 302), (568, 300), None),
    (27, 58, 166, 20, 20, (60, 90), (68, 176), None),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('rear-ramp', 'Airframe', 'Rear ramp', 'A door in the underside of the tail that opens down to the ground, so vehicles can drive into the hold and cargo can be rolled in and out. Military transports and some freighters have one.', [KEY, 'side', 8], ['ramp', 'rear ramp']),
    ('stol', 'Size and speed', 'Short take-off and landing (STOL)', 'Being able to take off and land in a short distance, often on grass or gravel. It needs a wing that lifts well at low speed, powerful engines and strong, soft landing gear.', [KEY, 'side', 17], ['STOL', 'short take-off', 'short strip', 'rough strips']),
    ('loadmaster', 'Airport and safety', 'Loadmaster', 'The crew member in charge of the cargo: where each load goes so the aircraft is balanced, how it is tied down, and opening the ramp for airdrops.', [KEY, 'side', 5], ['loadmaster']),
    ('airdrop', 'Airport and safety', 'Airdrop', 'Delivering supplies or people by parachute from an aircraft in flight, usually through the open rear ramp or the side doors, where no runway is available.', [KEY, 'side', 10], ['airdrop', 'airdrops', 'by parachute']),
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
    facts = [['Length', 'about 30 m'], ['Wingspan', 'about 40 m'], ['Height', 'about 11.5 m'], ['Crew', 'two pilots and a loadmaster'],
             ['Engines', 'four turboprops'], ['Payload', 'about 20 t'], ['Cruise speed', 'about 550 to 650 km/h'],
             ['Range', 'about 4,000 km with 20 t'], ['MTOW', 'about 70 to 80 t'], ['Examples', 'Lockheed C-130 Hercules, Airbus A400M']]
    js = lambda v: json.dumps(v, ensure_ascii=False)
    return (f"{{ id: '{KEY}', /*views*/views: {json.dumps(views, ensure_ascii=False, separators=(',', ':'))},/*end*/ group: 'cargo', "
            f"label: {js('Military transport')}, title: {js('Military transport (airlifter)')}, kicker: {js('Cargo and military aircraft')},\n"
            f"  intro: {js('A big, tough transport built to carry vehicles, supplies and people to places without a proper airport. Its high wing, four turboprops and soft tyres let it land on about 1 km of grass or gravel, and the ramp in its tail lets trucks drive straight in. It also flies relief supplies to disaster areas.')},\n"
            f"  facts: {js(facts)},\n"
            f"  list: {js([x[1] for x in PARTS])},\n"
            "  spots: [\n" + ',\n'.join('  ' + js(z) for z in spots) + '] },')


if __name__ == '__main__':
    hc.KEY, hc.side, hc.end, hc.top, hc.entry, hc.TERMS = KEY, side, end, top, entry, TERMS
    tp.PARTS, tp.VIEWS, tp.TERMS = PARTS, VIEWS, TERMS
    bad = tp.check()
    hc.install(30)
    print(f'{KEY} written: {len(PARTS)} parts, {sum(1 for p in PARTS if p[3])} on the side view, '
          + ', '.join(f'{len(r)} {v}' for v, r in VIEWS.items()) + f', {len(TERMS)} glossary terms' + (f'; {bad} problems' if bad else ''))
