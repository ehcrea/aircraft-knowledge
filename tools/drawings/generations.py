"""The two pictures of the "4th and 5th generation" section on the fighter page.

    python3 tools/drawings/generations.py

A radar on the left sends waves to a jet seen from above. The first jet is a generic 4th-generation shape with fuel tanks
under its wings: strong echoes go back. The second is the KAAN shape of fighter.py: most waves glance off to the sides.
Original schematics, no weapons, no text in the pictures (the page adds translated captions). Written between the GEN
markers in the design file. With reduced motion the waves stand still, all visible.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fighter as f  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
PAGE = os.path.join(ROOT, 'design', 'project', 'Main.dc.html')
N, W, W2, SF = f.N, f.WING, '#E3E8EA', f.SURF

CSS = ('.gen{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:14px}.gen figure{margin:0;display:flex;flex-direction:column;gap:8px}'
       '.gen svg{display:block;width:100%;height:auto;border-radius:10px}.gen figcaption{font-size:14px;line-height:1.5;color:#33444F}.gen figcaption b{display:block;font-family:Archivo,sans-serif;font-size:17px;color:#0B2233}'
       '@keyframes gnout{0%{transform:translateX(0);opacity:0}12%,80%{opacity:1}100%{transform:translateX(150px);opacity:0}}'
       '@keyframes gnback{0%{transform:translateX(150px);opacity:0}15%,80%{opacity:1}100%{transform:translateX(0);opacity:0}}'
       '@keyframes gnaway{0%{transform:translate(0,0);opacity:0}15%,70%{opacity:1}100%{transform:translate(70px,var(--gy));opacity:0}}'
       '.gn-o{animation:gnout 3s linear infinite}.gn-b{animation:gnback 3s linear infinite}.gn-a{animation:gnaway 3s linear infinite}'
       '.gen-t{font-size:14px;line-height:1.45;color:#0B2233}.gen-t [role=row]{display:grid;grid-template-columns:1fr 1.6fr 1.6fr;gap:14px;padding:9px 0;border-top:1px solid #ECE6D8}.gen-t .gh{border-top:0;font-family:Archivo,sans-serif;font-size:15px}.gen-t .gk{font-weight:600;color:#4A5A66}'
       '@media (max-width:640px){.gen-t .gh{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.gen-t [role=row]{grid-template-columns:1fr;gap:3px;padding:12px 0}.gen-t [role=cell]::before{content:attr(data-g) ": ";font-weight:700}}'
       '@media (prefers-reduced-motion:reduce){.gn-o,.gn-b,.gn-a{animation:none}.gn-o{transform:translateX(var(--rx))}.gn-b{transform:translateX(var(--rx))}.gn-a{transform:translate(35px,calc(var(--gy)/2))}}')


def poly(p, fill, sw=1.3, x=''):
    return '<path d="M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in p) + f' Z" fill="{fill}" stroke="{N}" stroke-width="{sw}" stroke-linejoin="round"{x}></path>'


def frame(body):
    grid = ''.join(f'M{x} 0V240' for x in range(40, 480, 40)) + ''.join(f'M0 {y}H480' for y in range(40, 240, 40))
    dish = ('<path d="M22 206 L38 128 L54 206 Z" fill="#8FA3B1" stroke="#0B2233" stroke-width="1.3"></path>'
            '<path d="M50 82 Q14 120 50 158 Z" fill="#F3F0E8" stroke="#0B2233" stroke-width="1.6"></path><path d="M46 120 H66" stroke="#F3F0E8" stroke-width="2.4"></path><circle cx="67" cy="120" r="3.4" fill="#E07B2A"></circle>')
    return ('<svg viewBox="0 0 480 240" aria-hidden="true"><rect width="480" height="240" fill="#16384F"></rect>'
            f'<path d="{grid}" stroke="#FFFFFF" stroke-opacity=".07"></path>{body}{dish}</svg>')


def arcs(cls, col, w, op, n=3, flip=False):
    o = ''
    for i in range(n):
        d = 'M84 92 Q72 120 84 148' if flip else 'M80 92 Q92 120 80 148'
        o += f'<g class="{cls}" style="animation-delay:-{i * 3 / n:.1f}s;--rx:{i * 48 + (24 if flip else 0)}px"><path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-opacity="{op}"></path></g>'
    return o


def old_jet():
    # nose to the left; the generic shape this site used before
    k = .29
    P = lambda pts, s=1: [(262 + (940 - x) * k * .82, 120 + s * (170 - y) * k * 1.55 * .82) for x, y in pts]
    o = ''
    for s in (1, -1):
        o += poly(P([(240, 152), (178, 86), (146, 86), (140, 152)], s), W) + poly(P([(560, 146), (430, 40), (384, 40), (360, 146)], s), W) + poly(P([(800, 155), (538, 128), (560, 146)], s), W)
        x0, y0 = P([(500, 104)], s)[0]
        o += f'<rect x="{x0 - 12:.1f}" y="{y0 - 5:.1f}" width="50" height="10" rx="5" fill="#E2B13C" stroke="{N}" stroke-width="1.2"></rect>'
        o += poly(P([(250, 158), (180, 160), (150, 160), (170, 157)], s), f.FIN)
    body = [(940, 170), (900, 163), (860, 158), (820, 154), (640, 150), (600, 145), (300, 148), (130, 155), (120, 158)]
    o += poly(P(body) + P(body[::-1], -1), W2) + poly(P([(812, 170), (790, 162), (740, 162), (725, 170), (740, 178), (790, 178)]), f.GLASS, 1)
    return o


def new_jet():
    k = .235
    P = lambda pts, s=1: [(262 + (952 - x) * k, 120 + s * z * k) for x, z in pts]
    o = ''
    for s in (1, -1):
        o += poly(P(f.STAB, s), W) + poly(P(f.WINGP, s), W)
    o += poly(P(f.HALF) + P(f.HALF[::-1], -1), W2)
    for s in (1, -1):
        o += poly(P(f.FINP, s), f.FIN)
    return o + poly(P([(818, 0), (795, 20), (750, 23), (710, 21), (710, -21), (750, -23), (795, -20)]), f.GLASS, 1)


def away(s, i, x, y):
    return (f'<g class="gn-a" style="animation-delay:-{i:.1f}s;--gy:{s * 74}px"><path d="M{x - 14} {y + s * 6} Q{x + 2} {y + s * 14} {x + 14} {y + s * 2}" fill="none" stroke="#FFC48A" stroke-width="3" stroke-linecap="round"></path></g>')


def pics():
    out = arcs('gn-o', '#BFE0F2', 2.4, .9)
    a = frame(out + arcs('gn-b', '#FF9A3D', 5, 1, 3, True) + old_jet())
    b = frame(out + arcs('gn-b', '#FF9A3D', 1.4, .55, 1, True) + ''.join(away(s, i, 300, 120 + s * 30) for s in (1, -1) for i in (0, 1, 2)) + new_jet())
    return a, b


if __name__ == '__main__':
    s = open(PAGE, encoding='utf-8').read()
    a, b = pics()
    for tag, new in (('GENA', a), ('GENB', b), ('GENCSS', f'<style>{CSS}</style>')):
        x, y = f'<!--{tag}-->', f'<!--/{tag}-->'
        i, j = s.index(x) + len(x), s.index(y)
        s = s[:i] + new + s[j:]
    open(PAGE, 'w', encoding='utf-8').write(s)
    print('generations written:', len(a) + len(b) + len(CSS), 'chars')
