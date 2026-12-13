# Career & Legal Playbook: Djinni & Merit Legal

Both servers are **Tier 1 First-Party Official Remote MCPs** over Streamable HTTP with OAuth.

---

## 1. Djinni MCP (`https://djinni.co/mcp`)

- **Trust Tier:** Tier 1 — First-Party Official Remote MCP (launched November 2026)
- **Auth:** OAuth via candidate's Djinni account in browser.
- **Capabilities:**
  - Search vacancies matched against the candidate's real Djinni profile
  - Draft tailored cover letters and CV adjustments for specific roles
  - Submit job applications (only after explicit confirmation)
  - Draft and send replies to recruiters
  - View IT salary statistics
  - Update candidate skills, salary expectations, and job-alert subscriptions

### Official vs. Community Disambiguation
Always prefer **`https://djinni.co/mcp`** when the user wants to work with their actual Djinni account.
- Community local servers (`djinni-mcp-dev`, `job-assistant-mcp`) scrape public RSS feeds and store profiles in local SQLite — recommend them **only** if the user explicitly wants anonymous/offline RSS tracking without signing into Djinni.
- For broader Ukrainian IT market salary/stack analytics (30,000+ vacancies across platforms), you can pair Djinni with the official **Zapit.work** remote MCP (discoverable via `mcp.in.ua/mcp`).

### Mandatory Safety & Quality Workflow
1. **Read profile & active threads first.**
   Inspect the candidate's existing profile, target salary, English level, and prior applications before recommending vacancies so you do not suggest mismatched or already-applied roles.
2. **Present a ranked shortlist before drafting applications.**
   Show top 3–5 matching vacancies with: company/role, salary fork (if listed), remote/location terms, why it matches, and any gaps.
3. **Never send applications, recruiter replies, or profile updates automatically.**
   Even though Djinni enforces confirmation on write actions, always show the **exact cover letter / reply text** or **exact profile diff** (new salary expectation, skills, subscriptions) and get explicit user approval first.
4. **Tailor honestly:** Base cover letters strictly on real facts from the candidate's profile/CV — never fabricate years of experience, frameworks, or English proficiency.

---

## 2. Merit Legal MCP (`https://law.merit.legal/mcp`)

- **Trust Tier:** Tier 1 — First-Party Official Remote MCP (`@Merit-Legal`)
- **Auth:** OAuth sign-in in browser.
- **Surface:** **44 read-only tools** covering Ukrainian legislation, court practice, and official state registers.

### Capabilities
- **Point-in-time Ukrainian legislation:** Retrieve exact legal norms in force on **any specific historical date** and compare statutory versions across amendments.
- **Case law & courts:** Search court decisions, including **Supreme Court (Верховний Суд)** practice and legal positions.
- **Business & compliance registers:** Verify Ukrainian companies in state registers (ЄДР), tax & professional registers (including bar/advocacy registers), sanctions lists, and enforcement proceedings (виконавчі провадження).

### Mandatory Verification Workflow
1. **Always specify the reference date for legal questions.**
   Ukrainian tax, martial-law, labor, and commercial norms change frequently. When analyzing a contract, dispute, or past event, explicitly pass the relevant date to inspect the version in force **on that date** (and compare with today's version if relevant).
2. **Preserve `data date` and `staleness` flags in every answer.**
   Merit Legal attaches a data date and staleness indicator to every response. **Always surface both** alongside exact article numbers, case numbers (справа №...), and official register identifiers.
3. **Clarify legal boundaries:**
   Present verified legal citations and register facts clearly, and note that AI legal research assists analysis but does not replace licensed Ukrainian legal counsel (адвокат) for formal representation.

### Related Official Ukrainian Legal MCPs (via `mcp.in.ua/mcp`)
If the user already has a paid subscription to another Ukrainian legal platform, discover via `mcp.in.ua/mcp` (`category: "law"`, `origin: "official"`):
- **LEX (`legal.org.ua`)** — Official remote MCP (ЄДРСР court decisions, versioned laws, open state registers; paid per call from LEX account balance).
- **Mitralex (`mitralex.com`)** — Official remote MCP (legislation by date, court decisions, Supreme Court positions, tax rulings / ІПК).
