"""ЛР6: диаграмма компонентов одной схемой (части CMP-01, CMP-02, CMP-03)
в нотации примера задания. Сборка частей: cmd/api/main.go, cmd/worker/main.go.
Запуск: python3 2-component.py out/2-component.svg"""
import sys
from svgkit import Svg, st, LH

s = Svg()
PW, PH = 180, 56          # размер части
COL = 320                 # шаг колонок внутри компонента
ROW = 128                 # шаг строк


def part(cx, cy, name):
    s.component(cx - PW / 2, cy - PH / 2, PW, PH, [[(name, True)]])


def edge(cx, cy, side):
    """Точка порта на грани части и сам порт."""
    p = {'l': (cx - PW / 2, cy), 'r': (cx + PW / 2, cy),
         't': (cx, cy - PH / 2), 'b': (cx, cy + PH / 2)}[side]
    s.port(*p)
    return p


def label(cx, ybase, text, anchor='middle'):
    """Имя интерфейса над шариком; два слова — в две строки, как в примере."""
    rows = text.split(' ')
    for i, r in enumerate(rows):
        s.text(cx, ybase - (len(rows) - 1 - i) * LH, r, anchor)


def lollipop_left(px, py, text=None):
    """Предоставляемый интерфейс слева от порта (px — левая грань порта)."""
    s.line([(px - 24, py), (px, py)])
    s.ball(px - 30, py)
    if text:
        label(px - 30, py - 14, text)
    return px - 36                       # левый край шарика


def required_right(px, py):
    """Требуемый интерфейс справа от порта: линия и гнездо; центр гнезда."""
    s.line([(px, py), (px + 30, py)])
    s.socket(px + 39, py, 'r')
    return px + 39


# ---------- API-сервер ----------
X0, Y0 = 340, 20
c1 = X0 + 185
c2, c3 = c1 + COL, c1 + 2 * COL
r1 = Y0 + 112
r2 = r1 + ROW
W = c3 + PW / 2 + 80 - X0
H = r2 + PH / 2 + 30 - Y0
s.structured(X0, Y0, W, H, st('subsystem', 'API-сервер'))
part(c1, r1, ':httpapi::Server')
part(c2, r1, ':app::Wishlist')
part(c3, r1, ':steam::Source')
part(c1, r2, ':app::Accounts')
part(c2, r2, ':postgres::Store')
s.assembly(edge(c1, r1, 'r'), edge(c2, r1, 'l'), 'WishlistService')
s.assembly(edge(c2, r1, 'r'), edge(c3, r1, 'l'), 'GameSearch')
s.assembly(edge(c1, r1, 'b'), edge(c1, r2, 't'), 'AccountService')
s.assembly(edge(c2, r1, 'b'), edge(c2, r2, 't'), 'WishlistStore')
s.assembly(edge(c1, r2, 'r'), edge(c2, r2, 'l'), 'AccountStore')
# делегирование: вход REST (порт компонента → шарик части → порт части)
pl = edge(c1, r1, 'l')
s.port(X0, r1)
s.line([(X0 + 5, r1), (X0 + 49, r1)])
s.ball(X0 + 55, r1)
s.line([(X0 + 61, r1), (pl[0] - 5, r1)])
REST_BALL = lollipop_left(X0 - 5, r1, 'REST')


def delegate_out(cx, cy):
    """Порт части → гнездо → порт компонента на правой грани."""
    p = edge(cx, cy, 'r')
    sc = required_right(p[0] + 5, cy)
    s.line([(sc, cy), (XE - 5, cy)])
    s.port(XE, cy)
    return required_right(XE + 5, cy)   # центр внешнего гнезда


XE = X0 + W
api_steam = delegate_out(c3, r1)
api_sql = delegate_out(c2, r2)

# ---------- Фоновый обработчик ----------
Y1 = Y0 + H + 60
w1 = Y1 + 112
w2 = w1 + ROW
w3 = w2 + ROW
H1 = w3 + PH / 2 + 30 - Y1
s.structured(X0, Y1, W, H1, st('subsystem', 'Фоновый обработчик'))
part(c1, w1, ':app::Outbox')
part(c2, w1, ':postgres::Store')
part(c2, w2, ':telegram::Bot')
part(c3, w2, ':tg::Client')
part(c1, w3, ':mail::SMTP')
s.assembly(edge(c1, w1, 'r'), edge(c2, w1, 'l'), 'OutboxStore')
s.assembly(edge(c2, w2, 't'), edge(c2, w1, 'b'), 'telegram::Store',
           lpos=(c2 + 16, (w1 + w2) / 2 + 5), anchor='start')
s.assembly(edge(c2, w2, 'r'), edge(c3, w2, 'l'), 'telegram::API')
s.assembly(edge(c1, w1, 'b'), edge(c1, w3, 't'), 'Notifier')
wk_sql = delegate_out(c2, w1)
wk_tg = delegate_out(c3, w2)
wk_smtp = delegate_out(c1, w3)

# ---------- внешние компоненты справа ----------
XR = XE + 165
EW, EH = 180, 60
BALL = XR - 30


def ext(top, h, rows, ports, text):
    s.component(XR, top, EW, h, rows)
    for py in ports:
        s.port(XR, py)
        lollipop_left(XR - 5, py, text)


ext(r1 - EH / 2, EH, [[('«external»', False)], [('Steam', True)]], [r1], 'Store API')
s.dep([(api_steam, r1), (BALL - 6, r1)])

pm = (r2 + w1) / 2                       # PostgreSQL между двумя компонентами
p1, p2 = pm - 32, pm + 32
ext(pm - 62, 124, [[('«component»', False)], [('PostgreSQL', True)]], [p1, p2], 'SQL')
xk = XE + 105                            # излом зависимостей к PostgreSQL
s.dep([(api_sql, r2), (xk, r2), (xk, p1), (BALL - 6, p1)])
s.dep([(wk_sql, w1), (xk, w1), (xk, p2), (BALL - 6, p2)])

ext(w2 - EH / 2, EH, [[('«external»', False)], [('Telegram', True)]], [w2], 'Bot API')
s.dep([(wk_tg, w2), (BALL - 6, w2)])
ext(w3 - EH / 2, EH, [[('«external»', False)], [('SMTP-сервер', True)]], [w3], 'SMTP')
s.dep([(wk_smtp, w3), (BALL - 6, w3)])

# ---------- слева: Caddy и под ним веб-клиент ----------
CW, CH = 170, 60
xc = 20
s.component(xc, r1 - CH / 2, CW, CH, [[('«component»', False)], [('Caddy', True)]])
s.port(xc + CW, r1)
sc = required_right(xc + CW + 5, r1)
s.dep([(sc, r1), (REST_BALL, r1)])
# HTTPS: порт на нижней грани Caddy, шарик ниже
xm = xc + CW / 2
yb = r1 + CH / 2
s.port(xm, yb)
s.line([(xm, yb + 5), (xm, yb + 29)])
s.ball(xm, yb + 35)
s.text(xm - 12, yb + 40, 'HTTPS', 'end')
# веб-клиент: порт на верхней грани, гнездо открыто вверх, зависимость к шарику
yt = r2 + 40
s.component(xc, yt, CW, CH, [[('«component»', False)], [('Веб-клиент', True)]])
s.port(xm, yt)
s.line([(xm, yt - 5), (xm, yt - 30)])
s.socket(xm, yt - 39, 'u')
s.dep([(xm, yt - 39), (xm, yb + 41)])

s.save(sys.argv[1], int(XR + EW + 20), int(Y1 + H1 + 20))
