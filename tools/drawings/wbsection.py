"""Aircraft structure: a slice through the fuselage of a wide-body airliner (SHIPS entry 'wbsection', group 'struct'),
and its glossary terms.

    python3 tools/drawings/wbsection.py

Writes the drawing (<sc-if value="{{is.wbsection}}">) before <!--end drawings-->, the SHIPS entry before /*end craft*/,
the glossary terms before /*end gloss*/ and the drawing's words in SVGT, all between markers, so running it again
replaces them. Like the ship's cargo hold, a structure page has one drawing and no other views.

Seen from behind, looking forward: the aircraft's left side is on the left. The fuselage is a circle about 6.2 m
across, centred at (500, 170) with a radius of 140 units, so about 45 units are a metre. The 3D model (wbsection()
in tools/models/model3d.js) uses the same units: drawing x and y across, and the length of the slice front to back.
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from narrowbody import f, path, poly, rect, circ, text, badge, gloss_line, N, GREY, DARK  # noqa: E402

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'project', 'Main.dc.html')
KEY = 'wbsection'
WORDS = ['FUSELAGE SECTION', 'from behind, looking forward', 'LEFT', 'RIGHT']
CX, CY = 500, 170
SKINC, FRAMEC, INSUL, AIR, PANEL, BIN, HOLD, ULD, GLASS = '#AEBBC3', '#C3CDD3', '#E9DCA9', '#F1F3F1', '#F5F3EE', '#E9ECEE', '#DCE1E4', '#C9D3DA', '#BFD3DF'
SEAT, SEATB, FLOOR, PIPE, WIRE, LAMP = '#3F6E8C', '#2C5068', '#8C979D', '#3A6E8F', '#3A4650', '#F2C14E'
BLOCKS = (388, 470, 552)  # three blocks of three seats, 20 units a seat; the aisles are 448-470 and 530-552


def pt(r, a):
    a = math.radians(a)
    return CX + r * math.cos(a), CY + r * math.sin(a)


def band(r0, r1, a0, a1, fill, stroke=N, sw=1, extra=''):
    """A ring between two radii from angle a0 to a1 (degrees, y down, so the angle turns clockwise)."""
    big = 1 if a1 - a0 > 180 else 0
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pt(r1, a0), pt(r1, a1), pt(r0, a1), pt(r0, a0)
    return path(f'M{f(x0)} {f(y0)} A{f(r1)} {f(r1)} 0 {big} 1 {f(x1)} {f(y1)} L{f(x2)} {f(y2)} A{f(r0)} {f(r0)} 0 {big} 0 {f(x3)} {f(y3)} Z', fill, stroke, sw, extra)


def mirror(pts):
    return [(1000 - x, y) for x, y in pts]


def chord(r, y):
    return math.sqrt(r * r - (y - CY) ** 2)


def svg():
    o = ['<svg viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">',
         rect(0, 0, 1000, 340, '#E3EAED', sw=0),
         # the shell: skin, frame, insulation blankets, the air inside
         circ(CX, CY, 140, SKINC, N, 2.2), circ(CX, CY, 136.5, FRAMEC, '#6C7A84', .8), circ(CX, CY, 128, 'none', '#6C7A84', 2),
         circ(CX, CY, 127, INSUL, '#B8A36A', .8), circ(CX, CY, 122, AIR, '#B8A36A', .8)]
    # the quilting of the blankets
    o.append(''.join(path(f'M{f(pt(122.5, a)[0])} {f(pt(122.5, a)[1])} L{f(pt(126.5, a)[0])} {f(pt(126.5, a)[1])}', 'none', '#C9B57A', .8) for a in range(4, 360, 8)))
    # stringers, cut across, on the inside of the skin
    for a in range(5, 360, 10):
        if 182 < a < 198 or 342 < a < 358:
            continue
        r = math.radians(a)
        c, s = math.cos(r), math.sin(r)
        q = [(CX + rr * c - t * s, CY + rr * s + t * c) for rr, t in ((132.5, -1.6), (136.5, -1.6), (136.5, 1.6), (132.5, 1.6))]
        o.append(poly(q, '#55636D', sw=0))
    # the cabin windows, left and right: panes in the skin, an opening in the sidewall
    for a0, a1 in ((184.1, 195.7), (344.3, 355.9)):
        o.append(band(122, 140.6, a0, a1, GLASS, N, 1.2))
        o.append(band(137.2, 138.4, a0 + .8, a1 - .8, '#7FA3B8', '#7FA3B8', .4) + band(131.4, 132.6, a0 + .8, a1 - .8, '#7FA3B8', '#7FA3B8', .4))
    # the lower lobe: the hold behind its liner
    yl = 214
    xl = chord(121, yl)
    o.append(path(f'M{f(CX - xl)} {yl} L{f(CX + xl)} {yl} A121 121 0 0 1 {f(CX - xl)} {yl} Z', HOLD, 'none', 0))
    o.append(path(f'M{f(CX + xl)} {yl} A121 121 0 0 1 {f(CX - xl)} {yl}', 'none', '#8E9CA5', 5) + path(f'M{f(CX + xl)} {yl} A121 121 0 0 1 {f(CX - xl)} {yl}', 'none', '#EFEBDF', 3))
    # sidewall panels with the window reveals
    for a0, a1, w0, w1 in ((165.4, 218, 184.6, 195.2), (322, 374.6, 344.8, 355.4)):
        o.append(band(116, 122, a0, a1, PANEL, '#8E9CA5', 1) + band(116.4, 121.6, w0, w1, '#D9E4EA', '#8E9CA5', .8))
    # crown: ceiling, air ducts, wiring
    o.append(path('M410 98 Q430 82 470 80 L530 80 Q570 82 590 98', 'none', N, 6) + path('M410 98 Q430 82 470 80 L530 80 Q570 82 590 98', 'none', PANEL, 4))
    for x in (472, 528):
        o.append(f'<ellipse cx="{x}" cy="64" rx="15" ry="9" fill="#C9D3DA" stroke="{N}" stroke-width="1.2"></ellipse>'
                 + f'<ellipse cx="{x}" cy="64" rx="10" ry="5" fill="none" stroke="#8E9CA5" stroke-width="1"></ellipse>')
    for x, y in ((500, 46), (444, 76), (556, 76)):
        o.append(circ(x, y, 5, WIRE, N, .8) + circ(x - 1.8, y - 1, 1, '#E07B2A', 'none', 0) + circ(x + 1.6, y + 1.2, 1, '#F3F0E8', 'none', 0) + circ(x + .4, y - 2, .9, '#3FA36B', 'none', 0))
    # overhead bins at the sides and in the middle, passenger service units under them
    sb = [(410, 98), (452, 98), (452, 122), (446, 128), (392, 128)]
    for pts in (sb, mirror(sb)):
        o.append(poly(pts, BIN, N, 1.2))
    o.append(path('M440 100 L440 120 M560 100 L560 120', 'none', '#8E9CA5', 1) + rect(446, 108, 3, 8, '#8E9CA5', sw=0, rx=1) + rect(551, 108, 3, 8, '#8E9CA5', sw=0, rx=1))
    o.append(rect(470, 84, 60, 36, BIN, N, 1.2, rx=4) + path('M500 86 L500 118', 'none', '#8E9CA5', 1) + rect(484, 113, 8, 3, '#8E9CA5', sw=0, rx=1) + rect(508, 113, 8, 3, '#8E9CA5', sw=0, rx=1))
    for x0 in (398, 554):
        o.append(rect(x0, 128, 48, 5, '#DDE3E6', N, .8) + ''.join(circ(x0 + d, 130.5, 1.4, LAMP, 'none', 0) for d in (10, 22, 34)))
    # cabin floor, floor beam, stanchions, seat tracks, path lighting, seats
    o.append(rect(382, 204, 236, 10, '#AEBBC3', N, 1) + path('M384 205.5 L616 205.5 M384 212.5 L616 212.5', 'none', '#6C7A84', 1)
             + ''.join(f'<ellipse cx="{x}" cy="209" rx="9" ry="2" fill="{HOLD}" stroke="#6C7A84" stroke-width=".6"></ellipse>' for x in range(420, 600, 32)))
    o.append(rect(382, 200, 236, 4, FLOOR, N, 1))
    o.append(rect(402, 214, 4, 36, '#8E9CA5', N, .8) + rect(594, 214, 4, 36, '#8E9CA5', N, .8))
    for b in BLOCKS:
        for x in (b + 10, b + 50):
            o.append(path(f'M{x} 185 L{x} 197', 'none', DARK, 2.2) + rect(x - 3, 197, 6, 3, DARK, sw=0))
        for i in range(3):
            x0 = b + 20 * i
            o.append(rect(x0 + 2, 144, 16, 38, SEAT, N, 1, rx=4) + rect(x0 + 3, 145, 14, 9, '#DDE3E6', 'none', 0, rx=3) + rect(x0 + 1, 180, 18, 5, SEATB, N, .8, rx=1.5))
        o.append(''.join(rect(b + 20 * i - 1.2, 170, 2.4, 9, '#55636D', sw=0, rx=1) for i in range(4)))
    for x in (448, 467, 530, 549):
        o.append(rect(x, 197, 3, 3, LAMP, '#B8441A', .5))
    o.append(rect(451, 198.5, 16, 1.5, '#6C7A84', sw=0) + rect(533, 198.5, 16, 1.5, '#6C7A84', sw=0))
    # hydraulic lines in the cheeks
    for pts in (((392, 224), (399, 222), (395, 230)), ((608, 224), (601, 222), (605, 230))):
        o.append(''.join(circ(x, y, 3, PIPE, N, .8) for x, y in pts))
    # containers, cargo floor with rollers, bilge
    lc = [(498, 272), (442, 272), (424, 246), (424, 218), (498, 218)]
    for pts in (lc, mirror(lc)):
        o.append(poly(pts, ULD, N, 1.4))
    o.append(path('M444 220 L444 270 M462 220 L462 270 M480 220 L480 270 M556 220 L556 270 M538 220 L538 270 M520 220 L520 270', 'none', '#8E9CA5', 1))
    xc = chord(121, 278)
    o.append(path(f'M{f(CX - xc)} 278 L{f(CX + xc)} 278 A121 121 0 0 1 {f(CX - xc)} 278 Z', '#B9C3C8', '#8E9CA5', 1))
    o.append(path('M500 288 L500 309', 'none', '#7FA3B8', 1.6, ' stroke-dasharray="2 2"') + circ(500, 289.5, 2, '#7FA3B8', 'none', 0))
    o.append(rect(CX - chord(121, 272), 272, 2 * chord(121, 272), 6, FLOOR, N, 1) + ''.join(circ(x, 275, 1.8, '#55636D', 'none', 0) for x in range(446, 560, 9)))
    # labels
    o.append(text(250, 174, 'LEFT', 12, 'middle', GREY, '700', ' letter-spacing="1.5"') + text(750, 174, 'RIGHT', 12, 'middle', GREY, '700', ' letter-spacing="1.5"'))
    o.append(badge('FUSELAGE SECTION', 'from behind, looking forward', 'rear'))
    o.append('</svg>')
    return ''.join(o)


# (n, name, purpose, (x, y, w, h), balloon, leader end or None)
L, R = 318, 682
ROWS = [26 + 31 * i for i in range(10)]
PARTS = [
    (1, 'Skin', 'The thin outer shell of the fuselage: only about 2 mm of aluminium, or a few millimetres of carbon composite on the newest wide-bodies. In flight the cabin pressure pushes it outwards like the skin of a balloon, so it is pulled tight in every direction.',
     (362, 96, 18, 30), (L, ROWS[1]), (374, 111)),
    (2, 'Frame', 'The rings that give the fuselage its round shape, one about every half metre along its length. Each is a curved beam about 15 cm deep on the inside of the skin, and the floor beams are fixed to them.',
     (366, 121, 16, 17), (L, ROWS[2]), (374.5, 129)),
    (3, 'Stringers', 'Thin stiffeners that run the length of the fuselage, about 20 cm apart, fixed to the inside of the skin. They pass through small cut-outs in the frames and stop the skin from buckling when the fuselage bends.',
     (392, 62, 24, 24), (L, ROWS[0]), (404.5, 74.5)),
    (4, 'Cabin window', 'Two panes of acrylic and a thin inner pane against scratches, set in a strong ring that makes up for the hole in the skin. The outer pane carries the pressure; a tiny hole in the middle one stops them from misting up. The corners are round, so no crack can start there.',
     (359, 133, 22, 27), (L, ROWS[3]), (369, 147)),
    (5, 'Insulation blankets', 'Soft blankets of glass fibre wrapped in foil, packed all around the inside of the shell. Outside it can be −55 °C; they keep the cabin warm and quiet and stop moisture from freezing on the cold skin.',
     (370, 166, 10, 26), (L, ROWS[4]), (375.8, 178.7)),
    (6, 'Sidewall panel', 'The light, curved plastic panel beside the seats, with the window opening in it. Behind it run the insulation, air ducts and wires. It carries no load, so it comes off in minutes for an inspection.',
     (380, 170, 9, 28), (L, ROWS[5]), (382.8, 190.7)),
    (7, 'Overhead bins', 'Lockers for hand luggage above the side seats. They hang on strong brackets from the frames, because a full bin can weigh as much as a passenger and must stay shut in turbulence.',
     (548, 98, 60, 30), (R, ROWS[3]), (580, 112)),
    (8, 'Centre overhead bins', 'On a wide-body there is room for a third row of bins in the middle, above the centre seats. Their doors swing down, so they are easy to reach from both aisles.',
     (470, 84, 60, 36), (500, 102), None),
    (9, 'Ceiling panels', 'Curved panels between the bins that close off the top of the fuselage. Light strips along their edges light the cabin and can change colour, to help passengers sleep and wake on long flights.',
     (550, 78, 36, 12), (R, ROWS[2]), (566, 84)),
    (10, 'Air ducts', 'Large pipes above the ceiling that carry the conditioned air from the packs along the cabin. It flows down from outlets above the windows and leaves near the floor, so it crosses the cabin instead of running along it, and all the air is changed every two to three minutes.',
     (513, 55, 30, 18), (R, ROWS[0]), (528, 64)),
    (11, 'Wiring bundles', 'Bundles of electric wires and data cables, run above the ceiling and along the sides, away from water. A wide-body has well over a hundred kilometres of wire. Important systems are routed along different paths, so one fire or leak cannot cut all of them.',
     (549, 69, 14, 14), (R, ROWS[1]), (556, 76)),
    (12, 'Passenger service units', 'The panel above each row, under the bins, with the reading lights, the air nozzles, the call button and the seat-belt signs. Behind it hang the oxygen masks, which drop out if the cabin loses pressure.',
     (554, 127, 48, 7), (R, ROWS[4]), (585, 131)),
    (13, 'Passenger seats', 'Nine seats in a row in economy, three on each side and three in the middle, sometimes ten. Each seat must hold its passenger in a crash at 16 times their weight, and its legs lock into the seat tracks.',
     (388, 144, 224, 53), (500, 162), None),
    (14, 'Aisles', 'Two aisles, so no passenger is more than two seats from one. They are what makes this a wide-body: the trolleys get through quicker, and in an emergency everyone reaches an exit sooner.',
     (448, 140, 22, 57), (459, 172), None),
    (15, 'Cabin floor', 'Light honeycomb panels between two thin skins, laid over the floor beams and covered with carpet. They carry the people and the seats but add very little weight.',
     (382, 199, 236, 6), (R, ROWS[6]), (612, 202)),
    (16, 'Seat tracks', 'Rails along the floor with holes every inch (2.5 cm), into which the seat legs lock. The airline can move the seats closer together or further apart, or change the whole cabin, without drilling a hole.',
     (596, 195, 12, 6), (R, ROWS[5]), (602, 198)),
    (17, 'Floor beams', 'Beams across the fuselage, one at each frame, that carry the cabin floor. They also tie the two sides of the fuselage together, and they are the ceiling of the hold below.',
     (382, 205, 236, 9), (R, ROWS[7]), (612, 209.5)),
    (18, 'Stanchions', 'Posts under the outer ends of the floor beams that carry part of the floor down to the lower frames, so the floor beams can be lighter.',
     (401, 214, 6, 36), (L, ROWS[8]), (404, 238)),
    (19, 'Hydraulic lines', 'Steel and titanium pipes that carry hydraulic fluid at high pressure to the flight controls, the landing gear and the brakes. The separate systems run along different parts of the fuselage, so a single leak cannot take them all out.',
     (388, 218, 15, 16), (L, ROWS[7]), (395, 227)),
    (20, 'Cargo hold liner', 'Tough panels of glass-fibre laminate that line the hold. They protect the structure from the containers and keep a fire shut in the hold, where the fire bottles can put it out.',
     (416, 256, 18, 18), (L, ROWS[9]), (425.5, 265.3)),
    (21, 'Cargo containers (ULD)', 'Standard containers shaped to fit the curve of the lower deck, two side by side. Bags, mail and freight are packed into them in the terminal, so the hold is loaded in minutes instead of one bag at a time.',
     (424, 218, 152, 54), (462, 250), None),
    (22, 'Cargo floor', 'The floor of the hold, fitted with rollers and ball mats, so one person can push a container weighing more than a tonne. Locks in the floor hold the containers so they cannot slide in flight.',
     (437, 272, 126, 6), (R, ROWS[8]), (556, 275)),
    (23, 'Bilge', 'The lowest part of the fuselage, under the cargo floor. Water that condenses on the cold skin runs down here and drains out through small valves in the belly, so it cannot collect and cause corrosion.',
     (468, 279, 64, 12), (R, ROWS[9]), (520, 284)),
    (24, 'Floor path lighting', 'Strips of small lights along the edges of the aisles. If smoke fills the cabin, passengers can still follow them to an exit, even crawling low on the floor.',
     (441, 194, 13, 8), (L, ROWS[6]), (448.5, 198.5)),
]

TERMS = [
    ('lower-deck', 'Airframe', 'Lower deck', 'The space under the cabin floor of an airliner, where the cargo holds are. On a wide-body it is high enough for standard containers.', [KEY, 'side', 21], ['lower deck']),
    ('honeycomb', 'Airframe', 'Honeycomb panel', 'A light, stiff panel with a core of tiny six-sided cells, like a honeycomb, between two thin skins. The floors, bins and walls of a cabin are made of it.', [KEY, 'side', 15], ['honeycomb']),
]


def entry():
    spots = [[n, 3, x, y, w, h, p, list(b)] + ([list(to)] if to else []) for n, name, p, (x, y, w, h), b, to in PARTS]
    spots.sort(key=lambda z: -z[4] * z[5])
    facts = [['Fuselage width', 'about 6 m'], ['Cabin width', 'about 5.6 to 5.9 m'], ['Seats in a row', '9 or 10 in economy'],
             ['Frame spacing', 'about 50 to 60 cm'], ['Lower deck', 'two containers side by side'], ['Skin', 'aluminium or carbon composite']]
    js = lambda v: json.dumps(v, ensure_ascii=False)
    return (f"{{ id: '{KEY}', group: 'struct', label: {js('Fuselage section')}, title: {js('Fuselage section: a slice through a wide-body')}, kicker: {js('Aircraft structure')},\n"
            f"  intro: {js('A slice through the middle of a wide-body airliner, seen from behind, looking forward. Above the floor is the cabin, with nine seats in a row and two aisles; below it is the hold, with two rows of containers. All around runs the thin, round shell that holds the cabin pressure, stiffened by frames and stringers.')},\n"
            f"  facts: {js(facts)},\n"
            f"  list: {js([x[1] for x in PARTS])},\n"
            "  spots: [\n" + ',\n'.join('  ' + js(z) for z in spots) + '] },')


def check(parts, terms, key):
    bad = 0
    for i, a in enumerate(parts):
        for b in parts[i + 1:]:
            d = math.hypot(a[4][0] - b[4][0], a[4][1] - b[4][1])
            if d < 30:
                print('balloons too close', a[0], b[0], round(d)); bad += 1
        n, _, _, (x, y, w, h), bb, to = a
        if not to and not (x <= bb[0] <= x + w and y <= bb[1] <= y + h):
            print('balloon outside its part', n); bad += 1
        if to and not (x - 2 <= to[0] <= x + w + 2 and y - 2 <= to[1] <= y + h + 2):
            print('leader does not end on its part', n); bad += 1
        if not (13 <= bb[0] <= 987 and 13 <= bb[1] <= 327):
            print('balloon off the drawing', n); bad += 1
    ns = [p[0] for p in parts]
    if ns != list(range(1, len(parts) + 1)):
        print('part numbers not 1..n'); bad += 1
    for t in terms:
        if t[4] and t[4][2] not in ns:
            print('glossary term points at no part', t[0]); bad += 1
    return bad


def install(key, drawing, entry_js, terms, words):
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'<!--H:' + key + r'-->.*?<!--end H:' + key + r'-->\n', '', s, flags=re.S)
    i = s.index('<!--end drawings-->')
    s = s[:i] + f'<!--H:{key}--><sc-if value="{{{{is.{key}}}}}" hint-placeholder-val="{{{{ false }}}}">\n{drawing}\n</sc-if>\n<!--end H:{key}-->\n' + s[i:]
    s = re.sub(r'/\*H:' + key + r'\*/.*?/\*end H:' + key + r'\*/\n', '', s, flags=re.S)
    i = s.index('/*end craft*/')
    s = s[:i] + f'/*H:{key}*/' + entry_js + f'/*end H:{key}*/\n' + s[i:]
    s = re.sub(r'  /\*G:' + key + r'\*/.*?/\*end G:' + key + r'\*/\n', '', s, flags=re.S)
    if terms:
        i = s.index('  /*end gloss*/')
        s = s[:i] + f'  /*G:{key}*/\n' + '\n'.join(gloss_line(t) for t in terms) + f'\n  /*end G:{key}*/\n' + s[i:]
    m = re.search(r"const SVGT = \[(.*?)\];", s)
    have = json.loads('[' + m.group(1).replace("'", '"') + ']')
    allw = have + [w for w in words if w not in have]
    s = s[:m.start()] + 'const SVGT = [' + ', '.join("'" + w + "'" for w in allw) + '];' + s[m.end():]
    open(P, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    bad = check(PARTS, TERMS, KEY)
    install(KEY, svg(), entry(), TERMS, WORDS)
    print(f'{KEY} written: {len(PARTS)} parts, {len(TERMS)} glossary terms' + (f'; {bad} problems' if bad else ''))
