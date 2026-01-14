# # batter_selection.py
# # 12球団の打者データ（league_loader.load_league_batters() の結果）から
# # ・スタメン9人
# # ・ベンチ4枠（代打・代走・守備・ユーティリティ）
# # を選ぶモジュール

# from __future__ import annotations

# import pandas as pd


# def _ensure_numeric(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
#     """指定列を数値型にそろえる（文字列が混ざっていても強制変換）"""
#     df = df.copy()
#     for col in cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce")
#         else:
#             df[col] = 0
#     return df


# def select_batters(league_df: pd.DataFrame) -> dict:
#     """
#     12球団全体の打者DataFrameから
#       - スタメン9人（Score上位）
#       - ベンチ4枠（代打 / 代走 / 守備 / ユーティリティ）
#     を選んで返す。

#     Parameters
#     ----------
#     league_df : pandas.DataFrame
#         league_loader.load_league_batters() で作った打者成績のDataFrame

#     Returns
#     -------
#     result : dict
#         {
#             "starters": DataFrame(9行),
#             "bench": {
#                 "pinch_hitter": Series or None,
#                 "runner": Series or None,
#                 "defense": Series or None,
#                 "utility": Series or None,
#             }
#         }
#     """

#     # --- 安全のため数値列をそろえる ---
#     num_cols = ["AVG", "OBP", "SLG", "OPS", "HR", "RBI", "SB", "CS", "H", "PA", "Score"]
#     df = _ensure_numeric(league_df, num_cols)

#     # ---------- スタメン9人（Score 上位） ----------
#     starters = df.sort_values("Score", ascending=False).head(9)

#     # スタメン以外の選手だけをベンチ候補にする
#     remaining = df[~df["Player"].isin(starters["Player"])].copy()

#     # 何も残っていないケースへの保険
#     if remaining.empty:
#         return {
#             "starters": starters,
#             "bench": {
#                 "pinch_hitter": None,
#                 "runner": None,
#                 "defense": None,
#                 "utility": None,
#             },
#         }

#     # ---------- 代打候補：長打力＋OPS重視 ----------
#     # ホームラン・長打・OPS を重視したシンプルな指標
#     remaining["PH_score"] = (
#         remaining["SLG"] * 400
#         + remaining["OPS"] * 300
#         + remaining["HR"] * 10
#         + remaining["RBI"] * 3
#     )
#     pinch_hitter = remaining.sort_values("PH_score", ascending=False).iloc[0] if len(remaining) > 0 else None

#     # 使用済み選手名を管理
#     used_names = set(starters["Player"].tolist())
#     if pinch_hitter is not None:
#         used_names.add(pinch_hitter["Player"])

#     # ---------- 代走候補：盗塁数＋成功率 ----------
#     runner = None
#     runner_candidates = remaining[~remaining["Player"].isin(used_names)].copy()
#     if not runner_candidates.empty:
#         sb_base = runner_candidates["SB"] + runner_candidates["CS"]
#         # 盗塁試行がある選手だけ成功率を計算
#         success_rate = sb_base.where(sb_base > 0, 0)
#         success_rate = runner_candidates["SB"] / success_rate.replace(0, 1)

#         runner_candidates["RUN_score"] = (
#             runner_candidates["SB"] * 3.0  # 盗塁数
#             + success_rate * 5.0           # 成功率
#             + runner_candidates["AVG"] * 100  # 打率も少し見る
#         )
#         runner_candidates = runner_candidates.sort_values("RUN_score", ascending=False)
#         if len(runner_candidates) > 0:
#             runner = runner_candidates.iloc[0]
#             used_names.add(runner["Player"])

#     # ---------- 守備要員候補：打撃そこそこ＋出場機会多め ----------
#     defense = None
#     defense_candidates = remaining[~remaining["Player"].isin(used_names)].copy()
#     if not defense_candidates.empty:
#         # 守備指標が無いので、
#         # ・打率（AVG）
#         # ・打席数の代わりに PA があればそれを、無ければ AB や H で代用
#         pa_col = "PA" if "PA" in defense_candidates.columns else "AB" if "AB" in defense_candidates.columns else "H"
#         defense_candidates["DEF_score"] = (
#             defense_candidates["AVG"] * 200
#             + defense_candidates[pa_col] * 0.5
#         )
#         defense_candidates = defense_candidates.sort_values("DEF_score", ascending=False)
#         if len(defense_candidates) > 0:
#             defense = defense_candidates.iloc[0]
#             used_names.add(defense["Player"])

#     # ---------- ユーティリティ：残りの中で総合Score上位 ----------
#     utility = None
#     utility_candidates = remaining[~remaining["Player"].isin(used_names)].copy()
#     if not utility_candidates.empty:
#         utility_candidates = utility_candidates.sort_values("Score", ascending=False)
#         utility = utility_candidates.iloc[0]

#     # ---------- 結果をまとめて返す ----------
#     result = {
#         "starters": starters,
#         "bench": {
#             "pinch_hitter": pinch_hitter,
#             "runner": runner,
#             "defense": defense,
#             "utility": utility,
#         },
#     }
#     return result
