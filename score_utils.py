import numpy as np
import pandas as pd
import config


def _safe_to_numeric(df: pd.DataFrame, cols):
    """
    指定列を float に変換し、欠損を 0.0 で埋めるユーティリティ。
    存在しない列は 0.0 で新規作成する。
    """
    for col in cols:
        if col not in df.columns:
            print(f"[WARN] _safe_to_numeric: Missing column '{col}', filling with 0.0")
            df[col] = 0.0
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)


def _safe_zscore(s: pd.Series) -> pd.Series:
    """
    s から平均・標準偏差を計算して (s - mean) / std を返す。
    標準偏差 0 や NaN のときは 0 を返す。
    """
    if s.empty:
        return pd.Series(0.0, index=s.index)

    s = pd.to_numeric(s, errors="coerce")
    mean = s.mean()
    std = s.std(ddof=0)

    if pd.isna(std) or std == 0:
        return pd.Series(0.0, index=s.index)

    return (s - mean) / std


# ==============================================
# 旧バージョン（config の重みを使った単純版）
# ==============================================
def calculate_batter_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    打者用の Score を計算して返す（旧バージョン）。

    ・欠けている主要列（AVG, OBP, SLG, OPS, HR, RBI, H, PA, SB, BB, SO）は
      ここで自動的に 0.0 で補完する。
    """

    required_cols = ["AVG", "OBP", "SLG", "OPS", "HR", "RBI", "H", "PA", "SB", "BB", "SO"]
    _safe_to_numeric(df, required_cols)

    # OPS が無い or NaN の場合は OBP + SLG で再計算
    if "OPS" not in df.columns or df["OPS"].isna().any():
        df["OPS"] = df["OBP"] + df["SLG"]

    # Score 計算（config の重み）
    df["Score"] = (
        df["OPS"] * config.B_OPS_W +
        df["AVG"] * config.B_AVG_W +
        df["HR"]  * config.B_HR_W  +
        df["RBI"] * config.B_RBI_W +
        df["H"]   * config.B_H_W   +
        df["PA"]  * config.B_PA_W
    )

    # 最低値を 0 にシフト
    df["Score"] -= df["Score"].min()

    # 打席数による信頼度補正
    df["Score"] *= (1 - np.exp(-df["PA"] / config.B_PA_ADJ_K))

    return df


# ==============================================
# v2: zスコア＋PA補正方式（代表選出用）
# ==============================================
def calculate_batter_score_v2(
    df: pd.DataFrame,
    w_ops: float = 0.5,
    w_avg: float = 0.2,
    w_hr: float = 0.2,
    w_rbi: float = 0.1,
    k_pa: float = 300.0,
) -> pd.DataFrame:
    """
    ・df は打者DF（ league_loader から来るもの）
    ・必要列: OPS, AVG, HR, RBI, PA
    ・処理内容:
        1) 各列を数値化＋NaNは0
        2) HR/PA, RBI/PA を計算
        3) OPS, AVG, HR率, RBI率 をそれぞれ zスコア化
        4) Score_raw = w_ops*z_ops + w_avg*z_avg + w_hr*z_hr + w_rbi*z_rbi
        5) factor = 1 - exp(-PA / k_pa) で打席補正
        6) Score = (Score_raw を 0 始まりにシフトしてスケール) * factor
        7) df["Score"] に代入して df を返す
    """

    needed = ["OPS", "AVG", "HR", "RBI", "PA"]
    _safe_to_numeric(df, needed)

    # HR率 / RBI率
    pa_nonzero = df["PA"].replace(0, np.nan)
    hr_rate = (df["HR"] / pa_nonzero).fillna(0.0)
    rbi_rate = (df["RBI"] / pa_nonzero).fillna(0.0)

    # zスコア
    z_ops = _safe_zscore(df["OPS"])
    z_avg = _safe_zscore(df["AVG"])
    z_hr  = _safe_zscore(hr_rate)
    z_rbi = _safe_zscore(rbi_rate)

    score_raw = (
        w_ops * z_ops +
        w_avg * z_avg +
        w_hr  * z_hr  +
        w_rbi * z_rbi
    )

    # 最低値を 0 にシフト
    score_shifted = score_raw - score_raw.min()

    # スケール調整（だいたい 0〜600 くらいに）
    score_scaled = score_shifted * 100.0

    # 打席数による信頼度補正
    factor = 1.0 - np.exp(-df["PA"] / k_pa)
    df["Score"] = score_scaled * factor

    return df


# ==============================================
# 投手 Score（v2 相当の zスコア＋IP補正）
# ==============================================
def calculate_pitcher_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    投手用 Score を計算して返す。

    ・欠けている主要列（IP, ERA, WHIP, SO, BB, H, SV, GS, G）は
      ここで自動的に 0.0 で補完する。
    """

    required_cols = ["IP", "ERA", "WHIP", "SO", "BB", "H", "SV", "GS", "G"]
    _safe_to_numeric(df, required_cols)

    # WHIP 自動計算（IP>0 のみ）
    if "WHIP" not in df.columns or df["WHIP"].isna().any():
        ip_nonzero = df["IP"].replace(0, np.nan)
        df["WHIP"] = (df["H"] + df["BB"]) / ip_nonzero
        df["WHIP"] = df["WHIP"].fillna(0.0)

    # 指標の準備
    ip = df["IP"]
    # ERA, WHIP は「低いほど良い」ので符号を反転
    era_inv = -df["ERA"]
    whip_inv = -df["WHIP"]
    # 奪三振率
    ip_nonzero = ip.replace(0, np.nan)
    k_rate = (df["SO"] / ip_nonzero).fillna(0.0)

    # zスコア
    z_ip   = _safe_zscore(ip)
    z_era  = _safe_zscore(era_inv)
    z_whip = _safe_zscore(whip_inv)
    z_k    = _safe_zscore(k_rate)

    # 重み付き合成
    score_raw = (
        0.3 * z_ip +
        0.3 * z_era +
        0.2 * z_whip +
        0.2 * z_k
    )

    # 最低値を 0 にシフトしてスケール（だいたい 0〜600 くらい）
    score_shifted = score_raw - score_raw.min()
    score_scaled = score_shifted * 100.0

    # 投球回による信頼度補正
    k_ip = getattr(config, "P_IP_ADJ_K", 100.0)
    factor = 1.0 - np.exp(-df["IP"] / k_ip)
    df["Score"] = score_scaled * factor

    return df
