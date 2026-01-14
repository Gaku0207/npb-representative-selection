# import numpy as np
# from config import (
#     # 打者スコア設定
#     B_OPS_W, B_AVG_W, B_HR_W, B_RBI_W, B_H_W, B_PA_W, B_PA_ADJ_K,
#     # 投手スコア設定
#     P_IP_W, P_ERA_W, P_WHIP_W, P_SO_W, P_BB_W, P_H_W, P_IP_ADJ_K
# )

# def calculate_batter_score(df):
#     """打者スコアを計算してDataFrameを返す"""

#     # 1) OPS は毎回 OBP + SLG で再計算して上書きする
#     #    → CSVのOPSが空欄でも、古い値でも必ず最新にそろう
#     if ("OBP" in df.columns) and ("SLG" in df.columns):
#         df["OPS"] = df["OBP"] + df["SLG"]
#     else:
#         # OBP/SLGが無いケースはとりあえず 0 扱い
#         df["OPS"] = 0.0

#     # 2) スコア計算（config参照）
#     df["Score"] = (
#         df["OPS"] * B_OPS_W +
#         df["AVG"] * B_AVG_W +
#         df["HR"]  * B_HR_W +
#         df["RBI"] * B_RBI_W +
#         df["H"]   * B_H_W +
#         df["PA"]  * B_PA_W
#     )

#     # 3) 最低値を0にシフト
#     df["Score"] -= df["Score"].min()

#     # 4) 打席数による信頼度補正
#     df["Score"] *= (1 - np.exp(-df["PA"] / B_PA_ADJ_K))

#     return df


# def calculate_pitcher_score(df):
#     """投手スコアを計算してDataFrameを返す"""

#     # WHIPが未計算なら算出
#     if "WHIP" not in df.columns or df["WHIP"].isnull().any():
#         df["WHIP"] = (df["H"] + df["BB"]) / df["IP"].replace(0, np.nan)

#     # スコア計算（config参照）
#     df["Score"] = (
#         df["IP"]   * P_IP_W   +
#         df["ERA"]  * P_ERA_W  +
#         df["WHIP"] * P_WHIP_W +
#         df["SO"]   * P_SO_W   +
#         df["BB"]   * P_BB_W   +
#         df["H"]    * P_H_W
#     )

#     # 最低値を0にシフト
#     df["Score"] -= df["Score"].min()

#     # 投球回による信頼度補正
#     df["Score"] *= (1 - np.exp(-df["IP"] / P_IP_ADJ_K))

#     return df
