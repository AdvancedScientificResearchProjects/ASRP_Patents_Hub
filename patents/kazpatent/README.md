# Kazpatent — портфель патентов (НЕ подключён субмодулями)

> Часть слоя материалов `sources/legal/patents/`. Не субмодуль — намеренный пропуск, см. ниже.

## Почему здесь нет субмодулей

Полная документация патентных заявок Kazpatent — официальная переписка с Казпатентом, стадии
экспертизы, юридические документы — лежит в 7 репозиториях под **личным аккаунтом `denisbanchenko`**,
а не в организации `AdvancedScientificResearchProjects`. Причины пропуска:

1. **Относительный URL `../<repo>.git` не резолвится** — он наследует владельца родительского
   репозитория (`AdvancedScientificResearchProjects`), а не `denisbanchenko`. Кросс-аккаунтный
   субмодуль потребовал бы абсолютного URL, что ломает единообразие `.gitmodules` и модель
   «относительные URL наследуют auth» (см. `docs/02-architecture-principles.md`).
2. **Governance-риск.** Личный аккаунт — единая точка отказа для критичного IP-портфеля
   (ключевые патенты ASRP). См. `docs/06-inventory.md` §4b и caveat (b) в
   `materials/identifiers.md`: знание рассеяно по 3+ аккаунтам, и владелец должен принять решение
   о переносе/зеркалировании этих репо в организацию.
3. Пока перенос не выполнен, ссылка на личный аккаунт в критичной части «второй памяти» ASRP
   создавала бы хрупкую зависимость от чужого личного пространства.

## Что делать дальше

После переноса (или зеркалирования) этих 7 репозиториев в организацию
`AdvancedScientificResearchProjects` — подключить их обычным способом как gitlink-субмодули
(см. правила в `docs/05-submodule-layer.md` и `docs/02-architecture-principles.md`), по
аналогии с `sources/legal/patents/atlant/` и `sources/legal/patents/reverse-engineering/`.

## Список репо, ожидающих переноса (github.com/denisbanchenko/…)

| Репо | Патент | Размер |
|---|---|---|
| `Kazpatent_Fractal_Biomedical_System_Patent` | KZ 2025/1095.1 — FBHFS (база DAAT Crystal + fashion + plasma study) | 2 MB |
| `Kazpatent_Inspira-X_Respiratory_Analysis_Patent` | KZ 2025/0914.1 (№ 399693) | 2.9 MB |
| `Kazpatent_Global_Forecasting_System_Patent` | KZ 2025/1096.1 — GFS (Kapusta rating substrate) | 18 MB |
| `Kazpatent_Biophotonic_Neurodiagnostic_System_Patent` | KZ 2025/1097.1 | 20 MB |
| `Kazpatent_Axionetic_Sensing_Reactions_Platform_in_Art_Patent` | KZ 2025/0592.1 + PCT 412362 | 5.6 MB |
| `Kazpatent_Advanced_Synchro_Resonance_Platform_For_Deep_Resonant_Patent` | KZ 413554 — ASRP.drift | 32 MB |
| `Kazpatent_Body_Food_System_Patent` | KZ заявка; связан с US Copyright TXu002116250 | 735 KB |

Источник: `docs/06-inventory.md` §4b (граф экосистемы + верификация через API
`publicrecords.copyright.gov`).

## 2026-07-14 — снимок из аутентифицированного кабинета (org-tool)

Личные репо ещё НЕ перенесены, но авторитетный статус заявок теперь доступен из
**аутентифицированного кабинета** `newcab.kazpatent.kz` через org-тул
`github.com/AdvancedScientificResearchProjects/kazpatent` (логин по ЭЦП/NCALayer владельцем).
Это org-контролируемый источник (live, высший tier Trust Order) — обходит governance-риск личного аккаунта.

Добавлено:
- **`cabinet-status-2026-07-14.md`** — статус-снимок 5 заявок + 17 стадий (non-PII).
- **`data/applications-2026-07-14.json`** — машиночитаемый non-PII экспорт (apps/stages/doc-metadata).
- **`documents/<заявка>/`** — 19 технических документов (описание/формула/реферат/фигуры).
  **⚠️ Исключены (PII):** `Заявление*` (ИИН/контакты заявителя), `Квитанция об оплате*` (платёж/персональные),
  письмо о восстановлении приоритета, неопознанный `ir1979_09`. См. memory-policy.

**Сверка номеров с таблицей выше (важно):** 3 совпали (FBHFS 1095.1 / GFS 1096.1 / Biophotonic 1097.1);
у 2 СМЕНИЛИСЬ номера — Axionetic-art `2025/0592.1`→**`2026/000010`**, ASRP.drift `KZ 413554`→**`2026/0347.1`**;
2 отсутствуют в этом кабинете (Inspira-X `0914.1`, Body Food System). Подробности — в `cabinet-status-2026-07-14.md`.
