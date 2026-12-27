// Aircraft in 3D, drawn with WebGL and no library: narrowbody(), widebody(), turboprop(), jumbo(), regionaljet(),
// trainer(), glider(), floatplane(), waterbomber(), helicopter(), airlifter() and tiltrotor() each build a whole aircraft from a short spec in the units of its
// side view (tools/drawings/<id>.py), so part numbers match the drawings. The skin on the near side of the fuselage and
// over the left wing's fuel tank peels away; Spread apart pulls the parts away from each other. Drag turns a model,
// pinch or Ctrl + wheel zooms, a tap or click picks a part. Installed by model3d.py.
const H3D = (() => {
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
  const hex = (c) => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];

  // Plates of one model. add(pts, o) takes a flat polygon in world units. o: n (part), co (colour on the side away from
  // ref), ci (colour towards ref), tag (peel level that hides it), a (opacity), hw (holes: [centre, ring] in world units),
  // vn (a normal for each point, for a curved surface), m (material, see MAT), ref (a point on the inner side; without it the winding sets the outer side), ex (how far it moves when spread apart),
  // nl (no edge lines), cap (a see-through cut face).
  function builder(exOf) {
    const polys = [];
    function add(pts, o) {
      const keep = pts.map((p, i) => { const q = pts[(i + pts.length - 1) % pts.length]; return Math.abs(p[0] - q[0]) + Math.abs(p[1] - q[1]) + Math.abs(p[2] - q[2]) > 1e-6; });
      let vn = o.vn && o.vn.filter((v, i) => keep[i]); pts = pts.filter((p, i) => keep[i]);
      if (pts.length < 3) return;
      const c = pts.reduce((s, p) => [s[0] + p[0], s[1] + p[1], s[2] + p[2]], [0, 0, 0]).map((v) => v / pts.length);
      const raw = [0, 0, 0];
      for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; raw[0] += (a[1] - b[1]) * (a[2] + b[2]); raw[1] += (a[2] - b[2]) * (a[0] + b[0]); raw[2] += (a[0] - b[0]) * (a[1] + b[1]); }
      if (Math.hypot(raw[0], raw[1], raw[2]) < 1e-9) return;
      let n = norm(raw);
      if (o.ref && dot(n, sub(c, o.ref)) < 0) n = n.map((v) => -v);
      if (vn) vn = vn.map((v) => (dot(v, n) < 0 ? v.map((a) => -a) : v));
      polys.push({ vn, m: o.m, ex: o.ex || exOf(o, c), p: pts, c, n, flip: dot(raw, n) < 0, n0: o.n || 0, co: hex(o.co), ci: hex(o.ci || o.co), tag: o.tag || 0, a: o.a || 1, hw: o.hw, cap: !!o.cap, nl: !!o.nl, cut: !!o.cut, sm: o.sm || 0, rot: o.rot || null });
    }
    // smooth shading: plates of one curved surface (the same sm) share a normal at each corner, the average of theirs,
    // unless the surface bends sharply there
    function smooth() {
      const acc = new Map(), key = (q, v) => q.sm + '|' + v.map((a) => Math.round(a * 100)).join(',');
      for (const q of polys) if (q.sm) for (const v of q.p) { const k = key(q, v), a = acc.get(k) || [0, 0, 0]; acc.set(k, [a[0] + q.n[0], a[1] + q.n[1], a[2] + q.n[2]]); }
      for (const q of polys) if (q.sm) q.vn = q.p.map((v) => { const a = norm(acc.get(key(q, v))); return dot(a, q.n) > 0.5 ? a : q.n; });
    }
    return { polys, add, smooth };
  }


  // ---------------- aircraft. Each is built from a spec in the units of its side view: x along the aircraft with the nose
  // to the right, y down the drawing with the ground at y = 310, and z out of the left wing (towards whoever looks at the
  // side view). So a part's number sits where it does on the drawing. Plain world axes: [x - 500, 310 - y, z].
  const IN = '#B9C3C8', SKIN = '#F6F7F5', SKIN2 = '#DDE3E6', WINGC = '#C9D3DA', WINGL = '#B9C3C9', SURF = '#AEBBC3', SURF2 = '#97A8B3',
    NAC = '#D5DCE0', LIP = '#8E9CA5', DARK = '#22323D', GLASS = '#1B394E', HOLDC = '#D9D2C1', BOX = '#C9C2B0', RACK = '#55636D',
    SEAT = '#3F6E8C', SEATB = '#2C5068', FLOOR = '#8C979D', TANK = '#E2B13C', ORANGE = '#E07B2A', RED = '#D0453A', GREEN = '#3FA36B', WHITE = '#FFFFFF';
  // what a plate is made of, for the light on it: glossy paint, the fuselage's painted skin (with its panel joints), bare
  // metal, dull surfaces, clear glass, lamps and displays, and dark windows. A plate without m gets one from its colour.
  const MAT = { paint: 0, skin: 1, metal: 2, matte: 3, glass: 4, light: 5, window: 6 };
  const MATCO = { [GLASS]: 6, [LIP]: 2, '#B4BEC4': 2, '#D3DADE': 2, '#8E9CA5': 2, '#7D8A93': 2, [DARK]: 3, [SEAT]: 3, [SEATB]: 3, [FLOOR]: 3, [IN]: 3, [TANK]: 3, [RACK]: 3, [HOLDC]: 3, '#3A4A55': 3, '#E9ECEE': 3, '#6C7A84': 3 };
  const MATRGB = {}; for (const c in MATCO) MATRGB[hex(c).join()] = MATCO[c];
  const matOf = (q) => (q.m != null ? q.m : q.a < 1 ? MAT.glass : MATRGB[q.co.join()] || 0);
  const PI = Math.PI, lerp = (a, b, u) => a + (b - a) * u;
  // the chord of a wing or tail, from the leading edge (0) to the trailing edge (1), and its thickness there
  // the wing section: points along the chord (u) and the thickness there; the control surfaces start at 0.12, 0.6 and 0.76
  const U = [0, 0.03, 0.12, 0.22, 0.35, 0.47, 0.6, 0.68, 0.76, 0.88, 1], TH = [0, 0.42, 0.72, 0.92, 1, 0.95, 0.82, 0.67, 0.48, 0.25, 0];
  // more points between the stations of a loft where its shape changes, on a smooth curve that does not overshoot
  // (monotone cubic), so that noses and tail cones are round instead of faceted
  // xe: where a blunt nose closes. Near it a round nose is a parabola, so the curve is drawn against the square root of
  // the distance to xe, which makes the nose cap truly round.
  function refine(st, xe) {
    const n = st.length; if (n < 3) return st;
    if (xe != null) st = st.map((r) => [-Math.sqrt(Math.max(0, xe - r[0])), ...r.slice(1)]);
    const cols = st[0].length, M = [];
    for (let j = 1; j < cols; j++) {
      const d = [], m = [];
      for (let i = 0; i < n - 1; i++) { const h = st[i + 1][0] - st[i][0]; d.push(h > 1e-9 ? (st[i + 1][j] - st[i][j]) / h : 0); }
      for (let i = 0; i < n; i++) m.push(i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2);
      for (let i = 0; i < n - 1; i++) {
        if (d[i] === 0) { m[i] = 0; m[i + 1] = 0; continue; }
        const a = m[i] / d[i], b = m[i + 1] / d[i], q = a * a + b * b;
        if (q > 9) { const t = 3 / Math.sqrt(q); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]; }
      }
      M.push(m);
    }
    const out = [];
    for (let i = 0; i < n - 1; i++) {
      const a = st[i], b = st[i + 1], h = b[0] - a[0];
      let ch = 0; for (let j = 1; j < cols; j++) ch = Math.max(ch, Math.abs(b[j] - a[j]) + (Math.abs(M[j - 1][i]) + Math.abs(M[j - 1][i + 1])) * h * 0.15);
      const k = h > 1e-9 ? Math.max(1, xe != null ? Math.ceil(ch / 1.6) : Math.min(Math.ceil(h / 2.5), Math.ceil(ch / 1.5))) : 1;
      for (let q = 0; q < k; q++) {
        const t = q / k, t2 = t * t, t3 = t2 * t, h00 = 2 * t3 - 3 * t2 + 1, h10 = t3 - 2 * t2 + t, h01 = -2 * t3 + 3 * t2, h11 = t3 - t2;
        const r = [a[0] + h * t]; for (let j = 1; j < cols; j++) r.push(h00 * a[j] + h10 * h * M[j - 1][i] + h01 * b[j] + h11 * h * M[j - 1][i + 1]);
        out.push(r);
      }
    }
    out.push(st[n - 1].slice());
    return xe != null ? out.map((r) => [xe - r[0] * r[0], ...r.slice(1)]) : out;
  }

  function aircraft(S) {
    const exOf = (o, c) => { const d = S.ex[o.host || o.n] || [0, 0, 0]; return [d[0], d[1], d[2] * (c[2] < -0.01 ? -1 : 1)]; };
    const { polys, add, smooth } = builder(exOf);
    const W = (p) => [p[0] - 500, 310 - p[1], p[2]];
    let smN = 0;
    // turn: [centre, axis] for a blade that spins when the rotors run; the axis is in world units, its length the speed
    const A = (pts, o) => add(pts.map(W), Object.assign({}, o, { ref: o.ref ? W(o.ref) : null, rot: o.turn ? [...W(o.turn[0]), ...o.turn[1]] : null }));
    // a loft: stations [x, top, bottom, half-width] with x rising; sec() is the section at any x
    const sec = (st, x) => {
      let i = 1; while (i < st.length - 1 && st[i][0] < x) i++;
      const a = st[i - 1], b = st[i], u = Math.max(0, Math.min(1, (x - a[0]) / (b[0] - a[0] || 1)));
      return [lerp(a[1], b[1], u), lerp(a[2], b[2], u), lerp(a[3], b[3], u)];
    };
    // a point around a section: a = 0 on the left side, PI / 2 on top
    const rp = (x, s, a, zc, k) => { k = k || 1; const yc = (s[0] + s[1]) / 2, ry = (s[1] - s[0]) / 2; return [x, yc - ry * Math.sin(a) * k, zc + s[2] * Math.cos(a) * k]; };
    function loft(st, zc, m, of) {
      const sm = ++smN; st = refine(st); m *= 2;
      for (let i = 1; i < st.length; i++) for (let k = 0; k < m; k++) {
        const x0 = st[i - 1][0], x1 = st[i][0], s0 = st[i - 1].slice(1), s1 = st[i].slice(1), a0 = k / m * 2 * PI, a1 = (k + 1) / m * 2 * PI;
        const o = of((x0 + x1) / 2, (a0 + a1) / 2); if (!o) continue;
        A([rp(x0, s0, a0, zc), rp(x1, s1, a0, zc), rp(x1, s1, a1, zc), rp(x0, s0, a1, zc)], Object.assign({ ref: [(x0 + x1) / 2, (s0[0] + s0[1] + s1[0] + s1[1]) / 4, zc], sm }, o));
      }
    }
    const disc = (x, s, zc, m, o, k) => { m *= 2; const r = []; for (let i = 0; i < m; i++) r.push(rp(x, s, i / m * 2 * PI, zc, k)); A(r, o); };
    const round = (body, yc) => body.map(([x, r]) => [x, yc - r, yc + r, r]);
    // a ring between two radii, facing along x
    function annulus(x, yc, zc, r0, r1, o) {
      const m = 36; for (let i = 0; i < m; i++) {
        const a0 = i / m * 2 * PI, a1 = (i + 1) / m * 2 * PI, p = (r, a) => [x, yc - r * Math.sin(a), zc + r * Math.cos(a)];
        A([p(r0, a0), p(r1, a0), p(r1, a1), p(r0, a1)], Object.assign({ nl: true }, o));
      }
    }
    // a point on a loft's surface at (x, y), on the side sg (1: towards +z), a little outside it
    const onLoft = (st, zc, x, y, sg, out) => {
      const s = sec(st, x), yc = (s[0] + s[1]) / 2, ry = (s[1] - s[0]) / 2, a = Math.asin(Math.max(-1, Math.min(1, (yc - y) / ry)));
      return [x, y, zc + sg * (s[2] * Math.cos(a) + (out == null ? 0.6 : out))];
    };
    const decal = (st, zc, pts, sg, o) => { const s = sec(st, pts[0][0]); A(pts.map(([x, y]) => onLoft(st, zc, x, y, sg)), Object.assign({ ref: [pts[0][0], (s[0] + s[1]) / 2, zc] }, o)); };
    function box(x0, x1, y0, y1, z0, z1, o, skip) {
      const c = [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], f = {
        '-x': [[x0, y0, z0], [x0, y1, z0], [x0, y1, z1], [x0, y0, z1]], '+x': [[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]],
        'top': [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], 'bot': [[x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]],
        '-z': [[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0]], '+z': [[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]] };
      for (const k in f) if (!(skip || '').includes(k)) A(f[k], Object.assign({ ref: c }, o));
    }
    // a flat plate in the side view's plane (fin, rudder, winglet, pylon, antenna), hw thick on each side of z
    function plate(pts, z, hw, o) {
      const c = [pts.reduce((s, p) => s + p[0], 0) / pts.length, pts.reduce((s, p) => s + p[1], 0) / pts.length, z];
      A(pts.map(([x, y]) => [x, y, z + hw]), Object.assign({ ref: c }, o)); A(pts.map(([x, y]) => [x, y, z - hw]), Object.assign({ ref: c }, o));
      for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; A([[p[0], p[1], z - hw], [q[0], q[1], z - hw], [q[0], q[1], z + hw], [p[0], p[1], z + hw]], Object.assign({ ref: c }, o)); }
    }
    // a wing or tail: stations [z, leading edge x, trailing edge x, y, half-thickness] from root to tip, cut at the
    // breaks; part(z, u, upper, side) gives each panel its part, colour and peel level
    function surf(w) {
      const st = w.st, at = (z) => { let i = 1; while (i < st.length - 1 && st[i][0] < z) i++; const a = st[i - 1], b = st[i], u = (z - a[0]) / (b[0] - a[0]); return [1, 2, 3, 4].map((j) => lerp(a[j], b[j], u)); };
      const zs = [...new Set(st.map((r) => r[0]).concat(w.br || []))].sort((a, b) => a - b);
      const P = (z, j, up, sg, k) => { const [le, te, y, t] = at(z), u = U[j]; return [le - u * (le - te), y - (up ? 1 : -0.45) * TH[j] * t * (k || 1), z * sg]; };
      for (const sg of [1, -1]) {
        const sm = ++smN;
        for (let i = 1; i < zs.length; i++) for (let j = 1; j < U.length; j++) for (const up of [true, false]) {
          const z0 = zs[i - 1], z1 = zs[i], zm = (z0 + z1) / 2, o = w.part(zm, (U[j - 1] + U[j]) / 2, up, sg); if (!o) continue;
          const [le, te, y] = at(zm);
          A([P(z0, j - 1, up, sg), P(z1, j - 1, up, sg), P(z1, j, up, sg), P(z0, j, up, sg)], Object.assign({ ref: [le - 0.4 * (le - te), y, zm * sg], sm }, o));
        }
        const zt = zs[zs.length - 1];
        A(U.map((u, j) => P(zt, j, true, sg)).concat(U.slice(1, -1).map((u, j) => P(zt, U.length - 2 - j, false, sg))), w.tip);
        // the fuel tank under the upper skin of the left wing, seen when the skin is peeled away
        if (w.tank && sg > 0) for (let i = 1; i < zs.length; i++) {
          const z0 = zs[i - 1], z1 = zs[i]; if (z0 < w.tank.z0 - 0.01 || z1 > w.tank.z1 + 0.01) continue;
          for (let j = U.indexOf(0.12) + 1; j <= U.indexOf(0.6); j++) A([P(z0, j - 1, true, 1, 0.45), P(z1, j - 1, true, 1, 0.45), P(z1, j, true, 1, 0.45), P(z0, j, true, 1, 0.45)], { n: w.tank.n, ex: w.tank.ex, co: w.tank.co || TANK, ref: [at(z0)[0] - 30, at(z0)[2] + 30, z0] });
        }
      }
      return at;
    }
    // a wheel: a tyre with rounded shoulders (tread, shoulder and sidewall rings), a metal hub with bolts, a hub cap
    function wheel(x, y, z, r, w, o) {
      const m = 32, ring = (zz, rr) => { const q = []; for (let i = 0; i < m; i++) { const a = i / m * 2 * PI; q.push([x + rr * Math.cos(a), y + rr * Math.sin(a), zz]); } return q; };
      const h = w / 2, prof = [[-h * 0.62, r * 0.6], [-h, r * 0.68], [-h, r * 0.86], [-h * 0.82, r * 0.97], [-h * 0.5, r], [h * 0.5, r], [h * 0.82, r * 0.97], [h, r * 0.86], [h, r * 0.68], [h * 0.62, r * 0.6]];
      const sm = ++smN, R = prof.map(([dz, rr]) => ring(z + dz, rr));
      for (let k = 1; k < R.length; k++) for (let i = 0; i < m; i++) { const j = (i + 1) % m; A([R[k - 1][i], R[k - 1][j], R[k][j], R[k][i]], Object.assign({ ref: [x, y, z], nl: true, sm }, o)); }
      for (const sd of [-1, 1]) {
        const hub = ring(z + sd * h * 0.66, r * 0.6), cap = ring(z + sd * h * 0.74, r * 0.24);
        A(hub, Object.assign({}, o, { co: '#B4BEC4', nl: true, ref: [x, y, z] }));
        A(cap, Object.assign({}, o, { co: LIP, nl: true, ref: [x, y, z] }));
        for (let b = 0; b < 6; b++) { const a = b / 6 * 2 * PI, bx = x + r * 0.42 * Math.cos(a), by = y + r * 0.42 * Math.sin(a), q = r * 0.05, zz = z + sd * h * 0.68;
          A([[bx - q, by - q, zz], [bx + q, by - q, zz], [bx + q, by + q, zz], [bx - q, by + q, zz]], Object.assign({}, o, { co: DARK, nl: true, ref: [x, y, z] })); }
      }
    }
    // a round rod or tube between two points, m sides (struts, skids, shafts, probes); caps closes its ends
    function rod(p0, p1, r, o, m, caps) {
      m = 2 * (m || 8); const d = norm(sub(p1, p0)), up = Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], u = norm(cross(d, up)), v = cross(d, u), c = p0.map((q, i) => (q + p1[i]) / 2);
      const ring = (q) => { const out = []; for (let i = 0; i < m; i++) { const a = i / m * 2 * PI; out.push([0, 1, 2].map((j) => q[j] + r * (Math.cos(a) * u[j] + Math.sin(a) * v[j]))); } return out; };
      const r0 = ring(p0), r1 = ring(p1);
      const sm = ++smN;
      for (let i = 0; i < m; i++) { const j = (i + 1) % m; A([r0[i], r0[j], r1[j], r1[i]], Object.assign({ ref: c, nl: true, sm }, o)); }
      if (caps) { A(r0, Object.assign({ ref: c }, o)); A(r1, Object.assign({ ref: c }, o)); }
    }
    // The hull as a curved surface: a point at x and the angle a round it (0 left, PI / 2 on top), up units outside it,
    // with the true normal there, so that windows, doors and panels lie on the skin and are lit like it.
    const slopes = (st) => st.d || (st.d = st.map((r, i) => { let a = st[Math.max(0, i - 1)], b = st[Math.min(st.length - 1, i + 1)]; if (S.step && b[0] - r[0] < 0.6 && r[0] === S.step) b = r; if (S.step && r[0] - a[0] < 0.6 && a[0] === S.step) a = r; const h = b[0] - a[0] || 1; return [1, 2, 3].map((j) => (b[j] - a[j]) / h); }));
    // S.sect(x, s): a fuselage whose section is not an oval (a boat hull): its half-width at the height s (1 on top, -1 at
    // the keel), as a share of the widest. ah: an angle inside the plate, for the normal at a sharp edge.
    const wide = (st, x, s) => (S.sect && st === F ? S.sect(x, s) : Math.sqrt(Math.max(0, 1 - s * s)));
    const hullAt = (st, x, a, up, ah) => {
      let i = 1; while (i < st.length - 1 && st[i][0] < x) i++;
      const D = slopes(st), p0 = st[i - 1], p1 = st[i], u = Math.max(0, Math.min(1, (x - p0[0]) / (p1[0] - p0[0] || 1))), v = [1, 2, 3].map((j) => lerp(p0[j], p1[j], u)), d = [0, 1, 2].map((j) => lerp(D[i - 1][j], D[i][j], u));
      const yc = (v[0] + v[1]) / 2, ry = (v[1] - v[0]) / 2, S1 = Math.sin(a), C1 = Math.cos(a);
      if (S.sect && st === F) {
        const sg = Math.cos(ah == null ? a : ah) < 0 ? -1 : 1, lim = (q) => Math.max(-0.9995, Math.min(0.9995, q)), s0 = lim(S1), sh = ah == null ? s0 + 1e-4 : lim(Math.sin(ah)), ds = sh > s0 ? 1e-4 : -1e-4;
        const f = S.sect(x, S1), fs = (S.sect(x, s0 + ds) - S.sect(x, s0)) / ds, fx = S.sect(x + 0.5, s0) - S.sect(x - 0.5, s0);
        let n = norm(cross([0, -ry, v[2] * fs * sg], [1, (d[0] + d[1]) / 2 - (d[1] - d[0]) / 2 * S1, sg * (d[2] * f + v[2] * fx)]));
        if (n[1] * -S1 * v[2] + n[2] * sg * f * ry < 0) n = n.map((q) => -q);
        return { p: [x + n[0] * up, yc - ry * S1 + n[1] * up, sg * v[2] * f + n[2] * up], n: [n[0], -n[1], n[2]], yc, ry };
      }
      let n = cross([0, -ry * C1, -v[2] * S1], [1, (d[0] + d[1]) / 2 - (d[1] - d[0]) / 2 * S1, d[2] * C1]);
      n = norm(n); if (n[1] * -S1 * v[2] + n[2] * C1 * ry < 0) n = n.map((q) => -q);
      return { p: [x + n[0] * up, yc - ry * S1 + n[1] * up, v[2] * C1 + n[2] * up], n: [n[0], -n[1], n[2]], yc, ry };
    };
    // the angle of a point at (x, y) in the side view, on the side sg
    const angAt = (st, x, y, sg) => { const q = sec(st, x), a = Math.asin(Math.max(-1, Math.min(1, ((q[0] + q[1]) / 2 - y) / ((q[1] - q[0]) / 2)))); return sg > 0 ? a : PI - a; };
    const curved = (st, q, up, o) => { const ah = q.reduce((s, r) => s + r[1], 0) / q.length, h = q.map(([x, a, u]) => hullAt(st, x, a, u == null ? up : u, ah)), c = h[0]; A(h.map((k) => k.p), Object.assign({ nl: true, vn: h.map((k) => k.n), ref: [q[0][0], c.yc, 0] }, o)); };
    // an outline of the side view as [x, angle] points, close enough together to follow the curve
    const onHull = (st, pts, sg) => pts.flatMap(([x0, y0], i) => { const [x1, y1] = pts[(i + 1) % pts.length], m = Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 4)); return Array.from({ length: m }, (_, k) => { const x = lerp(x0, x1, k / m); return [x, angAt(st, x, lerp(y0, y1, k / m), sg)]; }); });
    const inside = (pts, x, a) => { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const p = pts[i], q = pts[j]; if ((p[1] > a) !== (q[1] > a) && x < (q[0] - p[0]) * (a - p[1]) / (q[1] - p[1]) + p[0]) c = !c; } return c; };
    // fill an outline of [x, angle] points: strips between its corners, each cut into the same number of cells, so that
    // neighbouring cells share their corners and no gaps show; holes: outlines left open
    function patch(st, pts, up, o, holes) {
      const span = (a) => { const xs = []; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; if ((p[1] - a) * (q[1] - a) <= 0 && p[1] !== q[1]) xs.push(p[0] + (q[0] - p[0]) * (a - p[1]) / (q[1] - p[1])); } return [Math.min(...xs), Math.max(...xs)]; };
      const as = pts.map((q) => q[1]).sort((a, b) => a - b), lv = [as[0]], step = holes ? 0.016 : 0.07;
      for (const a of as) { const l = lv[lv.length - 1], m = Math.ceil((a - l) / step); if (a - l > 1e-3) for (let k = 1; k <= m; k++) lv.push(l + (a - l) * k / m); }
      const xs = pts.map((q) => q[0]), q = Math.max(1, Math.ceil((Math.max(...xs) - Math.min(...xs)) / (holes ? 0.8 : 5)));
      const R = lv.map((a, i) => span(a + (i ? (i === lv.length - 1 ? -1e-6 : 0) : 1e-6)));
      for (let i = 1; i < lv.length; i++) for (let k = 0; k < q; k++) {
        const X = (r, f) => lerp(R[r][0], R[r][1], f / q), open = (f) => holes && holes.some((h) => inside(h, (X(i, f + 0.5) + X(i - 1, f + 0.5)) / 2, (lv[i] + lv[i - 1]) / 2));
        if (open(k)) continue;
        let e = k + 1; if (holes) while (e < q && e - k < 8 && !open(e)) e++;
        curved(st, [[X(i - 1, k), lv[i - 1]], [X(i - 1, e), lv[i - 1]], [X(i, e), lv[i]], [X(i, k), lv[i]]], up, o); k = e - 1;
      }
    }
    // a strip along an outline, from in0 to out1 units either side of it (negative: inside), at heights u0 and u1
    function rim(st, pts, d0, d1, u0, u1, o) {
      const m = pts.length, R = pts.map(([x]) => Math.max(1, sec(st, x)[2])), c = [0, 1].map((j) => pts.reduce((a, q) => a + q[j], 0) / m);
      const off = (i, d) => { const p = pts[(i + m - 1) % m], q = pts[(i + 1) % m], r = R[i]; let nx = (q[1] - p[1]) * r, na = -(q[0] - p[0]); const l = Math.hypot(nx, na) || 1; nx /= l; na /= l; if (nx * (pts[i][0] - c[0]) + na * (pts[i][1] - c[1]) * r < 0) { nx = -nx; na = -na; } return [pts[i][0] + nx * d, pts[i][1] + na * d / r]; };
      for (let i = 0; i < m; i++) { const j = (i + 1) % m; curved(st, [[...off(i, d0), u0], [...off(j, d0), u0], [...off(j, d1), u1], [...off(i, d1), u1]], 0, o); }
    }
    // round the corners of an outline of [x, angle] points, r units
    function soften(st, pts, r) {
      const m = pts.length, out = [];
      for (let i = 0; i < m; i++) {
        const b = pts[i], R = Math.max(1, sec(st, b[0])[2]), to = (q) => { const l = Math.hypot(q[0] - b[0], (q[1] - b[1]) * R), t = Math.min(0.45, r / (l || 1)); return [lerp(b[0], q[0], t), lerp(b[1], q[1], t)]; };
        const p = to(pts[(i + m - 1) % m]), q = to(pts[(i + 1) % m]);
        for (let k = 0; k <= 4; k++) { const t = k / 4, w = [(1 - t) * (1 - t), 2 * t * (1 - t), t * t]; out.push([0, 1].map((j) => p[j] * w[0] + b[j] * w[1] + q[j] * w[2])); }
      }
      return out;
    }
    const band = (pts, sg, out, o, st) => patch(st || F, onHull(st || F, pts, sg), out, o);
    // Windows you can see through: PANES collects their outlines first, the skin is left open there, and then each gets
    // clear glass in a dark frame with some depth. near: the pane goes with the skin when it is peeled away
    const PANES = [];
    // (points every 2 units, so that a long straight frame follows the curve of the skin instead of cutting into it)
    const dense = (st, pts) => pts.flatMap(([x0, a0], i) => { const [x1, a1] = pts[(i + 1) % pts.length], m = Math.max(1, Math.ceil(Math.hypot(x1 - x0, (a1 - a0) * sec(st, x0)[2]) / 2)); return Array.from({ length: m }, (_, k) => [lerp(x0, x1, k / m), lerp(a0, a1, k / m)]); });
    const pane = (st, n, pts, fw) => PANES.push({ st, n, pts: dense(st, pts), fw: fw || 1, tag: Math.cos(pts.reduce((a, q) => a + q[1], 0) / pts.length) > 0.05 ? 1 : 0 });
    // the skin of a hull: its cells are cut finely round the panes. S.grid(x, k): the angle of line k of m round a body
    // with sharp edges, so that the lines run along the edges instead of stepping across them
    function hull(st, m, of) {
      const H = PANES.filter((q) => q.st === st).map((q) => Object.assign({ x0: Math.min(...q.pts.map((r) => r[0])), x1: Math.max(...q.pts.map((r) => r[0])), a0: Math.min(...q.pts.map((r) => r[1])), a1: Math.max(...q.pts.map((r) => r[1])) }, q));
      for (let i = 1; i < st.length; i++) for (let k = 0; k < m; k++) {
        const gr = S.grid && st === F ? S.grid : (x, j) => j / m * 2 * PI, x0 = st[i - 1][0], x1 = st[i][0], q0 = gr(x0, k), q1 = gr(x0, k + 1), q2 = gr(x1, k), q3 = gr(x1, k + 1), a0 = Math.min(q0, q2), a1 = Math.max(q1, q3);
        const o = of((x0 + x1) / 2, (q0 + q1 + q2 + q3) / 4, k); if (!o) continue;
        const c = H.filter((h) => x0 < h.x1 && x1 > h.x0 && [0, -2 * PI].some((t) => a0 + t < h.a1 && a1 + t > h.a0));
        if (!c.length) { curved(st, [[x0, q0], [x1, q2], [x1, q3], [x0, q1]], 0, o); continue; }
        // the small cells lie flat on the big one, so that they meet the cells beside it without a gap
        const ah = (q0 + q1 + q2 + q3) / 4, P = [[x0, q0], [x1, q2], [x1, q3], [x0, q1]].map(([x, a]) => hullAt(st, x, a, 0, S.grid ? ah : undefined)), nx = Math.max(1, Math.ceil((x1 - x0) / 0.7)), na = Math.ceil((a1 - a0) * sec(st, x0)[2] / 0.7);
        const mix = (f, g, u, v) => [0, 1, 2].map((j) => lerp(lerp(f[0][j], f[1][j], u), lerp(f[3][j], f[2][j], u), v)), pp = P.map((q) => q.p), nn = P.map((q) => q.n);
        const open = (r, v) => { const u = (r + 0.5) / nx, x = lerp(x0, x1, u), a = lerp(lerp(q0, q2, u), lerp(q1, q3, u), (v + 0.5) / na); return c.some((h) => inside(h.pts, x, a) || inside(h.pts, x, a - 2 * PI)); };
        // joined into rectangles as large as fit: long slivers a pixel wide would flicker against the window frames
        const used = Array.from({ length: nx * na }, (_, i) => open(Math.floor(i / na), i % na));
        for (let r = 0; r < nx; r++) for (let v = 0; v < na; v++) {
          if (used[r * na + v]) continue;
          let w = v + 1, t = r + 1; while (w < na && !used[r * na + w]) w++;
          const free = (k) => { for (let i = v; i < w; i++) if (used[k * na + i]) return false; return true; }; while (t < nx && free(t)) t++;
          for (let k = r; k < t; k++) for (let i = v; i < w; i++) used[k * na + i] = true;
          const q = [[r / nx, v / na], [t / nx, v / na], [t / nx, w / na], [r / nx, w / na]];
          A(q.map(([u, t]) => mix(pp, 0, u, t)), Object.assign({ nl: true, vn: q.map(([u, t]) => norm(mix(nn, 0, u, t))), ref: [x0, P[0].yc, 0] }, o)); v = w - 1;
        }
      }
    }
    function glaze() {
      for (const q of PANES) {
        const o = { n: q.n, tag: q.tag };
        rim(q.st, q.pts, -1.1, q.fw, 0.5, 0.5, Object.assign({ co: '#2A3540', m: MAT.matte }, o));
        rim(q.st, q.pts, q.fw, q.fw + 0.2, 0.5, -0.1, Object.assign({ co: '#2A3540', m: MAT.matte }, o));
        rim(q.st, q.pts, -1.1, -1.1, 0.5, -1.6, Object.assign({ co: '#1D262E', m: MAT.matte }, o));
        patch(q.st, q.pts, 0.05, Object.assign({ co: GLASS, a: 0.4 }, o));
      }
    }

    // The flight deck on a hull st: ck gives where its windows begin aft, where the windscreen's top edge is, and where its
    // lower edge is at the nose; fy the height of its floor. Six panes: two in front, two on each side, with one sill line.
    function deckPlan(st, ck, fy) {
      fy -= 0.6; // just above the cabin floor, where the two overlap
      const [x0, x1, x2] = ck, sx = sec(st, x1 - 1), ry = (sx[1] - sx[0]) / 2, yT = (sx[0] + sx[1]) / 2 - ry * Math.cos(0.6), yS = Math.min(yT + Math.max(9, 0.35 * ry), fy - 11), hh = yS - yT, xm = x0 + (x1 - x0) * 0.47;
      const ang = (x, y) => angAt(st, x, y, 1), k = (fy - yS) / 32;
      const half = (x, y) => { const q = sec(st, x), r = (q[1] - q[0]) / 2, s = ((q[0] + q[1]) / 2 - y) / r; return S.sect ? q[2] * wide(st, x, Math.max(-1, Math.min(1, s))) : q[2] * Math.sqrt(Math.max(0, 1 - Math.pow(s, 2))); };
      const panes = (sg) => {
        const edge = (a, b, m) => Array.from({ length: m }, (_, i) => a.map((v, j) => lerp(v, b[j], i / m))), L = (q) => q.flatMap((a, i) => edge(a, q[(i + 1) % q.length], 1));
        const Y = (pts) => pts.map(([x, y]) => [x, ang(x, y)]);
        const fr = [[x2, PI / 2 - 0.04], ...edge([x2, PI / 2 - 0.04], [x2 - 5, ang(x2 - 5, yS - hh * 0.12)], 4).slice(1), [x2 - 5, ang(x2 - 5, yS - hh * 0.12)], [x1 - 0.5, PI / 2 - 0.62], [x1 + 1.5, PI / 2 - 0.04]];
        const s1 = Y([[x1 - 3, yT + hh * 0.06], [x2 - 8.5, yS - hh * 0.02], [lerp(xm, x2 - 8.5, 0.5), yS], [xm + 0.95, yS], [xm + 0.95, yT + hh * 0.08]]);
        const s2 = Y([[xm - 0.95, yT + hh * 0.1], [xm - 0.95, yS], [x0 + 3, yS - hh * 0.06], [x0 - 2, yS - hh * 0.5], [x0 + 0.5, yT + hh * 0.2]]);
        return [fr, s1, s2].map((q) => soften(st, L(q).map(([x, a]) => [x, sg > 0 ? a : PI - a]), 1.5));
      };
      function build() {
        const n = p.deck, DKG = '#38444D', o = (co, m) => ({ n, co, nl: true, m: m == null ? MAT.matte : m }), px = x1 + (x2 - x1) * 0.2, bx = x0 - 16 * k - 6;
        // the floor, and the wall with its door behind the crew
        const fl = (x) => half(x, fy) * 0.97, fx = [bx, x0, x1, px + 4];
        for (let i = 1; i < fx.length; i++) A([[fx[i - 1], fy, -fl(fx[i - 1])], [fx[i], fy, -fl(fx[i])], [fx[i], fy, fl(fx[i])], [fx[i - 1], fy, fl(fx[i - 1])]], Object.assign({ ref: [x0, fy + 9, 0] }, o('#6B777F')));
        const wall = Array.from({ length: 40 }, (_, i) => hullAt(st, bx, i / 40 * 2 * PI, -1.2).p).filter((q) => q[1] < fy); wall.sort((a, b) => Math.atan2(a[1] - fy, a[2]) - Math.atan2(b[1] - fy, b[2]));
        A([...wall, [bx, fy, half(bx, fy) - 1.2], [bx, fy, -half(bx, fy) + 1.2]], Object.assign({ ref: [bx - 9, fy - 10, 0] }, o('#8D9AA2')));
        A([[bx + 0.4, fy, -8 * k], [bx + 0.4, fy, 8 * k], [bx + 0.4, fy - 38 * k, 8 * k], [bx + 0.4, fy - 38 * k, -8 * k]], Object.assign({ ref: [bx - 9, fy, 0] }, o('#76848D')));
        // the glareshield: a dark hood that follows the windscreen's sill, over the instrument panel with its displays
        const wd = (x, y) => half(x, y) * 0.9, gx = [px - 6 * k, px, px + 5 * k, x2 - 4], gy = yS + 1.5 * k;
        for (let i = 1; i < gx.length; i++) {
          const a = gx[i - 1], b = gx[i], wa = wd(a, gy), wb = wd(b, gy);
          A([[a, gy, -wa], [b, gy - 0.8 * k, -wb], [b, gy - 0.8 * k, wb], [a, gy, wa]], Object.assign({ ref: [a, gy + 9, 0] }, o('#232D35')));
          A([[a, gy + 3 * k, -wa], [b, gy + 3 * k, -wb], [b, gy + 3 * k, wb], [a, gy + 3 * k, wa]], Object.assign({ ref: [a, gy - 9, 0] }, o('#232D35')));
        }
        const w0 = wd(gx[0], gy), face = (z0, z1, y0, y1, x, c, m) => A([[x, y0, z0], [x, y0, z1], [x, y1, z1], [x, y1, z0]], Object.assign({ ref: [x + 9, y0, z0] }, o(c, m)));
        face(-w0, w0, gy, gy + 3 * k, gx[0], '#2F3B44');
        face(-w0 * 0.3, w0 * 0.3, gy + 0.6 * k, gy + 2.4 * k, gx[0] - 0.2, '#E8A24B', MAT.light);
        const w1 = wd(px, gy + 8 * k) * 0.98, y0 = gy + 3 * k, y1 = gy + 17 * k;
        face(-w1, w1, y0, y1, px, '#48555F');
        const sw = Math.min(10.5 * k, w1 * 2 / 5.6);
        for (let i = -2; i <= 2; i++) {
          const z = i * sw * 1.1, a = z - sw / 2, b = z + sw / 2, t = y0 + 1.6 * k, u = t + sw * 0.98; face(a, b, t, u, px - 0.25, '#0E1A22', MAT.light);
          const f = (za, zb, ya, yb, c) => face(lerp(a, b, za), lerp(a, b, zb), lerp(t, u, ya), lerp(t, u, yb), px - 0.45, c, MAT.light);
          if (Math.abs(i) === 2) { f(0.15, 0.85, 0.12, 0.5, '#4A9BE0'); f(0.15, 0.85, 0.5, 0.86, '#9A6433'); f(0.35, 0.65, 0.47, 0.52, '#F2C14E'); }
          else if (i) { f(0.46, 0.52, 0.2, 0.85, '#D86AD8'); f(0.2, 0.8, 0.8, 0.84, '#5AC58A'); f(0.3, 0.42, 0.35, 0.42, '#5AC58A'); }
          else for (let j = 0; j < 4; j++) f(0.15, [0.8, 0.6, 0.72, 0.5][j], 0.2 + j * 0.17, 0.27 + j * 0.17, ['#5AC58A', '#F3F0E8', '#5AC58A', '#F2C14E'][j]);
        }
        // the pedestal with the thrust levers, and the panel overhead with its rows of lit switches
        const pw = 6 * k; box(px - 25 * k, px, fy - 14 * k, fy, -pw, pw, o('#48555F'), 'bot');
        for (const z of [-2.2, 2.2]) { rod([px - 9 * k, fy - 14 * k, z * k], [px - 11 * k, fy - 20 * k, z * k], 0.6 * k, o(LIP), 4); box(px - 12.4 * k, px - 9.8 * k, fy - 21.4 * k, fy - 19.6 * k, (z - 1.6) * k, (z + 1.6) * k, o('#E9ECEE')); }
        for (let i = 0; i < 3; i++) box(px - (24 - i * 3.4) * k, px - (22 - i * 3.4) * k, fy - 14.4 * k, fy - 14 * k, -4 * k, 4 * k, o(i ? '#5AC58A' : '#E8A24B', MAT.light));
        { const a = x1 - 22 * k, b = x1 - 1, w = Math.min(9 * k + 2, half(a, yT) * 0.4), Y = (x) => sec(st, x)[0] + 3.4;
          const q = [[a, Y(a), -w], [b, Y(b), -w], [b, Y(b), w], [a, Y(a), w]]; A(q, Object.assign({ ref: [a, Y(a) - 9, 0] }, o('#48555F')));
          for (let i = 1; i < 6; i++) for (let j = 0; j < 6; j++) { const x = lerp(a, b, i / 6), z = lerp(-w, w, (j + 0.7) / 6.4), y = lerp(Y(a), Y(b), i / 6) + 0.25; A([[x, y, z], [x + 1, y, z], [x + 1, y, z + w * 0.14], [x, y, z + w * 0.14]], Object.assign({ ref: [x, y - 9, z] }, o((i + j) % 4 ? '#D7DEE2' : '#5AC58A', MAT.light))); } }
        // the two pilots' seats, their control wheels, and the consoles beside them
        const zs = Math.min(15 * k, half(x1 - 10, fy - 8 * k) * 0.5), sx0 = px - 32 * k;
        for (const sg of [1, -1]) {
          const z = zs * sg, w = Math.min(7 * k, zs - pw * 0.55), S1 = '#3C5A70', S2 = '#2E4759';
          box(sx0 + 4 * k, sx0 + 13 * k, fy - 6 * k, fy, z - w * 0.6, z + w * 0.6, o(DKG), 'bot');
          const pr = (pts, w2, c) => { const cx = pts.reduce((a, q) => a + q[0], 0) / pts.length, cy = pts.reduce((a, q) => a + q[1], 0) / pts.length, r = { ref: [cx, cy, z] };
            for (const d of [-w2, w2]) A(pts.map(([x, y]) => [x, y, z + d]), Object.assign({}, r, o(c)));
            for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; A([[a[0], a[1], z - w2], [b[0], b[1], z - w2], [b[0], b[1], z + w2], [a[0], a[1], z + w2]], Object.assign({}, r, o(c))); } };
          const X = (v) => sx0 + v * k, Yy = (v) => fy - v * k;
          pr([[X(1), Yy(10)], [X(15), Yy(11.5)], [X(17), Yy(9.5)], [X(16), Yy(6.5)], [X(1), Yy(5.5)]], w, S1);
          pr([[X(0), Yy(8)], [X(4), Yy(9.5)], [X(1.5), Yy(27)], [X(-0.5), Yy(28.5)], [X(-3), Yy(27.5)]], w, S1);
          pr([[X(-2.6), Yy(28.5)], [X(1), Yy(28.8)], [X(0.4), Yy(35)], [X(-1), Yy(36)], [X(-3.2), Yy(35)]], w * 0.55, S2);
          for (const d of [-1, 1]) box(X(2), X(13), Yy(16), Yy(14.6), z + d * w - 0.8 * k, z + d * w + 0.8 * k, o(DKG));
          rod([px - 5 * k, fy, z], [px - 7 * k, fy - 17 * k, z], 0.8 * k, o('#232D35'), 5);
          rod([px - 7 * k, fy - 17 * k, z - 4.5 * k], [px - 7 * k, fy - 17 * k, z + 4.5 * k], 0.7 * k, o('#232D35'), 5, true);
          for (const d of [-4.5, 4.5]) rod([px - 7 * k, fy - 16.6 * k, z + d * k], [px - 7.6 * k, fy - 21 * k, z + d * k], 0.75 * k, o('#232D35'), 5, true);
          const ci = z + sg * (w + 1.8 * k), co = Math.min(half(sx0, fy - 12 * k), half(px, fy - 12 * k)) * 0.95;
          if (co - Math.abs(ci) > 1) box(sx0 + 2 * k, px, fy - 13 * k, fy, Math.min(ci, co * sg), Math.max(ci, co * sg), o('#5B6972'), 'bot');
          // a wiper parked at the foot of the windscreen
          const wp = (x, a, u) => hullAt(st, x, sg > 0 ? a : PI - a, u).p, wa = PI / 2 - 0.12; rod(wp(x2 + 1.6, wa, 0.6), wp(x1 + (x2 - x1) * 0.4, wa - 0.28, 1), 0.35, o(DARK), 4);
        }
      }
      return { st, panes, build, fy, x0: x0 - 16 * k - 6, x1: x2 };
    }

    // fuselage: radome, the skin (its near half peels away), the end caps
    const F = (() => {
      const st = S.fus.map(([x, t, b, w]) => [x, t, b, w != null ? w : Math.min(S.hw, (b - t) / 2)]), l = st[st.length - 1], k = st[st.length - 2], r1 = (l[2] - l[1]) / 2, r0 = (k[2] - k[1]) / 2;
      // close a blunt nose with a round cap (not where a propeller's spinner sits)
      const cap = r1 < 13 && !(S.props || []).some((q) => !q.z && !q.aft), xe = l[0] + Math.min(r1, r1 * r1 * (l[0] - k[0]) / (r0 * r0 - r1 * r1));
      if (cap) st.push([xe, (l[1] + l[2]) / 2 - 0.02, (l[1] + l[2]) / 2 + 0.02, 0.02]);
      const f = refine(st, cap ? xe : null);
      // stations just where the radome, a nose door and the peeled part begin
      for (const x of [S.radome, S.nose && S.nose[0], S.aft, ...S.cut]) if (x > f[0][0] && x < f[f.length - 1][0] && !f.some((r) => Math.abs(r[0] - x) < 0.02)) { const i = f.findIndex((r) => r[0] > x); f.splice(i, 0, [x, ...sec(f, x)]); }
      return f;
    })(), p = S.p;
    // the windows of the flight deck and other see-through panes, before the skin is made round them
    const DK = S.ck ? deckPlan(S.ckOn || F, S.ck, S.dkY) : null;
    if (DK) for (const sg of [1, -1]) for (const q of DK.panes(sg)) pane(DK.st, p.deck, q);
    const xa = (st, pts, sg) => soften(st, onHull(st, pts, sg).filter((q, i, l) => { const a = l[(i + l.length - 1) % l.length], b = l[(i + 1) % l.length]; return Math.abs((q[0] - a[0]) * (b[1] - q[1]) - (b[0] - q[0]) * (q[1] - a[1])) > 0.02; }), 5);
    for (const [n, pts, out, co] of S.panels || []) if (!co) for (const sg of [1, -1]) pane(F, n, xa(F, pts, sg));
    for (const [n, x0, x1, a0, a1] of S.screen ? (Array.isArray(S.screen[0]) ? S.screen : [S.screen]) : []) pane(F, n, soften(F, [0, 1, 2, 3, 4, 5, 6].map((i) => [x0, lerp(a0, a1, i / 6)]).concat([6, 5, 4, 3, 2, 1, 0].map((i) => [x1, lerp(a0, a1, i / 6)])), 3));
    for (const [n, q] of S.shield || []) { pane(F, n, soften(F, q, 3)); pane(F, n, soften(F, q.map(([x, a]) => [x, PI - a]), 3)); }
    // a pane given as [x, angle] points on the left side, front to back over the top (a glider's canopy)
    if (S.canopy) pane(F, S.canopy.n, soften(F, S.canopy.pts.concat(S.canopy.pts.slice().reverse().map(([x, a]) => [x, PI - a])), 3), 1.4);
    hull(F, 72, (x, a, k) => {
      const near = Math.cos(a) > 0.05 && x > S.cut[0] && x < S.cut[1], tag = near ? 1 : 0;
      if (x > S.radome) return { n: p.radome, co: '#DFE3E5', ci: IN, tag, cut: near };
      // a nose that opens (a freighter's nose door) has its own part number
      if (S.nose && x > S.nose[0]) return { n: S.nose[1], co: S.skin || SKIN, ci: IN, tag, cut: near, m: MAT.skin };
      // the face of a boat hull's step is drawn on its own
      if (S.step && x > S.step && x < S.step + 0.5 && Math.sin(a) < -0.5) return null;
      // aft of S.aft the skin belongs to no numbered part (the floatplane's list has a cabin, but no fuselage)
      return { n: x < S.aft ? 0 : p.fus, co: (S.low ? S.low(k) : Math.sin(a) < (S.sect ? -0.5 : -0.45)) ? S.skin2 || SKIN2 : S.skin || SKIN, ci: IN, tag, cut: near, m: MAT.skin };
    });
    if (S.grid) A(Array.from({ length: 72 }, (_, k) => hullAt(F, F[0][0] + 0.02, S.grid(F[0][0], k), 0).p), { n: p.fus, co: DARK }); else disc(F[0][0], F[0].slice(1), 0, 14, { n: p.apu || p.fus, co: DARK });
    // an open cowling (S.open) shows the engine through its front
    if (F[F.length - 1][3] > 1 && !S.open) disc(F[F.length - 1][0], F[F.length - 1].slice(1), 0, 36, { n: p.radome, co: '#DFE3E5' });
    for (const f of S.fair || []) if (f.hull) hull(f.st, 60, (x, a) => ({ n: f.n, co: f.co, ci: f.ci || IN, tag: Math.cos(a) > 0.05 ? 1 : 0, cut: true, m: MAT.skin })); else loft(f.st, f.z, 18, (x, a) => ({ n: f.n, co: f.co || '#E2E6E3', ci: f.ci || IN, a: f.a, tag: f.peel && Math.cos(a) > 0.05 ? 1 : 0, cut: !!f.peel, nl: true }));
    // windows, doors and the flight deck windows, on both sides
    const nearTag = (sg) => (sg > 0 ? 1 : 0);
    // a rectangle with rounded corners, as a polygon in the side view
    const rrect = (x0, y0, x1, y1, rc) => { const q = []; for (const [cx, cy, a] of [[x1 - rc, y1 - rc, 0], [x0 + rc, y1 - rc, 0.5], [x0 + rc, y0 + rc, 1], [x1 - rc, y0 + rc, 1.5]]) for (let i = 0; i <= 3; i++) { const t = (a + i / 6) * PI; q.push([cx + rc * Math.cos(t), cy + rc * Math.sin(t)]); } return q; };
    // a cabin window in its light rim, and a door, on the side sg of a hull
    const glassIn = (st, n, pts, sg) => {
      const q = pts.map(([u, y]) => [u, angAt(st, u, y, sg)]), o = { n, tag: nearTag(sg) };
      rim(st, q, -0.1, 0.7, 0.3, 0.12, Object.assign({ co: '#A9B4BA' }, o)); patch(st, q, 0.3, Object.assign({ co: GLASS }, o));
    };
    const port = (st, n, x0, y0, x1, y1, sg) => glassIn(st, n, rrect(x0, y0, x1, y1, Math.min(x1 - x0, y1 - y0) * 0.42), sg);
    const door = (st, n, x0, x1, y0, y1, sg) => {
      // the door: a thin dark gap round a panel a shade off the skin's colour, a round window in a rim, and the handle in
      // its recess
      const o = { n, tag: nearTag(sg) }, at = (pts) => pts.map(([x, y]) => [x, angAt(st, x, y, sg)]), out = onHull(st, rrect(x0, y0, x1, y1, Math.min(4, (x1 - x0) * 0.25)), sg);
      patch(st, out, 0.3, Object.assign({ co: '#ECEFF0' }, o)); rim(st, out, -0.1, 0.8, 0.34, 0.34, Object.assign({ co: '#5F6C75', m: MAT.matte }, o));
      const xm = (x0 + x1) / 2, dw = Math.min(3.4, (x1 - x0) / 5), h = y1 - y0, yw = y0 + h * 0.27, win = at(rrect(xm - dw, yw - dw * 1.35, xm + dw, yw + dw * 1.35, dw * 0.9));
      rim(st, win, -0.1, 0.8, 0.5, 0.42, Object.assign({ co: '#A9B4BA' }, o)); patch(st, win, 0.5, Object.assign({ co: GLASS }, o));
      const yh = y0 + h * 0.52, hw = Math.min(4, (x1 - x0) * 0.22), xh = x0 + (x1 - x0) * 0.3;
      patch(st, at(rrect(xh - hw * 0.8, yh - 1.8, xh + hw * 0.8, yh + 1.8, 1)), 0.42, Object.assign({ co: '#8B979F', m: MAT.matte }, o));
      patch(st, at(rrect(xh - hw * 0.6, yh - 0.6, xh + hw * 0.6, yh + 0.6, 0.5)), 0.9, Object.assign({ co: LIP }, o));
    };
    for (const w of [].concat(S.win || [])) for (const x of w.xs) for (const sg of [1, -1]) {
      if (w.oval) glassIn(F, w.n || p.cabin, Array.from({ length: 20 }, (_, i) => [x + w.w / 2 + w.w / 2 * Math.cos(i * PI / 10), (w.y0 + w.y1) / 2 + (w.y1 - w.y0) / 2 * Math.sin(i * PI / 10)]), sg);
      else port(F, w.n || p.cabin, x, w.y0, x + w.w, w.y1, sg);
    }
    for (const [n, x0, x1, y0, y1, sides] of S.doors) for (const sg of sides === 'l' ? [1] : [1, -1]) door(F, n, x0, x1, y0, y1, sg);
    for (const [n, pts, out, co] of S.panels || []) if (co) for (const sg of [1, -1]) {
      const q = onHull(F, pts, sg), o = { n, tag: nearTag(sg) };
      patch(F, q, 0.2, Object.assign({ co }, o), PANES.filter((k) => k.st === F && k.n === n && inside(q, ...[0, 1].map((j) => k.pts.reduce((a, r) => a + r[j], 0) / k.pts.length))).map((k) => k.pts));
      rim(F, q, -0.1, 0.8, 0.24, 0.24, Object.assign({ co: '#5F6C75', m: MAT.matte }, o));
    }
    glaze();
    if (DK) DK.build();
    // inside: the cabin floor, seats, holds, galleys and bays, the flight deck, the pressure bulkhead
    for (const dk of S.decks || [{ floor: S.floor, seats: S.seats }]) {
      const fl = dk.floor, cn = dk.n || p.cabin, xs = []; for (let x = fl.x0; x < fl.x1; x += 30) xs.push(x); xs.push(fl.x1);
      const half = (x) => { const s = sec(F, x), yc = (s[0] + s[1]) / 2, ry = (s[1] - s[0]) / 2; return s[2] * Math.cos(Math.asin(Math.max(-1, Math.min(1, (yc - fl.y) / ry)))) - 1; };
      for (let i = 1; i < xs.length; i++) { const a = xs[i - 1], b = xs[i]; A([[a, fl.y, -half(a)], [b, fl.y, -half(b)], [b, fl.y, half(b)], [a, fl.y, half(a)]], { n: cn, co: FLOOR, ci: IN, ref: [a, fl.y + 10, 0], nl: true }); }
      const se = dk.seats || { x0: 1, x1: 0 }, airliner = se.pitch && se.pitch < 30;
      for (let x = se.x0; x <= se.x1; x += se.pitch) {
        if ((se.skip || []).some(([a, b]) => x > a && x < b)) continue;
        for (const [z0, z1] of se.blocks) {
          if (!airliner) {
            box(x, x + se.pitch * 0.5, fl.y - se.h * 0.4, fl.y, z0, z1, { n: cn, co: SEAT, nl: true }, 'bot');
            box(x - 1.5, x + 2, fl.y - se.h, fl.y - se.h * 0.4, z0, z1, { n: cn, co: SEATB, nl: true }, 'bot');
            continue;
          }
          // one seat at a time: a cushion on a dark frame, a back leaning aft with a light headrest cover, and the
          // armrests between and beside the seats
          const ns = Math.max(1, Math.round((z1 - z0) / 11)), sw = (z1 - z0) / ns, h = se.h, ys = fl.y - h * 0.4;
          for (let k = 0; k < ns; k++) {
            const a = z0 + k * sw + 0.7, b = z0 + (k + 1) * sw - 0.7;
            box(x + 1, x + se.pitch * 0.5, fl.y - h * 0.22, fl.y, a + 1, b - 1, { n: cn, co: '#3A4A55', nl: true }, 'bot');
            box(x + 0.5, x + se.pitch * 0.52, ys, fl.y - h * 0.22, a, b, { n: cn, co: SEAT, nl: true });
            const lean = h * 0.12, P = (xx, yy, zz) => [xx, yy, zz], back = [[x - 1.5, ys], [x + 2.2, ys], [x + 2.2 - lean, fl.y - h * 0.86], [x - 1.5 - lean, fl.y - h * 0.86]];
            for (const zz of [a, b]) A(back.map(([xx, yy]) => P(xx, yy, zz)), { n: cn, co: SEATB, ref: [x, ys - 5, (a + b) / 2] });
            for (let i = 0; i < 4; i++) { const p0 = back[i], p1 = back[(i + 1) % 4]; A([P(p0[0], p0[1], a), P(p1[0], p1[1], a), P(p1[0], p1[1], b), P(p0[0], p0[1], b)], { n: cn, co: SEATB, nl: true, ref: [x, ys - h * 0.3, (a + b) / 2] }); }
            const hx = x - 1.5 - lean, hy = fl.y - h * 0.86;
            box(hx - 0.4, hx + 4.2, hy - h * 0.14, hy + 0.5, a + 1.5, b - 1.5, { n: cn, co: '#E9ECEE', nl: true });
          }
          for (let k = 0; k <= ns; k++) { const zz = z0 + k * sw; box(x + 1, x + se.pitch * 0.45, ys - h * 0.12, ys - h * 0.06, zz - 0.6, zz + 0.6, { n: cn, co: '#3A4A55', nl: true }); }
        }
      }
      // the overhead bins above the seats, along both sides of an airliner's cabin, in lengths with small gaps
      if (airliner && dk.bins !== false) {
        const top = (x) => sec(F, x)[0], H = (x) => fl.y - top(x);
        for (let x = se.x0 - 4; x < se.x1 + se.pitch * 0.5; x += 44) {
          const xe = Math.min(x + 42, se.x1 + se.pitch * 0.5), xm = (x + xe) / 2, hh = H(xm), y0 = fl.y - hh * 0.8, y1 = fl.y - hh * 0.6;
          if (hh < 40) continue;
          const half = (y) => { const s = sec(F, xm), yc = (s[0] + s[1]) / 2, ry = (s[1] - s[0]) / 2; return s[2] * Math.cos(Math.asin(Math.max(-1, Math.min(1, (yc - y) / ry)))); };
          const zo = Math.min(half(y0), half(y1)) - 1.5, zi = zo - Math.max(10, hh * 0.2);
          for (const sg of [1, -1]) {
            // the near side's bins go with the skin when it is peeled away, so the seats can be seen
            const tg = sg > 0 ? 1 : 0;
            box(x, xe, y0, y1, Math.min(zi * sg, zo * sg), Math.max(zi * sg, zo * sg), { n: cn, co: '#E9ECEE', nl: true, tag: tg });
            box(x + 0.5, xe - 0.5, y1 - 2.2, y1 - 1.6, sg > 0 ? zi - 0.4 : -zi, sg > 0 ? zi : -zi + 0.4, { n: cn, co: '#B9C3C8', nl: true, tag: tg });
          }
        }
      }
    }
    for (const [n, x0, x1, y0, y1, z0, z1, co] of S.boxes) {
      // the flight deck has its own seats and panel, and what lies under its floor stays under it
      if (DK && n === p.deck) continue;
      const y = DK && x1 > DK.x0 && x0 < DK.x1 && y0 < DK.fy + 1.5 && y1 > DK.fy + 3 ? DK.fy + 1.5 : y0;
      box(x0, x1, y, y1, z0, z1, { n, co });
    }
    if (S.bh) disc(S.bh.x, sec(F, S.bh.x), 0, 20, { n: S.bh.n, co: '#A7B8C2' }, 0.97);
    // wings, with the fuel tank inside the left one
    const wat = S.wing ? surf(S.wing) : null;
    // flap-track fairings: long thin pods under the wing's trailing edge, each part of the flap whose track it covers
    for (const [n, zf] of (wat && S.ftf) || []) for (const sg of [1, -1]) {
      const [le, te, y, t] = wat(zf), L = le - te, D = Math.max(4, 0.15 * L), hw = Math.max(2.2, 0.05 * L), top = y + 0.2 * t;
      loft([[te - 0.38 * L, 0.05, 0.25], [te - 0.12 * L, 0.7, 0.85], [te + 0.15 * L, 1, 1], [te + 0.4 * L, 0.72, 0.8], [te + 0.58 * L, 0.08, 0.3]]
        .map(([x, d, w]) => [x, top, top + D * d, hw * w]), zf * sg, 10, () => ({ n, co: SURF, nl: true }));
    }
    if (S.winglet) for (const sg of [1, -1]) plate(S.winglet.pts, S.winglet.z * sg, 2.5, { n: S.winglet.n, co: WINGC });
    // engines: turbofans on pylons, or turboprops in nacelles under a high wing
    for (const e of S.fans || []) for (const sg of [1, -1]) {
      const z = e.z * sg, body = round(e.body, e.y);
      loft(body, z, 20, (x) => ({ n: x > e.rev ? p.eng : p.rev, co: NAC, ci: LIP, nl: true }));
      loft(round(e.noz, e.y), z, 16, () => ({ n: p.noz, co: LIP, nl: true }));
      loft(round(e.plug, e.y), z, 12, () => ({ n: p.noz, co: '#6C7A84', nl: true }));
      annulus(e.body[e.body.length - 1][0], e.y, z, e.fan, e.body[e.body.length - 1][1], { n: p.eng, co: LIP });
      annulus(e.body[0][0], e.y, z, e.noz[e.noz.length - 1][1], e.body[0][1], { n: p.rev, co: DARK });
      disc(e.body[e.body.length - 1][0] - 8, [e.y - e.fan, e.y + e.fan, e.fan], z, 20, { n: p.eng, co: DARK });
      // the fan: wide, swept, twisted blades in front of the dark core
      { const xf = e.body[e.body.length - 1][0] - 5, rs = Math.max(3, e.fan * 0.3), nb = 22;
        for (let i = 0; i < nb; i++) {
          const th = i * 2 * PI / nb, P = (rr, dth, dx) => [xf + dx, e.y - rr * Math.cos(th + dth), z + rr * Math.sin(th + dth)];
          A([P(rs, -0.09, 1.8), P(e.fan * 0.97, 0.02, 0.6), P(e.fan * 0.97, 0.16, -0.6), P(rs, 0.12, -1.8)], { n: p.eng, co: '#7D8A93', nl: true, turn: [[xf, e.y, z], [-3, 0, 0]] });
        } }
      loft(round(e.spin, e.y), z, 12, () => ({ n: p.eng, co: '#E2E6E3', nl: true }));
      // a pylon under a wing is a plate; one on the side of the rear fuselage is a box [x0, x1, y0, y1, z0, z1]
      if (e.pbox) { const [x0, x1, y0, y1, z0, z1] = e.pbox; box(x0, x1, y0, y1, Math.min(z0 * sg, z1 * sg), Math.max(z0 * sg, z1 * sg), { n: p.pylon, co: '#B9C3C9' }); }
      else plate(e.pylon, z, 4, { n: p.pylon, co: '#B9C3C9' });
    }
    // propellers: in a nacelle on each wing, or one on the nose (z = 0, no nacelle); bl blades, c the half chord at the root
    for (const e of S.props || []) for (const sg of e.z ? [1, -1] : [1]) {
      const z = e.z * sg, nb = e.bl || 6, c0 = e.c || 5, r0 = e.r0 || 9;
      if (e.st) {
        loft(e.st, z, 20, () => ({ n: p.eng, co: NAC, ci: LIP, nl: true }));
        disc(e.st[e.st.length - 1][0], e.st[e.st.length - 1].slice(1), z, 16, { n: p.eng, co: NAC });
        decal(e.st, z, e.exh, sg, { n: p.exh, co: DARK, nl: true });
      }
      loft(round(e.spin, e.y), z, 14, () => ({ n: p.spin || p.prop, co: '#E2E6E3', nl: true }));
      for (let i = 0; i < nb; i++) {
        const th = i * 2 * PI / nb + 0.3 * sg, ca = Math.cos(th), sa = Math.sin(th);
        // twist: the blade's angle eases off towards the tip
        const pt = (r, c) => { const tw = 0.55 + 0.25 * (r - r0) / (e.r - r0); return [e.x + c * tw, e.y - r * ca + c * Math.sqrt(1 - tw * tw) * sa, z + r * sa + c * Math.sqrt(1 - tw * tw) * ca]; };
        const R = (u) => r0 + (e.r - r0) * u, cw = [[0, 0.8], [0.25, 1.05], [0.5, 1], [0.75, 0.82], [0.9, 0.62], [0.97, 0.4], [1, 0.15]];
        const turn = [[e.x, e.y, z], [-5, 0, 0]];
        // the blade outline, round from the root to its rounded tip; the last part is painted light, as tips are
        const edge = (C) => C.map(([u, k]) => pt(R(u), -c0 * k)).concat(C.slice().reverse().map(([u, k]) => pt(R(u), c0 * k)));
        A(edge(cw.slice(0, -2)), { n: p.prop, co: DARK, turn });
        A(edge(cw.slice(-3)), { n: p.prop, co: '#E2E6E3', turn });
      }
    }
    // tail
    // one fin in the middle, or a pair at z = +-S.fin.z
    // a fin that leans outward (tilt: how far out per unit up from its base) is a plate sheared sideways
    const lean = (pts, z, hw, o, t) => {
      const P = (q, d) => [q[0], q[1], z + (S.fin.base - q[1]) * t + d], c = [pts.reduce((a, q) => a + q[0], 0) / pts.length, pts.reduce((a, q) => a + q[1], 0) / pts.length, 0];
      c[2] = z + (S.fin.base - c[1]) * t;
      A(pts.map((q) => P(q, hw)), Object.assign({ ref: [c[0], c[1], c[2] - 9] }, o)); A(pts.map((q) => P(q, -hw)), Object.assign({ ref: [c[0], c[1], c[2] + 9] }, o));
      for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; A([P(a, -hw), P(b, -hw), P(b, hw), P(a, hw)], Object.assign({ ref: c }, o)); }
    };
    for (const sg of S.fin.z ? [1, -1] : [1]) {
      const z = (S.fin.z || 0) * sg, t = (S.fin.tilt || 0) * sg;
      const pl = (pts, hw, o) => (t ? lean(pts, z, hw, o, t) : plate(pts, z, hw, o));
      if (S.fin.fin) pl(S.fin.fin, S.fin.hw, { n: p.fin, co: S.fin.co });
      if (S.fin.rud) pl(S.fin.rud, S.fin.hw * 0.7, { n: p.rud, co: S.fin.rco });
    }
    if (S.fin.boot) plate(S.fin.boot, 0, S.fin.hw + 0.6, { n: S.fin.bootN, co: DARK, host: p.fin });
    surf(S.stab);
    // landing gear
    for (const g of S.gear) for (const sg of g.mirror ? [1, -1] : [1]) {
      if (g.strut) {
        const [x0, x1, y0, y1, z] = g.strut, xm = (x0 + x1) / 2, rr = Math.max(1.4, (x1 - x0) / 2), ym = y0 + (y1 - y0) * 0.55, zz = z * sg;
        rod([xm, y0, zz], [xm, ym, zz], rr, { n: g.n, co: LIP }, 8, true);
        rod([xm, ym - 2, zz], [xm, y1, zz], rr * 0.72, { n: g.n, co: '#D3DADE' }, 8, true);
        // the torque link: two short arms from the cylinder to the sliding piston, folded forward
        const ya = ym - 3, yb = ym + (y1 - ym) * 0.5, yk = (ya + yb) / 2, xk = xm + rr * 2.4;
        rod([xm + rr, ya, zz], [xk, yk, zz], rr * 0.28, { n: g.n, co: DARK }, 4); rod([xk, yk, zz], [xm + rr * 0.8, yb, zz], rr * 0.28, { n: g.n, co: DARK }, 4);
      }
      if (g.beam) box(g.beam[0], g.beam[1], g.beam[2], g.beam[3], g.strut[4] * sg - 2, g.strut[4] * sg + 2, { n: g.n, co: LIP });
      for (const x of g.x) for (const wz of g.zs) wheel(x, g.y, wz * sg, g.r, g.w, { n: g.n, co: DARK });
      if (g.strut && !S.noDoors) {
        const [x0, x1, y0, y1, z] = g.strut, xm = (x0 + x1) / 2, yd = Math.min(y0 + (y1 - y0) * 0.6, g.y - g.r - 2), dl = Math.max(7, g.r * 0.75);
        if (yd > y0 + 4) {
          const door = [[xm - dl, y0], [xm + dl, y0], [xm + dl * 0.8, yd], [xm - dl * 0.8, yd]];
          if (z) plate(door, z * sg + sg * Math.max(3, (x1 - x0) / 2 + 1.5), 0.6, { n: g.n, co: SKIN2 });
          else { const zo = Math.max(...g.zs.map(Math.abs)) + g.w / 2 + 1.5; for (const sd of [1, -1]) plate(door, sd * zo, 0.6, { n: g.n, co: SKIN2 }); }
        }
      }
    }
    // lights, antennas, pitot tubes, extras
    for (const [n, x, y, z, co, host] of S.lights) {
      // a round lamp
      const sm = ++smN, P = (i, k) => { const a = i / 5 * PI, b = k / 10 * 2 * PI; return [x + 2.6 * Math.cos(a), y - 2.6 * Math.sin(a) * Math.cos(b), z + 2.6 * Math.sin(a) * Math.sin(b)]; };
      for (let i = 0; i < 5; i++) for (let k = 0; k < 10; k++) A([P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1)], { n, co, host, nl: true, sm, m: MAT.light, ref: [x, y, z] });
    }
    for (const pts of S.ant) plate(pts, 0, 1.2, { n: p.ant, co: LIP });
    if (S.pitot) { const [x0, x1, y] = S.pitot; for (const sg of [1, -1]) { const z = onLoft(F, 0, x0 + 3, y, sg, 0)[2], o = { n: p.pitot, co: LIP }; rod([x0 + 1, y, z - sg], [x0 + 4, y, z + 3.2 * sg], 0.9, o, 5); rod([x0 + 3.4, y, z + 3.2 * sg], [x1, y, z + 3.2 * sg], 0.8, o, 5, true); } }
    if (S.extra) S.extra({ A, box, plate, decal, F, sec, rp, onLoft, wheel, rod, band, port, door });

    const anch = {}; for (const k in S.anch) { const w = W(S.anch[k]); anch[k] = [w, exOf({ n: +k }, w)]; }
    const TAG = {}, open = {}, low = {};
    for (const q of polys) { if (q.cap) continue; if (!q.tag) open[q.n0] = 1; else low[q.n0] = Math.min(low[q.n0] || 99, q.tag); }
    for (const k in low) if (!open[k]) TAG[k] = low[k];
    smooth();
    // the ground the shadow lies on: the lowest point of the aircraft, the bottom of its wheels
    const ground = Math.min(...polys.map((q) => Math.min(...q.p.map((v) => v[1]))));
    return Object.assign({ polys, anch, tag: TAG, maxPeel: 1, T: W(S.T), sp: 0.3, ground }, S.cam);
  }

  // wings: the planform of the top view, converted into side-view units
  const planform = (ds, LE, TE, conv, k, y, t) => ds.map((d) => { const z = d * k, u = Math.max(0, Math.min(1, (z - y[0]) / (y[1] - y[0]))); return [z, conv(LE(d)), conv(TE(d)), lerp(y[2], y[3], u), lerp(t[0], t[1], u)]; });
  const span = (a, b, z) => z > a && z < b;

  function narrowbody() {
    const LE = (d) => 543 - (d - 18) * 0.5252, TE = (d) => (d <= 57 ? 488 - (d - 18) * (3.5 / 39) : 484.5 - (d - 57) * 0.295), conv = (x) => 954 - (672 - x) * 2.6;
    const xs = []; for (let x = 270; x < 796; x += 15) if (x < 490 || x > 532) xs.push(x);
    const W1 = [0, 10, 110], E = [0, -40, 110], T1 = [-60, 0, 70];
    return aircraft({
      p: { radome: 1, deck: 2, pitot: 3, cabin: 7, fus: 13, eng: 16, pylon: 17, rev: 18, noz: 19, fin: 29, rud: 30, apu: 31, ant: 36 },
      fus: [[62, 194, 206], [70, 190.9, 207.7], [85, 186.5, 211.3], [110, 181.4, 218], [140, 177.7, 226.8], [180, 176, 238.8], [200, 176, 244.6], [250, 176, 257.9], [300, 176, 267.5],
        [330, 176, 270], [840, 176, 270], [870, 177.7, 270], [900, 184, 269.3], [920, 192.7, 266], [937, 206, 258.3], [948, 224.9, 245], [949.6, 234.6, 236.2]],
      hw: 47, radome: 926, cut: [64, 926],
      win: { xs, y0: 202, y1: 212, w: 7 },
      doors: [[6, 812, 832, 188, 234, 'b'], [10, 214, 233, 186, 230, 'b'], [9, 498, 510, 197, 221, 'b'], [9, 516, 528, 197, 221, 'b']],
      ck: [874, 900, 919], dkY: 238,
      floor: { x0: 204, x1: 900, y: 238 },
      seats: { x0: 270, x1: 790, pitch: 19, h: 26, blocks: [[9, 43], [-43, -9]] },
      boxes: [[8, 237, 262, 190, 238, -26, 26, BOX], [11, 718, 812, 241, 262, -22, 22, HOLDC], [12, 262, 388, 241, 262, -22, 22, HOLDC],
        [4, 868, 904, 228, 254, -22, 22, RACK], [33, 146, 170, 206, 218, -6, 6, ORANGE], [31, 84, 122, 198, 208, -7, 7, '#6C7A84'],
        [2, 902, 910, 206, 220, -26, 26, DARK], [2, 878, 892, 216, 238, 6, 24, SEAT], [2, 878, 892, 216, 238, -24, -6, SEAT]],
      bh: { x: 200, n: 32 },
      fair: [{ n: 21, z: 0, peel: true, st: [[392, 236, 266, 30], [420, 236, 282, 46], [450, 236, 285, 50], [572, 236, 285, 50], [600, 236, 280, 46], [620, 236, 266, 30]] }],
      wing: { st: planform([10, 18, 57, 157], LE, TE, conv, 2.6, [47, 408, 254, 219], [11, 4]), br: [60, 100, 300, 310, 380, 390, 400], tank: { z0: 60, z1: 380, n: 26 }, tip: { n: 14, co: WINGC },
        part: (z, u, up, sg) => {
          if (u < 0.12) return span(60, 400, z) ? { n: 22, co: SURF } : { n: 14, co: WINGC };
          if (u > 0.76) return z < 300 ? { n: 23, co: SURF } : span(310, 390, z) ? { n: 24, co: SURF } : { n: 14, co: up ? WINGC : WINGL };
          if (up && u > 0.6 && span(100, 300, z)) return { n: 25, co: SURF2 };
          return { n: 14, co: up ? WINGC : WINGL, tag: up && sg > 0 && u > 0.12 && u < 0.6 && span(60, 380, z) ? 1 : 0 };
        } },
      winglet: { n: 15, z: 408, pts: [[420, 218], [414, 188], [408, 170], [400, 170], [397, 192], [392, 220]] },
      fans: [{ y: 280, z: 135, body: [[600, 13], [612, 16], [650, 23.5], [700, 26], [716, 26]], rev: 650, noz: [[578, 6], [600, 10]], plug: [[560, 0.5], [578, 4]], fan: 23.5, spin: [[709, 7], [718, 0.5]],
        pylon: [[706, 256], [676, 242], [566, 246], [590, 260]] }],
      fin: { fin: [[262, 177], [148, 36], [126, 38], [140, 183]], rud: [[126, 38], [100, 36], [112, 186], [140, 183]], hw: 5, co: '#1C3A4F', rco: '#2C5068' },
      stab: { st: [[0, 202, 128, 199, 4], [20, 200, 128, 198, 4], [146, 128, 100, 187, 2]], tip: { n: 27, co: WINGC }, part: (z, u, up) => (u > 0.68 ? { n: 28, co: SURF } : { n: 27, co: up ? WINGC : WINGL }) },
      ftf: [[23, 125], [23, 200], [23, 270], [24, 350]],
      gear: [{ n: 20, mirror: true, x: [505], y: 297, r: 13, w: 9, zs: [80, 98], strut: [502, 508, 250, 297, 89] }, { n: 5, x: [868], y: 298, r: 12, w: 7, zs: [-6, 6], strut: [865, 871, 262, 298, 0] }],
      lights: [[34, 470, 173, 0, RED], [34, 540, 273, 0, RED], [35, 430, 219, 410, GREEN, 14], [35, 430, 219, -410, RED, 14], [35, 60, 200, 0, WHITE, 13]],
      ant: [[[596, 176], [604, 160], [610, 160], [606, 177]], [[698, 176], [703, 166], [707, 166], [705, 177]], [[758, 269], [763, 280], [767, 280], [765, 269]]],
      pitot: [914, 930, 224],
      anch: { 1: [946, 236, 14], 2: [890, 196, 30], 3: [925, 222, 44], 4: [886, 240, 0], 5: [868, 286, 10], 6: [822, 211, 48], 7: [700, 222, 0], 8: [251, 210, 0],
        9: [513, 206, 48], 10: [224, 208, 48], 11: [765, 254, 0], 12: [325, 254, 0], 13: [600, 190, 42], 14: [480, 240, 280], 15: [403, 186, 408], 16: [684, 270, 161],
        17: [640, 250, 135], 18: [625, 266, 155], 19: [574, 280, 142], 20: [505, 288, 105], 21: [460, 284, 40], 22: [560, 240, 230], 23: [470, 250, 140], 24: [412, 230, 350],
        25: [492, 243, 175], 26: [522, 246, 300], 27: [160, 196, 110], 28: [118, 190, 100], 29: [190, 110, 0], 30: [118, 110, 0], 31: [100, 200, 0], 32: [200, 220, 0],
        33: [158, 212, 0], 34: [470, 168, 0], 35: [430, 219, 410], 36: [603, 162, 0] },
      ex: { 1: [70, 0, 0], 5: [0, -40, 0], 6: [0, 0, 30], 9: [0, 0, 30], 10: [0, 0, 30], 14: W1, 15: W1, 22: W1, 23: W1, 24: W1, 25: W1, 26: W1, 35: W1,
        16: [40, -40, 110], 18: E, 19: [-40, -40, 110], 17: [0, -15, 110], 20: [0, -45, 40], 21: [0, -30, 0], 27: T1, 28: [-80, 0, 70], 29: [-40, 70, 0], 30: [-70, 70, 0],
        31: [-60, 0, 0], 36: [0, 25, 0] },
      T: [505, 228, 0], cam: { home: { yaw: -0.62, pitch: 0.36 }, D: 2600, fw: 1080, fh: 600, narrow: { yaw: -1.2, pitch: 0.45, fw: 660, fh: 700 } },
    });
  }

  function widebody() {
    const LE = (d) => (d <= 130 ? 540 - (d - 15) * 0.625 : 468.1 - (d - 130) * 1.2), TE = (d) => (d <= 55 ? 480 - (d - 15) * 0.15 : d <= 130 ? 474 - (d - 55) * 0.42 : 442.5 - (d - 130) * 0.18), conv = (x) => 955 - (665 - x) * 2.7;
    const DOORS = [852, 720, 410, 228], xs = []; for (let x = 246; x < 836; x += 11) if (!DOORS.some((d) => Math.abs(x - d) < 16)) xs.push(x);
    const W1 = [0, 10, 110], E = [0, -40, 110], T1 = [-60, 0, 70];
    return aircraft({
      p: { radome: 1, deck: 2, pitot: 3, cabin: 8, fus: 14, eng: 17, pylon: 18, rev: 19, noz: 20, fin: 31, rud: 32, apu: 33, ant: 38 },
      fus: [[58, 216, 226], [66, 212.9, 227.1], [80, 208.6, 229.2], [110, 202.1, 234.5], [150, 196.6, 242.6], [200, 194, 253.2], [260, 194, 265.1], [300, 194, 271.3], [345, 194, 275],
        [850, 194, 275], [880, 195.5, 275], [910, 201.3, 274], [930, 209.6, 269.7], [944, 220, 262.5], [952, 233.8, 252.1], [953.5, 242.6, 244.1]],
      hw: 40.5, radome: 932, cut: [60, 932],
      win: { xs, y0: 210, y1: 218, w: 4.5 },
      doors: [[6, 844, 860, 203, 233, 'b'], [9, 712, 728, 203, 233, 'b'], [9, 402, 418, 203, 233, 'b'], [10, 220, 236, 203, 233, 'b']],
      ck: [880, 904, 923], dkY: 238,
      floor: { x0: 200, x1: 910, y: 238 },
      seats: { x0: 248, x1: 836, pitch: 11, h: 15, blocks: [[-9.3, 9.3], [16.3, 34.9], [-34.9, -16.3]], skip: DOORS.map((d) => [d - 12, d + 10]) },
      boxes: [[7, 790, 836, 197, 206, -24, 24, BOX], [11, 640, 830, 242, 267, -20, 20, HOLDC], [12, 300, 420, 242, 267, -20, 20, HOLDC], [13, 250, 296, 244, 262, -18, 18, HOLDC],
        ...[0, 1, 2, 3, 4].map((i) => [11, 646 + i * 36, 676 + i * 36, 247, 266, -16, 16, '#E4DCC6']), ...[0, 1, 2].map((i) => [12, 306 + i * 37, 336 + i * 37, 248, 266, -16, 16, '#E4DCC6']),
        [4, 880, 920, 240, 264, -18, 18, RACK], [35, 168, 188, 232, 241, -5, 5, ORANGE], [33, 60, 90, 216, 224, -5, 5, '#6C7A84'],
        [2, 906, 914, 222, 234, -22, 22, DARK], [2, 884, 898, 226, 238, 5, 20, SEAT], [2, 884, 898, 226, 238, -20, -5, SEAT]],
      bh: { x: 196, n: 34 },
      fair: [{ n: 22, z: 0, peel: true, st: [[420, 240, 270, 30], [450, 240, 286, 44], [480, 240, 289, 46], [600, 240, 289, 46], [636, 240, 285, 40], [652, 240, 270, 26]] }],
      wing: { st: planform([8, 15, 55, 130, 155], LE, TE, conv, 2.7, [40.5, 418, 259, 220], [14, 3]), br: [50, 90, 250, 260, 330, 340], tank: { z0: 50, z1: 330, n: 28 }, tip: { n: 16, co: WINGC },
        part: (z, u, up, sg) => {
          if (z > 351) return { n: 16, co: up ? WINGC : WINGL };
          if (u < 0.12) return span(50, 340, z) ? { n: 24, co: SURF } : { n: 15, co: WINGC };
          if (u > 0.76) return z < 250 ? { n: 25, co: SURF } : span(260, 340, z) ? { n: 26, co: SURF } : { n: 15, co: up ? WINGC : WINGL };
          if (up && u > 0.6 && span(90, 250, z)) return { n: 27, co: SURF2 };
          return { n: 15, co: up ? WINGC : WINGL, tag: up && sg > 0 && u > 0.12 && u < 0.6 && span(50, 330, z) ? 1 : 0 };
        } },
      fans: [{ y: 279, z: 135, body: [[504, 17], [520, 19], [548, 22], [590, 23], [600, 23]], rev: 548, noz: [[486, 6], [504, 9]], plug: [[470, 0.5], [486, 4]], fan: 21, spin: [[594, 6], [602, 0.5]],
        pylon: [[598, 260], [574, 250], [518, 252], [536, 262]] }],
      fin: { fin: [[262, 196], [132, 72], [122, 73], [136, 205]], rud: [[122, 73], [96, 72], [108, 208], [136, 205]], hw: 5, co: '#1C3A4F', rco: '#2C5068' },
      stab: { st: [[0, 208, 124, 222, 5], [20, 205, 124, 222, 5], [135, 120, 88, 212, 2]], tip: { n: 29, co: WINGC }, part: (z, u, up) => (u > 0.68 ? { n: 30, co: SURF } : { n: 29, co: up ? WINGC : WINGL }) },
      ftf: [[25, 115], [25, 180], [25, 235], [26, 300]],
      gear: [{ n: 21, mirror: true, x: [452, 478], y: 300, r: 10, w: 7, zs: [63, 81], strut: [462, 468, 250, 296, 72], beam: [444, 486, 294, 298] },
        { n: 5, x: [869], y: 301, r: 9, w: 6, zs: [-5, 5], strut: [866, 872, 268, 301, 0] }],
      lights: [[36, 520, 191, 0, RED], [36, 628, 278, 0, RED], [37, 342, 220, 420, GREEN, 15], [37, 342, 220, -420, RED, 15], [37, 56, 221, 0, WHITE, 14]],
      ant: [[[632, 194], [640, 178], [646, 178], [642, 195]], [[756, 194], [761, 184], [765, 184], [763, 195]], [[786, 274], [791, 284], [795, 284], [793, 274]]],
      pitot: [918, 934, 238],
      extra: ({ A, box }) => { box(432, 440, 276, 282, 18, 24, { n: 23, co: DARK }); A([[441, 266, 20], [441, 266, 22], [441, 292, 22], [441, 292, 20]], { n: 23, co: '#6C7A84' }); },
      anch: { 1: [947, 242, 14], 2: [898, 213, 26], 3: [930, 238, 38], 4: [900, 252, 0], 5: [869, 290, 8], 6: [852, 213, 42], 7: [813, 201, 0], 8: [650, 225, 0],
        9: [720, 213, 42], 10: [228, 213, 42], 11: [735, 258, 0], 12: [372, 258, 0], 13: [272, 256, 0], 14: [540, 206, 36], 15: [470, 246, 270], 16: [352, 222, 395],
        17: [574, 270, 158], 18: [560, 252, 135], 19: [527, 268, 154], 20: [482, 279, 146], 21: [466, 300, 90], 22: [628, 288, 40], 23: [436, 279, 22], 24: [560, 248, 240],
        25: [455, 258, 150], 26: [398, 238, 300], 27: [495, 250, 175], 28: [520, 252, 300], 29: [165, 220, 95], 30: [112, 216, 100], 31: [190, 140, 0], 32: [112, 140, 0],
        33: [76, 220, 0], 34: [196, 230, 0], 35: [178, 236, 0], 36: [520, 186, 0], 37: [342, 220, 420], 38: [640, 182, 0] },
      ex: { 1: [70, 0, 0], 5: [0, -40, 0], 6: [0, 0, 30], 9: [0, 0, 30], 10: [0, 0, 30], 15: W1, 16: W1, 24: W1, 25: W1, 26: W1, 27: W1, 28: W1, 37: W1,
        17: [40, -40, 110], 19: E, 20: [-40, -40, 110], 18: [0, -15, 110], 21: [0, -45, 40], 22: [0, -30, 0], 23: [0, -30, 0], 29: T1, 30: [-80, 0, 70], 31: [-40, 70, 0], 32: [-70, 70, 0],
        33: [-60, 0, 0], 38: [0, 25, 0] },
      T: [505, 235, 0], cam: { home: { yaw: -0.62, pitch: 0.36 }, D: 2600, fw: 1100, fh: 600, narrow: { yaw: -1.2, pitch: 0.45, fw: 680, fh: 720 } },
    });
  }

  function turboprop() {
    const LE = (d) => 518.45 - d * 0.03, TE = (d) => 489.4 + d * 0.053, conv = (x) => 948 - (650 - x) * 2.909;
    const xs = []; for (let x = 296; x < 792; x += 23) xs.push(x);
    const W1 = [0, 20, 110], T1 = [-50, 40, 60];
    const nac = [[462, 206, 214, 2], [470, 192, 228, 10], [484, 180, 234, 16], [500, 171, 236, 19], [576, 171, 238, 19], [596, 175, 238, 18], [612, 182, 237, 16], [628, 188, 232, 13]];
    return aircraft({
      p: { radome: 1, deck: 2, pitot: 3, cabin: 7, fus: 8, eng: 11, prop: 12, exh: 13, fin: 22, rud: 23, ant: 29 },
      fus: [[60, 200, 212], [70, 197.6, 213.5], [90, 193.5, 217], [120, 189, 223.4], [160, 184.9, 233.3], [210, 183, 246.6], [260, 183, 259.7], [300, 183, 268.9], [360, 183, 277],
        [860, 183, 277], [890, 185.8, 276.2], [915, 194.1, 271.7], [930, 203.7, 265.5], [940, 214, 258], [946, 226.6, 247.8], [947.5, 236.9, 238.1]],
      hw: 45, radome: 928, cut: [62, 928],
      win: { xs, y0: 207, y1: 220, w: 9 },
      doors: [[19, 242, 266, 196, 246, 'l'], [6, 814, 850, 196, 244, 'l']],
      ck: [872, 898, 921], dkY: 240,
      floor: { x0: 180, x1: 900, y: 240 },
      seats: { x0: 296, x1: 790, pitch: 25, h: 34, blocks: [[7, 36], [-36, -7]] },
      boxes: [[20, 184, 234, 204, 240, -30, 30, HOLDC], [0, 814, 866, 198, 240, -30, 30, HOLDC], [4, 885, 923, 240, 262, -20, 20, RACK], [26, 112, 134, 206, 215, -5, 5, ORANGE],
        [2, 904, 912, 214, 228, -24, 24, DARK], [2, 880, 894, 220, 240, 5, 22, SEAT], [2, 880, 894, 220, 240, -22, -5, SEAT]],
      bh: { x: 176, n: 21 },
      fair: [{ n: 8, z: 0, st: [[436, 178, 200, 18], [470, 166, 200, 26], [560, 164, 200, 26], [592, 178, 200, 18]] },
        ...[1, -1].map((sg) => ({ n: 15, z: 50 * sg, st: [[392, 268, 276, 8], [410, 262, 288, 18], [430, 262, 292, 22], [500, 262, 292, 22], [522, 264, 284, 16], [530, 266, 270, 6]] }))],
      wing: { st: planform([0, 148], LE, TE, conv, 2.909, [0, 430, 171, 160], [12, 6]), br: [20, 52, 276, 285, 300, 407, 425], tank: { z0: 52, z1: 300, n: 18 }, tip: { n: 9, co: WINGC },
        part: (z, u, up, sg) => {
          if (u < 0.12) return z > 20 ? { n: 10, co: DARK } : { n: 9, co: WINGC };
          if (u > 0.76) return span(52, 276, z) ? { n: 16, co: SURF } : span(285, 407, z) ? { n: 17, co: SURF } : { n: 9, co: up ? WINGC : WINGL };
          return { n: 9, co: up ? WINGC : WINGL, tag: up && sg > 0 && u > 0.12 && u < 0.6 && span(52, 300, z) ? 1 : 0 };
        } },
      props: [{ z: 131, st: nac, y: 210, x: 636, r: 62, spin: [[628, 12], [642, 9], [654, 0.5]], exh: [[470, 212], [486, 212], [486, 222], [470, 222]] }],
      fin: { fin: [[262, 187], [140, 66], [112, 66], [106, 206]], rud: [[112, 66], [96, 66], [84, 208], [106, 206]], hw: 4, co: '#D8DFE3', rco: '#C9D3DA',
        boot: [[262, 189], [140, 66], [146, 66], [267, 186]], bootN: 10 },
      stab: { st: [[0, 152, 80, 64, 4], [116, 110, 66, 62, 2.5]], tip: { n: 24, co: WINGC },
        part: (z, u, up) => (u < 0.12 ? { n: 10, co: DARK, host: 24 } : u > 0.68 ? { n: 25, co: SURF } : { n: 24, co: up ? WINGC : WINGL }) },
      gear: [{ n: 14, mirror: true, x: [456], y: 296, r: 14, w: 8, zs: [58, 74], strut: [453, 459, 282, 296, 66] }, { n: 5, x: [861], y: 299, r: 11, w: 6, zs: [-5, 5], strut: [858, 864, 270, 299, 0] }],
      lights: [[27, 380, 180, 0, RED], [27, 600, 280, 0, RED], [28, 552, 160, 432, GREEN, 9], [28, 552, 160, -432, RED, 9], [28, 58, 206, 0, WHITE, 8]],
      ant: [[[694, 183], [700, 170], [705, 170], [703, 184]], [[326, 183], [331, 174], [335, 174], [333, 184]], [[756, 276], [761, 286], [765, 286], [763, 276]]],
      pitot: [904, 920, 229],
      anch: { 1: [944, 232, 16], 2: [898, 203, 28], 3: [914, 229, 40], 4: [905, 250, 0], 5: [861, 288, 8], 6: [832, 222, 46], 7: [700, 222, 0], 8: [715, 246, 44],
        9: [500, 166, 250], 10: [555, 164, 330], 11: [560, 204, 152], 12: [636, 152, 131], 13: [478, 217, 151], 14: [456, 296, 82], 15: [505, 278, 72], 16: [488, 170, 215],
        17: [500, 165, 345], 18: [528, 167, 260], 19: [254, 222, 46], 20: [208, 222, 0], 21: [176, 214, 0], 22: [190, 140, 0], 23: [99, 140, 0], 24: [130, 63, 60],
        25: [76, 62, 80], 26: [122, 211, 0], 27: [380, 176, 0], 28: [552, 160, 432], 29: [700, 172, 0] },
      ex: { 1: [70, 0, 0], 5: [0, -40, 0], 6: [0, 0, 30], 19: [0, 0, 30], 9: W1, 10: W1, 16: W1, 17: W1, 18: W1, 28: W1, 11: [0, -20, 110], 12: [60, -20, 110], 13: [0, -20, 110],
        14: [0, -45, 40], 15: [0, -25, 30], 22: [-40, 60, 0], 23: [-70, 60, 0], 24: T1, 25: [-70, 40, 60], 29: [0, 25, 0] },
      T: [505, 210, 0], cam: { home: { yaw: -0.62, pitch: 0.36 }, D: 2600, fw: 1080, fh: 600, narrow: { yaw: -1.2, pitch: 0.45, fw: 660, fh: 700 } },
    });
  }

  function jumbo() {
    const LE = (d) => 560 - (d - 14) * 0.65, TE = (d) => 492 - (d - 14) * 0.295, conv = (x) => 899 - (642 - x) * 3.07, k = 3.07, Z = (d) => d * k;
    const MAIN = [856, 742, 560, 410, 236], UP = [800, 560, 330], xs = [], ux = [];
    for (let x = 232; x < 846; x += 11) if (!MAIN.some((d) => Math.abs(x - d) < 16)) xs.push(x);
    for (let x = 300; x < 830; x += 11) if (!UP.some((d) => Math.abs(x - d) < 16)) ux.push(x);
    const W1 = [0, 10, 110], T1 = [-60, 0, 70];
    // the wide-body's engine, moved back or forward by dx and hung with its centre at y
    const eng = (dx, y, z) => { const dy = y - 279, b = (l) => l.map(([x, r]) => [x + dx, r]);
      return { y, z, body: b([[504, 17], [520, 19], [548, 22], [590, 23], [600, 23]]), rev: 548 + dx, noz: b([[486, 6], [504, 9]]), plug: b([[470, 0.5], [486, 4]]), fan: 21,
        spin: b([[594, 6], [602, 0.5]]), pylon: [[598, 254], [574, 244], [518, 246], [536, 256]].map(([x, yy]) => [x + dx, yy + dy]) }; };
    return aircraft({
      p: { radome: 1, deck: 2, pitot: 3, cabin: 7, fus: 13, eng: 16, pylon: 17, rev: 18, noz: 19, fin: 29, rud: 30, apu: 31, ant: 36 },
      fus: [[60, 209.6, 224.5], [70, 203.8, 226.2], [85, 196.7, 228.9], [110, 187.4, 234.1], [150, 177, 243.4], [200, 170.6, 255.6], [260, 170, 269.2], [320, 170, 278.5],
        [345, 170, 280], [840, 170, 280], [870, 172.1, 280], [900, 179.2, 279.2], [920, 188.5, 276], [935, 199.9, 270.8], [945, 211.9, 264.6], [952, 228.5, 253.7], [953.5, 236, 246]],
      hw: 44.4, radome: 934, cut: [62, 934],
      // two rows of windows and doors: the main deck and the upper deck
      win: [{ xs, y0: 216, y1: 224, w: 4.5, n: 7 }, { xs: ux, y0: 182, y1: 190, w: 4.5, n: 6 }],
      doors: MAIN.map((d) => [9, d - 8, d + 8, 210, 238, 'b']).concat(UP.map((d) => [9, d - 8, d + 8, 176, 202, 'b'])),
      ck: [880, 904, 926], dkY: 226,
      decks: [{ n: 7, floor: { x0: 204, x1: 874, y: 242 }, seats: { x0: 238, x1: 800, pitch: 11, h: 15, blocks: [[-11, 11], [17, 37], [-37, -17]], skip: MAIN.map((d) => [d - 12, d + 10]).concat([[804, 850]]) } },
        { n: 6, floor: { x0: 270, x1: 850, y: 206 }, seats: { x0: 302, x1: 826, pitch: 11, h: 15, blocks: [[-8, 8], [14, 30], [-30, -14]], skip: UP.map((d) => [d - 12, d + 10]) } }],
      boxes: [[10, 640, 820, 248, 274, -20, 20, HOLDC], [11, 296, 420, 248, 274, -20, 20, HOLDC], [12, 246, 292, 250, 270, -18, 18, HOLDC],
        ...[0, 1, 2, 3, 4].map((i) => [10, 646 + i * 34, 674 + i * 34, 252, 273, -16, 16, '#E4DCC6']), ...[0, 1, 2].map((i) => [11, 302 + i * 38, 332 + i * 38, 252, 272, -16, 16, '#E4DCC6']),
        ...[0, 1, 2, 3].map((i) => [8, 812 + i * 8, 820 + i * 8, 232 - i * 8, 242, 20, 36, FLOOR]),
        [4, 882, 922, 246, 270, -20, 20, RACK], [33, 168, 188, 232, 241, -5, 5, ORANGE], [31, 62, 90, 214, 222, -5, 5, '#6C7A84'],
        [2, 876, 918, 226, 229, -26, 26, FLOOR], [2, 918, 926, 210, 226, -24, 24, DARK], [2, 894, 908, 212, 226, 5, 21, SEAT], [2, 894, 908, 212, 226, -21, -5, SEAT]],
      bh: { x: 196, n: 32 },
      fair: [{ n: 21, z: 0, peel: true, st: [[420, 262, 276, 30], [440, 262, 288, 52], [480, 262, 293, 62], [620, 262, 293, 62], [656, 262, 288, 52], [672, 262, 276, 30]] }],
      wing: { st: planform([10, 160], LE, TE, conv, k, [44, 491, 262, 220], [16, 5]), br: [16, 20, 22, 44, 56, 104, 108, 140, 156].map(Z), tank: { z0: Z(16), z1: Z(140), n: 26 }, tip: { n: 14, co: WINGC },
        part: (z, u, up, sg) => {
          if (u < 0.12) return span(Z(20), Z(44), z) || span(Z(56), Z(156), z) ? { n: 22, co: SURF } : { n: 14, co: WINGC };
          if (u > 0.76) return span(Z(16), Z(104), z) ? { n: 23, co: SURF } : span(Z(108), Z(156), z) ? { n: 24, co: SURF } : { n: 14, co: up ? WINGC : WINGL };
          if (up && u > 0.6 && span(Z(22), Z(104), z)) return { n: 25, co: SURF2 };
          return { n: 14, co: up ? WINGC : WINGL, tag: up && sg > 0 && u > 0.12 && u < 0.6 && span(Z(16), Z(140), z) ? 1 : 0 };
        } },
      // the fence at the wingtip, up and down
      winglet: { n: 15, z: 491, pts: [[364, 221], [348, 203], [339, 203], [333, 222], [337, 232], [356, 231]] },
      fans: [eng(22, 283, 147), eng(-50, 271, 270)],
      fin: { fin: [[264, 172], [134, 36], [124, 37], [138, 199]], rud: [[124, 37], [98, 36], [108, 202], [138, 199]], hw: 6, co: '#1C3A4F', rco: '#2C5068' },
      stab: { st: [[0, 214, 126, 214, 6], [24, 210, 124, 213, 6], [184, 112, 84, 200, 2]], tip: { n: 27, co: WINGC }, part: (z, u, up) => (u > 0.68 ? { n: 28, co: SURF } : { n: 27, co: up ? WINGC : WINGL }) },
      // a body gear and a wing gear on each side, six wheels each, and the nose gear
      ftf: [[23, Z(36)], [23, Z(64)], [23, Z(92)], [24, Z(126)]],
      gear: [{ n: 20, mirror: true, x: [458, 480, 502], y: 304, r: 10, w: 7, zs: [32, 50], strut: [477, 483, 278, 300, 41], beam: [452, 508, 295, 299] },
        { n: 20, mirror: true, x: [538, 560, 582], y: 304, r: 10, w: 7, zs: [100, 118], strut: [557, 563, 258, 300, 109], beam: [532, 588, 295, 299] },
        { n: 5, x: [873], y: 306, r: 9, w: 6, zs: [-5, 5], strut: [870, 876, 276, 306, 0] }],
      lights: [[34, 520, 165, 0, RED], [34, 700, 283, 0, RED], [35, 352, 221, 494, GREEN, 14], [35, 352, 221, -494, RED, 14], [35, 58, 217, 0, WHITE, 13]],
      ant: [[[632, 171], [640, 154], [646, 154], [642, 171]], [[756, 171], [761, 160], [765, 160], [763, 171]], [[786, 279], [791, 289], [795, 289], [793, 279]]],
      pitot: [920, 936, 242],
      anch: { 1: [950, 240, 14], 2: [900, 204, 32], 3: [930, 242, 40], 4: [902, 258, 0], 5: [873, 296, 10], 6: [690, 192, 0], 7: [650, 228, 0], 8: [828, 222, 28],
        9: [742, 224, 46], 10: [730, 262, 0], 11: [358, 262, 0], 12: [269, 262, 0], 13: [540, 180, 40], 14: [372, 224, 420], 15: [346, 208, 491], 16: [612, 283, 170],
        17: [575, 258, 147], 18: [545, 283, 170], 19: [492, 283, 154], 20: [560, 304, 120], 21: [650, 290, 40], 22: [522, 243, 230], 23: [412, 252, 150], 24: [345, 228, 400],
        25: [440, 241, 200], 26: [439, 234, 300], 27: [160, 208, 100], 28: [110, 204, 110], 29: [200, 110, 0], 30: [112, 110, 0], 31: [70, 218, 0], 32: [196, 220, 0],
        33: [178, 236, 0], 34: [520, 161, 0], 35: [352, 221, 494], 36: [640, 158, 0] },
      ex: { 1: [70, 0, 0], 5: [0, -40, 0], 6: [0, 0, 0], 9: [0, 0, 30], 14: W1, 15: W1, 22: W1, 23: W1, 24: W1, 25: W1, 26: W1, 35: W1,
        16: [40, -40, 110], 18: [0, -40, 110], 19: [-40, -40, 110], 17: [0, -15, 110], 20: [0, -45, 40], 21: [0, -30, 0], 27: T1, 28: [-80, 0, 70], 29: [-40, 70, 0], 30: [-70, 70, 0],
        31: [-60, 0, 0], 36: [0, 25, 0] },
      T: [505, 228, 0], cam: { home: { yaw: -0.62, pitch: 0.36 }, D: 2600, fw: 1150, fh: 640, narrow: { yaw: -1.2, pitch: 0.45, fw: 700, fh: 760 } },
    });
  }

  function regionaljet() {
    const LE = (d) => 560 - (d - 15) * 0.5, TE = (d) => 505 - (d - 15) * 0.22, k = 2.227, conv = (x) => 924 - (700 - x) * k, Z = (d) => d * k;
    const EX = [520, 548], xs = []; for (let x = 412; x < 830; x += 14) if (Math.abs(x - 840) >= 16 && !EX.some((d) => Math.abs(x - d) < 9)) xs.push(x);
    const W1 = [0, 10, 90];
    return aircraft({
      p: { radome: 1, deck: 2, pitot: 3, cabin: 7, fus: 11, eng: 14, pylon: 15, rev: 16, noz: 17, fin: 27, rud: 28, apu: 29, ant: 34 },
      fus: [[66, 219, 230.4], [75, 216.9, 231.6], [90, 214.1, 233.7], [120, 210.4, 238.6], [160, 207.5, 246], [220, 206, 257.4], [280, 206, 267.5], [330, 206, 272],
        [850, 206, 272], [880, 207.7, 272], [905, 213.1, 271.8], [925, 221.7, 270.3], [940, 233.4, 267], [947, 242.9, 261.7], [948.5, 249, 255]],
      hw: 33, radome: 932, cut: [68, 932],
      win: { xs, y0: 224, y1: 233, w: 5 },
      // the forward door, on the left only, and the two overwing exits on each side
      doors: [[6, 831, 849, 214, 250, 'l'], [8, 514, 526, 220, 238, 'b'], [8, 542, 554, 220, 238, 'b']],
      ck: [880, 902, 926], dkY: 247,
      floor: { x0: 232, x1: 900, y: 247 },
      seats: { x0: 412, x1: 826, pitch: 14, h: 20, blocks: [[5, 27], [-27, -5]], skip: [[506, 560]] },
      boxes: [[9, 640, 810, 251, 268, -18, 18, HOLDC], [10, 348, 432, 251, 268, -18, 18, HOLDC], [4, 880, 916, 250, 266, -16, 16, RACK],
        [31, 196, 216, 238, 246, -5, 5, ORANGE], [29, 70, 96, 220, 227, -5, 5, '#6C7A84'],
        [2, 914, 922, 230, 242, -18, 18, DARK], [2, 892, 904, 233, 247, 4, 16, SEAT], [2, 892, 904, 233, 247, -16, -4, SEAT]],
      bh: { x: 226, n: 30 },
      fair: [{ n: 19, z: 0, peel: true, st: [[440, 258, 266, 24], [460, 258, 278, 38], [490, 258, 283, 42], [580, 258, 283, 42], [606, 258, 278, 38], [612, 258, 266, 24]] }],
      wing: { st: planform([12, 137], LE, TE, conv, k, [33, 305, 260, 240], [10, 4]), br: [17, 30, 36, 80, 84, 120, 132].map(Z), tank: { z0: Z(17), z1: Z(120), n: 24 }, tip: { n: 12, co: WINGC },
        part: (z, u, up, sg) => {
          if (u < 0.12) return span(Z(30), Z(132), z) ? { n: 20, co: SURF } : { n: 12, co: WINGC };
          if (u > 0.76) return span(Z(17), Z(80), z) ? { n: 21, co: SURF } : span(Z(84), Z(132), z) ? { n: 22, co: SURF } : { n: 12, co: up ? WINGC : WINGL };
          if (up && u > 0.6 && span(Z(36), Z(80), z)) return { n: 23, co: SURF2 };
          return { n: 12, co: up ? WINGC : WINGL, tag: up && sg > 0 && u > 0.12 && u < 0.6 && span(Z(17), Z(120), z) ? 1 : 0 };
        } },
      winglet: { n: 13, z: 305, pts: [[478, 241], [446, 214], [436, 214], [432, 241]] },
      // the two engines on the sides of the rear fuselage, each on a short stub pylon
      fans: [{ y: 210, z: 56, body: [[258, 6], [268, 12], [290, 16], [340, 17.5], [384, 18], [390, 18]], rev: 340, noz: [[242, 3.5], [258, 6]], plug: [[230, 0.5], [242, 2.5]], fan: 15.5,
        spin: [[386, 5], [393, 0.5]], pbox: [304, 352, 207, 216, 14, 42] }],
      fin: { fin: [[250, 208], [156, 96], [132, 96], [126, 212]], rud: [[132, 96], [118, 96], [98, 214], [126, 212]], hw: 4, co: '#1C3A4F', rco: '#2C5068' },
      // the T-tail on top of the fin
      stab: { st: [[0, 176, 104, 93, 4], [104, 110, 80, 90, 2]], tip: { n: 25, co: WINGC }, part: (z, u, up) => (u > 0.68 ? { n: 26, co: SURF } : { n: 25, co: up ? WINGC : WINGL }) },
      ftf: [[21, Z(44)], [21, Z(72)], [22, Z(106)]],
      gear: [{ n: 18, mirror: true, x: [520], y: 302, r: 13, w: 7, zs: [43, 55], strut: [517, 523, 255, 302, 49] }, { n: 5, x: [881], y: 303, r: 9, w: 6, zs: [-5, 5], strut: [878, 884, 270, 303, 0] }],
      lights: [[32, 560, 201, 0, RED], [32, 700, 275, 0, RED], [33, 476, 240, 308, GREEN, 12], [33, 476, 240, -308, RED, 12], [33, 64, 225, 0, WHITE, 11]],
      ant: [[[620, 207], [626, 192], [631, 192], [628, 207]], [[760, 207], [764, 198], [768, 198], [766, 207]], [[780, 271], [785, 281], [789, 281], [787, 271]]],
      pitot: [916, 932, 251],
      anch: { 1: [946, 252, 12], 2: [900, 224, 26], 3: [926, 251, 32], 4: [898, 258, 0], 5: [881, 294, 8], 6: [840, 232, 34], 7: [700, 236, 0], 8: [534, 229, 34],
        9: [725, 259, 0], 10: [390, 259, 0], 11: [470, 211, 28], 12: [470, 241, 262], 13: [440, 224, 305], 14: [380, 210, 74], 15: [328, 212, 30], 16: [320, 210, 74],
        17: [246, 210, 64], 18: [520, 295, 60], 19: [596, 276, 32], 20: [526, 243, 200], 21: [485, 252, 120], 22: [454, 244, 240], 23: [499, 248, 130], 24: [502, 244, 200],
        25: [150, 90, 60], 26: [92, 90, 70], 27: [186, 150, 0], 28: [112, 150, 0], 29: [80, 224, 0], 30: [226, 240, 0], 31: [206, 242, 0], 32: [560, 198, 0],
        33: [476, 240, 308], 34: [626, 196, 0] },
      ex: { 1: [60, 0, 0], 5: [0, -40, 0], 6: [0, 0, 30], 8: [0, 0, 30], 12: W1, 13: W1, 20: W1, 21: W1, 22: W1, 23: W1, 24: W1, 33: W1,
        14: [0, 0, 70], 16: [0, 0, 70], 17: [-30, 0, 70], 15: [0, 0, 35], 18: [0, -45, 40], 19: [0, -30, 0], 25: [-30, 60, 50], 26: [-50, 60, 50], 27: [-40, 40, 0], 28: [-70, 40, 0],
        29: [-60, 0, 0], 34: [0, 25, 0] },
      T: [505, 230, 0], cam: { home: { yaw: -0.62, pitch: 0.36 }, D: 2600, fw: 1020, fh: 560, narrow: { yaw: -1.2, pitch: 0.45, fw: 640, fh: 680 } },
    });
  }

  function trainer() {
    const W1 = [0, 60, 50], wy = (z) => 118 - 16 * Math.min(1, z / 548);
    return aircraft({
      p: { radome: 3, deck: 9, cabin: 9, fus: 11, eng: 4, prop: 1, spin: 2, fin: 24, rud: 25, ant: 28 },
      fus: [[113, 181.3, 200.2], [150, 175.8, 205], [250, 164.1, 218.8], [350, 151.1, 233.1], [450, 137.5, 247.1], [520, 128.4, 256], [560, 123.7, 260.5], [580, 120, 262.5],
        [600, 114, 264.4], [640, 114, 265.9], [700, 114, 263.7], [736, 114, 261.1], [760, 129.1, 258.9], [780, 145.6, 256.7], [798, 162.5, 254.4], [820, 164.8, 252.5],
        [860, 166.4, 249.3], [900, 167.9, 246.1], [920, 174.1, 236], [930, 181.5, 224.7], [936, 189.5, 213.4]],
      // the engine cowling takes the place of a radome, and peels away with the skin to show the engine
      hw: 57, radome: 798, cut: [118, 937],
      doors: [], decks: [],
      // the cabin door with its window, the rear side window, and the windscreen curved over the top of the nose
      panels: [[10, [[660, 122], [748, 122], [748, 252], [660, 252]], 0.6, '#E4E9EB'], [10, [[664, 128], [716, 128], [744, 164], [744, 172], [664, 172]], 0.9],
        [9, [[590, 130], [652, 128], [652, 172], [600, 172]], 0.9]],
      screen: [8, 753, 791, PI / 2 - 1.05, PI / 2 + 1.05],
      boxes: [[4, 812, 890, 186, 232, -30, 30, '#6C7A84'], ...[0, 1, 2, 3].map((i) => [4, 820 + i * 18, 832 + i * 18, 178, 190, -36, 36, '#8E9CA5']),
        [5, 846, 858, 250, 262, 16, 24, '#6C7A84'], [7, 756, 774, 166, 196, -46, 46, DARK],
        [9, 600, 790, 238, 242, -42, 42, FLOOR], [9, 668, 720, 224, 238, 6, 40, SEAT], [9, 668, 720, 224, 238, -40, -6, SEAT], [9, 664, 676, 176, 224, 6, 40, SEATB], [9, 664, 676, 176, 224, -40, -6, SEATB],
        [3, 934, 937.5, 176, 186, 10, 26, DARK], [3, 934, 937.5, 176, 186, -26, -10, DARK],
        [17, 722, 750, 130, 133, 353, 357, DARK], [17, 721, 724, 118, 131, 354, 356, DARK], [18, 742, 747, 113, 119, 218, 226, DARK]],
      bh: { x: 792, n: 6 },
      // the high, straight wing on the roof: flaps inboard, ailerons outboard, a tank in each wing
      wing: { st: [[0, 744, 596, 118, 20], [296, 744, 596, wy(296), 20], [548, 734, 621, wy(548), 14]], br: [59, 67, 229, 289, 311, 525], tank: { z0: 67, z1: 229, n: 14 }, tip: { n: 12, co: WINGC },
        part: (z, u, up, sg) => {
          if (u > 0.76) return span(59, 289, z) ? { n: 15, co: SURF } : span(311, 525, z) ? { n: 16, co: SURF } : { n: 12, co: up ? WINGC : WINGL };
          return { n: 12, co: up ? WINGC : WINGL, tag: up && sg > 0 && u > 0.12 && u < 0.6 && span(67, 229, z) ? 1 : 0 };
        } },
      // the propeller and spinner on the nose
      props: [{ z: 0, y: 203, x: 944, r: 96, bl: 2, c: 7, r0: 14, spin: [[936, 17], [950, 13], [966, 0.5]] }],
      // the fin with its dorsal fillet; drawn from the foot of the rudder hinge, so the fan of triangles stays inside it
      fin: { fin: [[146, 184], [136, 51], [158, 52], [232, 160], [270, 152], [330, 159], [244, 172]], rud: [[136, 51], [118, 50], [112, 190], [146, 184]], hw: 3, co: '#D8DFE3', rco: '#C9D3DA' },
      stab: { st: [[0, 250, 104, 194, 5], [170, 200, 100, 192, 3]], br: [44, 89], tip: { n: 21, co: WINGC },
        part: (z, u, up, sg) => (u > 0.68 ? (sg < 0 && span(44, 89, z) ? { n: 23, co: SURF2 } : { n: 22, co: SURF }) : { n: 21, co: up ? WINGC : WINGL }) },
      gear: [{ n: 20, mirror: true, x: [630], y: 300, r: 16, w: 12, zs: [148] }, { n: 19, x: [870], y: 302, r: 14, w: 10, zs: [0], strut: [866, 873, 248, 300, 0] }],
      lights: [[26, 140, 47, 0, RED], [27, 736, 104, 551, GREEN, 12], [27, 736, 104, -551, RED, 12], [27, 110, 192, 0, WHITE, 11]],
      ant: [[[520, 129], [530, 108], [535, 108], [530, 129]], [[520, 256], [525, 266], [529, 266], [527, 256]]],
      extra: ({ A, band, F, sec }) => {
        // wheel fairings: a teardrop round each main wheel and the nose wheel, down past the axle, open below for the tyre
        for (const [x, y, z, r, w, n] of [[630, 300, 148, 16, 12, 20], [630, 300, -148, 16, 12, 20], [870, 302, 0, 14, 10, 19]]) {
          const L = r * 3.8, st = [[x - L * 0.6, 0.2], [x - L * 0.35, 0.8], [x, 1], [x + L * 0.25, 0.92], [x + L * 0.42, 0.4]];
          const m = 14, hw = w / 2 + 3, ry = r + 3;
          for (let k = 1; k < st.length; k++) for (let i = 0; i < m; i++) {
            const sp = PI + 0.8, a0 = PI - 0.4 + i / m * sp, a1 = PI - 0.4 + (i + 1) / m * sp;
            const Q = ([xx, f], a) => [xx, y - 2 + ry * f * Math.sin(a), z + hw * f * Math.cos(a)];
            A([Q(st[k - 1], a0), Q(st[k], a0), Q(st[k], a1), Q(st[k - 1], a1)], { n, co: '#E07B2A', ref: [x, y + 10, z], nl: true });
          }
        }
        // a bar between two points, w wide along x and t thick
        const bar = (p0, p1, w, t, o) => {
          const d = [0, p1[1] - p0[1], p1[2] - p0[2]], l = Math.hypot(d[1], d[2]), nv = [0, d[2] / l * t / 2, -d[1] / l * t / 2];
          const c = (p, sx, sn) => [p[0] + sx * w / 2, p[1] + sn * nv[1], p[2] + sn * nv[2]], m = [(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2];
          for (const [a, b] of [[[-1, -1], [1, -1]], [[1, -1], [1, 1]], [[1, 1], [-1, 1]], [[-1, 1], [-1, -1]]])
            A([c(p0, ...a), c(p1, ...a), c(p1, ...b), c(p0, ...b)], Object.assign({ ref: m }, o));
        };
        for (const sg of [1, -1]) {
          const tag = sg > 0 ? 1 : 0;
          // the wing strut, and the spring-steel leg of the main gear
          bar([664, 256, 44 * sg], [694, 125, 262 * sg], 8, 3, { n: 13, co: WINGC });
          bar([651, 262, 40 * sg], [632, 298, 142 * sg], 10, 3, { n: 20, co: LIP });
          // the painted stripe
          const bz = (u) => { const v = 1 - u; return [100 * v * v * v + 900 * v * v * u + 1560 * v * u * u + 940 * u * u * u, 206 * v * v * v + 690 * v * v * u + 750 * v * u * u + 214 * u * u * u]; };
          for (let i = 1; i < 30; i++) {
            const [x0, y0] = bz(i / 30), [x1, y1] = bz((i + 1) / 30);
            // not over the door, and not where the stripe runs off the bottom of the slim tail cone
            if (x0 > 650 && x1 < 760 || x1 > 935 || y0 > sec(F, x0)[1] - 6 || y1 > sec(F, x1)[1] - 6) continue;
            band([[x0, y0 - 3.5], [x1, y1 - 3.5], [x1, y1 + 3.5], [x0, y0 + 3.5]], sg, 0.4, { n: 11, co: '#C4472D', tag });
          }
        }
      },
      anch: { 1: [944, 120, 10], 2: [962, 203, 8], 3: [880, 180, 50], 4: [850, 205, 0], 5: [852, 258, 20], 6: [792, 220, 0], 7: [766, 180, 0], 8: [765, 140, 30],
        9: [630, 190, 0], 10: [704, 200, 58], 11: [420, 190, 35], 12: [690, 100, 440], 13: [680, 190, 160], 14: [685, 98, 150], 15: [614, 114, 180], 16: [622, 108, 420],
        17: [735, 132, 355], 18: [745, 116, 222], 19: [870, 302, 10], 20: [630, 300, 150], 21: [180, 192, 100], 22: [104, 192, 120], 23: [100, 192, -66], 24: [190, 120, 0],
        25: [128, 110, 0], 26: [140, 47, 0], 27: [736, 104, 551], 28: [526, 112, 0] },
      ex: { 1: [60, 0, 0], 2: [90, 0, 0], 3: [50, 0, 0], 8: [0, 40, 0], 10: [0, 0, 40], 12: W1, 14: W1, 15: W1, 16: W1, 17: W1, 18: W1, 27: W1, 13: [0, 20, 60],
        19: [0, -40, 0], 20: [0, -40, 40], 21: [-60, 0, 60], 22: [-80, 0, 60], 23: [-80, 0, 60], 24: [-40, 60, 0], 25: [-70, 60, 0], 26: [-40, 70, 0], 28: [0, 25, 0] },
      T: [540, 190, 0], cam: { home: { yaw: -0.62, pitch: 0.36 }, D: 2600, fw: 1180, fh: 660, narrow: { yaw: -1.2, pitch: 0.45, fw: 720, fh: 780 } },
    });
  }

  // the glider: about 95 units to the metre, so the wing reaches 807 units out on each side (17 m from tip to tip)
  function glider() {
    const W1 = [0, 50, 70], wy = (z) => 195 - 31 * z / 807, BLADE = '#B7C2C8', WATER = '#4F86C6';
    return aircraft({
      p: { radome: 20, deck: 5, cabin: 5, fus: 20, fin: 11, rud: 12, ant: 20 },
      fus: [[148, 218, 233, 6], [200, 215.5, 236, 9.5], [300, 210.5, 242.5, 13], [400, 205.5, 249, 16.5], [480, 200, 254.3, 21], [540, 194.5, 258.2, 26], [580, 190, 260.8, 29.5], [620, 187.5, 264.5, 32],
        [655, 185, 268.5, 33], [690, 177.5, 271.7, 33.5], [742, 171.5, 274.2, 33.5], [780, 173.5, 274.6, 33], [808, 178, 273.6, 32], [842, 187, 270.3, 29], [866, 196, 265.3, 25.5], [880, 202, 261, 22],
        [892, 210, 254.5, 17.5], [899, 217, 249, 12.5], [903, 224.5, 243.5, 7.5]],
      hw: 34, radome: 1000, cut: [150, 906], noDoors: true,
      doors: [], decks: [],
      canopy: { n: 4, pts: [[656, 1.15], [663, 0.82], [680, 0.62], [710, 0.49], [745, 0.43], [785, 0.45], [820, 0.54], [848, 0.7], [863, 0.92], [870, 1.2]] },
      // the instrument panels, one for each pilot, on a stand between the knees
      boxes: [[6, 842, 849, 206, 232, -13, 13, '#2F3B44'], [6, 843, 850, 232, 262, -5, 5, '#48555F'], [6, 762, 767, 203, 221, -12, 12, '#2F3B44']],
      wing: { st: [[0, 652, 558, 195, 9], [480, 645, 566, wy(480), 7], [720, 633, 575, wy(720), 5], [785, 625, 581, wy(785), 4], [807, 612, 587, 164, 2.4]], br: [34, 65, 150, 225, 300, 430, 495, 600],
        tank: { z0: 65, z1: 430, n: 16, co: WATER }, tip: { n: 1, co: WINGC },
        part: (z, u, up, sg) => {
          if (u > 0.76 && span(495, 785, z)) return { n: 3, co: SURF, nl: true };
          return { n: 1, co: up ? '#EEF1F2' : '#DDE3E6', nl: true, tag: up && sg > 0 && u > 0.12 && u < 0.6 && span(65, 430, z) ? 1 : 0 };
        } },
      fin: { fin: [[300, 212], [205, 60], [166, 60], [148, 234]], rud: [[166, 60], [148, 60], [122, 236], [148, 236]], hw: 3.6, co: '#F2F4F3', rco: '#D3DBE0' },
      stab: { st: [[0, 234, 130, 58, 5], [120, 218, 142, 58, 3.6], [153, 206, 150, 58, 2]], br: [4], tip: { n: 13, co: WINGC },
        part: (z, u, up) => (u > 0.68 ? { n: 14, co: SURF, nl: true } : { n: 13, co: up ? '#EEF1F2' : '#DDE3E6', nl: true }) },
      gear: [{ n: 8, x: [690], y: 294, r: 22, w: 14, zs: [0] }, { n: 9, x: [160], y: 304, r: 12, w: 7, zs: [0] }],
      lights: [], ant: [],
      extra: ({ A, box, plate, rod, F, sec, rp }) => {
        const top = (x) => sec(F, x)[0];
        // the small fin under the boom, which carries the tail wheel in a fork
        plate([[250, 236], [172, 292], [150, 292], [140, 230]], 0, 3, { n: 11, co: '#F2F4F3' });
        for (const sg of [1, -1]) {
          rod([160, 288, 4.8 * sg], [160, 304, 4.8 * sg], 1.2, { n: 9, co: LIP }, 5, true);
          // the main wheel's fork, and its doors hanging open on each side
          rod([700, 262, 10 * sg], [690, 294, 10 * sg], 2, { n: 8, co: LIP }, 6, true);
          plate([[662, 271], [722, 273], [718, 287], [668, 285]], 15 * sg, 0.6, { n: 8, co: SKIN2 });
          // airbrakes, raised: a blade out of the top of the wing and one out of the bottom, each with a cap and slots
          for (const [x, h, k] of [[594, 23, 1], [586, 15, -1]]) {
            const z0 = 150, z1 = 300, f = (z) => wy(z) - (k > 0 ? 3.5 : -2), Q = (z, d, dx) => [x + (dx || 0), f(z) - k * d, z * sg], m = 6;
            for (const dx of [-0.6, 0.6]) A([Q(z0, 0, dx), Q(z1, 0, dx), Q(z1, h, dx), Q(z0, h, dx)], { n: 2, co: BLADE, ref: [x, wy(225), 225 * sg] });
            A([Q(z0, h, -3), Q(z1, h, -3), Q(z1, h, 3), Q(z0, h, 3)], { n: 2, co: '#EEF1F2', ref: [x, wy(225), 225 * sg] });
            for (const z of [z0, z1]) A([Q(z, 0, -0.6), Q(z, h, -0.6), Q(z, h, 0.6), Q(z, 0, 0.6)], { n: 2, co: BLADE, ref: [x, wy(225), 225 * sg] });
            for (let i = 0; i < m; i++) { const a = z0 + 8 + i * 24, b = a + 15; for (const dx of [-0.9, 0.9]) A([Q(a, h * 0.42, dx), Q(b, h * 0.42, dx), Q(b, h * 0.68, dx), Q(a, h * 0.68, dx)], { n: 2, co: '#55636D', nl: true, ref: [x, wy(225), 225 * sg] }); }
          }
          // the skid under each wingtip
          const zt = 790 * sg, yt = wy(790) + 1;
          rod([616, yt, zt], [606, yt + 9, zt], 1.6, { n: 10, co: DARK }, 5, true); rod([606, yt + 9, zt], [588, yt + 8, zt], 1.6, { n: 10, co: DARK }, 5, true); rod([588, yt + 8, zt], [584, yt, zt], 1.6, { n: 10, co: DARK }, 5, true);
        }
        // the total energy probe on the front of the fin
        rod([208, 76, 0], [248, 76, 0], 1.2, { n: 15, co: '#6C7A84' }, 6); rod([248, 76, 0], [254, 70, 0], 1.2, { n: 15, co: '#6C7A84' }, 6, true);
        // tow hooks, in the nose and under the belly: a dark housing with a steel hook
        for (const [x, y] of [[884, 258], [650, 267]]) { box(x - 6, x + 6, y, y + 4, -4, 4, { n: 7, co: DARK }); rod([x + 2, y + 3, 0], [x + 1, y + 8, 0], 1.1, { n: 7, co: LIP }, 5, true); rod([x + 1, y + 8, 0], [x + 6, y + 8.5, 0], 1.1, { n: 7, co: LIP }, 5, true); }
        // the canopy opens in two halves: a bow between them
        { const s = sec(F, 768), P = Array.from({ length: 25 }, (_, i) => rp(768, s, 0.44 + i / 24 * (PI - 0.88), 0, 0.99)); for (let i = 1; i < P.length; i++) rod(P[i - 1], P[i], 1.2, { n: 4, co: '#2A3540' }, 4); }
        // the yaw string: a red thread on the canopy in front of the pilot, held by a bit of tape
        { const P = [[842, 0], [835, 0.6], [828, -0.4], [820, 0.5]].map(([x, z]) => [x, top(x) - 1.2, z]); for (let i = 1; i < P.length; i++) rod(P[i - 1], P[i], 0.7, { n: 17, co: RED }, 4, true); box(840, 844, top(842) - 1.1, top(842) + 0.4, -2, 2, { n: 17, co: '#E9ECEE', nl: true }); }
        // the cockpit: a floor, and for each pilot a seat leaning back, a parachute as its cushion, stick and pedals
        const floor = [[668, 264, 14], [700, 266, 16], [780, 267, 16], [840, 263, 14], [872, 256, 9]];
        for (let i = 1; i < floor.length; i++) { const [a, ya, wa] = floor[i - 1], [b, yb, wb] = floor[i]; A([[a, ya, -wa], [b, yb, -wb], [b, yb, wb], [a, ya, wa]], { n: 5, co: '#6B777F', ref: [a, ya + 9, 0], nl: true }); }
        const slab = (pts, w, o) => { plate(pts, 0, w, Object.assign({ nl: true }, o)); };
        for (const x of [676, 776]) {
          slab([[x - 6, 208], [x - 2, 206], [x + 24, 256], [x + 20, 260]], 15, { n: 5, co: '#3C5A70', m: MAT.matte });
          slab([[x + 18, 257], [x + 60, 252], [x + 62, 256], [x + 22, 263]], 15, { n: 5, co: '#3C5A70', m: MAT.matte });
          slab([[x - 13, 196], [x - 8, 194], [x - 2, 206], [x - 6, 208]], 7, { n: 5, co: '#2E4759', m: MAT.matte });
          slab([[x + 1, 211], [x + 7, 210], [x + 27, 249], [x + 22, 252]], 11.5, { n: 19, co: '#7A8B4F', m: MAT.matte });
          for (const z of [-7, 7]) { plate([[x + 1.5, 209], [x + 8, 208.4], [x + 28, 248], [x + 25, 250]], z, 1.4, { n: 19, co: '#C9C2B0', nl: true, m: MAT.matte }); }
          rod([x + 56, 262, 0], [x + 52, 236, 0], 1.1, { n: 5, co: DARK }, 5); rod([x + 52.4, 238, 0], [x + 51, 229, 0], 2, { n: 5, co: DARK }, 6, true);
          // on the left: the blue airbrake lever, the green trim lever; the yellow knob that lets go of the cable
          rod([x + 26, 240, 21], [x + 48, 238, 21], 0.8, { n: 2, co: LIP, host: 5 }, 4); rod([x + 45, 238, 21], [x + 45, 231, 19], 1.8, { n: 2, co: '#2F6FD0', host: 5 }, 6, true);
          rod([x - 10 + 26, 256, 18], [x + 20, 243, 18], 0.9, { n: 18, co: LIP }, 4); rod([x + 19.6, 245, 18], [x + 20.8, 240, 18], 2.1, { n: 18, co: GREEN }, 6, true);
          const kx = x > 700 ? 842 : 762, ky = x > 700 ? 227 : 217.5; rod([kx, ky, 9], [kx - 5, ky + 0.5, 9], 1.7, { n: 7, co: '#F2C14E', host: 5 }, 6, true);
          for (const z of [-7, 7]) { box(x + 78, x + 80, 242, 254, z - 4, z + 4, { n: 5, co: DARK }); rod([x + 80, 252, z], [x + 83, 265, z], 0.8, { n: 5, co: LIP }, 4); }
        }
        // the dials: airspeed, height, the variometer (light), compass and radio
        const dial = (x, y, z, r, co, m) => { A(Array.from({ length: 16 }, (_, i) => { const a = i / 8 * PI; return [x, y - r * Math.sin(a), z + r * Math.cos(a)]; }), { n: 6, co, m, nl: true, ref: [x + 9, y, z] }); };
        for (const [x, y, k] of [[841.8, 206, 1], [761.8, 203, 0.72]]) for (const [dy, z, lit] of [[6.5, -7.5], [6.5, 0, 1], [6.5, 7.5], [15, -7.5], [15, 0], [15, 7.5]]) {
          const Y = y + dy * k, Z = z * (k < 1 ? 0.95 : 1), r = 3.1 * (k < 1 ? 0.9 : 1); dial(x, Y, Z, r, '#E9ECEE', MAT.matte); dial(x - 0.2, Y, Z, r * 0.82, lit ? '#1F6F54' : '#0E1A22', lit ? MAT.light : MAT.matte);
          A([[x - 0.4, Y + 0.4, Z - 0.4], [x - 0.4, Y + 0.4, Z + 0.4], [x - 0.4, Y - r * 0.7, Z + r * 0.35]], { n: 6, co: '#F3F0E8', m: MAT.light, nl: true, ref: [x + 9, Y, Z] });
        }
        // the push rod from the stick through the boom to the elevator, seen when the skin is peeled away
        rod([730, 262, 5], [560, 238, 5], 1.4, { n: 14, co: '#8E9CA5', host: 20 }, 6); rod([560, 238, 5], [172, 226, 0], 1.4, { n: 14, co: '#8E9CA5', host: 20 }, 6);
      },
      anch: { 1: [620, 180, 380], 2: [594, 160, 225], 3: [580, 168, 640], 4: [720, 172, 0], 5: [735, 250, 16], 6: [842, 212, 0], 7: [884, 262, 0], 8: [690, 294, 8], 9: [160, 304, 5],
        10: [602, 174, 790], 11: [215, 150, 0], 12: [146, 150, 0], 13: [205, 54, 90], 14: [148, 57, 90], 15: [246, 76, 0], 16: [620, 186, 120], 17: [830, 181, 0], 18: [696, 243, 18], 19: [690, 228, 0], 20: [420, 206, 0] },
      ex: { 1: W1, 2: [0, 85, 70], 3: [-30, 50, 80], 10: [0, 25, 90], 16: W1, 4: [0, 60, 0], 17: [0, 75, 0], 5: [0, 0, 0], 6: [25, 25, 0], 7: [15, -30, 0], 8: [0, -45, 0], 9: [0, -35, 0],
        11: [-40, 30, 0], 12: [-75, 30, 0], 13: [-40, 65, 20], 14: [-75, 65, 20], 15: [15, 30, 0], 19: [0, 30, 0] },
      T: [500, 212, 0], cam: { home: { yaw: -0.72, pitch: 0.36 }, D: 3400, fw: 1330, fh: 720, narrow: { yaw: -0.52, pitch: 0.42, fw: 1130, fh: 1000 } },
    });
  }

  // the floatplane: about 80 units to the metre, so the wing reaches 584 units out on each side (14.6 m from tip to tip)
  function floatplane() {
    const W1 = [0, 55, 50], FL = [0, -45, 25], ZF = 108, FLOATC = '#ECEAE2', wy = (z) => 101 - 12 * z / 584;
    // a float: stations [x, deck, chine, keel, half-width], ahead of the step and behind it, where the bottom is higher
    const FORE = refine([[560, 249.5, 281, 298, 29], [700, 249, 280, 298, 29], [780, 248.2, 277.5, 297, 28], [825, 248.8, 271, 289, 22], [848, 251.5, 265, 277, 13], [858, 255, 260.5, 267, 6], [862, 257.5, 258.5, 260, 0.6]]);
    const AFT = refine([[262, 258.5, 261, 263, 4], [274, 255.5, 263, 268, 9], [310, 251.8, 267, 278, 16], [440, 250, 273, 284.5, 25], [560, 249.5, 276, 290, 29]]);
    // one half of its section, from the middle of the deck round the shoulder and down the side to the keel
    const half = ([x, d, c, k, w]) => [[0, d], [w * 0.55, d + 0.5], [w * 0.8, d + 1.6], [w * 0.95, d + 3.6], [w, d + Math.min(7, (c - d) * 0.5)], [w, c], [w * 0.5, (c + k) / 2 + (k - c) * 0.1], [0, k]];
    const floatAt = (x) => { const st = x < 560 ? AFT : FORE; let i = 1; while (i < st.length - 1 && st[i][0] < x) i++; const a = st[i - 1], b = st[i], u = (x - a[0]) / (b[0] - a[0]); return a.map((v, j) => lerp(v, b[j], u)); };
    return aircraft({
      p: { radome: 14, deck: 15, cabin: 15, fus: 15, eng: 12, prop: 13, spin: 13, fin: 19, rud: 20, ant: 0 },
      fus: [[194, 146.8, 169.5, 8], [275, 138, 182, 18], [385, 127.5, 199, 33], [496, 117.5, 215, 46], [560, 110.5, 223.5, 51.5], [600, 105.5, 226, 53], [745, 104, 220.5, 53], [765, 106.5, 218.5, 52.5],
        [785, 118.5, 216.5, 51], [806, 132, 214, 48], [820, 135.5, 212.5, 45.5], [850, 136, 210, 41], [880, 138, 205.5, 36], [898, 142.5, 200, 30], [906, 147.5, 194.5, 24.5]],
      hw: 53, radome: 812, cut: [196, 907], aft: 520, open: true,
      doors: [], decks: [],
      panels: [[16, [[704, 116], [757, 116], [757, 212], [704, 212]], 0.6, '#E4E9EB'], [16, [[711, 122], [750, 122], [750, 156], [711, 156]], 0.9],
        [17, [[576, 118], [650, 118], [650, 217], [576, 217]], 0.6, '#E4E9EB'], [17, [[585, 124], [641, 124], [641, 156], [585, 156]], 0.9],
        [15, [[660, 122], [696, 122], [696, 156], [660, 156]], 0.9], [15, [[531, 128], [566, 126], [566, 156], [531, 156]], 0.9]],
      screen: [25, 768, 805, PI / 2 - 1.05, PI / 2 + 1.05],
      boxes: [],
      bh: { x: 814, n: 12 },
      wing: { st: [[0, 736, 560, 101, 15], [556, 736, 560, wy(556), 13], [584, 720, 582, 89, 7]], br: [53, 70, 150, 244, 293, 320, 573], tank: { z0: 70, z1: 244, n: 18 }, tip: { n: 8, co: WINGC },
        part: (z, u, up, sg) => {
          if (u > 0.76) return span(53, 293, z) ? { n: 10, co: SURF, nl: true } : span(320, 573, z) ? { n: 11, co: SURF2, nl: true } : { n: 8, co: up ? WINGC : WINGL, nl: true };
          return { n: 8, co: up ? WINGC : WINGL, nl: true, tag: up && sg > 0 && u > 0.12 && u < 0.6 && span(70, 244, z) ? 1 : 0 };
        } },
      props: [{ z: 0, y: 171, x: 922, r: 102, bl: 3, c: 8, r0: 15, spin: [[908, 16], [930, 11.5], [946, 0.5]] }],
      fin: { fin: [[306, 156], [220, 50], [206, 50], [196, 164]], rud: [[206, 50], [184, 50], [172, 168], [196, 166]], hw: 3.4, co: '#D8DFE3', rco: '#C9D3DA' },
      stab: { st: [[0, 310, 176, 163, 6], [160, 268, 180, 161, 4]], br: [12], tip: { n: 21, co: WINGC },
        part: (z, u, up) => (u > 0.68 && z > 12 ? { n: 22, co: SURF, nl: true } : { n: 21, co: up ? WINGC : WINGL, nl: true }) },
      gear: [],
      lights: [[24, 198, 47.5, 0, RED], [23, 716, 88, 586, GREEN, 8], [23, 716, 88, -586, RED, 8], [23, 170, 160, 0, WHITE, 20]],
      ant: [[[500, 120], [508, 102], [513, 102], [508, 120]]],
      extra: ({ A, band, box, plate, rod, F, sec }) => {
        const bar = (p0, p1, w, t, o) => {
          const d = [0, p1[1] - p0[1], p1[2] - p0[2]], l = Math.hypot(d[1], d[2]), nv = [0, d[2] / l * t / 2, -d[1] / l * t / 2];
          const c = (p, sx, sn) => [p[0] + sx * w / 2, p[1] + sn * nv[1], p[2] + sn * nv[2]], m = p0.map((v, i) => (v + p1[i]) / 2);
          for (const [a, b] of [[[-1, 0], [0.2, 1]], [[0.2, 1], [1, 0]], [[1, 0], [0.2, -1]], [[0.2, -1], [-1, 0]]]) A([c(p0, ...a), c(p1, ...a), c(p1, ...b), c(p0, ...b)], Object.assign({ ref: m }, o));
        };
        for (const sg of [1, -1]) {
          const z0 = ZF * sg, P = (x, [dz, y], sd) => [x, y, z0 + dz * sd];
          // the float's skin; the outer side of the near float peels away and shows the watertight compartments
          for (const [st, k0] of [[FORE, 0], [AFT, 1]]) for (let i = 1; i < st.length; i++) for (const sd of [1, -1]) {
            const a = half(st[i - 1]), b = half(st[i]), xa = st[i - 1][0], xb = st[i][0], c = floatAt((xa + xb) / 2);
            for (let j = 1; j < a.length; j++) {
              const strip = j < 5 ? 1 : j === 5 ? 2 : 3;
              A([P(xa, a[j - 1], sd), P(xb, b[j - 1], sd), P(xb, b[j], sd), P(xa, a[j], sd)], { n: 1, co: strip === 3 ? '#D5D3CA' : FLOATC, ci: IN, nl: true, sm: 9000 + (sg > 0 ? 0 : 100) + k0 * 20 + strip * 2 + (strip > 1 && sd > 0 ? 1 : 0) + (strip > 2 ? 10 : 0), tag: sg > 0 && sd > 0 && strip < 3 ? 1 : 0, ref: [(xa + xb) / 2, (c[1] + c[2]) / 2, z0] });
            }
          }
          { const s = half(AFT[0]), q = s.map((r) => P(262, r, 1)).concat(s.slice(1, -1).reverse().map((r) => P(262, r, -1))); A(q, { n: 1, co: FLOATC, ref: [300, 260, z0] }); }
          // the step: the bottom drops from the aft part to the deeper forward part
          { const a = AFT[AFT.length - 1], b = FORE[0]; for (const sd of [1, -1]) A([[560, a[2], z0 + a[4] * sd], [560, a[3], z0], [560, b[3], z0], [560, b[2], z0 + b[4] * sd]], { n: 2, co: '#8A9399', ref: [600, 280, z0] });
            for (const sd of [1, -1]) A([[560, b[2] + 0.3, z0 + b[4] * sd], [566, b[2] + 0.3, z0 + b[4] * sd], [566, b[3] + 0.3, z0], [560, b[3] + 0.3, z0]], { n: 2, co: '#8A9399', nl: true, ref: [563, 262, z0] }); }
          // bulkheads between the compartments, and a pump-out cup on top of each compartment
          for (const x of [360, 440, 520, 620, 700, 780]) { const s = half(floatAt(x)).map(([dz, y]) => [dz * 0.97, y + (y < 262 ? 0.8 : -0.8)]); A(s.map((r) => P(x, r, 1)).concat(s.slice(1, -1).reverse().map((r) => P(x, r, -1))), { n: 3, co: '#7FA3B8', m: MAT.matte, ref: [x - 9, 266, z0] }); }
          for (const x of [325, 400, 480, 570, 660, 740, 812]) { const d = floatAt(x), z = z0 + d[4] * 0.45 * sg; rod([x, d[1] + 1.5, z], [x, d[1] - 1.6, z], 2.3, { n: 3, co: DARK }, 6, true); }
          // a dark strip to walk on, and the cleats for the ropes
          for (let x = 400; x < 790; x += 10) { const a = floatAt(x), b = floatAt(x + 9.99), w = 7; A([[x, a[1] - 0.35, z0 - w], [x + 10, b[1] - 0.35, z0 - w], [x + 10, b[1] - 0.35, z0 + w], [x, a[1] - 0.35, z0 + w]], { n: 1, co: '#6B747A', m: MAT.matte, nl: true, ref: [x, 270, z0] }); }
          for (const x of [823, 323]) { const y = floatAt(x)[1]; for (const d of [-2.5, 2.5]) rod([x + d, y + 1, z0], [x + d, y - 4, z0], 1, { n: 7, co: LIP }, 5); rod([x - 7, y - 4.4, z0], [x + 7, y - 4.4, z0], 1.3, { n: 7, co: LIP }, 5, true); }
          // the water rudder behind the float, lowered, and the cable that turns it
          plate([[264, 256], [254, 258], [252, 286], [265, 288]], z0, 1.1, { n: 6, co: DARK });
          rod([264, 255, z0], [264, 289, z0], 1.4, { n: 6, co: LIP }, 5, true);
          rod([200, 163, 7 * sg], [262, 256, z0], 0.6, { n: 6, co: '#4A555D' }, 4);
          // the struts between the floats and the fuselage, with plates where they meet the deck
          const fz = 30 * sg, dz = (ZF - 4) * sg;
          for (const [p0, p1] of [[[700, 212, fz], [704, 251, dz]], [[480, 201, fz], [474, 251, dz]], [[697, 212, fz], [482, 251, dz]]]) rod(p0, p1, 3, { n: 5, co: '#B4BEC4' }, 7);
          for (const x of [704, 476]) box(x - 9, x + 9, 247.6, 250, dz - 6, dz + 6, { n: 5, co: LIP });
          // the wing strut, and the step below the pilot's door
          bar([650, 212, 38 * sg], [688, wy(320) + 5, 320 * sg], 11, 5, { n: 9, co: WINGC, nl: true });
          for (const x of [724, 740]) rod([x, 206, 40 * sg], [x, 230, 60 * sg], 1.1, { n: 16, co: LIP }, 5); box(720, 744, 229.5, 231.5, Math.min(56 * sg, 66 * sg), Math.max(56 * sg, 66 * sg), { n: 16, co: DARK });
          // the painted stripe, over the doors as well
          const bz = (u) => { const v = 1 - u; return [160 * v * v * v + 900 * v * v * u + 1560 * v * u * u + 920 * u * u * u, 160 * v * v * v + 516 * v * v * u + 594 * v * u * u + 172 * u * u * u]; };
          for (let i = 4; i < 95; i++) {
            const [x0, y0] = bz(i / 96), [x1, y1] = bz((i + 1) / 96), x = (x0 + x1) / 2; if (x0 < 200 || x1 > 896) continue;
            const n = x > 812 ? 14 : x < 520 ? 0 : x > 704 && x < 757 ? 16 : x > 576 && x < 650 ? 17 : 15;
            band([[x0, y0 - 3], [x1, y1 - 3], [x1, y1 + 3], [x0, y0 + 3]], sg, n === 16 || n === 17 ? 0.5 : 0.4, { n, co: '#C4472D', tag: sg > 0 ? 1 : 0 });
          }
        }
        // the bars between the floats
        for (const x of [474, 704]) rod([x, 256, -ZF + 26], [x, 256, ZF - 26], 4, { n: 4, co: '#B4BEC4' }, 8);
        // the radial engine: nine cylinders with cooling fins in a ring round the crankcase, and the exhaust pipe
        rod([826, 171, 0], [862, 171, 0], 20, { n: 12, co: '#55636D' }, 10, true); rod([862, 171, 0], [902, 171, 0], 11, { n: 12, co: '#7D8A93' }, 10, true);
        for (let i = 0; i < 9; i++) {
          const a = i / 9 * 2 * PI + PI / 2, at = (r, x) => [x, 171 - r * Math.sin(a), r * Math.cos(a)];
          rod(at(9, 882), at(27, 882), 5, { n: 12, co: '#8E9CA5' }, 5, true); for (const r of [14, 17.5, 21, 24.5]) rod(at(r - 0.6, 882), at(r + 0.6, 882), 6.6, { n: 12, co: '#55636D' }, 5, true);
          rod(at(11, 890), at(25, 888), 0.9, { n: 12, co: LIP }, 4);
        }
        rod([846, 200, 14], [854, 221, 20], 4, { n: 12, co: '#6C7A84' }, 7, true);
        // the cabin: a floor, the pilots' seats and two rows behind them, the instrument panel, control wheels and pedals
        const fw = (x) => { const s = sec(F, x), yc = (s[0] + s[1]) / 2, ry = (s[1] - s[0]) / 2; return s[2] * Math.sqrt(Math.max(0, 1 - Math.pow((205 - yc) / ry, 2))) - 1.2; };
        for (let x = 530; x < 800; x += 30) { const b = Math.min(808, x + 30); A([[x, 205, -fw(x)], [b, 205, -fw(b)], [b, 205, fw(b)], [x, 205, fw(x)]], { n: 15, co: FLOOR, ref: [x, 220, 0], nl: true }); }
        const o = (co) => ({ n: 15, co, nl: true, m: MAT.matte });
        for (const x of [716, 648, 590]) for (const sg of [1, -1]) {
          const z = 19 * sg, w = 11;
          box(x + 3, x + 22, 194, 205, z - 7, z + 7, o('#3A4A55'), 'bot');
          plate([[x, 188], [x + 27, 186], [x + 29, 190], [x + 27, 194], [x, 194]], z, w, o('#3F6E8C'));
          plate([[x - 1, 190], [x + 5, 188], [x + 0.5, 158], [x - 4, 156], [x - 7, 158]], z, w, o('#2C5068'));
          plate([[x - 6.6, 155], [x - 2, 155.5], [x - 2.4, 146], [x - 5, 144.5], [x - 7.6, 146]], z, 6, o('#2C5068'));
          if (x > 700) { rod([786, 176, z], [768, 173, z], 1.2, o(DARK), 5); rod([768, 173, z - 7], [768, 173, z + 7], 1.2, o(DARK), 5, true); for (const d of [-7, 7]) rod([768, 173, z + d], [767, 166, z + d], 1.2, o(DARK), 5, true); for (const d of [-5, 5]) box(792, 794, 192, 201, z + d - 3, z + d + 3, o(DARK)); }
        }
        box(784, 790, 150, 180, -36, 36, o('#2F3B44')); box(782, 798, 147, 150, -38, 38, o('#232D35'));
        const dial = (x, y, z, r, co, m) => A(Array.from({ length: 16 }, (_, i) => { const a = i / 8 * PI; return [x, y - r * Math.sin(a), z + r * Math.cos(a)]; }), { n: 15, co, m, nl: true, ref: [x + 9, y, z] });
        for (const sg of [1, -1]) for (const [y, k] of [[157.5, 0], [168.5, 1]]) for (const d of [-10, 0, 10]) { dial(783.8, y, 20 * sg + d, 4.3, '#E9ECEE', MAT.matte); dial(783.5, y, 20 * sg + d, 3.6, k && !d ? '#1F6F54' : '#0E1A22', MAT.matte); A([[783.2, y + 0.5, 20 * sg + d - 0.5], [783.2, y + 0.5, 20 * sg + d + 0.5], [783.2, y - 2.8, 20 * sg + d + 1.4]], { n: 15, co: '#F3F0E8', m: MAT.light, nl: true, ref: [799, y, 20 * sg + d] }); }
        A([[783.6, 153, -5], [783.6, 153, 5], [783.6, 166, 5], [783.6, 166, -5]], { n: 15, co: '#2F6FA0', m: MAT.light, nl: true, ref: [799, 160, 0] });
      },
      anch: { 1: [640, 262, 137], 2: [560, 294, 112], 3: [660, 248, 122], 4: [474, 256, 0], 5: [590, 232, 70], 6: [258, 276, 108], 7: [823, 244, 108], 8: [690, 80, 440], 9: [669, 157, 180], 10: [580, 96, 180],
        11: [580, 88, 445], 12: [882, 171, 0], 13: [922, 100, 8], 14: [850, 160, 44], 15: [678, 180, 52], 16: [730, 185, 52], 17: [612, 185, 53], 18: [680, 86, 150], 19: [240, 110, 0], 20: [190, 105, 0],
        21: [260, 160, 95], 22: [190, 161, 105], 23: [716, 88, 586], 24: [198, 47, 0], 25: [787, 124, 14] },
      ex: { 1: FL, 2: FL, 3: FL, 6: [-30, -45, 25], 7: FL, 4: [0, -35, 0], 5: [0, -20, 10], 8: W1, 10: W1, 11: W1, 18: W1, 23: W1, 9: [0, 25, 40], 12: [35, 0, 0], 13: [85, 0, 0], 14: [35, 0, 0], 16: [0, 0, 35], 17: [0, 0, 35],
        25: [15, 30, 0], 19: [-40, 50, 0], 20: [-75, 50, 0], 24: [-40, 65, 0], 21: [-40, 10, 40], 22: [-65, 10, 40] },
      T: [570, 178, 0], cam: { home: { yaw: -0.62, pitch: 0.3 }, D: 2800, fw: 1120, fh: 640, narrow: { yaw: -0.75, pitch: 0.38, fw: 1000, fh: 900 } },
    });
  }

  // the water bomber: about 32 units to the metre, 28.6 m from tip to tip. Its hull has flat sides, a hard edge (the
  // chine) at 30 degrees below the middle and a V-shaped bottom, with the step at x = 540
  function waterbomber() {
    const W1 = [0, 60, 60], E1 = [0, 60, 110], T1 = [-40, 90, 50], WATER = '#4F86C6', BOT = '#A9B7BF', ZF = 416, ZE = 130, wy = 147;
    const vee = (x) => Math.max(0, Math.min(1, x < 330 ? (x - 230) / 200 : 0.5 + (x - 330) / 200));
    const shape = (s) => (s >= 0 ? Math.pow(Math.max(0, 1 - Math.pow(s, 2.8)), 1 / 2.8) : s > -0.5 ? 1 : (1 + s) * 2);
    const sect = (x, s) => lerp(Math.sqrt(Math.max(0, 1 - s * s)), shape(s), vee(x));
    return aircraft({
      p: { radome: 1, deck: 12, cabin: 1, fus: 1, eng: 14, prop: 15, exh: 14, fin: 18, rud: 19, ant: 22 },
      fus: [[170, 172.5, 181.5, 4], [200, 175.5, 194, 10], [254, 182, 221, 21], [330, 186, 262, 33], [430, 186, 271, 40], [540, 186, 280, 41.5], [540.5, 186, 290, 41.5], [735, 186.5, 290, 41.5],
        [752, 190.5, 290, 40.5], [764, 200, 289.8, 39], [775, 210, 288.5, 36.5], [785, 215.5, 285, 32], [795, 222, 277, 24], [801, 230, 267, 15.5], [804, 239, 256, 8]],
      hw: 41.5, radome: 9999, cut: [172, 803], sect, step: 540, skin2: BOT,
      doors: [], decks: [],
      ck: [714, 746, 774], dkY: 240,
      boxes: [[8, 704, 726, 243, 268, -15, 15, '#8FB58A']],
      fair: [{ n: 13, z: 0, co: SKIN2, st: [[518, 187, 193, 3], [545, 162, 196, 15], [580, 148, 197, 21], [640, 148, 197, 21], [666, 160, 196, 16], [686, 187, 193, 3]] }],
      wing: { st: [[0, 666, 542, wy, 11], [216, 666, 542, wy, 11], [457, 637, 566, wy, 7]], br: [22, 43, 210, 235, 445], tip: { n: 13, co: WINGC },
        part: (z, u, up) => (u > 0.76 && span(43, 210, z) ? { n: 16, co: SURF, nl: true } : u > 0.76 && span(235, 445, z) ? { n: 17, co: SURF2, nl: true } : { n: 13, co: up ? WINGC : WINGL, nl: true }) },
      props: [{ z: ZE, st: [[578, 153, 163, 4], [590, 140, 171, 13], [616, 134, 173, 18], [662, 134, 171, 18], [688, 140, 165, 13.5], [700, 145, 159, 9]], y: 152, x: 709, r: 63, bl: 6, c: 6, r0: 9,
        spin: [[698, 10.5], [712, 8], [724, 0.5]], exh: [[596, 160], [613, 160], [613, 168], [596, 168]] }],
      fin: { fin: [[332, 192], [230, 40], [206, 40], [198, 184]], rud: [[206, 40], [190, 40], [176, 172], [198, 178]], hw: 4, co: '#D8DFE3', rco: '#C9D3DA' },
      stab: { st: [[0, 276, 168, 109, 5.5], [172, 252, 172, 107, 3]], br: [15], tip: { n: 20, co: WINGC },
        part: (z, u, up) => (u > 0.68 ? (z > 15 ? { n: 21, co: SURF, nl: true } : null) : { n: 20, co: up ? WINGC : WINGL, nl: true }) },
      gear: [{ n: 9, x: [740], y: 304, r: 11, w: 6, zs: [-6, 6], strut: [737, 743, 282, 304, 0] }, { n: 10, mirror: true, x: [552], y: 302, r: 14, w: 10, zs: [76] }],
      lights: [[23, 628, wy, 459, GREEN, 13], [23, 628, wy, -459, RED, 13], [23, 169, 177, 0, WHITE, 1], [24, 210, 38, 0, RED, 18], [24, 450, 272.4, 0, RED, 1]],
      ant: [[[456, 187], [461, 172], [466, 172], [464, 187]]],
      extra: ({ A, F, sec, box, plate, rod, band }) => {
        // a point on the hull at s: 1 on top, -0.5 at the chine, -1 at the keel; the hull's own height at x and z on the bottom
        const H = (x, s, sg, out) => { const q = sec(F, x); return [x, (q[0] + q[1]) / 2 - (q[1] - q[0]) / 2 * s, sg * (q[2] * sect(x, s) + (out || 0))]; };
        const M = (co) => ({ co, m: MAT.matte, nl: true });
        // the step: the bottom behind it is higher, so its face looks aft
        for (const sg of [1, -1]) {
          const a = [-0.5, -0.62, -0.75, -0.88, -1], P = (x, s) => H(x, s, sg);
          for (let i = 1; i < a.length; i++) A([P(540, a[i - 1]), P(540, a[i]), P(540.5, a[i]), P(540.5, a[i - 1])], { n: 2, co: '#6C7A84', nl: true, ref: [560, 262, 0] });
          // a dark line where the step cuts across the bottom, just ahead of it
          for (let i = 1; i < a.length; i++) { const d = (p, x) => [x, p[1] + 0.35, p[2]]; A([d(P(541, a[i - 1]), 541), d(P(541, a[i]), 541), d(P(545, a[i]), 545), d(P(545, a[i - 1]), 545)], { n: 2, co: '#6C7A84', nl: true, ref: [543, 240, 0] }); }
        }
        for (const sg of [1, -1]) {
          const tag = sg > 0 ? 1 : 0;
          // the spray rail along the bow's edge, turned down and out
          for (let x = 690; x < 800; x += 5) {
            const p = H(x, -0.5, sg), q = H(x + 5, -0.5, sg), g = (v) => Math.min(1, (v - 690) / 25) * Math.min(1, (806 - v) / 10), o = (v, k) => [v[0], v[1] + 3.4 * k, v[2] + 6.5 * k * sg], po = o(p, g(x)), qo = o(q, g(x + 5)), up = (v, d) => [v[0], v[1] - d, v[2]];
            A([up(p, 2), up(q, 2), qo, po], { n: 3, co: '#DDE3E6', nl: true, tag, ref: [x, 290, sg * 20] });
            A([up(p, -1.5), up(q, -1.5), up(qo, -0.8), up(po, -0.8)], { n: 3, co: '#7D8A93', nl: true, tag, ref: [x, 240, sg * 40] });
            A([po, qo, up(qo, -0.8), up(po, -0.8)], { n: 3, co: '#7D8A93', nl: true, tag, ref: [x, p[1], 0] });
          }
          // the drop doors in the V of the bottom, each on a dark gap
          for (const [x0, x1] of [[566, 622], [628, 684]]) {
            band([[x0 - 1, 267], [x1 + 1, 267], [x1 + 1, 288.4], [x0 - 1, 288.4]], sg, 0.25, Object.assign({ n: 7, tag }, M('#2A3540')));
            band([[x0, 268.2], [x1, 268.2], [x1, 287.6], [x0, 287.6]], sg, 0.6, { n: 7, co: '#C4472D', tag });
            for (const x of [x0 + 10, x1 - 10]) rod(H(x - 3, -0.6, sg, 1), H(x + 3, -0.6, sg, 1), 1.2, { n: 7, co: LIP, tag }, 5, true);
          }
          // a scoop, lowered: a flat duct with its mouth forward
          const z = 13 * sg;
          plate([[520, 268], [525, 298], [535, 298], [537, 268]], z, 4.2, { n: 5, co: '#8E9CA5' });
          A([[535.6, 288, z - 3.2], [535.3, 297, z - 3.2], [535.3, 297, z + 3.2], [535.6, 288, z + 3.2]], Object.assign({ n: 5, ref: [520, 290, z] }, M('#10181E')));
          // the main gear: its well in the side, the leg, a brace, the axle and the door on the leg
          band([[544, 236], [592, 236], [592, 261], [544, 261]], sg, 0.3, Object.assign({ n: 10, tag }, M('#33404A')));
          box(546, 590, 238, 259, Math.min(35.4 * sg, 40.6 * sg), Math.max(35.4 * sg, 40.6 * sg), Object.assign({ n: 10 }, M('#33404A')));
          rod([574, 250, 40 * sg], [552, 300, 68 * sg], 3.2, { n: 10, co: LIP }, 8, true);
          rod([552, 256, 40 * sg], [554, 292, 64 * sg], 1.8, { n: 10, co: '#D3DADE' }, 7, true);
          rod([552, 302, 64 * sg], [552, 302, 80 * sg], 2.4, { n: 10, co: '#D3DADE' }, 7, true);
          // the float under the wingtip: round on top, with a V-shaped bottom and a small step
          const FS = refine([[558, 211, 214, 215, 1], [570, 206, 215, 219, 8], [596, 203.6, 214, 222.5, 11], [634, 204, 213, 221, 10.5], [650, 207, 212, 217, 6], [658, 210.5, 211.5, 213, 0.6]]), fz = ZF * sg;
          const half = ([x, d, c, k, w]) => [[0, d], [w * 0.5, d + (c - d) * 0.1], [w * 0.86, d + (c - d) * 0.42], [w, c], [w * 0.5, (c + k) / 2 + 0.4], [0, k]].map(([dz, y]) => [x, y, dz]);
          for (let i = 1; i < FS.length; i++) for (const sd of [1, -1]) { const a = half(FS[i - 1]), b = half(FS[i]), f = (v) => [v[0], v[1], fz + v[2] * sd]; for (let j = 1; j < a.length; j++) A([f(a[j - 1]), f(b[j - 1]), f(b[j]), f(a[j])], { n: 4, co: j > 3 ? BOT : '#ECEFF0', nl: true, sm: 9000 + (sg > 0 ? 0 : 10) + (j > 3 ? (sd > 0 ? 1 : 2) : 0), ref: [(a[0][0] + b[0][0]) / 2, 212, fz] }); }
          for (const [x0, x1] of [[592, 604], [630, 626]]) for (const d of [-1, 1]) rod([x0, wy + 1, fz + 10 * d], [x1, 207, fz + 4 * d], 1.7, { n: 4, co: '#B4BEC4' }, 6);
          rod([592, 151, fz + 10], [626, 206, fz + 4], 0.5, { n: 4, co: '#4A555D' }, 4); rod([592, 151, fz - 10], [626, 206, fz - 4], 0.5, { n: 4, co: '#4A555D' }, 4);
        }
        // the water tanks, shaped to the hull, with a filler neck and a vent on each, and the walls that keep the hull watertight
        const wall = (x, k, s0) => { const r = []; for (let i = 0; i <= 24; i++) { const s = lerp(s0, -1, i / 24), p = H(x, s, 1); r.push([p[1], p[2] * k]); } return r; };
        for (const [x0, x1] of [[558, 622], [628, 692]]) {
          const c = [(x0 + x1) / 2, 250, 0], sc = [[225, 0], [225, 30], [229, 34], [262, 34], [284.5, 0]], ring = sc.concat(sc.slice(1, -1).reverse().map(([y, z]) => [y, -z]));
          for (let i = 0; i < ring.length; i++) { const a = ring[i], b = ring[(i + 1) % ring.length]; A([[x0, ...a], [x1, ...a], [x1, ...b], [x0, ...b]], { n: 6, co: WATER, ref: c }); }
          for (const x of [x0, x1]) A(ring.map((q) => [x, ...q]), { n: 6, co: WATER, ref: c });
          for (const f of [0.25, 0.5, 0.75]) { const x = lerp(x0, x1, f); box(x - 1, x + 1, 230, 261, 33.8, 35, { n: 6, co: '#3B6CA6', nl: true }); box(x - 1, x + 1, 230, 261, -35, -33.8, { n: 6, co: '#3B6CA6', nl: true }); }
          rod([(x0 + x1) / 2, 226, 0], [(x0 + x1) / 2, 188, 0], 3, { n: 6, co: LIP }, 8);
        }
        // the pipes from the scoops up to the tanks, and the one that brings foam
        for (const sg of [1, -1]) { rod([530, 268, 13 * sg], [534, 244, 13 * sg], 3, { n: 5, co: LIP }, 8, true); rod([534, 244, 13 * sg], [559, 238, 13 * sg], 3, { n: 5, co: LIP }, 8, true); }
        // the nose gear's leg goes up to a beam between the sides of the bow
        rod([740, 286, 0], [740, 262, 0], 3, { n: 9, co: LIP }, 8); rod([740, 262, -36], [740, 262, 36], 2.4, { n: 9, co: LIP }, 8, true);
        rod([705, 256, 0], [691, 256, 0], 1.6, { n: 8, co: LIP }, 6);
        for (const x of [340, 430, 508, 698]) { const w = wall(x, 0.97, 0.985); A(w.map(([y, z]) => [x, y, z]).concat(w.slice(0, -1).reverse().map(([y, z]) => [x, y, -z])), { n: 1, co: '#A7B8C2', m: MAT.matte, nl: true, ref: [x - 9, 230, 0] }); }
        // the bow hatch: a round lid with its hinge and handle, and the mooring ring on the nose
        { const y = (x) => sec(F, x)[0], lid = (r, d) => Array.from({ length: 24 }, (_, i) => { const a = i / 12 * PI, x = 785 + r * Math.cos(a); return [x, y(785) + (x - 785) * 0.6 - d, r * Math.sin(a)]; }), a = lid(6.6, -0.6), b = lid(6.6, 1.5), c = lid(5.6, 1.9), ref = [785, 240, 0];
          for (let i = 0; i < 24; i++) { const j = (i + 1) % 24; A([a[i], a[j], b[j], b[i]], { n: 11, co: '#8B979F', nl: true, ref }); A([b[i], b[j], c[j], c[i]], { n: 11, co: '#8B979F', nl: true, ref }); }
          A(c, { n: 11, co: '#D5DCE0', ref }); rod([782.5, y(785) - 4.4, -2.5], [782.5, y(785) - 4.4, 2.5], 0.6, { n: 11, co: DARK }, 5, true);
          for (let i = 0; i < 12; i++) { const p = (k) => [808.5 + 3.4 * Math.cos(k / 6 * PI), 250 + 3.4 * Math.sin(k / 6 * PI), 0]; rod(p(i), p(i + 1), 0.8, { n: 11, co: LIP }, 5); } }
      },
      anch: { 1: [450, 232, 42], 2: [541, 286, 14], 3: [770, 262, 40], 4: [610, 204, ZF + 6], 5: [530, 296, 18], 6: [625, 244, 36], 7: [650, 280, 22], 8: [715, 256, 16], 9: [740, 304, 10], 10: [552, 300, 84],
        11: [785, 212, 0], 12: [735, 206, 40], 13: [600, 135, 300], 14: [630, 140, ZE + 14], 15: [709, 106, ZE], 16: [552, 143, 150], 17: [560, 142, 340], 18: [240, 110, 5], 19: [190, 80, 3], 20: [240, 104, 100],
        21: [186, 105, 110], 22: [463, 172, 0], 23: [628, wy, 459], 24: [210, 38, 0] },
      ex: { 3: [15, -10, 30], 4: [0, 25, 60], 5: [-20, -40, 0], 7: [0, -35, 14], 9: [0, -40, 0], 10: [0, -35, 45], 11: [25, 35, 0], 13: W1, 16: [-25, 60, 60], 17: [-25, 60, 60], 14: E1, 15: [55, 60, 110],
        18: [-40, 60, 0], 19: [-75, 60, 0], 20: T1, 21: [-70, 90, 50], 22: [0, 25, 0] },
      T: [505, 190, 0], cam: { home: { yaw: -0.62, pitch: 0.3 }, D: 2600, fw: 1080, fh: 640, narrow: { yaw: -0.9, pitch: 0.4, fw: 860, fh: 820 } },
    });
  }

  // rotor blades: nb blades turning about a vertical axis at [x, y, z], out to r, w half a chord wide; they spin at sp
  // radians a second when the rotors run. Each blade has a rounded top (an aerofoil seen end on) and a flat underside,
  // a root grip, a swept tip painted light, and the blades sit on a round hub (o.hub: its part, if it has one).
  const blades = (A, x, y, z, r, nb, w, a0, o, sp) => {
    const turn = [[x, y, z], [0, sp || 2.5, 0]], th0 = Math.max(1.2, w * 0.22), r0 = Math.max(14, r * 0.06);
    for (let i = 0; i < nb; i++) {
      const th = a0 + i * 2 * PI / nb, c = Math.cos(th), s = Math.sin(th);
      const pt = (rr, ww, dy) => [x + c * rr - s * ww, y - (dy || 0), z + s * rr + c * ww];
      // stations along the blade: [radius, half chord, how far the leading edge is swept back at the tip]
      const R = [r0, r0 + (r - r0) * 0.35, r * 0.9, r * 0.97, r];
      const Wd = [w * 0.9, w, w, w * 0.8, w * 0.35], Sw = [0, 0, 0, w * 0.25, w * 0.65];
      for (let k = 1; k < R.length; k++) {
        const co = k >= 3 ? '#E2E6E3' : o.co;
        const le0 = Wd[k - 1] - Sw[k - 1], le1 = Wd[k] - Sw[k], te0 = -Wd[k - 1], te1 = -Wd[k], m0 = (le0 + te0) / 2 + Wd[k - 1] * 0.2, m1 = (le1 + te1) / 2 + Wd[k] * 0.2;
        const q = Object.assign({}, o, { co, ref: [x, y + 10, z], turn, nl: true });
        A([pt(R[k - 1], te0), pt(R[k], te1), pt(R[k], m1, th0), pt(R[k - 1], m0, th0)], q);
        A([pt(R[k - 1], m0, th0), pt(R[k], m1, th0), pt(R[k], le1), pt(R[k - 1], le0)], q);
        A([pt(R[k - 1], le0), pt(R[k], le1), pt(R[k], te1), pt(R[k - 1], te0)], Object.assign({}, q, { ref: [x, y - 10, z] }));
      }
      // the grip that holds the blade's root
      const g = Object.assign({}, o, { co: LIP, ref: [x, y + 10, z], turn, nl: true }), gw = w * 1.15, gh = th0 * 1.8;
      A([pt(r0 * 0.4, -gw), pt(r0 * 1.3, -gw), pt(r0 * 1.3, gw), pt(r0 * 0.4, gw)].map((q2) => [q2[0], q2[1] - gh, q2[2]]), g);
      A([pt(r0 * 0.4, -gw), pt(r0 * 1.3, -gw), pt(r0 * 1.3, gw), pt(r0 * 0.4, gw)], g);
      for (const [a, b] of [[[r0 * 0.4, -gw], [r0 * 1.3, -gw]], [[r0 * 1.3, -gw], [r0 * 1.3, gw]], [[r0 * 1.3, gw], [r0 * 0.4, gw]]])
        A([pt(a[0], a[1]), pt(b[0], b[1]), pt(b[0], b[1], gh), pt(a[0], a[1], gh)], g);
    }
    // the hub: a short round drum with a dome on top, turning with the blades
    if (o.hub) {
      const m = 16, hr = r0 * 0.75, hh = th0 * 3, ring = (yy, rr) => Array.from({ length: m }, (_, i) => [x + rr * Math.cos(i / m * 2 * PI), yy, z + rr * Math.sin(i / m * 2 * PI)]);
      const h = { n: o.hub, co: '#8E9CA5', ref: [x, y + 20, z], turn, nl: true }, b0 = ring(y + hh * 0.4, hr), b1 = ring(y - hh, hr), d1 = ring(y - hh * 1.6, hr * 0.55);
      for (let i = 0; i < m; i++) { const j = (i + 1) % m; A([b0[i], b0[j], b1[j], b1[i]], h); A([b1[i], b1[j], d1[j], d1[i]], h); }
      A(d1, h); A(b0, h);
    }
  };
  // a flat panel just under the belly from x0 to x1, for a ramp or a ramp door, half as wide as the fuselage there
  const belly = (A, F, sec, x0, x1, o) => {
    const P = (x, sg) => { const s = sec(F, x); return [x, s[1] + 0.5, sg * s[2] * 0.55]; };
    A([P(x0, 1), P(x1, 1), P(x1, -1), P(x0, -1)], Object.assign({ ref: [(x0 + x1) / 2, sec(F, x0)[0], 0] }, o));
  };

  function helicopter() {
    return aircraft({
      p: { radome: 8, cabin: 11, fus: 11, pitot: 24, fin: 18, ant: 25 },
      fus: [[552, 164.1, 234.7], [560, 158.3, 250.2], [580, 151.5, 266.5], [600, 150, 271.6], [640, 150, 271.8], [700, 150, 271.3], [760, 150, 270.8], [800, 151.3, 270.5],
        [830, 152.9, 270.2], [860, 160.4, 270], [880, 171.1, 265.4], [895, 185.9, 254.1], [903, 200.6, 241], [905, 214, 228]],
      hw: 48, radome: 999, cut: [556, 904],
      // the engine cowling on the roof (its near half peels away to show the engines), and the tail boom
      fair: [{ n: 5, z: 0, peel: true, co: '#DDE3E6', st: [[588, 146, 152, 22], [598, 128, 152, 30], [620, 120, 152, 32], [740, 118, 152, 32], [762, 122, 152, 30], [772, 146, 152, 22]] },
        { n: 14, z: 0, co: '#F7F5EF', st: [[190, 197, 209, 6], [300, 190, 212, 10], [440, 178, 222, 16], [560, 166, 232, 24]] }],
      doors: [],
      // the windscreen and the windows, the sliding door
      panels: [[9, [[839, 163], [857, 169], [858, 206], [839, 206]], 0.9], [8, [[796, 158], [832, 160], [832, 204], [796, 204]], 0.9],
        [12, [[660, 156], [760, 156], [760, 262], [660, 262]], 0.6, '#E4E9EB'], [12, [[676, 168], [744, 168], [744, 206], [676, 206]], 0.9], [11, [[604, 168], [648, 168], [648, 206], [604, 206]], 0.9]],
      screen: [[9, 863, 899, PI / 2 - 1.05, PI / 2 - 0.045], [9, 863, 899, PI / 2 + 0.045, PI / 2 + 1.05]],
      decks: [{ n: 11, floor: { x0: 570, x1: 870, y: 256 }, seats: { x0: 600, x1: 760, pitch: 40, h: 34, blocks: [[5, 30], [-30, -5]] } }],
      boxes: [[5, 594, 634, 126, 148, 6, 26, '#6C7A84'], [5, 594, 634, 126, 148, -26, -6, '#6C7A84'], [4, 636, 700, 122, 150, -20, 20, '#8E9CA5'],
        [6, 752, 764, 126, 146, 8, 26, DARK], [6, 752, 764, 126, 146, -26, -8, DARK], [7, 572, 590, 130, 142, 14, 30, DARK], [7, 572, 590, 130, 142, -30, -14, DARK],
        [3, 650, 672, 106, 114, -11, 11, '#8E9CA5'], [2, 657, 665, 98, 122, -4, 4, '#B9C3C8'], [2, 644, 678, 92, 102, -17, 17, DARK],
        [13, 600, 760, 258, 268, -18, 18, TANK], [17, 194, 208, 144, 158, -5, 8, '#8E9CA5'], [16, 195, 205, 145, 155, 8, 14, '#B9C3C8'],
        [8, 806, 828, 236, 256, 6, 30, SEAT], [8, 806, 828, 236, 256, -30, -6, SEAT], [8, 800, 806, 206, 256, 6, 30, SEATB], [8, 800, 806, 206, 256, -30, -6, SEATB],
        [8, 846, 856, 212, 232, -32, 32, DARK], [21, 696, 706, 270, 280, -5, 5, '#8E9CA5'],
        [22, 740, 756, 136, 146, 44, 92, '#8E9CA5'], [22, 686, 700, 136, 150, 40, 52, '#B9C3C8'], [22, 747, 753, 166, 172, 86, 92, DARK]],
      fin: { fin: [[262, 194], [206, 118], [184, 118], [192, 212]], hw: 3, co: '#1C3A4F' },
      stab: { st: [[0, 330, 282, 196, 3], [94, 318, 280, 196, 2]], tip: { n: 19, co: WINGC }, part: (z, u, up) => ({ n: 19, co: up ? WINGC : WINGL }) },
      gear: [],
      lights: [[26, 480, 172, 0, RED], [26, 640, 275, 0, RED], [26, 290, 196, 97, GREEN, 19], [26, 290, 196, -97, RED, 19], [26, 860, 272, 0, WHITE]],
      ant: [[[416, 181], [424, 164], [429, 164], [428, 180]], [[600, 271], [605, 282], [609, 282], [607, 271]]],
      pitot: [900, 924, 222],
      extra: ({ A, plate, rod }) => {
        // the main rotor: four blades on the hub; the tail rotor: two blades on the left side of the fin
        blades(A, 661, 95, 0, 320, 4, 7, PI / 4, { n: 1, co: DARK, hub: 2 });
        for (const th of [PI / 2, -PI / 2]) {
          const c = Math.cos(th), s = Math.sin(th), pt = (rr, ww) => [200 + c * rr - s * ww, 150 - s * rr - c * ww, 12];
          A([pt(5, -3), pt(46, -2.4), pt(46, 2.4), pt(5, 3)], { n: 16, co: '#8E9CA5', ref: [200, 150, 0], turn: [[200, 150, 12], [0, 0, 9]] });
        }
        // the tail rotor drive shaft along the top of the boom
        const sh = [[592, 158, 0], [300, 184, 0], [232, 188, 0], [206, 152, 0]];
        for (let i = 1; i < sh.length; i++) rod(sh[i - 1], sh[i], 2, { n: 15, co: '#B9C3C8' }, 6);
        // the cyclic and collective in the cockpit
        for (const z of [18, -18]) rod([838, 256, z], [834, 228, z], 1.5, { n: 10, co: DARK }, 6);
        for (const z of [34, -6]) rod([800, 254, z], [824, 240, z], 1.5, { n: 10, co: DARK }, 6);
        // the skids on their curved cross tubes
        for (const sg of [1, -1]) {
          const sk = [[560, 304], [870, 304], [886, 300], [896, 290]];
          for (let i = 1; i < sk.length; i++) rod([...sk[i - 1], 80 * sg], [...sk[i], 80 * sg], 3.5, { n: 20, co: '#B9C3C8' });
          for (const [x0, x1] of [[640, 630], [830, 842]]) { rod([x0, 266, 30 * sg], [(x0 + x1) / 2, 290, 62 * sg], 3, { n: 20, co: '#B9C3C8' }); rod([(x0 + x1) / 2, 290, 62 * sg], [x1, 304, 80 * sg], 3, { n: 20, co: '#B9C3C8' }); }
        }
        // the wire strike cutters above and below the nose
        plate([[846, 156], [856, 138], [860, 140], [852, 158]], 0, 1.2, { n: 23, co: '#8E9CA5' });
        plate([[886, 260], [896, 280], [900, 278], [892, 258]], 0, 1.2, { n: 23, co: '#8E9CA5' });
      },
      anch: { 1: [500, 95, 220], 2: [661, 96, 18], 3: [672, 110, 12], 4: [668, 135, 0], 5: [614, 136, 28], 6: [764, 136, 22], 7: [580, 136, 30], 8: [820, 200, 32],
        9: [880, 190, 30], 10: [830, 240, 20], 11: [620, 220, 0], 12: [710, 220, 50], 13: [680, 262, 0], 14: [430, 200, 14], 15: [380, 181, 0], 16: [200, 118, 14],
        17: [200, 150, 8], 18: [226, 170, 0], 19: [300, 196, 70], 20: [740, 304, 80], 21: [701, 282, 0], 22: [750, 141, 70], 23: [856, 144, 0], 24: [915, 222, 30],
        25: [424, 166, 0], 26: [480, 168, 0] },
      ex: { 1: [0, 80, 0], 2: [0, 60, 0], 3: [0, 45, 0], 4: [0, 25, 0], 5: [0, 30, 40], 6: [20, 30, 30], 7: [-20, 30, 40], 9: [40, 0, 0], 12: [0, 0, 40], 14: [-60, 0, 0],
        15: [-60, 20, 0], 16: [-120, 0, 30], 17: [-120, 0, 0], 18: [-120, 30, 0], 19: [-90, 0, 40], 20: [0, -40, 40], 21: [0, -30, 0], 22: [0, 20, 40], 23: [30, 0, 0], 25: [-60, 20, 0] },
      T: [560, 195, 0], cam: { home: { yaw: -0.62, pitch: 0.36 }, D: 2600, fw: 860, fh: 520, narrow: { yaw: -1.2, pitch: 0.45, fw: 600, fh: 640 } },
    });
  }

  function airlifter() {
    const W1 = [0, 60, 60], nac = (z, dy) => ({ z, y: 195 + dy, x: 728, r: 51, bl: 6, c: 6, r0: 10, spin: [[718, 13], [732, 9], [744, 0.5]],
      st: [[606, 196, 212, 8], [620, 180, 216, 15], [680, 176, 217, 17], [712, 182, 212, 14], [720, 194, 206, 8]].map(([x, t, b, w]) => [x, t + dy, b + dy, w]),
      exh: [[618, 204 + dy], [634, 204 + dy], [634, 210 + dy], [618, 210 + dy]] });
    return aircraft({
      p: { radome: 1, deck: 2, pitot: 25, cabin: 5, fus: 29, eng: 12, prop: 13, exh: 12, fin: 20, rud: 21, apu: 24, ant: 28 },
      fus: [[106, 151.7, 157.1], [112, 146, 158.9], [130, 148.6, 164.4], [150, 151.8, 170.6], [200, 159.4, 195.1], [260, 167.4, 224.6], [320, 173.4, 254.1], [380, 176, 283.6],
        [390, 176, 288], [790, 176, 288], [820, 178.4, 288], [840, 181.7, 285.9], [860, 191.2, 277.1], [872, 203.2, 265.6], [879, 217.8, 252], [880.5, 230, 240]],
      hw: 53, radome: 868, cut: [112, 868],
      doors: [[4, 790, 812, 214, 270, 'l'], [10, 410, 432, 202, 270, 'b']],
      ck: [826, 852, 872], dkY: 240,
      // the lower "eyebrow" windows under the flight deck windscreen
      panels: [[2, [[844, 234], [858, 232], [860, 246], [846, 248]], 0.9]],
      decks: [{ n: 6, floor: { x0: 396, x1: 800, y: 276 } }],
      boxes: [...[0, 1, 2, 3, 4, 5, 6, 7, 8, 9].flatMap((i) => [[6, 442 + i * 34, 450 + i * 34, 272, 276, 24, 32, '#8E9CA5'], [6, 442 + i * 34, 450 + i * 34, 272, 276, -32, -24, '#8E9CA5']]),
        // fold-down seats along the walls of the hold, and a plain box truck tied down on the deck
        [5, 440, 780, 244, 250, 38, 46, '#B5523B'], [5, 440, 780, 244, 250, -46, -38, '#B5523B'], [5, 440, 780, 216, 244, 46, 49, '#B5523B'], [5, 440, 780, 216, 244, -49, -46, '#B5523B'],
        [7, 560, 672, 214, 258, -22, 22, '#7A8B6F'], [7, 676, 708, 238, 258, -20, 20, '#7A8B6F'], [7, 700, 708.5, 240, 248, -16, 16, GLASS],
        [24, 636, 654, 266, 280, 56, 70, '#6C7A84'], [24, 662, 666, 278, 286, 62, 70, DARK],
        [2, 852, 860, 214, 232, -30, 30, DARK], [2, 830, 844, 222, 240, 6, 26, SEAT], [2, 830, 844, 222, 240, -26, -6, SEAT]],
      // the sponsons that hold the main gear (the left one peels away to show the APU), and the wing's roof fairing
      fair: [...[1, -1].map((sg) => ({ n: 18, z: 66 * sg, peel: sg > 0, st: [[470, 272, 296, 14], [490, 260, 298, 24], [520, 258, 298, 28], [622, 258, 298, 28], [654, 262, 296, 22], [662, 278, 292, 10]] })),
        { n: 11, z: 0, co: WINGC, st: [[500, 176, 178, 10], [540, 166, 178, 30], [600, 160, 178, 40], [660, 160, 178, 38], [700, 176, 178, 10]] }],
      wing: { st: [[0, 672, 540, 168, 12], [500, 650, 572, 151, 6]], br: [51, 61, 321, 338, 372, 480], tank: { z0: 51, z1: 372, n: 14 }, tip: { n: 11, co: WINGC },
        part: (z, u, up, sg) => {
          if (u > 0.76) return span(61, 321, z) ? { n: 15, co: SURF } : span(338, 480, z) ? { n: 16, co: SURF } : { n: 11, co: up ? WINGC : WINGL };
          return { n: 11, co: up ? WINGC : WINGL, tag: up && sg > 0 && u > 0.12 && u < 0.6 && span(51, 372, z) ? 1 : 0 };
        } },
      // four turboprops in nacelles under the high wing
      props: [nac(125, -4), nac(263, -9)],
      fin: { fin: [[146, 152], [164, 40], [200, 40], [313, 150], [340, 163], [380, 176], [316, 178]], rud: [[164, 40], [144, 40], [124, 150], [146, 152]], hw: 4, co: '#AEB8BE', rco: '#9AA6AD' },
      stab: { st: [[0, 214, 128, 42, 5], [200, 132, 104, 39, 2]], tip: { n: 22, co: WINGC }, part: (z, u, up) => (u > 0.68 ? { n: 23, co: SURF } : { n: 22, co: up ? WINGC : WINGL }) },
      gear: [{ n: 17, mirror: true, x: [524, 590], y: 300, r: 16, w: 8, zs: [61, 73] }, { n: 19, x: [836], y: 303, r: 13, w: 7, zs: [-6, 6], strut: [833, 839, 284, 303, 0] }],
      lights: [[26, 500, 172, 0, RED], [26, 700, 291, 0, RED], [27, 649, 151, 501, GREEN, 11], [27, 649, 151, -501, RED, 11], [27, 106, 152, 0, WHITE, 29]],
      ant: [[[438, 177], [444, 163], [449, 163], [447, 177]], [[756, 288], [761, 297], [765, 297], [763, 288]]],
      pitot: [848, 870, 222],
      extra: ({ A, F, sec, rod, wheel, box }) => {
        // the rear ramp and the upper ramp door under the upswept tail
        belly(A, F, sec, 292, 390, { n: 8, co: '#DDE3E6' });
        belly(A, F, sec, 194, 290, { n: 9, co: '#E4E9EB' });
        // the refuelling probe over the flight deck, on the left
        const pr = [[796, 177, 30], [840, 169, 30], [880, 166.5, 30], [918, 166, 30]];
        for (let i = 1; i < pr.length; i++) rod(pr[i - 1], pr[i], 2.4, { n: 3, co: '#8E9CA5' });
        box(916, 921, 163, 169, 27, 33, { n: 3, co: DARK });
        for (const x of [584, 650, 694]) for (const z of [20, -20]) wheel(x, 266, z, 8, 5, { n: 7, co: DARK });
      },
      anch: { 1: [878, 236, 12], 2: [840, 196, 34], 3: [912, 166, 30], 4: [801, 240, 54], 5: [600, 230, 0], 6: [650, 276, 0], 7: [616, 236, 0], 8: [340, 264, 0],
        9: [240, 214, 0], 10: [421, 236, 54], 11: [610, 156, 300], 12: [690, 196, 140], 13: [728, 150, 125], 14: [624, 152, 200], 15: [570, 162, 200], 16: [580, 154, 420],
        17: [524, 300, 80], 18: [566, 278, 94], 19: [836, 296, 8], 20: [250, 110, 0], 21: [150, 100, 0], 22: [190, 42, 100], 23: [112, 40, 150], 24: [646, 274, 70],
        25: [860, 222, 48], 26: [500, 170, 0], 27: [649, 151, 501], 28: [444, 166, 0], 29: [600, 182, 40] },
      ex: { 1: [60, 0, 0], 3: [60, 20, 0], 4: [0, 0, 30], 8: [-60, -30, 0], 9: [-60, 30, 0], 10: [0, 0, 30], 11: W1, 14: W1, 15: W1, 16: W1, 27: W1, 12: [0, 60, 110], 13: [60, 60, 110],
        17: [0, -40, 40], 18: [0, -20, 40], 19: [0, -40, 0], 20: [-40, 60, 0], 21: [-70, 60, 0], 22: [-40, 90, 50], 23: [-60, 90, 50], 24: [0, -20, 40], 28: [0, 25, 0] },
      T: [500, 200, 0], cam: { home: { yaw: -0.62, pitch: 0.36 }, D: 2600, fw: 1100, fh: 620, narrow: { yaw: -1.2, pitch: 0.45, fw: 700, fh: 760 } },
    });
  }

  function tiltrotor() {
    return aircraft({
      p: { radome: 24, deck: 8, cabin: 10, fus: 24, fin: 18, rud: 19, ant: 23 },
      fus: [[272, 203.8, 223.2], [280, 203, 225.8], [300, 201, 232.6], [330, 198, 244.9], [380, 196.9, 265.6], [440, 196, 290], [700, 196, 290], [790, 199.9, 290],
        [810, 205.6, 289.8], [830, 211.6, 288], [845, 217.7, 284.6], [858, 228.2, 279.1], [866, 241.6, 272.2], [868, 256, 262]],
      hw: 44, radome: 999, cut: [276, 866],
      win: { xs: [500, 560, 700], y0: 212, y1: 222, w: 10, n: 10 },
      doors: [[11, 752, 782, 212, 270, 'l']],
      ck: [800, 826, 852], dkY: 250,
      decks: [{ n: 10, floor: { x0: 330, x1: 800, y: 250 } }],
      // seats along the cabin walls, the cockpit, and the fuel in the sponsons
      boxes: [...[0, 1, 2, 3, 4, 5, 6, 7].flatMap((i) => [1, -1].flatMap((sg) => [[10, 470 + i * 34, 480 + i * 34, 236, 250, Math.min(22 * sg, 31 * sg), Math.max(22 * sg, 31 * sg), '#B5523B'],
          [10, 470 + i * 34, 480 + i * 34, 218, 236, Math.min(31 * sg, 34 * sg), Math.max(31 * sg, 34 * sg), '#B5523B']])),
        [8, 806, 824, 234, 250, 6, 30, SEAT], [8, 806, 824, 234, 250, -30, -6, SEAT], [8, 800, 806, 212, 250, 6, 30, SEATB], [8, 800, 806, 212, 250, -30, -6, SEATB],
        [8, 836, 844, 228, 244, -30, 30, DARK], [16, 520, 690, 258, 286, 46, 66, TANK], [16, 520, 690, 258, 286, -66, -46, TANK]],
      fair: [1, -1].map((sg) => ({ n: 13, z: 56 * sg, peel: sg > 0, st: [[500, 262, 292, 8], [512, 252, 292, 14], [540, 249, 292, 16], [680, 249, 292, 16], [706, 256, 292, 14], [712, 270, 292, 8]] })),
      wing: { st: [[0, 660, 524, 192, 6], [216, 660, 524, 192, 6]], br: [49, 60, 131, 136, 212], tank: { z0: 60, z1: 212, n: 16 }, tip: { n: 6, co: WINGC },
        part: (z, u, up, sg) => {
          if (u > 0.76) return span(49, 131, z) || span(136, 216, z) ? { n: 7, co: SURF } : { n: 6, co: up ? WINGC : WINGL };
          return { n: 6, co: up ? WINGC : WINGL, tag: up && sg > 0 && u > 0.12 && u < 0.6 && span(60, 212, z) ? 1 : 0 };
        } },
      // the H-tail: a fin and rudder at each tip of the stabiliser
      fin: { z: 70, fin: [[326, 200], [312, 126], [292, 127], [294, 240], [300, 240]], rud: [[292, 127], [282, 126], [284, 240], [294, 240]], hw: 3.5, co: '#AEB8BE', rco: '#9AA6AD' },
      stab: { st: [[0, 356, 264, 196, 4], [74, 356, 264, 196, 4]], tip: { n: 17, co: WINGC }, part: (z, u, up) => (u > 0.68 ? { n: 20, co: SURF } : { n: 17, co: up ? WINGC : WINGL }) },
      gear: [{ n: 14, mirror: true, x: [600], y: 303, r: 13, w: 8, zs: [60], strut: [597, 603, 288, 303, 60] }, { n: 15, x: [820], y: 305, r: 11, w: 5, zs: [-6, 6], strut: [817, 823, 288, 305, 0] }],
      lights: [[21, 585, 186, 255, GREEN, 3], [21, 585, 186, -255, RED, 3], [22, 470, 193, 0, RED], [22, 760, 293, 0, RED]],
      ant: [[[396, 197], [402, 186], [407, 186], [406, 197]]],
      extra: ({ A, F, sec, rod, box }) => {
        // the nacelles at the wingtips, tilted up as for a hover, each with its engine, exhaust, hub and three-blade proprotor
        for (const sg of [1, -1]) {
          const z = 238 * sg;
          rod([602, 196, z], [602, 98, z], 23, { n: 3, co: NAC }, 14, true);
          rod([602, 129, z], [602, 127, z], 23.6, { n: 3, co: LIP }, 14);
          box(586, 618, 118, 178, z - 14, z + 14, { n: 4, co: '#6C7A84' });
          box(622, 630, 172, 190, z - 6, z + 6, { n: 25, co: DARK });
          box(588, 616, 86, 99, z - 14, z + 14, { n: 2, co: DARK });
          box(590, 614, 78, 86, z - 11, z + 11, { n: 2, co: '#E2E6E3' });
          blades(A, 602, 81, z, 197, 3, 8, 0.4 * sg, { n: 1, co: DARK }, 3 * sg);
        }
        // the cross-shaft through the wing, which links the two proprotors if one engine stops
        rod([592, 194, -238], [592, 194, 238], 2.5, { n: 5, co: '#B9C3C8' }, 6);
        rod([846, 236, -30], [930, 228, -30], 2.2, { n: 9, co: '#8E9CA5' }, 8, true);
        belly(A, F, sec, 304, 440, { n: 12, co: '#DDE3E6' });
      },
      anch: { 1: [470, 82, 238], 2: [604, 90, 238], 3: [580, 140, 262], 4: [602, 150, 238], 5: [592, 194, 120], 6: [650, 190, 150], 7: [530, 194, 100], 8: [810, 220, 34],
        9: [920, 229, -30], 10: [600, 236, 0], 11: [767, 240, 46], 12: [372, 262, 0], 13: [600, 262, 72], 14: [600, 303, 72], 15: [820, 296, 8], 16: [600, 270, 66],
        17: [310, 194, 40], 18: [312, 160, 72], 19: [288, 140, 72], 20: [270, 196, 50], 21: [585, 186, 256], 22: [470, 191, 0], 23: [402, 188, 0], 24: [500, 200, 40],
        25: [626, 181, 244] },
      ex: { 1: [0, 80, 60], 2: [0, 60, 60], 3: [0, 20, 60], 4: [0, 20, 25], 25: [0, 20, 60], 5: [0, 40, 0], 6: [0, 30, 0], 7: [-20, 30, 0], 16: [0, -20, 40], 13: [0, -20, 40],
        14: [0, -40, 40], 15: [0, -40, 0], 17: [-60, 0, 30], 20: [-80, 0, 30], 18: [-60, 20, 40], 19: [-70, 20, 40], 9: [60, 0, 0], 11: [0, 0, 30], 12: [-40, -30, 0], 23: [0, 25, 0] },
      T: [570, 185, 0], cam: { home: { yaw: -0.62, pitch: 0.36 }, D: 2600, fw: 1000, fh: 620, narrow: { yaw: -1.2, pitch: 0.45, fw: 680, fh: 760 } },
    });
  }

  // ---------------- structure pages. A slice of the aircraft drawn in the units of its drawing (tools/drawings/<id>.py):
  // drawing x across, drawing y down, z towards whoever looks at the drawing. Plain world axes: [x - cx, cy - y, z].
  function kit(cx, cy, ex) {
    const exOf = (o, c) => { const e = ex[o.host || o.n]; return !e ? [0, 0, 0] : typeof e === 'function' ? e(c) : e; };
    const { polys, add, smooth } = builder(exOf);
    const W = (p) => [p[0] - cx, cy - p[1], p[2]];
    const A = (pts, o) => add(pts.map(W), Object.assign({}, o, { ref: o.ref ? W(o.ref) : null }));
    // a polygon of the drawing pushed out from z0 to z1
    function prism(pts, z0, z1, o, skip) {
      const c = [pts.reduce((s, p) => s + p[0], 0) / pts.length, pts.reduce((s, p) => s + p[1], 0) / pts.length, (z0 + z1) / 2];
      if (!(skip || '').includes('f')) A(pts.map(([x, y]) => [x, y, z1]), Object.assign({ ref: c }, o));
      if (!(skip || '').includes('b')) A(pts.map(([x, y]) => [x, y, z0]), Object.assign({ ref: c }, o));
      if (!(skip || '').includes('s')) for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; A([[p[0], p[1], z0], [q[0], q[1], z0], [q[0], q[1], z1], [p[0], p[1], z1]], Object.assign({ ref: c }, o)); }
    }
    const rectp = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
    const bx = (x0, y0, x1, y1, z0, z1, o, skip) => prism(rectp(x0, y0, x1, y1), z0, z1, o, skip);
    // a point at radius r and angle a (degrees, the drawing's y down) around (ox, oy)
    const at = (ox, oy, r, a) => [ox + r * Math.cos(a * PI / 180), oy + r * Math.sin(a * PI / 180)];
    // part of a cylinder along z, seen from inside or out (ref on its axis)
    function tube(ox, oy, r, a0, a1, z0, z1, m, o, ry) {
      for (let i = 0; i < m; i++) {
        const b0 = a0 + (a1 - a0) * i / m, b1 = a0 + (a1 - a0) * (i + 1) / m, p = (a) => { const q = at(0, 0, 1, a); return [ox + r * q[0], oy + (ry || r) * q[1]]; };
        const [u0, u1] = [p(b0), p(b1)];
        A([[u0[0], u0[1], z0], [u1[0], u1[1], z0], [u1[0], u1[1], z1], [u0[0], u0[1], z1]], Object.assign({ ref: [ox, oy, (z0 + z1) / 2], nl: true }, o));
      }
    }
    // a rod along z with closed ends
    function rod(ox, oy, r, z0, z1, o, ry) {
      tube(ox, oy, r, 0, 360, z0, z1, 12, o, ry);
      const ring = []; for (let i = 0; i < 12; i++) { const q = at(0, 0, 1, i * 30); ring.push([ox + r * q[0], oy + (ry || r) * q[1]]); }
      prism(ring, z0, z1, Object.assign({ nl: true }, o), 's');
    }
    // a flat ring facing along z
    function ring(ox, oy, r0, r1, z, m, o) {
      for (let i = 0; i < m; i++) { const a0 = i * 360 / m, a1 = (i + 1) * 360 / m; A([[...at(ox, oy, r0, a0), z], [...at(ox, oy, r1, a0), z], [...at(ox, oy, r1, a1), z], [...at(ox, oy, r0, a1), z]], Object.assign({ nl: true }, o)); }
    }
    function done(anchors, cam, T) {
      const anch = {}; for (const k in anchors) { const w = W(anchors[k]); anch[k] = [w, exOf({ n: +k }, w)]; }
      const TAG = {}, open = {}, low = {};
      for (const q of polys) { if (q.cap) continue; if (!q.tag) open[q.n0] = 1; else low[q.n0] = Math.min(low[q.n0] || 99, q.tag); }
      for (const k in low) if (!open[k]) TAG[k] = low[k];
      smooth();
      return Object.assign({ polys, anch, tag: TAG, maxPeel: 1, T: T || [0, 0, 0], sp: 0.3 }, cam);
    }
    return { A, prism, bx, at, tube, rod, ring, done };
  }

  // the fuselage section of a wide-body (tools/drawings/wbsection.py): a slice 200 units (about 4.4 m) long, frames every 25
  function wbsection() {
    const CX = 500, CY = 170, Z0 = -100, Z1 = 100, mir = (pts) => pts.map(([x, y]) => [1000 - x, y]);
    const back = (k) => [0, 0, -k], up = (k) => [0, k, 0], out = (k, dy) => (c) => [Math.sign(c[0]) * k, dy || 0, 0];
    const K = kit(CX, CY, { 1: back(330), 4: back(330), 5: back(240), 3: back(150), 2: back(70), 6: [0, 0, 110], 20: [0, 0, 110],
      10: up(80), 11: up(95), 9: up(55), 8: up(35), 7: out(22, 32), 12: out(16, 18), 13: up(16), 16: up(5), 24: up(5), 14: up(3),
      17: up(-12), 18: up(-12), 19: out(26, -12), 21: up(-30), 22: up(-46), 23: up(-62) });
    const { A, prism, bx, at, tube, rod, ring } = K;
    const PANEL = '#F5F3EE', BIN = '#E9ECEE', INSUL = '#E2CF8F', LAMP = '#F2C14E', PIPE = '#3A6E8F', WIRE = '#3A4650', ULD = '#C9D3DA';
    const frames = []; for (let z = Z0 + 12.5; z < Z1; z += 25) frames.push(z);
    // the shell: skin (peels away with the windows, blankets, sidewalls and liner), frames, stringers
    tube(CX, CY, 140, 0, 360, Z0, Z1, 96, { n: 1, co: SKIN, ci: IN, tag: 1, sm: 1, nl: true });
    for (const [a0, a1] of [[184.1, 195.7], [344.3, 355.9]]) for (const z of frames.slice(0, -1).map((f) => f + 12.5)) {
      const p = (r, a, dz) => [...at(CX, CY, r, a), z + dz];
      // curved like the skin, with rounded corners, in a light rim
      for (const [r, w, d, co, sm] of [[140.4, 7, 0.6, '#A9B4BA', 30], [140.7, 6, 0, GLASS, 31]]) for (let i = 0; i < 16; i++) {
        const A0 = a0 - d, A1 = a1 + d, L = (k) => { const t = k / 16, e = Math.max(0, Math.abs(t - 0.5) - 0.38) / 0.12; return [lerp(A0, A1, t), w * (0.55 + 0.45 * Math.sqrt(1 - e * e))]; }, [u, wu] = L(i), [v, wv] = L(i + 1);
        A([p(r, u, -wu), p(r, v, -wv), p(r, v, wv), p(r, u, wu)], { n: 4, co, sm, nl: true, tag: 1, ref: [CX, CY, z] });
      }
      A([p(115.4, a0 + 0.5, -5), p(115.4, a1 - 0.5, -5), p(115.4, a1 - 0.5, 5), p(115.4, a0 + 0.5, 5)], { n: 4, co: '#9FBCCB', nl: true, tag: 1, ref: [CX, CY, z] });
    }
    tube(CX, CY, 124.5, 0, 360, Z0, Z1, 40, { n: 5, co: INSUL, ci: INSUL, tag: 1 });
    for (const z of frames) {
      ring(CX, CY, 127, 137, z - 1.5, 40, { n: 2, co: '#A7B4BC' }); ring(CX, CY, 127, 137, z + 1.5, 40, { n: 2, co: '#A7B4BC' });
      tube(CX, CY, 127, 0, 360, z - 1.5, z + 1.5, 40, { n: 2, co: '#8E9CA5' });
    }
    for (let a = 5; a < 360; a += 10) {
      if ((a > 182 && a < 198) || (a > 342 && a < 358)) continue;
      A([[...at(CX, CY, 132.5, a), Z0], [...at(CX, CY, 137, a), Z0], [...at(CX, CY, 137, a), Z1], [...at(CX, CY, 132.5, a), Z1]], { n: 3, co: '#55636D', nl: true });
    }
    tube(CX, CY, 118, 165.4, 218, Z0, Z1, 10, { n: 6, co: PANEL, tag: 1 }); tube(CX, CY, 118, 322, 374.6, Z0, Z1, 10, { n: 6, co: PANEL, tag: 1 });
    tube(CX, CY, 121, 21.3, 158.7, Z0, Z1, 16, { n: 20, co: '#EFEBDF', tag: 1 });
    // crown: ceiling, air ducts, wiring
    const ceil = []; for (let i = 0; i <= 8; i++) { const u = i / 8; ceil.push([(1 - u) * (1 - u) * 410 + 2 * u * (1 - u) * 430 + u * u * 470, (1 - u) * (1 - u) * 98 + 2 * u * (1 - u) * 82 + u * u * 80]); }
    const cl = ceil.concat(mir(ceil).reverse());
    for (let i = 1; i < cl.length; i++) A([[...cl[i - 1], Z0], [...cl[i], Z0], [...cl[i], Z1], [...cl[i - 1], Z1]], { n: 9, co: PANEL, ref: [500, 140, 0] });
    for (const x of [472, 528]) rod(x, 64, 15, Z0, Z1, { n: 10, co: '#C9D3DA' }, 9);
    for (const [x, y] of [[500, 46], [444, 76], [556, 76]]) rod(x, y, 5, Z0, Z1, { n: 11, co: WIRE });
    // bins and service units
    const sb = [[410, 98], [452, 98], [452, 122], [446, 128], [392, 128]];
    for (const pts of [sb, mir(sb)]) prism(pts, Z0, Z1, { n: 7, co: BIN });
    bx(470, 84, 530, 120, Z0, Z1, { n: 8, co: BIN });
    for (const x0 of [398, 554]) bx(x0, 128, x0 + 48, 133, Z0, Z1, { n: 12, co: '#DDE3E6' });
    // floor, beams, stanchions, tracks, lights, seats
    bx(382, 200, 618, 204, Z0, Z1, { n: 15, co: FLOOR });
    for (const x of [448, 530]) bx(x + 3, 198.8, x + 19, 200, Z0, Z1, { n: 14, co: '#6C7A84', nl: true });
    for (const x of [448, 467, 530, 549]) bx(x, 197.5, x + 3, 200, Z0, Z1, { n: 24, co: LAMP, nl: true });
    for (const z of frames) { bx(382, 204, 618, 214, z - 1.5, z + 1.5, { n: 17, co: '#AEBBC3' }); for (const x of [402, 594]) bx(x, 214, x + 4, 250, z - 1.5, z + 1.5, { n: 18, co: '#8E9CA5' }); }
    for (const b of [388, 470, 552]) {
      for (const x of [b + 10, b + 50]) bx(x - 3, 197, x + 3, 200, Z0, Z1, { n: 16, co: DARK, nl: true });
      for (let zr = -84; zr < Z1; zr += 36) {
        for (let i = 0; i < 3; i++) {
          const x0 = b + 20 * i;
          bx(x0 + 2, 154, x0 + 18, 182, zr + 2, zr + 7, { n: 13, co: SEAT });
          bx(x0 + 2, 144, x0 + 18, 154, zr + 2, zr + 7, { n: 13, co: '#DDE3E6' });
          bx(x0 + 1, 180, x0 + 19, 185, zr - 14, zr + 2, { n: 13, co: SEATB });
        }
        for (let i = 0; i < 4; i++) bx(b + 20 * i - 1.2, 170, b + 20 * i + 1.2, 173, zr - 12, zr + 2, { n: 13, co: '#55636D', nl: true });
        for (const x of [b + 10, b + 50]) for (const dz of [-10, 0]) bx(x - 1, 185, x + 1, 197, zr + dz - 1, zr + dz + 1, { n: 13, co: DARK, nl: true });
      }
    }
    // the cheeks, the hold, its floor and the bilge
    for (const [x, y] of [[392, 224], [399, 222], [395, 230]]) for (const xx of [x, 1000 - x]) rod(xx, y, 3, Z0, Z1, { n: 19, co: PIPE });
    const lc = [[498, 272], [442, 272], [424, 246], [424, 218], [498, 218]];
    for (const pts of [lc, mir(lc)]) for (const [z0, z1] of [[-92, -24], [-20, 48]]) prism(pts, z0, z1, { n: 21, co: ULD });
    const xc = (y) => Math.sqrt(121 * 121 - (y - CY) * (y - CY));
    bx(CX - xc(272), 272, CX + xc(272), 278, Z0, Z1, { n: 22, co: FLOOR });
    for (const x of [452, 476, 524, 548]) bx(x - 1.5, 271.4, x + 1.5, 272, Z0, Z1, { n: 22, co: '#55636D', nl: true });
    const bl = [[CX - xc(278), 278]]; for (let a = 180 - Math.asin(108 / 121) * 180 / PI; a >= Math.asin(108 / 121) * 180 / PI; a -= 8) bl.push(at(CX, CY, 121, a));
    bl.push([CX + xc(278), 278]);
    prism(bl.reverse(), Z0, Z1, { n: 23, co: '#B9C3C8' });
    return K.done({ 1: [...at(CX, CY, 140, 222), 20], 2: [...at(CX, CY, 132, 160), 87.5], 3: [...at(CX, CY, 135, 240), 100], 4: [...at(CX, CY, 141, 190), 75],
      5: [...at(CX, CY, 124.5, 204), 100], 6: [384, 186, 40], 7: [430, 113, 100], 8: [500, 102, 100], 9: [570, 86, 100], 10: [472, 64, 100], 11: [556, 76, 100],
      12: [584, 131, 100], 13: [500, 160, 67], 14: [459, 199, 80], 15: [420, 202, 100], 16: [602, 198, 100], 17: [560, 209, 87.5], 18: [404, 232, 87.5],
      19: [395, 227, 100], 20: [425, 265, 100], 21: [462, 245, 48], 22: [550, 275, 100], 23: [500, 286, 100], 24: [549, 198, 100] },
      { home: { yaw: -0.55, pitch: 0.22 }, D: 2600, fw: 560, fh: 400, narrow: { yaw: -0.5, pitch: 0.25, fw: 360, fh: 440 } });
  }

  // the flight deck of an airliner (tools/drawings/wbcockpit.py): six screens, sidesticks at the sides, in a nearly round
  // fuselage. Its own units are centimetres, x to the right, y up from the middle of the fuselage, z aft from the pilots'
  // eyes; KS world units to the centimetre. Everything inside is cut to the shape of the wall, so nothing sticks through.
  function wbcockpit() {
    const KS = 2.4, sg1 = (c) => (c[0] < 0 ? -1 : 1), side = (x, y, z) => (c) => [sg1(c) * x, y, z];
    const EX = { 1: [0, 40, -170], 2: side(130, 30, -40), 3: [0, 50, -230], 4: [0, 130, 0], 29: [0, 130, 0], 5: [0, 60, -90], 6: [0, 60, -40], 7: [0, 60, 0], 8: side(20, 60, 0), 9: side(20, 0, 50), 10: [0, 0, 50],
      11: [0, 0, 50], 25: [0, 0, 50], 12: [0, 0, 50], 13: [0, 0, 60], 14: side(70, 60, 0), 15: [0, -20, -60], 17: [0, 70, 0], 18: [0, 60, 0], 19: [0, 60, 0], 20: [0, 40, 0], 21: [0, 40, 0], 26: [0, 45, 0], 30: [0, 55, 0],
      22: side(80, 50, 0), 23: side(90, 40, 0), 24: side(0, 0, 150), 27: [0, 0, 40], 28: side(90, 30, 30) };
    const { A, done } = kit(0, 0, EX);
    const M = MAT.matte, Lt = MAT.light, PAN = '#5F7482', SUB = '#33414B', HOOD = '#262F36', BLK = '#0B141B', LINE = '#C5CCCB', CONS = '#74848E', FAB = '#3D5A70', FAB2 = '#2F4759', LEG = '#D7DEE2', GRN = '#4FD08A', AMB = '#F2B33E', CYA = '#58C4E8', MAG = '#D86AD8';
    let sm = 100;
    const plus = (a, b, k) => a.map((v, i) => v + b[i] * (k == null ? 1 : k)), mid = (q) => [0, 1, 2].map((j) => q.reduce((s, p) => s + p[j], 0) / q.length);
    const Q = (p) => [p[0] * KS, -p[1] * KS, p[2] * KS];
    // a flat polygon; out: the way it faces, or in: a point behind it
    const G = (pts, o, out, inn, vn) => A(pts.map(Q), Object.assign({ nl: true, m: M }, o, { vn, ref: Q(inn || plus(mid(pts), out, -1)) }));
    // a frame on a surface: origin, across, up; at(u, v, h) is a point h above it
    const frame = (O, U, V) => { U = norm(U); V = norm(V); const N = cross(U, V); return { N, at: (u, v, h) => [0, 1, 2].map((j) => O[j] + U[j] * u + V[j] * v + N[j] * (h || 0)), dir: (u, v, h) => [0, 1, 2].map((j) => U[j] * u + V[j] * v + N[j] * h) }; };
    const flat = (F, pts, h, o) => G(pts.map(([u, v]) => F.at(u, v, h)), o, F.N);
    const rrect = (u0, v0, u1, v1, r, k) => { const q = [], c = [[u1 - r, v1 - r, 0], [u0 + r, v1 - r, 1], [u0 + r, v0 + r, 2], [u1 - r, v0 + r, 3]]; k = k || 3; for (const [a, b, i] of c) for (let j = 0; j <= k; j++) { const t = (i + j / k) * PI / 2; q.push([a + r * Math.cos(t), b + r * Math.sin(t)]); } return q; };
    // a plate with rounded corners, from h0 up to h1, with a small bevel
    function plate(F, u0, v0, u1, v1, h0, h1, r, o, k) {
      const b = Math.min(0.25, r * 0.5, (h1 - h0) * 0.6), lo = rrect(u0, v0, u1, v1, r, k), hi = rrect(u0 + b, v0 + b, u1 - b, v1 - b, Math.max(0.05, r - b), k), c = F.at((u0 + u1) / 2, (v0 + v1) / 2, h0);
      flat(F, hi, h1, o);
      for (let i = 0; i < lo.length; i++) { const j = (i + 1) % lo.length, P = (q, h) => F.at(q[0], q[1], h); G([P(lo[i], h0), P(lo[j], h0), P(lo[j], h1 - b), P(lo[i], h1 - b)], o, null, c); G([P(lo[i], h1 - b), P(lo[j], h1 - b), P(hi[j], h1), P(hi[i], h1)], o, null, F.at((u0 + u1) / 2, (v0 + v1) / 2, h1 - 3 * b)); }
    }
    // a box with round edges and corners, radius r
    function rbox(F, u0, v0, u1, v1, h0, h1, r, o, k) {
      const c = [(u0 + u1) / 2, (v0 + v1) / 2, (h0 + h1) / 2], H = [(u1 - u0) / 2, (v1 - v0) / 2, (h1 - h0) / 2]; r = Math.min(r, ...H); k = k || 2;
      const kn = H.map((h) => { const q = []; for (let i = k; i > 0; i--) q.push(-(h - r) - r * Math.tan(i / k * PI / 4)); q.push(-(h - r)); if (h - r > 1e-3) q.push(h - r); for (let i = 1; i <= k; i++) q.push(h - r + r * Math.tan(i / k * PI / 4)); return q; });
      for (let a = 0; a < 3; a++) for (const s of [-1, 1]) {
        const b = (a + 1) % 3, d = (a + 2) % 3;
        const pt = (x, y) => { const p = []; p[a] = s * H[a]; p[b] = x; p[d] = y; const q = p.map((v, i) => Math.max(-(H[i] - r), Math.min(H[i] - r, v))), n = norm(sub(p, q)); return [F.at(...q.map((v, i) => c[i] + v + r * n[i])), F.dir(...n)]; };
        for (let i = 1; i < kn[b].length; i++) for (let j = 1; j < kn[d].length; j++) { const e = [pt(kn[b][i - 1], kn[d][j - 1]), pt(kn[b][i], kn[d][j - 1]), pt(kn[b][i], kn[d][j]), pt(kn[b][i - 1], kn[d][j])]; G(e.map((x) => x[0]), o, null, F.at(...c), e.map((x) => x[1])); }
      }
    }
    // a turned shape standing on a frame: pairs [radius, height]
    function lathe(F, u, v, prof, o, m) {
      m = m || 24; let id = ++sm; const R = prof.map(([r, h]) => Array.from({ length: m }, (_, i) => F.at(u + r * Math.cos(i / m * 2 * PI), v + r * Math.sin(i / m * 2 * PI), h)));
      for (let k = 1; k < R.length; k++) {
        if (k > 1) { const d = (i) => Math.atan2(prof[i][1] - prof[i - 1][1], prof[i][0] - prof[i - 1][0]); let t = Math.abs(d(k) - d(k - 1)); if (t > PI) t = 2 * PI - t; if (t > 0.7) id = ++sm; }
        for (let i = 0; i < m; i++) { const j = (i + 1) % m, dr = prof[k][0] - prof[k - 1][0], dh = prof[k][1] - prof[k - 1][1], t = (i + 0.5) / m * 2 * PI; G([R[k - 1][i], R[k - 1][j], R[k][j], R[k][i]], Object.assign({ sm: id }, o), F.dir(dh * Math.cos(t), dh * Math.sin(t), -dr)); }
      }
      if (prof[prof.length - 1][0] > 0.05) G(R[R.length - 1], o, F.N);
    }
    const knob = (F, u, v, r, h, n, co, top) => { lathe(F, u, v, [[r * 1.25, 0], [r * 1.25, h * 0.15], [r, h * 0.15], [r, h * 0.85], [r * 0.85, h]], { n, co: co || '#AEB9BF' }, 18); flat(F, [[u - r * 0.1, v], [u + r * 0.1, v], [u + r * 0.1, v + r * 0.8], [u - r * 0.1, v + r * 0.8]], h + 0.08, { n, co: top || '#20292F' }); };
    // a push button with a lit legend on it
    const btn = (F, u, v, w, h, n, lit) => { plate(F, u - w / 2, v - h / 2, u + w / 2, v + h / 2, 0, 0.55, Math.min(w, h) * 0.18, { n, co: '#1E272E' }, 1); if (lit) flat(F, [[u - w * 0.3, v - h * 0.12], [u + w * 0.3, v - h * 0.12], [u + w * 0.3, v + h * 0.14], [u - w * 0.3, v + h * 0.14]], 0.65, { n, co: lit, m: Lt }); };
    // a skin over rings of points, each with the same number; caps close the ends (convex rings only)
    function loft(R, o, caps, open) {
      const id = ++sm; for (let k = 1; k < R.length; k++) { const c = mid(R[k - 1].concat(R[k])), m = R[k].length; for (let i = 0; i < (open ? m - 1 : m); i++) { const j = (i + 1) % m; G([R[k - 1][i], R[k - 1][j], R[k][j], R[k][i]], Object.assign({ sm: id }, o), null, c); } }
      if (caps) { const c = mid(R.flat()); G(R[0], o, null, c); G(R[R.length - 1], o, null, c); }
    }
    // round the corners of a convex outline
    const soft = (pts, r, k) => pts.flatMap((b, i) => { const m = pts.length, to = (q) => { const l = Math.hypot(q[0] - b[0], q[1] - b[1]) || 1, t = Math.min(0.48, r / l); return [lerp(b[0], q[0], t), lerp(b[1], q[1], t)]; }, p = to(pts[(i + m - 1) % m]), q = to(pts[(i + 1) % m]); k = k || 5; return Array.from({ length: k + 1 }, (_, j) => { const t = j / k; return [0, 1].map((e) => (1 - t) * (1 - t) * p[e] + 2 * t * (1 - t) * b[e] + t * t * q[e]); }); });
    // a cushion: an outline [z, y] carried across from x0 to x1, its side edges rounded by r
    function cushion(pts, x0, x1, r, o) {
      const m = pts.length, c = [0, 1].map((j) => pts.reduce((s, p) => s + p[j], 0) / m);
      const nn = pts.map((p, i) => { const a = pts[(i + m - 1) % m], b = pts[(i + 1) % m]; let n = [b[1] - a[1], a[0] - b[0]]; const l = Math.hypot(...n) || 1; n = n.map((v) => v / l); return n[0] * (p[0] - c[0]) + n[1] * (p[1] - c[1]) < 0 ? n.map((v) => -v) : n; });
      const ring = (x, d) => pts.map((p, i) => [x, p[1] - nn[i][1] * d, p[0] - nn[i][0] * d]), R = [];
      for (let i = 0; i <= 4; i++) { const t = i / 4 * PI / 2; R.push(ring(x0 + r * (1 - Math.sin(t)), r * (1 - Math.cos(t)))); } R.reverse(); for (let i = 0; i <= 4; i++) { const t = i / 4 * PI / 2; R.push(ring(x1 - r * (1 - Math.sin(t)), r * (1 - Math.cos(t)))); }
      // the rings run from the left cap to the right one
      const L = R.slice(0, 5).reverse(); loft(L.concat(R.slice(5)), o, true);
    }
    // a round bar along a smooth curve through the points; r may change along it
    function pipe(pts, r, o, m, caps) {
      m = m || 12; const P = []; for (let i = 0; i < pts.length - 1; i++) { const a = pts[Math.max(0, i - 1)], b = pts[i], c = pts[i + 1], d = pts[Math.min(pts.length - 1, i + 2)], k = pts.length > 2 ? 6 : 1; for (let j = 0; j < k; j++) { const t = j / k; P.push([[0, 1, 2].map((e) => 0.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t * t * t)), (i + t) / (pts.length - 1)]); } } P.push([pts[pts.length - 1], 1]);
      let u = null; const R = P.map(([p, t], i) => { const d = norm(sub(P[Math.min(P.length - 1, i + 1)][0], P[Math.max(0, i - 1)][0])); if (!u) u = norm(cross(d, Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])); u = norm(plus(u, d, -dot(u, d))); const v = cross(d, u), rr = typeof r === 'function' ? r(t) : r; return Array.from({ length: m }, (_, k) => { const a = k / m * 2 * PI; return plus(plus(p, u, rr * Math.cos(a)), v, rr * Math.sin(a)); }); });
      loft(R, o, caps !== false);
    }

    // ---- the nose of the fuselage: [distance ahead of the eyes, half-width, top, bottom]
    const ST = refine([[-110, 197.5, 206, -206], [-60, 196.5, 192, -206], [-10, 191, 157, -205], [45, 177, 112, -201], [80, 163, 74, -196], [116, 145, 38, -188], [160, 117, 10, -172], [200, 82, -16, -148], [228, 48, -42, -120], [242, 20, -66, -98], [246, 0.05, -81.9, -82.1]], 246);
    const at = (X) => { let i = 1; while (i < ST.length - 1 && ST[i][0] < X) i++; const a = ST[i - 1], b = ST[i], u = Math.max(0, Math.min(1, (X - a[0]) / (b[0] - a[0] || 1))); return [1, 2, 3].map((j) => lerp(a[j], b[j], u)); };
    const TH0 = 7; // the thickness of the wall with its lining, cm
    const S = (X, a, d) => { const [w, t, b] = at(X); d = d || 0; return [(w - d) * Math.sin(a), (t + b) / 2 + ((t - b) / 2 - d) * Math.cos(a), -X]; };
    const Sn = (X, a) => { const u = sub(S(X, a + 0.01), S(X, a - 0.01)), v = sub(S(Math.min(245.9, X + 2), a), S(X - 2, a)), n = norm(cross(u, v)), p = S(X, a), [, t, b] = at(X); return dot(n, [p[0], p[1] - (t + b) / 2, 0]) + n[2] * -0.01 < 0 ? n.map((q) => -q) : n; };
    // the inside of the lining: how far out it is at the height y, z cm aft of the eyes
    const wall = (z, y) => { const [w, t, b] = at(-z), r = (t - b) / 2 - TH0; return (w - TH0) * Math.sqrt(Math.max(0, 1 - Math.pow((y - (t + b) / 2) / r, 2))); };
    // window outlines as [X, angle] on the right side; the front one is given as seen from ahead (x, y), the others from the side (z, y)
    const ahead = (x, y) => { let lo = 0, hi = 200; for (let i = 0; i < 40; i++) { const X = (lo + hi) / 2, [w, t, b] = at(X), u = (y - (t + b) / 2) / ((t - b) / 2); if (Math.abs(u) < 1 && w * Math.sqrt(1 - u * u) > x) lo = X; else hi = X; } const [, t, b] = at(lo); return [lo, Math.acos(Math.max(-1, Math.min(1, (y - (t + b) / 2) / ((t - b) / 2))))]; };
    const abeam = (z, y) => { const [, t, b] = at(-z); return [-z, Math.acos((y - (t + b) / 2) / ((t - b) / 2))]; };
    const cb = ahead(72, 29), ct = ahead(64, 74);
    const WIN = [[1, [ahead(4, 41), cb, ct, ahead(4, 81)]], [2, [abeam(-cb[0] + 9, 27), abeam(-27, 21), abeam(-29, 66), abeam(-ct[0] + 9, 73)]], [2, [abeam(-19, 20), abeam(17, 22), abeam(12, 54), abeam(-21, 64)]]]
      .map(([n, q]) => { const K0 = 100, e = soft(q.map(([X, a]) => [X, a * K0]), 7, 4), r = e.flatMap((a, i) => { const b = e[(i + 1) % e.length], k = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 9)); return Array.from({ length: k }, (_, j) => [lerp(a[0], b[0], j / k), lerp(a[1], b[1], j / k) / K0]); }); return { n, q: r, c: [0, 1].map((j) => r.reduce((s, p) => s + p[j], 0) / r.length) }; });
    // take a window out of a cell of the skin: split it along each edge of the window and keep what lies outside
    function cutOut(cell, W, emit) {
      let q = cell; const m = W.q.length;
      const xs = q.map((p) => p[0]), as = q.map((p) => p[1]), wx = W.q.map((p) => p[0]), wa = W.q.map((p) => p[1]);
      if (Math.max(...xs) <= Math.min(...wx) || Math.min(...xs) >= Math.max(...wx) || Math.max(...as) <= Math.min(...wa) || Math.min(...as) >= Math.max(...wa)) { emit(q); return; }
      for (let i = 0; i < m && q.length > 2; i++) {
        const a = W.q[i], b = W.q[(i + 1) % m], f = (p) => (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]), s = Math.sign(f(W.c)) || 1, inn = [], out = [];
        for (let j = 0; j < q.length; j++) { const p = q[j], r = q[(j + 1) % q.length], fp = f(p) * s, fr = f(r) * s; (fp >= 0 ? inn : out).push(p); if ((fp > 0 && fr < 0) || (fp < 0 && fr > 0)) { const t = fp / (fp - fr), c = [lerp(p[0], r[0], t), lerp(p[1], r[1], t)]; inn.push(c); out.push(c); } }
        if (out.length > 2) emit(out); q = inn;
      }
    }
    const XS = []; for (let X = -110; X < 150; X += 6.5) XS.push(X); for (const r of ST) if (r[0] > 151) XS.push(r[0]);
    const NA = 96;
    for (let i = 1; i < XS.length; i++) for (let k = 0; k < NA; k++) {
      const X0 = XS[i - 1], X1 = XS[i], a0 = -PI + k / NA * 2 * PI, a1 = a0 + 2 * PI / NA, s = a0 + a1 < 0 ? -1 : 1;
      let cells = [[[X0, a0], [X1, a0], [X1, a1], [X0, a1]].map(([X, a]) => [X, a * s])];
      for (const W of WIN) cells = cells.flatMap((c) => { const r = []; cutOut(c, W, (q) => r.push(q)); return r; });
      for (const c of cells) {
        const q = c.map(([X, a]) => [X, a * s]), [, t, b] = at((X0 + X1) / 2), cc = [0, (t + b) / 2, -(X0 + X1) / 2];
        G(q.map(([X, a]) => S(X, a)), { n: 0, co: X0 > 168 ? '#DDE1E3' : SKIN, ci: LINE, tag: 1, m: MAT.skin }, null, cc, q.map(([X, a]) => Sn(X, a)));
        if (X1 <= 125) G(q.map(([X, a]) => S(X, a, TH0)), { n: 0, co: LINE, tag: 1 }, null, plus(S((X0 + X1) / 2, (a0 + a1) / 2), Sn((X0 + X1) / 2, (a0 + a1) / 2), 5), q.map(([X, a]) => Sn(X, a).map((v) => -v)));
      }
    }
    // the cut edge of the wall at the back: skin, insulation, lining
    for (let k = 0; k < NA; k++) { const a0 = k / NA * 2 * PI, a1 = (k + 1) / NA * 2 * PI; for (const [d0, d1, co] of [[0, 0.8, '#AEB9BF'], [0.8, 5.6, '#D8C58E'], [5.6, TH0, '#9AA5AB']]) G([S(-110, a0, d0), S(-110, a1, d0), S(-110, a1, d1), S(-110, a0, d1)], { n: 0, co, tag: 1 }, [0, 0, 1]); }
    // windows: the glass, a dark frame outside, the deep frame inside. The frames stay when the skin is peeled away
    for (const W of WIN) for (const s of [1, -1]) {
      const m = W.q.length, P = (p, d, g) => { const e = [0, 1].map((j) => W.c[j] + (p[j] - W.c[j]) * (g || 1)); return S(e[0], e[1] * s, d); }, o = { n: W.n, co: '#2B353D' }, cw = P(W.c, 30);
      for (let i = 0; i < m; i++) {
        const a = W.q[i], b = W.q[(i + 1) % m];
        G([P(a, -0.5, 1.06), P(b, -0.5, 1.06), P(b, -0.5, 0.97), P(a, -0.5, 0.97)], o, null, cw);
        G([P(a, TH0 + 0.4, 1.07), P(b, TH0 + 0.4, 1.07), P(b, TH0 + 0.4, 0.97), P(a, TH0 + 0.4, 0.97)], { n: W.n, co: '#46535C' }, null, P(W.c, -30));
        G([P(a, -0.5, 0.97), P(b, -0.5, 0.97), P(b, TH0 + 0.4, 0.97), P(a, TH0 + 0.4, 0.97)], { n: W.n, co: '#39454E' }, null, P([lerp(W.c[0], a[0], 1.3), lerp(W.c[1], a[1], 1.3)], 3));
      }
      // the glass in strips from its middle, so that it follows the curve
      for (let i = 0; i < m; i++) { const a = W.q[i], b = W.q[(i + 1) % m]; for (let k = 0; k < 4; k++) G([P(a, 0.6, 0.98 * k / 4 || 1e-4), P(b, 0.6, 0.98 * k / 4 || 1e-4), P(b, 0.6, 0.98 * (k + 1) / 4), P(a, 0.6, 0.98 * (k + 1) / 4)], { n: W.n, co: '#A9CBDD', a: 0.28, m: MAT.glass }, null, cw); }
    }
    // the wipers, parked along the foot of the windshield
    for (const s of [1, -1]) { const w = (x, y, d) => { const [X, a] = ahead(x, y), p = S(X, a * s), n = Sn(X, a * s); return plus(p, n, d); }; pipe([w(9, 36, 1), w(18, 41, 3), w(34, 52, 2.6)], 0.8, { n: 3, co: '#1D262C', m: MAT.metal }, 8); pipe([w(18, 42, 1.5), w(34, 52, 1.5), w(50, 61, 1.5)], 0.55, { n: 3, co: '#0F1519' }, 8); lathe(frame(w(9, 36, -0.4), [1, 0, 0], cross(Sn(...ahead(9, 36)), [1, 0, 0])), 0, 0, [[2.2, 0], [2.2, 1.4], [1.6, 2]], { n: 3, co: '#1D262C' }, 14); }

    // ---- floor, the wall ahead of the pedals, avionics racks under the floor
    const FY = -75, ZF = -104, ZB = 109;
    { const zs = []; for (let z = ZF; z < ZB; z += 7) zs.push(z); zs.push(ZB); const id = { n: 0, co: '#4C5963' };
      for (let i = 1; i < zs.length; i++) for (const [y, u] of [[FY, 1], [FY - 5, -1]]) { const a = zs[i - 1], b = zs[i], wa = wall(a, y) - 0.6, wb = wall(b, y) - 0.6; G([[-wa, y, a], [wa, y, a], [wb, y, b], [-wb, y, b]], u > 0 ? id : { n: 0, co: '#7E8A91' }, [0, u, 0]); }
      { const w = wall(ZB, FY) - 0.6, w1 = wall(ZB, FY - 5) - 0.6; G([[-w, FY, ZB], [w, FY, ZB], [w1, FY - 5, ZB], [-w1, FY - 5, ZB]], { n: 0, co: '#AEB9BF' }, [0, 0, 1]); }
      for (const x of [-120, -60, 60, 120]) { const F = frame([x, FY - 5, 0], [1, 0, 0], [0, 0, 1]); rbox(F, -1.5, -98, 1.5, 107, 0, 8, 0.6, { n: 0, co: '#8E9CA5', m: MAT.metal }, 1); }
      const ys = []; for (let y = FY; y <= 24; y += 9) ys.push(y); const E = ys.map((y) => [wall(ZF, y) - 0.6, y]); for (let i = 1; i < E.length; i++) G([[-E[i - 1][0], E[i - 1][1], ZF], [E[i - 1][0], E[i - 1][1], ZF], [E[i][0], E[i][1], ZF], [-E[i][0], E[i][1], ZF]], { n: 0, co: '#3A464F' }, [0, 0, 1]);
      for (const [x, z] of [[-78, 60], [-26, 60], [26, 60], [78, 60], [-52, -10], [0, -10], [52, -10]]) { const F = frame([x, -146, z], [1, 0, 0], [0, 1, 0]); rbox(F, -22, -22, 22, 22, -22, 22, 2, { n: 0, co: '#59666F' }); for (let i = 0; i < 4; i++) { plate(F, -19 + i * 9.7, -18, -10.6 + i * 9.7, 18, 22, 23, 0.8, { n: 0, co: '#2E3940' }, 1); flat(F, [[-17 + i * 9.7, 12], [-13 + i * 9.7, 12], [-13 + i * 9.7, 13.5], [-17 + i * 9.7, 13.5]], 23.1, { n: 0, co: i % 2 ? GRN : AMB, m: Lt }); } }
    }

    // ---- drawing on a screen: s is its half-size, everything lies in thin layers above the glass
    function screen(F, u, v, n, draw) {
      const s = 9.2; plate(F, u - s - 1, v - s - 1, u + s + 1, v + s + 1, 0, 1, 1.6, { n, co: '#1A2228' }); plate(F, u - s, v - s, u + s, v + s, 0.9, 1.15, 0.9, { n, co: BLK, m: Lt });
      const L = (h) => 1.2 + h * 0.09;
      const T = { box: (a, b, c, d, co, h) => flat(F, [[u + a, v + b], [u + c, v + b], [u + c, v + d], [u + a, v + d]], L(h || 1), { n, co, m: Lt }), poly: (p, co, h) => flat(F, p.map(([a, b]) => [u + a, v + b]), L(h || 1), { n, co, m: Lt }),
        line: (a, b, c, d, w, co, h) => { const l = Math.hypot(c - a, d - b) || 1, x = -(d - b) / l * w / 2, y = (c - a) / l * w / 2; T.poly([[a + x, b + y], [c + x, d + y], [c - x, d - y], [a - x, b - y]], co, h); },
        arc: (a, b, r, t0, t1, w, co, h) => { const m = Math.max(2, Math.ceil(Math.abs(t1 - t0) / 9)), p = (i) => { const t = lerp(t0, t1, i / m) * PI / 180; return [Math.cos(t), Math.sin(t)]; }; for (let i = 0; i < m; i++) { const q = p(i), k = p(i + 1); T.poly([[a + q[0] * (r - w / 2), b + q[1] * (r - w / 2)], [a + q[0] * (r + w / 2), b + q[1] * (r + w / 2)], [a + k[0] * (r + w / 2), b + k[1] * (r + w / 2)], [a + k[0] * (r - w / 2), b + k[1] * (r - w / 2)]], co, h); } } };
      draw(T);
    }
    const W0 = '#F2F5F6';
    const pfd = (T) => {
      T.box(-4.8, 0, 4.8, 5.2, '#2F80D0'); T.box(-4.8, -5.2, 4.8, 0, '#8F5B2E'); T.box(-4.8, -0.08, 4.8, 0.08, W0, 2);
      for (const [y, w] of [[1.3, 0.9], [2.6, 1.8], [-1.3, 0.9], [-2.6, 1.8], [-3.9, 0.9]]) T.box(-w, y - 0.05, w, y + 0.05, W0, 2);
      T.arc(0, 0, 4.7, 50, 130, 0.12, W0, 2); T.poly([[0, 4.6], [-0.4, 3.9], [0.4, 3.9]], AMB, 3);
      for (const s of [1, -1]) { T.box(s > 0 ? 1.6 : -3.6, -0.22, s > 0 ? 3.6 : -1.6, 0.22, '#101010', 3); T.box(s > 0 ? 1.7 : -3.5, -0.12, s > 0 ? 3.5 : -1.7, 0.12, AMB, 4); }
      T.box(-0.2, -0.2, 0.2, 0.2, AMB, 4); T.box(-1.7, -0.05, 1.7, 0.05, GRN, 5); T.box(-0.05, -1.7, 0.05, 1.7, GRN, 5);
      for (const [a, b] of [[-8.4, -6], [6, 8.4]]) { T.box(a, -5.2, b, 5.2, '#4A565E'); for (let i = -4; i <= 4; i++) T.box(a > 0 ? a : b - 0.7, i * 1.15 - 0.05, a > 0 ? a + 0.7 : b, i * 1.15 + 0.05, W0, 2); T.box(a + 0.2, -0.75, b - 0.1, 0.75, BLK, 3); T.box(a + 0.5, -0.35, b - 0.5, 0.35, a > 0 ? GRN : W0, 4); }
      T.box(-4.8, -8, 4.8, -6.4, '#4A565E'); for (let i = -4; i <= 4; i++) T.box(i - 0.05, -7, i + 0.05, -6.4, W0, 2);
      for (let i = 0; i < 4; i++) T.box(-7.4 + i * 4, 6.9, -4.9 + i * 4, 7.4, i % 2 ? CYA : GRN);
    };
    const nd = (T) => {
      T.arc(0, -5.6, 11.4, 45, 135, 0.14, W0); for (let a = 45; a <= 135; a += 7.5) { const c = Math.cos(a * PI / 180), q = Math.sin(a * PI / 180); T.line(c * 11.4, -5.6 + q * 11.4, c * 12.1, -5.6 + q * 12.1, 0.12, W0); }
      for (const r of [3.8, 7.6]) for (let a = 35; a < 145; a += 12) T.arc(0, -5.6, r, a, a + 5, 0.1, W0);
      T.poly([[-5.4, 0.4], [-3.6, 2.1], [-2.6, 1], [-3.4, -0.6]], '#3FA36B'); T.poly([[-4.6, 0.6], [-3.7, 1.4], [-3.2, 0.8], [-3.7, 0.1]], AMB, 2);
      const R = [[0, -5], [0.5, -1.2], [2.6, 1.6], [2.9, 4.8]]; for (let i = 1; i < R.length; i++) T.line(...R[i - 1], ...R[i], 0.2, MAG, 3); for (const [a, b] of R.slice(1)) T.poly([[a, b + 0.55], [a + 0.55, b], [a, b - 0.55], [a - 0.55, b]], W0, 4);
      T.line(0, -7, 0, -4.4, 0.22, AMB, 5); T.line(-1.3, -5.4, 1.3, -5.4, 0.22, AMB, 5); T.line(-0.6, -6.8, 0.6, -6.8, 0.2, AMB, 5);
      T.box(-8.4, 7.6, -5, 8.1, W0); T.box(-8.4, 6.7, -6, 7.1, GRN); T.box(5, 7.6, 8.4, 8.1, GRN); T.box(6, 6.7, 8.4, 7.1, W0);
    };
    const ewd = (T) => {
      for (const y of [4.9, 0.2]) for (const x of [-4.2, 4.2]) { T.arc(x, y, 2.2, -20, 200, 0.16, W0); T.arc(x, y, 2.2, -45, -20, 0.3, '#D0453A'); const t = y > 1 ? 1.1 : 1.6; T.line(x, y, x + 2 * Math.cos(t), y + 2 * Math.sin(t), 0.2, GRN, 2); T.box(x - 0.2, y - 1.4, x + 1.7, y - 0.5, GRN, 2); }
      T.box(-0.7, 5, 0.7, 5.4, W0); T.box(-0.7, 0.3, 0.7, 0.7, W0); T.box(-8.6, -2.6, 8.6, -2.5, W0);
      for (let i = 0; i < 4; i++) { T.box(-8, -4 - i * 1.25, -8 + [6, 4.6, 7, 3.8][i], -3.5 - i * 1.25, [AMB, W0, GRN, GRN][i]); T.box(2, -4 - i * 1.25, 2 + [4, 5.4, 3, 4.4][i], -3.5 - i * 1.25, GRN); }
    };
    const sdp = (T) => {
      // the hydraulics: three systems side by side, with their pumps and pressures
      for (const [x, c] of [[-5.6, GRN], [0, GRN], [5.6, GRN]]) { T.line(x, -4.6, x, 4.6, 0.22, c); T.box(x - 1.5, 5, x + 1.5, 6, '#4A565E'); T.box(x - 1.1, 5.3, x + 1.1, 5.7, W0, 2); T.box(x - 1, -0.9, x + 1, 1.1, BLK, 2); for (const [a, b, d, e] of [[-1, -0.9, 1, -0.9], [1, -0.9, 1, 1.1], [1, 1.1, -1, 1.1], [-1, 1.1, -1, -0.9]]) T.line(x + a, b, x + d, e, 0.18, c, 3); T.line(x, -0.6, x, 0.8, 0.2, c, 4); T.box(x - 0.9, -6.3, x + 0.9, -4.6, '#4A565E', 2); T.box(x - 0.6, -6.1, x + 0.6, -5.3, c, 3); T.poly([[x, 4.7], [x - 0.5, 3.8], [x + 0.5, 3.8]], c, 3); }
      T.line(-4.6, 2.5, -1, 2.5, 0.2, W0); T.poly([[-2.4, 3], [-3.2, 2.5], [-2.4, 2]], W0, 2); T.box(-8.4, 7.4, -4, 8, W0); T.box(-8.6, -7.2, 8.6, -7.1, W0); for (const x of [-8, -1.5, 5]) T.box(x, -8.2, x + 3, -7.7, GRN);
    };

    // ---- the main instrument panel, leaning back a little, and what is on it
    const MP = frame([0, 0, -74], [1, 0, 0], [0, Math.cos(0.12), -Math.sin(0.12)]);
    plate(MP, -100, -14, 100, 18, -9, 0, 4, { n: 0, co: PAN }); plate(MP, -31, -23, 31, 18.2, -9, 0.7, 3, { n: 0, co: PAN });
    for (const s of [1, -1]) { plate(MP, s * 55 - 24, -5.6, s * 55 + 24, 17.6, 0, 0.6, 2, { n: 0, co: '#53666F' }); for (const [u, v] of [[29.6, -12.6], [85, 13], [85, 1], [97, -11], [97, 15]]) lathe(MP, s * u, v, [[0.7, 0], [0.7, 0.25], [0.5, 0.35]], { n: 0, co: '#9AA5AB' }, 10); }
    const MF = frame(MP.at(0, 0, 0.6), [1, 0, 0], [0, Math.cos(0.12), -Math.sin(0.12)]);
    for (const s of [1, -1]) { screen(MF, s * 66.5, 6, 9, pfd); screen(MF, s * 44.5, 6, 10, nd); lathe(MF, s * 88, 7, [[4.6, 0], [4.6, 0.8], [3.6, 0.8], [3.6, 0.5]], { n: 0, co: '#2E3940' }); knob(MF, s * 82.6, -2.6, 1.1, 1.6, 0); knob(MF, s * 88, -2.6, 1.1, 1.6, 0); knob(MF, s * 93.4, -2.6, 1.1, 1.6, 0); for (let i = 0; i < 5; i++) flat(MF, [[s * 88 - 2.6, 4.4 + i * 1.1], [s * 88 + 2.6, 4.4 + i * 1.1], [s * 88 + 2.6, 4.8 + i * 1.1], [s * 88 - 2.6, 4.8 + i * 1.1]], 0.56, { n: 0, co: '#151C21' }); }
    screen(MF, 0, 7.3, 11, ewd); screen(MF, 0, -13, 25, sdp);
    // the standby instrument, and the landing gear lever with its three lights
    plate(MF, -29, 1, -16, 14, 0, 1, 1.4, { n: 12, co: '#1A2228' }); { const b = (a, c, d, e, co, h) => flat(MF, [[a, c], [d, c], [d, e], [a, e]], 1.1 + h * 0.09, { n: 12, co, m: Lt }); b(-27.6, 3.4, -17.4, 12.8, BLK, 0); b(-25.4, 8, -19.6, 12, '#2F80D0', 1); b(-25.4, 4.2, -19.6, 8, '#8F5B2E', 1); b(-25.2, 7.8, -23.2, 8.1, AMB, 2); b(-21.8, 7.8, -19.8, 8.1, AMB, 2); b(-27.2, 4.2, -25.8, 12, '#4A565E', 1); b(-19.2, 4.2, -17.8, 12, '#4A565E', 1); for (const y of [9.4, 10.6, 6.6, 5.4]) b(-23.4, y, -21.6, y + 0.14, W0, 2); for (let i = 0; i < 4; i++) btn(MF, -27 + i * 3, 2.2, 1.6, 1.2, 12); }
    plate(MF, 16, -4, 29, 14.6, 0, 0.7, 1.2, { n: 13, co: SUB }); for (const u of [18.8, 22.5, 26.2]) { plate(MF, u - 1.5, 10.9, u + 1.5, 13.6, 0.7, 1.2, 0.3, { n: 13, co: '#10181D' }, 1); flat(MF, [[u - 0.9, 11.6], [u + 0.9, 11.6], [u, 13]], 1.3, { n: 13, co: GRN, m: Lt }); }
    plate(MF, 21.4, -2.6, 23.6, 9.6, 0.7, 0.8, 0.8, { n: 13, co: '#0F1519' }); pipe([MF.at(22.5, -0.6, 0.6), MF.at(22.5, -0.6, 6)], 0.8, { n: 13, co: '#C9D3DA', m: MAT.metal }, 10); { const w = frame(MF.at(20.7, -0.6, 7.6), MF.dir(0, 1, 0), MF.dir(0, 0, 1)); lathe(w, 0, 0, [[1.4, 0], [2.6, 0.3], [2.9, 1], [2.9, 2.6], [2.6, 3.3], [1.4, 3.6]], { n: 13, co: '#E9ECEE' }, 24); }
    for (const [i, u] of [[0, 18], [1, 27]]) btn(MF, u, 5.6 - i, 3, 2.2, 13, i ? CYA : GRN);
    // the folding tables under the screens, drawn out towards the pilots
    for (const s of [1, -1]) { const F = frame([s * 55, -16.5, -58.5], [1, 0, 0], [0, 0.03, -1]); rbox(F, -18, -13, 18, 10.5, 0, 1.8, 0.8, { n: 27, co: '#A7B1B5' }); plate(F, -13, -10, 13, 7, 1.8, 2, 0.8, { n: 27, co: '#F3F0E8' }, 2); for (let i = 0; i < 6; i++) flat(F, [[-11, 4.6 - i * 2.3], [-11 + [20, 15, 22, 18, 12, 21][i], 4.6 - i * 2.3], [-11 + [20, 15, 22, 18, 12, 21][i], 5.1 - i * 2.3], [-11, 5.1 - i * 2.3]], 2.1, { n: 27, co: '#7B8890' }); }

    // ---- the glareshield: a hood cut to the shape of the windows, with the control panels on its face
    { const R = [], xs = []; for (let x = -106; x <= 106.1; x += 4) xs.push(x);
      for (const x of xs) { let zf = -103; while (zf < -70 && wall(zf, 29) < Math.abs(x) + 2.5) zf += 1; const e = Math.max(0, (Math.abs(x) - 98) / 8), k = 1 - 0.5 * e * e, y0 = 19.6, y1 = y0 + 10.2 * k; R.push(soft([[-63.6 - 3 * e * e, y0], [-63.6 - 3 * e * e, y1 - 0.5], [Math.min(-67, zf + 4), y1 + 0.6], [Math.min(-66.6, zf), y0 + 2]], 2.2, 5).map(([z, y]) => [x, y, z])); }
      loft(R, { n: 6, co: HOOD }, true); }
    const FC = frame([0, 24.4, -63.5], [1, 0, 0], [0, 1, 0]);
    plate(FC, -25, -4.3, 25, 4.3, 0, 1, 1, { n: 7, co: PAN }); const F1 = frame([0, 24.4, -62.5], [1, 0, 0], [0, 1, 0]);
    plate(F1, -23.5, 0.7, 23.5, 3.6, 0, 0.2, 0.5, { n: 7, co: BLK, m: Lt }); for (const [u, w] of [[-18, 5], [-7.5, 5], [8, 6.6], [18.2, 5.4]]) for (let i = 0; i < 3; i++) flat(F1, [[u - w / 2 + i * w / 3, 1.3], [u - w / 2 + (i + 0.72) * w / 3, 1.3], [u - w / 2 + (i + 0.72) * w / 3, 3], [u - w / 2 + i * w / 3, 3]], 0.3, { n: 7, co: '#F2A33E', m: Lt });
    for (const u of [-18, -7.5, 8, 18.2]) knob(F1, u, -1.7, 1.35, 2, 7); for (const [u, l] of [[-13, 0], [-2.8, GRN], [0.1, GRN], [3, GRN], [13, 0]]) btn(F1, u, -1.8, 2.2, 1.8, 7, l || W0);
    for (const s of [1, -1]) { plate(FC, s * 35.5 - 9.5, -4.3, s * 35.5 + 9.5, 4.3, 0, 0.9, 1, { n: 8, co: PAN }); const F2 = frame([s * 35.5, 24.4, -62.6], [1, 0, 0], [0, 1, 0]); knob(F2, -1, -1.4, 1.5, 1.9, 8); knob(F2, 4.6, -1.4, 1.5, 1.9, 8); knob(F2, -6.6, -1.6, 1.2, 1.8, 8); plate(F2, -8.6, 1.4, -4.6, 3.4, 0, 0.2, 0.3, { n: 8, co: BLK, m: Lt }, 1); flat(F2, [[-8, 1.9], [-5.2, 1.9], [-5.2, 2.9], [-8, 2.9]], 0.3, { n: 8, co: '#F2A33E', m: Lt }); for (let i = 0; i < 5; i++) btn(F2, -2.6 + i * 2.4, 2.5, 1.9, 1.4, 8, i === 1 ? GRN : 0);
      // the warning lights in front of each pilot
      for (const [u, co] of [[52, '#E0483C'], [57, AMB]]) { plate(FC, s * u - 2, -1.6, s * u + 2, 2, 0, 0.9, 0.5, { n: 6, co: '#141B20' }, 2); flat(FC, [[s * u - 1.4, -1], [s * u + 1.4, -1], [s * u + 1.4, 1.4], [s * u - 1.4, 1.4]], 1, { n: 6, co, m: Lt }); } }
    // the standby compass, hanging from the post between the windshields
    { const [X, a] = ahead(0.01, 72), p = S(X, a, TH0 + 1), F = frame([0, p[1] - 5, p[2] + 6], [1, 0, 0], [0, 1, 0]); pipe([[0, p[1] - 1, p[2] - 1], [0, p[1] - 3, p[2] + 3]], 1, { n: 5, co: '#2B353D' }, 10); rbox(F, -4, -3.4, 4, 3.2, -4, 3, 1.4, { n: 5, co: '#1D262C' }, 3); plate(F, -2.8, -2, 2.8, 1.8, 2.8, 3.3, 0.7, { n: 5, co: '#E8E2D0', m: Lt }); for (let i = -2; i <= 2; i++) flat(F, [[i - 0.08, -0.8], [i + 0.08, -0.8], [i + 0.08, 0.7], [i - 0.08, 0.7]], 3.4, { n: 5, co: '#20292F' }); flat(F, [[-0.14, -1.7], [0.14, -1.7], [0.14, 1.5], [-0.14, 1.5]], 3.5, { n: 5, co: '#D0453A' }); }

    // ---- the overhead panel, seen from below: a housing up to the ceiling, small panels with buttons, the fire panel
    const oy = (z) => lerp(80, 92, (z + 42) / 80);
    { const zs = [-42, -40, -20, 0, 20, 36, 38], top = (z) => Math.max(oy(z) + 6, at(-z)[1] - TH0 - 1.5), R = [], R2 = [];
      for (const z of zs) { const e = z < -41 || z > 37 ? 1.5 : 0, y = oy(z), w = 39 - e, yt = top(z), h = Math.min(9, yt - y - 2);
        R.push(soft([[-w, y + e], [w, y + e], [w - 2, y + h - e], [-w + 2, y + h - e]], 2.4, 4).map(([x, q]) => [x, q, z]));
        const w1 = Math.max(12, Math.min(40, wall(z, yt - 4) - 2)); if (yt > y + 13) R2.push(soft([[-34, y + h], [34, y + h], [w1, yt - 4], [w1 * 0.5, yt], [-w1 * 0.5, yt], [-w1, yt - 4]], 2.4, 4).map(([x, q]) => [x, q, z])); }
      loft(R, { n: 4, co: '#8C999F' }, true); if (R2.length > 1) loft(R2, { n: 0, co: LINE, tag: 1 }, true); }
    const OH = frame([0, oy(-2), -2], [1, 0, 0], [0, 12 / 80, 1]);
    plate(OH, -37, -38, 37, 38, 0, 0.6, 2, { n: 4, co: PAN });
    const O1 = frame(OH.at(0, 0, 0.6), [1, 0, 0], [0, 12 / 80, 1]);
    for (const [u0, u1] of [[-35.5, -13], [-11.5, 11.5], [13, 35.5]]) { const rows = u0 === -11.5 ? [[-37, -31], [-19.5, -11], [-10, 2], [3, 13], [14, 24], [25, 37]] : [[-37, -28], [-27, -18], [-17, -6], [-5, 6], [7, 17], [18, 27], [28, 37]];
      rows.forEach(([v0, v1], r) => { plate(O1, u0, v0, u1, v1, 0, 0.5, 0.9, { n: 4, co: r % 2 ? '#51646F' : '#4A5C67' }, 2); const F = frame(O1.at((u0 + u1) / 2, (v0 + v1) / 2, 0.5), [1, 0, 0], [0, 12 / 80, 1]), h = v1 - v0, rn = h > 9.5 ? 2 : 1, cn = 5;
        for (let j = 0; j < rn; j++) for (let i = 0; i < cn; i++) { const u = (i - 2) * 4.3, v = (j - (rn - 1) / 2) * 4.6; if (r === 0) { if (i % 2) knob(F, u, v, 1.1, 1.7, 4); else { lathe(F, u, v, [[0.9, 0], [0.9, 0.3], [0.45, 0.4], [0.45, 1], [0.6, 2.2], [0.4, 2.6]], { n: 4, co: LEG, m: MAT.metal }, 10); } } else btn(F, u, v, 2.9, 2.6, 4, (i * 3 + j * 5 + r * 2) % 7 === 0 ? CYA : (i + j + r) % 6 === 0 ? GRN : 0); }
        if (rn === 2 && r > 1) { flat(F, [[-9, -0.12], [9, -0.12], [9, 0.12], [-9, 0.12]], 0.08, { n: 4, co: LEG }); } }); }
    { plate(O1, -11.5, -30, 11.5, -20.5, 0, 0.9, 1, { n: 29, co: '#2A343B' }); const F = frame(O1.at(0, -25.2, 0.9), [1, 0, 0], [0, 12 / 80, 1]); for (const u of [-7.6, 0, 7.6]) { rbox(F, u - 2.6, -2.8, u + 2.6, 2.4, 0, 2, 0.6, { n: 29, co: '#C93A30' }, 2); flat(F, [[u - 1.7, -0.6], [u + 1.7, -0.6], [u + 1.7, 0.4], [u - 1.7, 0.4]], 2.08, { n: 29, co: '#FFE9E4', m: Lt }); pipe([F.at(u - 2.7, 3.2, 0.4), F.at(u - 2.7, 3.4, 3), F.at(u + 2.7, 3.4, 3), F.at(u + 2.7, 3.2, 0.4)], 0.22, { n: 29, co: '#D9A79F' }, 6); } }

    // ---- the pedestal between the seats
    const PY = -24, PW = 27;
    { const R = []; for (const [z, e] of [[-67, 1.2], [-65.5, 0.3], [-64, 0], [40, 0], [43, 0.4], [45, 1.6]]) R.push(soft([[-PW + e, FY], [-PW + e, PY - e], [PW - e, PY - e], [PW - e, FY]], 2.4, 5).map(([x, y]) => [x, Math.max(FY, y), z])); loft(R, { n: 16, co: CONS }, true); }
    const PD = frame([0, PY, 0], [1, 0, 0], [0, 0, -1]), PT = (z) => -z;
    plate(PD, -PW + 1.5, -43, PW - 1.5, 63.5, 0, 0.5, 1.5, { n: 16, co: PAN }); const P1 = frame([0, PY + 0.5, 0], [1, 0, 0], [0, 0, -1]);
    // the two keypads of the flight computer (their screens at the front), then the panel for the centre screens
    for (const s of [1, -1]) { const u = s * 13; plate(P1, u - 11, 39, u + 11, 62.5, 0, 1.2, 1.2, { n: 20, co: SUB }); const F = frame([u, PY + 1.7, 0], [1, 0, 0], [0, 0, -1]); plate(F, -7.6, 51, 7.6, 61.5, 0, 0.25, 0.7, { n: 20, co: BLK, m: Lt });
      for (let i = 0; i < 6; i++) { const v = 60 - i * 1.55; flat(F, [[-6.6, v - 0.35], [-6.6 + [7, 4, 5, 3.6, 5.5, 4.4][i], v - 0.35], [-6.6 + [7, 4, 5, 3.6, 5.5, 4.4][i], v + 0.35], [-6.6, v + 0.35]], 0.34, { n: 20, co: i % 2 ? GRN : W0, m: Lt }); if (i) flat(F, [[6.6 - [0, 3, 4, 2.4, 3.6, 5][i], v - 0.35], [6.6, v - 0.35], [6.6, v + 0.35], [6.6 - [0, 3, 4, 2.4, 3.6, 5][i], v + 0.35]], 0.34, { n: 20, co: i % 2 ? CYA : GRN, m: Lt }); }
      for (const q of [1, -1]) for (let i = 0; i < 6; i++) btn(F, q * 9.2, 59.8 - i * 1.6, 1.8, 1, 20); for (let j = 0; j < 5; j++) for (let i = 0; i < 9; i++) if (!(j === 0 && i > 6)) plate(F, -9.4 + i * 2.15, 48.6 - j * 2.05, -7.8 + i * 2.15, 50 - j * 2.05, 0, 0.45, 0.25, { n: 20, co: i < 3 && j > 1 ? '#8C999F' : '#6B7A84' }, 1); }
    plate(P1, -24, 32.6, 24, 38, 0, 0.8, 0.8, { n: 16, co: SUB }); { const F = frame([0, PY + 1.3, 0], [1, 0, 0], [0, 0, -1]); knob(F, -21, 35.3, 1.2, 1.6, 16); knob(F, 21, 35.3, 1.2, 1.6, 16); for (let i = 0; i < 12; i++) btn(F, -16 + i * 2.9, 35.3, 2.2, 1.9, 16, i === 4 ? GRN : 0); }
    // radio and audio panels on both sides of the thrust levers
    for (const s of [1, -1]) { plate(P1, s * 20 - 5.4, 5, s * 20 + 5.4, 18, 0, 0.8, 0.8, { n: 21, co: SUB }); plate(P1, s * 20 - 5.4, 19, s * 20 + 5.4, 31.6, 0, 0.8, 0.8, { n: 21, co: SUB }); const F = frame([s * 20, PY + 1.3, 0], [1, 0, 0], [0, 0, -1]); plate(F, -4.7, 27.6, 4.7, 30.4, 0, 0.2, 0.4, { n: 21, co: BLK, m: Lt }, 1); for (const u of [-4.2, 0.5]) for (let i = 0; i < 4; i++) flat(F, [[u + i, 28.3], [u + i + 0.7, 28.3], [u + i + 0.7, 29.8], [u + i, 29.8]], 0.3, { n: 21, co: '#F2A33E', m: Lt }); for (let i = 0; i < 4; i++) btn(F, -3.6 + i * 2.4, 25.6, 1.9, 1.5, 21, i ? 0 : GRN); knob(F, 1.8, 22, 1.6, 2, 21); btn(F, -3, 22, 2, 1.6, 21); for (let j = 0; j < 3; j++) for (let i = 0; i < 4; i++) { const u = -3.7 + i * 2.45, v = 15.8 - j * 3.9; if (j === 0) btn(F, u, v, 1.9, 1.7, 21, i === 1 ? GRN : 0); else lathe(F, u, v, [[0.8, 0], [0.8, 1.1], [0.5, 1.4]], { n: 21, co: '#C9D3DA' }, 12); } }
    // the thrust levers on their curved quadrant, a trim wheel on each side of it
    { const m = 18, prof = Array.from({ length: m + 1 }, (_, i) => { const t = i / m * PI; return [-18 + 12.5 * Math.cos(t), PY + 0.4 + 5 * Math.sin(t)]; });
      cushion(prof, -8.6, 8.6, 0.8, { n: 17, co: '#46545E' });
      const top = (z) => PY + 0.4 + 5 * Math.sqrt(Math.max(0, 1 - Math.pow((z + 18) / 12.5, 2)));
      for (const s of [1, -1]) {
        for (let i = 3; i < m - 3; i++) { const a = prof[i], b = prof[i + 1]; G([[s * 3.6 - 0.7, a[1] + 0.12, a[0]], [s * 3.6 + 0.7, a[1] + 0.12, a[0]], [s * 3.6 + 0.7, b[1] + 0.12, b[0]], [s * 3.6 - 0.7, b[1] + 0.12, b[0]]], { n: 17, co: '#0F1519' }, [0, 1, 0]); }
        const z0 = -21, p = [s * 3.6, top(z0) - 0.6, z0]; pipe([p, [s * 3.6, p[1] + 6, z0 - 1.6], [s * 3.6, p[1] + 11.4, z0 - 2]], 0.75, { n: 17, co: '#B9C3C8', m: MAT.metal }, 10);
        const F = frame([s * 3.9, p[1] + 13.2, z0 - 2], [1, 0, 0], [0, 0.25, -1]); rbox(F, -3, -2.2, 3, 2.2, -2.1, 2.1, 1.7, { n: 17, co: '#DDE3E6' }, 3); rbox(F, -1.3, 2.4, 1.3, 4.6, -3.4, 0.4, 0.6, { n: 17, co: '#C0473A' }, 2);
        // the trim wheel, half sunk into the pedestal
        const w = frame([s * 11.8, PY + 0.4, -18], [0, 0, 1], [0, 1, 0]), N = 40, rr = 8.6; for (let i = 0; i < N; i++) { const a = i / N * PI, b = (i + 1) / N * PI, P = (t, r, h) => w.at(r * Math.cos(t), r * Math.sin(t) * 0.8, h); const co = Math.floor(i / 4) % 2 ? '#DDE3E6' : '#1A2228'; G([P(a, rr, -1.1), P(b, rr, -1.1), P(b, rr, 1.1), P(a, rr, 1.1)], { n: 30, co }, null, w.at(0, 0, 0)); for (const h of [-1.1, 1.1]) G([P(a, rr, h), P(b, rr, h), P(b, 0.01, h), P(a, 0.01, h)], { n: 30, co: '#2E3940' }, null, w.at(0, 1, 0)); }
      } }
    // speed brake lever, engine switches, flap lever
    const gate = (u, v0, v1, n) => { plate(P1, u - 5, v0, u + 5, v1, 0, 0.9, 0.9, { n, co: SUB }); plate(P1, u - 0.8, v0 + 1.6, u + 0.8, v1 - 1.6, 0.9, 1, 0.6, { n, co: '#0A0F13' }, 2); for (let i = 0; i < 5; i++) flat(P1, [[u + 1.8, v0 + 3 + i * (v1 - v0 - 6) / 4 - 0.15], [u + 3.6, v0 + 3 + i * (v1 - v0 - 6) / 4 - 0.15], [u + 3.6, v0 + 3 + i * (v1 - v0 - 6) / 4 + 0.15], [u + 1.8, v0 + 3 + i * (v1 - v0 - 6) / 4 + 0.15]], 1, { n, co: LEG }); };
    gate(-19, -20, 3, 18); gate(19, -20, 3, 19);
    { const q = (u, v, h) => P1.at(u, v, h); pipe([q(-19, -1.4, 0.6), q(-19, -1.4, 5.4)], 0.6, { n: 18, co: '#C9D3DA', m: MAT.metal }, 10); rbox(frame(q(-19, -1.4, 6.4), [1, 0, 0], [0, 0, -1]), -3.2, -1.2, 3.2, 1.2, -1.2, 1.2, 0.9, { n: 18, co: '#E9ECEE' }, 3);
      pipe([q(19, -1.4, 0.6), q(19, -1.4, 5.4)], 0.6, { n: 19, co: '#C9D3DA', m: MAT.metal }, 10); rbox(frame(q(19, -1.4, 6.6), [1, 0, 0], [0, 0, -1]), -3.4, -0.8, 3.4, 0.8, -1.8, 1.8, 0.7, { n: 19, co: '#E9ECEE' }, 3); }
    plate(P1, -12.4, -20, 12.4, 3, 0, 0.8, 1, { n: 26, co: SUB }); { const F = frame([0, PY + 1.3, 0], [1, 0, 0], [0, 0, -1]); for (const u of [-6.4, 6.4]) { plate(F, u - 2.6, -7, u + 2.6, 0.6, 0, 0.4, 0.6, { n: 26, co: '#141B20' }, 2); pipe([F.at(u, -4, 0.3), F.at(u, -2.6, 3.2)], 0.55, { n: 26, co: '#C9D3DA', m: MAT.metal }, 10); rbox(frame(F.at(u, -2.3, 3.9), [1, 0, 0], [0, 0, -1]), -1.3, -0.8, 1.3, 0.8, -0.9, 0.9, 0.6, { n: 26, co: '#E9ECEE' }, 2); flat(F, [[u - 1.4, 1.4], [u + 1.4, 1.4], [u + 1.4, 2], [u - 1.4, 2]], 0.08, { n: 26, co: AMB, m: Lt }); } lathe(F, 0, -14, [[4, 0], [4, 0.5], [2.6, 0.7], [2.6, 2.4], [2.1, 2.9]], { n: 26, co: '#8E9CA5' }, 28); flat(F, [[-0.3, -14], [0.3, -14], [0.3, -11.7], [-0.3, -11.7]], 2.98, { n: 26, co: '#20292F' }); }
    // the back of the pedestal: rudder trim, parking brake, transponder and a small printer
    plate(P1, -24, -30.5, -1, -21.4, 0, 0.8, 0.8, { n: 16, co: SUB }); plate(P1, 1, -30.5, 24, -21.4, 0, 0.8, 0.8, { n: 21, co: SUB }); plate(P1, -24, -42, 24, -31.6, 0, 0.8, 0.8, { n: 16, co: '#4A5C67' });
    { const F = frame([0, PY + 1.3, 0], [1, 0, 0], [0, 0, -1]); knob(F, -18, -26, 1.9, 2.4, 16); rbox(F, -10.4, -27.4, -4.4, -24.6, 0, 1.9, 0.8, { n: 16, co: '#C0473A' }, 2); plate(F, 3.4, -26, 11.6, -23.2, 0, 0.2, 0.3, { n: 21, co: BLK, m: Lt }, 1); for (let i = 0; i < 4; i++) flat(F, [[4.2 + i * 1.8, -25.5], [5.3 + i * 1.8, -25.5], [5.3 + i * 1.8, -23.7], [4.2 + i * 1.8, -23.7]], 0.3, { n: 21, co: GRN, m: Lt }); for (let i = 0; i < 4; i++) btn(F, 14.4 + i * 2.4, -24.6, 1.9, 1.7, 21); knob(F, 18, -28.2, 1, 1.4, 21); plate(F, -14, -38.6, 14, -34.4, 0, 0.15, 0.4, { n: 16, co: '#1A2228' }, 1); flat(F, [[-11, -36.8], [11, -36.8], [11, -41], [-11, -41]], 0.28, { n: 16, co: '#F3F0E8' }); }

    // ---- the seats, with cushions, armrests and harness, on rails in the floor
    for (const s of [1, -1]) {
      const x = 55 * s, o = { n: 24, co: FAB }, fr = { n: 24, co: '#4B5A64' }, F = frame([x, FY, 0], [1, 0, 0], [0, 0, -1]);
      for (const u of [-13, 13]) rbox(F, u - 1.6, -46, u + 1.6, 26, 0, 1.6, 0.5, { n: 24, co: '#9AA5AB', m: MAT.metal }, 1);
      rbox(F, -16, -20, 16, 20, 1.8, 7, 2, fr); lathe(F, 0, 0, [[11, 7], [9, 10], [8, 14], [8, 25], [12, 28]], fr, 30); rbox(F, -20, -21, 20, 22, 27, 31.4, 2, fr);
      cushion(soft([[-25, -42], [-24, -35.4], [-14, -33.6], [14, -36], [19, -37], [19, -43]], 4, 5), x - 22, x + 22, 3.4, o);
      for (const u of [-1, 1]) cushion(soft([[-22, -40], [-19, -33.6], [12, -34], [16, -38], [14, -42], [-18, -42]], 4, 5), x + u * 19.5 - 4, x + u * 19.5 + 4, 2.6, { n: 24, co: FAB2 });
      const bk = (d0, d1, y0, y1) => soft([[19 + (y0 + 36) * 0.2 - d0, y0], [19 + (y1 + 36) * 0.2 - d0, y1], [19 + (y1 + 36) * 0.2 + d1, y1], [19 + (y0 + 36) * 0.2 + d1, y0]], 5, 6);
      cushion(bk(0, 8, -36, 28), x - 21, x + 21, 3.6, o); for (const u of [-1, 1]) cushion(bk(2.6, 5, -28, 20), x + u * 19 - 3.6, x + u * 19 + 3.6, 2.6, { n: 24, co: FAB2 }); cushion(bk(-6, 10.5, -34, 22), x - 17, x + 17, 2, fr);
      cushion(bk(-0.5, 7.5, 32, 50), x - 12, x + 12, 3.4, { n: 24, co: FAB2 }); for (const u of [-6, 6]) pipe([[x + u, 26, 19 + 62 * 0.2 + 4], [x + u, 36, 19 + 72 * 0.2 + 4]], 0.8, { n: 24, co: '#C9D3DA', m: MAT.metal }, 10);
      for (const u of [-1, 1]) { const ax = x + u * 25.6; cushion(soft([[-13, -14.6], [-14, -11.6], [18, -10.6], [22, -14.6]], 2, 5), ax - 2.6, ax + 2.6, 1.6, { n: 24, co: '#2A353D' }); pipe([[x + u * 20.4, -13.4, 26.5], [ax, -13.4, 24], [ax, -13.4, 19]], 1.2, fr, 10); }
      // the harness: two straps over the back, two across the seat, one buckle
      const zb = (y) => 19 + (y + 36) * 0.2 - 0.5, strap = (pts, w) => { for (let i = 1; i < pts.length; i++) { const [a, na] = pts[i - 1], [b, nb] = pts[i], sd = (p, q, n) => { const t = norm(cross(sub(b, a), n)); return [plus(p, t, w), plus(p, t, -w)]; }, A0 = sd(a, b, na), B0 = sd(b, a, nb); G([A0[0], A0[1], B0[1], B0[0]], { n: 24, co: '#C9B88A' }, na); } };
      const nb = norm([0, 0.2, -1]); for (const u of [-1, 1]) { strap([26, 18, 8, -2, -12, -20, -26].map((y, i) => [[x + u * lerp(8, 2.2, Math.min(1, i / 5)), y, zb(y) - 0.2], nb]), 2.1); strap([[17.5, -32.9], [12, -32.8], [3.4, -31.9]].map(([d, y]) => [[x + u * d, y, 6], [0, 1, 0]]), 2.1); }
      lathe(frame([x, -32.4, 6], [1, 0, 0], [0, 0, -1]), 0, 0, [[3.2, 0], [3.2, 1.2], [2.4, 1.8]], { n: 24, co: '#C0473A' }, 24);
      // the rudder pedals ahead of the seat, hung from under the panel
      for (const u of [-10, 10]) { const P0 = frame([x + u, -56, -90], [1, 0, 0], [0, 0.94, -0.34]); rbox(P0, -5, -8, 5, 8, -1.2, 1.2, 1, { n: 15, co: '#8E9CA5', m: MAT.metal }); for (let i = -2; i <= 2; i++) plate(P0, -4, i * 2.8 - 0.6, 4, i * 2.8 + 0.6, 1.2, 1.6, 0.4, { n: 15, co: '#1A2228' }, 1); pipe([P0.at(0, 5, -1), [x + u, -40, -98], [x + u, -26, -99]], 1.3, { n: 15, co: '#59666F', m: MAT.metal }, 10); }
      pipe([[x - 16, -26, -99], [x + 16, -26, -99]], 1.5, { n: 15, co: '#59666F', m: MAT.metal }, 10);
    }

    // ---- the side consoles, cut to the wall, with the sidestick, tiller, oxygen mask box and a tablet
    const CY = -20;
    for (const s of [1, -1]) {
      const R = []; for (let z = -66; z <= 66; z += 6) { const e = z === -66 || z === 66 ? 1 : 0, w = (y) => wall(z, y) - 1; R.push([[87 + e, FY], [87 + e, -50], [87 + e, CY - 2.4], [87.7 + e, CY - 0.7 - e], [89.4 + e, CY - e], [lerp(90, w(CY), 0.5), CY - e], [w(CY) - e, CY - e], [w(-34) - e, -34], [w(-48) - e, -48], [w(-62) - e, -62], [w(FY) - e, FY]].map(([x, y]) => [x * s, y, z])); }
      loft(R, { n: 0, co: CONS }, true);
      const F = frame([s * 98, CY, -24], [1, 0, 0], [0, 0, -1]);
      plate(F, -8.6, -15, 8.6, 12, 0, 0.7, 2.4, { n: 14, co: SUB }); lathe(F, 0, 0, [[5.4, 0.7], [5, 1.5], [3.9, 2.2], [4, 2.8], [2.9, 3.4], [3, 4], [1.9, 4.8], [1.5, 6]], { n: 14, co: '#141B20' }, 24);
      const g = (h, v, u) => F.at(-s * (u || 0), v, h); pipe([g(5, 0), g(8, 0.3), g(12, 0.9), g(16, 2.2), g(19.4, 4.4)], (t) => 1.6 + 0.75 * Math.sin(Math.min(1, t * 1.25) * PI) + (t > 0.7 ? (t - 0.7) * 1.6 : 0), { n: 14, co: '#2A343B' }, 18); lathe(frame(g(19.6, 3.4), [1, 0, 0], norm([0, 0.5, -1])), 0, 0, [[0.9, 0], [0.9, 1.3], [0.6, 1.6]], { n: 14, co: '#D0453A' }, 14); rbox(frame(g(16.2, 4.6), [1, 0, 0], [0, 0, -1]), -0.7, -0.7, 0.7, 0.9, -1.1, 1.1, 0.5, { n: 14, co: '#4B5A64' }, 2);
      // a soft armrest beside the seat, behind the stick
      cushion(soft([[-6, CY + 0.2], [-5, CY + 4.4], [18, CY + 5.2], [20, CY + 0.2]], 2.4, 5), Math.min(s * 91, s * 105), Math.max(s * 91, s * 105), 2.2, { n: 0, co: FAB2 });
      lathe(frame([s * 110, CY, -52], [1, 0, 0], [0, 0, -1]), 0, 0, [[7, 0], [7, 0.5], [2, 0.8], [2, 2.4], [5.8, 2.5], [6.3, 3.1], [5.8, 3.8], [1.4, 4.2]], { n: 22, co: '#39454E' }, 32); lathe(frame([s * 110 - s * 3.8, CY + 3.8, -54.6], [1, 0, 0], [0, 0, -1]), 0, 0, [[0.7, 0], [0.7, 1.8], [1.5, 2.4], [1.7, 3.6], [1.1, 4.6]], { n: 22, co: '#E9ECEE' }, 16);
      const B = frame([s * 122, CY, 34], [1, 0, 0], [0, 0, -1]); rbox(B, -13, -12, 13, 12, 0, 7, 1.6, { n: 28, co: '#5B6972' }, 3); plate(B, -11, -10, -0.4, 10, 7, 7.5, 0.8, { n: 28, co: '#8C999F' }); plate(B, 0.4, -10, 11, 10, 7, 7.5, 0.8, { n: 28, co: '#8C999F' }); plate(B, -3.4, -2.4, 3.4, 2.4, 7.5, 8, 0.7, { n: 28, co: '#D0453A' }); flat(B, [[-9.6, 6.6], [-3, 6.6], [-3, 7.6], [-9.6, 7.6]], 7.6, { n: 28, co: GRN, m: Lt });
      // the tablet on an arm, turned towards the pilot
      const E = frame([s * 124, 4, -44], norm([0.62, 0, 0.78 * s]), norm([-0.18 * s, 0.97, -0.14]));
      pipe([[s * 130, CY - 0.4, -50], [s * 130, -10, -50.4], E.at(0, -2, -1)], 1.1, { n: 23, co: '#39454E', m: MAT.metal }, 12); lathe(frame([s * 130, CY, -50], [1, 0, 0], [0, 0, -1]), 0, 0, [[3.4, 0], [3.4, 0.8], [2, 1.4]], { n: 23, co: '#39454E' }, 18);
      rbox(E, -13, -9.4, 13, 9.4, -0.9, 0.7, 0.8, { n: 23, co: '#1A2228' }, 3); plate(E, -11.8, -8.2, 11.8, 8.2, 0.7, 0.85, 0.5, { n: 23, co: '#EEF3F2', m: Lt }, 2);
      { const l = (a, b, c, d, w, co, h) => { const n = Math.hypot(c - a, d - b), x = -(d - b) / n * w / 2, y = (c - a) / n * w / 2; flat(E, [[a + x, b + y], [c + x, d + y], [c - x, d - y], [a - x, b - y]], 0.95 + h * 0.08, { n: 23, co, m: Lt }); }; l(-11, 7.2, 11, 7.2, 1.2, '#2F6FA0', 0); l(-8, -6, 7, 3.6, 1.5, '#8C999F', 0); l(-9.4, -2.6, 6, 5, 0.6, '#C9B88A', 0); l(-3, -7, -5.4, -1, 0.6, '#C9B88A', 1); l(3, -7, 1, 0.2, 0.6, '#C9B88A', 1); l(-7, -5.4, 6, 3, 0.18, '#FFFFFF', 2); l(6, -5, 10, -5, 2.6, '#C9D3DA', 0); }
    }

    const sX = (n, x, y, z) => [x, y, z].map((v, i) => v * KS * (i === 1 ? -1 : 1)), pt = (p) => [p[0] * KS, -p[1] * KS, p[2] * KS], wp = (i, s) => pt(S(WIN[i].c[0], WIN[i].c[1] * s, -2));
    return done({ 1: wp(0, 1), 2: wp(1, 1), 3: pt(plus(S(...ahead(36, 53)), [-72, 0, 0])), 4: pt(OH.at(22, 20, 2)), 5: sX(5, 0, 66, -70), 6: sX(6, 78, 26, -62), 7: pt(F1.at(0, 2, 2)), 8: sX(8, -36, 25, -60), 9: pt(MF.at(-66.5, 6, 3)), 10: pt(MF.at(-44.5, 6, 3)), 11: pt(MF.at(0, 9, 3)), 12: pt(MF.at(-22.5, 8, 3)),
      13: pt(MF.at(22.5, -0.6, 12)), 14: sX(14, -98, -2, -28), 15: sX(15, -45, -54, -87), 16: sX(16, 27.6, -48, 10), 17: sX(17, 3.6, -5, -23), 18: sX(18, -19, -16, 1.4), 19: sX(19, 19, -16, 1.4), 20: sX(20, -13, -21, -56), 21: sX(21, 20, -21, -24), 22: sX(22, -110, -14, -54), 23: sX(23, -124, 5, -42),
      24: sX(24, 55, 16, 30), 25: pt(MF.at(0, -13, 3)), 26: sX(26, 0, -19, 14), 27: sX(27, -55, -13, -52), 28: sX(28, 122, -11, 34), 29: pt(O1.at(0, -25, 4)), 30: sX(30, 12, -15, -18) },
    { home: { yaw: -0.5, pitch: 0.24 }, D: 2600, fw: 1250, fh: 1010, narrow: { yaw: -0.35, pitch: 0.24, fw: 1040, fh: 1010 } }, [0, -14, -70]);
  }

  // ---------------- drawing: WebGL with a depth buffer, numbers and the part name on a 2D canvas above it
  // the business jet: the regional jet's layout, smaller, with oval windows, an airstair door, a lounge cabin and a
  // satellite antenna dome on top of the T-tail
  function bizjet() {
    const LE = (d) => 575 - (d - 13) * 0.5, TE = (d) => 525 - (d - 13) * 0.22, k = 2.335, conv = (x) => 640 - (575 - x) * k, Z = (d) => d * k;
    const W1 = [0, 10, 90];
    return aircraft({
      p: { radome: 1, deck: 2, pitot: 27, cabin: 5, fus: 10, eng: 17, pylon: 18, rev: 19, noz: 17, fin: 22, rud: 23, apu: 24, ant: 28 },
      fus: [[121, 223.2, 234.3], [126, 221.7, 235.1], [135, 219.4, 236.5], [150, 216.3, 239], [170, 213.2, 242.5], [200, 210.1, 248], [230, 208.5, 253.5], [260, 208, 258.7],
        [300, 208, 264.7], [360, 208, 270], [780, 208, 270], [800, 208.4, 270], [820, 209.9, 270], [840, 212.7, 269.9], [860, 217.3, 269.5], [875, 222.3, 268.6],
        [890, 229.2, 266.8], [900, 235.2, 264.9], [906, 239.6, 263], [910, 243.7, 260.5], [912, 246.7, 258.3]],
      hw: 30, radome: 897, cut: [124, 897],
      // big oval cabin windows, one by each seat
      win: { n: 4, xs: [554, 586, 618, 650, 682, 714, 746], y0: 224, y1: 240, w: 12, oval: true },
      // the airstair door at the front on the left, and an overwing exit on each side
      doors: [[3, 800, 822, 214, 262, 'l'], [9, 532, 546, 220, 240, 'b']],
      ck: [848, 870, 890], dkY: 252,
      decks: [{ n: 5, floor: { x0: 380, x1: 842, y: 258 }, seats: { x0: 580, x1: 700, pitch: 36, h: 22, blocks: [[7, 24], [-24, -7]] } }],
      // the galley by the door, a sofa, the toilet and the baggage compartment at the back, the APU in the tail cone
      boxes: [[6, 768, 794, 224, 258, -22, -4, BOX], [5, 484, 534, 246, 258, -24, -10, SEAT], [5, 484, 534, 234, 246, -24, -20, SEATB],
        [7, 440, 466, 222, 258, -22, 4, '#C9D3DA'], [8, 382, 436, 228, 258, -20, 20, HOLDC], [24, 128, 158, 223, 230, -4, 4, '#6C7A84'],
        [2, 874, 880, 232, 246, -16, 16, DARK], [2, 856, 866, 236, 252, 4, 14, SEAT], [2, 856, 866, 236, 252, -14, -4, SEAT]],
      bh: { x: 372, n: 8 },
      // the wing-to-body fairing, and the satellite antenna dome on top of the fin
      fair: [{ n: 10, z: 0, st: [[470, 262, 266, 20], [486, 262, 278, 30], [520, 262, 283, 33], [600, 262, 283, 33], [626, 262, 278, 30], [640, 262, 266, 20]] },
        { n: 28, z: 0, st: [[152, 85, 91, 1], [160, 80.5, 91, 4.5], [176, 78.5, 91, 6], [192, 80.5, 91, 4.5], [200, 85, 91, 1]] }],
      wing: { st: planform([13, 145], LE, TE, conv, k, [30, 339, 266, 247], [9, 3.5]), br: [15, 30, 80, 85, 90, 118, 140].map(Z), tank: { z0: Z(15), z1: Z(118), n: 13 }, tip: { n: 11, co: WINGC },
        part: (z, u, up, sg) => {
          if (u > 0.76) return span(Z(15), Z(85), z) ? { n: 14, co: SURF } : span(Z(90), Z(140), z) ? { n: 16, co: SURF } : { n: 11, co: up ? WINGC : WINGL };
          if (up && u > 0.6 && span(Z(30), Z(80), z)) return { n: 15, co: SURF2 };
          return { n: 11, co: up ? WINGC : WINGL, tag: up && sg > 0 && u > 0.12 && u < 0.6 && span(Z(15), Z(118), z) ? 1 : 0 };
        } },
      winglet: { n: 12, z: 339, pts: [[486, 247], [462, 214], [452, 214], [458, 247]] },
      // the two engines on the sides of the rear fuselage, on short stub pylons
      fans: [{ y: 210, z: 58, body: [[258, 6], [268, 12], [290, 16], [340, 17.5], [384, 18], [390, 18]], rev: 340, noz: [[242, 3.5], [258, 6]], plug: [[230, 0.5], [242, 2.5]], fan: 15.5,
        spin: [[386, 5], [393, 0.5]], pbox: [302, 354, 212, 222, 14, 44] }],
      fin: { fin: [[290, 210], [196, 96], [172, 96], [166, 214]], rud: [[172, 96], [158, 96], [138, 222], [166, 214]], hw: 3.5, co: '#1C3A4F', rco: '#2C5068' },
      // the T-tail on top of the fin
      stab: { st: [[0, 214, 150, 92, 4], [112, 152, 120, 89, 2]], tip: { n: 20, co: WINGC }, part: (z, u, up) => (u > 0.68 ? { n: 21, co: SURF } : { n: 20, co: up ? WINGC : WINGL }) },
      gear: [{ n: 25, mirror: true, x: [560], y: 302, r: 13, w: 7, zs: [46, 58], strut: [557, 563, 264, 302, 52] }, { n: 26, x: [853], y: 304, r: 10, w: 6, zs: [-6, 6], strut: [850, 856, 268, 304, 0] }],
      lights: [[29, 600, 204, 0, RED], [29, 720, 273, 0, RED], [30, 486, 246, 342, GREEN, 11], [30, 486, 246, -342, RED, 11], [30, 122, 228, 0, WHITE, 24]],
      ant: [[[640, 208], [646, 194], [651, 194], [648, 208]], [[760, 270], [764, 279], [768, 279], [766, 270]]],
      pitot: [876, 892, 246],
      anch: { 1: [912, 252, 10], 2: [870, 224, 22], 3: [811, 236, 32], 4: [656, 232, 32], 5: [640, 248, 0], 6: [781, 240, 0], 7: [453, 240, 0], 8: [408, 240, 0],
        9: [539, 230, 32], 10: [720, 210, 14], 11: [530, 258, 200], 12: [462, 228, 339], 13: [540, 262, 110], 14: [512, 264, 130], 15: [540, 259, 150], 16: [474, 252, 280],
        17: [330, 196, 76], 18: [320, 217, 34], 19: [312, 200, 76], 20: [190, 90, 70], 21: [134, 90, 80], 22: [222, 150, 0], 23: [152, 160, 0], 24: [126, 228, 0],
        25: [560, 295, 58], 26: [853, 296, 10], 27: [884, 246, 26], 28: [176, 79, 0], 29: [600, 201, 0], 30: [486, 246, 342] },
      ex: { 1: [60, 0, 0], 26: [0, -40, 0], 3: [0, 0, 30], 9: [0, 0, 30], 11: W1, 12: W1, 13: W1, 14: W1, 15: W1, 16: W1, 30: W1,
        17: [0, 0, 70], 19: [0, 0, 70], 18: [0, 0, 35], 25: [0, -45, 40], 20: [-30, 60, 50], 21: [-50, 60, 50], 22: [-40, 40, 0], 23: [-70, 40, 0],
        24: [-60, 0, 0], 28: [-40, 70, 0] },
      T: [515, 220, 0], cam: { home: { yaw: -0.62, pitch: 0.36 }, D: 2600, fw: 980, fh: 540, narrow: { yaw: -1.2, pitch: 0.45, fw: 620, fh: 660 } },
    });
  }

  // the freighter: the double-deck airliner's wing, engines, tail and fairing on a lower round fuselage with a hump
  // for the flight deck and the upper deck, no windows, a nose that swings up, and pallets on the main deck
  function freighter() {
    const LE = (d) => 560 - (d - 14) * 0.65, TE = (d) => 492 - (d - 14) * 0.295, conv = (x) => 899 - (642 - x) * 3.07, k = 3.07, Z = (d) => d * k;
    const W1 = [0, 10, 110], T1 = [-60, 0, 70], HOLD = '#E4DCC6', PAL = '#D8C9A4', NET = '#8E9CA5';
    const eng = (dx, y, z) => { const dy = y - 279, b = (l) => l.map(([x, r]) => [x + dx, r]);
      return { y, z, body: b([[504, 17], [520, 19], [548, 22], [590, 23], [600, 23]]), rev: 548 + dx, noz: b([[486, 6], [504, 9]]), plug: b([[470, 0.5], [486, 4]]), fan: 21,
        spin: b([[594, 6], [602, 0.5]]), pylon: [[598, 254], [574, 244], [518, 246], [536, 256]].map(([x, yy]) => [x + dx, yy + dy]) }; };
    // the hump over the front of the main deck: the flight deck and, behind it, the upper deck
    const H = refine([[604, 199, 236, 8], [620, 196.2, 236, 14], [650, 186.2, 236, 20], [680, 172, 236, 24], [716, 164, 236, 25], [862, 164, 236, 25],
      [880, 165.1, 236, 25], [900, 169.8, 236, 24], [920, 179.6, 236, 21], [935, 191.9, 236, 17], [946, 205.7, 236, 11], [950, 214, 236, 5]]);
    return aircraft({
      p: { radome: 1, deck: 2, cabin: 8, fus: 13, eng: 16, pylon: 17, rev: 18, noz: 19, fin: 29, rud: 30, apu: 31 },
      fus: [[61, 213.2, 226.4], [70, 210.7, 227.9], [85, 207.5, 230.6], [110, 203.8, 235.7], [150, 200, 244.8], [200, 197.6, 256.6], [230, 197, 263.4], [260, 197, 269.6],
        [320, 197, 278.6], [345, 197, 280], [870, 197, 280], [886, 199.5, 279.6], [900, 202.5, 279.4], [920, 205.5, 276.8], [935, 208, 272.3], [946, 212, 265.6],
        [952, 222, 256.3], [955.5, 235, 246]],
      ck: [888, 907, 926], ckOn: H, dkY: 203,
      hw: 41.5, radome: 937, nose: [886, 3], cut: [62, 937],
      // the side cargo door behind the wing, on the left
      doors: [[12, 236, 292, 200, 244, 'l']],
      decks: [{ n: 8, floor: { x0: 240, x1: 880, y: 246 } }],
      boxes: [
        // twelve pallets on the main deck, each with its load cut to the curve of the fuselage
        ...[...Array(12).keys()].flatMap((i) => [[9, 300 + i * 46, 340 + i * 46, 210, 244, -26, 26, PAL], [9, 302 + i * 46, 338 + i * 46, 204, 210, -19, 19, PAL]]),
        // the rollers on the floor and the orange power drive units among them
        [10, 296, 870, 244, 246.4, -32, 32, NET], ...[360, 500, 640, 780].map((x) => [10, x, x + 10, 242.5, 246, -5, 5, ORANGE]),
        // the upper deck floor, the courier seats and the crew bunks
        [6, 700, 880, 195, 197.5, -21, 21, FLOOR], ...[796, 814, 832].flatMap((x) => [[7, x, x + 9, 186, 195, 4, 16, SEAT], [7, x - 2, x + 1, 178, 186, 4, 16, SEATB]]),
        [7, 754, 786, 185, 191, -20, -4, '#C9D3DA'], [7, 754, 786, 176, 179, -20, -4, '#C9D3DA'],
        // the lower holds and their containers, the APU
        [15, 640, 826, 250, 277, -24, 24, HOLDC], [15, 296, 420, 250, 276, -24, 24, HOLDC],
        ...[0, 1, 2, 3, 4].map((i) => [15, 646 + i * 36, 676 + i * 36, 253, 274, -16, 16, HOLD]), ...[0, 1, 2].map((i) => [15, 302 + i * 38, 332 + i * 38, 253, 273, -16, 16, HOLD]),
        [31, 58, 88, 214, 222, -4, 4, '#6C7A84'],
        // the flight deck: its floor, the instrument panel and the two seats
        [2, 868, 932, 196, 198.5, -20, 20, FLOOR], [2, 924, 932, 180, 196, -16, 16, DARK], [2, 898, 910, 182, 196, 4, 16, SEAT], [2, 898, 910, 182, 196, -16, -4, SEAT],
        // the hinges at the top of the nose door
        [4, 884, 892, 200, 206, -14, -8, DARK], [4, 884, 892, 200, 206, 8, 14, DARK]],
      bh: { x: 207, n: 32 },
      fair: [{ n: 21, z: 0, peel: true, st: [[420, 262, 276, 30], [440, 262, 288, 52], [480, 262, 293, 62], [620, 262, 293, 62], [656, 262, 288, 52], [672, 262, 276, 30]] },
        { n: 13, z: 0, hull: true, co: SKIN, st: H }],
      wing: { st: planform([10, 160], LE, TE, conv, k, [44, 491, 262, 220], [16, 5]), br: [16, 20, 22, 44, 56, 104, 108, 140, 156].map(Z), tank: { z0: Z(16), z1: Z(140), n: 26 }, tip: { n: 14, co: WINGC },
        part: (z, u, up, sg) => {
          if (u < 0.12) return span(Z(20), Z(44), z) || span(Z(56), Z(156), z) ? { n: 22, co: SURF } : { n: 14, co: WINGC };
          if (u > 0.76) return span(Z(16), Z(104), z) ? { n: 23, co: SURF } : span(Z(108), Z(156), z) ? { n: 24, co: SURF } : { n: 14, co: up ? WINGC : WINGL };
          if (up && u > 0.6 && span(Z(22), Z(104), z)) return { n: 25, co: SURF2 };
          return { n: 14, co: up ? WINGC : WINGL, tag: up && sg > 0 && u > 0.12 && u < 0.6 && span(Z(16), Z(140), z) ? 1 : 0 };
        } },
      winglet: { n: 14, z: 491, pts: [[364, 221], [348, 203], [339, 203], [333, 222], [337, 232], [356, 231]] },
      fans: [eng(22, 283, 147), eng(-50, 271, 270)],
      fin: { fin: [[284, 199], [144, 40], [132, 41], [140, 205]], rud: [[132, 41], [106, 40], [108, 208], [140, 205]], hw: 6, co: '#1C3A4F', rco: '#2C5068' },
      stab: { st: [[0, 214, 126, 214, 6], [24, 210, 124, 213, 6], [184, 112, 84, 200, 2]], tip: { n: 27, co: WINGC }, part: (z, u, up) => (u > 0.68 ? { n: 28, co: SURF } : { n: 27, co: up ? WINGC : WINGL }) },
      // two body gears and two wing gears, four wheels each, and the nose gear
      ftf: [[23, Z(36)], [23, Z(64)], [23, Z(92)], [24, Z(126)]],
      gear: [{ n: 20, mirror: true, x: [458, 482], y: 304, r: 10, w: 7, zs: [53, 71], strut: [467, 473, 276, 300, 62], beam: [448, 492, 295, 299] },
        { n: 20, mirror: true, x: [574, 598], y: 304, r: 10, w: 7, zs: [91, 109], strut: [583, 589, 258, 300, 100], beam: [564, 608, 295, 299] },
        { n: 5, x: [873], y: 306, r: 9, w: 6, zs: [-6, 6], strut: [870, 876, 276, 306, 0] }],
      lights: [[33, 520, 194, 0, RED], [33, 700, 283, 0, RED], [34, 352, 221, 494, GREEN, 14], [34, 352, 221, -494, RED, 14], [34, 58, 219, 0, WHITE, 31]],
      ant: [],
      extra: ({ port, door, rod }) => {
        // the upper deck windows and the crew door
        for (const sg of [1, -1]) {
          for (const x of [760, 790, 820]) port(H, 6, x, 175, x + 5, 184.5, sg);
        }
        door(H, 6, 847, 863, 169.5, 194, 1);
        // the 9 g barrier net across the front of the main deck
        for (const z of [-28, -14, 0, 14, 28]) rod([872, 200, z], [872, 246, z], 0.8, { n: 11, co: NET }, 4);
        for (const y of [206, 216, 226, 236]) rod([872, y, -30], [872, y, 30], 0.8, { n: 11, co: NET }, 4);
      },
      anch: { 1: [953, 238, 12], 2: [905, 178, 20], 3: [915, 250, 36], 4: [888, 203, 0], 5: [873, 296, 8], 6: [790, 194, 0], 7: [810, 186, 10], 8: [450, 230, 0],
        9: [660, 214, 0], 10: [760, 245, 0], 11: [872, 224, 0], 12: [264, 214, 36], 13: [480, 199, 30], 14: [372, 224, 420], 15: [730, 264, 0], 16: [612, 283, 170],
        17: [575, 258, 147], 18: [545, 283, 170], 19: [492, 283, 154], 20: [586, 304, 100], 21: [650, 290, 40], 22: [522, 243, 230], 23: [412, 252, 150], 24: [345, 228, 400],
        25: [440, 241, 200], 26: [439, 234, 300], 27: [160, 208, 100], 28: [110, 204, 110], 29: [200, 120, 0], 30: [118, 110, 0], 31: [70, 218, 0], 32: [207, 230, 0],
        33: [520, 192, 0], 34: [352, 221, 494] },
      ex: { 1: [70, 0, 0], 3: [50, 30, 0], 4: [40, 20, 0], 5: [0, -40, 0], 6: [0, 35, 0], 7: [0, 35, 0], 12: [0, 0, 30], 14: W1, 22: W1, 23: W1, 24: W1, 25: W1, 26: W1, 34: W1,
        16: [40, -40, 110], 18: [0, -40, 110], 19: [-40, -40, 110], 17: [0, -15, 110], 20: [0, -45, 40], 21: [0, -30, 0], 27: T1, 28: [-80, 0, 70], 29: [-40, 70, 0], 30: [-70, 70, 0],
        31: [-60, 0, 0], 15: [0, -20, 0] },
      T: [505, 228, 0], cam: { home: { yaw: -0.62, pitch: 0.36 }, D: 2600, fw: 1150, fh: 640, narrow: { yaw: -1.2, pitch: 0.45, fw: 700, fh: 760 } },
    });
  }

  // the fighter: KAAN. A body with a sharp edge along each side (S.sect): a small rounded spine and canopy on top, wide
  // sloping shoulders, and flat sides that lean in to a flat belly; slanted intakes beside the nose, a clipped wing, two
  // fins leaning outward and an all-moving tailplane. It is about flying: no weapons, the belly bays are empty.
  function fighter() {
    const BODY = '#C9D1D6', BODY2 = '#B2BDC4', W1 = [0, 10, 90], LINE = '#6C7A84';
    // the section at x: [x, height of the side edge, height of the shoulder, its half-width, half-width of the belly]
    const SC = refine([[72, 205, 194, 44, 34], [150, 205, 192, 46, 38], [200, 205, 187, 56, 52], [300, 205, 184, 58, 68], [440, 205, 181, 50, 69], [556, 205, 177, 41, 69], [604, 205.5, 175, 36, 68],
      [622, 205.7, 174.4, 34, 46], [650, 206, 174, 31, 34], [700, 206, 174, 27, 30], [741, 206.5, 175, 24, 26], [780, 207, 177, 21, 23], [816, 207, 184, 24, 20], [860, 208, 193, 20, 14], [900, 209, 201, 13, 9], [930, 210, 206, 6, 4], [956, 211, 210.4, 1, 0.6]]);
    const FUS = refine([[150, 186, 222, 52], [170, 183.5, 228, 60], [200, 179.5, 236, 78], [226, 176.5, 241, 94], [260, 174, 244.5, 103], [345, 171.5, 247.5, 106], [440, 168, 249, 106], [500, 165, 249, 106], [556, 161, 248.6, 105],
      [604, 156.5, 248.3, 99], [640, 151.5, 248, 94], [680, 144.5, 247.4, 88], [708, 140, 247, 83.5], [726, 138, 246.8, 80], [741, 137.6, 246.4, 75], [765, 142.5, 245.8, 63], [790, 157.5, 244.2, 49], [816, 176.5, 242, 41],
      [835, 181, 239.6, 36.5], [860, 187, 236, 31], [880, 191.5, 232.5, 25.8], [900, 196, 228, 20], [930, 203.5, 219, 9.8], [950, 209.8, 212.4, 1.6]]);
    const row = (T, x) => { let i = 1; while (i < T.length - 1 && T[i][0] < x) i++; const a = T[i - 1], b = T[i], u = Math.max(0, Math.min(1, (x - a[0]) / (b[0] - a[0]))); return a.map((v, j) => lerp(v, b[j], u)); };
    const sect = (x, s) => {
      const [, t, b, w] = row(FUS, x), [, ye, ys, ws, wb] = row(SC, x), y = (t + b) / 2 - s * (b - t) / 2, e = Math.max(t + 0.6, Math.min(b - 0.6, ye)), h = Math.max(t + 0.3, Math.min(e - 0.2, ys));
      if (y <= h) { const u = Math.max(0, Math.min(1, (h - y) / (h - t))); return ws / w * Math.sqrt(Math.max(0, 1 - u * u)); }
      if (y <= e) { const u = (y - h) / (e - h); return lerp(ws / w, 1, u * (0.82 + 0.18 * u)); }
      const u = (y - e) / (b - e), r = Math.max(0, (u - 0.93) / 0.07); return Math.max(0, lerp(1, wb / w, u) * Math.sqrt(Math.max(0, 1 - r * r)));
    };
    // the lines of the body's grid: 14 cells from the top to the shoulder, 9 to the side edge, 8 down the side, 5 across the belly
    const half = (x, j) => {
      const [, t, b] = row(FUS, x), [, ye, ys] = row(SC, x), e = Math.max(t + 0.6, Math.min(b - 0.6, ye)), h = Math.max(t + 0.3, Math.min(e - 0.2, ys)), c = lerp(e, b, 0.93);
      const y = j <= 5 ? b - (b - c) * (1 - Math.cos(j / 5 * PI / 2)) : j <= 13 ? lerp(c, e, (j - 5) / 8) : j <= 22 ? lerp(e, h, (j - 13) / 9) : t + (h - t) * (1 - Math.sin((j - 22) / 14 * PI / 2));
      return Math.asin(Math.max(-1, Math.min(1, ((t + b) / 2 - y) / ((b - t) / 2))));
    };
    return aircraft({
      grid: (x, k) => (k <= 36 ? half(x, k) : PI - half(x, 72 - k)), low: (k) => k < 13 || k >= 59,
      p: { radome: 1, cabin: 7, deck: 7, fus: 27, fin: 18, rud: 19, ant: 26 },
      skin: BODY, skin2: BODY2, sect, fus: FUS, hw: 110, radome: 872, cut: [150, 872],
      doors: [], decks: [],
      // inside: the radar, the fuel behind the cockpit, the two empty belly bays, the seat, the wide screen and the floor
      boxes: [[2, 852, 866, 200, 224, -11, 11, LINE], [2, 866, 871, 196, 228, -14, 14, DARK], [24, 500, 656, 170, 198, -30, 30, TANK],
        [20, 470, 630, 220, 243, 5, 33, '#59666F'], [20, 470, 630, 220, 243, -33, -5, '#59666F'],
        [5, 728, 756, 180, 186, -8, 8, DARK], [5, 718, 728, 152, 186, -8, 8, '#3A4A55'], [5, 717, 725, 146, 153, -5, 5, '#3A4A55'], [5, 744, 750, 184, 190, -3, 3, ORANGE],
        [7, 776, 784, 168, 184, -15, 15, DARK], [7, 775, 776, 170, 181, -13, 13, '#5E9FBF'], [7, 700, 806, 198, 201, -19, 19, FLOOR]],
      fair: [
        // the canopy lies just outside the body, which is dark under it
        ...[27, -27].map((z) => ({ n: 13, z, co: '#8E9CA5', ci: '#3A2B22', st: [[126, 188, 220, 16], [140, 185.5, 222.5, 18.5], [166, 183, 225, 21]] }))],
      canopy: { n: 4, pts: [[806, 0.93], [790, 0.62], [765, 0.42], [741, 0.36], [720, 0.35], [711, 0.35]] },
      wing: { st: [[100, 556, 274, 205, 4.6], [290, 384, 305, 203, 1.2]], br: [106, 200, 206, 284], tank: { z0: 106, z1: 200, n: 24 }, tip: { n: 14, co: WINGC },
        part: (z, u, up, sg) => {
          if (u < 0.12 && z > 106) return { n: 15, co: SURF };
          if (u > 0.76 && (span(106, 200, z) || span(206, 284, z))) return { n: 16, co: z < 203 ? SURF2 : SURF };
          return { n: 14, co: up ? WINGC : WINGL, tag: up && sg > 0 && span(106, 200, z) ? 1 : 0 };
        } },
      fin: { z: 62, tilt: 0.46, base: 183, fin: [[345, 183], [248, 99], [185, 99], [260, 187]], rud: [[184, 99], [160, 99], [230, 188], [259, 187]], hw: 2, co: '#1C3A4F', rco: '#2C5068' },
      stab: { st: [[78, 262, 130, 205, 3.4], [135, 215.5, 72, 204.4, 2.2], [203, 169, 84, 203.6, 1]], tip: { n: 17, co: WINGC }, part: (z, u, up) => ({ n: 17, co: up ? WINGC : WINGL }) },
      noDoors: true,
      gear: [{ n: 23, mirror: true, x: [424], y: 298, r: 18, w: 10, zs: [66], strut: [420, 427, 244, 298, 57] }, { n: 22, x: [688], y: 303, r: 13, w: 8, zs: [0], strut: [685, 691, 244, 303, 0] }],
      lights: [[25, 346, 203, 291, GREEN, 14], [25, 346, 203, -291, RED, 14], [25, 164, 102, 100, WHITE, 18]],
      ant: [[[588, 160], [596, 149], [603, 149], [604, 158]], [[664, 246], [668, 257], [674, 257], [674, 246]]],
      extra: ({ A, box, plate, rod, F, sec }) => {
        const o = (n, co, m) => ({ n, co, nl: true, m }), surfZ = (x, y) => { const q = sec(F, x); return q[2] * sect(x, ((q[0] + q[1]) / 2 - y) / ((q[1] - q[0]) / 2)); };
        // a line lying on the body between two points of the side view, on the side sg
        const seam = (n, x0, y0, x1, y1, sg, r) => rod([x0, y0, sg * (surfZ(x0, y0) + 0.2)], [x1, y1, sg * (surfZ(x1, y1) + 0.2)], r || 0.45, o(n, LINE), 3);
        for (const sg of [1, -1]) {
          // the intake: a trunk beside the nose from its slanted mouth back into the body, open at the front
          const mouth = [[752, 206.6, 45], [722, 207.4, 80], [716, 247.4, 63], [744, 247.2, 27]];
          const at = (x, k) => k === 0 ? [x, 206.6, 40] : k === 1 ? [x, 206.8, surfZ(x, 206.8) - 0.6] : k === 2 ? [x, 248, 68] : [x, 248, 24];
          const N = 7, R = [mouth]; for (let i = 1; i <= N; i++) { const u = i / N; R.push([0, 1, 2, 3].map((k) => { const x = lerp(mouth[k][0], 604, u), e = at(x, k); return k === 2 ? [x, lerp(247.4, 248.35, u), lerp(63, 68, u)] : k === 1 ? e : k === 3 ? [x, lerp(247.2, 248.35, u), lerp(27, 24, u)] : e; })); }
          const w = (q) => [q[0], q[1], q[2] * sg];
          for (let i = 1; i < R.length; i++) for (const [a, b] of [[1, 2], [2, 3]]) { const c = [(R[i][0][0] + R[i - 1][0][0]) / 2, 226, 45 * sg]; A([w(R[i - 1][a]), w(R[i - 1][b]), w(R[i][b]), w(R[i][a])], Object.assign({ ref: c }, o(9, a === 1 ? BODY2 : '#97A4AC', MAT.skin))); }
          // the duct seen through the mouth: its walls turn dark inward, with the lip round it
          const cen = mouth.reduce((s, q) => s.map((v, j) => v + q[j] / 4), [0, 0, 0]), inn = mouth.map((q) => q.map((v, j) => lerp(v, cen[j], 0.09))), back = inn.map((q) => [q[0] - 46, lerp(q[1], cen[1], 0.12), lerp(q[2], cen[2], 0.2) - 4]);
          for (let k = 0; k < 4; k++) { const j = (k + 1) % 4;
            A([w(mouth[k]), w(mouth[j]), w(inn[j]), w(inn[k])], Object.assign({ ref: w([cen[0] - 30, cen[1], cen[2]]) }, o(9, '#E2E7EA')));
            A([w(inn[k]), w(inn[j]), w(back[j]), w(back[k])], Object.assign({ ref: w([cen[0] - 20, cen[1] + (k === 0 ? -90 : k === 2 ? 90 : 0), cen[2] + (k === 1 ? 90 : k === 3 ? -90 : 0)]) }, o(9, '#3F4E59', MAT.matte))); }
          A(back.map(w), Object.assign({ ref: w([cen[0] - 80, cen[1], cen[2]]) }, o(9, '#161D22', MAT.matte)));
          // the leading-edge extension: a thin sharp lip along the edge of the body from beside the cockpit to the wing
          const L = []; for (let x = 806; x >= 556; x -= 5) L.push(x);
          for (let i = 1; i < L.length; i++) { const e = (x) => [x, row(SC, x)[1], surfZ(x, row(SC, x)[1])], a = e(L[i - 1]), b = e(L[i]), d = 3.6;
            for (const [dy, up] of [[-1.7, 1], [1.7, -1]]) A([[a[0], a[1] + dy, (a[2] - 1.5) * sg], [b[0], b[1] + dy, (b[2] - 1.5) * sg], [b[0], b[1], (b[2] + d) * sg], [a[0], a[1], (a[2] + d) * sg]], Object.assign({ ref: [a[0], a[1] + 9 * up, (a[2] - 6) * sg] }, o(10, up > 0 ? WINGC : WINGL))); }
          // an engine and its afterburner
          rod([446, 205, 30 * sg], [250, 205, 29 * sg], 18, { n: 11, co: LINE }, 12, true);
          for (const x of [430, 392, 350, 300, 262]) rod([x, 205, 29.6 * sg], [x - 5, 205, 29.6 * sg], 19, { n: 11, co: '#8E9CA5' }, 12, true);
          rod([250, 205, 29 * sg], [168, 204, 27 * sg], 16.5, { n: 12, co: '#9A7556' }, 12, true);
          // saw-tooth panel edges: across the shoulders behind the canopy, and round the bay doors in the belly
          for (let i = 0; i < 4; i++) seam(21, 676 + (i % 2 ? 11 : 0), 152 + i * 6, 676 + (i % 2 ? 0 : 11), 158 + i * 6, sg);
          { const yb = 249.1, z = (q) => q * sg, zig = (x, d) => { for (let i = 0; i < 4; i++) rod([x + (i % 2 ? d : 0), yb, z(3 + i * 8.5)], [x + (i % 2 ? 0 : d), yb, z(3 + (i + 1) * 8.5)], 0.5, o(21, LINE), 3); };
            zig(596, 11); zig(462, -11);
            A([[596, yb - 0.3, z(3)], [462, yb - 0.3, z(3)], [462, yb - 0.3, z(37)], [596, yb - 0.3, z(37)]], Object.assign({ ref: [530, 200, z(20)] }, o(20, '#98A5AD')));
            for (const q of [3, 37]) rod([596, yb, z(q)], [462, yb, z(q)], 0.4, o(20, LINE), 3); }
          // the main leg's side brace, the nose leg's doors and the main leg's door
          rod([440, 246, 48 * sg], [425, 266, 57 * sg], 2, o(23, LIP), 6); rod([424, 298, 57 * sg], [424, 298, 62 * sg], 3, o(23, LIP), 6);
          plate([[676, 246], [700, 246], [698, 268], [678, 268]], 11 * sg, 0.6, { n: 22, co: SKIN2 });
          plate([[402, 246], [446, 246], [441, 272], [407, 272]], 76 * sg, 0.7, { n: 23, co: SKIN2 });
          // the nozzle's petals and the dark, glowing inside
          for (let i = 0; i < 15; i++) { const a = i / 15 * 2 * PI, ca = Math.cos(a), sa = Math.sin(a), zc = 27 * sg; rod([126.5, 204 - 16.2 * sa, zc + 16.2 * ca], [165, 204 - 21.1 * sa, zc + 21.1 * ca], 0.8, o(13, LINE), 4); }
          for (const [x, r, co] of [[127.4, 14.4, '#1E1A18'], [127, 8, '#5B3A26']]) A(Array.from({ length: 28 }, (_, i) => { const a = i / 28 * 2 * PI; return [x, 204 - r * Math.sin(a), 27 * sg + r * Math.cos(a)]; }), { n: 13, co, nl: true, ref: [150, 204, 27 * sg] });
        }
        // the test boom, and the faceted sensor window ahead of the windscreen
        rod([948, 211, 0], [988, 211, 0], 0.9, { n: 3, co: DARK }); rod([970, 211, -3], [970, 211, 3], 0.5, { n: 3, co: DARK }, 4);
        { const q = [[826, 179.6], [834, 173.4], [846, 176.4], [849, 185]], z0 = [6, 5, 4.4, 5.6]; const G = '#C98B3A';
          for (const sg of [1, -1]) A(q.map(([x, y], i) => [x, y, z0[i] * sg]), Object.assign({ ref: [838, 184, 0] }, o(8, G)));
          for (const [i, j] of [[0, 1], [1, 2], [2, 3]]) A([[...q[i], z0[i]], [...q[j], z0[j]], [...q[j], -z0[j]], [...q[i], -z0[i]]], Object.assign({ ref: [838, 184, 0] }, o(8, G))); }
        // the pilot: a helmet with its visor, shoulders, and the stick on the right
        { const m = 24, c = [739, 158, 0], r = 7.2, P = (i, k) => { const a = i / 7 * PI, b = k / m * 2 * PI; return [c[0] + r * Math.sin(a) * Math.cos(b), c[1] - r * Math.cos(a), r * Math.sin(a) * Math.sin(b)]; };
          for (let i = 0; i < 7; i++) for (let k = 0; k < m; k++) { const vis = i >= 2 && i <= 4 && (k < 4 || k >= m - 4); A([P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1)], Object.assign({ ref: c }, o(6, vis ? '#22313C' : '#E4E9EB'))); } }
        box(730, 742, 166, 181, -10, 10, { n: 7, co: '#5B6B58', nl: true }); rod([766, 186, -13], [768, 176, -13], 1.2, { n: 7, co: DARK });
      },
      anch: { 1: [915, 214, 14], 2: [864, 210, 0], 3: [976, 211, 0], 4: [766, 146, 8], 5: [722, 160, 0], 6: [741, 156, 0], 7: [780, 174, 0], 8: [838, 177, 0], 9: [732, 228, 60], 10: [650, 206, 96],
        11: [350, 205, 30], 12: [206, 204, 28], 13: [136, 204, 40], 14: [430, 201, 180], 15: [450, 203, 214], 16: [300, 203, 240], 17: [140, 204, 150], 18: [270, 140, 82], 19: [200, 130, 86],
        20: [530, 246, 20], 21: [684, 160, 24], 22: [688, 292, 6], 23: [424, 292, 66], 24: [580, 180, 0], 25: [346, 203, 291], 26: [597, 152, 0], 27: [470, 180, 52] },
      ex: { 1: [70, 0, 0], 2: [45, 0, 0], 3: [105, 0, 0], 4: [0, 60, 0], 5: [-10, 42, 0], 6: [0, 42, 0], 7: [0, 34, 0], 8: [45, 30, 0], 9: [30, 0, 50], 10: [0, 14, 60], 11: [-30, 0, 0], 12: [-70, 0, 0], 13: [-105, 0, 0],
        14: W1, 15: W1, 16: W1, 25: W1, 17: [-60, 0, 60], 18: [-20, 55, 35], 19: [-45, 55, 35], 20: [0, -45, 0], 21: [0, 8, 0], 22: [0, -50, 0], 23: [0, -50, 30], 24: [0, 45, 0], 26: [0, 25, 0] },
      T: [505, 214, 0], cam: { home: { yaw: -0.62, pitch: 0.36 }, D: 2600, fw: 1000, fh: 560, narrow: { yaw: -1.2, pitch: 0.45, fw: 640, fh: 680 } },
    });
  }

  // the military trainer: HÜRKUŞ, 75 units to the metre, so the wing reaches 407 units out on each side (10.86 m from tip
  // to tip). A slim, tall oval body with two cockpits in line under one canopy, a low wing that rises to its winglets, a
  // five-bladed propeller, and the tailplane behind the fin. No weapons, no markings.
  function hurkus() {
    const W1 = [0, -20, 90], wy = (z) => 243 - 36 * z / 398, MATT = '#3A4650', TIP = '#E07B2A', BODY = '#F1F1ED', PIPE = '#A58A72', SEATC = '#5B6B58';
    const P0 = 2.3, pw = (x) => (x > 850 ? 2 : x > 720 ? lerp(P0, 2, (x - 720) / 130) : x < 320 ? 2 : x < 460 ? lerp(2, P0, (x - 320) / 140) : P0);
    return aircraft({
      p: { radome: 22, deck: 9, cabin: 9, fus: 22, eng: 4, prop: 1, spin: 2, fin: 23, rud: 24, ant: 28 },
      skin: BODY, skin2: '#C9D2D7', sect: (x, s) => Math.pow(Math.max(0, 1 - Math.pow(Math.abs(s), pw(x))), 1 / pw(x)),
      fus: [[139, 190, 205, 3], [170, 181, 211, 9], [215, 172, 218, 15], [300, 157, 228, 23], [380, 139, 238, 30], [440, 122, 245, 34], [475, 112.5, 249, 35.5], [520, 105, 251.5, 36], [565, 103, 252.5, 36], [610, 107.5, 252.5, 36], [650, 119, 252, 36], [690, 137, 251, 35], [727, 157, 249.5, 34], [760, 164.5, 247.5, 33], [800, 170.5, 244.5, 31], [840, 176.5, 240, 28], [870, 181.5, 235, 25], [890, 186.5, 229, 21], [896, 189, 225, 18]],
      hw: 36, radome: 745, cut: [150, 896], noDoors: true, doors: [], decks: [], boxes: [],
      canopy: { n: 8, pts: [[471, 1.3], [477, 0.811], [492, 0.423], [530, 0.327], [570, 0.272], [612, 0.249], [660, 0.311], [704, 0.481], [718, 0.687], [726, 1.05], [729, 1.3]] },
      bh: { x: 744, n: 7 },
      fair: [{ n: 3, z: 0, co: '#DDE3E6', ci: '#161D22', st: [[806, 236, 243.2, 6], [826, 230, 243.6, 11], [850, 225.5, 242.4, 13.5], [872, 222.5, 240, 14], [888, 222, 238, 13]] },
        // small fairings over the flap hinges
        ...[112, -112, 196, -196].map((z) => { const a = Math.abs(z), y = wy(a), x = 505 + 73 * (a - 48) / 350, k = a > 150 ? 0.75 : 1; return { n: 15, z, co: SURF, st: [[x - 9 * k, y + 1, y + 2, 0.4], [x - 2, y - 0.5, y + 6 * k, 2.4 * k], [x + 14 * k, y, y + 10 * k, 3.2 * k], [x + 34 * k, y + 2, y + 8.5 * k, 2.8 * k], [x + 52 * k, y + 3.5, y + 5, 0.5]] }; })],
      // the low wing goes through the body under the cockpit floors: flaps inboard, ailerons outboard, a tank in each wing
      wing: { st: [[0, 664, 505, 243, 10], [48, 664, 505, wy(48), 10], [398, 640, 578, wy(398), 3.6]], br: [36, 52, 78, 84, 232, 238, 306, 390], tank: { z0: 84, z1: 306, n: 17 }, tip: { n: 13, co: WINGC },
        part: (z, u, up, sg) => {
          if (u > 0.76 && span(52, 232, z)) return { n: 15, co: SURF, nl: true };
          if (u > 0.76 && span(238, 390, z)) return { n: 16, co: SURF2, nl: true };
          if (up && span(52, 78, z) && u > 0.12 && u < 0.6) return { n: 18, co: MATT, nl: true };
          return { n: 13, co: up ? WINGC : WINGL, nl: true, tag: up && sg > 0 && u > 0.12 && u < 0.6 && span(84, 306, z) ? 1 : 0 };
        } },
      props: [{ z: 0, y: 206, x: 906, r: 91, bl: 5, c: 8, r0: 15, spin: [[895, 18.2], [903, 17.4], [914, 13], [924, 6.6], [930, 0.5]] }],
      fin: { fin: [[213, 178], [204, 51], [217, 51], [250, 118], [266, 131], [310, 140], [358, 145], [300, 162]], rud: [[213, 176], [204, 51], [170, 52], [168, 182]], hw: 3, co: '#1C3A4F', rco: '#2C5068' },
      stab: { st: [[0, 172, 92, 191, 4.6], [155, 148, 102, 190.4, 2.8], [165, 138, 104, 190.4, 1.6]], br: [12], tip: { n: 25, co: WINGC }, part: (z, u, up) => (u > 0.68 && z < 155 ? { n: 26, co: SURF, nl: true } : { n: 25, co: up ? WINGC : WINGL, nl: true }) },
      gear: [{ n: 21, mirror: true, x: [601], y: 297, r: 19, w: 13, zs: [130] }, { n: 20, x: [796], y: 300, r: 16, w: 12, zs: [0] }],
      lights: [[29, 634, 204, 404, GREEN, 14], [29, 634, 204, -404, RED, 14], [29, 138, 197.5, 0, WHITE, 22]],
      ant: [[[446, 122], [430, 104], [423, 104], [428, 128]], [[478, 247], [466, 262], [460, 262], [464, 246]]],
      extra: ({ A, band, box, plate, rod, F, sec }) => {
        const o = (n, co, m) => ({ n, co, nl: true, m }), half = (x, y) => { const q = sec(F, x), s = ((q[0] + q[1]) / 2 - y) / ((q[1] - q[0]) / 2); return q[2] * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(s), pw(x))), 1 / pw(x)); };
        // a tube through points, with round joints
        const tube = (pts, r, q, m) => {
          m = 2 * (m || 10); const sm = 9500 + Math.round(pts[0][0] * 7 + pts[0][2] * 3), R = pts.map((c, i) => { const d = norm(sub(pts[Math.min(pts.length - 1, i + 1)], pts[Math.max(0, i - 1)])), u = norm(cross(d, Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), v = cross(d, u); return Array.from({ length: m }, (_, k) => { const a = k / m * 2 * PI; return c.map((w, j) => w + r * (Math.cos(a) * u[j] + Math.sin(a) * v[j])); }); });
          for (let i = 1; i < R.length; i++) for (let k = 0; k < m; k++) { const j = (k + 1) % m; A([R[i - 1][k], R[i - 1][j], R[i][j], R[i][k]], Object.assign({ ref: pts[i].map((w, c) => (w + pts[i - 1][c]) / 2), sm }, q)); }
          A(R[0], Object.assign({ ref: pts[1] }, q)); A(R[R.length - 1], Object.assign({ ref: pts[pts.length - 2] }, q));
        };
        const ball = (c, r, col, n) => { const m = 24, P = (i, k) => { const a = i / 10 * PI, b = k / m * 2 * PI; return [c[0] + r * Math.sin(a) * Math.cos(b), c[1] - r * Math.cos(a), c[2] + r * Math.sin(a) * Math.sin(b)]; };
          for (let i = 0; i < 10; i++) for (let k = 0; k < m; k++) A([P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1)], Object.assign({ ref: c }, o(n, col(i, k < m / 2 ? k : m - 1 - k)))); };
        // the matt dark panel in front of the canopy, and the seams round the cowling and the tail
        const top = (x) => sec(F, x)[0] + 0.01, edge = (x) => top(x) + lerp(17, 7, Math.max(0, (x - 740) / 156)), X = [895, 870, 840, 810, 780, 747];
        for (const sg of [1, -1]) band([...X.map((x) => [x, top(x)]), ...X.slice().reverse().map((x) => [x, edge(x)])], sg, 0.25, { n: 6, co: MATT, m: MAT.matte });
        for (const x of [745, 440, 300]) for (const sg of [1, -1]) { const q = sec(F, x); for (let i = 0; i < 16; i++) { const y = (k) => (q[0] + q[1]) / 2 - (q[1] - q[0]) / 2 * Math.cos(k / 16 * PI) * 0.998, a = y(i), b = y(i + 1); if (x === 745 && i < 3) continue; rod([x, a, (half(x, a) + 0.15) * sg], [x, b, (half(x, b) + 0.15) * sg], 0.32, o(22, '#7D8A93'), 3); } }
        for (const sg of [1, -1]) {
          // the exhaust pipe: out of the cowling and bent back, dark inside
          const E = Array.from({ length: 15 }, (_, i) => { const u = i / 14, v = 1 - u; return [866 * v * v * v + 3 * 868 * v * v * u + 3 * 864 * v * u * u + 842 * u * u * u, 199.5 - 2 * u, 20 * v * v * v + 3 * 46 * v * v * u + 3 * 58 * v * u * u + 57 * u * u * u]; }).map(([x, y, z]) => [x, y, z * sg]);
          tube(E, 8.6, o(5, PIPE), 12);
          rod([842.2, 197.6, 57 * sg], [841.7, 197.6, 57 * sg], 7.2, o(5, '#1E1A18', MAT.matte), 12, true); rod([874, 200, 27 * sg], [858, 200, 27.5 * sg], 9.8, o(5, '#C2CBD0'), 10);
          // the winglet: a thin fin that leans outward, on a rounded corner of the tip
          { const a = [[640, wy(398) - 1, 397], [578, wy(398) - 1, 397]], b = [[634, wy(398) - 6, 402.5], [579, wy(398) - 6, 402.5]], c = [[606, 183.5, 407], [585, 183.5, 407]];
            for (const [p, q] of [[a, b], [b, c]]) for (const d of [1.6, -1.6]) A([p[0], p[1], q[1], q[0]].map(([x, y, z]) => [x, y, (z + d * (y < 190 ? 0.5 : 1)) * sg]), Object.assign({ ref: [606, 196, (400 - d * 9) * sg] }, o(14, TIP)));
            const w = (d) => [a[1], b[1], c[1], c[0], b[0], a[0]].map(([x, y, z]) => [x, y, (z + d * (y < 190 ? 0.5 : 1)) * sg]), u = w(1.6), v = w(-1.6);
            for (let i = 0; i < 6; i++) { const j = (i + 1) % 6; A([u[i], u[j], v[j], v[i]], Object.assign({ ref: [606, 197, 402 * sg] }, o(14, TIP))); } }
          // the airspeed probe under the wingtip
          rod([628, 211.6, 384 * sg], [690, 211.6, 384 * sg], 1, o(19, LIP), 6, true); box(612, 634, 208, 212.6, Math.min(382.6 * sg, 385.4 * sg), Math.max(382.6 * sg, 385.4 * sg), o(19, LIP));
          // the fairing where the wing meets the body: a hollow curve from its side out onto the wing
          { const xs = [700, 690, 676, 662, 640, 610, 575, 545, 518, 498, 478, 456], K = [0, 0.18, 0.5, 0.85, 1, 1, 1, 0.95, 0.8, 0.5, 0.18, 0], u01 = (x) => Math.max(0, Math.min(1, (664 - x) / 159));
            const up = (x) => { const u = u01(x); return wy(50) - 9.6 * Math.sin(Math.min(1, u * 2.6) * PI / 2) * (1 - 0.8 * Math.max(0, (u - 0.4) / 0.6)); };
            const row = (x, n) => { const e = K[n], y1 = up(x) + 0.6, y0 = y1 - 24 * e - 0.5, z0 = half(x, y0) - 0.2, z1 = lerp(half(x, y1) + 0.1, 54, e); return Array.from({ length: 9 }, (_, i) => { const a = i / 8 * PI / 2; return [x, y1 - (y1 - y0) * (1 - Math.sin(a)), (z0 + (z1 - z0) * (1 - Math.cos(a))) * sg]; }); };
            const R = xs.map(row); for (let i = 1; i < R.length; i++) for (let j = 1; j < 9; j++) A([R[i - 1][j - 1], R[i][j - 1], R[i][j], R[i - 1][j]], Object.assign({ ref: [600, 270, 20 * sg], sm: 9400 + (sg > 0 ? 0 : 1), tag: sg > 0 ? 1 : 0 }, o(13, '#E6EAEB')));
            // its underside, ahead of the wing and behind it, closes the edge towards the belly
            for (let i = 1; i < R.length; i++) { const p = R[i - 1][8], q = R[i][8], d = (r) => [r[0], Math.min(251, r[1] + 5), (half(r[0], Math.min(251, r[1] + 5)) - 0.5) * sg]; if (xs[i - 1] > 664 || xs[i] < 505) A([p, q, d(q), d(p)], Object.assign({ ref: [600, 200, 20 * sg], tag: sg > 0 ? 1 : 0 }, o(13, '#D3DADE'))); } }
          // the main leg: a cylinder in the wing, the arm behind it that carries the wheel, a side brace, and the two doors
          const g = 140 * sg; rod([609, 232, g], [609, 270, g], 4.4, o(21, LIP), 9, true); rod([609, 266, g], [609, 285, g], 3, o(21, '#D3DADE'), 9, true);
          rod([611, 284, g], [601, 297, g], 3, o(21, LIP), 7, true); rod([601, 297, g], [601, 297, 124 * sg], 2.4, o(21, '#D3DADE'), 7, true); rod([608, 258, g], [605, 238, 106 * sg], 2, o(21, LIP), 6);
          rod([604, 262, g], [599, 292, g], 1.6, o(21, '#D3DADE'), 6);
          plate([[594, 233], [624, 233], [621, 276], [599, 276]], 149 * sg, 0.8, { n: 21, co: SKIN2 });
          // the nose leg's fork, and the long doors beside its bay
          rod([798, 284, 0], [797, 286, 9 * sg], 2, o(20, LIP), 6); rod([797, 285, 9 * sg], [796, 300, 9 * sg], 2, o(20, LIP), 6, true); rod([796, 300, 9 * sg], [796, 300, 0], 1.6, o(20, LIP), 6);
          plate([[694, 248.5], [790, 244], [790, 257], [697, 261]], 13 * sg, 0.7, { n: 20, co: SKIN2 });
          // a ventral fin
          { const q = [[238, 213, 8], [188, 206, 7], [188, 221, 11], [236, 226, 12]]; for (const d of [0.8, -0.8]) A(q.map(([x, y, z]) => [x, y, (z + d) * sg]), Object.assign({ ref: [212, 216, (9.5 - d * 9) * sg] }, o(27, '#2C5068')));
            for (let i = 0; i < 4; i++) { const a = q[i], b = q[(i + 1) % 4]; A([[a[0], a[1], (a[2] + 0.8) * sg], [b[0], b[1], (b[2] + 0.8) * sg], [b[0], b[1], (b[2] - 0.8) * sg], [a[0], a[1], (a[2] - 0.8) * sg]], Object.assign({ ref: [212, 216, 9.5 * sg] }, o(27, '#2C5068'))); } }
        }
        rod([797, 238, 0], [798, 272, 0], 4, o(20, LIP), 9, true); rod([798, 268, 0], [798, 286, 0], 2.8, o(20, '#D3DADE'), 9, true); rod([800, 256, 0], [822, 241, 0], 1.8, o(20, LIP), 6);
        rod([396, 137, 0], [389, 117, 0], 0.7, o(28, DARK), 5);
        // the intake's bright lip round its dark mouth
        { const c = [888.2, 230, 0], P = (a, k) => [c[0], c[1] - 8 * k * Math.sin(a), 13 * k * Math.cos(a)], m = 36; for (let i = 0; i < m; i++) { const a = i / m * 2 * PI, b = (i + 1) / m * 2 * PI; A([P(a, 0.78), P(b, 0.78), P(b, 1), P(a, 1)], Object.assign({ ref: [870, 230, 0] }, o(3, '#EEF1F2'))); }
          A(Array.from({ length: m }, (_, i) => P(i / m * 2 * PI, 0.79)), Object.assign({ ref: [870, 230, 0] }, o(3, '#161D22', MAT.matte))); }
        // the engine: its gearbox behind the spinner, the exhaust ring, the hot part, and the grille where the air goes in
        rod([893, 206, 0], [884, 206, 0], 8, o(4, LIP), 12, true); rod([884, 206, 0], [872, 206, 0], 13, o(4, '#7D8A93'), 14, true); rod([872, 206, 0], [858, 206, 0], 17.5, o(4, PIPE), 14, true); rod([858, 206, 0], [820, 206, 0], 16, o(4, '#8E9CA5'), 14, true);
        rod([820, 206, 0], [800, 206, 0], 18, o(4, '#6C7A84'), 14, true); rod([800, 206, 0], [780, 206, 0], 14, o(4, '#22323D', MAT.matte), 14, true); rod([780, 206, 0], [762, 206, 0], 17, o(4, '#7D8A93'), 14, true);
        for (const x of [797, 793, 789, 785, 781]) rod([x, 206, 0], [x - 1.4, 206, 0], 15.4, o(4, LIP), 14, true); for (const x of [858, 838, 820]) rod([x + 1, 206, 0], [x - 1, 206, 0], 18.8, o(4, LIP), 14, true);
        for (let i = 0; i < 8; i++) { const a = i / 8 * 2 * PI + 0.2, P = (x, r) => [x, 206 - r * Math.sin(a), r * Math.cos(a)]; rod(P(818, 18.6), P(846, 17), 0.9, o(4, '#C98B3A'), 4); }
        for (const z of [-9, 9]) box(752, 762, 196, 208, z - 5, z + 5, o(4, '#55636D')); for (const sg of [1, -1]) rod([746, 180, 24 * sg], [858, 194, 17 * sg], 1.3, o(4, LIP), 5);
        // the cockpits: floors at two heights, side consoles, a wall behind each pilot
        const floor = (x0, x1, y) => { for (let x = x0; x < x1; x += 14) { const b = Math.min(x1, x + 14), wa = half(x, y) - 1.2, wb = half(b, y) - 1.2; A([[x, y, -wa], [b, y, -wb], [b, y, wb], [x, y, wa]], Object.assign({ ref: [x, y + 9, 0] }, o(9, FLOOR, MAT.matte))); } };
        const wall = (x, y0, y1, n, co) => { const L = Array.from({ length: 9 }, (_, i) => { const y = lerp(y0, y1, i / 8); return [x, y, half(x, y) - 1.4]; }); A([...L, ...L.slice().reverse().map(([a, b, c]) => [a, b, -c])], Object.assign({ ref: [x - 9, (y0 + y1) / 2, 0] }, o(n, co, MAT.matte))); };
        floor(590, 742, 214); floor(476, 590, 205); wall(590, 166, 214, 9, '#76848D'); wall(476, 128, 205, 10, '#76848D');
        const seat = (x, y, fy, n) => {
          const sq = (pts, w, co, nn) => plate(pts, 0, w, o(nn || 11, co, MAT.matte));
          // the seat: rails, pan, back, headrest with its orange handle at the front of the pan
          for (const z of [-9, 9]) rod([x + 1, fy, z], [x - 13, y - 62, z], 1.4, o(11, LIP), 6, true);
          sq([[x - 2, y], [x + 32, y - 1], [x + 33, y + 8], [x - 1, y + 10]], 11.5, '#3A4A55'); sq([[x - 4, y + 4], [x + 5, y + 2], [x - 8, y - 60], [x - 15, y - 58]], 11, '#4A5A66'); sq([[x - 15, y - 58], [x - 6, y - 58], [x - 7, y - 69], [x - 14, y - 68]], 8.5, '#2F3B44');
          for (const z of [-12.4, 12.4]) sq2([[x + 1, y - 8], [x + 28, y - 6], [x + 30, y + 8], [x, y + 8]], z);
          tube([[x + 32, y, -4], [x + 34, y - 6, -3], [x + 34, y - 6, 3], [x + 32, y, 4]], 0.9, o(11, CANO), 5);
          // the pilot: helmet with a dark visor and mask, body, arms on the stick and the throttle, legs to the pedals
          ball([x + 9, y - 56, 0], 9, (i, k) => (i >= 3 && i <= 5 && k < 4 ? '#22313C' : '#E4E9EB'), n); rod([x + 15, y - 51, 0], [x + 20, y - 49, 0], 2.8, o(n, '#3A4A55'), 7, true);
          rod([x + 5, y - 47, 0], [x + 5, y - 40, 0], 4.5, o(n, SEATC), 8); for (const z of [-5.5, 0, 5.5]) rod([x + 5, y - 38, z], [x + 8, y - 4, z * 0.8], 7, o(n, SEATC), 10, true); rod([x + 5, y - 38, -11], [x + 5, y - 38, 11], 5, o(n, SEATC), 9, true);
          for (const sg of [1, -1]) { const h = sg < 0 ? [x + 38, y - 14, -19] : [x + 37, y - 13, 3];
            tube([[x + 5, y - 37, 11 * sg], [x + 15, y - 19, 16 * sg], h], 3.1, o(n, '#6C7D68'), 7); ball(h, 3.4, () => '#8B9A86', n);
            tube([[x + 8, y - 5, 6 * sg], [x + 35, y - 9, 9 * sg], [x + 52, Math.min(fy - 6, y + 17), 9 * sg]], 4.6, o(n, '#4C5A49'), 8); box(x + 49, x + 59, fy - 7, fy - 1, Math.min(6 * sg, 12 * sg), Math.max(6 * sg, 12 * sg), o(n, '#2A3238')); }
          rod([x + 36, fy, 0], [x + 38, y - 17, 1], 1.4, o(n, DARK), 6, true); rod([x + 38, y - 11, 1], [x + 38, y - 20, 1], 2.2, o(n, '#22313C'), 7, true);
          box(x + 34, x + 42, y - 13, y - 9, -22, -18, o(n, DARK));
          for (const sg of [1, -1]) { const z1 = half(x + 20, y + 2) - 1.8; box(x + 6, x + 56, y - 8, y + 2, Math.min(17 * sg, z1 * sg), Math.max(17 * sg, z1 * sg), o(n, '#55636D', MAT.matte)); for (let i = 0; i < 4; i++) box(x + 12 + i * 6, x + 15 + i * 6, y - 9, y - 8, Math.min(21 * sg, 27 * sg), Math.max(21 * sg, 27 * sg), o(n, i % 2 ? '#5AC58A' : '#D7DEE2', MAT.light)); }
        };
        const CANO = '#E8A24B', sq2 = (pts, z) => plate(pts, z, 0.9, o(11, '#4A5A66', MAT.matte));
        seat(614, 186, 214, 9); seat(507, 184, 205, 10);
        // the instrument panels: a hood, three screens and a small panel above them; a sheet of glass in front of the student
        const panel = (x, y0, y1, w, hood) => {
          box(x, x + 5, y0, y1, -w, w, o(12, '#48555F', MAT.matte)); for (const z of [-1, 0, 1]) { const c = z * w * 0.64, s = w * 0.27, r = (a, b, c0, d, dx, co) => A([[x - dx, a, c0], [x - dx, a, d], [x - dx, b, d], [x - dx, b, c0]], Object.assign({ ref: [x + 9, a, c0] }, o(12, co, MAT.light)));
            const ya = y0 + 8, yb = ya + 15; r(ya, yb, c - s, c + s, 0.25, '#0E1A22'); if (!z) { r(ya + 1.5, ya + 7, c - s * 0.8, c + s * 0.8, 0.4, '#4A9BE0'); r(ya + 7, yb - 1.5, c - s * 0.8, c + s * 0.8, 0.4, '#9A6433'); } else for (let i = 0; i < 4; i++) r(ya + 2 + i * 3.2, ya + 3.2 + i * 3.2, c - s * 0.75, c + s * [0.7, 0.2, 0.5, -0.1][i], 0.4, z > 0 ? '#5AC58A' : ['#5AC58A', '#D86AD8', '#F3F0E8', '#F2C14E'][i]); }
          const H = [[x - 7, y0 - 1, w + 1], [x + 8, y0 - 4, w - 1], [x + hood, y0 - 2, w * 0.86]]; for (let i = 1; i < 3; i++) for (const d of [0, 2]) A([[H[i - 1][0], H[i - 1][1] + d, -H[i - 1][2]], [H[i][0], H[i][1] + d, -H[i][2]], [H[i][0], H[i][1] + d, H[i][2]], [H[i - 1][0], H[i - 1][1] + d, H[i - 1][2]]], Object.assign({ ref: [x, y0 + (d ? -9 : 9), 0] }, o(12, '#2A3238', MAT.matte)));
          box(x - 7, x - 6.4, y0 - 1, y0 + 1, -w - 1, w + 1, o(12, '#2A3238', MAT.matte));
        };
        panel(690, 164, 192, 25, 26); panel(568, 150, 180, 26, 18);
        { const q = [[694, 160], [688, 147]]; A([[...q[0], -7], [...q[0], 7], [...q[1], 7], [...q[1], -7]], Object.assign({ ref: [710, 154, 0], a: 0.35 }, o(12, '#BFE0EE'))); for (const z of [-7, 7]) rod([...q[0], z], [...q[1], z], 0.5, o(12, DARK), 4); }
        // the bow across the canopy between the two cockpits, just inside and outside the glass
        { const w = 24, B = (i, d, r) => { const a = lerp(0.16, PI - 0.16, i / w), q = sec(F, 571), yc = (q[0] + q[1]) / 2, ry = (q[1] - q[0]) / 2, s = Math.sin(a), y = yc - ry * s; return [571 + 3 * Math.cos(a * 2) + d, y - r * s, (half(571, y) + r) * (Math.cos(a) < 0 ? -1 : 1) * (Math.abs(Math.cos(a)) < 1e-6 ? 0 : 1)]; };
          for (let i = 0; i < w; i++) for (const r of [0.7, -1]) A([B(i, -2.4, r), B(i + 1, -2.4, r), B(i + 1, 2.4, r), B(i, 2.4, r)], Object.assign({ ref: [571, r > 0 ? 178 : 40, 0] }, o(8, '#D3DADE'))); }
      },
      anch: { 1: [906, 128, 8], 2: [922, 204, 10], 3: [884, 231, 12], 4: [822, 206, 0], 5: [848, 197, 60], 6: [800, 172, 6], 7: [744, 200, 0], 8: [600, 107, 8], 9: [664, 190, 0], 10: [542, 184, 0], 11: [600, 128, 0], 12: [690, 176, 0],
        13: [610, 214, 250], 14: [600, 192, 406], 15: [530, 234, 140], 16: [568, 216, 310], 17: [605, 226, 180], 18: [608, 229, 65], 19: [672, 211, 385], 20: [796, 300, 6], 21: [601, 296, 137], 22: [400, 185, 32], 23: [240, 130, 3], 24: [186, 110, 3],
        25: [146, 190, 90], 26: [106, 190, 90], 27: [210, 217, 11], 28: [429, 110, 0], 29: [634, 203, 405] },
      ex: { 1: [70, 0, 0], 2: [100, 0, 0], 3: [40, -30, 0], 4: [30, 0, 0], 5: [35, 0, 45], 6: [20, 45, 0], 7: [8, 0, 0], 8: [0, 70, 0], 9: [0, 28, 0], 10: [0, 28, 0], 11: [-12, 40, 0], 12: [14, 34, 0], 13: W1, 14: [0, -20, 125], 15: [-25, -20, 90], 16: [-25, -20, 90], 17: W1, 18: W1, 19: [35, -20, 90], 29: [0, -20, 125],
        20: [10, -55, 0], 21: [0, -70, 60], 23: [-25, 50, 0], 24: [-60, 50, 0], 25: [-60, 0, 45], 26: [-90, 0, 45], 27: [-10, -40, 15], 28: [0, 25, 0] },
      T: [515, 196, 0], cam: { home: { yaw: -0.62, pitch: 0.34 }, D: 2600, fw: 1010, fh: 580, narrow: { yaw: -1.2, pitch: 0.45, fw: 640, fh: 690 } },
    });
  }

  // the utility helicopter: GÖKBEY, from the same table as its drawings (gokbey.py) and the helicopter in Let's fly!: metres from
  // the main rotor's axis (x forward, y up, z to the right), 54 units to the metre. A squarish body with big windows, two
  // engines under a hump on the roof, five blades, wheels, and a fin that leans back and carries the tail rotor. No markings.
  function gokbey() {
    const U = 54, X = (x) => 572 + U * x, Y = (y) => 221.5 - U * y, V = ([x, y, z]) => [X(x), Y(y), U * (z || 0)], P2 = (l) => l.map(([x, y]) => [X(x), Y(y)]);
    const ST = [[-7.5, 0.84, 0.52, 0.1], [-7.2, 0.86, 0.46, 0.17], [-6.2, 0.88, 0.34, 0.24], [-5, 0.92, 0.16, 0.32], [-4, 0.98, -0.12, 0.45], [-3.2, 1.05, -0.5, 0.68], [-2.5, 1.12, -0.88, 0.94], [-1.8, 1.18, -1.12, 1.12], [-1, 1.2, -1.22, 1.2],
      [1.4, 1.2, -1.25, 1.2], [2.2, 1.14, -1.24, 1.18], [2.9, 0.98, -1.2, 1.12], [3.5, 0.7, -1.13, 1.01], [4.1, 0.3, -1.03, 0.84], [4.6, -0.04, -0.93, 0.62], [4.95, -0.26, -0.82, 0.38], [5.12, -0.4, -0.7, 0.18], [5.18, -0.5, -0.6, 0.05]];
    // a smooth line through rows [x, a, b...], without overshooting between them
    const row = (T) => (x) => { let i = 1; while (i < T.length - 1 && T[i][0] < x) i++; const a = T[i - 1], b = T[i], q = T[Math.max(0, i - 2)], n = T[Math.min(T.length - 1, i + 1)], h = b[0] - a[0], u = Math.max(0, Math.min(1, (x - a[0]) / h)), v = u * u, w = v * u;
      return a.slice(1).map((_, j) => { const k = j + 1, s = (b[k] - a[k]) / h, lim = (m) => Math.sign(s) * Math.min(Math.abs(m), 3 * Math.abs(s)), sa = a === q ? s : lim(((a[k] - q[k]) / (a[0] - q[0]) + s) / 2), sb = b === n ? s : lim(((n[k] - b[k]) / (n[0] - b[0]) + s) / 2); return (2 * w - 3 * v + 1) * a[k] + (w - 2 * v + u) * h * sa + (3 * v - 2 * w) * b[k] + (w - v) * h * sb; }); };
    const E = 0.86, pw = (v, e) => Math.sign(v) * Math.pow(Math.abs(v), e || E), body = row(ST);
    // half the body's width at a height, and its roof at a distance from the middle (metres)
    const half = (x, y) => { const [t, b, w] = body(x), s = Math.min(1, Math.abs((2 * y - t - b) / (t - b))); return w * Math.pow(1 - Math.pow(s, 2 / E), E / 2); };
    const roof = (x, z) => { const [t, b, w] = body(x), s = Math.min(1, Math.abs(z / w)); return (t + b) / 2 + (t - b) / 2 * Math.pow(1 - Math.pow(s, 2 / E), E / 2); };
    // a window with rounded corners between four corners: front bottom, front top, back top, back bottom
    const pane = (C, m) => Array.from({ length: m || 28 }, (_, j) => { const a = j / (m || 28) * 2 * PI, e = (v) => 0.5 + 0.5 * pw(v, 0.36), u = e(Math.cos(a)), v = e(Math.sin(a)); return [0, 1].map((k) => u * (1 - v) * C[0][k] + u * v * C[1][k] + (1 - u) * v * C[2][k] + (1 - u) * (1 - v) * C[3][k]); });
    const BODY = '#F6F5F0', LOW = '#AEBAC1', BLADE = '#3A444C', YEL = '#E2B33C', TIP = '#E07B2A', PIPE = '#8A9197', FINC = '#2C5068', CAB = '#E9ECEE', FL = -0.78;
    const WIN = [[[1.62, -0.2], [1.62, 0.74], [0.76, 0.75], [0.76, -0.2]], [[0.44, -0.2], [0.44, 0.75], [-0.42, 0.75], [-0.42, -0.2]], [[-0.92, -0.2], [-0.92, 0.74], [-1.74, 0.7], [-1.74, -0.16]]];
    const belly = row([[-7.6, 0.56], [-5.4, 0.42], [-4, 0.1], [-3, -0.36], [-2, -0.58], [0, -0.58], [5.3, -0.58]]);
    return aircraft({
      p: { radome: 18, cabin: 12, fus: 18, pitot: 25, fin: 22, ant: 26 }, skin: BODY, skin2: LOW, sect: (x, s) => Math.pow(Math.max(0, 1 - Math.pow(Math.abs(s), 2 / E)), E / 2),
      // the lines of the skin: some from the middle of the belly to the colour's edge, the others from there to the roof
      grid: (x, k) => { const q = Math.floor(k / 72) * 2 * PI, j = ((k % 72) + 72) % 72, [t, b] = body((x - 572) / U), c = Math.max(-0.96, Math.min(0.96, (belly((x - 572) / U)[0] - (t + b) / 2) / ((t - b) / 2))), a = Math.asin(c), right = j <= 18 || j > 54, d = right ? (j > 54 ? j - 72 : j) : 36 - j;
        const g = d <= -8 ? -PI / 2 + (a + PI / 2) * (d + 18) / 10 : a + (PI / 2 - a) * (d + 8) / 26; return q + (right ? (j > 54 ? 2 * PI + g : g) : PI - g); },
      low: (k) => k >= 26 + 18 && k < 72 - 8,
      fus: Array.from({ length: 61 }, (_, i) => (i < 40 ? -7.5 + i * 0.25 : 2.5 + (i - 40) * 0.134)).filter((x) => x < 5.1).concat([5.12, 5.15, 5.17, 5.18]).map((x) => { const [t, b, w] = body(x); return [X(x), Y(t), Y(b), U * w]; }),
      hw: 65, radome: 9999, cut: [X(-2.3), 9999], noDoors: true, doors: [], decks: [], boxes: [], gear: [],
      panels: [[8, P2(pane([[3.36, -0.28], [2.66, 0.56], [2.18, 0.72], [2.18, -0.28]]))], [9, P2(pane([[4.5, -0.66], [4.42, -0.42], [3.82, -0.42], [3.86, -0.72]]))], [14, P2(pane(WIN[0]))], [14, P2(pane(WIN[1]))], [13, P2(pane(WIN[2]))]].map(([n, q]) => [n, q, 0.9]),
      fin: {},
      // the tailplane, across the boom
      stab: { st: [[0, X(-5.3), X(-6.2), Y(0.68), 2.9], [U * 0.9, X(-5.42), X(-6.2), Y(0.7), 2.5], [U * 1.66, X(-5.52), X(-6.2), Y(0.72), 2]], br: [20], tip: { n: 23, co: WINGC }, part: (z, u, up) => ({ n: 23, co: up ? WINGC : WINGL, nl: true }) },
      lights: [[27, X(-3.3), Y(1.24), 0, RED], [27, X(-0.1), Y(-1.28), 0, RED], [27, X(-5.47), Y(0.72), U * 1.77, GREEN, 24], [27, X(-5.47), Y(0.72), -U * 1.77, RED, 24], [27, X(-8.76), Y(2.44), 0, WHITE, 22]],
      ant: [P2([[-4.5, 0.9], [-4.66, 1.24], [-4.76, 1.24], [-4.72, 0.88]]), P2([[0.5, -1.22], [0.4, -1.42], [0.28, -1.42], [0.28, -1.22]])],
      extra: ({ A, box, rod, wheel, onLoft, F, band }) => {
        const o = (n, co, m) => ({ n, co, nl: true, m }); let sm = 9600;
        // a surface through rings of points (metres), closed round (wrap) or open; at(i): a point on its inner side
        const skin = (G, q, at, wrap, skip) => { const s = ++sm, m = G[0].length; for (let i = 1; i < G.length; i++) for (let k = 0; k < (wrap ? m : m - 1); k++) { const j = (k + 1) % m, f = typeof q === 'function' ? q(i - 1, k) : q; if (!f || (skip && skip(i, k))) continue; const r = [G[i - 1][k], G[i][k], G[i][j], G[i - 1][j]].map(V); A(r, Object.assign({ ref: V(at(i)), sm: s }, f)); } };
        const lid = (R, at, q) => A(R.map(V), Object.assign({ ref: V(at) }, q));
        const tube = (pts, r, q, m) => { m = m || 20; const rr = (i) => (Array.isArray(r) ? r[i] : r), G = pts.map((c, i) => { const d = norm(sub(pts[Math.min(pts.length - 1, i + 1)], pts[Math.max(0, i - 1)])), u = norm(cross(d, Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), v = cross(d, u); return Array.from({ length: m }, (_, k) => { const a = k / m * 2 * PI; return c.map((w, j) => w + rr(i) * (Math.cos(a) * u[j] + Math.sin(a) * v[j])); }); });
          skin(G, q, (i) => pts[i].map((w, j) => (w + pts[i - 1][j]) / 2), true); lid(G[0], pts[1], q); lid(G[G.length - 1], pts[pts.length - 2], q); };
        const bx = (x0, x1, y0, y1, z0, z1, q) => box(X(x0), X(x1), Y(y1), Y(y0), U * Math.min(z0, z1), U * Math.max(z0, z1), q);
        // a block whose edges are rounded: a cushion. c: its middle, h: half its size, lean: how far its top leans aft
        const soft = (c, h, q, lean) => { const G = [0, 0.1, 0.3, 0.7, 0.9, 1].map((f) => { const k = [0.55, 0.88, 1, 1, 0.88, 0.55][[0, 0.1, 0.3, 0.7, 0.9, 1].indexOf(f)]; return Array.from({ length: 20 }, (_, j) => { const a = j / 10 * PI, y = c[1] - h[1] + 2 * h[1] * f; return [c[0] + h[0] * k * pw(Math.cos(a), 0.5) - (lean || 0) * f, y, c[2] + h[2] * (1 - (1 - k) * 0.35) * pw(Math.sin(a), 0.5)]; }); });
          skin(G, q, () => [c[0] - (lean || 0) / 2, c[1], c[2]], true); lid(G[0], c, q); lid(G[5], [c[0] - (lean || 0), c[1], c[2]], q); };

        // ---- the engines' housing: a hump that rises out of the roof, so that its foot meets the skin all the way round
        const cow = row([[-3.7, 1.04, 0.2], [-3.3, 1.2, 0.42], [-2.6, 1.46, 0.72], [-1.7, 1.72, 0.92], [-0.6, 1.84, 0.98], [0.5, 1.82, 0.95], [1.2, 1.66, 0.86], [1.8, 1.42, 0.66], [2.15, 1.24, 0.4], [2.28, 1.14, 0.15]]);
        const hump = (x, a, out) => { const [t, w] = cow(x), z = w * pw(Math.cos(a), 0.8), r = roof(x, z), h = Math.max(0.01, t - body(x)[0]), s = Math.sin(a); return [x, r - 0.02 + h * Math.pow(Math.max(0, s), 0.7) + (out || 0) * Math.max(0.3, s), z + (out || 0) * Math.cos(a)]; };
        const HX = Array.from({ length: 50 }, (_, i) => -3.7 + 5.98 * i / 49), HA = Array.from({ length: 33 }, (_, k) => PI * (0.5 - 0.5 * Math.cos(k / 32 * PI)));
        skin(HX.map((x) => HA.map((a) => hump(x, a))), (i, k) => ({ n: 18, co: BODY, ci: IN, m: MAT.skin, nl: true, tag: k < 16 && HX[i] > -3.65 ? 1 : 0, cut: k < 16 }), (i) => [HX[i], 0.9, 0]);
        // the roof under it, which stays when the skin is taken off: the deck the engines stand on
        skin([-2.3, -1.6, -0.8, 0, 0.8, 1.5].map((x) => Array.from({ length: 13 }, (_, k) => { const z = -0.86 + 1.72 * k / 12; return [x, roof(x, z) - 0.025, z]; })), o(18, '#B9C3C8', MAT.matte), (i) => [0, 0.4, 0]);
        // the frames of the body, seen when the skin is off: hoops from the floor over the roof
        for (const x of [-1.95, -0.66, 0.6, 1.9]) { const f = (r) => Array.from({ length: 29 }, (_, k) => { const [t, b, w] = body(x), a0 = Math.asin(Math.max(-1, pw((2 * FL - t - b) / (t - b), 1 / E))), a = a0 + (PI - 2 * a0) * k / 28; return [(t + b) / 2 + ((t - b) / 2 - r) * pw(Math.sin(a)), (w - r) * pw(Math.cos(a))]; });
          const O = f(0.075), N1 = f(0.13); for (const [p0, q0, inn] of [[O, O, 0], [N1, N1, 1]]) skin([-0.03, 0.03].map((d) => p0.map(([y, z]) => [x + d, y, z])), o(12, '#9AA7AF', MAT.matte), () => (inn ? [x, 2.4, 0] : [x, 0, 0]));
          for (const d of [-0.03, 0.03]) for (let k = 1; k < 29; k++) A([O[k - 1], O[k], N1[k], N1[k - 1]].map(([y, z]) => V([x + d, y, z])), Object.assign({ ref: V([x, O[k][0], O[k][1]]) }, o(12, '#9AA7AF', MAT.matte))); }

        for (const s of [1, -1]) {
          const near = s > 0 ? 1 : 0, on = (x, y, out) => { const q = onLoft(F, 0, X(x), Y(y), s, 0); return [x, y, s * (half(x, y) + (out || 0))]; };
          // the windscreen's frame is in S.screen; the doors: a dark gap round each, the rail the wide one slides on, the handles
          const gap = (pts, n, w) => { const L = []; for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], m = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.07)); for (let k = 0; k < m; k++) L.push([lerp(a[0], b[0], k / m), lerp(a[1], b[1], k / m)]); } L.push(pts[pts.length - 1]);
            for (let i = 1; i < L.length; i++) { const [a, b] = [L[i - 1], L[i]], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / d * w, ny = (b[0] - a[0]) / d * w; A([[a[0] - nx, a[1] - ny], [b[0] - nx, b[1] - ny], [b[0] + nx, b[1] + ny], [a[0] + nx, a[1] + ny]].map(([x, y]) => V(on(x, y, 0.006))), Object.assign({ ref: V([a[0], a[1], 0]), tag: near }, o(n, '#6F7C85', MAT.matte))); } };
          { const q = pane([[1.84, -1.02], [1.84, 0.92], [-0.64, 0.92], [-0.64, -1.02]], 60); gap(q.concat([q[0]]), 14, 0.011); }
          gap([[3.66, -0.36], [3.58, -0.98], [1.98, -1.02], [1.98, 0.84], [2.62, 0.78], [2.78, 0.68], [3.66, -0.36]], 8, 0.011);
          tube(Array.from({ length: 12 }, (_, i) => on(-0.7 - 1.9 * i / 11, 1 - 0.1 * i / 11, 0.012)), 0.02, Object.assign({ tag: near }, o(14, LIP)), 10);
          for (const [x0, n] of [[2.14, 8], [1.4, 14]]) tube([on(x0, -0.55, 0.03), on(x0 + 0.26, -0.55, 0.03)], 0.02, Object.assign({ tag: near }, o(n, DARK)), 10);
          // ---- the air intake: an oval mouth on the front of the housing, dark inside a bright lip
          { const f = (r, a, out) => { const x = 1.52 + 0.33 * r * Math.cos(a), t = 0.86 + 0.34 * r * Math.sin(a), q = hump(x, t, out); return [q[0], q[1], s * q[2]]; }, ring = (r, out) => Array.from({ length: 36 }, (_, k) => f(r, k / 18 * PI, out)), t = Object.assign({ tag: near }, o(6, LIP));
            skin([ring(1.12, 0.002), ring(1.08, 0.035), ring(0.98, 0.045), ring(0.9, 0.03)], t, () => [0.6, 1, 0], true); skin([ring(0.9, 0.03), ring(0.5, 0.012), ring(0.01, 0.012)], Object.assign({ tag: near }, o(6, '#161D22', MAT.matte)), () => [0.6, 1, 0], true); }
          for (let k = 0; k < 5; k++) { const q = [0.75, 0.9, 1.05, 1.2].map((a) => { const h = hump(-0.82 - k * 0.13, a, 0.012); return [h[0], h[1], s * h[2]]; }); tube(q, 0.014, Object.assign({ tag: near }, o(18, '#5A6670')), 6); }
          // ---- the exhaust: a pipe that bends outward, dark inside
          { const q = [[-1.5, 1.42, 0.56], [-1.8, 1.44, 0.66], [-2.1, 1.47, 0.78], [-2.36, 1.51, 0.92], [-2.56, 1.55, 1.05]].map(([x, y, z]) => [x, y, s * z]); tube(q, [0.17, 0.19, 0.19, 0.185, 0.18], o(7, PIPE), 28);
            const e = q[4], d = norm(sub(e, q[3])), u = norm(cross(d, [0, 1, 0])), v = cross(d, u), c = (r, out) => Array.from({ length: 28 }, (_, k) => e.map((w, j) => w + d[j] * out + r * (Math.cos(k / 14 * PI) * u[j] + Math.sin(k / 14 * PI) * v[j]))); lid(c(0.15, 0.006), q[3], o(7, '#14181B', MAT.matte)); }
          // ---- the engine under the housing: intake duct, compressor, burner and turbine, its shaft to the gearbox
          { const z = 0.46 * s, T = (l, c, m) => tube(l.map(([x, y]) => [x, y || 1.42, z]), l.map((q) => q[2]), o(5, c, m), 24);
            T([[-1.5, 1.42, 0.13], [-1.3, 1.42, 0.17], [-1.16, 1.42, 0.17]], '#A58A72'); T([[-1.16, 1.42, 0.19], [-0.92, 1.42, 0.19]], '#8E9CA5'); T([[-0.92, 1.42, 0.14], [-0.7, 1.42, 0.17], [-0.56, 1.42, 0.16]], '#6C7A84'); T([[-0.56, 1.42, 0.05], [-0.3, 1.42, 0.05]], LIP);
            for (const x of [-1.17, -1.04, -0.92, -0.72]) T([[x - 0.012, 1.42, 0.205], [x + 0.012, 1.42, 0.205]], LIP); for (let i = 0; i < 6; i++) { const a = i / 3 * PI; tube([[-1.12, 1.42 + 0.21 * Math.sin(a), z + 0.21 * Math.cos(a)], [-0.76, 1.42 + 0.19 * Math.sin(a), z + 0.19 * Math.cos(a)]], 0.012, o(5, '#C98B3A'), 6); }
            for (const x of [-1.2, -0.72]) tube([[x, 1.16, z], [x, 1.28, z]], 0.03, o(5, '#55636D'), 8); }
          // ---- the main wheel: a smooth pod on the body's side, a leg out of it, an axle and a wheel
          { const pod = row([[-2.95, -0.875, 0.015, 1.0], [-2.6, -0.88, 0.16, 1.02], [-1.9, -0.925, 0.24, 1.12], [-1.1, -0.94, 0.23, 1.14], [-0.5, -0.94, 0.12, 1.14], [-0.25, -0.94, 0.01, 1.14]]), PX = Array.from({ length: 25 }, (_, i) => -2.95 + 1.35 * (1 - Math.cos(i / 24 * PI)));
            skin(PX.map((x) => { const [y, r, z] = pod(x); return Array.from({ length: 32 }, (_, k) => [x, y + r * Math.sin(k / 16 * PI), s * (z + r * Math.cos(k / 16 * PI))]); }), o(16, '#C2CBD0', MAT.skin), (i) => { const [y, , z] = pod(PX[i]); return [PX[i], y, s * z]; }, true); }
          tube([[-1.7, -1.0, s * 1.22], [-1.7, -1.26, s * 1.24]], 0.07, o(16, LIP), 20); tube([[-1.7, -1.22, s * 1.24], [-1.7, -1.45, s * 1.26]], 0.045, o(16, '#D3DADE'), 20); tube([[-1.7, -1.45, s * 1.22], [-1.7, -1.45, s * 1.5]], 0.04, o(16, DARK), 16); tube([[-1.36, -1.04, s * 1.22], [-1.67, -1.36, s * 1.25]], 0.026, o(16, LIP), 10);
          wheel(X(-1.7), Y(-1.45), U * s * 1.55, U * 0.3, U * 0.22, { n: 16, co: DARK });
          wheel(X(3.5), Y(-1.53), U * s * 0.17, U * 0.22, U * 0.13, { n: 17, co: DARK });
          // ---- the end plate, on the tip of the tailplane: a thin upright wing
          up([[0.3, -5.74, -6.2, 0.02], [0.36, -5.62, -6.24, 0.035], [0.72, -5.5, -6.28, 0.042], [1.12, -5.72, -6.36, 0.035], [1.2, -5.86, -6.36, 0.012]], s * 1.72, (y) => o(24, y > 1 ? TIP : WINGC));
          // ---- the small things: a tube that measures the airspeed, and the step under the pilots' door
          tube([[4.42, -0.84, s * 0.42], [4.47, -0.95, s * 0.45], [4.54, -0.98, s * 0.46], [4.86, -0.98, s * 0.46]], 0.014, Object.assign({ tag: near }, o(25, LIP)), 10);
          bx(2.3, 2.95, -1.36, -1.33, s * 0.95, s * 1.18, o(8, DARK)); for (const x of [2.38, 2.87]) tube([[x, -1.12, s * 0.86], [x, -1.34, s * 1.0]], 0.016, o(8, DARK), 8);
        }
        // an upright wing: rows [height, front edge, back edge, half thickness], rounded in front, thin behind
        function up(rows, z, q) { const f = row(rows), y0 = rows[0][0], y1 = rows[rows.length - 1][0], YY = Array.from({ length: 25 }, (_, i) => lerp(y0, y1, i / 24)), th = (u) => 2.6 * (0.2969 * Math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1036 * u ** 4) * 2;
          const G = YY.map((y) => { const [l, t, d] = f(y); return Array.from({ length: 28 }, (_, k) => { const u = (1 - Math.cos(k / 14 * PI)) / 2; return [l + (t - l) * u, y, z + (k < 14 ? 1 : -1) * d * th(u)]; }); });
          skin(G, (i) => q((YY[i] + YY[i + 1]) / 2), (i) => { const [l, t] = f(YY[i]); return [l + (t - l) * 0.4, YY[i], z]; }, true); for (const [i, d] of [[0, 1], [24, -1]]) lid(G[i], [G[i][7][0], YY[i] + d, z], q(YY[i])); }
        // ---- the front wheels' leg
        tube([[3.5, -1.05, 0], [3.5, -1.34, 0]], 0.065, o(17, LIP), 20); tube([[3.5, -1.3, 0], [3.5, -1.53, 0]], 0.042, o(17, '#D3DADE'), 20); tube([[3.5, -1.53, -0.12], [3.5, -1.53, 0.12]], 0.035, o(17, DARK), 14); tube([[3.12, -1.1, 0], [3.47, -1.42, 0]], 0.026, o(17, LIP), 10);
        // the landing light under the nose
        tube([[4.2, -0.98, 0], [4.24, -1.06, 0]], [0.1, 0.085], o(27, '#F6E7B0', MAT.light), 24);
        // ---- the fin: it leans back out of the end of the boom; the bumper under it
        up([[0.58, -6.4, -7.48, 0.09], [0.85, -6.62, -7.74, 0.15], [1.4, -7.1, -8.12, 0.13], [2, -7.62, -8.48, 0.1], [2.42, -7.98, -8.72, 0.07], [2.5, -8.14, -8.74, 0.03]], 0, () => o(22, FINC));
        tube([[-7.05, 0.5, 0], [-7.3, 0.12, 0], [-7.6, -0.3, 0]], 0.03, o(18, DARK), 10);
        // the tail rotor's gearbox on the right side of the fin, and the shaft from the main gearbox: along the boom's back, then up the fin
        tube([[-7.95, 1.75, 0.02], [-7.95, 1.75, 0.16], [-7.95, 1.75, 0.27], [-7.95, 1.75, 0.31]], [0.13, 0.13, 0.1, 0.05], o(21, '#8E9CA5'), 24); tube([[-7.95, 1.75, 0.3], [-7.95, 1.75, 0.38]], 0.035, o(21, DARK), 14);
        tube([[-0.42, 1.33, 0], [-1.6, 1.26, 0], [-3.4, 1.075, 0], [-5, 0.945, 0], [-6.75, 0.9, 0]], 0.028, o(19, LIP), 12); for (const x of [-4, -4.9, -5.7, -6.4]) tube([[x - 0.04, body(x)[0] + 0.024, 0], [x + 0.04, body(x)[0] + 0.024, 0]], 0.05, o(19, '#8E9CA5'), 14);
        // ---- the main gearbox, the mast, the swashplate and its rods
        tube([[0.04, 1.16, 0], [0.04, 1.4, 0], [0.04, 1.52, 0], [0.02, 1.68, 0], [0, 1.8, 0]], [0.36, 0.38, 0.33, 0.24, 0.16], o(4, '#8E9CA5'), 32); tube([[0.04, 1.39, 0], [0.04, 1.43, 0]], 0.41, o(4, LIP), 32);
        for (let i = 0; i < 12; i++) { const a = i / 6 * PI; tube([[0.04 + 0.385 * Math.cos(a), 1.43, 0.385 * Math.sin(a)], [0.04 + 0.385 * Math.cos(a), 1.455, 0.385 * Math.sin(a)]], 0.018, o(4, DARK), 6); }
        tube([[0, 1.78, 0], [0, 1.9, 0]], [0.25, 0.2], o(2, '#8E9CA5'), 28); tube([[0, 1.86, 0], [0, 2.2, 0]], 0.085, o(2, LIP), 24);
        tube([[0, 1.93, 0], [0, 1.975, 0]], 0.23, o(3, '#6C7A84'), 32); tube([[0, 1.985, 0], [0, 2.03, 0]], 0.25, o(3, LIP), 32); for (const a of [0.5, 2.6, 4.7]) tube([[0.2 * Math.cos(a), 1.74, 0.2 * Math.sin(a)], [0.2 * Math.cos(a), 1.94, 0.2 * Math.sin(a)]], 0.018, o(3, DARK), 8);
        // ---- the main rotor: the hub, and five blades with a rounded front, a twist and a tip swept back
        const turn = [V([0, 2.24, 0]), [0, 2.5, 0]], H = (n, co) => Object.assign({ turn }, o(n, co));
        tube([[0, 2.14, 0], [0, 2.18, 0], [0, 2.3, 0], [0, 2.38, 0]], [0.2, 0.26, 0.24, 0.12], H(2, DARK), 32);
        for (let b = 0; b < 5; b++) {
          const f = b / 5 * 2 * PI + 0.3, c = Math.cos(f), s = Math.sin(f), Q = (r, u, y) => [r * c - u * s, 2.24 + 0.03 * r + (y || 0), r * s + u * c];
          tube([0.18, 0.42, 0.74, 1].map((r) => Q(r, 0)), [0.075, 0.09, 0.08, 0.06], H(2, '#8E9CA5'), 18); tube([Q(0.24, 0.2, -0.24), Q(0.42, 0.19, -0.03)], 0.018, H(3, LIP), 8); tube([Q(0.42, 0.19, -0.03), Q(0.5, 0.06, 0)], 0.022, H(3, LIP), 8);
          const B = row([[0.86, 0.08, -0.12, 0.05, 0.14], [1.15, 0.14, -0.28, 0.05, 0.13], [3.5, 0.14, -0.28, 0.045, 0.08], [6.05, 0.14, -0.28, 0.04, 0.03], [6.4, 0.05, -0.3, 0.03, 0.02], [6.6, -0.12, -0.32, 0.012, 0.02]]), RR = [0.86, 0.95, 1.05, 1.15, 1.6, 2.2, 2.9, 3.6, 4.3, 5, 5.6, 5.8, 6.05, 6.2, 6.3, 6.42, 6.52, 6.6];
          const G = RR.map((r) => { const [l, t, d, w] = B(r); return Array.from({ length: 16 }, (_, k) => { const a = k / 8 * PI, u = (1 + Math.cos(a)) / 2, q = t + (l - t) * u; return Q(r, -q, d * Math.sin(a) * (0.35 + 0.65 * Math.sqrt(u)) + q * w); }); });
          skin(G, (i) => H(1, RR[i] >= 5.8 && RR[i] < 6.2 ? YEL : BLADE), (i) => { const [l, t] = B(RR[i]); return Q(RR[i], -(l + t) / 2); }, true); lid(G[0], Q(1, 0), H(1, BLADE)); lid(G[G.length - 1], Q(6.4, 0.2), H(1, BLADE));
        }
        // ---- the tail rotor: four blades beside the fin
        const tt = [V([-7.95, 1.75, 0.42]), [0, 0, 9]], HT = (n, co) => Object.assign({ turn: tt }, o(n, co)); tube([[-7.95, 1.75, 0.36], [-7.95, 1.75, 0.47], [-7.95, 1.75, 0.51]], [0.1, 0.1, 0.04], HT(20, DARK), 24);
        for (let b = 0; b < 4; b++) {
          const f = b / 2 * PI + 0.42, c = Math.cos(f), s = Math.sin(f), Q = (r, u, z) => [-7.95 + r * c - u * s, 1.75 + r * s + u * c, 0.42 + (z || 0)], B = row([[0.05, 0.035, -0.035, 0.03], [0.26, 0.045, -0.05, 0.026], [0.4, 0.09, -0.11, 0.02], [1.2, 0.09, -0.11, 0.012], [1.3, 0.05, -0.1, 0.005]]), RR = [0.05, 0.15, 0.26, 0.33, 0.4, 0.7, 1.0, 1.18, 1.25, 1.3];
          const G = RR.map((r) => { const [l, t, d] = B(r); return Array.from({ length: 14 }, (_, k) => { const a = k / 7 * PI, q = (l + t) / 2 + (l - t) / 2 * Math.cos(a); return Q(r, q, d * Math.sin(a) + q * 0.2); }); });
          skin(G, (i) => HT(20, RR[i] === 1.0 ? YEL : BLADE), (i) => Q(RR[i], -0.01), true); lid(G[RR.length - 1], Q(1, 0), HT(20, BLADE));
        }

        // ---- inside: one flat floor from the cockpit to the back of the cabin, the wall behind it, the tanks below
        const FX = Array.from({ length: 22 }, (_, i) => -2.1 + 6 * i / 21); skin(FX.map((x) => { const w = half(x, FL) - 0.04; return [-w, -w / 2, 0, w / 2, w].map((z) => [x, FL, z]); }), (i) => Object.assign({ ci: IN }, o(FX[i] > 1.9 ? 8 : 12, FLOOR, MAT.matte)), (i) => [FX[i], -1.4, 0]);
        { const [t, b, w] = body(-2.1), R = Array.from({ length: 41 }, (_, k) => { const a0 = Math.asin(pw((2 * FL - t - b) / (t - b), 1 / E)), a = a0 + (PI - 2 * a0) * k / 40; return [-2.1, (t + b) / 2 + ((t - b) / 2 - 0.03) * pw(Math.sin(a)), (w - 0.03) * pw(Math.cos(a))]; }); lid(R, [-3, 0, 0], Object.assign({ ci: IN }, o(12, '#A7B8C2', MAT.matte))); }
        for (const [x0, x1] of [[-1.3, -0.38], [-0.32, 0.6], [0.66, 1.5]]) soft([(x0 + x1) / 2, -0.97, 0], [(x1 - x0) / 2, 0.14, 0.72], o(15, TANK));
        // a seat: a frame on the floor, a cushion, a back that leans, a headrest and a harness; dir: 1 facing forward, -1 aft
        const seat = (x, z, n, w, dir) => { const S1 = '#46606F', S2 = '#38505E', d = dir || 1; for (const k of [-1, 1]) { tube([[x - 0.18 * d, FL, z + k * w * 0.7], [x - 0.12 * d, FL + 0.32, z + k * w * 0.7]], 0.016, o(n, LIP), 8); tube([[x + 0.2 * d, FL, z + k * w * 0.7], [x + 0.14 * d, FL + 0.32, z + k * w * 0.7]], 0.016, o(n, LIP), 8); }
          soft([x, FL + 0.38, z], [0.24, 0.07, w], o(n, S1, MAT.matte)); soft([x - 0.24 * d, FL + 0.74, z], [0.07, 0.34, w], o(n, S1, MAT.matte), 0.14 * d); soft([x - 0.38 * d, FL + 1.17, z], [0.05, 0.1, w * 0.62], o(n, S2, MAT.matte), 0.03 * d);
          for (const k of [-1, 1]) tube([[x - 0.15 * d, FL + 0.48, z + k * w * 0.45], [x - 0.24 * d, FL + 0.8, z + k * w * 0.38], [x - 0.29 * d, FL + 1.04, z + k * w * 0.3]], 0.016, o(n, '#E9ECEE', MAT.matte), 6); };
        // twelve places in the cabin: three rows of four
        for (const x of [1.3, 0.3, -1.1]) for (const z of [-0.76, -0.26, 0.26, 0.76]) seat(x, z, 12, 0.21);
        for (const z of [-0.5, 0.5]) {
          seat(2.62, z, 8, 0.24);
          // the cyclic between the pilot's knees and the collective at the left hand
          tube([[3.1, FL, z], [3.08, FL + 0.2, z], [3.0, FL + 0.44, z], [3.02, FL + 0.56, z]], 0.016, o(10, DARK), 10); tube([[3.02, FL + 0.52, z], [3.04, FL + 0.66, z]], 0.028, o(10, '#22313C'), 12);
          tube([[2.42, FL + 0.16, z - 0.32], [2.86, FL + 0.38, z - 0.32]], 0.018, o(10, DARK), 10); tube([[2.8, FL + 0.35, z - 0.32], [2.96, FL + 0.43, z - 0.32]], 0.03, o(10, '#22313C'), 12);
          for (const k of [-0.11, 0.11]) bx(3.5, 3.56, FL + 0.06, FL + 0.22, z + k - 0.05, z + k + 0.05, o(8, '#2A3238'));
        }
        // the panel: a body under a rounded hood, two wide screens and the console between the seats
        { const wp = (x, y, m) => Math.min(m, half(x, y) - 0.05), row1 = [[3.4, 0.1], [3.42, -0.42], [3.6, -0.5]]; skin(row1.map(([x, y]) => { const w = wp(3.62, y, 0.88); return [-w, 0, w].map((z) => [x, y, z]); }), o(11, '#48555F', MAT.matte), () => [3.9, 0, 0]);
          skin([[3.36, 0.1], [3.3, 0.115], [3.31, 0.14], [3.42, 0.155], [3.66, 0.13], [3.86, 0.05]].map(([x, y]) => Array.from({ length: 13 }, (_, k) => { const u = k / 6 - 1, w = wp(x + 0.05, y, 0.92); return [x + 0.04 * (1 - u * u), y - 0.03 * u * u, u * w]; })), o(11, '#2A3238', MAT.matte), () => [3.6, -0.1, 0]);
          for (const z of [-0.42, 0.42]) { const r = (z0, z1, y0, y1, d, co) => A([[3.4 - d, y0, z + z0], [3.4 - d, y0, z + z1], [3.4 - d, y1, z + z1], [3.4 - d, y1, z + z0]].map(V), Object.assign({ ref: V([4, y0, z]) }, o(11, co, MAT.light)));
            bx(3.372, 3.42, -0.29, 0.05, z - 0.3, z + 0.3, o(11, '#1A1F23', MAT.matte)); r(-0.275, 0.275, -0.265, 0.025, 0.03, '#0E1A22'); r(-0.255, -0.02, -0.12, 0.005, 0.034, '#4A9BE0'); r(-0.255, -0.02, -0.245, -0.12, 0.034, '#9A6433'); r(-0.19, -0.085, -0.126, -0.114, 0.038, '#F2C14E'); r(0.02, 0.25, -0.245, 0.005, 0.034, '#123A46'); r(0.13, 0.138, -0.23, -0.01, 0.038, '#D86AD8'); r(0.05, 0.11, -0.09, -0.08, 0.038, '#5AC58A'); r(0.16, 0.22, -0.17, -0.16, 0.038, '#5AC58A'); }
          bx(2.3, 3.42, FL, FL + 0.34, -0.15, 0.15, o(8, '#48555F', MAT.matte)); for (let i = 0; i < 8; i++) for (let j = 0; j < 4; j++) bx(2.42 + i * 0.12, 2.49 + i * 0.12, FL + 0.34, FL + 0.348, -0.115 + j * 0.062, -0.07 + j * 0.062, o(8, (i + j) % 5 ? '#8E9CA5' : '#5AC58A', MAT.light)); }
      },
      // the windscreen in two halves round the nose, with a post between them
      shield: [[9, (() => { const lo = 0.42, hi = PI / 2 - 0.055, at = (u, v) => { const x0 = 3.12 - 0.05 * v, x1 = 4.05 + 0.42 * Math.sin(v * PI / 2), g = lo + (hi - lo) * v; return [X(x0 + (x1 - x0) * u), Math.asin(pw(Math.sin(g)))]; }, L = [], m = 12; for (let i = 0; i < m; i++) L.push(at(i / m, 0)); for (let i = 0; i < m; i++) L.push(at(1, i / m)); for (let i = 0; i < m; i++) L.push(at(1 - i / m, 1)); for (let i = 0; i < m; i++) L.push(at(0, 1 - i / m)); return L; })()]],
      anch: { 1: V([4, 2.38, 1.2]), 2: V([0.1, 2.34, 0.1]), 3: V([0, 2, 0.24]), 4: V([0.04, 1.5, 0.3]), 5: V([-1.0, 1.44, 0.6]), 6: V([1.52, 1.45, 0.7]), 7: V([-2.4, 1.6, 1.0]), 8: V([2.62, -0.3, 0.6]), 9: V([3.8, 0.4, 0.4]), 10: V([3.02, -0.18, 0.5]), 11: V([3.36, -0.1, 0.42]),
        12: V([-1.1, -0.3, 0.8]), 13: V([-1.33, 0.3, 1.18]), 14: V([0.6, -0.6, 1.2]), 15: V([0.1, -0.97, 0.72]), 16: V([-1.7, -1.3, 1.6]), 17: V([3.5, -1.5, 0.2]), 18: V([-4, 0.4, 0.45]), 19: V([-4.4, 1.02, 0]), 20: V([-7.4, 2.6, 0.45]), 21: V([-7.95, 1.8, 0.2]), 22: V([-7.3, 1.2, 0.15]),
        23: V([-5.8, 0.72, 1.0]), 24: V([-5.9, 1.0, 1.75]), 25: V([4.8, -0.98, 0.46]), 26: V([-4.68, 1.2, 0]), 27: V([-3.3, 1.28, 0]) },
      ex: { 1: [0, 95, 0], 2: [0, 72, 0], 3: [0, 52, 0], 4: [0, 30, 0], 5: [0, 34, 45], 6: [30, 20, 30], 7: [-25, 32, 45], 8: [18, 0, 0], 9: [45, 10, 0], 10: [14, 8, 0], 11: [28, 6, 0], 13: [0, 0, 40], 14: [0, 0, 55], 15: [0, -45, 0], 16: [0, -45, 45], 17: [20, -45, 0], 18: [-20, 0, 0],
        19: [-20, 28, 0], 20: [-75, 10, 60], 21: [-75, 10, 30], 22: [-75, 15, 0], 23: [-55, 0, 40], 24: [-55, 0, 75], 25: [40, -10, 10], 26: [-20, 25, 0] },
      T: [500, 190, 0], cam: { home: { yaw: -0.62, pitch: 0.3 }, D: 2600, fw: 960, fh: 560, narrow: { yaw: -1.2, pitch: 0.42, fw: 640, fh: 660 } },
    });
  }

  // Three aircraft without a pilot on board, built from the tables of tools/drawings/uav.py, which writes them here: metres,
  // x forward from the tail, y above the ground, z to the right.
  const UAVS = /*uav*/{
    anka: {"u":82,"x0":147,"length":8.6,"span":17.5,"nose":8.6,"cut":[0.7,8.3],"body":[[0.4,1.92,1.54,0.19],[0.8,1.98,1.42,0.28],[1.5,2.04,1.25,0.37],[2.5,2.07,1.1,0.43],[3.7,2.09,1.0,0.46],[4.8,2.12,0.96,0.48],[5.5,2.22,0.95,0.49],[6.1,2.42,0.95,0.5],[6.7,2.55,0.96,0.5],[7.2,2.5,0.98,0.49],[7.7,2.3,1.03,0.455],[8.1,2.02,1.12,0.38],[8.4,1.76,1.24,0.26],[8.55,1.58,1.35,0.13],[8.6,1.48,1.45,0.02]],"wing":[[0,4.82,3.62,1.98,0.085],[0.46,4.82,3.62,1.99,0.085],[8.55,4.42,3.84,2.2,0.035],[8.75,4.3,3.9,2.205,0.02]],"flap":[0.7,4.2],"ail":[4.4,8.3],"chord":0.73,"tail":[[0.12,1.95,0.98,1.98,0.06],[1.5,1.32,0.72,3.2,0.03],[1.56,1.22,0.76,3.25,0.02]],"tailhinge":0.66,"booms":[],"nac":[],"fin":null,"props":[[0.27,1.73,0,0.92,3,[[0,0.01],[0.06,0.08],[0.16,0.14],[0.3,0.175],[0.42,0.19]]]],"gear":[{"k":"nose","x":7.05,"z":0,"r":0.19,"w":0.13,"top":[7.2,1.05,0]},{"k":"main","x":3.72,"z":1.18,"r":0.23,"w":0.15,"top":[4.0,1.12,0.34]}],"ball":[7.95,0.87,0.235,1.12],"scoop":[[0.75,1.98,1.9,0.05],[1.1,2.18,1.9,0.13],[1.6,2.33,1.95,0.17],[2.05,2.36,1.98,0.165],[2.12,2.34,2.02,0.15]],"belly":[[5.0,1.0,0.94,0.05],[5.25,1.0,0.82,0.24],[5.7,1.0,0.72,0.32],[6.15,1.0,0.75,0.3],[6.45,1.0,0.85,0.2],[6.6,1.0,0.94,0.05]],"dish":[6.62,2.0,0.36],"radar":null,"tank":[4.25,5.35,1.22,1.9,0.3],"wtank":null,"engine":[0.72,1.75],"avionics":[7.1,7.75,1.2,1.62,0.26],"batt":[6.2,6.8,1.08,1.4,0.24],"blades":[[5.1,2.12,2.42],[3.0,1.06,0.82]],"pitot":[8.0,1.62,0.36],"glow":[[7.55,0.0]],"p":{"ball":1,"pitot":2,"comp":3,"dish":4,"batt":5,"fus":6,"ngear":7,"belly":8,"tank":9,"wing":10,"flap":11,"ail":12,"light":13,"mgear":14,"ant":15,"scoop":16,"eng":17,"prop":18,"tail":19,"rudv":20}},
    tb2: {"u":122,"x0":110,"length":6.4,"span":12,"nose":6.28,"cut":[1.75,6.1],"body":[[1.6,1.24,0.92,0.165],[1.85,1.29,0.85,0.24],[2.3,1.33,0.77,0.33],[2.9,1.345,0.7,0.42],[3.6,1.335,0.665,0.47],[4.3,1.27,0.665,0.46],[4.9,1.175,0.69,0.39],[5.4,1.075,0.72,0.29],[5.8,0.995,0.755,0.195],[6.1,0.935,0.79,0.11],[6.24,0.9,0.82,0.055],[6.28,0.87,0.85,0.01]],"wing":[[0,4.45,2.72,0.87,0.11],[0.42,4.2,2.72,0.875,0.1],[0.85,3.66,2.76,0.895,0.07],[5.85,3.38,2.92,1.19,0.026],[6.0,3.28,2.98,1.2,0.015]],"flap":[1.1,3.1],"ail":[3.3,5.7],"chord":0.72,"tail":[[0,0.52,0.0,2.17,0.055],[0.05,0.54,0.01,2.12,0.055],[0.78,1.0,0.2,0.98,0.05]],"tailhinge":0.66,"booms":[[0.8,[[0.12,0.97,0.87,0.03],[0.3,0.985,0.855,0.06],[1.2,0.985,0.85,0.068],[2.6,0.98,0.84,0.075],[3.3,0.965,0.855,0.06],[3.66,0.93,0.89,0.02]]]],"nac":[],"fin":null,"props":[[1.48,1.08,0,0.63,2,[[1.24,0.01],[1.29,0.06],[1.38,0.115],[1.5,0.15],[1.62,0.165]]]],"gear":[{"k":"nose","x":5.2,"z":0,"r":0.145,"w":0.1,"top":[5.28,0.74,0]},{"k":"main","x":3.05,"z":0.78,"r":0.165,"w":0.11,"top":[3.16,0.76,0.3]}],"ball":[4.62,0.52,0.17,0.7],"scoop":[[1.95,1.29,1.24,0.03],[2.15,1.38,1.24,0.09],[2.45,1.435,1.26,0.12],[2.72,1.435,1.28,0.115],[2.76,1.42,1.3,0.1]],"belly":null,"dish":null,"radar":null,"tank":[2.95,4.05,1.0,1.27,0.33],"wtank":null,"engine":[1.75,2.5],"avionics":[4.75,5.35,0.8,1.02,0.2],"batt":[4.5,4.71,0.8,1.02,0.24],"blades":[[4.0,1.3,1.46],[3.75,0.67,0.54]],"pitot":null,"probe":[6.24,6.4,0.86],"tailcam":[0.5,2.13],"glow":[],"p":{"pitot":1,"comp":2,"ball":3,"ngear":4,"batt":5,"fus":6,"tank":7,"wing":8,"flap":9,"ail":10,"light":11,"mgear":12,"ant":13,"scoop":14,"eng":15,"prop":16,"boom":17,"tail":18,"rudv":19,"tcam":20}},
    akinci: {"u":65,"x0":103,"length":12.2,"span":20,"nose":12.2,"cut":[0.8,11.6],"body":[[0,1.95,1.77,0.05],[0.5,2.0,1.62,0.16],[1.5,2.07,1.42,0.31],[2.8,2.18,1.23,0.45],[4.4,2.34,1.09,0.57],[6.0,2.5,1.03,0.65],[7.4,2.62,1.02,0.69],[8.5,2.62,1.03,0.68],[9.5,2.46,1.05,0.635],[10.4,2.16,1.09,0.54],[11.2,1.82,1.14,0.4],[11.8,1.57,1.2,0.245],[12.1,1.43,1.26,0.12],[12.2,1.35,1.33,0.02]],"wing":[[0,7.75,5.35,1.5,0.16],[0.62,7.7,5.35,1.55,0.15],[1.95,7.2,5.4,2.03,0.13],[2.4,7.1,5.42,2.07,0.12],[8.9,6.55,5.62,2.24,0.045],[9.3,6.42,5.6,2.32,0.038],[9.7,6.12,5.55,2.52,0.028],[10,5.8,5.5,2.78,0.015]],"flap":[2.65,5.5],"ail":[5.7,8.7],"chord":0.74,"tail":[[0.08,1.85,0.62,1.76,0.06],[2.5,1.3,0.66,1.62,0.03],[2.6,1.15,0.7,1.615,0.02]],"tailhinge":0.64,"booms":[],"nac":[[1.95,[[4.95,2.08,1.95,0.04],[5.4,2.2,1.82,0.17],[6.2,2.33,1.66,0.28],[7.0,2.37,1.58,0.315],[7.7,2.32,1.62,0.29],[8.05,2.25,1.72,0.22],[8.12,2.22,1.78,0.2]]]],"fin":{"fin":[[2.75,2.12],[1.42,4.02],[1.32,4.1],[0.72,4.1],[0.86,1.95]],"rud":[[0.72,4.02],[0.34,4.02],[0.3,1.98],[0.85,2.02]],"hw":0.05},"props":[[8.24,2.0,1.95,1.02,5,[[8.12,0.2],[8.25,0.19],[8.4,0.14],[8.52,0.07],[8.57,0.01]]]],"gear":[{"k":"nose","x":10.15,"z":0,"r":0.25,"w":0.17,"top":[10.05,1.12,0]},{"k":"main","x":5.85,"z":1.35,"r":0.34,"w":0.2,"top":[6.3,1.62,0.95]}],"ball":[9.15,0.86,0.26,1.1],"scoop":null,"belly":null,"dish":[8.35,2.08,0.42],"radar":[11.32,1.47,0.27],"tank":[4.9,7.1,1.74,2.28,0.44],"wtank":[2.7,6.0],"engine":[6.35,7.95],"avionics":[9.7,10.7,1.3,1.72,0.32],"batt":null,"blades":[[5.2,2.41,2.68],[3.6,1.16,0.92],[7.0,2.6,2.86]],"pitot":[11.35,1.62,0.37],"glow":[],"p":{"radar":1,"pitot":2,"comp":3,"ngear":4,"ball":5,"dish":6,"fus":7,"wing":8,"tip":9,"flap":10,"ail":11,"light":12,"tank":13,"eng":14,"intake":15,"exh":16,"prop":17,"mgear":18,"ant":19,"fin":20,"rud":21,"stab":22,"elev":23}} }/*end uav*/;
  function uav(key) {
    const q = UAVS[key], p = q.p, u = q.u, X = (x) => q.x0 + u * x, Y = (y) => 316 - u * y, Z = (z) => u * z, BODY = '#EEF0F0', MATT = '#4A5A66', TIP = '#E07B2A', FINC = '#1C3A4F', FINS = '#2C5068';
    const st = (t) => t.map(([x, a, b, w]) => [X(x), Y(a), Y(b), Z(w)]), foil = (t, k) => t.map(([z, le, te, y, h]) => [Z(z), X(le), X(te), Y(y), Z(h) * (k || 1)]);
    const at = (t, x) => { let i = 1; while (i < t.length - 1 && t[i][0] < x) i++; const a = t[i - 1], b = t[i], v = Math.max(0, Math.min(1, (x - a[0]) / (b[0] - a[0]))); return a.slice(1).map((c, j) => lerp(c, b[j + 1], v)); };
    const W = q.wing, L = q.tail, F0 = q.flap.map(Z), A0 = q.ail.map(Z), vt = !q.fin, pr = q.props[0], push = !q.nac.length, zt = Z(W[W.length - 2][0]), tk = q.wtank && q.wtank.map(Z);
    const spin = pr[5].map(([x, r]) => [X(x), Z(r)]), wing = [0, -20, 90], tail = push ? [-30, 45, 40] : [-60, 0, 45];
    const mid = (b, c, d) => [X(b), Y(c), Z(d || 0)], wa = (z, f) => { const [le, te, y] = at(W, z); return [X(lerp(le, te, f)), Y(y) - 3, Z(z)]; }, ta = (z, f) => { const [le, te, y] = at(L, z); return [X(lerp(le, te, f)), Y(y), Z(z)]; };
    const bh = (x) => at(q.body, x), g0 = q.gear[0], g1 = q.gear[1], [cx, cy, cr, ct] = q.ball, fx = push ? (key === 'anka' ? 2.8 : 5.6) : 3.4;
    const anch = { ball: mid(cx + cr * 0.5, cy, cr * 0.8), comp: mid((q.avionics[0] + q.avionics[1]) / 2, q.avionics[3], 0), fus: mid(fx, bh(fx)[0] - 0.1, bh(fx)[2] * 0.7), tank: mid((q.tank[0] + q.tank[1]) / 2, q.tank[3], 0), wing: wa(W[W.length - 2][0] * (push ? 0.55 : 0.42), 0.3),
      flap: wa((q.flap[0] + q.flap[1]) / 2, 0.88), ail: wa((q.ail[0] + q.ail[1]) / 2, 0.88), light: wa(W[W.length - 1][0], 0.4), ngear: mid(g0.x, g0.r, g0.w), mgear: mid(g1.x, g1.r, g1.z + g1.w / 2), ant: mid(q.blades[0][0], q.blades[0][2], 0), prop: [X(pr[0]), Y(pr[1] + pr[3] * 0.8), Z(pr[2])],
      pitot: q.pitot ? mid(q.pitot[0] + 0.3, q.pitot[1] - 0.05, q.pitot[2] + 0.05) : mid(q.probe[1], q.probe[2]) };
    const ex = { ball: [25, -45, 0], comp: [20, 40, 0], tank: [0, 50, 0], wing, flap: [-25, -20, 90], ail: [-25, -20, 90], light: wing, ngear: [10, -50, 0], mgear: [0, -60, 45], ant: [0, 30, 0], prop: push ? [-80, 0, 0] : [80, -20, 90], pitot: [35, 10, 0] };
    if (q.dish) { anch.dish = mid(q.dish[0], q.dish[1]); ex.dish = [15, 60, 0]; }
    if (q.batt) { anch.batt = mid((q.batt[0] + q.batt[1]) / 2, q.batt[3]); ex.batt = [15, -40, 0]; }
    if (q.belly) { anch.belly = mid(5.75, 0.75); ex.belly = [0, -50, 0]; }
    if (q.scoop) { const c = q.scoop[q.scoop.length - 2]; anch.scoop = mid(c[0] - 0.2, c[1]); ex.scoop = [0, 40, 0]; }
    if (push) { anch.eng = mid((q.engine[0] + q.engine[1]) / 2, pr[1] + 0.15); ex.eng = [-20, 30, 0]; const z = key === 'anka' ? 0.9 : 0.35; anch.tail = ta(z, 0.3); anch.rudv = ta(z, 0.86); ex.tail = tail; ex.rudv = [tail[0] - 25, tail[1], tail[2]]; }
    else {
      const z = q.nac[0][0]; anch.eng = mid(6.8, 2.37, z); anch.intake = mid(8.1, 1.62, z); anch.exh = mid(7.35, 1.82, z + 0.33); anch.radar = mid(11.35, 1.5); anch.tip = wa(9.85, 0.5); anch.fin = mid(1.4, 3.2, 0.05); anch.rud = mid(0.55, 3.2, 0.04); anch.stab = ta(1.5, 0.3); anch.elev = ta(1.7, 0.85);
      Object.assign(ex, { eng: [25, -20, 90], intake: [45, -35, 90], exh: [25, -20, 110], radar: [60, 0, 0], tip: [0, -10, 120], light: [0, -10, 120], fin: [-30, 55, 0], rud: [-65, 55, 0], stab: tail, elev: [-90, 0, 45] });
    }
    if (q.booms.length) { anch.boom = mid(1.7, 0.98, q.booms[0][0]); ex.boom = [-30, -10, 40]; anch.tcam = mid(q.tailcam[0] + 0.1, q.tailcam[1]); ex.tcam = [15, 60, 0]; }
    const num = (o) => Object.fromEntries(Object.entries(o).map(([k, v]) => { if (!p[k]) throw new Error(key + ' ' + k); return [p[k], v]; }));
    return aircraft({
      p: { radome: q.radar ? p.radar : p.fus, fus: p.fus, eng: p.eng, prop: p.prop, exh: p.exh, fin: p.fin, rud: p.rud, ant: p.ant },
      skin: BODY, skin2: '#C9D2D7', fus: st(q.body), hw: 99, radome: q.radar ? X(11.05) : 2000, cut: q.cut.map(X), noDoors: true, doors: [], decks: [],
      boxes: [],
      // the tank: a flexible bag with round ends
      fair: [{ n: p.tank, z: 0, co: TANK, st: ((t) => { const [x0, x1, y0, y1, w] = t, c = (y0 + y1) / 2, h = (y1 - y0) / 2, e = Math.min(0.22, (x1 - x0) / 4); return st([[0, 0.05], [0.1, 0.5], [0.35, 0.8], [1, 1]].map(([a, k]) => [x0 + a * e, c + h * k, c - h * k, w * k]).concat([[1, 1], [0.35, 0.8], [0.1, 0.5], [0, 0.05]].map(([a, k]) => [x1 - a * e, c + h * k, c - h * k, w * k]))); })(q.tank) }, ...q.booms.flatMap(([z, t]) => [1, -1].map((s) => ({ n: p.boom, z: Z(z) * s, co: '#DDE3E6', st: st(t) }))), ...(q.belly ? [{ n: p.belly, z: 0, co: MATT, st: st(q.belly) }] : []), ...(q.scoop ? [{ n: p.scoop, z: 0, co: '#DDE3E6', ci: '#161D22', st: st(q.scoop) }] : []),
        ...q.nac.flatMap(([z]) => [1, -1].map((s) => ({ n: p.intake, z: Z(z) * s, co: '#C9D2D7', st: st([[6.75, 1.68, 1.62, 0.03], [7.2, 1.74, 1.52, 0.12], [7.7, 1.76, 1.48, 0.17], [8.1, 1.75, 1.5, 0.16]]) })))],
      wing: { st: foil(W), br: [...F0, ...A0, ...(tk || [])], tank: tk && { z0: tk[0], z1: tk[1], n: p.tank, ex: [0, 5, 90] }, tip: { n: p.tip || p.wing, co: TIP },
        part: (z, v, up, sg) => {
          if (v > 0.76 && span(F0[0], F0[1], z)) return { n: p.flap, co: SURF, nl: true };
          if (v > 0.76 && span(A0[0], A0[1], z)) return { n: p.ail, co: SURF2, nl: true };
          if (push ? z > zt : z > Z(9.3)) return { n: p.tip || p.wing, co: push ? TIP : WINGC, nl: true, host: p.wing };
          return { n: p.wing, co: v < 0.03 ? '#A9B5BC' : up ? WINGC : WINGL, nl: true, tag: tk && up && sg > 0 && v > 0.12 && v < 0.6 && span(tk[0], tk[1], z) ? 1 : 0 };
        } },
      props: [{ z: Z(pr[2]), y: Y(pr[1]), x: X(pr[0]), r: Z(pr[3]), bl: pr[4], c: Z(push ? 0.055 : 0.075), r0: Z(push ? 0.1 : 0.14), aft: push, spin, ...(push ? {} : { st: st(q.nac[0][1]), exh: [[7.25, 1.72], [7.6, 1.72], [7.6, 1.9], [7.25, 1.9]].map(([x, y]) => [X(x), Y(y)]) }) }],
      fin: q.fin ? { fin: q.fin.fin.map(([x, y]) => [X(x), Y(y)]), rud: q.fin.rud.map(([x, y]) => [X(x), Y(y)]), hw: Z(q.fin.hw), co: FINC, rco: FINS } : {},
      stab: { st: foil(L, vt ? 1.3 : 1), br: vt ? [] : [Z(0.25), Z(2.45)], tip: { n: vt ? p.tail : p.stab, co: vt ? (key === 'anka' ? TIP : FINC) : WINGC }, part: (z, v, up) => (vt ? (v > 0.68 ? { n: p.rudv, co: FINS, nl: true } : { n: p.tail, co: FINC, nl: true }) : v > 0.68 && span(Z(0.25), Z(2.45), z) ? { n: p.elev, co: SURF, nl: true } : { n: p.stab, co: up ? WINGC : WINGL, nl: true }) },
      gear: q.gear.map((g) => ({ n: g.k === 'nose' ? p.ngear : p.mgear, mirror: !!g.z, x: [X(g.x)], y: Y(g.r), r: Z(g.r), w: Z(g.w), zs: [Z(g.z)] })),
      lights: [1, -1].map((s) => { const t = W[W.length - 1]; return [p.light, X(t[1]) - 3, Y(t[3]), (Z(t[0]) + 1.5) * s, s > 0 ? GREEN : RED, p.tip || p.wing]; }),
      ant: q.blades.map(([x, a, b]) => { const d = b > a ? 0.03 : -0.03; return [[X(x + 0.1), Y(a - d)], [X(x - 0.14), Y(a - d)], [X(x - 0.2), Y(b)], [X(x - 0.06), Y(b)]]; }),
      extra: ({ A, box, rod, F, sec }) => {
        const o = (n, co, m) => ({ n, co, nl: true, m }), M = (x, y, z) => [X(x), Y(y), Z(z)];
        const ball = (c, r, col, n, sm) => { const m = 32, w = 16, P = (i, k) => { const a = i / w * PI, b = k / m * 2 * PI; return [c[0] + r * Math.sin(a) * Math.cos(b), c[1] - r * Math.cos(a), c[2] + r * Math.sin(a) * Math.sin(b)]; };
          for (let i = 0; i < w; i++) for (let k = 0; k < m; k++) A([P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1)], Object.assign({ ref: c, sm }, o(n, col(i)))); };
        // the camera turret: a drum under the skin, the ball with its seam, and three round windows that look ahead and down
        const c = M(cx, cy, 0), R = Z(cr), n = p.ball; rod([c[0], Y(ct), 0], [c[0], c[1] - R * 0.35, 0], R * 0.9, o(n, '#C9D2D7'), 16, true);
        ball(c, R, (i) => (i === 7 ? '#1D262E' : '#5E6E78'), n, 9600);
        for (const [a, e, r, co] of [[0.5, 0.28, 0.36, '#1B394E'], [-0.42, 0.18, 0.26, '#6B3A2A'], [-0.12, 0.72, 0.17, '#1B394E']]) {
          const d = [Math.cos(e) * Math.cos(a), Math.sin(e), Math.cos(e) * Math.sin(a)], k = Math.sqrt(1 - r * r), at = (h) => c.map((v, j) => v + d[j] * R * h);
          rod(at(k - 0.06), at(k + 0.07), r * R, o(n, '#B4BEC4'), 14, true); rod(at(k + 0.05), at(k + 0.09), r * R * 0.78, o(n, co, MAT.window), 14, true); }
        // the legs: a cylinder, the bright piston in it, a brace, and an axle or a fork to the wheel
        for (const g of q.gear) for (const sg of g.z ? [1, -1] : [1]) {
          const nn = g.k === 'nose' ? p.ngear : p.mgear, [tx, ty, tz] = g.top, k = u / 65, a = M(tx, ty, tz * sg), zi = g.z ? g.z - g.w / 2 - 0.05 : 0, e = M(g.x + 0.02, g.r + (g.z ? 0.02 : g.r + 0.05), zi * sg), m = a.map((v, j) => lerp(v, e[j], 0.58));
          rod(a, m, 3.1 * k, o(nn, LIP), 10, true); rod(a.map((v, j) => lerp(v, e[j], 0.5)), e, 2 * k, o(nn, '#D3DADE'), 10, true);
          rod(M(tx - 0.42, ty + 0.02, tz * sg), a.map((v, j) => lerp(v, e[j], 0.5)), 1.2 * k, o(nn, LIP), 7, true);
          if (g.z) { rod(e, M(g.x, g.r, g.z * sg), 1.7 * k, o(nn, LIP), 8, true); const y = lerp(ty, g.r, 0.3); rod(M(lerp(tx, g.x, 0.3), y, lerp(tz, zi, 0.3) * sg), M(tx + 0.3, ty + 0.02, tz * sg), 1.1 * k, o(nn, LIP), 6, true); }
          else { const h = g.w / 2 + 0.04; rod([e[0], e[1], -Z(h)], [e[0], e[1], Z(h)], 1.6 * k, o(nn, LIP), 8, true); for (const d of [h, -h]) rod([e[0], e[1], Z(d)], M(g.x, g.r, d), 1.3 * k, o(nn, LIP), 8, true); rod(M(g.x, g.r, -h), M(g.x, g.r, h), 1.1 * k, o(nn, '#D3DADE'), 7, true); }
        }
        // the airspeed probe
        if (q.pitot) { const [x, y] = q.pitot, z = sec(F, X(x)), yc = (z[0] + z[1]) / 2, s = (Y(y) - yc) / ((z[1] - z[0]) / 2), w = z[2] * Math.sqrt(1 - s * s); for (const sg of [1, -1]) { rod([X(x) - 1, Y(y), (w - 1.5) * sg], [X(x) + 5, Y(y), (w + 4) * sg], 1, o(p.pitot, LIP), 7, true); rod([X(x) + 4, Y(y), (w + 4) * sg], [X(x + 0.36), Y(y), (w + 4) * sg], 0.9, o(p.pitot, LIP), 7, true); } }
        else rod(M(q.probe[0] - 0.05, q.probe[2], 0), M(q.probe[1], q.probe[2], 0), 1.1, o(p.pitot, LIP), 8, true);
        // the flight computers on their shelf, each with a row of small lamps, and the batteries
        { const [x0, x1, y0, y1, w] = q.avionics, k = 3, d = (x1 - x0) / k; box(X(x0), X(x1), Y(y0), Y(y0) + 1.5, -Z(w), Z(w), o(p.comp, LIP));
          for (let i = 0; i < (key === 'anka' ? 2 : 3); i++) { const a = X(x0 + i * d) + 1.5, b = X(x0 + (i + 1) * d) - 1.5; box(a, b, Y(y1), Y(y0), -Z(w), Z(w), o(p.comp, i % 2 ? '#4A5F6C' : '#55636D')); for (let j = 0; j < 4; j++) { const yy = lerp(Y(y1), Y(y0), 0.2 + j * 0.2); box(lerp(a, b, 0.2), lerp(a, b, 0.7), yy, yy + 1.4, Z(w), Z(w) + 0.5, o(p.comp, j % 3 ? '#5AC58A' : '#E8A24B', MAT.light)); } } }
        if (q.batt) { const [x0, x1, y0, y1, w] = q.batt; for (const s of [0, 1]) { const a = -Z(w) + s * (Z(w) + 1), b = a + Z(w) - 1; box(X(x0), X(x1), Y(y1), Y(y0), a, b, o(p.batt, '#3B79A8')); for (const t of [0.25, 0.75]) rod([lerp(X(x0), X(x1), t), Y(y1) - 3, (a + b) / 2], [lerp(X(x0), X(x1), t), Y(y1), (a + b) / 2], 2, o(p.batt, t < 0.5 ? '#D0453A' : '#22323D'), 8, true); } }
        // the satellite dish on its turning foot, tilted up to one side
        if (q.dish) { const [x, y, r] = q.dish, f = M(x, y, 0), t = 0.55, D = Z(r) * 0.92, P = (i, j) => { const a = j / 32 * 2 * PI, v = i / 6, z = D * v * Math.sin(a), h = D * 0.34 * v * v, l = D * v * Math.cos(a); return [f[0] + l * Math.cos(t) + h * Math.sin(t), f[1] - h * Math.cos(t) + l * Math.sin(t), z]; };
          for (let i = 0; i < 6; i++) for (let j = 0; j < 32; j++) A([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], Object.assign({ ref: [f[0] + 90, f[1] - 150, 0], sm: 9601, ci: '#F3F5F5' }, o(p.dish, '#8FA3AF')));
          rod(f, [f[0] + D * 0.7 * Math.sin(t), f[1] - D * 0.7 * Math.cos(t), 0], 1.4, o(p.dish, DARK), 8, true); ball([f[0] + D * 0.7 * Math.sin(t), f[1] - D * 0.7 * Math.cos(t), 0], 2.8, () => TIP, p.dish, 9602);
          rod([f[0], f[1] + 1, 0], [f[0], f[1] + D * 0.75, 0], 3, o(p.dish, LIP), 10, true); rod([f[0], f[1] + D * 0.72, 0], [f[0], f[1] + D * 0.86, 0], D * 0.5, o(p.dish, '#55636D'), 16, true); }
        // the piston engine: crankcase, cylinders with fins, the shaft and the exhaust
        if (push) { const [e0, e1] = q.engine, y = pr[1], tr = key === 'anka', h = tr ? 0.15 : 0.12; rod(M(pr[0], y, 0), M(e0 + 0.12, y, 0), 2.6, o(p.eng, LIP), 10, true); rod(M(e0 + 0.08, y, 0), M(e0 + 0.18, y, 0), Z(h) * 0.9, o(p.eng, '#7D8A93'), 16, true);
          box(X(e0 + 0.18), X(e1), Y(y + h * 0.8), Y(y - h), -Z(h * 0.8), Z(h * 0.8), o(p.eng, '#6C7A84'));
          const k = tr ? 4 : 2; for (let i = 0; i < k; i++) { const x = lerp(e0 + 0.28, e1 - 0.1, (i + 0.5) / k);
            if (tr) { box(X(x - 0.07), X(x + 0.07), Y(y + h * 1.45), Y(y + h * 0.8), -Z(0.07), Z(0.07), o(p.eng, '#8E9CA5')); rod(M(x, y + h * 0.6, 0.1), M(x, y + h * 0.1, 0.19), 1.8, o(p.eng, '#A58A72'), 8, true); }
            else for (const s of [1, -1]) { rod(M(x, y, 0.08 * s), M(x, y, 0.24 * s), 7, o(p.eng, '#7D8A93'), 14, true); for (let j = 0; j < 4; j++) rod(M(x, y, (0.12 + j * 0.03) * s), M(x, y, (0.13 + j * 0.03) * s), 8.6, o(p.eng, LIP), 14, true); } }
          if (tr) rod(M(e0 + 0.3, y - 0.02, 0.19), M(e1 - 0.05, y - 0.02, 0.19), 2.6, o(p.eng, '#A58A72'), 10, true); }
        // the mouth of an air intake: a bright lip round a dark opening
        const mouth = (x, y1, y0, w, zc, nn) => { const yc = (y0 + y1) / 2, r = (y1 - y0) / 2, P = (a, k, d) => [X(x) + d, Y(yc + r * k * Math.sin(a)), Z(zc + w * k * Math.cos(a))], m = 36, ref = [X(x) - 40, Y(yc), Z(zc)];
          for (let i = 0; i < m; i++) { const a = i / m * 2 * PI, b = (i + 1) / m * 2 * PI; A([P(a, 0.8, 0.3), P(b, 0.8, 0.3), P(b, 1.01, 0.3), P(a, 1.01, 0.3)], Object.assign({ ref }, o(nn, '#EEF1F2'))); } A(Array.from({ length: m }, (_, i) => P(i / m * 2 * PI, 0.82, 0.2)), Object.assign({ ref }, o(nn, '#161D22', MAT.matte))); };
        if (q.scoop) { const t = q.scoop[q.scoop.length - 1]; mouth(t[0], t[1], t[2], t[3], 0, p.scoop); }
        for (const [z] of q.nac) for (const s of [1, -1]) {
          mouth(8.1, 1.75, 1.5, 0.16, z * s, p.intake);
          // the exhaust pipe, bent back along the side of the engine cover
          rod(M(7.5, 1.85, (z + 0.24) * s), M(7.32, 1.82, (z + 0.36) * s), 4.4, o(p.exh, '#A58A72'), 12, true); rod(M(7.32, 1.82, (z + 0.36) * s), M(7.14, 1.81, (z + 0.37) * s), 4.4, o(p.exh, '#A58A72'), 12, true); rod(M(7.142, 1.81, (z + 0.37) * s), M(7.13, 1.81, (z + 0.37) * s), 3.5, o(p.exh, '#1E1A18', MAT.matte), 12, true);
        }
        // the flat radar behind the nose cone
        if (q.radar) { const [x, y, r] = q.radar; rod(M(x - 0.03, y, 0), M(x + 0.03, y, 0), Z(r) * 0.72, o(p.radar, '#3B79A8'), 20, true); for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) if (i * i + j * j < 11) box(X(x + 0.03), X(x + 0.03) + 0.7, Y(y + i * 0.05) - 1.1, Y(y + i * 0.05) + 1.1, Z(j * 0.05) - 1.1, Z(j * 0.05) + 1.1, o(p.radar, '#D7DEE2')); box(X(x - 0.28), X(x - 0.03), Y(y + 0.09), Y(y - 0.09), -Z(0.1), Z(0.1), o(p.radar, '#55636D')); }
        // the small camera on the tail
        if (q.tailcam) { const [x, y] = q.tailcam; rod(M(x - 0.02, y - 0.03, 0), M(x + 0.12, y - 0.045, 0), 4, o(p.tcam, DARK), 12, true); rod(M(x + 0.12, y - 0.045, 0), M(x + 0.13, y - 0.046, 0), 2.8, o(p.tcam, '#7FA3B8', MAT.window), 12, true); }
        // orange tips on the tail
      },
      anch: num(anch), ex: num(ex), T: [X(q.length / 2), Y(key === 'akinci' ? 1.75 : 1.35), 0],
      cam: { home: { yaw: -0.7, pitch: 0.36 }, D: 3400, fw: 1330, fh: 760, narrow: { yaw: -1.15, pitch: 0.42, fw: 900, fh: 960 } },
    });
  }

  const MODELS = { narrowbody, widebody, turboprop, jumbo, regionaljet, bizjet, freighter, fighter, hurkus, gokbey, anka: () => uav('anka'), tb2: () => uav('tb2'), akinci: () => uav('akinci'), trainer, glider, floatplane, waterbomber, helicopter, airlifter, tiltrotor, wbsection, wbcockpit }, BUILT = {};
  const model = (id) => { if (!BUILT[id]) { const M = MODELS[id](); M.turns = M.polys.some((q) => q.rot); M.id = id; BUILT[id] = M; } return BUILT[id]; };
  const V = { yaw: -0.72, pitch: 0.4, zoom: 1, part: 0, hover: 0, numbers: true, peel: 0, spread: 0, spreadTo: 0, cv: null, ui: null, gl: null, M: null, dirty: false, dots: [], cw: 1000, ch: 560, name: String, pick: () => {}, tm: 0, rotors: true, loop: false, t0: 0, vy: 0, vp: 0, zt: 1, held: false, gliding: false, lite: 0, ms: 16 };
  const STILL = !!(typeof window !== 'undefined' && window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  // the propellers and rotors turn slowly while the model is on screen and the page is visible
  function tick(t) {
    if (!V.cv || !V.cv.isConnected || !V.M || !V.M.turns || !V.rotors || document.hidden) { V.loop = false; return; }
    pace(t - V.t0); V.tm += Math.min(0.05, Math.max(0, (t - V.t0) / 1000)); V.t0 = t; draw(); requestAnimationFrame(tick);
  }
  // a device that cannot keep up draws without the mirror image, and then at a lower resolution
  function pace(ms) {
    if (ms <= 0 || ms > 250) return;
    V.ms = (V.ms || 16) * 0.92 + ms * 0.08; if (V.ms > 34 && (V.lite || 0) < 2) { V.lite = (V.lite || 0) + 1; V.ms = 16; size(); }
  }
  // after a flick the model turns on and slows down, and zooming glides to its new size
  function glide() {
    if (V.gliding || STILL) return; V.gliding = true; let last = performance.now();
    const step = (t) => {
      const cv = V.cv, dt = Math.min(50, Math.max(1, t - last)); last = t; if (!cv || !cv.isConnected) { V.gliding = false; return; }
      pace(dt); const k = Math.exp(-dt / 260);
      if (!V.held) { V.yaw += V.vy * dt; V.pitch = Math.max(-0.25, Math.min(1.45, V.pitch + V.vp * dt)); V.vy *= k; V.vp *= k; }
      V.zoom *= Math.pow(V.zt / V.zoom, 1 - Math.exp(-dt / 90)); draw();
      if (Math.abs(V.vy) + Math.abs(V.vp) > 2e-5 || Math.abs(V.zt / V.zoom - 1) > 0.002) requestAnimationFrame(step); else { V.vy = V.vp = 0; V.zoom = V.zt; V.gliding = false; redraw(); }
    };
    requestAnimationFrame(step);
  }
  const zoomTo = (z, now) => { V.zt = Math.max(0.6, Math.min(5, z)); if (now || STILL) { V.zoom = V.zt; redraw(); } else glide(); };
  function turnOn() { if (!V.loop && V.cv && V.M && V.M.turns && V.rotors && !document.hidden) { V.loop = true; V.t0 = performance.now(); requestAnimationFrame(tick); } }
  if (typeof document !== 'undefined') document.addEventListener('visibilitychange', turnOn);
  const hidden = (n) => V.M.tag[n] && V.M.tag[n] <= V.peel;
  function cam(w, h) {
    const M = V.M, TT = V.at || M.T, cy = Math.cos(V.yaw), sy = Math.sin(V.yaw), cp = Math.cos(V.pitch), sp = Math.sin(V.pitch);
    const rot = (v) => { const x1 = v[0] * cy + v[2] * sy, z1 = -v[0] * sy + v[2] * cy; return [x1, v[1] * cp - z1 * sp, v[1] * sp + z1 * cp]; };
    const inv = (r) => { const z1 = -r[1] * sp + r[2] * cp; return [r[0] * cy - z1 * sy, r[1] * cp + r[2] * sp, r[0] * sy + z1 * cy]; };
    const fit = (V.nar && M.narrow) || M, F = M.D * Math.min(w / fit.fw, h / fit.fh) * V.zoom / (1 + M.sp * V.spread), ox = w / 2, oy = h * 0.5;
    const proj = (p) => { const r = rot(sub(p, TT)), k = F / (M.D - r[2]); return [ox + r[0] * k, oy - r[1] * k, r[2]]; };
    const Rm = [[cy, 0, sy], [sy * sp, cp, -cy * sp], [-sy * cp, sp, cy * cp]];
    return { rot, inv, F, ox, oy, proj, Rm };
  }
  // the matrix from the model to clip space, column-major
  function mvp(C, w, h) {
    const M = V.M, R = C.Rm, t = R.map((row) => -dot(row, V.at || M.T)); t[2] -= M.D;
    const n = M.D * 0.03, f = M.D * 4, A = -(f + n) / (f - n), B = -2 * f * n / (f - n), cy0 = 1 - 2 * C.oy / h, sx = 2 * C.F / w, sy0 = 2 * C.F / h;
    const E = [[...R[0], t[0]], [...R[1], t[1]], [...R[2], t[2]], [0, 0, 0, 1]];
    const P = [[sx, 0, 0, 0], [0, sy0, -cy0, 0], [0, 0, A, B], [0, 0, -1, 0]];
    const Mx = P.map((row) => [0, 1, 2, 3].map((j) => row.reduce((s, v, k) => s + v * E[k][j], 0)));
    const out = []; for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) out.push(Mx[i][j]);
    return out;
  }
  // meshes: filled plates (opaque and the see-through cuts), holes, and plate edges
  const Z6 = [0, 0, 0, 0, 0, 0];
  function meshes(M) {
    const fill = [], caps = [], holes = [], lines = [];
    const put = (arr, p, q, n) => { n = n || q.n; arr.push(p[0], p[1], p[2], n[0], n[1], n[2], ...q.co, ...q.ci, q.n0, q.tag + matOf(q) * 0.06, ...q.ex, ...(q.rot || Z6)); };
    for (const q of M.polys) {
      const ix = q.p.map((v, i) => i); if (q.flip) ix.reverse();
      const arr = q.a < 1 ? caps : fill, P = (i) => q.p[ix[i]], N = (i) => q.vn && q.vn[ix[i]];
      for (let i = 1; i < ix.length - 1; i++) { put(arr, P(0), q, N(0)); put(arr, P(i), q, N(i)); put(arr, P(i + 1), q, N(i + 1)); }
      if (!q.nl) for (let i = 0; i < q.p.length; i++) { put(lines, q.p[i], q); put(lines, q.p[(i + 1) % q.p.length], q); }
      if (q.hw) for (const [c, r] of q.hw) for (let i = 1; i < r.length; i++) { put(holes, c, q); put(holes, r[i - 1], q); put(holes, r[i], q); }
    }
    return { fill, caps, holes, lines };
  }
  // a blade with an axis (ra) turns about its centre (rc) by tm times the axis's length
  // mir: the mirror image in the polished floor at height gy; shd: flattened onto the floor, for the shadow
  const VS = 'attribute vec3 p,n,co,ci,e,rc,ra;attribute vec2 m;uniform mat4 M;uniform float spread,gy,shd,mir,tm;varying vec3 vn,vco,vci,vp,vl;varying vec2 vm;'
    + 'vec3 rt(vec3 v,vec3 k,float a){return v*cos(a)+cross(k,v)*sin(a)+k*dot(k,v)*(1.-cos(a));}'
    + 'void main(){vec3 pp=p,nr=n;float s=length(ra);if(s>0.){vec3 k=ra/s;pp=rc+rt(p-rc,k,tm*s);nr=rt(n,k,tm*s);}'
    + 'vec3 q=pp+e*spread;vp=q;vl=p;if(shd>.5){float d=max(0.,q.y-gy);q.x-=d*.12;q.z-=d*.18;q.y=gy;}if(mir>.5)q.y=2.*gy-q.y;gl_Position=M*vec4(q,1.);vn=nr;vco=co/255.;vci=ci/255.;vm=m;}';
  // The light. Everything is worked out in the model's own space, so the surroundings stand still while the aircraft is
  // turned and their reflections slide over it: env() is an airfield on a fair day, a blue sky with thin clouds, a bright
  // horizon with a dark line of trees, and the apron below. A key light from over the viewer's shoulder keeps the side
  // you look at lit. Each material (MAT, in the fraction of m.y) answers in its own way: paint under a clear lacquer,
  // the fuselage skin with its panel joints and rivets, bare metal, dull surfaces, clear glass, lamps, dark windows.
  const FS = '#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\n'
    + 'varying vec3 vn,vco,vci,vp,vl;varying vec2 vm;uniform float sel,hov,peel,alpha,mir,gy,px;uniform vec4 fixc;uniform vec3 eye,key;'
    + 'vec3 env(vec3 r,float b){float y=r.y;vec3 s=mix(vec3(.9,.94,.97),vec3(.29,.49,.77),pow(clamp(y,0.,1.),.55));'
    + 'vec2 c=r.xz/(max(y,0.)+.22);float k=sin(c.x*1.7+sin(c.y*1.3)*1.2)*sin(c.y*2.1+1.+sin(c.x*.9));s=mix(s,vec3(1.),.6*smoothstep(-.1,.9,k)*smoothstep(.03,.3,y));'
    + 'vec3 g=mix(vec3(.66,.67,.66),vec3(.4,.41,.42),clamp(-y*1.6,0.,1.));vec3 t=vec3(.36,.43,.42);'
    + 'return mix(mix(g,t,smoothstep(-.03-b,-.005,y)),s,smoothstep(.02,.05+b,y));}'
    + 'void main(){if(vm.y>.5&&vm.y<peel+.5)discard;'
    + 'if(fixc.a>0.){gl_FragColor=vec4(fixc.rgb*fixc.a,fixc.a);return;}'
    + 'bool f=mir>.5?!gl_FrontFacing:gl_FrontFacing;float mt=floor(fract(vm.y+.01)/.06+.3);'
    + 'vec3 nn=normalize(f?vn:-vn),v=normalize(eye-vp),r=reflect(-v,nn);float nv=max(dot(nn,v),0.),fr=pow(1.-nv,5.),d=max(0.,dot(nn,key)),hl=max(dot(nn,normalize(key+v)),0.),a=alpha;'
    + 'vec3 b=f?vco:vci,c;'
    + 'vec3 am=mix(vec3(.5,.5,.5),vec3(.6,.64,.69),.5+.5*nn.y);vec3 lit=b*(am+vec3(1.,.98,.94)*.46*d);'
    + 'if(mt>4.5&&mt<5.5){c=b*(.92+.12*d);}'
    + 'else if(mt>5.5&&f){c=mix(b*.75,env(r,.02),.2+.75*fr)+vec3(.6)*pow(hl,160.);}'
    + 'else if(mt>3.5&&mt<4.5){float k=.16+.8*fr,sp=.7*pow(hl,160.);c=mix(b*.55,env(r,.02),k/(k+.2));a=clamp(k+.2+sp,0.,1.);c+=vec3(sp);}'
    + 'else if(!f||mt>2.5){c=lit*.94+vec3(.05)*pow(hl,14.);}'
    + 'else if(mt>1.5){vec3 m=env(r,.18);c=mix(lit,b*mix(m,vec3(dot(m,vec3(.333))),.65)*1.35,.6)+vec3(.35)*pow(hl,40.);}'
    + 'else{if(mt>.5){'
    // panel joints round the hull and along it, and the rivets beside them, drawn only as finely as the screen can show
    + 'float w=max(px,.12),q=abs(fract(vl.x/58.+.31)-.5)*58.,ang=atan(vn.y,abs(vn.z)),h=min(abs(ang-.62),min(abs(ang+.38),abs(ang-1.18)))*42.;'
    + 'float j=max(1.-smoothstep(w*.5,w*1.5,q),1.-smoothstep(w*.5,w*1.5,h))*min(1.,.22/w);'
    + 'if(px<.3){vec2 u=vec2(abs(q-1.3),abs(fract(ang*42./2.4)-.5)*2.4),z=vec2(abs(h-1.3),abs(fract(vl.x/2.4)-.5)*2.4);float o=min(length(u),length(z));j=max(j,(1.-smoothstep(.16,.16+px,o))*.6*(1.-px/.3));}'
    + 'lit*=1.-.2*j;}'
    + 'c=mix(lit,env(r,.05),.07+.78*fr)+vec3(.42)*pow(hl,110.)+vec3(.07)*pow(hl,16.);}'
    + 'float h2=abs(vm.x-sel)<.5?.6:(abs(vm.x-hov)<.5?.35:0.);c=mix(c,vec3(.878,.482,.165),h2);if(h2>0.)a=max(a,h2);'
    + 'if(mir>.5){float k=(vp.y-gy)/90.;a=.26*exp(-k*1.5)*step(0.,k+.02);}'
    + 'gl_FragColor=vec4(min(c,vec3(1.))*a,a);}';
  // the floor under the model: a square that carries the soft shadow, and the pass that blurs it
  const QVS = 'attribute vec2 p;uniform mat4 M;uniform vec4 box;uniform float gy,flat_;varying vec2 uv;void main(){uv=p*.5+.5;gl_Position=flat_>.5?vec4(p,0.,1.):M*vec4(box.x+box.z*p.x,gy,box.y+box.w*p.y,1.);}';
  const QFS = '#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\nvarying vec2 uv;uniform sampler2D tx;uniform vec2 st;uniform float amt;'
    + 'void main(){if(amt>0.){float a=texture2D(tx,uv).a*amt;gl_FragColor=vec4(vec3(.043,.133,.2)*a,a);return;}'
    + 'float s=texture2D(tx,uv).a*.1964;s+=(texture2D(tx,uv+st*1.41).a+texture2D(tx,uv-st*1.41).a)*.2969+(texture2D(tx,uv+st*3.29).a+texture2D(tx,uv-st*3.29).a)*.0945+(texture2D(tx,uv+st*5.2).a+texture2D(tx,uv-st*5.2).a)*.0104;gl_FragColor=vec4(0.,0.,0.,s);}';
  const SHN = 512, ATTR = [['p', 3, 0], ['n', 3, 3], ['co', 3, 6], ['ci', 3, 9], ['m', 2, 12], ['e', 3, 14], ['rc', 3, 17], ['ra', 3, 20]];
  function setup(cv) {
    const gl = cv.getContext('webgl', { antialias: true });
    if (!gl) return null;
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
    const link = (vs, fs, as, us) => {
      const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs)); as.forEach((a, i) => gl.bindAttribLocation(pr, i, a)); gl.linkProgram(pr);
      if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) { console.warn(gl.getProgramInfoLog(pr)); return null; }
      const un = {}; for (const u of us) un[u] = gl.getUniformLocation(pr, u); return { pr, un };
    };
    const main = link(VS, FS, ATTR.map((a) => a[0]), ['M', 'sel', 'hov', 'peel', 'alpha', 'fixc', 'spread', 'gy', 'shd', 'mir', 'tm', 'eye', 'key', 'px']);
    const quad = link(QVS, QFS, ['p'], ['M', 'box', 'gy', 'flat_', 'tx', 'st', 'amt']);
    if (!main || !quad) return null;
    const qb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, qb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const target = () => {
      const t = gl.createTexture(), f = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, SHN, SHN, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
      gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f };
    };
    const T = [target(), target()]; gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    return { gl, main, quad, qb, T, shKey: '', bufs: new Map() };
  }
  // the model's vertex buffers on this canvas, made the first time it is drawn there
  function buffers(G, M) {
    let buf = G.bufs.get(M);
    if (!buf) {
      const gl = G.gl, ms = meshes(M); buf = {};
      for (const k in ms) { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(ms[k]), gl.STATIC_DRAW); buf[k] = [b, ms[k].length / 23]; }
      G.bufs.set(M, buf);
    }
    return buf;
  }
  // how far the model reaches over the floor, together and spread apart: [centre x, centre z, half length, half width]
  function reach(M, k) {
    let a = 1e9, b = -1e9, c = 1e9, d = -1e9;
    for (const q of M.polys) for (const v of q.p) { const h = Math.max(0, v[1] - M.ground), x = v[0] + q.ex[0] * k, z = v[2] + q.ex[2] * k; a = Math.min(a, x - h * 0.12); b = Math.max(b, x); c = Math.min(c, z - h * 0.18); d = Math.max(d, z); }
    return [(a + b) / 2, (c + d) / 2, (b - a) / 2 + 40, (d - c) / 2 + 40];
  }
  function draw() {
    V.dirty = false;
    const cv = V.cv, G = V.gl, M = V.M; if (!cv || !cv.isConnected || !G || !M) return;
    const { gl, main, quad } = G, un = main.un, buf = buffers(G, M), w = cv.width, h = cv.height, C = cam(w, h), mx = mvp(C, w, h), floor = M.ground != null ? M.ground - 0.5 - 45 * V.spread : null;
    const run = (k, mode) => {
      const [b, n] = buf[k]; if (!n) return;
      gl.bindBuffer(gl.ARRAY_BUFFER, b); ATTR.forEach(([a, s, off], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, s, gl.FLOAT, false, 92, off * 4); });
      gl.drawArrays(mode, 0, n);
    };
    const square = () => { gl.bindBuffer(gl.ARRAY_BUFFER, G.qb); for (let i = 1; i < 8; i++) gl.disableVertexAttribArray(i); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
    gl.useProgram(main.pr); gl.disable(gl.CULL_FACE); gl.uniform1f(un.gy, floor || 0); gl.uniform1f(un.spread, V.spread); gl.uniform1f(un.tm, V.tm); gl.uniform1f(un.mir, 0); gl.uniform1f(un.shd, 0);
    // the shadow, seen from above into a texture and blurred; made again only when the parts move apart
    const key = M.id + '|' + V.spread.toFixed(2);
    if (floor != null && G.shKey !== key) {
      G.shKey = key; const B = G.box = reach(M, V.spread);
      gl.bindFramebuffer(gl.FRAMEBUFFER, G.T[0].f); gl.viewport(0, 0, SHN, SHN); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND);
      gl.uniformMatrix4fv(un.M, false, [1 / B[2], 0, 0, 0, 0, 0, 0, 0, 0, 1 / B[3], 0, 0, -B[0] / B[2], -B[1] / B[3], 0, 1]);
      gl.uniform1f(un.shd, 1); gl.uniform1f(un.peel, 0); gl.uniform4f(un.fixc, 0, 0, 0, 1); run('fill', gl.TRIANGLES); gl.uniform1f(un.shd, 0);
      gl.useProgram(quad.pr); gl.uniform1f(quad.un.flat_, 1); gl.uniform1f(quad.un.amt, 0); gl.uniform1i(quad.un.tx, 0); gl.activeTexture(gl.TEXTURE0);
      for (let i = 0; i < 4; i++) {
        const src = i % 2, r = 3.2 / 2 / (i < 2 ? 1 : 2); gl.bindFramebuffer(gl.FRAMEBUFFER, G.T[1 - src].f); gl.bindTexture(gl.TEXTURE_2D, G.T[src].t);
        gl.uniform2f(quad.un.st, src ? 0 : r / B[2], src ? r / B[3] : 0); square();
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.useProgram(main.pr);
    }
    gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    const eye = C.inv([0, 0, M.D]).map((v, i) => v + (V.at || M.T)[i]), KL = C.inv(norm([-0.35, 0.6, 0.72]));
    gl.uniformMatrix4fv(un.M, false, mx); gl.uniform3f(un.key, ...KL);
    gl.uniform1f(un.sel, V.part || -9); gl.uniform1f(un.hov, V.hover || -9); gl.uniform1f(un.peel, V.peel); gl.uniform1f(un.px, M.D / C.F);
    gl.uniform1f(un.alpha, 1); gl.uniform4f(un.fixc, 0, 0, 0, 0);
    if (floor != null) {
      const above = eye[1] > floor;
      // the mirror image in the polished floor, fading with the height; left out where the device cannot keep up
      if (above && !V.lite) {
        gl.disable(gl.BLEND); gl.uniform3f(un.eye, eye[0], 2 * floor - eye[1], eye[2]); gl.uniform1f(un.mir, 1); run('fill', gl.TRIANGLES); gl.uniform1f(un.mir, 0);
      }
      gl.enable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.useProgram(quad.pr); gl.uniform1f(quad.un.flat_, 0); gl.uniform1f(quad.un.amt, above ? 0.3 : 0.12); gl.uniform1i(quad.un.tx, 0); gl.uniform1f(quad.un.gy, floor);
      gl.uniformMatrix4fv(quad.un.M, false, mx); gl.uniform4f(quad.un.box, ...G.box); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, G.T[0].t); square();
      gl.useProgram(main.pr); gl.enable(gl.DEPTH_TEST); gl.clear(gl.DEPTH_BUFFER_BIT);
    }
    gl.enable(gl.BLEND); gl.uniform3f(un.eye, eye[0], eye[1], eye[2]);
    gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 2);
    run('fill', gl.TRIANGLES);
    gl.disable(gl.POLYGON_OFFSET_FILL);
    gl.uniform4f(un.fixc, 0.2, 0.26, 0.31, 1); run('holes', gl.TRIANGLES);
    gl.depthMask(false);
    gl.uniform4f(un.fixc, 0.043, 0.133, 0.2, 0.16); run('lines', gl.LINES);
    gl.uniform4f(un.fixc, 0, 0, 0, 0); gl.uniform1f(un.alpha, 0.45); run('caps', gl.TRIANGLES);
    gl.depthMask(true);
    // numbers and the name of the part
    const ui = V.ui; if (!ui) return;
    const g = ui.getContext('2d'), dpr = w / (cv.clientWidth || w), r = 11 * dpr;
    g.clearRect(0, 0, ui.width, ui.height);
    V.dots = [];
    // numbers that would overlap push each other apart, and a thin line leads from a moved number back to its part
    const L = [];
    if (V.numbers) for (const k in M.anch) {
      const n = +k; if (hidden(n)) continue;
      const [w0, e] = M.anch[k], p = C.proj([w0[0] + e[0] * V.spread, w0[1] + e[1] * V.spread, w0[2] + e[2] * V.spread]);
      L.push({ n, ax: p[0], ay: p[1], x: p[0], y: p[1] });
    }
    const gap = 2 * r + 3 * dpr;
    for (let it = 0; it < 60; it++) {
      let moved = false;
      for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) {
        const a = L[i], b = L[j]; let dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy);
        if (d >= gap) continue;
        if (d < 0.01) { dx = Math.cos(j); dy = Math.sin(j); d = 1; }
        const f = (gap - d) / 2 / d; a.x -= dx * f; a.y -= dy * f; b.x += dx * f; b.y += dy * f; moved = true;
      }
      if (!moved) break;
    }
    g.lineWidth = 1.5 * dpr; g.strokeStyle = 'rgba(11,34,51,.75)'; g.fillStyle = '#0B2233';
    for (const l of L) if (Math.hypot(l.x - l.ax, l.y - l.ay) > r * 0.6) {
      g.beginPath(); g.moveTo(l.ax, l.ay); g.lineTo(l.x, l.y); g.stroke();
      g.beginPath(); g.arc(l.ax, l.ay, 2.5 * dpr, 0, 7); g.fill();
    }
    L.sort((a, b) => (a.n === V.part) - (b.n === V.part));
    for (const l of L) {
      const on = l.n === V.part;
      g.beginPath(); g.arc(l.x, l.y, r, 0, 7); g.fillStyle = on ? '#E07B2A' : '#0B2233'; g.fill();
      g.lineWidth = 2 * dpr; g.strokeStyle = '#F3F0E8'; g.stroke();
      g.fillStyle = '#FFFFFF'; g.font = '700 ' + Math.round(11 * dpr) + 'px Inter, system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(String(l.n), l.x, l.y + 0.5 * dpr);
      V.dots.push([l.n, l.x, l.y, r * 1.35]);
    }
    const n = V.hover || V.part;
    if (n && !hidden(n)) {
      const txt = n + '  ' + V.name(n);
      g.font = '600 ' + Math.round(14 * dpr) + 'px Inter, system-ui, sans-serif'; g.textAlign = 'left'; g.textBaseline = 'middle';
      const tw = Math.min(g.measureText(txt).width, w - 44 * dpr), x = 10 * dpr, y = h - 42 * dpr;
      g.fillStyle = 'rgba(11,34,51,.9)'; g.beginPath(); if (g.roundRect) g.roundRect(x, y, tw + 24 * dpr, 30 * dpr, 8 * dpr); else g.rect(x, y, tw + 24 * dpr, 30 * dpr); g.fill();
      g.fillStyle = '#F3F0E8'; g.fillText(txt, x + 12 * dpr, y + 15.5 * dpr, tw);
    }
  }
  const redraw = () => { if (!V.dirty) { V.dirty = true; requestAnimationFrame(draw); } };

  // the part under a point: a number first, else the nearest plate the ray from the eye meets
  function hit(ev) {
    const cv = V.cv, M = V.M, b = cv.getBoundingClientRect(), k = cv.width / b.width, px = (ev.clientX - b.left) * k, py = (ev.clientY - b.top) * k;
    for (const [n, dx, dy, r] of V.dots) if (Math.hypot(dx - px, dy - py) <= r) return n;
    const C = cam(cv.width, cv.height), o = (V.at || M.T).map((v, i) => v + C.inv([0, 0, M.D])[i]), d = C.inv([(px - C.ox) / C.F, -(py - C.oy) / C.F, -1]);
    let best = null, bt = Infinity;
    for (const q of M.polys) {
      if (q.cap || (q.tag && q.tag <= V.peel)) continue;
      const den = dot(q.n, d); if (Math.abs(den) < 1e-9) continue;
      const sh = q.ex.map((v) => v * V.spread), t = dot(q.n, sub([q.c[0] + sh[0], q.c[1] + sh[1], q.c[2] + sh[2]], o)) / den; if (t <= 0 || t >= bt) continue;
      const P = [o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t], ax = q.n.map(Math.abs), drop = ax[0] > ax[1] ? (ax[0] > ax[2] ? 0 : 2) : (ax[1] > ax[2] ? 1 : 2);
      const [i, j] = [0, 1, 2].filter((a) => a !== drop), pp = q.p.map((v) => [v[0] + sh[0], v[1] + sh[1], v[2] + sh[2]]);
      let c = false;
      for (let a = 0, e = pp.length - 1; a < pp.length; e = a++) {
        const yi = pp[a][j], yj = pp[e][j];
        if ((yi > P[j]) !== (yj > P[j]) && P[i] < (pp[e][i] - pp[a][i]) * (P[j] - yi) / (yj - yi) + pp[a][i]) c = !c;
      }
      if (c) { best = q.n0; bt = t; }
    }
    return best || null;
  }
  function size() {
    const cv = V.cv; if (!cv) return;
    const dpr = Math.min(V.lite > 1 ? 1.25 : 2, window.devicePixelRatio || 1), w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr);
    if (w && h && (w !== cv.width || h !== cv.height)) { cv.width = w; cv.height = h; V.cw = w; V.ch = h; }
    if (V.ui && (V.ui.width !== cv.width || V.ui.height !== cv.height)) { V.ui.width = cv.width; V.ui.height = cv.height; }
    redraw();
  }
  // the view a model opens with; narrow frames (phones) get their own, closer to bow-on
  function home() {
    const M = V.M, cv = V.cv;
    V.nar = !!(M.narrow && cv && cv.clientWidth && cv.clientWidth / cv.clientHeight < 1.25);
    const H = V.nar ? M.narrow : M.home;
    Object.assign(V, { yaw: H.yaw, pitch: H.pitch, zoom: 1, zt: 1, vy: 0, vp: 0, at: null });
  }
  // a short turn when a model opens, so it is clear that it moves
  function spin() {
    const cv = V.cv, t0 = performance.now(), y1 = V.yaw;
    const step = (t) => { const f = Math.min(1, (t - t0) / 900), e2 = 1 - Math.pow(1 - f, 3); V.yaw = y1 + 0.5 * (1 - e2); draw(); if (f < 1 && V.cv === cv) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }
  function attach(cv) {
    V.cv = cv; V.gl = setup(cv);
    const pts = new Map(); let pinch = null, moved = 0, last = 0;
    cv.addEventListener('pointerdown', (e) => {
      try { cv.setPointerCapture(e.pointerId); } catch (er) { /* a pointer the browser does not track */ } pts.set(e.pointerId, [e.clientX, e.clientY]); moved = 0;
      if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), z: V.zoom }; }
      V.held = true; V.vy = V.vp = 0; last = performance.now(); cv.style.cursor = 'grabbing';
    });
    cv.addEventListener('pointermove', (e) => {
      if (!pts.has(e.pointerId)) {
        if (e.pointerType === 'mouse') { const n = hit(e) || 0; if (n !== V.hover) { V.hover = n; redraw(); } }
        return;
      }
      const [px, py] = pts.get(e.pointerId), dx = e.clientX - px, dy = e.clientY - py;
      pts.set(e.pointerId, [e.clientX, e.clientY]);
      if (pts.size === 2 && pinch) {
        const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]);
        zoomTo(pinch.z * d / pinch.d, true); V.vy = V.vp = 0; moved += 99;
      } else if (pts.size === 1) {
        moved += Math.abs(dx) + Math.abs(dy);
        V.yaw += dx * 0.009; V.pitch = Math.max(-0.25, Math.min(1.45, V.pitch + dy * 0.007));
        const now = performance.now(), dt = Math.max(4, now - last); last = now; V.vy = V.vy * 0.5 + dx * 0.009 / dt * 0.5; V.vp = V.vp * 0.5 + dy * 0.007 / dt * 0.5;
      }
      redraw();
    });
    const end = (e) => {
      if (!pts.has(e.pointerId)) return;
      pts.delete(e.pointerId); if (pts.size < 2) pinch = null;
      cv.style.cursor = 'grab';
      if (!pts.size) { V.held = false; if (moved < 8 || performance.now() - last > 60 || STILL) V.vy = V.vp = 0; else glide(); }
      if (e.type === 'pointerup' && moved < 8 && !pts.size) { const n = hit(e); if (n) V.pick(n); }
    };
    cv.addEventListener('pointerup', end); cv.addEventListener('pointercancel', end);
    cv.addEventListener('pointerleave', () => { if (V.hover) { V.hover = 0; redraw(); } });
    cv.addEventListener('wheel', (e) => { if (!e.ctrlKey) return; e.preventDefault(); zoomTo(V.zt * Math.exp(-e.deltaY * 0.01)); }, { passive: false });
    if (window.ResizeObserver) new ResizeObserver(size).observe(cv);
  }
  return {
    get cw() { return V.cw; }, get ch() { return V.ch; },
    has: (id) => !!MODELS[id],
    // a model's triangles (opaque and see-through) and edge lines, 23 floats a vertex as meshes() makes them, for the
    // Let's fly! game (tools/game/fly.js)
    // for tests: the parts a model's plates belong to, and the parts that carry a number
    parts(id) { if (!MODELS[id]) return null; const M = model(id); return { plates: [...new Set(M.polys.map((q) => q.n0))].filter((n) => n).sort((a, b) => a - b), anch: Object.keys(M.anch).map(Number).sort((a, b) => a - b), ids: Object.keys(MODELS) }; },
    geometry(id) { if (!MODELS[id]) return null; const ms = meshes(model(id)); return { fill: ms.fill, caps: ms.caps, lines: ms.lines }; },
    // the last peel step of a model
    // whether a model has propellers or rotors that turn, and whether they turn unless the page says otherwise
    turns: (id) => !!(MODELS[id] && model(id).turns),
    still: STILL,
    peelMax: (id) => (MODELS[id] ? model(id).maxPeel : 0),
    // After each render: find the canvas, and draw the model (id) the page state asks for.
    sync(st, id, name, pick) {
      const cv = document.querySelector('canvas[data-hull3d]');
      if (!cv || !MODELS[id]) { V.cv = null; return; }
      V.ui = document.querySelector('canvas[data-hull3d-ui]');
      const M = model(id), fresh = cv !== V.cv || M !== V.M;
      if (cv !== V.cv) attach(cv);
      if (M !== V.M) { V.M = M; V.hover = 0; home(); }
      V.rotors = st.rotors != null ? !!st.rotors : !STILL; turnOn();
      V.part = st.part; V.numbers = st.numbers; V.peel = Math.min(st.peel || 0, M.maxPeel); V.name = name; V.pick = pick;
      const to = st.spread ? 1 : 0;
      if (to !== V.spreadTo) {
        V.spreadTo = to; const from = V.spread, t0 = performance.now();
        const step = (t) => { const f = STILL ? 1 : Math.min(1, (t - t0) / 700), e = f < .5 ? 4 * f * f * f : 1 - Math.pow(-2 * f + 2, 3) / 2; V.spread = from + (to - from) * e; draw(); if (f < 1 && V.spreadTo === to) requestAnimationFrame(step); };
        requestAnimationFrame(step);
      }
      size();
      if (fresh && !STILL) spin();
    },
    zoomBy(f) { zoomTo(f ? V.zt * f : 1); },
    reset() { if (V.M) home(); redraw(); },
    turnTo(yaw, pitch, at) { V.vy = V.vp = 0; V.yaw = yaw; V.pitch = pitch; V.at = at || null; redraw(); },
  };
})();
