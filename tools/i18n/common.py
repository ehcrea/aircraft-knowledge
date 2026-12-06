"""Shared helpers for the translation scripts."""
import json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, '..', '..', 'design', 'project', 'Main.dc.html')
LANGS = ['tr', 'nl', 'de']


def hkey(text):
    """FNV-1a over UTF-16 code units, base 36: the same as hkey() in the page."""
    h = 0x811c9dc5
    b = text.encode('utf-16-le')
    for i in range(0, len(b), 2):
        h ^= b[i] | (b[i + 1] << 8)
        h = (h * 0x01000193) & 0xffffffff
    digits = '0123456789abcdefghijklmnopqrstuvwxyz'
    out = ''
    while True:
        h, r = divmod(h, 36)
        out = digits[r] + out
        if h == 0:
            return out


def esc(text):
    return text.replace('\\', '\\\\').replace('\t', '\\t').replace('\n', '\\n')


def unesc(text):
    return re.sub(r'\\(.)', lambda m: {'t': '\t', 'n': '\n', '\\': '\\'}.get(m.group(1), m.group(1)), text)


def english_strings():
    """All English strings shown on the page, in reading order, as (section, text)."""
    js = r'''
const fs = require('fs');
const s = fs.readFileSync(process.argv[1], 'utf8');
const a = s.indexOf('const SHIPS = ['), b = s.indexOf('const TOUCH');
const pre = s.slice(s.lastIndexOf('<script', a), a).replace(/^<script[^>]*>/, '');
const code = pre + s.slice(a, b)
  .replace('const SHIPS', 'globalThis.SHIPS').replace('const GLOSS', 'globalThis.GLOSS')
  .replace('const NOUN', 'globalThis.NOUN').replace('const SVGT', 'globalThis.SVGT');
eval(code);
const k = s.slice(b, s.indexOf('class Component'));
eval(k.replace(/const TOUCH[^\n]*\n/, '').replace('const KICK', 'globalThis.KICK'));
const out = [];
const add = (sec, x) => { if (typeof x === 'string' && x.trim()) out.push([sec, x]); };
const script = s.slice(s.indexOf('<script type="text/x-dc"'));
const lit = /\bt[f]?\('((?:[^'\\]|\\.)*)'/g; let m;
while ((m = lit.exec(script))) add('ui', m[1].replace(/\\'/g, "'"));
SVGT.forEach((x) => add('ui', x));
Object.values(KICK).forEach((x) => add('ui', x));
Object.values(NOUN).forEach((x) => add('ui', x));
GLOSS.forEach((g) => { add('glossary', g.cat); add('glossary', g.term); add('glossary', g.def); });
SHIPS.forEach((sh) => {
  const sec = 'ship ' + sh.id;
  add(sec, sh.label); add(sec, sh.title); add(sec, sh.kicker); add(sec, sh.intro);
  sh.facts.forEach((f) => { add(sec, f[0]); add(sec, f[1]); });
  sh.list.forEach((n, i) => {
    add(sec, n);
    const z = sh.spots.find((z) => z[0] === i + 1); if (z) add(sec, z[6]);
    if (sh.views) Object.values(sh.views).forEach((v) => v.forEach((z) => { if (z[0] === i + 1 && z[6] && (!sh.spots.find((y) => y[0] === i + 1))) add(sec, z[6]); }));
  });
  sh.spots.forEach((z) => add(sec, z[6]));
  if (sh.views) Object.values(sh.views).forEach((v) => v.forEach((z) => add(sec, z[6])));
});
process.stdout.write(JSON.stringify(out));
'''
    raw = subprocess.run(['node', '-e', js, MAIN], capture_output=True, text=True, check=True).stdout
    seen, out = set(), []
    for sec, text in json.loads(raw):
        if text not in seen:
            seen.add(text)
            out.append((sec, text))
    return out


def read_tsv(path):
    d = {}
    if not os.path.exists(path):
        return d
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or line.startswith('#'):
            continue
        key, _, text = line.partition('\t')
        d[key] = unesc(text)
    return d
