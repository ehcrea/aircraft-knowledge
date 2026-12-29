// The discovery flights: the three landmarks, finding places in any order, starting again, and the trips flown by the autopilot.
import fs from 'node:fs'; import assert from 'node:assert';
const FLY = new Function('t', fs.readFileSync(new URL('../game/fly.js', import.meta.url), 'utf8') + '; return FLY;')((x) => x), F = FLY.sim;
let n = 0; const ok = (v, m) => { n++; assert.ok(v, m); }, D = Math.hypot, SC = FLY.scenery();
const seg = (x, z, P) => Math.min(...P.slice(1).map(([bx, bz], i) => { const [ax, az] = P[i], ex = bx - ax, ez = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez))); return D(x - ax - t * ex, z - az - t * ez); }));

// ---- the landmarks stand on the ground, clear of trees, roads, pads and the ways in to the runways
{ F.built(); const B = F.bridge(), T = FLY.trees();
  for (const [name, L, r] of [['castle', F.CASTLE, 40], ['windmill', F.MILL, 26], ['bridge', B, 45], ['farm', F.FARM, 28]]) {
    ok(!T.some((t) => D(t.x - L.c[0], t.z - L.c[1]) < r), name + ': no tree stands in it');
    ok(F.PADS.every((A) => D(A.c[0] - L.c[0], A.c[1] - L.c[1]) > 300), name + ': far from the pads');
    ok(F.RWYS.every((R) => { const x = L.c[0] - R.A[0], z = L.c[1] - R.A[2], u = x * R.dir[0] + z * R.dir[2], v = x * R.right[0] + z * R.right[2]; return Math.abs(v) > 600 || u < -9000 || u > R.len + 9000; }), name + ': clear of the runways and the ways in to them');
    if (name !== 'bridge') ok(SC.roads.every((P) => seg(L.c[0], L.c[1], P) > 12), name + ': not on a road'); }
  for (const L of [F.CASTLE, F.MILL]) for (let a = 0; a < 6.3; a += 0.4) { const r = L === F.MILL ? 4.7 : 29, h = FLY.meshH(L.c[0] + Math.cos(a) * r, L.c[1] + Math.sin(a) * r); ok(h > L.b - 3 && h < L.b + 2.2, 'its foot reaches the ground, and its door is not buried'); }
  // the bridge: over the river as drawn, its road meeting the farm road at both ends, with the water passing under the arches
  ok(SC.river.some((q) => D(q[0] - B.c[0], q[1] - B.c[1]) < 1), 'the bridge stands over the river');
  ok(Math.abs((SC.river[25][0] - SC.river[23][0]) * B.n[0] + (SC.river[25][1] - SC.river[23][1]) * B.n[1]) < 1e-6, 'and crosses it squarely');
  for (const [s, P] of [[-F.BR0, SC.roads[3]], [F.BR0, SC.roads[4]]]) { const q = B.at(s, 0); ok(D(q[0] - P[0][0], q[1] - P[0][1]) < 0.01, 'the road starts where the bridge ends'); ok(Math.abs(B.deck(s) - FLY.meshH(...q) - 0.45) < 0.1, 'at the same height'); }
  for (const [m, h, H] of B.arches) { ok(B.deck(m) > B.y - 0.5 + H + 0.5, 'there is stone between arch and road'); ok(B.deck(m - h) > B.y && B.deck(m + h) > B.y, 'the road stays above the water'); }
  ok(B.arches[0][0] + B.arches[0][1] < B.arches[1][0] - B.arches[1][1] - 1.5, 'a pier stands between two arches');
  ok(Math.abs(B.arches[2][0]) + B.arches[2][1] > 12, 'the arches span the river'); 
  const w = FLY.worldMesh(); let bad = 0; for (let i = 0; i < w.length; i++) if (!Number.isFinite(w[i])) bad++; ok(!bad, 'the world has no broken corner'); ok(w.length / 57 < 46000, 'and stays small enough'); }

// ---- flying into them ends the flight; passing near does not
{ const on = (L, u, v) => [L.c[0] + Math.cos(L.a) * u - Math.sin(L.a) * v, L.c[1] + Math.sin(L.a) * u + Math.cos(L.a) * v], C = F.CASTLE, M = F.MILL, B = F.bridge();
  for (const [u, v, , h] of F.TOWERS) { const [x, z] = on(C, u, v); ok(F.solid([x, C.b + h - 1, z]), 'a tower is solid'); ok(!F.solid([x, C.b + h + 3, z]), 'the air above it is not'); }
  ok(!F.solid([...on(C, 0, 0), 0].map((q, i, a) => (i === 1 ? C.b + 4 : i === 2 ? a[1] : q))), 'the courtyard is open'); ok(F.solid([M.c[0], M.b + 9, M.c[1]]) && F.solid([M.hub[0], M.hub[2] + 8, M.hub[1]]), 'the mill and its sails');
  ok(F.solid([B.c[0], B.deck(0) - 1, B.c[1]]) && !F.solid([B.c[0], B.deck(0) + 3, B.c[1]]), 'the bridge, not the air over it');
  for (const id of ['trainer', 'glider', 'floatplane', 'airliner', 'helicopter']) { FLY.plane(id); for (const [dy, end] of [[14, 'stopped'], [120, 'fly']]) { const s = F.newState('air') .p ? F.newState(id === 'glider' ? 'high' : 'air') : null, [x, z] = on(C, -23, -17), v = s.v, l = D(v[0], v[2]); s.p = [x - v[0] / l * 90, C.b + dy, z - v[2] / l * 90]; s.v = [v[0], 0, v[2]];
    for (let k = 0; k < 120 * 6 && s.mode === 'fly'; k++) F.step(s, F.steady(s, { pitch: 0, roll: 0, yaw: 0, thr: s.lever != null ? s.lever : s.thr, flaps: 0 })); ok(s.mode === end && (end === 'fly' || s.why === 'built' || s.why === 'wing' || s.why === 'belly' || s.why === 'prop'), id + ' at ' + dy + ' m: ' + s.mode + ' ' + s.why); } }
  FLY.plane('trainer'); }

// ---- the trips: found in any order, each once, and none by being far away
const thrOf = (s) => (s.lever != null ? s.lever : s.thr), CLR = { trainer: 150, helicopter: 40, airliner: 350 }, only = process.argv[2];
for (const id of ['trainer', 'helicopter', 'airliner']) { if (only && only !== id) continue; FLY.plane(id); ok(F.trips.length === 1, id + ' has a trip'); for (const T of F.trips) {
  const N = T.trip.length, at = (X, s, k) => { const q = T.trip[k]; s.p = [q.p[0] + 20, F.surf(...q.p) + (q.low ? 30 : 300), q.p[1]]; return F.exCheck(X, s, {}); }, ends = N === 5 ? [[4, 2, 1, 3, 0], [2, 1, 4, 3, 0]] : id === 'helicopter' ? [[2, 3, 1, 0], [1, 2, 0, 3]] : [[3, 2, 1, 0], [1, 3, 0, 2]];
  for (const order of [[...Array(N).keys()], ...ends]) { const X = F.exNew(T.id), s = F.newState('air'); s.p = [-9000, 400, 0]; ok(!F.exCheck(X, s, {}) && !X.i, 'nothing found from far away');
    order.forEach((k) => { s.t += 7; ok(F.nextPlace(X) != null && !X.found.includes(F.nextPlace(X)), 'the mark shows a place still to find'); ok(at(X, s, k), id + ': found ' + k); ok(X.found[X.i - 1] === k && F.cardOf(X, s) === k, 'its card shows'); ok(!at(X, s, k), 'the next one waits until the card has been read'); });
    ok(X.done && X.found.length === N && new Set(X.found).size === N, 'all found, each once'); s.t += 12; ok(F.cardOf(X, s) === -1, 'the card goes'); ok(F.nextPlace(X) == null, 'no mark at the end'); }
  // starting, and starting again after a stop: in the air, well clear of the ground, pointing at the next place, and staying up
  for (let k = 0; k < N; k++) { const X = F.exNew(T.id); X.found = [...Array(k).keys()]; X.i = k; const s = F.newState(T.start); F.tripStart(s, X); const r = F.read(s), q = T.trip[k].p, b = Math.atan2(q[0] - s.p[0], s.p[2] - q[1]) * 180 / Math.PI;
    ok(r.h > CLR[id] && Math.abs(F.adiff(b, r.hdg)) < 2 && Math.abs(F.adiff(r.trk, r.hdg)) < 2, id + ': start ' + k + ' points at its place and flies that way'); const c = thrOf(s); for (let i = 0; i < 120 * 30; i++) F.step(s, F.steady(s, { pitch: 0, roll: 0, yaw: 0, thr: c, flaps: 0, gear: false })); ok(s.mode === 'fly' && F.read(s).h > 30, id + ': and flies on with the hands off ' + k + ' ' + s.why + Math.round(F.read(s).h)); }
  // Show me, at 30 and at 60 frames a second
  for (const hz of [30, 60]) { const X = F.exNew(T.id), s = F.newState(T.start), C = { pitch: 0, roll: 0, yaw: 0, thr: thrOf(s), flaps: 0, gear: false, auto: true }; F.tripStart(s, X); let low = 1e9, last = 0, gap = 0, up = 0, t = 0; const seen = [], gaps = [];
    for (let k = 0; k < hz * 600 && t < 30 && s.mode === 'fly'; k++) { F.fly(s, X, C, 1 / hz); F.advance(s, id === 'trainer' ? C : (q) => F.steady(q, C), 1 / hz); if (F.exCheck(X, s, C)) { gaps.push(Math.round(s.t - last)); gap = Math.max(gap, s.t - last); last = s.t; seen.push(X.card.k); } if (X.done) t += 1 / hz; const r = F.read(s), q = F.nextPlace(X); if (!X.done && !(T.trip[q].low)) low = Math.min(low, r.h); up = Math.max(up, Math.abs(r.bank)); }
    console.log(T.id, hz + ' Hz', s.mode, s.why, 'places after', gaps.join('+') + ' s, lowest', Math.round(low) + ' m, bank', up.toFixed(2));
    ok(X.done && s.mode === 'fly', id + ': the autopilot finds them all and flies on: ' + X.found + ' ' + s.why); ok(seen.join() === [...Array(N).keys()].join(), 'in their order: ' + seen); ok(gap < 125, 'no more than about two minutes between places: ' + Math.round(gap)); ok(low > (id === 'helicopter' ? 50 : 120) && up < 0.65, 'high and gentle: ' + Math.round(low) + ' m, ' + up); }
  // a child's flight: only left and right, now and then, for four minutes; the flight help keeps it off the ground
  let seed = 3; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647; let down = 0, lowest = 1e9;
  for (let g = 0; g < 6; g++) { const X = F.exNew(T.id), s = F.newState(T.start); F.tripStart(s, X); const c = id === 'trainer' ? 0.7 : thrOf(s); let roll = 0, u = 0; if (g > 2 && id !== 'trainer') { s.p[1] = Math.max(...[0, 1, 2, 3, 4, 5].map((k) => F.surf(s.p[0] + s.v[0] * k * 4, s.p[2] + s.v[2] * k * 4))) + CLR[id] * 0.8; }
    for (let k = 0; k < 120 * 240 && s.mode === 'fly'; k++) { if (s.t > u) { roll = rnd() < 0.5 ? 0 : rnd() < 0.5 ? -1 : 1; u = s.t + 0.3 + rnd() * (roll ? 1.5 : 6); } F.step(s, F.steady(s, { pitch: 0, roll, yaw: 0, thr: s.t < 0.1 ? thrOf(s) : c, flaps: 0, gear: false, auto: true })); lowest = Math.min(lowest, F.read(s).h); }
    if (s.mode !== 'fly') { down++; console.log('child', g, s.why, Math.round(s.t), s.p.map(Math.round).join()); } }
  console.log(id, 'child: lowest', Math.round(lowest) + ' m'); ok(down === 0, id + ': the child stays in the air: ' + down + ' of 6 came down');
} }
console.log(n + ' checks passed');
