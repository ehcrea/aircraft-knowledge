"""Shared helpers for the How it works lessons written by tools/drawings/lesson_*.py.

A lesson script calls install(...) with its drawing, its CSS, the lessonsData() entry and its labels. Everything it
writes into Main.dc.html sits between /*L:id*/ markers (<!--L:id--> for the drawing), so running a script again
replaces it. Lessons are kept in the order of ORDER, whichever script runs first.

Step classes on the svg: rN = step N reached, cN = step N current (see the app's lessonsData()). Elements with class
kN show from step N on and fade in while it is current (the page's own CSS); labels made with labels() show only while
their own step is current, fading in after a delay.
"""
import json
import math
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
from narrowbody import gloss_line  # noqa: E402

P = os.path.join(_HERE, '..', '..', 'design', 'project', 'Main.dc.html')
ORDER = ['lift', 'forces', 'axes', 'flaps', 'instruments', 'tags', 'phases', 'gear', 'backup', 'nav', 'atc', 'signs', 'engines', 'prop', 'sonic', 'press', 'weather', 'heli', 'glider', 'seaplane', 'balloon', 'firstwings', 'crossings', 'jetage', 'energy', 'drone', 'autonomy', 'airtaxi', 'materials', 'assembly', 'testing', 'care']

N = '#0B2233'
SKY, SKY2, CLOUD, GROUND = '#EEF3F5', '#BFD3DF', '#FFFFFF', '#C3CACC'
SKIN, WING, SURF, NAC, FIN = '#F7F5EF', '#C9D3DA', '#AEBBC3', '#D5DCE0', '#1C3A4F'
RUST, ORANGE, YELLOW, GREEN, BLUE, RED, GREY = '#B8441A', '#D9601E', '#E2B13C', '#3F8A5E', '#3B78A8', '#C2412F', '#8E9CA5'
AIR = '#7FA3B6'


def sky(h=440, w=1000):
    return (f'<defs><linearGradient id="ansky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SKY2}"></stop>'
            f'<stop offset="1" stop-color="{SKY}"></stop></linearGradient></defs><rect x="0" y="0" width="{w}" height="{h}" fill="url(#ansky)"></rect>')


def cloud(x, y, s=1.0, cls=''):
    c = f' class="{cls}"' if cls else ''
    return (f'<g{c}><path d="M{x},{y} c{-6 * s:.1f},{-14 * s:.1f} {12 * s:.1f},{-22 * s:.1f} {22 * s:.1f},{-12 * s:.1f} c{6 * s:.1f},{-16 * s:.1f} {32 * s:.1f},{-16 * s:.1f} {36 * s:.1f},{-2 * s:.1f} '
            f'c{14 * s:.1f},{-6 * s:.1f} {26 * s:.1f},{6 * s:.1f} {20 * s:.1f},{14 * s:.1f} Z" fill="{CLOUD}" fill-opacity=".85"></path></g>')


def labels(pfx, L, cls=None, mx=None):
    """L: (x, y, anchor, step, delay, key). Text is {{an.l.<pfx>_<key>}}. cls: {key: 'extra classes'}. mx: {key: largest size on a phone}."""
    cls = cls or {}
    out = []
    for x, y, a, st, d, k in L:
        extra = (' ' + cls[k]) if k in cls else ''
        big = f' data-mx="{mx[k]}"' if mx and k in mx else ''
        out.append(f'<text x="{x}" y="{y}" text-anchor="{a}"{big} class="o{st}{extra}" style="--d: {d}s">{{{{an.l.{pfx}_{k}}}}}</text>')
    return ''.join(out)


def keep(pfx, x, y, a, step, key, cls=''):
    """A label that appears at its step and stays (class kN)."""
    return f'<text x="{x}" y="{y}" text-anchor="{a}" class="k{step}{(" " + cls) if cls else ""}">{{{{an.l.{pfx}_{key}}}}}</text>'


def step_css(sel, n):
    """Labels and other .oN elements: hidden, faded in while step N is current (shown at once with reduced motion)."""
    return (','.join(f'{sel} .o{k}' for k in range(1, n + 1)) + '{opacity:0}'
            + ''.join(f'{sel}.c{k} .o{k}{{opacity:1;animation:an-fade .9s ease-out var(--d,0s) both}}' for k in range(1, n + 1)))


def k_css(sel, a, b):
    """The page's own CSS covers .k1 to .k5; this adds the same rules for steps a to b of one lesson."""
    return ''.join(f'{sel} .k{k}{{opacity:0}}{sel}.r{k} .k{k}{{opacity:1}}{sel}.c{k} .k{k}{{animation:an-fade .9s ease-out both}}{sel}.c{k} text.k{k}{{fill:{RUST}}}'
                   f'{sel}.r{k} .rope.k{k}{{stroke-dashoffset:0}}{sel}.c{k} .rope.k{k}{{animation:an-draw 1.8s ease-out both;stroke:{ORANGE}}}' for k in range(a, b + 1))


def side_plane(fill=SKIN, s=1.0):
    """A small airliner from the side, nose right, centred on (0, 0), about 60 long."""
    return (f'<g transform="scale({s})"><path d="M-30,-4 L-36,-18 L-29,-18 L-20,-5 Z" fill="{FIN}"></path>'
            f'<path d="M-32,-3 C-28,-6 -20,-6 -12,-6 L22,-6 C28,-6 32,-3 33,0 C32,3 28,5 22,5 L-18,5 C-26,5 -30,2 -32,-1 Z" fill="{fill}" stroke="{N}" stroke-width="1.6"></path>'
            f'<path d="M-6,2 L10,2 L4,6 L-10,6 Z" fill="{WING}" stroke="{N}" stroke-width="1.2"></path></g>')


def airliner(on_wing=''):
    """A larger airliner from the side without its gear, nose right: x 190 to 764, y 104 to 326. on_wing is drawn before the engine."""
    return (f'<path d="M236,206 L196,104 H236 L312,198 Z" fill="{FIN}" stroke="{N}" stroke-width="2.4"></path>'
            f'<path d="M202,212 C240,196 290,192 340,192 H660 C710,192 752,216 764,240 C760,262 716,278 660,280 H380 C310,278 240,240 202,224 Z" fill="{SKIN}" stroke="{N}" stroke-width="3"></path>'
            f'<path d="M706,206 L738,222 L728,232 L698,224 Z" fill="{FIN}"></path>' + ''.join(f'<rect x="{x}" y="222" width="9" height="14" rx="4" fill="{FIN}"></rect>' for x in range(330, 680, 24))
            + f'<path d="M196,222 L262,220 L246,232 L190,232 Z" fill="{WING}" stroke="{N}" stroke-width="2"></path>'
            f'<path d="M520,268 L384,252 L350,258 L372,268 L470,282 Z" fill="{WING}" stroke="{N}" stroke-width="2.4"></path>' + on_wing
            + f'<rect x="470" y="280" width="98" height="46" rx="20" fill="{NAC}" stroke="{N}" stroke-width="2.6"></rect><path d="M556,284 Q570,303 556,322" stroke="{N}" stroke-width="3" fill="none"></path>')


def show_css(sel, cls, steps):
    """A group that is visible only in the given steps."""
    return f'{sel} .{cls}{{opacity:0;transition:opacity .7s}}' + ','.join(f'{sel}.c{k} .{cls}' for k in steps) + '{opacity:1}'


def top_plane(fill=SKIN, s=1.0):
    """A small airliner from above, nose up, centred on (0, 0), about 60 long."""
    return (f'<g transform="scale({s})"><path d="M-3,-6 L-30,8 L-30,12 L-3,6 Z M3,-6 L30,8 L30,12 L3,6 Z M-2,20 L-12,26 L-12,28 L-2,26 Z M2,20 L12,26 L12,28 L2,26 Z" fill="{WING}" stroke="{N}" stroke-width="1.2"></path>'
            f'<path d="M0,-30 C3,-30 4,-26 4,-22 L4,22 C4,26 2,29 0,30 C-2,29 -4,26 -4,22 L-4,-22 C-4,-26 -3,-30 0,-30 Z" fill="{fill}" stroke="{N}" stroke-width="1.6"></path></g>')


def arrow(x1, y1, x2, y2, cls='', color=N, w=2.2, head=8):
    """A straight arrow from (x1,y1) to (x2,y2)."""
    a = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - head * math.cos(a - 0.45), y2 - head * math.sin(a - 0.45)
    hx2, hy2 = x2 - head * math.cos(a + 0.45), y2 - head * math.sin(a + 0.45)
    c = f' class="{cls}"' if cls else ''
    return (f'<g{c}><path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round"></path>'
            f'<path d="M{hx1:.1f},{hy1:.1f} L{x2:.1f},{y2:.1f} L{hx2:.1f},{hy2:.1f}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"></path></g>')


def force(x1, y1, x2, y2, color, cls=''):
    """A thick force arrow with a solid head."""
    a = math.atan2(y2 - y1, x2 - x1)
    L = math.hypot(x2 - x1, y2 - y1)
    hx, hy = x2 - 20 * math.cos(a), y2 - 20 * math.sin(a)
    px, py = -math.sin(a), math.cos(a)
    c = f' class="{cls}"' if cls else ''
    return (f'<g{c}><path d="M{x1:.1f},{y1:.1f} L{hx:.1f},{hy:.1f}" stroke="{color}" stroke-width="9" stroke-linecap="round"></path>'
            f'<path d="M{hx + 13 * px:.1f},{hy + 13 * py:.1f} L{x2:.1f},{y2:.1f} L{hx - 13 * px:.1f},{hy - 13 * py:.1f} Z" fill="{color}"></path></g>') if L > 1 else ''


def naca(x0, y0, c, m=0.04, p=0.4, t=0.13, n=40):
    """A NACA 4-digit airfoil, nose at (x0, y0), chord c to the right: returns (x/c, upper (x, y), lower (x, y)) lists."""
    out = []
    for i in range(n + 1):
        b = i / n * math.pi
        x = (1 - math.cos(b)) / 2
        yt = 5 * t * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4)
        if x < p:
            yc, dy = m / p ** 2 * (2 * p * x - x * x), 2 * m / p ** 2 * (p - x)
        else:
            yc, dy = m / (1 - p) ** 2 * ((1 - 2 * p) + 2 * p * x - x * x), 2 * m / (1 - p) ** 2 * (p - x)
        th = math.atan(dy)
        out.append((x, (x0 + c * (x - yt * math.sin(th)), y0 - c * (yc + yt * math.cos(th))), (x0 + c * (x + yt * math.sin(th)), y0 - c * (yc - yt * math.cos(th)))))
    return out


def airfoil_path(af, a=0.0, b=1.0):
    """The closed outline of the part of an airfoil between chord fractions a and b."""
    up = [u for x, u, l in af if a - 1e-9 <= x <= b + 1e-9]
    lo = [l for x, u, l in af if a - 1e-9 <= x <= b + 1e-9]
    pts = list(reversed(up)) + lo[1:] if a == 0 else list(reversed(up)) + lo
    return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + ' Z'


def surface(af, x, side):
    """The point on the upper (side 1) or lower (side 2) surface nearest chord fraction x."""
    return min(af, key=lambda r: abs(r[0] - x))[side]


def wing_defs(y, h, pid):
    """Metal shading for a cut-through wing whose middle is at height y: use fill url(#<pid>)."""
    return (f'<defs><linearGradient id="{pid}" gradientUnits="userSpaceOnUse" x1="0" y1="{y - h}" x2="0" y2="{y + h}"><stop offset="0" stop-color="#F7F5EF"></stop>'
            f'<stop offset=".55" stop-color="#D5DCE0"></stop><stop offset="1" stop-color="#9FB0BA"></stop></linearGradient></defs>')


def wing_inside(af, spars, tank=True):
    """What the cut shows inside a wing: the spars, as I-beams, and the fuel tank between them."""
    o = []
    if tank:
        a, b = spars[0], spars[-1]
        up = [(u[0], u[1] + 9) for x, u, l in af if a <= x <= b]
        lo = [(l[0], l[1] - 9) for x, u, l in af if a <= x <= b]
        o.append('<path d="M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in up + list(reversed(lo))) + ' Z" fill="#E9A26B" fill-opacity=".38"></path>')
    for x in spars:
        (ux, uy), (lx, ly) = surface(af, x, 1), surface(af, x, 2)
        o.append(f'<path d="M{ux:.1f},{uy + 3:.1f} V{ly - 3:.1f} M{ux - 9:.1f},{uy + 4:.1f} H{ux + 9:.1f} M{ux - 9:.1f},{ly - 4:.1f} H{ux + 9:.1f}" stroke="#5B7182" stroke-width="3.4" fill="none"></path>')
    return ''.join(o)


def beads(d, cls):
    """Small dots of air that run along a streamline (see BEADS_CSS)."""
    return f'<path class="bead {cls}" d="{d}" stroke="#4E86A6" stroke-width="6.5" fill="none" stroke-linecap="round"></path>'


def beads_css(sel):
    return (f'{sel} .bead{{stroke-dasharray:0 64;animation:an-bead 1.5s linear infinite}}{sel} .bead.fast{{animation-duration:.75s}}'
            '@keyframes an-bead{to{stroke-dashoffset:-64}}')


def wrap_svg(inner, h=440):
    return (f'<svg class="{{{{an.cls}}}}" viewBox="0 0 1000 {h}" role="img" aria-label="{{{{an.title}}}}" style="display: block; width: 100%; height: auto">'
            + inner + '</svg>')


# ---- the time strip of the history lessons: under the drawing, y 440 to 510, the same in all of them
STRIP_H = 510
MILES = (1783, 1799, 1891, 1903, 1927, 1952, 2026)


def when(y):
    """Where a year stands on the strip. What came before 1780 stands on the dashed part at the left."""
    return 70 if y < 1780 else round(110 + (y - 1780) / (2026 - 1780) * 840, 1)


def strip(sel, steps):
    """The strip and its CSS. steps: (year, text) for each step; the text is a year, or {{an.l.key}}."""
    n = len(steps)
    o = [f'<g class="ts"><rect x="0" y="440" width="1000" height="70" fill="#FBF8F0"></rect><path d="M0,440 H1000" stroke="{N}" stroke-width="2.4"></path>'
         f'<path d="M34,476 H104" stroke="{GREY}" stroke-width="4" stroke-dasharray="3 9" stroke-linecap="round"></path><path d="M110,476 H950" stroke="#C9D3DA" stroke-width="6" stroke-linecap="round"></path>'
         f'<path class="ts-l" d="M110,476 H950" stroke="{ORANGE}" stroke-width="6" stroke-linecap="round" style="transform-origin:110px 0"></path>']
    o += [f'<path d="M{when(y)},470 V482" stroke="{N}" stroke-width="2"></path><text x="{when(y)}" y="501" text-anchor="middle" class="sm ts-t" data-mx="21">{y}</text>' for y in (1800, 1850, 1900, 1950, 2000)]
    o += [f'<circle cx="{when(y)}" cy="476" r="5" fill="#FFFFFF" stroke="{N}" stroke-width="2"></circle>' for y in MILES]
    o.append(f'<g class="ts-m"><circle cx="0" cy="476" r="11" fill="{ORANGE}" stroke="#FFFFFF" stroke-width="3"></circle></g></g>')
    o += [f'<text x="{when(y)}" y="462" text-anchor="{"end" if when(y) > 900 else "start" if when(y) < 90 else "middle"}" class="o{i + 1} ts-y" style="--d: .5s">{t}</text>' for i, (y, t) in enumerate(steps)]
    css = (f'{sel} .ts-m{{transition:transform 1.1s ease-in-out;transform:translateX({when(steps[0][0])}px)}}{sel} .ts-l{{transition:transform 1.1s ease-in-out;transform:scaleX(0)}}'
           + ''.join(f'{sel}.c{i + 1} .ts-m{{transform:translateX({when(y)}px)}}{sel}.c{i + 1} .ts-l{{transform:scaleX({max(.0001, (when(y) - 110) / 840):.4f})}}' for i, (y, t) in enumerate(steps))
           + f'{sel} .ts-y{{fill:{RUST};stroke:#FBF8F0}}{sel} .ts-t{{fill:#4A6273;stroke:#FBF8F0}}@media (prefers-reduced-motion:reduce){{{sel} .ts-m,{sel} .ts-l{{transition:none}}}}')
    assert n
    return ''.join(o), css


def _place(s, start, end, lid, block, mark):
    """Put block for lesson lid between start and end, before the next lesson of ORDER that is already there."""
    for nxt in ORDER[ORDER.index(lid) + 1:]:
        k = s.find(mark(nxt), start, end)
        if k >= 0:
            return s[:k] + block + s[k:]
    return s[:end] + block + s[end:]


def install(lid, svg, css, entry, labels_js, n, terms=(), deep='', quiz=''):
    """Write lesson `lid` into Main.dc.html: drawing, CSS, lessonsData() entry, labels, step count, glossary terms.

    deep: the Go deeper panel, a JS object literal (see the app's deepView()), added to the entry as `deep: {...}`.
    quiz: the Why and how questions, a JS array of [question, right, [wrong, wrong, wrong], why, step]."""
    s = open(P, encoding='utf-8').read()
    # drawing
    s = re.sub(r'<!--L:%s-->.*?<!--end L:%s-->\n' % (lid, lid), '', s, flags=re.S)
    a, e = s.index('<!--lessons-->'), s.index('<!--end lessons-->')
    s = _place(s, a, e, lid, f'<!--L:{lid}--><sc-if value="{{{{an.is.{lid}}}}}" hint-placeholder-val="{{{{ false }}}}">\n{svg}\n</sc-if><!--end L:{lid}-->\n', lambda x: f'<!--L:{x}-->')
    # CSS
    s = re.sub(r'/\*L:%s\*/.*?/\*end L:%s\*/' % (lid, lid), '', s, flags=re.S)
    i = s.index('<style id="sklearn">')
    j = s.index('</style>', i)
    s = s[:j] + f'/*L:{lid}*/' + css + f'/*end L:{lid}*/' + s[j:]
    # lessonsData entry and labels
    if not entry.strip().endswith(','):
        raise ValueError('entry must end with a comma')
    if deep:
        e = entry.strip()
        assert e.endswith('},'), 'entry must end with },'
        entry = e[:-2].rstrip() + ',\n    deep: ' + deep.strip() + ' },'
    if quiz:
        e = entry.strip()
        assert e.endswith('},'), 'entry must end with },'
        entry = e[:-2].rstrip() + ',\n    quiz: ' + quiz.strip() + ' },'
    for begin, stop, body in (('    /*lessons*/', '    /*end lessons*/', entry.strip()), ('    /*labels*/', '    /*end labels*/', labels_js.strip().rstrip(',') + ',')):
        a = s.index(begin)
        e = s.index(stop, a)
        seg = re.sub(r'    /\*L:%s\*/.*?/\*end L:%s\*/\n' % (lid, lid), '', s[a:e], flags=re.S)
        s = s[:a] + seg + s[e:]
        a = s.index(begin)
        e = s.index(stop, a)
        s = _place(s, a, e, lid, f'    /*L:{lid}*/{body}/*end L:{lid}*/\n', lambda x: f'    /*L:{x}*/')
    s = re.sub(r'(?m)^ {4}\n', '', s)
    # step count
    m = re.search(r'const LESSON_N = \{(.*?)\};', s)
    have = dict(re.findall(r'(\w+): (\d+)', m.group(1)))
    have[lid] = str(n)
    s = s[:m.start()] + 'const LESSON_N = { ' + ', '.join(f'{k}: {have[k]}' for k in ORDER if k in have) + ' };' + s[m.end():]
    # glossary terms the lesson brings
    s = re.sub(r'  /\*G:L%s\*/.*?/\*end G:L%s\*/\n' % (lid, lid), '', s, flags=re.S)
    if terms:
        used = set(re.findall(r'\{ id: "([^"]+)", cat:', s))
        for t in terms:
            assert t[0] not in used, 'glossary id already used: ' + t[0]
        i = s.index('  /*end gloss*/')
        s = s[:i] + f'  /*G:L{lid}*/\n' + '\n'.join(gloss_line(t) for t in terms) + f'\n  /*end G:L{lid}*/\n' + s[i:]
    open(P, 'w', encoding='utf-8').write(s)
    print(lid, 'lesson written,', n, 'steps')


def check_words(entry):
    """Every glossary id a lesson lists must exist."""
    s = open(P, encoding='utf-8').read()
    ids = set(re.findall(r'\{ id: "([^"]+)", cat:', s))
    words = json.loads(re.search(r"words: (\[[^\]]*\])", entry).group(1).replace("'", '"'))
    return [w for w in words if w not in ids]
