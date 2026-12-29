// Checks the drone in Let's fly!: its power and battery, holding its place, speeds, the fence, coming home, and what stops a flight.
// Run: node tools/tests/drone.test.mjs   (SAY=1 prints the numbers)
import fs from 'node:fs';
import assert from 'node:assert/strict';

const src = fs.readFileSync(new URL('../game/fly.js', import.meta.url), 'utf8');
const FL = new Function('t', src + '; return FLY;')((x) => x), F = FL.sim; FL.plane('drone');
const P = F.P, CG = P.cg, M = F.MEADOW, KT = F.KT, deg = (a) => a * 180 / Math.PI;
let n = 0;
const tell = (...a) => process.env.SAY && console.log(...a);
const ok = (v, w) => { n++; assert.ok(v, w); };
const near = (a, b, tol, w) => { n++; tell(w, a); assert.ok(Math.abs(a - b) <= tol, `${w}: got ${a}, want ${b} ± ${tol}`); };
const within = (a, lo, hi, w) => { n++; tell(w, a); assert.ok(a >= lo && a <= hi, `${w}: got ${a}, want ${lo} to ${hi}`); };
const C0 = { thr: 0.5, pitch: 0, roll: 0, yaw: 0, flaps: 0, brake: false, auto: true };
const fly = (S, C, secs, each) => { for (let i = 0; i < secs * 120 && S.mode === 'fly'; i++) { F.step(S, F.steady(S, { ...C0, ...(typeof C === 'function' ? C(S) : C) })); if (each) each(S, i / 120); } return S; };
const off = (S, p) => Math.hypot(S.p[0] - p[0], S.p[2] - p[2]), high = (S) => F.read(S).h - CG, speed = (S) => Math.hypot(S.v[0], S.v[2]);
const tilt = (S) => deg(Math.acos(Math.min(1, F.rot(S.q, [0, 1, 0])[1])));

// the meadow: far from every runway and the village, level round the mat, and clear above it
for (const R of F.RWYS) ok(Math.hypot(M.c[0] - R.c[0], M.c[1] - R.c[1]) > 5000, 'at least 5 km from the runway ' + R.ids[0]);
ok(Math.hypot(M.c[0] - 1500, M.c[1] + 3000) > 5000, 'at least 5 km from the village');
for (let x = -45; x <= 45; x += 5) for (let z = -45; z <= 45; z += 5) near(FL.meshH(M.c[0] + x, M.c[1] + z), 0, 0.01, 'level ground');
for (let y = 0.5; y < 60; y += 0.5) for (const [x, z] of [[0, 0], [1.5, 1.5], [-1.5, 1.5]]) ok(!F.inWay([M.c[0] + x, y, M.c[1] + z], 1), 'nothing above the mat');
ok(Math.hypot(M.pilot[0] - M.c[0], M.pilot[1] - M.c[1]) > 4.5, 'the pilot stands clear of the mat');
// (it comes home 30 m above the ground below it, wherever that is)
{ let top = M.mast.h; for (const [, , , h] of M.trees) top = Math.max(top, h); for (let i = 0; i + 1 < M.masts.length; i++) for (let u = 0; u <= 1; u += 0.05) { const A = M.masts[i], B = M.masts[i + 1]; top = Math.max(top, F.wireH(A, B, u) - FL.meshH(A[0] + (B[0] - A[0]) * u, A[1])); } ok(top < P.go.high - 2, 'it comes home above the trees, masts and wires: ' + top); }

// it stands still on its legs, then hovers with the lesson's power
{
  const S = F.newState('pad'); fly(S, {}, 5); ok(S.mode === 'fly' && S.wheels === 4 && !S.landed, 'stands on four legs'); near(high(S), 0, 0.012, 'on the mat'); ok(off(S, [M.c[0], 0, M.c[1]]) < 0.02 && tilt(S) < 0.5, 'and stays there');
  fly(S, { thr: 0.8 }, 3); fly(S, {}, 6); within(high(S), 2, 9, 'lifts off'); const h0 = high(S), p0 = [...S.p]; let w = 0, m = 0; fly(S, {}, 60, (q) => { w += q.watt; m = Math.max(m, off(q, p0)); });
  near(high(S), h0, 0.08, 'holds its height for a minute'); within(m, 0, 0.1, 'and its place'); near(w / 7200, 153, 2, 'power to hover (the lesson: 153 W)');
  near(70 * 0.85 / (w / 7200) * 60, 23.4, 0.4, 'minutes on 85% of the battery'); near(S.f.reduce((a, b) => a + b), P.W, 0.05, 'the four rotors carry its weight');
  const b = S.batt; fly(S, {}, 60); near((b - S.batt) * 70 * 60, 153, 2, 'the battery loses what the rotors take');
  const h = F.read(S).hdg; fly(S, { yaw: 1 }, 2); const t = (F.read(S).hdg - h + 360) % 360; within(t, 150, 205, 'turns right on the spot'); ok(S.f[0] !== S.f[1], 'two rotors faster, two slower'); fly(S, {}, 2); const h2 = F.read(S).hdg; fly(S, {}, 10); near(F.read(S).hdg, h2, 1, 'and keeps its heading'); near(off(S, p0), 0, 0.4, 'without leaving its place');
}
// speeds
{
  const S = F.newState('air'); fly(S, {}, 2); let t10 = 0; const p0 = [...S.p]; fly(S, { pitch: -1 }, 6, (q, t) => { if (!t10 && speed(q) > 10) t10 = t; }); within(t10, 1.8, 3.4, 'seconds to 10 m/s');
  near(speed(S), 15, 0.6, 'top speed'); within(tilt(S), 9, 16, 'leaning at top speed'); within(S.watt, 230, 330, 'power at top speed'); near(high(S), 30, 1, 'without losing height');
  let ts = 0; const a = [...S.p]; fly(S, {}, 8, (q, t) => { if (!ts && speed(q) < 0.3) ts = t; }); within(ts, 2, 5.5, 'seconds to stop from 15 m/s'); within(off(S, a), 12, 32, 'metres to stop');
  fly(S, { pitch: -0.66 }, 5); const b = [...S.p]; let u = 0; fly(S, {}, 6, (q, t) => { if (!u && speed(q) < 0.3) u = t; }); within(off(S, b), 7, 18, 'metres to stop from 10 m/s');
  const h = high(S); fly(S, { thr: 1 }, 5); near(S.v[1], 4, 0.25, 'climbs at 4 m/s'); within(S.watt, 185, 230, 'power to climb'); fly(S, { thr: 0 }, 5); near(S.v[1], -3, 0.25, 'sinks at 3 m/s');
  const r = F.newState('air'); fly(r, { roll: 1 }, 5); const q = F.rot(r.q, [0, 0, 1]); ok(r.v[0] * q[0] + r.v[2] * q[2] > 12, 'the stick to the right flies right');
  for (const v of [5, 8, 10]) tell('power at', v, F.quadPower(Math.hypot(P.W, 0.0135 * v * v), v, 0, 0, 1.225).w);
  ok(F.quadPower(P.W, 5, 0, 0, 1.225).w < F.quadPower(P.W, 0, 0, 0, 1.225).w, 'a little speed takes less power than hovering'); ok(F.quadPower(P.W, 15, 0, 0, 1.225).w > 1.4 * F.quadPower(P.W, 0, 0, 0, 1.225).w, 'much speed takes more');
}
// down onto the mat with the lever, at once from high up: soft
{ const S = F.newState('air'); let v = 0; fly(S, { thr: 0 }, 40, (q) => { if (!q.wheels) v = q.v[1]; }); ok(S.mode === 'fly' && S.wheels && S.landed, 'lands with the lever right down: ' + S.why); within(v, -0.9, -0.1, 'softly'); ok(S.n < 0.1, 'and its rotors idle'); fly(S, { thr: 0.8 }, 3); ok(high(S) > 3, 'and lifts off again'); }
// in the wind it holds its place; without the hold it is carried along, but stays level
for (const [kt, gust] of [[10, 4], [16, 10]]) {
  const S = F.newState('air', { from: 60, kt, gust }); fly(S, {}, 12); const p0 = [...S.p]; let m = 0, l = 0; fly(S, {}, 60, (q) => { m = Math.max(m, off(q, p0)); l = Math.max(l, tilt(q)); }); within(m, 0, 0.8, `metres moved in ${kt} kt of wind`); within(l, 0.5, 14, 'leaning into it');
  const R = F.newState('air', { from: 60, kt, gust }); const q = [...R.p]; fly(R, { raw: true }, 20); within(off(R, q), 25, 200, 'carried off without the hold'); within(tilt(R), 0, 3, 'level all the same'); near(high(R), 30, 1, 'and at its height');
}
// the fence: it stops softly inside it, from every side, in wind, and going straight up
for (const h of [0, 60, 120, 200, 290]) for (const wind of [null, { from: 240, kt: 16, gust: 10 }]) {
  const S = F.newState('high', wind); S.p[1] += 10; S.batt = 1; const C = (q) => { const e = ((h - F.read(q).hdg + 540) % 360) - 180; return { yaw: Math.max(-1, Math.min(1, e * 0.05)), pitch: Math.abs(e) < 5 ? -1 : 0 }; }; let m = 0; fly(S, C, 75, (q) => { m = Math.max(m, F.fromPilot(q).d); });
  ok(S.mode === 'fly', `flies to the fence towards ${h}: ${S.why}`); within(m, 485, 501.5, `stops at the fence towards ${h}`); ok(speed(S) < 1.6, 'and stands there'); ok(F.what(S, C0) === 'qedge', 'and says so');
}
{ const S = F.newState('air'); let m = 0; fly(S, { thr: 1 }, 45, (q) => { m = Math.max(m, high(q)); }); within(m, 118, 120.5, 'goes no higher than the fence'); ok(F.what(S, { ...C0, thr: 1 }) === 'qtop', 'and says so'); }
{ const S = F.newState('high', { from: 60, kt: 16, gust: 10 }); let m = 0; fly(S, { raw: true }, 200, (q) => { m = Math.max(m, F.fromPilot(q).d); }); ok(m < 501, 'carried by the wind, it is held at the fence too: ' + m); }
// coming home: from near and far, high and low, in wind, and past the power line
for (const [x, y, z] of [[3, 2, 1], [60, 5, 20], [-300, 40, 380], [30, 6, -300], [-10, 90, -480], [470, 12, 30]]) for (const wind of [null, { from: 250, kt: 16, gust: 10 }]) {
  const S = F.newState('air', wind), at = `home from ${x}, ${y}, ${z}${wind ? ' in wind' : ''}`; S.p = [M.c[0] + x, FL.meshH(M.c[0] + x, M.c[1] + z) + y + CG, M.c[1] + z]; fly(S, {}, 1); let t = 0, v = 0; fly(S, () => ({ home: true }), 150, (q, s) => { if (!t && q.wheels) t = s; if (!q.wheels) v = q.v[1]; });
  ok(S.mode === 'fly' && S.wheels && S.landed, `${at}: ${S.mode} ${S.why}`); within(off(S, [M.c[0], 0, M.c[1]]), 0, 0.6, `${at}: on the mat`); within(t, 2, 120, `${at}: seconds`); ok(v > -1, 'softly');
}
// the stick takes over, and the next press sends it home again
{ const S = F.newState('air'); S.p[0] += 100; fly(S, { home: true }, 3); ok(S.rth === 'go', 'on its way home'); ok(F.what(S, C0) === 'qhome', 'and says so'); fly(S, { home: true, pitch: -0.6 }, 1); ok(!S.rth, 'the stick takes over'); fly(S, { home: true }, 1); ok(!S.rth, 'and it stays so'); fly(S, {}, 0.2); fly(S, { home: true }, 0.2); ok(S.rth, 'until asked again'); }
// the battery: a word at 25%, home by itself at 15%, down at once at 5%, and it falls when empty
{
  const S = F.newState('low'); ok(S.batt === 0.3, 'a start with the battery at 30%');
  const A = F.newState('air'); A.p[0] += 300; A.batt = 0.26; fly(A, {}, 1); ok(F.what(A, C0) !== 'qlow', 'no word yet at 26%'); A.batt = 0.24; ok(F.what(A, C0) === 'qlow', 'at 24% it says so'); A.batt = 0.1501; fly(A, {}, 2); ok(A.rth && F.what(A, C0) === 'qauto', 'at 15% it turns for home'); fly(A, {}, 90); ok(A.landed && off(A, [M.c[0], 0, M.c[1]]) < 0.6 && A.batt > 0.08, 'and gets there with some left: ' + A.batt);
// from the fence it turns back in time in any wind: against the strongest one sooner than at 15%
  for (const [from, kt, gust] of [[0, 0, 0], [270, 10, 4], [270, 16, 10], [90, 16, 10], [180, 16, 10]]) { const B = F.newState('high', kt ? { from, kt, gust } : null); B.p[0] += 480; B.batt = 0.26; let at = 0; fly(B, {}, 700, (q) => { if (!at && q.rth) at = q.batt; });
    ok(B.landed && off(B, [M.c[0], 0, M.c[1]]) < 0.6 && B.batt > 0.02, `home from the fence, wind ${kt} from ${from}: ${B.batt} ${B.why} ${off(B, [M.c[0], 0, M.c[1]])}`); within(at, 0.149, 0.24, 'turns back at'); if (kt === 16 && from === 270) ok(at > 0.155, 'sooner against the wind'); tell("left", B.batt); if (!kt) near(at, 0.15, 0.001, 'in calm air at 15%'); }
  const D = F.newState('air'); D.p[0] += 30; D.batt = 0.149; fly(D, {}, 1); fly(D, { pitch: -0.6 }, 1); ok(!D.rth, 'the stick may still take over'); D.batt = 0.0499; const p = [...D.p]; fly(D, {}, 60); ok(D.landed && off(D, p) < 25, 'at 5% it lands where it is: ' + D.why);
  const E = F.newState('air'); E.batt = 0.00001; fly(E, {}, 10); ok(E.why === 'hard' || E.why === 'tip' || E.why === 'blade', 'an empty battery drops it: ' + E.why);
}
// what stops a flight
{
  const drop = (v, lean) => { const S = F.newState('pad'); S.p[1] += 0.6; S.v = v; S.flown = true; if (lean) S.q = F.qaxis([1, 0, 0], lean); for (let i = 0; i < 240 && S.mode === 'fly'; i++) F.step(S, { ...C0, lift: 0.95 }); return S.why; };
  ok(drop([0, -4, 0]) === 'hard', 'a hard landing'); ok(drop([3, -1, 0]) === 'tip', 'sliding sideways'); ok(drop([0, -0.5, 0]) === '', 'a soft one is fine');
  const to = (x, y, z, C, s = 20) => { const S = F.newState('air'); S.p = [M.c[0] + x, FL.meshH(M.c[0] + x, M.c[1] + z) + y, M.c[1] + z]; fly(S, C, s); return S.why; }, N = { pitch: -1 };
  ok(to(0, 10, -60, N) === 'mast', 'the mast'); ok(to(55, 15.4, -60, N) === 'wire' || to(55, 15, -60, N) === 'wire', 'a wire'); ok(to(-46, 3, 90, N) === 'barn', 'the barn'); ok(to(66, 5, 60, N) === 'tree', 'a tree'); ok(to(48, 4, 62, { thr: 0 }) === 'wet', 'the pond'); ok(to(55, 26, -60, N, 6) === '', 'above the wires it is free'); ok(to(55, 6, -60, N, 6) === '', 'and below them');
}
// the same flight at 30 and at 60 pictures a second
{ const run = (hz) => { const S = F.newState('pad'); for (let i = 0; i < 30 * hz; i++) { const t = i / hz, C = { ...C0, thr: t < 4 ? 0.9 : 0.5, pitch: t > 8 && t < 14 ? -0.7 : 0, roll: t > 16 && t < 18 ? 0.6 : 0, yaw: t > 20 && t < 21 ? 1 : 0 }; F.advance(S, (s) => F.steady(s, C), 1 / hz); } return S; }, a = run(30), b = run(60); ok(off(a, b.p) < 0.4 && Math.abs(a.p[1] - b.p[1]) < 0.1, 'the same at any frame rate: ' + off(a, b.p)); }
// its shape: light enough, standing on its feet, its blades clear of each other, the body and the arms
{
  const m = P.model(), T = m.tri, V = []; ok(T.length / 57 <= 12000 && T.every(Number.isFinite) && m.prop.length === 4, 'four rotors, at most 12,000 triangles: ' + T.length / 57); for (let i = 0; i < T.length; i += 19) V.push([T[i], T[i + 1], T[i + 2], T[i + 12], T[i + 13], T[i + 15]]);
  near(Math.min(...V.map((v) => v[1])), P.legs[0][1], 0.002, 'its feet are where the flight has them'); const far = Math.max(...V.filter((v) => v[3] === 5).map((v) => Math.hypot(v[0] - v[4], v[2] - v[5]))); near(far, P.quad.R, 0.001, 'the blades reach as far as the flight has them'); ok(2 * P.quad.arm > 2 * far, 'neighbours do not touch');
  const low = Math.min(...V.filter((v) => v[3] === 5).map((v) => v[1])); ok(V.every((v) => v[3] === 5 || v[1] < low || F.ROTORS.some(([x, z]) => Math.hypot(v[0] - x * P.quad.arm, v[2] - z * P.quad.arm) < 0.0076)), 'nothing but the shafts is as high as the blades');
}
// the meadow as drawn: inside what the flight stops on (a solid thing never sticks out of it), and the mat above the grass
{
  const D = F.meadowMesh(); for (const k in D) ok(D[k].length > 0 && D[k].every(Number.isFinite), 'the meadow: ' + k); let out = [], n0 = 0;
  for (let i = 0; i < D.things.length; i += 19 * 3) { const p = D.things.slice(i, i + 3), h = p[1] - FL.meshH(p[0], p[2]); if (h < 0.6 || Math.hypot(p[0] - M.pond.c[0], p[2] - M.pond.c[1]) < 18 || Math.hypot(p[0] - M.sock[0], p[2] - M.sock[1]) < 0.2 || D.things[i + 6] === 59) continue; n0++; if (!F.inWay(p, 0.12)) out.push(p.map((v, k) => +(v - [M.c[0], 0, M.c[1]][k]).toFixed(2))); }
  ok(n0 > 5000 && !out.length, `every solid part stops the drone: ${out.length} of ${n0} do not, such as ${JSON.stringify(out.slice(0, 6))}`);
  for (let i = 0; i < D.grass.length; i += 8) ok(Math.hypot(D.grass[i] - M.c[0], D.grass[i + 2] - M.c[1]) > M.R + 0.3 && !F.onPond(D.grass[i], D.grass[i + 2]), 'no grass on the mat or the pond');
  ok(!F.trees().some((t) => Math.hypot(t.x - M.c[0], t.z - M.c[1]) < 260), 'none of the world\'s own trees stands on it');
  ok(F.inWay([M.van.c[0], 1, M.van.c[1]], 0.3) === 'van' && F.inWay([M.pilot[0], 1, M.pilot[1]], 0.3) === 'person' && F.inWay([M.hedge.a[0] + 40, 1, M.hedge.a[1]], 0.3) === 'tree', 'the van, the pilot and the hedge');
}
// the arrow in the pilot's view: 0 when the nose points away, half a turn when it points at the pilot, a quarter to the right
{ const S = F.newState('air'), eye = [S.p[0], 1.65, S.p[2] + 50], at = (h) => { S.q = F.qaxis([0, 1, 0], (90 - h) * Math.PI / 180); return Math.round(deg(F.markAt(S, { eye }, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1e5], 1).a) + 720) % 360; }; ok(at(0) === 0 && at(90) === 90 && at(180) === 180 && at(270) === 270, 'the arrow: ' + [0, 90, 180, 270].map(at)); }
// its sound, and hidden until it is ready
{ const S = F.newState('air'); fly(S, {}, 1); const a = F.hear(S, {}, 0).quad; ok(a.g > 0 && new Set(a.hz.map((v) => v.toFixed(2))).size === 4, 'four different notes'); fly(S, { thr: 1 }, 0.3); ok(F.hear(S, {}, 0).quad.hz[0] > a.hz[0], 'the hum rises with the rotors'); ok(FL.planes().includes('drone') && FL.planes().length === 7, 'one of the seven to choose from'); ok(F.approach(S) === null && F.buffet(S) === 0, 'no runway guidance, no stall'); }
// "Show me": the autopilot flies each exercise, at 30 and 60 pictures a second, in the exercise's own wind and in others
for (const e of P.ex) for (const [hz, wind] of [[60, e.wind || null], [30, e.wind || null], [60, { from: 180, kt: 14, gust: 6 }], [60, { from: 90, kt: 16, gust: 10 }]]) {
  const S = F.newState(e.start, wind), X = F.exNew(e.id), C = { thr: S.lever, flaps: 0, pitch: 0, roll: 0, yaw: 0, auto: true, brake: false }; let t = 0, near = 99;
  while (S.t < 200 && S.mode === 'fly' && t < 5) { F.fly(S, X, C, 1 / hz); for (let i = 0; i < 120 / hz; i++) F.step(S, F.steady(S, { ...C })); F.exCheck(X, S, C); if (X.done) t += 1 / hz; if (e.id === 'mast') for (const d of [2, 3]) if (F.inWay(S.p, d)) near = Math.min(near, d); }
  ok(X.done && S.mode === 'fly' && S.wheels === 4 && Math.hypot(S.p[0] - M.c[0], S.p[2] - M.c[1]) < 0.6, `${e.id} at ${hz} in ${JSON.stringify(wind)}: step ${X.i}, ${S.mode} ${S.why}`); ok(near > 2, `${e.id}: stays clear of the mast and the wires`); if (e.id === 'home') ok(S.batt > P.low.home, 'home with some battery left');
}
// a step is not done by standing on the mat, and the rings stand clear of everything
{ for (const e of P.ex) { const S = F.newState(e.start, e.wind), X = F.exNew(e.id); fly(S, {}, 10, (s) => F.exCheck(X, s, C0)); ok(X.i === 0, `${e.id} does not tick itself`); }
  const X = F.exNew('mast'); for (const i of [0, 1]) { X.i = i; const q = F.spotOf(X); ok(q && !F.inWay(q.p, 3.5), 'ring ' + i + ' is clear'); } X.i = 2; ok(!F.spotOf(X), 'no ring on the way home'); }
// the battery left alone in the third exercise: it still comes home by itself
{ const e = P.ex[2], S = F.newState(e.start, e.wind); fly(S, (s) => ({ pitch: s.t < 32 ? -0.8 : 0 }), 420); ok(S.wheels === 4 && S.mode === 'fly' && Math.hypot(S.p[0] - M.c[0], S.p[2] - M.c[1]) < 1.5, `left alone it comes home: ${S.mode} ${S.why} ${(S.batt * 100).toFixed(0)} %`); }
// every hint and every reason to stop has a sentence of its own
{ const src = fs.readFileSync(new URL('../game/fly.js', import.meta.url), 'utf8'), own = src.slice(src.indexOf("Object.assign(L, { rudder: t('Turn')"), src.indexOf('an aircraft without an engine has words of its own'));
  for (const k of ['qstill', 'qempty', 'qhere', 'qauto', 'qhome', 'qlow', 'qtop', 'qedge', 'qnear', 'qfar', 'qup', 'qdown', 'qgo', 'qwind', 'qdrift', 'qhover', 'mast', 'wire', 'barn', 'tree', 'van', 'person', 'wet', 'hard', 'tip', 'blade']) ok(new RegExp('\\b' + k + ': ').test(own), 'words for ' + k);
  for (const m of new Set((src.slice(src.indexOf('quadSays'), src.indexOf('quadSays') + 2700).match(/'q[a-z]{2,6}'/g) || []))) ok(new RegExp('\\b' + m.slice(1, -1) + ': ').test(own), 'words for ' + m); }
console.log(`drone: ${n} checks passed`);
