// Checks the children's path: its stops, reading level, translations, choice of voice, and that nothing is stored or sent.
// Run: node tools/tests/young.test.mjs
import fs from 'node:fs';
import assert from 'node:assert/strict';

const file = (p) => fs.readFileSync(new URL('../../' + p, import.meta.url), 'utf8'), html = file('design/project/Main.dc.html');
const cut = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); assert.ok(i >= 0 && j > i, 'missing ' + a); return html.slice(i, j); };
let n = 0; const ok = (x, what) => { n++; assert.ok(x, what); };
const code = cut('/*young*/', '/*end young*/'), tpl = cut('<!--young-->', '<!--end young-->');

// ---- the stops
const hkey = new Function(/function hkey\(str\)\{.*\}/.exec(html)[0] + '; return hkey;')();
const make = (LANG, win, rec) => new Function('LANG', 't', 'tf', 'CALM', 'artUrl', 'window', 'SpeechSynthesisUtterance', 'hkey', (rec ? code.replace(/\/\*voice\*\/.*?\/\*end voice\*\//, JSON.stringify(rec)) : code) + '; return { YOUNG, YOUNG_N, READ, youngTexts, youngView };')(LANG, (x) => x, (x, v) => x.replace(/\{(\w+)\}/g, (m, k) => v[k]), false, () => 'x', win, function (x) { this.text = x; }, hkey);
const { YOUNG, YOUNG_N, READ } = make('en', {}), all = YOUNG();
ok(all.length === YOUNG_N && YOUNG_N === 6, 'number of stops');
const lessons = /const LESSON_N = \{(.*?)\};/.exec(html)[1];
all.forEach((y) => {
  ok(y.ans.length === 3 && new Set(y.ans).size === 3 && y.right >= 0 && y.right < 3, y.id + ': three answers, one right');
  ok(new RegExp('\\b' + y.lesson + ': \\d').test(lessons), y.id + ': lesson exists');
  ok(y.p.length >= 2 && y.steps.length >= 2 && y.steps.length <= 4, y.id + ': lengths');
  for (const what of ['yg-sc', 'yg-steps', 'see']) ok(tpl.split('{{yg.is.' + y.id + '}}').length === 4, y.id + ': scene, steps and result drawn');
  const ol = new RegExp('yg\\.is\\.' + y.id + '\\}\\}"[^>]*><ol class="yg-steps">(.*?)</ol>', 's').exec(tpl);
  ok(ol && ol[1].split('<li>').length - 1 === y.steps.length, y.id + ': one drawing for each step');
});

// ---- plain enough: Flesch-Kincaid grade 4 or lower, no long sentences
const syl = (w) => { w = w.toLowerCase().replace(/[^a-z]/g, ''); if (w.length <= 3) return 1; w = w.replace(/(?:[^laeiouy]es|ed|[^laeiouy]e)$/, '').replace(/^y/, ''); return Math.max(1, (w.match(/[aeiouy]{1,2}/g) || []).length); };
for (const y of all) {
  const text = [...y.p, y.grown, ...y.steps, y.note, y.see, y.ask].filter(Boolean).join(' '), S = text.split(/[.!?]+\s*/).filter(Boolean), W = text.split(/\s+/).filter((w) => /[a-z]/i.test(w));
  const grade = 0.39 * W.length / S.length + 11.8 * W.reduce((a, w) => a + syl(w), 0) / W.length - 15.59;
  ok(grade <= 4, `${y.id}: grade ${grade.toFixed(1)}`);
  S.forEach((x) => ok(x.split(/\s+/).length <= 22, y.id + ': long sentence: ' + x));
}

// ---- every text in every language
const tsv = (l) => new Map(file(`tools/i18n/${l}.tsv`).split('\n').filter((x) => x.includes('\t')).map((x) => x.split('\t')));
const en = new Map([...tsv('en')].map(([k, v]) => [v, k])), used = [...code.matchAll(/\btf?\('((?:[^'\\]|\\.)*)'/g)].map((m) => m[1].replace(/\\'/g, "'"));
for (const l of ['tr', 'nl', 'de']) { const T = tsv(l); used.forEach((x) => ok(en.has(x) && T.get(en.get(x)), l + ': ' + x)); }

// ---- the voice: only one that lives on the device, in the right language
const V = (name, lang, localService, d) => ({ name, lang, localService, default: !!d });
const list = [V('Google UK', 'en-GB', false, true), V('Zarvox', 'en-US', true), V('Sam', 'en-US', true), V('Ann', 'en_GB', true), V('Google Deutsch', 'de-DE', false), V('Yelda', 'tr-TR', true)];
ok(READ.pick(list, 'en').name === 'Ann', 'British device voice first');
ok(READ.pick(list, 'tr').name === 'Yelda', 'Turkish device voice');
ok(READ.pick(list, 'de') === null, 'never a remote voice');
ok(READ.pick(list, 'nl') === null, 'never another language');
ok(READ.pick([V('Zarvox', 'en-US', true)], 'en').name === 'Zarvox' && READ.pick([], 'en') === null && READ.pick(undefined, 'en') === null, 'last resort and none');
ok(READ.pick([{ name: 'X', lang: 'en-GB' }], 'en') === null, 'unknown place counts as remote');

// ---- reading starts, ends and stops
const said = []; let gone = 0, ends = 0;
const M = make('en', { speechSynthesis: { getVoices: () => list, speak: (u) => said.push(u), cancel: () => { gone++; } } });
M.READ.say(M.youngTexts(all[1], false), () => { ends++; });
ok(said.every((u) => u.voice.localService && u.lang === 'en_GB') && said[0].text === all[1].q, 'reads with the device voice, question first');
ok(!said.some((u) => u.text === all[1].see || all[1].ans.includes(u.text)), 'keeps the explanation and the answers to itself');
said.at(-1).onend(); said.at(-1).onend(); ok(ends === 1, 'ends once');
const from = said.length; M.READ.say(M.youngTexts(all[1], true), () => { ends++; }); M.READ.stop(); said.at(-1).onend();
ok(ends === 1 && gone === 3 && said.slice(from).some((u) => u.text === all[1].see), 'stopped by hand: no late ending; explanation read once opened');

// ---- recordings: only when the whole page has them; the device voice takes over when one fails
{ const T = M.youngTexts(all[1], true), P = []; function Au(){ P.push(this); this.srcs = []; } Au.prototype = { set src(x){ this.srcs.push(x); }, play(){ this.on = true; }, pause(){ this.on = false; } };
  const win = { SK_BASE: '/', Audio: Au, speechSynthesis: { getVoices: () => list, speak: (u) => talk.push(u), cancel(){} } }, talk = []; let done = 0;
  const R = make('en', win, { en: T.filter(Boolean).map(hkey) }).READ;
  ok(R.clips(T, 'en').length === T.filter(Boolean).length && R.clips(T, 'tr') === null && R.clips(T.concat('Something new.'), 'en') === null, 'whole page or nothing');
  R.play(T, () => { done++; }); ok(P.length === 1 && P[0].on && P[0].srcs[0] === '/voice/en/' + hkey(all[1].q) + '.mp3' && !talk.length, 'plays the recording');
  P[0].onended(); await new Promise((r) => setTimeout(r, 650)); ok(P.length === 1 && P[0].srcs.length === 2, 'one player for all clips');
  P[0].onerror(); P[0].onerror(); ok(talk.length === T.filter(Boolean).length - 1 && talk[0].text === all[1].p[0], 'goes on with the device voice'); talk.at(-1).onend(); ok(done === 1, 'and ends once');
  R.play(T, () => { done++; }); R.stop(); P[0].onended(); P[0].onerror(); ok(done === 1 && !P[0].on, 'stopped by hand'); }
{ const list = JSON.parse(/\/\*voice\*\/(.*?)\/\*end voice\*\//.exec(html)[1].replace(/(\w+):/g, '"$1":').replace(/'/g, '"')), base = new URL('../../voice/', import.meta.url);
  for (const l of Object.keys(list)) for (const k of list[l]) ok(fs.existsSync(new URL(l + '/' + k + '.mp3', base)), 'recording is there: ' + l + ' ' + k); }

// ---- a wrong answer never shows which one is right
const S = { view: 'young', ystop: 1, yans: 0, ysee: false, yread: false, yvoice: true, yplay: true }, look = (a, right, chosen) => a && right ? ['', 'RIGHT'] : a && chosen ? ['', 'YOURS'] : ['', ''];
ok(make('en', {}).youngView(S, { state: S }, look, (x) => x).opts.every((o) => o.mark !== 'RIGHT'), 'wrong answer keeps the right one hidden');
ok(make('en', {}).youngView({ ...S, yans: 1 }, { state: S }, look, (x) => x).opts[1].mark === 'RIGHT', 'right answer marked');

// ---- the last page, and the ways in
const end = make('en', {}); end.v = new Function('flyTrips', 'flyArt', 't', 'tf', 'LANG', 'CALM', 'artUrl', 'window', code + '; return youngView({ view: "young", ystop: YOUNG_N + 1, yans: null }, {}, null, null);')(() => ['castle', 'windmill', 'airport'].map((id) => ({ label: id, href: '#fly/' + id, img: 'x' })), () => 'x', (x) => x, (x) => x, 'en', false, () => 'x', {});
ok(end.v.end && !end.v.stop && !end.v.start && end.v.fly.length === 3 && end.v.fly.every((f) => f.href.startsWith('#fly/')), 'last page');
// the sheets to print
for (const l of ['en', 'tr', 'nl', 'de']) {
  const P = (k) => new Function('t', 'tf', 'LANG', 'CALM', 'artUrl', 'window', code + '; return youngView({ view: "young", ystop: YOUNG_PRINT + ' + k + ', yans: null }, {}, null, null);')((x) => x, (x, v) => x.replace(/\{(\w+)\}/g, (m, a) => v[a]), l, false, (key, make) => key.startsWith('YC') ? make() : key, { print(){} });
  const A = P(0), ex = A.sheets.filter((x) => x.isEx), cuts = A.sheets.filter((x) => x.isCut);
  ok(A.print && !A.end && !A.stop && !A.start, l + ': the print page is not another page as well');
  ok(ex.length === 6 && cuts.length === 2, l + ': six sheets and two to cut out');
  all.forEach((y, i) => { const e = ex[i]; ok(e.q === y.q && e.see === y.see && e.need === y.need && e.grown === y.grown && e.note === y.note && e.steps.map((x) => x.x).join() === y.steps.join(), l + ' sheet ' + (i + 1) + ': same texts as the stop');
    const O = P(i + 1); ok(O.sheets.filter((x) => x.isEx).length === 1 && O.sheets[0].q === y.q && O.backHref === '#young/' + (i + 1) && O.picks.filter((c) => c.cls === 'on').length === 1, l + ' sheet ' + (i + 1) + ': alone'); });
  cuts.forEach((c) => ok(c.img.startsWith('<svg') && !/NaN|undefined/.test(c.img), l + ': shape drawn'));
}
ok(html.includes('href="#young/print"') && html.includes('href="{{yg.printHref}}"'), 'ways to the print page');
ok(html.split('<a class="yg-band" href="#young">').length === 3, 'a way in on the home page and above the lessons');
for (const l of ['', 'tr/', 'nl/', 'de/']) ok(all.every((y, i) => file(l + 'index.html').includes('<a href="#young/' + (i + 1) + '">')), l + ': stops in the plain page');

// ---- nothing stored, nothing sent, no way off the site
ok(!/localStorage|sessionStorage|indexedDB|cookie|fetch\(|XMLHttpRequest|sendBeacon/.test(code), 'nothing stored or sent');
ok(!/https?:\/\/(?!www\.w3\.org)/.test(code + tpl), 'no links out');
ok(/<sc-if value="\{\{social\}\}"[^>]*><div class="sk-footl">/.test(html), 'social links can be hidden');
console.log(n + ' checks passed');
