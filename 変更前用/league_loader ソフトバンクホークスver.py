# import pandas as pd
# import numpy as np
# from config import BATTERS_CSV_PATH, PITCHERS_CSV_PATH
# from score_utils import calculate_batter_score, calculate_pitcher_score

# def load_league_batters() -> pd.DataFrame:
#     df = pd.read_csv(BATTERS_CSV_PATH)
#     if "Unnamed: 0" in df.columns:
#         df = df.drop(columns=["Unnamed: 0"])

#     # 数値化したい列
#     num_cols = ["AVG","OBP","SLG","HR","RBI","H","PA","SB","CS"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
#         else:
#             df[col] = 0

#     # OPSが無ければ算出
#     if "OPS" not in df.columns and {"OBP","SLG"}.issubset(df.columns):
#         df["OPS"] = df["OBP"] + df["SLG"]

#     # スコア計算（score_utilsに委譲）
#     df = calculate_batter_score(df)
#     return df

# def load_league_pitchers() -> pd.DataFrame:
#     df = pd.read_csv(PITCHERS_CSV_PATH)
#     if "Unnamed: 0" in df.columns:
#         df = df.drop(columns=["Unnamed: 0"])

#     # 数値化したい列
#     num_cols = ["ERA","IP","SO","H","BB","G","W","L","SV","GS"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
#         else:
#             df[col] = 0

#     # WHIPが無ければ算出
#     if {"H","BB","IP"}.issubset(df.columns):
#         df["WHIP"] = np.where(df["IP"]>0,(df["H"]+df["BB"])/df["IP"],np.nan)

#     # スコア計算（score_utilsに委譲）
#     df = calculate_pitcher_score(df)
#     return df
