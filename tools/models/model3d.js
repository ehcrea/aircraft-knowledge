// Aircraft in 3D, drawn with WebGL and no library: narrowbody(), widebody() and turboprop() each build a whole aircraft
// from a short spec in the units of its side view (tools/drawings/<id>.py), so part numbers match the drawings. The skin
// on the near side of the fuselage and over the left wing's fuel tank peels away; Spread apart pulls the parts away from
// each other. Drag turns a model, pinch or Ctrl + wheel zooms, a tap or click picks a part. Installed by model3d.py.
const H3D = (() => {
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
  const hex = (c) => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];

  // Plates of one model. add(pts, o) takes a flat polygon in world units. o: n (part), co (colour on the side away from
  // ref), ci (colour towards ref), tag (peel level that hides it), a (opacity), hw (holes: [centre, ring] in world units),
  // ref (a point on the inner side; without it the winding sets the outer side), ex (how far it moves when spread apart),
  // nl (no edge lines), cap (a see-through cut face).
  function builder(exOf) {
    const polys = [];
    function add(pts, o) {
      pts = pts.filter((p, i) => { const q = pts[(i + pts.length - 1) % pts.length]; return Math.abs(p[0] - q[0]) + Math.abs(p[1] - q[1]) + Math.abs(p[2] - q[2]) > 1e-6; });
      if (pts.length < 3) return;
      const c = pts.reduce((s, p) => [s[0] + p[0], s[1] + p[1], s[2] + p[2]], [0, 0, 0]).map((v) => v / pts.length);
      const raw = [0, 0, 0];
      for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; raw[0] += (a[1] - b[1]) * (a[2] + b[2]); raw[1] += (a[2] - b[2]) * (a[0] + b[0]); raw[2] += (a[0] - b[0]) * (a[1] + b[1]); }
      if (Math.hypot(raw[0], raw[1], raw[2]) < 1e-9) return;
      let n = norm(raw);
      if (o.ref && dot(n, sub(c, o.ref)) < 0) n = n.map((v) => -v);
      polys.push({ ex: o.ex || exOf(o, c), p: pts, c, n, flip: dot(raw, n) < 0, n0: o.n || 0, co: hex(o.co), ci: hex(o.ci || o.co), tag: o.tag || 0, a: o.a || 1, hw: o.hw, cap: !!o.cap, nl: !!o.nl, cut: !!o.cut });
    }
    return { polys, add };
  }


  // ---------------- aircraft. Each is built from a spec in the units of its side view: x along the aircraft with the nose
  // to the right, y down the drawing with the ground at y = 310, and z out of the left wing (towards whoever looks at the
  // side view). So a part's number sits where it does on the drawing. Plain world axes: [x - 500, 310 - y, z].
  const IN = '#B9C3C8', SKIN = '#F7F5EF', SKIN2 = '#DDE3E6', WINGC = '#C9D3DA', WINGL = '#B9C3C9', SURF = '#AEBBC3', SURF2 = '#97A8B3',
    NAC = '#D5DCE0', LIP = '#8E9CA5', DARK = '#22323D', GLASS = '#1C3A4F', HOLDC = '#D9D2C1', BOX = '#C9C2B0', RACK = '#55636D',
    SEAT = '#3F6E8C', SEATB = '#2C5068', FLOOR = '#8C979D', TANK = '#E2B13C', ORANGE = '#E07B2A', RED = '#D0453A', GREEN = '#3FA36B', WHITE = '#FFFFFF';
  const PI = Math.PI, lerp = (a, b, u) => a + (b - a) * u;
  // the chord of a wing or tail, from the leading edge (0) to the trailing edge (1), and its thickness there
  const U = [0, 0.12, 0.35, 0.6, 0.76, 1], TH = [0, 0.72, 1, 0.82, 0.48, 0];

  function aircraft(S) {
    const exOf = (o, c) => { const d = S.ex[o.host || o.n] || [0, 0, 0]; return [d[0], d[1], d[2] * (c[2] < -0.01 ? -1 : 1)]; };
    const { polys, add } = builder(exOf);
    const W = (p) => [p[0] - 500, 310 - p[1], p[2]];
    const A = (pts, o) => add(pts.map(W), Object.assign({}, o, { ref: o.ref ? W(o.ref) : null }));
    // a loft: stations [x, top, bottom, half-width] with x rising; sec() is the section at any x
    const sec = (st, x) => {
      let i = 1; while (i < st.length - 1 && st[i][0] < x) i++;
      const a = st[i - 1], b = st[i], u = Math.max(0, Math.min(1, (x - a[0]) / (b[0] - a[0] || 1)));
      return [lerp(a[1], b[1], u), lerp(a[2], b[2], u), lerp(a[3], b[3], u)];
    };
    // a point around a section: a = 0 on the left side, PI / 2 on top
    const rp = (x, s, a, zc, k) => { k = k || 1; const yc = (s[0] + s[1]) / 2, ry = (s[1] - s[0]) / 2; return [x, yc - ry * Math.sin(a) * k, zc + s[2] * Math.cos(a) * k]; };
    function loft(st, zc, m, of) {
      for (let i = 1; i < st.length; i++) for (let k = 0; k < m; k++) {
        const x0 = st[i - 1][0], x1 = st[i][0], s0 = st[i - 1].slice(1), s1 = st[i].slice(1), a0 = k / m * 2 * PI, a1 = (k + 1) / m * 2 * PI;
        const o = of((x0 + x1) / 2, (a0 + a1) / 2); if (!o) continue;
        A([rp(x0, s0, a0, zc), rp(x1, s1, a0, zc), rp(x1, s1, a1, zc), rp(x0, s0, a1, zc)], Object.assign({ ref: [(x0 + x1) / 2, (s0[0] + s0[1] + s1[0] + s1[1]) / 4, zc] }, o));
      }
    }
    const disc = (x, s, zc, m, o, k) => { const r = []; for (let i = 0; i < m; i++) r.push(rp(x, s, i / m * 2 * PI, zc, k)); A(r, o); };
    const round = (body, yc) => body.map(([x, r]) => [x, yc - r, yc + r, r]);
    // a ring between two radii, facing along x
    function annulus(x, yc, zc, r0, r1, o) {
      const m = 18; for (let i = 0; i < m; i++) {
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
        for (let i = 1; i < zs.length; i++) for (let j = 1; j < U.length; j++) for (const up of [true, false]) {
          const z0 = zs[i - 1], z1 = zs[i], zm = (z0 + z1) / 2, o = w.part(zm, (U[j - 1] + U[j]) / 2, up, sg); if (!o) continue;
          const [le, te, y] = at(zm);
          A([P(z0, j - 1, up, sg), P(z1, j - 1, up, sg), P(z1, j, up, sg), P(z0, j, up, sg)], Object.assign({ ref: [le - 0.4 * (le - te), y, zm * sg] }, o));
        }
        const zt = zs[zs.length - 1];
        A(U.map((u, j) => P(zt, j, true, sg)).concat(U.slice(1, -1).map((u, j) => P(zt, U.length - 2 - j, false, sg))), w.tip);
        // the fuel tank under the upper skin of the left wing, seen when the skin is peeled away
        if (w.tank && sg > 0) for (let i = 1; i < zs.length; i++) {
          const z0 = zs[i - 1], z1 = zs[i]; if (z0 < w.tank.z0 - 0.01 || z1 > w.tank.z1 + 0.01) continue;
          for (let j = 2; j < 4; j++) A([P(z0, j - 1, true, 1, 0.45), P(z1, j - 1, true, 1, 0.45), P(z1, j, true, 1, 0.45), P(z0, j, true, 1, 0.45)], { n: w.tank.n, co: TANK, ref: [at(z0)[0] - 30, at(z0)[2] + 30, z0] });
        }
      }
      return at;
    }
    function wheel(x, y, z, r, w, o) {
      const m = 16, ring = (zz, rr) => { const q = []; for (let i = 0; i < m; i++) { const a = i / m * 2 * PI; q.push([x + rr * Math.cos(a), y + rr * Math.sin(a), zz]); } return q; };
      const r0 = ring(z - w / 2, r), r1 = ring(z + w / 2, r);
      for (let i = 0; i < m; i++) { const j = (i + 1) % m; A([r0[i], r0[j], r1[j], r1[i]], Object.assign({ ref: [x, y, z], nl: true }, o)); }
      A(r0, o); A(r1, o);
      for (const s of [-1, 1]) A(ring(z + s * (w / 2 + 0.3), r * 0.45), Object.assign({}, o, { co: LIP, nl: true }));
    }

    // fuselage: radome, the skin (its near half peels away), the end caps
    const F = S.fus.map(([x, t, b]) => [x, t, b, Math.min(S.hw, (b - t) / 2)]), p = S.p;
    loft(F, 0, 28, (x, a) => {
      if (x > S.radome) return { n: p.radome, co: '#D9DEE1', ci: IN, nl: true };
      const near = Math.cos(a) > 0.05 && x > S.cut[0] && x < S.cut[1];
      return { n: p.fus, co: Math.sin(a) < -0.45 ? SKIN2 : SKIN, ci: IN, tag: near ? 1 : 0, cut: near, nl: true };
    });
    disc(F[0][0], F[0].slice(1), 0, 14, { n: p.apu || p.fus, co: DARK });
    disc(F[F.length - 1][0], F[F.length - 1].slice(1), 0, 14, { n: p.radome, co: '#D9DEE1' });
    for (const f of S.fair || []) loft(f.st, f.z, 18, (x, a) => ({ n: f.n, co: f.co || '#E2E6E3', ci: IN, tag: f.peel && Math.cos(a) > 0.05 ? 1 : 0, cut: !!f.peel, nl: true }));
    // windows, doors and the flight deck windows, on both sides
    const nearTag = (sg) => (sg > 0 ? 1 : 0);
    for (const x of S.win.xs) for (const sg of [1, -1])
      decal(F, 0, [[x, S.win.y0], [x + S.win.w, S.win.y0], [x + S.win.w, S.win.y1], [x, S.win.y1]], sg, { n: p.cabin, co: GLASS, nl: true, tag: nearTag(sg) });
    for (const [n, x0, x1, y0, y1, sides] of S.doors) for (const sg of sides === 'l' ? [1] : [1, -1]) {
      decal(F, 0, [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], sg, { n, co: '#E4E9EB', tag: nearTag(sg) });
      const xm = (x0 + x1) / 2, dw = Math.min(4, (x1 - x0) / 4);
      A([[xm - dw, y0 + 7, 0], [xm + dw, y0 + 7, 0], [xm + dw, y0 + 15, 0], [xm - dw, y0 + 15, 0]].map(([x, y]) => onLoft(F, 0, x, y, sg, 0.9)), { n, co: GLASS, nl: true, tag: nearTag(sg), ref: [xm, (sec(F, xm)[0] + sec(F, xm)[1]) / 2, 0] });
    }
    {
      const ck = S.ck, pane = (x0, x1, a0, a1) => { const s0 = sec(F, x0), s1 = sec(F, x1); A([rp(x0, s0, a0, 0, 1.008), rp(x1, s1, a0, 0, 1.008), rp(x1, s1, a1, 0, 1.008), rp(x0, s0, a1, 0, 1.008)], { n: p.deck, co: GLASS, nl: true, ref: [x0, (s0[0] + s0[1]) / 2, 0] }); };
      pane(ck[0], ck[1], 0.45, 0.8); pane(ck[0], ck[1], PI - 0.8, PI - 0.45);
      for (const [a0, a1] of [[-0.78, -0.3], [-0.24, 0.24], [0.3, 0.78]]) pane(ck[1] + 2, ck[2], PI / 2 + a0, PI / 2 + a1);
    }
    // inside: the cabin floor, seats, holds, galleys and bays, the flight deck, the pressure bulkhead
    {
      const fl = S.floor, xs = []; for (let x = fl.x0; x < fl.x1; x += 30) xs.push(x); xs.push(fl.x1);
      const half = (x) => { const s = sec(F, x), yc = (s[0] + s[1]) / 2, ry = (s[1] - s[0]) / 2; return s[2] * Math.cos(Math.asin(Math.max(-1, Math.min(1, (yc - fl.y) / ry)))) - 1; };
      for (let i = 1; i < xs.length; i++) { const a = xs[i - 1], b = xs[i]; A([[a, fl.y, -half(a)], [b, fl.y, -half(b)], [b, fl.y, half(b)], [a, fl.y, half(a)]], { n: p.cabin, co: FLOOR, ci: IN, ref: [a, fl.y + 10, 0], nl: true }); }
      const se = S.seats;
      for (let x = se.x0; x <= se.x1; x += se.pitch) {
        if ((se.skip || []).some(([a, b]) => x > a && x < b)) continue;
        for (const [z0, z1] of se.blocks) {
          box(x, x + se.pitch * 0.5, fl.y - se.h * 0.4, fl.y, z0, z1, { n: p.cabin, co: SEAT, nl: true }, 'bot');
          box(x - 1.5, x + 2, fl.y - se.h, fl.y - se.h * 0.4, z0, z1, { n: p.cabin, co: SEATB, nl: true }, 'bot');
        }
      }
    }
    for (const [n, x0, x1, y0, y1, z0, z1, co] of S.boxes) box(x0, x1, y0, y1, z0, z1, { n, co });
    disc(S.bh.x, sec(F, S.bh.x), 0, 20, { n: S.bh.n, co: '#A7B8C2' }, 0.97);
    // wings, with the fuel tank inside the left one
    const wat = surf(S.wing);
    if (S.winglet) for (const sg of [1, -1]) plate(S.winglet.pts, S.winglet.z * sg, 2.5, { n: S.winglet.n, co: WINGC });
    // engines: turbofans on pylons, or turboprops in nacelles under a high wing
    for (const e of S.fans || []) for (const sg of [1, -1]) {
      const z = e.z * sg, body = round(e.body, e.y);
      loft(body, z, 20, (x) => ({ n: x > e.rev ? p.eng : p.rev, co: NAC, ci: LIP, nl: true }));
      loft(round(e.noz, e.y), z, 16, () => ({ n: p.noz, co: LIP, nl: true }));
      loft(round(e.plug, e.y), z, 12, () => ({ n: p.noz, co: '#6C7A84', nl: true }));
      annulus(e.body[e.body.length - 1][0], e.y, z, e.fan, e.body[e.body.length - 1][1], { n: p.eng, co: LIP });
      annulus(e.body[0][0], e.y, z, e.noz[e.noz.length - 1][1], e.body[0][1], { n: p.rev, co: DARK });
      disc(e.body[e.body.length - 1][0] - 6, [e.y - e.fan, e.y + e.fan, e.fan], z, 20, { n: p.eng, co: DARK });
      loft(round(e.spin, e.y), z, 12, () => ({ n: p.eng, co: '#E2E6E3', nl: true }));
      plate(e.pylon, z, 4, { n: p.pylon, co: '#B9C3C9' });
    }
    for (const e of S.props || []) for (const sg of [1, -1]) {
      const z = e.z * sg;
      loft(e.st, z, 20, () => ({ n: p.eng, co: NAC, ci: LIP, nl: true }));
      disc(e.st[e.st.length - 1][0], e.st[e.st.length - 1].slice(1), z, 16, { n: p.eng, co: NAC });
      decal(e.st, z, e.exh, sg, { n: p.exh, co: DARK, nl: true });
      loft(round(e.spin, e.y), z, 14, () => ({ n: p.prop, co: '#E2E6E3', nl: true }));
      for (let i = 0; i < 6; i++) {
        const th = i * PI / 3 + 0.3 * sg, ca = Math.cos(th), sa = Math.sin(th);
        const pt = (r, c) => [e.x + c * 0.55, e.y - r * ca + c * 0.83 * sa, z + r * sa + c * 0.83 * ca];
        A([pt(9, -5), pt(e.r, -2.5), pt(e.r, 2.5), pt(9, 5)], { n: p.prop, co: DARK });
      }
    }
    // tail
    plate(S.fin.fin, 0, S.fin.hw, { n: p.fin, co: S.fin.co });
    plate(S.fin.rud, 0, S.fin.hw * 0.7, { n: p.rud, co: S.fin.rco });
    if (S.fin.boot) plate(S.fin.boot, 0, S.fin.hw + 0.6, { n: S.fin.bootN, co: DARK, host: p.fin });
    surf(S.stab);
    // landing gear
    for (const g of S.gear) for (const sg of g.mirror ? [1, -1] : [1]) {
      const [x0, x1, y0, y1, z] = g.strut;
      box(x0, x1, y0, y1, z * sg - 2, z * sg + 2, { n: g.n, co: LIP });
      if (g.beam) box(g.beam[0], g.beam[1], g.beam[2], g.beam[3], z * sg - 2, z * sg + 2, { n: g.n, co: LIP });
      for (const x of g.x) for (const wz of g.zs) wheel(x, g.y, wz * sg, g.r, g.w, { n: g.n, co: DARK });
    }
    // lights, antennas, pitot tubes, extras
    for (const [n, x, y, z, co, host] of S.lights) box(x - 2.5, x + 2.5, y - 2.5, y + 2.5, z - 2.5, z + 2.5, { n, co, host, nl: true });
    for (const pts of S.ant) plate(pts, 0, 1.2, { n: p.ant, co: LIP });
    { const [x0, x1, y] = S.pitot; for (const sg of [1, -1]) { const z = onLoft(F, 0, x0 + 4, y, sg, 0)[2]; box(x0, x1, y - 1, y + 1, Math.min(z, z + 3 * sg), Math.max(z, z + 3 * sg), { n: p.pitot, co: DARK, nl: true }); } }
    if (S.extra) S.extra({ A, box, plate });

    const anch = {}; for (const k in S.anch) { const w = W(S.anch[k]); anch[k] = [w, exOf({ n: +k }, w)]; }
    const TAG = {}, open = {}, low = {};
    for (const q of polys) { if (q.cap) continue; if (!q.tag) open[q.n0] = 1; else low[q.n0] = Math.min(low[q.n0] || 99, q.tag); }
    for (const k in low) if (!open[k]) TAG[k] = low[k];
    return Object.assign({ polys, anch, tag: TAG, maxPeel: 1, T: W(S.T), sp: 0.3 }, S.cam);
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
      ck: [874, 900, 919],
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
      gear: [{ n: 20, mirror: true, x: [505], y: 297, r: 13, w: 9, zs: [80, 98], strut: [502, 508, 250, 297, 89] }, { n: 5, x: [868], y: 298, r: 12, w: 7, zs: [-6, 6], strut: [865, 871, 262, 298, 0] }],
      lights: [[34, 470, 173, 0, RED], [34, 540, 273, 0, RED], [35, 430, 219, 410, RED, 14], [35, 430, 219, -410, GREEN, 14], [35, 60, 200, 0, WHITE, 13]],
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
      ck: [880, 904, 923],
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
      gear: [{ n: 21, mirror: true, x: [452, 478], y: 300, r: 10, w: 7, zs: [63, 81], strut: [462, 468, 250, 296, 72], beam: [444, 486, 294, 298] },
        { n: 5, x: [869], y: 301, r: 9, w: 6, zs: [-5, 5], strut: [866, 872, 268, 301, 0] }],
      lights: [[36, 520, 191, 0, RED], [36, 628, 278, 0, RED], [37, 342, 220, 420, RED, 15], [37, 342, 220, -420, GREEN, 15], [37, 56, 221, 0, WHITE, 14]],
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
      ck: [872, 898, 921],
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
      lights: [[27, 380, 180, 0, RED], [27, 600, 280, 0, RED], [28, 552, 160, 432, RED, 9], [28, 552, 160, -432, GREEN, 9], [28, 58, 206, 0, WHITE, 8]],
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

  // ---------------- drawing: WebGL with a depth buffer, numbers and the part name on a 2D canvas above it
  const MODELS = { narrowbody, widebody, turboprop }, BUILT = {};
  const model = (id) => BUILT[id] || (BUILT[id] = MODELS[id]());
  const V = { yaw: -0.72, pitch: 0.4, zoom: 1, part: 0, hover: 0, numbers: true, peel: 0, spread: 0, spreadTo: 0, cv: null, ui: null, gl: null, M: null, dirty: false, dots: [], cw: 1000, ch: 560, name: String, pick: () => {} };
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
  function meshes(M) {
    const fill = [], caps = [], holes = [], lines = [];
    const put = (arr, p, q) => arr.push(p[0], p[1], p[2], q.n[0], q.n[1], q.n[2], ...q.co, ...q.ci, q.n0, q.tag, ...q.ex);
    for (const q of M.polys) {
      const pts = q.flip ? q.p.slice().reverse() : q.p;
      const arr = q.a < 1 ? caps : fill;
      for (let i = 1; i < pts.length - 1; i++) { put(arr, pts[0], q); put(arr, pts[i], q); put(arr, pts[i + 1], q); }
      if (!q.nl) for (let i = 0; i < q.p.length; i++) { put(lines, q.p[i], q); put(lines, q.p[(i + 1) % q.p.length], q); }
      if (q.hw) for (const [c, r] of q.hw) for (let i = 1; i < r.length; i++) { put(holes, c, q); put(holes, r[i - 1], q); put(holes, r[i], q); }
    }
    return { fill, caps, holes, lines };
  }
  const VS = 'attribute vec3 p,n,co,ci,e;attribute vec2 m;uniform mat4 M;uniform mat3 Rv;uniform float spread;varying vec3 vn,vco,vci;varying vec2 vm;'
    + 'void main(){gl_Position=M*vec4(p+e*spread,1.);vn=Rv*n;vco=co/255.;vci=ci/255.;vm=m;}';
  const FS = 'precision mediump float;varying vec3 vn,vco,vci;varying vec2 vm;uniform float sel,hov,peel,alpha;uniform vec4 fixc;'
    + 'void main(){if(vm.y>.5&&vm.y<peel+.5)discard;'
    + 'if(fixc.a>0.){gl_FragColor=fixc;return;}'
    + 'bool f=gl_FrontFacing;vec3 nn=normalize(f?vn:-vn);vec3 c=(f?vco:vci)*(.58+.42*max(0.,dot(nn,normalize(vec3(-.35,.6,.72)))));'
    + 'float h=abs(vm.x-sel)<.5?.6:(abs(vm.x-hov)<.5?.35:0.);gl_FragColor=vec4(mix(c,vec3(.878,.482,.165),h),alpha);}';
  function setup(cv) {
    const gl = cv.getContext('webgl', { antialias: true, premultipliedAlpha: false });
    if (!gl) return null;
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
    const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return null;
    gl.useProgram(pr);
    const at = {}; for (const a of ['p', 'n', 'co', 'ci', 'm', 'e']) { at[a] = gl.getAttribLocation(pr, a); gl.enableVertexAttribArray(at[a]); }
    const un = {}; for (const u of ['M', 'Rv', 'sel', 'hov', 'peel', 'alpha', 'fixc', 'spread']) un[u] = gl.getUniformLocation(pr, u);
    return { gl, at, un, bufs: new Map() };
  }
  // the model's vertex buffers on this canvas, made the first time it is drawn there
  function buffers(G, M) {
    let buf = G.bufs.get(M);
    if (!buf) {
      const gl = G.gl, ms = meshes(M); buf = {};
      for (const k in ms) { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(ms[k]), gl.STATIC_DRAW); buf[k] = [b, ms[k].length / 17]; }
      G.bufs.set(M, buf);
    }
    return buf;
  }
  function draw() {
    V.dirty = false;
    const cv = V.cv, G = V.gl, M = V.M; if (!cv || !cv.isConnected || !G || !M) return;
    const { gl, at, un } = G, buf = buffers(G, M), w = cv.width, h = cv.height, C = cam(w, h);
    gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
    gl.uniformMatrix4fv(un.M, false, mvp(C, w, h));
    const R = C.Rm; gl.uniformMatrix3fv(un.Rv, false, [R[0][0], R[1][0], R[2][0], R[0][1], R[1][1], R[2][1], R[0][2], R[1][2], R[2][2]]);
    gl.uniform1f(un.sel, V.part || -9); gl.uniform1f(un.hov, V.hover || -9); gl.uniform1f(un.peel, V.peel); gl.uniform1f(un.spread, V.spread);
    const run = (k, mode) => {
      const [b, n] = buf[k]; if (!n) return;
      gl.bindBuffer(gl.ARRAY_BUFFER, b);
      const o = [['p', 3, 0], ['n', 3, 3], ['co', 3, 6], ['ci', 3, 9], ['m', 2, 12], ['e', 3, 14]];
      for (const [a, s, off] of o) gl.vertexAttribPointer(at[a], s, gl.FLOAT, false, 68, off * 4);
      gl.drawArrays(mode, 0, n);
    };
    gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 2);
    gl.uniform1f(un.alpha, 1); gl.uniform4f(un.fixc, 0, 0, 0, 0); gl.depthMask(true);
    run('fill', gl.TRIANGLES);
    gl.disable(gl.POLYGON_OFFSET_FILL);
    gl.uniform4f(un.fixc, 0.29, 0.36, 0.41, 1); run('holes', gl.TRIANGLES);
    gl.depthMask(false);
    gl.uniform4f(un.fixc, 0.043, 0.133, 0.2, 0.3); run('lines', gl.LINES);
    gl.uniform4f(un.fixc, 0, 0, 0, 0); gl.uniform1f(un.alpha, 0.45); run('caps', gl.TRIANGLES);
    gl.depthMask(true);
    // numbers and the name of the part
    const ui = V.ui; if (!ui) return;
    const g = ui.getContext('2d'), dpr = w / (cv.clientWidth || w), r = 11 * dpr;
    g.clearRect(0, 0, ui.width, ui.height);
    V.dots = [];
    if (V.numbers) for (const k in M.anch) {
      const n = +k; if (hidden(n)) continue;
      const [w0, e] = M.anch[k], p = C.proj([w0[0] + e[0] * V.spread, w0[1] + e[1] * V.spread, w0[2] + e[2] * V.spread]), on = n === V.part;
      g.beginPath(); g.arc(p[0], p[1], r, 0, 7); g.fillStyle = on ? '#E07B2A' : '#0B2233'; g.fill();
      g.lineWidth = 2 * dpr; g.strokeStyle = '#F3F0E8'; g.stroke();
      g.fillStyle = '#FFFFFF'; g.font = '700 ' + Math.round(11 * dpr) + 'px Inter, system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(String(n), p[0], p[1] + 0.5 * dpr);
      V.dots.push([n, p[0], p[1], r * 1.35]);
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
    const dpr = Math.min(2, window.devicePixelRatio || 1), w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr);
    if (w && h && (w !== cv.width || h !== cv.height)) { cv.width = w; cv.height = h; V.cw = w; V.ch = h; }
    if (V.ui && (V.ui.width !== cv.width || V.ui.height !== cv.height)) { V.ui.width = cv.width; V.ui.height = cv.height; }
    redraw();
  }
  // the view a model opens with; narrow frames (phones) get their own, closer to bow-on
  function home() {
    const M = V.M, cv = V.cv;
    V.nar = !!(M.narrow && cv && cv.clientWidth && cv.clientWidth / cv.clientHeight < 1.25);
    const H = V.nar ? M.narrow : M.home;
    Object.assign(V, { yaw: H.yaw, pitch: H.pitch, zoom: 1, at: null });
  }
  // a short turn when a model opens, so it is clear that it moves
  function spin() {
    const cv = V.cv, t0 = performance.now(), y1 = V.yaw;
    const step = (t) => { const f = Math.min(1, (t - t0) / 900), e2 = 1 - Math.pow(1 - f, 3); V.yaw = y1 + 0.5 * (1 - e2); draw(); if (f < 1 && V.cv === cv) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }
  function attach(cv) {
    V.cv = cv; V.gl = setup(cv);
    const pts = new Map(); let pinch = null, moved = 0;
    cv.addEventListener('pointerdown', (e) => {
      try { cv.setPointerCapture(e.pointerId); } catch (er) { /* a pointer the browser does not track */ } pts.set(e.pointerId, [e.clientX, e.clientY]); moved = 0;
      if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), z: V.zoom }; }
      cv.style.cursor = 'grabbing';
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
        V.zoom = Math.max(0.6, Math.min(5, pinch.z * d / pinch.d)); moved += 99;
      } else if (pts.size === 1) {
        moved += Math.abs(dx) + Math.abs(dy);
        V.yaw += dx * 0.009; V.pitch = Math.max(-0.25, Math.min(1.45, V.pitch + dy * 0.007));
      }
      redraw();
    });
    const end = (e) => {
      if (!pts.has(e.pointerId)) return;
      pts.delete(e.pointerId); if (pts.size < 2) pinch = null;
      cv.style.cursor = 'grab';
      if (e.type === 'pointerup' && moved < 8 && !pts.size) { const n = hit(e); if (n) V.pick(n); }
    };
    cv.addEventListener('pointerup', end); cv.addEventListener('pointercancel', end);
    cv.addEventListener('pointerleave', () => { if (V.hover) { V.hover = 0; redraw(); } });
    cv.addEventListener('wheel', (e) => { if (!e.ctrlKey) return; e.preventDefault(); V.zoom = Math.max(0.6, Math.min(5, V.zoom * Math.exp(-e.deltaY * 0.01))); redraw(); }, { passive: false });
    if (window.ResizeObserver) new ResizeObserver(size).observe(cv);
  }
  return {
    get cw() { return V.cw; }, get ch() { return V.ch; },
    has: (id) => !!MODELS[id],
    // the last peel step of a model
    peelMax: (id) => (MODELS[id] ? model(id).maxPeel : 0),
    // After each render: find the canvas, and draw the model (id) the page state asks for.
    sync(st, id, name, pick) {
      const cv = document.querySelector('canvas[data-hull3d]');
      if (!cv || !MODELS[id]) { V.cv = null; return; }
      V.ui = document.querySelector('canvas[data-hull3d-ui]');
      const M = model(id), fresh = cv !== V.cv || M !== V.M;
      if (cv !== V.cv) attach(cv);
      if (M !== V.M) { V.M = M; V.hover = 0; home(); }
      V.part = st.part; V.numbers = st.numbers; V.peel = Math.min(st.peel || 0, M.maxPeel); V.name = name; V.pick = pick;
      const to = st.spread ? 1 : 0;
      if (to !== V.spreadTo) {
        V.spreadTo = to; const from = V.spread, t0 = performance.now();
        const step = (t) => { const f = Math.min(1, (t - t0) / 700), e = f < .5 ? 4 * f * f * f : 1 - Math.pow(-2 * f + 2, 3) / 2; V.spread = from + (to - from) * e; draw(); if (f < 1 && V.spreadTo === to) requestAnimationFrame(step); };
        requestAnimationFrame(step);
      }
      size();
      if (fresh) spin();
    },
    zoomBy(f) { V.zoom = f ? Math.max(0.6, Math.min(5, V.zoom * f)) : 1; redraw(); },
    reset() { if (V.M) home(); redraw(); },
    turnTo(yaw, pitch, at) { V.yaw = yaw; V.pitch = pitch; V.at = at || null; redraw(); },
  };
})();
