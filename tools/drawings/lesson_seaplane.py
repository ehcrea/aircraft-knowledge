"""How it works: how a seaplane leaves the water (an-sea). The floatplane at rest, ploughing, on the step and lifting off
(steps 1 to 4) with a curve of the water drag underneath, then the water bomber, cut open, filling its tanks (5 and 6).

    python3 tools/drawings/lesson_seaplane.py
"""
from lessonkit import (N, SKIN, WING, SURF, FIN, NAC, BLUE, RUST, ORANGE, GREEN, RED, GREY, sky, cloud, labels, step_css,
                       show_css, arrow, force, wrap_svg, install)
import floatplane as fp
import waterbomber as wb

WATER, DEEP_W, FOAM, DARK = '#5E8FB0', '#3F7396', '#FFFFFF', '#2A333A'
WL = 268   # the height of the water


def P(d, fill, w=2.4, extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{N}" stroke-width="{w}" stroke-linejoin="round"{extra}></path>'


def poly(pts, fill, w=2.4):
    return P('M' + ' L'.join(f'{a},{b}' for a, b in pts) + ' Z', fill, w)


def floatplane():
    """The site's floatplane from the side, nose right, in its own coordinates; the step of the float is at (560, 298)."""
    walls = ''.join(f'<path d="M{x},253 V{min(296, 278 + (x - 300) * .04) if x < 560 else 296:.0f}" stroke="{GREY}" stroke-width="2.4" stroke-dasharray="5 4"></path>' for x in (360, 440, 520, 620, 700, 780))
    return (poly([(300, 160), (220, 50), (184, 50), (172, 166)], FIN) + P(fp.FUS, SKIN, 3) + f'<path d="M184,166 C320,192 520,214 880,190" stroke="{ORANGE}" stroke-width="7" fill="none"></path>'
            + poly([(762, 104), (806, 140), (776, 144), (748, 114)], FIN, 1.6) + ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{154 - y}" rx="4" fill="{FIN}"></rect>' for x, y, w in ((708, 114, 44), (660, 114, 40), (584, 118, 56), (530, 124, 36)))
            + poly([(310, 168), (190, 160), (166, 162), (196, 176)], WING, 2) + f'<path d="M700,220 L704,250 M480,222 L474,250 M700,220 L480,250" stroke="{N}" stroke-width="6.5" fill="none"></path>'
            + P(fp.FLT, '#E3E1D8', 3) + walls + poly([(262, 262), (258, 286), (268, 286), (272, 266)], DARK, 1.6)
            + poly([(646, 222), (654, 222), (692, 104), (684, 104)], WING, 1.8) + P('M560,100 C590,88 650,82 700,82 C726,82 736,90 734,96 C732,104 700,106 670,106 C620,108 590,106 560,102 Z', WING)
            + f'<ellipse cx="922" cy="170" rx="8" ry="102" fill="{GREY}" fill-opacity=".34"></ellipse><path class="se-prop" d="M922,70 V270" stroke="{DARK}" stroke-width="6" stroke-linecap="round"></path>' + P('M914,154 C930,158 942,166 946,170 C942,174 930,182 914,186 Z', '#E2E6E3', 2))


def spray(x, y, s, cls, n=5):
    """Water thrown back and up from (x, y)."""
    return f'<g class="{cls}">' + ''.join(f'<path class="se-spray" style="animation-delay: {-i * .13:.2f}s" d="M{x - 8 * i * s:.0f},{y} q{-24 * s:.0f},{-(26 + 9 * i) * s:.0f} {-(66 + 14 * i) * s:.0f},{-(14 + 6 * i) * s:.0f} q{26 * s:.0f},{2 * s:.0f} {40 * s:.0f},{(16 + 5 * i) * s:.0f} Z" fill="{FOAM}" fill-opacity=".85"></path>' for i in range(n)) + '</g>'


def chart():
    """Water drag against speed: it rises to the hump and falls to nothing at lift-off. The dot moves with the steps."""
    return (f'<rect x="650" y="308" width="330" height="126" rx="12" fill="{SKIN}" stroke="{N}" stroke-width="2"></rect><path d="M676,338 V410 H964" stroke="{N}" stroke-width="2.4" fill="none"></path>'
            f'<path d="M676,410 C716,408 744,344 786,344 C830,344 836,384 872,390 C912,397 930,404 946,410" stroke="{BLUE}" stroke-width="4.5" fill="none"></path>'
            f'<circle class="se-dot" r="9" fill="{ORANGE}" stroke="{N}" stroke-width="2.4"></circle>')


def one_float():
    """Seen from the front in a round window: one float lifted out first."""
    fl = lambda x: P(f'M{x - 15},44 Q{x - 16},34 {x - 9},33 H{x + 9} Q{x + 16},34 {x + 15},44 L{x},60 Z', '#E3E1D8', 2)
    return (f'<g transform="translate(884,116)"><defs><clipPath id="seround"><circle r="92"></circle></clipPath></defs><circle r="92" fill="#EEF3F5"></circle><g clip-path="url(#seround)">'
            f'<g class="se-tilt" style="transform-origin: -42px 50px"><path d="M-128,-36 H128 V-29 H-128 Z" fill="{WING}" stroke="{N}" stroke-width="2"></path><path d="M-22,2 L-42,34 M22,2 L42,34 M-42,38 H42" stroke="{N}" stroke-width="4.5"></path><ellipse cx="0" cy="-10" rx="27" ry="27" fill="{SKIN}" stroke="{N}" stroke-width="2.6"></ellipse><circle cx="0" cy="-8" r="7" fill="{GREY}"></circle>{fl(-42)}{fl(42)}</g>'
            f'<rect x="-100" y="48" width="200" height="60" fill="{WATER}" fill-opacity=".9"></rect></g><circle r="92" fill="none" stroke="{N}" stroke-width="4"></circle></g>')


def bomber():
    """The water bomber from the side, cut open at its tanks, wheels up; the step is at (540, 290)."""
    f = lambda x: f'<g class="se-fill"><rect x="{x}" y="230" width="62" height="47" fill="#4F86C6"></rect></g><path d="M{x},230 V277 H{x + 62} V230 Z" fill="none" stroke="{N}" stroke-width="2.6"></path>'
    return (poly([(330, 188), (230, 40), (190, 40), (178, 178)], FIN) + poly([(280, 110), (190, 104), (166, 106), (188, 116)], WING, 2) + P(wb.FUS, '#E9B24A', 3)
            + f'<path d="M190,184 C250,206 290,228 336,248 L798,248" stroke="{RUST}" stroke-width="5" fill="none"></path>' + poly([(752, 196), (776, 200), (786, 214), (752, 214)], FIN, 1.6) + poly([(718, 194), (746, 195), (746, 214), (718, 214)], FIN, 1.6)
            + f'<path d="M546,218 H702 V282 H546 Z" fill="#EEF3F5" stroke="{N}" stroke-width="2"></path>{f(554)}{f(632)}'
            f'<path d="M529,288 V226 H686" stroke="{N}" stroke-width="13" fill="none"></path><path d="M529,288 V226 H686" stroke="#8DB9DC" stroke-width="8" fill="none"></path><path class="flow" d="M529,300 V226 H686" stroke="{BLUE}" stroke-width="4" fill="none" style="animation-duration: .3s"></path>'
            + poly([(520, 278), (526, 306), (543, 306), (537, 278)], DARK, 1.8)
            + P('M520,186 Q540,150 580,146 L640,146 Q668,150 680,186 Z', '#D8D3C4', 2) + P('M540,150 C560,140 610,134 650,134 C668,135 670,148 656,150 C620,156 580,156 540,150 Z', WING)
            + f'<path d="M600,156 L604,198 M632,156 L628,198" stroke="{N}" stroke-width="4"></path>' + P('M560,206 Q566,197 590,197 L640,199 Q658,204 650,209 L590,215 Q566,215 560,206 Z', '#E2E6E3', 2)
            + P('M700,150 C692,140 678,134 660,134 L590,134 C582,140 578,152 580,164 C594,172 620,172 650,170 L692,166 Z', NAC)
            + f'<ellipse cx="710" cy="152" rx="7" ry="62" fill="{GREY}" fill-opacity=".34"></ellipse><path class="se-prop2" d="M710,92 V212" stroke="{DARK}" stroke-width="5" stroke-linecap="round"></path>')


def svg():
    sea = (f'<g class="se-front"><rect x="0" y="{WL}" width="1000" height="{440 - WL}" fill="{WATER}" fill-opacity=".72"></rect><rect x="0" y="{WL + 60}" width="1000" height="{380 - WL}" fill="{DEEP_W}" fill-opacity=".5"></rect>'
           f'<path class="se-wave" d="M-100,{WL} ' + ' '.join(f'q25,-7 50,0 t50,0' for _ in range(13)) + f'" stroke="#DCEBF2" stroke-width="4" fill="none"></path></g>')
    ups = lambda pts, c=FOAM: ''.join(force(x, y0, x, y1, c) for x, y0, y1 in pts)
    # the floatplane is drawn at .72 of its size; its float step sits at x = 402
    o = [sky(), cloud(70, 74, 1.2, 'se-c1'), cloud(640, 60, 1.0, 'se-c2'), f'<rect x="0" y="{WL}" width="1000" height="{440 - WL}" fill="{DEEP_W}"></rect>',
         f'<path class="se-hills" d="M0,{WL} L90,{WL - 34} 190,{WL - 14} 300,{WL - 46} 430,{WL - 10} 560,{WL - 30} 700,{WL - 8} 830,{WL - 38} 1000,{WL - 6} V{WL} Z" fill="#A9BDB0"></path>',
         f'<g class="se-fp"><g class="se-pl">{spray(402, 0, 1, "se-none")}<g transform="scale(.72) translate(-560,-298)">{floatplane()}</g></g></g>',
         f'<g class="se-wbg"><g class="se-skim"><g transform="translate(-30,-8) scale(1)">{bomber()}</g></g></g>',
         sea,
         spray(668, WL + 8, 1.15, 'se-w2', 5) + spray(398, WL + 6, 1.1, 'se-w3', 6) + spray(500, WL + 6, 1.2, 'se-w5', 6),
         f'<g class="se-s1">{ups(((250, 372, 318), (330, 384, 318), (410, 390, 318), (490, 384, 318), (560, 372, 318)))}<path d="M150,300 L262,280" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="6 5"></path></g>',
         f'<g class="se-s2">{force(196, 306, 82, 306, RUST)}{ups(((330, 412, 340), (470, 396, 336)))}{force(480, 82, 480, 42, GREEN)}</g>',
         f'<g class="se-s3">{ups(((420, 372, 302), (500, 362, 302)))}{force(480, 82, 480, 14, GREEN)}<path d="M400,{WL + 34} L330,{WL + 92}" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="6 5"></path></g>',
         f'<g class="se-s4">{one_float()}' + ''.join(f'<path class="se-drip" style="animation-delay: {-i * .23:.2f}s" d="M{330 + 34 * i},{WL - 28} q-5,9 0,12 q5,-3 0,-12 Z" fill="{FOAM}"></path>' for i in range(6)) + '</g>',
         f'<g class="se-ch">{chart()}</g>',
         f'<g class="se-s5"><g class="se-c5">{arrow(640, 334, 516, 308, color=FOAM, w=5, head=16)}</g></g>',
         f'<g class="se-s6">{force(430, 356, 250, 356, RUST)}{force(716, 144, 880, 144, GREEN)}<path d="M900,{WL - 30} C880,{WL - 78} 936,{WL - 92} 910,{WL - 150} C900,{WL - 184} 946,{WL - 200} 940,{WL - 236}" stroke="#59666F" stroke-width="17" stroke-opacity=".38" stroke-linecap="round" fill="none"></path><path class="se-fire" d="M884,{WL - 6} C874,{WL - 28} 892,{WL - 32} 894,{WL - 52} C912,{WL - 36} 926,{WL - 26} 916,{WL - 6} Z" fill="{ORANGE}" stroke="{RUST}" stroke-width="2.4"></path></g>']
    L = [(405, 420, 'middle', 1, .4, 'push'), (24, 322, 'start', 1, 1.4, 'walls'),
         (24, 346, 'start', 2, .4, 'drag'), (690, 196, 'start', 2, 1.4, 'nose'),
         (516, 30, 'start', 3, .4, 'wings'), (320, 384, 'middle', 3, 1.2, 'step'), (500, 398, 'middle', 3, 2, 'skim'),
         (884, 236, 'middle', 4, 1.2, 'one'), (330, 352, 'middle', 4, .4, 'free'),
         (652, 342, 'start', 5, .4, 'scoop'), (500, 40, 'middle', 5, 1.2, 'speed'), (614, 402, 'middle', 5, 2, 'fill'),
         (340, 396, 'middle', 6, .4, 'back'), (800, 116, 'middle', 6, 1.2, 'power'), (500, 40, 'middle', 6, 2, 'heavy')]
    o.append(labels('se', L))
    o.append(''.join(f'<text x="{x}" y="{y}" text-anchor="{a}" class="sm se-ch" data-mx="{23 if k == 'cdrag' else 19}">{{{{an.l.se_{k}}}}}</text>' for x, y, a, k in ((666, 330, 'start', 'cdrag'), (810, 428, 'middle', 'cspeed'), (792, 392, 'middle', 'chump'))))
    return wrap_svg(''.join(o))


S = '.an.an-sea'
pose = {1: f'translate(402px,{WL + 22}px)', 2: f'translate(402px,{WL + 30}px) rotate(-7deg)', 3: f'translate(402px,{WL + 6}px) rotate(-2deg)', 4: f'translate(402px,{WL - 44}px) rotate(-5deg)'}
dots = {1: (676, 410), 2: (786, 344), 3: (872, 390), 4: (946, 410)}
CSS = ''.join([
    step_css(S, 6), ''.join(show_css(S, f'se-s{k}', [k]) for k in range(1, 7)),
    show_css(S, 'se-fp', [1, 2, 3, 4]), show_css(S, 'se-ch', [1, 2, 3, 4]), show_css(S, 'se-wbg', [5, 6]), show_css(S, 'se-w2', [2]), show_css(S, 'se-w3', [3]), show_css(S, 'se-w5', [5, 6]), show_css(S, 'se-c1', [1, 2, 4, 5, 6]), show_css(S, 'se-c2', [1, 2]),
    f'{S} .se-none{{display:none}}{S} .se-pl{{transform:{pose[4]};transition:transform 1.6s ease-in-out}}' + ''.join(f'{S}.c{k} .se-pl{{transform:{v}}}' for k, v in pose.items()),
    f'{S} .se-dot{{transform:translate(946px,410px);transition:transform 1.6s ease-in-out}}' + ''.join(f'{S}.c{k} .se-dot{{transform:translate({x}px,{y}px)}}' for k, (x, y) in dots.items()),
    f'{S} .se-wave{{animation:se-wave 2.4s linear infinite}}{S}.c1 .se-wave{{animation-duration:7s}}@keyframes se-wave{{to{{transform:translateX(-100px)}}}}',
    f'{S} .se-prop,{S} .se-prop2{{transform-box:fill-box;transform-origin:center;animation:se-prop .18s linear infinite alternate}}@keyframes se-prop{{to{{transform:scaleY(.2)}}}}',
    f'{S} .se-spray{{animation:se-spray .7s linear infinite}}@keyframes se-spray{{from{{transform:none;opacity:.9}}to{{transform:translate(-46px,6px);opacity:0}}}}',
    f'{S} .se-drip{{animation:se-drip 1.2s ease-in infinite}}@keyframes se-drip{{to{{transform:translateY(34px);opacity:0}}}}',
    f'{S} .se-tilt{{transform-box:view-box;transform:rotate(-9deg);animation:se-tilt 5s ease-in-out infinite}}@keyframes se-tilt{{0%,20%{{transform:none}}60%,100%{{transform:rotate(-9deg)}}}}',
    f'{S} .se-fill{{transform-box:fill-box;transform-origin:bottom;animation:se-fill 9s linear both}}@keyframes se-fill{{from{{transform:scaleY(.04)}}to{{transform:none}}}}{S}:not(.c5) .se-fill{{animation:none}}{S}.c5 .se-fill{{transform:scaleY(.6)}}',
    f'{S} .se-skim{{animation:se-skim 1.6s ease-in-out infinite}}@keyframes se-skim{{50%{{transform:translateY(-2.5px)}}}}',
    f'{S} .se-fire{{transform-box:fill-box;transform-origin:bottom;animation:se-fire .5s ease-in-out infinite alternate}}@keyframes se-fire{{to{{transform:scaleY(1.18)}}}}',
    f'@media (max-width:600px){{{S} text.sm{{font-size:18px}}}}',
])

ENTRY = """{ id: 'seaplane', cls: 'an-sea', ms: 10000, words: ['float', 'hull-step', 'hump-speed', 'planing', 'step-taxiing', 'scooping', 'amphibian'], title: t('How a seaplane leaves the water'), steps: [
      [t('Floating'), t('At rest, the floats push aside as much water as the whole aircraft weighs, just as a boat does. Walls inside divide each float, so one leak doesn’t sink it.')],
      [t('Pushing through'), t('With power on, the nose rises and the back of the floats digs in. This is the hardest part: the water drag climbs to a peak that pilots call the hump.')],
      [t('On the step'), t('Past the hump, the water pushes the floats up, and they skim on their front part like a speedboat. A notch in the bottom, the step, lets the water break away cleanly, so the back part runs clear.')],
      [t('Lifting off'), t('The faster it goes, the more the wings carry and the less the water has to hold. Small ripples help. On water as smooth as glass, pilots may lift one float out first to break its grip.')],
      [t('Filling up on the move'), t('The water bomber touches down but doesn’t stop. Skimming at about 130 km/h, it lowers two small scoops, and its own speed forces about 6 t of water into the tanks in some 12 seconds.')],
      [t('Much heavier, still flying'), t('The aircraft gains about half a tonne every second, and the water drags it back. The pilots add power to hold the speed, raise the scoops and climb away to the fire.')]] },"""

LABELS = ("se_push: t('The water pushes up'), se_walls: t('Walls inside the floats'), se_drag: t('Water drag'), se_nose: t('The nose rises'), "
          "se_wings: t('The wings carry more'), se_step: t('The step'), se_skim: t('Skimming'), se_one: t('One float first'), se_free: t('Free of the water'), "
          "se_scoop: t('The scoops'), se_speed: t('About 130 km/h'), se_fill: t('About 6 t in 12 seconds'), se_back: t('The new water drags it back'), se_power: t('More power'), se_heavy: t('Half a tonne more every second'), "
          "se_cdrag: t('Water drag'), se_cspeed: t('Speed'), se_chump: t('The hump')")

TERMS = [
    ('hump-speed', 'Size and speed', 'Hump speed', 'The speed at which the water drag on a seaplane is highest, just before its floats or hull start to skim. Past it, the take-off gets easier.', None, ['hump speed']),
    ('planing', 'Airport and safety', 'Planing', 'Skimming over the water on the front part of the floats or hull, held up by the push of the moving water, like a speedboat. Pilots say the seaplane is on the step.', ['floatplane', 'side', 2], ['planing']),
]
DEEP = r"""{
      eqs: [
        ['m = ρ_w U', t('Floating'), t('m equals rho w times U'),
          t('The floats sink in until the water they push aside has the same mass as the aircraft. The floats are made much bigger than that, so there is plenty in reserve.')],
        ['L ÷ W ≈ (V ÷ V_L)^2', t('Share of the weight on the wings'), t('L divided by W is about V divided by V L, squared'),
          t('At a fixed angle of attack. At 70% of the lift-off speed the wings already carry about half.')],
        ['F = q V', t('Drag of scooping'), t('F equals q times V'),
          t('Every kilogram of water taken aboard has to be brought from rest to the speed of the aircraft.')],
        ['h = V^2 ÷ (2 g)', t('How high speed can push water'), t('h equals V squared divided by two g'),
          t('Without friction. It shows why no pump is needed.')]],
      sym: [['m', t('Mass of the aircraft'), 'kg'], ['ρ_w', t('Density of water, about 1,000'), 'kg/m³'], ['U', t('Volume under water'), 'm³'], ['L', t('Lift'), 'N'], ['W', t('Weight'), 'N'], ['V', t('Speed'), 'm/s'], ['V_L', t('Lift-off speed'), 'm/s'],
        ['F', t('Extra drag'), 'N'], ['q', t('Water taken on each second'), 'kg/s'], ['h', t('Height'), 'm'], ['g', t('Gravity, 9.81'), 'm/s²']],
      words: t('The hump, in words: tank tests of model hulls in the 1930s measured loads of about 4 to 5 times the water drag at the hump. The drag there can therefore be nearly a quarter of the weight, far more than in cruise flight. That is why a heavily loaded seaplane may not get past the hump on a hot day, however long the lake is.'),
      exH: t('Worked example: a water bomber takes on 6,137 litres in 12 s at 130 km/h'),
      ex: [t('130 km/h is 36.1 m/s. A litre of water weighs one kilogram, so 511 kg come aboard every second.'),
        t('Bringing that water up to speed needs 511 × 36.1 ≈ 18.5 kN, as much as the weight of about 1.9 t.'),
        t('The speed alone could push water up about 66 m, so filling a tank 2 m up needs no pump.'),
        t('In 12 s the aircraft covers about 430 m. Published figures give about 410 m, so the two agree well.'),
        t('Before losses, an opening of only about 142 cm² would be enough: a square with 12 cm sides.')],
      calc: { note: t('Scooping at a steady speed. The values start at the worked example.'),
        inputs: [{ k: 'v', label: t('Speed'), min: 90, max: 160, step: 5, val: 130, unit: 'kmh' },
          { k: 'q', label: t('Water taken on'), min: 1000, max: 8000, step: 1, val: 6137, unit: 'litre' },
          { k: 't', label: t('Time'), min: 8, max: 20, step: 1, val: 12, unit: 'sec' }],
        run: (x, U) => { const r = U.P.scoop(x.v / 3.6, x.q, x.t);
          return { rows: [[t('Water each second'), U.nf(r.q) + ' kg'], [t('Extra drag'), U.nf(r.f / 1000, 1) + ' kN'], [t('Distance on the water'), U.nf(r.d) + ' m'], [t('Least size of the opening'), U.nf(r.a * 1e4) + ' cm²'], [t('Speed could push water up'), U.nf(r.h) + ' m']],
            say: t('With the same opening, flying faster fills the tanks sooner, but the drag grows with the square of the speed.') }; } },
      src: [[t('FAA: Seaplane, Skiplane, and Float/Ski Equipped Helicopter Operations Handbook (FAA-H-8083-23; a 40 MB file)'), 'https://www.faa.gov/sites/faa.gov/files/regulations_policies/handbooks_manuals/aviation/seaplane_handbook/faa-h-8083-23-3.pdf', t('the take-off step by step, the hump and glassy water (chapter 4)')],
        [t('NACA Technical Note 504 (1934)'), 'https://ntrs.nasa.gov/api/citations/19930081263/downloads/19930081263.pdf', t('water drag of a model hull, measured in a tank')],
        [t('Airport Technology: Bombardier Canadair 415'), 'https://www.airport-technology.com/projects/bombardier_415/', t('the tanks, the scoops behind the step and the 12 seconds')],
        [t('Aero Corner: Bombardier 415'), 'https://aerocorner.com/helicopter-airplane/Bombardier-415/87', t('the length and speed of the scooping run')]] }"""

QUIZ = r"""[
  [t('What does the step in a float do?'), t('It lets the water break away, so the back of the float runs clear.'),
   [t('It helps people climb aboard.'), t('It holds the wheels.'), t('It makes the float heavier.')],
   t('Without the step, the water would cling to the whole bottom and hold the aircraft back.'), 3],
  [t('When is the water drag on a seaplane highest?'), t('Just before the floats start to skim.'),
   [t('While it lies still.'), t('At the moment of lift-off.'), t('Just after it leaves the water.')],
   t('Pilots call this peak the hump. Past it, the floats rise and the drag falls.'), 2],
  [t('Why is it harder to take off from water as smooth as glass?'), t('It clings to the floats, with no ripples to break the contact.'),
   [t('It is colder.'), t('It is deeper.'), t('It reflects the sun into the engine.')],
   t('Small ripples let air in under the floats. On glassy water pilots may lift one float out first.'), 4],
  [t('What fills the tanks of the water bomber on a lake?'), t('Its own speed, which pushes water up the scoops.'),
   [t('A big pump.'), t('Firefighters with hoses.'), t('A bucket on a rope.')],
   t('At 130 km/h the water has enough speed to rise far higher than the tanks.'), 5],
  [t('Why do the pilots add power while scooping?'), t('The water taken aboard has to be brought up to the aircraft’s speed.'),
   [t('To cool the engines.'), t('To push the scoops down.'), t('To make bigger waves.')],
   t('About half a tonne of still water comes aboard every second, and it drags the aircraft back.'), 6]]"""

if __name__ == '__main__':
    install('seaplane', svg(), CSS, ENTRY, LABELS, 6, TERMS, DEEP, quiz=QUIZ)
