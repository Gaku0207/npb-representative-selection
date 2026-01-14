# league_loader.py

import os
import pandas as pd

from config import DATA_DIR
import logging

# ロガー設定（app.pyのロガーと同じ形式）
logger = logging.getLogger(__name__)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("[%(levelname)s] %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)

# data/teams 配下（例: data/teams/hawks/hawks_2023_batters.csv）
TEAMS_BASE_DIR = os.path.join(DATA_DIR, "teams")

# 対応する12球団（フォルダ名・ファイル名で使う英字名）
TEAMS = [
    "hawks",
    "lions",
    "fighters",
    "marines",
    "buffaloes",
    "eagles",
    "giants",
    "tigers",
    "dragons",
    "swallows",
    "baystars",
    "carp",
]


def _build_team_csv_path(team: str, year: int, kind: str) -> str:
    """
    チーム別CSVのパスを作るヘルパー関数

    kind: "batters" または "pitchers"
    例: data/teams/hawks/hawks_2022_batters.csv
    """
    filename = f"{team}_{year}_{kind}.csv"
    return os.path.join(TEAMS_BASE_DIR, team, filename)


import os

# 年度ごとのリーグ全体DataFrameをキャッシュする
_BATTER_CACHE: dict[int, pd.DataFrame] = {}
_PITCHER_CACHE: dict[int, pd.DataFrame] = {}

def clear_cache() -> None:
    """
    league_loader 内部で保持している年度別キャッシュを全てクリアする。
    app.py から呼び出して再読み込みを強制するための関数。
    """
    global _BATTER_CACHE, _PITCHER_CACHE
    _BATTER_CACHE.clear()
    _PITCHER_CACHE.clear()
    logger.info("[CACHE] cleared all league_loader caches")


def get_available_years() -> list[int]:
    years: list[int] = []

    # 2010〜2025 をチェック（必要なら 2026 以降に広げてもOK）
    for year in range(2010, 2026):
        all_ok = True

        for team in TEAMS:
            bat_path = _build_team_csv_path(team, year, "batters")
            pit_path = _build_team_csv_path(team, year, "pitchers")

            bat_exists = os.path.exists(bat_path)
            pit_exists = os.path.exists(pit_path)

            if not (bat_exists and pit_exists):
                # どの年・どの球団のファイルが足りないかをログに出す
                print(
                    f"[DEBUG] year={year} team={team} "
                    f"bat_exists={bat_exists} pit_exists={pit_exists}"
                )
                all_ok = False
                break  # この年は NG なので次の年へ

        if all_ok:
            years.append(year)

    print(f"[INFO] AVAILABLE_YEARS = {years}")
    return years



def load_league_batters(year: int) -> pd.DataFrame:
    """
    指定年の「リーグ全体の打者データ」を作って返す。

    内部では 12球団分の CSV を読み込み、縦に結合して1つのDataFrameにする。
    app.py からは load_league_batters(year) で呼ばれる想定。
    """

     # 1) キャッシュヒットチェック
    if year in _BATTER_CACHE:
        logger.info(f"[CACHE] load_league_batters: use cached data for year={year}")
        # 呼び出し側で列を追加・変更されてもキャッシュを壊さないように copy を返す
        return _BATTER_CACHE[year].copy()

    logger.info(f"[LOAD] load_league_batters: reading CSVs for year={year}")
    dfs = []

    for team in TEAMS:
        csv_path = _build_team_csv_path(team, year, "batters")
        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"Batters CSV not found: {csv_path}")

        df = pd.read_csv(csv_path)

        # チーム名列の正規化
        # 1. TEAM があればそのまま
        # 2. Team があれば TEAM にリネーム
        # 3. 「チーム」があれば TEAM にリネーム
        # 4. どれも無ければ TEAM 列を新規作成して英字IDを入れる
        if "TEAM" not in df.columns:
            if "Team" in df.columns:
                df = df.rename(columns={"Team": "TEAM"})
            elif "チーム" in df.columns:
                df = df.rename(columns={"チーム": "TEAM"})
            else:
                df["TEAM"] = team

        print(f"[INFO] Loaded batter CSV: {csv_path}  rows={len(df)}")
        dfs.append(df)

    if not dfs:
        print(f"[WARN] No batter CSV loaded for year {year}")
        return pd.DataFrame()

    league_df = pd.concat(dfs, ignore_index=True)

    # 欠損があっても落ちないように 0 で埋める
    for col in ["OPS", "HR", "RBI"]:
        if col in league_df.columns:
            league_df[col] = pd.to_numeric(league_df[col], errors="coerce").fillna(0)
        else:
            # 無ければ列ごと作って 0
            league_df[col] = 0

    # 代表選出用の総合スコア（仮仕様）
    league_df["Score"] = (
        league_df["OPS"] * 1000
        + league_df["HR"] * 3
        + league_df["RBI"] * 0.1
    )
    dfs.append(df)

    league_df = pd.concat(dfs, ignore_index=True)

    logger.info(
        f"[LOAD] load_league_batters: year={year}, total_rows={len(league_df)}"
    )

    # 2) キャッシュに保存
    _BATTER_CACHE[year] = league_df.copy()


    print(f"[INFO] Loaded Batters Total Rows = {len(league_df)}")
    return league_df


def _ensure_pitcher_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    投手データに Score 列が無い場合の簡易フォロー。
    """
    if "Score" not in df.columns:
        df["Score"] = 0
        print("[INFO] pitcher Score auto-calculation applied (dummy = 0)")
    return df


def load_league_pitchers(year: int) -> pd.DataFrame:
    """
    指定年の「リーグ全体の投手データ」を作って返す。

    内部では 12球団分の CSV を読み込み、縦に結合して1つのDataFrameにする。
    app.py からは load_league_pitchers(year) で呼ばれる想定。
    """

    """
    指定年度の12球団投手CSVを読み込んで縦結合したリーグDataFrameを返す。
    1度読み込んだ年度はメモリにキャッシュして、次回以降は再読み込みしない。
    """

    # 1) キャッシュヒットチェック
    if year in _PITCHER_CACHE:
        logger.info(f"[CACHE] load_league_pitchers: use cached data for year={year}")
        return _PITCHER_CACHE[year].copy()

    logger.info(f"[LOAD] load_league_pitchers: reading CSVs for year={year}")
    
    dfs = []

    for team in TEAMS:
        csv_path = _build_team_csv_path(team, year, "pitchers")
        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"Pitchers CSV not found: {csv_path}")

        df = pd.read_csv(csv_path)

        # チーム名列の正規化（打者と同じルール）
        if "TEAM" not in df.columns:
            if "Team" in df.columns:
                df = df.rename(columns={"Team": "TEAM"})
            elif "チーム" in df.columns:
                df = df.rename(columns={"チーム": "TEAM"})
            else:
                df["TEAM"] = team

        df = _ensure_pitcher_score(df)

        print(f"[INFO] Loaded pitcher CSV: {csv_path}  rows={len(df)}")
        dfs.append(df)

    if not dfs:
        print(f"[WARN] No pitcher CSV loaded for year {year}")
        return pd.DataFrame()

    league_df = pd.concat(dfs, ignore_index=True)
    print(f"[INFO] Loaded Pitchers Total Rows = {len(league_df)}")
    return league_df
