"""Ship structure: one cargo hold of a bulk carrier, cut along its length (SHIPS entry 'cargohold', group 'struct'),
and its glossary terms.

    python3 tools/drawings/cargo_hold.py

Writes the drawing (<sc-if value="{{is.cargohold}}">) after the engine room's drawing, the SHIPS entry after the
engine room's entry, the glossary terms at the end of GLOSS and the drawing's words in SVGT, all between markers,
so running it again replaces them. The 3D model (cargohold() in hull3d.js) uses the same units along the ship and
upwards (height = 310 - y); about 14 units are a metre.
"""
import json
import math
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'project', 'Main.dc.html')
N, STEEL = '#0B2233', '#4A5A66'
FONT = 'font-family="Archivo, sans-serif"'
WORDS = ['CARGO HOLD', 'seen from the centre line, looking to port', 'next hold', 'forward']
B = (305, 695)  # the two transverse bulkheads


def rect(x, y, w, h, fill, stroke=N, sw=1.4, rx=0, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}></rect>'


def poly(pts, fill, stroke=N, sw=1.4, extra=''):
    return f'<polygon points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}></polygon>'


def line(x1, y1, x2, y2, stroke=STEEL, sw=1, extra=''):
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{stroke}" stroke-width="{sw}"{extra}></path>'


def text(x, y, s, size=12, anchor='middle', fill=STEEL, weight='700', extra=''):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" {FONT} font-weight="{weight}" font-size="{size}"{extra}>{s}</text>'


def svg():
    o = ['<svg viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">',
         '<rect x="0" y="0" width="1000" height="340" fill="#DCE6EA"></rect>',
         # the far (port) side of the hold, in bands: hatch side girder, topside tank, side shell with frames, hopper tank
         rect(20, 60, 960, 18, '#B5BFC5', sw=0), rect(20, 78, 960, 47, '#C5CDD2', sw=0), rect(20, 125, 960, 85, '#DCE1E3', sw=0),
         rect(20, 210, 960, 75, '#C5CDD2', sw=0),
         line(20, 78, 980, 78, STEEL, 1.2), line(20, 125, 980, 125, STEEL, 1.4), line(20, 210, 980, 210, STEEL, 1.4),
         ''.join(line(x, 125, x, 210, '#8C979D', 3) + poly([(x - 6, 125), (x + 6, 125), (x, 137)], '#8C979D', sw=0) + poly([(x - 6, 210), (x + 6, 210), (x, 198)], '#8C979D', sw=0)
                 for x in range(30, 980, 20)),
         # double bottom with its floors and lightening holes, tank top, bottom shell
         rect(20, 287, 960, 19, '#B9C3C8', sw=0),
         ''.join(line(x, 287, x, 306, STEEL, 1.4) + f'<ellipse cx="{x + 14}" cy="296.5" rx="6" ry="4" fill="#9AA5AB"></ellipse>' for x in range(34, 980, 28)),
         rect(20, 283, 960, 4, '#5C6B75', sw=0), rect(20, 306, 960, 4, N, sw=0),
         # deck, cross decks and the hatch coamings of this hold and the next ones
         rect(20, 56, 960, 4, N, sw=0),
         ''.join(rect(x0, 38, x1 - x0, 18, '#7A8A94', sw=1.4) + rect(x0 - 3, 28, x1 - x0 + 6, 10, '#2F5D7C', sw=1.4) for x0, x1 in ((20, 235), (375, 625), (765, 980))),
         # the bulkheads: lower stool, corrugated bulkhead seen edge on, upper stool
         ''.join(poly([(b - 25, 283), (b + 25, 283), (b + 12, 229), (b - 12, 229)], '#A7B2B8') + rect(b - 10, 90, 20, 139, '#8C979D')
                 + line(b - 4, 92, b - 4, 227, N, 1) + line(b + 4, 92, b + 4, 227, N, 1) + poly([(b - 12, 90), (b + 12, 90), (b + 25, 60), (b - 25, 60)], '#A7B2B8') for b in B),
         # the cargo, heaped under the hatch
         poly([(390, 283), (470, 205), (530, 205), (610, 283)], '#D8B46A', stroke='#8C6A2A'),
         ''.join(f'<circle cx="{x}" cy="{y}" r="1.6" fill="#8C6A2A"></circle>' for x, y in ((450, 250), (480, 230), (520, 262), (560, 248), (500, 214), (430, 270), (585, 274), (540, 226))),
         # access hatch and ladder down the aft bulkhead, bilge well, ventilator, air pipe
         rect(316, 48, 24, 8, '#E07B2A'), line(319, 62, 319, 226, N, 2) + line(329, 62, 329, 226, N, 2) + ''.join(line(319, y, 329, y, N, 1.4) for y in range(68, 226, 10)),
         rect(340, 283, 20, 9, '#3A4650'),
         rect(287, 40, 6, 16, '#5C6B75') + rect(278, 34, 24, 7, '#F3F0E8', rx=3),
         rect(699, 34, 6, 22, '#5C6B75') + rect(694, 28, 16, 7, '#5C6B75', rx=2),
         # this hold stands out; the next holds are faded
         rect(20, 22, 285, 290, '#F3F0E8', sw=0, extra=' fill-opacity=".45"'), rect(695, 22, 285, 290, '#F3F0E8', sw=0, extra=' fill-opacity=".45"'),
         rect(20, 56, 960, 254, 'none', N, 3),
         # labels
         text(24, 18, 'CARGO HOLD', 14, anchor='start', extra=' letter-spacing="1"'),
         text(980, 18, 'seen from the centre line, looking to port', 11, anchor='end', weight='600'),
         text(160, 170, 'next hold', 12, weight='600'), text(840, 170, 'next hold', 12, weight='600'),
         text(950, 330, 'forward', 12, anchor='end'), '<path d="M956 326 L980 326 M974 320 L980 326 L974 332" stroke="#4A5A66" stroke-width="2" fill="none"></path>',
         '</svg>']
    return ''.join(o)


# (n, x, y, w, h, balloon, name, purpose)
PARTS = [
    (1, 372, 28, 256, 10, (440, 33), 'Hatch covers', 'Two steel lids, one for each half of the hatch. To open, they are lifted a little by jacks and rolled sideways on wheels onto the deck. Rubber seals and cleats make them watertight at sea.'),
    (2, 375, 38, 250, 18, (600, 47), 'Hatch coaming', 'The steel wall around the hatch, about 1.5 to 2 m high. It keeps waves off the hatch, carries the covers and their rails, and gives the hull back some of the strength lost by the big opening.'),
    (3, 625, 56, 140, 6, (740, 59), 'Cross deck', 'The strip of deck between two hatches. It ties the two sides of the ship together across the hold openings, and the upper stool of the bulkhead sits right under it.'),
    (4, 340, 62, 330, 63, (420, 100), 'Topside tank', 'The sloping tank under the deck at the side of the hold. It carries ballast water high up, and its sloping bottom stops grain from shifting and leaves no empty space under the deck.'),
    (5, 340, 125, 330, 85, (390, 168), 'Side frames', 'Upright stiffeners on the side shell, about 0.8 m apart, with brackets at both ends. They are the part of the hold most often hit by grabs and bulldozers, so they are checked at every survey.'),
    (6, 340, 210, 330, 73, (366, 252), 'Hopper tank', 'The sloping tank in the lower corner of the hold. The slope makes the cargo slide to the middle, under the hatch, where the grabs can reach it. It holds ballast water.'),
    (7, 360, 281, 320, 6, (650, 284), 'Tank top', 'The floor of the hold, which is also the top of the double bottom tanks. It is thick plate, because grabs and heavy ore drop onto it.'),
    (8, 20, 287, 960, 19, (770, 296), 'Double bottom', 'A second bottom about 1.8 m above the outer one, divided by floors and girders into ballast and fuel tanks. If the ship touches ground, the hold stays dry.'),
    (9, 685, 90, 20, 139, (695, 160), 'Corrugated bulkhead', 'The watertight wall between two holds, folded like a sheet of cardboard. The folds make it stiff without stiffeners, so the hold walls stay smooth and easy to clean.'),
    (10, 670, 229, 50, 54, (695, 262), 'Lower stool', 'A hollow, sloping box at the foot of the bulkhead. It makes the bulkhead shorter and stronger, and its slopes let the cargo run off instead of settling in the corner.'),
    (11, 670, 60, 50, 30, (695, 76), 'Upper stool', 'A hollow box at the top of the bulkhead, under the cross deck. Like the lower stool, it shortens the bulkhead and joins it firmly to the deck.'),
    (12, 390, 205, 220, 78, (500, 256), 'Bulk cargo', 'Loose cargo poured straight into the hold: iron ore, coal, grain, bauxite or fertiliser. Heavy ore fills only a low heap in the middle; light grain fills the hold to the top.'),
    (13, 316, 48, 24, 178, (324, 150), 'Access hatch and ladder', 'A small hatch on the cross deck and a ladder down to the tank top, so the crew can go into the hold to inspect it or clean it. Most have resting platforms on the way down.'),
    (14, 340, 283, 20, 9, (350, 290), 'Bilge well', 'A small sump in the aft corners of the tank top, under a grating. Water that drains out of the cargo runs here and is pumped out by the bilge system.'),
    (15, 278, 34, 24, 22, (290, 45), 'Hold ventilator', 'Lets air in and out of the hold. Coal gives off gas and grain gives off moisture, so the hold must breathe; the head can be closed in heavy weather.'),
    (16, 694, 28, 16, 28, (702, 41), 'Air pipe', 'Each tank below needs one, so air can escape while the tank is filled with ballast and come back while it is emptied. The head has a float that shuts it when a wave washes over the deck.'),
]

C = 'Hull and structure'
TERMS = [
    ('corrugated-bulkhead', 'Corrugated bulkhead', 'A bulkhead made of folded plate instead of flat plate with stiffeners. The folds give it its strength, and the smooth surface is easy to clean between cargoes.', ['cargohold', 'side', 9], ['corrugated bulkhead', 'corrugated']),
    ('stool', 'Bulkhead stool', 'A hollow box at the foot or the top of a corrugated bulkhead in a bulk carrier, sloped so that cargo does not lodge against it.', ['cargohold', 'side', 10], ['stool', 'stools', 'lower stool', 'upper stool']),
    ('tank-top', 'Tank top', 'The plating on top of the double bottom, which is the floor of the holds and engine room.', ['cargohold', 'side', 7], ['tank top']),
    ('coaming', 'Hatch coaming', 'The raised steel rim around a hatch. It keeps the sea off the hatch and carries the hatch cover.', ['cargohold', 'side', 2], ['coaming', 'hatch coaming']),
]


def entry():
    spots = ',\n'.join('  ' + json.dumps([n, 3, x, y, w, h, p, list(b)], ensure_ascii=False) for n, x, y, w, h, b, name, p in PARTS)
    return ("{ id: 'cargohold', group: 'struct', label: \"Cargo hold\", title: \"Cargo hold: one hold of a bulk carrier\", kicker: \"Ship structure\",\n"
            "  intro: \"One of the seven holds of a bulk carrier, cut along its length and seen from the centre line, looking to port, with the bow to the right. The sloping tanks, the stools and the smooth corrugated bulkheads all have one job: let the cargo pour in, sit still at sea and come out cleanly under the hatch.\",\n"
            "  facts: [[\"Ship\", \"Panamax bulk carrier\"], [\"Hold length\", \"About 28 m\"], [\"Hold volume\", \"About 12,000 m³\"], [\"Hatch covers\", \"Side-rolling, steel\"]],\n"
            "  list: " + json.dumps([x[6] for x in PARTS], ensure_ascii=False) + ",\n"
            "  spots: [\n" + spots + "\n  ] }")


def gloss_line(t):
    i, term, d, see, kw = t
    o = {'id': i, 'cat': C, 'term': term, 'def': d}
    js = '{ ' + ', '.join(f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in o.items())
    if see:
        js += ', see: ' + json.dumps(see)
    return '  ' + js + ', kw: ' + json.dumps(kw, ensure_ascii=False) + ' },'


def check():
    ok = True
    pts = [(n, b) for n, x, y, w, h, b, *_ in PARTS]
    for i, (a, p) in enumerate(pts):
        for b, q in pts[i + 1:]:
            dd = math.hypot(p[0] - q[0], p[1] - q[1])
            if dd < 30:
                print('balloons too close', a, b, round(dd)); ok = False
    for n, x, y, w, h, b, *_ in PARTS:
        if not (x <= b[0] <= x + w and y <= b[1] <= y + h):
            print('balloon outside its part', n); ok = False
    return ok


if __name__ == '__main__':
    check()
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n<!--H:cargohold-->.*?<!--end H:cargohold-->', '', s, flags=re.S)
    i = s.index('<!--end H:engineroom-->') + len('<!--end H:engineroom-->')
    s = s[:i] + '\n<!--H:cargohold--><sc-if value="{{is.cargohold}}" hint-placeholder-val="{{ false }}">\n' + svg() + '\n</sc-if><!--end H:cargohold-->' + s[i:]
    s = re.sub(r'\n/\*H:cargohold\*/.*?/\*end H:cargohold\*/', '', s, flags=re.S)
    i = s.index('/*end H:engineroom*/') + len('/*end H:engineroom*/')
    s = s[:i] + '\n/*H:cargohold*/,' + entry() + '/*end H:cargohold*/' + s[i:]
    s = re.sub(r'\n  /\*G:hold\*/.*?/\*end G:hold\*/', '', s, flags=re.S)
    a = s.index('const GLOSS = [')
    e = s.index('\n];', a)
    if not re.sub(r'/\*.*?\*/', '', s[a:e]).rstrip().endswith(','):
        s = s[:e] + ',' + s[e:]
        e += 1
    s = s[:e] + '\n  /*G:hold*/\n' + '\n'.join(gloss_line(t) for t in TERMS) + '\n  /*end G:hold*/' + s[e:]
    m = re.search(r"const SVGT = \[(.*?)\];", s)
    have = json.loads('[' + m.group(1).replace("'", '"') + ']')
    words = have + [w for w in WORDS if w not in have]
    s = s[:m.start()] + 'const SVGT = [' + ', '.join("'" + w + "'" for w in words) + '];' + s[m.end():]
    open(P, 'w', encoding='utf-8').write(s)
    print('cargo hold written:', len(PARTS), 'parts,', len(TERMS), 'glossary terms')
