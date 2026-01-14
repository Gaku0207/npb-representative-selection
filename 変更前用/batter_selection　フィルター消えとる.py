# # batter_selection.py
# # NPB打者代表メンバー選出（シンプル版）
# # ・OPSでソート
# # ・上位9人＝スタメン
# # ・次の4人＝ベンチ
# # ・CSV列は Player / TEAM / AVG / HR / RBI / OPS / Score を利用

# import pandas as pd


# def select_batters(league_df: pd.DataFrame) -> dict:
#     """
#     野手代表メンバーを選ぶ（シンプル版）

#     Parameters
#     ----------
#     league_df : pd.DataFrame
#         league_loader.load_league_batters(year) で作られた
#         12球団分の打者成績 DataFrame

#     Returns
#     -------
#     dict
#         {
#             "starters": [ {...}, {...}, ... ],  # スタメン9人（dictのリスト）
#             "bench":    [ {...}, {...}, ... ],  # ベンチ4人
#         }
#         各 dict のキー例：
#         "Player", "TEAM", "AVG", "HR", "RBI", "OPS", "Score", ...
#     """

#     df = league_df.copy()

#     # 必要な列が揃っているかチェック（無ければ KeyError にして原因をはっきりさせる）
#     required_cols = ["Player", "TEAM", "AVG", "HR", "RBI", "OPS", "Score"]
#     for col in required_cols:
#         if col not in df.columns:
#             raise KeyError(
#                 f"select_batters: required column '{col}' not found. "
#                 f"columns={list(df.columns)}"
#             )

#     # OPS の高い順にソート（同値の場合は Score でさらにソート）
#     df = df.sort_values(["OPS", "Score"], ascending=[False, False]).reset_index(drop=True)

#     # スタメン9人 + ベンチ4人を単純に上から切り出す
#     starters_df = df.head(9)
#     bench_df = df.iloc[9:13]

#     # Jinja2 で扱いやすいように dict のリストに変換して返す
#     result = {
#         "starters": starters_df.to_dict(orient="records"),
#         "bench": bench_df.to_dict(orient="records"),
#     }
#     return result
