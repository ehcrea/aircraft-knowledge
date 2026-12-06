"""Write en.tsv: every English string on the page with its key. Translators copy it to xx.tsv."""
import os
from common import HERE, english_strings, hkey, esc

rows, last = [], None
for sec, text in english_strings():
    if sec != last:
        rows.append('# ' + sec)
        last = sec
    rows.append(hkey(text) + '\t' + esc(text))
open(os.path.join(HERE, 'en.tsv'), 'w', encoding='utf-8').write('\n'.join(rows) + '\n')
print(sum(1 for r in rows if not r.startswith('#')), 'strings')
