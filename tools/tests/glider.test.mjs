// Checks the glider in Let's fly!: its glide, stall, airbrakes, landing on one wheel, the rising air and the variometer.
// Run: node tools/tests/glider.test.mjs
import fs from 'node:fs';
import assert from 'node:assert/strict';

const src = fs.readFileSync(new URL('../game/fly.js', import.meta.url), 'utf8');
const fresh = (wx, tod) => { const FL = new Function('t', src + '; return FLY;')((x) => x); FL.plane('glider'); FL.weather(wx || 'few'); FL.timeOfDay(tod || 'midday'); return FL; };
const kt = (v) => v * 3600 / 1852, deg = (a) => a * 180 / Math.PI;
let n = 0;
const ok = (v, w) => { n++; assert.ok(v, w); };
const near = (a, b, tol, w) => { n++; assert.ok(Math.abs(a - b) <= tol, `${w}: got ${a}, want ${b} ± ${tol}`); };
const within = (a, lo, hi, w) => { n++; assert.ok(a >= lo && a <= hi, `${w}: got ${a}, want ${lo} to ${hi}`); };
const fly = (F, S, C, secs, each) => { for (let i = 0; i < secs * 120 && S.mode === 'fly'; i++) { F.step(S, F.steady(S, Object.assign({ thr: 0, pitch: 0, roll: 0, yaw: 0, flaps: 0, brake: false, auto: true }, typeof C === 'function' ? C(S) : C))); if (each) each(S, i); } return S; };

// still air: at night there are no thermals
{
  const FL = fresh('few', 'night'), F = FL.sim; ok(F.thermals(0, 0, 9000).length === 0, 'no thermals at night');
  // from its numbers: the best glide ratio and the least sink
  let best = [0, 0], sink = [9, 0];
  for (let V = F.vstall(0) * 1.02; V < 60; V += 0.1) { const c = F.coef(F.trimAlpha(V, 0, 0), 0), ld = c.cl / c.cd; if (ld > best[0]) best = [ld, V]; if (V / ld < sink[0]) sink = [V / ld, V]; }
  near(best[0], 34, 0.7, 'best glide ratio, as in the lesson'); near(kt(best[1]), 50, 2, 'best glide speed, kt'); within(sink[0], 0.6, 0.72, 'least sink, m/s'); within(kt(F.vstall(0)), 36, 40, 'stall, kt');
  // hands off for a minute from the start: steady, and nearly that ratio
  const S = F.newState('high'), p0 = [...S.p]; near(S.thr, 0, 0, 'no throttle'); let lo = 99, hi = 0;
  fly(F, S, {}, 60, (s) => { lo = Math.min(lo, s.V); hi = Math.max(hi, s.V); });
  within((S.p[0] - p0[0]) / (p0[1] - S.p[1]), 31, 35, 'glide ratio flown hands off'); ok(hi - lo < 1.5, 'steady speed'); within(S.vario, -0.95, -0.65, 'the variometer shows the sink');
  // throttle does nothing, and nothing is heard of an engine or propeller
  const T = F.newState('high'); fly(F, T, { thr: 1 }, 20); near(T.V, S.V, 1.5, 'the throttle does nothing'); near(T.prop, 0, 0, 'no propeller'); near(F.hear(T, 0, false).eng, 0, 0, 'no engine sound');
  // the stall, flown
  let at = 0; fly(F, F.newState('high'), (s) => ({ pitch: Math.min(1, s.t / 25), roll: 0.001 }), 45, (s) => { if (!at && s.al > 0.2) at = kt(s.V); }); near(at, kt(F.vstall(0, 500)), 2.5, 'flown stall speed, kt');
  // airbrakes: half and fully out, held at about the same speed, and back in
  const ratio = (fl) => { const B = F.newState('high'); fly(F, B, { flaps: fl }, 12); const a = [...B.p]; fly(F, B, { flaps: fl }, 20); return (B.p[0] - a[0]) / (a[1] - B.p[1]); };
  const b1 = ratio(1), b2 = ratio(2); within(b1, 10, 15, 'airbrakes half out'); within(b2, 6, 9, 'airbrakes fully out');
  // a turn set up and let go: it goes on turning, steadily, and sinks little
  const U = F.newState('high'); fly(F, U, (s) => ({ roll: s.t < 1.5 ? 1 : 0 }), 60); within(deg(F.read(U).bank), 30, 45, 'the turn goes on'); within(U.v[1], -1.6, -0.9, 'sink in the turn');
  // a push and a pull settle within half a minute
  for (const p of [-0.6, 0.6]) { const Q = F.newState('high'); fly(F, Q, (s) => ({ pitch: s.t < 3 ? p : 0 }), 35); near(Q.V, S.V, 1.5, `speed after a ${p < 0 ? 'push' : 'pull'}`); near(Q.v[1], S.v[1], 0.4, 'and sink'); }
  // pulling up from a dive is not rising air: the needle hardly moves, though the glider climbs
  const D = F.newState('high'); fly(F, D, (s) => ({ pitch: s.t < 6 ? -0.5 : s.t < 9 ? 0.5 : 0 }), 9); let up = 0, va = 0; fly(F, D, {}, 6, (s) => { up = Math.max(up, s.v[1]); va = Math.max(va, s.vario); }); ok(up > 3, 'it climbs after the dive'); ok(va < 0.2, 'the variometer is not fooled');
}

// the wheels: standing with a helper at the wing, landing, and one wing down at the end
{
  const F = fresh('few', 'night').sim, S = F.newState('runway'); fly(F, S, {}, 5); near(S.p[1], F.P.cg, 0.06, 'standing height'); near(deg(F.read(S).bank), 0, 0.5, 'wings level'); near(deg(F.read(S).pitch), 0, 3, 'nearly level');
  for (const wind of [null, { from: 40, kt: 10, gust: 4 }]) {
    const L = F.newState('final', wind); let vy = 0, at = 0;
    fly(F, L, (s) => {
      const r = F.read(s), h = s.p[1] - F.P.cg, path = Math.max(0, 150 - s.p[0]) * 0.062, low = h < 7, crs = Math.max(-0.2, Math.min(0.2, -(s.p[2] + s.v[2] * 6) * 0.012));
      if (!s.wheels) vy = s.v[1]; else if (!at) at = s.p[0];
      const want = low ? -0.35 - 0.16 * Math.max(0, h) : null, el = (s.V - 28) * 0.05 - s.w[2] * 0.8;
      return { flaps: s.wheels ? 2 : low ? 1 : h > path + 6 ? 2 : h > path - 6 ? 1 : 0, brake: s.wheels > 0 && s.V < 18, roll: s.wheels ? 0 : (crs - r.bank) * 2, yaw: s.wheels && s.V > 2 ? Math.max(-1, Math.min(1, (90 - r.hdg) * 0.08 - s.p[2] * 0.06)) : 0, pitch: low ? Math.max(-0.2, Math.min(0.9, (want - s.v[1]) * 0.4)) : Math.max(-0.4, Math.min(0.4, el)) };
    }, 200);
    ok(L.mode === 'fly' && L.landed, `lands${wind ? ' in wind' : ''}: ${L.mode} ${L.why}, ${vy.toFixed(1)} m/s`); within(at, 0, 500, 'touches down on the runway'); ok(vy > -1.5, 'gently'); ok(L.p[0] < 840 && Math.abs(L.p[2]) < 15, 'stops on it');
    within(Math.abs(deg(F.read(L).bank)), 5, 13, 'one wing down at the end'); ok(L.V < 6, 'at rest');
  }
  const H = F.newState('final'); Object.assign(H, { p: [100, 12, 0], v: [28, -4, 0] }); fly(F, H, { pitch: -0.3, flaps: 2 }, 5); ok(H.mode === 'stopped', 'a hard landing stops the flight');
}

// the rising air
{
  const FL = fresh('few'), F = FL.sim; FL.restart('high'); const S = F.newState('high'), L = F.thermals(S.p[0], S.p[2], 1500), q = L.sort((a, b) => Math.hypot(a.x - S.p[0], a.z - S.p[2]) - Math.hypot(b.x - S.p[0], b.z - S.p[2]))[0];
  ok(q, 'a thermal near the start'); within(q.x - S.p[0], 600, 1200, 'ahead of the start, m'); within(q.R, 135, 175, 'its size, m');
  const g = F.ground(q.x, q.z), at = (dx, y) => F.rising([q.x + dx, y, q.z]);
  within(at(0, 600), 3.4, 4.3, 'in the middle, m/s'); ok(at(80, 600) > 2.5 && at(80, 600) < at(0, 600), 'weaker further out'); ok(at(2 * q.R, 600) < -0.3, 'sinking air around it'); near(at(0, g + 1), 0, 0.05, 'none on the ground'); near(at(0, q.top + 1), 0, 1e-9, 'none in the cloud');
  const total = (wx, tod) => { FL.weather(wx); FL.timeOfDay(tod); return F.thermals(0, 0, 4000).length; };
  for (const wx of ['overcast', 'rain', 'mist']) ok(total(wx, 'midday') === 0, 'none in ' + wx); for (const tod of ['dawn', 'dusk', 'night']) ok(total('few', tod) === 0, 'none at ' + tod); ok(total('clear', 'midday') > 3 && total('scattered', 'morning') > 3, 'some in clear weather and in the morning');
  // each stands under a cloud that is drawn, and moves with it
  FL.weather('scattered'); FL.timeOfDay('midday'); const W = FL.WX.scattered.wind, A = F.newState('high', W), a = F.thermals(q.x, q.z, 50)[0]; for (let i = 0; i < 600; i++) FL.drift(A, 0.1); const w = F.windAt(A, 300);
  const b = F.thermals(a.x + w[0] * 60, a.z + w[2] * 60, 60)[0]; ok(b, 'it drifts with the wind'); near(b.x - a.x, w[0] * 60, 1, 'as fast as the air at its height');
  // the trainer does not feel it
  FL.plane('trainer'); const T = F.newState('air'); T.p = [b.x, 600, b.z]; F.step(T, { thr: 0.6 }); near(T.wv[1], 0, 0, 'the trainer flies in still air as before');
}

// flown: the first thermal, circling by hand, in each weather that has thermals
for (const wx of ['few', 'scattered', 'broken', 'clear']) {
  const FL = fresh(wx), F = FL.sim; FL.restart('high'); const S = F.newState('high', FL.WX[wx].wind); let g = null, lo = 1e9, hi = 0, stalls = 0;
  fly(F, S, (s) => {
    const L = F.thermals(s.p[0], s.p[2], 2500), d0 = (c) => Math.hypot(c.x - (g ? g.x : s.p[0]), c.z - (g ? g.z : s.p[2])); g = L.sort((a, b) => d0(a) - d0(b))[0];
    const r = F.read(s), dx = s.p[0] - g.x, dz = s.p[2] - g.z, d = Math.hypot(dx, dz), wv = s.wv, trk = Math.atan2(s.v[2] - wv[2], s.v[0] - wv[0]), want = Math.atan2(dz, dx) + Math.PI / 2 + Math.max(-1.35, Math.min(1.35, (d - 85) / 90));
    const e = Math.atan2(Math.sin(want - trk), Math.cos(want - trk)), bank = d < 260 ? Math.max(0.2, Math.min(0.75, 0.62 + e * 0.6)) : Math.max(-0.5, Math.min(0.5, e * 1.2));
    return { roll: Math.max(-1, Math.min(1, (bank - r.bank) * 2.5)), pitch: Math.max(-0.3, Math.min(0.5, (s.V - 26.5) * 0.05 - s.w[2] * 0.8 + (1 / Math.cos(r.bank) - 1) * 0.5)) };
  }, 240, (s, i) => { if (i % 2 === 0) FL.drift(s, 1 / 60); lo = Math.min(lo, s.p[1]); hi = Math.max(hi, s.p[1]); if (s.al > 0.2) stalls++; });
  ok(S.mode === 'fly' && stalls < 60, `circling in ${wx}: no stall`); ok(hi - lo > (wx === 'clear' ? 80 : 150), `gains height in ${wx}: ${(hi - lo).toFixed(0)} m`); ok(hi < g.top + 40, 'and not above the cloud base');
}

// the variometer's sound: higher and faster the better the climb, silent in a normal glide, low and steady in strong sink
{
  const FL = fresh(), F = FL.sim, B = F.beep; ok(B(1).on && B(3).hz > B(1).hz && B(3).rate > B(1).rate, 'beeps with the climb'); ok(!B(0).on && !B(-0.8).on, 'silent in a glide'); ok(B(-3).on && B(-3).rate === 0 && B(-3).hz < 300, 'a low tone in sink'); ok(B(50).hz < 1300 && B(-50).hz >= 180, 'within bounds');
  const S = F.newState('high'); fly(F, S, {}, 2); ok(F.hear(S, 0, true).beep, 'heard in the glider'); FL.plane('trainer'); const T = F.newState('air'); F.step(T, {}); ok(F.hear(T, 0, false).beep === null, 'not in the trainer');
  ok(FL.fromLink('glider', 'soar').plane === 'glider' && FL.fromLink('glider', 'soar').ex === 'soar' && FL.planes().includes('glider'), 'offered on the page'); ok(FL.toLink('glider', 'best') === '#fly/glider/best', 'with links of its own');
}

// "Show me": the autopilot flies each exercise in each weather, moving the controls no faster than the keys do
for (const [id, list] of [['best', ['clear', 'few', 'scattered', 'broken', 'overcast', 'rain']], ['soar', ['few']], ['brakes', ['clear', 'few', 'scattered', 'broken', 'overcast', 'rain']]]) for (const wx of list) for (let seed = 0; seed < 3; seed++) {
  const FL = fresh(wx), F = FL.sim; FL.exercise(id); FL.weather(wx); const X = F.exNew(id), S = F.newState(X.def.start, FL.WX[wx].wind), C = { pitch: 0, roll: 0, yaw: 0, thr: 0, flaps: S.fl, brake: false, auto: true }; if (id === 'soar') S.p[2] += seed * 120 - 120; if (id === 'best') ok(F.thermals(0, 0, 9000).length === 0, 'still air for the glide'); let stalls = 0;
  for (let i = 0; i < 400 * 120 && !X.done && S.mode === 'fly'; i++) { if (i % 2 === 0) { F.fly(S, X, C, 1 / 60); FL.drift(S, 1 / 60); } F.step(S, F.steady(S, { ...C })); if (S.t > 1.5 && S.stall) stalls++; F.exCheck(X, S, C); }
  ok(X.done && S.mode === 'fly', `${id} shown in ${wx}: step ${X.i}, ${S.mode} ${S.why || ''} at ${S.t.toFixed(0)} s`); ok(stalls < 60, id + ': no stall'); if (id === 'best' && (wx === 'few' || wx === 'clear')) within(X.m.ratio, 32, 36, 'the glide ratio it measures'); if (id === 'soar') within(S.t, 60, 330, 'time to gain 150 m, s'); if (process.env.V) console.log(id, wx, seed, S.t.toFixed(0), X.m.ratio, stalls);
}

// the shape: sound numbers, light enough for a phone, its wheels, skid and wingtips where the flight has them
{
  const FL = fresh(), G = FL.PLANES.glider, M = G.model(), N = 19, V = M.tri.length / N; ok(M.tri.every(Number.isFinite), 'the shape has sound numbers'); within(V / 3, 8000, 22000, 'triangles'); ok(!M.prop, 'no propeller');
  let lo = 9, wide = 0, tail = 9; for (let i = 0; i < V; i++) { const [x, y, z] = [M.tri[i * N], M.tri[i * N + 1], M.tri[i * N + 2]]; if (Math.abs(x + 0.2) < 0.02) lo = Math.min(lo, y); if (Math.abs(x + 5.1) < 0.02) tail = Math.min(tail, y); wide = Math.max(wide, Math.abs(z)); }
  near(lo, -1.05, 0.02, 'the wheel touches the ground'); near(tail, -0.55, 0.02, 'the skid'); near(wide, 9, 0.06, 'half the span');
  const K = G.cockpit(); for (const k in K) ok(K[k].length % (3 * N) === 0 && K[k].every(Number.isFinite), 'cockpit ' + k);
}

console.log(`glider: ${n} checks passed`);
