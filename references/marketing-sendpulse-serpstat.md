# Marketing & SEO Playbook: SendPulse & Serpstat

Both servers are **Tier 1 First-Party Official Remote MCPs** over Streamable HTTP.

---

## 1. SendPulse MCP (`https://mcp.sendpulse.com/mcp`)

- **Trust Tier:** Tier 1 — First-Party Official Remote (also listed natively in the official Claude Connectors directory)
- **Auth:** OAuth 2.1 (email + dedicated SendPulse password); also supports API header auth (`X-Client-ID` / client credentials where documented in SendPulse Account Settings → API → MCP).
- **Surface:** **130+ commands** across Email campaigns, Transactional SMTP, Chatbots (Instagram, Facebook, WhatsApp, Telegram, Viber, etc.), CRM (contacts, deals, pipelines, tasks, products), and Online Courses (enrollments, payments, student progress).

### Setup & Auth Gotchas
1. **Google / Social Signup `Invalid credentials` Trap:**
   SendPulse MCP OAuth requires an email and a **dedicated SendPulse password**. If the user signed up with Google or Facebook, OAuth fails with `Invalid credentials`. Direct them to **SendPulse Account Settings** to set a password first, then re-authenticate.
2. **Claude Team / Enterprise Approval:**
   On organization plans, users may see a **Request** button in Claude Connectors. A workspace Owner must approve SendPulse for the org before members can connect their individual accounts.
3. **Per-Tool Permission Tightening:**
   Remind users they can restrict write/send tools directly in Claude under **Plugins → Your plugins → SendPulse → Permissions**.

### Safe Operational Workflow
1. **Inspect before mutating:** Read existing address books, contact segments, chatbot bots/dialogs, CRM pipelines, or course lists to obtain exact numeric IDs and audience sizes.
2. **Mandatory confirmation before ANY outbound message or bulk edit:**
   Never fire an email campaign, transactional blast, SMS, web push, or chatbot message automatically. Always present:
   - Exact channel & bot / sender address
   - Target audience / mailing list ID and **exact recipient count**
   - Subject line / full message copy preview
   - Send mode (immediate vs. scheduled date/time & timezone)
   Wait for explicit user confirmation before calling the send/schedule tool.
3. **Never ask for SendPulse passwords or API secrets in chat** — always direct users to browser OAuth or local config headers.

---

## 2. Serpstat MCP (`https://mcp.serpstat.com/mcp`)

- **Trust Tier:** Tier 1 — First-Party Official Remote MCP
- **Surface:** **128 SEO tools** covering domain analysis, keyword research, competitor gaps, backlinks, technical site audits, and rank tracking. Works natively in Ukrainian, English, and other languages.

### Dual Auth Model (Choose Based on Use Case)
| Mode | How It Works | Best For |
| :--- | :--- | :--- |
| **OAuth (Browser)** | Add `https://mcp.serpstat.com/mcp` and authorize in browser. | Interactive chat sessions (Claude Web/Desktop/Mobile, ChatGPT). Zero local secrets. |
| **API Token Header** | Send `X-Serpstat-Token: <token>` or `Authorization: Bearer <token>` (token from `serpstat.com` → Profile → API). | Permanent developer & agent workflows (Claude Code, Codex CLI, Gemini CLI, headless agents, cron jobs). |

> **Security rule:** Prefer environment variables (`--bearer-token-env-var SERPSTAT_TOKEN` in Codex CLI or `$SERPSTAT_TOKEN` in shell) and user-scoped configs (`-s user` in Gemini CLI) so the API token is never committed to `.gemini/settings.json` or git.

### Credit Conservation Workflow (Critical)
Serpstat API calls consume paid plan credits, and a single vague prompt ("Do a full SEO audit of rozetka.ua") can cause an agent to chain **7–8 expensive API calls automatically**.

1. **Use free metadata calls first:**
   - Call **`get_se_list`** first — it is served directly by the MCP server with **0 API credits** and gives exact valid search engine codes (for example, `g_ua` for Google Ukraine).
   - Call **`get_credits_stats`** to check remaining API credits before launching multi-step competitor or backlink reports.
2. **Scope the analysis explicitly:**
   Ask or confirm the target **search engine / region** (e.g. Google Ukraine vs. US), **result limit** (top 10–20 vs. 1,000 rows), and **specific modules needed** (keywords vs. backlinks vs. site audit) before chaining tools.
3. **Batch & structure output for delivery:**
   Deliver client-ready tables and prioritized action lists so the user does not have to re-query the same dataset.

### Troubleshooting
- **`API Error: Invalid token! (code: -32020)`:** Fires on tool execution (not initial connect). Usually a stray space or expired token — have the user re-copy from Serpstat Profile → API.
- **`401 Unauthorized` on connect:** Header not reaching server. Verify `SERPSTAT_TOKEN` is exported in the active shell or `headers` block is valid JSON.
- **Gemini CLI shows `Disabled`:** Current directory is untrusted; trust the folder or install with `-s user`.
