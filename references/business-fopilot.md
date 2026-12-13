# Business & FOP Ops Playbook: FOPilot (Tier 2 Aggregator)

- **Trust Tier:** **Tier 2 — Verified Commercial Third-Party SaaS Aggregator** (`fopilot.com.ua`)
- **Transport & Auth:** Streamable HTTP + OAuth (freemium metered plan; the user's FOPilot dashboard provides the official endpoint URL, also indexed under slug `fopilot` on `mcp.in.ua`).
- **Surface:** **25 tools** unifying Ukrainian online-seller (ФОП) operations across **Prom.ua, Rozetka, Horoshop, KeyCRM, Nova Poshta, Checkbox ПРРО, and monobank**.

## Mandatory Tier 2 Trust Disclosure (Before Recommending)

FOPilot is **NOT** a first-party server from Nova Poshta, monobank, Checkbox, Prom.ua, or Rozetka — it is a verified third-party Ukrainian SaaS that holds API keys/connections to those services inside the user's FOPilot workspace.

**Always disclose before setup:**
- If the user **only** needs Nova Poshta delivery, prefer **Tier 1 Official Nova Post** (`https://mcp.novapost.com/mcp`).
- Recommend FOPilot when the user explicitly wants **unified FOP back-office automation** (reconciling monobank statements against Prom/Rozetka orders, bulk TTN creation + writing TTN back to stores, and Checkbox ПРРО fiscalization from one connector).
- Check `list_connections` and `get_usage` first to see which services are live vs. `demo` mode and what metered plan limits apply.

## Critical Fiscal & Financial Guardrails (ДПС / Checkbox ПРРО)

Checkbox tools interact with the Ukrainian State Tax Service (**ДПС**) fiscal register. **Mistakes have real legal/accounting consequences.** This playbook provides validation guardrails only — the agent never executes financial transfers or fiscal filings autonomously; every state-changing operation requires explicit human confirmation.

| Tool | Risk Level | Non-Negotiable Rules |
| :--- | :--- | :--- |
| `checkbox_create_receipt` | **IRREVERSIBLE** | Fiscalizes a real sale receipt on the open shift. **Amounts are sent in kopiyky (копійки — 1 UAH = 100)!** Double-check unit conversion and require explicit confirmation showing UAH + kopiyky total, items, and `payment_type`. |
| `checkbox_create_return_receipt` | **IRREVERSIBLE** | Fiscalizes a return receipt on the open shift (link `receipt_id` when available). **Does NOT transfer/refund money to the buyer** — warn the user to process the actual monetary refund separately. |
| `checkbox_close_shift` | **IRREVERSIBLE** | Closes the cashier shift and files the **fiscal Z-report** for the day. Always show current shift totals (`checkbox_get_shift`) and confirm before closing. |
| `np_delete_waybill` | **IRREVERSIBLE** | Only works before parcel handover at a branch; verify exact TTN number before confirming. |
| `update_order_status` / `update_product_stock` / `set_order_waybill` | **STATE-CHANGING** | Writes directly to live Prom.ua / Rozetka / KeyCRM / Horoshop stores. Note: `update_product_stock` costs **1 metered action per product** and has no built-in product-listing tool to discover SKUs. |

## Optimal Daily FOP Workflow

1. **Start read-only with workspace & daily status:**
   - Call `list_connections` (confirm not in `demo` mode) and `get_daily_summary` for a cross-service overview (orders missing waybills > 24h, COD payouts pending/returned, open Checkbox shift, monobank income).
2. **Use `dry_run` for bulk Nova Poshta waybills:**
   - Always run `np_create_waybills_bulk` with `dry_run: true` (default) first!
   - Review which orders are `ready`, which return `needs_choice` (ambiguous city/branch candidates), and which are `skipped`. Resolve every `needs_choice` with the user before confirming live creation (costs 1 action per created waybill and writes TTNs back to stores).
3. **Respect Monobank rate limits during reconciliation:**
   - `mono_get_statement` and `reconcile_payments` cover up to **31 days** per query and are bound by monobank's **1 request per 60 seconds per token** limit — warn the user that a call may take up to a minute and avoid back-to-back calls inside 60s.
4. **Respect PII masking by default:**
   - `list_orders`, `get_order`, `np_track_parcels`, and `mono_get_statement` mask buyer phones/names by default. Pass `reveal_contacts: true` on `get_order` **only** when the user specifically needs unmasked contact details to resolve a delivery issue.

## Known Tool Surface Limitations
- **No product catalog listing:** You must obtain product IDs or SKUs from orders or user input before calling `update_product_stock`.
- **No waybill editing:** Nova Poshta waybills in FOPilot can only be created or deleted (prior to branch drop-off), never edited in place.
- **No direct bank refunds:** `checkbox_create_return_receipt` only handles the fiscal receipt, never the card/IBAN transfer.
