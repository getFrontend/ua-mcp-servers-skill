# Education Playbook: Abitly MCP (`https://abitly.org/api/mcp`)

- **Trust Tier:** Tier 1 — First-Party Official Remote MCP (launched December 2026)
- **Verified Endpoint:** `https://abitly.org/api/mcp`
- **Auth:** Abitly account OAuth in browser.
- **Data Coverage (as of Dec 2026 snapshot):**
  - **ЄДЕБО:** 12,883 bachelor's offers after school, 11,189 master's offers after bachelor's, 205 master's offers after school, tuition & admission campaigns.
  - **УЦОЯО:** ZNO / NMT statistics covering **2018–2026** (359,981 registered NMT 2026 participants).
  - **Abitly Calculator:** Official **NMT-2026** competitive score (конкурсний бал) coefficients & formula.
  - **University Programs:** 1,748 educational programs across 8 universities (disciplines, ECTS credits, syllabi).

## Credit Economy (Critical — Protect User Quota)

Abitly uses a monthly credit quota:
- **Free plan:** 50 credits / month (0 UAH)
- **Abitly Pro:** 300 credits / month (200 UAH / month)

Because **one complex chat question can trigger multiple tool calls**, always separate **0-credit** calls from **paid** calls:

### Free Tools (0 Credits — Use Liberally First)
- `abitly_access_status` — Check plan tier and remaining credit balance.
- `abitly_calculate_nmt_score` — Compute NMT-2026 competitive score (конкурсний бал) from user-supplied subject scores.
- `abitly_live_catalog` — Available years and catalog coverage.
- `abitly_live_catalog_facets` — Valid cities, university names/IDs, and specialty codes (**always call before searching!**).
- `abitly_live_specialty_profiles` — Specialty descriptions and metadata.
- `abitly_education_program_catalog` — Coverage of the university program/syllabus catalog.
- `abitly_dataset_status`, `abitly_nmt_dimensions`, `abitly_exam_trends_catalog`, `abitly_university_ranking_catalog` — Dataset availability, regions/categories, trend indicators, and ranking methodologies.
- `abitly_admissions_explain` — Methodology and definitions of admission metrics.
- `abitly_render_view` — Render an already-saved result view in chat.
- **CSV export estimation** — Estimating row count and credit cost is free.

### Paid Tools (1 Credit per Successful Call)
- `abitly_live_search_offers` — Search competitive offers (конкурсні пропозиції).
- `abitly_live_show_offers` — Detailed cards for specific offers.
- `abitly_live_compare_offers` — Side-by-side comparison of offers.
- `abitly_search_education_programs`, `abitly_education_program_details` — Program & syllabus queries.
- `abitly_nmt_visualize`, `abitly_nmt_participant_outcomes`, `abitly_exam_trends` — NMT/ZNO tables, charts, outcomes, and multi-year trends.
- `abitly_rank_universities`, `abitly_admissions_report` — University rankings and aggregated admission reports.
- **School CSV exports:** **1 credit per started 500 rows** (e.g., 820 rows = 2 credits). Always run the free row/cost estimate first and ask for explicit confirmation before exporting.

## Optimal Credit-Saving Workflow

1. **Check inputs & cohort first.**
   - Abitly **never reads personal NMT scores from the user's account**. Ask the user for their 4 NMT subject scores (e.g. українська мова, математика, історія України, вибірковий предмет), target specialty/city, and study level (бакалаврат після школи vs. магістратура після бакалаврату).
2. **Validate filters with free facet tools.**
   - Call `abitly_live_catalog_facets` (and `abitly_calculate_nmt_score` if scores were provided) **before** calling `abitly_live_search_offers`. Never burn paid credits on typos, wrong city strings, or unverified specialty codes.
3. **Run targeted, tightly filtered paid queries.**
   - Combine city, specialty code, study form (денна/заочна), and budget/contract filters into **one** precise `abitly_live_search_offers` call instead of 4–5 broad exploratory calls.
   - If answering the user's request will spend **3+ credits** or trigger a **CSV export**, inform the user of the estimated credit cost first (and check `abitly_access_status` if quota is tight).
4. **Always cite sources & caveat last year's passing scores.**
   - Include the exact Abitly/ЄДЕБО/УЦОЯО source link and dataset snapshot year for every passing score, tuition figure, or percentile.
   - Explicitly remind the user: **previous year's passing budget score is an orientation benchmark, not a guarantee** — final decisions must be verified against official ЄДЕБО, university admission rules, and the applicant's cabinet.

## High-Value Use Cases to Suggest to Users

- **Personal NMT-2026 budget-chance simulator:** Calculate exact competitive score via free `abitly_calculate_nmt_score`, validate city & specialty code via `abitly_live_catalog_facets`, and run one targeted `abitly_live_search_offers` to list programs where last year's passing budget score was below the applicant's score.
- **Contract tuition comparison by city:** Compare full-time vs. part-time contract tuition for a chosen specialty across universities in a target city, sorted cheapest-first (`abitly_live_search_offers` + `abitly_live_compare_offers`).
- **Multi-year NMT/ZNO subject trends:** Analyze how applicant counts and score distributions changed over 2018–2026 (`abitly_exam_trends_catalog` → `abitly_exam_trends` / `abitly_nmt_visualize`).
- **Syllabus & ECTS curriculum audit:** Inspect real courses, ECTS credits, and syllabi across the 8 indexed universities (`abitly_education_program_catalog` → `abitly_search_education_programs` → `abitly_education_program_details`).

## Gotchas

- **Never hallucinate passing scores or tuition from LLM memory** when Abitly MCP is connected — always query live data.
- **Do not mix cohorts or years:** Clearly label bachelor's-after-school vs. master's-after-bachelor's vs. master's-after-school, and state which admission statements (заяви) are counted in enrollment dynamics.
- **Related official education MCP:** For current university student schedules, grades, and academic debts (not admissions), check the official **eZVO** remote server via `mcp.in.ua/mcp`.
