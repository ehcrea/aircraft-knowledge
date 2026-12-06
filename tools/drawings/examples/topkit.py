"""Toolkit for top (plan) views, 1000x340, bow to the right.

Lengthwise (x) positions follow the side view, so a part sits at the same x in both
drawings. Across the ship, y = CY is the centreline; port is up, starboard is down.
Parts that are below deck or under water are drawn dashed.
"""
import math

N = '#0B2233'
HULL = '#1C3A4F'
DECK = '#A9B3B6'
DECK2 = '#97A3A7'
HOUSE = '#F3F0E8'
ROOF = '#E2DCCD'
GREY = '#4A5A66'
LGREY = '#8E9CA5'
RED = '#B8441A'
ORANGE = '#E07A2E'
YELLOW = '#E2B13C'
GREEN = '#5E7F6A'
WOOD = '#B08D57'
HATCH = '#5B7380'
BOX = ['#B8441A', '#2F6E92', '#C9A34E', '#4A7A5C', '#8E9CA5', '#7A2E1F', '#2F6E92', '#C9A34E']
CY = 186


def f(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


def S(w=1.5, c=N):
    return f'stroke="{c}" stroke-width="{f(w)}"'


class Top:
    def __init__(self, key, side, cy=CY, badge='tl'):
        self.k, self.side, self.cy, self.badge_at = key, side, cy, badge
        self.parts, self.spots, self.hulls, self.wakes = [], [], [], []
        self.lit, self.ncrane = False, 0
        self.ext = []   # hull extents (top, bottom), for placing balloons on the water
        self.force = []  # parts whose balloon would hide the drawing (the H on a helideck): always on a leader

    # ---------- helpers ----------
    def X(self, n):
        """x and width of part n in the side view."""
        for z in self.side:
            if z[0] == n:
                return z[1], z[3]
        raise KeyError(f'{self.k}: no side spot {n}')

    def add(self, *svg):
        self.parts.extend(svg)

    def spot(self, n, x, y, w, h, dot=None):
        if n is None:
            return
        d = list(dot) if dot else [round(x + w / 2), round(y + h / 2)]
        self.spots.append([n, round(x), round(y), round(w), round(h), None, [round(d[0]), round(d[1])]])

    # ---------- hull ----------
    def hull_d(self, x0, x1, hb, bow='ship', stern='transom', cy=None, bowlen=None):
        c = self.cy if cy is None else cy
        L = x1 - x0
        if bow == 'box':
            r = min(14, hb * .3)
            return (f'M{f(x0+r)} {f(c-hb)} H{f(x1-r)} Q{f(x1)} {f(c-hb)} {f(x1)} {f(c-hb+r)} V{f(c+hb-r)} Q{f(x1)} {f(c+hb)} {f(x1-r)} {f(c+hb)} '
                    f'H{f(x0+r)} Q{f(x0)} {f(c+hb)} {f(x0)} {f(c+hb-r)} V{f(c-hb+r)} Q{f(x0)} {f(c-hb)} {f(x0+r)} {f(c-hb)} Z')
        bl = bowlen or L * {'ship': .2, 'fine': .3, 'round': .28, 'blunt': .1, 'sub': .12, 'pointed': .4}[bow]
        xb = x1 - bl
        # stern
        if stern == 'transom':
            hs, sl = hb * .82, L * .06
            st_top = f'M{f(x0)} {f(c-hs)} C{f(x0+sl*.3)} {f(c-hb)} {f(x0+sl*.6)} {f(c-hb)} {f(x0+sl)} {f(c-hb)}'
            st_bot = f'L{f(x0+sl)} {f(c+hb)} C{f(x0+sl*.6)} {f(c+hb)} {f(x0+sl*.3)} {f(c+hb)} {f(x0)} {f(c+hs)} Z'
        elif stern == 'square':
            r = 8
            st_top = f'M{f(x0)} {f(c-hb+r)} Q{f(x0)} {f(c-hb)} {f(x0+r)} {f(c-hb)}'
            st_bot = f'L{f(x0+r)} {f(c+hb)} Q{f(x0)} {f(c+hb)} {f(x0)} {f(c+hb-r)} Z'
        elif stern == 'sub':
            sl = L * .3
            st_top = f'M{f(x0)} {f(c)} C{f(x0+sl*.25)} {f(c-hb*.35)} {f(x0+sl*.6)} {f(c-hb)} {f(x0+sl)} {f(c-hb)}'
            st_bot = f'L{f(x0+sl)} {f(c+hb)} C{f(x0+sl*.6)} {f(c+hb)} {f(x0+sl*.25)} {f(c+hb*.35)} {f(x0)} {f(c)} Z'
        else:  # round
            sl = L * .14
            st_top = f'M{f(x0)} {f(c)} C{f(x0)} {f(c-hb*.75)} {f(x0+sl*.35)} {f(c-hb)} {f(x0+sl)} {f(c-hb)}'
            st_bot = f'L{f(x0+sl)} {f(c+hb)} C{f(x0+sl*.35)} {f(c+hb)} {f(x0)} {f(c+hb*.75)} {f(x0)} {f(c)} Z'
        if bow == 'blunt':
            tip = (f'L{f(xb)} {f(c-hb)} C{f(x1)} {f(c-hb)} {f(x1)} {f(c-hb*.6)} {f(x1)} {f(c)} '
                   f'C{f(x1)} {f(c+hb*.6)} {f(x1)} {f(c+hb)} {f(xb)} {f(c+hb)} ')
        elif bow == 'round':
            tip = (f'L{f(xb)} {f(c-hb)} C{f(xb+bl*.75)} {f(c-hb)} {f(x1)} {f(c-hb*.5)} {f(x1)} {f(c)} '
                   f'C{f(x1)} {f(c+hb*.5)} {f(xb+bl*.75)} {f(c+hb)} {f(xb)} {f(c+hb)} ')
        elif bow == 'sub':
            tip = (f'L{f(xb)} {f(c-hb)} C{f(xb+bl*.7)} {f(c-hb)} {f(x1)} {f(c-hb*.55)} {f(x1)} {f(c)} '
                   f'C{f(x1)} {f(c+hb*.55)} {f(xb+bl*.7)} {f(c+hb)} {f(xb)} {f(c+hb)} ')
        else:  # ship, fine, pointed
            tip = (f'L{f(xb)} {f(c-hb)} C{f(xb+bl*.55)} {f(c-hb)} {f(x1-bl*.08)} {f(c-hb*.32)} {f(x1)} {f(c)} '
                   f'C{f(x1-bl*.08)} {f(c+hb*.32)} {f(xb+bl*.55)} {f(c+hb)} {f(xb)} {f(c+hb)} ')
        return st_top + tip + st_bot

    def hull(self, x0, x1, hb, bow='ship', stern='transom', cy=None, n=None, wake=True, bowlen=None, deck=DECK, rail=4):
        c = self.cy if cy is None else cy
        d = self.hull_d(x0, x1, hb, bow, stern, c, bowlen)
        self.hulls.append(d)
        self.ext.append((c - hb, c + hb))
        if wake:
            self.wakes.append((x0, c, hb))
        di = self.hull_d(x0 + rail, x1 - rail * 1.6, hb - rail, bow, stern, c, (bowlen - rail) if bowlen else None)
        self.add(f'<path d="{d}" fill="{HULL}" {S(2)}></path>',
                 f'<path d="{di}" fill="{deck}"></path>',
                 f'<path d="{di}" fill="url(#pl{self.k})" opacity=".6"></path>')
        self.spot(n, x0, c - hb, x1 - x0, 2 * hb)
        return d

    # ---------- deck items ----------
    def rect(self, x, y, w, h, fill=HOUSE, n=None, rx=2, sw=1.5, dot=None, extra=''):
        self.add(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="{fill}" {S(sw)}{extra}></rect>')
        self.spot(n, x, y, w, h, dot)

    def crect(self, x, w, hw, fill=HOUSE, n=None, rx=3, sw=1.5, dot=None, cy=None):
        c = self.cy if cy is None else cy
        self.rect(x, c - hw, w, 2 * hw, fill, n, rx, sw, dot)

    def house(self, x, w, hw, n=None, tiers=2, front=True, dot=None, cy=None, wings=None, fill=HOUSE):
        """A deckhouse seen from above: stepped decks, windows on the forward edge."""
        c = self.cy if cy is None else cy
        if wings:
            self.add(f'<rect x="{f(x+w-14)}" y="{f(c-wings)}" width="12" height="{f(2*wings)}" fill="{HOUSE}" {S(1.2)}></rect>')
        self.add(f'<rect x="{f(x)}" y="{f(c-hw)}" width="{f(w)}" height="{f(2*hw)}" rx="3" fill="{fill}" {S(1.6)}></rect>')
        for i in range(1, tiers):
            ix, iy = 6 * i, 5 * i
            if w - 2 * ix > 8 and hw - iy > 4:
                self.add(f'<rect x="{f(x+ix)}" y="{f(c-hw+iy)}" width="{f(w-2*ix)}" height="{f(2*hw-2*iy)}" rx="2" fill="{ROOF if i % 2 else fill}" {S(1)}></rect>')
        if front:
            self.add(f'<path d="M{f(x+w-3)} {f(c-hw+4)} V{f(c+hw-4)}" stroke="{N}" stroke-width="3"></path>')
            if not self.lit:
                self.lit = True
                lx, ly = (x + w - 8, wings - 4) if wings else (x + w - 5, hw - 4)
                self.light(lx, c - ly, '#FF5A4E', 'side')
                self.light(lx, c + ly, '#4BE08A', 'side')
        self.spot(n, x, c - hw, w, 2 * hw, dot)

    def light(self, cx, cy, color, kind='side', r=3.2):
        """A navigation light: a glowing halo and a bright core (animated by CSS)."""
        self.add(f'<g class="sk-tl {kind}" pointer-events="none"><circle class="sk-halo" cx="{f(cx)}" cy="{f(cy)}" r="{f(r*3)}" fill="{color}" fill-opacity=".35"></circle>'
                 f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{color}" stroke="{N}" stroke-width=".8"></circle></g>')

    def hatches(self, x, w, hw, count=1, n=None, fill=HATCH, gap=8, dot=None, cy=None):
        c = self.cy if cy is None else cy
        hwid = (w - gap * (count - 1)) / count
        for i in range(count):
            hx = x + i * (hwid + gap)
            ribs = ' '.join(f'M{f(hx+j*hwid/5)} {f(c-hw)} V{f(c+hw)}' for j in range(1, 5))
            self.add(f'<rect x="{f(hx)}" y="{f(c-hw)}" width="{f(hwid)}" height="{f(2*hw)}" rx="2" fill="{fill}" {S(1.4)}></rect>'
                     f'<path d="{ribs} M{f(hx)} {f(c)} H{f(hx+hwid)}" stroke="{N}" stroke-opacity=".45" stroke-width="1"></path>')
        self.spot(n, x, c - hw, w, 2 * hw, dot)

    def boxes(self, x, w, hw, bays, rows, n=None, seed=0, dot=None, cy=None):
        """Containers seen from above: bays along, rows across."""
        c = self.cy if cy is None else cy
        bw, rh = w / bays, 2 * hw / rows
        o = []
        for i in range(bays):
            for j in range(rows):
                col = BOX[(i * 3 + j * 5 + seed) % len(BOX)]
                o.append(f'<rect x="{f(x+i*bw+1)}" y="{f(c-hw+j*rh+.6)}" width="{f(bw-2)}" height="{f(rh-1.2)}" fill="{col}" {S(.8)}></rect>')
        self.add(''.join(o))
        self.spot(n, x, c - hw, w, 2 * hw, dot)

    def hidden(self, x, y, w, h, n=None, rx=3, dot=None, shape='rect'):
        """Below deck or under water: a dashed outline."""
        st = 'fill="#F3F0E8" fill-opacity=".12" stroke="#F3F0E8" stroke-width="1.8" stroke-dasharray="6 4"'
        if shape == 'ellipse':
            self.add(f'<ellipse cx="{f(x+w/2)}" cy="{f(y+h/2)}" rx="{f(w/2)}" ry="{f(h/2)}" {st}></ellipse>')
        else:
            self.add(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" {st}></rect>')
        self.spot(n, x, y, w, h, dot)

    def chidden(self, x, w, hw, n=None, dot=None, cy=None, shape='rect'):
        c = self.cy if cy is None else cy
        self.hidden(x, c - hw, w, 2 * hw, n, dot=dot, shape=shape)

    def hline(self, x, hw, n=None, dot=None, cy=None, w=10):
        """A transverse bulkhead, below deck: dashed line across the ship."""
        c = self.cy if cy is None else cy
        self.add(f'<path d="M{f(x)} {f(c-hw)} V{f(c+hw)}" stroke="#F3F0E8" stroke-width="2.4" stroke-dasharray="6 4"></path>')
        self.spot(n, x - w / 2, c - hw, w, 2 * hw, dot)

    def prop(self, x, cy=None, r=14, n=None, twin=0, dot=None):
        """Propeller(s) under the stern, dashed: seen from above a blade disc is a thin shape."""
        c = self.cy if cy is None else cy
        ys = [c] if not twin else [c - twin, c + twin]
        for y in ys:
            self.add(f'<path d="M{f(x)} {f(y-r)} Q{f(x+7)} {f(y)} {f(x)} {f(y+r)} Q{f(x-7)} {f(y)} {f(x)} {f(y-r)} Z" fill="#C9A34E" fill-opacity=".35" stroke="#F3F0E8" stroke-width="1.6" stroke-dasharray="4 3" class="sk-tprop"></path>')
        y0, y1 = min(ys) - r, max(ys) + r
        self.spot(n, x - 10, y0, 20, y1 - y0, dot)

    def rudder(self, x, w=30, cy=None, n=None, twin=0, dot=None):
        c = self.cy if cy is None else cy
        ys = [c] if not twin else [c - twin, c + twin]
        for y in ys:
            self.add(f'<path d="M{f(x)} {f(y)} H{f(x+w)}" stroke="#F3F0E8" stroke-width="5" stroke-linecap="round" stroke-dasharray="7 4"></path>')
        y0, y1 = min(ys) - 8, max(ys) + 8
        self.spot(n, x, y0, w, y1 - y0, dot)

    def tunnel(self, x, hw, n=None, cy=None, dot=None, w=22):
        """A transverse thruster tunnel, under water."""
        c = self.cy if cy is None else cy
        self.add(f'<rect x="{f(x-w/2)}" y="{f(c-hw)}" width="{f(w)}" height="{f(2*hw)}" fill="#F3F0E8" fill-opacity=".1" stroke="#F3F0E8" stroke-width="1.6" stroke-dasharray="5 3"></rect>'
                 f'<circle cx="{f(x)}" cy="{f(c)}" r="{f(w*.38)}" fill="none" stroke="#F3F0E8" stroke-width="1.6" stroke-dasharray="4 3"></circle>')
        self.spot(n, x - w / 2 - 4, c - hw, w + 8, 2 * hw, dot)

    def bulb(self, x1, cy=None, n=None, l=46, hw=14, dot=None):
        """Bulbous bow: under water, ahead of the stem."""
        c = self.cy if cy is None else cy
        self.add(f'<path d="M{f(x1-l)} {f(c-hw)} H{f(x1-hw)} A{f(hw)} {f(hw)} 0 0 1 {f(x1-hw)} {f(c+hw)} H{f(x1-l)}" fill="#F3F0E8" fill-opacity=".12" stroke="#F3F0E8" stroke-width="1.8" stroke-dasharray="5 3"></path>')
        self.spot(n, x1 - l, c - hw, l, 2 * hw, dot)

    def circ(self, cx, cy, r, fill=LGREY, n=None, sw=1.5, dot=None):
        self.add(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}" {S(sw)}></circle>')
        self.spot(n, cx - r, cy - r, 2 * r, 2 * r, dot)

    def heli(self, cx, cy, r, n=None, dot=None, square=False):
        if square:
            self.add(f'<rect x="{f(cx-r)}" y="{f(cy-r)}" width="{f(2*r)}" height="{f(2*r)}" rx="4" fill="{GREEN}" {S(1.6)}></rect>')
        else:
            self.add(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{GREEN}" {S(1.6)}></circle>')
        for i in range(8):
            q = math.radians(i * 45 + 22.5)
            d = r * .88
            self.add(f'<circle class="sk-hl" style="animation-delay: {i*.15:.2f}s" cx="{f(cx+d*math.cos(q))}" cy="{f(cy+d*math.sin(q))}" r="1.8" fill="#7CF0A4" pointer-events="none"></circle>')
        if n is not None:
            self.force.append(n)
        rr = r * .62
        self.add(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(rr)}" fill="none" stroke="{YELLOW}" stroke-width="{f(max(2, r*.08))}"></circle>'
                 f'<text x="{f(cx)}" y="{f(cy+rr*.42)}" text-anchor="middle" font-family="Archivo, sans-serif" font-weight="800" font-size="{f(rr*1.15)}" fill="#F3F0E8">H</text>')
        self.spot(n, cx - r, cy - r, 2 * r, 2 * r, dot)

    def crane(self, cx, cy, ang, length, n=None, r=9, w=6, fill=YELLOW, dot=None, lattice=False):
        """Pedestal crane from above: round pedestal, boom at angle ang (degrees, 0 = towards the bow)."""
        a = math.radians(ang)
        ex, ey = cx + length * math.cos(a), cy + length * math.sin(a)
        self.ncrane += 1
        k = self.ncrane
        self.add(f'<g class="sk-slew{" rev" if k % 2 == 0 else ""}" style="transform-origin: {f(cx)}px {f(cy)}px; animation-delay: -{(k * 2.3) % 9:.1f}s">')
        if lattice:
            px, py = -math.sin(a) * w / 2, math.cos(a) * w / 2
            self.add(f'<path d="M{f(cx+px)} {f(cy+py)} L{f(ex)} {f(ey)} L{f(cx-px)} {f(cy-py)}" fill="none" stroke="{N}" stroke-width="1.6"></path>'
                     f'<path d="M{f(cx)} {f(cy)} L{f(ex)} {f(ey)}" stroke="{fill}" stroke-width="{f(w*.6)}" stroke-linecap="round"></path>')
        else:
            self.add(f'<path d="M{f(cx)} {f(cy)} L{f(ex)} {f(ey)}" stroke="{N}" stroke-width="{f(w+3)}" stroke-linecap="round"></path>'
                     f'<path d="M{f(cx)} {f(cy)} L{f(ex)} {f(ey)}" stroke="{fill}" stroke-width="{f(w)}" stroke-linecap="round"></path>')
        self.add(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}" {S(1.5)}></circle><rect x="{f(cx-r*.55)}" y="{f(cy-r*.4)}" width="{f(r*1.1)}" height="{f(r*.8)}" fill="{HOUSE}" {S(.8)}></rect></g>')
        x0, x1 = min(cx - r, ex - w), max(cx + r, ex + w)
        y0, y1 = min(cy - r, ey - w), max(cy + r, ey + w)
        self.spot(n, x0, y0, x1 - x0, y1 - y0, dot or [cx, cy])

    def boats(self, x, w, hw, n=None, count=1, fill=ORANGE, cy=None, sides='both', dot=None):
        """Lifeboats/rafts on both sides at the ship's edge."""
        c = self.cy if cy is None else cy
        bw = w / count
        ys = []
        if sides in ('both', 'port'):
            ys.append(c - hw)
        if sides in ('both', 'stbd'):
            ys.append(c + hw - 12)
        for y in ys:
            for i in range(count):
                bx = x + i * bw + 2
                self.add(f'<rect x="{f(bx)}" y="{f(y)}" width="{f(bw-4)}" height="12" rx="6" fill="{fill}" {S(1.2)}></rect>'
                         f'<rect x="{f(bx+bw*.2)}" y="{f(y+3.5)}" width="{f(bw*.45)}" height="5" rx="2" fill="#F3F0E8" fill-opacity=".8"></rect>')
        y0 = min(ys)
        self.spot(n, x, y0, w, max(ys) + 12 - y0, dot or [x + w / 2, min(ys) + 6])

    def funnel(self, x, w, hw, n=None, cy=None, dot=None, fill=RED):
        c = self.cy if cy is None else cy
        self.add(f'<rect x="{f(x)}" y="{f(c-hw)}" width="{f(w)}" height="{f(2*hw)}" rx="{f(min(w, 2*hw)*.4)}" fill="{fill}" {S(1.5)}></rect>'
                 f'<rect x="{f(x+w*.25)}" y="{f(c-hw*.5)}" width="{f(w*.5)}" height="{f(hw)}" rx="2" fill="#0B2233"></rect>')
        self.spot(n, x, c - hw, w, 2 * hw, dot)

    def mast(self, cx, hw, n=None, cy=None, dot=None, r=4):
        """A mast from above: a post with a yard across."""
        c = self.cy if cy is None else cy
        self.add(f'<path d="M{f(cx)} {f(c-hw)} V{f(c+hw)}" stroke="{N}" stroke-width="3"></path><circle cx="{f(cx)}" cy="{f(c)}" r="{f(r)}" fill="{GREY}" {S(1.2)}></circle>')
        self.light(cx, c, '#FFF6D8', 'mast', r=2.6)
        self.spot(n, cx - 8, c - hw, 16, 2 * hw, dot)

    def radar(self, cx, cy, l=26, n=None, dot=None, ang=12):
        a = math.radians(ang)
        dx, dy = l / 2 * math.cos(a), l / 2 * math.sin(a)
        self.add(f'<g class="sk-tradar" style="transform-origin: {f(cx)}px {f(cy)}px"><path d="M{f(cx-dx)} {f(cy-dy)} L{f(cx+dx)} {f(cy+dy)}" stroke="{N}" stroke-width="5" stroke-linecap="round"></path>'
                 f'<path d="M{f(cx-dx)} {f(cy-dy)} L{f(cx+dx)} {f(cy+dy)}" stroke="{HOUSE}" stroke-width="2" stroke-linecap="round"></path></g><circle cx="{f(cx)}" cy="{f(cy)}" r="3" fill="{N}"></circle>')
        self.spot(n, cx - l / 2, cy - 8, l, 16, dot)

    def winch(self, x, w, hw, n=None, cy=None, dot=None, drums=2):
        c = self.cy if cy is None else cy
        self.add(f'<rect x="{f(x)}" y="{f(c-hw)}" width="{f(w)}" height="{f(2*hw)}" rx="2" fill="{GREY}" {S(1.4)}></rect>')
        dh = (2 * hw - 6) / drums
        for i in range(drums):
            yy = c - hw + 3 + i * dh
            self.add(f'<rect x="{f(x+3)}" y="{f(yy+1)}" width="{f(w-6)}" height="{f(dh-2)}" rx="{f(min(w-6, dh-2)/2)}" fill="{LGREY}" {S(1)}></rect>'
                     f'<path d="M{f(x+6)} {f(yy+dh/2)} H{f(x+w-6)}" stroke="#C9A34E" stroke-width="1.4"></path>')
        self.spot(n, x, c - hw, w, 2 * hw, dot)

    def pipes(self, x, w, ys, n=None, color='#C9A34E', sw=3, dot=None, hit=10):
        for y in ys:
            self.add(f'<path d="M{f(x)} {f(y)} H{f(x+w)}" stroke="{N}" stroke-width="{f(sw+2)}"></path><path d="M{f(x)} {f(y)} H{f(x+w)}" stroke="{color}" stroke-width="{f(sw)}"></path>')
        y0, y1 = min(ys) - hit / 2, max(ys) + hit / 2
        self.spot(n, x, y0, w, y1 - y0, dot)

    def line(self, d, color=N, sw=2, dash=None, extra=''):
        da = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{f(sw)}"{da} stroke-linecap="round"{extra}></path>')

    def lattice(self, x, y, w, h, n=None, dot=None, fill='none'):
        """A lattice leg or tower from above: a square with diagonals."""
        self.add(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{fill}" {S(2.4)}></rect>'
                 f'<path d="M{f(x)} {f(y)} L{f(x+w)} {f(y+h)} M{f(x+w)} {f(y)} L{f(x)} {f(y+h)}" stroke="{N}" stroke-width="1.2"></path>')
        self.spot(n, x, y, w, h, dot)

    def tank(self, cx, cy, r, n=None, dot=None, fill='#E8E2D4'):
        """A cylindrical/spherical tank seen from above, with a little dome."""
        self.add(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}" {S(1.8)}></circle>'
                 f'<circle cx="{f(cx-r*.25)}" cy="{f(cy-r*.25)}" r="{f(r*.55)}" fill="#FFFFFF" fill-opacity=".35"></circle>')
        self.spot(n, cx - r, cy - r, 2 * r, 2 * r, dot)

    # ---------- frame ----------
    def open(self):
        k = self.k
        return (f'<svg class="sk-turn" viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">'
                f'<defs><linearGradient id="tsea{k}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6F93A6"></stop><stop offset="1" stop-color="#3B6276"></stop></linearGradient>'
                f'<pattern id="pl{k}" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M0 39.5 H40 M39.5 0 V40" stroke="#0B2233" stroke-opacity=".12" stroke-width="1" fill="none"></path></pattern></defs>'
                f'<rect x="0" y="0" width="1000" height="340" fill="url(#tsea{k})"></rect>'
                + ''.join(f'<path class="sk-tw" style="animation-delay: -{(x * 7 + y) % 50 / 10:.1f}s" d="M{x} {y} q12 -5 24 0 t24 0" fill="none" stroke="#FFFFFF" stroke-opacity=".22" stroke-width="2" stroke-linecap="round"></path>'
                          for x, y in [(60, 300), (300, 318), (560, 306), (820, 322), (880, 70), (620, 40), (380, 28), (150, 110), (940, 200), (40, 220)]))

    def wake_svg(self):
        o = []
        for x0, c, hb in self.wakes:
            o.append(f'<g class="sk-wake" pointer-events="none" opacity=".75">'
                     f'<path d="M{f(x0)} {f(c-hb*.5)} L{f(max(0, x0-260))} {f(c-hb*.5-90)}" stroke="#FFFFFF" stroke-opacity=".35" stroke-width="3" stroke-dasharray="14 10" fill="none" class="sk-twake"></path>'
                     f'<path d="M{f(x0)} {f(c+hb*.5)} L{f(max(0, x0-260))} {f(c+hb*.5+90)}" stroke="#FFFFFF" stroke-opacity=".35" stroke-width="3" stroke-dasharray="14 10" fill="none" class="sk-twake"></path>'
                     f'<path d="M{f(x0)} {f(c-hb*.2)} Q{f(x0-60)} {f(c)} {f(max(0, x0-140))} {f(c-hb*.1)} M{f(x0)} {f(c+hb*.2)} Q{f(x0-60)} {f(c)} {f(max(0, x0-140))} {f(c+hb*.1)}" stroke="#FFFFFF" stroke-opacity=".45" stroke-width="2.5" fill="none"></path></g>')
        return ''.join(o)

    def badge(self):
        at = self.badge_at
        bx, by = (12, 12) if at == 'tl' else (12, 282) if at == 'bl' else (752, 282)
        sil = (f'<path d="M{bx+14} {by+12} H{bx+80} Q{bx+104} {by+12} {bx+110} {by+23} Q{bx+104} {by+34} {bx+80} {by+34} H{bx+14} Z" fill="{HULL}"></path>'
               f'<rect x="{bx+20}" y="{by+16}" width="16" height="14" fill="{HOUSE}" stroke="{N}" stroke-width=".8"></rect>')
        return ('<g pointer-events="none">'
                f'<rect x="{bx}" y="{by}" width="236" height="46" rx="8" fill="#FFFDF8" fill-opacity=".92" stroke="#B9B09C" stroke-width="1"></rect>'
                f'{sil}'
                f'<text x="{bx+124}" y="{by+19}" fill="#0B2233" font-family="Archivo, sans-serif" font-weight="800" font-size="12" letter-spacing="1.5">TOP VIEW</text>'
                f'<text x="{bx+124}" y="{by+35}" fill="#4A5A66" font-family="Inter, sans-serif" font-size="10">from above, bow to the right</text></g>')

    def sides(self):
        return ('<g font-family="Archivo, sans-serif" font-weight="800" font-size="11" letter-spacing="2" fill="#F3F0E8" fill-opacity=".9" pointer-events="none">'
                '<circle cx="932" cy="20" r="4" fill="#D0453A"></circle><text x="942" y="24">PORT</text>'
                '<circle cx="890" cy="328" r="4" fill="#3FA36B"></circle><text x="900" y="332">STARBOARD</text></g>')

    def svg(self):
        return self.open() + self.wake_svg() + ''.join(self.parts) + self.sides() + self.badge() + '</svg>'
