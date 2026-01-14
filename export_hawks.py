# export_stats.py
# SoftBank（hawks）用のCSVを書き出すスクリプト
# ・球団別CSV（batters/, pitchers/）
# ・互換用 league_*.csv も「書ければ」更新（失敗しても警告だけ）

import os
import pandas as pd

from config import YEAR, DATA_DIR, BATTER_DIR, PITCHER_DIR
from test_batter import fetch_softbank_batters, add_ops_and_rank
from test_pitcher import fetch_softbank_pitchers, add_score_and_rank


def ensure_dirs():
    """必要なディレクトリをすべて作成"""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(BATTER_DIR, exist_ok=True)
    os.makedirs(PITCHER_DIR, exist_ok=True)


def export_hawks():
    """
    SoftBank（hawks）1球団分のデータを
    ・球団別CSV
    ・league_*.csv （互換用：現時点ではhawksのみ）
    に書き出す
    """
    ensure_dirs()

    # ======================
    # 打者
    # ======================
    bat_df: pd.DataFrame = fetch_softbank_batters()
    bat_df = add_ops_and_rank(bat_df)  # OPS / Score などを付与してソート
    bat_df["Team"] = "hawks"

    # 球団別CSV
    hawks_batters_path = os.path.join(
        BATTER_DIR, f"hawks_{YEAR}_batters.csv"
    )
    bat_df.to_csv(hawks_batters_path, index=False, encoding="utf-8-sig")
    print(f"[OK] 打者CSVを書き出しました（球団別）: {hawks_batters_path}")

    # league_*.csv（互換用：現状hawksのみ）
    league_batters_path = os.path.join(
        DATA_DIR, f"league_batters_{YEAR}.csv"
    )
    try:
        bat_df.to_csv(league_batters_path, index=False, encoding="utf-8-sig")
        print(f"[OK] 打者CSVを書き出しました（league）: {league_batters_path}")
    except PermissionError:
        print(f"[WARN] league_batters CSV を書き込めませんでした（他のアプリで開いている可能性）: {league_batters_path}")

    # ======================
    # 投手
    # ======================
    pit_df: pd.DataFrame = fetch_softbank_pitchers()
    pit_df = add_score_and_rank(pit_df)  # Score 付与＆ソート
    pit_df["Team"] = "hawks"

    # 球団別CSV
    hawks_pitchers_path = os.path.join(
        PITCHER_DIR, f"hawks_{YEAR}_pitchers.csv"
    )
    pit_df.to_csv(hawks_pitchers_path, index=False, encoding="utf-8-sig")
    print(f"[OK] 投手CSVを書き出しました（球団別）: {hawks_pitchers_path}")

    # league_*.csv（互換用：現状hawksのみ）
    league_pitchers_path = os.path.join(
        DATA_DIR, f"league_pitchers_{YEAR}.csv"
    )
    try:
        pit_df.to_csv(league_pitchers_path, index=False, encoding="utf-8-sig")
        print(f"[OK] 投手CSVを書き出しました（league）: {league_pitchers_path}")
    except PermissionError:
        print(f"[WARN] league_pitchers CSV を書き込めませんでした（他のアプリで開いている可能性）: {league_pitchers_path}")


if __name__ == "__main__":
    export_hawks()
