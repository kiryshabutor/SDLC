"""ЛР6: сводная диаграмма классов (части CD-01, CD-02a–c, CD-03a–b)
в нотации примера задания (uml-diagrams.org): ручная ортогональная
раскладка, белый фон блоков, шрифт Arial.

Состав классов, их членов и связей читается из 1-class.puml (модель);
этот скрипт задаёт только раскладку и проверяет, что набор связей
в раскладке совпадает с моделью.
Запуск: python3 1-class.py out/1-class.svg"""
import math
import os
import re
import sys
from svgkit import Svg, tw, LH, FS

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, '1-class.puml'), encoding='utf-8').read()

# ---------------- модель из 1-class.puml ----------------
CLASSES = {}
for m in re.finditer(r'^(class|enum) "([^"]+)" as (\w+)(?: <<(\w+)>>)? \{\n(.*?)\n\}', SRC, re.S | re.M):
    kind, name, alias, stereo, body = m.groups()
    attrs, ops = [], []
    for raw in body.split('\n'):
        t = raw.strip().replace('​', '')
        static = t.startswith('{method}<u>')
        t = t.replace('{method}<u>', '').replace('</u>', '')
        if kind == 'enum':
            attrs.append((t, False))
        elif static or ('(' in t and (':' not in t or t.index('(') < t.index(':'))):  # «Now: func(): Time» — поле
            ops.append((t, static))
        else:
            attrs.append((t, False))
    CLASSES[alias] = dict(name=name, stereo=stereo, attrs=attrs, ops=ops)

REL_RE = re.compile(r'^(\w+) (?:"([^"]+)" )?(-->|<\|\.\.|\.\.\|>|<\|--|\*--|o--|\.\.>) (?:"([^"]+)" )?(\w+)(?: : (.+))?$')
MODEL = set()
for line in SRC.split('\n'):
    m = REL_RE.match(line.strip())
    if not m:
        continue
    a, ma, op, mb, b, lab = m.groups()
    lab = (lab or '').replace('<<', '«').replace('>>', '»')
    if op == '-->':
        MODEL.add(('assoc', a, b, mb, lab))
    elif op == '<|..':
        MODEL.add(('real', b, a, None, ''))
    elif op == '..|>':
        MODEL.add(('real', a, b, None, ''))
    elif op == '<|--':
        MODEL.add(('gen', b, a, None, ''))
    elif op == '*--':
        MODEL.add(('comp', a, b, mb, lab))
    elif op == 'o--':
        MODEL.add(('aggr', a, b, mb, lab))
    elif op == '..>':
        MODEL.add(('dep', a, b, None, lab))

# ---------------- размеры классов ----------------
PAD = 6           # отступ текста от левой грани
VP = 4            # вертикальный отступ в разделе
HDR1 = VP + LH + VP          # шапка без стереотипа
HDR2 = VP + 2 * LH + VP      # шапка со стереотипом
EMPTY = 12                   # высота пустой секции атрибутов или операций


def size(a):
    c = CLASSES[a]
    rows = [c['name']] + [t for t, _ in c['attrs'] + c['ops']]
    w = max([tw(c['name'], True)] + [tw(t) for t in rows[1:]] +
            ([tw('«%s»' % c['stereo'])] if c['stereo'] else []))
    w = math.ceil((w + 2 * PAD + 6) / 2) * 2
    h = HDR2 if c['stereo'] else HDR1
    for part in (c['attrs'], c['ops']):   # пустая секция всё равно рисуется
        h += 2 * VP + len(part) * LH if part else EMPTY
    return w, h


class Box:
    def __init__(self, a, x, y, w=None):
        self.a = a
        self.w, self.h = size(a)
        if w:
            self.w = w
        self.x, self.y = x, y

    @property
    def r(self): return self.x + self.w

    @property
    def b(self): return self.y + self.h

    @property
    def cx(self): return self.x + self.w / 2

    @property
    def cy(self): return self.y + self.h / 2


s = Svg()


def draw_class(bx):
    c = CLASSES[bx.a]
    x, y, w = bx.x, bx.y, bx.w
    s.rect(x, y, w, bx.h)
    yy = y + VP
    if c['stereo']:
        s.text(x + w / 2, yy + 13, '«%s»' % c['stereo'])
        yy += LH
    s.text(x + w / 2, yy + 13, [(c['name'], True)])
    yy += LH + VP
    for part in (c['attrs'], c['ops']):
        s.line([(x, yy), (x + w, yy)])
        if not part:
            yy += EMPTY
            continue
        yy += VP
        for t, static in part:
            s.text(x + PAD, yy + 13, t, 'start')
            if static:
                s.line([(x + PAD, yy + 15.5), (x + PAD + tw(t), yy + 15.5)])
            yy += LH
        yy += VP


# ---------------- наконечники ----------------
def unit(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1
    return dx / L, dy / L


def open_arrow(tip, frm):
    ux, uy = unit(frm, tip)
    px, py = -uy, ux
    # штрихи 11 под ±30° к линии (развал 60°, СТП 3.2.11)
    a = (tip[0] - 9.5 * ux + 5.5 * px, tip[1] - 9.5 * uy + 5.5 * py)
    b = (tip[0] - 9.5 * ux - 5.5 * px, tip[1] - 9.5 * uy - 5.5 * py)
    s.line([a, tip, b])


def triangle(tip, frm):
    ux, uy = unit(frm, tip)
    px, py = -uy, ux
    a = (tip[0] - 13 * ux + 7 * px, tip[1] - 13 * uy + 7 * py)
    b = (tip[0] - 13 * ux - 7 * px, tip[1] - 13 * uy - 7 * py)
    s.poly([a, tip, b])
    return (tip[0] - 13 * ux, tip[1] - 13 * uy)


def diamond(tip, frm, filled):
    ux, uy = unit(frm, tip)
    px, py = -uy, ux
    m = (tip[0] - 8 * ux, tip[1] - 8 * uy)
    back = (tip[0] - 16 * ux, tip[1] - 16 * uy)
    s.poly([tip, (m[0] + 5 * px, m[1] + 5 * py), back, (m[0] - 5 * px, m[1] - 5 * py)],
           fill='black' if filled else 'white')
    return back


def end_labels(tip, frm, role, mult, flip=False, d=8):
    """Роль и кратность у конца связи, по разные стороны от линии,
    за пределами наконечника (как «~ camera» в примере)."""
    ux, uy = unit(frm, tip)
    if abs(uy) > 0.5:                     # вертикальный последний отрезок
        y = tip[1] - 7 if uy > 0 else tip[1] + 19
        L, R = (role, mult) if not flip else (mult, role)
        if L:
            s.text(tip[0] - d, y, L, 'end')
        if R:
            s.text(tip[0] + d, y, R, 'start')
    else:                                 # горизонтальный
        x = tip[0] - ux * 14
        anc = 'end' if ux > 0 else 'start'
        T, B = (role, mult) if not flip else (mult, role)
        if T:
            s.text(x, tip[1] - 6, T, anc)
        if B:
            s.text(x, tip[1] + 17, B, anc)


DRAWN = set()


def assoc(a, b, pts, flip=False):
    rel = [r for r in MODEL if r[0] == 'assoc' and r[1] == a and r[2] == b][0]
    s.line(pts)
    open_arrow(pts[-1], pts[-2])
    end_labels(pts[-1], pts[-2], rel[4], rel[3], flip)
    DRAWN.add(rel)


def comp(a, b, pts, flip=False, kind='comp'):
    """pts от целого (ромб) к части; kind='aggr' — пустой ромб агрегации."""
    rel = [r for r in MODEL if r[0] == kind and r[1] == a and r[2] == b][0]
    back = diamond(pts[0], pts[1], kind == 'comp')
    s.line([back] + pts[1:])
    end_labels(pts[-1], pts[-2], rel[4], rel[3], flip)
    DRAWN.add(rel)


def real(a, b, pts, kind='real'):
    rel = (kind, a, b, None, '')
    assert rel in MODEL, rel
    base = triangle(pts[-1], pts[-2])
    s.line(pts[:-1] + [base], dash=(kind == 'real'))
    DRAWN.add(rel)


def dep(a, b, pts, lpos, anchor='start'):
    rel = [r for r in MODEL if r[0] == 'dep' and r[1] == a and r[2] == b][0]
    s.line(pts, dash=True)
    open_arrow(pts[-1], pts[-2])
    s.text(lpos[0], lpos[1], rel[4], anchor)
    DRAWN.add(rel)


# ================= РАСКЛАДКА =================
B = {}


def put(a, x, y, w=None):
    B[a] = Box(a, x, y, w)
    return B[a]



def V(x, y1, y2):
    return [(x, y1), (x, y2)]


def H(y, x1, x2):
    return [(x1, y), (x2, y)]


# ---- раскладка по образцу: ряды «обработчик → сценарий → интерфейс хранилища»,
# доменная модель справа. Колонки и ряды считаются по размерам классов.
b = B
COL = {'Server': 0, 'GameSearch': 0, 'Steam': 0, 'Notifier': 0, 'SMTP': 0,
       'WishlistService': 1, 'Wishlist': 1, 'Outbox': 1,
       'WishlistStore': 2, 'Store': 2, 'OutboxStore': 2,
       'Game': 3, 'WishlistItem': 3, 'ItemCondition': 3, 'Condition': 3,
       'Price': 4}
ROW = {'Server': 0, 'WishlistService': 0, 'Game': 0,
       'GameSearch': 1, 'Wishlist': 1, 'WishlistStore': 1, 'WishlistItem': 1,
       'Steam': 2, 'Store': 2, 'ItemCondition': 2, 'Price': 2,
       'Notifier': 3, 'Outbox': 3, 'OutboxStore': 3, 'Condition': 3,
       'SMTP': 4}
for a_ in COL:
    put(a_, 0, 0)
GX, GY = 80, 64
cw = [max(b[a_].w for a_ in COL if COL[a_] == c) for c in range(5)]
rh = [max(b[a_].h for a_ in ROW if ROW[a_] == r) for r in range(5)]
cx0 = [20 + sum(cw[:c]) + GX * c for c in range(5)]
ry0 = [20 + sum(rh[:r]) + GY * r for r in range(5)]
for a_, bx in b.items():                 # по центру колонки, ряды выровнены по верху
    bx.x = cx0[COL[a_]] + (cw[COL[a_]] - bx.w) / 2
    bx.y = ry0[ROW[a_]]

sv, ws, wl, wst = b['Server'], b['WishlistService'], b['Wishlist'], b['WishlistStore']
gs, st, sto, ob = b['GameSearch'], b['Steam'], b['Store'], b['Outbox']
ost, nt, sm = b['OutboxStore'], b['Notifier'], b['SMTP']
assoc('Server', 'WishlistService', H(sv.y + 15, sv.r, ws.x))
real('Wishlist', 'WishlistService', V(wl.cx, wl.y, ws.b))
comp('Wishlist', 'WishlistStore', H(wl.y + 15, wl.r, wst.x), kind='aggr')
assoc('Wishlist', 'GameSearch', H(wl.b - 18, wl.x, gs.r))
real('Steam', 'GameSearch', V(st.cx, st.y, gs.b))
real('Store', 'WishlistStore', V(sto.cx, sto.y, wst.b))
real('Store', 'OutboxStore', V(sto.cx, sto.b, ost.y))
comp('Outbox', 'OutboxStore', H(ob.y + 15, ob.r, ost.x), kind='aggr')
assoc('Outbox', 'Notifier', H(ob.b - 18, ob.x, nt.r))
real('SMTP', 'Notifier', V(sm.cx, sm.y, nt.b))

g, wi, ic, pr, cd = b['Game'], b['WishlistItem'], b['ItemCondition'], b['Price'], b['Condition']
real('WishlistItem', 'Game', V(g.cx, wi.y, g.b), 'gen')
comp('WishlistItem', 'ItemCondition', V(ic.cx, wi.b, ic.y))
assoc('WishlistItem', 'Price', [(wi.r, wi.cy), (pr.cx, wi.cy), (pr.cx, pr.y)])
dep('ItemCondition', 'Price', H(ic.cy, ic.r, pr.x), (ic.r + 10, ic.cy - 6))
assoc('ItemCondition', 'Condition', V(cd.cx, ic.b, cd.y))


missing = MODEL - DRAWN
assert not missing, missing
for bx in B.values():
    draw_class(bx)
assert set(B) == set(CLASSES), set(CLASSES) ^ set(B)
W = max(b.r for b in B.values()) + 20
Hh = max(b.b for b in B.values()) + 20
s.save(sys.argv[1], int(W), int(Hh))
