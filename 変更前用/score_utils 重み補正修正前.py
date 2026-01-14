# import numpy as np

# def calculate_batter_score(df):
#     """打者スコアを計算してDataFrameを返す"""
#     if "OPS" not in df.columns or df["OPS"].isnull().any():
#         df["OPS"] = df["OBP"] + df["SLG"]

#     df["Score"] = (
#         df["OPS"] * 500 +
#         df["AVG"] * 300 +
#         df["HR"] * 10 +
#         df["RBI"] * 5 +
#         df["H"] * 1 +
#         df["PA"] * 0.05
#     )

#     # 最低値を0に
#     df["Score"] -= df["Score"].min()

#     # 打席数による信頼度補正
#     df["Score"] *= (1 - np.exp(-df["PA"] / 300))

#     return df

# def calculate_pitcher_score(df):
#     """投手スコアを計算してDataFrameを返す"""
#     if "WHIP" not in df.columns or df["WHIP"].isnull().any():
#         df["WHIP"] = (df["H"] + df["BB"]) / df["IP"].replace(0, np.nan)

#     df["Score"] = (
#         df["IP"] * 4.0
#         - df["ERA"] * 45
#         - df["WHIP"] * 60
#         + df["SO"] * 1.3
#         - df["BB"] * 1.8
#         - df["H"] * 0.9
#     )

#     # 最低値を0に
#     df["Score"] -= df["Score"].min()

#     # 投球回による信頼度補正
#     df["Score"] *= (1 - np.exp(-df["IP"] / 100))

#     return df