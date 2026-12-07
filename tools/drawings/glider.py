"""Glider, or sailplane (SHIPS entry 'glider', group 'light'): side, top, front and rear views, its parts, and the
glossary terms it adds.

    python3 tools/drawings/glider.py

Writes the four drawings (<sc-if value="{{is.glider}}"> and gliderF, R, T) before <!--end drawings-->, the SHIPS
entry before /*end craft*/, its glossary terms before /*end gloss*/ and its length in LEN, all between markers, so
running it again replaces them. Helpers and colours come from narrowbody.py, the installer from helicopter.py.

A generic two-seat glider with a T-tail, drawn for this site: no markings, not traced from any drawing. Side view:
nose to the right, about 95 units to the metre. Top view: its own scale, as the span is more than twice the length.
Front and rear views: about 52 units to the metre.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrowbody as nb  # noqa: E402
import turboprop as tp  # noqa: E402
import helicopter as hc  # noqa: E402
from narrowbody import (f, path, poly, rect, circ, text, badge, sides,  # noqa: E402
                        N, INK, GREY, LG, DARK, SKIN, SKIN2, WING, SURF, SURF2, FIN, FIN2,
                        RED, GREEN, CONCRETE, DASH)

KEY = 'glider'
SVG = hc.SVG
CY = 170
EXT = '#B7C2C8'   # the airbrakes, drawn extended


def Y(d, s):
    return CY - d if s < 0 else CY + d


# ====================================================================== side view
FUS = ('M905 236 C905 214 884 196 850 190 L760 186 C700 186 640 190 600 196 L200 216 L120 220 L118 232 L200 236 '
       'L600 262 C660 272 740 276 800 274 C860 272 905 258 905 236 Z')


def side():
    k = KEY
    o = [SVG.format(c=''), nb.sky(k, 316),
         '<path class="sk-bg" d="M300 330 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         '<ellipse class="sk-bg" cx="520" cy="318" rx="380" ry="3" fill="#000" fill-opacity=".16"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop>'
         f'<stop offset="1" stop-color="{SKIN2}"></stop></linearGradient></defs>']
    # fin and rudder with the small fin under the boom for the tail wheel; T-tail stabiliser and elevator on top
    o += [poly([(300, 214), (200, 60), (150, 60), (130, 226)], FIN, N, 1.4),
          poly([(166, 60), (150, 60), (130, 222), (150, 220)], FIN2, N, 1),
          poly([(250, 234), (170, 292), (150, 292), (140, 230)], FIN, N, 1.1),
          poly([(236, 62), (156, 52), (126, 54), (152, 66)], WING, N, 1.1),
          poly([(156, 52), (126, 54), (138, 62), (160, 62)], SURF, N, .8),
          path('M204 74 L246 74 L251 69', 'none', N, 1.8)]
    # fuselage and the canopy; the yaw string on the canopy
    o += [path(FUS, f'url(#skin{k})', N, 1.6),
          path('M650 194 C680 168 790 158 874 200 C820 194 720 192 650 194 Z', INK, N, 1.2),
          path('M690 182 C730 170 790 168 830 182', 'none', '#FFFFFF', 3, ' stroke-opacity=".25" stroke-linecap="round"'),
          path('M838 178 L822 176', 'none', RED, 1.8, ' stroke-linecap="round"')]
    # inside, dashed: two seats one behind the other, the pilots' parachutes, instrument panel, trim lever
    o += [path('M800 262 L792 214 M800 262 L846 264', 'none', GREY, 1.6, ' ' + DASH),
          path('M700 264 L692 214 M700 264 L746 266', 'none', GREY, 1.6, ' ' + DASH),
          rect(676, 214, 16, 38, 'none', GREY, 1.2, 4, ' ' + DASH), rect(776, 214, 16, 38, 'none', GREY, 1.2, 4, ' ' + DASH),
          rect(838, 200, 12, 30, 'none', GREY, 1.2, 2, ' ' + DASH),
          path('M766 256 L770 242', 'none', GREY, 2, ' ' + DASH)]
    # tow release hooks, main wheel, tail wheel
    o += [rect(878, 256, 12, 7, DARK, N, .7, 2), rect(644, 266, 12, 7, DARK, N, .7, 2),
          circ(690, 294, 22, DARK, N, 1), circ(690, 294, 8, LG, N, .8),
          circ(160, 304, 12, DARK, N, 1), circ(160, 304, 4, LG, N, .8)]
    # the wing seen end-on, with the airbrake blades raised out of it
    o += [rect(589, 158, 4, 28, EXT, N, .8), rect(597, 160, 4, 26, EXT, N, .8),
          path('M540 196 C560 186 610 180 650 182 C662 184 662 194 650 196 C610 200 570 200 540 196 Z', WING, N, 1.3),
          path('M542 196 L560 196', 'none', SURF, 3),
          text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view
def LE(d):
    return 540 - d * 0.06


def TE(d):
    return 505 + d * 0.06


def strip(d0, d1, edge, off0, off1, s, steps=4):
    ds = [d0 + (d1 - d0) * i / steps for i in range(steps + 1)]
    return [(edge(d) + off0, Y(d, s)) for d in ds] + [(edge(d) + off1, Y(d, s)) for d in reversed(ds)]


def wing_pts():
    return [(LE(150), Y(150, -1)), (LE(0), CY), (LE(150), Y(150, 1)), (TE(150), Y(150, 1)), (TE(0), CY), (TE(150), Y(150, -1))]


def stab_pts(s):
    return [(402, Y(2, s)), (398, Y(34, s)), (386, Y(34, s)), (384, Y(2, s))]


TOPFUS = ('M620 170 C620 160 610 155 590 155 L540 156 C520 158 500 164 470 166 L384 168 L380 170 L384 172 L470 174 '
          'C500 176 520 182 540 184 L590 185 C610 185 620 180 620 170 Z')


def top():
    o = [SVG.format(c=' class="sk-turn"'),
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="#9DB07E"></rect>',
         '<path class="sk-bg" d="M0 60 H1000 M0 280 H1000" stroke="#A9BB8A" stroke-width="40" stroke-opacity=".6"></path>']
    sh = poly(wing_pts(), '#000', 'none', 0) + ''.join(poly(stab_pts(s), '#000', 'none', 0) for s in (-1, 1)) + path(TOPFUS, '#000', 'none', 0)
    o.append(f'<g class="sk-bg" transform="translate(12 14)" opacity=".13">{sh}</g>')
    o += [path(TOPFUS, SKIN, N, 1.5), poly(wing_pts(), WING, N, 1.4)]
    for s in (-1, 1):
        o += [poly(strip(90, 146, TE, 0, 6, s), SURF2, N, .8),
              rect(521, min(Y(30, s), Y(60, s)), 5, 30, EXT, N, .8, 1)]
    o.append(poly(strip(12, 80, LE, -3, -18, 1), '#4F86C6', GREY, 1.2, f' fill-opacity=".25" {DASH}'))
    o += [path('M546 160 C560 156 600 158 612 166 C616 170 616 170 612 174 C600 182 560 184 546 180 C540 176 540 164 546 160 Z', INK, N, 1),
          poly([(470, 170), (388, 168), (384, 170), (388, 172)], FIN, N, 1)]
    for s in (-1, 1):
        o += [poly(stab_pts(s), WING, N, 1.2), poly([(390, Y(2, s)), (390, Y(33, s)), (386, Y(34, s)), (384, Y(2, s))], SURF, N, .8)]
    o += [f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(796, 26, 4, RED, "none", 0)}<text x="806" y="30">LEFT</text>'
          f'{circ(796, 316, 4, GREEN, "none", 0)}<text x="806" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views
def wing_y(x):
    dx = abs(x - 500)
    return 244 - dx / 440 * 16, 250 - dx / 440 * 18


def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = [SVG.format(c=' class="sk-turn"'), nb.sky(k, 314)]
    # fin and T-tail, behind the fuselage seen from ahead
    o += [poly([(496, 244), (498, 150), (502, 150), (504, 244)], FIN2 if rear else FIN, N, 1.1),
          rect(416, 144, 168, 6, WING, N, 1)]
    if rear:
        o.append(rect(422, 147, 156, 3, SURF, N, .6))
    else:
        o.append(circ(500, 158, 2.5, DARK, N, .6))
    # the wing, the airbrakes raised out of it, the ailerons from behind, wingtip skids
    for s in (-1, 1):
        tip = 500 + s * 440
        o.append(poly([(500, 244), (tip, wing_y(tip)[0]), (tip, wing_y(tip)[1]), (500, 250)], WING, N, 1.2))
        a, b = 500 + s * 60, 500 + s * 140
        o.append(poly([(a, wing_y(a)[0]), (a, wing_y(a)[0] - 14), (b, wing_y(b)[0] - 14), (b, wing_y(b)[0])], EXT, N, .8))
        if rear:
            a, b = 500 + s * 270, 500 + s * 436
            o.append(poly([(a, wing_y(a)[1] - 3), (b, wing_y(b)[1] - 2.5), (b, wing_y(b)[1]), (a, wing_y(a)[1])], SURF2, N, .7))
        o.append(path(f'M{tip - s * 6} {f(wing_y(tip)[1])} Q{tip - s * 4} {f(wing_y(tip)[1] + 8)} {tip + s * 2} {f(wing_y(tip)[1] + 2)}', 'none', DARK, 2.4))
    # fuselage end-on, canopy, wheel
    if rear:
        o += [rect(494, 296, 12, 20, DARK, N, .8, 4)]
    else:
        o += [rect(490, 292, 20, 24, DARK, N, .8, 6)]
    o += [path('M482 262 C482 248 490 242 500 242 C510 242 518 248 518 262 L518 278 C518 290 510 294 500 294 C490 294 482 290 482 278 Z',
               '#EEF0EE' if rear else SKIN, N, 1.5),
          path('M484 246 C486 232 494 224 500 224 C506 224 514 232 516 246 Z', INK, N, 1)]
    if not rear:
        o.append(rect(497, 288, 6, 4, DARK, N, .5))
    o += [sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
PARTS = [
    (1, 'Wing', 'Very long, thin wings, 15 to 18 m from tip to tip, more than twice the length of the glider. Long, slender wings lose the least energy, so the glider sinks only about half a metre a second through still air.',
     (538, 178, 126, 24, (510, 150), (560, 194))),
    (2, 'Airbrakes', 'Metal blades that rise out of the top and bottom of each wing when the pilot pulls a blue lever. They spoil the lift and add drag, so the glider can come down steeply and land on a short field. Drawn here raised.',
     (586, 156, 18, 30, (580, 120), (595, 162))),
    (3, 'Ailerons', 'Long hinged strips on the outer back edge of each wing, moving in opposite directions to roll the glider into a turn. Gliders turn a lot, circling in rising air.', None),
    (4, 'Canopy', 'One big clear bubble over the whole cockpit, hinged at the side or the front. It gives the pilot a view almost all round, which matters when many gliders circle together in the same rising air.',
     (650, 160, 224, 40, (760, 176), None)),
    (5, 'Cockpit', 'One or two seats, one behind the other, in which the pilots half lie back to keep the fuselage slim. In a two-seater used for training, the instructor sits behind and has a second set of controls.',
     (680, 200, 180, 70, (720, 240), None)),
    (6, 'Instrument panel and variometer', 'A few instruments: speed, height, compass, a radio and, most important, the variometer, which shows whether the glider is going up or down and beeps faster as it climbs. Many gliders also have a small computer for the route.',
     (834, 196, 20, 38, (846, 215), None)),
    (7, 'Tow release hooks', 'Hooks for the launch cable: one in the nose for a tow behind an aeroplane, one under the belly for the winch. The pilot pulls a yellow knob to let go, and the hook releases by itself if the pull comes from behind.',
     (874, 250, 20, 16, (930, 280), (884, 260))),
    (8, 'Main wheel', 'A single wheel under the middle of the fuselage, often folding up in flight, with a brake. On the ground the glider rests on it with one wingtip down.',
     (668, 272, 44, 44, (690, 294), None)),
    (9, 'Tail wheel', 'A small wheel, or just a skid, under the tail. It protects the fuselage on the ground and when the glider is pulled along by hand or behind a car.',
     (146, 290, 28, 28, (100, 300), (160, 304))),
    (10, 'Wingtip skids', 'Small skids or wheels under each wingtip. A glider has only one main wheel, so it always rests on one wingtip; at the start of a launch a helper runs along holding the wing level.', None),
    (11, 'Vertical fin', 'The fin at the end of the thin tail boom. Like the feathers on an arrow, it keeps the glider pointing into the airflow.',
     (130, 60, 170, 160, (220, 150), None)),
    (12, 'Rudder', 'The hinged back part of the fin, moved with pedals. In a turn the pilot uses it together with the ailerons, so the glider turns neatly instead of slipping sideways.',
     (130, 60, 38, 162, (152, 120), None)),
    (13, 'Horizontal stabiliser (T-tail)', 'The small wing on top of the fin, a T-tail. Up there it stays clear of the grass and crops in a field landing.',
     (124, 50, 114, 18, (300, 40), (230, 62))),
    (14, 'Elevator', 'The hinged back part of the horizontal stabiliser, moved with the stick. It raises or lowers the nose, and with it the speed: nose down to fly faster, nose up to fly slower.',
     (124, 50, 38, 14, (80, 40), (134, 58))),
    (15, 'Total energy probe', 'A thin tube pointing forward from the fin, connected to the variometer. It makes the variometer show only real rising or sinking air, not the climb the pilot gets just by pulling up and slowing down.',
     (200, 64, 54, 14, (290, 90), (244, 74))),
    (16, 'Water ballast tanks', 'Tanks or bags inside the wings that can be filled with up to about 200 litres of water. A heavier glider flies faster for the same glide angle, which helps on strong days; the water is dumped before landing.', None),
    (17, 'Yaw string', 'A short piece of wool taped on the canopy in front of the pilot. If it blows straight back, the glider flies straight into the airflow; if it points sideways, the pilot adds rudder. The simplest instrument there is.',
     (820, 172, 26, 12, (850, 140), (832, 178))),
    (18, 'Trim', 'A small lever beside the stick that sets a spring on the elevator controls. The pilot trims the glider for the speed wanted, so it flies at that speed hands off.',
     (758, 238, 18, 20, (770, 300), (768, 248))),
    (19, 'Parachute', 'Glider pilots wear a parachute as the back cushion of the seat. It is for the rare emergency, such as a collision with another glider.',
     (676, 212, 16, 40, (650, 230), (684, 232))),
    (20, 'Fuselage', 'A slim pod for the pilots and a thin tail boom, made of glass or carbon fibre and polished smooth, because every bit of drag costs height.',
     (300, 196, 300, 60, (420, 226), None)),
]
DESC = {n: p for n, _, p, _ in PARTS}

TOP = [
    (1, 505, 22, 40, 148, (600, 90), (530, 95), 'From above you see how long and slender the wings are: their span is more than twice the length of the fuselage, and they are narrow, less than 1 m at the root.'),
    (2, 518, 108, 12, 34, (600, 130), (524, 125), None),
    (3, 508, 24, 14, 58, (470, 50), (514, 52), None),
    (16, 515, 182, 30, 70, (600, 230), (532, 220), None),
    (4, 544, 156, 72, 28, (580, 170), None, None),
    (20, 384, 164, 130, 12, (440, 170), None, None),
    (13, 384, 136, 20, 68, (360, 110), (392, 140), None),
    (14, 382, 174, 10, 32, (360, 230), (386, 196), None),
]
FRONT = [
    (1, 60, 226, 380, 26, (250, 180), (250, 240), None),
    (10, 54, 228, 20, 20, (60, 190), (60, 238), None),
    (4, 482, 222, 36, 24, (440, 200), (490, 234), None),
    (8, 488, 290, 24, 26, (540, 300), (500, 304), None),
    (11, 494, 150, 12, 94, (540, 180), (503, 190), None),
    (13, 416, 142, 168, 10, (620, 130), (580, 147), None),
    (15, 494, 152, 12, 12, (450, 130), (500, 158), 'Seen from ahead, the total energy probe is a small tube at the front of the fin, just under the tail.'),
    (2, 356, 216, 90, 24, (400, 180), (400, 230), None),
]
REAR = [
    (3, 60, 226, 175, 22, (150, 190), (150, 238), None),
    (2, 556, 216, 90, 24, (600, 180), (600, 230), None),
    (12, 494, 150, 12, 94, (560, 200), (503, 210), None),
    (14, 416, 142, 168, 10, (380, 120), (420, 148), None),
    (10, 926, 228, 20, 20, (940, 190), (940, 238), None),
    (9, 492, 294, 16, 24, (540, 300), (500, 306), 'From behind you see the small tail wheel; the main wheel is hidden behind it, under the cockpit.'),
    (20, 482, 242, 36, 52, (440, 270), (484, 268), None),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('thermal', 'Size and speed', 'Thermal', 'A column of warm air rising from ground heated by the sun, such as a field or a town. Gliders circle inside it to climb, often several metres a second, then glide on to the next one.', None, ['thermal', 'thermals', 'rising air']),
    ('glide-ratio', 'Size and speed', 'Glide ratio', 'How far an aircraft glides forward for each metre of height it loses, without an engine. A good glider manages 40 to 60, so from 1 km up it can glide 40 km or more; an airliner manages about 17.', [KEY, 'side', 1], ['glide ratio', 'glide']),
    ('aerotow', 'Airport and safety', 'Aerotow and winch launch', 'The two usual ways to launch a glider. In an aerotow a small aeroplane pulls it up on a rope to about 600 m; with a winch a long cable is wound in fast and the glider climbs steeply, like a kite, to about 400 m.', [KEY, 'side', 7], ['aerotow', 'winch', 'launch']),
    ('variometer', 'Systems', 'Variometer', 'An instrument that shows how fast an aircraft is climbing or sinking, usually with a sound that rises in pitch as it climbs. It is how glider pilots find rising air.', [KEY, 'side', 6], ['variometer']),
]


# ====================================================================== entry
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
    facts = [['Length', 'about 7 to 8.5 m'], ['Wingspan', 'about 15 to 18 m'], ['Seats', 'one or two, one behind the other'], ['Engine', 'none'],
             ['Glide ratio', 'about 40 to 60'], ['Weight', 'about 300 to 600 kg'], ['Cruise speed', 'about 90 to 150 km/h'],
             ['Examples', 'Schempp-Hirth Discus, Schleicher ASK 21']]
    js = lambda v: json.dumps(v, ensure_ascii=False)
    return (f"{{ id: '{KEY}', /*views*/views: {json.dumps(views, ensure_ascii=False, separators=(',', ':'))},/*end*/ group: 'light', "
            f"label: {js('Glider')}, title: {js('Glider (sailplane)')}, kicker: {js('Light aircraft and gliders')},\n"
            f"  intro: {js('An aircraft with no engine. An aeroplane or a winch pulls it into the air; then it glides, slowly sinking, and climbs again by circling in rising warm air. With good weather, gliders fly hundreds of kilometres in a day, on nothing but sunshine.')},\n"
            f"  facts: {js(facts)},\n"
            f"  list: {js([x[1] for x in PARTS])},\n"
            "  spots: [\n" + ',\n'.join('  ' + js(z) for z in spots) + '] },')


if __name__ == '__main__':
    hc.KEY, hc.side, hc.end, hc.top, hc.entry, hc.TERMS = KEY, side, end, top, entry, TERMS
    tp.PARTS, tp.VIEWS, tp.TERMS = PARTS, VIEWS, TERMS
    bad = tp.check()
    hc.install(8)
    print(f'{KEY} written: {len(PARTS)} parts, {sum(1 for p in PARTS if p[3])} on the side view, '
          + ', '.join(f'{len(r)} {v}' for v, r in VIEWS.items()) + f', {len(TERMS)} glossary terms' + (f'; {bad} problems' if bad else ''))
