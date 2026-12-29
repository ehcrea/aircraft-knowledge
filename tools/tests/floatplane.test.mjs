// Checks the floatplane in Let's fly!: floating, the hump, taking off from the lake, landing on it, and what stops a flight.
// Run: node tools/tests/floatplane.test.mjs
import fs from 'node:fs';
import assert from 'node:assert/strict';

const src = fs.readFileSync(new URL('../game/fly.js', import.meta.url), 'utf8');
const FL = new Function('t', src + '; return FLY;')((x) => x), F = FL.sim; FL.plane('floatplane');
const kt = (v) => v * 3600 / 1852, deg = (a) => a * 180 / Math.PI;
let n = 0;
const ok = (v, w) => { n++; assert.ok(v, w); };
const near = (a, b, tol, w) => { n++; assert.ok(Math.abs(a - b) <= tol, `${w}: got ${a}, want ${b} ± ${tol}`); };
const within = (a, lo, hi, w) => { n++; assert.ok(a >= lo && a <= hi, `${w}: got ${a}, want ${lo} to ${hi}`); };
const L = F.LANE, along = (S) => (S.p[0] - L.T[0]) * L.dir[0] + (S.p[2] - L.T[2]) * L.dir[2], aside = (S) => (S.p[0] - L.T[0]) * L.right[0] + (S.p[2] - L.T[2]) * L.right[2];
// fly for a while with the steadying hand, as in the game; hz: how often the pilot moves the controls
const fly = (S, C, secs, each) => { for (let i = 0; i < secs * 120 && S.mode === 'fly'; i++) { F.step(S, F.steady(S, Object.assign({ thr: 0, pitch: 0, roll: 0, yaw: 0, flaps: 0, brake: false, auto: true }, typeof C === 'function' ? C(S) : C))); if (each) each(S); } return S; };
const takeoff = (S) => ({ thr: 1, flaps: 1, pitch: !S.wheels ? 0.1 : S.V < 10 ? 0.7 : S.V < 25 ? 0 : 0.35 });

// from its numbers
within(kt(F.vstall(1)), 47, 51, 'stall with take-off flaps, kt'); within(kt(F.vstall(0)), 53, 57, 'stall clean, kt');

// the lake: water all along the line, the shore low at both ends
for (let u = 20; u < L.len - 30; u += 20) ok(F.onLake(L.T[0] + L.dir[0] * u, L.T[2] + L.dir[2] * u), `water ${u} m along the line`);
for (let d = 200; d < 3500; d += 100) { const e = L.len + d, up = F.ground(L.T[0] + L.dir[0] * e, L.T[2] + L.dir[2] * e), dn = F.ground(L.T[0] - L.dir[0] * d, L.T[2] - L.dir[2] * d); ok(Math.atan2(up + 14, d + 400) < 0.115, `room to climb out, ${d} m on: ${up.toFixed(0)} m`); ok(dn < 6 + d * 0.035, `room to come in, ${d} m back: ${dn.toFixed(0)} m`); }
near(F.surf(-400, 2900), 0, 0, 'the water is at 0'); near(F.surf(100, 0), F.ground(100, 0), 0, 'elsewhere it is the ground');

// floating: at rest it lies still and level, and it drifts and turns with the wind
{
  const S = F.newState('lake'); near(F.read(S).hdg, 25, 0.1, 'facing the open water'); let mv = 0; fly(S, {}, 10); fly(S, {}, 10, (s) => { mv = Math.max(mv, Math.abs(s.v[1])); });
  ok(S.mode === 'fly' && S.wheels, 'it floats'); near(deg(F.read(S).pitch), 1, 1.5, 'level'); near(deg(F.read(S).bank), 0, 0.2, 'upright'); ok(mv < 0.01, 'without bobbing in calm air'); near(S.hy.load, 1, 0.02, 'the water carries all its weight');
  within(S.p[1] - F.P.float.pts[3][1] * -1, -0.6, -0.3, 'how deep the floats lie, m'); ok(F.what(S, { thr: 0 }) === 'float', 'and it says so');
  const W = F.newState('lake', { from: 115, kt: 12, gust: 0 }); let bob = 0, y = W.p[1]; fly(W, { auto: false }, 40, (s) => { bob = Math.max(bob, Math.abs(s.p[1] - y)); }); ok(W.mode === 'fly', 'safe in a side wind'); within(Math.hypot(W.v[0], W.v[2]), 0.3, 2.5, 'drifts, m/s'); within(F.read(W).hdg, 45, 125, 'turns into the wind'); ok(bob > 0.02, 'small waves');
}
// steering at low speed, by the small rudders
{ const S = F.newState('lake'); fly(S, { thr: 0.12, pitch: 0.4, yaw: 1 }, 30); within(F.read(S).hdg, 100, 200, 'turns right on the water'); ok(S.mode === 'fly' && Math.abs(deg(F.read(S).bank)) < 3, 'and stays upright'); ok(F.what(S, { thr: 0.12 }) === 'wtaxi', 'and says so'); }

// the take-off, in each wind; the drag peaks at the hump and the speed climbs slowest there
for (const [wind, most] of [[null, 340], [{ from: 25, kt: 10, gust: 0 }, 260], [{ from: 295, kt: 10, gust: 4 }, 340], [{ from: 25, kt: 20, gust: 8 }, 200], [{ from: 205, kt: 8, gust: 0 }, 480]]) {
  const S = F.newState('lake', wind), a0 = along(S), at = {}; let off = 0, keys = new Set(); fly(S, takeoff, 70, (s) => { const v = Math.floor(kt(Math.hypot(s.v[0], s.v[2])) / 5); if (at[v] == null) at[v] = s.t; if (s.wheels) keys.add(F.what(s, { thr: 1 })); if (!off && !s.wheels && s.p[1] > 3.5) off = along(s) - a0; });
  ok(S.mode === 'fly' && off > 0, `takes off${wind ? ' in ' + wind.from + '/' + wind.kt : ''}: ${S.mode} ${S.why}`); within(off, 100, most, 'its run, m'); ok(S.p[1] > 60, 'and climbs away'); ok(Math.abs(aside(S)) < 400, 'roughly straight on');
  if (!wind) { ok(at[5] - at[4] > 1.7 * (at[8] - at[7]), 'the speed climbs slowly at the hump and quickly past it'); for (const k of ['plough', 'hump', 'skim', 'rotate']) ok(keys.has(k), 'it says ' + k); }
}
// held wrongly, or with too little power, it does not leave the water
{
  const most = (C, s) => { let v = 0; const S = fly(F.newState('lake'), C, s, (q) => { v = Math.max(v, q.V); }); return [S, kt(v)]; };
  const [h, hv] = most({ thr: 1, flaps: 1, pitch: 1 }, 24); ok(h.wheels && hv < 28, `stick held right back: it ploughs on at ${hv.toFixed(0)} kt`); ok(F.what(h, { thr: 1 }) === 'whigh', 'and it says why');
  const [d] = most({ thr: 1, flaps: 1, pitch: -1 }, 60); ok(d.mode === 'stopped' && d.why === 'bow', 'stick held forward: the floats dig in');
  for (const thr of [0.5, 0.7]) { const [S, v] = most({ thr, flaps: 1, pitch: 0.3 }, 60); ok(S.wheels && v < 17, `at ${thr * 100}% it stays below the hump`); ok(F.what(S, { thr }) === (v > 13.7 ? 'whalf' : 'plough'), 'and it says why'); }
}

// landing on the lake: gently, straight, slowed by the water alone
for (const wind of [null, { from: 295, kt: 10, gust: 4 }, { from: 25, kt: 20, gust: 8 }]) {
  const S = F.newState('final', wind); near(S.p[1], 150, 0.1, 'final approach'); let vy = 0, at = null;
  const pilot = (s) => { const r = F.read(s), low = r.h < 11, u = along(s), lat = aside(s), vl = s.v[0] * L.right[0] + s.v[2] * L.right[2]; if (!s.wheels) vy = s.v[1]; else if (at == null) at = u;
    const want = low ? -0.4 - 0.13 * Math.max(0, r.h - 1.4) : -1.65 + ((120 - u) * 0.055 - r.h) * 0.08;
    return { flaps: 2, thr: s.wheels ? 0 : low ? 0.12 : Math.max(0, Math.min(1, 0.4 + (29.5 - s.V) * 0.08)), pitch: s.wheels ? 0.15 : Math.max(-0.6, Math.min(1, (want - s.v[1]) * 0.35 - s.w[2] * 0.8 + 0.1)), roll: Math.max(-1, Math.min(1, (Math.max(-0.2, Math.min(0.2, -(lat + vl * 6) * 0.01)) - r.bank) * 2)) }; };
  for (let i = 0; i < 300 && at == null; i++) fly(S, pilot, 1); fly(S, pilot, 20); // (into a strong wind the way in takes longer)
  ok(S.mode === 'fly' && S.wheels, `lands${wind ? ' in ' + wind.from + '/' + wind.kt : ''}: ${S.mode} ${S.why}`); ok(vy > -1.6, 'gently'); within(at, 0, 500, 'on the water'); ok(S.touch >= 1 && S.touch < 4, 'without bouncing on'); ok(Math.hypot(S.v[0], S.v[2]) < 2.5, 'and slows down');
}
// what stops a flight: a hard landing, the shore, a wing in the water
{ const at = (p, v, C, s = 6) => { const S = F.newState('final'); S.p = [L.T[0] + L.dir[0] * p[0], p[1], L.T[2] + L.dir[2] * p[0]]; S.v = [L.dir[0] * v[0], v[1], L.dir[2] * v[0]]; return fly(S, C, s); };
  ok(at([300, 6, 0], [30, -5], { flaps: 2 }).why === 'hard', 'too fast onto the water'); ok(at([L.len + 60, 6], [30, -2], { flaps: 2 }, 20).why === 'shore', 'onto the land');
  const R = fly(F.newState('lake'), { thr: 0.6, flaps: 0, pitch: 0.3 }, 400); ok(R.why === 'shore', 'running aground'); ok(at([300, 9], [32, -1], { roll: 1, pitch: 0.2 }).why === 'wing', 'a wingtip in the water'); }

// in the air: steady hands off, climbs, and cruises where its power puts it
{ const S = F.newState('air'), T = S.thr, h0 = S.p[1]; fly(S, { thr: T }, 60); near(S.p[1], h0, 15, 'holds its height hands off'); near(kt(S.V), 89, 4, 'and its speed, kt'); const C = F.newState('air'); fly(C, { thr: 1 }, 40); within(C.v[1], 4, 7, 'climb, m/s'); }
// on the way in it is guided to the lake, not to a runway
{ const S = F.newState('final'), a = F.approach(S); ok(a && a.id === '' && a.say === 'on', 'on the path to the lake'); near(a.d, 2800, 1, 'its distance, m'); S.p[1] += 60; ok(F.approach(S).say === 'hi', 'too high'); S.p[1] -= 100; ok(F.approach(S).say === 'lo', 'too low'); }
// the jetty: clear of the way out, and in the way of a plane that comes too close
for (let u = 30; u < L.len; u += 50) { const S = F.newState('lake'); S.p = [L.T[0] + L.dir[0] * u, S.p[1], L.T[2] + L.dir[2] * u]; fly(S, {}, 0.5); ok(S.mode === 'fly', 'clear at ' + u); }
{ const S = F.newState('lake'), J = F.JETTY; ok(J.u0 < -20 && !F.onLake(L.T[0] + L.dir[0] * (J.u0 - 1) + L.right[0] * J.v0, L.T[2] + L.dir[2] * (J.u0 - 1) + L.right[2] * J.v0), 'it reaches the land'); S.p = [L.T[0] + L.dir[0] * 10 - L.right[0] * 25, S.p[1], L.T[2] + L.dir[2] * 10 - L.right[2] * 25]; S.q = F.qaxis([0, 1, 0], (180 - L.hdg) * Math.PI / 180); S.v = [-L.right[0] * 6, 0, -L.right[2] * 6]; fly(S, { thr: 0.4 }, 30); ok(S.why === 'dock', 'stopped: ' + S.why); }
// the autopilot flies each exercise to its end, in calm air and in two winds, clear of the hills and without a stall
for (const wind of [null, { from: 295, kt: 10, gust: 4 }, { from: 25, kt: 15, gust: 5 }]) for (const e of F.EX) {
  const S = F.newState(e.start, wind), X = F.exNew(e.id), C = { thr: S.thr, flaps: S.fl, pitch: 0, roll: 0, yaw: 0, auto: true, brake: false }, w = e.id + (wind ? ' in ' + wind.from + '/' + wind.kt : ''); let lo = 1e9, st = 0;
  for (let i = 0; i < 360 * 120 && S.mode === 'fly' && !X.done; i++) { if (i % 2 === 0) F.fly(S, X, C, 1 / 60); F.step(S, F.steady(S, { ...C })); if (S.p[1] > 60) lo = Math.min(lo, F.read(S).h); if (S.stall && !S.wheels) st++; F.exCheck(X, S, C); }
  ok(X.done && S.mode === 'fly', `${w}: step ${X.i}, ${S.mode} ${S.why}`); ok(lo > 20, w + ' clears the hills: ' + lo.toFixed(0)); ok(st < 60, w + ' without a stall');
  for (let i = 0; i < 40 * 120 && S.mode === 'fly'; i++) { if (i % 2 === 0) F.fly(S, X, C, 1 / 60); F.step(S, F.steady(S, { ...C })); } ok(S.mode === 'fly', w + ' goes on safely afterwards: ' + S.why);
}

// an aircraft with wheels does not float
for (const id of ['trainer', 'glider']) { FL.plane(id); const S = F.newState('final'); S.p = [-400, 6, 2900]; fly(S, {}, 25); ok(S.why === 'wet' && S.p[1] > -1, id + ' in the lake'); }
// and it is offered on the page, with links of its own
ok(FL.planes().join() === 'trainer,glider,floatplane,airliner,helicopter,drone,balloon', 'offered'); ok(FL.fromLink('floatplane', 'splash').ex === 'splash' && FL.toLink('floatplane', 'hump') === '#fly/floatplane/hump', 'its links');
console.log(`floatplane: ${n} checks passed`);
