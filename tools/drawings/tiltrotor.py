"""Tiltrotor (SHIPS entry 'tiltrotor', group 'rotor'): side, top, front and rear views, its parts, and the glossary
terms it adds.

    python3 tools/drawings/tiltrotor.py

Writes the four drawings, the SHIPS entry, its glossary terms and its length between markers in the design file, as
the other aircraft generators do (through bizjet.py's run() and helicopter.py's installer).

A generic tiltrotor with two proprotors on tilting nacelles at the wingtips, drawn for this site: no markings, not
traced from any drawing. Side, front and rear views: parked in helicopter mode, nacelles up (in aeroplane mode the
rotors would strike the ground), with the aeroplane-mode nacelle dashed in the side view; about 34 units to the
metre. Top view: in aeroplane mode, about 12.5 units to the metre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrowbody as nb  # noqa: E402
import bizjet as bj  # noqa: E402
import helicopter as hc  # noqa: E402
from narrowbody import (path, poly, rect, circ, text, light, badge, sides,  # noqa: E402
                        N, INK, GREY, LG, DARK, SKIN, SKIN2, WING, SURF, SURF2, NAC, LIP, FIN, FIN2,
                        RED, GREEN, WHITE, ORANGE, CONCRETE, DASH)

KEY = 'tiltrotor'
SVG = hc.SVG
BLUR = hc.BLUR
CREAM = '#E2B13C'


# ====================================================================== side view
FUS = ('M868 262 C868 238 856 220 830 212 L790 200 L700 196 L420 196 L330 198 L272 204 L270 222 L300 232 L440 290 '
       'L800 290 C840 290 868 280 868 262 Z')


def side():
    k = KEY
    o = [SVG.format(c=''), nb.sky(k, 316),
         '<path class="sk-bg" d="M190 330 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         '<ellipse class="sk-bg" cx="570" cy="318" rx="330" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop>'
         f'<stop offset="1" stop-color="{SKIN2}"></stop></linearGradient><clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # H-tail: the near fin and rudder, the stabiliser edge-on
    o += [poly([(360, 196), (268, 190), (262, 196), (350, 202)], WING, N, 1),
          poly([(326, 200), (312, 126), (282, 126), (284, 240), (300, 240)], FIN, N, 1.3),
          poly([(292, 127), (282, 126), (284, 240), (294, 240)], FIN2, N, 1)]
    # fuselage, cockpit windows, cabin windows, the side door, the rear ramp, the sponson
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          poly([(830, 214), (852, 228), (848, 236), (826, 232)], INK, N, .8), poly([(800, 204), (824, 212), (822, 230), (800, 228)], INK, N, .8),
          '<path d="M276 246 L868 246" stroke="#C9D3DA" stroke-width="1"></path>',
          poly([(302, 232), (440, 290), (452, 282), (328, 222)], SKIN2, N, 1)]
    o += [rect(x, 212, 10, 10, INK, 'none', 0, 5) for x in (500, 560, 700)]
    o += [rect(752, 212, 30, 58, 'none', N, 1.3, 4), rect(760, 218, 14, 12, INK, 'none', 0, 3),
          path('M500 262 C500 252 520 249 560 249 L680 249 C704 249 712 262 712 272 L712 292 L500 292 Z', SKIN2, N, 1.2),
          rect(520, 256, 170, 30, CREAM, GREY, 1.1, 4, f' fill-opacity=".25" {DASH}'),
          rect(450, 204, 296, 42, 'none', GREY, 1.1, 4, ' ' + DASH),
          path(''.join(f'M{x} 240 L{x} 226 L{x + 10} 226 ' for x in range(470, 740, 34)), 'none', GREY, 1, ' ' + DASH), '</g>']
    # the aeroplane-mode nacelle, dashed, and the way the nacelle tilts
    o += [rect(602, 170, 110, 46, 'none', GREY, 1.3, 16, ' ' + DASH), circ(716, 193, 8, 'none', GREY, 1.1, ' ' + DASH),
          path('M640 104 Q700 112 716 160', 'none', GREY, 1.4, ' ' + DASH), poly([(710, 156), (716, 166), (722, 155)], GREY, 'none', 0)]
    # the wing, then the near nacelle in helicopter mode, its engine (dashed), exhaust, gearbox and the proprotor
    o += [poly([(660, 188), (530, 186), (522, 194), (660, 198)], WING, N, 1.2), poly([(546, 194), (524, 194), (526, 199), (548, 199)], SURF, N, .8),
          rect(578, 98, 48, 98, NAC, N, 1.4, 14), rect(586, 118, 32, 60, 'none', GREY, 1.1, 4, ' ' + DASH),
          rect(622, 172, 7, 18, DARK, N, .8, 2), path('M582 128 H622', 'none', LIP, 2),
          rect(588, 86, 28, 14, DARK, N, 1, 4), f'<ellipse cx="602" cy="84" rx="13" ry="6" fill="#E2E6E3" stroke="{N}" stroke-width="1"></ellipse>',
          f'<ellipse cx="602" cy="82" rx="197" ry="7" fill="{BLUR}" fill-opacity=".3"></ellipse>',
          path('M405 80 L598 80 L598 84 L405 84 Z', DARK, 'none', 0, ' fill-opacity=".8"'),
          path('M606 80 L700 80 L700 84 L606 84 Z', DARK, 'none', 0, ' fill-opacity=".8"'),
          light(578, 186, GREEN, 2.6)]
    # refuelling probe, beacons, antenna, the landing gear
    o += [path('M846 236 L930 228', 'none', GREY, 3), light(470, 196, RED, 2.8), light(760, 290, RED, 2.4),
          poly([(396, 197), (402, 186), (407, 186), (406, 197)], GREY, N, .8),
          rect(597, 290, 6, 8, GREY, N, .8), circ(600, 303, 13, DARK, N, 1), circ(600, 303, 5, LG, N, .7),
          rect(817, 288, 6, 8, GREY, N, .8), circ(820, 305, 11, DARK, N, 1), circ(820, 305, 4, LG, N, .7),
          text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view (aeroplane mode)
TOPFUS = ('M610 170 C610 162 600 156 584 155 L420 155 C404 156 396 162 390 166 L390 174 C396 178 404 184 420 185 L584 185 '
          'C600 184 610 178 610 170 Z')


def top():
    o = [SVG.format(c=' class="sk-turn"'),
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
         '<path class="sk-bg" d="' + ''.join(f'M{x} 0 V340 ' for x in range(50, 1000, 100)) + ''.join(f'M0 {y} H1000 ' for y in (20, 120, 220, 320))
         + '" stroke="#B3BBBE" stroke-width="1.2"></path>',
         '<path class="sk-bg" d="M0 170 H1000" stroke="#E2B13C" stroke-width="3"></path>']
    sh = (rect(484, 82, 44, 176, '#000', 'none', 0) + path(TOPFUS, '#000', 'none', 0) + rect(392, 135, 22, 70, '#000', 'none', 0)
          + rect(486, 72, 80, 20, '#000', 'none', 0, 8) + rect(486, 248, 80, 20, '#000', 'none', 0, 8))
    o.append(f'<g class="sk-bg" transform="translate(10 12)" opacity=".13">{sh}</g>')
    # horizontal stabiliser with its elevators, and the fins at its tips
    o += [rect(392, 135, 22, 70, WING, N, 1.1), rect(392, 137, 6, 66, SURF, N, .8), rect(386, 130, 32, 6, FIN, N, 1), rect(386, 204, 32, 6, FIN, N, 1)]
    # sponsons, wing, flaperons, the cross-shaft and fuel (dashed)
    o += [rect(468, 150, 76, 40, SKIN2, N, 1.1, 14),
          rect(484, 82, 44, 176, WING, N, 1.4)]
    for y0, y1 in ((88, 120), (122, 152), (188, 218), (220, 252)):
        o.append(rect(484, y0, 9, y1 - y0, SURF2 if y0 in (88, 220) else SURF, N, .8))
    o += [path('M506 84 V256', 'none', GREY, 1.3, ' ' + DASH),
          rect(496, 192, 26, 56, CREAM, GREY, 1.1, 3, f' fill-opacity=".25" {DASH}'), rect(496, 92, 26, 56, CREAM, GREY, 1.1, 3, f' fill-opacity=".25" {DASH}')]
    # fuselage, cockpit, probe
    o += [path(TOPFUS, SKIN, N, 1.5), '<path d="M420 170 H580" stroke="#E3E7E9" stroke-width="10" stroke-linecap="round"></path>',
          path('M588 160 Q600 163 605 168 L598 169 Q594 165 586 164 Z', INK, 'none', 0), path('M588 180 Q600 177 605 172 L598 171 Q594 175 586 176 Z', INK, 'none', 0),
          path('M598 178 L644 181', 'none', GREY, 3), light(470, 170, RED, 2.6)]
    # nacelles in aeroplane mode, with the proprotors seen edge-on
    for cy in (82, 258):
        o += [rect(486, cy - 10, 80, 20, NAC, N, 1.3, 9), path(f'M552 {cy - 9} V{cy + 9}', 'none', LIP, 2),
              rect(567, cy - 73, 8, 146, BLUR, 'none', 0, 3, ' fill-opacity=".3"'),
              path(f'M569 {cy - 71} L573 {cy - 71} L573 {cy + 71} L569 {cy + 71} Z', DARK, 'none', 0, ' fill-opacity=".75"'),
              circ(571, cy, 6, '#E2E6E3', N, 1)]
    o += [light(526, 70, RED), light(526, 270, GREEN),
          f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(706, 26, 4, RED, "none", 0)}<text x="716" y="30">LEFT</text>'
          f'{circ(706, 316, 4, GREEN, "none", 0)}<text x="716" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views (helicopter mode)
NX = 238


def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = [SVG.format(c=' class="sk-turn"'), nb.sky(k, 314),
         '<path class="sk-bg" d="M497 318 V340 M503 318 V340" stroke="#F3F0E8" stroke-width="2"></path>']
    # H-tail behind the fuselage
    o += [rect(430, 192, 140, 7, WING, N, 1), rect(427, 140, 7, 98, FIN2 if rear else FIN, N, 1), rect(566, 140, 7, 98, FIN2 if rear else FIN, N, 1)]
    if rear:
        o += [rect(427, 140, 3, 98, FIN, N, .6), rect(570, 140, 3, 98, FIN, N, .6), rect(436, 197, 128, 3, SURF, N, .6)]
    # fuselage, sponsons
    body = '#EEF0EE' if rear else SKIN
    o += [f'<ellipse cx="444" cy="270" rx="16" ry="22" fill="{SKIN2}" stroke="{N}" stroke-width="1.2"></ellipse>',
          f'<ellipse cx="556" cy="270" rx="16" ry="22" fill="{SKIN2}" stroke="{N}" stroke-width="1.2"></ellipse>',
          path('M456 210 Q456 198 470 198 L530 198 Q544 198 544 210 L544 280 Q544 292 530 292 L470 292 Q456 292 456 280 Z', body, N, 1.6)]
    if rear:
        o += [rect(466, 226, 68, 60, SKIN2, N, 1.1, 4), path('M468 256 H532', 'none', GREY, .8), light(500, 214, WHITE, 2.4)]
    else:
        o += [poly([(468, 214), (498, 212), (498, 232), (464, 234)], INK, N, .9), poly([(532, 214), (502, 212), (502, 232), (536, 234)], INK, N, .9),
              circ(470, 238, 4, GREY, N, 1)]
    # the wing with the cross-shaft (dashed) and flaperons, the nacelles, proprotors and hubs
    o += [poly([(500 - NX, 188), (500 + NX, 188), (500 + NX, 200), (500 - NX, 200)], WING, N, 1.3),
          path(f'M{500 - NX + 22} 194 H{500 + NX - 22}', 'none', GREY, 1.2, ' ' + DASH)]
    if rear:
        o += [rect(290, 198, 150, 5, SURF, N, .7), rect(560, 198, 150, 5, SURF, N, .7)]
    for s in (-1, 1):
        cx = 500 + s * NX
        o += [rect(cx - 22, 100, 44, 96, NAC, N, 1.4, 14), path(f'M{cx - 20} 128 H{cx + 20}', 'none', LIP, 2)]
        if rear:
            o.append(rect(cx - 10, 176, 20, 12, DARK, N, .8, 2))
        o += [rect(cx - 14, 86, 28, 14, DARK, N, 1, 4),
              f'<ellipse cx="{cx}" cy="82" rx="197" ry="6" fill="{BLUR}" fill-opacity=".3"></ellipse>',
              path(f'M{cx - 197} 80 L{cx + 197} 80 L{cx + 197} 83 L{cx - 197} 83 Z', DARK, 'none', 0, ' fill-opacity=".75"'),
              f'<ellipse cx="{cx}" cy="84" rx="13" ry="6" fill="#E2E6E3" stroke="{N}" stroke-width="1"></ellipse>']
    # landing gear
    o += [rect(495, 292, 10, 6, GREY, N, .7), rect(489, 298, 10, 18, DARK, N, .8, 3), rect(501, 298, 10, 18, DARK, N, .8, 3)]
    for s in (-1, 1):
        gx = 500 + s * 60
        o += [rect(gx - 3, 288, 6, 10, GREY, N, .7), rect(gx - 8, 296, 16, 20, DARK, N, .8, 3)]
    o += [light(500 - NX - 22, 186, RED if rear else GREEN), light(500 + NX + 22, 186, GREEN if rear else RED), light(500, 186, RED, 2.6),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
NBT = {n: p for n, _, p, _ in nb.PARTS}
NBV = {v: {r[0]: r[7] for r in rows} for v, rows in nb.VIEWS.items()}
PARTS = [
    (1, 'Proprotors', 'Two huge three-bladed rotors, about 11.6 m across. Facing up they lift the aircraft like a helicopter\'s rotor; tilted forward they pull it along like propellers. The two turn in opposite directions, so no tail rotor is needed.',
     (405, 76, 392, 12, (460, 50), (470, 82))),
    (2, 'Proprotor hubs', 'At the top of each nacelle, a gearbox slows the engine\'s fast turning down to the rotor\'s speed, and the hub changes the pitch of the blades, as on a helicopter, to steer and to set the lift.',
     (584, 74, 36, 26, (640, 40), (604, 84))),
    (3, 'Tilting nacelles', 'The pods at the wingtips that hold the engines and rotors. They turn as a whole, from straight up for take-off and landing to straight ahead for cruise, in about 12 seconds. Dashed: the nacelle tilted forward, in aeroplane mode.',
     (578, 98, 48, 98, (540, 120), (580, 130))),
    (4, 'Engines (two turboshafts)', 'A turboshaft engine in each nacelle, tilting with it. It turns a shaft rather than making thrust from its exhaust, like a helicopter\'s engine.',
     (586, 118, 32, 60, (602, 150), None)),
    (5, 'Cross-shaft', 'A drive shaft that runs through the whole wing and joins the two rotor gearboxes. If one engine stops, the other turns both rotors, so the aircraft can still land safely.', None),
    (6, 'Wing', 'A short, thick, straight wing on top of the fuselage. In aeroplane mode it carries the weight; for parking on a ship it can swing round to lie along the fuselage, with the rotors folded.',
     (522, 186, 138, 12, (680, 150), (650, 192))),
    (7, 'Flaperons', 'Hinged surfaces along the back of the wing. In helicopter mode they drop right down, out of the way of the rotors\' downwash, which presses on the wing; in aeroplane mode they work as flaps and ailerons.', None),
    (8, 'Cockpit', 'Two pilots side by side. They fly it like a helicopter at low speed and like an aeroplane in cruise; flight computers look after the change from one to the other.',
     (796, 202, 60, 36, (826, 222), None)),
    (9, 'Refuelling probe', 'A long fixed pipe beside the nose. The aircraft can take on fuel in flight from a tanker, like a fighter, which is something few helicopters can do.',
     (846, 224, 86, 16, (950, 200), (920, 229))),
    (10, 'Cabin', 'Room for about 24 seated passengers on fold-down seats along the walls, or for cargo, or for stretchers. Because it flies as fast as an aeroplane, it carries them twice as fast as a helicopter.',
     (450, 204, 296, 42, (480, 230), None)),
    (11, 'Side door', 'A door at the front of the cabin, split in two: the upper half swings up and the lower half folds down with steps built in.',
     (752, 212, 30, 58, (767, 252), None)),
    (12, 'Rear ramp', 'The underside of the tail is a ramp that lowers to the ground, for loading cargo and a small vehicle and for people to get on and off quickly.',
     (300, 222, 152, 68, (350, 300), (372, 258))),
    (13, 'Sponsons', 'Bulges low on each side of the fuselage. They hold the main landing gear when it is folded up and the fuel tanks.',
     (500, 249, 212, 43, (540, 270), None)),
    (14, 'Main landing gear', 'Two legs, each with two wheels, that fold forward into the sponsons. They are made to take a hard landing straight down, as a helicopter sometimes has to.',
     (586, 290, 28, 28, (560, 312), (595, 303))),
    (15, 'Nose landing gear', 'Two wheels under the nose that steer on the ground and fold back into the fuselage.',
     (808, 288, 26, 30, (860, 306), (826, 305))),
    (16, 'Fuel tanks', 'Tanks in the sponsons and in the wing. Flying like an aeroplane uses much less fuel than hovering, so it can fly about 1,600 km.',
     (520, 256, 170, 30, (640, 270), None)),
    (17, 'Horizontal stabiliser', 'The small wing at the tail, with a fin at each end. It keeps the nose from pitching up and down by itself in aeroplane mode.',
     (262, 188, 98, 16, (230, 180), (300, 195))),
    (18, 'Twin fins', 'Two fins, one on each end of the stabiliser, making an H when seen from behind. They keep the aircraft pointing into the airflow in fast flight.',
     (284, 126, 42, 114, (308, 166), None)),
    (19, 'Rudders', 'A rudder on each fin. They steer in aeroplane mode; in helicopter mode the aircraft turns by tilting its two rotors in opposite directions.',
     (282, 126, 12, 114, (250, 132), (288, 140))),
    (20, 'Elevators', NBT[28], None),
    (21, 'Navigation lights', NBT[35], (570, 178, 16, 16, (520, 170), (578, 186))),
    (22, 'Anti-collision beacons', NBT[34], (460, 188, 20, 16, (430, 150), (470, 196))),
    (23, 'Antennas', 'Small blades on top of and under the fuselage for the radios, the transponder and navigation.',
     (394, 184, 16, 14, (382, 120), (402, 190))),
    (24, 'Fuselage', 'A square-sided body about 17.5 m long, with the cockpit in the nose, the cabin in the middle and the ramp under the tail.',
     (330, 198, 100, 20, (372, 210), None)),
    (25, 'Engine exhausts', 'At the back end of each nacelle. In helicopter mode they point down, so the hot gas is aimed away from the deck or the ground below.',
     (620, 170, 12, 22, (660, 232), (625, 181))),
]
DESC = {n: p for n, _, p, _ in PARTS}

TOP = [
    (1, 563, 12, 16, 140, (620, 40), (574, 40), 'From above, in aeroplane mode, each proprotor is seen edge-on: a thin line across the front of its nacelle.'),
    (2, 563, 74, 16, 16, (640, 90), (572, 82), None),
    (3, 486, 72, 80, 20, (470, 40), (500, 80), 'From above, in aeroplane mode, the nacelles point forward at the wingtips, with the rotors at their front ends.'),
    (6, 484, 88, 44, 64, (506, 120), None, None),
    (7, 484, 88, 10, 64, (440, 74), (488, 104), 'From above you see the flaperons along the back edge of the wing, two on each side.'),
    (5, 500, 188, 12, 64, (560, 228), (506, 228), 'Dashed: the cross-shaft runs through the whole wing, from one nacelle to the other.'),
    (16, 494, 190, 30, 60, (430, 250), (500, 230), None),
    (17, 392, 135, 22, 70, (340, 140), (404, 150), None),
    (18, 386, 128, 34, 10, (350, 96), (400, 133), 'From above you see the two fins at the tips of the stabiliser.'),
    (20, 390, 176, 10, 28, (340, 230), (394, 192), 'Along the back of the stabiliser, the elevators tilt the nose up or down in aeroplane mode.'),
    (8, 584, 158, 26, 24, (650, 150), (596, 166), None),
    (9, 598, 174, 48, 10, (690, 210), (630, 180), None),
    (13, 468, 186, 76, 6, (520, 306), (500, 189), 'From above, the sponsons stick out a little on each side of the fuselage, under the wing.'),
    (21, 516, 262, 20, 16, (580, 296), (526, 270), NBV['top'][35]),
]
FRONT = [
    (1, 80, 76, 380, 12, (300, 44), (300, 82), 'From ahead, in helicopter mode, both rotors spin flat, side by side above the nacelles.'),
    (2, 724, 80, 28, 24, (790, 50), (738, 90), None),
    (3, 240, 100, 44, 96, (262, 150), None, 'From ahead you see both nacelles standing up at the wingtips, in helicopter mode.'),
    (5, 300, 188, 160, 12, (380, 166), (380, 194), 'Dashed: the cross-shaft runs through the wing and joins the two rotor gearboxes.'),
    (6, 560, 186, 150, 16, (640, 166), (640, 194), None),
    (8, 462, 208, 76, 28, (500, 222), None, None),
    (9, 462, 230, 16, 16, (410, 250), (468, 238), None),
    (13, 540, 248, 32, 44, (604, 268), (562, 268), None),
    (14, 548, 288, 26, 28, (620, 306), (560, 306), None),
    (15, 486, 292, 28, 24, (446, 302), (494, 306), None),
    (18, 562, 140, 14, 52, (604, 120), (570, 150), 'From ahead, the two fins stand up behind the fuselage, one at each end of the stabiliser.'),
    (21, 750, 176, 20, 20, (840, 150), (760, 186), None),
]
REAR = [
    (12, 466, 226, 68, 60, (500, 262), None, 'From behind, the ramp fills most of the back of the fuselage, under the tail.'),
    (19, 562, 140, 14, 52, (604, 120), (572, 150), 'From behind you see the rudders on the two fins.'),
    (17, 434, 190, 132, 10, (370, 164), (446, 195), None),
    (7, 330, 196, 100, 10, (330, 230), (360, 201), None),
    (25, 726, 174, 24, 16, (800, 224), (738, 182), None),
    (14, 426, 288, 26, 28, (380, 306), (440, 306), None),
    (21, 230, 176, 20, 20, (160, 150), (240, 186), NBV['rear'][35]),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('tiltrotor', 'Airframe', 'Tiltrotor', 'An aircraft with rotors on tilting nacelles at its wingtips. It takes off and lands like a helicopter, then tilts its rotors forward and flies like an aeroplane, about twice as fast.', [KEY, 'side', 3], ['tiltrotor', 'tilt-rotor']),
    ('conversion', 'Wings and controls', 'Conversion', 'The change from helicopter flight to aeroplane flight and back. The nacelles tilt forward bit by bit as the aircraft speeds up, until the wing carries the weight.', [KEY, 'side', 3], ['conversion', 'transition']),
    ('vtol', 'Wings and controls', 'VTOL', 'Vertical take-off and landing: rising straight up and coming straight down, with no runway. Helicopters and tiltrotors do it, and so do a few jets.', [KEY, 'side', 1], ['vtol', 'vertical take-off']),
]


# ====================================================================== entry
def entry():
    return bj.hc_entry(KEY, 'rotor', 'Tiltrotor', 'Tiltrotor', 'Helicopters',
                       'Half helicopter, half aeroplane. Its two big rotors sit on nacelles at the wingtips: pointing up, they let it take off and land straight up and down like a helicopter; tilted forward, they pull it along like propellers, so it cruises about twice as fast as a helicopter.',
                       [['Length', 'about 17.5 m'], ['Width with rotors', 'about 25.8 m'], ['Rotor diameter', 'about 11.6 m'], ['Height', 'about 6.7 m'],
                        ['Crew and passengers', '2 pilots, about 24 passengers'], ['Engines', 'two turboshafts'], ['Cruise speed', 'about 450 to 500 km/h'],
                        ['Range', 'about 1,600 km'], ['MTOW', 'about 24 to 27 t'], ['Examples', 'Bell Boeing V-22 Osprey, Leonardo AW609']],
                       PARTS, VIEWS, DESC)


if __name__ == '__main__':
    bj.run(KEY, side, end, top, entry, PARTS, VIEWS, TERMS, 17.5)
