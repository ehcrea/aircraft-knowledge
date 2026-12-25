"""How it works: landing gear and brakes (an-gear). Step 1 a main leg cut open, step 2 the legs folding into the belly,
seen from the front with the bay open, steps 3 to 5 an airliner slowing down on the runway with a close-up beside it,
step 6 a wheel and its brake cut through the axle.

Things that move together share one table of moments (SINK for the leg, FOLD for the folding), so that hinged parts
stay joined; the still picture (reduced motion) is the aircraft settled on its wheels, legs down, brakes on.

    python3 tools/drawings/lesson_gear.py
"""
import math
import random

from lessonkit import N, SKIN, WING, SURF, NAC, FIN, BLUE, RUST, ORANGE, YELLOW, GREY, GREEN, sky, cloud, labels, step_css, arrow, force, wrap_svg, install

OIL, GAS, TYRE, TAR, HOT = '#D9A441', '#DCEAF2', '#2A333A', '#9AA4A8', '#F07A2B'
CUT, DARK = '#C3CDD4', '#33495A'
SINK = [(0, 0), (12, 0), (34, 40), (56, 16), (72, 24), (88, 24), (100, 0)]      # % of the time, how far the aircraft has sunk
REST = 24
FOLD = [(0, 0), (16, 0), (20, 8), (24, 27), (28, 50), (32, 70), (36, 84), (40, 90), (62, 90), (66, 82), (71, 62), (76, 38), (81, 16), (85, 4), (88, 0), (100, 0)]


def P(d, fill='none', st=N, w=2.2, extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{st}" stroke-width="{w}" {extra}></path>'


def R(x, y, w, h, fill, rx=0, sw=2, st=N, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{sw}"' if sw else '') + f' {extra}></rect>'


def C(x, y, r, fill, sw=2, st=N, extra=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{sw}"' if sw else '') + f' {extra}></circle>'


def dots(seed, n, x0, y0, x1, y1, col=BLUE, r=2.6):
    rnd = random.Random(seed)
    return ''.join(f'<circle cx="{rnd.uniform(x0, x1):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{r}" fill="{col}"></circle>' for _ in range(n))


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    rad = lambda i, *st: f'<radialGradient id="{i}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{p[0]}"' if p else '') + '></stop>' for o, c, *p in st) + '</radialGradient>'
    tube = ((0, '#6F8290'), (.28, '#F4F7F8'), (.55, '#C2CDD4'), (1, '#64798A'))
    return ('<defs>' + lin('getube', 0, *tube) + lin('getubeh', 1, *tube)
            + lin('gechrome', 0, (0, '#8FA1AD'), (.25, '#FFFFFF'), (.5, '#DDE5E9'), (.8, '#A9B8C1'), (1, '#7D909D'))
            + lin('getread', 0, (0, '#141B20'), (.3, '#56626A'), (.6, '#333D44'), (1, '#12181D')) + lin('getreadh', 1, (0, '#141B20'), (.3, '#56626A'), (.6, '#333D44'), (1, '#12181D'))
            + lin('gebody', 1, (0, '#E3E8EA'), (.25, '#FFFFFF'), (.6, '#EEEDE7'), (1, '#A9B7BF')) + lin('getar', 1, (0, '#B3BBBE'), (1, '#7F8A90'))
            + lin('gewing', 1, (0, '#E2E8EB'), (1, '#9FB0BA')) + lin('geoil', 0, (0, '#B98328'), (.35, '#F0C468'), (1, '#BC8629'))
            + rad('getyre', (0, '#3A444B'), (.7, '#3A444B'), (.82, '#59656D'), (.93, '#2C353B'), (1, '#12181D')) + rad('gerim', (0, '#F4F7F8'), (.55, '#C9D3DA'), (1, '#7F929F'))
            + rad('gesmoke', (0, '#FFFFFF', .95), (.6, '#FFFFFF', .6), (1, '#FFFFFF', 0)) + rad('gefus', (0, '#FFFFFF'), (.7, '#F0EFEA'), (1, '#B4C0C7')) + rad('geglow', (0, '#FFC266', .95), (.5, '#F07A2B', .55), (1, '#F07A2B', 0)) + '</defs>')


def wheel(x, y, r, spin='ge-spin'):
    """A wheel from the side; the rim turns, so its holes show the speed."""
    holes = ''.join(C(round(x + r * .4 * math.cos(a), 1), round(y + r * .4 * math.sin(a), 1), round(r * .085, 1), DARK, 0) for a in (i * math.pi / 4 for i in range(8)))
    return (C(x, y, r, 'url(#getyre)', max(1.6, r * .03)) + f'<g class="{spin}" style="transform-origin: {x}px {y}px">' + C(x, y, round(r * .56, 1), 'url(#gerim)', max(1.2, r * .025)) + holes
            + P(f'M{x},{y - r * .56:.1f} V{y - r * .66:.1f}', w=max(1.4, r * .04), st='#C9D3DA') + '</g>' + C(x, y, round(r * .17, 1), GREY, max(1, r * .02)))


def rays(x, y, r, px, py):
    """Two dashed lines from the point (px, py) to the round close-up at (x, y) that enlarges it."""
    a = math.atan2(y - py, x - px)
    e = [(x + r * math.cos(a + s * 1.75), y + r * math.sin(a + s * 1.75)) for s in (-1, 1)]
    return ''.join(P(f'M{px},{py} L{ex:.0f},{ey:.0f}', w=1.6, extra='stroke-dasharray="6 5"') for ex, ey in e)


def close(x, y, r, inner, cid):
    """A round close-up at (x, y)."""
    return (f'<clipPath id="{cid}"><circle cx="{x}" cy="{y}" r="{r}"></circle></clipPath>'
            f'<g clip-path="url(#{cid})">{inner}</g>' + C(x, y, r, 'none', 4))


# ---- step 1: a main leg, cut open
LC = 280
A0, B0, ARM = (LC + 40, 228), (LC + 26, 326), 58


def links(s):
    """The angles (degrees) of the two torque links when the aircraft has sunk by s."""
    ax, ay, (bx, by) = A0[0], A0[1] + s, B0
    d = math.hypot(bx - ax, by - ay)
    base, off = math.atan2(by - ay, bx - ax), math.acos(d / 2 / ARM)
    ex, ey = ax + ARM * math.cos(base - off), ay + ARM * math.sin(base - off)
    return math.degrees(base - off), math.degrees(math.atan2(ey - by, ex - bx))


def link(x, y, cls):
    """One link, drawn pointing right from its hinge."""
    return (f'<g class="{cls}" style="transform-origin: {x}px {y}px">' + P(f'M{x},{y - 8} L{x + ARM},{y - 4.5} V{y + 4.5} L{x},{y + 8} Z', 'url(#getubeh)', w=1.8) + C(x + ARM, y, 5.5, CUT, 1.8) + '</g>' + C(x, y, 6.5, CUT, 1.8))


def leg():
    c = LC
    def tyre(x):
        return (R(x, 286, 54, 105, 'url(#getread)', 19, 2.4) + P(''.join(f'M{x + g},{289 if g in (17, 37) else 287} V{388 if g in (17, 37) else 390}' for g in (17, 27, 37)), st='#0D1317', w=2.6))
    brace = (P(f'M{c - 176},44 L{c - 108},104', st=N, w=17, extra='stroke-linecap="round"') + P(f'M{c - 176},44 L{c - 108},104', st='#B9C6CE', w=12, extra='stroke-linecap="round"')
             + P(f'M{c - 108},104 L{c - 40},164', st=N, w=17, extra='stroke-linecap="round"') + P(f'M{c - 108},104 L{c - 40},164', st='#D3DCE1', w=12, extra='stroke-linecap="round"') + C(c - 108, 104, 8, CUT) + C(c - 40, 164, 7, CUT))
    top = (P('M-10,-60 H640 C590,8 480,46 392,52 H200 C110,48 40,34 -10,20 Z', 'url(#gebody)', w=3) + P('M-10,4 C60,22 130,34 204,38 H388 C470,32 540,14 596,-20', st=GREY, w=1.6)
           + R(c - 58, 18, 116, 34, DARK, 6) + C(c - 42, 35, 7, CUT) + C(c + 42, 35, 7, CUT))
    outer = (R(c - 42, 46, 84, 196, 'url(#getube)', 7, 2.6) + R(c - 29, 60, 58, 182, GAS, 4, 1.6) + f'<g class="ge-gas">{dots(4, 20, c - 24, 66, c + 24, 124)}</g>'
             + R(c - 28, 158, 56, 84, 'url(#geoil)', 0, 0) + R(c - 28, 112, 56, 40, 'url(#geoil)', 0, 0, extra='class="ge-oil"')
             + P(f'M{c - 29},154 H{c - 8} M{c + 8},154 H{c + 29}', w=9) + R(c - 48, 226, 18, 18, CUT, 3) + R(c + 30, 226, 18, 18, CUT, 3))
    piston = (P(f'M{c - 3},126 H{c + 3} L{c + 6},212 H{c - 6} Z', '#EEF2F4', w=1.4) + R(c - 28, 204, 56, 12, CUT, 2) + R(c - 26, 214, 52, 126, 'url(#gechrome)', 3, 2.2))
    axle = (R(c - 34, 322, 68, 34, 'url(#getubeh)', 8) + R(c - 134, 330, 268, 18, 'url(#getubeh)', 6) + ''.join(R(c + s * 60 - 11, 306, 22, 66, 'url(#getubeh)', 4) for s in (-1, 1)) + tyre(c - 134) + tyre(c + 80))
    zx, zy, zr = 772, 206, 140
    zoom = (R(zx - zr, zy - zr, 2 * zr, 2 * zr, GAS, 0, 0) + f'<g class="ge-gas2">{dots(9, 44, zx - zr, zy - zr, zx + zr, zy - 82, r=4.4)}</g>'
            + R(zx - zr, zy - 70, 2 * zr, zr + 80, '#E3B355', 0, 0) + P(f'M{zx - zr},{zy - 70} H{zx + zr}', st='#B98328', w=3)
            + ''.join(f'<path class="flow" d="M{zx + s * a},{zy + 122} Q{zx + s * b},{zy + 74} {zx + s * 19},{zy + 20} Q{zx + s * 17},{zy - 24} {zx + s * c2},{zy - 58}" stroke="#FFFFFF" stroke-width="4" fill="none"></path>' for s in (-1, 1) for a, b, c2 in ((56, 20, 40), (104, 34, 84)))
            + f'<g class="ge-pin">' + P(f'M{zx - 5},{zy - 60} Q{zx},{zy - 68} {zx + 5},{zy - 60} L{zx + 15},{zy + 200} H{zx - 15} Z', 'url(#gechrome)', w=2.4) + '</g>'
            + ''.join(P(f'M{zx + s * 26},{zy + 6} L{zx + s * 34},{zy - 2} H{zx + s * zr} V{zy + 36} H{zx + s * 34} L{zx + s * 26},{zy + 28} Z', CUT, w=2.6) for s in (-1, 1)))
    return (R(0, 390, 1000, 50, 'url(#getar)', 0, 0) + P('M0,390 H1000', w=2) + f'<ellipse cx="{c}" cy="396" rx="180" ry="7" fill="{N}" opacity=".25"></ellipse>'
            + f'<g class="ge-sink">{brace}{top}{outer}</g>' + piston + link(*B0, 'ge-lk2') + f'<g class="ge-sink">{link(*A0, "ge-lk1")}</g>' + axle
            + rays(zx, zy, zr, c + 30, 166) + close(zx, zy, zr, zoom, 'gezm'))


# ---- step 2: the legs fold into the belly
FX, FY = 390, 222        # the middle of the aircraft and the height of the hinges
HX, RA, RP = -122, (-46, -30), 42    # hinge of the left leg; fixed end of the ram; where its rod pulls on the leg


def ram(deg):
    """The angle of the ram and the length between its ends when the left leg has turned inwards by deg."""
    a = math.radians(deg)
    x, y = HX + RP * math.sin(a), RP * math.cos(a)
    return math.degrees(math.atan2(y - RA[1], x - RA[0])), math.hypot(x - RA[0], y - RA[1])


def front():
    c = FX
    def main(s):
        p, k = c + s * -HX, 'L' if s < 0 else 'R'
        ax, ay = c + s * -RA[0], FY + RA[1]
        a0, d0 = ram(0)
        flip = '' if s < 0 else f' transform="translate({2 * c},0) scale(-1,1)"'
        lx, x0 = c + HX, c + RA[0]
        rod = (f'<g class="ge-ram" style="transform-origin: {x0}px {ay}px"><g class="ge-rod">' + R(round(x0 + d0 - 52, 1), ay - 3, 52, 6, 'url(#getubeh)', 3, 1.2) + C(round(x0 + d0, 1), ay, 5, CUT, 1.6) + '</g>' + R(x0 - 4, ay - 7, 62, 14, ORANGE, 4, 1.8) + '</g>' + C(x0, ay, 7, CUT, 1.8))
        body = (f'<g class="ge-leg" style="transform-origin: {lx}px {FY}px">' + P(f'M{lx - 13},{FY + 6} L{lx - 18},{FY + 62} H{lx - 12} L{lx - 7},{FY + 6} Z', SKIN, w=1.6)
                + R(lx - 7, FY, 14, 56, 'url(#getube)', 3, 1.8) + R(lx - 5, FY + 54, 10, 40, 'url(#gechrome)', 2, 1.6) + R(lx - 24, FY + 88, 48, 7, 'url(#getubeh)', 3, 1.4)
                + ''.join(R(lx + o, FY + 64, 17, 54, 'url(#getread)', 6, 1.8) + P(f'M{lx + o + 6},{FY + 66} V{FY + 116} M{lx + o + 11},{FY + 66} V{FY + 116}', st='#0D1317', w=1.2) for o in (-25, 8)) + '</g>' + C(lx, FY, 8, CUT, 1.8))
        return f'<g{flip}>{body}{rod}</g>'
    def wing(s):
        ex, ey = c + s * 212, 238
        fan = ''.join(P(f'M{ex + 8 * math.cos(a):.1f},{ey + 8 * math.sin(a):.1f} Q{ex + 20 * math.cos(a + .25):.1f},{ey + 20 * math.sin(a + .25):.1f} {ex + 29 * math.cos(a + .2):.1f},{ey + 29 * math.sin(a + .2):.1f}', st='#8FA1AD', w=2) for a in (i * math.pi / 9 for i in range(18)))
        return (P(f'M{c + s * 60},200 L{c + s * 420},140 L{c + s * 420},148 L{c + s * 60},246 Z', 'url(#gewing)', w=2) + P(f'M{ex - 10},200 L{ex + 10},196 V214 H{ex - 10} Z', NAC, w=1.8)
                + C(ex, ey, 39, 'url(#gefus)', 2.2) + C(ex, ey, 31, '#152631', 1.6) + f'<g class="ge-fan" style="transform-origin: {ex}px {ey}px">{fan}</g>' + C(ex, ey, 9, 'url(#gerim)', 1.4))
    bay = P(f'M{c - 136},{FY - 13} L{c - 70},{FY - 24} Q{c},{FY - 42} {c + 70},{FY - 24} L{c + 136},{FY - 13} V{FY + 10} L{c + 62},{FY + 30} Q{c},{FY + 46} {c - 62},{FY + 30} L{c - 136},{FY + 10} Z', DARK, w=2)
    ribs = P(''.join(f'M{c + x},{FY - 28 + abs(x) * .1:.0f} V{FY + 33 - abs(x) * .06:.0f}' for x in (-56, -28, 0, 28, 56)), st='#526A7B', w=2)
    nose = (f'<g class="ge-legN" style="transform-origin: {c}px 262px">' + R(c - 5, 258, 10, 66, 'url(#getube)', 2, 1.6) + ''.join(R(c + o, 294, 14, 46, 'url(#getread)', 5, 1.6) for o in (-19, 5)) + '</g>')
    fus = (P(f'M{c - 5},92 L{c - 3},10 H{c + 3} L{c + 5},92 Z', FIN, w=1.6) + P(f'M{c - 134},108 L{c},100 L{c + 134},108 V112 L{c},116 L{c - 134},112 Z', 'url(#gewing)', w=1.8) + wing(-1) + wing(1) + C(c, 176, 88, 'url(#gefus)', 2.6)
           + P(f'M{c - 50},148 Q{c},118 {c + 50},148 L{c + 43},169 Q{c},152 {c - 43},169 Z', FIN, w=1.8) + P(f'M{c},134 V158 M{c - 26},138 L{c - 23},162 M{c + 26},138 L{c + 23},162', st='#E3E8EA', w=2.4))
    lamp = lambda x, y: C(x, y, 17, '#22303A', 3, GREY) + f'<g class="ge-lamp">{C(x, y, 26, "url(#gelit)", 0)}{C(x, y, 13, "#4FD07F", 0)}{C(x - 4, y - 4, 4, "#D8FFE6", 0)}</g>'
    return ('<defs><radialGradient id="gelit"><stop offset="0" stop-color="#4FD07F" stop-opacity=".8"></stop><stop offset="1" stop-color="#4FD07F" stop-opacity="0"></stop></radialGradient></defs>'
            + cloud(60, 110, 1.5) + cloud(640, 74, 1.7) + cloud(130, 400, 1.4)
            + f'<g transform="translate({FX},200) scale(1.24) translate({-FX},-200)">{fus}{bay}{ribs}{main(-1)}{main(1)}{nose}</g>' + P('M524,40 L454,184', w=1.6)
            + R(806, 206, 168, 146, '#2B3A45', 14, 3) + R(814, 214, 152, 130, 'none', 9, 1.4, '#526A7B') + lamp(890, 246) + lamp(850, 306) + lamp(930, 306))


# ---- steps 3 to 5: on the runway
def plane():
    """An airliner rolling to the right, its wheels on the runway at y = 356. Main wheels at 354 and 382, nose wheel at 630."""
    d = -60
    win = ''.join(R(x + d, 222, 8, 13, FIN, 4, 0) for x in range(322, 690, 20) if x not in (322, 502, 682))
    door = ''.join(R(x + d, 214, 15, 34, 'none', 3, 1.4, '#7F929F') for x in (316, 676))
    fus = P(f'M{202 + d},212 C{240 + d},196 {290 + d},192 {340 + d},192 H{660 + d} C{710 + d},192 {752 + d},216 {764 + d},240 C{760 + d},262 {716 + d},278 {660 + d},280 H{380 + d} C{310 + d},278 {240 + d},240 {202 + d},224 Z', 'url(#gebody)', w=2.6)
    tail = P(f'M{236 + d},206 L{196 + d},104 H{236 + d} L{312 + d},198 Z', FIN) + P(f'M{214 + d},110 L{252 + d},202', st='#4C6A80', w=1.6)
    wing = (P(f'M{392 + d},262 L{352 + d},264 L{324 + d},286 L{334 + d},289 L{376 + d},274 Z', '#B9C6CE', w=1.8) + P(f'M{522 + d},270 L{388 + d},252 L{352 + d},257 L{374 + d},268 L{472 + d},284 Z', 'url(#gewing)', w=2.2)
            + ''.join(f'<g class="ge-spoil" style="transform-origin: {x + d}px {y}px">' + P(f'M{x + d},{y} L{x - 36 + d},{y - 5} L{x - 36 + d},{y - 9} L{x + d},{y - 5} Z', ORANGE, w=1.5) + '</g>' for x, y in ((432, 258), (474, 264))))
    e = 470 + d
    eng = (P(f'M{e + 20},282 L{e + 34},266 H{e + 84} L{e + 78},284 Z', NAC, w=1.8) + P(f'M{e - 16},296 L{e + 20},288 V320 L{e - 16},312 Z', '#7F929F', w=1.8)
           + R(e + 30, 284, 26, 40, DARK, 0, 1.6) + P(''.join(f'M{e + x},286 l7,36' for x in (32, 38, 44)), st='#8FA1AD', w=1.8)
           + P(f'M{e + 50},282 H{e + 88} Q{e + 100},303 {e + 88},326 H{e + 50} Z', 'url(#gebody)', w=2.2) + P(f'M{e + 86},284 Q{e + 98},303 {e + 86},324', w=2.4)
           + '<g class="ge-sleeve">' + P(f'M{e + 50},282 V326 H{e + 24} Q{e + 4},324 {e},316 V290 Q{e + 4},284 {e + 24},282 Z', 'url(#gebody)', w=2.2) + '</g>')
    legs = (R(364 + d, 262, 11, 60, 'url(#gechrome)', 2, 1.6, extra='transform="translate(58,0)"') + P(f'M{428 + d},300 L{456 + d},270', w=6) + P(f'M{428 + d},300 L{456 + d},270', st='#B9C6CE', w=3)
            + R(686 + d, 272, 9, 62, 'url(#gechrome)', 2, 1.6) + P(f'M{690 + d},304 L{716 + d},272', w=4.5) + P(f'M{412 + d},335 H{444 + d}', w=8))
    return (legs + wheel(413 + d, 336, 20) + wheel(442 + d, 336, 20) + wheel(690 + d, 341, 15) + tail + fus
            + P(f'M{208 + d},228 C{300 + d},262 {330 + d},262 {380 + d},262 H{680 + d} C{720 + d},262 {744 + d},256 {760 + d},246', st='#5F8FB2', w=3) + door + win
            + P(f'M{706 + d},204 L{740 + d},221 L{729 + d},232 L{698 + d},223 Z', FIN, w=1.6) + P(f'M{722 + d},213 L{714 + d},227', st='#E3E8EA', w=2)
            + P(f'M{196 + d},222 L{262 + d},219 L{246 + d},231 L{188 + d},231 Z', 'url(#gewing)', w=1.8) + wing + eng)


def runway():
    return (R(0, 322, 1000, 32, '#B9C7AE', 0, 0) + P('M0,322 Q160,312 320,320 T660,318 T1000,322 V330 H0 Z', '#9DB095', w=0) + R(0, 350, 1000, 90, 'url(#getar)', 0, 0) + P('M0,351 H1000', st='#E9EDEE', w=3)
            + '<path class="ge-dash" d="M0,408 H1100" stroke="#FFFFFF" stroke-width="7" stroke-dasharray="60 40"></path><path class="ge-dash" d="M0,378 H1100" stroke="#76828A" stroke-width="2" stroke-dasharray="6 44 14 36"></path>'
            + f'<ellipse cx="400" cy="360" rx="270" ry="7" fill="{N}" opacity=".22"></ellipse>')


def puffs(L, k=1.0):
    return ''.join(f'<circle class="ge-puff" style="animation-delay: {-dl:.2f}s" cx="{x}" cy="{y}" r="{r * k:.0f}" fill="url(#gesmoke)"></circle>' for x, y, r, dl in L)


def touch():
    """The tyre at the moment it meets the runway: standing still, then spun up in a puff of smoke."""
    x, y, r = 868, 150, 116
    inner = (R(x - r, y - r, 2 * r, 2 * r, '#DCE8EE', 0, 0) + R(x - r, y + 74, 2 * r, 60, 'url(#getar)', 0, 0) + P(f'M{x - r},{y + 77} H{x + 8}', st='#3A444B', w=6)
             + puffs(((x - 30, y + 58, 30, 0), (x - 50, y + 50, 34, .45), (x - 66, y + 46, 36, .9), (x - 40, y + 62, 26, 1.35))) + wheel(x + 8, y - 12, 86, 'ge-up') + P(f'M{x - 22},{y + 76} H{x + 38}', st='#12181D', w=5)
             + puffs(((x - 14, y + 66, 22, .2), (x - 34, y + 64, 26, .7), (x - 26, y + 60, 24, 1.1))))
    return puffs(((336, 344, 18, 0), (318, 338, 24, .5), (300, 332, 30, .9), (282, 330, 32, 1.3))) + close(x, y, r, inner, 'getc')


def skid():
    """Brake pressure with anti-skid: on, eased, on again."""
    x, y, w, h = 744, 66, 236, 150
    pts, bx, by = [], x + 18, y + h - 34
    for i in range(6):
        a = bx + i * 34
        pts += [(a, by - (0 if i == 0 else 26)), (a + 22, by - 58), (a + 27, by - 60)]
    line = 'M' + ' L'.join(f'{a},{b}' for a, b in pts)
    return (R(x, y, w, h, '#F7F9F9', 12, 2.6) + P(f'M{bx},{y + 40} V{by} H{x + w - 16}', w=1.6) + P(line + f' L{pts[-1][0]},{by} L{bx},{by} Z', ORANGE, w=0, extra='opacity=".18"') + P(line, st=ORANGE, w=3.4, extra='stroke-linejoin="round"')
            + f'<g class="ge-play">{P(f"M{bx},{y + 44} V{by}", st=BLUE, w=3)}{C(bx, by, 5, BLUE, 0)}</g>')


def wet():
    x, y, r = 858, 152, 124
    w0 = y + 84
    tread = ''.join(P(f'M{x - 6 + 78 * math.cos(a):.1f},{y - 34 + 78 * math.sin(a):.1f} L{x - 6 + 95 * math.cos(a):.1f},{y - 34 + 95 * math.sin(a):.1f}', st='#0D1317', w=2) for a in (i * math.pi / 14 for i in range(28)))
    inner = (R(x - r, y - r, 2 * r, 2 * r, '#DCE8EE', 0, 0) + R(x - r, w0, 2 * r, 60, 'url(#getar)', 0, 0) + wheel(x - 6, y - 34, 96, 'ge-slow') + f'<g class="ge-slow" style="transform-origin: {x - 6}px {y - 34}px">{tread}</g>'
             + P(f'M{x - r},{w0 - 8} H{x - 30} Q{x - 8},{w0 - 8} {x + 18},{w0 - 20} Q{x + 52},{w0 - 32} {x + 72},{w0 - 28} T{x + r},{w0 - 26} V{w0} H{x - r} Z', BLUE, w=1.8, extra='fill-opacity=".85"')
             + ''.join(f'<path class="flow" d="M{x + r},{w0 - 9 - i * 7} Q{x + 40},{w0 - 8 - i * 7} {x + 4},{w0 - 6 - i * 2} H{x - r}" stroke="#FFFFFF" stroke-width="2.6" fill="none"></path>' for i in range(2))
             + ''.join(f'<circle class="ge-drop" style="animation-delay: {-i * .13:.2f}s" cx="{x + 74 + i % 4 * 7}" cy="{w0 - 34}" r="{3 + i % 3}" fill="{BLUE}"></circle>' for i in range(8)) + arrow(x - 6, w0 - 14, x - 6, w0 - 76, color='#FFFFFF', w=6, head=16))
    spray = ''.join(f'<path class="flow" d="M{a},352 q-{30 + 14 * i},-{8 + 11 * i} -{76 + 12 * i},-{4 + 13 * i}" stroke="{BLUE}" stroke-width="{4 - i * .7:.1f}" fill="none"></path>' for a in (342, 622) for i in range(3))
    return R(0, 349, 1000, 9, BLUE, 0, 0, extra='opacity=".7"') + P('M0,384 H1000 M0,428 H1000', st='#8DB4CE', w=5, extra='opacity=".5"') + spray + close(x, y, r, inner, 'gewz')


# ---- step 6: a wheel and its brake
def brake():
    cx, cy = 300, 216
    def half(s):
        o = [f'<g transform="translate({cx},{cy}) scale(1,{s})">',
             P('M-86,-104 C-114,-150 -88,-190 0,-190 C88,-190 114,-150 86,-104 Z', '#2A333A', w=2.8), P('M-78,-112 C-100,-148 -76,-179 0,-179 C76,-179 100,-148 78,-112', st='#66737B', w=1.8), P('M-72,-112 C-92,-146 -68,-172 0,-172 C68,-172 92,-146 72,-112', st='#66737B', w=1.4),
             P('M-64,-112 C-84,-146 -58,-165 0,-165 C58,-165 84,-146 64,-112 Z', GAS, w=1.8), P(''.join(f'M{g},-191 V-181' for g in (-44, -15, 15, 44)), st='#0D1317', w=6)]
        o += [C(a, -110, 6, '#E2B13C', 1.4) for a in (-78, 78)]
        # the wheel: two halves bolted together, and its bearing
        o += [P('M-94,-122 Q-94,-126 -88,-126 L-78,-122 V-106 H2 V-92 H-86 Q-94,-94 -94,-102 Z', 'url(#getubeh)', w=2), P('M94,-122 Q94,-126 88,-126 L78,-122 V-106 H2 V-92 H62 L56,-40 Q56,-34 48,-34 H40 V-22 H78 V-36 L84,-92 Q94,-94 94,-102 Z', 'url(#getubeh)', w=2),
              R(42, -34, 30, 13, '#E8EDF0', 2, 1.4), C(50, -27.5, 4.5, CUT, 1.2), C(64, -27.5, 4.5, CUT, 1.2),
              R(52, -118, 11, 28, YELLOW, 3, 1.8)]
        # torque tube, back plate, disc stack
        o += [P('M-96,-42 H34 V-84 H26 V-34 H-96 Z', '#8FA1AD', w=1.8)]
        for i in range(9):
            x, rot = -64 + i * 10, i % 2 == 0
            o.append(f'<g class="ge-disc" style="--g: {-(9 - i) * 1.5:.1f}px">' + (R(x, -91, 8.4, 42, '#B0522A', 1, 1.2) if rot else R(x, -82, 8.4, 42, '#8A97A0', 1, 1.2)) + R(x, -82, 8.4, 33, HOT, 0, 0, extra='class="ge-hot"') + '</g>')
        # piston housing
        o += [f'<g class="ge-disc" style="--g: -13.5px">{R(-90, -72, 26, 20, "url(#gechrome)", 2, 1.6)}</g>', P('M-122,-84 H-80 V-74 H-104 V-50 H-80 V-40 H-122 Z', 'url(#getubeh)', w=2), R(-104, -72, 16, 20, 'url(#geoil)', 0, 0), P('M-122,-62 H-104', st=OIL, w=6), '</g>']
        return ''.join(o)
    axle = (P(f'M{cx - 170},{cy - 21} H{cx + 86} Q{cx + 96},{cy - 21} {cx + 96},{cy - 12} V{cy + 12} Q{cx + 96},{cy + 21} {cx + 86},{cy + 21} H{cx - 170} Z', 'url(#getubeh)', w=2.4) + R(cx - 170, cy - 9, 250, 18, '#5F7484', 0, 1.4) + P(f'M{cx - 186},{cy} H{cx + 114}', w=1.4, extra='stroke-dasharray="14 5 3 5"'))
    wx, wy = 826, 210
    ring = lambda r, n, f: ''.join(f(round(wx + r * math.cos(a), 1), round(wy + r * math.sin(a), 1)) for a in ((i + .5) * 2 * math.pi / n for i in range(n)))
    face = (C(wx, wy, 156, 'url(#getyre)', 3) + C(wx, wy, 138, 'none', 1.4, '#66737B') + C(wx, wy, 98, 'url(#gerim)', 3) + C(wx, wy, 88, 'none', 1.4, '#7F929F')
            + ring(62, 9, lambda x, y: C(x, y, 17, '#5B2A17', 2) + f'<g class="ge-hot">{C(x, y, 15, HOT, 0)}{C(x, y, 7, "#FFD08A", 0)}</g>') + ring(80, 18, lambda x, y: C(x, y, 3.4, DARK, 0)) + C(wx, wy, 34, 'url(#gerim)', 2.4) + ring(24, 6, lambda x, y: C(x, y, 3, DARK, 0)) + C(wx, wy, 12, GREY, 1.8)
            + C(wx, wy, 110, 'url(#geglow)', 0, extra='class="ge-hot" opacity=".7"'))
    heat = ''.join(f'<path class="ge-heat" style="animation-delay: {i * .4}s" d="M{wx - 60 + i * 60},44 q-10,-9 0,-18 q10,-9 0,-18" stroke="{ORANGE}" stroke-width="4" fill="none" stroke-linecap="round"></path>' for i in range(3))
    lead = (P(f'M120,128 L{cx - 112},{cy - 74}', w=1.6) + P(f'M432,160 L{cx - 20},{cy - 72}', w=1.6) + P(f'M432,190 L{cx - 10},{cy - 52}', w=1.6) + P(f'M432,100 L{cx + 60},{cy - 108}', w=1.6))
    return half(1) + half(-1) + axle + face + heat + lead


def svg():
    o = [sky(), defs(), f'<g class="ge-s1">{leg()}</g>', f'<g class="ge-s2">{front()}</g>',
         f'<g class="ge-s3">{cloud(90, 90, 1.5)}{cloud(560, 70, 1.3)}{runway()}<g class="ge-w">{rays(868, 150, 116, 392, 330)}</g><g class="ge-wet">{rays(858, 152, 124, 392, 334)}</g>{plane()}',
         f'<g class="ge-w">{touch()}{force(367, 116, 367, 176, RUST)}{P("M480,160 L400,240", w=1.6)}</g>',
         f'<g class="ge-f">{skid()}{force(342, 388, 226, 388, RUST)}{force(400, 172, 292, 172, ORANGE)}' + ''.join(f'<path class="flow" d="M{446},{y} Q{456},{y + b} {500},{y + b} H588" stroke="{BLUE}" stroke-width="4" fill="none"></path>' + arrow(588, y + b, 600, y + b, color=BLUE, w=4, head=12) for y, b in ((288, -10), (318, 14))) + '</g>',
         f'<g class="ge-wet">{wet()}</g></g>', f'<g class="ge-s6">{brake()}</g>']
    L = [(352, 122, 'start', 1, .6, 'gas'), (772, 172, 'middle', 1, 1.2, 'oil'), (772, 376, 'middle', 1, 1.8, 'hole'), (396, 268, 'start', 1, 2.4, 'links'),
         (390, 430, 'middle', 2, .4, 'fold'), (890, 190, 'middle', 2, 1, 'green'), (530, 34, 'start', 2, 1.8, 'ram'),
         (868, 298, 'middle', 3, .4, 'puff'), (367, 100, 'middle', 3, 1.6, 'weight'), (486, 160, 'start', 3, .9, 'spoil'),
         (214, 394, 'end', 4, .4, 'brakes'), (346, 154, 'middle', 4, 1, 'drag'), (612, 318, 'start', 4, 1.6, 'rev'), (862, 92, 'middle', 4, 2.2, 'press'), (862, 206, 'middle', 4, 2.6, 'skid'),
         (858, 306, 'middle', 5, .6, 'lift'), (400, 70, 'middle', 5, 1.2, 'slip'),
         (300, 433, 'middle', 6, .4, 'discs'), (438, 106, 'start', 6, 2.4, 'plug'), (826, 400, 'middle', 6, 2.8, 'glow'), (108, 122, 'middle', 6, .8, 'pist'), (438, 166, 'start', 6, 1.2, 'rot'), (438, 196, 'start', 6, 1.6, 'stat')]
    o.append(labels('ge', L))
    return wrap_svg(''.join(o))


S = '.an.an-gear'
show = lambda cls, steps: f'{S} .{cls}{{opacity:0;visibility:hidden;transition:opacity .7s,visibility .7s}}' + ','.join(f'{S}.c{k} .{cls}' for k in steps) + '{opacity:1;visibility:visible}'


def moves(name, table, f, sel, dur, rest, ease='ease-in-out', extra=''):
    """CSS for a part whose transform is f(value), run through a table of (percent, value); rest is its still state."""
    by = {}
    for p, v in table:
        by.setdefault(f(v), []).append(f'{p}%')
    return f'{S} .{sel}{{{extra}transform:{f(rest)};animation:{name} {dur}s {ease} infinite}}@keyframes {name}{{' + ''.join(f'{",".join(ps)}{{transform:{t}}}' for t, ps in by.items()) + '}'


VB = 'transform-box:view-box;'
spin = lambda c, d, e='linear': f'{S} .{c}{{{VB}animation:ge-spin {d}s {e} infinite}}'
CSS = ''.join([
    step_css(S, 6),
    show('ge-s1', [1]), show('ge-s2', [2]), show('ge-s3', [3, 4, 5]), show('ge-s6', [6]), show('ge-w', [3]), show('ge-f', [4]), show('ge-wet', [5]),
    moves('ge-sink', SINK, lambda s: f'translateY({s}px)', 'ge-sink', 4.5, REST),
    moves('ge-oil', SINK, lambda s: f'scaleY({(12 + s * .85) / 40:.3f})', 'ge-oil', 4.5, REST, extra='transform-box:fill-box;transform-origin:50% 100%;'),
    moves('ge-gas', SINK, lambda s: f'scaleY({1 - s * .012:.3f})', 'ge-gas', 4.5, REST, extra='transform-box:fill-box;transform-origin:50% 0;'),
    moves('ge-gas2', SINK, lambda s: f'scaleY({1 - s * .008:.3f})', 'ge-gas2', 4.5, REST, extra='transform-box:fill-box;transform-origin:50% 0;'),
    moves('ge-pin', SINK, lambda s: f'translateY({12 - s}px)', 'ge-pin', 4.5, REST),
    moves('ge-lk1', SINK, lambda s: f'rotate({links(s)[0]:.1f}deg)', 'ge-lk1', 4.5, REST, extra=VB),
    moves('ge-lk2', SINK, lambda s: f'rotate({links(s)[1]:.1f}deg)', 'ge-lk2', 4.5, REST, extra=VB),
    moves('ge-leg', FOLD, lambda a: f'rotate({-a}deg)', 'ge-leg', 8, 0, 'linear', VB),
    moves('ge-ram', FOLD, lambda a: f'rotate({ram(a)[0]:.1f}deg)', 'ge-ram', 8, 0, 'linear', VB),
    moves('ge-rod', FOLD, lambda a: f'translateX({ram(a)[1] - ram(0)[1]:.1f}px)', 'ge-rod', 8, 0, 'linear'),
    moves('ge-legN', FOLD, lambda a: f'scaleY({math.cos(math.radians(a)):.3f})', 'ge-legN', 8, 0, 'linear', VB),
    f'{S} .ge-lamp{{animation:ge-lamp 8s linear infinite}}@keyframes ge-lamp{{0%,16%,89%,100%{{opacity:1}}18%,87%{{opacity:0}}}}',
    '@keyframes ge-spin{to{transform:rotate(360deg)}}', spin('ge-fan', 1.6), spin('ge-spin', .9), spin('ge-slow', 5), spin('ge-up', 1.8, 'cubic-bezier(.6,0,.9,.6)'), f'{S}.c4 .ge-spin{{animation-duration:1.8s}}{S}.c5 .ge-spin{{animation-duration:4s}}',
    f'{S} .ge-dash{{animation:ge-dash .7s linear infinite}}{S}.c4 .ge-dash{{animation-duration:1.4s}}@keyframes ge-dash{{to{{stroke-dashoffset:100}}}}',
    f'{S} .ge-puff{{transform-box:fill-box;transform-origin:50% 50%;animation:ge-puff 1.8s ease-out infinite}}@keyframes ge-puff{{0%{{transform:scale(.3);opacity:0}}25%{{opacity:1}}100%{{transform:translate(-64px,-16px) scale(1.5);opacity:0}}}}',
    f'{S} .ge-spoil{{{VB}transform:none;transition:transform .9s .5s ease-out}}{S}.r3 .ge-spoil{{transform:rotate(48deg)}}',
    f'{S} .ge-sleeve{{transform:none;transition:transform 1s .6s ease-in-out}}{S}.c4 .ge-sleeve{{transform:translateX(-22px)}}',
    f'{S} .ge-play{{transform:translateX(108px);animation:ge-play 3.6s linear infinite}}@keyframes ge-play{{from{{transform:none}}to{{transform:translateX(197px)}}}}',
    f'{S} .ge-drop{{animation:ge-drop 1s ease-out infinite}}@keyframes ge-drop{{0%{{transform:none;opacity:1}}100%{{transform:translate(34px,-60px);opacity:0}}}}',
    f'{S} .ge-hot{{animation:ge-hot 2.4s ease-in-out infinite alternate}}@keyframes ge-hot{{from{{opacity:.35}}to{{opacity:.95}}}}',
    f'{S} .ge-disc{{animation:ge-disc 2.4s ease-in-out infinite alternate}}@keyframes ge-disc{{0%,15%{{transform:translateX(var(--g))}}45%,100%{{transform:none}}}}',
    f'{S} .ge-heat{{animation:ge-heat 1.8s ease-in-out infinite}}@keyframes ge-heat{{0%{{transform:translateY(8px);opacity:0}}50%{{opacity:1}}100%{{transform:translateY(-8px);opacity:0}}}}',
])

ENTRY = """{ id: 'gear', cls: 'an-gear', ms: 9500, words: ['landing-gear', 'shock-absorber', 'anti-skid', 'reverse-thrust', 'aquaplaning'], title: t('Landing gear and brakes'), steps: [
      [t('Legs that give'), t('Each leg is a tube sliding inside another tube, with gas and oil inside. On touchdown the gas is squeezed like a spring, and the oil, forced through a small hole, stops the aircraft bouncing. Two hinged links keep the wheels pointing straight ahead.')],
      [t('Folding away'), t('Wheels in the wind make a lot of drag, so hydraulics fold them into bays after take-off. Three green lights tell the pilots that every leg is down and locked. If the hydraulics fail, the legs can still drop by their own weight.')],
      [t('Touchdown'), t('The tyres go from standing still to landing speed in a moment, which is the puff of smoke you see. The spoilers rise at once, so the weight moves from the wings to the wheels and the brakes can grip.')],
      [t('Three ways to slow down'), t('The wheel brakes do most of the work. The spoilers add drag, and reverse thrust turns part of the engines’ air forward, which helps most at high speed. Anti-skid eases a brake just before its wheel locks.')],
      [t('A wet runway'), t('At speed, water can lift the tyre off the surface, like a water-ski. The brakes then do almost nothing. Grooves in the tyres and in many runways let the water out.')],
      [t('Hot brakes'), t('Pistons press discs that turn with the wheel against discs that stay still, and most of the energy of movement turns to heat there. After a hard stop the discs can glow, so crews let them cool. If a wheel gets too hot, plugs in it melt and let the tyre down gently before it can burst.')]] },"""

LABELS = ("ge_gas: t('Gas: the spring'), ge_oil: t('Oil'), ge_hole: t('Forced through a small hole'), ge_links: t('Hinged links'), ge_ram: t('Hydraulic rams pull the legs in'), ge_press: t('Brake pressure'), ge_skid: t('Anti-skid at work'), ge_pist: t('Pistons'), ge_rot: t('Turning discs'), ge_stat: t('Fixed discs'), ge_fold: t('The legs fold into the belly'), ge_green: t('Down and locked'), "
          "ge_puff: t('Tyres spin up'), ge_weight: t('Weight on the wheels'), ge_spoil: t('Spoilers up'), ge_brakes: t('Wheel brakes'), ge_drag: t('Spoiler drag'), ge_rev: t('Reverse thrust'), "
          "ge_lift: t('Water lifts the tyre'), ge_slip: t('No grip, no braking'), ge_discs: t('Brake discs, pressed together'), ge_plug: t('Plug that melts'), ge_glow: t('Movement turned to heat')")

TERMS = [
    ('shock-absorber', 'Systems', 'Shock absorber', 'The part of a landing gear leg that softens the touchdown: one tube slides in another, squeezing gas like a spring while oil passes through a small hole and stops the bounce.', ['narrowbody', 'side', 20], ['shock absorber', 'shock absorbers']),
    ('anti-skid', 'Systems', 'Anti-skid', 'A system that feels when a braked wheel is about to lock and eases that brake for a moment, so the tyre keeps its grip.', None, ['anti-skid']),
    ('reverse-thrust', 'Engines', 'Reverse thrust', 'Engine air turned forward after touchdown to help slow the aircraft. On a turbofan, usually only the bypass air is turned.', None, ['reverse thrust']),
    ('aquaplaning', 'Airport and safety', 'Aquaplaning', 'When a tyre rides up on a layer of water and loses its grip. It can happen at high speed on a wet runway. Also called hydroplaning.', None, ['aquaplaning', 'hydroplaning']),
]
DEEP = r"""{
      eqs: [
        ['E = ½ m V^2', t('Energy to take out'), t('E equals one half m V squared'),
          t('The energy grows with the square of the speed, so a landing 10% faster must lose 21% more energy.')],
        ['d = V^2 ÷ (2 a)', t('Stopping distance'), t('d equals V squared divided by 2 a'),
          t('For a steady deceleration a. The distance on the runway also grows with the square of the speed.')],
        ['F_{max} = μ (W − L)', t('The most the brakes can do'), t('F max equals mu times W minus L'),
          t('Only the weight pressing on the braked wheels gives grip. Lift still left on the wings takes it away.')],
        ['V_p ≈ 9 √p', t('Aquaplaning speed'), t('V p is about 9 times the square root of p'),
          t('The speed is in knots and the tyre pressure p in psi. It is an estimate for a rolling tyre on standing water; a wheel that is not yet turning can start to slide at a lower speed.')]],
      sym: [['E', t('Energy of movement'), 'J'], ['m', t('Landing mass'), 'kg'], ['V', t('Touchdown speed'), 'm/s'], ['a', t('Deceleration'), 'm/s²'], ['μ', t('Grip between tyre and runway'), '—'],
        ['W, L', t('Weight, and lift still left'), 'N'], ['p', t('Tyre pressure'), 'psi']],
      words: t('Reverse thrust and autobrake: the published landing distances for a dry runway normally leave reverse thrust out, so using it gives an extra margin. With autobrake the system holds a chosen deceleration. Adding reverse thrust then does not shorten the stop; it lets the brakes do less and stay cooler.'),
      exH: t('Worked example: a 66 t narrow-body touches down at 135 kt'),
      ex: [t('135 kt is 69.4 m/s. E = ½ × 66,000 × 69.4^2 ≈ 159 MJ, as much as 275 cars of 1.5 t driving at 100 km/h.'),
        t('Slowing at a steady 2 m/s² takes 35 s and about 1,206 m, and needs an average force of 132 kN.'),
        t('Take μ = 0.4, a round figure for a dry runway, and 92% of the weight on the braked main wheels. With no lift left, the brakes can give about 238 kN.'),
        t('While the wings still carry 80% of the weight, they can give only about 48 kN. That is what the spoilers are for.'),
        t('With a tyre pressure of 200 psi, V_p ≈ 9 × √200 ≈ 127 kt: on standing water the first part of the roll has little grip.')],
      calc: { note: t('A steady deceleration from touchdown to a stop. The values start at the worked example.'),
        inputs: [{ k: 'm', label: t('Landing mass'), min: 40, max: 400, step: 1, val: 66, unit: 't' },
          { k: 'v', label: t('Touchdown speed'), min: 100, max: 170, step: 1, val: 135, unit: 'kt' },
          { k: 'a', label: t('Deceleration'), min: 1, max: 4, step: 0.1, val: 2, unit: 'ms2' },
          { k: 'p', label: t('Tyre pressure'), min: 100, max: 240, step: 5, val: 200, unit: 'psi' }],
        run: (x, U) => { const r = U.P.stop(x.m * 1000, x.v * 1852 / 3600, x.a), car = 0.5 * 1500 * Math.pow(100 / 3.6, 2), vp = U.P.aqua(x.p), over = x.v > vp;
          const rows = [[t('Energy to take out'), U.nf(r.e / 1e6) + ' MJ'], [t('The same as cars at 100 km/h'), U.nf(r.e / car)], [t('Stopping distance'), U.nf(r.d) + ' m'], [t('Time to stop'), U.nf(r.t) + ' s'],
            [t('Average force'), U.kN(r.f)], [t('Aquaplaning speed'), U.nf(vp) + ' kt']];
          return { rows, warn: over,
            say: over ? t('The touchdown is above the aquaplaning speed: with standing water on the runway, the first part of the roll has little grip.')
              : t('The touchdown is below the aquaplaning speed, so the tyres should cut through the water. A wet runway is still more slippery than a dry one.') }; } },
      src: [[t('NASA TN D-2056: Phenomena of Pneumatic Tire Hydroplaning (Horne and Dreher)'), 'https://ntrs.nasa.gov/citations/19640000612', t('where the 9 √p rule comes from')],
        [t('FAA: Aviation Maintenance Technician Handbook—Airframe (FAA-H-8083-31B)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/FAA-H-8083-31B_Aviation_Maintenance_Technician_Handbook.pdf', t('a large PDF; the chapter on landing gear systems')],
        [t('FAA: Airplane Flying Handbook (FAA-H-8083-3)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/airplane_handbook', t('spoilers, brakes and reverse thrust on landing')]] }"""

QUIZ = r"""[
  [t('Why do the spoilers rise right after touchdown?'), t('To put the weight on the wheels so the brakes can grip.'),
   [t('To cool the brakes.'), t('To lift the nose.'), t('To make more lift.')],
   t('While the wings still carry the weight, the tyres have little grip and the brakes can do very little.'), 3],
  [t('An aircraft lands at twice the speed. How much more energy must be taken out?'), t('Four times as much.'),
   [t('Twice as much.'), t('The same.'), t('Eight times as much.')],
   t('The energy of movement grows with the square of the speed, and most of it ends up as heat in the brakes.'), 6],
  [t('What does anti-skid do?'), t('It eases a brake just before its wheel locks.'),
   [t('It spreads sand on the runway.'), t('It steers the nose wheel.'), t('It warms the tyres.')],
   t('A rolling tyre grips better than a sliding one, and it does not wear flat.'), 4],
  [t('How can the wheels come down if the hydraulics fail?'), t('The locks are released and the legs drop by their own weight.'),
   [t('They cannot come down.'), t('The passengers push them down.'), t('The engines blow them down.')],
   t('Once the locks let go, the heavy legs fall and lock in place.'), 2],
  [t('When does reverse thrust help most?'), t('Just after touchdown, at high speed.'),
   [t('When the aircraft has nearly stopped.'), t('In the cruise.'), t('While parked at the gate.')],
   t('At high speed the brakes have the least grip and reverse thrust has the most effect.'), 4]]"""

if __name__ == '__main__':
    install('gear', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
