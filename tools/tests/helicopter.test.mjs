// Checks the helicopter in Let's fly!: its power, hovering with the help, flying, stopping, landing without engines, and what stops a flight.
// Run: node tools/tests/helicopter.test.mjs
import fs from 'node:fs';
import assert from 'node:assert/strict';

const src = fs.readFileSync(new URL('../game/fly.js', import.meta.url), 'utf8');
const FL = new Function('t', src + '; return FLY;')((x) => x), F = FL.sim; FL.plane('helicopter');
const deg = (a) => a * 180 / Math.PI, CG = F.P.cg;
let n = 0;
const ok = (v, w) => { n++; assert.ok(v, w); };
const near = (a, b, tol, w) => { n++; assert.ok(Math.abs(a - b) <= tol, `${w}: got ${a}, want ${b} ± ${tol}`); };
const within = (a, lo, hi, w) => { n++; assert.ok(a >= lo && a <= hi, `${w}: got ${a}, want ${lo} to ${hi}`); };
const C0 = { thr: 0.5, pitch: 0, roll: 0, yaw: 0, flaps: 0, brake: false, auto: true };
// hz: how often the pilot's hands and the help act, as in the game (each step, or fewer)
const fly = (S, C, secs, each) => { for (let i = 0; i < secs * 120 && S.mode === 'fly'; i++) { F.step(S, F.steady(S, { ...C0, ...(typeof C === 'function' ? C(S) : C) })); if (each) each(S, i / 120); } return S; };
const off = (S, p) => Math.hypot(S.p[0] - p[0], S.p[2] - p[2]), high = (S) => F.read(S).h - CG;

// the pad is flat, on the ground as drawn too
ok(F.PADS.length === 5, 'five pads');
for (const A of F.PADS) {
  const a = A.hdg * Math.PI / 180, at = (u, v) => [A.c[0] + Math.sin(a) * u + Math.cos(a) * v, A.c[1] - Math.cos(a) * u + Math.sin(a) * v], top = F.padTop(A);
  let hi = -9e9, lo = 9e9; for (let u = -F.PAD_R; u <= F.PAD_R; u++) for (let v = -F.PAD_R; v <= F.PAD_R; v++) { const q = at(u, v), h = FL.meshH(...q); hi = Math.max(hi, h); lo = Math.min(lo, h); if (A.up) near(F.padH(...q), top, 1e-9, `pad ${A.id} is level`); }
  if (A.up) { ok(top > hi + 0.1, `no ground shows through pad ${A.id}`); ok(top - lo < 2.6, `pad ${A.id} is not a tower: ${(top - lo).toFixed(2)} m`); } else ok(hi === 0 && lo === 0, `pad ${A.id} lies flat`);
  for (const [u, v] of [[0, 0], [14, 3], [-3, 15.9], [20, 20]]) ok(Number.isFinite(F.ground(...at(u, v))), 'ground beside it');
  // set down on it from 12 m, in wind too: it stands there, level
  for (const wind of [null, { from: 300, kt: 12, gust: 5 }]) { const S = F.newState('pad', wind); S.p = [A.c[0], top + CG + 12, A.c[1]]; S.flown = true; S.vi = 12; S.thr = 0.5; fly(S, { thr: 0.2 }, 30); ok(S.mode === 'fly' && S.wheels === 3 && S.landed, `lands on pad ${A.id}: ${S.why}`); near(S.p[1], top + CG, 0.05, 'on top of it'); ok(off(S, [A.c[0], 0, A.c[1]]) < 3, 'inside the circle'); }
}
ok(FL.planes().includes('helicopter'), 'visitors can choose it');

// at rest, lift-off and hovering
{
  const S = F.newState('pad'); fly(S, { thr: 0 }, 5); ok(S.wheels === 3 && S.mode === 'fly', 'stands on its three wheels'); near(high(S), 0, 0.03, 'at its height'); near(deg(F.read(S).pitch), 0, 0.3, 'level'); ok(F.what(S, C0) === 'hstill', 'and it says so');
  fly(S, { thr: 0 }, 30); near(off(S, [...S.p]), 0, 0.01, 'does not creep'); fly(S, { thr: 0.65 }, 7); within(high(S), 2, 12, 'lifts off within seconds'); fly(S, {}, 6);
  const p = [...S.p], h0 = S.p[1]; let o = 0, d = 0; fly(S, {}, 60, (s) => { o = Math.max(o, off(s, p)); d = Math.max(d, Math.abs(s.p[1] - h0)); }); ok(o < 0.5 && d < 0.5, `hovers for a minute with hands off: ${o.toFixed(2)} m aside, ${d.toFixed(2)} m up or down`);
  const low = S.pw; within(high(S), 1, 12, 'still low'); fly(S, { thr: 0.9 }, 12); ok(S.v[1] > 4 && F.read(S).kt < 1, 'straight up is not forward speed'); fly(S, {}, 10); within(S.pw * 1400, 880, 1010, 'power to hover high up, kW'); ok(low < S.pw, 'less near the ground'); ok(F.what(S, C0) === 'hhigh', 'it says so');
  const q = [...S.p]; fly(S, { pitch: -1 }, 1); fly(S, {}, 12); ok(off(S, q) < 6 && F.read(S).gs < 0.3, 'a second of stick: it stops by itself');
  const hd = F.read(S).hdg, q2 = [...S.p]; fly(S, { yaw: 1 }, 5); fly(S, {}, 4); within((F.read(S).hdg - hd + 360) % 360, 150, 270, 'turns on the spot to the right'); ok(off(S, q2) < 1, 'over one place');
  const e = [...S.p], r0 = F.read(S).hdg * Math.PI / 180; fly(S, { roll: 1 }, 2); const v = (S.p[0] - e[0]) * Math.cos(r0) + (S.p[2] - e[2]) * Math.sin(r0); ok(v > 1.5, 'stick to the right: slides to the right');
}
// near the ground: compared at the same place and weight, hovering 1 m and 40 m up
{ const at = (h) => { const S = F.newState('pad'); S.p[1] += h; S.flown = true; S.vi = 12; S.thr = 0.5; fly(S, {}, 25); return S.pw * 1400; }; const a = at(1), b = at(40); within(a / b, 0.7, 0.85, `the ground helps: ${a.toFixed(0)} and ${b.toFixed(0)} kW`); }

// wind: it holds its place, from any side, with gusts
for (const from of [0, 90, 180, 270]) for (const kt of [10, 20]) { const S = F.newState('pad', { from, kt, gust: 5 }); fly(S, { thr: 0.7 }, 8); fly(S, {}, 12); const p = [...S.p]; let o = 0; fly(S, {}, 40, (s) => { o = Math.max(o, off(s, p)); }); ok(S.mode === 'fly' && o < 2.5, `hovers in ${from}/${kt} kt: ${o.toFixed(1)} m`); }

// power against speed: least at a moderate speed; and the fastest level flight
{
  const at = (k) => { const S = F.newState('air'); S.p[1] += 300; fly(S, (s) => ({ pitch: F.read(s).kt < k - 1 ? -0.7 : F.read(s).kt > k + 2 ? 0.4 : 0 }), 60); fly(S, {}, 15); near(F.read(S).kt, k, 6, 'keeps its speed'); near(S.v[1], 0, 0.1, 'and its height'); return S.pw * 1400; };
  const P = [40, 65, 100, 130].map(at); ok(P[1] < P[0] && P[1] < P[2] && P[2] < P[3], `power at 40, 65, 100, 130 kt: ${P.map((x) => x.toFixed(0))}`); within(P[1], 500, 640, 'least power, kW');
  const S = F.newState('air'); S.p[1] += 600; let t58 = 0; fly(S, { pitch: -1 }, 120); within(F.read(S).kt, 135, 170, 'flat out, kt'); ok(S.rr > 0.98, 'the rotor keeps its turns'); fly(S, { thr: 1, pitch: 0 }, 15); within(S.v[1], 5, 11, 'climbs, m/s'); ok(S.rr > 0.95, 'without slowing the rotor');
  const H = F.newState('pad'); fly(H, { thr: 0.8 }, 15); fly(H, {}, 5); const p = [...H.p]; let d = 0; fly(H, { pitch: -1 }, 25, (s, t) => { if (!t58 && F.read(s).gs > 58) { t58 = t; d = off(s, p); } }); within(t58, 8, 15, 'from a hover to 58 kt, s'); within(d, 110, 260, 'and m');
  const Q = F.newState('air'), a = [...Q.p]; let ts = 0; fly(Q, (s) => ({ pitch: F.read(s).gs > 22 ? 0.6 : 0 }), 40, (s, t) => { if (!ts && F.read(s).gs < 1) ts = t; }); within(ts, 8, 26, 'from 60 kt to a stop, s'); ok(F.read(Q).gs < 0.5, 'and stays there');
}
// a turn: banked, coordinated, and level again with the stick let go
{ const S = F.newState('air'), h = S.p[1], a = F.read(S).hdg; fly(S, { roll: 0.7 }, 15); within(deg(F.read(S).bank), 12, 30, 'banks right'); within((F.read(S).hdg - a + 360) % 360, 60, 180, 'and turns right'); ok(Math.abs(S.be) < 0.06, 'without slipping'); fly(S, {}, 6); near(deg(F.read(S).bank), 0, 1, 'level again'); near(S.p[1], h, 6, 'height held'); }

// back to the ground: lever down, and the last metres are slow by themselves
{ const S = F.newState('pad'); fly(S, { thr: 0.9 }, 15); fly(S, {}, 4); let vy = 0; fly(S, { thr: 0 }, 60, (s) => { if (!s.wheels) vy = s.v[1]; }); ok(S.mode === 'fly' && S.wheels === 3 && S.landed, `lands: ${S.why}`); within(vy, -1.4, -0.2, 'gently'); ok(S.touch >= 1 && S.touch < 3, 'and stays down'); }

// without engines: lever down at once, 60 kt, nose up near the ground, then the lever
{
  let pull = false; const way = (s) => { const h = high(s), v = F.read(s).kt; if (h < 7 && !s.wheels) pull = true; return { off: true, thr: pull ? 0.8 : 0, pitch: h < 28 && !pull && v > 35 ? 0.8 : pull && deg(F.read(s).pitch) > 3 ? -0.2 : 0 }; };
  for (const wind of [null, { from: 90, kt: 12, gust: 4 }]) {
    pull = false; const S = F.newState('air', wind), p = [...S.p]; let lo = 9, sink = 0, t1 = 0, vy = 0; fly(S, way, 60, (s, t) => { if (high(s) > 60) { lo = Math.min(lo, s.rr); if (t > 5) sink = Math.min(sink, s.v[1]); } if (!s.wheels) { vy = s.v[1]; t1 = t; } });
    ok(S.mode === 'fly' && S.wheels, `lands without engines${wind ? ' in wind' : ''}: ${S.why} at ${vy.toFixed(1)} m/s`); within(sink, -13, -7.5, 'the sink on the way down, m/s'); ok(lo > 0.85, `the air keeps the rotor turning: ${lo.toFixed(2)}`); within(t1, 20, 45, 'time from 300 m, s'); within(off(S, p), 500, 1700, 'and distance, m'); within(vy, -2.9, 0, 'soft enough');
  }
  { const N = F.newState('air'); fly(N, { off: true, thr: 0 }, 60); ok(N.why === 'hard', 'nothing done near the ground: a hard landing'); }
  const U = F.newState('air'); fly(U, { off: true, thr: 0.7 }, 3); ok(U.rr < 0.75, 'with the lever left up the rotor slows'); ok(F.what(U, C0) === 'hspin', 'and it says so'); fly(U, { off: true, thr: 0.7 }, 40); ok(U.mode === 'stopped' && U.why === 'hard', 'and it falls');
}
// what stops a flight
{
  const drop = (v, tilt, C = {}) => { const S = F.newState('pad'); S.p[1] += 1.2; S.v = v; S.flown = true; S.vi = 12; S.thr = v[1] < -3 ? 0.2 : 0.42; if (tilt) S.q = [Math.cos(tilt / 2), Math.sin(tilt / 2), 0, 0]; for (let i = 0; i < 360 && S.mode === 'fly'; i++) F.step(S, { ...C0, thr: v[1] < -3 ? 0.2 : 0.42, raw: true, ...C }); return S; };
  ok(drop([0, -6, 0]).why === 'hard', 'a hard landing'); ok(drop([0, -1, 5]).why === 'tip', 'sliding sideways'); ok(['blade', 'tip'].includes(drop([0, -1, 0], 0.5).why), 'leaning over');
  const T = F.newState('pad'); T.p[1] += 2.2; T.flown = true; T.vi = 12; T.thr = 0.5; const up = 0.42; T.q = F.qaxis([0, 0, 1], up); T.v = [0, -2, 0]; for (let i = 0; i < 240 && T.mode === 'fly'; i++) F.step(T, { ...C0, pitch: 1, thr: 0.3 }); ok(['tail', 'tip'].includes(T.why), `nose too high near the ground: ${T.why}`);
  const L = F.newState('air'); L.p = [F.LAKE.c[0], 4, F.LAKE.c[1]]; L.v = [0, 0, 0]; fly(L, { thr: 0 }, 30); ok(L.why === 'wet', 'it does not float');
}
// without the help: the stick only leans it, and it drifts on; the pedals must match the power
{
  const S = F.newState('pad'); fly(S, { thr: 0.9 }, 12); fly(S, {}, 8); const raw = { raw: true, thr: S.thr }; fly(S, { ...raw, pitch: -1 }, 1); fly(S, raw, 8); within(Math.hypot(S.v[0], S.v[2]), 1.2, 6, 'it drifts on, m/s'); ok(S.mode === 'fly', 'and stays in the air'); near(deg(F.read(S).pitch), 0, 2, 'level');
  const Y = F.newState('pad'); fly(Y, { thr: 0.9 }, 12); fly(Y, {}, 8); const h = F.read(Y).hdg; fly(Y, { auto: false }, 3); const t = (F.read(Y).hdg - h + 540) % 360 - 180; ok(t < -5, `more power swings the nose to the left: ${t.toFixed(0)}°`);
}
// the same flight at 30 and at 60 pictures a second
{ const run = (hz) => { const S = F.newState('pad'); for (let i = 0; i < 40 * hz; i++) { const t = i / hz, C = { ...C0, thr: t < 8 ? 0.8 : 0.5, pitch: t > 12 && t < 22 ? -0.7 : 0, roll: t > 24 && t < 28 ? 0.6 : 0 }; F.advance(S, (s) => F.steady(s, C), 1 / hz); } return S; }; const a = run(30), b = run(60); ok(off(a, b.p) < 3, 'flies the same at any frame rate'); }
// its shape, and its sound
{
  const m = FL.PLANES.helicopter.model(), T = m.tri, N = 19; ok(T.length / N / 3 <= 22000, `${T.length / N / 3} triangles, at most 22,000`); ok(T.every(Number.isFinite), 'no broken numbers');
  const c = FL.PLANES.helicopter.cockpit(); for (const k of ['ext', 'cabin', 'stick', 'lever', 'pedal']) ok((k === 'ext' || c[k].length > 0) && c[k].every(Number.isFinite), `cockpit: ${k}`);
  // the main rotor's blades pass clear of the body, the fin and the tail rotor, wherever they turn
  let main = [], rest = []; for (let i = 0; i < T.length; i += N) { const k = T[i + 12], p = [T[i], T[i + 1], T[i + 2]]; (Math.abs(k - 5.4) < 0.05 ? main : rest).push(p); }
  const hub = FL.PLANES.helicopter.rotor.hub, r = (p) => Math.hypot(p[0] - hub[0], p[2] - hub[2]); let gap = 9;
  const low = (d) => Math.min(...main.filter((q) => Math.abs(r(q) - d) < 0.9).map((q) => q[1])), L = Array.from({ length: 14 }, (_, k) => low(k / 2));
  for (const p of rest) { const d = r(p); if (d > 1 && d < 6.5) gap = Math.min(gap, L[Math.round(d * 2)] - p[1]); } ok(gap > 0.15, `blades clear of the body by ${gap.toFixed(2)} m`);
  const at = (thr, secs) => { const S = F.newState('pad'); fly(S, { thr }, secs); return F.hear(S, { thr }, 0); }, idle = at(0, 4), up = at(0.8, 5);
  ok(up.beat.g > idle.beat.g * 1.5 && idle.beat.g > 0, 'the beat grows as the blades carry more'); within(up.beat.hz, 24, 30, 'five blades, about 27 beats a second'); ok(up.whine.g > 0 && up.whine.hz > idle.whine.hz, 'the turbines whine');
}
{ const E = F.newState('air'); fly(E, { off: true, thr: 0.5 }, 0.3); ok(F.what(E, { ...C0, thr: 0.5 }) === 'hspin' && F.what(E, { ...C0, thr: 0 }) === 'hauto', 'engines off: first the lever, then the glide'); }
// "Show me": the autopilot flies each exercise, at 30 and 60 pictures a second and in the weather
for (const e of FL.PLANES.helicopter.ex) for (const [hz, wind] of [[60, null], [30, null], [60, { from: 240, kt: 10, gust: 4 }], [60, { from: 60, kt: 14, gust: 6 }]]) {
  const S = F.newState(e.start, wind), X = F.exNew(e.id), C = { thr: S.lever, flaps: 0, pitch: 0, roll: 0, yaw: 0, auto: true, brake: false }, q = `${e.id} at ${hz}${wind ? ` in ${wind.from}/${wind.kt}` : ''}`; let lo = 1e9, t = 0;
  while (S.t < 260 && S.mode === 'fly' && t < 10) { F.fly(S, X, C, 1 / hz); for (let i = 0; i < 120 / hz; i++) F.step(S, F.steady(S, { ...C })); F.exCheck(X, S, C); if (X.done) t += 1 / hz; if (e.id === 'village' && X.i < 1 && S.v[0] ** 2 + S.v[2] ** 2 > 400) lo = Math.min(lo, high(S)); }
  ok(X.done && S.mode === 'fly', `${q}: step ${X.i}, ${S.mode} ${S.why}, ${S.t.toFixed(0)} s, ${high(S).toFixed(0)} m, ${JSON.stringify(X.def.to ? F.padWay(S, X.def.to) : 0)}`); ok(S.wheels === 3 || e.id !== 'hover' , q + ' ends on the ground'); ok(lo > 15, `${q} stays clear of the hills: ${lo.toFixed(0)}`);
  if (process.env.SAY) console.log(q, S.t.toFixed(0), 's', lo.toFixed(0));
}
console.log(`helicopter: ${n} checks passed`);
