# import os
# import pandas as pd
# import numpy as np

# from config import (
#     YEAR,
#     TEAM_LIST,
#     DATA_DIR,
#     DIR_PATH_BATTERS,
#     DIR_PATH_PITCHERS,
# )
# from score_utils import calculate_batter_score, calculate_pitcher_score


# def _read_csv_safe(path: str) -> pd.DataFrame | None:
#     """CSVが存在すれば読み込んでDataFrameを返す。存在しなければ None。"""
#     if not os.path.exists(path):
#         print(f"[INFO] CSV not found: {path}")
#         return None
#     try:
#         df = pd.read_csv(path)
#         print(f"[INFO] Loaded CSV: {path}  rows={len(df)}")
#         return df
#     except Exception as e:
#         print(f"[WARN] Failed to read CSV: {path}  reason={e}")
#         return None


# def load_league_batters() -> pd.DataFrame:
#     """
#     12球団ぶんの打者CSVを読み込み、1つのDataFrameに結合して返す。
#     パスの形式: data/batters/<team>_<YEAR>_batters.csv
#     """
#     dfs: list[pd.DataFrame] = []

#     for team in TEAM_LIST:
#         filename = f"{team}_{YEAR}_batters.csv"
#         path = os.path.join(DIR_PATH_BATTERS, filename)
#         df = _read_csv_safe(path)
#         if df is None:
#             continue

#         # 必須列が無ければ補う
#         df["TEAM"] = df.get("TEAM", team)
#         # 数値にしておきたい列
#         num_cols = ["AVG", "OBP", "SLG", "OPS", "HR", "RBI", "H", "PA", "SB", "BB", "SO"]
#         for col in num_cols:
#             if col in df.columns:
#                 df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
#             else:
#                 df[col] = 0.0

#         dfs.append(df)

#     if not dfs:
#         # 旧形式へのフォールバック（あれば）
#         legacy_path = os.path.join(DATA_DIR, f"league_batters_{YEAR}.csv")
#         print("[INFO] No team batters CSV loaded. Trying legacy file:", legacy_path)
#         legacy_df = _read_csv_safe(legacy_path)
#         if legacy_df is None:
#             # 本当に何も無い場合は空DataFrame
#             print("[WARN] No batter data found at all. Returning empty DataFrame.")
#             return pd.DataFrame()
#         df = legacy_df
#     else:
#         df = pd.concat(dfs, ignore_index=True)

#     # スコア計算（OPS再計算などは score_utils 側で実施）
#     df = calculate_batter_score(df)
#     return df


# def load_league_pitchers() -> pd.DataFrame:
#     """
#     12球団ぶんの投手CSVを読み込み、1つのDataFrameに結合して返す。
#     パスの形式: data/pitchers/<team>_<YEAR>_pitchers.csv
#     """
#     dfs: list[pd.DataFrame] = []

#     for team in TEAM_LIST:
#         filename = f"{team}_{YEAR}_pitchers.csv"
#         path = os.path.join(DIR_PATH_PITCHERS, filename)
#         df = _read_csv_safe(path)
#         if df is None:
#             continue

#         df["TEAM"] = df.get("TEAM", team)

#         num_cols = ["G", "GS", "IP", "ERA", "H", "BB", "SO", "SV", "WHIP", "HLD"]
#         for col in num_cols:
#             if col in df.columns:
#                 df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
#             else:
#                 df[col] = 0.0

#         # WHIP が無ければ計算
#         if "WHIP" in df.columns:
#             mask = df["IP"] > 0
#             df.loc[mask, "WHIP"] = (df.loc[mask, "H"] + df.loc[mask, "BB"]) / df.loc[mask, "IP"]
#         else:
#             df["WHIP"] = 0.0

#         dfs.append(df)

#     if not dfs:
#         legacy_path = os.path.join(DATA_DIR, f"league_pitchers_{YEAR}.csv")
#         print("[INFO] No team pitchers CSV loaded. Trying legacy file:", legacy_path)
#         legacy_df = _read_csv_safe(legacy_path)
#         if legacy_df is None:
#             print("[WARN] No pitcher data found at all. Returning empty DataFrame.")
#             return pd.DataFrame()
#         df = legacy_df
#     else:
#         df = pd.concat(dfs, ignore_index=True)

#     df = calculate_pitcher_score(df)
#     return df
