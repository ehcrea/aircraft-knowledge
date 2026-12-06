"""Ship structure: plan of a typical integrated bridge (SHIPS entry 'bridgeplan', group 'struct'), and the glossary
terms of Bridge and navigation.

    python3 tools/drawings/bridge_plan.py

Writes the drawing (<sc-if value="{{is.bridgeplan}}">) after the hull section's drawing, the SHIPS entry after the
hull section's entry, the glossary terms at the end of GLOSS and the drawing's words in SVGT, all between markers,
so running it again replaces them.
"""
import json
import math
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'project', 'Main.dc.html')
N, STEEL, CON, SCR = '#0B2233', '#4A5A66', '#5C6B75', '#16324A'
FLOOR, WING, GLASS, WOOD = '#F3F0E8', '#E2E6E3', '#9CC3D5', '#C8B48A'
X0, X1, Y0, Y1 = 120, 880, 40, 300            # wheelhouse walls; the bow is up
FONT = 'font-family="Archivo, sans-serif"'
WORDS = ['BRIDGE PLAN', 'ahead', 'port wing', 'starboard wing', 'stairs', 'dashed: on the roof above']


def rect(x, y, w, h, fill, stroke=N, sw=1.6, rx=3, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}></rect>'


def text(x, y, s, size=12, anchor='middle', fill=STEEL, weight='700', extra=''):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" {FONT} font-weight="{weight}" font-size="{size}"{extra}>{s}</text>'


def radar(x, y, w, h):
    cx, cy, r = x + w / 2, y + h / 2, min(w, h) / 2 - 3
    o = [rect(x, y, w, h, SCR, rx=2), f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#123B2E" stroke="#3FAF7A" stroke-width=".8"></circle>',
         f'<circle cx="{cx}" cy="{cy}" r="{r / 2}" fill="none" stroke="#3FAF7A" stroke-width=".5"></circle>',
         f'<path d="M{cx} {cy} L{cx + r * .7} {cy - r * .7}" stroke="#8FF0B8" stroke-width="1.2"></path>']
    for dx, dy in ((-.4, -.3), (.3, .45), (.55, -.1)):
        o.append(f'<circle cx="{cx + dx * r:.1f}" cy="{cy + dy * r:.1f}" r="1.4" fill="#FFD166"></circle>')
    return ''.join(o)


def chart(x, y, w, h):
    return (rect(x, y, w, h, SCR, rx=2) + f'<rect x="{x + 2}" y="{y + 2}" width="{w - 4}" height="{h - 4}" fill="#BFD9E6"></rect>'
            + f'<path d="M{x + 2} {y + h * .35} Q{x + w * .3} {y + h * .2} {x + w * .45} {y + 2} L{x + 2} {y + 2} Z" fill="#E8D9A8" stroke="#8E8471" stroke-width=".6"></path>'
            + f'<path d="M{x + w * .2} {y + h - 5} L{x + w * .55} {y + h * .5} L{x + w - 6} {y + h * .3}" fill="none" stroke="#B8441A" stroke-width="1" stroke-dasharray="3 2"></path>'
            + f'<path d="M{x + w * .55} {y + h * .5 - 4} l3 7 l-6 0 z" fill="{N}"></path>')


def dial(x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    return (rect(x, y, w, h, SCR, rx=2) + f'<circle cx="{cx}" cy="{cy}" r="{min(w, h) / 2 - 4}" fill="none" stroke="#9CC3D5" stroke-width="1"></circle>'
            + f'<path d="M{cx} {cy} L{cx + 6} {cy - 9}" stroke="#E07B2A" stroke-width="1.6"></path>'
            + f'<rect x="{x + 4}" y="{y + h - 8}" width="{w - 8}" height="4" fill="#3FAF7A"></rect>')


def chair(cx, cy):
    return (rect(cx - 15, cy - 13, 30, 28, '#33505F', rx=8) + rect(cx - 19, cy - 8, 6, 20, '#33505F', rx=3) + rect(cx + 13, cy - 8, 6, 20, '#33505F', rx=3)
            + rect(cx - 13, cy + 10, 26, 6, '#2A4250', rx=3))


def svg():
    o = ['<svg viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">',
         '<rect x="0" y="0" width="1000" height="340" fill="#DCE6EA"></rect>',
         f'<rect x="0" y="0" width="1000" height="{Y0}" fill="#C9DAE3"></rect>',
         text(500, 24, 'ahead', 13, fill='#2F5468'), '<path d="M540 20 L556 20 M550 14 L556 20 L550 26" stroke="#2F5468" stroke-width="2" fill="none" transform="rotate(-90 548 20)"></path>',
         # wings, open to the weather, with a bulwark
         rect(14, Y0, X0 - 14, 84, WING, sw=3, rx=0), rect(X1, Y0, 1000 - 14 - X1, 84, WING, sw=3, rx=0),
         text(67, 140, 'port wing', 11), text(933, 140, 'starboard wing', 11),
         # the wheelhouse
         rect(X0, Y0, X1 - X0, Y1 - Y0, FLOOR, sw=4, rx=0),
         # doors to the wings and the stairs aft
         f'<rect x="{X0 - 3}" y="84" width="6" height="28" fill="{FLOOR}"></rect><rect x="{X1 - 3}" y="84" width="6" height="28" fill="{FLOOR}"></rect>',
         f'<rect x="590" y="{Y1 - 3}" width="40" height="6" fill="{FLOOR}"></rect>',
         ''.join(f'<path d="M590 {y} L630 {y}" stroke="{STEEL}" stroke-width="1.2"></path>' for y in range(306, 336, 6)),
         text(610, 334, 'stairs', 10, weight='600'),
         # front windows, sloped outwards at the top
         rect(X0, Y0, X1 - X0, 10, GLASS, sw=1.2, rx=0),
         ''.join(f'<path d="M{x} {Y0} L{x} {Y0 + 10}" stroke="{N}" stroke-width="1.6"></path>' for x in range(X0 + 38, X1, 38)),
         ''.join(f'<circle cx="{x}" cy="{Y0 + 5}" r="3.2" fill="none" stroke="{N}" stroke-width="1"></circle>' for x in (481, 519)),
         # forward console: port workstation, centre (conning) and starboard workstation
         rect(220, 62, 190, 56, CON, rx=6), rect(420, 62, 170, 60, CON, rx=6), rect(600, 62, 190, 56, CON, rx=6),
         chart(232, 70, 60, 34), radar(300, 70, 60, 34),
         rect(368, 72, 34, 36, '#3A4650') + f'<path d="M375 80 q10 -4 20 0 l-2 6 q-8 -3 -16 0 z" fill="{N}"></path>' + ''.join(f'<circle cx="{x}" cy="98" r="2" fill="#9CC3D5"></circle>' for x in (377, 385, 393)),
         dial(428, 70, 48, 34),
         rect(482, 72, 30, 38, '#3A4650') + '<circle cx="497" cy="88" r="7" fill="#22323D" stroke="#9CC3D5" stroke-width="1"></circle><path d="M497 88 L497 82" stroke="#E07B2A" stroke-width="1.6"></path>',
         rect(518, 72, 38, 40, '#3A4650') + ''.join(f'<rect x="{x}" y="77" width="4" height="30" rx="2" fill="{N}"></rect><rect x="{x - 4}" y="{y}" width="12" height="7" rx="2" fill="#E07B2A"></rect>' for x, y in ((528, 86), (544, 94))),
         rect(562, 72, 24, 38, '#3A4650') + ''.join(f'<circle cx="574" cy="{y}" r="3" fill="{c}"></circle>' for y, c in ((80, '#E0412A'), (90, '#F2B33D'), (100, '#3FAF7A'))),
         radar(612, 70, 60, 34), chart(680, 70, 60, 34),
         rect(748, 72, 36, 36, SCR, rx=2) + '<path d="M752 96 L758 92 L764 98 L770 90 L776 94 L780 92" fill="none" stroke="#3FAF7A" stroke-width="1.2"></path><path d="M752 100 L780 100" stroke="#9CC3D5" stroke-width=".8"></path>',
         # steering stand with a small wheel, and the two chairs
         rect(482, 130, 36, 18, CON, rx=4) + f'<circle cx="500" cy="160" r="11" fill="none" stroke="{N}" stroke-width="3"></circle><path d="M489 160 L511 160 M500 149 L500 171" stroke="{N}" stroke-width="1.4"></path>',
         chair(315, 150), chair(695, 150),
         # magnetic compass on the roof, above the steering position (dashed)
         f'<circle cx="500" cy="210" r="15" fill="none" stroke="{STEEL}" stroke-width="1.6" stroke-dasharray="4 3"></circle><path d="M500 200 L504 210 L500 220 L496 210 Z" fill="none" stroke="{STEEL}" stroke-width="1.2" stroke-dasharray="3 2"></path>',
         # port wall: navigation lights and signals, BNWAS, voyage data recorder
         rect(128, 70, 68, 50, '#3A4650') + ''.join(f'<circle cx="{x}" cy="{y}" r="3" fill="{c}"></circle>' for x, y, c in ((140, 82, '#E0412A'), (152, 82, '#3FAF7A'), (164, 82, '#FFFFFF'), (176, 82, '#FFFFFF'), (140, 96, '#F2B33D'), (152, 96, '#FFFFFF'))) + rect(166, 92, 22, 20, '#22323D', rx=2),
         rect(128, 136, 52, 34, '#3A4650') + '<circle cx="154" cy="153" r="8" fill="#F2B33D" stroke="#22323D" stroke-width="2"></circle>',
         rect(128, 182, 42, 30, '#E07B2A') + rect(134, 188, 30, 6, '#22323D', rx=1),
         # starboard wall: AIS and the machinery alarm panel
         rect(822, 70, 50, 42, SCR, rx=2) + ''.join(f'<path d="M{x} {y} l3 6 l-6 0 z" fill="#3FAF7A"></path>' for x, y in ((834, 80), (856, 92), (842, 100))),
         rect(822, 128, 50, 72, '#3A4650') + ''.join(f'<rect x="{828 + 11 * (i % 4)}" y="{136 + 10 * (i // 4)}" width="7" height="6" rx="1" fill="{"#E0412A" if i in (3, 9) else "#3FAF7A"}"></rect>' for i in range(20)) + rect(828, 188, 38, 6, '#22323D', rx=1),
         # aft: safety panel, internal phones, chart table with the satellite receivers, GMDSS station
         rect(140, 236, 150, 60, '#3A4650') + f'<path d="M150 246 L280 246 L280 286 L150 286 Z" fill="#DCE3E6"></path><path d="M162 256 L200 256 L200 278 L240 278 L240 256 L268 256" fill="none" stroke="{N}" stroke-width="1"></path>'
         + ''.join(f'<circle cx="{x}" cy="{y}" r="3" fill="{c}"></circle>' for x, y, c in ((180, 266, '#E0412A'), (222, 268, '#3FAF7A'), (254, 266, '#3FAF7A'))),
         rect(300, 250, 56, 46, '#3A4650') + ''.join(f'<rect x="{x}" y="258" width="14" height="22" rx="3" fill="{N}"></rect>' for x in (308, 334)) + '<circle cx="328" cy="288" r="4" fill="#9CC3D5"></circle>',
         rect(380, 236, 180, 60, WOOD) + '<rect x="430" y="242" width="120" height="48" fill="#EEF3F5" stroke="#8E8471" stroke-width=".8"></rect>'
         + '<path d="M440 280 Q470 250 520 258 Q540 262 546 248" fill="none" stroke="#2F5468" stroke-width="1"></path><path d="M470 254 L500 284 M500 284 L508 278" stroke="#B8441A" stroke-width="1.2"></path>'
         + rect(386, 244, 34, 18, SCR, rx=2) + rect(386, 266, 34, 18, SCR, rx=2) + '<path d="M392 253 L414 253 M392 275 L414 275" stroke="#3FAF7A" stroke-width="1.4"></path>',
         rect(640, 236, 160, 60, '#3A4650') + ''.join(rect(x, 244, 34, 22, SCR, rx=2) + f'<path d="M{x + 5} 255 L{x + 29} 255" stroke="#9CC3D5" stroke-width="1"></path>' for x in (648, 688, 728)) + rect(768, 244, 24, 44, '#EEF3F5', rx=1)
         + '<path d="M772 252 L788 252 M772 258 L788 258 M772 264 L784 264" stroke="#8E8471" stroke-width="1"></path>' + f'<path d="M656 276 q12 -5 24 0 l-2 6 q-10 -3 -20 0 z" fill="{N}"></path>',
         text(24, 30, 'BRIDGE PLAN', 14, anchor='start', extra=' letter-spacing="1"'),
         text(24, 326, 'dashed: on the roof above', 11, anchor='start', weight='600'),
         '</svg>']
    return ''.join(o)


# (n, x, y, w, h, balloon, name, purpose)
PARTS = [
    (1, 612, 70, 60, 34, (642, 87), 'Radar (ARPA)', 'Shows ships, coastlines and buoys around the ship in any weather, day or night. ARPA tracks each target and works out how close it will pass. Ships carry two radars: an X-band radar for detail and an S-band radar that sees better through rain.'),
    (2, 232, 70, 60, 34, (262, 87), 'ECDIS (electronic chart)', 'Official sea charts on a screen, with the ship\'s position from satellite navigation drawn on top. It checks the planned route and warns when the ship heads for shallow water. With two of them on board, paper charts are no longer needed.'),
    (3, 428, 70, 48, 34, (452, 87), 'Conning display', 'One screen with what the officer needs at a glance: heading, speed, rate of turn, rudder angle, engine speed and wind. It sits in the middle of the bridge, where the officer stands to give orders to the helmsman.'),
    (4, 476, 128, 48, 46, (500, 150), 'Steering stand', 'The helm: a small wheel or a lever that moves the rudder. A helmsman steers by hand in narrow waters and in port; at sea the autopilot steers. There are back-up steering modes, so one fault does not leave the ship without steering.'),
    (5, 482, 72, 30, 38, (497, 91), 'Autopilot', 'Keeps the ship on a set heading, or along the route planned on the ECDIS, by moving the rudder by itself. The officer only changes the setting, and an alarm sounds if the ship wanders off course.'),
    (6, 518, 72, 38, 40, (537, 92), 'Engine and thruster controls', 'Levers that set the engine speed or propeller pitch and the bow thruster. On modern ships the bridge controls the engine directly, without an engineer having to answer an order on the telegraph.'),
    (7, 485, 195, 30, 30, (500, 210), 'Magnetic compass', 'A compass that needs no power, so it still works when everything else has failed. It stands on the roof, away from the steel and the cables, and the helmsman reads it through a tube or on a screen. The gyro compass, which points to true north, is the main compass.'),
    (8, 386, 244, 34, 40, (403, 264), 'Satellite navigation receivers', 'Receivers for GPS and the other satellite systems. They give the ship\'s position, speed and the exact time to the ECDIS, radar, AIS and the radios. There are two, in case one fails.'),
    (9, 748, 72, 36, 36, (766, 90), 'Echo sounder and speed log', 'The echo sounder measures the depth of water under the keel with pulses of sound; the speed log measures the ship\'s speed through the water. Both matter most when coming into shallow water and port.'),
    (10, 822, 70, 50, 42, (847, 91), 'AIS', 'The automatic identification system sends the ship\'s name, position, course and speed by radio every few seconds, and receives the same from the ships around. Their names then show on the radar and the ECDIS.'),
    (11, 430, 236, 130, 60, (490, 266), 'Chart table', 'A large table at the back of the bridge for planning the voyage, with drawers of paper charts and the nautical publications. Its light is dimmed or red at night, so it does not spoil the eyes of the officer on watch.'),
    (12, 20, 52, 94, 64, (56, 78), 'Bridge wing console', 'A small console out on each open wing, with the engine, thruster and rudder controls. When berthing, the officer stands here and can look straight down the ship\'s side to the quay.'),
    (13, 562, 72, 24, 38, (574, 91), 'Bridge alert panel', 'The bridge alert management system gathers the alarms of the navigation equipment in one place, sorts them into alarms, warnings and cautions, and lets the officer acknowledge them. Without it, a dozen devices would each beep on their own.'),
    (14, 822, 128, 50, 72, (847, 164), 'Machinery alarm panel', 'Shows the alarms from the engine room: a high temperature, low oil pressure, a bilge filling up. At night the engine room is often unmanned, so the alarms go to the bridge and to the cabin of the engineer on duty.'),
    (15, 140, 236, 150, 60, (215, 266), 'Fire and safety panel', 'Shows where a smoke or heat detector has gone off, and holds the switches for the general alarm, the fire and watertight doors and the ventilation fans. From here the crew is called to the fire or the abandon ship stations.'),
    (16, 128, 136, 52, 34, (154, 153), 'Watch alarm (BNWAS)', 'The bridge navigational watch alarm system checks that the officer on watch is awake. Every few minutes a light comes on and the officer has to press a button; if no one does, it sounds on the bridge and then calls the captain and the other officers.'),
    (17, 128, 182, 42, 30, (149, 197), 'Voyage data recorder', 'The ship\'s “black box”. It records the position, radar picture, alarms, radio calls and the voices on the bridge. A protected capsule on the roof keeps the record, so it can be recovered after an accident.'),
    (18, 368, 72, 34, 36, (385, 90), 'VHF radio', 'The ship\'s short-range radio, for talking to other ships, pilots, tugs and port control within about 20 to 30 nautical miles. Channel 16 is for calling and distress, and the red DSC button sends a distress alert with the ship\'s position.'),
    (19, 640, 236, 160, 60, (720, 266), 'GMDSS radio station', 'The Global Maritime Distress and Safety System: radios and satellite terminals that can send a distress alert from anywhere on the oceans, and NAVTEX, which prints navigation and weather warnings. Officers need a GMDSS certificate to use it.'),
    (20, 300, 250, 56, 46, (328, 273), 'Phones and public address', 'Telephones to the engine room, the steering gear, the captain and the mooring stations, and the public address system for announcements to the whole ship. Some phones need no power, so they still work in a blackout.'),
    (21, 128, 70, 68, 50, (162, 95), 'Navigation lights and signals', 'Switches and checks the navigation lights: masthead, sidelights and stern light, with an alarm if a lamp fails. The buttons for the ship\'s whistle and the signal lamp are here too.'),
    (22, X0, Y0, X1 - X0, 10, (840, 45), 'Front windows', 'Large windows that slope outwards at the top, so they do not reflect the lights inside at night. Some have spinning clear-view screens or wipers and heating, to keep the view ahead clear in rain, spray and snow.'),
]

C = 'Bridge and navigation'
TERMS = [
    ('radar-arpa', 'Radar and ARPA', 'Radar sends out radio pulses and shows their echoes from ships, land and buoys. ARPA (automatic radar plotting aid) follows each echo and works out its course, speed and how close it will pass.', ['bridgeplan', 'side', 1], ['radar', 'radars', 'ARPA']),
    ('ecdis', 'ECDIS', 'Electronic chart display and information system: official charts on a screen with the ship\'s position on top. It warns of shallow water along the planned route. Most ships now sail without paper charts.', ['bridgeplan', 'side', 2], ['ECDIS', 'electronic chart']),
    ('gyro', 'Gyro compass', 'A compass built around a fast-spinning wheel that lines itself up with the earth\'s axis, so it points to true north, not to magnetic north. It feeds the autopilot, radar and ECDIS.', None, ['gyro compass', 'gyrocompass', 'gyro']),
    ('autopilot', 'Autopilot', 'Steers the ship by itself on a set heading or along a planned track, moving the rudder in small steps. A person takes over in busy or narrow waters.', ['bridgeplan', 'side', 5], ['autopilot']),
    ('ais', 'AIS', 'Automatic identification system: a radio on every large ship that sends its name, position, course and speed every few seconds. Other ships and the coast see them on their screens.', ['bridgeplan', 'side', 10], ['AIS']),
    ('gmdss', 'GMDSS', 'Global Maritime Distress and Safety System: the radios, satellite links and rules that let a ship in trouble raise the alarm from anywhere and reach the rescue services.', ['bridgeplan', 'side', 19], ['GMDSS']),
    ('bnwas', 'BNWAS', 'Bridge navigational watch alarm system: an alarm that checks every few minutes that the officer on watch is awake, and calls other officers if no one answers.', ['bridgeplan', 'side', 16], ['BNWAS', 'watch alarm']),
    ('vdr', 'Voyage data recorder (VDR)', 'The ship\'s “black box”: it records the position, radar, alarms, radio calls and voices on the bridge, so accident investigators can find out what happened.', ['bridgeplan', 'side', 17], ['VDR', 'voyage data recorder']),
]


def entry():
    spots = ',\n'.join('  ' + json.dumps([n, 3, x, y, w, h, p, list(b)], ensure_ascii=False) for n, x, y, w, h, b, name, p in PARTS)
    return ("{ id: 'bridgeplan', group: 'struct', label: \"Ship's bridge\", title: \"Ship's bridge: plan of an integrated bridge\", kicker: \"Ship structure\",\n"
            "  intro: \"The bridge seen from above, with the bow at the top. A modern bridge is built around workstations: navigation and steering in the middle, alarms on the walls, radio and safety at the back, and small consoles out on the wings for berthing. From here one officer can steer the ship, watch the alarms and call for help.\",\n"
            "  facts: [[\"Ship\", \"Ocean-going cargo ship\"], [\"Watch\", \"One officer and a lookout\"], [\"Rules\", \"SOLAS chapter V\"], [\"Radio\", \"GMDSS\"]],\n"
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
    pts = [(n, b) for n, x, y, w, h, b, *_ in PARTS]
    for i, (a, p) in enumerate(pts):
        for b, q in pts[i + 1:]:
            dd = math.hypot(p[0] - q[0], p[1] - q[1])
            if dd < 30:
                print('balloons too close', a, b, round(dd))
    for n, x, y, w, h, b, *_ in PARTS:
        if not (x <= b[0] <= x + w and y <= b[1] <= y + h):
            print('balloon outside its part', n)


if __name__ == '__main__':
    check()
    s = open(P, encoding='utf-8').read()
    # drawing, after the hull section's
    s = re.sub(r'\n<!--H:bridgeplan-->.*?<!--end H:bridgeplan-->', '', s, flags=re.S)
    i = s.index('<!--end H:hull-->') + len('<!--end H:hull-->')
    s = s[:i] + '\n<!--H:bridgeplan--><sc-if value="{{is.bridgeplan}}" hint-placeholder-val="{{ false }}">\n' + svg() + '\n</sc-if><!--end H:bridgeplan-->' + s[i:]
    # entry, after the hull section's
    s = re.sub(r'\n/\*H:bridgeplan\*/.*?/\*end H:bridgeplan\*/', '', s, flags=re.S)
    i = s.index('/*end H:hull*/') + len('/*end H:hull*/')
    s = s[:i] + '\n/*H:bridgeplan*/,' + entry() + '/*end H:bridgeplan*/' + s[i:]
    # glossary terms, at the end of GLOSS
    s = re.sub(r'\n  /\*G:bridge\*/.*?/\*end G:bridge\*/', '', s, flags=re.S)
    a = s.index('const GLOSS = [')
    e = s.index('\n];', a)
    if not s[:e].rstrip().endswith(','):
        s = s[:e] + ',' + s[e:]
        e += 1
    s = s[:e] + '\n  /*G:bridge*/\n' + '\n'.join(gloss_line(t) for t in TERMS) + '\n  /*end G:bridge*/' + s[e:]
    # the drawing's words, so they are translated
    m = re.search(r"const SVGT = \[(.*?)\];", s)
    have = json.loads('[' + m.group(1).replace("'", '"') + ']')
    words = have + [w for w in WORDS if w not in have]
    s = s[:m.start()] + 'const SVGT = [' + ', '.join("'" + w + "'" for w in words) + '];' + s[m.end():]
    open(P, 'w', encoding='utf-8').write(s)
    print('bridge plan written:', len(PARTS), 'parts,', len(TERMS), 'glossary terms')
