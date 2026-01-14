# import requests
# import pandas as pd
# import numpy as np 

# # ソフトバンク打者成績（2025年度）のURL（英語版）
# URL_SOFTBANK_BATTERS = "https://npb.jp/bis/eng/2025/stats/idb1_h.html"


# def fetch_softbank_batters():
#     """SoftBank batters stats (English page) を DataFrame で取得"""

#     response = requests.get(URL_SOFTBANK_BATTERS)
#     response.raise_for_status()
#     html = response.text

#   # 英語版はこれで OK（1個めの表を取るだけ）
#   # 2 表を読み込む（2行目をヘッダーとして扱う）
#     tables = pd.read_html(html, header=1)
#     df = tables[0]
    
#     return df

# def add_ops_and_rank(df):
#     df = df.copy()

#     # 数値に変換したい列
#     num_cols = ["AVG", "OBP", "SLG", "HR", "RBI", "H", "PA"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce")

#     # ★ OPS をちゃんと計算
#     df["OPS"] = df["OBP"] + df["SLG"]

#     # ★ 独自スコア（例：あなたの好みに合わせて調整OK）
#         # ★ 独自スコア（バランス型）
#         # ★ 独自スコア（あなた専用・長打＆本塁打重視＋バランス型）
#        # ★ あなたの選択（1A・2A・3B）に基づく最強スコア
#     df["Score"] = (
#         df["OPS"] * 650       # 攻撃力ベース（維持）
#         + df["SLG"] * 500      # さらに強化した長打力
#         + df["OBP"] * 370      # 出塁能力も重視
#         + df["AVG"] * 150      # ミート力は補助的
#         + df["HR"] * 35        # HRをより強く評価
#         + df["RBI"] * 8        # 勝負強さ
#         + df["H"] * 1.2        # 安定した結果（走塁2Aによる微強化）
#         + df["PA"] * 0.2      # レギュラー・走塁評価 の強化
#     )
#     df["Score"] = df["Score"] * (1 - np.exp(-df["PA"] / 300))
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

# def debug_check_order(df):
#     # OPS順TOP10
#     print("=== OPS順 TOP10 ===")
#     df_ops = df.sort_values("OPS", ascending=False).head(10)
#     for i, (_, row) in enumerate(df_ops.iterrows(), start=1):
#         print(f"{i}位  {row['Player']}: OPS={row['OPS']:.3f}")

#     print()

#     # Score順TOP10
#     print("=== Score順 TOP10 ===")
#     df_score = df.sort_values("Score", ascending=False).head(10)
#     for i, (_, row) in enumerate(df_score.iterrows(), start=1):
#         print(f"{i}位  {row['Player']}: OPS={row['OPS']:.3f}  Score={row['Score']:.1f}")



# if __name__ == "__main__":
#     df = fetch_softbank_batters()
#     df_sorted = add_ops_and_rank(df)
#     show_top10(df_sorted)

#     # 追加で順番チェック





