// Checks the anatomy 3D models: each builds, every numbered part has plates to pick, every plate belongs to a
// numbered part, and the part lists match the snapshot taken before the models were detailed out (so added detail
// never drops or renumbers a part). Run: node tools/tests/model3d.test.mjs   (add --update to retake the snapshot)
import fs from 'node:fs';
import assert from 'node:assert/strict';

const src = fs.readFileSync(new URL('../models/model3d.js', import.meta.url), 'utf8');
const H3D = new Function(src + '; return H3D;')();
const snapUrl = new URL('./model3d.parts.json', import.meta.url);
const ids = H3D.parts('narrowbody').ids, now = {};
let n = 0;
for (const id of ids) {
  const P = H3D.parts(id); now[id] = P.anch;
  const missing = P.anch.filter((k) => !P.plates.includes(k)), stray = P.plates.filter((k) => !P.anch.includes(k));
  n++; assert.deepEqual(missing, [], `${id}: numbered parts with nothing to pick: ${missing}`);
  n++; assert.deepEqual(stray, [], `${id}: plates of parts with no number: ${stray}`);
  const g = H3D.geometry(id); n++; assert.ok(g.fill.length > 1000, `${id}: has a mesh`);
}
if (process.argv.includes('--update') || !fs.existsSync(snapUrl)) fs.writeFileSync(snapUrl, JSON.stringify(now, null, 1) + '\n');
const snap = JSON.parse(fs.readFileSync(snapUrl, 'utf8'));
for (const id of ids) { n++; assert.deepEqual(now[id], snap[id], `${id}: the part list changed`); }
n++; assert.deepEqual(Object.keys(now).sort(), Object.keys(snap).sort(), 'the same models as in the snapshot');
console.log(`model3d: ${n} checks passed`);
