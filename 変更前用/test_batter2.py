# import requests
# import pandas as pd

# # ソフトバンク打者成績（2025年度）のURL（英語版）
# URL_SOFTBANK_BATTERS = "https://npb.jp/bis/eng/2025/stats/idb1_h.html"


# def fetch_softbank_batters():
#     """SoftBank batters stats (English page) を DataFrame で取得"""

#     response = requests.get(URL_SOFTBANK_BATTERS)
#     response.raise_for_status()
#     html = response.text

#     # 英語版はこれで OK（1個めの表を取るだけ）
#       # 2 表を読み込む（2行目をヘッダーとして扱う）
#     tables = pd.read_html(html, header=1)
#     df = tables[0]
    
#     return df


# def add_ops_and_rank(df):
#     """OPS を計算して、高い順に並べ替えた DataFrame を返す"""

#     # まず必要な列を数値に変換
#     df["SLG"] = pd.to_numeric(df["SLG"], errors="coerce")
#     df["OBP"] = pd.to_numeric(df["OBP"], errors="coerce")

#     # OPS = SLG + OBP
#  # OPS計算はそのまま
#     df["OPS"] = df["OBP"] + df["SLG"]

#     # ★ここから追加（この5行を追加）
#     df["BatterScore"] = (
#         df["OPS"] * 600
#         + df["HR"] * 4
#         + df["RBI"] * 1.5
#         + df["AVG"] * 200
#         + df["R"] * 1
#     )

#     # ★並び替えを OPS ではなく BatterScore に変更
#     df = df.sort_values("BatterScore", ascending=False)


#     return df_sorted


# def show_top10(df_sorted):
#     """コンソール用：OPS TOP10 を表示"""

#     # ① ここを 10 にする
#     top10 = df_sorted.head(10)

#     print("=== SoftBank batters OPS TOP10 ===")
#     # ② ループも top10 を回す
#     for rank, (_, row) in enumerate(top10.iterrows(), start=1):
#         player = row["Player"]
#         avg = row["AVG"]
#         obp = row["OBP"]
#         slg = row["SLG"]
#         ops = row["OPS"]
#         print(f"{rank}位  {player}  AVG:{avg}  OBP:{obp}  SLG:{slg}  OPS:{ops:.3f}")


# if __name__ == "__main__":
#     # 単体テスト用：まずはここだけ実行してみる
#     df = fetch_softbank_batters()
#     df_sorted = add_ops_and_rank(df)
#     show_top10(df_sorted)





