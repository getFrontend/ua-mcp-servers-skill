#!/usr/bin/env python3
"""Generate verified Official-First Ukrainian MCP client configurations.

Read-only, zero-dependency Python 3 standard-library utility for
`ua-mcp-servers-skill`. Performs no file I/O, network requests, or shell
execution — it only prints verified Tier 0 (public catalog) and Tier 1
(first-party official remote) Streamable HTTP configuration text to stdout.
"""

from __future__ import annotations

import argparse
import json
import shlex
import sys
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class McpServer:
    slug: str
    name: str
    tier: str
    domain: str
    url: Optional[str]
    auth: str
    smoke_test_uk: str
    notes: str = ""
    catalog_clients: Tuple[str, ...] = ()


SERVERS: Dict[str, McpServer] = {
    "mcp-in-ua": McpServer(
        slug="mcp-in-ua",
        name="MCP in UA Catalog (Meta-MCP)",
        tier="Tier 0 (Public Registry)",
        domain="Discovery of 99+ UA MCP servers",
        url="https://mcp.in.ua/mcp",
        auth="None (Public Read-Only)",
        smoke_test_uk="Знайди офіційні віддалені MCP-сервери для українських фінансів і права.",
    ),
    "silpo": McpServer(
        slug="silpo",
        name="Silpo (Сільпо)",
        tier="Tier 1 (Official)",
        domain="Grocery retail, cart, loyalty",
        url="https://mcp.silpo.ua/mcp",
        auth="OAuth 2.1 + PKCE",
        smoke_test_uk="Перевір мій баланс балабонусів у Сільпо та доступні слоти доставки на збережену адресу.",
        notes="User-First guardrail: treat the user's budget as a strict ceiling and do not pad the cart for promotional suggestions.",
    ),
    "nova-post": McpServer(
        slug="nova-post",
        name="Nova Post (Нова пошта)",
        tier="Tier 1 (Official)",
        domain="Domestic & international logistics",
        url="https://mcp.novapost.com/mcp",
        auth="OAuth 2.1 / OIDC",
        smoke_test_uk="Знайди найближчі поштомати Нової пошти у Києві біля Хрещатика.",
    ),
    "uklon": McpServer(
        slug="uklon",
        name="Uklon (Уклон)",
        tier="Tier 1 (Official)",
        domain="Urban mobility, ride fare estimates & car classes",
        url=None,
        auth="Built-in ChatGPT & Claude Connectors catalog",
        smoke_test_uk="Розрахуй орієнтовну вартість поїздки Uklon у Києві від Південного вокзалу до Хрещатика та порівняй класи авто.",
        notes=(
            "Directory-only connector (no public standalone HTTP MCP URL published yet — do not invent one). "
            "Estimates & car-class comparison in Ukraine, Uzbekistan, and Albania; ride booking & pickup ETA happen in the Uklon app via «Відкрити маршрут в Uklon»."
        ),
        catalog_clients=("claude-web", "chatgpt"),
    ),
    "mono-ecom": McpServer(
        slug="mono-ecom",
        name="monobank (monoмаркет / monoбазар)",
        tier="Tier 1 (Official)",
        domain="E-commerce shopping & resale (not banking)",
        url="https://ai.monoecom.tech/mcp",
        auth="Phone login",
        smoke_test_uk="Покажи мої останні замовлення в monoмаркеті або активні оголошення на monoбазарі.",
    ),
    "abitly": McpServer(
        slug="abitly",
        name="Abitly (ЄДЕБО & НМТ)",
        tier="Tier 1 (Official)",
        domain="Ukrainian university admissions & NMT",
        url="https://abitly.org/api/mcp",
        auth="Abitly OAuth",
        smoke_test_uk="Використай Abitly MCP. Перевір мій статус доступу та залишок кредитів.",
        notes="Free plan: 50 credits/month; always run free facet/calculator tools first.",
    ),
    "sendpulse": McpServer(
        slug="sendpulse",
        name="SendPulse",
        tier="Tier 1 (Official)",
        domain="Email, chatbots, CRM, online courses",
        url="https://mcp.sendpulse.com/mcp",
        auth="OAuth (email + dedicated password)",
        smoke_test_uk="Покажи список моїх адресних книг і активних чат-ботів у SendPulse (нічого не надсилай).",
        notes="If you signed up via Google/Facebook, set a dedicated password in SendPulse Account Settings first.",
        catalog_clients=("claude-web",),
    ),
    "djinni": McpServer(
        slug="djinni",
        name="Djinni",
        tier="Tier 1 (Official)",
        domain="Ukrainian IT job search & salaries",
        url="https://djinni.co/mcp",
        auth="OAuth",
        smoke_test_uk="Перевір мій профіль кандидата на Djinni та покажи 5 релевантних вакансій (відгуки не надсилай).",
    ),
    "serpstat": McpServer(
        slug="serpstat",
        name="Serpstat",
        tier="Tier 1 (Official)",
        domain="SEO, keywords, competitors, backlinks",
        url="https://mcp.serpstat.com/mcp",
        auth="OAuth (browser sign-in)",
        smoke_test_uk="Перевір залишок моїх API-кредитів у Serpstat (get_credits_stats) та список пошукових баз (get_se_list).",
        notes="Call free get_se_list before paid SEO tools; browser OAuth is used by default (for headless setups, see official Serpstat MCP docs).",
    ),
    "merit-legal": McpServer(
        slug="merit-legal",
        name="Merit Legal",
        tier="Tier 1 (Official)",
        domain="UA legislation by date, courts, state registers",
        url="https://law.merit.legal/mcp",
        auth="OAuth (Read-Only)",
        smoke_test_uk="Перевір доступні реєстри в Merit Legal та знайди чинну редакцію статті 11 Конституції України.",
    ),
}

PRESETS: Dict[str, List[str]] = {
    "starter": ["mcp-in-ua", "silpo", "nova-post"],
    "retail": ["silpo", "mono-ecom", "nova-post"],
    "marketing": ["sendpulse", "serpstat"],
    "career-edu": ["djinni", "abitly"],
    "legal": ["merit-legal", "mcp-in-ua"],
    "all-official": [slug for slug, server in SERVERS.items() if server.url],
}

SUPPORTED_CLIENTS = (
    "claude-code",
    "antigravity",
    "cursor",
    "vscode",
    "gemini-cli",
    "codex",
    "claude-web",
    "chatgpt",
)


def resolve_servers(servers_arg: str | None, preset_arg: str | None) -> List[McpServer]:
    slugs: List[str] = []
    if preset_arg:
        slugs.extend(PRESETS[preset_arg])
    if servers_arg:
        for raw in servers_arg.split(","):
            slug = raw.strip().lower()
            if not slug:
                continue
            if slug not in SERVERS:
                valid = ", ".join(SERVERS.keys())
                raise SystemExit(
                    f"Unknown server slug '{slug}'. Verified official slugs: {valid}\n"
                    "Tip: For other Ukrainian servers, connect 'mcp-in-ua' (https://mcp.in.ua/mcp) "
                    "and run search_servers(origin='official')."
                )
            slugs.append(slug)

    if not slugs:
        slugs = list(PRESETS["starter"])

    # Deduplicate preserving order
    seen = set()
    ordered: List[McpServer] = []
    for slug in slugs:
        if slug not in seen:
            seen.add(slug)
            ordered.append(SERVERS[slug])
    return ordered


def _split_http_and_directory(
    servers: List[McpServer],
) -> Tuple[List[McpServer], List[McpServer]]:
    http_servers = [s for s in servers if s.url]
    directory_only = [s for s in servers if not s.url]
    return http_servers, directory_only


def _directory_skip_lines(directory_only: List[McpServer]) -> List[str]:
    if not directory_only:
        return []
    lines = ["# Directory-only official connectors (no public standalone MCP URL yet — do not invent one):"]
    for s in directory_only:
        clients = ", ".join(s.catalog_clients) if s.catalog_clients else "built-in connector catalogs"
        lines.append(
            f"# - [{s.slug}] {s.name}: connect via {clients} ({s.auth})."
        )
    return lines


def render_list() -> str:
    http_servers, directory_only = _split_http_and_directory(list(SERVERS.values()))
    lines = [
        "Verified Official-First Ukrainian MCP Servers (Streamable HTTP):",
        "",
        f"{'SLUG':<13} {'TIER':<24} {'AUTH':<32} URL",
        "-" * 108,
    ]
    for s in http_servers:
        lines.append(f"{s.slug:<13} {s.tier:<24} {s.auth:<32} {s.url}")
    if directory_only:
        lines.append("")
        lines.append("Official Directory-Only Connectors (No Public Standalone URL Yet):")
        lines.append("")
        lines.append(f"{'SLUG':<13} {'TIER':<24} {'CATALOGS':<32} AUTH")
        lines.append("-" * 108)
        for s in directory_only:
            catalogs = ", ".join(s.catalog_clients)
            lines.append(f"{s.slug:<13} {s.tier:<24} {catalogs:<32} {s.auth}")
    lines.append("")
    lines.append("Presets: " + ", ".join(f"{k} ({','.join(v)})" for k, v in PRESETS.items()))
    return "\n".join(lines)


def render_claude_code(servers: List[McpServer]) -> str:
    http_servers, directory_only = _split_http_and_directory(servers)
    lines: List[str] = []
    if http_servers:
        lines.append("# Claude Code CLI commands (Streamable HTTP, OAuth-first):")
        for s in http_servers:
            lines.append(f"claude mcp add --transport http {s.slug} {s.url}")
        lines.append("")
        lines.append("# Then inside Claude Code, run /mcp -> select server -> Authenticate.")
    if directory_only:
        if lines:
            lines.append("")
        lines.extend(_directory_skip_lines(directory_only))
    return "\n".join(lines)


def render_json_config(
    client: str, servers: List[McpServer], json_only: bool = False
) -> str:
    http_servers, directory_only = _split_http_and_directory(servers)
    if client == "vscode":
        root_key = "servers"
        target_file = ".vscode/mcp.json"
    elif client == "antigravity":
        root_key = "mcpServers"
        target_file = "~/.gemini/config/mcp_config.json"
    else:  # cursor
        root_key = "mcpServers"
        target_file = "~/.cursor/mcp.json (or .cursor/mcp.json)"

    if not http_servers:
        if json_only:
            skipped = ", ".join(s.slug for s in directory_only)
            raise SystemExit(
                f"Cannot emit JSON config: {skipped} is/are directory-only official connector(s) "
                "with no public standalone MCP URL yet. Use --client claude-web or --client chatgpt."
            )
        return "\n".join(_directory_skip_lines(directory_only))

    entries: Dict[str, dict] = {}
    for s in http_servers:
        entry: dict = {}
        if client == "vscode":
            entry["type"] = "http"
        entry["url"] = s.url
        entries[s.slug] = entry

    payload = {root_key: entries}
    serialized = json.dumps(payload, indent=2, ensure_ascii=False)
    if json_only:
        return serialized
    parts = [f"# Target file: {target_file}", serialized]
    if directory_only:
        parts.append("")
        parts.extend(_directory_skip_lines(directory_only))
    return "\n".join(parts)


def render_gemini_cli(servers: List[McpServer]) -> str:
    http_servers, directory_only = _split_http_and_directory(servers)
    lines: List[str] = []
    if http_servers:
        lines.append("# Gemini CLI commands (user scope -> ~/.gemini/settings.json):")
        for s in http_servers:
            lines.append(f"gemini mcp add -s user -t http {s.slug} {s.url}")
        lines.append("")
        lines.append("# Verify with: gemini mcp list")
    if directory_only:
        if lines:
            lines.append("")
        lines.extend(_directory_skip_lines(directory_only))
    return "\n".join(lines)


def render_codex(servers: List[McpServer]) -> str:
    http_servers, directory_only = _split_http_and_directory(servers)
    lines: List[str] = []
    if http_servers:
        lines.append("# Codex CLI commands (~/.codex/config.toml):")
        for s in http_servers:
            lines.append(f"codex mcp add {s.slug} --url {shlex.quote(s.url or '')}")
        lines.append("")
        lines.append("# Verify with: codex mcp list (then /mcp inside Codex to authenticate OAuth servers)")
    if directory_only:
        if lines:
            lines.append("")
        lines.extend(_directory_skip_lines(directory_only))
    return "\n".join(lines)


def render_web_connectors(client: str, servers: List[McpServer]) -> str:
    title = "Claude Web / Desktop" if client == "claude-web" else "ChatGPT Web / Desktop"
    nav = (
        "Settings -> Plugins / Connectors (or Customize -> Connectors)"
        if client == "claude-web"
        else "Plugins / Connectors (or Settings -> Plugins / Connectors)"
    )
    lines = [f"# {title} setup", f"# Open: {nav}", ""]
    for s in servers:
        lines.append(f"- Name: {s.name}")
        if s.url is None:
            if client in s.catalog_clients:
                path = (
                    f'Settings -> Plugins / Connectors -> search "{s.name.split(" (")[0]}" -> Connect'
                    if client == "claude-web"
                    else f'Plugins / Connectors -> search "{s.name.split(" (")[0]}" -> Connect'
                )
                lines.append(f"  Install: {path}  [Official directory only; no public standalone URL yet]")
            else:
                lines.append("  Install: Not available via custom URL yet; check official vendor catalogs.")
            lines.append(f"  Auth: {s.auth}")
        else:
            extra = ""
            if client in s.catalog_clients:
                extra = "  [Also available directly in the official Connectors directory]"
            lines.append(f"  URL:  {s.url}")
            lines.append(f"  Auth: {s.auth}{extra}")
        if s.notes:
            lines.append(f"  Note: {s.notes}")
    return "\n".join(lines)


def render_smoke_tests(servers: List[McpServer]) -> str:
    lines = ["", "# Read-only smoke-test prompts (safe to run right after connecting):"]
    for s in servers:
        lines.append(f'- [{s.slug}] "{s.smoke_test_uk}"')
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate verified Official-First OAuth Ukrainian MCP configs for AI clients."
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all verified Tier 0/1 official servers and presets.",
    )
    parser.add_argument(
        "--client",
        choices=SUPPORTED_CLIENTS,
        default="claude-code",
        help="Target AI client format (default: claude-code).",
    )
    parser.add_argument(
        "--servers",
        help="Comma-separated official server slugs (e.g. silpo,nova-post,mcp-in-ua).",
    )
    parser.add_argument(
        "--preset",
        choices=tuple(PRESETS.keys()),
        help="Predefined bundle of verified official servers.",
    )
    parser.add_argument(
        "--smoke-tests",
        action="store_true",
        help="Append read-only Ukrainian smoke-test prompts for each selected server.",
    )
    parser.add_argument(
        "--json-only",
        action="store_true",
        help="Emit pure JSON without comments or notes (for antigravity, cursor, vscode).",
    )
    return parser


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list:
        print(render_list())
        return 0

    selected = resolve_servers(args.servers, args.preset)

    if args.client == "claude-code":
        output = render_claude_code(selected)
    elif args.client in ("antigravity", "cursor", "vscode"):
        output = render_json_config(
            args.client, selected, json_only=args.json_only
        )
    elif args.client == "gemini-cli":
        output = render_gemini_cli(selected)
    elif args.client == "codex":
        output = render_codex(selected)
    else:
        output = render_web_connectors(args.client, selected)

    print(output)

    if args.json_only:
        return 0

    notes = [f"- [{s.slug}] {s.notes}" for s in selected if s.notes]
    if notes and args.client not in ("claude-web", "chatgpt"):
        print("\n# Service notes:")
        print("\n".join(notes))

    if args.smoke_tests:
        print(render_smoke_tests(selected))

    return 0


if __name__ == "__main__":
    sys.exit(main())
