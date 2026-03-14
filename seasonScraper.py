import csv
import re
import time
from playwright.sync_api import sync_playwright

SEASONS = [
    "2025-05",
    "2025-06",
    "2025-07",
    "2025-08",
    "2025-09",
    "2025-10",
    "2025-11",
    "2025-12",
    "2026-01",
    "2026-02",
]

TOP_N = 100


def season_url(season):
    return f"https://royaleapi.com/decks/leaderboard/season/{season}?lang=en"


def extract_share_links_from_html(html):
    return list(dict.fromkeys(re.findall(
        r'https://link\.clashroyale\.com/deck/en\?deck=[^"\']+',
        html
    )))


def parse_rank_blocks(text):
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    blocks = []
    current = None

    for line in lines:
        if re.fullmatch(r"\d{1,3}", line):
            rank = int(line)
            if 1 <= rank <= 200:
                if current:
                    blocks.append(current)
                current = {"rank": rank, "lines": [line]}
                continue
        if current:
            current["lines"].append(line)

    if current:
        blocks.append(current)

    return sorted(blocks, key=lambda x: x["rank"])


def guess_player_and_stats(block_lines):
    player_name = ""
    score = ""
    avg_elixir = ""

    lines = block_lines[1:] if block_lines else []

    for line in lines:
        if re.fullmatch(r"\d{1,2},\d{3}", line):
            score = line.replace(",", "")
            break

    decimals = [line for line in lines if re.fullmatch(r"\d\.\d", line)]
    if decimals:
        avg_elixir = decimals[0]

    for line in lines:
        if (
            not re.fullmatch(r"\d{1,2},\d{3}", line)
            and not re.fullmatch(r"\d\.\d", line)
            and "link.clashroyale.com" not in line
            and line.upper() not in {"LINK", "QR_CODE"}
        ):
            player_name = line
            break

    return player_name, score, avg_elixir


def scrape_season(page, season, limit=100):
    url = season_url(season)
    print(f"Opening {url}")
    page.goto(url, wait_until="networkidle", timeout=60000)

    html = page.content()
    text = page.locator("body").inner_text()

    share_links = extract_share_links_from_html(html)
    rank_blocks = parse_rank_blocks(text)

    if not share_links:
        raise RuntimeError(f"No deck share links found for {season}")

    if not rank_blocks:
        raise RuntimeError(f"No rank blocks found for {season}")

    count = min(limit, len(share_links), len(rank_blocks))
    rows = []

    for i in range(count):
        block = rank_blocks[i]
        link = share_links[i]
        player_name, score, avg_elixir = guess_player_and_stats(block["lines"])

        rows.append({
            "season": season,
            "rank": block["rank"],
            "player_name": player_name,
            "score": score,
            "avg_elixir": avg_elixir,
            "deck_share_link": link,
            "season_page": url,
        })

    return rows


def main():
    all_rows = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page.set_extra_http_headers({
            "Accept-Language": "en-US,en;q=0.9"
        })

        for season in SEASONS:
            try:
                rows = scrape_season(page, season, TOP_N)
                all_rows.extend(rows)
                print(f"{season}: got {len(rows)} rows")
            except Exception as e:
                print(f"{season}: FAILED -> {e}")

            time.sleep(2)

        browser.close()

    with open("royaleapi_top_100_decks_10_seasons.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "season",
                "rank",
                "player_name",
                "score",
                "avg_elixir",
                "deck_share_link",
                "season_page",
            ],
        )
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"Saved {len(all_rows)} rows total.")


if __name__ == "__main__":
    main()