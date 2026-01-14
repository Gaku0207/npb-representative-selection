import requests
import pandas as pd
from io import StringIO

from score_utils import calculate_pitcher_score

# ソフトバンク投手成績（2025）英語ページ
URL_SOFTBANK_PITCHERS = "https://npb.jp/bis/eng/2025/stats/idp1_h.html"


def fetch_softbank_pitchers() -> pd.DataFrame:
    """
    SoftBank pitchers stats (English page) を DataFrame で取得
    """
    response = requests.get(URL_SOFTBANK_PITCHERS)
    response.raise_for_status()
    html = response.text

    # 2行目をヘッダーとして扱う
    tables = pd.read_html(StringIO(html), header=1)
    df = tables[0]
    return df


def add_score_and_rank(df: pd.DataFrame) -> pd.DataFrame:
    """
    score_utils.calculate_pitcher_score を使って
    Score を計算し、Score 降順に並べた DataFrame を返す
    """
    df_scored = calculate_pitcher_score(df.copy())
    df_sorted = df_scored.sort_values("Score", ascending=False)
    return df_sorted


def show_top10(df_sorted: pd.DataFrame) -> None:
    """
    コンソール用：投手スコア TOP10 を表示
    """
    top10 = df_sorted.head(10)

    print("=== SoftBank pitchers Score TOP10 ===")
    for rank, (_, row) in enumerate(top10.iterrows(), start=1):
        # 列名が "Pitcher" か "Player" かに対応
        name = row.get("Pitcher", row.get("Player", "Unknown"))
        era = row.get("ERA", "")
        ip = row.get("IP", "")
        so = row.get("SO", "")
        h = row.get("H", "")
        bb = row.get("BB", "")
        score = row.get("Score", 0)

        print(
            f"{rank}位  {name}  "
            f"ERA:{era}  IP:{ip}  SO:{so}  H:{h}  BB:{bb}  Score:{score:.1f}"
        )


if __name__ == "__main__":
    df_raw = fetch_softbank_pitchers()
    df_scored = add_score_and_rank(df_raw)
    show_top10(df_scored)
