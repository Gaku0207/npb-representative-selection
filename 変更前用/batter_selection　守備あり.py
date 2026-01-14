# import pandas as pd

# def select_batters(league_df: pd.DataFrame) -> dict:
#     """
#     野手代表メンバーを選ぶ（シンプル版）
#     """

#     df = league_df.copy()

#     required_cols = ["Player", "TEAM", "AVG", "HR", "RBI", "OPS", "Score"]
#     for col in required_cols:
#         if col not in df.columns:
#             raise KeyError(
#                 f"select_batters: required column '{col}' not found. "
#                 f"columns={list(df.columns)}"
#             )

#     # Score > 0 の選手だけ採用
#     df = df[df["Score"] > 0].copy()

#     # 打席数（PA）がある場合は最低基準適用
#     if "PA" in df.columns:
#         df = df[df["PA"] >= 30].copy()

#     df = df.dropna(subset=["OPS", "Score"])

#     # OPS → Score の優先順位で並べ替え
#     df = df.sort_values(["OPS", "Score"], ascending=[False, False]).reset_index(drop=True)

#     starters_df = df.head(9)
#     bench_df = df.iloc[9:13]

#     return {
#         "starters": starters_df.to_dict(orient="records"),
#         "bench": bench_df.to_dict(orient="records"),
#     }
