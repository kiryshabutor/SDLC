# Описание дизайна программного обеспечения

Для веб-сервиса «Охотник за скидками в Steam»

Версия 0.4

Подготовил Бутор К. П., гр. 450503

БГУИР, кафедра ЭВМ

25.11.2026

## Оглавление

<!-- TOC -->
* [1. Введение](#1-introduction)
  * [1.1 Назначение документа](#11-document-purpose)
  * [1.2 Область применения](#12-subject-scope)
  * [1.3 Определения, акронимы и сокращения](#13-definitions-acronyms-and-abbreviations)
  * [1.4 Ссылки](#14-references)
  * [1.5 Обзор документа](#15-document-overview)
* [2. Обзор дизайна](#2-design-overview)
  * [2.1 Задачи стейкхолдеров](#21-stakeholder-concerns)
  * [2.2 Выбранные точки зрения](#22-selected-viewpoints)
* [3. Проектные представления](#3-design-views)
  * [DV-001 Контекст системы](#dv-001)
  * [DV-002 Компоненты и их ответственность](#dv-002)
  * [DV-003 Структура кода и пакетов](#dv-003)
  * [DV-004 Модель данных](#dv-004)
  * [DV-005 REST API](#dv-005)
  * [DV-006 Интерфейсы источников данных](#dv-006)
  * [DV-007 Цикл опроса цен](#dv-007)
  * [DV-008 Регистрация и подтверждение email](#dv-008)
  * [DV-009 Ручная проверка цен](#dv-009)
  * [DV-010 Проверка условий и защита от повторов](#dv-010)
  * [DV-011 Состояния элемента вишлиста](#dv-011)
  * [DV-012 Параллелизм и ограничение запросов](#dv-012)
  * [DV-013 Отправка писем и сообщений Telegram](#dv-013)
  * [DV-014 Развёртывание](#dv-014)
  * [DV-015 Бюджет ресурсов](#dv-015)
  * [DV-016 Динамическая модель UML](#dv-016)
  * [DV-017 Статическая модель UML](#dv-017)
* [4. Решения](#4-decisions)
* [5. Приложения](#5-appendixes)
  * [Приложение А. Трассировка SRS → SDD](#5a-traceability)
  * [Приложение Б. Связь с планом реализации](#5b-plan)
<!-- TOC -->

## История изменений

| Name | Date | Reason For Changes | Version |
|------|------|--------------------|---------|
| Бутор К. П. | 24.10.2026 | Первоначальная версия на основе SRS v0.2 | 0.1 |
| Бутор К. П. | 31.10.2026 | Обсуждение в PR #2, SRS v0.4: уведомления в Telegram (DV-002, DV-004, DV-005, DV-013, ADR-0009), отменён дайджест «раз в сутки» | 0.2 |
| Бутор К. П. | 08.11.2026 | ЛР5: динамическая UML-модель (DV-016), глоссарий, дополнительные спецификации, модель прецедентов, ADR-0010; DV-011 уточнено диаграммами SM-01a и SM-01b; диаграммы разделены на части для читаемости в отчёте | 0.3 |
| Бутор К. П. | 25.11.2026 | ЛР6: статическая UML-модель (DV-017) — диаграммы классов CD-01…CD-03b, компонентов CMP-01…CMP-03, развёртывания DEP-01…DEP-02b, ADR-0011; ссылки на них в DV-002, DV-003, DV-006, DV-013, DV-014 | 0.4 |

---

## 1. Введение {#1-introduction}

Документ описывает, **как** будет построен веб-сервис «Охотник за скидками в Steam» версии R1 (MVP). Требования к системе (что она делает) зафиксированы в SRS v0.2 и здесь не повторяются: каждое проектное представление ссылается на них по идентификаторам `REQ-…`.

### 1.1 Назначение документа {#11-document-purpose}

SDD служит руководством для реализации R1. Он задаёт разбиение системы на компоненты, модель данных, программные интерфейсы, ключевые алгоритмы и схему развёртывания, а также показывает, какой элемент дизайна реализует какое требование SRS.

Аудитории документа:

- **разработчики** (Бутор К. П. и junior-разработчик при его подключении) — реализация по разделу 3;
- **Заказчик** (Воронцов И. С.) и **преподаватель** — проверка того, что дизайн покрывает все требования R1 (Приложение А);
- **сопровождение** — развёртывание, резервное копирование, диагностика (DV-014, DV-015).

Значимые решения вынесены в отдельные записи ADR в каталоге `adr/`, раздел 4 содержит их перечень.

### 1.2 Область применения {#12-subject-scope}

Проектируемая система — веб-сервис «Охотник за скидками в Steam», релиз R1. Сервис отслеживает цены игр из вишлиста пользователя в выбранном регионе Steam (BY, RU, KZ, US, PL), хранит историю цен, вычисляет исторический минимум и уведомляет пользователя по email и на сайте, когда выполняется заданное им условие.

Дизайн охватывает всю систему R1: веб-клиент, API-сервер, фоновый обработчик, базу данных и их развёртывание. Функции, отложенные в SRS до R2 (вход через Steam, составные условия, английский интерфейс, премиум), в дизайн не входят. Для них предусмотрены только точки расширения (DV-006, DV-013). Уведомления в Telegram перенесены из R2 в R1 по решению Заказчика (SRS v0.4, REQ-FUNC-031).

### 1.3 Определения, акронимы и сокращения {#13-definitions-acronyms-and-abbreviations}

Термины предметной области (appid, регион, вишлист, исторический минимум, цикл опроса и т. д.) определены в SRS, раздел 1.3.

| Term | Definition |
|------|------------|
| ADR | Architecture Decision Record — запись значимого архитектурного решения |
| Advisory lock | Рекомендательная блокировка PostgreSQL, используемая для взаимного исключения процессов |
| DV | Design View — проектное представление (раздел 3) |
| ER | Entity-Relationship — модель «сущность-связь» |
| Outbox | Таблица исходящих писем, из которой фоновый обработчик отправляет письма с повторами |
| SDD | Software Design Description — описание дизайна программного обеспечения |
| SPA | Single Page Application — одностраничное веб-приложение |
| Token bucket | Алгоритм ограничения частоты: запрос выполняется, только если в «ведре» есть жетон, жетоны пополняются с постоянной скоростью |
| Модульный монолит | Одна кодовая база, разделённая на модули с явными границами и собираемая в несколько исполняемых файлов |

### 1.4 Ссылки {#14-references}

| Документ | Владелец | Версия / дата | Расположение | Статус |
|----------|----------|---------------|--------------|--------|
| SRS «Охотник за скидками в Steam» | Бутор К. П. | 0.2, 10.10.2026 | `srs/srs.md` | Нормативная |
| IEEE 1016-2009 Software Design Descriptions | IEEE | 2009 | https://standards.ieee.org/ieee/1016/4502/ | Нормативная |
| ISO/IEC/IEEE 42010:2011 Architecture description | ISO/IEC/IEEE | 2011 | https://www.iso.org/standard/50508.html | Справочная |
| Шаблоны SDD и ADR | Кафедра ЭВМ БГУИР | 2026 | `sdd/sdd-template.md`, `adr/adr-template.md` | Нормативная |
| Записи архитектурных решений | Бутор К. П. | 24.10.2026–25.11.2026 | `adr/0001-…` – `adr/0011-…` | Нормативная |
| Глоссарий, дополнительные спецификации, модель прецедентов | Бутор К. П. | 08.11.2026 | `docs/glossary.md`, `docs/supplementary-spec.md`, `docs/use-case-model.md` | Нормативная |
| UML 2.5.1 | OMG | 2017 | https://www.omg.org/spec/UML/2.5.1 | Справочная |
| План реализации R1 | Бутор К. П. | 24.10.2026 | `plan/release-plan.md` | Справочная |
| Лабораторная работа №4 «Разработка и документирование системных требований» | Кафедра ЭВМ БГУИР | 2026 | Методические указания | Нормативная |

### 1.5 Обзор документа {#15-document-overview}

Раздел 2 перечисляет стейкхолдеров и выбранные точки зрения. Раздел 3 содержит проектные представления `DV-NNN`: каждое указывает точку зрения, описание (текст и диаграммы Mermaid, для DV-016 и DV-017 UML на PlantUML) и реализуемые требования SRS. Раздел 4 ссылается на записи ADR. Приложение А содержит матрицу трассировки SRS → SDD. Изменения вносятся через pull request и фиксируются в таблице «История изменений».

---

## 2. Обзор дизайна {#2-design-overview}

Система строится как **модульный монолит на Go** из двух процессов (API-сервер и фоновый обработчик) с общей базой PostgreSQL и SPA на Vue.js. Все компоненты работают в контейнерах Docker на одном сервере. Внешние источники данных (Steam, IsThereAnyDeal, тестовый источник) подключаются через интерфейсы, поэтому бизнес-логика от них не зависит.

### 2.1 Задачи стейкхолдеров {#21-stakeholder-concerns}

| Стейкхолдер | Задачи | Где адресуются |
|-------------|--------|----------------|
| Пользователь | Своевременность уведомлений, корректность цен и истории, сохранность личных данных | DV-007, DV-010, DV-004, DV-008 |
| Заказчик | Покрытие требований R1, срок и стоимость, возможность развития в R2 | Приложение А, DV-006, `plan/release-plan.md` |
| Разработчики | Понятное разбиение на модули, тестируемость, независимость от внешних API | DV-002, DV-003, DV-006 |
| Сопровождение | Развёртывание одной командой, диагностика, резервное копирование | DV-014, DV-015 |
| Valve, IsThereAnyDeal | Соблюдение лимитов запросов и условий использования | DV-012, DV-006 |

### 2.2 Выбранные точки зрения {#22-selected-viewpoints}

Из 15 точек зрения IEEE 1016 выбраны 11 (DV-016 дополняет Interaction и State Dynamics нотацией UML, DV-017 — Composition, Logical и Deployment), которые отвечают задачам из 2.1. Точки зрения Physical и Patterns не выделены отдельно: сервер один (описан в DV-014), а применённые паттерны указаны в DV-002 и DV-003. Structure объединена с Composition.

| Точка зрения | Представления | Язык |
|--------------|---------------|------|
| Context | DV-001 | Контекстная диаграмма (Mermaid flowchart) |
| Composition | DV-002 | Диаграмма компонентов (Mermaid flowchart) |
| Logical / Dependency | DV-003 | Дерево пакетов, граф зависимостей |
| Information | DV-004 | ER-диаграмма (Mermaid erDiagram) |
| Interface | DV-005, DV-006 | Таблица эндпоинтов, сигнатуры интерфейсов Go |
| Interaction | DV-007, DV-008, DV-009 | Диаграммы последовательности (Mermaid sequenceDiagram) |
| Algorithm | DV-010 | Псевдокод, таблица решений |
| State Dynamics | DV-011 | Диаграмма состояний (Mermaid stateDiagram) |
| Concurrency | DV-012, DV-013 | Текст, псевдокод |
| Deployment | DV-014 | Диаграмма развёртывания (Mermaid flowchart) |
| Resources | DV-015 | Расчётные таблицы |
| Interaction, State Dynamics (UML) | DV-016 | Диаграммы прецедентов, активности, состояний и последовательности UML (PlantUML) |
| Logical, Composition, Deployment (UML) | DV-017 | Диаграммы классов, компонентов и развёртывания UML (PlantUML) |

---

## 3. Проектные представления {#3-design-views}

### DV-001 Контекст системы {#dv-001}

- **ID:** DV-001-context
- **Title:** Контекст системы
- **Viewpoint:** Context
- **Representation:**

```mermaid
flowchart LR
    U([Пользователь]) -- "HTTPS, браузер" --> S[Охотник за скидками в Steam]
    D([Разработчик]) -- "docker compose, .env" --> S
    S -- "storesearch, appdetails" --> ST[(Steam Store API)]
    S -- "GetWishlist, ResolveVanityURL" --> SW[(Steam Web API)]
    S -- "lookup, history, storelow" --> IT[(IsThereAnyDeal API)]
    S -- "SMTP STARTTLS" --> M[(SMTP-сервер)]
    M --> U
```

Система только читает данные внешних сервисов и ничего в них не изменяет. Steam — обязательная зависимость: без него не обновляются цены, но сайт продолжает работать с последними известными данными. IsThereAnyDeal и SMTP — необязательные: при их недоступности пропадают только подгрузка истории и письма соответственно.

- **More Information:** REQ-INT-006, REQ-INT-008, REQ-INT-009, REQ-INT-010, REQ-REL-003, REQ-REL-004. Контекстная диаграмма SRS — `srs/images/context.png`.

### DV-002 Компоненты и их ответственность {#dv-002}

- **ID:** DV-002-components
- **Title:** Компоненты и их ответственность
- **Viewpoint:** Composition
- **Representation:**

```mermaid
flowchart TB
    subgraph Browser[Браузер]
        SPA[Веб-клиент<br/>Vue 3 SPA]
    end
    subgraph Host[Сервер, Docker Compose]
        PX[Caddy<br/>HTTPS, статика SPA, прокси /api]
        API[API-сервер<br/>Go, cmd/api]
        WK[Фоновый обработчик<br/>Go, cmd/worker]
        DB[(PostgreSQL 16)]
    end
    SPA -- "REST JSON /api/v1" --> PX --> API
    API -- "SQL" --> DB
    WK -- "SQL, LISTEN/NOTIFY" --> DB
    API -- "поиск, appdetails по одной игре" --> Steam[(Steam)]
    WK -- "пакетные appdetails, вишлист" --> Steam
    WK -- "история цен" --> ITAD[(ITAD)]
    WK -- "письма" --> SMTP[(SMTP)]
    WK -- "getUpdates, sendMessage" --> TG[(Telegram Bot API)]
```

| Компонент | Ответственность | Не делает |
|-----------|-----------------|-----------|
| Веб-клиент (SPA) | Экраны из SRS 3.1.1, валидация форм, график цены, опрос статуса ручной проверки | Не обращается к внешним API напрямую |
| Caddy | TLS-сертификат, редирект HTTP → HTTPS, раздача собранного SPA, проксирование `/api` и `/healthz` | Не содержит бизнес-логики |
| API-сервер | Учётные записи и сессии, вишлист, условия, выдача цен и истории, центр уведомлений, постановка заданий для обработчика | Не опрашивает цены по расписанию и не отправляет письма |
| Фоновый обработчик | Цикл опроса цен, ручные проверки, импорт вишлиста, загрузка истории ITAD, проверка условий, формирование и отправка писем и сообщений Telegram, приём кодов привязки от бота | Не принимает HTTP-запросы пользователей |
| PostgreSQL | Хранение всех данных, очередь заданий, взаимное исключение циклов (advisory lock) | — |

Связь между API-сервером и обработчиком идёт только через базу: API записывает задание в таблицу `jobs` и посылает `NOTIFY jobs`, обработчик забирает задание. Поэтому процессы можно перезапускать независимо друг от друга, а задание не теряется (ADR-0001).

- **More Information:** SRS 2.6, REQ-DIST-001, REQ-AVAIL-002, REQ-SEC-002. Диаграммы компонентов UML: CMP-01…CMP-03 (DV-017). Решения: ADR-0001, ADR-0008.

### DV-003 Структура кода и пакетов {#dv-003}

- **ID:** DV-003-packages
- **Title:** Структура кода и пакетов
- **Viewpoint:** Logical, Dependency
- **Representation:**

```text
.
├── cmd/
│   ├── api/                 # точка входа API-сервера
│   └── worker/              # точка входа фонового обработчика
├── internal/
│   ├── domain/              # сущности и чистая логика: Condition, Price, HistoricalLow
│   ├── app/                 # сценарии: auth, wishlist, pricing, notify, digest, importer
│   ├── source/              # интерфейсы PriceSource, GameSearch, WishlistSource, HistorySource
│   │   ├── steam/           # адаптер к pkg/steamstore и pkg/steamweb
│   │   ├── itad/            # адаптер к pkg/itad
│   │   └── mock/            # тестовый источник (REQ-FUNC-030)
│   ├── store/postgres/      # репозитории, транзакции, очередь jobs
│   ├── mail/                # SMTP-отправитель и шаблоны писем
│   ├── telegram/            # бот: long polling, привязка по коду, TelegramNotifier
│   ├── httpapi/             # обработчики REST, middleware: сессия, CSRF, лимиты
│   └── platform/            # конфигурация, журналы slog, rate limiter, часы
├── pkg/
│   ├── steamstore/          # клиент Steam Store API (переиспользуемый)
│   ├── steamweb/            # клиент Steam Web API (переиспользуемый)
│   └── itad/                # клиент IsThereAnyDeal API (переиспользуемый)
├── migrations/              # версионированные SQL-миграции goose
├── web/                     # Vue 3 + Vite + Pinia + Vue Router + Chart.js
├── locales/ru.json          # тексты интерфейса и писем
├── deploy/                  # Caddyfile, скрипт резервного копирования
├── docker-compose.yml
└── .env.example
```

Правила зависимостей (проверяются линтером `depguard` в CI):

```mermaid
flowchart LR
    cmd --> httpapi --> app
    cmd --> app
    app --> domain
    app --> source
    app --> store
    app --> mail
    app --> telegram
    source_impl[source/steam, itad, mock] --> source
    source_impl --> pkg[pkg/steamstore, steamweb, itad]
    store --> domain
```

- `internal/domain` не импортирует ничего, кроме стандартной библиотеки. В нём живут правила, которые покрываются модульными тестами на 70 % и выше: проверка условий, исторический минимум, защита от повторов.
- `internal/app` зависит только от интерфейсов `source` и `store`, а не от конкретных реализаций. Реализация выбирается в `cmd/*` по конфигурации (паттерн «порты и адаптеры»).
- Пакеты `pkg/*` не импортируют `internal/*` и могут быть вынесены в отдельный модуль.

- **More Information:** REQ-MAINT-001, REQ-MAINT-002, REQ-MAINT-003, REQ-REUSE-001, REQ-INT-001, REQ-BUILD-001. Классы и интерфейсы пакетов: CD-01…CD-03b (DV-017). Решение: ADR-0001.

### DV-004 Модель данных {#dv-004}

- **ID:** DV-004-data-model
- **Title:** Модель данных
- **Viewpoint:** Information
- **Representation:**

```mermaid
erDiagram
    regions ||--o{ users : "выбран"
    users ||--o{ sessions : ""
    users ||--o{ auth_tokens : ""
    users ||--o{ wishlist_items : ""
    games ||--o{ wishlist_items : ""
    games ||--o{ price_state : ""
    regions ||--o{ price_state : ""
    games ||--o{ price_history : ""
    regions ||--o{ price_history : ""
    games ||--o{ world_sales : ""
    users ||--o{ notifications : ""
    games ||--o{ notifications : ""
    users ||--o{ email_outbox : ""
    poll_cycles ||--o{ notifications : "создал"

    regions {
        text code PK "BY RU KZ US PL"
        text name
        text currency
        bool itad_supported
    }
    users {
        bigint id PK
        citext email UK
        text password_hash
        text region_code FK
        timestamptz email_verified_at
        bool email_enabled
        bigint telegram_chat_id UK
        bool telegram_enabled
        text steam_profile_url
        text steam_id64
        timestamptz created_at
    }
    sessions {
        bytea id_hash PK
        bigint user_id FK
        timestamptz last_seen_at
        timestamptz expires_at
    }
    auth_tokens {
        bigint id PK
        bigint user_id FK
        text purpose "verify | reset | unsubscribe | telegram_link"
        bytea token_hash
        timestamptz expires_at
        timestamptz used_at
    }
    games {
        int appid PK
        text itad_id
        text name
        text cover_url
    }
    wishlist_items {
        bigint user_id PK
        int appid PK
        text cond_type "any | min_pct | below | hist_low"
        numeric cond_value
        int last_notified_price
        timestamptz added_at
    }
    price_state {
        int appid PK
        text region_code PK
        text availability "available | unavailable | free | unreleased"
        int final_price
        int initial_price
        smallint discount_pct
        text currency
        int hist_low_price
        timestamptz hist_low_at
        timestamptz history_since
        timestamptz checked_at
    }
    price_history {
        bigint id PK
        int appid FK
        text region_code FK
        int final_price
        int initial_price
        smallint discount_pct
        text currency
        timestamptz recorded_at
        text source "steam | itad | test"
    }
    world_sales {
        int appid PK
        timestamptz started_at PK
        timestamptz ended_at
        smallint discount_pct
    }
    notifications {
        bigint id PK
        bigint user_id FK
        int appid FK
        bigint cycle_id FK
        int final_price
        int initial_price
        smallint discount_pct
        bool is_hist_low
        timestamptz created_at
        timestamptz read_at
        timestamptz emailed_at
    }
    email_outbox {
        bigint id PK
        bigint user_id FK
        text channel "email | telegram"
        text kind "verify | reset | digest"
        jsonb payload
        text status
        smallint attempts
        timestamptz next_attempt_at
    }
    poll_cycles {
        bigint id PK
        text kind "scheduled | manual | test"
        timestamptz started_at
        timestamptz finished_at
        jsonb stats
    }
```

Ключевые решения по данным:

- Цены хранятся в **минимальных единицах валюты** (`int`), как их возвращает Steam: 3999 = $39.99. Конвертации валют нет (REQ-FUNC-005).
- `price_state` хранит одну строку на пару (игра, регион) с текущей ценой, временем последней проверки и кэшем исторического минимума. `price_history` пополняется **только при изменении** цены или скидки (ADR-0004).
- Уникальный индекс `price_history (appid, region_code, recorded_at, source)` и уникальный индекс `notifications (user_id, appid, cycle_id)` не дают создать дубликаты при перезапуске цикла (REQ-REL-006).
- Персональные данные есть только в `users`, `sessions`, `auth_tokens`, `wishlist_items`, `notifications`, `email_outbox`; у всех внешних ключей на `users` стоит `ON DELETE CASCADE` (REQ-FUNC-007, REQ-SEC-010). Таблицы цен общие и не удаляются вместе с пользователем.
- Токены и идентификаторы сессий хранятся только в виде хэша SHA-256 (REQ-SEC-006). Одноразовый код привязки Telegram хранится в `auth_tokens` с назначением `telegram_link` и сроком 15 минут (REQ-FUNC-031).
- `email_outbox` используется для обоих внешних каналов: поле `channel` определяет, какой `Notifier` отправит запись (DV-013, ADR-0009).
- Очистка по расписанию: уведомления старше 90 дней, просроченные токены и сессии удаляются ежесуточно (REQ-FUNC-028).
- Схема создаётся миграциями goose при запуске API-сервера (REQ-INST-003, ADR-0002).

- **More Information:** SRS Приложение Б, REQ-FUNC-018, REQ-FUNC-023, REQ-PERF-006. Решения: ADR-0002, ADR-0004.

### DV-005 REST API {#dv-005}

- **ID:** DV-005-rest-api
- **Title:** REST API между веб-клиентом и API-сервером
- **Viewpoint:** Interface
- **Representation:** JSON по HTTPS, префикс `/api/v1`, описание в `api/openapi.yaml` (OpenAPI 3.1). Аутентификация — cookie `sid` (`HttpOnly`, `Secure`, `SameSite=Lax`). Изменяющие запросы требуют заголовок `X-CSRF-Token`, совпадающий с cookie `csrf` (double submit). Ошибки возвращаются в едином формате `{"error": {"code": "...", "message": "...", "field": "..."}}`.

| Метод и путь | Назначение | Требования |
|--------------|------------|------------|
| `POST /auth/register` | Регистрация, письмо подтверждения | REQ-FUNC-001 |
| `POST /auth/verify-email` | Подтверждение по токену | REQ-FUNC-002 |
| `POST /auth/resend-verification` | Повторная отправка письма (раз в 60 с) | REQ-FUNC-002, REQ-SEC-005 |
| `POST /auth/login`, `POST /auth/logout` | Вход и выход | REQ-FUNC-003, REQ-SEC-005 |
| `POST /auth/password-reset`, `POST /auth/password-reset/confirm` | Сброс пароля | REQ-FUNC-004, REQ-SEC-007 |
| `GET /me`, `PATCH /me` | Профиль: регион, каналы уведомлений (email, Telegram), ссылка Steam | REQ-FUNC-005, REQ-FUNC-006-2 |
| `POST /me/telegram/link`, `DELETE /me/telegram` | Получить код и ссылку на бота; отвязать Telegram | REQ-FUNC-031 |
| `DELETE /me` | Удаление учётной записи с паролем | REQ-FUNC-007 |
| `GET /regions` | Список поддерживаемых регионов | REQ-FUNC-005 |
| `GET /games/search?q=` | Поиск в Steam (до 20 результатов) | REQ-FUNC-008 |
| `GET /wishlist?sort=&filter=` | Вишлист с ценами и минимумом | REQ-FUNC-012, REQ-FUNC-013 |
| `POST /wishlist` | Добавить по appid или ссылке | REQ-FUNC-009, REQ-FUNC-011 |
| `PATCH /wishlist/{appid}` | Изменить условие уведомления | REQ-FUNC-015 |
| `DELETE /wishlist/{appid}` | Удалить игру | REQ-FUNC-014 |
| `POST /wishlist/import` | Поставить задание импорта вишлиста Steam | REQ-FUNC-010 |
| `POST /wishlist/check-now` | Поставить ручную проверку (раз в 10 мин) | REQ-FUNC-020 |
| `GET /jobs/{id}` | Статус задания импорта или проверки | REQ-FUNC-010, REQ-FUNC-020 |
| `GET /games/{appid}` | Страница игры: цена, минимум, мировые скидки | REQ-FUNC-021, REQ-FUNC-023, REQ-FUNC-024 |
| `GET /games/{appid}/history?range=3m\|1y\|all` | Точки графика с источником | REQ-FUNC-022 |
| `GET /notifications`, `POST /notifications/read-all` | Центр уведомлений | REQ-FUNC-028 |
| `POST /unsubscribe` | Отписка по токену из письма, без сессии | REQ-FUNC-029 |
| `PUT /test/prices`, `POST /test/cycles` | Задать цену и запустить цикл; маршруты регистрируются только при `TEST_MODE=true`, иначе 404 | REQ-FUNC-030 |
| `GET /healthz` (без префикса) | 200/503, версия, время последнего цикла | REQ-OBS-003, REQ-BUILD-003 |

Обращение к чужим данным невозможно по построению: все запросы к вишлисту и уведомлениям фильтруются по `user_id` из сессии, а идентификатор чужой записи даёт 404 (REQ-SEC-004).

- **More Information:** REQ-INT-011, REQ-SEC-003, REQ-SEC-009. Решение: ADR-0005.

### DV-006 Интерфейсы источников данных {#dv-006}

- **ID:** DV-006-sources
- **Title:** Интерфейсы источников данных
- **Viewpoint:** Interface
- **Representation:**

```go
package source

type PriceSource interface {
    // Цены нескольких игр в одном регионе; пакетный appdetails?filters=price_overview.
    Prices(ctx context.Context, region string, appIDs []int) (map[int]domain.Price, error)
}

type GameSearch interface {
    Search(ctx context.Context, region, query string, limit int) ([]domain.GameHit, error)
    Details(ctx context.Context, region string, appID int) (domain.Game, domain.Price, error)
}

type WishlistSource interface {
    ResolveProfile(ctx context.Context, profileURL string) (steamID64 string, err error)
    Wishlist(ctx context.Context, steamID64 string) ([]domain.WishlistEntry, error)
}

type HistorySource interface {
    // Возвращает ErrRegionUnsupported для BY, RU, KZ.
    History(ctx context.Context, region string, appID int, since time.Time) ([]domain.HistoryPoint, error)
    WorldSales(ctx context.Context, appID int, since time.Time) ([]domain.Sale, error)
}
```

| Реализация | PriceSource | GameSearch | WishlistSource | HistorySource |
|------------|:-:|:-:|:-:|:-:|
| `source/steam` | ✔ | ✔ | ✔ | |
| `source/itad` | | | | ✔ |
| `source/mock` (тестовый режим) | ✔ | ✔ (по таблице `games`) | ✔ (фиксированный список) | ✔ (пусто) |

`domain.Price` содержит признак доступности (`available`, `unavailable`, `free`, `unreleased`), поэтому особые состояния игры (REQ-FUNC-016) определяются в адаптере и не протекают в бизнес-логику. Все реализации оборачиваются общим декоратором повторов (3 попытки, 1/2/4 с, учёт `Retry-After`) и ограничителем частоты (DV-012).

Для R2 новые магазины добавляются новой реализацией тех же интерфейсов. Telegram в R1 подключается так же — новой реализацией интерфейса `Notifier` (DV-013).

- **More Information:** REQ-MAINT-001, REQ-REUSE-001, REQ-INT-006…009, REQ-REL-001, REQ-FUNC-016, REQ-FUNC-030. Интерфейсы источников и их реализации: CD-02b, CD-02c (DV-017). Решение: ADR-0003.

### DV-007 Цикл опроса цен {#dv-007}

- **ID:** DV-007-poll-cycle
- **Title:** Цикл опроса цен
- **Viewpoint:** Interaction
- **Representation:**

```mermaid
sequenceDiagram
    autonumber
    participant T as Планировщик (worker)
    participant DB as PostgreSQL
    participant S as PriceSource (Steam)
    participant N as Notify (app)
    T->>DB: pg_try_advisory_lock(cycle)
    alt блокировка занята
        T-->>T: пропустить запуск (цикл уже идёт)
    else получена
        T->>DB: INSERT poll_cycles, SELECT DISTINCT (appid, region) FROM wishlist_items JOIN users
        loop для каждого региона, пакетами по B appid
            T->>S: Prices(region, batch)
            alt успех
                S-->>T: цены
                T->>DB: BEGIN, UPDATE price_state, INSERT price_history (если изменилась), COMMIT
                T->>N: Evaluate(appid, region, price, cycle)
                N->>DB: BEGIN, INSERT notifications, UPDATE wishlist_items.last_notified_price, COMMIT
            else ошибка после 3 повторов
                T->>DB: записать ошибку в stats, перейти к следующему пакету
            end
        end
        T->>DB: сформировать дайджесты per_cycle → email_outbox
        T->>DB: UPDATE poll_cycles SET finished_at, stats
        T->>DB: pg_advisory_unlock(cycle)
    end
```

- Цикл запускается по таймеру с периодом `POLL_INTERVAL` (по умолчанию 3 ч, от 1 до 24 ч), а также заданием ручной проверки или тестового цикла.
- Каждая пара запрашивается один раз за цикл, сколько бы пользователей её ни отслеживали (REQ-FUNC-017). Пары группируются по региону, потому что пакетный запрос `appdetails` принимает один `cc`.
- Ошибка одного пакета не прерывает цикл, пара будет запрошена в следующем цикле (REQ-REL-002).
- Обработка каждой пары — отдельная транзакция. После аварийного перезапуска повторная обработка той же цены ничего не меняет: цена в `price_state` уже совпадает, а уведомление защищено `last_notified_price` и уникальным индексом (REQ-REL-006).
- По окончании цикла в журнал пишется статистика (REQ-OBS-002).

- **More Information:** REQ-FUNC-017, REQ-FUNC-018, REQ-FUNC-025, REQ-FUNC-027, REQ-PERF-004, REQ-PERF-005, REQ-REL-002, REQ-REL-006, REQ-DIST-001. Решения: ADR-0004, ADR-0006.

### DV-008 Регистрация и подтверждение email {#dv-008}

- **ID:** DV-008-registration
- **Title:** Регистрация и подтверждение email
- **Viewpoint:** Interaction
- **Representation:**

```mermaid
sequenceDiagram
    autonumber
    actor U as Гость
    participant C as SPA
    participant A as API-сервер
    participant DB as PostgreSQL
    participant W as Worker
    participant M as SMTP
    U->>C: email, пароль, регион, согласие
    C->>A: POST /auth/register
    A->>A: валидация, Argon2id(пароль)
    A->>DB: BEGIN, INSERT users, INSERT auth_tokens(verify, sha256(token), +24 ч), INSERT email_outbox(verify), COMMIT
    A-->>C: 201, cookie sid
    W->>DB: SELECT … FROM email_outbox FOR UPDATE SKIP LOCKED
    W->>M: письмо со ссылкой /verify?token=…
    U->>C: переход по ссылке
    C->>A: POST /auth/verify-email {token}
    A->>DB: UPDATE auth_tokens SET used_at WHERE hash=… AND used_at IS NULL AND expires_at > now()
    alt токен действителен
        A->>DB: UPDATE users SET email_verified_at = now()
        A-->>C: 200
    else истёк или использован
        A-->>C: 410, предложение отправить письмо заново
    end
```

Письмо не отправляется из обработчика HTTP-запроса: API только кладёт его в `email_outbox` в той же транзакции, что и пользователя. Регистрация не зависит от доступности SMTP, а письмо не теряется (DV-013).

- **More Information:** REQ-FUNC-001, REQ-FUNC-002, REQ-SEC-001, REQ-SEC-006, REQ-COMP-001. Решения: ADR-0005, ADR-0007.

### DV-009 Ручная проверка цен {#dv-009}

- **ID:** DV-009-check-now
- **Title:** Ручная проверка цен
- **Viewpoint:** Interaction
- **Representation:**

```mermaid
sequenceDiagram
    autonumber
    actor U as Пользователь
    participant C as SPA
    participant A as API-сервер
    participant DB as PostgreSQL
    participant W as Worker
    U->>C: «Проверить цены сейчас»
    C->>A: POST /wishlist/check-now
    A->>DB: последняя ручная проверка пользователя < 10 мин назад?
    alt да
        A-->>C: 429, осталось N секунд
    else нет
        A->>DB: INSERT jobs(kind=check, user_id), NOTIFY jobs
        A-->>C: 202 {job_id}
        W->>DB: LISTEN jobs → взять задание
        W->>W: цикл опроса только по парам этого пользователя (DV-007)
        W->>DB: jobs.status = done
        loop каждые 3 с
            C->>A: GET /jobs/{id}
        end
        C->>A: GET /wishlist (обновлённые цены)
    end
```

Ручная проверка использует тот же код, что и плановый цикл, и ту же блокировку. Если плановый цикл уже идёт, задание ждёт его окончания, и пользователь получает свежие цены из него.

- **More Information:** REQ-FUNC-020, REQ-INT-007. Решение: ADR-0006.

### DV-010 Проверка условий и защита от повторов {#dv-010}

- **ID:** DV-010-conditions
- **Title:** Проверка условий и защита от повторов
- **Viewpoint:** Algorithm
- **Representation:** алгоритм реализуется в `internal/domain` чистыми функциями без ввода-вывода.

Таблица решений «условие выполнено» (`p` — итоговая цена, `d` — скидка в процентах, `L` — исторический минимум до учёта текущей цены):

| Условие | Выполнено, если |
|---------|-----------------|
| any | `d > 0` |
| min_pct(N) | `d ≥ N` |
| below(X) | `p ≤ X` (X в минимальных единицах валюты региона) |
| hist_low | `d > 0` и (`L` не определён или `p ≤ L`) |

Для игр в состоянии `unavailable`, `free` или `unreleased` условие не проверяется (REQ-FUNC-016).

```text
function Evaluate(item, price, histLow, cycle):
    if price.availability != available:
        return nothing
    met := Condition(item.cond).Met(price, histLow)
    if not met:
        item.last_notified_price := NULL            // скидка закончилась: следующая снова уведомит
        return nothing
    if item.last_notified_price == price.final:
        return nothing                              // уже уведомляли об этой цене
    item.last_notified_price := price.final
    return Notification{user, appid, price, is_hist_low: price.final <= histLow, cycle}
```

Исторический минимум хранится в `price_state.hist_low_price` и пересчитывается при каждой вставке в `price_history`: `min(старый минимум, новая цена)`. Для регионов US и PL в расчёт входят записи ITAD, для BY, RU, KZ только собственные записи. Поле `history_since` хранит дату самой ранней записи. Если до неё меньше 90 дней, клиент показывает пометку «История неполная» (REQ-FUNC-023).

Сложность обработки одной пары — O(k), где k — число пользователей, отслеживающих пару в регионе. Все k элементов читаются одним запросом по индексу `wishlist_items (appid)`.

- **More Information:** REQ-FUNC-015, REQ-FUNC-016, REQ-FUNC-023, REQ-FUNC-025, REQ-FUNC-026, REQ-MAINT-003.

### DV-011 Состояния элемента вишлиста {#dv-011}

- **ID:** DV-011-item-states
- **Title:** Состояния элемента вишлиста относительно уведомлений
- **Viewpoint:** State Dynamics
- **Representation:**

```mermaid
stateDiagram-v2
    [*] --> Ожидание: добавлена в вишлист
    Ожидание --> Уведомлено: условие выполнено / создать уведомление
    Уведомлено --> Уведомлено: та же цена / ничего
    Уведомлено --> Уведомлено: цена изменилась, условие выполнено / новое уведомление
    Уведомлено --> Ожидание: условие перестало выполняться
    Ожидание --> Недоступна: Steam вернул unavailable, free или unreleased
    Уведомлено --> Недоступна: Steam вернул unavailable, free или unreleased
    Недоступна --> Ожидание: игра снова продаётся
    Ожидание --> Ожидание: смена региона / сброс below(X) на any
    Уведомлено --> Ожидание: смена региона / сброс last_notified_price
    Ожидание --> [*]: удалена из вишлиста
    Уведомлено --> [*]: удалена из вишлиста
    Недоступна --> [*]: удалена из вишлиста
```

Состояние не хранится отдельным полем: «Уведомлено» означает `last_notified_price IS NOT NULL`, «Недоступна» берётся из `price_state.availability`. Смена региона пользователя выполняется в одной транзакции: обновляется `users.region_code`, условия `below` заменяются на `any`, `last_notified_price` обнуляется (REQ-FUNC-005).

- **More Information:** REQ-FUNC-005, REQ-FUNC-014, REQ-FUNC-016, REQ-FUNC-026. Уточнённые диаграммы в нотации UML с составным состоянием: SM-01a и SM-01b (DV-016).

### DV-012 Параллелизм и ограничение запросов {#dv-012}

- **ID:** DV-012-concurrency
- **Title:** Параллелизм и ограничение запросов
- **Viewpoint:** Concurrency
- **Representation:**

1. **Один цикл одновременно.** Каждый цикл (плановый, ручной, тестовый) выполняется под `pg_advisory_lock(42)`. Плановый запуск при занятой блокировке пропускается, а задания (ручная проверка, тестовый цикл, второй экземпляр обработчика) ждут её освобождения. Поэтому два цикла никогда не идут параллельно (REQ-DIST-001).
2. **Общий бюджет запросов к Steam.** Лимит из REQ-INT-007 — 150 запросов за любые 5 минут с одного IP. Обращаются к Steam оба процесса, поэтому бюджет делится статически:

   | Процесс | Назначение | Бюджет за 5 мин | Реализация |
   |---------|------------|-----------------|------------|
   | Worker | циклы опроса, импорт вишлиста | 120 | скользящее окно, 1 запрос в 2,5 с |
   | API | поиск, добавление по appid | 30 | скользящее окно; при исчерпании 503 «Steam временно недоступен» |

   Сумма 150 не превышает лимит при любом сочетании нагрузки.
3. **Пауза после 429/403.** Ограничитель переводится в состояние «пауза» минимум на 60 с (или на `Retry-After`). Пауза общая для всех горутин процесса.
4. **Внутри цикла** пакеты обрабатываются последовательно одной горутиной: узкое место — лимит Steam, а не CPU, и параллельность не ускорит цикл. Загрузка истории ITAD идёт в отдельной горутине со своим лимитом (ITAD — 1000 запросов за 5 минут).
5. **Очередь заданий** читается конструкцией `SELECT … FOR UPDATE SKIP LOCKED`, поэтому одно задание не возьмут два обработчика.
6. **Корректное завершение.** По SIGTERM обработчик дожидается окончания текущей транзакции пары (не дольше 30 с) и снимает блокировку. Незавершённый цикл продолжится со следующего запуска.

- **More Information:** REQ-INT-007, REQ-DIST-001, REQ-REL-001, REQ-REL-006, REQ-AVAIL-002. Решение: ADR-0006.

### DV-013 Отправка писем и сообщений Telegram {#dv-013}

- **ID:** DV-013-mail
- **Title:** Отправка писем и сообщений Telegram
- **Viewpoint:** Concurrency, Interaction
- **Representation:**

- Все письма (подтверждение, сброс, дайджест) создаются записью в `email_outbox` в той же транзакции, что и вызвавшее их событие.
- Горутина отправки в обработчике раз в 10 с выбирает до 50 писем со статусом `pending` и `next_attempt_at ≤ now()`. При ошибке SMTP увеличивает `attempts` и переносит отправку на 5 минут. После трёх неудач письмо получает статус `failed` и попадает в журнал (REQ-REL-005).
- **Дайджест** формируется в конце цикла: одна запись на пользователя и канал со всеми его уведомлениями цикла. Режим «раз в сутки» отменён (SRS v0.4, REQ-FUNC-006-2).
- Письма получают только пользователи с `email_verified_at IS NOT NULL` и `email_enabled = true`, сообщения Telegram — пользователи с `telegram_chat_id IS NOT NULL` и `telegram_enabled = true`. Уведомления на сайте создаются в любом случае.
- **Привязка Telegram:** API создаёт код в `auth_tokens` и возвращает ссылку `t.me/<bot>?start=<код>`. Горутина бота в обработчике получает сообщения методом `getUpdates` (long polling), находит код по хэшу, записывает `telegram_chat_id` и отвечает подтверждением. Команда `/stop` обнуляет `telegram_chat_id`.
- Отправка в Telegram идёт той же горутиной outbox через ограничитель 30 сообщений в секунду; ответ 429 переносит `next_attempt_at` на `retry_after` (REQ-INT-012). Ответ 403 (пользователь заблокировал бота) отвязывает Telegram.
- В каждом дайджесте есть ссылка отписки с одноразовым токеном `unsubscribe` (REQ-FUNC-029).
- Отправка скрыта за интерфейсом `Notifier`. В R1 есть реализации `SMTPNotifier`, `MailpitNotifier` (тестовый режим) и `TelegramNotifier`:

```go
type Notifier interface {
    Channel() string                                   // "email" | "telegram"
    Send(ctx context.Context, msg domain.Message) error // ошибка с RetryAfter → повтор
}
```

- **More Information:** REQ-FUNC-002, REQ-FUNC-006-2, REQ-FUNC-027-2, REQ-FUNC-029, REQ-FUNC-031, REQ-INT-010, REQ-INT-012, REQ-REL-005. Классы и части обработчика: CD-03a, CD-03b, CMP-03 (DV-017). Решения: ADR-0007, ADR-0009.

### DV-014 Развёртывание {#dv-014}

- **ID:** DV-014-deployment
- **Title:** Развёртывание
- **Viewpoint:** Deployment
- **Representation:**

```mermaid
flowchart TB
    subgraph PC["Сервер: Ubuntu 24.04, x86_64, 2 vCPU, 4 ГБ ОЗУ"]
        subgraph DC[docker compose]
            caddy["caddy:2.8<br/>:80, :443"]
            api["shopper-api<br/>Go, distroless"]
            worker["shopper-worker<br/>Go, distroless"]
            db[("postgres:16-alpine<br/>volume pgdata")]
            backup["backup<br/>pg_dump ежедневно, 7 копий<br/>volume backups"]
            mailpit["mailpit<br/>profile: test"]
        end
    end
    Internet((Интернет)) --> caddy
    caddy --> api
    api --> db
    worker --> db
    backup --> db
    worker -.-> mailpit
```

| Контейнер | Образ | Перезапуск | Проверка здоровья |
|-----------|-------|------------|-------------------|
| caddy | `caddy:2.8` с собранным SPA | `unless-stopped` | — |
| api | multi-stage Go → `gcr.io/distroless/static` | `unless-stopped` | `GET /healthz` |
| worker | тот же образ, команда `worker` | `unless-stopped` | время последнего цикла в БД |
| db | `postgres:16-alpine` | `unless-stopped` | `pg_isready` |
| backup | `postgres:16-alpine` + cron | `unless-stopped` | — |
| mailpit | `axllent/mailpit` (только `--profile test`) | — | — |

- Развёртывание: `git clone`, `cp .env.example .env`, заполнить ключи, `docker compose up -d` (REQ-INST-001). Для демонстрации — `docker compose --profile test up -d` с `TEST_MODE=true`.
- Секреты (`ITAD_API_KEY`, `STEAM_WEB_API_KEY`, `SMTP_*`, `POSTGRES_PASSWORD`) передаются только через `.env`, который исключён из Git (REQ-SEC-008).
- Образы собираются с фиксированными версиями базовых образов; GitHub Actions на каждый pull request запускает `golangci-lint`, `go test`, `eslint`, `vitest` и сборку образов (REQ-BUILD-001, REQ-BUILD-002).
- Версия из Git-тега передаётся при сборке (`-ldflags -X main.version`) и отображается в `/healthz` и журналах (REQ-BUILD-003).

- **More Information:** REQ-INST-001…003, REQ-DIST-001, REQ-PORT-001, REQ-AVAIL-002, REQ-AVAIL-003, REQ-SEC-002, REQ-COST-001. Артефакты и узлы UML: DEP-01, DEP-02a, DEP-02b (DV-017). Решение: ADR-0008.

### DV-015 Бюджет ресурсов {#dv-015}

- **ID:** DV-015-resources
- **Title:** Бюджет ресурсов
- **Viewpoint:** Resources
- **Representation:**

**Запросы к Steam за цикл** (эталон SRS: 2000 пар, бюджет обработчика 120 запросов за 5 мин = 24 в минуту):

| Размер пакета `appdetails` (B) | Запросов за цикл | Длительность цикла | REQ-PERF-004 (≤ 60 мин) |
|---|---|---|---|
| 1 | 2000 | 83 мин | не выполняется |
| 2 | 1000 | 42 мин | выполняется |
| 20 | 100 | 4,2 мин | выполняется |
| 50 | 40 | 1,7 мин | выполняется |

Требование выполняется уже при B ≥ 2. Фактический B определяется в первой итерации задачей REQ-POC-002. Если окажется B = 1, минимальный период опроса будет поднят до 2 часов через запрос на изменение SRS.

**Объём базы данных** (1000 пользователей, 2000 пар, 2 года):

| Таблица | Строк | Размер строки с индексами | Объём |
|---------|-------|---------------------------|-------|
| price_history (собственная, ~40 изменений на пару в год) | 160 000 | ~120 Б | ~19 МБ |
| price_history (ITAD для US/PL, ~150 точек на игру) | 120 000 | ~120 Б | ~14 МБ |
| wishlist_items (в среднем 50 игр на пользователя) | 50 000 | ~100 Б | ~5 МБ |
| notifications (90 дней) | ~100 000 | ~120 Б | ~12 МБ |
| Прочие таблицы | — | — | < 10 МБ |
| **Итого** | | | **~60 МБ ≪ 1 ГБ** |

**Память и CPU:** API-сервер и обработчик — по 50–100 МБ ОЗУ, PostgreSQL — до 512 МБ (`shared_buffers=128MB`). Нагрузка на CPU определяется сетевым ожиданием и не превышает долей ядра. Эталонного сервера с 2 vCPU и 4 ГБ достаточно с запасом.

**Соединения с БД:** пул pgx — 10 соединений у API и 4 у обработчика (один из них держит advisory lock и LISTEN).

- **More Information:** REQ-PERF-001, REQ-PERF-004, REQ-PERF-006, REQ-INT-007, REQ-POC-002, допущение A-9.

### DV-016 Динамическая модель UML {#dv-016}

- **ID:** DV-016-uml-dynamic-model
- **Title:** Динамическая модель UML: прецеденты, активность, состояния, последовательность
- **Viewpoint:** Interaction, State Dynamics
- **Representation:** исходные тексты PlantUML в каталоге `uml/`, изображения в `uml/images/`, рендер командой `uml/render.sh`. Описания актёров и потоки событий прецедентов: `docs/use-case-model.md`; термины: `docs/glossary.md`; общесистемные требования: `docs/supplementary-spec.md`. Правила построения модели: ADR-0010.

| ID | Диаграмма | Файл | Что показывает | Уточняет |
|----|-----------|------|----------------|----------|
| UC (1/7) | Прецеденты | `uc-1-account.puml` | Учётная запись: Гость, Почтовый сервер, extend «забыл пароль» | SRS 2.2 |
| UC (2/7) | Прецеденты | `uc-2-games.puml` | Добавление игр: поиск, добавление, импорт, include и extend | SRS 2.2 |
| UC (3/7) | Прецеденты | `uc-3-history.puml` | История ITAD: extend UC-17 при регионе US или PL | SRS 2.2 |
| UC (4/7) | Прецеденты | `uc-4-wishlist.puml` | Вишлист и страница игры | SRS 2.2 |
| UC (5/7) | Прецеденты | `uc-5-profile.puml` | Профиль и привязка Telegram | SRS 2.2 |
| UC (6/7) | Прецеденты | `uc-6-polling.puml` | Опрос цен: актёр «Время», include цикла | SRS 2.2 |
| UC (7/7) | Прецеденты | `uc-7-notify.puml` | Уведомления: обобщение каналов доставки | SRS 2.2 |
| AD-01a | Активность | `ad-01a-poll-cycle.puml` | Цикл опроса цен: блокировка, цикл по пакетам, дайджесты | DV-007 |
| AD-01b | Активность | `ad-01b-batch.puml` | Обработка пакета: запрос в Steam, ошибка пакета, цикл по парам | DV-007 |
| AD-01c | Активность | `ad-01c-pair.puml` | Обработка пары: история, проверка условия | DV-010 |
| AD-02a | Активность | `ad-02a-add-check.puml` | Добавление игры: проверки до запроса в Steam | DV-005 |
| AD-02b | Активность | `ad-02b-add-save.puml` | Добавление игры: Steam, транзакция, задание ITAD | DV-006 |
| SM-01a | Состояния | `sm-01a-item.puml` | Элемент вишлиста: Отслеживается, Недоступна | DV-011 |
| SM-01b | Состояния | `sm-01b-tracked.puml` | Вложенные состояния Ожидание и Уведомлено | DV-011 |
| SM-02 | Состояния | `sm-02-outbox.puml` | Запись outbox: ожидание, отправка, повтор, ошибка, отмена | DV-013 |
| SD-01a | Последовательность | `sd-01a-add-check.puml` | Добавление игры: httpapi → app → domain, PostgreSQL | DV-003, DV-005 |
| SD-01b | Последовательность | `sd-01b-add-save.puml` | Добавление игры: source/steam, Steam API, сохранение | DV-006 |
| SD-02a | Последовательность | `sd-02a-cycle.puml` | Скидка найдена в цикле опроса | DV-007 |
| SD-02b | Последовательность | `sd-02b-delivery.puml` | Доставка дайджеста из outbox по почте и в Telegram | DV-013 |

Диаграммы разделены на части так, чтобы в отчёте при ширине 12 см надписи были не мельче 2,5 мм (ADR-0010, правило 6). Часть ссылается на соседнюю подписью вызова подпроцесса или «см.».

![UC (1/7) Учётная запись: Гость, Почтовый сервер, extend «забыл пароль»](../uml/images/uc-1-account.png)

![UC (2/7) Добавление игр: поиск, добавление, импорт, include и extend](../uml/images/uc-2-games.png)

![UC (3/7) История ITAD: extend UC-17 при регионе US или PL](../uml/images/uc-3-history.png)

![UC (4/7) Вишлист и страница игры](../uml/images/uc-4-wishlist.png)

![UC (5/7) Профиль и привязка Telegram](../uml/images/uc-5-profile.png)

![UC (6/7) Опрос цен: актёр «Время», include цикла](../uml/images/uc-6-polling.png)

![UC (7/7) Уведомления: обобщение каналов доставки](../uml/images/uc-7-notify.png)

Модель прецедентов изображена по зонам ответственности. Прецедент UC-12 инициируется абстрактным актёром «Время», а UC-10 и UC-16 через `include` повторно используют тот же цикл, что прямо отражает ADR-0006. «Почтовый сервер» и «Telegram» наследуют абстрактного актёра «Канал доставки», что соответствует интерфейсу `Notifier` (DV-013).

![AD-01a Цикл опроса цен: блокировка, цикл по пакетам, дайджесты](../uml/images/ad-01a-poll-cycle.png)

![AD-01b Обработка пакета: запрос в Steam, ошибка пакета, цикл по парам](../uml/images/ad-01b-batch.png)

![AD-01c Обработка пары: история, проверка условия](../uml/images/ad-01c-pair.png)

![AD-02a Добавление игры: проверки до запроса в Steam](../uml/images/ad-02a-add-check.png)

![AD-02b Добавление игры: Steam, транзакция, задание ITAD](../uml/images/ad-02b-add-save.png)

AD-01a, AD-01b и AD-01c описывают цикл опроса на трёх уровнях: цикл, пакет, пара. Ошибка пакета не выходит из цикла (REQ-REL-002), история пополняется только при изменении цены (ADR-0004). В AD-02a все проверки, не требующие Steam, выполняются до запроса, поэтому некорректный ввод не тратит бюджет API (ADR-0006).

![SM-01a Элемент вишлиста: Отслеживается, Недоступна](../uml/images/sm-01a-item.png)

![SM-01b Вложенные состояния Ожидание и Уведомлено](../uml/images/sm-01b-tracked.png)

![SM-02 Запись outbox: ожидание, отправка, повтор, ошибка, отмена](../uml/images/sm-02-outbox.png)

SM-01a и SM-01b уточняют DV-011: «Ожидание» и «Уведомлено» вложены в составное состояние «Отслеживается», а действия `entry` показывают, как состояние отображается на поле `last_notified_price`. SM-02 описывает жизненный цикл записи outbox, общий для писем и Telegram (ADR-0007, ADR-0009).

![SD-01a Добавление игры: httpapi → app → domain, PostgreSQL](../uml/images/sd-01a-add-check.png)

![SD-01b Добавление игры: source/steam, Steam API, сохранение](../uml/images/sd-01b-add-save.png)

![SD-02a Скидка найдена в цикле опроса](../uml/images/sd-02a-cycle.png)

![SD-02b Доставка дайджеста из outbox по почте и в Telegram](../uml/images/sd-02b-delivery.png)

SD-01a и SD-01b соответствуют коду итерации 1 (F-05): участники совпадают с пакетами из DV-003, фрагменты `alt` с потоками ошибок UC-05. SD-02a и SD-02b показывают, что цикл опроса и доставка разделены таблицей outbox: цикл освобождает блокировку до отправки писем.

- **More Information:** REQ-FUNC-005, REQ-FUNC-009, REQ-FUNC-011, REQ-FUNC-015…REQ-FUNC-018, REQ-FUNC-025…REQ-FUNC-027-2, REQ-FUNC-031, REQ-REL-002, REQ-REL-005. Решения: ADR-0006, ADR-0007, ADR-0009, ADR-0010.


### DV-017 Статическая модель UML {#dv-017}

- **ID:** DV-017-uml-static-model
- **Title:** Статическая модель UML: классы, компоненты, развёртывание
- **Viewpoint:** Logical, Composition, Deployment
- **Representation:** исходные тексты PlantUML в каталоге `uml/` (`cd-*.puml`, `cmp-*.puml`, `dep-*.puml`), изображения в `uml/images/`, рендер командой `uml/render.sh`. Источник модели — код ветки `iter3-mail-ui` (`internal/`, `pkg/`, `cmd/`) и файлы развёртывания (`Dockerfile`, `web/Dockerfile`, `docker-compose.yml`). Правила построения: ADR-0011.

| ID | Диаграмма | Файл | Что показывает | Уточняет |
|----|-----------|------|----------------|----------|
| CD-01 | Классы | `cd-01-domain.puml` | Доменная модель вишлиста: игра, цена, элемент, условие, перечисления | DV-004, DV-010 |
| CD-02a | Классы | `cd-02a-wishlist-api.puml` | Вишлист: обработчик REST, сценарий `app.Wishlist`, хранилище | DV-003, DV-005 |
| CD-02b | Классы | `cd-02b-sources.puml` | Интерфейсы `GameSearch`, `PriceSource` и две реализации | DV-006 |
| CD-02c | Классы | `cd-02c-steam.puml` | Адаптер Steam: клиент Store API, ограничение запросов, ошибки | DV-006, DV-012 |
| CD-03a | Классы | `cd-03a-outbox.puml` | Доставка через outbox: `Notifier`, `OutboxStore`, канал email | DV-013 |
| CD-03b | Классы | `cd-03b-telegram.puml` | Бот Telegram: интерфейсы `API` и `Store`, клиент Bot API | DV-013 |
| CMP-01 | Компоненты | `cmp-01-system.puml` | Подсистема R1: процессы и внешние системы | DV-001, DV-002 |
| CMP-02 | Компоненты | `cmp-02-api.puml` | Внутренняя структура API-сервера, порты | DV-002, DV-003 |
| CMP-03 | Компоненты | `cmp-03-worker.puml` | Внутренняя структура фонового обработчика | DV-002, DV-013 |
| DEP-01 | Развёртывание | `dep-01-artifacts.puml` | Образы Docker, их содержимое, манифестация компонентов | DV-014 |
| DEP-02a | Развёртывание | `dep-02a-devices.puml` | Устройства и каналы связи | DV-014 |
| DEP-02b | Развёртывание | `dep-02b-containers.puml` | Контейнеры на сервере и развёрнутые артефакты | DV-014 |

Диаграммы классов разделены по сценариям «порты и адаптеры» (DV-003), поэтому каждая помещается в ширину рисунка отчёта (ADR-0010, правило 6). Классы, нужные в нескольких сценариях (`app.Wishlist`, `postgres.Store`), повторяются с тем же именем.

![CD-01 Доменная модель вишлиста](../uml/images/cd-01-domain.png)

CD-01 соответствует пакету `internal/domain`. `WishlistItem` встраивает `Game`, поэтому связь показана обобщением. Условие уведомления входит в элемент композицией, а цена связана ассоциацией с кратностью `0..1`: цена принадлежит паре (игра, регион), общая для всех пользователей и отсутствует до первого опроса (таблица `price_state`, DV-004).

![CD-02a Вишлист: API, сценарий, хранилище](../uml/images/cd-02a-wishlist-api.png)

![CD-02b Источники данных: интерфейсы и реализации](../uml/images/cd-02b-sources.png)

![CD-02c Адаптер Steam](../uml/images/cd-02c-steam.png)

CD-02a…CD-02c показывают сценарий добавления игры (SD-01a, SD-01b) со стороны структуры. `app.Wishlist` зависит только от интерфейсов `WishlistStore` и `GameSearch`, реализации выбираются в `cmd/api/main.go`: `postgres.Store`, а также `steam.Source` или `mock.Source` при `TEST_MODE=true` (REQ-FUNC-030). Ошибка `steamstore.StatusError` реализует `platform.Retryable`, поэтому повтор после ответов 5xx, 429 и 403 не зависит от конкретного клиента (REQ-REL-001).

![CD-03a Доставка: outbox и канал email](../uml/images/cd-03a-outbox.png)

![CD-03b Бот Telegram](../uml/images/cd-03b-telegram.png)

CD-03a показывает, почему каналы доставки взаимозаменяемы: `app.Outbox` работает с интерфейсом `Notifier`, а `mail.SMTP` — одна из его реализаций. Канал Telegram для дайджестов (итерация 5) добавится второй реализацией без изменения `app.Outbox`. Это структурный аналог обобщения актёров «Канал доставки» в UC (7/7).

![CMP-01 Компоненты системы](../uml/images/cmp-01-system.png)

![CMP-02 API-сервер: внутренняя структура](../uml/images/cmp-02-api.png)

![CMP-03 Обработчик: внутренняя структура](../uml/images/cmp-03-worker.png)

CMP-01 уточняет DV-002 нотацией UML: процессы связаны только через предоставляемые и требуемые интерфейсы (`REST`, `SQL`), а связь API-сервера и обработчика идёт только через базу (ADR-0001). CMP-02 и CMP-03 показывают, как части собираются по интерфейсам из CD-02 и CD-03: кружок — интерфейс, который часть реализует, полукруг — поле-интерфейс части. Порты CMP-02 отделяют внутреннюю структуру API-сервера от окружения: обращения к Steam и PostgreSQL проходят только через них.

![DEP-01 Артефакты и манифестация](../uml/images/dep-01-artifacts.png)

![DEP-02a Устройства и каналы связи](../uml/images/dep-02a-devices.png)

![DEP-02b Контейнеры на сервере](../uml/images/dep-02b-containers.png)

DEP-01 связывает компоненты с файлами, которые собирают `Dockerfile` и `web/Dockerfile`. DEP-02b показывает, что один артефакт `steam-deal-hunter` развёрнут в контейнерах `api` и `worker` с разными точками входа, а снаружи сервер доступен только через `caddy` (порт 443, REQ-SEC-002). Контейнер `mailpit` запускается только в тестовом профиле (`--profile test`) и на диаграмме не показан.

- **More Information:** REQ-MAINT-001…003, REQ-REUSE-001, REQ-INT-006…012, REQ-FUNC-030, REQ-REL-001, REQ-INST-001, REQ-BUILD-001, REQ-SEC-002, REQ-DIST-001. Решения: ADR-0001, ADR-0003, ADR-0007, ADR-0008, ADR-0011.

---

## 4. Решения {#4-decisions}

Значимые решения оформлены по шаблону MADR в отдельных файлах каталога `adr/`.

| ID | Решение | Статус | Затрагивает |
|----|---------|--------|-------------|
| [ADR-0001](../adr/0001-modular-monolith-api-and-worker.md) | Модульный монолит на Go из двух процессов: API и фоновый обработчик | accepted | DV-002, DV-003 |
| [ADR-0002](../adr/0002-postgresql-as-primary-db.md) | PostgreSQL как единственное хранилище, включая очередь заданий | accepted | DV-004, DV-012 |
| [ADR-0003](../adr/0003-steam-as-price-source-itad-for-history.md) | Steam — источник текущих цен, ITAD — только история для US и PL | accepted | DV-006, DV-010 |
| [ADR-0004](../adr/0004-store-price-history-on-change.md) | Хранить историю цен только при изменении, текущее состояние отдельно | accepted | DV-004, DV-007 |
| [ADR-0005](../adr/0005-server-sessions-in-cookie.md) | Серверные сессии в cookie вместо JWT | accepted | DV-005, DV-008 |
| [ADR-0006](../adr/0006-single-cycle-lock-and-rate-budget.md) | Один цикл через advisory lock и статический бюджет запросов к Steam | accepted | DV-007, DV-012 |
| [ADR-0007](../adr/0007-email-outbox-and-smtp-provider.md) | Отправка писем через outbox; Gmail SMTP в эксплуатации, Mailpit в тестовом режиме | accepted | DV-013 |
| [ADR-0008](../adr/0008-docker-compose-single-host.md) | Развёртывание Docker Compose на одном сервере за Caddy | accepted | DV-014 |
| [ADR-0009](../adr/0009-telegram-bot-long-polling.md) | Telegram-бот на long polling, отправка через общий outbox | accepted | DV-013 |
| [ADR-0010](../adr/0010-uml-dynamic-model-plantuml.md) | Динамическая модель в UML на PlantUML: правила построения и связи диаграмм | accepted | DV-016 |
| [ADR-0011](../adr/0011-uml-static-model-plantuml.md) | Статическая модель в UML на PlantUML: классы, компоненты, развёртывание | accepted | DV-017 |

---

## 5. Приложения {#5-appendixes}

### Приложение А. Трассировка SRS → SDD {#5a-traceability}

| Требования SRS | Проектные представления |
|----------------|-------------------------|
| REQ-INT-001…005 (интерфейс пользователя) | DV-003 (`web/`, `locales/`) |
| REQ-INT-006…009 (Steam, ITAD) | DV-006, DV-012 |
| REQ-INT-010 (SMTP) | DV-013 |
| REQ-INT-011 (REST API) | DV-005 |
| REQ-FUNC-001…004 (учётная запись) | DV-005, DV-008 |
| REQ-FUNC-005 (регион) | DV-004, DV-011 |
| REQ-FUNC-006-2, REQ-FUNC-027-2, REQ-FUNC-029 (письма) | DV-013, DV-017 (CD-03a, CMP-03) |
| REQ-FUNC-031, REQ-INT-012 (Telegram) | DV-004, DV-005, DV-013, DV-017 (CD-03b, CMP-03) |
| REQ-FUNC-007 (удаление) | DV-004 |
| REQ-FUNC-008…011 (поиск, добавление, импорт) | DV-005, DV-006, DV-016 (AD-02a, AD-02b, SD-01a, SD-01b), DV-017 (CD-02a…CD-02c, CMP-02) |
| REQ-FUNC-012…016 (вишлист, условия) | DV-005, DV-010, DV-011 |
| REQ-FUNC-017…019 (сбор цен, история) | DV-007, DV-004, DV-006, DV-016 (AD-01a…AD-01c) |
| REQ-FUNC-020 (ручная проверка) | DV-009 |
| REQ-FUNC-021…024 (страница игры) | DV-005, DV-010 |
| REQ-FUNC-025, REQ-FUNC-026 (проверка условий) | DV-010, DV-016 (AD-01c, SM-01b, SD-02a) |
| REQ-FUNC-028 (центр уведомлений) | DV-005, DV-004 |
| REQ-FUNC-030 (тестовый режим) | DV-006, DV-014 |
| REQ-PERF-001…006 | DV-015 |
| REQ-SEC-001…010 | DV-004, DV-005, DV-008, DV-014 |
| REQ-REL-001…006 | DV-006, DV-007, DV-013 |
| REQ-AVAIL-001…003 | DV-014 |
| REQ-OBS-001…004 | DV-007, DV-005 (`/healthz`), DV-003 (`platform`) |
| REQ-COMP-001…004 | DV-004, DV-006, DV-014 (CI-проверка лицензий) |
| REQ-INST, REQ-BUILD, REQ-DIST, REQ-PORT | DV-014, DV-017 (DEP-01, DEP-02a, DEP-02b) |
| REQ-MAINT-001…004, REQ-REUSE-001 | DV-003, DV-006, DV-017 (CD-01…CD-03b) |
| REQ-POC-002 | DV-015 |

Открытый вопрос 2 SRS (почтовый провайдер) закрыт решением ADR-0007. Открытый вопрос 4 (размер пакета `appdetails`) остаётся открытым и закрывается в первой итерации плана.

### Приложение Б. Связь с планом реализации {#5b-plan}

Перечень функций, их приоритеты, оценки трудоёмкости и разбиение по итерациям ведутся в документе `plan/release-plan.md`. Каждая функция плана ссылается на требования SRS и проектные представления этого документа.
