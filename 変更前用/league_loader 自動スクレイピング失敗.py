# import os
# import pandas as pd
# # 球団別CSVが置いてあるルート
# from config import DATA_DIR

# # このファイル(league_loader.py)が置いてあるフォルダ
# BASE_DIR = os.path.dirname(__file__)

# # 球団別CSVが置いてあるルート
# # 例: data/teams/hawks/hawks_2022_batters.csv
# TEAMS_BASE_DIR = os.path.join(BASE_DIR, "data", "teams")

# # 対応する12球団（フォルダ名・ファイル名で使う英字名）
# TEAMS = [
#     "hawks",
#     "lions",
#     "fighters",
#     "marines",
#     "buffaloes",
#     "eagles",
#     "giants",
#     "tigers",
#     "dragons",
#     "swallows",
#     "baystars",
#     "carp",
# ]


# def _build_team_csv_path(team: str, year: int, kind: str) -> str:
#     """
#     チーム別CSVのパスを作るヘルパー関数

#     kind: "batters" または "pitchers"
#     例: data/teams/hawks/hawks_2022_batters.csv
#     """
#     filename = f"{team}_{year}_{kind}.csv"
#     return os.path.join(TEAMS_BASE_DIR, team, filename)


# def get_available_years():
#     """
#     利用可能な年度一覧を自動検出する。

#     ルール:
#       すべての球団について、
#       バッター・ピッチャー両方のCSVが揃っている年だけを有効とみなす。
#     """
#     years = []

#     # だいたいありそうな範囲をざっくり走査（必要に応じて調整可）
#     for year in range(2020, 2031):
#         all_exists = True
#         for team in TEAMS:
#             bat_path = _build_team_csv_path(team, year, "batters")
#             pit_path = _build_team_csv_path(team, year, "pitchers")
#             if not (os.path.exists(bat_path) and os.path.exists(pit_path)):
#                 all_exists = False
#                 break

#         if all_exists:
#             years.append(year)

#     print(f"[INFO] AVAILABLE_YEARS = {years}")
#     return years


# def load_league_batters(team_id: str,year: int) -> pd.DataFrame:
#     """
#     指定年の「リーグ全体の打者データ」を作って返す。

#     内部では 12球団分の CSV を読み込み、縦に結合して1つのDataFrameにする。
#     """
#     dfs = []

#     for team in TEAMS:
#         csv_path = _build_team_csv_path(team, year, "batters")
#         if not os.path.exists(csv_path):
#             raise FileNotFoundError(f"Batters CSV not found: {csv_path}")

#         df = pd.read_csv(csv_path)

#         # チーム名列がなければ補完（Team 列に英字チーム名を入れる）
#         if "Team" not in df.columns and "チーム" in df.columns:
#             df = df.rename(columns={"チーム": "Team"})
#         elif "Team" not in df.columns:
#             df["Team"] = team

#         print(f"[INFO] Loaded CSV: {csv_path}  rows={len(df)}")
#         dfs.append(df)

#     if not dfs:
#         # 念のための保険（通常ここには来ない想定）
#         print(f"[WARN] No batter CSV loaded for year {year}")
#         return pd.DataFrame()

#     league_df = pd.concat(dfs, ignore_index=True)
#     league_df["OPS"] = league_df["OPS"].fillna(0)
#     league_df["HR"] = league_df["HR"].fillna(0)
#     league_df["RBI"] = league_df["RBI"].fillna(0)

#     # 好きな式にしてOK（とりあえず例）
#     league_df["Score"] = (
#         league_df["OPS"] * 1000
#         + league_df["HR"] * 3
#         + league_df["RBI"] * 0.1
#     )
#     print(f"[INFO] Loaded Batters Total Rows = {len(league_df)}")
#     return league_df


# def _ensure_pitcher_score(df: pd.DataFrame) -> pd.DataFrame:
#     """
#     投手データに Score 列が無い場合の簡易フォロー。

#     本来の詳細なスコア計算ロジックが別モジュールにある場合は
#     そちらを呼び出す形に差し替えてOK。

#     ここでは「Score 列が存在しなければ 0 を入れる」だけの簡易版。
#     """
#     if "Score" not in df.columns:
#         df["Score"] = 0
#         print("[INFO] pitcher Score auto-calculation applied (dummy = 0)")
#     return df


# def load_league_pitchers(year: int) -> pd.DataFrame:
#     """
#     指定年の「リーグ全体の投手データ」を作って返す。

#     内部では 12球団分の CSV を読み込み、縦に結合して1つのDataFrameにする。
#     """
#     dfs = []

#     for team in TEAMS:
#         csv_path = _build_team_csv_path(team, year, "pitchers")
#         if not os.path.exists(csv_path):
#             raise FileNotFoundError(f"Pitchers CSV not found: {csv_path}")

#         df = pd.read_csv(csv_path)

#         # チーム名列がなければ補完
#         if "Team" not in df.columns and "チーム" in df.columns:
#             df = df.rename(columns={"チーム": "Team"})
#         elif "Team" not in df.columns:
#             df["Team"] = team

#         # Score 列の保証（無ければダミーで0を入れる）
#         df = _ensure_pitcher_score(df)

#         print(f"[INFO] Loaded pitcher CSV: {csv_path}  rows={len(df)}")
#         dfs.append(df)

#     if not dfs:
#         print(f"[WARN] No pitcher CSV loaded for year {year}")
#         return pd.DataFrame()

#     league_df = pd.concat(dfs, ignore_index=True)
#     print(f"[INFO] Loaded Pitchers Total Rows = {len(league_df)}")
#     return league_df
