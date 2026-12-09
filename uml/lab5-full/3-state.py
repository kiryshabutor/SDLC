#!/usr/bin/env python3
"""ЛР5: диаграмма состояний элемента вишлиста с ортогональными линиями.

Нарисована по координатам, потому что Graphviz в режиме ortho путает
подписи переходов. Подробная модель: SM-01a, SM-01b (PlantUML).
Запуск: python3 3-state.py out.png  (300 dpi, шрифт DejaVu Sans 16).
"""
import sys
from PIL import Image, ImageDraw, ImageFont

K = 300 / 96                      # масштаб: координаты ниже в px при 96 dpi
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f = ImageFont.truetype(FONT, round(16 * K))
fb = ImageFont.truetype(BOLD, round(16 * K))
fs = ImageFont.truetype(FONT, round(14 * K))
fsb = ImageFont.truetype(BOLD, round(14 * K))
W, H = 1000, 610
im = Image.new('RGB', (round(W * K), round(H * K)), 'white')
d = ImageDraw.Draw(im)
LW = max(1, round(1 * K))
s = lambda *v: [round(x * K) for x in v]


def text(x, y, t, font=f, anchor='mm'):
    d.text(s(x, y), t, font=font, fill='black', anchor=anchor)


def poly(pts):
    d.line([tuple(s(*p)) for p in pts], fill='black', width=LW, joint='curve')
    (x1, y1), (x2, y2) = pts[-2], pts[-1]          # открытая стрелка
    dx, dy = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1)
    a, b = 8.7, 5          # штрихи 10 под ±30° (развал 60°, СТП 3.2.11)
    for side in (1, -1):
        px, py = x2 - dx * a - dy * b * side, y2 - dy * a + dx * b * side
        d.line([tuple(s(px, py)), tuple(s(x2, y2))], fill='black', width=LW)


def state(x1, y1, x2, y2, name, body=None):
    d.rounded_rectangle(s(x1, y1, x2, y2), radius=round(10 * K), outline='black', width=LW)
    if body:
        text((x1 + x2) / 2, y1 + 15, name, fb)
        d.line(s(x1, y1 + 30, x2, y1 + 30), fill='black', width=LW)
        text(x1 + 6, y1 + 45, body, anchor='lm')
    else:
        text((x1 + x2) / 2, (y1 + y2) / 2, name, fb)


# рамка mainframe
d.rectangle(s(5, 5, W - 5, H - 5), outline='black', width=LW)
tb = fsb.getlength('state machine') / K
tw = tb + 6 + fs.getlength('Элемент вишлиста') / K + 8
d.line([tuple(s(*p)) for p in [(5, 26), (5 + tw, 26), (13 + tw, 18), (13 + tw, 5)]], fill='black', width=LW)
text(9, 15, 'state machine', fsb, 'lm')
text(9 + tb + 6, 15, 'Элемент вишлиста', fs, 'lm')
cx = 500
# начальное состояние
d.ellipse(s(cx - 10, 40, cx + 10, 60), fill='black')
poly([(cx, 60), (cx, 120)])
text(cx + 8, 90, 'Добавить в вишлист', anchor='lm')

state(340, 120, 660, 180, 'Отслеживается', 'цена проверяется в цикле опроса')
state(40, 300, 240, 340, 'Уведомлено')
state(760, 300, 960, 340, 'Недоступна')
state(410, 460, 590, 500, 'Удалена')

# Отслеживается <-> Уведомлено
poly([(340, 135), (140, 135), (140, 300)])
text(330, 122, 'Скидка по условию', anchor='rm')
poly([(240, 320), (420, 320), (420, 180)])
text(250, 334, 'Скидка закончилась', anchor='lm')
# Отслеживается <-> Недоступна
poly([(660, 135), (860, 135), (860, 300)])
text(670, 122, 'Снята с продажи', anchor='lm')
poly([(760, 320), (580, 320), (580, 180)])
text(750, 334, 'Снова в продаже', anchor='rm')
# удаление
poly([(cx, 180), (cx, 460)])
text(cx + 8, 400, 'Удалить', anchor='lm')
poly([(140, 340), (140, 480), (410, 480)])
text(275, 467, 'Удалить')
poly([(860, 340), (860, 480), (590, 480)])
text(725, 467, 'Удалить')
# конечное состояние
poly([(cx, 500), (cx, 552)])
d.ellipse(s(cx - 12, 552, cx + 12, 576), outline='black', width=LW)
d.ellipse(s(cx - 7, 557, cx + 7, 571), fill='black')


im.save(sys.argv[1] if len(sys.argv) > 1 else '3-state.png', dpi=(300, 300))
