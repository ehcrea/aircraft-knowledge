"""Ship structure: plan of a cargo ship's engine room (SHIPS entry 'engineroom', group 'struct'), and the glossary
terms of Engine room.

    python3 tools/drawings/engine_room.py

Writes the drawing (<sc-if value="{{is.engineroom}}">) after the bridge plan's drawing, the SHIPS entry after the
bridge plan's entry, the glossary terms at the end of GLOSS and the drawing's words in SVGT, all between markers,
so running it again replaces them. The 3D model (engineroom() in hull3d.js) uses the same plan units.
"""
import json
import math
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'project', 'Main.dc.html')
N, STEEL, MACH, DARK = '#0B2233', '#4A5A66', '#5C6B75', '#3A4650'
FLOOR, TANK, PUMP, GEN = '#E4E0D6', '#C9D9E2', '#4A7A8C', '#6C7A84'
FONT = 'font-family="Archivo, sans-serif"'
WORDS = ['ENGINE ROOM PLAN', 'forward', 'dashed: overhead or below the floor']


def hull_y(x, side):
    """Hull side in the plan at x: port (side -1) is up, starboard (+1) down; the stern narrows to the left."""
    if x >= 320:
        return 170 + side * 140
    # quadratic from (20, 75) through the control point (150, 135) to (320, 140), in distance from the centreline
    lo, hi = 0.0, 1.0
    for _ in range(40):
        t = (lo + hi) / 2
        if (1 - t) ** 2 * 20 + 2 * (1 - t) * t * 150 + t * t * 320 < x:
            lo = t
        else:
            hi = t
    t = lo
    return 170 + side * ((1 - t) ** 2 * 75 + 2 * (1 - t) * t * 135 + t * t * 140)


XS = [20, 40, 60, 80, 100, 130, 160, 200, 240, 280, 320, 960]


def rect(x, y, w, h, fill, stroke=N, sw=1.4, rx=2, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}></rect>'


def circ(cx, cy, r, fill, stroke=N, sw=1.2, extra=''):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}></circle>'


def text(x, y, s, size=12, anchor='middle', fill=STEEL, weight='700', extra=''):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" {FONT} font-weight="{weight}" font-size="{size}"{extra}>{s}</text>'


def svg():
    top = [(x, hull_y(x, -1)) for x in XS]
    bot = [(x, hull_y(x, 1)) for x in XS][::-1]
    outline = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in top + bot) + ' Z'
    DASH = ' stroke-dasharray="6 4"'
    o = ['<svg viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">',
         '<rect x="0" y="0" width="1000" height="340" fill="#DCE6EA"></rect>',
         f'<path d="{outline}" fill="{FLOOR}" stroke="{N}" stroke-width="5" stroke-linejoin="round"></path>',
         # floor plates
         ''.join(f'<path d="M{x} {hull_y(x, -1) + 3:.0f} L{x} {hull_y(x, 1) - 3:.0f}" stroke="#CFC8B6" stroke-width="1"></path>' for x in range(160, 960, 40)),
         # steering gear room aft, behind its bulkhead
         f'<path d="M130 {hull_y(130, -1):.1f} L130 {hull_y(130, 1):.1f}" stroke="{N}" stroke-width="3"></path>',
         f'<path d="M960 30 L960 310" stroke="{N}" stroke-width="4"></path>',
         # stern tube (below the steering flat) and the shaft line
         rect(60, 160, 100, 20, '#8C979D', extra=DASH), rect(160, 164, 222, 12, '#8C979D', rx=4),
         rect(210, 156, 18, 28, MACH), rect(300, 156, 18, 28, MACH),
         rect(382, 150, 36, 40, DARK),
         # steering gear: rudder stock, rams and the pump unit
         circ(62, 170, 12, '#7A2E1F') + rect(46, 138, 32, 14, MACH) + rect(46, 188, 32, 14, MACH) + rect(92, 140, 30, 26, PUMP),
         # main engine with its six cylinders, exhaust receiver and turbocharger
         rect(420, 130, 280, 80, MACH, sw=2, rx=4),
         ''.join(circ(452 + 44 * i, 170, 15, '#8C979D') + circ(452 + 44 * i, 170, 6, DARK, sw=0) for i in range(6)),
         rect(440, 118, 240, 12, '#B4C8D3', rx=6),
         rect(560, 94, 60, 30, '#E07B2A', rx=12), circ(590, 100, 9, DARK, sw=1),
         # overhead crane rails (dashed)
         f'<path d="M400 115 L720 115 M400 225 L720 225" stroke="{STEEL}" stroke-width="3"{DASH}></path><path d="M640 115 L640 225" stroke="{STEEL}" stroke-width="5" stroke-opacity=".5"{DASH}></path>',
         # port side, aft to forward: workshop, boiler, purifiers, fuel tanks, engine control room
         rect(140, 62, 80, 46, '#D8CFB8') + rect(148, 70, 40, 14, DARK) + rect(194, 70, 18, 30, MACH),
         circ(265, 80, 28, '#B8432C', sw=1.6) + circ(265, 80, 10, DARK, sw=0),
         ''.join(rect(x, 48, 24, 34, PUMP) + circ(x + 12, 58, 7, '#B4C8D3') for x in (330, 362, 394)),
         rect(440, 34, 120, 44, TANK) + rect(566, 34, 134, 44, TANK),
         rect(720, 36, 220, 84, '#F3F0E8', sw=2.4, rx=0) + f'<path d="M720 120 L940 120" stroke="#9CC3D5" stroke-width="5"></path>'
         + rect(780, 62, 60, 36, DARK) + rect(786, 66, 22, 12, '#16324A') + rect(812, 66, 22, 12, '#16324A') + rect(920, 46, 16, 66, GEN),
         # starboard side: bilge pumps, air, sea water pumps, coolers, oily water separator, fresh water generator, generators
         ''.join(circ(x, 262, 11, PUMP) for x in (176, 204)),
         circ(250, 270, 15, '#B4C8D3') + circ(284, 272, 15, '#B4C8D3') + rect(308, 256, 28, 34, MACH),
         ''.join(circ(x, 276, 13, PUMP) + circ(x, 276, 5, DARK, sw=0) for x in (362, 395, 428)),
         ''.join(rect(x, 250, 40, 44, '#9FB7C4') + ''.join(f'<path d="M{x + 6 + 5 * k} 254 L{x + 6 + 5 * k} 290" stroke="{STEEL}" stroke-width="1"></path>' for k in range(6)) for x in (462, 514)),
         rect(580, 258, 56, 36, '#C2B59B') + circ(598, 276, 8, PUMP),
         rect(652, 254, 46, 40, '#B4C8D3', rx=10),
         ''.join(rect(a, 236, 42, 48, GEN, rx=4) + rect(a + 42, 240, 16, 40, '#33505F') for a in (714, 784, 854)),
         rect(380, 300, 60, 8, '#7A2E1F', extra=DASH),
         # labels
         text(24, 22, 'ENGINE ROOM PLAN', 14, anchor='start', extra=' letter-spacing="1"'),
         text(500, 20, 'PORT', 12), text(500, 332, 'STARBOARD', 12),
         text(950, 330, 'forward', 12, anchor='end'), '<path d="M956 326 L980 326 M974 320 L980 326 L974 332" stroke="#4A5A66" stroke-width="2" fill="none"></path>',
         text(24, 332, 'dashed: overhead or below the floor', 11, anchor='start', weight='600'),
         '</svg>']
    return ''.join(o)


# (n, x, y, w, h, balloon, name, purpose)
PARTS = [
    (1, 420, 130, 280, 80, (530, 196), 'Main engine', 'A slow-speed two-stroke diesel, as tall as a three-storey house, turning the propeller directly at about 80 to 120 revolutions a minute. Each of its six cylinders is wider than a person. It burns heavy fuel oil or, on newer ships, gas or methanol.'),
    (2, 560, 94, 60, 30, (604, 109), 'Turbocharger', 'A turbine spun by the exhaust gas drives a compressor that pushes extra air into the cylinders. More air lets the engine burn more fuel, so it gives far more power for its size.'),
    (3, 382, 150, 36, 40, (400, 170), 'Thrust block', 'The propeller pushes the ship by pushing against the shaft. The thrust block, at the aft end of the engine, takes that push and passes it into the hull, so the engine itself is not shoved forward.'),
    (4, 160, 156, 222, 28, (264, 170), 'Shaft line', 'The steel shaft from the engine to the propeller, carried on bearings along the way. It turns at the same speed as the engine, because a slow two-stroke needs no gearbox.'),
    (5, 60, 160, 100, 20, (130, 170), 'Stern tube', 'Where the shaft leaves the hull. Bearings inside it carry the propeller\'s weight, and seals at both ends keep sea water out and the oil in.'),
    (6, 40, 136, 84, 68, (84, 152), 'Steering gear', 'Hydraulic rams or a rotary vane unit that turn the rudder stock, in a room of its own above the rudder. Orders come from the bridge by wire; there are two pumps, and the crew can also steer by hand from here.'),
    (7, 714, 236, 214, 48, (813, 260), 'Generators', 'Three or four diesel engines, each driving an alternator, make the ship\'s electricity: for pumps, fans, cranes, lights and the galley. Usually two run at sea and one is ready to start.'),
    (8, 720, 36, 220, 84, (760, 100), 'Engine control room', 'A quiet, air-conditioned room with a view of the engine room. From the console the engineers watch the main engine and all the systems, and start and stop pumps and generators.'),
    (9, 920, 46, 16, 66, (928, 80), 'Main switchboard', 'Where the electricity from the generators is gathered and shared out to the whole ship. It holds the breakers and the controls that let the generators run together.'),
    (10, 237, 52, 56, 56, (265, 80), 'Auxiliary boiler', 'Makes steam to heat the heavy fuel oil, which is as thick as tar when cold, and to heat the tanks and the accommodation. At sea the heat from the engine exhaust does most of this work.'),
    (11, 330, 48, 88, 34, (374, 66), 'Fuel oil purifiers', 'Centrifuges that spin the fuel very fast, so water and dirt are flung out of it before it reaches the engine. The lubricating oil is cleaned the same way.'),
    (12, 440, 34, 260, 44, (630, 56), 'Settling and service tanks', 'Fuel is pumped up from the bunker tanks into the settling tank, where water and sludge sink to the bottom. After the purifiers it goes into the service tank, which feeds the engines.'),
    (13, 235, 255, 101, 35, (264, 270), 'Starting air', 'Compressors fill the air receivers to about 30 bar. The main engine and the generators are started with this compressed air, so the receivers must always be full.'),
    (14, 349, 263, 92, 26, (395, 276), 'Sea water pumps', 'Pump sea water in through the sea chests to cool the engines\' fresh water in the central coolers, and send it back overboard. There is always a spare pump.'),
    (15, 462, 250, 92, 44, (508, 272), 'Central coolers', 'Plate heat exchangers where sea water cools the engines\' fresh water. Only clean fresh water runs through the engines, so the sea water cannot rust or clog them.'),
    (16, 580, 258, 56, 36, (614, 276), 'Oily water separator', 'Cleans the oily water that collects in the bilges. Only water with less than 15 parts of oil in a million may go overboard; the oil is kept on board and landed in port.'),
    (17, 652, 254, 46, 40, (675, 274), 'Fresh water generator', 'Turns sea water into fresh water by boiling it at low pressure with waste heat from the main engine. It makes enough for washing, cooking and the boilers.'),
    (18, 380, 300, 60, 8, (410, 304), 'Sea chest', 'A box built into the bottom of the hull, behind a grating, where sea water is drawn in for cooling and fire fighting. There is one on each side, a high one and a low one, so the pumps never suck air.'),
    (19, 140, 62, 80, 46, (176, 96), 'Workshop', 'A small workshop with a lathe, drill and welding gear, so the engineers can repair or make parts at sea, far from any shipyard.'),
    (20, 400, 112, 320, 116, (440, 120), 'Engine room crane', 'An overhead travelling crane on rails under the deck above the main engine. It lifts cylinder covers, pistons and other heavy parts during overhauls.'),
    (21, 165, 251, 50, 22, (190, 262), 'Bilge pumps', 'Pump out the water that collects in the bilges, the lowest part of the engine room. They are also part of the ship\'s emergency system if the engine room starts to flood.'),
]

C = 'Engine room'
TERMS = [
    ('two-stroke', 'Two-stroke diesel', 'An engine whose pistons make a power stroke on every turn of the crankshaft. Big slow ones drive the propeller directly and are the most efficient engines in the world, turning half the energy of the fuel into work.', ['engineroom', 'side', 1], ['two-stroke', 'two-stroke diesel', 'main engine']),
    ('turbocharger', 'Turbocharger', 'A turbine driven by the exhaust gas, with a compressor on the same shaft that blows extra air into the engine. It uses energy that would otherwise go up the funnel.', ['engineroom', 'side', 2], ['turbocharger', 'turbochargers']),
    ('purifier', 'Purifier', 'A centrifuge that cleans fuel or lubricating oil by spinning it very fast, so water and dirt, which are heavier, are flung out.', ['engineroom', 'side', 11], ['purifier', 'purifiers', 'separator']),
    ('sea-chest', 'Sea chest', 'A recess in the bottom of the hull, covered by a grating, from which sea water is taken in for cooling and fire fighting.', ['engineroom', 'side', 18], ['sea chest', 'sea chests']),
    ('ums', 'Unmanned machinery space', 'An engine room that may be left without people at night, because alarms reach the bridge and the cabin of the engineer on duty. Ships built this way carry the class notation UMS.', None, ['unmanned', 'UMS']),
]


def entry():
    spots = ',\n'.join('  ' + json.dumps([n, 3, x, y, w, h, p, list(b)], ensure_ascii=False) for n, x, y, w, h, b, name, p in PARTS)
    return ("{ id: 'engineroom', group: 'struct', label: \"Engine room\", title: \"Engine room: plan of a cargo ship's machinery space\", kicker: \"Ship structure\",\n"
            "  intro: \"The engine room seen from above, with the bow to the right. The main engine stands in the middle and drives the propeller through the shaft; around it are the machines that keep it running and the ship alive: generators, pumps, coolers, purifiers and the boiler. The engineers watch it all from the control room.\",\n"
            "  facts: [[\"Ship\", \"Ocean-going cargo ship\"], [\"Main engine\", \"Two-stroke diesel, about 10,000 kW\"], [\"Electricity\", \"Three diesel generators\"], [\"Crew\", \"Four engineers and three ratings\"]],\n"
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
    s = re.sub(r'\n<!--H:engineroom-->.*?<!--end H:engineroom-->', '', s, flags=re.S)
    i = s.index('<!--end H:bridgeplan-->') + len('<!--end H:bridgeplan-->')
    s = s[:i] + '\n<!--H:engineroom--><sc-if value="{{is.engineroom}}" hint-placeholder-val="{{ false }}">\n' + svg() + '\n</sc-if><!--end H:engineroom-->' + s[i:]
    s = re.sub(r'\n/\*H:engineroom\*/.*?/\*end H:engineroom\*/', '', s, flags=re.S)
    i = s.index('/*end H:bridgeplan*/') + len('/*end H:bridgeplan*/')
    s = s[:i] + '\n/*H:engineroom*/,' + entry() + '/*end H:engineroom*/' + s[i:]
    s = re.sub(r'\n  /\*G:engine\*/.*?/\*end G:engine\*/', '', s, flags=re.S)
    a = s.index('const GLOSS = [')
    e = s.index('\n];', a)
    if not re.sub(r'/\*.*?\*/', '', s[a:e]).rstrip().endswith(','):
        s = s[:e] + ',' + s[e:]
        e += 1
    s = s[:e] + '\n  /*G:engine*/\n' + '\n'.join(gloss_line(t) for t in TERMS) + '\n  /*end G:engine*/' + s[e:]
    m = re.search(r"const SVGT = \[(.*?)\];", s)
    have = json.loads('[' + m.group(1).replace("'", '"') + ']')
    words = have + [w for w in WORDS if w not in have]
    s = s[:m.start()] + 'const SVGT = [' + ', '.join("'" + w + "'" for w in words) + '];' + s[m.end():]
    open(P, 'w', encoding='utf-8').write(s)
    print('engine room written:', len(PARTS), 'parts,', len(TERMS), 'glossary terms')
