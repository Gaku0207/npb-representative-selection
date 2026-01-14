# # score_utils.py
# # NPB代表選出システム v1.1
# # 打者・投手の Score を計算するユーティリティ

# import numpy as np
# import pandas as pd

# from config import (
#     # 打者スコア設定
#     B_OPS_W,
#     B_AVG_W,
#     B_HR_W,
#     B_RBI_W,
#     B_H_W,
#     B_PA_W,
#     B_PA_ADJ_K,
#     # 投手スコア設定
#     P_IP_W,
#     P_ERA_COEF,
#     P_ERA_BASE,
#     P_WHIP_COEF,
#     P_WHIP_BASE,
#     P_SO_W,
#     P_BB_W,
#     P_H_W,
#     P_IP_ADJ_K,
# )


# def calculate_batter_score(df: pd.DataFrame) -> pd.DataFrame:
#     """
#     打者スコアを計算して DataFrame を返す。

#     SCORE =
#         OPS * B_OPS_W
#       + AVG * B_AVG_W
#       + HR  * B_HR_W
#       + RBI * B_RBI_W
#       + H   * B_H_W
#       + PA  * B_PA_W

#     そのあと、
#     ・最小値を0にシフト
#     ・打席数による信頼度補正（1 - exp(-PA / B_PA_ADJ_K)）を掛ける
#     """

#     df = df.copy()

#     # 必要な列があっても、型が object の可能性があるので念のため数値化
#     num_cols = ["AVG", "OBP", "SLG", "OPS", "HR", "RBI", "H", "PA"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
#         else:
#             df[col] = 0.0

#     # OPS が無い / NaN のところは OBP + SLG で補完
#     if "OPS" not in df.columns:
#         df["OPS"] = df["OBP"] + df["SLG"]
#     else:
#         mask = df["OPS"].isna()
#         df.loc[mask, "OPS"] = (df.loc[mask, "OBP"] + df.loc[mask, "SLG"]).fillna(0.0)

#     # スコア本体
#     df["Score"] = (
#         df["OPS"] * B_OPS_W
#         + df["AVG"] * B_AVG_W
#         + df["HR"]  * B_HR_W
#         + df["RBI"] * B_RBI_W
#         + df["H"]   * B_H_W
#         + df["PA"]  * B_PA_W
#     )

#     # 最低値を0にシフト（全員のスコアを非負に）
#     if not df["Score"].empty:
#         df["Score"] = df["Score"] - df["Score"].min()

#     # 打席数による信頼度補正
#     # PA が小さい選手のスコアを控えめにする
#     df["Score"] = df["Score"] * (1.0 - np.exp(-df["PA"] / B_PA_ADJ_K))

#     return df


# def calculate_pitcher_score(df: pd.DataFrame) -> pd.DataFrame:
#     """
#     投手スコアを計算して DataFrame を返す。

#     PITCHER_SCORE =
#         P_IP_W      * IP
#       + P_ERA_COEF  * (P_ERA_BASE  - ERA)
#       + P_WHIP_COEF * (P_WHIP_BASE - WHIP)
#       + P_SO_W      * SO
#       + P_BB_W      * BB
#       + P_H_W       * H

#     そのあと、
#     ・最小値を0にシフト
#     ・投球回による信頼度補正（1 - exp(-IP / P_IP_ADJ_K)）を掛ける
#     """

#     df = df.copy()

#     # 必要な列の数値化
#     num_cols = ["IP", "ERA", "WHIP", "SO", "BB", "H"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
#         else:
#             df[col] = 0.0

#     # WHIP が無い or NaN の部分は (H + BB) / IP で補完
#     if "WHIP" not in df.columns:
#         df["WHIP"] = np.where(
#             df["IP"] > 0.0,
#             (df["H"] + df["BB"]) / df["IP"],
#             np.nan,
#         )
#     else:
#         mask = df["WHIP"].isna()
#         df.loc[mask, "WHIP"] = np.where(
#             df.loc[mask, "IP"] > 0.0,
#             (df.loc[mask, "H"] + df.loc[mask, "BB"]) / df.loc[mask, "IP"],
#             np.nan,
#         )

#     # スコア本体
#     df["Score"] = (
#         df["IP"] * P_IP_W
#         + P_ERA_COEF  * (P_ERA_BASE  - df["ERA"])
#         + P_WHIP_COEF * (P_WHIP_BASE - df["WHIP"])
#         + df["SO"] * P_SO_W
#         + df["BB"] * P_BB_W
#         + df["H"]  * P_H_W
#     )

#     # 最低値を0にシフト
#     if not df["Score"].empty:
#         df["Score"] = df["Score"] - df["Score"].min()

#     # 投球回による信頼度補正
#     df["Score"] = df["Score"] * (1.0 - np.exp(-df["IP"] / P_IP_ADJ_K))

#     return df
