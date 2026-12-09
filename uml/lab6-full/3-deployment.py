"""ЛР6: диаграмма развёртывания одной схемой (части DEP-01, DEP-02a, DEP-02b)
в нотации примера задания. Источник: Dockerfile, web/Dockerfile,
docker-compose.yml, ADR-0008, DV-014.
Запуск: python3 3-deployment.py out/3-deployment.svg"""
import sys
from svgkit import Svg, st, LH

s = Svg()
BW, BH = 146, 48            # вложенный артефакт (с местом под значок)


def abox(x, y, stereo, name, w=BW):
    s.rect(x, y, w, BH)
    s.doc_icon(x + w - 5, y + 5)
    s.lines(x + w / 2, y + BH / 2 - LH, [[(f'«{stereo}»', False)], [(name, True)]])
    return (x + w / 2, y + BH)          # точка выхода «manifest»


# ================= артефакты сборки (вверху слева) =================
ax, ay = 20, 20
fh = 26 + 22 + BH + 22                   # высота папки
h_art = 50 + fh + 22
# steam-deal-hunter-web: папка /srv с index.html и исполняемый caddy
fw = 25 + BW + 25
w_web = 20 + fw + 30 + BW + 20
s.artifact_box(ax, ay, w_web, h_art, st('artifact', 'steam-deal-hunter-web'))
s.folder(ax + 20, ay + 50, fw, fh, st('folder', '/srv'))
m_index = abox(ax + 20 + 25, ay + 50 + 26 + 22, 'file', 'index.html')
m_caddy = abox(ax + 20 + fw + 30, ay + 50 + 26 + 22, 'executable', 'caddy')
# steam-deal-hunter: папка /usr/local/bin с api и worker
bx = ax + w_web + 40
fw2 = 25 + BW + 30 + BW + 25
w_img = 20 + fw2 + 20
s.artifact_box(bx, ay, w_img, h_art, st('artifact', 'steam-deal-hunter'))
s.folder(bx + 20, ay + 50, fw2, fh, st('folder', '/usr/local/bin'))
m_api = abox(bx + 20 + 25, ay + 50 + 26 + 22, 'executable', 'api')
m_worker = abox(bx + 20 + 25 + BW + 30, ay + 50 + 26 + 22, 'executable', 'worker')

# ================= компоненты и манифестация =================
CH = 60
cy = ay + h_art + 125
comps = [(20, 150, 'Веб-клиент'), (250, 150, 'Caddy'),
         (bx + 45, 150, 'API-сервер'), (bx + 45 + 150 + 30, 170, 'Фоновый обработчик')]
for x, w, n in comps:
    s.component(x, cy, w, CH, [[('«component»', False)], [(n, True)]])
for (mx, my), (x, w, n) in zip([m_index, m_caddy, m_api, m_worker], comps):
    tx = x + w / 2
    s.dep([(mx, my), (tx, cy)])
    lx = (mx + tx) / 2
    s.text(lx + 8, my + 62, '«manifest»', 'start')
# сборка ball-and-socket: веб-клиент → Caddy (HTTPS), Caddy → API-сервер (REST)
ym = cy + CH / 2
for i, lab in [(0, 'HTTPS'), (1, 'REST')]:
    a = (comps[i][0] + comps[i][1], ym)
    b = (comps[i + 1][0], ym)
    s.port(*a)
    s.port(*b)
    s.assembly(a, b, lab)

# ================= узлы =================
D = 12
CWd, CHd = 210, 112          # контейнер
STEP = 320                   # шаг колонок контейнеров
sx = 380                     # левая грань сервера
c1 = sx + 25 + 25 + CWd / 2  # колонки: worker, api, caddy
c2, c3 = c1 + STEP, c1 + 2 * STEP
sv_y = cy + CH + 90
dk_y = sv_y + 50
r1 = dk_y + 58
r2 = r1 + CHd + 85
dk_x = sx + 25
dk_w = c3 + CWd / 2 + 25 - dk_x
dk_h = r2 + CHd + 25 - dk_y
sv_w = dk_w + 50
sv_h = dk_h + 75
s.node(sx, sv_y, sv_w, sv_h, [[('«device»', False)], [('Сервер Ubuntu 24.04', True)]], D)
s.node(dk_x, dk_y, dk_w, dk_h, [[('«executionEnvironment»', False)], [('Docker Engine', True)]], D)


def container(ccx, y, name, stereo, art):
    x = ccx - CWd / 2
    s.node(x, y, CWd, CHd, [[('«container»', False)], [(name, True)]], 8)
    abox(x + 15, y + 50, stereo, art, CWd - 30)


container(c1, r1, 'worker', 'artifact', 'steam-deal-hunter')
container(c2, r1, 'api', 'artifact', 'steam-deal-hunter')
container(c3, r1, 'caddy', 'artifact', 'steam-deal-hunter-web')
cdb = (c1 + c2) / 2
cbk = cdb + STEP
container(cdb, r2, 'db', 'artifact', 'postgres:16-alpine')
container(cbk, r2, 'backup', 'file', 'backup.sh')

# устройство пользователя — над контейнером caddy
pc_w, pc_h = 300, 110
pc_x, pc_y = c3 - pc_w / 2, ay + D
s.node(pc_x, pc_y, pc_w, pc_h, [[('«device»', False)], [('Компьютер пользователя', True)]], D)
s.node(pc_x + 50, pc_y + 52, 200, 46, [[('«executionEnvironment»', False)], [('Браузер', True)]], 8)

# пути коммуникации (без подписей протоколов, как в образце)
s.line([(c3, pc_y + pc_h), (c3, sv_y)])     # путь коммуникации до границы узла-сервера
yh = r1 + CHd / 2 + 8
s.line([(c3 - CWd / 2, yh), (c2 + CWd / 2 + 8, yh)])
for xa, side in [(c1 + 75, 'end'), (c2 - 75, 'start')]:
    s.line([(xa, r1 + CHd), (xa, r2 - 8)])
yb = r2 + CHd / 2 + 8
s.line([(cdb + CWd / 2 + 8, yb), (cbk - CWd / 2, yb)])

# внешние устройства — слева от сервера
EW, EH = 170, 56
for i, (n, lab) in enumerate([('Steam', 'HTTPS'), ('SMTP-сервер', 'SMTP :587'), ('Telegram', 'HTTPS')]):
    ey = sv_y + 85 + i * 135
    s.node(20, ey, EW, EH, [[('«device»', False)], [(n, True)]], 10, title_top=False)
    yl = ey + EH / 2
    s.line([(20 + EW + 10, yl), (sx, yl)])

W = sx + sv_w + D + 20
H = sv_y + sv_h + 20
s.save(sys.argv[1], int(W), int(H))
