"""How it works: how a helicopter flies (an-heli). The helicopter from the side (steps 1, 5, 6) and from above (2, 4), and
its rotor head with the three controls (3). Seen from above the main rotor turns anticlockwise, so the body wants to turn
clockwise and the tail rotor, on the left side, pushes the tail to the right. The helicopter page is drawn the same way.

The rotor head is seen from in front and a little above. Each blade is a flat plank, so its picture is an affine map of
one drawing: the keyframes (HEAD) are those maps, worked out from where the blade is and how high the swashplate
stands under its link. Plate, links and blades therefore always fit together.

    python3 tools/drawings/lesson_heli.py
"""
import math

from lessonkit import N, SKIN, WING, SURF, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, GREY, sky, cloud, labels, step_css, show_css, arrow, force, wrap_svg, install

DARK, BLUR, CUT = '#2A333A', '#8E9CA5', '#C3CDD4'


def P(d, fill='none', st=N, w=2.2, extra=''):
    return f'<path d="{d}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{w}"' if w else '') + f' {extra}></path>'


def R(x, y, w, h, fill, rx=0, sw=2, st=N, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{sw}"' if sw else '') + f' {extra}></rect>'


def C(x, y, r, fill, sw=2, st=N, extra=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{sw}"' if sw else '') + f' {extra}></circle>'


def L(x, y, rx, ry, fill, sw=2, st=N, extra=''):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{sw}"' if sw else '') + f' {extra}></ellipse>'


def defs():
    stops = lambda st: ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{p[0]}"' if p else '') + '></stop>' for o, c, *p in st)
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">{stops(st)}</linearGradient>'
    along = lambda i, *st: f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{RL}" y2="0">{stops(st)}</linearGradient>'
    rad = lambda i, *st: f'<radialGradient id="{i}">{stops(st)}</radialGradient>'
    tube = ((0, '#6F8290'), (.28, '#F4F7F8'), (.55, '#C2CDD4'), (1, '#64798A'))
    return ('<defs>' + lin('hetube', 0, *tube) + lin('hetubeh', 1, *tube) + lin('hebody', 1, (0, '#FFFFFF'), (.45, '#F3F1EA'), (.75, '#D9DEDF'), (1, '#9FB0BA')) + lin('hebodyt', 1, (0, '#A9B7BF'), (.3, '#F7F5EF'), (.5, '#FFFFFF'), (.7, '#F1EFE9'), (1, '#9FB0BA'))
            + lin('heglass', 1, (0, '#4C7492'), (.5, '#1C3A4F'), (1, '#122735')) + lin('hecowl', 1, (0, '#E3E8EA'), (1, '#93A5B0')) + lin('heground', 1, (0, '#A9BA9B'), (1, '#8FA386'))
            + along('hebl', (0, '#46545E'), (.72, '#46545E'), (1, '#46545E', 0)) + along('hehi', (0, '#90A1AC'), (.72, '#90A1AC'), (1, '#90A1AC', 0)) + along('hele', (0, ORANGE), (.72, ORANGE), (1, ORANGE, 0))
            + lin('heup', 0, (0, '#A4481A'), (.3, '#F29A5E'), (.6, ORANGE), (1, '#9A4316')) + lin('helo', 0, (0, '#A57B1E'), (.3, '#FAE3A0'), (.6, YELLOW), (1, '#9C7419'))
            + rad('hefast', (0, ORANGE, 0), (.5, ORANGE, .12), (1, ORANGE, .5)) + rad('heslow', (0, BLUE, 0), (.5, BLUE, .1), (1, BLUE, .38)) + rad('hedisc', (0, BLUR, .05), (.85, BLUR, .16), (1, BLUR, .3)) + '</defs>')


def rotor_side(r=300):
    """The main rotor seen edge on: four blades, each sliding from one side to the other as it goes round."""
    b = f'M10,-3.5 L{r},-6 V-3 L10,3.5 Z'
    return (L(0, -2, r, 9, BLUR, 0, extra='fill-opacity=".32"') + ''.join(f'<path class="he-bs" style="transform: scaleX({math.cos(i * math.pi / 4 + .35) * (-1) ** i:.3f}); animation-delay: {-i * .4 - .1:.1f}s" d="{b}" fill="{DARK}"></path>' for i in range(4))
            + P('M-16,-8 H16 L22,6 H-22 Z', 'url(#hetube)', w=2) + L(0, -8, 14, 4.5, '#5E707C', 1.8))


def side():
    """The helicopter from the side, nose right: rotor head at (0, 0), 300 from there to the blade tips."""
    tail = (C(200, 150, 47, BLUR, 1.2, GREY, 'fill-opacity=".22"') + f'<g class="he-tail" style="transform-origin: 200px 150px">' + P('M196,150 L197,104 H204 L204,150 L203,196 H196 Z', DARK, w=1) + P('M154,146 H246 V153 H154 Z', DARK, w=1) + '</g>' + C(200, 150, 7, CUT, 1.8))
    return ('<g transform="translate(-661,-97)">'
            + P('M262,194 L208,112 Q204,106 196,106 H180 L190,214 L222,216 Z', FIN) + P('M200,114 L246,192', st='#4C6A80', w=1.6) + R(252, 178, 70, 7, 'url(#hecowl)', 3, 1.8)
            + P('M640,268 L628,304 M826,266 L840,304', w=9, extra='stroke-linecap="round"') + P('M640,268 L628,304 M826,266 L840,304', st='#B9C6CE', w=5, extra='stroke-linecap="round"')
            + P('M560,306 H872 Q894,306 900,290', w=9, extra='stroke-linecap="round"') + P('M560,306 H872 Q894,306 900,290', st='#C9D3DA', w=5, extra='stroke-linecap="round"') + P('M690,276 H780 V282 H690 Z', DARK, w=0)
            + P('M905,214 C900,180 870,156 820,152 H600 C570,150 556,160 550,168 L300,190 L196,196 L190,210 L300,212 L552,230 C560,258 580,272 610,272 H860 C890,268 908,244 905,214 Z', 'url(#hebody)', w=2.8)
            + P('M196,204 L300,201 L552,204 Q700,226 902,226 C900,234 898,240 894,246 Q700,248 556,238 L552,230 L300,212 L190,210 Z', BLUE, w=0, extra='opacity=".85"')
            + P('M588,151 L600,128 C622,118 740,116 762,124 L774,151 Z', 'url(#hecowl)') + P(''.join(f'M{x},128 l-6,18' for x in (690, 702, 714, 726)), st='#5F7484', w=2.4) + P('M600,128 L566,132 Q560,140 566,148 L592,150 Z', '#5E707C', w=1.8) + P('M640,122 V151', st='#7F929F', w=1.4)
            + P('M648,122 L652,98 H670 L674,120 Z', 'url(#hetube)')
            + P('M800,160 H838 C868,166 890,184 899,207 L862,212 H800 Z', 'url(#heglass)', w=2) + P('M842,164 L852,211', st='#E3E8EA', w=3) + P('M812,166 H832 L822,200 H812 Z', '#FFFFFF', w=0, extra='opacity=".2"') + P('M868,226 C884,226 896,224 902,222 C900,240 892,252 880,258 Z', 'url(#heglass)', w=1.4)
            + ''.join(R(x, 170, w, 36, 'url(#heglass)', 6, 1.8) + P(f'M{x + 6},176 h12 l-10,22 h-2 Z', '#FFFFFF', w=0, extra='opacity=".2"') for x, w in ((604, 48), (676, 46), (730, 46)))
            + P('M668,160 H784 V262 H668 Z M726,160 V262', st='#7F929F', w=1.5) + R(712, 218, 11, 4, DARK, 2, 0) + R(732, 218, 11, 4, DARK, 2, 0) + tail + '</g>' + rotor_side())


def blades(cls):
    return f'<g class="{cls}">' + ''.join(f'<g transform="rotate({a})">' + R(8, -4, 34, 8, 'url(#hetubeh)', 2, 1.4) + P('M38,-6 H168 Q171,-6 171,-3 V7 H38 Z', DARK, w=1) + P('M38,-2 H170', st='#6D7F8B', w=2) + '</g>' for a in (45, 135, 225, 315)) + '</g>'


def body_above():
    """The helicopter from above without its rotor, nose right, the rotor hub at (0, 0)."""
    return (P('M-46,-46 H96 M-46,46 H96', w=7, extra='stroke-linecap="round"') + P('M-46,-46 H96 M-46,46 H96', st='#C9D3DA', w=3.6, extra='stroke-linecap="round"') + P('M-10,-46 V46 M66,-46 V46', st='#7F929F', w=4)
            + P('M-218,-38 Q-206,-42 -196,-36 V36 Q-206,42 -218,38 Z', 'url(#hecowl)', w=1.8) + P('M122,0 C122,-18 110,-32 90,-34 H-30 C-54,-33 -64,-22 -72,-11 L-262,-6 L-270,0 L-262,6 L-72,11 C-64,22 -54,33 -30,34 H90 C110,32 122,18 122,0 Z', 'url(#hebodyt)', w=2.6)
            + P('M70,-28 L98,-28 C112,-22 117,-10 117,0 C117,10 112,22 98,28 L70,28 Z', 'url(#heglass)', w=1.8) + P('M70,0 H117 M88,-28 V28', st='#E3E8EA', w=2.4) + P('M-58,-19 H30 Q42,-19 42,-10 V10 Q42,19 30,19 H-58 Q-66,0 -58,-19 Z', 'url(#hecowl)', w=1.8)
            + P('M10,-15 h14 M10,-10 h14 M10,10 h14 M10,15 h14', st='#5F7484', w=2) + R(-72, -14, 16, 10, '#5E707C', 3, 1.4) + R(-72, 4, 16, 10, '#5E707C', 3, 1.4) + R(-274, -4, 48, 8, FIN, 3, 1.4) + R(-264, -16, 7, 14, CUT, 1, 1.4)
            + f'<g class="he-tr" style="transform-origin: -260px -17px">' + R(-292, -20, 64, 6, DARK, 3, 0) + '</g>' + C(-260, -17, 4, CUT, 1.4))


def hub():
    return C(0, 0, 15, 'url(#hetubeh)', 2.2) + C(0, 0, 6, GREY, 1.4)


def arc_arrow(r, a0, a1, color, w=7):
    """An arrow round (0, 0) from angle a0 to a1 in degrees, screen directions (y down)."""
    p = lambda a, rr=r: (rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    s = 1 if a1 > a0 else -1
    (b1, c1), (b2, c2) = p(a1, r - 13), p(a1, r + 13)
    tip = p(a1 + s * math.degrees(22 / r))
    return (f'<path d="M{x0:.0f},{y0:.0f} A{r},{r} 0 {int(abs(a1 - a0) > 180)} {int(s > 0)} {x1:.0f},{y1:.0f}" stroke="{color}" stroke-width="{w}" fill="none"></path>'
            f'<path d="M{b1:.0f},{c1:.0f} L{b2:.0f},{c2:.0f} L{tip[0]:.0f},{tip[1]:.0f} Z" fill="{color}"></path>')


# ---- step 3: the rotor head
HX, HY, PY = 322, 136, 276      # the hub, and the height of the swashplate
KY = .36                        # how flat a circle looks from here
KZ = math.sqrt(1 - KY * KY)
RL, HU, HV = 264, 80, 44        # blade length; the horn the link pulls on: out along the blade, ahead of it
HR, HA = math.hypot(HU, HV), math.atan2(HV, HU)
T3, REVS, NS = 9, 2, 40         # seconds, turns and samples in one round of the three controls
COLL, CYC, BASE = 8.4, 9.5, math.sin(math.radians(4))
smooth = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, x)))
hold = lambda t, a, b, c, d: smooth((t - a) / (b - a)) * (1 - smooth((t - c) / (d - c)))
lever, stick = lambda t: hold(t, .03, .12, .24, .33), lambda t: hold(t, .36, .45, .59, .68)


def plate(t, psi):
    """How far the swashplate stands above its rest at angle psi."""
    return COLL * lever(t) + CYC * stick(t) * math.cos(psi)


def blade_at(t, i):
    """The map of a blade drawn with its leading edge at the top (y up is ahead), so it is never a mirror image:
    browsers blend mirrored maps badly between two keyframes."""
    f = math.radians(20 + 90 * i + 360 * REVS * t)
    s = BASE + plate(t, f + HA) / HV
    c = math.sqrt(1 - s * s)
    return f'matrix({math.cos(f):.3f},{-KY * math.sin(f):.3f},{c * math.sin(f):.3f},{KY * c * math.cos(f) + KZ * s:.3f},0,0)'


def link_at(t, i):
    f = math.radians(20 + 90 * i + 360 * REVS * t) + HA
    return f'translate({HR * math.cos(f):.1f}px,{-KY * HR * math.sin(f) - KZ * (HV * BASE + plate(t, f)):.1f}px)'


def head():
    leaf = ''.join(f'<g class="he-b{i}"><g transform="scale(1,-1)">' + P(f'M44,-32 H{RL} V20 H44 Z', 'url(#hebl)', w=0) + P(f'M44,-4 H{RL} V14 H44 Z', 'url(#hehi)', w=0) + P(f'M44,17 H{RL}', st='url(#hele)', w=6)
                   + P(f'M8,-9 H40 L52,-20 H66 V14 H52 L40,9 H8 Z', '#C2CDD4', w=1.6) + P(f'M{HU - 14},8 H{HU} V{HV}', st=N, w=8, extra='stroke-linejoin="round"') + P(f'M{HU - 14},8 H{HU} V{HV}', st='#D3DCE1', w=4.6, extra='stroke-linejoin="round"') + '</g></g>' for i in range(4))
    link = lambda i, half: (f'<g class="he-{half}" style="animation-delay: {-((20 + 90 * i + math.degrees(HA)) % 360) / 360 * T3 / REVS:.2f}s"><g class="he-l{i}">' + P(f'M0,{PY - HY} V0', w=6) + P(f'M0,{PY - HY} V0', st='#E8EDF0', w=3) + C(0, PY - HY, 5, CUT, 1.6) + C(0, 0, 4.5, CUT, 1.6) + '</g></g>')
    disc = lambda y, r, h, fill, top: P(f'M{-r},{y} V{y + h} A{r},{r * KY:.1f} 0 0 0 {r},{y + h} V{y} Z', fill, w=2) + L(0, y, r, round(r * KY, 1), top, 2)
    rod = lambda k, x, y: f'<g class="he-r{k}">' + P(f'M{x},{y} V400', w=8) + P(f'M{x},{y} V400', st='#E8EDF0', w=4.6) + C(x, y, 5.5, CUT, 1.6) + '</g>' + R(x - 9, 356, 18, 62, 'url(#hetube)', 4, 1.8)
    base = P('M176,440 L196,400 Q200,392 210,392 H434 Q444,392 448,400 L468,440 Z', 'url(#hecowl)', w=2.4) + L(HX, 394, 64, 18, '#7F929F', 1.8) + ''.join(C(x, 424, 4, '#5F7484', 0) for x in (212, 252, 392, 432))
    y0 = HY - 0
    art = (base + f'<g transform="translate({HX},0)">{rod(0, 0, PY - 26)}</g>'
           + f'<g transform="translate({HX},{y0})">{"".join(link(i, "far") for i in range(4))}</g>' + R(HX - 13, HY, 26, 262, 'url(#hetube)', 2, 2)
           + f'<g transform="translate({HX},{PY})"><g class="he-swash">{disc(12, 106, 11, "url(#helo)", "#F1D58F")}{disc(-3, 98, 11, "url(#heup)", "#F0A779")}{L(0, -3, 34, 12.2, "#7A3512", 1.6)}</g></g>' + P(f'M{HX - 13},{HY} V{PY + 2} A13,4.7 0 0 0 {HX + 13},{PY + 2} V{HY} Z', 'url(#hetube)', w=1.8)
           + f'<g transform="translate({HX},0)">{rod(1, -98, PY + 28)}{rod(2, 98, PY + 28)}</g>'
           + f'<g transform="translate({HX},{y0})">{"".join(link(i, "near") for i in range(4))}{leaf}' + P('M-22,-8 V6 A22,8 0 0 0 22,6 V-8 Z', 'url(#hetube)', w=2) + L(0, -8, 22, 8, '#DDE5E9', 2) + L(0, -11, 9, 4, GREY, 1.6) + '</g>')
    # the three controls, each with what it does to the helicopter
    def card(y, ctl, effect):
        return R(654, y, 330, 126, '#F7F9F9', 14, 2, GREY) + P(f'M672,{y + 110} H760', w=4) + ctl + effect
    mini = f'<g transform="scale(.25)">{side()}</g>'
    y1, y2, y3 = 20, 157, 294
    col = (f'<g class="he-lever" style="transform-origin: 684px {y1 + 104}px">' + P(f'M684,{y1 + 104} L742,{y1 + 70}', w=11, extra='stroke-linecap="round"') + P(f'M684,{y1 + 104} L742,{y1 + 70}', st='#D3DCE1', w=6, extra='stroke-linecap="round"') + P(f'M724,{y1 + 80.5} L746,{y1 + 67.6}', st=RUST, w=15, extra='stroke-linecap="round"') + '</g>' + C(684, y1 + 104, 7, CUT, 1.8))
    cyc = (f'<g class="he-stick" style="transform-origin: 716px {y2 + 106}px">' + P(f'M716,{y2 + 106} V{y2 + 62}', w=10) + P(f'M716,{y2 + 106} V{y2 + 62}', st='#D3DCE1', w=5.4) + P(f'M716,{y2 + 66} V{y2 + 46}', st=RUST, w=15, extra='stroke-linecap="round"') + '</g>' + P(f'M700,{y2 + 109} Q716,{y2 + 90} 732,{y2 + 109} Z', DARK, w=1.4))
    ped = ''.join(P(f'M{x + 9},{y3 + 108} V{y3 + 82}', w=5) + f'<g class="he-ped{k}">' + R(x, y3 + 52, 20, 36, RUST, 4, 1.8) + P(''.join(f'M{x + 4},{y3 + g} h12' for g in (60, 67, 74, 81)), st='#F3C3A8', w=2) + '</g>' for k, x in ((1, 688), (2, 722)))
    return (art + card(y1, col, f'<g transform="translate(900,{y1 + 50})"><g class="he-m1">{mini}</g></g>') + card(y2, cyc, f'<g transform="translate(892,{y2 + 46})"><g class="he-m2">{mini}</g></g>')
            + card(y3, ped, f'<g transform="translate(898,{y3 + 68})"><g class="he-m3"><g transform="scale(.34)">{body_above()}{C(0, 0, 171, "url(#hedisc)", 2, GREY)}{blades("he-rot")}{hub()}</g></g></g>')
            + P(f'M206,{PY - 8} L{HX - 97},{PY - 2} M206,{PY + 40} L{HX - 104},{PY + 24}', w=1.6))


def flows(xs, y0, y1, color=BLUE, w=4, spread=.18, up=False):
    """Air through the rotor: lines that run down and spread out (or come up)."""
    out = []
    for x in xs:
        a, b = f'{x},{y0}', f'{x + x * spread:.0f},{y1}'
        mid = f'{x * .94:.0f},{(y0 + y1) / 2:.0f}'
        out.append(f'<path class="flow he-air" d="M{b if up else a} Q{mid} {a if up else b}" stroke="{color}" stroke-width="{w}" fill="none"></path>')
    return ''.join(out)


def section(cx, cy, r):
    """A blade cut through, with the air bending round it."""
    foil = f'M{cx - 62},{cy + 10} C{cx - 60},{cy - 22} {cx - 14},{cy - 30} {cx + 66},{cy + 20} C{cx + 10},{cy + 22} {cx - 60},{cy + 26} {cx - 62},{cy + 10} Z'
    st = ''.join(f'<path class="flow" d="M{cx - r},{cy + a} C{cx - 70},{cy + a} {cx - 50},{cy + b} {cx},{cy + b} S{cx + 70},{cy + c2} {cx + r},{cy + c2 + 12}" stroke="#4E86A6" stroke-width="3" fill="none"></path>' for a, b, c2 in ((-48, -64, -42), (-26, -44, -16), (0, -28, 12), (40, 38, 50), (62, 60, 72)))
    return (f'<clipPath id="hesec"><circle cx="{cx}" cy="{cy}" r="{r}"></circle></clipPath><g clip-path="url(#hesec)">{R(cx - r, cy - r, 2 * r, 2 * r, "#E6EEF2", 0, 0)}{st}' + P(foil, 'url(#hecowl)', w=2.8) + P(f'M{cx - 62},{cy + 10} C{cx - 60},{cy - 10} {cx - 48},{cy - 15} {cx - 34},{cy - 17} L{cx - 34},{cy + 22} C{cx - 54},{cy + 22} {cx - 62},{cy + 20} {cx - 62},{cy + 10} Z', '#5E707C', w=2)
            + P(f'M{cx - 8},{cy - 14} V{cy + 20}', st='#5F7484', w=3) + '</g>' + C(cx, cy, r, 'none', 4))


def svg():
    bar = lambda x, h, key, hot: R(x, 330 - h, 58, h, 'url(#heup)' if hot else 'url(#helo)', 5, 2) + f'<text x="{x + 29}" y="354" text-anchor="middle" class="sm">{{{{an.l.he_{key}}}}}</text>'
    ground = R(0, 398, 1000, 42, 'url(#heground)', 0, 0) + P('M0,398 H1000', st='#73886B', w=2)
    prof = ''.join(arrow(460 + (r + 50) * .62, 222 + r, 463, 222 + r, color=ORANGE, w=4, head=11) for r in range(35, 171, 27)) + ''.join(arrow(460 - (r - 50) * .62, 222 - r, 457, 222 - r, color=BLUE, w=4, head=9) for r in range(89, 171, 27))
    fx, fy, fr = 862, 296, 98
    flap = (f'<clipPath id="heflp"><circle cx="{fx}" cy="{fy}" r="{fr}"></circle></clipPath><g clip-path="url(#heflp)">' + R(fx - fr, fy - fr, 2 * fr, 2 * fr, '#E6EEF2', 0, 0) + R(fx - 9, fy, 18, 110, 'url(#hetube)', 0, 2)
            + ''.join(f'<g class="he-fl{k}" style="transform-origin: {fx + s * 24}px {fy}px">' + P(f'M{fx + s * 24},{fy - 5} H{fx + s * 130} V{fy + 5} H{fx + s * 24} Z', DARK, w=1.4) + P(f'M{fx + s * 34},{fy - 1} H{fx + s * 130}', st='#6D7F8B', w=2) + '</g>' for k, s in ((1, -1), (2, 1)))
            + R(fx - 28, fy - 9, 56, 18, 'url(#hetubeh)', 6, 2) + C(fx - 24, fy, 5, YELLOW, 1.6) + C(fx + 24, fy, 5, YELLOW, 1.6) + '</g>' + C(fx, fy, fr, 'none', 4))
    o = [sky(), defs(), f'<g class="he-c1">{cloud(60, 90, 1.2)}</g><g class="he-c2">{cloud(860, 70, 1.1)}</g>',
         # step 1
         f'<g class="he-s1"><g transform="translate(696,170) scale(.92)">{flows((-284, -236, -188, -140, 238, 266), 10, 250)}<g class="he-bob">{side()}</g></g>{force(696, 150, 696, 62, GREEN)}' + P('M128,218 L418,168 M182,346 L428,172', w=1.6, extra='stroke-dasharray="6 5"') + section(104, 304, 88) + f'{arrow(92, 274, 92, 226, color=GREEN, w=6, head=15)}</g>',
         # step 2
         f'<g class="he-s2"><g transform="translate(500,222)"><g class="he-yaw">{body_above()}{force(-260, -100, -260, -30, GREEN)}</g>{C(0, 0, 171, "url(#hedisc)", 1.6, GREY)}{blades("he-rot")}{hub()}{arc_arrow(192, -20, -78, ORANGE)}{arc_arrow(192, 160, 102, ORANGE)}{arc_arrow(86, -62, 40, RUST)}{arc_arrow(86, 118, 220, RUST)}' + P('M176,108 L90,36', w=1.6, extra='stroke-dasharray="6 5"') + '</g></g>',
         f'<g class="he-s3">{head()}</g>',
         # step 4
         f'<g class="he-s4">' + ''.join(f'<path class="flow he-wind" d="M980,{y} H680" stroke="{BLUE}" stroke-width="3" fill="none"></path>' for y in (60, 100, 140, 180)) + f'<g transform="translate(460,222)">{body_above()}' + P('M-171,0 A171,171 0 0 0 171,0 Z', 'url(#hefast)', w=0) + P('M-171,0 A171,171 0 0 1 171,0 Z', 'url(#heslow)', w=0) + C(0, 0, 171, 'none', 1.6, GREY, 'stroke-dasharray="8 6"') + f'{blades("he-rot")}{hub()}</g>{prof}{flap}</g>',
         # step 5
         f'<g class="he-s5">{ground}<g transform="translate(372,120) scale(.7)">{flows((-284, -244, -204, -164, 252, 288), 10, 384, w=5.6, spread=.12)}' + ''.join(f'<path class="flow he-air" d="M{s * 60},390 H{s * 410}" stroke="{BLUE}" stroke-width="5" fill="none"></path>' for s in (-1, 1)) + f'<g class="he-bob">{side()}</g></g>' + R(664, 34, 316, 336, '#F7F9F9', 14, 2, GREY) + P('M684,330 H962', w=3) + bar(700, 224, 'high', 1) + bar(794, 178, 'low', 0) + bar(888, 130, 'fwd', 0) + '</g>',
         # step 6
         f'<g class="he-s6">{ground}<g class="he-fall"><g transform="translate(420,104) scale(.8)">{flows((-284, -236, -188, -140, 262, 290), -96, 190, w=5, spread=0, up=True)}{side()}</g></g>'
         '<g transform="translate(884,196)"><g class="he-seed">' + P('M0,0 C18,-36 66,-44 94,-20 C70,4 30,12 0,0 Z', '#E9C879', w=2.2) + P('M6,-2 C30,-20 60,-26 88,-20 M14,0 C36,-8 58,-10 78,-14 M12,-8 C24,-24 44,-32 62,-34', st='#A57B1E', w=1.6) + C(0, 0, 12, '#8A5A2B', 2.2) + '</g></g></g>']
    T = [(24, 428, 'start', 1, 1.2, 'wing'), (720, 60, 'start', 1, .4, 'lift'), (696, 428, 'middle', 1, 1.8, 'air'),
         (770, 110, 'middle', 2, .4, 'rotor'), (770, 340, 'middle', 2, 1.2, 'body'), (200, 96, 'middle', 2, 2, 'tail'),
         (672, 50, 'start', 3, .4, 'col'), (672, 187, 'start', 3, 1.2, 'cyc'), (672, 324, 'start', 3, 2, 'ped'), (18, 34, 'start', 3, .8, 'angle'), (204, 272, 'end', 3, 1.4, 'turn'), (204, 322, 'end', 3, 1.8, 'still'),
         (398, 418, 'end', 4, .4, 'fast'), (376, 40, 'end', 4, 1.2, 'slow'), (988, 424, 'end', 4, 2, 'flap'),
         (822, 68, 'middle', 5, .4, 'power'), (372, 428, 'middle', 5, 1.2, 'throw'),
         (170, 40, 'middle', 6, .4, 'up'), (846, 336, 'middle', 6, 1.4, 'seed')]
    o.append(labels('he', T))
    return wrap_svg(''.join(o))


S = '.an.an-heli'


def sampled(cls, f, dur=T3, n=NS):
    """A part of the rotor head: its place at n moments of the round; at rest it stands as at the start."""
    by = {}
    for j in range(n + 1):
        by.setdefault(f(j / n), []).append(f'{100 * j / n:.4g}%')
    return f'{S} .{cls}{{transform:{f(0)};animation:{cls} {dur}s linear infinite}}@keyframes {cls}{{' + ''.join(f'{",".join(p)}{{transform:{t}}}' for t, p in by.items()) + '}'


VB = 'transform-box:view-box;'
turnv = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')
CSS = ''.join([
    step_css(S, 6),
    ''.join(f'{S} .he-s{k}{{opacity:0;visibility:hidden;transition:opacity .7s,visibility .7s}}{S}.c{k} .he-s{k}{{opacity:1;visibility:visible}}' for k in range(1, 7)), show_css(S, 'he-c1', [1, 2, 4, 5]), show_css(S, 'he-c2', [2, 6]),
    f'{S} .he-rot{{animation:he-rot 2s linear infinite}}@keyframes he-rot{{to{{transform:rotate(-360deg)}}}}',
    f'{S} .he-tail{{{VB}animation:he-tail .5s linear infinite}}@keyframes he-tail{{to{{transform:rotate(360deg)}}}}',
    f'{S} .he-tr{{{VB}animation:he-tr .25s ease-in-out infinite alternate}}@keyframes he-tr{{to{{transform:scaleX(.25)}}}}',
    f'{S} .he-bs{{animation:he-bs .8s cubic-bezier(.364,0,.636,1) infinite alternate}}@keyframes he-bs{{from{{transform:scaleX(1)}}to{{transform:scaleX(-1)}}}}',
    f'{S} .he-bob{{animation:he-bob 4s ease-in-out infinite}}@keyframes he-bob{{50%{{transform:translateY(-10px)}}}}',
    f'{S} .he-yaw{{animation:he-yaw 5s ease-in-out infinite}}@keyframes he-yaw{{0%,20%{{transform:none}}45%{{transform:rotate(6deg)}}75%,100%{{transform:none}}}}',
    f'{S} .he-air{{animation-duration:.9s}}{S} .he-wind{{animation-duration:.35s}}',
    # step 3, one round of 9 s: the collective, then the cyclic, then the pedals
    ''.join(sampled(f'he-b{i}', lambda t, i=i: blade_at(t, i), n=60) + sampled(f'he-l{i}', lambda t, i=i: link_at(t, i), n=60) for i in range(4)),
    sampled('he-swash', lambda t: f'matrix(1,{turnv(0) if stick(t) < .001 else f"{-KZ * CYC * stick(t) / HR:.3f}"},0,1,0,{-KZ * (HV * BASE + COLL * lever(t)):.1f})'),
    ''.join(sampled(f'he-r{k}', lambda t, x=x: f'translateY({-KZ * (HV * BASE + COLL * lever(t) + CYC * stick(t) * x / HR):.1f}px)') for k, x in ((0, 0), (1, -98), (2, 98))),
    f'{S} .he-far,{S} .he-near{{animation:he-far {T3 / REVS}s linear infinite}}{S} .he-near{{animation-name:he-near}}@keyframes he-far{{0%,50%{{opacity:1}}50.01%,100%{{opacity:0}}}}@keyframes he-near{{0%,50%{{opacity:0}}50.01%,100%{{opacity:1}}}}',
    sampled('he-lever', lambda t: f'rotate({-22 * lever(t):.1f}deg)').replace('{transform:', '{' + VB + 'transform:', 1), sampled('he-stick', lambda t: f'rotate({17 * stick(t):.1f}deg)').replace('{transform:', '{' + VB + 'transform:', 1),
    sampled('he-m1', lambda t: f'translateY({12 - 20 * lever(t):.1f}px)'), sampled('he-m2', lambda t: f'translateX({12 * stick(t) - 4:.1f}px) rotate({11 * stick(t):.1f}deg)'),
    ''.join(sampled(c, f) for c, f in (('he-ped1', lambda t: f'translateY({-11 * hold(t, .7, .78, .9, .98):.1f}px)'), ('he-ped2', lambda t: f'translateY({9 * hold(t, .7, .78, .9, .98):.1f}px)'), ('he-m3', lambda t: f'rotate({-32 * hold(t, .7, .82, .88, .99):.1f}deg)'))),
    ''.join(f'{S} .he-fl{k}{{{VB}animation:he-fl{k} 2s ease-in-out infinite alternate}}@keyframes he-fl{k}{{from{{transform:rotate({a}deg)}}to{{transform:rotate({b}deg)}}}}' for k, a, b in ((1, 9, -3), (2, 3, -9))),
    f'@media (max-width:600px){{{S} .he-s5 .sm{{font-size:19px}}}}',
    f'{S} .he-fall{{animation:he-fall 8s ease-in-out infinite}}@keyframes he-fall{{0%{{transform:translateY(-40px)}}70%,100%{{transform:translateY(126px)}}}}{S}:not(.c6) .he-fall{{animation:none}}',
    f'{S} .he-seed{{animation:he-seed 1.1s linear infinite}}@keyframes he-seed{{to{{transform:rotate(-360deg)}}}}',
])

ENTRY = """{ id: 'heli', cls: 'an-heli', ms: 10000, words: ['swashplate', 'collective', 'cyclic', 'torque', 'hover', 'ground-effect', 'autorotation'], title: t('How a helicopter flies'), steps: [
      [t('Wings that spin'), t('Each rotor blade is a thin wing. An aeroplane must move forward to make lift; a helicopter moves its wings instead, so it can rise straight up and stay over one spot.')],
      [t('Why there is a tail rotor'), t('The engine turns the rotor one way, so the body wants to turn the other way. The small tail rotor pushes sideways to stop it. The pedals change that push, and so turn the nose.')],
      [t('Three controls'), t('The collective lever changes the angle of all the blades together, to go up or down. The cyclic stick changes each blade’s angle as it goes round, which tilts the rotor and moves the helicopter that way. Both work through the swashplate: its lower half stays still, its upper half turns with the blades. The pedals turn the nose.')],
      [t('Flying forward'), t('The blade moving forward meets faster air than the one moving back, so one side would lift more. The blades rise and fall on hinges, or by bending, to even it out. This also limits how fast a helicopter can go.')],
      [t('Hovering is hard work'), t('Staying still takes a lot of power, because the rotor must throw air down all the time. Close to the ground, or flying forward at a moderate speed, it needs less.')],
      [t('If the engine stops'), t('The pilot lowers the collective at once. Air now flows up through the rotor and keeps it spinning, like a falling maple seed. Near the ground the pilot raises the lever again and uses that spin to land softly.')]] },"""

LABELS = ("he_wing: t('A blade is a wing'), he_lift: t('Lift'), he_air: t('Air is pushed down'), he_rotor: t('The rotor turns'), he_body: t('The body wants to turn back'), he_tail: t('The tail rotor pushes'), "
          "he_col: t('Collective'), he_cyc: t('Cyclic'), he_ped: t('Pedals'), he_angle: t('The blade angle changes'), he_turn: t('Turning half'), he_still: t('Still half'), he_flap: t('Blades rise and fall'), he_fast: t('Faster air'), he_slow: t('Slower air'), "
          "he_power: t('Power needed'), he_throw: t('Throwing air down all the time'), he_high: t('High'), he_low: t('Low'), he_fwd: t('Forward'), he_up: t('Air flows up'), he_seed: t('Like a maple seed')")

TERMS = [
    ('collective', 'Wings and controls', 'Collective', 'The lever at a helicopter pilot’s left hand. It changes the angle of all the main rotor blades at the same time, to climb or descend.', ['helicopter', 'side', 10], ['collective']),
    ('cyclic', 'Wings and controls', 'Cyclic', 'The stick in front of a helicopter pilot. It changes the angle of each blade as it goes round, so the rotor tilts and the helicopter moves that way.', ['helicopter', 'side', 10], ['cyclic']),
    ('ground-effect', 'Airport and safety', 'Ground effect', 'Close to the ground, the air cannot be pushed down as freely, so a rotor or a wing needs less power for the same lift.', None, ['ground effect']),
]
DEEP = r"""{
      eqs: [
        ['v = √(T ÷ (2 ρ A))', t('Air speed through the rotor'), t('v equals the square root of T divided by 2 rho A'),
          t('In the hover the thrust T equals the weight. Further down, the air ends up moving twice as fast.')],
        ['P = T v', t('The least power to hover'), t('P equals T times v'),
          t('A perfect rotor would need only this. A real one also has drag on its blades and needs about P ÷ 0.7.')],
        ['Q = P ÷ Ω', t('Torque on the body'), t('Q equals P divided by omega'),
          t('A slowly turning rotor needs more torque for the same power.')],
        ['F = Q ÷ l', t('Push of the tail rotor'), t('F equals Q divided by l'),
          t('The further back the tail rotor sits, the less it must push.')]],
      sym: [['T', t('Rotor thrust; in the hover it equals the weight'), 'N'], ['ρ', t('Air density'), 'kg/m³'], ['A', t('Area the blades sweep'), 'm²'], ['v', t('Air speed through the rotor'), 'm/s'],
        ['P', t('Power'), 'W'], ['Q', t('Torque'), 'N·m'], ['Ω', t('Turning speed of the rotor'), 'rad/s'], ['l', t('Distance from the rotor to the tail rotor'), 'm']],
      words: t('Autorotation, in words: the helicopter gives up height, and the air coming up through the rotor drives it, so the rotor stays at its normal speed. It comes down slowest at a moderate forward speed, often around 50 to 60 kt, and faster when it falls straight down. Near the ground the pilot first slows down by raising the nose and then uses up the energy stored in the rotor to cushion the landing.'),
      exH: t('Worked example: a 3.5 t helicopter with an 11 m rotor'),
      ex: [t('At sea level the rotor sweeps 95 m² and must lift 34.3 kN: about 361 N on each square metre.'),
        t('v ≈ √(34,300 ÷ (2 × 1.225 × 95)) ≈ 12 m/s through the rotor, and about 24 m/s further down.'),
        t('The least power is about 417 kW. With a real rotor it is nearer 600 kW, and the tail rotor needs some more.'),
        t('Take 390 turns a minute, a round value for this size: the torque is about 14.6 kN·m. With the tail rotor 6.6 m behind, it must push with about 2.2 kN.'),
        t('The blade tips move at about 225 m/s. At 240 km/h the tip going forward meets air at 291 m/s and the one going back at 158 m/s: at the same angle, 3.4 times the lift. That is what the hinges must even out.')],
      calc: { note: t('A helicopter in the hover, away from the ground. The values start at the worked example.'),
        inputs: [{ k: 'm', label: t('Mass'), min: 0.5, max: 20, step: 0.1, val: 3.5, unit: 't1' },
          { k: 'd', label: t('Rotor diameter'), min: 6, max: 30, step: 0.5, val: 11, unit: 'm1' },
          { k: 'h', label: t('Height'), min: 0, max: 5000, step: 100, val: 0, unit: 'm' }],
        run: (x, U) => { const r = U.P.hover(x.m * 1000, x.d, x.h), r0 = U.P.hover(x.m * 1000, x.d, 0), big = U.P.hover(x.m * 1000, x.d * 1.2, x.h);
          const rows = [[t('Area the blades sweep'), U.nf(r.A, 1) + ' m²'], [t('Load on each m²'), U.nf(r.load) + ' N'], [t('Air speed through the rotor'), U.nf(r.v, 1) + ' m/s'],
            [t('The least power to hover'), U.nf(r.p / 1000) + ' kW'], [t('With a real rotor, about'), U.nf(r.real / 1000) + ' kW']];
          return { rows, say: x.h > 0 ? tf(t('The thinner air here takes {p} more power than at sea level, and the engines give less.'), { p: U.pct(r.p / r0.p - 1) })
            : tf(t('A rotor 20% wider would need {p} less power. That is why helicopters have long blades.'), { p: U.pct(1 - big.p / r.p) }) }; } },
      src: [[t('FAA: Helicopter Flying Handbook (FAA-H-8083-21)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/helicopter_flying_handbook/', t('how helicopters fly, the controls and autorotation')],
        [t('Hong Kong PolyU Virtual Lab: Rotorcraft'), 'https://www.polyu.edu.hk/aae/AAEVirtualLab/modules/rotorcraft/', t('the equations for the hover')],
        [t('J. G. Leishman: Principles of Helicopter Aerodynamics (Cambridge University Press)'), '', t('how real rotors compare with the perfect one')]] }"""

QUIZ = r"""[
  [t('What would happen without a tail rotor?'), t('The body would spin the opposite way to the main rotor.'),
   [t('The helicopter could not climb.'), t('The main rotor would stop.'), t('Nothing would change.')],
   t('The engine pushes the rotor round, and the rotor pushes back on the body.'), 2],
  [t('How does a helicopter start to move forward?'), t('The rotor tilts forward, and part of its lift pulls it along.'),
   [t('The tail rotor pushes it.'), t('The engines blow backwards.'), t('Small wheels drive it.')],
   t('The cyclic stick changes each blade’s angle as it goes round, and that tilts the rotor.'), 3],
  [t('The engine stops in flight. What keeps the rotor turning?'), t('Air flowing up through it as the helicopter comes down.'),
   [t('A large battery.'), t('Nothing, it stops at once.'), t('The tail rotor.')],
   t('This is called autorotation, and pilots practise it.'), 6],
  [t('Which of these needs the most power?'), t('Hovering high above the ground.'),
   [t('Flying at a moderate speed.'), t('Hovering just above the ground.'), t('They all need the same.')],
   t('Forward speed brings fresh air to the rotor, and the ground helps to hold the air up.'), 5],
  [t('Why can’t a helicopter fly as fast as a jet?'), t('The blades going back meet air that is too slow, and those going forward meet air that is too fast.'),
   [t('It is too heavy.'), t('The doors would open.'), t('The tail is too long.')],
   t('The faster it flies, the bigger the difference between the two sides of the rotor.'), 4]]"""

if __name__ == '__main__':
    install('heli', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
