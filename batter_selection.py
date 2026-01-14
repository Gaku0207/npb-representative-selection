# batter_selection.py

from __future__ import annotations

import logging
import re

import numpy as np
import pandas as pd

from score_utils import calculate_batter_score_v2

logger = logging.getLogger(__name__)


def _is_japanese_name(player: str) -> bool:
    """
    漢字 or ひらがな を 1 文字以上含んでいるかどうかで
    「日本人っぽさ」を判定する簡易版フィルタ。

    ※外国人選手は英字のみのことが多い前提。
    """
    if not isinstance(player, str):
        return False
    pattern = r"[一-龠ぁ-ん]"
    return re.search(pattern, player) is not None


def select_batters(league_df: pd.DataFrame) -> dict:
    """
    野手：スタメン9人＋ベンチ4人を選ぶ（Score v2 版）

    前提:
        league_df:
            - Player, TEAM, OPS, AVG, HR, RBI, PA, Score などの列を含む
            - league_loader から渡されるリーグ全体 DataFrame
    戻り値:
        {
            "starters": DataFrame,
            "bench": DataFrame,
        }
    """

    df = league_df.copy()

    # 基本的な列型を揃える
    if "PA" in df.columns:
        df["PA"] = pd.to_numeric(df["PA"], errors="coerce").fillna(0)
    else:
        df["PA"] = 0

    # 1) 打席数フィルタ
    before_rows = len(df)
    df = df[df["PA"] >= 200]
    after_rows = len(df)
    logger.info(
        f"select_batters: filtered by PA >= 200 ({before_rows} -> {after_rows} rows)"
    )

    # 2) 外国人除外（漢字・ひらがなを含まない選手を除く）
    if "Player" in df.columns:
        mask_jp = df["Player"].astype(str).apply(_is_japanese_name)
        before_rows = len(df)
        df = df[mask_jp]
        after_rows = len(df)
        logger.info(
            f"select_batters: filtered non-Japanese names ({before_rows} -> {after_rows} rows)"
        )
    else:
        logger.warning("select_batters: 'Player' 列が無いため外国人判定をスキップします。")

    # 3) 同名重複の解消
    if "Player" in df.columns:
        before_rows = len(df)
        df = df.drop_duplicates(subset=["Player"])
        after_rows = len(df)
        logger.info(
            f"select_batters: drop_duplicates by Player ({before_rows} -> {after_rows} rows)"
        )

    # 4) Score v2 を計算
    df = calculate_batter_score_v2(df)
    logger.info("select_batters: Score v2 calculated.")

    # 5) Score の降順で並べ替え
    if "Score" in df.columns:
        df = df.sort_values(by="Score", ascending=False)
    else:
        logger.warning("select_batters: 'Score' 列が無いため並べ替えをスキップします。")

    # 6) スタメン9人＋ベンチ4人
    starters = df.head(9)
    bench = df.iloc[9:13]

    logger.info(
        f"select_batters: selected starters={len(starters)}, bench={len(bench)}"
    )

    return {
        "starters": starters,
        "bench": bench,
    }


# ============================================================
# ここから下は「デバッグ・検証用ユーティリティ」
# Webアプリの通常動作からは呼ばれないので、安全に追加可能
# ============================================================

def add_ops_and_rank(df: pd.DataFrame) -> pd.DataFrame:
    """
    DEBUG 用：SoftBank試作スコア式を汎用化したもの。

    ・入力 DataFrame はコピーしてから加工するので、元の df は書き換えない
    ・Score v2 とは別の「お試しスコア」を計算して並び替えたいときに使う
    ・Webアプリ本体（select_batters）はこの関数を呼んでいないので
      この関数を追加しても代表選出ロジックには影響しない
    """
    df = df.copy()

    # 数値に変換したい列
    num_cols = ["AVG", "OBP", "SLG", "HR", "RBI", "H", "PA"]
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # 足りない列は 0 で補完（KeyError 回避用）
    for col in num_cols:
        if col not in df.columns:
            df[col] = 0

    # OPS をちゃんと計算
    df["OPS"] = df.get("OBP", 0).fillna(0) + df.get("SLG", 0).fillna(0)

    # 独自スコア（あなたの試作版）
    raw_score = (
        df["OPS"].fillna(0) * 650.0      # 攻撃力ベース
        + df["SLG"].fillna(0) * 400.0    # 長打力
        + df["OBP"].fillna(0) * 500.0    # 出塁能力
        + df["AVG"].fillna(0) * 250.0    # ミート力
        + df["HR"].fillna(0) * 25.0      # 本塁打
        + df["RBI"].fillna(0) * 15.0     # 勝負強さ
        + df["H"].fillna(0) * 1.2        # 安定感
        + df["PA"].fillna(0) * 1.5       # レギュラー度
    )

    pa = df["PA"].fillna(0)
    df["Score"] = raw_score * (1.0 - np.exp(-pa / 300.0))

    df_sorted = df.sort_values("Score", ascending=False)
    return df_sorted


def show_top10(df_sorted: pd.DataFrame, title: str = "batters Score TOP10") -> None:
    """
    コンソール用：打者スコア TOP10 を表示（デバッグ専用）

    例:
        df_all = load_league_batters(2025)
        df_hawks = df_all[df_all["TEAM"] == "hawks"]
        df_ranked = add_ops_and_rank(df_hawks)
        show_top10(df_ranked, title="2025 hawks (custom Score)")
    """
    top10 = df_sorted.head(10)

    print(f"=== {title} ===")
    for rank, (_, row) in enumerate(top10.iterrows(), start=1):
        name = row.get("Player", "Unknown")
        avg = row.get("AVG", "")
        obp = row.get("OBP", "")
        slg = row.get("SLG", "")
        ops = row.get("OPS", "")
        hr = row.get("HR", "")
        rbi = row.get("RBI", "")

        score = row.get("Score", 0)
        if pd.isna(score):
            score = 0

        print(
            f"{rank:2d}位  {name}  "
            f"AVG:{avg}  OBP:{obp}  SLG:{slg}  OPS:{ops}  "
            f"HR:{hr}  RBI:{rbi}  Score:{score:.1f}"
        )


def debug_check_order(df: pd.DataFrame) -> None:
    """
    DEBUG 用：OPS順と Score順の TOP10 を並べて確認する。
    どの指標で並べ替えると好みの顔ぶれになるかを見るためのツール。
    """
    if "OPS" not in df.columns or "Score" not in df.columns:
        print("[WARN] debug_check_order: 'OPS' または 'Score' 列がありません。")
        return

    print("=== OPS順 TOP10 ===")
    df_ops = df.sort_values("OPS", ascending=False).head(10)
    for i, (_, row) in enumerate(df_ops.iterrows(), start=1):
        try:
            ops_val = float(row["OPS"])
        except Exception:
            ops_val = 0.0
        print(f"{i}位  {row.get('Player', 'Unknown')}: OPS={ops_val:.3f}")

    print()

    print("=== Score順 TOP10 ===")
    df_score = df.sort_values("Score", ascending=False).head(10)
    for i, (_, row) in enumerate(df_score.iterrows(), start=1):
        try:
            ops_val = float(row["OPS"])
        except Exception:
            ops_val = 0.0
        try:
            score_val = float(row["Score"])
        except Exception:
            score_val = 0.0
        print(
            f"{i}位  {row.get('Player', 'Unknown')}: "
            f"OPS={ops_val:.3f}  Score={score_val:.1f}"
        )
