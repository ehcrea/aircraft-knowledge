"""Twin-engine helicopter (SHIPS entry 'helicopter', group 'rotor'): side, top, front and rear views, its parts, and
the glossary terms it adds.

    python3 tools/drawings/helicopter.py

Writes the four drawings (<sc-if value="{{is.helicopter}}"> and helicopterF, R, T) before <!--end drawings-->, the
SHIPS entry before /*end craft*/, its glossary terms before /*end gloss*/ and its length in LEN, all between markers,
so running it again replaces them. The drawing helpers and colours come from narrowbody.py, the installer from
trainer.py's pattern.

A generic light twin-engine utility helicopter with skids, drawn for this site: no livery, no logos, not traced from
any drawing. Side view: nose to the right, about 60 units to the metre. Top view: 25 units to the metre.
Front and rear views: 60 units to the metre.
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrowbody as nb  # noqa: E402
from narrowbody import (f, path, poly, rect, circ, text, light, badge, sides, gloss_line,  # noqa: E402
                        N, INK, GREY, LG, DARK, SKIN, SKIN2, WING, SURF, FIN, FIN2,
                        RED, GREEN, WHITE, CONCRETE, DASH)

P = nb.P
KEY = 'helicopter'
BLUR = '#8E9CA5'
SVG = '<svg{c} viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">'


# ====================================================================== side view
FUS = ('M905 214 C900 180 870 156 820 152 L760 150 L600 150 C570 150 556 160 550 168 L300 190 L196 196 L190 210 '
       'L300 212 L552 230 C560 258 580 272 610 272 L860 270 C890 268 908 244 905 214 Z')


def side():
    k = KEY
    o = [SVG.format(c=''), nb.sky(k, 316),
         '<ellipse class="sk-bg" cx="700" cy="318" rx="220" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop>'
         f'<stop offset="1" stop-color="{SKIN2}"></stop></linearGradient><clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # fin at the end of the boom, the far skid and cross tubes behind the body
    o += [poly([(262, 194), (206, 118), (184, 118), (192, 212)], FIN, N, 1.3),
          path('M600 268 L590 300 M800 268 L812 300', 'none', GREY, 4)]
    # fuselage with the boom, windows, sliding door, cockpit door
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          poly([(842, 156), (872, 166), (898, 200), (860, 204), (838, 180)], INK, N, 1),
          path('M796 158 L832 160 L832 204 L796 204 Z', INK, N, 1),
          path('M790 152 L790 266', 'none', GREY, 1.2),
          path('M660 156 L760 156 L760 262 L660 262 Z', 'none', N, 1.3),
          rect(676, 168, 68, 38, INK, N, 1, 3), rect(604, 168, 44, 38, INK, N, 1, 3),
          path('M664 152 L756 152', 'none', GREY, 2.4), rect(668, 222, 12, 4, GREY, N, .6, 2),
          '</g>']
    # inside, dashed: engines, main gearbox, fuel tanks, cyclic and collective, tail rotor drive shaft
    o += [rect(594, 124, 40, 24, 'none', GREY, 1.2, 4, ' ' + DASH),
          rect(636, 122, 64, 26, 'none', GREY, 1.2, 5, ' ' + DASH),
          rect(600, 240, 160, 26, 'none', GREY, 1.2, 4, ' ' + DASH),
          path('M840 262 L834 226', 'none', GREY, 2, ' ' + DASH), path('M800 256 L826 238', 'none', GREY, 2, ' ' + DASH),
          path('M592 158 L300 184 L232 188 L206 152', 'none', GREY, 1.6, ' ' + DASH)]
    # engine cowling (the hump), intake, exhaust, swashplate, mast and hub
    o += [path('M588 150 L598 126 C620 118 740 116 762 122 L772 150 Z', SKIN2, N, 1.3),
          rect(752, 126, 12, 20, DARK, N, .8, 2), path('M756 130 V142 M760 130 V142', 'none', GREY, 1),
          f'<ellipse cx="582" cy="136" rx="8" ry="7" fill="{DARK}"></ellipse>', path('M590 130 L576 128 L576 144 L590 142', 'none', N, 1),
          rect(650, 106, 22, 8, GREY, N, .9, 2), rect(657, 98, 8, 22, LG, N, .9),
          rect(644, 92, 34, 10, DARK, N, 1, 3)]
    # main rotor seen edge-on: a thin blurred line
    o += [f'<ellipse cx="661" cy="97" rx="320" ry="6" fill="{BLUR}" fill-opacity=".3"></ellipse>',
          path('M361 96 L961 96 L961 98 L361 98 Z', DARK, 'none', 0, ' fill-opacity=".8"')]
    # horizontal stabiliser, tail gearbox and the tail rotor (a spinning disc on the left side of the fin)
    o += [poly([(330, 196), (280, 191), (270, 194), (282, 200)], WING, N, 1),
          rect(194, 144, 14, 14, GREY, N, .9, 3),
          f'<circle cx="200" cy="150" r="46" fill="{BLUR}" fill-opacity=".22"></circle>',
          f'<g class="sk-prop" style="transform-origin: 200px 150px">{path("M198 106 L202 106 L202 194 L198 194 Z", DARK, "none", 0)}</g>',
          circ(200, 150, 5, LG, N, .9)]
    # skids, cargo hook, rescue hoist, wire strike cutters, pitot tubes, antenna, lights
    o += [path('M640 270 L630 304 M830 268 L842 304', 'none', LG, 5), path('M640 270 L630 304 M830 268 L842 304', 'none', N, .8),
          path('M560 304 L870 304 Q890 304 896 290', 'none', LG, 6, ' stroke-linecap="round"'),
          path('M560 304 L870 304 Q890 304 896 290', 'none', N, 1, ' stroke-linecap="round"'),
          rect(696, 272, 10, 8, GREY, N, .8), path('M701 280 L701 286 Q701 290 705 288', 'none', N, 1.6),
          rect(690, 140, 66, 7, GREY, N, .9, 2), circ(694, 144, 7, LG, N, .9),
          path('M752 147 L752 168', 'none', N, 1, ' stroke-dasharray="2 2"'), path('M749 168 L755 168 L752 174 Z', DARK, N, .6),
          poly([(846, 154), (856, 138), (860, 140), (852, 156)], GREY, N, .8),
          poly([(886, 262), (896, 280), (900, 278), (892, 260)], GREY, N, .8),
          path('M902 222 L924 222 M900 230 L920 230', 'none', N, 1.8),
          poly([(416, 180), (424, 164), (429, 164), (428, 179)], GREY, N, .8),
          light(480, 172, RED, 3), light(640, 274, RED, 2.6), light(272, 194, GREEN, 2.2),
          text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view
TOPFUS = ('M660 170 C660 156 652 146 636 145 L540 145 C520 146 512 154 508 162 L350 166 L346 170 L350 174 L508 178 '
          'C512 186 520 194 540 195 L636 195 C652 194 660 184 660 170 Z')
RC = (565, 170)


def blades(cx, cy, r, angles, w=5):
    out = []
    for a in angles:
        a = math.radians(a)
        ca, sa = math.cos(a), math.sin(a)
        nx, ny = -sa * w / 2, ca * w / 2
        out.append(poly([(cx + ca * 8 + nx, cy + sa * 8 + ny), (cx + ca * r + nx, cy + sa * r + ny),
                         (cx + ca * r - nx, cy + sa * r - ny), (cx + ca * 8 - nx, cy + sa * 8 - ny)], DARK, 'none', 0))
    return ''.join(out)


def top():
    cx, cy = RC
    o = [SVG.format(c=' class="sk-turn"'),
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
         '<circle class="sk-bg" cx="565" cy="170" r="150" fill="none" stroke="#E2B13C" stroke-width="3"></circle>',
         '<text class="sk-bg" x="565" y="186" text-anchor="middle" font-family="sans-serif" font-weight="800" font-size="48" fill="#E2B13C" fill-opacity=".5">H</text>']
    o.append(f'<g class="sk-bg" transform="translate(12 14)" opacity=".13">{path(TOPFUS, "#000", "none", 0)}{rect(374, 140, 18, 60, "#000", "none", 0)}</g>')
    # skids, stabiliser, fin, tail rotor (edge-on, on the left side), fuselage, hump, exhausts, windscreen, hoist
    o += [rect(520, 139, 124, 5, LG, N, .8, 2), rect(520, 196, 124, 5, LG, N, .8, 2),
          poly([(392, 142), (392, 198), (376, 200), (376, 140)], WING, N, 1.1),
          path(TOPFUS, SKIN, N, 1.5),
          rect(348, 167, 36, 6, FIN, N, .9, 2), rect(330, 157, 44, 5, DARK, N, .8, 2), circ(352, 165, 3, GREY, N, .6),
          path('M540 156 L616 156 C622 156 624 160 624 170 C624 180 622 184 616 184 L540 184 Z', SKIN2, N, 1.1),
          f'<ellipse cx="538" cy="162" rx="5" ry="4" fill="{DARK}"></ellipse>', f'<ellipse cx="538" cy="178" rx="5" ry="4" fill="{DARK}"></ellipse>',
          path('M628 148 L640 147 C652 152 658 162 659 170 C658 178 652 188 640 193 L628 192 Z', INK, N, .9),
          rect(604, 136, 36, 6, GREY, N, .8, 2), circ(606, 139, 4, LG, N, .7),
          light(480, 170, RED, 2.6), light(384, 141, RED, 2.2), light(384, 199, GREEN, 2.2)]
    # the main rotor disc over everything, with four blades and the hub
    o += [f'<circle cx="{cx}" cy="{cy}" r="138" fill="{BLUR}" fill-opacity=".14" stroke="{GREY}" stroke-width="1.2" {DASH}></circle>',
          f'<g class="sk-prop ccw" style="transform-origin: {cx}px {cy}px">{blades(cx, cy, 136, (20, 110, 200, 290))}</g>',
          circ(cx, cy, 9, GREY, N, 1)]
    o += [f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(796, 26, 4, RED, "none", 0)}<text x="806" y="30">LEFT</text>'
          f'{circ(796, 316, 4, GREEN, "none", 0)}<text x="806" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: the circle the blade tips sweep', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views
def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = [SVG.format(c=' class="sk-turn"'), nb.sky(k, 314)]
    # main rotor seen edge-on, mast and hub
    rotor = [f'<ellipse cx="500" cy="95" rx="332" ry="6" fill="{BLUR}" fill-opacity=".3"></ellipse>',
             path('M170 93 L830 93 L830 96 L170 96 Z', DARK, 'none', 0, ' fill-opacity=".8"'),
             rect(497, 98, 6, 18, LG, N, .8), rect(488, 90, 24, 10, DARK, N, 1, 3)]
    body = [path('M470 268 L420 300 M530 268 L580 300', 'none', LG, 5), path('M470 268 L420 300 M530 268 L580 300', 'none', N, .8),
            circ(420, 304, 7, LG, N, 1), circ(580, 304, 7, LG, N, 1),
            path('M462 146 C462 140 476 146 500 146 C524 146 538 140 538 146 L548 220 C548 260 530 272 500 272 C470 272 452 260 452 220 Z',
                 '#EEF0EE' if rear else SKIN, N, 1.6),
            path('M468 146 L472 118 C480 112 520 112 528 118 L532 146 Z', SKIN2, N, 1.2)]
    tr = 486 if rear else 554  # tail rotor: aircraft's left, viewer's left from behind, viewer's right from ahead
    if rear:
        o += rotor + body
        o += [f'<ellipse cx="478" cy="128" rx="8" ry="6" fill="{DARK}"></ellipse>', f'<ellipse cx="522" cy="128" rx="8" ry="6" fill="{DARK}"></ellipse>',
              rect(406, 196, 188, 6, WING, N, 1), circ(500, 205, 14, SKIN2, N, 1.2),
              poly([(494, 212), (497, 118), (503, 118), (506, 212)], FIN2, N, 1.1),
              rect(488, 144, 10, 12, GREY, N, .8, 2),
              f'<ellipse cx="{tr + 2}" cy="150" rx="4" ry="46" fill="{BLUR}" fill-opacity=".35"></ellipse>', rect(tr, 104, 4, 92, DARK, N, .5),
              light(406, 199, RED, 2.4), light(594, 199, GREEN, 2.4), light(500, 216, WHITE, 2.4)]
    else:
        o += body
        o += [f'<ellipse cx="{tr + 2}" cy="150" rx="4" ry="46" fill="{BLUR}" fill-opacity=".35"></ellipse>', rect(tr, 104, 4, 92, DARK, N, .5),
              rect(406, 196, 46, 6, WING, N, 1), rect(548, 196, 46, 6, WING, N, 1),
              poly([(460, 156), (498, 152), (498, 200), (456, 196)], INK, N, 1), poly([(540, 156), (502, 152), (502, 200), (544, 196)], INK, N, 1),
              f'<ellipse cx="478" cy="132" rx="9" ry="7" fill="{DARK}"></ellipse>', f'<ellipse cx="522" cy="132" rx="9" ry="7" fill="{DARK}"></ellipse>',
              poly([(546, 142), (592, 134), (592, 140), (546, 148)], GREY, N, .8), path('M590 140 L590 168', 'none', N, 1, ' stroke-dasharray="2 2"'),
              poly([(498, 272), (502, 272), (501, 292), (499, 292)], GREY, N, .8),
              circ(466, 226, 3, DARK, N, .6), circ(534, 226, 3, DARK, N, .6),
              light(406, 199, GREEN, 2.4), light(594, 199, RED, 2.4)] + rotor
    o += [light(500, 113, RED, 2.6), sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
NBT = {n: p for n, _, p, _ in nb.PARTS}
PARTS = [
    (1, 'Main rotor blades', 'Four long, thin wings that spin above the cabin, each about 5.5 m long. Spinning, they make lift in every direction of flight, so the helicopter can climb straight up, hover and fly forwards, backwards or sideways.',
     (341, 90, 640, 14, (420, 60), (430, 97))),
    (2, 'Rotor hub and mast', 'The mast is the strong shaft that comes up out of the gearbox and turns the rotor; the hub on top holds the blades. Hinges or flexible parts in the hub let each blade flap up and down and change its angle as it goes round.',
     (644, 90, 36, 30, (700, 60), (676, 98))),
    (3, 'Swashplate', 'Two rings around the mast, one turning with the rotor and one not. The pilot\'s controls tilt and lift the lower ring, and rods carry the movement to each blade, changing its angle as it goes round.',
     (648, 104, 26, 12, (600, 80), (652, 110))),
    (4, 'Main gearbox', 'Takes the fast spin of the engines, thousands of turns a minute, down to the slow spin of the rotor, a few hundred. It also drives the tail rotor shaft. It is the heart of the helicopter: if it fails, the rotor stops.',
     (636, 122, 64, 26, (668, 135), None)),
    (5, 'Engines (turboshaft)', 'Two small gas turbines on the roof. Unlike a jet engine, they make almost no thrust: all their power turns a shaft that drives the gearbox. If one fails, the other alone can keep the helicopter flying.',
     (594, 124, 40, 24, (614, 135), None)),
    (6, 'Air intakes', 'The openings at the front of the engine cowling, where the engines breathe in. Screens or filters keep out sand, birds and snow, which matter on a machine that lands on fields and roofs.',
     (750, 124, 18, 24, (800, 104), (759, 136))),
    (7, 'Exhausts', 'The hot gas from the engines leaves through two short pipes at the back of the cowling, pointing sideways and up, so it does not blow on the tail boom.',
     (570, 126, 22, 20, (540, 110), (578, 132))),
    (8, 'Cockpit', 'Two pilot seats side by side at the front, with large windows all round and below, so the pilots can see the ground while hovering and landing. Many helicopters can also be flown by one pilot.',
     (780, 152, 120, 110, (880, 240), None)),
    (9, 'Windscreen', 'The big curved front windows, reaching down past the pilots\' feet. In a hover close to the ground, the view down and to the sides matters as much as the view ahead.',
     (836, 154, 64, 52, (868, 186), None)),
    (10, 'Cyclic and collective', 'The two main controls. The cyclic, a stick between the knees, tilts the rotor disc to fly forwards, backwards or sideways. The collective, a lever at the left hand, changes the angle of all the blades at once, to climb or descend.',
     (796, 222, 50, 42, (828, 246), None)),
    (11, 'Cabin', 'The space behind the pilots, with seats for up to about ten people that can be taken out to carry a stretcher or cargo. The flat floor sits low, so people can climb in from the ground.',
     (560, 152, 220, 118, (620, 210), None)),
    (12, 'Sliding door', 'A large door on each side that slides back along the fuselage. It can be opened in flight, for rescue with the hoist or for loading while the rotor keeps turning.',
     (660, 156, 100, 106, (710, 230), None)),
    (13, 'Fuel tanks', 'Under the cabin floor, where they are safest in a hard landing. The tanks are made to tear without leaking, which helps prevent a fire after a crash.',
     (600, 240, 160, 26, (640, 256), None)),
    (14, 'Tail boom', 'The long thin arm that carries the tail rotor far back, where a little sideways push has a big turning effect. It is mostly empty: a tube with the drive shaft along its top.',
     (300, 170, 252, 58, (430, 200), None)),
    (15, 'Tail rotor drive shaft', 'A long shaft along the top of the tail boom, driven by the main gearbox. It turns the tail rotor whenever the main rotor turns, even with the engines stopped.',
     (300, 170, 290, 18, (380, 150), (380, 178))),
    (16, 'Tail rotor', 'A small rotor on the side of the tail, blowing sideways. It stops the helicopter from spinning the opposite way to the main rotor. With the pedals the pilot changes its blade angle, to turn the nose left or right.',
     (154, 104, 92, 92, (170, 125), None)),
    (17, 'Tail gearbox', 'A small gearbox at the top of the fin that turns the drive from the shaft through an angle, so it can turn the tail rotor.',
     (192, 142, 18, 18, (240, 110), (200, 150))),
    (18, 'Vertical fin', 'The fin at the end of the tail boom. It carries the tail rotor and, in fast forward flight, it is shaped to push sideways itself, so the tail rotor has less work to do.',
     (184, 118, 78, 94, (226, 182), None)),
    (19, 'Horizontal stabiliser', 'A small fixed wing across the tail boom. In forward flight it keeps the body level, so the nose does not dip down as the helicopter speeds up.',
     (268, 188, 64, 14, (300, 240), (300, 195))),
    (20, 'Landing skids', 'Two long tubes instead of wheels, joined to the body by curved cross tubes that bend a little to soak up a hard landing. Skids are light and simple and work on grass, snow or a roof; to move on the ground, a helicopter hovers.',
     (556, 290, 344, 20, (740, 304), None)),
    (21, 'Cargo hook', 'A hook under the belly, right below the rotor, for loads hanging on a cable: building materials, a water bucket for firefighting. The pilot can let go of the load with a button.',
     (694, 270, 16, 20, (700, 320), (702, 284))),
    (22, 'Rescue hoist', 'A winch on an arm above the door. Its steel cable lowers a rescuer and lifts people up from the sea, a mountain or a flood, with the helicopter hovering above them.',
     (680, 134, 80, 18, (760, 80), (748, 142))),
    (23, 'Wire strike cutters', 'Sharp blades above and below the nose. Flying low, a helicopter can hit power lines it never saw; the cutters guide the wire into a blade that cuts it before it catches the rotor.',
     (844, 136, 26, 20, (890, 120), (854, 146))),
    (24, 'Pitot tubes', NBT[3], (898, 216, 28, 20, (950, 222), (915, 222))),
    (25, 'Antennas', 'Small blades on the tail boom and under the body for the radios, the transponder that answers air traffic control radar, and the satellite navigation receiver.',
     (412, 160, 22, 22, (470, 150), (424, 172))),
    (26, 'Lights', 'A red flashing beacon on top and one underneath, switched on whenever the rotor turns, and red and green navigation lights at the tips of the stabiliser. A searchlight under the nose lights up the ground at night.',
     (472, 164, 16, 14, (520, 160), (480, 172))),
]
DESC = {n: p for n, _, p, _ in PARTS}

TOP = [
    (1, 427, 32, 276, 276, (480, 85), None, 'From above, the spinning blades fill a disc almost as long as the whole helicopter, about 11 m across. Everyone on the ground keeps well clear of it.'),
    (2, 555, 160, 20, 20, (600, 110), (565, 170), None),
    (9, 628, 147, 32, 46, (646, 170), None, None),
    (14, 350, 162, 160, 16, (430, 170), None, None),
    (16, 328, 155, 46, 9, (330, 120), (350, 159), 'Seen from above, the tail rotor is a thin blur on the left side of the fin.'),
    (19, 374, 140, 20, 60, (384, 230), (384, 196), None),
    (20, 518, 194, 128, 9, (600, 240), (600, 198), None),
    (7, 530, 156, 14, 28, (510, 120), (538, 162), None),
    (22, 600, 134, 44, 10, (660, 110), (630, 139), None),
    (18, 346, 166, 40, 8, (300, 200), (360, 170), None),
    (26, 472, 162, 16, 16, (480, 220), (480, 170), None),
    (11, 540, 145, 90, 50, (590, 186), None, None),
]
FRONT = [
    (1, 170, 88, 660, 12, (300, 64), (300, 94), None),
    (2, 486, 88, 28, 28, (440, 70), (494, 96), None),
    (9, 454, 150, 92, 52, (480, 178), None, None),
    (6, 466, 124, 68, 16, (430, 120), (476, 132), None),
    (20, 412, 268, 176, 44, (420, 304), None, 'The skids stand wide apart, which keeps the helicopter steady on sloping or soft ground.'),
    (19, 404, 194, 192, 10, (575, 199), None, None),
    (22, 544, 130, 52, 44, (620, 110), (582, 137), None),
    (16, 550, 102, 10, 96, (620, 160), (554, 160), None),
    (23, 494, 268, 12, 26, (460, 300), (500, 282), None),
    (24, 458, 218, 84, 16, (380, 230), (466, 226), None),
    (26, 398, 192, 20, 14, (360, 180), (406, 199), None),
]
REAR = [
    (1, 170, 88, 660, 12, (300, 64), (300, 94), None),
    (16, 482, 102, 10, 96, (420, 150), (486, 150), None),
    (17, 484, 142, 16, 16, (420, 110), (492, 150), None),
    (18, 492, 116, 16, 98, (560, 140), (506, 140), None),
    (19, 404, 194, 192, 10, (580, 199), None, None),
    (7, 466, 120, 68, 16, (560, 96), (522, 128), None),
    (14, 486, 191, 28, 28, (440, 205), (490, 205), 'Seen from behind, the tail boom is a small round tube; the body and its engines are much wider.'),
    (20, 412, 268, 176, 44, (580, 304), None, None),
    (26, 398, 192, 20, 14, (360, 240), (406, 199), None),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('swashplate', 'Wings and controls', 'Swashplate', 'The pair of rings around a helicopter\'s rotor mast that pass the pilot\'s control movements to the spinning blades, changing the angle of each blade as it goes round.', [KEY, 'side', 3], ['swashplate']),
    ('autorotation', 'Airport and safety', 'Autorotation', 'How a helicopter lands safely if its engines stop: the pilot lowers the blade angle and the air flowing up through the rotor keeps it spinning, like a sycamore seed. Just before the ground, the stored spin is used to slow down.', [KEY, 'side', 1], ['autorotation']),
    ('torque', 'Size and speed', 'Torque', 'A turning force. When the engines turn the main rotor one way, the body tries to turn the other way; the tail rotor pushes against this.', [KEY, 'side', 16], ['torque']),
    ('hover', 'Size and speed', 'Hover', 'Staying still in the air over one spot, which a helicopter can do and an aeroplane cannot. It takes the most power of any kind of flight.', None, ['hover', 'hovering', 'hovers']),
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
    facts = [['Length', 'about 13 m with the rotors turning'], ['Rotor diameter', 'about 11 m'], ['Height', 'about 4 m'],
             ['Seats', 'two pilots and up to 10 passengers'], ['Engines', 'two turboshafts'], ['Cruise speed', 'about 240 km/h'],
             ['Range', 'about 650 km'], ['MTOW', 'about 3.5 to 4 t'], ['Examples', 'Airbus H145, Bell 429']]
    js = lambda v: json.dumps(v, ensure_ascii=False)
    return (f"{{ id: '{KEY}', /*views*/views: {json.dumps(views, ensure_ascii=False, separators=(',', ':'))},/*end*/ group: 'rotor', "
            f"label: {js('Twin-engine helicopter')}, title: {js('Twin-engine helicopter')}, kicker: {js('Helicopters')},\n"
            f"  intro: {js('A helicopter flies on spinning rotor blades instead of fixed wings. It takes off straight up, hovers over one spot and lands on a roof, a ship or a mountainside. This one has two engines, two pilots and room for up to ten people, for rescue, police, medical or offshore flights.')},\n"
            f"  facts: {js(facts)},\n"
            f"  list: {js([x[1] for x in PARTS])},\n"
            "  spots: [\n" + ',\n'.join('  ' + js(z) for z in spots) + '] },')


def install(length=13):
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
    items.append(f'{KEY}: [{length}]')
    s = s[:m.start()] + 'const LEN = { ' + ', '.join(items) + ' };' + s[m.end():]
    open(P, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    import turboprop
    turboprop.PARTS, turboprop.VIEWS, turboprop.TERMS = PARTS, VIEWS, TERMS
    bad = turboprop.check()
    install()
    print(f'{KEY} written: {len(PARTS)} parts, {sum(1 for p in PARTS if p[3])} on the side view, '
          + ', '.join(f'{len(r)} {v}' for v, r in VIEWS.items()) + f', {len(TERMS)} glossary terms' + (f'; {bad} problems' if bad else ''))
