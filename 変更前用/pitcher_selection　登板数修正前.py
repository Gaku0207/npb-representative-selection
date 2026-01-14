# # pitcher_selection.py
# # NPB投手代表メンバー選出（シンプル版）
# # ・独自Scoreでソート
# # ・上位5人＝先発ローテ
# # ・次の5人＝ベンチ（中継ぎ・抑え混合）

# import pandas as pd


# def select_pitchers(league_df: pd.DataFrame) -> dict:
#     """
#     投手代表メンバーを選ぶ（シンプル版）

#     Parameters
#     ----------
#     league_df : pd.DataFrame
#         league_loader.load_league_pitchers(year) で作られた
#         12球団分の投手成績 DataFrame

#     Returns
#     -------
#     dict
#         {
#             "starters": [ {...}, {...}, ... ],  # 先発ローテ5人
#             "bench":    [ {...}, {...}, ... ],  # ベンチ5人
#         }
#         各 dict のキー例：
#         "Pitcher", "TEAM", "G", "W", "L", "ERA", "IP",
#         "SO", "WHIP", "Score", ...
#     """

#     df = league_df.copy()

#     required_cols = [
#         "Pitcher",  # 投手名
#         "TEAM",
#         "G",
#         "W",
#         "L",
#         "ERA",
#         "IP",
#         "SO",
#         "WHIP",
#         "Score",
#     ]
#     for col in required_cols:
#         if col not in df.columns:
#             raise KeyError(
#                 f"select_pitchers: required column '{col}' not found. "
#                 f"columns={list(df.columns)}"
#             )

#     # ★ 追加1: Score が 0 以下の投手は除外
#     df = df[df["Score"] > 0].copy()

#     # ★ 追加2: 投球回が極端に少ない投手は除外（1回だけ投げたなど）
#     # IP は「小数イニング」に変換済み想定（score_utils / league_loader 側）。
#     if "IP" in df.columns:
#         df = df[df["IP"] >= 10].copy()  # 10イニング未満は除外（目安）

#     df = df.dropna(subset=["Score", "WHIP"])

#     # Score が高い順にソート（同値は WHIP が良い方を優先）
#     df = df.sort_values(["Score", "WHIP"], ascending=[False, True]).reset_index(
#         drop=True
#     )

#     starters_df = df.head(5)   # 先発ローテ候補
#     bench_df = df.iloc[5:10]   # ベンチ（中継ぎ・抑え）

#     result = {
#         "starters": starters_df.to_dict(orient="records"),
#         "bench": bench_df.to_dict(orient="records"),
#     }
#     return result
