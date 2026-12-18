"""How it works: pressurisation (an-press). On the left, the air thinning with height up to cruising altitude; on the
right, a cross-section of the cabin: air pumped in through the packs, let out through the outflow valve, the fuselage
pushed outwards like a balloon, and the oxygen masks if the pressure is lost.

    python3 tools/drawings/lesson_press.py
"""
import math
import random

from lessonkit import N, SKIN, WING, FIN, AIR, BLUE, RUST, YELLOW, GROUND, GREY, sky, labels, keep, step_css, side_plane, arrow, wrap_svg, install

KM = lambda km: 410 - km * 29          # height scale of the left column
CX, CY, R = 650, 226, 170               # the cabin cross-section
FLOOR = 270
SEATS = [540, 576, 612, 688, 724, 760]


def dots(seed, n, inside, p=lambda x, y: 1.0, r=2.2, col=AIR):
    rnd = random.Random(seed)
    out = []
    while len(out) < n:
        x, y = rnd.uniform(0, 1000), rnd.uniform(0, 440)
        if inside(x, y) and rnd.random() < p(x, y):
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{col}"></circle>')
    return ''.join(out)


def in_cabin(x, y):
    return math.hypot(x - CX, y - CY) < R - 12 and y < FLOOR - 4


def outside(x, y):
    return x > 320 and math.hypot(x - CX, y - CY) > R + 12 and y < 430


def svg():
    a = math.radians(35)
    vx, vy = CX + R * math.cos(a), CY + R * math.sin(a)
    o = [sky(),
         f'<rect x="0" y="410" width="310" height="30" fill="{GROUND}"></rect>',
         f'<path d="M30,410 L105,250 L150,{KM(8.8):.0f} L196,262 L270,410 Z" fill="#B7C2BC" stroke="{N}" stroke-width="1.6"></path>'
         f'<path d="M134,190 L150,{KM(8.8):.0f} L166,192 L156,184 L146,194 Z" fill="#FFFFFF"></path>',
         dots(1, 120, lambda x, y: 8 < x < 302 and 40 < y < 406, lambda x, y: math.exp(-(410 - y) / 29 / 7)),
         ''.join(f'<path d="M300,{KM(k):.0f} H310" stroke="{N}" stroke-width="1.4"></path><text x="296" y="{KM(k) + 5:.0f}" text-anchor="end" class="sm">{k} km</text>' for k in (0, 4, 8, 12)),
         f'<g class="pr-plane">{side_plane(s=.9)}</g>',
         '<path d="M318,20 V430" stroke="#FFFFFF" stroke-width="2" opacity=".8"></path>',
         dots(2, 34, outside),
         # the cabin
         f'<g class="pr-skin"><circle cx="{CX}" cy="{CY}" r="{R}" fill="{SKIN}" stroke="{N}" stroke-width="8"></circle>',
         ''.join(f'<rect x="{x - 5}" y="{CY - 22}" width="10" height="26" rx="5" fill="{WING}" stroke="{N}" stroke-width="1.4"></rect>' for x in (CX - R + 16, CX + R - 26)),
         f'<path d="M{CX - 164},{FLOOR} H{CX + 164}" stroke="{N}" stroke-width="4"></path>',
         f'<path d="M{CX - 120},{FLOOR + 20} H{CX + 120} V{FLOOR + 76} H{CX - 120} Z" fill="#E6E2D6" stroke="{GREY}" stroke-width="1.4"></path>',
         f'<path d="M512,128 C530,108 560,100 604,98 V146 H520 Z M788,128 C770,108 740,100 696,98 V146 H780 Z" fill="{WING}" stroke="{N}" stroke-width="1.6"></path>',
         f'<g class="pr-air">{dots(3, 70, in_cabin)}</g>',
         ''.join(f'<circle cx="{x}" cy="212" r="10" fill="{GREY}"></circle><rect x="{x - 15}" y="226" width="30" height="40" rx="5" fill="{FIN}" opacity=".85"></rect>' for x in SEATS),
         '</g>',
         # step 2: air from the packs
         f'<g class="k2"><rect x="{CX - 46}" y="{FLOOR + 30}" width="92" height="36" rx="6" fill="{BLUE}" fill-opacity=".25" stroke="{BLUE}" stroke-width="2"></rect>'
         f'<path class="flow" d="M330,{FLOOR + 48} H{CX - 46}" stroke="{BLUE}" stroke-width="3" fill="none"></path>'
         + ''.join(f'<path class="flow" d="M{CX + s * 40},{FLOOR + 30} C{CX + s * 110},{FLOOR + 30} {CX + s * 146},{FLOOR - 40} {CX + s * 136},{140}" stroke="{BLUE}" stroke-width="3" fill="none"></path>' for s in (-1, 1))
         + ''.join(f'<g class="pr-in">{arrow(x, 150, x, 186, color=BLUE, w=2.6, head=8)}</g>' for x in (560, 740)) + '</g>',
         # step 3: the outflow valve
         f'<g class="k3"><g class="pr-valve" style="transform-origin: {vx:.0f}px {vy:.0f}px"><path d="M{vx - 16:.0f},{vy - 2:.0f} L{vx + 14:.0f},{vy + 4:.0f}" stroke="{RUST}" stroke-width="7" stroke-linecap="round"></path></g>'
         f'<path class="flow" d="M{vx - 60:.0f},{vy - 40:.0f} L{vx + 70:.0f},{vy + 50:.0f}" stroke="{BLUE}" stroke-width="3" fill="none"></path></g>',
         # step 4: pushing outwards
         '<g class="k4">' + ''.join(arrow(CX + 120 * math.cos(math.radians(d)), CY + 120 * math.sin(math.radians(d)),
                                          CX + 196 * math.cos(math.radians(d)), CY + 196 * math.sin(math.radians(d)), color=RUST, w=3.4, head=11)
                                    for d in (-150, -115, -65, -30, 0, 180, 30, 150)) + '</g>',
         # step 5: oxygen masks
         '<g class="pr-masks">' + ''.join(f'<path d="M{x},146 V190" stroke="{N}" stroke-width="1.2"></path><path d="M{x - 8},190 H{x + 8} L{x + 6},202 H{x - 6} Z" fill="{YELLOW}" stroke="{N}" stroke-width="1.2"></path>' for x in SEATS) + '</g>',
         keep('pr', 150, 138, 'middle', 1, 'mtn', 'sm'), keep('pr', CX, FLOOR + 98, 'middle', 2, 'packs'), keep('pr', 992, vy + 66, 'end', 3, 'valve')]
    L = [(150, 30, 'middle', 1, .6, 'thin'), (150, 54, 'middle', 1, 1.6, 'cold'), (CX, 32, 'middle', 2, 1.4, 'in'),
         (CX, 32, 'middle', 3, 1.4, 'cab'), (CX, 32, 'middle', 4, 1, 'push'), (CX, 32, 'middle', 5, 1.2, 'masks')]
    o.append(labels('pr', L))
    return wrap_svg(''.join(o))


S = '.an.an-press'
CSS = ''.join([
    step_css(S, 5),
    f'{S} .pr-plane{{transform-box:view-box;transform-origin:0 0;transform:translate(150px,{KM(11):.0f}px);transition:transform 3s ease-in-out}}',
    f'{S}.r5 .pr-plane{{transform:translate(256px,{KM(3):.0f}px) rotate(14deg)}}{S}.r5 .k4{{opacity:0;transition:opacity 1s}}',
    f'{S} .pr-in{{animation:pr-in 1.4s ease-in infinite}}@keyframes pr-in{{from{{transform:translateY(-10px);opacity:0}}40%{{opacity:1}}to{{transform:translateY(12px);opacity:0}}}}',
    f'{S} .pr-valve{{transform-box:view-box;animation:pr-valve 3s ease-in-out infinite}}@keyframes pr-valve{{0%,100%{{transform:rotate(10deg)}}50%{{transform:rotate(-28deg)}}}}',
    f'{S} .pr-skin{{transform-box:view-box;transform-origin:{CX}px {CY}px}}{S}.c4 .pr-skin{{animation:pr-skin 2.4s ease-in-out infinite}}@keyframes pr-skin{{50%{{transform:scale(1.02)}}}}',
    f'{S} .pr-air{{transition:opacity 1.5s}}{S}.r5 .pr-air{{opacity:.2}}',
    f'{S} .pr-masks{{opacity:0}}{S}.r5 .pr-masks{{opacity:1}}{S}.c5 .pr-masks{{animation:pr-masks 1s .6s ease-out both}}@keyframes pr-masks{{from{{transform:translateY(-40px);opacity:0}}to{{transform:none;opacity:1}}}}',
])

ENTRY = """{ id: 'press', cls: 'an-press', ms: 9000, words: ['pressurisation', 'packs', 'cabin-altitude', 'outflow-valve', 'bulkhead'], title: t('Air to breathe up high'), steps: [
      [t('Thin air'), t('At a cruising height of 11 km the air is thin and cold: about a quarter of the pressure at sea level and around −55 °C. Higher than the tallest mountains, it is far too thin to breathe for long.')],
      [t('Pumping air in'), t('So the cabin is filled with air. It comes from the engines, or from electric compressors on some aircraft, and the packs cool and clean it before it flows in through outlets above the seats. All the air in the cabin is changed every few minutes.')],
      [t('The outflow valve'), t('A valve near the tail lets air out all the time. By opening and closing it, the system holds the cabin at the pressure of a town about 2,400 m up rather than at sea level, which eases the load on the fuselage. That is why your ears pop on the way up and down.')],
      [t('A metal balloon'), t('With more pressure inside than out, the fuselage is pushed outwards like a balloon, with about 5 tonnes on every square metre of skin. The round shape, the frames and the pressure bulkhead at the back are built to take this on every flight.')],
      [t('If the pressure is lost'), t('If the cabin loses its pressure, oxygen masks drop from above the seats: put yours on before helping others. The pilots put on their own masks and descend quickly to about 3 km, where the air is thick enough to breathe.')]] },"""

LABELS = ("pr_mtn: t('Highest mountains: about 8.8 km'), pr_thin: t('11 km: a quarter of the air pressure'), pr_cold: t('About −55 °C outside'), "
          "pr_packs: t('Packs'), pr_in: t('Cooled, clean air flows in'), pr_valve: t('Outflow valve'), pr_cab: t('Cabin kept at about 2,400 m'), "
          "pr_push: t('About 5 tonnes on every square metre'), pr_masks: t('Masks drop, the pilots descend fast')")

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
