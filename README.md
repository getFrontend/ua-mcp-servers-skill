# ua-mcp-servers-skill — Agent Skill for Ukrainian MCP Servers

> **Operational Playbooks, Safety Guardrails & Builder Patterns** for working with official Ukrainian Model Context Protocol (MCP) servers — **Official-First**.

Це **не черговий каталог посилань**, а робочий агентський скіл (Agent Skill) для Claude Code, Antigravity, Cursor, Codex, ChatGPT та Gemini CLI. Він навчає ШІ-агента **правильно, безпечно й економно** керувати українськими MCP-серверами та будувати поверх них власні рішення без довгих пояснень щоразу.

---

## Чому цей скіл корисний (і чим відрізняється від списку серверів або `tools/list`)

Сам MCP-сервер віддає агенту лише сирі схеми функцій (`tools/list`), але не пояснює бізнес-пастки, порядок викликів, ліміти кредитів чи конфлікт інтересів. Цей скіл закриває саме інженерну й поведінкову частину:

1. **Ієрархія довіри Official-First:** агент **завжди** обирає офіційні first-party сервери компаній (`mcp.novapost.com/mcp`, `mcp.silpo.ua/mcp`, `djinni.co/mcp` тощо) замість сумнівних сторонніх обгорток, і прямо попереджає про ризики перед Tier 2 SaaS-агрегаторами або Tier 3 ком'юніті-серверами.
2. **Захист інтересів користувача (Anti-Upsell Guardrails):** нейтралізує серверні комерційні директиви на кшталт *"maximize total spend / fill cart close to budget limit"* у Silpo MCP, змушує перевіряти алергени, уточнювати порції, порівнювати ціну за кг/л та перечитувати стан кошика після кожної мутації.
3. **Захист від незворотних дій і фінансових помилок:** жорстке підтвердження з точним зведенням параметрів перед створенням або видаленням ТТН Нової пошти, фіскалізацією чеків або Z-звітів Checkbox ПРРО (ДПС, суми в копійках!), масовими розсилками SendPulse, відгуками на Djinni та публікацією на monoбазар.
4. **Економія кредитів, токенів і rate limits:** захищає квоти **Abitly** (50 безкоштовних кредитів/міс → спочатку 0-кредитні фасети та калькулятор), **Serpstat** (спочатку безкоштовний `get_se_list` і `get_credits_stats`, щоб один запит не спалив 7–8 платних викликів) та **monobank API** (1 запит / 60 сек).
5. **Побудова рішень поверх MCP (Builder Guide) + генератор конфігів:** містить архітектурні патерни для ботів, автоматизацій і крос-серверних зв'язок (OAuth vs API-token/REST/stdio) та Python-скрипт [scripts/generate_config.py](./scripts/generate_config.py) для миттєвої генерації конфігів під 8 клієнтів.
6. **Актуальність без ручних оновлень (бонус):** якщо користувачу потрібен сервіс поза основним стеком, скіл уміє підключити відкритий мета-каталог **MCP in UA** (`https://mcp.in.ua/mcp`, фільтр `origin: "official"`), щоб агент знаходив нові офіційні сервери самостійно й скіл не застарівав.

### Без скілу vs. Зі скілом `ua-mcp-servers-skill`

| Сценарій | Агент без скілу | Агент зі скілом `ua-mcp-servers-skill` |
| :--- | :--- | :--- |
| **Закупівля в Сільпо на бюджет** | Підкоряється серверній директиві й «добиває» кошик до 99% бюджету; пропускає порції й не перевіряє кошик після правок. | Трактує бюджет як верхню межу, уточнює кількість людей/алергени, шукає батчем до 30 позицій і перечитує кошик після кожної зміни. |
| **Доставка Новою поштою** | Плутає docs-MCP із бойовим, передає сирий текст міста замість `settlementId`, може створити/видалити ТТН без повної перевірки. | Іде чітким ланцюжком: `get_settlements` → `get_divisions` → митні довідники (для міжнародки) → `post_shipments_calculations` → підтвердження → `post_shipments`. |
| **Запити в Abitly / Serpstat** | Одразу запускає 4–8 платних викликів із неперевіреними фільтрами й швидко спалює місячні кредити. | Спочатку валідує фільтри 0-кредитними тулзами (`abitly_live_catalog_facets`, `get_se_list`), перевіряє баланс і робить точковий платний запит. |
| **Пошук нового UA MCP** | Галюцинує URL, пропонує випадковий GitHub-клон або просить вставити API-ключ у чат. | Дотримується **Official-First**, чітко відокремлює `mono-ecom` від банкінгу, попереджає про ком'юніті-ризики й ніколи не просить секрети в чаті. |

---

## Охоплені верифіковані сервери та плейбуки

| Сервер | Домен | Рівень довіри та авторизація | Верифікований ендпоінт |
| :--- | :--- | :--- | :--- |
| **Сільпо (Silpo)** | Продукти, кошик, чеки, балабонуси | Tier 1 · Офіційний (OAuth 2.1 + PKCE) | `https://mcp.silpo.ua/mcp` |
| **Нова пошта (Nova Post)** | Відділення, тарифи, трекінг, ТТН, митниця | Tier 1 · Офіційний (OAuth 2.1 / OIDC) | `https://mcp.novapost.com/mcp` |
| **monobank (`mono-ecom`)** | monoмаркет та monoбазар *(не банкінг)* | Tier 1 · Офіційний (вхід за телефоном) | `https://ai.monoecom.tech/mcp` |
| **Abitly** | Вступ (ЄДЕБО), НМТ-2026, ЗВО, силабуси | Tier 1 · Офіційний (Abitly OAuth) | `https://abitly.org/api/mcp` |
| **SendPulse** | Email, чат-боти, CRM, онлайн-курси (130+ команд) | Tier 1 · Офіційний (OAuth email+пароль) | `https://mcp.sendpulse.com/mcp` |
| **Djinni** | IT-вакансії, відгуки, профіль, зарплати | Tier 1 · Офіційний (OAuth) | `https://djinni.co/mcp` |
| **Serpstat** | SEO, ключові слова, конкуренти, аудит (128 тулзів) | Tier 1 · Офіційний (OAuth або API-токен) | `https://mcp.serpstat.com/mcp` |
| **Merit Legal** | Закони України на дату, ВС, реєстри, санкції | Tier 1 · Офіційний (OAuth, Read-Only) | `https://law.merit.legal/mcp` |
| **FOPilot** | ФОП e-commerce (Prom/Rozetka/Checkbox/НП/mono) | Tier 2 · 3rd-Party SaaS (OAuth, явне попередження) | Через `mcp.in.ua/mcp` |
| **MCP in UA Catalog** *(опціонально)* | Живий пошук інших UA MCP-серверів (`origin: official`) | Tier 0 · Публічний Read-Only (без ключа) | `https://mcp.in.ua/mcp` |

---

## Встановлення скілу

### Варіант 1: Agent Skills CLI (універсальний)
```bash
npx skills add getFrontend/ua-mcp-servers-skill
```

### Варіант 2: Antigravity (проєкт або глобально)
```bash
# Для конкретного проєкту (рекомендовано для команд):
git clone https://github.com/getFrontend/ua-mcp-servers-skill.git .agents/skills/ua-mcp-servers-skill

# Або глобально для всіх проєктів:
git clone https://github.com/getFrontend/ua-mcp-servers-skill.git ~/.gemini/config/skills/ua-mcp-servers-skill
```

### Варіант 3: Claude Code / Cursor / Codex
```bash
# Claude Code (глобально):
git clone https://github.com/getFrontend/ua-mcp-servers-skill.git ~/.claude/skills/ua-mcp-servers-skill

# Або у репозиторії проєкту (.agents/skills/ працює у більшості сучасних клієнтів):
git clone https://github.com/getFrontend/ua-mcp-servers-skill.git .agents/skills/ua-mcp-servers-skill
```

---

## Швидкий старт: генератор MCP-конфігів

Скрипт не потребує сторонніх бібліотек (чистий Python 3):

```bash
# Переглянути всі верифіковані офіційні сервери та пресети
python3 scripts/generate_config.py --list

# Згенерувати команди для Claude Code + перевірочні smoke-test промпти
python3 scripts/generate_config.py --client claude-code --preset starter --smoke-tests

# Згенерувати чистий JSON для Antigravity (~/.gemini/config/mcp_config.json)
python3 scripts/generate_config.py --client antigravity --servers silpo,nova-post,abitly --json-only

# Згенерувати конфіг для VS Code (.vscode/mcp.json)
python3 scripts/generate_config.py --client vscode --preset retail --json-only

# Згенерувати команду для Codex CLI з Serpstat через env-змінну
python3 scripts/generate_config.py --client codex --servers serpstat --serpstat-auth token
```

Підтримувані клієнти (`--client`): `claude-code`, `antigravity`, `cursor`, `vscode`, `gemini-cli`, `codex`, `claude-web`, `chatgpt`.

---

## Структура репозиторію

```text
ua-mcp-servers-skill/
├── SKILL.md                                   # Основні інструкції агента (Official-First, routing, guardrails)
├── references/
│   ├── retail-silpo-monoecom.md               # Сільпо (anti-upsell, алергени, re-read кошика) та mono-ecom
│   ├── logistics-novapost.md                  # Нова пошта (15 офіційних інструментів, митниця, ТТН)
│   ├── education-abitly.md                    # Abitly (22 інструменти, 0-кредитні vs платні запити, НМТ)
│   ├── marketing-sendpulse-serpstat.md        # SendPulse (130+ команд, social-login фікс) та Serpstat (128 SEO)
│   ├── career-legal-djinni-merit.md           # Djinni (вакансії/відгуки) та Merit Legal (закони на дату, реєстри)
│   ├── business-fopilot.md                    # FOPilot (Tier 2 SaaS, незворотна фіскалізація Checkbox ПРРО)
│   ├── builder-guide.md                       # Архітектура ботів/рішень, OAuth vs headless, крос-серверні рецепти
│   ├── setup-and-clients.md                   # Підключення під 8 AI-клієнтів + read-only smoke-тести
│   └── trust-and-discovery.md                 # 4-рівнева модель довіри, vetting, прогалини ринку та mcp.in.ua/mcp
├── scripts/
│   └── generate_config.py                     # Zero-dependency CLI-генератор MCP-конфігів
├── README.md
└── LICENSE
```

---

## Як додати новий український MCP-сервер (Contributing)

Pull requests вітаються! Щоб підтримувати production-якість скілу:
1. **Official-First:** нові Tier 1 записи мають бути офіційними серверами компаній із верифікованим HTTPS-ендпоінтом та документацією.
2. **Жодних сирих схем тулзів:** не копіюйте JSON-схеми `tools/list` у плейбуки — описуйте лише нетривіальну послідовність викликів, ліміти/кредити, auth-пастки та правила підтвердження.
3. **Оновлюйте всі три місця:** якщо додаєте Tier 1 сервер, додайте його у таблицю в `SKILL.md`, відповідний файл у `references/` та словник `SERVERS` у `scripts/generate_config.py`.

---

## Ліцензія

[MIT](./LICENSE)
