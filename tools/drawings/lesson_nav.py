"""How it works: finding the way (an-nav). A map seen from above: a route of waypoints, a crosswind that makes heading
and track differ, satellites and the inertial system telling the aircraft where it is, and the ILS beams that guide
it down to the runway.

    python3 tools/drawings/lesson_nav.py
"""
import math

from lessonkit import N, BLUE, ORANGE, RUST, GREY, AIR, FIN, labels, step_css, top_plane, side_plane, arrow, wrap_svg, install

W1, W2, W3, T = (90, 360), (330, 170), (610, 230), (840, 320)
NAMES = ['ODRAK', 'BELVO', 'KAROS']


def bearing(a, b):
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))


def mid(a, b, f=.5):
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)


B1, B2, B3 = bearing(W1, W2), bearing(W2, W3), bearing(W3, T)
CRAB = 14                                       # the wind comes from the north: the nose points a little left of the track
d = ((T[0] - W3[0]), (T[1] - W3[1]))
u = (d[0] / math.hypot(*d), d[1] / math.hypot(*d))
R2 = (T[0] + 90 * u[0], T[1] + 90 * u[1])      # far end of the runway, where the localizer stands


def rot(v, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def satellite(x, y):
    return (f'<g transform="translate({x},{y})"><rect x="-7" y="-7" width="14" height="14" rx="2" fill="#F7F5EF" stroke="{N}" stroke-width="1.6"></rect>'
            f'<rect x="-31" y="-5" width="20" height="10" fill="{BLUE}" stroke="{N}" stroke-width="1.2"></rect><rect x="11" y="-5" width="20" height="10" fill="{BLUE}" stroke="{N}" stroke-width="1.2"></rect></g>')


def tri(x, y):
    return f'<path d="M{x},{y - 9} L{x + 8},{y + 6} L{x - 8},{y + 6} Z" fill="#FFFFFF" stroke="{N}" stroke-width="2"></path>'


P3 = mid(W2, W3)
GS0, GS1 = (60, 318), (300, 404)                # the glide slope in the side-view inset


def svg():
    a, b = rot((-u[0], -u[1]), 4), rot((-u[0], -u[1]), -4)
    wedge = f'M{R2[0]:.1f},{R2[1]:.1f} L{R2[0] + 430 * a[0]:.1f},{R2[1] + 430 * a[1]:.1f} L{R2[0] + 430 * b[0]:.1f},{R2[1] + 430 * b[1]:.1f} Z'
    gs_a = math.degrees(math.atan2(GS1[1] - GS0[1], GS1[0] - GS0[0]))
    o = ['<rect x="0" y="0" width="1000" height="440" fill="#E7EDE4"></rect>',
         '<path d="M640,0 C700,40 760,30 800,70 C850,120 930,110 1000,150 V0 Z" fill="#CFE0EA"></path>',
         ''.join(f'<path d="M{x},0 V440" stroke="#FFFFFF" stroke-width="1.2" opacity=".7"></path>' for x in range(100, 1000, 100)),
         ''.join(f'<path d="M0,{y} H1000" stroke="#FFFFFF" stroke-width="1.2" opacity=".7"></path>' for y in range(80, 440, 80)),
         f'<path class="o4" d="{wedge}" fill="{BLUE}" fill-opacity=".16" stroke="{BLUE}" stroke-width="1.6" style="--d: .6s"></path>',
         f'<path d="M{W1[0]},{W1[1]} L{W2[0]},{W2[1]} L{W3[0]},{W3[1]} L{T[0]},{T[1]}" stroke="{N}" stroke-width="2.6" fill="none" stroke-dasharray="1 0"></path>',
         f'<path class="o2" d="M{W2[0]},{W2[1]} L{W3[0]},{W3[1]}" stroke="{ORANGE}" stroke-width="5" fill="none" stroke-linecap="round"></path>',
         f'<path d="M{T[0]:.1f},{T[1]:.1f} L{R2[0]:.1f},{R2[1]:.1f}" stroke="{N}" stroke-width="14" stroke-linecap="butt"></path>'
         f'<path d="M{T[0] + 8 * u[0]:.1f},{T[1] + 8 * u[1]:.1f} L{R2[0] - 8 * u[0]:.1f},{R2[1] - 8 * u[1]:.1f}" stroke="#FFFFFF" stroke-width="1.6" stroke-dasharray="7 6"></path>',
         ''.join(tri(*w) + f'<text x="{w[0] + 14}" y="{w[1] + 22}" class="sm">{n}</text>' for w, n in zip((W1, W2, W3), NAMES)),
         # step 2: wind from the north
         '<g class="o2">' + ''.join(f'<g class="nv-wind" style="animation-delay: {i * -0.5}s">{arrow(x, 24, x, 80, color=AIR, w=3, head=10)}</g>' for i, x in enumerate((420, 520, 620, 720, 820))) + '</g>',
         # step 3: satellites and their signals
         '<g class="o3">' + ''.join(f'<path class="flow" d="M{x},{y} L{P3[0]:.1f},{P3[1]:.1f}" stroke="{BLUE}" stroke-width="2" fill="none"></path>' for x, y in ((230, 56), (520, 40), (800, 60)))
         + ''.join(satellite(x, y) for x, y in ((230, 56), (520, 40), (800, 60)))
         + f'<circle class="nv-fix" cx="{P3[0]:.1f}" cy="{P3[1]:.1f}" r="40" fill="none" stroke="{RUST}" stroke-width="2.4"></circle></g>',
         # step 4: the glide slope seen from the side
         f'<g class="o4" style="--d: 1.4s"><rect x="30" y="282" width="320" height="140" rx="12" fill="#FFFFFF" stroke="{GREY}" stroke-width="1.4"></rect>'
         f'<path d="M44,406 H336" stroke="{N}" stroke-width="2"></path><path d="M290,406 H336" stroke="{N}" stroke-width="7"></path>'
         f'<path d="M{GS0[0]},{GS0[1]} L{GS1[0]},{GS1[1]}" stroke="{BLUE}" stroke-width="2.2" stroke-dasharray="7 5"></path>'
         f'<g class="nv-gs"><g transform="rotate({gs_a:.1f})">{side_plane(s=.7)}</g></g></g>',
         '<g class="nv-plane">', top_plane(s=1.05),
         f'<g class="o2"><path d="M0,-34 V-190" stroke="{BLUE}" stroke-width="2.6" stroke-dasharray="8 6"></path></g>', '</g>']
    L = [(500, 108, 'middle', 1, 1, 'wp'),
         (480, 128, 'middle', 2, 1.2, 'hdg'), (440, 292, 'middle', 2, 1.8, 'trk'), (840, 56, 'start', 2, .6, 'wind'),
         (520, 100, 'middle', 3, 1, 'gps'), (P3[0], P3[1] + 98, 'middle', 3, 1.8, 'ins'),
         (640, 400, 'middle', 4, 1, 'loc'), (190, 304, 'middle', 4, 1.8, 'gs')]
    o.append(labels('nv', L))
    return wrap_svg(''.join(o))


def tr(p, deg):
    return f'translate({p[0]:.1f}px,{p[1]:.1f}px) rotate({deg:.1f}deg)'


S = '.an.an-nav'
CSS = ''.join([
    step_css(S, 4),
    f'{S} .nv-plane,{S} .nv-gs{{transform-box:view-box;transform-origin:0 0}}',
    # where the aircraft stands without motion, and how it moves while each step is current
    f'{S}.r1 .nv-plane{{transform:{tr(mid(W1, W2), B1)}}}{S}.r2 .nv-plane{{transform:{tr(mid(W2, W3), B2 - CRAB)}}}',
    f'{S}.r3 .nv-plane{{transform:{tr(P3, B2)}}}{S}.r4 .nv-plane{{transform:{tr(mid(W3, T), B3)}}}',
    f'{S}.c1 .nv-plane{{animation:nv-route 9s linear infinite}}@keyframes nv-route{{0%{{transform:{tr(W1, B1)}}}45%{{transform:{tr(W2, B1)}}}52%{{transform:{tr(W2, B2)}}}100%{{transform:{tr(W3, B2)}}}}}',
    f'{S}.c2 .nv-plane{{animation:nv-crab 7s linear infinite}}@keyframes nv-crab{{from{{transform:{tr(W2, B2 - CRAB)}}}to{{transform:{tr(W3, B2 - CRAB)}}}}}',
    f'{S}.c4 .nv-plane{{animation:nv-final 7s linear infinite}}@keyframes nv-final{{from{{transform:{tr(W3, B3)}}}to{{transform:{tr(T, B3)}}}}}',
    f'{S} .nv-gs{{transform:translate({GS0[0]}px,{GS0[1] - 6}px)}}{S}.c4 .nv-gs{{animation:nv-gs 7s linear infinite}}@keyframes nv-gs{{from{{transform:translate({GS0[0]}px,{GS0[1] - 6}px)}}to{{transform:translate({GS1[0] - 30}px,{GS1[1] - 17}px)}}}}',
    f'{S} .nv-wind{{animation:nv-wind 2s linear infinite}}@keyframes nv-wind{{from{{transform:translateY(-14px);opacity:0}}30%{{opacity:1}}to{{transform:translateY(22px);opacity:0}}}}',
    f'{S} .nv-fix{{transform-box:fill-box;transform-origin:50% 50%;animation:nv-fix 1.8s ease-out infinite}}@keyframes nv-fix{{from{{transform:scale(.3);opacity:1}}to{{transform:scale(1.3);opacity:0}}}}',
])

ENTRY = """{ id: 'nav', cls: 'an-nav', ms: 9000, words: ['waypoint', 'heading-track', 'ils', 'avionics'], title: t('Finding the way'), steps: [
      [t('Waypoints'), t('Airliners fly along routes made of waypoints: named points on the map, joined by straight legs like a dot-to-dot. The pilots load the route into the flight computer, which then steers the aircraft from one to the next.')],
      [t('Heading and track'), t('In a crosswind the aircraft points a little into the wind, so it does not drift off the line. Its heading, where the nose points, then differs from its track, the line it really follows over the ground.')],
      [t('Where am I?'), t('The aircraft knows its position from satellites (GPS), to within a few metres, and from its inertial system: gyros and accelerometers that feel every movement and need no outside help at all. Each one checks the other.')],
      [t('The ILS'), t('In cloud or fog, an instrument landing system guides the aircraft down. One radio beam, the localizer, lines it up with the runway; another, the glide slope, keeps it on a path about 3 degrees steep. Many airliners can even land themselves this way.')]] },"""

LABELS = ("nv_wp: t('Waypoints joined by straight legs'), nv_hdg: t('Heading: where the nose points'), nv_trk: t('Track: where it really goes'), "
          "nv_wind: t('Wind'), nv_gps: t('Satellites: GPS position'), nv_ins: t('Inertial: gyros feel every move'), "
          "nv_loc: t('Localizer: left and right'), nv_gs: t('Glide slope: about 3 degrees')")

TERMS = [
    ('waypoint', 'Systems', 'Waypoint', 'A named point on the map, often five letters long like a made-up word, that routes are built from. The flight computer flies the aircraft from one waypoint to the next.', None, ['waypoint', 'waypoints']),
    ('heading-track', 'Directions', 'Heading and track', 'Heading is where the nose points; track is the path the aircraft really makes over the ground. In a crosswind they differ, and the aircraft flies a little crabbed into the wind.', None, ['heading', 'crabbed']),
    ('ils', 'Airport and safety', 'Instrument landing system (ILS)', 'Radio beams from the runway that guide an aircraft down in cloud or fog. The localizer shows left and right of the centre line, the glide slope above or below a path about 3 degrees steep.', None, ['ILS', 'instrument landing system', 'localizer', 'glide slope']),
]
DEEP = r"""{
      eqs: [
        ['a = sin^2(Δφ ÷ 2) + cos φ_{1} cos φ_{2} sin^2(Δλ ÷ 2)', t('Great-circle distance, step 1'), t('a equals sine squared of delta phi over 2, plus cosine phi 1 times cosine phi 2 times sine squared of delta lambda over 2'),
          t('The haversine formula. The shortest way between two places on a sphere is part of a great circle, a circle with the same centre as the Earth. This first step works out a number between 0 and 1 from the two latitudes and longitudes.')],
        ['d = 2 R asin(√a)', t('Great-circle distance, step 2'), t('d equals 2 R times the arcsine of the square root of a'),
          t('The second step turns that number into a distance along the Earth’s surface. On a flat map the great circle looks curved, and its course changes along the way.')],
        ['sin WCA = W sin(θ_{w} − TC) ÷ TAS', t('The wind triangle: the correction'), t('sine of W C A equals W times sine of theta w minus T C, divided by T A S'),
          t('To stay on its course in a crosswind the aircraft points a little into the wind. Heading = TC + WCA.')],
        ['GS = TAS cos WCA − W cos(θ_{w} − TC)', t('The wind triangle: the ground speed'), t('G S equals T A S times cosine W C A minus W times cosine of theta w minus T C'),
          t('A headwind slows the aircraft over the ground and a tailwind speeds it up. The airspeed stays the same.')],
        ['y ≈ d × ε ÷ 60', t('The 1-in-60 rule'), t('y is about d times epsilon divided by 60'),
          t('Fly 1° off course and after 60 NM you are about 1 NM off to the side. Pilots use it to work out corrections in their heads.')],
        ['h = d tan 3°', t('The 3° glide path'), t('h equals d times the tangent of 3 degrees'),
          t('On an ILS approach the aircraft is about 318 ft above the runway for every nautical mile, which pilots round to 300. The rate of descent in feet per minute is about 5 times the ground speed in knots.')]],
      sym: [['φ', t('Latitude'), '°'], ['λ', t('Longitude'), '°'], ['R', t('Radius of the Earth, 6,371 km'), 'm'], ['d', t('Distance'), 'm, NM'], ['a', t('An in-between value, from 0 to 1'), '–'],
        ['TC', t('True course: the direction of the line on the map'), '°'], ['WCA', t('Wind correction angle'), '°'], ['θ_{w}', t('Direction the wind blows from'), '°'], ['W', t('Wind speed'), 'kt'],
        ['TAS', t('True airspeed'), 'kt'], ['GS', t('Ground speed'), 'kt'], ['y', t('Distance off course, to the side'), 'NM'], ['ε', t('Course error'), '°'], ['h', t('Height above the runway'), 'ft']],
      exH: t('Worked example: Istanbul to Amsterdam'),
      ex: [t('Istanbul Airport lies at about 41.3° N, 28.8° E, and Amsterdam Schiphol at about 52.3° N, 4.8° E. The great circle between them is 2,184 km (1,179 NM) long, and the course at the start is about 312°.'),
        t('The aircraft cruises at a true airspeed of 450 kt, with the wind from 270° at 80 kt: sin WCA = 80 × sin(270° − 312°) ÷ 450, so WCA ≈ −6.8°. The heading is about 305°: the nose points 7° left of the course.'),
        t('Ground speed: GS = 450 × cos 6.8° − 80 × cos 42° ≈ 447 − 59 ≈ 387 kt. Most of the wind blows against the aircraft.'),
        t('The flight takes about 3 h 3 min in the air instead of 2 h 37 min with no wind. That is the cruise only; with taxiing, climb and descent the real flight is longer.'),
        t('Along a great circle the course slowly changes, and real routes follow airways from waypoint to waypoint, so the distance flown is a little longer than 2,184 km.')],
      calc: { note: t('Change the airspeed, the course and the wind. The values start at the worked example; the time is for the Istanbul–Amsterdam distance.'),
        inputs: [{ k: 'tas', label: t('True airspeed'), min: 100, max: 550, step: 5, val: 450, unit: 'kt' },
          { k: 'tc', label: t('Course'), min: 0, max: 359, step: 1, val: 312, unit: 'hdg' },
          { k: 'wd', label: t('Wind from'), min: 0, max: 355, step: 5, val: 270, unit: 'hdg' },
          { k: 'ws', label: t('Wind speed'), min: 0, max: 150, step: 5, val: 80, unit: 'kt' }],
        run: (x, U) => { const W = U.P.wind(x.tas, x.tc, x.wd, x.ws), D = U.P.gc(41.275, 28.752, 52.308, 4.764).d;
          if (!W.ok) return { rows: [[t('Heading'), '–'], [t('Wind correction'), '–'], [t('Ground speed'), '–'], [t('Time, Istanbul–Amsterdam'), '–']],
            warn: true, say: t('The wind is too strong to hold this course.') };
          const time = D / (W.gs * 1852 / 3600), calm = D / (x.tas * 1852 / 3600), head = x.ws * Math.cos((x.wd - x.tc) * Math.PI / 180), a = Math.abs(W.wca);
          const corr = a < 0.05 ? '0°' : U.nf(a, 1) + '° ' + (W.wca < 0 ? t('left') : t('right'));
          return { rows: [[t('Heading'), U.hdg(W.hdg)], [t('Wind correction'), corr], [t('Ground speed'), U.nf(W.gs) + ' kt · ' + U.nf(W.gs * 1.852) + ' ' + t('km/h')],
            [t('Time, Istanbul–Amsterdam'), U.hm(time)]], warn: false,
            say: head > 50 ? tf(t('A headwind of {w} kt: the flight takes {m} min longer than with no wind.'), { w: U.nf(head), m: U.nf((time - calm) / 60) })
              : head < -50 ? tf(t('A tailwind of {w} kt: the flight takes {m} min less than with no wind.'), { w: U.nf(-head), m: U.nf((calm - time) / 60) })
              : a < 0.05 ? t('No crosswind: the aircraft points straight along its course.')
              : tf(t('The aircraft points {a}° into the wind to stay on its track.'), { a: U.nf(a, 1) }) }; } },
      src: [[t('FAA: Pilot’s Handbook of Aeronautical Knowledge (FAA-H-8083-25)'), 'https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/phak', t('the chapter on navigation: the wind triangle')],
        [t('FAA: Instrument Flying Handbook (FAA-H-8083-15B)'), 'https://www.faa.gov/sites/faa.gov/files/regulations_policies/handbooks_manuals/aviation/FAA-H-8083-15B.pdf', t('a large PDF; the ILS and the 3° glide path')],
        [t('Movable Type Scripts: Calculate distance and bearing between two latitude/longitude points'), 'https://www.movable-type.co.uk/scripts/latlong.html', t('the haversine formula')]] }"""


QUIZ = r"""[
  [t('What is a waypoint?'), t('A named point on the map that a route is made of.'),
   [t('A radio mast the aircraft must fly over.'), t('A place to refuel.'), t('The centre line of the runway.')],
   t('Routes join waypoints with straight legs, and the flight computer steers from one to the next.'), 1],
  [t('With the wind from the left, where does the nose point?'), t('A little left of the track, into the wind.'),
   [t('Right of the track.'), t('Straight along the track.'), t('Straight into the wind.')],
   t('Pointing slightly into the wind cancels the drift: this is the wind correction angle.'), 2],
  [t('The aircraft flies into a headwind. What changes?'), t('The ground speed falls; the airspeed stays the same.'),
   [t('The airspeed falls.'), t('Nothing.'), t('The aircraft climbs.')],
   t('The wings feel only the air around them; the wind just carries that air over the ground.'), 2],
  [t('How does an airliner know where it is?'), t('From satellites (GPS) and its inertial system, working together.'),
   [t('Only from the compass.'), t('Only from radio beacons.'), t('Air traffic control tells it all the time.')],
   t('GPS is very accurate, and the inertial system keeps working if the satellite signals are lost.'), 3],
  [t('On a 3° glide path, how high is the aircraft 3 NM from the runway?'), t('About 950 ft.'),
   [t('About 3,000 ft.'), t('About 300 ft.'), t('About 9,000 ft.')],
   t('A 3° path drops about 318 ft for each nautical mile: 3 × 318 ≈ 950 ft.'), 4]]"""

if __name__ == '__main__':
    install('nav', svg(), CSS, ENTRY, LABELS, 4, TERMS, DEEP, quiz=QUIZ)
