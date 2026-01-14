# import os
# import pandas as pd
# from score_utils import calculate_batter_score, calculate_pitcher_score
# from config import DATA_DIR, TEAM_LIST

# YEARS = [2021, 2022, 2023, 2024, 2025]
# KINDS = ["batters", "pitchers"]

# # 統一列名（最低限）
# COLUMN_MAP = {
#     "Team": "TEAM",
#     "team": "TEAM",
#     "Player": "Player",
#     "Pitcher": "Player",
# }

# def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
#     """列名を統一し、最低限 Player / TEAM 列が存在するようにする"""
#     df = df.rename(columns={k: v for k, v in COLUMN_MAP.items() if k in df.columns})

#     # PlayerがPitcher名の残骸などで存在しない場合救済
#     if "Player" not in df.columns:
#         cand = [c for c in df.columns if "選手" in c or "pitcher" in c.lower() or "名前" in c]
#         if cand:
#             df = df.rename(columns={cand[0]: "Player"})
#             print(f"[WARN] Player 列名を自動補完: {cand[0]} → Player")

#     # TEAM欠損の補完（推測不可→未知扱い）
#     if "TEAM" not in df.columns:
#         df["TEAM"] = "UNKNOWN"

#     return df


# def normalize_numbers(df: pd.DataFrame) -> pd.DataFrame:
#     """すべて数値列に変換（PlayerとTEAMは例外）"""
#     for col in df.columns:
#         if col not in ("Player", "TEAM"):
#             df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
#     return df


# def recalc_score(df: pd.DataFrame, kind: str) -> pd.DataFrame:
#     """スコア再生成（score_utils使用）"""
#     if kind == "batters":
#         return calculate_batter_score(df)
#     else:
#         return calculate_pitcher_score(df)


# def process_file(path: str, kind: str):
#     print(f"\n--- Processing: {path}")

#     try:
#         df = pd.read_csv(path)
#     except Exception as e:
#         print(f"[ERROR] 読み込み失敗: {e}")
#         return

#     df = normalize_columns(df)
#     df = normalize_numbers(df)
#     df = recalc_score(df, kind)

#     # 書き込み部分だけ例外処理を分離
#     try:
#         df.to_csv(path, index=False, encoding="utf-8-sig")
#         print(f"[OK] 更新完了 → {path}")
#     except PermissionError:
#         print(f"[SKIP] ファイルが開かれているため書き込みできません → {path}")




# def migrate_all():
#     print("=== migrate_data.py START ===")

#     for year in YEARS:
#         print(f"\n===== YEAR {year} =====")

#         # league
#         for kind in KINDS:
#             league_path = os.path.join(DATA_DIR, "league", str(year), f"league_{kind}_{year}.csv")
#             if os.path.exists(league_path):
#                 process_file(league_path, kind)

#         # team files
#         for team in TEAM_LIST:
#             for kind in KINDS:
#                 team_path = os.path.join(DATA_DIR, "teams", team, f"{team}_{year}_{kind}.csv")
#                 if os.path.exists(team_path):
#                     process_file(team_path, kind)

#     print("\n=== migrate_data.py FINISHED ===")


# if __name__ == "__main__":
#     migrate_all()
