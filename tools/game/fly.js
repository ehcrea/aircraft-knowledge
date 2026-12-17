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

  // ---------------- the trainer: typical values for a two-seat trainer, not the data of any one type
  const G = 9.81;
  const P = {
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
  };
  P.W = P.m * G; P.AR = P.b * P.b / P.S; P.k2 = 1 / (Math.PI * P.e * P.AR);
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
  const thrust = (thr, v) => thr * Math.min(P.ts, P.pow / Math.max(v, 5));
  const vstall = (f, h) => Math.sqrt(2 * P.W / (rho(h || 0) * P.S * clmax(f)));

  // ---------------- the ground: the airfield is flat; gentle hills rise around it and fade out far away
  const FIELD = { x0: -700, x1: 1300, z0: -300, z1: 300 };
  const smooth = (u) => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
  function ground(x, z) {
    const dx = Math.max(FIELD.x0 - x, 0, x - FIELD.x1), dz = Math.max(FIELD.z0 - z, 0, z - FIELD.z1), d = Math.hypot(dx, dz);
    const r = Math.hypot(x - 300, z), m = smooth((d - 150) / 900) * (1 - smooth((r - 3300) / 600));
    if (m <= 0) return 0;
    const hills = 55 + 50 * Math.sin(x / 640 + 1.3) * Math.cos(z / 820 - 0.4) + 32 * Math.sin(x / 300 + z / 410) + 16 * Math.cos(x / 170 - z / 230);
    return m * Math.max(0, hills);
  }

  // ---------------- the state, and one fixed step
  // A state: p (centre of gravity, world), v (velocity, world), q (attitude), w (body rates: roll, yaw left, pitch up),
  // the control surfaces as they are (el, ai, ru, fl), the throttle, the time; mode 'fly' or 'stopped' with why.
  function newState(where) {
    const S = { p: [0, 1.124, 0], v: [0, 0, 0], q: [1, 0, 0, 0], w: [0, 0, 0], el: 0, ai: 0, ru: 0, fl: 0, thr: 0, t: 0, mode: 'fly', why: '', prop: 0,
      al: 0, be: 0, V: 0, wheels: 0, stall: false, n: 1, acc: 0 };
    if (where === 'air' || where === 'final' || where === 'high') {
      const h = where === 'final' ? 150 : where === 'high' ? 600 : 300, x = where === 'final' ? -2700 : -1500;
      const V = where === 'final' ? 33.4 : 41.2, a = trimAlpha(V, where === 'final' ? 2 : 0, h);
      S.p = [x, h, 0]; S.v = [V * Math.cos(where === 'final' ? -0.05 : 0), V * Math.sin(where === 'final' ? -0.05 : 0), 0];
      S.q = qaxis([0, 0, 1], a + (where === 'final' ? -0.05 : 0)); S.fl = where === 'final' ? 2 : 0;
      S.thr = where === 'final' ? 0.45 : trimThrottle(V, 0, h);
    }
    return S;
  }
  // the angle of attack that carries the weight at speed V, and the throttle that holds that speed level
  function trimAlpha(V, f, h) {
    const cl = P.W / (0.5 * rho(h || 0) * V * V * P.S);
    let lo = P.aneg, hi = P.as[Math.round(f)];
    for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (coef(m, f).cl < cl) lo = m; else hi = m; }
    return (lo + hi) / 2;
  }
  function trimThrottle(V, f, h) { const a = trimAlpha(V, f, h), D = 0.5 * rho(h || 0) * V * V * P.S * coef(a, f).cd; return clamp(D / thrust(1, V), 0, 1); }

  const STEP = 1 / 120;
  // C: the controls, each -1..1 (pitch up, roll right, yaw right) and thr 0..1, flaps 0..2, brake, auto (auto-rudder)
  function step(S, C) {
    const dt = STEP;
    S.t += dt;
    if (S.mode !== 'fly') return S;
    // the control surfaces follow the controls quickly but not at once; the flaps take about four seconds
    const toward = (v, to, r) => v + clamp(to - v, -r * dt, r * dt);
    S.el = toward(S.el, clamp(C.pitch || 0, -1, 1), 6); S.ai = toward(S.ai, clamp(C.roll || 0, -1, 1), 6);
    S.fl = toward(S.fl, clamp(C.flaps || 0, 0, 2), 0.5); S.thr = toward(S.thr, clamp(C.thr || 0, 0, 1), 1.5);
    const vb = unrot(S.q, S.v), V = len(vb), h = S.p[1], r0 = rho(h);
    const al = V > 2 ? Math.atan2(-vb[1], vb[0]) : 0, be = V > 2 ? Math.asin(clamp(vb[2] / V, -1, 1)) : 0;
    const qbar = 0.5 * r0 * V * V, qn = Math.min(qbar / P.qref, 2.5), sq = Math.sqrt(qn);
    // the auto-rudder keeps turns coordinated: it cancels the ailerons' adverse yaw, the yaw damping and any sideslip
    const rudAuto = C.auto && qn > 0.05 ? 0.27 * S.ai + 4 * be + (2 * sq + 0.3) * -S.w[1] / (1.5 * qn) : 0;
    S.ru = toward(S.ru, clamp((C.yaw || 0) + rudAuto, -1, 1), 6);
    // forces in the body frame: lift across the airflow, drag along it, a side force from sideslip, thrust forward
    const K = coef(al, S.fl);
    let Fb = [thrust(S.thr, V), 0, 0];
    if (V > 0.5) {
      const vh = mul(vb, 1 / V), liftDir = norm(cross([0, 0, 1], vh));
      Fb = add(Fb, add(mul(liftDir, qbar * P.S * K.cl), mul(vh, -qbar * P.S * K.cd)));
      Fb = add(Fb, [0, 0, -qbar * P.S * 0.6 * be]);
    }
    // turning: the tail turns the nose towards the angle of attack the elevator asks for, the ailerons set a roll rate,
    // the fin turns the nose into the airflow; each is weaker at low speed. Accelerations in rad/s².
    const acmd = P.a0 + (S.el > 0 ? P.eUp : P.eDown) * S.el;
    const accPitch = 20 * qn * (acmd - al) - (6 * sq + 0.5) * S.w[2];
    const accRoll = (S.ai * P.roll * Math.min(1, Math.pow(qn, 0.7)) - S.w[0]) * 5 * Math.min(1, sq) - 2 * qn * be;
    const yawR = -S.w[1]; // yaw rate, nose right positive
    const accYawR = 6 * qn * be + 1.5 * qn * S.ru - 0.4 * qn * S.ai - (2 * sq + 0.3) * yawR;
    let Mb = [accRoll * P.I[0], -accYawR * P.I[1], accPitch * P.I[2]];
    // gravity and the wheels, in the world frame
    let F = add(rot(S.q, Fb), [0, -P.W, 0]);
    let wheels = 0;
    const up = [0, 1, 0];
    const wheel = (r, isNose, isSkid) => {
      const pw = add(S.p, rot(S.q, r)), hg = ground(pw[0], pw[2]), pen = hg - pw[1];
      if (pen <= 0) return;
      const vp = add(S.v, rot(S.q, cross(S.w, r)));
      if (S.v[1] < -3.2 && !isSkid) { stop(S, 'hard'); return; }
      if (isSkid) S.tail = S.t;
      const N = Math.max(0, P.k * pen - P.c * vp[1]);
      const st = isNose ? 0.35 * S.ru : 0, fb = rot(S.q, [Math.cos(st), 0, Math.sin(st)]);
      const fw = norm([fb[0], 0, fb[2]]), lw = cross(fw, up);
      const vl = dot(vp, fw), vs = dot(vp, lw), mu = isSkid ? 0.5 : 0.06 + (!isNose && C.brake ? 0.45 : 0);
      const Fl = -clamp(vl * 3000, -mu * N, mu * N), Fs = -clamp(vs * 8000, -0.8 * N, 0.8 * N);
      const Fw = add(mul(up, N), add(mul(fw, Fl), mul(lw, Fs)));
      F = add(F, Fw); Mb = add(Mb, cross(r, unrot(S.q, Fw))); if (!isSkid) wheels++;
    };
    P.mains.forEach((r) => wheel(r, false)); wheel(P.nose, true); wheel(P.skid, false, true);
    if (S.mode !== 'fly') return S;
    for (const [r, what] of P.strike) { const pw = add(S.p, rot(S.q, r)); if (pw[1] < ground(pw[0], pw[2])) { stop(S, what); return S; } }
    // integrate: velocity, then position (semi-implicit Euler); rates, then attitude
    const acc = mul(F, 1 / P.m);
    S.v = add(S.v, mul(acc, dt)); S.p = add(S.p, mul(S.v, dt));
    S.w = [S.w[0] + Mb[0] / P.I[0] * dt, S.w[1] + Mb[1] / P.I[1] * dt, S.w[2] + Mb[2] / P.I[2] * dt];
    const dq = qmul(S.q, [0, S.w[0], S.w[1], S.w[2]]);
    S.q = S.q.map((v, i) => v + 0.5 * dq[i] * dt); const ql = Math.hypot(...S.q); S.q = S.q.map((v) => v / ql);
    S.prop += (S.thr * 55 + (V > 3 ? 6 : 0)) * dt;
    S.al = al; S.be = be; S.V = V; S.wheels = wheels; S.stall = wheels === 0 && al > K.as - 0.035;
    S.n = V > 0.5 ? (qbar * P.S * K.cl) / P.W : 1;
    if (wheels) S.flown = S.flown || false; else S.flown = true;
    if (wheels && S.flown && V < 1) S.landed = true;
    return S;
  }
  function stop(S, why) { S.mode = 'stopped'; S.why = why; S.v = [0, 0, 0]; S.w = [0, 0, 0]; }
  // run a frame of any length as whole fixed steps; the rest carries to the next frame
  function advance(S, C, dt) { S.acc += Math.min(dt, 0.25); while (S.acc >= STEP) { step(S, typeof C === 'function' ? C(S) : C); S.acc -= STEP; } return S; }
  // what the instruments show
  function read(S) {
    const f = rot(S.q, [1, 0, 0]), u = rot(S.q, [0, 1, 0]), rgt = rot(S.q, [0, 0, 1]);
    const pitch = Math.asin(clamp(f[1], -1, 1)), bank = Math.atan2(-rgt[1], u[1]);
    const hdg = (Math.atan2(f[0], -f[2]) * 180 / Math.PI + 360) % 360;
    return { V: S.V, kt: S.V * 3.6 / 1.852, kmh: S.V * 3.6, h: S.p[1] - ground(S.p[0], S.p[2]), vs: S.v[1], al: S.al, pitch, bank, hdg, thr: S.thr, fl: S.fl, stall: S.stall, n: S.n, ground: S.wheels > 0 };
  }
  // what is happening, as the key of one calm sentence (labels() has the words); null while a warning says it instead
  function what(S, C) {
    const r = read(S), kt = r.kt, thr = C.thr;
    if (S.mode !== 'fly') return null;
    if (r.ground) {
      if (r.V < 1 && thr < 0.1) return 'still';
      if (C.brake && r.V > 1) return 'braking';
      if (thr > 0.5) return kt < 50 ? 'roll' : 'rotate';
      return 'taxi';
    }
    if (r.stall) return null;
    const as = coef(0, S.fl).as, ab = Math.abs(r.bank);
    if (r.al > as - 0.09) return 'slow';
    if (ab > 0.8) return 'steep';
    if (ab > 0.26) return 'bank';
    if (r.h < 15 && r.vs < -0.5) return 'flare';
    if (r.vs > 1.5) return thr < 0.35 ? 'zoom' : 'climb';
    if (r.vs < -1.5) return thr < 0.08 ? 'glide' : 'descend';
    return 'level';
  }
  // ---------------- exercises: each sets the plane up and has three steps, checked in order; no scores or timers
  // A step's check gets the state S, the controls C, read(S) as r, and m, the exercise's own memory.
  const held = (m, k, ok, t, secs) => { if (!ok) { m[k] = null; return false; } if (m[k] == null) m[k] = t; return t - m[k] >= secs; };
  const onRunway = (S) => S.p[0] > -60 && S.p[0] < 840 && Math.abs(S.p[2]) < 16;
  const EX = [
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
      (S, C, r) => r.ground && r.V < 1 && onRunway(S)] },
    { id: 'glide', start: 'high', engine: false, link: ['forces', 6], steps: [
      (S, C, r, m) => held(m, 'bg', r.kt > 58 && r.kt < 72, S.t, 5),
      (S, C, r) => S.p[0] > FIELD.x0 && S.p[0] < FIELD.x1 && Math.abs(S.p[2]) < FIELD.z1 && r.h < 150,
      (S, C, r) => r.ground && r.V < 1] },
  ];
  const exNew = (id) => ({ id, def: EX.find((e) => e.id === id), i: 0, done: false, m: {}, hdg: null });
  // check the current step; returns true when a step was just done
  function exCheck(X, S, C) {
    if (!X || X.done || S.mode !== 'fly') return false;
    const r = read(S);
    if (X.hdg != null) { let d = r.hdg - X.hdg; d = ((d + 540) % 360) - 180; X.m.turned = (X.m.turned || 0) + d * Math.PI / 180; }
    X.hdg = r.hdg;
    if (!X.def.steps[X.i](S, C, r, X.m)) return false;
    X.i++; X.m.turned = 0; if (X.i >= X.def.steps.length) X.done = true;
    return true;
  }
  const sim = { P, G, STEP, what, EX, exNew, exCheck, rho, coef, clmax, thrust, vstall, ground, newState, trimAlpha, trimThrottle, step, advance, read, rot, unrot, qaxis };

  // ---------------- drawing (WebGL, browser only)
  // The sun, and the sky's colours: the fog fades far things into the same haze as the sky at the horizon, warmer
  // towards the sun, so the ground and the sky meet without a seam.
  const SUN = norm([0.4, 0.8, 0.3]);
  const SKY = 'vec3 haze(vec3 d){float s=max(dot(d,sun),0.);return vec3(.86,.9,.92)+vec3(1.,.93,.78)*.22*pow(s,8.);}'
    + 'vec3 sky(vec3 d){float h=max(d.y,0.),s=max(dot(d,sun),0.);return mix(haze(d),vec3(.42,.62,.8),pow(h,.55))+vec3(1.,.95,.85)*(.18*pow(s,60.)+.6*pow(s,900.));}';
  // io and ic are per-tree values when trees are drawn instanced (position and size; tint and stretch); everything
  // else draws with them held at (0, 0, 0, 1) and (1, 1, 1, 1)
  const VS = 'attribute vec3 p,n,co,ci,hp,ha;attribute float ch;attribute vec4 io,ic;uniform mat4 VP,Mo;uniform mat3 Nm;uniform vec4 df;uniform float pa;uniform vec3 eye;'
    + 'varying vec3 vn,vco,vci,vw;varying float vd,vk;'
    + 'vec3 rt(vec3 v,vec3 k,float a){return v*cos(a)+cross(k,v)*sin(a)+k*dot(k,v)*(1.-cos(a));}'
    + 'void main(){vec3 q=p,nr=n;float a=ch<.5?0.:ch<1.5?df.x:ch<2.5?df.y:ch<3.5?df.z:ch<4.5?df.w:pa;'
    + 'if(ch>.5&&ch<5.5){q=hp+rt(p-hp,ha,a);nr=rt(n,ha,a);}q=vec3(q.x,q.y*ic.a,q.z)*io.w+io.xyz;'
    + 'vec4 w=Mo*vec4(q,1.);gl_Position=VP*w;vn=Nm*nr;vco=co/255.*ic.rgb;vci=ci/255.*ic.rgb;vw=w.xyz;vd=length(w.xyz-eye);vk=ch;}';
  // Light from the sun, from the blue sky above and bounced warm off the ground; a little shine on the plane (spec);
  // clouds (kind 8) lit softly, as light scatters inside them; and on the ground (kind 6, grass; 7, the mown runway) a soft pattern of grass and fields, faded out with distance,
  // and only where the device has the precision for it (det).
  const FS = '#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\n'
    + 'varying vec3 vn,vco,vci,vw;varying float vd,vk;uniform vec3 eye,sun;uniform vec4 fixc;uniform float spec,det;' + SKY
    + 'float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}'
    + 'float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1.,0.)),f.x),mix(hs(i+vec2(0.,1.)),hs(i+1.),f.x),f.y);}'
    + 'void main(){vec3 d=normalize(vw-eye),c;float al=1.;'
    + 'if(fixc.a>0.){c=fixc.rgb;al=fixc.a;}else{bool f=gl_FrontFacing;vec3 nn=normalize(f?vn:-vn);c=f?vco:vci;'
    + 'if(vk>5.5&&det>0.){float fd=1.-smoothstep(250.,1400.,vd);vec2 q=vw.xz;c*=1.+((ns(q*.11)*.6+ns(q*.55)*.4)-.5)*.2*fd+(ns(q*.012)-.5)*.12;'
    + 'if(vk>6.5)c*=1.+.045*sign(sin(vw.z*.6283))*fd;}'
    + 'float l=max(dot(nn,sun),0.);c*=vk>7.5?mix(vec3(.8,.83,.88),vec3(.97,.98,1.),.5+.5*nn.y)+vec3(.08,.07,.05)*l:mix(vec3(.47,.46,.41),vec3(.55,.58,.62),.5+.5*nn.y)+vec3(1.,.96,.88)*.45*l;'
    + 'if(spec>0.&&l>0.)c+=spec*pow(max(dot(nn,normalize(sun-d)),0.),40.);}'
    + 'float k=1.-exp(-pow(vd/2600.,2.));gl_FragColor=vec4(mix(c,haze(d),k),al);}';
  // the sky: one triangle over the whole picture, each pixel looking along its own ray
  const SVS = 'attribute vec2 a;uniform vec3 R,U,F;varying vec3 d;void main(){gl_Position=vec4(a,.9999,1.);d=F+a.x*R+a.y*U;}';
  const SFS = 'precision mediump float;uniform vec3 sun;varying vec3 d;' + SKY + 'void main(){gl_FragColor=vec4(sky(normalize(d)),1.);}';
  // the final pass (WebGL 2): the finished picture from the off-screen buffer, a touch more colour and contrast, and
  // a soft darkening towards the corners
  const PVS = 'attribute vec2 a;varying vec2 u;void main(){gl_Position=vec4(a,0.,1.);u=a*.5+.5;}';
  const PFS = 'precision mediump float;uniform sampler2D tx;uniform float vg;varying vec2 u;'
    + 'void main(){vec3 c=texture2D(tx,u).rgb;float l=dot(c,vec3(.299,.587,.114));c=clamp(mix(vec3(l),c,1.08),0.,1.);'
    + 'c=mix(c,c*c*(3.-2.*c),.25);vec2 d=u-.5;c*=1.-vg*dot(d,d);gl_FragColor=vec4(c,1.);}';
  // Quality levels: Low, Medium, High. res is the most screen pixels per CSS pixel; msaa the samples of the off-screen
  // buffer (WebGL 2 only); det the ground pattern; lines the plane's outlines; trees how many trees (drawn instanced).
  const LEVELS = [{ res: 1, msaa: 0, det: false, lines: false, trees: 300 }, { res: 1.5, msaa: 2, det: true, lines: true, trees: 700 },
    { res: 2, msaa: 4, det: true, lines: true, trees: 1400 }];
  // Auto quality, stepped from the smoothed frame time ft (s): down a level after 2 s over 20 ms (and on Low, to a
  // lower resolution), up one level after 10 s under 12 ms, but only once a visit, so it never flickers.
  function autoQ(A, dt) {
    A.slow = A.ft > 0.020 ? A.slow + dt : 0; A.fast = A.ft < 0.012 ? A.fast + dt : 0;
    if (A.slow > 2) { if (A.lvl > 0) A.lvl--; else A.low = 0.75; A.slow = 0; A.fast = 0; }
    else if (A.fast > 10 && !A.up && A.lvl < 2) { A.lvl++; A.up = true; A.fast = 0; }
    return A;
  }
  const NF = 19; // floats a vertex: p, n, co, ci, ch, hp, ha
  const hex = (c) => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];

  // The trainer from the anatomy viewer, in body metres: its side-view units are about 107 to the metre, its centre of
  // gravity sits at x 705, y 190, and its z points out of the left wing, so z flips (and each triangle's winding with
  // it). Each moving part gets a hinge: elevator 1, ailerons 2, rudder 3, flaps 4, propeller 5.
  const UPM = 107, body = (x, y, z) => [(x - 705) / UPM, (190 - y) / UPM, -z / UPM];
  function planeMesh(geo) {
    const out = [], lines = [];
    const hinge = (n, mz, rc, ra) => {
      const left = mz > 0, sd = left ? 1 : -1;
      const two = (a, b, dir) => { const A = body(a[0], a[1], a[2] * sd), B = body(b[0], b[1], b[2] * sd); const ax = norm(dir > 0 ? sub(A, B) : sub(B, A)); return [A, ax]; };
      if (n === 22 || n === 23) return [1, ...two([150.7, 194, 0], [132, 192, 170], left ? 1 : -1)];
      if (n === 16) return [2, ...two([632.5, 108.9, 311], [646.6, 102.7, 525], 1)];
      if (n === 25) { const A = body(146, 184, 0), B = body(136, 51, 0); return [3, A, norm(sub(B, A))]; }
      if (n === 15) return [4, ...two([631.5, 116.3, 59], [631.5, 109.6, 289], left ? 1 : -1)];
      if (ra && Math.hypot(...ra) > 0) return [5, body(...rc), norm([ra[0], ra[1], -ra[2]])];
      return [0, [0, 0, 0], [0, 0, 0]];
    };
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

  // Trees, in a fixed, pseudo-random scatter around the field and on the hills (never on the airfield): most are firs
  // (two cones, darker below), some are round, and each has its own size and shade of green. 1,400 are made; each
  // quality level draws the first so many, which are spread evenly because the order is random.
  const GREEN = ['#56764F', '#5E7F5A', '#4F6E4A', '#68875F', '#5A7A4C', '#6E8A58'];
  let TREES = null;
  function trees() {
    if (TREES) return TREES;
    let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const base = hex(GREEN[0]); TREES = [];
    while (TREES.length < 1400) {
      const x = 300 + (rnd() - 0.5) * 5200, z = (rnd() - 0.5) * 5200, hh = 7 + rnd() * 9, rr = 2 + rnd() * 2.4, col = hex(GREEN[Math.floor(rnd() * GREEN.length)]), round = rnd() < 0.3;
      if (x > -760 && x < 1360 && z > -330 && z < 330) continue;
      TREES.push({ x, y: ground(x, z), z, s: rr / 3, ys: round ? 1 : (hh / 11.5) / (rr / 3), tint: col.map((v, k) => v / base[k]), round });
    }
    return TREES;
  }
  // one tree, in its own metres around the foot of its trunk: a fir 11.5 m tall and 3 m wide at the base, or a round
  // tree of the same width; the instance scales and tints it
  const TM = {};
  function treeMesh(round) {
    const key = round ? 'r' : 'f'; if (TM[key]) return TM[key];
    const T = [], cc = (c) => hex(c);
    const triN = (a, b, c, na, nb, nc, col) => {
      if (dot(cross(sub(b, a), sub(c, a)), add(add(na, nb), nc)) < 0) { [b, c] = [c, b]; [nb, nc] = [nc, nb]; }
      [[a, na], [b, nb], [c, nc]].forEach(([v, n]) => T.push(...v, ...norm(n), ...cc(col), ...cc(col), 0, 0, 0, 0, 0, 0, 0));
    };
    const shade = (c, k) => '#' + hex(c).map((v) => Math.min(255, Math.round(v * k)).toString(16).padStart(2, '0')).join('');
    // the trunk, a thin square post
    const tq = (a, b, c, d) => { const n = norm(cross(sub(b, a), sub(c, a))); for (const v of [a, b, c, a, c, d]) T.push(...v, ...n, ...cc('#7A5E44'), ...cc('#7A5E44'), 0, 0, 0, 0, 0, 0, 0); };
    for (let k = 0; k < 4; k++) { const a0 = k * Math.PI / 2 + Math.PI / 4, a1 = a0 + Math.PI / 2, r = 0.55, P = (a, y) => [r * Math.cos(a), y, r * Math.sin(a)]; tq(P(a0, -1), P(a1, -1), P(a1, 2.5), P(a0, 2.5)); }
    const cone = (y0, h, r, col) => {
      for (let s2 = 0; s2 < 8; s2++) {
        const a0 = s2 / 8 * 2 * Math.PI, a1 = (s2 + 1) / 8 * 2 * Math.PI, nA = [Math.cos(a0) * h, r, Math.sin(a0) * h], nB = [Math.cos(a1) * h, r, Math.sin(a1) * h];
        triN([r * Math.cos(a0), y0, r * Math.sin(a0)], [0, y0 + h, 0], [r * Math.cos(a1), y0, r * Math.sin(a1)], nA, add(nA, nB), nB, col);
      }
    };
    if (round) {
      const seg = 7, rings = 4, R0 = 3.75, cy = 5.3, sy = 1.1;
      const pt = (i, j) => { const th = i / seg * 2 * Math.PI, ph = -Math.PI / 2 + j / rings * Math.PI, n = [Math.cos(ph) * Math.cos(th), Math.sin(ph), Math.cos(ph) * Math.sin(th)]; return [[R0 * n[0], cy + R0 * sy * n[1], R0 * n[2]], [n[0], n[1] / sy, n[2]]]; };
      for (let i = 0; i < seg; i++) for (let j = 0; j < rings; j++) {
        const [A, na] = pt(i, j), [B, nb] = pt(i + 1, j), [C3, nc] = pt(i + 1, j + 1), [D3, nd] = pt(i, j + 1), col = shade(GREEN[0], 1.08);
        if (j > 0) triN(A, B, C3, na, nb, nc, col); if (j < rings - 1) triN(A, C3, D3, na, nc, nd, col);
      }
    } else { cone(2, 11.5 * 0.62, 3, shade(GREEN[0], 0.9)); cone(2 + 11.5 * 0.38, 11.5 * 0.62, 2.1, shade(GREEN[0], 1.08)); }
    return (TM[key] = T);
  }

  // The world: hills with field patches, the grass runway with its markers, a hangar, a windsock, trees and clouds.
  function worldMesh(bake) {
    const T = [];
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
    // a far flat plain, then the hills on a 125 m grid, flat-shaded in patches of farmland
    const FAR = 20000; quad([-FAR, -0.6, -FAR], [-FAR, -0.6, FAR], [FAR, -0.6, FAR], [FAR, -0.6, -FAR], '#A9BC8F', 6);
    const N = 64, X0 = 300 - 4000, Z0 = -4000, D = 8000 / N;
    const PATCH = ['#A9BE8E', '#9CB383', '#B5C597', '#C9C28E', '#A3B98B', '#B9C79B'];
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
      const x = X0 + i * D, z = Z0 + j * D, P4 = [[x, z], [x + D, z], [x + D, z + D], [x, z + D]].map(([a, b]) => [a, ground(a, b), b]);
      const pi = Math.floor(i / 3) * 31 + Math.floor(j / 3) * 17, hgt = (P4[0][1] + P4[2][1]) / 2;
      const col = hgt > 120 ? '#B7C49A' : PATCH[(pi * 7 + (pi >> 2)) % PATCH.length];
      tri(P4[0], P4[3], P4[2], col, false, 6); tri(P4[0], P4[2], P4[1], col, false, 6);
    }
    // the runway: 900 m of mown grass, 30 m wide, with white edge markers and threshold bars; it runs east (09)
    const R = (x0, x1, z0, z1, y, col, kind) => quad([x0, y, z0], [x0, y, z1], [x1, y, z1], [x1, y, z0], col, kind);
    R(-60, 840, -15, 15, 0.04, '#C8D7A4', 7);
    for (let x = -60; x <= 840; x += 60) for (const z of [-16, 16]) box(x - 1, x + 1, 0, 0.25, z - 0.4, z + 0.4, '#FFFFFF');
    for (const x0 of [-55, 820]) for (let k = -12; k <= 12; k += 4) R(x0, x0 + 14, k - 1.2, k + 1.2, 0.06, '#FFFFFF');
    // the threshold numbers' place is marked by a darker band, and the centre line is a lighter mown strip
    for (const x0 of [-38, 795]) R(x0, x0 + 6, -9, 9, 0.055, '#B4C691', 7);
    R(-60, 840, -0.6, 0.6, 0.05, '#D6E2B4', 7);
    // a taxiway and apron with the hangar, and the windsock
    R(150, 170, -60, -15, 0.04, '#C8D7A4', 7); R(120, 260, -95, -60, 0.05, '#CFC9B6');
    box(140, 240, 0, 9, -140, -100, '#E9E2D3');
    for (const sg of [1, -1]) quad([140, 9, -120 + sg * 22], [240, 9, -120 + sg * 22], [240, 13, -120], [140, 13, -120], '#1C3A4F');
    box(140.5, 239.5, 0, 7, -100.2, -99.8, '#8E9CA5');
    box(299.8, 300.2, 0, 6, -40.2, -39.8, '#8E9CA5');
    for (let k = 0; k < 5; k++) box(300 + k * 0.9, 301 + k * 0.9, 5.2 - k * 0.07, 6 - k * 0.04 + 0.0, -40.4 + k * 0.07, -39.6 - k * 0.07, k % 2 ? '#FFFFFF' : '#E07B2A');
    // trees, when the device cannot draw them instanced: the first 260, baked into the world
    if (bake) for (const tr of trees().slice(0, 260)) {
      const M = tr.round ? treeMesh(true) : treeMesh(false);
      for (let v = 0; v < M.length; v += NF) {
        const P0 = [M[v] * tr.s + tr.x, M[v + 1] * tr.s * tr.ys + tr.y, M[v + 2] * tr.s + tr.z];
        T.push(...P0, M[v + 3], M[v + 4], M[v + 5], ...[6, 7, 8, 9, 10, 11].map((k) => M[v + k] * tr.tint[(k - 6) % 3]), 0, 0, 0, 0, 0, 0, 0);
      }
    }
    let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    // clouds: a few soft puffs each, flat underneath
    for (let k = 0; k < 26; k++) {
      const x = 300 + (rnd() - 0.5) * 7000, z = (rnd() - 0.5) * 7000, y = 900 + rnd() * 500, sz = 70 + rnd() * 70, np = 3 + Math.floor(rnd() * 3);
      for (let m = 0; m < np; m++) {
        const ox = (m - (np - 1) / 2) * sz * 0.9 + (rnd() - 0.5) * sz * 0.4, oz = (rnd() - 0.5) * sz * 0.8, r = sz * (0.7 + rnd() * 0.5) * (m === Math.floor(np / 2) ? 1.25 : 1);
        ball(x + ox, y, z + oz, r, 0.62, '#FFFFFF', y, 10, 5, 8);
      }
    }
    return T;
  }

  // ---------------- matrices (column-major)
  const persp = (fov, asp, n, f) => { const k = 1 / Math.tan(fov / 2); return [k / asp, 0, 0, 0, 0, k, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]; };
  const look = (e, c, u) => { const z = norm(sub(e, c)), x = norm(cross(u, z)), y = cross(z, x); return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1]; };
  const mm = (a, b) => { const o = new Array(16).fill(0); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let k = 0; k < 4; k++) o[j * 4 + i] += a[k * 4 + i] * b[j * 4 + k]; return o; };
  const model = (S) => { const X = rot(S.q, [1, 0, 0]), Y = rot(S.q, [0, 1, 0]), Z = rot(S.q, [0, 0, 1]); return { M: [...X, 0, ...Y, 0, ...Z, 0, ...S.p, 1], N: [...X, ...Y, ...Z] }; };

  // ---------------- the running game
  const STILL = !!(typeof window !== 'undefined' && window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const G0 = { cv: null, ui: null, gl: null, S: null, keys: {}, ctl: { pitch: 0, roll: 0, yaw: 0, thr: 0, flaps: 0, brake: false, auto: true }, cam: 0, eye: null, run: false, paused: false, t0: 0, buf: null, start: 'runway',
    touch: false, qual: 'auto', A: { lvl: COARSE0() ? 1 : 2, low: 1, slow: 0, fast: 0, up: false, ft: 0 }, dpr: 1, ft: 0, slow: 0, stick: null, tb: false, tr: 0, invert: false, what: { key: null, cand: null, since: 0 }, el: {},
    ex: null, exDone: new Set(), exText: null, onEx: null, engineOff: false, sound: false, au: null, said: { msg: '', t: -99 } };
  const CAMS = 4; // behind, cockpit, side, high
  function COARSE0() { return !!(typeof window !== 'undefined' && window.matchMedia && matchMedia('(pointer: coarse)').matches); }
  // ?flywebgl1 in the address forces the WebGL 1 path, and ?flydebug shows the frame time and quality (both for testing)
  const QS = typeof location !== 'undefined' ? location.search : '';
  function setup(cv) {
    // WebGL 2 draws into its own multisampled buffer, so the canvas needs no antialiasing of its own; WebGL 1 keeps it
    const opt = { alpha: true, premultipliedAlpha: false, stencil: true };
    let gl = !/flywebgl1/.test(QS) && cv.getContext('webgl2', Object.assign({ antialias: false }, opt)), two = !!gl;
    if (!gl) gl = cv.getContext('webgl', Object.assign({ antialias: true }, opt));
    if (!gl) return null;
    const sh = (ty, src) => { const s = gl.createShader(ty); gl.shaderSource(s, src); gl.compileShader(s); return s; };
    const prog = (vs, fs, pre) => { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); if (pre) pre(p); gl.linkProgram(p); return gl.getProgramParameter(p, gl.LINK_STATUS) ? p : null; };
    const pr = prog(VS, FS, (p) => gl.bindAttribLocation(p, 0, 'p')); if (!pr) return null;
    // the sky has its own little program; without it the page's sky-coloured background shows through
    const sp = prog(SVS, SFS), sky = sp && { p: sp, a: gl.getAttribLocation(sp, 'a'), b: gl.createBuffer(), u: {} };
    if (sky) { for (const u of ['R', 'U', 'F', 'sun']) sky.u[u] = gl.getUniformLocation(sp, u); gl.bindBuffer(gl.ARRAY_BUFFER, sky.b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); }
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
    const un = {}; for (const u of ['VP', 'Mo', 'Nm', 'df', 'pa', 'eye', 'sun', 'fixc', 'spec', 'det']) un[u] = gl.getUniformLocation(pr, u);
    // the ground pattern needs full precision in the fragment shader: some phones only have medium
    const hp = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT), high = !!(hp && hp.precision > 0);
    const mk = (arr) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(arr), gl.STATIC_DRAW); return [b, arr.length / NF]; };
    const geo = typeof H3D !== 'undefined' && H3D.geometry ? H3D.geometry('trainer') : null;
    const pm = geo ? planeMesh(geo) : { tri: [], lines: [] };
    // the spinning propeller's disc, in the plane's own coordinates
    const disc = [];
    if (pm.prop) {
      const { c, a, r } = pm.prop, u = norm(cross(a, Math.abs(a[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0])), v = cross(a, u), at2 = (k) => add(c, add(mul(u, r * Math.cos(k / 24 * 2 * Math.PI)), mul(v, r * Math.sin(k / 24 * 2 * Math.PI))));
      for (let k = 0; k < 24; k++) for (const P0 of [c, at2(k), at2(k + 1)]) disc.push(...P0, ...a, 60, 64, 70, 60, 64, 70, 0, 0, 0, 0, 0, 0, 0);
    }
    // the trees' own meshes and, per tree, position and size, then tint and stretch: 8 floats an instance
    let tr = null;
    if (inst) {
      const one = (round) => { const L = trees().filter((x) => x.round === round), b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(L.flatMap((x) => [x.x, x.y, x.z, x.s, ...x.tint, x.ys])), gl.STATIC_DRAW); return { mesh: mk(treeMesh(round)), ib: b, n: L.length }; };
      tr = [one(false), one(true)];
    }
    return { gl, two, pr, at, ia, un, sky, high, inst, post, tr, world: mk(worldMesh(!inst)), plane: mk(pm.tri), lines: mk(pm.lines), disc: mk(disc) };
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
  const ID = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], ID3 = [1, 0, 0, 0, 1, 0, 0, 0, 1];
  function camera(S, dt) {
    const f = rot(S.q, [1, 0, 0]), fh = norm([f[0], 0, f[2]]), side = cross(fh, [0, 1, 0]);
    let want, at;
    if (G0.cam === 1) {
      // the left seat: the pilot's eyes, fixed to the plane, looking a little down over the nose
      const eye = add(S.p, rot(S.q, [-0.05, 0.47, -0.21])); G0.eye = null;
      return { eye, at: add(eye, rot(S.q, [10, -0.6, 0])), up: rot(S.q, [0, 1, 0]), cockpit: true };
    }
    if (G0.cam === 2) { want = add(S.p, add(mul(side, -24), [0, 3, 0])); at = add(S.p, mul(fh, 2)); }
    else if (G0.cam === 3) { want = add(S.p, add(mul(fh, -34), [0, 9, 0])); at = add(S.p, mul(fh, 8)); }
    else { want = add(S.p, add(mul(fh, -13), [0, 3.6 - f[1] * 4, 0])); at = add(S.p, add(mul(fh, 5), [0, 1, 0])); }
    const k = G0.eye ? 1 - Math.exp(-dt * (STILL ? 2.5 : 5)) : 1;
    G0.eye = G0.eye ? add(G0.eye, mul(sub(want, G0.eye), k)) : want;
    G0.eye[1] = Math.max(G0.eye[1], ground(G0.eye[0], G0.eye[2]) + 1.5);
    return { eye: G0.eye, at, up: [0, 1, 0] };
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
    const { gl } = R, P = R.post; if (!P || !P.ok) return;
    if (P.fr) { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, P.fb); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, P.fr); gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.COLOR_BUFFER_BIT, gl.NEAREST); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, w, h); gl.disable(gl.DEPTH_TEST);
    gl.useProgram(P.p); for (const k in R.at) gl.disableVertexAttribArray(R.at[k]);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, P.tex); gl.uniform1i(P.tx, 0); gl.uniform1f(P.vg, 0.35);
    gl.bindBuffer(gl.ARRAY_BUFFER, R.sky.b); gl.enableVertexAttribArray(P.a); gl.vertexAttribPointer(P.a, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.disableVertexAttribArray(P.a); gl.useProgram(R.pr);
  }
  // the trees, one instanced draw for the firs and one for the round ones
  function drawTrees(R, n) {
    const { gl, ia, inst } = R; if (!R.tr || ia.io < 0) return;
    for (const T of R.tr) {
      const k = Math.min(T.n, Math.round(n * T.n / 1400)); if (!k) continue;
      bind(R, T.mesh); gl.bindBuffer(gl.ARRAY_BUFFER, T.ib);
      gl.enableVertexAttribArray(ia.io); gl.vertexAttribPointer(ia.io, 4, gl.FLOAT, false, 32, 0); inst.div(ia.io, 1);
      gl.enableVertexAttribArray(ia.ic); gl.vertexAttribPointer(ia.ic, 4, gl.FLOAT, false, 32, 16); inst.div(ia.ic, 1);
      inst.draw(gl.TRIANGLES, 0, T.mesh[1], k);
      inst.div(ia.io, 0); inst.div(ia.ic, 0); gl.disableVertexAttribArray(ia.io); gl.disableVertexAttribArray(ia.ic);
    }
  }
  // the frame time and quality, top left, with ?flydebug
  function debug(R) {
    if (!/flydebug/.test(QS) || !G0.ui) return;
    const c = G0.ui.getContext('2d'), L = LEVELS[G0.A.lvl], txt = (R.two ? 'WebGL 2' : 'WebGL 1') + ' · ' + ['Low', 'Medium', 'High'][G0.A.lvl] + (G0.qual === 'auto' ? ' (auto)' : '')
      + ' · ' + (G0.ft * 1000).toFixed(1) + ' ms · res ' + G0.dpr.toFixed(2) + (R.two ? ' · MSAA ' + Math.min(L.msaa, R.post ? R.post.max : 0) : '') + ' · trees ' + (R.tr ? L.trees : 260);
    c.save(); c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.font = '600 12px system-ui, sans-serif'; c.fillStyle = 'rgba(11,34,51,.75)'; c.fillRect(8, 8, c.measureText(txt).width + 16, 22); c.fillStyle = '#FFFDF8'; c.fillText(txt, 16, 23); c.restore();
  }
  function draw(dt) {
    const cv = G0.cv, R = G0.gl, S = G0.S; if (!cv || !R || !S) return;
    const { gl, un } = R;
    // the quality level: set by the user, or by Auto from the smoothed frame time (paused frames don't count)
    if (dt > 0) G0.ft = G0.ft ? G0.ft * 0.95 + dt * 0.05 : dt;
    if (G0.qual === 'auto' && dt > 0 && !G0.paused) { G0.A.ft = G0.ft; autoQ(G0.A, dt); }
    const L = LEVELS[G0.A.lvl], dpr = G0.dpr = Math.min(L.res * (G0.A.lvl ? 1 : G0.A.low), (typeof devicePixelRatio !== 'undefined' && devicePixelRatio) || 1);
    // a phone held sideways: the picture takes the screen's height, less the page's header
    if (G0.touch && typeof innerHeight !== 'undefined' && innerWidth > innerHeight && innerHeight < 560) { const hh = Math.max(240, innerHeight - 64) + 'px'; if (cv.style.height !== hh) cv.style.height = hh; }
    else if (cv.style.height && !/clamp/.test(cv.style.height)) cv.style.height = 'clamp(340px, 62vh, 640px)';
    const w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr);
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    if (R.post) { target(R, w, h, L.msaa); gl.bindFramebuffer(gl.FRAMEBUFFER, R.post.ok ? R.post.fb : null); }
    gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clearStencil(0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT);
    const C = camera(S, dt), fov = C.cockpit ? 1.2 : 1.05, asp = w / Math.max(1, h), VP = mm(persp(fov, asp, C.cockpit ? 0.3 : 1, 9000), look(C.eye, C.at, C.up));
    // the sky first, behind everything: each pixel's ray from the camera's forward, right and up directions
    if (R.sky) {
      const z = norm(sub(C.eye, C.at)), x = norm(cross(C.up, z)), y = cross(z, x), tn = Math.tan(fov / 2);
      gl.useProgram(R.sky.p); gl.disable(gl.DEPTH_TEST);
      for (const k in R.at) gl.disableVertexAttribArray(R.at[k]);
      gl.uniform3fv(R.sky.u.R, mul(x, tn * asp)); gl.uniform3fv(R.sky.u.U, mul(y, tn)); gl.uniform3fv(R.sky.u.F, mul(z, -1)); gl.uniform3fv(R.sky.u.sun, SUN);
      gl.bindBuffer(gl.ARRAY_BUFFER, R.sky.b); gl.enableVertexAttribArray(R.sky.a); gl.vertexAttribPointer(R.sky.a, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.disableVertexAttribArray(R.sky.a); gl.useProgram(R.pr);
    }
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
    gl.uniformMatrix4fv(un.VP, false, VP); gl.uniform3fv(un.eye, C.eye); gl.uniform3fv(un.sun, SUN);
    gl.uniform4fv(un.fixc, [0, 0, 0, 0]); gl.uniform4fv(un.df, [0, 0, 0, 0]); gl.uniform1f(un.pa, 0); gl.uniform1f(un.spec, 0); gl.uniform1f(un.det, R.high && L.det ? 1 : 0);
    // the world
    gl.uniformMatrix4fv(un.Mo, false, ID); gl.uniformMatrix3fv(un.Nm, false, ID3);
    gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 1);
    bind(R, R.world); gl.drawArrays(gl.TRIANGLES, 0, R.world[1]);
    drawTrees(R, L.trees);
    // the plane's shadow: the plane itself, squashed flat onto the ground along the sun's rays, its moving surfaces
    // too; the stencil lets each pixel darken once, where the wings overlap the body. It fades as the plane climbs.
    const Mx = model(S), gy = ground(S.p[0], S.p[2]), ht = S.p[1] - gy;
    gl.uniform4fv(un.df, [-S.el * 0.38, S.ai * 0.33, S.ru * 0.45, S.fl * 0.28]); gl.uniform1f(un.pa, S.prop);
    if (ht < 200 && !C.cockpit) {
      const g = gy + 0.15, kx = SUN[0] / SUN[1], kz = SUN[2] / SUN[1];
      gl.uniformMatrix4fv(un.Mo, false, mm([1, 0, 0, 0, -kx, 0, -kz, 0, 0, 0, 1, 0, kx * g, g, kz * g, 1], Mx.M));
      gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
      gl.enable(gl.STENCIL_TEST); gl.stencilFunc(gl.EQUAL, 0, 0xff); gl.stencilOp(gl.KEEP, gl.KEEP, gl.INCR);
      gl.uniform4fv(un.fixc, [0.06, 0.11, 0.14, 0.32 * (1 - ht / 200)]); bind(R, R.plane); gl.drawArrays(gl.TRIANGLES, 0, R.plane[1]);
      gl.disable(gl.STENCIL_TEST); gl.depthMask(true); gl.disable(gl.BLEND); gl.uniform4fv(un.fixc, [0, 0, 0, 0]);
    }
    // the plane, its moving surfaces, and its edge lines
    if (C.cockpit) { gl.disable(gl.POLYGON_OFFSET_FILL); finish(R, w, h); hud(true); debug(R); return; }
    gl.uniformMatrix4fv(un.Mo, false, Mx.M); gl.uniformMatrix3fv(un.Nm, false, Mx.N); gl.uniform1f(un.spec, 0.35);
    bind(R, R.plane); gl.drawArrays(gl.TRIANGLES, 0, R.plane[1]);
    gl.uniform1f(un.spec, 0); gl.disable(gl.POLYGON_OFFSET_FILL);
    // at higher power the blades blur into a faint disc
    if (R.disc[1] && S.thr > 0.15) {
      gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
      gl.uniform4fv(un.fixc, [0.3, 0.32, 0.35, 0.06 + 0.12 * S.thr]); bind(R, R.disc); gl.drawArrays(gl.TRIANGLES, 0, R.disc[1]);
      gl.depthMask(true); gl.disable(gl.BLEND); gl.uniform4fv(un.fixc, [0, 0, 0, 0]);
    }
    if (R.lines[1] && L.lines) { gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.uniform4fv(un.fixc, [0.043, 0.133, 0.2, 0.35]); bind(R, R.lines); gl.drawArrays(gl.LINES, 0, R.lines[1]); gl.disable(gl.BLEND); gl.uniform4fv(un.fixc, [0, 0, 0, 0]); }
    finish(R, w, h); hud(false); debug(R);
  }
  // the instruments, written on a 2D canvas over the 3D one: a strip along the bottom (along the top when the touch
  // controls are showing), the "what is happening" line, and the warnings
  const rr = (c, x, y, w, h, r) => { c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, r); else c.rect(x, y, w, h); };
  function wrap(c, text, maxW) {
    const out = []; let line = '';
    for (const word of text.split(' ')) { const tst = line ? line + ' ' + word : word; if (line && c.measureText(tst).width > maxW) { out.push(line); line = word; } else line = tst; }
    if (line) out.push(line); return out;
  }
  function hud(cockpit) {
    const ui = G0.ui, S = G0.S; if (!ui) return;
    const dpr = Math.min(2, devicePixelRatio || 1), w = Math.round(ui.clientWidth * dpr), h = Math.round(ui.clientHeight * dpr);
    if (ui.width !== w || ui.height !== h) { ui.width = w; ui.height = h; }
    const c = ui.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h);
    const r = read(S), W = ui.clientWidth, H = ui.clientHeight, L = G0.L, small = W < 620, top = G0.touch;
    const SH = small ? 66 : 82, sy = top ? 0 : H - SH, FONT = 'Inter, system-ui, sans-serif';
    // in the cockpit: the dark top of the instrument panel (the glareshield) along the bottom of the windscreen
    if (cockpit) {
      const gy = H - (top ? 70 : SH + 26);
      c.fillStyle = '#23282C'; c.beginPath(); c.moveTo(0, H); c.lineTo(0, gy + 18); c.quadraticCurveTo(W / 2, gy - 22, W, gy + 18); c.lineTo(W, H); c.fill();
      // the cabin roof under the high wing, and the two windscreen posts slanting down to the panel
      c.beginPath(); c.moveTo(0, 0); c.lineTo(W, 0); c.lineTo(W, H * 0.07); c.quadraticCurveTo(W / 2, H * 0.12, 0, H * 0.07); c.fill();
      c.lineWidth = Math.max(10, W * 0.018); c.strokeStyle = '#23282C';
      for (const sg of [-1, 1]) { c.beginPath(); c.moveTo(W / 2 + sg * W * 0.36, H * 0.08); c.lineTo(W / 2 + sg * W * 0.47, gy + 14); c.stroke(); }
    }
    // the cells of the strip, in the order they are shown; the narrow screen keeps the ones that matter most
    const deg = (a) => Math.round(a * 180 / Math.PI), as = coef(0, S.fl).as;
    const vsFt = Math.round(r.vs * 196.85 / 10) * 10;
    const num = (k, v, sub, wd) => ({ w: wd, draw(x, y, hh) {
      c.textAlign = 'left'; c.textBaseline = 'alphabetic';
      c.fillStyle = '#A9B8C3'; c.font = '600 ' + (small ? 10 : 11) + 'px ' + FONT; c.fillText(k, x, y + (small ? 15 : 19), wd);
      c.fillStyle = '#F3F0E8'; c.font = '700 ' + (small ? 17 : 21) + 'px ' + FONT; c.fillText(v, x, y + (small ? 36 : 45), wd);
      if (sub) { c.fillStyle = '#C9D3DA'; c.font = '500 ' + (small ? 10 : 11) + 'px ' + FONT; c.fillText(sub, x, y + (small ? 52 : 63), wd); }
    } });
    const cells = {
      att: { w: SH - 8, draw(x, y, hh) {
        // the artificial horizon: sky and ground turn with the bank and slide with the pitch; the little plane stays put
        const R = hh / 2 - 7, cx = x + R + 2, cy = y + hh / 2;
        c.save(); c.beginPath(); c.arc(cx, cy, R, 0, 2 * Math.PI); c.clip();
        c.translate(cx, cy); c.rotate(-r.bank); const off = clamp(r.pitch, -0.6, 0.6) * R * 2.2; c.translate(0, off);
        c.fillStyle = '#6E9CC2'; c.fillRect(-2 * R, -4 * R, 4 * R, 4 * R); c.fillStyle = '#9A7650'; c.fillRect(-2 * R, 0, 4 * R, 4 * R);
        c.strokeStyle = '#FFFFFF'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(-2 * R, 0); c.lineTo(2 * R, 0); c.stroke();
        c.lineWidth = 1; for (const k of [-2, -1, 1, 2]) { const yy = -k * (10 / 57.3) * R * 2.2, hw = R * (k % 2 ? 0.22 : 0.36); c.beginPath(); c.moveTo(-hw, yy); c.lineTo(hw, yy); c.stroke(); }
        c.restore();
        c.strokeStyle = '#0B2233'; c.lineWidth = 2; c.beginPath(); c.arc(cx, cy, R, 0, 2 * Math.PI); c.stroke();
        c.strokeStyle = '#F5A04A'; c.lineWidth = 3; c.beginPath(); c.moveTo(cx - R * 0.6, cy); c.lineTo(cx - R * 0.2, cy); c.lineTo(cx - R * 0.08, cy + 4); c.moveTo(cx + R * 0.6, cy); c.lineTo(cx + R * 0.2, cy); c.lineTo(cx + R * 0.08, cy + 4); c.stroke();
        c.fillStyle = '#F5A04A'; c.beginPath(); c.arc(cx, cy, 2.5, 0, 2 * Math.PI); c.fill();
      } },
      spd: num(L.speed, Math.round(r.kt) + ' kt', Math.round(r.kmh) + ' ' + L.kmh, small ? 66 : 84),
      alt: num(L.height, Math.round(r.h * 3.281) + ' ft', Math.round(r.h) + ' m', small ? 66 : 84),
      vs: num(L.vs, (vsFt > 0 ? '+' : vsFt < 0 ? '−' : '') + Math.abs(vsFt), 'ft/min · ' + (r.vs >= 0 ? '+' : '−') + Math.abs(r.vs).toFixed(1) + ' m/s', small ? 70 : 104),
      aoa: { w: small ? 78 : 104, draw(x, y, hh) {
        // the angle of attack gauge: an arc from −5° to 20°, red from 2° below the stall angle
        const wd = this.w, cx = x + wd / 2, cy = y + hh * 0.72, R = Math.min(wd / 2 - 6, hh * 0.5), a2 = (v) => Math.PI * (1 + (v + 5) / 25);
        const arc = (v0, v1, col, lw) => { c.strokeStyle = col; c.lineWidth = lw; c.beginPath(); c.arc(cx, cy, R, a2(v0), a2(v1)); c.stroke(); };
        const sd = as * 57.3;
        arc(-5, sd - 5, '#5E7F5A', 6); arc(sd - 5, sd - 2, '#E0B341', 6); arc(sd - 2, 20, '#C2462A', 6);
        const v = clamp(r.al * 57.3, -5, 20), an = a2(v);
        c.strokeStyle = '#FFFFFF'; c.lineWidth = 2.5; c.beginPath(); c.moveTo(cx, cy); c.lineTo(cx + Math.cos(an) * (R + 2), cy + Math.sin(an) * (R + 2)); c.stroke();
        c.fillStyle = '#FFFFFF'; c.beginPath(); c.arc(cx, cy, 3, 0, 2 * Math.PI); c.fill();
        c.textAlign = 'center'; c.textBaseline = 'alphabetic'; c.fillStyle = '#A9B8C3'; c.font = '600 ' + (small ? 10 : 11) + 'px ' + FONT;
        c.fillText(L.aoa, cx, y + (small ? 13 : 15), wd); c.fillStyle = '#F3F0E8'; c.font = '700 13px ' + FONT; c.fillText(deg(r.al) + '°', cx, cy + 15);
      } },
      thr: { w: small ? 56 : 70, draw(x, y, hh) {
        const bw = 10, bx = x, by = y + 10, bh = hh - 20;
        c.fillStyle = 'rgba(255,255,255,.18)'; rr(c, bx, by, bw, bh, 4); c.fill();
        c.fillStyle = '#E07B2A'; rr(c, bx, by + bh * (1 - r.thr), bw, bh * r.thr, 4); c.fill();
        num(L.thr, Math.round(r.thr * 100) + ' %', '', this.w - 16).draw(x + 16, y, hh);
      } },
      fl: { w: small ? 66 : 84, draw(x, y, hh) {
        num(L.flaps, [L.up, L.to, L.land][Math.round(S.fl)] || '', '', this.w).draw(x, y, hh);
        for (let k = 0; k < 3; k++) { c.fillStyle = k <= Math.round(S.fl) && (k > 0 || S.fl < 0.5) ? '#F3F0E8' : 'rgba(255,255,255,.25)'; c.beginPath(); c.arc(x + 5 + k * 14, y + hh - (small ? 9 : 12), 4, 0, 2 * Math.PI); c.fill(); }
      } },
      hdg: num(L.hdg, String(Math.round(r.hdg) % 360).padStart(3, '0') + '°', L.bank + ' ' + Math.abs(deg(r.bank)) + '°', small ? 62 : 80),
    };
    const order = ['att', 'spd', 'alt', 'vs', 'aoa', 'thr', 'fl', 'hdg'], keep = ['spd', 'alt', 'att', 'aoa', 'thr', 'vs', 'fl', 'hdg'];
    const gap = small ? 10 : 18, room = W - 24; let used = -gap; const on = new Set();
    for (const k of keep) { if (used + gap + cells[k].w <= room) { used += gap + cells[k].w; on.add(k); } }
    const shown = order.filter((k) => on.has(k)), extra = shown.length > 1 ? Math.min(40, (room - used) / (shown.length - 1)) : 0;
    c.fillStyle = cockpit ? '#1E2327' : 'rgba(11,34,51,.84)'; c.fillRect(0, sy, W, SH);
    let x = 12 + Math.max(0, (room - used - extra * (shown.length - 1)) / 2);
    for (const k of shown) { cells[k].draw(x, sy + 2, SH - 4); x += cells[k].w + gap + extra; }
    // the warnings (stopped, stall, tail, paused) and, below them in importance, the "what is happening" line
    let msg = '', warn = false;
    if (S.mode === 'stopped') { msg = L[S.why] || L.hard; warn = true; }
    else if (r.stall) { msg = L.stall; warn = true; }
    else if (S.tail && S.t - S.tail < 1.5) msg = L.tail;
    else if (G0.paused) msg = L.paused;
    if (msg && warn) say(msg); else if (!msg) G0.said.msg = '';
    let wy = top ? SH + 10 : 10; const Wd = G0.what;
    const X = G0.ex, T = G0.exText;
    if (X && T) {
      const head = T.title, body = X.done ? T.done : T.stepOf[X.i] + ': ' + T.steps[X.i];
      c.textAlign = 'left'; c.textBaseline = 'middle'; c.font = '600 ' + (small ? 13 : 14) + 'px ' + FONT;
      const maxW = Math.min(W - 24, 520), ls = wrap(c, body, maxW - 24), bh = 26 + ls.length * 19 + 10;
      c.fillStyle = X.done ? 'rgba(47,111,62,.94)' : 'rgba(11,34,51,.88)'; rr(c, 12, wy, maxW, bh, 10); c.fill();
      c.fillStyle = '#F5C38A'; c.font = '700 ' + (small ? 11 : 12) + 'px ' + FONT; c.fillText(head.toUpperCase(), 24, wy + 16, maxW - 24);
      c.fillStyle = '#FFFDF8'; c.font = '600 ' + (small ? 13 : 14) + 'px ' + FONT; ls.forEach((l, i) => c.fillText(l, 24, wy + 36 + i * 19));
      wy += bh + 8;
    }
    if (!G0.paused) {
      const k = what(S, G0.ctl);
      if (k !== Wd.cand) { Wd.cand = k; Wd.since = S.t; }
      if (Wd.key !== Wd.cand && (S.t - Wd.since > 0.8 || Wd.key == null)) Wd.key = Wd.cand;
    }
    const line = !msg && Wd.key && !(X && T && H < 420) && L.w[Wd.key]; // a short screen shows the exercise step alone
    if (line) {
      c.font = '600 ' + (small ? 13 : 14) + 'px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle';
      const ls = wrap(c, line, Math.min(W - 48, 560)), lw = Math.max(...ls.map((l) => c.measureText(l).width)) + 28, lh = ls.length * 19 + 14;
      const lx = X && T ? 12 : (W - lw) / 2;
      c.fillStyle = 'rgba(255,253,248,.9)'; rr(c, lx, wy, lw, lh, 10); c.fill();
      c.fillStyle = '#0B2233'; ls.forEach((l, i) => c.fillText(l, lx + lw / 2, wy + 7 + 9.5 + i * 19));
    }
    if (msg) {
      c.font = '700 ' + (small ? 14 : 16) + 'px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle';
      const ls = wrap(c, msg, Math.min(W - 48, 600)), lw = Math.max(...ls.map((l) => c.measureText(l).width)) + 36, lh = ls.length * 22 + 18;
      const my = top ? H * 0.42 - lh / 2 : sy - lh - 14;
      c.fillStyle = warn ? 'rgba(184,68,26,.94)' : 'rgba(11,34,51,.88)'; rr(c, (W - lw) / 2, my, lw, lh, 10); c.fill();
      c.fillStyle = '#FFFDF8'; ls.forEach((l, i) => c.fillText(l, W / 2, my + 9 + 11 + i * 22));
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
    return { speed: t('Speed'), height: t('Height'), vs: t('Climb or descent'), thr: t('Throttle'), flaps: t('Flaps'), aoa: t('Angle of attack'), bank: t('Bank'), hdg: t('Heading'),
      up: t('Up'), to: t('Take-off'), land: t('Landing'), kmh: t('km/h'), stall: t('Stall! Lower the nose to get the air flowing over the wing again'),
      paused: t('Paused. Press P to fly on'), hard: t('Hard landing: the wheels hit the ground too fast. Press R to try again'),
      wing: t('A wingtip touched the ground. Press R to try again'), tail: t('The tail touched the ground: raise the nose more gently'),
      prop: t('The propeller touched the ground. Press R to try again'), belly: t('The plane touched the ground. Press R to try again'),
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
        level: t('Level flight: lift balances the weight, and thrust balances the drag') } };
  }

  // keyboard: only while the game has focus
  const KEYS = { ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down', ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right',
    KeyQ: 'yl', KeyZ: 'yl', KeyE: 'yr', KeyX: 'yr', ShiftLeft: 'more', ShiftRight: 'more', ControlLeft: 'less', ControlRight: 'less', KeyB: 'brake', Equal: 'more', NumpadAdd: 'more', Minus: 'less', NumpadSubtract: 'less' };
  function onKey(e, down) {
    const k = KEYS[e.code];
    if (k) { G0.keys[k] = down; e.preventDefault(); }
    if (down && G0.touch && !COARSE) G0.touch = false;
    if (!down) return;
    if (/^Digit\d$/.test(e.code)) { G0.ctl.thr = +e.code[5] / 9; e.preventDefault(); }
    else if (e.code === 'KeyF') { G0.ctl.flaps = Math.min(2, G0.ctl.flaps + 1); e.preventDefault(); }
    else if (e.code === 'KeyG') { G0.ctl.flaps = Math.max(0, G0.ctl.flaps - 1); e.preventDefault(); }
    else if (e.code === 'KeyP' || e.code === 'Escape') { G0.paused = !G0.paused; e.preventDefault(); }
    else if (e.code === 'KeyR') { restart(); e.preventDefault(); }
    else if (e.code === 'KeyC') { G0.cam = (G0.cam + 1) % CAMS; e.preventDefault(); }
  }
  // the keys move the controls smoothly, so a tap gives a little and holding gives full
  function controls(dt) {
    const K = G0.keys, c = G0.ctl, go = (v, to, r) => v + clamp(to - v, -r * dt, r * dt);
    const st = G0.stick, sg = G0.invert ? -1 : 1;
    if (st) { c.pitch = go(c.pitch, -st.dy * sg, 6); c.roll = go(c.roll, st.dx, 8); }
    else {
      c.pitch = go(c.pitch, ((K.up ? 1 : 0) - (K.down ? 1 : 0)) * sg, K.up || K.down ? 1.6 : 3);
      c.roll = go(c.roll, (K.right ? 1 : 0) - (K.left ? 1 : 0), K.left || K.right ? 2.5 : 4);
    }
    c.yaw = go(c.yaw, clamp((K.yr ? 1 : 0) - (K.yl ? 1 : 0) + G0.tr, -1, 1), 3);
    if (K.more) c.thr = Math.min(1, c.thr + 0.5 * dt);
    if (K.less) c.thr = Math.max(0, c.thr - 0.5 * dt);
    c.brake = !!K.brake || G0.tb;
    if (G0.engineOff) c.thr = 0;
  }
  // ---------------- the live region for screen readers: step ticks always, warnings at most every 8 seconds
  function say(text, now) {
    const el = G0.el.live; if (!el || !text) return;
    const t0 = typeof performance !== 'undefined' ? performance.now() / 1000 : 0;
    if (!now && (text === G0.said.msg || t0 - G0.said.t < 8)) return;
    G0.said = { msg: text, t: t0 }; el.textContent = text;
  }
  // ---------------- sound (off until asked for): an engine hum that follows the throttle, and the stall horn
  function sound() {
    const A = G0.au, S = G0.S; if (!A) return;
    const on = G0.sound && !G0.paused && G0.run && S && S.mode === 'fly', r = S && read(S), now = A.ctx.currentTime;
    const rpm = r ? clamp(0.25 + 0.6 * S.thr + 0.15 * r.V / 45, 0, 1.2) : 0;
    A.e1.frequency.setTargetAtTime(32 + 60 * rpm, now, 0.1); A.e2.frequency.setTargetAtTime(16 + 30 * rpm, now, 0.1);
    A.eg.gain.setTargetAtTime(on ? 0.03 + 0.05 * S.thr : 0, now, 0.08);
    A.hg.gain.setTargetAtTime(on && r.stall ? 0.035 : 0, now, 0.03);
  }
  function audioOn(on) {
    G0.sound = !!on;
    if (on && !G0.au) {
      const AC = typeof window !== 'undefined' && (window.AudioContext || window.webkitAudioContext); if (!AC) { G0.sound = false; return; }
      const ctx = new AC(), out = ctx.createGain(); out.gain.value = 0.8; out.connect(ctx.destination);
      const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 520; const eg = ctx.createGain(); eg.gain.value = 0; lp.connect(eg); eg.connect(out);
      const e1 = ctx.createOscillator(); e1.type = 'sawtooth'; e1.connect(lp); const e2 = ctx.createOscillator(); e2.type = 'square'; e2.connect(lp);
      const h = ctx.createOscillator(); h.type = 'square'; h.frequency.value = 470; const hg = ctx.createGain(); hg.gain.value = 0; h.connect(hg); hg.connect(out);
      e1.start(); e2.start(); h.start(); G0.au = { ctx, e1, e2, eg, hg };
    }
    if (G0.au) { if (on) G0.au.ctx.resume(); else G0.au.ctx.suspend(); }
  }
  // ---------------- touch: the left stick (a ring under the thumb), the throttle slider, and hold or tap buttons
  const COARSE = !!(typeof window !== 'undefined' && window.matchMedia && matchMedia('(pointer: coarse)').matches);
  const STICK = 56; // px from the centre of the ring to full deflection
  function touchUi() {
    const E = G0.el; if (!E.box) return;
    const show = G0.touch ? '' : 'none'; if (E.box.style.display !== show) E.box.style.display = show;
    if (!G0.touch) return;
    const p = Math.round(G0.ctl.thr * 100);
    if (E.thr && E.thr.getAttribute('aria-valuenow') !== String(p)) { E.thr.setAttribute('aria-valuenow', String(p)); E.thr.setAttribute('aria-valuetext', p + ' %'); if (E.fill) E.fill.style.height = p + '%'; }
    const fl = G0.L.flaps + ': ' + ([G0.L.up, G0.L.to, G0.L.land][G0.ctl.flaps] || '');
    if (E.flaps && E.flaps.textContent !== fl) E.flaps.textContent = fl;
    if (E.pause) { const pp = G0.paused ? 'true' : 'false'; if (E.pause.getAttribute('aria-pressed') !== pp) E.pause.setAttribute('aria-pressed', pp); }
  }
  function wireTouch(box) {
    const cap = (el, e) => { try { el.setPointerCapture(e.pointerId); } catch (x) { /* a pointer that has already gone */ } };
    const q = (n) => box.querySelector('[data-fly-' + n + ']'), E = G0.el = { box, thr: q('thr'), fill: q('thrfill'), flaps: q('flaps'), pause: q('pause'), live: G0.el.live };
    const zone = q('stick'), rect = () => G0.ui.getBoundingClientRect();
    if (zone) {
      zone.addEventListener('pointerdown', (e) => { const r = rect(); G0.stick = { id: e.pointerId, x0: e.clientX - r.left, y0: e.clientY - r.top, dx: 0, dy: 0 }; cap(zone, e); e.preventDefault(); });
      zone.addEventListener('pointermove', (e) => { const st = G0.stick; if (!st || st.id !== e.pointerId) return; const r = rect(); let dx = (e.clientX - r.left - st.x0) / STICK, dy = (e.clientY - r.top - st.y0) / STICK; const l = Math.hypot(dx, dy); if (l > 1) { dx /= l; dy /= l; } st.dx = dx; st.dy = dy; });
      const end = (e) => { if (G0.stick && G0.stick.id === e.pointerId) G0.stick = null; };
      zone.addEventListener('pointerup', end); zone.addEventListener('pointercancel', end);
    }
    if (E.thr) {
      const set = (e) => { const r = E.thr.getBoundingClientRect(); G0.ctl.thr = clamp(1 - (e.clientY - r.top) / r.height, 0, 1); };
      E.thr.addEventListener('pointerdown', (e) => { cap(E.thr, e); set(e); e.preventDefault(); });
      E.thr.addEventListener('pointermove', (e) => { if (e.buttons || E.thr.hasPointerCapture(e.pointerId)) set(e); });
      E.thr.addEventListener('keydown', (e) => {
        const d = { ArrowUp: 0.1, ArrowRight: 0.1, ArrowDown: -0.1, ArrowLeft: -0.1, PageUp: 0.25, PageDown: -0.25 }[e.key];
        if (d) G0.ctl.thr = clamp(G0.ctl.thr + d, 0, 1); else if (e.key === 'Home') G0.ctl.thr = 0; else if (e.key === 'End') G0.ctl.thr = 1; else return;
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
    if (E.flaps) E.flaps.addEventListener('click', () => { G0.ctl.flaps = (G0.ctl.flaps + 1) % 3; });
    if (E.pause) E.pause.addEventListener('click', () => { G0.paused = !G0.paused; });
  }
  function leave() { G0.ex = null; G0.ctl.auto = true; G0.engineOff = false; }
  function restart() {
    if (G0.ex) { G0.ex = exNew(G0.ex.id); if (G0.onEx) G0.onEx(); }
    G0.S = newState(G0.start); G0.ctl = Object.assign(G0.ctl, { pitch: 0, roll: 0, yaw: 0, thr: G0.S.thr, flaps: G0.S.fl }); G0.eye = null; G0.paused = false; }
  function frame(t) {
    if (!G0.cv || !G0.cv.isConnected || (typeof document !== 'undefined' && document.hidden)) { G0.run = false; if (G0.au) G0.au.eg.gain.value = G0.au.hg.gain.value = 0; return; }
    const dt = Math.min(0.1, Math.max(0, (t - G0.t0) / 1000)); G0.t0 = t;
    if (!G0.paused) {
      controls(dt); advance(G0.S, G0.ctl, dt);
      const X = G0.ex;
      if (X && exCheck(X, G0.S, G0.ctl)) {
        if (X.done) G0.exDone.add(X.id);
        const T = G0.exText; if (T) say(X.done ? T.done : T.next + ' ' + T.steps[X.i], true);
        if (G0.onEx) G0.onEx();
      }
    }
    else if (G0.stick) G0.stick = null;
    sound();
    draw(dt); requestAnimationFrame(frame);
  }
  function go() { if (!G0.run && G0.cv && !(typeof document !== 'undefined' && document.hidden)) { G0.run = true; G0.t0 = performance.now(); requestAnimationFrame(frame); } }
  if (typeof document !== 'undefined') document.addEventListener('visibilitychange', go);
  function mount(cv, ui) {
    G0.cv = cv; G0.ui = ui; G0.gl = setup(cv); G0.L = labels();
    if (!G0.S) restart();
    cv.addEventListener('keydown', (e) => onKey(e, true)); cv.addEventListener('keyup', (e) => onKey(e, false));
    cv.addEventListener('blur', () => { G0.keys = {}; });
    cv.addEventListener('pointerdown', (e) => { cv.focus(); if (e.pointerType === 'touch') G0.touch = true; });
    if (COARSE) G0.touch = true;
    // the live region sits outside the app's markup, so the app's re-renders leave its words alone
    let live = document.getElementById('fly-live');
    if (!live) { live = document.createElement('div'); live.id = 'fly-live'; live.setAttribute('aria-live', 'polite'); live.style.cssText = 'position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap'; document.body.appendChild(live); }
    G0.el.live = live;
    const box = cv.parentElement && cv.parentElement.querySelector('[data-fly-touch]'); if (box) wireTouch(box);
    go();
  }
  return {
    sim,
    planeMesh, // for tests
    // After each render: start the game on the page's canvas, or let it stop when the canvas is gone.
    sync() {
      const cv = typeof document !== 'undefined' && document.querySelector('canvas[data-fly]');
      if (!cv) { G0.cv = null; const lv = typeof document !== 'undefined' && document.getElementById('fly-live'); if (lv) lv.textContent = ''; return; }
      if (cv !== G0.cv) mount(cv, document.querySelector('canvas[data-fly-ui]'));
      G0.L = labels(); go();
    },
    restart(where) { if (where) { G0.start = where; const was = !!G0.ex; leave(); if (was && G0.onEx) G0.onEx(); } restart(); },
    // exercises: start one (or null for free flight), its progress, and the words for the canvas and the live region
    exercise(id) {
      const d = id && EX.find((e) => e.id === id); leave();
      if (d) { G0.start = d.start; G0.ex = exNew(id); G0.ctl.auto = d.auto !== false; G0.engineOff = d.engine === false; }
      restart(); if (G0.onEx) G0.onEx();
    },
    progress: () => G0.ex && { id: G0.ex.id, i: G0.ex.i, done: G0.ex.done, m: G0.ex.m },
    finished: () => [...G0.exDone],
    texts(T) { G0.exText = T; },
    onChange(fn) { G0.onEx = fn; },
    sound(on) { audioOn(on); },
    say,
    pause(on) { G0.paused = on == null ? !G0.paused : !!on; },
    camera() { G0.cam = (G0.cam + 1) % CAMS; },
    view: () => G0.cam,
    invert(on) { G0.invert = !!on; },
    touch(on) { G0.touch = !!on; },
    // the quality: 'auto', 'low', 'medium' or 'high'; and what is drawn now
    quality(q) { G0.qual = q; const i = ['low', 'medium', 'high'].indexOf(q); if (i >= 0) { G0.A.lvl = i; G0.A.low = 1; } else Object.assign(G0.A, { slow: 0, fast: 0 }); },
    qualityNow: () => ({ set: G0.qual, level: ['low', 'medium', 'high'][G0.A.lvl], webgl2: !!(G0.gl && G0.gl.two) }),
    autoQ, LEVELS, // for tests
    state: () => G0.S && read(G0.S),
    get raw() { return G0.S; },
  };
})(typeof t === 'function' ? t : (x) => x);
