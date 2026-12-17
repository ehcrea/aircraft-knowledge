# Plan: more detailed 3D models in Aircraft anatomy

Written 2026-12-17, after the Let's fly! graphics work. The user asked for the anatomy section's 3D models to be
improved and detailed, to the level of the game's trainer.

## Where it is today

- `tools/models/model3d.js` (137 KB, installed by `model3d.py`) builds 12 aircraft and 2 cutaways from short specs in
  the units of each side-view drawing, so the part numbers match the drawings: narrowbody, widebody, jumbo,
  turboprop, regionaljet, bizjet, freighter, airlifter, fighter, trainer, helicopter, tiltrotor, wbsection, wbcockpit.
- Each model can be turned, zoomed, peeled (the skin over the cabin and the fuel tank) and spread apart, and every
  part can be picked. These must keep working exactly as now, with the same part numbers.
- The renderer is WebGL 1 with one light and flat colours (`mediump`); fuselages are lofted with 28 segments, the
  engines and gear are simple shapes, and the windows are dark rectangles.

## Limits (as for the game)

- Everything is built in code when the model is opened: no downloaded models or images, no 3D library.
- Original, generic designs: no airline colours, logos or real registrations, and no weapons on military aircraft.
- Phones stay smooth: the extra detail is drawn only where it shows, and a lighter version is kept for slow devices.
- Part numbers, picking, peel and spread unchanged; a new node test checks every model's part list against its
  drawing.

## Sessions (ship after each)

| # | Contents |
|---|---|
| 1 | **Renderer, for all 14 at once:** the game's light (sun, blue sky above, warm light bounced from the ground), a soft shine on the paint, windows that reflect the sky, `highp` where the device has it, a sharper picture on high-density screens, rounder fuselages and nacelles (more segments), a soft shadow under the model. The biggest change for the least work. |
| 2 | **Shared parts, used by every model:** engines (fan blades, spinner, inlet lip, exhaust cone; propellers with proper blades and spinners); landing gear (tyres with hubs, oleo struts, torque links, gear doors); rounded cabin windows and outlined doors; panel lines; flap-track fairings; aerials and lights. |
| 3 | **Airliners and regional and business aircraft:** narrowbody, widebody, jumbo, regionaljet, bizjet, freighter, turboprop: the flight-deck window shapes, wing-to-body fairings, wingtip shapes, the jumbo's upper deck, the freighter's nose door. |
| 4 | **Military, trainer and rotorcraft:** airlifter, fighter, trainer (borrowing from the game's detailed trainer, keeping the drawing's part numbers), helicopter and tiltrotor (rotor heads, blade shapes, tail rotor). |
| 5 | **The two cutaways and the cabin inside:** shaped seats, overhead bins, galleys; the flight deck with the game's style of instrument panel. Then phone tuning and a last check of every model in all four languages. |

## Checks each session

- Every model in the preview from its home view, side, top and front; peel and spread at full; a part picked on
  each; WebGL errors 0 and no console errors; before and after screenshots from the same camera.
- A 375 px phone screen for two models each session.
- The new part-list test passes; `fly.test.mjs` and `deep.test.mjs` still pass.
- The frame rate on a real phone is for the user to check, as with the game; say clearly when it was not.
