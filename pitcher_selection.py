import re
import pandas as pd

from score_utils import calculate_pitcher_score


JP_PATTERN = re.compile(r"[ぁ-ん一-龥]")


def _is_japanese_name(name: str) -> bool:
    if not isinstance(name, str):
        return False
    return bool(JP_PATTERN.search(name))


def select_pitchers(league_df: pd.DataFrame) -> dict:
    """
    NPB 代表選出ロジック（中継ぎ・抑え条件強化版）
    """

    df = league_df.copy()

    # ========= 前処理 =========
    df = df[df["Pitcher"].astype(str).apply(_is_japanese_name)]

    num_cols = ["IP", "ERA", "WHIP", "SO", "BB", "H", "SV", "GS", "G"]
    for col in num_cols:
        if col not in df.columns:
            df[col] = 0.0
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)

    df = df[df["IP"] >= 20.0]  # 最低プレーヤー条件
    df = df.drop_duplicates(subset=["Pitcher"])

    if df.empty:
        return {
            "starters": pd.DataFrame(),
            "middle": pd.DataFrame(),
            "closer": pd.DataFrame(),
            "bench_extra": pd.DataFrame(),
        }

    df = calculate_pitcher_score(df)
    df = df.sort_values("Score", ascending=False).reset_index(drop=True)

    # ========= 先発（5人） =========
    starter_candidates = df[(df["GS"] >= 23) | (df["IP"] >= 150.0)]
    starters = starter_candidates.head(5).copy()

    if len(starters) < 5:
        remaining = df.drop(starters.index)
        starters = pd.concat([starters, remaining.head(5 - len(starters))])

    starters["Role"] = "先発"

    # ========= 中継ぎ・抑え候補抽出（新ルール） =========
    rest = df.drop(starters.index)
    relief_candidates = rest[
        (rest["IP"] >= 50.0) &
        (rest["IP"] <= 70.0) &
        (rest["ERA"] <= 2.40)
    ].copy()

    # 条件に合う投手が少なすぎる場合 → fallback
    if len(relief_candidates) < 5:
        relief_candidates = rest.copy()

    relief_candidates = relief_candidates.sort_values("Score", ascending=False).reset_index(drop=True)

    if relief_candidates.empty:
        return {
            "starters": starters,
            "middle": pd.DataFrame(),
            "closer": pd.DataFrame(),
            "bench_extra": pd.DataFrame(),
        }

    # ========= 抑え決定（IP最大者） =========
    relief_ip_sorted = relief_candidates.sort_values("IP", ascending=False)

    closer_candidate = relief_ip_sorted.head(1).copy()
    middle_candidates = relief_ip_sorted.iloc[1:].copy()

    # ========= 特例（ERA or SOトップなら bench行き） =========
    best_era_idx = relief_ip_sorted["ERA"].idxmin()
    best_so_idx = relief_ip_sorted["SO"].idxmax()
    special_indices = {best_era_idx, best_so_idx}

    bench_extra = pd.DataFrame()

    c_idx = closer_candidate.index[0]
    if c_idx in special_indices and len(middle_candidates) > 0:
        bench_extra = closer_candidate.copy()
        closer = middle_candidates.head(1).copy()
        middle_candidates = middle_candidates.iloc[1:]
    else:
        closer = closer_candidate.copy()

    # ========= 中継ぎ4人 =========
    middle = middle_candidates.head(4).copy()

    # bench_extra無い場合 → 予備1人追加
    if bench_extra.empty and len(middle_candidates) > 4:
        bench_extra = middle_candidates.iloc[4:5].copy()

    # 役割付与
    starters["Role"] = "先発"
    middle["Role"] = "中継ぎ"
    closer["Role"] = "抑え"
    bench_extra["Role"] = "ベンチ"

    print(
        f"[INFO] pitcher_result: starters={len(starters)} middle={len(middle)} "
        f"closer={len(closer)} bench_extra={len(bench_extra)}"
    )

    return {
        "starters": starters,
        "middle": middle,
        "closer": closer,
        "bench_extra": bench_extra,
    }
