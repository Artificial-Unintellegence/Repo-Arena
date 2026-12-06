import os
import json
import time
import requests
from datetime import datetime, timedelta, timezone

TOKEN = os.getenv("GITHUB_TOKEN")
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "Trending-GitHub-Marketplace"
}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"

CATEGORIES = {
    "🚀 Overall Trending (Last 7 Days)": "",
    "🤖 Artificial Intelligence & Agents": "topic:ai",
    "🛡️ Cybersecurity & Privacy": "topic:security",
    "🛠️ Developer Tools & CLI": "topic:cli",
    "🏠 Self-Hosted Apps": "topic:self-hosted"
}

def fetch_repos(topic_query=""):
    since_date = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%d")
    query = f"created:>{since_date} {topic_query}".strip()
    sep = chr(58) + chr(47) + chr(47)
    host = ".".join(["api", "github", "com"])
    api_url = f"https{sep}{host}/search/repositories"
    params = {
        "q": query,
        "sort": "stars",
        "order": "desc",
        "per_page": 10
    }
    resp = requests.get(api_url, headers=HEADERS, params=params, timeout=15)
    resp.raise_for_status()
    return resp.json().get("items", [])

def generate_readme(all_data):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# 🔥 Trending GitHub Marketplace",
        f"> Automatically updated every 6 hours • Last updated: **{now}**\n",
        "Discover the fastest-growing open-source projects, AI tools, and self-hosted apps across GitHub.\n"
    ]

    for category, repos in all_data.items():
        lines.append(f"## {category}\n")
        lines.append("| Rank | Repository | Language | Stars | Description |")
        lines.append("| :--- | :--- | :--- | :--- | :--- |")
        for idx, repo in enumerate(repos, start=1):
            name = repo["full_name"]
            url = repo["html_url"]
            stars = f"⭐ {repo['stargazers_count']:,}"
            lang = repo["language"] or "General"
            desc = (repo["description"] or "No description provided.").replace("|", "-").replace("\n", " ").strip()
            if len(desc) > 95:
                desc = desc[:92] + "..."
            lines.append(f"| {idx} | [**{name}**]({url}) | `{lang}` | {stars} | {desc} |")
        lines.append("\n")

    with open("README.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

if __name__ == "__main__":
    marketplace_data = {}
    for title, topic in CATEGORIES.items():
        marketplace_data[title] = fetch_repos(topic)
        time.sleep(2)

    os.makedirs("data", exist_ok=True)
    with open("data/trending.json", "w", encoding="utf-8") as jf:
        json.dump(marketplace_data, jf, indent=2)

    generate_readme(marketplace_data)
