"""Fighter jet (SHIPS entry 'fighter', group 'cargo'): side, top, front and rear views, its parts, and the glossary
terms it adds.

    python3 tools/drawings/fighter.py

Writes the four drawings, the SHIPS entry, its glossary terms and its length between markers in the design file, as
the other aircraft generators do (through bizjet.py's run() and helicopter.py's installer).

A generic twin-engine fighter with twin fins, drawn for this site: no markings, not traced from any drawing. It is
about flying, so no gun or weapons are drawn or named; the pylons carry a fuel tank. Side view: nose to the right,
about 48 units to the metre. Top view and front and rear views: their own scale.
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

KEY = 'fighter'
SVG = hc.SVG
CREAM = '#E2B13C'
GLASS = '#8FB0C4'
BODY = '#C9D1D6'
BODY2 = '#AEB9C0'


# ====================================================================== side view
FUS = ('M952 226 C932 214 902 207 862 205 L822 202 L700 197 L600 195 L320 194 L200 196 L110 204 L96 206 '
       'L96 248 L130 250 L320 254 L560 258 L700 256 C790 252 850 244 900 236 C930 232 944 230 952 226 Z')


def side():
    k = KEY
    o = [SVG.format(c=''), nb.sky(k, 316),
         '<path class="sk-bg" d="M190 330 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         '<ellipse class="sk-bg" cx="520" cy="318" rx="430" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#DDE3E6"></stop><stop offset=".55" stop-color="{BODY}"></stop>'
         f'<stop offset="1" stop-color="{BODY2}"></stop></linearGradient><clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # the far fin, then the near fin and its rudder
    o += [poly([(316, 195), (222, 96), (186, 96), (176, 195)], FIN2, N, 1.1),
          poly([(300, 196), (204, 88), (166, 88), (150, 198)], FIN, N, 1.4),
          poly([(184, 89), (166, 88), (150, 198), (172, 197)], FIN2, N, 1),
          light(186, 92, WHITE, 2.2)]
    # fuselage, radome shading, the air intake, the engines and fuel inside (dashed)
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          path('M872 206 Q864 228 872 248 L960 248 L960 206 Z', '#D9DEE1', GREY, .9),
          rect(150, 212, 310, 34, 'none', GREY, 1.2, 6, ' ' + DASH), path('M460 214 V244 M300 214 V244', 'none', GREY, .9, ' ' + DASH),
          rect(104, 214, 46, 30, 'none', GREY, 1.1, 3, ' ' + DASH), path('M118 216 V242 M132 216 V242', 'none', ORANGE, 1, ' ' + DASH),
          rect(480, 198, 190, 13, CREAM, GREY, 1.1, 3, f' fill-opacity=".25" {DASH}'),
          f'<ellipse cx="884" cy="226" rx="5" ry="15" fill="none" stroke="{GREY}" stroke-width="1.2" {DASH}></ellipse>',
          rect(856, 214, 22, 24, 'none', GREY, 1, 2, ' ' + DASH),
          path('M770 236 L760 196 Q760 186 770 186 L780 186 L788 230 L804 236 Z', 'none', GREY, 1.2, ' ' + DASH),
          path('M806 200 L818 238', 'none', GREY, 1.2, ' ' + DASH), '</g>']
    # intake under the leading-edge extension, then the extension, the wing, its pylon and the canopy
    o += [poly([(682, 232), (666, 262), (580, 262), (580, 236)], '#D5DBDF', N, 1.2), poly([(682, 232), (666, 262), (656, 262), (672, 232)], DARK, N, 1),
          poly([(810, 220), (620, 213), (520, 213), (520, 222), (620, 222)], WING, N, 1.1),
          poly([(560, 216), (410, 210), (352, 214), (372, 226), (560, 226)], WING, N, 1.3),
          rect(450, 226, 10, 12, GREY, N, .8), light(352, 214, RED, 2.6),
          path('M832 203 C812 178 772 168 738 172 C716 176 700 186 690 197 Z', GLASS, N, 1.3),
          path('M800 186 C786 178 768 176 748 178', 'none', '#FFFFFF', 1.6, ' stroke-opacity=".5"'),
          poly([(800, 199), (810, 186), (813, 187), (804, 200)], '#CFE3EE', N, .7)]
    # refuelling probe, pitot, airbrake (closed, and dashed where it opens), antennas
    o += [path('M830 204 Q850 192 900 188 L912 188', 'none', GREY, 3), path('M952 226 L978 225', 'none', N, 1.6),
          rect(560, 191, 82, 5, SURF2, N, .9, 1), path('M642 194 L568 170 L562 176', 'none', GREY, 1.2, ' ' + DASH),
          poly([(496, 195), (502, 184), (507, 184), (506, 195)], GREY, N, .8), poly([(780, 252), (784, 262), (788, 262), (788, 251)], GREY, N, .8)]
    # the nozzle, the near tailplane, the arrestor hook
    o += [poly([(98, 208), (70, 214), (70, 242), (98, 248)], GREY, N, 1.2), path('M84 211 V245 M76 213 V243', 'none', DARK, .8),
          poly([(236, 232), (140, 224), (100, 226), (150, 242)], WING, N, 1.2),
          path('M250 252 L140 262 L132 257', 'none', GREY, 2.6)]
    # the centre fuel tank on its pylon, and the landing gear
    o += [rect(570, 254, 14, 8, GREY, N, .8),
          path('M470 272 C470 264 500 260 580 260 C650 260 682 265 692 272 C682 279 650 284 580 284 C500 284 470 280 470 272 Z', '#D9DEE1', N, 1.2),
          rect(417, 254, 6, 34, GREY, N, .8), circ(420, 300, 16, DARK, N, 1), circ(420, 300, 6, LG, N, .7),
          rect(827, 248, 6, 46, GREY, N, .8), path('M830 262 L846 274', 'none', GREY, 2), circ(830, 304, 12, DARK, N, 1), circ(830, 304, 4.5, LG, N, .7),
          text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view
TOPFUS = ('M940 170 C920 162 880 156 820 154 L640 150 L600 145 L300 148 L240 150 L130 155 L120 158 L120 182 L130 185 '
          'L240 190 L300 192 L600 195 L640 190 L820 186 C880 184 920 178 940 170 Z')


def mir(pts, s):
    return [(x, y if s < 0 else 340 - y) for x, y in pts]


def top():
    o = [SVG.format(c=' class="sk-turn"'),
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
         '<path class="sk-bg" d="' + ''.join(f'M{x} 0 V340 ' for x in range(50, 1000, 100)) + ''.join(f'M0 {y} H1000 ' for y in (20, 120, 220, 320))
         + '" stroke="#B3BBBE" stroke-width="1.2"></path>',
         '<path class="sk-bg" d="M0 170 H1000" stroke="#E2B13C" stroke-width="3"></path>']
    wing = [(560, 146), (430, 40), (384, 40), (360, 146)]
    stab = [(240, 152), (178, 86), (146, 86), (140, 152)]
    lex = [(800, 155), (538, 128), (560, 146)]
    sh = ''.join(poly(mir(p, s), '#000', 'none', 0) for s in (-1, 1) for p in (wing, stab, lex)) + path(TOPFUS, '#000', 'none', 0)
    o.append(f'<g class="sk-bg" transform="translate(12 14)" opacity=".13">{sh}</g>')
    for s in (-1, 1):
        o += [poly(mir(stab, s), WING, N, 1.2), poly(mir([(146, 86), (140, 152), (150, 152), (156, 86)], s), SURF, N, .8)]
        o += [poly(mir(wing, s), WING, N, 1.4), poly(mir(lex, s), WING, N, 1.1),
              poly(mir([(552, 140), (435, 44), (423, 44), (540, 140)], s), SURF, N, .8),
              poly(mir([(361, 140), (382, 50), (394, 50), (373, 140)], s), SURF2, N, .8),
              rect(600, 132 if s < 0 else 194, 64, 14, 'none', GREY, 1.1, 3, ' ' + DASH),
              rect(440, 228 if s > 0 else 106, 40, 6, 'none', GREY, 1, 2, ' ' + DASH),
              rect(410, 260 if s > 0 else 74, 36, 6, 'none', GREY, 1, 2, ' ' + DASH)]
    o.append(poly([(540, 200), (460, 270), (390, 270), (376, 200)], CREAM, GREY, 1.2, f' fill-opacity=".25" {DASH}'))
    o += [path(TOPFUS, BODY, N, 1.5),
          rect(470, 163, 220, 14, 'none', GREY, 1.1, 7, ' ' + DASH),
          rect(570, 164, 80, 12, SURF2, N, .9, 2),
          f'<ellipse cx="770" cy="170" rx="40" ry="9" fill="{GLASS}" stroke="{N}" stroke-width="1.1"></ellipse>',
          path('M880 170 L936 170', 'none', '#D9DEE1', 6), path('M820 179 L900 181', 'none', GREY, 3)]
    for s in (-1, 1):
        o.append(poly(mir([(262, 158), (190, 140), (158, 140), (176, 158)], s), FIN, N, 1.1))
    o += [rect(96, 152, 26, 14, GREY, N, 1, 2), rect(96, 174, 26, 14, GREY, N, 1, 2),
          light(407, 40, RED), light(407, 300, GREEN),
          f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(706, 26, 4, RED, "none", 0)}<text x="716" y="30">LEFT</text>'
          f'{circ(706, 316, 4, GREEN, "none", 0)}<text x="716" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views
def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = [SVG.format(c=' class="sk-turn"'), nb.sky(k, 314),
         '<path class="sk-bg" d="M497 318 V340 M503 318 V340" stroke="#F3F0E8" stroke-width="2"></path>']
    for s in (-1, 1):
        o.append(poly([(500 + s * 22, 202), (500 + s * 60, 100), (500 + s * 50, 98), (500 + s * 12, 200)], FIN2 if rear else FIN, N, 1.1))
        if rear:
            o.append(poly([(500 + s * 22, 202), (500 + s * 56, 110), (500 + s * 52, 109), (500 + s * 17, 201)], FIN, N, .8))
        o += [poly([(500 + s * 30, 228), (500 + s * 160, 236), (500 + s * 160, 240), (500 + s * 30, 234)], WING, N, 1),
              poly([(500 + s * 34, 222), (500 + s * 300, 226), (500 + s * 300, 230), (500 + s * 34, 232)], WING, N, 1.3),
              rect(500 + s * 170 - 4, 231, 8, 12, GREY, N, .8),
              poly([(500 + s * 30, 212), (500 + s * 70, 220), (500 + s * 30, 222)], WING, N, 1)]
        if rear:
            o.append(poly([(500 + s * 40, 230), (500 + s * 296, 229), (500 + s * 296, 231), (500 + s * 40, 234)], SURF, N, .7))
        else:
            o += [rect(500 + s * 38 - 11, 224, 22, 28, '#D5DBDF', N, 1.1, 3), rect(500 + s * 38 - 8, 227, 16, 22, DARK, N, .8, 2)]
    o += [f'<ellipse cx="500" cy="196" rx="16" ry="14" fill="{GLASS}" stroke="{N}" stroke-width="1.2"></ellipse>',
          f'<ellipse cx="500" cy="222" rx="34" ry="26" fill="{BODY}" stroke="{N}" stroke-width="1.6"></ellipse>']
    if rear:
        for s in (-1, 1):
            cx = 500 + s * 18
            o += [circ(cx, 222, 16, GREY, N, 1.3), circ(cx, 222, 11, DARK, N, 1), circ(cx, 222, 5, '#3A2B22', 'none', 0)]
            o += [path(f'M{cx} 206 V211 M{cx} 233 V238 M{cx - 16} 222 H{cx - 11} M{cx + 11} 222 H{cx + 16}', 'none', N, .8)]
        o.append(rect(498, 246, 4, 18, GREY, N, .7))
    else:
        o += [circ(500, 222, 14, '#D9DEE1', GREY, 1), circ(500, 222, 2, N, 'none', 0), circ(514, 198, 3, GREY, N, .8)]
    # centre fuel tank, nose and main gear
    o += [rect(496, 246, 8, 10, GREY, N, .8), circ(500, 268, 14, '#D9DEE1', N, 1.2)]
    o += [rect(498, 282, 4, 16, GREY, N, .7), rect(492, 296, 16, 20, DARK, N, .8, 3)]
    for s in (-1, 1):
        gx = 500 + s * 110
        o += [rect(gx - 3, 232, 6, 60, GREY, N, .8), rect(gx - 7, 288, 14, 28, DARK, N, .8, 3)]
    o += [light(200, 228, RED if rear else GREEN), light(800, 228, GREEN if rear else RED),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
NBT = {n: p for n, _, p, _ in nb.PARTS}
NBV = {v: {r[0]: r[7] for r in rows} for v, rows in nb.VIEWS.items()}
PARTS = [
    (1, 'Radome', NBT[1], (872, 206, 80, 42, (928, 228), None)),
    (2, 'Radar', 'A powerful radar in the nose that finds other aircraft far ahead, even through cloud and at night, and shows them to the pilot. Modern ones steer their beam electronically, without moving.',
     (856, 212, 34, 30, (900, 150), (884, 222))),
    (3, 'Pitot tube', 'A thin tube at the very tip of the nose, ahead of the disturbed air, that measures the airspeed. Test aircraft carry a long one; many fighters have small ones on the sides of the nose.',
     (950, 218, 30, 14, (975, 190), (966, 225))),
    (4, 'Canopy', 'The clear bubble over the cockpit, made of thick, strong acrylic that can stop a bird at high speed. It gives the pilot a view all round and even behind, which matters a great deal in a fighter.',
     (700, 170, 130, 30, (760, 140), (760, 176))),
    (5, 'Ejection seat', 'A seat with a rocket under it. If the aircraft cannot be saved, the pilot pulls a handle: the canopy is blown away, the seat fires the pilot clear and a parachute opens by itself, even from the ground.',
     (760, 184, 44, 52, (774, 214), None)),
    (6, 'Head-up display', 'A small sheet of glass in front of the pilot\'s eyes. Speed, height and heading are projected on it, so the pilot can read them while still looking out ahead.',
     (798, 184, 18, 16, (830, 140), (806, 193))),
    (7, 'Cockpit', 'Room for one pilot, or two one behind the other. The pilot flies with a stick on the right and the throttles on the left, with the most-used switches on them, so the hands never have to leave them.',
     (700, 186, 130, 54, (730, 226), None)),
    (8, 'Refuelling probe', 'A pipe that swings out beside the nose. The pilot flies it into a basket at the end of a hose trailing from a tanker aircraft and takes on fuel in flight, so the jet can stay up for hours.',
     (830, 184, 84, 22, (960, 150), (905, 189))),
    (9, 'Air intakes', 'Two openings under the wing roots that feed air to the two engines. Their shape slows the air down before it reaches the engines, even when the jet flies faster than sound.',
     (580, 232, 102, 30, (620, 248), None)),
    (10, 'Leading-edge extensions', 'Long, thin strips that run forward from the wing roots along the fuselage. At high angles of attack they make strong swirls of air over the wing, which keep it lifting when an ordinary wing would stall.',
     (520, 212, 290, 12, (700, 162), (700, 217))),
    (11, 'Engines (two afterburning turbofans)', 'Two small, very powerful turbofans side by side in the back of the fuselage, each pushing about as hard as the weight of a large car. With two engines, the jet can get home if one fails.',
     (150, 212, 310, 34, (300, 236), None)),
    (12, 'Afterburners', 'Long pipes behind the engines where more fuel is sprayed into the hot exhaust and burned. That gives about half as much thrust again, for take-off or to go faster than sound, but it uses fuel very fast.',
     (104, 214, 46, 30, (127, 229), None)),
    (13, 'Exhaust nozzles', 'Rings of overlapping flaps at the back of each engine. They open wide when the afterburner is lit and close down at normal power, to get the most push from the gas.',
     (68, 206, 32, 44, (40, 282), (84, 240))),
    (14, 'Wing', 'A short, thin wing, swept back, with a small span for its weight. It is made for speed and for tight turns, not for long, calm flights; it carries several tonnes of fuel inside.',
     (352, 208, 208, 20, (420, 218), None)),
    (15, 'Leading-edge flaps', 'The whole front edge of the wing droops down in a turn or at low speed, so the air follows the curve and the wing keeps lifting. The computer moves them by itself.', None),
    (16, 'Flaperons', 'Hinged surfaces along the back of the wing that do two jobs: they go down together as flaps for take-off and landing, and move in opposite directions as ailerons to roll the jet.', None),
    (17, 'All-moving tailplane', 'Each half of the tailplane turns as one piece, with no separate elevator. That gives a lot of control at very high speed; moved in opposite directions they also help the jet roll.',
     (100, 222, 136, 20, (200, 232), None)),
    (18, 'Twin fins', 'Two fins, tilted outward. A fighter often flies with its nose high, where the fuselage hides a single fin from the airflow; two fins, set apart, still keep it steady.',
     (190, 110, 80, 70, (232, 140), None)),
    (19, 'Rudders', 'A rudder on each fin, moved together with the pedals. At take-off they can also turn inward together, to help lift the nose.',
     (150, 90, 32, 106, (168, 128), None)),
    (20, 'Airbrake', 'A large panel on top of the fuselage, behind the cockpit, that rises into the airflow to slow the jet down quickly, for example before landing or to stay behind another aircraft.',
     (560, 186, 84, 12, (600, 140), (600, 193))),
    (21, 'Arrestor hook', 'A strong hook under the tail. On an aircraft carrier it catches a cable across the deck and stops the jet in about 100 m; on land it is used in an emergency, if the brakes fail.',
     (132, 250, 120, 14, (200, 290), (200, 257))),
    (22, 'External fuel tank', 'An extra tank that hangs under the fuselage or the wings, shaped to make little drag. It can be dropped in flight when it is empty, so the jet can fly further.',
     (470, 258, 222, 28, (580, 272), None)),
    (23, 'Pylons', 'Fittings under the wings and the fuselage that carry fuel tanks and other stores. Each has a lock that holds the load and can release it in flight.',
     (446, 224, 18, 16, (452, 262), (455, 232))),
    (24, 'Nose landing gear', 'A strong nose leg that steers on the ground. A carrier version also has a bar on it that hooks into the catapult, which throws the jet from 0 to about 250 km/h in two seconds.',
     (818, 248, 26, 68, (868, 302), (834, 296))),
    (25, 'Main landing gear', 'Two legs, one under each side of the fuselage, each with one wheel. They are short and very strong, built for hard landings, and fold forward or sideways into the fuselage.',
     (402, 254, 38, 62, (360, 300), (418, 296))),
    (26, 'Fuel tanks', 'Tanks in the wings and in the fuselage behind the cockpit hold about 5 to 7 t of fuel. The engines burn it very fast, so most missions need external tanks or a tanker.',
     (480, 198, 190, 13, (520, 166), (520, 204))),
    (27, 'Navigation lights', NBT[35], (340, 206, 22, 16, (350, 168), (352, 214))),
    (28, 'Antennas', 'Small blades on top of and under the fuselage for the radios, the transponder and navigation. They are kept small and flat to make as little drag as possible.',
     (492, 182, 18, 14, (460, 150), (502, 190))),
    (29, 'Fuselage', 'The body of the jet is short and packed full: the radar in the nose, the cockpit, fuel tanks, and the two engines at the back, which take up most of its length.',
     (230, 196, 90, 14, (276, 206), None)),
]
DESC = {n: p for n, _, p, _ in PARTS}

TOP = [
    (14, 380, 96, 120, 30, (440, 110), None, None),
    (15, 486, 80, 18, 20, (560, 66), (494, 90), 'From above, the leading-edge flaps run along the whole front edge of the wing.'),
    (16, 362, 56, 22, 80, (300, 96), (372, 100), 'From above you see the flaperons along the back edge of the wing, from the root nearly to the tip.'),
    (10, 560, 132, 200, 20, (690, 110), (680, 147), None),
    (9, 600, 194, 64, 14, (640, 236), (630, 201), 'From above, the intakes are hidden under the leading-edge extensions, one on each side.'),
    (17, 140, 88, 100, 60, (110, 120), (160, 112), None),
    (18, 156, 140, 106, 18, (220, 96), (200, 148), 'From above you see that the two fins lean outward, away from each other.'),
    (4, 732, 161, 76, 18, (775, 170), None, None),
    (20, 570, 164, 80, 12, (610, 170), None, None),
    (8, 820, 175, 84, 10, (870, 222), (870, 181), None),
    (13, 96, 152, 26, 36, (50, 170), (100, 170), 'From above you see the two nozzles side by side at the back, one for each engine.'),
    (26, 380, 200, 160, 70, (470, 306), (470, 244), None),
    (23, 406, 226, 78, 42, (370, 290), (440, 231), None),
    (22, 470, 163, 220, 14, (520, 196), (520, 175), 'From above, the centre fuel tank is hidden under the fuselage.'),
    (27, 396, 30, 22, 20, (470, 26), (407, 40), NBV['top'][35]),
]
FRONT = [
    (1, 486, 208, 28, 28, (500, 222), None, None),
    (4, 484, 182, 32, 18, (604, 170), (508, 192), None),
    (9, 451, 224, 22, 28, (462, 240), None, 'From ahead you look into the two intakes, one on each side under the wing roots.'),
    (18, 440, 98, 40, 104, (400, 140), (455, 140), 'From ahead the two fins lean outward, like a V.'),
    (14, 240, 222, 200, 12, (300, 228), None, None),
    (27, 190, 218, 20, 20, (190, 184), (200, 228), NBV['front'][35]),
    (17, 600, 228, 120, 12, (680, 204), (660, 235), None),
    (22, 486, 254, 28, 28, (500, 268), None, None),
    (23, 322, 230, 16, 16, (330, 280), (330, 240), None),
    (24, 490, 282, 20, 34, (540, 304), (502, 304), None),
    (25, 600, 232, 24, 84, (650, 300), (612, 300), None),
]
REAR = [
    (13, 466, 206, 32, 32, (482, 222), None, 'From behind you look into the two round nozzles, side by side.'),
    (12, 502, 206, 32, 32, (518, 222), None, 'From behind, deep inside the nozzles, are the afterburners. When they are lit you see a bright ring of flame.'),
    (19, 528, 100, 40, 100, (590, 130), (545, 140), 'From behind you see the rudders on the back edges of both fins.'),
    (16, 260, 226, 180, 12, (330, 232), None, None),
    (17, 560, 228, 120, 12, (640, 232), None, None),
    (21, 494, 244, 12, 22, (560, 290), (500, 258), None),
    (27, 790, 218, 20, 20, (800, 184), (800, 228), NBV['rear'][35]),
    (25, 376, 232, 24, 84, (350, 300), (388, 300), None),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('afterburner', 'Engines', 'Afterburner', 'A part behind a jet engine where extra fuel is burned in the exhaust. It gives a lot more thrust for a short time, for take-off or to fly faster than sound, but burns fuel several times as fast.', [KEY, 'side', 12], ['afterburner', 'reheat']),
    ('ejection-seat', 'Airport and safety', 'Ejection seat', 'A seat with a rocket under it that throws the pilot clear of a crashing aircraft. A parachute then opens by itself.', [KEY, 'side', 5], ['ejection seat', 'eject', 'ejector seat']),
    ('g-force', 'Size and speed', 'g-force', 'How many times your own weight you feel. Sitting still you feel 1 g; in a tight turn a fighter pilot feels up to 9 g, nine times their weight, and wears a special suit to stay awake.', None, ['g-force', 'g', 'load factor']),
    ('supersonic', 'Size and speed', 'Supersonic', 'Faster than sound, above Mach 1, about 1,200 km/h near the ground and about 1,060 km/h high up. The air in front cannot get out of the way in time, so it piles up into a shock wave, which is heard on the ground as a sonic boom.', [KEY, 'side', 12], ['supersonic', 'sound barrier', 'sonic boom']),
]


# ====================================================================== entry
def entry():
    return bj.hc_entry(KEY, 'cargo', 'Fighter jet', 'Twin-engine fighter jet', 'Cargo and military aircraft',
                       'A small, very fast military jet built to fly high, turn hard and climb quickly, faster than sound if it has to. Two engines with afterburners sit side by side in the tail, one pilot sits under a clear bubble canopy, and the whole jet is about as long as a city bus and a half.',
                       [['Length', 'about 17 to 19 m'], ['Wingspan', 'about 11 to 14 m'], ['Height', 'about 5 m'], ['Crew', 'one or two'],
                        ['Engines', 'two afterburning turbofans'], ['Top speed', 'about Mach 1.8 to 2.5'], ['Range', 'about 2,000 to 3,000 km with extra tanks'],
                        ['MTOW', 'about 23 to 30 t'], ['Examples', 'Boeing F/A-18, Boeing F-15']],
                       PARTS, VIEWS, DESC)


if __name__ == '__main__':
    bj.run(KEY, side, end, top, entry, PARTS, VIEWS, TERMS, 18)
