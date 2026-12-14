"""The Let's fly! game (fly.js) goes into the page's script.

    python3 tools/game/fly.py

Puts fly.js between /*fly*/ and /*end fly*/ right after the 3D models (/*end H3D*/), so running it again replaces it.
The page's template and render values (the section, its canvas and buttons) are in Main.dc.html itself.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, '..', '..', 'design', 'project', 'Main.dc.html')

js = open(os.path.join(HERE, 'fly.js'), encoding='utf-8').read().strip()
s = open(P, encoding='utf-8').read()
s = re.sub(r'/\*fly\*/.*?/\*end fly\*/\n', '', s, flags=re.S)
anchor = '/*end H3D*/\n'
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + '/*fly*/\n' + js + '\n/*end fly*/\n')
open(P, 'w', encoding='utf-8').write(s)
print('installed fly.js,', len(js), 'chars')
