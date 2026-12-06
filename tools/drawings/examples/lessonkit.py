"""Shared helpers for the How it works lessons written by tools/drawings/lesson_*.py.

A lesson script calls install(...) with its drawing, its CSS, the lessonsData() entry and its labels.
Everything it writes into Main.dc.html sits between markers, so running a script again replaces it.

Step classes on the svg: rN = step N reached, cN = step N current (see the app's lessonsData()).
Labels made with labels() show only while their own step is current, fading in after a delay.
"""
import os
import re

_HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(_HERE, '..', '..', 'design', 'project', 'Main.dc.html')
N = '#0B2233'
SEA, SEA2, SKY, SAND, WAVE = '#C8DBE4', '#A9C6D4', '#EEF3F5', '#D9C7A0', '#8FB2C4'
RUST, CREAM, STEEL, GREY, ORANGE, YELLOW, GREEN = '#B8441A', '#FFFDF8', '#5B7380', '#8E9CA5', '#D9601E', '#E2B13C', '#5E7F6A'


def sky_sea(wl, bed=None, w=1000, h=440):
    """Sky, sea from wl down (to bed if given) and a wavy surface line; sand below bed."""
    o = [f'<rect x="0" y="0" width="{w}" height="{h}" fill="{SKY}"></rect>',
         f'<rect x="0" y="{wl}" width="{w}" height="{(bed or h) - wl}" fill="{SEA}"></rect>',
         f'<path d="M0,{wl} ' + ' '.join('q12,-5 24,0 t24,0' for _ in range(w // 48 + 1)) + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path>']
    if bed:
        o.append(f'<rect x="0" y="{bed}" width="{w}" height="{h - bed}" fill="{SAND}"></rect><path d="M0,{bed} H{w}" stroke="#8E7A50" stroke-width="1.5"></path>')
    return ''.join(o)


def labels(pfx, L, cls=None):
    """L: (x, y, anchor, step, delay, key). Text is {{an.l.<pfx>_<key>}}. cls: {key: 'extra classes'}."""
    cls = cls or {}
    out = []
    for x, y, a, st, d, k in L:
        extra = (' ' + cls[k]) if k in cls else ''
        out.append(f'<text x="{x}" y="{y}" text-anchor="{a}" class="o{st}{extra}" style="--d: {d}s">{{{{an.l.{pfx}_{k}}}}}</text>')
    return ''.join(out)


def step_css(sel, n):
    """Labels and other .oN elements: hidden, faded in while step N is current."""
    return (','.join(f'{sel} .o{k}' for k in range(1, n + 1)) + '{opacity:0}'
            + ''.join(f'{sel}.c{k} .o{k}{{animation:an-fade .9s ease-out var(--d,0s) both}}' for k in range(1, n + 1)))


def arrow(x1, y1, x2, y2, cls='', color=N, w=2.2, head=8):
    """A straight arrow from (x1,y1) to (x2,y2)."""
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - head * math.cos(a - 0.45), y2 - head * math.sin(a - 0.45)
    hx2, hy2 = x2 - head * math.cos(a + 0.45), y2 - head * math.sin(a + 0.45)
    c = f' class="{cls}"' if cls else ''
    return (f'<g{c}><path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round"></path>'
            f'<path d="M{hx1:.1f},{hy1:.1f} L{x2:.1f},{y2:.1f} L{hx2:.1f},{hy2:.1f}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"></path></g>')


def wrap_svg(inner, h=440):
    return (f'<svg class="{{{{an.cls}}}}" viewBox="0 0 1000 {h}" role="img" aria-label="{{{{an.title}}}}" style="display: block; width: 100%; height: auto">'
            + inner + '</svg>')


def _ends_comma(body):
    while body.endswith('*/'):
        body = body[:body.rindex('/*')].rstrip()
    return body.endswith(',')


def install(lid, after, svg, css, entry, labels_js, n):
    """Write lesson `lid` into Main.dc.html: drawing after lesson `after`'s drawing, CSS, data entry, labels, step count."""
    s = open(P, encoding='utf-8').read()
    # drawing
    s = re.sub(r'\n<sc-if value="\{\{an\.is\.%s\}\}".*?</sc-if>' % lid, '', s, flags=re.S)
    m = re.search(r'<sc-if value="\{\{an\.is\.%s\}\}".*?</sc-if>' % after, s, re.S)
    assert m, after
    s = s[:m.end()] + f'\n<sc-if value="{{{{an.is.{lid}}}}}" hint-placeholder-val="{{{{ false }}}}">\n' + svg + '\n</sc-if>' + s[m.end():]
    # CSS
    s = re.sub(r'/\*L:%s\*/.*?/\*end L:%s\*/' % (lid, lid), '', s, flags=re.S)
    i = s.index('<style id="sklearn">')
    j = s.index('</style>', i)
    s = s[:j] + f'/*L:{lid}*/' + css + f'/*end L:{lid}*/' + s[j:]
    # lessonsData entry: after the `after` entry's own marker, or at the end of the list
    s = re.sub(r'\n    /\*L:%s\*/.*?/\*end L:%s\*/' % (lid, lid), '', s, flags=re.S)
    a = s.index('function lessonsData(){')
    end = s.index('\n  ];\n}\nfunction anLabels', a)
    block = f'\n    /*L:{lid}*/' + entry.strip() + f'/*end L:{lid}*/'
    mk = s.find(f'/*end L:{after}*/', a, end)
    if mk >= 0:
        pos = mk + len(f'/*end L:{after}*/')
        s = s[:pos] + block + s[pos:]
    else:   # after a hand-written lesson: append, with a comma after the last entry
        body = s[a:end].rstrip()
        if not _ends_comma(body):
            s = s[:a] + body + ',' + s[end:]
            end = s.index('\n  ];\n}\nfunction anLabels', a)
        s = s[:end] + block + s[end:]
    if not entry.strip().endswith(','):
        raise ValueError('entry must end with a comma')
    # labels
    s = re.sub(r'\n    /\*L:%s\*/[^\n]*?/\*end L:%s\*/' % (lid, lid), '', s)
    b = s.index('function anLabels(){')
    e = s.index(' };\n}\n', b)
    body = s[b:e].rstrip()
    if not _ends_comma(body):
        s = s[:b] + body + ',' + s[e:]
        e = s.index(' };\n}\n', b)
    s = s[:e] + f'\n    /*L:{lid}*/' + labels_js.strip().rstrip(',') + f',/*end L:{lid}*/' + s[e:]
    # step count
    s = re.sub(r"(const LESSON_N = \{[^}]*?)(, %s: \d+)" % lid, r'\1', s)
    s = re.sub(r"(const LESSON_N = \{[^}]*?)( \};)", r'\1, %s: %d\2' % (lid, n), s, count=1)
    open(P, 'w', encoding='utf-8').write(s)
    print(lid, 'lesson written')
