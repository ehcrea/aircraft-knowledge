// Checks the Let's fly! physics against the textbook numbers for a two-seat trainer.
// Run: node tools/tests/fly.test.mjs
import fs from 'node:fs';
import assert from 'node:assert/strict';

const src = fs.readFileSync(new URL('../game/fly.js', import.meta.url), 'utf8');
const F = new Function('t', src + '; return FLY;')((x) => x).sim;
const kt = (v) => v * 3.6 / 1.852;
let n = 0;
const near = (a, b, tol, what) => { n++; assert.ok(Math.abs(a - b) <= tol, `${what}: got ${a}, want ${b} ± ${tol}`); };
const within = (a, lo, hi, what) => { n++; assert.ok(a >= lo && a <= hi, `${what}: got ${a}, want ${lo} to ${hi}`); };
const run = (S, C, secs) => { for (let i = 0; i < secs * 120 && S.mode === 'fly'; i++) F.step(S, typeof C === 'function' ? C(S) : C); return S; };

// Stall speeds from the plane's numbers, V_S = √(2W ÷ (ρ S C_L,max)): typical of trainers
within(kt(F.vstall(0)), 45, 48, 'clean stall speed, kt');
within(kt(F.vstall(2)), 41, 44, 'full-flap stall speed, kt');
near(Math.sqrt(2 * F.P.W / (1.225 * F.P.S * F.clmax(0))), F.vstall(0), 1e-9, 'stall speed formula');

// Flown: slowing down with the engine at idle, the wing stalls within a knot or two of that speed
{
  const S = F.newState('air'); let at = null;
  run(S, (s) => { if (at === null && s.al > F.coef(s.al, 0).as) at = kt(s.V); return { thr: 0, pitch: Math.min(1, s.t / 25), auto: true }; }, 40);
  near(at, kt(F.vstall(0, 300)), 2, 'flown stall speed, kt');
}

// Sitting on the runway, the plane settles on its wheels, nearly level
{
  const S = run(F.newState('runway'), {}, 3), r = F.read(S);
  near(S.p[1], 1.12, 0.03, 'height of the centre of gravity at rest, m'); near(r.pitch * 180 / Math.PI, 0, 1.5, 'pitch at rest, °');
  n++; assert.equal(S.mode, 'fly');
}

// Hands off at the trimmed throttle, it holds about 80 kt and its height for a minute
{
  const S = F.newState('air'), h0 = S.p[1]; let lo = 1e9, hi = -1e9;
  run(S, (s) => { lo = Math.min(lo, s.p[1]); hi = Math.max(hi, s.p[1]); return { thr: s.thr, auto: true }; }, 60);
  within(hi - h0, -40, 40, 'highest, m'); within(lo - h0, -40, 40, 'lowest, m'); near(kt(S.V), 80, 8, 'hands-off speed, kt');
}

// Take-off: full throttle, raise the nose at about 52 kt; off the ground within 250–380 m, at 55–68 kt
{
  const S = F.newState('runway'); let off = null;
  run(S, (s) => { const k = kt(s.V); if (!off && !s.wheels && s.t > 2) off = [s.p[0], k]; return { thr: 1, pitch: k > 52 ? (s.wheels ? 0.7 : 0.15) : 0, auto: true }; }, 40);
  n++; assert.ok(off, 'it leaves the ground'); within(off[0], 250, 380, 'take-off roll, m'); within(off[1], 55, 68, 'lift-off speed, kt');
  n++; assert.equal(S.mode, 'fly', 'no strike after take-off');
}

// Best climb at about 67 kt, full throttle: 3–4.5 m/s (600–900 ft/min)
{
  const S = F.newState('air'), a = F.trimAlpha(34.5, 0, 300), el = (a - F.P.a0) / (a > F.P.a0 ? F.P.eUp : F.P.eDown);
  run(S, { thr: 1, pitch: el, auto: true }, 20); const h0 = S.p[1]; run(S, { thr: 1, pitch: el, auto: true }, 20);
  within((S.p[1] - h0) / 20, 3, 4.5, 'rate of climb, m/s');
}

// Engine off at the best glide angle: a glide ratio of about 9 to 10
{
  const S = F.newState('high'), cl = Math.sqrt(F.P.cd0 / F.P.k2), el = ((cl - F.P.cl0[0]) / F.P.a - F.P.a0) / F.P.eUp;
  run(S, { thr: 0, pitch: el, auto: true }, 15); const x0 = S.p[0], h0 = S.p[1]; run(S, { thr: 0, pitch: el, auto: true }, 40);
  within((S.p[0] - x0) / (h0 - S.p[1]), 8.5, 10.5, 'glide ratio');
}

// A level turn at 30° of bank and 90 kt: load factor 1/cos φ, turn rate g tan φ / V
{
  const S = F.newState('air'); S.v = [46.3, 0, 0]; S.q = F.qaxis([0, 0, 1], F.trimAlpha(46.3, 0, 300)); S.thr = 0.9;
  let a0 = null, t0 = 0;
  run(S, (s) => {
    const r = F.read(s); if (s.t > 25 && a0 === null) { a0 = Math.atan2(s.v[2], s.v[0]); t0 = s.t; }
    return { roll: Math.max(-1, Math.min(1, (Math.PI / 6 - r.bank) * 3 - s.w[0] * 0.5)), pitch: Math.max(-1, Math.min(1, 0.1 - s.v[1] * 0.3)), thr: Math.max(0, Math.min(1, 0.8 + (46.3 - s.V) * 0.2)), auto: true };
  }, 60);
  const r = F.read(S); let d = Math.atan2(S.v[2], S.v[0]) - a0; while (d < 0) d += 2 * Math.PI;
  const vh = Math.hypot(S.v[0], S.v[2]), rate = d / (S.t - t0), want = 9.81 * Math.tan(r.bank) / vh;
  near(r.bank * 180 / Math.PI, 30, 1, 'bank, °'); near(rate / want, 1, 0.03, 'turn rate ÷ g tan φ / V');
  near(S.n, 1 / Math.cos(r.bank), 0.02, 'load factor'); near(S.be * 180 / Math.PI, 0, 0.5, 'sideslip with the auto-rudder, °');
}

// A hard landing stops the plane; a gentle one does not
{
  const hard = F.newState('air'); hard.p = [100, 3, 0]; hard.v = [33, -4.5, 0]; hard.q = F.qaxis([0, 0, 1], 0.05); run(hard, { thr: 0, auto: true }, 3);
  n++; assert.equal(hard.why, 'hard');
  const soft = F.newState('air'); soft.p = [100, 1.6, 0]; soft.v = [30, -0.8, 0]; soft.q = F.qaxis([0, 0, 1], 0.07); run(soft, { thr: 0, brake: true, auto: true }, 30);
  n++; assert.equal(soft.mode, 'fly'); near(soft.V, 0, 0.5, 'stopped on the runway after braking, m/s');
}

// The fixed step: the same flight at 30, 60 and 144 frames a second ends in the same place
{
  const fly = (fps) => { const S = F.newState('runway'); for (let i = 0; i < 25 * fps; i++) F.advance(S, (s) => ({ thr: 1, pitch: kt(s.V) > 52 ? 0.5 : 0, roll: s.t > 18 ? 0.3 : 0, auto: true }), 1 / fps); return S; };
  const a = fly(30), b = fly(60), c = fly(144);
  for (const o of [b, c]) { near(Math.hypot(...a.p.map((v, i) => v - o.p[i])), 0, 0.5, 'same place at another frame rate, m'); }
}

// The "what is happening" line names the state the plane is in
{
  const is = (got, want, what) => { n++; assert.equal(got, want, what); };
  let S = run(F.newState('runway'), { thr: 0, brake: true }, 1); is(F.what(S, { thr: 0 }), 'still', 'standing still');
  run(S, { thr: 1, auto: true }, 6); is(F.what(S, { thr: 1 }), 'roll', 'take-off roll');
  run(S, { thr: 1, auto: true }, 10); is(F.what(S, { thr: 1 }), 'rotate', 'fast enough to fly');
  S = F.newState('air'); const c0 = { thr: S.thr, auto: true }; run(S, c0, 5); is(F.what(S, c0), 'level', 'hands-off level flight');
  run(S, { thr: 1, pitch: 0.1, auto: true }, 8); is(F.what(S, { thr: 1 }), 'climb', 'climbing on full power');
  S = F.newState('air'); run(S, { thr: S.thr, roll: 0.6, auto: true }, 1.2); run(S, { thr: S.thr, auto: true }, 1); is(F.what(S, { thr: S.thr }), 'bank', 'banked');
  S = F.newState('high'); run(S, { thr: 0, auto: true }, 20); is(F.what(S, { thr: 0 }), 'glide', 'gliding with the engine at idle');
  S = F.newState('air'); run(S, { thr: 0, pitch: 0.55, auto: true }, 3); is(F.what(S, { thr: 0 }), 'slow', 'slow and nose high');
}

// Every exercise can be done: a scripted pilot flies each one with ordinary control inputs, and every step ticks
// Scripted pilots: each flies one exercise with ordinary control inputs, to show it can be done.
function pilots(F) {
  const P = F.P, cl = (v, a = -1, b = 1) => Math.max(a, Math.min(b, v));
  // pitch input that holds a vertical speed: the trim angle of attack for this speed, plus a correction
  const hold = (S, vsT, k = 0.25) => {
    const r = F.read(S), a = F.trimAlpha(Math.max(S.V, 20), S.fl, S.p[1]) / Math.max(0.3, Math.cos(r.bank)), base = (a - P.a0) / (a > P.a0 ? P.eUp : P.eDown);
    return cl(base + k * (vsT - r.vs));
  };
  const speed = (S, ktT) => { const r = F.read(S), a = F.trimAlpha(Math.max(S.V, 20), S.fl, S.p[1]); return cl((a - P.a0) / (a > P.a0 ? P.eUp : P.eDown) + 0.06 * (r.kt - ktT)); };
  const level = (S) => cl(-F.read(S).bank * 3);
  return {
    takeoff: (S, X) => { const r = F.read(S); return { thr: 1, auto: true, pitch: r.ground ? (r.kt > 56 ? 0.35 : 0) : hold(S, 3) }; },
    pitch: (S, X) => { const t = S.thr;
      if (X.i === 0) return { thr: 0.6, auto: true, pitch: 0.4 };
      if (X.i === 1) return { thr: 0.6, auto: true, pitch: -0.45 };
      return { thr: 0.6, auto: true, pitch: hold(S, (300 - S.p[1]) * 0.05) }; },
    turn: (S, X) => { const r = F.read(S), thr = 0.75;
      if (X.i < 2) return { thr, auto: true, roll: cl((0.52 - r.bank) * 3), pitch: hold(S, 0) };
      return { thr, auto: true, roll: level(S), pitch: hold(S, 0) }; },
    rudder: (S, X) => { const r = F.read(S), thr = 0.75;
      if (X.i === 0) return { thr, auto: false, roll: 0.6, pitch: hold(S, 0) };
      if (X.i === 1) return { thr, auto: false, roll: -0.6, yaw: -0.6, pitch: hold(S, 0) };
      return { thr, auto: false, roll: level(S), yaw: cl(S.be * 8), pitch: hold(S, 0) }; },
    stall: (S, X) => { const r = F.read(S);
      if (X.i === 0) return { thr: 0, auto: true, pitch: hold(S, 0) };
      if (X.i === 1) return { thr: 0, auto: true, pitch: 0.9 };
      return { thr: 1, auto: true, pitch: r.kt < 58 ? -0.3 : hold(S, 2) }; },
    flaps: (S, X) => { const r = F.read(S);
      if (X.i === 0) return { thr: 0, flaps: 0, auto: true, pitch: hold(S, 0) };
      if (X.i === 1) return { thr: 1, flaps: 2, auto: true, pitch: -0.3 };
      return { thr: 0, flaps: 2, auto: true, pitch: hold(S, 0) }; },
    landing: (S, X) => { const r = F.read(S), agl = r.h;
      return { thr: agl < 6 || r.ground ? 0 : 0.45, flaps: 2, auto: true, brake: r.ground, pitch: agl < 6 ? cl((6 - agl) / 6 * 0.8, 0, 0.6) : 0 }; },
    glide: (S, X) => { const r = F.read(S), m = X.m;
      const over = S.p[0] > -400 && S.p[0] < 800 && Math.abs(S.p[2]) < 250;
      if (X.i === 0) return { thr: 0, auto: true, pitch: speed(S, 65) };
      if (X.i === 1) { if (over || m.circ) m.circ = true; return { thr: 0, auto: true, flaps: m.circ ? 2 : 0, roll: m.circ ? cl((0.55 - r.bank) * 3) : level(S), pitch: speed(S, 65) }; }
      const fin = r.hdg > 60 && r.hdg < 120 && S.p[0] < 300;
      if (fin || m.fin) m.fin = true;
      return { thr: 0, auto: true, flaps: 2, brake: r.ground, roll: m.fin ? level(S) : cl((0.55 - r.bank) * 3), pitch: r.h < 6 ? cl((6 - r.h) / 6 * 0.8, 0, 0.6) : speed(S, 62) }; },
    // fly a ground track: bank towards it, a few degrees of bank for each degree off
    xwind: (S, X) => { const r = F.read(S);
      if (r.ground) return { thr: 1, auto: true, pitch: r.kt > 56 ? 0.5 : 0 };
      if (r.h < 30) return { thr: 1, auto: true, roll: level(S), pitch: hold(S, 3) };
      return { thr: 0.75, auto: true, roll: cl((cl(-F.adiff(r.trk, 90) * 0.04, -0.3, 0.3) - r.bank) * 3), pitch: hold(S, (60 - r.h) * 0.05) }; },
    wind: (S, X) => { const r = F.read(S), to = X.i === 0 ? 90 : 270;
      return { thr: 0.7, auto: true, roll: cl((cl(F.adiff(to, r.hdg) * 0.02, -0.5, 0.5) - r.bank) * 3), pitch: hold(S, (300 - r.h) * 0.05) }; },
    mist: (S, X) => { const r = F.read(S), path = (40 - S.p[0]) * Math.tan(3 * Math.PI / 180), trkT = 90 - cl(S.p[2] * 0.15, -25, 25);
      if (r.ground || r.h < 6 || X.m.fl) { X.m.fl = true; return { thr: 0, flaps: 2, auto: true, brake: r.ground, roll: level(S), yaw: cl(F.adiff(90 - cl(S.p[2] * 0.5, -10, 10), r.hdg) * 0.15), pitch: r.ground ? 0.5 : hold(S, -Math.max(0.3, r.h * 0.3)) }; }
      return { thr: cl(0.45 + (65 - r.kt) * 0.05, 0, 1), flaps: 2, auto: true, roll: cl((cl(F.adiff(trkT, r.trk) * 0.03, -0.35, 0.35) - r.bank) * 3),
        pitch: hold(S, -r.gs * F.KT * Math.tan(3 * Math.PI / 180) + (path - r.h) * 0.08) }; },
  };
}
{
  const PL = pilots(F);
  for (const e of F.EX) {
    const S = F.newState(e.start, e.wind), X = F.exNew(e.id);
    for (let i = 0; i < 120 * 400 && S.mode === 'fly' && !X.done; i++) { const C = PL[e.id](S, X); if (e.engine === false) C.thr = 0; if (e.auto === false) C.auto = false; F.step(S, C); F.exCheck(X, S, C); }
    n++; assert.ok(X.done, 'exercise ' + e.id + ' stopped at step ' + (X.i + 1) + ' (' + S.mode + ' ' + S.why + ')');
    if (e.id === 'wind') { n++; assert.ok(X.m.gb - X.m.ga > 30, 'the tailwind adds ground speed: ' + X.m.ga.toFixed(0) + ' kt into the wind, ' + X.m.gb.toFixed(0) + ' kt with it behind'); }
    if (e.id === 'flaps') { n++; assert.ok(X.m.v0 - X.m.v1 > 3, 'flaps lower the stall warning speed: ' + X.m.v0.toFixed(1) + ' kt clean, ' + X.m.v1.toFixed(1) + ' kt with flaps'); }
  }
  // and doing nothing does not tick a step it shouldn't
  const S = F.newState('air'), X = F.exNew('turn'); for (let i = 0; i < 120 * 30; i++) { const C = { thr: S.thr, auto: true }; F.step(S, C); F.exCheck(X, S, C); }
  n++; assert.equal(X.i, 0, 'hands off ticks nothing in the turn exercise');
}

// The trainer's control surfaces move the right way: the trailing edge of each, turned as the game turns it
{
  const H3D = new Function(fs.readFileSync(new URL('../models/model3d.js', import.meta.url), 'utf8') + '; return H3D;')();
  const FLY = new Function('H3D', 't', src + '; return FLY;')(H3D, (x) => x), m = FLY.planeHD().tri, NF = 19;
  // the game's detailed trainer is the parts viewer's in size: length, span and height within 3 % (the old one's beacon lamp stands a little higher)
  const ext = (a) => { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < a.length; i += NF) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], a[i + k]); hi[k] = Math.max(hi[k], a[i + k]); } return hi.map((v, k) => v - lo[k]); };
  const eo = ext(FLY.planeMesh(H3D.geometry('trainer')).tri), eh = ext(m);
  // the 3D cockpit stays inside the cabin: no wider than the fuselage, between the seats' backs and the firewall
  { const ck = FLY.cockpitMesh(); n++; assert.ok(ck.length / NF > 300, 'cockpit has a cabin');
    for (let i = 0; i < ck.length; i += NF) { const x = ck[i] * 107 + 705, z = Math.abs(ck[i + 2]) * 107; if (z > 56.01 || x < 599.9 || x > 796) { n++; assert.fail(`cockpit point outside the cabin: x ${x.toFixed(1)}, z ${z.toFixed(1)}`); } } }
  for (const [k, what] of [[0, 'length'], [1, 'height'], [2, 'span']]) near(eh[k] / eo[k], 1, 0.03, 'detailed trainer, ' + what);
  n++; assert.ok(m.length / NF > 20000 && m.length / NF < 120000, 'detailed trainer: ' + m.length / NF + ' corners');
  const rt = (v, k, a) => { const c = Math.cos(a), s = Math.sin(a), d = k[0] * v[0] + k[1] * v[1] + k[2] * v[2], cr = [k[1] * v[2] - k[2] * v[1], k[2] * v[0] - k[0] * v[2], k[0] * v[1] - k[1] * v[0]]; return v.map((x, i) => x * c + cr[i] * s + k[i] * d * (1 - c)); };
  // the game's deflections for nose up, roll right, yaw right and flaps down (see draw())
  const ang = { 1: -0.38, 2: 0.33, 3: 0.45, 4: 0.28 * 2 }, te = {};
  for (let i = 0; i < m.length / NF; i++) {
    const o = i * NF, ch = m[o + 12]; if (!ang[ch]) continue;
    const p = [m[o], m[o + 1], m[o + 2]], hp = [m[o + 13], m[o + 14], m[o + 15]], ha = [m[o + 16], m[o + 17], m[o + 18]];
    const d = rt(p.map((x, k) => x - hp[k]), ha, ang[ch]).map((v, j) => v + hp[j] - p[j]), key = ch + (p[2] < 0 ? 'L' : 'R'), back = hp[0] - p[0];
    if (!te[key] || back > te[key].back) te[key] = { back, d };
  }
  const moves = (key, axis, sign, what) => { n++; assert.ok(te[key] && Math.sign(te[key].d[axis]) === sign && Math.abs(te[key].d[axis]) > 0.05, what + ': ' + JSON.stringify(te[key])); };
  moves('1L', 1, 1, 'nose up: elevator up (left)'); moves('1R', 1, 1, 'nose up: elevator up (right)');
  moves('2L', 1, -1, 'roll right: left aileron down'); moves('2R', 1, 1, 'roll right: right aileron up');
  moves('3L', 2, 1, 'yaw right: rudder to the right'); moves('4L', 1, -1, 'flaps down (left)'); moves('4R', 1, -1, 'flaps down (right)');
}

// The wind. No wind at all, and a wind of 0 kt, fly the very same flight
{
  const a = run(F.newState('runway'), (S) => ({ thr: 1, auto: true, pitch: F.read(S).kt > 56 ? 0.5 : 0 }), 40);
  const b = run(F.newState('runway', { from: 90, kt: 0 }), (S) => ({ thr: 1, auto: true, pitch: F.read(S).kt > 56 ? 0.5 : 0 }), 40);
  n++; assert.deepEqual(b.p, a.p, 'a calm wind changes nothing');
}
// A 10 kt headwind shortens the take-off roll about as (1 − w ÷ V_lift-off)², w being the wind at the wheels' height
{
  const roll = (wind) => { const S = F.newState('runway', wind); let x = null, v = 0;
    run(S, (s) => { const r = F.read(s); if (x === null && !r.ground && s.t > 1) { x = s.p[0]; v = s.V; } return { thr: 1, auto: true, pitch: r.ground ? (r.kt > 56 ? 0.5 : 0) : 0.15 }; }, 40); return { x, v }; };
  const calm = roll(null), head = roll({ from: 90, kt: 10 }), tail = roll({ from: 270, kt: 5 }), w = 10 * F.KT * Math.pow(1.2 / 10, 0.15);
  near(head.x / calm.x, Math.pow(1 - w / calm.v, 2), 0.06, 'headwind take-off roll, share of the calm one');
  n++; assert.ok(tail.x > calm.x * 1.05, 'a tailwind lengthens the roll: ' + tail.x.toFixed(0) + ' m against ' + calm.x.toFixed(0) + ' m');
}
// In a crosswind, wings level, the plane drifts by atan(w ÷ V); to hold a track it must head into the wind by the
// wind correction angle of the wind triangle, the PHYS.wind formula of the navigation lesson: asin(w sin θ ÷ V)
{
  const S = run(F.newState('air', { from: 360, kt: 10 }), (s) => ({ thr: s.thr, auto: true, roll: -F.read(s).bank * 3 }), 30);
  const r = F.read(S), w = Math.hypot(S.wv[0], S.wv[2]);
  near(F.adiff(r.trk, r.hdg), Math.atan2(w, S.V) * 180 / Math.PI, 0.3, 'drift angle in a crosswind, °');
  const T = run(F.newState('air', { from: 360, kt: 10 }), (s) => { const q = F.read(s); return { thr: s.thr, auto: true, roll: Math.max(-1, Math.min(1, (Math.max(-0.3, Math.min(0.3, -F.adiff(q.trk, 90) * 0.04)) - q.bank) * 3)) }; }, 60);
  const q = F.read(T), wc = Math.hypot(T.wv[0], T.wv[2]), wca = Math.asin(wc * Math.sin((0 - 90) * Math.PI / 180) / T.V) * 180 / Math.PI;
  near(q.trk, 90, 0.5, 'the track held, °'); near(F.adiff(q.hdg, 90), wca, 0.6, 'heading into the wind by the wind correction angle, °');
  near(q.gs, Math.sqrt(T.V * T.V - wc * wc) / F.KT, 1.5, 'ground speed, kt');
}
// The wind is weaker near the ground, and gusts change the airspeed without upsetting the plane
{
  const S = F.newState('air', { from: 90, kt: 10 });
  near(Math.hypot(...F.windAt(S, 10)) / F.KT, 10, 1e-9, 'wind at 10 m, kt'); near(Math.hypot(...F.windAt(S, 300)) / F.KT, 10 * Math.pow(30, 0.15), 1e-9, 'wind at 300 m, kt');
  near(Math.hypot(...F.windAt(S, 2000)), Math.hypot(...F.windAt(S, 300)), 1e-9, 'the same above 300 m');
  const G = F.newState('air', { from: 90, kt: 12, gust: 10 }); let lo = 1e9, hi = -1e9;
  run(G, (s) => { if (s.t > 10) { lo = Math.min(lo, kt(s.V)); hi = Math.max(hi, kt(s.V)); } return { thr: s.thr, auto: true, roll: -F.read(s).bank * 3 }; }, 60);
  within(hi - lo, 10, 35, 'gusts: airspeed range, kt'); n++; assert.equal(G.mode, 'fly');
}
// On the ground in a crosswind, the auto-rudder keeps the take-off roll on the runway
for (const wind of [{ from: 360, kt: 10 }, { from: 180, kt: 15, gust: 8 }]) {
  const S = F.newState('runway', wind); let z = 0;
  run(S, (s) => { const r = F.read(s); if (r.ground) z = Math.max(z, Math.abs(s.p[2])); return { thr: 1, auto: true, pitch: r.ground ? (r.kt > 56 ? 0.5 : 0) : 0.15 }; }, 30);
  within(z, 0, 8, 'crosswind take-off roll, furthest from the centre line, m');
}
// the "what is happening" line speaks of the crosswind
{
  const S = run(F.newState('air', { from: 360, kt: 10 }), (s) => ({ thr: s.thr, auto: true }), 3); S.p[1] = 100;
  n++; assert.equal(F.what(S, { thr: S.thr }), 'xaL', 'wind from the left, low down');
}

// Auto quality: steps down after 2 s of slow frames, to a lower resolution on Low, and up only once a visit
{
  const H3D = new Function(fs.readFileSync(new URL('../models/model3d.js', import.meta.url), 'utf8') + '; return H3D;')();
  const FLY = new Function('H3D', 't', src + '; return FLY;')(H3D, (x) => x), run = (A, ft, secs) => { A.ft = ft; for (let i = 0; i < secs * 60; i++) FLY.autoQ(A, 1 / 60); return A; };
  const A = { lvl: 2, low: 1, slow: 0, fast: 0, up: false, ft: 0 };
  run(A, 0.016, 30); n++; assert.equal(A.lvl, 2, 'steady 60 fps keeps High');
  run(A, 0.025, 1.5); n++; assert.equal(A.lvl, 2, 'a short slow spell changes nothing');
  run(A, 0.025, 2.2); n++; assert.equal(A.lvl, 1, 'slow for 2 s: down to Medium');
  run(A, 0.025, 4.5); n++; assert.equal(A.lvl, 0, 'still slow: down to Low');
  run(A, 0.025, 2.2); n++; assert.equal(A.low, 0.75, 'still slow on Low: a lower resolution');
  run(A, 0.008, 10.5); n++; assert.equal(A.lvl, 1, 'fast for 10 s: up one level');
  run(A, 0.008, 30); n++; assert.equal(A.lvl, 1, 'but only once a visit');
  n++; assert.ok(FLY.LEVELS.every((L, i) => !i || (L.res >= FLY.LEVELS[i - 1].res && L.trees > FLY.LEVELS[i - 1].trees)), 'each level draws at least as much as the one below');
}


// The time of day: midday is the game's first light; a low sun is dimmer and redder; the night has stars and lamps
{
  const M = F.todLight('midday'), D = F.todLight('dusk'), N = F.todLight('night'), Mo = F.todLight('morning');
  for (const k of ['sc', 'zt', 'ht', 'at']) for (const x of M[k]) near(x, 1, 1e-9, 'midday ' + k);
  near(M.tod.reduce((a, b) => a + b, 0), 0, 1e-9, 'midday: no glow, stars or lamps');
  n++; assert.ok(D.sc[0] > D.sc[1] && D.sc[1] > D.sc[2], 'a low sun is red more than green more than blue');
  n++; assert.ok(D.sc[2] < 0.1 && Mo.sc[2] > 0.6, 'at dusk almost no blue gets through; in the morning most does');
  n++; assert.ok(D.ht[1] < M.ht[1] && Mo.ht[1] < M.ht[1], 'the sky is darker when the sun is low');
  within(D.sun[1], 0.02, 0.05, 'the sun at dusk, height');
  n++; assert.ok(D.sun[0] < 0 && F.todLight('dawn').sun[0] > 0, 'the sun sets in the west and rises in the east');
  near(N.tod[1], 1, 0, 'stars at night'); near(N.tod[3], 1, 0, 'lamps on at night'); near(N.sunK, 0, 0, 'no sunlight at night');
}
// The second airfield, 8 km to the north-east: its runway 04/22 lies on flat ground, among the hills
{
  const a = 40 * Math.PI / 180, d = [Math.sin(a), -Math.cos(a)];
  for (const u of [-560, -300, 0, 300, 560]) for (const v of [-20, 0, 20]) near(F.ground(6800 + d[0] * u - d[1] * v, -4600 + d[1] * u + d[0] * v), 0, 1e-6, `second field flat at ${u}, ${v}`);
  within(F.ground(6800 - 2000, -4600 + 1500), 1, 300, 'hills around the second field');
}

// the scenery: a lake with water over its bed, a village on gentle ground, roads and a river clear of the runways
{
  const FLY = new Function('t', src + '; return FLY;')((x) => x), F = FLY.sim, SC = FLY.scenery(), dP = (x, z, P) => Math.min(...P.slice(0, -1).map(([ax, az], i) => { const [bx, bz] = P[i + 1], ex = bx - ax, ez = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez))); return Math.hypot(x - ax - t * ex, z - az - t * ez); }));
  for (const [u, v] of [[0, 0], [250, 0], [-250, 0], [0, 250], [0, -250]]) within(FLY.meshH(-400 + u, 2900 + v), -4.01, -1, `lake bed below the water at ${u}, ${v}`);
  within(F.ground(-400 + 900, 2900), 1, 300, 'the lake has banks');
  within(SC.houses.length, 30, 120, 'houses in the village');
  n++; assert.ok(SC.houses.every((H) => Math.min(...SC.roads.map((P) => dP(H.x, H.z, P))) > 9), 'no house stands on a road');
  n++; assert.ok(SC.houses.every((H) => Math.abs(FLY.meshH(H.x + 6, H.z) - FLY.meshH(H.x - 6, H.z)) < 3), 'houses stand on gentle ground');
  n++; assert.ok(SC.river.every(([x, z]) => Math.hypot(x - 390, z) > 1400 && Math.hypot(x - 6800, z + 4600) > 1400), 'the river keeps clear of both airfields');
  n++; assert.ok(SC.river.length > 40, 'the river runs out into the plain');
  const R2 = { c: [6800, -4600], d: [Math.sin(40 * Math.PI / 180), -Math.cos(40 * Math.PI / 180)] };
  n++; assert.ok(SC.roads.every((P) => P.every(([x, z]) => Math.abs(z) > 20 || x < -460 || x > 1240) && P.every(([x, z]) => { const ex = x - R2.c[0], ez = z - R2.c[1], al = Math.abs(ex * R2.d[0] + ez * R2.d[1]), ac = Math.abs(-ex * R2.d[1] + ez * R2.d[0]); return al > 560 || ac > 20; })), 'no road crosses a runway');
}

// The approach: the 3° path, the four lights, and which side the centre line is on
{
  const at = (x, h, z = 0) => { const S = F.newState('final'); S.p = [x, h, z]; return F.approach(S); }, is = (a, b, w) => { n++; assert.equal(a, b, w); };
  const A = F.approach(F.newState('final'));
  is(A.id, '09', 'the final approach is to runway 09'); is(A.say, 'on', 'it starts on the path'); is(A.white.filter(Boolean).length, 2, 'two white, two red');
  within(A.ang, 2.83, 3.17, 'the angle of the path'); near(A.d, 2740, 1, 'the distance to the aiming point');
  const h = (deg, x = -2000) => (40 - x) * Math.tan(deg * Math.PI / 180);
  for (const [deg, w, say] of [[2, 0, 'lo'], [2.7, 1, 'on'], [3, 2, 'on'], [3.3, 3, 'on'], [4, 4, 'hi']]) { const a = at(-2000, h(deg)); is(a.white.filter(Boolean).length, w, `${w} white at ${deg}°`); is(a.say, say, `${say} at ${deg}°`); }
  is(at(-2000, h(3), 200).say, 'L', 'right of the centre line: it is to the left'); is(at(-2000, h(3), -200).say, 'R', 'and the other way round');
  is(F.approach(F.newState('air')), null, 'nothing to say high above the field'); is(F.approach(F.newState('runway')), null, 'nor on the ground');
  is(at(1500, 100), null, 'nor flying away from the runway'); is(at(-2000, h(3), 1500), null, 'nor far to the side');
  // the other runway, from the north-east: 22
  const a = 40 * Math.PI / 180, dir = [Math.sin(a), -Math.cos(a)], S = F.newState('final'), k = 450 + 2000; S.p = [6800 + dir[0] * k, 105, -4600 + dir[1] * k]; S.v = [-dir[0] * 33, -1.7, -dir[1] * 33];
  const B = F.approach(S); is(B && B.id, '22', 'the approach to 22'); near(B.lat, 0, 0.5, 'on its centre line'); near(B.d, 2000, 1, 'at its distance');
}

// The scenery: clear ground under each approach, woods where the shader paints them, clouds that go with the wind
{
  const FLY = new Function('t', src + '; return FLY;')((x) => x), F = FLY.sim;
  for (const [c, hdg, len, ids] of [[[390, 0], 90, 900, ['09', '27']], [[6800, -4600], 40, 1100, ['04', '22']]]) for (const e of [0, 1]) {
    const a = (hdg + 180 * e) * Math.PI / 180, d = [Math.sin(a), -Math.cos(a)]; let low = 1e9;
    for (let s = 300; s <= 5000; s += 50) for (const v of [-100, 0, 100]) { const k = -len / 2 - s; low = Math.min(low, s * Math.tan(3 * Math.PI / 180) - FLY.meshH(c[0] + d[0] * k - d[1] * v, c[1] + d[1] * k + d[0] * v)); }
    within(low, 8, 400, `the ground stays below the path to runway ${ids[e]}`);
  }
  const T = FLY.trees(), inW = T.filter((x) => F.woods(x.x, x.z) > 0.8).length / T.length;
  n++; assert.equal(T.length, 4200, 'as many trees as the High level draws'); within(inW, 0.6, 0.9, 'most trees stand in the woods');
  n++; assert.ok(T.every((x) => Math.hypot(x.x + 400, x.z - 2900) > 460 && !(x.x > -760 && x.x < 1360 && Math.abs(x.z) < 330)), 'no tree in the lake or on the airfield');
  // the shader's copy of the woods gives the same numbers
  const g = FLY.FS.match(/float wd\(vec2 p\)\{return (.*?);\}/)[1].replace(/p\.x/g, 'x').replace(/p\.y/g, 'z').replace(/sin/g, 'Math.sin'), wd = new Function('x', 'z', 'return ' + g);
  for (const [x, z] of [[0, 0], [1234, -2345], [-4000, 3100]]) near(wd(x, z), F.woods(x, z), 1e-9, `the same woods in the shader at ${x}, ${z}`);
  const S = F.newState('air'); S.wind = { from: 270, kt: 20, gust: 0 }; S.wold = null; S.wt0 = S.t - 60;
  const D0 = [...FLY.drift(S, 0)], D = FLY.drift(S, 10); within(D[0] - D0[0], 103, 250, 'a west wind carries the clouds east'); near(D[1], D0[1], 0.01, 'and not north or south');
}

// What one hears, and the shake near the stall
{
  const F = new Function('t', src + '; return FLY;')((x) => x).sim, ok = (v, w) => { n++; assert.ok(v, w); };
  const S = F.newState('air'); F.step(S, { thr: S.thr, auto: true }); const a = F.hear(S, 0, false);
  ok(F.buffet(S) === 0 && a.shake === 0 && a.horn === 0, 'no shaking in level flight'); ok(a.tyre === 0 && a.rain === 0, 'no tyres in the air, no rain in clear weather');
  const fast = F.hear(Object.assign({}, S, { V: S.V + 15 }), 0, false), slip = F.hear(Object.assign({}, S, { be: 0.2 }), 0, false);
  ok(fast.wind > a.wind * 1.3 && fast.body > a.body && fast.hiss > a.hiss, 'faster air is louder and brighter'); ok(slip.wind > a.wind, 'a sideslip is louder');
  ok(F.hear(S, 1, false).rain > 0, 'rain is heard'); ok(F.hear(S, 0, true).eng < a.eng / 4, 'with the engine off, the wind is what is left');
  // pulling back with the engine idle: the horn comes first, then the shaking
  let horn = 0, shake = 0; for (let i = 0; i < 60 / F.STEP && !shake; i++) { F.step(S, { pitch: 0.9, thr: 0, auto: true }); if (S.stall && !horn) horn = S.t; if (F.buffet(S) > 0.5) shake = S.t; }
  ok(horn > 0 && shake >= horn, 'the stall horn, then the shaking');
  const G = F.newState('runway'); for (let i = 0; i < 2 / F.STEP; i++) F.step(G, { thr: 0, auto: true }); ok(!G.touch && F.hear(G, 0, false).tyre < 0.01, 'standing still: no touchdown, no tyre noise');
  // dropped gently onto the runway: one touchdown
  const D = F.newState('runway'); D.p = [100, 1.5, 0]; D.v = [26, -0.6, 0]; D.flown = true; D.air = 1; for (let i = 0; i < 0.6 / F.STEP; i++) F.step(D, { thr: 0, auto: true }); ok(D.mode === 'fly' && D.touch === 1, 'one touchdown'); ok(F.hear(D, 0, false).tyre > 0.1, 'and the tyres are heard');
}

console.log(`fly: ${n} checks passed`);
