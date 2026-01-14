# import pandas as pd

# # data フォルダに置く CSV のパス
# BATTERS_CSV_PATH = "data/league_batters_2025.csv"
# PITCHERS_CSV_PATH = "data/league_pitchers_2025.csv"

# def load_league_batters() -> pd.DataFrame:
#     """
#     リーグ全体の打者成績を CSV から読み込む
#     CSV 側で列名は少なくとも以下がある想定：
#       Player, Team, AVG, OBP, SLG, HR, RBI, H, PA, SB, CS
#     """

#     df = pd.read_csv(BATTERS_CSV_PATH)

#     # 数値列を numeric 型に変換
#     num_cols = ["AVG", "OBP", "SLG", "HR", "RBI", "H", "PA", "SB", "CS"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce")

#     # OPS を計算（列があれば OBP+SLG で作る）
#     if "OBP" in df.columns and "SLG" in df.columns:
#         df["OPS"] = df["OBP"] + df["SLG"]

#     return df


# def load_league_pitchers() -> pd.DataFrame:
#     """
#     リーグ全体の投手成績を CSV から読み込む
#     CSV 側の想定列：
#       Pitcher, Team, ERA, IP, SO, H, BB, G, W, L, SV, GS
#     """

#     df = pd.read_csv(PITCHERS_CSV_PATH)

#     num_cols = ["ERA", "IP", "SO", "H", "BB", "G", "W", "L", "SV", "GS"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce")

#     # WHIP はここでまとめて計算しておく（必要なら）
#     if {"H", "BB", "IP"}.issubset(df.columns):
#         df["WHIP"] = (df["H"] + df["BB"]) / df["IP"]

#     return df
