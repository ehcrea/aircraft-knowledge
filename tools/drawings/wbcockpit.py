"""Aircraft structure: the flight deck of a wide-body airliner (SHIPS entry 'wbcockpit', group 'struct'), and its
glossary terms.

    python3 tools/drawings/wbcockpit.py

Writes the drawing (<sc-if value="{{is.wbcockpit}}">) before <!--end drawings-->, the SHIPS entry before /*end craft*/,
the glossary terms before /*end gloss*/ and the drawing's words in SVGT, all between markers, so running it again
replaces them. Run it after wbsection.py, so the flight deck follows the fuselage section in the list.

Seen from behind the pilots' seats, looking forward: the captain sits on the left, the first officer on the right,
either side of the centre line at x = 500. A generic layout drawn for this site, not any one aircraft's. The 3D
model (wbcockpit() in tools/models/model3d.js) uses the same x and y, with depth towards the nose.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from narrowbody import f, path, poly, rect, circ, text, badge, N, DARK, FONT  # noqa: E402
from wbsection import check, install, mirror  # noqa: E402

KEY = 'wbcockpit'
WORDS = ['FLIGHT DECK', 'from behind, looking forward', 'dashed: hidden from view']
WALL, PANEL, SCREEN, BROW, SEATC, LIGHT = '#6C7A84', '#4A5864', '#0E1A22', '#2F3C45', '#33414B', '#E9ECEE'
WIN = {'front': [(378, 36), (496, 44), (496, 110), (366, 110)], 'side': [(236, 52), (364, 38), (352, 110), (226, 118)],
       'aft': [(110, 74), (224, 56), (214, 122), (100, 136)]}
SCREENS = {'pfd': 276, 'nd': 346, 'eicas': 468}


def pfd(x, y):
    return (rect(x + 14, y + 8, 36, 21, '#3B7CC4', sw=0) + rect(x + 14, y + 29, 36, 21, '#8A5A2B', sw=0)
            + path(f'M{x + 14} {y + 29} L{x + 50} {y + 29}', 'none', '#FFFFFF', 1) + path(f'M{x + 22} {y + 29} L{x + 29} {y + 29} L{x + 32} {y + 32} L{x + 35} {y + 29} L{x + 42} {y + 29}', 'none', '#F2C14E', 1.6)
            + rect(x + 3, y + 8, 9, 42, '#3A4650', sw=0) + rect(x + 52, y + 8, 9, 42, '#3A4650', sw=0)
            + rect(x + 3, y + 26, 9, 6, SCREEN, '#FFFFFF', .6) + rect(x + 52, y + 26, 9, 6, SCREEN, '#FFFFFF', .6))


def nd(x, y):
    cx, cy = x + 32, y + 52
    return (path(f'M{cx - 27} {cy - 24} A36 36 0 0 1 {cx + 27} {cy - 24}', 'none', '#FFFFFF', 1)
            + path(f'M{cx} {cy - 4} L{cx + 8} {cy - 22} L{cx + 13} {cy - 40}', 'none', '#D04FD0', 1.4)
            + circ(cx + 8, cy - 22, 1.6, '#D04FD0', 'none', 0) + circ(cx + 13, cy - 40, 1.6, '#D04FD0', 'none', 0)
            + path(f'M{cx - 18} {cy - 30} q6 -6 10 0 q4 5 -4 7 Z', '#3FA36B', 'none', 0)
            + poly([(cx, cy - 8), (cx - 4, cy), (cx + 4, cy)], 'none', '#FFFFFF', 1))


def eicas(x, y):
    o = ''
    for dx in (18, 46):
        o += circ(x + dx, y + 16, 9, 'none', '#FFFFFF', 1) + path(f'M{x + dx} {y + 16} L{x + dx + 6} {y + 10}', 'none', '#3FA36B', 1.4)
    o += ''.join(rect(x + 8, y + 32 + 5 * i, w, 2.4, c, sw=0) for i, (w, c) in enumerate(((34, '#F2C14E'), (26, '#FFFFFF'), (40, '#FFFFFF'), (22, '#3FA36B'))))
    return o


def svg():
    o = ['<svg viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">',
         f'<defs><linearGradient id="sky{KEY}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9DBBD0"></stop><stop offset="1" stop-color="#EEF3F2"></stop></linearGradient></defs>',
         rect(0, 0, 1000, 340, WALL, sw=0), poly([(0, 0), (1000, 0), (1000, 58), (0, 80)], '#5C6B75', 'none', 0)]
    # the windows, with the horizon far ahead, and the wipers on the windshield
    for k, pts in WIN.items():
        for q in (pts, mirror(pts)):
            o.append(poly(q, f'url(#sky{KEY})', N, 2))
    o.append(poly([(367.6, 100), (496, 100), (496, 110), (366, 110)], '#A9B3A4', 'none', 0) + poly([(504, 100), (632.4, 100), (634, 110), (504, 110)], '#A9B3A4', 'none', 0))
    o.append(poly(WIN['front'], 'none', N, 2) + poly(mirror(WIN['front']), 'none', N, 2))
    o.append(path('M448 108 L476 62 M552 108 L524 62', 'none', DARK, 2.6) + circ(448, 108, 3, DARK, 'none', 0) + circ(552, 108, 3, DARK, 'none', 0))
    # the standby compass on the centre post
    o.append(rect(489, 48, 22, 16, BROW, N, 1, rx=3) + circ(500, 56, 5, '#E8E2D0', N, .6) + path('M500 52.5 L500 59.5', 'none', '#D0453A', 1.2))
    # the overhead panel with rows of switches and lights
    o.append(poly([(352, 0), (648, 0), (630, 30), (370, 30)], PANEL, N, 1.4))
    sw = ''
    for j, y in enumerate((6, 14, 22)):
        for i, x in enumerate(range(378 + 4 * j, 622 - 4 * j, 12)):
            sw += rect(x, y, 6, 4, '#C9D3DA' if (i + j) % 5 else ('#3FA36B' if i % 2 else '#F2C14E'), sw=0, rx=1)
    o.append(sw)
    # glareshield with the autopilot panel and the two EFIS panels
    o.append(poly([(240, 110), (760, 110), (748, 136), (252, 136)], BROW, N, 1.4))
    o.append(rect(410, 115, 180, 15, '#22323D', '#8E9CA5', .8, rx=2) + ''.join(rect(x, 118, 18, 8, SCREEN, sw=0) + rect(x + 3, 121, 12, 2, '#E07B2A', sw=0) + circ(x + 25, 122.5, 3.5, '#8E9CA5', N, .6) for x in (418, 461, 504, 547)))
    for x0 in (270, 650):
        o.append(rect(x0, 115, 80, 15, '#22323D', '#8E9CA5', .8, rx=2) + circ(x0 + 14, 122.5, 4, '#8E9CA5', N, .6) + circ(x0 + 66, 122.5, 4, '#8E9CA5', N, .6)
                 + ''.join(rect(x0 + 24 + 9 * i, 120, 6, 5, '#C9D3DA', sw=0, rx=1) for i in range(4)))
    # the main instrument panel and its screens
    o.append(poly([(256, 136), (744, 136), (734, 206), (266, 206)], PANEL, N, 1.4))
    for x in (276, 346, 590, 660):
        o.append(rect(x, 141, 64, 58, SCREEN, '#22323D', 1.4, rx=2))
    o.append(rect(468, 141, 64, 58, SCREEN, '#22323D', 1.4, rx=2))
    o.append(pfd(276, 141) + pfd(660, 141) + nd(346, 141) + nd(590, 141) + eicas(468, 141))
    # standby instrument, landing gear lever
    o.append(rect(420, 148, 22, 22, SCREEN, '#22323D', 1, rx=2) + rect(424, 152, 14, 7, '#3B7CC4', sw=0) + rect(424, 159, 14, 7, '#8A5A2B', sw=0))
    o.append(rect(556, 144, 22, 52, '#3A4650', N, 1, rx=2) + ''.join(circ(x, 150, 2, '#3FA36B', 'none', 0) for x in (561, 567, 573))
             + path('M567 156 L567 182', 'none', '#C9D3DA', 3) + circ(567, 184, 6, LIGHT, N, 1) + circ(567, 184, 2.4, '#8E9CA5', 'none', 0))
    # the side consoles, with a nosewheel tiller and an oxygen mask box, and a tablet on each side wall
    for side in (1, -1):
        m = (lambda pts: pts) if side == 1 else mirror
        o.append(poly(m([(40, 250), (236, 240), (246, 340), (20, 340)]), PANEL, N, 1.4))
        o.append(rect(70 if side == 1 else 890, 264, 40, 22, '#3A4650', N, .8, rx=2))
        cx = 200 if side == 1 else 800
        o.append(circ(cx, 262, 12, '#22323D', '#8E9CA5', 1.6) + path(f'M{cx - 8} 262 L{cx + 8} 262', 'none', '#8E9CA5', 1.4) + circ(cx + 7 * side, 254, 3, LIGHT, N, .6))
        tx = 132 if side == 1 else 816
        o.append(path(f'M{tx + 26} 210 L{tx + 26} 240', 'none', '#22323D', 3)
                 + rect(tx, 172, 52, 38, '#22323D', N, 1, rx=3) + rect(tx + 4, 176, 44, 30, '#DCE6EA', sw=0)
                 + path(f'M{tx + 10} 200 L{tx + 20} 184 L{tx + 34} 192 L{tx + 42} 180', 'none', '#3B7CC4', 1.2) + rect(tx + 8, 179, 16, 2, '#8E9CA5', sw=0))
    # the centre pedestal: speed brake, thrust levers, flap lever, keypads, radio panels
    o.append(poly([(440, 208), (560, 208), (576, 340), (424, 340)], PANEL, N, 1.4))
    o.append(path('M452 212 L452 236 M486 212 L486 240 M514 212 L514 240 M548 212 L548 238', 'none', '#22323D', 2.4))
    o.append(path('M543 218 L547 218 M543 224 L547 224 M543 230 L547 230', 'none', '#C9D3DA', 1))
    o.append(rect(445, 214, 14, 6, LIGHT, N, .8, rx=2) + rect(477, 216, 18, 7, '#C9D3DA', N, .8, rx=3) + rect(505, 216, 18, 7, '#C9D3DA', N, .8, rx=3) + rect(541, 214, 14, 8, LIGHT, N, .8, rx=2))
    for x0 in (446, 504):
        keys = ''.join(rect(x0 + 5 + 7 * i, 268 + 5 * j, 5, 3.4, '#8E9CA5', sw=0, rx=.6) for i in range(6) for j in range(4))
        o.append(rect(x0, 246, 50, 44, '#2F3C45', N, 1, rx=2) + rect(x0 + 4, 249, 42, 16, SCREEN, sw=0)
                 + ''.join(rect(x0 + 7, 252 + 4 * i, 20 + 6 * (i % 2), 1.6, '#3FA36B', sw=0) for i in range(3)) + keys)
    o.append(rect(440, 298, 120, 30, '#2F3C45', N, 1, rx=2) + ''.join(rect(x, 304, 20, 7, SCREEN, sw=0) + rect(x + 3, 306.5, 14, 2, '#3FA36B' if x < 500 else '#E07B2A', sw=0) for x in (448, 476, 504, 532))
             + ''.join(circ(x, 320, 3, '#8E9CA5', N, .6) for x in (458, 486, 514, 542)))
    # the two control yokes, the seats, and the rudder pedals hidden behind them
    for c in (330, 670):
        o.append(path(f'M{c - 42} 204 L{c + 42} 204 Q{c + 46} 204 {c + 46} 208 L{c + 46} 222 Q{c + 46} 226 {c + 42} 226 L{c + 34} 226 L{c + 31} 214 '
                      f'L{c - 31} 214 L{c - 34} 226 L{c - 42} 226 Q{c - 46} 226 {c - 46} 222 L{c - 46} 208 Q{c - 46} 204 {c - 42} 204 Z', '#22323D', N, 1.2)
                 + rect(c - 6, 207, 12, 5, '#8E9CA5', sw=0, rx=1))
        o.append(poly([(c - 54, 254), (c + 54, 254), (c + 62, 340), (c - 62, 340)], SEATC, N, 1.4)
                 + rect(c - 26, 230, 52, 26, '#3F4A52', N, 1.2, rx=8) + rect(c - 20, 234, 40, 10, '#5C6B75', sw=0, rx=4)
                 + rect(c - 68, 268, 12, 40, '#3F4A52', N, 1, rx=3) + rect(c + 56, 268, 12, 40, '#3F4A52', N, 1, rx=3)
                 + path(f'M{c - 30} 262 L{c - 30} 336 M{c + 30} 262 L{c + 30} 336', 'none', '#2B363E', 1.2))
        o.append(''.join(rect(c + dx, 272, 14, 26, 'none', '#C9D3DA', 1.2, rx=2, extra=' stroke-dasharray="4 3"') for dx in (-20, 6)))
    # labels
    o.append(f'<text x="986" y="330" text-anchor="end" fill="#DDE3E6" {FONT} font-weight="600" font-size="11">dashed: hidden from view</text>')
    o.append(badge('FLIGHT DECK', 'from behind, looking forward', 'rear'))
    o.append('</svg>')
    return ''.join(o)


# (n, name, purpose, (x, y, w, h), balloon, leader end or None)
PARTS = [
    (1, 'Windshield', 'The two big front windows, made of layers of glass and plastic several centimetres thick. They are heated from inside, so no ice can form and the glass stays tough enough to stop a large bird at full speed.',
     (366, 36, 130, 74), (410, 70), None),
    (2, 'Side windows', 'Windows to the side and further back, for a wide view when taxiing and turning. On many airliners the window next to each pilot slides open on the ground, and in an emergency the pilots can climb out through it on a rope.',
     (226, 38, 138, 80), (290, 84), None),
    (3, 'Windshield wipers', 'Like a car\'s, but stronger, to sweep heavy rain off the windshield at take-off and landing speed. They are only used low down: above the clouds there is no rain to wipe.',
     (518, 58, 38, 52), (538, 86), None),
    (4, 'Overhead panel', 'The panel above the pilots\' heads, full of switches for the aircraft\'s systems: fuel pumps, electrics, hydraulics, air conditioning, pressurisation, anti-ice and lights. The switches are laid out like a map of each system, and when all is well no warning light is on.',
     (352, 0, 296, 30), (560, 15), None),
    (5, 'Standby compass', 'A small magnetic compass on the centre window post, like a hiker\'s compass. It needs no power at all, so it still shows the heading if every screen goes dark.',
     (489, 48, 22, 16), (500, 56), None),
    (6, 'Glareshield', 'The brow above the instrument panel. It shades the screens from the sun, so they stay easy to read, and it carries the autopilot controls and the warning lights, right in front of the pilots\' eyes.',
     (240, 110, 520, 26), (380, 123), None),
    (7, 'Autopilot control panel', 'The panel in the middle of the glareshield where the pilots set what the autopilot should do: the speed, heading, altitude and rate of climb. Turn a knob here, and the aircraft smoothly follows the new value.',
     (410, 115, 180, 15), (500, 123), None),
    (8, 'EFIS control panels', 'One panel in front of each pilot to set up their own screens: the range of the map, what it shows, such as weather, airports or other traffic, and the air pressure for the altimeter.',
     (270, 115, 80, 15), (310, 123), None),
    (9, 'Primary flight display', 'The most important screen, right in front of each pilot. In the middle is the artificial horizon, which shows how the aircraft is pitched and banked; around it are the speed, altitude, heading and rate of climb or descent. It replaced half a dozen round dials.',
     (276, 141, 64, 58), (308, 172), None),
    (10, 'Navigation display', 'The moving map next to each primary flight display. It shows the planned route in magenta, the waypoints, the weather radar picture and other aircraft nearby, all seen from above, with the aircraft at the bottom.',
     (346, 141, 64, 58), (378, 172), None),
    (11, 'Engine and warning display', 'The screen in the middle, shared by both pilots. It shows how hard each engine is working, its temperatures and the fuel, and lists any warnings and cautions, in red and amber, with the steps to deal with them.',
     (468, 141, 64, 58), (500, 172), None),
    (12, 'Standby instrument', 'A small screen with its own battery that shows the attitude, speed and altitude. If the main screens fail, the pilots can still fly the aircraft safely with it.',
     (420, 148, 22, 22), (431, 159), None),
    (13, 'Landing gear lever', 'The lever that raises and lowers the landing gear. Its handle is shaped like a little wheel, so the pilots know it by touch alone. Three green lights next to it show that every leg is down and locked.',
     (556, 144, 22, 52), (567, 170), None),
    (14, 'Control yokes', 'Each pilot has one: pull back to raise the nose, push to lower it, turn it like a wheel to roll. The two are linked, so each pilot feels what the other does. Some airliners have a small sidestick at the side instead.',
     (284, 204, 92, 22), (330, 215), None),
    (15, 'Rudder pedals', 'Two pedals at each pilot\'s feet, hidden here behind the seats. They move the rudder, and on the ground they also steer the nose wheels a little. Pressing the top of a pedal works the brakes on that side.',
     (304, 270, 52, 30), (330, 285), None),
    (16, 'Centre pedestal', 'The console between the pilots, within reach of both. It holds the engine and flight controls they share, the keypads of the flight computer and the radios.',
     (424, 208, 152, 132), (606, 280), (569, 280)),
    (17, 'Thrust levers', 'One lever for each engine. Forward for more thrust, back for idle; after landing, small levers on them open the thrust reversers. On many airliners they move by themselves when the autothrottle is on.',
     (474, 210, 52, 32), (500, 232), None),
    (18, 'Speed brake lever', 'Raises the spoilers on top of the wings, to slow down or to come down faster. Armed before landing, it raises them by itself as soon as the wheels touch the runway, so the wings stop lifting and the brakes can grip.',
     (443, 210, 18, 28), (410, 232), (452, 222)),
    (19, 'Flap lever', 'Sets the flaps and slats, one step at a time, for take-off and landing. The lever moves in a gate with notches, so each setting has its own place and none can be skipped by mistake.',
     (539, 210, 18, 30), (590, 222), (548, 222)),
    (20, 'Flight management keypads', 'Two keypads with small screens, one for each pilot, to set up the flight management system: the route, the weights and the speeds for take-off. With that, the aircraft can find its own way across the world.',
     (446, 246, 108, 44), (471, 262), None),
    (21, 'Radio panels', 'Panels to tune the radios and the transponder. The pilots talk to air traffic control on one frequency and keep the next one ready on standby.',
     (440, 298, 120, 30), (500, 313), None),
    (22, 'Nosewheel tiller', 'A small handwheel on the side console next to each pilot. While taxiing it turns the nose wheels much further than the pedals can, so the aircraft can turn tightly on the ground.',
     (186, 248, 28, 28), (200, 262), None),
    (23, 'Electronic flight bag', 'A tablet on the side wall instead of a heavy bag of paper: airport maps, charts, manuals and the sums for take-off and landing.',
     (132, 172, 52, 38), (158, 191), None),
    (24, 'Pilot seats', 'The captain sits on the left, the first officer on the right. The seats slide and rise electrically until each pilot\'s eyes are at the same fixed point, from which they see both the instruments and the runway.',
     (268, 230, 130, 110), (330, 318), None),
]

TERMS = [
    ('glass-cockpit', 'Systems', 'Glass cockpit', 'A flight deck where screens show the flight instruments instead of rows of round dials. The screens can show only what matters at each moment.', [KEY, 'side', 9], ['glass cockpit']),
    ('autopilot', 'Systems', 'Autopilot', 'A system that flies the aircraft by itself, holding or changing the heading, altitude and speed the pilots set. The pilots watch it and can take over at any moment.', [KEY, 'side', 7], ['autopilot']),
    ('fms', 'Systems', 'Flight management system', 'The flight computer that holds the route and the aircraft\'s performance. It works out the best speeds and heights and steers the autopilot along the route.', [KEY, 'side', 20], ['flight management system', 'FMS']),
]


def entry():
    spots = [[n, 3, x, y, w, h, p, list(b)] + ([list(to)] if to else []) for n, name, p, (x, y, w, h), b, to in PARTS]
    spots.sort(key=lambda z: -z[4] * z[5])
    facts = [['Crew', 'two pilots'], ['Main screens', 'five or six'], ['Flight controls', 'yokes or sidesticks'],
             ['Seats', 'two, plus one or two for observers'], ['Examples', 'Boeing 777, Airbus A350']]
    js = lambda v: json.dumps(v, ensure_ascii=False)
    return (f"{{ id: '{KEY}', group: 'struct', label: {js('Flight deck')}, title: {js('Flight deck: the cockpit of a wide-body')}, kicker: {js('Aircraft structure')},\n"
            f"  intro: {js('The flight deck of a wide-body airliner, seen from behind the pilots’ seats, looking forward. Almost everything the two pilots need is within reach without getting up: the screens in front, the systems overhead, and the engine controls and the flight computer between them.')},\n"
            f"  facts: {js(facts)},\n"
            f"  list: {js([x[1] for x in PARTS])},\n"
            "  spots: [\n" + ',\n'.join('  ' + js(z) for z in spots) + '] },')


if __name__ == '__main__':
    bad = check(PARTS, TERMS, KEY)
    install(KEY, svg(), entry(), TERMS, WORDS)
    print(f'{KEY} written: {len(PARTS)} parts, {len(TERMS)} glossary terms' + (f'; {bad} problems' if bad else ''))
