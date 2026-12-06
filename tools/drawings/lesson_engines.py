"""How it works: inside a jet engine (an-engines). A turbofan cut open along its axis: suck (fan), squeeze
(compressor), bang (combustion chamber), blow (turbine and jet), then the bypass air, and last the same core
turning a propeller through a gearbox: the turboprop.

    python3 tools/drawings/lesson_engines.py
"""
from lessonkit import N, NAC, SURF, FIN, BLUE, ORANGE, RED, YELLOW, RUST, AIR, sky, labels, keep, step_css, k_css, wrap_svg, install

Y = 230
DRUM = [(295, 218), (330, 214), (520, 192), (620, 192), (640, 196), (720, 206), (800, 226), (822, 230)]
CASE_IN = [(330, 164), (640, 164), (784, 194)]


def at(pts, x):
    """y on a polyline at x."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


def poly(pts):
    return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + ' Z'


def both(pts):
    """A shape above the axis and its mirror image below."""
    return poly(pts) + ' ' + poly([(x, 2 * Y - y) for x, y in pts])


def mid(x):
    return (at(DRUM, x) + at(CASE_IN, x)) / 2


def line(xs, lower=False):
    pts = [(x, mid(x)) for x in xs]
    if lower:
        pts = [(x, 2 * Y - y) for x, y in pts]
    return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)


def flows(xs, color, cls=''):
    return ''.join(f'<path class="flow {cls}" d="{line(xs, lw)}" stroke="{color}" stroke-width="3" fill="none"></path>' for lw in (False, True))


def blades(xs, cls='en-spin'):
    out = []
    for x in xs:
        y0, y1 = at(DRUM, x), at(CASE_IN, x)
        for a, b in ((y0, y1), (2 * Y - y0, 2 * Y - y1)):
            out.append(f'<path class="{cls}" d="M{x},{a:.1f} L{x},{b:.1f}" stroke="{N}" stroke-width="7" stroke-dasharray="5 4"></path>')
    return ''.join(out)


def leader(x, y0, y1, k):
    return f'<path class="k{k}" d="M{x},{y0} V{y1}" stroke="{N}" stroke-width="1.4"></path>'


def svg():
    nacelle = [(120, 128), (150, 100), (210, 86), (300, 84), (520, 94), (568, 108), (568, 118), (520, 112), (300, 108), (210, 110), (150, 122)]
    case = [(296, 170), (330, 152), (640, 152), (784, 184), (784, 194), (640, 164), (330, 164), (306, 178)]
    tp_cowl = [(262, 198), (300, 146), (640, 140), (792, 178), (784, 184), (640, 152), (330, 152), (296, 170), (276, 198)]
    o = [sky(),
         '<defs><linearGradient id="enhot" gradientUnits="userSpaceOnUse" x1="300" y1="0" x2="990" y2="0">'
         f'<stop offset="0" stop-color="{BLUE}"></stop><stop offset=".33" stop-color="{ORANGE}"></stop><stop offset=".5" stop-color="{RED}"></stop><stop offset="1" stop-color="{ORANGE}"></stop></linearGradient></defs>',
         # the turboprop's own parts, behind everything else
         '<g class="en-tp">',
         ''.join(f'<path class="flow" d="M0,{y} C300,{y} 600,{y + (8 if y > Y else -8)} 1000,{y + (16 if y > Y else -16)}" stroke="{AIR}" stroke-width="2.4" fill="none"></path>' for y in (60, 100, 360, 400)),
         f'<path d="{both(tp_cowl)}" fill="{NAC}" stroke="{N}" stroke-width="2"></path>',
         f'<rect x="246" y="204" width="46" height="52" rx="6" fill="{SURF}" stroke="{N}" stroke-width="2"></rect>',
         f'<circle cx="262" cy="218" r="9" fill="none" stroke="{N}" stroke-width="2" stroke-dasharray="3 3"></circle><circle cx="276" cy="242" r="13" fill="none" stroke="{N}" stroke-width="2" stroke-dasharray="3 3"></circle>',
         f'<g class="en-prop"><path d="M214,226 L210,52 C210,40 228,40 228,52 L226,226 Z M214,234 L210,408 C210,420 228,420 228,408 L226,234 Z" fill="{FIN}" stroke="{N}" stroke-width="1.6"></path></g>',
         f'<path d="M180,230 C180,212 204,204 236,204 L236,256 C204,256 180,248 180,230 Z" fill="#F7F5EF" stroke="{N}" stroke-width="2"></path>',
         '</g>',
         # the turbofan's own parts
         '<g class="en-tf">',
         '<g class="k1">' + ''.join(f'<path class="flow" d="M0,{y} C120,{y} 180,{Y + (y - Y) * .9:.0f} 262,{Y + (y - Y) * .85:.0f}" stroke="{AIR}" stroke-width="2.6" fill="none"></path>' for y in (124, 166, 208, 252, 294, 336)) + '</g>',
         '<g class="k5">' + ''.join(f'<path class="flow" d="M290,{y} L560,{y} C620,{y} 680,{y + (6 if y > Y else -6)} 760,{y + (14 if y > Y else -14)}" stroke="{BLUE}" stroke-width="3" fill="none"></path>' for y in (120, 146, 314, 340)) + '</g>',
         f'<path d="{both(nacelle)}" fill="{NAC}" stroke="{N}" stroke-width="2"></path>',
         f'<path class="en-fspin" d="M274,112 V348" stroke="{N}" stroke-width="13" stroke-dasharray="10 7"></path>',
         f'<path d="M238,230 C238,208 260,198 290,196 L290,264 C260,262 238,252 238,230 Z" fill="#F7F5EF" stroke="{N}" stroke-width="2"></path>',
         keep('en', 274, 70, 'middle', 1, 'fan'), keep('en', 430, 140, 'middle', 5, 'bypl'),
         '</g>',
         # the core, shared by both
         f'<path d="{both(case)}" fill="{SURF}" stroke="{N}" stroke-width="2"></path>',
         f'<path d="{poly(DRUM + [(x, 2 * Y - y) for x, y in reversed(DRUM)])}" fill="#E4E8EA" stroke="{N}" stroke-width="2"></path>',
         f'<path class="en-shaft" d="M250,{Y} H724" stroke="{N}" stroke-width="7" stroke-linecap="round"></path>',
         blades(range(345, 520, 24)), blades((646, 668, 690, 712)),
         '<g class="k2">' + flows(range(300, 531, 10), 'url(#enhot)') + '</g>',
         '<g class="k3">' + flows(range(530, 641, 10), 'url(#enhot)')
         + ''.join(f'<ellipse class="en-flame" cx="582" cy="{cy}" rx="34" ry="9" fill="{c}" opacity=".9"></ellipse>' for cy, c in ((178, ORANGE), (282, ORANGE)))
         + ''.join(f'<ellipse class="en-flame" cx="576" cy="{cy}" rx="18" ry="5" fill="{YELLOW}"></ellipse>' for cy in (178, 282)) + '</g>',
         '<g class="k4">' + flows(list(range(640, 781, 10)), 'url(#enhot)')
         + ''.join(f'<path class="flow en-jet" d="M784,{y} C860,{y} 920,{y + d} 1000,{y + 2 * d}" stroke="{c}" stroke-width="3" fill="none"></path>' for y, d, c in ((194, -4, RED), (214, -2, ORANGE), (246, 2, ORANGE), (266, 4, RED))) + '</g>',
         leader(430, 396, 300, 2), keep('en', 430, 418, 'middle', 2, 'comp'),
         leader(582, 396, 292, 3), keep('en', 582, 418, 'middle', 3, 'comb'),
         leader(680, 80, 172, 4), keep('en', 680, 70, 'middle', 4, 'turb'), keep('en', 912, 176, 'middle', 4, 'jet')]
    L = [(500, 30, 'middle', 1, .6, 'suck'), (500, 30, 'middle', 2, .6, 'squeeze'), (500, 30, 'middle', 3, .6, 'bang'),
         (500, 30, 'middle', 4, .6, 'blow'), (500, 30, 'middle', 5, .6, 'byp'), (600, 30, 'middle', 6, 1.4, 'tp'),
         (219, 432, 'middle', 6, 2, 'prop'), (296, 342, 'start', 6, 2.6, 'gear')]
    o.append(labels('en', L))
    return wrap_svg(''.join(o))


S = '.an.an-engines'
CSS = ''.join([
    step_css(S, 6), k_css(S, 6, 6),
    f'{S} .en-spin{{animation:en-spin .35s linear infinite}}@keyframes en-spin{{to{{stroke-dashoffset:-9}}}}',
    f'{S} .en-fspin{{animation:en-fspin .45s linear infinite}}@keyframes en-fspin{{to{{stroke-dashoffset:-17}}}}',
    f'{S} .en-flame{{transform-box:fill-box;transform-origin:30% 50%;animation:en-flame .5s ease-in-out infinite alternate}}@keyframes en-flame{{from{{transform:scaleX(.8)}}to{{transform:scaleX(1.12)}}}}',
    f'{S} .en-jet{{animation-duration:.25s}}',
    f'{S} .en-shaft{{transition:stroke .6s}}{S}.c4 .en-shaft,{S}.c6 .en-shaft{{stroke:{RUST}}}',
    f'{S} .en-tf,{S} .en-tp{{transition:opacity 1s}}{S} .en-tp{{opacity:0}}{S}.r6 .en-tp{{opacity:1}}{S}.r6 .en-tf{{opacity:0}}',
    f'{S} .en-prop{{transform-box:fill-box;transform-origin:50% 50%;animation:en-prop .3s ease-in-out infinite alternate}}@keyframes en-prop{{to{{transform:scaleY(-1)}}}}',
])

ENTRY = """{ id: 'engines', cls: 'an-engines', ms: 9000, words: ['turbofan', 'bypass', 'thrust', 'turboprop', 'nacelle'], title: t('Inside a jet engine'), steps: [
      [t('Suck'), t('A jet engine works in four strokes: suck, squeeze, bang, blow. First the big fan at the front draws in a huge amount of air, more than a tonne every second on a large engine at take-off.')],
      [t('Squeeze'), t('Behind the fan, a small part of the air goes into the core. Rows of spinning compressor blades squeeze it into a smaller and smaller space, to around 40 times its pressure. Squeezing makes it hot too.')],
      [t('Bang'), t('In the combustion chamber, fuel is sprayed into the squeezed air and burns without stopping, at around 1,500 °C: hotter than the metal around it could take without clever cooling.')],
      [t('Blow'), t('The hot gas rushes out through the turbine and spins it. A shaft joins the turbine to the compressor and the fan, so the engine keeps itself turning. The gas leaves as a fast, hot jet.')],
      [t('The bypass'), t('Most of the air the fan moves never enters the core: it flows around it through the bypass duct, up to ten times as much as goes through the core. This cooler, slower air makes most of the thrust, and it is quieter and saves fuel.')],
      [t('The turboprop'), t('A turboprop has the same kind of core, but its turbine turns a propeller instead of a fan, through a gearbox that slows it down. Propellers work very well at the lower speeds and heights of short regional flights.')]] },"""

LABELS = ("en_fan: t('Fan'), en_comp: t('Compressor'), en_comb: t('Combustion chamber'), en_turb: t('Turbine'), en_jet: t('Hot jet'), "
          "en_bypl: t('Bypass air'), en_suck: t('Suck: the fan draws air in'), en_squeeze: t('Squeeze: the compressor packs it tight'), "
          "en_bang: t('Bang: fuel burns in the squeezed air'), en_blow: t('Blow: the hot gas spins the turbine'), "
          "en_byp: t('Most of the air goes round the core'), en_tp: t('Turboprop: the turbine turns a propeller'), "
          "en_prop: t('Propeller'), en_gear: t('Gearbox')")

if __name__ == '__main__':
    install('engines', svg(), CSS, ENTRY, LABELS, 6)
