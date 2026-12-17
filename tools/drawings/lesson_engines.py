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
