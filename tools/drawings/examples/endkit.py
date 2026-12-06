"""Toolkit for front and rear (end) views, 1000x340, ship centred at x=500."""
import math

N = '#0B2233'          # navy outline
HULL = '#1C3A4F'
BOTTOM = '#7A2E1F'
HOUSE = '#F3F0E8'
GREY = '#4A5A66'
LGREY = '#8E9CA5'
S = f'stroke="{N}"'


def f(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


class View:
    """Collects SVG pieces and part spots for one end view."""

    def __init__(self, key, face, wl=236):
        self.k, self.face, self.wl = key, face, wl
        self.parts, self.spots, self.hull_d = [], [], None

    def add(self, *svg):
        self.parts.extend(svg)

    def spot(self, n, x, y, w, h, dot=None, ch=None, p=None):
        ex = None if (ch is None and p is None) else {'ch': ch, 'p': p}
        self.spots.append([n, round(x), round(y), round(w), round(h), ex, dot])

    # ---------------- frame ----------------
    def open(self):
        k, wl = self.k, self.wl
        return (f'<svg class="sk-turn" viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">'
                f'<defs><linearGradient id="sky{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C9DAE3"></stop><stop offset="1" stop-color="#EEF3F2"></stop></linearGradient>'
                f'<linearGradient id="sea{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6F93A6"></stop><stop offset="1" stop-color="#2F5468"></stop></linearGradient>'
                f'<linearGradient id="sh{k}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".22"></stop><stop offset=".22" stop-color="#000" stop-opacity="0"></stop><stop offset=".78" stop-color="#000" stop-opacity="0"></stop><stop offset="1" stop-color="#000" stop-opacity=".22"></stop></linearGradient>'
                f'<clipPath id="bw{k}"><rect x="0" y="{wl}" width="1000" height="{340-wl}"></rect></clipPath>'
                f'<mask id="wm{k}"><rect x="0" y="0" width="1000" height="340" fill="#FFFFFF"></rect><path d="{self.hull_d}" fill="#000000"></path></mask></defs>'
                f'<rect x="0" y="0" width="1000" height="{wl}" fill="url(#sky{k})"></rect>'
                '<path class="sk-cloud" d="M40 64 Q100 56 160 62 Q210 52 270 60" fill="none" stroke="#FFFFFF" stroke-opacity=".7" stroke-width="6" stroke-linecap="round"></path>'
                '<path class="sk-cloud" style="animation-delay: -9s" d="M700 34 Q760 26 820 32 Q860 24 920 31" fill="none" stroke="#FFFFFF" stroke-opacity=".6" stroke-width="5" stroke-linecap="round"></path>'
                f'<rect x="0" y="{wl}" width="1000" height="{340-wl}" fill="url(#sea{k})"></rect>'
                + ''.join(f'<path class="sk-tw" style="animation-delay: -{i * 1.3 % 5:.1f}s" d="M{x} {wl + dy} q12 -5 24 0 t24 0" fill="none" stroke="#FFFFFF" stroke-opacity=".22" stroke-width="2" stroke-linecap="round"></path>'
                          for i, (x, dy) in enumerate([(40, 24), (150, 62), (70, 92), (860, 30), (930, 70), (820, 98)]) if wl + dy < 336))

    def close(self):
        k, wl = self.k, self.wl
        d = f'M0 {wl}' + ''.join(f' Q{x+10} {wl-4} {x+20} {wl} T{x+40} {wl}' for x in range(0, 1040, 40))
        return (f'<g mask="url(#wm{k})"><path class="sk-wave" d="{d}" fill="none" stroke="#FFFFFF" stroke-opacity=".75" stroke-width="2"></path></g>'
                + self.badge() + '</svg>')

    def badge(self):
        """Top-left label with a little side silhouette and an eye showing where we look from."""
        front = self.face == 'front'
        title = 'FRONT VIEW' if front else 'REAR VIEW'
        sub = 'from ahead, looking aft' if front else 'from astern, looking forward'
        # silhouette: bow to the right
        sil = ('<path d="M26 40 L92 40 L98 34 L98 44 Q96 50 88 50 L34 50 Q28 50 26 44 Z" fill="#1C3A4F"></path>'
               '<rect x="32" y="30" width="14" height="10" fill="#F3F0E8" stroke="#0B2233" stroke-width=".8"></rect>')
        ex = 116 if front else 8
        arrow = (f'<path d="M{ex} 42 h{-10 if front else 10}" stroke="#B8441A" stroke-width="2"></path>'
                 f'<path d="M{ex-12 if front else ex+12} 42 l{4 if front else -4} -3 v6 Z" fill="#B8441A"></path>'
                 f'<circle cx="{ex+(4 if front else -4)}" cy="42" r="3.4" fill="#F3F0E8" stroke="#0B2233" stroke-width="1"></circle><circle cx="{ex+(4 if front else -4)}" cy="42" r="1.4" fill="#0B2233"></circle>')
        return ('<g pointer-events="none">'
                '<rect x="12" y="12" width="236" height="46" rx="8" fill="#FFFDF8" fill-opacity=".92" stroke="#B9B09C" stroke-width="1"></rect>'
                f'<g transform="translate(8 0)">{sil}{arrow}</g>'
                f'<text x="136" y="31" fill="#0B2233" font-family="Archivo, sans-serif" font-weight="800" font-size="12" letter-spacing="1.5">{title}</text>'
                f'<text x="136" y="47" fill="#4A5A66" font-family="Inter, sans-serif" font-size="10">{sub}</text></g>')

    def sides(self, y=326):
        """PORT / STARBOARD labels: seen from ahead, starboard is on the viewer's left."""
        left, right = ('STARBOARD', 'PORT') if self.face == 'front' else ('PORT', 'STARBOARD')
        lc, rc = ('#3FA36B', '#D0453A') if self.face == 'front' else ('#D0453A', '#3FA36B')
        return (f'<g font-family="Archivo, sans-serif" font-weight="800" font-size="11" letter-spacing="2" fill="#F3F0E8" fill-opacity=".85">'
                f'<circle cx="300" cy="{y-4}" r="4" fill="{lc}"></circle><text x="310" y="{y}">{left}</text>'
                f'<text x="700" y="{y}" text-anchor="end">{right}</text><circle cx="710" cy="{y-4}" r="4" fill="{rc}"></circle></g>')

    def svg(self):
        return self.open() + ''.join(self.parts) + self.close()


# ---------------- hull ----------------
def section_d(cx, yd, yk, half, bilge, dr=0, flare=0):
    """Midship section outline: deck edge at yd, keel at yk, half breadth, bilge radius, deadrise, flare at deck."""
    return (f'M{f(cx-half-flare)} {f(yd)} L{f(cx-half)} {f(yd+(yk-yd)*.35)} L{f(cx-half)} {f(yk-bilge)} '
            f'Q{f(cx-half)} {f(yk-dr*.3)} {f(cx-half+bilge)} {f(yk-dr*.6)} L{f(cx)} {f(yk)} L{f(cx+half-bilge)} {f(yk-dr*.6)} '
            f'Q{f(cx+half)} {f(yk-dr*.3)} {f(cx+half)} {f(yk-bilge)} L{f(cx+half)} {f(yd+(yk-yd)*.35)} L{f(cx+half+flare)} {f(yd)} Z')


def hull(v, cx, yd, yk, half, bilge, dr=0, flare=0, top=HULL, bottom=BOTTOM, strake=True):
    d = section_d(cx, yd, yk, half, bilge, dr, flare)
    v.hull_d = d
    k, wl = v.k, v.wl
    o = [f'<path d="{d}" fill="{top}"></path>',
         f'<path d="{d}" fill="{bottom}" clip-path="url(#bw{k})"></path>',
         f'<path d="{d}" fill="url(#sh{k})"></path>']
    if strake:
        o.append(f'<path d="M{f(cx-half-flare)} {f(yd+5)} L{f(cx+half+flare)} {f(yd+5)}" stroke="#2E5570" stroke-width="7" clip-path="url(#hc{k})"></path>')
    o.append(f'<clipPath id="hc{k}"><path d="{d}"></path></clipPath>')
    o.append(f'<path d="M{f(cx-half-2)} {wl} H{f(cx+half+2)}" stroke="#E9E4D6" stroke-width="3" clip-path="url(#hc{k})"></path>')
    o.append(f'<path d="{d}" fill="none" {S} stroke-width="1.6"></path>')
    return ''.join(o)


def bow_face(cx, yd, wl, yk, half, bulb=None):
    """The bow surfaces converging to the stem, seen head-on, plus a bulbous bow."""
    o = [f'<path d="M{f(cx-half*.9)} {f(yd)} Q{f(cx-half*.5)} {f(wl-12)} {f(cx-4)} {f(wl+14)} L{f(cx+4)} {f(wl+14)} Q{f(cx+half*.5)} {f(wl-12)} {f(cx+half*.9)} {f(yd)} Z" fill="#FFFFFF" fill-opacity=".09"></path>',
         f'<path d="M{f(cx-half*.9)} {f(yd)} Q{f(cx-half*.5)} {f(wl-12)} {f(cx-4)} {f(wl+14)} M{f(cx+half*.9)} {f(yd)} Q{f(cx+half*.5)} {f(wl-12)} {f(cx+4)} {f(wl+14)}" fill="none" stroke="#0B2233" stroke-opacity=".45" stroke-width="1"></path>',
         f'<path d="M{cx} {f(yd)} V{f(wl+16)}" stroke="#0B2233" stroke-width="2"></path>']
    if bulb:
        by, br = bulb
        o.append(f'<ellipse cx="{cx}" cy="{f(by)}" rx="{f(br)}" ry="{f(br*1.05)}" fill="#8E3A2A" {S} stroke-width="1.4"></ellipse>')
        o.append(f'<ellipse cx="{f(cx-br*.3)}" cy="{f(by-br*.35)}" rx="{f(br*.35)}" ry="{f(br*.25)}" fill="#FFFFFF" fill-opacity=".14"></ellipse>')
    return ''.join(o)


def tunnel(cx, y, half, r=9):
    """Bow/stern thruster tunnel seen from the end: hidden (dashed) tube across the hull with the propeller."""
    return (f'<g><rect x="{f(cx-half)}" y="{f(y-r)}" width="{f(2*half)}" height="{f(2*r)}" rx="2" fill="#0B2233" fill-opacity=".25" stroke="#F3F0E8" stroke-width="1.3" stroke-dasharray="5 3"></rect>'
            f'<ellipse cx="{cx}" cy="{f(y)}" rx="2.2" ry="{f(r*.9)}" fill="#C9A34E" stroke="#7A5E22" stroke-width=".7"></ellipse>'
            f'<rect x="{f(cx-6)}" y="{f(y-2)}" width="12" height="4" rx="2" fill="#8E9CA5"></rect></g>')


def anchor(x, y, s=1.0, flip=False):
    """Stockless anchor stowed in its hawse pocket, seen from the front."""
    g = f'<g transform="translate({f(x)} {f(y)}) scale({-s if flip else s} {s})">'
    g += ('<ellipse cx="0" cy="-2" rx="7" ry="5" fill="#0B2233" fill-opacity=".55"></ellipse>'
          '<rect x="-2" y="-4" width="4" height="16" fill="#3B4650" stroke="#0B2233" stroke-width=".6"></rect>'
          '<path d="M-9 10 Q0 18 9 10 L7 16 Q0 21 -7 16 Z" fill="#3B4650" stroke="#0B2233" stroke-width=".6"></path>'
          '<path d="M0 -10 v6" stroke="#3B4650" stroke-width="2"></path>')
    return g + '</g>'


def bulwark(cx, yd, half, h=10, flare=0, color=HULL):
    """Bulwark/railing seen end-on at both deck edges."""
    o = []
    for sgn in (-1, 1):
        x = cx + sgn * (half + flare)
        o.append(f'<rect x="{f(x - (6 if sgn > 0 else 0))}" y="{f(yd-h)}" width="6" height="{h}" fill="{color}" {S} stroke-width="1"></rect>')
    return ''.join(o)


def rail(x1, x2, y, h=9):
    posts = ''.join(f'<line x1="{f(x)}" y1="{f(y)}" x2="{f(x)}" y2="{f(y-h)}"></line>' for x in frange(x1, x2, 12))
    return (f'<g stroke="{GREY}" stroke-width="1.2">{posts}<line x1="{f(x1)}" y1="{f(y-h)}" x2="{f(x2)}" y2="{f(y-h)}"></line>'
            f'<line x1="{f(x1)}" y1="{f(y-h/2)}" x2="{f(x2)}" y2="{f(y-h/2)}"></line></g>')


def frange(a, b, step):
    n = max(1, int(round((b - a) / step)))
    return [a + (b - a) * i / n for i in range(n + 1)]


# ---------------- superstructure ----------------
def house(cx, ybot, w, tiers, th, color=HOUSE, windows=True, wcols=None, win='#1C3A4F'):
    o = []
    for t in range(tiers):
        y = ybot - (t + 1) * th
        o.append(f'<rect x="{f(cx-w/2)}" y="{f(y)}" width="{f(w)}" height="{f(th)}" fill="{color}" {S} stroke-width="1.2"></rect>')
        if windows:
            n = wcols or max(2, int(w / 22))
            for i in range(n):
                wx = cx - w/2 + w * (i + .5) / n - 4
                o.append(f'<rect x="{f(wx)}" y="{f(y+th*.32)}" width="8" height="{f(th*.36)}" fill="{win}"></rect>')
    return ''.join(o)


def wheelhouse(cx, ybot, w, h, wing, front=True, lights=True):
    """Wheelhouse with window band and bridge wings out to +-wing from centre."""
    o = [f'<rect x="{f(cx-wing)}" y="{f(ybot-h*.42)}" width="{f(2*wing)}" height="{f(h*.42)}" fill="{HOUSE}" {S} stroke-width="1.2"></rect>',
         f'<rect x="{f(cx-w/2)}" y="{f(ybot-h)}" width="{f(w)}" height="{f(h)}" fill="{HOUSE}" {S} stroke-width="1.2"></rect>',
         f'<rect x="{f(cx-w/2-2)}" y="{f(ybot-h-4)}" width="{f(w+4)}" height="5" fill="{GREY}"></rect>']
    if front:
        o.append(f'<path d="M{f(cx-w/2+4)} {f(ybot-h+5)} H{f(cx+w/2-4)} L{f(cx+w/2-6)} {f(ybot-h*.5)} H{f(cx-w/2+6)} Z" fill="{N}"></path>')
        o.append(''.join(f'<line x1="{f(x)}" y1="{f(ybot-h+5)}" x2="{f(x)}" y2="{f(ybot-h*.5)}" stroke="#F3F0E8" stroke-width="1"></line>' for x in frange(cx-w/2+16, cx+w/2-16, 16)))
    else:
        o.append(''.join(f'<rect x="{f(x-5)}" y="{f(ybot-h+6)}" width="10" height="{f(h*.3)}" fill="{N}"></rect>' for x in frange(cx-w/2+14, cx+w/2-14, 22)))
    if lights:
        if front:
            o.append(f'<circle cx="{f(cx-wing+3)}" cy="{f(ybot-h*.42-3)}" r="3.4" fill="#3FA36B" {S} stroke-width=".8"></circle>'
                     f'<circle cx="{f(cx+wing-3)}" cy="{f(ybot-h*.42-3)}" r="3.4" fill="#D0453A" {S} stroke-width=".8"></circle>')
    return ''.join(o)


def funnel(cx, ybot, w, h, band='#B8441A', top=N, pipes=2):
    o = [f'<path d="M{f(cx-w/2)} {f(ybot)} L{f(cx-w*.42)} {f(ybot-h)} L{f(cx+w*.42)} {f(ybot-h)} L{f(cx+w/2)} {f(ybot)} Z" fill="{HOUSE}" {S} stroke-width="1.2"></path>',
         f'<path d="M{f(cx-w*.455)} {f(ybot-h*.62)} L{f(cx-w*.43)} {f(ybot-h*.82)} L{f(cx+w*.43)} {f(ybot-h*.82)} L{f(cx+w*.455)} {f(ybot-h*.62)} Z" fill="{band}"></path>',
         f'<rect x="{f(cx-w*.42)}" y="{f(ybot-h)}" width="{f(w*.84)}" height="{f(h*.12)}" fill="{top}"></rect>']
    for i in range(pipes):
        px = cx - w*.25 + (w*.5) * (i / max(1, pipes-1) if pipes > 1 else .5)
        o.append(f'<rect x="{f(px-3)}" y="{f(ybot-h-9)}" width="6" height="10" fill="{GREY}" {S} stroke-width=".8"></rect>')
        for j in range(3):   # exhaust: puffs rise, swell and fade
            o.append(f'<circle class="sk-smoke" style="transform-origin: {f(px)}px {f(ybot-h-12)}px; animation-delay: -{(j * 1.2 + i * .5):.1f}s" cx="{f(px)}" cy="{f(ybot-h-12)}" r="4" fill="#C9CFD2" pointer-events="none"></circle>')
    return ''.join(o)


def mast(cx, ybot, ytop, cross=0, radar=True, light=True):
    o = [f'<path d="M{f(cx-3)} {f(ybot)} L{f(cx-1.6)} {f(ytop)} H{f(cx+1.6)} L{f(cx+3)} {f(ybot)} Z" fill="{GREY}" {S} stroke-width=".8"></path>']
    if cross:
        cy = ytop + (ybot - ytop) * .38
        o.append(f'<rect x="{f(cx-cross)}" y="{f(cy)}" width="{f(2*cross)}" height="4" fill="{GREY}" {S} stroke-width=".8"></rect>')
        o.append(f'<path d="M{f(cx-cross*.7)} {f(cy+4)} L{cx} {f(cy+16)} L{f(cx+cross*.7)} {f(cy+4)}" fill="none" stroke="{GREY}" stroke-width="1.2"></path>')
        if radar:
            for sx in (cx - cross + 8, cx + cross - 8):
                o.append(f'<rect x="{f(sx-2)}" y="{f(cy-6)}" width="4" height="6" fill="{GREY}"></rect>'
                         f'<rect x="{f(sx-13)}" y="{f(cy-10)}" width="26" height="4" rx="2" fill="#F3F0E8" {S} stroke-width=".8"></rect>')
    if light:
        o.append(f'<circle cx="{cx}" cy="{f(ytop-2)}" r="3" fill="#FFF6C9" {S} stroke-width=".8"></circle>')
    return ''.join(o)


def dome(cx, ybot, r):
    return (f'<rect x="{f(cx-2)}" y="{f(ybot-6)}" width="4" height="6" fill="{GREY}"></rect>'
            f'<path d="M{f(cx-r)} {f(ybot-6)} A{f(r)} {f(r)} 0 0 1 {f(cx+r)} {f(ybot-6)} Z" fill="#FFFFFF" {S} stroke-width="1"></path>')


def containers(cx, ybot, rows, tiers, cw, ch, palette=('#B8441A', '#4E6E84', '#C9A34E', '#6E8796', '#A9886A', '#7D8F9A', '#2F5468'), seed=3):
    o = []
    x0 = cx - rows * cw / 2
    for t in range(tiers):
        for r in range(rows):
            c = palette[(r * 3 + t * 5 + seed) % len(palette)]
            x, y = x0 + r * cw, ybot - (t + 1) * ch
            o.append(f'<rect x="{f(x+.6)}" y="{f(y+.6)}" width="{f(cw-1.2)}" height="{f(ch-1.2)}" fill="{c}" {S} stroke-width=".8"></rect>'
                     f'<path d="M{f(x+cw*.5)} {f(y+2)} V{f(y+ch-2)}" stroke="#0B2233" stroke-opacity=".5" stroke-width=".7"></path>'
                     f'<path d="M{f(x+cw*.3)} {f(y+3)} V{f(y+ch-3)} M{f(x+cw*.7)} {f(y+3)} V{f(y+ch-3)}" stroke="#FFFFFF" stroke-opacity=".35" stroke-width=".7"></path>')
    return ''.join(o)


# ---------------- stern ----------------
def transom(cx, yd, ylow, half, name=None, port=None, color=HULL):
    o = [f'<path d="M{f(cx-half*.94)} {f(yd)} H{f(cx+half*.94)} L{f(cx+half*.82)} {f(ylow)} Q{cx} {f(ylow+8)} {f(cx-half*.82)} {f(ylow)} Z" fill="#FFFFFF" fill-opacity=".08" stroke="#0B2233" stroke-opacity=".5" stroke-width="1"></path>']
    # stern light: steady white, glowing
    o.append(f'<circle class="sk-eh" cx="{cx}" cy="{f(yd+4)}" r="7" fill="#FFF6C9" fill-opacity=".4" pointer-events="none"></circle>'
             f'<circle cx="{cx}" cy="{f(yd+4)}" r="2.4" fill="#FFF6C9" stroke="#0B2233" stroke-width=".7"></circle>')
    if name:
        o.append(f'<text x="{cx}" y="{f(yd+(ylow-yd)*.45)}" text-anchor="middle" fill="#F3F0E8" font-family="Archivo, sans-serif" font-weight="800" font-size="13" letter-spacing="2.5">{name}</text>')
    if port:
        o.append(f'<text x="{cx}" y="{f(yd+(ylow-yd)*.45+14)}" text-anchor="middle" fill="#F3F0E8" fill-opacity=".85" font-family="Archivo, sans-serif" font-weight="700" font-size="9" letter-spacing="2">{port}</text>')
    return ''.join(o)


def prop_end(cx, cy, r, blades=4, rot=20):
    o = [f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="#0B2233" fill-opacity=".18"></circle>']
    for i in range(blades):
        a = rot + i * 360 / blades
        o.append(f'<ellipse cx="{f(cx)}" cy="{f(cy-r*.5)}" rx="{f(r*.3)}" ry="{f(r*.5)}" fill="#C9A34E" stroke="#7A5E22" stroke-width=".9" transform="rotate({f(a)} {f(cx)} {f(cy)})"></ellipse>')
    o.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r*.2)}" fill="{LGREY}" {S} stroke-width=".9"></circle>')
    return ''.join(o)


def nozzle_end(cx, cy, r):
    return (f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r+4)}" fill="none" stroke="#0B2233" stroke-width="9"></circle>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r+4)}" fill="none" stroke="#6F7F89" stroke-width="6"></circle>')


def rudder_end(cx, ytop, ybot, w=8):
    return (f'<rect x="{f(cx-w/2)}" y="{f(ytop)}" width="{f(w)}" height="{f(ybot-ytop)}" rx="{f(w/2)}" fill="#3B4650" {S} stroke-width="1"></rect>'
            f'<rect x="{f(cx-1.2)}" y="{f(ytop-6)}" width="2.4" height="8" fill="{GREY}"></rect>')


def lifeboat_end(cx, ytop, w, davit=1):
    """Enclosed lifeboat seen from the end (stern or bow on): rounded orange canopy over a white hull,
    hanging from a davit arm that leans outboard (davit = -1 left side, 1 right side)."""
    h = w * .9
    o = []
    if davit:
        ax = cx - davit * w * .55
        o.append(f'<path d="M{f(ax)} {f(ytop+h+6)} L{f(ax)} {f(ytop-8)} Q{f(ax)} {f(ytop-16)} {f(cx)} {f(ytop-14)}" fill="none" stroke="{GREY}" stroke-width="3" stroke-linecap="round"></path>'
                 f'<line x1="{f(cx)}" y1="{f(ytop-14)}" x2="{f(cx)}" y2="{f(ytop)}" stroke="#0B2233" stroke-width=".8"></line>')
    o.append(f'<path d="M{f(cx-w/2)} {f(ytop+h*.55)} Q{f(cx-w/2)} {f(ytop+h)} {f(cx)} {f(ytop+h)} Q{f(cx+w/2)} {f(ytop+h)} {f(cx+w/2)} {f(ytop+h*.55)} Z" fill="#F3F0E8" {S} stroke-width=".9"></path>'
             f'<path d="M{f(cx-w/2)} {f(ytop+h*.56)} Q{f(cx-w/2)} {f(ytop)} {f(cx)} {f(ytop)} Q{f(cx+w/2)} {f(ytop)} {f(cx+w/2)} {f(ytop+h*.56)} Z" fill="#E07B2A" {S} stroke-width=".9"></path>'
             f'<rect x="{f(cx-w*.18)}" y="{f(ytop+h*.18)}" width="{f(w*.36)}" height="{f(h*.16)}" rx="1.5" fill="#1C3A4F"></rect>'
             f'<path d="M{f(cx-w/2)} {f(ytop+h*.62)} H{f(cx+w/2)}" stroke="#0B2233" stroke-width="1.4"></path>')
    return ''.join(o)


def rib_end(cx, ytop, w):
    h = w * .55
    return (f'<path d="M{f(cx-w*.32)} {f(ytop+h*.55)} L{f(cx)} {f(ytop+h)} L{f(cx+w*.32)} {f(ytop+h*.55)} Z" fill="#6F7F89" {S} stroke-width=".8"></path>'
            f'<circle cx="{f(cx-w*.34)}" cy="{f(ytop+h*.5)}" r="{f(w*.17)}" fill="#E07B2A" {S} stroke-width=".8"></circle>'
            f'<circle cx="{f(cx+w*.34)}" cy="{f(ytop+h*.5)}" r="{f(w*.17)}" fill="#E07B2A" {S} stroke-width=".8"></circle>'
            f'<path d="M{f(cx-w*.12)} {f(ytop+h*.35)} L{f(cx-w*.08)} {f(ytop)} H{f(cx+w*.08)} L{f(cx+w*.12)} {f(ytop+h*.35)} Z" fill="#C6BFAF" {S} stroke-width=".8"></path>')


def foam_bow(cx, wl, half):
    return (f'<g class="sk-bow" style="transform-origin:{cx}px {wl}px" pointer-events="none">'
            f'<path d="M{cx-4} {wl+2} Q{cx-14} {wl-14} {cx-30} {wl-6} Q{cx-50} {wl-2} {cx-74} {wl+2} Q{cx-40} {wl+5} {cx-4} {wl+4} Z" fill="#FFFFFF" opacity=".9"></path>'
            f'<path d="M{cx+4} {wl+2} Q{cx+14} {wl-14} {cx+30} {wl-6} Q{cx+50} {wl-2} {cx+74} {wl+2} Q{cx+40} {wl+5} {cx+4} {wl+4} Z" fill="#FFFFFF" opacity=".9"></path>'
            f'<g fill="#FFFFFF"><circle cx="{cx-20}" cy="{wl-16}" r="1.8"></circle><circle cx="{cx+22}" cy="{wl-15}" r="1.6"></circle><circle cx="{cx-34}" cy="{wl-11}" r="1.2"></circle><circle cx="{cx+36}" cy="{wl-10}" r="1.2"></circle></g></g>')


def foam_stern(cx, wl, half):
    return (f'<g class="sk-bow" style="transform-origin:{cx}px {wl}px" pointer-events="none">'
            f'<path d="M{f(cx-half*.9)} {wl+2} Q{f(cx-half*.5)} {wl-7} {cx} {wl-4} Q{f(cx+half*.5)} {wl-7} {f(cx+half*.9)} {wl+2} Q{cx} {wl+6} {f(cx-half*.9)} {wl+2} Z" fill="#FFFFFF" opacity=".85"></path>'
            f'<g fill="#FFFFFF"><circle cx="{f(cx-half*.3)}" cy="{wl-10}" r="1.8"></circle><circle cx="{f(cx+half*.25)}" cy="{wl-11}" r="1.6"></circle><circle cx="{cx}" cy="{wl-13}" r="1.2"></circle></g></g>')
