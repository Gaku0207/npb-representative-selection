# # pitcher_selection.py

# def select_pitchers(league_df):
#     """投手：先発5・中継ぎ4・抑え1・ベンチ1"""

#     result = {
#         "SP": [],
#         "RP": [],
#         "CL": None,
#         "bench": None
#     }

#     df = league_df.copy()

#     # 役割判定
#     df["SP_ratio"] = df["GS"] / df["G"]
#     starters = df[df["SP_ratio"] >= 0.5].sort_values("Score", ascending=False)
#     relievers = df[df["SP_ratio"] < 0.5].sort_values("Score", ascending=False)
#     closers = df.sort_values("SV", ascending=False)

#     # 先発5
#     result["SP"] = starters.head(5)

#     # 抑えは SV上位
#     result["CL"] = closers.iloc[0]

#     # 中継ぎ4
#     relievers2 = relievers[~relievers["Player"].isin(result["SP"]["Player"])]
#     relievers2 = relievers2[relievers2["Player"] != result["CL"]["Player"]]
#     result["RP"] = relievers2.head(4)

#     # ベンチ枠（条件：G≥20, IP≥150, 勝率≥0.5）
#     bench_candidates = df[
#         (df["G"] >= 20)
#         & (df["IP"] >= 150)
#         & ((df["W"] / (df["W"] + df["L"] + 0.0001)) >= 0.5)
#     ]
#     result["bench"] = bench_candidates.sort_values("Score", ascending=False).iloc[0] if len(bench_candidates) > 0 else None

#     return result
