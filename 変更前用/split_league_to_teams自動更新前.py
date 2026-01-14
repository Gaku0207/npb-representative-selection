# # split_league_to_teams.py
# # 使い方:
# #   python split_league_to_teams.py <year> <batters|pitchers>
# #
# # 例:
# #   python split_league_to_teams.py 2022 batters
# #   python split_league_to_teams.py 2022 pitchers

# import os
# import sys
# import pandas as pd
# from config import DATA_DIR, TEAM_LIST


# def split_league_to_teams(year: int, kind: str) -> None:
#     """
#     league_{kind}_{year}.csv を TEAM 列で分割して
#     data/teams/<team>/<team>_<year>_<kind>.csv を出力する
#     """

#     # league CSV の場所
#     league_dir = os.path.join(DATA_DIR, "league", str(year))
#     league_path = os.path.join(league_dir, f"league_{kind}_{year}.csv")

#     if not os.path.exists(league_path):
#         print(f"[ERROR] leagueファイルが存在しません: {league_path}")
#         return

#     print(f"[INFO] league CSV 読み込み: {league_path}")
#     df = pd.read_csv(league_path)

#     if "TEAM" not in df.columns and "Team" in df.columns:
#         # 列名が Team になっている場合は TEAM に統一
#         df = df.rename(columns={"Team": "TEAM"})

#     if "TEAM" not in df.columns:
#         print("[ERROR] TEAM列が存在しません。分割できません。")
#         return

#     # 出力ベースディレクトリ
#     base_out_dir = os.path.join(DATA_DIR, "teams")

#     # 実際に存在するチーム一覧（TEAM列から取得）
#     teams_in_df = sorted(df["TEAM"].dropna().unique())
#     print(f"[INFO] league内に存在するチーム: {teams_in_df}")

#     for team in TEAM_LIST:
#         # league内に存在しないチームはスキップ
#         if team not in teams_in_df:
#             print(f"[SKIP] この年度にはデータがないチーム: {team}")
#             continue

#         team_df = df[df["TEAM"] == team].copy()
#         if team_df.empty:
#             print(f"[SKIP] レコード0件のためスキップ: {team}")
#             continue

#         # 出力先フォルダ: data/teams/<team>/
#         team_dir = os.path.join(base_out_dir, team)
#         os.makedirs(team_dir, exist_ok=True)

#         out_path = os.path.join(team_dir, f"{team}_{year}_{kind}.csv")
#         team_df.to_csv(out_path, index=False, encoding="utf-8-sig")

#         print(f"[OK] 出力: {out_path}  (rows={len(team_df)})")


# if __name__ == "__main__":
#     if len(sys.argv) != 3:
#         print("使い方: python split_league_to_teams.py <year> <batters|pitchers>")
#         sys.exit(1)

#     year = int(sys.argv[1])
#     kind = sys.argv[2].lower()

#     if kind not in ("batters", "pitchers"):
#         print("[ERROR] kind には 'batters' または 'pitchers' を指定してください。")
#         sys.exit(1)

#     split_league_to_teams(year, kind)
