// Checks the airliner in Let's fly!: its airport, take-off, slow engines, the computers' flying, wheels, approach and landing.
// Run: node tools/tests/airliner.test.mjs
import fs from 'node:fs';
import assert from 'node:assert/strict';

const src = fs.readFileSync(new URL('../game/fly.js', import.meta.url), 'utf8');
const FL = new Function('t', src + '; return FLY;')((x) => x), F = FL.sim; FL.plane('airliner');
const kt = (v) => v * 3600 / 1852, deg = (a) => a * 180 / Math.PI, R = F.RWYS[2];
let n = 0;
const ok = (v, w) => { n++; assert.ok(v, w); };
const near = (a, b, tol, w) => { n++; assert.ok(Math.abs(a - b) <= tol, `${w}: got ${a}, want ${b} ± ${tol}`); };
const within = (a, lo, hi, w) => { n++; assert.ok(a >= lo && a <= hi, `${w}: got ${a}, want ${lo} to ${hi}`); };
const along = (S) => (S.p[0] - R.A[0]) * R.dir[0] + (S.p[2] - R.A[2]) * R.dir[2], aside = (S) => (S.p[0] - R.A[0]) * R.right[0] + (S.p[2] - R.A[2]) * R.right[2];
const C0 = { thr: 0, pitch: 0, roll: 0, yaw: 0, flaps: 0, gear: true, brake: false, auto: true };
const fly = (S, C, secs, each) => { for (let i = 0; i < secs * 120 && S.mode === 'fly'; i++) { const c = { ...C0, ...(typeof C === 'function' ? C(S) : C) }; F.step(S, F.steady(S, c)); if (each) each(S, c); } return S; };

// the airport: long, flat, clear of the hills on both ways in, and apart from the river
near(R.len, 2500, 0, 'the runway, m');
for (let u = -9000; u <= 11500; u += 100) for (const v of [-150, 0, 150]) near(F.ground(R.A[0] + R.dir[0] * u + R.right[0] * v, R.A[2] + R.dir[2] * u + R.right[2] * v), 0, 0.001, `flat at ${u}, ${v}`);
for (let u = 0; u <= 2500; u += 100) for (let v = 0; v <= 760; v += 95) near(F.ground(R.A[0] + R.dir[0] * u + R.right[0] * v, R.A[2] + R.dir[2] * u + R.right[2] * v), 0, 0.001, `flat for the buildings at ${u}, ${v}`);
// the ground as drawn, not only as computed, is flat under the paving and mown grass of all three fields, so no field shows through
for (const [i, u0, u1, v0, v1] of [[2, -300, 2800, -150, 760], [1, -40, 1140, -40, 130], [0, -40, 940, -140, 40]]) { const W = F.RWYS[i]; let top = 0;
  for (let u = u0; u <= u1; u += 20) for (let v = v0; v <= v1; v += 10) top = Math.max(top, Math.abs(FL.meshH(W.A[0] + W.dir[0] * u + W.right[0] * v, W.A[2] + W.dir[2] * u + W.right[2] * v))); near(top, 0, 0.001, `flat as drawn, runway ${W.ids[0]}`); }
ok(FL.scenery().river.every(([x, z]) => Math.hypot(x - R.c[0], z - R.c[1]) > 2500), 'the river keeps away');
ok(FL.trees().every((T) => { const x = T.x - R.A[0], z = T.z - R.A[2], u = x * R.dir[0] + z * R.dir[2], v = x * R.right[0] + z * R.right[2]; return Math.hypot(x, z) > 6000 || v < -300 || v > 500; }), 'no trees on the runway or among the buildings');

// its speeds, as in the lessons
near(kt(F.vstall(0)), 145, 2, 'stall clean, kt'); near(kt(F.vstall(1)), 120, 2, 'stall for take-off'); near(kt(F.vstall(2)), 106, 2, 'stall for landing');
{ const S = fly(F.newState('runway'), {}, 10); ok(S.mode === 'fly' && S.wheels === 3, 'it stands on its wheels'); near(deg(F.read(S).pitch), 0, 0.1, 'level'); near(F.read(S).hdg, 50, 0.1, 'along runway 05'); near(aside(S), 0, 0.1, 'on the centre line'); ok(Math.hypot(...S.v) < 0.02, 'still'); }

// the engines answer slowly from idle, faster once they turn
{ const S = F.newState('runway'); fly(S, { thr: 1, flaps: 1 }, 3); within(S.thr, 0.1, 0.35, 'after 3 s'); fly(S, { thr: 1, flaps: 1 }, 5); ok(S.thr > 0.98, 'full after 8 s'); }

// take-off
const off = (S) => ({ thr: 1, flaps: 1, gear: !(S.flown && S.p[1] > 20), pitch: S.wheels ? (S.V > 69 ? 0.8 : 0) : F.read(S).pitch < 0.22 && S.p[1] < 60 ? 0.5 : 0 });
for (const w of [null, { from: 50, kt: 15, gust: 5 }, { from: 140, kt: 15, gust: 5 }, { from: 320, kt: 15, gust: 5 }]) {
  let up = 0, bk = 0, lat = 0; const S = fly(F.newState('runway', w), off, 60, (s) => { if (!up && s.flown) up = along(s); if (!up) lat = Math.max(lat, Math.abs(aside(s))); bk = Math.max(bk, Math.abs(F.read(s).bank)); }), q = w ? `${w.from}/${w.kt}` : 'calm';
  ok(S.mode === 'fly' && !S.tail, 'take-off, ' + q + ': ' + S.why); within(up, 650, 1250, 'the run, m, ' + q); ok(F.read(S).h > 200, 'climbing, ' + q); ok(lat < 18, 'still on the runway with nobody steering, ' + q + ': ' + lat.toFixed(1)); ok(deg(bk) < 8, 'wings level, ' + q + ': ' + deg(bk).toFixed(1)); near(S.gear, 0, 0, 'wheels folded, ' + q);
}
{ const S = fly(F.newState('runway'), { thr: 1, flaps: 1 }, 30); ok(F.what(S, { ...C0, thr: 1 }) === 'rotate', 'it says when to raise the nose'); }
{ const S = fly(F.newState('runway'), { gear: false }, 5); ok(S.gear === 1 && S.mode === 'fly', 'the wheels stay out on the ground'); }
// stopping a take-off at 100 kt
{ let go = true; const S = fly(F.newState('runway'), (s) => { if (kt(s.V) > 100) go = false; return { thr: go ? 1 : 0, flaps: 1, brake: !go }; }, 60); ok(S.mode === 'fly' && Math.hypot(...S.v) < 0.5 && along(S) < 1600, 'stopped at ' + along(S).toFixed(0)); }

// the computers: hands off it keeps its path, height and bank
const cruise = (S) => ({ thr: S.thr, gear: false });
{ const S = fly(F.newState('air'), cruise, 60); near(S.p[1], 900, 12, 'height after a minute'); near(kt(S.V), 210, 6, 'speed'); near(deg(F.read(S).bank), 0, 0.2, 'level'); near(aside(S), 0, 20, 'straight on'); }
{ let t = 0, h0 = 0; const S = F.newState('air'); fly(S, (s) => ({ thr: 0.24, gear: false, roll: s.t < 2 ? 1 : 0 }), 6); const b = F.read(S).bank, x = F.read(S).hdg; within(deg(b), 20, 33, 'banked after 2 s of stick'); fly(S, { thr: 0.24, gear: false }, 60, (s) => { h0 = Math.max(h0, Math.abs(s.p[1] - 900)); }); near(F.read(S).bank, b, 0.03, 'and it keeps the bank'); ok(h0 < 25, 'and the height: ' + h0.toFixed(0)); }
{ let mx = 0; const S = fly(F.newState('air'), { thr: 0.5, gear: false, roll: 1 }, 30, (s) => { mx = Math.max(mx, F.read(s).bank); }); within(deg(mx), 42, 48, 'the most bank'); fly(S, { thr: 0.4, gear: false }, 15); near(deg(F.read(S).bank), 33, 2, 'let go: back to the bank it keeps'); ok(S.mode === 'fly', 'safe'); }
// a turn takes room: its radius follows V² / (g tan bank)
{ const S = fly(F.newState('air'), (s) => ({ thr: 0.22, gear: false, roll: s.t < 1.65 ? 1 : 0 }), 12), r = F.read(S), a = r.hdg, V = S.V, b = r.bank; fly(S, { thr: 0.22, gear: false }, 10); const w = ((F.read(S).hdg - a + 360) % 360) * Math.PI / 180 / 10; near(V / w, V * V / (9.81 * Math.tan(b)), 260, 'turn radius, m'); ok(V / w > 1500, 'a wide turn'); }
// the stick held back at idle, in each flap setting: it does not stall, and glides down steadily
for (const fl of [0, 1, 2]) { let st = 0, vmin = 1e9, dv = 0; const S = F.newState('high'); fly(S, { thr: 0, flaps: fl, gear: false, pitch: 1 }, 75, (s) => { if (s.stall) st++; vmin = Math.min(vmin, s.V / F.vstall(Math.round(s.fl), s.p[1])); if (s.t > 45) dv = Math.max(dv, -s.v[1]); }); ok(st === 0, 'no stall, flaps ' + fl); ok(vmin > 1.0, 'above the stall speed, flaps ' + fl + ': ' + vmin.toFixed(2)); ok(dv < 22, 'without diving, flaps ' + fl + ': ' + dv.toFixed(0)); ok(F.what(S, { ...C0, gear: false, pitch: 1 }) === 'prot', 'and it says why'); }
// rough air
{ let bk = 0; const S = fly(F.newState('air', { from: 90, kt: 20, gust: 12 }), cruise, 60, (s) => { bk = Math.max(bk, Math.abs(F.read(s).bank)); }); ok(S.mode === 'fly' && deg(bk) < 6, 'steady in gusts: ' + deg(bk).toFixed(1)); near(S.p[1], 900, 60, 'height in gusts, with nobody holding it'); }

// the way in: guided to the long runway only, the wheels down, and a landing
{ const S = F.newState('final'), a = F.approach(S); ok(a && a.id === '05' && a.say === 'on', 'on the path to 05'); near(a.d, 6300, 5, 'its distance, m'); near(S.gear, 1, 0, 'wheels down'); S.p[1] += 90; ok(F.approach(S).say === 'hi', 'too high'); S.p[1] -= 160; ok(F.approach(S).say === 'lo', 'too low'); }
{ const S = F.newState('final'); S.p = [-2000, 105, 0]; S.v = [71, -3.7, 0]; S.q = F.qaxis([0, 0, 1], 0.04); ok(F.approach(S) === null, 'not guided to a short runway'); }
const land = (S) => { const r = F.read(S), d = 300 - along(S), path = Math.max(0, d * Math.tan(3 * Math.PI / 180)) + 3.3, fl = r.h < 17, cr = Math.max(-20, Math.min(20, -aside(S) * 0.05 - ((S.v[0] * R.right[0] + S.v[2] * R.right[2]) * 0.6)));
  return { thr: r.h < 9 || S.wheels ? 0 : 0.27 + (71 - S.V) * 0.06, flaps: 2, brake: S.wheels > 0 && land.brake, roll: S.wheels ? 0 : Math.max(-0.6, Math.min(0.6, (cr * Math.PI / 180 - r.bank) * 3)),
    yaw: S.wheels ? Math.max(-0.6, Math.min(0.6, F.adiff(50 - Math.max(-6, Math.min(6, aside(S) * 0.4)), r.hdg) * 0.08 + S.w[1] * 2)) : r.h < 5 ? Math.max(-1, Math.min(1, F.adiff(50, r.hdg) * 0.12)) : 0, pitch: S.wheels ? 0 : fl ? Math.max(-0.2, Math.min(1, (-Math.max(0.8, r.h * 0.2) - S.v[1]) * 0.5)) : Math.max(-0.5, Math.min(0.5, (path - S.p[1]) * 0.03 + (-0.0524 * Math.hypot(S.v[0], S.v[2]) - S.v[1]) * 0.25)) }; };
for (const w of [null, { from: 50, kt: 15, gust: 5 }, { from: 130, kt: 12, gust: 4 }, { from: 330, kt: 12, gust: 4 }]) for (const br of [false, true]) {
  land.brake = br; let at = 0, sp = 0, rv = 0, V0 = 0; const q = (w ? `${w.from}/${w.kt}` : 'calm') + (br ? ', brakes' : ''), S = fly(F.newState('final', w), land, 160, (s) => { if (!at && s.wheels) { at = along(s); V0 = s.V; } sp = Math.max(sp, s.spoil || 0); rv = Math.max(rv, s.rev || 0); });
  ok(S.mode === 'fly', 'landed, ' + q + ': ' + S.why); within(at, 150, 900, 'touchdown, m, ' + q); within(kt(V0), 110, 145, 'speed there, ' + q); ok(Math.hypot(...S.v) < 0.5, 'stopped, ' + q); ok(Math.abs(aside(S)) < 20 && along(S) < 2300, `on the runway, ${q}: ${along(S).toFixed(0)}, ${aside(S).toFixed(0)}`); ok(sp > 0.95, 'spoilers, ' + q); ok(br ? rv > 0.9 : rv === 0, 'reverse thrust, ' + q); ok(!S.tail, 'tail clear, ' + q); land[br ? 'b' : 'a'] = along(S) - at;
}
ok(land.b < land.a * 0.75, `brakes and reverse stop it sooner: ${land.b.toFixed(0)} and ${land.a.toFixed(0)} m`);
{ const S = fly(F.newState('final'), { thr: 0.25, flaps: 2 }, 120); ok(S.why === 'hard', 'without raising the nose it lands too hard: ' + S.why); }
{ const S = F.newState('final'); fly(S, (s) => ({ ...land(s), gear: false }), 160); ok(S.why === 'belly', 'without its wheels: ' + S.why); }
{ const S = F.newState('final'); S.gear = 0; fly(S, { thr: 0.25, flaps: 2, gear: false }, 1); ok(F.what(S, { ...C0, gear: false, thr: 0.25 }) === 'geardn', 'it reminds one of the wheels'); }
{ const S = F.newState('runway'); fly(S, (s) => ({ thr: 1, flaps: 1, pitch: s.V > 45 ? 1 : 0 }), 40); ok(S.mode === 'fly', 'pulling too early does no harm: ' + S.why); }

// every line it can show has words
{ const src2 = src.slice(src.indexOf('function labels()')); for (const k of ['toflap', 'spool', 'gearup', 'geardn', 'flup', 'fast', 'prot', 'spoil', 'rev']) ok(src2.includes(k + ': '), 'words for ' + k); }
ok(FL.planes().join() === 'trainer,glider,floatplane,airliner,helicopter,drone,balloon', 'offered on the page');
ok(FL.fromLink('airliner', 'arrive').ex === 'arrive' && FL.toLink('airliner', 'depart') === '#fly/airliner/depart', 'its links');
// the autopilot flies each exercise to its end, in calm air and in three winds
for (const id of ['depart', 'wide', 'arrive']) for (const w of [null, { from: 50, kt: 15, gust: 5 }, { from: 130, kt: 12, gust: 4 }, { from: 330, kt: 12, gust: 4 }]) {
  const q = id + (w ? ` ${w.from}/${w.kt}` : ' calm'), X = F.exNew(id), S = F.newState(X.def.start, w), C = { ...C0, thr: S.thr, flaps: S.fl, gear: S.gear !== 0 }; let t = 0, st = 0;
  while (S.t < 240 && S.mode === 'fly' && t < 40) { F.fly(S, X, C, 1 / 60); for (let i = 0; i < 2; i++) F.step(S, F.steady(S, C)); F.exCheck(X, S, C); if (S.stall) st++; if (X.done) t += 1 / 60; }
  ok(X.done, `${q}: step ${X.i + 1} not done, ${S.why || 'still flying'}, ${JSON.stringify(X.m)}`); ok(S.mode === 'fly', q + ', and it goes on well for 40 s: ' + S.why); ok(!st && !S.tail, q + ': no stall, no tail strike'); if (id === 'wide') { near(S.p[1], 900, 60, q + ': the height'); near(F.adiff(F.read(S).hdg, 140), 0, 8, q + ': the heading'); }
  if (id === 'arrive') ok(aside(S) < 15 && along(S) < 1700, q + ': stopped on the runway');
}
// its shape: whole numbers of triangles, nothing broken, and the parts where the flight model has them
{ const m = FL.PLANES.airliner.model(), f = FL.PLANES.airliner.model({ far: true }), NF = 19; for (const a of [m.tri, f.tri]) { ok(a.length % (3 * NF) === 0 && a.every(Number.isFinite), 'a sound mesh'); }
  let lo = 9, tip = 0, nose = 0, tail = 0, eng = 9; for (let i = 0; i < m.tri.length; i += NF) { const [x, y, z] = m.tri.slice(i, i + 3); lo = Math.min(lo, y); tip = Math.max(tip, z); nose = Math.max(nose, x); tail = Math.min(tail, x); if (Math.abs(z - 5.8) < 0.3 && x > 1 && x < 6.2) eng = Math.min(eng, y); }
  near(lo, -FL.PLANES.airliner.cg, 0.03, 'the wheels reach the ground'); near(tip, 17.9, 0.3, 'half the span'); near(nose - tail, 37.5, 0.5, 'its length'); near(eng, -2.55, 0.03, 'the bottom of the engines'); ok(f.tri.length < m.tri.length * 0.55, 'the parked ones are lighter: ' + f.tri.length / 57 + ' and ' + m.tri.length / 57); console.log('triangles', m.tri.length / 57, f.tri.length / 57); }
FL.plane('trainer'); ok(F.newState('runway').gear === undefined, 'the trainer has none of it');
console.log(`airliner: ${n} checks passed`);
