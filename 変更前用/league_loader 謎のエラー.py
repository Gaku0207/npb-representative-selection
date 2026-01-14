# import os
# from pathlib import Path
# from typing import List

# import pandas as pd

# # プロジェクトのベースディレクトリ（このファイルと同じ階層）
# BASE_DIR = Path(__file__).resolve().parent
# DATA_DIR = BASE_DIR / "data"


# def get_available_years() -> List[int]:
#     """
#     data フォルダ内の
#       league_batters_YYYY.csv
#       league_pitchers_YYYY.csv
#     を両方とも持っている年度だけを抽出して、昇順で返す。

#     例: [2021, 2022, 2023, 2024, 2025]
#     """
#     bat_years = set()
#     pit_years = set()

#     if not DATA_DIR.exists():
#         return []

#     for name in os.listdir(DATA_DIR):
#         # 打者
#         if name.startswith("league_batters_") and name.endswith(".csv"):
#             year_str = name.replace("league_batters_", "").replace(".csv", "")
#             if year_str.isdigit():
#                 bat_years.add(int(year_str))
#         # 投手
#         if name.startswith("league_pitchers_") and name.endswith(".csv"):
#             year_str = name.replace("league_pitchers_", "").replace(".csv", "")
#             if year_str.isdigit():
#                 pit_years.add(int(year_str))

#     # 両方のCSVがそろっている年だけを返す
#     years = sorted(bat_years & pit_years)
#     return years


# def _load_csv(path: Path) -> pd.DataFrame:
#     """
#     CSV を読み込んで、不要なインデックス列(Unnamed: 0など)があれば落とす。
#     """
#     df = pd.read_csv(path)

#     # Unnamed: 0 など、index由来の列を削除
#     drop_cols = [c for c in df.columns if c.startswith("Unnamed")]
#     if drop_cols:
#         df = df.drop(columns=drop_cols)

#     return df


# def load_league_batters(year: int) -> pd.DataFrame:
#     """
#     指定年度のリーグ全体打者成績を CSV から読み込む。

#     想定カラム:
#       Player, Team, AVG, OBP, SLG, HR, RBI, H, PA, SB, CS, ...
#     """
#     csv_path = DATA_DIR / f"league_batters_{year}.csv"
#     if not csv_path.exists():
#         raise FileNotFoundError(f"Batters CSV not found: {csv_path}")

#     df = _load_csv(csv_path)

#     # 数値列を numeric 型に変換
#     num_cols = ["AVG", "OBP", "SLG", "HR", "RBI", "H", "PA", "SB", "CS"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce")

#     # OPS が無ければ OBP + SLG で作る
#     if "OPS" not in df.columns and {"OBP", "SLG"}.issubset(df.columns):
#         df["OPS"] = df["OBP"] + df["SLG"]

#     return df


# def load_league_pitchers(year: int) -> pd.DataFrame:
#     """
#     指定年度のリーグ全体投手成績を CSV から読み込む。

#     想定カラム:
#       Pitcher, Team, ERA, IP, SO, H, BB, G, W, L, SV, GS, ...
#     """
#     csv_path = DATA_DIR / f"league_pitchers_{year}.csv"
#     if not csv_path.exists():
#         raise FileNotFoundError(f"Pitchers CSV not found: {csv_path}")

#     df = _load_csv(csv_path)

#     num_cols = ["ERA", "IP", "SO", "H", "BB", "G", "W", "L", "SV", "GS"]
#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce")

#     # WHIP をまとめて計算（H, BB, IP が揃っている場合）
#     if {"H", "BB", "IP"}.issubset(df.columns):
#         # IP=0 のときゼロ除算を避ける
#         df["WHIP"] = (df["H"] + df["BB"]) / df["IP"].replace(0, pd.NA)

#     return df
