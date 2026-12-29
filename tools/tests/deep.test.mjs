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

// Shared physics for batch 3: the stratosphere and the new helpers
near(PHYS.isaP(10999.99), PHYS.isaP(11000.01), 1, 'pressure continuous at 11 km');
near(PHYS.isaP(11000), 22632, 2, 'pressure at 11 km');
near(PHYS.isaP(12000), 19330, 20, 'pressure at 12 km');
near(PHYS.isaP(0), 101325, 1e-6, 'sea-level pressure');
near(PHYS.etaP(250, 250), 1, 1e-12, 'propulsive efficiency 1 when the jet is as fast as the aircraft');
near(PHYS.thrust(100, 250, 250), 0, 1e-12, 'no thrust when the jet is as fast as the aircraft');
near(PHYS.etaP(600, 0), 0, 1e-12, 'propulsive efficiency 0 standing still');
near(PHYS.gc(41.275, 28.752, 41.275, 28.752).d, 0, 1e-6, 'great circle from a point to itself');
near(PHYS.gc(0, 0, 0, 90).c, 90, 1e-9, 'course due east along the equator');
near(PHYS.gc(0, 0, 10, 0).c, 0, 1e-9, 'course due north');
{ const w = PHYS.wind(450, 312, 270, 0); near(w.hdg, 312, 1e-9, 'no wind: heading = course'); near(w.gs, 450, 1e-9, 'no wind: GS = TAS'); }
{ const w = PHYS.wind(100, 90, 0, 150); n++; assert.equal(w.ok, false, 'crosswind faster than the aircraft'); }
{ const w = PHYS.wind(450, 0, 0, 80); near(w.gs, 370, 1e-9, 'pure headwind'); near(w.hdg, 0, 1e-9, 'pure headwind heading'); }
{ const w = PHYS.wind(450, 0, 180, 80); near(w.gs, 530, 1e-9, 'pure tailwind'); }
{ const w = PHYS.wind(450, 5, 90, 80); n++; assert.ok(w.wca > 0, 'wind from the right: point right'); }

// Engines lesson: the same 20 kN, two ways
near(20000 / (600 - 250), 57.1, 0.05, 'turbojet air flow');
near(PHYS.etaP(600, 250), 0.59, 0.005, 'turbojet propulsive efficiency');
near(0.5 * (20000 / 350) * 350 * 350 / 1e6, 3.5, 0.01, 'turbojet power left behind');
near(20000 / (320 - 250), 286, 0.5, 'turbofan air flow');
near(PHYS.etaP(320, 250), 0.88, 0.005, 'turbofan propulsive efficiency');
near(0.5 * (20000 / 70) * 70 * 70 / 1e6, 0.7, 0.01, 'turbofan power left behind');
near(687 / 17, 40, 0.5, 'cruise drag kN');
const en = calc('engines');
has(en.rows[1][1], '286 kg/s', 'engine calculator air flow');
has(en.rows[2][1], '87.7%', 'engine calculator efficiency');
has(en.rows[3][1], '0.7 MW', 'engine calculator power left behind');
has(en.rows[4][1], '5.0 MW', 'engine calculator useful power');
has(en.say, 'big, slow jet', 'engine calculator line');
has(calc('engines', { ve: 600 }).rows[2][1], '58.8%', 'turbojet in the calculator');
has(calc('engines', { ve: 600 }).say, 'fast, narrow jet', 'turbojet line');
has(calc('engines', { ve: 200 }).say, 'no thrust', 'slow jet gives no thrust');
has(calc('engines', { v0: 0 }).say, 'Standing still', 'standing still');

// Press lesson: a narrow-body at 12 km, cabin at 8,000 ft
const dp = PHYS.isaP(2438.4) - PHYS.isaP(12000);
near(PHYS.isaP(2438.4), 75260, 50, 'cabin pressure at 8,000 ft');
near(dp, 55900, 100, 'pressure difference');
near(dp / 6894.76, 8.1, 0.05, 'pressure difference psi');
near(dp / 9.81 / 1000, 5.7, 0.05, 'tonnes per square metre');
near(PHYS.hoop(dp, 1.98, 0.0016) / 1e6, 69, 0.5, 'hoop stress');
near(PHYS.hoop(dp, 1.98, 0.0016) / 2e6, 35, 0.5, 'lengthwise stress');
near(0.21 * 101325 / 1000, 21.2, 0.1, 'oxygen at sea level');
near(0.21 * PHYS.isaP(2438.4) / 1000, 15.8, 0.05, 'oxygen in the cabin');
const pr = calc('press');
has(pr.rows[0][1], '19.3 kPa', 'cabin calculator outside');
has(pr.rows[1][1], '75.3 kPa', 'cabin calculator cabin');
has(pr.rows[2][1], '8.1 psi', 'cabin calculator difference');
has(pr.rows[3][1], '5.7 t', 'cabin calculator load');
has(pr.rows[4][1], '69 MPa', 'cabin calculator hoop stress');
has(pr.rows[5][1], '35 MPa', 'cabin calculator lengthwise stress');
has(pr.rows[6][1], '74.3%', 'cabin calculator oxygen');
has(pr.say, '25.2%', 'cabin calculator stress share');
has(calc('press', { h: 2000, c: 8000 }).say, 'no pressurisation', 'cabin above the aircraft');
has(calc('press', { h: 2000, c: 8000 }).rows[2][1], '0.0 kPa', 'no pressure difference');
has(calc('press', { c: 9000 }).say, '8,000 ft', 'cabin too high');

// Nav lesson: Istanbul to Amsterdam
const g = PHYS.gc(41.275, 28.752, 52.308, 4.764);
near(g.d / 1000, 2184, 1, 'IST–AMS distance km');
near(g.d / 1852, 1179, 1, 'IST–AMS distance NM');
near(g.c, 312, 0.5, 'IST–AMS initial course');
const w = PHYS.wind(450, 312, 270, 80);
near(w.wca, -6.8, 0.05, 'wind correction angle');
near(w.hdg, 305, 0.5, 'heading');
near(w.gs, 387, 0.5, 'ground speed');
near(Math.sin(Math.PI / 180) * 60, 1.05, 0.005, '1-in-60 rule');
near(1852 / 0.3048 * Math.tan(3 * Math.PI / 180), 318, 0.5, 'glide path ft per NM');
const nv = calc('nav');
has(nv.rows[0][1], '305°', 'wind calculator heading');
has(nv.rows[1][1], '6.8° left', 'wind calculator correction');
has(nv.rows[2][1], '387 kt', 'wind calculator ground speed');
has(nv.rows[3][1], '3 h 3 min', 'wind calculator time');
has(nv.say, 'headwind of 59 kt', 'wind calculator headwind');
has(nv.say, '25 min longer', 'wind calculator time lost');
has(calc('nav', { ws: 0 }).rows[0][1], '312°', 'calm: heading = course');
has(calc('nav', { ws: 0 }).rows[3][1], '2 h 37 min', 'calm time');
has(calc('nav', { ws: 0 }).say, 'No crosswind', 'calm line');
has(calc('nav', { tas: 100, wd: 40, ws: 150 }).say, 'too strong', 'wind too strong');
has(calc('nav', { tc: 90, wd: 270, ws: 100 }).say, 'tailwind of 100 kt', 'tailwind');
has(calc('nav', { tc: 5, wd: 0, ws: 40 }).rows[0][1], '00', 'heading shown with three digits');
has(U.hdg(360), '000°', 'heading 360 shown as 000');

// Instruments lesson
near(PHYS.isaH(101325), 0, 1e-9, 'standard pressure is height 0');
near(PHYS.isaH(PHYS.isaP(3000)), 3000, 1, 'height from pressure undoes pressure from height');
near(PHYS.rho(3048), 0.905, 0.001, 'density at 10,000 ft');
near(PHYS.tas(100, 3048), 116.4, 0.1, 'true airspeed at 10,000 ft');
near(PHYS.tas(100, 0), 100, 1e-9, 'true airspeed at sea level');
near(PHYS.bankFor(51.444, 3 * Math.PI / 180) * 180 / Math.PI, 15.4, 0.1, 'standard turn at 100 kt');
near((PHYS.isaH(101300) - PHYS.isaH(99300)) / 0.3048, -551, 2, 'altimeter error for 993 hPa');
const ins = calc('instruments');
has(ins.rows[1][1], '116 kt', 'instruments calculator true airspeed');
has(ins.rows[2][1], '9,450 ft', 'instruments calculator real height');
has(ins.rows[3][1], '+550 ft', 'instruments calculator altimeter error');
n++; assert.ok(ins.warn, 'a low is a warning');
has(calc('instruments', { p: 1030 }).say, 'higher', 'high pressure: higher than shown');
n++; assert.ok(!calc('instruments', { p: 1030 }).warn, 'a high is no warning');
has(calc('instruments', { p: 1013 }).say, 'right', 'standard pressure: no error');
has(calc('instruments', { h: 0, p: 993 }).say, 'in the way', 'below the ground');

// Landing gear lesson
{ const r = PHYS.stop(66000, 69.444, 2);
  near(r.e / 1e6, 159, 0.5, 'landing energy MJ'); near(r.d, 1206, 1, 'stopping distance'); near(r.t, 35, 0.5, 'stopping time'); near(r.f / 1000, 132, 0.1, 'average force kN');
  near(0.4 * 0.92 * 66000 * PHYS.g / 1000, 238, 0.5, 'brake limit without lift kN'); near(0.4 * 0.92 * 0.2 * 66000 * PHYS.g / 1000, 48, 0.5, 'brake limit with 80% lift kN'); }
near(PHYS.aqua(200), 127, 0.5, 'aquaplaning speed');
const lg = calc('gear');
has(lg.rows[0][1], '159 MJ', 'gear calculator energy'); has(lg.rows[1][1], '275', 'gear calculator cars'); has(lg.rows[2][1], '1,206 m', 'gear calculator distance');
n++; assert.ok(lg.warn && !calc('gear', { v: 110 }).warn, 'aquaplaning warning only above the speed');
has(calc('gear', { v: 110 }).say, 'below', 'below the aquaplaning speed');

// Ice: the warming at the front edge and the stall speed with ice
near(PHYS.ram(236), 27.7, 0.05, 'warming at 236 m/s'); near(PHYS.ram(75), 2.8, 0.05, 'warming at 75 m/s');
n++; assert.equal(PHYS.ram(0), 0, 'no speed, no warming'); n++; assert.equal(PHYS.iceStall(110, 0), 110, 'no ice, same stall speed');
near(PHYS.iceStall(110, 0.3), 131.5, 0.05, 'stall speed with 30% of the lift lost');
n++; assert.ok(calc('weather', {}).warn && !calc('weather', { c: 5 }).warn, 'ice warning only below freezing');
// Hovering
{
  const r = PHYS.hover(3500, 11, 0), big = PHYS.hover(3500, 22, 0), up = PHYS.hover(3500, 11, 3000);
  near(r.A, 95.03, 0.01, 'rotor area'); near(r.load, 361.2, 0.3, 'load on the rotor'); near(r.v, 12.14, 0.02, 'air speed through the rotor');
  near(r.p / 1000, 417, 1, 'least power'); near(r.real / 1000, 595, 2, 'real power'); near(r.p, 3500 * PHYS.g * r.v, 1e-6, 'power is thrust times speed');
  near(big.p / r.p, 0.5, 1e-9, 'twice the diameter, half the power'); near(up.p / r.p, Math.sqrt(PHYS.rho(0) / PHYS.rho(3000)), 1e-9, 'power in thin air');
}

// Gliding
{ const v = 25, r = PHYS.soar(1000, 34, v, 0, 0), wind = PHYS.soar(1000, 34, v, 30 / 3.6, 0), sinking = PHYS.soar(1000, 34, v, 0, -1);
  near(r.sink, 0.735, 0.001, 'sink rate of the glider'); near(r.d, 34000, 1e-6, 'glide in still air'); near(600 * PHYS.g / 34, 173, 0.2, 'drag of the glider'); near(600 * PHYS.g * r.sink / 1000, 4.33, 0.01, 'power from the weight');
  near(wind.d / 1000, 22.7, 0.05, 'glide against the wind'); near(sinking.d / 1000, 14.4, 0.05, 'glide in sinking air'); near(1000 / (3 - 1) / 60, 8.33, 0.01, 'minutes to climb 1,000 m');
  n++; assert.equal(PHYS.soar(1000, 25, 25, 0, 1).d, Infinity, 'air rising as fast as the glider sinks: no limit'); n++; assert.equal(PHYS.soar(1000, 34, 25, 25, 0).d, 0, 'wind as fast as the glider: no distance');
  const g0 = calc('glider'), up = calc('glider', { a: 3 }), stuck = calc('glider', { v: 70, w: 60 });
  has(g0.rows[0][1], '0.74', 'glider calculator sink'); has(g0.rows[2][1], '34', 'glider calculator distance'); has(g0.rows[3][1], '34.0 : 1', 'glider calculator glide'); has(up.rows[1][0], 'Climbs', 'glider calculator climbs'); has(up.say, 'does not come down', 'glider calculator no limit');
  n++; assert.ok(!/NaN|undefined|Infinity/.test(JSON.stringify([g0, up, stuck, calc('glider', { w: -40, a: 5 })])), 'glider calculator values'); }
// Scooping
{ const r = PHYS.scoop(130 / 3.6, 6137, 12);
  near(r.q, 511, 0.5, 'water each second'); near(r.f / 1000, 18.5, 0.05, 'drag of scooping'); near(r.f / PHYS.g / 1000, 1.88, 0.01, 'the same as the weight of 1.9 t'); near(r.d, 433, 1, 'distance on the water'); near(r.a * 1e4, 141.6, 0.2, 'least opening'); near(r.h, 66.5, 0.1, 'height the speed could push water');
  const s0 = calc('seaplane'); has(s0.rows[0][1], '511', 'scoop calculator flow'); has(s0.rows[1][1], '18.5', 'scoop calculator drag'); has(s0.rows[2][1], '433', 'scoop calculator distance'); has(s0.rows[3][1], '142', 'scoop calculator opening'); }

// Faster than sound
{ const r = PHYS.sonic(1.8, 12000);
  near(r.a, 295.07, 0.05, 'speed of sound at 12 km'); near(PHYS.sonic(1.1, 0).a * 3.6, 1225, 0.5, 'speed of sound at sea level km/h'); near(r.v * 3.6, 1912, 1, 'Mach 1.8 in km/h'); near(r.mu * 180 / Math.PI, 33.75, 0.01, 'Mach angle');
  near(r.x / 1000, 17.96, 0.01, 'boom behind the jet'); near(r.t, 33.8, 0.05, 'delay of the boom'); near(r.t0 - 273.15, 83.9, 0.1, 'stopped air °C');
  const s0 = calc('sonic'); has(s0.rows[2][1], '33.7', 'sonic calculator angle'); has(s0.rows[3][1], '18', 'sonic calculator distance'); has(s0.say, '34', 'sonic calculator delay'); }

// Air traffic control: landings one after another
{ const r = PHYS.landings(4, 140, 20);
  near(r.g, 120, 1e-9, 'ground speed on the approach'); near(r.t, 120, 1e-9, 'seconds between landings'); near(r.n, 30, 1e-9, 'landings per hour'); near(PHYS.landings(4, 140, 0).n, 35, 1e-9, 'landings per hour without wind');
  near(1.23 * Math.sqrt(35000), 230, 0.2, 'reach of the radio');
  const a0 = calc('atc'); has(a0.rows[1][1], '120 s', 'atc calculator time'); has(a0.rows[2][1], '30.0', 'atc calculator landings'); has(a0.say, '35.0', 'atc calculator without wind'); }

// Backup systems: the worked example of a piston 60 mm across
{ const r = PHYS.piston(3000 * 6894.757, 0.06, 0.1);
  near(r.f, 58483, 5, 'force of the piston'); near(r.f / 9.81 / 1000, 5.96, 0.01, 'tonnes'); near(r.q * 1000, 0.283, 0.001, 'litres a second'); near(r.q * 60000, 17, 0.05, 'litres a minute'); near(r.w, 5848, 2, 'power'); near(3000 / 14.696, 204, 0.5, 'times the air pressure');
  const s0 = calc('backup'); has(s0.rows[0][1], '58.5 kN', 'piston calculator force'); has(s0.rows[1][1], '6.0 t', 'piston calculator weight'); has(s0.rows[2][1], '17.0', 'piston calculator oil'); has(s0.rows[3][1], '5.8 kW', 'piston calculator power'); has(s0.say, '195', 'piston calculator people'); }

// Runway lights: the worked example 3 NM out at 1,100 ft
{ const r = PHYS.papi(5556, 1100 * 0.3048), D = Math.PI / 180;
  near(r.path, 291, 0.3, 'height of the 3° path'); near(r.path / 0.3048, 955, 1, 'height of the 3° path in feet'); near(r.a, 3.45, 0.006, 'angle to the lights'); near(72 * Math.tan(3 * D), 3.8, 0.05, 'rate of descent'); near(140 * 1852 / 3600 * Math.tan(3 * D) / 0.3048 * 60, 743, 1, 'rate of descent in feet a minute');
  [[2, 0], [2.7, 1], [3, 2], [3.3, 3], [4, 4]].forEach(([a, w]) => { n++; assert.equal(PHYS.papi(1000, 1000 * Math.tan(a * D)).white, w, `white lights at ${a}°`); });
  const s0 = calc('signs'); has(s0.rows[0][1], '3.45', 'runway light calculator angle'); has(s0.rows[1][1], '3', 'runway light calculator white'); has(s0.rows[3][1], '955 ft', 'runway light calculator path'); has(s0.say, 'too high', 'runway light calculator words'); }

// Propeller: the worked example of a trainer at 110 kt; control locks: a gust on a parked trainer
{ const r = PHYS.prop(1.9, 2400, 110 * 1852 / 3600), D = 180 / Math.PI;
  near(r.vt, 238.8, 0.1, 'tip speed'); near(r.m, 0.72, 0.005, 'tip Mach number'); near(r.tip * D, 13.3, 0.05, 'path angle at the tip'); near(r.mid * D, 25.4, 0.05, 'path angle halfway');
  near(r.step, 1.41, 0.01, 'metres in one turn'); near(r.j, 0.74, 0.005, 'advance ratio'); near(0.8 * 80000 / (110 * 1852 / 3600), 1130, 2, 'thrust from 80 kW');
  const p0 = calc('prop'); has(p0.rows[0][1], '860 km/h', 'propeller calculator tip speed'); has(p0.rows[1][1], '0.72', 'propeller calculator Mach'); has(p0.rows[4][1], '1.41 m', 'propeller calculator step');
  const g = PHYS.gust(45 * 1852 / 3600, 1.1, 0.5); near(g.q, 328, 0.5, 'gust pressure'); near(g.f, 433, 0.5, 'gust force'); near(g.m, 108, 0.5, 'gust turning force'); near(PHYS.gust(90 * 1852 / 3600, 1.1, 0.5).m, 433, 1, 'twice the gust');
  const t0 = calc('tags'); has(t0.rows[1][1], '433 N', 'gust calculator force'); has(t0.rows[2][1], '44 kg', 'gust calculator weight'); has(t0.rows[3][1], '108 N·m', 'gust calculator turning force'); }

// New energy: 5 t of jet fuel against hydrogen and batteries, and the range on batteries
{ const E = 5000 * 43; near(E / 120, 1792, 1, 'hydrogen with the same energy'); near(E / 120 / 71, 25.2, 0.1, 'space for the hydrogen'); near(E / 120 / 71 / (5 / 0.8), 4, 0.05, 'times the space of jet fuel');
  near(E * 0.35 / 0.85 / 0.9 / 1000, 98, 0.5, 'tonnes of battery'); near(43 / 0.9, 48, 0.3, 'kilograms of battery for a kilogram of fuel'); near(1000 * 120 * 0.23 / 1000, 28, 0.5, 'power from the sun');
  near(PHYS.erange(250, 0.75, 18, 0.3) / 1000, 371.6, 0.2, 'range on batteries'); near(PHYS.erange(500, 0.75, 18, 0.3) / PHYS.erange(250, 0.75, 18, 0.3), 2, 1e-9, 'twice the battery');
  const s0 = calc('energy'); has(s0.rows[0][1], '372 km', 'battery calculator range'); has(s0.rows[1][1], '74 min', 'battery calculator time'); }

// How a drone flies: the worked example of 1.4 kg with rotors 24 cm across
{ const r = PHYS.hoverp(1.4, 0.24, 4, 0.5);
  near(r.t, 3.43, 0.01, 'thrust of each rotor'); near(r.a, 0.181, 0.001, 'area of the rotors'); near(r.v, 5.57, 0.01, 'speed of the air'); near(r.p0, 76.4, 0.2, 'least power'); near(r.p, 153, 0.5, 'real power'); near(70 * 0.85 / r.p * 60, 23.4, 0.1, 'minutes in the air');
  near(PHYS.hoverp(1.4, 0.48, 4, 0.5).p / r.p, 0.5, 1e-9, 'rotors twice as wide'); near(Math.tan(20 * Math.PI / 180), 0.364, 0.001, 'pull at 20°');
  const s0 = calc('drone'); has(s0.rows[0][1], '3.4 N', 'drone calculator thrust'); has(s0.rows[2][1], '153 W', 'drone calculator power'); has(s0.rows[3][1], '23 min', 'drone calculator time'); has(s0.say, '76', 'drone calculator bigger rotors'); }

// Without a pilot on board: 25 m/s and 60 m/s head on
{ const r = PHYS.avoid(25, 60, 2000, 5, 2);
  near(r.t, 23.5, 0.05, 'seconds until they meet'); near(r.left, 18.5, 0.05, 'seconds left to move'); assert.ok(r.s > 150, 'enough room from 2 km'); near(Math.sqrt(2 * 150 / 2), 12.2, 0.05, 'seconds for 150 m aside'); near(2 * 35786 / 300000, 0.24, 0.002, 'delay through a satellite');
  const q = PHYS.avoid(25, 60, 1000, 5, 2); near(q.t, 11.8, 0.05, 'seconds from 1 km'); near(q.left, 6.8, 0.05, 'seconds left from 1 km'); assert.ok(q.s < 150, 'too close from 1 km'); near(PHYS.avoid(60, 120, 500, 20, 2).s, 0, 1e-9, 'no time left at all'); n += 2;
  const s0 = calc('autonomy'); has(s0.rows[0][1], '23.5 s', 'avoid calculator time'); has(s0.rows[1][1], '18.5 s', 'avoid calculator time left'); has(s0.say, 'enough', 'avoid calculator words'); }

// A balloon of 2,200 m³ at 10 °C outside, 100 °C inside
{ const r = PHYS.balloon(2200, 10, 100);
  near(r.out, 1.25, 0.005, 'cool air'); near(r.in, 0.946, 0.005, 'warm air'); near(r.m, 660, 5, 'mass lifted at 100 °C'); near(PHYS.balloon(2200, 10, 80).m, 540, 5, 'mass lifted at 80 °C'); near(r.he / 2200, 1.07, 0.006, 'helium for each cubic metre');
  assert.ok(r.he > 3 * r.m, 'helium lifts more than three times as much'); assert.ok(PHYS.balloon(2200, 30, 20).m < 0, 'colder inside: nothing lifted'); n += 2;
  const s0 = calc('balloon'); has(s0.rows[0][1], '1.25 kg/m³', 'balloon calculator air outside'); has(s0.rows[2][1], '661 kg', 'balloon calculator mass'); }

// 17 December 1903: 340 kg, 47 m², 3 m/s over the ground into 12 m/s of wind
{ near(36.6 / 12, 3, 0.06, 'speed over the ground'); near(27 * 0.44704, 12, 0.1, 'the wind'); near(120 * 0.3048, 36.6, 0.05, 'first flight'); near(852 * 0.3048, 260, 0.5, 'fourth flight'); near(605 * 0.4536 + 66, 340, 1, 'weight with the pilot'); near(510 * 0.0929, 47.4, 0.1, 'wing area');
  near(PHYS.needcl(340, 47, 15, 1.27), 0.5, 0.01, 'lift coefficient with the wind'); near(PHYS.needcl(340, 47, 3, 1.27), 12, 0.5, 'and without');
  const s0 = calc('firstwings'); has(s0.rows[0][1], '15 m/s', 'first wings calculator airspeed'); has(s0.rows[1][1], '0.50', 'first wings calculator coefficient'); has(s0.say, 'Fast enough', 'first wings calculator words'); }

// New York to Paris 1927: 173 km/h, 1,700 L, 42 L an hour
{ near(5810 / 33.5, 173, 0.6, 'average speed'); const r = PHYS.ocean(173, 0, 1700, 42);
  near(r.t, 40, 0.6, 'hours in the air'); near(r.d, 7000, 20, 'distance'); near(r.d - 5810, 1200, 20, 'to spare'); near(PHYS.ocean(173, 20, 1700, 42).d, 6200, 20, 'with 20 km/h of headwind'); near(PHYS.ocean(173, 40, 1700, 42).d, 5400, 20, 'with 40 km/h');
  assert.equal(PHYS.ocean(100, 100, 1700, 42).d, 0, 'a headwind as fast as the aircraft'); n++;
  const s0 = calc('crossings'); has(s0.rows[0][1], '40.5 h', 'ocean calculator hours'); has(s0.rows[2][1], '7,000 km', 'ocean calculator distance'); has(s0.say, '1,190 km', 'ocean calculator words'); }

// The skin of a cabin: 57 kPa, 1.55 m, 0.9 mm, three times as much beside a hole
{ const r = PHYS.skin(57, 1.55, 0.9, 3); near(r.s, 98, 0.3, 'stress in the skin'); near(r.m, 295, 1, 'stress beside a hole');
  const s0 = calc('jetage'); has(s0.rows[0][1], '98 MPa', 'skin calculator stress'); has(s0.rows[1][1], '295 MPa', 'skin calculator at the opening'); has(s0.say, 'cracks can grow', 'skin calculator words'); }

// Rods that just carry 100 kN over 1 m: aluminium, steel, titanium, carbon fibre
{ [[460, 2780, 217, 0.60], [990, 7850, 101, 0.79], [950, 4430, 105, 0.47], [600, 1600, 167, 0.27]].forEach(([s, d, a, m]) => { const r = PHYS.rod(100, 1, s, d); near(r.a, a, 0.6, 'area of a rod'); near(r.m, m, 0.006, 'mass of a rod'); });
  near(PHYS.rod(100, 1, 600, 1600).m / PHYS.rod(100, 1, 460, 2780).m, 0.45, 0.01, 'carbon against aluminium');
  const s0 = calc('materials'); has(s0.rows[0][1], '167 mm²', 'rod calculator area'); has(s0.rows[1][1], '0.27 kg', 'rod calculator mass'); has(s0.rows[2][1], '0.60 kg', 'rod calculator aluminium'); has(s0.say, 'Lighter', 'rod calculator words'); }

// Rivets along a cabin: 57 kPa, 2 m, rivets 4.8 mm thick
{ const r = PHYS.rivet(57, 2, 4.8); near(r.q, 114, 0.01, 'pull on the joint'); near(114000 / 9.81 / 1000, 11.6, 0.1, 'in tonnes'); near(Math.PI * 4.8 ** 2 / 4, 18.1, 0.05, 'area of a rivet'); near(r.one, 3.26, 0.01, 'what one rivet carries'); near(r.n, 35, 0.1, 'rivets for each metre'); assert.equal(Math.ceil(r.n15), 53, 'with the safety factor'); n++;
  const s0 = calc('assembly'); has(s0.rows[0][1], '114 kN', 'rivet calculator pull'); has(s0.rows[1][1], '3.3 kN', 'rivet calculator strength'); has(s0.rows[2][1], '53', 'rivet calculator count'); has(s0.say, 'two or three rows', 'rivet calculator words'); }

// The wing test: 70 t, 2.5 and 1.5
{ const r = PHYS.ultimate(70, 2.5, 1.5); near(r.w, 687, 0.5, 'weight of 70 t'); near(r.lim, 1717, 0.5, 'limit load'); near(r.ult, 2575, 0.5, 'ultimate load'); near(r.t, 262.5, 0.01, 'as a mass'); near(r.t / 70, 3.75, 0.001, 'almost four aircraft');
  near(4 * 0.4536, 1.8, 0.02, 'the bird'); near(8 * 0.4536, 3.6, 0.03, 'the bird for the tail');
  const s0 = calc('testing'); has(s0.rows[1][1], '1,717 kN', 'test calculator limit'); has(s0.rows[2][1], '2,575 kN', 'test calculator ultimate'); has(s0.rows[3][1], '263 t', 'test calculator mass'); has(s0.say, 'Enough', 'test calculator words'); }

// Sound in metal: 6,300 m/s, 25 mm, an echo after 4 µs
{ near(PHYS.echo(6300, 4), 12.6, 0.001, 'depth of the echo'); near(6300 * 4e-3, 25.2, 0.001, 'there and back'); near(50 / 6300 * 1000, 7.9, 0.05, 'echo from the far side'); near(PHYS.echo(6300, 50 / 6300 * 1000), 25, 0.001, 'the far side is at 25 mm'); assert.ok(6300 / 343 > 18, 'faster than in air'); n++;
  const s0 = calc('care'); has(s0.rows[0][1], '12.6 mm', 'echo calculator depth'); has(s0.rows[1][1], '7.9 µs', 'echo calculator plate'); has(s0.rows[2][1], '45,625', 'flights in a life'); has(s0.say, 'hidden', 'echo calculator words'); }

// Air taxi: 2,200 kg, six rotors 2.8 m across, 150 kWh
{ const A = 6 * Math.PI * 1.4 ** 2, r = PHYS.taxi(2200, A, 60, 11, 150, 2, 20);
  near(A, 37, 0.1, 'area of the rotors'); near(r.ph / 1000, 513, 1, 'power to hover'); near(r.pc / 1000, 157, 0.5, 'power in cruise'); assert.ok(r.pc < r.ph / 3, 'under a third'); n++;
  near(r.eh, 17, 0.2, 'energy for hovering'); near(r.pc / 1000 * 50000 / 60 / 3600, 36, 0.5, 'energy for 50 km'); near(r.er, 52, 0.5, 'reserve'); near(PHYS.taxi(2200, Math.PI * 5.5 ** 2, 60, 11, 150, 2, 20).ph / 1000, 320, 1, 'one large rotor');
  assert.equal(PHYS.taxi(4000, 8, 60, 4, 30, 2, 45).d, 0, 'never a negative distance'); n++;
  const s0 = calc('airtaxi'); has(s0.rows[0][1], '512 kW', 'air taxi calculator hover'); has(s0.rows[1][1], '157 kW', 'air taxi calculator cruise'); has(s0.rows[3][1], '111 km', 'air taxi calculator range'); }

// Every lesson with a Go deeper panel has what the panel needs
LS.filter((l) => l.deep).forEach((l) => {
  const D = l.deep; n++;
  assert.ok(D.eqs.length && D.sym.length && D.ex.length && D.src.length && D.calc.inputs.length, l.id + ': incomplete panel');
  D.calc.inputs.forEach((i) => { n++; assert.ok(i.min <= i.val && i.val <= i.max, `${l.id}.${i.k}: start value out of range`);
    if (i.unit && i.unit !== 'x' && i.unit !== 'list' && i.unit !== 'ld') { n++; assert.match(U.unit(i.unit, i.val, i), /[^\d.,\s−-]/, `${l.id}.${i.k}: the slider shows no unit`); } });
  D.src.forEach((c) => { if (c[1]) { n++; assert.match(c[1], /^https:\/\//, l.id + ': source link'); } });
});

// Why and how: five questions in every lesson, each with one right and three different wrong answers,
// a why line and a step that the lesson has
const STEPS = (/const LESSON_N = \{([^}]*)\}/.exec(html) || [])[1].split(',').reduce((o, kv) => { const [k, v] = kv.split(':'); o[k.trim()] = +v; return o; }, {});
LS.forEach((l) => {
  n++; assert.equal((l.quiz || []).length, 5, l.id + ': five Why and how questions');
  l.quiz.forEach((it, i) => {
    const [q, right, wrong, why, step] = it, all = [right].concat(wrong);
    n++; assert.ok(q && right && why && wrong.length === 3, `${l.id} #${i + 1}: incomplete`);
    n++; assert.equal(new Set(all).size, 4, `${l.id} #${i + 1}: answers must differ`);
    n++; assert.ok(Number.isInteger(step) && step >= 1 && step <= STEPS[l.id], `${l.id} #${i + 1}: step ${step} out of range`);
  });
});

// Why and how, with numbers: in every language, each template's options read differently over many draws,
// and the right answers match the physics
const inLang = (lang) => new Function('LANG', 't', 'tf', code + '; return { numQs, pickNum, numItem, sourcesList };')(lang, t, tf);
['en', 'tr', 'nl', 'de'].forEach((lang) => {
  const M = inLang(lang), T = M.numQs();
  for (let i = 0; i < 500; i++) {
    const N = M.pickNum(T.map((x) => x.lid), 4), it = M.numItem(N), opts = [it[1]].concat(it[2]);
    n++; assert.equal(opts.length, 4, `${lang} template ${N.ti}: four options`);
    n++; assert.equal(new Set(opts).size, 4, `${lang} template ${N.ti} ${JSON.stringify(N.p)}: options must differ: ${opts.join(' | ')}`);
  }
  T.forEach((x, i) => { n++; assert.ok(STEPS[x.lid] && x.step >= 1 && x.step <= STEPS[x.lid], `template ${i}: lesson step`); });
});
{
  const T = inLang('en').numQs(), right = (lid, word, p) => T.find((x) => x.lid === lid && Object.keys(x.draw(() => 1)).join() === Object.keys(p).join() && x.make(p).q.includes(word)).make(p).right;
  has(right('axes', 'load factor', { b: 60 }), '2.00', 'load factor at 60°');
  has(right('glider', 'glide', { h: 900, e: 40 }), '36 km', 'glide from 900 m at 40 to 1');
  has(right('atc', 'Aircraft', { d: 4 }), '120 s', 'time between landings');
  has(right('prop', 'propeller', { d: 1.5 }), '216 km/h', 'speed from metres per turn');
  assert.equal(right('autonomy', 'meet', { d: 2, v: 80 }), '25 s', 'seconds until two aircraft meet'); assert.equal(right('airtaxi', 'energy', { d: 40 }), '30 kWh', 'energy for 40 km');
  has(right('energy', 'hydrogen', { m: 1 }), '14.1 m³', 'space for a tonne of hydrogen'); assert.equal(right('drone', 'rotors', { m: 1200 }), '300 g', 'weight on each rotor');
  assert.equal(right('crossings', 'far', { v: 170, h: 30 }), '5,100 km', 'distance from speed and hours'); assert.equal(right('jetage', 'long', { v: 1400 }), '4 hours', 'hours for 5,600 km');
  assert.equal(right('testing', 'wings', { m: 80 }), '300 t', 'load in the wing test'); assert.equal(right('care', 'echo', { u: 4 }), '12.6 mm', 'depth of a crack');
  assert.equal(right('materials', 'carbon', { m: 4 }), '1.8 kg', 'mass of the carbon rod'); assert.equal(right('assembly', 'rivets', { l: 6 }), '318', 'rivets in a joint');
  assert.equal(right('balloon', 'lift', { v: 2000 }), '600 kg', 'mass a balloon lifts'); assert.equal(right('firstwings', 'average', { k: [90, 15] }), '6 m/s', 'average speed');
  assert.equal(right('backup', 'piston', { k: 3 }), '9 times', 'force and width of a piston');
  assert.equal(right('signs', 'other end', { n: 7 }), '25', 'other end of runway 07'); assert.equal(right('signs', 'yellow', { d: 2400 }), '1,800 m', 'start of the yellow edge lights');
  assert.equal(right('tags', 'pin', { n: 3 }), '1', 'pins missed by three checks'); assert.equal(right('tags', 'pin', { n: 2 }), '10', 'pins missed by two checks');
  has(right('sonic', 'Mach', { m: 2 }), '2,120 km/h', 'speed at Mach 2');
  has(right('seaplane', 'drag', { q: 500, v: 35 }), '17.5 kN', 'drag of scooping 500 kg/s at 35 m/s');
  has(right('nav', 'how high', { d: 3 }), '950 ft', 'height 3 NM out on 3°');
  has(right('phases', 'dense', { h: 11 }), '30%', 'density at 11 km');
  has(right('flaps', 'share', { a: 1.5, b: 2.8 }), '73%', 'stall speed ratio with flaps');
  has(right('press', 'difference', { h: 11 }), '53 kPa', 'pressure difference at 11 km');
  has(right('phases', 'temperature', { h: 8 }), '−37 °C', 'temperature at 8 km');
  has(right('engines', 'efficiency', { ve: 300 }), '91%', 'propulsive efficiency');
  has(right('instruments', 'airspeed', { v: 100, h: 3000 }), '116 kt', 'true airspeed question');
  has(right('gear', 'roll', { v: 135 }), '1,210 m', 'stopping distance question');
  has(right('weather', 'stall speed', { v: 110, l: 30 }), '131 kt', 'stall speed with ice question');
  has(right('heli', 'least power', { k: 2 }), '0.71', 'rotor area question');
}
// The Sources list: no link twice, every lesson's sources in it
{
  const G = inLang('en').sourcesList(LS), urls = G.flatMap((g) => g.items.map((c) => c.url)).filter(Boolean), labels = G.flatMap((g) => g.items.map((c) => c.label));
  n++; assert.equal(new Set(urls).size, urls.length, 'a source link is listed twice');
  LS.filter((l) => l.deep).forEach((l) => l.deep.src.forEach((c) => { n++; assert.ok(c[1] ? urls.includes(c[1]) : labels.includes(c[0]), l.id + ': source missing from the list: ' + c[0]); }));
}

// Equation markup
assert.deepEqual(eqParts('C_{L,max} ≈ 2'), [{ t: 'C', st: '' }, { t: 'L,max', st: 'font-size:.68em;vertical-align:-.3em' }, { t: ' ≈ 2', st: '' }]); n++;
assert.deepEqual(eqParts('V^2 S').map((p) => p.t), ['V', '2', ' S']); n++;

console.log('deep: ' + n + ' checks passed');
