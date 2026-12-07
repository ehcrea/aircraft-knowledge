# Plan: the next nine aircraft

Written 2026-12-06. Nothing here is built yet. Each aircraft is one generator in `tools/drawings/<id>.py`,
copied from the closest existing one, with side, top, front and rear views, 25 to 35 numbered parts, facts,
2 to 4 glossary terms and translations (TR, NL, DE). 3D models wait for a later batch (see the end).

## Order: three batches of three

| Batch | Aircraft | Why together |
|---|---|---|
| 1 | helicopter, airlifter, glider | Fill the empty groups first: Helicopters, Cargo and military, a second light aircraft |
| 2 | bizjet, waterbomber, floatplane | Copy from regionaljet.py, turboprop.py and trainer.py, so much of the text is shared |
| 3 | freighter, fighter, tiltrotor | The hardest drawings; freighter reuses jumbo.py |

One batch fits a session. Ship after each batch.

## The nine

### 1. `helicopter`: twin-engine utility helicopter (group `rotor`, LEN ~16)
- **Copy from:** turboprop.py (helpers), but the shape is new.
- **Parts:** main rotor blades, rotor hub, swashplate, rotor mast, main gearbox, engines (turboshaft, two), air intakes, exhausts, cockpit, windscreen, cyclic and collective (dashed, inside), cabin, sliding door, fuel tanks (under the floor, dashed), tail boom, tail rotor drive shaft, tail gearbox, tail rotor, vertical fin, horizontal stabiliser, skids or wheels, cargo hook, rescue hoist, searchlight, wire strike cutters, avionics bay in the nose, pitot tubes, antennas, navigation lights, anti-collision beacons.
- **Terms:** swashplate, autorotation, torque (why the tail rotor exists), hover.
- **Facts:** rotor diameter about 11 to 14 m, 2 pilots + about 12 to 15 passengers, cruise about 260 km/h. Examples: Airbus H145, Leonardo AW139.
- **Drawing notes:** the side view draws the blades as thin lines, blurred. The top view is mostly the rotor disc (dashed circle), so use leader lines out to the sides. Front view: rotor as a flat line, skids wide apart.
- **Later:** a How it works lesson, "How a rotor flies" (collective up = all blades bite more; cyclic = tilt the disc).

### 2. `airlifter`: military transport, high wing, four turboprops, rear ramp (group `cargo`, LEN ~30)
- **Copy from:** turboprop.py (high wing, propellers, nacelles).
- **Parts:** cockpit with lower "eyebrow" windows, radome, refuelling probe, crew door, cargo hold, cargo deck with rollers and tie-down rings, a vehicle in the hold (dashed, plain box truck), rear ramp, upper ramp door, paratroop doors, high wing, engines (turboprop, four), propellers (six to eight blades), fuel tanks, flaps, ailerons, landing gear in fuselage pods (sponsons), nose gear, T-tail, rudder, elevators, APU, navigation lights, anti-collision beacons, antennas.
- **Terms:** rear ramp, short take-off (rough strips), loadmaster, airdrop.
- **Facts:** payload about 20 t, range about 4,000 km with load, lands on about 1 km of grass or gravel. Examples: Lockheed C-130 Hercules, Airbus A400M.
- **Keep it a transport:** no weapons.

### 3. `glider` (group `light`, LEN ~7)
- **Copy from:** trainer.py.
- **Parts:** long wings (15 to 18 m), airbrakes (blades that rise from the wing), ailerons, canopy (one piece, bubble), cockpit (one or two seats), instrument panel with variometer, tow release hook, main wheel (one, in the belly), tail wheel or skid, wingtip skids, T-tail, elevator, rudder, total energy probe (on the fin), water ballast tanks (dashed, in the wing), yaw string, trim, parachute (worn by the pilot, dashed).
- **Terms:** thermal, glide ratio, aerotow and winch launch, variometer.
- **Facts:** glide ratio about 40 to 60 (40 km forward from 1 km up), weight about 300 to 600 kg, no engine. Examples: Schempp-Hirth Discus, Schleicher ASK 21.
- **Drawing notes:** the span is about 2.5 times the length, so the top view needs its own scale (as with the airliners).

### 4. `bizjet`: business jet (group `regional`, LEN ~21)
- **Copy from:** regionaljet.py (rear engines, T-tail; reuse its engine, pylon and tail texts word for word).
- **Parts:** radome, flight deck, airstair door (the door is the stairs), oval cabin windows, cabin (club seats, a sofa), galley, toilet, baggage compartment (reachable in flight), wing with winglets, fuel tanks, flaps, spoilers, ailerons, engines (rear), pylons, thrust reversers, T-tail, rudder, elevators, APU, landing gear, emergency exit over the wing, antennas, lights.
- **Terms:** business aviation, service ceiling (flies higher than airliners, about 13 to 15 km).
- **Facts:** 8 to 19 passengers, range about 6,000 to 12,000 km, cruise about Mach 0.85. Examples: Bombardier Global, Gulfstream G650, Dassault Falcon.

### 5. `waterbomber`: amphibious firefighting aircraft (group `cargo`, LEN ~20)
- **Copy from:** turboprop.py (high wing, two turboprops).
- **Parts:** boat hull, hull step, spray rails, wingtip floats, water scoops (behind the step), water tanks (dashed), drop doors (under the tanks), foam tank, nose gear in the bow, main gear folding into the hull sides, bow hatch and mooring point, cockpit, high wing, engines, propellers, flaps, ailerons, tail (cruciform), rudder, elevators, antennas, lights.
- **Terms:** amphibian, scooping (fills 6 t of water in about 12 s skimming a lake), hull step.
- **Facts:** water load about 6 t, scoop run about 12 s, many drops a day from one lake. Examples: Canadair CL-415, DHC-515.

### 6. `floatplane`: bush plane on floats (group `light`, LEN ~10)
- **Copy from:** trainer.py (high wing, strut, piston engine; reuse its texts).
- **Parts:** floats, float step, float compartments and pump-out cups, spreader bars, float struts, water rudders and their cable, cleats, wing, wing struts, flaps, ailerons, engine, propeller (large), cowling, cabin and doors, cargo door, fuel tanks in the wing, tail, rudder, elevator, lights.
- **Terms:** float, water rudder, step taxiing ("on the step").
- **Facts:** 6 to 10 seats, take-off run on water about 300 to 500 m. Examples: de Havilland Canada Beaver and Otter, Cessna Caravan on floats.
- **Teaches the contrast with #5:** floats under the plane vs a hull that is the plane.

### 7. `freighter`: wide-body freighter with a nose door (group `cargo`, LEN ~70)
- **Copy from:** jumbo.py (the hump, four engines); best to import its drawing and change it.
- **Parts (new or changed):** nose cargo door (drawn swung up, dashed closed), nose door hinge, main deck cargo (pallets, no windows), side cargo door, main deck rollers and power drive units, 9 g barrier net behind the crew, courier seats and bunks behind the flight deck, lower deck containers, upper deck (crew only). The rest reuses jumbo.py texts.
- **Terms:** pallet, main deck, nose door.
- **Facts:** payload about 120 to 140 t, range about 8,000 km full. Example: Boeing 747-8F.

### 8. `fighter`: twin-engine fighter jet (group `cargo`, "Cargo and military", LEN ~18)
- **Copy from:** narrowbody.py helpers; the shape is new.
- **Parts:** radome, radar, canopy, ejection seat, head-up display, cockpit, air intakes, engines (afterburning turbofans, two), afterburner nozzles, wing, leading-edge extensions, leading-edge flaps, flaperons, all-moving tailplane, twin fins and rudders, airbrake, arrestor hook, refuelling probe, external fuel tank, pylons (for stores and fuel tanks: name them only), landing gear, pitot, lights, antennas.
- **Keep it about flying, not weapons:** no gun or missiles as parts; pylons described as carrying fuel tanks and stores.
- **Terms:** afterburner, ejection seat, g-force, supersonic (sound barrier).
- **Facts:** top speed about Mach 2, one or two crew. Examples: Eurofighter Typhoon, Boeing F/A-18.

### 9. `tiltrotor` (group `rotor`, LEN ~17)
- **Copy from:** helicopter.py (from batch 1) and turboprop.py.
- **Parts:** proprotors (three blades, very large), tilting nacelles, engines (in the nacelles), cross-shaft through the wing (dashed: one engine can drive both rotors), wing, flaperons, cockpit, cabin, rear ramp, side door, landing gear in sponsons, H-tail (twin fins), refuelling probe, fuel tanks, lights, antennas.
- **Terms:** tiltrotor, conversion (from helicopter to aeroplane flight), VTOL.
- **Facts:** cruise about 450 to 500 km/h, rotor diameter about 11.6 m. Examples: Bell Boeing V-22 Osprey, Leonardo AW609.
- **Drawing notes:** side view in aeroplane mode, with the nacelle in helicopter mode as a dashed outline.

## Workflow per aircraft (same as jumbo, trainer, regionaljet)
1. Copy the closest generator; set KEY, group, LEN, WORDS, PARTS, VIEWS, TERMS. Reuse part texts word for word where the part is the same.
2. Run it: it checks balloon spacing and writes between the `H:key` markers.
3. Render the four views to check the balloons by eye (qlmanage with an svg of 2000 x 2000, then `sips -c 700 2000`).
4. i18n: `extract.py`, `missing.py`, a batch file (next: batch10), `add.py`, `embed.py` (must say N/N translated, 0 unused). Turkish terms from the DHMİ dictionary.
5. `node tools/seo_content.mjs design/project/Main.dc.html >/dev/null && python3 tools/build.py`, then check in the preview (clear the service worker first): every view, a quiz round, phone size, TR/NL/DE.
6. Add the script to the README tools table.

## After the nine: a 3D batch
3D models for jumbo, regionaljet, trainer and the best of the new ones (helicopter, airlifter, tiltrotor).
The helicopter needs a rotor disc and a tail boom; `aircraft()` in model3d.js assumes a
wing and engines, so it may need its own builder like `kit()`.
