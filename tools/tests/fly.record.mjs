// Flies the trainer through fixed flights and returns its path, to prove that a change to the game's code did not change
// how the trainer flies. fly.test.mjs compares these with fly.trainer.json.
// Run: node tools/tests/fly.record.mjs --update   (only when the trainer is meant to fly differently)
import fs from 'node:fs';

export const file = new URL('./fly.trainer.json', import.meta.url);
export function record(F) {
  const out = {}, r9 = (v) => +v.toPrecision(9);
  const keep = (name, S, C, secs, each = 0.5) => {
    const L = [], n = Math.round(each * 120);
    for (let i = 0; i <= secs * 120; i++) {
      if (i % n === 0) { const h = F.hear(S, 0, false); L.push([...S.p, ...S.v, ...S.q, ...S.w, S.el, S.ai, S.ru, S.fl, S.thr, S.prop, S.al, S.n, h.rpm, h.wind].map(r9).concat([S.mode + S.why, F.what(S, { thr: S.thr }) || '', S.stall ? 1 : 0, S.wheels])); }
      F.step(S, C(S, i / 120));
    }
    out[name] = L;
  };
  const kt = (S) => S.V / F.KT, help = (C) => (S, t) => F.steady(S, C(S, t));
  keep('takeoff', F.newState('runway'), (S) => ({ thr: 1, auto: true, pitch: kt(S) > 52 ? (S.wheels ? 0.7 : 0.15) : 0 }), 40);
  keep('handsoff', F.newState('air'), help((S) => ({ thr: S.thr, auto: true })), 40);
  keep('turn', F.newState('air'), help((S, t) => ({ thr: 0.8, auto: true, roll: t < 3 ? 0.4 : 0, pitch: 0.1 })), 40);
  keep('stall', F.newState('air'), (S, t) => ({ thr: 0, auto: true, pitch: t < 25 ? Math.min(1, t / 20) : -0.3 }), 35);
  keep('flaps', F.newState('air'), (S, t) => ({ thr: 0.6, flaps: t < 5 ? 0 : t < 15 ? 1 : 2, auto: true, yaw: t > 20 && t < 24 ? 0.5 : 0 }), 30);
  keep('gusts', F.newState('air', { from: 40, kt: 14, gust: 8 }), help((S) => ({ thr: 0.7, auto: true })), 30);
  keep('hard', Object.assign(F.newState('final'), { p: [100, 40, 0] }), () => ({ thr: 0, pitch: -0.2, auto: true }), 12);
  keep('taxi', F.newState('runway', { from: 0, kt: 12 }), (S, t) => ({ thr: t < 8 ? 0.6 : 0, brake: t > 10, yaw: t > 3 && t < 5 ? 0.6 : 0, auto: true }), 20);
  // the autopilot through every exercise
  for (const e of F.EX) {
    const X = F.exNew(e.id), S = F.newState(e.start, e.wind || null), C = { pitch: 0, roll: 0, yaw: 0, thr: S.thr, flaps: S.fl, brake: false, auto: e.auto !== false }, at = [];
    if (e.engine === false) C.thr = 0;
    const L = [];
    for (let i = 0; i < 240 * 120 && !X.done && S.mode === 'fly'; i++) {
      if (i % 2 === 0) { F.fly(S, X, C, 1 / 60); if (F.exCheck(X, S, C)) at.push(i); }
      if (i % 240 === 0) L.push([...S.p, ...S.v, ...S.q].map(r9));
      F.step(S, C);
    }
    out['show-' + e.id] = [at, X.done, S.mode, S.t, ...L];
  }
  for (const where of ['runway', 'air', 'final', 'high', 'mist']) { const S = F.newState(where); out['start-' + where] = [...S.p, ...S.v, ...S.q, S.thr, S.fl].map(r9); }
  out.numbers = [F.vstall(0), F.vstall(1), F.vstall(2), F.clmax(0), F.thrust(1, 40), F.coef(0.1, 1.5).cd].map(r9);
  return out;
}
if (process.argv[1] && process.argv[1].endsWith('fly.record.mjs')) {
  const src = fs.readFileSync(new URL('../game/fly.js', import.meta.url), 'utf8'), F = new Function('t', src + '; return FLY;')((x) => x).sim;
  const now = JSON.stringify(record(F));
  if (process.argv.includes('--update')) { fs.writeFileSync(file, now + '\n'); console.log('recorded', now.length, 'bytes'); }
  else console.log(now + '\n' === fs.readFileSync(file, 'utf8') ? 'the trainer flies as recorded' : 'THE TRAINER FLIES DIFFERENTLY');
}
