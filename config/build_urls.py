import json

START = 2010
END = 2025

urls = {}

for year in range(START, END + 1):
    urls[str(year)] = {
        "batters": f"https://npb.jp/bis/{year}/stats/bat_league.html",
        "pitchers": f"https://npb.jp/bis/{year}/stats/pit_league.html"
    }

with open("urls.json", "w", encoding="utf-8") as f:
    json.dump(urls, f, ensure_ascii=False, indent=2)

print("urls.json updated!")
