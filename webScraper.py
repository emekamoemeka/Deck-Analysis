import csv
import time
import requests
from collections import Counter, deque
API_KEY = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiIsImtpZCI6IjI4YTMxOGY3LTAwMDAtYTFlYi03ZmExLTJjNzQzM2M2Y2NhNSJ9.eyJpc3MiOiJzdXBlcmNlbGwiLCJhdWQiOiJzdXBlcmNlbGw6Z2FtZWFwaSIsImp0aSI6ImMzYjE2ODAzLTU2OTAtNGQ2Mi04MjcyLWI5NzA4ZTExM2Y1OSIsImlhdCI6MTc3Mjc3MjI4Mywic3ViIjoiZGV2ZWxvcGVyLzc2NzQ1N2Y3LTRjOTctYjkyNi1jMzA0LWI0YThlYTZkMGNmNSIsInNjb3BlcyI6WyJyb3lhbGUiXSwibGltaXRzIjpbeyJ0aWVyIjoiZGV2ZWxvcGVyL3NpbHZlciIsInR5cGUiOiJ0aHJvdHRsaW5nIn0seyJjaWRycyI6WyI0NS43OS4yMTguNzkiLCI5OC4xNzIuNy4xMTUiXSwidHlwZSI6ImNsaWVudCJ9XX0.eQVj6mXkNVM7t3aR2XVXMbmNyWQKCNm7JrmKZOrK7e25esnyB-ISbdySpDaEJGs_qw1xQN1pLh1Dnr4I3WvztA"

# Start with a few real player tags.
SEED_TAGS = [
    "#C0G20PR2",
    "#P9YVJ0L2",
    "#2PP",
]

BASE_URL = "https://api.clashroyale.com/v1"
HEADERS = {"Authorization": f"Bearer {API_KEY}"}

MAX_PLAYERS_TO_SCAN = 200
REQUEST_DELAY = 0.2


def safe_get(url, retries=3):
    for attempt in range(retries):
        r = requests.get(url, headers=HEADERS, timeout=20)

        if r.status_code == 200:
            return r

        if r.status_code == 429:
            wait = (attempt + 1) * 1.0
            print(f"Rate limited. Sleeping {wait:.1f}s")
            time.sleep(wait)
            continue

        print(f"Request failed: {r.status_code} -> {r.text[:200]}")
        return r

    return r


def get_battlelog(player_tag):
    encoded_tag = player_tag.replace("#", "%23")
    url = f"{BASE_URL}/players/{encoded_tag}/battlelog"
    r = safe_get(url)

    if r.status_code != 200:
        return []

    data = r.json()
    return data if isinstance(data, list) else []


def extract_deck(side_obj):
    cards = side_obj.get("cards", [])
    return [card["name"] for card in cards if "name" in card][:8]


def get_card_elixir_lookup():
    url = f"{BASE_URL}/cards"
    r = safe_get(url)

    if r.status_code != 200:
        return {}

    data = r.json()
    return {
        card["name"]: card.get("elixirCost")
        for card in data.get("items", [])
    }


def avg_elixir(deck, elixir_lookup):
    costs = [elixir_lookup.get(card) for card in deck if elixir_lookup.get(card) is not None]
    return round(sum(costs) / len(costs), 2) if costs else None


def main():
    elixir_lookup = get_card_elixir_lookup()

    queue = deque(SEED_TAGS)
    seen_players = set()
    deck_counter = Counter()
    deck_examples = {}

    while queue and len(seen_players) < MAX_PLAYERS_TO_SCAN:
        player_tag = queue.popleft()

        if player_tag in seen_players:
            continue

        seen_players.add(player_tag)
        print(f"[{len(seen_players)}/{MAX_PLAYERS_TO_SCAN}] Scanning {player_tag}")

        battles = get_battlelog(player_tag)
        print(f"  battles found: {len(battles)}")

        for battle in battles:
            for side_name in ["team", "opponent"]:
                side = battle.get(side_name, [])
                if not side or not isinstance(side, list):
                    continue

                deck = extract_deck(side[0])
                if len(deck) != 8:
                    continue

                deck_key = tuple(sorted(deck))
                deck_counter[deck_key] += 1

                if deck_key not in deck_examples:
                    deck_examples[deck_key] = {
                        "deck": deck,
                        "battle_type": battle.get("type", ""),
                        "source_player": player_tag,
                        "side": side_name,
                    }

            for opp in battle.get("opponent", []):
                opp_tag = opp.get("tag")
                if opp_tag and opp_tag not in seen_players:
                    queue.append(opp_tag)

        time.sleep(REQUEST_DELAY)

    with open("top_100_decks.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "rank",
                "frequency",
                "deck",
                "avg_elixir",
                "battle_type_example",
                "source_player_example",
                "side_example",
            ],
        )
        writer.writeheader()

        for rank, (deck_key, frequency) in enumerate(deck_counter.most_common(100), start=1):
            example = deck_examples[deck_key]
            deck = example["deck"]

            writer.writerow({
                "rank": rank,
                "frequency": frequency,
                "deck": " | ".join(deck),
                "avg_elixir": avg_elixir(deck, elixir_lookup),
                "battle_type_example": example["battle_type"],
                "source_player_example": example["source_player"],
                "side_example": example["side"],
            })

    print(f"\nDone. Scanned {len(seen_players)} players.")
    print(f"Unique decks found: {len(deck_counter)}")
    print("Saved top 100 decks to top_100_decks.csv")


if __name__ == "__main__":
    main()