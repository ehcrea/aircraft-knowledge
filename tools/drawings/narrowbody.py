"""Narrow-body airliner (SHIPS entry 'narrowbody', group 'airliner'): side, top, front and rear views, its parts,
and the glossary terms it uses.

    python3 tools/drawings/narrowbody.py

Writes the four drawings (<sc-if value="{{is.narrowbody}}"> and narrowbodyF, R, T) before <!--end drawings-->,
the SHIPS entry before /*end craft*/, the glossary terms before /*end gloss*/, the drawing's words in SVGT and
its length in LEN, all between markers, so running it again replaces them.

A generic twin-engine single-aisle jet of the size of the most common airliners, drawn for this site: no
livery, no logos, not traced from any drawing. Side view: nose to the right, about 23.4 units to the metre.
The top view cannot use the same scale (the wingspan is as long as the fuselage), so it is drawn at 9 units
to the metre, centred, with the numbers on leader lines; the front and rear views use 24 units to the metre.
Dashed = hidden from view: inside the fuselage, inside the wing or under it.
"""
import json
import math
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'project', 'Main.dc.html')
KEY = 'narrowbody'

N, INK, GREY, LG, DARK = '#0B2233', '#1C3A4F', '#4A5A66', '#8E9CA5', '#22323D'
SKIN, SKIN2, WING, SURF, SURF2 = '#F7F5EF', '#DDE3E6', '#C9D3DA', '#AEBBC3', '#97A8B3'
NAC, LIP, FIN, FIN2 = '#D5DCE0', '#8E9CA5', '#1C3A4F', '#2C5068'
RED, GREEN, WHITE, ORANGE = '#D0453A', '#3FA36B', '#FFFFFF', '#E07B2A'
RUNWAY, CONCRETE = '#56636B', '#C3CACC'
FONT = 'font-family="Archivo, sans-serif"'
DASH = 'stroke-dasharray="4 3"'
WORDS = ['FRONT VIEW', 'REAR VIEW', 'TOP VIEW', 'from ahead, looking aft', 'from behind, looking forward',
         'from above, nose to the right', 'LEFT', 'RIGHT', 'dashed: hidden from view']


def f(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


def path(d, fill, stroke=N, sw=1.4, extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{f(sw)}" stroke-linejoin="round"{extra}></path>'


def poly(pts, fill, stroke=N, sw=1.4, extra=''):
    return path('M' + ' L'.join(f'{f(x)} {f(y)}' for x, y in pts) + ' Z', fill, stroke, sw, extra)


def rect(x, y, w, h, fill, stroke=N, sw=1.2, rx=0, extra=''):
    return (f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{f(sw)}"{extra}></rect>')


def circ(cx, cy, r, fill, stroke=N, sw=1.2, extra=''):
    return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}" stroke="{stroke}" stroke-width="{f(sw)}"{extra}></circle>'


def text(x, y, s, size=11, anchor='start', fill=GREY, weight='600', extra=''):
    return f'<text x="{f(x)}" y="{f(y)}" text-anchor="{anchor}" fill="{fill}" {FONT} font-weight="{weight}" font-size="{size}"{extra}>{s}</text>'


def light(cx, cy, color, r=3.2):
    """A navigation light or beacon with a soft halo that pulses."""
    return (f'<circle class="sk-hl" cx="{f(cx)}" cy="{f(cy)}" r="{f(r * 2.4)}" fill="{color}" fill-opacity=".35"></circle>'
            + circ(cx, cy, r, color, N, .8))


def sky(k, ground):
    """Sky, two clouds and the runway: all background (class sk-bg), so the outline quiz can hide it."""
    return (f'<defs><linearGradient id="sky{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFD3DF"></stop>'
            f'<stop offset="1" stop-color="#EEF3F2"></stop></linearGradient></defs>'
            f'<rect class="sk-bg" x="0" y="0" width="1000" height="{ground}" fill="url(#sky{k})"></rect>'
            f'<rect class="sk-bg" x="0" y="{ground}" width="1000" height="{340 - ground}" fill="{RUNWAY}"></rect>'
            '<path class="sk-bg sk-cloud" d="M40 70 Q100 62 160 68 Q210 58 270 66" fill="none" stroke="#FFFFFF" stroke-opacity=".7" stroke-width="6" stroke-linecap="round"></path>'
            '<path class="sk-bg sk-cloud" style="animation-delay: -9s" d="M690 40 Q750 32 810 38 Q850 30 910 37" fill="none" stroke="#FFFFFF" stroke-opacity=".6" stroke-width="5" stroke-linecap="round"></path>'
            f'<path class="sk-bg" d="M0 {ground + 1} H1000" stroke="#E9EEF0" stroke-width="2"></path>')


def badge(title, sub, kind):
    """The view's name card, top left. It stays the last child of the svg, so the front-or-rear quiz can hide it."""
    plane = (path('M30 41 L86 41 Q96 41 99 44.5 Q96 48 86 48 L36 48 Z', '#F3F0E8', N, .9)
             + path('M30 41 L25 30 L31 30 L41 41 Z', FIN, N, .8) + path('M60 46 L52 52 L57 52 L68 46 Z', WING, N, .7))
    if kind == 'front':
        eye = '<path d="M116 44 h-10" stroke="#B8441A" stroke-width="2"></path><path d="M104 44 l4 -3 v6 Z" fill="#B8441A"></path>' + circ(120, 44, 3.4, '#F3F0E8', N, 1) + circ(120, 44, 1.4, N, N, 0)
    elif kind == 'rear':
        eye = '<path d="M12 44 h10" stroke="#B8441A" stroke-width="2"></path><path d="M24 44 l-4 -3 v6 Z" fill="#B8441A"></path>' + circ(8, 44, 3.4, '#F3F0E8', N, 1) + circ(8, 44, 1.4, N, N, 0)
    else:
        plane = (path('M30 44 L88 44 Q98 44 100 46 Q98 48 88 48 L30 48 Z', '#F3F0E8', N, .8)
                 + path('M72 44 L56 30 L52 30 L60 44 Z M72 48 L56 62 L52 62 L60 48 Z', WING, N, .7))
        eye = '<path d="M64 14 v10" stroke="#B8441A" stroke-width="2"></path><path d="M64 26 l-3 -4 h6 Z" fill="#B8441A"></path>'
        plane = plane.replace('62', '58')
    return ('<g pointer-events="none"><rect x="12" y="12" width="236" height="46" rx="8" fill="#FFFDF8" fill-opacity=".92" stroke="#B9B09C" stroke-width="1"></rect>'
            f'<g transform="translate(8 0)">{plane}{eye}</g>'
            f'<text x="136" y="31" fill="{N}" {FONT} font-weight="800" font-size="12" letter-spacing="1.5">{title}</text>'
            f'<text x="136" y="47" fill="{GREY}" font-family="Inter, sans-serif" font-size="10">{sub}</text></g>')


def sides(left_x, right_x, rear):
    """LEFT and RIGHT under the front and rear views, as the pilots see them (hidden in the front-or-rear quiz)."""
    a, b = (('LEFT', RED), ('RIGHT', GREEN)) if rear else (('RIGHT', GREEN), ('LEFT', RED))
    return (f'<g {FONT} font-weight="800" font-size="11" letter-spacing="2" fill="#F3F0E8" fill-opacity=".9">'
            f'{circ(left_x, 324, 4, a[1], "none", 0)}<text x="{left_x + 10}" y="328">{a[0]}</text>'
            f'<text x="{right_x}" y="328" text-anchor="end">{b[0]}</text>{circ(right_x + 10, 324, 4, b[1], "none", 0)}</g>')


# ====================================================================== side view
FUS = 'M62 194 C85 184 130 176 180 176 L840 176 C890 176 920 188 937 206 C950 220 954 240 944 252 C930 268 905 270 880 270 L330 270 C250 268 140 222 62 206 Z'


def side():
    k = KEY
    o = [f'<svg viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">', sky(k, 310),
         '<path class="sk-bg" d="M190 326 H1000" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="30 26"></path>',
         f'<ellipse class="sk-bg" cx="520" cy="312" rx="420" ry="4" fill="#000" fill-opacity=".18"></ellipse>',
         f'<defs><linearGradient id="skin{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"></stop><stop offset=".55" stop-color="{SKIN}"></stop>'
         f'<stop offset="1" stop-color="{SKIN2}"></stop></linearGradient><clipPath id="fus{k}"><path d="{FUS}"></path></clipPath></defs>']
    # fin and rudder, behind the fuselage
    o += [poly([(262, 177), (148, 36), (100, 36), (112, 186)], FIN, N, 1.4),
          poly([(126, 38), (100, 36), (112, 186), (140, 183)], FIN2, N, 1),
          '<path d="M150 50 L232 152" stroke="#FFFFFF" stroke-opacity=".12" stroke-width="6"></path>']
    # fuselage
    o += [path(FUS, f'url(#skin{k})', N, 1.6), f'<g clip-path="url(#fus{k})">',
          path('M926 190 Q914 232 928 276 L970 276 L970 190 Z', '#D9DEE1', GREY, .9),     # radome
          poly([(874, 188), (898, 190), (900, 200), (874, 199)], INK, N, .8), poly([(903, 191), (917, 196), (921, 205), (905, 203)], INK, N, .8),
          '<path d="M62 238 L960 238" stroke="#C9D3DA" stroke-width="1"></path>']
    for x in range(270, 796, 15):
        if 490 <= x <= 532:
            continue
        o.append(rect(x, 202, 7, 10, INK, 'none', 0, 3.2))
    o += [rect(812, 188, 20, 46, 'none', N, 1.3, 5), rect(818, 196, 8, 9, INK, 'none', 0, 3),
          rect(214, 186, 19, 44, 'none', N, 1.3, 5), rect(219.5, 194, 8, 9, INK, 'none', 0, 3),
          rect(498, 197, 12, 24, 'none', N, 1.1, 3), rect(501, 202, 6, 8, INK, 'none', 0, 2.5),
          rect(516, 197, 12, 24, 'none', N, 1.1, 3), rect(519, 202, 6, 8, INK, 'none', 0, 2.5), '</g>']
    # inside the fuselage, dashed
    o += [rect(866, 224, 40, 32, 'none', GREY, 1.2, 3, ' ' + DASH),
          rect(720, 238, 90, 28, 'none', GREY, 1.2, 4, ' ' + DASH), rect(264, 238, 124, 28, 'none', GREY, 1.2, 4, ' ' + DASH),
          rect(240, 182, 22, 46, 'none', GREY, 1.2, 3, ' ' + DASH),
          path('M200 177 Q186 210 198 244', 'none', GREY, 1.6, ' ' + DASH),
          rect(146, 206, 24, 12, ORANGE, GREY, 1.1, 2, ' fill-opacity=".55" ' + DASH),
          rect(84, 198, 38, 10, 'none', GREY, 1.1, 2, ' ' + DASH),
          rect(57, 195, 6, 10, DARK, N, .8, 1.5)]
    # horizontal stabiliser (near side), seen edge-on
    o.append(poly([(196, 200), (124, 188), (96, 189), (128, 203)], WING, N, 1))
    # wing-to-body fairing, main gear, near wing and winglet
    o += [path('M392 266 Q410 284 450 285 L572 285 Q604 284 620 266 Z', '#E2E6E3', N, 1.2),
          rect(502, 262, 6, 32, GREY, N, .8), path('M505 270 L494 286', 'none', GREY, 2.4),
          circ(505, 297, 13, DARK, N, 1), circ(505, 297, 5, LG, N, .8),
          poly([(604, 262), (420, 226), (392, 228), (452, 268)], WING, N, 1.3),
          '<path d="M598 262 L424 228" stroke="#FFFFFF" stroke-opacity=".6" stroke-width="1.4"></path>',
          path('M420 226 Q416 200 408 178 L400 178 Q398 205 392 228 Z', WING, N, 1.2),
          light(398, 224, GREEN, 2.6), circ(404, 180, 1.8, WHITE, N, .6)]
    # pylon, engine and its exhaust
    o += [poly([(706, 256), (676, 242), (566, 246), (590, 260)], '#B9C3C9', N, 1.1),
          path('M716 254 C722 268 722 292 716 306 L650 303 C625 300 608 296 600 292 L600 266 C608 262 625 258 650 256 Z', NAC, N, 1.4),
          path('M650 256.5 L650 303', 'none', GREY, 1), path('M612 262 L612 296', 'none', GREY, .8),
          f'<ellipse cx="716" cy="280" rx="5" ry="26" fill="{LIP}" stroke="{N}" stroke-width="1.2"></ellipse>',
          poly([(600, 270), (578, 274), (578, 286), (600, 290)], LIP, N, 1), poly([(578, 276), (560, 280), (578, 284)], GREY, N, .8)]
    # nose gear, beacons, antennas, pitot tubes
    o += [rect(865, 262, 6, 30, GREY, N, .8), path('M868 272 L878 282', 'none', GREY, 2.2),
          circ(868, 298, 12, DARK, N, 1), circ(868, 298, 4.5, LG, N, .8),
          light(470, 174, RED, 3), light(540, 286, RED, 2.6),
          poly([(596, 176), (604, 160), (610, 160), (606, 176)], GREY, N, .8), poly([(698, 176), (703, 166), (707, 166), (705, 176)], GREY, N, .8),
          poly([(758, 270), (763, 280), (767, 280), (765, 270)], GREY, N, .8),
          path('M914 222 L930 224 M913 228 L928 231', 'none', N, 1.6),
          text(16, 330, 'dashed: hidden from view', 11, fill='#F3F0E8'), '</svg>']
    return ''.join(o)


# ====================================================================== top view
CY = 170


def LE(d):
    return 543 - (d - 18) * 0.5252


def TE(d):
    return 488 - (d - 18) * (3.5 / 39) if d <= 57 else 484.5 - (d - 57) * 0.295


def Y(d, side):
    return CY - d if side < 0 else CY + d


def strip(d0, d1, edge, off0, off1, side, steps=6):
    """A band along an edge function between spans d0 and d1, from edge+off0 to edge+off1 (x)."""
    ds = [d0 + (d1 - d0) * i / steps for i in range(steps + 1)]
    a = [(edge(d) + off0, Y(d, side)) for d in ds]
    b = [(edge(d) + off1, Y(d, side)) for d in reversed(ds)]
    return a + b


def wing_pts(side):
    return [(LE(18), Y(18, side)), (LE(157), Y(157, side)), (TE(157), Y(157, side)), (TE(57), Y(57, side)), (TE(18), Y(18, side))]


def stab_pts(side):
    return [(398, Y(12, side)), (373.6, Y(56, side)), (361.6, Y(56, side)), (366, Y(12, side))]


TOPFUS = 'M672 170 C672 160 664 152 644 152 L392 152 C368 152 340 162 331 166 L331 174 C340 178 368 188 392 188 L644 188 C664 188 672 180 672 170 Z'


def top():
    o = ['<svg class="sk-turn" viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">',
         f'<rect class="sk-bg" x="0" y="0" width="1000" height="340" fill="{CONCRETE}"></rect>',
         '<path class="sk-bg" d="' + ''.join(f'M{x} 0 V340 ' for x in range(50, 1000, 100)) + ''.join(f'M0 {y} H1000 ' for y in (20, 120, 220, 320))
         + '" stroke="#B3BBBE" stroke-width="1.2"></path>',
         '<path class="sk-bg" d="M0 170 H1000" stroke="#E2B13C" stroke-width="3"></path>']
    # shadow
    sh = ''.join(poly(wing_pts(s), '#000', 'none', 0) + poly(stab_pts(s), '#000', 'none', 0) for s in (-1, 1)) + path(TOPFUS, '#000', 'none', 0)
    o.append(f'<g class="sk-bg" transform="translate(12 14)" opacity=".13">{sh}</g>')
    for s in (-1, 1):
        o += [poly(stab_pts(s), WING, N, 1.2), poly([(375.6, Y(12, s)), (365.2, Y(56, s)), (361.6, Y(56, s)), (366, Y(12, s))], SURF, N, .9)]
    for s in (-1, 1):
        o += [poly(wing_pts(s), WING, N, 1.4)]
        o += [poly(strip(24, 46, LE, 0, -6, s, 3), SURF, N, .8), poly(strip(60, 152, LE, 0, -6, s), SURF, N, .8)]
        o += [poly(strip(18, 57, TE, 0, 13, s, 3), SURF, N, .8), poly(strip(58, 118, TE, 0, 10, s, 4), SURF, N, .8),
              poly(strip(120, 152, TE, 0, 8, s, 3), SURF2, N, .8)]
        for d0, d1 in ((36, 48), (50, 62), (66, 78), (82, 94), (98, 110)):
            o.append(poly(strip(d0, d1, TE, 14, 23, s, 2), '#B9C3C9', N, .7))
        ty = Y(157, s)
        o.append(path(f'M471 {f(ty + s * -1)} L452 {f(ty - s * 3)} L446 {f(ty - s * 2)} L456 {f(ty + s * -1)} Z', FIN2, N, .8))   # winglet
    # fuel tanks, drawn on the right wing only (dashed: inside the wing)
    ds = [18 + i * 122 / 8 for i in range(9)]
    tank = [(LE(d) - 7, Y(d, 1)) for d in ds] + [(TE(d) + (15 if d <= 57 else 12), Y(d, 1)) for d in reversed(ds)]
    o.append(poly(tank, '#E2B13C', GREY, 1.2, f' fill-opacity=".25" {DASH}'))
    # engines: the part ahead of the wing is seen, the rest is under the wing (dashed)
    for s in (-1, 1):
        y0, y1 = Y(63, s), Y(41, s)
        top_, bot = min(y0, y1), max(y0, y1)
        o += [rect(507, top_, 47, 22, 'none', GREY, 1.1, 6, ' ' + DASH),
              path(f'M{f(LE(63))} {f(y0)} L548 {f(y0)} Q554 {f(y0)} 554 {f(y0 - s * 6)} L554 {f(y1 + s * 6)} Q554 {f(y1)} 548 {f(y1)} L{f(LE(41))} {f(y1)} Z', NAC, N, 1.2),
              path(f'M551 {f(top_ + 2)} L551 {f(bot - 2)}', 'none', LIP, 2.4)]
    # fuselage, fin, windows, lights
    o += [path(TOPFUS, SKIN, N, 1.5), '<path d="M400 170 H640" stroke="#E3E7E9" stroke-width="10" stroke-linecap="round"></path>',
          rect(492, 156, 44, 28, 'none', GREY, 1.1, 3, ' ' + DASH),
          path('M398 170 Q370 164 336 168 L336 172 Q370 176 398 170 Z', FIN, N, 1), path('M352 166.6 L352 173.4', 'none', '#7F98A8', 1),
          path('M650 157 Q660 159 664 165 L658 166 Q654 161 648 160 Z', INK, 'none', 0), path('M650 183 Q660 181 664 175 L658 174 Q654 179 648 180 Z', INK, 'none', 0),
          light(560, 170, RED, 2.8), light(LE(157) - 2, Y(157, -1) + 1, RED), light(LE(157) - 2, Y(157, 1) - 1, GREEN), light(331, 170, WHITE, 2.6),
          f'<g {FONT} font-weight="800" font-size="11" letter-spacing="2" fill="{GREY}">{circ(706, 26, 4, RED, "none", 0)}<text x="716" y="30">LEFT</text>'
          f'{circ(706, 316, 4, GREEN, "none", 0)}<text x="716" y="320">RIGHT</text></g>',
          text(16, 330, 'dashed: hidden from view', 11), badge('TOP VIEW', 'from above, nose to the right', 'top'), '</svg>']
    return ''.join(o)


# ====================================================================== front and rear views
def wing_y(x):
    """Upper and lower surface of the wing at x (viewer's coordinates), dihedral included."""
    dx = abs(x - 500) - 30
    return 250 - dx / 398 * 30, 266 - dx / 398 * 40


def end(rear):
    k = KEY + ('R' if rear else 'F')
    o = ['<svg class="sk-turn" viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">', sky(k, 314),
         '<path class="sk-bg" d="M497 318 V340 M503 318 V340" stroke="#F3F0E8" stroke-width="2"></path>']
    # fin (from behind: the rudder's trailing edge) and horizontal stabiliser, behind the fuselage
    o.append(poly([(496, 180), (498.5, 32), (501.5, 32), (504, 180)], FIN2 if rear else FIN, N, 1.1))
    for s in (-1, 1):
        o.append(poly([(500, 208), (500 + s * 148, 196), (500 + s * 148, 201), (500, 216)], WING, N, 1))
        if rear:
            o.append(poly([(500 + s * 50, 211), (500 + s * 148, 199), (500 + s * 148, 201), (500 + s * 50, 215.5)], SURF, N, .7))
    # wings and winglets
    for s in (-1, 1):
        o.append(poly([(500 + s * 30, 250), (500 + s * 428, 220), (500 + s * 428, 226), (500 + s * 30, 266)], WING, N, 1.3))
        o.append(poly([(500 + s * 428, 222), (500 + s * 442, 166), (500 + s * 437, 165), (500 + s * 424, 222)], WING, N, 1.1))
        if rear:
            for xa, xb, c in ((45, 300, SURF), (310, 405, SURF2)):
                a, b = 500 + s * xa, 500 + s * xb
                (ua, la), (ub, lb) = wing_y(a), wing_y(b)
                o.append(poly([(a, la - 6), (b, lb - 4), (b, lb), (a, la)], c, N, .8))
            for xc in (130, 210, 285):
                cx = 500 + s * xc
                o.append(f'<ellipse cx="{f(cx)}" cy="{f(wing_y(cx)[1] + 5)}" rx="4.5" ry="8" fill="{WING}" stroke="{N}" stroke-width=".9"></ellipse>')
    # pylons and engines
    for cx in (362, 638):
        o.append(rect(cx - 6, 250, 12, 10, '#B9C3C9', N, 1))
        o.append(circ(cx, 284, 26, NAC, N, 1.5))
        if rear:
            o += [circ(cx, 284, 19, GREY, N, 1), circ(cx, 284, 11, LIP, N, 1), circ(cx, 284, 8, DARK, N, .8), circ(cx, 284, 4.5, '#B9C3C9', N, .8)]
        else:
            blades = ''.join(f'<path d="M{f(cx + 6 * math.cos(a))} {f(284 + 6 * math.sin(a))} Q{f(cx + 14 * math.cos(a + .12))} {f(284 + 14 * math.sin(a + .12))} '
                             f'{f(cx + 19.5 * math.cos(a + .32))} {f(284 + 19.5 * math.sin(a + .32))}" stroke="#9FB0BA" stroke-width="3" fill="none" stroke-linecap="round"></path>'
                             for a in (i * math.pi / 9 for i in range(18)))
            o += [circ(cx, 284, 22, LIP, N, 1), circ(cx, 284, 20, DARK, N, .8),
                  f'<g class="sk-prop" style="transform-origin: {cx}px 284px">{blades}{circ(cx, 284, 6, "#E2E6E3", N, .8)}'
                  f'<path d="M{cx - 3} 284 a3 3 0 0 1 6 0" fill="none" stroke="{DARK}" stroke-width="1.2"></path></g>']
    # belly fairing, fuselage and its details
    o += [f'<ellipse cx="500" cy="266" rx="56" ry="14" fill="#E2E6E3" stroke="{N}" stroke-width="1.2"></ellipse>',
          circ(500, 225, 47, '#EEF0EE' if rear else SKIN, N, 1.6)]
    if rear:
        o += [circ(500, 207, 32, '#E4E8EA', '#B9C3C9', 1), circ(500, 204, 19, '#D5DBDF', '#AEBBC3', 1), circ(500, 201, 7, DARK, N, 1),
              light(500, 213, WHITE, 2.4)]
    else:
        o += [f'<ellipse cx="500" cy="240" rx="30" ry="26" fill="#D9DEE1" stroke="{GREY}" stroke-width=".9"></ellipse>',
              poly([(482, 197), (498, 197), (498, 208), (480, 209)], INK, N, .8), poly([(502, 197), (518, 197), (520, 209), (502, 208)], INK, N, .8),
              poly([(466, 200), (479, 198), (478, 209), (462, 211)], INK, N, .8), poly([(521, 198), (534, 200), (538, 211), (522, 209)], INK, N, .8),
              path('M455 232 L446 233 M545 232 L554 233', 'none', N, 1.6)]
    # landing gear
    o += [rect(497, 272, 6, 22, GREY, N, .8), rect(488, 292, 8, 22, DARK, N, .8, 3), rect(504, 292, 8, 22, DARK, N, .8, 3)]
    for gx in (409, 591):
        o += [rect(gx - 3, wing_y(gx)[1] - 2, 6, 296 - wing_y(gx)[1], GREY, N, .8), rect(gx - 14, 290, 9, 24, DARK, N, .8, 3), rect(gx + 5, 290, 9, 24, DARK, N, .8, 3)]
    # beacons and navigation lights: red on the left wingtip, green on the right
    lx, rx = (72, 928)
    o += [light(500, 177, RED, 2.8), light(500, 281, RED, 2.6),
          light(lx, 223, RED if rear else GREEN), light(rx, 223, GREEN if rear else RED),
          sides(300, 700, rear),
          badge('REAR VIEW', 'from behind, looking forward', 'rear') if rear else badge('FRONT VIEW', 'from ahead, looking aft', 'front'), '</svg>']
    return ''.join(o)


# ====================================================================== parts
# (n, name, purpose, side spot) ; side spot = (x, y, w, h, balloon, leader end or None)
PARTS = [
    (1, 'Radome', 'The nose cone. It is made of a material that radio waves pass through, because the weather radar sits behind it and looks ahead for storms.',
     (926, 204, 26, 58, (940, 234), None)),
    (2, 'Flight deck', 'Where the two pilots sit; on small aircraft it is called the cockpit. The big windows give a view ahead and to the sides, and the screens in front of the pilots show the instruments, the route and the engines.',
     (862, 182, 64, 26, (888, 195), None)),
    (3, 'Pitot tubes', 'Small tubes pointing into the airflow. The air rammed into them tells the instruments how fast the aircraft is moving through the air. They are heated, so ice cannot block them.',
     (906, 216, 26, 18, (925, 150), (918, 225))),
    (4, 'Avionics bay', 'A room under the flight deck full of electronics: the flight computers, radios and navigation units. Engineers reach it through a hatch in the belly.',
     (866, 224, 40, 32, (886, 240), None)),
    (5, 'Nose landing gear', 'Two small wheels under the nose. The pilots steer them with a small handwheel, the tiller, while taxiing. After take-off the leg folds forward into a bay and doors close over it.',
     (852, 262, 32, 48, (868, 280), None)),
    (6, 'Forward passenger door', 'The main door, on the left side, where passengers board from a jet bridge or stairs. It is a plug door: the cabin pressure pushes it into its frame, so it cannot be opened in flight. An escape slide is packed inside it.',
     (808, 184, 28, 54, (822, 222), None)),
    (7, 'Passenger cabin', 'Seats for about 150 to 240 passengers, usually six in a row with one aisle down the middle. That single aisle is what makes this a narrow-body airliner.',
     (262, 196, 534, 22, (700, 207), None)),
    (8, 'Galley', 'The aircraft\'s kitchen, where the cabin crew heat the meals and keep the trolleys, drinks and ice. The toilets are next to the galleys, at the front and at the back of the cabin.',
     (237, 180, 28, 52, (251, 192), None)),
    (9, 'Overwing emergency exits', 'Small doors above the wing. In an emergency the passengers climb out onto the wing and slide down to the ground. Whoever sits next to them must be able to open them.',
     (492, 192, 40, 32, (513, 209), None)),
    (10, 'Rear passenger door', 'The door at the back of the cabin. Passengers can board through it at the same time as through the front door, and the caterers use the doors on the right side to load the galleys.',
     (208, 182, 30, 54, (224, 214), None)),
    (11, 'Forward cargo hold', 'The baggage hold under the cabin floor, ahead of the wing. Bags are loaded loose or in containers through a door on the right side.',
     (716, 234, 98, 36, (765, 252), None)),
    (12, 'Aft cargo hold', 'A second hold behind the wing, for more bags, mail and freight. It is heated and pressurised, so animals can travel there too.',
     (260, 234, 132, 36, (330, 252), None)),
    (13, 'Fuselage', 'The long tube that is the body of the aircraft. Its thin skin of aluminium alloy is held in shape by ring-shaped frames and by stringers along its length. In flight it is pressurised, like a balloon.',
     (540, 214, 100, 22, (590, 225), None)),
    (14, 'Wing', 'Makes the lift that holds the aircraft up: its shape speeds up the air flowing over the top, which lowers the pressure there. It is swept back, so the aircraft can fly fast without the air over the wing reaching the speed of sound.',
     (440, 236, 130, 28, (470, 250), None)),
    (15, 'Winglet', 'The upturned tip of the wing. It weakens the swirl of air that spills round the tip, the wingtip vortex, which cuts drag and saves a few percent of the fuel.',
     (390, 176, 32, 50, (404, 200), None)),
    (16, 'Engine (turbofan)', 'A jet engine with a big fan at the front. Most of the air the fan pushes flows round the core of the engine, not through it: it gives most of the thrust, and makes the engine quieter and thriftier.',
     (650, 254, 68, 52, (684, 280), None)),
    (17, 'Engine pylon', 'The strut that hangs the engine under the wing. It carries the engine\'s weight and thrust into the wing, and the fuel pipes, wires and air ducts run through it.',
     (600, 238, 90, 18, (650, 247), None)),
    (18, 'Thrust reverser', 'After landing, part of the cowling slides back and blocker doors turn the air from the fan forward. The reversed air helps the brakes slow the aircraft down on the runway.',
     (600, 258, 50, 40, (625, 278), None)),
    (19, 'Exhaust nozzle', 'Where the hot gas from the core of the engine leaves at high speed, inside the ring of cooler air from the fan. The cone in the middle, the exhaust plug, smooths the flow.',
     (558, 268, 42, 24, (580, 280), None)),
    (20, 'Main landing gear', 'Two legs, each with two wheels and strong brakes, that carry most of the weight on the ground. Shock absorbers in the legs soften the landing, and after take-off the legs fold sideways into the belly.',
     (488, 262, 34, 48, (505, 280), None)),
    (21, 'Wing-to-body fairing', 'A smooth cover where the wings meet the fuselage. It cuts drag, and behind it sit the air-conditioning packs and the bays of the main landing gear.',
     (396, 268, 90, 16, (440, 276), None)),
    (22, 'Leading-edge slats', 'Panels on the front edge of the wing that slide forward and down for take-off and landing. They let the wing fly slower without stalling.', None),
    (23, 'Flaps', 'Large panels on the back edge of the wing that slide back and down. They make the wing bigger and more curved, so it gives more lift at low speed. Fully out for landing, they also add drag.', None),
    (24, 'Ailerons', 'Hinged surfaces near the wingtips that move in opposite directions, one up and one down. That tilts the wings, so the aircraft rolls into a turn.', None),
    (25, 'Spoilers', 'Panels on top of the wing that rise into the airflow. In flight they spoil some of the lift, to slow down or to help the ailerons roll the aircraft. On the runway they all go up, so the weight presses on the wheels and the brakes work better.', None),
    (26, 'Fuel tanks', 'The fuel is not kept in separate containers: the sealed wing box itself is the tank, with a centre tank under the cabin floor. Pumps feed the fuel to the engines.', None),
    (27, 'Horizontal stabiliser', 'The small wing at the tail. It keeps the nose from pitching up and down by itself. The whole stabiliser can be tilted slowly to trim the aircraft, so the pilots do not have to keep pushing or pulling.', None),
    (28, 'Elevators', 'Hinged surfaces on the back of the horizontal stabiliser. When the pilot pulls back, they go up, the tail goes down and the nose rises: the aircraft pitches up.', None),
    (29, 'Vertical stabiliser (fin)', 'The tall fin at the tail. Like the feathers on an arrow, it keeps the aircraft pointing into the airflow, so it does not swing from side to side.',
     (140, 64, 66, 100, (172, 112), None)),
    (30, 'Rudder', 'The hinged back part of the fin, moved with pedals. It swings the nose left or right (yaw). Pilots need it most when landing in a crosswind, or if an engine fails.',
     (102, 50, 34, 120, (120, 120), None)),
    (31, 'Auxiliary power unit (APU)', 'A small jet engine in the tail cone. On the ground it makes electricity and compressed air for the air conditioning, and it starts the main engines. Its exhaust leaves at the very tip of the tail.',
     (58, 192, 66, 22, (96, 203), None)),
    (32, 'Aft pressure bulkhead', 'A dome-shaped wall that closes the back of the pressurised cabin. Behind it, the tail is not pressurised.',
     (184, 180, 20, 62, (193, 228), None)),
    (33, 'Flight recorders', 'The two "black boxes", which are bright orange so they can be found: one records the flight data, the other the voices and sounds on the flight deck. They sit in the tail, which usually suffers least in a crash.',
     (140, 200, 36, 24, (158, 212), None)),
    (34, 'Anti-collision beacons', 'Flashing red lights on top of and under the fuselage. They are switched on just before the engines start, to warn the ground crew, and stay on for the whole flight.',
     (460, 164, 20, 16, (470, 140), (470, 174))),
    (35, 'Navigation lights', 'A red light on the left wingtip, a green one on the right and a white one at the tail, the same colours as on a ship. At night they show other pilots which way the aircraft is heading.', None),
    (36, 'Antennas', 'Blade-shaped antennas on top of and under the fuselage, for the radios, the transponder that answers the radar of air traffic control, satellite navigation and the collision avoidance system.',
     (592, 156, 22, 22, (612, 132), (601, 168))),
]
DESC = {n: p for n, _, p, _ in PARTS}

# Views: (n, x, y, w, h, balloon, leader end or None, text for this view or None for the side view's)
TOP = [
    (2, 640, 154, 34, 32, (740, 140), (656, 163), None),
    (13, 560, 158, 70, 26, (598, 178), None, None),
    (34, 552, 162, 16, 16, (620, 146), (560, 170), None),
    (14, 512, 132, 16, 18, (620, 112), (520, 141), None),
    (16, 507, 107, 47, 22, (620, 76), (540, 118), None),
    (22, 476, 30, 26, 40, (620, 40), (490, 50), None),
    (15, 444, 4, 30, 14, (400, 18), (458, 11), None),
    (24, 457, 22, 18, 26, (420, 52), (466, 35), None),
    (25, 490, 72, 18, 32, (425, 90), (499, 88), None),
    (23, 488, 114, 14, 38, (430, 128), (495, 133), None),
    (27, 364, 120, 26, 34, (330, 100), (380, 140), None),
    (29, 340, 165, 58, 10, (300, 170), (372, 170), None),
    (28, 360, 190, 14, 40, (320, 240), (366, 205), 'Hinged surfaces on the back of the horizontal stabiliser. When the pilot pulls back, they go up, the tail goes down and the nose rises: the aircraft pitches up.'),
    (26, 476, 196, 44, 84, (620, 250), (500, 232), None),
    (35, 458, 318, 20, 16, (560, 322), (468, 326), 'From above, the red light is on the left wingtip and the green one on the right; a white light shines from the tail. At night they show other pilots which way the aircraft is heading.'),
]
FRONT = [
    (29, 490, 40, 20, 130, (500, 110), None, None),
    (2, 460, 194, 80, 18, (500, 203), None, None),
    (1, 474, 216, 52, 48, (500, 248), None, None),
    (13, 526, 214, 20, 36, (536, 232), None, 'Seen from the front, the fuselage is almost round: a circle is the best shape to hold the cabin pressure. It is about 4 metres wide, just enough for six seats and an aisle.'),
    (5, 486, 272, 28, 42, (500, 296), None, None),
    (14, 150, 224, 200, 26, (250, 240), None, 'From the front you can see that the wings slope up from the root to the tip. This upward angle, the dihedral, makes the aircraft roll back level by itself when a gust tips it.'),
    (15, 918, 162, 28, 62, (932, 196), None, None),
    (35, 60, 214, 22, 18, (110, 190), (72, 223), 'From ahead, the green light on the right wingtip is on your left, and the red light on the left wingtip is on your right. Seeing red and green together means the aircraft is coming towards you.'),
    (16, 610, 258, 56, 52, (638, 284), None, 'From the front the big fan fills the mouth of the engine. Its wide blades suck in a huge amount of air; most of it flows round the core, and the rest is squeezed, burnt with fuel and blown out through the turbines.'),
    (17, 350, 244, 24, 16, (362, 214), (362, 255), None),
    (20, 574, 258, 36, 56, (592, 286), None, None),
    (27, 548, 190, 100, 22, (610, 201), None, None),
    (34, 490, 170, 20, 12, (440, 150), (500, 177), None),
]
REAR = [
    (30, 490, 40, 20, 130, (500, 110), None, 'From behind you look at the trailing edge of the fin, which is the rudder. When it swings to one side, the tail is pushed the other way and the nose yaws.'),
    (31, 486, 188, 28, 26, (500, 201), None, None),
    (13, 526, 214, 20, 36, (536, 234), None, 'From behind, the fuselage narrows into the tail cone. Its tip holds the exhaust of the APU and the white tail light.'),
    (27, 352, 190, 100, 22, (390, 202), None, None),
    (28, 548, 190, 100, 22, (610, 201), None, 'From behind you see the elevators along the back edge of the horizontal stabiliser. Raised, they push the tail down and the nose up.'),
    (23, 205, 236, 240, 22, (330, 245), None, 'From behind you see the flaps along the inner part of the trailing edge. The bulges under the wing, called canoes, cover the tracks that the flaps slide out on.'),
    (24, 95, 222, 95, 16, (142, 229), None, 'Near the wingtips, the ailerons. When one goes up the other goes down, so one wing loses lift, the other gains it, and the aircraft rolls.'),
    (19, 610, 258, 56, 52, (638, 284), None, 'From behind you see two rings: the wide outer one blows out the cool air from the fan, the inner one the hot gas from the core, round the exhaust plug.'),
    (20, 390, 258, 36, 56, (408, 288), None, None),
    (15, 918, 162, 28, 62, (932, 196), None, None),
    (34, 490, 170, 20, 12, (440, 150), (500, 177), None),
    (35, 60, 214, 22, 18, (110, 190), (72, 223), 'From behind, the red light on the left wingtip is on your left and the green one on your right, with the white tail light in the middle. Seeing only a white light means the aircraft is flying away from you.'),
]
VIEWS = {'top': TOP, 'front': FRONT, 'rear': REAR}

# ====================================================================== glossary
TERMS = [
    ('nose-tail', 'Directions', 'Nose and tail', 'The front end of an aircraft is the nose; the back end, with the fin and the horizontal stabiliser, is the tail.', [KEY, 'side', 1], ['nose', 'tail']),
    ('left-right', 'Directions', 'Left and right', 'Always as seen by the pilots, facing forward. The left wingtip shows a red light and the right one a green light; some pilots say port and starboard, like sailors.', [KEY, 'front', 35], ['left side', 'right side', 'left wingtip', 'right wingtip']),
    ('leading-trailing', 'Directions', 'Leading and trailing edge', 'The front edge of a wing, which meets the air first, is the leading edge; the back edge is the trailing edge. The same words are used for the tail surfaces.', [KEY, 'top', 22], ['front edge', 'back edge', 'leading edge', 'trailing edge']),
    ('fuselage', 'Airframe', 'Fuselage', 'The body of the aircraft: the long tube that carries the crew, the passengers and the cargo. The wings and the tail are joined to it.', [KEY, 'side', 13], ['fuselage']),
    ('narrow-body', 'Airframe', 'Narrow-body', 'An airliner with one aisle in the cabin, usually with up to six seats in a row. A wide-body airliner has two aisles and up to ten seats in a row.', [KEY, 'side', 7], ['narrow-body', 'aisle']),
    ('frames-stringers', 'Airframe', 'Frames and stringers', 'The skeleton of the fuselage: ring-shaped frames about half a metre apart, and stringers running along its length. Together they stop the thin skin from buckling.', [KEY, 'side', 13], ['frames', 'stringers', 'skin']),
    ('empennage', 'Airframe', 'Empennage', 'The tail unit: the fin with the rudder and the horizontal stabiliser with the elevators. The word comes from the French for the feathers on an arrow.', [KEY, 'side', 29], ['empennage', 'tail unit', 'feathers']),
    ('wing-box', 'Airframe', 'Wing box', 'The strong core of the wing: a front and a rear spar joined by ribs and by the upper and lower skins. Sealed, it also serves as the fuel tank.', [KEY, 'top', 26], ['wing box', 'spars']),
    ('bulkhead', 'Airframe', 'Pressure bulkhead', 'A wall across the fuselage that closes off the pressurised part. The one at the back is dome-shaped, so it can carry the pressure with thin material.', [KEY, 'side', 32], ['bulkhead']),
    ('lift', 'Wings and controls', 'Lift', 'The upward force made by the wings as air flows over them. More speed, a bigger wing or a steeper angle gives more lift, until the wing stalls.', [KEY, 'side', 14], ['lift']),
    ('drag', 'Wings and controls', 'Drag', 'The force of the air holding the aircraft back. The thrust of the engines has to overcome it.', None, ['drag']),
    ('stall', 'Wings and controls', 'Stall', 'When the wing meets the air at too steep an angle, the airflow breaks away from its top and the lift suddenly drops. It has nothing to do with the engines stopping.', [KEY, 'top', 22], ['stalling', 'stall']),
    ('sweep', 'Wings and controls', 'Sweep', 'Wings angled back from root to tip. Sweep delays the shock waves that form when the air over the wing nears the speed of sound, so the aircraft can cruise faster.', [KEY, 'top', 14], ['swept', 'sweep']),
    ('dihedral', 'Wings and controls', 'Dihedral', 'The upward angle of the wings from root to tip, seen from the front. It helps the aircraft roll back level by itself.', [KEY, 'front', 14], ['dihedral']),
    ('high-lift', 'Wings and controls', 'Slats and flaps', 'Panels that change the shape of the wing for take-off and landing: slats at the front edge, flaps at the back. With them the wing gives enough lift at low speed.', [KEY, 'top', 23], ['slats', 'flaps']),
    ('roll-pitch-yaw', 'Wings and controls', 'Roll, pitch and yaw', 'The three ways an aircraft turns: roll tilts the wings, pitch raises or lowers the nose, yaw swings the nose left or right. Ailerons, elevators and rudder control them.', [KEY, 'rear', 30], ['rolls', 'roll', 'pitches', 'pitching', 'yaw', 'yaws']),
    ('control-surfaces', 'Wings and controls', 'Control surfaces', 'The hinged parts the pilots move to steer the aircraft: the ailerons, the elevators and the rudder.', [KEY, 'top', 24], ['ailerons', 'elevators', 'rudder']),
    ('trim', 'Wings and controls', 'Trim', 'Setting the aircraft so it flies steadily by itself, without the pilot holding the controls. Airliners trim by slowly tilting the whole horizontal stabiliser.', [KEY, 'rear', 27], ['trim']),
    ('winglet', 'Wings and controls', 'Winglet', 'An upturned wingtip that weakens the wingtip vortex and so saves fuel. Large curved ones are also called sharklets or blended winglets.', [KEY, 'front', 15], ['winglet', 'wingtip vortex']),
    ('turbofan', 'Engines', 'Turbofan', 'A jet engine with a large fan in front, driven by a turbine at the back. Almost every airliner uses them.', [KEY, 'side', 16], ['turbofan', 'jet engine']),
    ('bypass', 'Engines', 'Bypass ratio', 'How much of the air from the fan flows round the core of a turbofan for every part that goes through it. The newest airliner engines have a ratio of 10 to 12: quieter and thriftier.', [KEY, 'front', 16], ['round the core', 'bypass']),
    ('thrust', 'Engines', 'Thrust', 'The push of the engines. A jet engine throws a large mass of air backwards, and the reaction pushes the aircraft forward.', [KEY, 'side', 16], ['thrust']),
    ('nacelle', 'Engines', 'Nacelle', 'The streamlined casing round an engine. Its panels, the cowlings, open like doors for maintenance.', [KEY, 'side', 16], ['nacelle', 'cowling', 'cowlings']),
    ('apu', 'Engines', 'APU', 'Auxiliary power unit: a small gas turbine in the tail that powers the aircraft on the ground and starts the main engines.', [KEY, 'side', 31], ['APU']),
    ('landing-gear', 'Systems', 'Landing gear', 'The wheels, legs, brakes and shock absorbers that the aircraft stands on. After take-off it folds into bays in the belly to cut drag.', [KEY, 'side', 20], ['landing gear']),
    ('pressurisation', 'Systems', 'Pressurisation', 'Air is pumped into the cabin so the pressure inside stays like on a mountain about 2,400 m high, while at 11,000 m the air outside is far too thin to breathe.', [KEY, 'side', 32], ['pressurised', 'pressure']),
    ('packs', 'Systems', 'Air-conditioning packs', 'Units that cool the hot compressed air taken from the engines or the APU and send it into the cabin. They also keep the cabin pressurised.', [KEY, 'side', 21], ['air-conditioning packs', 'air conditioning']),
    ('avionics', 'Systems', 'Avionics', 'All the electronics of an aircraft: flight computers, autopilot, radios, navigation and displays. The word comes from aviation electronics.', [KEY, 'side', 4], ['avionics', 'electronics']),
    ('pitot', 'Systems', 'Pitot tube', 'A tube facing into the airflow. Together with small static ports on the side of the fuselage, it measures the air pressure from which the instruments work out the airspeed and the altitude.', [KEY, 'side', 3], ['pitot']),
    ('recorders', 'Systems', 'Flight recorders', 'The "black boxes": a flight data recorder and a cockpit voice recorder, built to survive a crash so investigators can find out what happened.', [KEY, 'side', 33], ['black boxes', 'flight data']),
    ('transponder', 'Systems', 'Transponder', 'A radio that answers the radar of air traffic control with the aircraft\'s code and altitude, so its label appears on the controller\'s screen.', [KEY, 'side', 36], ['transponder']),
    ('tcas', 'Systems', 'Collision avoidance (TCAS)', 'A system that listens to the transponders of nearby aircraft. If one comes too close, it tells the pilots to climb or descend.', [KEY, 'side', 36], ['collision avoidance']),
    ('weather-radar', 'Systems', 'Weather radar', 'A radar in the nose that shows storms and heavy rain ahead, so the pilots can fly round them.', [KEY, 'side', 1], ['weather radar']),
    ('escape-slide', 'Airport and safety', 'Escape slide', 'An inflatable slide packed in each door. In an emergency it unfolds in a few seconds; some also serve as rafts on water.', [KEY, 'side', 6], ['escape slide']),
    ('jet-bridge', 'Airport and safety', 'Jet bridge', 'A movable, covered walkway from the terminal to the door of the aircraft.', [KEY, 'side', 6], ['jet bridge']),
    ('taxiing', 'Airport and safety', 'Taxiing', 'Moving the aircraft on the ground under its own power, between the stand and the runway.', [KEY, 'side', 5], ['taxiing', 'taxi']),
    ('mach', 'Size and speed', 'Mach number', 'Speed as a share of the speed of sound. Airliners cruise at about Mach 0.78 to 0.85, some 830 to 900 km/h at cruising height.', None, ['mach', 'speed of sound']),
    ('wingspan', 'Size and speed', 'Wingspan', 'The distance from one wingtip to the other. It decides which gates and taxiways an aircraft can use.', [KEY, 'top', 14], ['wingspan']),
    ('mtow', 'Size and speed', 'MTOW', 'Maximum take-off weight: the most the aircraft may weigh at take-off, with passengers, cargo and fuel.', None, ['MTOW']),
]


# ====================================================================== entry and install
def entry():
    spots = []
    for n, name, p, sp in PARTS:
        if sp:
            x, y, w, h, b, to = sp
            spots.append([n, 3, x, y, w, h, p, list(b)] + ([list(to)] if to else []))
    # bigger areas first, so a small part on top of a big one stays clickable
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
    facts = [['Length', 'about 33 to 45 m'], ['Wingspan', 'about 34 to 36 m'], ['Height', 'about 12 m'], ['Passengers', 'about 150 to 240'],
             ['Engines', 'two turbofans'], ['Cruise speed', 'about 830 km/h (Mach 0.78)'], ['Range', 'about 5,000 to 7,000 km'],
             ['MTOW', 'about 70 to 90 t'], ['Examples', 'Airbus A320 family, Boeing 737']]
    js = lambda v: json.dumps(v, ensure_ascii=False)
    return (f"{{ id: '{KEY}', /*views*/views: {json.dumps(views, ensure_ascii=False, separators=(',', ':'))},/*end*/ group: 'airliner', "
            f"label: {js('Narrow-body airliner')}, title: {js('Narrow-body airliner')}, kicker: {js('Airliners')},\n"
            f"  intro: {js('The workhorse of short and medium-haul routes: a jet with two engines under its wings and a single aisle down the cabin. It carries about 150 to 240 passengers and their bags on flights of up to about six hours.')},\n"
            f"  facts: {js(facts)},\n"
            f"  list: {js([x[1] for x in PARTS])},\n"
            "  spots: [\n" + ',\n'.join('  ' + js(z) for z in spots) + '] },')


def gloss_line(t):
    i, cat, term, d, see, kw = t
    js = '{ ' + ', '.join(f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in (('id', i), ('cat', cat), ('term', term), ('def', d)))
    if see:
        js += ', see: ' + json.dumps(see)
    return '  ' + js + ', kw: ' + json.dumps(kw, ensure_ascii=False) + ' },'


def check():
    bad = 0
    names = {n for n, *_ in PARTS}
    side_spots = [(n, sp) for n, _, _, sp in PARTS if sp]
    views = {'side': [(n, *sp[:4], sp[4], sp[5]) for n, sp in side_spots]}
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
    shown = {r[0] for rows in views.values() for r in rows}
    for n in names - shown:
        print('part on no drawing', n); bad += 1
    for t in TERMS:
        if t[4] and not any(r[0] == t[4][2] for r in views[t[4][1]]):
            print('glossary term points at a part not on that view', t[0], t[4]); bad += 1
    return bad


def install():
    s = open(P, encoding='utf-8').read()
    # drawings
    s = re.sub(r'<!--H:' + KEY + r'-->.*?<!--end H:' + KEY + r'-->\n', '', s, flags=re.S)
    block = ''.join(f'<sc-if value="{{{{is.{KEY}{suf}}}}}" hint-placeholder-val="{{{{ false }}}}">\n{svg}\n</sc-if>\n'
                    for suf, svg in (('', side()), ('F', end(False)), ('R', end(True)), ('T', top())))
    i = s.index('<!--end drawings-->')
    s = s[:i] + f'<!--H:{KEY}-->' + block + f'<!--end H:{KEY}-->\n' + s[i:]
    # entry
    s = re.sub(r'/\*H:' + KEY + r'\*/.*?/\*end H:' + KEY + r'\*/\n', '', s, flags=re.S)
    i = s.index('/*end craft*/')
    s = s[:i] + f'/*H:{KEY}*/' + entry() + f'/*end H:{KEY}*/\n' + s[i:]
    # glossary
    s = re.sub(r'  /\*G:' + KEY + r'\*/.*?/\*end G:' + KEY + r'\*/\n', '', s, flags=re.S)
    i = s.index('  /*end gloss*/')
    s = s[:i] + f'  /*G:{KEY}*/\n' + '\n'.join(gloss_line(t) for t in TERMS) + f'\n  /*end G:{KEY}*/\n' + s[i:]
    # words in the drawings
    m = re.search(r"const SVGT = \[(.*?)\];", s)
    have = json.loads('[' + m.group(1).replace("'", '"') + ']')
    words = have + [w for w in WORDS if w not in have]
    s = s[:m.start()] + 'const SVGT = [' + ', '.join("'" + w + "'" for w in words) + '];' + s[m.end():]
    # length, typical for the type
    m = re.search(r'const LEN = \{(.*?)\};', s)
    items = [x.strip() for x in m.group(1).split('],') if x.strip()]
    items = [x if x.endswith(']') else x + ']' for x in items if not x.startswith(KEY + ':')]
    items.append(f'{KEY}: [37.6]')
    s = s[:m.start()] + 'const LEN = { ' + ', '.join(items) + ' };' + s[m.end():]
    open(P, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    bad = check()
    install()
    print(f'{KEY} written: {len(PARTS)} parts, {sum(1 for p in PARTS if p[3])} on the side view, '
          + ', '.join(f'{len(r)} {v}' for v, r in VIEWS.items()) + f', {len(TERMS)} glossary terms' + (f'; {bad} problems' if bad else ''))
