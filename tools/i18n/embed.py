"""Put the translations from tr.tsv, nl.tsv and de.tsv into Main.dc.html. Reports what is missing."""
import json, os, re
from common import HERE, MAIN, LANGS, english_strings, hkey, read_tsv

keys = {hkey(t): t for _, t in english_strings()}
data = {}
for lang in LANGS:
    d = read_tsv(os.path.join(HERE, lang + '.tsv'))
    used = {k: v for k, v in d.items() if k in keys}
    missing = [keys[k] for k in keys if k not in d]
    print(f'{lang}: {len(used)}/{len(keys)} translated, {len(d) - len(used)} unused')
    for m in missing[:5]:
        print('   missing:', m[:80])
    data[lang] = used
s = open(MAIN, encoding='utf-8').read()
blob = json.dumps(data, ensure_ascii=False, separators=(',', ':'), sort_keys=True)
s2 = re.sub(r'/\*i18n\*/.*?/\*endi18n\*/', lambda m: '/*i18n*/const I18N = ' + blob + ';/*endi18n*/', s, count=1, flags=re.S)
assert s2 != s or blob in s
open(MAIN, 'w', encoding='utf-8').write(s2)
