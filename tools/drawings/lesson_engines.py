"""How it works: inside a jet engine (an-engines). A two-shaft turbofan cut open along its axis, drawn as a half section:
the casings and the combustion chamber are cut, the turning parts are whole. The camera moves in on each stage: the
whole engine (step 1), the compressor (2), the combustion chamber (3), the turbine and the shafts (4), the bypass (5),
and last the same core turning a propeller through a gearbox (6).

The turning blades are seen from the side: a blade at angle a round the shaft stands cos(a) times its length above the
axis, so each blade slides from the top (1) to the bottom (-1) and starts again. Blades of all the rows on one shaft
that stand at the same angle are one path, which keeps the number of moving things small.

    python3 tools/drawings/lesson_engines.py
"""
import math

from lessonkit import N, NAC, SURF, FIN, SKIN, BLUE, ORANGE, RED, YELLOW, RUST, GREEN, AIR, sky, labels, force, step_css, k_css, show_css, wrap_svg, install

Y = 220     # the height of the axis
K = .78     # the core is drawn this much smaller than the tables below
core = lambda pts: [(x, r * K) for x, r in pts]
INNER = core([(285, 62), (360, 60), (386, 50), (540, 71), (552, 68), (566, 56), (626, 56), (648, 70), (690, 72), (790, 66), (850, 44), (890, 12), (902, 0)])
OUTER = core([(285, 100), (360, 94), (386, 84), (540, 83), (552, 86), (566, 104), (626, 104), (648, 94), (690, 97), (790, 122), (852, 106)])
COWL = core([(285, 101), (330, 122), (480, 135), (640, 136), (780, 138), (852, 110)])
NIN = [(88, 171), (112, 160), (150, 156), (205, 164), (250, 165), (400, 169), (540, 163), (612, 150)]
NOUT = [(88, 173), (104, 184), (140, 193), (220, 199), (400, 195), (520, 178), (612, 152)]
HOT = [552, 566, 600, 626, 648, 690, 740, 790, 820, 850]
LPS, HPS = ORANGE, '#3E9C74'            # the colours of the inner and the outer shaft
CUT, DARK, STEEL = '#C3CDD4', '#33495A', '#8FA1AD'
WARM = '#C98B5E'


def at(pts, x):
    """The radius on a polyline at x."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


def curve(pts, start='M'):
    """A smooth line through (x, y) points."""
    o = [f'{start}{pts[0][0]:.1f},{pts[0][1]:.1f}']
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        h = (c[0] - b[0]) / 3
        s = lambda p, q: (q[1] - p[1]) / (q[0] - p[0]) if q[0] != p[0] else 0
        o.append(f'C{b[0] + h:.1f},{b[1] + h * s(a, c):.1f} {c[0] - h:.1f},{c[1] - h * s(b, d):.1f} {c[0]:.1f},{c[1]:.1f}')
    return ' '.join(o)


def up(pts, side=1):
    return [(x, Y - side * r) for x, r in pts]


def solid(pts):
    """A round body: its outline above and below the axis."""
    return curve(up(pts)) + ' ' + curve(list(reversed(up(pts, -1))), 'L') + ' Z'


def shell(a, b):
    """The cut face of a casing between two radius tables, above and below the axis."""
    return ' '.join(curve(up(a, s)) + ' ' + curve(list(reversed(up(b, s))), 'L') + ' Z' for s in (1, -1))


def P(d, fill, sw=.9, extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{N}" stroke-width="{sw}" stroke-linejoin="round"{extra}></path>'


def quad(x, w, r0, r1, side=1, lean=1.5):
    return f'M{x:.1f},{Y - side * r0:.1f} L{x + w * .75:.1f},{Y - side * r0:.1f} L{x + w + lean:.1f},{Y - side * r1:.1f} L{x + lean:.1f},{Y - side * r1:.1f} Z'


# the rows of blades: (x, width)
BOOST = [(294, 9), (316, 9), (338, 8)]
HPC = [(390 + 18.4 * i, 8.4 - .35 * i) for i in range(8)]
HPT = [(661, 11)]
LPT = [(699, 10), (722, 10), (745, 11), (769, 11)]
row = lambda rows, gap=1.2: ' '.join(quad(x, w, at(INNER, x + w / 2) - .5, at(OUTER, x + w / 2) - gap) for x, w in rows)


def turning(d, n, t, fill, cls, stroke=N, sw=.6):
    """n blades on the near side of the shaft, each going from the top to the bottom in t seconds."""
    o = []
    for i in range(n):
        f = (i + .5) / n
        o.append(f'<path class="en-bl" style="transform: scaleY({math.cos(f * math.pi):.3f}); animation-duration: {t}s; animation-delay: {-f * t:.2f}s" d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"></path>')
    return f'<g class="{cls}">{"".join(o)}</g>'


def far(rows):
    """The blades on the far side: a darker band behind the drum."""
    return '<path d="' + ' '.join(f'M{x + 1:.1f},{Y - at(OUTER, x) + 1:.1f} h{w:.1f} V{Y + at(OUTER, x) - 1:.1f} h{-w:.1f} Z' for x, w in rows) + '" fill="#4C6070" fill-opacity=".55"></path>'


def stators(xs, w, fill):
    return ''.join(P(quad(x, w, at(INNER, x) + 1.4, at(OUTER, x) + 1, s, -1.5), fill, .6) for x in xs for s in (1, -1))


def stream(f, xs, color, cls, w=3, extra=''):
    """Beads of air through the core at the fraction f between its inner and outer wall, above and below."""
    r = lambda x: at(INNER, x) + f * (at(OUTER, x) - at(INNER, x))
    return ''.join(f'<path class="en-bead {cls}" d="{curve(up([(x, r(x)) for x in xs], s))}" stroke="{color}" stroke-width="{w}" fill="none"{extra}></path>' for s in (1, -1))


def line(pts, color, cls, w=3):
    return ''.join(f'<path class="en-bead {cls}" d="{curve(up(pts, s))}" stroke="{color}" stroke-width="{w}" fill="none"></path>' for s in (1, -1))


def chamber():
    """The combustion chamber, cut: liner with holes, fuel nozzle, spray, flame and the cooling air round it."""
    o = []
    for s in (1, -1):
        y = lambda r: f'{Y - s * r:.1f}'
        liner = lambda r, xs: ''.join(f'<path d="M{a},{y(r)} H{b}" stroke="{N}" stroke-width="2.3"></path><path d="M{a + .3},{y(r)} H{b - .3}" stroke="{WARM}" stroke-width="1.2"></path>' for a, b in xs)
        holes = [(572, 588), (591, 606), (609, 624)]
        o += [f'<path d="M572,{y(72)} Q566,{y(62.5)} 572,{y(53)}" stroke="{N}" stroke-width="2.3" fill="none"></path>', liner(72, holes), liner(53, holes),
              f'<path d="M627,{y(72)} L647,{y(73)} M627,{y(53)} L647,{y(55)}" stroke="{N}" stroke-width="2.3"></path><path d="M627.4,{y(72)} L646.6,{y(73)} M627.4,{y(53)} L646.6,{y(55)}" stroke="{WARM}" stroke-width="1.2"></path>',
              '<g class="k3">',
              f'<g class="en-fire" style="transform-origin: 574px {y(62.5)}px"><path d="M575,{y(62.5)} C580,{y(71)} 592,{y(71.5)} 606,{y(70)} C624,{y(69)} 640,{y(67)} 652,{y(63.5)} C640,{y(59)} 624,{y(56)} 606,{y(55)} C592,{y(53.6)} 580,{y(54)} 575,{y(62.5)} Z" fill="{RUST}" fill-opacity=".85"></path></g>',
              f'<g class="en-fire en-f2" style="transform-origin: 574px {y(62.5)}px"><path d="M576,{y(62.5)} C582,{y(69)} 592,{y(69)} 602,{y(67.5)} C614,{y(66.5)} 624,{y(65)} 632,{y(62.5)} C624,{y(60)} 614,{y(58.5)} 602,{y(57.5)} C592,{y(56)} 582,{y(56)} 576,{y(62.5)} Z" fill="{ORANGE}"></path></g>',
              f'<g class="en-fire en-f3" style="transform-origin: 574px {y(62.5)}px"><path d="M578,{y(62.5)} C583,{y(66.5)} 590,{y(66.5)} 597,{y(65.5)} C604,{y(64.6)} 610,{y(63.6)} 614,{y(62.5)} C610,{y(61.4)} 604,{y(60.4)} 597,{y(59.5)} C590,{y(58.5)} 583,{y(58.5)} 578,{y(62.5)} Z" fill="#F7D774"></path></g>',
              ''.join(f'<circle class="en-drop" style="--dy: {-s * d}px; animation-delay: {-i * .11:.2f}s" cx="574" cy="{y(62.5)}" r=".8" fill="#6B3E14"></circle>' for i, d in enumerate((5, -4, 2, -6, 0, 6, -2))),
              ''.join(f'<path class="en-cool" d="M548,{y(62.5)} C556,{y(62.5)} 558,{y(a)} 566,{y(b)} H{h} L{h + 4},{y(c)}" stroke="{BLUE}" stroke-width="1.7" fill="none"></path>' for h in (589.5, 607.5) for a, b, c in ((74, 77, 66), (51, 48.5, 58)))
              + ''.join(f'<path class="en-cool" d="M548,{y(62.5)} C556,{y(62.5)} 558,{y(a)} 566,{y(b)} H624 L645,{y(c)}" stroke="{BLUE}" stroke-width="1.7" fill="none"></path>' for a, b, c in ((75, 78.5, 75.5), (50, 46.8, 52))) + '</g>',
              # the fuel nozzle hangs through the casing
              f'<path d="M559,{y(98)} H565 V{y(66)} H573 V{y(59)} H563 Q559,{y(59)} 559,{y(63)} Z" fill="{SURF}" stroke="{N}" stroke-width=".9"></path><path d="M555,{y(89)} H569 V{y(85)} H555 Z" fill="{STEEL}" stroke="{N}" stroke-width=".7"></path>',
              f'<path class="en-fuel k3" d="M562,{y(98)} V{y(62.5)} H573" stroke="{YELLOW}" stroke-width="1.6" fill="none"></path>']
    return ''.join(o)


def shafts():
    o = [f'<path d="M382,{Y - 13} H672 V{Y - 8.5} H382 Z M382,{Y + 13} H672 V{Y + 8.5} H382 Z" fill="{HPS}" stroke="{N}" stroke-width=".8"></path>',
         f'<path d="M236,{Y - 6} H786 V{Y + 6} H236 Z" fill="{LPS}" stroke="{N}" stroke-width=".8"></path>']
    disc = lambda x, w, r: ''.join(f'<path d="M{x + w * .3:.1f},{Y - s * r:.1f} L{x + w * .38:.1f},{Y - s * (at(INNER, x) - 4):.1f} H{x:.1f} V{Y - s * at(INNER, x):.1f} H{x + w:.1f} V{Y - s * (at(INNER, x) - 4):.1f} H{x + w * .62:.1f} L{x + w * .7:.1f},{Y - s * r:.1f} Z" fill="{CUT}" stroke="{N}" stroke-width=".6"></path>' for s in (1, -1))
    o += [disc(x, w, 13) for x, w in HPC + HPT] + [disc(x, w, 6) for x, w in BOOST + LPT]
    o.append(f'<g class="en-pow"><path class="en-power" d="M786,{Y} H236" stroke="#FBE3C2" stroke-width="3.4" fill="none"></path><path class="en-power" d="M672,{Y - 10.7} H386 M672,{Y + 10.7} H386" stroke="#D3F0DF" stroke-width="2.4" fill="none"></path></g>')
    return ''.join(o)


def fan():
    blade = f'M208,{Y - 46} L238,{Y - 46} C244,{Y - 90} 250,{Y - 130} 252,{Y - 161} L216,{Y - 163} C206,{Y - 130} 202,{Y - 90} 208,{Y - 46} Z'
    return (f'<path d="M210,{Y - 160} H250 V{Y + 160} H210 Z" fill="#4C6070" fill-opacity=".5"></path>'
            + f'<path d="M206,{Y - 47} H256 L284,{Y - 48} V{Y + 48} L256,{Y + 47} H206 Z" fill="url(#enmet)" stroke="{N}" stroke-width=".9"></path>'
            + turning(blade, 11, 2.6, 'url(#enfan)', 'en-fanb', N, .9)
            + f'<path d="M206,{Y - 47} C176,{Y - 40} 156,{Y - 20} 150,{Y} C156,{Y + 20} 176,{Y + 40} 206,{Y + 47} Z" fill="url(#enmet)" stroke="{N}" stroke-width="1.2"></path>'
            f'<path class="en-bl" style="transform: scaleY(.4); animation-duration: 2.4s" d="M168,{Y - 25} C178,{Y - 34} 190,{Y - 38} 200,{Y - 42} L200,{Y - 34} C190,{Y - 30} 180,{Y - 27} 168,{Y - 25} Z" fill="#FFFFFF"></path>')


def prop():
    blade = f'M182,{Y - 30} C178,{Y - 80} 180,{Y - 150} 186,{Y - 196} C190,{Y - 204} 200,{Y - 204} 203,{Y - 196} C208,{Y - 150} 206,{Y - 80} 202,{Y - 30} Z'
    # six blades, a full turn: down on the near side, up again on the far side
    o = [f'<path class="en-pbl" style="transform: scaleY({math.cos(i * math.pi / 3 + .3):.3f}); animation-delay: {-(i / 3 + .1) * 1.1:.2f}s" d="{blade}" fill="{FIN if i % 2 else '#2C5068'}" stroke="#0B1B28" stroke-width="1"></path>' for i in range(6)]
    gear = lambda x, w, r0, r1, t, c: ''.join(f'<path d="M{x},{Y - s * r0} H{x + w} V{Y - s * r1} H{x} Z" fill="{c}" stroke="{N}" stroke-width=".9"></path><path class="en-teeth" style="animation-duration: {t}s" d="M{x + w / 2},{Y - s * r0} V{Y - s * r1}" stroke="{N}" stroke-width="{w - 1.6}" stroke-opacity=".5"></path>' for s in (1, -1))
    return ('<g>' + ''.join(o) + f'</g><path d="M148,{Y} C152,{Y - 22} 172,{Y - 34} 212,{Y - 36} V{Y + 36} C172,{Y + 34} 152,{Y + 22} 148,{Y} Z" fill="url(#enmet)" stroke="{N}" stroke-width="1.2"></path>'
            f'<path d="M216,{Y - 40} H272 Q280,{Y - 40} 280,{Y - 32} V{Y + 32} Q280,{Y + 40} 272,{Y + 40} H216 Z" fill="#E9EDF0" stroke="{N}" stroke-width="1.4"></path>'
            f'<path d="M212,{Y - 5} H240 V{Y - 34} H246 V{Y + 34} H240 V{Y + 5} H212 Z" fill="{SURF}" stroke="{N}" stroke-width=".9"></path><path d="M252,{Y - 5} H300 V{Y + 5} H252 Z" fill="{LPS}" stroke="{N}" stroke-width=".9"></path>'
            + gear(246, 18, 28, 35, 1.2, STEEL) + gear(248, 14, 11, 27, .5, '#B7C3CB') + gear(246, 18, 0, 10, .3, LPS))


def svg():
    g = lambda i, stops, v=True, a=0, b=440: (f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" ' + (f'x1="0" y1="{a}" x2="0" y2="{b}"' if v else f'x1="{a}" y1="0" x2="{b}" y2="0"') + '>'
                                              + ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{p[0]}"' if p else '') + '></stop>' for o, c, *p in stops) + '</linearGradient>')
    defs = '<defs>' + ''.join([
        g('enhot', [(0, BLUE), (.38, '#7A7FA8'), (.55, ORANGE), (.62, RED), (.85, ORANGE), (1, '#E9A26B')], False, 270, 1000),
        g('enmet', [(0, '#6F828F'), (.3, '#F4F6F7'), (.55, '#C5CFD6'), (1, '#5B6E7B')], True, Y - 56, Y + 56),
        g('enfan', [(0, '#DCE3E7'), (1, '#8396A2')], False, 204, 252),
        g('enwall', [(0, '#5F7382'), (.35, '#AEBCC5'), (.6, '#9FB0BA'), (1, '#526674')], True, Y - 96, Y + 96),
        g('enduct', [(0, '#6E8391'), (.35, '#C6D1D8'), (.6, '#B9C6CE'), (1, '#64798A')], True, Y - 168, Y + 168),
        g('enshade', [(0, '#0B2233', .5), (.3, '#0B2233', 0), (.62, '#0B2233', 0), (1, '#0B2233', .55)], True, Y - 92, Y + 92),
        g('enheat', [(0, RED, 0), (.25, RED, .5), (.6, ORANGE, .42), (1, ORANGE, .1)], False, 560, 860),
        g('enpress', [(0, BLUE), (1, ORANGE)], False, 245, 715)]) + '</defs>'
    grow = [100, 118, 134, 150]
    o = [sky(), defs, '<g class="en-cam">',
         # air outside
         '<g class="en-tf">',
         ''.join(line([(-60, r * 1.12), (60, r * 1.02), (150, r * .98), (206, r)], BLUE, 'k1 en-slow', 3.4) for r in (30, 62, 92, 122, 150)),
         P(solid(NIN), 'url(#enduct)', 0), '</g>',
         '<g class="en-tp">' + ''.join(f'<path class="en-bead" d="M-60,{y} H1060" stroke="{BLUE}" stroke-width="3.4" fill="none"></path>' for y in (32, 66, 100, 340, 374, 408)) + '</g>',
         # the core: its hollow cowl, the gas path, the turning parts
         P(solid(COWL), DARK), P(solid(OUTER), 'url(#enwall)', 0),
         f'<path class="k3" d="{shell([(x, at(INNER, x)) for x in HOT], [(x, at(OUTER, x)) for x in HOT])}" fill="url(#enheat)"></path>',
         far(BOOST + HPC + HPT + LPT), shafts(),
         P(solid([(x, r) for x, r in INNER if x >= 790]), 'url(#enmet)'),
         f'<g class="en-drum">{P(solid([(x, r) for x, r in INNER if x <= 790]), "url(#enmet)")}<path d="' + ' '.join(f'M{x},{Y - at(INNER, x):.1f} V{Y + at(INNER, x):.1f}' for x in (372, 552, 566, 626, 648, 690)) + f'" stroke="{N}" stroke-width=".7" stroke-opacity=".6"></path></g>',
         turning(row(BOOST), 15, 2.6, '#DCE3E7', 'en-row'), turning(row(HPC), 16, 1.7, '#D3DCE1', 'en-row'), turning(row(HPT), 16, 1.7, WARM, 'en-row'), turning(row(LPT), 15, 2.6, '#D6A684', 'en-row'),
         f'<path class="en-shd" d="{solid([(x, r) for x, r in OUTER if x <= 792])}" fill="url(#enshade)"></path>',
         stators([307, 329, 351], 6, '#F3F1EA'), stators([401 + 18.4 * i for i in range(8)], 5, '#F3F1EA'), stators([650, 687, 712, 735, 759], 7, '#E7C7AE'),
         '<g class="k2">' + ''.join(stream(f, [262, 285, 320, 360, 386, 440, 490, 546], 'url(#enhot)', '') for f in (.22, .5, .78)) + '</g>',
         chamber(),
         '<g class="k4">' + ''.join(stream(f, [646, 670, 690, 740, 790, 850], 'url(#enhot)', 'en-fast', 3.4) for f in (.25, .75))
         + ''.join(line([(850, a), (900, b), (1060, b * 1.12)], 'url(#enhot)', 'en-fast', 3.6) for a, b in ((44, 24), (58, 44), (74, 66))) + '</g>',
         # the cut casings, with pipes in the hollow between casing and cowl
         P(shell(OUTER, [(x, r + 5) for x, r in OUTER]), CUT), P(shell([(x, r - 3.5) if x > 290 else (x, r) for x, r in COWL], COWL), CUT),
         ''.join(f'<path d="{curve(up([(400, at(COWL, 400) - 9), (470, at(COWL, 470) - 10), (540, at(COWL, 540) - 10), (557, 98)], s))}" stroke="{STEEL}" stroke-width="3" fill="none"></path><path d="{curve(up([(585, 92), (680, 90), (740, 98)], s))}" stroke="#B08C5A" stroke-width="2.4" fill="none"></path>' for s in (1, -1)),
         # turbofan only: guide vanes, bypass air, nacelle, fan
         '<g class="en-tf">',
         ''.join(P(f'M302,{Y - s * at(COWL, 302):.1f} L320,{Y - s * at(COWL, 320):.1f} L330,{Y - s * 167} L312,{Y - s * 166} Z', '#E3E8EB') for s in (1, -1)),
         '<g class="k5">' + ''.join(line([(258, 60 + 27 * i + 14), (330, r), (480, r + 2), (612, r - 2), (760, r + 1), (1060, r + 8)], BLUE, '', 4.6) for i, r in enumerate((112, 126, 140, 154))) + '</g>',
         P(shell(NIN, NOUT), CUT, 1.2), ''.join(f'<path d="{curve(up([(116, 174), (220, 181), (400, 182), (540, 171)], s))}" stroke="{STEEL}" stroke-width="5" fill="none" stroke-dasharray="9 3"></path>' for s in (1, -1)),
         fan(), '</g>',
         '<g class="en-tp">' + P(shell([(236, 84), (330, 109), (480, 114), (780, 115), (846, 92)], [(236, 86), (330, 114), (480, 119), (780, 120), (850, 92)]), NAC, 1.2)
         + line([(100, 74), (200, 64), (262, 62), (290, 62)], BLUE, '', 3) + prop() + '</g>',
         '</g>',
         # on the screen, not in the engine
         f'<g class="en-s1"><path d="M250,36 V78 M592,36 V160 M440,422 V286 M712,422 V312" stroke="{N}" stroke-width="1.5"></path></g>',
         f'<g class="en-s2"><path d="M506,30 L532,66 M574,30 L560,66" stroke="{N}" stroke-width="1.6"></path><rect x="24" y="352" width="952" height="80" rx="12" fill="{SKIN}" stroke="{N}" stroke-width="1.6"></rect>'
         f'<path d="M245,424 ' + ' '.join(f'L{245 + 470 * i / 20:.0f},{422 - 58 * (40 ** (i / 20) - 1) / 39:.1f}' for i in range(21)) + f' V424 Z" fill="url(#enpress)"></path><path d="M225,424 H740" stroke="{N}" stroke-width="2"></path></g>',
         f'<g class="en-s3"><path d="M288,92 H322" stroke="{N}" stroke-width="1.6"></path><path d="M500,322 V226 M330,388 L382,282" stroke="{N}" stroke-width="1.6"></path></g>',
         f'<g class="en-s4"><path d="M760,48 V88" stroke="{N}" stroke-width="1.6"></path><path d="M240,384 V218" stroke="{LPS}" stroke-width="3"></path><path d="M470,410 V232" stroke="{HPS}" stroke-width="3"></path>'
         f'<circle cx="918" cy="346" r="64" fill="#F3E3D3" stroke="{N}" stroke-width="3"></circle><path d="M893,390 C884,356 886,326 900,300 C920,300 934,310 942,328 C948,350 946,374 940,390 Z" fill="{WARM}" stroke="{N}" stroke-width="2.4"></path><path d="M882,390 H952 V400 H882 Z" fill="{STEEL}" stroke="{N}" stroke-width="2"></path>'
         + ''.join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{N}"></circle><path class="en-film" style="animation-delay: {-i * .13:.2f}s" d="M{x + 3},{y} q10,-3 22,0" stroke="{BLUE}" stroke-width="3" fill="none" stroke-linecap="round"></path>' for i, (x, y) in enumerate((x, y) for y in (318, 334, 350, 366, 382) for x in (900, 918))) + '</g>',
         f'<g class="en-s5"><rect x="640" y="12" width="346" height="66" rx="12" fill="{SKIN}" stroke="{N}" stroke-width="1.6"></rect>' + ''.join(f'<circle cx="{664 + 28 * i}" cy="34" r="10" fill="{BLUE}"></circle>' for i in range(10)) + f'<circle cx="958" cy="34" r="10" fill="{RED}"></circle>'
         + force(975, 372, 690, 372, GREEN) + force(975, 420, 905, 420, GREEN) + '</g>',
         f'<g class="en-s6"><path d="M285,58 V196 M712,398 V312" stroke="{N}" stroke-width="1.5"></path></g>']
    L = [(250, 28, 'middle', 1, .5, 'fan'), (440, 437, 'middle', 1, 1.2, 'comp'), (592, 28, 'middle', 1, 1.9, 'comb'), (712, 437, 'middle', 1, 2.6, 'turb'),
         (510, 24, 'end', 2, .8, 'rotor'), (570, 24, 'start', 2, 1.6, 'stator'), (40, 398, 'start', 2, 2.4, 'press'), (752, 378, 'start', 2, 3, 'p40'), (752, 408, 'start', 2, 3.6, 'warmer'),
         (282, 98, 'end', 3, .8, 'fuel'), (480, 342, 'middle', 3, 1.6, 'temp'), (330, 408, 'middle', 3, 2.4, 'cool'), (985, 342, 'end', 3, 3.2, 'toturb'),
         (760, 40, 'middle', 4, .8, 'turb'), (990, 152, 'end', 4, 1.4, 'jet'), (30, 404, 'start', 4, 2.2, 'inner'), (300, 430, 'start', 4, 3, 'outer'), (990, 432, 'end', 4, 3.8, 'holes'),
         (440, 108, 'middle', 5, .6, 'bypl'), (813, 66, 'middle', 5, 1.6, 'ratio'), (975, 354, 'end', 5, 2.6, 'tbyp'), (892, 426, 'end', 5, 3.2, 'tcore'),
         (600, 28, 'middle', 6, .6, 'tp'), (216, 437, 'middle', 6, 1.4, 'prop'), (296, 56, 'start', 6, 2, 'gear'), (712, 420, 'middle', 6, 2.6, 'turb')]
    o.append(labels('en', L))
    return wrap_svg(''.join(o))


S = '.an.an-engines'
cam = lambda s, cx, sy: f'translate({500 - s * cx:.1f}px,{sy - s * Y:.1f}px) scale({s})'     # cx in the middle of the screen, the axis at sy
CAMS = {1: cam(.92, 500, 232), 2: cam(1.9, 430, 200), 3: cam(4.2, 600, 480), 4: cam(1.4, 547, 215), 5: cam(.92, 500, 232), 6: cam(.92, 500, 232)}
CSS = ''.join([
    step_css(S, 6), k_css(S, 6, 6), ''.join(show_css(S, f'en-s{k}', [k]) for k in range(1, 7)),
    f'{S} .en-cam{{transform:{CAMS[1]};transition:transform 1.5s ease-in-out}}' + ''.join(f'{S}.c{k} .en-cam{{transform:{v}}}' for k, v in CAMS.items()),
    f'{S} .en-bl,{S} .en-pbl{{transform-box:view-box;transform-origin:0 {Y}px;animation:en-turn 2s cubic-bezier(.364,0,.636,1) infinite}}{S} .en-pbl{{animation-duration:1.1s;animation-direction:alternate}}@keyframes en-turn{{from{{transform:scaleY(1)}}to{{transform:scaleY(-1)}}}}',
    f'{S} .en-bead{{stroke-linecap:round;stroke-dasharray:0 13;animation:en-bead .5s linear infinite}}{S} .en-slow{{animation-duration:.7s}}{S} .en-fast{{animation-duration:.22s}}@keyframes en-bead{{to{{stroke-dashoffset:-13}}}}',
    f'{S} .en-cool,{S} .en-fuel{{stroke-linecap:round;stroke-dasharray:0 5;animation:en-cool .45s linear infinite}}@keyframes en-cool{{to{{stroke-dashoffset:-5}}}}{S}.c3 .en-fuel{{animation:en-cool .45s linear infinite}}',
    f'{S} .en-fire{{transform-box:view-box;animation:en-fire .42s ease-in-out infinite alternate}}{S} .en-f2{{animation-duration:.31s}}{S} .en-f3{{animation-duration:.23s}}@keyframes en-fire{{from{{transform:scale(.93,.9)}}to{{transform:scale(1.05,1.06)}}}}',
    f'{S} .en-drop{{animation:en-drop .8s linear infinite}}@keyframes en-drop{{from{{transform:none;opacity:1}}to{{transform:translate(17px,var(--dy));opacity:0}}}}',
    f'{S} .en-drum,{S} .en-row,{S} .en-shd{{transition:opacity .9s}}{S}.c4 .en-drum,{S}.c6 .en-drum{{opacity:.14}}{S}.c4 .en-row,{S}.c6 .en-row{{opacity:.42}}{S}.c4 .en-shd,{S}.c6 .en-shd{{opacity:.3}}',
    f'{S} .en-pow{{opacity:0;transition:opacity .9s}}{S}.c4 .en-pow,{S}.c6 .en-pow{{opacity:1}}{S} .en-power{{stroke-dasharray:9 15;animation:en-power .6s linear infinite}}@keyframes en-power{{to{{stroke-dashoffset:-24}}}}',
    f'{S} .en-teeth{{stroke-dasharray:2 2;animation:en-teeth 1s linear infinite}}@keyframes en-teeth{{to{{stroke-dashoffset:-4}}}}',
    f'{S} .en-film{{animation:en-film .9s ease-out infinite}}@keyframes en-film{{from{{transform:none;opacity:.95}}to{{transform:translateX(12px);opacity:.1}}}}',
    f'{S} .en-tf,{S} .en-tp{{transition:opacity 1s,visibility 1s}}{S} .en-tp{{opacity:0;visibility:hidden}}{S}.r6 .en-tp{{opacity:1;visibility:visible}}{S}.r6 .en-tf{{opacity:0;visibility:hidden}}',
])

ENTRY = """{ id: 'engines', cls: 'an-engines', ms: 10000, words: ['turbofan', 'bypass', 'thrust', 'turboprop', 'nacelle'], title: t('Inside a jet engine'), steps: [
      [t('Suck'), t('A jet engine works in four strokes: suck, squeeze, bang, blow. First the big fan at the front draws in a huge amount of air, more than a tonne every second on a large engine at take-off.')],
      [t('Squeeze'), t('Behind the fan, a small part of the air goes into the core. Rows of spinning blades push it on, and rows of fixed blades between them straighten it. Together they squeeze it to around 40 times its pressure, and that makes it hot too.')],
      [t('Bang'), t('In the combustion chamber, nozzles spray fuel into the squeezed air. It burns without stopping, at around 1,500 °C. Cooler air flows round the chamber and in through small holes, so that the metal survives.')],
      [t('Blow'), t('The hot gas rushes out through the turbine and spins it. Two shafts, one inside the other, carry that power forward to the compressor and the fan, so the engine keeps itself turning. The gas leaves as a fast, hot jet.')],
      [t('The bypass'), t('Most of the air the fan moves never enters the core: it flows around it through the bypass duct, up to ten times as much as goes through the core. This cooler, slower air makes most of the thrust, and it is quieter and saves fuel.')],
      [t('The turboprop'), t('A turboprop has the same kind of core, but its turbine turns a propeller instead of a fan, through a gearbox that slows it down. Propellers work very well at the lower speeds and heights of short regional flights.')]] },"""

LABELS = ("en_fan: t('Fan'), en_comp: t('Compressor'), en_comb: t('Combustion chamber'), en_turb: t('Turbine'), en_jet: t('Hot jet'), "
          "en_rotor: t('Spinning blades'), en_stator: t('Fixed blades'), en_press: t('Air pressure'), en_p40: t('About 40 times'), en_warmer: t('And much hotter'), "
          "en_fuel: t('Fuel nozzle'), en_temp: t('Burning fuel: around 1,500 °C'), en_cool: t('Cooler air protects the metal'), en_toturb: t('To the turbine'), "
          "en_inner: t('Inner shaft: turns the fan'), en_outer: t('Outer shaft: turns the compressor'), en_holes: t('Cooling holes'), "
          "en_bypl: t('Bypass air'), en_ratio: t('10 round, 1 through'), en_tbyp: t('Thrust from the bypass air'), en_tcore: t('From the core'), "
          "en_tp: t('Turboprop: the turbine turns a propeller'), en_prop: t('Propeller'), en_gear: t('Gearbox')")
DEEP = r"""{
      eqs: [
        ['F = ṁ (V_{e} − V_{0})', t('The thrust equation'), t('F equals m dot times V e minus V 0'),
          t('The engine takes in a mass of air every second and throws it out faster than it came in. The thrust is that mass flow times the gain in speed. The small mass of the fuel itself is left out here.')],
        ['η_{p} = 2 ÷ (1 + V_{e} ÷ V_{0})', t('Propulsive efficiency'), t('eta p equals 2 divided by 1 plus V e over V 0'),
          t('The share of the jet’s energy that pushes the aircraft along. It is highest when the exhaust is only a little faster than the aircraft.')],
        ['P_{lost} = ½ ṁ (V_{e} − V_{0})^2', t('Power left behind in the jet'), t('P lost equals one half m dot times V e minus V 0 squared'),
          t('Each second the engine leaves moving air behind it, and that energy is lost. A fast, narrow jet wastes far more than a big, slow one for the same thrust.')],
        ['BPR = ṁ_{bypass} ÷ ṁ_{core}', t('Bypass ratio'), t('B P R equals m dot bypass divided by m dot core'),
          t('How much air flows round the core for each kilogram that goes through it. Early turbofans had about 1; the newest narrow-body engines have about 11 or 12.')]],
      sym: [['F', t('Thrust'), 'N'], ['ṁ', t('Mass of air through the engine each second'), 'kg/s'], ['V_{e}', t('Exhaust speed'), 'm/s'], ['V_{0}', t('Flight speed'), 'm/s'],
        ['η_{p}', t('Propulsive efficiency'), '–'], ['P_{lost}', t('Power left behind in the jet'), 'W'], ['BPR', t('Bypass ratio'), '–']],
      exH: t('Worked example: the same thrust, two ways'),
      ex: [t('In cruise the airliner from the lift lesson needs thrust equal to its drag: 687 kN ÷ 17 ≈ 40 kN, so about 20 kN for each of its two engines. It flies at V_{0} = 250 m/s.'),
        t('An old turbojet blows its exhaust out at about 600 m/s. Each kg/s of air gives 600 − 250 = 350 N, so it needs ṁ ≈ 57 kg/s. η_{p} = 2 ÷ (1 + 600 ÷ 250) ≈ 0.59, and about 3.5 MW is left behind in the jet.'),
        t('A high-bypass turbofan moves much more air, more slowly: about 320 m/s on average. Each kg/s gives only 70 N, so it needs ṁ ≈ 286 kg/s, five times as much. η_{p} = 2 ÷ (1 + 320 ÷ 250) ≈ 0.88, and only about 0.7 MW is wasted.'),
        t('Both do the same useful work, F × V_{0} = 5 MW. The turbofan burns much less fuel for it, which is why fans have grown bigger with every new engine.'),
        t('600 and 320 m/s are round, typical values. A turbofan has two streams, the hot core and the cool bypass air; here they are averaged into one.')],
      calc: { note: t('Change the speeds and the thrust. The values start at the turbofan in the worked example.'),
        inputs: [{ k: 'v0', label: t('Flight speed'), min: 0, max: 300, step: 5, val: 250, unit: 'ms' },
          { k: 've', label: t('Exhaust speed'), min: 100, max: 1000, step: 10, val: 320, unit: 'ms' },
          { k: 'f', label: t('Thrust needed'), min: 1, max: 150, step: 1, val: 20, unit: 'kN' }],
        run: (x, U) => { const dv = x.ve - x.v0;
          if (dv <= 0) return { rows: [[t('Thrust per kg/s of air'), '0 N'], [t('Air flow needed'), '–'], [t('Propulsive efficiency'), '–'], [t('Power left behind'), '–']],
            warn: true, say: t('The jet is no faster than the aircraft, so it gives no thrust.') };
          const md = x.f * 1000 / dv, eta = U.P.etaP(x.ve, x.v0), lost = 0.5 * md * dv * dv;
          return { rows: [[t('Thrust per kg/s of air'), U.nf(dv) + ' N'], [t('Air flow needed'), U.nf(md) + ' kg/s'],
            [t('Propulsive efficiency'), U.pct(eta)], [t('Power left behind'), U.nf(lost / 1e6, 1) + ' MW'], [t('Useful power'), U.nf(x.f * x.v0 / 1000, 1) + ' MW']],
            warn: false,
            say: x.v0 === 0 ? t('Standing still, all the jet’s energy is left behind: the propulsive efficiency is zero, yet the thrust for each kg/s of air is at its highest.')
              : eta > 0.85 ? t('A big, slow jet: the way modern turbofans and propellers save fuel.')
              : eta < 0.65 ? t('A fast, narrow jet: much of the fuel’s energy is left behind in the exhaust.')
              : t('Bring the exhaust speed closer to the flight speed and the efficiency rises, but you need more air for the same thrust.') }; } },
      src: [[t('NASA Glenn Research Center: Thrust Equation'), 'https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/thrust-force/'],
        [t('NASA Glenn Research Center: Turbofan Thrust'), 'https://www.grc.nasa.gov/www/k-12/airplane/turbfan.html', t('the bypass ratio')],
        [t('MIT Unified Engineering: Thermal and Propulsive Efficiency'), 'https://web.mit.edu/16.unified/www/FALL/thermodynamics/notes/node81.html'],
        [t('MIT Unified Engineering: Implications of propulsive efficiency for engine design'), 'https://web.mit.edu/16.unified/www/FALL/thermodynamics/notes/node82.html'],
        [t('J. D. Anderson: Introduction to Flight (McGraw-Hill)'), '', t('the chapter on propulsion')]] }"""


QUIZ = r"""[
  [t('What makes a jet engine’s thrust?'), t('Air thrown backwards faster than it came in.'),
   [t('The exhaust pushing against the air behind.'), t('The fan sucking the aircraft forward.'), t('The heat of the flame.')],
   t('Thrust is the mass of air each second times the speed it gains: F = ṁ × (jet speed − flight speed).'), 4],
  [t('Why do modern engines have such big fans?'), t('Moving lots of air slowly wastes less energy than a little air fast.'),
   [t('To look modern.'), t('Because big fans spin faster.'), t('To cool the passengers.')],
   t('The less the air is speeded up, the less energy leaves in the jet: a higher propulsive efficiency.'), 5],
  [t('What turns the compressor and the fan?'), t('The turbine, through a shaft.'),
   [t('An electric motor.'), t('The airflow on its own.'), t('The landing gear.')],
   t('The hot gas spins the turbine, and the shaft carries that power forward.'), 4],
  [t('The flame is hotter than the metal can stand. How does the engine survive?'), t('Cooler air flows around and through the hot parts.'),
   [t('The metal melts slowly and is replaced.'), t('The fuel cools it.'), t('The flame isn’t really that hot.')],
   t('Air from the compressor comes out of tiny holes in the parts and lays a cool film over the metal.'), 3],
  [t('What is different in a turboprop?'), t('The turbine turns a propeller through a gearbox.'),
   [t('It has no turbine.'), t('It burns no fuel.'), t('The propeller drives the turbine.')],
   t('The gearbox slows the turbine’s fast spin down to the propeller’s speed.'), 6]]"""

if __name__ == '__main__':
    install('engines', svg(), CSS, ENTRY, LABELS, 6, (), DEEP, quiz=QUIZ)
