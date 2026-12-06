"""List the English strings that have no translation yet, as key | text. Run extract.py first.

    python3 missing.py          # missing in tr.tsv (the languages are filled together)
    python3 missing.py nl
"""
import os
import sys

from common import HERE, read_tsv

lang = sys.argv[1] if len(sys.argv) > 1 else 'tr'
en = read_tsv(os.path.join(HERE, 'en.tsv'))
have = read_tsv(os.path.join(HERE, lang + '.tsv'))
for k in en:
    if k not in have:
        print(k, '|', en[k])
