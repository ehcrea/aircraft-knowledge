// node tools/seo_content.mjs <Main.dc.html>  ->  JSON on stdout: the page's text per language.
// Runs the page logic outside the browser (DOM stubbed) and reads its data in each language,
// so tools/build.py can write plain HTML that search engines and link previews can read.
import fs from 'node:fs';
import vm from 'node:vm';

const src = fs.readFileSync(process.argv[2], 'utf8');
const logic = src.match(/<script[^>]*data-dc-script[^>]*>([\s\S]*?)<\/script>/)[1];
const stub = new Proxy(function () {}, { get: (t, k) => (k === Symbol.toPrimitive ? () => '' : stub), apply: () => stub, construct: () => stub });
const ctx = {
  document: stub, history: stub, console,
  localStorage: { getItem() { return null; }, setItem() {} },
  navigator: { language: 'en' }, location: { hash: '', search: '' },
  setTimeout() {}, requestAnimationFrame() {}, DCLogic: class {},
};
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(logic + '\n;globalThis.__sk = { SHIPS, GLOSS, LANGS, lessonsData, YOUNG, seoText, t, setLang: (l) => { LANG = l; } };', ctx);
const K = ctx.__sk;

const out = {};
for (const [lang] of K.LANGS) {
  K.setLang(lang);
  const t = K.t;
  out[lang] = {
    seo: K.seoText(),
    h: { ships: t('Aircraft'), learn: t('How it works'), gloss: t('Glossary'), quiz: t('Quiz'), site: t('Aircraft Knowledge') },
    ships: K.SHIPS.map((s) => ({ id: s.id, title: t(s.title), intro: t(s.intro), parts: (s.list || []).map((p) => t(p)) })),
    lessons: K.lessonsData().map((l) => ({ id: l.id, title: l.title, steps: l.steps.map(([h, p]) => [h, p]) })),
    young: { h: t('Young explorers'), p: t('Big questions about flying. At each stop you watch, read and try something yourself.'), stops: K.YOUNG().map((y) => [y.q, y.p.join(' ')]) },
    gloss: K.GLOSS.map((g) => ({ id: g.id, cat: t(g.cat), term: t(g.term), def: t(g.def) })),
  };
}
process.stdout.write(JSON.stringify(out));
