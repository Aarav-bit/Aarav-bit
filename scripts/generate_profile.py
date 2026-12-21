#!/usr/bin/env python3
"""
Custom Cyberpunk / Dev-Dark GitHub Profile README SVG Generator for Aarav Srivastava (Aarav-bit).
Zero external dependencies (Python 3.10+ stdlib only).

Usage:
  python scripts/generate_profile.py --offline   # Generate SVGs from embedded baseline snapshot
  python scripts/generate_profile.py             # Fetch live GitHub stats (uses GITHUB_TOKEN / GH_STATS_TOKEN if set)
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import textwrap
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
CONFIG_PATH = ROOT / "profile.config.json"

DEFAULT_CONFIG: dict[str, Any] = {
    "username": "Aarav-bit",
    "display_name": "Aarav Srivastava",
    "role": "Frontend & Full-Stack · Python · AI Agents",
    "tagline": "Student crafting products with Python, TypeScript & vibe coding — learning every new tech.",
    "status": "OPEN TO COLLAB · BUILDING IN PUBLIC",
    "terminal": {
        "user": "aarav-bit",
        "focus": "Full-Stack + AI Agents",
        "mode": "vibe_coding --music",
        "status": "shipping daily",
    },
    "about": [
        {
            "label": "// ABOUT",
            "title": "Builder & Student",
            "body": "Turning imagination into fast, useful products. Music on, focus locked, code shipping.",
            "accent": "cyan",
        },
        {
            "label": "// CURRENTLY",
            "title": "Exploring AI Agents",
            "body": "Shipping FluxCred & Field_shift while diving deeper into LLMs and multi-agent workflows.",
            "accent": "amber",
        },
        {
            "label": "// APPROACH",
            "title": "Vibe Coding + Craft",
            "body": "Python & TypeScript first, Jupyter for ML experiments, always picking up the next tool.",
            "accent": "emerald",
        },
    ],
    "featured_repos": [
        {
            "name": "FluxCred",
            "tag": "AGENTIC ESCROW",
            "description": "Autonomous QA and virtual escrow protocol using AI agents to verify gig deliverables and automate trusted instant payouts.",
            "language": "TypeScript",
            "stars": 0,
            "forks": 0,
            "is_fork": False,
        },
        {
            "name": "PostGenius",
            "tag": "ANDROID · LLM",
            "description": "Android app that turns photos into platform-tailored social posts in seconds using Llama 3.3 70B via Groq.",
            "language": "TypeScript",
            "stars": 0,
            "forks": 0,
            "is_fork": False,
        },
        {
            "name": "PROCOVATE",
            "tag": "AI PLATFORM",
            "description": "AI-powered platform to discover, recommend, and collaborate on tech projects with NLP smart search and Innovators Hub.",
            "language": "TypeScript",
            "stars": 0,
            "forks": 0,
            "is_fork": True,
        },
        {
            "name": "Authrix",
            "tag": "DEEPFAKE AI",
            "description": "Real-time video and audio deepfake authentication platform powered by multi-agent architecture and transformer models.",
            "language": "TypeScript",
            "stars": 1,
            "forks": 0,
            "is_fork": False,
        },
    ],
    "tools": [
        {"group": "LANGUAGES", "items": ["TypeScript", "Python", "JavaScript", "HTML / CSS"]},
        {"group": "AI & DATA", "items": ["LLMs", "AI Agents", "Groq", "Jupyter", "scikit-learn"]},
        {"group": "BUILD & SHIP", "items": ["React", "Next.js", "Node.js", "Android", "Git"]},
    ],
    "socials": [
        {"slug": "github", "label": "GitHub", "handle": "@Aarav-bit", "url": "https://github.com/Aarav-bit", "accent": "cyan"},
        {"slug": "email", "label": "Email", "handle": "Connect", "url": "mailto:your-email@example.com", "accent": "amber"},
        {"slug": "linkedin", "label": "LinkedIn", "handle": "Add Profile", "url": "https://linkedin.com/in/your-handle", "accent": "blue"},
        {"slug": "portfolio", "label": "Portfolio", "handle": "Coming Soon", "url": "https://github.com/Aarav-bit?tab=repositories", "accent": "emerald"},
    ],
}

# Language color palette tuned for high contrast in both dark and light modes
LANG_COLORS: dict[str, tuple[str, str]] = {
    "TypeScript": ("#38BDF8", "#0284C7"),
    "Jupyter Notebook": ("#F59E0B", "#D97706"),
    "Python": ("#60A5FA", "#2563EB"),
    "JavaScript": ("#FACC15", "#CA8A04"),
    "CSS": ("#A78BFA", "#7C3AED"),
    "HTML": ("#FB7185", "#E11D48"),
    "Shell": ("#34D399", "#059669"),
    "Other": ("#94A3B8", "#64748B"),
}

THEMES: dict[str, dict[str, Any]] = {
    "dark": {
        "bg": "#070B14",
        "card": "#0D1424",
        "card_alt": "#111B30",
        "card_inset": "#090F1C",
        "border": "#1E3254",
        "border_soft": "#162540",
        "grid": "#13203A",
        "text": "#F1F5F9",
        "text_sub": "#CBD5E1",
        "muted": "#8FA1B8",
        "dim": "#64748B",
        "cyan": "#38BDF8",
        "cyan_glow": "#22D3EE",
        "amber": "#F59E0B",
        "amber_soft": "#FBBF24",
        "emerald": "#34D399",
        "blue": "#60A5FA",
        "indigo": "#818CF8",
        "pill_bg": "#111F38",
        "pill_border": "#21385F",
        "track": "#15223B",
        "heat": ["#111A2E", "#0E3A5F", "#0284C7", "#22D3EE", "#FBBF24"],
        "shadow_opacity": "0.35",
        "glow_opacity": "0.18",
    },
    "light": {
        "bg": "#F8FAFC",
        "card": "#FFFFFF",
        "card_alt": "#F1F5F9",
        "card_inset": "#F8FAFC",
        "border": "#CBD5E1",
        "border_soft": "#E2E8F0",
        "grid": "#E2E8F0",
        "text": "#0F172A",
        "text_sub": "#334155",
        "muted": "#475569",
        "dim": "#64748B",
        "cyan": "#0284C7",
        "cyan_glow": "#06B6D4",
        "amber": "#D97706",
        "amber_soft": "#B45309",
        "emerald": "#059669",
        "blue": "#2563EB",
        "indigo": "#4F46E5",
        "pill_bg": "#F1F5F9",
        "pill_border": "#CBD5E1",
        "track": "#E2E8F0",
        "heat": ["#E2E8F0", "#BAE6FD", "#38BDF8", "#0284C7", "#D97706"],
        "shadow_opacity": "0.08",
        "glow_opacity": "0.10",
    },
}

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Inter', 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def wrap_lines(text: str, width: int, max_lines: int) -> list[str]:
    clean = " ".join(text.split())
    lines = textwrap.wrap(clean, width=width, break_long_words=False, break_on_hyphens=False)
    if len(lines) <= max_lines:
        return lines
    trimmed = lines[:max_lines]
    last = trimmed[-1].rstrip(".,;:- ")
    if len(last) > width - 3:
        last = last[: width - 3].rsplit(" ", 1)[0]
    trimmed[-1] = last + "..."
    return trimmed


def lang_color(lang: str, mode: str) -> str:
    pair = LANG_COLORS.get(lang, LANG_COLORS["Other"])
    return pair[0] if mode == "dark" else pair[1]


def load_config() -> dict[str, Any]:
    if CONFIG_PATH.exists():
        loaded = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        merged = dict(DEFAULT_CONFIG)
        merged.update(loaded)
        return merged
    return dict(DEFAULT_CONFIG)


def make_baseline_data(config: dict[str, Any]) -> dict[str, Any]:
    """Deterministic fallback snapshot matching Aarav-bit's profile screenshot (Dec 2026)."""
    end_date = dt.date(2026, 12, 21)
    # Align start to Sunday 52 weeks before end_date's week so grid is 53 columns
    end_sunday_offset = (end_date.weekday() + 1) % 7
    last_week_start = end_date - dt.timedelta(days=end_sunday_offset)
    start_date = last_week_start - dt.timedelta(weeks=52)

    # Approximate monthly activity curve reflecting the visible contribution graph
    # (quiet early year, bursts in Apr, Jun-Jul, Sep, strong Oct-Dec)
    monthly_weights = {
        1: 0.14, 2: 0.04, 3: 0.03, 4: 0.18,
        5: 0.09, 6: 0.34, 7: 0.36, 8: 0.18,
        9: 0.32, 10: 0.42, 11: 0.45, 12: 0.62,
    }

    days: list[dict[str, Any]] = []
    cur = start_date
    total = 0
    # Simple deterministic hash so pattern looks natural without random module variance
    idx = 0
    while cur <= end_date:
        w = monthly_weights.get(cur.month, 0.15)
        h = ((idx * 1103515245 + 12345) >> 16) & 0x7FFF
        r = h / 32767.0
        count = 0
        if r < w:
            h2 = ((idx * 2654435761 + 7) >> 14) & 0x7FFF
            r2 = h2 / 32767.0
            if r2 > 0.88:
                count = 7
            elif r2 > 0.70:
                count = 4
            elif r2 > 0.42:
                count = 2
            else:
                count = 1
        days.append({"date": cur.isoformat(), "count": count})
        total += count
        cur += dt.timedelta(days=1)
        idx += 1

    # Normalize total nicely near 259 (exact screenshot value)
    active_days_list = [d for d in days if d["count"] > 0]
    active_count = len(active_days_list)
    if active_count > 0:
        diff = 259 - total
        step = max(1, active_count // max(1, abs(diff)))
        i = active_count - 1
        while diff != 0 and i >= 0:
            if diff > 0:
                active_days_list[i]["count"] += 1
                diff -= 1
            elif active_days_list[i]["count"] > 1:
                active_days_list[i]["count"] -= 1
                diff += 1
            i -= step
            if i < 0 and diff != 0:
                i = active_count - 1

    total = sum(d["count"] for d in days)
    longest, current = compute_streaks(days)

    return {
        "username": config["username"],
        "public_repos": 27,
        "stars_earned": 6,
        "followers": 2,
        "total_contributions": 259 if total == 0 else total,
        "active_days": sum(1 for d in days if d["count"] > 0),
        "longest_streak": longest,
        "current_streak": current,
        "languages": [
            {"name": "TypeScript", "percent": 40.0},
            {"name": "Jupyter Notebook", "percent": 37.0},
            {"name": "Python", "percent": 14.0},
            {"name": "JavaScript", "percent": 3.0},
            {"name": "CSS", "percent": 3.0},
            {"name": "Other", "percent": 3.0},
        ],
        "repos": list(config["featured_repos"]),
        "calendar": days,
        "updated_at": end_date.strftime("%b %d, %Y"),
        "source": "snapshot",
    }


def compute_streaks(days: list[dict[str, Any]]) -> tuple[int, int]:
    longest = 0
    running = 0
    for d in days:
        if d["count"] > 0:
            running += 1
            longest = max(longest, running)
        else:
            running = 0

    current = 0
    for d in reversed(days):
        if d["count"] > 0:
            current += 1
        elif current == 0:
            # Allow today to have 0 commits without breaking yesterday's streak
            continue
        else:
            break
    return longest, current


def http_json(url: str, headers: dict[str, str], body: bytes | None = None) -> Any:
    req = urllib.request.Request(url, data=body, headers=headers, method="POST" if body else "GET")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_live_data(config: dict[str, Any]) -> dict[str, Any]:
    username = config["username"]
    token = os.environ.get("GH_STATS_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    base = make_baseline_data(config)

    rest_headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{username}-profile-skin",
    }
    if token:
        rest_headers["Authorization"] = f"Bearer {token}"

    # 1. REST profile
    try:
        user = http_json(f"https://api.github.com/users/{username}", rest_headers)
        base["public_repos"] = int(user.get("public_repos", base["public_repos"]))
        base["followers"] = int(user.get("followers", base["followers"]))
        base["source"] = "rest"
    except Exception as exc:
        print(f"[warn] REST user fetch failed: {exc}", file=sys.stderr)

    # 2. REST repos (stars, languages, featured repo stats)
    try:
        repos: list[dict[str, Any]] = []
        page = 1
        while page <= 5:
            batch = http_json(
                f"https://api.github.com/users/{username}/repos?per_page=100&page={page}&sort=updated",
                rest_headers,
            )
            if not batch:
                break
            repos.extend(batch)
            if len(batch) < 100:
                break
            page += 1

        stars_earned = sum(int(r.get("stargazers_count", 0)) for r in repos if not r.get("fork"))
        base["stars_earned"] = stars_earned

        repo_map = {r["name"].lower(): r for r in repos if "name" in r}
        updated_featured: list[dict[str, Any]] = []
        for feat in config["featured_repos"]:
            live = repo_map.get(feat["name"].lower())
            merged = dict(feat)
            if live:
                merged["stars"] = int(live.get("stargazers_count", merged.get("stars", 0)))
                merged["forks"] = int(live.get("forks_count", merged.get("forks", 0)))
                if live.get("language"):
                    merged["language"] = live["language"]
                merged["is_fork"] = bool(live.get("fork", merged.get("is_fork", False)))
                if not merged.get("description") and live.get("description"):
                    merged["description"] = live["description"]
            updated_featured.append(merged)
        base["repos"] = updated_featured

        # Aggregate byte-weighted languages across non-fork repos
        lang_bytes: dict[str, int] = {}
        for r in repos:
            if r.get("fork") or not r.get("languages_url"):
                continue
            try:
                counts = http_json(r["languages_url"], rest_headers)
                for lang, num in counts.items():
                    lang_bytes[lang] = lang_bytes.get(lang, 0) + int(num)
            except Exception:
                continue

        if lang_bytes:
            total_bytes = sum(lang_bytes.values())
            sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
            top = sorted_langs[:5]
            other_bytes = sum(v for _, v in sorted_langs[5:])
            langs_out = [
                {"name": name, "percent": round(val * 100.0 / total_bytes, 1)}
                for name, val in top
            ]
            if other_bytes > 0:
                langs_out.append({"name": "Other", "percent": round(other_bytes * 100.0 / total_bytes, 1)})
            base["languages"] = langs_out
    except Exception as exc:
        print(f"[warn] REST repos fetch failed: {exc}", file=sys.stderr)

    # 3. GraphQL contribution calendar (requires token)
    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    date
                    contributionCount
                  }
                }
              }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
        try:
            gql = http_json(
                "https://api.github.com/graphql",
                {
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                    "User-Agent": f"{username}-profile-skin",
                },
                payload,
            )
            cal = (
                gql.get("data", {})
                .get("user", {})
                .get("contributionsCollection", {})
                .get("contributionCalendar")
            )
            if cal:
                days = [
                    {"date": d["date"], "count": int(d["contributionCount"])}
                    for w in cal.get("weeks", [])
                    for d in w.get("contributionDays", [])
                ]
                if days:
                    longest, current = compute_streaks(days)
                    base["calendar"] = days
                    base["total_contributions"] = int(cal.get("totalContributions", sum(d["count"] for d in days)))
                    base["active_days"] = sum(1 for d in days if d["count"] > 0)
                    base["longest_streak"] = longest
                    base["current_streak"] = current
                    base["source"] = "graphql"
        except Exception as exc:
            print(f"[warn] GraphQL calendar fetch failed: {exc}", file=sys.stderr)

    base["updated_at"] = dt.datetime.now(dt.timezone.utc).strftime("%b %d, %Y")
    return base


# ---------------------------------------------------------------------------
# SVG Renderers
# ---------------------------------------------------------------------------

def render_hero(config: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    uid = f"hero-{mode}"
    term = config["terminal"]
    name = esc(config["display_name"])
    role = esc(config["role"])
    status = esc(config["status"])
    tag_lines = wrap_lines(config["tagline"], width=54, max_lines=2)
    pill_w = max(240, int(len(config["status"]) * 7.2 + 48))
    cursor_x = int(18 + len(term["mode"]) * 7.0 + 7)

    chips = ["TypeScript", "Python", "AI Agents", "Jupyter"]
    chip_svg = []
    cx = 40
    for chip in chips:
        cw = len(chip) * 7.2 + 22
        chip_svg.append(
            f'<rect x="{cx:.1f}" y="200" width="{cw:.1f}" height="24" rx="12" '
            f'fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
            f'<text x="{cx + cw / 2:.1f}" y="216" font-family="{MONO}" font-size="11" '
            f'fill="{t["text_sub"]}" text-anchor="middle">{esc(chip)}</text>'
        )
        cx += cw + 8

    # Subtle grid lines
    grid_lines = []
    for gx in range(45, 900, 45):
        grid_lines.append(f'<line x1="{gx}" y1="0" x2="{gx}" y2="250" stroke="{t["grid"]}" stroke-width="0.7" opacity="0.55"/>')
    for gy in range(42, 250, 42):
        grid_lines.append(f'<line x1="0" y1="{gy}" x2="900" y2="{gy}" stroke="{t["grid"]}" stroke-width="0.7" opacity="0.55"/>')

    tagline_svg = "".join(
        f'<text x="40" y="{161 + i * 19}" font-family="{SANS}" font-size="13.5" fill="{t["muted"]}">{esc(line)}</text>'
        for i, line in enumerate(tag_lines)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="250" viewBox="0 0 900 250" role="img" aria-label="{name} GitHub profile hero">
  <defs>
    <linearGradient id="{uid}-border" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0.85"/>
      <stop offset="50%" stop-color="{t["indigo"]}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{t["amber"]}" stop-opacity="0.85"/>
    </linearGradient>
    <linearGradient id="{uid}-title" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["text"]}"/>
      <stop offset="68%" stop-color="{t["text"]}"/>
      <stop offset="100%" stop-color="{t["cyan"]}"/>
    </linearGradient>
    <radialGradient id="{uid}-glow1" cx="15%" cy="20%" r="55%">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="{t["glow_opacity"]}"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{uid}-glow2" cx="88%" cy="82%" r="48%">
      <stop offset="0%" stop-color="{t["amber"]}" stop-opacity="{t["glow_opacity"]}"/>
      <stop offset="100%" stop-color="{t["amber"]}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="{uid}-clip">
      <rect x="1" y="1" width="898" height="248" rx="18"/>
    </clipPath>
    <style>
      .{uid}-pulse {{ animation: {uid}-pulse 2.2s ease-in-out infinite; }}
      .{uid}-blink {{ animation: {uid}-blink 1.05s steps(2, start) infinite; }}
      .{uid}-sweep {{ animation: {uid}-sweep 6.5s ease-in-out infinite; }}
      @keyframes {uid}-pulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.35; }}
      }}
      @keyframes {uid}-blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      @keyframes {uid}-sweep {{
        0% {{ transform: translateX(-220px); opacity: 0; }}
        15% {{ opacity: 0.9; }}
        85% {{ opacity: 0.9; }}
        100% {{ transform: translateX(920px); opacity: 0; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#{uid}-clip)">
    <rect width="900" height="250" fill="{t["card"]}"/>
    {''.join(grid_lines)}
    <rect width="900" height="250" fill="url(#{uid}-glow1)"/>
    <rect width="900" height="250" fill="url(#{uid}-glow2)"/>
    <!-- Animated top accent sweep -->
    <rect class="{uid}-sweep" x="0" y="0" width="220" height="3" fill="url(#{uid}-border)"/>
  </g>

  <rect x="1" y="1" width="898" height="248" rx="18" fill="none" stroke="url(#{uid}-border)" stroke-width="1.5"/>

  <!-- Status pill -->
  <rect x="40" y="28" width="{pill_w}" height="24" rx="12" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>
  <circle class="{uid}-pulse" cx="55" cy="40" r="4" fill="{t["emerald"]}"/>
  <text x="67" y="44" font-family="{MONO}" font-size="10.2" font-weight="600" letter-spacing="0.8" fill="{t["emerald"]}">{status}</text>

  <!-- Main Heading -->
  <text x="40" y="103" font-family="{SANS}" font-size="42" font-weight="800" letter-spacing="-0.8" fill="url(#{uid}-title)">{name}</text>

  <!-- Role line -->
  <text x="40" y="133" font-family="{MONO}" font-size="14" font-weight="600" fill="{t["cyan"]}">&gt; {role}</text>

  <!-- Tagline -->
  {tagline_svg}

  <!-- Chips -->
  {''.join(chip_svg)}

  <!-- Right mini terminal HUD -->
  <g transform="translate(574, 34)">
    <rect width="286" height="184" rx="14" fill="{t["card_inset"]}" stroke="{t["border"]}" stroke-width="1.2"/>
    <rect width="286" height="32" rx="14" fill="{t["card_alt"]}"/>
    <rect x="0" y="18" width="286" height="14" fill="{t["card_alt"]}"/>
    <line x1="0" y1="32" x2="286" y2="32" stroke="{t["border_soft"]}" stroke-width="1"/>
    <circle cx="18" cy="16" r="4.5" fill="{t["amber"]}"/>
    <circle cx="34" cy="16" r="4.5" fill="{t["cyan"]}"/>
    <circle cx="50" cy="16" r="4.5" fill="{t["emerald"]}"/>
    <text x="150" y="20" font-family="{MONO}" font-size="10.5" fill="{t["dim"]}" text-anchor="middle">aarav@github:~</text>

    <text x="18" y="59" font-family="{MONO}" font-size="11.5" fill="{t["dim"]}">$</text>
    <text x="32" y="59" font-family="{MONO}" font-size="11.5" fill="{t["cyan"]}">whoami</text>
    <text x="18" y="77" font-family="{MONO}" font-size="11.5" fill="{t["text"]}">{esc(term["user"])}</text>

    <text x="18" y="102" font-family="{MONO}" font-size="11.5" fill="{t["dim"]}">$</text>
    <text x="32" y="102" font-family="{MONO}" font-size="11.5" fill="{t["cyan"]}">focus</text>
    <text x="18" y="120" font-family="{MONO}" font-size="11.5" fill="{t["amber_soft"]}">{esc(term["focus"])}</text>

    <text x="18" y="145" font-family="{MONO}" font-size="11.5" fill="{t["dim"]}">$</text>
    <text x="32" y="145" font-family="{MONO}" font-size="11.5" fill="{t["cyan"]}">mode</text>
    <text x="18" y="163" font-family="{MONO}" font-size="11.5" fill="{t["emerald"]}">{esc(term["mode"])}</text>
    <rect class="{uid}-blink" x="{min(cursor_x, 266)}" y="152" width="7" height="13" rx="1" fill="{t["amber"]}"/>
  </g>
</svg>
'''


def render_about(config: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    uid = f"about-{mode}"
    cards = config["about"][:3]
    accent_map = {"cyan": t["cyan"], "amber": t["amber"], "emerald": t["emerald"]}

    tile_w = 288
    gap = 18
    tiles_svg = []
    for i, c in enumerate(cards):
        x = i * (tile_w + gap)
        acc = accent_map.get(c.get("accent", "cyan"), t["cyan"])
        lines = wrap_lines(c["body"], width=36, max_lines=3)
        body_svg = "".join(
            f'<text x="{x + 22}" y="{98 + j * 19}" font-family="{SANS}" font-size="12.8" fill="{t["muted"]}">{esc(line)}</text>'
            for j, line in enumerate(lines)
        )
        tiles_svg.append(
            f'''<g>
    <rect x="{x + 1}" y="1" width="{tile_w - 2}" height="162" rx="14" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.2"/>
    <rect x="{x + 22}" y="1" width="52" height="3" rx="1.5" fill="{acc}"/>
    <text x="{x + 22}" y="34" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="1.1" fill="{acc}">{esc(c["label"])}</text>
    <text x="{x + 22}" y="66" font-family="{SANS}" font-size="18.5" font-weight="700" fill="{t["text"]}">{esc(c["title"])}</text>
    {body_svg}
  </g>'''
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="164" viewBox="0 0 900 164" role="img" aria-label="About {esc(config["display_name"])}">
  <defs>
    <linearGradient id="{uid}-bg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t["amber"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  {''.join(tiles_svg)}
</svg>
'''


def render_stats(data: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    uid = f"stats-{mode}"
    metrics = [
        ("PUBLIC REPOS", f"{data['public_repos']}", "active repositories", t["cyan"], 0.78),
        ("STARS EARNED", f"{data['stars_earned']}", "across public repos", t["amber"], 0.56),
        ("CONTRIBUTIONS", f"{data['total_contributions']}", "in the last year", t["emerald"], 0.88),
        ("ACTIVE DAYS", f"{data['active_days']}", f"longest streak: {data['longest_streak']}d", t["indigo"], 0.72),
    ]

    tile_w = 201
    gap = 16
    tiles = []
    for i, (label, val, sub, color, pct) in enumerate(metrics):
        x = 24 + i * (tile_w + gap)
        bar_w = int((tile_w - 36) * pct)
        tiles.append(
            f'''<g>
    <rect x="{x}" y="52" width="{tile_w}" height="106" rx="12" fill="{t["card_inset"]}" stroke="{t["border_soft"]}" stroke-width="1"/>
    <text x="{x + 18}" y="76" font-family="{MONO}" font-size="10" font-weight="700" letter-spacing="0.9" fill="{t["dim"]}">{esc(label)}</text>
    <text x="{x + 18}" y="114" font-family="{SANS}" font-size="31" font-weight="800" fill="{color}">{esc(val)}</text>
    <rect x="{x + 18}" y="128" width="{tile_w - 36}" height="4" rx="2" fill="{t["track"]}"/>
    <rect x="{x + 18}" y="128" width="{bar_w}" height="4" rx="2" fill="{color}"/>
    <text x="{x + 18}" y="146" font-family="{SANS}" font-size="11" fill="{t["muted"]}">{esc(sub)}</text>
  </g>'''
        )

    source_badge = "LIVE SYNC" if data.get("source") in ("graphql", "rest") else "AUTO-SYNC READY"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="178" viewBox="0 0 900 178" role="img" aria-label="GitHub profile telemetry">
  <defs>
    <linearGradient id="{uid}-b" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0.7"/>
      <stop offset="50%" stop-color="{t["border"]}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t["amber"]}" stop-opacity="0.7"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="898" height="176" rx="16" fill="{t["card"]}" stroke="url(#{uid}-b)" stroke-width="1.3"/>
  <text x="24" y="34" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.2" fill="{t["cyan"]}">// TELEMETRY &amp; SIGNAL</text>
  <text x="876" y="34" font-family="{MONO}" font-size="10.2" fill="{t["dim"]}" text-anchor="end">{esc(source_badge)} · {esc(data["updated_at"])}</text>
  {''.join(tiles)}
</svg>
'''


def render_project_card(repo: dict[str, Any], mode: str, idx: int) -> str:
    t = THEMES[mode]
    uid = f"proj-{slugify(repo['name'])}-{mode}"
    accent = [t["cyan"], t["amber"], t["indigo"], t["emerald"]][idx % 4]
    lc = lang_color(repo.get("language", "Other"), mode)
    tag = repo.get("tag", "PROJECT")
    tag_w = max(72, len(tag) * 6.8 + 18)
    desc_lines = wrap_lines(repo.get("description", ""), width=50, max_lines=3)
    desc_svg = "".join(
        f'<text x="24" y="{78 + i * 19}" font-family="{SANS}" font-size="12.7" fill="{t["muted"]}">{esc(line)}</text>'
        for i, line in enumerate(desc_lines)
    )
    fork_note = f"  ·  ⑂ {repo.get('forks', 0)}"
    star_note = f"★ {repo.get('stars', 0)}"
    if repo.get("is_fork"):
        footer_meta = f"{repo.get('language', 'Code')}  ·  {star_note}  ·  fork"
    else:
        footer_meta = f"{repo.get('language', 'Code')}  ·  {star_note}{fork_note}"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="172" viewBox="0 0 440 172" role="img" aria-label="{esc(repo["name"])} project card">
  <defs>
    <radialGradient id="{uid}-g" cx="100%" cy="0%" r="55%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{t["glow_opacity"]}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="{uid}-c">
      <rect x="1" y="1" width="438" height="170" rx="15"/>
    </clipPath>
  </defs>
  <g clip-path="url(#{uid}-c)">
    <rect width="440" height="172" fill="{t["card"]}"/>
    <rect width="440" height="172" fill="url(#{uid}-g)"/>
    <rect x="0" y="0" width="4" height="172" fill="{accent}"/>
  </g>
  <rect x="1" y="1" width="438" height="170" rx="15" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>

  <!-- Repo glyph & Title -->
  <rect x="24" y="23" width="24" height="24" rx="7" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>
  <path d="M31 30.5h4l1.5 1.8H41v7.2H31z" fill="none" stroke="{accent}" stroke-width="1.4" stroke-linejoin="round"/>
  <text x="58" y="41" font-family="{SANS}" font-size="19" font-weight="800" fill="{t["text"]}">{esc(repo["name"])}</text>

  <!-- Category tag -->
  <rect x="{416 - tag_w:.1f}" y="24" width="{tag_w:.1f}" height="22" rx="11" fill="{t["pill_bg"]}" stroke="{accent}" stroke-opacity="0.45" stroke-width="1"/>
  <text x="{416 - tag_w / 2:.1f}" y="38.5" font-family="{MONO}" font-size="9.2" font-weight="700" letter-spacing="0.6" fill="{accent}" text-anchor="middle">{esc(tag)}</text>

  <!-- Description -->
  {desc_svg}

  <!-- Divider + Metadata -->
  <line x1="24" y1="133" x2="416" y2="133" stroke="{t["border_soft"]}" stroke-width="1"/>
  <circle cx="30" cy="152" r="4.5" fill="{lc}"/>
  <text x="42" y="156" font-family="{MONO}" font-size="11.2" fill="{t["text_sub"]}">{esc(footer_meta)}</text>
  <text x="416" y="156" font-family="{MONO}" font-size="11" font-weight="700" fill="{accent}" text-anchor="end">View repo →</text>
</svg>
'''


def render_stack(data: dict[str, Any], config: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    uid = f"stack-{mode}"
    langs = data["languages"][:6]

    bars = []
    stacked_segs = []
    seg_x = 24.0
    seg_total_w = 482.0
    for i, item in enumerate(langs):
        y = 66 + i * 28
        name = item["name"]
        pct = max(0.5, float(item["percent"]))
        lc = lang_color(name, mode)
        track_w = 278
        fill_w = max(8, int(track_w * min(pct, 100.0) / 100.0))
        bars.append(
            f'''<g>
    <circle cx="30" cy="{y + 6}" r="4.2" fill="{lc}"/>
    <text x="42" y="{y + 10}" font-family="{SANS}" font-size="12.5" font-weight="600" fill="{t["text_sub"]}">{esc(name)}</text>
    <rect x="176" y="{y + 2}" width="{track_w}" height="8" rx="4" fill="{t["track"]}"/>
    <rect x="176" y="{y + 2}" width="{fill_w}" height="8" rx="4" fill="{lc}"/>
    <text x="506" y="{y + 10}" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{t["muted"]}" text-anchor="end">{pct:.1f}%</text>
  </g>'''
        )
        sw = max(4.0, seg_total_w * min(pct, 100.0) / 100.0)
        stacked_segs.append(
            f'<rect x="{seg_x:.1f}" y="236" width="{sw:.1f}" height="8" fill="{lc}"/>'
        )
        seg_x += sw

    # Right column: tools groups
    groups_svg = []
    gy = 60
    group_colors = [t["cyan"], t["amber"], t["emerald"]]
    for gi, grp in enumerate(config["tools"][:3]):
        gc = group_colors[gi % 3]
        groups_svg.append(
            f'<text x="546" y="{gy}" font-family="{MONO}" font-size="9.5" font-weight="700" letter-spacing="1" fill="{gc}">{esc(grp["group"])}</text>'
        )
        px = 546
        py = gy + 10
        for item in grp["items"]:
            pw = len(item) * 6.9 + 18
            if px + pw > 878:
                px = 546
                py += 26
            groups_svg.append(
                f'<rect x="{px:.1f}" y="{py}" width="{pw:.1f}" height="21" rx="6" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
                f'<text x="{px + pw / 2:.1f}" y="{py + 14.2}" font-family="{MONO}" font-size="10.2" fill="{t["text_sub"]}" text-anchor="middle">{esc(item)}</text>'
            )
            px += pw + 6
        gy = py + 39

    height = max(230, gy + 12)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" role="img" aria-label="Technical toolkit and language breakdown">
  <defs>
    <linearGradient id="{uid}-b" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="{t["amber"]}" stop-opacity="0.6"/>
    </linearGradient>
    <clipPath id="{uid}-barclip">
      <rect x="24" y="236" width="482" height="8" rx="4"/>
    </clipPath>
  </defs>
  <rect x="1" y="1" width="898" height="{height - 2}" rx="16" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  <text x="24" y="34" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.2" fill="{t["cyan"]}">// LANGUAGE DISTRIBUTION</text>
  <text x="506" y="34" font-family="{MONO}" font-size="10.2" fill="{t["dim"]}" text-anchor="end">public repos · weighted</text>
  <line x1="24" y1="45" x2="506" y2="45" stroke="{t["border_soft"]}" stroke-width="1"/>

  {''.join(bars)}
  <g clip-path="url(#{uid}-barclip)">
    <rect x="24" y="236" width="482" height="8" fill="{t["track"]}"/>
    {''.join(stacked_segs)}
  </g>

  <line x1="526" y1="22" x2="526" y2="{height - 22}" stroke="{t["border_soft"]}" stroke-width="1"/>

  <text x="546" y="34" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.2" fill="{t["amber"]}">// TOOLS &amp; STACK</text>
  <line x1="546" y1="45" x2="876" y2="45" stroke="{t["border_soft"]}" stroke-width="1"/>
  {''.join(groups_svg)}
</svg>
'''


def heat_level(count: int, max_count: int) -> int:
    if count <= 0:
        return 0
    if max_count <= 4:
        return min(4, count)
    ratio = count / max_count
    if ratio >= 0.72:
        return 4
    if ratio >= 0.44:
        return 3
    if ratio >= 0.20:
        return 2
    return 1


def render_heatmap(data: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    uid = f"heat-{mode}"
    days = data["calendar"]
    max_c = max((d["count"] for d in days), default=1)
    palette = t["heat"]

    # Group into columns starting on Sunday
    cell = 12
    gap = 3
    step = cell + gap
    origin_x = 54
    origin_y = 72

    # Build week columns cleanly
    weeks: list[list[dict[str, Any] | None]] = []
    if days:
        first_dt = dt.date.fromisoformat(days[0]["date"])
        pad_start = (first_dt.weekday() + 1) % 7  # Sun=0..Sat=6
        cur_col: list[dict[str, Any] | None] = [None] * pad_start
        for d in days:
            cur_col.append(d)
            if len(cur_col) == 7:
                weeks.append(cur_col)
                cur_col = []
        if cur_col:
            cur_col.extend([None] * (7 - len(cur_col)))
            weeks.append(cur_col)

    # Keep last 53 weeks
    weeks = weeks[-53:]
    cells_svg = []
    month_labels = []
    last_month = None
    last_label_x = -999

    for wi, col in enumerate(weeks):
        x = origin_x + wi * step
        for d in col:
            if d is None:
                continue
            m = int(d["date"][5:7])
            if m != last_month:
                if x - last_label_x >= 34:
                    m_name = dt.date(2026, m, 1).strftime("%b")
                    month_labels.append(
                        f'<text x="{x}" y="{origin_y - 10}" font-family="{MONO}" font-size="9.8" fill="{t["dim"]}">{m_name}</text>'
                    )
                    last_label_x = x
                last_month = m
                break

        for ri, d in enumerate(col):
            if d is None:
                continue
            y = origin_y + ri * step
            lvl = heat_level(int(d["count"]), max_c)
            color = palette[lvl]
            stroke = f' stroke="{t["cyan_glow"]}" stroke-opacity="0.35" stroke-width="0.6"' if lvl >= 3 else ""
            unit = "contribution" if int(d["count"]) == 1 else "contributions"
            cells_svg.append(
                f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{color}"{stroke}>'
                f'<title>{esc(d["date"])}: {d["count"]} {unit}</title></rect>'
            )

    day_labels = [
        (1, "Mon"),
        (3, "Wed"),
        (5, "Fri"),
    ]
    day_svg = "".join(
        f'<text x="{origin_x - 10}" y="{origin_y + ri * step + 10}" font-family="{MONO}" font-size="9.5" fill="{t["dim"]}" text-anchor="end">{lbl}</text>'
        for ri, lbl in day_labels
    )

    legend_svg = [
        f'<text x="720" y="34" font-family="{MONO}" font-size="9.8" fill="{t["dim"]}">Less</text>'
    ]
    for i, c in enumerate(palette):
        legend_svg.append(f'<rect x="{752 + i * 16}" y="25" width="11" height="11" rx="2.5" fill="{c}"/>')
    legend_svg.append(f'<text x="838" y="34" font-family="{MONO}" font-size="9.8" fill="{t["dim"]}">More</text>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="214" viewBox="0 0 900 214" role="img" aria-label="Contribution activity heatmap">
  <defs>
    <linearGradient id="{uid}-b" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="{t["amber"]}" stop-opacity="0.6"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="898" height="212" rx="16" fill="{t["card"]}" stroke="url(#{uid}-b)" stroke-width="1.2"/>

  <text x="24" y="34" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.2" fill="{t["cyan"]}">// CONTRIBUTION HEATMAP</text>
  <text x="234" y="34" font-family="{SANS}" font-size="12" fill="{t["muted"]}">{data["total_contributions"]} contributions in the last year</text>
  {''.join(legend_svg)}

  {''.join(month_labels)}
  {day_svg}
  {''.join(cells_svg)}

  <line x1="24" y1="184" x2="876" y2="184" stroke="{t["border_soft"]}" stroke-width="1"/>
  <text x="24" y="201" font-family="{MONO}" font-size="10.2" fill="{t["muted"]}">Active days: <tspan fill="{t["cyan"]}" font-weight="700">{data["active_days"]}</tspan>  ·  Longest streak: <tspan fill="{t["amber_soft"]}" font-weight="700">{data["longest_streak"]}d</tspan>  ·  Current streak: <tspan fill="{t["emerald"]}" font-weight="700">{data["current_streak"]}d</tspan></text>
  <text x="876" y="201" font-family="{MONO}" font-size="10" fill="{t["dim"]}" text-anchor="end">Synced {esc(data["updated_at"])}</text>
</svg>
'''


def render_social_pill(social: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    accent_map = {
        "cyan": t["cyan"],
        "amber": t["amber"],
        "blue": t["blue"],
        "emerald": t["emerald"],
    }
    acc = accent_map.get(social.get("accent", "cyan"), t["cyan"])
    label = social["label"]
    handle = social["handle"]
    left_w = max(72, int(len(label) * 7.6 + 26))
    right_w = max(86, int(len(handle) * 6.9 + 26))
    w = left_w + right_w

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="36" viewBox="0 0 {w} 36" role="img" aria-label="{esc(label)}: {esc(handle)}">
  <rect x="1" y="1" width="{w - 2}" height="34" rx="10" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  <rect x="1" y="1" width="{left_w}" height="34" rx="10" fill="{t["pill_bg"]}"/>
  <rect x="{left_w - 8}" y="1" width="9" height="34" fill="{t["pill_bg"]}"/>
  <line x1="{left_w}" y1="1" x2="{left_w}" y2="35" stroke="{t["border"]}" stroke-width="1"/>
  <circle cx="15" cy="18" r="3.6" fill="{acc}"/>
  <text x="{left_w / 2 + 6:.1f}" y="22" font-family="{MONO}" font-size="11" font-weight="700" fill="{t["text"]}" text-anchor="middle">{esc(label)}</text>
  <text x="{left_w + right_w / 2:.1f}" y="22" font-family="{SANS}" font-size="11.5" font-weight="600" fill="{acc}" text-anchor="middle">{esc(handle)}</text>
</svg>
'''


def render_footer(config: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    uid = f"footer-{mode}"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="104" viewBox="0 0 900 104" role="img" aria-label="Let's build something together">
  <defs>
    <linearGradient id="{uid}-b" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0.8"/>
      <stop offset="50%" stop-color="{t["indigo"]}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{t["amber"]}" stop-opacity="0.8"/>
    </linearGradient>
    <radialGradient id="{uid}-g" cx="85%" cy="50%" r="45%">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="{t["glow_opacity"]}"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0"/>
    </radialGradient>
    <style>
      .{uid}-p {{ animation: {uid}-p 2.2s ease-in-out infinite; }}
      @keyframes {uid}-p {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.35; }}
      }}
    </style>
  </defs>
  <rect x="1" y="1" width="898" height="102" rx="16" fill="{t["card"]}" stroke="url(#{uid}-b)" stroke-width="1.3"/>
  <rect x="1" y="1" width="898" height="102" rx="16" fill="url(#{uid}-g)"/>

  <text x="32" y="36" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="1.2" fill="{t["amber"]}">// LET&apos;S BUILD NEXT</text>
  <text x="32" y="65" font-family="{SANS}" font-size="20" font-weight="800" fill="{t["text"]}">Open to internships, collabs &amp; ambitious builds.</text>
  <text x="32" y="85" font-family="{SANS}" font-size="12" fill="{t["dim"]}">Custom profile skin · zero third-party watermarks · auto-synced via GitHub Actions</text>

  <rect x="652" y="34" width="216" height="36" rx="18" fill="{t["pill_bg"]}" stroke="{t["cyan"]}" stroke-opacity="0.55" stroke-width="1.2"/>
  <circle class="{uid}-p" cx="674" cy="52" r="4" fill="{t["emerald"]}"/>
  <text x="768" y="56" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{t["cyan"]}" text-anchor="middle">github.com/{esc(config["username"])}</text>
</svg>
'''


def write_svg(filename: str, content: str) -> None:
    path = ASSETS_DIR / filename
    path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate custom GitHub profile SVG assets.")
    parser.add_argument("--offline", action="store_true", help="Use embedded snapshot data without hitting GitHub API.")
    args = parser.parse_args()

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    config = load_config()
    data = make_baseline_data(config) if args.offline else fetch_live_data(config)

    for mode in ("dark", "light"):
        write_svg(f"hero-{mode}.svg", render_hero(config, mode))
        write_svg(f"about-{mode}.svg", render_about(config, mode))
        write_svg(f"stats-{mode}.svg", render_stats(data, mode))
        for idx, repo in enumerate(data["repos"][:4]):
            write_svg(f"project-{slugify(repo['name'])}-{mode}.svg", render_project_card(repo, mode, idx))
        write_svg(f"stack-{mode}.svg", render_stack(data, config, mode))
        write_svg(f"heatmap-{mode}.svg", render_heatmap(data, mode))
        for social in config["socials"]:
            write_svg(f"social-{slugify(social['slug'])}-{mode}.svg", render_social_pill(social, mode))
        write_svg(f"footer-{mode}.svg", render_footer(config, mode))

    print(f"Generated {len(list(ASSETS_DIR.glob('*.svg')))} SVG assets in {ASSETS_DIR} (source={data['source']})")


if __name__ == "__main__":
    main()
