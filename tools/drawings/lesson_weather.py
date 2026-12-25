"""How it works: ice, rain and lightning (an-wx). Steps 1 and 2 the front of a wing cut open in a freezing cloud, step 3
two wing noses cut open (hot air, rubber boots), step 4 a turboprop being de-iced in the snow, steps 5 and 6 an airliner
near a storm, with its radar screen and a close-up of its skin.

    python3 tools/drawings/lesson_weather.py
"""
import math
import random
import re

import lesson_forces as ff
from lesson_forces import P, Q, C
from lessonkit import N, SKIN, WING, NAC, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, GREY, sky, labels, step_css, show_css, force, naca, wing_inside, wrap_svg, install

ICE, HOT, DARK = '#F4FAFD', '#E8703A', '#33495A'


def defs():
    lin = lambda i, v, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    user = lambda i, y1, y2, *st: f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" y1="{y1}" x2="0" y2="{y2}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in st) + '</linearGradient>'
    rad = lambda i, *st: f'<radialGradient id="{i}">' + ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"></stop>' for o, c, a in st) + '</radialGradient>'
    tube = ((0, '#6F8290'), (.28, '#F4F7F8'), (.55, '#C2CDD4'), (1, '#64798A'))
    return ('<defs>' + lin('wxtube', 1, *tube) + lin('wxbody', 1, (0, '#E3E8EA'), (.25, '#FFFFFF'), (.6, '#EEEDE7'), (1, '#A3B2BB')) + lin('wxwing', 1, (0, '#E8EDEF'), (1, '#93A5B0'))
            + lin('wxfin', 0, (0, '#27506B'), (1, '#152F42')) + lin('wxice', 0, (0, '#FFFFFF'), (1, '#BCDDF0')) + lin('wxroom', 1, (0, '#EEF2F3'), (1, '#CBD6DC'))
            + lin('wxtruck', 1, (0, '#F3CD66'), (1, '#C48E22')) + lin('wxglass', 1, (0, '#BFE0EE'), (1, '#5D93B0')) + lin('wxsnow', 1, (0, '#F7FAFB'), (1, '#CFDAE0'))
            + user('wxmetal', 100, 380, (0, '#F7F5EF'), (.55, '#D5DCE0'), (1, '#9FB0BA')) + user('wxstorm', 20, 300, (0, '#DCE4E8'), (.45, '#8496A1'), (1, '#3E515E'))
            + user('wxdusk', 0, 440, (0, '#8DA6B8'), (.7, '#C4D3DB'), (1, '#DDE4E4'))
            + rad('wxpuff', (0, '#FFFFFF', .9), (.6, '#FFFFFF', .5), (1, '#FFFFFF', 0)) + rad('wxheat', (0, '#FFC266', .95), (.5, '#F07A2B', .5), (1, '#F07A2B', 0))
            + rad('wxdrop', (0, '#CFEAF8', 1), (.5, '#5FA3CC', 1), (1, '#2F6E9C', 1)) + '</defs>')


def smooth(pts):
    """A soft curve through the points."""
    p = [pts[0]] + list(pts) + [pts[-1]]
    o = f'M{pts[0][0]:.0f},{pts[0][1]:.0f}'
    for i in range(1, len(p) - 2):
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = p[i - 1:i + 3]
        o += f' C{bx + (cx - ax) / 6:.0f},{by + (cy - ay) / 6:.0f} {cx - (dx - bx) / 6:.0f},{cy - (dy - by) / 6:.0f} {cx:.0f},{cy:.0f}'
    return o


class Nose:
    """The front of a wing cut through: at(s, d) is the point s along the skin from the very front (above: s < 0), d outside it."""

    def __init__(self, x, y, c, t, end):
        self.af = [r for r in naca(x, y, c, .02, .4, t, 120) if r[0] <= end]
        self.pts = [u for _, u, l in reversed(self.af)] + [l for _, u, l in self.af][1:]
        k = len(self.af) - 1
        self.s = [0]
        for a, b in zip(self.pts, self.pts[1:]):
            self.s.append(self.s[-1] + math.dist(a, b))
        z = self.s[k]
        self.s = [v - z for v in self.s]

    def at(self, s, d=0):
        s = max(self.s[0], min(self.s[-1] - .01, s))
        i = max(j for j, v in enumerate(self.s[:-1]) if v <= s)
        (ax, ay), (bx, by) = self.pts[i], self.pts[i + 1]
        L = self.s[i + 1] - self.s[i]
        f, tx, ty = (s - self.s[i]) / L, (bx - ax) / L, (by - ay) / L
        return ax + (bx - ax) * f - ty * d, ay + (by - ay) * f + tx * d

    def turn(self, s):
        """The angle of the skin at s, in degrees."""
        (ax, ay), (bx, by) = self.at(s - 3), self.at(s + 3)
        return math.degrees(math.atan2(by - ay, bx - ax))

    def line(self, a, b, d=0, step=8):
        n = max(2, int((b - a) / step))
        return [self.at(a + (b - a) * i / n, d) for i in range(n + 1)]

    def band(self, a, b, d0, d1, step=8):
        return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in self.line(a, b, d0, step) + self.line(a, b, d1, step)[::-1]) + ' Z'

    def path(self, a, b, d=0, step=8):
        return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in self.line(a, b, d, step))

    def shell(self, fill='url(#wxmetal)'):
        a, b = self.s[0], self.s[-1]
        return P(self.path(a, b, 0, 5) + ' Z', fill, w=0)

    def skin(self):
        a, b = self.s[0], self.s[-1]
        return P(self.band(a, b, 0, -8, 5), '#B6C3CB', w=1.4) + P(self.path(a, b, 0, 5), w=3.2)


BIG = Nose(330, 248, 1250, .17, .56)


def ice(nose, seed, back, k):
    """Rough ice on the front: a thick cap with a horn above and one below, thinning out along the skin."""
    rnd = random.Random(seed)
    out, mid = [], []
    n = 46
    for i in range(n + 1):
        s = -back + 1.75 * back * i / n
        e = min(1, min(i, n - i) / 9)
        d = k * (13 * math.exp(-(s / 70) ** 2) + 30 * math.exp(-((s + 58) / 26) ** 2) + 20 * math.exp(-((s - 52) / 24) ** 2) + 9) * e + rnd.uniform(-3.4, 3.4) * k * e
        out.append(nose.at(s, d))
        mid.append(nose.at(s, d * .5 + rnd.uniform(-1.5, 1.5)))
    base = nose.line(-back, .75 * back)
    j = lambda p: ' L'.join(f'{x:.1f},{y:.1f}' for x, y in p)
    cracks = ''.join(f'M{mid[i][0]:.0f},{mid[i][1]:.0f} L{out[i + (1 if i % 2 else -1)][0]:.0f},{out[i + (1 if i % 2 else -1)][1]:.0f} ' for i in range(6, n - 5, 3))
    return P(f'M{j(base)} L{j(out[::-1])} Z', 'url(#wxice)', BLUE, 2.4, 'stroke-linejoin="round"') + P('M' + j(mid[5:-5]), st='#A5CFE6', w=1.6) + P(cracks, st='#A5CFE6', w=1.4)


def puffs(seed, n, box, r0, r1, cls=''):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    return f'<g class="{cls}">' + ''.join(f'<ellipse cx="{rnd.uniform(x0, x1):.0f}" cy="{rnd.uniform(y0, y1):.0f}" rx="{(r := rnd.uniform(r0, r1)):.0f}" ry="{r * .55:.0f}" fill="url(#wxpuff)"></ellipse>' for _ in range(n)) + '</g>'


def wing():
    w = BIG
    rnd = random.Random(5)
    drops = ''
    for i in range(46):
        x, y = rnd.uniform(24, 300), rnd.uniform(96, 400)
        if x < 215 and y > 262:
            continue
        drops += f'<circle class="wx-drop" style="animation-delay: {-rnd.uniform(0, 2.4):.1f}s" cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(3, 5.6):.1f}" fill="url(#wxdrop)"></circle>'
    # inside: ribs with holes, stringers under the skin, spars, tank, the hot-air pipe
    holes = ''.join(C(x, 252, r, '#B9C6CE', 1.6, '#7F929F') for x, r in ((470, 34),))
    strings = ''.join(P('M{:.0f},{:.0f} L{:.0f},{:.0f}'.format(*w.at(s, -8), *w.at(s, -24)) + ' M{:.0f},{:.0f} L{:.0f},{:.0f}'.format(*w.at(s - 8, -24), *w.at(s + 8, -24)), st='#6F8290', w=2.6) for s in (*range(-650, -240, 58), *range(270, 640, 58)))
    pipe = C(392, 250, 17, 'url(#wxtube)', 2.2) + C(392, 250, 8, DARK, 0)
    body = w.shell() + holes + wing_inside(w.af, [min((q[0] for q in w.af), key=lambda v: abs(v - x)) for x in (.155, .47)]) + strings + pipe + w.skin()
    # the close-up of a drop that touches the skin
    c = (112, 344, 84)
    close = (f'<clipPath id="wxc1"><circle cx="{c[0]}" cy="{c[1]}" r="{c[2]}"></circle></clipPath>' + P('M190,312 L332,240 M176,398 L332,256', w=1.6, extra='stroke-dasharray="6 5"')
             + f'<g clip-path="url(#wxc1)">{C(*c, "#DCE9F0", 0)}' + P('M138,250 Q122,344 138,440 H220 V250 Z', 'url(#wxmetal)', w=3) + P('M152,250 Q136,344 152,440', st='#7F929F', w=1.6)
             + P('M136,262 L124,272 L128,286 L114,296 L122,312 L108,326 L116,344 L104,358 L116,374 L110,392 L124,402 L120,420 L137,430 Q122,344 136,262 Z', 'url(#wxice)', BLUE, 2.2, 'stroke-linejoin="round"')
             + ''.join(f'<g class="wx-hit" style="animation-delay: {-i * .8:.1f}s">{C(x, y, r, "url(#wxdrop)", 0)}{C(x - 4, y - 4, r * .28, "#FFFFFF", 0)}</g>' for i, (x, y, r) in enumerate(((66, 318, 12), (82, 372, 10), (52, 400, 9)))) + '</g>' + C(*c, 'none', 3.6))
    # a thermometer below zero
    temp = (Q(40, 62, 18, 92, '#FFFFFF', 9, 2.4) + C(49, 162, 16, '#4E93C4', 2.4) + Q(45, 118, 8, 40, '#4E93C4', 4, 0) + P('M58,92 H72', st=RUST, w=3) + ''.join(P(f'M58,{y} H66', w=1.8) for y in (76, 108, 124, 140))
            + f'<text x="78" y="98" font-size="17" font-weight="700" fill="{RUST}">0 °C</text>')
    low = ''.join(P(smooth([(-20, 268 + d), (150, 272 + d)] + [w.at(s, d) for s in (110, 230, 380, 560, 700)]), st=BLUE, w=3, extra='class="flow"') for d in (40, 68))
    top = ''.join(P(smooth([(-20, 208 - d), (150, 200 - d)] + [w.at(s, e + d) for s, e in ((-70, 44), (-190, 48), (-330, 46), (-500, 44), (-690, 44))]), st=BLUE, w=3, extra='class="flow"') for d in (0, 24))
    wake = P(smooth([w.at(-66, 40), w.at(-190, 48), w.at(-330, 46), w.at(-500, 44), w.at(-690, 44)]) + ' L' + ' L'.join(f'{x:.0f},{y:.0f}' for x, y in w.line(-690, -90, 3, 30)) + ' Z', RUST, w=0, extra='opacity=".16"')
    curls = ''
    for i, (s, d, k) in enumerate(((-150, 24, .8), (-225, 18, .95), (-300, 28, 1), (-380, 16, 1), (-455, 28, 1.1), (-540, 17, 1.05), (-620, 27, 1.1))):
        x, y = w.at(s, d)
        curls += f'<g transform="translate({x:.0f},{y:.0f}) scale({k})"><path class="wx-curl" style="animation-delay: {-i * .37:.2f}s" d="M-20,2 C-14,-15 10,-16 13,-1 C14,11 -4,13 -5,3 C-5,-3 3,-4 4,1" stroke="{RUST}" stroke-width="3" fill="none" stroke-linecap="round"></path></g>'
    lift = P('M790,336 V166 M776,184 L790,164 L804,184', st='#5B7182', w=4, extra='stroke-dasharray="8 6"') + force(730, 336, 730, 246, GREEN)
    return (puffs(3, 13, (0, 40, 1000, 420), 90, 190, 'wx-drift') + body + f'<g class="wx-s1">{drops}{temp}</g><g class="wx-s2">{low}{wake}{top}{curls}{lift}</g>'
            + f'<g class="wx-ice">{ice(w, 3, 190, 1)}</g><g class="wx-s1">{close}</g>')


HOTN, BOOT = Nose(56, 214, 900, .2, .4), Nose(560, 214, 900, .2, .4)


def keep_off():
    """Two wing noses: hot air inside on the left, rubber boots on the right."""
    h, b = HOTN, BOOT
    out = puffs(9, 9, (0, 60, 1000, 400), 80, 150, 'wx-drift')
    end = lambda n: P(f'M{n.pts[0][0]:.0f},{n.pts[0][1]:.0f} q9,24 -3,46 t2,46 t-2,46 L{n.pts[-1][0]:.0f},{n.pts[-1][1]:.0f}', st='#7F929F', w=2)
    spar = lambda x: P(f'M{x},{214 - 80} V{214 + 72} M{x - 13},{214 - 80} H{x + 13} M{x - 13},{214 + 72} H{x + 13}', st='#5B7182', w=5)
    # hot air: a pipe with holes, jets against the skin, the glow and the way out below
    out += h.shell() + f'<ellipse class="wx-glow" cx="136" cy="214" rx="112" ry="84" fill="url(#wxheat)" clip-path="url(#wxh)"></ellipse><clipPath id="wxh"><path d="{h.path(h.s[0], h.s[-1], -4, 6)} Z"></path></clipPath>'
    out += spar(250) + P('M250,150 H396 M250,272 H396', st='#7F929F', w=1.6) + ''.join(C(x, 212, 26, '#B9C6CE', 1.6, '#7F929F') for x in (322,)) + h.skin()
    out += P(h.path(-190, 170, -4), st=HOT, w=7, extra='class="wx-glow"')
    for s in (-120, -62, 0, 62, 120):
        x, y = h.at(s, -13)
        a = math.atan2(y - 214, x - 142)
        out += P(f'M{142 + 25 * math.cos(a):.0f},{214 + 25 * math.sin(a):.0f} L{x:.0f},{y:.0f}', st=HOT, w=5, extra='class="flow"')
    out += C(142, 214, 25, 'url(#wxtube)', 2.6) + C(142, 214, 15, '#F3A15F', 1.6) + C(142, 214, 7, '#FFE0B0', 0)
    out += P(smooth([h.at(150, -22), h.at(196, -20), h.at(226, -4), h.at(262, 16), h.at(320, 24)]), st=HOT, w=4, extra='class="flow"')
    out += ''.join(f'<circle class="wx-drip" style="animation-delay: {-i * .4:.1f}s" cx="{x:.0f}" cy="{y:.0f}" r="{4.4 + i % 3}" fill="url(#wxdrop)"></circle>' for i, (x, y) in enumerate(h.at(s, 9) for s in (-150, -104, -56, -14, 34, 84, 130, 176)))
    out += ''.join(f'<path class="wx-steam" style="animation-delay: {-i * .6:.1f}s" d="M{x:.0f},{y:.0f} q-9,-9 0,-18 t0,-18" stroke="#FFFFFF" stroke-width="4" fill="none" stroke-linecap="round"></path>' for i, (x, y) in enumerate(h.at(s, 14) for s in (-190, -140, -95)))
    # boots: rubber with chambers that swell under the ice
    out += b.shell() + spar(754) + ''.join(C(x, 212, 26, '#B9C6CE', 1.6, '#7F929F') for x in (826,)) + b.skin()
    for i, s in enumerate(range(-132, 133, 33)):
        x, y = b.at(s, 2)
        out += f'<g transform="translate({x:.1f},{y:.1f}) rotate({b.turn(s):.0f})"><ellipse class="wx-cell" rx="17" ry="15" fill="#4A565E" stroke="{N}" stroke-width="2.4"></ellipse></g>'
    out += P(b.band(-176, 176, 6, -2), '#232C32', w=1.6) + P(b.path(-170, 170, 3.4), st='#66747D', w=1.4) + P(b.band(b.s[0], b.s[-1], -2, -8, 5), '#B6C3CB', w=1.2)
    x, y = b.at(20, -10)
    out += P(f'M{x:.0f},{y:.0f} H700', st='url(#wxtube)', w=0) + P(f'M{x + 2:.0f},{y:.0f} H740', st='#5B7182', w=9) + P(f'M{x + 2:.0f},{y:.0f} H740', st='#C2CDD4', w=5) + Q(700, y - 13, 32, 26, 'url(#wxtube)', 5, 2)
    rnd = random.Random(4)
    for i, s in enumerate(range(-150, 151, 30)):
        a = s - 15
        p = b.line(a, a + 30, 7, 10) + [b.at(a + 30 - 10 * j, 24 * (1 - (s / 230) ** 2) + rnd.uniform(-5, 5)) for j in range(4)]
        ox, oy = b.at(s, 100)
        cx, cy = b.at(s, 0)
        out += f'<path class="wx-shard" style="--x: {(ox - cx) * .55 + 34:.0f}px; --y: {(oy - cy) * .55 + 12:.0f}px; --t: {rnd.choice((-50, -30, 35, 60))}deg" d="M{" L".join(f"{x:.1f},{y:.1f}" for x, y in p)} Z" fill="url(#wxice)" stroke="{BLUE}" stroke-width="2.2" stroke-linejoin="round"></path>'
    return out + end(h) + end(b)


def wheel(x, y, r):
    return C(x, y, r, '#2A333A', 2.2) + C(x, y, round(r * .56, 1), 'url(#wxtube)', 1.4) + C(x, y, round(r * .18, 1), DARK, 0)


def gate():
    """A high-wing turboprop in the snow, with a truck spraying fluid on its wing."""
    rnd = random.Random(8)
    snow = ''.join(f'<circle class="wx-snow" style="animation-delay: {-rnd.uniform(0, 5):.1f}s" cx="{rnd.uniform(0, 1010):.0f}" cy="{rnd.uniform(-30, 380):.0f}" r="{rnd.uniform(1.8, 4.2):.1f}" fill="#FFFFFF"></circle>' for _ in range(80))
    back = (Q(0, 0, 1000, 440, 'url(#wxroom)', 0, 0) + P('M0,292 L130,262 L250,284 L420,252 L600,282 L780,256 L1000,286 V360 H0 Z', '#C3D0D7', w=0)
            + Q(690, 226, 310, 124, '#AEBDC6', 0, 0) + Q(682, 214, 330, 16, '#F4F8F9', 6, 0) + ''.join(Q(x, 246, 34, 30, '#F3DDA0', 3, 0) for x in range(706, 990, 48)) + ''.join(P(f'M{x},350 V150', st='#9AAAB4', w=5) + f'<ellipse cx="{x}" cy="146" rx="46" ry="26" fill="url(#wxheat)" opacity=".55"></ellipse>' + Q(x - 13, 140, 26, 8, '#FFF1C9', 3, 1.4) for x in (52, 668))
            + P('M0,346 C160,336 330,350 520,344 S860,338 1000,348 V440 H0 Z', 'url(#wxsnow)', w=0) + P('M60,392 C300,382 640,398 980,386 M20,418 C300,408 700,426 990,410', st='#B4C3CC', w=3))
    # the aircraft, nose right
    fus = 'M58,214 C120,200 170,196 230,196 H500 C552,196 590,222 598,254 C592,282 552,292 500,292 H262 C180,290 104,248 58,230 Z'
    win = ''.join(Q(x, 226, 10, 16, FIN, 5, 0) for x in range(214, 520, 26) if x not in (474,))
    ship = (P('M340,284 L332,344 M352,284 L342,344', st='#7F929F', w=6) + P('M530,286 V346', st='#7F929F', w=7) + wheel(326, 350, 19) + wheel(348, 350, 19) + wheel(530, 354, 14)
            + P('M92,212 L62,92 H110 L176,200 Z', 'url(#wxfin)', w=2.8) + P('M82,96 L112,206', st='#5C7C92', w=1.8) + Q(32, 82, 108, 13, 'url(#wxwing)', 6, 2.4)
            + P(fus, 'url(#wxbody)', w=3) + P('M80,238 C150,268 210,274 262,274 H560 C578,272 590,264 595,258', st='#5F8FB2', w=3) + win
            + Q(180, 218, 17, 44, 'none', 4, 1.6, '#7F929F') + Q(470, 216, 20, 52, 'none', 4, 1.6, '#7F929F') + P('M540,208 L577,228 L566,240 L531,232 Z', FIN, w=1.8) + P('M556,217 L549,235', st='#E3E8EA', w=2)
            + P('M284,288 C300,272 380,272 398,290 L386,300 H298 Z', NAC, w=2.2)
            + P('M276,190 C300,176 380,172 424,182 L436,190 L424,200 H290 Z', 'url(#wxwing)', w=2.6)
            + P('M296,196 C340,182 420,180 462,192 C478,200 478,222 462,230 C420,240 360,238 324,222 Z', 'url(#wxbody)', w=2.6) + P('M448,226 q10,10 22,2', w=2.2)
            + f'<ellipse cx="488" cy="210" rx="7" ry="76" fill="#7F929F" opacity=".22"></ellipse>' + P('M468,192 Q498,200 502,210 Q498,222 468,230 Z', 'url(#wxfin)', w=2.2) + P('M482,196 C474,172 478,146 484,132 C492,146 494,172 490,196 Z M482,226 C474,248 478,274 484,288 C492,274 494,248 490,226 Z', '#2A333A', w=1.6))
    # snow that lies on it; the wing is washed clean from the front
    lie = P('M108,204 C160,188 200,186 236,186 H276 L286,197 C220,196 160,202 110,212 Z M470,197 C520,188 548,198 566,214 C540,204 510,200 470,200 Z', '#FFFFFF', '#B4C3CC', 1.4) + P('M32,84 C44,68 124,68 140,84 Z', '#FFFFFF', '#B4C3CC', 1.4)
    wash = P('M278,190 C284,170 380,160 424,180 C400,178 320,178 278,190 Z', '#FFFFFF', '#B4C3CC', 1.4, 'class="wx-wash"')
    wet = P('M280,189 C304,175 380,171 428,183', st=ORANGE, w=5, extra='class="wx-wet" stroke-linecap="round"') + ''.join(f'<circle class="wx-fall" style="animation-delay: {-i * .35:.2f}s" cx="{x}" cy="208" r="3.6" fill="{ORANGE}"></circle>' for i, x in enumerate((270, 277, 284)))
    steam = ''.join(f'<ellipse class="wx-steam" style="animation-delay: {-i * .5:.1f}s" cx="{x}" cy="{y}" rx="32" ry="20" fill="url(#wxpuff)"></ellipse>' for i, (x, y) in enumerate(((310, 168), (350, 160), (392, 162), (332, 150), (374, 146))))
    # the truck: tank, cab, turning ring, boom, the closed cabin with its operator
    truck = (P('M690,346 H934', st=DARK, w=10) + Q(704, 268, 146, 70, 'url(#wxtruck)', 12, 3) + ''.join(P(f'M{x},270 V336', st='#9A6E16', w=2) for x in (738, 814)) + Q(722, 286, 34, 26, '#F7F9F9', 3, 1.6) + C(739, 299, 7, HOT, 1.4)
             + P('M858,340 V282 Q858,272 868,272 H902 Q910,272 914,280 L930,308 Q936,312 936,320 V340 Z', 'url(#wxtruck)', w=3) + P('M876,282 H900 L914,306 H876 Z', 'url(#wxglass)', w=2) + Q(924, 322, 14, 8, '#FFF1C9', 3, 1.4) + Q(872, 262, 20, 9, ORANGE, 4, 1.6)
             + wheel(738, 350, 20) + wheel(788, 350, 20) + wheel(904, 350, 20)
             + Q(760, 252, 44, 18, DARK, 5, 2) + P('M782,256 L716,132', w=19) + P('M782,256 L716,132', st='#E9EEF0', w=13) + P('M716,132 L622,96', w=15) + P('M716,132 L622,96', st='#E9EEF0', w=9.5) + P('M770,206 L722,166', st='#7F929F', w=7) + C(716, 132, 10, GREY, 2.4)
             + P('M774,252 C740,190 730,160 706,122 L616,88', st=ORANGE, w=2.6)
             + Q(568, 62, 58, 64, 'url(#wxtruck)', 9, 3) + Q(574, 68, 46, 34, 'url(#wxglass)', 5, 2) + P('M586,102 V92 Q586,84 598,84 Q610,84 610,92 V102 Z', RUST, w=1.4) + C(598, 78, 7, '#E8B993', 1.2) + P('M591,77 Q598,66 605,77 Z', YELLOW, w=1.2)
             + P('M572,112 L546,124', w=9) + P('M572,112 L546,124', st=GREY, w=5))
    fan = P('M546,124 Q470,130 392,176 L304,178 Q400,120 546,124 Z', ORANGE, w=0, extra='opacity=".2"') + ''.join(P(f'M546,124 Q{468 - i * 12},{128 - i * 3} {408 - i * 30},{178 - i * 1.5}', st=ORANGE, w=3.6, extra='class="flow"') for i in range(4))
    return back + ship + lie + wash + wet + fan + truck + steam + snow


def plane():
    s = re.sub(r'<g class="ff-cut">.*?</g>', '', ff.plane()).replace('url(#ff', 'url(#wx')
    assert 'ff-' not in s
    i = s.index('>') + 1
    return s[i:-4]


def bolt(d, cls='wx-bolt'):
    j = 'stroke-linejoin="round" stroke-linecap="round"'
    return f'<g class="{cls}">' + P(d, st='#FFE27A', w=17, extra=j + ' opacity=".35"') + P(d, st=YELLOW, w=7, extra=j) + P(d, st='#FFFDF0', w=3, extra=j) + '</g>'


def screen():
    """The weather radar screen in the cockpit: rain in green, yellow and red, and the way round it."""
    x, y = 36, 292
    blob = lambda k, c: f'<path d="M0,-34 C22,-40 42,-20 38,2 C44,24 20,36 2,32 C-20,40 -42,22 -36,0 C-42,-20 -20,-34 0,-34 Z" transform="translate({x + 108},{y + 46}) scale({k})" fill="{c}"></path>'
    arcs = ''.join(P(f'M{x + 80 - r * .94:.0f},{y + 118 - r * .34:.0f} A{r},{r} 0 0 1 {x + 80 + r * .94:.0f},{y + 118 - r * .34:.0f}', st='#5B7F92', w=1.4, extra='stroke-dasharray="4 5"') for r in (36, 66, 96))
    return (Q(x - 8, y - 8, 176, 148, '#5B6C77', 14, 3) + Q(x, y, 160, 132, '#0E1B24', 8, 2) + f'<clipPath id="wxr"><rect x="{x}" y="{y}" width="160" height="132" rx="8"></rect></clipPath><g clip-path="url(#wxr)">'
            + blob(1.0, '#2F9A57') + blob(.68, '#E2C23C') + blob(.38, '#D8412F') + arcs + f'<path class="wx-sweep" style="transform-origin: {x + 80}px {y + 118}px" d="M{x + 80},{y + 118} L{x + 68},{y - 20} H{x + 92} Z" fill="#9FF0C0" opacity=".3"></path>'
            + P(f'M{x + 80},{y + 106} C{x + 74},{y + 84} {x + 40},{y + 74} {x + 40},{y + 44} S{x + 66},{y + 4} {x + 92},{y - 8}', st='#FF9A4D', w=4.5, extra='class="flow"') + '</g>'
            + P(f'M{x + 80},{y + 104} L{x + 90},{y + 124} L{x + 80},{y + 119} L{x + 70},{y + 124} Z', '#FFFFFF', w=0))


def skin():
    """The close-up: carbon-fibre layers with a metal mesh on top that carries the current."""
    cx, cy, r = 470, 352, 78
    o = f'<clipPath id="wxk"><circle cx="{cx}" cy="{cy}" r="{r}"></circle></clipPath>' + P(f'M{cx - 72},{cy - 32} L386,172 L{cx + 60},{cy - 52}', w=1.6, extra='stroke-dasharray="6 5"') + f'<g clip-path="url(#wxk)">' + C(cx, cy, r, '#C9D8E0', 0)
    for i, c in enumerate(('#3A464E', '#55626B', '#2E393F', '#4A575F')):
        y = cy + 14 + i * 18
        o += Q(cx - 90, y, 180, 18, c, 0, 1.2) + P(' '.join(f'M{cx - 90 + k * 12},{y + 18} l{8 if i % 2 else -8},-18' for k in range(17)), st='#7C8A93', w=1.2)
    o += Q(cx - 90, cy - 4, 180, 18, '#D98B45', 0, 1.6) + P(' '.join(f'M{cx - 90 + k * 14},{cy + 14} l14,-18 M{cx - 90 + k * 14},{cy - 4} l14,18' for k in range(13)), st='#8A4F1D', w=1.6) + Q(cx - 90, cy - 11, 180, 7, '#F4F7F8', 0, 1.2)
    o += P(f'M{cx + 90},{cy + 5} H{cx - 90}', st='#FFE27A', w=11, extra='opacity=".5"') + P(f'M{cx + 90},{cy + 5} H{cx - 90}', st='#FFFDF0', w=4, extra='class="flow"')
    return o + '</g>' + C(cx, cy, r, 'none', 3.6)


def storm():
    rnd = random.Random(2)
    rain = ''.join(f'<path class="wx-rain" style="animation-delay: {-rnd.uniform(0, .9):.2f}s" d="M{x:.0f},{y:.0f} l-8,28" stroke="#4E83A8" stroke-width="2.6" stroke-linecap="round"></path>' for x, y in ((rnd.uniform(700, 975), rnd.uniform(282, 385)) for _ in range(46)))
    hail = ''.join(f'<circle class="wx-rain" style="animation-delay: {-rnd.uniform(0, .9):.2f}s" cx="{rnd.uniform(740, 940):.0f}" cy="{rnd.uniform(290, 390):.0f}" r="4" fill="#FFFFFF" stroke="{BLUE}" stroke-width="1.4"></circle>' for _ in range(13))
    puff = lambda x, y, r, k=1: f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * k:.0f}" fill="url(#wxstorm)"></ellipse>'
    cloud = (P('M600,52 C680,18 960,14 1010,34 V96 C940,104 720,104 600,52 Z', 'url(#wxstorm)', w=0) + ''.join(puff(*c) for c in ((820, 74, 92), (900, 96, 90), (760, 122, 72), (950, 160, 84), (724, 182, 66), (830, 170, 96), (690, 238, 60), (770, 238, 66), (860, 240, 74), (950, 238, 70)))
             + ''.join(f'<path d="M{x},{y} a{r},{r} 0 0 1 {r * 1.5:.0f},{-r * .8:.0f}" stroke="#EEF3F5" stroke-width="5" stroke-opacity=".5" fill="none" stroke-linecap="round"></path>' for x, y, r in ((700, 112, 50), (766, 60, 56), (664, 172, 46), (636, 228, 44), (800, 150, 56), (880, 88, 54), (776, 222, 48))))
    land = P('M0,412 C160,398 340,410 520,404 S820,398 1000,410 V440 H0 Z', '#9DB08F', w=0)
    k, ox, oy = .72, 300 - 450 * .72, 196 - 240 * .72
    top = 'M764,240 C752,216 710,192 660,192 H340 C290,192 240,196 202,212'
    low = 'M764,240 C760,262 716,278 660,280 H380 C310,278 240,240 202,224'
    j = 'stroke-linecap="round"'
    now = ''.join(P(d, st='#FFE27A', w=15, extra=j + ' opacity=".4"') + P(d, st=YELLOW, w=7, extra=j) + P(d, st='#FFFDF0', w=3.4, extra='class="flow"') for d in (top, low))
    dish = P('M724,221 Q764,224 768,240 Q764,260 724,263 Z', '#DCEBF1', w=1.8) + P('M738,226 Q726,241 738,257', ORANGE, w=4) + P('M731,241 H722', w=4)
    ship = lambda extra: f'<g transform="translate({ox:.1f},{oy:.1f}) scale({k})">{extra}</g>'
    beam = P('M530,196 L672,120 V272 Z', '#4FAE77', w=0, extra='opacity=".26"') + ''.join(f'<path class="wx-beam" style="animation-delay: {i * .4}s" d="M{560 + i * 34},{182 - i * 17} Q{572 + i * 37},196 {560 + i * 34},{210 + i * 17}" stroke="{GREEN}" stroke-width="4" fill="none" stroke-linecap="round"></path>' for i in range(4))
    return (Q(0, 0, 1000, 440, 'url(#wxdusk)', 0, 0) + puffs(12, 7, (0, 20, 560, 130), 70, 130, 'wx-drift') + land + f'<g class="wx-s5">{rain}{hail}</g>' + cloud + f'<g class="wx-s5">{beam}</g>' + ship(plane())
            + f'<g class="wx-s5">{ship(dish)}{screen()}</g><g class="wx-s6">' + ship(now)
            + bolt('M862,190 L800,176 L812,204 L742,190 L752,216 L668,196 L676,214 L600,190 L604,206 L527,196') + bolt('M742,190 L716,160 L690,156 L672,134 M676,214 L650,240 L656,256 L630,280', 'wx-bolt wx-thin')
            + bolt('M120,180 L88,226 L104,232 L66,290 L84,298 L46,356 L62,362 L34,416') + skin() + '</g>')


def svg():
    o = [sky(), defs(), f'<g class="wx-wing">{wing()}</g>', f'<g class="wx-s3">{keep_off()}</g>', f'<g class="wx-s4">{gate()}</g>', f'<g class="wx-storm">{storm()}</g>']
    L = [(24, 40, 'start', 1, .4, 'drops'), (560, 412, 'middle', 1, 1.4, 'freeze'),
         (620, 30, 'middle', 2, .4, 'rough'), (704, 300, 'end', 2, 1.2, 'less'),
         (230, 76, 'middle', 3, .4, 'hot'), (790, 70, 'middle', 3, 1.2, 'boots'), (230, 340, 'middle', 3, .8, 'jet'), (850, 340, 'middle', 3, 1.6, 'prop'),
         (350, 40, 'middle', 4, .4, 'fluid'), (430, 424, 'middle', 4, 1.4, 'time'),
         (218, 330, 'start', 5, .4, 'radar'), (218, 392, 'start', 5, 1.4, 'round'),
         (390, 110, 'middle', 6, .4, 'skin'), (200, 290, 'middle', 6, 1.4, 'safe'), (560, 392, 'start', 6, 2.2, 'mesh')]
    o.append(labels('wx', L, {'jet': 'sm', 'prop': 'sm'}))
    return wrap_svg(''.join(o))


S = '.an.an-wx'
CSS = ''.join([
    step_css(S, 6),
    show_css(S, 'wx-wing', [1, 2]), show_css(S, 'wx-s1', [1]), show_css(S, 'wx-s2', [2]), show_css(S, 'wx-s3', [3]), show_css(S, 'wx-s4', [4]), show_css(S, 'wx-storm', [5, 6]), show_css(S, 'wx-s5', [5]), show_css(S, 'wx-s6', [6]),
    f'{S} .wx-drift{{animation:wx-drift 9s ease-in-out infinite alternate}}@keyframes wx-drift{{from{{transform:translateX(30px)}}to{{transform:translateX(-50px)}}}}',
    f'{S} .wx-drop{{animation:wx-drop 2.4s linear infinite}}@keyframes wx-drop{{0%{{transform:translateX(-90px);opacity:0}}15%,80%{{opacity:1}}100%{{transform:translateX(50px);opacity:0}}}}',
    f'{S} .wx-hit{{animation:wx-hit 2.4s ease-in infinite}}@keyframes wx-hit{{0%{{transform:translateX(-50px);opacity:0}}15%{{opacity:1}}75%{{transform:translateX(44px);opacity:1}}100%{{transform:translateX(50px);opacity:0}}}}',
    f'{S} .wx-ice{{opacity:0;transform-box:view-box;transform-origin:470px 248px}}{S}.r1 .wx-ice{{opacity:1}}{S}.c1 .wx-ice{{animation:wx-ice 6s ease-out both}}@keyframes wx-ice{{0%,8%{{opacity:0;transform:scale(.86)}}25%{{opacity:.8}}100%{{opacity:1;transform:none}}}}',
    f'{S} .wx-curl{{transform-box:fill-box;transform-origin:50% 50%;animation:wx-curl 1.8s linear infinite}}@keyframes wx-curl{{0%{{transform:translateX(-20px) rotate(-40deg);opacity:0}}35%,65%{{opacity:1}}100%{{transform:translateX(36px) rotate(70deg);opacity:0}}}}',
    f'{S} .wx-glow{{animation:wx-glow 2s ease-in-out infinite alternate}}@keyframes wx-glow{{from{{opacity:.6}}to{{opacity:1}}}}',
    f'{S} .wx-drip{{animation:wx-drip 2.4s ease-in infinite}}@keyframes wx-drip{{0%{{transform:translateX(-34px);opacity:0}}30%{{transform:none;opacity:1}}70%{{opacity:.8}}100%{{transform:translate(34px,4px) scale(.3);opacity:0}}}}',
    f'{S} .wx-steam{{animation:wx-steam 3s ease-out infinite}}@keyframes wx-steam{{0%{{transform:translateY(12px);opacity:0}}35%{{opacity:.9}}100%{{transform:translate(-14px,-30px);opacity:0}}}}',
    f'{S} .wx-cell{{animation:wx-cell 4.5s ease-in-out infinite}}@keyframes wx-cell{{0%,32%,92%,100%{{transform:scaleY(.3)}}46%,76%{{transform:none}}}}',
    f'{S} .wx-shard{{transform-box:fill-box;transform-origin:50% 50%;transform:translate(var(--x),var(--y)) rotate(var(--t));animation:wx-shard 4.5s ease-out infinite}}@keyframes wx-shard{{0%{{opacity:0;transform:none}}14%,36%{{opacity:1;transform:none}}72%{{opacity:1}}88%,100%{{opacity:0;transform:translate(calc(var(--x)*1.6),calc(var(--y)*1.6)) rotate(calc(var(--t)*2))}}}}',
    f'{S} .wx-snow{{animation:wx-snow 5s linear infinite}}@keyframes wx-snow{{0%{{transform:translate(14px,-40px);opacity:0}}12%,85%{{opacity:1}}100%{{transform:translate(-26px,70px);opacity:0}}}}',
    f'{S} .wx-wash{{opacity:0}}{S}.c4 .wx-wash{{animation:wx-wash 5s ease-in both}}@keyframes wx-wash{{0%,15%{{opacity:1;clip-path:inset(0 0 0 0)}}95%{{opacity:1;clip-path:inset(0 100% 0 0)}}100%{{opacity:0;clip-path:inset(0 100% 0 0)}}}}',
    f'{S} .wx-wet{{opacity:.85}}{S}.c4 .wx-wet{{animation:wx-wet 5s ease-in both}}@keyframes wx-wet{{0%,15%{{opacity:.85;clip-path:inset(-9px -9px -9px 100%)}}95%,100%{{opacity:.85;clip-path:inset(-9px)}}}}',
    f'{S} .wx-fall{{animation:wx-fall 1.4s ease-in infinite}}@keyframes wx-fall{{0%{{transform:translateY(-8px);opacity:0}}20%{{opacity:1}}100%{{transform:translateY(130px);opacity:0}}}}',
    f'{S} .wx-rain{{animation:wx-rain .9s linear infinite}}@keyframes wx-rain{{from{{transform:translate(8px,-28px);opacity:.1}}40%{{opacity:1}}to{{transform:translate(-8px,28px);opacity:.1}}}}',
    f'{S} .wx-beam{{animation:wx-beam 1.6s ease-in-out infinite}}@keyframes wx-beam{{0%,100%{{opacity:.2}}40%{{opacity:1}}}}',
    f'{S} .wx-sweep{{animation:wx-sweep 3s ease-in-out infinite alternate}}@keyframes wx-sweep{{from{{transform:rotate(-55deg)}}to{{transform:rotate(55deg)}}}}',
    # one slow, soft glow rather than a hard flash
    f'{S} .wx-thin{{stroke-opacity:.7}}{S} .wx-bolt{{animation:wx-bolt 4s ease-in-out infinite}}@keyframes wx-bolt{{0%,100%{{opacity:.55}}25%,55%{{opacity:1}}}}',
])

ENTRY = """{ id: 'weather', cls: 'an-wx', ms: 9500, words: ['icing', 'supercooled', 'de-icing-boots', 'bleed-air', 'weather-radar'], title: t('Ice, rain and lightning'), steps: [
      [t('Water colder than ice'), t('The tiny drops in a cloud can stay liquid well below 0 °C. When a wing runs into them, they freeze on its front edge in moments.')],
      [t('What ice does'), t('Ice changes the shape of the wing. Even a rough layer like sandpaper spoils the smooth flow, so the wing makes less lift and more drag, and it stalls at a higher speed.')],
      [t('Keeping it off'), t('Many jets blow hot air from the engines through the front edges of the wings. Many turboprops have rubber boots that swell and crack the ice off. Propellers, windscreens and pitot tubes are heated by electricity.')],
      [t('Clean before take-off'), t('Snow and frost are washed off with warm fluid, and a thicker fluid keeps new snow from sticking for a limited time. If it takes too long to reach the runway, the aircraft goes back for more.')],
      [t('Rain and hail'), t('Jet engines are tested with large amounts of water and hail. Storms are still best avoided: the radar in the nose shows heavy rain, and the crew flies around it.')],
      [t('Lightning'), t('An airliner is struck about once a year on average. The current runs along the outside of the metal skin and leaves again, so the people inside are safe. Carbon-fibre aircraft have a thin layer of metal in the skin to do the same. Engineers check the aircraft after landing.')]] },"""

LABELS = ("wx_drops: t('Liquid, but below 0 °C'), wx_freeze: t('They freeze on the front edge'), wx_rough: t('Rough ice breaks up the flow'), wx_less: t('Less lift'), "
          "wx_hot: t('Hot air from the engines'), wx_boots: t('Rubber boots swell'), wx_jet: t('Many jets'), wx_prop: t('Many turboprops'), "
          "wx_fluid: t('Warm fluid washes the ice off'), wx_time: t('It protects for a limited time'), wx_radar: t('The radar sees the rain'), wx_round: t('The way round'), "
          "wx_skin: t('The current stays in the skin'), wx_safe: t('Safe inside'), wx_mesh: t('Thin metal in the skin')")

TERMS = [
    ('supercooled', 'Airport and safety', 'Supercooled water', 'Water that is still liquid although it is colder than 0 °C. Small cloud drops do this often, and freeze as soon as they touch something such as a wing.', None, ['supercooled']),
    ('de-icing-boots', 'Systems', 'De-icing boots', 'Rubber strips along the front edges of the wings and tail that are blown up with air to crack off the ice. Common on turboprops.', ['turboprop', 'side', 10], ['boots']),
    ('bleed-air', 'Engines', 'Bleed air', 'Hot, squeezed air taken from the compressor of a jet engine. It is used to keep the wings free of ice and, on many aircraft, to fill the cabin.', None, ['bleed air']),
]
DEEP = r"""{
      eqs: [
        ['ΔT ≈ V^2 ÷ (2 c_p)', t('Warming at the front edge'), t('delta T is about V squared divided by 2 c p'),
          t('Where the air is brought to a stop on the wing, its energy of movement turns into heat. A real wing warms a little less than this.')],
        ['ṁ = w V E', t('Water caught'), t('m dot equals w times V times E'),
          t('For each square metre facing the wind. E is the share of the drops that hit the wing; the rest are carried round it by the air.')],
        ['V_{ice} = V_S ÷ √(1 − loss)', t('Stall speed with ice'), t('V ice equals V S divided by the square root of 1 minus the loss'),
          t('The loss is the share of the highest lift that the ice takes away. The speed goes up because less lift is left at the same speed.')]],
      sym: [['ΔT', t('Rise in temperature'), 'K'], ['V', t('Speed through the air'), 'm/s'], ['c_p', t('Heat needed to warm 1 kg of air by 1 °C: 1,005'), 'J/(kg·K)'], ['ṁ', t('Water caught every second'), 'kg/s'],
        ['w', t('Liquid water in the cloud'), 'kg/m³'], ['E', t('Share of the drops caught'), '—'], ['V_S', t('Stall speed of the clean wing'), 'm/s']],
      words: t('How much lift ice can cost: NASA’s icing course for pilots says that ice as rough as medium or coarse sandpaper can cut the highest lift by about 30% and raise the drag by about 40%. That is why pilots check for frost with their own eyes before take-off, however thin it looks.'),
      exH: t('Worked example: ice in the cruise and on approach'),
      ex: [t('In the cruise at 236 m/s the air warms by about 28 °C where it stops on the wing. At −56.5 °C outside, that is still about −29 °C: very cold, but there is hardly any liquid water so high up.'),
        t('On approach at 75 m/s it warms by only about 3 °C. In a cloud at −5 °C the front edge is still below freezing, so ice forms. Icing is mostly a problem lower down and at lower speeds.'),
        t('Take a cloud with 0.3 g of liquid water in each m³, a speed of 100 m/s and half of the drops caught: ṁ ≈ 0.015 kg/s, about 0.9 kg every minute on each square metre facing the wind.'),
        t('If ice takes away 30% of the highest lift, a stall speed of 110 kt becomes 110 ÷ √0.7 ≈ 131 kt.')],
      calc: { note: t('A simple estimate to show the idea, not a way to plan a flight.'),
        inputs: [{ k: 'c', label: t('Outside temperature'), min: -40, max: 10, step: 1, val: -5, unit: 'degC' },
          { k: 'v', label: t('Speed through the air'), min: 50, max: 250, step: 5, val: 75, unit: 'ms' },
          { k: 'l', label: t('Lift lost to ice'), min: 0, max: 40, step: 5, val: 30, unit: 'pct' },
          { k: 's', label: t('Stall speed of the clean wing'), min: 50, max: 140, step: 5, val: 110, unit: 'kt' }],
        run: (x, U) => { const d = U.P.ram(x.v), e = x.c + d, vi = U.P.iceStall(x.s, x.l / 100), C = (v) => U.nf(v, 1).replace(/^-/, '−') + ' °C', cold = e < 0;
          const rows = [[t('Warming at the front edge'), C(d)], [t('Temperature at the front edge'), C(e)], [t('Stall speed with ice'), U.nf(vi) + ' kt'], [t('Higher by'), U.pct(vi / x.s - 1)]];
          return { rows, warn: cold, say: cold ? t('Below freezing at the front edge: in a cloud, ice can form.') : t('Above freezing at the front edge, so ice should not form there.') }; } },
      src: [[t('NASA Glenn Research Center: Ground & In-Flight Icing (J. F. Van Zante)'), 'https://ntrs.nasa.gov/citations/20190002837', t('a course for pilots; the sandpaper figures')],
        [t('FAA AC 91-74B: Pilot Guide: Flight in Icing Conditions'), 'https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_91-74B.pdf', t('how ice forms and how aircraft deal with it')],
        [t('Scientific American: What happens when lightning strikes an airplane?'), 'https://www.scientificamerican.com/article/what-happens-when-lightni/', t('how often it happens and where the current goes')]] }"""

QUIZ = r"""[
  [t('How can cloud drops freeze on a wing in an instant?'), t('They are already colder than 0 °C but still liquid.'),
   [t('The wing is cooled on purpose.'), t('The engines freeze them.'), t('They are small hailstones.')],
   t('Very small drops can stay liquid well below freezing until they touch something.'), 1],
  [t('Why is even a thin, rough layer of ice dangerous?'), t('It spoils the airflow, so the wing loses lift.'),
   [t('Only because it is heavy.'), t('It makes the aircraft too fast.'), t('It is not dangerous.')],
   t('Ice as rough as sandpaper can take away almost a third of the highest lift.'), 2],
  [t('How do rubber boots remove ice?'), t('They swell with air and crack it off.'),
   [t('They melt it with hot oil.'), t('They scrape it off.'), t('They paint over it.')],
   t('The broken ice is then carried away by the wind.'), 3],
  [t('Lightning strikes an airliner. Where does the current go?'), t('Along the outside skin and off again.'),
   [t('Through the cabin.'), t('Into the fuel.'), t('Into the batteries.')],
   t('The skin conducts well, so the current has no reason to go inside.'), 6],
  [t('Why might an aircraft be de-iced twice before one flight?'), t('The fluid protects for a limited time only.'),
   [t('To earn more money.'), t('To wash the windows.'), t('To make it heavier.')],
   t('In falling snow the fluid is used up, and take-off must be made with clean wings.'), 4]]"""

if __name__ == '__main__':
    install('weather', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
