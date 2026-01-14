# # league_loader.py
# # 12球団分のCSVを読み込み、リーグ全体DataFrameを返す

# import os
# from typing import List

# import numpy as np
# import pandas as pd

# from config import (
#     YEAR,
#     DATA_DIR,
#     BATTER_DIR,
#     PITCHER_DIR,
#     TEAM_LIST,
# )
# from score_utils import calculate_batter_score, calculate_pitcher_score


# # =====================================================
# # 内部ユーティリティ
# # =====================================================

# def _ensure_dir(path: str) -> None:
#     """ディレクトリが無ければ作成（将来の拡張用）"""
#     if not os.path.exists(path):
#         os.makedirs(path, exist_ok=True)


# def _legacy_batters_csv_path() -> str:
#     """旧構成（SoftBankだけ）のCSVパス（フォールバック用）"""
#     return os.path.join(DATA_DIR, f"league_batters_{YEAR}.csv")


# def _legacy_pitchers_csv_path() -> str:
#     """旧構成（SoftBankだけ）のCSVパス（フォールバック用）"""
#     return os.path.join(DATA_DIR, f"league_pitchers_{YEAR}.csv")


# def _batter_csv_path(team: str) -> str:
#     """
#     球団別打者CSVのパスを生成
#     例: data/batters/hawks_2025_batters.csv
#     """
#     filename = f"{team}_{YEAR}_batters.csv"
#     return os.path.join(BATTER_DIR, filename)


# def _pitcher_csv_path(team: str) -> str:
#     """
#     球団別投手CSVのパスを生成
#     例: data/pitchers/hawks_2025_pitchers.csv
#     """
#     filename = f"{team}_{YEAR}_pitchers.csv"
#     return os.path.join(PITCHER_DIR, filename)


# # =====================================================
# # 打者：球団別読み込み
# # =====================================================

# def load_team_batters(team: str) -> pd.DataFrame:
#     """
#     指定球団の打者CSVを読み込み、スコア計算まで行ったDataFrameを返す。
#     CSVが無ければ空DataFrameを返す。
#     """
#     path = _batter_csv_path(team)

#     if not os.path.exists(path):
#         # 球団CSVがまだ無い場合は空で返す
#         print(f"[INFO] Batter CSV not found for team='{team}': {path}")
#         return pd.DataFrame()

#     df = pd.read_csv(path)

#     # 不要なインデックス列がある場合は削除
#     if "Unnamed: 0" in df.columns:
#         df = df.drop(columns=["Unnamed: 0"])

#     # Team列が無ければ付与
#     if "Team" not in df.columns:
#         df["Team"] = team

#     # 数値にしたい列
#     num_cols = ["AVG", "OBP", "SLG", "HR", "RBI", "H", "PA", "SB", "CS"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
#         else:
#             df[col] = 0.0

#     # OPSが無ければ OBP + SLG で算出
#     if "OPS" not in df.columns:
#         if {"OBP", "SLG"}.issubset(df.columns):
#             df["OPS"] = df["OBP"] + df["SLG"]
#         else:
#             df["OPS"] = 0.0

#     # スコア計算
#     df = calculate_batter_score(df)

#     return df


# def _load_legacy_batters() -> pd.DataFrame:
#     """
#     旧構成（league_batters_YEAR.csv）からの読み込み。
#     SoftBankのみの時代のCSVを使うためのフォールバック。
#     """
#     path = _legacy_batters_csv_path()
#     if not os.path.exists(path):
#         return pd.DataFrame()

#     df = pd.read_csv(path)

#     if "Unnamed: 0" in df.columns:
#         df = df.drop(columns=["Unnamed: 0"])

#     if "Team" not in df.columns:
#         # 旧構成はSoftBankのみの想定
#         df["Team"] = "hawks"

#     num_cols = ["AVG", "OBP", "SLG", "HR", "RBI", "H", "PA", "SB", "CS"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
#         else:
#             df[col] = 0.0

#     if "OPS" not in df.columns:
#         if {"OBP", "SLG"}.issubset(df.columns):
#             df["OPS"] = df["OBP"] + df["SLG"]
#         else:
#             df["OPS"] = 0.0

#     df = calculate_batter_score(df)
#     return df


# # =====================================================
# # 投手：球団別読み込み
# # =====================================================

# def load_team_pitchers(team: str) -> pd.DataFrame:
#     """
#     指定球団の投手CSVを読み込み、スコア計算まで行ったDataFrameを返す。
#     CSVが無ければ空DataFrameを返す。
#     """
#     path = _pitcher_csv_path(team)

#     if not os.path.exists(path):
#         print(f"[INFO] Pitcher CSV not found for team='{team}': {path}")
#         return pd.DataFrame()

#     df = pd.read_csv(path)

#     if "Unnamed: 0" in df.columns:
#         df = df.drop(columns=["Unnamed: 0"])

#     if "Team" not in df.columns:
#         df["Team"] = team

#     # 数値列の変換
#     num_cols = ["ERA", "IP", "SO", "H", "BB", "G", "W", "L", "SV", "GS"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
#         else:
#             df[col] = 0.0

#     # WHIPが無ければ計算
#     if "WHIP" not in df.columns:
#         if {"H", "BB", "IP"}.issubset(df.columns):
#             df["WHIP"] = np.where(
#                 df["IP"] > 0,
#                 (df["H"] + df["BB"]) / df["IP"],
#                 np.nan
#             )
#         else:
#             df["WHIP"] = np.nan

#     df = calculate_pitcher_score(df)

#     return df


# def _load_legacy_pitchers() -> pd.DataFrame:
#     """
#     旧構成（league_pitchers_YEAR.csv）からの読み込み。
#     SoftBankのみの時代のCSVを使うためのフォールバック。
#     """
#     path = _legacy_pitchers_csv_path()
#     if not os.path.exists(path):
#         return pd.DataFrame()

#     df = pd.read_csv(path)

#     if "Unnamed: 0" in df.columns:
#         df = df.drop(columns=["Unnamed: 0"])

#     if "Team" not in df.columns:
#         df["Team"] = "hawks"

#     num_cols = ["ERA", "IP", "SO", "H", "BB", "G", "W", "L", "SV", "GS"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
#         else:
#             df[col] = 0.0

#     if "WHIP" not in df.columns:
#         if {"H", "BB", "IP"}.issubset(df.columns):
#             df["WHIP"] = np.where(
#                 df["IP"] > 0,
#                 (df["H"] + df["BB"]) / df["IP"],
#                 np.nan
#             )
#         else:
#             df["WHIP"] = np.nan

#     df = calculate_pitcher_score(df)
#     return df


# # =====================================================
# # リーグ全体読み込み（app.py から呼ばれる関数）
# # =====================================================

# def load_league_batters() -> pd.DataFrame:
#     """
#     全球団の打者CSVを読み込み、縦に結合したリーグ全体DataFrameを返す。
#     球団CSVが一つも無い場合は、旧構成の league_batters_YEAR.csv をフォールバックとして利用。
#     """
#     frames: List[pd.DataFrame] = []

#     for team in TEAM_LIST:
#         df_team = load_team_batters(team)
#         if not df_team.empty:
#             frames.append(df_team)

#     if frames:
#         league_df = pd.concat(frames, ignore_index=True)
#         return league_df

#     # 球団別CSVが一つも無い場合 → 旧構成から読み込み
#     legacy = _load_legacy_batters()
#     if not legacy.empty:
#         print("[INFO] Fallback to legacy league_batters CSV.")
#         return legacy

#     # それでも無ければ空DataFrame
#     print("[WARN] No batter data found for any team.")
#     return pd.DataFrame()


# def load_league_pitchers() -> pd.DataFrame:
#     """
#     全球団の投手CSVを読み込み、縦に結合したリーグ全体DataFrameを返す。
#     球団CSVが一つも無い場合は、旧構成の league_pitchers_YEAR.csv をフォールバックとして利用。
#     """
#     frames: List[pd.DataFrame] = []

#     for team in TEAM_LIST:
#         df_team = load_team_pitchers(team)
#         if not df_team.empty:
#             frames.append(df_team)

#     if frames:
#         league_df = pd.concat(frames, ignore_index=True)
#         return league_df

#     legacy = _load_legacy_pitchers()
#     if not legacy.empty:
#         print("[INFO] Fallback to legacy league_pitchers CSV.")
#         return legacy

#     print("[WARN] No pitcher data found for any team.")
#     return pd.DataFrame()
