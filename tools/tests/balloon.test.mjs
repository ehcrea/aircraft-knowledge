// Checks the balloon in Let's fly!: its warmth and lift, the wind in layers, the height help, landings, quicker time, and what stops a flight.
// Run: node tools/tests/balloon.test.mjs   (SAY=1 prints the numbers)
import fs from 'node:fs';
import assert from 'node:assert/strict';

const src = fs.readFileSync(new URL('../game/fly.js', import.meta.url), 'utf8');
const FL = new Function('t', src + '; return FLY;')((x) => x), F = FL.sim; FL.plane('balloon');
const P = F.P, CG = P.cg, N = P.balloon;
let n = 0;
const tell = (...a) => process.env.SAY && console.log(...a);
const ok = (v, w) => { n++; assert.ok(v, w); };
const near = (a, b, tol, w) => { n++; tell(w, a); assert.ok(Math.abs(a - b) <= tol, `${w}: got ${a}, want ${b} ± ${tol}`); };
const within = (a, lo, hi, w) => { n++; tell(w, a); assert.ok(a >= lo && a <= hi, `${w}: got ${a}, want ${lo} to ${hi}`); };
const C0 = { thr: 0, pitch: 0, roll: 0, yaw: 0, flaps: 0, brake: false, burn: false, vent: false };
const fly = (S, C, secs, each) => { for (let i = 0; i < secs * 120 && S.mode === 'fly'; i++) { F.step(S, F.steady(S, { ...C0, ...(typeof C === 'function' ? C(S) : C) })); if (each) each(S, i / 120); } return S; };
const high = (S) => S.p[1] - CG - F.grass(S.p[0], S.p[2]), speed = (S) => Math.hypot(S.v[0], S.v[2]), hot = (S) => S.T - 273.15;
const speeds = (C, at) => { const S = F.newState('air'), out = []; fly(S, C, Math.max(...at) + 0.1, (s, t) => { if (at.some((q) => Math.abs(q - t) < 0.004)) out.push(s.v[1]); }); return out; };

ok(!P.soon && FL.planes().includes('balloon'), 'offered on the page');
// the lift is the lesson's own: its calculator for 2,200 m³, 10 °C outside
const page = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8'), line = page.match(/ {2}balloon\(V, to, ti\) \{.*\},/)[0], lesson = new Function('return ({' + line + '}).balloon')();
for (const t of [60, 80, 100, 120]) near(F.carries(t + 273.15, 0), lesson(2200, 10, t).m, 0.5, `kg lifted at ${t} °C`);
near(F.carries(F.levelT(200, 560), 200), 560, 0.01, 'the level temperature carries it'); within(F.levelT(200, 560) - 273.15, 80, 86, '°C for level flight at 200 m');

// the wind turns with the height and never jumps; close to the ground it is weak
{
  const to = (y) => { const w = F.windAt({ p: [0, y, 0] }, 200); return (Math.atan2(w[0], -w[2]) * 180 / Math.PI + 360) % 360; };
  near(to(200), 334, 3, 'low wind to the north-north-west'); near(to(330), 80, 1, 'then to the east'); near(to(460), 190, 1, 'then to the south'); near(to(1500), 200, 1, 'and so on up');
  let was = F.windAt({ p: [0, 0, 0] }, 200); for (let y = 1; y < 1000; y++) { const w = F.windAt({ p: [0, y, 0] }, 200); ok(Math.hypot(w[0] - was[0], w[2] - was[2]) < 0.2, 'no jump at ' + y); was = w; }
  const g = F.windAt({ p: [0, P.at[1] && 34, 0] }, 1); within(Math.hypot(g[0], g[2]), 0.5, 2, 'm/s at the ground of the valley');
}
// the place it lifts off from: open, dry, nearly level, far from the runways
{
  const [x, z] = P.at; let lo = 1e9, hi = -1e9; for (let u = -30; u <= 30; u += 5) for (let v = -30; v <= 30; v += 5) { const g = F.grass(x + u, z + v); lo = Math.min(lo, g); hi = Math.max(hi, g); } within(hi - lo, 0, 2, 'metres of slope across 60 m');
  ok(!F.inRiver(x, z) && !F.onLake(x, z) && !F.trees().some((t) => Math.hypot(t.x - x, t.z - z) < 25), 'no water or trees there'); for (const R of F.RWYS) ok(Math.hypot(x - R.c[0], z - R.c[1]) > 4000, 'at least 4 km from runway ' + R.ids[0]);
}
// it waits on the ground, and lifts off after some seconds of burning
{
  const S = F.newState('pad'), p = [...S.p]; fly(S, {}, 60); ok(S.wheels && !S.flown && Math.hypot(S.p[0] - p[0], S.p[2] - p[2]) < 0.5, 'waits where it is'); ok(F.what(S, C0) === 'bstill', 'and says so');
  let up = 0; fly(S, { burn: true }, 25, (s, t) => { if (!up && !s.wheels) up = t; }); within(up, 4, 14, 'seconds of burning to lift off'); fly(S, {}, 0.1); const to = S.hp.hh; let top = 0; fly(S, {}, 240, (s) => { top = Math.max(top, s.p[1]); }); near(top, to, 4, 'climbs to the height it was heading for'); near(S.p[1], to, 3, 'and stays there');
}
// slow to answer: without the help, as in the plan's table
{
  const a = speeds((s) => ({ raw: true, burn: s.t < 4 }), [10, 20, 30, 50]); within(a[0], 0.1, 0.3, '4 s of burning: after 10 s'); within(Math.max(...a), 0.3, 0.6, 'its best climb'); ok(a[1] > a[0] && a[3] < 0.15, 'later than the burn, and over after 50 s');
  const b = speeds((s) => ({ raw: true, burn: s.t < 8 }), [10, 30, 40]); within(b[1], 0.9, 1.5, '8 s of burning'); ok(b[1] > 2 * b[0], 'most of it after the flame is out');
  const c = speeds((s) => ({ raw: true, vent: s.t < 4 }), [10, 30]); within(c[0], -1.3, -0.6, 'the vent for 4 s: after 10 s'); within(c[1], -3, -2, 'after 30 s'); const d = speeds({ raw: true }, [60]); within(d[0], -2.2, -1.2, 'nothing for a minute');
}
// the help holds a height with short burns, as pilots do
{
  const S = F.newState('air'); fly(S, {}, 60); let lo = 1e9, hi = -1e9, burns = 0, was = false, on = 0; const g = S.gas; fly(S, {}, 600, (s) => { lo = Math.min(lo, s.p[1]); hi = Math.max(hi, s.p[1]); const f = s.flame > 0.5; if (f && !was) burns++; was = f; on += f ? 1 / 120 : 0; });
  within(hi - lo, 0, 3, 'metres up and down in ten minutes'); within(600 / burns, 22, 42, 'seconds from burn to burn'); within(on / burns, 3, 6, 'seconds each'); within((g - S.gas) * 6, 15, 30, 'kg of gas an hour');
}
// wherever it starts in the air, it stays at that height if nobody touches anything
for (const w of ['low', 'air', 'high']) { const S = F.newState(w), y = S.p[1]; let far = 0; fly(S, {}, 90, (s) => { far = Math.max(far, Math.abs(s.p[1] - y)); }); within(far, 0, 4, `metres from its first height (${w})`); }
// never too hot, too fast or too high with the help; without it the burner still stops at 120 °C
{
  const S = F.newState('air'); let T = 0, v = 0, h = 0; fly(S, { burn: true }, 500, (s) => { T = Math.max(T, hot(s)); v = Math.max(v, s.v[1]); h = Math.max(h, s.p[1]); }); within(T, 90, 111, 'hottest with the help'); within(v, 3, 5, 'fastest climb with the help'); within(h, 860, 920, 'highest above the lake with the help');
  const R = F.newState('air'); T = 0; fly(R, { burn: true, raw: true }, 200, (s) => { T = Math.max(T, hot(s)); }); within(T, 115, 120.5, 'hottest without it'); ok(F.what(R, C0) === 'bhot', 'and it says so');
}
// landings: the vent held all the way is soft, and the balloon stays down; left alone without the help it is firm but fine; a cold drop is not
{
  const S = F.newState('low'); let v = 0; fly(S, { vent: true }, 100, (s) => { if (!s.wheels) v = s.v[1]; }); ok(S.landed && S.mode === 'fly', 'down: ' + S.why); within(-v, 0.2, 1.5, 'm/s at the ground'); const p = [...S.p]; fly(S, {}, 60); ok(S.landed && Math.hypot(S.p[0] - p[0], S.p[2] - p[2]) < 0.3 && F.what(S, C0) === 'bdown', 'and stays there');
  fly(S, { burn: true }, 50); ok(!S.wheels && S.mode === 'fly', 'a long burn lifts it off again');
  const D = F.newState('air'); fly(D, { vent: true, raw: true }, 120); ok(D.why === 'hard', 'dropping like a stone ends the flight: ' + D.why);
  const A = F.newState('low'); fly(A, (s) => ({ vent: s.t < 25 }), 90); ok(A.mode === 'fly' && !A.wheels && high(A) > 5, 'let go on the way down, and it stays up');
}
// what it may not touch
{
  const drop = (x, z, h = 25) => { const S = F.newState('air'); S.p = [x, F.grass(x, z) + CG + h, z]; S.v = [0, -1, 0]; S.T -= 6; for (let i = 0; i < 120 * 60 && S.mode === 'fly' && !S.wheels; i++) { F.step(S, C0); S.p[0] = x; S.p[2] = z; } return S.why; };
  ok(drop(-400, 2900) === 'wet', 'the lake'); { const q = F.bridge().c; ok(drop(q[0], q[1]) === 'built', 'the bridge'); }
  const t = F.trees().find((q) => Math.hypot(q.x + 1340, q.z - 4320) < 1500); ok(drop(t.x, t.z) === 'tree', 'a tree'); { const q = F.trees().find((v) => !v.round && 11.5 * v.s * v.ys > 13 && Math.hypot(v.x + 1340, v.z - 4320) < 2500 && !F.trees().some((w) => w !== v && Math.hypot(w.x - v.x - 7, w.z - v.z) < 9)); ok(drop(q.x + 7, q.z, 20) === 'tree', 'the cloth against a tall tree'); } ok(drop(...F.CASTLE.c.map((v, i) => v + [-22, -18][i]), 40) === 'built', 'the castle');
  for (const h of F.homes().slice(-3)) ok(drop(h.x, h.z, 40) === 'built', 'a house'); ok(drop(...P.at) === '', 'open grass is fine');
  { let r = null; FL.scenery().river.forEach(([x, z], i) => { if (!r && i > 6 && i < 60 && !F.trees().some((q) => Math.hypot(q.x - x, q.z - z) < 30) && Math.hypot(x - F.bridge().c[0], z - F.bridge().c[1]) > 90) r = [x, z]; }); ok(drop(...r) === 'wet', 'the river'); }
  // its widest part, and its foot
  near(Math.max(...Array.from({ length: 220 }, (_, i) => F.girth(i / 10))), N.R, 0.01, 'its widest'); ok(F.girth(1) < 1 && F.girth(N.top + 0.1) === 0, 'narrow at the basket, nothing above its top');
}
// the loop: castle, lake, farm and down again, choosing only heights, with a new choice every 2, 10 or 30 s
for (const every of [2, 10, 30]) {
  const S = F.newState('pad'), goal = [[...F.CASTLE.c, 300], [-400, 2900, 300], [-640, 4905, 400]], at = []; let k = 0, want = 230, low = 1e9, i = 0;
  const pick = (q) => { const a = (Math.atan2(q[0] - S.p[0], S.p[2] - q[1]) * 180 / Math.PI - 310 + 720) % 360 + 310; let b = 230, e = 1e9; for (let h = 200; h <= 560; h += 10) { const d = Math.abs(F.layerAt(h).to - a); if (d < e) { e = d; b = h; } } return b; };
  let C = { burn: true }; fly(S, () => {
    if (i++ % (every * 120) === 0 && goal[k]) { want = pick(goal[k]); }
    if (!goal[k]) return (C = { vent: true }); const to = S.v[1] > 0.1 ? F.headed(S) : S.p[1]; if (i % 60 === 0) C = to < want - 12 ? { burn: true } : S.p[1] > want + 25 ? { vent: true } : {}; return C;
  }, 1500, (s) => { const q = goal[k]; if (s.t > 90 && q) low = Math.min(low, high(s)); if (q && Math.hypot(s.p[0] - q[0], s.p[2] - q[1]) < q[2]) { k++; at.push(Math.round(s.t)); } });
  tell('found at', at.join(' '), 'down at', S.p.map(Math.round).join(), S.why); ok(k === 3, `finds all three, choosing every ${every} s: ${k}`); ok(S.mode === 'fly' && S.landed, `and lands: ${S.mode} ${S.why}`); within(low, 30, 300, 'lowest on the way'); within(at[2], 400, 1000, 'seconds to the third');
}
// a child who presses at random never comes down hard: not in the first two minutes, nor in ten
{
  let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647; const ends = {};
  for (let r = 0; r < 24; r++) { const S = F.newState('pad'); let C = {}, t = 0; const vents = r % 2; fly(S, (s) => { if (s.t >= t) { t = s.t + 1 + rnd() * 9; const q = rnd(); C = q < 0.45 ? { burn: true } : vents && q < 0.6 ? { vent: true } : {}; } return C; }, 600, (s) => { if (s.t < 120) ok(s.mode === 'fly', 'nothing ends in the first two minutes: ' + s.why); }); ends[S.why || 'fine'] = (ends[S.why || 'fine'] || 0) + 1; }
  tell('random flights end', ends); ok(!ends.hard && !ends.tip, 'never hard: ' + JSON.stringify(ends)); ok((ends.fine || 0) >= 20, 'and mostly still flying: ' + JSON.stringify(ends));
}
// quicker time: only where nothing is close; and the same flight, in the same steps, at any pace and picture rate
{
  const S = F.newState('low'); ok(F.calm(S, null), 'high up it is allowed'); S.p[1] -= 100; ok(!F.calm(S, null), 'not near the ground'); ok(!F.calm(F.newState('pad'), null), 'nor on it'); const T = F.newState('air'), X = { found: [], def: { near: 300, trip: [{ p: [T.p[0] + 350, T.p[2]] }] } }; ok(!F.calm(T, X), 'nor near a place to find'); X.found = [0]; ok(F.calm(T, X), 'but once found it is');
  const run = (hz, k) => { const Q = F.newState('pad'); for (let i = 0; i < 120 * hz / k; i++) F.advance(Q, (s) => F.steady(s, { ...C0, burn: s.t < 20 || s.t > 60 && s.t < 64, vent: s.t > 90 && s.t < 100 }), k / hz); return Q.p; };
  const a = run(60, 1); for (const [hz, k] of [[30, 1], [60, 3], [30, 3]]) { const b = run(hz, k); near(Math.hypot(...a.map((v, i) => v - b[i])), 0, 0.15, `the same flight at ${hz} pictures and ${k}×`); }
}
// the gas lasts more than two hours at one height, and an empty bottle is said and ends the burning
{ within(N.gas / (22 / 3600) / 3600, 2, 4, 'hours of gas'); const S = F.newState('air'); S.gas = 0.02; fly(S, { burn: true }, 5); ok(S.gas === 0 && S.flame < 0.01 && F.what(S, C0) === 'bgas', 'no gas, no flame'); }
// its shape: sound numbers, not too many triangles for a phone, the right size, and nobody and nothing standing in something else
{ const m = P.model(), all = [m.tri, m.para, m.crew], pts = (T) => { const o = []; for (let i = 0; i < T.length; i += 19) o.push([T[i], T[i + 1], T[i + 2]]); return o; }; ok(all.every((T) => T.length && T.every(Number.isFinite)), 'its shape'); within(m.tri.length / 57, 8000, 14000, 'triangles');
  const Y = pts(m.tri).map((q) => q[1]); near(Y.reduce((x, y) => Math.min(x, y)), -CG, 0.001, 'stands on its basket'); near(pts(m.tri).reduce((x, q) => Math.max(x, Math.hypot(q[0], q[2])), 0), N.R, 0.02, 'as wide as its flight says'); within(pts(m.para).reduce((x, q) => Math.max(x, q[1]), -9), N.top - CG - 0.15, N.top - CG, 'its top');
  for (const q of pts(m.crew)) { ok(q[1] > -CG + 0.14, 'feet on the floor'); if (q[1] < 0.5) { ok(Math.abs(q[0]) < 0.72 && Math.abs(q[2]) < 0.56, 'the crew inside the basket'); if (q[1] < 0.3) for (const x of [-0.55, 0.55]) for (const z of [-0.39, 0.39]) ok(Math.hypot(q[0] - x, q[2] - z) > 0.128, 'and not in a gas bottle'); } }
  // the vent's cloth is larger than its hole, and lies just under the edge
  let r = 9; for (const q of pts(m.tri)) if (q[1] > N.top - CG - 0.5) r = Math.min(r, Math.hypot(q[0], q[2])); const w = pts(m.para).reduce((x, q) => Math.max(x, Math.hypot(q[0], q[2])), 0); ok(r > 2 && w > r + 0.15, `the vent closes its hole: ${w} over ${r}`); }
// the field it lifts off from: open round the balloon, all of it on the ground, its grass clear of the van
{ const f = F.fieldMesh(), L = F.LAWN; ok([f.ground, f.things, f.grass, f.flower].every((T) => T.length && T.every(Number.isFinite)), 'the field'); within(f.things.length / 57, 2000, 16000, 'triangles on the field');
  for (let i = 0; i < f.things.length; i += 19) { ok(Math.hypot(f.things[i] - L.c[0], f.things[i + 2] - L.c[1]) > N.R + 2, 'nothing under the balloon'); ok(f.things[i + 1] > F.grass(f.things[i], f.things[i + 2]) - 0.6, 'nothing buried'); }
  const S = F.newState('pad'); S.p = [L.van[0], F.grass(...L.van) + CG + 2, L.van[1]]; ok(F.brush(S) === 'built', 'the van is solid'); }
// its sound: a roar with the flame, a hiss with the vent, and near silence between, with a bird, a dog near the farm, and the basket's creak
{ const S = F.newState('air'), q = F.hear(S, 0, false).wind; fly(S, { burn: true }, 1); ok(F.hear(S, 0, false).wind > 8 * q, 'the burner roars, and between burns it is quiet'); const V = F.newState('air'); fly(V, { vent: true, raw: true }, 1); ok(F.hear(V, 0, false).hiss > 2 * F.hear(F.newState('air'), 0, false).hiss, 'the vent hisses');
  const set = (x, z, h) => { const s = F.newState('air'); s.p = [x, F.grass(x, z) + h, z]; const o = new Set(); for (let i = 0; i < 60; i++) { const c = F.calls(s, () => i / 60); o.add(c.k); within(c.g, 0, 0.21, 'how loud'); } return [...o].sort().join(' '); }; ok(set(...P.at, 5) === 'bird creak dog' || set(...P.at, 5) === 'bird creak', 'low down'); ok(set(...F.FARM.c, 60) === 'bird creak dog', 'at the farm'); ok(set(-3000, 3000, 500) === 'creak', 'high up'); }
// the other aircraft keep their own wind, weather and time of day
{ FL.plane('trainer'); FL.weather('rain'); FL.timeOfDay('dusk'); FL.plane('balloon'); ok(FL.weatherNow() === 'few' && FL.todNow() === 'dawn', 'the balloon flies on a calm dawn'); FL.weather('rain'); ok(FL.weatherNow() === 'few', 'and not in the rain'); FL.weather('clear'); ok(FL.weatherNow() === 'clear', 'a clear sky is fine'); FL.plane('trainer'); ok(FL.weatherNow() === 'rain' && FL.todNow() === 'dusk', 'afterwards the weather is as it was'); }
// the exercises and the trip, flown by the autopilot at 30 and 60 pictures a second; it lands softly each time
FL.plane('balloon');
{
  ok(P.ex.map((e) => e.id).join() === 'float,layers,touch' && F.trips.length === 1, 'three exercises and a trip'); ok(FL.fromLink('balloon', 'layers').ex === 'layers' && FL.fromLink('balloon', 'morning').ex === 'morning' && FL.toLink('balloon', 'float') === '#fly/balloon/float', 'links');
  for (const id of ['float', 'layers', 'touch', 'morning']) for (const hz of [30, 60]) {
    const X = F.exNew(id), S = F.newState(X.def.start), C = { thr: 0, pitch: 0, roll: 0, yaw: 0 }; if (X.found) F.tripStart(S, X); let low = 1e9, i = 0, was = 0, both = 0;
    while (!X.done && S.mode === 'fly' && S.t < 1300) { F.fly(S, X, C, 1 / hz); if (C.burn && C.vent) both++; F.advance(S, (s) => F.steady(s, C), 1 / hz); F.exCheck(X, S, C); if (X.i !== was) { ok(X.i === was + 1, 'one step at a time'); was = X.i; } if (S.t > 60 && !S.wheels && !(X.found ? X.found.length === 3 : id === 'touch')) low = Math.min(low, F.agl(S)); }
    tell(id, hz, S.t, low); ok(X.done, `${id} at ${hz}: ${S.mode} ${S.why} step ${X.i}`); ok(!both, 'never burns with the vent open'); ok(low > 40, `${id} stays clear of the ground: ${low}`); if (id === 'touch' || X.found) { ok(S.landed && Math.abs(S.down) < 1.5, `soft: ${S.down}`); } within(S.t, 60, 1200, id + ' takes');
  }
  // doing nothing, and only burning, finish nothing that asks for more
  for (const id of ['float', 'layers', 'touch']) for (const c of [{}, { burn: true }]) { const X = F.exNew(id), S = F.newState(X.def.start); fly(S, c, 200, (s) => F.exCheck(X, s, c)); ok(!X.done, `${id} is not done by itself`); }
  // any open field ends the trip, but only once the places are found; and a stopped trip goes on in the air
  { const X = F.exNew('morning'), S = F.newState('low'); fly(S, { vent: true }, 100); ok(S.landed, 'down'); F.exCheck(X, S, {}); ok(!X.found.includes(3), 'not at the first landing'); X.found = [0, 1, 2]; X.i = 3; F.exCheck(X, S, {}); ok(X.done, 'the last landing counts'); }
  for (const got of [[0], [0, 1], [0, 1, 2]]) { const X = F.exNew('morning'); X.found = got; X.i = got.length; const S = F.tripStart(F.newState('pad'), X); within(F.agl(S), 150, 260, 'goes on this high'); ok(!S.wheels && S.mode === 'fly', 'in the air'); fly(S, {}, 60); ok(S.mode === 'fly' && F.agl(S) > 100, 'and stays there'); }
}
// the wind ladder: a wind near enough to each direction the exercises and the trip need
{ const S = F.newState('air'); within(Math.abs(((F.layerAt(F.layerFor(79)).to - 79 + 540) % 360) - 180), 0, 5, 'towards the ring'); for (const [a, b] of [[F.CASTLE.c, [-400, 2900]], [[-400, 2900], F.FARM.c]]) { const w = Math.atan2(b[0] - a[0], a[1] - b[1]) * 180 / Math.PI, h = F.layerFor(w); within(Math.abs(((F.layerAt(h).to - w + 540) % 360) - 180), 0, 20, 'a wind for the trip'); within(h, 150, 640, 'at a height it can reach'); } }
// each thing it says has its words
{ const words = src.slice(src.indexOf("bstill: re("), src.indexOf("bfar: t(") + 8), keys = new Set([...src.slice(src.indexOf('function balloonSays'), src.indexOf('function balloonSays') + 2600).matchAll(/'(b[a-z]{3,6})'/g)].map((q) => q[1])); ok(keys.size >= 14, 'what it says: ' + keys.size); for (const k of keys) ok(new RegExp('\\b' + k + ': (re|t)\\(').test(words), 'words for ' + k); }
console.log(`balloon: ${n} checks passed`);
