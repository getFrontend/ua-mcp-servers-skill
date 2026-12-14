# Logistics Playbook: Nova Post / Nova Poshta (Нова пошта)

- **Trust Tier:** Tier 1 — First-Party Official Remote MCP (launched December 2026)
- **Verified Endpoint:** `https://mcp.novapost.com/mcp`
- **Official Terms:** `https://mcp.novapost.com/policies/terms`
- **Auth:** OAuth 2.1 / OIDC via official Nova Post sign-in page (credentials & tokens stay on Nova Post's server; never place passwords, API keys, access tokens, or authorization codes in chat).
- **Surface:** **15 official tools** across 5 groups: Locations, Dictionaries, Calculations, Tracking, Shipments.

## Do Not Confuse Official vs. Docs vs. Community

| Endpoint / Package | What It Actually Is | When to Use |
| :--- | :--- | :--- |
| `https://mcp.novapost.com/mcp` | **Official live operational MCP (Tier 1)** | **Default choice** for all personal & interactive assistant workflows (Ukraine + international Nova Post). |
| `https://api-portal.novapost.com/~gitbook/mcp` | Official developer **documentation search** MCP | Only when writing code against Nova Post REST APIs — cannot track or create parcels. |
| `@shopana/novaposhta-mcp-server` (npm stdio) | Community local wrapper over API 2.0 (user-managed local key) | **Tier 3 fallback only** when building headless/cron backend automations that cannot perform interactive OAuth. |

## Official Terms of Use Guardrails (`mcp.novapost.com/policies/terms`)

1. **Timeout Idempotency Rule (Critical — Sec. 3):** If `post_shipments` (or another write call) **times out**, **NEVER automatically retry**. Always call `get_shipments` first to verify whether the shipment was already created, preventing duplicate waybills.
2. **Estimates Only (Sec. 4):** Delivery cost and transit calculations from `post_shipments_calculations` are estimates; creating a shipment remains governed by official Nova Post delivery terms (customs, prohibited items, payment obligations).
3. **Authorized Lawful Use Only (Secs. 1–2, 5):** Act only on the user's own or authorized account; respect documented rate limits and do not collect data without permission; send only minimal personal data needed for the specific logistics operation.

## Tool Map & Optimal Sequence

### 1. Locations (Always Resolve Exact IDs First)
Never pass raw free-text city or street names straight into calculations or shipment creation.
1. `get_settlements` — Search settlement by name → obtain exact **`settlementId`**.
2. `get_divisions` — Search branches (відділення), cargo branches (вантажні відділення), and parcel lockers (поштомати) using `settlementId`.
3. `get_streets` — Search street records by name + **country ISO code** (e.g. `UA`, `PL`) for courier/door delivery.

**Division limit check:** Always verify weight and dimension caps before choosing a поштомат vs. standard branch (up to 30 kg) vs. cargo branch (over 30 kg).

### 2. Reference & International Customs Dictionaries
Mandatory before quoting or creating **any cross-border shipment** (e.g. Kyiv → Warsaw):
- `get_dictionary_measurements` — Supported weight/dimension/quantity units.
- `get_dictionary_currencies` — Supported currencies for declared value & customs.
- `get_dictionary_classifier` — Look up customs **HS cargo classification code** by keyword, country, and language.
- `get_dictionary_customs_fees_code` — Fetch **country-specific customs limits and duty thresholds** by destination country ISO code.

### 3. Quote Before Creating
- `post_shipments_calculations` — Calculate estimated delivery price, transit timeframe, and available delivery methods **before** creating or modifying a shipment.

### 4. Tracking & Existing Shipments (Read-Only)
- `get_shipments_tracking` — Current status, location, delivery details by shipment number or ID.
- `get_shipments_tracking_history` — Full movement timeline (can include related shipments when requested).
- `get_shipments` — Search existing shipments by number, ID, register, or sender division.

### 5. Mutations, Printing & Payments (Explicit Confirmation Mandatory)
- `post_shipments` *(Changes data)* — Creates a **real shipment (ТТН)**.
- `delete_shipments_id` *(Destructive — Permanent)* — **Permanently deletes** a shipment by exact ID.
- `get_shipments_print` *(Read-only)* — Generates official PDF labels, invoices, or international waybills and returns **temporary download links**.
- `post_payments_number` *(Changes data)* — Returns an official Nova Post payment URL for delivery, cash on delivery (накладений платіж), or customs charges for the user to inspect and pay manually; the agent never charges cards or transfers funds directly.

## Mandatory Confirmation Gate

Before calling `post_shipments` or `delete_shipments_id`, present a structured summary and wait for explicit user approval:
- **For creation (`post_shipments`):** Sender, recipient, exact origin/destination settlement + division/address, weight & dimensions, cargo description (+ HS code if international), declared value & currency, payer, COD amount (if any), and estimated cost from `post_shipments_calculations`.
- **For deletion (`delete_shipments_id`):** Exact shipment number, ID, recipient, and warning that deletion is **irreversible**.

## High-Value Use Cases to Suggest to Users
- **International parcel prep (UA ↔ EU):** Look up destination customs thresholds (`get_dictionary_customs_fees_code`), find the exact HS cargo code (`get_dictionary_classifier`), estimate delivery (`post_shipments_calculations`), and generate printable international waybills (`get_shipments_print`) + customs/delivery payment links (`post_payments_number`).
- **One-command repeat shipment:** Fetch the last created parcel via `get_shipments`, review recipient/parcel details with the user, confirm, and duplicate cleanly.
- **Incoming parcels digest:** List active parcels (`get_shipments` + `get_shipments_tracking`) showing expected delivery dates, exact branch/locker addresses, and storage deadlines.
- **Heavy cargo routing:** Find the nearest cargo branch (`get_settlements` → `get_divisions`) capable of handling >30 kg parcels on a specific street.

## Gotchas
- **Temporary PDF links:** Links from `get_shipments_print` expire; remind the user to download/print promptly.
- **API 2.0 community fallback gotchas** (only if using `@shopana/novaposhta-mcp-server` or custom REST API): dates use `DD.MM.YYYY`, Nova Poshta API 2.0 returns HTTP 200 even on logical errors (`success: false`, check `errors`/`warnings`), and non-existent tracking numbers return `StatusCode: 3` ("Номер не знайдено").
