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

    with open("README.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
