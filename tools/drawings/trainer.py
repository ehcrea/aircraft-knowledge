"""Light training aircraft (SHIPS entry 'trainer', group 'light'): side, top, front and rear views, its parts, and the
glossary terms it adds.

    python3 tools/drawings/trainer.py

Writes the four drawings (<sc-if value="{{is.trainer}}"> and trainerF, R, T) before <!--end drawings-->, the SHIPS
entry before /*end craft*/, its glossary terms before /*end gloss*/ and its length in LEN, all between markers, so
running it again replaces them. The drawing helpers and colours come from narrowbody.py.

A generic two-seat, high-wing trainer with one piston engine, drawn for this site: no livery, no logos, not traced
from any drawing. Side view: nose to the right, 100 units to the metre. Top view: 27 units to the metre, centred.
Front and rear views: 80 units to the metre.
Where a part is the same as on the airliners, its text is the same word for word, so it shares the translation.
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
KEY = 'trainer'
CREAM = '#E2B13C'
STRIPE = '#C4472D'   # a plain painted stripe, as on most light aircraft; no livery


# ====================================================================== side view
FUS = ('M110 182 L150 176 C330 156 480 132 560 124 L600 114 L736 114 C760 128 782 148 798 164 L900 168 '
       'C924 172 936 186 938 200 C936 218 922 240 900 246 L800 254 C740 262 680 266 620 266 '
       'C470 254 290 222 112 200 Z')


def side():
    k = KEY
    o = ['<svg viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">', nb.sky(k, 316),
         '<path class="sk-bg" d="M190 330 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         '<ellipse class="sk-bg" cx="560" cy="318" rx="400" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop>'
         f'<stop offset="1" stop-color="{SKIN2}"></stop></linearGradient><clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # fin with its dorsal fillet and the rudder, behind the fuselage
    o += [path('M330 158 Q270 150 232 160 L240 168 Z', FIN, N, 1.1),
          poly([(244, 168), (158, 52), (118, 50), (112, 190)], FIN, N, 1.4),
          poly([(136, 51), (118, 50), (112, 190), (146, 184)], FIN2, N, 1),
          '<path d="M168 70 L226 150" stroke="#FFFFFF" stroke-opacity=".12" stroke-width="6"></path>']
    # fuselage, cowling line, stripe, windscreen, side windows and the door
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          f'<path d="M100 206 C300 230 520 250 940 214" stroke="{STRIPE}" stroke-width="7" fill="none"></path>',
          path('M798 164 L800 254', 'none', GREY, 1.2),
          poly([(738, 116), (790, 160), (752, 162), (722, 128)], INK, N, 1),
          poly([(716, 128), (744, 164), (744, 172), (664, 172), (664, 128)], INK, N, 1),
          poly([(652, 128), (652, 172), (600, 172), (590, 130)], INK, N, 1),
          path('M660 122 L748 122 L748 252 L660 252 Z', 'none', N, 1.3), rect(672, 184, 14, 4, GREY, N, .6, 2),
          '</g>']
    # inside, dashed: engine, firewall, instrument panel, seat
    o += [rect(812, 184, 78, 50, 'none', GREY, 1.2, 5, ' ' + DASH),
          ''.join(rect(820 + i * 18, 190, 12, 14, 'none', GREY, 1, 2, ' ' + DASH) for i in range(4)),
          path('M792 168 L792 252', 'none', GREY, 2, ' ' + DASH),
          rect(756, 166, 18, 30, 'none', GREY, 1.2, 3, ' ' + DASH),
          path('M676 176 L668 238 L720 238', 'none', GREY, 1.6, ' ' + DASH)]
    # cowling openings, exhaust, spinner and propeller (seen edge-on: a blur with two blades)
    o += [f'<ellipse cx="926" cy="180" rx="5" ry="6" fill="{DARK}"></ellipse>', f'<ellipse cx="924" cy="226" rx="5" ry="6" fill="{DARK}"></ellipse>',
          path('M846 250 L852 262 L860 262 L856 249 Z', GREY, N, .9),
          f'<ellipse cx="944" cy="203" rx="7" ry="96" fill="#8E9CA5" fill-opacity=".22"></ellipse>',
          f'<g class="sk-prop" style="transform-origin: 944px 203px"><ellipse cx="944" cy="156" rx="4" ry="46" fill="{DARK}"></ellipse>'
          f'<ellipse cx="944" cy="250" rx="4" ry="46" fill="{DARK}"></ellipse></g>',
          path('M936 186 C950 190 962 198 966 203 C962 208 950 216 936 220 Z', '#E2E6E3', N, 1.1)]
    # landing gear: spring-steel main legs and the nose gear
    o += [path('M646 262 L628 296 L638 296 L656 264 Z', GREY, N, 1),
          circ(630, 300, 16, DARK, N, 1), circ(630, 300, 6, LG, N, .8),
          rect(866, 248, 7, 44, GREY, N, .8), path('M868 260 L878 270', 'none', GREY, 2.4),
          circ(870, 302, 14, DARK, N, 1), circ(870, 302, 5, LG, N, .8)]
    # the wing strut, then the high wing seen end-on with its tip light and the pitot tube under it
    o += [poly([(690, 128), (698, 128), (668, 258), (660, 258)], WING, N, 1.1),
          path('M570 116 C600 104 650 96 700 96 C728 96 744 102 744 110 C744 118 720 122 690 124 C650 126 600 124 570 118 Z', WING, N, 1.3),
          path('M574 117 L612 118', 'none', SURF, 3), light(736, 104, GREEN, 2.6),
          poly([(640, 96), (646, 92), (652, 96)], DARK, N, .7),
          path('M722 122 L722 132 L748 132', 'none', N, 1.8)]
    # horizontal stabiliser and elevator, edge-on, and the trim tab
    o += [poly([(250, 196), (120, 186), (96, 188), (130, 202)], WING, N, 1.1),
          poly([(120, 186), (96, 188), (108, 194), (128, 194)], SURF, N, .8)]
    # beacon on the fin, tail light, antennas
    o += [light(140, 52, RED, 3), light(110, 192, WHITE, 2.4),
          poly([(520, 128), (530, 108), (535, 108), (530, 128)], GREY, N, .8),
          poly([(520, 248), (525, 258), (529, 258), (527, 248)], GREY, N, .8),
          text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view
CY = 170


def LE(d):
    return 560 if d < 80 else 560 - (d - 80) * 0.04


def TE(d):
    return 520 if d < 80 else 520 + (d - 80) * 0.1


def Y(d, side):
    return CY - d if side < 0 else CY + d


def strip(d0, d1, edge, off0, off1, side, steps=6):
    ds = [d0 + (d1 - d0) * i / steps for i in range(steps + 1)]
    return [(edge(d) + off0, Y(d, side)) for d in ds] + [(edge(d) + off1, Y(d, side)) for d in reversed(ds)]


def wing_pts():
    ds = (148, 80)
    return ([(LE(d), Y(d, -1)) for d in ds] + [(LE(d), Y(d, 1)) for d in reversed(ds)]
            + [(TE(d), Y(d, 1)) for d in ds] + [(TE(d), Y(d, -1)) for d in reversed(ds)])


def stab_pts(side):
    return [(426, Y(3, side)), (418, Y(46, side)), (400, Y(46, side)), (400, Y(3, side))]


TOPFUS = ('M624 170 C624 162 620 158 612 157 L596 156 L570 155 L512 155 C480 160 440 166 402 168 L398 170 L402 172 '
          'C440 174 480 180 512 185 L570 185 L596 184 L612 183 C620 182 624 178 624 170 Z')


def top():
    o = ['<svg class="sk-turn" viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">',
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
         '<path class="sk-bg" d="' + ''.join(f'M{x} 0 V340 ' for x in range(50, 1000, 100)) + ''.join(f'M0 {y} H1000 ' for y in (20, 120, 220, 320))
         + '" stroke="#B3BBBE" stroke-width="1.2"></path>',
         '<path class="sk-bg" d="M0 170 H1000" stroke="#E2B13C" stroke-width="3"></path>']
    sh = poly(wing_pts(), '#000', 'none', 0) + ''.join(poly(stab_pts(s), '#000', 'none', 0) for s in (-1, 1)) + path(TOPFUS, '#000', 'none', 0)
    o.append(f'<g class="sk-bg" transform="translate(12 14)" opacity=".13">{sh}</g>')
    # main wheels under the wing (dashed), stabiliser and elevators with the trim tab, fuselage
    o += [rect(524, Y(36, -1) - 3, 14, 6, 'none', GREY, 1.1, 2, ' ' + DASH), rect(524, Y(36, 1) - 3, 14, 6, 'none', GREY, 1.1, 2, ' ' + DASH)]
    for s in (-1, 1):
        o += [poly(stab_pts(s), WING, N, 1.2), poly([(408, Y(3, s)), (408, Y(45, s)), (400, Y(46, s)), (400, Y(3, s))], SURF, N, .9)]
    o.append(poly([(408, Y(12, 1)), (408, Y(24, 1)), (403, Y(24, 1)), (403, Y(12, 1))], SURF2, N, .8))
    o += [path(TOPFUS, SKIN, N, 1.5), path('M600 157 L612 158 C618 160 621 165 622 170 C621 175 618 180 612 182 L600 183 Z', '#E9ECEA', GREY, .9),
          poly([(440, 170), (404, 168), (398, 170), (404, 172)], FIN, N, 1),
          path('M562 158 L578 157 L582 170 L578 183 L562 182 Z', INK, N, .8)]
    # the high wing over the fuselage: flaps, ailerons, fuel tanks, strut (dashed, under the wing)
    o.append(poly(wing_pts(), WING, N, 1.4))
    for s in (-1, 1):
        o += [poly(strip(16, 78, TE, 0, 9, s, 2), SURF, N, .8), poly(strip(84, 142, TE, 0, 7, s, 3), SURF2, N, .8),
              path(f'M548 {f(Y(16, s))} L536 {f(Y(64, s))}', 'none', GREY, 1.6, ' ' + DASH),
              circ(538, Y(40, s), 2.4, DARK, N, .6)]
    o.append(poly([(556, Y(18, 1)), (556, Y(62, 1)), (532, Y(62, 1)), (532, Y(18, 1))], CREAM, GREY, 1.2, f' fill-opacity=".25" {DASH}'))
    # pitot tube and stall warning on the left wing; spinner and propeller
    o += [path(f'M560 {f(Y(96, -1))} L570 {f(Y(96, -1))}', 'none', N, 1.8), f'<ellipse cx="560.5" cy="{f(Y(60, -1))}" rx="1.6" ry="2.4" fill="{DARK}"></ellipse>',
          path('M622 165 Q630 170 622 175 Z', '#E2E6E3', N, .9),
          '<ellipse cx="627" cy="170" rx="2.5" ry="26" fill="#8E9CA5" fill-opacity=".35"></ellipse>',
          path('M627 145 L627 195', 'none', DARK, 2.6, ' stroke-linecap="round"')]
    o += [light(424, 170, RED, 2.6), light(LE(148) - 1, Y(148, -1) + 1, RED), light(LE(148) - 1, Y(148, 1) - 1, GREEN), light(398, 170, WHITE, 2.4),
          f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(706, 26, 4, RED, "none", 0)}<text x="716" y="30">LEFT</text>'
          f'{circ(706, 316, 4, GREEN, "none", 0)}<text x="716" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views
def wing_y(x):
    """Upper and lower surface of the wing at x (viewer's coordinates), dihedral included."""
    dx = abs(x - 500)
    return 128 - dx / 440 * 12, 142 - dx / 440 * 14


def prop(cx, cy):
    blades = ''.join(path(f'M{f(cx + 8 * math.cos(a - .14))} {f(cy + 8 * math.sin(a - .14))} L{f(cx + 74 * math.cos(a - .05))} {f(cy + 74 * math.sin(a - .05))} '
                          f'L{f(cx + 76 * math.cos(a + .02))} {f(cy + 76 * math.sin(a + .02))} L{f(cx + 8 * math.cos(a + .14))} {f(cy + 8 * math.sin(a + .14))}',
                          DARK, 'none', 0) for a in (math.pi / 2 - .5, 3 * math.pi / 2 - .5))
    return (f'<circle cx="{cx}" cy="{cy}" r="78" fill="#8E9CA5" fill-opacity=".18"></circle>'
            f'<g class="sk-prop" style="transform-origin: {cx}px {cy}px">{blades}</g>')


def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = ['<svg class="sk-turn" viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">', nb.sky(k, 314),
         '<path class="sk-bg" d="M497 318 V340 M503 318 V340" stroke="#F3F0E8" stroke-width="2"></path>']
    if rear:
        o.append(prop(500, 222))
    # fin and the horizontal stabiliser at the tail
    o += [poly([(496, 196), (498.5, 100), (501.5, 100), (504, 196)], FIN2 if rear else FIN, N, 1.1),
          poly([(364, 190), (636, 190), (636, 196), (364, 196)], WING, N, 1)]
    if rear:
        o.append(poly([(372, 193), (628, 193), (628, 196), (372, 196)], SURF, N, .7))
    # struts and main gear behind the fuselage
    for s in (-1, 1):
        o += [poly([(500 + s * 40, 250), (500 + s * 210, wing_y(500 + s * 210)[1] - 1), (500 + s * 210, wing_y(500 + s * 210)[1] + 5), (500 + s * 40, 258)], WING, N, 1.1),
              poly([(500 + s * 36, 262), (500 + s * 112, 290), (500 + s * 112, 296), (500 + s * 36, 270)], GREY, N, .9),
              rect(500 + s * 120 - 9, 278, 18, 38, DARK, N, 1, 6)]
    # fuselage, seen end-on
    o.append(path('M456 160 C456 146 470 140 500 140 C530 140 544 146 544 160 L546 250 C546 264 530 270 500 270 C470 270 454 264 454 250 Z',
                  '#EEF0EE' if rear else SKIN, N, 1.6))
    o.append(f'<path d="M455 226 C470 232 530 232 545 226" stroke="{STRIPE}" stroke-width="6" fill="none"></path>')
    if rear:
        o += [circ(500, 212, 12, '#E4E8EA', '#B9C3C9', 1), light(500, 210, WHITE, 2.4)]
    else:
        o += [poly([(462, 148), (538, 148), (534, 182), (466, 182)], INK, N, 1), path('M500 148 L500 182', 'none', GREY, 1.4),
              path('M470 188 C470 184 480 182 500 182 C520 182 530 184 530 188 L532 258 C532 264 520 266 500 266 C480 266 468 264 468 258 Z', '#E9ECEA', N, 1.2),
              f'<ellipse cx="482" cy="206" rx="7" ry="8" fill="{DARK}"></ellipse>', f'<ellipse cx="518" cy="206" rx="7" ry="8" fill="{DARK}"></ellipse>',
              f'<ellipse cx="500" cy="254" rx="10" ry="5" fill="{DARK}"></ellipse>']
    # nose gear
    o += [rect(497, 266, 6, 26, GREY, N, .8), rect(493, 286, 14, 30, DARK, N, 1, 5)]
    # the high wing on the roof, with flaps and ailerons (rear)
    o.append(f'<ellipse cx="500" cy="140" rx="46" ry="8" fill="#E2E6E3" stroke="{N}" stroke-width="1.1"></ellipse>')
    for s in (-1, 1):
        tip = 500 + s * 440
        o.append(poly([(500, 128), (tip, wing_y(tip)[0]), (tip, wing_y(tip)[1]), (500, 142)], WING, N, 1.3))
        if rear:
            for xa, xb, c in ((48, 230, SURF), (250, 410, SURF2)):
                a, b = 500 + s * xa, 500 + s * xb
                la, lb = wing_y(a)[1], wing_y(b)[1]
                o.append(poly([(a, la - 5), (b, lb - 4), (b, lb), (a, la)], c, N, .8))
    if not rear:
        o += [path(f'M{500 + 300} {f(wing_y(800)[1])} L800 {f(wing_y(800)[1] + 10)}', 'none', N, 1.8),
              f'<ellipse cx="{500 + 210}" cy="{f(wing_y(710)[0] + 6)}" rx="2.4" ry="3" fill="{DARK}"></ellipse>',
              prop(500, 222), circ(500, 222, 12, '#E2E6E3', N, 1.1)]
    o += [light(500, 100, RED, 2.8),
          light(60, wing_y(60)[0] + 6, RED if rear else GREEN), light(940, wing_y(940)[0] + 6, GREEN if rear else RED),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
NBT = {n: p for n, _, p, _ in nb.PARTS}
NBV = {v: {r[0]: r[7] for r in rows} for v, rows in nb.VIEWS.items()}
PARTS = [
    (1, 'Propeller', 'Two blades, each a small twisted wing, bolted straight to the engine. Their angle is fixed, so the propeller is a compromise: good enough for take-off, climb and cruise, but best at none of them.',
     (936, 108, 16, 190, (944, 140), None)),
    (2, 'Spinner', 'The rounded cap over the middle of the propeller. It smooths the air flowing into the cowling and covers the bolts that hold the propeller on.',
     (936, 186, 32, 34, (980, 230), (958, 206))),
    (3, 'Engine cowling', 'The metal or plastic cover around the engine. Air comes in through the openings beside the propeller, flows over the cylinders to cool them and leaves at the bottom.',
     (800, 166, 136, 84, (880, 240), None)),
    (4, 'Piston engine', 'An engine like a car\'s, with four or six cylinders lying flat, two rows facing each other. It turns the propeller directly and burns aviation petrol (avgas); a typical trainer engine gives about 80 to 130 kW.',
     (812, 184, 78, 50, (850, 210), None)),
    (5, 'Exhaust pipe', 'Takes the burnt gas from the cylinders out under the cowling. A box around it uses its heat to warm air for the cabin and to stop ice forming in the carburettor.',
     (844, 248, 18, 16, (838, 300), (852, 258))),
    (6, 'Firewall', 'A steel wall between the engine and the cabin. If the engine catches fire, it keeps the flames away from the pilots for as long as possible.',
     (786, 168, 12, 84, (792, 290), (792, 244))),
    (7, 'Instrument panel', 'The dashboard in front of the pilots: the speed, height and heading instruments, the radios and the engine gauges. Many trainers now have two screens instead of round dials.',
     (752, 164, 26, 34, (766, 180), None)),
    (8, 'Windscreen', 'The large curved front window, made of strong plastic. Pilots of light aircraft fly mostly by looking outside, so the view matters more than on an airliner.',
     (724, 118, 64, 42, (752, 140), None)),
    (9, 'Cockpit', 'Two seats side by side, one for the student and one for the instructor. Both have a control yoke or stick and rudder pedals, linked together, so the instructor can take over at any moment.',
     (600, 128, 150, 110, (630, 150), None)),
    (10, 'Cabin door', 'A door on each side under the wing, with a window. Pilots climb in from the ground over a small step; there is no need for stairs.',
     (660, 122, 88, 130, (704, 220), None)),
    (11, 'Fuselage', 'The body of the aircraft, made of thin aluminium sheet riveted over frames, or of composite. It is not pressurised, so a light aircraft usually flies below about 3,000 m, where the air is still good to breathe.',
     (300, 160, 220, 60, (420, 200), None)),
    (12, 'Wing', 'A straight wing on top of the fuselage, a high wing. It gives good lift at low speed, keeps the aircraft steady and leaves the view down clear, which helps while learning to land.',
     (570, 96, 176, 28, (600, 70), (620, 108))),
    (13, 'Wing strut', 'A slanting bar from each wing to the bottom of the fuselage. It carries part of the wing\'s load, so the wing itself can be light and simple.',
     (656, 126, 44, 134, (684, 182), None)),
    (14, 'Fuel tanks', 'One tank in each wing, between the spars, filled through a cap on top. The fuel flows down to the engine by gravity, without a pump; pilots check it for water before every flight.',
     (636, 88, 20, 10, (646, 40), (646, 94))),
    (15, 'Flaps', NBT[23], None),
    (16, 'Ailerons', NBT[24], None),
    (17, 'Pitot tube', 'A small tube under the left wing, pointing into the airflow. The air rammed into it drives the airspeed indicator. Pilots check that it is clear before every flight, because an insect nest inside it gives a false speed.',
     (718, 120, 34, 16, (780, 100), (744, 132))),
    (18, 'Stall warning', 'A small opening or vane on the leading edge of the wing. Near the stall the airflow there reverses and sets off a horn in the cockpit, warning the pilot to lower the nose.', None),
    (19, 'Nose wheel', 'A single wheel under the engine, on a leg with a shock absorber. It is linked to the rudder pedals, so the pilot steers on the ground with the feet.',
     (854, 248, 32, 70, (870, 302), None)),
    (20, 'Main landing gear', 'Two wheels on springy steel legs that bend a little to soak up the landing. The gear is fixed: it does not fold away in flight, which makes it simple and cheap but adds some drag.',
     (612, 260, 46, 56, (630, 300), None)),
    (21, 'Horizontal stabiliser', 'The small wing at the tail. It keeps the nose from pitching up and down by itself, so the aircraft flies steadily.', (96, 184, 156, 20, (190, 194), None)),
    (22, 'Elevators', NBT[28], None),
    (23, 'Trim tab', 'A small hinged strip on the elevator, moved with a wheel in the cockpit. It holds the elevator in place, so the pilot does not have to keep pushing or pulling on the controls.', None),
    (24, 'Vertical stabiliser (fin)', NBT[29], (150, 70, 70, 90, (190, 120), None)),
    (25, 'Rudder', 'The hinged back part of the fin, moved with pedals. It swings the nose left or right (yaw). On a propeller aircraft it is needed a lot, to keep the nose straight on take-off and in the climb.',
     (114, 52, 32, 136, (128, 110), None)),
    (26, 'Anti-collision beacon', 'A flashing red light on top of the fin, switched on before the engine starts and kept on in flight. Many trainers also have white strobe lights on the wingtips.',
     (130, 42, 20, 20, (100, 30), (140, 52))),
    (27, 'Navigation lights', NBT[35], None),
    (28, 'Antennas', 'A blade for the radio on the roof behind the wing, a wire or rod for the navigation receiver, and a small one under the belly for the transponder, which answers the radar of air traffic control.',
     (516, 106, 22, 24, (526, 84), (528, 116))),
]
DESC = {n: p for n, _, p, _ in PARTS}

TOP = [
    (12, 522, 250, 36, 60, (546, 290), None, None),
    (11, 440, 165, 70, 10, (450, 170), None, None),
    (26, 416, 164, 16, 12, (460, 206), (424, 172), None),
    (8, 560, 156, 24, 28, (572, 170), None, None),
    (3, 600, 157, 22, 26, (640, 136), (608, 164), None),
    (1, 622, 145, 10, 50, (660, 186), (627, 182), None),
    (15, 520, 96, 12, 56, (480, 110), (526, 120), None),
    (16, 520, 32, 14, 52, (480, 70), (526, 60), None),
    (14, 532, 206, 24, 44, (612, 240), (544, 226), None),
    (13, 536, 186, 14, 50, (600, 288), (540, 220), 'From above, the struts are hidden under the wing: each runs from the bottom of the fuselage out to the middle of the wing.'),
    (17, 556, 70, 16, 8, (600, 66), (566, 74), None),
    (18, 556, 106, 8, 8, (600, 104), (561, 110), None),
    (21, 400, 214, 26, 34, (380, 260), (412, 236), None),
    (22, 400, 128, 8, 38, (360, 128), (404, 144), None),
    (23, 401, 180, 8, 16, (360, 196), (405, 188), None),
    (24, 404, 166, 36, 8, (420, 140), (434, 169), None),
    (27, 552, 18, 12, 12, (600, 28), (558, 24), NBV['top'][35]),
    (20, 522, 130, 18, 10, (480, 150), (526, 136), 'The main wheels stand under the wing, out to each side, which makes the aircraft hard to tip over on the ground.'),
]
FRONT = [
    (1, 515, 260, 30, 36, (532, 280), None, None),
    (2, 488, 210, 24, 24, (500, 222), None, None),
    (3, 470, 182, 60, 84, (522, 246), None, None),
    (8, 462, 148, 76, 34, (480, 165), None, None),
    (12, 240, 118, 200, 24, (250, 129), None, None),
    (13, 300, 140, 160, 116, (340, 160), (380, 200), None),
    (17, 792, 130, 16, 20, (820, 172), (800, 142), None),
    (18, 700, 120, 20, 16, (720, 100), (710, 125), None),
    (19, 490, 282, 20, 34, (500, 300), None, None),
    (20, 600, 276, 40, 40, (620, 296), None, None),
    (21, 560, 188, 70, 10, (600, 193), None, None),
    (24, 494, 100, 12, 40, (450, 104), (499, 116), None),
    (27, 50, 110, 20, 30, (90, 96), (60, 124), NBV['front'][35]),
    (11, 532, 230, 16, 30, (560, 250), (540, 244), None),
]
REAR = [
    (25, 494, 100, 12, 92, (470, 120), (499, 130), NBV['rear'][30]),
    (22, 372, 188, 116, 10, (420, 193), None, NBV['rear'][28]),
    (21, 512, 186, 120, 10, (600, 178), (580, 192), None),
    (15, 530, 120, 190, 26, (640, 144), (640, 134), None),
    (16, 750, 112, 170, 26, (840, 140), (840, 126), NBV['rear'][24]),
    (13, 290, 136, 170, 124, (330, 210), (360, 186), None),
    (20, 370, 276, 40, 40, (380, 296), None, None),
    (1, 430, 280, 140, 20, (440, 300), None, 'Seen from behind, the propeller turns in front of the fuselage, a blur wider than the cabin.'),
    (11, 456, 150, 88, 50, (500, 168), None, None),
    (27, 930, 110, 20, 30, (900, 96), (940, 124), NBV['rear'][35]),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('piston-engine', 'Engines', 'Piston engine', 'An engine in which burning fuel pushes pistons up and down in cylinders, turning a crankshaft, as in a car. It powers most small aircraft and turns their propeller directly.', [KEY, 'side', 4], ['piston engine', 'piston engines', 'cylinders']),
    ('strut-braced', 'Wings and controls', 'Strut-braced wing', 'A wing held up partly by a slanting bar, the strut, from the wing to the fuselage. It makes the wing lighter and simpler, at the cost of a little drag.', [KEY, 'side', 13], ['strut', 'struts']),
    ('tricycle-gear', 'Airframe', 'Tricycle landing gear', 'Landing gear with two main wheels and a nose wheel, like a tricycle. The aircraft sits level on the ground and is easy to steer; older aircraft had a tail wheel instead.', [KEY, 'front', 19], ['tricycle']),
    ('walk-around', 'Airport and safety', 'Walk-around', 'The check a pilot makes walking round the aircraft before every flight: fuel, oil, tyres, control surfaces, lights and the pitot tube, following a written checklist.', None, ['walk-around', 'checklist', 'before every flight']),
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
    facts = [['Length', 'about 7 to 8.5 m'], ['Wingspan', 'about 10 to 11 m'], ['Height', 'about 2.5 to 2.8 m'], ['Seats', 'two, side by side'],
             ['Engine', 'one piston engine, about 80 to 130 kW'], ['Cruise speed', 'about 180 to 220 km/h'], ['Range', 'about 700 to 1,000 km'],
             ['MTOW', 'about 750 to 1,100 kg'], ['Examples', 'Cessna 152, Cessna 172']]
    js = lambda v: json.dumps(v, ensure_ascii=False)
    return (f"{{ id: '{KEY}', /*views*/views: {json.dumps(views, ensure_ascii=False, separators=(',', ':'))},/*end*/ group: 'light', "
            f"label: {js('Light training aircraft')}, title: {js('Light training aircraft')}, kicker: {js('Light aircraft and gliders')},\n"
            f"  intro: {js('The aircraft most pilots learn on: two seats side by side, one piston engine turning a propeller, a high wing held up by struts and wheels that stay down. It is slow, forgiving and cheap to fly, and it takes off and lands on short runways at small airfields.')},\n"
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
    items.append(f'{KEY}: [8]')
    s = s[:m.start()] + 'const LEN = { ' + ', '.join(items) + ' };' + s[m.end():]
    open(P, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    import turboprop
    turboprop.PARTS, turboprop.VIEWS, turboprop.TERMS = PARTS, VIEWS, TERMS
    bad = turboprop.check()
    install()
    print(f'{KEY} written: {len(PARTS)} parts, {sum(1 for p in PARTS if p[3])} on the side view, '
          + ', '.join(f'{len(r)} {v}' for v, r in VIEWS.items()) + f', {len(TERMS)} glossary terms' + (f'; {bad} problems' if bad else ''))
