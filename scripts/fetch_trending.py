def generate_readme(all_data, updated_at):
    sep = chr(58) + chr(47) + chr(47)
    pages_host = ".".join(["artificial-unintellegence", "github", "io"])
    storefront_url = f"https{sep}{pages_host}/trending-github-marketplace/"
    badge_host = ".".join(["img", "shields", "io"])
    badge_url = f"https{sep}{badge_host}/badge/🌐_Live_Web_Storefront-Open_Marketplace-2ea44f?style=for-the-badge"

    lines = [
        "# 🔥 Trending GitHub Marketplace — Top 10 Live Race",
        f"[![Open Web Storefront]({badge_url})]({storefront_url})\n",
        f"> 🏆 **Live 6-Hour Leaderboard Race:** Every **6 hours**, the **Top 10 repositories** in each category are refreshed automatically! Watch projects compete in real time for a spot at the top • Last updated: **{updated_at}** • [**Browse Interactive Storefront →**]({storefront_url})\n",
        "Discover viral open-source breakouts, high-velocity new releases, AI agents, and self-hosted apps battling for the Top 10 across GitHub.\n"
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
