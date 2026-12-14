# Client Setup Guide: Connecting Ukrainian MCP Servers

Use this guide when the required MCP server is not yet connected in the user's AI client. Provide **only** the snippet for the client and server(s) the user actually asked for — do not dump all clients at once.

For exact, error-free config generation across clients, you can also run:
```bash
python3 scripts/generate_config.py --client <client> --servers <slug1,slug2>
```

> **Credential Security:** All setup snippets below use first-party browser OAuth 2.1 + PKCE (URL only, zero secrets in config files or CLI commands). For non-interactive/headless API-key setups (such as Serpstat or SendPulse backend jobs), configure credentials manually outside the agent session following the vendor's official MCP docs. Never paste secrets into chat or commit `.env` / local MCP configs to git.

## Verified Official Remote Endpoints (Streamable HTTP)

All servers below use modern **Streamable HTTP** (not legacy `/sse`):

| Slug | Service | Verified URL | Auth Method |
| :--- | :--- | :--- | :--- |
| `mcp-in-ua` | MCP in UA Catalog (Meta-MCP) | `https://mcp.in.ua/mcp` | None (Public Read-Only) |
| `silpo` | Silpo (Сільпо) | `https://mcp.silpo.ua/mcp` | OAuth 2.1 + PKCE |
| `nova-post` | Nova Post (Нова пошта) | `https://mcp.novapost.com/mcp` | OAuth 2.1 / OIDC |
| `mono-ecom` | monobank (monoмаркет / monoбазар) | `https://ai.monoecom.tech/mcp` | Phone login |
| `abitly` | Abitly (ЄДЕБО & НМТ) | `https://abitly.org/api/mcp` | Abitly OAuth |
| `sendpulse` | SendPulse | `https://mcp.sendpulse.com/mcp` | OAuth (email + dedicated password) |
| `djinni` | Djinni | `https://djinni.co/mcp` | OAuth |
| `serpstat` | Serpstat | `https://mcp.serpstat.com/mcp` | OAuth (browser sign-in; headless mode per official docs) |
| `merit-legal` | Merit Legal (UA Law & Courts) | `https://law.merit.legal/mcp` | OAuth (Read-Only) |

### Official Directory-Only Connectors (No Public Standalone URL Yet)

| Slug | Service | Where to Connect | Notes |
| :--- | :--- | :--- | :--- |
| `uklon` | Uklon (Уклон) | Built-in **ChatGPT** & **Claude** Connectors catalogs only | No public standalone HTTP MCP URL published yet — **do not invent a URL** for CLI/IDE clients. Estimates & car-class comparison only; ride booking happens in the Uklon app via «Відкрити маршрут в Uklon». |

---

## 1. Claude Code (CLI)

Add any Tier 0/1 server over Streamable HTTP:

```bash
# Live Ukrainian MCP catalog (no auth required)
claude mcp add --transport http mcp-in-ua https://mcp.in.ua/mcp

# Tier 1 official servers
claude mcp add --transport http silpo https://mcp.silpo.ua/mcp
claude mcp add --transport http nova-post https://mcp.novapost.com/mcp
claude mcp add --transport http mono-ecom https://ai.monoecom.tech/mcp
claude mcp add --transport http abitly https://abitly.org/api/mcp
claude mcp add --transport http sendpulse https://mcp.sendpulse.com/mcp
claude mcp add --transport http djinni https://djinni.co/mcp
claude mcp add --transport http serpstat https://mcp.serpstat.com/mcp
claude mcp add --transport http merit-legal https://law.merit.legal/mcp
```

**Post-add steps:**
1. Restart Claude Code if prompted.
2. Run `/mcp`, select the server, choose **Authenticate**, and finish OAuth/phone login in the browser.
3. For non-interactive/headless Serpstat or SendPulse setups, consult the vendor's official MCP authentication docs and manage keys via your own secret manager outside the agent session.

---

## 2. Antigravity (`mcp_config.json`)

Antigravity supports Streamable HTTP remote servers in `~/.gemini/config/mcp_config.json` (global) or inside a plugin's `mcp_config.json`.

**UI steps:**
1. Open the Agent panel → click **... (Additional Options)** → **MCP Servers** → **Manage MCP Servers**.
2. Click **View raw config** to edit `mcp_config.json`.
3. Add only the servers needed:

```json
{
  "mcpServers": {
    "mcp-in-ua": {
      "url": "https://mcp.in.ua/mcp"
    },
    "silpo": {
      "url": "https://mcp.silpo.ua/mcp"
    },
    "nova-post": {
      "url": "https://mcp.novapost.com/mcp"
    }
  }
}
```

4. Save the file, return to **Manage MCP Servers**, click **Refresh**, and complete the browser OAuth flow when prompted.

> Note: Antigravity requires Streamable HTTP (`/mcp`), not legacy HTTP+SSE (`/sse`). All Tier 0/1 Ukrainian servers above natively support Streamable HTTP.

---

## 3. Cursor (`.cursor/mcp.json` or `~/.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "mcp-in-ua": {
      "url": "https://mcp.in.ua/mcp"
    },
    "nova-post": {
      "url": "https://mcp.novapost.com/mcp"
    },
    "silpo": {
      "url": "https://mcp.silpo.ua/mcp"
    }
  }
}
```

Reload MCP servers in Cursor settings and complete browser OAuth when prompted.

---

## 4. VS Code (`.vscode/mcp.json`)

Note VS Code uses `"servers"` (not `"mcpServers"`) and `"type": "http"`:

```json
{
  "servers": {
    "mcp-in-ua": {
      "type": "http",
      "url": "https://mcp.in.ua/mcp"
    },
    "nova-post": {
      "type": "http",
      "url": "https://mcp.novapost.com/mcp"
    }
  }
}
```

---

## 5. Claude Web / Desktop

1. Open **Settings → Plugins / Connectors** (or **Customize → Connectors**).
2. For **SendPulse** and **Uklon**, search directly in the official Connectors catalog and click **Connect / Add** (on Claude Team/Enterprise, an Org Owner may need to approve it first). **Uklon** is currently available only through this built-in directory (no standalone custom URL yet).
3. For **MCP in UA**, **Silpo**, **Nova Post**, **mono-ecom**, **Abitly**, **Djinni**, **Serpstat**, or **Merit Legal**, click **+ → Add custom connector**, enter a short name, paste the exact URL from the table above, and complete browser OAuth / phone login.
4. **Free plan quota tip:** Free Claude accounts may allow only 1 custom connector at a time. Recommend connecting either the single active service or `https://mcp.in.ua/mcp` for discovery first.

---

## 6. ChatGPT (Web / Desktop)

1. Open **Plugins / Connectors** (`Плагіни` / **Settings → Plugins / Connectors**).
2. For **Uklon**, search **Uklon** directly in the built-in Connectors catalog and click **Connect** (`Підключити`) — no custom URL is required or published yet.
3. For other Tier 0/1 servers (requires an account/plan with custom MCP connector support), add a custom MCP connector with a clear name and the exact HTTPS URL from the table above, then complete OAuth or phone sign-in in the browser popup and approve requested scopes.

---

## 7. Gemini CLI & Codex CLI

**Gemini CLI** (`~/.gemini/settings.json`, user scope):
```bash
# Public / OAuth remote servers (complete OAuth in browser on first use)
gemini mcp add -s user -t http mcp-in-ua https://mcp.in.ua/mcp
gemini mcp add -s user -t http serpstat https://mcp.serpstat.com/mcp
```
*(Without `-s user`, Gemini CLI writes to project `.gemini/settings.json` — keep local configs out of git.)*

**Codex CLI** (`~/.codex/config.toml`):
```bash
# Public / OAuth remote servers (then run /mcp inside Codex to authenticate)
codex mcp add mcp-in-ua --url https://mcp.in.ua/mcp
codex mcp add serpstat --url https://mcp.serpstat.com/mcp
```

---

## 8. Read-Only Smoke-Test Prompts (Verify After Connecting)

Give the user the matching read-only verification prompt right after setup:

- **MCP in UA:** `"Знайди офіційні віддалені MCP-сервери для українських банків і фінансів."`
- **Silpo:** `"Перевір мій баланс балабонусів у Сільпо та доступні слоти доставки на збережену адресу."`
- **Nova Post:** `"Знайди найближчі поштомати Нової пошти у Києві біля Хрещатика."`
- **Uklon:** `"Розрахуй орієнтовну вартість поїздки Uklon у Києві від Південного вокзалу до Хрещатика та порівняй класи авто."`
- **mono-ecom:** `"Покажи мої останні замовлення в monoмаркеті або активні оголошення на monoбазарі."`
- **Abitly:** `"Використай Abitly MCP. Перевір мій статус доступу та залишок кредитів."`
- **SendPulse:** `"Покажи список моїх адресних книг і активних чат-ботів у SendPulse (нічого не надсилай)."`
- **Djinni:** `"Перевір мій профіль кандидата на Djinni та покажи 5 релевантних вакансій (відгуки не надсилай)."`
- **Serpstat:** `"Перевір залишок моїх API-кредитів у Serpstat (get_credits_stats) та список доступних пошукових баз."`
- **Merit Legal:** `"Знайди чинну редакцію статті 11 Конституції України або перевір доступні реєстри через Merit Legal."`
