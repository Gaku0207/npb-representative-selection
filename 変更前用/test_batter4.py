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
#     """打者の総合スコアを計算して、Score順に並べ替えたDataFrameを返す"""

#     # 数値にしておきたい列
#     num_cols = ["AVG", "OBP", "SLG", "OPS", "HR", "RBI", "SB", "G", "PA"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce")
#         else:
#             # もし列がなければ0で作っておく（安全策）
#             df[col] = 0

#     # 打者用の総合スコア（シンプル版）
#     # ・OPSと出塁率を重視
#     # ・長打率と打率もそこそこ加点
#     # ・HRと打点、盗塁も少し加点
#     df["Score"] = (
#         df["OPS"] * 400
#         + df["OBP"] * 350
#         + df["SLG"] * 250
#         + df["AVG"] * 200
#         + df["HR"] * 3
#         + df["RBI"] * 1.5
#         + df["SB"] * 1.0
#     )

#     # スコアの高い順にソート
#     df_sorted = df.sort_values("Score", ascending=False)

#     return df_sorted


# def show_top10(df_sorted):
#     """コンソール用：打者スコア TOP10 を表示"""

#     top10 = df_sorted.head(10)

#     print("=== SoftBank batters Score TOP10 ===")
#     for rank, (_, row) in enumerate(top10.iterrows(), start=1):
#         name = row.get("Player", "Unknown")
#         avg = row.get("AVG", "")
#         obp = row.get("OBP", "")
#         slg = row.get("SLG", "")
#         ops = row.get("OPS", "")
#         hr = row.get("HR", "")
#         rbi = row.get("RBI", "")

#         score = row.get("Score", 0)
#         # NaN 対策
#         if pd.isna(score):
#             score = 0

#         print(
#             f"{rank:2d}位  {name}  "
#             f"AVG:{avg}  OBP:{obp}  SLG:{slg}  OPS:{ops}  "
#             f"HR:{hr}  RBI:{rbi}  Score:{score:.1f}"
#         )



# if __name__ == "__main__":
#     # 単体テスト用：まずはここだけ実行してみる
#     df = fetch_softbank_batters()
#     df_sorted = add_ops_and_rank(df)
#     show_top10(df_sorted)





