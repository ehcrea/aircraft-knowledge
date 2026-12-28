"""How it works: the jet age (an-jetage). Two inventors (step 1), the first jet airliner (2), cracks in the metal (3), the
wide cabins of 1970 (4), twice the speed of sound (5) and learning from every accident (6).

    python3 tools/drawings/lesson_jetage.py

To scale: the two cabins of step 4 (3.95 m and 6.2 m wide, 42 units for a metre), the two times of step 5 and the two bars
of step 6 (3.5 and 5.6 million flights, IATA). The aircraft are our own simple drawings.
"""
import math

import lesson_axes as ax
from lesson_balloon import head, SHIRT, FACE
from lesson_crossings import metal
from lesson_forces import P, Q, C
from lesson_prop import loop as _loop, smooth
from lessonkit import (N, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, RED, GREY, STRIP_H, sky, cloud, labels, step_css, show_css, strip, wrap_svg, install)

S = '.an.an-jetage'
CARD, STEEL, DARK, WOOD = '#FFFDF8', '#B9C6CE', '#2A3F4E', '#B08350'
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'
loop = lambda *a, **k: _loop(*a, **k).replace('.an.an-prop', S)
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
flow = lambda d, c, w=5: f'<path class="ja-flow" d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round"></path>'
wind = lambda x, y, w=110: f'<path class="ja-flow" d="M{x},{y} H{x - w}" stroke="#FFFFFF" stroke-width="4" fill="none" stroke-linecap="round"></path>'


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a[0]}"' if a else '') + '></stop>' for o, c, *a in st) + '</linearGradient>'
    return (ax.defs() + '<defs>' + lin('crmetal', 1, (0, '#F7FAFB'), (.35, '#DCE4E8'), (.7, '#AEBCC5'), (1, '#7D8F9A')) + lin('jatube', 1, (0, '#7D8F9A'), (.3, '#E9EFF2'), (.6, '#C3CFD6'), (1, '#6E818D')) + lin('jahigh', 1, (0, '#7FB0D2'), (.55, '#A9CADC'), (1, '#DCE9EF'))
            + lin('jawater', 1, (0, '#A8D2E4'), (1, '#6FA9C4')) + lin('jaair', 0, (0, '#CFE5F0'), (.4, '#9CC3DA'), (.55, '#F5B26B'), (.75, '#EE8A3E'), (1, '#F6CFA6')) + lin('jaedge', 1, (0, '#6FA3C8'), (.6, '#9CC3DA'), (1, '#C7DFEA')) + lin('jasea', 1, (0, '#8DB9CE'), (1, '#6596B2'))
            + '<radialGradient id="jahot"><stop offset="0" stop-color="#C2412F"></stop><stop offset=".45" stop-color="#EE8A3E" stop-opacity=".85"></stop><stop offset="1" stop-color="#F3CB66" stop-opacity="0"></stop></radialGradient>'
            + '<radialGradient id="jawarm"><stop offset="0" stop-color="#F0B355" stop-opacity=".8"></stop><stop offset="1" stop-color="#F3CB66" stop-opacity="0"></stop></radialGradient></defs>')


# ---------------------------------------------------------------- step 1: the same idea twice
def sketch(x, y):
    """A small engine drawn on paper."""
    return f'<g transform="translate({x},{y})">' + P('M-46,-14 Q-20,-22 6,-16 L44,-9 V9 L6,16 Q-20,22 -46,14 Z M-46,0 H40 M-28,-15 V15 M-20,-16 V16 M-12,-16 V16 M14,-12 V12', st=BLUE, w=2.2, extra=ROUND) + '</g>'


def small_jet():
    """A small early jet with one engine in the body, nose right."""
    return (P('M-96,-10 L-118,-52 Q-104,-60 -90,-50 L-58,-16 Z', 'url(#crmetal)', w=2.2) + P('M-112,-8 Q-40,-26 30,-24 H62 Q88,-20 94,-14 V14 Q80,22 40,24 Q-40,22 -112,8 Z', 'url(#crmetal)', w=2.6) + P('M94,-14 Q86,0 94,14 Q100,0 94,-14 Z', DARK, w=1.8)
            + P('M4,-23 Q14,-37 32,-37 Q48,-35 56,-22 Z', '#8FB9CE', w=2) + P('M-24,4 Q12,-6 42,2 Q46,8 38,11 Q0,14 -24,9 Z', 'url(#crmetal)', w=2) + P('M-118,-4 L-82,-9 V-3 L-118,2 Z', 'url(#crmetal)', w=1.8) + P('M-112,-6 L-104,0 L-112,6 Z', DARK, w=1))


def one():
    o = []
    for x, i, wall in ((16, 0, '#E9E2D2'), (684, 2, '#DDE7E9')):
        o += [Q(x, 16, 300, 184, wall, 14, 2.6), P(f'M{x + 1},170 H{x + 299} V186 Q{x + 299},199 {x + 286},199 H{x + 14} Q{x + 1},199 {x + 1},186 Z', WOOD, w=0)]
        o.append(P(f'M{x + 118},170 L{x + 132},76 M{x + 252},170 L{x + 238},76', st='#7A5630', w=6) + Q(x + 116, 60, 138, 82, CARD, 4, 2.4) + sketch(x + 185, 101) + head(x + 72, 170, i, 3.2) + P(f'M{x + 84},142 L{x + 116},122', st=SHIRT[i], w=9, extra=ROUND) + f'<g class="ja-pen">{P(f"M{x + 116},122 L{x + 134},112", st=ORANGE, w=4, extra=ROUND)}</g>')
    o.append(f'<g transform="translate(500,130)"><g class="ja-hov">{small_jet()}</g></g>' + wind(384, 186, 50) + wind(660, 76, 60))
    # the engine, cut open: inlet, wheel that squeezes the air, flames, turbine, jet
    o += [P('M150,232 Q230,222 320,238 L420,226 H600 Q700,232 800,262 V378 Q700,408 600,414 H420 L320,402 Q230,418 150,408 Z', 'url(#jatube)', w=3), P('M150,250 Q240,244 330,262 L430,246 H590 Q700,252 800,276 V364 Q700,388 590,394 H430 L330,378 Q240,396 150,390 Z', 'url(#jaair)', w=2)]
    o.append(P('M250,312 Q280,302 330,304 H700 Q750,308 770,320 Q750,332 700,336 H330 Q280,338 250,328 Z', 'url(#jatube)', w=2.4))
    o += [f'<g class="ja-spin">{P(f"M{x},{306 - h} L{x + 12},304 V336 L{x},{334 + h} L{x - 10},336 V304 Z", c, w=2)}</g>' for x, h, c in ((334, 38, STEEL), (366, 48, STEEL), (398, 52, STEEL), (642, 48, '#C98F6A'), (674, 46, '#C98F6A'))]
    o.append(''.join(f'<g class="ja-fire" style="animation-delay:{-i * .13:.2f}s;transform-origin:460px {y}px">{P(f"M456,{y} Q500,{y - 20} 590,{y} Q500,{y + 20} 456,{y} Z", "#F08A2C", w=0)}{P(f"M462,{y} Q500,{y - 10} 548,{y} Q500,{y + 10} 462,{y} Z", "#FFE9A8", w=0)}</g>' for i, y in enumerate((276, 364))))
    o += [flow(d, BLUE) for d in ('M20,268 H230', 'M20,320 H230', 'M20,372 H230')] + [flow(d, RUST, 6) for d in ('M716,292 L970,280', 'M786,320 H980', 'M716,348 L970,360')]
    return ''.join(o)


# ---------------------------------------------------------------- step 2: higher and faster
def liner():
    """An early jet airliner: slim, swept wings, the engines buried where wing and body meet. Nose right, about 380 long."""
    o = [P('M-150,-14 L-204,-84 Q-186,-94 -166,-82 L-94,-24 Z', FIN, w=2.6), P('M-206,-4 Q-110,-32 0,-34 H128 Q176,-28 190,0 Q174,26 124,30 H0 Q-110,24 -206,6 Z', 'url(#crmetal)', w=2.8), P('M-190,-9 Q-90,-20 0,-21 H176', st=BLUE, w=3)]
    o.append(P('M134,-31 L160,-22 L172,-10 L142,-12 Z', '#5E8CA8', w=2) + ''.join(Q(x, -15, 13, 13, FIN, 4, 0) for x in range(-104, 128, 23)) + P('M-214,-4 L-150,-14 L-140,-7 L-206,4 Z', 'url(#crmetal)', w=2))
    return ''.join(o) + P('M70,10 L26,2 Q-30,16 -96,44 L-70,46 Q10,34 62,24 Z', 'url(#crmetal)', w=2.4) + ''.join(P(f'M{x},{y} l14,-3 l-4,11 l-13,3 Z', DARK, w=1.4) for x, y in ((44, 8), (24, 11)))


def two():
    o = [Q(0, 0, 1000, 440, 'url(#jahigh)', 0, 0), P('M0,400 C160,384 340,404 520,392 S860,386 1000,400 V440 H0 Z', '#9DB291', w=0)]
    o += [cloud(x, y, k) for x, y, k in ((60, 236, 2.2), (300, 224, 2.6), (580, 238, 2.3), (820, 224, 2.5))] + [wind(x, y, 140) for x, y in ((980, 60), (460, 40), (240, 170))]
    o.append('<g class="ja-prop"><g class="ja-shake"><g transform="scale(.74)">' + metal().replace('cr-leg', 'ja-hide').replace('cr-ed', 'ja-ed') + '</g></g></g>')
    o.append(f'<g class="ja-jet">{liner()}</g>')
    return ''.join(o)


# ---------------------------------------------------------------- step 3: the water tank and the crack
def corner(cx, cy, r, crack):
    """The corner of an opening in the skin: how the stress gathers round it."""
    o = [f'<clipPath id="jac{cx}"><rect x="{cx - 104}" y="{cy - 74}" width="208" height="148" rx="10"></rect></clipPath><g clip-path="url(#jac{cx})">', Q(cx - 104, cy - 74, 208, 148, '#CBD6DC', 0, 0)]
    o.append(''.join(P(f'M{x},{cy - 74} V{cy + 74}', st='#B4C2CA', w=1.6) for x in range(cx - 92, cx + 104, 28)))
    hx, hy = cx - 8, cy + 6
    o.append(f'<circle class="ja-pulse" cx="{hx + r * .3:.0f}" cy="{hy - r * .3:.0f}" r="{64 if crack else 46}" fill="url(#{"jahot" if crack else "jawarm"})"></circle>')
    o.append(P(f'M{cx - 130},{hy} H{hx - r} Q{hx},{hy} {hx},{hy + r} V{cy + 100} H{cx - 130} Z', '#DCEBF2', w=3.4))
    if crack:
        o.append(f'<path class="ja-crack" d="M{hx - 1},{hy + 1} l14,-9 l6,-12 l15,-7 l8,-13 l17,-8 l12,-14 l20,-9" stroke="{N}" stroke-width="4" fill="none" pathLength="100" stroke-dasharray="100 100" {ROUND}></path>')
    return ''.join(o) + '</g>' + f'<rect x="{cx - 104}" y="{cy - 74}" width="208" height="148" rx="10" fill="none" stroke="{N}" stroke-width="2.6"></rect>'


def three():
    o = [Q(0, 0, 1000, 440, '#DFE6E8', 0, 0), Q(0, 372, 1000, 68, '#A9B5BB', 0, 0)]
    # the tank
    o += [P('M28,96 V384 H668 V96', st=DARK, w=14, extra=ROUND), Q(35, 128, 626, 250, 'url(#jawater)', 0, 0), P('M35,128 q26,-7 52,0 t52,0 t52,0 t52,0 t52,0 t52,0 t52,0 t52,0 t52,0 t52,0 t52,0 t52,0', st='#FFFFFF', w=3)]
    o.append(''.join(P(f'M{x},384 V306', st='#6C818E', w=10) for x in (190, 470)))
    body = (P('M92,254 Q116,196 200,190 H520 Q600,196 626,252 Q602,312 520,318 H200 Q116,312 92,254 Z', 'url(#crmetal)', w=3) + ''.join(P(f'M{x},191 V317', st='#8FA1AD', w=1.6) for x in range(210, 530, 44)) + ''.join(Q(x, 226, 26, 26, FIN, 3, 1.6) for x in range(219, 510, 44)) + P('M544,210 L578,222 L594,240 H554 Z', '#5E8CA8', w=2))
    o.append(f'<g class="ja-press" style="transform-origin:360px 254px">{body}</g>')
    o.append(C(495, 226, 24, 'none', 4, RUST) + P('M517,216 L742,96 M514,241 L742,190', st=RUST, w=2.4, extra='stroke-dasharray="7 6"'))
    # the pump and its dial
    o.append(P('M92,254 H62 V64 H128', st='#5C7180', w=10, extra=ROUND) + C(152, 62, 32, CARD, 3) + ''.join(P(f'M{152 + 26 * math.cos(math.radians(a)):.1f},{62 + 26 * math.sin(math.radians(a)):.1f} L{152 + 20 * math.cos(math.radians(a)):.1f},{62 + 20 * math.sin(math.radians(a)):.1f}', w=2) for a in range(150, 400, 30)) + f'<g class="ja-dial" style="transform-origin:152px 62px">{P("M152,62 V40", st=RUST, w=4, extra=ROUND)}</g>' + C(152, 62, 5, DARK, 0))
    o += [Q(724, 16, 260, 408, CARD, 14, 2.6), corner(854, 132, 5, True), corner(855, 326, 62, False)]
    return ''.join(o)


# ---------------------------------------------------------------- step 4: one aisle and two
M4 = 42


def cabin(cx, cy, r, groups, hold, k):
    """A cabin seen from the front; groups: how many seats stand side by side between the aisles."""
    fl = cy + .62 * M4
    half = math.sqrt(r * r - (fl - cy) ** 2)
    o = [C(cx, cy, r, 'url(#crmetal)', 3), C(cx, cy, r - 7, '#FBF3E0', 1.8), P(f'M{cx - half + 6:.0f},{fl:.0f} A{r - 7},{r - 7} 0 0 0 {cx + half - 6:.0f},{fl:.0f} Z', '#C5D0D6', w=2), P(f'M{cx - half + 5:.0f},{fl:.0f} H{cx + half - 5:.0f}', w=4)]
    n, a = sum(groups), .5 * M4
    w = .47 * M4
    x = cx - (n * w + a * (len(groups) - 1)) / 2
    j = 0
    for g in groups:
        for _ in range(g):
            m = x + w / 2
            o.append(Q(round(m - w * .43, 1), round(fl - 42, 1), round(w * .86, 1), 36, ('#4F7C98', '#5C8BA8')[j % 2], 5, 1.4) + C(round(m, 1), round(fl - 40, 1), 6, FACE[(j * 5 + k) % 6], 1.2) + P(f'M{m - 7:.1f},{fl - 12:.0f} V{fl - 24:.0f} Q{m:.1f},{fl - 38:.0f} {m + 7:.1f},{fl - 24:.0f} V{fl - 12:.0f} Z', SHIRT[(j + k) % 6], w=1))
            x, j = x + w, j + 1
        x += a
    top = fl - 2.05 * M4
    wid = math.sqrt(max(0, (r - 9) ** 2 - (top - cy) ** 2))
    o += [P(f'M{cx + s * wid:.0f},{top:.0f} Q{cx + s * (wid - 22):.0f},{top + 2:.0f} {cx + s * (wid - 24):.0f},{top + 16:.0f} L{cx + s * math.sqrt((r - 8) ** 2 - (top + 26 - cy) ** 2):.0f},{top + 26:.0f} Z', '#FFFFFF', w=1.6) for s in (-1, 1)]
    o += [Q(round(cx + dx), round(fl + 10), bw, bh, c, 3, 1.6) for dx, bw, bh, c in hold]
    return ''.join(o)


def four():
    o = [P('M0,392 H1000 V440 H0 Z', '#C9D0CF', w=0), P('M0,392 H1000', st='#9AA7AD', w=2)]
    o.append(cabin(150, 262, 3.95 / 2 * M4, (3, 3), ((-34, 30, 24, '#B98F5E'), (4, 26, 24, '#7E98A8')), 0))
    o.append(cabin(456, 220, 6.2 / 2 * M4, (3, 4, 3), ((-70, 62, 50, '#7E98A8'), (4, 62, 50, '#B98F5E')), 2))
    # engines and tickets
    dash = P('M800,284 V334', w=1.6, extra='stroke-dasharray="4 4"')
    o.append(Q(654, 84, 330, 292, CARD, 16, 2.6))
    ring = lambda x, y, r, n: C(x, y, r, 'url(#jatube)', 2.6) + C(x, y, round(r * .84, 1), DARK, 1.6) + f'<g class="ja-fan" style="transform-origin:{x}px {y}px">' + ''.join(P(f'M{x},{y} L{x + .8 * r * math.cos(a):.1f},{y + .8 * r * math.sin(a):.1f} L{x + .8 * r * math.cos(a + 3.6 / n):.1f},{y + .8 * r * math.sin(a + 3.6 / n):.1f} Z', STEEL, w=1) for a in (2 * math.pi * i / n for i in range(n))) + '</g>' + C(x, y, round(r * .2, 1), CARD, 1.6)
    o += [ring(722, 176, 26, 10), P('M762,176 H796 M796,176 l-13,-10 M796,176 l-13,10', st=N, w=4, extra=ROUND), ring(882, 176, 62, 16)]
    o.append(f'<g class="ja-tick">{P("M694,282 H834 V300 Q824,308 834,316 V336 H694 V316 Q704,308 694,300 Z", "#F6D9A0", w=2.4)}{dash}{P("M710,298 H784 M710,312 H766 M710,325 H776", st="#8A6A3A", w=3)}</g>' + P('M880,274 V330 M880,336 l-15,-20 M880,336 l15,-20', st=GREEN, w=9, extra=ROUND))
    return ''.join(o)


# ---------------------------------------------------------------- step 5: twice the speed of sound
def slender():
    """A long, thin aircraft with a pointed nose and one curved wing, nose right, about 560 long."""
    o = [P('M-176,-14 L-262,-74 H-228 Q-150,-52 -60,-22 Z', FIN, w=2.6), P('M-286,0 Q-190,-20 -70,-22 H130 Q210,-20 282,4 Q210,14 130,14 H-60 Q-200,14 -286,4 Z', 'url(#crmetal)', w=2.8), P('M150,-20 L180,-16 L196,-9 L158,-10 Z', '#5E8CA8', w=1.8), ''.join(Q(x, -9, 5, 7, FIN, 2, 0) for x in range(-150, 140, 12))]
    o.append(P('M120,8 Q40,10 -20,20 Q-110,34 -206,34 L-222,28 Q-160,14 -100,10 Z', 'url(#crmetal)', w=2.4) + P('M-92,28 H-190 V46 H-104 Z', '#8797A2', w=2.2) + P('M-92,28 L-104,46', w=2.6))
    return ''.join(o) + f'<g class="ja-burn" style="transform-origin:-190px 37px">{P("M-190,30 Q-240,34 -262,37 Q-240,41 -190,44 Z", "#F6B26B", w=0)}</g>'


X5, W5 = 150, 700


def five():
    o = [Q(0, 0, 1000, 440, 'url(#jaedge)', 0, 0), P('M0,238 Q500,196 1000,238 V440 H0 Z', 'url(#jasea)', w=0)]
    o.append(''.join(P(f'M{x},{y} L{x - 120},{y - 34} M{x},{y} L{x - 120},{y + 34}', st='#FFFFFF', w=2.2, extra='opacity=".35"') for x, y in ((794, 118),)))
    o.append(f'<g transform="translate(500,114)"><g class="ja-hov">{slender()}</g></g>' + wind(970, 78, 130) + wind(180, 160, 120))
    o.append(Q(16, 232, 968, 194, CARD, 14, 2.6))
    plane = lambda c: P('M22,0 Q18,-5 8,-5 L-4,-5 L-12,-20 H-18 L-12,-4 L-22,-3 L-27,-10 H-31 L-28,0 L-31,10 H-27 L-22,3 L-12,4 L-18,20 H-12 L-4,5 L8,5 Q18,5 22,0 Z', c, w=1.8)
    dart = lambda c: P('M34,0 L10,-4 L-20,-18 H-28 L-24,0 L-28,18 H-20 L10,4 Z', c, w=1.8)
    for y, cls, g in ((302, 'ja-fast', dart(ORANGE)), (378, 'ja-slow', plane('#7FB0D0'))):
        o += [P(f'M{X5},{y} H{X5 + W5}', st='#C9D3DA', w=5, extra='stroke-dasharray="2 11" stroke-linecap="round"'), C(X5, y, 8, DARK, 0), C(X5 + W5, y, 8, DARK, 0), f'<g transform="translate(0,{y})"><g class="{cls}">{g}</g></g>']
    return ''.join(o)


# ---------------------------------------------------------------- step 6: safer by learning
def six():
    o = [Q(0, 0, 1000, 440, '#E6EDEF', 0, 0)]
    cx, cy, R = 262, 222, 132
    for a0 in (-66, 24, 114, 204):
        a, b = math.radians(a0 + 6), math.radians(a0 + 42)
        x1, y1, x2, y2 = (cx + R * math.cos(a), cy + R * math.sin(a), cx + R * math.cos(b), cy + R * math.sin(b))
        t = b + math.pi / 2 - .16
        o.append(P(f'M{x1:.1f},{y1:.1f} A{R},{R} 0 0 1 {x2:.1f},{y2:.1f} M{x2 - 17 * math.cos(t - .6):.1f},{y2 - 17 * math.sin(t - .6):.1f} L{x2:.1f},{y2:.1f} L{x2 - 17 * math.cos(t + .6):.1f},{y2 - 17 * math.sin(t + .6):.1f}', st='#7D909D', w=6, extra=ROUND))
    icon = [Q(-26, -15, 52, 30, ORANGE, 5, 2.4) + P('M-26,-4 H26 M-26,5 H26', st='#FFFFFF', w=3.4) + Q(26, -8, 9, 16, STEEL, 2, 1.8),
            P('M-19,-26 H10 L20,-15 V26 H-19 Z', CARD, w=2.4) + P('M10,-26 V-15 H20', w=2) + P('M-11,-8 H12 M-11,1 H12 M-11,10 H4', st=BLUE, w=3),
            f'<g transform="rotate(45)">{P("M-6,30 V-8 A16,16 0 0 1 -9,-33 V-18 L0,-13 L9,-18 V-33 A16,16 0 0 1 6,-8 V30 A6,6 0 0 1 -6,30 Z", STEEL, w=2.4, extra=ROUND)}</g>',
            head(-13, 24, 0, 1.7) + head(14, 24, 4, 1.7)]
    for i, (dx, dy) in enumerate(((0, -R), (R, 0), (0, R), (-R, 0))):
        o.append(f'<g transform="translate({cx + dx},{cy + dy})"><g class="ja-node" style="animation-delay:{i * 1.5 - 6}s">{C(0, 0, 45, CARD, 2.8)}{icon[i]}</g></g>')
    o.append(f'<g transform="translate({cx},{cy + 4}) scale(.24)">{ax.side()}</g>')
    # flights for one fatal accident
    o.append(Q(540, 24, 444, 392, CARD, 16, 2.6))
    for y, v, c, k in ((158, 3.5, '#9DB0BC', 'a'), (298, 5.6, GREEN, 'b')):
        o += [Q(568, y, 388, 46, '#E9E6DC', 10, 0), f'<g class="ja-bar{k}" style="transform-origin:568px 0">{Q(568, y, round(388 * v / 5.6), 46, c, 10, 2)}</g>']
    return ''.join(o)


STEPS = ((1939, '1939'), (1952, '1952'), (1954, '1954'), (1970, '1970'), (1976, '1976–2003'), (2026, '{{an.l.ja_today}}'))
BAND, BCSS = strip(S, STEPS)


def svg():
    o = [sky(), defs()] + [f'<g class="ja-s{i + 1}">{f()}</g>' for i, f in enumerate((one, two, three, four, five, six))]
    L = [(166, 44, 'middle', 1, .4, 'whittle'), (834, 44, 'middle', 1, .7, 'ohain'), (500, 34, 'middle', 1, 1.1, 'first'), (90, 430, 'middle', 1, 1.5, 'in'), (366, 430, 'middle', 1, 1.8, 'squeeze'), (550, 430, 'middle', 1, 2.1, 'burn'), (880, 410, 'middle', 1, 2.4, 'jet'),
         (20, 34, 'start', 2, .4, 'high'), (20, 426, 'start', 2, 1.2, 'low'),
         (206, 54, 'start', 3, .4, 'tank'), (206, 82, 'start', 3, .8, 'again'), (854, 46, 'middle', 3, 1.4, 'crack'), (854, 240, 'middle', 3, 2, 'round'),
         (150, 150, 'middle', 4, .4, 'one'), (150, 424, 'middle', 4, .5, 'six'), (456, 62, 'middle', 4, 1, 'two'), (456, 424, 'middle', 4, 1.1, 'ten'), (819, 66, 'middle', 4, 1.6, 'engine'), (819, 424, 'middle', 4, 2, 'cheap'),
         (980, 34, 'end', 5, .4, 'mach'), (40, 270, 'start', 5, .8, 'fast'), (40, 348, 'start', 5, 1.4, 'slow'), (134, 308, 'end', 5, 1, 'lon'), (866, 308, 'start', 5, 1, 'nyc'), (134, 384, 'end', 5, 1, 'lon'), (866, 384, 'start', 5, 1, 'nyc'),
         (262, 30, 'middle', 6, .4, 'recorder'), (446, 172, 'middle', 6, .8, 'report'), (262, 424, 'middle', 6, 1.2, 'change'), (74, 172, 'middle', 6, 1.6, 'train'), (762, 64, 'middle', 6, 1, 'one6'), (568, 142, 'start', 6, 1.4, 'then'), (568, 282, 'start', 6, 1.9, 'now')]
    o.append(labels('ja', L, {k: 'sm' for k in ('whittle', 'ohain', 'again', 'crack', 'round', 'lon', 'nyc', 'report', 'train', 'recorder', 'change', 'six', 'ten', 'in', 'squeeze', 'burn', 'jet')}))
    o.append(BAND)
    return wrap_svg(''.join(o), STRIP_H)


def cross(x0, x1, y, k):
    return lambda t: f'transform:translate({x0 + (x1 - x0) * t:.0f}px,{y}px)'


def race(h):
    """One lap lasts 9 hours of flying; h: hours for this aircraft."""
    return lambda t: f'transform:translateX({X5 + (W5 - 34) * clamp((t - .03) * 9 / h):.1f}px);opacity:{clamp(t / .02) * clamp((1 - t) / .03):.2f}'


cyc = lambda t: .5 - .5 * math.cos(2 * math.pi * t)
CSS = ''.join([
    step_css(S, 6), BCSS, ''.join(show_css(S, f'ja-s{k}', [k]) for k in range(1, 7)),
    f'{S} .ja-hide{{display:none}}{S} .ja-flow{{stroke-dasharray:16 12;animation:ja-run .8s linear infinite}}@keyframes ja-run{{to{{stroke-dashoffset:-56}}}}',
    f'{S} .ja-ed{{animation:ja-ed .5s linear infinite}}@keyframes ja-ed{{' + ''.join(f'{i * 10}%{{transform:scaleY({math.cos(2 * math.pi * i / 10):.3f})}}' for i in range(11)) + '}',
    f'{S} .ja-hov{{animation:ja-hov 2.6s ease-in-out infinite alternate}}@keyframes ja-hov{{from{{transform:translateY(-4px)}}to{{transform:translateY(4px)}}}}',
    f'{S} .ja-pen{{animation:ja-pen 1.1s ease-in-out infinite alternate}}@keyframes ja-pen{{from{{transform:translate(-3px,3px)}}to{{transform:translate(6px,-4px)}}}}',
    f'{S} .ja-spin{{animation:ja-spin .16s linear infinite alternate}}@keyframes ja-spin{{from{{opacity:1}}to{{opacity:.72}}}}',
    f'{S} .ja-fire{{animation:ja-fire .4s ease-in-out infinite alternate}}@keyframes ja-fire{{from{{transform:scale(.88,.85)}}to{{transform:scale(1.05,1.1)}}}}',
    loop('ja-jet', cross(-230, 1230, 100, 1), .625, 8, 8), loop('ja-prop', lambda t: f'transform:translate({430 - 150 * math.cos(2 * math.pi * t):.0f}px,326px)', .25, 24, 24), loop('ja-shake', lambda t: f'transform:translateY({7 * math.sin(2 * math.pi * 2 * t) + 4 * math.sin(2 * math.pi * 5 * t):.1f}px)', 0, 3, 30),
    loop('ja-press', lambda t: f'transform:scale({1 + .012 * cyc(t):.4f},{1 + .05 * cyc(t):.4f})', .5, 2, 16), loop('ja-dial', lambda t: f'transform:rotate({-80 + 160 * cyc(t):.1f}deg)', .5, 2, 16),
    loop('ja-pulse', lambda t: f'opacity:{.45 + .55 * cyc(t):.2f}', .5, 2, 16), loop('ja-crack', lambda t: f'stroke-dashoffset:{100 - 92 * clamp(math.floor(t * 6) / 5 + .02):.0f};opacity:{clamp((1 - t) / .03):.2f}', .72, 12, 60),
    f'{S} .ja-fan{{animation:ja-fan 3s linear infinite}}@keyframes ja-fan{{to{{transform:rotate(360deg)}}}}', f'{S} .ja-tick{{animation:ja-tick 1.8s ease-in-out infinite alternate}}@keyframes ja-tick{{from{{transform:translateY(-3px)}}to{{transform:translateY(4px)}}}}',
    f'{S} .ja-burn{{animation:ja-burn .3s ease-in-out infinite alternate}}@keyframes ja-burn{{from{{transform:scaleX(.8)}}to{{transform:scaleX(1.12)}}}}',
    loop('ja-fast', race(3.5), .34, 12, 60), loop('ja-slow', race(7.5), .34, 12, 60),
    loop('ja-node', lambda t: f'transform:scale({1 + .1 * max(0, math.sin(2 * math.pi * t * 2)) if t < .25 else 1:.3f})', .5, 6, 40),
    loop('ja-bara', lambda t: f'transform:scaleX({max(.001, clamp((t - .04) / .12)):.3f})', .9, 12, 50), loop('ja-barb', lambda t: f'transform:scaleX({max(.001, clamp((t - .14) / .16)):.3f})', .9, 12, 50),
])

ENTRY = """{ id: 'jetage', cls: 'an-jetage', ms: 11000, words: ['turbojet', 'metal-fatigue', 'pressurisation', 'wide-body', 'supersonic', 'recorders'], title: t('The jet age'), steps: [
      [t('A new kind of engine'), t('In the 1930s Frank Whittle in Britain and Hans von Ohain in Germany each worked on a jet engine, without knowing of the other. The first aircraft with a jet engine flew in Germany on 27 August 1939. A British one followed in 1941.')],
      [t('Jets for passengers'), t('On 2 May 1952 the first jet airliner began to carry passengers. It flew higher and faster than aircraft with propellers, above most of the bad weather. It also shook less.')],
      [t('A hard lesson'), t('In 1954 two of these airliners broke up in the air. Investigators put a whole cabin in a tank of water and filled it under pressure again and again. The metal cracked. Stress gathers at the corners of openings, so cabin windows today have round corners.')],
      [t('Flying for many more people'), t('Around 1970 much larger airliners with two aisles arrived. Their new engines were quieter and used less fuel for each passenger. With so many seats, tickets became cheaper.')],
      [t('Faster than sound, and back'), t('From 1976 to 2003 passengers could fly at twice the speed of sound. London to New York took about three and a half hours. But it was loud, used a lot of fuel and cost a lot, so few people could fly that way.')],
      [t('Safer by learning'), t('In 2025 airlines carried almost five billion passengers. From 2021 to 2025 there was one fatal accident in about 5.6 million flights. Ten years earlier it was one in about 3.5 million. Every accident is studied, so that it does not happen again.')]] },"""

LABELS = ("ja_today: t('Today'), ja_whittle: t('Britain: Frank Whittle'), ja_ohain: t('Germany: Hans von Ohain'), ja_first: t('27 August 1939'), ja_in: t('Air in'), ja_squeeze: t('Squeeze'), ja_burn: t('Burn'), ja_jet: t('Fast jet out'), "
          "ja_high: t('Jet: higher and faster'), ja_low: t('Propellers: lower and slower'), "
          "ja_tank: t('A cabin in a water tank'), ja_again: t('Pressure up and down, again and again'), ja_crack: t('Sharp corner: a crack grows'), ja_round: t('Round corner: less stress'), "
          "ja_one: t('One aisle'), ja_six: t('6 seats in a row'), ja_two: t('Two aisles'), ja_ten: t('Up to 10 seats in a row'), ja_engine: t('Larger, quieter engines'), ja_cheap: t('Cheaper tickets'), "
          "ja_mach: t('Twice the speed of sound'), ja_fast: t('About three and a half hours'), ja_slow: t('Other airliners: seven to eight hours'), ja_lon: t('London'), ja_nyc: t('New York'), "
          "ja_recorder: t('Collect the data'), ja_report: t('Find the cause'), ja_change: t('Change the design'), ja_train: t('Train the crews'), ja_one6: t('Flights for one fatal accident'), ja_then: t('2012–2016: 3.5 million'), ja_now: t('2021–2025: 5.6 million')")

TERMS = [
    ('turbojet', 'Engines', 'Turbojet', 'The first kind of jet engine. All the air goes through its hot middle, so it is loud and thirsty. Airliners now use turbofans.', None, ['turbojet', 'turbojets']),
    ('metal-fatigue', 'Airframe', 'Metal fatigue', 'Tiny cracks that grow when metal is stretched again and again, even by a load it can easily carry once.', None, ['metal fatigue']),
]

DEEP = r"""{
      eqs: [
        ['σ = Δp r / t', t('Stress in a round cabin wall'), t('sigma equals delta p times r divided by t'),
          t('The air inside pushes the wall apart. A wider cabin or a thinner skin means more stress.')],
        ['σ_max = K σ', t('Stress at an opening'), t('sigma max equals K times sigma'),
          t('Around a round hole K is about 3. At a sharp corner it is higher still.')]],
      sym: [['σ', t('Stress in the skin'), 'MPa'], ['Δp', t('Pressure difference'), 'kPa'], ['r', t('Radius of the cabin'), 'm'], ['t', t('Thickness of the skin'), 'mm'], ['K', t('Stress factor at the opening'), '–']],
      words: t('One flight does no harm. But on every flight the skin is stretched and relaxed again, and a tiny crack can grow a little each time. That is metal fatigue. The skin is made thicker around windows and doors. New types are tested on the ground for many more flights than they will ever make, and cabins in service are checked for cracks.'),
      exH: t('Worked example: a cabin wall'),
      ex: [t('The cabin holds 57 kPa more than the air outside. Its radius is 1.55 m and its skin is 0.9 mm thick.'),
        t('The stress in the skin is 57 × 1.55 ÷ 0.9 = 98 MPa.'),
        t('A good aluminium alloy breaks only above 400 MPa, so this looks safe.'),
        t('But beside a hole the stress is three times as high: almost 300 MPa. After thousands of flights that can start a crack.'),
        t('These are example values, not those of one aircraft.')],
      calc: { note: t('A round cabin with a thin skin. kPa times m, divided by mm, gives MPa.'),
        inputs: [{ k: 'p', label: t('Pressure difference'), min: 30, max: 70, step: 1, val: 57, unit: 'kPa' },
          { k: 'r', label: t('Radius of the cabin'), min: 1, max: 3.5, step: 0.05, val: 1.55, unit: 'mr' },
          { k: 't', label: t('Thickness of the skin'), min: 0.8, max: 3, step: 0.1, val: 0.9, unit: 'mm' },
          { k: 'k', label: t('Stress factor at the opening'), min: 1, max: 4, step: 0.1, val: 3, unit: '' }],
        run: (x, U) => { const r = U.P.skin(x.p, x.r, x.t, x.k);
          return { rows: [[t('Stress in the skin'), U.nf(r.s) + ' MPa'], [t('Stress at the opening'), U.nf(r.m) + ' MPa']],
            say: r.m > 400 ? t('Too much: this could tear on the first flight.') : r.m > 150 ? t('It holds once, but cracks can grow over many flights. The skin must be thicker here.') : t('Low stress: cracks grow very slowly.') }; } },
      src: [[t('FAA: Lessons learned from the first jet airliner accidents'), 'https://www.faa.gov/lessons_learned/transport_airplane/accidents/G-ALYV', t('the water tank and the cause')],
        [t('IATA: Safety report 2025'), 'https://www.iata.org/en/pressroom/2026-releases/2026-03-09-01/', t('one fatal accident in 5.6 million flights') + '. ' + t('Checked in December 2026')],
        [t('Wikipedia: The first jet aircraft'), 'https://en.wikipedia.org/wiki/Heinkel_He_178', t('27 August 1939, with sources')]] }"""

QUIZ = r"""[
  [t('Who invented the jet engine?'), t('Two people, each on his own.'),
   [t('The Wright brothers.'), t('Otto Lilienthal.'), t('An airline.')],
   t('Frank Whittle in Britain and Hans von Ohain in Germany had the same idea.'), 1],
  [t('What broke the first jet airliners?'), t('Cracks that grew with every flight.'),
   [t('Lightning.'), t('Too many passengers.'), t('Empty fuel tanks.')],
   t('Filling the cabin with air stretched the metal again and again.'), 3],
  [t('Why do cabin windows have round corners?'), t('Stress gathers at sharp corners.'),
   [t('For a better view.'), t('To save glass.'), t('To keep out the cold.')],
   t('Round corners spread the stress, so cracks don’t start so easily.'), 3],
  [t('What helped to make tickets cheaper around 1970?'), t('More seats, and engines that used less fuel.'),
   [t('Flying lower.'), t('Fewer airports.'), t('Smaller windows.')],
   t('The cost of a flight was shared by many more people.'), 4],
  [t('Why did passenger flights faster than sound end?'), t('They were loud and expensive.'),
   [t('They were too slow.'), t('The aircraft couldn’t land.'), t('People didn’t like the colour.')],
   t('They used a lot of fuel for few passengers.'), 5]]"""

if __name__ == '__main__':
    install('jetage', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
