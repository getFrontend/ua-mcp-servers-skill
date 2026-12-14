# Urban Mobility Playbook: Uklon (Уклон)

- **Trust Tier:** Tier 1 — First-Party Official Connector (launched December 14, 2026)
- **Distribution:** Official Connectors catalogs in **ChatGPT** and **Claude** only
- **Public Standalone MCP URL:** **Not published yet** (do not invent a custom HTTP endpoint for CLI/IDE clients)
- **Geographic Coverage:** All active cities in **Ukraine** (31 cities + Bukovel), **Uzbekistan** (Tashkent + 5 cities in the Fergana Valley), and **Albania** (Tirana)
- **Auth & Capability Scope:** Read-only real-time ride fare estimation, car class comparison, and deep-link route handoff (`«Відкрити маршрут в Uklon»`) — **no direct ride booking or payment in chat**

---

## 1. Setup Rules (Directory-Only — Never Invent a URL)

Uklon distributes its official AI integration exclusively through the built-in connector catalogs of ChatGPT and Claude:

- **ChatGPT:** Open the **Plugins / Connectors** (`Плагіни`) tab → search **Uklon** → click **Connect** (`Підключити`).
- **Claude:** Open **Settings** (`Налаштування`) → **Plugins / Connectors** (`Плагіни` / `Connectors`) → search **Uklon** → click **Connect** (`Підключити`).
- **CLI & IDE Clients (Claude Code, Antigravity, Cursor, VS Code, Gemini CLI, Codex):**
  - **Do not invent or guess a custom URL** (e.g., do not fabricate `mcp.uklon.com.ua/mcp`).
  - Explicitly inform the user that Uklon has not yet published a standalone public Streamable HTTP endpoint for manual CLI/IDE configuration, and advise using the official ChatGPT or Claude connector until Uklon publishes one.
  - Never silently fall back to unofficial scrapers or community wrappers. If the user asks later whether a standalone endpoint exists, check `https://mcp.in.ua/mcp` with `origin: "official"`.

---

## 2. Optimal Estimation Workflow

1. **Validate all required trip inputs before calling the connector:**
   - **Pickup address** (точка відправлення)
   - **Drop-off address** (точка прибуття)
   - **City** (must be in Uklon's active regions: **Ukraine**, **Uzbekistan**, or **Albania** — ask the user to clarify if the city is omitted or an address is ambiguous, such as a street name shared across multiple cities).
2. **Fetch real-time estimates and compare car classes:**
   - Present a concise comparison table of the available car classes (e.g. Standard, Comfort, Business, Green, etc., depending on the city) alongside their estimated fares.
   - Note that estimates are calculated in real time and may change with traffic or dynamic demand (surge) by the time the user confirms in the app.
3. **Provide the app handoff link:**
   - Always surface the connector's **«Відкрити маршрут в Uklon»** link/button so the user can jump straight to the pre-filled route in the Uklon mobile app.

---

## 3. Hard Limitations & User Expectations (Mandatory Disclosure)

Always make the handoff boundary clear upfront so the user does not expect a driver to be dispatched from chat:

- **Cannot order a car inside chat:** Neither ChatGPT nor Claude can book/dispatch a ride, assign a driver, or charge a payment method through this integration.
- **App-only finalization:** Choosing the exact car class, checking live driver arrival time (**час подачі**), adding ride options/comments, and confirming/paying for the order all happen **inside the Uklon app** after clicking **«Відкрити маршрут в Uklon»**.
- **Estimates are non-binding:** Real-time quotes shown in chat are indicative; final fare confirmation occurs in the Uklon app.

---

## High-Value Use Cases to Suggest to Users

- **Trip budget & class comparison:** Compare estimated fares across car classes (e.g. Standard vs. Comfort vs. Business) between two addresses before deciding whether to ride or take public transit.
- **Airport / railway station transfer planning:** Estimate Kyiv Railway Station (Південний вокзал), Lviv Station, or Bukovel transfer costs in advance when planning a multi-step itinerary.
- **Multi-country travel checks:** Quickly compare ride costs in supported cities across **Ukraine**, **Uzbekistan**, and **Albania** inside a single travel-planning conversation.

---

## Gotchas

- **Separate Uklon ecosystem services:** Uklon also operates Uklon Delivery, Uklon Store (e.g., flower delivery pilot in Kyiv), and Uklon Travel (bus tickets); this connector is focused on **passenger ride fare estimation and route handoff** — do not promise courier booking or bus ticket checkout inside chat.
- **Non-custodial & read-only:** Because no ride is booked in chat, the connector is safe for read-only route planning, but never ask the user for Uklon account credentials, phone OTP codes, or payment card details.
