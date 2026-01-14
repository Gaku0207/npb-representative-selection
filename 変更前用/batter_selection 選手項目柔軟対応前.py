# import pandas as pd
# from score_utils import calculate_batter_score
# from config import (
#     BATTER_NUM_STARTERS,
#     BATTER_NUM_BENCH,
#     MIN_PA,
# )

# def select_batters(league_df: pd.DataFrame) -> dict:
#     """リーグ打者データから代表打者を選出（v1.1仕様）"""

#     df = calculate_batter_score(league_df.copy())

#     # ---------- 候補フィルタ ----------
#     df = df[df["PA"] >= MIN_PA].copy()

#     if df.empty:
#         return {"starters": pd.DataFrame(), "bench": pd.DataFrame(), "meta": {"warning": "No eligible batters"}}

#     # ---------- スタメン ----------
#     starters = df.sort_values("Score", ascending=False).head(BATTER_NUM_STARTERS)

#     # ---------- ベンチロジック ----------
#     remaining = df[~df["Player"].isin(starters["Player"])].copy()

#     bench = remaining.sort_values("Score", ascending=False).head(BATTER_NUM_BENCH)

#     # ---------- 結果返却 ----------
#     return {
#         "starters": starters,
#         "bench": bench,
#         "meta": {
#             "total_candidates": len(df),
#             "selected": len(starters) + len(bench)
#         }
#     }
