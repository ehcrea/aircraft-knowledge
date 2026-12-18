"""How it works: ice, rain and lightning (an-wx). Steps 1 and 2 the front of a wing cut open in a freezing cloud, step 3
the two ways to keep ice off, step 4 a turboprop being de-iced, steps 5 and 6 an airliner near a storm.

    python3 tools/drawings/lesson_weather.py
"""
import math
import random

from lessonkit import N, SKIN, WING, SURF, NAC, FIN, BLUE, RUST, ORANGE, YELLOW, GREEN, GREY, airliner, sky, cloud, labels, step_css, show_css, arrow, force, wrap_svg, install

ICE, HOT, STORM = '#F4FAFD', '#E8703A', '#5E7079'
NOSE = 'M1010,96 C760,78 360,96 330,214 C350,318 720,330 1010,326 Z'


def ice(seed, r0=17, rough=10):
    """A rough cap of ice on the nose of the wing, following its outline."""
    rnd = random.Random(seed)
    cubic = lambda p, t: tuple((1 - t) ** 3 * p[0][i] + 3 * (1 - t) ** 2 * t * p[1][i] + 3 * (1 - t) * t * t * p[2][i] + t ** 3 * p[3][i] for i in (0, 1))
    top = [cubic(((330, 214), (360, 96), (760, 78), (1010, 96)), t) for t in (.34, .31, .28, .25, .22, .19, .16, .13, .1, .07, .035, 0)]
    low = [cubic(((330, 214), (350, 318), (720, 330), (1010, 326)), t) for t in (.04, .08, .12, .16, .2)]
    line = top + low
    out = []
    for i, (x, y) in enumerate(line):
        edge = min(i, len(line) - 1 - i) / 5
        a = math.atan2(y - 210, x - 520)
        d = min(1, edge) * r0 + rnd.uniform(-1, 1) * rough * min(1, edge + .2) + 5
        out.append((x + d * math.cos(a), y + d * math.sin(a)))
    return 'M' + ' L'.join(f'{x:.0f},{y:.0f}' for x, y in line) + ' L' + ' L'.join(f'{x:.0f},{y:.0f}' for x, y in reversed(out)) + ' Z'


def wing():
    rnd = random.Random(5)
    drops = ''.join(f'<circle class="wx-drop" style="animation-delay: {-rnd.uniform(0, 3):.1f}s" cx="{rnd.uniform(0, 70):.0f}" cy="{rnd.uniform(110, 320):.0f}" r="{rnd.uniform(3, 5.5):.1f}" fill="{BLUE}"></circle>' for _ in range(34))
    smooth = ''.join(f'<path class="flow" d="M20,{y} C200,{y} 270,{a} 420,{a} C560,{a} 760,{b} 1000,{b}" stroke="{BLUE}" stroke-width="3" fill="none"></path>' for y, a, b in ((150, 92, 62), (120, 66, 38)))
    curls = ''.join(f'<path class="wx-curl" style="animation-delay: {-i * .37:.2f}s" d="M{x},{y} q18,-22 34,-4 q8,16 -10,18 q-14,-2 -8,-12" stroke="{RUST}" stroke-width="3" fill="none" stroke-linecap="round"></path>' for i, (x, y) in enumerate(((470, 80), (560, 66), (650, 74), (740, 58), (830, 72), (910, 54), (610, 40), (790, 36))))
    return (cloud(60, 110, 2.6) + cloud(20, 380, 3) + cloud(170, 420, 2.4)
            + f'<path d="{NOSE}" fill="{WING}" stroke="{N}" stroke-width="3.4"></path><path d="M1010,112 C770,96 382,110 352,214 C372,304 720,314 1010,310 Z" fill="{SKIN}" stroke="{N}" stroke-width="1.6"></path><path d="M470,122 V300 M640,106 V311" stroke="{SURF}" stroke-width="10"></path>'
            f'<g class="wx-s1">{drops}</g><g class="wx-s2">' + ''.join(f'<path class="flow" d="M20,{y} C200,{y} 250,{a} 392,{a}" stroke="{BLUE}" stroke-width="3" fill="none"></path>' for y, a in ((150, 104), (120, 74)))
            + f'{curls}<path d="M790,214 V148 M776,164 L790,146 L804,164" stroke="{GREY}" stroke-width="4" stroke-dasharray="7 6" fill="none"></path>{force(720, 280, 720, 216, GREEN)}</g>'
            f'<path class="wx-ice" d="{ice(3)}" fill="{ICE}" stroke="{BLUE}" stroke-width="3" stroke-linejoin="round"></path>')


def keep_off():
    """Two wing noses: hot air inside on the left, rubber boots on the right."""
    nose = lambda dx: f'<path d="M{dx + 440},130 C{dx + 300},122 {dx + 92},128 {dx + 76},206 C{dx + 88},276 {dx + 290},286 {dx + 440},284 Z" fill="{WING}" stroke="{N}" stroke-width="3"></path>'
    jets = ''.join(f'<path class="flow" d="M188,206 L{x},{y}" stroke="{HOT}" stroke-width="4" fill="none"></path>' for x, y in ((98, 206), (112, 170), (112, 242), (150, 146), (150, 266)))
    drip = ''.join(f'<circle class="wx-drip" style="animation-delay: {-i * .5:.1f}s" cx="{x}" cy="{y}" r="5" fill="{BLUE}"></circle>' for i, (x, y) in enumerate(((84, 250), (112, 278), (70, 226), (146, 290))))
    # the front half of the nose outline, so that the rubber lies on it
    boot = 'M724,132.5 C640,138 574,167 566,206 C572,241 625.5,261 696,272.3'
    shards = ''.join(f'<path class="wx-shard" style="animation-delay: {-(i % 2) * .15:.2f}s" d="M{x},{y} l14,-16 l12,10 l-8,18 Z" fill="{ICE}" stroke="{BLUE}" stroke-width="2.4"></path>' for i, (x, y) in enumerate(((530, 222), (538, 168), (566, 134), (536, 262), (612, 112))))
    return (nose(0) + f'<path d="M84,206 C100,150 200,134 320,130" stroke="{HOT}" stroke-width="7" fill="none" class="wx-glow"></path><path d="M84,206 C98,262 200,280 320,283" stroke="{HOT}" stroke-width="7" fill="none" class="wx-glow"></path>'
            f'{jets}<circle cx="200" cy="206" r="22" fill="{HOT}" stroke="{N}" stroke-width="3"></circle>{drip}'
            + nose(490) + f'<path class="wx-boot" d="{boot}" stroke="{N}" stroke-width="12" fill="none" stroke-linecap="round"></path>{shards}')


def gate():
    """A high-wing turboprop in the snow, with a truck spraying fluid on its wing."""
    rnd = random.Random(8)
    snow = ''.join(f'<circle class="wx-snow" style="animation-delay: {-rnd.uniform(0, 5):.1f}s" cx="{rnd.uniform(0, 1000):.0f}" cy="{rnd.uniform(-40, 340):.0f}" r="{rnd.uniform(2.4, 4.4):.1f}" fill="#FFFFFF"></circle>' for _ in range(60))
    w = lambda x, y, r: f'<circle cx="{x}" cy="{y}" r="{r}" fill="#2A333A" stroke="{N}" stroke-width="2"></circle><circle cx="{x}" cy="{y}" r="{r * .4:.0f}" fill="{GREY}"></circle>'
    return (f'<rect x="0" y="366" width="1000" height="74" fill="#E3E9EB"></rect>'
            f'<path d="M84,208 L60,96 H104 L160,200 Z" fill="{FIN}" stroke="{N}" stroke-width="2.4"></path><path d="M40,98 H124" stroke="{N}" stroke-width="8" stroke-linecap="round"></path>'
            f'<path d="M60,216 C110,200 160,198 220,198 H500 C548,198 584,222 592,252 C586,280 548,290 500,290 H260 C180,288 110,250 60,230 Z" fill="{SKIN}" stroke="{N}" stroke-width="3"></path>'
            f'<path d="M540,212 L568,230 L560,242 L530,236 Z" fill="{FIN}"></path>' + ''.join(f'<rect x="{x}" y="226" width="10" height="16" rx="4" fill="{FIN}"></rect>' for x in range(190, 510, 28))
            + f'<path d="M270,192 H420 L408,206 H262 Z" fill="{WING}" stroke="{N}" stroke-width="2.4"></path><path d="M300,200 H460 C476,206 476,228 460,234 H330 Z" fill="{NAC}" stroke="{N}" stroke-width="2.4"></path><path d="M474,160 V274" stroke="{N}" stroke-width="7" stroke-linecap="round"></path>'
            f'<path d="M340,288 V340 M520,288 V342" stroke="{GREY}" stroke-width="8"></path>{w(340, 348, 18)}{w(520, 352, 14)}'
            # the truck
            f'<path d="M720,292 H850 V346 H720 Z" fill="{YELLOW}" stroke="{N}" stroke-width="3"></path><path d="M850,300 H896 L912,324 V346 H850 Z" fill="{SKIN}" stroke="{N}" stroke-width="3"></path>{w(752, 350, 17)}{w(884, 350, 17)}'
            f'<path d="M780,292 L700,176 L606,120" stroke="{GREY}" stroke-width="10" fill="none" stroke-linejoin="round" stroke-linecap="round"></path><rect x="590" y="104" width="34" height="32" rx="5" fill="{ORANGE}" stroke="{N}" stroke-width="2.4"></rect>'
            + ''.join(f'<path class="flow wx-spray" d="M590,124 Q500,{122 + i * 8} {430 - i * 34},{184 + i * 4}" stroke="{ORANGE}" stroke-width="4" fill="none"></path>' for i in range(4)) + snow)


def storm():
    rnd = random.Random(2)
    rain = ''.join(f'<path class="wx-rain" style="animation-delay: {-rnd.uniform(0, 1):.2f}s" d="M{x:.0f},{y:.0f} l-7,26" stroke="{BLUE}" stroke-width="3" stroke-linecap="round"></path>' for x, y in ((rnd.uniform(745, 965), rnd.uniform(222, 360)) for _ in range(30)))
    dark = lambda x, y, s: cloud(x, y, s).replace('#FFFFFF', STORM).replace('fill-opacity=".85"', 'fill-opacity=".96"')
    return (dark(700, 150, 2.9) + dark(770, 110, 3) + dark(690, 206, 3.4)
            + f'<g class="wx-s5">{rain}<path d="M566,224 L704,166 V280 Z" fill="{GREEN}" opacity=".25"></path>'
            + ''.join(f'<path class="wx-beam" style="animation-delay: {i * .5}s" d="M{600 + i * 40},{210 - i * 16} Q{612 + i * 43},224 {600 + i * 40},{238 + i * 16}" stroke="{GREEN}" stroke-width="4" fill="none"></path>' for i in range(3))
            + f'<path class="flow" d="M574,206 C660,40 840,10 1000,26" stroke="{ORANGE}" stroke-width="4" fill="none"></path></g>'
            f'<g transform="translate(-90,20) scale(.85)">{airliner()}</g>'
            f'<g class="wx-s6"><path class="wx-bolt" d="M800,200 L724,186 L742,206 L652,204 L670,220 L562,224" stroke="{YELLOW}" stroke-width="6" fill="none" stroke-linejoin="round"></path>'
            f'<path class="flow" d="M560,222 C530,196 500,180 470,180 H200 C160,181 120,190 84,204" stroke="{YELLOW}" stroke-width="6" fill="none"></path><path class="wx-bolt" d="M80,208 L58,262 L78,262 L46,322 L66,322 L38,400" stroke="{YELLOW}" stroke-width="6" fill="none" stroke-linejoin="round"></path></g>')


def svg():
    o = [sky(), f'<g class="wx-wing">{wing()}</g>', f'<g class="wx-s3">{keep_off()}</g>', f'<g class="wx-s4">{gate()}</g>', f'<g class="wx-storm">{storm()}</g>']
    L = [(160, 60, 'middle', 1, .4, 'drops'), (812, 222, 'middle', 1, 1.4, 'freeze'),
         (560, 24, 'middle', 2, .4, 'rough'), (560, 258, 'middle', 2, 1.2, 'less'),
         (240, 92, 'middle', 3, .4, 'hot'), (730, 92, 'middle', 3, 1.2, 'boots'), (240, 330, 'middle', 3, .8, 'jet'), (730, 330, 'middle', 3, 1.6, 'prop'),
         (330, 64, 'middle', 4, .4, 'fluid'), (500, 418, 'middle', 4, 1.4, 'time'),
         (300, 348, 'middle', 5, .4, 'radar'), (560, 30, 'middle', 5, 1.4, 'round'),
         (330, 136, 'middle', 6, .4, 'skin'), (330, 348, 'middle', 6, 1.4, 'safe')]
    o.append(labels('wx', L, {'jet': 'sm', 'prop': 'sm'}))
    return wrap_svg(''.join(o))


S = '.an.an-wx'
CSS = ''.join([
    step_css(S, 6),
    show_css(S, 'wx-wing', [1, 2]), show_css(S, 'wx-s1', [1]), show_css(S, 'wx-s2', [2]), show_css(S, 'wx-s3', [3]), show_css(S, 'wx-s4', [4]), show_css(S, 'wx-storm', [5, 6]), show_css(S, 'wx-s5', [5]), show_css(S, 'wx-s6', [6]),
    f'{S} .wx-drop{{animation:wx-drop 3s linear infinite}}@keyframes wx-drop{{0%{{transform:none;opacity:0}}10%{{opacity:1}}88%{{opacity:1}}100%{{transform:translateX(275px);opacity:0}}}}',
    f'{S} .wx-ice{{opacity:0;transform-box:view-box;transform-origin:520px 210px}}{S}.r1 .wx-ice{{opacity:1}}{S}.c1 .wx-ice{{animation:wx-ice 6s ease-out both}}@keyframes wx-ice{{0%,10%{{opacity:0;transform:scale(.9)}}30%{{opacity:.8}}100%{{opacity:1;transform:none}}}}',
    f'{S} .wx-curl{{transform-box:fill-box;transform-origin:50% 50%;animation:wx-curl 1.8s linear infinite}}@keyframes wx-curl{{0%{{transform:translateX(-14px) rotate(-30deg);opacity:0}}40%{{opacity:1}}100%{{transform:translateX(34px) rotate(60deg);opacity:0}}}}',
    f'{S} .wx-glow{{animation:wx-glow 2s ease-in-out infinite alternate}}@keyframes wx-glow{{from{{opacity:.5}}to{{opacity:1}}}}',
    f'{S} .wx-drip{{animation:wx-drip 2s ease-in infinite}}@keyframes wx-drip{{0%{{transform:none;opacity:0}}20%{{opacity:1}}100%{{transform:translate(50px,40px);opacity:0}}}}',
    f'{S} .wx-boot{{animation:wx-boot 4s ease-in-out infinite}}@keyframes wx-boot{{0%,40%,100%{{stroke-width:12}}55%,75%{{stroke-width:28}}}}',
    f'{S} .wx-shard{{animation:wx-shard 4s ease-out infinite}}@keyframes wx-shard{{0%{{opacity:0;transform:none}}15%,52%{{opacity:1;transform:none}}85%,100%{{opacity:0;transform:translate(-60px,26px)}}}}',
    f'{S} .wx-snow{{animation:wx-snow 5s linear infinite}}@keyframes wx-snow{{0%{{transform:translateY(-30px);opacity:0}}12%,85%{{opacity:1}}100%{{transform:translate(-30px,90px);opacity:0}}}}',
    f'{S} .wx-rain{{animation:wx-rain .8s linear infinite}}@keyframes wx-rain{{from{{transform:translate(6px,-22px);opacity:.2}}50%{{opacity:1}}to{{transform:translate(-8px,30px);opacity:.1}}}}',
    f'{S} .wx-beam{{animation:wx-beam 1.5s ease-in-out infinite}}@keyframes wx-beam{{0%,100%{{opacity:.2}}40%{{opacity:1}}}}',
    # one slow, soft glow rather than a hard flash
    f'{S} .wx-bolt{{animation:wx-bolt 4s ease-in-out infinite}}@keyframes wx-bolt{{0%,100%{{opacity:.5}}25%,55%{{opacity:1}}}}',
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
          "wx_skin: t('The current stays in the skin'), wx_safe: t('Safe inside')")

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
