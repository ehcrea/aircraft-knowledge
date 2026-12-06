"""Add a batch of translations to tr.tsv, nl.tsv and de.tsv in one go.

    python3 add.py batch.py

batch.py holds one dict, T = {key: (turkish, dutch, german)}, with the keys from en.tsv (run extract.py first,
then list the keys that en.tsv has and tr.tsv does not). Keys already translated are left alone, and keys that
are not in en.tsv are reported and skipped. Then run embed.py and rebuild.
"""
import importlib.util
import os
import sys

from common import HERE, LANGS, esc, read_tsv

spec = importlib.util.spec_from_file_location('batch', sys.argv[1])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
en = read_tsv(os.path.join(HERE, 'en.tsv'))
for i, lang in enumerate(LANGS):
    path = os.path.join(HERE, lang + '.tsv')
    have = read_tsv(path)
    add = [(k, v[i]) for k, v in m.T.items() if k in en and k not in have]
    bad = [k for k in m.T if k not in en]
    with open(path, 'a', encoding='utf-8') as f:
        for k, v in add:
            f.write(f'{k}\t{esc(v)}\n')
    print(lang, 'added', len(add), 'unknown keys', bad)
