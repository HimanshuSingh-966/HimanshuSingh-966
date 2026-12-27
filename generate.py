#!/usr/bin/env python3
"""Generate the HimanshuSingh-966 profile README artwork from GitHub data."""

import hashlib
import html
import json
import math
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

USERNAME = "HimanshuSingh-966"
DISPLAY_NAME = "Himanshu Singh"
FALLBACK_BIO = "Building useful software with data, AI, and full-stack applications."
FALLBACK_LOCATION = "New Delhi, India"
ROLE_LABEL = "Applied AI/ML & Data Analytics"
LINKEDIN_URL = "https://linkedin.com/in/himanshu-singh-35040128a"
EMAIL = "himanshu.singh.2kfive@gmail.com"
OUT_DIR = Path("assets")
PREFERRED_REPOS = (
    "DataLix-AI",
    "ARIS",
    "data-analytics-case-studies",
    "git-auto-pro",
    "diabetic-patient-readmission-analysis",
    "Airlines_Delay_CaseStudy",
)

STACK_ITEMS = [
    ("Python", "#3776AB", "Py"),
    ("SQL", "#E38C00", "SQL"),
    ("TypeScript", "#3178C6", "TS"),
    ("Java", "#F89820", "Jv"),
    ("pandas", "#E6C93D", "pd"),
    ("NumPy", "#4DABCF", "Np"),
    ("scikit-learn", "#F89939", "sk"),
    ("PyTorch", "#EE4C2C", "Pt"),
    ("React", "#61DAFB", "Re"),
    ("FastAPI", "#009688", "FA"),
    ("LangGraph", "#7C3AED", "Lg"),
    ("Tableau", "#4E79A7", "Tb"),
    ("Supabase", "#3ECF8E", "Sb"),
    ("Docker", "#2496ED", "Dk"),
]

BG = "#0B0505"
BORDER = "#271313"
TILE_BG = "#160A0A"
TEXT = "#F2ECEC"
MUTED = "#9A8E8E"
RED = "#FF2A2A"
CORAL = "#FF6B6B"
HEATMAP = ["#180A0A", "#570A0A", "#9E1111", "#E61E1E", "#FF6B6B"]
LIGHT_COLORS = {
    "#0B0505": "#FFF9FC",
    "#271313": "#F2D5E4",
    "#160A0A": "#FFF0F7",
    "#F2ECEC": "#24131C",
    "#9A8E8E": "#755B68",
    "#FF2A2A": "#D81B6E",
    "#FF6B6B": "#F04D97",
    "#180A0A": "#F7E4EE",
    "#570A0A": "#F7B5D5",
    "#9E1111": "#EE72AE",
    "#E61E1E": "#D42A79",
    "#3178C6": "#0969DA",
    "#61DAFB": "#0E7A96",
    "#3ECF8E": "#178F5A",
    "#2496ED": "#0969DA",
    "#F89820": "#B85C00",
    "#E38C00": "#9A5A00",
    "#5A0A0A": "#8A1247",
    "#8B1111": "#A31A55",
    "#C81919": "#C9286D",
    "#4DABCF": "#0969DA",
    "#E6C93D": "#967000",
    "#F89939": "#A84800",
    "#EE4C2C": "#B42318",
    "#009688": "#007F72",
    "#7C3AED": "#6633B9",
    "#4E79A7": "#315F91",
    "#C94444": "#CC2E78",
    "#8C1A1A": "#8C1A52",
    "#5A1212": "#5A1236",
}
FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    bio
    location
    createdAt
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { contributionCount date }
        }
      }
    }
    pinnedItems(first: 6, types: REPOSITORY) {
      nodes {
        ... on Repository {
          name description url stargazerCount
          primaryLanguage { name }
          repositoryTopics(first: 3) { nodes { topic { name } } }
        }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false,
                 orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
      nodes {
        name description url stargazerCount
        primaryLanguage { name }
        repositoryTopics(first: 3) { nodes { topic { name } } }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""


def esc(value):
    return html.escape(str(value or ""), quote=True)


def short_hash(seed):
    return hashlib.sha1(f"{USERNAME}:{seed}".encode()).hexdigest()[:7]


def github_data():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("Set GITHUB_TOKEN to read profile contribution and repository data.")
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps(
            {"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}
        ).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "HimanshuSingh-966-profile-generator",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode())
    except (urllib.error.URLError, TimeoutError) as error:
        raise RuntimeError(f"GitHub GraphQL request failed: {error}") from error
    if result.get("errors"):
        messages = "; ".join(error.get("message", "Unknown GraphQL error") for error in result["errors"])
        raise RuntimeError(f"GitHub GraphQL returned errors: {messages}")
    user = result.get("data", {}).get("user")
    if not user:
        raise RuntimeError(f"GitHub profile @{USERNAME} was not returned by the API.")

    repos = user["repositories"]["nodes"]
    repo_by_name = {repo["name"].lower(): repo for repo in repos}
    pinned = [repo for repo in user["pinnedItems"]["nodes"] if repo]
    featured = pinned or [
        repo_by_name[name.lower()]
        for name in PREFERRED_REPOS
        if name.lower() in repo_by_name
    ]
    if not featured:
        featured = repos[:6]

    languages = {}
    stars = 0
    for repo in repos:
        stars += repo["stargazerCount"]
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            languages[name] = languages.get(name, 0) + edge["size"]

    contributions = user["contributionsCollection"]
    calendar = contributions["contributionCalendar"]
    return {
        "name": user.get("name") or DISPLAY_NAME,
        "bio": user.get("bio") or FALLBACK_BIO,
        "location": user.get("location") or FALLBACK_LOCATION,
        "created_year": user["createdAt"][:4],
        "total_contributions": calendar["totalContributions"],
        "commits": contributions["totalCommitContributions"]
        + contributions["restrictedContributionsCount"],
        "prs": contributions["totalPullRequestContributions"],
        "issues": contributions["totalIssueContributions"],
        "stars": stars,
        "repos_count": user["repositories"]["totalCount"],
        "weeks": calendar["weeks"],
        "languages": languages,
        "featured": [
            {
                "name": repo["name"],
                "description": repo["description"] or "Public repository on GitHub.",
                "url": repo["url"],
                "stars": repo["stargazerCount"],
                "language": (repo["primaryLanguage"] or {}).get("name") or "Code",
                "topics": [item["topic"]["name"] for item in repo["repositoryTopics"]["nodes"]],
            }
            for repo in featured[:6]
        ],
    }


def svg_shell(width, height, body, css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img">'
        f"<style>text{{font-family:{FONT};}}{css}"
        "@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}"
        "</style>"
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="16" '
        f'fill="{BG}" stroke="{BORDER}"/>'
        f"{body}</svg>"
    )


def build_hero(data):
    name = data["name"].upper()
    initial = "".join(part[0] for part in name.split()[:2])
    seed = hashlib.sha256(USERNAME.encode()).digest()
    squares = []
    for row in range(9):
        for col in range(9):
            bit = seed[(row * 9 + col) % len(seed)] >> ((row + col) % 5) & 1
            if bit:
                shade = ("#5A0A0A", "#8B1111", "#C81919", RED)[(row + col) % 4]
                squares.append(
                    f'<rect class="px" style="animation-delay:{(row * 9 + col) * 0.025:.3f}s" '
                    f'x="{28 + col * 18}" y="{31 + row * 18}" width="14" height="14" '
                    f'rx="2" fill="{shade}"/>'
                )
    body = (
        "".join(squares)
        + f'<rect x="44" y="67" width="130" height="74" rx="8" fill="{BG}" opacity=".94"/>'
        + f'<text x="109" y="119" text-anchor="middle" fill="{CORAL}" font-size="44" '
        f'font-weight="900">{esc(initial)}</text>'
        + f'<text x="228" y="78" fill="{RED}" font-size="31" font-weight="800">{esc(name)}</text>'
        + f'<text x="230" y="111" fill="{TEXT}" font-size="17">{esc(ROLE_LABEL)}</text>'
        + f'<text x="230" y="146" fill="{MUTED}" font-size="14">{esc(data["bio"][:74])}</text>'
        + f'<circle class="dot" cx="235" cy="183" r="5" fill="{CORAL}"/>'
        + f'<text x="250" y="188" fill="{MUTED}" font-size="14">{esc(data["location"])}</text>'
        + f'<text x="230" y="227" fill="{CORAL}" font-size="13">B.TECH CSE · CLASS OF 2027 · SGT UNIVERSITY</text>'
    )
    css = (
        "@keyframes pixelFlicker{0%,56%,100%{opacity:1}60%{opacity:.08}66%{opacity:1}70%{opacity:.3}76%{opacity:1}}"
        ".px{animation:pixelFlicker 11s steps(1,end) infinite;will-change:opacity;}"
        "@keyframes nameFlicker{0%,58%,100%{opacity:1}62%{opacity:.18}68%{opacity:1}72%{opacity:.45}79%{opacity:1}}"
        "text.name{animation:nameFlicker 11s steps(1,end) infinite;}"
        "@keyframes blink{0%,100%{opacity:1}50%{opacity:.2}}"
        ".dot{animation:blink 1.6s ease-in-out infinite;}"
    )
    body = body.replace(f'<text x="228" y="78" fill="{RED}"', f'<text class="name" x="228" y="78" fill="{RED}"')
    return svg_shell(840, 280, body, css)


def streaks(weeks):
    days = [day for week in weeks for day in week["contributionDays"]]
    longest = current = 0
    best_dates = set()
    run = []
    for day in days:
        if day["contributionCount"]:
            run.append(day["date"])
            if len(run) >= longest:
                longest = len(run)
                best_dates = set(run)
        else:
            run = []
    index = len(days) - 1
    if index >= 0 and not days[index]["contributionCount"]:
        index -= 1
    while index >= 0 and days[index]["contributionCount"]:
        current += 1
        index -= 1
    if not days:
        return 0, 0, set()
    return current, longest, best_dates


def build_about(data, current, longest):
    rows = []
    for index, repo in enumerate(data["featured"][:3]):
        label = "working on" if index == 0 else "built"
        rows.append(f'{label} {repo["name"]}')
    rows.extend(
        [
            f'{data["total_contributions"]:,} contributions in the past year',
            f'{current} day current streak · {longest} day best streak',
            f'{ROLE_LABEL} · {data["location"]}',
            f'B.Tech Computer Science · Class of 2027 · SGT University',
            f'GitHub profile since {data["created_year"]}',
        ]
    )
    parts = [
        f'<text x="30" y="42" fill="{RED}" font-size="18" font-weight="800">about</text>',
        f'<text x="98" y="42" fill="{MUTED}" font-size="14">git log --graph</text>',
        f'<line class="rail" x1="43" y1="70" x2="43" y2="{70 + (len(rows) - 1) * 31}" '
        f'stroke="{RED}" stroke-width="2"/>',
    ]
    for index, row in enumerate(rows):
        y = 78 + index * 31
        parts.append(
            f'<g class="row" style="animation-delay:{index * 0.24:.2f}s">'
            f'<rect x="37" y="{y - 10}" width="12" height="12" rx="3" fill="{RED}"/>'
            f'<text x="68" y="{y}" fill="{TEXT}" font-size="14">{esc(short_hash(row))}</text>'
            f'<text x="138" y="{y}" fill="{TEXT}" font-size="14">{esc(row)}</text></g>'
        )
    css = (
        "@keyframes timelineReveal{0%,60%,100%{opacity:1}68%{opacity:0}78%{opacity:1}}"
        ".row{animation:timelineReveal 11s ease-in-out infinite;}"
        "@keyframes railDraw{0%,60%,100%{transform:scaleY(1);opacity:1}69%{transform:scaleY(0);opacity:0}84%{transform:scaleY(1);opacity:1}}"
        ".rail{transform-box:fill-box;transform-origin:center top;animation:railDraw 11s ease-in-out infinite;}"
    )
    return svg_shell(840, 78 + (len(rows) - 1) * 31 + 32, "".join(parts), css)


def build_stack():
    parts = [
        f'<circle class="dot" cx="34" cy="33" r="5" fill="{RED}"/>'
        f'<text x="48" y="39" fill="{RED}" font-size="18" font-weight="800">stack</text>',
        f'<text x="94" y="39" fill="{MUTED}" font-size="14">tools I use to build and analyze</text>',
    ]
    cols, tile_w, tile_h, gap = 7, 104, 87, 10
    start_x, start_y = 40, 59
    for index, (label, accent, glyph) in enumerate(STACK_ITEMS):
        row, col = divmod(index, cols)
        x, y = start_x + col * (tile_w + gap), start_y + row * (tile_h + gap)
        cx = x + tile_w / 2
        parts.append(
            f'<g class="tile" style="animation-delay:{index * 0.13:.2f}s">'
            f'<rect x="{x}" y="{y}" width="{tile_w}" height="{tile_h}" rx="11" fill="{TILE_BG}" stroke="{BORDER}"/>'
            f'<rect x="{cx - 18}" y="{y + 10}" width="36" height="36" rx="8" fill="{accent}"/>'
            f'<text x="{cx}" y="{y + 34}" fill="#0B0505" text-anchor="middle" font-size="13" font-weight="900">{esc(glyph)}</text>'
            f'<text x="{cx}" y="{y + 66}" fill="{TEXT}" text-anchor="middle" font-size="12">{esc(label)}</text></g>'
        )
    css = (
        "@keyframes tileWave{0%,60%,100%{transform:scaleX(1);opacity:1}69%{transform:scaleX(.05);opacity:.2}78%{transform:scaleX(1);opacity:1}}"
        ".tile{transform-box:fill-box;transform-origin:center;animation:tileWave 11s ease-in-out infinite;}"
        "@keyframes blink{0%,100%{opacity:1}50%{opacity:.25}}.dot{animation:blink 1.6s ease-in-out infinite;}"
    )
    return svg_shell(840, 263, "".join(parts), css)


def language_shares(language_data):
    top = sorted(language_data.items(), key=lambda item: item[1], reverse=True)[:5]
    total = sum(size for _, size in top)
    if not total:
        return [("No language data", 100)]
    raw = [(name, size * 100 / total) for name, size in top]
    shares = [(name, math.floor(percent)) for name, percent in raw]
    remainder = 100 - sum(percent for _, percent in shares)
    order = sorted(range(len(raw)), key=lambda index: raw[index][1] % 1, reverse=True)
    for index in order[:remainder]:
        name, percent = shares[index]
        shares[index] = (name, percent + 1)
    return [(name, pct) for name, pct in shares if pct]


def build_stats(data):
    parts = [
        f'<circle class="dot" cx="35" cy="34" r="5" fill="{RED}"/>'
        f'<text x="49" y="40" fill="{RED}" font-size="18" font-weight="800">stats</text>',
        f'<text x="98" y="40" fill="{MUTED}" font-size="14">public repositories &amp; contributions</text>',
    ]
    css = (
        "@keyframes barReveal{0%,60%,100%{opacity:1;transform:translateY(0)}69%{opacity:0;transform:translateY(7px)}78%{opacity:1;transform:translateY(0)}}"
        ".bar{transform-box:fill-box;transform-origin:center bottom;animation:barReveal 11s ease-in-out infinite;}"
        "@keyframes capPulse{0%,100%{opacity:1}50%{opacity:.5}}.cap{animation:capPulse 2s ease-in-out infinite;}"
        "@keyframes waffleWave{0%,60%,100%{opacity:1;transform:scale(1)}69%{opacity:.12;transform:scale(.3)}78%{opacity:1;transform:scale(1)}}"
        ".wf{transform-box:fill-box;transform-origin:center;animation:waffleWave 11s ease-in-out infinite;}"
        "@keyframes blink{0%,100%{opacity:1}50%{opacity:.25}}.dot{animation:blink 1.6s ease-in-out infinite;}"
    )
    metrics = [
        ("commits", data["commits"]),
        ("PRs", data["prs"]),
        ("issues", data["issues"]),
        ("stars", data["stars"]),
        ("repos", data["repos_count"]),
    ]
    for index, (label, value) in enumerate(metrics):
        x = 56 + index * 95
        height = 8 + min(92, int(math.log10(value + 1) * 28)) if value else 8
        parts.append(
            f'<g class="bar" style="animation-delay:{index * 0.22:.2f}s">'
            f'<rect x="{x}" y="{192 - height}" width="48" height="{height}" rx="4" fill="{RED}"/>'
            f'<text x="{x + 24}" y="{184 - height}" fill="{TEXT}" font-size="14" text-anchor="middle">{value:,}</text>'
            f'<text x="{x + 24}" y="214" fill="{MUTED}" font-size="12" text-anchor="middle">{esc(label)}</text></g>'
        )
    colors = ["#EB1E1E", "#EAE2E2", "#F2796B", "#8F1111", "#5E4646"]
    shares = language_shares(data["languages"])
    boundaries = []
    cumulative = 0
    for index, (_, percent) in enumerate(shares):
        cumulative += percent
        boundaries.append((cumulative, index))
    x, y, cell, gap = 535, 64, 13, 3
    for index in range(100):
        color_index = next((color for end, color in boundaries if index < end), len(shares) - 1)
        parts.append(
            f'<rect class="wf" style="animation-delay:{(index // 10) * .14 + (index % 10) * .035:.2f}s" '
            f'x="{x + (index % 10) * (cell + gap)}" y="{y + (index // 10) * (cell + gap)}" '
            f'width="{cell}" height="{cell}" rx="2" fill="{colors[color_index % len(colors)]}"/>'
        )
    for index, (name, percent) in enumerate(shares):
        ly = 88 + index * 26
        parts.append(
            f'<rect x="704" y="{ly - 10}" width="10" height="10" rx="2" fill="{colors[index % len(colors)]}"/>'
            f'<text x="722" y="{ly}" fill="{TEXT}" font-size="12">{esc(name[:12])}</text>'
            f'<text x="810" y="{ly}" fill="{MUTED}" font-size="12" text-anchor="end">{percent}%</text>'
        )
    return svg_shell(840, 244, "".join(parts), css)


def build_streak(data, current, longest, best_dates):
    weeks = data["weeks"][-53:]
    counts = [day["contributionCount"] for week in weeks for day in week["contributionDays"]]
    max_count = max(counts, default=0)
    parts = [
        f'<circle class="dot" cx="35" cy="34" r="5" fill="{RED}"/>'
        f'<text x="49" y="40" fill="{RED}" font-size="18" font-weight="800">streak</text>',
        f'<text x="688" y="49" fill="{RED}" font-size="21" font-weight="800">{data["total_contributions"]:,}</text>',
        f'<text x="688" y="67" fill="{MUTED}" font-size="12">contributions this year</text>',
        f'<text x="688" y="110" fill="{TEXT}" font-size="20" font-weight="800">{current} days</text>',
        f'<text x="688" y="129" fill="{MUTED}" font-size="12">current streak</text>',
        f'<text x="688" y="169" fill="{TEXT}" font-size="20" font-weight="800">{longest} days</text>',
        f'<text x="688" y="188" fill="{MUTED}" font-size="12">longest streak</text>',
    ]
    x0, y0, size, gap = 60, 75, 9.5, 2
    step = size + gap
    for week_index, week in enumerate(weeks):
        for day_index, day in enumerate(week["contributionDays"]):
            count = day["contributionCount"]
            level = min(4, math.ceil(count / max_count * 4)) if count and max_count else 0
            color = CORAL if day["date"] in best_dates else HEATMAP[level]
            parts.append(
                f'<rect class="{"glow" if day["date"] in best_dates else "sq"}" '
                f'style="animation-delay:{week_index * .07:.2f}s" '
                f'x="{x0 + week_index * step:.1f}" y="{y0 + day_index * step:.1f}" '
                f'width="{size}" height="{size}" rx="2" fill="{color}"/>'
            )
    css = (
        "@keyframes heatSweep{0%,60%,100%{transform:scale(1);opacity:1}69%{transform:scale(.06);opacity:.08}78%{transform:scale(1);opacity:1}}"
        ".sq{transform-box:fill-box;transform-origin:center;animation:heatSweep 11s ease-in-out infinite;}"
        "@keyframes glow{0%,100%{opacity:1}50%{opacity:.45}}.glow{animation:glow 1.8s ease-in-out infinite;}"
        "@keyframes blink{0%,100%{opacity:1}50%{opacity:.25}}.dot{animation:blink 1.6s ease-in-out infinite;}"
    )
    return svg_shell(840, 212, "".join(parts), css)


def build_title():
    return svg_shell(
        840, 62,
        f'<circle class="dot" cx="36" cy="32" r="5" fill="{RED}"/>'
        f'<text x="50" y="39" fill="{RED}" font-size="19" font-weight="800">projects</text>'
        f'<text x="150" y="39" fill="{MUTED}" font-size="14">featured repositories</text>',
        "@keyframes blink{0%,100%{opacity:1}50%{opacity:.25}}.dot{animation:blink 1.8s ease-in-out infinite;}"
    )


def build_repo(repo, index):
    name = repo["name"]
    description = repo["description"]
    if len(description) > 48:
        description = description[:45].rstrip() + "..."
    topics = " · ".join(repo["topics"][:2])
    led = "".join(
        f'<rect class="led" style="animation-delay:{index * .45 + led_index * .18:.2f}s" '
        f'x="{338 + led_index * 13}" y="24" width="9" height="9" rx="2" '
        f'fill="{color}"/>'
        for led_index, color in enumerate((RED, "#C94444", "#8C1A1A", "#5A1212"))
    )
    return svg_shell(
        412, 154,
        led +
        f'<text x="24" y="39" fill="{RED}" font-size="16" font-weight="800">{esc(name[:25])}</text>'
        f'<text x="24" y="72" fill="{TEXT}" font-size="12">{esc(description)}</text>'
        f'<circle class="led" cx="29" cy="112" r="5" fill="{CORAL}"/>'
        f'<text x="42" y="117" fill="{TEXT}" font-size="12">{esc(repo["language"][:13])}</text>'
        f'<text x="155" y="117" fill="{TEXT}" font-size="12">★ {repo["stars"]}</text>'
        f'<text class="tag" x="24" y="141" fill="{MUTED}" font-size="11">{esc(topics)}</text>'
        f'<text x="385" y="141" fill="{CORAL}" font-size="11" text-anchor="end">#{index + 1}</text>',
        "@keyframes scan{0%,100%{opacity:.2;transform:scale(.85)}25%{opacity:1;transform:scale(1.1)}55%{opacity:.35;transform:scale(1)}}"
        ".led{transform-box:fill-box;transform-origin:center;animation:scan 2s ease-in-out infinite;}"
        "@keyframes tagPulse{0%,100%{opacity:1}50%{opacity:.48}}.tag{animation:tagPulse 3.2s ease-in-out infinite;}"
    )


def build_link(label):
    bars = "".join(
        f'<rect class="bar" style="animation-delay:{index * .12:.2f}s" '
        f'x="{64 + index * 10}" y="48" width="7" height="4" rx="1" '
        f'fill="{CORAL if index > 4 else RED}"/>'
        for index in range(7)
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="62" '
        f'viewBox="0 0 200 62" role="img" aria-label="{esc(label)}">'
        f'<style>text{{font-family:{FONT};}}'
        '@keyframes bar{0%,100%{opacity:.35}50%{opacity:1}}'
        f'.bar{{animation:bar 1.8s ease-in-out infinite;}}'
        '@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>'
        f'<rect x=".5" y=".5" width="199" height="61" rx="14" fill="{BG}" stroke="{BORDER}"/>'
        f'<text x="100" y="38" text-anchor="middle" fill="{TEXT}" '
        f'font-size="16" font-weight="800">{esc(label)}</text>{bars}</svg>'
    )


def build_push(data):
    return svg_shell(
        840,
        116,
        f'<text class="cmd" x="30" y="39" fill="{RED}" font-size="18" font-weight="800">$</text>'
        f'<text x="52" y="39" fill="{TEXT}" font-size="18" font-weight="800">git push origin main</text>'
        f'<text x="30" y="64" fill="{MUTED}" font-size="13">Profile refreshed · '
        f'{data["repos_count"]} repositories · {data["total_contributions"]:,} contributions this year</text>'
        + "".join(
            f'<rect class="w" style="animation-delay:{index * .03:.3f}s" '
            f'x="{30 + index * 17}" y="84" width="12" height="10" rx="2" '
            f'fill="{CORAL if index > 39 else RED}"/>'
            for index in range(44)
        ),
        "@keyframes progress{0%,60%,100%{transform:scale(1);opacity:1}68%{transform:scale(0);opacity:0}76%{transform:scale(1.18);opacity:1}83%{transform:scale(1);opacity:1}}"
        ".w{transform-box:fill-box;transform-origin:center;animation:progress 11s ease-in-out infinite;}"
        "@keyframes cmdBlink{0%,100%{opacity:1}50%{opacity:.35}}.cmd{animation:cmdBlink 1s steps(2,end) infinite;}"
    )


def themed_readme(markdown):
    return re.sub(
        r'<img src="\./assets/([\w-]+)\.svg"([^>]*)/>',
        lambda match: (
            f'<picture><source media="(prefers-color-scheme: light)" '
            f'srcset="./assets/{match.group(1)}-light.svg" />'
            f'<img src="./assets/{match.group(1)}.svg"{match.group(2)}/></picture>'
        ),
        markdown,
    )


def write_readme(data):
    repo_rows = []
    for offset in range(0, len(data["featured"]), 2):
        links = []
        for index, repo in enumerate(data["featured"][offset:offset + 2], start=offset):
            links.append(
                f'<a href="{esc(repo["url"])}"><img src="./assets/sq-repo-{index}.svg" '
                f'width="49%" alt="{esc(repo["name"])}" /></a>'
            )
        repo_rows.append('<p align="center">\n' + "\n".join(links) + "\n</p>")
    markdown = f"""<p align="center">
  <img src="./assets/sq-hero.svg" width="100%" alt="{esc(data['name'])}, drawn in red squares" />
</p>

<p align="center">
  <img src="./assets/sq-about.svg" width="100%" alt="About {esc(data['name'])}, as a git log" />
</p>

<p align="center">
  <img src="./assets/sq-stack.svg" width="100%" alt="Languages and tools" />
</p>

<p align="center">
  <img src="./assets/sq-stats.svg" width="100%" alt="Stats and languages" />
</p>

<p align="center">
  <img src="./assets/sq-streak.svg" width="100%" alt="Contribution streak heatmap" />
</p>

<p align="center">
  <img src="./assets/sq-title.svg" width="100%" alt="Featured projects" />
</p>

{chr(10).join(repo_rows)}

<p align="center">
  <a href="https://github.com/{USERNAME}"><img src="./assets/sq-link-github.svg" width="24%" alt="GitHub" /></a>
  <a href="{LINKEDIN_URL}"><img src="./assets/sq-link-linkedin.svg" width="24%" alt="LinkedIn" /></a>
  <a href="mailto:{EMAIL}"><img src="./assets/sq-link-email.svg" width="24%" alt="Email" /></a>
</p>

<p align="center">
  <img src="./assets/sq-push.svg" width="100%" alt="git push origin main" />
</p>
"""
    Path("README.md").write_text(themed_readme(markdown), encoding="utf-8")


def generate(data):
    OUT_DIR.mkdir(exist_ok=True)
    current, longest, best_dates = streaks(data["weeks"])
    files = {
        "sq-hero.svg": build_hero(data),
        "sq-about.svg": build_about(data, current, longest),
        "sq-stack.svg": build_stack(),
        "sq-stats.svg": build_stats(data),
        "sq-streak.svg": build_streak(data, current, longest, best_dates),
        "sq-title.svg": build_title(),
        "sq-push.svg": build_push(data),
        "sq-link-github.svg": build_link("GitHub"),
        "sq-link-linkedin.svg": build_link("LinkedIn"),
        "sq-link-email.svg": build_link("Email"),
    }
    files.update(
        {f"sq-repo-{index}.svg": build_repo(repo, index) for index, repo in enumerate(data["featured"])}
    )
    for filename, svg in files.items():
        (OUT_DIR / filename).write_text(svg, encoding="utf-8")
        light = re.sub(
            r"#[0-9A-Fa-f]{6}",
            lambda match: LIGHT_COLORS.get(match.group(0).upper(), match.group(0)),
            svg,
        )
        (OUT_DIR / filename.replace(".svg", "-light.svg")).write_text(light, encoding="utf-8")
    write_readme(data)
    print(f"Generated {len(files) * 2} themed SVGs and README.md for @{USERNAME}.")


def main():
    generate(github_data())


if __name__ == "__main__":
    main()
