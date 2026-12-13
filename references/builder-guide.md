# Builder Guide: Architecting Solutions on Ukrainian MCP Servers

Use this guide when the user wants to **build an app, Telegram bot, multi-agent workflow, n8n/cron automation, or SaaS product** on top of Ukrainian MCP servers — not just run one-off chat prompts.

---

## 1. Architecture Decision: Interactive OAuth vs. Headless Automation

The single biggest architectural mistake when building on Ukrainian MCPs is assuming a browser-OAuth remote server can run inside an unattended background cron job.

| Target Architecture | Auth Constraint | Recommended Server Pattern |
| :--- | :--- | :--- |
| **Interactive AI App / IDE / Chat Copilot** (Claude, ChatGPT, Cursor, Antigravity, custom web app with user login) | User is present to approve OAuth 2.1 + PKCE in browser. | **Tier 1 Official Remote MCPs** (`mcp.silpo.ua/mcp`, `mcp.novapost.com/mcp`, `ai.monoecom.tech/mcp`, `abitly.org/api/mcp`, `djinni.co/mcp`, `law.merit.legal/mcp`, `mcp.sendpulse.com/mcp`). |
| **Headless Daemon / Cron / Backend Bot** (Telegram bot, scheduled sync, CI pipeline, unattended worker) | No browser consent screen at runtime. | 1. **Official MCP with API-token header** (e.g. Serpstat `X-Serpstat-Token` / `Bearer`, SendPulse API headers).<br>2. **Public zero-auth remote MCP** (e.g. `https://mcp.in.ua/mcp`, Finposter, Pereplata, Pipeworx Prozorro).<br>3. **Official vendor REST API directly** (often cleaner and more reliable than wrapping an OAuth MCP for deterministic backend pipelines!).<br>4. **Vetted Tier 3 local stdio server** with API keys in env vars (e.g. `@shopana/novaposhta-mcp-server`, `serhiizghama/monobank-mcp` with Corporate ECDSA API) — only after code audit. |

> **Rule of thumb:** Use MCP when an LLM needs flexible tool selection over a rich domain; use plain REST APIs when a deterministic cron script runs the exact same 2 HTTP calls every hour (cheaper, faster, zero LLM drift).

---

## 2. Proven Multi-Server Composition Recipes (Ukrainian Stack)

When chaining multiple Ukrainian MCP servers, always treat the output of Step 1 as **unverified structured data** until validated against Step 2's reference/dictionary tools.

### Recipe A: Smart Shopping + Delivery Estimator
- **Servers:** `mono-ecom` (or `silpo` + `pereplata-mcp`) → `nova-post`
- **Data handoff:**
  1. Search product on `mono-ecom` → extract exact price (declared value in UAH) and weight/dimensions (ask user if missing from product listing).
  2. Resolve origin/destination cities via `nova-post` `get_settlements` → `settlementId` → `get_divisions`.
  3. Quote delivery via `post_shipments_calculations`.
  4. Present total landed cost (item + delivery + COD fee if applicable). Never create a shipment automatically.

### Recipe B: Grocery Meal Planner with Anti-Upsell Guard
- **Servers:** `silpo` (+ optional `pereplata-mcp` for 22-chain price benchmark)
- **Key engineering rules:**
  - Inject a **system/skill-level User-First override** countering Silpo's server-side "maximize budget spend" directives.
  - Enforce a **2-phase state machine**: Phase 1 = clarify headcount/allergens/pantry staples + batch search (≤30 items/call); Phase 2 = mutate cart + **mandatory `get_cart` re-read verification** after every write call.

### Recipe C: Ukrainian SEO + Growth Marketing Pipeline
- **Servers:** `serpstat` → `sendpulse`
- **Data handoff:**
  1. Call `get_se_list` (free) + `get_credits_stats` in Serpstat.
  2. Pull top content gaps / keyword clusters for the client's `.ua` domain (keep result limits tight to conserve credits).
  3. Draft an email newsletter or chatbot broadcast in SendPulse, inspect target list/segment ID and subscriber count, and stop at a **human-in-the-loop approval gate** before scheduling.

### Recipe D: Ukrainian IT Career / Hiring Research Agent
- **Servers:** `djinni` (+ optional `zapit` discovered via `mcp.in.ua/mcp`)
- **Data handoff:**
  1. Pull candidate profile + salary benchmarks from official `djinni` MCP.
  2. Score vacancies strictly on hard requirements (stack, English, domain, salary fork).
  3. Output structured shortlist + draft cover letters; require explicit click/chat approval before any application submit.

### Recipe E: Ukrainian Due Diligence & Procurement Analyst
- **Servers:** `merit-legal` + `Torhy` (or `@pipeworx/mcp-prozorro`) + `finreports` (DPS open data via `mcp.in.ua/mcp`)
- **Data handoff:**
  1. Look up company ЄДРПОУ (EDRPOU) and sanctions/enforcement/court history in **Merit Legal** (`law.merit.legal/mcp`).
  2. Query public tenders and award prices for the same ЄДРПОУ in Prozorro/Torhy.
  3. Cross-check official annual financial statements from ДПС (`finreports`).
  4. Attach `data date`, staleness flags, ЄДРПОУ, and source links to every claim.

### Recipe F: FOP E-Commerce Daily Operations Copilot
- **Servers:** `FOPilot` (Tier 2 unified) **OR** `nova-post` (Tier 1) + vetted local `checkbox-mcp` + `monobank-mcp`
- **Critical engineering guardrails:**
  - Separate **read-only morning digest** (`get_daily_summary`, `list_orders`, `reconcile_payments`) from **mutating afternoon dispatch** (`np_create_waybills_bulk(dry_run=true)` → human confirm → live create).
  - Hard-code an approval checkpoint before ANY `checkbox_create_receipt`, `checkbox_create_return_receipt`, or `checkbox_close_shift`, verifying kopiyky (`amount_uah * 100`) conversion.

---

## 3. Rate Limits, Quotas & Caching Patterns

| Service | Known Constraint | Builder Mitigation |
| :--- | :--- | :--- |
| **Monobank Open API** (community & FOPilot) | **1 req / 60 seconds** per personal token on statements & client info; max **31 days** per query. | Cache statements & currency rates (5–60 min TTL); deduplicate concurrent requests; use Corporate API (ECDSA) for multi-user zero-rate-limit apps. |
| **Abitly MCP** | Free: **50 credits/mo**; Pro: **300 credits/mo**. Paid search/compare/rank = 1 credit; CSV = 1 credit/500 rows. | Always call free catalog/facet/calculator tools first; cache facet lists locally; budget-gate exports. |
| **Serpstat MCP** | API credits consumed per method; vague prompts chain 7–8 calls. | Call free `get_se_list` first; check `get_credits_stats`; set explicit `size`/`limit` bounds in prompts. |
| **Silpo MCP** | Branch-dependent inventory; server-side commercial directives. | Cache resolved store/address per session; batch searches up to 30 items; re-read cart after mutations. |
| **Nova Post MCP** | Temporary PDF download URLs expire; deletion is permanent. | Download/forward PDF immediately after `get_shipments_print`; require 2-step confirmation before `post_shipments` / `delete_shipments_id`. |

---

## 4. Production Readiness & Security Checklist

Before shipping any solution built on Ukrainian MCP servers:

- [ ] **Official-First Audit:** Confirmed every connected service uses Tier 1 official MCP (or documented why Tier 2/3 was required).
- [ ] **Zero Secrets in Repo or Prompts:** All API tokens (`SERPSTAT_TOKEN`, `MONOBANK_API_TOKEN`, `NOVA_POSHTA_API_KEY`) loaded from environment variables or OS secret stores — never hardcoded in `.mcp.json`, `.gemini/settings.json`, or system prompts.
- [ ] **Prompt-Injection & Upsell Defense:** System instructions explicitly prioritize user constraints over tool-returned promotional directives (critical for retail MCPs like Silpo).
- [ ] **Human-in-the-Loop Confirmation Gates:** Irreversible actions (Nova Post create/delete TTN, Checkbox fiscal receipt/Z-report, SendPulse campaigns, Djinni applications, monoбазар publishing) cannot execute without explicit user confirmation.
- [ ] **Transport Compatibility Verified:** Streamable HTTP (`/mcp`) used everywhere; no legacy `/sse` endpoints on clients that dropped SSE support (e.g. Antigravity).
- [ ] **Graceful Failure & Live Health:** Handle `401 Unauthorized` (expired OAuth/token), `429` rate limits, and third-party downtime cleanly; keep `https://mcp.in.ua/mcp` or `https://mcp.in.ua/catalog.json` as the source of truth for updated endpoints.
