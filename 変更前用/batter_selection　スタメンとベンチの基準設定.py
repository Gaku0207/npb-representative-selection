# # batter_selection.py

# def select_batters(league_df):
#     """野手：スタメン9人＋ベンチ4人を選ぶ"""

#     result = {
#         "starters": {},
#         "bench": {}
#     }

#     # ★ スタメンはポジション列が必要 → 後回し
#     # 今はOPSトップ9をスタメンにする簡易版（ポジション対応は後日）
#     starters = league_df.head(9)
#     result["starters"] = starters

#     # ★ ベンチの4枠

#     # 1 代打候補（PA < 200 で OPS高い）
#     ph = league_df[league_df["PA"] < 200].sort_values("OPS", ascending=False)
#     pinch_hitter = ph.iloc[0] if len(ph) > 0 else None

#     # 2 代走候補（SB成功率）
#     if "SB" in league_df.columns:
#         run_df = league_df.copy()
#         run_df["SB_rate"] = run_df["SB"] / (run_df["SB"] + run_df["CS"] + 0.0001)
#         runner = run_df.sort_values("SB_rate", ascending=False).iloc[0]
#     else:
#         runner = None

#     # 3 守備要員（守備指標が無いので後回し → 仮でOPS下位ではない選手）
#     defense = league_df.sort_values("AVG", ascending=False).iloc[0]

#     # 4 ユーティリティ（後回し → 仮で OPS＋AVG バランス良い選手）
#     util = league_df.copy()
#     util["UtilityScore"] = util["OPS"] * 0.7 + util["AVG"] * 0.3
#     utility = util.sort_values("UtilityScore", ascending=False).iloc[0]

#     result["bench"] = {
#         "pinch_hitter": pinch_hitter,
#         "runner": runner,
#         "defense": defense,
#         "utility": utility
#     }

#     return result
