**[English](README.md) | Русский**

# Патентный хаб ASRP

{{GEN}}

**Патентный хаб ASRP — реестр патентных заявок, поданных исследователями ASRP как физическими лицами в патентное ведомство Казахстана (Казпатент), одна из них — заявка PCT, поданная через него.** В нём заявок: {{NAPP}} (семейств: {{NFAM}}) и связанных регистраций US Copyright: {{NCP}}; у каждой заявки своя карточка. Передача прав на заявки компании не задокументирована (на 2026-06-06); тексты заявок в хабе не хранятся.

<div align="center">
{{HERO}}
</div>

<!-- asrp.memory:passport -->
{{PASSPORT}}

## Сначала прочтите

{{FRAMING}}

**Заявка ≠ патент.** Ничто здесь нельзя называть «запатентованным» или «доказанным».

## С чего начать

<!-- the &nbsp; header keeps the icon column 44 px wide on phones: GitHub gives <img> max-width:100%, so an empty header lets the column collapse -->

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Раздел |
|:-:|---|
| <img src="docs/assets/visuals/icons/filing.svg" width="44" height="44" alt=""> | **[Патентные заявки](docs/applications/README.ru.md)**<br>Карточка каждой заявки: номер, название, дата подачи, ведомство, стадия с датой, история номера, официальная запись |
| <img src="docs/assets/visuals/icons/copyright.svg" width="44" height="44" alt=""> | **[Регистрации US Copyright](docs/copyrights/README.ru.md)**<br>Связанные регистрации произведений (не патенты) со ссылкой на официальный реестр |
| <img src="docs/assets/visuals/icons/knowledge.svg" width="44" height="44" alt=""> | **[Уголок знаний](docs/knowledge/README.ru.md)**<br>Утверждения о публичных фактах реестра, уровни доказательности E0–E1 |
| <img src="docs/assets/visuals/icons/structure.svg" width="44" height="44" alt=""> | **[Карта сайта](docs/README.ru.md)**<br>Все страницы хаба; машиночитаемый реестр |
| <img src="docs/assets/visuals/icons/overview.svg" width="44" height="44" alt=""> | **[Для агентов и сопровождающих](docs/agents/READING.ru.md)**<br>Как читать реестр и как его менять; агенты начинают с <code>AGENTS.md</code> |

{{COUNTS}}

## Заявки

<a id="applications"></a>

{{MAP}}

{{TABLE}}

Каждая стадия указана с датой источника и **после этой даты не подтверждена**. Подробности, история номера и ссылки на исследования ASRP — в карточке заявки.

## Что это за репозиторий

{{DESCRIPTION}}

```
asrp.patents-hub/
├── README.md, README.ru.md   эта страница (генерируется из tools/templates/)
├── metadata.yaml             источник истины: семейства, заявки, регистрации, паспорт
├── docs/                     сгенерированные страницы: applications/, copyrights/, knowledge/, agents/, data/
├── knowledge/                публичный уголок знаний (стандарт знаний ASRP 1.2): только публичные факты реестра
└── tools/                    генераторы: build_pages.py, build_knowledge.py, build_visuals.py, check_links.py
```

Все страницы в `docs/`, оба README, `llms.txt` и `knowledge/` генерируются из `metadata.yaml`; вручную их не правят. Тексты заявок, формулы, рефераты, описания, чертежи и переписка с ведомством в этом репозитории не хранятся.

## Экосистема ASRP

Машиночитаемые ссылки на экосистему ASRP: [`.asrp/project.yaml`](.asrp/project.yaml). Публичные репозитории ASRP:

{{ECOSYSTEM}}

## Лицензия

Тексты: CC BY 4.0 ([`LICENSE`](LICENSE)) · код в `tools/`: MIT ([`LICENSE-CODE`](LICENSE-CODE)) · тексты заявок и сторонние материалы лицензией не покрываются: [`NOTICE`](NOTICE). Как цитировать: [`CITATION.cff`](CITATION.cff). Изменения: [`CHANGELOG.ru.md`](CHANGELOG.ru.md).

## Контактная информация

<a id="contact-information"></a>

| Поле | Значение |
|---|---|
| **Организация** | Advanced Scientific Research Projects LLC (ASRP LLC), Флорида, США |
| **В Казахстане** | ТОО «Перспективные Научно-Исследовательские Разработки» (ТОО ПНИР) (только контакт; не заявитель) |
| **Веб-сайт** | [asrp.tech](https://asrp.tech) |
| **Эл. почта** | info@asrp.tech |

## Отказ от ответственности

<a id="disclaimer"></a>

Этот репозиторий — **реестр патентных заявок**, а не патентный реестр и не юридическая консультация: он перечисляет подачи и их задокументированные стадии, но не оценивает их. **Заявка — не патент**; выдача ни по одной из перечисленных подач не задокументирована. Ни одна из описанных систем не является сертифицированным или зарегистрированным медицинским изделием, и **ничто здесь не является медицинской рекомендацией**. Заявки поданы исследователями ASRP как физическими лицами; **передача прав компании не задокументирована** (на 2026-06-06). Каждая стадия указана на дату своего источника и после этой даты не подтверждена. Записи US Copyright и ссылки проверены {{CHECK_DATE}}; стадии в Казпатенте — на дату источника в каждой карточке (последняя {{LATEST_STAGE}}).

---

**Поддержка:** если эта работа ценна для вас — [asrp.tech/en/patrons](https://asrp.tech/en/patrons)
