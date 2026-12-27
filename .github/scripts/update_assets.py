#!/usr/bin/env python3
"""Generate self-hosted SVG badges and streak stats for the NeeL21YT profile README.

Uses only Python's standard library. Authenticates with GITHUB_TOKEN when set
(GitHub Actions), or falls back to the local `gh` CLI.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import pathlib
import subprocess
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

OWNER = "NeeL21YT"
FEATURED_REPO = "Ledge"
ROOT = pathlib.Path(__file__).resolve().parents[2]
ASSETS_DIR = ROOT / "assets"

ICON_PATHS = {
    "googlechrome": "M12 0C8.21 0 4.831 1.757 2.632 4.501l3.953 6.848A5.454 5.454 0 0 1 12 6.545h10.691A12 12 0 0 0 12 0zM1.931 5.47A11.943 11.943 0 0 0 0 12c0 6.012 4.42 10.991 10.189 11.864l3.953-6.847a5.45 5.45 0 0 1-6.865-2.29zm13.342 2.166a5.446 5.446 0 0 1 1.45 7.09l.002.001h-.002l-5.344 9.257c.206.01.413.016.621.016 6.627 0 12-5.373 12-12 0-1.54-.29-3.011-.818-4.364zM12 16.364a4.364 4.364 0 1 1 0-8.728 4.364 4.364 0 0 1 0 8.728Z",
    "x": "M14.234 10.162 22.977 0h-2.072l-7.591 8.824L7.251 0H.258l9.168 13.343L.258 24H2.33l8.016-9.318L16.749 24h6.993zm-2.837 3.299-.929-1.329L3.076 1.56h3.182l5.965 8.532.929 1.329 7.754 11.09h-3.182z",
    "linkedin": "M19 3a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h14m-.5 15.5v-5.3a3.26 3.26 0 0 0-3.26-3.26c-.85 0-1.84.52-2.28 1.3v-1.11h-2.79v8.37h2.79v-4.93c0-.77.62-1.4 1.39-1.4a1.4 1.4 0 0 1 1.4 1.4v4.93h2.75M6.88 8.56a1.68 1.68 0 0 0 1.68-1.68c0-.93-.75-1.69-1.68-1.69a1.69 1.69 0 0 0-1.69 1.69c0 .93.76 1.68 1.69 1.68m1.39 9.94v-8.37H5.5v8.37h2.77z",
    "instagram": "M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077",
    "github": "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12",
}


def estimate_width(text: str, font_size: float, bold: bool = False, tracking: float = 0.0) -> float:
    """Conservative width estimate for Verdana/DejaVu Sans."""
    scale = font_size / 11.0
    total = 0.0
    for ch in text:
        if ch in "ilIjt.,:;|!'":
            w = 3.8
        elif ch in "fr()[]-":
            w = 4.6
        elif ch in "mwMW@":
            w = 9.8
        elif ch.isupper():
            w = 7.7
        elif ch == " ":
            w = 4.0
        elif ch.isdigit():
            w = 7.0
        else:
            w = 6.5
        if bold:
            w *= 1.07
        total += w * scale + tracking
    if text and tracking:
        total -= tracking
    return total


def write_svg(name: str, content: str) -> None:
    ET.fromstring(content)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    path = ASSETS_DIR / name
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)} ({len(content)} bytes)")


def make_for_the_badge(label: str, bg: str, text_color: str, icon: str, icon_color: str) -> str:
    upper = label.upper()
    text_w = estimate_width(upper, font_size=10.0, bold=True, tracking=1.15)
    icon_size = 14
    pad_left = 10
    icon_gap = 7
    pad_right = 12
    total_w = round(pad_left + icon_size + icon_gap + text_w + pad_right)
    text_x = pad_left + icon_size + icon_gap + text_w / 2.0
    scale = icon_size / 24.0
    esc = html.escape(upper)
    path_d = ICON_PATHS[icon]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="28" role="img" aria-label="{esc}">
  <title>{esc}</title>
  <rect width="{total_w}" height="28" fill="{bg}"/>
  <g transform="translate({pad_left},7) scale({scale:.4f})">
    <path fill="{icon_color}" d="{path_d}"/>
  </g>
  <text x="{text_x:.1f}" y="17.5" fill="{text_color}" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" font-size="10" font-weight="700" letter-spacing="1.15" text-anchor="middle" textLength="{text_w:.1f}" lengthAdjust="spacingAndGlyphs">{esc}</text>
</svg>"""


def make_flat_square(
    label: str,
    value: str,
    value_bg: str,
    value_fg: str = "#ffffff",
    label_bg: str = "#555555",
    label_fg: str = "#ffffff",
    icon: str | None = None,
    icon_color: str = "#ffffff",
) -> str:
    icon_slot = 18 if icon else 0
    label_text_w = estimate_width(label, font_size=11.0, bold=False)
    value_text_w = estimate_width(value, font_size=11.0, bold=True)
    left_w = round(6 + icon_slot + label_text_w + 8)
    right_w = round(8 + value_text_w + 8)
    total_w = left_w + right_w
    label_x = 6 + icon_slot + label_text_w / 2.0
    value_x = left_w + right_w / 2.0
    esc_label = html.escape(label)
    esc_value = html.escape(value)
    aria = html.escape(f"{label}: {value}")
    icon_svg = ""
    if icon:
        scale = 14 / 24.0
        icon_svg = (
            f'  <g transform="translate(5,3) scale({scale:.4f})">\n'
            f'    <path fill="{icon_color}" d="{ICON_PATHS[icon]}"/>\n'
            f"  </g>\n"
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="20" role="img" aria-label="{aria}">
  <title>{aria}</title>
  <rect width="{left_w}" height="20" fill="{label_bg}"/>
  <rect x="{left_w}" width="{right_w}" height="20" fill="{value_bg}"/>
{icon_svg}  <text x="{label_x:.1f}" y="14" fill="{label_fg}" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" font-size="11" text-anchor="middle" textLength="{label_text_w:.1f}" lengthAdjust="spacingAndGlyphs">{esc_label}</text>
  <text x="{value_x:.1f}" y="14" fill="{value_fg}" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" font-size="11" font-weight="700" text-anchor="middle" textLength="{value_text_w:.1f}" lengthAdjust="spacingAndGlyphs">{esc_value}</text>
</svg>"""


def format_short_date(iso_date: str, include_year: bool = False) -> str:
    d = dt.date.fromisoformat(iso_date)
    fmt = f"%b {d.day}, %Y" if include_year else f"%b {d.day}"
    return d.strftime(fmt)


def format_range(start: str | None, end: str | None, current_year: int) -> str:
    if not start or not end:
        return ""
    sd = dt.date.fromisoformat(start)
    ed = dt.date.fromisoformat(end)
    include_year = sd.year != current_year or ed.year != current_year
    if sd == ed:
        return format_short_date(start, include_year)
    return f"{format_short_date(start, include_year)} - {format_short_date(end, include_year)}"


def make_streak_svg(
    total: int,
    first_date: str | None,
    cur_streak: int,
    cur_start: str | None,
    cur_end: str | None,
    longest: int,
    long_start: str | None,
    long_end: str | None,
    current_year: int,
) -> str:
    bg = "#11142a"
    stroke = "#40486d"
    ring = "#dfff72"
    fire = "#dfff72"
    num_color = "#f5f1df"
    label_color = "#9dc6ff"
    date_color = "#b9bed1"

    total_str = f"{total:,}"
    total_range = f"{format_short_date(first_date, True)} - Present" if first_date else "Present"
    cur_range = format_range(cur_start, cur_end, current_year)
    long_range = format_range(long_start, long_end, current_year)
    cur_str = f"{cur_streak:,}"
    long_str = f"{longest:,}"

    aria = html.escape(
        f"GitHub streak stats: {total_str} total contributions, "
        f"{cur_str} day current streak, {long_str} day longest streak"
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="495" height="195" viewBox="0 0 495 195" role="img" aria-label="{aria}">
  <title>{aria}</title>
  <rect x="0" y="0" width="495" height="195" rx="4.5" fill="{bg}"/>

  <line x1="165" y1="28" x2="165" y2="170" stroke="{stroke}" stroke-width="1"/>
  <line x1="330" y1="28" x2="330" y2="170" stroke="{stroke}" stroke-width="1"/>

  <g transform="translate(82.5,0)" text-anchor="middle" font-family="'Segoe UI',Ubuntu,Helvetica,Arial,sans-serif">
    <text x="0" y="88" fill="{num_color}" font-size="28" font-weight="700">{html.escape(total_str)}</text>
    <text x="0" y="120" fill="{label_color}" font-size="14" font-weight="400">Total Contributions</text>
    <text x="0" y="148" fill="{date_color}" font-size="12" font-weight="400">{html.escape(total_range)}</text>
  </g>

  <g transform="translate(247.5,0)" text-anchor="middle" font-family="'Segoe UI',Ubuntu,Helvetica,Arial,sans-serif">
    <circle cx="0" cy="71" r="40" fill="none" stroke="{ring}" stroke-width="5"/>
    <ellipse cx="0" cy="31" rx="14" ry="15" fill="{bg}"/>
    <g transform="translate(-12,18)">
      <path d="M12 1.2c0 4.2-3.7 6.3-5.2 9.4-.4.9-.8 2-.8 3.2 0 3.7 2.8 6.7 6 6.7s6-3 6-6.7c0-2.6-1.2-5-3-6.6.1 1.5-.4 2.7-1.4 3.5.3-3.2-.6-6.9-1.6-9.5z" fill="{fire}"/>
      <path d="M12 12.1c-1.5 1.7-2.2 3.1-2.2 4.5 0 1.5 1 2.7 2.2 2.7s2.2-1.2 2.2-2.7c0-1.4-.7-2.8-2.2-4.5z" fill="{bg}"/>
    </g>
    <text x="0" y="81" fill="{num_color}" font-size="28" font-weight="700">{html.escape(cur_str)}</text>
    <text x="0" y="142" fill="{label_color}" font-size="14" font-weight="700">Current Streak</text>
    <text x="0" y="166" fill="{date_color}" font-size="12" font-weight="400">{html.escape(cur_range)}</text>
  </g>

  <g transform="translate(412.5,0)" text-anchor="middle" font-family="'Segoe UI',Ubuntu,Helvetica,Arial,sans-serif">
    <text x="0" y="88" fill="{num_color}" font-size="28" font-weight="700">{html.escape(long_str)}</text>
    <text x="0" y="120" fill="{label_color}" font-size="14" font-weight="400">Longest Streak</text>
    <text x="0" y="148" fill="{date_color}" font-size="12" font-weight="400">{html.escape(long_range)}</text>
  </g>
</svg>"""


def gh_rest(path: str, token: str | None) -> dict:
    if token:
        req = urllib.request.Request(
            f"https://api.github.com/{path}",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": f"{OWNER}-profile-assets",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    out = subprocess.check_output(["gh", "api", path], text=True)
    return json.loads(out)


def gh_graphql(query: str, token: str | None) -> dict:
    if token:
        body = json.dumps({"query": query}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=body,
            method="POST",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": f"{OWNER}-profile-assets",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    else:
        out = subprocess.check_output(["gh", "api", "graphql", "-f", f"query={query}"], text=True)
        data = json.loads(out)
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data["data"]


def compute_streak(login: str, created_year: int, token: str | None) -> dict:
    now = dt.datetime.now(dt.timezone.utc)
    all_days: dict[str, int] = {}
    for year in range(created_year, now.year + 1):
        start = f"{year}-01-01T00:00:00Z"
        end = now.strftime("%Y-%m-%dT23:59:59Z") if year == now.year else f"{year}-12-31T23:59:59Z"
        query = (
            f'query {{ user(login: "{login}") {{ '
            f'contributionsCollection(from: "{start}", to: "{end}") {{ '
            "contributionCalendar { weeks { contributionDays { date contributionCount } } } "
            "} } }"
        )
        cal = gh_graphql(query, token)["user"]["contributionsCollection"]["contributionCalendar"]
        for week in cal["weeks"]:
            for day in week["contributionDays"]:
                all_days[day["date"]] = day["contributionCount"]

    today = now.strftime("%Y-%m-%d")
    dates = [d for d in sorted(all_days.keys()) if d <= today]
    total = sum(all_days[d] for d in dates)
    first_date = next((d for d in dates if all_days[d] > 0), None)

    longest, long_start, long_end = 0, None, None
    run, run_start = 0, None
    for d in dates:
        if all_days[d] > 0:
            if run == 0:
                run_start = d
            run += 1
            if run > longest:
                longest, long_start, long_end = run, run_start, d
        else:
            run = 0

    cur_streak, cur_start, cur_end = 0, None, None
    if dates:
        idx = len(dates) - 1
        if all_days[dates[idx]] == 0 and idx > 0 and all_days[dates[idx - 1]] > 0:
            idx -= 1
        j = idx
        while j >= 0 and all_days[dates[j]] > 0:
            cur_streak += 1
            cur_start = dates[j]
            j -= 1
        if cur_streak > 0:
            cur_end = dates[idx]

    return {
        "total": total,
        "first_date": first_date,
        "cur_streak": cur_streak,
        "cur_start": cur_start,
        "cur_end": cur_end,
        "longest": longest,
        "long_start": long_start,
        "long_end": long_end,
        "current_year": now.year,
    }


def generate_static_badges() -> None:
    write_svg(
        "badge-website.svg",
        make_for_the_badge("galaxanticstudios.com", "#DFFF72", "#111800", "googlechrome", "#111800"),
    )
    write_svg(
        "badge-x.svg",
        make_for_the_badge("@neel21yt", "#11142a", "#ffffff", "x", "#ffffff"),
    )
    write_svg(
        "badge-linkedin.svg",
        make_for_the_badge("LinkedIn", "#11142a", "#ffffff", "linkedin", "#0A66C2"),
    )
    write_svg(
        "badge-instagram.svg",
        make_for_the_badge("@neel21yt", "#11142a", "#ffffff", "instagram", "#E4405F"),
    )


def generate_dynamic_assets() -> None:
    token = os.environ.get("GITHUB_TOKEN") or None
    user = gh_rest(f"users/{OWNER}", token)
    repo = gh_rest(f"repos/{OWNER}/{FEATURED_REPO}", token)
    try:
        release = gh_rest(f"repos/{OWNER}/{FEATURED_REPO}/releases/latest", token)
        version = release.get("tag_name") or "unreleased"
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            version = "unreleased"
        else:
            raise

    followers = str(user.get("followers", 0))
    stars = str(repo.get("stargazers_count", 0))
    license_id = (repo.get("license") or {}).get("spdx_id") or "None"
    created_year = int(user["created_at"][:4])

    write_svg(
        "badge-followers.svg",
        make_flat_square("followers", followers, value_bg="#3436bc", value_fg="#ffffff", icon="github"),
    )
    write_svg(
        "badge-ledge-stars.svg",
        make_flat_square("Ledge stars", stars, value_bg="#DFFF72", value_fg="#111800", icon="github"),
    )
    write_svg(
        "badge-ledge-version.svg",
        make_flat_square("Ledge version", version, value_bg="#9dc6ff", value_fg="#111800"),
    )
    write_svg(
        "badge-ledge-license.svg",
        make_flat_square("Ledge license", license_id, value_bg="#11142a", value_fg="#ffffff"),
    )

    stats = compute_streak(OWNER, created_year, token)
    write_svg("streak.svg", make_streak_svg(**stats))
    print(
        f"stats: total={stats['total']} current={stats['cur_streak']} "
        f"longest={stats['longest']} followers={followers} stars={stars} "
        f"version={version} license={license_id}"
    )


def main() -> None:
    if "--all" in sys.argv:
        generate_static_badges()
    generate_dynamic_assets()


if __name__ == "__main__":
    main()
