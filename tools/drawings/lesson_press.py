"""How it works: pressurisation (an-press). Step 1 the air thinning with height, with two samples of it; steps 2 and 3 an
airliner cut open along its length, so the air can be followed from the engine through a pack and the ceiling duct into
the cabin and out of the outflow valve; steps 4 and 5 the cabin cut across, pushed outwards like a balloon, and the
oxygen masks with the quick descent.

    python3 tools/drawings/lesson_press.py
"""
import math
import random

from lessonkit import N, SKIN, WING, FIN, AIR, BLUE, RUST, ORANGE, YELLOW, GREY, sky, cloud, labels, step_css, side_plane, arrow, wrap_svg, install

KM = lambda km: 410 - km * 29           # height scale of step 1
CX, CY, R = 664, 236, 180               # the cabin cut across
FLOOR = CY + 48
SEATS = [CX + s * d for s in (-1, 1) for d in (114, 78, 42)]
CUT, DARK, COLD = '#C3CDD4', '#33495A', '#5AA0C8'
SHIRT = ['#4F7C98', '#B7713F', '#5E8A6B', '#8A6A92', '#C09A3E', '#6C7E8C']
FACE = ['#E8B993', '#8C5B3C', '#F0CBA8', '#C48B62', '#6F4630', '#DDA77F']
HAIR = ['#3A2A20', '#1F1A18', '#8A5A2B', '#2B211C', '#15110F', '#6B6B6B']


def P(d, fill='none', st=N, w=2.2, extra=''):
    return f'<path d="{d}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{w}"' if w else '') + f' {extra}></path>'


def Q(x, y, w, h, fill, rx=0, sw=2, st=N, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{sw}"' if sw else '') + f' {extra}></rect>'


def C(x, y, r, fill, sw=2, st=N, extra=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{sw}"' if sw else '') + f' {extra}></circle>'


def F(d, color, w=4, cls=''):
    """A dashed line of moving air."""
    return f'<path class="flow {cls}" d="{d}" stroke="{color}" stroke-width="{w}" fill="none"></path>'


def defs():
    stops = lambda st: ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{p[0]}"' if p else '') + '></stop>' for o, c, *p in st)
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">{stops(st)}</linearGradient>'
    rad = lambda i, *st: f'<radialGradient id="{i}">{stops(st)}</radialGradient>'
    tube = ((0, '#6F8290'), (.28, '#F4F7F8'), (.55, '#C2CDD4'), (1, '#64798A'))
    return ('<defs>' + lin('prtube', 0, *tube) + lin('prtubeh', 1, *tube) + lin('prbody', 1, (0, '#E3E8EA'), (.2, '#FFFFFF'), (.6, '#EEEDE7'), (1, '#A3B2BB')) + lin('prroom', 1, (0, '#FFFDF6'), (1, '#E9E4D6')) + lin('prhold', 1, (0, '#C9D1D3'), (1, '#AEB9BE'))
            + lin('prrock', 0, (0, '#A9B6B4'), (.5, '#8D9D9C'), (1, '#64787C')) + lin('prfar', 1, (0, '#C3D0D6'), (1, '#AFC0C6')) + lin('prgrass', 1, (0, '#A9BA9B'), (1, '#8FA386')) + lin('prbin', 1, (0, '#F4F6F6'), (1, '#BCC8CE'))
            + lin('prwing', 1, (0, '#E2E8EB'), (1, '#93A5B0')) + lin('prseat', 1, (0, '#35566D'), (1, '#1C3A4F')) + lin('prcold', 1, (0, '#BFE0F0'), (1, '#6FB0D2')) + rad('prglass', (0, '#FFFFFF'), (.75, '#EAF2F6'), (1, '#C6D8E2')) + '</defs>')


def dots(seed, n, inside, box, r=2.6, col=AIR):
    rnd, out = random.Random(seed), []
    while len(out) < n:
        x, y = rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3])
        if inside(x, y):
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{col}"></circle>')
    return ''.join(out)


# ---- step 1: the air gets thinner with height
def heights():
    tick = lambda k: P(f'M64,{KM(k):.0f} H76', w=1.8) + f'<text x="58" y="{KM(k) + 5:.0f}" text-anchor="end" class="sm">{k} km</text>'
    peak = KM(8.8)
    rock = (P(f'M80,410 L196,300 L236,322 L330,214 L420,300 L470,270 L600,410 Z', 'url(#prfar)', w=0) + P(f'M120,410 L214,290 L252,270 L300,196 L330,{peak:.0f} L352,190 L380,214 L430,296 L476,330 L540,410 Z', 'url(#prrock)', w=2)
            + P(f'M330,{peak:.0f} L322,200 L338,240 L318,300 L346,350 L330,410 H540 L476,330 L430,296 L380,214 L352,190 Z', '#4E6268', w=0, extra='opacity=".35"')
            + P(f'M286,217 L300,196 L330,{peak:.0f} L352,190 L380,214 L388,228 L370,222 L360,240 L346,214 L332,236 L318,212 L304,232 Z', '#FFFFFF', w=1.4) + P('M214,290 L240,276 L236,300 L222,304 Z M430,296 L444,308 L430,316 Z', '#FFFFFF', w=0, extra='opacity=".85"'))
    def jar(x, y, n, seed, r=76):
        ins = lambda a, b: math.hypot(a - x, b - y) < r - 10
        box = (x - r, y - r, x + r, y + r)
        return (C(x, y, r, 'url(#prglass)', 0) + f'<g class="pr-j1">{dots(seed, n // 2, ins, box, 4.4, BLUE)}</g><g class="pr-j2">{dots(seed + 1, n - n // 2, ins, box, 4.4, BLUE)}</g>' + C(x, y, r, 'none', 4)
                + P(f'M{x - r * .7:.0f},{y - r * .5:.0f} A{r * .86:.0f},{r * .86:.0f} 0 0 1 {x - r * .2:.0f},{y - r * .83:.0f}', st='#FFFFFF', w=5, extra='stroke-linecap="round" opacity=".9"'))
    y11 = KM(11)
    return (Q(0, 408, 1000, 32, 'url(#prgrass)', 0, 0) + rock + P('M0,409 H1000', st='#73886B', w=2) + cloud(520, 330, 1.7) + cloud(130, 262, 1.3) + cloud(600, 236, 1.1)
            + P(f'M70,40 V410', w=2) + ''.join(tick(k) for k in (0, 4, 8, 12)) + P(f'M90,{y11 - 2:.0f} H470', st='#FFFFFF', w=6, extra='opacity=".75" stroke-linecap="round"')
            + P(f'M560,{y11:.0f} L790,{y11 - 10:.0f} M640,408 L792,346', w=1.6, extra='stroke-dasharray="6 5"') + f'<g class="pr-cruise"><g transform="translate(510,{y11:.0f})">{side_plane(s=1.5)}</g></g>' + jar(866, 100, 11, 5) + jar(866, 312, 44, 8)
            + f'<text x="866" y="200" text-anchor="middle" class="sm">11 km</text>')


# ---- steps 2 and 3: the airliner cut open along its length
OUTL = 'M962,206 C952,170 905,116 820,112 H300 C200,112 110,122 40,132 L36,150 C110,176 190,268 320,272 H820 C900,272 952,246 962,206 Z'
ROOM = 'M214,123 C240,122 270,121 300,121 H820 C838,122 856,126 872,132 V256 C852,262 836,263 820,263 H320 C280,262 245,256 214,245 Q174,184 214,123 Z'


def person_side(x, i):
    """A seat facing right with a passenger, its foot at the floor (y = 214)."""
    return (P(f'M{x - 10},172 q-4,0 -3,5 l5,24 h20 v-6 h-14 l-4,-21 q-1,-2 -4,-2 Z', 'url(#prseat)', w=1.1) + P(f'M{x - 4},201 V213 M{x + 10},201 V213', st=DARK, w=2) + P(f'M{x - 3},180 q5,-4 9,1 l1,12 h9 l1,17 h-5 l-1,-11 h-10 Z', SHIRT[i % 6], w=.8)
            + C(x + 1, 171, 5.4, FACE[i * 5 % 6], .8) + P(f'M{x - 5},171 a5.6,5.6 0 0 1 9,-4.4 l-4,1.4 l-1,5 Z', HAIR[i * 5 % 6], w=0))


def jet():
    rows = ''.join(P(f'M{x},{323 + a} V{359 - a}', st=c, w=3.4) for x, a, c in ((664, 1, '#7F929F'), (655, 3, '#7F929F'), (646, 5, '#7F929F'), (637, 6, '#7F929F'), (598, 5, '#B5703F'), (589, 3, '#B5703F'), (580, 1, '#B5703F')))
    return (P('M596,302 L612,284 H676 L668,304 Z', 'url(#prwing)', w=1.8) + P('M574,306 H684 Q704,308 708,316 V366 Q704,374 684,376 H574 L560,366 V316 Z', 'url(#prbody)', w=2.4) + P('M568,316 H700 V366 H568 Z', DARK, w=1.4)
            + P('M700,330 Q712,341 700,352 L676,352 V330 Z', 'url(#prtubeh)', w=1.4) + Q(560, 334, 130, 14, 'url(#prtubeh)', 3, 1.4) + rows + P('M606,326 h24 v8 h-24 Z M606,348 h24 v8 h-24 Z', ORANGE, w=1.2) + P('M610,330 h16 M610,352 h16', st='#FFD08A', w=3) + P('M560,331 L534,341 L560,351 Z', 'url(#prtubeh)', w=1.6)
            + '<g class="pr-fan">' + P('M688,317 L694,340 L688,365 L682,340 Z', 'url(#prtubeh)', w=1.4) + '</g>')


def cutaway():
    seats = ''.join(person_side(x, i) for i, x in enumerate(range(246, 862, 33)) if x not in (510, 543))
    hold = ''.join(Q(x, 232, w, 24, c, 2, 1.2) for x, w, c in ((330, 40, '#B98F5E'), (376, 34, '#7E98A8'), (414, 44, '#A9B7BF'), (690, 42, '#A9B7BF'), (738, 36, '#B98F5E'), (780, 40, '#7E98A8')))
    fus = (P('M62,130 L18,-30 H104 Q150,40 206,115 Z', FIN) + P('M50,-20 L104,124', st='#4C6A80', w=1.8) + P(OUTL, 'url(#prbody)', w=3) + P('M60,140 L-20,128 V138 L70,154 Z', 'url(#prwing)', w=1.8)
           + P(ROOM, 'url(#prroom)', w=1.6) + P('M197,216 H872 V256 C852,262 836,263 820,263 H320 C280,262 245,256 214,245 Q200,232 197,216 Z', 'url(#prhold)', w=0)
           + ''.join(Q(x, 154, 9, 14, '#BFD9E6', 4, 1.2) for x in range(232, 866, 33)) + P('M226,150 H506 M560,150 H866', st='#CBC6B8', w=1.4) + P('M226,139 H506 V148 H226 Z M560,139 H866 V148 H560 Z', 'url(#prbin)', w=1.2) + seats
           + P('M197,215 H872', w=4) + hold + ''.join(P(f'M{x},217 V262', st='#8FA1AD', w=2) for x in (322, 470, 550, 650, 682, 826))
           + P('M214,123 Q174,184 214,245', st=RUST, w=6) + P('M872,132 V256', w=3) + P('M892,142 C918,150 936,164 946,180 L912,184 L888,174 Z', FIN, w=1.8) + P('M914,151 L922,182', st='#E3E8EA', w=2.4))
    duct = Q(230, 126, 630, 9, '#D6E9F2', 4, 1.6) + Q(520, 130, 14, 116, '#D6E9F2', 3, 1.6) + Q(560, 224, 82, 34, 'url(#prcold)', 5, 2) + C(584, 241, 11, '#EAF4F9', 1.6) + '<g class="pr-spin" style="transform-origin: 584px 241px">' + P('M584,231 V251 M574,241 H594', w=2.4) + '</g>' + P(''.join(f'M{x},230 V252' for x in (606, 612, 618, 624, 630)), st='#3E7FA3', w=2.4)
    wing = P('M716,262 L450,266 L396,282 L470,292 H700 Q716,280 716,262 Z', 'url(#prwing)', w=2.2)
    pipe = P('M638,326 V290 Q638,284 632,284 H620 Q614,284 614,278 V258', st=N, w=11) + P('M638,326 V290 Q638,284 632,284 H620 Q614,284 614,278 V256', st='#F3D3BC', w=7.4)
    air = (F('M638,326 V290 Q638,284 632,284 H620 Q614,284 614,278 V258', ORANGE, 4) + F('M560,241 H527 V130', COLD, 4) + F('M520,130.5 H238', COLD, 4) + F('M534,130.5 H854', COLD, 4)
           + ''.join(F(f'M{x},138 C{x},170 {x - 6},184 {x - 10},206', COLD, 3) for x in (263, 329, 395, 461, 593, 659, 725, 791, 850)))
    return fus + duct + wing + jet() + pipe + air


def pack():
    """The pack enlarged: hot air in on the right, cooled by outside air, then by driving a small turbine."""
    return (P('M561,228 L404,306 M572,258 L404,424', w=1.6, extra='stroke-dasharray="6 5"') + Q(20, 296, 384, 134, '#F7F9F9', 14, 2.6)
            + P('M404,346 H338 M262,346 H222 M168,346 H60', w=22) + P('M406,346 H338 M262,346 H222 M168,346 H58', st='#EEF3F5', w=17) + F('M402,346 H340', ORANGE, 5) + F('M262,346 H222', '#C99A5B', 5) + F('M168,346 H64', COLD, 5)
            + Q(262, 312, 76, 68, CUT, 4, 2.2) + P(''.join(f'M{x},314 V378' for x in range(270, 336, 8)), st='#7F929F', w=3) + P('M274,346 H326', st=ORANGE, w=4, extra='opacity=".55"') + ''.join(F(f'M{x},392 V302', BLUE, 3) for x in (282, 300, 318))
            + C(195, 346, 29, 'url(#prtubeh)', 2.4) + '<g class="pr-spin" style="transform-origin: 195px 346px">' + P(''.join(f'M{195 + 6 * math.cos(a):.1f},{346 + 6 * math.sin(a):.1f} Q{195 + 15 * math.cos(a + .5):.1f},{346 + 15 * math.sin(a + .5):.1f} {195 + 24 * math.cos(a + .5):.1f},{346 + 24 * math.sin(a + .5):.1f}' for a in (i * math.pi / 4 for i in range(8))), st=DARK, w=3) + '</g>' + C(195, 346, 6, CUT, 1.6) + arrow(66, 346, 44, 346, color=COLD, w=5, head=13))


def outflow():
    """Step 3: used air under the floor, the valve at the back, enlarged, and the two heights."""
    x, y, r = 128, 346, 82
    door = f'<g class="pr-valve" style="transform-origin: {x - 26}px {y + 6}px">' + P(f'M{x - 26},{y + 1} H{x + 25} Q{x + 29},{y + 6} {x + 25},{y + 11} H{x - 26} Z', RUST, w=2.2) + '</g>'
    zoom = (Q(x - r, y - r, 2 * r, 2 * r, '#E9E4D6', 0, 0) + Q(x - r, y + 6, 2 * r, r, '#C9DDE8', 0, 0) + ''.join(P(d, 'url(#prtubeh)', w=2.2) for d in (f'M{x - r},{y - 2} H{x - 30} V{y + 14} H{x - r} Z', f'M{x + 30},{y - 2} H{x + r} V{y + 14} H{x + 30} Z'))
            + ''.join(F(f'M{x + a},{y - 76} C{x + a},{y - 30} {x + 8 + a * .16:.0f},{y - 22} {x + 6 + a * .14:.0f},{y + 14} S{x - 20 + a * .3:.0f},{y + 50} {x - 40 + a * .3:.0f},{y + 80}', BLUE, 4) for a in (-46, 0, 46)) + door + C(x - 26, y + 6, 5.5, CUT, 1.8))
    base = 402
    bar = lambda bx, h, fill, k: Q(bx, base - h, 62, h, fill, 4, 2) + f'<text data-mx="20" x="{bx + 31}" y="{base + 20}" text-anchor="middle" class="sm">{{{{an.l.pr_{k}}}}}</text>'
    return (''.join(F(f'M{x0},219 L{x0 - 8},224 H300 Q276,226 268,262 L256,298', BLUE, 3.4) for x0 in (840, 500)) + P('M254,262 L282,267', st=RUST, w=6) + P(f'M262,270 L{x + 30},{y - 76} M270,272 L{x + 72},{y + 40}', w=1.6, extra='stroke-dasharray="6 5"')
            + f'<clipPath id="provz"><circle cx="{x}" cy="{y}" r="{r}"></circle></clipPath><g clip-path="url(#provz)">{zoom}</g>' + C(x, y, r, 'none', 4)
            + Q(744, 288, 242, 144, '#F7F9F9', 14, 2.6) + P(f'M762,{base} H970', w=2.6) + bar(786, 99, 'url(#prcold)', 'outs') + bar(884, 22, YELLOW, 'cabs') + f'<text x="858" y="314" class="sm">11 km</text>')


# ---- steps 4 and 5: the cabin cut across
def across():
    ring = lambda r, n, f: ''.join(f(i * 360 / n) for i in range(n))
    stringer = ring(R - 11, 40, lambda a: f'<path d="M-4,-7 H4 M0,-7 V3 M0,3 H5" stroke="#5F7484" stroke-width="2" fill="none" transform="translate({CX + (R - 12) * math.cos(math.radians(a)):.1f},{CY + (R - 12) * math.sin(math.radians(a)):.1f}) rotate({a + 90:.0f})"></path>')
    def seat(i, x):
        return (Q(x - 16, 214, 32, 56, 'url(#prseat)', 8, 1.6) + Q(x - 9, 200, 18, 20, 'url(#prseat)', 6, 1.4) + P(f'M{x - 13},262 V236 Q{x - 12},226 {x - 4},225 H{x + 4} Q{x + 12},226 {x + 13},236 V262 Z', SHIRT[i], w=1.3) + P(f'M{x - 12},262 h24 v8 h-24 Z', DARK, w=1.1) + P(f'M{x - 10},270 V{FLOOR - 3} M{x + 10},270 V{FLOOR - 3}', st=DARK, w=3)
                + Q(x - 3, 219, 6, 9, FACE[i], 2, 0) + C(x, 211, 10, FACE[i], 1.2) + P(f'M{x - 10.4},212 a10.4,10.4 0 0 1 20.8,0 q-4,-6 -10,-6 q-7,0 -10.8,6 Z', HAIR[i], w=0) + P(f'M{x - 4},211 v2 M{x + 4},211 v2', st=N, w=1.8, extra='stroke-linecap="round"') + P(f'M{x - 3},217 q3,2 6,0', st='#7A3B2A', w=1.3, extra='class="pr-smile"'))
    bins = ''.join(f'<g transform="translate({CX},0) scale({s},1)">' + P('M52,112 Q96,112 132,144 Q136,152 128,158 L64,164 Q52,164 50,152 Z', 'url(#prbin)', w=1.8) + P('M58,121 Q92,122 122,146', st='#8FA1AD', w=1.4) + Q(64, 163, 58, 6, '#DDE5E9', 2, 1.2) + P('M46,102 Q50,112 48,126', st=COLD, w=5) + '</g>' for s in (-1, 1))
    beam = P(f'M{CX - 160},{FLOOR} H{CX + 160} V{FLOOR + 15} H{CX - 157} Z', 'url(#prtubeh)', w=2) + ''.join(C(CX + x, FLOOR + 7.5, 3.6, DARK, 0) for x in range(-132, 133, 24)) + P(f'M{CX - 104},{FLOOR + 15} V{CY + 128} M{CX + 104},{FLOOR + 15} V{CY + 128}', st=N, w=8) + P(f'M{CX - 104},{FLOOR + 15} V{CY + 128} M{CX + 104},{FLOOR + 15} V{CY + 128}', st=CUT, w=4.4)
    hold = P(f'M{CX - 92},{FLOOR + 24} H{CX + 92} V{CY + 118} L{CX + 62},{CY + 143} H{CX - 62} L{CX - 92},{CY + 118} Z', '#D9DEDF', w=1.8) + P(f'M{CX},{FLOOR + 24} V{CY + 143} M{CX - 92},{FLOOR + 48} H{CX + 92}', st='#9FB0BA', w=1.6)
    ins = lambda x, y: math.hypot(x - CX, y - CY) < R - 32 and 116 < y < FLOOR - 8
    box = (CX - R, 60, CX + R, FLOOR)
    return ('<g class="pr-skin">' + C(CX, CY, R, '#DCE4E8', 7) + C(CX, CY, R - 6, 'none', 2.4, '#A9B8C1') + stringer + C(CX, CY, R - 20, '#F3E7C8', 1.4, '#C9B98C') + C(CX, CY, R - 27, 'url(#prroom)', 1.8) + f'<clipPath id="prin"><circle cx="{CX}" cy="{CY}" r="{R - 28}"></circle></clipPath><g clip-path="url(#prin)">' + Q(CX - R, FLOOR, 2 * R, R, 'url(#prhold)', 0, 0) + '</g>'
            + P(f'M{CX - 48},104 Q{CX},90 {CX + 48},104', st='#CBC6B8', w=3) + P(f'M{CX - 30},108 Q{CX},100 {CX + 30},108', st='#FFFFFF', w=5) + C(CX, 95, 0, 'none', 0) + bins
            + ''.join(Q(CX + s * 152 - 6, 192, 12, 34, '#BFD9E6', 6, 1.8) for s in (-1, 1)) + f'<g class="pr-air"><g class="pr-j1">{dots(3, 34, ins, box, 2.6)}</g><g class="pr-j2">{dots(4, 34, ins, box, 2.6)}</g></g>' + ''.join(seat(i, x) for i, x in enumerate(SEATS)) + beam + hold + '</g>')


def bulkhead():
    """Step 4: the domed wall at the back of the cabin, enlarged, and one square metre of skin."""
    x, y, r = 178, 212, 126
    ins = lambda a, b: math.hypot(a - x, b - y) < r - 6 and a > x + 4 + (b - y) ** 2 * .0036 and abs(b - y) < 74
    inner = (Q(x - r, y - r, 2 * r, 2 * r, '#D3E1E9', 0, 0) + P(f'M{x + r},{y - 86} H{x + 30} L{x - r},{y - 62} V{y + 34} L{x + 40},{y + 86} H{x + r} Z', '#C3CDD4', w=0) + P(f'M{x + r},{y - 78} H{x + 30} Q{x - 34},{y} {x + 30},{y + 78} H{x + r} Z', 'url(#prroom)', w=0)
             + f'<g class="pr-j1">{dots(21, 34, ins, (x - r, y - r, x + r, y + r), 3.6, BLUE)}</g>' + P(f'M{x + r},{y - 82} H{x + 30} L{x - r},{y - 60} M{x + r},{y + 82} H{x + 40} L{x - r},{y + 32}', w=9) + P(f'M{x + r},{y - 82} H{x + 30} L{x - r},{y - 60} M{x + r},{y + 82} H{x + 40} L{x - r},{y + 32}', st=CUT, w=4)
             + P(f'M{x + 30},{y - 80} Q{x - 36},{y} {x + 30},{y + 80}', w=12) + P(f'M{x + 30},{y - 80} Q{x - 36},{y} {x + 30},{y + 80}', st='#E08A55', w=7) + ''.join(arrow(x + 34 - (3 if d else 20), y + d, x - 34 + (12 if d else 0), y + d, cls='pr-out', color=RUST, w=5, head=13) for d in (-44, 0, 44)))
    return f'<clipPath id="prbk"><circle cx="{x}" cy="{y}" r="{r}"></circle></clipPath><g clip-path="url(#prbk)">{inner}</g>' + C(x, y, r, 'none', 4)


def descent():
    """Step 5: the quick descent, height against time."""
    return (Q(22, 78, 330, 274, '#F7F9F9', 14, 2.6) + P('M84,100 V322 H334', w=2.2) + P('M84,136 H334 M84,270 H334', st='#C9D3DA', w=1.6, extra='stroke-dasharray="5 6"') + '<text x="78" y="141" text-anchor="end" class="sm">11 km</text><text x="78" y="275" text-anchor="end" class="sm">3 km</text>'
            + P('M84,322 V136 H140 C160,136 166,150 176,166 L232,248 C242,262 250,270 268,270 H334 V322 Z', BLUE, w=0, extra='opacity=".14"') + P('M84,136 H140 C160,136 166,150 176,166 L232,248 C242,262 250,270 268,270 H334', st=BLUE, w=3.6) + f'<g class="pr-desc">{side_plane(s=1.15)}</g>')


def svg():
    push = ''.join(arrow(CX + (R + 8) * math.cos(math.radians(d)), CY + (R + 8) * math.sin(math.radians(d)), CX + (R + 38) * math.cos(math.radians(d)), CY + (R + 38) * math.sin(math.radians(d)), cls='pr-puls', color=RUST, w=5, head=13) for d in (-160, -132, -48, -20, 8, 36, 144, 172))
    masks = ''.join(f'<g class="pr-mask" style="animation-delay: {.5 + (i % 3) * .12:.2f}s">' + P(f'M{x - 5},169 Q{x - 9},190 {x - 6},208 M{x + 5},169 Q{x + 9},190 {x + 6},208', st='#7F929F', w=1.6) + P(f'M{x - 7},210 H{x + 7} L{x + 5},221 Q{x},224 {x - 5},221 Z', YELLOW, w=1.4) + P(f'M{x - 4},221 q4,10 8,0', '#FFFFFF', w=1.1) + '</g>' for i, x in enumerate(SEATS))
    o = [sky(), defs(), f'<g class="pr-s1">{heights()}</g>', f'<g class="pr-s2">{cloud(330, 60, 1.2)}{cloud(860, 60, 1.4)}{cutaway()}</g>', f'<g class="pr-s2b">{pack()}</g>', f'<g class="pr-s3">{outflow()}</g>',
         f'<g class="pr-s4">{across()}</g>', f'<g class="pr-s4b">{bulkhead()}{push}</g>', f'<g class="pr-s5">{descent()}{masks}</g>']
    L = [(94, 34, 'start', 1, .6, 'thin'), (94, 62, 'start', 1, 1.6, 'cold'), (330, 142, 'middle', 1, .3, 'mtn'), (866, 414, 'middle', 1, 1, 'sea'),
         (560, 92, 'middle', 2, 2, 'in'), (632, 408, 'middle', 2, .4, 'hot'), (212, 418, 'middle', 2, 1.2, 'packs'),
         (226, 416, 'start', 3, .4, 'valve'), (560, 92, 'middle', 3, 1.4, 'cab'),
         (CX, 32, 'middle', 4, 1, 'push'), (178, 368, 'middle', 4, 1.8, 'bulk'), (CX, 32, 'middle', 5, 1.2, 'masks')]
    o.append(labels('pr', L))
    return wrap_svg(''.join(o))


S = '.an.an-press'
VB = 'transform-box:view-box;'
show = lambda cls, steps: f'{S} .{cls}{{opacity:0;visibility:hidden;transition:opacity .7s,visibility .7s}}' + ','.join(f'{S}.c{k} .{cls}' for k in steps) + '{opacity:1;visibility:visible}'
CSS = ''.join([
    step_css(S, 5),
    show('pr-s1', [1]), show('pr-s2', [2, 3]), show('pr-s2b', [2]), show('pr-s3', [3]), show('pr-s4', [4, 5]), show('pr-s4b', [4]), show('pr-s5', [5]),
    f'{S} .pr-j1{{animation:pr-j1 3.4s ease-in-out infinite alternate}}{S} .pr-j2{{animation:pr-j2 2.9s ease-in-out infinite alternate}}@keyframes pr-j1{{from{{transform:translate(-4px,3px)}}to{{transform:translate(4px,-4px)}}}}@keyframes pr-j2{{from{{transform:translate(4px,4px)}}to{{transform:translate(-4px,-3px)}}}}',
    f'{S} .pr-cruise{{animation:pr-cruise 5s ease-in-out infinite alternate}}@keyframes pr-cruise{{from{{transform:translateX(-14px)}}to{{transform:translateX(8px)}}}}',
    f'{S} .pr-spin{{{VB}animation:pr-spin 1.2s linear infinite}}@keyframes pr-spin{{to{{transform:rotate(-360deg)}}}}',
    f'{S} .pr-fan{{{VB}transform-origin:0 341px;animation:pr-fan .3s ease-in-out infinite alternate}}@keyframes pr-fan{{to{{transform:scaleY(.4)}}}}',
    f'{S} .pr-valve{{{VB}transform:rotate(38deg);animation:pr-valve 4s ease-in-out infinite}}@keyframes pr-valve{{0%,100%{{transform:rotate(62deg)}}50%{{transform:rotate(14deg)}}}}',
    f'{S} .pr-skin{{{VB}transform-origin:{CX}px {CY}px}}{S}.c4 .pr-skin{{animation:pr-skin 2.4s ease-in-out infinite}}@keyframes pr-skin{{50%{{transform:scale(1.018)}}}}',
    f'{S} .pr-puls{{animation:pr-puls 2.4s ease-in-out infinite}}@keyframes pr-puls{{0%,100%{{opacity:.45}}50%{{opacity:1}}}}{S} .pr-out{{animation:pr-out 2.4s ease-in-out infinite}}@keyframes pr-out{{0%,100%{{transform:translateX(5px)}}50%{{transform:translateX(-4px)}}}}',
    f'{S} .pr-air{{transition:opacity 1.5s}}{S}.r5 .pr-air{{opacity:.25}}',
    f'{S}.c5 .pr-mask{{animation:pr-mask .9s ease-out both}}@keyframes pr-mask{{from{{transform:translateY(-44px);opacity:0}}70%{{transform:translateY(5px);opacity:1}}to{{transform:none;opacity:1}}}}',
    f'{S} .pr-desc{{transform:translate(300px,266px);animation:pr-desc 7s linear infinite}}@keyframes pr-desc{{0%,8%{{transform:translate(100px,132px)}}16%{{transform:translate(142px,133px)}}23%{{transform:translate(172px,156px) rotate(48deg)}}50%{{transform:translate(230px,242px) rotate(50deg)}}60%{{transform:translate(264px,265px) rotate(8deg)}}70%,100%{{transform:translate(300px,266px)}}}}',
])

ENTRY = """{ id: 'press', cls: 'an-press', ms: 9000, words: ['pressurisation', 'packs', 'cabin-altitude', 'outflow-valve', 'bulkhead'], title: t('Air to breathe up high'), steps: [
      [t('Thin air'), t('At a cruising height of 11 km the air is thin and cold: about a quarter of the pressure at sea level and around −55 °C. Higher than the tallest mountains, it is far too thin to breathe for long.')],
      [t('Pumping air in'), t('So the cabin is filled with air. It comes from the engines, or from electric compressors on some aircraft, and the packs cool and clean it before it flows in through outlets above the seats. All the air in the cabin is changed every few minutes.')],
      [t('The outflow valve'), t('A valve near the tail lets air out all the time. By opening and closing it, the system holds the cabin at the pressure of a town about 2,400 m up rather than at sea level, which eases the load on the fuselage. That is why your ears pop on the way up and down.')],
      [t('A metal balloon'), t('With more pressure inside than out, the fuselage is pushed outwards like a balloon, with about 5 tonnes on every square metre of skin. The round shape, the frames and the pressure bulkhead at the back are built to take this on every flight.')],
      [t('If the pressure is lost'), t('If the cabin loses its pressure, oxygen masks drop from above the seats: put yours on before helping others. The pilots put on their own masks and descend quickly to about 3 km, where the air is thick enough to breathe.')]] },"""

LABELS = ("pr_mtn: t('Highest mountains: about 8.8 km'), pr_thin: t('11 km: a quarter of the air pressure'), pr_cold: t('About −55 °C outside'), "
          "pr_packs: t('Packs'), pr_in: t('Cooled, clean air flows in'), pr_valve: t('Outflow valve'), pr_cab: t('Cabin kept at about 2,400 m'), "
          "pr_sea: t('Sea level'), pr_hot: t('Hot air from the engine'), pr_outs: t('Outside'), pr_cabs: t('Cabin'), pr_bulk: t('Pressure bulkhead'), pr_push: t('About 5 tonnes on every square metre'), pr_masks: t('Masks drop, the pilots descend fast')")

TERMS = [
    ('cabin-altitude', 'Systems', 'Cabin altitude', 'The height whose air pressure the cabin is kept at in flight, usually about 2,400 m (8,000 ft) or lower on newer aircraft. Keeping it below sea-level pressure eases the load on the fuselage.', None, ['cabin altitude']),
    ('outflow-valve', 'Systems', 'Outflow valve', 'A valve near the tail that lets cabin air out all the time. Opening and closing it is how the cabin pressure is controlled; after landing it opens wide.', None, ['outflow valve']),
]
DEEP = r"""{
      eqs: [
        ['Δp = p_{cabin} − p_{outside}', t('Pressure difference'), t('delta p equals p cabin minus p outside'),
          t('Both pressures come from the standard atmosphere: the cabin at its own altitude, the outside at the cruising height. Above 11 km the pressure falls by about 15% for every kilometre.')],
        ['σ_{hoop} = Δp r ÷ t', t('Hoop stress in the skin'), t('sigma hoop equals delta p times r divided by t'),
          t('The skin of a pressurised cylinder is pulled round its circumference. A wider fuselage or a thinner skin carries more stress for the same pressure.')],
        ['σ_{long} = Δp r ÷ (2 t)', t('Lengthwise stress in the skin'), t('sigma long equals delta p times r divided by 2 t'),
          t('Along the fuselage the stress is half as big, so a pressurised fuselage tends to split along its length, not round it.')],
        ['p_{O₂} = 0.21 p', t('Oxygen in the air'), t('p O 2 equals 0.21 times p'),
          t('The air is always about 21% oxygen. With less pressure each breath holds less oxygen, even though the share stays the same.')]],
      sym: [['Δp', t('Pressure difference between inside and outside'), 'Pa'], ['p', t('Air pressure'), 'Pa'], ['σ', t('Stress in the skin: force on each square metre of its cut edge'), 'Pa'],
        ['r', t('Fuselage radius'), 'm'], ['t', t('Skin thickness'), 'm'], ['p_{O₂}', t('Partial pressure of oxygen'), 'Pa']],
      words: t('Rules and fatigue, in words: the certification rules for airliners (CS 25.841 and FAR 25.841) say the cabin altitude must be no more than 8,000 ft, about 2,400 m, under normal operating conditions. Newer composite aircraft keep it lower, near 6,000 ft. The real challenge for the structure is not one flight but thousands: each flight is one pressure cycle that stretches the skin and lets it relax, so inspections count cycles, not hours, to find small cracks before they grow.'),
      exH: t('Worked example: a narrow-body at 12 km'),
      ex: [t('Outside at 12,000 m the pressure is about 19.3 kPa. The cabin is held at 8,000 ft (2,438 m), where it is about 75.3 kPa.'),
        t('Δp ≈ 75.3 − 19.3 ≈ 56 kPa, that is 0.56 bar or 8.1 psi: about 5.7 tonnes pushing outwards on every square metre of skin.'),
        t('Take a fuselage radius of about 1.98 m and a skin 1.6 mm thick, typical values rather than one aircraft’s data: σ_{hoop} = 55 900 × 1.98 ÷ 0.0016 ≈ 69 MPa, and σ_{long} ≈ 35 MPa.'),
        t('A common skin alloy, aluminium 2024-T3, starts to bend for good somewhere around 270 to 345 MPa, depending on the sheet, so the margin is large. The hard part is fatigue over tens of thousands of flights, and the windows and doors, where the stress gathers.'),
        t('Oxygen: at sea level p_{O₂} ≈ 21.2 kPa; in the cabin at 8,000 ft it is about 15.8 kPa, three quarters as much. Healthy people hardly notice.')],
      calc: { note: t('Change the heights and the fuselage. The values start at the worked example.'),
        inputs: [{ k: 'h', label: t('Cruising height'), min: 0, max: 13000, step: 100, val: 12000, unit: 'm' },
          { k: 'c', label: t('Cabin altitude'), min: 0, max: 10000, step: 100, val: 8000, unit: 'ft' },
          { k: 'r', label: t('Fuselage radius'), min: 1, max: 3.5, step: 0.01, val: 1.98, unit: 'mr' },
          { k: 'th', label: t('Skin thickness'), min: 1, max: 3, step: 0.1, val: 1.6, unit: 'mm' }],
        run: (x, U) => { const po = U.P.isaP(x.h), pc = U.P.isaP(x.c * 0.3048), dp = Math.max(0, pc - po), sh = U.P.hoop(dp, x.r, x.th / 1000);
          const rows = [[t('Pressure outside'), U.kPa(po)], [t('Pressure in the cabin'), U.kPa(pc)], [t('Pressure difference'), U.nf(dp / 1000, 1) + ' kPa · ' + U.nf(dp / 6894.76, 1) + ' psi'],
            [t('Load on each m²'), U.nf(dp / 9.81 / 1000, 1) + ' t'], [t('Hoop stress'), U.MPa(sh)], [t('Lengthwise stress'), U.MPa(sh / 2)], [t('Oxygen in each breath'), U.pct(pc / 101325)]];
          const none = x.c * 0.3048 >= x.h;
          return { rows, warn: none || x.c > 8000,
            say: none ? t('The cabin would be at lower pressure than the air outside: no pressurisation is needed.')
              : x.c > 8000 ? t('Higher than the 8,000 ft the rules allow in normal flight.')
              : tf(t('The skin carries {p} of 275 MPa, a careful figure for the stress at which aluminium 2024-T3 sheet starts to bend for good. The hard part is fatigue: one pressure cycle every flight.'), { p: U.pct(sh / 275e6) }) }; } },
      src: [[t('NASA Glenn Research Center: Earth Atmosphere Model'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/earth-atmosphere-equation-metric/', t('the pressure at each height')],
        [t('FAA: Aviation Maintenance Technician Handbook—Airframe (FAA-H-8083-31B)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/FAA-H-8083-31B_Aviation_Maintenance_Technician_Handbook.pdf', t('a large PDF; the chapter on cabin environmental control')],
        [t('FAA: Pilot’s Handbook of Aeronautical Knowledge (FAA-H-8083-25)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/phak', t('the chapters on aircraft systems (pressurised aircraft) and on aeromedical factors (hypoxia)')],
        [t('EASA CS-25 and FAA 14 CFR Part 25, section 25.841: Pressurized cabins'), '', t('the 8,000 ft cabin altitude rule')],
        [t('T. H. G. Megson: Aircraft Structures for Engineering Students (Elsevier)'), '', t('thin-walled pressure vessels')]] }"""


QUIZ = r"""[
  [t('Why is the cabin pressurised?'), t('At cruise height the air is too thin to breathe well.'),
   [t('To keep the aircraft warm.'), t('To make the aircraft stronger.'), t('For the engines.')],
   t('At 11 km the pressure is only about a quarter of that at sea level.'), 1],
  [t('At most, how high is the “cabin altitude” in cruise?'), t('About 2,400 m (8,000 ft).'),
   [t('Sea level.'), t('The same as outside.'), t('About 6,000 m.')],
   t('A higher cabin altitude means a smaller pressure difference and less load on the fuselage; 8,000 ft is the limit in the rules.'), 3],
  [t('How does the system hold the cabin pressure?'), t('Air flows in all the time, and the outflow valve lets just enough out.'),
   [t('The doors seal the cabin and no air moves.'), t('With oxygen bottles.'), t('The windows open a little.')],
   t('Opening and closing the valve sets the pressure, while the air is changed every few minutes.'), 3],
  [t('The air at 8,000 ft is still 21% oxygen. Why does each breath hold less oxygen?'), t('The pressure is lower, so each breath holds less air.'),
   [t('The share of oxygen falls with height.'), t('The engines use it up.'), t('It holds just as much.')],
   t('At 8,000 ft a breath has about three quarters of the oxygen of a breath at sea level.'), 1],
  [t('Why do inspections count flights (cycles), not just hours?'), t('Each flight stretches the skin once, and fatigue grows with the number of flights.'),
   [t('Hours are hard to count.'), t('Only landings wear the tyres.'), t('They count the fuel.')],
   t('The fuselage is blown up like a balloon on every flight and let down again.'), 4]]"""

if __name__ == '__main__':
    install('press', svg(), CSS, ENTRY, LABELS, 5, TERMS, DEEP, quiz=QUIZ)
