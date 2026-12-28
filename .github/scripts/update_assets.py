#!/usr/bin/env python3
"""Generate every SVG used by the NeeL21YT profile README.

Standard library only. Uses GITHUB_TOKEN in GitHub Actions, or the local
`gh` CLI otherwise. Edit PROJECTS below to change the project cards.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import pathlib
import random
import subprocess
import urllib.request
import xml.etree.ElementTree as ET

OWNER = "NeeL21YT"
ASSETS = pathlib.Path(__file__).resolve().parents[2] / "assets"

BG, PANEL, LINE = "#0b0d1f", "#11142a", "#2c3260"
LIME, SKY, CREAM, MUTED, PINK = "#dfff72", "#9dc6ff", "#f5f1df", "#b9bed1", "#ff8fc7"
SANS = "'Segoe UI',Ubuntu,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

# repo, title, platform tag, accent, description (max 3 lines of ~46 characters)
PROJECTS = [
    ("Ledge", "Ledge", "macOS", LIME,
     ["A menu-bar file shelf with drag and drop", "and a built-in image converter.", "Free and open source."]),
    ("nextrak", "Nextrak", "WEB + AI", SKY,
     ["Missed your train? Find backup trains and", "road routes in India, in 22 Indian", "languages."]),
    ("daraza", "Daraza", "ANDROID", PINK,
     ["An offline-first lending manager with an", "exact-paise interest engine for loans", "and repayments."]),
    ("Echo-GaLaXantic", "Echo", "WEB + ANDROID", LIME,
     ["A free echolocation trainer for blind", "people: click coaching, 3D echo levels", "and a real-room check."]),
    ("Astra", "ASTRA", "SECURITY", SKY,
     ["An explainable scam checker for messages,", "links, phone numbers and files."]),
    ("ClinVault", "ClinVault", "DATA", PINK,
     ["A privacy-first mini clinical data platform:", "a de-identified store that gives", "aggregate answers only."]),
]

# 5x7 pixel font, only the letters the hero needs
GLYPHS = {
    "N": "10001 11001 11001 10101 10011 10011 10001",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "2": "01110 10001 00001 00010 00100 01000 11111",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "T": "11111 00100 00100 00100 00100 00100 00100",
}


def esc(text: str) -> str:
    return html.escape(str(text))


def svg(name: str, w: int, h: int, label: str, body: str, css: str = "") -> None:
    motion = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
    content = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{esc(label)}">\n<title>{esc(label)}</title>\n'
        f"<style>{css}{motion}</style>\n{body}\n</svg>\n"
    )
    ET.fromstring(content)
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / name).write_text(content, encoding="utf-8")
    print(f"wrote assets/{name}")


def text(x, y, value, size=14, fill=CREAM, weight=400, family=SANS, anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" {extra}>{esc(value)}</text>'
    )


def stars(w: int, h: int, count: int, seed: int) -> str:
    rng = random.Random(seed)  # fixed seed so daily runs do not churn the files
    out = []
    for _ in range(count):
        x, y = rng.randint(8, w - 8), rng.randint(8, h - 8)
        r = rng.choice([0.7, 0.9, 1.2, 1.6])
        fill = rng.choice([CREAM, CREAM, SKY, LIME])
        out.append(
            f'<circle class="tw" cx="{x}" cy="{y}" r="{r}" fill="{fill}" '
            f'style="animation-delay:-{rng.uniform(0, 4):.2f}s"/>'
        )
    return "".join(out)


TWINKLE = ".tw{animation:tw 4s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.15}50%{opacity:.9}}"


def make_hero() -> None:
    px, x, y = 9, 48, 84
    letters = []
    for i, ch in enumerate("NEEL21YT"):
        color = LIME if i >= 4 else CREAM
        cells = "".join(
            f'<rect x="{x + c * px}" y="{y + r * px}" width="{px - 1}" height="{px - 1}" rx="1.5" fill="{color}"/>'
            for r, row in enumerate(GLYPHS[ch].split())
            for c, bit in enumerate(row)
            if bit == "1"
        )
        letters.append(f'<g class="drop" style="animation-delay:{i * 0.09:.2f}s">{cells}</g>')
        x += 6 * px

    roles = ["Founder of GaLaXantic Studios", "Android, web and macOS builder",
             "Open source tinkerer", "Shipping useful, accessible things"]
    typed = "".join(
        f'<g class="role" style="animation-delay:{i * 3.5}s">'
        + text(70, 205, role, 21, SKY, 600, MONO)
        + "</g>"
        for i, role in enumerate(roles)
    )

    css = TWINKLE + (
        ".drop{animation:drop .7s cubic-bezier(.2,1.4,.4,1) backwards}"
        "@keyframes drop{from{transform:translateY(-30px);opacity:0}}"
        ".role{opacity:0;animation:role 14s linear infinite}"
        "@keyframes role{0%{opacity:0;transform:translateY(8px)}3%,22%{opacity:1;transform:none}"
        "25%,100%{opacity:0;transform:translateY(-8px)}}"
        ".ufo{animation:float 5s ease-in-out infinite}@keyframes float{50%{transform:translateY(-14px)}}"
        ".beam{animation:beam 2.5s ease-in-out infinite}@keyframes beam{0%,100%{opacity:.1}50%{opacity:.35}}"
        ".shoot{animation:shoot 7s ease-in infinite;opacity:0}"
        "@keyframes shoot{0%{opacity:0;transform:translate(0,0)}3%{opacity:1}12%,100%{opacity:0;transform:translate(-260px,110px)}}"
        "@media (prefers-reduced-motion: reduce){.role:first-of-type{opacity:1}}"
    )
    body = f"""<defs>
  <radialGradient id="neb" cx="78%" cy="40%" r="65%"><stop offset="0" stop-color="#3436bc" stop-opacity=".75"/><stop offset="1" stop-color="#3436bc" stop-opacity="0"/></radialGradient>
  <linearGradient id="bm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{LIME}"/><stop offset="1" stop-color="{LIME}" stop-opacity="0"/></linearGradient>
  <clipPath id="clip"><rect width="900" height="300" rx="18"/></clipPath>
</defs>
<g clip-path="url(#clip)">
<rect width="900" height="300" fill="{BG}"/>
<rect width="900" height="300" fill="url(#neb)"/>
{stars(900, 300, 90, 21)}
<line class="shoot" x1="640" y1="24" x2="690" y2="3" stroke="{CREAM}" stroke-width="2" stroke-linecap="round"/>
<g fill="none" stroke="{SKY}" stroke-opacity=".22">
  <ellipse cx="710" cy="150" rx="150" ry="52" transform="rotate(-16 710 150)"/>
  <ellipse cx="710" cy="150" rx="118" ry="86" transform="rotate(24 710 150)" stroke-dasharray="3 7"/>
</g>
<circle r="6" fill="{PINK}"><animateMotion dur="11s" repeatCount="indefinite" rotate="auto" path="M566 191 C540 100 700 40 800 74 C900 110 850 200 748 236 C650 270 580 246 566 191Z"/></circle>
<g class="ufo">
  <path class="beam" d="M682 166 L738 166 L790 292 L630 292 Z" fill="url(#bm)"/>
  <path d="M674 138 C674 90 746 90 746 138 Z" fill="{SKY}" opacity=".9"/>
  <path d="M690 130 C690 110 702 104 712 103" fill="none" stroke="{CREAM}" stroke-width="4" stroke-linecap="round"/>
  <ellipse cx="710" cy="148" rx="78" ry="24" fill="#3436bc"/>
  <ellipse cx="710" cy="141" rx="78" ry="20" fill="#6668e8"/>
  <g fill="{LIME}"><circle class="tw" cx="656" cy="151" r="5"/><circle class="tw" cx="692" cy="160" r="5" style="animation-delay:-1s"/><circle class="tw" cx="730" cy="160" r="5" style="animation-delay:-2s"/><circle class="tw" cx="766" cy="151" r="5" style="animation-delay:-3s"/></g>
</g>
{text(50, 60, "> hello, universe. I am Nilutpal Pathak", 16, MUTED, 400, MONO)}
{"".join(letters)}
{text(48, 205, ">", 21, LIME, 700, MONO)}
{typed}
{text(50, 260, "WHERE CODE MEETS GROWTH", 12, MUTED, 700, extra='letter-spacing="4"')}
</g>
<rect x=".5" y=".5" width="899" height="299" rx="18" fill="none" stroke="{LINE}"/>"""
    svg("hero.svg", 900, 300, "Nilutpal Pathak, also known as NeeL21YT. Founder of GaLaXantic Studios.", body, css)


def make_heading(name: str, number: str, title: str) -> None:
    body = (
        f'<rect width="900" height="54" rx="12" fill="{PANEL}"/>'
        f'<rect x="14" y="13" width="44" height="28" rx="7" fill="{LIME}"/>'
        + text(36, 32, number, 14, BG, 700, MONO, "middle")
        + text(74, 34, title, 19, CREAM, 700, extra='letter-spacing="3"')
        + f'<line x1="600" y1="27" x2="870" y2="27" stroke="{LINE}" stroke-width="2" stroke-dasharray="2 8" class="run"/>'
        + f'<circle cx="876" cy="27" r="5" fill="{LIME}" class="tw"/>'
    )
    css = TWINKLE + ".run{animation:run 1.2s linear infinite}@keyframes run{to{stroke-dashoffset:-20}}"
    svg(f"head-{name}.svg", 900, 54, title, body, css)


def make_about() -> None:
    rows = [
        ("alias", '"NeeL21YT"'),
        ("location", '"Earth"'),
        ("role", '"Founder @ GaLaXantic Studios"'),
        ("focus", '["Android", "Web", "macOS", "Open source"]'),
        ("currently", '"Shipping useful, accessible, fun things"'),
        ("motto", '"Where code meets growth."'),
    ]
    lines = [text(32, 76, "const neel = {", 16, SKY, 400, MONO)]
    for i, (key, value) in enumerate(rows):
        y = 104 + i * 27
        lines.append(
            f'<text x="56" y="{y}" font-family="{MONO}" font-size="16" fill="{CREAM}">{key}: '
            f'<tspan fill="{LIME}">{esc(value)}</tspan>,</text>'
        )
    lines.append(text(32, 266, "};", 16, SKY, 400, MONO))
    lines.append(f'<rect class="cur" x="60" y="252" width="9" height="17" fill="{LIME}"/>')
    body = (
        f'<rect x=".5" y=".5" width="899" height="289" rx="14" fill="{BG}" stroke="{LINE}"/>'
        f'<circle cx="28" cy="26" r="6" fill="{PINK}"/><circle cx="48" cy="26" r="6" fill="{LIME}"/><circle cx="68" cy="26" r="6" fill="{SKY}"/>'
        + text(450, 31, "whoami.js", 13, MUTED, 400, MONO, "middle")
        + f'<line x1="0" y1="46" x2="900" y2="46" stroke="{LINE}"/>'
        + "".join(lines)
    )
    css = ".cur{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
    label = "About: " + "; ".join(f"{k}: {v}" for k, v in rows)
    svg("about.svg", 900, 290, label, body, css)


def make_card(repo, title, tag, accent, lines, info) -> None:
    tag_w = len(tag) * 7.6 + 20
    meta = [info.get("language") or "Code"]
    if info.get("stargazers_count"):
        meta.append(f'★ {info["stargazers_count"]}')
    body = (
        f'<rect x=".5" y=".5" width="439" height="189" rx="14" fill="{PANEL}" stroke="{LINE}"/>'
        f'<rect x="22" y="0" width="70" height="4" rx="2" fill="{accent}"/>'
        + text(22, 46, title, 24, CREAM, 700)
        + f'<rect x="{418 - tag_w:.0f}" y="26" width="{tag_w:.0f}" height="24" rx="12" fill="none" stroke="{accent}"/>'
        + text(f"{418 - tag_w / 2:.0f}", 42, tag, 11, accent, 700, MONO, "middle")
        + "".join(text(22, 80 + i * 22, line, 15, MUTED) for i, line in enumerate(lines))
        + f'<circle cx="28" cy="162" r="6" fill="{accent}"/>'
        + text(42, 167, "  ·  ".join(meta), 13, CREAM, 400, MONO)
        + text(418, 167, "open →", 13, accent, 700, MONO, "end")
    )
    svg(f"card-{repo.lower()}.svg", 440, 190, f"{title}: {' '.join(lines)}", body)


def make_missions() -> None:
    items = [
        (LIME, "5TH", "of 864 participants", "V2V (Herizon), Team GaLaXantic",
         "Vibe2Vision, IEEE SheAspire 3.0, VSSUT Odisha"),
        (SKY, "39TH", "of 1,225 participants", "Care Circle, solo build", "PromptWars × Catalyst"),
    ]
    body = ""
    for i, (accent, rank, total, name, event) in enumerate(items):
        x = i * 455
        body += (
            f'<rect x="{x + .5}" y=".5" width="444" height="149" rx="14" fill="{PANEL}" stroke="{LINE}"/>'
            + text(x + 24, 64, rank, 46, accent, 800, MONO)
            + text(x + 24 + len(rank) * 28 + 14, 62, total, 14, MUTED)
            + text(x + 24, 104, name, 17, CREAM, 700)
            + text(x + 24, 128, event, 13, MUTED)
        )
    svg("missions.svg", 900, 150,
        "Hackathons: 5th of 864 with V2V (Herizon); 39th of 1,225 with Care Circle.", body)


def make_button(name: str, label: str, accent: str, filled: bool = False) -> None:
    w = int(len(label) * 8.6 + 52)
    fill, color = (accent, BG) if filled else (PANEL, CREAM)
    body = (
        f'<rect x="1" y="1" width="{w - 2}" height="34" rx="17" fill="{fill}" stroke="{accent}" stroke-width="1.5"/>'
        f'<circle cx="20" cy="18" r="4" fill="{BG if filled else accent}"/>'
        + text(34, 23, label, 14, color, 700, MONO)
    )
    svg(f"btn-{name}.svg", w, 36, label, body)


def make_telemetry(days: dict[str, int], user: dict, today: dt.date) -> None:
    dates = sorted(d for d in days if d <= today.isoformat())
    total = sum(days[d] for d in dates)

    longest = run = 0
    for d in dates:
        run = run + 1 if days[d] else 0
        longest = max(longest, run)
    current = 0
    tail = dates[:-1] if dates and not days[dates[-1]] else dates  # today may still be empty
    for d in reversed(tail):
        if not days[d]:
            break
        current += 1

    # last 53 weeks, one bar per week
    start = today - dt.timedelta(days=today.weekday() + 52 * 7)
    weeks = [
        sum(days.get((start + dt.timedelta(days=w * 7 + i)).isoformat(), 0) for i in range(7))
        for w in range(53)
    ]
    peak = max(weeks) or 1

    stats = [(f"{total:,}", "contributions", LIME), (f"{current:,}", "day streak", SKY),
             (f"{longest:,}", "longest streak", PINK), (f'{user["public_repos"]}', "public repos", CREAM)]
    body = f'<rect x=".5" y=".5" width="899" height="309" rx="14" fill="{BG}" stroke="{LINE}"/>' + stars(900, 130, 30, 7)
    for i, (value, label, color) in enumerate(stats):
        x = 112 + i * 225
        body += text(x, 58, value, 34, color, 800, MONO, "middle") + text(x, 82, label, 13, MUTED, anchor="middle")
    body += f'<line x1="30" y1="106" x2="870" y2="106" stroke="{LINE}"/>'
    body += text(30, 134, "WEEKLY ACTIVITY, LAST 12 MONTHS", 12, MUTED, 700, extra='letter-spacing="2"')
    for i, count in enumerate(weeks):
        h = max(3, round(count / peak * 130))
        color = LIME if count == peak else ("#6668e8" if count else LINE)
        body += (
            f'<rect class="bar" x="{32 + i * 15.8:.1f}" y="{284 - h}" width="11" height="{h}" rx="3" '
            f'fill="{color}" style="animation-delay:{i * 0.02:.2f}s"/>'
        )
    body += text(30, 300, start.strftime("%b %Y"), 11, MUTED, family=MONO)
    body += text(870, 300, "now", 11, MUTED, family=MONO, anchor="end")
    css = TWINKLE + (
        ".bar{transform-box:fill-box;transform-origin:bottom;animation:grow .8s ease-out backwards}"
        "@keyframes grow{from{transform:scaleY(0)}}"
    )
    svg("telemetry.svg", 900, 310,
        f"{total:,} contributions, {current} day current streak, {longest} day longest streak", body, css)


def api(path: str, query: str | None = None):
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req = urllib.request.Request(
            f"https://api.github.com/{path}",
            data=json.dumps({"query": query}).encode() if query else None,
            headers={"Authorization": f"Bearer {token}", "User-Agent": "profile-assets"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
    else:
        extra = ["-f", f"query={query}"] if query else []
        data = json.loads(subprocess.check_output(["gh", "api", path, *extra], text=True))
    if "errors" in data:
        raise RuntimeError(data["errors"])
    return data


def contribution_days(created_year: int, today: dt.date) -> dict[str, int]:
    days: dict[str, int] = {}
    for year in range(created_year, today.year + 1):
        end = today.isoformat() if year == today.year else f"{year}-12-31"
        query = (
            f'query {{ user(login: "{OWNER}") {{ contributionsCollection('
            f'from: "{year}-01-01T00:00:00Z", to: "{end}T23:59:59Z") {{ '
            "contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }"
        )
        cal = api("graphql", query)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        for week in cal["weeks"]:
            for day in week["contributionDays"]:
                days[day["date"]] = day["contributionCount"]
    return days


def main() -> None:
    make_hero()
    make_about()
    make_missions()
    for name, number, title in [("about", "01", "WHOAMI"), ("projects", "02", "FEATURED PROJECTS"),
                                ("missions", "03", "MISSION LOG"), ("stack", "04", "TECH STACK"),
                                ("activity", "05", "TELEMETRY")]:
        make_heading(name, number, title)
    make_button("website", "galaxanticstudios.com", LIME, filled=True)
    make_button("x", "X / Twitter", SKY)
    make_button("linkedin", "LinkedIn", SKY)
    make_button("instagram", "Instagram", PINK)

    for repo, *rest in PROJECTS:
        make_card(repo, *rest, api(f"repos/{OWNER}/{repo}"))
    user = api(f"users/{OWNER}")
    today = dt.datetime.now(dt.timezone.utc).date()
    make_telemetry(contribution_days(int(user["created_at"][:4]), today), user, today)


if __name__ == "__main__":
    main()
