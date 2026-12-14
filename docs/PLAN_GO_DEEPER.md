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
