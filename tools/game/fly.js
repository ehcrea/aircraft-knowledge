// Let's fly!: a small 3D flying game with the two-seat trainer, drawn with WebGL and no library. The plane flies on the
// lift, drag and stall the lessons teach: a rigid body stepped at a fixed 120 Hz, with simplified pitch, roll and yaw.
// No scores; the plane is the anatomy viewer's trainer model (H3D.geometry). Installed by fly.py. The physics (FLY.sim)
// runs in node too, for tools/tests/fly.test.mjs.
//
// Axes. World: x east, y up, z south (metres; the runway runs east from the origin). Body: x forward, y up, z right.
const FLY = ((t) => {
  // ---------------- small vector and quaternion helpers
  const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const len = (a) => Math.hypot(a[0], a[1], a[2]);
  const norm = (a) => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const qmul = (a, b) => [a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3], a[0] * b[1] + a[1] * b[0] + a[2] * b[3] - a[3] * b[2],
    a[0] * b[2] - a[1] * b[3] + a[2] * b[0] + a[3] * b[1], a[0] * b[3] + a[1] * b[2] - a[2] * b[1] + a[3] * b[0]];
  // body to world, and world to body
  const rot = (q, v) => { const u = [q[1], q[2], q[3]], w = q[0], c = cross(u, v); return add(v, add(mul(c, 2 * w), mul(cross(u, c), 2))); };
  const unrot = (q, v) => rot([q[0], -q[1], -q[2], -q[3]], v);
  const qaxis = (ax, a) => { const s = Math.sin(a / 2); return [Math.cos(a / 2), ax[0] * s, ax[1] * s, ax[2] * s]; };

  // ---------------- the aircraft. Each has its own set: how it flies, how it sits on its wheels, where a flight starts, where
  // the cameras stand, and (added further down) its models, exercises and autopilot. P is the set of the one being flown.
  const G = 9.81, PLANES = {};
  // the trainer: typical values for a two-seat trainer, not the data of any one type. fly.trainer.json holds its recorded
  // flights: a change made for another aircraft must not alter them
  PLANES.trainer = {
    id: 'trainer',
    m: 750, S: 15, b: 10.2, e: 0.75, cd0: 0.045, a: 4.8,
    // per flap setting (up, take-off, landing): C_L at zero angle of attack, stall angle, extra drag
    cl0: [0.15, 0.32, 0.5], as: [0.262, 0.255, 0.244], cdf: [0, 0.012, 0.045], aneg: -0.2,
    pow: 53000, ts: 1800, // engine power times propeller efficiency (W), and the most thrust at low speed (N)
    I: [1000, 1800, 1400], // moments of inertia about the body x (roll), y (yaw) and z (pitch) axes, kg m²
    a0: 0.067, eUp: 0.30, eDown: 0.22, // hands-off angle of attack, and how far full up or down elevator moves it
    roll: 1.0, qref: 0.5 * 1.225 * 41.2 * 41.2, // full roll rate (rad/s) at the reference speed of 80 kt
    // wheels and strike points, body metres from the centre of gravity
    mains: [[-0.70, -1.18, 1.38], [-0.70, -1.18, -1.38]], nose: [1.54, -1.18, 0], skid: [-5.53, -0.09, 0], k: 40000, c: 3000,
    strike: [[[-0.14, 0.82, 5.19], 'wing'], [[-0.14, 0.82, -5.19], 'wing'], [[2.23, -1.02, 0], 'prop'], [[0.6, -0.5, 0], 'belly']],
    cg: 1.124, // height of the centre of gravity, standing on its wheels (m)
    // the wheels: grip along and across (N per m/s, up to a share of the load), rolling drag, brakes, nose-wheel steering
    // (rad), and the fastest touchdown they take (m/s)
    tyre: { along: 3000, across: 8000, roll: 0.06, brake: 0.45, steer: 0.35, hard: 3.2 },
    side: 0.6, // side force from sideslip
    // turning, in rad/s²: the tail's pull to the angle of attack asked for, and its damping; how quickly it takes up a roll,
    // and the dihedral; the fin, the rudder, the ailerons' adverse yaw, and the yaw damping
    turn: { tail: 20, tailD: 6, tailD0: 0.5, roll: 5, dihedral: 2, fin: 6, rudder: 1.5, adverse: 0.4, yawD: 2, yawD0: 0.3, auto: 0.27 }, // auto: how much of the ailerons' yaw the auto-rudder takes out
    rate: { stick: 6, flaps: 0.5, thr: 1.5 }, // how quickly the surfaces, flaps and throttle follow the controls (per s)
    spin: [55, 6], // the propeller's turning, with power and without
    // speeds (m/s) in the air and on the approach, the approach's throttle and path (rad), and heights (m)
    start: { V: 41.2, app: 33.4, appThr: 0.45, path: -0.05, air: 300, final: 150, high: 600, mist: 240 },
    kts: { taxi: 45, rotate: 50 }, // where the hints on the runway change (kt)
    sound: { air: 60, rpm: 45 }, // the speeds (m/s) that set the rush of air and the engine's pitch
    // the cameras: the pilot's eyes (with the 3D cockpit, and without), how far behind and above, to the side, and high
    // behind; and the speed at which the view from behind is neither wide nor narrow
    cam: { eye: [-0.1, 0.54, -0.21], eye2: [-0.05, 0.47, -0.21], back: 13, up: 3.6, side: 24, far: 34, farUp: 9, V: 41 },
    move: [0.38, 0.33, 0.45, 0.28], // how far the elevator, ailerons, rudder and flaps turn as drawn (rad)
  };
  // the glider: typical values for a two-seat training glider, the same as in the glider lesson (600 kg, best glide 34).
  // It has no engine (ts: 0). Its three flap settings are the airbrakes: in, half out, fully out.
  PLANES.glider = {
    id: 'glider',
    soar: true, brakes: true, // it feels the rising air; its flaps are airbrakes
    m: 600, S: 17.5, b: 18, e: 0.97, cd0: 0.0122, a: 5.5,
    cl0: [0.35, 0.3, 0.25], as: [0.2, 0.2, 0.2], cdf: [0, 0.04, 0.08], aneg: -0.2,
    pow: 0, ts: 0, I: [2600, 3300, 900],
    a0: 0.087, eUp: 0.22, eDown: 0.16, roll: 0.55, qref: 0.5 * 1.225 * 25.7 * 25.7,
    // one wheel just behind the centre of gravity and a small one under the nose; the wingtips may touch at low speed
    mains: [[-0.2, -1.05, 0]], nose: [1.9, -0.98, 0], skid: [-5.1, -0.55, 0], k: 40000, c: 3500,
    tips: [[-0.1, 0.55, 8.95], [-0.1, 0.55, -8.95]], strike: [[[2.9, -0.55, 0], 'belly']],
    cg: 0.95, tyre: { along: 2500, across: 7000, roll: 0.05, brake: 0.35, steer: 0.2, hard: 3 },
    side: 0.5, turn: { tail: 20, tailD: 7, tailD0: 0.5, roll: 4, dihedral: 1.2, fin: 5, rudder: 1.5, adverse: 0.6, yawD: 2, yawD0: 0.3, auto: 0.4 },
    rate: { stick: 6, flaps: 1.5, thr: 1.5 }, spin: [0, 0],
    start: { first: 'high', V: 25.7, app: 28, appThr: 0, appFl: 1, path: -0.055, air: 300, final: 150, high: 600, mist: 240 },
    kts: { taxi: 30, rotate: 38 }, sound: { air: 50, rpm: 45 },
    cam: { eye: [1.72, 0.12, 0], eye2: [1.72, 0.12, 0], down: -2.1, back: 18, up: 4.2, side: 28, far: 44, farUp: 11, V: 26 },
    move: [0.38, 0.3, 0.45, 0.5], // (the airbrakes slide: 0 in, 1 out)
  };
  // the floatplane: typical values for a single-engine floatplane, not the data of any one type. It has no wheels and no
  // brakes: two floats carry it, and small rudders at their ends steer it at low speed (see water() below).
  PLANES.floatplane = {
    id: 'floatplane',
    m: 2000, S: 24, b: 14.6, e: 0.75, cd0: 0.05, a: 4.8,
    cl0: [0.33, 0.8, 1.0], as: [0.275, 0.268, 0.26], cdf: [0, 0.015, 0.055], aneg: -0.2,
    pow: 195000, ts: 6800, I: [3000, 4800, 3400],
    a0: 0.067, eUp: 0.30, eDown: 0.22, roll: 0.8, qref: 0.5 * 1.225 * 46 * 46,
    mains: [], nose: null, skid: null, k: 0, c: 0,
    strike: [[[-0.14, 1.3, 7.3], 'wing'], [[-0.14, 1.3, -7.3], 'wing'], [[3.4, -0.75, 0], 'prop']], arcs: [47, 95, 55, 120],
    cg: 1.42, // height of the centre of gravity above the water, afloat (m)
    tyre: { along: 0, across: 0, roll: 0, brake: 0, steer: 0, hard: 2.8 },
    // each float: how far it stands to the side, and points along its keel [x, y] in body metres, from the bow to the stern;
    // step: the notch the water breaks away from (x). k: buoyancy per point (N per m of depth), up to depth d; push: how
    // strongly moving water lifts the bottom; side: grip sideways; hump: the drag at its highest, as a share of the weight on
    // the water, the speed it comes at and how wide it is (m/s); trim: the best nose-up angle for skimming (rad)
    float: { z: 1.35, pts: [[3.1, -1.42], [2.1, -1.72], [1.1, -1.85], [0.1, -1.86], [-1.0, -1.74], [-2.1, -1.61], [-3.1, -1.48]], step: 0,
      k: 6400, d: 0.75, c: 900, push: 1500, side: 900, hump: [0.17, 9.5, 4.2], trim: 0.1, wash: 1.7, rudder: 0.7 },
    side: 0.6, turn: { tail: 20, tailD: 6, tailD0: 0.5, roll: 4.5, dihedral: 1.8, fin: 5, rudder: 1.5, adverse: 0.4, yawD: 2, yawD0: 0.3, auto: 0.3 },
    rate: { stick: 6, flaps: 0.5, thr: 1.2 }, spin: [50, 5],
    start: { first: 'lake', V: 46, app: 33.4, appThr: 0.4, path: -0.05, air: 300, final: 150, high: 600, mist: 240 },
    kts: { taxi: 45, rotate: 48 }, sound: { air: 60, rpm: 50 },
    cam: { eye: [0.774, 0.873, -0.21], eye2: [0.8, 0.86, -0.21], back: 16, up: 4.4, side: 28, far: 40, farUp: 10, V: 46 },
    move: [0.38, 0.33, 0.45, 0.28],
  };
  // the airliner: typical values for a twin-engine, single-aisle airliner, the same as in the lessons (64 t, wing 122.6 m²), not
  // the data of any one type. Its computers fly it (fbw, see flyByWire below), its engines answer slowly, and its wheels fold away.
  PLANES.airliner = {
    id: 'airliner',
    m: 64000, S: 122.6, b: 35.8, e: 0.8, cd0: 0.02, a: 5,
    cl0: [0.25, 0.75, 1.26], as: [0.25, 0.29, 0.31], cdf: [0, 0.025, 0.07], aneg: -0.2, // (slats and flaps: a later stall)
    pow: 0, ts: 236000, fall: 0.0022, spool: [0.05, 0.3], rev: 0.22, // fall: the share of the thrust lost per m/s; spool: how fast the engines speed up from idle, and more once they turn faster; rev: reverse thrust, as a share
    I: [1.3e6, 5e6, 3.8e6], a0: 0.05, eUp: 0.27, eDown: 0.2, roll: 0.4, qref: 0.5 * 1.225 * 71 * 71,
    mains: [[-0.7, -3.5, 3.8], [-0.7, -3.5, -3.8]], nose: [12, -3.282, 0], skid: [-14, -0.55, 0], k: 1.2e6, c: 150000,
    strike: [[[-4.5, 0.4, 17.8], 'wing'], [[-4.5, 0.4, -17.8], 'wing'], [[1.5, -2.55, 5.8], 'belly'], [[1.5, -2.55, -5.8], 'belly'], [[13, -1.6, 0], 'belly'], [[-3, -1.9, 0], 'belly']],
    cg: 3.253, tyre: { along: 250000, across: 400000, roll: 0.015, brake: 0.36, auto: 0.2, steer: 0.5, fade: 9, hard: 3.5 },
    gear: { cd: 0.02, time: 7 }, spoil: { lift: 0.75, cd: 0.07 }, // the wheels' drag, and the seconds they take
    fbw: { pitch: 0.05, roll: 0.26, bank: 0.576, most: 0.785, lift: 0.12 }, // path (rad/s) and roll rate at full stick, the bank it keeps and the most it allows, and the angle of attack at full stick on the runway
    side: 0.6, turn: { tail: 3.2, tailD: 2.4, tailD0: 0.3, roll: 1.8, dihedral: 0.5, fin: 1.4, rudder: 0.8, adverse: 0.03, yawD: 1, yawD0: 0.2, auto: 0.06 },
    rate: { stick: 3, flaps: 0.16, thr: 0.35 }, spin: [40, 20], home: 2, // home: the runway it starts from and lands on
    start: { V: 108, app: 71, appThr: 0.25, path: -0.0524, air: 900, final: 330, high: 1500, mist: 400, x: { air: -3000, final: -6000, mist: -7300, high: -3000 } },
    kts: { taxi: 100, rotate: 138 }, sound: { air: 130, rpm: 200, pitch: 2.6 }, map: 8000,
    cam: { eye: [14.55, 0.98, -0.53], eye2: [14.55, 0.98, -0.53], down: -2.3, back: 48, up: 12, side: 70, far: 110, farUp: 26, V: 95 },
    move: [0.38, 0.33, 0.45, 0.28],
  };
  // the helicopter: the size and mass of a six-tonne, twin-engine helicopter, flying at 5 t; the rest are typical values, not the
  // data of any one type. It has no wing: a rotor carries it (see stepRotor below), and hoverHelp makes it easy to hold.
  PLANES.helicopter = {
    id: 'helicopter',
    m: 5000, S: 1, b: 13.2, e: 1, cd0: 0, a: 0, cl0: [0, 0, 0], as: [1, 1, 1], cdf: [0, 0, 0], aneg: -1, pow: 1.4e6, ts: 1,
    // the rotor: its radius (m), turning speed (rad/s), solidity (the share of the disc the blades cover) and lift slope; the blade
    // angle with the lever right down and right up (rad); the power its blades take to turn (W); how much spin it stores (kg m²);
    // its hub (body metres); and the power lost to the tail rotor
    rotor: { R: 6.6, om: 34, sol: 0.108, a: 5.7, th: [0.012, 0.262], p0: 210000, J: 6000, hub: [0, 2.2, 0], tail: 1.08 },
    I: [9000, 28000, 26000], flat: [2.2, 14, 11], // the body's drag area, seen from ahead, from above and from the side (m²)
    lean: { hover: 0.27, bank: 0.5, wn: 3.2, damp: 0.85, yaw: 0.8 }, // the lean at full stick (rad), low down and in a turn; how quickly it takes it up; and the turn at full pedal (rad/s)
    mains: [[-1.7, -1.75, 1.55], [-1.7, -1.75, -1.55]], nose: [3.5, -1.75, 0], skid: null, k: 130000, c: 16000,
    tyre: { along: 20000, across: 30000, roll: 0.03, brake: 0.5, steer: 0, hard: 3, side: 3 },
    strike: [[[-7.6, -0.32, 0], 'tail'], [[-9.2, 1.5, 0.42], 'tail'], [[6.6, 2.2, 0], 'blade'], [[-4.7, 2.2, 4.7], 'blade'], [[-4.7, 2.2, -4.7], 'blade'], [[0, 2.2, 6.6], 'blade'], [[0, 2.2, -6.6], 'blade'], [[4.6, -0.9, 0], 'belly']],
    cg: 1.63, rate: { stick: 5, flaps: 1, thr: 2 },
    start: { first: 'pad', V: 31, app: 25, air: 300, final: 120, high: 300, mist: 120 },
    kts: { taxi: 20, rotate: 20 }, sound: { air: 80, rpm: 100 },
    cam: { eye: [2.75, 0.42, 0.5], eye2: [2.75, 0.42, 0.5], back: 24, up: 6, side: 34, far: 52, farUp: 13, V: 40 },
    move: [0.05, 0.05, 0, 0], // (how far the rotor's disc leans with the stick)
  };
  // the drone: the one of the lesson "How a drone flies", 1.4 kg with four rotors 24 cm across and a battery of 70 Wh. The rest are
  // typical values. It has no wing either: see stepQuad and quadHelp below. (Hidden with 'soon' until its display and exercises are made.)
  PLANES.drone = {
    id: 'drone', map: 380,
    m: 1.4, S: 1, b: 0.56, e: 1, cd0: 0, a: 0, cl0: [0, 0, 0], as: [1, 1, 1], cdf: [0, 0, 0], aneg: -1, pow: 700, ts: 1,
    // its rotors: where they stand (metres ahead and to the side), their radius, the most each lifts (times its share of the weight),
    // how quickly they change speed (s), the twist each newton of lift gives (m); and the power: the share that becomes moving air, and
    // what the blades' own drag takes (W). Hovering takes 153 W, as in the lesson
    quad: { arm: 0.16, up: 0.05, R: 0.12, most: 2.2, lag: 0.045, twist: 0.016, eta: 0.62, p0: 29.5, wh: 70 },
    I: [0.013, 0.022, 0.013], flat: [0.022, 0.035, 0.022],
    lean: { max: 25 * Math.PI / 180, wn: 9, damp: 0.9, yaw: 1.7 }, // the most it leans; how quickly it takes a lean up; the turn at full pedal (rad/s)
    go: { V: 15, up: 4, down: 3, home: 8, high: 30 }, fence: { r: 500, h: 120 }, // its speeds (m/s); the height it comes home at; and the edge it does not cross
    low: { warn: 0.25, home: 0.15, land: 0.05 }, // the battery: when to say so, to come home by itself, and to land where it is
    legs: [[0.1, -0.12, 0.1], [0.1, -0.12, -0.1], [-0.1, -0.12, 0.1], [-0.1, -0.12, -0.1]], k: 340, c: 8, hard: 2.5, side: 1.6,
    cg: 0.11, rate: { stick: 8, flaps: 1, thr: 4 },
    start: { first: 'pad', V: 0, app: 0, air: 30, final: 30, high: 60, mist: 30, low: 30 },
    kts: { taxi: 20, rotate: 20 }, sound: { air: 20, rpm: 100 },
    cam: { eye: [0.16, -0.03, 0], eye2: [0.16, -0.03, 0], back: 3, up: 1, side: 4, far: 7, farUp: 2.5, V: 12 },
    move: [0, 0, 0, 0],
  };
  // the hot-air balloon: the one of the lesson "Lighter than air", 2,200 m³ on a 10 °C morning, 560 kg with its basket, gas and people. It has
  // no wing and no way to steer: see stepBalloon and balloonHelp below.
  PLANES.balloon = {
    id: 'balloon',
    m: 560, S: 1, b: 16.2, e: 1, cd0: 0, a: 0, cl0: [0, 0, 0], as: [1, 1, 1], cdf: [0, 0, 0], aneg: -1, pow: 1, ts: 1,
    // its volume (m³), widest radius and height (m), its area seen from above (m²) and drag; the flame's heat that stays inside (W) and the gas it
    // burns (kg/s, on board: kg); the heat lost through the cloth (W for each m² and degree) and its area; the hot air the open vent lets out (m³/s);
    // and the air inside (°C): when to warn, and where the burner stops
    balloon: { V: 2200, R: 8.1, top: 21.3, A: 206, cd: 0.5, heat: 1.5e6, burn: 2e6 / 46.4e6, gas: 60, loss: 3.5, cloth: 824, vent: 60, warn: 110, hot: 120 },
    go: { up: 4.5, down: 2.5, top: 900 }, hard: 3, side: 6, // (flight manuals limit climb and descent to 5 m/s)
    at: [-1340, 4320], map: 2200, hdg: 330, edge: 4000, sky: ['clear', 'few'], // where it lifts off, the way one looks, how far is far, and the weather for it
    cg: 0.6, rate: { stick: 5, flaps: 1, thr: 2 },
    start: { first: 'pad', V: 0, app: 0, air: 200, final: 150, high: 400, mist: 150, low: 150 },
    kts: { taxi: 20, rotate: 20 }, sound: { air: 20, rpm: 100 }, strike: [],
    cam: { eye: [0, 1.1, 0], eye2: [0, 1.1, 0], back: 38, up: 9, side: 38, far: 60, farUp: 130, V: 5 },
    move: [0, 0, 0, 0],
  };
  let P = PLANES.trainer;
  const derive = (Q) => { Q.W = Q.m * G; Q.AR = Q.b * Q.b / Q.S; Q.k2 = 1 / (Math.PI * Q.e * Q.AR); return Q; };
  derive(P);
  // the ICAO standard atmosphere, as in the app's PHYS.rho
  const rho = (h) => { if (h <= 11000) { const T = 288.15 - 0.0065 * h; return 1.225 * Math.pow(T / 288.15, 4.25588); } return 0.36392 * Math.exp(-(h - 11000) / 6341.62); };
  const clmax = (f) => P.cl0[f] + P.a * P.as[f];
  // lift and drag coefficients at angle of attack al (rad) with flap setting f (0, 1, 2; fractions blend)
  function coef(al, f) {
    const i = Math.min(1, Math.floor(f)), u = f - i, mix = (arr) => arr[i] + (arr[Math.min(2, i + 1)] - arr[i]) * u;
    const c0 = mix(P.cl0), as = mix(P.as), cdf = mix(P.cdf), cmax = c0 + P.a * as, cmin = c0 + P.a * P.aneg;
    let cl;
    if (al > as) { const post = cmax * (1 - 0.35 * Math.min(1, (al - as) / 0.08)), w = clamp((al - 0.45) / 0.3, 0, 1); cl = post * (1 - w) + 1.8 * Math.sin(al) * Math.cos(al) * w; }
    else if (al < P.aneg) { const post = cmin * (1 - 0.35 * Math.min(1, (P.aneg - al) / 0.08)), w = clamp((-al - 0.45) / 0.3, 0, 1); cl = post * (1 - w) + 1.8 * Math.sin(al) * Math.cos(al) * w; }
    else cl = c0 + P.a * al;
    const cll = clamp(cl, cmin, cmax);
    const cd = P.cd0 + cdf + P.k2 * cll * cll + 1.2 * Math.max(0, Math.abs(Math.sin(al)) - Math.sin(al > 0 ? as : -P.aneg));
    return { cl, cd, as, stalled: al > as || al < P.aneg };
  }
  const thrust = (thr, v) => P.fall ? thr * P.ts * Math.max(0.2, 1 - P.fall * v) : thr * Math.min(P.ts, P.pow / Math.max(v, 5));
  const vstall = (f, h) => Math.sqrt(2 * P.W / (rho(h || 0) * P.S * clmax(f)));

  // ---------------- the wind: where it blows from (degrees), its speed 10 m up (kt) and its gusts (kt). Near the
  // ground it is weaker, V = V10 (h ÷ 10 m)^0.15 (the usual rule over open country), the same above 300 m. Gusts are a
  // smooth mix of slow waves, so a run is the same every time. A new wind builds up over 8 s. Returns the air's
  // velocity (world, m/s) at h metres above the ground.
  const KT = 1852 / 3600;
  function windVec(W, t, h) {
    if (!W || !(W.kt > 0 || W.gust > 0)) return null;
    const D = W.from * Math.PI / 180, d = [-Math.sin(D), 0, Math.cos(D)], x = [Math.cos(D), 0, Math.sin(D)], g = (W.gust || 0) * KT;
    const along = W.kt * KT * Math.pow(clamp(h, 1, 300) / 10, 0.15) + g * (0.5 * Math.sin(0.53 * t + 1.1) + 0.3 * Math.sin(1.37 * t + 0.4) + 0.2 * Math.sin(2.9 * t + 2.3));
    const side = g * 0.35 * Math.sin(0.81 * t + 0.7), vert = g * 0.12 * Math.sin(1.13 * t + 1.9) * Math.min(1, Math.max(0, h) / 30);
    return [d[0] * along + x[0] * side, vert, d[2] * along + x[2] * side];
  }
  // the balloon's morning: calm cool air drains down the valley one way, and higher up the wind turns round to another. Each layer: its height
  // above the lake (m), the direction the air goes TO (degrees, counted on past 360 as it turns), and its speed (m/s). In between they blend
  const LAYER = [[0, 330, 2], [60, 332, 3.9], [220, 335, 5.9], [330, 440, 6.5], [460, 550, 8.4], [700, 560, 9.1]];
  function layerAt(y) {
    let i = 0; while (i < LAYER.length - 2 && y > LAYER[i + 1][0]) i++; const a = LAYER[i], b = LAYER[i + 1], u = clamp((y - a[0]) / (b[0] - a[0]), 0, 1);
    return { to: a[1] + (b[1] - a[1]) * u, v: a[2] + (b[2] - a[2]) * u };
  }
  // the air's velocity at y metres above the lake and h above the ground, which slows the air close to it
  function morning(y, h) { const q = layerAt(y), a = q.to * Math.PI / 180, v = q.v * (0.4 + 0.6 * smooth(h / 60)); return [Math.sin(a) * v, 0, -Math.cos(a) * v]; }
  // a changed wind (S.wold to S.wind, from time S.wt0) blends over 8 s
  function windAt(S, h) {
    if (P.balloon) return morning(S.p[1], h);
    const a = windVec(S.wind, S.t, h), b = windVec(S.wold, S.t, h); if (!a && !b) return [0, 0, 0];
    const up = clamp((S.t - S.wt0) / 8, 0, 1), z = [0, 0, 0];
    return up >= 1 ? a || z : add(mul(a || z, up), mul(b || z, 1 - up));
  }
  // ---------------- rising air, for the aircraft that soar. A thermal stands under each of the first 40 clouds and moves with
  // it: 4 m/s in the middle at midday, falling away with the distance r as e^−(r/R)² (R about 150 m), with gently sinking
  // air around it. It starts near the ground and ends at the cloud's base. With a clear sky the thermals are there too, but
  // weaker and unmarked. None under an overcast, in rain or mist, or when the sun is low.
  const THERMALS = 40, HEAT = { morning: 0.7, midday: 1, afternoon: 1 };
  function heat() { if (G0.ex && G0.ex.def.still) return 0; const W = WX[G0.wx]; return (HEAT[G0.tod] || 0) * (W.n ? W.sun : G0.wx === 'clear' ? 0.7 : 0); }
  // the thermals within d metres of a point: middle, radius, the height they end at, and how strong they are (m/s)
  function thermals(x, z, d) {
    const k = 4 * heat(), W = WX[G0.wx], D = G0.cdr, T = 9000, out = []; if (!k) return out;
    for (const c of clouds().slice(0, THERMALS)) {
      const tx = c.x + D[0], tz = c.z + D[1], cx = tx + Math.round((x - tx) / T) * T, cz = tz + Math.round((z - tz) / T) * T;
      if (Math.hypot(cx - x, cz - z) < d) out.push({ x: cx, z: cz, R: 150 * (0.8 + 0.2 * c.s), top: W.base + c.j * W.spread, w: k });
    }
    return out;
  }
  function rising(p) {
    let w = 0; const g = ground(p[0], p[2]);
    for (const q of thermals(p[0], p[2], 700)) {
      const u = Math.hypot(p[0] - q.x, p[2] - q.z) / q.R, up = smooth((p[1] - g) / 120) * (1 - smooth((p[1] - q.top + 100) / 100));
      w += q.w * up * (Math.exp(-u * u) - 0.15 * Math.exp(-Math.pow((u - 2) / 0.6, 2)));
    }
    return w;
  }
  // the variometer's sound for a climb of v m/s: beeps that get higher and faster the better the climb, a low steady tone
  // in strong sink, and silence in between. rate 0 is a steady tone.
  const beep = (v) => v > 0.2 ? { hz: 480 + 110 * Math.min(v, 6), rate: 1.6 + 1.1 * Math.min(v, 6), on: 1 } : v < -1.8 ? { hz: Math.max(180, 300 + 25 * v), rate: 0, on: 0.6 } : { hz: 480, rate: 0, on: 0 };

  // the difference between two directions, in degrees from −180 to 180
  const adiff = (a, b) => ((a - b + 540) % 360) - 180;

  // ---------------- the ground: the airfield is flat; gentle hills rise around it and fade out far away
  const FIELD = { x0: -700, x1: 1300, z0: -300, z1: 300 };
  // the hills reach this far from the airfield (m); beyond, a flat plain. The world is 24 km across.
  const HILLS = 9900, WORLD = 24000;
  // the runways: the home field's 09/27, and a second field 8 km to the north-east with a 1,100 m runway 04/22. Each:
  // its middle, its direction (heading in degrees), length and width (m)
  const RWYS = [{ c: [390, 0], hdg: 90, len: 900, w: 30, ids: ['09', '27'] }, { c: [6800, -4600], hdg: 40, len: 1100, w: 30, ids: ['04', '22'] },
    // the large airport on the plain beyond the hills, 12 km to the south-east: a long paved runway for the airliner (aim: how far in one touches down)
    { c: [7950, 9115], hdg: 50, len: 2500, w: 45, ids: ['05', '23'], big: true, aim: 300 }]
    .map((r) => { const a = r.hdg * Math.PI / 180, dir = [Math.sin(a), 0, -Math.cos(a)], right = [Math.cos(a), 0, Math.sin(a)];
      return Object.assign(r, { dir, right, A: [r.c[0] - dir[0] * r.len / 2, 0, r.c[1] - dir[2] * r.len / 2], B: [r.c[0] + dir[0] * r.len / 2, 0, r.c[1] + dir[2] * r.len / 2] }); });
  const smooth = (u) => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
  // the lake (its water at height 0, the ground around it eased down to meet it) and the village's middle
  const LAKE = { c: [-400, 2900], r: 430 }, VILLAGE = { c: [1500, -3000] };
  // the line for taking off from the lake and landing on it: towards the north-north-east, where the ground beyond the shore
  // rises least; about 1,100 m of water. T: just off the southern shore; dir and right as for a runway
  const LANE = ((h) => { const a = h * Math.PI / 180, dir = [Math.sin(a), 0, -Math.cos(a)]; return { hdg: h, len: 1080, dir, right: [Math.cos(a), 0, Math.sin(a)], T: [LAKE.c[0] - dir[0] * 425, 0, LAKE.c[1] - dir[2] * 425] }; })(25);
  // the helicopter pads: where, and the heading a flight from there starts on. Two lie flat on an airfield; the other three stand on
  // uneven ground, so they are raised: level on top (PAD_R metres to each side), with banks that slope down to the ground
  const PADS = [{ id: 'home', c: [430, -72], hdg: 90 }, { id: 'big', c: [8494, 8939], hdg: 50 }, { id: 'hill', c: [1303, -1254], hdg: 0, up: true, sock: true },
    { id: 'village', c: [1560, -2962], hdg: 240, up: true }, { id: 'shore', c: [-680, 3309], hdg: 25, up: true, sock: true }], PAD_R = 11, BANK = 5;
  const padDir = (A) => { const a = A.hdg * Math.PI / 180; return { dir: [Math.sin(a), 0, -Math.cos(a)], rt: [Math.cos(a), 0, Math.sin(a)] }; };
  function padTop(A) {
    if (!A.up) return 0; if (A.top != null) return A.top; const { dir, rt } = padDir(A); let hi = -1e9;
    for (let u = -PAD_R; u <= PAD_R; u += 1) for (let v = -PAD_R; v <= PAD_R; v += 1) { const x = A.c[0] + dir[0] * u + rt[0] * v, z = A.c[1] + dir[2] * u + rt[2] * v; hi = Math.max(hi, meshH(x, z), ground(x, z)); }
    return (A.top = hi + 0.2);
  }
  // the ground a helicopter can stand on: the pads, their banks, and everywhere else the ground (or the lake's water, for land)
  function padH(x, z) {
    for (const A of PADS) { if (!A.up || Math.abs(x - A.c[0]) > 25 || Math.abs(z - A.c[1]) > 25) continue; const { dir, rt } = padDir(A), dx = x - A.c[0], dz = z - A.c[1], d = Math.max(Math.abs(dx * dir[0] + dz * dir[2]), Math.abs(dx * rt[0] + dz * rt[2])) - PAD_R;
      if (d < BANK) { const t = padTop(A); return d <= 0 ? t : Math.max(ground(x, z), t + (ground(x, z) - t) * d / BANK); } }
    return null;
  }
  const firm = (x, z) => { const h = padH(x, z); return h == null ? ground(x, z) : h; }, land = (x, z) => { if (P.quad) return meadowH(x, z); if (P.balloon) return grass(x, z); const h = P.rotor ? padH(x, z) : null; return h == null ? surf(x, z) : h; };
  // the jetty to the left of its start (the river leaves the lake on the right), in metres along that line (u) and to the right of it (v); at: where a floatplane is tied up.
  // Afloat, a wing, the nose or a float that comes into the space around the two stops the flight.
  const JETTY = { u0: -29, u1: 22, v0: -57.9, v1: -55.1, at: [6, -53.1] };
  const docked = (S) => [[3.4, 0, 0], [0, 0, 7.3], [0, 0, -7.3], [3.5, 0, 1.35], [3.5, 0, -1.35], [-3.5, 0, 1.35], [-3.5, 0, -1.35]].some((b) => { const p = add(S.p, rot(S.q, b)), x = p[0] - LANE.T[0], z = p[2] - LANE.T[2], u = x * LANE.dir[0] + z * LANE.dir[2], v = x * LANE.right[0] + z * LANE.right[2]; return u > -30 && u < 23 && v < -44.5 && v > -61; });
  // rolling hills, and from 5 km out a higher range behind them
  const hillH = (x, z) => 55 + 50 * Math.sin(x / 640 + 1.3) * Math.cos(z / 820 - 0.4) + 32 * Math.sin(x / 300 + z / 410) + 16 * Math.cos(x / 170 - z / 230)
    + 110 * smooth((Math.hypot(x - 300, z) - 5000) / 2500) * Math.max(0, 0.35 + 0.65 * Math.sin(x / 1300 + 0.6) * Math.cos(z / 1500 + 0.9));
  // In line with each runway the ground stays low, well under the 3° path to it: rising at most 2.2 m in 100, with
  // the valley's sides easing up over 450 m
  function ground(x, z) {
    let h = ground0(x, z); if (h <= 0) return h;
    for (const RW of RWYS) {
      const ex = x - RW.c[0], ez = z - RW.c[1], out = Math.abs(ex * RW.dir[0] + ez * RW.dir[2]) - RW.len / 2; if (out <= 0 || out > 6500) continue;
      const cap = out * 0.022 + 60 * smooth((out - 5000) / 1500); if (h <= cap) continue;
      const w = 1 - smooth((Math.abs(ex * RW.right[0] + ez * RW.right[2]) - 130) / 450); h += (Math.min(h, cap) - h) * w * (1 - smooth((out - 5500) / 1000));
    }
    // and south of the lake, in line with its landing line
    { const ex = x - LANE.T[0], ez = z - LANE.T[2], out = -(ex * LANE.dir[0] + ez * LANE.dir[2]) - 30;
      if (out > 0 && out < 4000) { const cap = 1.2 + out * 0.022, w = 1 - smooth((Math.abs(ex * LANE.right[0] + ez * LANE.right[2]) - 130) / 450); if (h > cap) h += (cap - h) * w * (1 - smooth((out - 3000) / 1000)); } }
    return h;
  }
  function ground0(x, z) {
    const dx = Math.max(FIELD.x0 - x, 0, x - FIELD.x1), dz = Math.max(FIELD.z0 - z, 0, z - FIELD.z1), d = Math.hypot(dx, dz);
    const R2 = RWYS[1], ex = x - R2.c[0], ez = z - R2.c[1], al = Math.abs(ex * R2.dir[0] + ez * R2.dir[2]), ac = Math.abs(ex * R2.right[0] + ez * R2.right[2]);
    const d2 = Math.hypot(Math.max(al - 600, 0), Math.max(ac - 130, 0));
    // flat for 380 m round the other two fields: more than a 250 m cell's diagonal, so no slope of the ground as drawn reaches their paving
    const R3 = RWYS[2], fx = x - R3.c[0], fz = z - R3.c[1], d3 = Math.hypot(Math.max(Math.abs(fx * R3.dir[0] + fz * R3.dir[2]) - 1550, 0), Math.max(Math.abs(fx * R3.right[0] + fz * R3.right[2] - 300) - 480, 0));
    const r = Math.hypot(x - 300, z), m = smooth((d - 150) / 900) * smooth((d2 - 380) / 900) * smooth((d3 - 380) / 900) * (1 - smooth((r - HILLS) / 1800))
      * (0.25 + 0.75 * smooth((Math.hypot(x - VILLAGE.c[0], z - VILLAGE.c[1]) - 250) / 500));
    // the lake: a shallow basin 4 m deep, its banks rising gently out of the water
    const dl = Math.hypot(x - LAKE.c[0], z - LAKE.c[1]), lk = smooth((dl - LAKE.r + 60) / 420), bank = 1 - smooth((dl - LAKE.r - 500) / 300);
    if (bank > 0) { const hl = hillH(x, z); return lk * (m * Math.max(0, hl) + bank * 1.2) - (1 - lk) * 4; }
    if (m <= 0) return 0;
    return m * Math.max(0, hillH(x, z));
  }

  // is this point on the lake, and the height of what lies below: its water (at 0) or the ground
  const onLake = (x, z) => Math.hypot(x - LAKE.c[0], z - LAKE.c[1]) < LAKE.r + 320 && ground(x, z) < 0;
  const surf = (x, z) => { const g = ground(x, z); return g < 0 && Math.hypot(x - LAKE.c[0], z - LAKE.c[1]) < LAKE.r + 320 ? 0 : g; };

  // the ground as drawn: the triangles of the 125 m grid near the field (250 m further out), so that roads and the
  // river lie on it rather than floating above or sinking into it
  function meshH(x, z) {
    const inner = x >= -3700 && x < 4300 && z >= -4000 && z < 4000, D = inner ? 125 : 250, x0 = inner ? -3700 : 300 - WORLD / 2, z0 = inner ? -4000 : -WORLD / 2;
    const cx = x0 + Math.floor((x - x0) / D) * D, cz = z0 + Math.floor((z - z0) / D) * D, u = (x - cx) / D, v = (z - cz) / D;
    const h0 = ground(cx, cz), h1 = ground(cx + D, cz), h2 = ground(cx + D, cz + D), h3 = ground(cx, cz + D);
    return v > u ? h0 + v * (h3 - h0) + u * (h2 - h3) : h0 + u * (h1 - h0) + v * (h2 - h1);
  }
  // the scenery, all original and generic: a lake 3 km south-west with a river running from it, a village 3 km to
  // the north-east, and the roads from the village to both airfields. Made once, the same on every visit.
  const distPoly = (x, z, P) => { let d = 1e9; for (let i = 0; i + 1 < P.length; i++) { const [ax, az] = P[i], [bx, bz] = P[i + 1], ex = bx - ax, ez = bz - az, L2 = ex * ex + ez * ez;
    const t = L2 ? clamp(((x - ax) * ex + (z - az) * ez) / L2, 0, 1) : 0; d = Math.min(d, Math.hypot(x - ax - t * ex, z - az - t * ez)); } return d; };
  let SCN0 = null;
  function scenery() {
    if (SCN0) return SCN0;
    const R2 = RWYS[1], at2 = (u, v) => [R2.A[0] + R2.dir[0] * u + R2.right[0] * v, R2.A[2] + R2.dir[2] * u + R2.right[2] * v];
    const V = VILLAGE.c;
    const roads = [[V, [1150, -1900], [650, -800], [330, -420], [300, -160]], [V, [3500, -3500], [5300, -3950], at2(-220, -70), at2(-220, 140), at2(470, 140)],
      [[V[0] - 330, V[1] + 190], [V[0] + 330, V[1] - 190]]];
    // the river: from the lake's far shore it follows the lowest ground it can find, turning gently, out to the plain
    const river = []; let x = LAKE.c[0] - 120, z = LAKE.c[1] + LAKE.r - 10, a = Math.PI * 0.62; const aT = Math.atan2(LAKE.c[1], LAKE.c[0] - 300);
    river.push([x, z]);
    for (let k = 0; k < 170; k++) {
      let best = null;
      for (let s = -2; s <= 2; s++) { const b = a + s * 0.22, nx = x + Math.cos(b) * 70, nz = z + Math.sin(b) * 70, h = meshH(nx, nz) + Math.abs(s) * 1.5 + 60 * (1 - Math.cos(b - aT)) + (Math.hypot(nx - 390, nz) < 1500 ? 1e4 : 0) + (Math.hypot(nx - LAKE.c[0], nz - LAKE.c[1]) < LAKE.r + 40 ? 1e4 : 0);
        if (!best || h < best[0]) best = [h, b, nx, nz]; }
      [, a, x, z] = best; river.push([x, z]); if (Math.hypot(x - 300, z) > HILLS + 600) break;
    }
    // the village: houses along its two streets, a church with a tower at the crossing
    let sd = 11; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, houses = [];
    for (const P of [roads[0].slice(0, 2), roads[2]]) {
      const [ax, az] = P[0], [bx, bz] = P[1], L = Math.hypot(bx - ax, bz - az), ux = (bx - ax) / L, uz = (bz - az) / L;
      for (let t = 30; t < Math.min(L, 700); t += 24 + rnd() * 14) for (const s of [1, -1]) {
        if (rnd() < 0.25) continue; const cx = ax + ux * t - uz * s * (15 + rnd() * 4), cz = az + uz * t + ux * s * (15 + rnd() * 4);
        if (Math.hypot(cx - V[0], cz - V[1]) < 40 || houses.some((h) => Math.hypot(h.x - cx, h.z - cz) < 16) || roads.some((P) => distPoly(cx, cz, P) < 13)) continue;
        houses.push({ x: cx, z: cz, a: Math.atan2(uz, ux), w: 8 + rnd() * 4, d: 7 + rnd() * 3, h: 3 + rnd() * 3.5, wall: ['#EDE6D6', '#E4D7BF', '#F2EEE6', '#D9CBB2', '#E8DCCB'][Math.floor(rnd() * 5)], roof: ['#9E4A35', '#8A3D2E', '#6E6A66', '#A85C3C'][Math.floor(rnd() * 4)] });
      }
    }
    // the farm road over the bridge, in two halves that end where the bridge begins
    const B = bridge(river); roads.push([B.at(-BR0, 0), B.at(-BR0 - 60, 6), [-900, 4958], [-760, 4940], [-662, 4905]], [B.at(BR0, 0), B.at(BR0 + 60, -8), [-1400, 4735], [-1500, 4600]]);
    return (SCN0 = { roads, river, houses });
  }

  // ---------------- three landmarks to find: a castle in ruins on a hill, a windmill on another, and a stone bridge over the river
  // with a farm at the end of its road. Each has its place c, the angle a of its own axes (u, v), its foot b, and its solid parts,
  // which are used twice: to draw it, and to tell when an aircraft flies into it
  const CASTLE = { c: [-1900, 3200], a: 0.35, h: 25 }, MILL = { c: [2300, -2500], a: Math.atan2(1246, -997), h: 24, R: 9.4 }, FARM = { c: [-640, 4905], a: 0.25 };
  const local = (L, u, v) => [L.c[0] + Math.cos(L.a) * u - Math.sin(L.a) * v, L.c[1] + Math.sin(L.a) * u + Math.cos(L.a) * v];
  const lowest = (L, d) => { let h = 1e9; for (const u of [-d, 0, d]) for (const v of [-d, 0, d]) h = Math.min(h, meshH(...local(L, u, v))); return h; };
  // the bridge crosses the river as it is drawn: from the river's own line. s runs across the water, from the farm's side; deck(s): the road's height
  const BR0 = 38; let BRIDGE0 = null;
  function bridge(river = scenery().river) {
    if (BRIDGE0) return BRIDGE0; const [ax, az] = river[23], [bx, bz] = river[25], L = Math.hypot(bx - ax, bz - az), t = [(bx - ax) / L, (bz - az) / L], n = [-t[1], t[0]], c = river[24];
    const at = (s, o) => [c[0] + n[0] * s + t[0] * o, c[1] + n[1] * s + t[1] * o], h0 = meshH(...at(-BR0, 0)) + 0.5, h1 = meshH(...at(BR0, 0)) + 0.5, y = meshH(...c) + 0.7, rise = y + 6.4 - (h0 + h1) / 2;
    return (BRIDGE0 = { c, t, n, at, y, w: 3.4, h: 8, deck: (s) => h0 + (h1 - h0) * (s / BR0 + 1) / 2 + rise * (0.5 + 0.5 * Math.cos(Math.PI * clamp(s / BR0, -1, 1))),
      // the three arches: where the middle of each is, half its width, and how high it is
      arches: [[-14, 5, 3.3], [0, 6, 4.9], [14, 5, 3.3]] });
  }
  const TOWERS = [[-23, -17, 6.6, 24], [23, 17, 5.4, 15], [-23, 17, 3.2, 12], [23, -17, 3.2, 11.5], [-4.6, 17.4, 2.5, 11], [4.6, 17.4, 2.5, 11]]; // u, v, radius, height
  // the walls: from, to, height, and for the broken one, how much of it still stands along its length
  const WALLS = [[-23, -17, 23, -17, 8.6], [-23, 17, -23, -17, 8.6], [-23, 17, -4.6, 17, 8.6], [4.6, 17, 23, 17, 8.6], [23, -17, 23, 17, 8.6, [1, 1, 0.92, 0.7, 0.62, 0.38, 0.2, 0.1, 0.06, 0.12, 0.34, 0.5, 0.78, 0.86]]];
  let BUILT = null;
  function built() {
    if (BUILT) return BUILT; const cb = CASTLE.b = lowest(CASTLE, 24), mb = MILL.b = lowest(MILL, 5), B = bridge(); MILL.hub = [...local(MILL, 4.5, 0), mb + 14.2];
    return (BUILT = [
      { c: CASTLE.c, r: 45, top: cb + 28, parts: [...TOWERS.map(([u, v, r, h]) => ({ c: local(CASTLE, u, v), r, y: cb + h })), ...WALLS.filter((w) => !w[5]).map(([u0, v0, u1, v1, h]) => ({ a: local(CASTLE, u0, v0), b: local(CASTLE, u1, v1), w: 1.2, y: cb + h })),
        { a: local(CASTLE, 23, -17), b: local(CASTLE, 23, -6), w: 1.2, y: cb + 6 }] },
      { c: MILL.c, r: 20, top: mb + 26, parts: [{ c: MILL.c, r: 4.3, y: mb + 17.5 }, { hub: true }] },
      { c: B.c, r: 45, top: B.y + 9, parts: [{ bridge: true }] }]);
  }
  // does a point lie inside one of them?
  function solid([x, y, z]) {
    for (const L of built()) { if (y > L.top || Math.abs(x - L.c[0]) > L.r || Math.abs(z - L.c[1]) > L.r) continue;
      for (const p of L.parts) {
        if (p.bridge) { const B = bridge(), dx = x - B.c[0], dz = z - B.c[1], s = dx * B.n[0] + dz * B.n[1]; if (Math.abs(s) < BR0 && Math.abs(dx * B.t[0] + dz * B.t[1]) < B.w && y < B.deck(s) + 0.9) return true; continue; }
        // the turning sails: a thin disc in front of the tower
        if (p.hub) { const [hx, hz, hy] = MILL.hub, f = (x - hx) * Math.cos(MILL.a) + (z - hz) * Math.sin(MILL.a), g = (z - hz) * Math.cos(MILL.a) - (x - hx) * Math.sin(MILL.a); if (Math.abs(f) < 0.7 && Math.hypot(g, y - hy) < MILL.R) return true; continue; }
        if (y < p.y && (p.r ? Math.hypot(x - p.c[0], z - p.c[1]) < p.r : distPoly(x, z, [p.a, p.b]) < p.w)) return true;
      } }
    return false;
  }
  // an aircraft hits with the points that would touch the ground first, its wheels and its middle
  const crash = (S) => !P.quad && built().some((L) => S.p[1] < L.top + 25 && Math.hypot(S.p[0] - L.c[0], S.p[2] - L.c[1]) < L.r + 30) && [[0, 0, 0], ...P.strike.map((q) => q[0]), ...(P.mains || [])].some((q) => solid(add(S.p, rot(S.q, q))));

  // ---------------- the state, and one fixed step
  // A state: p (centre of gravity, world), v (velocity, world), q (attitude), w (body rates: roll, yaw left, pitch up),
  // the control surfaces as they are (el, ai, ru, fl), the throttle, the time; mode 'fly' or 'stopped' with why.
  // wind: { from, kt, gust } or none. 'mist' is a long final approach, off to the right of the centre line.
  function newState(where, wind) {
    const S = { p: [0, P.cg, 0], v: [0, 0, 0], q: [1, 0, 0, 0], w: [0, 0, 0], el: 0, ai: 0, ru: 0, fl: 0, thr: 0, t: 0, mode: 'fly', why: '', prop: 0,
      al: 0, be: 0, V: 0, wheels: 0, stall: false, n: 1, acc: 0, wind: wind && (wind.kt > 0 || wind.gust > 0) ? Object.assign({ gust: 0 }, wind) : null, wt0: -99, wv: [0, 0, 0] };
    if (P.rotor) return rotorState(S, where);
    if (P.quad) return quadState(S, where);
    if (P.balloon) return balloonState(S, where);
    if (where === 'air' || where === 'final' || where === 'high' || where === 'mist') {
      const app = where === 'final' || where === 'mist', B = P.start, h = B[where], fa = B.appFl == null ? 2 : B.appFl;
      const x = B.x ? B.x[where] : where === 'final' ? -2700 : where === 'mist' ? -4200 : -1500;
      const V = app ? B.app : B.V, a = trimAlpha(V, app ? fa : 0, h);
      S.p = [x, h, where === 'mist' ? 150 : 0]; S.v = [V * Math.cos(app ? B.path : 0), V * Math.sin(app ? B.path : 0), 0];
      S.q = qaxis([0, 0, 1], a + (app ? B.path : 0)); S.fl = app ? fa : 0;
      S.thr = app ? B.appThr : trimThrottle(V, 0, h);
      if (P.float) onLane(S); if (P.home) onLane(S, RWYS[P.home]);
      if (P.gear) S.gear = app ? 1 : 0;
      if (S.wind) S.v = add(S.v, S.wv = windAt(S, h - surf(S.p[0], S.p[2])));
    } else if (P.float) { S.p = [40, P.cg, 0]; onLane(S); S.flown = false; }
    else if (P.home) { S.p = [60, P.cg, 0]; onLane(S, RWYS[P.home]); S.gear = 1; }
    return S;
  }
  // a start in line with the runway, moved to the same place in line with the lake, or another runway
  function onLane(S, N = LANE) {
    const T = N.T || N.A, q = qaxis([0, 1, 0], (90 - N.hdg) * Math.PI / 180); S.p = add(T, [N.dir[0] * S.p[0] + N.right[0] * S.p[2], S.p[1], N.dir[2] * S.p[0] + N.right[2] * S.p[2]]);
    S.v = rot(q, S.v); S.q = qmul(q, S.q);
  }
  // ---------------- the water. Each float is a row of points along its keel. A point under water is pushed up by its depth
  // (buoyancy), and by the water it moves through, which lifts the bottom when the nose is up. As the speed grows, that
  // second push takes over: the floats rise and skim. The drag climbs to a peak, the hump, and falls once they skim; with the
  // nose too high or too low it stays high. Returns the force (world) and the turning force (body), or null out of the water.
  const wave = (S, x, z) => {
    const W = S.wind; if (!W || W.kt < 3) return 0;
    const a = Math.min(0.13, 0.009 * W.kt), D = W.from * Math.PI / 180, u = -Math.sin(D) * x + Math.cos(D) * z, c = Math.cos(D) * x + Math.sin(D) * z;
    return a * (0.65 * Math.sin(0.7 * u - 2.6 * S.t) + 0.35 * Math.sin(1.1 * u + 0.5 * c - 3.3 * S.t + 1));
  };
  function water(S, C, V) {
    if (S.p[1] < 4.5 && docked(S)) { stop(S, 'dock'); return null; }
    const L = P.float, fw3 = rot(S.q, [1, 0, 0]), up3 = rot(S.q, [0, 1, 0]), fw = norm([fw3[0], 0, fw3[2]]), rt = [-fw[2], 0, fw[0]];
    const U = dot(S.v, fw), trim = Math.asin(clamp(fw3[1], -1, 1)), n = L.pts.length, deep = [0, 0]; let F = [0, 0, 0], M = [0, 0, 0], load = 0, wet = 0;
    for (const sd of [-1, 1]) for (let i = 0; i < n; i++) {
      const r = [L.pts[i][0], L.pts[i][1], sd * L.z], pw = add(S.p, rot(S.q, r)), pen = wave(S, pw[0], pw[2]) - pw[1];
      if (pen <= 0) continue;
      if (ground(pw[0], pw[2]) > pw[1]) { stop(S, 'shore'); return null; }
      const vp = add(S.v, rot(S.q, cross(S.w, r)));
      if (vp[1] < -P.tyre.hard && !(S.wheels > 0)) { stop(S, 'hard'); return null; }
      // the bow going under at speed: the floats dig in
      if (U > 9 && (i === 0 && pen > 0.35 && trim < -0.04 || U > 15 && trim < -0.03)) { stop(S, 'bow'); return null; }
      const d = Math.min(pen, L.d), j = Math.min(i, n - 2), a = L.pts[j], b = L.pts[j + 1], sl = Math.atan2(a[1] - b[1], a[0] - b[0]) + trim;
      // the bottom's own slope to the water flowing under it; behind the step the water has broken away at speed
      const run = Math.max(0, U) * Math.sin(clamp(sl, -0.05, 0.4)) - vp[1], aft = r[0] < L.step ? 1 - 0.75 * clamp((U - 8) / 6, 0, 1) : 1;
      const N = Math.max(0, L.k * d - L.c * vp[1] + L.push * Math.min(pen, 0.3) * Math.max(0, U) * run * aft), vs = dot(vp, rt);
      const f = add(mul(up3, N), mul(rt, -clamp(vs * (1 + Math.abs(vs)) * L.side * d, -0.6 * P.W / n, 0.6 * P.W / n)));
      F = add(F, f); M = add(M, cross(r, unrot(S.q, f))); load += N; wet += d; deep[sd < 0 ? 0 : 1] += d;
    }
    if (!wet) { S.hy = null; return null; }
    // the drag, on the weight the water carries: rubbing, the hump, and the price of a wrong nose angle
    const sh = Math.min(load / P.W, 1.3), au = Math.abs(U), off = (trim - L.trim) / 0.1, h = Math.exp(-Math.pow((au - L.hump[1]) / L.hump[2], 2));
    const D = P.W * sh * (0.012 * Math.min(1, au) + L.hump[0] * h + 0.52 * clamp((au - 6) / 4, 0, 1) * Math.min(1, Math.max(0, Math.abs(off) - 0.45))) + 2.2 * au * au * wet / 3;
    F = add(F, mul(fw, -Math.sign(U) * Math.min(D, au * P.m * 4)));
    // the small rudders at the floats' ends work while they are in the water; the propeller's wind on the tail helps
    M[1] -= S.ru * (L.rudder * clamp(au / 1.2, 0, 1) * (1 - clamp((au - 8) / 6, 0, 1)) + 0.1 * S.thr) * P.I[1]; M[1] -= 0.6 * S.w[1] * P.I[1]; M[0] -= 1.5 * S.w[0] * P.I[0]; M[2] -= 3 * S.w[2] * P.I[2];
    S.hy = { U, trim, load: load / P.W, wet, deep };
    return { F, M };
  }
  // the angle of attack that carries the weight at speed V, and the throttle that holds that speed level
  function trimAlpha(V, f, h) {
    const cl = P.W / (0.5 * rho(h || 0) * V * V * P.S);
    let lo = P.aneg, hi = P.as[Math.round(f)];
    for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (coef(m, f).cl < cl) lo = m; else hi = m; }
    return (lo + hi) / 2;
  }
  function trimThrottle(V, f, h) { if (!P.ts) return 0; const a = trimAlpha(V, f, h), D = 0.5 * rho(h || 0) * V * V * P.S * coef(a, f).cd; return clamp(D / thrust(1, V), 0, 1); }

  const STEP = 1 / 120;
  // C: the controls, each -1..1 (pitch up, roll right, yaw right) and thr 0..1, flaps 0..2, brake, auto (auto-rudder)
  function step(S, C) {
    const dt = STEP, Y = P.tyre, A = P.turn, Q = P.rate;
    S.t += dt;
    if (S.mode !== 'fly') return S;
    if (P.rotor) return stepRotor(S, C);
    if (P.quad) return stepQuad(S, C);
    if (P.balloon) return stepBalloon(S, C);
    // the control surfaces follow the controls quickly but not at once; the flaps take about four seconds
    const toward = (v, to, r) => v + clamp(to - v, -r * dt, r * dt);
    S.el = toward(S.el, clamp(C.pitch || 0, -1, 1), Q.stick); S.ai = toward(S.ai, clamp(C.roll || 0, -1, 1), Q.stick);
    S.fl = toward(S.fl, clamp(C.flaps || 0, 0, 2), Q.flaps); S.thr = toward(S.thr, clamp(C.thr || 0, 0, 1), P.spool && (C.thr || 0) > S.thr ? P.spool[0] + P.spool[1] * S.thr : Q.thr);
    // the airliner's wheels fold away in the air, never on the ground. Down on the runway with the throttle closed, the spoilers
    // rise by themselves: they spoil the lift and put the weight on the wheels, which brake gently; the pilot's brakes add reverse thrust
    if (P.gear) {
      S.gear = toward(S.gear, C.gear === false && S.flown && !S.wheels ? 0 : 1, 1 / P.gear.time);
      const down = S.wheels && (C.thr || 0) < 0.05 && (S.flown || C.brake && len(S.v) > 20);
      S.spoil = toward(S.spoil || 0, down ? 1 : 0, 1.5); S.rev = toward(S.rev || 0, down && C.brake && len(S.v) > 25 ? 1 : 0, 0.6);
    }
    // the plane flies through the air: its airspeed, angle of attack and sideslip come from its velocity less the wind's
    const windy = S.wind || S.wold || P.soar, wv = S.wv = windy ? windAt(S, S.p[1] - surf(S.p[0], S.p[2])) : [0, 0, 0];
    if (P.soar) wv[1] += S.up = rising(S.p);
    const vb = unrot(S.q, windy ? sub(S.v, wv) : S.v), V = len(vb), h = S.p[1], r0 = rho(h);
    // (air from behind, as in a tailwind on the ground, gives no angle of attack)
    // afloat, the wind may blow straight from the side: its small part from ahead must not count as a steep angle
    const al = V > 2 && vb[0] > 0 ? Math.atan2(-vb[1], P.float && S.wheels ? Math.hypot(vb[0], vb[2]) : vb[0]) : 0, be = V > 2 ? Math.asin(clamp(vb[2] / V, -1, 1)) : 0;
    const qbar = 0.5 * r0 * V * V, qn = Math.min(qbar / P.qref, 2.5), sq = Math.sqrt(qn);
    // the auto-rudder keeps turns coordinated: it cancels the ailerons' adverse yaw, the yaw damping and any sideslip
    // on the ground it steers instead: it damps the swing and holds the heading the roll began on, which a
    // touch of rudder from the pilot resets
    let rudAuto;
    if (S.wheels) {
      const f0 = rot(S.q, [1, 0, 0]), hd = Math.atan2(f0[0], -f0[2]);
      if (S.h0 == null || Math.abs(C.yaw || 0) > 0.05) S.h0 = hd;
      rudAuto = C.auto ? 6 * S.w[1] - (P.fbw ? 9 : 2) * Math.asin(Math.sin(hd - S.h0)) : 0;
    } else { S.h0 = null; rudAuto = C.auto && qn > 0.05 ? A.auto * S.ai + 4 * be + (A.yawD * sq + A.yawD0) * -S.w[1] / (A.rudder * qn) : 0; }
    S.ru = toward(S.ru, clamp((C.yaw || 0) + rudAuto, -1, 1), Q.stick);
    // forces in the body frame: lift across the airflow, drag along it, a side force from sideslip, thrust forward
    const K = coef(al, S.fl);
    let Fb = [thrust(S.thr, V), 0, 0];
    if (P.gear) { K.cl *= 1 - P.spoil.lift * S.spoil; K.cd += P.gear.cd * S.gear + P.spoil.cd * S.spoil; Fb[0] -= S.rev * P.rev * P.ts; }
    if (V > 0.5) {
      const vh = mul(vb, 1 / V), liftDir = norm(cross([0, 0, 1], vh));
      Fb = add(Fb, add(mul(liftDir, qbar * P.S * K.cl), mul(vh, -qbar * P.S * K.cd)));
      Fb = add(Fb, [0, 0, -qbar * P.S * P.side * be]);
    }
    // turning: the tail turns the nose towards the angle of attack the elevator asks for, the ailerons set a roll rate,
    // the fin turns the nose into the airflow; each is weaker at low speed. Accelerations in rad/s².
    const acmd = P.a0 + (S.el > 0 ? P.eUp : P.eDown) * S.el;
    // on the water the propeller's wind over the tail lets the elevator work before there is speed
    const qt = P.float && S.wheels ? qn + P.float.wash * S.thr : qn;
    const accPitch = A.tail * qt * (acmd - al) - (A.tailD * sq + A.tailD0) * S.w[2];
    const accRoll = (S.ai * P.roll * Math.min(1, Math.pow(qn, 0.7)) - S.w[0]) * A.roll * Math.min(1, sq) - A.dihedral * qn * be;
    const yawR = -S.w[1]; // yaw rate, nose right positive
    const accYawR = A.fin * qn * be + A.rudder * qn * S.ru - A.adverse * qn * S.ai - (A.yawD * sq + A.yawD0) * yawR;
    let Mb = [accRoll * P.I[0], -accYawR * P.I[1], accPitch * P.I[2]];
    // gravity and the wheels, in the world frame
    let F = add(rot(S.q, Fb), [0, -P.W, 0]);
    let wheels = 0;
    const up = [0, 1, 0];
    const wheel = (r, isNose, isSkid) => {
      const pw = add(S.p, rot(S.q, r)), hg = ground(pw[0], pw[2]), pen = hg - pw[1];
      if (pen <= 0) return;
      const vp = add(S.v, rot(S.q, cross(S.w, r)));
      if (S.v[1] < -Y.hard && !isSkid) { stop(S, 'hard'); return; }
      if (isSkid) S.tail = S.t;
      const N = Math.max(0, P.k * pen - P.c * vp[1]);
      const st = isNose ? Y.steer * S.ru / (Y.fade ? 1 + Math.pow(len(S.v) / Y.fade, 2) : 1) : 0, fb = rot(S.q, [Math.cos(st), 0, Math.sin(st)]);
      const fw = norm([fb[0], 0, fb[2]]), lw = cross(fw, up);
      const vl = dot(vp, fw), vs = dot(vp, lw), mu = isSkid ? 0.5 : Y.roll + (!isNose && C.brake ? Y.brake : !isNose && Y.auto && S.flown && S.spoil > 0.5 ? Y.auto : 0);
      const Fl = -clamp(vl * Y.along, -mu * N, mu * N), Fs = -clamp(vs * Y.across, -0.8 * N, 0.8 * N);
      const Fw = add(mul(up, N), add(mul(fw, Fl), mul(lw, Fs)));
      F = add(F, Fw); Mb = add(Mb, cross(r, unrot(S.q, Fw))); if (!isSkid) wheels++;
    };
    if (!P.gear || S.gear > 0.95) { P.mains.forEach((r) => wheel(r, false)); if (P.nose) wheel(P.nose, true); } if (P.skid) wheel(P.skid, false, true);
    if (P.float) { const H = water(S, C, V); if (H) { F = add(F, H.F); Mb = add(Mb, H.M); wheels = 2; } }
    // an aircraft with wheels does not float
    else if (S.p[1] < P.cg * 0.6 && onLake(S.p[0], S.p[2])) { stop(S, 'wet'); return S; }
    if (S.mode !== 'fly') return S;
    // a glider on its one wheel: a wingtip may rest or slide on the grass, but not dig in at speed. A helper at the wingtip
    // holds the wings level before the take-off, and the ailerons do while it still rolls; when it stops, one wing goes down
    if (P.tips) {
      const z = rot(S.q, [0, 0, 1])[1];
      if (wheels && (!S.flown || len(S.v) > 4)) Mb[0] += (6 * Math.asin(clamp(z, -1, 1)) - 4 * S.w[0]) * P.I[0];
      else if (wheels) Mb[0] += ((z > 0.002 ? -0.25 : 0.25) - 0.8 * S.w[0]) * P.I[0]; // nothing balances on one wheel
      for (const r of P.tips) {
        const pw = add(S.p, rot(S.q, r)), pen = ground(pw[0], pw[2]) - pw[1]; if (pen <= 0) continue;
        if (V > 18) { stop(S, 'wing'); return S; }
        const vp = add(S.v, rot(S.q, cross(S.w, r))), N = Math.max(0, 5000 * pen - 700 * vp[1]), vh = Math.hypot(vp[0], vp[2]), k = Math.min(0.25 * N, vh * 300) / (vh || 1);
        const Fw = [-vp[0] * k, N, -vp[2] * k]; F = add(F, Fw); Mb = add(Mb, cross(r, unrot(S.q, Fw)));
      }
    }
    for (const [r, what] of P.strike) { const pw = add(S.p, rot(S.q, r)); if (pw[1] < surf(pw[0], pw[2])) { stop(S, !P.float && onLake(pw[0], pw[2]) ? 'wet' : what); return S; } }
    if (crash(S)) { stop(S, 'built'); return S; }
    if (P.float && S.p[1] - surf(S.p[0], S.p[2]) < 8) for (const sd of [-1, 1]) for (const i of [0, 3, 6]) { const pw = add(S.p, rot(S.q, [...P.float.pts[i], sd * P.float.z])); if (pw[1] < surf(pw[0], pw[2]) && !onLake(pw[0], pw[2])) { stop(S, 'shore'); return S; } }
    // integrate: velocity, then position (semi-implicit Euler); rates, then attitude
    const acc = mul(F, 1 / P.m);
    S.v = add(S.v, mul(acc, dt)); S.p = add(S.p, mul(S.v, dt));
    S.w = [S.w[0] + Mb[0] / P.I[0] * dt, S.w[1] + Mb[1] / P.I[1] * dt, S.w[2] + Mb[2] / P.I[2] * dt];
    const dq = qmul(S.q, [0, S.w[0], S.w[1], S.w[2]]);
    S.q = S.q.map((v, i) => v + 0.5 * dq[i] * dt); const ql = Math.hypot(...S.q); S.q = S.q.map((v) => v / ql);
    S.prop += (S.thr * P.spin[0] + (V > 3 ? P.spin[1] : 0)) * dt;
    // a touchdown: the wheels meet the ground after a moment in the air (a count, and how fast it was rolling)
    if (!wheels) S.air = (S.air || 0) + dt; else { if (S.air > 0.25 && S.flown && V > 8) { S.touch = (S.touch || 0) + 1; S.touchV = V; } S.air = 0; }
    // the variometer: how fast the height and the speed together (the total energy) grow, smoothed over about a second, so
    // that pulling up from a dive does not look like rising air
    if (P.soar) { const E = S.p[1] + V * V / (2 * G); if (S.E != null) S.vario = (S.vario || 0) + ((E - S.E) / dt - (S.vario || 0)) * dt / 0.9; S.E = E; }
    S.al = al; S.be = be; S.V = V; S.wheels = wheels; S.stall = wheels === 0 && al > K.as - 0.035;
    S.n = V > 0.5 ? (qbar * P.S * K.cl) / P.W : 1;
    if (wheels) S.flown = S.flown || false; else S.flown = true;
    if (wheels && S.flown && len(S.v) < 1) S.landed = true;
    return S;
  }
  // ---------------- the drone's meadow: far from the airfields and the village. The mat it starts from (and the pilot beside it), the
  // power line's masts, north of it and running east to west, a barn, a pond and trees: [x, z, radius, height]. All in metres; the
  // ground is the ground as drawn, so that a machine this small neither floats over it nor sinks into it
  const MEADOW = (() => {
    const c = [-3825, -2925], at = (x, z) => [c[0] + x, c[1] + z];
    return { c, hdg: 0, R: 1.5, top: 0.04, pilot: at(-3, 4), pond: { c: at(48, 62), r: 15 }, barn: { c: at(-46, 58), w: 8, l: 14, h: 7.5 },
      masts: [-330, -220, -110, 0, 110, 220, 330].map((u) => at(u, -90)), mast: { h: 22, r: 1.7, tip: 0.35, arm: 18.5, half: 4.5, wires: [-4.2, 4.2], sag: 2.5 },
      van: { c: at(-11, 9.5), w: 1.9, l: 4.7, h: 2.1 }, sock: at(9, -7), hedge: { a: at(-95, 100), b: at(22, 100), w: 0.9, h: 1.7 },
      trees: [[-22, 78, 3, 8], [-64, 30, 3.4, 9], [-70, 14, 2.6, 7], [66, 40, 3, 8], [72, 82, 3.6, 10], [84, -30, 2.8, 7.5]].map(([x, z, r, h]) => [...at(x, z), r, h]) };
  })();
  const meadowH = (x, z) => meshH(x, z) + (Math.hypot(x - MEADOW.c[0], z - MEADOW.c[1]) < MEADOW.R ? MEADOW.top : 0);
  const onPond = (x, z) => Math.hypot(x - MEADOW.pond.c[0], z - MEADOW.pond.c[1]) < MEADOW.pond.r;
  // the height of the lower wire between two masts, at the part u (0 to 1) of the way
  const wireH = (A, B, u) => { const M = MEADOW.mast, a = meshH(A[0], A[1]) + M.arm - 1, b = meshH(B[0], B[1]) + M.arm - 1; return a + (b - a) * u - 4 * M.sag * u * (1 - u); };
  // what stands within d metres of a point: 'mast', 'wire', 'barn', 'tree', or null
  function inWay(p, d) {
    const [x, y, z] = p, M = MEADOW.mast, W = MEADOW.masts;
    if (Math.abs(z - W[0][1]) < M.half + d + 1) for (let i = 0; i < W.length; i++) {
      const A = W[i], g = meshH(A[0], A[1]), u = y - g, r = Math.hypot(x - A[0], z - A[1]);
      if (u < M.h + d && r < M.r + (M.tip - M.r) * clamp(u / M.h, 0, 1) + d) return 'mast';
      const w = Math.abs(z - A[1]); if (u > M.arm - 1.1 - d && u < M.arm + 0.15 + 0.95 * Math.max(0, 1 - w / M.half) + d && Math.abs(x - A[0]) < 0.35 + d && w < M.half + d) return 'mast'; // (the arm, its braces and what hangs from it)
      const B = W[i + 1]; if (B && x >= A[0] && x <= B[0]) for (const w of M.wires) if (Math.hypot(z - A[1] - w, y - wireH(A, B, (x - A[0]) / (B[0] - A[0]))) < d) return 'wire';
    }
    const H = MEADOW.barn, bx = Math.abs(x - H.c[0]), bz = Math.abs(z - H.c[1]); if (bx < H.w / 2 + 0.2 + d && bz < H.l / 2 + 0.25 + d && y < meshH(...H.c) + 4.7 + 3 * (1 - bx / (H.w / 2 + 0.2 + d)) + d) return 'barn';
    { const V = MEADOW.van; if (Math.abs(x - V.c[0]) < V.w / 2 + d && Math.abs(z - V.c[1]) < V.l / 2 + d && y < meshH(...V.c) + V.h + d) return 'van'; }
    if (Math.hypot(x - MEADOW.pilot[0], z - MEADOW.pilot[1]) < 0.3 + d && y < meshH(...MEADOW.pilot) + 1.8 + d) return 'person';
    { const H = MEADOW.hedge; if (x > H.a[0] - d && x < H.b[0] + d && Math.abs(z - H.a[1]) < H.w + d && y < meshH(x, z) + H.h + d) return 'tree'; }
    for (const [tx, tz, r, h] of MEADOW.trees) { const g = meshH(tx, tz), q = Math.hypot(x - tx, z - tz); if (q < 0.25 + d && y < g + h) return 'tree'; if (Math.hypot(q, (y - g - h * 0.62) * r / (h * 0.38)) < r + d) return 'tree'; }
    return null;
  }
  // ---------------- the drone. Four rotors with fixed blades: all it can do is turn each of them faster or slower. The help below says
  // how much lift, lean and turn it wants, and that is shared out between the four; what they then give moves it.
  const ROTORS = [[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]; // ahead or behind, right or left, and which way each turns
  function quadState(S, where) {
    const a = (90 - MEADOW.hdg - (where === 'low' ? 180 : 0)) * Math.PI / 180, B = P.start, up = where in B && where !== 'first' ? where : null, [x, z] = MEADOW.c;
    S.q = qaxis([0, 1, 0], a); S.p = [x, meadowH(x, z) + P.cg, z]; S.batt = where === 'low' ? 0.3 : 1; S.f = [0, 0, 0, 0]; S.vi = 0; S.pw = 0; S.watt = 0; S.lever = 0.5; S.flown = !!up; S.rth = null; S.off = false;
    if (up) { S.p[1] += B[up]; S.f = [1, 1, 1, 1].map((v) => v * P.W / 4); S.vi = 5; if (S.wind) S.wv = windAt(S, B[up]); }
    return S;
  }
  // the power for a lift T (N): the air thrown down (its speed vi settles with the lift, and fresh air makes it less), and the blades' drag
  function quadPower(T, V, climb, vi, r0) {
    const N = P.quad, A = 4 * Math.PI * N.R * N.R, h2 = T / (2 * r0 * A); let v = vi || Math.sqrt(h2);
    for (let i = 0; i < 4; i++) v = 0.5 * v + 0.5 * h2 / Math.max(0.5, Math.hypot(V, v + climb));
    return { v, w: T < 0.01 ? 0 : T * Math.max(v + climb, 0.5 * v) / N.eta + N.p0 * Math.sqrt(T / P.W) * (1 + 3 * V * V / 144) };
  }
  function stepQuad(S, C) {
    const dt = STEP, N = P.quad, L = P.lean, a = N.arm, share = P.W / 4, r0 = rho(S.p[1]), h = S.p[1] - meadowH(S.p[0], S.p[2]), windy = S.wind || S.wold, wv = S.wv = windy ? windAt(S, h) : [0, 0, 0];
    S.el = clamp(C.pitch || 0, -1, 1); S.ai = clamp(C.roll || 0, -1, 1); S.ru = clamp(C.yaw || 0, -1, 1);
    const vb = unrot(S.q, sub(S.v, wv)), V = Math.hypot(vb[0], vb[2]), f0 = rot(S.q, [1, 0, 0]), fh = norm([f0[0], 0, f0[2]]), rh = [-fh[2], 0, fh[0]], up = rot(S.q, [0, 1, 0]), tilt = Math.acos(clamp(up[1], -1, 1));
    // the lift, and the twists that bring it to the lean and the turn asked for, shared out between the rotors
    const lift = S.batt > 0 ? clamp(C.lift == null ? 0 : C.lift, 0, 2) * P.W : 0, d = unrot(S.q, norm(add([0, 1, 0], add(mul(fh, -Math.tan(S.el * L.max)), mul(rh, Math.tan(S.ai * L.max)))))), w2 = L.wn * L.wn, c2 = 2 * L.damp * L.wn, on = lift > 0.3 * P.W ? 1 : 0;
    const mr = (w2 * d[2] - c2 * S.w[0]) * P.I[0] * on, mp = (-w2 * d[0] - c2 * S.w[2]) * P.I[2] * on, my = -5 * (S.ru * L.yaw + S.w[1]) * P.I[1] * on;
    let T = 0, M = [0, 0, 0]; const spin = S.batt > 0 && C.lift != null && !C.off ? 0.02 * share : 0;
    ROTORS.forEach(([ax, az, s], i) => { const want = clamp(lift / 4 - az * mr / (4 * a) + ax * mp / (4 * a) + s * my / (4 * N.twist), spin, N.most * share), f = S.f[i] += (want - S.f[i]) * (1 - Math.exp(-dt / N.lag)); T += f; M = add(M, [-az * a * f, s * N.twist * f, ax * a * f]); });
    // what that takes from the battery
    const pw = quadPower(T, V, vb[1], S.vi, r0); S.vi = pw.v; S.watt = pw.w; S.pw = pw.w / P.pow; S.batt = Math.max(0, S.batt - pw.w * dt / (N.wh * 3600)); S.off = S.batt <= 0;
    const D = 0.5 * r0; let F = add(rot(S.q, [-D * P.flat[0] * Math.abs(vb[0]) * vb[0], T - D * P.flat[1] * Math.abs(vb[1]) * vb[1], -D * P.flat[2] * Math.abs(vb[2]) * vb[2]]), [0, -P.W, 0]);
    // the legs: springs with grip
    let legs = 0; if (h < 0.5) for (const q of P.legs) {
      const e = rot(S.q, q), pw = add(S.p, e), pen = meadowH(pw[0], pw[2]) - pw[1]; if (pen <= 0) continue;
      const vp = add(S.v, rot(S.q, cross(S.w, q)));
      if (!S.wheels) { if (onPond(pw[0], pw[2])) { stop(S, 'wet'); return S; } if (S.v[1] < -P.hard) { stop(S, 'hard'); return S; } if (Math.hypot(S.v[0], S.v[2]) > P.side || tilt > 0.4) { stop(S, 'tip'); return S; } }
      const n = Math.max(0, P.k * pen - P.c * vp[1]), g = Math.hypot(vp[0], vp[2]), m = g > 1e-6 ? Math.min(9 * g, 0.7 * n) / g : 0, fw = [-vp[0] * m, n, -vp[2] * m]; F = add(F, fw); M = add(M, cross(q, unrot(S.q, fw))); legs++;
    }
    // the blades' tips against the ground, and everything against what stands on the meadow
    if (h < 0.5) for (const [ax, az] of ROTORS) for (const u of [-1, 1]) { const pw = add(S.p, rot(S.q, [ax * (a + 0.085), N.up, az * (a + 0.085) + u * 0.03])); if (pw[1] < meadowH(pw[0], pw[2])) { stop(S, onPond(pw[0], pw[2]) ? 'wet' : 'blade'); return S; } }
    const hit = h < 60 && inWay(S.p, 0.3); if (hit) { stop(S, hit); return S; }
    S.v = add(S.v, mul(F, dt / P.m));
    // standing on all its legs with the rotors idling, they grip: the wind does not creep it along
    if (legs === 4 && T < 0.3 * P.W && Math.hypot(S.v[0], S.v[2]) < 0.12) { S.v = [0, S.v[1], 0]; S.w = [0, 0, 0]; M = [0, 0, 0]; }
    S.p = add(S.p, mul(S.v, dt));
    S.w = S.w.map((v, i) => v + M[i] / P.I[i] * dt); const dq = qmul(S.q, [0, ...S.w]); S.q = S.q.map((v, i) => v + 0.5 * dq[i] * dt); const ql = Math.hypot(...S.q); S.q = S.q.map((v) => v / ql);
    S.prop += Math.sqrt(T / P.W) * 27 * dt;
    if (!legs) S.air = (S.air || 0) + dt; else { if (S.air > 0.25 && S.flown) { S.touch = (S.touch || 0) + 1; S.touchV = 2; } S.air = 0; }
    S.al = 0; S.be = 0; S.V = V; S.thr = clamp(T / P.W / 2, 0, 1); S.wheels = legs; S.stall = false; S.n = T / P.W; S.lift = T; if (!legs && h > 0.4) S.flown = true;
    if (legs && S.flown && len(S.v) < 0.2) S.landed = true;
    return S;
  }
  // from the pilot: how far over the ground, and the way there (a unit vector)
  const fromPilot = (S) => { const x = S.p[0] - MEADOW.pilot[0], z = S.p[2] - MEADOW.pilot[1], d = Math.hypot(x, z); return { d, u: d > 0.01 ? [x / d, 0, z / d] : [1, 0, 0] }; };
  // the part of the battery the way home takes from here, in the wind of the moment: up, across and down
  function homeCost(S) {
    const Q = P.go, wv = S.wv || [0, 0, 0], dx = MEADOW.c[0] - S.p[0], dz = MEADOW.c[1] - S.p[2], d = Math.hypot(dx, dz), h = Math.max(0, S.p[1] - meadowH(S.p[0], S.p[2])), v = d > 1 ? Q.home / d : 0;
    // (against the wind it leans, and part of the air then comes at the rotors from above: that takes the most)
    const at = (u) => { const D = 0.6 * P.flat[0] * u * u, T = Math.hypot(P.W, D), a = D / T; return quadPower(T, u * Math.sqrt(1 - a * a), u * a, S.vi, 1.225).w; }, w0 = at(Math.hypot(wv[0], wv[2])), w1 = at(Math.hypot(dx * v - wv[0], dz * v - wv[2]));
    return (Math.max(0, Q.high - h) / 3 * 1.4 * w0 + d / Q.home * w1 + (Math.max(h, Q.high) / Q.down + 14) * w0) / (P.quad.wh * 3600);
  }
  // The drone's own computer. The stick asks for a speed over the ground, not for a lean: let go, it stops and holds its place, whatever
  // the wind does, as real ones do with their satellites' help. The lever asks for a climb or a sink; in its middle the height is held.
  // Without that (C.raw) the stick leans it and the wind carries it along. It stops softly at the fence, and it comes home by itself:
  // up, across, and down on the mat. The stick or the lever takes over again (S.rth: 'up', 'go', 'down', or 'here' to land where it is)
  function quadHelp(S, C) {
    const dt = STEP, H = Object.assign(HELP, C), L = P.lean, Q = P.go, E = P.fence, k = S.hp || (S.hp = { x: null, z: null, hh: null, ix: 0, iz: 0, il: 0, h0: null, home: false, no: false });
    H.pitch = H.roll = H.yaw = 0; H.lift = 0; if (S.mode !== 'fly' || S.batt <= 0) return H;
    const h = S.p[1] - meadowH(S.p[0], S.p[2]) - P.cg, f0 = rot(S.q, [1, 0, 0]), fh = norm([f0[0], 0, f0[2]]), rh = [-fh[2], 0, fh[0]], hd = Math.atan2(f0[0], -f0[2]), sp = clamp(C.pitch || 0, -1, 1), sr = clamp(C.roll || 0, -1, 1), sy = clamp(C.yaw || 0, -1, 1);
    const lever = clamp(C.thr == null ? 0.5 : C.thr, 0, 1), x = (lever - 0.5) / 0.5, lv = Math.abs(x) < 0.12 ? 0 : Math.sign(x) * (Math.abs(x) - 0.12) / 0.88, hands = Math.abs(sp) > 0.15 || Math.abs(sr) > 0.15 || lv !== 0, F = fromPilot(S), raw = C.raw && F.d < E.r - 20;
    // coming home: asked for, or because the battery says so
    if (C.home && !k.home && !S.wheels) { S.rth = 'up'; S.auto = false; k.rest = false; } k.home = !!C.home;
    if (!hands) k.rest = true;
    if (S.batt < P.low.land && !S.wheels && S.rth !== 'down') S.rth = 'here'; // (coming down over the mat it just finishes)
    else if ((S.batt < P.low.home || S.batt < P.low.warn && S.batt < P.low.land + 0.03 + (k.cost = k.cost == null ? homeCost(S) : k.cost + (homeCost(S) - k.cost) * dt / 3)) && !k.no && !S.wheels && !S.rth) { S.rth = 'up'; S.auto = true; k.no = true; k.rest = false; }
    else if (S.rth && hands && k.rest) S.rth = null;
    const mx = MEADOW.c[0] - S.p[0], mz = MEADOW.c[1] - S.p[2], md = Math.hypot(mx, mz);
    // standing on its legs with the lever not raised, the rotors only idle
    if (S.wheels && (lv <= 0 || S.rth)) { k.x = k.z = k.hh = null; k.ix = k.iz = k.il = 0; k.h0 = hd; if (S.rth && S.n < 0.15) S.rth = null; H.lift = Math.max(0, S.n - 4 * dt) < 0.1 ? 0.02 : S.n - 6 * dt; return H; }
    let vy = null, want = null;
    if (S.rth === 'up') { const to = md < 6 ? 0 : Q.high; if (h > to - 0.7) S.rth = md < 6 ? 'down' : 'go'; vy = h > to ? 0 : clamp((to - h) * 0.9, 0.3, Q.up); want = [0, 0, 0]; }
    if (S.rth === 'go') { const v = Math.min(Q.home, md * 0.45); want = md > 0.3 ? [mx / md * v, 0, mz / md * v] : [0, 0, 0]; vy = h < Q.high ? clamp(Q.high - h, 0, 2) : 0; if (md < 0.5 && Math.hypot(S.v[0], S.v[2]) < 0.6) S.rth = 'down'; }
    if (S.rth === 'down') { want = [clamp(mx * 0.8, -1, 1), 0, clamp(mz * 0.8, -1, 1)]; vy = md > 0.7 && h < 4 ? 0 : -Q.down; }
    if (S.rth === 'here') { vy = -Q.down; if (!hands) want = [0, 0, 0]; }
    // up and down: near the ground it sinks slower, and it goes no higher than the fence
    if (vy == null) { if (lv) { k.hh = null; vy = lv * (lv > 0 ? Q.up : Q.down); } else { if (k.hh == null) k.hh = S.p[1] + clamp(S.v[1], -3, 3) * 0.35; vy = clamp((k.hh - S.p[1]) * 1.6, -2, 2); } } else k.hh = null;
    vy = Math.max(vy, -(0.45 + 0.55 * Math.max(0, h))); vy = Math.min(vy, (E.h - h) * 0.9);
    const ey = vy - S.v[1]; k.il = clamp(k.il + 0.9 * ey * dt, -0.3, 0.3); const lift = 1 + 0.42 * ey + k.il;
    // the speed over the ground: from the stick (in the drone's own directions), then held at a place
    let ax, az; const hold = !want && !raw && Math.abs(sp) < 0.05 && Math.abs(sr) < 0.05;
    if (raw && !want) { ax = fh[0] * Math.tan(-sp * L.max) * G + rh[0] * Math.tan(sr * L.max) * G; az = fh[2] * Math.tan(-sp * L.max) * G + rh[2] * Math.tan(sr * L.max) * G; k.x = k.z = null; k.ix = k.iz = 0; }
    else {
      let vx = 0, vz = 0;
      if (want) { vx = want[0]; vz = want[2]; k.x = k.z = null; }
      else if (hold) { if (k.x == null && Math.hypot(S.v[0], S.v[2]) < 0.8) { k.x = S.p[0] + S.v[0] * 0.3; k.z = S.p[2] + S.v[2] * 0.3; } if (k.x != null) { vx = clamp((k.x - S.p[0]) * 1.1, -2, 2); vz = clamp((k.z - S.p[2]) * 1.1, -2, 2); } }
      else { const n = Math.max(1, Math.hypot(sp, sr)); vx = (fh[0] * -sp + rh[0] * sr) / n * Q.V; vz = (fh[2] * -sp + rh[2] * sr) / n * Q.V; k.x = k.z = null; }
      // the fence: towards it, no faster than it can still stop
      { const out = vx * F.u[0] + vz * F.u[2], most = (E.r - F.d) * 0.45; if (out > most) { vx += F.u[0] * (most - out); vz += F.u[2] * (most - out); k.x = k.z = null; } }
      const ex = vx - S.v[0], ez = vz - S.v[2], near = Math.hypot(ex, ez) < 3 ? 1 : 0; k.ix = clamp(k.ix + 0.9 * ex * near * dt, -3.5, 3.5); k.iz = clamp(k.iz + 0.9 * ez * near * dt, -3.5, 3.5); ax = 1.7 * ex + k.ix; az = 1.7 * ez + k.iz;
    }
    const most = Math.tan(L.max) * G, n = Math.hypot(ax, az), q = n > most ? most / n : 1, af = (ax * fh[0] + az * fh[2]) * q, ar = (ax * rh[0] + az * rh[2]) * q;
    H.pitch = clamp(-Math.atan(af / G) / L.max, -1, 1); H.roll = clamp(Math.atan(ar / G) / L.max, -1, 1);
    // the nose: the pedals turn it, let go it stays
    if (Math.abs(sy) > 0.05) { k.h0 = hd - S.w[1] * 0.12; H.yaw = sy; } else { if (k.h0 == null) k.h0 = hd; H.yaw = clamp(-1.8 * Math.asin(Math.sin(hd - k.h0)), -1, 1); }
    H.lift = clamp(lift / Math.max(0.7, rot(S.q, [0, 1, 0])[1]), 0.15, 1.9); return H;
  }
  // ---------------- the balloon. Its warm air is lighter than the cool air it pushes aside, and the difference carries it, by the lesson's own
  // formula. All of it, the air inside and some of the air around it must be moved: over four tonnes, so it answers slowly.
  const GAS = 287.05, coolT = (y) => 283.15 - 0.0065 * y, coolP = (y) => 101325 * Math.pow(1 - 0.0065 * y / 283.15, 5.2559);
  // the ground as drawn, and the lake's water; the river; and the mass (kg) the warm air carries at T (K), y metres above the lake
  const grass = (x, z) => onLake(x, z) ? 0 : meshH(x, z), inRiver = (x, z) => distPoly(x, z, scenery().river) < 12;
  const carries = (T, y) => coolP(y) * P.balloon.V / GAS * (1 / coolT(y) - 1 / T);
  // the temperature that carries a mass
  const levelT = (y, m) => 1 / (1 / coolT(y) - m * GAS / (coolP(y) * P.balloon.V));
  const massOf = (S) => P.m - (P.balloon.gas - S.gas);
  // one step of heat and height, for o = { T, v, y, m }: the flame (0 to 1), the vent, and any push of the ground (N)
  function heatStep(o, flame, vent, dt, push = 0) {
    const N = P.balloon, a = coolT(o.y), p = coolP(o.y), d = p / (GAS * a), M = p * N.V / (GAS * o.T);
    o.v += ((carries(o.T, o.y) - o.m) * G - 0.5 * d * N.A * N.cd * o.v * Math.abs(o.v) + push) / (o.m + M + 0.5 * d * N.V) * dt; o.y += o.v * dt;
    // the flame warms the air, the cloth and the vent lose warmth, and air that rises cools a little as it spreads out
    o.T += ((flame * N.heat - N.loss * N.cloth * (o.T - a)) / (M * 1005) - G / 1005 * o.v - vent * N.vent / N.V * (o.T - a)) * dt; return o;
  }
  // the height it is on its way to if nothing more is done: where the climb ends, or where it stops going down (the ground, mostly)
  function headed(S) {
    const o = { T: S.T, v: S.v[1], y: S.p[1], m: massOf(S) }, g = grass(S.p[0], S.p[2]) + P.cg, up = o.v > 0.05 || carries(o.T, o.y) > o.m + 2; let top = o.y;
    for (let i = 0; i < 720; i++) { heatStep(o, 0, 0, 0.25); if (o.y <= g) return up ? Math.max(top, g) : g; if (up) { if (o.y < top - 0.01 && o.v < 0) return top; top = Math.max(top, o.y); } else if (o.v >= 0) return o.y; }
    return up ? top : o.y;
  }
  function balloonState(S, where) {
    const B = P.start, up = where in B && where !== 'first' && where !== 'V' && where !== 'app' ? B[where] : 0, [x, z] = P.at;
    S.p = [x, grass(x, z) + P.cg + up, z]; S.yaw = (90 - P.hdg) * Math.PI / 180; S.q = qaxis([0, 1, 0], S.yaw); S.wind = null; S.gas = P.balloon.gas; S.flame = 0; S.open = 0; S.tip = [0, 0];
    S.T = levelT(S.p[1], P.m) - (up ? 0 : 3); S.flown = !!up; S.landed = false; S.wheels = up ? 0 : 1; S.near = null; if (up) S.v = [...(S.wv = windAt(S, up))]; return S;
  }
  // how wide it is at u metres above the basket's floor: the basket and the burner's frame, then the cloth from its mouth to its top
  function girth(u) { const N = P.balloon; return u < 0 || u > N.top ? 0 : u < 4.2 ? 0.9 : u < 13.4 ? 1.9 + (N.R - 1.9) * Math.pow(Math.sin((u - 4.2) / 9.2 * Math.PI / 2), 0.9) : N.R * Math.sqrt(Math.max(0, 1 - Math.pow((u - 13.4) / (N.top - 13.4), 2))); }
  // the field it lifts off from: the crew's van with its trailer behind it, the fan that blew the cloth full of air, and a small windsock
  const LAWN = (() => { const c = PLANES.balloon.at, at = (a, d) => [c[0] + d * Math.sin(a * Math.PI / 180), c[1] - d * Math.cos(a * Math.PI / 180)]; return { c, y: meshH(...c), van: at(238, 17), a: 0.5, fan: at(200, 13.5), crew: [at(222, 12.6), at(207, 12.4)], sock: at(80, 21) }; })();
  // the houses it may not come down on: the village's, its church, and the farm's two
  let HOMES = null;
  const homes = () => HOMES || (HOMES = [...scenery().houses, { x: VILLAGE.c[0] + 12, z: VILLAGE.c[1] - 24, a: 0, w: 22, d: 12, h: 20 }, ...[[0, -14, 12, 8, 4.6], [10, 14, 24, 11, 5]].map(([u, v, w, d, h]) => { const [x, z] = local(FARM, u, v); return { x, z, a: FARM.a, w, d, h }; }), { x: LAWN.van[0] - 1.6 * Math.cos(LAWN.a), z: LAWN.van[1] - 1.6 * Math.sin(LAWN.a), a: LAWN.a, w: 8.6, d: 2.2, h: 2.1 }].map((h) => Object.assign({ y: meshH(h.x, h.z) }, h)));
  // what it touches, with its basket or its cloth: 'tree', 'built', or null. Only what stands close by is looked at, found again every 15 m
  function brush(S) {
    const [x, y, z] = S.p, b = y - P.cg;
    if (!S.near || Math.hypot(x - S.near.x, z - S.near.z) > 15) S.near = { x, z, t: trees().filter((q) => Math.hypot(q.x - x, q.z - z) < 32), h: homes().filter((q) => Math.hypot(q.x - x, q.z - z) < 45) };
    for (const q of S.near.t) { const H = (q.round ? 9.2 : 11.5) * q.s * q.ys, d = Math.hypot(q.x - x, q.z - z); if (b > q.y + H) continue;
      for (let k = 2; k <= 10; k++) { const u = k / 10, w = 3 * q.s * (q.round ? Math.sin(Math.PI * clamp(u, 0.15, 0.97)) : 1.1 - u), g = girth(q.y + H * u - b); if (g && d < g + 0.6 * w) return 'tree'; } }
    for (const q of S.near.h) { const c = Math.cos(q.a), s = Math.sin(q.a), dx = x - q.x, dz = z - q.z; if (b < q.y + q.h + 2.5 && Math.abs(dx * c + dz * s) < q.w / 2 + 0.9 && Math.abs(dz * c - dx * s) < q.d / 2 + 0.9) return 'built'; }
    for (const L of built()) if (b < L.top && Math.hypot(x - L.c[0], z - L.c[1]) < L.r + 12) for (let u = 0; u < P.balloon.top; u += 2.6) { const g = girth(u); for (let k = 0; k < 12; k++) if (solid([x + g * Math.cos(k * Math.PI / 6), b + u, z + g * Math.sin(k * Math.PI / 6)])) return 'built'; }
    return null;
  }
  function stepBalloon(S, C) {
    const dt = STEP, N = P.balloon, h = S.p[1] - P.cg - grass(S.p[0], S.p[2]), wv = S.wv = windAt(S, Math.max(0, h) + 10), hot = S.T - 273.15;
    const fire = C.burn && S.gas > 0 && hot < N.hot && !C.vent ? 1 : 0; S.flame = clamp(S.flame + (fire - S.flame) * 9 * dt, 0, 1); S.open = clamp(S.open + clamp((C.vent ? 1 : 0) - S.open, -2 * dt, 2 * dt), 0, 1); S.gas = Math.max(0, S.gas - S.flame * N.burn * dt);
    // the air carries it along: strongly when it moves differently, gently when almost the same
    const m = massOf(S), M = coolP(S.p[1]) * N.V / (GAS * S.T), all = m + M + 0.6 * N.V, rx = wv[0] - S.v[0], rz = wv[2] - S.v[2], rel = Math.hypot(rx, rz), kd = 0.6 * N.A * N.cd * Math.max(rel, 2);
    let fx = rx * kd, fz = rz * kd, push = 0, held = false;
    // the basket on the ground: soft wicker and bent knees, and grass that holds it
    if (h < 0) {
      const vh = Math.hypot(S.v[0], S.v[2]);
      if (!S.wheels) {
        if (onLake(S.p[0], S.p[2]) || inRiver(S.p[0], S.p[2])) { stop(S, 'wet'); return S; }
        if (S.v[1] < -P.hard) { stop(S, 'hard'); return S; } if (vh > P.side) { stop(S, 'tip'); return S; }
        if (S.flown && S.air > 1) { S.touch = (S.touch || 0) + 1; S.touchV = 3; S.down = -S.v[1]; }
      }
      push = Math.max(0, -h * 4e5 - S.v[1] * 7.5e4); S.wheels = 1; S.air = 0; held = !S.flown || vh < 0.1 && Math.hypot(fx, fz) < 0.55 * push; // (before the flight the helpers hold it)
      const g = Math.min(9000 * vh, 0.55 * push); if (vh > 1e-6) { fx -= S.v[0] / vh * g; fz -= S.v[2] / vh * g; }
    } else { S.air = (S.air || 0) + dt; if (h > 0.04) S.wheels = 0; }
    const o = heatStep({ T: S.T, v: S.v[1], y: S.p[1], m }, S.flame, S.open, dt, push); S.T = o.T;
    const vx = held ? 0 : S.v[0] + fx / all * dt, vz = held ? 0 : S.v[2] + fz / all * dt; S.v = [vx, o.v, vz]; S.p = [S.p[0] + vx * dt, o.y, S.p[2] + vz * dt];
    // sliding over the grass, the basket leans the way it goes; in the air it hangs straight
    { const w = S.wheels ? Math.min(0.09, 0.16 / Math.max(0.1, Math.hypot(vx, vz))) : 0, e = 1 - Math.exp(-3 * dt); S.tip = [S.tip[0] + (vx * w - S.tip[0]) * e, S.tip[1] + (vz * w - S.tip[1]) * e]; const l = Math.hypot(...S.tip), y = qaxis([0, 1, 0], S.yaw); S.q = l > 1e-4 ? qmul(qaxis([S.tip[1] / l, 0, -S.tip[0] / l], l), y) : y; }
    S.w = [0, 0, 0]; S.V = Math.hypot(rx, o.v, rz); S.thr = S.flame; S.al = 0; S.be = 0; S.stall = false; S.n = 1; if (h > 1.5) S.flown = true;
    S.landed = !!(S.wheels && S.flown && Math.hypot(vx, o.v, vz) < 0.15);
    if (h < 30 || S.p[1] < 260 && S.p[1] - P.cg < 200) { S.bk = (S.bk || 0) + 1; if (S.bk % 6 === 0) { const why = brush(S); if (why) stop(S, why); } }
    return S;
  }
  // The height help: Burn and Vent do what they say; let go, and short burns by themselves keep the height it was on its way to, as a pilot
  // would. It also stays clear of the hills ahead, comes down slower near the ground, and lets the air out after the landing. Without it (C.raw)
  // every burn is the pilot's own.
  function balloonHelp(S, C) {
    const H = Object.assign(HELP, C), N = P.balloon, k = S.hp || (S.hp = { hh: null, on: false, out: false }); H.burn = !!C.burn; H.vent = !!C.vent; if (S.mode !== 'fly' || C.raw) { k.hh = null; return H; }
    const m = massOf(S), y = S.p[1], g = grass(S.p[0], S.p[2]), h = y - P.cg - g, hot = S.T - 273.15;
    // short burns and pulls at the vent that bring the warmth to what a climb of w needs
    const follow = (w) => {
      const d = coolP(y) / (GAS * coolT(y)), need = m + (0.5 * d * N.A * N.cd * w * Math.abs(w) + (w - S.v[1]) * 0.12 * (m + 1.3 * d * N.V)) / G, e = levelT(y, need) - S.T, z = h < 40 ? 0.35 : 1;
      k.on = k.on ? e > -1.1 * z : e > 1.3 * z; k.out = k.out ? e < -0.5 : e < -3 * z; H.burn = k.on && hot < N.warn; H.vent = k.out && !k.on;
    };
    if (S.wheels && !C.burn) { k.hh = null; const T0 = levelT(y, S.flown ? 0.78 * m : m) - 3; k.on = !S.flown && (k.on ? S.T < T0 + 0.5 : S.T < T0 - 1.5); H.burn = k.on; H.vent = S.flown && S.T > T0; return H; }
    if (C.burn) { k.hh = null; H.vent = false; if (y + 60 * Math.max(0, S.v[1]) > P.go.top) { follow(clamp((P.go.top - y) * 0.05, -1.8, 2.5)); return H; } H.burn = S.v[1] < P.go.up && hot < N.warn; return H; }
    if (C.vent) { k.hh = null; follow(-Math.min(P.go.down, 0.45 + 0.035 * h)); return H; }
    if (k.hh == null) k.hh = S.v[1] < -0.1 ? y + S.v[1] * 8 : Math.min(Math.max(y, headed(S)), P.go.top);
    let top = g; for (let i = 1; i <= 8; i++) top = Math.max(top, grass(S.p[0] + S.v[0] * i * 7, S.p[2] + S.v[2] * i * 7)); k.hh = Math.max(k.hh, top + (h < 25 && top < g + 3 ? 10 : 32));
    follow(clamp((k.hh - y) * 0.06, -1.8, 2.5)); return H;
  }
  // quicker time: three times as fast while nothing is close, neither the ground nor a place still to find
  const calm = (S, X) => S.mode === 'fly' && !S.wheels && S.p[1] - P.cg - grass(S.p[0], S.p[2]) > 60 && S.T - 273.15 < P.balloon.warn && cardOf(X, S) < 0 && !(X && X.def.spots && !X.done && atRing(S) < 250) && !(X && X.found && !X.done && X.def.trip.some((q, j) => !q.land && !X.found.includes(j) && farTo(S, q) < (q.near || X.def.near) + 120));
  // what is happening, for the balloon
  function balloonSays(S, C, r) {
    const N = P.balloon, h = r.h - P.cg, hot = S.T - 273.15, a = P.at;
    if (r.ground) return S.landed ? 'bdown' : S.flown ? 'bslide' : C.burn ? 'bwarm' : 'bstill';
    if (hot > N.warn - 1) return 'bhot'; if (S.gas < 12) return 'bgas'; if (r.vs > 4.2) return 'bfast'; if (r.vs < -2.7) return 'bdrop';
    if (h < 25 && r.vs < -0.3) return 'bland';
    if (C.vent) return r.vs > 0.2 ? 'bventup' : 'bvent'; if (C.burn) return r.vs < 0.8 ? 'bslow' : 'bburn';
    if (Math.hypot(S.p[0] - a[0], S.p[2] - a[1]) > P.edge) return 'bfar';
    return r.vs > 0.6 ? 'bclimb' : r.vs < -0.6 ? 'bsink' : 'bdrift';
  }
  // ---------------- the rotor. The lever sets the angle of all the blades, the stick leans the helicopter, and the pedals turn it.
  // The blades throw air down (vi, the speed of that air through the rotor): the faster it already goes down, the less a blade at the
  // same angle lifts, which is why it settles at a steady climb or sink. Flying forward brings fresh air, and the ground holds the
  // air up: both leave less to do. The power taken slows the rotor; the engines, while they run, give it back.
  function rotorState(S, where) {
    const A = PADS[0], a = A.hdg * Math.PI / 180, f = [Math.sin(a), 0, -Math.cos(a)], B = P.start, up = where in B && where !== 'first' ? where : null;
    S.q = qaxis([0, 1, 0], (90 - A.hdg) * Math.PI / 180); S.rr = 1; S.vi = 0; S.pw = 0; S.flown = !!up;
    const g = firm(A.c[0], A.c[1]); S.p = [A.c[0], g + P.cg, A.c[1]]; S.lever = 0;
    if (up) { const V = up === 'final' || up === 'mist' ? B.app : B.V, d = up === 'final' ? 1300 : up === 'mist' ? 2200 : up === 'high' ? 1250 : 1500; if (up === 'high') S.cut = 6; // (S.cut: when the engines stop, for the exercise without them)
      S.p = [A.c[0] - f[0] * d, B[up] + g, A.c[1] - f[2] * d]; S.v = mul(f, V); S.vi = 4.5; S.thr = 0.45; S.lever = 0.5; S.V = V;
      if (S.wind) S.v = add(S.v, S.wv = windAt(S, B[up])); }
    return S;
  }
  function stepRotor(S, C) {
    const dt = STEP, N = P.rotor, L = P.lean, Y = P.tyre, toward = (v, to, r) => v + clamp(to - v, -r * dt, r * dt);
    S.el = toward(S.el, clamp(C.pitch || 0, -1, 1), P.rate.stick); S.ai = toward(S.ai, clamp(C.roll || 0, -1, 1), P.rate.stick); S.ru = toward(S.ru, clamp(C.yaw || 0, -1, 1), P.rate.stick);
    S.thr = toward(S.thr, clamp(C.thr || 0, 0, 1), P.rate.thr);
    const h = S.p[1] - land(S.p[0], S.p[2]), windy = S.wind || S.wold, wv = S.wv = windy ? windAt(S, h) : [0, 0, 0];
    const vb = unrot(S.q, sub(S.v, wv)), V = len(vb), r0 = rho(S.p[1]), A = Math.PI * N.R * N.R, tip = N.om * N.R * Math.max(S.rr, 0.05), mu = Math.hypot(vb[0], vb[2]) / tip;
    // the lift of the blades at their angle, and the air they throw down, each following the other (ge: the ground's help, Hayden's formula)
    const th = N.th[0] + (N.th[1] - N.th[0]) * S.thr, z = Math.max(h + N.hub[1], 3), ge = 1 - (1 - 1 / Math.max(1, 0.9926 + 0.0379 * Math.pow(2 * N.R / z, 2))) / (1 + Math.pow(Math.hypot(vb[0], vb[2]) / 14, 2)), dn = S.vi * ge + vb[1];
    // turning too slowly for the lift asked of them, the blades stall: they carry no more, and drag far more
    const most = 0.13 * r0 * A * tip * tip * N.sol, ask = r0 * A * tip * tip * N.sol * N.a / 2 * (th / 3 * (1 + 1.5 * mu * mu) - dn / tip / 2), over = clamp(ask / most - 0.8, 0, 1.5);
    const T = clamp(ask, -0.3 * P.W, Math.min(most, 2.2 * P.W));
    S.vi = clamp(S.vi + (T - 2 * r0 * A * S.vi * Math.sqrt(vb[0] * vb[0] + vb[2] * vb[2] + Math.pow(S.vi + vb[1], 2) + 9)) / (r0 * 5.6 * Math.pow(N.R, 3)) * dt, 0, 40);
    // the power it takes, and its turning: the engines hold it steady as long as they have power left
    const need = N.tail * (1.15 * T * S.vi * ge + T * vb[1] + N.p0 * Math.pow(S.rr, 3) * (1 + 4.65 * Math.min(mu * mu, 0.25) + 9 * over)), on = !C.off && !(S.cut && S.t > S.cut), give = on ? clamp(need + 6e6 * (1 - S.rr), 0, P.pow) : 0;
    S.pw = give / P.pow; S.need = need / P.pow; S.rr = clamp(S.rr + (give - need) / (N.J * N.om * N.om * Math.max(S.rr, 0.2)) * dt, 0, 1.12); S.off = !on;
    // the forces: the rotor's, along its axis, and the body's drag
    const D = 0.5 * r0; let F = add(rot(S.q, [-D * P.flat[0] * Math.abs(vb[0]) * vb[0], T - D * P.flat[1] * Math.abs(vb[1]) * vb[1], -D * P.flat[2] * Math.abs(vb[2]) * vb[2]]), [0, -P.W, 0]);
    // leaning: towards the lean the stick asks for, seen from the way the nose points. The wheels hold it level on the ground
    const f0 = rot(S.q, [1, 0, 0]), fh = norm([f0[0], 0, f0[2]]), rh = [-fh[2], 0, fh[0]], fast = smooth((V - 8) / 10), grip = S.wheels ? clamp(T / P.W, 0, 1) * 0.35 : 1, a = S.el * L.hover * grip, b = S.ai * (L.hover + (L.bank - L.hover) * fast) * grip;
    const d = unrot(S.q, norm(add([0, 1, 0], add(mul(fh, -Math.tan(a)), mul(rh, Math.tan(b)))))), k = Math.min(1, S.rr * S.rr), w2 = L.wn * L.wn * k, c2 = 2 * L.damp * L.wn * k;
    // the nose: the pedals turn it; at speed it swings into the airflow and follows a banked turn. With the pedals left to the game
    // the push of the tail rotor always matches the engines' torque; otherwise more power swings the nose to the left
    const right = -S.w[1], bank = Math.asin(clamp(-rot(S.q, [0, 0, 1])[1], -1, 1)), be = V > 3 ? Math.asin(clamp(vb[2] / V, -1, 1)) : 0;
    if (S.wheels || Math.abs(C.yaw || 0) > 0.05 || fast > 0.05) S.h0 = Math.atan2(f0[0], -f0[2]);
    const hold = fast > 0.05 || S.h0 == null ? 0 : -1.2 * Math.asin(Math.sin(Math.atan2(f0[0], -f0[2]) - S.h0));
    const turn = S.ru * L.yaw * (1 - 0.6 * fast) + (C.auto !== false ? hold + fast * (G * Math.tan(clamp(bank, -0.9, 0.9)) / Math.max(V, 12) + 1.4 * be) : fast * 1.4 * be - 0.9 * (S.pw - 0.5));
    let M = [(w2 * d[2] - c2 * S.w[0]) * P.I[0], -(4 * (turn - right)) * P.I[1], (-w2 * d[0] - c2 * S.w[2]) * P.I[2]];
    // the wheels: springs with grip, as an aeroplane's
    let wheels = 0; const tilt = Math.acos(clamp(rot(S.q, [0, 1, 0])[1], -1, 1));
    for (const w of [...P.mains, P.nose]) {
      const pw = add(S.p, rot(S.q, w)), pen = firm(pw[0], pw[2]) - pw[1]; if (pen <= 0) continue;
      const vp = add(S.v, rot(S.q, cross(S.w, w))), vs = dot(vp, rh), vl = dot(vp, fh);
      if (!S.wheels) { if (S.v[1] < -Y.hard) { stop(S, 'hard'); return S; } if (Math.abs(vs) > Y.side || tilt > 0.3) { stop(S, 'tip'); return S; } }
      const n = Math.max(0, P.k * pen - P.c * vp[1]), m = Y.roll + (C.brake && w !== P.nose ? Y.brake : 0), fw = add([0, n, 0], add(mul(fh, -clamp(vl * Y.along, -m * n, m * n)), mul(rh, -clamp(vs * Y.across, -0.7 * n, 0.7 * n))));
      F = add(F, fw); M = add(M, cross(w, unrot(S.q, fw))); wheels++;
    }
    if (h < P.cg * 0.8 && onLake(S.p[0], S.p[2])) { stop(S, 'wet'); return S; }
    if (crash(S)) { stop(S, 'built'); return S; }
    if (h < 12) for (const [q, what] of P.strike) { const pw = add(S.p, rot(S.q, q)); if (pw[1] < land(pw[0], pw[2])) { stop(S, onLake(pw[0], pw[2]) ? 'wet' : what); return S; } }
    S.v = add(S.v, mul(F, dt / P.m)); S.p = add(S.p, mul(S.v, dt));
    S.w = S.w.map((v, i) => v + M[i] / P.I[i] * dt); const dq = qmul(S.q, [0, ...S.w]); S.q = S.q.map((v, i) => v + 0.5 * dq[i] * dt); const ql = Math.hypot(...S.q); S.q = S.q.map((v) => v / ql);
    S.prop += S.rr * N.om * 0.42 * dt; // (drawn slower than it turns: at 60 pictures a second the real speed would seem to flicker or run backwards)
    if (!wheels) S.air = (S.air || 0) + dt; else { if (S.air > 0.25 && S.flown) { S.touch = (S.touch || 0) + 1; S.touchV = V; } S.air = 0; }
    S.al = 0; S.be = be; S.V = Math.hypot(vb[0], vb[2]); S.wheels = wheels; S.stall = false; S.n = T / P.W; S.lift = T; if (!wheels) S.flown = true;
    if (wheels && S.flown && len(S.v) < 0.5) S.landed = true;
    return S;
  }
  // The help that makes hovering possible for a beginner, as a modern helicopter's autopilot gives it. The lever asks for a climb or a
  // sink, and near its middle the height is held. With the stick let go it stops and stays there; at speed it keeps its speed instead. Without
  // the help (C.raw) the stick only leans it, and the lever sets the blades' angle.
  function hoverHelp(S, C) {
    const dt = STEP, H = Object.assign(HELP, C), h = S.p[1] - land(S.p[0], S.p[2]), k = S.hp || (S.hp = { li: S.thr || 0.4, x: 0, z: 0, hh: null, v: null }); H.off = !!C.off || !!S.cut && S.t > S.cut; H.raw = C.raw;
    const f0 = rot(S.q, [1, 0, 0]), fh = norm([f0[0], 0, f0[2]]), rh = [-fh[2], 0, fh[0]], vf = dot(S.v, fh), vr = dot(S.v, rh), va = dot(sub(S.v, S.wv || [0, 0, 0]), fh), lever = clamp(C.thr || 0, 0, 1), sp = clamp(C.pitch || 0, -1, 1), sr = clamp(C.roll || 0, -1, 1);
    if (S.mode !== 'fly' || C.raw) { k.hh = null; k.li = S.thr; return H; }
    // the lever. Without the engines it moves the blades itself; right down, the angle is trimmed to keep the rotor at its
    // speed. Raised close to the ground, it uses up no more of the spin than a soft touchdown needs; raised high up, it wastes it
    if (H.off) {
      const up = h - P.cg, idle = clamp(0.17 + (S.rr - 1) * 1.6, 0, 0.4);
      if (lever < 0.12) H.thr = idle;
      else if (S.wheels) H.thr = Math.max(0, S.thr - 0.5 * dt);
      else if (up < 9) H.thr = clamp(Math.min(S.thr + clamp((-0.5 - 0.75 * up - S.v[1]) * 0.03 - (S.n - 1) * 0.06, -0.05, 0.05), Math.max(idle, lever * 3)), 0, 1);
      else H.thr = lever;
      k.li = H.thr; k.hh = null;
    }
    else if (S.wheels && lever < 0.52) { k.li = Math.max(0, k.li - 0.5 * dt); H.thr = Math.min(k.li, lever * 0.6); k.li = H.thr; k.hh = null; }
    else {
      const x = (lever - 0.5) / 0.5, ax = Math.abs(x); let want;
      if (ax < 0.12) { if (k.hh == null) { k.hh = S.p[1] + clamp(S.v[1], -6, 6) * 0.7; if (S.v[1] > 0.15 && h - P.cg < 1.5) k.hh = Math.max(k.hh, S.p[1] - h + P.cg + 1.5); } const low = S.trip && vf > 8 ? tripLow(S) : 0; if (low > 0) k.hh = Math.max(k.hh, S.lowY); want = clamp((k.hh - S.p[1]) * 0.7, -2.5, low > 0 ? 6 : 2.5); }
      else { k.hh = null; want = Math.sign(x) * (ax - 0.12) / 0.88 * (x > 0 ? 9 : 8); }
      want = Math.max(want, -(0.7 + 0.32 * Math.max(0, h - P.cg)));
      if (S.wheels && x > 0.12 && S.n < 0.97) k.li = Math.min(1, k.li + 0.16 * dt); // (standing on its wheels: the blades take up the weight in about three seconds)
      const e = want - S.v[1], full = S.need > 0.97; k.li = clamp(k.li + (full && e > 0 ? -0.1 : 0.07 * clamp(e, -4, 4)) * dt, 0, 1); H.thr = clamp(k.li + 0.055 * clamp(e, -5, 5), 0, 1);
    }
    if (S.wheels) { k.x = k.z = 0; k.v = null; return H; }
    // the stick: a lean while it is held; let go, the lean that brakes to a stop, or at speed the one that keeps the speed
    const Lh = P.lean.hover, cruise = k.v != null ? vf > 11 : vf > 14, near = 1 - smooth((Math.hypot(vf, vr) - 4) / 8);
    if (Math.abs(sp) > 0.05) { k.v = null; k.x *= 1 - 0.3 * dt; H.pitch = sp + k.x; if (sp < 0) H.pitch *= 1 - smooth((va - 62) / 14) * 0.65; }
    else if (cruise) { if (k.v == null) { k.v = Math.min(vf, 72); k.x = 0; } const e = k.v - vf; k.x = clamp(k.x - 0.02 * e * dt, -0.6, 0.3); H.pitch = clamp(-0.09 * e + k.x, -0.8, 0.6); }
    else { k.v = null; k.x = clamp(k.x + 0.12 * vf * near * dt, -0.6, 0.6); H.pitch = clamp(0.34 * vf + k.x, -0.75, 0.75); }
    if (Math.abs(sr) > 0.05) { k.z *= 1 - 0.3 * dt; H.roll = sr + k.z; }
    else if (cruise || vf > 14) { k.z = 0; H.roll = 0; }
    else { k.z = clamp(k.z - 0.12 * vr * near * dt, -0.6, 0.6); H.roll = clamp(-0.34 * vr + k.z, -0.75, 0.75); }
    H.pitch = clamp(H.pitch, -1, 1); H.roll = clamp(H.roll, -1, 1);
    // without engines, too steep a braking lean would use up the spin: the pilot decides
    if (H.off) { H.pitch = Math.abs(sp) > 0.05 ? sp : cruise ? H.pitch : 0; if (Math.abs(sr) < 0.05) { const q = h < 35 ? 0.32 : 0.1; H.roll = clamp(-q * vr, -0.6, 0.6); }
      // just above the ground the nose turns to point the way it moves, so that the wheels touch down rolling straight
      if (h - P.cg < 14 && Math.abs(C.yaw || 0) < 0.05 && vf > 3) H.yaw = clamp(vr * 0.22, -1, 1); }
    return H;
  }
  function stop(S, why) { S.mode = 'stopped'; S.why = why; S.v = [0, 0, 0]; S.w = [0, 0, 0]; }
  // run a frame of any length as whole fixed steps; the rest carries to the next frame
  function advance(S, C, dt) { S.acc += Math.min(dt, 0.25); while (S.acc >= STEP) { S.p0 = S.p; S.q0 = S.q; S.r0 = S.prop; step(S, typeof C === 'function' ? C(S) : C); S.acc -= STEP; } return S; }
  // What to draw: the flight moves in steps of 1/120 s, and a frame falls somewhere between two of them. The picture shows
  // the plane where it is at that moment, so it glides at any frame rate and does not jump a whole step now and then.
  function between(S) {
    if (!S.p0 || len(sub(S.p, S.p0)) > 3) return S;
    const u = clamp(S.acc / STEP, 0, 1), V = Object.create(S), d = S.q0.reduce((a, v, i) => a + v * S.q[i], 0) < 0 ? -1 : 1;
    V.p = add(S.p0, mul(sub(S.p, S.p0), u)); const q = S.q0.map((v, i) => v + (S.q[i] * d - v) * u), l = Math.hypot(...q); V.q = q.map((v) => v / l);
    V.prop = S.r0 + (S.prop - S.r0) * u; return V;
  }
  // The steadying hand: with the stick let go, the plane settles on the path its power can hold, and does not swing up and
  // down for a minute as a real one left alone would. It holds most of the height in a turn, levels small banks, and
  // with the stick held over stops the roll at about 60°. The more the pilot moves the stick, the less it does; on the ground it does nothing.
  const HELP = {};
  // The airliner's computers: the stick asks for a change of the path and a rate of roll, not for a position of the surfaces. Let go,
  // it keeps the path and the bank it has. It stays below the stall and does not bank past 45°, whatever the stick asks.
  function flyByWire(S, C) {
    const L = P.fbw, dt = STEP; Object.assign(HELP, C); const pit = clamp(C.pitch || 0, -1, 1), rol = clamp(C.roll || 0, -1, 1);
    if (S.wheels || S.mode !== 'fly' || S.V < 30) { S.fb = null; HELP.pitch = pit > 0 ? pit * L.lift / P.eUp : pit; return HELP; }
    const gam = Math.atan2(S.v[1], Math.hypot(S.v[0], S.v[2])), z = rot(S.q, [0, 0, 1])[1], bank = Math.asin(clamp(-z, -1, 1));
    const fb = S.fb || (S.fb = { path: gam, bank: 0 });
    fb.path = clamp(clamp(fb.path + pit * L.pitch * dt, gam - 0.07, gam + 0.07), -0.2, 0.27);
    // held over, it banks up to the most allowed; let go, it comes back to the bank it keeps, and small banks go level
    const lim = L.bank + (L.most - L.bank) * Math.max(0, Math.abs(rol) - 0.3) / 0.7; const rr = rol * L.roll * (rol * fb.bank > 0 ? clamp((lim - Math.abs(fb.bank)) / 0.3, 0, 1) : 1); fb.bank += rr * dt;
    if (Math.abs(fb.bank) > lim) fb.bank = Math.sign(fb.bank) * Math.max(lim, Math.abs(fb.bank) - 0.12 * dt); if (Math.abs(rol) < 0.05 && (S.trip || Math.abs(fb.bank) < 0.05)) { const w = (S.trip ? 0.16 : 0.05) * dt; fb.bank -= clamp(fb.bank, -w, w); }
    // on a discovery flight, low over the hills, it takes a climbing path by itself, with the power for it
    const low = S.trip && pit > -0.4 && (C.thr || 0) > 0.2 ? tripLow(S) : 0; if (low > 0) { const u = Math.min(0.1, low * 0.001); fb.path = Math.max(fb.path, Math.min(u, gam + 0.03)); HELP.thr = Math.max(C.thr, Math.min(1, 0.4 + low * 0.01)); }
    const q = Math.max(0.5 * rho(S.p[1]) * S.V * S.V, 500);
    const K = coef(0, S.fl), top = K.as - 0.05, A = P.turn, qn = Math.min(q / P.qref, 2.5);
    // near its lowest safe speed it takes the path its power can hold, so it slows no further; not in the last metres of a landing
    const slow = S.V / (1.12 * vstall(Math.round(S.fl), S.p[1])), can = (thrust(S.thr, S.V) - q * P.S * (coef(S.al, S.fl).cd + P.gear.cd * S.gear)) / P.W;
    const cap = S.p[1] - surf(S.p[0], S.p[2]) < 18 ? 1 : clamp(can, -0.16, 0.2) + (slow - 1) * 1.6, held = fb.path > cap, up = held ? Math.min(pit, 0) : pit; if (held) fb.path = Math.max(cap, fb.path - 0.16 * dt);
    const n = Math.cos(gam) / Math.max(0.5, Math.cos(bank)) + S.V / G * (0.9 * (fb.path - gam) + up * L.pitch);
    const want = (P.W * n / (q * P.S) - K.cl) / P.a, al = clamp(want, -0.08, top);
    if (want > top) fb.path = Math.min(fb.path, gam + 0.01); // too slow for that path: it gives way before the stall
    S.prot = slow < 1.12 && (held || want > top);
    // the elevator also carries the nose round in a turn or a pull-up, against the tail's damping
    const ask = al + (A.tailD * Math.sqrt(qn) + A.tailD0) * (G / S.V * Math.tan(Math.abs(bank)) * Math.sin(Math.abs(bank)) + up * L.pitch) / (A.tail * qn);
    HELP.pitch = clamp((ask - P.a0) / (ask > P.a0 ? P.eUp : P.eDown), -1, 1);
    HELP.roll = clamp((rr + 0.9 * (fb.bank - bank)) / P.roll, -1, 1);
    return HELP;
  }
  function steady(S, C) {
    if (P.rotor) return hoverHelp(S, C);
    if (P.quad) return quadHelp(S, C);
    if (P.balloon) return balloonHelp(S, C);
    if (P.fbw) return flyByWire(S, C);
    if (S.wheels || S.mode !== 'fly' || S.V < 12) return C;
    const up = clamp(1 - Math.abs(C.pitch || 0) * 2.5, 0, 1), ro = clamp(1 - Math.abs(C.roll || 0) * 4, 0, 1); const z = rot(S.q, [0, 0, 1])[1], bank = Math.asin(clamp(-z, -1, 1)), ab = Math.abs(bank);
    if (!up && !ro && ab < 0.7) return C;
    const low = S.trip ? tripLow(S) : 0; // on a discovery flight the help does a little more: see below
    const K = coef(S.al, S.fl), wy = S.wv ? S.wv[1] : 0, path = Math.asin(clamp((S.v[1] - wy) / S.V, -1, 1));
    let best = clamp((thrust(S.thr, S.V) - 0.5 * rho(S.p[1]) * S.V * S.V * P.S * K.cd) / P.W, -0.2, 0.16);
    const load = 1 / Math.cos(Math.min(ab, 0.8)) - 1; if (load > 0.02 && best < 0 && best > -0.09) best *= 0.3;
    if (low > 0) best = Math.max(best, Math.min(0.09, low * 0.004));
    let el = clamp(2.2 * (best - path), -0.5, 0.45) + load * Math.max(0, K.cl) / P.a / P.eUp;
    // never towards the stall
    el = Math.min(el, (coef(0, S.fl).as - 0.07 - P.a0) / P.eUp);
    Object.assign(HELP, C); HELP.pitch = clamp((C.pitch || 0) + el * up, -1, 1);
    if (low > 0 && up > 0.5 && (C.thr || 0) > 0.45) HELP.thr = Math.max(C.thr, Math.min(1, 0.7 + low * 0.02));
    const want = ab < 0.14 || S.trip ? 0 : ab > 0.7 ? 0.7 * Math.sign(bank) : bank; const out = (C.roll || 0) * bank > 0 ? clamp((1.1 - ab) / 0.35, 0, 1) : 1;
    HELP.roll = clamp((C.roll || 0) * out + clamp((want - bank) * 1.5, -0.4, 0.4) * ro, -1, 1);
    return HELP;
  }
  // On a discovery flight: the wings come level when the keys are let go, so a turn ends where one wants it to; and too low over the ground ahead (P.clear)
  // the plane climbs back by itself, unless the nose is held down or the throttle is pulled back. How far below that it is, in metres
  function tripLow(S) {
    if (S.lowT == null || S.t - S.lowT > 0.5 || S.t < S.lowT) { const v = Math.hypot(S.v[0], S.v[2]) || 1; let up = -1e9; for (let d = 0; d <= P.clear[0]; d += P.clear[0] / 10) up = Math.max(up, surf(S.p[0] + S.v[0] / v * d, S.p[2] + S.v[2] / v * d)); S.lowT = S.t; S.lowY = up + P.clear[1]; }
    return Math.max(0, S.lowY - S.p[1]);
  }
  // what the instruments show
  function read(S) {
    const f = rot(S.q, [1, 0, 0]), u = rot(S.q, [0, 1, 0]), rgt = rot(S.q, [0, 0, 1]);
    const pitch = Math.asin(clamp(f[1], -1, 1)), bank = Math.atan2(-rgt[1], u[1]);
    const hdg = (Math.atan2(f[0], -f[2]) * 180 / Math.PI + 360) % 360, hr = hdg * Math.PI / 180, wv = S.wv || [0, 0, 0];
    // over the ground: speed and track; and the wind's parts along the heading (headwind +) and across it (from the left +)
    const gs = Math.hypot(S.v[0], S.v[2]), trk = gs > 0.5 ? (Math.atan2(S.v[0], -S.v[2]) * 180 / Math.PI + 360) % 360 : hdg;
    const hw = -(wv[0] * Math.sin(hr) - wv[2] * Math.cos(hr)), xw = wv[0] * Math.cos(hr) + wv[2] * Math.sin(hr);
    return { V: S.V, kt: S.V * 3.6 / 1.852, kmh: S.V * 3.6, h: S.p[1] - land(S.p[0], S.p[2]), vs: S.v[1], al: S.al, pitch, bank, hdg, thr: S.thr, fl: S.fl, stall: S.stall, n: S.n, ground: S.wheels > 0,
      gs: gs / KT, trk, hw: hw / KT, xw: xw / KT, wind: S.wind, vario: S.vario || 0 };
  }
  // how hard the plane shakes near the stall, 0 to 1: the air breaking away from the wing beats on the tail
  function buffet(S) {
    if (P.rotor || P.quad || P.balloon || S.wheels || S.mode !== 'fly' || S.V < 12) return 0;
    const as = coef(S.al, S.fl).as, u = clamp((S.al - as + 0.05) / 0.08, 0, 1); return u * u * (3 - 2 * u);
  }
  // what one hears, as levels (0 to about 1) and pitches: the engine, the air rushing past (louder and brighter with
  // airspeed, and in a sideslip), the shaking near the stall, the tyres on the ground, rain, and the stall horn
  function hear(S, rain, off) {
    const V = S.V || 0, a = clamp(V / P.sound.air, 0, 1.2), gs = S.wheels ? Math.hypot(S.v[0], S.v[2]) : 0, slip = V > 12 ? Math.min(1, Math.abs(S.be || 0) * 4) : 0;
    if (P.rotor) return rotorHear(S, rain, off, V, gs);
    // the balloon: almost silent, as it moves with the air; then the roar of the burner, and the hiss of the open vent
    if (P.balloon) { const f = S.flame || 0; return { rpm: 0, eng: 0, wind: 0.015 + 0.02 * Math.min(1, V) + 0.42 * f + 0.05 * (S.open || 0), body: 300 + 420 * f, air: 700 + 500 * f, hiss: 0.1 + 0.5 * f + 0.3 * (S.open || 0), shake: 0.1 * f, tyre: 0, tyreF: 90, rain: 0, horn: 0, beep: null }; }
    if (P.quad) { const n = Math.sqrt(clamp(S.n || 0, 0, 2.2)); return { rpm: 0, eng: 0, wind: 0.12 * a * a, body: 500, air: 1400, hiss: 0.1 * a, shake: 0, tyre: 0, tyreF: 90, rain: 0.05 * (rain || 0), horn: 0, beep: null, quad: { g: off || S.off ? 0 : 0.05 * Math.min(1, n * n) + 0.012 * Math.min(1, n * 4), hz: S.f.map((f, i) => [1, 1.012, 0.991, 1.021][i] * 196 * Math.sqrt(Math.max(0.01, f * 4 / P.W))) } }; }
    return { rpm: clamp(0.25 + 0.6 * S.thr + 0.15 * V / P.sound.rpm, 0, 1.2), eng: !P.ts ? 0 : off ? 0.006 : 0.03 + 0.05 * Math.max(S.thr, 0.8 * (S.rev || 0)),
      wind: 0.34 * Math.pow(a, 1.6) * (1 + 0.5 * slip) + (P.spool ? 0.2 * Math.max(S.thr, 0.8 * (S.rev || 0)) : 0), // (jet engines roar)
      body: 260 + 900 * a * a, air: 900 + 1500 * a, hiss: 0.05 + 0.4 * a * a + 0.15 * slip,
      shake: 0.5 * buffet(S), tyre: (P.float ? 0.38 : 0.3) * Math.pow(clamp(gs / 30, 0, 1), 0.8), tyreF: P.float ? 260 + 34 * gs : 90 + 6 * gs, // (on floats: the rush of water)
       rain: 0.05 * (rain || 0), horn: S.stall ? 0.035 : 0, beep: P.soar && !S.wheels ? beep(S.vario || 0) : null };
  }
  // the helicopter: each blade that passes gives a soft beat, stronger as the blades carry more and in a fast descent; above it the turbines whine
  function rotorHear(S, rain, off, V, gs) { off = off || S.off;
    const a = clamp(V / P.sound.air, 0, 1.2), n = clamp(S.n || 0, 0, 1.6), run = clamp(S.rr, 0, 1.1), sink = clamp(-S.v[1] / 6, 0, 1) * clamp(V / 20, 0, 1);
    return { rpm: 0.4 + 0.5 * (S.pw || 0), eng: off ? 0.003 : 0.012 + 0.022 * (S.pw || 0), wind: 0.26 * Math.pow(a, 1.6) + 0.05 * run, body: 260 + 700 * a * a, air: 900 + 1300 * a, hiss: 0.08 + 0.35 * a * a, shake: 0,
      tyre: 0.25 * Math.pow(clamp(gs / 30, 0, 1), 0.8), tyreF: 90 + 6 * gs, rain: 0.05 * (rain || 0), horn: 0, beep: null, beat: { g: (0.16 + 0.34 * n + 0.2 * sink) * run * run, hz: 5 * P.rotor.om / (2 * Math.PI) * Math.max(run, 0.05), low: 210 + 190 * n + 120 * sink }, whine: { g: off ? 0 : 0.007 + 0.007 * (S.pw || 0), hz: 1250 + 420 * (S.pw || 0) } };
  }
  // what is happening, as the key of one calm sentence (labels() has the words); null while a warning says it instead
  function what(S, C) {
    const r = read(S), kt = r.kt, thr = C.thr, gv = len(S.v), xw = Math.abs(r.xw) > 4 ? Math.sign(r.xw) : 0;
    if (S.mode !== 'fly') return null;
    if (P.rotor) return rotorSays(S, C, r);
    if (P.quad) return quadSays(S, C, r);
    if (P.balloon) return balloonSays(S, C, r);
    // on the water: floating, pushing up to the hump, skimming, or slowing down after a landing
    if (r.ground && P.float) {
      const U = S.hy ? S.hy.U : gv, deg = r.pitch * 180 / Math.PI;
      if (thr < 0.3) return U > 6 ? 'wslow' : U > 1.5 || thr > 0.05 ? 'wtaxi' : 'float';
      if (U > 8 && deg > 8.7) return 'whigh'; if (U > 12 && deg < 1.5) return 'wlow';
      if (U < 7) return 'plough'; if (U < 13) return thr > 0.85 ? 'hump' : 'whalf';
      return kt < P.kts.rotate ? 'skim' : 'rotate';
    }
    if (r.ground) {
      if (gv < 1 && thr < 0.1) return 'still';
      if (P.gear && S.spoil > 0.5 && gv > 1) return S.rev > 0.3 ? 'rev' : 'spoil';
      if (C.brake && gv > 1) return 'braking';
      if (P.gear && thr > 0.5 && S.fl < 0.5 && gv < 40) return 'toflap';
      if (P.spool && thr - S.thr > 0.25 && gv < 20) return 'spool';
      if (xw && gv > 3 && kt < P.kts.taxi) return xw > 0 ? 'xgL' : 'xgR';
      if (thr > 0.5) return kt < P.kts.rotate ? 'roll' : 'rotate';
      return 'taxi';
    }
    if (r.stall) return null;
    const as = coef(0, S.fl).as, ab = Math.abs(r.bank);
    // in the airliner: the wheels, the flaps, the speed for them, and engines that take their time
    if (P.gear) {
      const dn = C.gear !== false;
      if (S.prot) return 'prot';
      if (dn && r.vs > 1.5 && r.h > 15) return 'gearup';
      if (!dn && r.vs < -1 && r.h < 450 && kt < 200) return 'geardn';
      if (S.fl > 0.5 && kt > 190) return 'flup';
      if (dn && r.vs < -1 && r.h < 500 && kt > 160) return 'fast';
      if (P.spool && thr - S.thr > 0.25) return 'spool';
    }
    if (r.al > as - 0.09) return 'slow';
    if (ab > 0.8) return 'steep';
    // in the glider: air that rises or sinks, and the airbrakes
    if (P.soar && r.h > 15) { if (S.fl > 0.5) return 'brk'; if (S.up > 0.8) return 'lift'; if (S.up < -0.5) return 'sink'; }
    if (ab > 0.26) return 'bank';
    if (r.h < 15 && r.vs < -0.5) return 'flare';
    if (xw && r.h < 150) return xw > 0 ? 'xaL' : 'xaR';
    if (r.vs > 1.5) return thr < 0.35 ? 'zoom' : 'climb';
    if (r.vs < -1.5) return thr < 0.08 || !P.ts ? 'glide' : 'descend';
    return P.ts ? 'level' : 'glide';
  }
  // the same for the drone: first the battery and the way home, then the fence, then what it is doing
  function quadSays(S, C, r) {
    const h = r.h - P.cg, F = fromPilot(S), v = Math.hypot(S.v[0], S.v[2]);
    if (r.ground) return S.batt < P.low.warn ? 'qempty' : 'qstill';
    if (S.rth) return S.rth === 'here' ? 'qhere' : S.auto ? 'qauto' : 'qhome';
    if (S.batt < P.low.warn) return 'qlow';
    if (h > P.fence.h - 3) return 'qtop'; if (F.d > P.fence.r - 8) return 'qedge'; if (inWay(S.p, 3)) return 'qnear'; if (F.d > 250) return 'qfar';
    return r.vs > 1 ? 'qup' : r.vs < -0.8 ? 'qdown' : v > 1.5 ? 'qgo' : S.wind && !C.raw ? 'qwind' : C.raw && v > 0.5 ? 'qdrift' : 'qhover';
  }
  // the same for the helicopter
  function rotorSays(S, C, r) {
    const h = r.h - P.cg, gs = r.gs;
    if (r.ground) return gs > 1 ? 'hroll' : S.off ? 'hoff' : 'hstill';
    if (S.off) return S.rr < 0.85 || h > 30 && C.thr > 0.2 ? 'hspin' : h < 30 ? 'hflare' : 'hauto';
    if (S.need > 0.99) return 'hmax'; if (S.rr < 0.93) return 'hspin';
    if (gs < 12) return r.vs > 1.5 ? 'hup' : r.vs < -1 ? 'hdown' : gs > 1.5 ? 'hslide' : h < 9 ? 'hlow' : 'hhigh';
    if (Math.abs(r.bank) > 0.26) return 'bank';
    return r.vs > 1.5 ? 'climb' : r.vs < -1.5 ? 'descend' : gs < 45 ? 'hgain' : 'level';
  }
  // the way to a landing pad: how far, and how far round to the right of the nose (degrees)
  const padWay = (S, id) => { const A = PADS.find((q) => q.id === id), dx = A.c[0] - S.p[0], dz = A.c[1] - S.p[2]; return { d: Math.hypot(dx, dz), turn: adiff(Math.atan2(dx, -dz) * 180 / Math.PI, read(S).hdg) }; };
  // ---------------- the approach: where the plane is against the 3° path to the runway it is heading for, or null.
  // d: to the aiming point, 100 m past the runway's start; lat: to the right of the centre line; ang: the angle of the
  // path it is on. say: 'on', 'hi', 'lo', or 'L' and 'R' when the centre line is to the left or right.
  // Beside the aiming point stand four lights (a PAPI): each shows white from above its own angle and red from below,
  // so two white and two red is the 3° path.
  const PAPI = [2.5, 2.83, 3.17, 3.5], AIM = 100; // from the outer light to the one nearest the runway
  const papiWhite = (ang) => PAPI.map((a) => ang > a);
  const ends = () => RWYS.flatMap((RW) => [0, 1].map((e) => { const sg = e ? -1 : 1, T = e ? RW.B : RW.A, dir = mul(RW.dir, sg), right = mul(RW.right, sg);
    return { id: RW.ids[e], hdg: (RW.hdg + 180 * e) % 360, dir, right, w: RW.w, aim: add(T, mul(dir, RW.aim || AIM)), in: RW.aim || AIM, big: !!RW.big }; }));
  const fromEnd = (S, E) => { const u = add(S.p, mul(E.aim, -1)), d = -(u[0] * E.dir[0] + u[2] * E.dir[2]), lat = u[0] * E.right[0] + u[2] * E.right[2];
    return { d, lat, ang: Math.atan2(u[1], d) * 180 / Math.PI }; };
  function approach(S) {
    const r = read(S); let best = null;
    if (S.mode !== 'fly' || P.rotor || P.quad || P.balloon || r.ground || r.h < 15 || r.vs > 1.5) return null;
    // (a floatplane is guided to the lake instead, from the south, where the shore is low)
    for (const E of P.float ? [{ id: '', hdg: LANE.hdg, dir: LANE.dir, right: LANE.right, w: 80, aim: add(LANE.T, mul(LANE.dir, AIM)), in: AIM }] : ends()) {
      if (P.home && !E.big) continue; // the small fields are too short for the airliner
      const { d, lat, ang } = fromEnd(S, E), off = adiff(r.trk, E.hdg);
      if (d < 150 || d > (P.home ? 9000 : 6000) || Math.abs(off) > 40 || Math.abs(lat) > Math.max(120, 0.25 * d) || ang < 0.7 || ang > 9 || (best && best.d < d)) continue;
      // already turned towards the centre line: no need to say so
      const aside = Math.abs(lat) > Math.max(12, d * 0.044) && -Math.sign(lat) * off < 4;
      best = { id: E.id, in: E.in, d, lat, ang, white: papiWhite(ang), say: ang < 2 ? 'lo' : aside ? (lat > 0 ? 'L' : 'R') : ang > PAPI[3] ? 'hi' : ang < PAPI[0] ? 'lo' : 'on' };
    }
    return best;
  }
  // ---------------- exercises: each sets the plane up and has three steps, checked in order; no scores or timers
  // A step's check gets the state S, the controls C, read(S) as r, and m, the exercise's own memory.
  const held = (m, k, ok, t, secs) => { if (!ok) { m[k] = null; return false; } if (m[k] == null) m[k] = t; return t - m[k] >= secs; };
  const onRunway = (S) => S.p[0] > -60 && S.p[0] < 840 && Math.abs(S.p[2]) < 16;
  PLANES.trainer.ex = [
    { id: 'takeoff', start: 'runway', link: ['phases', 2], steps: [
      (S, C) => C.thr > 0.9,
      (S, C, r) => !r.ground && r.h > 3,
      (S, C, r) => r.h > 100] },
    { id: 'pitch', start: 'air', link: ['forces', 5], steps: [
      (S, C, r) => r.vs > 2 && r.kt < 75,
      (S, C, r) => r.vs < -2 && r.kt > 85,
      (S, C, r, m) => held(m, 'lvl', Math.abs(r.vs) < 0.75 && r.h > 250 && r.h < 350, S.t, 5)] },
    { id: 'turn', start: 'air', link: ['axes', 5], steps: [
      (S, C, r) => Math.abs(r.bank) > 0.44 && Math.abs(r.bank) < 0.61,
      (S, C, r, m) => Math.abs(m.turned || 0) > 80 * Math.PI / 180,
      (S, C, r) => Math.abs(r.bank) < 0.09] },
    { id: 'rudder', start: 'air', auto: false, link: ['axes', 4], steps: [
      (S, C, r) => Math.abs(r.bank) > 0.35,
      (S, C, r, m) => held(m, 'co', Math.abs(C.yaw) > 0.3 && Math.abs(C.roll) > 0.3 && Math.sign(C.yaw) === Math.sign(C.roll), S.t, 1),
      (S, C, r) => Math.abs(r.bank) < 0.09 && Math.abs(S.be) < 0.035] },
    { id: 'stall', start: 'air', link: ['lift', 5], steps: [
      (S, C, r) => C.thr < 0.05 && r.kt < 62,
      (S, C, r, m) => { if (r.stall) m.st = true; return !!m.st; },
      (S, C, r) => !r.stall && C.thr > 0.9 && r.vs > 0.5 && r.kt > 55] },
    { id: 'flaps', start: 'air', link: ['flaps', 3], steps: [
      (S, C, r, m) => { if (r.stall && S.fl < 0.1 && r.kt < 60) { m.v0 = r.kt; return true; } return false; },
      (S, C, r) => S.fl > 1.9 && !r.stall,
      (S, C, r, m) => { if (r.stall && S.fl > 1.9 && r.kt < 60) { m.v1 = r.kt; return true; } return false; }] },
    { id: 'landing', start: 'final', link: ['phases', 6], steps: [
      (S, C, r) => r.h < 60 && S.fl > 1.5 && r.kt > 55 && r.kt < 75,
      (S, C, r) => r.h < 6 && C.thr < 0.15,
      (S, C, r) => r.ground && r.gs < 2 && onRunway(S)] },
    { id: 'glide', start: 'high', engine: false, link: ['forces', 6], steps: [
      (S, C, r, m) => held(m, 'bg', r.kt > 58 && r.kt < 72, S.t, 5),
      (S, C, r) => S.p[0] > FIELD.x0 && S.p[0] < FIELD.x1 && Math.abs(S.p[2]) < FIELD.z1 && r.h < 150,
      (S, C, r) => r.ground && r.gs < 2] },
    // with the wind: a crosswind take-off, then crabbing along the runway's line; into the wind and with it behind;
    // and an approach in mist, found by heading and height alone
    { id: 'xwind', start: 'runway', wind: { from: 360, kt: 10 }, link: ['nav', 2], steps: [
      (S, C, r) => r.ground && r.kt > 40 && Math.abs(S.p[2]) < 8,
      (S, C, r) => !r.ground && r.h > 30,
      (S, C, r, m) => held(m, 'cr', r.h > 30 && Math.abs(adiff(r.trk, 90)) < 5 && Math.abs(adiff(r.hdg, r.trk)) > 3, S.t, 8)] },
    { id: 'wind', start: 'air', wind: { from: 90, kt: 12 }, link: ['nav', 2], steps: [
      (S, C, r, m) => { const ok = held(m, 'a', Math.abs(adiff(r.hdg, 90)) < 10 && Math.abs(r.vs) < 1.5, S.t, 5); if (ok) { m.ia = r.kt; m.ga = r.gs; } return ok; },
      (S, C, r) => Math.abs(adiff(r.hdg, 270)) < 15,
      (S, C, r, m) => { const ok = held(m, 'b', Math.abs(adiff(r.hdg, 270)) < 10 && Math.abs(r.vs) < 1.5 && Math.abs(r.bank) < 0.12, S.t, 5); if (ok) { m.ib = r.kt; m.gb = r.gs; } return ok; }] },
    { id: 'mist', start: 'mist', wx: 'mist', link: ['nav', 4], steps: [
      (S, C, r) => Math.abs(S.p[2]) < 30 && Math.abs(adiff(r.trk, 90)) < 6 && S.p[0] < -600,
      (S, C, r, m) => { const path = (40 - S.p[0]) * Math.tan(3 * Math.PI / 180); return held(m, 'gp', S.p[0] < -500 && Math.abs(S.p[2]) < 40 && Math.abs(r.h - path) < Math.max(15, 0.25 * path) && r.vs < 0, S.t, 5); },
      (S, C, r) => r.ground && r.gs < 2 && onRunway(S)] },
  ];
  // ---- the airliner's: a take-off, a turn begun and ended early, and an approach with a landing. Its runway's own axes:
  // metres along it from the start, and to the right of its middle
  const onBig = (S) => { const R = RWYS[2], x = S.p[0] - R.A[0], z = S.p[2] - R.A[2]; return [x * R.dir[0] + z * R.dir[2], x * R.right[0] + z * R.right[2]]; };
  PLANES.airliner.ex = [
    { id: 'depart', start: 'runway', link: ['phases', 2], steps: [
      (S, C, r) => r.ground && C.thr > 0.9 && S.fl > 0.5 && r.kt > 100,
      (S, C, r) => !r.ground && r.h > 15 && C.gear === false,
      (S, C, r) => r.h > 300 && S.gear < 0.02 && S.fl < 0.5] },
    { id: 'wide', start: 'air', link: ['axes', 5], steps: [
      (S, C, r) => r.bank > 0.38 && r.bank < 0.62,
      (S, C, r, m) => (m.turned || 0) > 40 * Math.PI / 180 && r.bank > 0.2,
      (S, C, r, m) => held(m, 'w', Math.abs(adiff(r.hdg, 140)) < 6 && Math.abs(r.bank) < 0.07, S.t, 5)] },
    { id: 'arrive', start: 'final', link: ['gear', 4], steps: [
      (S, C, r) => r.h < 100 && S.fl > 1.5 && S.gear > 0.98 && r.kt > 125 && r.kt < 155 && Math.abs(onBig(S)[1]) < 60,
      (S, C, r) => r.h < 8 && C.thr < 0.15,
      (S, C, r) => { const [u, v] = onBig(S); return r.ground && r.gs < 2 && u > 0 && u < RWYS[2].len && Math.abs(v) < RWYS[2].w / 2; }] },
  ];
  PLANES.airliner.pilot = function (S, X) {
    const r = read(S), m = X.p || (X.p = {}), id = X.id, cl = (v, a = -1, b = 1) => clamp(v, a, b), [u, lat] = onBig(S), hdg = RWYS[2].hdg, vl = S.v[0] * RWYS[2].right[0] + S.v[2] * RWYS[2].right[2];
    const bank = (b) => cl((b - r.bank) * 3, -0.7, 0.7), vs = (v) => cl((v - S.v[1]) * 0.12, -0.5, 0.5), alt = (h) => vs(cl((h - S.p[1]) * 0.06, -5, 6)), keep = (kt) => cl(0.24 + (kt - r.kt) * 0.03, 0, 1), head = (h) => bank(cl(adiff(h, r.trk) * 0.03, -0.4, 0.4));
    const steer = () => cl(adiff(hdg - cl(lat * 0.4, -6, 6), r.hdg) * 0.08 + S.w[1] * 2, -0.6, 0.6);
    if (id === 'depart') {
      if (r.ground) return { thr: S.t > 2 ? 1 : 0, flaps: 1, gear: true, pitch: r.kt > 138 ? 0.8 : 0, yaw: steer() };
      return { thr: X.done ? keep(210) : r.h > 250 ? 0.8 : 1, flaps: r.kt > 172 && r.h > 100 ? 0 : 1, gear: r.h < 18, roll: r.h > 15 ? head(hdg) : bank(0), pitch: r.h < 25 ? (r.pitch < 0.22 ? 0.5 : 0) : X.done ? alt(700) : vs(r.kt < 165 ? 8 : 10) };
    }
    // the turn: into 27° of bank, and out of it again well before the new heading
    if (id === 'wide') { if (S.t > 2.5 && !m.on) m.on = 1; const to = adiff(140, r.hdg); if (m.on === 1 && to < 14) m.on = 2; return { thr: keep(210), flaps: 0, gear: false, pitch: alt(900), roll: m.on === 1 ? bank(0.47) : m.on === 2 ? bank(cl(to * 0.035, -0.3, 0.42)) : bank(0) }; }
    // the approach: the nose for the path, the throttle for the speed; near the ground the descent dies away
    const path = Math.max(0, (RWYS[2].aim - u) * Math.tan(3 * Math.PI / 180)) + 3.3, low = r.h < 17, cr = cl(-lat * 0.05 - vl * 0.6, -20, 20) * Math.PI / 180;
    return { thr: r.h < 9 || S.wheels ? 0 : cl(0.27 + (71 - S.V) * 0.06, 0, 1), flaps: 2, gear: true, brake: !!S.wheels && S.t > 1, roll: S.wheels ? 0 : cl((cr - r.bank) * 3, -0.6, 0.6), yaw: S.wheels ? steer() : r.h < 5 ? cl(adiff(hdg, r.hdg) * 0.12) : 0,
      pitch: S.wheels ? 0 : low ? cl((-Math.max(0.8, r.h * 0.2) - S.v[1]) * 0.5, -0.2, 1) : cl((path - S.p[1]) * 0.03 + (-0.0524 * Math.hypot(S.v[0], S.v[2]) - S.v[1]) * 0.25, -0.5, 0.5) };
  };
  // ---------------- discovery flights: a trip has places to find instead of steps. Each place: its id, where it is, how high its mark
  // stands above the ground, and how near counts as found. They can be found in any order, except that
  // one with 'after' waits for that place (the jetty lies beside the lake: it is for the way back); the mark shows the first one still to find
  PLANES.trainer.trips = [
    { id: 'castle', start: 'air', from: [-1500, 0], near: 500, wx: 'few', tod: 'midday', link: ['nav', 1], trip: [
      { id: 'lake', p: LAKE.c, h: 15 }, { id: 'castle', p: CASTLE.c, h: 40 }, { id: 'bridge', p: scenery().river[24], h: 22 }, { id: 'jetty', p: [LANE.T[0] + LANE.right[0] * JETTY.at[1], LANE.T[2] + LANE.right[2] * JETTY.at[1]], h: 15, after: 1 }, { id: 'home', p: [300, 0], h: 25 }] },
  ];
  PLANES.helicopter.trips = [
    { id: 'windmill', start: 'air', from: [300, -120], near: 450, wx: 'few', tod: 'midday', link: ['heli', 5], trip: [
      { id: 'hill', p: PADS[2].c, h: 14 }, { id: 'mill', p: MILL.c, h: 32 }, { id: 'village', p: [VILLAGE.c[0] + 12, VILLAGE.c[1] - 24], h: 42 },
      // the pad beside the church counts when one is low over it; after a stop one comes to it from the hill's side
      { id: 'pad', p: PADS[3].c, h: 8, near: 60, low: 45, after: 2, from: [2100, -2700] }] },
  ];
  PLANES.airliner.trips = [
    { id: 'airport', start: 'air', from: [-900, -4300], near: 1000, wx: 'few', tod: 'midday', link: ['atc', 2], trip: [
      { id: 'home', p: [300, 0], h: 25 }, { id: 'lake', p: LAKE.c, h: 15 }, { id: 'hills', p: [4000, 5400], h: 30 }, { id: 'airport', p: [RWYS[2].A[0] + RWYS[2].dir[0] * 1695 + RWYS[2].right[0] * 350, RWYS[2].A[2] + RWYS[2].dir[2] * 1695 + RWYS[2].right[2] * 350], h: 55 }] },
  ];
  // how the flight help keeps clear of the ground on a trip: how far ahead it looks, and how high above that ground it stays, in metres
  PLANES.trainer.clear = [1000, 150]; PLANES.helicopter.clear = [700, 40]; PLANES.airliner.clear = [5000, 350];
  const tripsOf = (Q) => Q.trips || [], CARD_S = 11; // (how long a place's card stays, in seconds)
  const exOf = (id) => P.ex.find((e) => e.id === id) || tripsOf(P).find((e) => e.id === id);
  const exNew = (id) => { const def = exOf(id), X = { id, def, i: 0, done: false, m: {}, hdg: null }; if (def.trip) X.found = []; return X; };
  // the place to find next, or null; and the point its mark stands on
  const nextPlace = (X) => { if (!X || !X.found || X.done) return null; const k = X.def.trip.findIndex((q, j) => !X.found.includes(j)); return k < 0 ? null : k; };
  const placeAt = (X, k) => { const q = X.def.trip[k]; return [q.p[0], surf(q.p[0], q.p[1]) + q.h, q.p[1]]; };
  const farTo = (S, q) => Math.hypot(q.p[0] - S.p[0], q.p[1] - S.p[2]);
  // the card of the place found last, while it shows: its number, or -1
  const cardOf = (X, S) => X && X.card && S.t - X.card.t < CARD_S ? X.card.k : -1;
  // a trip starts in the air, already pointing at its first place; after a stop it goes on from above the place found last, pointing at the next
  function tripStart(S, X) {
    if (P.balloon) { // it lifts off from its own field; after a stop it goes on 200 m above the place found last
      S.trip = true; if (!X.found.length) return S; const [x, z] = X.def.trip[X.found[X.found.length - 1]].p;
      S.p = [x, surf(x, z) + P.cg + 200, z]; S.T = levelT(S.p[1], massOf(S)); S.v = [...(S.wv = windAt(S, 200))]; S.wheels = 0; S.flown = true; S.near = null; return S;
    }
    const k = nextPlace(X); if (k == null) return S; const to = X.def.trip[k].p, last = X.found.length ? X.def.trip[X.found[X.found.length - 1]].p : null, at = X.def.trip[k].from || last || X.def.from;
    const a = Math.atan2(to[0] - at[0], at[1] - to[1]), dir = [Math.sin(a), 0, -Math.cos(a)];
    let up = S.p[1]; for (let d = 0; d <= P.clear[0] * 1.2; d += 100) up = Math.max(up, surf(at[0] + dir[0] * d, at[1] + dir[2] * d) + P.clear[1] + 30);
    const q = qaxis([0, 1, 0], (read(S).hdg * Math.PI / 180) - a); S.p = [at[0], up, at[1]]; S.v = rot(q, S.v); S.q = qmul(q, S.q); S.trip = true; return S;
  }
  // check the current step; returns true when a step was just done
  function exCheck(X, S, C) {
    if (!X || X.done || S.mode !== 'fly') return false;
    const r = read(S);
    if (X.hdg != null) { let d = r.hdg - X.hdg; d = ((d + 540) % 360) - 180; X.m.turned = (X.m.turned || 0) + d * Math.PI / 180; }
    X.hdg = r.hdg;
    if (X.found) {
      if (X.card && S.t - X.card.t < 6) return false; // time to read the last card before the next one comes
      let k = -1; X.def.trip.forEach((q, j) => { const d = farTo(S, q); if (q.land) { if (S.landed && X.found.length === X.def.trip.length - 1) k = j; return; } if (!X.found.includes(j) && (q.after == null || X.found.includes(q.after)) && d < (q.near || X.def.near) && (!q.low || r.h < q.low) && (k < 0 || d < farTo(S, X.def.trip[k]))) k = j; }); if (k < 0) return false;
      X.found.push(k); X.card = { k, t: S.t }; X.i = X.found.length; X.done = X.i >= X.def.trip.length; return true;
    }
    if (!X.def.steps[X.i](S, C, r, X.m)) return false;
    X.i++; X.m.turned = 0; if (X.i >= X.def.steps.length) X.done = true;
    return true;
  }
  // ---------------- "Show me": a pilot that flies each exercise through the same controls as the user. fly() moves the
  // controls C towards what pilot() wants, no faster than the keys do, so one can follow what the hands are doing.
  const pilot = (S, X) => (X.found && !P.balloon ? (P.rotor ? tripHeli : P.fbw ? tripJet : tripPilot)(S, X) : P.pilot(S, X));
  const wayTo = (S, r, q) => adiff(Math.atan2(q[0] - S.p[0], S.p[2] - q[1]) * 180 / Math.PI, r.hdg);
  // the airliner's: 900 m up, wide turns, and a wide circle at the end
  function tripJet(S, X) {
    const r = read(S), cl = (v, a = -1, b = 1) => clamp(v, a, b), k = nextPlace(X), b = k == null ? 0.3 : cl(wayTo(S, r, X.def.trip[k].p) * 0.03, -0.43, 0.43);
    return { thr: cl(0.24 + (210 - r.kt) * 0.03, 0, 1), flaps: 0, gear: false, pitch: cl((cl((900 - S.p[1]) * 0.06, -5, 6) - S.v[1]) * 0.12, -0.5, 0.5), roll: cl((b - r.bank) * 3, -0.7, 0.7) };
  }
  // the helicopter's: over the hills to each place; to the pad at the end as in its own exercise, and there it stands still in the air
  function tripHeli(S, X) {
    const r = read(S), m = X.p || (X.p = {}), cl = (v, a = -1, b = 1) => clamp(v, a, b), k = nextPlace(X); if (k == null) return { thr: 0.5 };
    const q = X.def.trip[k]; if (q.low) return P.pilot(S, { id: 'village', i: 0, done: false, p: m.pad || (m.pad = { go: true }) });
    let up = -1e9; const f = rot(S.q, [1, 0, 0]); for (let i = 0; i < 9; i++) up = Math.max(up, surf(S.p[0] + f[0] * i * 100, S.p[2] + f[2] * i * 100)); const e = up + 110 - S.p[1], w = wayTo(S, r, q.p);
    return { thr: Math.abs(e) < 12 ? 0.5 : 0.5 + Math.sign(e) * cl(0.06 + Math.abs(e) * 0.004, 0, 0.35), pitch: Math.abs(r.kt - 68) < 4 ? 0 : cl((r.kt - 68) * 0.03, -0.5, 0.5), roll: cl(w * 0.03, -0.6, 0.6), yaw: 0 };
  }
  // the trainer's: towards the next place, well above the highest ground on the way there, and round in a gentle circle at the end
  function tripPilot(S, X) {
    const r = read(S), m = X.p || (X.p = { e: 0 }), cl = (v, a = -1, b = 1) => clamp(v, a, b), k = nextPlace(X), q = k == null ? null : X.def.trip[k].p, d = q ? Math.hypot(q[0] - S.p[0], q[1] - S.p[2]) : 1;
    let up = surf(S.p[0], S.p[2]); const f = q ? [(q[0] - S.p[0]) / d, (q[1] - S.p[2]) / d] : [Math.sin(r.hdg * Math.PI / 180), -Math.cos(r.hdg * Math.PI / 180)]; for (let i = 1; i < 10; i++) up = Math.max(up, surf(S.p[0] + f[0] * i * 120, S.p[2] + f[1] * i * 120));
    const vs = cl((Math.max(300, up + 180) - S.p[1]) * 0.08, -3, 3), dt = m.t == null ? 0 : Math.min(0.2, Math.max(0, S.t - m.t)); m.t = S.t; m.e = cl(m.e + (vs - r.vs) * 0.05 * dt, -0.5, 0.5);
    const b = q ? cl(adiff(Math.atan2(q[0] - S.p[0], S.p[2] - q[1]) * 180 / Math.PI, r.hdg) * 0.025, -0.4, 0.4) : 0.25;
    return { thr: cl(0.7 + (vs > 0.5 ? 0.3 : 0) + (46 - S.V) * 0.03, 0, 1), flaps: 0, roll: cl((b - r.bank) * 2.5), pitch: cl((vs - r.vs) * 0.08 + m.e) };
  }
  PLANES.trainer.pilot = function (S, X) {
    const r = read(S), m = X.p || (X.p = {}), i = X.i, id = X.id, cl = (v, a = -1, b = 1) => clamp(v, a, b), T3 = Math.tan(3 * Math.PI / 180);
    const trim = () => { const a = trimAlpha(Math.max(S.V, 20), S.fl, S.p[1]) / Math.max(0.3, Math.cos(r.bank)); return (a - P.a0) / (a > P.a0 ? P.eUp : P.eDown); };
    // hold a vertical speed, or an airspeed; bank; fly a heading or a track; and keep to the line of runway 09
    const vs = (v, k = 0.2) => cl(trim() + k * (v - r.vs)), alt = (h) => vs(cl((h - S.p[1]) * 0.08, -3, 3)), 
      // gliding, the nose sets the speed: the sink that keeps it is learnt on the way
      spd = (k) => { const e = r.kt - k, d = m.ts == null ? 0 : Math.min(0.2, S.t - m.ts); m.ts = S.t; m.si = clamp((m.si == null ? -3.6 : m.si) + e * 0.012 * d, -8, -2); return vs(m.si + cl(e * 0.22, -3, 3)); };
    const bank = (b) => cl((b - r.bank) * 2.5), head = (h, now = r.hdg, mx = 0.4) => bank(cl(adiff(h, now) * 0.025, -mx, mx)), line = (mx = 0.35) => head(90 - cl(S.p[2] * 0.12, -25, 25), r.trk, mx);
    const steer = () => cl(adiff(90 - cl(S.p[2] * 0.5, -8, 8), r.hdg) * 0.05 + S.w[1] * 1.2, -0.6, 0.6);
    // the flare and the roll-out: the descent dies away with the height, the nose stays up, then brakes
    const flare = () => r.ground ? { thr: 0, flaps: 2, brake: r.kt < 50, pitch: 0.25, roll: bank(0), yaw: steer() }
      : { thr: 0, flaps: 2, roll: bank(0), yaw: r.h < 2.5 ? cl(adiff(90, r.hdg) * 0.1, -0.6, 0.6) : 0, pitch: vs(-Math.max(0.35, r.h * (id === 'glide' ? 0.36 : 0.3)), 0.28) };
    // down the 3° path to the aiming point at about 65 kt, the throttle for the speed and the nose for the path
    const down = () => { if (m.fl || r.h < 6) { m.fl = true; return flare(); }
      const path = (40 - S.p[0]) * T3; return { thr: cl(0.42 + (65 - r.kt) * 0.04 + (path - r.h) * 0.01, 0, 1), flaps: 2, roll: line(), pitch: vs(-r.gs * KT * T3 + cl((path - r.h) * 0.08, -2, 2)) }; };
    if (X.done) { // shown: stopped on the ground, or a gentle circle in the air until the user takes over
      if (r.ground || m.fl) return flare();
      return id === 'glide' ? { thr: 0, roll: bank(0), pitch: spd(65) } : { thr: 0.75, flaps: 0, roll: bank(0.25), pitch: alt(Math.max(300, S.p[1])) }; }
    switch (id) {
      case 'takeoff': return r.ground ? { thr: 1, pitch: r.kt > 55 ? 0.4 : 0, roll: bank(0), yaw: steer() } : { thr: 1, roll: r.h > 15 ? line(0.2) : bank(0), pitch: vs(3) };
      case 'pitch': return { thr: 0.65, roll: bank(0), pitch: i === 0 ? vs(3.5) : i === 1 ? vs(-4.5) : alt(300) };
      case 'turn': return { thr: 0.75, roll: bank(i < 2 ? 0.52 : 0), pitch: alt(300) };
      case 'rudder': return { thr: 0.75, pitch: alt(300), ...(i === 0 ? { roll: r.bank < 0.4 ? 0.5 : bank(0.45) } : i === 1 ? { roll: -0.4, yaw: -0.4 } : { roll: bank(0), yaw: cl(S.be * 6) }) };
      case 'stall': return i === 0 ? { thr: 0, roll: bank(0), pitch: alt(300) } : i === 1 ? { thr: 0, roll: bank(0), pitch: cl((m.up = (m.up || 0.3) + 0.004), 0, 0.9) } : { thr: 1, roll: bank(0), pitch: r.kt < 58 ? -0.35 : vs(2.5) };
      case 'flaps': return i === 0 ? { thr: 0, flaps: 0, roll: bank(0), pitch: alt(300) } : i === 1 || !m.cl && r.kt < 64 ? { thr: 1, flaps: 2, roll: bank(0), pitch: r.kt < 56 ? -0.3 : vs(0.5) } : (m.cl = true, { thr: 0, flaps: 2, roll: bank(0), pitch: vs(0) });
      case 'landing': return down();
      case 'mist': return S.p[0] < -3000 && Math.abs(S.p[2]) > 40 ? { thr: cl(0.5 + (66 - r.kt) * 0.04, 0, 1), flaps: 2, roll: line(), pitch: vs(cl(((40 - S.p[0]) * T3 - r.h) * 0.08, -2.5, 0.5)) } : down();
      case 'xwind': return r.ground ? { thr: 1, pitch: r.kt > 57 ? 0.45 : 0, roll: bank(0), yaw: steer() } : r.h < 30 ? { thr: 1, roll: bank(0), pitch: vs(3) } : { thr: 0.75, roll: head(90, r.trk, 0.25), pitch: alt(Math.max(90, ground(S.p[0], S.p[2]) + 70)) };
      case 'wind': return { thr: 0.72, roll: head(i === 0 ? 90 : 270, r.hdg, 0.45), pitch: alt(300) };
      case 'glide': {
        // to the field on its runway's line; while too high, a full circle, its bank chosen to lose what is too much;
        // then the flaps make the last of the glide steeper
        if (m.fl || r.h < 11) { m.fl = true; return flare(); }
        // (a headwind w shortens the glide over the ground, and carries the circles back from the field)
        m.w = (m.w == null ? (S.wv || [0])[0] : m.w) * 0.99 + (S.wv || [0])[0] * 0.01;
        const w = Math.max(0, -m.w), G1 = 7.4 * (33.5 - w) / 33.5, D = 200 - S.p[0], over = r.h - D / G1, T = over / (3.9 + w / G1); if (i === 0 && !m.go) return { thr: 0, roll: bank(0), pitch: spd(65) }; m.go = true;
        if (m.circ) { m.tn += adiff(r.hdg, m.h0); m.h0 = r.hdg; if (m.tn < 335) return { thr: 0, flaps: 0, roll: bank(m.b), pitch: spd(65) }; m.circ = false; m.wait = S.t + 4; }
        if (T > 27 && S.t > (m.wait || 0)) { const n = Math.max(1, Math.round(T / 44)); m.b = clamp(Math.atan(33.5 * 2 * Math.PI * n / (9.81 * T)), 0.4, 0.72); m.circ = true; m.tn = 0; m.h0 = r.hdg; }
        if (over > 25) m.f = 2; else if (over > 0 && !m.f) m.f = 1; else if (over < -25) m.f = 0;
        return { thr: 0, flaps: r.h < 30 ? 2 : m.f || 0, roll: line(0.45), pitch: spd(65) }; }
    }
    return {};
  };
  // ---- the glider's exercises: the best glide speed, in air made still for it; a thermal; and landing with the airbrakes
  PLANES.glider.ex = [
    { id: 'best', start: 'high', wx: 'few', still: true, link: ['glider', 2], steps: [
      (S, C, r) => r.kt > 75,
      (S, C, r, m) => { const ok = held(m, 'bg', r.kt > 46 && r.kt < 55 && Math.abs(r.vs) < 1.6, S.t, 5); if (ok) { m.h0 = S.p[1] + S.V * S.V / 2 / G; m.d = 0; m.t = S.t; } return ok; },
      // how far it glides through the air, and the height that takes (with the height its change of speed is worth)
      (S, C, r, m) => { m.d += S.V * (S.t - m.t); m.t = S.t; const h = m.h0 - S.p[1] - S.V * S.V / 2 / G; if (m.d < 800 || h < 1) return false; m.ratio = m.d / h; return true; }] },
    { id: 'soar', start: 'high', wx: 'few', tod: 'midday', link: ['glider', 4], steps: [
      (S, C, r, m) => { const ok = held(m, 'in', S.up > 1, S.t, 1); if (ok) m.h0 = S.p[1]; return ok; },
      (S, C, r, m) => Math.abs(m.turned || 0) > 2 * Math.PI,
      (S, C, r, m) => { m.h1 = S.p[1]; m.lo = Math.min(m.lo == null ? m.h0 : m.lo, S.p[1]); return S.p[1] > m.lo + 150; }] },
    { id: 'brakes', start: 'final', link: ['phases', 6], steps: [
      (S, C, r) => S.fl > 0.8 && r.h < 100 && r.kt > 45 && r.kt < 65,
      (S, C, r) => r.h < 4 && r.vs > -1.6,
      (S, C, r) => r.ground && r.gs < 2 && onRunway(S)] },
  ];
  PLANES.glider.pilot = function (S, X) {
    const r = read(S), m = X.p || (X.p = {}), i = X.i, cl = (v, a = -1, b = 1) => clamp(v, a, b);
    const bank = (b) => cl((b - r.bank) * 2.5);
    // the nose sets the speed (in knots): the trim for it, and a correction
    const spd = (k) => { const V = k * KT, a = trimAlpha(V, S.fl, S.p[1]); return cl((a - P.a0) / (a > P.a0 ? P.eUp : P.eDown) + cl((S.V - V) * 0.05, -0.25, 0.25) - S.w[2] * 0.8 + (1 / Math.cos(r.bank) - 1) * 0.5, -0.6, 0.6); };
    // round the middle of the nearest thermal, a little to its left, and a tighter turn when it drifts away
    const circle = () => {
      const L = thermals(S.p[0], S.p[2], 2500), d0 = (c) => Math.hypot(c.x - (m.g ? m.g.x : S.p[0]), c.z - (m.g ? m.g.z : S.p[2])); if (!L.length) return { roll: bank(0.3), pitch: spd(50) };
      const g = m.g = L.sort((a, b) => d0(a) - d0(b))[0], dx = S.p[0] - g.x, dz = S.p[2] - g.z, d = Math.hypot(dx, dz), wv = S.wv || [0, 0, 0], trk = Math.atan2(S.v[2] - wv[2], S.v[0] - wv[0]), want = Math.atan2(dz, dx) + Math.PI / 2 + cl((d - 85) / 90, -1.35, 1.35);
      const e = Math.atan2(Math.sin(want - trk), Math.cos(want - trk)); return { roll: bank(d < 260 ? cl(0.62 + e * 0.6, 0.2, 0.75) : cl(e * 1.2, -0.5, 0.5)), pitch: spd(51) };
    };
    // down to the runway: the airbrakes hold the path, the nose the speed; a little brake left in for the round-out
    const land = () => {
      const h = S.p[1] - P.cg, path = Math.max(0, 150 - S.p[0]) * 0.062, low = h < 7;
      if (S.wheels) { m.dn = true; return { flaps: 2, brake: S.V < 18, roll: 0, yaw: S.V > 2 ? cl((90 - r.hdg) * 0.08 - S.p[2] * 0.06) : 0, pitch: cl((-0.35 - 0.16 * Math.max(0, h) - S.v[1]) * 0.4, -0.2, 0.9) }; }
      return { flaps: low ? 1 : h > path + 6 ? 2 : h > path - 6 ? 1 : 0, roll: cl((cl(-(S.p[2] + S.v[2] * 6) * 0.012, -0.2, 0.2) - r.bank) * 2), pitch: low ? cl((-0.35 - 0.16 * Math.max(0, h) - S.v[1]) * 0.4, -0.2, 0.9) : cl((S.V - 28) * 0.05 - S.w[2] * 0.8, -0.4, 0.4) };
    };
    if (X.id === 'brakes') return land();
    if (X.id === 'soar') return circle();
    // faster and slower again a little at a time: the nose is held where that speed needs it, and a little up or down for the rest
    const k = i === 0 && !X.done ? 82 : 50, dt = m.t == null ? 0 : Math.min(0.2, S.t - m.t); m.t = S.t; m.k = (m.k || 50) + clamp(k - (m.k || 50), -2 * dt, 3 * dt);
    const V = m.k * KT, a = trimAlpha(V, S.fl, S.p[1]), q = coef(a, S.fl), th = a - q.cd / q.cl + cl((r.kt - m.k) * 0.012, -0.12, 0.12);
    return { roll: bank(X.done ? 0.3 : 0), pitch: cl((a - P.a0) / (a > P.a0 ? P.eUp : P.eDown) + (th - r.pitch) * 2.5 - S.w[2] * 1.2 + (1 / Math.cos(r.bank) - 1) * 0.5, -0.6, 0.6) };
  };
  function fly(S, X, C, dt) {
    const go = (v, to, k) => v + clamp(to - v, -k * dt, k * dt), W = S.t < 1.5 ? { thr: S.lever != null ? S.lever : S.thr, pitch: S.wheels ? 0 : pilot(S, X).pitch, flaps: C.flaps } : pilot(S, X);
    C.pitch = go(C.pitch || 0, W.pitch || 0, 2.5); C.roll = go(C.roll || 0, W.roll || 0, 4); C.yaw = go(C.yaw || 0, W.yaw || 0, 3);
    C.thr = go(C.thr || 0, W.thr || 0, 0.7); if (W.flaps != null) C.flaps = W.flaps; if (W.gear != null) C.gear = W.gear; C.brake = !!W.brake; if (P.quad) C.home = !!W.home; if (P.balloon) { C.burn = !!W.burn; C.vent = !!W.vent; } return C;
  }
  // ---- the floatplane's exercises: over the hump and off the water, landing on the lake, and a circuit that joins the two
  const laneOf = (S) => { const x = S.p[0] - LANE.T[0], z = S.p[2] - LANE.T[2]; return [x * LANE.dir[0] + z * LANE.dir[2], x * LANE.right[0] + z * LANE.right[2]]; };
  const downOnLake = (S, C, r) => r.ground && r.gs < 5 && (S.touch || 0) > 0 && onLake(S.p[0], S.p[2]);
  PLANES.floatplane.ex = [
    { id: 'hump', start: 'lake', link: ['seaplane', 2], steps: [
      (S, C, r) => r.ground && C.thr > 0.9 && !!S.hy && S.hy.U > 13.5,
      (S, C, r) => !r.ground && r.h > 4,
      (S) => S.p[1] > 100] },
    { id: 'splash', start: 'final', link: ['seaplane', 3], steps: [
      (S, C, r) => S.p[1] < 60 && r.kt > 55 && r.kt < 75 && Math.abs(laneOf(S)[1]) < 120,
      (S, C, r) => r.h < 4 && r.vs > -1.6 && onLake(S.p[0], S.p[2]),
      downOnLake] },
    { id: 'circuit', start: 'lake', link: ['seaplane', 4], steps: [
      (S) => S.p[1] > 200,
      (S, C, r) => Math.abs(adiff(LANE.hdg + 180, r.hdg)) < 35 && laneOf(S)[0] < 0,
      downOnLake] },
  ];
  PLANES.floatplane.pilot = function (S, X) {
    const r = read(S), m = X.p || (X.p = {}), id = X.id, cl = (v, a = -1, b = 1) => clamp(v, a, b), [u, lat] = laneOf(S);
    const trim = () => { const a = trimAlpha(Math.max(S.V, 26), S.fl, S.p[1]) / Math.max(0.3, Math.cos(r.bank)); return (a - P.a0) / (a > P.a0 ? P.eUp : P.eDown); };
    const bank = (b) => cl((b - r.bank) * 2.5), vs = (v) => cl(trim() + 0.2 * (v - r.vs) - S.w[2] * 0.4), alt = (h) => vs(cl((h - S.p[1]) * 0.08, -3, 3.5)), head = (h, mx = 0.45) => bank(cl(adiff(h, r.trk) * 0.025, -mx, mx));
    const keep = (kt) => cl(0.5 + (kt - r.kt) * 0.05, 0, 1);
    // off the water: the nose up while it pushes through, down a little to skim, and up again to lift off
    const off = () => r.ground ? { thr: 1, flaps: 1, pitch: S.V < 10 ? 0.7 : S.V < 25 ? 0 : 0.35, roll: bank(0), yaw: cl(adiff(LANE.hdg, r.hdg) * 0.05 + S.w[1] * 1.2, -0.6, 0.6) }
      : { thr: 1, flaps: r.h > 60 ? 0 : 1, roll: r.h > 15 ? head(LANE.hdg, 0.2) : bank(0), pitch: vs(r.kt < 62 ? 2 : 4.5) };
    // down to the lake: the throttle for the speed, the nose for the path; near the water the descent dies away
    const down = () => { m.dn = true; const low = r.h < 11, vl = S.v[0] * LANE.right[0] + S.v[2] * LANE.right[2], want = low ? -0.4 - 0.13 * Math.max(0, r.h - 1.4) : cl(-0.055 * Math.hypot(S.v[0], S.v[2]) + ((180 - u) * 0.055 - S.p[1]) * 0.12, -4, 1);
      return { flaps: 2, thr: S.wheels ? 0 : low ? 0.12 : cl(0.4 + (29.5 + cl((r.h - 11) / 40, 0, 1) * 3 - S.V) * 0.08, 0, 1), pitch: S.wheels ? 0.15 : cl((want - S.v[1]) * 0.35 - S.w[2] * 0.8 + 0.1, -0.6, 1), roll: cl((cl(-(lat + vl * 6) * 0.01, -0.3, 0.3) - r.bank) * 2) }; };
    if (id === 'splash') return down();
    if (id === 'hump') return X.done ? { thr: S.p[1] < 240 ? 1 : 0.72, flaps: 0, roll: bank(0.25), pitch: alt(260) } : off();
    // the circuit: out over the shore, right round to fly back past the lake, right round again and down
    if (!m.leg) m.leg = 1;
    if (m.leg === 1) { if (!r.ground && S.p[1] > 205) m.leg = 2; return off(); }
    if (m.leg === 2) { if (u < -1500) m.leg = 3; const back = LANE.hdg + 180; return { thr: keep(85), flaps: 0, roll: Math.abs(adiff(back, r.trk)) > 60 ? bank(0.45) : head(back + cl((lat - 900) * 0.05, -20, 20)), pitch: alt(230) }; }
    if (m.leg === 3) { if (Math.abs(adiff(LANE.hdg, r.trk)) < 25) m.leg = 4; return { thr: keep(72), flaps: 1, roll: bank(0.42), pitch: alt(160) }; }
    return down();
  };
  // ---- the helicopter's exercises: hovering, a flight to the village's pad, and landing after the engines have stopped
  PLANES.helicopter.ex = [
    { id: 'hover', start: 'pad', link: ['heli', 3], steps: [
      (S, C, r, m) => held(m, 'h', !r.ground && r.h - P.cg > 1.2 && r.h - P.cg < 10 && r.gs < 3 && Math.abs(r.vs) < 0.6, S.t, 3),
      (S, C, r, m) => Math.abs(m.turned || 0) > 1.95 * Math.PI && r.h < 20,
      (S, C, r) => r.ground && r.gs < 1 && !!S.landed && padWay(S, 'home').d < PAD_R] },
    { id: 'village', start: 'pad', to: 'village', link: ['heli', 5], steps: [
      (S, C, r, m) => held(m, 'v', !r.ground && r.kt > 60, S.t, 3),
      (S, C, r) => !r.ground && padWay(S, 'village').d < 200 && r.gs < 30,
      (S, C, r) => r.ground && r.gs < 1 && padWay(S, 'village').d < PAD_R] },
    { id: 'auto', start: 'high', link: ['heli', 6], steps: [
      (S, C, r, m) => held(m, 'd', !!S.off && C.thr < 0.12 && S.rr > 0.9, S.t, 1.5),
      (S, C, r, m) => held(m, 'v', r.kt > 50 && r.kt < 75, S.t, 4),
      (S, C, r) => r.h < 32 && r.kt < 42,
      (S, C, r) => r.ground && r.gs < 2] },
  ];
  // (its stick asks the hover help, as the user's does; the lever's middle holds the height)
  PLANES.helicopter.pilot = function (S, X) {
    const r = read(S), m = X.p || (X.p = {}), i = X.i, cl = (v, a = -1, b = 1) => clamp(v, a, b), h = r.h - P.cg;
    const lift = (want) => { const e = want - h; return Math.abs(e) < 0.6 ? 0.5 : 0.5 + Math.sign(e) * cl(0.08 + Math.abs(e) * 0.03, 0, 0.4); };
    if (X.id === 'hover') {
      if (X.done || i === 2) return { thr: r.ground ? 0 : 0.28 };
      return { thr: i === 1 ? 0.5 : r.ground || h < 2.6 ? 0.68 : 0.5, yaw: i === 1 ? 0.75 : 0 };
    }
    if (X.id === 'auto') {
      if (r.ground) return { thr: 0, brake: true }; if (S.off && h < 8) m.pull = true; const p = r.pitch * 180 / Math.PI;
      return { thr: !S.off ? 0.5 : m.pull ? 0.8 : 0, pitch: h < 30 ? (!m.pull && Math.max(r.kt, r.gs) > 35 ? 0.8 : m.pull && p > 3 ? -0.2 : 0) : S.off && Math.abs(r.kt - 62) > 3 ? cl((r.kt - 62) * 0.03, -0.5, 0.5) : 0 };
    }
    // to the village: up, the nose round to it, forward; then slower and lower together, and down on the pad
    const A = PADS.find((q) => q.id === 'village'), w = padWay(S, 'village'), f = rot(S.q, [1, 0, 0]), l = Math.hypot(f[0], f[2]), fx = f[0] / l, fz = f[2] / l, dx = A.c[0] - S.p[0], dz = A.c[1] - S.p[2];
    if (X.done || r.ground && m.go) return { thr: 0, brake: true };
    if (!m.go) { if (h > 25) m.go = true; return { thr: 0.8, yaw: h > 6 ? cl(w.turn * 0.03, -0.8, 0.8) : 0 }; }
    const vf = S.v[0] * fx + S.v[2] * fz, vr = -S.v[0] * fz + S.v[2] * fx, df = dx * fx + dz * fz, dr = -dx * fz + dz * fx, near = w.d < 60;
    if (w.d < 3.5 && r.gs < 3) m.dn = true; if (m.dn) return { thr: 0.26, pitch: Math.abs(df) > 1 ? cl(-df * 0.05, -0.15, 0.15) : 0, roll: Math.abs(dr) > 1 ? cl(dr * 0.05, -0.15, 0.15) : 0 };
    // the height to keep: clear of the hills ahead, and lower as the pad comes near
    let up = padTop(A) + cl(w.d * 0.13 + 6, 8, 90); if (w.d > 500) for (let k = 0; k < 8; k++) up = Math.max(up, ground(S.p[0] + fx * k * 100, S.p[2] + fz * k * 100) + 55);
    const e = up + P.cg - S.p[1], thr = Math.abs(e) < 1.5 ? 0.5 : 0.5 + Math.sign(e) * cl(0.08 + Math.abs(e) * 0.012, 0, 0.3), aim = near ? 0 : cl(w.turn * 0.04, -0.8, 0.8);
    const vt = near ? cl(df * 0.18, -3, 9) : Math.min(36, Math.sqrt(1.5 * Math.max(0, w.d - 25)) + 4), dv = (vt > 35.9 ? r.kt * KT : vf) - vt, fast = vf > 14; // (on the way the speed through the air counts, near the pad the speed over the ground)
    return { thr, yaw: fast ? 0 : aim, pitch: Math.abs(w.turn) > 40 && !near ? 0 : vt > 35.9 && Math.abs(dv) < 2 ? 0 : cl(dv * 0.14, -0.6, 0.6), roll: fast ? cl(w.turn * 0.03, -0.6, 0.6) : near ? cl((cl(dr * 0.18, -3, 3) - vr) * 0.2, -0.4, 0.4) : 0 };
  };
  // ---- the drone's exercises: holding its place in the wind, a look at the power line's mast from two sides, and coming home in time.
  // spots: for each step the place to be, as metres east and south of the mat and above it, with the direction to look in; or null
  const spotOf = (X, i = X ? X.i : 0) => { const q = X && !X.done && X.def.spots && X.def.spots[i]; return q && P.balloon ? { p: q, r: 110 } : q ? { p: [MEADOW.c[0] + q[0], meadowH(...MEADOW.c) + q[1], MEADOW.c[1] + q[2]], r: 2.5 } : null; };
  const offMat = (S) => Math.hypot(S.p[0] - MEADOW.c[0], S.p[2] - MEADOW.c[1]), onMat = (S, r) => r.ground && r.gs < 0.5 && !!S.landed && offMat(S) < MEADOW.R;
  // at a spot, nearly still, with the camera on the mast's top
  const looks = (S, r, X) => { const q = spotOf(X), A = MEADOW.masts[3]; return !!q && len(sub(S.p, q.p)) < q.r && len(S.v) < 1.2 && Math.abs(adiff(Math.atan2(A[0] - S.p[0], S.p[2] - A[1]) * 180 / Math.PI, r.hdg)) < 25; };
  const LOOKS = [[-8, 18, -79], [8, 18, -79], null];
  PLANES.drone.ex = [
    { id: 'hold', start: 'pad', wind: { from: 260, kt: 10, gust: 5 }, link: ['drone', 2], steps: [
      (S, C, r, m) => held(m, 'h', !r.ground && r.h - P.cg > 1.8 && r.h - P.cg < 7 && offMat(S) < 5 && len(S.v) < 0.8, S.t, 4),
      (S, C, r, m) => Math.abs(m.turned || 0) > 1.95 * Math.PI && offMat(S) < 12,
      (S, C, r) => onMat(S, r)] },
    { id: 'mast', start: 'pad', spots: LOOKS, link: ['autonomy', 6], steps: [
      (S, C, r, m) => held(m, 'a', looks(S, r, { def: { spots: LOOKS }, i: 0 }), S.t, 2),
      (S, C, r, m) => held(m, 'b', looks(S, r, { def: { spots: LOOKS }, i: 1 }), S.t, 2),
      (S, C, r) => onMat(S, r)] },
    { id: 'home', start: 'low', wind: { from: 0, kt: 12, gust: 4 }, link: ['autonomy', 5], steps: [
      (S) => offMat(S) > 200,
      (S) => !!S.rth,
      (S, C, r) => onMat(S, r)] },
  ];
  PLANES.drone.pilot = function (S, X) {
    const r = read(S), i = X.i, h = r.h - P.cg, mat = [MEADOW.c[0], S.p[1], MEADOW.c[1]], cl = (v, a) => clamp(v, -a, a);
    const f = rot(S.q, [1, 0, 0]), l = Math.hypot(f[0], f[2]), fx = f[0] / l, fz = f[2] / l;
    const lift = (e, most = 1) => Math.abs(e) < 0.25 ? 0.5 : 0.5 + 0.5 * Math.sign(e) * (0.12 + 0.88 * clamp(Math.abs(e) * 0.3, 0.06, most));
    // over the ground to a place (no faster than v), and up or down to its height, with the nose towards a heading; close by, the hands let go
    const to = (q, v, hdg) => { const dx = q[0] - S.p[0], dz = q[2] - S.p[2], d = Math.hypot(dx, dz), s = d < 0.8 ? 0 : Math.max(0.09, Math.min(v, d * 0.4) / P.go.V) / d, ex = dx * s, ez = dz * s, turn = hdg == null ? 0 : adiff(hdg, r.hdg);
      return { thr: lift(q[1] - S.p[1]), pitch: -cl(ex * fx + ez * fz, 1), roll: cl(-ex * fz + ez * fx, 1), yaw: Math.abs(turn) < 3 ? 0 : cl(turn * 0.03, 0.7) }; };
    if (X.done) return { thr: X.id === 'hold' ? 0.2 : 0.5 }; // (down on the mat: the lever stays where it is)
    if (X.id === 'hold') return i === 0 ? { thr: h < 2.6 ? 0.72 : 0.5 } : i === 1 ? { thr: 0.5, yaw: 0.8 } : { thr: 0.2 };
    if (X.id === 'mast') { if (i === 2) return { thr: 0.5, home: !S.rth && !S.wheels }; const q = spotOf(X), A = MEADOW.masts[3]; if (i === 0 && h < 12) return { thr: 0.85 }; return to(q.p, 7, Math.atan2(A[0] - S.p[0], S.p[2] - A[1]) * 180 / Math.PI); }
    return i === 0 ? { thr: S.t < 4 ? 0.7 : 0.5, pitch: S.t < 2 ? 0 : -0.75 } : { thr: 0.5, home: i === 1 && len(S.v) < 3 };
  };
  // ---- the balloon's exercises: up and level, finding the wind that goes the right way, and a gentle landing; and its trip
  const agl = (S) => S.p[1] - P.cg - grass(S.p[0], S.p[2]), course = (v) => Math.atan2(v[0], -v[2]) * 180 / Math.PI, toward = (S, x, z) => Math.atan2(x - S.p[0], S.p[2] - z) * 180 / Math.PI;
  const RING = [-160, 345, 4090], AIR_RING = [RING, RING, RING], atRing = (S) => Math.hypot(S.p[0] - RING[0], S.p[2] - RING[2]);
  PLANES.balloon.ex = [
    { id: 'float', start: 'pad', link: ['balloon', 4], steps: [
      (S) => agl(S) > 10,
      (S, C, r, m) => { const ok = held(m, 'f', agl(S) > 80 && agl(S) < 120 && Math.abs(S.v[1]) < 0.4, S.t, 2); if (ok) m.y = S.p[1]; return ok; },
      (S, C, r, m) => { if (Math.abs(S.p[1] - m.y) > 25) m.y = S.p[1]; return held(m, 'g', Math.abs(S.p[1] - m.y) < 15 && Math.abs(S.v[1]) < 1, S.t, 30); }] },
    { id: 'layers', start: 'air', look: 75, spots: AIR_RING, link: ['balloon', 5], steps: [
      (S) => Math.abs(adiff(toward(S, RING[0], RING[2]), course(S.v))) < 15,
      (S, C, r, m) => held(m, 'l', Math.abs(adiff(toward(S, RING[0], RING[2]), course(S.v))) < 25 && Math.abs(S.v[1]) < 1, S.t, 10),
      (S) => atRing(S) < 110] },
    { id: 'touch', start: 'low', link: ['balloon', 4], steps: [
      (S) => agl(S) < 60 && S.v[1] < -0.3 && S.v[1] > -2.6,
      (S) => agl(S) < 12 && S.v[1] > -1.5,
      (S) => S.landed && S.down < 1.5] },
  ];
  // its trip ends with a landing on any field, once the other places are found
  PLANES.balloon.trips = [
    { id: 'morning', start: 'pad', from: PLANES.balloon.at, near: 400, wx: 'few', tod: 'dawn', link: ['balloon', 5], trip: [
      { id: 'castle', p: CASTLE.c, h: 40 }, { id: 'lake', p: LAKE.c, h: 15, near: 430 }, { id: 'farm', p: FARM.c, h: 18 }, { id: 'field', land: true, p: FARM.c, h: 0 }] },
  ];
  PLANES.balloon.clear = [300, 170];
  // the height (above the lake) where the wind goes most nearly towards a bearing
  function layerFor(b, lo = 150, hi = 640) { let y = lo, e = 1e9; for (let h = lo; h <= hi; h += 10) { const d = Math.abs(adiff(layerAt(h).to, b)); if (d < e - 0.01) { e = d; y = h; } } return y; }
  // the hands: twice a second they compare the height it will reach with the one they want, and burn, vent or wait
  PLANES.balloon.pilot = function (S, X) {
    const m = X.p || (X.p = {}), i = X.i, k = nextPlace(X), foot = grass(S.p[0], S.p[2]) + P.cg; if (X.done) return {};
    if (m.t != null && S.t - m.t < 0.5) return m.c; m.t = S.t;
    const to = (y, up = 12, down = 25) => { const h = S.v[1] > 0.1 ? headed(S) : S.p[1]; return h < y - up ? { burn: true } : S.p[1] > y + down ? { vent: true } : {}; };
    const drift = (x, z) => { const far = Math.hypot(x - S.p[0], z - S.p[2]); if (m.y == null || far > 250 && S.t - (m.yt || 0) > 6) { m.y = layerFor(toward(S, x, z)); m.yt = S.t; } let top = foot; for (let q = 0; q < 6; q++) top = Math.max(top, grass(S.p[0] + S.v[0] * q * 12, S.p[2] + S.v[2] * q * 12)); return to(Math.max(m.y, top + 60)); };
    if (X.found) { const q = X.def.trip[k]; if (q.land) return (m.c = { vent: true }); if (m.k !== k) { m.k = k; m.y = null; } return (m.c = drift(...q.p)); }
    if (X.id === 'float') return (m.c = i < 2 ? to((m.h0 == null ? (m.h0 = foot) : m.h0) + 98, 4) : {});
    if (X.id === 'layers') return (m.c = drift(RING[0], RING[2]));
    return (m.c = { vent: true });
  };
  const sim = { layerFor, agl, course, toward, get LAWN() { return LAWN; }, fieldMesh: () => fieldMesh(), calls, PARA_R: () => PARA, nextPlace, placeAt, tripStart, cardOf, get trips() { return tripsOf(P); }, tripLow, crash, exOf, CASTLE, MILL, FARM, BR0, bridge, built, solid, TOWERS, sailMesh, VILLAGE, spotOf, MEADOW, meadowH, inWay, wireH, onPond, fromPilot, meadowMesh, trees, markAt, quadPower, homeCost, ROTORS, LAYER, layerAt, carries, levelT, headed, girth, brush, homes, calm, grass, inRiver, massOf, padWay, RWYS, PADS, padTop, padH, PAD_R, flyByWire, surf, onLake, LANE, JETTY, laneOf, LAKE, wave, between, steady, pilot, fly, woods: (x, z) => woods(x, z), buffet, hear, approach, papiWhite, todLight: (id) => todLight(id), get P() { return P; }, G, KT, STEP, what, windAt, rising, thermals, beep, adiff, get EX() { return P.ex; }, exNew, exCheck, rho, coef, clmax, thrust, vstall, ground, newState, trimAlpha, trimThrottle, step, advance, read, rot, unrot, qaxis };

  // ---------------- drawing (WebGL, browser only)
  // The sun, and the sky's colours: the fog fades far things into the same haze as the sky at the horizon, warmer
  // towards the sun, so the ground and the sky meet without a seam.
  const SUN = norm([0.4, 0.8, 0.3]);
  // ---------------- the time of day: where the sun is (its bearing from north and its height above the horizon, in
  // degrees). Midday is the game's first light, so nothing changes unless the user picks another. At night the
  // "sun" is the moon: a small bright disc, and a dim blue light.
  const TOD = {
    dawn: { az: 84, el: 3.5 }, morning: { az: 112, el: 22 }, midday: { v: SUN }, afternoon: { az: 238, el: 30 },
    dusk: { az: 276, el: 2.8 }, night: { az: 113, el: 17, night: true },
  };
  const TOD_IDS = ['dawn', 'morning', 'midday', 'afternoon', 'dusk', 'night'];
  // Sunlight crosses more air when the sun is low (the air mass, Kasten and Young's formula), and air scatters blue
  // light away more than red (Rayleigh: about 1/λ⁴), so a low sun is orange and dimmer. Everything is given as a
  // factor of the midday colours: sc, the sun's colour (its disc, its glow and its light); zt and ht, the sky
  // overhead and at the horizon (and so the haze); at, the soft light from the sky. tod: x, how much the glow round
  // a low sun grows; y, stars; z, the moon; w, how much the lamps are on (0 by day, 1 at night).
  const TAU = [0.04, 0.09, 0.2];
  const airmass = (el) => { const e = Math.max(el, 0); return 1 / (Math.sin(e * Math.PI / 180) + 0.50572 * Math.pow(e + 6.07995, -1.6364)); };
  const sstep = (a, b, x) => { const k = clamp((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k); };
  function todLight(id) {
    const D = TOD[id] || TOD.midday, rad = Math.PI / 180;
    if (D.night) {
      const e = D.el * rad, a = D.az * rad;
      return { sun: [Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)], sc: [0.5, 0.54, 0.68], zt: [0.11, 0.13, 0.22], ht: [0.17, 0.2, 0.29],
        at: [0.4, 0.45, 0.6], tod: [0, 1, 1, 1], sunK: 0 };
    }
    const sun = D.v || [Math.sin(D.az * rad) * Math.cos(D.el * rad), Math.sin(D.el * rad), -Math.cos(D.az * rad) * Math.cos(D.el * rad)];
    const el = Math.asin(sun[1]) / rad, elRef = Math.asin(SUN[1]) / rad, se = Math.max(Math.sin(el * rad), 0);
    const T = TAU.map((t) => Math.exp(-airmass(el) * t) / Math.exp(-airmass(elRef) * t)), sunK = sstep(-0.02, 0.05, se);
    const b = clamp(0.55 + 0.45 * Math.sqrt(se / SUN[1]), 0, 1.05), low = 1 - sstep(0.02, 0.3, se);
    const mix3 = (u, v, k) => u.map((x, i) => x + (v[i] - x) * k);
    return { sun, sc: T.map((x) => x * sunK), zt: mix3([1, 1, 1], [0.62, 0.72, 0.92], low).map((x) => x * b), ht: mix3([1, 1, 1], [1.08, 0.9, 0.84], low).map((x) => x * b),
      at: mix3([1, 1, 1], [1.5, 1.24, 1.2], low).map((x) => x * b), tod: [3 * low, 0, 0, low * 0.6], sunK };
  }
  // The weather (wx): x, how grey the sky is (0 clear, 1 overcast); y, how strong the sunlight is; z, the fog
  // distance (m); w, rain, which darkens the haze
  // The time of day (sc, zt, ht, tod; see todLight) colours all of it.
  // dt: a fine, still pattern less than one step of colour strong, which hides the bands in a smooth sky
  const DITH = 'float dt(){return (fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5)/255.;}';
  const SKY = DITH + 'uniform vec4 wx,tod;uniform vec3 sc,zt,ht;vec3 haze(vec3 d){float s=max(dot(d,sun),0.);return mix(vec3(.75,.84,.91)*ht+vec3(.2,.05,.09)*min(tod.x,1.)*(1.-s)*(1.-tod.y)+vec3(1.,.93,.78)*sc*.24*(1.+tod.x)*pow(s,8.-5.*min(tod.x,1.)),vec3(.72,.75,.78)*ht,wx.x)*mix(1.,.8,wx.w);}'
    + 'vec3 sky(vec3 d){float h=max(d.y,0.),s=max(dot(d,sun),0.);return mix(haze(d),mix(vec3(.25,.47,.77)*zt,vec3(.64,.68,.72)*ht,wx.x)*mix(1.,.82,wx.w),pow(h,.5))+vec3(1.,.95,.85)*sc*(.18*pow(s,60.)+.6*(1.+tod.z*5.)*pow(s,900.))*(1.-wx.x);}';
  // io and ic are per-tree values when trees are drawn instanced (position and size; tint and stretch); everything
  // else draws with them held at (0, 0, 0, 1) and (1, 1, 1, 1)
  const VS = 'attribute vec3 p,n,co,ci,hp,ha;attribute float ch;attribute vec4 io,ic;uniform mat4 VP,Mo;uniform mat3 Nm;uniform vec4 df;uniform float pa,pb;uniform vec3 eye;uniform vec4 shd,gw;uniform vec2 gr;'
    + 'varying vec3 vn,vco,vci,vw;varying float vk;'
    + 'vec3 rt(vec3 v,vec3 k,float a){return v*cos(a)+cross(k,v)*sin(a)+k*dot(k,v)*(1.-cos(a));}'
    + 'void main(){vec3 q=p,nr=n;float a=ch<.5?0.:ch<1.5?df.x:ch<2.5?df.y:ch<3.5?df.z:ch<4.2?df.w:ch<4.35?gr.x:ch<4.5?gr.y:ch>5.1&&ch<5.3?pa*2.3:pa;'
    + 'if(ch>.5&&ch<5.5){q=hp+rt(p-hp,ha,a);nr=rt(n,ha,a);if(pb>0.&&ch>4.5)q=mix(q,hp,pb);if(gr.x>1.49&&ch>4.2&&ch<4.35)q=hp;}if(ch>5.3&&ch<5.5)q.y-=(q.x-hp.x)*df.x+(q.z-hp.z)*df.y;if(ch>4.6&&ch<4.8)q=p-ha*dot(p-hp,ha)*(1.-df.w);if(ch>11.5&&ch<12.5){float sw=sin(gw.x*1.7+io.x*.21+io.z*.17)*.5+sin(gw.x*2.9+io.x*.5)*.25;q.xz+=gw.yz*(sw+gw.w)*q.y*q.y;vec2 rw=io.xz-df.xy;float rl=length(rw)+.5;q.xz+=rw/rl*df.z*exp(-rl*rl/(220.-df.w))*(1.+.35*sin(gw.x*9.+rl*1.4))*q.y*q.y;}q=vec3(q.x,q.y*ic.a,q.z)*io.w+io.xyz;'
    + 'vec4 w=Mo*vec4(q,1.);if(shd.x>.5){float b=io.y+(ch<.5?hp.y:0.);w.xz-=shd.yw/shd.z*(w.y-b);w.y=b+(shd.x>1.5?.03:.3);}gl_Position=VP*w;vn=Nm*nr;vco=co/255.*ic.rgb;vci=ci/255.*ic.rgb;vw=w.xyz;vk=ch;}';
  // Light from the sun, from the blue sky above and bounced warm off the ground; a little shine on the plane (spec);
  // clouds (kind 8) lit softly, as light scatters inside them; and on the ground (kind 6, grass; 7, the mown runway) a soft pattern of grass and fields, faded out with distance,
  // and only where the device has the precision for it (det).
  const FS = '#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\n'
    + 'varying vec3 vn,vco,vci,vw;varying float vk;uniform vec3 eye,sun,lld;uniform vec4 fixc,ll,cp,fl;uniform vec3 mi;uniform sampler2D cs;uniform float spec,det;' + SKY
    + 'float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}'
    + 'float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1.,0.)),f.x),mix(hs(i+vec2(0.,1.)),hs(i+1.),f.x),f.y);}'
    // the farmland (kind 6, away from the airfields): fields in rows with bent edges, each its own colour, some with
    // furrows, and hedges between them; rough grass high up and on slopes; and the woods' dark floor (wd: see woods())
    + 'float wd(vec2 p){return sin(p.x*.0021+1.7)*sin(p.y*.0024-.6)+.45*sin(p.x*.0053-p.y*.0041)+.25*sin(p.y*.0091+p.x*.0037);}'
    + 'vec3 land(vec3 c,vec3 w,float up,float vd){vec2 a=w.xz-vec2(6800.,-4600.);float m=smoothstep(40.,260.,length(max(abs(w.xz-vec2(390.,0.))-vec2(800.,240.),0.)))*smoothstep(750.,1000.,length(a));vec2 b=w.xz-vec2(7950.,9115.);b=vec2(dot(b,vec2(.76604,-.64279)),dot(b,vec2(.64279,.76604))-300.);m*=smoothstep(40.,320.,length(max(abs(b)-vec2(1650.,520.),0.)));'
    // round the airfields, one meadow with soft patches
    + 'if(m<1.)c=mix(c,mix(vec3(.55,.67,.4),vec3(.68,.71,.46),smoothstep(.3,.75,ns(w.xz*.013)*.7+ns(w.xz*.06)*.3)),.85);if(m<=0.)return c;'
    + 'vec2 g=w.xz+28.*vec2(sin(w.z*.0061+1.),sin(w.x*.0053));g=vec2(.94*g.x+.34*g.y,.94*g.y-.34*g.x);float r=floor(g.y/240.),wx1=210.+150.*hs(vec2(r,3.)),ax=g.x/wx1+hs(vec2(r,9.))*7.;'
    + 'vec2 id=vec2(floor(ax),r),q=vec2(fract(ax)*wx1,g.y-r*240.);float ed=min(min(q.x,wx1-q.x),min(q.y,240.-q.y)),h=hs(id+17.3);'
    + 'vec3 f=h<.28?vec3(.6,.7,.46):h<.52?vec3(.53,.64,.41):h<.7?vec3(.68,.73,.49):h<.87?vec3(.79,.73,.49):vec3(.64,.55,.42);'
    + 'if(h>.52)f*=1.+.07*sin((hs(id+41.7)<.5?q.x:q.y)*1.3)*(1.-smoothstep(200.,700.,vd));'
    + 'float e=1.5+vd*.0022;f=mix(f,vec3(.3,.4,.25),(1.-smoothstep(e,e+3.+vd*.002,ed))*.75*(1.-smoothstep(1500.,4500.,vd)));'
    + 'float nz=ns(w.xz*.009);f=mix(f,mix(vec3(.55,.61,.4),vec3(.65,.61,.43),nz),max(smoothstep(75.,125.,w.y+40.*(nz-.5)),smoothstep(.975,.94,up)));'
    + 'float cn=ns(w.xz*.12)*.6+ns(w.xz*.31+5.)*.4;f=mix(f,mix(vec3(.2,.31,.19),vec3(.42,.52,.3),cn),smoothstep(.76,.84,wd(w.xz)+(cn-.5)*.06)*.94);return mix(c,f,m);}'
    + 'uniform vec3 at;uniform vec2 mc;void main(){vec3 d=vw-eye,c;float al=1.,vd=length(d);d/=vd;'
    + 'if(fixc.a>0.){c=fixc.rgb;al=fixc.a;}else{bool f=gl_FrontFacing;vec3 nn=vk>11.5&&vk<12.5?vec3(0.,1.,0.):normalize(f?vn:-vn);c=f?vco:vci;'
    + 'if(vk>5.5&&vk<6.5){if(det>0.)c=land(c,vw,nn.y,vd);nn=normalize(nn*vec3(1.7,1.,1.7));}'
    + 'if(vk>5.5&&vk<8.5&&det>0.){float fd=1.-smoothstep(250.,1400.,vd);vec2 q=vw.xz;c*=1.+((ns(q*.11)*.6+ns(q*.55)*.4)-.5)*.2*fd+(ns(q*.012)-.5)*.12;float nr=1.-smoothstep(25.,190.,vd);if(nr>0.)c*=1.+((ns(q*2.3)-.5)*.2+(ns(q*vec2(6.,5.))-.5)*.16)*nr;'
    + 'if(vk>6.5&&vk<7.5)c*=1.+.045*sign(sin(vci.y*.35))*fd;}'
    // asphalt: a fine speckle and some broad patches of wear
    + 'if(vk>9.5&&vk<10.5&&det>0.){vec2 q=vw.xz;c*=1.+(ns(q*1.7)-.5)*.1*(1.-smoothstep(60.,500.,vd))+(ns(q*.08)-.5)*.12;}'
    // a runway (10.4): vci holds the metres along it, across it and its length. Darker where the wheels touch down, in streaks
    // along the landing direction, lighter towards the edges, with the paver's seams; and concrete (10.2), laid in slabs
    + 'if(vk>10.3&&vk<10.5&&det>0.){float u=min(vci.x,vci.z-vci.x),v=vci.y,av=abs(v),lg=vci.z>2000.?1.:.45;float tz=smoothstep(60.*lg,260.*lg,u)*(1.-smoothstep(480.*lg,1000.*lg,u));'
    + 'float st=ns(vec2(v*2.6,vci.x*.018))*.6+ns(vec2(v*.9+7.,vci.x*.007))*.4,tr=exp(-pow((av-3.6)/2.6,2.))+.45*exp(-pow(av/7.,2.));c*=1.-clamp(tz*tr*(.25+.75*st),0.,1.)*.52;c*=1.-.1*exp(-pow((av-3.6)/2.2,2.))*(.5+st);'
    + 'float n1=1.-smoothstep(80.,420.,vd);c*=1.-.14*n1*(1.-smoothstep(.04,.16,abs(fract(v/7.5+.5)-.5)*7.5));c*=1.+.07*(ns(vec2(vci.x*.02,v*.13))-.5);}'
    + 'if(vk>10.15&&vk<10.3&&det>0.){vec2 g=vci.xy/7.5,j=(.5-abs(fract(g)-.5))*7.5;float n2=1.-smoothstep(90.,520.,vd);c*=1.+(hs(floor(g))-.5)*.09*n2;c*=1.-.13*n2*(1.-smoothstep(.05,.18+vd*.0012,min(j.x,j.y)));c*=1.-.12*smoothstep(.62,.85,ns(vci.xy*.045));}'
    // the drone's meadow (13): grass seen from a few metres, fading into the fields round it; and leaves (14)
    + 'if(vk>12.5&&vk<13.5){vec2 q=vw.xz,l=q-mc;float rl=length(l);al=1.-smoothstep(120.,170.,rl+(det>0.?50.*(ns(q*.03)-.5):0.));c=vec3(.6,.69,.43);if(det>0.){'
    + 'c=mix(c,vec3(.68,.72,.47),ns(q*.045));c=mix(c,vec3(.75,.72,.49),.5*smoothstep(.5,.8,ns(q*.13+4.)));c=mix(c,vec3(.54,.65,.4),.45*smoothstep(.55,.8,ns(q*.21+9.)));c=mix(c,vec3(.68,.76,.5),.6*(1.-smoothstep(4.2,5.,rl)));'
    + 'float k1=1.-smoothstep(12.,90.,vd),k2=1.-smoothstep(3.,16.,vd);c*=1.+((ns(l*1.9)-.5)*.2+(ns(l*vec2(6.5,5.5))-.5)*.28)*k1+((ns(l*vec2(31.,19.))-.5)*.4+(ns(l*vec2(17.,43.))-.5)*.36)*k2;}}'
    + 'if(vk>13.5&&vk<14.5&&det>0.){float k3=1.-smoothstep(20.,160.,vd);c*=1.+((ns(vw.xz*3.+vw.y*2.6)-.5)*.5+(ns(vec2(mod(vw.x+vw.z,100.),vw.y)*7.)-.5)*.6)*k3;}'
    // rain darkens the ground
    + 'if(vk>5.5&&vk<7.5||vk>9.5)c*=1.-.25*wx.w;vec3 b0=c;'
    // under cloud the sunlight fades and the light from the sky grows flatter: brighter all round, darker on clouds
    // the clouds' shadows, from a small picture of the sky's clouds (cs): cp is how far they have drifted, how dark the
    // shadows are, and the clouds' height
    + 'float l=max(dot(nn,sun),0.)*wx.y;if(cp.z>0.&&vw.y<cp.w&&(vk<7.5||vk>8.5))l*=1.-cp.z*texture2D(cs,(vw.xz+sun.xz/max(sun.y,.22)*(cp.w-vw.y)-cp.xy)/9000.).r;if(vk>14.5)l=max(l,.6*max(-dot(nn,sun),0.)*wx.y);c*=vk>7.5&&vk<8.5?mix(vec3(.8,.83,.88),vec3(.97,.98,1.),.5+.5*nn.y)*at*mix(.72,1.,wx.y)+vec3(.08,.07,.05)*sc*l:mix(vec3(.47,.46,.41),vec3(.55,.58,.62),.5+.5*nn.y)*at*mix(1.3,1.,wx.y)+vec3(1.,.96,.88)*sc*.45*l;'
    // water (kind 11): small waves bend its surface; it mirrors the sky, more at a low angle, and the sun glints on it
    + 'if(vk>10.5&&vk<11.5){vec2 q=vw.xz*(det>0.?1.:.25);float wf=1.-smoothstep(150.,1200.,vd);vec3 wn=normalize(vec3(((ns(q*.35)-.5)*.14+(ns(q*1.3)-.5)*.05)*wf,1.,((ns(q*.29+7.)-.5)*.14+(ns(q*1.1+3.)-.5)*.05)*wf));'
    + 'float fr=.08+.92*pow(1.-max(dot(-d,wn),0.),5.);c=mix(vec3(.09,.23,.31)*at,sky(reflect(d,wn)),clamp(fr*(1.-.4*wx.w)+.24,0.,1.))+sc*wx.y*.9*pow(max(dot(wn,normalize(sun-d)),0.),180.);}'
    // the plane's paint, and more so its windows, reflect the sky, most at a glancing angle; less in rain
    + 'if(spec>0.&&vk<14.5){float fr=pow(1.-max(dot(-d,nn),0.),4.);c=mix(c,haze(reflect(d,nn)),(vk>8.5?.3+.6*fr:.12*fr)*(1.-.5*wx.w));}'
    + 'if(spec>0.&&l>0.&&vk<14.5)c+=spec*wx.y*(sc.r+sc.g+sc.b)/3.*pow(max(dot(nn,normalize(sun-d)),0.),40.);'
    // the landing light: a cone of light ahead of the plane, fading with distance
    + 'if(ll.w>0.&&(vk<7.5||vk>9.5)){vec3 lv=ll.xyz-vw;float dd=length(lv);lv/=dd;c+=b0*vec3(1.,.95,.85)*ll.w*smoothstep(.93,.985,dot(-lv,lld))*max(dot(nn,lv),0.)/(1.+dd*dd/2500.);}'
    // the balloon's flame: it lights what faces it, and the cloth from both sides
    + 'if(fl.w>0.){vec3 lv=fl.xyz-vw;float dd=length(lv);lv/=dd;c+=b0*vec3(1.,.63,.3)*fl.w*(vk>14.5?1.:.6*max(dot(nn,lv),0.))/(1.+dd*dd/45.);}'
    // a wet runway shines with the sky, most when seen at a low angle
    + 'if((vk>6.5&&vk<7.5||vk>9.5&&vk<10.5)&&wx.w>0.)c+=haze(reflect(d,nn))*(vk>9.5?.6:.35)*wx.w*pow(1.-max(dot(-d,nn),0.),3.);}'
    + 'float k=1.-exp(-pow(vd/wx.z,2.));'
    // mist that lies low (mi: how thick, the height it lies at, how fast it thins out above): all of it along the line of sight
    + 'if(mi.x>0.){float a=exp(-max(eye.y-mi.y,0.)/mi.z),b=exp(-max(vw.y-mi.y,0.)/mi.z),h=eye.y-vw.y,m=abs(h)<.5?.5*(a+b):(b-a)*mi.z/h;k=1.-(1.-k)*exp(-mi.x*vd*clamp(m,0.,1.));}'
    + 'gl_FragColor=vec4(mix(c,haze(d),k)+dt(),al);}';
  // the sky: one triangle over the whole picture, each pixel looking along its own ray
  const SVS = 'attribute vec2 a;uniform vec3 R,U,F;varying vec3 d;void main(){gl_Position=vec4(a,1.,1.);d=F+a.x*R+a.y*U;}';
  // at night, stars: one in a few hundred little cells of the sky holds one, fainter low down and behind cloud
  const SFS = '#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\nuniform vec3 sun;varying vec3 d;' + SKY
    + 'void main(){vec3 n=normalize(d),c=sky(n);if(tod.y>0.&&n.y>0.){vec3 g=floor(n*220.),f=fract(n*220.)-.5;float h=fract(sin(dot(g,vec3(12.9898,78.233,37.719)))*43758.5453);'
    + 'c+=vec3(.9,.92,1.)*tod.y*step(.993,h)*(.4+.6*fract(h*97.))*smoothstep(.35,.08,length(f))*smoothstep(0.,.25,n.y)*(1.-wx.x);}gl_FragColor=vec4(c+dt(),1.);}';
  // the clouds' pictures: bright where the sun falls, blue-grey underneath, glowing at thin edges near the sun
  const CVS = 'attribute vec4 p,v;uniform mat4 VP;varying vec3 vw,vu;void main(){gl_Position=VP*vec4(p.xyz,1.);vw=p.xyz;vu=v.xyz;}';
  const CFS = '#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\nvarying vec3 vw,vu;uniform vec3 eye,sun,at;uniform sampler2D tx;' + SKY
    + 'void main(){vec4 q=texture2D(tx,vu.xy);float a=q.a*vu.z;if(a<.004)discard;vec3 d=vw-eye;float vd=length(d);d/=vd;'
    + 'vec3 c=mix(vec3(.6,.66,.75),vec3(.84,.88,.93),q.g)*at*mix(.8,1.,wx.y)*(1.-.12*wx.x)+vec3(1.,.95,.86)*sc*wx.y*(.05+.3*q.r*q.r);'
    + 'c+=vec3(1.,.9,.72)*sc*wx.y*(1.-q.a)*.6*pow(max(dot(d,sun),0.),6.);'
    + 'float k=1.-exp(-pow(vd/wx.z,2.)*.75);gl_FragColor=vec4(mix(c,haze(d),k)+dt(),a);}';
  // the lamps (runway edges, the apron, the plane's navigation lights): points with a soft glow, added to the picture
  const GVS = 'attribute vec3 p;attribute vec4 c;uniform mat4 VP;uniform vec3 eye;uniform float ps,fog,mx;varying vec4 vc;'
    + 'void main(){gl_Position=VP*vec4(p,1.);float dd=length(p-eye);gl_PointSize=clamp(ps*c.a*420./max(dd,1.),1.5*ps,mx);vc=vec4(c.rgb*min(1.,6./max(gl_PointSize,1.)+.4),exp(-pow(dd/fog,2.)));}';
  const GFS = 'precision mediump float;varying vec4 vc;void main(){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);if(r>1.)discard;gl_FragColor=vec4(vc.rgb*(exp(-r*5.)+.8*exp(-r*40.))*vc.a,1.);}';
  // the final pass (WebGL 2): the finished picture from the off-screen buffer, a touch more colour and contrast, and
  // a soft darkening towards the corners
  const PVS = 'attribute vec2 a;varying vec2 u;void main(){gl_Position=vec4(a,0.,1.);u=a*.5+.5;}';
  const PFS = '#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\n' + DITH + 'uniform sampler2D tx;uniform float vg;varying vec2 u;'
    + 'void main(){vec3 c=texture2D(tx,u).rgb;float l=dot(c,vec3(.299,.587,.114));c=clamp(mix(vec3(l),c,1.14),0.,1.);'
    + 'c=mix(c,c*c*(3.-2.*c),.25);vec2 d=u-.5;c*=1.-vg*dot(d,d);gl_FragColor=vec4(c+dt(),1.);}';
  // Quality levels: Low, Medium, High. res is the most screen pixels per CSS pixel; msaa the samples of the off-screen
  // buffer (WebGL 2 only); det the ground pattern; lines the plane's outlines; trees how many trees (drawn instanced).
  const LEVELS = [{ res: 1, msaa: 0, det: false, lines: false, trees: 300 }, { res: 1.5, msaa: 2, det: true, lines: true, trees: 1400 },
    { res: 2, msaa: 4, det: true, lines: true, trees: 4200 }];
  // Auto quality: a ladder of levels and resolutions, best first. It starts on its rung and, after 1.5 s of slow frames
  // (over 19 ms), steps down: first a slightly coarser picture, which hardly shows, then less detail. If two steps bring
  // no gain, the screen or a battery saver holds the rate, not the drawing, so they are undone. After 10 s of steady
  // frames it tries one rung up, and remembers a rung that was too much, so it never goes back and forth.
  const RUNGS = [[2, 1], [2, 0.85], [2, 0.7], [1, 1], [1, 0.8], [0, 1], [0, 0.75]];
  function autoQ(A, dt) {
    if (A.r == null) Object.assign(A, { r: Math.max(0, RUNGS.findIndex((x) => x[0] === A.lvl)), top: 0, warm: 0, slow: 0, fast: 0, steps: 0, was: 0, from: 0, hold: 0, rest: 0 });
    const to = (r) => { A.r = r; [A.lvl, A.low] = RUNGS[r]; A.slow = A.fast = 0; A.rest = 1; };
    if (A.warm < 3) { A.warm += dt; return A; } // the first seconds build shaders and say nothing
    if (A.rest > 0) { A.rest -= dt; return A; } // and so does the moment after a step
    A.hold = Math.max(0, A.hold - dt); A.slow = A.ft > 0.019 ? A.slow + dt : Math.max(0, A.slow - dt * 2); A.fast = A.ft < 0.0178 ? A.fast + dt : 0;
    if (A.slow > 1.5 && !A.hold) {
      if (A.steps >= 2 && A.ft > A.was * 0.9) { const f = A.from; A.hold = 300; A.steps = 0; to(f); return A; }
      if (A.up) { A.up = false; A.top = A.r + 1; }
      if (A.r < RUNGS.length - 1) { if (!A.steps || A.ft < A.was * 0.9) { A.was = A.ft; A.from = A.r; A.steps = 0; } A.steps++; to(A.r + 1); }
    } else if (A.fast > 10 && A.r > A.top) { A.up = true; A.steps = 0; to(A.r - 1); }
    return A;
  }
  const NF = 19; // floats a vertex: p, n, co, ci, ch, hp, ha
  const hex = (c) => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];

  // The trainer from the anatomy viewer, in body metres: its side-view units are about 107 to the metre, its centre of
  // gravity sits at x 705, y 190, and its z points out of the left wing, so z flips (and each triangle's winding with
  // it). Each moving part gets a hinge: elevator 1, ailerons 2, rudder 3, flaps 4, propeller 5.
  const UPM = 107, body = (x, y, z) => [(x - 705) / UPM, (190 - y) / UPM, -z / UPM];
  // the hinges: for a part number (the parts viewer's), on the left (z > 0) or right: which moving surface (1
  // elevator, 2 ailerons, 3 rudder, 4 flaps, 5 propeller), a point on its hinge line and the line's direction
  function hingeOf(n, mz, rc, ra) {
    const left = mz > 0, sd = left ? 1 : -1;
    const two = (a, b, dir) => { const A = body(a[0], a[1], a[2] * sd), B = body(b[0], b[1], b[2] * sd); const ax = norm(dir > 0 ? sub(A, B) : sub(B, A)); return [A, ax]; };
    if (n === 22 || n === 23) return [1, ...two([150.7, 194, 0], [132, 192, 170], left ? 1 : -1)];
    if (n === 16) return [2, ...two([632.5, 108.9, 311], [646.6, 102.7, 525], 1)];
    if (n === 25) { const A = body(146, 184, 0), B = body(136, 51, 0); return [3, A, norm(sub(B, A))]; }
    if (n === 15) return [4, ...two([631.5, 116.3, 59], [631.5, 109.6, 289], left ? 1 : -1)];
    if (ra && Math.hypot(...ra) > 0) return [5, body(...rc), norm([ra[0], ra[1], -ra[2]])];
    return [0, [0, 0, 0], [0, 0, 0]];
  }
  function planeMesh(geo) {
    const out = [], lines = [], hinge = hingeOf;
    const put = (arr, d, i) => {
      const o = i * 23, x = d[o] + 500, y = 310 - d[o + 1], z = d[o + 2];
      const rc = [d[o + 17] + 500, 310 - d[o + 18], d[o + 19]], ra = [d[o + 20], d[o + 21], d[o + 22]];
      const [ch, hp, ha] = hinge(d[o + 12], z, rc, ra);
      arr.push(...body(x, y, z), d[o + 3], d[o + 4], -d[o + 5], d[o + 6], d[o + 7], d[o + 8], d[o + 9], d[o + 10], d[o + 11], ch, ...hp, ...ha);
    };
    for (const d of [geo.fill, geo.caps || []]) for (let i = 0; i + 2 < d.length / 23; i += 3) { put(out, d, i); put(out, d, i + 2); put(out, d, i + 1); }
    for (let i = 0; i < geo.lines.length / 23; i++) put(lines, geo.lines, i);
    // the propeller's hub and axis, and how far its blade tips reach, for the spinning disc drawn at high power
    let prop = null;
    for (let i = 0; i < out.length / NF; i++) {
      const o = i * NF; if (out[o + 12] !== 5) continue;
      const P0 = out.slice(o, o + 3), c = out.slice(o + 13, o + 16), a = out.slice(o + 16, o + 19), v = sub(P0, c), r = Math.hypot(...sub(v, mul(a, dot(v, a))));
      if (!prop) prop = { c, a, r: 0 }; prop.r = Math.max(prop.r, r);
    }
    return { tri: out, lines, prop };
  }

  // ---------------- the game's own trainer, in more detail than the parts viewer's: the same size, centre of gravity
  // and hinge lines (so the physics and the tests hold), built here in the side view's units (107 to the metre; x
  // towards the nose, y down, z to the left). A rounded fuselage with a cowling and spinner, wings and tail with a
  // real airfoil, struts, wheel fairings, a two-blade propeller, windows that reflect the sky (kind 9), an original
  // white, orange and navy paint scheme, and panel lines.
  const ORANGE = '#E07B2A', NAVY = '#173A55', WHITE2 = '#F4F2EC', BELLY = '#D9DEE1', GLASSC = '#22384A', TIRE = '#262B2F', METAL = '#8E9CA5';
  function planeHD(opt = {}) {
    const T = [], Ln = [], P2 = 2.6;
    const BN = (n) => norm([n[0], -n[1], -n[2]]);
    const hingeFor = (part, z) => part === 5 ? [5, body(944, 203, 0), [1, 0, 0]] : hingeOf(part, z);
    const tri = (a, b, c, na, nb, nc, col, part) => {
      if (opt.ck && (col === 'glass' || part >= 21 && part <= 28 || part === 11 && Math.max(a[0], b[0], c[0]) < 800
        || (part === 12 || part === 15) && Math.max(Math.abs(a[2]), Math.abs(b[2]), Math.abs(c[2])) < 62)) return;
      if (dot(cross(sub(b, a), sub(c, a)), add(add(na, nb), nc)) < 0) { [b, c] = [c, b]; [nb, nc] = [nc, nb]; }
      const glass = col === 'glass', cc = hex(glass ? GLASSC : col), z = (a[2] + b[2] + c[2]) / 3;
      let [ch, hp, ha] = hingeFor(part, z); if (glass && !ch) ch = 9;
      for (const [p, n] of [[a, na], [b, nb], [c, nc]]) T.push(...body(p[0], p[1], p[2]), ...BN(n), ...cc, ...cc, ch, ...hp, ...ha);
    };
    const flat = (a, b, c, col, part, ref) => { let n = norm(cross(sub(b, a), sub(c, a))); if (ref && dot(n, sub(a, ref)) < 0) n = mul(n, -1); tri(a, b, c, n, n, n, col, part); };
    // a curved surface from a grid of points (i along, j around), with normals averaged at each point and turned away
    // from ref(i, j); each cell takes its colour from colOf(its centre) and skips when that is null
    const grid = (G, colOf, part, wrap, ref) => {
      const I = G.length, J = G[0].length;
      const N = G.map((row, i) => row.map((p, j) => {
        const a = G[Math.min(i + 1, I - 1)][j], b = G[Math.max(i - 1, 0)][j], c = row[wrap ? (j + 1) % J : Math.min(j + 1, J - 1)], d = row[wrap ? (j + J - 1) % J : Math.max(j - 1, 0)];
        let n = norm(cross(sub(a, b), sub(c, d))); if (dot(n, sub(p, ref(i, j))) < 0) n = mul(n, -1); return n;
      }));
      for (let i = 0; i < I - 1; i++) for (let j = 0; j < (wrap ? J : J - 1); j++) {
        const j1 = (j + 1) % J, a = G[i][j], b = G[i + 1][j], c = G[i + 1][j1], d = G[i][j1];
        const col = colOf(mul(add(add(a, b), add(c, d)), 0.25), i, j); if (!col) continue;
        tri(a, b, c, N[i][j], N[i + 1][j], N[i + 1][j1], col, part); tri(a, c, d, N[i][j], N[i + 1][j1], N[i][j1], col, part);
      }
    };
    // a flat polygon, fanned from its centre
    const cap = (R, col, part, out) => { const c = mul(R.reduce((s, p) => add(s, p), [0, 0, 0]), 1 / R.length), n = norm(out); for (let k = 0; k < R.length; k++) tri(c, R[k], R[(k + 1) % R.length], n, n, n, col, part); };
    const line = (pts) => { for (let k = 0; k + 1 < pts.length; k++) for (const p of [pts[k], pts[k + 1]]) Ln.push(...body(p[0], p[1], p[2]), 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0); };

    // ---- the fuselage: rounded, slightly square sections (a superellipse) from the tail cone to the cowling
    const FUS = [[113, 181.3, 200.2], [150, 175.8, 205], [250, 164.1, 218.8], [350, 151.1, 233.1], [450, 137.5, 247.1], [520, 128.4, 256], [560, 123.7, 260.5], [580, 120, 262.5],
      [600, 114, 264.4], [640, 114, 265.9], [700, 114, 263.7], [736, 114, 261.1], [760, 129.1, 258.9], [780, 145.6, 256.7], [798, 162.5, 254.4], [820, 164.8, 252.5],
      [860, 166.4, 249.3], [900, 167.9, 246.1], [920, 174.1, 236], [930, 181.5, 224.7], [936, 189.5, 213.4]];
    const sec1 = (x) => { let i = 1; while (i < FUS.length - 1 && FUS[i][0] < x) i++; const a = FUS[i - 1], b = FUS[i], u = clamp((x - a[0]) / (b[0] - a[0]), 0, 1);
      const t = a[1] + (b[1] - a[1]) * u, bt = a[2] + (b[2] - a[2]) * u; return [t, bt, Math.min(57, (bt - t) / 2)]; };
    const sec = (x) => { const A = sec1(x - 5), B0 = sec1(x), C = sec1(x + 5); return [0, 1, 2].map((k) => (A[k] + 2 * B0[k] + C[k]) / 4); };
    const fpt = (x, a, k = 1) => { const [t, b, w] = sec(x), yc = (t + b) / 2, ry = (b - t) / 2, c = Math.cos(a), s = Math.sin(a);
      return [x, yc - ry * k * Math.sign(s) * Math.pow(Math.abs(s), 2 / P2), w * k * Math.sign(c) * Math.pow(Math.abs(c), 2 / P2)]; };
    const zAt = (x, y) => { const [t, b, w] = sec(x), q = Math.abs(((t + b) / 2 - y) / ((b - t) / 2)); return q >= 1 ? 0 : w * Math.pow(1 - Math.pow(q, P2), 1 / P2); };
    const XS = []; for (let x = 113; x < 936; x += 7) XS.push(x); XS.push(936);
    const JA = 40, G = XS.map((x) => { const r = []; for (let j = 0; j < JA; j++) r.push(fpt(x, j / JA * 2 * Math.PI)); return r; });
    // the paint: a navy-edged orange stripe sweeping up from the nose to the tail; windows; a grey belly; an orange nose
    const stripe = (x) => 191 + (Math.min(x, 700) - 150) / 550 * 16 + Math.max(0, x - 700) / 230 * 5;
    const fusCol = ([x, y, z]) => {
      const [t, b, w] = sec(x), side = Math.abs(z) > 0.45 * w, yc = (t + b) / 2;
      if (x > 741 && x < 794 && y < yc - 0.18 * (b - t) / 2) return 'glass';
      if (side && (x > 666 && x < 742 && y > 128 && y < 170 || x > 592 && x < 650 && y > 131 && y < 170)) return 'glass';
      if (x > 912) return ORANGE;
      const s = stripe(x), hw = x < 450 ? 4 + (x - 113) / 337 * 3 : 7;
      if (side && x > 160 && Math.abs(y - s) < hw) return ORANGE;
      if (side && x > 160 && y > s + hw + 1.5 && y < s + hw + 4.5) return NAVY;
      if (y > yc + 0.7 * (b - t) / 2) return BELLY;
      return WHITE2;
    };
    grid(G, fusCol, 11, true, (i) => { const [t, b] = sec(XS[i]); return [XS[i] - 1, (t + b) / 2, 0]; });
    cap(G[0], WHITE2, 11, [-1, 0, 0]); cap(G[G.length - 1], '#2E3A42', 11, [1, 0, 0]);
    // panel lines: the cowling's seam, the joints of the tail cone, and the doors
    for (const x of [300, 450, 600, 798, 870]) { const r = []; for (let j = 0; j <= JA; j++) r.push(fpt(x, j / JA * 2 * Math.PI, 1.006)); line(r); }
    for (const sg of [1, -1]) {
      const on = (x, y) => [x, y, sg * (zAt(x, y) + 0.6)], door = [];
      for (const [x0, y0, x1, y1] of [[660, 122, 748, 122], [748, 122, 748, 252], [748, 252, 660, 252], [660, 252, 660, 122]]) for (let k = 0; k <= 8; k++) door.push(on(x0 + (x1 - x0) * k / 8, y0 + (y1 - y0) * k / 8));
      line(door); line([on(736, 190), on(744, 190)]);
    }

    // ---- wings and tailplane: a NACA-like airfoil (thick t at the spar), stations [z, leading edge x, trailing edge x,
    // height of the chord line, thickness]; u runs from the leading edge (0) to the trailing edge (1)
    const lerpSt = (ST, z) => { let i = 1; while (i < ST.length - 1 && ST[i][0] < z) i++; const a = ST[i - 1], b = ST[i], u = clamp((z - a[0]) / (b[0] - a[0]), 0, 1); return a.map((v, k) => v + (b[k] - v) * u); };
    const foil = (ST, u, z, up) => { const [, xl, xt, y, t] = lerpSt(ST, Math.abs(z)), c = xl - xt, yt = 5 * t * (0.2969 * Math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1036 * u ** 4);
      return [xl - u * c, y - 0.08 * t * 4 * u * (1 - u) * 2 + (up ? -yt : yt), z]; };
    const cosU = (f) => (1 - Math.cos(Math.PI * f)) / 2;
    // one piece of surface between spans z0 and z1 and chord fractions u0 and u1, closed at both ends
    function panel(ST, z0, z1, u0, u1, colOf, part, sg) {
      const n = 12, ring = (z) => { const r = []; for (let k = 0; k <= n; k++) r.push(foil(ST, u1 - (u1 - u0) * cosU(k / n), z, true));
        for (let k = u0 === 0 ? 1 : 0; k <= n; k++) r.push(foil(ST, u0 + (u1 - u0) * cosU(k / n), z, false)); return r; };
      const zs = []; const m = Math.max(1, Math.ceil(Math.abs(z1 - z0) / 30)); for (let k = 0; k <= m; k++) zs.push(sg * (z0 + (z1 - z0) * k / m));
      const Gw = zs.map(ring), um = (u0 + u1) / 2;
      grid(Gw, colOf, part, true, (i) => { const p = foil(ST, um, zs[i], true), q = foil(ST, um, zs[i], false); return mul(add(p, q), 0.5); });
      cap(Gw[0], colOf(Gw[0][0]), part, [0, 0, -sg]); cap(Gw[Gw.length - 1], colOf(Gw[Gw.length - 1][0]), part, [0, 0, sg]);
    }
    const wy = (z) => 118 - 16 * Math.min(1, z / 548);
    const WING = [[0, 744, 596, 118, 20], [296, 744, 596, wy(296), 20], [548, 734, 621, wy(548), 14]];
    const tipCol = (p) => Math.abs(p[2]) > 505 ? ORANGE : WHITE2;
    for (const sg of [1, -1]) {
      panel(WING, 0, 548, 0, 0.76, tipCol, 12, sg);
      panel(WING, 0, 58, 0.76, 1, tipCol, 12, sg); panel(WING, 60, 288, 0.76, 1, () => WHITE2, 15, sg);
      panel(WING, 290, 310, 0.76, 1, tipCol, 12, sg); panel(WING, 312, 524, 0.76, 1, tipCol, 16, sg); panel(WING, 526, 548, 0.76, 1, tipCol, 12, sg);
      // the tailplane and its elevator
      const STAB = [[0, 250, 104, 194, 5], [170, 200, 100, 192, 3]];
      panel(STAB, 0, 170, 0, 0.68, (p) => Math.abs(p[2]) > 150 ? ORANGE : WHITE2, 21, sg); panel(STAB, 2, 170, 0.68, 1, (p) => Math.abs(p[2]) > 150 ? ORANGE : WHITE2, 22, sg);
    }

    // ---- the fin and rudder: flat plates, finely cut so the paint bands stay sharp
    const ear = (P) => {
      const idx = P.map((_, i) => i), out = [], ar = P.reduce((s, p, i) => { const q = P[(i + 1) % P.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) > 0 ? 1 : -1;
      const cr = (a, b, c) => ((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) * ar;
      for (let g = 0; idx.length > 3 && g < 400; g++) for (let k = 0; k < idx.length; k++) {
        const a = P[idx[(k + idx.length - 1) % idx.length]], b = P[idx[k]], c = P[idx[(k + 1) % idx.length]];
        if (cr(a, b, c) <= 0 || idx.some((j) => ![a, b, c].includes(P[j]) && cr(a, b, P[j]) >= 0 && cr(b, c, P[j]) >= 0 && cr(c, a, P[j]) >= 0)) continue;
        out.push([a, b, c]); idx.splice(k, 1); break;
      }
      out.push(idx.map((i) => P[i])); return out;
    };
    const split = (t3, lv) => { if (!lv) return [t3]; const [a, b, c] = t3, m = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
      const ab = m(a, b), bc = m(b, c), ca = m(c, a); return [[a, ab, ca], [ab, b, bc], [ca, bc, c], [ab, bc, ca]].flatMap((t) => split(t, lv - 1)); };
    const finCol = ([x, y]) => y < 86 ? ORANGE : y < 92 ? NAVY : WHITE2;
    const plate = (P, hw, part) => {
      const c = [P.reduce((s, p) => s + p[0], 0) / P.length, P.reduce((s, p) => s + p[1], 0) / P.length, 0];
      for (const t3 of ear(P)) for (const tt of split(t3, 4)) { const col = finCol([(tt[0][0] + tt[1][0] + tt[2][0]) / 3, (tt[0][1] + tt[1][1] + tt[2][1]) / 3]);
        for (const s of [1, -1]) { const q = tt.map(([x, y]) => [x, y, s * hw]); flat(q[0], q[1], q[2], col, part, c); } }
      for (let k = 0; k < P.length; k++) { const p = P[k], q = P[(k + 1) % P.length], col = finCol([(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]);
        const A = [p[0], p[1], hw], B2 = [q[0], q[1], hw], C = [q[0], q[1], -hw], D = [p[0], p[1], -hw]; flat(A, B2, C, col, part, c); flat(A, C, D, col, part, c); }
    };
    plate([[146, 184], [136, 51], [158, 52], [232, 160], [270, 152], [330, 159], [244, 172]], 3, 24);
    plate([[136, 51], [118, 50], [112, 190], [146, 184]], 2.6, 25);
    // the antenna on the roof
    plate([[520, 129], [530, 108], [535, 108], [530, 129]].map(([x, y]) => [x, y]), 0.8, 28);

    // ---- struts, gear legs, wheels and their fairings
    const beam = (p0, p1, w, t, col, part) => {
      const d = norm(sub(p1, p0)), u = norm(cross(d, [1, 0, 0])), v = cross(u, d), R = (p, k) => { const a = k / 8 * 2 * Math.PI; return add(p, add(mul(v, Math.cos(a) * w / 2), mul(u, Math.sin(a) * t / 2))); };
      const Gb = [0, 1].map((e) => { const r = []; for (let k = 0; k < 8; k++) r.push(R(e ? p1 : p0, k)); return r; });
      grid(Gb, () => col, part, true, () => mul(add(p0, p1), 0.5));
    };
    const blob = (c, r, col, part, ni = 10, nj = 16) => {
      const Gs = []; for (let i = 0; i <= ni; i++) { const ph = -Math.PI / 2 + i / ni * Math.PI, row = []; for (let j = 0; j < nj; j++) { const th = j / nj * 2 * Math.PI;
        row.push([c[0] + r[0] * Math.sin(ph), c[1] + r[1] * Math.cos(ph) * Math.sin(th), c[2] + r[2] * Math.cos(ph) * Math.cos(th)]); } Gs.push(row); }
      grid(Gs, typeof col === 'function' ? col : () => col, part, true, () => c);
    };
    const wheel = (x, y, z, r, w) => {
      const Gw = [-1, 1].map((s) => { const row = []; for (let k = 0; k < 16; k++) { const a = k / 16 * 2 * Math.PI; row.push([x + r * Math.cos(a), y + r * Math.sin(a), z + s * w / 2]); } return row; });
      grid(Gw, () => TIRE, 20, true, () => [x, y, z]); cap(Gw[0], TIRE, 20, [0, 0, -1]); cap(Gw[1], TIRE, 20, [0, 0, 1]);
    };
    for (const sg of [1, -1]) {
      beam([664, 256, 44 * sg], [694, 124, 262 * sg], 9, 3.2, WHITE2, 13);
      beam([651, 262, 40 * sg], [632, 296, 142 * sg], 10, 3, METAL, 20);
      wheel(630, 300, 148 * sg, 16, 12);
      blob([626, 292, 148 * sg], [36, 18, 10], (p) => p[1] > 296 ? NAVY : ORANGE, 20);
    }
    beam([869, 246, 0], [869, 300, 0], 6, 6, METAL, 19); wheel(870, 302, 0, 14, 10); blob([866, 295, 0], [28, 15, 8], (p) => p[1] > 299 ? NAVY : ORANGE, 19);

    // ---- the spinner and the two-blade propeller, both turning with the engine (part 5)
    const SP = []; for (let i = 0; i <= 10; i++) { const x = 930 + i / 10 * 36, r = Math.max(0.5, 17.5 * Math.pow(Math.cos(Math.PI / 2 * Math.max(0, x - 934) / 32), 0.8)), row = [];
      for (let j = 0; j < 20; j++) { const a = j / 20 * 2 * Math.PI; row.push([x, 203 - r * Math.sin(a), r * Math.cos(a)]); } SP.push(row); }
    grid(SP, () => ORANGE, 5, true, (i) => [SP[i][0][0] - 2, 203, 0]);
    for (const b of [0, 1]) {
      const ph = b * Math.PI + 0.35, er = [0, -Math.cos(ph), Math.sin(ph)], et = [0, Math.sin(ph), Math.cos(ph)], Gp = [];
      for (let i = 0; i <= 10; i++) { const r = 14 + i / 10 * 82, f = r / 96, ch = 13 * (1 - 0.45 * f), th = 2.6 - 1.4 * f, tw = 1.0 - 0.6 * f, row = [];
        const cd = add(mul(et, Math.cos(tw)), mul([1, 0, 0], Math.sin(tw))), td = add(mul(et, -Math.sin(tw)), mul([1, 0, 0], Math.cos(tw)));
        for (let k = 0; k < 10; k++) { const a = k / 10 * 2 * Math.PI; row.push(add([944, 203, 0], add(mul(er, r), add(mul(cd, Math.cos(a) * ch / 2), mul(td, Math.sin(a) * th / 2))))); }
        Gp.push(row); }
      grid(Gp, (p) => Math.hypot(p[1] - 203, p[2]) > 86 ? ORANGE : '#2F363B', 5, true, (i) => add([944, 203, 0], mul(er, 14 + i / 10 * 82)));
    }
    return { tri: T, lines: Ln, prop: { c: body(944, 203, 0), a: [1, 0, 0], r: 96 / UPM } };
  }

  // ---------------- the 3D cockpit (Medium and High): the cabin around the left seat, in the side view's units like
  // planeHD. The instrument panel's face is a picture drawn each frame (panelDraw); the yokes, the throttle and the
  // flap lever are small meshes of their own, moved when drawn. Low keeps the flat frame drawn on the HUD.
  const CK = { pz0: 52, pz1: -52, py0: 155, py1: 207, px: 772, yoke: [746, 190], seatZ: 22.5 };
  function cockpitMesh() {
    const T = [], E = [700, 150, 0];
    const BN = (n) => norm([n[0], -n[1], -n[2]]);
    const put = (a, b, c, n, col) => { const cc = hex(col); for (const p of [a, b, c]) T.push(...body(p[0], p[1], p[2]), ...BN(n), ...cc, ...cc, 0, 0, 0, 0, 0, 0, 0); };
    // a flat four-sided piece, its face turned towards the pilot's eyes (inside) or away from the box's middle
    const q4 = (a, b, c, d, col, ref = E, away = false) => { let n = norm(cross(sub(b, a), sub(c, a))); const m = mul(add(add(a, b), add(c, d)), 0.25);
      if ((dot(n, sub(ref, m)) < 0) !== away) n = mul(n, -1); put(a, b, c, n, col); put(a, c, d, n, col); };
    const box = (x0, x1, y0, y1, z0, z1, col, shade) => { const P = (i, j, k) => [[x0, x1][i], [y0, y1][j], [z0, z1][k]], m = [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2];
      for (const [a, b, c, d] of [[P(0, 0, 0), P(0, 1, 0), P(0, 1, 1), P(0, 0, 1)], [P(1, 0, 0), P(1, 1, 0), P(1, 1, 1), P(1, 0, 1)], [P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)],
        [P(0, 1, 0), P(1, 1, 0), P(1, 1, 1), P(0, 1, 1)], [P(0, 0, 0), P(1, 0, 0), P(1, 1, 0), P(0, 1, 0)], [P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)]]) q4(a, b, c, d, shade || col, m, true); };
    const bar = (p0, p1, w, col) => { const d = norm(sub(p1, p0)), u = norm(cross(d, Math.abs(d[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0])), v = cross(d, u), R = [];
      for (let k = 0; k < 6; k++) { const a = k / 6 * 2 * Math.PI, o = add(mul(u, Math.cos(a) * w / 2), mul(v, Math.sin(a) * w / 2)); R.push([add(p0, o), add(p1, o), o]); }
      for (let k = 0; k < 6; k++) { const A = R[k], B = R[(k + 1) % 6], n = norm(add(A[2], B[2])); put(A[0], A[1], B[1], n, col); put(A[0], B[1], B[0], n, col); } };
    const PANEL = '#4A5258', DARK = '#33393E', TRIM = '#D8D4CA', ROOF = '#F0ECE2', WALL = '#D2CDC2', FLOOR = '#62686E';
    // the panel below its picture, and at its two ends; the glareshield over it, reaching forward to the windscreen
    q4([772, 207, 54], [772, 207, -54], [772, 224, -54], [772, 224, 54], PANEL);
    for (const s of [1, -1]) q4([772, 155, s * 52], [772, 155, s * 55], [772, 207, s * 55], [772, 207, s * 52], PANEL);
    box(769, 793, 149, 155, -55, 55, DARK);
    q4([772, 224, 54], [772, 224, -54], [792, 256, -54], [792, 256, 54], DARK);
    // the floor, the side walls below the windows and their sills, the roof's lining
    q4([600, 254, 56], [600, 254, -56], [792, 254, -56], [792, 254, 56], FLOOR);
    for (const s of [1, -1]) {
      q4([600, 172, s * 56], [772, 172, s * 56], [772, 254, s * 56], [600, 254, s * 56], WALL);
      box(600, 772, 168, 173, s * 50, s * 56, TRIM);
      // the door posts: the one behind the pilot, and the windscreen post slanting down to the glareshield
      box(662, 668, 114, 172, s * 50, s * 56, TRIM);
      bar([741, 116, s * 51], [792, 150, s * 53], 5, DARK);
      // an armrest and a door handle
      box(680, 735, 188, 194, s * 48, s * 55, '#6F6B64'); box(720, 728, 196, 199, s * 47, s * 49, '#C9C4B8');
    }
    q4([600, 116, 56], [742, 116, 56], [742, 116, -56], [600, 116, -56], ROOF);
    box(738, 746, 112, 120, -56, 56, TRIM);
    // the magnetic compass on the windscreen's top edge, and the sun visors folded up
    box(746, 751, 121, 125.5, -2.4, 2.4, '#4A5056'); box(745.6, 746, 122, 124.8, -1.6, 1.6, '#E9E2CC');
    // the middle: the pedestal below the panel, the trim wheel in it
    box(744, 772, 214, 254, -9, 9, DARK); box(748, 766, 228, 236, -2, 2, '#4C5257');
    // the seats, seen when looking down
    for (const s of [1, -1]) { box(640, 704, 216, 230, s * 6, s * 40, '#56708A'); box(626, 642, 150, 222, s * 8, s * 38, '#56708A'); }
    return T;
  }
  // a yoke, centred on its wheel: the shaft into the panel, the bar, and the two grips standing up
  function yokeMesh() {
    const T = [], [cx, cy] = CK.yoke, o = body(cx, cy, 0);
    const put = (p, n, col) => { const cc = hex(col); T.push(...sub(body(p[0], p[1], p[2]), o), ...norm([n[0], -n[1], -n[2]]), ...cc, ...cc, 0, 0, 0, 0, 0, 0, 0); };
    const bar = (p0, p1, w, col) => { const d = norm(sub(p1, p0)), u = norm(cross(d, Math.abs(d[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0])), v = cross(d, u), R = [];
      for (let k = 0; k < 8; k++) { const a = k / 8 * 2 * Math.PI, of = add(mul(u, Math.cos(a) * w / 2), mul(v, Math.sin(a) * w / 2)); R.push([add(p0, of), add(p1, of), of]); }
      for (let k = 0; k < 8; k++) { const A = R[k], B = R[(k + 1) % 8], n = norm(add(A[2], B[2])); for (const [p, q] of [[A[0], A[1]], [B[1], B[0]]]) { put(A[0], n, col); put(p === A[0] ? A[1] : B[1], n, col); put(q === A[1] ? B[1] : B[0], n, col); } } };
    const BLK = '#2A2E32', GRY = '#7A8088';
    bar([cx, cy, 0], [cx + 60, cy + 2, 0], 4, GRY);
    bar([cx - 1, cy - 2, 15], [cx - 1, cy - 2, -15], 4, BLK);
    for (const s of [1, -1]) { bar([cx - 1, cy - 2, s * 15], [cx - 3, cy - 17, s * 17], 4.6, BLK); }
    box2(T, put, cx - 3, cx + 2, cy - 4, cy + 4, -5, 5, '#E07B2A');
    return T;
  }
  function box2(T, put, x0, x1, y0, y1, z0, z1, col) {
    const P = (i, j, k) => [[x0, x1][i], [y0, y1][j], [z0, z1][k]];
    for (const [f, n] of [[[P(0, 0, 0), P(0, 1, 0), P(0, 1, 1), P(0, 0, 1)], [-1, 0, 0]], [[P(1, 0, 0), P(1, 1, 0), P(1, 1, 1), P(1, 0, 1)], [1, 0, 0]], [[P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)], [0, -1, 0]],
      [[P(0, 1, 0), P(1, 1, 0), P(1, 1, 1), P(0, 1, 1)], [0, 1, 0]], [[P(0, 0, 0), P(1, 0, 0), P(1, 1, 0), P(0, 1, 0)], [0, 0, -1]], [[P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)], [0, 0, 1]]])
      for (const t of [[0, 1, 2], [0, 2, 3]]) for (const i of t) put(f[i], n, col);
  }
  // the throttle (black knob, pushed in for full power), the mixture beside it (red), and the flap lever (white)
  function knobMesh(kind) {
    const T = [], put = (p, n, col) => { const cc = hex(col); T.push(...body(p[0], p[1], p[2]), ...norm([n[0], -n[1], -n[2]]), ...cc, ...cc, 0, 0, 0, 0, 0, 0, 0); };
    if (kind === 'thr') { box2(T, put, 752, 774, 210, 212, 1, 3, '#8C9298'); box2(T, put, 746, 754, 206, 216, -2, 6, '#15181A'); }
    else if (kind === 'mix') { box2(T, put, 760, 774, 210, 212, 11, 13, '#8C9298'); box2(T, put, 754, 761, 207, 215, 8, 16, '#B23A2A'); }
    else { box2(T, put, 760, 772, 186, 188, -16, -14, '#8C9298'); box2(T, put, 755, 762, 184, 190, -21, -9, '#ECEAE4'); }
    return T;
  }
  // the panel's face: six flight instruments in front of the pilot, the radios in the middle, the engine on the right
  function panelDraw(c, S, ctl) {
    const W = 1024, H = 512, r = read(S), k = W / (CK.pz0 - CK.pz1), X = (z) => (CK.pz0 - z) * k, Y = (y) => (y - CK.py0) * k, FONT = 'Inter, system-ui, sans-serif';
    c.setTransform(1, 0, 0, 1, 0, 0);
    const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#32393F'); g.addColorStop(1, '#262B30'); c.fillStyle = g; c.fillRect(0, 0, W, H);
    const R = 46, cols = [CK.seatZ + 10.6, CK.seatZ, CK.seatZ - 10.6].map(X), rows = [Y(160.7), Y(170.9)];
    const face = (x, y) => { c.fillStyle = '#0E1114'; c.beginPath(); c.arc(x, y, R + 4, 0, 2 * Math.PI); c.fill(); c.strokeStyle = '#5B636A'; c.lineWidth = 3; c.stroke();
      c.fillStyle = '#16191C'; c.beginPath(); c.arc(x, y, R, 0, 2 * Math.PI); c.fill(); };
    const tick = (x, y, a, r0, r1, w, col) => { c.strokeStyle = col || '#F1EFEA'; c.lineWidth = w || 2; c.beginPath(); c.moveTo(x + Math.sin(a) * r0, y - Math.cos(a) * r0); c.lineTo(x + Math.sin(a) * r1, y - Math.cos(a) * r1); c.stroke(); };
    const needle = (x, y, a, len, w, col) => { c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = col || '#F6F4EF'; c.beginPath(); c.moveTo(-w, 6); c.lineTo(0, -len); c.lineTo(w, 6); c.closePath(); c.fill(); c.restore();
      c.fillStyle = '#3A4046'; c.beginPath(); c.arc(x, y, 4, 0, 2 * Math.PI); c.fill(); };
    const txt = (s, x, y, sz, col, al) => { c.fillStyle = col || '#F1EFEA'; c.font = '700 ' + sz + 'px ' + FONT; c.textAlign = al || 'center'; c.textBaseline = 'middle'; c.fillText(s, x, y); };
    const arc = (x, y, rr, a0, a1, w, col) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.arc(x, y, rr, a0 - Math.PI / 2, a1 - Math.PI / 2); c.stroke(); };
    // airspeed, knots: white arc for the flaps, green for normal, yellow for smooth air only, a red line
    { const x = cols[0], y = rows[0], A = (v) => (20 + clamp(v, 0, 170) / 170 * 320) * Math.PI / 180; face(x, y);
      const q = P.arcs || [41, 85, 46, 110]; arc(x, y, R - 6, A(q[0]), A(q[1]), 5, '#F1EFEA'); arc(x, y, R - 2, A(q[2]), A(q[3]), 5, '#3FA34D'); arc(x, y, R - 2, A(q[3]), A(150), 5, '#E5C02E'); tick(x, y, A(150), R - 9, R, 3, '#D8352A');
      for (let v = 40; v <= 160; v += 10) { tick(x, y, A(v), R - (v % 20 ? 7 : 11), R - 1); if (v % 40 === 0) txt(String(v), x + Math.sin(A(v)) * (R - 20), y - Math.cos(A(v)) * (R - 20), 11); }
      txt('KT', x, y + 16, 10, '#B9BEC2'); needle(x, y, A(r.kt), R - 6, 3); }
    // attitude: the horizon tilts with the bank and moves with the pitch, behind a fixed little aircraft
    { const x = cols[1], y = rows[0]; face(x, y); c.save(); c.beginPath(); c.arc(x, y, R - 1, 0, 2 * Math.PI); c.clip(); c.translate(x, y); c.rotate(-r.bank);
      const py = clamp(r.pitch, -0.5, 0.5) * R * 2.4; c.fillStyle = '#3D86C6'; c.fillRect(-R * 2, -R * 3 + py, R * 4, R * 3); c.fillStyle = '#8A5A33'; c.fillRect(-R * 2, py, R * 4, R * 3);
      c.strokeStyle = '#FFFFFF'; c.lineWidth = 2; c.beginPath(); c.moveTo(-R * 2, py); c.lineTo(R * 2, py); c.stroke(); c.lineWidth = 1.5;
      for (const d of [-20, -10, 10, 20]) { const yy = py - d * Math.PI / 180 * R * 2.4, hw = d % 20 ? 8 : 14; c.beginPath(); c.moveTo(-hw, yy); c.lineTo(hw, yy); c.stroke(); }
      c.restore(); for (const d of [-60, -30, -20, -10, 0, 10, 20, 30, 60]) tick(x, y, d * Math.PI / 180, R - (d % 30 ? 5 : 9), R - 1, 2);
      c.fillStyle = '#F5A04A'; c.fillRect(x - 24, y - 1.5, 15, 3); c.fillRect(x + 9, y - 1.5, 15, 3); c.beginPath(); c.arc(x, y, 3, 0, 2 * Math.PI); c.fill(); }
    // altimeter, feet: the long hand goes round once each 1,000 ft, the short once each 10,000
    { const x = cols[2], y = rows[0], ft = Math.max(0, S.p[1] * 3.281); face(x, y);
      for (let i = 0; i < 50; i++) tick(x, y, i / 50 * 2 * Math.PI, R - (i % 5 ? 5 : 10), R - 1, i % 5 ? 1.5 : 2.5);
      for (let i = 0; i < 10; i++) txt(String(i), x + Math.sin(i / 10 * 2 * Math.PI) * (R - 18), y - Math.cos(i / 10 * 2 * Math.PI) * (R - 18), 12);
      txt('FT', x, y + 15, 9, '#B9BEC2'); needle(x, y, ft / 10000 * 2 * Math.PI, R - 22, 4); needle(x, y, ft / 1000 * 2 * Math.PI, R - 6, 2.4); }
    // turn coordinator: the little aircraft banks with the rate of turn (the marks are a two-minute turn), the ball shows slip
    { const x = cols[0], y = rows[1]; face(x, y); const tr = G0.trate || 0, a = clamp(tr / 3, -1.6, 1.6) * 20 * Math.PI / 180;
      for (const s of [-1, 1]) { tick(x, y, s * (Math.PI / 2 - 20 * Math.PI / 180), R - 10, R - 2, 3); tick(x, y, s * Math.PI / 2, R - 10, R - 2, 3); txt(s < 0 ? 'L' : 'R', x + s * (R - 16), y + 18, 11); }
      c.save(); c.translate(x, y - 4); c.rotate(a); c.fillStyle = '#F6F4EF'; c.fillRect(-28, -2, 56, 4); c.beginPath(); c.arc(0, 0, 6, 0, 2 * Math.PI); c.fill(); c.fillRect(-1.5, -12, 3, 10); c.restore();
      c.fillStyle = '#0A0C0E'; c.strokeStyle = '#B9BEC2'; c.lineWidth = 1.5; c.beginPath(); c.ellipse(x, y + 26, 26, 8, 0, 0, 2 * Math.PI); c.fill(); c.stroke();
      c.fillStyle = '#E9E6DF'; c.beginPath(); c.arc(x + clamp(-(S.be || 0) * 120, -20, 20), y + 26, 6.5, 0, 2 * Math.PI); c.fill(); }
    // heading: a card that turns, under a fixed line at the top
    { const x = cols[1], y = rows[1]; face(x, y); c.save(); c.translate(x, y); c.rotate(-r.hdg * Math.PI / 180);
      for (let d = 0; d < 360; d += 5) { c.strokeStyle = '#F1EFEA'; c.lineWidth = d % 10 ? 1 : 2; c.beginPath(); c.moveTo(0, -(R - (d % 10 ? 5 : 9))); c.lineTo(0, -(R - 1)); c.stroke(); c.rotate(5 * Math.PI / 180); }
      for (let d = 0; d < 360; d += 30) { c.save(); c.rotate(d * Math.PI / 180); txt({ 0: 'N', 90: 'E', 180: 'S', 270: 'W' }[d] || String(d / 10), 0, -(R - 19), d % 90 ? 11 : 13, d % 90 ? '#F1EFEA' : '#F5A04A'); c.restore(); }
      c.restore(); c.fillStyle = '#F5A04A'; c.beginPath(); c.moveTo(x, y - R + 12); c.lineTo(x - 5, y - R + 2); c.lineTo(x + 5, y - R + 2); c.fill();
      c.strokeStyle = '#F6F4EF'; c.lineWidth = 2; c.beginPath(); c.moveTo(x, y - 14); c.lineTo(x, y + 14); c.moveTo(x - 12, y - 2); c.lineTo(x + 12, y - 2); c.moveTo(x - 5, y + 11); c.lineTo(x + 5, y + 11); c.stroke(); }
    // vertical speed, hundreds of feet a minute: level points left, up is clockwise
    { const x = cols[2], y = rows[1], fpm = r.vs * 196.85, A = (f) => (-90 + clamp(f / 2000, -1, 1) * 170) * Math.PI / 180; face(x, y);
      for (let f = -2000; f <= 2000; f += 100) tick(x, y, A(f), R - (f % 500 ? 5 : 10), R - 1, f % 500 ? 1.5 : 2.5);
      for (const f of [0, 500, 1000, 1500, -500, -1000, -1500]) txt(String(Math.abs(f / 100)), x + Math.sin(A(f)) * (R - 19), y - Math.cos(A(f)) * (R - 19), 11);
      txt('UP', x + 14, y - 14, 9, '#B9BEC2'); txt('DN', x + 14, y + 14, 9, '#B9BEC2'); needle(x, y, A(fpm), R - 6, 3); }
    // the radios, glowing green: original, generic frequencies
    { const x0 = X(-1), x1 = X(-17); c.fillStyle = '#121518'; c.fillRect(x0, 22, x1 - x0, 300);
      const row = (y, a, b) => { c.fillStyle = '#1E2327'; c.fillRect(x0 + 8, y, x1 - x0 - 16, 64); c.fillStyle = '#071008'; c.fillRect(x0 + 16, y + 12, x1 - x0 - 32, 30);
        c.textBaseline = 'middle'; c.font = '600 11px ' + FONT; c.fillStyle = '#4FB86A'; c.textAlign = 'left'; c.fillText(b, x0 + 20, y + 27);
        c.font = '600 20px ui-monospace, Menlo, monospace'; c.fillStyle = '#7CF29A'; c.textAlign = 'right'; c.fillText(a, x1 - 20, y + 27);
        for (const kx of [x0 + 26, x1 - 26]) { c.fillStyle = '#3A4046'; c.beginPath(); c.arc(kx, y + 54, 6, 0, 2 * Math.PI); c.fill(); } };
      row(34, '121.50', 'COM'); row(110, '110.30', 'NAV'); row(186, '7000', 'XPDR'); row(262, '--.-', 'GPS'); }
    // the engine: revolutions (from the throttle and the airflow), fuel, oil
    { const x = X(-30), y = rows[0], rpm = S.mode === 'fly' ? clamp(650 + 1750 * S.thr + 6 * (S.V || 0), 0, 2700) : 0, A = (v) => (-135 + v / 3000 * 270) * Math.PI / 180; face(x, y);
      arc(x, y, R - 3, A(2100), A(2700), 5, '#3FA34D'); tick(x, y, A(2700), R - 10, R, 3, '#D8352A');
      for (let v = 0; v <= 3000; v += 500) { tick(x, y, A(v), R - 9, R - 1, 2); txt(String(v / 100), x + Math.sin(A(v)) * (R - 20), y - Math.cos(A(v)) * (R - 20), 10); }
      txt('RPM', x, y + 18, 9, '#B9BEC2'); needle(x, y, A(rpm), R - 6, 3);
      const sm = (xx, yy, lab, v) => { c.fillStyle = '#0E1114'; c.fillRect(xx - 34, yy - 18, 68, 36); c.strokeStyle = '#5B636A'; c.lineWidth = 2; c.strokeRect(xx - 34, yy - 18, 68, 36);
        c.fillStyle = '#3FA34D'; c.fillRect(xx - 26, yy + 4, 52, 4); c.fillStyle = '#F6F4EF'; c.fillRect(xx - 26 + 52 * v - 2, yy - 4, 4, 14); txt(lab, xx, yy - 9, 9, '#B9BEC2'); };
      sm(X(-44), rows[0] - 26, 'FUEL L', 0.75); sm(X(-44), rows[0] + 22, 'FUEL R', 0.72); sm(X(-27), rows[1], 'OIL T', 0.45); sm(X(-44), rows[1], 'OIL P', 0.6); }
    // the flap positions beside the lever
    { const x = X(-24); for (const [i, lab] of [[0, '0°'], [1, '10°'], [2, '30°']]) txt(lab, x, Y(187 + i * 6), 13, Math.round(S.fl) === i ? '#F5A04A' : '#B9BEC2', 'left'); }
  }

  // Trees, in a fixed, pseudo-random scatter around the field and on the hills (never on the airfield): most are firs
  // (two cones, darker below), some are round, and each has its own size and shade of green. 1,400 are made; each
  // quality level draws the first so many, which are spread evenly because the order is random.
  const GREEN = ['#56764F', '#5E7F5A', '#4F6E4A', '#68875F', '#5A7A4C', '#6E8A58'];
  let TREES = null;
  // where the woods are: above 0.8. The shader (wd) has the same sum, and darkens the ground there.
  const woods = (x, z) => Math.sin(x * 0.0021 + 1.7) * Math.sin(z * 0.0024 - 0.6) + 0.45 * Math.sin(x * 0.0053 - z * 0.0041) + 0.25 * Math.sin(z * 0.0091 + x * 0.0037);
  function trees() {
    if (TREES) return TREES;
    let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const base = hex(GREEN[0]); TREES = [];
    while (TREES.length < 4200) {
      const wide = TREES.length >= 1400; let x = 300 + (rnd() - 0.5) * (wide ? 14000 : 5200), z = (rnd() - 0.5) * (wide ? 14000 : 5200); const wood = woods(x, z) > 0.8, keep = rnd(), hh = 7 + rnd() * 9, rr = 2 + rnd() * 2.4, col = hex(GREEN[Math.floor(rnd() * GREEN.length)]), round = rnd() < (wood ? 0.35 : 0.75);
      // most trees stand in the woods; in the fields, a few on their own and more in rows along the long hedges, where
      // the shader (land) draws them: the rows are 240 m apart, bent and turned the same way
      if (!wood && keep > 0.062) continue;
      if (!wood && keep > 0.015) for (let k = 0; k < 4; k++) { const gx = x + 28 * Math.sin(z * 0.0061 + 1), gy = 0.94 * (z + 28 * Math.sin(x * 0.0053)) - 0.34 * gx, d = Math.round(gy / 240) * 240 - gy; x -= 0.34 * d; z += 0.94 * d; }
      if (x > -760 && x < 1360 && z > -330 && z < 330 || Math.hypot(x - RWYS[1].c[0], z - RWYS[1].c[1]) < 950 || wide && Math.abs(x - 300) < 2600 && Math.abs(z) < 2600
        || Math.hypot(x - LAKE.c[0], z - LAKE.c[1]) < LAKE.r + 40 || Math.hypot(x - VILLAGE.c[0], z - VILLAGE.c[1]) < 420
        || scenery().roads.some((P) => distPoly(x, z, P) < 14) || distPoly(x, z, scenery().river) < 24 || PADS.some((A) => Math.hypot(x - A.c[0], z - A.c[1]) < 55)
        || [[CASTLE, 80], [MILL, 60], [bridge(), 60], [FARM, 45]].some(([L, d]) => Math.hypot(x - L.c[0], z - L.c[1]) < d)) continue;
      TREES.push({ x, y: ground(x, z), z, s: rr / 3, ys: round ? 1 : (hh / 11.5) / (rr / 3), tint: col.map((v, k) => v / base[k]), round });
    }
    // and some clumps round the large airport, clear of its buildings and of the way in
    { const RW = RWYS[2]; for (let g = 0; g < 46; g++) { const u = (rnd() - 0.5) * 5600, sd = rnd() < 0.5 ? -1 : 1, v = sd * (sd > 0 ? 620 + rnd() * 900 : 380 + rnd() * 1300);
      for (let k = 0; k < 9; k++) { const u1 = u + (rnd() - 0.5) * 130, v1 = v + (rnd() - 0.5) * 90, x = RW.c[0] + RW.dir[0] * u1 + RW.right[0] * v1, z = RW.c[1] + RW.dir[2] * u1 + RW.right[2] * v1;
        const hh = 7 + rnd() * 9, rr = 2 + rnd() * 2.4, col = hex(GREEN[Math.floor(rnd() * GREEN.length)]), round = rnd() < 0.6;
        if (Math.hypot(x - 300, z) > 10200) TREES.push({ x, y: ground(x, z), z, s: rr / 3, ys: round ? 1 : (hh / 11.5) / (rr / 3), tint: col.map((q, j) => q / base[j]), round }); } } }
    return TREES;
  }
  // one tree, in its own metres around the foot of its trunk: a fir 11.5 m tall and 3 m wide at the base, or a round
  // tree of the same width; the instance scales and tints it
  const TM = {};
  function treeMesh(round, far) {
    const key = (round ? 'r' : 'f') + (far ? 'x' : ''); if (TM[key]) return TM[key];
    const T = [], cc = (c) => hex(c);
    // the trunk, a thin square post
    const tq = (a, b, c, d) => { const n = norm(cross(sub(b, a), sub(c, a))); for (const v of [a, b, c, a, c, d]) T.push(...v, ...n, ...cc('#7A5E44'), ...cc('#7A5E44'), 0, 0, 0, 0, 0, 0, 0); };
    if (!far) for (let k = 0; k < 4; k++) { const a0 = k * Math.PI / 2 + Math.PI / 4, a1 = a0 + Math.PI / 2, r = 0.55, P = (a, y) => [r * Math.cos(a), y, r * Math.sin(a)]; tq(P(a0, -1), P(a1, -1), P(a1, 2.5), P(a0, 2.5)); }
    // the colours go from dark low down, where little light gets in, to bright at the top
    const lit = (c, y, y0, y1) => hex(c).map((v) => Math.min(255, v * (0.68 + 0.5 * clamp((y - y0) / (y1 - y0), 0, 1))));
    const triC = (a, b, c, na, nb, nc, f) => {
      if (dot(cross(sub(b, a), sub(c, a)), add(add(na, nb), nc)) < 0) { [b, c] = [c, b]; [nb, nc] = [nc, nb]; }
      [[a, na], [b, nb], [c, nc]].forEach(([v, n]) => { const k = f(v); T.push(...v, ...norm(n), ...k, ...k, 0, 0, 0, 0, 0, 0, 0); });
    };
    if (round) {
      // a broad crown of one large and two smaller lobes
      const lobe = (cx, cy, cz, R0, sy, seg, rings) => {
        const pt = (i, j) => { const th = i / seg * 2 * Math.PI, ph = -Math.PI / 2 + j / rings * Math.PI, n = [Math.cos(ph) * Math.cos(th), Math.sin(ph), Math.cos(ph) * Math.sin(th)]; return [[cx + R0 * n[0], cy + R0 * sy * n[1], cz + R0 * n[2]], [n[0], n[1] / sy, n[2]]]; };
        const f = (v) => lit(GREEN[0], v[1], 1.6, 9.2);
        for (let i = 0; i < seg; i++) for (let j = 0; j < rings; j++) {
          const [A, na] = pt(i, j), [B, nb] = pt(i + 1, j), [C3, nc] = pt(i + 1, j + 1), [D3, nd] = pt(i, j + 1);
          if (j > 0) triC(A, B, C3, na, nb, nc, f); if (j < rings - 1) triC(A, C3, D3, na, nc, nd, f);
        }
      };
      if (far) lobe(0.1, 5.4, -0.2, 3.7, 1, 5, 3); else { lobe(0, 5.6, 0, 3.3, 1.1, 7, 4); lobe(2.1, 4.6, 0.9, 2.1, 1, 5, 3); lobe(-1.6, 4.4, -1.7, 2.2, 1, 5, 3); }
    } else {
      // a fir: three skirts of branches, each narrower than the one below
      const f = (v) => lit(GREEN[0], v[1] + Math.hypot(v[0], v[2]) * 0.8, 1.8, 11.5);
      for (const [y0, h, r] of [[1.6, 5, 3], [4.2, 4.8, 2.3], [7, 4.5, 1.55]]) for (let k = 0, m = far ? 4 : 7; k < m; k++) {
        const a0 = k / m * 2 * Math.PI + y0, a1 = a0 + 2 * Math.PI / m, nA = [Math.cos(a0) * h, r, Math.sin(a0) * h], nB = [Math.cos(a1) * h, r, Math.sin(a1) * h];
        triC([r * Math.cos(a0), y0, r * Math.sin(a0)], [0, y0 + h, 0], [r * Math.cos(a1), y0, r * Math.sin(a1)], nA, add(nA, nB), nB, f);
      }
    }
    return (TM[key] = T);
  }

  // The world: hills with field patches, the grass runway with its markers, a hangar, a windsock, trees and clouds.
  function worldMesh(bake) {
    const T = [], WT = T;
    // kind 6 marks grass and 7 the mown runway, for the shader's ground pattern (the plane's hinges use 1 to 5)
    const tri = (a, b, c, col, back, kind) => {
      let n = norm(cross(sub(b, a), sub(c, a))); if (n[1] < 0 && !back) { n = mul(n, -1); [b, c] = [c, b]; }
      const cc = hex(col); for (const v of [a, b, c]) T.push(...v, ...n, ...cc, ...cc, kind || 0, 0, 0, 0, 0, 0, 0);
    };
    // a triangle with its own normal at each corner, for round, softly shaded shapes (tree tops, clouds)
    const triN = (a, b, c, na, nb, nc, col, kind) => {
      if (dot(cross(sub(b, a), sub(c, a)), add(add(na, nb), nc)) < 0) { [b, c] = [c, b]; [nb, nc] = [nc, nb]; }
      const cc = hex(col); [[a, na], [b, nb], [c, nc]].forEach(([v, n]) => T.push(...v, ...norm(n), ...cc, ...cc, kind || 0, 0, 0, 0, 0, 0, 0));
    };
    // a ball of radius r (squashed by sy), cut flat at height y0 if given, for round trees and cloud puffs
    const ball = (cx, cy, cz, r, sy, col, y0, seg = 8, rings = 5, kind = 0) => {
      const pt = (i, j) => { const th = i / seg * 2 * Math.PI, ph = -Math.PI / 2 + j / rings * Math.PI, n = [Math.cos(ph) * Math.cos(th), Math.sin(ph), Math.cos(ph) * Math.sin(th)];
        const y = cy + r * sy * n[1]; return [[cx + r * n[0], y0 != null ? Math.max(y0, y) : y, cz + r * n[2]], y0 != null && y <= y0 ? [n[0] * 0.3, -1, n[2] * 0.3] : [n[0], n[1] / sy, n[2]]]; };
      for (let i = 0; i < seg; i++) for (let j = 0; j < rings; j++) {
        const [A, na] = pt(i, j), [B, nb] = pt(i + 1, j), [C3, nc] = pt(i + 1, j + 1), [D3, nd] = pt(i, j + 1);
        if (j > 0) triN(A, B, C3, na, nb, nc, col, kind); if (j < rings - 1) triN(A, C3, D3, na, nc, nd, col, kind);
      }
    };
    const quad = (a, b, c, d, col, kind) => { tri(a, b, c, col, false, kind); tri(a, c, d, col, false, kind); };
    const box = (x0, x1, y0, y1, z0, z1, col, top) => {
      const P8 = (i) => [i & 1 ? x1 : x0, i & 2 ? y1 : y0, i & 4 ? z1 : z0];
      for (const [a, b, c, d] of [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]) {
        const A = P8(a), B = P8(b), C2 = P8(c), D = P8(d), ctr = [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2];
        const n = norm(cross(sub(B, A), sub(C2, A))), out = dot(n, sub(A, ctr)) > 0;
        const cc = hex(a === 2 && b === 3 && top ? top : col), nn = out ? n : mul(n, -1), vs = out ? [A, B, C2, A, C2, D] : [A, C2, B, A, D, C2];
        for (const v of vs) T.push(...v, ...nn, ...cc, ...cc, 0, 0, 0, 0, 0, 0, 0);
      }
    };
    // a far flat plain all round, then the hills on a 125 m grid, flat-shaded in patches of farmland
    const FAR = 40000, H2 = WORLD / 2, flat = (x0, x1, z0, z1) => quad([x0, -0.6, z0], [x0, -0.6, z1], [x1, -0.6, z1], [x1, -0.6, z0], '#A9BC8F', 6);
    flat(-FAR, 300 - H2, -FAR, FAR); flat(300 + H2, FAR, -FAR, FAR); flat(300 - H2, 300 + H2, -FAR, -H2); flat(300 - H2, 300 + H2, H2, FAR);
    const PATCH = ['#A9BE8E', '#9CB383', '#B5C597', '#C9C28E', '#A3B98B', '#B9C79B'];
    // the slope at each corner, so the light runs smoothly over the hills
    const GN = new Map(), gN = (x, z) => { const k = x * 1e5 + z; let n = GN.get(k); if (!n) GN.set(k, n = norm([ground(x - 60, z) - ground(x + 60, z), 120, ground(x, z - 60) - ground(x, z + 60)])); return n; };
    const cell = (x, z, D, pi) => {
      const P4 = [[x, z], [x + D, z], [x + D, z + D], [x, z + D]].map(([a, b]) => [a, ground(a, b), b]), hgt = (P4[0][1] + P4[2][1]) / 2;
      const col = woods(x + D / 2, z + D / 2) > 0.8 ? '#7F9A6E' : hgt > 120 ? '#B7C49A' : PATCH[(pi * 7 + (pi >> 2)) % PATCH.length];
      const cc = hex(col), N4 = P4.map((q) => gN(q[0], q[2]));
      for (const k of [0, 3, 2, 0, 2, 1]) T.push(...P4[k], ...N4[k], ...cc, ...cc, 6, 0, 0, 0, 0, 0, 0);
    };
    const IN = 4000, X0 = 300 - IN;
    for (let i = 0; i < 64; i++) for (let j = 0; j < 64; j++) cell(X0 + i * 125, -IN + j * 125, 125, Math.floor(i / 3) * 31 + Math.floor(j / 3) * 17);
    const OUT = WORLD / 2, M2 = OUT * 2 / 250;
    for (let i = 0; i < M2; i++) for (let j = 0; j < M2; j++) {
      const x = 300 - OUT + i * 250, z = -OUT + j * 250; if (x >= X0 && x < X0 + 2 * IN && z >= -IN && z < IN) continue;
      cell(x, z, 250, Math.floor(i / 2) * 31 + Math.floor(j / 2) * 17 + 5);
    }
    // where the fine and the coarse cells meet, a short skirt hides any gap between them
    for (let k = 0; k < 64; k++) for (const [ax, az, bx, bz] of [[X0 + k * 125, -IN, X0 + (k + 1) * 125, -IN], [X0 + k * 125, IN, X0 + (k + 1) * 125, IN], [X0, -IN + k * 125, X0, -IN + (k + 1) * 125], [X0 + 2 * IN, -IN + k * 125, X0 + 2 * IN, -IN + (k + 1) * 125]]) {
      const a = [ax, ground(ax, az), az], b = [bx, ground(bx, bz), bz];
      quad(a, b, [bx, b[1] - 25, bz], [ax, a[1] - 25, az], '#A3B98B', 6);
    }
    const ground1 = T.length;
    const castFrom2 = (s0, base) => { for (let i = s0; i < T.length; i += NF) { const v = T.slice(i, i + NF); v[14] = base; T.casters.push(...v); } };
    // ---- the runways: asphalt (kind 10) with white markings as a pilot sees them on the way in: edge lines, the
    // threshold's piano keys, the runway's number, touchdown bars, the aiming point and a dashed centre line; small
    // light fittings along the edges. Everything is laid out in a frame from a threshold: u along the landing
    // direction, v to the pilot's right.
    const R = (x0, x1, z0, z1, y, col, kind) => quad([x0, y, z0], [x0, y, z1], [x1, y, z1], [x1, y, z0], col, kind);
    const ASPH = '#5C6266', PAINT = '#ECECE4', YEL = '#E2B33C';
    const at = (T, dir, rt, u, v, y) => [T[0] + dir[0] * u + rt[0] * v, y, T[2] + dir[2] * u + rt[2] * v];
    // (long pieces in parts of at most 200 m, so that their depth stays exact)
    const OQ = (T, dir, rt, u0, u1, v0, v1, y, col, kind) => { const n = Math.max(1, Math.ceil(Math.abs(u1 - u0) / 200)), m = Math.max(1, Math.ceil(Math.abs(v1 - v0) / 200)), U = (i) => u0 + (u1 - u0) * i / n, V = (j) => v0 + (v1 - v0) * j / m;
      for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) OQ1(T, dir, rt, U(i), U(i + 1), V(j), V(j + 1), y, col, kind); };
    const OQ1 = (T, dir, rt, u0, u1, v0, v1, y, col, kind) => quad(at(T, dir, rt, u0, v0, y), at(T, dir, rt, u0, v1, y), at(T, dir, rt, u1, v1, y), at(T, dir, rt, u1, v0, y), col, kind);
    const OB = (T, dir, rt, u0, u1, v0, v1, y0, y1, col) => {
      const P = (u, v, y) => at(T, dir, rt, u, v, y), c = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]];
      for (let k = 0; k < 4; k++) { const [a, b] = [c[k], c[(k + 1) % 4]]; quad(P(a[0], a[1], y0), P(b[0], b[1], y0), P(b[0], b[1], y1), P(a[0], a[1], y1), col); }
      quad(P(u0, v0, y1), P(u1, v0, y1), P(u1, v1, y1), P(u0, v1, y1), col);
    };
    // paving whose vertices carry their place on the field (in ci) for the shader: kind 10.4 a runway, 10.2 concrete slabs, 7 mown grass
    const PV = (T0, dir, rt, u0, u1, v0, v1, col, kind, L = 0, y = 0.05) => { const s0 = T.length; OQ(T0, dir, rt, u0, u1, v0, v1, y, col, kind);
      for (let i = s0; i < T.length; i += NF) { const x = T[i] - T0[0], z = T[i + 2] - T0[2]; T[i + 9] = (x * dir[0] + z * dir[2]) * 255; T[i + 10] = (x * rt[0] + z * rt[2]) * 255; T[i + 11] = L * 255; } };
    // a flat triangle, and a quarter-circle line w wide round (cu, cv) with radius r, from angle a0 to a1
    const TRI = (T0, dir, rt, a, b, c, y, col, kind = 10) => tri(at(T0, dir, rt, a[0], a[1], y), at(T0, dir, rt, b[0], b[1], y), at(T0, dir, rt, c[0], c[1], y), col, false, kind);
    const ARC = (T0, dir, rt, cu, cv, r, a0, a1, w, col, y = 0.12) => { for (let k = 0; k < 8; k++) { const A = a0 + (a1 - a0) * k / 8, B = a0 + (a1 - a0) * (k + 1) / 8, q = (a, e) => at(T0, dir, rt, cu + Math.cos(a) * (r + e), cv + Math.sin(a) * (r + e), y); quad(q(A, -w / 2), q(A, w / 2), q(B, w / 2), q(B, -w / 2), col, 10); } };
    // where a taxiway meets another edge, paving fills the corner in a curve: the corner at (u, v), opening towards su, sv
    const FIL = (T0, dir, rt, u, v, su, sv, r, col = ASPH) => { for (let k = 0; k < 6; k++) { const q = (j) => { const a = j / 6 * Math.PI / 2; return [u + su * r * (1 - Math.sin(a)), v + sv * r * (1 - Math.cos(a))]; }; TRI(T0, dir, rt, [u, v], q(k), q(k + 1), 0.05, col); } };
    // the holding position before a runway: two solid lines on the side where one waits, two dashed ones towards the runway (t: 1 if the runway is at lower v)
    const HOLD = (T0, dir, rt, u0, u1, v, t) => { for (const e of [0.9, 1.8]) OQ(T0, dir, rt, u0, u1, v + t * e - 0.15, v + t * e + 0.15, 0.12, YEL, 10); for (const e of [0, -0.9]) for (let u = u0; u < u1 - 0.5; u += 1.8) OQ(T0, dir, rt, u, u + 0.9, v + t * e - 0.15, v + t * e + 0.15, 0.12, YEL, 10); };
    // a vehicle: a body, a cab and its windows; w its loads
    const VAN = (T0, dir, rt, u, v, len, col, cab = '#E9E6DF', tall = 2.2) => { OB(T0, dir, rt, u, u + len * 0.68, v - 1.1, v + 1.1, 0.5, tall, col); OB(T0, dir, rt, u + len * 0.7, u + len, v - 1.05, v + 1.05, 0.5, 1.9, cab); OB(T0, dir, rt, u + len * 0.8, u + len + 0.03, v - 0.95, v + 0.95, 1.15, 1.75, '#2B4A61'); OB(T0, dir, rt, u + 0.4, u + len - 0.4, v - 0.95, v + 0.95, 0.1, 0.5, '#2A2F33'); };
    // digits as seven bars (a top, b upper right, c lower right, d bottom, e lower left, f upper left, g middle), 9 m tall
    const SEG = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 7: 'abc', 9: 'abcdfg' };
    const digit = (T, dir, rt, u0, vc, ch) => {
      const bar = { a: [-1.8, 1.8, 8.1, 9], b: [0.9, 1.8, 4.5, 9], c: [0.9, 1.8, 0, 4.5], d: [-1.8, 1.8, 0, 0.9], e: [-1.8, -0.9, 0, 4.5], f: [-1.8, -0.9, 4.5, 9], g: [-1.8, 1.8, 4.05, 4.95] };
      for (const sname of SEG[ch]) { const [x0, x1, y0, y1] = bar[sname]; OQ(T, dir, rt, u0 + y0, u0 + y1, vc + x0, vc + x1, 0.13, PAINT, 10); }
    };
    for (const RW of RWYS) {
      const hw = RW.w / 2, L = RW.len;
      PV(RW.A, RW.dir, RW.right, 0, L, -hw, hw, ASPH, 10.4, L);
      if (!RW.big) PV(RW.A, RW.dir, RW.right, -40, L + 40, -hw - 22, hw + 22, '#B3C08F', 7, 0, 0.045);
      // the large runway has paved shoulders, and before each end a strip that stands up to the engines' blast, marked with yellow chevrons: not for landing on
      if (RW.big) { for (const s2 of [1, -1]) OQ(RW.A, RW.dir, RW.right, -60, L + 60, s2 * hw, s2 * (hw + 6), 0.05, '#777E80', 10);
        for (const e of [0, 1]) { const f = (d) => e ? L + d : -d, C = '#D2A63B'; OQ(RW.A, RW.dir, RW.right, f(0), f(60), -hw, hw, 0.05, '#6A7073', 10);
          for (const d of [6, 24, 42]) for (const s2 of [1, -1]) { const q = [[f(d), 0], [f(d + 1.6), 0], [f(d + 1.6 + 16), s2 * 16], [f(d + 16), s2 * 16]]; TRI(RW.A, RW.dir, RW.right, q[0], q[1], q[2], 0.12, C); TRI(RW.A, RW.dir, RW.right, q[0], q[2], q[3], 0.12, C); } } }
      for (const end of [0, 1]) {
        const T = end ? RW.B : RW.A, dir = end ? mul(RW.dir, -1) : RW.dir, rt = end ? mul(RW.right, -1) : RW.right, id = RW.ids[end];
        OQ(T, dir, rt, 0.5, 1.5, -hw + 1, hw - 1, 0.12, PAINT, 10);
        for (const v of RW.big ? [2.1, 5.1, 8.1, 11.1, 14.1, 17.1] : [2.1, 5.1, 8.1, 11.1]) for (const s2 of [1, -1]) OQ(T, dir, rt, 6, 36, s2 * v - 0.9, s2 * v + 0.9, 0.12, PAINT, 10);
        digit(T, dir, rt, 48, -2.6, id[0]); digit(T, dir, rt, 48, 2.6, id[1]);
        for (const s2 of [1, -1]) {
          for (const [u, ns] of RW.big ? [[150, 3], [450, 2], [600, 1]] : [[150, 2], [L * 0.5 - 60, 1]]) for (let k = 0; k < ns; k++) OQ(T, dir, rt, u, u + 18, s2 * (4.5 + k * 1.8) - 0.45, s2 * (4.5 + k * 1.8) + 0.45, 0.12, PAINT, 10);
          if (RW.big) OQ(T, dir, rt, 300, 350, s2 * 6, s2 * 13, 0.12, PAINT, 10); else OQ(T, dir, rt, 240, 270, s2 * 4.5, s2 * 8.5, 0.12, PAINT, 10);
        }
      }
      for (let u = 70; u + 30 < L - 70; u += 50) OQ(RW.A, RW.dir, RW.right, u, u + 30, -0.45, 0.45, 0.12, PAINT, 10);
      for (const s2 of [1, -1]) OQ(RW.A, RW.dir, RW.right, 0, L, s2 * (hw - 1.4), s2 * (hw - 0.5), 0.12, PAINT, 10);
      for (let u = 0; u <= L; u += 60) for (const s2 of [1, -1]) { const p = at(RW.A, RW.dir, RW.right, u, s2 * (hw + 1.5), 0); box(p[0] - 0.2, p[0] + 0.2, 0, 0.45, p[2] - 0.2, p[2] + 0.2, '#9AA4AA', '#F4EBC8'); }
    }
    // ---- the home field: a taxiway with its yellow centre line and holding point, the apron with three parking
    // stands, the hangar, a smaller one, the terminal with its glass front, the control tower, cars, and the windsock
    R(150, 170, -60, -15, 0.05, ASPH, 10); R(159.7, 160.3, -59, -24, 0.12, YEL, 10);
    const HO = [[0, 0, 0], [1, 0, 0], [0, 0, 1]]; for (const s2 of [-1, 1]) { FIL(...HO, 160 + s2 * 10, -15, s2, -1, 9); FIL(...HO, 160 + s2 * 10, -58, s2, 1, 9); for (const e of [9.2, 9.6]) R(160 + s2 * e - 0.1, 160 + s2 * e + 0.1, -49, -24, 0.12, YEL, 10); ARC(...HO, 160 + s2 * 14, -24, 14, s2 > 0 ? Math.PI : 0, Math.PI / 2, 0.5, YEL); }
    HOLD(...HO, 150.5, 169.5, -32, -1);
    PV(...HO, 110, 380, -100, -58, '#868D8F', 10.2); R(110, 380, -59.6, -58.8, 0.12, YEL, 10);
    for (const x of [205, 250, 295]) { R(x - 0.3, x + 0.3, -92, -60, 0.12, YEL, 10); R(x - 3, x + 3, -92.3, -91.7, 0.12, YEL, 10); }
    const cs0 = T.length; let fc0 = 0;
    box(140, 240, 0, 9, -140, -100, '#E9E2D3');
    for (const sg of [1, -1]) quad([140, 9, -120 + sg * 22], [240, 9, -120 + sg * 22], [240, 13, -120], [140, 13, -120], '#1C3A4F');
    box(141, 239, 0, 7.4, -100.25, -99.9, '#8E9CA5');
    for (let x = 151; x < 239; x += 11) box(x - 0.08, x + 0.08, 0, 7.4, -100.35, -100.2, '#6E7C85');
    box(70, 115, 0, 6, -135, -104, '#D9D3C4'); box(73, 112, 0, 5, -104.2, -103.9, '#8E9CA5');
    for (const sg of [1, -1]) quad([70, 6, -119.5 + sg * 16], [115, 6, -119.5 + sg * 16], [115, 8.5, -119.5], [70, 8.5, -119.5], '#7D4A35');
    // the terminal: a low building with a glass front to the apron, a darker band at the roof and a canopy over the door
    box(265, 345, 0, 7, -135, -104, '#E6E0D2', '#B8B2A4'); box(265, 345, 6.6, 7.4, -135.3, -103.7, '#9AA2A6');
    for (let x = 268; x < 342; x += 5) box(x, x + 4.2, 1, 5.6, -103.95, -103.8, '#2B4A61');
    box(296, 314, 3.4, 3.7, -103.8, -99, '#D5D0C4'); for (const x of [296.5, 313.5]) box(x - 0.15, x + 0.15, 0, 3.4, -99.3, -99, '#8E9CA5');
    // the tower: a shaft, the glass cab and its roof, and a mast
    box(352, 358, 0, 16, -129, -123, '#E6E0D2');
    box(350, 360, 16, 16.6, -131, -121, '#B8B2A4'); box(350.3, 359.7, 16.6, 19.6, -130.7, -121.3, '#2B4A61'); box(349.6, 360.4, 19.6, 20.3, -131.4, -120.6, '#9AA2A6');
    box(354.9, 355.1, 20.3, 25, -126.1, -125.9, '#8E9CA5');
    // by the apron: a fuel truck, a van, and signs at the holding point
    VAN(...HO, 322, -88, 7.5, '#D8D4C8'); VAN(...HO, 246, -96, 5, '#E9E6DF'); for (const x of [146, 172.4]) box(x, x + 1.6, 0.35, 1.1, -33, -32.7, '#A8322A');
    const homeCast = T.slice(cs0);
    // cars by the terminal
    let cs = 5; const cr2 = () => (cs = (cs * 16807) % 2147483647) / 2147483647;
    for (let k = 0; k < 9; k++) { const x = 270 + k * 8 + cr2() * 2, col = ['#B8462A', '#2B4A61', '#E9E6DF', '#5E6A72', '#3E6B4F'][Math.floor(cr2() * 5)];
      R(x - 3.2, x + 3.2, -153, -141, 0.05, ASPH, 10); box(x - 0.9, x + 0.9, 0.3, 1.45, -150.2, -145.8, col); box(x - 0.8, x + 0.8, 1.45, 1.95, -149.2, -146.6, col); }
    box(299.8, 300.2, 0, 6, -40.2, -39.8, '#8E9CA5');
    // ---- the second field: its apron, a hangar and a small office beside the runway's middle, and a windsock
    { const RW = RWYS[1], T = RW.A, dir = RW.dir, rt = RW.right;
      OQ(T, dir, rt, 520, 540, 15, 46, 0.05, ASPH, 10); PV(T, dir, rt, 460, 640, 46, 95, '#868D8F', 10.2); for (const s2 of [-1, 1]) { FIL(T, dir, rt, 530 + s2 * 10, 15, s2, 1, 9); FIL(T, dir, rt, 530 + s2 * 10, 46, s2, -1, 9); ARC(T, dir, rt, 530 + s2 * 14, 24, 14, s2 > 0 ? Math.PI : 0, s2 > 0 ? 1.5 * Math.PI : -0.5 * Math.PI, 0.5, YEL); }
      OQ(T, dir, rt, 529.7, 530.3, 24, 58, 0.12, YEL, 10); OQ(T, dir, rt, 470, 630, 57.7, 58.3, 0.12, YEL, 10); HOLD(T, dir, rt, 520.5, 539.5, 32, 1);
      for (const u of [562, 584, 606]) { OQ(T, dir, rt, u - 0.25, u + 0.25, 58, 84, 0.12, YEL, 10); OQ(T, dir, rt, u - 3, u + 3, 83.7, 84.3, 0.12, YEL, 10); } fc0 = WT.length;
      for (const [a, b] of [[478, 510], [542, 510]]) quad(at(T, dir, rt, a, 94, 7.9), at(T, dir, rt, a, 126, 7.9), at(T, dir, rt, b, 126, 11.5), at(T, dir, rt, b, 94, 11.5), '#7D4A35');
      for (const v of [95, 125]) tri(at(T, dir, rt, 480, v, 8), at(T, dir, rt, 540, v, 8), at(T, dir, rt, 510, v, 11.4), '#E9E2D3', true);
      for (let u = 491; u < 539; u += 10) OB(T, dir, rt, u - 0.1, u + 0.1, 94.5, 94.75, 0, 6.5, '#6E7C85'); OB(T, dir, rt, 568.5, 601.5, 98.5, 116.5, 4.5, 5, '#9AA2A6'); VAN(T, dir, rt, 618, 90, 5, '#E9E6DF');
      OB(T, dir, rt, 480, 540, 95, 125, 0, 8, '#E9E2D3'); OB(T, dir, rt, 481, 539, 94.7, 95, 0, 6.5, '#8E9CA5');
      OB(T, dir, rt, 570, 600, 100, 115, 0, 4.5, '#E6E0D2'); OB(T, dir, rt, 572, 598, 99.7, 100, 1, 3.6, '#2B4A61');
      OB(T, dir, rt, 650, 650.4, 60, 60.4, 0, 6, '#8E9CA5'); OB(T, dir, rt, 650.4, 653.5, 59.9, 60.5, 5, 5.8, ORANGE); }
    const farCast = WT.slice(fc0);
    // ---- the scenery: the lake and the river (water, kind 11), the roads, the village with its church
    { const SC = scenery();
      // the lake: a flat disc a little above the eased-down ground, its shore where the ground rises out of it
      const n = 64, cy = 0; for (let k = 0; k < n; k++) { const a0 = k / n * 2 * Math.PI, a1 = (k + 1) / n * 2 * Math.PI, r = LAKE.r + 320;
        tri([LAKE.c[0], cy, LAKE.c[1]], [LAKE.c[0] + Math.cos(a1) * r, cy, LAKE.c[1] + Math.sin(a1) * r], [LAKE.c[0] + Math.cos(a0) * r, cy, LAKE.c[1] + Math.sin(a0) * r], '#3E5B66', false, 11); }
      // a strip along a line, laid on the ground as drawn
      const ribbon = (P, w, col, kind, lift) => {
        const S2 = []; for (let i = 0; i + 1 < P.length; i++) { const [ax, az] = P[i], [bx, bz] = P[i + 1], L = Math.hypot(bx - ax, bz - az), m = Math.max(1, Math.ceil(L / 14));
          for (let k = 0; k < m; k++) S2.push([ax + (bx - ax) * k / m, az + (bz - az) * k / m]); } S2.push(P[P.length - 1]);
        const side = S2.map(([x, z], i) => { const [px, pz] = S2[Math.max(0, i - 1)], [qx, qz] = S2[Math.min(S2.length - 1, i + 1)], L = Math.hypot(qx - px, qz - pz) || 1, nx = -(qz - pz) / L * w / 2, nz = (qx - px) / L * w / 2;
          return [[x + nx, meshH(x + nx, z + nz) + lift, z + nz], [x - nx, meshH(x - nx, z - nz) + lift, z - nz]]; });
        for (let i = 0; i + 1 < side.length; i++) quad(side[i][0], side[i + 1][0], side[i + 1][1], side[i][1], col, kind);
      };
      ribbon(SC.river, 24, '#3E5B66', 11, 0.7);
      for (const P of SC.roads) ribbon(P, 7, '#6C7175', 10, 0.45);
      // houses: walls, a pitched roof along the house's length, and its two gables; all cast shadows
      const obox = (cx, cz, a, w, d, y0, y1, col) => { const ux = Math.cos(a), uz = Math.sin(a), P = (s, t, y) => [cx + ux * s * w / 2 - uz * t * d / 2, y, cz + uz * s * w / 2 + ux * t * d / 2];
        for (const [s0, t0, s1, t1] of [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]]) { const A = P(s0, t0, y0), B = P(s1, t1, y0), C2 = P(s1, t1, y1), D = P(s0, t0, y1);
          const nn = norm([(s0 + s1) * ux / 2 - (t0 + t1) * uz / 2, 0, (s0 + s1) * uz / 2 + (t0 + t1) * ux / 2]), cc = hex(col);
          for (const v of [A, B, C2, A, C2, D]) T.push(...v, ...nn, ...cc, ...cc, 0, 0, 0, 0, 0, 0, 0); }
        return P; };
      const house = (H, base) => { const top = base + H.h, P = obox(H.x, H.z, H.a, H.w, H.d, base, top, H.wall), rid = top + H.d * 0.42, o = 1.12;
        const Q = (s, t, y) => { const ux = Math.cos(H.a), uz = Math.sin(H.a); return [H.x + ux * s * H.w / 2 * 1.06 - uz * t * H.d / 2 * o, y, H.z + uz * s * H.w / 2 * 1.06 + ux * t * H.d / 2 * o]; };
        for (const t of [-1, 1]) quad(Q(-1, t, top - 0.3), Q(1, t, top - 0.3), Q(1, 0, rid), Q(-1, 0, rid), H.roof);
        for (const s of [-1, 1]) tri(P(s, -1, top), P(s, 1, top), P(s, 0, rid), H.wall, true); };
      const CS = T.casters = [], castFrom = (s0, base) => { for (let i = s0; i < T.length; i += NF) { const v = T.slice(i, i + NF); v[14] = base; CS.push(...v); } };
      for (const H of SC.houses) { const b = meshH(H.x, H.z), s0 = T.length; house(H, b - 1.5); castFrom(s0, b); }
      // the church: a nave with a steep roof, a square tower and its spire
      { const cx = VILLAGE.c[0] + 26, cz = VILLAGE.c[1] - 22, b = meshH(cx, cz), s0 = T.length;
        house({ x: cx, z: cz, a: 0.15, w: 24, d: 11, h: 8, wall: '#DDD6C6', roof: '#5F5B58' }, b - 1.5);
        const tx = cx - 14, tz = cz - 2; obox(tx, tz, 0.15, 6.5, 6.5, b - 1.5, b + 22, '#D6CFBE');
        const P = (s, t) => [tx + Math.cos(0.15) * s * 3.6 - Math.sin(0.15) * t * 3.6, b + 22, tz + Math.sin(0.15) * s * 3.6 + Math.cos(0.15) * t * 3.6], tip = [tx, b + 33, tz];
        for (const [s0b, t0, s1, t1] of [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]]) tri(P(s0b, t0), P(s1, t1), tip, '#4E5A5E', true);
        castFrom(s0, b); }
      landmarks({ T, triN, tri, ball, obox, house, castFrom });
      // the jetty on its posts, a lamp at its end, and the boathouse on the shore behind it
      { const { T: T0, dir, right: rt } = LANE, W = (u0, u1, v0, v1, y0, y1, col) => OB(T0, dir, rt, u0, u1, v0, v1, y0, y1, col), { u0, u1, v0, v1 } = JETTY; let s0 = T.length;
        for (let u = u0; u < u1; u += 2) W(u, Math.min(u1, u + 1.92), v0, v1, 0.92, 1.1, (u - u0) % 4 ? '#A48A67' : '#937856');
        for (let u = -14; u <= u1; u += 7) for (const v of [v0, v1 - 0.24]) W(u, u + 0.24, v, v + 0.24, -3, 1.55, '#6B553C');
        for (const v of [v0 + 0.25, v1 - 0.45]) W(u0, u1, v, v + 0.2, 0.72, 0.92, '#6B553C');
        W(u1 - 0.5, u1 - 0.38, v1 - 0.7, v1 - 0.58, 1.1, 3.6, '#5B6166'); W(u1 - 0.62, u1 - 0.26, v1 - 0.82, v1 - 0.46, 3.6, 3.95, '#F2E6BE'); castFrom(s0, 0);
        s0 = T.length; W(-45, -34, -71, -62, 0, 4.4, '#8C4A37'); W(-34, -33.9, -69.8, -63.2, 1.2, 4, '#3A4A54'); W(-34, -33.86, -66.6, -66.4, 1.2, 4, '#E9E2D3');
        const p = (u, v, y) => at(T0, dir, rt, u, v, y); for (const [a, b] of [[-61.4, -66.5], [-71.6, -66.5]]) quad(p(-45.6, a, 4.2), p(-33.2, a, 4.2), p(-33.2, b, 7.2), p(-45.6, b, 7.2), '#4E5A5E');
        for (const u of [-45, -34]) tri(p(u, -62, 4.4), p(u, -71, 4.4), p(u, -66.5, 7), '#8C4A37', true); castFrom(s0, 1.2); }
      for (const A of [homeCast, farCast]) for (let i = 0; i < A.length; i++) CS.push(A[i]);
      // ---- the large airport, in metres along runway 05 (u) and to its right (v): a parallel taxiway with its links, the apron with
      // its stands, the terminal with two piers and their boarding bridges, the tower, two hangars, a car park and the road
      { const RW = RWYS[2], T0 = RW.A, dir = RW.dir, rt = RW.right, F = (u0, u1, v0, v1, col, y = 0.05, kind = 10) => OQ(T0, dir, rt, u0, u1, v0, v1, y, col, kind), W = (u0, u1, v0, v1, y0, y1, col) => OB(T0, dir, rt, u0, u1, v0, v1, y0, y1, col), hw = RW.w / 2;
        // mown grass round the runway instead of fields, laid beside the paving, never under it
        PV(T0, dir, rt, -300, 2800, -150, 400, '#ACBD88', 7, 0, 0.045);
        // the taxiway, its links and their yellow lines: a centre line that curves into each link, and double lines at the edges
        F(0, 2500, 108, 131, ASPH); F(0, 2500, 119.2, 119.8, YEL, 0.12);
        const LK = [11.5, 811.5, 1511.5, 2488.5]; for (const s2 of [-1, 1]) for (const e of [10.4, 10.9]) { if (s2 > 0) { F(0, 672, 119.5 + e - 0.12, 119.5 + e + 0.12, YEL, 0.12); F(1662, 2500, 119.5 + e - 0.12, 119.5 + e + 0.12, YEL, 0.12); } else for (let k = 0; k < 3; k++) F(LK[k] + 27, LK[k + 1] - 27, 119.5 - e - 0.12, 119.5 - e + 0.12, YEL, 0.12); }
        for (const u of LK) { F(u - 11.5, u + 11.5, hw + 6, 108, ASPH); F(u - 0.3, u + 0.3, hw + 30, 92, YEL, 0.12); HOLD(T0, dir, rt, u - 11, u + 11, 78, 1);
          for (const s2 of [-1, 1]) { if (u + s2 * 30 < 0 || u + s2 * 30 > 2500) continue; FIL(T0, dir, rt, u + s2 * 11.5, 108, s2, -1, 15); FIL(T0, dir, rt, u + s2 * 11.5, hw + 6, s2, 1, 15);
            ARC(T0, dir, rt, u + s2 * 27.5, 92, 27.5, s2 > 0 ? Math.PI : 0, Math.PI / 2, 0.6, YEL); ARC(T0, dir, rt, u + s2 * 30, hw + 30, 30, s2 > 0 ? Math.PI : 0, s2 > 0 ? 1.5 * Math.PI : -0.5 * Math.PI, 0.6, YEL); }
          for (const e of [-1, 1]) { const g = u + e * 15.5; W(g - 1.8, g + 1.8, 80, 80.35, 0.35, 1.5, '#A8322A'); W(g - 1.1, g + 1.1, 80.35, 80.4, 0.65, 1.2, '#F2EEE6'); } }
        // the apron in concrete, with a taxi lane along the stands, a lead-in line to each stand, and the edge of the stands in white
        PV(T0, dir, rt, 860, 1660, 131, 330, '#A0A5A5', 10.2); F(872, 1648, 187.7, 188.3, YEL, 0.12); for (const u of [900, 1260, 1620]) F(u - 0.3, u + 0.3, 119.8, 188, YEL, 0.12);
        for (const [pu, e, pv] of [[1030, 1, 254], [1030, -1, 254], [1030, -1, 296], [1030, 1, 296], [1490, 1, 254], [1490, 1, 296], [1490, -1, 254], [1490, -1, 296]]) { const v = pv - e * 4.4, a = pu + e * 24, b = pu + e * 78; F(Math.min(a, b), Math.max(a, b), v - 0.3, v + 0.3, YEL, 0.12); F(Math.min(a, a + e * 0.6), Math.max(a, a + e * 0.6), v - 3, v + 3, YEL, 0.12); }
        for (const u of [952, 1108, 1412, 1568]) F(u - 0.3, u + 0.3, 188, 322, YEL, 0.12);
        for (const [u0, u1] of [[960, 1100], [1420, 1560]]) for (const v of [231, 275, 319]) F(u0, u1, v - 0.15, v + 0.15, '#DADCDA', 0.11);
        for (const u of [1190, 1330]) F(u - 0.25, u + 0.25, 205, 322, '#DADCDA', 0.11); for (const v of [205, 322]) F(1190, 1330, v - 0.25, v + 0.25, '#DADCDA', 0.11);
        for (let k = 0; k < 24; k++) W(-60 * (k % 12 + 1) - 0.2, -60 * (k % 12 + 1) + 0.2, (k < 12 ? -6 : 5.6), (k < 12 ? -5.6 : 6), 0, 0.5, '#9AA4AA');
        let s1 = T.length;
        // the terminal: a long hall with a glass front and a roof that overhangs, and two piers towards the apron
        W(960, 1560, 330, 372, 0, 15, '#E3DED2'); W(964, 1556, 329.7, 330, 1.5, 13.4, '#2B4A61'); for (let u = 976; u < 1556; u += 20) W(u - 0.3, u + 0.3, 329.4, 329.8, 0, 13.4, '#C9CCCC');
        W(952, 1568, 324, 378, 15, 16.2, '#9AA2A6'); W(1200, 1320, 334, 368, 16.2, 21, '#D9D3C4'); W(1204, 1316, 333.7, 334, 17, 20.2, '#2B4A61');
        for (const u of [1030, 1490]) { W(u - 11, u + 11, 236, 330, 4, 11, '#E3DED2'); W(u - 11.3, u + 11.3, 240, 326, 5.6, 9.4, '#2B4A61'); W(u - 12.5, u + 12.5, 234, 330, 11, 11.8, '#9AA2A6'); for (let v = 240; v < 330; v += 14) for (const e of [-9, 9]) W(u + e - 0.5, u + e + 0.5, v, v + 1, 0, 4, '#8E9CA5');
          for (const v of [254, 296]) for (const e of [-1, 1]) { const a = u + e * 11, b = u + e * 27; W(Math.min(a, b), Math.max(a, b), v - 1.6, v + 1.6, 3, 5.9, '#C4C8C9'); W(b - 2.2, b + 2.2, v - 2.4, v + 2.4, 2.7, 6.2, '#7C8890'); W(b - 0.5, b + 0.5, v - 0.5, v + 0.5, 0, 2.7, '#6E7C85'); } }
        // the tower: a tapering shaft in three parts, the glass cab, its roof and a mast
        W(1690, 1701, 345, 356, 0, 14, '#DAD4C6'); W(1691.5, 1699.5, 346.5, 354.5, 14, 30, '#E6E0D2'); W(1688, 1703, 343, 358, 30, 31.5, '#B8B2A4'); W(1688.8, 1702.2, 343.8, 357.2, 31.5, 36, '#2B4A61'); W(1687.6, 1703.4, 342.6, 358.4, 36, 37, '#9AA2A6'); W(1695.3, 1695.7, 350.3, 350.7, 37, 46, '#8E9CA5');
        // the hangars, their doors to the taxiway, with low pitched roofs
        for (const u of [560, 690]) { W(u, u + 100, 190, 262, 0, 17, '#DCD6C8'); W(u + 6, u + 94, 189.7, 190, 0, 14.5, '#8E9CA5'); for (let k = 1; k < 8; k++) W(u + 6 + k * 11 - 0.15, u + 6 + k * 11 + 0.15, 189.5, 189.75, 0, 14.5, '#6E7C85');
          for (const [a, b] of [[u - 2, u + 50], [u + 102, u + 50]]) quad(at(T0, dir, rt, a, 187, 16.8), at(T0, dir, rt, a, 265, 16.8), at(T0, dir, rt, b, 265, 22), at(T0, dir, rt, b, 187, 22), '#1C3A4F');
          for (const v of [190, 262]) tri(at(T0, dir, rt, u, v, 17), at(T0, dir, rt, u + 100, v, 17), at(T0, dir, rt, u + 50, v, 21.9), '#DCD6C8', true); }
        W(720, 720.4, -70, -69.6, 0, 6, '#8E9CA5'); W(720.4, 723.5, -70.1, -69.5, 5, 5.8, ORANGE); castFrom(s1, 0);
        // on the apron: loading trucks, tugs with their trains of carts, fuel trucks, a bus, and containers waiting by the terminal
        s1 = T.length; for (const [pu, e, pv] of [[1030, 1, 254], [1030, -1, 296], [1490, 1, 296], [1490, -1, 254], [1490, -1, 296]]) { const v = pv - e * 4.4, u = pu + e * 41; VAN(T0, dir, rt, u, v + e * 9, 8, '#E9E6DF', '#C8782E', 3.2); VAN(T0, dir, rt, u + e * 10, v - e * 13, 4, '#C8782E'); for (let k = 1; k < 4; k++) W(u + e * 10 - k * 3.6, u + e * 10 - k * 3.6 + 2.8, v - e * 13 - 0.8, v - e * 13 + 0.8, 0.4, 1.7, k % 2 ? '#8E9CA5' : '#5E6A72'); }
        VAN(T0, dir, rt, 1130, 196, 10, '#D8D4C8', '#E9E6DF', 2.9); VAN(T0, dir, rt, 1350, 196, 12, '#E9E6DF', '#E9E6DF', 2.9); for (let k = 0; k < 14; k++) { const u = 1200 + (k % 7) * 5, v = 308 + Math.floor(k / 7) * 5; W(u, u + 3, v, v + 1.6, 0.3, 1.9, ['#8E9CA5', '#B9C0C2', '#5E6A72'][k % 3]); }
        // masts with floodlights along the apron, the fire station with its red trucks, the fuel tanks, and the aerials that guide aircraft in beyond each end of the runway
        for (const u of [880, 1260, 1640]) { W(u - 0.35, u + 0.35, 322, 322.7, 0, 24, '#8E9CA5'); W(u - 3, u + 3, 321.2, 322, 23, 24.6, '#C4C8C9'); }
        W(420, 480, 150, 176, 0, 8, '#DCD6C8'); W(418, 482, 148.5, 177.5, 8, 8.8, '#9AA2A6'); W(466, 474, 176, 184, 0, 14, '#E6E0D2'); for (let k = 0; k < 4; k++) W(424 + k * 13, 434 + k * 13, 149.7, 150, 0, 5.6, '#A8322A'); for (const u of [428, 454]) { W(u, u + 7, 139, 141.8, 0.6, 3.1, '#B8332A'); W(u + 7.1, u + 9, 139, 141.8, 0.6, 2.7, '#B8332A'); W(u + 8, u + 9.04, 139.2, 141.6, 1.5, 2.5, '#2B4A61'); }
        for (const [u, v] of [[590, 330], [626, 330], [662, 330]]) { const n = 20, q = (k, y, r) => at(T0, dir, rt, u + Math.cos(k / n * 2 * Math.PI) * r, v + Math.sin(k / n * 2 * Math.PI) * r, y), nq = (k) => sub(q(k, 0, 1), at(T0, dir, rt, u, v, 0));
          for (let k = 0; k < n; k++) { const n0 = nq(k), n1 = nq(k + 1); triN(q(k, 0, 13), q(k + 1, 0, 13), q(k + 1, 11, 13), n0, n1, n1, '#E4E2DA'); triN(q(k, 0, 13), q(k + 1, 11, 13), q(k, 11, 13), n0, n1, n0, '#E4E2DA'); tri(q(k, 11, 13), q(k + 1, 11, 13), at(T0, dir, rt, u, v, 12.6), '#CFCDC4'); } }
        for (const e of [0, 1]) { const f = e ? 2500 + 300 : -300, g = e ? 1 : -1; for (let k = -6; k <= 6; k++) { W(f + g * 30, f + g * 30 + 0.3, k * 3 - 0.9, k * 3 + 0.9, 1.4, 2.3, ORANGE); W(f + g * 30, f + g * 30 + 0.2, k * 3 - 0.1, k * 3 + 0.1, 0, 1.4, '#8E9CA5'); } W(e ? 2200 : 296, e ? 2204 : 300, -128, -125, 0, 2.6, ORANGE); W(e ? 2196 : 303, e ? 2196.4 : 303.4, -126.7, -126.3, 0, 13, '#C8504A'); }
        castFrom(s1, 0);
        PV(T0, dir, rt, 550, 860, 131, 190, '#A0A5A5', 10.2); F(405, 495, 131, 150, '#8C9296');
        // the car park and the road behind the terminal
        F(900, 1720, 392, 400, '#6C7175'); F(1256, 1264, 378, 392, '#6C7175'); F(1256, 1264, 400, 760, '#6C7175'); F(980, 1230, 400, 470, ASPH); for (const v of [413, 433, 453]) for (let k = 0; k <= 22; k++) F(984 + k * 11, 984.15 + k * 11, v, v + 4.8, PAINT, 0.12);
        for (let k = 0; k < 66; k++) { if (cr2() < 0.3) continue; const u = 985 + (k % 22) * 11, v = 413 + Math.floor(k / 22) * 20, col = ['#B8462A', '#2B4A61', '#E9E6DF', '#5E6A72', '#3E6B4F'][Math.floor(cr2() * 5)]; W(u, u + 1.8, v, v + 4.4, 0.3, 1.2, col); W(u + 0.1, u + 1.7, v + 0.9, v + 3.5, 1.2, 1.75, col); } }
    }
    // ---- the helicopter pads: a concrete square, a white circle with an H, and small lights along the edge
    for (const A of PADS) {
      const { dir, rt } = padDir(A), T0 = [A.c[0], 0, A.c[1]], y = A.up ? padTop(A) : 0.05, yp = A.up ? y + 0.05 : 0.12, R0 = PAD_R, Q = (u0, u1, v0, v1) => OQ(T0, dir, rt, u0, u1, v0, v1, yp, PAINT, 10);
      PV(T0, dir, rt, -R0, R0, -R0, R0, '#7C8488', 10.2, 0, y);
      for (let k = 0; k < 6; k++) ARC(T0, dir, rt, 0, 0, 7.4, k * Math.PI / 3, (k + 1) * Math.PI / 3, 0.55, PAINT, yp);
      Q(-2.6, 2.6, -1.9, -1.15); Q(-2.6, 2.6, 1.15, 1.9); Q(-0.38, 0.38, -1.15, 1.15);
      for (const e of [-1, 1]) { Q(e * (R0 - 0.7) - 0.15, e * (R0 - 0.7) + 0.15, -R0 + 0.55, R0 - 0.55); Q(-R0 + 0.85, R0 - 0.85, e * (R0 - 0.7) - 0.15, e * (R0 - 0.7) + 0.15); }
      for (const [u, v] of padLights) OB(T0, dir, rt, u - 0.12, u + 0.12, v - 0.12, v + 0.12, A.up ? y : 0, (A.up ? y : 0) + 0.2, '#C9D0C4');
      if (A.up) { const n = 6, P = (k, e, out) => { const w = out ? R0 + BANK : R0, t = -w + 2 * w * k / n, [u, v] = [[w, t], [-w, t], [t, w], [t, -w]][e], q = at(T0, dir, rt, u, v, y); if (out) q[1] = meshH(q[0], q[2]) - 0.15; return q; }; // the banks, in grass
        for (let e = 0; e < 4; e++) for (let k = 0; k < n; k++) quad(P(k, e, false), P(k + 1, e, false), P(k + 1, e, true), P(k, e, true), '#A3B98B', 6); }
      if (A.sock) { const b = at(T0, dir, rt, -R0 - 6, R0 + 3, 0), h = meshH(b[0], b[2]); box(b[0] - 0.12, b[0] + 0.12, h - 0.5, h + 6, b[2] - 0.12, b[2] + 0.12, '#8E9CA5'); }
      // the small clinic beside the village's pad, with a covered way in and a car
      if (A.id === 'village') { const T1 = [T0[0] - rt[0] * 34, 0, T0[2] - rt[2] * 34]; let b = 1e9, t = -1e9; for (const u of [-16, 0, 16]) for (const v of [-9, 0, 9]) { const q = at(T1, dir, rt, u, v, 0), h = meshH(q[0], q[2]); b = Math.min(b, h); t = Math.max(t, h); }
        const s0 = T.length, W = (u0, u1, v0, v1, y0, y1, col) => OB(T1, dir, rt, u0, u1, v0, v1, t + y0, t + y1, col); W(-15, 15, -7, 7, b - t - 0.5, 4.4, '#EDEAE1'); W(-15.4, 15.4, -7.4, 7.4, 4.4, 4.9, '#9AA2A6'); W(-6, 6, -5, 3, 4.9, 6.3, '#D9DCDA');
        for (let k = 0; k < 7; k++) if (k !== 3) W(-13.4 + k * 4, -10.8 + k * 4, 6.95, 7.06, 1.2, 3, '#2B4A61'); W(-1.4, 1.4, 6.95, 7.08, 0, 2.8, '#2B4A61'); W(-2.6, 2.6, 7, 10.4, 3, 3.25, '#C9CCCC'); for (const u of [-2.4, 2.2]) W(u, u + 0.2, 10, 10.2, -0.6, 3, '#8E9CA5');
        castFrom2(s0, t); }
    }
    // what lies flat on the airports is painted in layers, one over the other in this order and without writing its depth, so
    // none can show through another, near or far: the ground, mown grass, paving, wear, paint, and then all that stands
    { const L = [[], [], [], [], []], pick = (y) => y < 0.047 ? 0 : y < 0.07 ? 1 : y < 0.1 ? 2 : 3;
      for (let i = ground1; i < T.length; i += 3 * NF) { const y = T[i + 1], flat = T[i + 4] > 0.99 && T[i + 12] !== 11 && y > 0.01 && y < 0.2 && T[i + NF + 1] === y && T[i + 2 * NF + 1] === y; const Q = L[flat ? pick(y) : 4]; for (let k = 0; k < 3 * NF; k++) Q.push(T[i + k]); }
      const parts = [ground1 / NF, ...L.map((q) => q.length / NF)]; T.length = ground1; for (const q of L) for (let i = 0; i < q.length; i++) T.push(q[i]); T.parts = parts; }
    // trees, when the device cannot draw them instanced: the first 260, baked into the world
    if (bake) for (const tr of trees().slice(0, 260)) {
      const M = tr.round ? treeMesh(true) : treeMesh(false);
      for (let v = 0; v < M.length; v += NF) {
        const P0 = [M[v] * tr.s + tr.x, M[v + 1] * tr.s * tr.ys + tr.y, M[v + 2] * tr.s + tr.z];
        T.push(...P0, M[v + 3], M[v + 4], M[v + 5], ...[6, 7, 8, 9, 10, 11].map((k) => M[v + k] * tr.tint[(k - 6) % 3]), 0, 0, 0, 0, 0, 0, 0);
      }
    }
    let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    // clouds, when the device cannot draw them instanced: the calm day's few, baked in (the weather keeps them)
    if (bake) for (let k = 0; k < 26; k++) {
      const x = 300 + (rnd() - 0.5) * 7000, z = (rnd() - 0.5) * 7000, y = 900 + rnd() * 500, sz = 70 + rnd() * 70, np = 3 + Math.floor(rnd() * 3);
      for (let m = 0; m < np; m++) {
        const ox = (m - (np - 1) / 2) * sz * 0.9 + (rnd() - 0.5) * sz * 0.4, oz = (rnd() - 0.5) * sz * 0.8, r = sz * (0.7 + rnd() * 0.5) * (m === Math.floor(np / 2) ? 1.25 : 1);
        ball(x + ox, y, z + oz, r, 0.62, '#FFFFFF', y, 10, 5, 8);
      }
    }
    return T;
  }

  // ---------------- the weather presets: how many clouds (of 420) and the height of their base and its spread (m),
  // a cloud deck (its height, or 0; seen from below it is a flat grey ceiling, so it has no puffs under it), the fog distance (m; one can see about 1.7 times as far), how grey the sky is,
  // how strong the sunlight, rain, and the wind (from, kt 10 m up, gusts). 'few' is the calm day the game began with.
  const WX = {
    clear: { n: 0, base: 1000, spread: 0, deck: 0, fog: 7500, ov: 0, sun: 1, rain: 0, wind: { from: 60, kt: 6 } },
    few: { n: 40, base: 900, spread: 500, deck: 0, fog: 6000, ov: 0, sun: 1, rain: 0, wind: null },
    scattered: { n: 110, base: 750, spread: 350, deck: 0, fog: 5200, ov: 0.12, sun: 0.95, rain: 0, wind: { from: 120, kt: 10 } },
    broken: { n: 260, base: 600, spread: 250, deck: 0, fog: 4200, ov: 0.4, sun: 0.75, rain: 0, wind: { from: 70, kt: 14, gust: 6 } },
    overcast: { n: 0, base: 470, spread: 30, deck: 520, fog: 3000, ov: 0.85, sun: 0.35, rain: 0, wind: { from: 40, kt: 12, gust: 4 } },
    rain: { n: 0, base: 370, spread: 30, deck: 420, fog: 1500, ov: 1, sun: 0.2, rain: 1, wind: { from: 110, kt: 16, gust: 10 } },
    mist: { n: 0, base: 300, spread: 20, deck: 340, fog: 1730, ov: 0.75, sun: 0.3, rain: 0, wind: null },
  };
  const WX_IDS = Object.keys(WX);
  // the clouds: three shapes of cluster, a few soft puffs each, flat underneath, about 100 m across; and 420 places
  // for them over the valley, in random order, so any number of them spreads evenly
  // The clouds are pictures that always face the camera: four heaps of round puffs, worked out once, pixel by pixel. In
  // the picture, red is how much sun a spot gets, green how high in the cloud it is, and alpha how thick the cloud is.
  const CW = 512, CH = 256;
  function cloudPics() {
    const out = new Uint8Array(CW * 2 * CH * 2 * 4); let seed = 77; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const H = new Float32Array(4096).map(() => rnd()), at = (x, y) => H[((y & 63) << 6) | (x & 63)];
    const ns = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const a = at(i, j), b = at(i, j + 1); return (a + (at(i + 1, j) - a) * u) * (1 - v) + (b + (at(i + 1, j + 1) - b) * u) * v; };
    const fb = (x, y) => ns(x, y) * 0.5 + ns(x * 2.1, y * 2.1 + 9) * 0.27 + ns(x * 4.3 + 5, y * 4.3) * 0.15 + ns(x * 8.9, y * 8.9 + 3) * 0.08;
    for (let q = 0; q < 4; q++) {
      // the puffs: big ones along the base, higher towards the middle, and small ones on top of them
      const P = [], base = 52, m = 6 + q % 3;
      for (let i = 0; i < m; i++) { const u = (i + 0.5) / m * 2 - 1, r = 34 + 34 * (1 - u * u) * (0.75 + rnd() * 0.5); P.push([256 + u * 168 + (rnd() - 0.5) * 24, base + r * 0.62, r, 0]); }
      for (let i = 0; i < 34; i++) { const b = P[Math.floor(rnd() * m)], a = rnd() * Math.PI, k = 0.6 + rnd() * 0.45; P.push([b[0] + Math.cos(a) * b[2] * k, b[1] + Math.sin(a) * b[2] * k, 11 + rnd() * 20, rnd() * 30]); }
      const T = new Float32Array(CW * CH), W = new Float32Array(CW * CH), NX = new Float32Array(CW * CH), NY = new Float32Array(CW * CH);
      for (const [cx, cy, r, z] of P) for (let y = Math.max(0, Math.floor(cy - r)); y < Math.min(CH, cy + r); y++) for (let x = Math.max(0, Math.floor(cx - r)); x < Math.min(CW, cx + r); x++) {
        const dx = (x - cx) / r, dy = (y - cy) / r, d = 1 - dx * dx - dy * dy; if (d <= 0) continue;
        const o = y * CW + x, w = d * Math.exp((Math.sqrt(d) * r + z) / 16); T[o] += d * (0.6 + r / 60); W[o] += w; NX[o] += w * dx; NY[o] += w * dy;
      }
      for (let y = 0; y < CH; y++) for (let x = 0; x < CW; x++) {
        // looked up a little to one side by noise, which frays the edges
        const n1 = fb(x / 26, y / 26), n2 = fb(x / 26 + 31, y / 26 + 17), sx = clamp(Math.round(x + (n1 - 0.5) * 46), 0, CW - 1), sy = clamp(Math.round(y + (n2 - 0.5) * 40), 0, CH - 1), o = sy * CW + sx;
        const w = W[o] || 1, nx = NX[o] / w, ny = NY[o] / w, flat = sstep(base - 16, base + 10, y + (n1 - 0.5) * 22), rimX = sstep(0, 26, x) * sstep(0, 26, CW - 1 - x) * sstep(0, 14, CH - 1 - y);
        const a = sstep(0.08, 0.95, T[o] * (0.62 + 0.75 * n2)) * flat * rimX, k = (((q >> 1) * CH + y) * CW * 2 + (q & 1) * CW + x) * 4;
        out[k] = 255 * clamp(0.5 + 0.42 * ny + 0.16 * nx + (n1 - 0.5) * 0.5, 0, 1); out[k + 1] = 255 * clamp((y - base + 12) / 120 + (n2 - 0.5) * 0.25, 0, 1); out[k + 2] = 0; out[k + 3] = 255 * a;
      }
    }
    return out;
  }
  let CLOUDS = null;
  function clouds() {
    if (CLOUDS) return CLOUDS;
    let seed = 23; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647; CLOUDS = [];
    for (let k = 0; k < 420; k++) CLOUDS.push({ x: 300 + rnd() * 9000, z: rnd() * 9000, s: 0.7 + rnd() * 0.7, j: rnd(), v: Math.floor(rnd() * 4) });
    return CLOUDS;
  }
  // a box of six faces, into T (for the windsock)
  function boxInto(T, x0, x1, y0, y1, z0, z1, col) {
    const P8 = (i) => [i & 1 ? x1 : x0, i & 2 ? y1 : y0, i & 4 ? z1 : z0], cc = hex(col), ctr = [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2];
    for (const [a, b, c, d] of [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]) {
      const A = P8(a), B = P8(b), C2 = P8(c), D = P8(d), n = norm(cross(sub(B, A), sub(C2, A))), out = dot(n, sub(A, ctr)) > 0;
      for (const v of out ? [A, B, C2, A, C2, D] : [A, C2, B, A, D, C2]) T.push(...v, ...(out ? n : mul(n, -1)), ...cc, ...cc, 0, 0, 0, 0, 0, 0, 0);
    }
  }
  // the windsock, in stripes, hanging from its pivot at the top of the pole; drawn turned by the wind
  // the castle, the windmill (without its sails, which turn: sailMesh) and the bridge with its farm
  function landmarks({ T, triN, tri, ball, obox, house, castFrom }) {
    built(); const V = (p, y) => [p[0], y, p[1]], shade = (col, k) => '#' + hex(col).map((v) => Math.round(clamp(v * (v <= 1 ? 255 : 1) * k, 0, 255)).toString(16).padStart(2, '0')).join('');
    let sd = 5; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
    const face = (a, b, c, d, na, nb, col) => { triN(a, b, c, na, nb, nb, col); triN(a, c, d, na, nb, na, col); }, lvl = (a, b, c, d, y, col) => face(a, b, c, d, [0, y, 0], [0, y, 0], col);
    // a wall in n pieces along a line or a circle: at(k, o) is its line, o metres to the side; nm(k) points to that side. Each piece has a top and a foot at both its ends
    const wall = (n, at, nm, w0, w1, top, foot, col, cap) => {
      for (let k = 0; k < n; k++) {
        const c = typeof col === 'function' ? col(k) : col, n0 = nm(k), n1 = nm(k + 1), m = (v) => mul(v, -1), t0 = top(k, 0), t1 = top(k, 1), f0 = foot(k, 0), f1 = foot(k, 1);
        const A = (e, o, y) => V(at(k + e, o), y), al = norm(sub(A(1, w0, 0), A(0, w0, 0)));
        face(A(0, w1, f0), A(1, w1, f1), A(1, w1, t1), A(0, w1, t0), n0, n1, c); face(A(0, w0, f0), A(1, w0, f1), A(1, w0, t1), A(0, w0, t0), m(n0), m(n1), c);
        lvl(A(0, w0, t0), A(1, w0, t1), A(1, w1, t1), A(0, w1, t0), 1, cap || shade(c, 1.07));
        if (f0 > foot.base || f1 > foot.base) lvl(A(0, w0, f0), A(1, w0, f1), A(1, w1, f1), A(0, w1, f0), -1, shade(c, 0.8));
        // the ends that stand free, or stand above the piece beside them
        const lo = k ? top(k - 1, 1) : nm.closed ? top(n - 1, 1) : f0, hi = k < n - 1 ? top(k + 1, 0) : nm.closed ? top(0, 0) : f1;
        if (t0 > lo + 0.01) face(A(0, w0, lo), A(0, w1, lo), A(0, w1, t0), A(0, w0, t0), m(al), m(al), c); if (t1 > hi + 0.01) face(A(1, w0, hi), A(1, w1, hi), A(1, w1, t1), A(1, w0, t1), al, al, c);
      } };
    const flatFoot = (y) => Object.assign(() => y, { base: y });
    const ring = (c, r, th, n, top, y0, col) => { const f = (k) => [Math.cos(k / n * 2 * Math.PI), Math.sin(k / n * 2 * Math.PI)];
      wall(n, (k, o) => { const q = f(k); return [c[0] + q[0] * (r + o), c[1] + q[1] * (r + o)]; }, Object.assign((k) => { const q = f(k); return [q[0], 0, q[1]]; }, { closed: true }), -th, 0, top, flatFoot(y0), col); };
    const disc = (c, r, y, n, col) => { for (let k = 0; k < n; k++) { const q = (j) => [c[0] + Math.cos(j / n * 2 * Math.PI) * r, y, c[1] + Math.sin(j / n * 2 * Math.PI) * r]; triN([c[0], y, c[1]], q(k), q(k + 1), [0, 1, 0], [0, 1, 0], [0, 1, 0], col); } };
    const cone = (c, r0, r1, y0, y1, n, col) => { const s = (r0 - r1) / (y1 - y0); for (let k = 0; k < n; k++) { const q = (j) => [Math.cos(j / n * 2 * Math.PI), Math.sin(j / n * 2 * Math.PI)], a = q(k), b = q(k + 1), p = (u, r, y) => [c[0] + u[0] * r, y, c[1] + u[1] * r]; face(p(a, r0, y0), p(b, r0, y0), p(b, r1, y1), p(a, r1, y1), [a[0], s, a[1]], [b[0], s, b[1]], col); } };
    // a block standing at an angle, with its top (obox has the four sides)
    const block = (c, a, w, d, y0, y1, col, cap) => { const p = obox(c[0], c[1], a, w, d, y0, y1, col); lvl(p(-1, -1, y1), p(1, -1, y1), p(1, 1, y1), p(-1, 1, y1), 1, cap || col); };
    // a wall between two places in a building's own axes
    const line = (L, [u0, v0, u1, v1], n, w, top, foot, col, cap) => { const l = Math.hypot(u1 - u0, v1 - v0), d = [(u1 - u0) / l, (v1 - v0) / l], o0 = local({ c: [0, 0], a: L.a }, -d[1], d[0]);
      wall(n, (k, o) => local(L, u0 + d[0] * l * k / n - d[1] * o, v0 + d[1] * l * k / n + d[0] * o), () => [o0[0], 0, o0[1]], -w, w, top, foot, col, cap); };
    let s0 = T.length;
    // ---- the castle: grey stone, each piece a little lighter or darker than the next
    { const L = CASTLE, b = L.b, y0 = b - 3, tones = ['#C6BFB0', '#BFB8A9', '#CBC4B5', '#BAB3A4'], tone = () => tones[Math.floor(rnd() * 4)], stone = (k) => tones[(k >> 1) * 7 % 4], teeth = (h) => (k) => b + h - (k % 4 < 2 ? 0 : 1.3);
      TOWERS.forEach(([u, v, r, h], i) => { const c = local(L, u, v), n = i === 0 ? 32 : i === 1 ? 24 : 16;
        // the second tower has lost its top: what is left of it is uneven
        const jag = [0, 0.4, 0.4, -0.8, -2.2, -2.2, -4, -5.2, -5.6, -5, -5, -3.4, -2, -2.4, -1, -1, 0.2, 0.2, -0.6, -0.6, 0.6, 0.6, 0, 0];
        ring(c, r, 1.1, n, i === 1 ? (k) => b + h + jag[k] : teeth(h), y0, stone); disc(c, r - 1, b + (i === 1 ? 6 : h - 2.1), n, i === 1 ? '#7F7A6C' : '#8E8778');
        if (i < 2) for (const [a, y] of [[0.5, 5], [2.1, 8.5], [3.7, 5.5], [5.2, 9.5], [1.2, 14], [4.4, 15], [0, 19], [2.9, 18.5]]) if (y < h - 5.5 - i * 3) block([c[0] + Math.cos(a) * (r + 0.02), c[1] + Math.sin(a) * (r + 0.02)], a, 0.16, 0.55, b + y, b + y + 1.9, '#38352F'); });
      // a band of stone that stands out under the great tower's top
      { const c = local(L, -23, -17); ring(c, 7, 0.5, 32, () => b + 21.4, b + 20.7, '#A0988A'); }
      for (const w of WALLS) { const n = w[5] ? w[5].length : 2 * Math.round(Math.hypot(w[2] - w[0], w[3] - w[1]) / 3.2); line(L, w, n, 1.1, w[5] ? (k) => b + Math.max(0.5, w[4] * w[5][k]) : (k) => b + w[4] - (k % 2 ? 1.2 : 0), flatFoot(y0), w[5] ? tone : (k) => tones[(k * 5 + 1) % 4]); }
      // the gate: a wall between its two towers with a round-headed opening through it
      { const n = 16, R = 1.7, hh = 5.2, f = Object.assign((k, e) => { const s = Math.abs(-2.6 + 5.2 * (k + e) / n); return b + (s < R ? hh - R + Math.sqrt(R * R - s * s) : y0 - b); }, { base: y0 }), out = Object.assign((k, e) => { const s0 = Math.abs(-2.6 + 5.2 * k / n), s1 = Math.abs(-2.6 + 5.2 * (k + 1) / n); return Math.max(s0, s1) < R + 0.05 ? Math.max(f(k, e), b + hh - R) : y0; }, { base: y0 });
        line(L, [-2.6, 17.4, 2.6, 17.4], n, 1.2, () => b + 9.4, out, '#ABA393'); }
      // stones that fell from the broken wall, in the grass
      for (let k = 0; k < 22; k++) { const v = -9 + rnd() * 21, u = 23 + (rnd() - 0.35) * 11, w = 0.7 + rnd() * 1.5, c = local(L, u, v), y = meshH(...c); block(c, rnd() * 3, w, w * (0.6 + rnd() * 0.4), y - 0.5, y + 0.3 + rnd() * 0.8, tone()); }
      castFrom(s0, b); }
    // ---- the windmill: a white tower that narrows, on a foot of stone, with a dark cap that holds the axle; and the miller's house
    { s0 = T.length; const L = MILL, b = L.b, c = L.c, on = (a, y, w, h, col) => { const r = 4.05 - 1.05 * (y - 1.6) / 11.4 + 0.02; block([c[0] + Math.cos(L.a + a) * r, c[1] + Math.sin(L.a + a) * r], L.a + a, 0.24, w, b + y, b + y + h, col); };
      cone(c, 4.7, 4.5, b - 3, b + 1.6, 28, '#A59D8E'); cone(c, 4.5, 4.05, b + 1.6, b + 1.75, 28, '#BBB3A3'); cone(c, 4.05, 3, b + 1.75, b + 13, 28, '#F1EEE6'); cone(c, 3.4, 3.4, b + 12.9, b + 13.5, 28, '#5A4A3C'); ball(c[0], b + 13.5, c[1], 3.4, 1.05, '#6A5848', b + 13.5, 20, 10);
      on(2.4, 1.7, 1.2, 2.3, '#6B4A32'); for (const [a, y] of [[0.5, 6], [2.4, 6.4], [4.2, 6], [2.4, 9.8], [5.4, 9.6]]) on(a, y, 0.8, 1.2, '#35424A');
      { const h = L.hub, d = [Math.cos(L.a), Math.sin(L.a)], y = b + 14.2; block([c[0] + d[0] * 3.2, c[1] + d[1] * 3.2], L.a, 2.2, 0.6, y - 0.3, y + 0.3, '#4A3D32'); }
      const hc = local(L, -14, 15), hb = meshH(...hc); house({ x: hc[0], z: hc[1], a: L.a + 0.3, w: 11, d: 7.5, h: 3.6, wall: '#EDE6D6', roof: '#9E4A35' }, hb - 1.5); castFrom(s0, b); }
    // ---- the bridge: three arches of stone, a low wall on each side of the road, and rounded feet that part the water
    { s0 = T.length; const B = bridge(), n = 76, sAt = (k) => -BR0 + 2 * BR0 * k / n, y0 = B.y - 3, spring = B.y - 0.5;
      const under = (s) => { for (const [m, h, H] of B.arches) if (Math.abs(s - m) <= h + 1e-6) return spring + H * Math.sqrt(Math.max(0, 1 - ((s - m) / h) ** 2)); return y0; };
      const foot = Object.assign((k, e) => { const a = sAt(k), m = under((a + sAt(k + 1)) / 2); return m === y0 ? Math.min(y0, meshH(...B.at(a, 0)) - 2) : under(sAt(k + e)); }, { base: spring - 0.01 }), nm = () => [B.t[0], 0, B.t[1]], stone = (k) => ['#C9C0AE', '#C4BBA9', '#CDC4B2'][k * 5 % 3];
      wall(n, (k, o) => B.at(sAt(k), o), nm, -B.w, B.w, (k, e) => B.deck(sAt(k + e)), foot, stone, '#8F8A7D');
      for (const e of [-1, 1]) wall(38, (k, o) => B.at(-BR0 + 2 * BR0 * k / 38, o), nm, e > 0 ? B.w - 0.4 : -B.w, e > 0 ? B.w : 0.4 - B.w, (k, q) => B.deck(-BR0 + 2 * BR0 * (k + q) / 38) + 0.95, Object.assign((k, q) => B.deck(-BR0 + 2 * BR0 * (k + q) / 38) - 0.2, { base: 1e9 }), '#D2C9B7');
      for (const s of [-7.5, 7.5]) for (const e of [-1, 1]) { const c = B.at(s, e * B.w); cone(c, 1.35, 1.35, y0, B.y + 1.5, 14, '#A89E8A'); cone(c, 1.35, 0.1, B.y + 1.5, B.y + 2.6, 14, '#B8AE9A'); }
      castFrom(s0, B.y); }
    // the farm at the end of the road: a house and a long barn
    { s0 = T.length; const h = local(FARM, 0, -14), q = local(FARM, 10, 14), hb = meshH(...h), qb = meshH(...q);
      house({ x: h[0], z: h[1], a: FARM.a, w: 12, d: 8, h: 4.6, wall: '#EDE6D6', roof: '#9E4A35' }, hb - 1.5); house({ x: q[0], z: q[1], a: FARM.a, w: 24, d: 11, h: 5, wall: '#8C5A3E', roof: '#6E6A66' }, qb - 1.5); castFrom(s0, Math.min(hb, qb)); }
  }
  // the windmill's four sails, round their axle (x points forward): on each a long beam with a wooden frame and cloth on one side of it
  function sailMesh() {
    const T = [], R = MILL.R, one = []; boxInto(T, -0.9, 0.35, -0.42, 0.42, -0.42, 0.42, '#4A3D32');
    boxInto(one, -0.12, 0.12, 0.3, R, -0.13, 0.13, '#5A4A3C'); boxInto(one, -0.1, -0.05, 1.9, R - 0.1, 0.13, 1.75, '#F4EFE2'); boxInto(one, -0.1, -0.05, 1.9, R - 0.1, -0.65, -0.13, '#F4EFE2');
    for (const z of [-0.7, 1.7]) boxInto(one, -0.07, 0.07, 1.8, R, z, z + 0.12, '#6A5848'); for (let k = 0; k < 7; k++) { const y = 1.8 + k * (R - 1.92) / 6; boxInto(one, -0.05, 0.08, y, y + 0.12, -0.7, 1.82, '#6A5848'); }
    for (let q = 0; q < 4; q++) { const c = Math.round(Math.cos(q * Math.PI / 2)), s = Math.round(Math.sin(q * Math.PI / 2)); for (let i = 0; i < one.length; i += NF) { const v = one.slice(i, i + NF); for (const o of [0, 3]) { const y = v[o + 1], z = v[o + 2]; v[o + 1] = c * y - s * z; v[o + 2] = s * y + c * z; } T.push(...v); } }
    return T;
  }
  function sockMesh() { const T = []; for (let k = 0; k < 5; k++) boxInto(T, k * 0.9, 1 + k * 0.9, -0.8 - k * 0.07, -k * 0.04, -0.4 + k * 0.07, 0.4 - k * 0.07, k % 2 ? '#FFFFFF' : '#E07B2A'); return T; }
  const SOCK = [300, 6, -40];
  // the fields' own triangles round a place once more, so that a patch of real grass (kind 13) lies exactly on them
  function grassPatch(c) {
    const out = []; const seen = new Set(), up = (x, z) => norm([ground(x - 60, z) - ground(x + 60, z), 120, ground(x, z - 60) - ground(x, z + 60)]);
      for (let a = -200; a <= 200; a += 50) for (let b = -200; b <= 200; b += 50) { const x = c[0] + a, z = c[1] + b, inn = x >= -3700 && x < 4300 && z >= -4000 && z < 4000, D = inn ? 125 : 250, x0 = inn ? -3700 : 300 - WORLD / 2, z0 = inn ? -4000 : -WORLD / 2, cx = x0 + Math.floor((x - x0) / D) * D, cz = z0 + Math.floor((z - z0) / D) * D, k = cx + ',' + cz;
        if (seen.has(k)) continue; seen.add(k); const Q = [[cx, cz], [cx + D, cz], [cx + D, cz + D], [cx, cz + D]].map(([u, v]) => [[u, ground(u, v), v], up(u, v)]);
        for (const i of [0, 3, 2, 0, 2, 1]) out.push(...Q[i][0], ...Q[i][1], 140, 165, 95, 140, 165, 95, 13, 0, 0, 0, 0, 0, 0); }
    return out;
  }
  function bloomMesh() {
    const PI = Math.PI; const bloom = []; { const pt = (p, col) => bloom.push(...p, 0, 1, 0, ...col, ...col, 12, 0, 0, 0, 0, 0, 0), h = 0.24; for (let k = 0; k < 6; k++) { const a = k / 3 * PI; for (const d of [0, 0.75]) pt(d ? [Math.cos(a + (d - 0.37)) * 0.042, h + 0.008, Math.sin(a + (d - 0.37)) * 0.042] : [0, h, 0], [250, 250, 246]); pt([Math.cos(a - 0.37) * 0.042, h + 0.008, Math.sin(a - 0.37) * 0.042], [250, 250, 246]); } for (const s of [0, 1]) { pt([0, h, 0], [120, 160, 90]); pt([s ? 0.004 : 0, 0, s ? 0 : 0.004], [120, 160, 90]); pt([s ? -0.004 : 0, 0, s ? 0 : -0.004], [120, 160, 90]); } } return bloom;
  }
  // a van: a rounded body, windows, wheels, lamps (x ahead, on its wheels)
  function vanMesh() {
    const V = MEADOW.van, PI = Math.PI, l = V.l / 2 - 0.05, w = V.w / 2 - 0.02, prof = [[-l, 0.45, 1.9], [-l + 0.06, 0.36, 2.0], [-l + 0.3, 0.34, 2.06], [0.4, 0.34, 2.08], [0.9, 0.34, 2.02], [1.18, 0.34, 1.86], [1.62, 0.34, 1.32], [1.72, 0.34, 1.2], [l - 0.25, 0.36, 1.04], [l - 0.06, 0.4, 0.9], [l, 0.48, 0.74]], sec = (x) => { let i = 1; while (i < prof.length - 1 && prof[i][0] < x) i++; const a = prof[i - 1], b = prof[i], u = clamp((x - a[0]) / (b[0] - a[0]), 0, 1); return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]; }, wide = (y) => w * (y > 1.15 ? 1 - 0.13 * (y - 1.15) / 0.9 : 1);
      return airPart(({ grid, cap, box, bar, wheel, T }) => { const e = (v) => Math.sign(v) * Math.pow(Math.abs(v), 0.22), ring = (x) => { const [b, t] = sec(x), q = Math.min(1, 0.9 + (l - Math.abs(x)) * 0.8); return Array.from({ length: 36 }, (_, k) => { const a = k / 18 * PI, y = (t + b) / 2 + (t - b) / 2 * e(Math.sin(a)); return [x, y, wide(y) * q * e(Math.cos(a))]; }); };
        const X = [...new Set([...prof.map((p) => p[0]), ...Array.from({ length: 24 }, (_, i) => -l + 2 * l * i / 23)])].sort((a, b) => a - b), G = X.map(ring); grid(G, (p) => p[1] < 0.55 ? '#4A555D' : '#E9ECEA', undefined, true, (i) => { const [b, t] = sec(X[i]); return [X[i], (b + t) / 2, 0]; }); cap(G[0], '#E9ECEA', [-1, 0, 0]); cap(G[G.length - 1], '#D5DADB', [1, 0, 0]);
        const pane = (P0) => { const c = norm(cross(sub(P0[1], P0[0]), sub(P0[2], P0[0]))), o = dot(c, sub(P0[0], [0, 1.1, 0])) < 0 ? mul(c, -1) : c, Q = P0.map((p) => add(p, mul(o, 0.012))); grid([[Q[0], Q[1]], [Q[3], Q[2]]], '#2E4250', undefined, false, () => [0, 1.1, 0]); };
        { const y0 = sec(1.24)[1], y1 = sec(1.58)[1]; pane([[1.24, y0, -0.72], [1.24, y0, 0.72], [1.58, y1, 0.8], [1.58, y1, -0.8]]); }
        for (const s of [1, -1]) { const z = (y) => s * (wide(y) + 0.004); pane([[0.1, 1.22, z(1.22)], [1.42, 1.22, z(1.22)], [1.02, 1.74, z(1.74)], [0.1, 1.74, z(1.74)]]); for (const x of [0.02, -1.25]) bar([[x, 0.62, z(0.62)], [x, 1.8, z(1.8)]], 0.007, '#9AA5AC', 4); bar([[-2.1, 1.0, z(1)], [1.5, 1.0, z(1)]], 0.008, '#C9CFD1', 4); box(l - 0.1, l + 0.01, 0.68, 0.82, s > 0 ? 0.52 : -0.78, s > 0 ? 0.78 : -0.52, '#F6F1D8'); box(-l - 0.012, -l + 0.05, 0.9, 1.25, s > 0 ? 0.68 : -0.82, s > 0 ? 0.82 : -0.68, '#B8402F'); }
        pane([[-l - 0.004, 1.25, -0.6], [-l - 0.004, 1.25, 0.6], [-l - 0.004, 1.72, 0.56], [-l - 0.004, 1.72, -0.56]]);
        for (const x of [-1.45, 1.4]) for (const s of [1, -1]) { const i0 = T.length; wheel(x, 0.33, 0.33, 0.2); for (let i = i0; i < T.length; i += NF) T[i + 2] += s * (w - 0.06); } });
  }
  // ---------------- the drone's meadow, made the first time the drone is flown: its ground, and what stands on it. ground: the fields' own
  // triangles once more, so that the grass lies exactly on them; things: all that stands still; cast: the same for the shadows; wires;
  // grass and flowers: tufts, more of them near the mat; man: the pilot, drawn turned towards the drone
  function meadowMesh() {
    const M = MEADOW, ground2 = [], things = [], cast = [], wires = [];
    ground2.push(...grassPatch(M.c));
    // put a part, built round its own foot (x ahead), on the meadow: turned by a, casting a shadow
    const put = (T, x, z, a = 0, y = meshH(x, z), shade = true) => { const c = Math.cos(a), s = Math.sin(a); for (let i = 0; i < T.length; i += NF) { const v = T.slice(i, i + NF), t = (o) => { const p = v[o], q = v[o + 2]; v[o] = c * p - s * q; v[o + 2] = s * p + c * q; }; t(0); t(3); v[0] += x; v[1] += y; v[2] += z; things.push(...v); if (shade) { const w = v.slice(); w[12] = 0; w[14] = y; cast.push(...w); } } };
    let sd = 11; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, PI = Math.PI;
    // the mat: a round cloth with a pale ring and a cross
    put(airPart(({ grid, cap, box }) => { const R = M.R, ring = (r, y) => Array.from({ length: 48 }, (_, k) => [r * Math.cos(k / 24 * PI), y, r * Math.sin(k / 24 * PI)]), t = M.top;
      grid([ring(R, 0), ring(R, t * 0.6), ring(R - 0.02, t)], '#1F3A4D', undefined, true, () => [0, 0, 0]); cap(ring(R - 0.02, t), '#1F3A4D', [0, 1, 0]);
      const flat = (a, b, col, y) => grid([ring(a, y), ring(b, y)], col, undefined, true, () => [0, -9, 0]); flat(R - 0.2, R - 0.09, '#E07B2A', t + 0.008); flat(0.62, 0.67, '#F2F0E8', t + 0.008);
      box(-0.3, 0.3, t, t + 0.008, -0.03, 0.03, '#F2F0E8'); box(-0.03, 0.03, t, t + 0.008, -0.3, -0.03, '#F2F0E8'); box(-0.03, 0.03, t, t + 0.008, 0.03, 0.3, '#F2F0E8'); }), M.c[0], M.c[1], 0, meshH(...M.c), false);
    // the power line: masts of steel lattice, and at each arm's ends an insulator the wire hangs from
    const mast = airPart(({ bar }) => { const { h, r, tip, arm, half } = M.mast, w = (y) => (r + (tip - r) * y / h) * 0.7, C4 = [[1, 1], [1, -1], [-1, -1], [-1, 1]], at = (k, y) => [C4[k % 4][0] * w(y), y, C4[k % 4][1] * w(y)], ST = '#9AA5AC', Y = [0, 3.6, 6.8, 9.7, 12.3, 14.6, 16.7, arm, 20.2, h];
      for (let k = 0; k < 4; k++) { bar([at(k, -0.4), at(k, h)], 0.06, ST, 6); for (let i = 0; i + 1 < Y.length; i++) { bar([at(k, Y[i]), at(k + 1, Y[i + 1])], 0.028, ST, 4); bar([at(k + 1, Y[i]), at(k, Y[i + 1])], 0.028, ST, 4); bar([at(k, Y[i + 1]), at(k + 1, Y[i + 1])], 0.03, ST, 4); } }
      const q = w(arm) * 0.8; for (const s of [1, -1]) { for (const e of [1, -1]) { bar([[e * q, arm, s * q], [e * 0.06, arm, s * half]], 0.04, ST, 5); bar([[e * q, arm + 0.9, s * q], [e * 0.06, arm + 0.05, s * half]], 0.035, ST, 5); }
        for (let i = 1; i < 5; i++) { const u = i / 5, z = s * (q + (half - q) * u), x = q + (0.06 - q) * u; bar([[-x, arm, z], [x, arm, z]], 0.022, ST, 4); bar([[-x, arm, z], [x, arm, s * (q + (half - q) * (i + 1) / 5)]], 0.018, ST, 4); }
        const z = s * Math.abs(M.mast.wires[0]); bar([[0, arm, z], [0, arm - 0.12, z]], 0.02, '#6E787F', 6); for (let i = 0; i < 6; i++) bar([[0, arm - 0.14 - i * 0.13, z], [0, arm - 0.2 - i * 0.13, z], [0, arm - 0.26 - i * 0.13, z]], [0.05, 0.12, 0.05], '#7E4A36', 10); bar([[0, arm - 0.9, z], [0, arm - 1, z]], 0.03, '#6E787F', 6); } });
    for (const [x, z] of M.masts) put(mast, x, z);
    const K = kit(); for (let i = 0; i + 1 < M.masts.length; i++) for (const w of M.mast.wires) { const A = M.masts[i], B = M.masts[i + 1], P0 = Array.from({ length: 25 }, (_, k) => [A[0] + (B[0] - A[0]) * k / 24, wireH(A, B, k / 24), A[1] + w]); K.bar(P0, 0.016, '#3B444B', 5); for (let k = 0; k < 24; k++) for (const p of [P0[k], P0[k + 1]]) wires.push(...p, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0); }
    for (const v of K.T) things.push(v);
    // the barn: boarded walls on a stone foot, a wide door, small windows, and a tiled roof a little wider than the walls
    { const H = M.barn, a = H.w / 2 - 0.02, b = H.l / 2 - 0.02, E = 4.5, SH = ['#8A5A3E', '#936244', '#7F5239', '#8D6147'];
      put(airPart(({ box, tri }) => { box(-a - 0.05, a + 0.05, -1, 0.5, -b - 0.05, b + 0.05, '#A39C8E'); const n = 28, m = 16, top = (x) => E + 3 * (1 - Math.abs(x) / a);
        for (let i = 0; i < n; i++) for (const s of [1, -1]) { const z = -b + 2 * b * i / n, o = i % 2 * 0.025; box(s > 0 ? a - 0.1 : -a - o, s > 0 ? a + o : -a + 0.1, 0.5, E, z, z + 2 * b / n, SH[(i * 7 + (s > 0 ? 1 : 0)) % 4]); }
        for (let i = 0; i < m; i++) for (const s of [1, -1]) { const x0 = -a + 2 * a * i / m, x1 = x0 + 2 * a / m, z = s * (b + i % 2 * 0.025), nn = [0, 0, s], c = SH[(i * 5 + (s > 0 ? 2 : 0)) % 4]; tri([x0, 0.5, z], [x1, 0.5, z], [x1, top(x1), z], nn, nn, nn, c); tri([x0, 0.5, z], [x1, top(x1), z], [x0, top(x0), z], nn, nn, nn, c); }
        for (const [z, s] of [[-b, -1]]) { box(-1.75, 1.75, 0.5, 3.6, Math.min(z, z + s * 0.09), Math.max(z, z + s * 0.09), '#5E3B28'); for (const x of [-1.7, 0.05]) { box(x, x + 1.65, 0.6, 3.5, z + s * 0.12, z + s * 0.08, '#A2704D'); box(x, x + 1.65, 1, 1.18, z + s * 0.15, z + s * 0.11, '#E9E4D6'); box(x, x + 1.65, 2.9, 3.08, z + s * 0.15, z + s * 0.11, '#E9E4D6'); } }
        for (const z of [-3.6, 0, 3.6]) for (const s of [1, -1]) { const f = (o0, o1) => s > 0 ? [a + o0, a + o1] : [-a - o1, -a - o0]; box(...f(0.02, 0.07), 2, 3.1, z - 0.6, z + 0.6, '#E9E4D6'); box(...f(0.05, 0.09), 2.1, 3, z - 0.5, z - 0.04, '#3F5563'); box(...f(0.05, 0.09), 2.1, 3, z + 0.04, z + 0.5, '#3F5563'); }
        // the roof, in rows of tiles that overlap
        const X = a + 0.26, Z = b + 0.26, R0 = 12; for (const s of [1, -1]) for (let i = 0; i < R0; i++) { const u0 = i / R0, u1 = (i + 1) / R0, x0 = s * X * (1 - u0), x1 = s * X * (1 - u1), yy = (x) => E + 3 * (1 - Math.abs(x) / a) + 0.03, nn = norm([s * 3, a, 0]), c = ['#A5563F', '#9B4F3A', '#AE5E45'][i % 3], y0 = yy(x0) + 0.09, y1 = yy(x1) + 0.02;
          tri([x0, y0, -Z], [x1, y1, -Z], [x1, y1, Z], nn, nn, nn, c); tri([x0, y0, -Z], [x1, y1, Z], [x0, y0, Z], nn, nn, nn, c); const d = [s, 0, 0]; tri([x0, y0 - 0.12, -Z], [x0, y0, -Z], [x0, y0, Z], d, d, d, '#7E3F2E'); tri([x0, y0 - 0.12, -Z], [x0, y0, Z], [x0, y0 - 0.12, Z], d, d, d, '#7E3F2E'); }
        box(-0.16, 0.16, E + 2.98, E + 3.16, -Z, Z, '#8A4735'); }), H.c[0], H.c[1]); }
    // the pond: its water, a muddy edge, and reeds
    { const W = M.pond, y = meshH(...W.c), n = 40, e = (k, r) => [r * Math.cos(k / n * 2 * PI), r * Math.sin(k / n * 2 * PI)];
      const K2 = kit(); for (let k = 0; k < n; k++) { const [a, b] = [e(k, W.r), e(k + 1, W.r)], o0 = 1.1 + 0.35 * Math.sin(k * 2.1), o1 = 1.1 + 0.35 * Math.sin((k + 1) % n * 2.1), [c, d] = [e(k, W.r + o0), e(k + 1, W.r + o1)], U = [0, 1, 0]; K2.tri([0, 0.03, 0], [a[0], 0.03, a[1]], [b[0], 0.03, b[1]], U, U, U, '#3F6377', [11, [0, 0, 0], [0, 0, 0]]); K2.tri([a[0], 0.05, a[1]], [b[0], 0.05, b[1]], [d[0], 0.01, d[1]], U, U, U, '#8B8260'); K2.tri([a[0], 0.05, a[1]], [d[0], 0.01, d[1]], [c[0], 0.01, c[1]], U, U, U, '#8B8260'); }
      put(K2.T, W.c[0], W.c[1], 0, y, false);
      put(airPart(({ bar }) => { for (let i = 0; i < 230; i++) { const a = rnd() * 1.9 + (i % 3) * 2.05, r = W.r - 1.3 + rnd() * 1.7, x = r * Math.cos(a), z = r * Math.sin(a), h = 0.9 + rnd() * 0.8, l = 0.12 * h; bar([[x, 0, z], [x + (rnd() - 0.5) * l, h * 0.6, z + (rnd() - 0.5) * l], [x + (rnd() - 0.5) * l * 3, h, z + (rnd() - 0.5) * l * 3]], [0.012, 0.01, 0.003], ['#7E9A55', '#93A862', '#A5A868'][i % 3], 3); if (i % 4 === 0) bar([[x, h * 0.86, z], [x, h * 0.92, z], [x, h * 1.06, z], [x, h * 1.1, z]], [0.008, 0.022, 0.022, 0.006], '#6B4630', 6); } }), W.c[0], W.c[1], 0, y, false); }
    // round trees and the hedge: lumpy crowns, darker below
    const leafy = (G, base, top, tone) => { const K3 = kit(), I = G.length, c0 = hex(tone); K3.grid(G, '#6E8A58', [14, [0, 0, 0], [0, 0, 0]], true, (i) => { const r = G[i]; return mul(r.reduce((s, p) => add(s, p), [0, 0, 0]), 1 / r.length).map((v, k) => k === 1 ? (base + top) / 2 : v); }); for (let i = 0; i < K3.T.length; i += NF) { const u = clamp((K3.T[i + 1] - base) / (top - base), 0, 1), f = 0.72 + 0.42 * u; for (let k = 0; k < 6; k++) K3.T[i + 6 + k] = Math.min(255, c0[k % 3] * f); } return K3.T; };
    const lump = (a, b, s) => 0.55 + 0.22 * Math.sin(a * 3 + s) * Math.sin(b * 4 + s * 2) + 0.16 * Math.sin(a * 7 + s * 3) * Math.sin(b * 6 - s) + 0.12 * Math.sin(a * 12 - s) * Math.sin(b * 11 + s);
    M.trees.forEach(([x, z, r, h], i) => { const cy = h * 0.62, ry = h * 0.38, NI = 26, NJ = 40;
      put(airPart(({ bar }) => { bar([[0, -0.5, 0], [0.02, h * 0.15, 0], [0.05, h * 0.5, 0.03]], [0.24, 0.17, 0.1], '#6F553E', 10); for (const a of [0.5, 2.4, 4.4]) bar([[0, h * 0.24, 0], [Math.cos(a) * r * 0.45, h * 0.42, Math.sin(a) * r * 0.45]], [0.09, 0.05], '#6F553E', 7); }), x, z);
      put(leafy(Array.from({ length: NI + 1 }, (_, u) => Array.from({ length: NJ }, (_, v) => { const ph = -PI / 2 + PI * u / NI, th = v / NJ * 2 * PI, q = 0.72 + 0.28 * lump(th, ph, i * 1.7), c = Math.max(0.004, Math.cos(ph)); return [r * q * c * Math.cos(th), cy + ry * q * Math.sin(ph), r * q * c * Math.sin(th)]; })), h * 0.24, h, ['#C2DB92', '#B1D189', '#CCDE98'][i % 3]), x, z); });
    { const H = M.hedge, L = H.b[0] - H.a[0], n = 90, row = (u) => Array.from({ length: 14 }, (_, k) => { const a = k / 14 * 2 * PI, q = 0.8 + 0.2 * lump(u * L * 0.9, a, 2), end = Math.min(1, 6 * Math.min(u, 1 - u) + 0.05), x = u * L, y0 = meshH(H.a[0] + x, H.a[1]), e = (v) => Math.sign(v) * Math.pow(Math.abs(v), 0.7); return [x, y0 + H.h * 0.45 + H.h * 0.55 * q * end * e(Math.sin(a)), H.w * q * end * e(Math.cos(a))]; });
      put(leafy(Array.from({ length: n + 1 }, (_, i) => row(i / n)), 0, H.h, '#BAD690'), H.a[0], H.a[1], 0, 0); }
    // the pilot's van: a rounded body, windows, wheels, lamps
    put(vanMesh(), M.van.c[0], M.van.c[1], PI / 2 * 3);
    // the windsock's pole, and the van's tracks to the barn
    put(airPart(({ bar }) => bar([[0, -0.3, 0], [0, 3, 0]], [0.035, 0.025], '#C9CFD1', 8)), M.sock[0], M.sock[1]);
    // the tufts: place and size, tint and height; none on the mat, in the pond or under the barn
    const grass = [], flower = [], free = (x, z, d) => !(Math.hypot(x - M.c[0], z - M.c[1]) < M.R + d) && !onPond(x, z) && !(Math.abs(x - M.barn.c[0]) < 4.2 && Math.abs(z - M.barn.c[1]) < 7.2) && !(Math.abs(x - M.van.c[0]) < 1 && Math.abs(z - M.van.c[1]) < 2.4);
    for (let i = 0; i < 15000; i++) { const r = 90 * Math.pow(rnd(), 0.75), a = rnd() * 2 * PI, x = M.c[0] + r * Math.cos(a), z = M.c[1] + r * Math.sin(a); if (!free(x, z, 0.35)) continue; const g = 0.8 + rnd() * 0.3, cut = r < 5 ? 0.3 : 1; grass.push(x, meshH(x, z), z, 0.5 + rnd() * 0.32, g * 0.96, g * 0.97, g * 0.96, (0.6 + rnd() * 0.8) * cut); }
    for (let i = 0; i < 1500; i++) { const c = i % 12, a0 = Math.sin(c * 91.7) * 9, r0 = 9 + 45 * Math.abs(Math.sin(c * 37.1)), a = rnd() * 2 * PI, r = 7 * Math.sqrt(rnd()), x = M.c[0] + r0 * Math.cos(a0) + r * Math.cos(a), z = M.c[1] + r0 * Math.sin(a0) + r * Math.sin(a); if (!free(x, z, 3.5)) continue; const t = [[1, 1, 1], [1, 0.86, 0.3], [0.86, 0.42, 0.42]][c % 3]; flower.push(x, meshH(x, z), z, 0.7 + rnd() * 0.5, ...t, 1); }
    // a flower: six pale petals round a yellow heart, on a stalk (its tint gives the kind)
    const bloom = bloomMesh();
    return { ground: ground2, things, cast, wires, grass, flower, bloom, man: pilotMesh() };
  }
  // the pilot, standing (feet at 0, looking along x), with the controller in both hands
  function pilotMesh(COAT = '#E07B2A', arms = null, CAP = '#2E3B45') {
    return airPart(({ grid, cap, bar, box }) => { const PI = Math.PI, SKIN = '#D9A27E', TROU = '#3E5263', el = (y, rx, rz, x = 0) => Array.from({ length: 20 }, (_, k) => [x + rx * Math.cos(k / 10 * PI), y, rz * Math.sin(k / 10 * PI)]);
      const T0 = [el(0.84, 0.1, 0.155), el(0.95, 0.115, 0.17), el(1.1, 0.115, 0.165), el(1.28, 0.125, 0.19), el(1.4, 0.115, 0.195), el(1.46, 0.085, 0.14), el(1.49, 0.055, 0.065)]; grid(T0, COAT, undefined, true, (i) => [0, T0[i][0][1], 0]); cap(T0[0], TROU, [0, -1, 0]); cap(T0[6], COAT, [0, 1, 0]);
      bar([[0, 1.46, 0], [0.012, 1.56, 0]], 0.05, SKIN, 14);
      const HD = Array.from({ length: 13 }, (_, i) => { const a = -PI / 2 + i / 12 * PI; return Array.from({ length: 20 }, (_, k) => [0.02 + 0.098 * Math.cos(a) * Math.cos(k / 10 * PI) + 0.004, 1.655 + 0.125 * Math.sin(a), 0.08 * Math.cos(a) * Math.sin(k / 10 * PI)]); }); grid(HD, (p) => p[1] > 1.7 || p[0] < -0.02 && p[1] > 1.6 ? CAP : SKIN, undefined, true, () => [0.02, 1.655, 0]);
      grid([[-0.07, 0], [0.07, 0]].map(([z]) => [[0.08, 1.712, z], [0.19, 1.695, z * 0.9]]), CAP, undefined, false, 1); // the cap's peak
      for (const s of [1, -1]) { bar([[0, 0.9, s * 0.085], [0.015, 0.5, s * 0.1], [-0.01, 0.09, s * 0.11]], [0.088, 0.062, 0.05], TROU, 14); bar([[-0.07, 0.045, s * 0.11], [0.02, 0.05, s * 0.112], [0.15, 0.035, s * 0.118], [0.175, 0.03, s * 0.118]], [0.035, 0.048, 0.036, 0.016], '#2B3338', 12);
        if (arms) { const A = arms[s > 0 ? 1 : 0], q = A[2], d = norm(sub(q, A[1])); bar([[0, 1.4, s * 0.17], ...A.slice(0, 2), q], [0.052, 0.05, 0.042, 0.034], COAT, 12); bar([q, add(q, mul(d, 0.06)), add(q, mul(d, 0.1))], [0.028, 0.034, 0.016], SKIN, 10); } else {
        bar([[0, 1.4, s * 0.185], [0.0, 1.26, s * 0.235], [0.04, 1.12, s * 0.24], [0.15, 1.09, s * 0.18], [0.24, 1.1, s * 0.115]], [0.052, 0.05, 0.043, 0.038, 0.032], COAT, 12); bar([[0.24, 1.1, s * 0.115], [0.275, 1.105, s * 0.1], [0.3, 1.11, s * 0.088]], [0.028, 0.034, 0.02], SKIN, 10); } }
      if (arms) return; box(0.265, 0.335, 1.1, 1.135, -0.085, 0.085, '#23292E'); box(0.27, 0.33, 1.135, 1.138, -0.045, 0.045, '#7FB4D6'); for (const s of [1, -1]) { bar([[0.3, 1.135, s * 0.065], [0.3, 1.155, s * 0.065]], 0.006, '#C9CFD1', 6); bar([[0.33, 1.12, s * 0.05], [0.37, 1.18, s * 0.06]], 0.005, '#23292E', 6); } });
  }
  // round each pad: twelve lights, and the windsock's place at two of them
  const padLights = [-1, -0.34, 0.34, 1].flatMap((a) => [[a, 1], [a, -1], [1, a], [-1, a]]).filter(([a, b], i, L) => L.findIndex(([c, d]) => c === a && d === b) === i).map(([a, b]) => [a * (PAD_R - 0.3), b * (PAD_R - 0.3)]);
  const socks = () => SOCKS || (SOCKS = [SOCK, ...PADS.filter((A) => A.sock).map((A) => { const { dir, rt } = padDir(A), x = A.c[0] - dir[0] * (PAD_R + 6) + rt[0] * (PAD_R + 3), z = A.c[1] - dir[2] * (PAD_R + 6) + rt[2] * (PAD_R + 3); return [x, meshH(x, z) + 6, z]; })]); let SOCKS = null;

  // ---------------- matrices (column-major)
  const persp = (fov, asp, n, f) => { const k = 1 / Math.tan(fov / 2); return [k / asp, 0, 0, 0, 0, k, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]; };
  const look = (e, c, u) => { const z = norm(sub(e, c)), x = norm(cross(u, z)), y = cross(z, x); return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1]; };
  const mm = (a, b) => { const o = new Array(16).fill(0); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let k = 0; k < 4; k++) o[j * 4 + i] += a[k * 4 + i] * b[j * 4 + k]; return o; };
  const model = (S) => { const X = rot(S.q, [1, 0, 0]), Y = rot(S.q, [0, 1, 0]), Z = rot(S.q, [0, 0, 1]); return { M: [...X, 0, ...Y, 0, ...Z, 0, ...S.p, 1], N: [...X, ...Y, ...Z] }; };

  // ---------------- the running game
  const STILL = !!(typeof window !== 'undefined' && window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const G0 = { cv: null, ui: null, gl: null, S: null, keys: {}, ctl: { pitch: 0, roll: 0, yaw: 0, thr: 0, flaps: 0, brake: false, auto: true }, cam: 0, eye: null, run: false, paused: false, t0: 0, buf: null, start: 'runway',
    touch: false, qual: 'auto', A: { lvl: COARSE0() ? 1 : 2, low: 1, slow: 0, fast: 0, up: false, ft: 0 }, dpr: 1, ft: 0, slow: 0, stick: null, tb: false, tr: 0, invert: false, intro: true, what: { key: null, cand: null, since: 0 }, el: {},
    cdr: [0, 0], shimmer: true, wx: 'few', tod: 'midday', TL: null, ic: null, drops: [], ex: null, exDone: (P.done = new Set()), demo: false, mineT: -1e9, pad: null, padB: {}, exText: null, onEx: null, engineOff: false, sound: false, au: null, said: { msg: '', t: -99 } };
  const cams = () => P.quad || P.balloon ? 3 : 4; // behind, cockpit, side, high; for the drone: behind, its camera, the pilot's eyes; for the balloon: outside, its basket, from above
  function COARSE0() { return !!(typeof window !== 'undefined' && window.matchMedia && matchMedia('(pointer: coarse)').matches); }
  // ?flywebgl1 in the address forces the WebGL 1 path, and ?flydebug shows the frame time and quality (both for testing)
  const QS = typeof location !== 'undefined' ? location.search : '';
  function setup(cv) {
    // WebGL 2 draws into its own multisampled buffer, so the canvas needs no antialiasing of its own; WebGL 1 keeps it
    const opt = { alpha: true, premultipliedAlpha: false, stencil: true, powerPreference: 'high-performance' };
    let gl = !/flywebgl1/.test(QS) && cv.getContext('webgl2', Object.assign({}, opt, { antialias: false, alpha: false })), two = !!gl;
    if (!gl) gl = cv.getContext('webgl', Object.assign({ antialias: true }, opt));
    if (!gl) return null;
    const sh = (ty, src) => { const s = gl.createShader(ty); gl.shaderSource(s, src); gl.compileShader(s); return s; };
    const prog = (vs, fs, pre) => { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); if (pre) pre(p); gl.linkProgram(p); return gl.getProgramParameter(p, gl.LINK_STATUS) ? p : null; };
    const pr = prog(VS, FS, (p) => gl.bindAttribLocation(p, 0, 'p')); if (!pr) return null;
    // the sky has its own little program; without it the page's sky-coloured background shows through
    const sp = prog(SVS, SFS), sky = sp && { p: sp, a: gl.getAttribLocation(sp, 'a'), b: gl.createBuffer(), u: {} };
    if (sky) { for (const u of ['R', 'U', 'F', 'sun', 'wx', 'tod', 'sc', 'zt', 'ht']) sky.u[u] = gl.getUniformLocation(sp, u); gl.bindBuffer(gl.ARRAY_BUFFER, sky.b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); }
    gl.useProgram(pr);
    const at = {}; for (const a of ['p', 'n', 'co', 'ci', 'ch', 'hp', 'ha']) at[a] = gl.getAttribLocation(pr, a);
    const ia = { io: gl.getAttribLocation(pr, 'io'), ic: gl.getAttribLocation(pr, 'ic') };
    // instanced drawing: built into WebGL 2, an extension in WebGL 1 that nearly every browser has
    const ext = !two && gl.getExtension('ANGLE_instanced_arrays');
    const inst = two ? { div: (l, n) => gl.vertexAttribDivisor(l, n), draw: (m, f, c, k) => gl.drawArraysInstanced(m, f, c, k) }
      : ext ? { div: (l, n) => ext.vertexAttribDivisorANGLE(l, n), draw: (m, f, c, k) => ext.drawArraysInstancedANGLE(m, f, c, k) } : null;
    // the final pass, WebGL 2 only
    const pp = two && prog(PVS, PFS), post = pp && { p: pp, a: gl.getAttribLocation(pp, 'a'), tx: gl.getUniformLocation(pp, 'tx'), vg: gl.getUniformLocation(pp, 'vg'), w: 0, h: 0, n: -1,
      max: gl.getParameter(gl.MAX_SAMPLES) || 0 };
    const un = {}; for (const u of ['VP', 'Mo', 'Nm', 'df', 'pa', 'pb', 'eye', 'shd', 'gw', 'gr', 'sun', 'fixc', 'spec', 'det', 'wx', 'tod', 'sc', 'zt', 'ht', 'at', 'll', 'lld', 'cp', 'cs', 'fl', 'mi', 'mc']) un[u] = gl.getUniformLocation(pr, u);
    // the ground pattern needs full precision in the fragment shader: some phones only have medium
    const hp = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT), high = !!(hp && hp.precision > 0);
    const mk = (arr) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(arr), gl.STATIC_DRAW); return [b, arr.length / NF]; };
    // the trees' own meshes and, per tree, position and size, then tint and stretch: 8 floats an instance
    let tr = null;
    if (inst) {
      const one = (round) => { const L = trees().filter((x) => x.round === round), all = new Float32Array(L.flatMap((x) => [x.x, x.y, x.z, x.s, ...x.tint, x.ys]));
        return { mesh: mk(treeMesh(round)), lo: mk(treeMesh(round, true)), ib: gl.createBuffer(), n: L.length, all, out: new Float32Array(all.length), near: 0, far: 0, b: 0 }; };
      tr = [one(false), one(true)];
    }
    // the clouds' pictures and their own little program
    const cq = prog(CVS, CFS), cl = cq && { p: cq, b: gl.createBuffer(), tx: gl.createTexture(), a: {}, u: {}, data: null };
    if (cl) {
      for (const a of ['p', 'v']) cl.a[a] = gl.getAttribLocation(cq, a); for (const u of ['VP', 'eye', 'sun', 'wx', 'tod', 'sc', 'zt', 'ht', 'at', 'tx']) cl.u[u] = gl.getUniformLocation(cq, u);
      gl.bindTexture(gl.TEXTURE_2D, cl.tx); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, CW * 2, CH * 2, 0, gl.RGBA, gl.UNSIGNED_BYTE, cloudPics()); gl.generateMipmap(gl.TEXTURE_2D);
      for (const [k2, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k2, v);
    }
    // the clouds' shadow picture stays on texture unit 3; one black dot until the weather fills it
    const shTx = gl.createTexture(); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, shTx); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 255]));
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.activeTexture(gl.TEXTURE0); gl.useProgram(pr); gl.uniform1i(un.cs, 3);
    let gr = null;
    if (inst) { const G = grassSpots(), b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(G), gl.STATIC_DRAW); gr = { mesh: mk(grassMesh()), ib: b, n: G.length / 8 }; }
    const wm = worldMesh(!inst);
    // the cloud deck: one wide sheet, lifted to its height when drawn; white from above, grey from below
    const F2 = 12000, deck = mk([[-F2, 0, -F2], [F2, 0, -F2], [F2, 0, F2], [-F2, 0, -F2], [F2, 0, F2], [-F2, 0, F2]].flatMap((v) => [v[0] + 300, 0, v[2], 0, 1, 0, 242, 244, 246, 242, 244, 246, 8, 0, 0, 0, 0, 0, 0]));
    // rain: streaks around the camera, their ends rewritten every frame
    const rain = { b: gl.createBuffer(), n: 1400, pos: null, data: new Float32Array(1400 * 2 * NF) };
    for (let i = 0; i < 2800; i++) rain.data.set([0, 1, 0, 200, 205, 210, 200, 205, 210], i * NF + 3);
    const lp = prog(GVS, GFS), lamps = lp && { p: lp, a: gl.getAttribLocation(lp, 'p'), c: gl.getAttribLocation(lp, 'c'), u: {}, fixed: gl.createBuffer(), plane: gl.createBuffer(),
      mx: ((gl.getParameter(gl.ALIASED_POINT_SIZE_RANGE) || [1, 64])[1]) };
    if (lamps) {
      for (const u of ['VP', 'eye', 'ps', 'fog', 'mx']) lamps.u[u] = gl.getUniformLocation(lp, u);
      const F3 = lampsFixed(); lamps.nf = F3.length / 7; gl.bindBuffer(gl.ARRAY_BUFFER, lamps.fixed); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(F3), gl.STATIC_DRAW);
    }
    const hq = prog(HVS, HFS), shim = hq && { p: hq, b: gl.createBuffer(), a: gl.getAttribLocation(hq, 'p'), v: gl.getAttribLocation(hq, 'v'), VP: gl.getUniformLocation(hq, 'VP'), cl: gl.getUniformLocation(hq, 'cl'), data: null };
    // the cockpit: the outside of the plane seen from it, the cabin, the moving yokes and levers, and the panel's
    // picture on a textured quad with its own little program
    let ck = null;
    const tp = prog('attribute vec3 p;attribute vec2 uv;uniform mat4 VP,Mo;varying vec2 vu;void main(){vu=uv;gl_Position=VP*Mo*vec4(p,1.);}',
      'precision mediump float;varying vec2 vu;uniform sampler2D tx;uniform vec3 lt;void main(){gl_FragColor=vec4(texture2D(tx,vu).rgb*lt,1.);}');
    if (tp && typeof document !== 'undefined') {
      const cvs = document.createElement('canvas'); cvs.width = 1024; cvs.height = 512;
      const qb = gl.createBuffer();
      const tx = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tx);
      for (const [k2, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k2, v);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([40, 46, 51, 255]));
      ck = { tp, a: gl.getAttribLocation(tp, 'p'), uv: gl.getAttribLocation(tp, 'uv'), u: { VP: gl.getUniformLocation(tp, 'VP'), Mo: gl.getUniformLocation(tp, 'Mo'), tx: gl.getUniformLocation(tp, 'tx'), lt: gl.getUniformLocation(tp, 'lt') },
        cvs, c: cvs.getContext('2d'), tx, qb, n: 0, drawn: false };
    }
    const R = { gl, two, pr, at, ia, un, sky, high, inst, post, tr, cl, deck, rain, lamps, ends: null, shTx, sock: mk(sockMesh()), sails: mk(sailMesh()), cloudKey: '', shim, world: mk(wm), parts: wm.parts, cast: wm.casters && wm.casters.length ? mk(wm.casters) : null, gr, plane: null, lines: null, disc: null, ck, mk, park: null, own: [] };
    // the two trainers on the apron keep their mesh, whichever aircraft is flown
    const tm = PLANES.trainer.model(); R.park = mk(tm.tri); loadPlane(R, P === PLANES.trainer && tm); return R;
  }
  // the meshes of the aircraft being flown: outside, edge lines, propeller disc and cockpit. The last one's are released first.
  function loadPlane(R, made) {
    const { gl } = R, trainer = P === PLANES.trainer, mk = (arr) => { const b = R.mk(arr); R.own.push(b[0]); return b; };
    R.own.forEach((b) => gl.deleteBuffer(b)); R.own = [];
    const pm = made || P.model();
    // the spinning propeller's disc, in the plane's own coordinates
    const disc = [];
    for (const D of pm.prop ? [].concat(pm.prop) : []) {
      const { c, a, r } = D, u = norm(cross(a, Math.abs(a[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0])), v = cross(a, u), at2 = (k) => add(add(c, mul(a, (D.up || 0) * r)), add(mul(u, r * Math.cos(k / 60 * 2 * Math.PI)), mul(v, r * Math.sin(k / 60 * 2 * Math.PI))));
      for (let k = 0; k < 60; k++) for (const P0 of [c, at2(k), at2(k + 1)]) disc.push(...P0, ...a, 60, 64, 70, 60, 64, 70, D.k || 0, ...(D.k ? [...c, ...a] : [0, 0, 0, 0, 0, 0]));
    }
    // where the plane's lights are, from its own shape: the wingtips, the tail and the top of the fin
    const ends = pm.ends || { L: null, R: null, T: null, B: null };
    if (!pm.ends) for (let v = 0; v < pm.tri.length; v += NF) {
      const q = [pm.tri[v], pm.tri[v + 1], pm.tri[v + 2]];
      if (!ends.L || q[2] < ends.L[2]) ends.L = q; if (!ends.R || q[2] > ends.R[2]) ends.R = q;
      if (!ends.T || q[0] < ends.T[0]) ends.T = q; if (!ends.B || q[1] > ends.B[1]) ends.B = q;
    }
    if (P.balloon && !R.fd) { const D = fieldMesh(), inst = (mesh, L) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(L), gl.STATIC_DRAW); return { mesh: R.mk(mesh), ib: b, n: L.length / 8 }; };
      R.fd = { ground: R.mk(D.ground), things: R.mk(D.things), cast: R.mk(D.cast), grass: R.inst && inst(grassMesh(), D.grass), flower: R.inst && inst(bloomMesh(), D.flower) }; }
    R.para = pm.para ? mk(pm.para) : null; R.crew = pm.crew ? mk(pm.crew) : null;
    if (P.quad && !R.md) { const D = meadowMesh(), inst = (mesh, L) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(L), gl.STATIC_DRAW); return { mesh: R.mk(mesh), ib: b, n: L.length / 8 }; };
      R.md = { ground: R.mk(D.ground), things: R.mk(D.things), cast: R.mk(D.cast), wires: R.mk(D.wires), man: R.mk(D.man), grass: R.inst && inst(grassMesh(), D.grass), flower: R.inst && inst(D.bloom, D.flower) }; }
    R.plane = trainer ? R.park : mk(pm.tri); R.lines = mk(pm.lines); R.disc = mk(disc); R.ends = ends; R.id = P.id; R.gate = P.home ? mk(airHD({ far: true }).tri) : null;
    if (R.ck) {
      const at = (z, y) => body(CK.px - 0.4, y, z), [a, b, c2, d] = P.face || [at(CK.pz0, CK.py0), at(CK.pz1, CK.py0), at(CK.pz1, CK.py1), at(CK.pz0, CK.py1)];
      gl.bindBuffer(gl.ARRAY_BUFFER, R.ck.qb); const Fs = P.faces || [[a, b, c2, d, [0, 0, 1, 1]]]; R.ck.nq = Fs.length * 6;
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(Fs.flatMap(([a, b, c, d, [u0, v0, u1, v1]]) => [...a, u0, v0, ...b, u1, v0, ...c, u1, v1, ...a, u0, v0, ...c, u1, v1, ...d, u0, v1])), gl.STATIC_DRAW);
      const K = P.cockpit(); R.ck.drawn = false; for (const k in K) R.ck[k] = mk(K[k]); }
  }
  PLANES.trainer.model = planeHD;
  PLANES.trainer.cockpit = () => ({ ext: planeHD({ ck: true }).tri, cabin: cockpitMesh(), yoke: yokeMesh(), thr: knobMesh('thr'), mix: knobMesh('mix'), flap: knobMesh('flap') });
  // ---------------- the glider: its shape and its cockpit, built in body metres (x forward, y up, z to the right, the
  // centre of gravity at 0). kit() holds the same small tools as planeHD: curved surfaces with averaged normals.
  function kit() {
    const T = [], Ln = [], NOH = [0, [0, 0, 0], [0, 0, 0]];
    const tri = (a, b, c, na, nb, nc, col, h = NOH) => {
      if (dot(cross(sub(b, a), sub(c, a)), add(add(na, nb), nc)) < 0) { [b, c] = [c, b]; [nb, nc] = [nc, nb]; }
      const glass = col === 'glass', cc = hex(glass ? GLASSC : col), ch = glass && !h[0] ? 9 : h[0];
      for (const [p, n] of [[a, na], [b, nb], [c, nc]]) T.push(...p, ...n, ...cc, ...cc, ch, ...h[1], ...h[2]);
    };
    // a grid of points (i along, j around), facing away from ref(i, j), or to one side of it (ref 1 or -1); a cell whose colour is null is left out
    const grid = (G, colOf, h, wrap, ref) => {
      const I = G.length, J = G[0].length, col1 = typeof colOf === 'function' ? colOf : () => colOf;
      const N = G.map((row, i) => row.map((p, j) => {
        const a = G[Math.min(i + 1, I - 1)][j], b = G[Math.max(i - 1, 0)][j], c = row[wrap ? (j + 1) % J : Math.min(j + 1, J - 1)], d = row[wrap ? (j + J - 1) % J : Math.max(j - 1, 0)];
        const n = norm(cross(sub(a, b), sub(c, d))), q = typeof ref === 'number' ? ref : dot(n, sub(p, ref(i, j))); return q < 0 ? mul(n, -1) : n;
      }));
      for (let i = 0; i < I - 1; i++) for (let j = 0; j < (wrap ? J : J - 1); j++) {
        const j1 = (j + 1) % J, a = G[i][j], b = G[i + 1][j], c = G[i + 1][j1], d = G[i][j1], col = col1(mul(add(add(a, b), add(c, d)), 0.25), i, j); if (!col) continue;
        tri(a, b, c, N[i][j], N[i + 1][j], N[i + 1][j1], col, h); tri(a, c, d, N[i][j], N[i + 1][j1], N[i][j1], col, h);
      }
    };
    const cap = (R, col, out, h) => { const c = mul(R.reduce((s, p) => add(s, p), [0, 0, 0]), 1 / R.length), n = norm(out); for (let k = 0; k < R.length; k++) tri(c, R[k], R[(k + 1) % R.length], n, n, n, col, h); };
    const line = (P0) => { for (let k = 0; k + 1 < P0.length; k++) for (const p of [P0[k], P0[k + 1]]) Ln.push(...p, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0); };
    const box = (x0, x1, y0, y1, z0, z1, col, h) => {
      const Q = (i, j, k) => [i ? x1 : x0, j ? y1 : y0, k ? z1 : z0];
      for (const [n, q] of [[[-1, 0, 0], [Q(0, 0, 0), Q(0, 1, 0), Q(0, 1, 1), Q(0, 0, 1)]], [[1, 0, 0], [Q(1, 0, 0), Q(1, 1, 0), Q(1, 1, 1), Q(1, 0, 1)]], [[0, -1, 0], [Q(0, 0, 0), Q(1, 0, 0), Q(1, 0, 1), Q(0, 0, 1)]],
        [[0, 1, 0], [Q(0, 1, 0), Q(1, 1, 0), Q(1, 1, 1), Q(0, 1, 1)]], [[0, 0, -1], [Q(0, 0, 0), Q(1, 0, 0), Q(1, 1, 0), Q(0, 1, 0)]], [[0, 0, 1], [Q(0, 0, 1), Q(1, 0, 1), Q(1, 1, 1), Q(0, 1, 1)]]]) { tri(q[0], q[1], q[2], n, n, n, col, h); tri(q[0], q[2], q[3], n, n, n, col, h); }
    };
    // a round bar through points, each with its own radius
    const bar = (P0, r, col, m = 8, h) => {
      const G = P0.map((p, i) => { const d = norm(sub(P0[Math.min(i + 1, P0.length - 1)], P0[Math.max(i - 1, 0)])), u = norm(cross(d, Math.abs(d[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0])), v = cross(d, u), q = r[i] == null ? r : r[i];
        return Array.from({ length: m }, (_, k) => add(p, add(mul(u, Math.cos(k / m * 2 * Math.PI) * q), mul(v, Math.sin(k / m * 2 * Math.PI) * q)))); });
      grid(G, col, h, true, (i) => P0[i]); cap(G[0], col, sub(P0[0], P0[1]), h); cap(G[G.length - 1], col, sub(P0[P0.length - 1], P0[P0.length - 2]), h);
    };
    // a wheel with a rounded tread and a light hub
    const wheel = (x, y, r, w) => {
      const G = Array.from({ length: 9 }, (_, i) => { const a = -Math.PI / 2 + i / 8 * Math.PI, q = r * (0.72 + 0.28 * Math.cos(a)); return Array.from({ length: 24 }, (_, k) => [x + q * Math.cos(k / 12 * Math.PI), y + q * Math.sin(k / 12 * Math.PI), Math.sin(a) * w / 2]); });
      grid(G, TIRE, undefined, true, () => [x, y, 0]);
      for (const [e, s] of [[0, -1], [8, 1]]) { cap(G[e], '#3A4147', [0, 0, s]); cap(G[e].map((p) => [x + (p[0] - x) * 0.62, y + (p[1] - y) * 0.62, p[2] + s * 0.004]), '#C9D0D4', [0, 0, s]); }
    };
    return { T, Ln, tri, grid, cap, line, box, bar, wheel };
  }
  const GL = (() => {
    // the fuselage: x, top, bottom, half width, from the tail to the nose; the canopy bulges out of its front half
    const F0 = [[-5.27, -0.27, -0.42, 0.045], [-4.99, -0.265, -0.435, 0.062], [-4.44, -0.247, -0.463, 0.1], [-3.39, -0.195, -0.53, 0.137], [-2.34, -0.142, -0.6, 0.174], [-1.49, -0.084, -0.656, 0.22], [-0.86, -0.02, -0.7, 0.274],
      [-0.44, 0.03, -0.73, 0.31], [-0.02, 0.07, -0.765, 0.337], [0.35, 0.125, -0.806, 0.35], [0.72, 0.235, -0.84, 0.355], [1.26, 0.325, -0.866, 0.355], [1.66, 0.31, -0.87, 0.35], [1.96, 0.245, -0.858, 0.337], [2.32, 0.115, -0.822, 0.305],
      [2.57, -0.015, -0.77, 0.27], [2.72, -0.1, -0.725, 0.235], [2.84, -0.185, -0.66, 0.185], [2.92, -0.265, -0.595, 0.13], [2.97, -0.345, -0.525, 0.07], [2.985, -0.42, -0.45, 0.012]];
    const sec = (x) => { let i = 1; while (i < F0.length - 1 && F0[i][0] < x) i++;
      // a smooth curve through the stations (each one's slope is taken from its neighbours)
      const a = F0[i - 1], b = F0[i], p = F0[Math.max(0, i - 2)], n = F0[Math.min(F0.length - 1, i + 1)], h = b[0] - a[0], u = clamp((x - a[0]) / h, 0, 1), u2 = u * u, u3 = u2 * u;
      return [1, 2, 3].map((k) => { const s = (b[k] - a[k]) / h, sa = a === p ? s : ((a[k] - p[k]) / (a[0] - p[0]) + s) / 2, sb = b === n ? s : ((n[k] - b[k]) / (n[0] - b[0]) + s) / 2;
        return (2 * u3 - 3 * u2 + 1) * a[k] + (u3 - 2 * u2 + u) * h * sa + (3 * u2 - 2 * u3) * b[k] + (u3 - u2) * h * sb; }); };
    const E = 2.15, pt = (x, a, k = 1) => { const [t, b, w] = sec(x), c = Math.cos(a), s = Math.sin(a); return [x, (t + b) / 2 + (t - b) / 2 * k * Math.sign(s) * Math.pow(Math.abs(s), 2 / E), w * k * Math.sign(c) * Math.pow(Math.abs(c), 2 / E)]; };
    // the canopy's edge, as an angle round the section: low at the sides, closing to a rounded point at both ends
    const C0 = 0.3, C1 = 2.66, rim = (x) => { const u = clamp((x - C0) / (C1 - C0), 0, 1), e = Math.pow(Math.abs(2 * u - 1), 3.2); return 0.5 + (Math.PI / 2 - 0.5) * (1 - Math.sqrt(1 - Math.min(1, e))); };
    return { sec, pt, rim, C0, C1 };
  })();
  function gliderHD(opt = {}) {
    const K = kit(), { grid, cap, line, bar, wheel } = K, UP = '#F6F5F1', LOW = '#E4E8EA', GAP = 0.004;
    // ---- the fuselage; its rows of points follow the canopy's edge and the stripe, so both have clean outlines
    const xs = []; for (let x = -5.27; x < 0.3; x += 0.2) xs.push(x); for (let x = GL.C0; x < GL.C1 - 0.01; x += 0.059) xs.push(x); xs.push(GL.C1, 2.7, 2.75, 2.8, 2.84, 2.88, 2.915, 2.94, 2.96, 2.975, 2.985);
    const ring = (x) => { const r = GL.rim(x), A = [], put = (a, b, n) => { for (let k = 0; k < n; k++) A.push(a + (b - a) * k / n); };
      put(Math.PI / 2, r, 5); put(r, 0.03, 4); put(0.03, -0.11, 1); put(-0.11, -Math.PI / 2, 8); const L = A.slice(1).reverse().map((a) => Math.PI - a);
      return A.concat([-Math.PI / 2], L).map((a) => GL.pt(x, a)); };
    const G = xs.map(ring), J = G[0].length;
    grid(G, (p, i, j) => { const k = Math.min(j, J - 1 - j), glass = k < 5 && p[0] > GL.C0 && p[0] < GL.C1;
      if (opt.ck && p[0] > 0.2) return null;
      if (glass) return Math.abs(p[0] - 1.16) < 0.03 ? UP : 'glass';
      return p[0] > 2.86 ? ORANGE : k === 9 && p[0] > -4.6 ? NAVY : k > 13 ? LOW : UP; }, undefined, true, (i) => { const [t, b] = GL.sec(xs[i]); return [xs[i] - 0.05, (t + b) / 2, 0]; });
    cap(G[0], LOW, [-1, 0, 0]);
    if (!opt.ck) for (const s of [0, 1]) line(xs.filter((x) => x >= GL.C0 && x <= GL.C1).map((x) => GL.pt(x, s ? Math.PI - GL.rim(x) : GL.rim(x), 1.006)));
    // ---- wings and tailplane: stations [z, leading edge, trailing edge, height, thickness], as smooth sections
    const st = (S0, z) => { let i = 1; while (i < S0.length - 1 && S0[i][0] < z) i++; const a = S0[i - 1], b = S0[i], u = clamp((z - a[0]) / (b[0] - a[0]), 0, 1); return a.map((v, k) => v + (b[k] - v) * u); };
    const foil = (S0, u, z, up) => { const [, l, t, y, d] = st(S0, Math.abs(z)), yt = 5 * d * (0.2969 * Math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1036 * u ** 4); return [l + (t - l) * u, y + 0.12 * d * 4 * u * (1 - u) + (up ? yt : -yt), z]; };
    const piece = (S0, z0, z1, u0, u1, sg, colOf, h, dz = 0.45) => {
      const n = u0 ? 5 : 11, cu = (f) => (1 - Math.cos(Math.PI * f)) / 2, m = Math.max(1, Math.ceil((z1 - z0) / dz)), zs = Array.from({ length: m + 1 }, (_, k) => sg * (z0 + (z1 - z0) * k / m));
      const Gw = zs.map((z) => { const r = []; for (let k = 0; k <= n; k++) r.push(foil(S0, u1 - (u1 - u0) * cu(k / n), z, true)); for (let k = u0 ? 0 : 1; k <= n; k++) r.push(foil(S0, u0 + (u1 - u0) * cu(k / n), z, false)); return r; });
      grid(Gw, colOf, h, true, (i) => mul(add(foil(S0, (u0 + u1) / 2, zs[i], true), foil(S0, (u0 + u1) / 2, zs[i], false)), 0.5));
      cap(Gw[0], colOf(Gw[0][0]), [0, 0, -sg], h); cap(Gw[m], colOf(Gw[m][0]), [0, 0, sg], h);
    };
    // the wing rises and bends up a little towards its tips
    const wy = (z) => -0.02 + 0.045 * z + 0.0028 * z * z, W0 = []; for (const [z, l, t, d] of [[0, 0.33, -0.71, 0.155], [1.5, 0.325, -0.69, 0.15], [3.3, 0.3, -0.64, 0.135], [5.2, 0.255, -0.57, 0.115], [6.8, 0.2, -0.48, 0.09], [8, 0.135, -0.385, 0.068], [8.6, 0.07, -0.32, 0.045], [8.86, -0.02, -0.29, 0.028], [8.97, -0.13, -0.27, 0.012]]) W0.push([z, l, t, wy(z), d]);
    const wing = []; for (let z = 0; z <= 8.6; z += 0.4) wing.push([z, ...st(W0, z).slice(1, 3), wy(z), st(W0, z)[4]]); wing.push(...W0.slice(-3));
    const wc = (p) => Math.abs(p[2]) > 8.02 ? ORANGE : UP, onHinge = (S0, z, u) => mul(add(foil(S0, u, z, true), foil(S0, u, z, false)), 0.5);
    for (const sg of [1, -1]) {
      piece(wing, 0, 8.97, 0, 0.78, sg, wc);
      piece(wing, 0, 5.1, 0.78, 1, sg, wc); piece(wing, 8.32, 8.97, 0.78, 1, sg, wc);
      // the aileron: its hinge runs along the wing, pointing inwards, as the trainer's do
      const a = onHinge(wing, 5.12 * sg, 0.78), b = onHinge(wing, 8.3 * sg, 0.78);
      piece(wing, 5.12, 8.3, 0.79, 1, sg, wc, [2, a, norm(sub(a, b))]);
      line([foil(wing, 0.78, 5.1 * sg, true), foil(wing, 0.78, 8.32 * sg, true)].map((p) => add(p, [0, GAP, 0]))); line([foil(wing, 0.78, 5.1 * sg, true), foil(wing, 1, 5.1 * sg, true)].map((p) => add(p, [0, GAP, 0])));
      // the airbrake: a tall slotted blade that slides up out of the wing, with a strip of wing skin as its cap
      for (const top of [true, false]) {
        const dir = [0, top ? 1 : -1, 0], hh = top ? 0.2 : 0.13, u = top ? 0.5 : 0.56, N = 6;
        for (let k = 0; k < N; k++) {
          const z0 = 1.75 + k * 0.27, z1 = z0 + 0.27, p0 = foil(wing, u, z0 * sg, top), p1 = foil(wing, u, z1 * sg, top), h = [4.7, sub(mul(add(p0, p1), 0.5), mul(dir, 0.004)), dir];
          const Q = (p, q, x) => add(p, add(mul(dir, q * hh - 0.004), [x, 0, 0])), face = (A, B, y0, y1, col) => { for (const x of [0.008, -0.008]) { const n = [Math.sign(x), 0, 0], a1 = Q(A, y0, x), b1 = Q(B, y0, x), c1 = Q(B, y1, x), d1 = Q(A, y1, x); K.tri(a1, b1, c1, n, n, n, col, h); K.tri(a1, c1, d1, n, n, n, col, h); } };
          const mid = (f) => add(mul(p0, 1 - f), mul(p1, f)); face(p0, p1, 0, 0.3, '#B7C2C8'); face(p0, p1, 0.62, 0.96, '#B7C2C8'); face(mid(0), mid(0.14), 0.3, 0.62, '#B7C2C8'); face(mid(0.86), mid(1), 0.3, 0.62, '#B7C2C8');
          const a1 = Q(p0, 1, 0.035), b1 = Q(p1, 1, 0.035), c1 = Q(p1, 1, -0.035), d1 = Q(p0, 1, -0.035); K.tri(a1, b1, c1, dir, dir, dir, top ? '#DDE3E6' : LOW, h); K.tri(a1, c1, d1, dir, dir, dir, top ? '#DDE3E6' : LOW, h);
        }
        const e = [0, dir[1] * GAP, 0], q0 = foil(wing, u, 1.75 * sg, top), q1 = foil(wing, u, 3.37 * sg, top); for (const x of [0.036, -0.036]) line([add(q0, add(e, [x, 0, 0])), add(q1, add(e, [x, 0, 0]))]);
      }
      // the small skid under the wingtip
      { const p = foil(wing, 0.45, 8.62 * sg, false); bar([add(p, [0.1, 0.005, 0]), add(p, [0.03, -0.045, 0]), add(p, [-0.1, -0.045, 0]), add(p, [-0.14, 0.005, 0])], 0.012, '#3A4147', 6); }
    }
    // ---- the fin and the rudder, thick smooth sections too, standing up: height, leading and trailing edge, thickness
    const fin = [[-0.32, -3.62, -5.2, 0.1], [-0.18, -3.95, -5.2, 0.1], [0.05, -4.2, -5.19, 0.1], [0.5, -4.42, -5.17, 0.092], [1, -4.6, -5.14, 0.08], [1.4, -4.72, -5.12, 0.07]];
    const up1 = (y, u, s) => { const [, l, t, d] = st(fin, y), yt = 5 * d * (0.2969 * Math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1036 * u ** 4); return [l + (t - l) * u, y, s * yt]; };
    const upright = (y0, y1, u0, u1, colOf, h) => { const n = u0 ? 5 : 10, Gf = Array.from({ length: 10 }, (_, i) => { const y = y0 + (y1 - y0) * i / 9, r = []; for (let k = 0; k <= n; k++) r.push(up1(y, u1 - (u1 - u0) * k / n, 1)); for (let k = u0 ? 0 : 1; k <= n; k++) r.push(up1(y, u0 + (u1 - u0) * k / n, -1)); return r; });
      grid(Gf, colOf, h, true, (i) => { const y = y0 + (y1 - y0) * i / 9, a = up1(y, (u0 + u1) / 2, 1); return [a[0], y, 0]; }); cap(Gf[0], colOf(Gf[0][0]), [0, -1, 0], h); cap(Gf[9], colOf(Gf[9][0]), [0, 1, 0], h); };
    upright(-0.32, 1.4, 0, 0.66, () => UP);
    { const a = up1(-0.3, 0.66, 0), b = up1(1.36, 0.66, 0); upright(-0.36, 1.36, 0.67, 1, () => ORANGE, [3, a, norm(sub(b, a))]); }
    // ---- the tailplane on top of the fin, with a rounded fairing, and its elevator
    const tail = [[0, -4.5, -5.17, 1.43, 0.075], [1.1, -4.56, -5.09, 1.43, 0.058], [1.42, -4.63, -5.03, 1.43, 0.04], [1.55, -4.75, -4.98, 1.43, 0.018]];
    for (const sg of [1, -1]) { piece(tail, 0, 1.55, 0, 0.7, sg, () => UP, undefined, 0.2); piece(tail, 0.01, 1.42, 0.71, 1, sg, () => UP, [1, onHinge(tail, 0, 0.7), [0, 0, 1]], 0.2); line([foil(tail, 0.7, 0, true), foil(tail, 0.7, 1.42 * sg, true)].map((p) => add(p, [0, GAP, 0]))); }
    bar([[-4.4, 1.43, 0], [-4.46, 1.43, 0], [-4.62, 1.43, 0], [-4.85, 1.43, 0], [-5.02, 1.43, 0]], [0.006, 0.03, 0.05, 0.045, 0.012], UP, 12);
    // the thin tube on the fin that feeds the variometer
    bar([[-4.55, 1.12, 0], [-4.25, 1.14, 0], [-4.19, 1.19, 0]], 0.007, '#6C7A84', 6);
    // ---- the wheels, half sunk into the belly, in shallow fairings; the skid at the tail
    if (!opt.ck) {
      wheel(-0.2, -0.85, 0.2, 0.13); wheel(1.9, -0.855, 0.125, 0.085);
      const pod = (x, y, l, h, w) => { const Gp = Array.from({ length: 11 }, (_, i) => { const a = -Math.PI / 2 + i / 10 * Math.PI; return Array.from({ length: 16 }, (_, j) => [x + l * Math.sin(a), y + h * Math.cos(a) * Math.sin(j / 8 * Math.PI), w * Math.cos(a) * Math.cos(j / 8 * Math.PI)]); }); grid(Gp, LOW, undefined, true, () => [x, y, 0]); };
      pod(-0.22, -0.74, 0.42, 0.13, 0.12); pod(1.86, -0.83, 0.27, 0.085, 0.085);
    }
    bar([[-4.75, -0.42, 0], [-4.95, -0.5, 0], [-5.1, -0.52, 0], [-5.2, -0.5, 0]], [0.02, 0.032, 0.03, 0.015], '#3A4147', 8);
    return { tri: K.T, lines: K.Ln, prop: null };
  }
  // ---- the cockpit, seen from the front seat: the tub and its sills, the instruments on a pod between the knees, the
  // stick, the blue airbrake lever on the left, the yellow knob that lets go of the tow cable, and the yaw string
  const GP = { x: 2.3, y0: -0.05, y1: -0.255, z: 0.205, stick: [2.14, -0.57, 0], brk: [2.2, -0.21, -0.262], str: [2.46, 0.052, 0] };
  function gliderTub() {
    const K = kit(), xs = []; for (let x = 0.5; x < 2.65; x += 0.06) xs.push(x); xs.push(2.65);
    const DK = '#2C3237', TRIM = '#ECE9E1', TUB = '#9AA3A8';
    // one surface on each side: the rounded sill along the opening, then the wall down to the middle of the floor
    for (const s of [1, -1]) {
      K.grid(xs.map((x) => { const r = GL.rim(x), o = GL.pt(x, r), q = GL.pt(x, r, 0.88), R = [o, add(mul(add(o, q), 0.5), [0, 0.012, 0]), add(q, [0, 0.008, 0])];
        for (let j = 0; j <= 10; j++) R.push(GL.pt(x, r - 0.05 + (-Math.PI / 2 - r + 0.05) * j / 10, 0.88)); return R.map((p) => [p[0], p[1], s * p[2]]); }), (p, i, j) => (j < 4 ? TRIM : p[1] < -0.55 ? '#5E676D' : TUB), undefined, false, s);
      K.bar(xs.map((x) => { const p = GL.pt(x, GL.rim(x), 0.99); return [p[0], p[1] + 0.012, s * p[2]]; }), 0.011, DK, 6);
    }
    { const R = Array.from({ length: 24 }, (_, j) => GL.pt(2.65, j / 12 * Math.PI, 0.96)); K.cap(R, '#3B4349', [-1, 0, 0]); }
    // the dark cover over the instruments, from one sill to the other and forward to the canopy's front edge
    { const X2 = [2.25, 2.26, 2.3, 2.35, 2.4, 2.45, 2.5, 2.55, 2.6, 2.645]; K.grid(X2.map((x, i) => { const e = GL.pt(x, GL.rim(x), 0.985), y = GP.y0 + 0.03 - (i ? 0 : 0.02); return Array.from({ length: 17 }, (_, j) => { const u = j / 8 - 1; return [x, y + (e[1] + 0.012 - y) * Math.pow(Math.abs(u), 2.6), u * e[2]]; }); }), DK, undefined, false, -1); }
    // the pod around the picture of the instruments, narrower below, on its stand
    for (const s of [1, -1]) K.box(GP.x - 0.012, GP.x + 0.12, GP.y1 - 0.012, GP.y0 + 0.004, s > 0 ? GP.z : -GP.z - 0.014, s > 0 ? GP.z + 0.014 : -GP.z, DK);
    K.box(GP.x - 0.012, GP.x + 0.12, GP.y1 - 0.016, GP.y1, -GP.z - 0.014, GP.z + 0.014, DK); K.box(GP.x + 0.05, GP.x + 0.13, -0.78, GP.y1 - 0.016, -0.06, 0.06, '#4A5359'); K.bar([[2.14, -0.6, 0], [2.14, -0.52, 0], [2.14, -0.46, 0]], [0.09, 0.06, 0.018], '#4A4038', 14);
    // the airbrake lever's slot, the green trim lever and the tow release
    K.box(1.8, 2.36, -0.215, -0.205, -0.31, -0.262, '#4A5359'); K.bar([[2.0, -0.3, -0.29], [2.03, -0.25, -0.27]], [0.008, 0.018], '#3FA36B'); K.bar([[2.36, -0.3, -0.25], [2.32, -0.3, -0.24], [2.305, -0.3, -0.24]], [0.006, 0.006, 0.024], '#F2C14E', 12);
    return K.T;
  }
  const gliderStick = () => { const K = kit(); K.bar([[0, 0, 0], [0.01, 0.15, 0], [-0.01, 0.27, 0]], 0.011, '#8C9298'); K.bar([[-0.01, 0.26, 0], [-0.014, 0.29, 0], [-0.02, 0.35, 0], [-0.026, 0.4, 0], [-0.03, 0.415, 0]], [0.014, 0.019, 0.021, 0.02, 0.01], '#1D2124', 12); K.bar([[-0.045, 0.385, 0], [-0.054, 0.387, 0]], 0.007, '#C2462A', 8); return K.T; };
  const gliderLever = () => { const K = kit(); K.bar([[0, -0.03, -0.02], [0, 0.02, 0]], 0.008, '#8C9298'); K.bar([[-0.038, 0.022, 0.004], [-0.034, 0.024, 0.004], [0.034, 0.024, 0.004], [0.038, 0.022, 0.004]], [0.007, 0.012, 0.012, 0.007], '#2F6FD0', 12); return K.T; };
  // the string lies back along the canopy, which rises towards the pilot, so it seems to stand up
  const gliderString = () => { const K = kit(), P0 = []; for (let i = 0; i <= 5; i++) { const x = GP.str[0] - i * 0.032; P0.push([-i * 0.032, GL.sec(x)[0] - 0.004 - GP.str[1], 0]); } K.bar(P0, 0.0035, '#D8352A', 5); K.box(-0.004, 0.018, P0[0][1] - 0.004, P0[0][1] + 0.002, -0.012, 0.012, '#ECE9E1'); return K.T; };
  function gliderPanel(c, S) {
    const W = 1024, H = 512, r = read(S), FONT = 'Inter, system-ui, sans-serif', PI2 = 2 * Math.PI;
    c.setTransform(1, 0, 0, 1, 0, 0); const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#363D43'); g.addColorStop(1, '#272C31'); c.fillStyle = g; c.fillRect(0, 0, W, H);
    const face = (x, y, R) => { c.fillStyle = '#5B636A'; c.beginPath(); c.arc(x, y, R + 9, 0, PI2); c.fill(); c.fillStyle = '#0E1114'; c.beginPath(); c.arc(x, y, R + 6, 0, PI2); c.fill(); c.fillStyle = '#16191C'; c.beginPath(); c.arc(x, y, R, 0, PI2); c.fill(); };
    const pt = (x, y, a, d) => [x + Math.sin(a) * d, y - Math.cos(a) * d], tick = (x, y, a, r0, r1, w, col = '#F1EFEA') => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(...pt(x, y, a, r0)); c.lineTo(...pt(x, y, a, r1)); c.stroke(); };
    const txt = (s, x, y, sz, col = '#F1EFEA') => { c.fillStyle = col; c.font = '700 ' + sz + 'px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, x, y); };
    const needle = (x, y, a, n, w, col = '#F6F4EF') => { c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = col; c.beginPath(); c.moveTo(-w, 16); c.lineTo(0, -n); c.lineTo(w, 16); c.closePath(); c.fill(); c.restore(); c.fillStyle = '#3A4046'; c.beginPath(); c.arc(x, y, 10, 0, PI2); c.fill(); };
    const arc = (x, y, d, a0, a1, w, col) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.arc(x, y, d, a0 - Math.PI / 2, a1 - Math.PI / 2); c.stroke(); };
    const R = 132, Y = 162;
    // airspeed in knots: green for normal flight, yellow for smooth air only, the red line; the best glide in blue
    { const x = 172, A = (v) => (20 + clamp(v, 0, 160) / 160 * 320) * Math.PI / 180; face(x, Y, R); arc(x, Y, R - 6, A(41), A(97), 11, '#3FA34D'); arc(x, Y, R - 6, A(97), A(140), 11, '#E5C02E'); tick(x, Y, A(140), R - 24, R, 7, '#D8352A');
      for (let v = 30; v <= 150; v += 10) { tick(x, Y, A(v), R - (v % 20 ? 20 : 28), R - 1, 4); if (v % 20 === 0) txt(String(v), ...pt(x, Y, A(v), R - 50), 28); } tick(x, Y, A(50), R - 28, R + 2, 7, '#6FB0E8'); txt('KT', x, Y + 48, 22, '#B9BEC2'); needle(x, Y, A(r.kt), R - 14, 8); }
    // the variometer, the largest: 0 points left, a climb turns it up and over, sink turns it down; metres a second
    { const x = 512, y = 176, R2 = 156, v = clamp(S.vario || 0, -5, 5), A = (k) => (-90 + k / 5 * 150) * Math.PI / 180; face(x, y, R2); arc(x, y, R2 - 7, A(0), A(5), 12, '#3FA34D'); arc(x, y, R2 - 7, A(-5), A(0), 12, '#7A858D');
      for (let k = -5; k <= 5; k += 0.5) { tick(x, y, A(k), R2 - (k % 1 ? 20 : 30), R2 - 1, k % 1 ? 3 : 5); if (k % 1 === 0) txt(String(Math.abs(k)), ...pt(x, y, A(k), R2 - 52), 32); }
      txt('+', x - 42, y - 44, 40, '#7CF29A'); txt('−', x - 42, y + 40, 40, '#C9D3DA'); txt('m/s', x + 58, y + 2, 24, '#B9BEC2'); needle(x, y, A(v), R2 - 16, 9, '#F5A04A'); }
    // the altimeter, feet
    { const x = 852, ft = Math.max(0, S.p[1] * 3.281); face(x, Y, R); for (let i = 0; i < 50; i++) tick(x, Y, i / 50 * PI2, R - (i % 5 ? 13 : 26), R - 1, i % 5 ? 3 : 5); for (let i = 0; i < 10; i++) txt(String(i), ...pt(x, Y, i / 10 * PI2, R - 46), 30); txt('FT', x, Y + 44, 22, '#B9BEC2'); needle(x, Y, ft / 10000 * PI2, R - 62, 11); needle(x, Y, ft / 1000 * PI2, R - 14, 7); }
    // below: the slip ball, the compass as a strip that slides, and the radio
    c.fillStyle = '#0A0C0E'; c.strokeStyle = '#5B636A'; c.lineWidth = 5; for (const [x, w] of [[52, 240], [342, 340], [732, 240]]) { rr(c, x, 384, w, 88, 14); c.fill(); c.stroke(); }
    { c.fillStyle = '#E9E6DF'; c.beginPath(); c.arc(172 + clamp(-(S.be || 0) * 420, -84, 84), 428, 24, 0, PI2); c.fill(); c.strokeStyle = '#B9BEC2'; c.lineWidth = 4; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(172 + s * 32, 394); c.lineTo(172 + s * 32, 462); c.stroke(); } }
    { c.save(); c.beginPath(); c.rect(346, 388, 332, 80); c.clip(); for (let d = -60; d <= 60; d += 1) { const q = Math.round(r.hdg / 10) * 10 + d; if (q % 10) continue; const x = 512 + (q - r.hdg) * 4.4, h = ((q % 360) + 360) % 360; c.fillStyle = '#F1EFEA'; c.fillRect(x - 2, 390, 4, q % 30 ? 14 : 24); if (q % 30 === 0) txt({ 0: 'N', 90: 'E', 180: 'S', 270: 'W' }[h] || String(h / 10), x, 442, 34, h % 90 ? '#F1EFEA' : '#F5A04A'); }
      c.fillStyle = '#F5A04A'; c.fillRect(509, 388, 6, 80); c.restore(); }
    txt('123.45', 852, 430, 46, '#7CF29A');
  }
  // ---------------- the floatplane, drawn from the anatomy page's own shape: a high wing on struts, two long floats, a
  // three-bladed propeller. Its fuselage is given in the side view's units, as in tools/drawings/floatplane.py.
  const FP = (() => {
    const X = (x) => (x - 650) / 80, Y = (y) => (195 - y) / 80;
    const F0 = [[194, 146.8, 169.5, 8], [275, 138, 182, 18], [385, 127.5, 199, 33], [496, 117.5, 215, 46], [560, 110.5, 223.5, 51.5], [600, 105.5, 226, 53], [745, 104, 220.5, 53], [765, 106.5, 218.5, 52.5],
      [785, 118.5, 216.5, 51], [806, 132, 214, 48], [820, 135.5, 212.5, 45.5], [850, 136, 210, 41], [880, 138, 205.5, 36], [898, 142.5, 200, 30], [906, 147.5, 194.5, 24.5]];
    const lin = (x) => { let i = 1; while (i < F0.length - 1 && F0[i][0] < x) i++; const a = F0[i - 1], b = F0[i], u = clamp((x - a[0]) / (b[0] - a[0]), 0, 1); return a.map((v, k) => v + (b[k] - v) * u); };
    // [top, bottom, half width] in metres at x (drawing units), the corners between stations rounded off
    const sec = (x) => { const a = lin(x - 7), b = lin(x), c = lin(x + 7), m = [1, 2, 3].map((k) => (a[k] + 2 * b[k] + c[k]) / 4); return [Y(m[0]), Y(m[1]), m[2] / 80]; };
    const E = 2.7, pt = (x, a, k = 1) => { const [t, b, w] = sec(x), c = Math.cos(a), s = Math.sin(a); return [X(x), (t + b) / 2 + (t - b) / 2 * k * Math.sign(s) * Math.pow(Math.abs(s), 2 / E), w * k * Math.sign(c) * Math.pow(Math.abs(c), 2 / E)]; };
    // the angle round the section where it reaches a height
    const ang = (x, y) => { const [t, b] = sec(x), q = clamp((y - (t + b) / 2) / ((t - b) / 2), -1, 1); return Math.asin(Math.sign(q) * Math.pow(Math.abs(q), E / 2)); };
    return { X, Y, sec, pt, ang, prop: [3.4, 0.3, 0], z: 1.35 };
  })();
  function floatHD(opt = {}) {
    const K = kit(), { grid, cap, line, bar, box } = K, { X, Y, sec, pt, ang } = FP, UP = '#F6F5F1', LOW = '#DDE2E4', DARK = '#3A4147', STRUT = '#C3CBD0', GAP = 0.004;
    // ---- the fuselage: its rows follow the windows' edges and the stripe, so these have clean outlines
    const WIN = [[531, 566], [585, 641], [660, 696], [711, 750]], XS = new Set([194, 906, 768, 806]); for (const w of WIN) w.forEach((x) => XS.add(x)); for (let x = 200; x < 906; x += 9) if (![...XS].some((v) => Math.abs(v - x) < 4)) XS.add(x); for (const x of [896, 901]) XS.add(x);
    const xs = [...XS].sort((a, b) => a - b), stripe = (x) => 172 - 9 * smooth((560 - x) / 360) + 4 * smooth((x - 700) / 200);
    const N = [3, 4, 2, 1, 6], J = N.reduce((a, b) => a + b, 0);
    const ring = (x) => {
      const top = Math.PI / 2, wt = x > 767 ? 1.05 : Math.min(ang(x, Y(123)), 1.2), a1 = Math.min(top - 0.12, wt), a2 = Math.min(a1 - 0.1, ang(x, Y(x > 767 ? 152 : 156))), a3 = Math.min(a2 - 0.03, ang(x, Y(stripe(x) - 5))), a4 = Math.min(a3 - 0.03, ang(x, Y(stripe(x) + 5))), L = [top, a1, a2, a3, a4, -top], A = [];
      N.forEach((n, i) => { for (let k = 0; k < n; k++) A.push(L[i] + (L[i + 1] - L[i]) * k / n); }); return A.concat([-top], A.slice(1).reverse().map((a) => Math.PI - a)).map((a) => pt(x, a)); };
    const G = xs.map(ring), JJ = G[0].length;
    grid(G, (p, i, j) => { const x = (xs[i] + xs[i + 1]) / 2, k = Math.min(j, JJ - 1 - j), scr = x > 768 && x < 806 && k < N[0] + N[1], win = k >= N[0] && k < N[0] + N[1] && WIN.some((w) => x > w[0] && x < w[1]);
      if (opt.ck && x < 806) return null;
      return scr || win ? 'glass' : k === 9 && x > 210 ? ORANGE : k > 12 ? LOW : UP; }, undefined, true, (i) => { const [t, b] = sec(xs[i]); return [X(xs[i]) - (i ? 0.02 : -0.05), (t + b) / 2, 0]; });
    cap(G[0], UP, [-1, 0, 0]); cap(G[G.length - 1], '#2E3A42', [1, 0, 0]);
    if (!opt.ck) for (const s of [1, -1]) {
      const sd = (x, y) => { const p = pt(x, ang(x, Y(y)), 1.006); return [p[0], p[1], s * p[2]]; }, seg = (a, b) => { const r = []; for (let k = 0; k <= 8; k++) r.push(sd(a[0] + (b[0] - a[0]) * k / 8, a[1] + (b[1] - a[1]) * k / 8)); line(r); };
      for (const [a, b] of [[704, 757], [576, 650]]) { seg([a, 119], [a, 212]); seg([b, 119], [b, 212]); seg([a, 212], [b, 212]); }
    }
    for (const x of [806, 868]) line(Array.from({ length: 33 }, (_, j) => pt(x, j / 16 * Math.PI, 1.005)));
    // the exhaust pipe, below the cowling on the right
    bar([[X(846), Y(207), 0.24], [X(838), Y(216), 0.27], [X(822), Y(221), 0.28]], 0.05, '#6B6F72', 10);
    // ---- wings and tail: smooth sections through stations [z, leading edge, trailing edge, height, thickness]
    const st = (S0, z) => { let i = 1; while (i < S0.length - 1 && S0[i][0] < z) i++; const a = S0[i - 1], b = S0[i], u = clamp((z - a[0]) / (b[0] - a[0]), 0, 1); return a.map((v, k) => v + (b[k] - v) * u); };
    const half = (d, u) => 5 * d * (0.2969 * Math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1036 * u ** 4);
    const foil = (S0, u, z, up) => { const [, l, t, y, d] = st(S0, Math.abs(z)); return [l + (t - l) * u, y + 0.48 * d * u * (1 - u) + (up ? 1 : -1) * half(d, u), z]; };
    const mid = (S0, u, z) => mul(add(foil(S0, u, z, true), foil(S0, u, z, false)), 0.5);
    const piece = (S0, z0, z1, u0, u1, sg, col, h, dz = 0.5) => {
      const n = u0 ? 5 : 11, cu = (f) => (1 - Math.cos(Math.PI * f)) / 2, m = Math.max(1, Math.ceil((z1 - z0) / dz)), zs = Array.from({ length: m + 1 }, (_, k) => sg * (z0 + (z1 - z0) * k / m));
      const Gw = zs.map((z) => { const r = []; for (let k = 0; k <= n; k++) r.push(foil(S0, u1 - (u1 - u0) * cu(k / n), z, true)); for (let k = u0 ? 0 : 1; k <= n; k++) r.push(foil(S0, u0 + (u1 - u0) * cu(k / n), z, false)); return r; });
      grid(Gw, col, h, true, (i) => mid(S0, (u0 + u1) / 2, zs[i])); cap(Gw[0], col, [0, 0, -sg], h); cap(Gw[m], col, [0, 0, sg], h);
    };
    const wy = (z) => 1.19 + 0.0205 * z, W0 = [[0, 1.075, -1.125, wy(0), 0.25], [6.7, 1.075, -1.125, wy(6.7), 0.23], [7.05, 1.03, -1.1, wy(7.05), 0.18], [7.22, 0.9, -1.02, wy(7.22), 0.11], [7.3, 0.7, -0.9, wy(7.3), 0.04]], H = 0.755;
    const T0 = [[0, X(310), X(178), 0.4, 0.115], [1.75, X(275), X(180), 0.42, 0.08], [1.93, X(266), X(184), 0.42, 0.055], [2, X(252), X(192), 0.42, 0.02]], HT = 0.66;
    for (const s of [1, -1]) {
      const z0 = opt.ck ? 0.7 : 0;
      piece(W0, z0, 6.7, 0, H, s, UP); piece(W0, 6.7, 7.3, 0, H, s, ORANGE, undefined, 0.09); piece(W0, 6.7, 7.3, H, 1, s, ORANGE, undefined, 0.09); if (!opt.ck) piece(W0, 0, 0.7, H, 1, s, UP);
      piece(W0, 0.72, 3.66, H + 0.01, 1, s, UP, [4, mid(W0, H, 0.72 * s), [0, 0, 1]]);
      { const a = mid(W0, H, 3.7 * s), b = mid(W0, H, 6.68 * s); piece(W0, 3.7, 6.68, H + 0.01, 1, s, UP, [2, a, norm(sub(a, b))]); }
      line([0.7, 6.7].map((z) => add(foil(W0, H, z * s, true), [0, GAP, 0]))); for (const z of [0.71, 3.68, 6.69]) line([H, 1].map((u) => add(foil(W0, u, z * s, true), [0, GAP, 0])));
      // the strut of the wing, flattened like a small wing, from the fuselage to the middle of the wing's underside
      const a = [0.02, Y(211), 0.5 * s], b = [0.42, foil(W0, 0.3, 4 * s, false)[1] + 0.02, 4 * s], d = norm(sub(b, a)), nn = norm(cross(d, [1, 0, 0]));
      const Gs = [0, 1].map((f) => Array.from({ length: 14 }, (_, k) => { const q = k / 7 * Math.PI; return add(add(a, mul(sub(b, a), f)), add([Math.cos(q) * 0.085, 0, 0], mul(nn, Math.sin(q) * 0.028))); })); grid(Gs, UP, undefined, true, (i) => i ? b : a);
      // ---- the tailplane and its elevator
      piece(T0, 0, 2, 0, HT, s, UP, undefined, 0.12); piece(T0, 0.17, 1.96, HT + 0.012, 1, s, UP, [1, mid(T0, HT, 0), [0, 0, 1]], 0.12); line([0.15, 1.96].map((z) => add(foil(T0, HT, z * s, true), [0, GAP, 0])));
    }
    // ---- the fin and the rudder, standing up: height, leading edge, trailing edge, thickness
    const V0 = [[0.34, X(318), X(170), 0.12], [0.66, X(294), X(172), 0.115], [1.6, X(232), X(181), 0.08], [1.76, X(222), X(184), 0.055], [1.82, X(214), X(190), 0.02]], HF = 0.6;
    const vp = (y, u, s) => { const [, l, t, d] = st(V0, y); return [l + (t - l) * u, y, s * half(d, u)]; };
    const upright = (y0, y1, u0, u1, col, h) => { const n = u0 ? 5 : 10, M = 14, ys = Array.from({ length: M + 1 }, (_, i) => y0 + (y1 - y0) * (1 - (1 - i / M) ** 1.5)), Gf = ys.map((y) => { const r = []; for (let k = 0; k <= n; k++) r.push(vp(y, u1 - (u1 - u0) * k / n, 1)); for (let k = u0 ? 0 : 1; k <= n; k++) r.push(vp(y, u0 + (u1 - u0) * k / n, -1)); return r; });
      grid(Gf, col, h, true, (i) => [vp(ys[i], (u0 + u1) / 2, 1)[0], ys[i], 0]); cap(Gf[0], col, [0, -1, 0], h); cap(Gf[M], col, [0, 1, 0], h); };
    upright(0.34, 1.82, 0, HF, UP); { const a = vp(0.66, HF, 0), b = vp(1.8, HF, 0); upright(0.66, 1.8, HF + 0.012, 1, ORANGE, [3, a, norm(sub(b, a))]); }
    // ---- the propeller: three twisted blades and a pointed spinner, turning together
    { const [cx, cy] = FP.prop, h = [5, FP.prop, [1, 0, 0]];
      for (let b = 0; b < 3; b++) { const f = b / 3 * 2 * Math.PI + 0.3, er = [0, Math.cos(f), Math.sin(f)], et = [0, -Math.sin(f), Math.cos(f)];
        const R0 = [[0.1, 0.05, 1.1, 0.05], [0.22, 0.075, 0.95, 0.034], [0.4, 0.095, 0.72, 0.022], [0.7, 0.092, 0.46, 0.015], [0.95, 0.075, 0.34, 0.01], [1.05, 0.03, 0.3, 0.005]];
        const Gp = R0.map(([r, w, th, d]) => { const c = add(mul(et, Math.cos(th)), [Math.sin(th), 0, 0]), n = add(mul(et, -Math.sin(th)), [Math.cos(th), 0, 0]); return Array.from({ length: 12 }, (_, k) => { const q = k / 6 * Math.PI; return add(FP.prop, add(mul(er, r), add(mul(c, Math.cos(q) * w), mul(n, Math.sin(q) * d)))); }); });
        grid(Gp, (p) => Math.hypot(p[1] - cy, p[2]) > 0.93 ? ORANGE : '#2F363B', h, true, (i) => add(FP.prop, mul(er, R0[i][0]))); cap(Gp[5], ORANGE, er, h); }
      const Sp = [[3.2, 0.2], [3.3, 0.205], [3.42, 0.185], [3.54, 0.14], [3.62, 0.085], [3.665, 0.03], [3.675, 0.004]].map(([x, r]) => Array.from({ length: 24 }, (_, k) => [x, cy + r * Math.cos(k / 12 * Math.PI), r * Math.sin(k / 12 * Math.PI)])); grid(Sp, ORANGE, h, true, (i) => [Sp[i][0][0] - 0.05, cy, 0]); cap(Sp[0], '#2E3A42', [-1, 0, 0], h); }
    // ---- the floats: a flat deck with round shoulders, upright sides, a V-shaped bottom, and the step in the middle
    const FX = (x) => (x - 556) / 85, FY = (y) => -1.87 + (298 - y) / 80;
    const FORE = [[560, 249.5, 281, 298, 29], [700, 249, 280, 298, 29], [780, 248.2, 277.5, 297, 28], [825, 248.8, 271, 289, 22], [848, 251.5, 265, 277, 13], [858, 255, 260.5, 267, 6], [862, 257.5, 258.5, 260, 0.6]], AFT = [[262, 258.5, 261, 263, 4], [274, 255.5, 263, 268, 9], [310, 251.8, 267, 278, 16], [440, 250, 273, 284.5, 25], [560, 249.5, 276, 290, 29]];
    const cub = (Q, x) => { let i = 1; while (i < Q.length - 1 && Q[i][0] < x) i++; const a = Q[i - 1], b = Q[i], p = Q[Math.max(0, i - 2)], n = Q[Math.min(Q.length - 1, i + 1)], h = b[0] - a[0], u = clamp((x - a[0]) / h, 0, 1), u2 = u * u, u3 = u2 * u;
      return a.map((v, k) => { if (!k) return x; const s = (b[k] - v) / h, sa = a === p ? s : ((v - p[k]) / (a[0] - p[0]) + s) / 2, sb = b === n ? s : ((n[k] - b[k]) / (n[0] - b[0]) + s) / 2; return (2 * u3 - 3 * u2 + 1) * v + (u3 - 2 * u2 + u) * h * sa + (3 * u2 - 2 * u3) * b[k] + (u3 - u2) * h * sb; }); };
    const deck = (x) => FY(cub(x < 560 ? AFT : FORE, x)[1]);
    for (const s of [1, -1]) {
      const z = FP.z * s;
      for (const Q of [FORE, AFT]) {
        const A0 = Q[0][0], A1 = Q[Q.length - 1][0], M = 26, R = Array.from({ length: M + 1 }, (_, i) => cub(Q, A0 + (A1 - A0) * (Q === FORE ? 1 - (1 - i / M) ** 1.7 : (i / M) ** 1.6))), W = (i) => [FX(R[i][0]) - 0.02, (FY(R[i][1]) + FY(R[i][3])) / 2, z];
        // over the deck from side to side; then on each side the bottom, from the sharp edge to the keel
        grid(R.map(([x, d, c, , w]) => { const e = Math.min(7, (c - d) * 0.5), P1 = [[1, c - d], [1, e], [0.95, 3.6], [0.8, 1.6], [0.55, 0.5]].map(([a, b]) => [a, Math.min(b, c - d)]); return [...P1.map(([a, b]) => [FX(x), FY(d + b), z - a * w / 80]), [FX(x), FY(d), z], ...P1.slice().reverse().map(([a, b]) => [FX(x), FY(d + b), z + a * w / 80])]; }), (p, i, j) => j > 3 && j < 6 && p[0] > -1.8 && p[0] < 2.7 ? '#79838A' : UP, undefined, false, W);
        for (const e of [1, -1]) grid(R.map(([x, , c, k, w]) => [0, 0.25, 0.5, 0.75, 1].map((f) => [FX(x), FY(c + (k - c) * (f + 0.2 * f * (1 - f))), z + e * (1 - f) * w / 80])), LOW, undefined, false, W);
      }
      // the step itself, and the end of the stern
      const face = (q, out) => { const L = [[-1, q[2]], [0, q[3]], [1, q[2]], [0.95, q[1] + 3.6], [0, q[1]], [-0.95, q[1] + 3.6]].map(([a, y]) => [FX(q[0]), FY(y), z + a * q[4] / 80]); cap(L, '#A9B2B7', out); }; face(FORE[0], [-1, 0, 0]); face(AFT[0], [-1, 0, 0]);
      // the small water rudder behind it, two cleats, and the lids over the compartments
      box(FX(248), FX(262), FY(290), FY(258), z - 0.013, z + 0.013, DARK); bar([[FX(263), FY(254), z], [FX(263), FY(289), z]], 0.018, STRUT, 8);
      for (const x of [812, 330]) { const y = deck(x); bar([[FX(x) - 0.09, y + 0.055, z], [FX(x) + 0.09, y + 0.055, z]], 0.014, STRUT, 6); bar([[FX(x), y - 0.02, z], [FX(x), y + 0.055, z]], 0.016, STRUT, 6); }
      for (const x of [400, 480, 660, 740]) { const y = deck(x), q = z + 0.21 * s; bar([[FX(x), y - 0.04, q], [FX(x), y + 0.004, q]], 0.032, DARK, 10); }
      // the struts down to the float, each from the fuselage's lower edge, with a plate where it meets the deck
      const f0 = [X(716), Y(213), 0.42 * s], r0 = [X(520), Y(211), 0.38 * s], f1 = [f0[0] + 0.1, deck(690), z - 0.05 * s], r1 = [r0[0] - 0.1, deck(440), z - 0.05 * s];
      f1[1] = deck(f1[0] * 85 + 556); r1[1] = deck(r1[0] * 85 + 556);
      for (const [a, b] of [[f0, f1], [r0, r1], [add(f0, [-0.12, 0, 0]), add(r1, [0.16, 0.01, 0])]]) bar([a, b], 0.036, STRUT, 10);
      for (const p of [f1, r1]) box(p[0] - 0.13, p[0] + 0.13, p[1] - 0.02, p[1] + 0.022, p[2] - 0.075, p[2] + 0.075, '#98A3AA');
      // the step below the pilot's door
      const q = [X(735), Y(236), 0.72 * s]; for (const d of [-0.1, 0.1]) bar([[q[0] + d, Y(212), 0.5 * s], [q[0] + d, q[1], q[2]]], 0.013, STRUT, 6); box(q[0] - 0.16, q[0] + 0.16, q[1] - 0.012, q[1] + 0.012, q[2] - 0.06, q[2] + 0.06, DARK);
    }
    // the bars that hold the floats apart
    for (const x of [1.05, -1.35]) bar([[x, deck(x * 85 + 556) - 0.06, -1.05], [x, deck(x * 85 + 556) - 0.06, 1.05]], 0.032, STRUT, 10);
    // the aerial on the roof
    if (!opt.ck) bar([[X(505), Y(118), 0], [X(498), Y(100), 0]], [0.02, 0.008], DARK, 6);
    return { tri: K.T, lines: K.Ln, prop: { c: FP.prop, a: [1, 0, 0], r: 1.05 } };
  }
  // ---- the cockpit from the left seat: wide, with windows all round, the panel, two yokes and the engine's three levers
  const FC = { of: [0.874, 0.333, 0], x: 1.5, y0: 0.66, y1: 0.174, z: 0.486 }; // of: from the trainer's panel to this one
  function floatCabin() {
    const K = kit(), { grid, bar, box } = K, PANEL = '#4A5258', DK = '#2F363B', TRIM = '#D8D4CA', ROOF = '#EFEBE1', WALL = '#C9C6BC', FLOOR = '#5E666C', W = 0.625, { x, y0, y1, z } = FC;
    // the panel around its picture, down to the pedestal, and the rounded cover above it reaching to the windscreen
    for (const s of [1, -1]) box(x, x + 0.04, y1, y0 + 0.012, Math.min(s * z, s * W), Math.max(s * z, s * W), PANEL);
    box(x, x + 0.04, 0.03, y1, -W, W, PANEL); box(x, x + 0.04, y0, y0 + 0.012, -z, z, PANEL);
    { const L = [[1.47, 0.655], [1.44, 0.665], [1.432, 0.68], [1.445, 0.697], [1.5, 0.71], [1.7, 0.725], [1.94, 0.735]]; grid(L.map(([a, b]) => Array.from({ length: 21 }, (_, j) => { const u = j / 10 - 1; return [a, b - 0.05 * Math.pow(Math.abs(u), 6), u * W]; })), DK, undefined, false, () => [1.7, 0.4, 0]); }
    grid([-0.5, 1.5].map((a) => [-W, 0, W].map((c) => [a, -0.34, c])), FLOOR, undefined, false, () => [0, -1, 0]);
    for (const s of [1, -1]) {
      // the wall below the window, its rounded sill, the armrest and the door's handle
      const R = [[-0.34, 0.6], [-0.1, 0.63], [0.2, 0.64], [0.4, 0.635], [0.455, 0.62], [0.48, 0.595], [0.485, 0.57], [0.465, 0.56]]; grid([-0.5, 0.2, 0.9, 1.54].map((a) => R.map(([b, c]) => [a, b, c * s])), (p) => p[1] > 0.42 ? TRIM : WALL, undefined, false, () => [0.5, 0.2, 1.2 * s]);
      bar([[0.55, 0.3, 0.6 * s], [0.6, 0.3, 0.565 * s], [1.05, 0.3, 0.565 * s], [1.1, 0.3, 0.6 * s]], 0.028, '#6F6B64', 10); bar([[1.18, 0.36, 0.6 * s], [1.28, 0.36, 0.585 * s]], 0.012, '#C9C4B8', 8);
      // the posts: behind the pilot, ahead of the door, and the windscreen's, slanting down to the cover's front corner
      bar([[0.14, 0.46, 0.6 * s], [0.14, 0.9, 0.595 * s], [0.14, 1.05, 0.56 * s]], 0.045, TRIM, 10);
      bar([[1.4, 1.06, 0.575 * s], [1.6, 0.94, 0.59 * s], [1.93, 0.72, 0.6 * s]], 0.028, DK, 10); bar([[1.41, 1.04, 0.585 * s], [1.4, 0.75, 0.6 * s], [1.4, 0.46, 0.605 * s]], 0.022, TRIM, 10);
      bar([[-0.5, 1.045, 0.575 * s], [0.4, 1.045, 0.575 * s], [1.42, 1.055, 0.575 * s]], 0.035, TRIM, 10);
      // the sun visor, folded up
      box(1.22, 1.4, 1.035, 1.047, s > 0 ? 0.08 : -0.46, s > 0 ? 0.46 : -0.08, '#7B8389');
      // the seats
      box(0.05, 0.62, -0.05, 0.1, s > 0 ? 0.07 : -0.44, s > 0 ? 0.44 : -0.07, '#56708A'); box(-0.06, 0.09, 0.05, 0.72, s > 0 ? 0.09 : -0.42, s > 0 ? 0.42 : -0.09, '#56708A');
    }
    grid([-0.5, 0.4, 1.42].map((a) => Array.from({ length: 13 }, (_, j) => { const u = j / 6 - 1; return [a, 1.085 - 0.035 * u * u, u * 0.6]; })), ROOF, undefined, false, () => [0.5, 2, 0]);
    bar([[1.42, 1.055, -0.58], [1.43, 1.075, 0], [1.42, 1.055, 0.58]], 0.03, TRIM, 10);
    // the compass on the windscreen's top edge; the pedestal, with the trim wheel; the handle that lifts the water rudders
    bar([[1.445, 1.03, 0], [1.445, 0.985, 0]], 0.012, DK, 8); box(1.41, 1.48, 0.935, 0.99, -0.035, 0.035, '#4A5056'); box(1.406, 1.41, 0.945, 0.98, -0.024, 0.024, '#E9E2CC');
    box(1.24, 1.54, -0.34, 0.06, -0.09, 0.09, '#3B4349'); K.wheel(1.235, -0.1, 0.09, 0.03);
    bar([[0.95, -0.32, 0.02], [1.0, -0.12, 0.02]], 0.01, '#8C9298', 8); bar([[1.0, -0.12, -0.02], [1.0, -0.12, 0.06]], 0.016, '#2F6FD0', 10);
    return K.T;
  }
  const floatKnob = () => { const K = kit(); K.bar([[0.02, 0, 0], [-0.06, 0, 0]], 0.009, '#8C9298'); K.bar([[-0.055, 0, 0], [-0.065, 0, 0], [-0.095, 0, 0], [-0.105, 0, 0]], [0.012, 0.024, 0.024, 0.012], '#2F6FD0', 12); return K.T; };
  PLANES.floatplane.model = floatHD;
  PLANES.floatplane.cockpit = () => ({ ext: floatHD({ ck: true }).tri, cabin: floatCabin(), yoke: yokeMesh(), thr: knobMesh('thr'), mix: knobMesh('mix'), flap: knobMesh('flap'), pitch: floatKnob() });
  PLANES.floatplane.face = [[FC.x - 0.004, FC.y0, -FC.z], [FC.x - 0.004, FC.y0, FC.z], [FC.x - 0.004, FC.y1, FC.z], [FC.x - 0.004, FC.y1, -FC.z]];
  PLANES.floatplane.hands = (S) => {
    const th = (S.ai || 0) * 1.1, co = Math.cos(th), si = Math.sin(th), o = body(CK.yoke[0], CK.yoke[1], 0), F = FC.of, y = (z) => ['yoke', [o[0] + F[0] - (S.el || 0) * 0.065, o[1] + F[1], z], [1, 0, 0, 0, co, si, 0, -si, co]];
    return [y(-CK.seatZ / UPM), y(CK.seatZ / UPM), ['thr', add(F, [S.thr * 0.07, 0, 0]), ID3], ['mix', F, ID3], ['pitch', [FC.x, FC.y0 - 0.523, -0.065], ID3], ['flap', add(F, [0, -S.fl * 6 / UPM, 0]), ID3]];
  };
  PLANES.glider.model = gliderHD; PLANES.glider.cockpit = () => ({ ext: gliderHD({ ck: true }).tri, cabin: gliderTub(), stick: gliderStick(), lever: gliderLever(), string: gliderString() });
  PLANES.glider.panel = gliderPanel; PLANES.glider.face = [[GP.x - 0.013, GP.y0, -GP.z], [GP.x - 0.013, GP.y0, GP.z], [GP.x - 0.013, GP.y1, GP.z], [GP.x - 0.013, GP.y1, -GP.z]];
  // what moves in the cockpit: the stick with the elevator and the ailerons, the lever back as the airbrakes come out, and
  // the string with the air that comes from one side
  PLANES.glider.hands = (S) => {
    const a = (S.el || 0) * 0.3, b = (S.ai || 0) * 0.35, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), y = clamp(-(S.be || 0) * 2.2, -0.9, 0.9), cy = Math.cos(y), sy = Math.sin(y);
    return [['stick', GP.stick, [ca, sa, 0, -sa * cb, ca * cb, sb, sa * sb, -ca * sb, cb]], ['lever', add(GP.brk, [-0.1 * S.fl, 0, 0]), ID3], ['string', GP.str, [cy, 0, sy, 0, 1, 0, -sy, 0, cy]]];
  };
  // ---------------- the airliner: a round fuselage, low swept wings with curved tips, an engine under each, and wheels that
  // fold away. Body metres; its wheels, engines, wingtips and tail are where the flight model has them.
  const AL = (() => {
    // the fuselage: x, top, bottom, half width, from the tail to the nose, joined by smooth curves
    const F0 = [[-20.5, 1.42, 1.12, 0.14], [-20.2, 1.5, 1.04, 0.24], [-19.4, 1.62, 0.86, 0.46], [-17, 1.86, 0.26, 0.98], [-14, 2.03, -0.55, 1.47], [-11, 2.1, -1.3, 1.81], [-9, 2.12, -1.68, 1.93], [-7, 2.13, -1.88, 1.98], [-5.5, 2.13, -1.93, 1.98],
      [9, 2.13, -1.93, 1.98], [11, 2.12, -1.93, 1.975], [12.2, 2.07, -1.915, 1.94], [13.2, 1.93, -1.885, 1.85], [14, 1.66, -1.84, 1.71], [14.6, 1.34, -1.785, 1.55], [15.2, 0.93, -1.7, 1.33], [15.8, 0.56, -1.57, 1.08], [16.3, 0.27, -1.4, 0.82], [16.7, 0.02, -1.18, 0.55], [16.92, -0.19, -0.97, 0.31], [17, -0.42, -0.72, 0.1]];
    const sec = (x) => { let i = 1; while (i < F0.length - 1 && F0[i][0] < x) i++; const a = F0[i - 1], b = F0[i], p = F0[Math.max(0, i - 2)], n = F0[Math.min(F0.length - 1, i + 1)], h = b[0] - a[0], u = clamp((x - a[0]) / h, 0, 1), u2 = u * u, u3 = u2 * u;
      return [1, 2, 3].map((k) => { const s = (b[k] - a[k]) / h, lim = (m) => Math.sign(s) * Math.min(Math.abs(m), 3 * Math.abs(s)), sa = a === p ? s : lim(((a[k] - p[k]) / (a[0] - p[0]) + s) / 2), sb = b === n ? s : lim(((n[k] - b[k]) / (n[0] - b[0]) + s) / 2); return (2 * u3 - 3 * u2 + 1) * a[k] + (u3 - 2 * u2 + u) * h * sa + (3 * u2 - 2 * u3) * b[k] + (u3 - u2) * h * sb; }); };
    // a point on the skin at x, a round from the right side (0) over the top (90°), o metres outside it
    const pt = (x, a, o = 0) => { const [t, b, w] = sec(x); return [x, (t + b) / 2 + ((t - b) / 2 + o) * Math.sin(a), (w + o) * Math.cos(a)]; };
    const ang = (x, y) => { const [t, b] = sec(x); return Math.asin(clamp((y - (t + b) / 2) / ((t - b) / 2), -1, 1)); };
    return { sec, pt, ang, eng: [0, -1.47, 5.8] };
  })();
  function airHD(opt = {}) {
    const K = kit(), { grid, cap, line, bar, box, tri } = K, { sec, pt, ang } = AL, UP = '#F6F5F1', LOW = '#C9D1D6', WING = '#DCE2E5', DARK = '#3A4147', LIP = '#C3CBD0', GAP = 0.012, PI = Math.PI;
    if (opt.ck) return { tri: [], lines: [], prop: null }; // the pilots see neither the wings nor the nose from their seats
    const lo = !!opt.far; // a lighter copy, for the ones parked at the terminal
    // ---- the fuselage: closer rows where it curves; the colours meet on a level line
    const xs = []; for (let x = -20.5; x < 17;) { xs.push(x); x += (x < -5 ? 0.75 : x < 9 ? 2.4 : x < 13 ? 0.5 : x < 16 ? 0.25 : x < 16.8 ? 0.13 : 0.05) * (lo ? 1.8 : 1); } xs.push(17);
    const N = lo ? 7 : 13, ring = (x) => { const a0 = ang(x, clamp(-0.75, sec(x)[1] + 0.02, 9)), A = []; for (let k = 0; k < N; k++) A.push(PI / 2 + (a0 - PI / 2) * k / N); for (let k = 0; k <= N; k++) A.push(a0 + (-PI / 2 - a0) * k / N); return A.concat(A.slice(1, -1).reverse().map((a) => PI - a)).map((a) => pt(x, a)); };
    const G = xs.map(ring), J = G[0].length;
    grid(G, (p, i, j) => Math.min(j, J - 1 - j) < N ? UP : LOW, undefined, true, (i) => { const [t, b] = sec(xs[i]); return [xs[i] - 0.25, (t + b) / 2, 0]; });
    cap(G[0], DARK, [-1, 0, 0]); cap(G[G.length - 1], UP, [1, 0, 0]);
    // the windows lie just outside the skin: a patch between four corners (x and the angle round), bent with it
    const patch = (C, col, m = 6, o = GAP) => { for (const s of [1, -1]) grid(Array.from({ length: m + 1 }, (_, i) => Array.from({ length: m + 1 }, (_, j) => { const u = i / m, v = j / m, q = [0, 1].map((k) => (1 - u) * (1 - v) * C[0][k] + u * (1 - v) * C[1][k] + u * v * C[2][k] + (1 - u) * v * C[3][k]), P0 = pt(q[0], q[1], o); return [P0[0], P0[1], s * P0[2]]; })), col, undefined, false, (i, j) => [C[0][0] - 0.8, 0, 0]); };
    const D = PI / 180, FW = [[[15.36, 86.5 * D], [15.17, 38 * D], [14.28, 50 * D], [14.5, 87 * D]], [[15.1, 35 * D], [14.62, 14 * D], [13.72, 30 * D], [14.2, 47.5 * D]], [[14.52, 13 * D], [13.72, 11 * D], [13.12, 23 * D], [13.62, 28 * D]]];
    for (const C of FW) { const m = C.reduce((a, c) => [a[0] + c[0] / 4, a[1] + c[1] / 4], [0, 0]); patch(C.map(([x, a]) => [m[0] + (x - m[0]) * 1.07, Math.min(m[1] + (a - m[1]) * 1.09, PI / 2)]), '#5A646B', 6, 0.006); patch(C, 'glass', 6, 0.02); }
    // the cabin's windows, small and rounded, with a gap at each door
    for (let x = -14.2; x < 11.2; x += 0.53) { if ([1.7, 0.6].some((d) => Math.abs(x - d) < 0.05)) continue; for (const s of [1, -1]) { const R = Array.from({ length: lo ? 6 : 10 }, (_, k, n = lo ? 6 : 10) => { const q = (k + 0.5) / n * 2 * PI, y = 0.62 + 0.17 * Math.sin(q), P0 = pt(x + 0.115 * Math.cos(q), ang(x, y), GAP); return [P0[0], P0[1], s * P0[2]]; }); cap(R, 'glass', [0, 0.1, s]); } }
    if (!lo) for (const s of [1, -1]) {
      const sd = (x, y) => { const P0 = pt(x, ang(x, y), 0.02); return [P0[0], P0[1], s * P0[2]]; }, rect = (x0, x1, y0, y1) => { const r0 = []; for (const [a, b] of [[[x0, y0], [x1, y0]], [[x1, y0], [x1, y1]], [[x1, y1], [x0, y1]], [[x0, y1], [x0, y0]]]) for (let k = 0; k <= 8; k++) r0.push(sd(a[0] + (b[0] - a[0]) * k / 8, a[1] + (b[1] - a[1]) * k / 8)); line(r0); };
      rect(11.75, 12.6, -0.4, 1.45); rect(-15.4, -14.65, -0.3, 1.4); rect(0.9, 1.4, -0.05, 1.05); rect(0, 0.5, -0.05, 1.05); if (s > 0) { rect(6.6, 8.4, -1.55, -0.45); rect(-9.3, -7.5, -1.35, -0.45); }
    }
    // ---- wings and tail: smooth sections through stations [z, leading edge, trailing edge, height, thickness]
    const st = (S0, z) => { let i = 1; while (i < S0.length - 1 && S0[i][0] < z) i++; const a = S0[i - 1], b = S0[i], u = clamp((z - a[0]) / (b[0] - a[0]), 0, 1); return a.map((v, k) => v + (b[k] - v) * u); };
    const half = (d, u) => 5 * d * (0.2969 * Math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1036 * u ** 4);
    const foil = (S0, u, z, up) => { const [, l, t, y, d] = st(S0, Math.abs(z)); return [l + (t - l) * u, y + 0.35 * d * u * (1 - u) + (up ? 1 : -1) * half(d, u), z]; };
    const mid = (S0, u, z) => mul(add(foil(S0, u, z, true), foil(S0, u, z, false)), 0.5);
    const piece = (S0, z0, z1, u0, u1, sg, col, h, dz = 1) => {
      const n = u0 ? 4 : lo ? 7 : 11, cu = (f) => (1 - Math.cos(PI * f)) / 2, m = Math.max(1, Math.ceil((z1 - z0) / dz / (lo ? 2 : 1))), zs = Array.from({ length: m + 1 }, (_, k) => sg * (z0 + (z1 - z0) * k / m));
      const Gw = zs.map((z) => { const r0 = []; for (let k = 0; k <= n; k++) r0.push(foil(S0, u1 - (u1 - u0) * cu(k / n), z, true)); for (let k = u0 ? 0 : 1; k <= n; k++) r0.push(foil(S0, u0 + (u1 - u0) * cu(k / n), z, false)); return r0; });
      grid(Gw, col, h, true, (i) => mid(S0, (u0 + u1) / 2, zs[i])); cap(Gw[0], col, [0, 0, -sg], h); cap(Gw[m], col, [0, 0, sg], h);
    };
    const wy = (z) => -1.2 + 0.0885 * z, LE = (z) => 5.4 - 0.475 * z, TE = (z) => z < 6.4 ? -1.7 : -1.7 - (z - 6.4) * 0.25, W0 = [0, 2, 4.2, 6.4, 9, 12, 15, 17.1].map((z) => [z, LE(z), TE(z), wy(z), (LE(z) - TE(z)) * (0.15 - 0.0025 * z)]), H = 0.76;
    const T0 = [[0, -14.3, -18.2, 0.95, 0.42], [5.9, -17.35, -18.95, 1.5, 0.15], [6.2, -17.75, -19, 1.53, 0.07]], HT = 0.7;
    const [ex, ey, ez] = AL.eng;
    for (const s of [1, -1]) {
      const hinge = (S0, u, a, b) => { const A = mid(S0, u, a * s), B = mid(S0, u, b * s); return [A, mul(norm(sub(B, A)), s)]; };
      piece(W0, 0, 17.1, 0, H, s, WING); piece(W0, 0, 2.15, H, 1, s, WING); piece(W0, 6.28, 6.5, H, 1, s, WING); piece(W0, 13.22, 13.4, H, 1, s, WING); piece(W0, 16.72, 17.1, H, 1, s, WING);
      piece(W0, 2.2, 6.24, H + 0.01, 1, s, LIP, [4, ...hinge(W0, H, 2.2, 6.24)]); piece(W0, 6.54, 13.18, H + 0.01, 1, s, LIP, [4, ...hinge(W0, H, 6.54, 13.18)]);
      { const [a, d] = hinge(W0, H, 13.44, 16.68); piece(W0, 13.44, 16.68, H + 0.01, 1, s, WING, [2, a, mul(d, -s)]); }
      // the curved tip: sections on an arc, each turned a little more upright, getting smaller to the top
      { const M = 9, G2 = Array.from({ length: M + 1 }, (_, i) => { const f = i / M, a = Math.atan(0.0885) + Math.min(1, f * 1.7) * 1.2, r0 = 0.55, z = f < 0.59 ? 17.1 + r0 * Math.sin(a) - r0 * 0.088 : 17.1 + r0 * Math.sin(1.288) - r0 * 0.088 + (f - 0.59) * 0.75, y = f < 0.59 ? wy(17.1) + r0 * (1 - Math.cos(a)) : wy(17.1) + r0 * 0.72 + (f - 0.59) * 3.6, c = 2.35 * (1 - 0.62 * f), l = LE(17.1) - (f < 0.3 ? f * 0.9 : 0.27 + (f - 0.3) * 2), d = 0.24 * (1 - 0.7 * f), c1 = f ? c : LE(17.1) - TE(17.1);
          const ny = Math.cos(a), nz = -Math.sin(a); return Array.from({ length: 16 }, (_, k) => { const u = (1 - Math.cos(k / 8 * PI)) / 2, q = (k < 8 ? 1 : -1) * half(d, 1 - u); return [l - c1 * (1 - u), y + ny * q, s * (z + nz * q)]; }); });
        const cc = G2.map((R) => mul(R.reduce((a, p) => add(a, p), [0, 0, 0]), 1 / R.length)); grid(G2, (p) => p[1] > 0.85 ? ORANGE : WING, undefined, true, (i) => cc[i]); cap(G2[M], ORANGE, [0, 1, 0]); }
      // the spoilers: panels on top of the wing, hinged at their front edge
      for (const [a, b] of [[2.7, 6], [6.9, 9], [9.1, 11.2], [11.3, 13]]) { const Q = (u, z, o) => add(foil(W0, u, z * s, true), [0, o, 0]), h = [4.4, Q(0.6, a, 0), mul(norm(sub(Q(0.6, b, 0), Q(0.6, a, 0))), -s)], U = [0.6, 0.67, 0.745];
        grid([a, b].map((z) => [...U.map((u) => Q(u, z, 0.025)), ...U.slice().reverse().map((u) => Q(u, z, 0.004))]), LIP, h, true, (i) => Q(0.67, i ? b : a, 0.014)); line([[0.6, a], [0.745, a], [0.745, b], [0.6, b], [0.6, a]].map(([u, z]) => Q(u, z, 0.03))); }
      // the fairings of the flaps' tracks, under the wing
      for (const z of [4.4, 8.4, 11.6]) { const p0 = foil(W0, 0.52, z * s, false), p1 = foil(W0, 0.98, z * s, false); bar([0, 0.15, 0.4, 0.7, 0.92, 1].map((f) => add(add(p0, mul(sub(p1, p0), f * 1.12)), [0, -0.1 + 0.06 * f, 0])), [0.02, 0.1, 0.16, 0.14, 0.07, 0.01], WING, lo ? 6 : 10); }
      line([2.2, 13.18].map((z) => add(foil(W0, H, z * s, true), [0, GAP, 0]))); line([13.44, 16.68].map((z) => add(foil(W0, H, z * s, true), [0, GAP, 0]))); line([2.4, 17].map((z) => add(foil(W0, 0.13, z * s, true), [0, GAP, 0]))); for (const z of [6.26, 13.31, 16.7]) line([H, 1].map((u) => add(foil(W0, u, z * s, true), [0, GAP, 0])));
      // ---- the engine: a round cowling with a bright lip, the fan inside it, the core's pipe and cone behind
      const C = [ex, ey, ez * s], q = lo ? 20 : 36, rev = (R, col, ref) => { const Gn = R.map(([x, r0]) => Array.from({ length: q }, (_, k) => [x, C[1] + r0 * Math.sin(k / q * 2 * PI), C[2] + r0 * Math.cos(k / q * 2 * PI)])); grid(Gn, col, undefined, true, ref); return Gn; }, ax = (R) => (i) => [R[i][0], C[1], C[2]];
      const O = [[6.12, 1], [6.05, 1.035], [5.9, 1.06], [5.5, 1.085], [4.8, 1.08], [4, 1.05], [3.3, 0.99], [2.75, 0.91]]; rev(O, (p) => p[0] > 5.88 ? LIP : UP, (i) => [O[i][0] - (i ? 0 : 0.3), C[1], C[2]]);
      const I = [[6.12, 1], [6.14, 0.965], [6.08, 0.93], [5.85, 0.9], [5.4, 0.89]]; grid(I.map(([x, r0]) => Array.from({ length: q }, (_, k) => [x, C[1] + r0 * Math.sin(k / q * 2 * PI), C[2] + r0 * Math.cos(k / q * 2 * PI)])), (p) => p[0] > 5.95 ? LIP : '#7D878E', undefined, true, -1 * -1);
      cap(Array.from({ length: q }, (_, k) => [5.36, C[1] + 0.89 * Math.sin(k / q * 2 * PI), C[2] + 0.89 * Math.cos(k / q * 2 * PI)]), '#262D32', [1, 0, 0]);
      const h5 = [5, [5.4, C[1], C[2]], [1, 0, 0]], nb = lo ? 9 : 18; for (let b = 0; b < nb; b++) { const f0 = b / nb * 2 * PI, P1 = (r0, a, x) => [x, C[1] + r0 * Math.sin(a), C[2] + r0 * Math.cos(a)], w = (r0) => 1.1 / nb * (0.75 + 0.5 * r0) * 2, sw = [0, 0.05, 0.02], Rb = [0.25, 0.58, 0.87], L = Rb.map((r0, i) => P1(r0, f0 + sw[i] * 2, 5.5)), R1 = Rb.map((r0, i) => P1(r0, f0 + sw[i] * 2 + w(r0) * 1.1, 5.41));
        for (let i = 0; i < 2; i++) { const n = norm([1, 0.5 * Math.cos(f0), -0.5 * Math.sin(f0)]); tri(L[i], R1[i], R1[i + 1], n, n, n, '#7A858D', h5); tri(L[i], R1[i + 1], L[i + 1], n, n, n, '#7A858D', h5); } }
      { const Sp = [[5.42, 0.27], [5.55, 0.22], [5.68, 0.14], [5.76, 0.05], [5.775, 0.005]], Gs = Sp.map(([x, r0]) => Array.from({ length: 16 }, (_, k) => [x, C[1] + r0 * Math.sin(k / 8 * PI), C[2] + r0 * Math.cos(k / 8 * PI)])); grid(Gs, (p) => p[0] > 5.6 && p[1] > C[1] && Math.abs(p[2] - C[2]) < 0.09 ? WHITE2 : '#30373C', h5, true, (i) => [Sp[i][0] - 0.1, C[1], C[2]]); }
      cap(Array.from({ length: q }, (_, k) => [2.78, C[1] + 0.9 * Math.sin(k / q * 2 * PI), C[2] + 0.9 * Math.cos(k / q * 2 * PI)]), '#3E464C', [-1, 0, 0]);
      const CR = [[3.1, 0.66], [2.6, 0.62], [2, 0.52], [1.55, 0.42]]; rev(CR, '#8B9399', ax(CR)); cap(Array.from({ length: q }, (_, k) => [1.58, C[1] + 0.42 * Math.sin(k / q * 2 * PI), C[2] + 0.42 * Math.cos(k / q * 2 * PI)]), '#2B3135', [-1, 0, 0]);
      const CN = [[1.7, 0.27], [1.35, 0.17], [1.05, 0.02]]; rev(CN, '#6B7378', ax(CN));
      // the pylon that carries it, flat and rounded at the front, up into the wing
      { const Lq = [[5, -0.46, -0.44, 0.02], [4.5, -0.5, -0.32, 0.12], [3.6, -0.6, -0.33, 0.17], [2.7, -0.75, -0.5, 0.18], [1.7, -1.05, -0.62, 0.15], [0.7, -1.02, -0.66, 0.06]]; grid(Lq.map(([x, b, t, w]) => [[x, t, C[2] - w * 0.6], [x, t, C[2] + w * 0.6], [x, (t + b) / 2, C[2] + w], [x, b, C[2] + w], [x, b, C[2] - w], [x, (t + b) / 2, C[2] - w]]), WING, undefined, true, (i) => [Lq[i][0], (Lq[i][1] + Lq[i][2]) / 2, C[2]]); }
      // ---- the tailplane and its elevator
      piece(T0, 0, 6.2, 0, HT, s, UP); piece(T0, 0, 1.05, HT, 1, s, UP); { const a = mid(T0, HT, 1.1 * s), b = mid(T0, HT, 6 * s); piece(T0, 1.1, 6, HT + 0.012, 1, s, UP, [1, a, mul(norm(sub(b, a)), s)]); line([1.1, 6].map((z) => add(foil(T0, HT, z * s, true), [0, GAP, 0]))); }
      // ---- the main wheels: a leg, a stay and two wheels, folding inwards and up into the belly
      { const h = [4.3, [-0.7, -1.02, 3.8 * s], [s, 0, 0]], z = 3.8 * s, tyre = (x, y, zc, r0, w, hh) => { const m = lo ? 14 : 24, Gt = Array.from({ length: 9 }, (_, i) => { const a = -PI / 2 + i / 8 * PI, q2 = r0 * (0.76 + 0.24 * Math.cos(a)); return Array.from({ length: m }, (_, k) => [x + q2 * Math.cos(k / m * 2 * PI), y + q2 * Math.sin(k / m * 2 * PI), zc + Math.sin(a) * w / 2]); }); grid(Gt, TIRE, hh, true, () => [x, y, zc]); for (const [e, o] of [[0, -1], [8, 1]]) { cap(Gt[e], '#3A4147', [0, 0, o], hh); cap(Gt[e].map((p) => [x + (p[0] - x) * 0.72, y + (p[1] - y) * 0.72, p[2] + o * 0.012]), '#C9D0D4', [0, 0, o], hh); } };
        bar([[-0.7, -1, z], [-0.7, -1.9, z]], 0.13, WING, 12, h); bar([[-0.7, -1.85, z], [-0.7, -2.67, z]], 0.085, LIP, 12, h); bar([[-0.7, -2.67, z - 0.45], [-0.7, -2.67, z + 0.45]], 0.07, DARK, 8, h); bar([[-0.7, -1.85, z - 0.1 * s], [-0.7, -1.1, z - 0.95 * s]], 0.05, LIP, 8, h); bar([[-0.82, -1.8, z], [-1.05, -2.2, z], [-0.8, -2.6, z]], 0.035, LIP, 6, h);
        box(-1.25, -0.15, -2.1, -1.05, z + (s > 0 ? 0.17 : -0.2), z + (s > 0 ? 0.2 : -0.17), WING, h);
        for (const o of [-0.42, 0.42]) tyre(-0.7, -2.67, z + o, 0.583, 0.4, h);
        if (s > 0) { const hn = [4.3, [12, -1.6, 0], [0, 0, 1]]; bar([[12, -1.55, 0], [12, -2.3, 0]], 0.09, WING, 12, hn); bar([[12, -2.25, 0], [12, -2.873, 0]], 0.06, LIP, 12, hn); bar([[12, -2.873, -0.26], [12, -2.873, 0.26]], 0.045, DARK, 8, hn); bar([[12.05, -2.15, 0], [12.75, -1.65, 0]], 0.04, LIP, 8, hn); for (const o of [-0.24, 0.24]) tyre(12, -2.873, o, 0.38, 0.22, hn);
          box(11.86, 11.9, -2.2, -2.02, -0.12, 0.12, '#E9E2CC', hn); } }
    }
    // the smooth bulge where the wings pass under the cabin
    { const B0 = [[7.2, -1.8, 1.0, 0.1], [6.3, -1.75, 1.75, 0.3], [5, -1.62, 2.05, 0.46], [2, -1.55, 2.14, 0.53], [-1.5, -1.55, 2.14, 0.53], [-4, -1.6, 2.02, 0.44], [-5.8, -1.72, 1.6, 0.24], [-7, -1.82, 0.9, 0.06]], q = lo ? 12 : 24; const Gb = B0.map(([x, y, w, h]) => Array.from({ length: q }, (_, k) => { const a = k / q * 2 * PI, c = Math.cos(a), z = Math.sin(a), e = 0.75; return [x, y + (c > 0 ? 0.7 : 1) * h * Math.sign(c) * Math.abs(c) ** e, w * Math.sign(z) * Math.abs(z) ** e]; })); grid(Gb, LOW, undefined, true, (i) => [B0[i][0], B0[i][1], 0]); }
    // ---- the fin and the rudder: height, leading edge, trailing edge, thickness
    const V0 = [[1.5, -11.4, -18.5, 0.5], [2.35, -12.7, -18.65, 0.5], [7.9, -17.35, -19.75, 0.24], [8.1, -17.75, -19.8, 0.1]], HF = 0.7;
    const vp = (y, u, s) => { const [, l, t, d] = st(V0, y); return [l + (t - l) * u, y, s * half(d, u)]; };
    const upright = (y0, y1, u0, u1, col, h) => { const n = u0 ? 4 : lo ? 6 : 10, M = lo ? 5 : 12, ys = Array.from({ length: M + 1 }, (_, i) => y0 + (y1 - y0) * i / M), Gf = ys.map((y) => { const r0 = []; for (let k = 0; k <= n; k++) r0.push(vp(y, u1 - (u1 - u0) * k / n, 1)); for (let k = u0 ? 0 : 1; k <= n; k++) r0.push(vp(y, u0 + (u1 - u0) * k / n, -1)); return r0; });
      grid(Gf, col, h, true, (i) => [vp(ys[i], (u0 + u1) / 2, 1)[0], ys[i], 0]); cap(Gf[0], col, [0, -1, 0], h); cap(Gf[M], col, [0, 1, 0], h); };
    upright(1.5, 8.1, 0, HF, UP); upright(1.5, 2.3, HF, 1, UP); { const a = vp(2.35, HF, 0), b = vp(7.95, HF, 0); upright(2.35, 7.95, HF + 0.012, 1, ORANGE, [3, a, norm(sub(b, a))]); for (const s of [1, -1]) line([2.35, 7.95].map((y) => add(vp(y, HF, s), [0, 0, s * GAP]))); }
    // two aerials
    if (!lo) { box(6, 6.35, 2.1, 2.42, -0.015, 0.015, UP); box(-3, -2.65, 2.1, 2.42, -0.015, 0.015, UP); }
    return { tri: K.T, lines: K.Ln, prop: null };
  }
  PLANES.airliner.model = airHD;
  // its cockpit, built round the captain's eyes: x ahead of them, y above them, z from the middle. Five screens, a small
  // stick at each side, the levers in the middle, and big windows all round
  const AO = [14.55, 0.98, 0], AS = { x: 0.815, y1: -0.322, h: 0.3, w: 0.255, at: [-0.665, -0.39, 0, 0.39, 0.665] };
  const airTris = (K) => K.T.map((v, i) => i % NF < 3 ? v + AO[i % NF] : v);
  function airCabin() {
    const K = kit(), { grid, bar, box, wheel } = K, PANEL = '#647787', DK = '#30383E', TRIM = '#D5D3CB', WALL = '#AEB6BA', KEY = '#8E9AA2', LAMP = '#E9E2CC', A = AS;
    // the panel, its screens' frames, and the lower part down to the pedestal
    box(A.x + 0.02, A.x + 0.06, -0.9, -0.24, -1.13, 1.13, PANEL);
    for (const c of A.at) { box(A.x + 0.004, A.x + 0.021, A.y1 - A.h - 0.014, A.y1 + 0.014, c - A.w / 2 - 0.014, c + A.w / 2 + 0.014, '#1E2428'); }
    // the slot for the wheels' lever, three small dials, and the pedals' covers
    box(A.x + 0.01, A.x + 0.021, -0.5, -0.32, 0.17, 0.225, DK); box(A.x + 0.01, A.x + 0.021, -0.42, -0.3, -0.225, -0.165, DK); for (const b of [-0.33, -0.36, -0.39]) box(A.x + 0.005, A.x + 0.011, b - 0.008, b + 0.008, -0.212, -0.178, LAMP);
    // the cover above it, rounded towards the pilots and reaching to the windows; the autopilot's row of knobs in the middle
    { const L = [[0.8, -0.262], [0.72, -0.262], [0.695, -0.25], [0.69, -0.23], [0.71, -0.215], [0.8, -0.208], [1.1, -0.215], [1.5, -0.27]]; grid(L.map(([a, b]) => Array.from({ length: 25 }, (_, j) => { const u = j / 12 - 1; return [a - 0.05 * u * u, b - 0.02 * Math.pow(Math.abs(u), 5), u * 1.1]; })), DK, undefined, false, (i, j) => i < 3 ? [0.77, -0.236, (j / 12 - 1) * 1.1] : [1, -0.7, (j / 12 - 1) * 1.1]); }
    box(0.662, 0.76, -0.265, -0.19, -0.33, 0.33, '#3A444C'); for (const c of [-0.255, -0.085, 0.085, 0.255]) bar([[0.664, -0.247, c], [0.65, -0.247, c], [0.645, -0.247, c]], [0.011, 0.011, 0.007], KEY, 12);
    for (const s of [1, -1]) { box(0.675, 0.7, -0.252, -0.222, Math.min(s * 0.42, s * 0.47), Math.max(s * 0.42, s * 0.47), '#7A3B22'); }
    // the pedestal between the seats: its sloping top, two small keypads, and the slots of the levers
    grid([[0.84, -0.615], [0.7, -0.6], [0.2, -0.64], [-0.3, -0.66]].map(([a, b]) => [-0.215, -0.2, 0, 0.2, 0.215].map((c) => [a, b - (Math.abs(c) > 0.2 ? 0.015 : 0), c])), PANEL, undefined, false, () => [0.2, -1.5, 0]);
    for (const s of [1, -1]) { grid([0.84, -0.3].map((a) => [-0.62, -1.2].map((b) => [a, b, 0.215 * s])), PANEL, undefined, false, () => [0.2, -0.9, 0]); box(0.66, 0.8, -0.612, -0.594, s > 0 ? 0.085 : -0.195, s > 0 ? 0.195 : -0.085, '#1E2428');
      for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const c = s * (0.1 + j * 0.026), a = 0.675 + i * 0.022; box(a - 0.007, a + 0.007, -0.595, -0.588, c - 0.009, c + 0.009, KEY); } }
    for (const [c, a0, a1] of [[-0.035, 0.42, 0.64], [0.035, 0.42, 0.64], [0.15, 0.42, 0.62], [-0.15, 0.42, 0.62]]) box(a0, a1, -0.625, -0.6035, c - 0.006, c + 0.006, '#15191C');
    for (const s of [1, -1]) {
      // the shelf beside each pilot, where the stick stands, the wall and the window's sill
      const O = (c) => s * c; grid([[0.82, 0], [0.3, 0], [-0.4, 0]].map(([a]) => [[-1.2, 0.8], [-0.62, 0.8], [-0.585, 0.82], [-0.58, 0.85], [-0.58, 1.08]].map(([b, c]) => [a, b, O(c)])), PANEL, undefined, false, () => [0.2, -1.2, 1.3 * s]);
      grid([1.12, 0.75, 0.3, -0.4].map((a) => [[-0.6, 1.08], [-0.35, 1.13], [-0.285, 1.13], [-0.265, 1.11], [-0.262, 1.07], [-0.275, 1.05], [-0.3, 1.05]].map(([b, c]) => [a, b, O(c - Math.max(0, a - 0.75) * 0.3)])), (p) => p[1] > -0.3 ? TRIM : WALL, undefined, false, () => [0.4, -0.45, 1.5 * s]);
      bar([[0.52, -0.6, O(0.93)], [0.52, -0.57, O(0.93)], [0.52, -0.545, O(0.93)]], [0.055, 0.05, 0.03], DK, 16);
      // the posts between the windows, and the frame above them
      bar([[1.45, -0.3, O(0.93)], [1.28, -0.15, O(0.91)], [1.1, 0.0, O(0.87)], [0.93, 0.15, O(0.81)], [0.76, 0.3, O(0.74)]], 0.026, TRIM, 12); bar([[0.62, -0.27, O(1.11)], [0.58, -0.12, O(1.1)], [0.53, 0.02, O(1.07)], [0.48, 0.17, O(1.02)], [0.42, 0.3, O(0.96)]], 0.028, TRIM, 12);
      bar([[0.9, 0.315, 0], [0.76, 0.31, O(0.74)], [0.42, 0.31, O(0.96)], [-0.4, 0.31, O(1.02)]], 0.04, TRIM, 12);
    }
    bar([[1.5, -0.28, 0], [1.2, 0.02, 0], [0.9, 0.31, 0]], 0.022, TRIM, 12);
    box(0.95, 1, 0.215, 0.255, -0.03, 0.03, DK); box(0.945, 0.951, 0.222, 0.248, -0.022, 0.022, LAMP); // the small compass on the post
    // the roof, with its panel of switches
    grid([0.92, 0.5, -0.4].map((a) => Array.from({ length: 13 }, (_, j) => { const u = j / 6 - 1; return [a - (a > 0.6 ? 0.18 * u * u : 0), 0.4 - 0.08 * u * u, u * 1.05]; })), TRIM, undefined, false, () => [0.4, 2, 0]);
    grid([[0.72, 0.335], [0.3, 0.36], [-0.3, 0.38]].map(([a, b]) => [-0.24, 0.24].map((c) => [a, b, c])), PANEL, undefined, false, () => [0.4, 1, 0]); box(0.71, 0.73, 0.335, 0.4, -0.24, 0.24, PANEL);
    for (let i = 0; i < 6; i++) for (let j = 0; j < 7; j++) box(0.63 - i * 0.075, 0.655 - i * 0.075, 0.325 + i * 0.0045, 0.337 + i * 0.0045, -0.2 + j * 0.06, -0.165 + j * 0.06, (i * 3 + j) % 5 ? KEY : LAMP);
    grid([-0.4, 0.84].map((a) => [-1.1, 0, 1.1].map((c) => [a, -1.2, c])), '#4B545B', undefined, false, () => [0, -2, 0]);
    return airTris(K);
  }
  const airPart = (f) => { const K = kit(); f(K); return K.T; };
  // the small stick; one engine's lever; the flaps' and the spoilers' lever; and the wheels' lever, its end like a wheel
  const airStick = () => airPart(({ bar }) => { bar([[0, 0, 0], [0.004, 0.03, 0], [0.004, 0.06, 0], [-0.004, 0.1, 0], [-0.008, 0.125, 0], [-0.006, 0.137, 0]], [0.014, 0.018, 0.023, 0.021, 0.022, 0.012], '#23292E', 14); bar([[-0.02, 0.118, 0], [-0.033, 0.118, 0]], 0.006, '#C4402E', 8); });
  const airThr = () => airPart(({ bar }) => { bar([[0, -0.03, 0], [0, 0.085, 0]], 0.009, '#9AA4AB', 10); bar([[0, 0.09, -0.028], [0, 0.09, -0.022], [0, 0.09, 0.022], [0, 0.09, 0.028]], [0.012, 0.018, 0.018, 0.012], '#E4E2DB', 14); });
  const airLever = () => airPart(({ bar }) => { bar([[0, -0.03, 0], [0, 0.05, 0]], 0.006, '#9AA4AB', 10); bar([[0, 0.055, -0.022], [0, 0.055, 0.022]], 0.011, '#E4E2DB', 12); });
  const airGear = () => airPart(({ bar }) => { bar([[0.02, 0, 0], [-0.04, 0, 0]], 0.006, '#9AA4AB', 10); bar([[-0.045, 0, -0.012], [-0.045, 0, 0.012]], 0.02, '#23292E', 18); bar([[-0.045, 0, -0.0135], [-0.045, 0, 0.0135]], 0.011, '#E4E2DB', 14); });
  // the drone, in metres round its middle: a smooth body with a dark window, four arms with a motor and a two-bladed rotor each, the
  // battery behind, four legs, and the camera under its nose (part 1, so that it can stay level while the drone leans)
  function droneHD() {
    const K = kit(), { grid, cap, bar, box, tri } = K, PI = Math.PI, N = PLANES.drone.quad, UP = '#F3F2EC', LOW = '#AEBAC1', DARK = '#2B363E', ARM = '#3A4D5B', ST = '#A9B3B9', FRONT = '#E07B2A', REAR = '#3B79A8';
    const pw = (v, n) => Math.sign(v) * Math.pow(Math.abs(v), n);
    // the body: half its width, its top and its bottom along its length, rounded off at both ends
    const X0 = -0.1, X1 = 0.112, sec = (x) => { const u = (x - X0) / (X1 - X0), q = Math.pow(1 - Math.pow(Math.abs(2 * u - 1), 2.6), 0.5); return [0.012 + 0.044 * q * (1 - 0.12 * u), 0.002 + 0.036 * q * (1 - 0.35 * smooth((u - 0.6) / 0.4)), -0.004 - 0.026 * q]; };
    const skin = (x, a, o = 0) => { const [w, t, b] = sec(x), c = Math.cos(a), v = Math.sin(a), m = (t + b) / 2, h = (t - b) / 2; return [x, m + h * pw(v, 0.72) + o * v, w * pw(c, 0.72) + o * c]; };
    const xs = Array.from({ length: 37 }, (_, i) => (X0 + X1) / 2 - (X1 - X0) / 2 * Math.cos(i / 36 * PI)), M = 36, G = xs.map((x) => Array.from({ length: M }, (_, k) => skin(x, k / M * 2 * PI))), mid = (i) => [xs[i], 0.003, 0];
    grid(G, (q) => q[1] < -0.006 ? LOW : UP, undefined, true, mid); cap(G[0], UP, [-1, 0, 0]); cap(G[36], UP, [1, 0, 0]);
    // the window over its nose, just outside the skin, with a thin dark edge; the seam round the body; the lid's line
    const pane = (col, o, g) => grid(Array.from({ length: 11 }, (_, i) => Array.from({ length: 17 }, (_, k) => { const v = k / 16, a = 0.32 - g * 4 + (PI - 0.64 + g * 8) * v, x = 0.048 - g + 0.018 * Math.pow(Math.abs(2 * v - 1), 2) + (0.054 + 2 * g - 0.014 * Math.pow(Math.abs(2 * v - 1), 2)) * i / 10; return skin(Math.min(x, 0.1105), a, o); })), col, undefined, false, () => [0.04, 0, 0]);
    pane(DARK, 0.0006, 0.002); pane('glass', 0.0014, 0);
    for (const x of [-0.052]) bar(Array.from({ length: 21 }, (_, k) => skin(x, 0.1 + (PI - 0.2) * k / 20, 0.0002)), 0.0008, '#8E9AA2', 4);
    // the battery in the tail: its end stands out, with four small lamps that show its charge
    box(-0.116, -0.088, -0.014, 0.02, -0.026, 0.026, DARK); box(-0.1172, -0.1155, -0.009, 0.015, -0.021, 0.021, '#3E8A5F'); for (let k = 0; k < 4; k++) box(-0.1182, -0.117, 0.001, 0.006, -0.0165 + k * 0.0095, -0.012 + k * 0.0095, '#B9F2C8');
    for (const [ax, az, dir] of ROTORS) {
      const x = ax * N.arm, z = az * N.arm, tip = ax > 0 ? FRONT : REAR, y1 = N.up;
      // the arm, thicker at the body, with a sleeve at each end; the motor in its cup: fixed below, turning above
      bar([[ax * 0.045, 0.002, az * 0.032], [ax * 0.07, 0.004, az * 0.066], [ax * 0.115, 0.009, az * 0.113], [x, 0.012, z]], [0.0125, 0.0115, 0.0095, 0.009], ARM, 16);
      const ring = (r, y) => Array.from({ length: 22 }, (_, k) => [x + r * Math.cos(k / 11 * PI), y, z + r * Math.sin(k / 11 * PI)]), turn = (P0, col) => { const R = P0.map(([r, y]) => ring(r, y)); grid(R, col, undefined, true, (i) => [x, P0[i][1], z]); cap(R[0], typeof col === 'string' ? col : ST, [0, P0[0][1] < P0[P0.length - 1][1] ? -1 : 1, 0]); cap(R[R.length - 1], typeof col === 'string' ? col : ST, [0, 1, 0]); };
      turn([[0.009, -0.004], [0.0145, 0], [0.0155, 0.006], [0.0155, 0.019], [0.0145, 0.021]], ARM); turn([[0.0132, 0.0212], [0.0132, 0.0235]], '#B87333'); turn([[0.0142, 0.0236], [0.0152, 0.0245], [0.0152, 0.038], [0.013, 0.0415], [0.006, 0.0425]], ST); turn([[0.0155, 0.029], [0.0155, 0.0315]], tip);
      turn([[0.0035, 0.042], [0.0035, y1 + 0.006], [0.002, y1 + 0.0075]], '#6E787F');
      // two blades, twisted and thin, turning about the motor (part 5); the front pair's tips orange, the rear pair's blue
      const H = [5, [x, y1, z], [0, -dir, 0]]; { const R = [[0.0075, y1 - 0.003], [0.0085, y1], [0.0075, y1 + 0.0035]].map(([r, y]) => ring(r, y)); grid(R, DARK, H, true, () => [x, y1, z]); cap(R[0], DARK, [0, -1, 0], H); cap(R[2], DARK, [0, 1, 0], H); }
      for (const s of [1, -1]) { const L = Array.from({ length: 15 }, (_, i) => { const u = i / 14, r = 0.007 + (N.R - 0.007) * u, c = (0.0065 + 0.0125 * Math.sin(PI * Math.min(1, 0.12 + u * 0.95) * 0.78)) * (u > 0.93 ? Math.sqrt(Math.max(0.05, 1 - Math.pow((u - 0.93) / 0.07, 2))) : 1), tw = (24 - 17 * u) * PI / 180, th = 0.0016 * (1 - 0.6 * u);
          return Array.from({ length: 10 }, (_, k) => { const a = k / 10 * 2 * PI, q = c * (Math.cos(a) * 0.5 - 0.08), e = th * Math.sin(a) * (0.8 + 0.4 * Math.cos(a)), f = q * Math.cos(tw) - e * Math.sin(tw), y = q * Math.sin(tw) + e * Math.cos(tw); return [x + s * r, y1 + y, z + s * f * -dir]; }); });
        grid(L, (q, i) => i > 11 ? tip : DARK, H, true, (i) => mul(L[i].reduce((t0, q) => add(t0, q), [0, 0, 0]), 0.1)); cap(L[14], tip, [s, 0, 0], H); }
      // the leg, with a soft foot; and a small lamp under the motor: red on the left, green on the right in front, white behind
      bar([[ax * 0.05, -0.018, az * 0.03], [ax * 0.066, -0.05, az * 0.056], [ax * 0.094, -0.106, az * 0.093]], [0.006, 0.0052, 0.0046], '#7D8F9B', 10); bar([[ax * 0.092, -0.1, az * 0.091], [ax * 0.096, -0.108, az * 0.095], [ax * 0.1, -0.1165, az * 0.0985], [ax * 0.1008, -0.12, az * 0.0992]], [0.0052, 0.0082, 0.0076, 0.004], DARK, 10);
      turn([[0.003, -0.0095], [0.0055, -0.008], [0.006, -0.0042]], ax < 0 ? '#F4F6F2' : az > 0 ? '#3FD07A' : '#E8473A');
    }
    // the camera in its fork, under the nose
    { const C = [0.098, -0.04, 0], H = [1, C, [0, 0, 1]], drum = (r, x0, x1, col) => { const R = [[r * 0.9, x0], [r, x0 + 0.002], [r, x1 - 0.0015], [r * 0.92, x1]].map(([q, x]) => Array.from({ length: 28 }, (_, k) => [C[0] + x, C[1] + q * Math.cos(k / 14 * PI), q * Math.sin(k / 14 * PI)])); grid(R, col, H, true, (i) => [C[0] + [x0, x0 + 0.002, x1 - 0.0015, x1][i], C[1], 0]); cap(R[0], col, [-1, 0, 0], H); cap(R[3], col, [1, 0, 0], H); };
      bar([[0.082, -0.019, 0], [0.084, -0.0235, 0]], [0.009, 0.0075], DARK, 16); bar([[0.084, -0.0245, -0.0215], [0.084, -0.0245, 0.0215]], 0.0032, ST, 10); for (const s of [1, -1]) bar([[0.084, -0.0245, s * 0.0205], [0.09, -0.031, s * 0.0215], [C[0], C[1], s * 0.0205]], 0.003, ST, 10);
      drum(0.0155, -0.013, 0.01, DARK); drum(0.011, 0.0102, 0.0165, '#1C252B'); const L = Array.from({ length: 6 }, (_, i) => Array.from({ length: 24 }, (_, k) => { const r = 0.0085 * (1 - i / 5.02); return [C[0] + 0.0168 + 0.0028 * (1 - Math.pow(r / 0.0085, 2)), C[1] + r * Math.cos(k / 12 * PI), r * Math.sin(k / 12 * PI)]; })); grid(L, '#5F9AC2', H, true, () => [C[0], C[1], 0]);
      bar([[C[0], C[1], -0.0205], [C[0], C[1], 0.0205]], 0.0045, ST, 12, H); }
    const a = N.arm; return { tri: K.T, lines: [], prop: ROTORS.map(([x, z]) => ({ c: [x * a, N.up + 0.001, z * a], a: [0, 1, 0], r: N.R })), ends: { L: [a, -0.01, -a], R: [a, -0.01, a], T: [-a, -0.01, a], B: [-0.03, 0.04, 0] } };
  }
  PLANES.drone.model = droneHD;
  PLANES.drone.cockpit = () => ({ ext: [], cabin: [] });
  // the balloon, in metres round its middle (its own origin, 0.6 m above the basket's floor): 24 panels of cloth that bulge between their seams,
  // a round vent at the top that is held shut by the warm air, wires, the burner in its frame, and a woven basket with gas bottles
  const PARA = { r: 2.3, n: 24 }, FLAME = { y: 2.86, x: 0.2 }; // (the flame's foot above the basket's floor; two burners side by side)
  function balloonHD() {
    const K = kit(), { grid, box, bar, cap } = K, PI = Math.PI, N = PLANES.balloon.balloon, y0 = -PLANES.balloon.cg, CREAM = '#F6F1E2', OR = '#E9772B', NAVY = '#1D4163', ST = '#AEB8BD', DARK = '#2B363E', CL = [15, [0, 0, 0], [0, 0, 0]];
    const rad = (u) => { const w = P; P = PLANES.balloon; const g = girth(u); P = w; return g; };
    // the cloth, panel by panel; its seams lie a little deeper than the panels' middles. In colour: a navy foot and crown, and bands that climb round it
    const t1 = Math.acos(PARA.r / N.R), U = [...Array.from({ length: 17 }, (_, i) => 4.2 + 9.2 * i / 16), ...Array.from({ length: 18 }, (_, i) => 13.4 + (N.top - 13.4) * Math.sin(t1 * (i + 1) / 18))], IN = U.length - 1, deep = (i) => 0.05 * Math.sin(PI * Math.min(1, (i + 1) / 12)) * (i < 12 ? 1 : 1 - 0.75 * (i - 11) / (IN - 11));
    for (let g = 0; g < 24; g++) grid(U.map((u, i) => Array.from({ length: 5 }, (_, j) => { const a = (g + j / 4) / 24 * 2 * PI, q = rad(u) * (1 - deep(i) * (1 - Math.sin(PI * j / 4))); return [q * Math.cos(a), y0 + u, q * Math.sin(a)]; })), (p, i) => i < 3 || i > IN - 3 ? NAVY : (() => { const k = ((g - Math.floor((i - 3) / 3)) % 8 + 8) % 8; return k < 2 ? OR : k === 4 ? NAVY : CREAM; })(), CL, false, (i) => [0, y0 + U[i], 0]);
    // the vent: a round piece of cloth a little larger than the hole, just under its edge; it comes down when the line is pulled
    const V = kit(); { const R0 = [2.62, 2.3, 1.7, 1, 0.35, 0.01], G = R0.map((q) => Array.from({ length: 48 }, (_, k) => { const a = k / 24 * PI, h = 13.4 + (N.top - 13.4) * Math.sqrt(1 - Math.pow(q / N.R, 2)) - 0.07; return [q * Math.cos(a), y0 + h, q * Math.sin(a)]; })); V.grid(G, (p, i, j) => i > 2 ? CREAM : OR, CL, true, () => [0, 0, 0]); }
    // rounded squares: w and d half the size, r the corners
    const M = 40, ring = (w, d, c, y) => Array.from({ length: M }, (_, k) => { const a = (k + 0.5) / M * 2 * PI, x = Math.cos(a), z = Math.sin(a), e = 0.32, sx = Math.sign(x) * Math.pow(Math.abs(x), e), sz = Math.sign(z) * Math.pow(Math.abs(z), e); return [w * sx + c * x, y, d * sz + c * z]; });
    const hoop = (P0, q, col, m = 8, h) => { const n = P0.length, c = mul(P0.reduce((s, p) => add(s, p), [0, 0, 0]), 1 / n), G = Array.from({ length: n + 1 }, (_, i) => { const p = P0[i % n], d = norm(sub(P0[(i + 1) % n], P0[(i + n - 1) % n])), v = [0, 1, 0], o = norm(cross(d, v)); return Array.from({ length: m }, (_, k) => add(p, add(mul(o, q * Math.cos(k / m * 2 * PI)), mul(v, q * Math.sin(k / m * 2 * PI))))); }); grid(G, col, h, true, (i) => P0[i % n]); };
    // the basket: woven willow outside, plain inside, a floor on two runners, a leather foot, and a padded edge
    const BW = 0.78, BD = 0.62, WV = ['#C39A66', '#8F6638', '#A47A48'], rows = 17, by = (i) => y0 + 0.12 + 0.92 * i / rows;
    grid(Array.from({ length: rows + 1 }, (_, i) => ring(BW - 0.02, BD - 0.02, 0.02, by(i)).map((p, j) => { const o = (i + Math.floor(j / 1)) % 2 ? 1.012 : 0.996; return [p[0] * o, p[1], p[2] * o]; })), (p, i, j) => i < 2 ? '#6B4A2E' : (i + j) % 2 ? WV[0] : WV[1 + (i % 2)], undefined, true, (i) => [0, by(i), 0]);
    grid([ring(BW - 0.07, BD - 0.07, 0.02, y0 + 0.14), ring(BW - 0.07, BD - 0.07, 0.02, by(rows))], '#9C7142', undefined, true, () => [0, 0, 0]);
    cap(ring(BW - 0.07, BD - 0.07, 0.02, y0 + 0.14), '#7A5735', [0, 1, 0]); cap(ring(BW - 0.02, BD - 0.02, 0.02, y0 + 0.12), '#6B4A2E', [0, -1, 0]); for (const z of [-0.36, 0.36]) box(-0.66, 0.66, y0, y0 + 0.119, z - 0.045, z + 0.045, '#5E4229');
    hoop(ring(BW - 0.045, BD - 0.045, 0.02, by(rows) + 0.035), 0.055, NAVY, 10);
    for (const s of [1, -1]) for (const x of [-0.34, 0.34]) bar(Array.from({ length: 9 }, (_, i) => { const u = i / 8; return [x - 0.12 + 0.24 * u, y0 + 0.72 - 0.075 * Math.sin(PI * u), s * (BD + 0.012 + 0.045 * Math.sin(PI * u))]; }), 0.012, '#E8DDBF', 6);
    // four gas bottles in the corners, each with a strap and its valve
    for (const x of [-0.55, 0.55]) for (const z of [-0.39, 0.39]) { const pr = [[0.07, 0.15], [0.115, 0.17], [0.128, 0.24], [0.128, 0.78], [0.112, 0.86], [0.06, 0.9]], G = pr.map(([q, y]) => Array.from({ length: 16 }, (_, k) => [x + q * Math.cos(k / 8 * PI), y0 + y, z + q * Math.sin(k / 8 * PI)])); grid(G, ST, undefined, true, (i) => [x, y0 + pr[i][1], z]); cap(G[5], ST, [0, 1, 0]); bar([[x, y0 + 0.9, z], [x, y0 + 0.955, z]], 0.022, '#C8A24A', 8);
      hoop(Array.from({ length: 18 }, (_, k) => [x + 0.13 * Math.cos(k / 9 * PI), y0 + 0.55, z + 0.13 * Math.sin(k / 9 * PI)]), 0.008, NAVY, 4);
      // the padded uprights from the basket's corners to the frame; the gas goes up along them
      const sx = Math.sign(x), sz = Math.sign(z); bar([[sx * 0.665, y0 + 1.06, sz * 0.51], [sx * 0.6, y0 + 1.7, sz * 0.47], [sx * 0.52, y0 + 2.3, sz * 0.42]], [0.034, 0.034, 0.028], NAVY, 8); }
    // the burner's frame, and in it two burners: a block with its handle, then a can with a coil of pipe that warms the gas
    hoop(ring(0.53, 0.43, 0.02, y0 + 2.32), 0.026, ST, 10); for (const z of [-0.12, 0.12]) bar([[-0.545, y0 + 2.32, z], [0.545, y0 + 2.32, z]], 0.016, ST, 8);
    for (const x of [-FLAME.x, FLAME.x]) { box(x - 0.07, x + 0.07, y0 + 2.337, y0 + 2.45, -0.1, 0.1, DARK); bar([[x, y0 + 2.3, 0.0], [x, y0 + 2.17, 0.0]], 0.012, '#C24A32', 8);
      const can = (q, a, b, col) => { const G = [a, b].map((y) => Array.from({ length: 20 }, (_, k) => [x + q * Math.cos(k / 10 * PI), y0 + y, q * Math.sin(k / 10 * PI)])); grid(G, col, undefined, true, (i) => [x, y0 + [a, b][i], 0]); cap(G[0], col, [0, -1, 0]); }; can(0.128, 2.46, 2.84, '#8F9AA0');
      for (let i = 0; i < 5; i++) hoop(Array.from({ length: 14 }, (_, k) => [x + 0.15 * Math.cos(k / 7 * PI), y0 + 2.51 + i * 0.072, 0.15 * Math.sin(k / 7 * PI)]), 0.021, i % 2 ? '#C9D0D4' : ST, 5); }
    // the wires from the frame's corners to the cloth's mouth, and the ring of strong tape round it
    for (let k = 0; k < 24; k += 2) { const a = k / 24 * 2 * PI, c = Math.cos(a), d = Math.sin(a), g = 1.9 * 0.985; bar([[(c > 0 ? 1 : -1) * 0.54, y0 + 2.34, (d >= 0 ? 1 : -1) * 0.44], [g * c, y0 + 4.21, g * d]], 0.0065, '#5B666D', 4); }
    hoop(Array.from({ length: 36 }, (_, k) => [1.885 * Math.cos(k / 18 * PI), y0 + 4.2, 1.885 * Math.sin(k / 18 * PI)]), 0.03, NAVY, 5);
    // the pilot, one hand on the burner's handle, and a passenger; left out in the view from the basket
    const crew = [], stand = (T, x, z) => { for (let i = 0; i < T.length; i += NF) { const v = T.slice(i, i + NF); v[0] += x; v[1] += y0 + 0.145; v[2] += z; crew.push(...v); } };
    stand(pilotMesh(OR, [[[0, 1.24, -0.235], [0.03, 1.06, -0.24], [0.07, 0.9, -0.225]], [[0.02, 1.56, 0.24], [0.04, 1.75, 0.22], [0.06, 1.93, 0.2]]]), -0.24, -0.17); stand(pilotMesh('#3B79A8', [[[0, 1.24, -0.23], [0.04, 1.07, -0.235], [0.12, 1.0, -0.2]], [[0, 1.24, 0.23], [0.04, 1.07, 0.235], [0.12, 1.0, 0.2]]], '#E9E4D6'), 0.17, 0.19);
    return { tri: K.T, lines: [], prop: null, para: V.T, crew };
  }
  // the field it lifts off from (see LAWN): what stands there, once more for the shadows, and the tufts and flowers
  function fieldMesh() {
    const things = [], cast = [], PI = Math.PI, Q = LAWN; let sd = 5; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
    const put = (T, x, z, a = 0) => { const c = Math.cos(a), s = Math.sin(a), y = meshH(x, z); for (let i = 0; i < T.length; i += NF) { const v = T.slice(i, i + NF), t = (o) => { const p = v[o], q = v[o + 2]; v[o] = c * p - s * q; v[o + 2] = s * p + c * q; }; t(0); t(3); v[0] += x; v[1] += y; v[2] += z; things.push(...v); const w = v.slice(); w[12] = 0; w[14] = y; cast.push(...w); } };
    const along = (d) => [Q.van[0] + d * Math.cos(Q.a), Q.van[1] + d * Math.sin(Q.a)];
    put(vanMesh(), ...Q.van, Q.a);
    // the trailer: a low bed with a rail round it, on two wheels, with the balloon's folded bag on it
    put(airPart(({ box, bar, wheel, grid, cap, T }) => { box(-1.25, 1.25, 0.5, 0.62, -0.82, 0.82, '#7D8F9B'); bar([[1.25, 0.56, 0], [1.95, 0.5, 0]], 0.04, '#3A4147', 8); bar([[1.55, 0.49, 0.12], [1.55, 0.05, 0.12]], 0.025, '#3A4147', 8);
      for (const z of [-0.78, 0.78]) { bar([[-1.2, 0.95, z], [1.2, 0.95, z]], 0.022, '#A9B3B9', 8); for (const x of [-1.2, -0.4, 0.4, 1.2]) bar([[x, 0.62, z], [x, 0.94, z]], 0.018, '#A9B3B9', 6); }
      for (const s of [1, -1]) { const i0 = T.length; wheel(-0.15, 0.3, 0.3, 0.17); for (let i = i0; i < T.length; i += NF) T[i + 2] += s * 0.95; box(-0.5, 0.2, 0.625, 0.655, s > 0 ? 0.82 : -1.05, s > 0 ? 1.05 : -0.82, '#3A4147'); }
      const B = Array.from({ length: 13 }, (_, i) => { const u = i / 12, q = Math.pow(Math.max(0, 1 - Math.pow(Math.abs(2 * u - 1), 3)), 0.5) * 0.3 + 0.04; return Array.from({ length: 20 }, (_, k) => [-0.75 + 1.1 * u, 0.63 + q + q * Math.sin(k / 10 * PI), q * 1.3 * Math.cos(k / 10 * PI)]); }); grid(B, '#1D4163', undefined, true, (i) => [-0.75 + 1.1 * i / 12, 0.95, 0]); cap(B[0], '#1D4163', [-1, 0, 0]); cap(B[12], '#1D4163', [1, 0, 0]); }), ...along(-4.25), Q.a);
    // the fan: a cage round its blades, on a frame with a small motor
    put(airPart(({ bar, box, grid }) => { const loop = (q, x) => bar(Array.from({ length: 33 }, (_, k) => [x, 0.72 + q * Math.cos(k / 16 * PI), q * Math.sin(k / 16 * PI)]), 0.014, '#C24A32', 6); for (const x of [-0.12, 0.12]) { loop(0.56, x); loop(0.32, x); for (let k = 0; k < 8; k++) bar([[x, 0.72, 0], [x, 0.72 + 0.56 * Math.cos(k / 4 * PI), 0.56 * Math.sin(k / 4 * PI)]], 0.007, '#C24A32', 4); } for (let k = 0; k < 8; k++) bar([[-0.12, 0.72 + 0.56 * Math.cos(k / 4 * PI), 0.56 * Math.sin(k / 4 * PI)], [0.12, 0.72 + 0.56 * Math.cos(k / 4 * PI), 0.56 * Math.sin(k / 4 * PI)]], 0.01, '#C24A32', 4);
      for (let k = 0; k < 4; k++) { const a = k / 2 * PI + 0.4, c = Math.cos(a), d = Math.sin(a); grid([0.07, 0.3, 0.5].map((q) => [-0.055, 0.055].map((e) => [e * 0.7, 0.72 + q * c - e * d, q * d + e * c])), '#8A5E36', undefined, false, 1); }
      bar([[-0.05, 0.72, 0], [0.05, 0.72, 0]], 0.07, '#3A4147', 12); box(-0.42, -0.14, 0.5, 0.78, -0.15, 0.15, '#3A4147'); for (const z of [-0.36, 0.36]) { bar([[-0.45, 0.03, z], [0.35, 0.03, z]], 0.02, '#3A4147', 6); bar([[0, 0.04, z], [0, 0.32, z * 1.1]], 0.02, '#3A4147', 6); } }), ...Q.fan, 0.9);
    const rest = [[[0, 1.24, -0.235], [0.03, 1.04, -0.25], [0.07, 0.86, -0.235]], [[0, 1.24, 0.235], [0.03, 1.04, 0.25], [0.07, 0.86, 0.235]]], wave = [rest[0], [[0.02, 1.52, 0.27], [0.05, 1.7, 0.33], [0.06, 1.9, 0.3]]];
    Q.crew.forEach((q, i) => put(pilotMesh(['#3E8A5F', '#C24A32'][i], [rest, wave][i], ['#E9E4D6', '#2E3B45'][i]), ...q, Math.atan2(Q.c[1] - q[1], Q.c[0] - q[0])));
    put(airPart(({ bar }) => bar([[0, -0.3, 0], [0, 3, 0]], [0.03, 0.02], '#C9CFD1', 8)), ...Q.sock);
    // the tufts, short where the balloon stood and nowhere under a wheel
    const grass = [], flower = [], free = (x, z, d) => { const c = Math.cos(Q.a), s = Math.sin(Q.a), u = (x - Q.van[0]) * c + (z - Q.van[1]) * s, v = (z - Q.van[1]) * c - (x - Q.van[0]) * s; return !(u > -5.8 && u < 2.5 && Math.abs(v) < 1.1) && Math.hypot(x - Q.fan[0], z - Q.fan[1]) > 0.7 && Math.hypot(x - Q.c[0], z - Q.c[1]) > 0.95 + d; };
    for (let i = 0; i < 11000; i++) { const q = 80 * Math.pow(rnd(), 0.75), a = rnd() * 2 * PI, x = Q.c[0] + q * Math.cos(a), z = Q.c[1] + q * Math.sin(a); if (!free(x, z, 0)) continue; const g = 0.8 + rnd() * 0.3, cut = q < 7 ? 0.45 : 1; grass.push(x, meshH(x, z), z, 0.5 + rnd() * 0.32, g * 0.96, g * 0.97, g * 0.96, (0.6 + rnd() * 0.8) * cut); }
    for (let i = 0; i < 1100; i++) { const c = i % 11, a0 = Math.sin(c * 57.3) * 9, r0 = 11 + 40 * Math.abs(Math.sin(c * 23.9)), a = rnd() * 2 * PI, q = 7 * Math.sqrt(rnd()), x = Q.c[0] + r0 * Math.cos(a0) + q * Math.cos(a), z = Q.c[1] + r0 * Math.sin(a0) + q * Math.sin(a); if (!free(x, z, 4)) continue; flower.push(x, meshH(x, z), z, 0.7 + rnd() * 0.5, ...[[1, 1, 1], [1, 0.86, 0.3], [0.66, 0.6, 0.95]][c % 3], 1); }
    return { ground: grassPatch(Q.c), things, cast, grass, flower };
  }
  PLANES.balloon.model = balloonHD; PLANES.balloon.cockpit = () => ({ ext: [], cabin: [] });
  PLANES.airliner.cockpit = () => ({ ext: [], cabin: airCabin(), stick: airStick(), thr: airThr(), lever: airLever(), gear: airGear() });
  PLANES.airliner.hands = (S) => {
    const a = (S.el || 0) * 0.35, b = (S.ai || 0) * 0.35, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), at = (x, y, z) => add(AO, [x, y, z]), M = [ca, sa, 0, -sa * cb, ca * cb, sb, sa * sb, -ca * sb, cb];
    const lever = G0.ctl.gear === false ? 0 : 1, tx = 0.45 + 0.16 * S.thr - 0.06 * (S.rev || 0);
    return [['stick', at(0.52, -0.55, -0.93), M], ['stick', at(0.52, -0.55, 0.93), M], ['thr', at(tx, -0.6, -0.035), ID3], ['thr', at(tx, -0.6, 0.035), ID3], ['lever', at(0.6 - 0.08 * S.fl, -0.605, 0.15), ID3], ['lever', at(0.6 - 0.16 * (S.spoil || 0), -0.605, -0.15), ID3], ['gear', at(AS.x + 0.01, -0.355 - 0.11 * lever, 0.1975), ID3]];
  };
  // the screens: flight, map and engines, each 340 by 400 in the picture, and the row above them; both pilots see the same
  PLANES.airliner.faces = (() => {
    const { x, y1, h, w, at } = AS, q = (X, c, w2, t, b, uv) => [add(AO, [X, t, c - w2]), add(AO, [X, t, c + w2]), add(AO, [X, b, c + w2]), add(AO, [X, b, c - w2]), uv], U = (i) => [i * 342 / 1024, 0, (i * 342 + 340) / 1024, 400 / 512];
    return [...at.map((c, i) => q(x, c, w / 2, y1, y1 - h, U([0, 1, 2, 1, 0][i]))), q(0.6605, 0, 0.31, -0.196, -0.232, [0, 412 / 512, 1, 472 / 512])];
  })();
  PLANES.airliner.panel = function (c, S) {
    const r = read(S), FONT = 'Inter, system-ui, sans-serif', WH = '#F4F4F0', GR = '#59E07C', CY = '#55D3E8', AM = '#F2B63C', MG = '#F07BE0', D = Math.PI / 180;
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.fillStyle = '#0A0D10'; c.fillRect(0, 0, 1024, 512);
    const txt = (s, x, y, sz, col = WH, al = 'center') => { c.fillStyle = col; c.font = '700 ' + sz + 'px ' + FONT; c.textAlign = al; c.textBaseline = 'middle'; c.fillText(s, x, y); };
    const ln = (P0, col = WH, w = 2, fill) => { c.beginPath(); P0.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); if (fill) { c.closePath(); c.fillStyle = col; c.fill(); } else { c.strokeStyle = col; c.lineWidth = w; c.stroke(); } };
    const part = (x, y, w, h, f) => { c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); f(); c.restore(); };
    const A = approach(S);
    // ---- the flight screen: the horizon in the middle, speed on the left, height on the right, heading below
    { const cx = 165, cy = 180, k = 5.4; // k: pixels per degree of pitch
      part(80, 60, 170, 240, () => { c.save(); c.translate(cx, cy); c.rotate(-r.bank); const py = clamp(r.pitch / D, -40, 40) * k; c.fillStyle = '#2F86D0'; c.fillRect(-300, -700 + py, 600, 700); c.fillStyle = '#7A4F2C'; c.fillRect(-300, py, 600, 700); ln([[-300, py], [300, py]], WH, 2.5);
        for (let d = -30; d <= 30; d += 2.5) { if (!d) continue; const y = py - d * k; if (Math.abs(y) > 88) continue; const w = d % 10 === 0 ? 34 : d % 5 === 0 ? 18 : 9; ln([[-w, y], [w, y]], WH, 2); if (d % 10 === 0) { txt(String(Math.abs(d)), -w - 13, y, 14); txt(String(Math.abs(d)), w + 13, y, 14); } }
        c.restore(); });
      for (const d of [-45, -30, -20, -10, 0, 10, 20, 30, 45]) { const a = d * D, r0 = 108, r1 = d % 30 ? 114 : 119; ln([[cx + Math.sin(a) * r0, cy - Math.cos(a) * r0], [cx + Math.sin(a) * r1, cy - Math.cos(a) * r1]], WH, 2); }
      { const a = -r.bank, p = (R0, o) => [cx + Math.sin(a) * R0 + Math.cos(a) * o, cy - Math.cos(a) * R0 + Math.sin(a) * o]; ln([p(107, 0), p(95, 8), p(95, -8)], AM, 2, true); }
      for (const s of [1, -1]) { ln([[cx + s * 24, cy], [cx + s * 62, cy], [cx + s * 62, cy + 5], [cx + s * 30, cy + 5], [cx + s * 30, cy + 14], [cx + s * 24, cy + 14]], '#101316', 2, true); ln([[cx + s * 24, cy], [cx + s * 62, cy], [cx + s * 62, cy + 5], [cx + s * 30, cy + 5], [cx + s * 30, cy + 14], [cx + s * 24, cy + 14], [cx + s * 24, cy]], AM, 2); } c.fillStyle = AM; c.fillRect(cx - 3, cy - 3, 6, 6);
      // the speed, with the slowest safe speed in amber and the fastest for the flaps in red
      part(6, 60, 66, 240, () => { c.fillStyle = '#39434B'; c.fillRect(6, 60, 54, 240); const Y = (v) => cy - (v - r.kt) * 2.6; for (let v = Math.ceil((r.kt - 50) / 10) * 10; v < r.kt + 50; v += 10) { if (v < 30) continue; ln([[50, Y(v)], [60, Y(v)]], WH, 2); if (v % 20 === 0) txt(String(v), 46, Y(v), 17, WH, 'right'); }
        if (!r.ground) { const lo = 1.12 * vstall(Math.round(S.fl), S.p[1]) / KT; c.fillStyle = AM; c.fillRect(62, Y(lo), 6, 300); } });
      ln([[4, cy - 15], [58, cy - 15], [68, cy], [58, cy + 15], [4, cy + 15]], '#0A0D10', 2, true); ln([[4, cy - 15], [58, cy - 15], [68, cy], [58, cy + 15], [4, cy + 15]], AM, 2); txt(String(Math.round(r.kt)), 54, cy + 1, 23, WH, 'right');
      // the height in feet, and the climb or descent beside it
      const ft = S.p[1] * 3.281; part(258, 60, 56, 240, () => { c.fillStyle = '#39434B'; c.fillRect(258, 60, 52, 240); const Y = (v) => cy - (v - ft) * 0.26; for (let v = Math.ceil((ft - 500) / 100) * 100; v < ft + 500; v += 100) { ln([[258, Y(v)], [266, Y(v)]], WH, 2); if (v % 200 === 0) txt(String(v), 308, Y(v), 15, WH, 'right'); } });
      c.fillStyle = '#0A0D10'; c.fillRect(256, cy - 15, 62, 30); c.strokeStyle = AM; c.lineWidth = 2; c.strokeRect(256, cy - 15, 62, 30); txt(String(Math.round(ft / 10) * 10), 314, cy + 1, 20, GR, 'right');
      { const y = cy - clamp(r.vs * 196.85 / 2000, -1, 1) * 95; for (const q of [-1, -0.5, 0, 0.5, 1]) ln([[320, cy - q * 95], [326, cy - q * 95]], WH, 2); ln([[336, cy], [320, y]], GR, 3); }
      if (r.h < 760 && !r.ground) txt(String(Math.round(r.h * 3.281 / 10) * 10), cx, 287, 20, r.h < 120 ? AM : GR);
      // the heading; and near a runway, how far off its line and its glide path
      part(80, 332, 170, 44, () => { c.fillStyle = '#39434B'; c.fillRect(80, 332, 170, 44); for (let v = Math.ceil((r.hdg - 20) / 5) * 5; v < r.hdg + 20; v += 5) { const x = cx + (v - r.hdg) * 5; ln([[x, 332], [x, v % 10 ? 338 : 344]], WH, 2); if (v % 10 === 0) txt(String(((v / 10) % 36 + 36) % 36), x, 358, 16); } }); ln([[cx, 344], [cx, 326]], AM, 3);
      if (A) { const gx = clamp((3 - A.ang) / 0.8, -1.1, 1.1) * 60, lx = clamp(-A.lat / Math.max(30, A.d * 0.04), -1.1, 1.1) * 55, dm = (x, y) => ln([[x, y - 9], [x + 7, y], [x, y + 9], [x - 7, y]], MG, 2, true);
        for (const q of [-1, -0.5, 0.5, 1]) { c.strokeStyle = WH; c.lineWidth = 2; c.beginPath(); c.arc(243, cy + q * 60, 3.5, 0, 7); c.stroke(); c.beginPath(); c.arc(cx + q * 55, 312, 3.5, 0, 7); c.stroke(); } ln([[238, cy], [249, cy]], AM, 2); ln([[cx, 306], [cx, 318]], AM, 2); dm(243, cy - gx); dm(cx + lx, 312); }
      txt('KT', 33, 316, 13, CY); txt('FT', 284, 316, 13, CY);
      txt(r.ground ? '' : S.prot ? 'STALL' : G0.demo ? 'AP' : '', cx, 26, 18, S.prot ? '#FF5B4A' : GR); }
    // ---- the map: the heading at the top, runways where they are, the plane's own track
    c.save(); c.translate(342, 0); part(0, 0, 340, 400, () => {
      const cx = 170, cy = 318, big = Math.hypot(S.p[0] - RWYS[2].c[0], S.p[2] - RWYS[2].c[1]) < 4500, R0 = big ? 5000 : 10000, k = 230 / R0, h = r.hdg * D, at = (x, z) => { const dx = x - S.p[0], dz = z - S.p[2]; return [cx + (dx * Math.cos(h) + dz * Math.sin(h)) * k, cy - (dx * Math.sin(h) - dz * Math.cos(h)) * k]; };
      c.strokeStyle = '#6E7A82'; c.lineWidth = 1.5; c.setLineDash([6, 7]); c.beginPath(); c.arc(cx, cy, 115, Math.PI * 1.08, Math.PI * 1.92); c.stroke(); c.setLineDash([]); txt(String(R0 / 2000), cx - 96, cy - 76, 14, CY); txt(R0 / 1000 + ' km', 292, 214, 14, CY);
      c.strokeStyle = WH; c.lineWidth = 2; c.beginPath(); c.arc(cx, cy, 230, Math.PI * 1.17, Math.PI * 1.83); c.stroke();
      for (let v = 0; v < 360; v += 5) { const a = adiff(v, r.hdg); if (Math.abs(a) > 40) continue; const p = (q) => [cx + Math.sin(a * D) * q, cy - Math.cos(a * D) * q]; ln([p(230), p(v % 10 ? 236 : 242)], WH, 2); if (v % 30 === 0) { const [x, y] = p(255); txt(String(v / 10), x, y, 17); } else if (v % 10 === 0) { const [x, y] = p(252); txt(String(v / 10), x, y, 12); } }
      ln([[cx, cy - 226], [cx - 7, cy - 240], [cx + 7, cy - 240]], AM, 2, true);
      { const a = adiff(r.trk, r.hdg) * D; ln([[cx, cy], [cx + Math.sin(a) * 228, cy - Math.cos(a) * 228]], GR, 1.5); }
      part(0, 78, 340, 322, () => { for (const W of RWYS) { const a = at(W.A[0], W.A[2]), b = at(W.B[0], W.B[2]); if (W.big) { c.setLineDash([9, 8]); for (const [T, s] of [[W.A, -1], [W.B, 1]]) ln([at(T[0], T[2]), at(T[0] + W.dir[0] * s * 6000, T[2] + W.dir[2] * s * 6000)], '#9AA4AB', 1.5); c.setLineDash([]); } ln([a, b], WH, W.big ? 6 : 3); txt(W.ids[0], a[0] + 16, a[1] + 8, 13, CY); txt(W.ids[1], b[0] + 16, b[1] - 8, 13, CY); }
        const l = at(LAKE.c[0], LAKE.c[1]); c.strokeStyle = '#3C93C9'; c.lineWidth = 2; c.beginPath(); c.arc(l[0], l[1], LAKE.r * k, 0, 7); c.stroke(); });
      ln([[cx, cy - 16], [cx, cy + 18]], AM, 4); ln([[cx - 17, cy], [cx + 17, cy]], AM, 4); ln([[cx - 8, cy + 14], [cx + 8, cy + 14]], AM, 3);
      txt('GS', 12, 20, 14, WH, 'left'); txt(String(Math.round(r.gs)), 38, 20, 18, GR, 'left'); const w = Math.hypot(r.hw, r.xw); if (w > 1) { txt(Math.round(w) + ' KT', 12, 44, 15, GR, 'left'); c.save(); c.translate(86, 46); c.rotate(Math.atan2(r.xw, -r.hw)); ln([[0, 12], [0, -12]], GR, 2.5); ln([[-5, -5], [0, -13], [5, -5]], GR, 2.5); c.restore(); }
    }); c.restore();
    // ---- the engines, the flaps and spoilers, and the wheels
    c.save(); c.translate(684, 0); { const n1 = 22 + 78 * S.thr;
      for (const [x, i] of [[92, 1], [248, 2]]) { const y = 96, R0 = 62, a = (v) => (-210 + v / 110 * 240) * D, rev = (S.rev || 0) > 0.3; c.strokeStyle = WH; c.lineWidth = 3; c.beginPath(); c.arc(x, y, R0, a(0), a(100)); c.stroke(); c.strokeStyle = '#E2503E'; c.lineWidth = 5; c.beginPath(); c.arc(x, y, R0, a(100), a(110)); c.stroke();
        for (const v of [0, 50, 100]) { ln([[x + Math.cos(a(v)) * R0, y + Math.sin(a(v)) * R0], [x + Math.cos(a(v)) * (R0 - 9), y + Math.sin(a(v)) * (R0 - 9)]], WH, 2.5); txt(String(v / 10), x + Math.cos(a(v)) * (R0 - 20), y + Math.sin(a(v)) * (R0 - 20), 14); }
        const v = n1 + (i === 1 ? 0.2 : -0.1), g = a(22 + 78 * G0.ctl.thr); c.fillStyle = CY; c.beginPath(); c.arc(x + Math.cos(g) * (R0 + 7), y + Math.sin(g) * (R0 + 7), 5, 0, 7); c.fill(); ln([[x, y], [x + Math.cos(a(v)) * (R0 + 2), y + Math.sin(a(v)) * (R0 + 2)]], GR, 4); c.strokeStyle = '#9AA4AB'; c.lineWidth = 1.5; c.strokeRect(x - 2, y + 22, 66, 28); txt(v.toFixed(1), x + 60, y + 37, 21, GR, 'right'); if (rev) txt('REV', x, y - 16, 17, S.rev > 0.9 ? GR : AM); }
      txt('N1', 170, 74, 16, WH); txt('%', 170, 94, 15, CY); ln([[20, 172], [320, 172]], '#5D6870', 1.5);
      // the wing seen from its end: the flap behind it turns down, the spoiler above it stands up
      const f = S.fl * 0.4; ln([[70, 226], [84, 216], [150, 212], [200, 222], [150, 232], [84, 234]], '#C8D0D4', 2, true); ln([[206, 222], [206 + 46 * Math.cos(f), 222 + 46 * Math.sin(f)]], GR, 7); if (S.spoil > 0.02) ln([[150, 210], [150 + 34 * Math.cos(S.spoil), 210 - 34 * Math.sin(S.spoil)]], AM, 5);
      txt('FLAPS', 290, 206, 15, WH); txt(['0', '1', '2'][Math.round(S.fl)], 290, 230, 22, Math.abs(S.fl - G0.ctl.flaps) > 0.05 ? CY : GR); ln([[20, 266], [320, 266]], '#5D6870', 1.5);
      const g = S.gear == null ? 1 : S.gear; txt('GEAR', 170, 288, 15, WH); for (const [x, y] of [[170, 312], [100, 340], [240, 340]]) { if (g > 0.98) ln([[x - 15, y], [x + 15, y], [x, y + 24]], GR, 2, true); else if (g > 0.02) ln([[x - 15, y], [x + 15, y], [x, y + 24], [x - 15, y]], '#FF5B4A', 3); else ln([[x - 13, y + 2], [x + 13, y + 2]], '#5D6870', 3); } } c.restore();
    // ---- the row above the screens: speed, heading, height, climb
    c.fillStyle = '#14191D'; c.fillRect(0, 404, 1024, 108); [['SPD', Math.round(r.kt)], ['HDG', String(Math.round(r.hdg) % 360).padStart(3, '0')], ['ALT', Math.round(S.p[1] * 3.281 / 100) * 100], ['V/S', Math.round(r.vs * 1.9685) * 100]].forEach(([l, v], i) => { const x = 20 + i * 256; c.fillStyle = '#07090B'; c.fillRect(x, 416, 216, 50); txt(l, x + 12, 442, 22, '#AEB8BE', 'left'); txt(String(v), x + 204, 443, 38, AM, 'right'); });
  };
  // ---------------- the helicopter: a rounded cabin with big windows, two engines side by side in a housing on the roof, a main rotor
  // with five blades, a slim boom, a swept fin with the tail rotor high on its side, and three legs with wheels. Our own drawing, in body
  // metres; its wheels, rotors and tail are where the flight model has them.
  // a smooth line through rows [x, a, b, c...], without overshooting between them
  const smoothRow = (F0) => (x) => { let i = 1; while (i < F0.length - 1 && F0[i][0] < x) i++; const a = F0[i - 1], b = F0[i], p = F0[Math.max(0, i - 2)], n = F0[Math.min(F0.length - 1, i + 1)], h = b[0] - a[0], u = clamp((x - a[0]) / h, 0, 1), u2 = u * u, u3 = u2 * u;
    return a.slice(1).map((_, j) => { const k = j + 1, s = (b[k] - a[k]) / h, lim = (m) => Math.sign(s) * Math.min(Math.abs(m), 3 * Math.abs(s)), sa = a === p ? s : lim(((a[k] - p[k]) / (a[0] - p[0]) + s) / 2), sb = b === n ? s : lim(((n[k] - b[k]) / (n[0] - b[0]) + s) / 2); return (2 * u3 - 3 * u2 + 1) * a[k] + (u3 - 2 * u2 + u) * h * sa + (3 * u2 - 2 * u3) * b[k] + (u3 - u2) * h * sb; }); };
  const HE = (() => {
    // the body from the end of the boom to the nose: x, top, bottom, half width; its sections are a little squarer than an ellipse (E)
    const sec = smoothRow([[-7.5, 0.84, 0.52, 0.1], [-7.2, 0.86, 0.46, 0.17], [-6.2, 0.88, 0.34, 0.24], [-5, 0.92, 0.16, 0.32], [-4, 0.98, -0.12, 0.45], [-3.2, 1.05, -0.5, 0.68], [-2.5, 1.12, -0.88, 0.94], [-1.8, 1.18, -1.12, 1.12], [-1, 1.2, -1.22, 1.2],
      [1.4, 1.2, -1.25, 1.2], [2.2, 1.14, -1.24, 1.18], [2.9, 0.98, -1.2, 1.12], [3.5, 0.7, -1.13, 1.01], [4.1, 0.3, -1.03, 0.84], [4.6, -0.04, -0.93, 0.62], [4.95, -0.26, -0.82, 0.38], [5.12, -0.4, -0.7, 0.18], [5.18, -0.5, -0.6, 0.05]]);
    const E = 0.86, pw = (v) => Math.sign(v) * Math.pow(Math.abs(v), E);
    const pt = (x, a, o = 0) => { const [t, b, w] = sec(x), c = Math.cos(a), s = Math.sin(a); return [x, (t + b) / 2 + (t - b) / 2 * pw(s) + o * s, w * pw(c) + o * c]; };
    const ang = (x, y) => { const [t, b] = sec(x), v = clamp((y - (t + b) / 2) / ((t - b) / 2), -1, 1); return Math.asin(Math.sign(v) * Math.pow(Math.abs(v), 1 / E)); };
    return { sec, pt, ang, hub: [0, 2.2, 0], tail: [-7.95, 1.75, 0.42], R: 6.6, r: 1.3, cone: 0.03 };
  })();
  function heliHD(opt = {}) {
    const K = kit(), { grid, cap, line, bar, box } = K, { sec, pt, ang, hub, tail } = HE, UP = '#F3F2EC', LOW = '#BFC9CF', DARK = '#343B41', METAL = '#A9B3B9', SEAM = '#5A646B', PI = Math.PI, spins = { ends: { L: [-6.0, 0.72, -1.78], R: [-6.0, 0.72, 1.78], T: [-8.62, 2.3, 0], B: [-5.2, 0.9, 0] },
      prop: [{ c: [hub[0], hub[1] + 0.1, 0], a: [0, 1, 0], r: HE.R, up: HE.cone, k: 5.4 }, { c: tail, a: [0, 0, 1], r: HE.r, up: 0, k: 5.2 }] };
    if (opt.ck) return { tri: [], lines: [], ...spins };
    // ---- the body, its two colours meeting on a level line
    const xs = []; for (let x = -7.5; x < 5.18;) { xs.push(x); x += x < -4 ? 0.45 : x < -1 ? 0.25 : x < 1.4 ? 0.6 : x < 4.2 ? 0.18 : x < 4.9 ? 0.1 : 0.04; } xs.push(5.18);
    const N = 11, ring = (x) => { const a0 = ang(x, clamp(-0.58, sec(x)[1] + 0.02, 9)), A = []; for (let k = 0; k < N; k++) A.push(PI / 2 + (a0 - PI / 2) * k / N); for (let k = 0; k <= N; k++) A.push(a0 + (-PI / 2 - a0) * k / N); return A.concat(A.slice(1, -1).reverse().map((a) => PI - a)).map((a) => pt(x, a)); };
    const G = xs.map(ring), J = G[0].length, mid = (x) => { const [t, b] = sec(x); return [x, (t + b) / 2, 0]; };
    grid(G, (p, i, j) => Math.min(j, J - 1 - j) < N ? UP : LOW, undefined, true, (i) => mid(xs[i])); cap(G[0], LOW, [-1, 0, 0]); cap(G[G.length - 1], LOW, [1, 0, 0]);
    // ---- the windows: rounded panes a finger's breadth outside the skin, bent with it. Corners: x and y, at the front bottom, front top, back top, back bottom
    const pane = (C, col, o, s, grow = 0) => { const c = [0, 1].map((k) => C.reduce((a, q) => a + q[k] / 4, 0)), Q = C.map((q) => q.map((v, k) => c[k] + (v - c[k]) * (1 + grow / Math.max(0.2, Math.abs(v - c[k]))))), M = 5, L = 28;
      const at = (r, a) => { const f = (v) => 0.5 + 0.5 * r * Math.sign(v) * Math.pow(Math.abs(v), 0.36), u = f(Math.cos(a)), v = f(Math.sin(a)), m = [0, 1].map((k) => u * (1 - v) * Q[0][k] + u * v * Q[1][k] + (1 - u) * v * Q[2][k] + (1 - u) * (1 - v) * Q[3][k]), p = pt(m[0], ang(m[0], m[1]), o); return [p[0], p[1], s * p[2]]; };
      grid(Array.from({ length: M + 1 }, (_, i) => Array.from({ length: L }, (_, j) => at(i ? i / M : 0.002, j / L * 2 * PI))), col, undefined, true, () => { const m = mid(c[0]); return [m[0] - 0.4, m[1], 0]; }); };
    // the windscreen in two halves by angle round the nose, so that the pane follows the curve up to the middle post
    const screen = (col, o, s, g = 0) => { const M = 9, U = [[4.47 + g, 3.07 - g], [4.05 + g, 2.93 - g]]; grid(Array.from({ length: M + 1 }, (_, i) => Array.from({ length: M + 1 }, (_, j) => { const u = i / M, v = j / M, lo = 0.42 - g, hi = PI / 2 - 0.055 + g * 0.6, x0 = U[1][0] + (U[0][0] - U[1][0]) * Math.sin(v * PI / 2), x1 = U[1][1] + (U[0][1] - U[1][1]) * v, x = x0 + (x1 - x0) * u, a = lo + (hi - lo) * v, p = pt(x, a, o); return [p[0], p[1], s * p[2]]; })), col, undefined, false, () => [2.4, 0, 0]); };
    for (const s of [1, -1]) {
      screen(SEAM, 0.008, s, 0.045); screen('glass', 0.02, s);
      const W = [[[3.68, -0.28], [2.98, 0.6], [2.18, 0.72], [2.18, -0.28]], [[1.62, -0.2], [1.62, 0.74], [0.42, 0.76], [0.42, -0.2]], [[0.12, -0.2], [0.12, 0.76], [-1.08, 0.74], [-1.08, -0.2]], [[-1.4, -0.12], [-1.4, 0.7], [-2.02, 0.62], [-2.02, -0.02]], [[4.5, -0.66], [4.42, -0.42], [3.82, -0.42], [3.86, -0.72]]];
      for (const C of W) { pane(C, SEAM, 0.008, s, 0.045); pane(C, 'glass', 0.02, s); }
      // the doors' edges: the pilots' and the wide sliding one
      const sd = (x, y) => { const p = pt(x, ang(x, y), 0.018); return [p[0], p[1], s * p[2]]; }, path = (P0) => { const L = []; for (let i = 0; i + 1 < P0.length; i++) for (let k = 0; k <= 10; k++) L.push(sd(P0[i][0] + (P0[i + 1][0] - P0[i][0]) * k / 10, P0[i][1] + (P0[i + 1][1] - P0[i][1]) * k / 10)); line(L); };
      path([[3.84, -0.36], [3.72, -0.98], [1.92, -1.02], [1.92, 0.84], [2.86, 0.72], [3.84, -0.36]]); path([[1.78, -1.0], [1.78, 0.88], [-1.24, 0.88], [-1.24, -0.98], [1.78, -1.0]]);
      bar([[-1.24, 0.95], [-2.3, 0.88]].map(([x, y]) => { const p = pt(x, ang(x, y), 0.012); return [p[0], p[1], s * p[2]]; }), 0.018, METAL, 8); // the sliding door's rail
      bar([[2.35, -0.55], [2.1, -0.55]].map(([x, y]) => { const p = pt(x, ang(x, y), 0.03); return [p[0], p[1], s * p[2]]; }), 0.018, DARK, 8); // the door handle
    }
    // ---- the engines' housing: rounded, its lower part inside the roof
    const cow = smoothRow([[-3.7, 1.04, 0.86, 0.2], [-3.3, 1.2, 0.8, 0.42], [-2.6, 1.46, 0.76, 0.72], [-1.7, 1.72, 0.8, 0.92], [-0.6, 1.84, 0.82, 0.98], [0.5, 1.82, 0.82, 0.95], [1.2, 1.66, 0.82, 0.86], [1.8, 1.42, 0.86, 0.66], [2.15, 1.24, 0.94, 0.4], [2.28, 1.14, 1.02, 0.15]]);
    const cp = (x, a, o = 0) => { const [t, b, w] = cow(x), c = Math.cos(a), s = Math.sin(a), e = (v) => Math.sign(v) * Math.pow(Math.abs(v), 0.8); return [x, (t + b) / 2 + (t - b) / 2 * e(s) + o * s, w * e(c) + o * c]; };
    { const X = []; for (let x = -3.7; x < 2.28; x += x > 1 ? 0.13 : 0.3) X.push(x); X.push(2.28); const R = X.map((x) => Array.from({ length: 32 }, (_, k) => cp(x, k / 16 * PI))); grid(R, UP, undefined, true, (i) => { const [t, b] = cow(X[i]); return [X[i], (t + b) / 2, 0]; }); cap(R[0], UP, [-1, 0, 0]); cap(R[R.length - 1], UP, [1, 0, 0]); }
    for (const s of [1, -1]) {
      const f = (x, a, o) => { const p = cp(x, a, o); return [p[0], p[1], s * p[2]]; };
      // the air intake at each side of the front, with a light rim; and the slots that cool the gearbox
      for (const [col, o, g] of [[METAL, 0.01, 1], [DARK, 0.022, 0.76]]) grid(Array.from({ length: 5 }, (_, i) => Array.from({ length: 24 }, (_, j) => { const r = i ? i / 4 : 0.002, a = j / 12 * PI; return f(1.5 + 0.34 * g * r * Math.cos(a), 0.72 + 0.4 * g * r * Math.sin(a), o); })), col, undefined, true, () => [1, 1.05, 0]);
      for (let k = 0; k < 5; k++) line([0.42, 0.6, 0.78, 0.95].map((a) => f(-0.9 - k * 0.14, a, 0.012)));
      // the exhaust: a pipe that bends outwards behind the engine, dark inside
      const Ex = [[-1.55, 1.34, 0.62], [-2.05, 1.42, 0.74], [-2.4, 1.5, 0.9], [-2.62, 1.55, 1.06]].map(([x, y, z]) => [x, y, s * z]); bar(Ex, [0.2, 0.21, 0.2, 0.195], '#8A9197', 20);
      { const e = Ex[3], d = norm(sub(e, Ex[2])), u = norm(cross(d, [0, 1, 0])), v = cross(d, u); cap(Array.from({ length: 20 }, (_, k) => add(add(e, mul(d, 0.008)), add(mul(u, 0.165 * Math.cos(k / 10 * PI)), mul(v, 0.165 * Math.sin(k / 10 * PI))))), '#1E2327', d); }
      // ---- the main wheels: a smooth pod on the side of the body, a leg out of it, an axle and a wheel
      const pod = smoothRow([[-2.95, -0.86, 0.03, 1.02], [-2.6, -0.88, 0.16, 1.06], [-1.9, -0.92, 0.25, 1.14], [-1.1, -0.94, 0.24, 1.15], [-0.5, -0.94, 0.13, 1.12], [-0.25, -0.94, 0.02, 1.1]]), PX = [-2.95, -2.8, -2.5, -2.1, -1.6, -1.1, -0.7, -0.45, -0.32, -0.25];
      grid(PX.map((x) => { const [y, r, z] = pod(x); return Array.from({ length: 20 }, (_, k) => [x, y + r * 0.95 * Math.sin(k / 10 * PI), s * (z + r * Math.cos(k / 10 * PI))]); }), LOW, undefined, true, (i) => { const [y, , z] = pod(PX[i]); return [PX[i], y, s * z]; });
      bar([[-1.7, -0.95, s * 1.24], [-1.7, -1.24, s * 1.26]], 0.075, METAL, 14); bar([[-1.7, -1.22, s * 1.26], [-1.7, -1.45, s * 1.27]], 0.05, '#D5DADD', 14); bar([[-1.7, -1.45, s * 1.24], [-1.7, -1.45, s * 1.5]], 0.045, DARK, 12); bar([[-1.35, -1.02, s * 1.22], [-1.66, -1.38, s * 1.26]], 0.03, METAL, 8);
      tyre(K, -1.7, -1.45, s * 1.55, 0.3, 0.23);
      // ---- the tailplane: smooth sections across the boom, and a small upright plate at each tip
      foilOut(K, [[0.12, -5.32, -6.2, 0.68, 0.1], [0.9, -5.42, -6.2, 0.7, 0.09], [1.62, -5.52, -6.2, 0.72, 0.075], [1.72, -5.6, -6.18, 0.72, 0.04]], s, UP);
      { const rows = [[0.3, -5.72, -6.2, 0.025], [0.36, -5.62, -6.24, 0.05], [0.72, -5.5, -6.28, 0.06], [1.12, -5.72, -6.36, 0.05], [1.2, -5.84, -6.36, 0.02]]; upright(K, rows, s * 1.72, (p) => p[1] > 0.98 ? ORANGE : UP); }
    }
    // ---- the front wheels, two side by side on one leg
    bar([[3.5, -1.02, 0], [3.5, -1.32, 0]], 0.07, METAL, 14); bar([[3.5, -1.3, 0], [3.5, -1.53, 0]], 0.045, '#D5DADD', 14); bar([[3.5, -1.53, -0.13], [3.5, -1.53, 0.13]], 0.04, DARK, 12); bar([[3.12, -1.1, 0], [3.46, -1.42, 0]], 0.028, METAL, 8); for (const s of [1, -1]) tyre(K, 3.5, -1.53, s * 0.16, 0.22, 0.13);
    // ---- the fin, swept back, its foot inside the end of the boom; the tail rotor's gearbox on its right side; and the guard below
    upright(K, [[0.5, -6.35, -7.62, 0.2], [0.85, -6.62, -7.78, 0.22], [1.4, -7.1, -8.12, 0.2], [2, -7.62, -8.48, 0.17], [2.42, -7.98, -8.72, 0.12], [2.5, -8.14, -8.74, 0.05]], 0, (p) => p[1] > 2.16 ? ORANGE : UP);
    bar([[tail[0] + 0.1, tail[1], 0], [tail[0], tail[1], 0.12], [tail[0], tail[1], 0.24], [tail[0], tail[1], 0.3]], [0.05, 0.15, 0.13, 0.06], METAL, 16); bar([[tail[0], tail[1], 0.28], [tail[0], tail[1], 0.4]], 0.035, DARK, 12);
    bar([[-7.05, 0.5, 0], [-7.3, 0.12, 0], [-7.6, -0.3, 0]], [0.035, 0.03, 0.03], DARK, 10);
    // ---- the small things: an aerial, a tube that measures the airspeed, a landing light under the nose, steps
    bar([[-4.6, 0.9, 0], [-4.72, 1.16, 0]], [0.03, 0.012], UP, 8); for (const s of [1, -1]) bar([[4.42, -0.86, s * 0.42], [4.5, -0.98, s * 0.46], [4.86, -0.98, s * 0.46]], 0.014, METAL, 8); bar([[4.2, -0.98, 0], [4.24, -1.06, 0]], [0.1, 0.085], '#E9E2CC', 16);
    for (const s of [1, -1]) box(2.3, 2.95, -1.36, -1.33, s > 0 ? 0.98 : -1.18, s > 0 ? 1.18 : -0.98, DARK); for (const s of [1, -1]) for (const x of [2.38, 2.87]) bar([[x, -1.14, s * 0.9], [x, -1.34, s * 1.04]], 0.018, DARK, 8);
    // ---- the main rotor: the mast, the hub, and five blades that turn (kind 5.4), a little higher at their tips
    bar([[0, 1.7, 0], [0, 1.88, 0], [0, 1.96, 0], [0, 2.16, 0]], [0.26, 0.2, 0.11, 0.1], METAL, 20);
    { const h = [5.4, hub, [0, 1, 0]]; bar([[0, 2.1, 0], [0, 2.14, 0], [0, 2.27, 0], [0, 2.33, 0]], [0.24, 0.3, 0.27, 0.12], DARK, 24, h);
      for (let b = 0; b < 5; b++) { const f = b / 5 * 2 * PI, c = Math.cos(f), s = Math.sin(f), P0 = (r, u, y) => [r * c - u * s, hub[1] + HE.cone * r + y, r * s + u * c];
        bar([0.2, 0.42, 0.72, 0.98].map((r) => P0(r, 0, 0)), [0.075, 0.085, 0.08, 0.06], METAL, 12, h); bar([P0(0.36, 0.17, -0.06), P0(0.8, 0.16, -0.03)], 0.022, '#C9D0D4', 8, h); // the grip, and the rod that turns the blade
        // the blade: r, front edge, back edge, thickness, twist (rad); its tip swept back
        const B0 = [[0.86, 0.09, -0.12, 0.05, 0.14], [1.15, 0.13, -0.3, 0.055, 0.13], [3.5, 0.13, -0.3, 0.05, 0.08], [6.05, 0.13, -0.3, 0.045, 0.03], [6.4, 0.04, -0.31, 0.035, 0.02], [6.6, -0.12, -0.32, 0.015, 0.02]];
        const Gb = B0.map(([r, l, t, d, w]) => Array.from({ length: 10 }, (_, k) => { const a = k / 5 * PI, u = (1 + Math.cos(a)) / 2, q = t + (l - t) * u; return P0(r, q, d * Math.sin(a) * (0.35 + 0.65 * Math.sqrt(u)) + q * w); })); const cc = B0.map(([r, l, t]) => P0(r, (l + t) / 2, 0));
        grid(Gb, (p) => { const r = Math.hypot(p[0], p[2]); return r > 5.9 && r < 6.3 ? '#E2B33C' : '#444D54'; }, h, true, (i) => cc[i]); cap(Gb[0], '#444D54', [-c, 0, -s], h); cap(Gb[5], '#444D54', [c, 0, s], h); } }
    // ---- the tail rotor: four blades beside the fin (kind 5.2)
    { const h = [5.2, tail, [0, 0, 1]], [x, y, z] = tail; bar([[x, y, z - 0.06], [x, y, z + 0.05], [x, y, z + 0.09]], [0.1, 0.1, 0.04], DARK, 18, h);
      for (let b = 0; b < 4; b++) { const f = b / 4 * 2 * PI + 0.3, c = Math.cos(f), s = Math.sin(f), P0 = (r, u, o) => [x + r * c - u * s, y + r * s + u * c, z + o], B0 = [[0.06, 0.03, -0.03, 0.03], [0.26, 0.04, -0.05, 0.025], [0.38, 0.09, -0.11, 0.02], [1.22, 0.09, -0.11, 0.014], [1.3, 0.05, -0.1, 0.006]];
        const Gb = B0.map(([r, l, t, d]) => Array.from({ length: 10 }, (_, k) => { const a = k / 5 * PI, q = (l + t) / 2 + (l - t) / 2 * Math.cos(a); return P0(r, q, d * Math.sin(a) + q * 0.2); })), cc = B0.map(([r, l, t]) => P0(r, (l + t) / 2, 0)); grid(Gb, (p) => { const r = Math.hypot(p[0] - x, p[1] - y); return r > 1.02 && r < 1.2 ? '#E2B33C' : '#444D54'; }, h, true, (i) => cc[i]); cap(Gb[4], '#444D54', [c, s, 0], h); } }
    return { tri: K.T, lines: K.Ln, ...spins };
  }
  // a wheel with a rounded tread at any place, and its hub on both sides
  function tyre({ grid, cap }, x, y, z, r, w) {
    const m = 24, G = Array.from({ length: 9 }, (_, i) => { const a = -Math.PI / 2 + i / 8 * Math.PI, q = r * (0.74 + 0.26 * Math.cos(a)); return Array.from({ length: m }, (_, k) => [x + q * Math.cos(k / m * 2 * Math.PI), y + q * Math.sin(k / m * 2 * Math.PI), z + Math.sin(a) * w / 2]); });
    grid(G, TIRE, undefined, true, () => [x, y, z]); for (const [e, o] of [[0, -1], [8, 1]]) { cap(G[e], '#3A4147', [0, 0, o]); cap(G[e].map((p) => [x + (p[0] - x) * 0.7, y + (p[1] - y) * 0.7, p[2] + o * 0.005]), '#C9D0D4', [0, 0, o]); }
  }
  const foilHalf = (d, u) => 5 * d * (0.2969 * Math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1036 * u ** 4);
  // a small wing out to one side: rows [z, front edge, back edge, height, thickness]; and an upright one: rows [height, front edge, back edge, thickness]
  const foilRing = (at) => Array.from({ length: 20 }, (_, k) => { const u = (1 - Math.cos(k / 10 * Math.PI)) / 2; return at(u, k < 10 ? 1 : -1); });
  function foilOut({ grid, cap }, rows, s, col) { const G = rows.map(([z, l, t, y, d]) => foilRing((u, e) => [l + (t - l) * u, y + e * foilHalf(d, u), s * z])); grid(G, col, undefined, true, (i) => [(rows[i][1] + rows[i][2]) / 2, rows[i][3], s * rows[i][0]]); cap(G[G.length - 1], col, [0, 0, s]); }
  function upright({ grid, cap }, rows, z, col) { const c1 = typeof col === 'function' ? col([0, 99, 0]) : col, c0 = typeof col === 'function' ? col([0, -99, 0]) : col, n = 3, R = []; for (let i = 0; i + 1 < rows.length; i++) for (let k = 0; k < n; k++) R.push(rows[i].map((v, j) => v + (rows[i + 1][j] - v) * k / n)); R.push(rows[rows.length - 1]);
    const G = R.map(([y, l, t, d]) => foilRing((u, e) => [l + (t - l) * u, y, z + e * foilHalf(d, u)])); grid(G, col, undefined, true, (i) => [(R[i][1] + R[i][2]) / 2, R[i][0], z]); cap(G[0], c0, [0, -1, 0]); cap(G[G.length - 1], c1, [0, 1, 0]); }
  // its cockpit, built round the eyes of the pilot in the right-hand seat, where a helicopter's captain sits: two wide screens,
  // the stick between the knees, the lever beside the seat, the pedals, and windows down to the feet
  const HO = [2.75, 0.42, 0], HS = { x: 0.8, y1: -0.315, h: 0.27, w: 0.54, at: [-0.46, 0.46] };
  function heliCabin() {
    const K = kit(), { grid, bar, box } = K, PANEL = '#4C565E', DK = '#2B3238', TRIM = '#CFCFC8', WALL = '#A3ACB1', KEY = '#8E9AA2', LAMP = '#E9E2CC', SEAT = '#3A444C', A = HS, PI = Math.PI;
    // a point inside the body's own skin (from outside: x along the body and the angle round), as seen from the eyes; and how wide the inside is at a place
    const skin = (x, a, s = 1, o = -0.025) => { const q = HE.pt(x, a, o); return [q[0] - HO[0], q[1] - HO[1], s * q[2]]; }, wide = (a, b) => { const x = a + HO[0]; return HE.pt(x, HE.ang(x, b + HO[1]), -0.03)[2]; };
    // the panel, narrower at its foot, and a frame round each screen; between them a round spare horizon and two small dials
    grid([[-0.29, 0.86], [-0.6, 0.84], [-0.68, 0.6], [-0.74, 0.3]].map(([b, w]) => [-1, -0.5, 0, 0.5, 1].map((u) => [A.x + 0.022, b, u * w])), PANEL, undefined, false, () => [2, -0.4, 0]);
    for (const c of A.at) { box(A.x + 0.004, A.x + 0.021, A.y1 - A.h - 0.018, A.y1 + 0.018, c - A.w / 2 - 0.018, c + A.w / 2 + 0.018, '#1A1F23'); for (let k = 0; k < 9; k++) box(A.x, A.x + 0.006, A.y1 - A.h - 0.0135, A.y1 - A.h - 0.0045, c - 0.21 + k * 0.05, c - 0.19 + k * 0.05, KEY); }
    for (const [y, r] of [[-0.375, 0.05], [-0.485, 0.038], [-0.575, 0.032]]) { bar([[A.x + 0.022, y, 0], [A.x + 0.008, y, 0]], r + 0.008, '#1A1F23', 24); bar([[A.x + 0.01, y, 0], [A.x + 0.006, y, 0]], r, '#0E1215', 24); bar([[A.x + 0.004, y - 0.3 * r, -0.4 * r], [A.x + 0.004, y + 0.5 * r, 0.35 * r]], 0.0022, LAMP, 6); }
    // the cover above the panel, rounded towards the pilots, with a hump over each screen
    { const L = [[0.79, -0.285], [0.7, -0.282], [0.675, -0.268], [0.672, -0.25], [0.7, -0.236], [0.82, -0.232], [1.1, -0.25], [1.5, -0.33]], u = (j) => j / 14 - 1, hump = (z) => 0.03 * (Math.exp(-(((z - 0.46) / 0.26) ** 4)) + Math.exp(-(((z + 0.46) / 0.26) ** 4)));
      grid(L.map(([a, b], i) => Array.from({ length: 29 }, (_, j) => { const z = u(j) * Math.min(0.96, wide(a, b - 0.05), wide(0.72, -0.3)); return [a + (i < 5 ? 0.05 : 0) * (1 - hump(z) / 0.03) - (i > 5 ? 0.12 * u(j) ** 2 : 0), b + (i > 1 && i < 7 ? hump(z) * 0.55 : 0) - 0.03 * Math.pow(Math.abs(u(j)), 5), z]; })), DK, undefined, false, (i, j) => i < 3 ? [0.78, -0.255, u(j) * 0.94] : [1, -0.8, u(j) * 0.94]); }
    // the middle console, sloping up to the panel: two small screens' keys, rows of switches, and the two engines' levers at its front
    grid([[0.82, -0.66], [0.62, -0.7], [0.1, -0.74], [-0.35, -0.76]].map(([a, b]) => [-0.17, -0.155, 0, 0.155, 0.17].map((c) => [a, b - (Math.abs(c) > 0.16 ? 0.015 : 0), c])), PANEL, undefined, false, () => [0.2, -1.6, 0]);
    for (const s of [1, -1]) grid([[0.82, -0.675], [0.62, -0.715], [0.1, -0.755], [-0.35, -0.775]].map(([a, b]) => [[a, b, 0.17 * s], [a, -1.28, 0.17 * s]]), PANEL, undefined, false, () => [0.2, -0.9, 0]);
    for (let i = 0; i < 7; i++) for (let j = 0; j < 5; j++) { const a = 0.58 - i * 0.075, b = -0.7 - (0.62 - a) * 0.077; box(a - 0.02, a + 0.02, b - 0.004, b + 0.007, -0.13 + j * 0.055, -0.092 + j * 0.055, (i * 5 + j) % 7 ? '#39424A' : KEY); }
    for (const s of [1, -1]) {
      const O = (c) => s * c;
      // the floor and the pedals' wells; the door with its sill, its handle and a pocket; a seat with a rounded cushion and back
      grid([1.15, 0.6, -0.5].map((a) => [0.16, 0.62, 1.0].map((c) => [a, -1.24, O(c * (a > 1 ? 0.8 : 1))])), '#4B545B', undefined, false, () => [0, -2, 0]);
      // the nose and the door from inside, up to the windows' lower edges, with a gap for the small window by the feet
      { const sill = (x) => x < 3.66 ? -0.3 : -0.3 + 0.36 * smooth((x - 3.66) / 0.5), X = [2.2, 2.6, 3, 3.3, 3.5, 3.66, 3.76, 3.86, 4, 4.14, 4.28, 4.42, 4.6, 4.8, 5], M = 14, low = -1.22;
        const Gs = X.map((x) => { const top = Math.min(sill(x), HE.sec(x)[0] - 0.03), bot = Math.max(low, HE.sec(x)[1] + 0.03); return Array.from({ length: M + 1 }, (_, j) => skin(x, HE.ang(x, bot + (top - bot) * j / M), s)); });
        grid(Gs, (q) => { const x = q[0] + HO[0], y = q[1] + HO[1]; return x > 3.86 && x < 4.42 && y > -0.7 && y < -0.44 ? null : y > sill(x) - 0.12 ? TRIM : WALL; }, undefined, false, () => [1, -0.6, 3 * s]);
        bar(X.filter((x) => x < 4.45).map((x) => skin(x, HE.ang(x, sill(x)), s)), 0.022, TRIM, 10); }
      bar([[0.3, -0.86, O(0.985)], [0.28, -0.86, O(0.95)], [0.08, -0.86, O(0.95)], [0.06, -0.86, O(0.985)]], 0.012, KEY, 8);
      { const soft = (x0, x1, y0, y1, w, tilt) => { const n = 24, X = [0, 0.12, 0.5, 0.88, 1].map((f) => [x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, [0.72, 0.96, 1, 0.96, 0.72][Math.round(f * 4)]]); const G = X.map(([a, b, k]) => Array.from({ length: n }, (_, j) => { const q = j / n * 2 * Math.PI, e = (v) => Math.sign(v) * Math.pow(Math.abs(v), 0.45); return [a + (tilt ? 0.06 * k * e(Math.sin(q)) : 0), b + (tilt ? 0 : 0.055 * k * e(Math.sin(q))), O(0.5) + w * k * e(Math.cos(q))]; })); grid(G, SEAT, undefined, true, (i) => [X[i][0], X[i][1], O(0.5)]); cap2(K, G, SEAT); };
        soft(-0.3, 0.14, -0.74, -0.7, 0.24, false); soft(-0.36, -0.52, -0.72, 0.02, 0.23, true); }
      // the posts: beside the windscreen, behind the door, and the frame along the roof
      bar([4.2, 4.02, 3.8, 3.55, 3.3, 3.1, 2.95].map((x) => skin(x, 0.37, s, -0.03)), 0.03, TRIM, 14); bar([[-0.42, -0.78, O(1.05)], [-0.44, -0.2, O(1.09)], [-0.44, 0.2, O(1.0)], [-0.42, 0.46, O(0.78)]], 0.04, TRIM, 12);
      bar([skin(2.95, 0.6, s, -0.03), [0, 0.49, O(0.74)], [-0.5, 0.52, O(0.78)]], 0.035, TRIM, 12); bar([PI / 2, 1.25, 0.95, 0.65, 0.37].map((a) => skin(2.97, a, s, -0.03)), 0.032, TRIM, 12);
    }
    bar([4.6, 4.4, 4.1, 3.8, 3.5, 3.25, 3.05].map((x) => skin(x, PI / 2, 1, -0.03)), 0.024, TRIM, 14);
    { const y = skin(3.6, PI / 2)[1] - 0.085; box(0.82, 0.87, y, y + 0.045, -0.035, 0.035, DK); box(0.815, 0.821, y + 0.007, y + 0.038, -0.027, 0.027, LAMP); } // the spare compass on the middle post
    // the roof, and its panel of switches with the two engines' levers
    grid([0.32, 0, -0.5].map((a) => Array.from({ length: 13 }, (_, j) => { const u = j / 6 - 1; return [a, 0.5 + (0.32 - a) * 0.08 - 0.09 * u * u, u * 0.78]; })), TRIM, undefined, false, () => [0, 2, 0]);
    grid([[0.24, 0.415], [-0.1, 0.44], [-0.5, 0.46]].map(([a, b]) => [-0.2, 0.2].map((c) => [a, b, c])), PANEL, undefined, false, () => [0, 1, 0]); box(0.235, 0.25, 0.415, 0.5, -0.2, 0.2, PANEL);
    for (let i = 0; i < 5; i++) for (let j = 0; j < 6; j++) box(0.16 - i * 0.075, 0.185 - i * 0.075, 0.404 + i * 0.0055, 0.42 + i * 0.0055, -0.165 + j * 0.06, -0.13 + j * 0.06, (i * 3 + j) % 5 ? KEY : LAMP);
    return K.T.map((v, i) => i % NF < 3 ? v + HO[i % NF] : v);
  }
  const cap2 = ({ cap }, G, col) => { const c = (R) => mul(R.reduce((a, p) => add(a, p), [0, 0, 0]), 1 / R.length), a = c(G[0]), b = c(G[G.length - 1]); cap(G[0], col, sub(a, b)); cap(G[G.length - 1], col, sub(b, a)); };
  // the stick, bent back towards the pilot, with a shaped grip; the lever, hinged at its back end, with a round grip and a small box of switches; a pedal
  const heliStick = () => airPart(({ bar }) => { bar([[0.1, 0, 0], [0.1, 0.1, 0], [0.04, 0.28, 0], [0.02, 0.42, 0]], 0.012, '#8C9298', 12); bar([[0.02, 0.4, 0], [0.018, 0.43, 0], [0.012, 0.48, 0], [0.004, 0.52, 0], [-0.004, 0.55, 0], [0, 0.565, 0]], [0.015, 0.021, 0.02, 0.025, 0.024, 0.012], '#1F252A', 16); bar([[-0.02, 0.545, 0], [-0.032, 0.547, 0]], 0.006, '#C4402E', 8); bar([[0.02, 0.5, 0], [0.034, 0.496, 0]], 0.006, KEYC, 8); });
  const KEYC = '#8E9AA2';
  const heliLever = () => airPart(({ bar, box }) => { bar([[0, 0, 0], [0.3, 0.02, 0]], 0.014, '#8C9298', 12); bar([[0.28, 0.019, 0], [0.3, 0.02, 0], [0.42, 0.028, 0], [0.43, 0.029, 0]], [0.016, 0.022, 0.022, 0.016], '#1F252A', 16); box(0.43, 0.49, 0.008, 0.055, -0.027, 0.027, '#2B3238'); for (const z of [-0.013, 0.013]) bar([[0.455, 0.055, z], [0.45, 0.068, z]], 0.005, '#E9E2CC', 8); });
  const heliPedal = () => airPart(({ bar, box }) => { box(-0.012, 0.012, 0, 0.12, -0.045, 0.045, '#23292E'); for (let k = 0; k < 4; k++) box(-0.017, -0.012, 0.015 + k * 0.028, 0.027 + k * 0.028, -0.04, 0.04, '#5D6870'); bar([[0.01, 0.05, 0], [0.14, 0.02, 0]], 0.012, '#8C9298', 8); });
  PLANES.helicopter.model = heliHD; PLANES.helicopter.cockpit = () => ({ ext: heliHD({ ck: true }).tri, cabin: heliCabin(), stick: heliStick(), lever: heliLever(), pedal: heliPedal() });
  PLANES.helicopter.hands = (S) => {
    const a = (S.el || 0) * 0.16, b = (S.ai || 0) * 0.2, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), at = (x, y, z) => add(HO, [x, y, z]), M = [ca, sa, 0, -sa * cb, ca * cb, sb, sa * sb, -ca * sb, cb], t = 0.06 + 0.5 * S.thr, ct = Math.cos(t), st = Math.sin(t), T = [ct, st, 0, -st, ct, 0, 0, 0, 1], p = (S.ru || 0) * 0.06;
    return [['stick', at(0.4, -1.2, 0.5), M], ['stick', at(0.4, -1.2, -0.5), M], ['lever', at(-0.12, -0.92, 0.215), T], ['lever', at(-0.12, -0.92, -0.785), T], ...[0.5, -0.5].flatMap((z) => [['pedal', at(0.86 + p, -1.14, z + 0.12), ID3], ['pedal', at(0.86 - p, -1.14, z - 0.12), ID3]])];
  };
  PLANES.helicopter.faces = HS.at.map((c) => [add(HO, [HS.x, HS.y1, c - HS.w / 2]), add(HO, [HS.x, HS.y1, c + HS.w / 2]), add(HO, [HS.x, HS.y1 - HS.h, c + HS.w / 2]), add(HO, [HS.x, HS.y1 - HS.h, c - HS.w / 2]), [0, 0, 1, 1]]);
  // each screen, 1024 by 512: the horizon with speed and height on the left, and on the right the power, the rotor's turns and a map
  PLANES.helicopter.panel = function (c, S) {
    const r = read(S), FONT = 'Inter, system-ui, sans-serif', WH = '#F4F4F0', GR = '#59E07C', CY = '#55D3E8', AM = '#F2B63C', RED = '#FF5B4A', D = Math.PI / 180;
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.fillStyle = '#0A0D10'; c.fillRect(0, 0, 1024, 512);
    const txt = (s, x, y, sz, col = WH, al = 'center') => { c.fillStyle = col; c.font = '700 ' + sz + 'px ' + FONT; c.textAlign = al; c.textBaseline = 'middle'; c.fillText(s, x, y); };
    const ln = (P0, col = WH, w = 2, fill) => { c.beginPath(); P0.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); if (fill) { c.closePath(); c.fillStyle = col; c.fill(); } else { c.strokeStyle = col; c.lineWidth = w; c.stroke(); } };
    const part = (x, y, w, h, f) => { c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); f(); c.restore(); };
    // ---- the horizon fills the left half; the tapes lie over its sides
    { const cx = 290, cy = 220, k = 6.4;
      part(8, 8, 564, 424, () => { c.save(); c.translate(cx, cy); c.rotate(-r.bank); const py = clamp(r.pitch / D, -40, 40) * k; c.fillStyle = '#2F86D0'; c.fillRect(-500, -900 + py, 1000, 900); c.fillStyle = '#7A4F2C'; c.fillRect(-500, py, 1000, 900); ln([[-500, py], [500, py]], WH, 3);
        for (let d = -30; d <= 30; d += 5) { if (!d) continue; const y = py - d * k, w = d % 10 ? 26 : 52; if (Math.abs(y) > 130) continue; ln([[-w, y], [w, y]], WH, 2.5); if (d % 10 === 0) { txt(String(Math.abs(d)), -w - 18, y, 18); txt(String(Math.abs(d)), w + 18, y, 18); } } c.restore();
        for (const d of [-45, -30, -20, -10, 0, 10, 20, 30, 45]) { const a = d * D, r1 = d % 30 ? 178 : 186; ln([[cx + Math.sin(a) * 168, cy - Math.cos(a) * 168], [cx + Math.sin(a) * r1, cy - Math.cos(a) * r1]], WH, 3); } { const a = -r.bank, p = (R0, o) => [cx + Math.sin(a) * R0 + Math.cos(a) * o, cy - Math.cos(a) * R0 + Math.sin(a) * o]; ln([p(166, 0), p(148, 11), p(148, -11)], AM, 2, true); }
        c.fillStyle = 'rgba(10,13,16,.62)'; c.fillRect(8, 8, 104, 424); c.fillRect(440, 8, 132, 424);
        const Y = (v) => cy - (v - r.kt) * 4; for (let v = Math.max(0, Math.ceil((r.kt - 60) / 10) * 10); v < r.kt + 60; v += 10) { ln([[100, Y(v)], [112, Y(v)]], WH, 2.5); if (v % 20 === 0) txt(String(v), 94, Y(v), 24, WH, 'right'); }
        const ft = r.h * 3.281 - P.cg * 3.281, H = (v) => cy - (v - ft) * 0.4; for (let v = Math.max(0, Math.ceil((ft - 600) / 100) * 100); v < ft + 600; v += 100) { ln([[440, H(v)], [452, H(v)]], WH, 2.5); if (v % 200 === 0) txt(String(v), 528, H(v), 21, WH, 'right'); }
        const y = cy - clamp(r.vs / 10, -1, 1) * 170; for (const q of [-1, -0.5, 0, 0.5, 1]) ln([[560, cy - q * 170], [572, cy - q * 170]], WH, 2.5); ln([[572, cy], [548, y]], GR, 5); });
      for (const [x, w, v, col] of [[8, 98, Math.round(r.kt), WH], [446, 98, Math.max(0, Math.round((r.h - P.cg) * 3.281 / (r.h < 60 ? 1 : 10)) * (r.h < 60 ? 1 : 10)), GR]]) { c.fillStyle = '#0A0D10'; c.fillRect(x, cy - 24, w, 48); c.strokeStyle = AM; c.lineWidth = 3; c.strokeRect(x, cy - 24, w, 48); txt(String(v), x + w - 8, cy + 2, 34, col, 'right'); }
      for (const s of [1, -1]) ln([[cx + s * 36, cy], [cx + s * 92, cy], [cx + s * 92, cy + 9], [cx + s * 45, cy + 9], [cx + s * 45, cy + 22], [cx + s * 36, cy + 22]], AM, 2, true); c.fillStyle = AM; c.fillRect(cx - 5, cy - 5, 10, 10);
      txt('KT', 56, 26, 18, CY); txt('FT', 500, 26, 18, CY);
      part(8, 438, 564, 66, () => { c.fillStyle = '#262E34'; c.fillRect(8, 438, 564, 66); for (let v = Math.ceil((r.hdg - 40) / 5) * 5; v < r.hdg + 40; v += 5) { const x = cx + (v - r.hdg) * 7.5; ln([[x, 438], [x, v % 10 ? 446 : 454]], WH, 2.5); if (v % 30 === 0) txt(['N', '3', '6', 'E', '12', '15', 'S', '21', '24', 'W', '30', '33'][((v / 30) % 12 + 12) % 12], x, 478, 26); } }); ln([[cx, 440], [cx - 10, 426], [cx + 10, 426]], AM, 2, true); }
    // ---- the power it takes now, against what the engines can give; and the rotor's turns
    { const gauge = (x, v, most, warn, name, col, lo) => { const y = 104, R0 = 78, a = (q) => (-220 + clamp(q / most, 0, 1) * 260) * D; c.lineWidth = 10; c.strokeStyle = '#3B454C'; c.beginPath(); c.arc(x, y, R0, a(0), a(most)); c.stroke();
        for (const [q0, q1, k] of lo ? [[0, 85, AM], [85, 108, GR], [108, most, RED]] : [[0, warn, GR], [warn, 100, AM], [100, most, RED]]) { c.strokeStyle = k; c.lineWidth = 5; c.beginPath(); c.arc(x, y, R0 + 9, a(q0), a(q1)); c.stroke(); }
        ln([[x, y], [x + Math.cos(a(v)) * (R0 + 4), y + Math.sin(a(v)) * (R0 + 4)]], WH, 5); txt(Math.round(v) + ' %', x + 6, y + 44, 30, col); txt(name, x, 194, 19, CY); };
      gauge(690, S.pw * 100, 120, 85, 'POWER', S.pw > 0.98 ? RED : S.pw > 0.85 ? AM : GR); gauge(906, S.rr * 100, 120, 0, 'ROTOR', S.rr < 0.85 || S.rr > 1.08 ? RED : GR, true); ln([[592, 214], [1008, 214]], '#5D6870', 2); }
    // ---- the map: the nose at the top; the runways, the lake, the village's houses and the landing pads
    part(588, 220, 428, 284, () => { const cx = 802, cy = 400, R0 = 3000, k = 150 / R0, h = r.hdg * D, at = (x, z) => { const dx = x - S.p[0], dz = z - S.p[2]; return [cx + (dx * Math.cos(h) + dz * Math.sin(h)) * k, cy - (dx * Math.sin(h) - dz * Math.cos(h)) * k]; };
      const l = at(LAKE.c[0], LAKE.c[1]); c.fillStyle = '#1E5470'; c.beginPath(); c.arc(l[0], l[1], LAKE.r * k, 0, 7); c.fill(); for (const W of RWYS) ln([at(W.A[0], W.A[2]), at(W.B[0], W.B[2])], WH, W.big ? 6 : 4);
      c.fillStyle = '#C9BFA6'; for (const q of scenery().houses) { const [x, y] = at(q.x, q.z); c.fillRect(x - 1.5, y - 1.5, 3, 3); }
      c.strokeStyle = '#6E7A82'; c.lineWidth = 2; c.setLineDash([7, 8]); c.beginPath(); c.arc(cx, cy, 75, 0, 7); c.stroke(); c.beginPath(); c.arc(cx, cy, 150, 0, 7); c.stroke(); c.setLineDash([]);
      for (const A of PADS) { const [x, y] = at(A.c[0], A.c[1]); c.strokeStyle = '#F07BE0'; c.lineWidth = 3; c.beginPath(); c.arc(x, y, 11, 0, 7); c.stroke(); txt('H', x, y + 1, 15, '#F07BE0'); }
      { const v = r.gs * KT, a = adiff(r.trk, r.hdg) * D, q = Math.min(130, v * 3); if (v > 0.5) ln([[cx, cy], [cx + Math.sin(a) * q, cy - Math.cos(a) * q]], GR, 3); }
      ln([[cx, cy - 22], [cx, cy + 24]], AM, 5); ln([[cx - 24, cy - 6], [cx + 24, cy - 6]], AM, 5); ln([[cx - 9, cy + 22], [cx + 9, cy + 22]], AM, 4);
      txt('GS', 602, 244, 18, WH, 'left'); txt(String(Math.round(r.gs)), 636, 243, 26, GR, 'left'); const w = Math.hypot(r.hw, r.xw); if (w > 1) txt('WIND ' + Math.round(w), 1004, 244, 18, GR, 'right'); });
  };
  // the cockpit, drawn instead of the plane in the cockpit view on Medium and High
  const T4 = (x, y, z) => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1];
  const m3 = (a, b) => { const o = new Array(9).fill(0); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) for (let k = 0; k < 3; k++) o[j * 3 + i] += a[k * 3 + i] * b[j * 3 + k]; return o; };
  function drawCockpit(R, S, Mx, VP, TL) {
    const { gl, un } = R, K = R.ck, put = (M, N, b) => { gl.uniformMatrix4fv(un.Mo, false, M); gl.uniformMatrix3fv(un.Nm, false, N); bind(R, b); gl.drawArrays(gl.TRIANGLES, 0, b[1]); };
    gl.uniform1f(un.spec, 0.35); put(Mx.M, Mx.N, K.ext); gl.uniform1f(un.spec, 0);
    if (R.disc[1] && (P.rotor ? S.rr > 0.25 : S.thr > 0.15)) {
      gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
      gl.uniform4fv(un.fixc, [0.3, 0.32, 0.35, P.rotor ? 0.13 * S.rr : 0.05 + 0.1 * S.thr]); if (P.rotor) gl.uniform1f(un.pb, 0); put(Mx.M, Mx.N, R.disc);
      gl.depthMask(true); gl.disable(gl.BLEND); gl.uniform4fv(un.fixc, [0, 0, 0, 0]);
    }
    gl.clear(gl.DEPTH_BUFFER_BIT);
    if (P.home) gl.uniform4fv(un.ll, [0, 0, 0, 0]); // the airliner's cabin is ahead of its landing lights, and they must not light it
    put(Mx.M, Mx.N, K.cabin);
    if (P.hands) for (const [k, o, m] of P.hands(S)) put(mm(Mx.M, mm(T4(o[0], o[1], o[2]), [m[0], m[1], m[2], 0, m[3], m[4], m[5], 0, m[6], m[7], m[8], 0, 0, 0, 0, 1])), m3(Mx.N, m), K[k]);
    else {
    // the yokes: back for nose up, turned for a roll; the throttle in for power; the flap lever down a step at a time
    const th = (S.ai || 0) * 1.1, co = Math.cos(th), si = Math.sin(th), Rx = [1, 0, 0, 0, 0, co, si, 0, 0, -si, co, 0, 0, 0, 0, 1], N = m3(Mx.N, [1, 0, 0, 0, co, si, 0, -si, co]);
    for (const z of [CK.seatZ, -CK.seatZ]) { const o = body(CK.yoke[0], CK.yoke[1], z); put(mm(Mx.M, mm(T4(o[0] - (S.el || 0) * 0.065, o[1], o[2]), Rx)), N, K.yoke); }
    put(mm(Mx.M, T4(S.thr * 0.07, 0, 0)), Mx.N, K.thr); put(Mx.M, Mx.N, K.mix); put(mm(Mx.M, T4(0, -S.fl * 6 / UPM, 0)), Mx.N, K.flap);
    }
    // the panel's picture, drawn afresh every other frame
    if ((K.n = (K.n + 1) % 2) === 0 || !K.drawn) { (P.panel || panelDraw)(K.c, S, G0.ctl); gl.bindTexture(gl.TEXTURE_2D, K.tx); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, K.cvs); K.drawn = true; }
    gl.useProgram(K.tp); for (const a in R.at) gl.disableVertexAttribArray(R.at[a]);
    const day = clamp(0.3 + 0.7 * (TL ? TL.ht[1] : 1), 0, 1), lamp = TL ? TL.tod[3] : 0;
    gl.uniformMatrix4fv(K.u.VP, false, VP); gl.uniformMatrix4fv(K.u.Mo, false, Mx.M); gl.uniform1i(K.u.tx, 0);
    gl.uniform3fv(K.u.lt, [Math.max(day, 0.85 * lamp), Math.max(day, 0.72 * lamp), Math.max(day, 0.55 * lamp)]);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, K.tx); gl.bindBuffer(gl.ARRAY_BUFFER, K.qb);
    gl.enableVertexAttribArray(K.a); gl.vertexAttribPointer(K.a, 3, gl.FLOAT, false, 20, 0); gl.enableVertexAttribArray(K.uv); gl.vertexAttribPointer(K.uv, 2, gl.FLOAT, false, 20, 12);
    gl.drawArrays(gl.TRIANGLES, 0, K.nq || 6); gl.disableVertexAttribArray(K.a); gl.disableVertexAttribArray(K.uv); gl.useProgram(R.pr);
    gl.uniformMatrix4fv(un.Mo, false, ID); gl.uniformMatrix3fv(un.Nm, false, ID3);
  }
  function bind(R, b) {
    const { gl, at } = R; gl.bindBuffer(gl.ARRAY_BUFFER, b[0]); const st = NF * 4;
    for (const k in at) gl.enableVertexAttribArray(at[k]);
    for (const k in R.ia) if (R.ia[k] >= 0) { gl.disableVertexAttribArray(R.ia[k]); gl.vertexAttrib4f(R.ia[k], 0, 0, 0, 1); }
    if (R.ia.ic >= 0) gl.vertexAttrib4f(R.ia.ic, 1, 1, 1, 1);
    gl.vertexAttribPointer(at.p, 3, gl.FLOAT, false, st, 0); gl.vertexAttribPointer(at.n, 3, gl.FLOAT, false, st, 12);
    gl.vertexAttribPointer(at.co, 3, gl.FLOAT, false, st, 24); gl.vertexAttribPointer(at.ci, 3, gl.FLOAT, false, st, 36);
    gl.vertexAttribPointer(at.ch, 1, gl.FLOAT, false, st, 48); gl.vertexAttribPointer(at.hp, 3, gl.FLOAT, false, st, 52); gl.vertexAttribPointer(at.ha, 3, gl.FLOAT, false, st, 64);
  }
  // how far each layer of the world is pushed back in depth, in the buffer's smallest steps: the ground a little, what lies flat on it a little forward
  const LAYERS = [24, -20, -20, -20, -20, 1];
  const ID = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], ID3 = [1, 0, 0, 0, 1, 0, 0, 0, 1];
  // the balloon turns for nobody, so left and right turn the view instead: round it, from its basket, or from high above
  function balloonCam(S) {
    const N = P.cam, a = P.hdg * Math.PI / 180 + (G0.turn || 0), fh = [Math.sin(a), 0, -Math.cos(a)], low = (e) => { e[1] = Math.max(e[1], land(e[0], e[2]) + 2); return e; }; G0.eye = null;
    if (G0.look) return { eye: add(S.p, G0.look), at: add(S.p, G0.look.length > 3 ? G0.look.slice(3) : [0, 9, 0]), up: [0, 1, 0], close: G0.look.length > 6 }; // (for testing)
    if (G0.cam === 1) { const eye = add(S.p, add(N.eye, mul(fh, -0.3))), b = clamp(G0.tilt == null ? -0.3 : G0.tilt, -1.1, 1.35); return { eye, at: add(eye, add(mul(fh, 10 * Math.cos(b)), [0, 10 * Math.sin(b), 0])), up: [0, 1, 0], close: true, wide: 0.1 }; }
    if (G0.cam === 2) return { eye: add(S.p, add(mul(fh, -N.far), [0, N.farUp, 0])), at: add(S.p, mul(fh, 20)), up: [0, 1, 0] };
    return { eye: low(add(S.p, add(mul(fh, -N.back), [0, N.up, 0]))), at: add(S.p, [0, 7.5, 0]), up: [0, 1, 0] };
  }
  function camera(S, dt) {
    if (P.balloon) return balloonCam(S);
    const f = rot(S.q, [1, 0, 0]), fh = norm([f[0], 0, f[2]]), side = cross(fh, [0, 1, 0]);
    const N = P.cam; let want, at;
    if (P.quad && G0.cam > 0 && !G0.look) {
      // the drone's own camera, which its mounting keeps level; and the pilot's eyes, which follow the drone
      if (G0.cam === 1) { G0.eye = null; const eye = add(S.p, rot(S.q, N.eye)); return { eye, at: add(eye, add(mul(fh, 10), [0, -1.8, 0])), up: [0, 1, 0], lens: true }; }
      const p = MEADOW.pilot, eye = [p[0], meshH(...p) + 1.65, p[1]], d = sub(S.p, eye), far = len(d), a = norm(d), was = G0.gaze || a; G0.eye = null; G0.gaze = dt > 0 ? norm(add(was, mul(sub(a, was), 1 - Math.exp(-dt * 7)))) : a;
      return { eye, at: add(eye, mul(G0.gaze, Math.max(1, far))), up: [0, 1, 0], watch: true };
    }
    // a fixed look at the plane from an offset (metres), for checking the model with ?flydebug
    if (G0.look) { const eye = add(S.p, G0.look); return { eye, at: S.p, up: [0, 1, 0] }; }
    if (G0.cam === 1) {
      // the left seat: the pilot's eyes, fixed to the plane, looking a little down over the nose
      const eye = add(S.p, rot(S.q, G0.ck3 ? N.eye : N.eye2)); G0.eye = null;
      const j = jolt(S); return { eye, at: add(eye, rot(S.q, [10, (G0.ck3 ? N.down || -1.5 : -0.6) + j[1] * 0.08, j[0] * 0.05])), up: rot(S.q, [0, 1, 0]), cockpit: true };
    }
    if (G0.cam === 2) { want = add(S.p, add(mul(side, -N.side), [0, N.side / 8, 0])); at = add(S.p, mul(fh, 2)); }
    else if (G0.cam === 3) { want = add(S.p, add(mul(fh, -N.far), [0, N.farUp, 0])); at = add(S.p, mul(fh, 8)); }
    else {
      // from behind; on the way in to land it rises a little, so the runway shows above the plane
      const u = G0.apUp = (G0.apUp || 0) + ((G0.apOn ? 1 : 0) - (G0.apUp || 0)) * (1 - Math.exp(-dt * 0.8));
      want = add(S.p, add(mul(fh, -N.back), [0, N.up + 2.6 * u - f[1] * 4, 0])); at = add(S.p, P.quad ? add(mul(fh, 2), [0, 0.35, 0]) : add(mul(fh, 5), [0, 1 + 1.8 * u, 0]));
    }
    // the camera trails the point it wants by an exact solution for a point that moves evenly during the frame, so the
    // distance to the plane stays the same at any frame rate and when frames take unequal time
    const k = STILL ? 2.5 : 5, w0 = G0.want && G0.wcam === G0.cam ? G0.want : want; G0.want = want; G0.wcam = G0.cam;
    if (!G0.eye) G0.eye = want;
    else if (dt > 0) { const lag = mul(sub(want, w0), 1 / (dt * k)); G0.eye = add(sub(want, lag), mul(add(sub(G0.eye, w0), lag), Math.exp(-dt * k))); }
    G0.eye[1] = Math.max(G0.eye[1], land(G0.eye[0], G0.eye[2]) + (P.quad ? 0.35 : 1.5));
    // seen from behind, the view leans a little into a turn, widens as the plane speeds up, and shakes near the stall;
    // none of it for readers who ask for less motion
    if (STILL || G0.cam !== 0) return { eye: G0.eye, at, up: [0, 1, 0] };
    const bank = Math.asin(clamp(-rot(S.q, [0, 0, 1])[1], -1, 1)), e = (k) => 1 - Math.exp(-(dt || 0) * k), j = jolt(S);
    G0.lean = (G0.lean || 0) + (Math.sin(bank) * 0.22 - (G0.lean || 0)) * e(3);
    G0.wide = (G0.wide || 0) + (clamp((S.V - N.V) * 0.006, -0.05, 0.14) - (G0.wide || 0)) * e(1.2);
    const a = G0.lean + j[0] * 0.004;
    return { eye: add(G0.eye, [0, j[1] * 0.05, 0]), at, up: add(mul([0, 1, 0], Math.cos(a)), mul(side, Math.sin(a))), wide: G0.wide };
  }
  // from the pilot's place: where the drone is in the picture (0 to 1), how large it looks (a share of the height), and which way its nose
  // points as seen from above, with the pilot looking up the picture: 0 is away, a quarter turn is to the right, half a turn is towards the pilot
  function markAt(S, C, VP, fov) {
    const [x, y, z] = S.p, w = VP[3] * x + VP[7] * y + VP[11] * z + VP[15]; if (w <= 0) return null;
    const f = rot(S.q, [1, 0, 0]), d = sub(S.p, C.eye), a = Math.atan2(f[2], f[0]) - Math.atan2(d[2], d[0]);
    return { x: 0.5 + 0.5 * (VP[0] * x + VP[4] * y + VP[8] * z + VP[12]) / w, y: 0.5 - 0.5 * (VP[1] * x + VP[5] * y + VP[9] * z + VP[13]) / w, size: 0.5 / (len(d) * 2 * Math.tan(fov / 2)), a };
  }
  // the ring that shows where an exercise wants the drone: its place in the picture, how large, and how far; behind the eye it is null
  function spotAt(q, C, VP, fov) {
    const [x, y, z] = q.p, w = VP[3] * x + VP[7] * y + VP[11] * z + VP[15], d = len(sub(q.p, C.eye)); if (w <= 0.1) return { off: true };
    return { x: 0.5 + 0.5 * (VP[0] * x + VP[4] * y + VP[8] * z + VP[12]) / w, y: 0.5 - 0.5 * (VP[1] * x + VP[5] * y + VP[9] * z + VP[13]) / w, size: q.r / (d * 2 * Math.tan(fov / 2)) };
  }
  function drawSpot(c, W, H, S) {
    const M = G0.spot; if (!M || M.off || M.x < -0.1 || M.x > 1.1 || M.y < -0.1 || M.y > 1.1) return; const r = clamp(M.size * H, 11, H * 0.45), q = spotOf(G0.ex), d = q ? len(sub(S.p, q.p)) : 0, x = M.x * W, y = M.y * H, inn = q && d < q.r;
    c.save(); c.lineWidth = 6; c.strokeStyle = 'rgba(8,20,30,.4)'; c.beginPath(); c.arc(x, y, r, 0, 7); c.stroke(); c.lineWidth = 3; c.strokeStyle = inn ? '#5BD27C' : '#F29BEA'; if (!inn) c.setLineDash([9, 6]); c.stroke(); c.setLineDash([]);
    if (!inn) { c.font = '700 12px Inter, system-ui, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; const s = Math.round(d) + ' m', w = c.measureText(s).width + 12, ty = y - r - 14; c.fillStyle = 'rgba(8,20,30,.8)'; rr(c, x - w / 2, ty - 9, w, 18, 6); c.fill(); c.fillStyle = '#FFFFFF'; c.fillText(s, x, ty + 0.5); }
    c.restore();
  }
  // a trip's next place in the picture: a small pointer over it with its name and distance; out of the picture, an arrow at the edge nearest to it
  function drawPlace(c, W, H, S, small) {
    const M = G0.place, X = G0.ex, T = G0.exText, k = nextPlace(X); if (!M || k == null || X.def.trip[k].land || !T || !T.names || S.mode !== 'fly' || G0.intro) return;
    const top = G0.touch, lo = Math.max((G0.exB || 0) + 26, top ? hudH(W, H) + 26 : 44), hi = Math.max(lo + 10, H - (top ? 150 : hudH(W, H) + 46)), m = 26, L = G0.L;
    const d = farTo(S, X.def.trip[k]), say = T.names[k] + ' · ' + (d < 1000 ? Math.round(d / 50) * 50 + ' m' : (d / 1000).toFixed(1).replace('.', L.dec) + ' km');
    const xl = 66, xr = W - (G0.rm || 12) - 14, out = M.off || M.x * W < xl || M.x * W > xr, x = out ? (M.side > 0 ? xr : xl) : M.x * W, y = clamp(out ? H * 0.4 : M.y * H, lo, hi);
    c.save(); c.font = '700 ' + (small ? 12.5 : 13.5) + 'px Inter, system-ui, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    const w = c.measureText(say).width + 20, bx = clamp(x, xl + w / 2 - 8, xr - w / 2 + 8), by = out ? y : y - 25;
    if (out) { const s = M.side > 0 ? 1 : -1, ax = s > 0 ? xr + 8 : xl - 8, tx = s > 0 ? xr - 14 - w / 2 : xl + 14 + w / 2; pill(tx, y); c.beginPath(); c.moveTo(ax, y); c.lineTo(ax - s * 13, y - 10); c.lineTo(ax - s * 13, y + 10); c.closePath(); tint(); }
    else { c.beginPath(); c.moveTo(x, y); c.lineTo(x - 8, y - 12); c.lineTo(x + 8, y - 12); c.closePath(); tint(); pill(bx, by); }
    c.restore();
    function tint() { c.lineWidth = 3; c.strokeStyle = 'rgba(8,20,30,.65)'; c.stroke(); c.fillStyle = '#FFB547'; c.fill(); }
    function pill(px, py) { c.fillStyle = 'rgba(8,20,30,.82)'; rr(c, px - w / 2, py - 13, w, 26, 13); c.fill(); c.lineWidth = 1.5; c.strokeStyle = '#FFB547'; c.stroke(); c.fillStyle = '#FFFDF8'; c.fillText(say, px, py + 0.5); }
  }
  function drawMark(c, W, H) {
    const M = G0.mark; if (!M) return; const r = Math.max(17, M.size * H * 0.62), x = M.x * W, y = M.y * H, t = clamp(1.6 - M.size * H / 110, 0, 1); if (t <= 0) return;
    c.save(); c.globalAlpha = t; c.translate(x, y); c.lineWidth = 3.5; c.strokeStyle = 'rgba(8,20,30,.55)'; c.beginPath(); c.arc(0, 0, r, 0, 7); c.stroke(); c.lineWidth = 1.6; c.strokeStyle = '#FFFFFF'; c.stroke();
    c.rotate(M.a); c.beginPath(); c.moveTo(0, -r - 13); c.lineTo(7.5, -r - 1.5); c.lineTo(0, -r - 4.5); c.lineTo(-7.5, -r - 1.5); c.closePath(); c.lineWidth = 2.5; c.strokeStyle = 'rgba(8,20,30,.7)'; c.stroke(); c.fillStyle = '#FF9A3D'; c.fill(); c.restore();
  }
  // the shake near the stall: two quick uneven swings, following the flight's own clock, so it stops with a pause
  function jolt(S) {
    const b = STILL ? 0 : buffet(S), t = S.t; return b ? [b * (Math.sin(t * 61) * 0.6 + Math.sin(t * 89 + 1) * 0.4), b * (Math.sin(t * 73 + 2) * 0.6 + Math.sin(t * 101) * 0.4)] : [0, 0];
  }
  // the off-screen buffer (WebGL 2): drawn into with n samples, then resolved into a texture for the final pass
  function target(R, w, h, n) {
    const { gl } = R, P = R.post; n = Math.min(n, P.max);
    if (P.w === w && P.h === h && P.n === n) return;
    for (const k of ['fb', 'rb', 'db', 'fr']) if (P[k]) (k[0] === 'f' ? gl.deleteFramebuffer(P[k]) : gl.deleteRenderbuffer(P[k]));
    if (P.tex) gl.deleteTexture(P.tex);
    P.tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, P.tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    const rb = (fmt) => { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); if (n) gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, fmt, w, h); else gl.renderbufferStorage(gl.RENDERBUFFER, fmt, w, h); return r; };
    P.fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, P.fb);
    if (n) { P.rb = rb(gl.RGBA8); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, P.rb); }
    else { P.rb = null; gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, P.tex, 0); }
    P.db = rb(gl.DEPTH24_STENCIL8); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_STENCIL_ATTACHMENT, gl.RENDERBUFFER, P.db);
    P.ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE;
    if (n) { P.fr = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, P.fr); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, P.tex, 0); P.ok = P.ok && gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; } else P.fr = null; P.w = w; P.h = h; P.n = n;
  }
  // resolve the samples and draw the picture onto the canvas through the final pass
  function finish(R, w, h) {
    // (without the final pass the canvas itself must end up solid, or the page would shine through the shadows)
    if (!R.post && R.sky) { const { gl } = R; gl.colorMask(false, false, false, true); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT); gl.colorMask(true, true, true, true); }
    const { gl } = R, P = R.post; if (!P || !P.ok) return;
    if (P.fr) { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, P.fb); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, P.fr); gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.COLOR_BUFFER_BIT, gl.NEAREST); gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER, [gl.COLOR_ATTACHMENT0, gl.DEPTH_STENCIL_ATTACHMENT]); }
    else gl.invalidateFramebuffer(gl.FRAMEBUFFER, [gl.DEPTH_STENCIL_ATTACHMENT]);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, w, h); gl.disable(gl.DEPTH_TEST);
    gl.useProgram(P.p); for (const k in R.at) gl.disableVertexAttribArray(R.at[k]);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, P.tex); gl.uniform1i(P.tx, 0); gl.uniform1f(P.vg, 0.35);
    gl.bindBuffer(gl.ARRAY_BUFFER, R.sky.b); gl.enableVertexAttribArray(P.a); gl.vertexAttribPointer(P.a, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.disableVertexAttribArray(P.a); gl.useProgram(R.pr);
  }
  // the trees, one instanced draw for the firs and one for the round ones; the clouds, one for each shape
  // Each frame, only the trees in view are sent to be drawn: those near with their full shape, those far off with a plain
  // one of few triangles.
  const FAR = 700;
  function seeTrees(R, n, VP, eye) {
    if (!R.tr) return; const { gl } = R;
    for (const T of R.tr) {
      const m = Math.min(T.n, Math.round(n * T.n / 4200)), A = T.all, O = T.out; let a = 0, b = T.n;
      for (let i = 0; i < m; i++) {
        const o = i * 8, x = A[o], y = A[o + 1] + 5, z = A[o + 2], w = VP[3] * x + VP[7] * y + VP[11] * z + VP[15]; if (w < -20) continue;
        const cx = VP[0] * x + VP[4] * y + VP[8] * z + VP[12], cy = VP[1] * x + VP[5] * y + VP[9] * z + VP[13]; if (Math.abs(cx) > w + 45 || Math.abs(cy) > w + 45) continue;
        const dx = x - eye[0], dy = y - eye[1], dz = z - eye[2], near = dx * dx + dy * dy + dz * dz < FAR * FAR, at = (near ? a++ : --b) * 8;
        for (let k = 0; k < 8; k++) O[at + k] = A[o + k];
      }
      // (the near ones fill the list from its start, the far ones from its end)
      T.near = a; T.far = T.n - b;
      // only the part in use is sent; a fresh store each time, so the frame before is not waited for
      O.copyWithin(a * 8, b * 8, T.n * 8); T.b = a;
      gl.bindBuffer(gl.ARRAY_BUFFER, T.ib); gl.bufferData(gl.ARRAY_BUFFER, O.subarray(0, (a + T.far) * 8), gl.DYNAMIC_DRAW);
    }
  }
  function drawTrees(R) { if (!R.tr) return; for (const T of R.tr) { instAt(R, T.mesh, T.ib, 0, T.near); instAt(R, T.lo, T.ib, T.b, T.far); } }
  // the sun's shadows of the buildings and the trees (Medium and High): each squashed flat along the sun's rays onto
  // the ground at its foot; the stencil lets each pixel darken once, where shadows overlap
  function drawShadows(R, L, SUNd, W, TL) {
    if (!L.lines || !R.cast || !R.cast[1]) return;
    const { gl, un } = R, k = 0.5 * (0.25 + 0.75 * W.sun) * (TL.sunK || 0.35); if (k < 0.02) return;
    gl.uniform4fv(un.shd, [1, SUNd[0], Math.max(SUNd[1], 0.22), SUNd[2]]);
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
    gl.enable(gl.STENCIL_TEST); gl.stencilFunc(gl.EQUAL, 0, 0xff); gl.stencilOp(gl.KEEP, gl.KEEP, gl.INCR);
    gl.uniform4fv(un.fixc, [0.06, 0.11, 0.14, k]); bind(R, R.cast); gl.drawArrays(gl.TRIANGLES, 0, R.cast[1]); if (G0.A.lvl === 2) drawTrees(R);
    if (P.quad && R.md) { gl.uniform4fv(un.shd, [2, SUNd[0], Math.max(SUNd[1], 0.22), SUNd[2]]); bind(R, R.md.cast); gl.drawArrays(gl.TRIANGLES, 0, R.md.cast[1]); }
    if (P.balloon && R.fd) { gl.uniform4fv(un.shd, [2, SUNd[0], Math.max(SUNd[1], 0.22), SUNd[2]]); bind(R, R.fd.cast); gl.drawArrays(gl.TRIANGLES, 0, R.fd.cast[1]); }
    gl.disable(gl.STENCIL_TEST); gl.depthMask(true); gl.disable(gl.BLEND); gl.uniform4fv(un.fixc, [0, 0, 0, 0]); gl.uniform4fv(un.shd, [0, 0, 0, 0]);
  }
  // the drone's meadow: the grass laid over the fields, then all that stands on it, and its tufts (fewer at lower quality), which the drone's
  // own wind bends when it is low
  function drawMeadow(R, S, eye, L) {
    const D = R.md; if (P.balloon) { drawField(R, S, eye); return; } if (!D || !P.quad) return; const { gl, un } = R; gl.uniform2fv(un.mc, MEADOW.c);
    gl.polygonOffset(1, -20); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); bind(R, D.ground); gl.drawArrays(gl.TRIANGLES, 0, D.ground[1]); gl.depthMask(true); gl.disable(gl.BLEND); gl.polygonOffset(1, 1);
    bind(R, D.things); gl.drawArrays(gl.TRIANGLES, 0, D.things[1]);
    if (L.lines) { gl.enable(gl.BLEND); gl.uniform4fv(un.fixc, [0.2, 0.23, 0.26, 0.55]); bind(R, D.wires); gl.drawArrays(gl.LINES, 0, D.wires[1]); gl.uniform4fv(un.fixc, [0, 0, 0, 0]); gl.disable(gl.BLEND); }
    if (G0.cam !== 2) { const p = MEADOW.pilot, a = Math.atan2(S.p[2] - p[1], S.p[0] - p[0]), c = Math.cos(a), s = Math.sin(a); gl.uniformMatrix4fv(un.Mo, false, [c, 0, s, 0, 0, 1, 0, 0, -s, 0, c, 0, p[0], meshH(...p), p[1], 1]); gl.uniformMatrix3fv(un.Nm, false, [c, 0, s, 0, 1, 0, -s, 0, c]); bind(R, D.man); gl.drawArrays(gl.TRIANGLES, 0, D.man[1]); gl.uniformMatrix4fv(un.Mo, false, ID); gl.uniformMatrix3fv(un.Nm, false, ID3); }
    if (D.grass && Math.hypot(eye[0] - MEADOW.c[0], eye[2] - MEADOW.c[1]) < 260 && eye[1] < 70) {
      const k = [0.12, 0.45, 1][G0.A.lvl], h = S.p[1] - meadowH(S.p[0], S.p[2]), low = STILL || S.mode !== 'fly' ? 0 : clamp(1.2 - h / 1.6, 0, 1) * clamp(S.n || 0, 0, 1);
      sway(R, S); gl.uniform4fv(un.df, [S.p[0], S.p[2], 9 * low, 217]); for (const T of [D.grass, D.flower]) instAt(R, T.mesh, T.ib, 0, Math.round(T.n * k)); gl.uniform4fv(un.gw, [0, 0, 0, 0]); gl.uniform4fv(un.df, [0, 0, 0, 0]); }
  }
  // where the balloon lifts off: the grass, the crew's van and trailer, the fan, and the crew
  function drawField(R, S, eye) {
    const D = R.fd; if (!D || Math.hypot(eye[0] - LAWN.c[0], eye[2] - LAWN.c[1]) > 2600) return; const { gl, un } = R; gl.uniform2fv(un.mc, LAWN.c);
    gl.polygonOffset(1, -20); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); bind(R, D.ground); gl.drawArrays(gl.TRIANGLES, 0, D.ground[1]); gl.depthMask(true); gl.disable(gl.BLEND); gl.polygonOffset(1, 1);
    bind(R, D.things); gl.drawArrays(gl.TRIANGLES, 0, D.things[1]);
    if (D.grass && Math.hypot(eye[0] - LAWN.c[0], eye[2] - LAWN.c[1]) < 200 && eye[1] < LAWN.y + 60) { sway(R, S); gl.uniform4fv(un.df, [0, 0, 0, 217]); for (const T of [D.grass, D.flower]) instAt(R, T.mesh, T.ib, 0, Math.round(T.n * [0.12, 0.45, 1][G0.A.lvl])); gl.uniform4fv(un.gw, [0, 0, 0, 0]); gl.uniform4fv(un.df, [0, 0, 0, 0]); }
  }
  // grass tufts beside the runways (High), swaying in the wind
  function drawGrass(R, S) {
    if (!R.gr) return; const { gl, un } = R; sway(R, S);
    gl.uniform4fv(un.df, [S.p[0], S.p[2], 1.6 * windDown(S), 0]); drawInst(R, [R.gr], R.gr.n, R.gr.n); gl.uniform4fv(un.gw, [0, 0, 0, 0]); gl.uniform4fv(un.df, [0, 0, 0, 0]);
  }
  function sway(R, S) {
    const { gl, un } = R, Wd = (G0.ex && exOf(G0.ex.id) || {}).wind || WX[G0.wx].wind;
    const to = Wd ? (Wd.from + 180) * Math.PI / 180 : 0.8, kt = Wd ? Wd.kt : 3, k = 0.05 + kt / 20 * 0.3, t = typeof performance !== 'undefined' ? performance.now() / 1000 : 0;
    gl.uniform4fv(un.gw, [STILL ? 0 : t * (0.6 + kt / 15), Math.sin(to) * k, -Math.cos(to) * k, 0.5]);
  }
  // one tuft: thin blades leaning every way, lit like the ground they stand on
  function grassMesh() {
    const T = []; let sd = 3; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
    for (let b = 0; b < 12; b++) { const a = rnd() * 2 * Math.PI, f = rnd() * Math.PI, r = Math.sqrt(rnd()) * 0.42, x = Math.cos(a) * r, z = Math.sin(a) * r, h = 0.16 + rnd() * 0.24, lx = Math.cos(f * 2) * h * 0.4, lz = Math.sin(f * 2) * h * 0.4, w = 0.022;
      const hi = hex(['#A3B96F', '#B4C27C', '#93AE66', '#C6C486'][b % 4]), lo = hex('#86A05E'), n = [0, 1, 0];
      for (const [v, col] of [[[x - w * Math.sin(f), 0, z + w * Math.cos(f)], lo], [[x + w * Math.sin(f), 0, z - w * Math.cos(f)], lo], [[x + lx, h, z + lz], hi]]) T.push(...v, ...n, ...col, ...col, 12, 0, 0, 0, 0, 0, 0); }
    return T;
  }
  function grassSpots() {
    let sd = 5; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, out = [];
    for (const RW of RWYS) if (!RW.big) for (let i = 0; i < 5200; i++) { const u = -60 + rnd() * (RW.len + 120), v = (rnd() < 0.5 ? -1 : 1) * (RW.w / 2 + 3 + rnd() * rnd() * 80);
      const x = RW.A[0] + RW.dir[0] * u + RW.right[0] * v, z = RW.A[2] + RW.dir[2] * u + RW.right[2] * v; if (x > 100 && x < 400 && z < -55 && z > -170 || PADS.some((A) => Math.hypot(x - A.c[0], z - A.c[1]) < 17)) continue;
      const g = 0.82 + rnd() * 0.3; out.push(x, ground(x, z), z, 0.8 + rnd() * 0.7, g, g * (0.95 + rnd() * 0.1), g * 0.9, 0.7 + rnd() * 0.6); }
    return out;
  }
  function drawInst(R, sets, n, all) {
    for (const T of sets) {
      instAt(R, T.mesh, T.ib, 0, Math.min(T.n, Math.round(n * T.n / all)));
    }
  }
  // k instances of a mesh, from place from in the instance buffer
  function instAt(R, mesh, ib, from, k) {
    const { gl, ia, inst } = R; if (ia.io < 0 || !k) return; const o = from * 32;
    bind(R, mesh); gl.bindBuffer(gl.ARRAY_BUFFER, ib);
    gl.enableVertexAttribArray(ia.io); gl.vertexAttribPointer(ia.io, 4, gl.FLOAT, false, 32, o); inst.div(ia.io, 1);
    gl.enableVertexAttribArray(ia.ic); gl.vertexAttribPointer(ia.ic, 4, gl.FLOAT, false, 32, o + 16); inst.div(ia.ic, 1);
    inst.draw(gl.TRIANGLES, 0, mesh[1], k);
    inst.div(ia.io, 0); inst.div(ia.ic, 0); gl.disableVertexAttribArray(ia.io); gl.disableVertexAttribArray(ia.ic);
  }
  // the clouds drift with the wind at their height (its steady part; in calm weather, barely: 1.5 m/s),
  // and stay still for readers who ask for less motion
  function driftClouds(S, dt) {
    if (STILL) return;
    const at300 = (w) => (w && windVec({ from: w.from, kt: w.kt, gust: 0 }, 0, 300)) || [1.3, 0, 0.7], up = clamp((S.t - S.wt0) / 8, 0, 1);
    const v = add(mul(at300(S.wind), up), mul(at300(S.wold), 1 - up)), D = G0.cdr;
    for (const [i, k] of [[0, 0], [1, 2]]) D[i] = (((D[i] + v[k] * dt) % 9000) + 9000) % 9000;
  }
  // the clouds seen from above, as soft spots on a 9 km square that repeats, for their shadows on the ground
  function cloudShade(R, W) {
    const { gl } = R; if (typeof document === 'undefined') return; const N = 512, k = N / 9000, cv = R.shCv || (R.shCv = document.createElement('canvas')); cv.width = cv.height = N;
    const c = cv.getContext('2d'); c.fillStyle = '#000'; c.fillRect(0, 0, N, N); c.globalCompositeOperation = 'lighten';
    for (const q of clouds().slice(0, W.n)) for (const ox of [-N, 0, N]) for (const oz of [-N, 0, N]) {
      const x = (q.x - 300) * k + ox, z = q.z * k + oz, a = 230 * q.s * k, b = 130 * q.s * k; if (x < -a || x > N + a || z < -a || z > N + a) continue;
      c.save(); c.translate(x, z); c.scale(a, b); const g = c.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, '#fff'); g.addColorStop(0.6, '#ddd'); g.addColorStop(1, '#000');
      c.fillStyle = g; c.beginPath(); c.arc(0, 0, 1, 0, 2 * Math.PI); c.fill(); c.restore(); }
    gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, R.shTx); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, cv); gl.activeTexture(gl.TEXTURE0);
  }
  // the clouds' shadow picture is made afresh when the weather changes
  function cloudsFor(R, W) { if (R.cl && R.cloudKey !== G0.wx) { R.cloudKey = G0.wx; cloudShade(R, W); } }
  function drawDeck(R, W) {
    const { gl, un } = R; if (!W.deck) return;
    gl.uniformMatrix4fv(un.Mo, false, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, W.deck, 0, 1]); gl.uniformMatrix3fv(un.Nm, false, ID3);
    bind(R, R.deck); gl.drawArrays(gl.TRIANGLES, 0, R.deck[1]); gl.uniformMatrix4fv(un.Mo, false, ID);
  }
  // The rising air made visible, for the aircraft that soar: faint streaks drift upwards inside each thermal near the camera,
  // and stand still for readers who ask for less motion. They fade out close by, so they never fill the view.
  const HVS = 'attribute vec4 p;attribute vec2 v;uniform mat4 VP;varying vec2 u;varying float a;void main(){u=v;a=p.w;gl_Position=VP*vec4(p.xyz,1.);}';
  const HFS = 'precision mediump float;varying vec2 u;varying float a;uniform vec3 cl;void main(){float x=1.-u.x*u.x,y=1.-u.y*u.y;gl_FragColor=vec4(cl,a*x*x*y);}';
  function drawShimmer(R, S, eye, VP) {
    const K = R.shim, { gl } = R; if (!K || !P.soar || !G0.shimmer) return;
    const L = thermals(eye[0], eye[2], 3200), n = [30, 50, 70][G0.A.lvl], fr = (v) => v - Math.floor(v), t = STILL ? 0 : S.t; if (!L.length) return;
    const N = L.length * n * 36; if (!K.data || K.data.length < N) K.data = new Float32Array(N); const B = K.data; let o = 0;
    for (const q of L) {
      const y0 = ground(q.x, q.z), H = q.top - y0 - 60;
      for (let i = 0; i < n; i++) {
        const f = fr(i * 0.381966 + t * q.w * 0.9 / H), an = i * 2.39996 + t * 0.12, r = q.R * 0.95 * Math.sqrt(fr(i * 0.754878 + 0.13));
        const x = q.x + Math.cos(an) * r, z = q.z + Math.sin(an) * r, y = y0 + f * H, dx = x - eye[0], dz = z - eye[2], h = Math.hypot(dx, dz) || 1, d = Math.hypot(h, y - eye[1]);
        const a = 0.42 * sstep(3200, 1800, d) * sstep(20, 100, d) * sstep(0, 0.12, f) * sstep(1, 0.88, f) * (0.65 + 0.35 * Math.sin(t * 0.9 + i * 1.7)); if (a < 0.005) continue;
        // about as wide as a pixel or two far away, so the streaks do not break up
        const w = Math.max(5, d * 0.0075), hh = 42 + 30 * fr(i * 0.57), rx = -dz / h * w, rz = dx / h * w;
        for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) { B[o++] = x + rx * u; B[o++] = y + hh * v; B[o++] = z + rz * u; B[o++] = a; B[o++] = u; B[o++] = v; }
      }
    }
    softly(R, B, o, VP, [1, 0.97, 0.88]);
  }
  // soft-edged patches in one colour: o numbers of B, six a corner (place, how solid, place in the patch from -1 to 1)
  function softly(R, B, o, VP, col) {
    if (!o) return; const K = R.shim, { gl } = R;
    gl.useProgram(K.p); for (const k in R.at) gl.disableVertexAttribArray(R.at[k]);
    gl.uniformMatrix4fv(K.VP, false, VP); gl.uniform3fv(K.cl, col); gl.bindBuffer(gl.ARRAY_BUFFER, K.b); gl.bufferData(gl.ARRAY_BUFFER, B.subarray(0, o), gl.DYNAMIC_DRAW);
    gl.enableVertexAttribArray(K.a); gl.vertexAttribPointer(K.a, 4, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(K.v); gl.vertexAttribPointer(K.v, 2, gl.FLOAT, false, 24, 16);
    gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); gl.drawArrays(gl.TRIANGLES, 0, o / 6);
    gl.depthMask(true); gl.disable(gl.BLEND); gl.disableVertexAttribArray(K.a); gl.disableVertexAttribArray(K.v); gl.useProgram(R.pr);
  }
  // ---------------- the water a floatplane throws up: a wake of foam behind each float, two bow waves that spread, and spray
  // beside the floats. The spray is strongest at the hump and is left out for readers who ask for less motion.
  const FOAM = 110, DROPS = [70, 160, 280];
  function splash(S, dt) {
    let X = G0.fx; if (!X || X.S !== G0.S) X = G0.fx = { S: G0.S, trail: [], drops: [], due: 0, touch: S.touch || 0, k: 0 };
    const H = S.hy, f = rot(S.q, [1, 0, 0]), fl = Math.hypot(f[0], f[2]) || 1, fw = [f[0] / fl, 0, f[2] / fl], rt = [-fw[2], 0, fw[0]], rnd = () => { X.k = (X.k * 16807 + 11) % 2147483647; return X.k / 2147483647; };
    for (const d of X.drops) { d.t += dt; d.v[1] -= 9.8 * dt; for (let i = 0; i < 3; i++) d.p[i] += d.v[i] * dt; } X.drops = X.drops.filter((d) => d.t < d.T && d.p[1] > -0.3);
    X.trail = X.trail.filter((q) => S.t - q.t < 16);
    const last = X.trail[X.trail.length - 1], at = add(S.p, mul(fw, -2.4)), U = H ? Math.abs(H.U) : 0, on = H && U > 0.8;
    if (on ? !last || last.gap || Math.hypot(at[0] - last.x, at[2] - last.z) > Math.max(0.8, U * 0.16) : last && !last.gap) {
      X.trail.push({ x: at[0], z: at[2], rx: rt[0], rz: rt[2], t: S.t, U, w: on ? clamp(U / 7, 0.15, 1) * (0.45 + 0.55 * Math.min(1, H.load * 1.4)) : 0, gap: !on }); if (X.trail.length > FOAM) X.trail.shift(); }
    if (STILL || !dt) { if (STILL) X.drops = []; return X; }
    const throwUp = (n, k, burst) => { for (let i = 0; i < n && X.drops.length < DROPS[G0.A.lvl]; i++) {
      const sd = i % 2 ? 1 : -1, bow = burst ? 2.4 - 4 * rnd() : (U < 13 ? 2.2 : 0.8) - 1.6 * rnd(), out = (1.6 + 2.6 * rnd()) * k, up = (1.4 + 2.6 * rnd()) * k, b = add(S.p, rot(S.q, [bow, 0, sd * (P.float.z + 0.45)]));
      X.drops.push({ p: [b[0], 0.1, b[2]], v: [rt[0] * sd * out + S.v[0] * (0.35 + 0.3 * rnd()), up, rt[2] * sd * out + S.v[2] * (0.35 + 0.3 * rnd())], t: 0, T: 0.55 + 0.6 * rnd(), s: 0.22 + 0.3 * rnd() }); } };
    if (H && U > 3) { const k = clamp(U / 11, 0, 1.1) * (0.4 + 0.6 * Math.min(1, H.load * 1.3)); X.due += dt * DROPS[G0.A.lvl] * 1.3 * k; const n = Math.floor(X.due); X.due -= n; throwUp(n, k); }
    if ((S.touch || 0) > X.touch) { X.touch = S.touch; throwUp(50, 1.15, true); }
    return X;
  }
  const foamCol = (TL) => TL.at.map((v, i) => Math.min(1, 0.72 * v + 0.26 * TL.sc[i] * (TL.sunK || 0)));
  function drawWake(R, S, VP, TL, X) {
    const K = R.shim, L = X.trail; if (!K || L.length < 2) return;
    const N = L.length * 4 * 36; if (!K.data || K.data.length < N) K.data = new Float32Array(N); const B = K.data; let o = 0;
    // one strip: how far to the side its middle is, how wide, how solid, for each place along the wake
    const strip = (side, half, solid) => { for (let i = 0; i + 1 < L.length; i++) {
      const a = L[i], b = L[i + 1]; if (a.gap || !a.w) continue;
      const c = (q, u) => { const age = S.t - q.t, m = side(q, age), h = half(q, age) * u; return [q.x + q.rx * (m + h), 0.07, q.z + q.rz * (m + h), solid(q, age)]; };
      for (const [q, u] of [[a, -1], [a, 1], [b, 1], [a, -1], [b, 1], [b, -1]]) { const v = c(q, u); B[o++] = v[0]; B[o++] = v[1]; B[o++] = v[2]; B[o++] = Math.max(0, v[3]); B[o++] = u; B[o++] = 0; }
    } };
    const z = P.float.z, fade = (age, T) => Math.pow(clamp(1 - age / T, 0, 1), 1.5);
    for (const sd of [-1, 1]) {
      strip(() => sd * z, (q, age) => 0.55 + 0.32 * Math.min(age, 7), (q, age) => 0.75 * q.w * fade(age, 13));
      strip((q, age) => sd * (z + 0.7 + Math.min(1.6, q.U * 0.22) * age), (q, age) => 0.3 + 0.1 * age, (q, age) => 0.42 * q.w * fade(age, 9));
    }
    softly(R, B, o, VP, foamCol(TL));
  }
  // the wind under a helicopter close to the ground: dust that spreads out in a ring, or spray over the lake. It grows with what the rotor carries and
  // fades with height, and is left out for readers who ask for less motion.
  const windDown = (S) => P.rotor && S.mode === 'fly' ? clamp(1.15 - (S.p[1] - land(S.p[0], S.p[2])) / 15, 0, 1) * clamp((S.n || 0) * 1.4 - 0.3, 0, 1) * clamp(1.2 - Math.hypot(S.v[0], S.v[2]) / 15, 0, 1) : 0;
  function dust(S, dt) {
    let X = G0.fx; if (!X || X.S !== G0.S) X = G0.fx = { S: G0.S, trail: [], drops: [], due: 0, k: 7 }; const k = windDown(S), rnd = () => { X.k = (X.k * 16807 + 11) % 2147483647; return X.k / 2147483647; };
    for (const d of X.drops) { d.t += dt; const f = Math.exp(-1.1 * dt); d.v = [d.v[0] * f, d.v[1] * f, d.v[2] * f]; for (let i = 0; i < 3; i++) d.p[i] += d.v[i] * dt; } X.drops = X.drops.filter((d) => d.t < d.T);
    if (STILL) { X.drops = []; return X; } if (!dt || k < 0.05) return X;
    X.wet = onLake(S.p[0], S.p[2]) && padH(S.p[0], S.p[2]) == null; const most = [36, 80, 140][G0.A.lvl]; X.due += dt * most * 0.9 * k; let n = Math.floor(X.due); X.due -= n;
    for (; n > 0 && X.drops.length < most; n--) { const a = rnd() * 2 * Math.PI, r = 4.5 + 3.5 * rnd(), v = (6 + 5 * rnd()) * k, x = S.p[0] + Math.cos(a) * r, z = S.p[2] + Math.sin(a) * r;
      X.drops.push({ p: [x, land(x, z) + 0.25, z], v: [Math.cos(a) * v, (X.wet ? 1.1 : 0.55) * (0.4 + rnd()), Math.sin(a) * v], t: 0, T: 0.9 + 0.7 * rnd(), s: 0.6 + 0.7 * rnd(), a: X.wet ? 0.5 : 0.36 * k }); }
    return X;
  }
  function drawSpray(R, S, eye, VP, TL, X) {
    const K = R.shim, L = X.drops; if (!K || !L.length) return;
    const N = L.length * 36; if (!K.data || K.data.length < N) K.data = new Float32Array(N); const B = K.data; let o = 0;
    for (const d of L) {
      const u = d.t / d.T, z = norm(sub(eye, d.p)), x = norm(cross([0, 1, 0], z)), y = cross(z, x), w = d.s * (0.7 + 2.2 * u), a = (d.a || 0.62) * Math.min(1, u * 8) * (1 - u);
      for (const [p, q] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) { for (let i = 0; i < 3; i++) B[o++] = d.p[i] + (x[i] * p + y[i] * q) * w; B[o++] = a; B[o++] = p; B[o++] = q; }
    }
    softly(R, B, o, VP, P.rotor && !X.wet ? foamCol(TL).map((v, i) => v * [0.86, 0.82, 0.68][i]) : foamCol(TL));
  }
  // the flame's strength as a light, with a gentle flicker (even for readers who ask for less motion)
  const lick = (S, k = 0) => STILL ? 1 : 1 + 0.07 * Math.sin(S.t * 23 + k) + 0.05 * Math.sin(S.t * 37 + 2 * k + 1), glow = (S) => 1.15 * (S.flame || 0) * lick(S);
  // round soft patches that face the camera: [place, size, how solid]
  function patches(R, eye, VP, L, col) {
    const K = R.shim; if (!K || !L.length) return; const N = L.length * 36; if (!K.data || K.data.length < N) K.data = new Float32Array(N); const B = K.data; let o = 0;
    for (const [c, w, a] of L) { const z = norm(sub(eye, c)), x = norm(cross(Math.abs(z[1]) > 0.98 ? [1, 0, 0] : [0, 1, 0], z)), y = cross(z, x); for (const [p, q] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) { for (let i = 0; i < 3; i++) B[o++] = c[i] + (x[i] * p + y[i] * q) * w; B[o++] = a; B[o++] = p; B[o++] = q; } }
    softly(R, B, o, VP, col);
  }
  // the burner's flame: blue at its foot, then orange with a bright heart, up into the cloth; between burns only the two small pilot lights
  function drawFlame(R, S, C, VP) {
    const f = S.flame || 0, up = rot(S.q, [0, 1, 0]), at = (x, y) => add(S.p, add(rot(S.q, [x, 0, 0]), mul(up, FLAME.y - P.cg + y))), out = [], heart = [], blue = [];
    [-FLAME.x, FLAME.x].forEach((x, k) => {
      blue.push([at(x, 0.03), 0.05, 0.8]); if (f < 0.03) return; const l = 3.9 * f * lick(S, k * 2.1);
      for (let i = 0; i < 16; i++) { const u = i / 15, w = (0.14 + 0.44 * Math.sin(Math.PI * Math.min(1, 0.05 + 0.75 * u))) * (0.5 + 0.5 * f), s = STILL ? 0 : 0.05 * u * Math.sin(S.t * 19 + i * 0.7 + k * 2); out.push([at(x * (1 - 0.5 * u) + s, 0.05 + u * l), w * (1 - 0.45 * u * u), 0.5 * f * (1 - 0.8 * u)]); if (u < 0.75) heart.push([at(x * (1 - 0.4 * u) + s * 0.6, 0.08 + u * l), w * 0.52, 0.6 * f * (1 - 1.1 * u)]); }
      for (let i = 0; i < 4; i++) blue.push([at(x, 0.04 + i * 0.07), 0.14, 0.5 * f]);
    });
    patches(R, C.eye, VP, blue, [0.32, 0.56, 1]); patches(R, C.eye, VP, out, [1, 0.5, 0.14]); patches(R, C.eye, VP, heart, [1, 0.88, 0.6]);
  }
  // seen from above: a line of dots on the ground, where the wind at this height takes it in the next minute and a half
  function drawDrift(R, S, eye, VP) {
    const w = windAt(S, S.p[1] - grass(S.p[0], S.p[2]) + 10), L = []; if (Math.hypot(w[0], w[2]) < 0.5) return;
    for (let k = 0; k <= 18; k++) { const x = S.p[0] + w[0] * k * 5, z = S.p[2] + w[2] * k * 5, y = grass(x, z) + 2.5, d = len(sub([x, y, z], eye)); L.push([[x, y, z], d * (k ? 0.009 : 0.014), 0.95 * (1 - k / 24)]); }
    patches(R, eye, VP, L, [1, 0.97, 0.88]);
  }
  // The clouds, after the sky and from far to near, each a picture turned to the camera. The 9 km square of clouds
  // repeats in every direction; the clouds fade in at SEE metres, and fade out just before the camera flies through one.
  const SEE = 8000;
  function drawClouds(R, W, TL, WXU, eye, VP) {
    const K = R.cl, { gl } = R; if (!K || !W.n) return;
    const D = G0.cdr, L = [], T9 = 9000;
    for (const c of clouds().slice(0, W.n)) {
      const y = W.base + c.j * W.spread, x0 = c.x + D[0], z0 = c.z + D[1];
      for (let i = Math.ceil((eye[0] - SEE - x0) / T9); x0 + i * T9 < eye[0] + SEE; i++) for (let j = Math.ceil((eye[2] - SEE - z0) / T9); z0 + j * T9 < eye[2] + SEE; j++) {
        const x = x0 + i * T9, z = z0 + j * T9; if (VP[3] * x + VP[7] * y + VP[11] * z + VP[15] < -300) continue;
        const d = Math.hypot(x - eye[0], y + 50 - eye[1], z - eye[2]), a = sstep(SEE, SEE * 0.7, d) * sstep(60, 260, d); if (a > 0.01) L.push([d, x, y, z, c, a]);
      }
    }
    if (!L.length) return; L.sort((a, b) => b[0] - a[0]);
    const N = L.length * 48; if (!K.data || K.data.length < N) K.data = new Float32Array(N * 1.5 | 0); const B = K.data; let o = 0;
    for (const [d, x, y, z, c, a] of L) {
      // turned about the upright axis, and tipped part of the way when seen from below or above
      const dx = x - eye[0], dz = z - eye[2], h = Math.hypot(dx, dz) || 1, rx = -dz / h, rz = dx / h, t = clamp((y + 50 - eye[1]) / d, -0.85, 0.85), up = Math.sqrt(1 - t * t), w = 330 * c.s, hh = 290 * c.s * (0.85 + c.j * 0.3);
      const P = (u, v) => { B[o++] = x + rx * u * w - dx / h * t * (v - 0.2) * hh; B[o++] = y + up * (v - 0.2) * hh; B[o++] = z + rz * u * w - dz / h * t * (v - 0.2) * hh; B[o++] = 0; B[o++] = ((c.v & 1) + clamp((c.j > 0.5 ? u : -u) * 0.5 + 0.5, 0.004, 0.996)) / 2; B[o++] = ((c.v >> 1) + clamp(v, 0.006, 0.994)) / 2; B[o++] = a; B[o++] = 1; };
      P(-1, 0); P(1, 0); P(1, 1); P(-1, 0); P(1, 1); P(-1, 1);
    }
    gl.useProgram(K.p); for (const k in R.at) gl.disableVertexAttribArray(R.at[k]);
    gl.uniformMatrix4fv(K.u.VP, false, VP); gl.uniform3fv(K.u.eye, eye); gl.uniform3fv(K.u.sun, TL.sun); gl.uniform4fv(K.u.wx, WXU); gl.uniform4fv(K.u.tod, TL.tod);
    for (const k of ['sc', 'zt', 'ht', 'at']) gl.uniform3fv(K.u[k], TL[k]);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, K.tx); gl.uniform1i(K.u.tx, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, K.b); gl.bufferData(gl.ARRAY_BUFFER, B.subarray(0, o), gl.DYNAMIC_DRAW);
    for (const [k, off] of [['p', 0], ['v', 16]]) { gl.enableVertexAttribArray(K.a[k]); gl.vertexAttribPointer(K.a[k], 4, gl.FLOAT, false, 32, off); }
    gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); gl.drawArrays(gl.TRIANGLES, 0, o / 8);
    gl.depthMask(true); gl.disable(gl.BLEND); gl.disableVertexAttribArray(K.a.p); gl.disableVertexAttribArray(K.a.v); gl.useProgram(R.pr);
  }
  // the windmill's sails, turning slowly; still for readers who ask for less motion
  function drawSails(R, S) {
    if (P.quad) return; const { gl, un } = R, a = STILL ? 0.35 : 0.35 + S.t * 0.8, c = Math.cos(MILL.a), s = Math.sin(MILL.a), X = [c, 0, s], Y0 = [0, 1, 0], Z0 = [-s, 0, c], Y = add(mul(Y0, Math.cos(a)), mul(Z0, Math.sin(a))), Z = add(mul(Y0, -Math.sin(a)), mul(Z0, Math.cos(a))), [hx, hz, hy] = MILL.hub;
    gl.uniformMatrix3fv(un.Nm, false, [...X, ...Y, ...Z]); gl.uniformMatrix4fv(un.Mo, false, [...X, 0, ...Y, 0, ...Z, 0, hx, hy, hz, 1]); bind(R, R.sails); gl.drawArrays(gl.TRIANGLES, 0, R.sails[1]);
    gl.uniformMatrix4fv(un.Mo, false, ID); gl.uniformMatrix3fv(un.Nm, false, ID3);
  }
  // the windsock: it swings to point where the wind blows, and hangs down as the wind drops (straight out at 15 kt)
  function drawSock(R, S) {
    const { gl, un } = R, w = P.balloon ? morning(LAWN.y + 3, 3) : S.wind || S.wold ? windAt(S, 6) : [0, 0, 0], sp = Math.hypot(w[0], w[2]);
    const th = sp > 0.05 ? Math.atan2(-w[2], w[0]) : 0, fl = STILL ? 0 : Math.sin(S.t * 7.3) * 0.04 * Math.min(1, sp / 4);
    const ph = (1 - Math.min(1, sp / (15 * KT))) * 1.3 + fl, c = Math.cos(th), s2 = Math.sin(th), cp = Math.cos(ph), sn = Math.sin(ph);
    const X = [cp * c, -sn, -cp * s2], Y = [sn * c, cp, -sn * s2], Z = [s2, 0, c];
    gl.uniformMatrix3fv(un.Nm, false, [...X, ...Y, ...Z]); bind(R, R.sock);
    for (const q of socks()) { gl.uniformMatrix4fv(un.Mo, false, [...X, 0, ...Y, 0, ...Z, 0, ...q, 1]); gl.drawArrays(gl.TRIANGLES, 0, R.sock[1]); }
    if (P.balloon) { const k = 0.3, m = (v) => mul(v, k), q = LAWN.sock; gl.uniformMatrix4fv(un.Mo, false, [...m(X), 0, ...m(Y), 0, ...m(Z), 0, q[0], meshH(...q) + 3.05, q[1], 1]); gl.drawArrays(gl.TRIANGLES, 0, R.sock[1]); }
    if (P.quad) { const k = 0.4, m = (v) => mul(v, k); gl.uniformMatrix4fv(un.Mo, false, [...m(X), 0, ...m(Y), 0, ...m(Z), 0, MEADOW.sock[0], meshH(...MEADOW.sock) + 3.05, MEADOW.sock[1], 1]); gl.drawArrays(gl.TRIANGLES, 0, R.sock[1]); }
    gl.uniformMatrix4fv(un.Mo, false, ID); gl.uniformMatrix3fv(un.Nm, false, ID3);
  }
  // ---------------- the lamps: x, y, z, colour and size (about a metre for a runway light)
  function lampsFixed() {
    const L = [], put = (x, y, z, c, k) => L.push(x, y, z, ...c, k);
    // white edge lights along both sides of the runway; green across the near (west) end, red across the far end
    for (const RW of RWYS) {
      const p = (u, v) => [RW.A[0] + RW.dir[0] * u + RW.right[0] * v, RW.A[2] + RW.dir[2] * u + RW.right[2] * v], hw = RW.w / 2;
      for (let u = 0; u <= RW.len; u += 60) for (const v of [-hw - 1.5, hw + 1.5]) { const q = p(u, v); put(q[0], 0.6, q[1], [1, 0.86, 0.6], 1.4); }
      for (let v = -hw; v <= hw; v += 3) { const a = p(-3, v), b = p(RW.len + 3, v); put(a[0], 0.5, a[1], [0.35, 1, 0.45], 1.4); put(b[0], 0.5, b[1], [1, 0.3, 0.25], 1.4); }
    }
    // the large airport: a line of approach lights with a crossbar before each end, blue along the taxiway, white over the apron
    { const RW = RWYS[2], q = (u, v, y, c, k) => put(RW.A[0] + RW.dir[0] * u + RW.right[0] * v, y, RW.A[2] + RW.dir[2] * u + RW.right[2] * v, c, k), Wh = [1, 0.95, 0.8], Bl = [0.35, 0.55, 1];
      for (const e of [0, 1]) { const f = (d) => e ? RW.len + d : -d; for (let d = 60; d <= 720; d += 60) for (const v of [-5.8, 0, 5.8]) q(f(d), v, 0.6, Wh, 1.6); for (let v = -24; v <= 24; v += 4) q(f(300), v, 0.6, Wh, 1.6); }
      for (let u = 0; u <= RW.len; u += 60) for (const v of [106.5, 132.5]) q(u, v, 0.4, Bl, 0.8);
      for (let u = 30; u < RW.len; u += 30) q(u, 0, 0.3, u > RW.len - 300 ? [1, 0.35, 0.28] : Wh, 0.8); for (const e of [0, 1]) for (let d = 60; d <= 840; d += 60) for (const s2 of [1, -1]) for (const v of [9, 10.5, 12]) q(e ? RW.len - d : d, s2 * v, 0.3, Wh, 0.8);
      for (const u of [880, 1260, 1640]) for (const e of [-2, 0, 2]) q(u + e, 321, 23.8, [1, 0.95, 0.82], 2.8);
      for (let u = 990; u <= 1530; u += 60) q(u, 329, 14.4, [1, 0.88, 0.6], 2.2); for (const u of [610, 740]) q(u, 189, 15.5, [1, 0.88, 0.6], 2.2);
      q(1695.5, 350.5, 36.8, [1, 0.9, 0.7], 2); q(1695.5, 350.5, 46.3, [1, 0.2, 0.15], 1.6); }
    // blue lights along the taxiway, and lamps on the hangar over the apron
    for (let z = -60; z <= -20; z += 10) for (const x of [148, 172]) put(x, 0.4, z, [0.35, 0.55, 1], 0.8);
    for (const x of [155, 190, 225]) put(x, 8.6, -99.4, [1, 0.88, 0.6], 2);
    for (const x of [275, 300, 325]) put(x, 6.8, -103.5, [1, 0.88, 0.6], 1.6);
    put(355, 20.5, -126, [1, 0.9, 0.7], 1.6); put(355, 25.2, -126, [1, 0.2, 0.15], 1.4);
    put(300, 6.4, -40, [1, 0.9, 0.7], 1.2);
    // green round each helicopter pad, and a lamp over the clinic's door
    for (const A of PADS) { const { dir, rt } = padDir(A), y = (A.up ? padTop(A) : 0) + 0.3; for (const [u, v] of padLights) put(A.c[0] + dir[0] * u + rt[0] * v, y, A.c[1] + dir[2] * u + rt[2] * v, [0.35, 1, 0.45], 0.9); if (A.id === 'village') put(A.c[0] - rt[0] * 26.6, y + 3, A.c[1] - rt[2] * 26.6, [1, 0.88, 0.6], 1.8); }
    return L;
  }
  // the plane's lights: red on the left wingtip, green on the right, white on the tail, and the red beacon on the
  // fin, which flashes (once a second; steady when the reader asks for less motion)
  function lampsPlane(R, S) {
    const E = R.ends, at = (q, o) => add(S.p, rot(S.q, add(q, o))), on = STILL || (S.t % 1) < 0.12;
    if (P.quad) return [...at(E.L, [0, 0, 0]), 1, 0.15, 0.12, 0.06, ...at(E.R, [0, 0, 0]), 0.2, 1, 0.35, 0.06, ...at(E.T, [0, 0, 0]), 1, 1, 0.95, 0.05, ...at(E.B, [0, 0.01, 0]), 1, 0.12, 0.08, on ? 0.1 : 0];
    return [...at(E.L, [0, 0, -0.08]), 1, 0.15, 0.12, 0.9, ...at(E.R, [0, 0, 0.08]), 0.2, 1, 0.35, 0.9, ...at(E.T, [-0.08, 0, 0]), 1, 1, 0.95, 0.8,
      ...at(E.B, [0, 0.1, 0]), 1, 0.12, 0.08, on ? 1.4 : 0];
  }
  function drawLamps(R, S, VP, eye, fog, k, own) {
    const { gl } = R, Lm = R.lamps; if (!Lm || k <= 0) return;
    gl.useProgram(Lm.p); for (const a in R.at) gl.disableVertexAttribArray(R.at[a]);
    gl.uniformMatrix4fv(Lm.u.VP, false, VP); gl.uniform3fv(Lm.u.eye, eye); gl.uniform1f(Lm.u.ps, G0.dpr * k); gl.uniform1f(Lm.u.fog, fog * 1.6); gl.uniform1f(Lm.u.mx, Math.min(Lm.mx, 40 * G0.dpr));
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.depthMask(false);
    const one = (b, n) => { gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.enableVertexAttribArray(Lm.a); gl.vertexAttribPointer(Lm.a, 3, gl.FLOAT, false, 28, 0);
      gl.enableVertexAttribArray(Lm.c); gl.vertexAttribPointer(Lm.c, 4, gl.FLOAT, false, 28, 12); gl.drawArrays(gl.POINTS, 0, n); };
    one(Lm.fixed, Lm.nf);
    if (own && R.ends.L) { gl.bindBuffer(gl.ARRAY_BUFFER, Lm.plane); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(lampsPlane(R, S)), gl.DYNAMIC_DRAW); one(Lm.plane, 4); }
    gl.disableVertexAttribArray(Lm.a); gl.disableVertexAttribArray(Lm.c);
    gl.depthMask(true); gl.disable(gl.BLEND); gl.useProgram(R.pr);
  }
  // the four approach lights left of each runway's aiming point, seen from in front, by day too: a dark spot first, so
  // the red shows against bright ground, then the light itself
  function drawPapi(R, S, VP, eye, fog) {
    const { gl } = R, Lm = R.lamps; if (!Lm) return; const D = [], B = [];
    for (const E of ends()) {
      const { d, ang } = fromEnd(S, E); if (d < 0 || d > 7000) continue;
      papiWhite(ang).forEach((w, k) => { const q = add(E.aim, mul(E.right, -(E.w / 2 + 10 + (3 - k) * 9)));
        B.push(q[0], 1, q[2], 1, 1, 1, 12); D.push(q[0], 1, q[2], ...(w ? [1, 1, 0.95] : [1, 0.06, 0.04]), 10); });
    }
    if (!D.length) return;
    gl.useProgram(Lm.p); for (const a in R.at) gl.disableVertexAttribArray(R.at[a]);
    gl.uniformMatrix4fv(Lm.u.VP, false, VP); gl.uniform3fv(Lm.u.eye, eye); gl.uniform1f(Lm.u.ps, G0.dpr); gl.uniform1f(Lm.u.fog, fog * 1.6); gl.uniform1f(Lm.u.mx, Math.min(Lm.mx, 20 * G0.dpr));
    gl.enable(gl.BLEND); gl.depthMask(false); gl.bindBuffer(gl.ARRAY_BUFFER, Lm.plane);
    gl.enableVertexAttribArray(Lm.a); gl.enableVertexAttribArray(Lm.c);
    for (const [P, dark] of [[B, 1], [D, 0]]) {
      if (dark) gl.blendFunc(gl.ZERO, gl.ONE_MINUS_SRC_COLOR); else gl.blendFunc(gl.ONE, gl.ONE);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(P), gl.DYNAMIC_DRAW);
      gl.vertexAttribPointer(Lm.a, 3, gl.FLOAT, false, 28, 0); gl.vertexAttribPointer(Lm.c, 4, gl.FLOAT, false, 28, 12); gl.drawArrays(gl.POINTS, 0, P.length / 7);
    }
    gl.disableVertexAttribArray(Lm.a); gl.disableVertexAttribArray(Lm.c);
    gl.depthMask(true); gl.disable(gl.BLEND); gl.useProgram(R.pr);
  }
  // inside a cloud, or the cloud deck, everything fades into grey: how deep in (0 to 1) the camera is
  function inCloud(eye, W) {
    let k = W.deck ? sstep(0, 25, 45 - Math.abs(eye[1] - W.deck - 20)) : 0;
    const D = G0.cdr, ex = 300 + (((eye[0] - D[0] - 300) % 9000) + 9000) % 9000, ez = (((eye[2] - D[1]) % 9000) + 9000) % 9000;
    for (const c of clouds().slice(0, W.n)) {
      const dx = Math.abs(ex - c.x) / (220 * c.s), dz = Math.abs(ez - c.z) / (110 * c.s), dy = (eye[1] - W.base - c.j * W.spread) / (55 * c.s);
      if (dx < 1 && dz < 1 && dy > -0.1 && dy < 1) k = Math.max(k, sstep(1, 0.6, Math.max(dx, dz, Math.abs(dy - 0.45) * 2)));
    }
    return k;
  }
  // rain: streaks in a box around the camera, falling and drifting with the wind; each streak is drawn along its
  // motion past the camera, so they slant as the plane flies. Fewer on lower quality.
  function drawRain(R, S, eye, W, lvl, dt) {
    const { gl, un } = R, Rn = R.rain, n = Math.round(W.rain * [400, 850, 1400][lvl]); if (!n) return;
    const B = 24, wv = S.wind || S.wold ? windAt(S, S.p[1] - surf(S.p[0], S.p[2])) : [0, 0, 0], fall = STILL ? 5 : 9;
    if (!Rn.pos) { Rn.pos = new Float32Array(Rn.n * 3); let sd = 5; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647; for (let i = 0; i < Rn.pos.length; i++) Rn.pos[i] = eye[i % 3] + (rnd() * 2 - 1) * B; }
    const dv = [wv[0], -fall, wv[2]], rel = sub(dv, S.v), rl = len(rel), k = Math.min(STILL ? 0.03 : 0.07, 4 / Math.max(rl, 1e-3)), P3 = Rn.pos;
    for (let i = 0; i < n; i++) {
      // each drop falls and drifts in the world; once it leaves the box around the camera it comes back on the far side
      for (let a = 0; a < 3; a++) { const v = P3[i * 3 + a] + dv[a] * dt - eye[a]; P3[i * 3 + a] = eye[a] + (((v + B) % (2 * B) + 2 * B) % (2 * B) - B); }
      const x = P3[i * 3], y = P3[i * 3 + 1], z = P3[i * 3 + 2], o = i * 2 * NF;
      Rn.data[o] = x; Rn.data[o + 1] = y; Rn.data[o + 2] = z;
      Rn.data[o + NF] = x - rel[0] * k; Rn.data[o + NF + 1] = y - rel[1] * k; Rn.data[o + NF + 2] = z - rel[2] * k;
    }
    gl.bindBuffer(gl.ARRAY_BUFFER, Rn.b); gl.bufferData(gl.ARRAY_BUFFER, Rn.data.subarray(0, n * 2 * NF), gl.DYNAMIC_DRAW);
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
    const rb = 0.3 + 0.7 * (G0.TL ? G0.TL.ht[1] : 1); gl.uniform4fv(un.fixc, [0.93 * rb, 0.95 * rb, 0.98 * rb, 0.55]); bind(R, [Rn.b, n * 2]); gl.drawArrays(gl.LINES, 0, n * 2);
    gl.depthMask(true); gl.disable(gl.BLEND); gl.uniform4fv(un.fixc, [0, 0, 0, 0]);
  }
  // the frame time and quality, top left, with ?flydebug
  function debug(R) {
    if (!/flydebug/.test(QS) || !G0.ui) return;
    const c = G0.ui.getContext('2d'), L = LEVELS[G0.A.lvl], txt = (R.two ? 'WebGL 2' : 'WebGL 1') + ' · ' + ['Low', 'Medium', 'High'][G0.A.lvl] + (G0.qual === 'auto' ? ' (auto)' : '')
      + ' · ' + (G0.ft * 1000).toFixed(1) + ' ms · res ' + G0.dpr.toFixed(2) + (R.two ? ' · MSAA ' + Math.min(L.msaa, R.post ? R.post.max : 0) : '') + ' · trees ' + (R.tr ? L.trees : 260);
    c.save(); c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.font = '600 12px system-ui, sans-serif'; c.fillStyle = 'rgba(11,34,51,.75)'; const y = G0.ui.clientHeight - 30; c.fillRect(8, y, c.measureText(txt).width + 16, 22); c.fillStyle = '#FFFDF8'; c.fillText(txt, 16, y + 15); c.restore();
  }
  function draw(dt) {
    const cv = G0.cv, R = G0.gl, S = G0.S && between(G0.S); if (!cv || !R || !S) return;
    const { gl, un } = R;
    // the quality level: set by the user, or by Auto from the smoothed frame time (paused frames don't count)
    if (dt > 0 && dt < 0.09) G0.ft = G0.ft ? G0.ft * 0.95 + dt * 0.05 : dt; // (a longer gap is a hidden tab)
    if (G0.qual === 'auto' && dt > 0 && !G0.paused) { G0.A.ft = G0.ft; autoQ(G0.A, dt); }
    const L = LEVELS[G0.A.lvl], dpr = G0.dpr = Math.min(L.res, (typeof devicePixelRatio !== 'undefined' && devicePixelRatio) || 1) * G0.A.low;
    // a phone held sideways: the picture takes the screen's height, less the page's header
    // full screen: the picture fills it
    if (fsEl() && fsEl() === cv.parentElement) flyH((G0.winFull ? cv.parentElement.clientHeight : innerHeight) + 'px');
    else if (G0.touch && typeof innerHeight !== 'undefined' && innerWidth > innerHeight && innerHeight < 560) flyH(Math.max(240, innerHeight - 64) + 'px');
    else flyH('');
    const w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr);
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    if (R.post) { target(R, w, h, w * h > 2.6e6 ? Math.min(2, L.msaa) : L.msaa); gl.bindFramebuffer(gl.FRAMEBUFFER, R.post.ok ? R.post.fb : null); }
    gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clearStencil(0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT);
    const W = WX[G0.wx], TL = G0.TL && G0.TL.id === G0.tod ? G0.TL : (G0.TL = Object.assign({ id: G0.tod }, todLight(G0.tod))), SUNd = TL.sun;
    G0.ck3 = G0.cam === 1 && !P.quad && !P.balloon && G0.A.lvl > 0 && !!R.ck;
    // the rate of turn, in degrees a second, for the turn coordinator
    { const f = rot(S.q, [1, 0, 0]), hd = Math.atan2(f[0], -f[2]) * 180 / Math.PI;
      if (G0.ph != null && dt > 0) G0.trate = (G0.trate || 0) * 0.9 + 0.1 * ((((hd - G0.ph) % 360) + 540) % 360 - 180) / dt; G0.ph = hd; }
    const C = camera(S, dt);
    if (!G0.paused) driftClouds(S, dt || 0);
    // in cloud the picture fades to grey over half a second
    G0.eyeNow = C.eye; const ic = inCloud(C.eye, W); G0.ic = G0.ic == null ? ic : G0.ic + (ic - G0.ic) * Math.min(1, (dt || 0) * 4);
    const WXU = [W.ov + (1 - W.ov) * G0.ic, W.sun * (1 - 0.7 * G0.ic), W.fog / (1 + 40 * G0.ic), W.rain];
    const fov = C.cockpit ? (G0.ck3 ? 1.12 : 1.2) : 1.05 + (C.wide || 0), asp = w / Math.max(1, h), VP = mm(persp(fov, asp, C.cockpit ? (G0.ck3 ? 0.08 : 0.3) : P.quad || C.close ? 0.12 : 1, 15000), look(C.eye, C.at, C.up));
    G0.mark = C.watch ? markAt(S, C, VP, fov) : null; { const q = spotOf(G0.ex); G0.spot = q ? spotAt(q, C, VP, fov, asp) : null; }
    { const k = nextPlace(G0.ex); if (k == null) G0.place = null; else { const p = placeAt(G0.ex, k), d = sub(p, C.eye), side = norm(cross(sub(C.at, C.eye), [0, 1, 0])); G0.place = Object.assign(spotAt({ p, r: 1 }, C, VP, fov), { side: dot(d, side) }); } }
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
    gl.uniformMatrix4fv(un.VP, false, VP); gl.uniform3fv(un.eye, C.eye); gl.uniform3fv(un.sun, SUNd);
    gl.uniform4fv(un.tod, TL.tod); gl.uniform3fv(un.sc, TL.sc); gl.uniform3fv(un.zt, TL.zt); gl.uniform3fv(un.ht, TL.ht); gl.uniform3fv(un.at, TL.at);
    // the landing light, on below 300 m when it is dark enough to need it: from the left wing's root, ahead and a little down
    const lk = TL.tod[3] * (S.p[1] - ground(S.p[0], S.p[2]) < 300 ? 1 : 0);
    gl.uniform4fv(un.ll, [...add(S.p, rot(S.q, [0.4, 0.75, -1.4])), lk * 1.5]); if (P.quad) gl.uniform4fv(un.ll, [...add(S.p, rot(S.q, [0.13, -0.05, 0])), lk * 0.5]); gl.uniform3fv(un.lld, rot(S.q, norm([1, -0.1, 0])));
    gl.uniform4fv(un.fixc, [0, 0, 0, 0]); gl.uniform4fv(un.df, [0, 0, 0, 0]); gl.uniform2f(un.gr, 0, 0); gl.uniform1f(un.pa, 0); gl.uniform1f(un.spec, 0); gl.uniform1f(un.det, R.high && L.det ? 1 : 0); gl.uniform4fv(un.wx, WXU);
    cloudsFor(R, W); gl.uniform4fv(un.cp, [300 + G0.cdr[0], G0.cdr[1], R.cl && W.n ? 0.6 * (TL.sunK || 0) : 0, W.base + W.spread * 0.4]);
    // the balloon's flame lights its cloth, and mist lies in the valley early in the day
    { const f = P.balloon ? glow(S) : 0, q = P.balloon ? add(S.p, [0, 4.6 - P.cg, 0]) : [0, 0, 0]; gl.uniform4fv(un.fl, [...q, f]); gl.uniform3fv(un.mi, P.balloon && G0.wx !== 'mist' ? [{ dawn: 0.0034, morning: 0.0009 }[G0.tod] || 0, LAWN.y - 6, 16] : [0, 0, 1]); }
    // the world
    gl.uniformMatrix4fv(un.Mo, false, ID); gl.uniformMatrix3fv(un.Nm, false, ID3);
    gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 1);
    bind(R, R.world);
    { let at = 0; R.parts.forEach((n, k) => { gl.polygonOffset(1, LAYERS[k]); gl.depthMask(LAYERS[k] > 0); n = k === R.parts.length - 1 ? R.world[1] - at : n; gl.drawArrays(gl.TRIANGLES, at, n); at += n; }); }
    gl.polygonOffset(1, 1);
    drawMeadow(R, S, C.eye, L); seeTrees(R, L.trees, VP, C.eye); drawTrees(R); if (G0.A.lvl === 2 && C.eye[1] < 350 && RWYS.some((r) => Math.hypot(C.eye[0] - r.c[0], C.eye[2] - r.c[1]) < r.len / 2 + 900)) drawGrass(R, S); drawShadows(R, L, SUNd, W, TL); drawDeck(R, W); drawSock(R, S); drawSails(R, S);
    // two trainers parked on the apron, nose to the runway, their propellers still
    if (L.lines) {
      gl.uniform1f(un.spec, 0.35);
      for (const x of [250, 295]) { if (len(sub([x, 1, -80], C.eye)) > 2500) continue; gl.uniformMatrix4fv(un.Mo, false, [0, 0, 1, 0, 0, 1, 0, 0, -1, 0, 0, 0, x, PLANES.trainer.cg, -80, 1]); gl.uniformMatrix3fv(un.Nm, false, [0, 0, 1, 0, 1, 0, -1, 0, 0]);
        bind(R, R.park); gl.drawArrays(gl.TRIANGLES, 0, R.park[1]); }
      // airliners at the terminal's gates, each with its left front door at a bridge
      if (R.gate) { const L0 = RWYS[2], sy = Math.max(SUNd[1], 0.2);
        for (const [pu, e, pv] of [[1030, 1, 254], [1030, -1, 296], [1490, 1, 296], [1490, -1, 254], [1490, -1, 296]]) {
          const f = mul(L0.dir, -e), rt = mul(L0.right, -e), u = pu + e * 39.2, v = pv - e * 4.4, q = add(add(L0.A, mul(L0.dir, u)), add(mul(L0.right, v), [0, P.cg - L0.A[1], 0])); if (len(sub(q, C.eye)) > 5000) continue;
          const M = [f[0], 0, f[2], 0, 0, 1, 0, 0, rt[0], 0, rt[2], 0, ...q, 1], g = 0.15, kx = SUNd[0] / sy, kz = SUNd[2] / sy, sh = 0.32 * (0.25 + 0.75 * W.sun) * (TL.sunK || 0.35);
          bind(R, R.gate);
          gl.uniformMatrix4fv(un.Mo, false, mm([1, 0, 0, 0, -kx, 0, -kz, 0, 0, 0, 1, 0, kx * g, g, kz * g, 1], M)); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); gl.enable(gl.STENCIL_TEST); gl.stencilFunc(gl.EQUAL, 0, 0xff); gl.stencilOp(gl.KEEP, gl.KEEP, gl.INCR);
          gl.uniform4fv(un.fixc, [0.06, 0.11, 0.14, sh]); gl.drawArrays(gl.TRIANGLES, 0, R.gate[1]); gl.disable(gl.STENCIL_TEST); gl.depthMask(true); gl.disable(gl.BLEND); gl.uniform4fv(un.fixc, [0, 0, 0, 0]);
          gl.uniformMatrix4fv(un.Mo, false, M); gl.uniformMatrix3fv(un.Nm, false, [f[0], 0, f[2], 0, 1, 0, rt[0], 0, rt[2]]); gl.drawArrays(gl.TRIANGLES, 0, R.gate[1]); } }
      // the floatplane's twin, tied up at the jetty
      if (P.float) { const { dir: d, right: rt, T: T0 } = LANE, q = [T0[0] + d[0] * JETTY.at[0] + rt[0] * JETTY.at[1], P.cg - 0.02, T0[2] + d[2] * JETTY.at[0] + rt[2] * JETTY.at[1]];
        if (len(sub(q, C.eye)) < 2500) { gl.uniformMatrix4fv(un.Mo, false, [d[0], 0, d[2], 0, 0, 1, 0, 0, rt[0], 0, rt[2], 0, ...q, 1]); gl.uniformMatrix3fv(un.Nm, false, [d[0], 0, d[2], 0, 1, 0, rt[0], 0, rt[2]]); bind(R, R.plane); gl.drawArrays(gl.TRIANGLES, 0, R.plane[1]); } }
      gl.uniform1f(un.spec, 0); gl.uniformMatrix4fv(un.Mo, false, ID); gl.uniformMatrix3fv(un.Nm, false, ID3);
    }
    // the sky after the world, at the far end of the depth range, so only the pixels nothing covers are worked out: each pixel's ray from the camera's forward, right and up directions
    if (R.sky) {
      const z = norm(sub(C.eye, C.at)), x = norm(cross(C.up, z)), y = cross(z, x), tn = Math.tan(fov / 2);
      gl.useProgram(R.sky.p); gl.depthMask(false); gl.disable(gl.POLYGON_OFFSET_FILL);
      for (const k in R.at) gl.disableVertexAttribArray(R.at[k]);
      gl.uniform3fv(R.sky.u.R, mul(x, tn * asp)); gl.uniform3fv(R.sky.u.U, mul(y, tn)); gl.uniform3fv(R.sky.u.F, mul(z, -1)); gl.uniform3fv(R.sky.u.sun, SUNd); gl.uniform4fv(R.sky.u.wx, WXU);
      gl.uniform4fv(R.sky.u.tod, TL.tod); gl.uniform3fv(R.sky.u.sc, TL.sc); gl.uniform3fv(R.sky.u.zt, TL.zt); gl.uniform3fv(R.sky.u.ht, TL.ht);
      gl.bindBuffer(gl.ARRAY_BUFFER, R.sky.b); gl.enableVertexAttribArray(R.sky.a); gl.vertexAttribPointer(R.sky.a, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.disableVertexAttribArray(R.sky.a); gl.useProgram(R.pr); gl.depthMask(true); gl.enable(gl.POLYGON_OFFSET_FILL);
    }
    drawClouds(R, W, TL, WXU, C.eye, VP); drawShimmer(R, S, C.eye, VP);
    const FX = P.float ? splash(S, G0.paused ? 0 : dt || 0) : P.rotor ? dust(S, G0.paused ? 0 : dt || 0) : null; if (P.float) drawWake(R, S, VP, TL, FX);
    // the plane's shadow: the plane itself, squashed flat onto the ground along the sun's rays, its moving surfaces
    // too; the stencil lets each pixel darken once, where the wings overlap the body. It fades as the plane climbs.
    const Mx = model(S), gy = land(S.p[0], S.p[2]), ht = S.p[1] - gy;
    gl.uniform4fv(un.df, [-S.el * P.move[0], S.ai * P.move[1], S.ru * P.move[2], S.fl * P.move[3]]); gl.uniform2f(un.gr, P.gear ? 1.5 * (1 - S.gear) : 0, 0.85 * (S.spoil || 0)); gl.uniform1f(un.pa, S.prop); gl.uniform1f(un.pb, C.cockpit && (P.rotor || S.thr > 0.2) ? 1 : 0);
    if (P.quad) gl.uniform4fv(un.df, [-Math.asin(clamp(rot(S.q, [1, 0, 0])[1], -1, 1)), 0, 0, 0]); // (its camera stays level)
    if (ht < 200 && !C.cockpit) {
      // a low sun is held at 12° here, so the shadow does not stretch away to nothing
      const sy = Math.max(SUNd[1], 0.2), g = gy + (P.quad ? 0.012 : 0.15), kx = SUNd[0] / sy, kz = SUNd[2] / sy;
      gl.uniformMatrix4fv(un.Mo, false, mm([1, 0, 0, 0, -kx, 0, -kz, 0, 0, 0, 1, 0, kx * g, g, kz * g, 1], Mx.M));
      gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
      gl.enable(gl.STENCIL_TEST); gl.stencilFunc(gl.EQUAL, 0, 0xff); gl.stencilOp(gl.KEEP, gl.KEEP, gl.INCR);
      gl.uniform4fv(un.fixc, [0.06, 0.11, 0.14, 0.32 * (1 - ht / 200) * (0.25 + 0.75 * W.sun) * (TL.sunK || 0.35)]); bind(R, R.plane); gl.drawArrays(gl.TRIANGLES, 0, R.plane[1]);
      gl.disable(gl.STENCIL_TEST); gl.depthMask(true); gl.disable(gl.BLEND); gl.uniform4fv(un.fixc, [0, 0, 0, 0]);
    }
    // the plane, its moving surfaces, and its edge lines
    if (C.cockpit) { if (G0.ck3) drawCockpit(R, S, Mx, VP, TL); gl.disable(gl.POLYGON_OFFSET_FILL); if (FX) drawSpray(R, S, C.eye, VP, TL, FX); drawLamps(R, S, VP, C.eye, WXU[2], TL.tod[3], false); drawPapi(R, S, VP, C.eye, WXU[2]); drawRain(R, S, C.eye, W, G0.A.lvl, dt); finish(R, w, h); panel(true, R); return; }
    gl.uniformMatrix4fv(un.Mo, false, Mx.M); gl.uniformMatrix3fv(un.Nm, false, Mx.N); gl.uniform1f(un.spec, 0.35);
    if (!C.lens) { bind(R, R.plane); gl.drawArrays(gl.TRIANGLES, 0, R.plane[1]); }
    if (R.crew && !C.close) { bind(R, R.crew); gl.drawArrays(gl.TRIANGLES, 0, R.crew[1]); }
    if (R.para) { gl.uniformMatrix4fv(un.Mo, false, mm(Mx.M, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, -1.5 * smooth(S.open || 0), 0, 1])); bind(R, R.para); gl.drawArrays(gl.TRIANGLES, 0, R.para[1]); }
    gl.uniform1f(un.spec, 0); gl.disable(gl.POLYGON_OFFSET_FILL);
    // at higher power the blades blur into a faint disc
    if (R.disc[1] && !C.lens && (P.rotor ? S.rr > 0.25 : S.thr > 0.15)) {
      gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
      gl.uniform4fv(un.fixc, [0.3, 0.32, 0.35, P.rotor ? 0.13 * S.rr : 0.06 + 0.12 * S.thr]); bind(R, R.disc); gl.drawArrays(gl.TRIANGLES, 0, R.disc[1]);
      gl.depthMask(true); gl.disable(gl.BLEND); gl.uniform4fv(un.fixc, [0, 0, 0, 0]);
    }
    if (R.lines[1] && L.lines) { gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.uniform4fv(un.fixc, [0.043, 0.133, 0.2, 0.35]); bind(R, R.lines); gl.drawArrays(gl.LINES, 0, R.lines[1]); gl.disable(gl.BLEND); gl.uniform4fv(un.fixc, [0, 0, 0, 0]); }
    if (P.balloon) { drawFlame(R, S, C, VP); if (G0.cam === 2 && !G0.look) drawDrift(R, S, C.eye, VP); }
    if (FX) drawSpray(R, S, C.eye, VP, TL, FX); drawLamps(R, S, VP, C.eye, WXU[2], TL.tod[3], !C.lens && !P.balloon); drawPapi(R, S, VP, C.eye, WXU[2]);
    drawRain(R, S, C.eye, W, G0.A.lvl, dt);
    finish(R, w, h); panel(false, R);
  }
  // the instruments, written on a 2D canvas over the 3D one: a strip along the bottom (along the top when the touch
  // controls are showing), the "what is happening" line, and the warnings
  const rr = (c, x, y, w, h, r) => { c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, r); else c.rect(x, y, w, h); };
  // ---------------- the map, top right in full screen: north up, the plane in the middle, 4 km to the edge, a ring at
  // 2 km; the runway, the hangar and the edge of the hills; and when the runway is off the map, an arrow to it
  const mapOn = () => !!(fsEl() && G0.cv && fsEl() === G0.cv.parentElement);
  // on a touch screen it is smaller, to stay clear of the throttle and the buttons below it
  // the map's corner: bottom left, just above the instruments (on a touch screen, where the instruments are at the
  // top, in the bottom left corner itself)
  // the map keeps clear of the icon buttons above it on the left (qb: the bottom of the last one, in CSS pixels): under
  // them where there is room, else beside them
  const mapBox = (W, H, top, SH, qb) => { const bot = H - (top ? 0 : SH) - 10, sz = Math.max(80, Math.min(top ? 100 : W < 620 ? 120 : 160, H - (top ? 0 : SH) - 140)), under = !qb || bot - qb - 10 >= sz;
    return { sz, x: under ? 10 : 66, y: bot - sz }; };
  const qmBottom = () => { const q = G0.el && G0.el.qm, b = q && q.querySelectorAll(':scope > div > button'); if (!b || !b.length) return 0; const l = b[b.length - 1]; return l.offsetTop + l.offsetHeight + (q.offsetTop || 0); };
  function drawMap(c, W, x0, y0, sz, S, r, L, FONT) {
    const cx = x0 + sz / 2, cy = y0 + sz / 2, R0 = sz / 2 - 4, k = R0 / (P.map || 4000), mp = (x, z) => [cx + (x - S.p[0]) * k, cy + (z - S.p[2]) * k];
    c.save(); rr(c, x0, y0, sz, sz, 12); c.fillStyle = 'rgba(8,20,30,.78)'; c.fill(); c.clip();
    const hc = mp(300, 0); c.strokeStyle = 'rgba(169,190,142,.55)'; c.lineWidth = 1.5; c.setLineDash([5, 5]); c.beginPath(); c.arc(hc[0], hc[1], HILLS * k, 0, 2 * Math.PI); c.stroke();
    c.strokeStyle = 'rgba(255,255,255,.2)'; c.lineWidth = 1; c.setLineDash([3, 4]); c.beginPath(); c.arc(cx, cy, (P.map || 4000) / 2 * k, 0, 2 * Math.PI); c.stroke(); c.setLineDash([]);
    // the lake and the river, the roads, the village
    { const SC = scenery(), line = (P, col, w) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); P.forEach(([x, z], i) => { const q = mp(x, z); if (i) c.lineTo(q[0], q[1]); else c.moveTo(q[0], q[1]); }); c.stroke(); };
      c.lineJoin = 'round'; line(SC.river, 'rgba(110,160,190,.9)', 2); for (const P of SC.roads) line(P, 'rgba(200,196,186,.55)', 1.2);
      const lc = mp(LAKE.c[0], LAKE.c[1]); c.fillStyle = 'rgba(110,160,190,.9)'; c.beginPath(); c.arc(lc[0], lc[1], Math.max(3, LAKE.r * k), 0, 2 * Math.PI); c.fill();
      c.fillStyle = 'rgba(233,226,211,.8)'; for (const H of SC.houses) { const q = mp(H.x, H.z); c.fillRect(q[0] - 1, q[1] - 1, 2, 2); } }
    c.strokeStyle = '#E9E2D3'; c.lineCap = 'butt'; c.lineWidth = Math.max(3, 30 * k);
    for (const RW of RWYS) { const a = mp(RW.A[0], RW.A[2]), b = mp(RW.B[0], RW.B[2]); c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); }
    if (P.quad) { // the pond, the barn, the power line, the mat, and the edge the drone keeps inside
      const M = MEADOW, dot = (q, r, col) => { const a = mp(q[0], q[1]); c.fillStyle = col; c.beginPath(); c.arc(a[0], a[1], r, 0, 7); c.fill(); };
      const f = mp(...M.pilot); c.strokeStyle = '#F2C14A'; c.lineWidth = 2; c.setLineDash([7, 4]); c.beginPath(); c.arc(f[0], f[1], P.fence.r * k, 0, 7); c.stroke(); c.setLineDash([]);
      dot(M.pond.c, Math.max(2.5, M.pond.r * k), 'rgba(110,160,190,.95)'); { const b = mp(...M.barn.c); c.fillStyle = '#C4705A'; c.fillRect(b[0] - 2.5, b[1] - 3, 5, 6); }
      c.strokeStyle = 'rgba(233,226,211,.8)'; c.lineWidth = 1; c.beginPath(); M.masts.forEach((q, i) => { const a = mp(...q); if (i) c.lineTo(...a); else c.moveTo(...a); }); c.stroke(); for (const q of M.masts) dot(q, 1.8, '#E9E2D3');
      { const a = mp(...M.c); c.strokeStyle = '#FFFFFF'; c.lineWidth = 1.5; c.beginPath(); c.arc(a[0], a[1], 5, 0, 7); c.stroke(); } const q = spotOf(G0.ex); if (q) dot([q.p[0], q.p[2]], 4, '#F29BEA'); }
    if (P.balloon) { // the field it lifted off from, the ring to find, and the way the wind takes it at this height in the next three minutes
      const dot = (q, R, col) => { c.fillStyle = col; c.beginPath(); c.arc(q[0], q[1], R, 0, 7); c.fill(); }, a = mp(...P.at), R = spotOf(G0.ex); c.strokeStyle = '#FFFFFF'; c.lineWidth = 1.5; c.beginPath(); c.arc(a[0], a[1], 4.5, 0, 7); c.stroke();
      if (R) dot(mp(R.p[0], R.p[2]), 4.5, '#F29BEA'); const w = windAt(S, S.p[1] - grass(S.p[0], S.p[2]) + 10); for (let i = 1; i <= 9; i++) dot(mp(S.p[0] + w[0] * i * 20, S.p[2] + w[2] * i * 20), 1.5, 'rgba(255,255,255,' + (1 - i * 0.08) + ')'); }
    if (P.rotor) for (const A of PADS) { const q = mp(A.c[0], A.c[1]); c.strokeStyle = '#F5A04A'; c.lineWidth = 1.5; c.beginPath(); c.arc(q[0], q[1], 5.5, 0, 2 * Math.PI); c.stroke(); c.fillStyle = '#F5A04A'; c.font = '700 8px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('H', q[0], q[1] + 0.5); }
    // a trip's places: found ones green, the next one filled, the others as rings
    if (G0.ex && G0.ex.found) { const X = G0.ex, nx = nextPlace(X); X.def.trip.forEach((q, k) => { if (q.land) return; const a = mp(...q.p), ok = X.found.includes(k); c.beginPath(); c.arc(a[0], a[1], k === nx ? 5 : 4, 0, 7); c.lineWidth = 1.5; if (ok || k === nx) { c.fillStyle = ok ? '#5BD27C' : '#FFB547'; c.fill(); c.strokeStyle = 'rgba(8,20,30,.8)'; } else c.strokeStyle = '#FFB547'; c.stroke(); }); }
    const hg = mp(140, -140); c.fillStyle = '#A9B8C3'; c.fillRect(hg[0], hg[1], Math.max(2, 100 * k), Math.max(2, 40 * k));
    c.fillStyle = '#A9B8C3'; c.font = '700 11px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'alphabetic'; c.fillText('N', cx, y0 + 14);
    // each runway's middle: off the map, an arrow on the edge points to it, with its number; the nearest counts below
    let d = 1e9, near = RWYS[0]; const put = []; // (a number that would land on another is left out)
    if (!P.quad && !P.balloon) for (const RW of RWYS) {
      const dx = RW.c[0] - S.p[0], dz = RW.c[1] - S.p[2], dd = Math.hypot(dx, dz); if (dd < d && (!P.home || RW.big)) { d = dd; near = RW; }
      if (dd * k > R0 - 10) { const an = Math.atan2(dz, dx), ax = cx + Math.cos(an) * (R0 - 10), ay = cy + Math.sin(an) * (R0 - 10);
        c.save(); c.translate(ax, ay); c.rotate(an); c.fillStyle = '#E9E2D3'; c.beginPath(); c.moveTo(7, 0); c.lineTo(-5, -5); c.lineTo(-5, 5); c.closePath(); c.fill(); c.restore();
        c.fillStyle = '#E9E2D3'; c.font = '600 9px ' + FONT; c.textAlign = 'center'; const lx = ax - Math.cos(an) * 16, ly = ay - Math.sin(an) * 12 + 3; if (!put.some((q) => Math.abs(q[0] - lx) < 30 && Math.abs(q[1] - ly) < 11)) { put.push([lx, ly]); c.fillText(RW.ids.join('/'), lx, ly); } }
    }
    c.save(); c.translate(cx, cy); c.rotate(P.balloon ? 0 : r.hdg * Math.PI / 180); c.fillStyle = '#F5A04A'; c.strokeStyle = '#0B2233'; c.lineWidth = 1.5;
    c.beginPath(); if (P.balloon) c.arc(0, 0, 6, 0, 7); else { c.moveTo(0, -9); c.lineTo(6, 7); c.lineTo(0, 3.5); c.lineTo(-6, 7); } c.closePath(); c.fill(); c.stroke(); c.restore();
    c.fillStyle = '#F3F0E8'; c.font = '600 11px ' + FONT; c.textBaseline = 'alphabetic';
    c.textAlign = 'center'; if (P.float) d = Math.hypot(LAKE.c[0] - S.p[0], LAKE.c[1] - S.p[2]);
    if (P.quad) { const s = L.away + ' ' + Math.round(fromPilot(S).d) + ' m', w = Math.min(sz - 8, c.measureText(s).width + 12); c.fillStyle = 'rgba(8,20,30,.85)'; rr(c, cx - w / 2, y0 + sz - 18, w, 16, 5); c.fill(); c.fillStyle = '#FFFFFF'; }
    if (P.quad) c.fillText(L.away + ' ' + Math.round(fromPilot(S).d) + ' m', cx, y0 + sz - 8, sz - 12); else if (P.balloon) c.fillText(L.away + ' ' + (Math.hypot(S.p[0] - P.at[0], S.p[2] - P.at[1]) / 1000).toFixed(1).replace('.', L.dec) + ' km', cx, y0 + sz - 8, sz - 12); else c.fillText((P.float ? L.lake : L.rwy + ' ' + near.ids.join('/')) + ' ' + (d / 1000).toFixed(1).replace('.', L.dec) + ' km', cx, y0 + sz - 8, sz - 12);
    c.restore();
  }
  function wrap(c, text, maxW) {
    const out = []; let line = '';
    for (const word of text.split(' ')) { const tst = line ? line + ' ' + word : word; if (line && c.measureText(tst).width > maxW) { out.push(line); line = word; } else line = tst; }
    if (line) out.push(line); return out;
  }
  // the cross in the box's corner, which leaves the exercise: a real button, kept where the box is drawn
  function freeAt(x, y) {
    const b = G0.el && G0.el.free; if (!b) return; const set = (k, v) => { if (b.style[k] !== v) b.style[k] = v; };
    set('display', x == null ? 'none' : 'flex'); if (x != null) { set('left', Math.round(x) + 'px'); set('top', Math.round(y) + 'px'); }
  }
  function showAt(x, y) {
    const b = G0.el && G0.el.show; if (!b) return; const set = (k, v) => { if (b.style[k] !== v) b.style[k] = v; };
    set('display', x == null ? 'none' : 'inline-flex'); if (x != null) { set('left', Math.round(x) + 'px'); set('top', Math.round(y) + 'px'); }
  }
  // while the autopilot shows an exercise: the stick, the rudder and the brakes as its hands move them. The stick moves
  // as the user's own would (up for nose up, or the other way in pilot style).
  const DEMO_W = 100, DEMO_H = 132;
  function drawHands(c, x, y, L, FONT) {
    if (P.balloon) return; // (the Burn and Vent buttons light up instead)
    const C = G0.ctl, sg = P.rotor || P.quad || G0.invert ? -1 : 1, R = 36, cx = x + DEMO_W / 2, cy = y + 46, ry = y + 106;
    c.fillStyle = 'rgba(8,20,30,.84)'; rr(c, x, y, DEMO_W, DEMO_H, 12); c.fill();
    c.strokeStyle = 'rgba(255,253,248,.55)'; c.lineWidth = 1.5; rr(c, cx - R, cy - R, 2 * R, 2 * R, 10); c.stroke();
    c.strokeStyle = 'rgba(255,253,248,.28)'; c.lineWidth = 1; c.beginPath(); c.moveTo(cx - R, cy); c.lineTo(cx + R, cy); c.moveTo(cx, cy - R); c.lineTo(cx, cy + R); c.stroke();
    const kx = cx + clamp(C.roll, -1, 1) * (R - 9), ky = cy - clamp(C.pitch, -1, 1) * sg * (R - 9);
    c.strokeStyle = '#F5A04A'; c.lineWidth = 4; c.lineCap = 'round'; c.beginPath(); c.moveTo(cx, cy); c.lineTo(kx, ky); c.stroke(); c.lineCap = 'butt';
    c.fillStyle = '#F5A04A'; c.strokeStyle = '#FFFDF8'; c.lineWidth = 2; c.beginPath(); c.arc(kx, ky, 9, 0, 2 * Math.PI); c.fill(); c.stroke();
    c.fillStyle = 'rgba(255,255,255,.2)'; rr(c, cx - R, ry - 12, 2 * R, 8, 4); c.fill();
    c.fillStyle = '#F5A04A'; c.strokeStyle = '#FFFDF8'; rr(c, cx + clamp(C.yaw, -1, 1) * (R - 7) - 7, ry - 15, 14, 14, 5); c.fill(); c.stroke();
    c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '700 11px ' + FONT; c.fillStyle = C.brake ? '#F5C38A' : '#C9D3DA'; c.fillText(C.brake ? L.brakes : L.rudder, cx, y + DEMO_H - 14, DEMO_W - 10);
  }
  // ---------------- the flight display, set out as in a modern cockpit: a sliding speed scale on the left, the horizon
  // with the bank marks above it and the compass below, a sliding height scale on the right with the climb rate beside
  // it. Next to it, where there is room, the power, the flaps and wheels, the angle of attack and the wind.
  const hudH = (W, H) => H < 420 ? 86 : W < 620 ? 128 : 122;
  const FD = { bg: 'rgba(8,20,30,.86)', tape: 'rgba(30,45,57,.95)', line: 'rgba(255,255,255,.16)', wh: '#F6F4EE', dim: '#A9B8C3', am: '#FFB547', gr: '#5BD27C', cy: '#7FD6F2', red: '#F0533C' };
  function flightDisplay(c, W, H, sy, SH, S, r, L, FONT) {
    G0.hudL = 0; // where the display and its gauges begin on the left: the map goes beside them if it fits
    const top = G0.touch, nar = W < 620, low = SH < 100, row = nar && !low ? 26 : 0, D = Math.PI / 180, kt = r.kt, ft = r.h * 3.281;
    const txt = (s, x, y, sz, col = FD.wh, al = 'center', wt = 700, wd) => { c.fillStyle = col; c.font = wt + ' ' + sz + 'px ' + FONT; c.textAlign = al; c.textBaseline = 'middle'; c.fillText(s, x, y, wd); };
    const seg = (x0, y0, x1, y1, col, w) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); };
    const box = (x, y, w, h, q) => { rr(c, x, y, w, h, q); c.fillStyle = FD.bg; c.fill(); c.strokeStyle = FD.line; c.lineWidth = 1; c.stroke(); };
    const clip = (x, y, w, h, f) => { c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); f(); c.restore(); };
    const signed = (v, n) => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(n || 0).replace('.', L.dec), three = (v) => String(Math.round(v) % 360).padStart(3, '0') + '°';
    // the panel: on a phone the whole width, elsewhere a rounded one in the middle
    const full = nar || top, pw = nar ? W : low ? 340 : 390, px = nar ? 0 : Math.round((W - pw) / 2), py = full ? sy : sy + 2, ph = SH - row - (full ? 0 : 12);
    if (full) { c.fillStyle = FD.bg; c.fillRect(0, sy, W, SH); seg(0, top ? sy + SH - 0.5 : sy + 0.5, W, top ? sy + SH - 0.5 : sy + 0.5, FD.line, 1); } else box(px, py, pw, ph, 12);
    const m = 5, x0 = px + m, y0 = py + m, h = ph - 2 * m, ws = nar ? 58 : 66, wa = nar ? 62 : 70, wv = nar ? 42 : 48, g = 4, wc = pw - 2 * m - ws - wa - wv - 3 * g, hd = low ? 12 : 14, ty = y0 + hd, th = h - 2 * hd, my = ty + th / 2;
    c.save(); rr(c, x0, y0, pw - 2 * m, h, 8); c.clip();
    // one sliding scale: marks each `st`, numbers each `big`, `k` pixels a unit; and the number itself in a box
    const tape = (x, w, v, st, big, k, right, bands) => { c.fillStyle = FD.tape; c.fillRect(x, ty, w, th);
      const Y = (q) => my - (q - v) * k, e = right ? x : x + w, sg = right ? 1 : -1;
      clip(x, ty, w, th, () => { if (bands) for (const [a, b, col] of bands) { c.fillStyle = col; const yb = Y(b); c.fillRect(right ? x : x + w - 4, yb, 4, Y(a) - yb); }
        for (let q = Math.max(0, Math.ceil((v - th / 2 / k) / st) * st); q <= v + th / 2 / k + st; q += st) { const B = q % big === 0; seg(e + sg * 4, Y(q), e + sg * (B ? 11 : 8), Y(q), FD.wh, 1.3); if (B && Math.abs(Y(q) - my) > 15 && Math.abs(Y(q) - my) < th / 2 - 6) txt(String(q), e + sg * 14, Y(q), 11, '#DDE4E8', right ? 'left' : 'right', 600); } }); };
    const readout = (x, w, v, unit) => { rr(c, x, my - 11, w, 22, 4); c.fillStyle = '#05090D'; c.fill(); c.strokeStyle = FD.am; c.lineWidth = 1.5; c.stroke();
      c.font = '500 9px ' + FONT; const u = c.measureText(unit).width; txt(unit, x + w - 4, my + 2, 9, FD.dim, 'right', 500); txt(v, x + w - 7 - u, my + 0.5, 16, FD.wh, 'right', 700, w - 11 - u); };
    const head = (x, w, a, b) => { txt(a, x + w / 2, y0 + hd / 2, 10, FD.dim, 'center', 600, w - 4); txt(b, x + w / 2, y0 + h - hd / 2, 10, '#DDE4E8', 'center', 600, w - 4); };
    if (P.balloon) { balloonDisplay({ c, W, S, r, L, FONT, txt, seg, box, clip, tape, readout, head, signed, three, top, nar, low, row, pw, px, py, ph, x0, y0, h, ws, wa, wv, wc, g, hd, ty, th, my, sy }); return; }
    // the speed: red below the stall, amber close to it, green for normal flight, yellow for smooth air only; the drone's in km/h over the ground
    if (P.quad) { const v = r.gs * 1.852; tape(x0, ws, v, 5, 10, 1.6, false, [[0, P.go.V * 3.6 + 1, FD.gr], [P.go.V * 3.6 + 1, 999, '#F2DB4A']]); readout(x0 + 1, ws - 6, String(Math.round(v)), L.kmh); head(x0, ws, L.speed, (v / 3.6).toFixed(1).replace('.', L.dec) + ' m/s'); }
    else { const big = P.id === 'airliner', lim = big ? [320, 350] : P.soar ? [97, 140] : [(P.arcs || [0, 0, 0, 110])[3], 150], vs = vstall(Math.round(S.fl), S.p[1]) / KT;
      tape(x0, ws, kt, big ? 10 : 5, big ? 20 : 10, big ? 1.1 : 1.8, false, P.rotor ? [[0, 140, FD.gr], [140, 165, '#F2DB4A'], [165, 999, FD.red]] : [[0, vs, FD.red], [vs, vs * 1.12, FD.am], [vs * 1.12, lim[0], FD.gr], [lim[0], lim[1], '#F2DB4A'], [lim[1], 999, FD.red]]);
      readout(x0 + 1, ws - 6, String(Math.round(kt)), 'kt'); head(x0, ws, L.speed, Math.round(r.kmh) + ' ' + L.kmh); }
    // the horizon, the marks for the bank above it, and the compass strip below
    const cx0 = x0 + ws + g, hh = low ? 15 : 19, ah = h - hh - 2, ax = cx0 + wc / 2, ay = y0 + ah / 2 + (low ? 3 : 5), k = ah / 34;
    clip(cx0, y0, wc, ah, () => {
      c.save(); c.translate(ax, ay); c.rotate(-r.bank); const o = clamp(r.pitch / D, -45, 45) * k, B = 420;
      const s1 = c.createLinearGradient(0, o - 80, 0, o); s1.addColorStop(0, '#2C6FB4'); s1.addColorStop(1, '#6FB4E4'); c.fillStyle = s1; c.fillRect(-B, o - B, 2 * B, B);
      const s2 = c.createLinearGradient(0, o, 0, o + 80); s2.addColorStop(0, '#9A6B3E'); s2.addColorStop(1, '#5E3D22'); c.fillStyle = s2; c.fillRect(-B, o, 2 * B, B); seg(-B, o, B, o, '#FFFFFF', 1.8);
      for (let d = -40; d <= 40; d += 5) { const y = o - d * k; if (!d || Math.abs(y) > ah / 2 - 9) continue; const q = d % 10 ? 9 : 20; seg(-q, y, q, y, 'rgba(255,255,255,.92)', 1.4); if (d % 10 === 0 && !low && Math.abs(y) < ah / 2 - 24) { txt(String(Math.abs(d)), -q - 9, y, 9); txt(String(Math.abs(d)), q + 9, y, 9); } }
      c.restore();
      const R = ah / 2 + (low ? 0 : 1);
      for (const d of [-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60]) { const a = d * D, q = d % 30 ? 4 : 7; seg(ax + Math.sin(a) * R, ay - Math.cos(a) * R, ax + Math.sin(a) * (R - q), ay - Math.cos(a) * (R - q), '#FFFFFF', d % 30 ? 1.2 : 1.8); }
      c.save(); c.translate(ax, ay); c.rotate(-clamp(r.bank, -1.2, 1.2)); c.fillStyle = FD.am; c.beginPath(); c.moveTo(0, -R + 8); c.lineTo(-5, -R + 16); c.lineTo(5, -R + 16); c.closePath(); c.fill(); c.restore();
      // our own aircraft, which stays put
      for (const [col, w] of [['#0A0F13', 5.5], [FD.am, 3]]) { c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.beginPath(); for (const q of [-1, 1]) { c.moveTo(ax + q * 42, ay); c.lineTo(ax + q * 19, ay); c.lineTo(ax + q * 15, ay + 6); } c.moveTo(ax, ay); c.lineTo(ax, ay + 0.1); c.stroke(); } c.lineCap = 'butt';
      // the helicopter, slow and near the ground: a line from the middle towards where it slides, longer when faster
      if (P.rotor && !r.ground && r.gs < 25 && r.h < 150) { const q = r.trk * D - r.hdg * D, n = Math.min(R - 6, r.gs * 4.5), x = ax + Math.sin(q) * n, y = ay - Math.cos(q) * n;
        for (const [col, w] of [['#0A0F13', 6], [FD.gr, 3]]) { if (r.gs > 0.4) seg(ax, ay, x, y, col, w); c.fillStyle = col; c.beginPath(); c.arc(x, y, w === 6 ? 5.5 : 4, 0, 7); c.fill(); } }
      if (G0.demo) { c.fillStyle = 'rgba(5,9,13,.75)'; rr(c, cx0 + 5, y0 + 5, 26, 15, 4); c.fill(); txt('AP', cx0 + 18, y0 + 13, 10, FD.gr); }
    });
    { const yh = y0 + h - hh, q = 2.4; c.fillStyle = FD.tape; c.fillRect(cx0, yh, wc, hh);
      clip(cx0, yh, wc, hh, () => { for (let d = Math.ceil((r.hdg - wc / 2 / q) / 10) * 10; d <= r.hdg + wc / 2 / q; d += 10) { const x = ax + (d - r.hdg) * q, a = ((d % 360) + 360) % 360; seg(x, yh, x, yh + (d % 30 ? 4 : 6), FD.wh, 1.2); if (d % 30 === 0 && Math.abs(x - ax) > 29 && Math.abs(x - ax) < wc / 2 - 5) txt({ 0: 'N', 90: 'E', 180: 'S', 270: 'W' }[a] || String(a / 10), x, yh + hh / 2 + 2.5, 10, a % 90 ? '#DDE4E8' : FD.am); } });
      // where the exercise's landing pad is: a mark on the compass, at its edge when the pad is further round
      const kP = nextPlace(G0.ex), Q0 = kP == null ? spotOf(G0.ex) : { p: placeAt(G0.ex, kP) }; if (Q0 || G0.ex && G0.ex.def.to && !G0.ex.done) { const x = ax + clamp((Q0 ? adiff(Math.atan2(Q0.p[0] - S.p[0], S.p[2] - Q0.p[2]) * 180 / Math.PI, r.hdg) : padWay(S, G0.ex.def.to).turn) * q, 6 - wc / 2, wc / 2 - 6); c.fillStyle = '#F29BEA'; c.beginPath(); c.moveTo(x, yh - 1); c.lineTo(x - 6, yh - 10); c.lineTo(x + 6, yh - 10); c.closePath(); c.fill(); }
      rr(c, ax - 21, yh + 0.5, 42, hh - 1, 4); c.fillStyle = '#05090D'; c.fill(); c.strokeStyle = FD.am; c.lineWidth = 1.2; c.stroke(); txt(three(r.hdg), ax + 1, yh + hh / 2 + 0.5, low ? 11 : 13); }
    // the height, and the climb or descent
    { const x = cx0 + wc + g, big = P.id === 'airliner'; if (P.quad) { const m = Math.max(0, r.h - P.cg), F = P.fence.h; tape(x, wa, m, 5, 10, 1.9, true, [[0, F - 10, FD.gr], [F - 10, F, FD.am], [F, 999, FD.red]]); readout(x + 5, wa - 6, m < 10 ? m.toFixed(1).replace('.', L.dec) : String(Math.round(m)), 'm'); head(x, wa, L.height, '≤ ' + F + ' m'); }
      else { tape(x, wa, ft, big ? 100 : 50, big ? 200 : 100, big ? 0.1 : 0.19, true); readout(x + 5, wa - 6, String(Math.round(ft)), 'ft'); head(x, wa, L.height, Math.round(r.h) + ' m'); }
      const xv = x + wa + g, so = P.soar || P.quad, v = P.quad ? r.vs : so ? S.vario || 0 : r.vs * 196.85, lim = so ? 5 : big ? 2500 : 1200, R = th / 2 - 7, y = my - clamp(v / lim, -1, 1) * R, col = v < 0 ? FD.cy : FD.gr;
      c.fillStyle = FD.tape; c.fillRect(xv, ty, wv, th); for (const q of [-1, -0.5, 0, 0.5, 1]) seg(xv + 5, my - q * R, xv + (q % 1 ? 10 : 13), my - q * R, FD.wh, 1.2);
      c.fillStyle = col; c.fillRect(xv + 16, Math.min(y, my), 7, Math.max(1.5, Math.abs(y - my))); c.beginPath(); c.moveTo(xv + 25, y); c.lineTo(xv + 34, y - 5); c.lineTo(xv + 34, y + 5); c.closePath(); c.fill();
      txt(so ? 'm/s' : 'ft/min', xv + wv / 2, y0 + hd / 2, 10, FD.dim, 'center', 600, wv - 2); txt(so ? signed(Math.abs(v) < 0.05 ? 0 : v, 1) : signed(Math.round(v / 10) * 10), xv + wv / 2, y0 + h - hd / 2, 12, FD.wh, 'center', 700, wv - 2); }
    c.restore();
    // ---- the angle of attack: green, amber near the stall, red at it
    const wk = P.quad ? 1.852 : 1, al = r.al / D, sd = coef(0, S.fl).as / D, windTo = S.wind && (S.wind.from + 180 - r.hdg) * D, windKt = S.wind && Math.round(S.wind.kt * wk) + (S.wind.gust ? '–' + Math.round((S.wind.kt + S.wind.gust) * wk) : '') + ' ' + (P.quad ? L.kmh : 'kt');
    const batt = P.quad ? clamp(S.batt, 0, 1) : 0, BZ = P.quad && [[0, P.low.home, FD.red], [P.low.home, P.low.warn, FD.am], [P.low.warn, 1, FD.gr]], bcol = !P.quad ? '' : batt < P.low.home ? FD.red : batt < P.low.warn ? FD.am : FD.wh, away = P.quad ? Math.round(fromPilot(S).d) + ' m' : '';
    const arrow = (x, y, R, a) => { c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = FD.cy; c.beginPath(); c.moveTo(0, -R); c.lineTo(R * 0.6, R * 0.15); c.lineTo(R * 0.2, R * 0.05); c.lineTo(R * 0.2, R); c.lineTo(-R * 0.2, R); c.lineTo(-R * 0.2, R * 0.05); c.lineTo(-R * 0.6, R * 0.15); c.closePath(); c.fill(); c.restore(); };
    if (row) { // on a phone held upright: a line under the display
      const y = sy + ph + row / 2 - 2, bx = 104, bw = Math.min(88, W * 0.24), X = (v) => bx + clamp((v + 5) / 25, 0, 1) * bw;
      if (P.quad) { // the battery, and how far it is from the pilot
        txt(L.batt, 8, y, 11, FD.dim, 'left', 600, 90); for (const [a, b, col] of BZ) { c.globalAlpha = a < batt ? 1 : 0.3; c.fillStyle = col; c.fillRect(bx + a * bw, y - 3, (b - a) * bw, 6); } c.globalAlpha = 1;
        c.fillStyle = '#FFFFFF'; rr(c, bx + batt * bw - 2, y - 7, 4, 14, 2); c.fill(); txt(Math.round(batt * 100) + ' %', bx + bw + 7, y, 12, bcol, 'left');
        txt(away, W - 8, y, 12, FD.wh, 'right'); c.font = '700 12px ' + FONT; const w = c.measureText(away).width; txt(L.away, W - 13 - w, y, 11, FD.dim, 'right', 600, Math.max(40, W - w - 60 - bx - bw)); return; }
      if (P.rotor) { const Z = (v) => bx + clamp(v / 1.1, 0, 1) * bw; txt(L.pow, 8, y, 11, FD.dim, 'left', 600, 90); for (const [a, b, col] of [[0, 0.85, FD.gr], [0.85, 0.98, FD.am], [0.98, 1.1, FD.red]]) { c.fillStyle = col; c.fillRect(Z(a), y - 3, Z(b) - Z(a), 6); }
        c.fillStyle = '#FFFFFF'; rr(c, Z(S.pw) - 2, y - 7, 4, 14, 2); c.fill(); txt(Math.round(S.pw * 100) + ' %', bx + bw + 7, y, 12, FD.wh, 'left'); }
      else { txt(L.aoa, 8, y, 11, FD.dim, 'left', 600, 90); for (const [a, b, col] of [[-5, sd - 5, FD.gr], [sd - 5, sd - 2, FD.am], [sd - 2, 20, FD.red]]) { c.fillStyle = col; c.fillRect(X(a), y - 3, X(b) - X(a), 6); }
      c.fillStyle = '#FFFFFF'; rr(c, X(al) - 2, y - 7, 4, 14, 2); c.fill(); txt(Math.round(al) + '°', bx + bw + 7, y, 12, FD.wh, 'left'); }
      const x1 = W - 8; if (S.wind) { arrow(x1 - 6, y, 8, windTo); txt(windKt, x1 - 19, y, 12, FD.wh, 'right'); c.font = '700 12px ' + FONT; const w = c.measureText(windKt).width; txt(L.wind, x1 - 24 - w, y, 11, FD.dim, 'right', 600, 44); }
      else { const s = Math.round(r.gs) + ' kt'; txt(s, x1, y, 12, FD.wh, 'right'); c.font = '700 12px ' + FONT; const w = c.measureText(s).width; txt(L.gs, x1 - w - 5, y, 11, FD.dim, 'right', 600, Math.max(40, x1 - w - 12 - bx - bw - 34)); }
      return;
    }
    if (nar) return;
    // ---- the small gauges at both sides of the display, as many as fit
    const bh = ph, cap = (x, w, s) => txt(s, x + w / 2, py + (low ? 11 : 14), 11, FD.dim, 'center', 600, w - 12);
    const dial = (x, w, name, f, val, zones, col) => { const R = low ? 24 : 32, cx = x + w / 2, cy = py + bh - (low ? 24 : 32), A = (q) => Math.PI * (1 + clamp(q, 0, 1)); cap(x, w, name);
      for (const [a, b, z] of zones) { c.strokeStyle = z; c.lineWidth = 5; c.beginPath(); c.arc(cx, cy, R, A(a), A(b)); c.stroke(); }
      const a = A(f); c.lineCap = 'round'; seg(cx + Math.cos(a) * 9, cy + Math.sin(a) * 9, cx + Math.cos(a) * (R + 1), cy + Math.sin(a) * (R + 1), FD.wh, 2.6); c.lineCap = 'butt'; txt(val, cx, cy + (low ? 11 : 15), low ? 13 : 15, col || FD.wh); };
    const mods = {
      // the drone: its battery; and how far away it is, with the wind
      bat: P.quad && [100, (x, w) => dial(x, w, L.batt, batt, Math.round(batt * 100) + ' %', BZ, bcol)],
      far: P.quad && [112, (x, w) => { const cx = x + w / 2; cap(x, w, L.away); txt(away, cx, py + (low ? 0.42 : 0.4) * bh, low ? 14 : 17); txt(L.wind, cx, py + bh * 0.64, 11, FD.dim, 'center', 600, w - 12);
        const y = py + bh * 0.83; if (!S.wind) txt(L.calm, cx, y, low ? 12 : 14, FD.wh, 'center', 700, w - 12); else { arrow(x + 15, y - 2, low ? 7 : 9, windTo); txt(windKt, x + 28, y, 12, FD.wh, 'left', 700, w - 33); } }],
      // the helicopter: how hard its engines work, and whether its rotor turns fast enough
      pwr: P.rotor && [100, (x, w) => { const v = S.pw / 1.1; dial(x, w, L.pow, v, Math.round(S.pw * 100) + ' %', [[0, 0.77, FD.gr], [0.77, 0.89, FD.am], [0.89, 1, FD.red]], S.pw > 0.97 ? FD.red : FD.wh); }],
      rot: P.rotor && [100, (x, w) => { const v = S.rr * 100, f = (q) => q / 120; dial(x, w, L.rot, f(v), Math.round(v) + ' %', [[0, f(85), FD.red], [f(85), f(93), FD.am], [f(93), f(108), FD.gr], [f(108), 1, FD.red]], v < 85 || v > 108 ? FD.red : FD.wh); }],
      aoa: [100, (x, w) => { const f = (v) => (v + 5) / 25; dial(x, w, L.aoa, f(al), Math.round(al) + '°', [[0, f(sd - 5), FD.gr], [f(sd - 5), f(sd - 2), FD.am], [f(sd - 2), 1, FD.red]], al > sd - 2 ? FD.red : FD.wh); }],
      pow: P.ts ? [92, (x, w) => { const v = clamp(S.thr, 0, 1); dial(x, w, L.thr, v, Math.round(v * 100) + ' %', [[0, v, FD.am], [v, 1, 'rgba(255,255,255,.2)']]); }] : null,
      // the wing from the side with its flap where it is now; and the wheels: three green lights when they are out
      cfg: [100, (x, w) => { cap(x, w, L.flaps); const y = py + bh * (P.gear ? 0.42 : 0.52), cx = x + w / 2, f = S.fl / 2; c.fillStyle = '#DDE4E8';
        c.beginPath(); c.moveTo(cx - 30, y); c.quadraticCurveTo(cx - 28, y - 7, cx - 10, y - 6); c.lineTo(cx + 12, y - 2); c.lineTo(cx + 12, y + 3); c.lineTo(cx - 24, y + 4); c.quadraticCurveTo(cx - 30, y + 3, cx - 30, y); c.fill();
        c.save(); c.translate(cx + 14, y); c.rotate(P.brakes ? 0 : f * 0.7); c.fillStyle = f > 0.05 ? FD.am : '#DDE4E8'; if (P.brakes) { c.fillRect(-1, -1.5, 18, 3.5); if (f > 0.05) c.fillRect(-20, -5 - 12 * f, 3, 12 * f); } else { c.beginPath(); c.moveTo(0, -2.5); c.lineTo(19, 0.5); c.lineTo(0, 3); c.closePath(); c.fill(); } c.restore();
        txt([L.up, L.to, L.land][G0.ctl.flaps] || '', cx, y + (low ? 15 : 20), low ? 11 : 13, FD.wh, 'center', 700, w - 10);
        if (P.gear) { const out = G0.ctl.gear !== false, yy = py + bh - (low ? 9 : 16); for (const q of [-1, 0, 1]) { c.beginPath(); c.arc(cx + q * 15, yy - (q || low ? 0 : 5), low ? 3.5 : 4.5, 0, 7); c.fillStyle = out ? FD.gr : 'rgba(255,255,255,.14)'; c.fill(); c.strokeStyle = 'rgba(255,255,255,.4)'; c.lineWidth = 1; c.stroke(); } } }],
      nav: [104, (x, w) => { const cx = x + w / 2, a = py + (low ? 0.42 : 0.4) * bh, b = py + bh * 0.64; cap(x, w, L.gs); txt(Math.round(r.gs) + ' kt', cx, a, low ? 14 : 17); txt(L.wind, cx, b, 11, FD.dim, 'center', 600, w - 12);
        const y = py + bh * 0.83; if (!S.wind) txt(L.calm, cx, y, low ? 12 : 14, FD.wh, 'center', 700, w - 12); else { arrow(x + 17, y - 2, low ? 7 : 10, windTo); txt(windKt, x + 32, y, low ? 12 : 14, FD.wh, 'left', 700, w - 38); } }],
    };
    const put = (names, side) => { let room = (W - pw) / 2 - 12 - (side > 0 && !top && W >= 1100 ? 185 : 0), x = side > 0 ? px + pw + 8 : px - 8;
      for (const n of names) { const q = mods[n]; if (!q || q[0] > room) continue; const X = side > 0 ? x : x - q[0]; if (!top) box(X, py, q[0], ph, 12); q[1](X, q[0]); x += side * (q[0] + 8); room -= q[0] + 8; left = Math.min(left, X); } }; let left = px;
    if (P.quad) { put(['far'], 1); put(['bat'], -1); } else if (P.rotor) { put(['rot', 'nav'], 1); put(['pwr'], -1); } else { put(['aoa', 'nav'], 1); put(['cfg', 'pow'], -1); }
    G0.hudL = left;
  }
  // the balloon's display: how warm it is inside, the wind ladder, the height with the climb beside it, the gas, and how fast it drifts.
  // The ladder has a rung for every 100 m above the ground: an arrow for the way the wind goes there, seen from where one looks, and its speed.
  // The balloon stands on it at its own height, and a rung that leads towards the next place or the ring is lit
  const viewHdg = () => ((P.hdg + (G0.turn || 0) * 180 / Math.PI) % 360 + 360) % 360;
  const goalOf = (X) => { const k = nextPlace(X), q = k == null ? null : X.def.trip[k], R = spotOf(X); return q && !q.land ? q.p : R ? [R.p[0], R.p[2]] : null; };
  function balloonDisplay(E) {
    const { c, W, S, r, L, FONT, txt, seg, box, clip, tape, readout, head, signed, three, top, nar, low, row, pw, px, py, ph, x0, y0, h, ws, wa, wv, wc, g, hd, ty, th, my, sy } = E, D = Math.PI / 180;
    const hot = S.T - 273.15, need = levelT(S.p[1], massOf(S)) - 273.15, up = Math.max(0, agl(S)), look = viewHdg(), aim = goalOf(G0.ex), to = aim && toward(S, aim[0], aim[1]), kmh = Math.hypot(S.v[0], S.v[2]) * 3.6;
    const arrow = (x, y, R, a, col) => { c.save(); c.translate(x, y); c.rotate(a * D); c.fillStyle = col; c.beginPath(); c.moveTo(0, -R); c.lineTo(R * 0.72, R * 0.2); c.lineTo(R * 0.24, R * 0.08); c.lineTo(R * 0.24, R); c.lineTo(-R * 0.24, R); c.lineTo(-R * 0.24, R * 0.08); c.lineTo(-R * 0.72, R * 0.2); c.closePath(); c.fill(); c.restore(); };
    // inside: green, amber when the burner should rest, red where it stops; the blue mark is the warmth that keeps the height
    { const k = th / 62; tape(x0, ws, hot, 5, 20, k, false, [[0, 100, FD.gr], [100, 110, FD.am], [110, 200, FD.red]]);
      clip(x0, ty, ws, th, () => { const y = clamp(my - (need - hot) * k, ty + 4, ty + th - 4); c.fillStyle = FD.cy; c.beginPath(); c.moveTo(x0 + ws - 4, y); c.lineTo(x0 + ws - 13, y - 5); c.lineTo(x0 + ws - 13, y + 5); c.closePath(); c.fill(); c.fillRect(x0 + ws - 4, y - 1, 4, 2); });
      readout(x0 + 1, ws - 15, String(Math.round(hot)), '°C'); head(x0, ws, L.inside, L.outside + ' ' + Math.round(coolT(S.p[1]) - 273.15) + '°'); }
    // the ladder, and the compass strip below it for the way one looks
    const cx0 = x0 + ws + g, hh = low ? 15 : 19, ah = h - hh - 2, ax = cx0 + wc / 2, yb = y0 + ah, span = low ? 330 : 520, k = (ah - 12) / span, base = clamp(up - span * 0.45, 0, 900), Y = (q) => yb - 6 - (q - base) * k, gy = S.p[1] - P.cg - up;
    clip(cx0, y0, wc, ah, () => {
      const sk = c.createLinearGradient(0, y0, 0, yb); sk.addColorStop(0, '#1F4D7E'); sk.addColorStop(1, '#4F93C6'); c.fillStyle = sk; c.fillRect(cx0, y0, wc, ah);
      if (Y(0) < yb) { c.fillStyle = '#5E7A3E'; c.fillRect(cx0, Y(0), wc, yb - Y(0)); }
      const yh = Y(up); c.fillStyle = 'rgba(5,9,13,.45)'; c.fillRect(cx0, yh - 0.75, wc, 1.5);
      for (let q = Math.max(100, Math.ceil(base / 100) * 100); q <= base + span; q += 100) {
        const y = Y(q), w = morning(gy + P.cg + q, q + 10), a = course(w), lit = to != null && farGoal(S, aim) && Math.abs(adiff(to, a)) < 20;
        if (y < y0 + 5 || y > yb - 3) continue; if (lit) { c.fillStyle = 'rgba(255,181,71,.95)'; rr(c, cx0 + 5, y - 6, wc - 62, 12, 6); c.fill(); }
        const col = lit ? '#0B2233' : FD.wh; txt(q + ' m', cx0 + 44, y + 0.5, 10, col, 'right', 700); arrow(cx0 + 60, y, 5.8, a - look, col); txt(Math.round(Math.hypot(w[0], w[2]) * 3.6) + ' ' + L.kmh, cx0 + 74, y + 0.5, 10, col, 'left', 700, wc - 62 - 74);
      }
      // the balloon itself, at its height
      const bx = cx0 + wc - 28, by = clamp(yh, y0 + 13, yb - 9), R = 9; c.lineWidth = 1.4; c.strokeStyle = '#0B2233'; c.fillStyle = '#F6E9D2'; c.beginPath(); c.arc(bx, by - 3, R, Math.PI * 0.86, Math.PI * 2.14); c.quadraticCurveTo(bx + 6, by + 4, bx + 2.5, by + 7); c.lineTo(bx - 2.5, by + 7); c.quadraticCurveTo(bx - 6, by + 4, bx - R * 0.9, by); c.closePath(); c.fill();
      c.save(); c.clip(); c.fillStyle = '#E0702A'; c.fillRect(bx - 2.6, by - 14, 5.2, 24); c.restore(); c.stroke(); c.fillStyle = S.flame > 0.4 ? '#FFD27A' : '#7A4E22'; c.fillRect(bx - 2.5, by + 8, 5, 4);
      if (G0.demo) { c.fillStyle = 'rgba(5,9,13,.75)'; rr(c, cx0 + wc - 27, yb - 17, 24, 14, 4); c.fill(); txt('AP', cx0 + wc - 15, yb - 9.5, 10, FD.gr); }
    });
    { const yh = y0 + h - hh, q = 2.4; c.fillStyle = FD.tape; c.fillRect(cx0, yh, wc, hh);
      clip(cx0, yh, wc, hh, () => { for (let d = Math.ceil((look - wc / 2 / q) / 10) * 10; d <= look + wc / 2 / q; d += 10) { const x = ax + (d - look) * q, a = ((d % 360) + 360) % 360; seg(x, yh, x, yh + (d % 30 ? 4 : 6), FD.wh, 1.2); if (d % 30 === 0 && Math.abs(x - ax) > 29 && Math.abs(x - ax) < wc / 2 - 5) txt({ 0: 'N', 90: 'E', 180: 'S', 270: 'W' }[a] || String(a / 10), x, yh + hh / 2 + 2.5, 10, a % 90 ? '#DDE4E8' : FD.am); } });
      if (to != null) { const x = ax + clamp(adiff(to, look) * q, 6 - wc / 2, wc / 2 - 6); c.fillStyle = FD.am; c.strokeStyle = '#0B2233'; c.lineWidth = 1; c.beginPath(); c.moveTo(x, yh + 1); c.lineTo(x - 6, yh - 8); c.lineTo(x + 6, yh - 8); c.closePath(); c.fill(); c.stroke(); }
      rr(c, ax - 21, yh + 0.5, 42, hh - 1, 4); c.fillStyle = '#05090D'; c.fill(); c.strokeStyle = FD.am; c.lineWidth = 1.2; c.stroke(); txt(three(look), ax + 1, yh + hh / 2 + 0.5, low ? 11 : 13); }
    // the height above the ground, in metres, and the climb or descent
    { const x = cx0 + wc + g, xv = x + wa + g, R = th / 2 - 7, v = S.wheels ? 0 : r.vs, y = my - clamp(v / 5, -1, 1) * R, col = v < 0 ? FD.cy : FD.gr;
      tape(x, wa, up, 20, 100, 0.36, true); readout(x + 5, wa - 6, String(Math.round(up)), 'm'); head(x, wa, L.height, Math.round(up * 3.281 / 10) * 10 + ' ft');
      c.fillStyle = FD.tape; c.fillRect(xv, ty, wv, th); for (const q of [-1, -0.5, 0, 0.5, 1]) seg(xv + 5, my - q * R, xv + (q % 1 ? 10 : 13), my - q * R, FD.wh, 1.2);
      c.fillStyle = col; c.fillRect(xv + 16, Math.min(y, my), 7, Math.max(1.5, Math.abs(y - my))); c.beginPath(); c.moveTo(xv + 25, y); c.lineTo(xv + 34, y - 5); c.lineTo(xv + 34, y + 5); c.closePath(); c.fill();
      txt('m/s', xv + wv / 2, y0 + hd / 2, 10, FD.dim, 'center', 600, wv - 2); txt(signed(Math.abs(v) < 0.05 ? 0 : v, 1), xv + wv / 2, y0 + h - hd / 2, 12, FD.wh, 'center', 700, wv - 2); }
    c.restore();
    // the gas on board, and how fast and which way it drifts: beside the display, or on a line under it
    const G9 = P.balloon.gas, gk = clamp(S.gas / G9, 0, 1), gc = S.gas < 12 ? FD.red : S.gas < 20 ? FD.am : FD.gr, gs = Math.round(kmh) + ' ' + L.kmh, way = course(S.v) - look;
    const bar = (x, y, w) => { c.fillStyle = 'rgba(255,255,255,.2)'; rr(c, x, y - 4, w, 8, 4); c.fill(); c.fillStyle = gc; rr(c, x, y - 4, Math.max(8, w * gk), 8, 4); c.fill(); };
    if (row) { const y = sy + ph + row / 2 - 2; txt(L.gas, 8, y, 11, FD.dim, 'left', 600, 60); bar(74, y, Math.min(80, W * 0.2)); txt(Math.round(S.gas) + ' kg', 82 + Math.min(80, W * 0.2), y, 12, FD.wh, 'left');
      txt(gs, W - 8, y, 12, FD.wh, 'right'); c.font = '700 12px ' + FONT; const w = c.measureText(gs).width; if (kmh > 0.5) arrow(W - 20 - w, y, 7.5, way, FD.cy); txt(L.drift, W - 34 - w, y, 11, FD.dim, 'right', 600, Math.max(30, W - w - 34 - 140 - Math.min(80, W * 0.2))); }
    let left = px;
    if (!nar) { const room = (W - pw) / 2 - 12, cap = (x, w, a) => txt(a, x + w / 2, py + (low ? 11 : 14), 11, FD.dim, 'center', 600, w - 12);
      if (room > 100) { left = px - 108; if (!top) box(left, py, 100, ph, 12); cap(left, 100, L.gas); txt(Math.round(S.gas) + ' kg', left + 50, py + ph * 0.5, low ? 14 : 17); bar(left + 14, py + ph * 0.77, 72); }
      if (room > 104 + (!top && W >= 1100 ? 130 : 0)) { const x = px + pw + 8; if (!top) box(x, py, 104, ph, 12); cap(x, 104, L.drift); if (kmh > 0.5) arrow(x + 52, py + ph * 0.48, low ? 9 : 13, way, FD.cy); txt(gs, x + 52, py + ph * 0.8, low ? 12 : 14); } }
    G0.hudL = left;
  }
  // (over the place itself its direction swings about, so there no rung is lit)
  const farGoal = (S, q) => Math.hypot(q[0] - S.p[0], q[1] - S.p[2]) > 180;
  // the instruments are drawn 30 times a second: they read the same, and a large 2D picture costs the device nearly as
  // much to renew as the world behind it
  function panel(cockpit, R) {
    const now = performance.now(), key = [G0.cam, G0.paused, G0.touch, G0.demo, G0.ex && G0.ex.i, G0.ui && G0.ui.clientWidth, G0.ui && G0.ui.clientHeight].join();
    if (now - (G0.hudT || -99) < 29 && key === G0.hudK) return; G0.hudT = now; G0.hudK = key; hud(cockpit); debug(R);
  }
  function hud(cockpit) {
    const ui = G0.ui, S = G0.S; if (!ui) return;
    const dpr = Math.min(2, devicePixelRatio || 1), w = Math.round(ui.clientWidth * dpr), h = Math.round(ui.clientHeight * dpr);
    if (ui.width !== w || ui.height !== h) { ui.width = w; ui.height = h; }
    const c = ui.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h);
    const r = read(S), W = ui.clientWidth, H = ui.clientHeight, L = G0.L, small = W < 620, top = G0.touch;
    const SH = hudH(W, H), sy = top ? 0 : H - SH, FONT = 'Inter, system-ui, sans-serif';
    if (P.quad || P.balloon) drawSpot(c, W, H, S); drawMark(c, W, H); drawPlace(c, W, H, S, small);
    // in the cockpit: the dark top of the instrument panel (the glareshield) along the bottom of the windscreen
    if (cockpit) {
      const gy = H - (top ? 70 : SH + 26);
      // rain on the windscreen: drops land, and the airflow pushes them up and out once the plane is moving
      const Wx = WX[G0.wx], now = typeof performance !== 'undefined' ? performance.now() / 1000 : 0, ddt = G0.dropT ? Math.min(0.1, now - G0.dropT) : 0; G0.dropT = now;
      const D = G0.drops, Vf = Math.min(1, S.V / 30);
      if (Wx.rain && !G0.paused) { G0.dropAcc = (G0.dropAcc || 0) + ddt * Wx.rain * (STILL ? 8 : 30); while (G0.dropAcc > 1 && D.length < 140) { G0.dropAcc -= 1; D.push({ x: Math.random() * W, y: H * 0.08 + Math.random() * (gy - H * 0.08), r: 1.5 + Math.random() * 3, age: 0 }); } }
      const lum = G0.TL ? 0.25 + 0.75 * G0.TL.ht[1] : 1;
      for (let i = D.length - 1; i >= 0; i--) {
        const d = D[i]; if (!G0.paused) { d.age += ddt; d.y -= Vf * (STILL ? 20 : 160) * ddt; d.x += (d.x - W / 2) / W * Vf * (STILL ? 20 : 140) * ddt; if (Vf < 0.2) d.y += 6 * ddt; }
        if (d.age > 4 || d.y < H * 0.05 || d.x < 0 || d.x > W || !Wx.rain && d.age > 1.5) { D.splice(i, 1); continue; }
        const a = Math.min(1, 4 - d.age) * 0.5 * lum;
        c.fillStyle = 'rgba(210,222,235,' + (a * 0.35).toFixed(3) + ')'; c.strokeStyle = 'rgba(255,255,255,' + a.toFixed(3) + ')'; c.lineWidth = 1;
        c.beginPath(); c.ellipse(d.x, d.y, d.r, d.r * (1 + Vf * 1.5), 0, 0, 2 * Math.PI); c.fill(); c.stroke();
      }
      if (!G0.ck3) {
      c.fillStyle = '#23282C'; c.beginPath(); c.moveTo(0, H); c.lineTo(0, gy + 18); c.quadraticCurveTo(W / 2, gy - 22, W, gy + 18); c.lineTo(W, H); c.fill();
      // the cabin roof under the high wing, and the two windscreen posts slanting down to the panel
      c.beginPath(); c.moveTo(0, 0); c.lineTo(W, 0); c.lineTo(W, H * 0.07); c.quadraticCurveTo(W / 2, H * 0.12, 0, H * 0.07); c.fill();
      c.lineWidth = Math.max(10, W * 0.018); c.strokeStyle = '#23282C';
      for (const sg of [-1, 1]) { c.beginPath(); c.moveTo(W / 2 + sg * W * 0.36, H * 0.08); c.lineTo(W / 2 + sg * W * 0.47, gy + 14); c.stroke(); }
      }
    }
    // the flight display; in the 3D cockpit the panel has the instruments, so at the bottom it steps aside
    // (and on a touch screen the start card stands in its place)
    G0.hudL = W;
    if (!(cockpit && G0.ck3 && !top) && !((top || small) && G0.intro)) flightDisplay(c, W, H, sy, SH, S, r, L, FONT);
    // the warnings (stopped, stall, tail, paused) and, below them in importance, the "what is happening" line
    let msg = '', warn = false;
    if (S.mode === 'stopped') { msg = L[S.why] || L.hard; warn = true; }
    else if (r.stall) { msg = L.stall; warn = true; }
    else if (S.tail && S.t - S.tail < 1.5) msg = L.tail;
    else if (G0.paused) msg = L.paused;
    if (msg && warn) say(msg); else if (!msg) G0.said.msg = '';
    let wy = top ? SH + 10 : 10; const Wd = G0.what, LM = G0.el && G0.el.qm ? 66 : 12;
    const X = G0.ex, T = G0.exText; if (!X || !T) { freeAt(null); showAt(null); G0.exB = 0; }
    if (X && T) {
      // the title, a mark for each step (a tick when done, filled for the one now, a ring for the next), and what to do;
      // on a narrow picture the marks take a line of their own
      const maxW = Math.min(W - (G0.rm || 12) - LM, 520), wide = maxW >= 400, X1 = 34;
      const by = G0.demo ? T.auto + ' · ' + T.title : T.title; let body = X.done ? (G0.demo ? T.shown : T.done) : (wide ? T.stepOf[X.i] + ': ' : '') + T.steps[X.i]; const cd = cardOf(X, S), nx = nextPlace(X); if (X.found) body = cd >= 0 ? T.cards[cd] : X.done ? T.done : T.steps[nx]; const head = cd >= 0 ? T.names[cd] : by;
      if (X.id === 'mist' && !X.done && S.p[0] < 40) { const d = (40 - S.p[0]) / 1000, pm = d * 1000 * Math.tan(3 * Math.PI / 180);
        body += ' · ' + L.gp.replace('{d}', d.toFixed(1).replace('.', L.dec)).replace('{m}', Math.round(pm)).replace('{f}', Math.round(pm * 3.281 / 10) * 10); }
      c.textAlign = 'left'; c.textBaseline = 'middle'; c.font = '600 ' + (small ? 13 : 14) + 'px ' + FONT;
      const ls = wrap(c, body, maxW - 24 - (wide ? X1 : 0)), top2 = wide ? 26 : 50, bh = top2 + ls.length * 19 + 10, N = T.steps.length;
      c.fillStyle = X.done ? 'rgba(47,111,62,.94)' : 'rgba(8,20,30,.86)'; rr(c, LM, wy, maxW, bh, 10); c.fill();
      c.fillStyle = '#F5C38A'; c.font = '700 ' + (small ? 11 : 12) + 'px ' + FONT; c.fillText(head.toLocaleUpperCase(typeof LANG !== 'undefined' ? LANG : 'en'), LM + 12, wy + 16, maxW - 24 - X1 - (wide ? N * 21 + 8 : 0));
      c.fillStyle = '#FFFDF8'; c.font = '600 ' + (small ? 13 : 14) + 'px ' + FONT; ls.forEach((l, i) => c.fillText(l, LM + 12, wy + top2 + 10 + i * 19));
      // a step just done: for a moment its mark grows and the box has a green edge (the edge alone, for less motion)
      const age = G0.tick ? (performance.now() - G0.tick) / 1600 : 1, mx = wide ? LM + maxW - 12 - X1 - N * 21 + 10 : LM + 21, my = wide ? wy + 16 : wy + 38;
      for (let k = 0; k < N; k++) {
        const ok = X.found ? X.found.includes(k) : k < X.i || X.done, cur = !ok && k === (X.found ? nx : X.i), R = 8 * (ok && k === (X.found ? X.card && X.card.k : X.i - 1) && age < 1 && !STILL ? 1 + 0.45 * Math.sin(Math.PI * Math.min(1, age * 2)) : 1), x = mx + k * 21;
        c.beginPath(); c.arc(x, my, R, 0, 2 * Math.PI); c.lineWidth = 1.5;
        if (ok) { c.fillStyle = '#2F6F3E'; c.fill(); c.strokeStyle = '#BFE3C6'; c.stroke(); c.lineWidth = 2; c.strokeStyle = '#FFFFFF'; c.beginPath(); c.moveTo(x - 3.6, my + 0.2); c.lineTo(x - 1, my + 3); c.lineTo(x + 3.8, my - 3); c.stroke(); }
        else { if (cur) { c.fillStyle = '#F5A04A'; c.fill(); } else { c.strokeStyle = 'rgba(255,253,248,.6)'; c.stroke(); }
          c.textAlign = 'center'; c.fillStyle = cur ? '#0B2233' : '#FFFDF8'; c.font = '700 10px ' + FONT; c.fillText(String(k + 1), x, my + 0.5); }
      }
      if (!wide && !X.done) { c.textAlign = 'left'; c.fillStyle = '#C9D3DA'; c.font = '600 11px ' + FONT; c.fillText(T.stepOf[X.found ? X.found.length : X.i], mx + N * 21 - 6, my + 0.5, maxW - N * 21 - 30); }
      if (age < 1) { c.strokeStyle = 'rgba(143,209,158,' + (1 - age * age).toFixed(2) + ')'; c.lineWidth = 3; rr(c, LM + 1, wy + 1, maxW - 2, bh - 2, 9); c.stroke(); }
      freeAt(LM + maxW - 44, wy);
      wy += bh + 8; G0.exB = wy;
      // the button for the autopilot goes under the box. A phone held upright has no room to spare: there it sits over the
      // drawn stick during a demonstration, and otherwise shows at the start of a try, after the last step and after a stop
      const up = top && W < 480, hy = H - 10 - DEMO_H - 54;
      if (up && G0.demo && !mapOn() && hy > qmBottom() + 6) showAt(10, hy);
      else if (!X.found && (!up || X.done || S.mode === 'stopped') || G0.demo || S.t < 12 && cardOf(X, S) < 0) { showAt(LM, wy); wy += 52; } else showAt(null); // (on a trip it soon makes room for the view)
      if (X.found) G0.exB = wy;
    }
    if (!G0.paused) {
      let k = what(S, G0.ctl);
      // on the way in to land, the line tells where the glide path is (an engine-off glide and the mist have their own)
      const ap = G0.engineOff || (X && !/^(landing|splash|circuit|arrive)$/.test(X.id)) || k == null || /^(slow|steep|climb|zoom|flare|prot|gearup|geardn|flup|fast)$/.test(k) ? null : approach(S);
      if (ap && !(ap.say === 'on' && /^xa/.test(k))) k = 'ap:' + ap.say;
      if (G0.demo && k === 'hup') k = 'climb'; if (G0.demo && k === 'hdown') k = 'descend'; // (the autopilot has no keys to let go of)
      if (X && X.def.to && !X.done && k && !r.ground && !/^(hmax|hspin|hauto|hflare)$/.test(k)) { const w = padWay(S, X.def.to); if (w.d > 250 && (r.gs > 45 || Math.abs(w.turn) > 25)) k = 'to' + (Math.abs(w.turn) < 12 ? 'A' : w.turn < 0 ? 'L' : 'R'); }
      if (X && k === 'bdrift') k = null; // (nothing to say: the steps have the room)
      if (X && X.found && !/^(slow|steep|fast|zoom|bstill|bwarm|bhot|bgas|bdrop|bfast|bland|bslide)$/.test(k || '')) k = null; // on a trip the picture stays clear: only what needs doing now
      if (ap) G0.ap = ap; G0.apOn = !!ap;
      if (k !== Wd.cand) { Wd.cand = k; Wd.since = S.t; }
      if (Wd.key !== Wd.cand && (S.t - Wd.since > 0.8 || Wd.key == null)) Wd.key = Wd.cand;
    }
    const A9 = /^ap:/.test(Wd.key || '') && G0.ap; // a short screen shows the exercise step alone, and the way in to land
    // for the first seconds of a demonstration, where to look and how to take over; and a word when the user does
    const hint = msg ? '' : G0.demo && S.t < 8 ? L.watch : !G0.demo && performance.now() - G0.mineT < 2500 ? L.mine : '';
    const line = G0.intro || top && X && X.done ? '' : hint || !msg && Wd.key && (A9 || !(X && T && H < 420)) && (A9 ? L.ap[Wd.key.slice(3)].replace('{r}', A9.id).replace('{d}', ((A9.d - A9.in) / 1000).toFixed(1).replace('.', L.dec)) : (L.w[Wd.key] || '').replace('{d}', X && X.def.to ? (padWay(S, X.def.to).d / 1000).toFixed(1).replace('.', L.dec) : ''));
    if (line && !(G0.demo && !hint && top && H < 420)) {
      c.font = '600 ' + (small ? 13 : 14) + 'px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle';
      // room for the four approach lights, drawn as they look from here: beside the words, or on a narrow picture
      // above them, with the runway and its distance
      const lamps = A9 && !hint && !P.float, nar = lamps && W < 480, cut = line.indexOf(': '), hd = nar ? line.slice(0, cut) : '', body = nar ? line.charAt(cut + 2).toLocaleUpperCase(typeof LANG !== 'undefined' ? LANG : 'en') + line.slice(cut + 3) : line, pl = lamps && !nar ? 76 : 0, ht = nar ? 24 : 0;
      // on a short picture held sideways it goes to the bottom, between the map and the buttons, clear of the runway
      const low = A9 && !hint && top && H < 420 && !nar, lx0 = mapOn() ? 176 : LM;
      // (and while the autopilot flies there, the hint stands to the right of its hands)
      const sb = G0.el.show, beside = top && H < 420 && G0.demo && hint && sb && sb.offsetWidth ? sb.offsetLeft + sb.offsetWidth + DEMO_W + 24 : 0; if (beside) wy -= 48;
      const ls = wrap(c, body, beside ? W - beside - (G0.rm || 12) - 34 : (low ? Math.min(W - 390 - lx0, 560) : Math.min(W - 24 - 2 * LM, 560)) - pl), lw = Math.max(nar ? c.measureText(hd).width + 72 : 0, ...ls.map((l) => c.measureText(l).width)) + 28 + pl, lh = ls.length * 19 + 14 + ht;
      const lx = beside || (low ? lx0 : X && T ? LM : Math.max(LM, (W - lw) / 2)); if (low) wy = H - lh - 12;
      // it gives way where it would run under the touch buttons
      const col = top && !low && G0.el.col, hid = !!col && wy + lh > G0.ui.clientHeight - 12 - col.offsetHeight && lx + lw > W - (P.ts ? 78 : 12) - col.offsetWidth;
      if (!hid) {
      c.fillStyle = 'rgba(8,20,30,.82)'; rr(c, lx, wy, lw, lh, 10); c.fill(); c.strokeStyle = 'rgba(255,255,255,.16)'; c.lineWidth = 1; c.stroke();
      c.fillStyle = '#F6F4EE'; if (nar) c.textAlign = 'left';
      ls.forEach((l, i) => c.fillText(l, nar ? lx + 10 : lx + pl + (lw - pl) / 2, wy + ht + 7 + 9.5 + i * 19)); if (nar) c.fillText(hd, lx + 86, wy + 17);
      const ly = nar ? wy + 17 : wy + lh / 2;
      if (lamps) { c.fillStyle = '#0B2233'; rr(c, lx + 8, ly - 10, 70, 20, 6); c.fill();
        A9.white.forEach((w, k) => { c.fillStyle = w ? '#FFFFFF' : '#E5402A'; c.beginPath(); c.arc(lx + 18 + k * 16.7, ly, 5.5, 0, 2 * Math.PI); c.fill(); }); }
      }
    }
    if (msg) {
      c.font = '700 ' + (small ? 14 : 16) + 'px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle';
      // (between the icons at both sides)
      const pd = W < 480 ? 12 : 18, ls = wrap(c, msg, Math.min(W - 2 * Math.max(LM, G0.rm || 12) - 2 * pd, 600)), lw = Math.max(...ls.map((l) => c.measureText(l).width)) + 2 * pd, lh = ls.length * 22 + 18;
      const my = top ? H * 0.42 - lh / 2 : sy - lh - (S.mode === 'stopped' ? 74 : 14); G0.goY = my + lh + 8;
      c.fillStyle = warn ? 'rgba(184,68,26,.94)' : 'rgba(11,34,51,.88)'; rr(c, (W - lw) / 2, my, lw, lh, 10); c.fill();
      c.fillStyle = '#FFFDF8'; ls.forEach((l, i) => c.fillText(l, W / 2, my + 9 + 11 + i * 22));
    }
    if (S.mode !== 'stopped') G0.goY = X && X.done ? (top ? Math.min(H * 0.5, H - 200) : sy - 66) : null;
    // the map: in the corner where the display leaves room for it, else just above the display
    const MB = mapOn() && (() => { const B = mapBox(W, H, top, 0, qmBottom()); return top || B.x + B.sz + 12 <= G0.hudL ? B : mapBox(W, H, top, SH, qmBottom()); })();
    if (MB) { const B = MB; drawMap(c, W, B.x, B.y, B.sz, S, r, L, FONT); }
    if (G0.demo) {
      // the autopilot's hands: beside the map, or above it where the display is in the way
      const B = MB, bx = B ? B.x + B.sz + 10 : 10, side = top || bx + DEMO_W + 12 <= G0.hudL, over = B && !side && B.y - 10 - DEMO_H > qmBottom() + 6;
      const y = over ? B.y - 10 - DEMO_H : H - (side ? 0 : SH) - 10 - DEMO_H;
      let x = over ? B.x : B ? bx : y - 10 < qmBottom() ? 66 : 10; const b = G0.el.show;
      if (b && b.offsetWidth && b.offsetTop + b.offsetHeight > y && b.offsetLeft + b.offsetWidth > x) x = b.offsetLeft + b.offsetWidth + 8;
      drawHands(c, x, y, L, FONT);
    }
    if (r.stall && !STILL && (S.t * 3) % 1 < 0.5) { c.strokeStyle = 'rgba(184,68,26,.9)'; c.lineWidth = 6; c.strokeRect(3, 3, W - 6, H - 6); }
    // the touch stick: a ring where the thumb went down, and the knob where it is now
    const st = G0.stick;
    if (st) {
      c.strokeStyle = 'rgba(255,253,248,.85)'; c.lineWidth = 2; c.beginPath(); c.arc(st.x0, st.y0, STICK, 0, 2 * Math.PI); c.stroke();
      c.fillStyle = 'rgba(255,253,248,.6)'; c.beginPath(); c.arc(st.x0 + st.dx * STICK, st.y0 + st.dy * STICK, 22, 0, 2 * Math.PI); c.fill();
    }
    touchUi();
  }
  function labels() {
    const tp = G0.touch; // on a touch screen the words name the buttons, not the keys
    const L = { go: { back: t('Fly on'), on: t('Fly on'), again: t('Try again'), next: t('Next exercise'), try: t('Now you try') }, rudder: t('Rudder'), brakes: t('Brakes'), mine: t('You have control'),
      watch: tp ? t('The autopilot is flying. Move a control to take over') : t('The autopilot is flying. Press a flying key to take over'),
      speed: t('Speed'), height: t('Height'), vs: t('Climb or descent'), thr: t('Throttle'), flaps: t('Flaps'), aoa: t('Angle of attack'), bank: t('Bank'), hdg: t('Heading'), gs: t('Ground speed'), calm: t('Calm'), trk: t('Track'), wind: t('Wind'),
      gp: t('Runway {d} km ahead: the 3° glide path is at {m} m ({f} ft)'), rwy: t('Runway'), lake: t('Lake'), dec: (1.5).toLocaleString(typeof LANG !== 'undefined' ? LANG : 'en').charAt(1),
      up: t('Up'), to: t('Take-off'), land: t('Landing'), wIn: t('Wheels: in'), wOut: t('Wheels: out'), kmh: t('km/h'), stall: t('Stall! Lower the nose to get the air flowing over the wing again'),
      pause: t('Pause'), flyOn: t('Fly on'), paused: tp ? t('Paused. Tap the play button to fly on') : t('Paused. Press P to fly on'), hard: tp ? t('Hard landing: the wheels hit the ground too fast. Tap the round arrow to try again') : t('Hard landing: the wheels hit the ground too fast. Press R to try again'),
      wing: tp ? t('A wingtip touched the ground. Tap the round arrow to try again') : t('A wingtip touched the ground. Press R to try again'), tail: t('The tail touched the ground: raise the nose more gently'),
      prop: tp ? t('The propeller touched the ground. Tap the round arrow to try again') : t('The propeller touched the ground. Press R to try again'),
      belly: tp ? t('The plane touched the ground. Tap the round arrow to try again') : t('The plane touched the ground. Press R to try again'),
      built: tp ? t('You touched a building. Tap the round arrow to try again') : t('You touched a building. Press R to try again'),
      wet: tp ? t('The plane came down in the water. Tap the round arrow to try again') : t('The plane came down in the water. Press R to try again'),
      ap: { on: t('Runway {r}, {d} km: on the 3° glide path'), hi: t('Runway {r}, {d} km: above the glide path; reduce the throttle a little'),
        lo: t('Runway {r}, {d} km: below the glide path; add a little throttle'), L: t('Runway {r}, {d} km: the centre line is to your left; turn gently towards it'),
        R: t('Runway {r}, {d} km: the centre line is to your right; turn gently towards it') },
      w: { still: t('Standing still: add throttle to start rolling'), braking: t('Braking: the wheels slow the plane down'),
        roll: t('Take-off roll: the speed builds up; at about 55 kt, raise the nose'), rotate: t('Fast enough to fly: raise the nose gently to lift off'),
        taxi: t('Rolling on the ground: steer with the rudder'),
        slow: t('Slow and nose high: the wing is close to the stall; lower the nose a little'),
        steep: t('Steep bank: the turn is tight, and the wing must make much more lift; ease the bank back'),
        bank: t('Banked: the lift leans over and turns the plane; raise the nose a little to keep the height'),
        flare: t('Close to the ground: raise the nose gently to slow the descent'),
        zoom: t('Climbing on little power: the plane trades speed for height, so it slows down'),
        climb: t('Climbing: the extra thrust carries the plane up'),
        glide: t('Gliding: with the engine at idle, part of the weight pulls the plane along'),
        descend: t('Descending: the nose is down, so the plane loses height'),
        level: t('Level flight: lift balances the weight, and thrust balances the drag'),
        xgL: t('Wind from the left: hold the stick a little left, into the wind, and keep straight with the rudder'),
        xgR: t('Wind from the right: hold the stick a little right, into the wind, and keep straight with the rudder'),
        xaL: t('Wind from the left: the plane drifts right; point the nose a little left, into the wind'),
        xaR: t('Wind from the right: the plane drifts left; point the nose a little right, into the wind') } };
    if (P.float) {
      const again = (a, b) => tp ? a : b;
      Object.assign(L, { hard: again(t('Hard landing: the floats hit the water too fast. Tap the round arrow to try again'), t('Hard landing: the floats hit the water too fast. Press R to try again')),
        bow: again(t('The front of the floats dug into the water. Tap the round arrow to try again'), t('The front of the floats dug into the water. Press R to try again')),
        shore: again(t('The floats ran onto the land. Tap the round arrow to try again'), t('The floats ran onto the land. Press R to try again')),
        dock: again(t('The floatplane hit the jetty. Tap the round arrow to try again'), t('The floatplane hit the jetty. Press R to try again')) });
      L.ap = { on: t('The lake, {d} km: on the 3° glide path'), hi: t('The lake, {d} km: above the glide path; reduce the throttle a little'), lo: t('The lake, {d} km: below the glide path; add a little throttle'),
        L: t('The lake, {d} km: it is to your left; turn gently towards it'), R: t('The lake, {d} km: it is to your right; turn gently towards it') };
      Object.assign(L.w, { float: t('Floating: there are no brakes, so the wind pushes you along. Add throttle to move off'), wtaxi: t('Moving slowly on the water: steer with the rudder'),
        plough: t('Pushing through the water: full throttle, and hold the nose up a little'), hump: t('At the hump: the water drag is at its highest. Keep full throttle'),
        whalf: t('Stuck below the hump: the water drag is as strong as the propeller. Give full throttle'), skim: t('Skimming on the floats: the water drag falls and the speed builds up'),
        whigh: t('Nose too high: the backs of the floats drag in the water. Ease the stick forward'), wlow: t('Nose too low: the front of the floats may dig in. Ease the stick back'),
        wslow: t('Slowing down: the floats sink back into the water, which brakes them') });
    }
    if (P.gear) {
      L.belly = tp ? t('The airliner touched the ground without its wheels. Tap the round arrow to try again') : t('The airliner touched the ground without its wheels. Press R to try again');
      L.tail = t('The tail touched the runway: raise the nose more slowly');
      Object.assign(L.w, { toflap: t('Set the flaps for take-off first: without them the wing needs far more speed'), spool: t('The engines are speeding up: they take several seconds, so think ahead'),
        roll: t('Take-off roll: 64 tonnes gather speed; at about 140 kt, raise the nose slowly'), gearup: tp ? t('Climbing: fold the wheels away') : t('Climbing: press L to fold the wheels away'),
        geardn: tp ? t('Low, and the wheels are still folded away: lower them') : t('Low, and the wheels are still folded away: press L to lower them'), flup: t('Fast enough to fly without flaps: bring them in'),
        fast: t('Too fast for landing: ease the throttle back, towards about 140 kt'), prot: t('Too slow: the computers lower the nose to keep the wing from stalling. Add throttle'),
        spoil: t('Spoilers up: they spoil the lift, so the weight presses on the wheels and the brakes grip'), rev: t('Reverse thrust and brakes: the engines push air forwards to help slow the plane'),
        bank: t('Banked: the lift leans over and turns the plane; the computers keep the height'), level: t('Level flight: let go of the stick, and the computers keep the path') });
    }
    if (P.rotor) {
      const re = (a, b) => tp ? a : b;
      Object.assign(L, { rudder: t('Pedals'), thr: t('Lever'), pow: t('Power'), rot: t('Rotor'), eOn: t('Engines: on'), eOff: t('Engines: off'),
        blade: re(t('A rotor blade touched the ground. Tap the round arrow to try again'), t('A rotor blade touched the ground. Press R to try again')),
        tip: re(t('It touched down leaning or sliding sideways, and tipped over. Tap the round arrow to try again'), t('It touched down leaning or sliding sideways, and tipped over. Press R to try again')),
        tail: re(t('The tail touched the ground: keep it level close to the ground. Tap the round arrow to try again'), t('The tail touched the ground: keep it level close to the ground. Press R to try again')),
        belly: re(t('The helicopter touched the ground. Tap the round arrow to try again'), t('The helicopter touched the ground. Press R to try again')),
        wet: re(t('The helicopter came down in the water. Tap the round arrow to try again'), t('The helicopter came down in the water. Press R to try again')) });
      Object.assign(L.w, { hstill: re(t('On the ground, with the rotor turning: slide the lever up past the middle to lift off'), t('On the ground, with the rotor turning: hold Shift to raise the lever and lift off')),
        hoff: re(t('The engines are off: tap the Engines button to start them'), t('The engines are off: press O to start them')), hroll: t('Rolling on the wheels: hold the brakes to stop'),
        hup: re(t('Climbing: let go of the lever to stay at this height'), t('Climbing: let go of Shift to stay at this height')), hdown: re(t('Sinking: let go of the lever to stay at this height'), t('Sinking: let go of N to stay at this height')),
        hslide: t('Sliding: the green line on the horizon shows which way. Let go of the stick to stop'), hlow: t('Hovering near the ground: the air under the rotor helps, so it needs less power'),
        hhigh: t('Hovering high up: all the air must be thrown down, and that takes the most power'), hgain: t('Gaining speed: the rotor meets fresh air, so it needs less power than in the hover'),
        hmax: t('The engines give all they can: lower the lever a little'), hspin: t('The rotor is slowing down: lower the lever at once'),
        hauto: t('No engines: the air flowing up keeps the rotor turning. Keep the lever down and about 60 kt'), hflare: t('Close to the ground: nose up to slow down, then level it and raise the lever to land softly'),
        bank: t('Banked: the rotor leans over and pulls the helicopter round'), climb: t('Climbing: the blades carry more than the weight'), descend: t('Descending: the lever is low, so the helicopter loses height'),
        level: t('Flying forward: let go of the stick, and the computer keeps the speed'),
        toA: t('The pad is {d} km ahead'), toL: t('The pad is {d} km away, to your left: turn left'), toR: t('The pad is {d} km away, to your right: turn right') });
    }
    if (P.quad) {
      const re = (a, b) => tp ? a : b, no = (s) => s + ' ' + re(t('Tap the round arrow to try again'), t('Press R to try again'));
      Object.assign(L, { rudder: t('Turn'), thr: t('Lever'), batt: t('Battery'), away: t('Distance'), back: t('Return home'), stay: t('Stay here'),
        mast: no(t('The drone hit a mast.')), wire: no(t('The drone hit the power line. Its wires are hard to see.')), barn: no(t('The drone hit the barn.')), tree: no(t('The drone flew into a tree or the hedge.')),
        van: no(t('The drone hit the van.')), person: no(t('The drone came too close to the pilot. Keep well away from people.')), wet: no(t('The drone came down in the pond.')), blade: no(t('A rotor blade touched the ground.')),
        tip: no(t('It touched down leaning or sliding sideways, and tipped over.')), hard: no(t('Hard landing: the drone hit the ground too fast.')) });
      Object.assign(L.w, { qstill: re(t('On the mat, with the rotors idling: slide the lever up past the middle to lift off'), t('On the mat, with the rotors idling: hold Shift to lift off')),
        qempty: t('Landed with little battery left. Start again for a full one'), qhere: t('The battery is almost empty, so the drone lands where it is'),
        qauto: t('The battery is low, so the drone flies home by itself. Move the stick to take over'), qhome: t('Returning home: it climbs to 30 m, flies back and lands on the mat. Move the stick to take over'),
        qlow: re(t('The battery is getting low: tap Return home'), t('The battery is getting low: press O to return home')), qtop: t('This is the limit, 120 m: the sky above is for aircraft with people on board'),
        qedge: t('This is the edge of the flying area: further away the pilot could not see the drone'), qnear: t('Very close to something: go slowly, and keep clear of the wires'), qfar: t('Far away: for the pilot the drone is only a dot now'),
        qup: re(t('Climbing: all four rotors turn faster. Let go of the lever to stay at this height'), t('Climbing: all four rotors turn faster. Let go of Shift to stay at this height')),
        qdown: re(t('Descending: all four rotors turn slower. Let go of the lever to stay at this height'), t('Descending: all four rotors turn slower. Let go of N to stay at this height')),
        qgo: t('Leaning, so part of the thrust pulls it along. Let go of the stick to stop'), qwind: t('Holding its place: it leans into the wind to stay where it is'),
        qdrift: t('Drifting: without position hold the wind and its own speed carry it along'), qhover: t('Hovering: the rotors push up with exactly the drone’s weight') });
    }
    if (P.balloon) {
      const re = (a, b) => tp ? a : b, no = (s) => s + ' ' + re(t('Tap the round arrow to try again'), t('Press R to try again'));
      Object.assign(L, { burn: t('Burner'), vent: t('Vent'), quick: t('Quicker time'), inside: t('Inside'), outside: t('Outside'), gas: t('Gas'), drift: t('Drift'), away: t('Distance'),
        hard: no(t('Hard landing: the basket hit the ground too fast.')), tip: no(t('The basket was sliding too fast when it touched the ground, and tipped over.')),
        wet: no(t('The balloon came down in the water.')), tree: no(t('The balloon touched a tree.')) });
      Object.assign(L.w, { bstill: re(t('On the ground: hold Burner to warm the air. It lifts off after about half a minute'), t('On the ground: hold the up arrow to warm the air. It lifts off after about half a minute')),
        bwarm: t('Warming the air: keep burning until the balloon lifts off'), bslow: t('Burning: the balloon and its air weigh tonnes, so it takes a few seconds to answer'),
        bburn: t('Burning: the balloon climbs. Let go before you reach your height'), bfast: t('Climbing fast: stop burning for a moment'), bclimb: t('Still climbing: the warm air goes on lifting for a while'),
        bvent: t('The vent is open: warm air escapes and the balloon descends'), bventup: t('The vent is open: first the climb must stop, then the balloon descends'), bsink: t('Descending: the air inside has cooled a little'),
        bdrop: t('Descending fast: burn now. It takes some seconds to slow down'), bland: t('Close to the ground: come down slowly. A short burn makes it gentler'), bslide: t('On the ground: keep the vent open to let the warm air out'),
        bdown: t('Landed. Burn to lift off again, or start again'), bhot: t('The air inside is very hot: stop burning, to protect the cloth'), bgas: t('Little gas left: look for a field to land on'),
        bdrift: t('Drifting with the air: in the basket you feel almost no wind'), bfar: t('Far from where you started. Land on any field, or start again') });
    }
    // an aircraft without an engine has words of its own
    if (!P.ts) {
      Object.assign(L, { flaps: t('Airbrakes'), up: t('In'), to: t('Half'), land: t('Out'), vs: t('Variometer') });
      Object.assign(L.w, { still: t('Standing still: the flight is over. Start again for another'), lift: t('Rising air: circle here to stay in it and climb'), sink: t('Sinking air: fly straight on to leave it'),
        brk: t('Airbrakes out: they spoil the lift and add drag, so the glider comes down more steeply'), glide: t('Gliding: part of the weight pulls the glider along, so it always sinks slowly through the air'),
        bank: t('Banked: the lift leans over and turns the glider'), zoom: t('Climbing on speed alone: the glider trades speed for height, so it slows down') });
    }
    return L;
  }

  // keyboard: only while the game has focus
  const KEYS = { ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down', ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right',
    KeyQ: 'yl', KeyZ: 'yl', KeyE: 'yr', KeyX: 'yr', ShiftLeft: 'more', ShiftRight: 'more', KeyN: 'less', KeyB: 'brake', Equal: 'more', NumpadAdd: 'more', Minus: 'less', NumpadSubtract: 'less' };
  // keys or touch: the words change with it, so the page draws again
  // the card that greets a newcomer goes away with the first control, or with any of its own choices
  function begin() { if (!G0.intro) return; G0.intro = false; if (G0.onEx) G0.onEx(); }
  function setTouch(on) { if (G0.touch === on) return; G0.touch = on; if (G0.onEx) G0.onEx(); }
  // Show me: the autopilot flies the exercise from the beginning. Any control the user moves hands the plane over, and the
  // exercise goes on from there; one that was shown in part does not count as done until it is flown from the start.
  function showMe(on) {
    if (!G0.ex) return; restart(true);
    if (on) { G0.demo = G0.ex.shown = true; G0.keys = {}; say(G0.L && G0.L.watch, true); }
    if (G0.onEx) G0.onEx();
  }
  function closeCard() { const X = G0.ex; if (!X || !X.card) return false; X.card = null; if (G0.onEx) G0.onEx(); return true; }
  function mine() {
    if (!G0.demo) return; const X = G0.ex; G0.demo = false; G0.mineT = performance.now();
    if (X && !X.i && !X.done) X.shown = false;
    say(G0.L.mine, true); if (G0.onEx) G0.onEx();
  }
  // a game controller in the standard layout: the left stick steers, the right stick or the shoulder buttons move the
  // rudder, the triggers the throttle, the D-pad the flaps. Another layout has its first two axes as the stick.
  function pad(dt) {
    let g = null; try { for (const x of (typeof navigator !== 'undefined' && navigator.getGamepads && navigator.getGamepads()) || []) if (x && x.connected && x.axes.length > 1 && (!g || x.mapping === 'standard')) g = x; } catch (e) { g = null; }
    if (!g) { G0.pad = null; return; }
    const std = g.mapping === 'standard', dz = (v) => { const a = Math.abs(v || 0); return a < 0.14 ? 0 : Math.sign(v) * Math.pow((Math.min(1, a) - 0.14) / 0.86, 1.4); };
    const b = (k) => std && g.buttons[k] ? g.buttons[k].value || (g.buttons[k].pressed ? 1 : 0) : 0;
    const was = G0.padB, now = G0.padB = {}, hit = (k) => { now[k] = b(k) > 0.5; return now[k] && was[k] === false; };
    // an axis counts only once it has been seen at rest: some devices that are no controller report one held at its end
    const id = g.index + g.id; if (G0.padId !== id) { G0.padId = id; G0.padOk = []; }
    const ax = (k) => { const v = dz(g.axes[k]); if (!v) G0.padOk[k] = true; return G0.padOk[k] ? v : 0; };
    const P = G0.pad = { x: ax(0), y: ax(1), r: clamp((std ? ax(2) : 0) + (b(5) > 0.5 ? 1 : 0) - (b(4) > 0.5 ? 1 : 0), -1, 1), t: (b(7) > 0.08 ? b(7) : 0) - (b(6) > 0.08 ? b(6) : 0), b: b(0) > 0.5 };
    const dn = hit(13), up = hit(12);
    if (hit(9)) G0.paused = !G0.paused;
    if (hit(8)) restart();
    if (hit(3)) G0.cam = (G0.cam + 1) % cams();
    if (hit(2) && G0.ex) showMe(!G0.demo);
    if (!G0.paused && hit(1)) { if (GEAR()) gearTap(); else if (ROTOR()) engines(); else if (QUAD()) homeTap(); else if (STILLS()) quickTap(); }
    if (!G0.paused && !STILLS() && (dn || up)) { mine(); G0.ctl.flaps = clamp(G0.ctl.flaps + (dn ? 1 : -1), 0, 2); }
    P.on = !!(P.x || P.y || P.r || P.t || P.b);
  }
  const GEAR = () => !!P.gear; // (inside pad(), P is the controller)
  // the wheels fold away or come down; on the ground they stay out
  function gearTap() { mine(); begin(); if (!G0.S.wheels) G0.ctl.gear = G0.ctl.gear === false; }
  function onKey(e, down) {
    const k = P.balloon && e.code === 'Space' ? 'up' : KEYS[e.code];
    // with Cmd, Ctrl or Alt held, the key is the browser's (reload, find, close): let it through and let go of all keys
    if (e.metaKey || e.ctrlKey || e.altKey) { G0.keys = {}; return; }
    if (k) { G0.keys[k] = down; if (down) begin(); e.preventDefault(); }
    if (down && G0.touch && !COARSE) setTouch(false);
    if (!down) return;
    if (/^Digit\d$/.test(e.code)) { mine(); begin(); G0.ctl.thr = +e.code[5] / 9; e.preventDefault(); }
    else if (P.rotor && /^Key[FGO]$/.test(e.code)) { if (e.code === 'KeyO' && !e.repeat) engines(); e.preventDefault(); }
    else if (P.quad && /^Key[FGO]$/.test(e.code)) { if (e.code === 'KeyO' && !e.repeat) homeTap(); e.preventDefault(); }
    else if (P.balloon && /^Key[FGO]$/.test(e.code)) { if (e.code === 'KeyO' && !e.repeat) quickTap(); e.preventDefault(); }
    else if (e.code === 'KeyF') { mine(); G0.ctl.flaps = Math.min(2, G0.ctl.flaps + 1); e.preventDefault(); }
    else if (e.code === 'KeyG') { mine(); G0.ctl.flaps = Math.max(0, G0.ctl.flaps - 1); e.preventDefault(); }
    else if (e.code === 'KeyL' && P.gear && !e.repeat) { gearTap(); e.preventDefault(); }
    else if (e.code === 'KeyP' || e.code === 'Escape') { G0.paused = !G0.paused; e.preventDefault(); }
    else if (e.code === 'KeyH' && !e.repeat) { if (G0.ex) showMe(!G0.demo); e.preventDefault(); }
    else if (e.code === 'KeyR') { restart(); e.preventDefault(); }
    else if (e.code === 'Enter' && closeCard()) e.preventDefault();
    else if (e.code === 'Enter' && goNow()) { goOn(); e.preventDefault(); }
    else if (e.code === 'KeyC') { G0.cam = (G0.cam + 1) % cams(); e.preventDefault(); }
  }
  // the keys move the controls smoothly, so a tap gives a little and holding gives full
  const planeNow = () => P, ROTOR = () => !!P.rotor, QUAD = () => !!P.quad, STILLS = () => !!(P.rotor || P.quad || P.balloon); // (STILLS: the aircraft that can stand still in the air)
  // the helicopter's engines, off and on again
  function engines() { mine(); begin(); const S = G0.S; if (S.off) { S.cut = null; G0.engineOff = false; } else G0.engineOff = true; }
  // the drone: come home, or stay where it is
  function homeTap() { mine(); begin(); const S = G0.S; if (S.wheels) return; if (S.rth) { S.rth = null; G0.goHome = false; } else { if (S.hp) S.hp.home = false; G0.goHome = true; } }
  // the balloon's quicker time: on where nothing is close, and off again at a touch
  function quickTap() { begin(); if (G0.demo) G0.slow = G0.quick; G0.quick = !G0.quick && calm(G0.S, G0.ex); }
  const pace = () => { if (P.balloon && G0.demo && !G0.slow && G0.S.t > 12 && calm(G0.S, G0.ex)) G0.quick = true;  if (G0.quick && !(P.balloon && calm(G0.S, G0.ex))) G0.quick = false; return G0.quick ? 3 : 1; };
  function controls(dt) {
    const K = G0.keys, c = G0.ctl, go = (v, to, r) => v + clamp(to - v, -r * dt, r * dt);
    const st = G0.stick, sg = STILLS() ? -1 : G0.invert ? -1 : 1, P = G0.pad, S = G0.S; c.off = ROTOR() && G0.engineOff; c.raw = STILLS() && G0.raw && !G0.demo; c.home = QUAD() && !!G0.goHome; if (c.home && (S.wheels || S.hp && S.hp.home && !S.rth)) c.home = G0.goHome = false; // (landed, or the stick took over) // (in the helicopter, the stick away from you flies forward)
    if (G0.demo) {
      if (Object.keys(K).some((k) => K[k]) || st && Math.hypot(st.dx, st.dy) > 0.2 || G0.tr || G0.tb || P && P.on) mine();
      else { fly(G0.S, G0.ex, c, dt); if (G0.engineOff && !ROTOR()) c.thr = 0; return; }
    }
    // the balloon: burn, vent, and look round; nothing else
    if (PLANES.balloon === planeNow()) {
      const up = K.up || K.more || G0.tb1 || P && (P.t > 0.1 || P.b), dn = K.down || K.less || K.brake || G0.tb2 || P && P.t < -0.1;
      { const v = st && Math.abs(st.dy) > 0.2 ? -st.dy : P && P.y ? P.y : (K.yr ? 1 : 0) - (K.yl ? 1 : 0); if (v) G0.tilt = clamp((G0.tilt == null ? -0.3 : G0.tilt) + v * 1.1 * dt, -1.1, 1.35); }
      c.burn = !!up && !dn; c.vent = !!dn; c.thr = 0; c.pitch = c.yaw = 0; if (up || dn) { begin(); G0.quick = false; }
      c.roll = go(c.roll, st ? (Math.abs(st.dx) > 0.2 ? st.dx : 0) : P && P.x ? P.x : (K.right ? 1 : 0) - (K.left ? 1 : 0), 6); G0.turn = (G0.turn || 0) + c.roll * 1.1 * dt; return;
    }
    if (st) { c.pitch = go(c.pitch, -st.dy * sg, 6); c.roll = go(c.roll, st.dx, 8); }
    else if (P && (P.x || P.y)) { c.pitch = go(c.pitch, -P.y * sg, 6); c.roll = go(c.roll, P.x, 8); }
    else {
      c.pitch = go(c.pitch, ((K.up ? 1 : 0) - (K.down ? 1 : 0)) * sg, K.up || K.down ? (Math.abs(c.pitch) < 0.45 ? 1.8 : 0.6) : 5);
      c.roll = go(c.roll, (K.right ? 1 : 0) - (K.left ? 1 : 0), K.left || K.right ? 2.5 : 8);
    }
    c.yaw = go(c.yaw, clamp((K.yr ? 1 : 0) - (K.yl ? 1 : 0) + G0.tr + (P ? P.r : 0), -1, 1), 3);
    if (P && P.t) c.thr = clamp(c.thr + 0.6 * P.t * dt, 0, 1);
    if (K.more) c.thr = Math.min(1, c.thr + 0.5 * dt);
    if (K.less) c.thr = Math.max(0, c.thr - 0.5 * dt);
    // the helicopter's lever, let go in the air, goes back to its middle, where the help holds the height
    if ((ROTOR() && !S.wheels && !S.off && !c.raw || QUAD()) && !K.more && !K.less && !(P && P.t) && !G0.th && S.t > (G0.thK || 0)) c.thr = go(c.thr, 0.5, 1.5);
    c.brake = !!K.brake || G0.tb || !!(P && P.b);
    if (G0.engineOff && !ROTOR()) c.thr = 0;
  }
  // ---------------- the live region for screen readers: step ticks always, warnings at most every 8 seconds
  function say(text, now) {
    const el = G0.el.live; if (!el || !text) return;
    const t0 = typeof performance !== 'undefined' ? performance.now() / 1000 : 0;
    if (!now && (text === G0.said.msg || t0 - G0.said.t < 8)) return;
    G0.said = { msg: text, t: t0 }; el.textContent = text;
  }
  // ---------------- sound (off until asked for), all made here from tones and noise: see hear() for what each part does
  function sound() {
    const A = G0.au, S = G0.S; if (!A) return;
    const on = G0.sound && !G0.paused && G0.run && S && S.mode === 'fly', now = A.ctx.currentTime, to = (p, v, k) => p.setTargetAtTime(v, now, k);
    to(A.out.gain, on ? 0.8 : 0, 0.06); if (!S) return;
    // a chirp and a soft thump as the tyres spin up at touchdown
    if (A.S !== S) { A.S = S; A.touch = S.touch || 0; }
    if ((S.touch || 0) > A.touch) { A.touch = S.touch; if (on) P.balloon ? chirp(A, 0.3, 'soft') : chirp(A, clamp(S.touchV / 30, 0.3, 1), P.float); }
    if (!on) return;
    const h = hear(S, WX[G0.wx].rain, G0.engineOff);
    const pt = P.sound.pitch || 1; to(A.e1.frequency, (32 + 60 * h.rpm) * pt, 0.1); to(A.e2.frequency, (16 + 30 * h.rpm) * pt, 0.1); to(A.eg.gain, h.eng / pt, 0.08);
    to(A.wl.frequency, h.body, 0.12); to(A.wb.frequency, h.air, 0.12); to(A.wh.gain, h.hiss, 0.12); to(A.wg.gain, h.wind, 0.12);
    to(A.sg.gain, h.shake, 0.06); to(A.tl.frequency, h.tyreF, 0.08); to(A.tg.gain, h.tyre, 0.05); to(A.rg.gain, h.rain, 0.5); to(A.hg.gain, h.horn, 0.03);
    { const b = h.beat || { g: 0, hz: 27, low: 200 }, w = h.whine || { g: 0, hz: 1300 }; to(A.bg.gain, b.g, 0.08); to(A.bo.frequency, b.hz, 0.1); to(A.bl.frequency, b.low, 0.1); to(A.tw.gain, w.g, 0.15); to(A.to.frequency, w.hz, 0.3); to(A.t2.frequency, w.hz * 1.507, 0.3); }
    // the drone: a note from each rotor; heard from where the pilot stands, it fades with the distance
    { const q = h.quad, far = G0.cam === 2 && G0.eyeNow ? len(sub(S.p, G0.eyeNow)) : 3; to(A.qg.gain, q ? q.g * Math.min(1.4, 4 / Math.max(1, far)) : 0, 0.05); to(A.ql.frequency, q ? 700 + 1500 / (1 + far / 25) : 900, 0.1); if (q) q.hz.forEach((f, i) => to(A.qo[i].frequency, f, 0.04)); }
    if (P.balloon) quiet(A, S, now);
    // the variometer: each beep sounds for the first half of its turn, and the next one starts at the pitch of the moment
    const b = h.beep || { hz: 480, rate: 0, on: 0 }, was = A.vp; A.vp = b.rate ? (A.vp + b.rate * Math.min(0.1, now - (A.vt || now))) % 1 : 0; A.vt = now;
    if (!b.rate || A.vp < was) to(A.vo.frequency, b.hz, 0.01); to(A.vg.gain, 0.05 * b.on * (A.vp < 0.5 ? 1 : 0), b.rate ? 0.008 : 0.15);
  }
  // between two burns it is so quiet that one hears the ground: a bird, a dog at the farm, and the creak of the basket
  function calls(S, rnd) {
    const h = S.p[1] - grass(S.p[0], S.p[2]), d = Math.hypot(S.p[0] - FARM.c[0], S.p[2] - FARM.c[1], h), L = [['creak', 0.5]]; if (h < 260) L.push(['bird', 1.4 * (1 - h / 300)]); if (d < 900) L.push(['dog', 1.6 * (1 - d / 1000)]);
    let q = rnd() * L.reduce((s, l) => s + l[1], 0); for (const [k, w] of L) { q -= w; if (q <= 0) return { k, g: k === 'dog' ? 0.2 * (1 - d / 950) : k === 'bird' ? 0.05 * (1 - h / 330) : 0.05 }; } return { k: 'creak', g: 0.05 };
  }
  function quiet(A, S, now) {
    if (S.flame > 0.05 || S.open > 0.3) { A.next = now + 2.5; return; } if (!A.next || A.next > now + 20) A.next = now + 3; if (now < A.next) return; A.next = now + 4 + Math.random() * 7;
    const { ctx } = A, c = calls(S, Math.random), tone = (type, f, at, len, g0) => { const t = now + 0.03 + at, o = ctx.createOscillator(), g = ctx.createGain(), l = ctx.createBiquadFilter(); l.type = 'lowpass'; l.frequency.value = c.k === 'dog' ? 900 : 6000; o.type = type; o.frequency.setValueAtTime(f[0], t); f.slice(1).forEach((v, i) => o.frequency.exponentialRampToValueAtTime(v, t + len * (i + 1) / (f.length - 1)));
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(g0, t + Math.min(0.03, len * 0.3)); g.gain.exponentialRampToValueAtTime(0.0001, t + len); o.connect(l); l.connect(g); g.connect(A.out); o.start(t); o.stop(t + len + 0.02); };
    if (c.k === 'bird') { const b = 2600 + Math.random() * 1400, n = 2 + Math.floor(Math.random() * 4); for (let i = 0; i < n; i++) tone('sine', i % 2 ? [b * 1.15, b * 0.9] : [b, b * 1.3, b * 1.05], i * 0.16, 0.12, c.g); }
    else if (c.k === 'dog') for (let i = 0; i < 2 + Math.floor(Math.random() * 2); i++) tone('sawtooth', [260, 420, 210], i * 0.42, 0.17, c.g);
    else for (let i = 0; i < 3; i++) tone('triangle', [150 + 25 * i, 210 + 30 * i], i * 0.11, 0.1, c.g);
  }
  // a place found: two soft notes going up, and a third after the last place
  function chime(last) {
    const A = G0.au; if (!A || !G0.sound) return; const { ctx } = A;
    (last ? [523, 659, 784] : [523, 784]).forEach((hz, i) => { const t = ctx.currentTime + 0.02 + i * 0.17, o = ctx.createOscillator(), g = ctx.createGain(); o.type = 'sine'; o.frequency.value = hz;
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.16, t + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.7); o.connect(g); g.connect(A.out); o.start(t); o.stop(t + 0.75); });
  }
  function chirp(A, k, wet) {
    const { ctx } = A, t = ctx.currentTime, one = (buf, type, f0, f1, g0, len) => {
      const n = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(); n.buffer = buf; f.type = type; f.Q.value = type === 'bandpass' ? 6 : 0.7;
      f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + len); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(g0, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0001, t + len);
      n.connect(f); f.connect(g); g.connect(A.out); n.start(t, Math.random()); n.stop(t + len + 0.02); };
    if (wet === 'soft') { one(A.pink, 'lowpass', 180, 70, 1.6 * k, 0.4); return; } // a basket on grass
    if (wet) { one(A.white, 'lowpass', 2600, 380, 0.8 * k, 0.75); one(A.pink, 'lowpass', 220, 80, 0.9 * k, 0.3); return; } // a splash
    one(A.white, 'bandpass', 1500, 850, 1.4 * k, 0.16); one(A.pink, 'lowpass', 160, 70, 0.9 * k, 0.22);
  }
  // three seconds of noise that loops without a seam: white, or pink (softer, as wind is)
  function noise(ctx, pink) {
    const n = Math.round(ctx.sampleRate * 3), f = Math.round(ctx.sampleRate * 0.1), x = new Float32Array(n + f), b = [0, 0, 0];
    for (let i = 0; i < n + f; i++) { const w = Math.random() * 2 - 1; if (!pink) { x[i] = w * 0.5; continue; }
      b[0] = 0.99765 * b[0] + w * 0.099046; b[1] = 0.963 * b[1] + w * 0.2965164; b[2] = 0.57 * b[2] + w * 1.0526913; x[i] = (b[0] + b[1] + b[2] + w * 0.1848) * 0.16; }
    for (let i = 0; i < f; i++) { const u = i / f; x[i] = x[i] * Math.sqrt(u) + x[n + i] * Math.sqrt(1 - u); }
    const B = ctx.createBuffer(1, n, ctx.sampleRate); B.getChannelData(0).set(x.subarray(0, n)); return B;
  }
  function audioOn(on) {
    G0.sound = !!on;
    if (on && !G0.au) {
      const AC = typeof window !== 'undefined' && (window.AudioContext || window.webkitAudioContext); if (!AC) { G0.sound = false; return; }
      const ctx = new AC(), gain = (v, to) => { const g = ctx.createGain(); g.gain.value = v; g.connect(to); return g; };
      const filt = (type, f, q, to) => { const b = ctx.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; b.connect(to); return b; };
      const osc = (type, f, to) => { const o = ctx.createOscillator(); o.type = type; o.frequency.value = f; o.connect(to); o.start(); return o; };
      // everything meets in one gain, then a compressor that keeps loud moments from crackling
      const cmp = ctx.createDynamicsCompressor(); cmp.threshold.value = -12; cmp.ratio.value = 4; cmp.connect(ctx.destination); const out = gain(0, cmp);
      const white = noise(ctx, false), pink = noise(ctx, true), loop = (buf, at, ...to) => { const n = ctx.createBufferSource(); n.buffer = buf; n.loop = true; for (const t of to) n.connect(t); n.start(0, at); return n; };
      const eg = gain(0, out), lp = filt('lowpass', 520, 0.7, eg), e1 = osc('sawtooth', 32, lp), e2 = osc('square', 16, lp);
      const hg = gain(0, out); osc('square', 470, hg);
      // the wind: a low rush and a band of hiss above it
      const wg = gain(0, out), wl = filt('lowpass', 300, 0.6, wg), wh = gain(0, wg), wb = filt('bandpass', 1000, 0.8, wh); loop(pink, 0, wl); loop(white, 1.1, wb);
      // the shaking: a deep rumble that comes and goes eleven times a second
      const sg = gain(0, out), sm = gain(0.55, sg), sl = filt('lowpass', 110, 0.9, sm); osc('sine', 11, gain(0.45, sm.gain)); loop(pink, 0.7, sl);
      const tg = gain(0, out), tl = filt('lowpass', 120, 0.8, tg); loop(pink, 1.9, tl);
      const rg = gain(0, out), rf = filt('highpass', 2600, 0.7, rg); loop(white, 0.4, rf);
      const vg = gain(0, out), vo = osc('triangle', 480, vg); // the variometer
      // the rotor: a low rush that swells each time a blade passes; and two soft, high tones for the turbines
      const bg = gain(0, out), bm = gain(0.5, bg), bl = filt('lowpass', 240, 1.1, bm), bo = osc('sine', 27, gain(0.5, bm.gain)); loop(pink, 2.3, bl);
      const tw = gain(0, out), to = osc('triangle', 1300, tw), t2 = osc('sine', 1960, gain(0.5, tw));
      const qg = gain(0, out), ql = filt('lowpass', 1600, 0.6, qg), qo = [196, 198, 194, 200].map((f) => osc('sawtooth', f, ql)); // the drone's four rotors
      G0.au = { qg, ql, qo, ctx, out, white, pink, e1, e2, eg, hg, wg, wl, wh, wb, sg, tg, tl, rg, vg, vo, bg, bl, bo, tw, to, t2, vp: 0, S: null, touch: 0 };
    }
    if (G0.au) { if (on) G0.au.ctx.resume(); else G0.au.ctx.suspend(); }
  }
  // ---------------- touch: the left stick (a ring under the thumb), the throttle slider, and hold or tap buttons
  const COARSE = !!(typeof window !== 'undefined' && window.matchMedia && matchMedia('(pointer: coarse)').matches);
  const STICK = 56; // px from the centre of the ring to full deflection
  // a button with a small name above its setting ("Flaps", "Up"), as on a cockpit switch
  function two(el, text) {
    if (!el) return; const i = text.indexOf(': '), a = text.slice(0, i), b = text.slice(i + 2); if (i < 0) { if (el.textContent !== text) el.textContent = text; return; }
    if (el.textContent === a + b && el.children.length === 2) return; el.textContent = ''; el.setAttribute('aria-label', text);
    for (const [q, st] of [[a, 'display:block;font-size:11px;font-weight:600;color:#A9B8C3;line-height:1.25'], [b, 'display:block;font-size:14px;line-height:1.25']]) { const e = document.createElement('span'); e.style.cssText = st; e.textContent = q; el.appendChild(e); }
  }
  // the balloon's own three: two large ones to hold, Burn and Vent, and Quicker time to tap
  function burnUi(E, bot, set) {
    if (!P.balloon) { if (E.bb) set(E.bb, 'display', 'none'); return; }
    if (!E.bb || !E.bb.isConnected) {
      const mk = (style) => { const b = document.createElement('button'); b.type = 'button'; b.style.cssText = 'min-height:46px;padding:8px 16px;border-radius:12px;border:1px solid rgba(255,255,255,.35);background:rgba(8,20,30,.62);color:#FFFDF8;font:700 15px Inter,system-ui,sans-serif;touch-action:none;user-select:none;-webkit-user-select:none;cursor:pointer;pointer-events:auto;' + style; return b; };
      const D = E.bb = document.createElement('div'); D.style.cssText = 'position:absolute;right:12px;display:flex;flex-direction:column;gap:10px;align-items:stretch;width:112px;pointer-events:none';
      D.append(E.bq = mk(''), E.b1 = mk('min-height:76px;background:rgba(178,84,20,.88)'), E.b2 = mk('min-height:76px')); E.box.appendChild(D);
      const hold = (b, k) => { const on = (e) => { mine(); begin(); G0[k] = true; if (e.pointerId != null) try { b.setPointerCapture(e.pointerId); } catch (x) { /* gone already */ } e.preventDefault(); }, off = () => { G0[k] = false; };
        b.addEventListener('pointerdown', on); for (const v of ['pointerup', 'pointercancel', 'lostpointercapture', 'blur']) b.addEventListener(v, off); b.addEventListener('contextmenu', (e) => e.preventDefault());
        b.addEventListener('keydown', (e) => { if (e.key === ' ' || e.key === 'Enter') on(e); }); b.addEventListener('keyup', (e) => { if (e.key === ' ' || e.key === 'Enter') off(); }); };
      hold(E.b1, 'tb1'); hold(E.b2, 'tb2'); E.bq.addEventListener('click', quickTap);
    }
    const say2 = (b, w) => { if (b.textContent !== w) b.textContent = w; }; say2(E.b1, G0.L.burn); say2(E.b2, G0.L.vent); say2(E.bq, G0.quick ? '3×' : G0.L.quick);
    set(E.bb, 'display', 'flex'); set(E.bb, 'bottom', bot);
    // on a phone Quicker time stands beside the other two, clear of the hint; on a short picture those stand side by side, clear of the icons
    { const room = G0.ui.clientHeight - parseInt(bot, 10) - (G0.icB || 0), low = room < 162, by = G0.touch || room < 222; set(E.bb, 'flexDirection', low ? 'row' : 'column'); set(E.bb, 'width', low ? '224px' : '112px'); for (const b of [E.b1, E.b2]) set(b, 'flex', low ? '1 1 0' : 'none');
      set(E.bq, 'position', by ? 'absolute' : 'static'); set(E.bq, 'bottom', by ? '0px' : 'auto'); set(E.bq, 'right', by ? (low ? '234px' : '122px') : 'auto'); set(E.bq, 'width', by ? '104px' : 'auto'); } set(E.bq, 'opacity', G0.quick || calm(G0.S, G0.ex) ? '1' : '0.45');
    set(E.b1, 'outline', G0.S.flame > 0.5 ? '3px solid #FFD27A' : 'none'); set(E.b2, 'outline', G0.S.open > 0.5 ? '3px solid #9BD3E6' : 'none');
  }
  function touchUi() {
    const E = G0.el; if (!E.box) return;
    { const d = G0.intro ? 'none' : ''; if (E.box.style.display !== d) E.box.style.display = d; } // (nothing shows through the start card)
    const desk = !G0.touch, Wd = G0.ui ? G0.ui.clientWidth : 800, SH = hudH(Wd, G0.ui ? G0.ui.clientHeight : 500), bot = desk && Wd < 1100 ? SH + 12 + 'px' : '12px', set = (el, k, v) => { if (el && el.style[k] !== v) el.style[k] = v; };
    set(E.stick, 'display', desk ? 'none' : ''); const thin = P.gear && G0.demo && Wd < 480; // (no room for four rows while the autopilot flies: its hands show the brakes and the rudder)
    set(E.brk, 'display', P.float || P.quad || P.balloon || thin ? 'none' : ''); set(E.gear, 'display', P.gear ? '' : 'none');
    if (E.gear && P.gear) { two(E.gear, G0.ctl.gear === false ? G0.L.wIn : G0.L.wOut); }
    set(E.rud, 'display', desk || thin || P.balloon ? 'none' : 'flex'); set(E.col, 'bottom', bot); set(E.thr, 'bottom', bot);
    if (E.qm) set(E.qm, 'top', (G0.touch ? SH + 10 : 10) + 'px');
    // the five buttons at the top left shrink a little on a picture too short for them
    if (E.qm && G0.ui) { const bs = E.qm.querySelectorAll(':scope > div > button'), n = bs.length, av = G0.ui.clientHeight - (G0.touch ? SH + 10 : 10) - 10, fit = n * 54 - 8 <= av, z = (fit ? 46 : Math.max(38, Math.floor((av - 5 * (n - 1)) / n))) + 'px';
      set(E.qm, 'height', av + 'px'); // (an open menu may fill this height, and scrolls beyond it)
      set(E.qm, 'gap', fit ? '8px' : '5px'); bs.forEach((b) => { set(b, 'minHeight', z); set(b, 'height', z); }); }
    const t0 = G0.touch ? SH + 10 : 10, fs = E.fsx && E.fsx.style.display !== 'none';
    // the icons at the top right: full screen, start again, pause and sound, one under the other, with the throttle below them.
    // On a short picture they stand two by two, and on a very short one all in a row, so the throttle keeps its length
    const ic = [fs && E.fsx, E.again, E.pause, E.snd].filter(Boolean);
    if (ic.length) {
      const room = (rows) => G0.ui.clientHeight - parseInt(bot, 10) - (t0 + rows * 54), rows = [ic.length, 2, 1].find((n) => room(n) >= 110) || 1, cols = Math.ceil(ic.length / rows);
      ic.forEach((el, k) => { set(el, 'top', t0 + (k % rows) * 54 + 'px'); set(el, 'right', 10 + Math.floor(k / rows) * 54 + 'px'); });
      set(E.thr, 'maxHeight', room(rows) + 'px'); G0.icB = t0 + rows * 54; G0.rm = 12 + cols * 54; if (E.qm) set(E.qm, 'right', 10 + (cols - 1) * 54 + 'px');
    }
    // the buttons stand in a column; where that would reach up into the icons and the step box, they go in two rows
    if (E.col) {
      const two = G0.ui.clientHeight - parseInt(bot, 10) - (desk ? 100 : 154) < t0 + 100;
      set(E.col, 'flexDirection', two ? 'row' : 'column'); set(E.col, 'flexWrap', two ? 'wrap' : 'nowrap'); set(E.col, 'alignItems', two ? 'center' : 'flex-end');
      set(E.col, 'justifyContent', two ? 'flex-end' : 'flex-start'); set(E.col, 'maxWidth', two ? '300px' : 'none');
    }
    burnUi(E, bot, set); set(E.thr, 'display', P.ts && !P.balloon ? '' : 'none'); set(E.flaps, 'display', P.balloon ? 'none' : ''); set(E.col, 'right', P.ts ? '78px' : '12px');
    const p = Math.round(G0.ctl.thr * 100);
    if (E.thr && E.thr.getAttribute('aria-valuenow') !== String(p)) { E.thr.setAttribute('aria-valuenow', String(p)); E.thr.setAttribute('aria-valuetext', p + ' %'); if (E.fill) E.fill.style.height = p + '%'; }
    set(E.pct, 'bottom', p < 40 ? 'calc(' + Math.max(8, p) + '% + 5px)' : '6px'); // (clear of the handle)
    if (E.pct && E.pct.textContent !== p + ' %') E.pct.textContent = p + ' %';
    if (E.go) { const g = G0.goY == null ? null : goNow(); set(E.go, 'display', g ? 'inline-flex' : 'none'); if (g) { set(E.go, 'top', G0.goY + 'px'); const w = G0.L.go[g]; if (E.go.textContent !== w) E.go.textContent = w; } }
    const fl = G0.L.flaps + ': ' + ([G0.L.up, G0.L.to, G0.L.land][G0.ctl.flaps] || '');
    two(E.flaps, P.quad ? (G0.S && G0.S.rth ? G0.L.stay : G0.L.back) : P.rotor ? (G0.S && G0.S.off ? G0.L.eOff : G0.L.eOn) : fl); set(E.flaps, 'backgroundColor', P.rotor && G0.S && G0.S.off ? 'rgb(168, 66, 20)' : 'rgba(8, 20, 30, 0.62)'); set(E.flaps && E.flaps.firstElementChild, 'color', P.rotor && G0.S && G0.S.off ? '#FFFDF8' : '#A9B8C3');
    // the middle of the helicopter's lever has a mark: there it holds the height
    if (E.thr) { if (!E.mid || !E.mid.isConnected) { E.mid = document.createElement('div'); E.mid.style.cssText = 'position:absolute;left:0;right:0;bottom:calc(50% - 2px);height:4px;background:#5BD27C;pointer-events:none'; E.thr.appendChild(E.mid); } set(E.mid, 'display', P.rotor || P.quad ? 'block' : 'none'); } set(E.brk, 'backgroundColor', G0.ctl.brake ? 'rgba(224, 123, 42, 0.88)' : 'rgba(8, 20, 30, 0.62)');
    // a long word takes two lines on a narrow picture, and where the buttons stand in two rows
    { const mw = Wd < 480 || (E.col && E.col.style.flexDirection === 'row') ? '118px' : 'none'; set(E.flaps, 'maxWidth', mw); set(E.gear, 'maxWidth', mw); }
    // pause shows two bars, and while paused an orange play sign
    if (E.pause) {
      const lb = G0.paused ? G0.L.flyOn : G0.L.pause, im = E.pause.children; set(im[0], 'display', G0.paused ? 'none' : 'block'); set(im[1], 'display', G0.paused ? 'block' : 'none');
      set(E.pause, 'backgroundColor', G0.paused ? 'rgba(224, 123, 42, 0.88)' : 'rgba(8, 20, 30, 0.62)');
      if (E.pause.getAttribute('aria-label') !== lb) { E.pause.setAttribute('aria-label', lb); E.pause.title = lb; }
    }
  }
  function wireTouch(box) {
    const cap = (el, e) => { try { el.setPointerCapture(e.pointerId); } catch (x) { /* a pointer that has already gone */ } };
    const q = (n) => box.querySelector('[data-fly-' + n + ']'), E = G0.el = { box, brk: q('brake'), gear: q('gear'), thr: q('thr'), fill: q('thrfill'), flaps: q('flaps'), pause: box.parentElement.querySelector('[data-fly-pause]'), snd: box.parentElement.querySelector('[data-fly-snd]'), live: G0.el.live, stick: q('stick'),
      rud: q('rl') && q('rl').parentElement, col: q('flaps') && q('flaps').parentElement, fsx: box.parentElement.querySelector('[data-fly-fsx]'), again: box.parentElement.querySelector('[data-fly-again]'), free: box.parentElement.querySelector('[data-fly-free]'), show: box.parentElement.querySelector('[data-fly-show]'), go: box.parentElement.querySelector('[data-fly-go]'), pct: q('thrpct'), qm: box.parentElement.querySelector('[data-fly-qm]') };
    // with a mouse, the keys go back to the picture after a click on a control
    box.addEventListener('pointerup', (e) => { if (e.pointerType === 'mouse' && G0.cv) setTimeout(() => G0.cv.focus({ preventScroll: true }), 0); });
    const zone = q('stick'), rect = () => G0.ui.getBoundingClientRect();
    if (zone) {
      zone.addEventListener('pointerdown', (e) => { begin(); const r = rect(); G0.stick = { id: e.pointerId, x0: e.clientX - r.left, y0: e.clientY - r.top, dx: 0, dy: 0 }; cap(zone, e); e.preventDefault(); });
      zone.addEventListener('pointermove', (e) => { const st = G0.stick; if (!st || st.id !== e.pointerId) return; const r = rect(); let dx = (e.clientX - r.left - st.x0) / STICK, dy = (e.clientY - r.top - st.y0) / STICK; const l = Math.hypot(dx, dy); if (l > 1) { dx /= l; dy /= l; } st.dx = dx; st.dy = dy; });
      const end = (e) => { if (G0.stick && G0.stick.id === e.pointerId) G0.stick = null; };
      zone.addEventListener('pointerup', end); zone.addEventListener('pointercancel', end);
    }
    if (E.thr) {
      const set = (e) => { const r = E.thr.getBoundingClientRect(); mine(); begin(); G0.ctl.thr = clamp(1 - (e.clientY - r.top) / r.height, 0, 1); };
      E.thr.addEventListener('pointerdown', (e) => { cap(E.thr, e); G0.th = true; set(e); e.preventDefault(); });
      for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) E.thr.addEventListener(ev, () => { G0.th = false; });
      E.thr.addEventListener('pointermove', (e) => { if (e.buttons || E.thr.hasPointerCapture(e.pointerId)) set(e); });
      E.thr.addEventListener('keydown', (e) => {
        const d = { ArrowUp: 0.1, ArrowRight: 0.1, ArrowDown: -0.1, ArrowLeft: -0.1, PageUp: 0.25, PageDown: -0.25 }[e.key];
        if (d || e.key === 'Home' || e.key === 'End') { mine(); begin(); }
        G0.thK = G0.S.t + 1.2; if (d) G0.ctl.thr = clamp(G0.ctl.thr + d, 0, 1); else if (e.key === 'Home') G0.ctl.thr = 0; else if (e.key === 'End') G0.ctl.thr = 1; else return;
        e.preventDefault();
      });
    }
    const hold = (el, on, off) => {
      if (!el) return;
      el.addEventListener('pointerdown', (e) => { on(); cap(el, e); e.preventDefault(); });
      for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(ev, off);
      el.addEventListener('keydown', (e) => { if (e.key === ' ' || e.key === 'Enter') { on(); e.preventDefault(); } });
      el.addEventListener('keyup', (e) => { if (e.key === ' ' || e.key === 'Enter') off(); });
      el.addEventListener('contextmenu', (e) => e.preventDefault());
    };
    hold(q('brake'), () => { G0.tb = true; }, () => { G0.tb = false; });
    hold(q('rl'), () => { G0.tr = -1; }, () => { G0.tr = 0; });
    hold(q('rr'), () => { G0.tr = 1; }, () => { G0.tr = 0; });
    if (E.gear) E.gear.addEventListener('click', gearTap);
    if (E.flaps) E.flaps.addEventListener('click', () => { if (P.rotor) { engines(); return; } if (P.quad) { homeTap(); return; } mine(); begin(); G0.ctl.flaps = (G0.ctl.flaps + 1) % 3; });
    if (E.go) E.go.addEventListener('click', goOn);
    if (E.pause) E.pause.addEventListener('click', () => { G0.paused = !G0.paused; if (G0.cv) G0.cv.focus({ preventScroll: true }); });
  }
  // the wind now: the exercise's own, or the weather's
  const windNow = () => (G0.ex && G0.ex.def.wind) || WX[G0.wx].wind;
  // ---------------- full screen: the picture, its instruments and touch controls fill the screen. Where the browser
  // has no full screen for a page (an iPhone), the picture fills the browser's window instead. A small button in the
  // picture leaves it, as does Esc.
  const fsEl = () => typeof document !== 'undefined' ? document.fullscreenElement || document.webkitFullscreenElement || G0.winFull || null : null;
  const fsCan = () => typeof document !== 'undefined';
  function winFull(box, on) {
    let st = document.getElementById('fly-win'); if (!st) { st = document.createElement('style'); st.id = 'fly-win'; document.head.appendChild(st); }
    // aimed at the box through its canvas: the page's re-renders would wipe an attribute set on the box itself
    st.textContent = on ? ':has(> canvas[data-fly]){position:fixed !important;inset:0 !important;z-index:9999 !important;margin:0 !important;border-radius:0 !important;width:auto !important;max-width:none !important}'
      + 'html,body{overflow:hidden !important;overscroll-behavior:none}' : '';
    G0.winFull = on ? box : null; fsChanged();
  }
  function fullscreen(on) {
    const box = G0.cv && G0.cv.parentElement; if (!box) return;
    if (on == null) on = fsEl() !== box;
    if (!on && G0.winFull) { winFull(box, false); return; }
    if (on && !box.requestFullscreen && !box.webkitRequestFullscreen) { winFull(box, true); G0.cv.focus(); return; }
    if (on) {
      const go2 = box.requestFullscreen ? box.requestFullscreen({ navigationUI: 'hide' }) : box.webkitRequestFullscreen && box.webkitRequestFullscreen();
      Promise.resolve(go2).then(() => { if (G0.touch && screen.orientation && screen.orientation.lock) screen.orientation.lock('landscape').catch(() => {}); G0.cv.focus(); }).catch(() => {});
    } else if (fsEl()) { (document.exitFullscreen || document.webkitExitFullscreen).call(document); }
  }
  function fsChanged() {
    const on = !!fsEl() && fsEl() === (G0.cv && G0.cv.parentElement);
    if (!on) flyH('');
    if (G0.onFs) G0.onFs(on);
  }
  if (typeof document !== 'undefined') { document.addEventListener('fullscreenchange', fsChanged); document.addEventListener('webkitfullscreenchange', fsChanged); }
  function leave() { G0.ex = null; G0.demo = false; G0.tick = 0; G0.ctl.auto = true; G0.engineOff = !P.ts; }
  // what the button in the middle does: after a stop, try again; after the last step of an exercise, the next one
  const goNow = () => { const X = G0.ex; return G0.S && G0.S.mode === 'stopped' ? (X && X.found && X.i && !X.done ? 'back' : 'again') : X && X.found ? (X.done && cardOf(X, G0.S) < 0 ? (G0.demo ? 'try' : 'on') : null) : X && X.done ? (G0.demo || X.shown ? 'try' : 'next') : null; };
  function goOn() {
    const g = goNow(), X = G0.ex; if (!g) return;
    if (g === 'on') exercise(null); else if (g === 'next') exercise(P.ex[(P.ex.findIndex((e) => e.id === X.id) + 1) % P.ex.length].id); else restart();
    if (G0.cv) G0.cv.focus({ preventScroll: true });
  }
  // a glider's flight starts with a good cloud about 40 s ahead, a little to the right of its path
  function nearCloud() {
    const c = clouds().slice(0, THERMALS).reduce((a, b) => (b.s > a.s ? b : a)), at = [-1500 + 1000, 180], m = (v) => ((v % 9000) + 9000) % 9000;
    G0.cdr[0] = m(at[0] - c.x); G0.cdr[1] = m(at[1] - c.z);
  }
  function restart(anew) {
    const was = !anew && G0.S && G0.S.mode === 'stopped' && G0.ex && G0.ex.found && !G0.ex.done && G0.ex.i ? G0.ex : null; // a stopped trip goes on with the places it has
    G0.tick = 0; G0.demo = false; G0.mineT = -1e9; G0.thK = 0; G0.goHome = false; G0.quick = G0.slow = false; G0.turn = P.balloon && G0.ex && G0.ex.def.look != null ? adiff(G0.ex.def.look, P.hdg) * Math.PI / 180 : 0; G0.tilt = null; if (P.rotor || P.quad || P.balloon) G0.engineOff = false;
    if (G0.ex) { G0.ex = exNew(G0.ex.id); if (was) Object.assign(G0.ex, { found: was.found, i: was.i, shown: was.shown }); if (G0.onEx) G0.onEx(); }
    if (P.soar && G0.start === 'high') nearCloud();
    G0.S = newState(G0.start, windNow()); if (G0.ex && G0.ex.found) tripStart(G0.S, G0.ex); G0.ctl = Object.assign(G0.ctl, { pitch: 0, roll: 0, yaw: 0, thr: G0.S.lever != null ? G0.S.lever : G0.S.thr, flaps: G0.S.fl, gear: G0.S.gear !== 0 }); G0.eye = null; G0.paused = false; G0.what = { key: null, cand: null, since: 0 }; }
  // the picture's height in full screen and on a phone held sideways: set by a style rule of its own, as the page
  // redraws the canvas's own style (to the usual height) whenever a menu changes, which would clear the picture
  function flyH(hh) {
    if (G0.hh === hh || typeof document === 'undefined') return; G0.hh = hh;
    let st = document.getElementById('fly-size'); if (!st) { st = document.createElement('style'); st.id = 'fly-size'; document.head.appendChild(st); }
    st.textContent = hh ? 'canvas[data-fly]{height:' + hh + ' !important}' : '';
  }
  // another aircraft: its numbers, models and exercises take over, and a new flight starts
  function choose(id) {
    const Q = PLANES[id]; if (!Q || Q === P) return false;
    if (Q.sky) { G0.kept = { wx: G0.wx, tod: G0.tod }; if (!Q.sky.includes(G0.wx)) G0.wx = 'few'; G0.tod = 'dawn'; } else if (G0.kept) { Object.assign(G0, G0.kept); G0.kept = null; }
    P = Q.W ? Q : derive(Q); leave(); G0.exDone = P.done || (P.done = new Set()); G0.start = P.start.first || 'runway'; G0.wide = 0; G0.gaze = null; if (G0.cam >= cams() || P.quad && G0.cam > 0) G0.cam = 0;
    if (G0.gl) loadPlane(G0.gl); G0.L = labels(); restart(); if (G0.onEx) G0.onEx(); return true;
  }
  // links: #fly/turn is the trainer's exercise, #fly/<aircraft> another aircraft and #fly/<aircraft>/<exercise> one of its own
  function fromLink(a, b) {
    const own = a !== 'trainer' && Object.prototype.hasOwnProperty.call(PLANES, a || '') && (!PLANES[a].soon || /flydebug/.test(QS)), plane = own ? a : 'trainer', e = own || a === 'trainer' ? b : a;
    return { plane, ex: PLANES[plane].ex.some((x) => x.id === e) || tripsOf(PLANES[plane]).some((x) => x.id === e) ? e : null };
  }
  const toLink = (plane, ex) => '#fly' + (plane && plane !== 'trainer' ? '/' + plane : '') + (ex ? '/' + ex : '');
  function exercise(id) {
    const d = id && exOf(id), was = G0.ex, S = G0.S; leave(); if (d) G0.intro = false;
    // leaving an exercise in the air: the flight goes on from where it is, in the weather's own wind
    if (!d && was && S && S.mode === 'fly') {
      S.trip = false;
      if (was.def.wind) { const W = WX[G0.wx].wind; S.wold = S.wind; S.wind = W ? Object.assign({ gust: 0 }, W) : null; S.wt0 = S.t; }
      if (G0.onEx) G0.onEx(); return;
    }
    if (d) { G0.start = d.start; G0.ex = exNew(id); G0.ctl.auto = d.auto !== false; G0.engineOff = d.engine === false || !P.ts; if (d.wx) G0.wx = d.wx; if (d.tod) G0.tod = d.tod; }
    restart(true); if (G0.onEx) G0.onEx();
  }
  function frame(t) {
    if (!G0.cv || !G0.cv.isConnected || (typeof document !== 'undefined' && document.hidden) || G0.offscreen) { G0.run = false; sound(); return; }
    const dt = Math.min(0.1, Math.max(0, (t - G0.t0) / 1000)); G0.t0 = t;
    pad(dt);
    if (!G0.paused) {
      controls(dt); if (G0.intro && (P.quad ? G0.ctl.thr > 0.6 : G0.ctl.thr > 0.05)) begin(); advance(G0.S, G0.demo && !STILLS() ? G0.ctl : (s) => steady(s, G0.ctl), dt * pace());
      const X = G0.ex;
      if (X && exCheck(X, G0.S, G0.ctl)) {
        G0.tick = performance.now(); if (X.found) chime(X.done);
        if (X.done && !X.shown) G0.exDone.add(X.id);
        const T = G0.exText; if (T && X.found) say(T.names[X.card.k] + '. ' + T.cards[X.card.k] + (X.done ? ' ' + T.done : ''), true); else if (T) say(X.done ? (G0.demo ? T.shown : T.done) : T.next + ' ' + T.steps[X.i], true);
        if (G0.onEx) G0.onEx();
      }
      // a card that has been up long enough goes, and the page's buttons follow
      if (X && X.card && cardOf(X, G0.S) < 0) closeCard();
    }
    else if (G0.stick) G0.stick = null;
    sound();
    draw(dt); requestAnimationFrame(frame);
  }
  function go() { if (!G0.run && G0.cv && !(typeof document !== 'undefined' && document.hidden)) { G0.run = true; G0.t0 = performance.now(); requestAnimationFrame(frame); } }
  if (typeof document !== 'undefined') document.addEventListener('visibilitychange', go);
  function mount(cv, ui) {
    G0.cv = cv; G0.ui = ui; G0.gl = setup(cv); G0.L = labels();
    G0.intro = !G0.ex && !(G0.S && G0.S.t > 3 && G0.S.mode === 'fly'); if (!G0.S || G0.intro) restart();
    cv.addEventListener('keydown', (e) => onKey(e, true)); cv.addEventListener('keyup', (e) => onKey(e, false));
    cv.addEventListener('blur', () => { G0.keys = {}; });
    // in the balloon, dragging the picture looks round
    { let last = null; const end = () => { last = null; }; cv.addEventListener('pointerdown', (e) => { if (P.balloon && e.pointerType === 'mouse') { last = [e.clientX, e.clientY]; try { cv.setPointerCapture(e.pointerId); } catch (x) { /* gone already */ } } });
      cv.addEventListener('pointermove', (e) => { if (!last || !P.balloon) return; G0.turn = (G0.turn || 0) - (e.clientX - last[0]) * 0.005; if (G0.cam === 1) G0.tilt = clamp((G0.tilt == null ? -0.3 : G0.tilt) + (e.clientY - last[1]) * 0.004, -1.1, 1.35); last = [e.clientX, e.clientY]; }); for (const v of ['pointerup', 'pointercancel', 'lostpointercapture']) cv.addEventListener(v, end); }
    cv.addEventListener('pointerdown', (e) => { cv.focus(); if (e.pointerType === 'touch') setTouch(true); });
    if (COARSE) setTouch(true);
    // the live region sits outside the app's markup, so the app's re-renders leave its words alone
    let live = document.getElementById('fly-live');
    if (!live) { live = document.createElement('div'); live.id = 'fly-live'; live.setAttribute('aria-live', 'polite'); live.style.cssText = 'position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap'; document.body.appendChild(live); }
    G0.el.live = live;
    // scrolled out of sight, the game stops drawing (and so stops using the battery) until it comes back into view
    if (typeof IntersectionObserver !== 'undefined') { if (G0.io) G0.io.disconnect(); G0.io = new IntersectionObserver((es) => { G0.offscreen = !es[es.length - 1].isIntersecting; if (!G0.offscreen) go(); }); G0.io.observe(cv); }
    const box = cv.parentElement && cv.parentElement.querySelector('[data-fly-touch]'); if (box) wireTouch(box);
    const fx = cv.parentElement && cv.parentElement.querySelector('[data-fly-fsx]'); if (fx) fx.addEventListener('click', () => fullscreen());
    go();
  }
  return {
    sim,
    planeMesh, planeHD, cockpitMesh, scenery, meshH, trees, worldMesh, drift: (S, dt) => { driftClouds(S, dt); return G0.cdr; }, FS, // for tests
    // After each render: start the game on the page's canvas, or let it stop when the canvas is gone.
    sync() {
      const cv = typeof document !== 'undefined' && document.querySelector('canvas[data-fly]');
      if (!cv) { G0.cv = null; const lv = typeof document !== 'undefined' && document.getElementById('fly-live'); if (lv) lv.textContent = ''; return; }
      if (cv !== G0.cv) mount(cv, document.querySelector('canvas[data-fly-ui]'));
      G0.L = labels(); go();
    },
    intro: () => G0.intro, begin,
    // the aircraft: choose one, which is flown now, and the ones there are
    plane: choose, fromLink, toLink, planeNow: () => P.id, startNow: () => G0.start, planes: () => Object.keys(PLANES).filter((k) => !PLANES[k].soon), PLANES,
    restart(where) { begin(); if (where) { G0.start = where; const was = !!G0.ex; leave(); if (was && G0.onEx) G0.onEx(); } restart(); },
    // exercises: start one (or null for free flight), its progress, and the words for the canvas and the live region
    exercise, closeCard, trips: () => tripsOf(P), allTrips: () => Object.keys(PLANES).flatMap((k) => tripsOf(PLANES[k]).map((x) => ({ plane: k, id: x.id }))),
    // the autopilot shows the exercise (true), or the user flies it from the beginning (false)
    show: showMe,
    progress: () => G0.ex && { id: G0.ex.id, i: G0.ex.i, done: G0.ex.done, m: G0.ex.m, found: G0.ex.found, next: nextPlace(G0.ex), card: !!G0.ex.card, demo: G0.demo, shown: !!G0.ex.shown },
    finished: () => [...G0.exDone],
    texts(T) { G0.exText = T; },
    onChange(fn) { G0.onEx = fn; },
    sound(on) { audioOn(on); },
    say,
    pause(on) { G0.paused = on == null ? !G0.paused : !!on; },
    camera() { G0.cam = (G0.cam + 1) % cams(); },
    view: () => G0.cam,
    invert(on) { G0.invert = !!on; },
    quicker: quickTap, quickNow: () => !!G0.quick, // the balloon's quicker time
    // the helicopter's hover help: on unless switched off
    hoverHelp(on) { G0.raw = !on; if (G0.S) G0.S.hp = null; }, hoverHelpNow: () => !G0.raw,
    touch(on) { setTouch(!!on); }, isTouch: () => !!G0.touch,
    // the quality: 'auto', 'low', 'medium' or 'high'; and what is drawn now
    quality(q) { G0.qual = q; const i = ['low', 'medium', 'high'].indexOf(q); if (i >= 0) { G0.A.lvl = i; G0.A.low = 1; } else G0.A.r = null; },
    qualityNow: () => ({ set: G0.qual, level: ['low', 'medium', 'high'][G0.A.lvl], webgl2: !!(G0.gl && G0.gl.two) }),
    autoQ, LEVELS, // for tests
    // the weather: one of the presets; the wind changes over 8 s in flight (an exercise keeps its own wind)
    weather(id) {
      if (!WX[id] || P.sky && !P.sky.includes(id)) return; G0.wx = id; if (P.balloon) return; // (its own morning wind stays)
      const S = G0.S;
      if (S && !(G0.ex && G0.ex.def.wind)) { const W = WX[id].wind; S.wold = S.wind; S.wind = W ? Object.assign({ gust: 0 }, W) : null; S.wt0 = S.t; }
    },
    // the streaks that show the rising air: on or off, and whether they are on
    shimmer(on) { G0.shimmer = !!on; }, shimmerNow: () => G0.shimmer,
    weatherNow: () => G0.wx, WX, WX_IDS, skies: () => WX_IDS.filter((id) => !P.sky || P.sky.includes(id)),
    look(v) { G0.look = /flydebug/.test(QS) && v ? v : null; },
    // the time of day: one of TOD_IDS
    timeOfDay(id) { if (TOD[id]) G0.tod = id; }, todNow: () => G0.tod, TOD_IDS, todLight,
    // full screen: toggle it, whether the browser can, whether it is on, and a callback when it changes
    fullscreen, canFull: fsCan, isFull: () => !!fsEl() && !!G0.cv && fsEl() === G0.cv.parentElement, onFull(fn) { G0.onFs = fn; },
    state: () => G0.S && read(G0.S),
    get raw() { return G0.S; },
  };
})(typeof t === 'function' ? t : (x) => x);
