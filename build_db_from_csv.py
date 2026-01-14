"""
build_db_from_csv.py

data/teams 以下にある NPB 全12球団 × 2010〜2025 年の
batters/pitchers CSV を走査して、
SQLite DB (data/npb_stats.sqlite3) に
batters / pitchers テーブルとして格納するスクリプト。

想定ディレクトリ構成:
  プロジェクトルート/
    build_db_from_csv.py   ← このファイル
    league_loader.py
    league_loader_db.py
    data/
      teams/
        hawks/hawks_2010_batters.csv など
      npb_stats.sqlite3  ← ここに作成
"""

import sqlite3
from pathlib import Path
import pandas as pd


# 対象チーム（league_loader と合わせる）
TEAMS = [
    "hawks", "lions", "fighters", "marines", "buffaloes", "eagles",
    "giants", "tigers", "dragons", "swallows", "baystars", "carp",
]

START_YEAR = 2010
END_YEAR = 2025  # ここは必要に応じて変更


def get_base_dir() -> Path:
    """プロジェクトルート (このスクリプトの親ディレクトリ) を返す。"""
    return Path(__file__).resolve().parent


def get_data_dir() -> Path:
    """data ディレクトリのパスを返す。"""
    return get_base_dir() / "data"


def get_teams_base_dir() -> Path:
    """data/teams ディレクトリのパスを返す。"""
    return get_data_dir() / "teams"


def get_db_path() -> Path:
    """SQLite DB のパスを返す。"""
    return get_data_dir() / "npb_stats.sqlite3"


def build_team_csv_path(team: str, year: int, kind: str) -> Path:
    """
    チームと年と種別から CSV パスを作る。
    kind: "batters" or "pitchers"
    例:
      hawks_2010_batters.csv
      hawks_2010_pitchers.csv
    """
    teams_dir = get_teams_base_dir() / team
    filename = f"{team}_{year}_{kind}.csv"
    return teams_dir / filename


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    列名をすべて小文字に統一する。
    例: 'Player' → 'player', 'TEAM' → 'team'
    """
    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    return df


def ensure_common_columns_for_batters(df: pd.DataFrame, year: int, team: str) -> pd.DataFrame:
    """
    打者テーブルに必須な列 year, team, player, score を保証する。
    無い列は追加する。
    それ以外の列はそのまま残す（小文字化済み前提）。
    """
    df = df.copy()

    # year 列
    df["year"] = year

    # team 列（なければ補完）
    if "team" not in df.columns:
        df["team"] = team

    # player 列（念のため）
    if "player" not in df.columns and "選手" in df.columns:
        df["player"] = df["選手"]
    if "player" not in df.columns:
        # それでも無いなら空を入れておく
        df["player"] = ""

    # score 列
    if "score" not in df.columns:
        df["score"] = 0.0

    return df


def ensure_common_columns_for_pitchers(df: pd.DataFrame, year: int, team: str) -> pd.DataFrame:
    """
    投手テーブルに必須な列 year, team, pitcher, score を保証する。
    無い列は追加する。
    """
    df = df.copy()

    # year 列
    df["year"] = year

    # team 列（なければ補完）
    if "team" not in df.columns:
        df["team"] = team

    # pitcher 列（念のため）
    if "pitcher" not in df.columns and "投手" in df.columns:
        df["pitcher"] = df["投手"]
    if "pitcher" not in df.columns:
        df["pitcher"] = ""

    # score 列
    if "score" not in df.columns:
        df["score"] = 0.0

    return df


def init_db(conn: sqlite3.Connection) -> None:
    """
    DB 初期化。

    pandas.to_sql に最初の1回、テーブルを自動作成させたいので
    ここでは「既存テーブルを消すだけ」にする。

    ・既存 DB を作り直したい場合:
        - ファイルを削除 → このスクリプト実行
      もしくは
        - DROP TABLE だけ実行して、to_sql に CREATE TABLE を任せる。
    """
    cur = conn.cursor()
    # 既存テーブルがあれば削除（やり直し用）
    cur.execute("DROP TABLE IF EXISTS batters;")
    cur.execute("DROP TABLE IF EXISTS pitchers;")
    conn.commit()


def append_df_to_db(conn: sqlite3.Connection, df: pd.DataFrame, table_name: str) -> None:
    """
    pandas の to_sql で DataFrame を DB に追記する。

    最初の1回はテーブルが存在しないので自動で CREATE TABLE。
    2回目以降は if_exists='append' で行を追加していく。
    """
    df.to_sql(table_name, conn, if_exists="append", index=False)


def build_db() -> None:
    base_dir = get_base_dir()
    data_dir = get_data_dir()
    teams_dir = get_teams_base_dir()
    db_path = get_db_path()

    if not data_dir.exists():
        raise RuntimeError(f"data ディレクトリが見つかりません: {data_dir}")
    if not teams_dir.exists():
        raise RuntimeError(f"data/teams ディレクトリが見つかりません: {teams_dir}")

    print(f"[INFO] base_dir = {base_dir}")
    print(f"[INFO] data_dir = {data_dir}")
    print(f"[INFO] db_path  = {db_path}")

    # DB 接続
    conn = sqlite3.connect(db_path)
    try:
        init_db(conn)

        total_batters_rows = 0
        total_pitchers_rows = 0

        for year in range(START_YEAR, END_YEAR + 1):
            print(f"[INFO] ==== YEAR {year} ====")

            for team in TEAMS:
                # 打者
                bat_path = build_team_csv_path(team, year, "batters")
                if bat_path.exists():
                    try:
                        df_bat = pd.read_csv(bat_path)
                        df_bat = normalize_columns(df_bat)
                        df_bat = ensure_common_columns_for_batters(df_bat, year, team)

                        append_df_to_db(conn, df_bat, "batters")
                        total_batters_rows += len(df_bat)

                        print(
                            f"[INFO] batters  year={year} team={team} "
                            f"rows={len(df_bat)} from {bat_path.name}"
                        )
                    except Exception as e:
                        print(
                            f"[ERROR] failed to load batters CSV "
                            f"year={year} team={team} path={bat_path}: {e}"
                        )
                else:
                    print(
                        f"[WARN] batters CSV not found "
                        f"year={year} team={team} path={bat_path}"
                    )

                # 投手
                pit_path = build_team_csv_path(team, year, "pitchers")
                if pit_path.exists():
                    try:
                        df_pit = pd.read_csv(pit_path)
                        df_pit = normalize_columns(df_pit)
                        df_pit = ensure_common_columns_for_pitchers(df_pit, year, team)

                        append_df_to_db(conn, df_pit, "pitchers")
                        total_pitchers_rows += len(df_pit)

                        print(
                            f"[INFO] pitchers year={year} team={team} "
                            f"rows={len(df_pit)} from {pit_path.name}"
                        )
                    except Exception as e:
                        print(
                            f"[ERROR] failed to load pitchers CSV "
                            f"year={year} team={team} path={pit_path}: {e}"
                        )
                else:
                    print(
                        f"[WARN] pitchers CSV not found "
                        f"year={year} team={team} path={pit_path}"
                    )

        print("========================================")
        print(f"[INFO] FINISHED build_db_from_csv")
        print(f"[INFO] total batters rows   = {total_batters_rows}")
        print(f"[INFO] total pitchers rows  = {total_pitchers_rows}")
        print(f"[INFO] DB file = {db_path}")

    finally:
        conn.close()


if __name__ == "__main__":
    build_db()
