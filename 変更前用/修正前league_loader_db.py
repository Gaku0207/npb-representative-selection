# # league_loader_db.py
# # SQLite (data/npb_stats.sqlite3) から NPB 打者・投手リーグデータを読む版

# import os
# import sqlite3
# import logging
# import pandas as pd
# from pathlib import Path

# from league_loader import TEAMS  # 既存のチーム一覧だけ流用

# BASE_DIR = Path(__file__).resolve().parent
# DB_PATH = BASE_DIR / "data" / "npb_stats.sqlite3"

# logger = logging.getLogger(__name__)


# def _connect():
#     if not DB_PATH.exists():
#         raise RuntimeError(f"DB not found: {DB_PATH}")
#     return sqlite3.connect(DB_PATH)


# def get_available_years() -> list[int]:
#     """
#     DB の batters / pitchers テーブルを見て、
#     両方に「12球団ぶんのデータ」が存在する年度だけ返す。
#     """
#     conn = _connect()

#     # 年度ごとのチーム数を集計
#     bat = pd.read_sql_query(
#         "SELECT Year, TEAM, COUNT(*) as cnt FROM batters GROUP BY Year, TEAM",
#         conn,
#     )
#     pit = pd.read_sql_query(
#         "SELECT Year, TEAM, COUNT(*) as cnt FROM pitchers GROUP BY Year, TEAM",
#         conn,
#     )
#     conn.close()

#     # それぞれ「その年に存在するチームセット」
#     bat_year_teams = bat.groupby("Year")["TEAM"].nunique()
#     pit_year_teams = pit.groupby("Year")["TEAM"].nunique()

#     years = []
#     for year in sorted(set(bat_year_teams.index) | set(pit_year_teams.index)):
#         if bat_year_teams.get(year, 0) == len(TEAMS) and pit_year_teams.get(year, 0) == len(TEAMS):
#             years.append(int(year))

#     logger.info(f"[DB] AVAILABLE_YEARS = {years}")
#     return years


# def load_league_batters(year: int) -> pd.DataFrame:
#     """
#     指定年度の打者データを DB からまとめて取得。
#     """
#     conn = _connect()
#     df = pd.read_sql_query(
#         "SELECT * FROM batters WHERE Year = ?",
#         conn,
#         params=(year,),
#     )
#     conn.close()

#     logger.info(f"[DB] Loaded batters for Year={year}: rows={len(df)}")

#     # 既存の CSV 版と同じ前提に合わせておく（欠損埋めなど）
#     if "OPS" in df.columns:
#         df["OPS"] = pd.to_numeric(df["OPS"], errors="coerce").fillna(0)
#     if "HR" in df.columns:
#         df["HR"] = pd.to_numeric(df["HR"], errors="coerce").fillna(0)
#     if "RBI" in df.columns:
#         df["RBI"] = pd.to_numeric(df["RBI"], errors="coerce").fillna(0)

#     # Score が無い / 0 なら再計算してもよいが、ここでは CSV どおりを基本にする
#     if "Score" not in df.columns:
#         df["Score"] = 0.0

#     return df


# def load_league_pitchers(year: int) -> pd.DataFrame:
#     """
#     指定年度の投手データを DB からまとめて取得。
#     """
#     conn = _connect()
#     df = pd.read_sql_query(
#         "SELECT * FROM pitchers WHERE Year = ?",
#         conn,
#         params=(year,),
#     )
#     conn.close()

#     logger.info(f"[DB] Loaded pitchers for Year={year}: rows={len(df)}")

#     if "Score" not in df.columns:
#         df["Score"] = 0.0

#     return df
