# asrp.patents-hub

<!-- asrp.memory:passport -->
> **Passport / Паспорт:** `asrp.patents-hub` · status `active` · classification `INTERNAL` · mounted in [asrp.memory](https://github.com/AdvancedScientificResearchProjects/asrp.memory) at `sources/legal/patents-hub` · machine-readable: [`metadata.yaml`](./metadata.yaml)

Хаб патентного портфеля ASRP. Собирает патентные репозитории организации в одном месте —
по образцу `asrp.research-hub` / `asrp.courses-hub` / `asrp.partnerships-hub`.

Подключается к `asrp.memory` субмодулем под `sources/legal/patents-hub/`. Видимость: **private**.

## Структура

```
asrp.patents-hub/
└── patents/
    ├── atlant/       → Atlant_Patents (submodule, org-owned)
    └── kazpatent/    → README.md, cabinet-status-2026-07-14.md, data/, documents/ (копии документов); 7 Kazpatent-репо НЕ подключены как субмодули (см. ниже)
```

## `patents/atlant/` — подключён

Обычный gitlink-субмодуль на `Atlant_Patents` (org-owned, private, ~28 MB).

## `patents/kazpatent/` — не подключён (governance)

7 Kazpatent-репозиториев живут под **личным** аккаунтом `denisbanchenko`, не под организацией
`AdvancedScientificResearchProjects`. Относительный URL субмодуля (`../<repo>.git`) наследует
владельца родительского репо и не резолвится на чужой личный аккаунт — а хардкодить абсолютный
URL на личное пространство в критичной части памяти нежелательно (единая точка отказа для
ключевого IP). Подробности, список из 7 репо и патентов, план переноса — в
`patents/kazpatent/README.md`.

## Когда пересматривать

Как только эти 7 репо перенесены/зазеркалированы в организацию — подключить их сюда обычным
способом (gitlink-субмодули), обновить эту README и `patents/kazpatent/README.md`.
