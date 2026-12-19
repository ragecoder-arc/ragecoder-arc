#!/usr/bin/env python3
"""Generate Avengers: Doomsday emerald contribution-square GitHub profile SVGs."""

from __future__ import annotations

import datetime as dt
import html
import json
import math
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

# ---------------------------------------------------------------------------
# Configuration (edit freely)
# ---------------------------------------------------------------------------
USERNAME = os.getenv("GITHUB_USERNAME", "ragecoder-arc")
DISPLAY_NAME = "ANKUSH"
TAGLINE = "Cybersecurity Researcher & Tech Nerd"
FOCUS_LINE = "Cybersecurity  ·  Red Teaming  ·  Bug Hunting"
LOCATION = "Bokaro, Jharkhand, India"

ABOUT_COMMITS = [
    ("0c7c047", "(HEAD -> main)", "Hunting web bugs, IDORs & auth flaws on authorized scopes", "2026"),
    ("5d0c8b0", "", "Built redroot — terminal AI agent for hackers & devs", "2026"),
    ("af0c68b", "", "Crafted Scapy tools: ARP spoofer & network scanner", "2026"),
    ("ab0c06c", "", "Built MAC changer & password strength checker in Python", "2026"),
    ("8c8c796", "", "Focus: Red Teaming · Bug Bounty · Penetration Testing", "Active"),
    ("529a0e6", "", "init: Cybersecurity Researcher & Tech Nerd · Bokaro", "2024"),
]

STACK_ITEMS = [
    ("Python", "python"),
    ("Bash", "bash"),
    ("Linux", "linux"),
    ("Git", "git"),
    ("VS Code", "vscode"),
    ("Scapy", "scapy"),
    ("Burp Suite", "burp"),
    ("Nmap", "nmap"),
    ("Nuclei", "nuclei"),
    ("ffuf", "ffuf"),
    ("Semgrep", "semgrep"),
    ("OWASP", "owasp"),
]

PREFERRED_REPOS = [
    ("redroot", ["Python", "AI", "Security", "CLI"]),
    ("arp_spoofer", ["Python", "Scapy", "Networking"]),
    ("arp_network_scanner", ["Python", "Scapy", "Recon"]),
    ("mac_changer_algorithm", ["Python", "Linux", "CLI"]),
]

SOCIAL_LINKS = [
    ("linkedin", "LinkedIn", "arc-cyber-ankush", "https://www.linkedin.com/in/arc-cyber-ankush"),
    ("instagram", "Instagram", "@_redroot_stash", "https://www.instagram.com/_redroot_stash/"),
    ("github", "GitHub", "ragecoder-arc", "https://github.com/ragecoder-arc"),
    ("email", "Email", "ankushkr2125@gmail.com", "mailto:ankushkr2125@gmail.com"),
]

# Avengers: Doomsday / Doctor Doom Emerald Palettes
THEMES = {
    "dark": {
        "bg": "#0d1117",
        "card_bg": "#0b110e",
        "tile_bg": "#101915",
        "border": "#1d382a",
        "divider": "#162a20",
        "text": "#e7f6ed",
        "muted": "#7ba08b",
        "dim": "#4f6f5d",
        "accent": "#2ed573",
        "accent_bright": "#7bed9f",
        "accent_soft": "#1fa05a",
        "badge_bg": "#10281c",
        "badge_border": "#21543a",
        "badge_text": "#6ee7a0",
        # 7-level Doctor Doom emerald scale (0 = empty/shadow, 6 = mystic highlight)
        "levels": [
            "#131c18",
            "#0b3320",
            "#105535",
            "#188250",
            "#25b86e",
            "#4de692",
            "#a7f9c9",
        ],
        "lang_colors": [
            "#4de692",
            "#115c36",
            "#a7f9c9",
            "#1fa05a",
            "#0b3b23",
            "#d3fbe5",
        ],
    },
    "light": {
        "bg": "#ffffff",
        "card_bg": "#f7fbf8",
        "tile_bg": "#eff6f2",
        "border": "#c5ddd0",
        "divider": "#d5e7dd",
        "text": "#0d2016",
        "muted": "#426351",
        "dim": "#6e8e7c",
        "accent": "#137a45",
        "accent_bright": "#0a522d",
        "accent_soft": "#1e9b5a",
        "badge_bg": "#e3f4ea",
        "badge_border": "#9ed0b4",
        "badge_text": "#0d5c33",
        "levels": [
            "#e4ede8",
            "#b8e8cd",
            "#70d09c",
            "#27a063",
            "#147142",
            "#0b4c2b",
            "#052e19",
        ],
        "lang_colors": [
            "#0f5e36",
            "#5ec78e",
            "#06331c",
            "#97dfb8",
            "#27a063",
            "#052e19",
        ],
    },
}

FONT_MONO = "'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
FONT_SANS = "'Inter', ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"

# Bold 5x7 pixel font for crisp block letters
PIXEL_FONT: Dict[str, List[str]] = {
    "A": [
        "01110",
        "10001",
        "10001",
        "11111",
        "10001",
        "10001",
        "10001",
    ],
    "N": [
        "10001",
        "11001",
        "10101",
        "10011",
        "10001",
        "10001",
        "10001",
    ],
    "K": [
        "10001",
        "10010",
        "10100",
        "11000",
        "10100",
        "10010",
        "10001",
    ],
    "U": [
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "01110",
    ],
    "S": [
        "01111",
        "10000",
        "10000",
        "01110",
        "00001",
        "00001",
        "11110",
    ],
    "H": [
        "10001",
        "10001",
        "10001",
        "11111",
        "10001",
        "10001",
        "10001",
    ],
    "R": [
        "11110",
        "10001",
        "10001",
        "11110",
        "10100",
        "10010",
        "10001",
    ],
    "C": [
        "01111",
        "10000",
        "10000",
        "10000",
        "10000",
        "10000",
        "01111",
    ],
    " ": [
        "000",
        "000",
        "000",
        "000",
        "000",
        "000",
        "000",
    ],
}

ROOT = Path(__file__).resolve().parent.parent
PORTRAIT_PATH = ROOT / "assets" / "portrait.jpg"


# ---------------------------------------------------------------------------
# Data Fetching
# ---------------------------------------------------------------------------
def http_get(url: str, accept: str = "application/vnd.github+json") -> str:
    headers = {
        "User-Agent": f"{USERNAME}-profile-generator",
        "Accept": accept,
    }
    token = os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN")
    if token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="replace")


def compute_streaks(cells: List[Tuple[str, int]]) -> Tuple[int, int]:
    """Return (current_streak, longest_streak) from ordered (date, level) pairs."""
    if not cells:
        return 0, 0
    longest = 0
    run = 0
    for _, lvl in cells:
        if lvl > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0

    # Current streak: allow today (last cell) to be 0 if yesterday had activity
    idx = len(cells) - 1
    if cells[idx][1] == 0 and idx > 0:
        idx -= 1
    current = 0
    while idx >= 0 and cells[idx][1] > 0:
        current += 1
        idx -= 1
    return current, longest


def fetch_github_data() -> dict:
    data = {
        "username": USERNAME,
        "public_repos": 7,
        "stars": 0,
        "followers": 0,
        "prs": 0,
        "issues": 0,
        "contributions": 0,
        "current_streak": 0,
        "longest_streak": 0,
        "cells": [],
        "languages": [("Python", 83.5), ("Shell", 16.5)],
        "repos": [],
    }
    try:
        user = json.loads(http_get(f"https://api.github.com/users/{USERNAME}"))
        data["public_repos"] = int(user.get("public_repos", 0))
        data["followers"] = int(user.get("followers", 0))
    except Exception as exc:
        print(f"[warn] user fetch failed: {exc}")

    try:
        raw_repos = json.loads(
            http_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated")
        )
        non_forks = [r for r in raw_repos if not r.get("fork")]
        data["stars"] = sum(int(r.get("stargazers_count", 0)) for r in non_forks)
        lang_bytes: Dict[str, int] = {}
        repo_map = {}
        for r in non_forks:
            repo_map[r["name"]] = r
            try:
                lmap = json.loads(http_get(r["languages_url"]))
                for k, v in lmap.items():
                    lang_bytes[k] = lang_bytes.get(k, 0) + int(v)
            except Exception:
                pass
        total_bytes = sum(lang_bytes.values())
        if total_bytes > 0:
            sorted_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:5]
            data["languages"] = [(k, round(v * 100.0 / total_bytes, 1)) for k, v in sorted_langs]

        chosen = []
        for rname, tags in PREFERRED_REPOS:
            if rname in repo_map:
                r = repo_map[rname]
                chosen.append(
                    {
                        "name": r["name"],
                        "desc": (r.get("description") or "Security & automation project.").strip(),
                        "lang": r.get("language") or "Python",
                        "tags": tags,
                        "stars": int(r.get("stargazers_count", 0)),
                        "url": r.get("html_url", f"https://github.com/{USERNAME}/{r['name']}"),
                    }
                )
        for r in non_forks:
            if len(chosen) >= 4:
                break
            if r["name"] == USERNAME or any(c["name"] == r["name"] for c in chosen):
                continue
            chosen.append(
                {
                    "name": r["name"],
                    "desc": (r.get("description") or "Open-source security utility.").strip(),
                    "lang": r.get("language") or "Python",
                    "tags": [r.get("language") or "Code", "Security"],
                    "stars": int(r.get("stargazers_count", 0)),
                    "url": r.get("html_url", f"https://github.com/{USERNAME}/{r['name']}"),
                }
            )
        data["repos"] = chosen[:4]
    except Exception as exc:
        print(f"[warn] repos fetch failed: {exc}")

    # PRs and Issues count via GitHub Search API
    for key, q in [
        ("prs", f"author:{USERNAME} type:pr"),
        ("issues", f"author:{USERNAME} type:issue"),
    ]:
        try:
            url = f"https://api.github.com/search/issues?q={urllib.parse.quote(q)}"
            res = json.loads(http_get(url))
            data[key] = int(res.get("total_count", 0))
        except Exception as exc:
            print(f"[warn] search {key} failed: {exc}")

    # Real contribution heatmap
    try:
        chtml = http_get(
            f"https://github.com/users/{USERNAME}/contributions",
            accept="text/html",
        )
        m = re.search(r"(\d[\d,]*)\s+contributions?\s+in the last year", chtml)
        if m:
            data["contributions"] = int(m.group(1).replace(",", ""))
        cells = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', chtml)
        if cells:
            parsed = [(d, int(lvl)) for d, lvl in cells]
            parsed.sort(key=lambda x: x[0])
            data["cells"] = parsed
            cur_s, long_s = compute_streaks(parsed)
            data["current_streak"] = cur_s
            data["longest_streak"] = long_s
    except Exception as exc:
        print(f"[warn] contributions fetch failed: {exc}")

    # Fallback repo cards if offline
    if not data["repos"]:
        data["repos"] = [
            {
                "name": "redroot",
                "desc": "Autonomous Terminal AI Agent for Ethical Hackers, Bug Hunters & Developers",
                "lang": "Python",
                "tags": ["Python", "AI", "Security", "CLI"],
                "stars": 0,
                "url": f"https://github.com/{USERNAME}/redroot",
            },
            {
                "name": "arp_spoofer",
                "desc": "ARP Spoofer using Scapy",
                "lang": "Python",
                "tags": ["Python", "Scapy", "Networking"],
                "stars": 0,
                "url": f"https://github.com/{USERNAME}/arp_spoofer",
            },
            {
                "name": "arp_network_scanner",
                "desc": "ARP Network Scanner using Scapy",
                "lang": "Python",
                "tags": ["Python", "Scapy", "Recon"],
                "stars": 0,
                "url": f"https://github.com/{USERNAME}/arp_network_scanner",
            },
            {
                "name": "mac_changer_algorithm",
                "desc": "MAC Address Changer Tool in Python",
                "lang": "Python",
                "tags": ["Python", "Linux", "CLI"],
                "stars": 0,
                "url": f"https://github.com/{USERNAME}/mac_changer_algorithm",
            },
        ]

    return data


# ---------------------------------------------------------------------------
# SVG Helpers
# ---------------------------------------------------------------------------
def esc(s: str) -> str:
    return html.escape(s, quote=True)


def wrap_text(text: str, max_chars: int = 56, max_lines: int = 2) -> List[str]:
    words = text.split()
    lines: List[str] = []
    idx = 0
    while idx < len(words) and len(lines) < max_lines:
        cur = words[idx]
        idx += 1
        while idx < len(words) and len(cur) + 1 + len(words[idx]) <= max_chars:
            cur += " " + words[idx]
            idx += 1
        if len(lines) == max_lines - 1 and idx < len(words):
            while len(cur) > max_chars - 3 and " " in cur:
                cur = cur.rsplit(" ", 1)[0]
            cur = cur.rstrip(".,;-") + "..."
        lines.append(cur)
    return lines


def card_frame(w: int, h: int, t: dict, extra_defs: str = "", extra_style: str = "") -> Tuple[str, str]:
    open_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<defs>
  <filter id="doomGlow" x="-35%" y="-35%" width="170%" height="170%">
    <feGaussianBlur stdDeviation="2.2" result="blur"/>
    <feMerge>
      <feMergeNode in="blur"/>
      <feMergeNode in="SourceGraphic"/>
    </feMerge>
  </filter>
  <filter id="softGlow" x="-25%" y="-25%" width="150%" height="150%">
    <feGaussianBlur stdDeviation="1.4" result="blur"/>
    <feMerge>
      <feMergeNode in="blur"/>
      <feMergeNode in="SourceGraphic"/>
    </feMerge>
  </filter>
  <linearGradient id="accentBar" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0"/>
    <stop offset="25%" stop-color="{t['accent']}" stop-opacity="0.75"/>
    <stop offset="50%" stop-color="{t['accent_bright']}" stop-opacity="1"/>
    <stop offset="75%" stop-color="{t['accent']}" stop-opacity="0.75"/>
    <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
  </linearGradient>
  {extra_defs}
</defs>
<style>
  .mono {{ font-family: {FONT_MONO}; }}
  .sans {{ font-family: {FONT_SANS}; }}
  @keyframes fadeIn {{
    from {{ opacity: 0; }}
    to {{ opacity: 1; }}
  }}
  @keyframes popIn {{
    0% {{ opacity: 0; transform: scale(0.75); }}
    70% {{ opacity: 1; transform: scale(1.06); }}
    100% {{ opacity: 1; transform: scale(1); }}
  }}
  @keyframes slideIn {{
    from {{ opacity: 0; transform: translateX(-8px); }}
    to {{ opacity: 1; transform: translateX(0); }}
  }}
  @keyframes riseIn {{
    from {{ opacity: 0; transform: translateY(6px); }}
    to {{ opacity: 1; transform: translateY(0); }}
  }}
  @keyframes pulse {{
    0%, 100% {{ opacity: 0.55; }}
    50% {{ opacity: 1; }}
  }}
  @keyframes shimmer {{
    0%, 100% {{ opacity: 0.85; }}
    50% {{ opacity: 1; }}
  }}
  @keyframes dotPulse {{
    0%, 100% {{ r: 3.4; opacity: 0.85; }}
    50% {{ r: 4.3; opacity: 1; }}
  }}
  {extra_style}
</style>
<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="12" fill="{t['card_bg']}" stroke="{t['border']}" stroke-width="1.2"/>
<rect x="24" y="0.5" width="{w - 48}" height="1.6" fill="url(#accentBar)" opacity="0.85"/>
"""
    return open_svg, "</svg>\n"


def section_header(x: int, y: int, w: int, title: str, cmd: str, t: dict, right_text: str = "") -> str:
    right_svg = ""
    if right_text:
        right_svg = (
            f'<text x="{w - 24}" y="{y + 11}" text-anchor="end" class="mono" '
            f'font-size="12" font-weight="700" fill="{t["accent_bright"]}">{esc(right_text)}</text>'
        )
    cmd_x = x + 18 + len(title) * 8.6 + 14
    return (
        f'<rect x="{x}" y="{y}" width="11" height="11" rx="2" fill="{t["accent"]}" '
        f'style="animation: pulse 2.8s ease-in-out infinite"/>'
        f'<text x="{x + 18}" y="{y + 10.5}" class="mono" font-size="14" font-weight="700" '
        f'fill="{t["text"]}">{esc(title)}</text>'
        f'<text x="{cmd_x:.1f}" y="{y + 10.5}" class="mono" font-size="11.5" '
        f'fill="{t["muted"]}">{esc(cmd)}</text>'
        f'{right_svg}'
        f'<line x1="24" y1="{y + 22}" x2="{w - 24}" y2="{y + 22}" stroke="{t["divider"]}" stroke-width="1"/>'
    )


# ---------------------------------------------------------------------------
# Card 1: Hero (Pixelated Portrait + Block Name ANKUSH)
# ---------------------------------------------------------------------------
def build_portrait_grid(size: int = 34) -> np.ndarray:
    img = Image.open(PORTRAIT_PATH).convert("L")
    iw, ih = img.size
    # Square crop focused cleanly on face + hair + white shirt collar/tie
    crop_w = int(min(iw, ih * 0.88))
    left = (iw - crop_w) // 2
    top = int(ih * 0.04)
    if top + crop_w > ih:
        top = ih - crop_w
    img = img.crop((left, top, left + crop_w, top + crop_w))
    img = ImageOps.autocontrast(img, cutoff=1.5)
    img = img.filter(ImageFilter.UnsharpMask(radius=1.6, percent=130, threshold=3))
    img = ImageEnhance.Contrast(img).enhance(1.28)
    img = ImageEnhance.Brightness(img).enhance(1.06)
    small = img.resize((size, size), Image.Resampling.LANCZOS)
    arr = np.asarray(small, dtype=np.float32) / 255.0

    # Gentle radial vignette so edges merge smoothly into the Doomsday card
    yy, xx = np.mgrid[0:size, 0:size]
    cx, cy = (size - 1) / 2.0, (size - 1) / 2.0
    dist = np.sqrt(((xx - cx) / (size * 0.56)) ** 2 + ((yy - cy) / (size * 0.58)) ** 2)
    vignette = np.clip(1.0 - 0.55 * (dist ** 2.2), 0.15, 1.0)
    arr = np.clip((arr ** 0.92) * vignette, 0.0, 1.0)

    # Quantize to 0..6
    levels = np.clip(np.round(arr * 6.0).astype(int), 0, 6)
    # Apply subtle ordered Bayer-like dithering feel via slight threshold tweaking
    return levels


def render_hero(t: dict, theme_name: str) -> str:
    w, h = 900, 304
    open_svg, close_svg = card_frame(w, h, t)
    parts = [open_svg]

    # Subtle dot matrix backdrop grid in header corners
    px_size = 34
    sq = 6.2
    gap = 1.0
    pitch = sq + gap
    origin_x = 28
    origin_y = 30
    frame_w = px_size * pitch - gap
    frame_h = px_size * pitch - gap

    # Portrait frame glow border
    parts.append(
        f'<rect x="{origin_x - 6}" y="{origin_y - 6}" width="{frame_w + 12:.1f}" height="{frame_h + 12:.1f}" '
        f'rx="8" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>'
    )

    grid = build_portrait_grid(px_size)
    levels = t["levels"]
    portrait_palette = levels if theme_name == "dark" else list(reversed(levels))
    cx, cy = px_size / 2.0, px_size / 2.0
    for r in range(px_size):
        for c in range(px_size):
            lv = int(grid[r, c])
            x = origin_x + c * pitch
            y = origin_y + r * pitch
            color = portrait_palette[lv]
            # Radial + slight diagonal reveal delay (0.0s -> 1.65s)
            d = math.hypot(c - cx, r - cy) / math.hypot(cx, cy)
            delay = round(0.05 + d * 1.15 + ((r * 7 + c * 13) % 11) * 0.028, 3)
            if lv == 0:
                parts.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{sq}" height="{sq}" rx="1.2" '
                    f'fill="{color}" opacity="0.48"/>'
                )
            elif lv >= 5:
                shimmer_d = round(delay + 1.8 + ((r + c) % 5) * 0.35, 2)
                parts.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{sq}" height="{sq}" rx="1.2" '
                    f'fill="{color}" '
                    f'style="animation: fadeIn 0.35s ease {delay}s backwards, shimmer 3.6s ease-in-out {shimmer_d}s infinite"/>'
                )
            else:
                parts.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{sq}" height="{sq}" rx="1.2" '
                    f'fill="{color}" '
                    f'style="animation: fadeIn 0.32s ease {delay}s backwards"/>'
                )

    # Small corner registration brackets around portrait (tactical HUD feel)
    bx0, by0 = origin_x - 6, origin_y - 6
    bx1, by1 = origin_x + frame_w + 6, origin_y + frame_h + 6
    bl = 14
    bc = t["accent"]
    parts.append(
        f'<g stroke="{bc}" stroke-width="2" fill="none" stroke-linecap="round" opacity="0.9">'
        f'<path d="M{bx0},{by0+bl} L{bx0},{by0} L{bx0+bl},{by0}"/>'
        f'<path d="M{bx1-bl},{by0} L{bx1},{by0} L{bx1},{by0+bl}"/>'
        f'<path d="M{bx0},{by1-bl} L{bx0},{by1} L{bx0+bl},{by1}"/>'
        f'<path d="M{bx1-bl},{by1} L{bx1},{by1} L{bx1},{by1-bl}"/>'
        f'</g>'
    )

    # Tiny status line under portrait
    parts.append(
        f'<text x="{origin_x + frame_w / 2:.1f}" y="{origin_y + frame_h + 19:.1f}" '
        f'text-anchor="middle" class="mono" font-size="9.5" fill="{t["muted"]}" '
        f'style="animation: fadeIn 0.6s ease 0.4s backwards" opacity="0">'
        f'@{USERNAME}  ·  status: <tspan fill="{t["accent_bright"]}">online</tspan></text>'
    )

    # Right side: Top terminal label
    rx = 310
    parts.append(
        f'<rect x="{rx}" y="30" width="9" height="9" rx="1.8" fill="{t["accent"]}" '
        f'style="animation: pulse 2.2s ease-in-out infinite"/>'
        f'<text x="{rx + 15}" y="38.5" class="mono" font-size="11" fill="{t["muted"]}">'
        f'whoami  <tspan fill="{t["dim"]}">// doomsday.emerald</tspan></text>'
        f'<text x="{w - 28}" y="38.5" text-anchor="end" class="mono" font-size="10.5" '
        f'fill="{t["dim"]}">rev 2026</text>'
    )

    # Right side: Big Block Pixel Name ("ANKUSH") made of contribution squares
    nsq = 14.0
    ngap = 2.0
    npitch = nsq + ngap
    ny0 = 58
    nx0 = rx
    cols_cursor = 0
    letter_idx = 0
    for ch in DISPLAY_NAME.upper():
        glyph = PIXEL_FONT.get(ch, PIXEL_FONT[" "])
        gw = len(glyph[0])
        for gr, row in enumerate(glyph):
            for gc, bit in enumerate(row):
                cx_pos = nx0 + (cols_cursor + gc) * npitch
                cy_pos = ny0 + gr * npitch
                if bit == "1":
                    # Vertical Avengers: Doomsday emerald sheen (bright top -> deep bottom)
                    if gr in (0, 1):
                        lv = 6 if (gr == 0 and theme_name == "dark") else 5
                    elif gr in (2, 3):
                        lv = 4
                    elif gr == 4:
                        lv = 3
                    else:
                        lv = 2
                    if theme_name == "light":
                        lv = min(6, max(2, 6 - gr // 2))
                    col = levels[lv]
                    delay = round(0.18 + letter_idx * 0.22 + (gc * 0.045) + (gr * 0.03), 3)
                    glow_attr = ' filter="url(#doomGlow)"' if (theme_name == "dark" and gr <= 1) else ""
                    parts.append(
                        f'<rect x="{cx_pos:.1f}" y="{cy_pos:.1f}" width="{nsq}" height="{nsq}" '
                        f'rx="2.6" fill="{col}"{glow_attr} '
                        f'style="animation: fadeIn 0.26s ease {delay}s backwards"/>'
                    )
                else:
                    # Faint empty contribution square placeholder for authentic graph vibe
                    parts.append(
                        f'<rect x="{cx_pos:.1f}" y="{cy_pos:.1f}" width="{nsq}" height="{nsq}" '
                        f'rx="2.6" fill="{levels[0]}" opacity="0.42"/>'
                    )
        cols_cursor += gw + 1
        letter_idx += 1

    # Subtle glowing horizontal rule under name
    parts.append(
        f'<rect x="{rx}" y="182" width="558" height="1.5" rx="1" fill="url(#accentBar)" opacity="0.8"/>'
    )

    # Tagline + Focus Pill + Location
    parts.append(
        f'<text x="{rx}" y="211" class="sans" font-size="16.5" font-weight="700" fill="{t["text"]}" '
        f'style="animation: slideIn 0.5s ease 1.15s backwards">{esc(TAGLINE)}</text>'
    )
    parts.append(
        f'<rect x="{rx}" y="226" width="352" height="25" rx="6" fill="{t["badge_bg"]}" '
        f'stroke="{t["badge_border"]}" stroke-width="1" '
        f'style="animation: fadeIn 0.5s ease 1.35s backwards"/>'
        f'<text x="{rx + 12}" y="242.5" class="mono" font-size="11.2" font-weight="600" '
        f'fill="{t["badge_text"]}" style="animation: fadeIn 0.5s ease 1.35s backwards">'
        f'▸ {esc(FOCUS_LINE)}</text>'
    )

    # Location pin + coordinates aesthetic
    parts.append(
        f'<g transform="translate({rx}, 266)" style="animation: fadeIn 0.5s ease 1.5s backwards">'
        f'<path d="M6 0C2.7 0 0 2.6 0 5.8 0 10 6 14 6 14s6-4 6-8.2C12 2.6 9.3 0 6 0zm0 8a2.2 2.2 0 1 1 0-4.4 2.2 2.2 0 0 1 0 4.4z" '
        f'fill="{t["accent"]}" transform="scale(0.88)"/>'
        f'<text x="17" y="10.5" class="mono" font-size="11.5" fill="{t["muted"]}">{esc(LOCATION)}</text>'
        f'<text x="228" y="10.5" class="mono" font-size="11.5" fill="{t["dim"]}">·  open to security roles &amp; collabs</text>'
        f'</g>'
    )

    parts.append(close_svg)
    return "".join(parts)


# ---------------------------------------------------------------------------
# Card 2: About (git log --graph)
# ---------------------------------------------------------------------------
def render_about(t: dict) -> str:
    w, h = 900, 268
    open_svg, close_svg = card_frame(w, h, t)
    parts = [open_svg]
    parts.append(section_header(24, 20, w, "about", "git log --graph --oneline", t, "6 commits"))

    gx = 40
    y_start = 74
    row_step = 32
    y_end = y_start + (len(ABOUT_COMMITS) - 1) * row_step

    # Vertical git graph line
    parts.append(
        f'<line x1="{gx}" y1="{y_start}" x2="{gx}" y2="{y_end}" '
        f'stroke="{t["accent_soft"]}" stroke-width="2" opacity="0.65"/>'
    )

    for i, (chash, ref, msg, when) in enumerate(ABOUT_COMMITS):
        cy = y_start + i * row_step
        delay = round(0.15 + i * 0.14, 2)
        dot_color = t["accent_bright"] if i == 0 else t["accent"]
        glow = ' filter="url(#softGlow)"' if i == 0 else ""
        parts.append(
            f'<circle cx="{gx}" cy="{cy}" r="4" fill="{dot_color}" stroke="{t["card_bg"]}" '
            f'stroke-width="1.5"{glow}/>'
        )
        ref_svg = ""
        msg_x = 132
        if ref:
            ref_svg = (
                f'<text x="128" y="{cy + 4}" class="mono" font-size="11.5" font-weight="700" '
                f'fill="{t["accent_bright"]}">{esc(ref)}</text>'
            )
            msg_x = 244
        parts.append(
            f'<g style="animation: slideIn 0.45s ease {delay}s backwards">'
            f'<text x="58" y="{cy + 4}" class="mono" font-size="12" font-weight="700" fill="{t["accent"]}">{esc(chash)}</text>'
            f'{ref_svg}'
            f'<text x="{msg_x}" y="{cy + 4}" class="mono" font-size="12" fill="{t["text"]}">{esc(msg)}</text>'
            f'<text x="{w - 24}" y="{cy + 4}" text-anchor="end" class="mono" font-size="11" fill="{t["dim"]}">{esc(when)}</text>'
            f'</g>'
        )

    parts.append(close_svg)
    return "".join(parts)


# ---------------------------------------------------------------------------
# Card 3: Stack (ls ~/stack | wc -l)
# ---------------------------------------------------------------------------
def stack_icon_svg(icon_key: str, t: dict) -> str:
    """Clean minimal vector badges tailored to Doomsday emerald aesthetic."""
    c1 = t["accent_bright"]
    c2 = t["accent"]
    c3 = t["text"]
    icons = {
        "python": f'<path d="M12 2c-3 0-3 1.4-3 3v2h6v1H7c-2 0-3.5 1.3-3.5 4S5 16 7 16h2v-2c0-2 1.3-3.5 3.5-3.5h5c1.5 0 2.5-1 2.5-2.5V5c0-1.7-1.4-3-4-3h-4zm-1.2 2a1 1 0 1 1 0 2 1 1 0 0 1 0-2z" fill="{c1}"/><path d="M12 22c3 0 3-1.4 3-3v-2H9v-1h8c2 0 3.5-1.3 3.5-4S19 8 17 8h-2v2c0 2-1.3 3.5-3.5 3.5h-5C5 13.5 4 14.5 4 16v3c0 1.7 1.4 3 4 3h4zm1.2-2a1 1 0 1 1 0-2 1 1 0 0 1 0 2z" fill="{c2}"/>',
        "bash": f'<rect x="2" y="4" width="20" height="16" rx="3" fill="none" stroke="{c1}" stroke-width="1.8"/><path d="M6.5 9l3.5 3-3.5 3M12 15h5" stroke="{c2}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
        "linux": f'<circle cx="12" cy="8.5" r="3.5" fill="none" stroke="{c1}" stroke-width="1.8"/><path d="M7.5 20c0-3.5 2-6 4.5-6s4.5 2.5 4.5 6" fill="none" stroke="{c2}" stroke-width="1.8" stroke-linecap="round"/><circle cx="10.8" cy="8" r="0.8" fill="{c3}"/><circle cx="13.2" cy="8" r="0.8" fill="{c3}"/><path d="M11 10.2h2" stroke="{c1}" stroke-width="1.4" stroke-linecap="round"/>',
        "git": f'<circle cx="7" cy="6" r="2.2" fill="none" stroke="{c1}" stroke-width="1.8"/><circle cx="7" cy="18" r="2.2" fill="none" stroke="{c1}" stroke-width="1.8"/><circle cx="17" cy="12" r="2.2" fill="none" stroke="{c2}" stroke-width="1.8"/><path d="M7 8.2v7.6M9.2 6h2.3a3 3 0 0 1 3 3v.8" fill="none" stroke="{c2}" stroke-width="1.8" stroke-linecap="round"/>',
        "vscode": f'<path d="M16.5 3L8 11l-4-3-2 1.2L5.5 12 2 14.8 4 16l4-3 8.5 8 4.5-2V5l-4.5-2zm0 4.5v9L11.5 12l5-4.5z" fill="{c1}" opacity="0.92"/>',
        "scapy": f'<path d="M3 16l4-4 3 3 5-6 3 3 3-4" fill="none" stroke="{c1}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="7" cy="12" r="1.6" fill="{c2}"/><circle cx="15" cy="9" r="1.6" fill="{c3}"/>',
        "burp": f'<path d="M12 2l2.2 6.5H10L12 22l-1.5-6.5h4L12 2z" fill="none" stroke="{c1}" stroke-width="1.8" stroke-linejoin="round"/><path d="M5 6h2m10 12h2M6 12H3m18 0h-3" stroke="{c2}" stroke-width="1.6" stroke-linecap="round"/>',
        "nmap": f'<circle cx="12" cy="12" r="8.5" fill="none" stroke="{c2}" stroke-width="1.6"/><circle cx="12" cy="12" r="4.5" fill="none" stroke="{c1}" stroke-width="1.4" opacity="0.8"/><path d="M12 12l6-5" stroke="{c1}" stroke-width="1.8" stroke-linecap="round"/><circle cx="12" cy="12" r="1.6" fill="{c3}"/>',
        "nuclei": f'<ellipse cx="12" cy="12" rx="9" ry="4" fill="none" stroke="{c1}" stroke-width="1.5" transform="rotate(30 12 12)"/><ellipse cx="12" cy="12" rx="9" ry="4" fill="none" stroke="{c2}" stroke-width="1.5" transform="rotate(-30 12 12)"/><circle cx="12" cy="12" r="2.2" fill="{c1}"/>',
        "ffuf": f'<path d="M4 7h10M4 12h16M4 17h7" stroke="{c1}" stroke-width="2" stroke-linecap="round"/><circle cx="17.5" cy="7" r="2.2" fill="{c2}"/><circle cx="15" cy="17" r="2.2" fill="{c3}"/>',
        "semgrep": f'<path d="M9 6l-5 6 5 6M15 6l5 6-5 6M13.2 4.5l-2.4 15" fill="none" stroke="{c1}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
        "owasp": f'<path d="M12 2.5L4 6v6c0 5 3.4 8.5 8 10 4.6-1.5 8-5 8-10V6l-8-3.5z" fill="none" stroke="{c1}" stroke-width="1.8" stroke-linejoin="round"/><path d="M8.8 12.2l2.3 2.3 4.3-4.6" fill="none" stroke="{c2}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>',
    }
    return icons.get(icon_key, icons["bash"])


def render_stack(t: dict) -> str:
    w, h = 900, 232
    open_svg, close_svg = card_frame(w, h, t)
    parts = [open_svg]
    parts.append(section_header(24, 20, w, "stack", "ls ~/stack | wc -l", t, str(len(STACK_ITEMS))))

    cols = 6
    tw = 132
    th = 74
    gx = 12
    gy = 14
    sx0 = 24
    sy0 = 60

    for idx, (label, icon_key) in enumerate(STACK_ITEMS):
        r = idx // cols
        c = idx % cols
        x = sx0 + c * (tw + gx)
        y = sy0 + r * (th + gy)
        delay = round(0.1 + idx * 0.065, 3)
        parts.append(
            f'<g style="animation: riseIn 0.4s ease {delay}s backwards">'
            f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="9" fill="{t["tile_bg"]}" '
            f'stroke="{t["border"]}" stroke-width="1"/>'
            f'<rect x="{x + 12}" y="{y}" width="{tw - 24}" height="1.5" fill="{t["accent"]}" opacity="0.5"/>'
            f'<g transform="translate({x + tw/2 - 12:.1f}, {y + 14})">{stack_icon_svg(icon_key, t)}</g>'
            f'<text x="{x + tw/2:.1f}" y="{y + 57}" text-anchor="middle" class="mono" '
            f'font-size="11.2" font-weight="600" fill="{t["text"]}">{esc(label)}</text>'
            f'</g>'
        )

    parts.append(close_svg)
    return "".join(parts)


# ---------------------------------------------------------------------------
# Card 4: Stats (Stacked Contribution-Square Bars)
# ---------------------------------------------------------------------------
def render_stats(data: dict, t: dict) -> str:
    w, h = 442, 248
    open_svg, close_svg = card_frame(w, h, t)
    parts = [open_svg]
    parts.append(section_header(24, 20, w, "stats", "", t, f"@{USERNAME}"))

    metrics = [
        ("commits", data["contributions"]),
        ("PRs", data["prs"]),
        ("issues", data["issues"]),
        ("stars", data["stars"]),
        ("repos", data["public_repos"]),
    ]
    max_val = max([v for _, v in metrics] + [1])

    rows_max = 10
    sq = 9.5
    gap = 2.5
    pitch = sq + gap
    bar_cols = 4
    bar_w = bar_cols * pitch - gap
    col_spacing = 76
    x0 = 42
    base_y = 204
    levels = t["levels"]

    for bi, (label, val) in enumerate(metrics):
        bx = x0 + bi * col_spacing
        # At least 1 square visible if val > 0; proportional heights for readability
        if val <= 0:
            filled = 0
        else:
            ratio = math.sqrt(val / max_val)
            filled = max(1, min(rows_max, int(round(ratio * rows_max))))

        for r in range(rows_max):
            ry = base_y - (r + 1) * pitch
            for c in range(bar_cols):
                rx = bx + c * pitch
                if r < filled:
                    lv = min(6, max(2, 2 + int(round((r / max(1, rows_max - 1)) * 4))))
                    delay = round(0.12 + bi * 0.1 + r * 0.055, 3)
                    glow = ' filter="url(#softGlow)"' if (r == filled - 1 and val > 0) else ""
                    parts.append(
                        f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{sq}" height="{sq}" rx="2" '
                        f'fill="{levels[lv]}"{glow} '
                        f'style="animation: fadeIn 0.25s ease {delay}s backwards"/>'
                    )
                else:
                    parts.append(
                        f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{sq}" height="{sq}" rx="2" '
                        f'fill="{levels[0]}" opacity="0.55"/>'
                    )

        top_y = base_y - filled * pitch - 9
        num_delay = round(0.28 + bi * 0.1, 2)
        parts.append(
            f'<text x="{bx + bar_w / 2:.1f}" y="{top_y:.1f}" text-anchor="middle" '
            f'class="mono" font-size="13.5" font-weight="700" fill="{t["accent_bright"]}" '
            f'style="animation: fadeIn 0.35s ease {num_delay}s backwards">{val}</text>'
            f'<text x="{bx + bar_w / 2:.1f}" y="{base_y + 20}" text-anchor="middle" '
            f'class="mono" font-size="11" fill="{t["muted"]}">{esc(label)}</text>'
        )

    parts.append(close_svg)
    return "".join(parts)


# ---------------------------------------------------------------------------
# Card 5: Languages (Waffle Contribution-Square Grid)
# ---------------------------------------------------------------------------
def render_languages(data: dict, t: dict) -> str:
    w, h = 442, 248
    open_svg, close_svg = card_frame(w, h, t)
    parts = [open_svg]
    langs = data["languages"]
    parts.append(section_header(24, 20, w, "languages", "", t, f"{len(langs)} langs"))

    grid_cols = 10
    grid_rows = 6
    total_sq = grid_cols * grid_rows
    sq = 18.0
    gap = 4.0
    pitch = sq + gap
    gx0 = 28
    gy0 = 68

    # Allocate integer squares summing to total_sq
    raw_alloc = [max(1, int(round(pct * total_sq / 100.0))) for _, pct in langs]
    diff = total_sq - sum(raw_alloc)
    if raw_alloc:
        raw_alloc[0] = max(1, raw_alloc[0] + diff)

    colors = t["lang_colors"]
    seq: List[str] = []
    for i, cnt in enumerate(raw_alloc):
        seq.extend([colors[i % len(colors)]] * cnt)
    seq = seq[:total_sq]
    while len(seq) < total_sq:
        seq.append(t["levels"][0])

    for idx, col in enumerate(seq):
        r = idx // grid_cols
        c = idx % grid_cols
        x = gx0 + c * pitch
        y = gy0 + r * pitch
        delay = round(0.1 + c * 0.04 + r * 0.035, 3)
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{sq}" height="{sq}" rx="3.2" '
            f'fill="{col}" style="animation: fadeIn 0.25s ease {delay}s backwards"/>'
        )

    # Legend on the right
    lx = 272
    ly0 = 84
    for i, (lname, pct) in enumerate(langs):
        ly = ly0 + i * 32
        col = colors[i % len(colors)]
        delay = round(0.35 + i * 0.1, 2)
        parts.append(
            f'<g style="animation: slideIn 0.4s ease {delay}s backwards">'
            f'<rect x="{lx}" y="{ly - 9}" width="11" height="11" rx="2.5" fill="{col}"/>'
            f'<text x="{lx + 18}" y="{ly + 1}" class="mono" font-size="12" font-weight="600" '
            f'fill="{t["text"]}">{esc(lname)}</text>'
            f'<text x="{w - 24}" y="{ly + 1}" text-anchor="end" class="mono" font-size="11.5" '
            f'fill="{t["accent_bright"]}">{pct:.1f}%</text>'
            f'</g>'
        )

    # Footer note
    parts.append(
        f'<text x="28" y="220" class="mono" font-size="10.5" fill="{t["dim"]}">'
        f'computed from non-fork repo bytes · updated daily</text>'
    )
    parts.append(close_svg)
    return "".join(parts)


# ---------------------------------------------------------------------------
# Card 6: Streak Heatmap (52 Weeks)
# ---------------------------------------------------------------------------
def render_streak(data: dict, t: dict) -> str:
    w, h = 900, 214
    open_svg, close_svg = card_frame(w, h, t)
    parts = [open_svg]
    parts.append(section_header(24, 20, w, "streak", "contributions --last-year", t))

    cells: List[Tuple[str, int]] = data["cells"]
    if not cells:
        today = dt.date.today()
        cells = [((today - dt.timedelta(days=364 - i)).isoformat(), 0) for i in range(365)]

    # Align cells into week columns (Sun=0 .. Sat=6)
    first_date = dt.date.fromisoformat(cells[0][0])
    start_pad = (first_date.weekday() + 1) % 7
    padded: List[Tuple[str, int]] = [("", -1)] * start_pad + cells
    weeks: List[List[Tuple[str, int]]] = [padded[i : i + 7] for i in range(0, len(padded), 7)]
    if len(weeks) > 53:
        weeks = weeks[-53:]

    sq = 9.8
    gap = 2.6
    pitch = sq + gap
    gx0 = 54
    gy0 = 78
    levels = t["levels"]

    # Day labels
    for lbl, row in [("Mon", 1), ("Wed", 3), ("Fri", 5)]:
        parts.append(
            f'<text x="24" y="{gy0 + row * pitch + 8.5:.1f}" class="mono" font-size="9.5" '
            f'fill="{t["dim"]}">{lbl}</text>'
        )

    # Month labels
    last_month = ""
    for wi, wk in enumerate(weeks):
        for dstr, _ in wk:
            if dstr:
                mo = dt.date.fromisoformat(dstr).strftime("%b")
                if mo != last_month and wi > 0:
                    mx = gx0 + wi * pitch
                    parts.append(
                        f'<text x="{mx:.1f}" y="{gy0 - 10}" class="mono" font-size="9.5" '
                        f'fill="{t["muted"]}">{mo}</text>'
                    )
                    last_month = mo
                elif not last_month:
                    last_month = mo
                break

    # Squares
    for wi, wk in enumerate(weeks):
        for di, (dstr, lvl) in enumerate(wk):
            if lvl < 0:
                continue
            x = gx0 + wi * pitch
            y = gy0 + di * pitch
            # Map GitHub 0..4 levels onto richer Doomsday 0,2,3,4,5 palette
            lv_map = {0: 0, 1: 2, 2: 3, 3: 4, 4: 5}
            mapped = lv_map.get(lvl, 0)
            col = levels[mapped]
            delay = round(0.06 + wi * 0.018 + di * 0.012, 3)
            glow = ' filter="url(#softGlow)"' if mapped >= 4 else ""
            parts.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{sq}" height="{sq}" rx="2" '
                f'fill="{col}"{glow} '
                f'style="animation: fadeIn 0.22s ease {delay}s backwards"/>'
            )

    # Divider before KPI column
    kx_div = 728
    parts.append(
        f'<line x1="{kx_div}" y1="62" x2="{kx_div}" y2="188" stroke="{t["divider"]}" stroke-width="1"/>'
    )

    # Right KPI column
    kpis = [
        (str(data["contributions"]), "total", "last 12 months"),
        (f"{data['current_streak']}d", "current streak", "active run"),
        (f"{data['longest_streak']}d", "longest streak", "best run"),
    ]
    for ki, (val, lbl, sub) in enumerate(kpis):
        ky = 84 + ki * 46
        delay = round(0.45 + ki * 0.14, 2)
        parts.append(
            f'<g style="animation: slideIn 0.4s ease {delay}s backwards">'
            f'<text x="{kx_div + 18}" y="{ky}" class="mono" font-size="19" font-weight="700" '
            f'fill="{t["accent_bright"]}">{esc(val)}</text>'
            f'<text x="{kx_div + 18}" y="{ky + 14}" class="mono" font-size="10.2" '
            f'fill="{t["text"]}">{esc(lbl)}</text>'
            f'<text x="{w - 24}" y="{ky - 2}" text-anchor="end" class="mono" font-size="9.5" '
            f'fill="{t["dim"]}">{esc(sub)}</text>'
            f'</g>'
        )

    # Mini legend at bottom-left
    leg_x = gx0
    leg_y = 180
    parts.append(
        f'<text x="{leg_x}" y="{leg_y + 8}" class="mono" font-size="9.5" fill="{t["dim"]}">Less</text>'
    )
    for li, lv in enumerate([0, 2, 3, 4, 5]):
        parts.append(
            f'<rect x="{leg_x + 32 + li * 13}" y="{leg_y}" width="9.5" height="9.5" rx="2" fill="{levels[lv]}"/>'
        )
    parts.append(
        f'<text x="{leg_x + 101}" y="{leg_y + 8}" class="mono" font-size="9.5" fill="{t["dim"]}">More</text>'
    )

    parts.append(close_svg)
    return "".join(parts)


# ---------------------------------------------------------------------------
# Card 7: Projects (2x2 Pinned Repos)
# ---------------------------------------------------------------------------
def render_projects(data: dict, t: dict) -> str:
    w, h = 900, 266
    open_svg, close_svg = card_frame(w, h, t)
    parts = [open_svg]
    parts.append(section_header(24, 20, w, "projects", "gh repo list --pinned", t, "4 featured"))

    repos = data["repos"][:4]
    cw = 418
    ch = 90
    gx = 16
    gy = 14
    sx0 = 24
    sy0 = 60

    for i, repo in enumerate(repos):
        r = i // 2
        c = i % 2
        x = sx0 + c * (cw + gx)
        y = sy0 + r * (ch + gy)
        delay = round(0.12 + i * 0.1, 2)
        lines = wrap_text(repo["desc"], max_chars=56, max_lines=2)
        desc_svg = "".join(
            f'<text x="{x + 16}" y="{y + 42 + li * 15}" class="mono" font-size="10.8" fill="{t["muted"]}">{esc(line)}</text>'
            for li, line in enumerate(lines)
        )
        tags = "  ·  ".join(repo["tags"][:4])
        parts.append(
            f'<g style="animation: riseIn 0.4s ease {delay}s backwards">'
            f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="9" fill="{t["tile_bg"]}" '
            f'stroke="{t["border"]}" stroke-width="1"/>'
            f'<rect x="{x}" y="{y + 14}" width="2.8" height="{ch - 28}" rx="1.4" fill="{t["accent"]}" opacity="0.85"/>'
            f'<text x="{x + 16}" y="{y + 24}" class="mono" font-size="13" font-weight="700" '
            f'fill="{t["accent_bright"]}">{esc(repo["name"])}</text>'
            f'<rect x="{x + cw - 62}" y="{y + 10}" width="48" height="17" rx="8.5" fill="{t["badge_bg"]}" '
            f'stroke="{t["badge_border"]}" stroke-width="0.9"/>'
            f'<text x="{x + cw - 38}" y="{y + 21.8}" text-anchor="middle" class="mono" '
            f'font-size="9.2" fill="{t["badge_text"]}">Public</text>'
            f'{desc_svg}'
            f'<circle cx="{x + 20}" cy="{y + 74}" r="3.8" fill="{t["accent"]}"/>'
            f'<text x="{x + 29}" y="{y + 77.5}" class="mono" font-size="10" fill="{t["dim"]}">{esc(tags)}</text>'
            f'</g>'
        )

    parts.append(close_svg)
    return "".join(parts)


# ---------------------------------------------------------------------------
# Card 8: Clickable Social Link Badges (individual SVGs!)
# ---------------------------------------------------------------------------
def social_icon_svg(kind: str, color: str) -> str:
    if kind == "linkedin":
        return (
            f'<rect x="2" y="2" width="20" height="20" rx="4" fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<circle cx="7.5" cy="8" r="1.2" fill="{color}"/>'
            f'<path d="M7.5 11v6M11.5 17v-6m0 2c0-1.4 1.1-2.2 2.4-2.2s2.3.8 2.3 2.4V17" '
            f'fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round"/>'
        )
    if kind == "instagram":
        return (
            f'<rect x="2.5" y="2.5" width="19" height="19" rx="5.2" fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<circle cx="12" cy="12" r="4.2" fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<circle cx="17.2" cy="6.8" r="1.2" fill="{color}"/>'
        )
    if kind == "github":
        return (
            f'<path d="M12 2a10 10 0 0 0-3.16 19.49c.5.09.68-.22.68-.48v-1.7c-2.78.6-3.37-1.34-3.37-1.34'
            f'-.45-1.15-1.11-1.46-1.11-1.46-.9-.62.07-.61.07-.61 1 .07 1.53 1.03 1.53 1.03.89 1.52 2.34 1.08 '
            f'2.91.83.09-.65.35-1.08.63-1.33-2.22-.25-4.55-1.11-4.55-4.95 0-1.09.39-1.99 1.03-2.69-.1-.25'
            f'-.45-1.27.1-2.65 0 0 .84-.27 2.75 1.02A9.6 9.6 0 0 1 12 6.84c.85 0 1.71.11 2.51.33 1.91-1.29 '
            f'2.75-1.02 2.75-1.02.55 1.38.2 2.4.1 2.65.64.7 1.03 1.6 1.03 2.69 0 3.85-2.34 4.7-4.57 4.94'
            f'.36.31.68.92.68 1.86v2.75c0 .27.18.58.69.48A10 10 0 0 0 12 2z" fill="{color}"/>'
        )
    return (
        f'<rect x="2.5" y="4.5" width="19" height="15" rx="2.5" fill="none" stroke="{color}" stroke-width="1.8"/>'
        f'<path d="M3.5 6.5L12 13l8.5-6.5" fill="none" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"/>'
    )


def render_social_badge(kind: str, label: str, handle: str, t: dict) -> str:
    w, h = 214, 58
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
        f'<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="10" '
        f'fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>'
        f'<rect x="14" y="0.5" width="{w - 28}" height="1.4" fill="{t["accent"]}" opacity="0.6"/>'
        f'<g transform="translate(15, 17)">{social_icon_svg(kind, t["accent_bright"])}</g>'
        f'<text x="48" y="26.5" class="mono" font-family="{FONT_MONO}" font-size="12.5" '
        f'font-weight="700" fill="{t["text"]}">{esc(label)}</text>'
        f'<text x="48" y="42" class="mono" font-family="{FONT_MONO}" font-size="9.6" '
        f'fill="{t["muted"]}">{esc(handle)}</text>'
        f'</svg>\n'
    )
    return svg


# ---------------------------------------------------------------------------
# Card 9: Footer (git push origin main)
# ---------------------------------------------------------------------------
def render_footer(data: dict, t: dict) -> str:
    w, h = 900, 62
    open_svg, close_svg = card_frame(w, h, t)
    parts = [open_svg]
    n = max(1, data["public_repos"])
    bar_sqs = "".join(
        f'<rect x="{318 + i * 11}" y="35.5" width="8.5" height="8.5" rx="1.6" '
        f'fill="{t["levels"][min(6, 2 + (i % 4))]}" '
        f'style="animation: fadeIn 0.22s ease {0.15 + i * 0.045:.3f}s backwards"/>'
        for i in range(18)
    )
    parts.append(
        f'<rect x="24" y="16" width="9" height="9" rx="1.8" fill="{t["accent"]}" '
        f'style="animation: pulse 2.4s ease-in-out infinite"/>'
        f'<text x="40" y="24.5" class="mono" font-size="12" font-weight="700" '
        f'fill="{t["text"]}">git push origin main</text>'
        f'<text x="40" y="43.5" class="mono" font-size="10.8" fill="{t["muted"]}">'
        f'Writing objects: 100% ({n}/{n}), done.</text>'
        f'{bar_sqs}'
        f'<text x="{w - 24}" y="36" text-anchor="end" class="mono" font-size="11" '
        f'fill="{t["accent_bright"]}">Everything up-to-date.</text>'
    )
    parts.append(close_svg)
    return "".join(parts)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    print(f"[info] Fetching GitHub data for {USERNAME}...")
    data = fetch_github_data()
    print(
        f"[info] repos={data['public_repos']} stars={data['stars']} "
        f"contribs={data['contributions']} cur_streak={data['current_streak']} "
        f"long_streak={data['longest_streak']} langs={data['languages']}"
    )

    for theme_name, palette in THEMES.items():
        out_dir = ROOT / "assets" / theme_name
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "hero.svg").write_text(render_hero(palette, theme_name), encoding="utf-8")
        (out_dir / "about.svg").write_text(render_about(palette), encoding="utf-8")
        (out_dir / "stack.svg").write_text(render_stack(palette), encoding="utf-8")
        (out_dir / "stats.svg").write_text(render_stats(data, palette), encoding="utf-8")
        (out_dir / "languages.svg").write_text(render_languages(data, palette), encoding="utf-8")
        (out_dir / "streak.svg").write_text(render_streak(data, palette), encoding="utf-8")
        (out_dir / "projects.svg").write_text(render_projects(data, palette), encoding="utf-8")
        (out_dir / "footer.svg").write_text(render_footer(data, palette), encoding="utf-8")
        for kind, label, handle, _ in SOCIAL_LINKS:
            (out_dir / f"link-{kind}.svg").write_text(
                render_social_badge(kind, label, handle, palette), encoding="utf-8"
            )
    print(f"[ok] Generated dark and light SVGs under {ROOT / 'assets'}")


if __name__ == "__main__":
    main()
