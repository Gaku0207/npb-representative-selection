# # batter_selection.py
# from league_loader import load_league_batters

# import pandas as pd


# def select_batters(league_df):
#     """
#     野手：スタメン9人＋ベンチ4人を選ぶ（ポジションなし簡易版A-1）

#     ・スタメン9人：Score の高い順
#     ・ベンチ：
#         - 代打       : PAが少なめで打撃Scoreの高い選手
#         - 代走       : 盗塁成功率の高い選手
#         - 守備要員   : 打率(AVG)が高い選手（守備指標の代用）
#         - ユーティリティ: OPSとAVGのバランスが良い選手
#     """

#     df = league_df.copy()

#     # 選手名の列名を決定
#     name_col = "Player" if "Player" in df.columns else df.columns[0]

#     # 数値列を一応きちんと数値化しておく
#     num_cols = ["AVG", "OBP", "SLG", "OPS", "HR", "RBI", "H", "PA", "SB", "CS", "Score"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce")

#     # OPS が無い場合は OBP + SLG から作る（保険）
#     if "OPS" not in df.columns and "OBP" in df.columns and "SLG" in df.columns:
#         df["OPS"] = df["OBP"] + df["SLG"]

#     # Score が無い場合は簡易スコアを作る（保険）
#     if "Score" not in df.columns:
#      df["Score"] = (
#     df.get("OPS", 0) * 550    # 総合力のベース
#     + df.get("AVG", 0) * 250  # コンスタントに打てるか
#     + df.get("HR", 0) * 12    # ホームラン
#     + df.get("RBI", 0) * 4    # 打点
#     + df.get("H", 0) * 1      # 安打
#     + df.get("PA", 0) * 0.03  # 出場機会（少しだけ補正）
# )


#     # -----------------------------
#     # 1) スタメン：Score 上位9人
#     # -----------------------------
#     df_sorted = df.sort_values("Score", ascending=False)
#     starters = df_sorted.head(9)

#     used_names = set(starters[name_col])

#     # -----------------------------
#     # 2) ベンチ4枠
#     # -----------------------------

#     # 2-1) 代打候補：PA が少なめで、スタメン以外、Scoreの高い順
#     bench_pinch = None
#     ph_pool = df[~df[name_col].isin(used_names)].copy()
#     if len(ph_pool) > 0:
#         if "PA" in ph_pool.columns:
#             ph_low_pa = ph_pool[ph_pool["PA"].fillna(0) < 200]
#             if len(ph_low_pa) > 0:
#                 ph_pool = ph_low_pa
#         bench_pinch = ph_pool.sort_values("Score", ascending=False).iloc[0]
#         used_names.add(bench_pinch[name_col])

#     # 2-2) 代走候補：SB成功率が高い選手
#     bench_runner = None
#     if "SB" in df.columns:
#         run_pool = df[~df[name_col].isin(used_names)].copy()
#         if len(run_pool) > 0:
#             run_pool["SB_att"] = run_pool["SB"].fillna(0) + run_pool.get("CS", 0).fillna(0)
#             run_pool = run_pool[run_pool["SB_att"] > 0]
#             if len(run_pool) > 0:
#                 run_pool["SB_rate"] = run_pool["SB"] / run_pool["SB_att"]
#                 # 成功率 → SB数 → Score の優先順位でソート
#                 run_pool = run_pool.sort_values(
#                     ["SB_rate", "SB", "Score"], ascending=[False, False, False]
#                 )
#                 bench_runner = run_pool.iloc[0]
#                 used_names.add(bench_runner[name_col])

#     # 2-3) 守備要員：AVG が高い選手（スタメン・他ベンチを除外）
#     bench_defense = None
#     if "AVG" in df.columns:
#         def_pool = df[~df[name_col].isin(used_names)].copy()
#         if len(def_pool) > 0:
#             if "PA" in def_pool.columns:
#                 # 打席数がある程度ある選手を優先
#                 main_pool = def_pool[def_pool["PA"].fillna(0) >= 50]
#                 if len(main_pool) > 0:
#                     def_pool = main_pool
#             bench_defense = def_pool.sort_values(
#                 ["AVG", "Score"], ascending=[False, False]
#             ).iloc[0]
#             used_names.add(bench_defense[name_col])

#     # 2-4) ユーティリティ：OPS と AVG のバランスが良い選手
#     bench_utility = None
#     util_pool = df[~df[name_col].isin(used_names)].copy()
#     if len(util_pool) > 0:
#         if "OPS" in util_pool.columns and "AVG" in util_pool.columns:
#             util_pool["UtilityScore"] = util_pool["OPS"] * 0.7 + util_pool["AVG"] * 0.3
#         else:
#             util_pool["UtilityScore"] = util_pool["Score"]
#         bench_utility = util_pool.sort_values(
#             "UtilityScore", ascending=False
#         ).iloc[0]

#     # -----------------------------
#     # 結果をまとめて返す
#     # -----------------------------
#     bench_dict = {
#         "pinch_hitter": bench_pinch,
#         "runner": bench_runner,
#         "defense": bench_defense,
#         "utility": bench_utility,
#     }

#     result = {
#         "starters": starters,
#         "bench": bench_dict,
#     }

#     return result
