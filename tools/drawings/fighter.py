"""Fighter jet (SHIPS entry 'fighter', group 'cargo'): side, top, front and rear views, its parts, and the glossary
terms it adds.

    python3 tools/drawings/fighter.py

Writes the four drawings, the SHIPS entry, its glossary terms and its length between markers in the design file, as
the other aircraft generators do (through bizjet.py's run() and helicopter.py's installer).

The aircraft is the KAAN of Turkish Aerospace, drawn for this site from its published size (20.3 m long, 13.4 m span,
5 m high) and its general shape: a schematic, not traced, with no markings. It is about flying, so no weapons are drawn
or named; the bays in the belly are shown closed and empty. Side view: nose to the right, 43.3 units to the metre, the
ground at y = 316. The front and rear views have the same scale; the top view is 0.515 of it, in true proportion. The
3D model (model3d.js) uses the same units: x and y of the side view, z across.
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
BODY2 = '#8E9BA4'
AMBER = '#C98B3A'


# ====================================================================== side view
FUS = ('M952 211 C936 203 916 199 900 196 C872 189 846 184 816 177 C796 160 772 139 741 138 C726 137 716 138 706 140 '
       'C660 147 610 157 556 161 C470 167 380 170 260 174 C214 177 180 182 150 186 L150 222 C180 232 220 243 300 247 '
       'L440 249 L640 248 L760 246 C820 243 870 236 900 228 C922 222 940 216 952 211 Z')
LOWER = 'M952 211 L900 209 L802 207 L556 205 L150 205 V260 H952 Z'


def side():
    k = KEY
    zig = lambda x0, x1, y0, y1, n: f'M{x0} {y0} ' + ' '.join(f'L{x0 + (x1 - x0) * (i + 1) / n:.0f} {y1 if i % 2 == 0 else y0}' for i in range(n))
    o = [SVG.format(c=''), nb.sky(k, 316),
         '<path class="sk-bg" d="M190 330 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         '<ellipse class="sk-bg" cx="510" cy="318" rx="420" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E6EBED"></stop><stop offset="1" stop-color="{BODY}"></stop></linearGradient>'
         f'<linearGradient id="low{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B2BDC4"></stop><stop offset="1" stop-color="{BODY2}"></stop></linearGradient>'
         f'<linearGradient id="gl{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5E7F95"></stop><stop offset="1" stop-color="#A9C6D6"></stop></linearGradient>'
         f'<clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # the far fin and the far wheel, then the exhaust nozzle
    o += [poly([(337, 174), (240, 101), (154, 101), (222, 177)], FIN2, N, 1.1),
          rect(436, 246, 6, 44, GREY, N, .8), circ(439, 298, 17, '#3A464F', N, 1),
          path('M160 185 L128 190 V218 L160 223 Z', GREY, N, 1.3), path('M152 187 V221 M144 188 V220 M136 189 V219', 'none', DARK, .9)]
    # the landing gear legs, with their doors, behind the body
    o += [rect(421, 240, 7, 52, GREY, N, .8), path('M428 262 L446 246', 'none', GREY, 2.6), rect(685, 240, 6, 54, GREY, N, .8), path('M688 268 L708 246', 'none', GREY, 2.2)]
    # the body: lit above the edge that runs from the nose to the tail, darker below it
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          path(LOWER, f'url(#low{k})', 'none', 0), path('M952 211 L900 209 L802 207 L556 205 L150 205', 'none', '#FFFFFF', 1.4, ' stroke-opacity=".7"'),
          path('M872 180 L866 207 L872 246 H960 V180 Z', '#D9DEE1', GREY, .9),
          # the air intake: its slanted mouth and the dark duct behind it
          poly([(752, 207), (722, 210), (716, 247), (744, 246)], DARK, N, 1.1), poly([(722, 210), (716, 247), (706, 247), (711, 210)], '#DDE4E7', N, .9),
          # hidden inside: the engine, its afterburner, the fuel, the bay, the radar, the seat and the stick
          rect(250, 186, 196, 38, 'none', GREY, 1.2, 8, ' ' + DASH), path('M404 188 V222 M340 187 V223', 'none', GREY, .9, ' ' + DASH),
          rect(160, 188, 90, 34, 'none', GREY, 1.1, 3, ' ' + DASH), path('M176 190 V220 M192 190 V220', 'none', ORANGE, 1.1, ' ' + DASH),
          rect(500, 168, 156, 30, CREAM, GREY, 1.1, 6, f' fill-opacity=".25" {DASH}'),
          rect(470, 219, 160, 26, 'none', GREY, 1.2, 3, ' ' + DASH),
          f'<ellipse cx="884" cy="212" rx="5" ry="15" fill="none" stroke="{GREY}" stroke-width="1.2" {DASH}></ellipse>', rect(852, 202, 24, 22, 'none', GREY, 1, 2, ' ' + DASH),
          # panel edges in a saw-tooth line
          path(zig(676, 700, 160, 172, 4) + ' ' + zig(462, 486, 247, 236, 4) + ' ' + zig(612, 636, 236, 247, 4) + ' M486 247 H612', 'none', GREY, 1), '</g>']
    # the canopy with its frame, the pilot's seat, helmet and panel seen through it
    o += [path('M816 177 C796 160 772 139 741 138 C730 137 720 138 713 139 L709 172 C750 176 790 178 816 177 Z', f'url(#gl{k})', N, 1.4),
          path('M724 172 L716 150 Q716 146 722 146 L729 170 Z', DARK, N, .7), circ(740, 158, 8.5, '#E4E9EB', N, .9), path('M742 153 A8 8 0 0 1 748 160 L741 161 Z', '#2A3A46', N, .6),
          path('M731 175 Q732 166 741 166 Q750 167 754 175 Z', '#5B6B58', N, .7), poly([(772, 176), (776, 166), (788, 168), (790, 177)], DARK, N, .7),
          path('M786 155 C772 143 758 140 744 141', 'none', '#FFFFFF', 1.8, ' stroke-opacity=".6"'), path('M713 139 L709 172', 'none', N, 2.4)]
    # the sensor window ahead of the windscreen, the test boom, the antennas
    o += [poly([(826, 179), (834, 173), (846, 176), (848, 184)], AMBER, N, .9), path('M952 211 L988 211', 'none', N, 2), circ(970, 211, 2, N, 'none', 0),
          poly([(590, 158), (596, 149), (603, 149), (602, 157)], GREY, N, .8), poly([(664, 248), (668, 257), (674, 257), (674, 248)], GREY, N, .8)]
    # the wing seen edge on, its front flap and rear surfaces, the tailplane, then the near fin and its rudder
    o += [poly([(556, 204), (384, 200), (305, 201), (274, 206), (384, 210)], WING, N, 1.3), poly([(556, 204), (384, 200), (378, 205)], SURF, N, .8), poly([(318, 201), (305, 201), (274, 206), (300, 207)], SURF2, N, .8),
          light(346, 200, RED, 2.6),
          poly([(262, 206), (170, 203), (84, 203), (72, 206), (134, 211)], WING, N, 1.2),
          poly([(345, 181), (248, 99), (160, 99), (230, 185)], FIN, N, 1.4), poly([(186, 99), (160, 99), (230, 185), (262, 184)], FIN2, N, 1), light(166, 104, WHITE, 2.2)]
    # wheels
    o += [circ(424, 298, 18, DARK, N, 1), circ(424, 298, 7.5, LG, N, .7), circ(424, 298, 2.4, GREY, 'none', 0), circ(688, 303, 13, DARK, N, 1), circ(688, 303, 5, LG, N, .7),
          poly([(676, 247), (700, 247), (698, 270), (678, 270)], BODY, N, .8),
          text(16, 334, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view (true proportion)
TS = .515


def tp_(x, z):
    return (round(273 + (x - 72) * TS, 1), round(170 + z * TS, 1))


T = lambda pts, s=1: [tp_(x, z * s) for x, z in pts]
HALF = [(952, 0), (930, 10), (900, 20), (860, 31), (802, 43), (732, 80), (640, 94), (556, 104), (274, 104), (240, 96), (214, 78), (170, 54), (150, 50)]
WINGP = [(556, 103), (384, 290), (305, 290), (274, 103)]
STAB = [(262, 80), (169, 203), (84, 203), (72, 135), (132, 80)]
FINP = [(345, 62), (248, 98), (160, 98), (230, 62)]


def top():
    out = T(HALF) + T(HALF[::-1], -1)
    o = [SVG.format(c=' class="sk-turn"'),
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
         '<path class="sk-bg" d="' + ''.join(f'M{x} 0 V340 ' for x in range(50, 1000, 100)) + ''.join(f'M0 {y} H1000 ' for y in (20, 120, 220, 320))
         + '" stroke="#B3BBBE" stroke-width="1.2"></path>',
         '<path class="sk-bg" d="M0 170 H1000" stroke="#E2B13C" stroke-width="3"></path>',
         '<defs><linearGradient id="tp' + KEY + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B9C4CA"></stop><stop offset=".5" stop-color="#E9EDEF"></stop><stop offset="1" stop-color="#B9C4CA"></stop></linearGradient></defs>']
    sh = ''.join(poly(T(p, s), '#000', 'none', 0) for s in (-1, 1) for p in (WINGP, STAB)) + poly(out, '#000', 'none', 0)
    o.append(f'<g class="sk-bg" transform="translate(10 12)" opacity=".15">{sh}</g>')
    for s in (-1, 1):
        o += [rect(tp_(128, 0)[0], 170 + s * 27 * TS - 10, 20, 20, GREY, N, 1.1, 3), poly(T(STAB, s), WING, N, 1.2), poly(T(WINGP, s), WING, N, 1.4),
              poly(T([(552, 106), (386, 287), (374, 287), (534, 106)], s), SURF, N, .8),
              poly(T([(276, 106), (292, 200), (318, 200), (304, 106)], s), SURF2, N, .8), poly(T([(293, 204), (305, 286), (328, 286), (319, 204)], s), SURF, N, .8)]
    o += [poly(out, f'url(#tp{KEY})', N, 1.5),
          # the raised spine and the shoulders beside it
          path('M{} {} Q{} {} {} {} L{} {}'.format(*tp_(802, -20), *tp_(700, -34), *tp_(556, -44), *tp_(210, -56)) + ' M{} {} Q{} {} {} {} L{} {}'.format(*tp_(802, 20), *tp_(700, 34), *tp_(556, 44), *tp_(210, 56)), 'none', GREY, 1, ' stroke-opacity=".6"'),
          poly(T([(872, 28), (880, 0), (872, -28), (900, -20), (930, -10), (952, 0), (930, 10), (900, 20)]), '#D9DEE1', GREY, .9),
          path('M{} {} L{} {}'.format(*tp_(952, 0), *tp_(988, 0)), 'none', N, 1.6)]
    zz = ' '.join(('L' if i else 'M') + '{} {}'.format(*tp_(676 + (12 if i % 2 else 0), -34 + i * 8.5)) for i in range(9))
    o += [path(zz, 'none', GREY, 1),
          rect(*tp_(500, -30), 156 * TS, 60 * TS, CREAM, GREY, 1.1, 5, f' fill-opacity=".25" {DASH}')]
    o.append(poly(T([(500, 112), (400, 220), (340, 220), (326, 112)], 1), CREAM, GREY, 1.1, f' fill-opacity=".25" {DASH}'))
    for s in (-1, 1):
        o += [rect(tp_(470, 0)[0], 170 + (4 if s > 0 else -20), 160 * TS, 16, 'none', GREY, 1.1, 2, ' ' + DASH),
              poly(T(FINP, s), FIN, N, 1.1), poly(T([(230, 62), (160, 98), (184, 98), (260, 62)], s), FIN2, N, .8)]
    cx, cy = tp_(762, 0)
    o += [path('M{} {} Q{} {} {} {} L{} {} L{} {} L{} {} Q{} {} {} {} Z'.format(*tp_(818, 0), *tp_(800, 20), *tp_(750, 23), *tp_(710, 21), *tp_(710, -21), *tp_(750, -23), *tp_(800, -20), *tp_(818, 0)), GLASS, N, 1.1),
          circ(*tp_(740, 0), 4.5, '#E4E9EB', N, .8), poly(T([(828, -7), (846, -5), (846, 5), (828, 7)]), AMBER, N, .7),
          light(*tp_(346, -291), RED), light(*tp_(346, 291), GREEN),
          f'<g {nb.FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(706, 26, 4, RED, "none", 0)}<text x="716" y="30">LEFT</text>'
          f'{circ(706, 316, 4, GREEN, "none", 0)}<text x="716" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views (the side view's scale)
def end(rear):
    k = KEY + ('R' if rear else 'F')
    M = lambda pts, s: [(500 + s * z, y) for z, y in pts]
    o = [SVG.format(c=' class="sk-turn"'), nb.sky(k, 314),
         '<path class="sk-bg" d="M497 318 V340 M503 318 V340" stroke="#F3F0E8" stroke-width="2"></path>',
         f'<defs><linearGradient id="bd{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E6EBED"></stop><stop offset="1" stop-color="{BODY}"></stop></linearGradient></defs>']
    for s in (-1, 1):
        o += [poly(M([(62, 181), (98, 99), (103, 100), (70, 183)], s), FIN2 if rear else FIN, N, 1.2)]
        if rear:
            o.append(poly(M([(65, 174), (98, 100), (102, 101), (70, 176)], s), FIN, N, .8))
        o += [poly(M([(80, 203), (203, 204), (203, 206), (80, 210)], s), WING, N, 1),
              poly(M([(100, 200), (290, 202), (290, 205), (100, 211)], s), WING, N, 1.3)]
        if rear:
            o += [poly(M([(106, 205), (200, 204), (200, 207), (106, 210)], s), SURF2, N, .7), poly(M([(204, 204), (286, 203), (286, 205), (204, 207)], s), SURF, N, .7)]
        gx = 500 + s * 64
        o += [path(f'M{gx - s * 12} 246 L{gx} 270 V292', 'none', N, 7), path(f'M{gx - s * 12} 246 L{gx} 270 V292', 'none', GREY, 4.6), rect(gx - 8, 280, 16, 36, DARK, N, .8, 4)]
    # the body: a wide edge at the wing's height, sloping up to the spine and down to a flat belly
    o += [poly(M([(106, 205), (44, 176), (24, 172)], -1) + M([(24, 172), (44, 176), (106, 205), (69, 247)], 1) + M([(69, 247)], -1), f'url(#bd{k})', N, 1.6),
          poly(M([(106, 205), (69, 247)], -1) + M([(69, 247), (106, 205)], 1), BODY2, N, 1.2, ' fill-opacity=".75"')]
    if rear:
        for s in (-1, 1):
            cx = 500 + s * 27
            o += [circ(cx, 204, 21, GREY, N, 1.4), circ(cx, 204, 15.5, DARK, N, 1), circ(cx, 204, 10, '#3A2B22', ORANGE, 1.2), circ(cx, 204, 4, '#6B4A33', 'none', 0)]
            o += [path(' '.join(f'M{cx + 15.5 * c:.1f} {204 + 15.5 * d:.1f} L{cx + 21 * c:.1f} {204 + 21 * d:.1f}' for c, d in ((1, 0), (.81, .59), (.31, .95), (-.31, .95), (-.81, .59), (-1, 0), (-.81, -.59), (-.31, -.95), (.31, -.95), (.81, -.59))), 'none', N, .8)]
        o.append(path('M476 173 Q480 141 500 139 Q520 141 524 173 Z', BODY, N, 1.3))
    else:
        for s in (-1, 1):
            o += [poly(M([(44, 200), (86, 209), (69, 246), (28, 243)], s), '#DDE4E7', N, 1.2), poly(M([(47, 204), (81, 211.5), (66, 242), (33, 240)], s), DARK, N, .9), poly(M([(47, 204), (56, 206), (42, 241), (33, 240)], s), '#4B5C68', 'none', 0)]
        # the nose, six-sided like a cut stone, and the canopy above it
        o += [path('M476 176 Q479 141 500 138 Q521 141 524 176 Z', GLASS, N, 1.4), path('M488 172 Q489 154 500 153 Q511 154 512 172 Z', DARK, 'none', 0), circ(500, 160, 6.5, '#E4E9EB', N, .8), path('M483 164 Q486 147 497 143', 'none', '#FFFFFF', 1.8, ' stroke-opacity=".7"'),
              poly([(457, 207), (474, 180), (526, 180), (543, 207), (522, 243), (478, 243)], f'url(#bd{k})', N, 1.6), poly([(457, 207), (543, 207), (522, 243), (478, 243)], BODY2, N, 1.1, ' fill-opacity=".8"'),
              poly([(478, 207), (488, 196), (512, 196), (522, 207), (510, 224), (490, 224)], '#D9DEE1', GREY, 1), path('M500 209 L478 207 M500 209 L522 207 M500 209 L488 196 M500 209 L512 196 M500 209 L490 224 M500 209 L510 224', 'none', GREY, .8), circ(500, 209, 2.4, N, 'none', 0),
              poly([(491, 187), (494, 181), (506, 181), (509, 187)], AMBER, N, .9)]
    # nose gear, lights
    o += [rect(497, 247, 6, 46, GREY, N, .8), rect(493, 290, 14, 26, DARK, N, .8, 4)]
    o += [light(210, 203, RED if rear else GREEN), light(790, 203, GREEN if rear else RED),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
NBT = {n: p for n, _, p, _ in nb.PARTS}
NBV = {v: {r[0]: r[7] for r in rows} for v, rows in nb.VIEWS.items()}
PARTS = [
    (1, 'Radome', 'The nose cone over the radar. Its own radar waves pass through it. On a stealthy jet it has flat sides that meet in a sharp edge, so that the waves of someone else\'s radar glance off to the side.', (872, 194, 80, 42, (920, 240), (918, 214))),
    (2, 'Radar', 'A powerful radar in the nose that finds other aircraft far ahead, even through cloud and at night, and shows them to the pilot. Modern ones steer their beam electronically, without moving.',
     (850, 196, 40, 32, (892, 168), (884, 208))),
    (3, 'Pitot tube', 'A thin tube at the very tip of the nose, ahead of the disturbed air, that measures the airspeed. Test aircraft carry a long one; many fighters have small ones on the sides of the nose.',
     (952, 204, 38, 14, (972, 180), (972, 211))),
    (4, 'Canopy', 'The clear cover over the cockpit, strong enough to stop a bird at high speed. On many stealthy jets a very thin metal coating keeps radar waves from getting in and bouncing around among the seat and the panels.',
     (709, 137, 108, 40, (780, 112), (770, 146))),
    (5, 'Ejection seat', 'A seat with a rocket under it. If the aircraft cannot be saved, the pilot pulls a handle: the canopy is blown away, the seat fires the pilot clear and a parachute opens by itself, even from the ground.',
     (714, 145, 18, 30, (690, 118), (722, 156))),
    (6, 'Helmet display', 'The pilot\'s helmet shows speed, height and warnings on its visor, wherever the pilot looks. In older fighters these figures are on a sheet of glass fixed in front of the pilot.',
     (731, 149, 18, 18, (736, 104), (742, 157))),
    (7, 'Cockpit', 'Room for one pilot, with a stick, throttles and one wide touch screen instead of many small dials. The computers put all the sensors together into one picture, so the pilot has more time to think.',
     (766, 164, 28, 14, (826, 140), (781, 171))),
    (8, 'Electro-optical sensor', 'A window with a heat-seeing camera behind it. It can spot another aircraft by its warmth without sending out any signal, so it does not give the jet away as a radar can.',
     (824, 172, 26, 13, (862, 156), (838, 178))),
    (9, 'Air intakes', 'Two openings beside the cockpit that feed air to the two engines. They are slanted like the other edges, and on stealthy jets the duct behind bends, which hides the spinning engine blades from radar.',
     (706, 207, 48, 40, (740, 272), (732, 232))),
    (10, 'Leading-edge extensions', 'Sharp edges that run from beside the cockpit back to the wing. When the jet flies with its nose high, they make strong swirls of air over the wing, which keep it lifting when an ordinary wing would stall.',
     (556, 200, 246, 12, (612, 224), (640, 207))),
    (11, 'Engines (two afterburning turbofans)', 'Two powerful turbofans side by side in the back of the fuselage, each giving about 13 t of push with the afterburner lit. If one fails, the jet can still fly home on the other.',
     (250, 186, 196, 38, (400, 188), None)),
    (12, 'Afterburners', 'Long pipes behind the engines where more fuel is sprayed into the hot exhaust and burned. That gives over half as much thrust again, for take-off or to go faster than sound, but it uses fuel very fast.',
     (160, 188, 90, 34, (206, 236), (200, 214))),
    (13, 'Exhaust nozzles', 'Rings of overlapping flaps at the back of each engine. They open wide when the afterburner is lit and close down at normal power, to get the most push from the gas.',
     (128, 185, 32, 38, (112, 252), (140, 212))),
    (14, 'Wing', 'A thin, broad wing with a strongly slanted front edge. It is made for high speed and tight turns. Its edges lie at the same angles as those of the tail, which keeps radar echoes to a few directions.',
     (274, 199, 282, 12, (470, 226), (450, 205))),
    (15, 'Leading-edge flaps', 'The whole front edge of the wing droops down in a turn or at low speed, so the air follows the curve and the wing keeps lifting. The computer moves them by itself.', None),
    (16, 'Flaps and ailerons', 'Hinged surfaces along the back of the wing, two on each side. They go down together to add lift for take-off and landing, and move in opposite directions to roll the jet. The computer shares out the work.', None),
    (17, 'All-moving tailplane', 'Each half of the tailplane turns as one piece, with no separate elevator. That gives a lot of control at very high speed; moved in opposite directions they also help the jet roll.',
     (72, 201, 190, 11, (90, 178), (110, 204))),
    (18, 'Twin fins', 'Two fins, tilted outward. A fighter often flies with its nose high, where the fuselage would hide a single fin from the airflow. The tilt also sends radar waves away instead of straight back.',
     (240, 104, 90, 74, (270, 144), None)),
    (19, 'Rudders', 'A rudder on each fin, moved together with the pedals. At take-off they can also turn inward together, to help lift the nose.',
     (164, 99, 62, 86, (204, 138), None)),
    (20, 'Internal bays', 'Closed bays in the belly. A stealthy fighter carries its load inside them, because anything hanging under the wings would send a strong radar echo back and add drag.',
     (470, 219, 160, 28, (540, 270), (540, 236))),
    (21, 'Saw-tooth edges', 'Doors and panels end in a zigzag instead of a straight line across the body. A straight gap would send a radar echo straight back; the slanted teeth send it off to the sides.',
     (674, 156, 28, 18, (656, 126), (686, 166))),
    (22, 'Nose landing gear', 'A strong leg with one wheel that steers the jet on the ground. It folds up into the fuselage behind saw-tooth doors.',
     (674, 247, 30, 69, (650, 292), (682, 290))),
    (23, 'Main landing gear', 'Two legs, one under each side of the fuselage, each with one wheel. They are short and very strong, built for hard landings, and fold away into the fuselage.',
     (406, 247, 40, 69, (376, 286), (416, 290))),
    (24, 'Fuel tanks', 'Tanks in the wings and in the fuselage behind the cockpit hold many tonnes of fuel. Carrying it all inside means no tanks have to hang under the wings, where radar would see them.',
     (500, 166, 156, 32, (580, 182), None)),
    (25, 'Navigation lights', NBT[35], (336, 194, 20, 13, (372, 160), (346, 200))),
    (26, 'Antennas', 'Small blades for the radios, the transponder and navigation. On a finished stealth fighter many antennas lie flat under the skin, so that nothing sticks out.',
     (588, 147, 17, 12, (604, 120), (598, 152))),
    (27, 'Fuselage', 'The wide, flat-sided body holds the radar, the cockpit, fuel, the bays and both engines. On stealthy jets the skin also has a coating that soaks up part of the radar waves that hit it.',
     (440, 166, 60, 34, (466, 180), None)),
]
DESC = {n: p for n, _, p, _ in PARTS}


def R(x0, x1, z0, z1):
    (a, b), (c, d) = tp_(x0, z0), tp_(x1, z1)
    return round(a), round(b), round(c - a), round(d - b)


TOP = [
    (14, *R(340, 480, -240, -120), (452, 86), None, None),
    (15, *R(380, 440, -290, -230), (506, 40), tuple(map(round, tp_(424, -240))), 'From above, the leading-edge flaps run along the whole front edge of the wing.'),
    (16, *R(276, 322, -286, -108), (354, 60), tuple(map(round, tp_(306, -240))), 'From above you see two surfaces along the back edge of each wing: the flap near the body and the aileron near the tip.'),
    (10, *R(560, 800, -100, -60), (600, 100), tuple(map(round, tp_(660, -90))), None),
    (9, *R(716, 752, -80, -40), (662, 116), tuple(map(round, tp_(728, -72))), 'From above, the intakes are hidden under the leading-edge extensions, one on each side.'),
    (17, *R(76, 230, -200, -84), (236, 96), tuple(map(round, tp_(140, -150))), None),
    (18, *R(180, 330, -98, -62), (384, 110), tuple(map(round, tp_(280, -80))), 'From above you see that the two fins lean outward, away from each other.'),
    (19, *R(160, 250, 62, 98), (250, 236), tuple(map(round, tp_(196, 86))), 'From above, the rudders are the back edges of the two fins.'),
    (4, *R(710, 818, -22, 22), (650, 206), tuple(map(round, tp_(770, 10))), None),
    (8, *R(826, 848, -8, 8), (690, 136), tuple(map(round, tp_(838, 0))), None),
    (13, *R(126, 166, -46, 46), (260, 170), tuple(map(round, tp_(134, 24))), 'From above you see the two nozzles side by side at the back, one for each engine.'),
    (24, *R(330, 480, 114, 218), (452, 256), None, None),
    (20, *R(470, 630, 6, 40), (560, 222), tuple(map(round, tp_(590, 30))), 'From above, the bays are hidden in the belly, side by side under the fuel tanks.'),
    (21, *R(672, 692, -36, 36), (614, 240), tuple(map(round, tp_(682, 28))), None),
    (1, *R(872, 950, -20, 20), (716, 200), tuple(map(round, tp_(910, 8))), None),
    (25, *R(334, 358, -298, -284), (440, 20), tuple(map(round, tp_(348, -291))), NBV['top'][35]),
]
FRONT = [
    (1, 478, 196, 44, 28, (500, 236), (500, 220), None),
    (4, 476, 138, 48, 38, (556, 130), (514, 154), None),
    (8, 491, 181, 18, 7, (440, 150), (494, 185), None),
    (9, 414, 200, 58, 46, (396, 256), (430, 226), 'From ahead you look into the two slanted intakes, one on each side of the nose.'),
    (18, 562, 100, 41, 82, (630, 120), (590, 126), 'From ahead the two fins lean outward, like a V.'),
    (14, 212, 200, 180, 11, (300, 206), None, None),
    (25, 200, 194, 20, 20, (190, 170), (210, 203), NBV['front'][35]),
    (10, 556, 180, 50, 28, (660, 160), (588, 197), None),
    (17, 606, 203, 97, 6, (680, 240), (668, 206), 'From ahead, the tailplane is almost hidden: it lies right behind the wing.'),
    (22, 492, 247, 16, 69, (530, 290), (504, 290), None),
    (23, 552, 246, 24, 70, (610, 290), (572, 298), None),
]
REAR = [
    (13, 452, 183, 42, 42, (452, 266), (462, 220), 'From behind you look into the two round nozzles, side by side.'),
    (12, 512, 189, 30, 30, (527, 204), None, 'From behind, deep inside the nozzles, are the afterburners. When they are lit you see a bright ring of flame.'),
    (19, 564, 100, 38, 78, (636, 120), (592, 126), 'From behind you see the rudders on the back edges of both fins.'),
    (16, 212, 203, 182, 7, (290, 176), (310, 206), None),
    (17, 606, 203, 97, 7, (670, 240), (660, 207), None),
    (25, 780, 194, 20, 20, (800, 170), (790, 203), NBV['rear'][35]),
    (23, 424, 246, 24, 70, (396, 290), (428, 298), None),
    (27, 440, 212, 120, 34, (560, 236), None, None),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary (terms new with this aircraft)
TERMS = [
    ('afterburner', 'Engines', 'Afterburner', 'A part behind a jet engine where extra fuel is burned in the exhaust. It gives a lot more thrust for a short time, for take-off or to fly faster than sound, but burns fuel several times as fast.', [KEY, 'side', 12], ['afterburner', 'reheat']),
    ('ejection-seat', 'Airport and safety', 'Ejection seat', 'A seat with a rocket under it that throws the pilot clear of a crashing aircraft. A parachute then opens by itself.', [KEY, 'side', 5], ['ejection seat', 'eject', 'ejector seat']),
    ('g-force', 'Size and speed', 'g-force', 'How many times your own weight you feel. Sitting still you feel 1 g; in a tight turn a fighter pilot feels up to 9 g, nine times their weight, and wears a special suit to stay awake.', None, ['g-force', 'g', 'load factor']),
    ('supersonic', 'Size and speed', 'Supersonic', 'Faster than sound, above Mach 1, about 1,200 km/h near the ground and about 1,060 km/h high up. The air in front cannot get out of the way in time, so it piles up into a shock wave, which is heard on the ground as a sonic boom.', [KEY, 'side', 12], ['supersonic', 'sound barrier', 'sonic boom']),
    ('stealth', 'Size and speed', 'Stealth', 'Building an aircraft so that it is very hard to find, above all with radar. Slanted surfaces, matching edges, closed bays and special coatings keep radar waves from going back to where they came from. It makes the aircraft harder to see, not invisible.', [KEY, 'front', 9], ['stealth', 'stealthy', 'low observable']),
    ('supercruise', 'Size and speed', 'Supercruise', 'Flying faster than sound for a long time without the afterburner. It saves a lot of fuel compared with flying supersonic with the afterburner lit.', [KEY, 'side', 11], ['supercruise']),
]


# ====================================================================== entry
def entry():
    return bj.hc_entry(KEY, 'cargo', 'Fighter jet', 'Fighter jet: KAAN', 'Cargo and military aircraft',
                       'KAAN is a new twin-engine fighter jet made in Türkiye by Turkish Aerospace (TUSAŞ). It is built to fly faster than sound, turn hard and be difficult to see on radar. The first prototype flew on 21 February 2024 and the second on 24 December 2026, so it is still being tested, and details may change.',
                       [['Length', '20.3 m'], ['Wingspan', '13.4 m'], ['Height', '5 m'], ['Crew', 'one'],
                        ['Engines', 'two afterburning turbofans, about 129 kN each'], ['Top speed', 'Mach 1.8 (about 1,900 km/h high up)'], ['Highest altitude', 'about 16,800 m'],
                        ['Turns at up to', '9 g'], ['MTOW', '34.75 t'], ['First flight', '21 February 2024']],
                       PARTS, VIEWS, DESC)


if __name__ == '__main__':
    bj.run(KEY, side, end, top, entry, PARTS, VIEWS, TERMS, 20.3)
