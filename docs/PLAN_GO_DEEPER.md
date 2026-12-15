# Plan: a "Go deeper" layer for university students

Written 2026-12-08. Nothing here is built yet.

**Goal:** keep the site as it is for high school students and hobbyists, and add an optional layer that
brings the eight How it works lessons up to first-year aerospace engineering level. Each lesson gets the
equations behind it, a worked example with real numbers, a small calculator and sources. A new quiz mode
tests understanding instead of naming parts.

**Rule:** the layer is closed by default and never changes the existing lesson text, so younger readers
see nothing new unless they open it.

## What a reader sees

Under each lesson's step text, a button **Go deeper** (closed by default; the page remembers the choice).
Opened, it shows one panel for the lesson, in four parts:

1. **The equation:** one or two key formulas, written in HTML with `<sub>` and `<sup>` and no maths
   library (the site uses no libraries). Every symbol is listed with its meaning and SI unit.
2. **Worked example:** one real case, step by step, with the numbers rounded sensibly (for example an
   A320-class airliner in cruise).
3. **Try it:** a calculator with two to four sliders and a live result, plus a line saying what the result
   means ("lift is less than the weight: the aircraft would sink"). The sliders have labels and units and
   can be used from the keyboard.
4. **Sources:** two to four references for the topic, with links where they are free to read.

## The eight panels

| Lesson | Equations | Worked example | Calculator |
|---|---|---|---|
| `lift`: How a wing makes lift | L = ½ρV²SC<sub>L</sub>; Bernoulli p + ½ρV² = const; thin-airfoil slope C<sub>L</sub> ≈ 2πα (α in radians) below the stall | A320-class in cruise: W ≈ 70 t, S ≈ 122.6 m², ρ ≈ 0.364 kg/m³ at 11 km (ISA), V ≈ 230 m/s, so C<sub>L</sub> ≈ 0.58 | Speed, height (gives ρ), wing area, C<sub>L</sub> → lift compared with the weight |
| `forces`: The four forces | Steady flight L = W, T = D; climb sin γ = (T − D)/W; drag polar C<sub>D</sub> = C<sub>D0</sub> + C<sub>L</sub>²/(πeAR); lift-to-drag ratio | Climb gradient of a twin jet after take-off | Thrust, drag, weight → climb angle and rate of climb |
| `axes`: Pitch, roll and yaw | Turn: load factor n = 1/cos φ, radius R = V²/(g tan φ), rate ω = g tan φ / V; centre of gravity, neutral point and static margin (described in words) | A 25° bank at 250 kt: n ≈ 1.10, radius and time for a full turn | Bank angle and speed → load factor, radius, seconds for 360° |
| `flaps`: Flaps, slats and spoilers | Stall speed V<sub>S</sub> = √(2W/(ρSC<sub>L,max</sub>)); approach speed ≈ 1.3 V<sub>S</sub> | C<sub>L,max</sub> 1.5 clean → about 2.8 with full flaps: V<sub>S</sub> falls by √(1.5/2.8) ≈ 0.73 | Weight and flap setting → stall speed and approach speed |
| `phases`: From gate to gate | ISA: T = 288.15 − 0.0065h (troposphere), p and ρ with height; Breguet range R = (V/c)(L/D) ln(W<sub>0</sub>/W<sub>1</sub>) | Range of a wide-body with typical L/D, fuel burn and fuel fraction | Breguet: L/D, speed, fuel burn, fuel fraction → range |
| `nav`: Navigation | Great-circle distance (haversine); wind triangle: heading, ground speed, drift angle; 1-in-60 rule | Istanbul to Amsterdam: great-circle distance, then ground speed with a headwind | Airspeed, course, wind direction and speed → heading and ground speed |
| `engines`: Jet engines | Thrust F = ṁ(V<sub>e</sub> − V<sub>0</sub>); propulsive efficiency η<sub>p</sub> = 2/(1 + V<sub>e</sub>/V<sub>0</sub>); bypass ratio | Why a high-bypass turbofan is efficient: the same thrust from more air pushed more slowly | Flight speed and exhaust speed → propulsive efficiency, and thrust per kg/s of air |
| `press`: Cabin pressure | ISA pressure with height; pressure difference Δp; hoop stress σ = Δp·r/t | Narrow-body fuselage: Δp ≈ 0.56 bar, r ≈ 2 m, skin ≈ 1.6 mm → σ ≈ 70 MPa | Cruise height and cabin altitude → Δp and hoop stress |

The calculators use SI units in the working and show speeds in km/h and knots, heights in m and ft.

## Concept quiz

A new question type in the quiz, **Why and how**, next to the existing part questions:

- Five multiple-choice questions per lesson, so 40 in all. Each wrong answer is a common misconception
  (for example "the air on top must meet the air underneath at the trailing edge").
- After answering, a one-line explanation, with a link to the lesson step.
- With Go deeper open, about 15 numeric questions ("Double the speed: how much more lift?") built from the
  same equations.

## Sources (to check, and link where free, when building)

- FAA, *Pilot's Handbook of Aeronautical Knowledge* (FAA-H-8083-25), and *Airplane Flying Handbook* (FAA-H-8083-3): free.
- NASA Glenn Research Center, *Beginner's Guide to Aeronautics*: free, good for the lift and engine panels.
- ICAO, *Manual of the ICAO Standard Atmosphere* (Doc 7488): the source of the ISA numbers.
- J. D. Anderson, *Introduction to Flight*: the standard first-year textbook (not free).

Before citing, check each title, number and link. Cite only what the panel actually uses.

## How to build it

- **Data:** each lesson script (`tools/drawings/lesson_*.py`) gets a `DEEP` block next to `ENTRY`: equation
  HTML, symbols, example steps, calculator spec (inputs with min, max, step and unit; one result function)
  and sources. `lessonkit.install()` writes it into the lesson's `lessonsData()` entry as `deep: {...}`.
- **Calculators:** one small shared renderer in the app reads the spec, so each lesson only adds its formula
  and labels. Every formula gets a node test against the worked example (the scratch harness style used for
  `model3d.js`), so the numbers on the page and in the calculator agree.
- **Text:** all words go through `t()` and `tools/i18n` like the rest, so TR, NL and DE come with each batch.
  Check Turkish terms against the DHMİ aviation dictionary in the project root. Equations and units need no
  translation.
- **Style:** plain language first, then the formula. Short sentences. One idea per paragraph, as in the lessons.

## Batches (one per session, ship after each)

| Batch | Contents | Why together |
|---|---|---|
| 1 | The Go deeper panel and calculator renderer; `lift` and `flaps` | Both use the lift equation, so the stall-speed calculator reuses it |
| 2 | `forces`, `axes`, `phases` | Flight mechanics: climb, turns, ISA and range |
| 3 | `engines`, `press`, `nav` | Propulsion, structures and navigation |
| 4 | Concept quiz (40 questions + numeric ones) and a Sources section on the About page | Needs all eight panels done |

Optional later: a cockpit and instruments lesson for hobbyists, and short "real aircraft" notes on the
aircraft pages.

## Done means

- Each panel is checked: equations against the sources, worked example numbers against a node test.
- Closed by default; no change for readers who never open it.
- Works on a phone (sliders full width, formulas wrap) and from the keyboard.
- All four languages complete (`python3 tools/i18n/missing.py` prints nothing).

## Batch 2 in detail: forces, axes, phases

Written on 2026-12-11 for the week of 2026-12-14. Batch 1 (lift, flaps) is live; reuse it as it is: a `DEEP` block in
each `tools/drawings/lesson_*.py`, `install(..., deep=DEEP)`, physics in the app's `PHYS` block (between `/*phys*/`
markers), and new checks in `tools/tests/deep.test.mjs`. The numbers below were worked out roughly while planning:
recompute every one with node before writing it into a lesson.

### Shared work first

1. Add to `PHYS`: `drag(rho, v, s, cd)`, `cd(cl, cd0, e, ar)`, `climb(t, d, w)` (returns γ in radians), `turn(v, phi)`
   (returns `{ n, r, w, t360 }`) and `range(v, c, ld, w0, w1)`.
2. Add units to `deepUnits().unit`: `'deg'` (12°), `'kN'`, `'pct'` (a percentage), `'ld'` (a plain ratio, one decimal)
   and an `'h'` time format (min and s) for the turn time.
3. A result row can carry a small bar (for example, lift ÷ weight, or the climb gradient). Optional; only add it if a
   panel reads better with it.

### `forces`: The four forces

- **Equations**
  - Steady flight: L = W, T = D.
  - Climb: sin γ = (T − D) ÷ W, and rate of climb = V sin γ.
  - Drag: D = ½ ρ V² S C_D, with the drag polar C_D = C_{D0} + C_L² ÷ (π e AR).
  - Lift-to-drag ratio: L/D = C_L ÷ C_D. Its maximum, (L/D)_{max} = 1 ÷ (2 √(C_{D0} k)) with k = 1 ÷ (π e AR), is
    reached at C_L = √(C_{D0} ÷ k).
- **Symbols:** T thrust, D drag, γ flight-path angle, C_D drag coefficient, C_{D0} zero-lift drag coefficient,
  e Oswald efficiency, AR aspect ratio, k induced-drag factor.
- **Worked example (A320-size airliner, links to batch 1)**
  1. Cruise: C_L ≈ 0.58 (the batch 1 example), C_{D0} ≈ 0.020, e ≈ 0.8, AR ≈ 9.5, so k ≈ 0.042.
  2. That gives C_D ≈ 0.020 + 0.014 = 0.034 and L/D ≈ 17. The best possible L/D is about 17.3, at C_L ≈ 0.69.
  3. Climb just after take-off: W ≈ 687 kN, thrust ≈ 200 kN, drag ≈ 69 kN (L/D ≈ 10 with flaps out).
     So sin γ ≈ 0.19, γ ≈ 11°, and at 82 m/s (160 kt) the rate of climb is about 15.7 m/s (about 3,100 ft/min).
  4. Check the thrust and the take-off L/D against a source before using them. If they can't be checked, give them as
     "about" values and say they are typical, not the data of a particular aircraft.
- **Calculator ("climb"):** mass (t), thrust (kN), L/D, speed (kt). Results: drag, climb angle, climb gradient (%),
  rate of climb (m/s and ft/min). The meaning line:
  - thrust below drag: "the aircraft cannot hold its height";
  - a gradient under 2.4 %: "below the minimum climb gradient for a twin with one engine out". This is the
    EASA CS-25 / FAA Part 25 second-segment figure; check it before use, or leave the line out.
- **Sources** (URLs checked on 2026-12-11; all answer 200)
  - NASA Glenn, Beginner's Guide to Aeronautics: four-forces-on-an-airplane, drag-equation,
    induced-drag-coefficient, lift-to-drag-ratio and climb (`https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/<page>/`)
  - FAA PHAK, chapter 5
  - Anderson, *Introduction to Flight*, the chapter on airplane performance

### `axes`: Pitch, roll and yaw

- **Equations**
  - Level turn: load factor n = 1 ÷ cos φ.
  - Turn radius R = V² ÷ (g tan φ).
  - Turn rate ω = g tan φ ÷ V, and the time for a full turn t = 2π ÷ ω.
  - The stall speed in a turn rises by √n: V_{S,turn} = V_S √n. This links to the flaps panel.
- **Words only:** centre of gravity, neutral point, static margin. Explain why the centre of gravity must stay ahead of
  the neutral point. No formula needed.
- **Worked example:** a 25° bank at 250 kt (128.6 m/s): n ≈ 1.10, R ≈ 3.6 km, ω ≈ 2.0°/s, a full circle in about
  2 min 57 s. Compare it with a standard-rate turn (3°/s, 2 minutes for 360°), which pilots fly in holds at lower
  speeds.
- **Calculator ("turn"):** bank angle (0–60°), speed (100–500 kt). Results: load factor (shown as "you feel 1.10 times
  your weight"), radius, turn rate, time for 360°, and the rise in stall speed. The meaning line: above 30° bank, note
  that airliners rarely bank more than about 30° in normal service. At 60°, n = 2 (check this is shown exactly).
- **Sources:** FAA PHAK chapter 5 (load factor in turns, the load factor chart); FAA Airplane Flying Handbook, the
  chapter on the basic flight manoeuvres (turns); NASA Glenn aircraft-rotations (checked, 200).

### `phases`: From gate to gate

- **Equations**
  - ISA troposphere: T = 288.15 − 0.0065 h (K), p = 101 325 (T ÷ 288.15)^{5.2559} (Pa), and ρ from p and T
    (ρ = p ÷ (R T), with R = 287.05 J/(kg K)). Already in `PHYS.rho`; show where it comes from.
  - Breguet range (jet): R = (V ÷ (g c)) × (L/D) × ln(W_0 ÷ W_1), where c is the thrust-specific fuel consumption in
    kg/(N s).
- **Worked example (wide-body, long haul):** V ≈ 250 m/s, L/D ≈ 18, c ≈ 1.56 × 10⁻⁵ kg/(N s) (0.55 lb/(lbf h)),
  fuel 35 % of the take-off mass, so ln(1 ÷ 0.65) ≈ 0.431. Then R ≈ 12,700 km. Say it is an estimate: real flights
  keep fuel back for reserves, the climb and the descent.
- **Calculator ("range"):** L/D (10–22), cruise speed (km/h), fuel consumption (a slider in g/(kN s), or "old engine /
  modern engine" steps), fuel fraction (10–45 %). Result: range in km, and roughly which city pair that is (optional;
  keep any such list short and neutral).
- **Second small calculator (optional):** height → temperature, pressure, density, as a table row or two. If two
  calculators in one panel is too much, put the ISA numbers in the worked example only.
- **Sources:** ICAO Doc 7488 (via NASA Glenn earth-atmosphere-equation-metric, already used); Anderson, chapter on
  airplane performance (Breguet range). NASA Glenn has no Breguet page at the usual address: look for another free
  web source (for example a university course page), or cite the book only.

### Translations and checks

- About 90 new strings. Check the Turkish terms against the DHMİ dictionary (load factor, bank angle,
  flight-path angle, rate of climb, range). Use decimal commas and thousands dots in tr, nl and de, as in batch 1.
- `node tools/tests/deep.test.mjs` gets the three new worked examples, plus edge cases: n = 2 at 60°; thrust = drag
  gives γ = 0; a fuel fraction of 0 gives a range of 0.
- Preview on desktop and phone (375 px). Long equations (Breguet, p of h) may need the same sideways scroll as the
  flaps ratio, or a shorter way of writing them.
- Commit, PR and ship only when the user asks.

## Batch 3 in detail: engines, press, nav

Written on 2026-12-15. Batches 1 and 2 are live (PR #21 and PR #24); reuse the same parts: a `DEEP` block in each
`tools/drawings/lesson_*.py`, passed to `install(..., deep=DEEP)`, physics in `PHYS`, new checks in
`tools/tests/deep.test.mjs`. The numbers below were worked out in node while planning; check them again in the test.

### Lessons learned in batch 2 (apply them)

- Write `C_{L}^2`, not `C_L^2`: a subscript without braces swallows the `^`.
- The note under an equation is plain text: no `_` or `^` in it. Worked-example lines do get the markup.
- A result row must fit a phone: keep its value short (a number and a unit) and put sentences in the line under the
  results.
- Equations get the language's decimal comma automatically; the text needs it written in each translation.
- A panel can carry an optional `words` paragraph for ideas with no formula.

### Shared work first

1. **Fix `PHYS.isaP` above 11 km.** It holds the temperature at 216.65 K but still uses the troposphere formula, so the
   pressure is wrong above 11 km. Above the tropopause: p = 22 632 × exp(−g (h − 11 000) ÷ (R × 216.65)). Check that
   it is continuous at 11 km and gives about 19 330 Pa at 12 km. Batch 2 only uses 11 km, so nothing shown changes.
2. Add to `PHYS`: `thrust(mdot, ve, v0)`, `etaP(ve, v0)`, `hoop(dp, r, t)`, `gc(lat1, lon1, lat2, lon2)` (returns
   the distance in m and the initial course in degrees) and `wind(tas, course, wdir, wspd)` (returns heading, wind
   correction angle and ground speed).
3. New units in `deepUnits()`: `'ms'` (a speed slider in m/s that also shows km/h and kt), `'mm'`, `'kPa'`
   (with bar and psi), `'MPa'` and `'nm'` (nautical miles with km). Directions use the existing `'deg'`, shown as
   three digits (305°) when it is a heading or course.

### `engines`: Inside a jet engine

- **Equations**
  - Thrust: F = ṁ (V_e − V_0). The engine speeds up a mass of air each second; the fuel's own mass is left out.
  - Propulsive efficiency: η_p = 2 ÷ (1 + V_e ÷ V_0).
  - Wasted power: ½ ṁ (V_e − V_0)², the kinetic energy left behind in the jet each second.
  - Bypass ratio: BPR = ṁ_bypass ÷ ṁ_core (a definition, no physics).
- **Symbols:** F thrust, ṁ air mass flow, V_e exhaust speed, V_0 flight speed, η_p propulsive efficiency,
  BPR bypass ratio.
- **Worked example: the same thrust, two ways**
  1. In cruise the batch 1 airliner needs thrust equal to its drag: 687 kN ÷ 17 ≈ 40 kN, so about 20 kN per engine.
     It flies at V_0 = 250 m/s.
  2. An old turbojet blows its exhaust out at about 600 m/s: each kg/s of air gives 350 N, so it needs ṁ ≈ 57 kg/s.
     η_p = 2 ÷ (1 + 600 ÷ 250) ≈ 0.59. It leaves about 3.5 MW behind in the jet.
  3. A high-bypass turbofan moves much more air more slowly, an average of about 320 m/s: 70 N per kg/s, so it
     needs ṁ ≈ 286 kg/s, five times as much. η_p = 2 ÷ (1 + 320 ÷ 250) ≈ 0.88. It wastes only about 0.7 MW.
  4. Both do the same useful work, F × V_0 = 5 MW. So the turbofan burns much less fuel for the same thrust, which
     is why fans have grown and bypass ratios have risen from about 1 to about 11 or 12 on the newest narrow-body
     engines. Check the bypass figures against a manufacturer's page before using them, or say "about 10 or more".
  5. Say that 600 and 320 m/s are round, typical values, and that the turbofan's two streams are averaged.
- **Calculator ("engine"):** flight speed (0–300 m/s, unit `'ms'`), exhaust speed (100–1000 m/s), thrust needed
  (1–150 kN). Results: thrust per kg/s of air, air flow needed (kg/s), propulsive efficiency (%), wasted power (MW).
  The line under the results:
  - V_e ≤ V_0: "the jet is no faster than the aircraft, so it gives no thrust";
  - V_0 = 0: "standing still, all the jet's energy is left behind: propulsive efficiency is zero, yet the thrust is
    at its highest";
  - η_p above 0.85: "a big, slow jet: the way modern turbofans and propellers save fuel".
- **Sources** (checked 2026-12-15)
  - NASA Glenn, Thrust Equation: `https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/thrust-force/`
  - NASA Glenn, Turbofan Thrust (bypass ratio): `https://www.grc.nasa.gov/www/k-12/airplane/turbfan.html`
    (an older NASA address that still works; prefer a new-site page if one turns up)
  - MIT Unified Engineering, 11.2 Thermal and Propulsive Efficiency and 11.3 Implications of propulsive efficiency
    for engine design: `https://web.mit.edu/16.unified/www/FALL/thermodynamics/notes/node81.html` and `node82.html`
  - Anderson, *Introduction to Flight*, the chapter on propulsion

### `press`: Air to breathe up high

- **Equations**
  - Pressure difference: Δp = p_cabin − p_outside, both from the standard atmosphere (now right above 11 km).
  - Hoop stress in the skin: σ_hoop = Δp r ÷ t. Along the fuselage it is half that: σ_long = Δp r ÷ (2 t).
  - Oxygen: the air is always about 21% oxygen, so its partial pressure is p_O₂ = 0.21 × p. Less pressure means less
    oxygen in each breath, even though the share stays the same.
- **Words only:** the 2,400 m (8,000 ft) cabin altitude limit of the certification rules (CS 25.841 and FAR 25.841,
  "under normal operating conditions"); newer, composite aircraft keep the cabin lower, about 1,800 m (6,000 ft).
  Fatigue: each flight is one pressure cycle, and the stress goes up and down thousands of times, which is why
  inspections count cycles, not hours.
- **Worked example: a narrow-body at 12 km**
  1. Outside at 12,000 m: p ≈ 19.3 kPa. The cabin is held at 2,438 m (8,000 ft): p ≈ 75.3 kPa.
  2. Δp ≈ 56 kPa, 0.56 bar or 8.1 psi: about 5.7 tonnes pushing on every square metre (the lesson says "about 5").
  3. The fuselage radius is about 1.98 m and the skin about 1.6 mm thick (typical, not one aircraft's data):
     σ_hoop = 55 900 × 1.98 ÷ 0.0016 ≈ 69 MPa; σ_long ≈ 35 MPa.
  4. Aluminium skin alloys yield at around 300 MPa or more, so the margin is large; the hard part is fatigue over
     tens of thousands of flights. Check the alloy figure (for example 2024-T3) against a source, or leave it out.
  5. Oxygen: at sea level p_O₂ ≈ 21.2 kPa; in the cabin at 2,438 m about 15.8 kPa, three quarters as much. Healthy
     people hardly notice.
- **Calculator ("cabin"):** cruise height (0–13,000 m), cabin altitude (0–3,000 m), fuselage radius (1–3.5 m), skin
  thickness (1–3 mm). Results: Δp (kPa · bar · psi), tonnes per m², hoop stress and lengthwise stress (MPa), oxygen
  in the cabin as a share of sea level (%). The line under the results:
  - cabin altitude above 2,438 m: "higher than the 8,000 ft the rules allow in normal flight";
  - cabin altitude above the cruise height: "the cabin would be at lower pressure than outside: no pressurisation
    needed" (Δp shown as 0, or say the result does not apply);
  - otherwise a plain line comparing the stress with the alloy (only if the alloy figure is checked).
- **Sources** (checked 2026-12-15 where a link is given)
  - NASA Glenn, Earth Atmosphere Model (already used)
  - FAA, Aviation Maintenance Technician Handbook—Airframe (FAA-H-8083-31B), the chapter on cabin environmental
    control: `https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/FAA-H-8083-31B_Aviation_Maintenance_Technician_Handbook.pdf`
    (a large PDF: say so in the note)
  - FAA PHAK (FAA-H-8083-25C), the chapters on aircraft systems (pressurized aircraft) and aeromedical factors
    (hypoxia): check the chapter numbers in the 25C edition before citing them
  - EASA CS-25 and FAA 14 CFR Part 25, section 25.841 (no link: eCFR blocks scripts and EASA shows a bot check)
  - T. H. G. Megson, *Aircraft Structures for Engineering Students* (book): thin-walled pressure vessels

### `nav`: Finding the way

- **Equations**
  - Great-circle distance (haversine): a = sin²(Δφ ÷ 2) + cos φ_1 cos φ_2 sin²(Δλ ÷ 2), d = 2 R asin(√a), with
    R = 6 371 km. Too long for one line on a phone: write it as two equations.
  - Wind triangle: sin(WCA) = W sin(θ_w − TC) ÷ TAS; heading = TC + WCA; GS = TAS cos(WCA) − W cos(θ_w − TC).
  - The 1-in-60 rule: 1° off course puts you about 1 NM off after 60 NM (since sin 1° × 60 ≈ 1.05).
  - The 3° glide path: height ≈ 318 ft for each NM from the runway (pilots round it to 300), and rate of descent in
    ft/min ≈ 5 × ground speed in kt. Links to the lesson's ILS step.
- **Symbols:** φ latitude, λ longitude, R the Earth's radius, d distance, TC true course, WCA wind correction angle,
  θ_w the direction the wind blows from, W wind speed, TAS true airspeed, GS ground speed.
- **Worked example: Istanbul to Amsterdam**
  1. IST is at 41.275° N, 28.752° E; AMS at 52.308° N, 4.764° E. The great circle is 2,184 km (1,179 NM), and the
     course at the start is about 312°. Check the airport coordinates against a published source (for example
     the airports' AIP) and round them in the text.
  2. Cruising at TAS 450 kt with a wind from 270° at 80 kt: WCA ≈ −6.8°, so the heading is about 305°, and the
     ground speed is about 387 kt.
  3. The flight takes about 3 h 3 min in the air instead of 2 h 37 min with no wind (cruise only; the real block
     time is longer).
  4. Say that the course changes along a great circle and that real routes follow airways, so the flown distance
     is a little longer.
- **Calculator ("wind"):** true airspeed (100–550 kt), course (0–359°), wind direction (0–359°), wind speed
  (0–150 kt). Results: heading, wind correction angle (left or right), ground speed (kt · km/h), and time for the
  Istanbul–Amsterdam distance. The line under the results:
  - W > TAS × sin of the angle (no solution): "the wind is too strong to hold this course";
  - a headwind or tailwind of more than 50 kt: say which, and by how much it changes the time;
  - otherwise "the aircraft points into the wind by WCA° to stay on its track".
  A second calculator for the haversine (two points) is optional; the airport pair in the example is enough.
- **Sources** (checked 2026-12-15)
  - FAA PHAK (FAA-H-8083-25C), the navigation chapter (wind triangle, 1-in-60 is often taught there too: check)
  - FAA, Instrument Flying Handbook (FAA-H-8083-15B), for the ILS and the 3° glide path:
    `https://www.faa.gov/sites/faa.gov/files/regulations_policies/handbooks_manuals/aviation/FAA-H-8083-15B.pdf`
  - Movable Type Scripts, Calculate distance and bearing between two latitude/longitude points (haversine):
    `https://www.movable-type.co.uk/scripts/latlong.html`

### Translations and checks

- About 120 new strings. DHMİ gives: ground speed "Yer sürati", track "İz", heading "Uçuş başı", glide path
  "Süzülüş yolu", nautical mile "Deniz mili", true airspeed "TAS". It has nothing for bypass ratio, great circle,
  drift, wind correction angle, cabin altitude or propulsive efficiency: use the wording the engines, press and nav
  lessons already use in tr, nl and de, and keep it the same across the panel.
- `deep.test.mjs` gets the three worked examples, plus edge cases: η_p = 1 when V_e = V_0 (and no thrust); η_p = 0
  at V_0 = 0; Δp = 0 when the cabin altitude equals the cruise height; the great-circle distance from a point to
  itself is 0; no wind gives heading = course and GS = TAS; `isaP` continuous at 11 km.
- Preview on desktop and on a 375 px phone in at least two languages. Check that no result row overflows, and that
  the haversine fits on two lines.
- Commit, PR and ship only when the user asks.
