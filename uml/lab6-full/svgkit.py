"""Мини-библиотека для рисования UML-диаграмм в SVG в стиле примеров
uml-diagrams.org из задания ЛР6: шрифт Arial, тонкие чёрные линии,
белый фон блоков. Размеры текста считаются по метрикам того же шрифта."""
from PIL import ImageFont

FS = 14          # кегль, px
LH = 17          # межстрочный интервал, px
_F = {False: ImageFont.truetype('/usr/share/fonts/truetype/msttcorefonts/Arial.ttf', FS),
      True: ImageFont.truetype('/usr/share/fonts/truetype/msttcorefonts/arialbd.ttf', FS)}


def tw(s, bold=False):
    return _F[bold].getlength(s)


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


class Svg:
    def __init__(self):
        self.el = []

    # --- базовые примитивы -------------------------------------------------
    def rect(self, x, y, w, h):
        self.el.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                       'fill="white" stroke="black" stroke-width="1"/>')

    def line(self, pts, dash=False):
        d = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        da = ' stroke-dasharray="7,5"' if dash else ''
        self.el.append(f'<polyline points="{d}" fill="none" stroke="black" stroke-width="1"{da}/>')

    def poly(self, pts, fill='white'):
        d = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        self.el.append(f'<polygon points="{d}" fill="{fill}" stroke="black" stroke-width="1"/>')

    def text(self, x, y, parts, anchor='middle'):
        """parts: строка или список (текст, жирный). y — базовая линия.
        Положение каждого куска считается по метрикам Arial, без text-anchor."""
        if isinstance(parts, str):
            parts = [(parts, False)]
        parts = [('', False, p) if isinstance(p, (int, float)) else (p[0], p[1], 0) for p in parts]
        total = sum(tw(t, b) + g for t, b, g in parts)
        cx = x - total / 2 if anchor == 'middle' else (x - total if anchor == 'end' else x)
        for t, b, g in parts:
            cx += g
            if not t:
                continue
            self.el.append(f'<text x="{cx:.1f}" y="{y:.1f}" font-family="Arial" font-size="{FS}" '
                           f'font-weight="{"bold" if b else "normal"}" xml:space="preserve">{esc(t)}</text>')
            cx += tw(t, b)

    def lines(self, cx, ytop, rows, anchor='middle'):
        """Несколько строк текста; ytop — верх первой строки."""
        for i, r in enumerate(rows):
            self.text(cx, ytop + 13 + i * LH, r, anchor)

    # --- нотация UML -------------------------------------------------------
    def comp_icon(self, xr, yt):
        """Значок компонента в правом верхнем углу (xr — правый край значка):
        вертикальный прямоугольник с двумя «зубцами» слева, как в примере."""
        x = xr - 12
        self.rect(x, yt, 12, 15)
        self.rect(x - 3.5, yt + 3, 7, 3)
        self.rect(x - 3.5, yt + 9, 7, 3)

    def doc_icon(self, xr, yt):
        """Значок артефакта — лист с загнутым углом (xr — правый край)."""
        x, w, h, f = xr - 11, 11, 14, 4
        self.poly([(x, yt), (x + w - f, yt), (x + w, yt + f), (x + w, yt + h), (x, yt + h)])
        self.line([(x + w - f, yt), (x + w - f, yt + f), (x + w, yt + f)])

    def port(self, cx, cy):
        self.rect(cx - 5, cy - 5, 10, 10)

    def ball(self, cx, cy, r=6):
        self.el.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="white" stroke="black" stroke-width="1"/>')

    def socket(self, cx, cy, opening, r=9):
        """Гнездо требуемого интерфейса: полуокружность, открытая в сторону opening."""
        if opening == 'r':
            a, b, sw = (cx, cy - r), (cx, cy + r), 0
        elif opening == 'l':
            a, b, sw = (cx, cy - r), (cx, cy + r), 1
        elif opening == 'd':
            a, b, sw = (cx - r, cy), (cx + r, cy), 1
        else:  # 'u'
            a, b, sw = (cx - r, cy), (cx + r, cy), 0
        self.el.append(f'<path d="M {a[0]:.1f},{a[1]:.1f} A {r} {r} 0 0 {sw} {b[0]:.1f},{b[1]:.1f}" '
                       'fill="none" stroke="black" stroke-width="1"/>')

    def arrow_head(self, tip, frm, closed=False):
        """Открытая стрелка (или пустой треугольник) в точке tip, линия приходит из frm."""
        import math
        dx, dy = tip[0] - frm[0], tip[1] - frm[1]
        L = math.hypot(dx, dy) or 1
        ux, uy = dx / L, dy / L
        px, py = -uy, ux
        # открытая стрелка: штрихи 11 под ±30° к линии (развал 60°, СТП 3.2.11)
        k, w = (11, 5) if closed else (9.5, 5.5)
        a = (tip[0] - k * ux + w * px, tip[1] - k * uy + w * py)
        b = (tip[0] - k * ux - w * px, tip[1] - k * uy - w * py)
        if closed:
            self.poly([a, tip, b])
        else:
            self.line([a, tip, b])

    def dep(self, pts, label=None, lpos=None):
        """Зависимость: пунктир с открытой стрелкой."""
        self.line(pts, dash=True)
        self.arrow_head(pts[-1], pts[-2])
        if label:
            self.text(*lpos, label)

    def assembly(self, a, b, label=None, lpos=None, anchor='middle'):
        """Соединитель сборки ball-and-socket между портом a (требует) и b (предоставляет)."""
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if a[1] == b[1]:  # горизонтально
            s = 1 if b[0] > a[0] else -1
            self.line([(a[0] + 5 * s, cy), (cx - 9 * s, cy)])
            self.line([(cx + 6 * s, cy), (b[0] - 5 * s, cy)])
            self.socket(cx, cy, 'r' if s > 0 else 'l')
        else:
            s = 1 if b[1] > a[1] else -1
            self.line([(cx, a[1] + 5 * s), (cx, cy - 9 * s)])
            self.line([(cx, cy + 6 * s), (cx, b[1] - 5 * s)])
            self.socket(cx, cy, 'd' if s > 0 else 'u')
        self.ball(cx, cy)
        if label:
            if lpos is None:
                lpos = (cx, cy - 16) if a[1] == b[1] else (cx - 16, cy + 5)
                if a[1] != b[1]:
                    anchor = 'end'
            for i, row in enumerate(label.split('\n')):
                self.text(lpos[0], lpos[1] + i * LH, row, anchor)

    def component(self, x, y, w, h, rows):
        """Простой компонент или часть: прямоугольник, значок, текст по центру."""
        self.rect(x, y, w, h)
        self.comp_icon(x + w - 6, y + 6)
        self.lines(x + w / 2, y + h / 2 - len(rows) * LH / 2, rows)

    def structured(self, x, y, w, h, header, compartment='internal structure'):
        """Компонент с внутренней структурой: шапка с чертой, как в примере."""
        self.rect(x, y, w, h)
        self.line([(x, y + 30), (x + w, y + 30)])
        self.text(x + w / 2, y + 20, header)
        self.comp_icon(x + w - 8, y + 9)
        if compartment:
            self.text(x + w / 2, y + 50, compartment)

    def artifact_box(self, x, y, w, h, header):
        """Артефакт-контейнер с шапкой, как «artifact» book_club_app.war."""
        self.rect(x, y, w, h)
        self.line([(x, y + 30), (x + w, y + 30)])
        self.text(x + w / 2, y + 20, header)
        self.doc_icon(x + w - 7, y + 8)

    def folder(self, x, y, w, h, header):
        """Папка: вкладка с подписью и тело."""
        tabw = max(tw(header[0][0]) + 5.5 + tw(header[2][0], True) + 30, 120)
        self.rect(x, y, tabw, 26)
        self.text(x + tabw / 2, y + 18, header)
        self.rect(x, y + 26, w, h - 26)

    def node(self, x, y, w, h, rows, d=12, title_top=True):
        """Узел — трёхмерный прямоугольник, подпись сверху по центру."""
        self.poly([(x, y), (x + d, y - d), (x + w + d, y - d), (x + w, y)])
        self.poly([(x + w, y), (x + w + d, y - d), (x + w + d, y + h - d), (x + w, y + h)])
        self.rect(x, y, w, h)
        if title_top:
            self.lines(x + w / 2, y + 6, rows)
        else:
            self.lines(x + w / 2, y + h / 2 - len(rows) * LH / 2, rows)

    def save(self, path, W, H):
        body = '\n'.join(self.el)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
                    f'viewBox="0 0 {W} {H}">\n<rect width="{W}" height="{H}" fill="white"/>\n{body}\n</svg>\n')


def st(stereo, name):
    """«стереотип» обычным шрифтом + имя жирным в одной строке."""
    return [(f'«{stereo}»', False), 5.5, (name, True)]
