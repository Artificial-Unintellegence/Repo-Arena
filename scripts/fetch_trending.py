import os
import json
import time
import requests
from datetime import datetime, timedelta, timezone

TOKEN = os.getenv("GITHUB_TOKEN")
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "Repo-Arena"
}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"

CATEGORIES = {
    "⚡ Viral Breakout (Surging Existing Repos)": ("viral", "stars:>500"),
    "🚀 Hot New Releases (Created Last 7 Days)": ("new", ""),
    "🤖 AI, Agents & Automation": ("viral", "topic:ai stars:>200"),
    "🧠 Local LLMs & Open-Source Models": ("viral", "topic:llm stars:>100"),
    "🛡️ Cybersecurity & Privacy": ("viral", "topic:security stars:>200"),
    "🛠️ Developer Tools & CLI": ("viral", "topic:cli stars:>200"),
    "🏠 Self-Hosted Apps": ("viral", "topic:self-hosted stars:>300"),
    "🌐 Web & Full-Stack Frameworks": ("viral", "topic:web stars:>300"),
    "🐍 Python & Data Science": ("viral", "language:python topic:machine-learning stars:>300"),
    "🦀 Rust & Systems Programming": ("viral", "language:rust stars:>300"),
    "📱 Mobile Apps (Android & iOS)": ("viral", "topic:mobile stars:>200"),
    "📈 Trading & Quant Finance": ("viral", "topic:trading stars:>100")
}

def load_previous_stars():
    prev_map = {}
    if os.path.exists("data/trending.json"):
        try:
            with open("data/trending.json", "r", encoding="utf-8") as f:
                old_data = json.load(f)
            sections = old_data.get("categories", old_data) if isinstance(old_data, dict) else {}
            for repos in sections.values():
                if isinstance(repos, list):
                    for r in repos:
                        if "full_name" in r and "stargazers_count" in r:
                            prev_map[r["full_name"]] = r["stargazers_count"]
        except Exception:
            pass
    return prev_map

def compute_velocity(repo, prev_stars):
    now = datetime.now(timezone.utc)
    created = datetime.strptime(repo["created_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    age_days = max((now - created).total_seconds() / 86400.0, 1.0)
    stars = repo["stargazers_count"]
    stars_per_day = round(stars / age_days, 1)

    name = repo["full_name"]
    delta = stars - prev_stars[name] if name in prev_stars else 0
    return stars_per_day, delta, int(age_days)

def fetch_repos(mode, extra_filter, prev_stars):
    now = datetime.now(timezone.utc)
    if mode == "new":
        since = (now - timedelta(days=7)).strftime("%Y-%m-%d")
        query = f"created:>{since} {extra_filter}".strip()
        sort_by = "stars"
        per_page = 12
    else:
        pushed_since = (now - timedelta(days=3)).strftime("%Y-%m-%d")
        query = f"pushed:>{pushed_since} {extra_filter}".strip()
        sort_by = "updated"
        per_page = 35

    sep = chr(58) + chr(47) + chr(47)
    host = ".".join(["api", "github", "com"])
    api_url = f"https{sep}{host}/search/repositories"

    params = {
        "q": query,
        "sort": sort_by,
        "order": "desc",
        "per_page": per_page
    }
    resp = requests.get(api_url, headers=HEADERS, params=params, timeout=15)
    resp.raise_for_status()
    items = resp.json().get("items", [])

    enriched = []
    for r in items:
        vel, delta, age_days = compute_velocity(r, prev_stars)
        r["stars_per_day"] = vel
        r["star_delta"] = delta
        r["age_days"] = age_days
        r["viral_score"] = round((delta * 10) + vel, 2)
        enriched.append(r)

    if mode == "viral":
        enriched.sort(key=lambda x: x["viral_score"], reverse=True)

    return enriched[:10]

def generate_readme(all_data, updated_at):
    sep = chr(58) + chr(47) + chr(47)
    pages_host = ".".join(["artificial-unintellegence", "github", "io"])
    storefront_url = f"https{sep}{pages_host}/Repo-Arena/"
    badge_host = ".".join(["img", "shields", "io"])
    badge_url = f"https{sep}{badge_host}/badge/🌐_Live_Web_Arena-Open_Leaderboard-2ea44f?style=for-the-badge"

    lines = [
        "![Repo Arena Banner](assets/banner.png)\n",
        "# 🏆 Repo Arena — Live 6-Hour Top 10 GitHub Leaderboard",
        f"[![Open Web Arena]({badge_url})]({storefront_url})\n",
        f"> 🔥 **Live 6-Hour Leaderboard Race:** Every **6 hours**, the **Top 10 repositories** in each category are refreshed automatically! Watch projects battle in real time for the #1 spot • Last updated: **{updated_at}** • [**Enter Live Web Arena →**]({storefront_url})\n",
        "Discover viral open-source breakouts, high-velocity new releases, AI agents, and self-hosted apps competing for the Top 10 across GitHub.\n"
    ]

    for category, repos in all_data.items():
        lines.append(f"## {category}\n")
        lines.append("| Rank | Repository | Language | Total Stars | Velocity | Description |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- |")
        for idx, repo in enumerate(repos, start=1):
            name = repo["full_name"]
            url = repo["html_url"]
            stars = f"⭐ {repo['stargazers_count']:,}"
            delta_str = f" (+{repo['star_delta']})" if repo.get("star_delta", 0) > 0 else ""
            vel = f"⚡ {repo['stars_per_day']}/day{delta_str}"
            lang = repo["language"] or "General"
            desc = (repo["description"] or "No description provided.").replace("|", "-").replace("\n", " ").strip()
            if len(desc) > 85:
                desc = desc[:82] + "..."
            lines.append(f"| {idx} | [**{name}**]({url}) | `{lang}` | {stars} | {vel} | {desc} |")
        lines.append("\n")

    lines.append("---\n")
    lines.append("## 🔒 License & Copyright\n")
    lines.append("**Copyright © 2026 Artificial-Unintellegence. All Rights Reserved.**\n")
    lines.append("Unauthorized copying, modification, redistribution, or reuse of this repository's code, design, or assets is strictly prohibited. See [`LICENSE`](LICENSE) for full terms.\n")

    with open("README.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

if __name__ == "__main__":
    prev_stars = load_previous_stars()
    updated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    marketplace_data = {}

    for title, (mode, extra_filter) in CATEGORIES.items():
        marketplace_data[title] = fetch_repos(mode, extra_filter, prev_stars)
        time.sleep(2.5)

    os.makedirs("data", exist_ok=True)
    payload = {
        "updated_at": updated_at,
        "categories": marketplace_data
    }
    with open("data/trending.json", "w", encoding="utf-8") as jf:
        json.dump(payload, jf, indent=2)

    generate_readme(marketplace_data, updated_at)
