import os
import pandas as pd
from score_utils import calculate_batter_score, calculate_pitcher_score
from config import (
    DATA_DIR,
    TEAM_LIST,
    YEAR,              # ★追加: 2025年など対象年度
    DIR_PATH_BATTERS,  # ★追加: data/batters
    DIR_PATH_PITCHERS, # ★追加: data/pitchers
    TEAMS_DATA_DIR,    # ★追加: data/teams
)

# 既存処理用: league / teams に対してスコア再計算する年度一覧
# ★変更前:
# YEARS = [2021, 2022, 2023, 2024, 2025]

# ★変更後（2010〜2025を対象にする）
YEARS = list(range(2010, 2026))  # 2010, 2011, ..., 2025
KINDS = ["batters", "pitchers"]

# 統一列名（最低限）
COLUMN_MAP = {
    "Team": "TEAM",
    "team": "TEAM",
    "Player": "Player",
    "Pitcher": "Player",
}

# ==============================
# 共通ユーティリティ
# ==============================

def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    列名を統一し、最低限 Player / TEAM 列が存在するようにする
    （既存の league/teams CSV 向けの汎用処理）
    """
    df = df.rename(columns={k: v for k, v in COLUMN_MAP.items() if k in df.columns})

    # PlayerがPitcher名の残骸などで存在しない場合救済
    if "Player" not in df.columns:
        cand = [c for c in df.columns if "選手" in c or "pitcher" in c.lower() or "名前" in c]
        if cand:
            df = df.rename(columns={cand[0]: "Player"})
            print(f"[WARN] Player 列名を自動補完: {cand[0]} → Player")

    # TEAM欠損の補完（推測不可→未知扱い）
    if "TEAM" not in df.columns:
        df["TEAM"] = "UNKNOWN"

    return df


def normalize_numbers(df: pd.DataFrame) -> pd.DataFrame:
    """すべて数値列に変換（PlayerとTEAMは例外）"""
    for col in df.columns:
        if col not in ("Player", "TEAM"):
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
    return df


def recalc_score(df: pd.DataFrame, kind: str) -> pd.DataFrame:
    """スコア再生成（score_utils使用）"""
    if kind == "batters":
        return calculate_batter_score(df)
    else:
        return calculate_pitcher_score(df)


def process_file(path: str, kind: str):
    """
    既存の league / teams CSV 向け:
    - 読み込み → 列名/数値正規化 → Score再計算 → 同じパスに上書き
    """
    print(f"\n--- Processing: {path}")

    try:
        df = pd.read_csv(path)
    except Exception as e:
        print(f"[ERROR] 読み込み失敗: {e}")
        return

    df = normalize_columns(df)
    df = normalize_numbers(df)
    df = recalc_score(df, kind)

    # 書き込み部分だけ例外処理を分離
    try:
        df.to_csv(path, index=False, encoding="utf-8-sig")
        print(f"[OK] 更新完了 → {path}")
    except PermissionError:
        print(f"[SKIP] ファイルが開かれているため書き込みできません → {path}")


# ==============================
# ★追加: 2025年の生CSV → data/teams へ正規化
# ==============================

def _drop_unnamed_columns(df: pd.DataFrame) -> pd.DataFrame:
    """★追加: Unnamed: 0 など余計な列を削除"""
    return df.loc[:, ~df.columns.str.startswith("Unnamed")]


def normalize_2025_batter(team: str) -> None:
    """
    ★追加:
    data/batters/<team>_YEAR_batters.csv（2025標準フォーマット）を読み込み、
    必要な列を揃えて data/teams/<team>/<team>_YEAR_batters.csv に書き出す。
    その後の Score は migrate_scores_all_years 側で再計算される想定。
    """
    src = os.path.join(DIR_PATH_BATTERS, f"{team}_{YEAR}_batters.csv")
    dst_dir = os.path.join(TEAMS_DATA_DIR, team)
    os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, f"{team}_{YEAR}_batters.csv")

    if not os.path.exists(src):
        print(f"[WARN] 打者CSVが見つかりません（スキップ）: {src}")
        return

    print(f"\n=== 正規化(打者) {team} {YEAR} ===")
    df = pd.read_csv(src)
    df = _drop_unnamed_columns(df)

    # 2025標準フォーマット想定:
    # PLAYER / TEAM / POS / AVG / OBP / SLG / OPS / HR / RBI / H / PA / SB / BB / SO
    # → システム側では Player / TEAM / AVG / HR / RBI / OPS / PA などを使用
    if "PLAYER" in df.columns:
        df = df.rename(columns={"PLAYER": "Player"})  # ★追加: 列名変換

    # TEAM列が無ければ補完（念のため）
    if "TEAM" not in df.columns:
        df["TEAM"] = team
    else:
        # TEAM値がバラついていた場合は統一
        df["TEAM"] = df["TEAM"].fillna(team).astype(str)

    # 数値列変換（Player / TEAM / POS 以外）
    for col in df.columns:
        if col not in ("Player", "TEAM", "POS"):
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)

    # 必須列チェック
    required = ["Player", "TEAM", "AVG", "OPS", "HR", "RBI", "PA"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        print(f"[ERROR] 打者CSV 必須列不足: team={team}, missing={missing}")
        return

    # Score列は一旦0で作成（後で score_utils による再計算をかける）
    df["Score"] = 0.0

    df.to_csv(dst, index=False, encoding="utf-8-sig")
    print(f"[OK] 正規化打者CSVを書き出し: {dst} (rows={len(df)})")


def normalize_2025_pitcher(team: str) -> None:
    """
    ★追加:
    data/pitchers/<team>_YEAR_pitchers.csv（2025標準フォーマット）を読み込み、
    必要な列を揃えて data/teams/<team>/<team>_YEAR_pitchers.csv に書き出す。
    その後の Score は migrate_scores_all_years 側で再計算される想定。
    """
    src = os.path.join(DIR_PATH_PITCHERS, f"{team}_{YEAR}_pitchers.csv")
    dst_dir = os.path.join(TEAMS_DATA_DIR, team)
    os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, f"{team}_{YEAR}_pitchers.csv")

    if not os.path.exists(src):
        print(f"[WARN] 投手CSVが見つかりません（スキップ）: {src}")
        return

    print(f"\n=== 正規化(投手) {team} {YEAR} ===")
    df = pd.read_csv(src)
    df = _drop_unnamed_columns(df)

    # 2025標準フォーマット想定:
    # PLAYER / TEAM / G / GS / IP / ERA / H / BB / SO / SV / WHIP / HLD
    if "PLAYER" in df.columns:
        df = df.rename(columns={"PLAYER": "Pitcher"})  # ★追加: 列名変換

    # TEAM列が無ければ補完（念のため）
    if "TEAM" not in df.columns:
        df["TEAM"] = team
    else:
        df["TEAM"] = df["TEAM"].fillna(team).astype(str)

    # 数値列変換（Pitcher / TEAM 以外）
    for col in df.columns:
        if col not in ("Pitcher", "TEAM"):
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)

    # W/L 列が無い場合は0で追加（★追加）
    for col in ("W", "L"):
        if col not in df.columns:
            df[col] = 0.0

    # 必須列チェック（代表ロジック＆league_loader が使う想定列）
    required = ["Pitcher", "TEAM", "G", "W", "L", "ERA", "IP", "SO", "WHIP"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        print(f"[ERROR] 投手CSV 必須列不足: team={team}, missing={missing}")
        return

    df["Score"] = 0.0

    df.to_csv(dst, index=False, encoding="utf-8-sig")
    print(f"[OK] 正規化投手CSVを書き出し: {dst} (rows={len(df)})")


def normalize_2025_from_raw():
    """
    ★追加:
    フェーズAの Step1 + Step2 相当:
    - data/batters / data/pitchers の 2025 CSV を確認
    - data/teams/<team> に 2025年版チーム別CSVを生成
    """
    print("=== Step1+2: 2025年 生CSV → data/teams へ正規化 ===")
    print(f"対象年度: {YEAR}")
    print()

    for team in TEAM_LIST:
        normalize_2025_batter(team)
        normalize_2025_pitcher(team)

    print("\n[INFO] 2025年の正規化処理（raw→teams）が完了しました。")
    print("       上の [ERROR]/[WARN] がないか確認してください。")


# ==============================
# 既存: league / teams 全体の Score 再計算
# ==============================

def migrate_scores_all_years():
    """
    ★名前だけ新設: 既存 migrate_all の中身をこちらに移動
    league/* と teams/* の全年度CSVに対して Score再計算を行う。
    """
    print("=== migrate_scores_all_years START ===")

    for year in YEARS:
        print(f"\n===== YEAR {year} =====")

        # league
        for kind in KINDS:
            league_path = os.path.join(DATA_DIR, "league", str(year), f"league_{kind}_{year}.csv")
            if os.path.exists(league_path):
                process_file(league_path, kind)

        # team files
        for team in TEAM_LIST:
            for kind in KINDS:
                team_path = os.path.join(TEAMS_DATA_DIR, team, f"{team}_{year}_{kind}.csv")  # ★変更: TEAMS_DATA_DIR を使用
                if os.path.exists(team_path):
                    process_file(team_path, kind)

    print("\n=== migrate_scores_all_years FINISHED ===")


# ==============================
# 外部から呼ぶメイン関数
# ==============================

def migrate_all():
    """
    ★変更:
    - まず 2025年生CSV → data/teams 正規化（フェーズA）
    - その後、全年度(2021〜2025)の league / teams に対して Score再計算
    """
    print("=== migrate_data.py START ===")

    # フェーズA: 2025年の raw CSV を data/teams に流し込む
    normalize_2025_from_raw()

    # 既存ロジック: 全年度の league/teams に対して Score再計算
    migrate_scores_all_years()

    print("\n=== migrate_data.py FINISHED ===")


if __name__ == "__main__":
    migrate_all()
