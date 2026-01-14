"""
league_loader_db.py

build_db_from_csv.py で作成した SQLite DB
  data/npb_stats.sqlite3
から NPB 成績を読み込むローダー。

・tables: batters, pitchers
・列名はすべて小文字（year, team, player, pitcher, ops, score など）
・このモジュール側で「元の CSV ローダーと同じ形」に整形して返す
  → batter_selection.py / pitcher_selection.py を変更しなくてよい方針
"""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path
from typing import List

import pandas as pd

logger = logging.getLogger(__name__)

# league_loader / build_db_from_csv と揃える
TEAMS = [
    "hawks", "lions", "fighters", "marines", "buffaloes", "eagles",
    "giants", "tigers", "dragons", "swallows", "baystars", "carp",
]

START_YEAR = 2010
END_YEAR = 2025  # DB に入れた範囲に合わせる


# ---- パス周り -------------------------------------------------------------


def _get_base_dir() -> Path:
    """プロジェクトルート(このファイルの親ディレクトリ)を返す。"""
    return Path(__file__).resolve().parent


def _get_data_dir() -> Path:
    return _get_base_dir() / "data"


def _get_db_path() -> Path:
    return _get_data_dir() / "npb_stats.sqlite3"


# ---- DB 接続ユーティリティ ------------------------------------------------


def _connect() -> sqlite3.Connection:
    """SQLite に接続して Connection を返す。毎回 with で使う想定。"""
    db_path = _get_db_path()
    if not db_path.exists():
        raise RuntimeError(f"DB ファイルが見つかりません: {db_path}")
    conn = sqlite3.connect(db_path)
    return conn


# ---- キャッシュ -----------------------------------------------------------

_batters_cache: dict[int, pd.DataFrame] = {}
_pitchers_cache: dict[int, pd.DataFrame] = {}
_available_years_cache: List[int] | None = None


def clear_cache() -> None:
    """アプリ側から呼べるキャッシュクリア関数。"""
    global _batters_cache, _pitchers_cache, _available_years_cache
    _batters_cache.clear()
    _pitchers_cache.clear()
    _available_years_cache = None
    logger.info("[DB] league_loader_db cache cleared.")


# ---- 列名整形（小文字 → 既存ローダー互換） ------------------------------


def _normalize_batter_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    DB から読み込んだ打者 DataFrame の列名を
    既存の league_loader と同じ形式に揃える。
    （Player, TEAM, OPS, OBP, Score など）
    """
    df = df.copy()

    # DB 側はすべて小文字前提
    cols = {c.lower(): c for c in df.columns}

    # id は内部キーなので削除
    if "id" in cols:
        df = df.drop(columns=["id"])

    rename_map = {}

    # 必須系
    if "player" in cols:
        rename_map[cols["player"]] = "Player"
    if "team" in cols:
        rename_map[cols["team"]] = "TEAM"
    if "year" in cols:
        rename_map[cols["year"]] = "Year"
    if "score" in cols:
        rename_map[cols["score"]] = "Score"

    # よく使う指標
    if "ops" in cols:
        rename_map[cols["ops"]] = "OPS"
    if "avg" in cols:
        rename_map[cols["avg"]] = "AVG"
    if "slg" in cols:
        rename_map[cols["slg"]] = "SLG"
    if "obp" in cols:
        # ★ ここで obp → OBP に統一
        rename_map[cols["obp"]] = "OBP"
    if "hr" in cols:
        rename_map[cols["hr"]] = "HR"
    if "rbi" in cols:
        rename_map[cols["rbi"]] = "RBI"
    if "pa" in cols:
        rename_map[cols["pa"]] = "PA"
    if "g" in cols:
        rename_map[cols["g"]] = "G"

    # 出塁率再計算に使うかもしれない列（あれば拾う）
    extra_keys = [
        ("h", "H"),
        ("bb", "BB"),
        ("hbp", "HBP"),
        ("sf", "SF"),
        ("ab", "AB"),
    ]
    for key, new_name in extra_keys:
        if key in cols:
            rename_map[cols[key]] = new_name

    df = df.rename(columns=rename_map)

    # TEAM 列が無ければ team から作る保険
    if "TEAM" not in df.columns and "team" in df.columns:
        df["TEAM"] = df["team"]

    return df



def _normalize_pitcher_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    DB から読み込んだ投手 DataFrame の列名を
    既存の league_loader と同じ形式に揃える。
    （Pitcher, TEAM, ERA, WHIP, Score など）
    """
    df = df.copy()

    cols = {c.lower(): c for c in df.columns}

    # id は内部キーなので削除
    if "id" in cols:
        df = df.drop(columns=["id"])

    rename_map = {}

    # 必須系
    if "pitcher" in cols:
        rename_map[cols["pitcher"]] = "Pitcher"
    if "team" in cols:
        rename_map[cols["team"]] = "TEAM"
    if "year" in cols:
        rename_map[cols["year"]] = "Year"
    if "score" in cols:
        rename_map[cols["score"]] = "Score"

    # よく使う指標
    if "era" in cols:
        rename_map[cols["era"]] = "ERA"
    if "whip" in cols:
        rename_map[cols["whip"]] = "WHIP"
    if "ip" in cols:
        rename_map[cols["ip"]] = "IP"
    if "g" in cols:
        rename_map[cols["g"]] = "G"
    if "w" in cols:
        rename_map[cols["w"]] = "W"
    if "l" in cols:
        rename_map[cols["l"]] = "L"
    if "sv" in cols:
        rename_map[cols["sv"]] = "SV"
    if "hld" in cols:
        rename_map[cols["hld"]] = "HLD"
    if "hp" in cols:
        rename_map[cols["hp"]] = "HP"
    if "so" in cols:
        rename_map[cols["so"]] = "SO"
    if "bb" in cols:
        rename_map[cols["bb"]] = "BB"
    if "hbp" in cols:
        rename_map[cols["hbp"]] = "HBP"
    if "r" in cols:
        rename_map[cols["r"]] = "R"
    if "er" in cols:
        rename_map[cols["er"]] = "ER"

    df = df.rename(columns=rename_map)

    # TEAM 列が無ければ team から作る保険
    if "TEAM" not in df.columns and "team" in df.columns:
        df["TEAM"] = df["team"]

    return df


# ---- AVAILABLE_YEARS ------------------------------------------------------


def get_available_years() -> List[int]:
    """
    DB 内に「12球団 × batters/pitchers の行が1件以上ある年度」だけを
    AVAILABLE_YEARS として返す。
    league_loader.get_available_years() と同じ意味になるようにする。
    """
    global _available_years_cache
    if _available_years_cache is not None:
        return _available_years_cache

    db_path = _get_db_path()
    logger.info(f"[DB] get_available_years: db_path={db_path}")

    with _connect() as conn:
        # 年度一覧をまとめて取得
        df_b = pd.read_sql("SELECT DISTINCT year, team FROM batters", conn)
        df_p = pd.read_sql("SELECT DISTINCT year, team FROM pitchers", conn)

    # 小文字前提
    df_b["team"] = df_b["team"].astype(str)
    df_p["team"] = df_p["team"].astype(str)

    years = sorted(set(df_b["year"].unique()) & set(df_p["year"].unique()))

    available_years: List[int] = []

    for year in years:
        teams_b = set(df_b.loc[df_b["year"] == year, "team"])
        teams_p = set(df_p.loc[df_p["year"] == year, "team"])

        ok = True
        for t in TEAMS:
            if t not in teams_b or t not in teams_p:
                ok = False
                break

        if ok:
            available_years.append(int(year))
        else:
            logger.debug(f"[DB] year={year} is incomplete (some team missing)")

    _available_years_cache = available_years
    logger.info(f"[DB] AVAILABLE_YEARS (DB) = {available_years}")
    return available_years


# ---- メイン読み込み関数 ---------------------------------------------------


def load_league_batters(year: int) -> pd.DataFrame:
    """
    指定年度の打者成績を DB から読み込み、1つの DataFrame にして返す。
    戻り値の列名は league_loader.load_league_batters と互換にする。
    """
    if year in _batters_cache:
        logger.info(f"[DB] load_league_batters: cache hit year={year}")
        return _batters_cache[year].copy()

    logger.info(f"[DB] load_league_batters: reading from DB year={year}")

    with _connect() as conn:
        df = pd.read_sql(
            "SELECT * FROM batters WHERE year = ?",
            conn,
            params=(year,),
        )

    if df.empty:
        logger.warning(f"[DB] load_league_batters: no data for year={year}")

    df = _normalize_batter_columns(df)

    # 必要に応じて補助的なクリーニング（欠損を 0 で埋めるなど）
    for col in ["OPS", "HR", "RBI"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    _batters_cache[year] = df
    return df.copy()


def load_league_pitchers(year: int) -> pd.DataFrame:
    """
    指定年度の投手成績を DB から読み込み、1つの DataFrame にして返す。
    戻り値の列名は league_loader.load_league_pitchers と互換にする。
    """
    if year in _pitchers_cache:
        logger.info(f"[DB] load_league_pitchers: cache hit year={year}")
        return _pitchers_cache[year].copy()

    logger.info(f"[DB] load_league_pitchers: reading from DB year={year}")

    with _connect() as conn:
        df = pd.read_sql(
            "SELECT * FROM pitchers WHERE year = ?",
            conn,
            params=(year,),
        )

    if df.empty:
        logger.warning(f"[DB] load_league_pitchers: no data for year={year}")

    df = _normalize_pitcher_columns(df)

    # 投球回など、必要に応じて型を整える
    if "IP" in df.columns:
        # 既に小数化済み想定だが念のため
        df["IP"] = pd.to_numeric(df["IP"], errors="coerce").fillna(0)

    _pitchers_cache[year] = df
    return df.copy()
