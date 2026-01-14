# # build_league_from_team_csvs.py
# # 使い方:
# #   python build_league_from_team_csvs.py <year> <batters|pitchers>
# #
# # 例:
# #   python build_league_from_team_csvs.py 2025 batters
# #   python build_league_from_team_csvs.py 2025 pitchers
# #
# # 目的:
# #   data/teams/<team>/<team>_<year>_<kind>.csv
# #   または data/batters|pitchers/<team>_<year>_<kind>.csv
# #   を全チーム分読み込んで
# #   data/league/<year>/league_<kind>_<year>.csv を自動生成する。

# import os
# import sys
# from typing import List, Optional

# import pandas as pd

# from config import DATA_DIR, TEAM_LIST


# def _read_team_csv(team: str, year: int, kind: str) -> Optional[pd.DataFrame]:
#     """
#     1) data/teams/<team>/<team>_<year>_<kind>.csv
#     2) data/<kind>/<team>_<year>_<kind>.csv  （旧構造）
#     の順に探して読み込む。
#     """
#     filename = f"{team}_{year}_{kind}.csv"

#     # 1) 新構造: data/teams/<team>/<team>_<year>_<kind>.csv
#     team_dir = os.path.join(DATA_DIR, "teams", team)
#     path_new = os.path.join(team_dir, filename)
#     if os.path.exists(path_new):
#         try:
#             df = pd.read_csv(path_new)
#             print(f"[INFO] Loaded team CSV (new): {path_new} rows={len(df)}")
#             if "TEAM" not in df.columns:
#                 df["TEAM"] = team
#             return df
#         except Exception as e:
#             print(f"[WARN] Failed to read CSV (new): {path_new} ({e})")

#     # 2) 旧構造: data/batters|pitchers/<team>_<year>_<kind>.csv
#     old_dir_name = "batters" if kind == "batters" else "pitchers"
#     old_dir = os.path.join(DATA_DIR, old_dir_name)
#     path_old = os.path.join(old_dir, filename)
#     if os.path.exists(path_old):
#         try:
#             df = pd.read_csv(path_old)
#             print(f"[INFO] Loaded team CSV (old): {path_old} rows={len(df)}")
#             if "TEAM" not in df.columns:
#                 if "Team" in df.columns:
#                     df = df.rename(columns={"Team": "TEAM"})
#                 else:
#                     df["TEAM"] = team
#             return df
#         except Exception as e:
#             print(f"[WARN] Failed to read CSV (old): {path_old} ({e})")

#     print(f"[INFO] No CSV found for team={team}, year={year}, kind={kind}")
#     return None


# def build_league_from_teams(year: int, kind: str) -> None:
#     """
#     TEAM_LIST を一周して、存在するチームCSVを全部結合し、
#     data/league/<year>/league_<kind>_<year>.csv を作成する。
#     """
#     dfs: List[pd.DataFrame] = []

#     for team in TEAM_LIST:
#         df = _read_team_csv(team, year, kind)
#         if df is not None:
#             dfs.append(df)

#     if not dfs:
#         print(f"[ERROR] チーム別CSVが1件も見つかりませんでした: year={year}, kind={kind}")
#         return

#     league_df = pd.concat(dfs, ignore_index=True)

#     # 出力先ディレクトリ
#     out_dir = os.path.join(DATA_DIR, "league", str(year))
#     os.makedirs(out_dir, exist_ok=True)

#     out_path = os.path.join(out_dir, f"league_{kind}_{year}.csv")
#     league_df.to_csv(out_path, index=False, encoding="utf-8-sig")

#     print(f"[OK] league CSV を作成しました: {out_path} (rows={len(league_df)})")


# if __name__ == "__main__":
#     if len(sys.argv) != 3:
#         print("使い方: python build_league_from_team_csvs.py <year> <batters|pitchers>")
#         sys.exit(1)

#     year = int(sys.argv[1])
#     kind = sys.argv[2].lower()

#     if kind not in ("batters", "pitchers"):
#         print("[ERROR] kind には 'batters' または 'pitchers' を指定してください。")
#         sys.exit(1)

#     build_league_from_teams(year, kind)
