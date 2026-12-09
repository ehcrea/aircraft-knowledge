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
