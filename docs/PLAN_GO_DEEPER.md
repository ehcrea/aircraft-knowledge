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

## Batch 4 in detail: the concept quiz and the Sources section

Written on 2026-12-15. Batches 1–3 are live (PR #21, #24, #25): all eight lessons have a Go deeper panel. Batch 4
adds no new physics. It reuses `PHYS`, `deepUnits()` and each lesson's `deep.src`.

### 1. A new quiz mode: "Why and how"

- **Where:** a new chip in the quiz's mode row, after "Front or rear?": **Why and how**. It is not part of
  "Mixed", because it needs no aircraft drawing and would make the part quiz feel random.
- **Layout:** in this mode the aircraft picker and drawing are hidden. In their place:
  - a row of lesson chips: "All lessons" plus the eight lesson titles (scope, like "Everything" / one aircraft);
  - a question card: the question, four answer buttons (two with the existing "easier" switch), then the
    feedback line;
  - a switch **"With numbers"**, off by default, that mixes in the numeric questions (section 2).
- **Feedback:** after an answer, the existing right/wrong line, then a one-sentence explanation and a link
  "See it in the lesson: {lesson}, step {n}" to `#learn/<id>/<n>`. The Next button and keyboard (1–4, Enter)
  work as in the part quiz.
- **Reuse:** the same score, streak, best and "missed questions come back two questions later" (`retry`), with
  keys like `concept:lift:3`. Nothing is saved between visits (the About page promise stays).
- **Hash:** `#quiz/why` opens the mode; `#quiz/why/lift` opens it for one lesson. The Go deeper panel gets a
  small link at its end: "Test yourself: Why and how" to `#quiz/why/<lesson>`.
- **Data:** each lesson script gets a `QUIZ` block next to `DEEP`, passed to `install(..., quiz=QUIZ)` and
  written into the lesson entry as `quiz: [...]`. One item: `[question, right, [wrong, wrong, wrong], why, step]`,
  all text through `t()`. `lessonkit.install()` needs a `quiz=''` parameter, like `deep`.
- **Screen readers:** the question card is a `role="group"` with the question as its label; the feedback line
  is in the existing polite live region.

### The 40 questions (five per lesson)

Each wrong answer is a real misconception. ✔ marks the right answer; the step is the lesson step it links to.
Wording is a draft: tighten it while building, keep the sense.

**How a wing makes lift (`lift`)**
1. Why does the air over the top of a wing go faster? ✔ The wing's shape and angle turn the flow, which lowers
   the pressure above it. ✗ It must meet the air from underneath at the trailing edge (the "equal transit"
   myth: in fact it arrives earlier) · ✗ The top surface is longer, so it has further to go in the same time ·
   ✗ The engines blow air over it. Why: the top air in fact reaches the trailing edge first. Step 2.
2. A wing pushes air down behind it. What does that mean for the wing? ✔ The air pushes the wing up: action
   and reaction. ✗ Nothing, only the pressure counts · ✗ It slows the aircraft but makes no lift · ✗ It only
   happens at take-off. Why: pressure and downwash are two descriptions of the same lift. Step 3.
3. An aircraft slows down but must keep its height. What must the pilot do? ✔ Raise the nose: a higher angle
   of attack. ✗ Lower the nose to keep the speed · ✗ Nothing, lift does not depend on speed · ✗ Retract the
   flaps. Why: less speed needs more C_L to carry the same weight. Step 4.
4. What is a stall? ✔ The airflow breaks away from the top of the wing and lift drops suddenly. ✗ The engine
   stops · ✗ The aircraft flies too slowly for the engines · ✗ The wing ices up. Why: a stall is about the
   angle of attack, and it can happen at any speed. Step 5.
5. How does a pilot recover from a stall? ✔ Lower the nose so the air flows smoothly again. ✗ Pull the nose
   up to climb away · ✗ Bank hard to one side · ✗ Lower the flaps fully at once. Why: only a smaller angle of
   attack brings the flow back. Step 5.

**The four forces (`forces`)**
1. In steady, level cruise, how big is the thrust? ✔ Equal to the drag. ✗ Much bigger than the drag, or the
   aircraft would slow down · ✗ Equal to the weight · ✗ Zero, the aircraft glides. Why: no acceleration means
   the forces balance. Step 4.
2. In a steady climb, which is true? ✔ Thrust is bigger than drag; the extra lifts the weight up the slope.
   ✗ Lift is much bigger than weight · ✗ Thrust equals drag · ✗ Weight gets smaller. Why: sin γ = (T − D) ÷ W;
   lift is in fact a little less than the weight. Step 5.
3. Where does an aircraft's weight act? ✔ At its centre of gravity. ✗ At the wings · ✗ At the landing gear ·
   ✗ Evenly everywhere, so it has no point. Why: that is why loading is checked before flight. Step 1.
4. What happens to drag as an aircraft flies faster? ✔ Some drag rises (friction), some falls (the drag of
   making lift), so there is a best speed. ✗ It always falls · ✗ It stays the same · ✗ It only depends on
   the engines. Why: the drag polar, best L/D. Step 3.
5. In a steady descent with the engines at idle, what pulls the aircraft forward? ✔ Part of its weight, along
   the downward slope. ✗ Nothing, it slows down all the time · ✗ The lift · ✗ The wind. Why: like a ball
   rolling down a gentle hill. Step 6.

**Pitch, roll and yaw (`axes`)**
1. Which control moves the nose up and down? ✔ The elevator, on the tail. ✗ The ailerons · ✗ The rudder ·
   ✗ The flaps. Step 2.
2. How does an aircraft start a turn? ✔ It rolls with the ailerons, so the lift leans over and pulls it round.
   ✗ It turns with the rudder, like a boat · ✗ The engines push it round · ✗ It yaws with the elevator.
   Why: the rudder only keeps the turn coordinated. Step 5.
3. In a 60° level turn, how heavy do the passengers feel? ✔ Twice their weight. ✗ The same · ✗ Lighter ·
   ✗ Six times. Why: n = 1 ÷ cos 60° = 2. Step 5.
4. Why does the stall speed go up in a turn? ✔ The wing must make more lift than the weight. ✗ The air is
   thinner in a turn · ✗ The engines lose power · ✗ It doesn't. Why: V_S rises by √n. Step 5.
5. What does the rudder do? ✔ Swings the nose left or right (yaw). ✗ Steers the aircraft on its own in the
   air · ✗ Rolls the aircraft · ✗ Slows the aircraft. Step 4.

**Flaps and slats (`flaps`)**
1. Why lower flaps for landing? ✔ They let the wing make enough lift at a lower speed. ✗ To make the aircraft
   faster · ✗ To save fuel · ✗ To hold the aircraft on the runway. Why: more C_L,max, a lower stall speed.
   Step 3.
2. Why fewer flaps for take-off than for landing? ✔ Full flaps add a lot of drag, which would slow the climb.
   ✗ Flaps don't work at take-off · ✗ The wing is too heavy · ✗ The rules forbid it. Step 2.
3. Lowering flaps from C_L,max 1.5 to 2.8: what happens to the stall speed? ✔ It falls by about a quarter
   (√(1.5 ÷ 2.8) ≈ 0.73). ✗ It halves · ✗ It doubles · ✗ It doesn't change. Step 3.
4. What do spoilers do after touchdown? ✔ Spoil the lift, so the weight presses on the wheels and the brakes
   work. ✗ Make more lift · ✗ Push the aircraft backwards · ✗ Cool the brakes. Step 4.
5. What is a clean wing? ✔ Flaps and slats retracted, for cruise. ✗ A wing just washed · ✗ A wing without
   engines · ✗ A wing with full flaps. Step 1.

**From gate to gate (`phases`)**
1. Why do airliners cruise at 10–12 km? ✔ The thin air means less drag, so less fuel for each kilometre.
   ✗ To be above the birds · ✗ Because the engines need cold air to start · ✗ To be closer to the satellites.
   Step 4.
2. How cold is the air at 11 km in the standard atmosphere? ✔ About −56 °C. ✗ About 0 °C · ✗ About −20 °C ·
   ✗ About −100 °C. Why: 6.5 °C less per km. Step 4.
3. Why does an aircraft take off into the wind? ✔ A headwind gives more airspeed for the same ground speed, so
   a shorter run. ✗ To fly the route faster · ✗ It makes the engines stronger · ✗ It doesn't matter. Step 2.
4. What does a higher L/D give, in the Breguet equation? ✔ More range for the same fuel. ✗ A higher top speed ·
   ✗ A shorter take-off · ✗ More passengers. Step 4.
5. Why does an airliner descend long before the airport? ✔ To lose height gently with the engines near idle,
   which saves fuel. ✗ To see the airport · ✗ Because the fuel is heavy · ✗ The air traffic rules only.
   Step 5.

**Finding the way (`nav`)**
1. What is the shortest route between two places on the Earth? ✔ Part of a great circle. ✗ A straight line on
   a flat map · ✗ A line of constant course · ✗ Always due east or west. Step 1.
2. With a wind from the left, where does the nose point? ✔ A little left of the track, into the wind.
   ✗ Right of the track · ✗ Straight along the track · ✗ Straight into the wind. Why: the wind correction
   angle. Step 2.
3. A headwind: what changes? ✔ The ground speed falls; the airspeed stays the same. ✗ The airspeed falls ·
   ✗ Nothing · ✗ The aircraft climbs. Step 2.
4. How does an airliner know its position? ✔ Satellites (GPS) and its inertial system together. ✗ Only the
   compass · ✗ Only radio beacons · ✗ Air traffic control tells it all the time. Step 3.
5. On a 3° glide path, how high is the aircraft 3 NM from the runway? ✔ About 950 ft (≈ 300 ft per NM).
   ✗ About 3,000 ft · ✗ About 300 ft · ✗ About 9,000 ft. Step 4.

**Inside a jet engine (`engines`)**
1. What makes the thrust? ✔ Air thrown backwards faster than it came in. ✗ The exhaust pushing against the
   air behind · ✗ The fan sucking the aircraft forward · ✗ The heat of the fire. Why: F = ṁ (V_e − V_0).
   Step 4.
2. Why do modern engines have such big fans? ✔ Moving lots of air slowly wastes less energy than a little air
   fast. ✗ To look modern · ✗ Big fans spin faster · ✗ To cool the passengers. Why: propulsive efficiency.
   Step 5.
3. What drives the compressor and the fan? ✔ The turbine, through a shaft. ✗ An electric motor · ✗ The
   airflow alone · ✗ The landing gear. Step 4.
4. Why is the combustion chamber hotter than its metal can stand? ✔ Cooling air flows round and through the
   parts. ✗ The metal melts slowly and is replaced · ✗ The fuel cools it · ✗ It isn't hotter. Step 3.
5. What is different in a turboprop? ✔ The turbine turns a propeller through a gearbox. ✗ It has no turbine ·
   ✗ It burns no fuel · ✗ The propeller drives the turbine. Step 6.

**Air to breathe up high (`press`)**
1. Why is the cabin pressurised? ✔ At cruise height the air is too thin to breathe well. ✗ To keep the
   aircraft warm · ✗ To make the aircraft stronger · ✗ For the engines. Step 1.
2. How high is the cabin "altitude" in cruise, at most? ✔ About 2,400 m (8,000 ft). ✗ Sea level · ✗ The same
   as outside · ✗ About 6,000 m. Step 3.
3. How does the system hold the cabin pressure? ✔ Air comes in all the time; the outflow valve lets just
   enough out. ✗ The doors are sealed and no air moves · ✗ Oxygen bottles · ✗ The windows open a little.
   Step 3.
4. The air at 8,000 ft is still 21% oxygen. Why is there less oxygen in each breath? ✔ The pressure is lower,
   so each breath holds less air. ✗ The share of oxygen falls with height · ✗ The engines use it up · ✗ There
   isn't less. Step 5.
5. Why do inspections count flights (cycles), not hours? ✔ Each flight stretches the skin once; fatigue grows
   with cycles. ✗ Hours are hard to count · ✗ Only landings wear the tyres · ✗ They count fuel. Step 4.

### 2. Numeric questions ("With numbers")

Built from the same equations, with random round values, so they don't repeat exactly. Each template has a
generator, the right answer from `PHYS`, three distractors from the common slips (forgetting the square,
the square root, or the cosine), and a "why" line. Options are shown with `deepUnits()`, so units and decimal
commas follow the language. About 15:

| Lesson | Question | Right | Slips used as wrong answers |
|---|---|---|---|
| lift | Speed × k (k = 1.5, 2, 3): how much more lift? | k² | k, 2k, √k |
| lift | Wing area × k at the same speed: lift? | k | k², √k, 1 |
| lift | At 11 km, the density is what share of sea level? | 30% | 50%, 10%, 75% |
| forces | L/D = 15 to 20, weight W: the thrust needed in cruise? | W ÷ (L/D) | W, W × (L/D), W ÷ 2 |
| forces | T − D = x % of W: climb angle? | asin(x) | x × 90°, x°, 45° |
| axes | Bank φ (30°, 45°, 60°): load factor? | 1 ÷ cos φ | cos φ, tan φ, 1 |
| axes | Bank φ: stall speed rises by? | √n − 1 | n − 1, 0, 2(n − 1) |
| axes | Speed × 2 at the same bank: turn radius? | × 4 | × 2, × ½, the same |
| flaps | C_L,max from a to b: new stall speed? | √(a ÷ b) | a ÷ b, b ÷ a, the same |
| flaps | Stall speed V_S: approach speed? | 1.3 V_S | V_S, 2 V_S, 1.1 V_S |
| phases | Height h km (≤ 11): temperature? | 15 − 6.5 h °C | 15 − h, −6.5 h, 15 − 10 h |
| nav | ε° off course after d NM: distance off? | d ε ÷ 60 | d ε, d ÷ ε, ε |
| nav | d NM from the runway on a 3° path: height? | ≈ 300 d ft (318) | 30 d, 3,000 d, 100 d |
| nav | Ground speed GS kt: rate of descent on 3°? | ≈ 5 × GS ft/min | GS, 10 × GS, GS ÷ 5 |
| engines | V_e, V_0: propulsive efficiency? | 2 ÷ (1 + V_e ÷ V_0) | V_0 ÷ V_e, 1, V_e ÷ V_0 capped |
| press | Cabin at 8,000 ft, cruise at h: Δp in kPa? | from `isaP` | p_cabin, p_outside, 101 − p_out |

The generator rejects a draw when two options would show the same text after rounding (the test checks this).

### 3. Sources on the About page

- A new section **"Sources"** after "More tools", built from the data, not typed again: every `deep.src` of
  every lesson, grouped by lesson title, with the same link, "(book)" style and note as in the panels.
- One line above the list: "Every equation and number in the Go deeper panels comes from these sources. Links
  were checked on {date}." The date is a constant in the app, set when the links are checked.
- Duplicates (the FAA handbooks, Anderson, the NASA atmosphere page) are listed once, under "Used in several
  lessons", with the lessons named after them.
- Add the two references used in the plan but cited only in words: ICAO Doc 7488 (standard atmosphere) and the
  DHMİ aviation dictionary (for the Turkish terms, shown in every language, as a book-style entry with a link
  only if DHMİ has a stable public URL for it; otherwise title only).
- Re-check every link with `curl -L -A 'Mozilla/5.0'` just before shipping; a dead link is replaced, not left.

### 4. Checks

- `deep.test.mjs` (or a new `concept.test.mjs`):
  - every lesson has exactly five `quiz` items, each with one right and three different wrong answers, a "why"
    and a step between 1 and `LESSON_N[id]`;
  - each numeric template, over 500 random draws, gives four distinct option texts in all four languages' number
    formats, and the right one matches `PHYS`;
  - the Sources list has no duplicate URL and every lesson's sources appear.
- Preview: the mode on desktop in English and on a 375 px phone in Turkish and German (long answers must wrap,
  not overflow), the `#quiz/why/lift` link from the panel, keyboard 1–4 and Enter, and the About page Sources in
  all four languages.
- About 230 new strings (40 × 6 lines plus labels; numeric questions add ~40). The biggest batch yet: build in
  two sessions — session 1: the mode, the 40 questions, English and Turkish; session 2: numeric questions,
  Sources, Dutch and German, checks. Ship after session 2 (or after each, if the user prefers).
- Commit, PR and ship only when the user asks.
