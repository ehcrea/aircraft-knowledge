// Checks the Go deeper physics and calculators against the worked examples in the lessons.
// Run: node tools/tests/deep.test.mjs
import fs from 'node:fs';
import assert from 'node:assert/strict';

const html = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8');
const cut = (a, b) => { const i = html.indexOf(a); assert.ok(i >= 0, 'missing ' + a); return html.slice(i, html.indexOf(b, i)); };
const code = cut('/*phys*/', 'function deepView(') + cut('function lessonsData(){', 'function anLabels(){');
const LANG = 'en', t = (x) => x, tf = (x, v) => x.replace(/\{(\w+)\}/g, (m, k) => v[k]);
const { PHYS, eqParts, deepUnits, lessonsData } = new Function('LANG', 't', 'tf', code + '; return { PHYS, eqParts, deepUnits, lessonsData };')(LANG, t, tf);

let n = 0;
const near = (a, b, tol, what) => { n++; assert.ok(Math.abs(a - b) <= tol, `${what}: got ${a}, want ${b} ± ${tol}`); };
const has = (s, sub, what) => { n++; assert.ok(s.includes(sub), `${what}: "${s}" lacks "${sub}"`); };

// ICAO standard atmosphere
near(PHYS.rho(0), 1.225, 1e-9, 'sea-level density');
near(PHYS.rho(11000), 0.3639, 0.0005, 'density at 11 km');
near(PHYS.rho(10999.9), PHYS.rho(11000.1), 1e-4, 'density continuous at the tropopause');
near(PHYS.rho(5000), 0.7364, 0.001, 'density at 5 km');

// Lift lesson: A320-size airliner in cruise
const W1 = 70000 * PHYS.g, q = 0.5 * PHYS.rho(11000) * 230 * 230;
near(W1 / 1000, 687, 0.5, 'cruise weight kN');
near(q, 9630, 10, 'dynamic pressure');
near(PHYS.cl(W1, PHYS.rho(11000), 230, 122.6), 0.58, 0.005, 'cruise lift coefficient');
near(PHYS.lift(1.225, 100, 20, 1), 122500, 1e-6, 'lift equation');
near(2 * Math.PI * Math.PI / 180, 0.11, 0.001, 'thin airfoil slope per degree');

// Flaps lesson: A320-size airliner landing
const W2 = 64000 * PHYS.g, vc = PHYS.vstall(W2, 1.225, 122.6, 1.5), vf = PHYS.vstall(W2, 1.225, 122.6, 2.8);
near(W2, 627840, 1e-6, 'landing weight');
near(vc, 74.7, 0.05, 'clean stall speed');
near(vf, 54.6, 0.05, 'landing stall speed');
near(vf / vc, 0.73, 0.005, 'stall speed ratio');
near(1.3 * vf, 71, 0.1, 'approach speed');
near(1.3 * vf * 3.6 / 1.852, 138, 0.5, 'approach speed kt');
near(1.3 * vc * 3.6, 349, 0.5, 'clean approach km/h');
near(PHYS.lift(1.225, vf, 122.6, 2.8), W2, 1e-6, 'lift equals weight at the stall speed');

// Forces lesson: drag polar and climb
const kF = 1 / (Math.PI * 0.8 * 9.5), cdF = PHYS.cd(0.58, 0.02, 0.8, 9.5);
near(kF, 0.042, 0.0005, 'induced drag factor');
near(cdF, 0.034, 0.0005, 'cruise drag coefficient');
near(0.58 / cdF, 17, 0.1, 'cruise L/D');
near(1 / (2 * Math.sqrt(0.02 * kF)), 17.3, 0.05, 'best L/D');
near(Math.sqrt(0.02 / kF), 0.69, 0.005, 'C_L at best L/D');
const gF = PHYS.climb(200e3, W1 / 10, W1), vF = 160 * 1.852 / 3.6;
near(gF * 180 / Math.PI, 11.0, 0.1, 'climb angle');
near(vF * Math.sin(gF), 15.7, 0.05, 'rate of climb');
near(vF * Math.sin(gF) / 0.3048 * 60, 3100, 10, 'rate of climb ft/min');
near(PHYS.climb(5e4, 5e4, 6e5), 0, 1e-12, 'thrust = drag gives no climb');
near(PHYS.drag(1.225, 100, 20, 0.05), 6125, 1e-6, 'drag equation');

// Axes lesson: a 25° turn at 250 kt
const tA = PHYS.turn(250 * 1.852 / 3.6, 25 * Math.PI / 180);
near(tA.n, 1.10, 0.005, 'load factor at 25°');
near(tA.r, 3616, 2, 'turn radius');
near(tA.w * 180 / Math.PI, 2.04, 0.01, 'turn rate');
near(tA.t360, 177, 0.5, 'time for 360°');
near(PHYS.turn(100, Math.PI / 3).n, 2, 1e-9, 'load factor 2 at 60°');
near(Math.atan(3 * Math.PI / 180 * 128.61 / PHYS.g) * 180 / Math.PI, 34.5, 0.1, 'standard-rate bank at 250 kt');

// Phases lesson: standard atmosphere and Breguet range
near(PHYS.isaT(11000), 216.65, 1e-9, 'temperature at 11 km');
near(PHYS.isaP(11000), 22632, 5, 'pressure at 11 km');
near(PHYS.isaP(11000) / (287.05 * PHYS.isaT(11000)), PHYS.rho(11000), 0.0005, 'gas law agrees with rho()');
const cP = 0.55 * 0.45359237 / 4.4482216 / 3600;
near(cP, 1.56e-5, 0.005e-5, 'TSFC from lb/(lbf h)');
near(Math.log(1 / 0.65), 0.431, 0.0005, 'fuel fraction log');
near(PHYS.range(250, 1.56e-5, 18, 1, 0.65) / 1000, 12700, 50, 'Breguet range km');
near(PHYS.range(250, 1.56e-5, 18, 1, 1), 0, 1e-9, 'no fuel, no range');

// The calculators, at their starting values, give the worked examples
const U = deepUnits(), LS = lessonsData();
const calc = (id, over = {}) => { const D = LS.find((l) => l.id === id).deep, x = {}; D.calc.inputs.forEach((i) => { x[i.k] = i.k in over ? over[i.k] : i.val; }); return D.calc.run(x, U); };
const lift = calc('lift');
has(lift.say, 'steady level flight', 'lift calculator at the example');
has(lift.rows[2][1], '687 kN', 'lift calculator weight');
has(calc('lift', { v: 600 }).say, 'less than the weight', 'slower: sinks');
has(calc('lift', { cl: 2 }).say, 'flaps and slats', 'C_L above clean stall');
const fl = calc('flaps');
has(fl.rows[1][1], '197 km/h · 106 kt', 'flaps calculator stall speed');
has(fl.rows[2][1], '256 km/h · 138 kt', 'flaps calculator approach speed');
has(fl.say, '269 km/h · 145 kt', 'flaps calculator clean stall speed');
has(calc('flaps', { h: 2000 }).say, 'high airport', 'high airport note');

const fo = calc('forces');
has(fo.rows[2][1], '11.0°', 'climb calculator angle');
has(fo.rows[4][1], '15.7 m/s', 'climb calculator rate');
has(fo.rows[4][1], '3,099 ft/min', 'climb calculator ft/min');
has(fo.say, 'spare thrust', 'climb calculator at the example');
has(calc('forces', { t: 60 }).say, 'cannot hold its height', 'thrust below drag');
has(calc('forces', { t: 85 }).say, '2.4%', 'gradient below 2.4%');
const ax = calc('axes');
has(ax.rows[0][1], '1.10', 'turn calculator load factor');
has(ax.say, 'You feel 1.10 times your weight.', 'turn calculator feel line');
has(ax.rows[1][1], '3.6 km', 'turn calculator radius');
has(ax.rows[3][1], '2 min 57 s', 'turn calculator full circle');
has(calc('axes', { b: 60 }).rows[0][1], '2.00', 'load factor 2 at 60° in the calculator');
has(calc('axes', { b: 0 }).say, 'Wings level', 'wings level');
const ph = calc('phases');
has(ph.rows[0][1], '12,700 km', 'range calculator');
has(ph.say, 'ultra-long', 'range calculator category');
has(calc('phases', { f: 0 }).rows[0][1], '0 km', 'no fuel range');

// Every lesson with a Go deeper panel has what the panel needs
LS.filter((l) => l.deep).forEach((l) => {
  const D = l.deep; n++;
  assert.ok(D.eqs.length && D.sym.length && D.ex.length && D.src.length && D.calc.inputs.length, l.id + ': incomplete panel');
  D.calc.inputs.forEach((i) => { n++; assert.ok(i.min <= i.val && i.val <= i.max, `${l.id}.${i.k}: start value out of range`); });
  D.src.forEach((c) => { if (c[1]) { n++; assert.match(c[1], /^https:\/\//, l.id + ': source link'); } });
});

// Equation markup
assert.deepEqual(eqParts('C_{L,max} ≈ 2'), [{ t: 'C', st: '' }, { t: 'L,max', st: 'font-size:.68em;vertical-align:-.3em' }, { t: ' ≈ 2', st: '' }]); n++;
assert.deepEqual(eqParts('V^2 S').map((p) => p.t), ['V', '2', ' S']); n++;

console.log('deep: ' + n + ' checks passed');
