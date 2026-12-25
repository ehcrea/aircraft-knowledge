"""Firefighting water bomber, an amphibian (SHIPS entry 'waterbomber', group 'cargo'): side, top, front and rear
views, its parts, and the glossary terms it adds.

    python3 tools/drawings/waterbomber.py

Writes the drawings, the SHIPS entry, the glossary terms and its length between markers in the design file, through
bizjet.run() and helicopter.py's installer. Helpers and colours come from narrowbody.py, the propeller from
airlifter.py.

A generic amphibian with a boat hull, a high wing on a pylon, two turboprops, wingtip floats and a cruciform tail,
drawn for this site: no markings, not traced from any drawing. Side view: nose to the right, about 32 units to the
metre. Top view: its own scale. Front and rear views: about 30 units to the metre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrowbody as nb  # noqa: E402
import turboprop as tp  # noqa: E402
import airlifter as al  # noqa: E402
import bizjet as bj  # noqa: E402
from narrowbody import (f, path, poly, rect, circ, text, light, badge, sides,  # noqa: E402
                        N, INK, GREY, LG, DARK, SKIN, SKIN2, WING, SURF, SURF2, NAC, FIN, FIN2,
                        RED, GREEN, WHITE, CONCRETE, DASH)

KEY = 'waterbomber'
SVG = bj.SVG
WATER = '#4F86C6'
Y = tp.Y


# ====================================================================== side view
FUS = ('M804 236 C804 212 786 194 760 190 L700 186 L330 186 C280 186 230 180 176 172 L170 182 C230 206 280 236 330 262 '
       'L540 280 L540 290 L760 290 C786 288 804 266 804 236 Z')


def side():
    k = KEY
    o = [SVG.format(c=''), nb.sky(k, 316),
         '<path class="sk-bg" d="M260 330 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         '<ellipse class="sk-bg" cx="560" cy="318" rx="300" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop>'
         f'<stop offset="1" stop-color="{SKIN2}"></stop></linearGradient><clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # fin and rudder; the horizontal stabiliser halfway up the fin (a cruciform tail)
    o += [poly([(330, 188), (230, 40), (190, 40), (178, 178)], FIN, N, 1.4),
          poly([(206, 40), (190, 40), (178, 176), (198, 178)], FIN2, N, 1),
          poly([(280, 110), (190, 104), (166, 106), (188, 116)], WING, N, 1.1),
          poly([(190, 104), (166, 106), (176, 113), (194, 113)], SURF, N, .8)]
    # the hull, with the step, spray rail, flight deck windows and the bow hatch
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          path('M300 276 L540 284 L540 292 L780 292 L780 300 L280 300 Z', '#B9C3C9', 'none', 0),
          poly([(752, 196), (776, 200), (786, 214), (752, 214)], INK, N, .8), poly([(718, 194), (746, 195), (746, 214), (718, 214)], INK, N, .8),
          '<path d="M172 214 L800 214" stroke="#C9D3DA" stroke-width="1"></path>', '</g>',
          path('M540 280 L540 290', 'none', N, 2.4),
          path('M804 250 C784 266 744 276 700 280', 'none', N, 1.4), path('M800 254 C782 268 744 278 700 282', 'none', GREY, 2),
          rect(766, 188, 18, 5, GREY, N, .7, 1.5), rect(792, 200, 5, 6, DARK, N, .6, 1)]
    # inside, dashed: water tanks, foam tank, main gear bay; drop doors and the water scoop under the hull
    o += [rect(560, 228, 130, 50, WATER, GREY, 1.2, 5, f' fill-opacity=".22" {DASH}'),
          rect(700, 236, 26, 34, 'none', GREY, 1.2, 3, ' ' + DASH),
          rect(556, 248, 24, 30, 'none', GREY, 1.1, 3, ' ' + DASH),
          path('M572 289 H620 M630 289 H680', 'none', DARK, 3),
          poly([(522, 280), (528, 298), (536, 298), (534, 280)], DARK, N, .8)]
    # landing gear: nose gear in the bow, main gear out of the hull side
    o += [rect(737, 288, 6, 10, GREY, N, .8), circ(740, 304, 11, DARK, N, 1), circ(740, 304, 4, LG, N, .8),
          path('M572 262 L556 292', 'none', GREY, 5), path('M572 262 L556 292', 'none', N, .8),
          circ(552, 302, 14, DARK, N, 1), circ(552, 302, 5, LG, N, .8)]
    # wing pylon, the wing end-on, the near wingtip float and its struts, then the near engine and propeller
    o += [path('M520 186 Q540 150 580 146 L640 146 Q668 150 680 186 Z', SKIN2, N, 1.2),
          path('M540 150 C560 140 610 134 650 134 C668 135 670 148 656 150 C620 156 580 156 540 150 Z', WING, N, 1.3),
          path('M542 150 L562 150', 'none', SURF, 3), light(664, 138, GREEN, 2.4),
          path('M600 156 L606 206 M630 156 L626 206', 'none', GREY, 3),
          path('M560 212 Q566 203 590 203 L640 205 Q658 210 650 216 L590 223 Q566 223 560 212 Z', '#E2E6E3', N, 1.1),
          path('M700 150 C692 140 678 134 660 134 L590 134 C582 140 578 152 580 164 C594 172 620 172 650 170 L692 166 Z', NAC, N, 1.4),
          path('M660 136 L660 170', 'none', GREY, .9), f'<ellipse cx="604" cy="166" rx="7" ry="4" fill="{DARK}"></ellipse>',
          f'<ellipse cx="708" cy="152" rx="6" ry="62" fill="#8E9CA5" fill-opacity=".25"></ellipse>',
          f'<ellipse cx="708" cy="122" rx="3.5" ry="28" fill="{DARK}"></ellipse><ellipse cx="708" cy="182" rx="3.5" ry="28" fill="{DARK}"></ellipse>',
          path('M698 140 C710 144 718 149 722 152 C718 155 710 160 698 164 Z', '#E2E6E3', N, 1.1)]
    # beacons, lights, antenna
    o += [light(210, 40, RED, 3), light(450, 276, RED, 2.4), light(172, 178, WHITE, 2.4),
          poly([(456, 187), (461, 174), (466, 174), (464, 187)], GREY, N, .8),
          text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view
def LE(d):
    return 560 if d < 70 else 560 - (d - 70) * 0.12


def TE(d):
    return 522 if d < 70 else 522 + (d - 70) * 0.1


def strip(d0, d1, edge, off0, off1, s, steps=4):
    ds = [d0 + (d1 - d0) * i / steps for i in range(steps + 1)]
    return [(edge(d) + off0, Y(d, s)) for d in ds] + [(edge(d) + off1, Y(d, s)) for d in reversed(ds)]


def wing_pts():
    ds = (148, 70)
    return ([(LE(d), Y(d, -1)) for d in ds] + [(LE(d), Y(d, 1)) for d in reversed(ds)]
            + [(TE(d), Y(d, 1)) for d in ds] + [(TE(d), Y(d, -1)) for d in reversed(ds)])


def stab_pts(s):
    return [(434, Y(3, s)), (428, Y(50, s)), (410, Y(50, s)), (408, Y(3, s))]


TOPFUS = ('M640 170 C640 162 632 157 618 157 L470 157 C440 158 420 164 402 168 L400 170 L402 172 C420 176 440 182 470 183 '
          'L618 183 C632 183 640 178 640 170 Z')


def top():
    o = [SVG.format(c=' class="sk-turn"'),
         '<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="#6F9BB8"></rect>',
         '<path class="sk-bg" d="M0 80 Q250 70 500 80 T1000 80 M0 260 Q250 250 500 260 T1000 260" stroke="#86ADC6" stroke-width="3" fill="none"></path>']
    sh = poly(wing_pts(), '#000', 'none', 0) + ''.join(poly(stab_pts(s), '#000', 'none', 0) for s in (-1, 1)) + path(TOPFUS, '#000', 'none', 0)
    o.append(f'<g class="sk-bg" transform="translate(12 14)" opacity=".13">{sh}</g>')
    # floats under the wingtips (dashed), hull with the water tanks, windscreen, stabiliser
    for s in (-1, 1):
        a, b = sorted((Y(126, s), Y(134, s)))
        o.append(rect(515, a, 62, b - a, 'none', GREY, 1.2, 4, ' ' + DASH))
    o += [path(TOPFUS, SKIN, N, 1.5), rect(560, 161, 58, 18, WATER, GREY, 1.1, 4, f' fill-opacity=".25" {DASH}'),
          path('M620 160 Q632 162 637 167 L630 168 Q626 164 618 163 Z', INK, 'none', 0), path('M620 180 Q632 178 637 173 L630 172 Q626 176 618 177 Z', INK, 'none', 0),
          poly([(470, 170), (406, 168), (400, 170), (406, 172)], FIN, N, 1)]
    for s in (-1, 1):
        o += [poly(stab_pts(s), WING, N, 1.2), poly([(414, Y(3, s)), (414, Y(49, s)), (410, Y(50, s)), (408, Y(3, s))], SURF, N, .8)]
    # the high wing over the hull, flaps, ailerons, engines and propellers
    o.append(poly(wing_pts(), WING, N, 1.4))
    for s in (-1, 1):
        o += [poly(strip(14, 68, TE, 0, 8, s), SURF, N, .8), poly(strip(76, 144, TE, 0, 6, s), SURF2, N, .8)]
        a, b = sorted((Y(33, s), Y(47, s)))
        c = Y(40, s)
        o += [path(f'M510 {f(a + 3)} Q510 {f(a)} 516 {f(a)} L594 {f(a)} Q600 {f(a)} 600 {f(a + 4)} L600 {f(b - 4)} Q600 {f(b)} 594 {f(b)} L516 {f(b)} '
                   f'Q510 {f(b)} 510 {f(b - 3)} Z', NAC, N, 1.2),
              path(f'M600 {f(c - 3)} Q608 {f(c)} 600 {f(c + 3)} Z', '#E2E6E3', N, .9),
              f'<ellipse cx="605" cy="{f(c)}" rx="2.5" ry="24" fill="#8E9CA5" fill-opacity=".35"></ellipse>',
              path(f'M605 {f(c - 24)} L605 {f(c + 24)}', 'none', DARK, 2.4, ' stroke-linecap="round"')]
    o += [light(540, 170, RED, 2.6), light(LE(148) - 1, Y(148, -1) + 1, RED), light(LE(148) - 1, Y(148, 1) - 1, GREEN), light(400, 170, WHITE, 2.4),
          f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="#F3F0E8">{circ(796, 26, 4, RED, "none", 0)}<text x="806" y="30">LEFT</text>'
          f'{circ(796, 316, 4, GREEN, "none", 0)}<text x="806" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11, fill='#F3F0E8'), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views
ENG = (365, 635)


def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = [SVG.format(c=' class="sk-turn"'), nb.sky(k, 314)]
    # fin and the stabiliser across it
    o += [poly([(495, 196), (498, 40), (502, 40), (505, 196)], FIN2 if rear else FIN, N, 1.1),
          rect(337, 106, 326, 7, WING, N, 1)]
    if rear:
        o.append(rect(345, 110, 310, 3, SURF, N, .6))
        o += [al.prop(x, 156, 60, False) for x in ENG]
    # wingtip floats on their struts, landing gear, the hull with its V-shaped bottom
    for cx in (110, 890):
        o += [path(f'M{cx - 10} 156 L{cx - 6} 230 M{cx + 10} 156 L{cx + 6} 230', 'none', GREY, 3),
              f'<ellipse cx="{cx}" cy="240" rx="20" ry="12" fill="#E2E6E3" stroke="{N}" stroke-width="1.1"></ellipse>']
    o += [rect(497, 290, 6, 6, GREY, N, .8), rect(493, 294, 14, 20, DARK, N, .8, 4)]
    for s in (-1, 1):
        o += [path(f'M{500 + s * 36} 262 L{500 + s * 70} 292', 'none', GREY, 5), rect(500 + s * 70 - 7, 290, 14, 24, DARK, N, .8, 4)]
    o += [path('M461 210 C461 200 476 196 500 196 C524 196 539 200 539 210 L539 266 L500 290 L461 266 Z', '#EEF0EE' if rear else SKIN, N, 1.6),
          path('M461 266 L450 272 M539 266 L550 272', 'none', N, 2),
          path('M478 196 L484 156 L516 156 L522 196 Z', SKIN2, N, 1.2)]
    if not rear:
        o += [poly([(470, 204), (498, 202), (498, 220), (466, 222)], INK, N, .8), poly([(530, 204), (502, 202), (502, 220), (534, 222)], INK, N, .8)]
    else:
        o.append(light(500, 182, WHITE, 2.4))
    # the wing on its pylon, flaps and ailerons from behind, nacelles
    o.append(rect(70, 146, 860, 10, WING, N, 1.3))
    if rear:
        for s in (-1, 1):
            for xa, xb, c in ((40, 260, SURF), (280, 420, SURF2)):
                a, b = sorted((500 + s * xa, 500 + s * xb))
                o.append(rect(a, 153, b - a, 3, c, N, .6))
    for cx in ENG:
        o.append(f'<ellipse cx="{cx}" cy="160" rx="18" ry="22" fill="{NAC}" stroke="{N}" stroke-width="1.3"></ellipse>')
        if rear:
            o.append(f'<ellipse cx="{cx}" cy="170" rx="8" ry="5" fill="{DARK}" stroke="{N}" stroke-width=".8"></ellipse>')
    if not rear:
        o += [al.prop(x, 156, 60, True) for x in ENG]
    o += [light(500, 40, RED, 2.6), light(72, 151, RED if rear else GREEN), light(928, 151, GREEN if rear else RED),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
NBT = {n: p for n, _, p, _ in nb.PARTS}
TPT = {n: p for n, _, p, _ in tp.PARTS}
PARTS = [
    (1, 'Boat hull', 'The lower fuselage is shaped like the bottom of a speedboat, with a sharp V under the nose to cut through waves. The aircraft floats on it, takes off and lands on it, and skims across the water on it to fill its tanks.',
     (330, 186, 470, 104, (450, 240), None)),
    (2, 'Hull step', 'A sudden notch in the bottom of the hull, behind the middle. It lets air in under the back of the hull, which breaks the suction of the water, so the aircraft can rise onto the front of the hull and speed up to take off.',
     (532, 276, 16, 18, (520, 320), (540, 286))),
    (3, 'Spray rails', 'Strips along the sides of the bow that throw the spray outward and down, away from the propellers, the engines and the windscreen.',
     (700, 248, 104, 34, (850, 280), (790, 262))),
    (4, 'Wingtip floats', 'A small float under each wingtip. On the water the aircraft rests on the hull and one of the floats, which stops a wingtip from dipping into the water and keeps it upright in a turn.',
     (558, 202, 98, 22, (610, 213), None)),
    (5, 'Water scoops', 'Two small hinged scoops under the hull, just behind the step. Skimming the lake at about 130 km/h, the pilot lowers them, and the speed rams water up into the tanks.',
     (520, 280, 18, 20, (480, 310), (530, 292))),
    (6, 'Water tanks', 'Tanks in the middle of the hull that hold about 6,000 litres, 6 t of water. A filling takes about 12 seconds on the water, so one lake near a fire can be used again and again, a drop every ten minutes or so.',
     (560, 228, 130, 50, (640, 250), None)),
    (7, 'Drop doors', 'Doors under the tanks that open in a fraction of a second over the fire. The pilot chooses to drop all the water at once on a hot spot, or in turn to lay a long line ahead of the flames.',
     (568, 284, 114, 8, (640, 318), (650, 289))),
    (8, 'Foam tank', 'A small tank of foam concentrate. A little is mixed into the water in the tanks after each filling, so it sticks to plants and soaks into them better.',
     (700, 236, 26, 34, (713, 253), None)),
    (9, 'Nose landing gear', 'Two wheels that fold up into the bow, behind watertight doors. With the wheels down the aircraft can land on a runway; with them up it lands on water.',
     (726, 286, 28, 30, (780, 310), (744, 302))),
    (10, 'Main landing gear', 'Legs that fold up into wells in the sides of the hull. For a water landing they must be up: a wheel touching the water would flip the aircraft over, so the pilots check them carefully.',
     (536, 248, 44, 68, (556, 306), None)),
    (11, 'Bow hatch and mooring point', 'A hatch on top of the nose and a ring at the bow. On the water, a crew member climbs out through the hatch to tie the aircraft to a buoy or a jetty, like a boat.',
     (764, 184, 36, 24, (800, 160), (776, 190))),
    (12, 'Cockpit', 'Two pilots side by side, with big windows. They fly low over hills and water in smoke and turbulence, so the view matters a lot; the drop is aimed by eye.',
     (716, 192, 72, 26, (732, 205), None)),
    (13, 'Wing', 'A straight wing on a pylon above the hull, a high wing. Up there it keeps the engines, propellers and flaps clear of the spray.',
     (538, 132, 134, 24, (520, 110), (560, 145))),
    (14, 'Engines (turboprop)', TPT[11], (578, 134, 124, 38, (630, 152), None)),
    (15, 'Propellers', 'Large propellers with six blades, mounted high, where little spray reaches them. Their tips are tough, as spray wears them away like sandpaper.',
     (700, 90, 16, 124, (750, 100), (710, 120))),
    (16, 'Flaps', NBT[23], None),
    (17, 'Ailerons', NBT[24], None),
    (18, 'Vertical stabiliser (fin)', NBT[29], (180, 40, 150, 148, (240, 150), None)),
    (19, 'Rudder', NBT[30], (176, 40, 30, 140, (190, 80), None)),
    (20, 'Horizontal stabiliser', 'The small wing at the tail, set halfway up the fin, a cruciform tail. It stays high above the spray thrown up by the hull.',
     (164, 102, 118, 16, (320, 96), (270, 111))),
    (21, 'Elevators', NBT[28], (164, 102, 32, 14, (120, 120), (176, 109))),
    (22, 'Antennas', TPT[29], (454, 172, 14, 16, (460, 150), (461, 180))),
    (23, 'Navigation lights', NBT[35], (164, 170, 16, 16, (120, 200), (172, 178))),
    (24, 'Anti-collision beacons', NBT[34], (202, 32, 16, 16, (260, 26), (210, 40))),
]
DESC = {n: p for n, _, p, _ in PARTS}

TOP = [
    (13, 520, 22, 44, 130, (540, 95), None, None),
    (14, 510, 122, 92, 16, (580, 100), (560, 130), None),
    (15, 600, 104, 10, 52, (650, 100), (605, 115), None),
    (16, 520, 100, 14, 56, (470, 130), (526, 140), None),
    (17, 520, 24, 14, 70, (470, 60), (526, 60), None),
    (4, 512, 294, 66, 12, (600, 310), (575, 300), 'From above, the floats are hidden under the wingtips, far out, where they best stop the wing from tipping into the water.'),
    (6, 560, 160, 60, 20, (590, 170), None, None),
    (12, 618, 158, 20, 24, (680, 190), (630, 176), None),
    (1, 420, 160, 100, 20, (470, 170), None, None),
    (20, 408, 172, 26, 50, (380, 250), (420, 210), None),
    (21, 406, 120, 10, 48, (380, 100), (410, 140), None),
    (23, 530, 310, 30, 16, (480, 320), (540, 317), None),
    (24, 532, 162, 16, 16, (540, 220), (540, 170), None),
]
FRONT = [
    (1, 461, 196, 78, 94, (500, 250), None, 'From ahead you see the V-shaped bottom of the hull, which cuts into the water like the bow of a boat.'),
    (3, 444, 260, 22, 16, (400, 300), (452, 270), None),
    (4, 88, 226, 44, 28, (110, 285), (110, 248), None),
    (13, 140, 144, 300, 14, (250, 151), None, None),
    (15, 573, 94, 124, 124, (720, 260), (680, 190), None),
    (12, 464, 200, 72, 24, (430, 180), (476, 212), None),
    (9, 490, 288, 20, 26, (500, 302), None, None),
    (10, 556, 286, 30, 28, (620, 300), (572, 300), None),
    (18, 494, 40, 12, 156, (540, 70), (502, 70), None),
    (20, 337, 104, 326, 10, (300, 90), (345, 110), None),
    (23, 60, 140, 22, 22, (60, 110), (71, 150), None),
]
REAR = [
    (1, 461, 196, 78, 94, (500, 250), None, None),
    (16, 540, 150, 220, 8, (720, 220), (720, 154), None),
    (17, 780, 150, 140, 8, (850, 190), (850, 154), None),
    (4, 868, 226, 44, 28, (930, 285), (890, 248), None),
    (19, 494, 40, 12, 156, (540, 70), (502, 70), None),
    (21, 337, 104, 326, 10, (300, 90), (345, 110), None),
    (24, 492, 32, 16, 16, (450, 30), (500, 40), None),
    (14, 347, 138, 36, 44, (300, 220), (360, 172), 'From behind you see the round engine exhausts under the wing, with the propellers turning in front of them.'),
    (23, 60, 140, 22, 22, (60, 110), (71, 150), None),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('amphibian', 'Airframe', 'Amphibian', 'An aircraft that can take off and land both on water and on a runway: it floats on a hull or floats and has wheels that fold away.', [KEY, 'side', 1], ['amphibian', 'amphibious']),
    ('scooping', 'Airport and safety', 'Scooping', 'Filling a water bomber\'s tanks without stopping: it skims a lake at about 130 km/h with scoops lowered, takes on about 6 t of water in some 12 seconds and climbs away.', [KEY, 'side', 5], ['scooping', 'scoop', 'scoops']),
    ('hull-step', 'Airframe', 'Hull step', 'A notch across the bottom of a hull or float. Behind it the water breaks away, so the aircraft can ride on the front part, "on the step", and reach take-off speed.', [KEY, 'side', 2], ['step', 'on the step']),
]


def entry():
    return bj.hc_entry(KEY, 'cargo', 'Water bomber', 'Firefighting water bomber', 'Cargo and military aircraft',
                       'An aircraft built to fight forest fires from the air. It skims a lake or the sea to fill its tanks in seconds, flies a few minutes to the fire, drops the water and goes back for more, many times an hour. Its boat hull lets it land on water; it also has wheels for runways.',
                       [['Length', 'about 20 m'], ['Wingspan', 'about 29 m'], ['Height', 'about 9 m'], ['Crew', 'two pilots'],
                        ['Engines', 'two turboprops'], ['Water load', 'about 6 t (6,000 litres)'], ['Scoop run', 'about 12 s'],
                        ['Cruise speed', 'about 330 km/h'], ['MTOW', 'about 20 t'], ['Examples', 'Canadair CL-415, De Havilland DHC-515']],
                       PARTS, VIEWS, DESC)


if __name__ == '__main__':
    bj.run(KEY, side, end, top, entry, PARTS, VIEWS, TERMS, 20)
