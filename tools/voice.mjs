// The spoken texts of Young explorers: which there are, and recording them once with a voice service.
//
//   node tools/voice.mjs texts en water          show the texts of one stop (leave out the stop for all)
//   node tools/voice.mjs make en water           record what is missing, then list it in the design file
//   node tools/voice.mjs make en water --again   record it again
//   node tools/voice.mjs cut en water take.mp3 [words.json]   cut one take of a whole stop, with a long pause after each text, into its texts
//   node tools/voice.mjs list                    only refresh the list in the design file
//
// Voices: tools/voice.json, { "model": "...", "voices": { "en": "<voice id>", ... }, "settings": { ... } }.
// The key is read from the Mac's keychain (service "elevenlabs-api") and never written or shown.
// Only the public texts of the site are sent, and only when this script runs; the site itself never contacts the service.
import fs from 'node:fs';
import os from 'node:os';
import { execFileSync } from 'node:child_process';

const root = new URL('../', import.meta.url), MAIN = new URL('design/project/Main.dc.html', root), html = fs.readFileSync(MAIN, 'utf8');
const [cmd, lang, ...rest] = process.argv.slice(2), again = rest.includes('--again'), stop = rest.find((x) => !x.startsWith('--')), LANGS = ['en', 'tr', 'nl', 'de'];
const fail = (x) => { console.error(x); process.exit(1); };
const code = html.slice(html.indexOf('/*young*/'), html.indexOf('/*end young*/'));
const hkey = new Function(/function hkey\(str\)\{.*\}/.exec(html)[0] + '; return hkey;')();
const table = (l) => new Map(fs.readFileSync(new URL(`tools/i18n/${l}.tsv`, root), 'utf8').split('\n').filter((x) => x.includes('\t')).map((x) => x.split('\t')));

function texts(l, id){
  const T = l === 'en' ? null : table(l), t = (x) => (T && x ? T.get(hkey(x)) || fail(l + ': no translation: ' + x) : x);
  const { YOUNG, youngTexts } = new Function('LANG', 't', 'window', 'hkey', code + '; return { YOUNG, youngTexts };')(l, t, {}, hkey);
  const S = YOUNG().filter((y) => !id || y.id === id); if (!S.length) fail('no such stop: ' + id);
  return S.map((y) => ({ id: y.id, lines: youngTexts(y, true).filter(Boolean) }));
}
const path = (l, x) => new URL(`voice/${l}/${hkey(x)}.mp3`, root);
function list(){
  const V = {};
  for (const l of LANGS) { const all = [...new Set(texts(l).flatMap((s) => s.lines))], K = all.filter((x) => fs.existsSync(path(l, x))).map(hkey); if (K.length) V[l] = K; console.log(`${l}: ${K.length} of ${all.length} texts recorded`); }
  const js = '{' + Object.entries(V).map(([l, K]) => `${l}: [${K.map((k) => `'${k}'`).join(', ')}]`).join(', ') + '}';
  fs.writeFileSync(MAIN, html.replace(/\/\*voice\*\/.*?\/\*end voice\*\//, () => '/*voice*/' + js + '/*end voice*/'));
}
async function make(){
  const conf = JSON.parse(fs.readFileSync(new URL('tools/voice.json', root), 'utf8')), voice = conf.voices[lang], model = (conf.models || {})[lang] || conf.model; if (!voice) fail('tools/voice.json has no voice for ' + lang);
  let key; try { key = execFileSync('security', ['find-generic-password', '-s', 'elevenlabs-api', '-w'], { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim(); } catch (e) { fail('No key in the keychain under "elevenlabs-api".'); }
  if (!/^sk_\w{30,}$/.test(key)) fail('What the keychain holds under "elevenlabs-api" is not an API key; nothing was sent.');
  fs.mkdirSync(new URL(`voice/${lang}/`, root), { recursive: true }); let sent = 0;
  for (const s of texts(lang, stop)) for (const [i, x] of s.lines.entries()) {
    const f = path(lang, x); if (fs.existsSync(f) && !again) continue;
    // The neighbouring sentences are not spoken; they only help the voice find the right tone and language.
    const res = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${encodeURIComponent(voice)}?output_format=${conf.format}`, { method: 'POST', headers: { 'xi-api-key': key, 'content-type': 'application/json' },
      body: JSON.stringify({ text: x, model_id: model, voice_settings: model === 'eleven_multilingual_v2' ? conf.settings : undefined, previous_text: s.lines[i - 1], next_text: s.lines[i + 1] }) });
    if (!res.ok) { console.error(`stopped at "${x}": ${res.status} ${(await res.text()).slice(0, 300)}`); break; }
    fs.writeFileSync(f, Buffer.from(await res.arrayBuffer())); sent += x.length; console.log(`${s.id}: ${x}`);
  }
  console.log(sent + ' characters sent');
}
// One take of a whole stop, cut at its longest pauses. MP3 frames are copied as they are, so nothing is encoded again.
function cut(){
  const src = rest[1], lines = (texts(lang, stop)[0] || {}).lines; if (!src) fail('Use: node tools/voice.mjs cut <lang> <stop> <take.mp3>');
  const wav = `${os.tmpdir()}/voice-cut-${process.pid}.wav`; execFileSync('afconvert', ['-f', 'WAVE', '-d', 'LEI16', '-c', '1', src, wav]);
  const w = fs.readFileSync(wav); fs.unlinkSync(wav);
  const rate = w.readUInt32LE(24), at = w.indexOf('data', 36, 'latin1') + 8, n = (w.length - at) >> 1, step = Math.round(rate / 100), loud = [];
  for (let i = 0; i + step <= n; i += step) { let e = 0; for (let j = 0; j < step; j++) { const v = w.readInt16LE(at + 2 * (i + j)) / 32768; e += v * v; } loud.push(Math.sqrt(e / step) > 0.006); }
  for (let i = 0, j; i < loud.length; i = j) { for (j = i + 1; j < loud.length && loud[j] === loud[i]; j++); if (loud[i] && j - i < 4) loud.fill(false, i, j); } // a click in a pause is not speech
  // Which pauses lie between texts: those that make every part about as long as its text, long pauses first.
  const a = loud.indexOf(true), b = loud.lastIndexOf(true) + 1, gaps = []; let g = -1;
  for (let i = a; i < b; i++) { if (!loud[i]) { if (g < 0) g = i; } else if (g >= 0) { if (i - g > 12) gaps.push([g, i]); g = -1; } }
  const N = lines.length, P = gaps.length + 1; if (P < N) fail('Fewer pauses than texts; nothing was cut.');
  const sum = [0]; for (let i = 0; i < P; i++) sum.push(sum[i] + (i < P - 1 ? gaps[i][0] : b) - (i ? gaps[i - 1][1] : a));
  const rate100 = sum[P] / lines.join('').length, C = [[0]], from = [];
  for (let t = 1; t <= N; t++) { C[t] = []; from[t] = []; for (let e = t; e <= P; e++) for (let q = t - 1; q < e; q++) {
    if (C[t - 1][q] === undefined) continue;
    const c = C[t - 1][q] + 4 * Math.log((sum[e] - sum[q] + 5) / (rate100 * (lines[t - 1].length + 3) + 5)) ** 2 - (e === P ? 0 : Math.log((gaps[e - 1][1] - gaps[e - 1][0]) / 50));
    if (C[t][e] === undefined || c < C[t][e]) { C[t][e] = c; from[t][e] = q; } } }
  const K = []; for (let t = N, e = P; t > 0; t--) { const q = from[t][e], f = (sum[e] - sum[q]) / (rate100 * (lines[t - 1].length + 3)); if (f < 0.55 || f > 1.7) fail(`"${lines[t - 1]}" would be ${f.toFixed(1)} times as long as expected; nothing was cut.`); e = q; if (t > 1) K.unshift(gaps[q - 1]); }
  console.log(`${N} texts; shortest pause used ${Math.min(...K.map((x) => x[1] - x[0])) / 100} s`);
  const half = (x) => (x[1] - x[0]) / 200, parts = lines.map((x, i) => [i ? K[i - 1][1] / 100 - Math.min(0.12, half(K[i - 1])) : a / 100 - 0.12, i < N - 1 ? K[i][0] / 100 + Math.min(0.25, half(K[i])) : b / 100 + 0.25]);
  if (rest[2]) { // word times from the voice service, [{ text, start }]: every part must start where its first word does
    const W = JSON.parse(fs.readFileSync(rest[2], 'utf8')), w = (Array.isArray(W) ? W : W.words).filter((x) => x.type !== 'spacing' && !/^\[|\]$/.test(x.text)); let k = 0;
    const said = w.map((x) => x.text).join(' ').replace(/\s+/g, ' '), want = lines.map((x) => (/[.?!]$/.test(x) ? x : x + '.')).join(' '); if (said !== want) { let i = 0; while (said[i] === want[i]) i++; fail(`The take was made from another text, from "${said.slice(i, i + 40)}" instead of "${want.slice(i, i + 40)}"; nothing was cut.`); }
    lines.forEach((x, i) => { const at = i ? K[i - 1][1] / 100 : a / 100; if (!w[k] || Math.abs(w[k].start - at) > 0.4) fail(`"${x}" starts at ${w[k] && w[k].start} s, not ${at} s; nothing was cut.`); k += x.split(/\s+/).length; });
    console.log('the word times agree');
  }
  const mp3 = fs.readFileSync(src), F = [], KB = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320];
  let p = mp3.toString('latin1', 0, 3) === 'ID3' ? 10 + ((mp3[6] << 21) | (mp3[7] << 14) | (mp3[8] << 7) | mp3[9]) : 0;
  while (p + 4 <= mp3.length && mp3[p] === 255 && (mp3[p + 1] & 0xfe) === 0xfa) { const size = Math.floor(144000 * KB[mp3[p + 2] >> 4] / [44100, 48000, 32000][(mp3[p + 2] >> 2) & 3]) + ((mp3[p + 2] >> 1) & 1); if (!/Xing|Info/.test(mp3.toString('latin1', p, p + 60))) F.push([p, p + size]); p += size; }
  if (Math.abs(F.length * 1152 / rate - n / rate) > 0.2) fail('Could not read the MP3 frames; nothing was cut.');
  fs.mkdirSync(new URL(`voice/${lang}/`, root), { recursive: true });
  lines.forEach((x, i) => { const [s, e] = parts[i].map((q) => Math.max(0, Math.min(F.length - 1, Math.round(q * rate / 1152)))); fs.writeFileSync(path(lang, x), mp3.subarray(F[s][0], F[e][1])); console.log(`${(parts[i][1] - parts[i][0]).toFixed(1)} s  ${x}`); });
}
if (cmd === 'texts' && LANGS.includes(lang)) { let c = 0; for (const s of texts(lang, stop)) { console.log(`\n## ${s.id}`); s.lines.forEach((x) => { c += x.length; console.log(x); }); } console.log(`\n${c} characters`); }
else if (cmd === 'make' && LANGS.includes(lang)) { await make(); list(); }
else if (cmd === 'cut' && LANGS.includes(lang)) { cut(); list(); }
else if (cmd === 'list') list();
else fail('Use: node tools/voice.mjs texts|make|cut <en|tr|nl|de> [stop] [--again], or list');
