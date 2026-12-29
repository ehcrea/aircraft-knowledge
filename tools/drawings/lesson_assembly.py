"""How it works: from parts to aircraft (an-assembly). Millions of parts (step 1), sections on their way (2), held in place and
measured (3), drill, seal and rivet (4), the last large parts (5) and the first checks (6).

    python3 tools/drawings/lesson_assembly.py

Not to scale. The aircraft is the airliner of the other lessons, taken apart into its pieces.
"""
import math

import lesson_axes as ax
from lesson_balloon import head
from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lessonkit import (N, FIN, NAC, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, GREY, sky, cloud, labels, step_css, show_css, wrap_svg, install)

S = '.an.an-assembly'
CARD, DARK, STEEL = '#FFFDF8', '#2A3F4E', '#6C818E'
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
clamp = lambda v, a=0., b=1.: max(a, min(b, v))


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    return (ax.defs() + '<defs>' + lin('asbar', 1, (0, '#E6EDF0'), (.25, '#FFFFFF'), (.6, '#CBD6DC'), (1, '#8395A1')) + lin('ashall', 1, (0, '#E9EEF0'), (1, '#D3DCE0')) + lin('assea', 1, (0, '#9CC6DA'), (1, '#6A9FBA')) + lin('assteel', 0, (0, '#8FA1AD'), (.35, '#EEF3F5'), (1, '#6E818D'))
            + lin('asriv', 0, (0, '#B9C6CE'), (.35, '#FFFFFF'), (1, '#8395A1')) + '</defs>')


BODY = 'M202,212 C240,196 290,192 340,192 H660 C710,192 752,216 764,240 C760,262 716,278 660,280 H380 C310,278 240,240 202,224 Z'
FINP = 'M236,206 L196,104 H236 L312,198 Z'
e = 470


def body():
    win = ''.join(Q(x, 222, 8, 13, FIN, 4, 0) for x in range(342, 676, 16) if x not in (502, 518))
    return P(BODY, 'url(#axbody)', w=2.8) + P('M208,228 C300,262 330,262 380,262 H680 C720,262 744,256 760,246', st='#5F8FB2', w=3) + ''.join(Q(x, 214, 15, 34, 'none', 3, 1.4, '#7F929F') for x in (314, 682)) + win + P('M706,204 L740,221 L729,232 L698,223 Z', FIN, w=1.6) + P('M722,213 L714,227', st='#E3E8EA', w=2)


def wing():
    return P('M392,262 L352,264 L324,286 L334,289 L376,274 Z', '#B9C6CE', w=1.8) + P('M522,270 L388,252 L352,257 L374,268 L472,284 Z', 'url(#axwing)', w=2.4) + P('M352,257 L334,232 L342,232 L366,254 Z', 'url(#axfin)', w=1.8) + P(f'M{e + 20},282 L{e + 34},266 H{e + 84} L{e + 78},284 Z', NAC, w=1.8)


def engine():
    return (P(f'M{e - 16},297 L{e + 18},290 V318 L{e - 16},311 Z', '#7F929F', w=1.8) + P(f'M{e + 88},282 H{e + 24} Q{e + 4},284 {e},290 V316 Q{e + 4},324 {e + 24},326 H{e + 88} Q{e + 100},303 {e + 88},282 Z', 'url(#axbody)', w=2.4)
            + P(f'M{e + 78},283 Q{e + 90},303 {e + 78},325 H{e + 88} Q{e + 100},303 {e + 88},282 Z', '#8FA1AD', w=1.6))


fin = lambda fill='url(#axfin)': P(FINP, fill, w=2.6) + P('M216,108 L254,202', st='#5C7C92', w=1.8)
tailplane = lambda: '<g class="as-elev" style="transform-origin:209px 226px">' + P('M209,221 L176,225 V228 L209,231 Z', ORANGE, w=1.8, extra='stroke-linejoin="round"') + '</g>' + P('M208,220 L266,218 L252,232 H208 Z', 'url(#axwing)', w=2)
wheel = lambda x, y, r: C(x, y, r, '#2C3A45', 2.4) + C(x, y, round(r * .5, 1), '#C9D3DA', 1.8)


def leg(x, y0, y1, w):
    return P(f'M{x},{y0} V{y1}', st=N, w=w + 5) + P(f'M{x},{y0} V{y1}', st='#90A1AC', w=w) + P(f'M{x},{(y0 + y1) / 2:.0f} V{y1}', st='#E8EEF1', w=w - 4)


GEAR = lambda: leg(428, 266, 350, 13) + leg(664, 262, 354, 9) + wheel(408, 358, 20) + wheel(448, 358, 20) + wheel(664, 362, 16)
GROUND = 378


# ---------------------------------------------------------------- step 1: millions of parts
def icons():
    hexa = lambda r: P('M' + ' L'.join(f'{r * math.cos(math.pi * i / 3):.1f},{r * math.sin(math.pi * i / 3):.1f}' for i in range(6)) + ' Z', 'url(#assteel)', w=2.2)
    fan = ''.join(P(f'M0,0 L{25 * math.cos(a):.1f},{25 * math.sin(a):.1f} L{25 * math.cos(a + .3):.1f},{25 * math.sin(a + .3):.1f} Z', '#B9C6CE', w=1) for a in (2 * math.pi * i / 12 for i in range(12)))
    return [P('M-15,-20 Q0,-34 15,-20 Z M-6,-20 H6 V22 H-6 Z', 'url(#asriv)', w=2.2),                         # rivet
            Q(-19, -27, 38, 54, '#5B7384', 15, 2.4) + Q(-12, -19, 24, 38, '#CFE5F0', 10, 2),                     # window
            wheel(0, 0, 27),
            P('M-26,20 V-2 Q-26,-18 -10,-18 H24', st=N, w=15) + P('M-26,20 V-2 Q-26,-18 -10,-18 H24', st='#C98F6A', w=10),   # pipe
            C(0, 0, 28, DARK, 2.4) + fan + C(0, 0, 7, CARD, 1.6),
            P('M-14,-28 Q2,-32 6,-18 L10,6 H-10 Z M-14,6 H14 Q20,8 18,18 H-14 Z M-8,18 V28 M12,18 V28', '#4F7C98', w=2.4, extra=ROUND),   # seat
            hexa(24) + C(0, 0, 11, CARD, 2.2),
            P('M-28,14 Q-10,-20 28,-10 L26,8 Q0,2 -24,22 Z', 'url(#axwing)', w=2.2) + C(-6, 0, 5, CARD, 1.6) + C(12, -2, 4, CARD, 1.6),   # rib
            ''.join(P(f'M-28,{8 + 5 * i} Q-6,{-26 + 5 * i} 28,{-6 + 5 * i}', st=c, w=3.6, extra=ROUND) for i, c in enumerate((RUST, YELLOW, GREEN, BLUE))),   # wires
            Q(-19, -28, 38, 56, 'url(#asbar)', 8, 2.4) + Q(-6, -16, 12, 16, '#8FB9CE', 5, 1.6) + P('M4,12 H12', w=3),   # door
            Q(-28, -8, 34, 16, 'url(#asbar)', 5, 2.2) + Q(6, -4, 18, 8, '#8FA1AD', 2, 1.8) + C(26, 0, 6, CARD, 2.2),   # actuator
            P('M-24,-22 H-8 V8 H22 V24 H-24 Z', 'url(#assteel)', w=2.4, extra=ROUND) + C(-16, -10, 4, CARD, 1.6) + C(10, 16, 4, CARD, 1.6)]


def one():
    o = [Q(0, 0, 1000, 440, 'url(#ashall)', 0, 0)]
    ghost = ''.join(f'<path d="{d}" fill="#FFFFFF" fill-opacity=".55" stroke="{BLUE}" stroke-width="2.6" stroke-dasharray="9 7" stroke-linejoin="round"></path>' for d in (FINP, BODY, 'M522,270 L388,252 L352,257 L374,268 L472,284 Z', f'M{e + 88},282 H{e + 24} Q{e + 4},284 {e},290 V316 Q{e + 4},324 {e + 24},326 H{e + 88} Q{e + 100},303 {e + 88},282 Z', 'M208,220 L266,218 L252,232 H208 Z'))
    o.append(f'<g transform="translate(104,32) scale(.9)">{ghost}</g>')
    I = icons()
    xs, spots = (90, 240, 390, 540, 690, 840), []
    for i, x in enumerate(xs):
        spots += [(x, 80), (x + (20 if i < 5 else 0), 372)]
    for i, (x, y) in enumerate(spots):
        dx, dy = (500 - x) * .5, (226 - y) * .55
        o.append(f'<g transform="translate({x},{y})"><g class="as-part" style="--x:{dx:.0f}px;--y:{dy:.0f}px;animation-delay:{(i * 5 % 12) * -.75:.2f}s">{I[i]}</g></g>')
    # the number of one part, on a tag
    o.append(P('M856,362 Q868,350 880,356', st=N, w=2) + P('M880,356 L892,340 H986 V374 H892 Z', '#F6D9A0', w=2.2, extra=ROUND) + C(893, 357, 3.6, CARD, 1.6))
    return ''.join(o)


# ---------------------------------------------------------------- step 2: large sections on their way
def barrel(w, h, windows=True):
    """A piece of fuselage lying along x, centred on (0, 0), its open end at the right: floor, pipes and wires inside."""
    r = h * .2
    o = [P(f'M{-w / 2},{-h / 2} H{w / 2} V{h / 2} H{-w / 2} A{r:.1f},{h / 2} 0 0 1 {-w / 2},{-h / 2} Z', 'url(#asbar)', w=2.6)]
    if windows:
        o.append(''.join(Q(round(-w / 2 + 14 + 18 * i, 1), round(-h * .14, 1), 8, round(h * .17, 1), FIN, 4, 0) for i in range(int((w - 28 - r) / 18))))
    o.append(f'<ellipse cx="{w / 2}" cy="0" rx="{r:.1f}" ry="{h / 2}" fill="{DARK}" stroke="{N}" stroke-width="2.6"></ellipse><ellipse cx="{w / 2}" cy="0" rx="{r * .84:.1f}" ry="{h * .44:.1f}" fill="#F6EBD5" stroke="#8FA1AD" stroke-width="2"></ellipse>')
    o.append(P(f'M{w / 2 - r * .8:.1f},{h * .12:.1f} H{w / 2 + r * .8:.1f}', w=3) + ''.join(C(round(w / 2 + r * a, 1), round(h * b, 1), max(2, h * .024), c, 1) for a, b, c in ((-.4, .23, RUST), (0, .27, YELLOW), (.4, .23, GREEN), (-.3, -.33, BLUE), (.3, -.33, RUST))))
    return ''.join(o)


def carrier():
    """A cargo aircraft with a very wide body, nose right, about 260 long."""
    return (P('M-86,-22 L-128,-84 H-98 L-40,-34 Z', FIN, w=2.4) + P('M-134,-8 Q-96,-20 -74,-44 Q-40,-66 20,-64 Q84,-60 96,-26 L124,-12 Q136,0 122,10 Q96,20 60,22 H-40 Q-96,16 -134,0 Z', 'url(#asbar)', w=2.6) + P('M96,-24 L118,-12 L110,-6 L92,-10 Z', '#5E8CA8', w=1.8)
            + P('M-136,-6 L-88,-10 L-96,2 L-134,4 Z', 'url(#axwing)', w=2) + P('M44,10 L-20,4 L-62,18 L-40,22 L30,20 Z', 'url(#axwing)', w=2.2) + ''.join(Q(x, 16, 34, 17, 'url(#axbody)', 7, 2) for x in (-16, 24)) + P('M-70,-34 Q10,-52 84,-34', st='#5F8FB2', w=3))


def lorry():
    return (Q(-150, 6, 250, 12, STEEL, 3, 2.2) + P('M104,18 V-40 H136 L160,-10 V18 Z', ORANGE, w=2.6, extra=ROUND) + P('M116,-32 H132 L148,-10 H116 Z', '#CFE5F0', w=2) + ''.join(P(f'M{x},6 L{x + 8},-10 H{x + 30} L{x + 38},6 Z', '#B08350', w=1.8) for x in (-122, 24)) + ''.join(wheel(x, 22, 14) for x in (-130, -98, 20, 52, 134)))


def ship():
    return (P('M-190,0 H176 L150,44 H-172 Z', DARK, w=2.6, extra=ROUND) + P('M-186,14 H168', st=RUST, w=5) + P('M-180,0 V-52 H-132 V0 Z', CARD, w=2.4) + P('M-176,-42 H-136', st='#7FB0D0', w=9) + P('M-160,-52 V-72', w=5)
            + P('M-112,-8 L150,-26 L160,-18 L-60,-2 Z', 'url(#axwing)', w=2.4, extra=ROUND) + P('M-90,-22 L140,-46 L150,-38 L-36,-16 Z', 'url(#axwing)', w=2.4, extra=ROUND) + P('M-40,0 V-6 M80,0 V-12', st='#B08350', w=7))


def two():
    o = [sky(), cloud(80, 90, 1.8), cloud(470, 50, 1.4), P('M0,250 Q200,226 420,246 T1000,240 V330 H0 Z', '#A9C29C', w=0), Q(0, 292, 1000, 34, '#8E9BA2', 0, 0), P('M10,309 H700', st='#FFFFFF', w=3, extra='stroke-dasharray="22 18"'), Q(0, 326, 1000, 114, 'url(#assea)', 0, 0), P('M0,326 H1000', st='#6D7E87', w=4)]
    o.append(''.join(f'<path class="as-wave" d="M1030,{y} H-60" stroke="#D3E8F1" stroke-width="4" stroke-linecap="round" stroke-dasharray="{a} {180 - a}" fill="none"></path>' for y, a in ((352, 40), (382, 64), (420, 50))))
    # the hall, its door open
    o.append(P('M722,318 V150 Q856,84 990,150 V318 Z', '#DCE3E6', w=2.8) + P('M722,150 Q856,84 990,150', st=FIN, w=9) + Q(752, 186, 208, 132, '#33495A', 0, 2.4) + ''.join(P(f'M{x},186 l-16,22 h32 Z', '#F3D58A', w=0, extra='opacity=".75"') for x in (800, 856, 912)))
    o.append('<g transform="translate(860,274) scale(.3) translate(-480,-240)">' + fin() + body() + '</g>')
    o += [f'<g class="as-fly"><g transform="scale(.86)">{carrier()}</g></g>', f'<g class="as-drive">{lorry()}<g transform="translate(-26,-42)">{barrel(196, 78)}</g></g>', f'<g class="as-sail"><g transform="scale(.8)">{ship()}</g></g>']
    return ''.join(o)


# ---------------------------------------------------------------- step 3: held and measured
def cradle(x, y, w):
    return (P(f'M{x - w / 2},{y - 26} Q{x},{y + 14} {x + w / 2},{y - 26} V{y + 14} H{x - w / 2} Z', '#D9601E', w=2.4, extra=ROUND))


J3, DEV, TGT = 525, (528, 338), (136, 256)      # where the sections meet; the measuring device; the heights of its targets


def three():
    o = [Q(0, 0, 1000, 440, 'url(#ashall)', 0, 0), Q(0, 372, 1000, 68, '#B7C3C9', 0, 0), P('M0,372 H1000', st='#97A5AC', w=2.4)]
    o.append(P('M130,376 H900', st=STEEL, w=6))
    def sec(cx, w, mv):
        frames = ''.join(P(f'M{x},{198 - 80} A32,80 0 0 0 {x},{198 + 80}', st='#A6B5BE', w=1.8) for x in range(int(cx - w / 2 + 40), int(cx + w / 2 - 10), 36))
        at = (cx - w * .28, cx + w * .28)
        up = (''.join(P(f'M{x},288 V350', st='#33495A', w=15) + P(f'M{x},288 V350', st='#DDE5E9', w=9) + ''.join(P(f'M{x - 5},{y} L{x + 5},{y - 4}', st='#8FA1AD', w=1.6) for y in (300, 310, 320)) for x in at)
              + f'<g transform="translate({cx},198)">{barrel(w, 160)}</g>' + frames + ''.join(cradle(x, 276, 92) for x in at))
        feet = ''.join(Q(x - 24, 332, 48, 40, STEEL, 4, 2.2) for x in at)
        return f'<g class="as-jx"><g class="as-jy">{up}</g>{feet}</g>' if mv else up + feet
    o += [sec(330, 390, False), sec(J3 + 165, 330, True)]
    # the measuring device and its beams: those to the moving section stretch with it (CSS)
    beam = lambda x, y, c='': f'<g class="{c}" style="transform-origin:{DEV[0]}px {DEV[1]}px"><path class="as-beam" d="M{DEV[0]},{DEV[1]} L{x},{y}" stroke="{RED}" stroke-width="2.6" stroke-dasharray="9 6"></path></g>'
    o.append(''.join(beam(470, y) + C(470, y, 6, CARD, 2.2) for y in TGT) + ''.join(beam(540, y, f'as-b{i}') for i, y in enumerate(TGT)) + '<g class="as-jx"><g class="as-jy">' + ''.join(C(540, y, 6, CARD, 2.2) for y in TGT) + '</g></g>')
    o.append(P('M528,356 L504,404 M528,356 L552,404 M528,356 V410', st=DARK, w=6, extra=ROUND) + Q(510, 324, 36, 34, BLUE, 8, 2.4) + C(528, 338, 8, '#CFE5F0', 2))
    o += [head(110, 404, 0, 2.4), head(902, 404, 3, 2.4)]
    return ''.join(o)


# ---------------------------------------------------------------- step 4: drill, seal, rivet
def four():
    o = [Q(0, 0, 1000, 440, 'url(#ashall)', 0, 0)]
    top, mid, low = 214, 244, 274
    for i, x0 in enumerate((20, 350, 680)):
        cx = x0 + 150
        o.append(Q(x0, 58, 300, 318, CARD, 16, 2.6) + f'<clipPath id="asp{i}"><rect x="{x0 + 2}" y="60" width="296" height="314" rx="14"></rect></clipPath><g clip-path="url(#asp{i})">')
        if i == 0:
            o.append(f'<g class="as-drill">{Q(cx - 34, 40, 68, 78, ORANGE, 8, 2.6)}{Q(cx - 20, 116, 40, 24, STEEL, 4, 2.4)}{P(f"M{cx - 11},140 V236 L{cx},254 L{cx + 11},236 V140 Z", "url(#assteel)", w=2.2)}<path class="as-twist" d="' + ' '.join(f'M{cx - 11},{y} L{cx + 11},{y - 12}' for y in range(152, 242, 14)) + f'" stroke="{N}" stroke-width="2.4" fill="none"></path></g>')
            for a, b in ((x0 - 10, cx - 13), (cx + 13, x0 + 310)):
                o += [Q(a, top, b - a, 30, 'url(#asbar)', 0, 2.4), Q(a, mid, b - a, 30, '#AEBCC5', 0, 2.4)]
            o.append(''.join(f'<g class="as-chip" style="--x:{dx}px;animation-delay:{-j * .17:.2f}s">{P(f"M{cx - 4 if dx < 0 else cx + 4},208 q6,-8 12,0", st="#8FA1AD", w=3.4, extra=ROUND)}</g>' for j, dx in enumerate((-60, 52, -38, 70, -80))))
        elif i == 1:
            o.append(Q(x0 - 10, 262, 147, 30, '#AEBCC5', 0, 2.4) + Q(cx + 13, 262, 160, 30, '#AEBCC5', 0, 2.4))
            o.append(f'<g class="as-seal" style="transform-origin:{x0}px 0">{Q(x0, 250, 137, 13, YELLOW, 6, 1.8)}{Q(cx + 13, 250, 137, 13, YELLOW, 6, 1.8)}</g>')
            o.append(f'<g class="as-upper">{Q(x0 - 10, 140, 147, 30, "url(#asbar)", 0, 2.4)}{Q(cx + 13, 140, 160, 30, "url(#asbar)", 0, 2.4)}</g>')
            o.append(f'<g class="as-gun">{P(f"M{x0 + 6},250 L{x0 + 34},206 L{x0 + 46},214 Z", CARD, w=2.2, extra=ROUND)}{P(f"M{x0 + 32},210 L{x0 + 62},162 L{x0 + 80},174 L{x0 + 48},218 Z", BLUE, w=2.4, extra=ROUND)}</g>')
        else:
            for a, b in ((x0 - 10, cx - 13), (cx + 13, x0 + 310)):
                o += [Q(a, top - 2, b - a, 28, 'url(#asbar)', 0, 2.4), Q(a, 240, b - a, 7, YELLOW, 0, 1.6), Q(a, 247, b - a, 28, '#AEBCC5', 0, 2.4)]
            o.append(P(f'M{cx - 13},212 V275 H{cx + 13} V212 Z', 'url(#asriv)', w=2.2) + P(f'M{cx - 32},212 Q{cx},176 {cx + 32},212 Z', 'url(#asriv)', w=2.4))
            o.append(f'<g class="as-tail" style="transform-origin:{cx}px 275px">{P(f"M{cx - 13},275 H{cx + 13} V303 H{cx - 13} Z", "url(#asriv)", w=2.2)}</g>')
            o.append(f'<g class="as-ham">{Q(cx - 30, 60, 60, 74, ORANGE, 8, 2.6)}{P(f"M{cx - 13},134 H{cx + 13} V172 Q{cx + 26},176 {cx + 30},190 H{cx - 30} Q{cx - 26},176 {cx - 13},172 Z", STEEL, w=2.4, extra=ROUND)}</g>')
            o.append(f'<g class="as-anvil">{P(f"M{cx - 46},303 H{cx + 46} V330 H{cx + 18} V390 H{cx - 18} V330 H{cx - 46} Z", STEEL, w=2.6, extra=ROUND)}</g>')
        o.append('</g>')
    o.append(''.join(P(f'M{x},216 l14,12 l-14,12', st=RUST, w=6, extra=ROUND) for x in (328, 658)))
    return ''.join(o)


# ---------------------------------------------------------------- step 5: it becomes an aircraft
def hall():
    return (Q(0, 0, 1000, 440, 'url(#ashall)', 0, 0) + ''.join(P(f'M{x},14 l-46,120 h92 Z', '#FFFFFF', w=0, extra='opacity=".4"') for x in range(120, 1000, 190)) + Q(0, 0, 1000, 14, STEEL, 0, 0)
            + Q(0, GROUND, 1000, 440 - GROUND, '#B7C3C9', 0, 0) + P(f'M0,{GROUND} H1000', st='#97A5AC', w=2.4))


def five():
    o = [hall(), '<g transform="translate(20,0)">']
    o.append(f'<g class="as-fin">{P("M250,-120 V112", st=DARK, w=3)}{P("M250,112 l-16,16 M250,112 l16,18", st=DARK, w=3)}{fin()}</g>')
    o.append(f'<g class="as-stand">{"".join(P(f"M{x - 26},{GROUND} L{x - 8},284 H{x + 8} L{x + 26},{GROUND} M{x - 18},{GROUND - 36} H{x + 18}", st=YELLOW, w=6, extra=ROUND) + Q(x - 24, 276, 48, 10, STEEL, 3, 2) for x in (356, 610))}</g><clipPath id="aswell"><rect x="0" y="262" width="1000" height="178"></rect></clipPath><g clip-path="url(#aswell)"><g class="as-legs">{GEAR()}</g></g>' + body() + wing())
    o.append(f'<g class="as-tp">{tailplane()}</g>')
    o.append(f'<g class="as-eng">{engine()}<g class="as-cart">{P(f"M{e + 2},332 H{e + 90} V344 H{e + 2} Z M{e + 20},344 L{e + 70},{GROUND - 14} M{e + 70},344 L{e + 20},{GROUND - 14}", YELLOW, w=2.6)}{Q(e, GROUND - 16, 92, 8, STEEL, 2, 2)}</g></g></g>')
    o.append(''.join(P(f'M{x},{GROUND} V292 M{x + 34},{GROUND} V292 M{x},{GROUND - 26} H{x + 34} M{x},{GROUND - 54} H{x + 34} M{x - 8},290 H{x + 60}', st=ORANGE, w=4) for x in (812,)) + head(842, 288, 2, 1.9) + head(880, 376, 0, 2.2) + head(120, 376, 4, 2.2))
    # four stations: the lamp of the one at work is lit
    o.append(P('M330,418 H670', st='#7D909D', w=5) + ''.join(C(x, 418, 11, '#E6EDEF', 2.6) + f'<g class="as-lamp{i}">{C(x, 418, 11, GREEN, 2.6)}</g>' for i, x in enumerate((330, 443, 557, 670))))
    return ''.join(o)


# ---------------------------------------------------------------- step 6: switched on, painted, weighed
def six():
    o = [sky(), cloud(330, 60, 1.6), cloud(620, 128, 1.2), Q(0, GROUND, 1000, 62, '#C3CACC', 0, 0), P(f'M0,{GROUND} H1000', st='#97A5AC', w=2.4)]
    o.append('<g transform="translate(-60,-6)">' + fin('#E3E9EC'))
    o.append(f'<clipPath id="asfin"><path d="{FINP}"></path></clipPath><g clip-path="url(#asfin)"><g class="as-paint" style="transform-origin:0 100px"><rect x="180" y="100" width="150" height="112" fill="{ORANGE}"></rect></g></g>' + P(FINP, w=2.6))
    o.append(f'<g class="as-spray">{P("M196,104 L170,96 M196,104 L168,106 M196,104 L172,116", st=ORANGE, w=0)}{P("M176,104 L150,92 V116 Z", "#F3B98F", w=0, extra=chr(111) + "pacity=" + chr(34) + ".7" + chr(34))}{Q(110, 95, 40, 18, BLUE, 5, 2.4)}{P("M118,113 L112,134 H126 L130,113 Z", DARK, w=2)}</g>')
    o.append(GEAR() + body() + wing() + tailplane() + engine() + f'<g class="as-beacon"><circle cx="520" cy="188" r="22" fill="{RED}" opacity=".3"></circle>{C(520, 188, 6, RED, 1.6)}</g><g class="as-beacon">{C(754, 246, 5, "#FFF3C4", 1.4)}<path d="M760,244 L860,222 V272 L760,250 Z" fill="#FFF3C4" opacity=".6"></path></g></g>')
    # scales under the wheels
    o += [Q(326, 372, 80, 12, DARK, 3, 2.2), Q(576, 374, 56, 10, DARK, 3, 2.2)]
    o += [Q(x, 392, 92, 38, CARD, 8, 2.4) for x in (320, 558)]
    # the first flight
    o.append(P('M770,344 Q880,330 950,60', st=BLUE, w=3, extra='stroke-dasharray="3 10" stroke-linecap="round"') + f'<g class="as-first"><g transform="scale(.2)">{ax.side()}</g></g>')
    return ''.join(o)


def svg():
    o = [sky(), defs()] + [f'<g class="as-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, three, four, five, six))]
    L = [(500, 34, 'middle', 1, .4, 'mill'), (939, 363, 'middle', 1, .9, 'num'), (986, 406, 'end', 1, 1.3, 'trace')]
    L += [(24, 34, 'start', 2, .4, 'air'), (24, 179, 'start', 2, .9, 'road'), (980, 430, 'end', 2, 1.4, 'sea'), (856, 176, 'middle', 2, 1.8, 'hall')]
    L += [(330, 98, 'middle', 3, .4, 'fixed'), (735, 98, 'middle', 3, .8, 'moves'), (528, 430, 'middle', 3, 1.3, 'laser'), (290, 402, 'middle', 3, 1.8, 'cradle')]
    L += [(170, 42, 'middle', 4, .4, 'drill'), (500, 42, 'middle', 4, 1, 'seal'), (830, 42, 'middle', 4, 1.6, 'rivet'), (170, 410, 'middle', 4, .6, 'd2'), (500, 410, 'middle', 4, 1.2, 's2'), (830, 410, 'middle', 4, 1.8, 'r2')]
    L += [(350, 130, 'start', 5, .8, 'fin'), (604, 338, 'start', 5, 7.8, 'eng'), (344, 340, 'end', 5, 5, 'gear'), (310, 424, 'end', 5, .4, 'stat')]
    L += [(24, 60, 'start', 6, .4, 'paint'), (366, 416, 'middle', 6, 1, 'w1'), (604, 416, 'middle', 6, 1, 'w2'), (24, 416, 'start', 6, .9, 'weigh'), (500, 150, 'middle', 6, 1.5, 'power'), (960, 38, 'end', 6, 2, 'first')]
    o.append(labels('as', L, {k: 'sm' for k in ('trace', 'num', 'd2', 's2', 'r2', 'w1', 'w2', 'cradle')}))
    return wrap_svg(''.join(o))


gather = smooth((0, 0), (.45, 0), (.7, 1), (.82, 1), (1, 0))
into = lambda a, b, d: (lambda t: smooth((0, 1), (a, 1), (b, 0), (.94, 0), (1, 1))(t) * d)
jx = smooth((0, 84), (.12, 84), (.55, 0), (.9, 0), (1, 84))
jy = smooth((0, 14), (.3, 14), (.68, 0), (.9, 0), (1, 14))
drill = smooth((0, 0), (.1, 0), (.45, 40), (.6, 40), (.85, 0), (1, 0))
seal = smooth((0, 0), (.06, 0), (.5, 1), (.94, 1), (1, 0))
close = smooth((0, 0), (.55, 0), (.72, 1), (.94, 1), (1, 0))
squash = smooth((0, 0), (.15, 0), (.6, 1), (.92, 1), (1, 0))
paint = smooth((0, 0), (.05, 0), (.42, 1), (.95, 1), (1, 0))
trav = lambda x0, x1, y: (lambda t: f'transform:translate({x0 + (x1 - x0) * t:.0f}px,{y}px);opacity:{clamp(t / .06) * clamp((1 - t) / .06):.2f}')


def climb(t):
    u = clamp((t - .35) / .6)
    x, y = (1 - u) ** 2 * 770 + 2 * u * (1 - u) * 880 + u * u * 950, (1 - u) ** 2 * 344 + 2 * u * (1 - u) * 330 + u * u * 60
    a = math.degrees(math.atan2(2 * (1 - u) * -14 + 2 * u * -270, 2 * (1 - u) * 110 + 2 * u * 70))
    return f'transform:translate({x:.0f}px,{y:.0f}px) rotate({a * .45:.0f}deg);opacity:{clamp(u / .08) * clamp((1 - t) / .04):.2f}'


def lamp(i):
    return lambda t: f'opacity:{1 if t >= i * .2 + .02 and t < .95 else 0}'


CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'as-s{k}', [k]) for k in range(1, 7)),
    f'{S} .as-part{{animation:as-part 9s linear infinite}}@keyframes as-part{{' + ''.join(f'{i * 5}%{{transform:translate(calc(var(--x)*{gather(i / 20):.3f}),calc(var(--y)*{gather(i / 20):.3f})) scale({1 - .55 * gather(i / 20):.3f});opacity:{1 - .75 * gather(i / 20) ** 3:.2f}}}' for i in range(21)) + '}',
    f'{S} .as-wave{{animation:as-wave 1.6s linear infinite}}@keyframes as-wave{{to{{stroke-dashoffset:180}}}}',
    loop('as-fly', trav(-40, 690, 124), .42, 11, 24), loop('as-drive', trav(-60, 640, 270), .5, 11, 24), loop('as-sail', trav(60, 590, 390), .5, 14, 24),
    loop('as-jx', lambda t: f'transform:translateX({jx(t):.1f}px)', .1, 8, 40), loop('as-jy', lambda t: f'transform:translateY({jy(t):.1f}px)', .1, 8, 40), ''.join(loop(f'as-b{i}', lambda t, v=y - DEV[1]: f'transform:matrix(1,0,{jx(t) / v:.4f},{1 + jy(t) / v:.4f},0,0)', .1, 8, 40) for i, y in enumerate(TGT)), f'{S} .as-beam{{animation:as-beam .5s linear infinite}}@keyframes as-beam{{to{{stroke-dashoffset:-15}}}}',
    loop('as-drill', lambda t: f'transform:translateY({drill(t):.1f}px)', .5, 5, 40), f'{S} .as-twist{{animation:as-twist .18s linear infinite}}@keyframes as-twist{{to{{transform:translateY(14px)}}}}',
    f'{S} .as-chip{{animation:as-chip .85s ease-out infinite}}@keyframes as-chip{{from{{transform:none;opacity:1}}60%{{opacity:1}}to{{transform:translate(var(--x),-46px) rotate(160deg);opacity:0}}}}',
    loop('as-seal', lambda t: f'transform:scaleX({max(.001, seal(t)):.3f})', .5, 7, 40), loop('as-gun', lambda t: f'transform:translateX({226 * seal(t):.0f}px);opacity:{1 - close(t):.2f}', .5, 7, 40), loop('as-upper', lambda t: f'transform:translateY({80 * close(t):.1f}px)', .5, 7, 40),
    loop('as-tail', lambda t: f'transform:scale({1 + .95 * squash(t):.3f},{1 - .5 * squash(t):.3f})', .7, 5, 40), loop('as-anvil', lambda t: f'transform:translateY({-14 * squash(t) + (0 if .12 < t < .93 else 18 * (1 - clamp(t / .12)) if t <= .12 else 18 * clamp((t - .93) / .07)):.1f}px)', .7, 5, 40),
    loop('as-ham', lambda t: f'transform:translateY({(-7 * abs(math.sin(40 * t)) if .15 < t < .62 else 0):.1f}px)', 0, 5, 60),
    loop('as-fin', lambda t: f'transform:translateY({into(.06, .2, -230)(t):.0f}px)', .85, 11, 60), loop('as-tp', lambda t: f'transform:translateX({into(.2, .32, -210)(t):.0f}px)', .85, 11, 60),
    loop('as-legs', lambda t: f'transform:translateY({into(.36, .5, -124)(t):.0f}px)', .85, 11, 60), loop('as-stand', lambda t: f'opacity:{clamp((.56 - t) / .04) if t < .95 else clamp((t - .95) / .05):.2f}', .85, 11, 60),
    loop('as-eng', lambda t: f'transform:translate({into(.52, .66, 480)(t):.0f}px,{8 * smooth((0, 1), (.66, 1), (.74, 0), (.94, 0), (1, 1))(t):.1f}px)', .85, 11, 60), loop('as-cart', lambda t: f'opacity:{clamp((.78 - t) / .04) if t < .97 else 1:.2f}', .9, 11, 60),
    ''.join(loop(f'as-lamp{i}', lamp(i), .85, 11, 50) for i in range(4)),
    f'{S} .as-elev{{animation:as-elev 1.6s ease-in-out infinite alternate}}@keyframes as-elev{{from{{transform:rotate(-14deg)}}to{{transform:rotate(14deg)}}}}', f'{S}.c5 .as-elev{{animation:none}}',
    loop('as-paint', lambda t: f'transform:scaleY({max(.001, paint(t)):.3f})', .7, 12, 50), loop('as-spray', lambda t: f'transform:translate({6 + 38 * paint(t) + 5 * math.sin(60 * t):.0f}px,{8 + 88 * paint(t):.0f}px);opacity:{1 if t < .42 else clamp((.5 - t) / .08) if t < .95 else clamp((t - .95) / .05):.2f}', .9, 12, 60),
    f'{S} .as-beacon{{animation:as-beacon 1.2s ease-in-out infinite}}@keyframes as-beacon{{0%,40%{{opacity:1}}60%,90%{{opacity:.15}}}}',
    loop('as-first', climb, .72, 12, 60),
])

ENTRY = """{ id: 'assembly', cls: 'an-assembly', ms: 11000, words: ['final-assembly', 'jig', 'sealant', 'rivet', 'fuselage', 'frames-stringers'], title: t('From parts to aircraft'), steps: [
      [t('Millions of parts'), t('An airliner has millions of parts, if you count every rivet. Many companies in many countries make them. Important parts carry a number, so that people can always trace where they came from.')],
      [t('Large sections first'), t('Factories build whole sections: nose, middle, tail and wings. That way many teams can work at the same time. Pipes and wires are already inside when a section leaves by road, by sea or by air.')],
      [t('Held in exactly the right place'), t('In the assembly hall, frames called jigs and cradles hold the sections still. Lasers measure exactly where they are. Then jacks move them, a tiny bit at a time, until they fit.')],
      [t('Joined for good'), t('Holes are drilled through both parts. Sealant goes between them, to keep air in and water out. Then rivets hold them together: thousands of them for one aircraft.')],
      [t('It becomes an aircraft'), t('The tail, the landing gear and the engines are fitted, then the cabin inside. The aircraft moves from station to station, and at each one the same work is done on every aircraft.')],
      [t('Switched on and checked'), t('Now the power goes on, and controls, lights and wheels are tried on the ground. The aircraft is painted and weighed, because the crew must know its weight and balance. Test pilots fly it before an airline gets it.')]] },"""

LABELS = ("as_mill: t('Millions of parts'), as_num: t('No. 4718'), as_trace: t('Easy to trace'), "
          "as_air: t('The tail comes by air'), as_road: t('The middle comes by road'), as_sea: t('The wings come by sea'), as_hall: t('Assembly hall'), "
          "as_fixed: t('This section stays still'), as_moves: t('This one is moved'), as_laser: t('Lasers measure'), as_cradle: t('Cradles and jacks'), "
          "as_drill: t('1. Drill'), as_seal: t('2. Seal'), as_rivet: t('3. Rivet'), as_d2: t('A hole through both sheets'), as_s2: t('Keeps air in and water out'), as_r2: t('The end is pressed flat'), "
          "as_fin: t('Tail'), as_eng: t('Engine'), as_gear: t('Landing gear'), as_stat: t('Station by station'), "
          "as_paint: t('Painted'), as_w1: t('38 t'), as_w2: t('4 t'), as_weigh: t('Weighed at the wheels'), as_power: t('Lights and controls tried'), as_first: t('First flight')")

TERMS = [
    ('rivet', 'Airframe', 'Rivet', 'A metal pin that joins two sheets for good. One end has a head; the other end is pressed flat once it is in the hole.', None, ['rivet', 'rivets']),
    ('jig', 'Airframe', 'Jig', 'A strong frame that holds parts in exactly the right place while they are joined.', None, ['jig', 'jigs']),
    ('sealant', 'Airframe', 'Sealant', 'A soft, sticky paste between two parts. It hardens a little and keeps air, fuel and water where they belong.', None, ['sealant']),
    ('final-assembly', 'Airframe', 'Final assembly', 'The last part of building an aircraft: the finished sections, wings, tail, landing gear and engines come together in one hall.', None, ['final assembly']),
]

DEEP = r"""{
      eqs: [
        ['q = Δp r', t('Pull on a joint along the cabin'), t('q equals delta p times r'),
          t('The force for each metre of the joint. It grows with the pressure and with the width of the cabin.')],
        ['F = τ π d² / 4', t('What one rivet can carry'), t('F equals tau times pi times d squared divided by 4'),
          t('The sheets try to cut the rivet in two. A rivet twice as thick carries four times as much.')],
        ['n = 1.5 q / F', t('Rivets for each metre'), t('n equals 1.5 times q divided by F'),
          t('1.5 is the safety factor: the joint must hold half as much again.')]],
      sym: [['q', t('Pull on each metre of the joint'), 'kN/m'], ['Δp', t('Pressure difference'), 'kPa'], ['r', t('Radius of the cabin'), 'm'], ['F', t('What one rivet can carry'), 'kN'], ['τ', t('Shear strength of the rivet'), 'MPa'], ['d', t('Thickness of the rivet'), 'mm'], ['n', t('Rivets for each metre'), '–']],
      words: t('Real joints have more rivets than this, in several rows, so that each one works less hard flight after flight. Glue is often used as well. Composite parts are bonded or bolted, because hammering a rivet could damage the layers. Large pieces made in one go need fewer joints, and that saves both weight and work.'),
      exH: t('Worked example: a joint along the cabin'),
      ex: [t('The cabin holds 57 kPa more than the air outside. Its radius is 2 m.'),
        t('Each metre of the joint is pulled with 57 × 2 = 114 kN, about the weight of 12 tonnes.'),
        t('An aluminium rivet 4.8 mm thick has an area of 18.1 mm². At 180 MPa it carries about 3.3 kN.'),
        t('114 ÷ 3.26 = 35 rivets for each metre.'),
        t('With the safety factor of 1.5 that is 53, in two or three rows.')],
      calc: { note: t('Aluminium rivets, 180 MPa, each cut in one place. Only the pressure counts here.'),
        inputs: [{ k: 'p', label: t('Pressure difference'), min: 30, max: 70, step: 1, val: 57, unit: 'kPa' },
          { k: 'r', label: t('Radius of the cabin'), min: 1, max: 3.5, step: 0.05, val: 2, unit: 'mr' },
          { k: 'd', label: t('Thickness of the rivet'), min: 3.2, max: 6.4, step: 0.1, val: 4.8, unit: 'mm' }],
        run: (x, U) => { const r = U.P.rivet(x.p, x.r, x.d), n = Math.ceil(r.n15 - 1e-9);
          return { rows: [[t('Pull on each metre of the joint'), U.nf(r.q) + ' kN'], [t('What one rivet can carry'), U.nf(r.one, 1) + ' kN'], [t('Rivets for each metre'), U.nf(n)]],
            say: n > 80 ? t('Very many: thicker rivets or a stronger joint would be better.') : t('These fit in two or three rows.') }; } },
      src: [[t('Airbus: How an aircraft is produced'), 'https://www.airbus.com/en/products-services/commercial-aircraft/the-life-cycle-of-an-aircraft/production', t('millions of pieces, five large sections')],
        [t('Boeing Distribution: Data of an aircraft rivet'), 'https://shop.boeing.com/cpd/bdsis4_nas1241ad4-16', t('shear strength 26,000 psi, about 180 MPa')]] }"""

QUIZ = r"""[
  [t('Why is an airliner built in large sections first?'), t('Many teams can work at the same time.'),
   [t('It makes the aircraft lighter.'), t('Halls are always small.'), t('The sections fly there on their own.')],
   t('Each section gets its pipes and wires before it is joined to the others.'), 2],
  [t('What does a jig do?'), t('It holds parts in exactly the right place.'),
   [t('It mixes the paint.'), t('It starts the engines.'), t('It lifts the pilot.')],
   t('Only then do the holes and edges fit together.'), 3],
  [t('Why is there sealant in a joint?'), t('To keep air in and water out.'),
   [t('To make it shine.'), t('To make it heavier.'), t('To make it bend.')],
   t('Rivets hold the parts together, and sealant closes the gap between them.'), 4],
  [t('Why do important parts have a number?'), t('So that people can trace them.'),
   [t('To count the passengers.'), t('For decoration.'), t('To set the ticket price.')],
   t('If something is wrong with one part, others from the same batch can be found.'), 1],
  [t('Why is a finished aircraft weighed?'), t('The crew must know its weight and balance.'),
   [t('It is sold by the kilogram.'), t('To test the floor.'), t('To choose the paint.')],
   t('Speeds for take-off and landing depend on the weight.'), 6]]"""

if __name__ == '__main__':
    install('assembly', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
