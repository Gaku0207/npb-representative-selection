# app.py
# NPB/MLB 成績分析 & 日本代表自動選出システム
# 2010〜2025 NPB12球団対応版（DBローダー）

from flask import Flask, render_template, request, redirect, url_for, session
import logging
import pandas as pd
import numpy as np
import re

# ここで DB ローダーを固定して使う
from league_loader_db import (
    get_available_years,
    load_league_batters,
    load_league_pitchers,
    clear_cache,
)
from batter_selection import select_batters
from pitcher_selection import select_pitchers

print("[INFO] Using DB loader (league_loader_db)")

def df_to_records(df: pd.DataFrame):
    """
    DataFrame をテンプレート用に「行のリスト（dict のリスト）」に変換する。
    空や None の場合は [] を返す。
    """
    if df is None:
        return []
    if isinstance(df, pd.DataFrame):
        if df.empty:
            return []
        return df.to_dict(orient="records")
    # すでに list などの場合はそのまま返す
    return df


# Flask アプリ本体
app = Flask(__name__)
app.secret_key = "npb-represent-dev-mode"  # 適当な文字列でOK
from flask import session
def is_dev_mode() -> bool:
    """
    セッションから開発者モードかどうかを判定するヘルパー。
    """
    return bool(session.get("dev_mode", False))


# ログ設定
logger = logging.getLogger(__name__)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("[%(levelname)s] %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)

# デフォルト年（存在しない場合は起動時に最新年へフォールバック）
DEFAULT_YEAR = 2025

TEAM_LABELS = {
    "hawks": "福岡ソフトバンクホークス",
    "lions": "埼玉西武ライオンズ",
    "fighters": "北海道日本ハムファイターズ",
    "marines": "千葉ロッテマリーンズ",
    "buffaloes": "オリックス・バファローズ",
    "eagles": "東北楽天ゴールデンイーグルス",
    "giants": "読売ジャイアンツ",
    "tigers": "阪神タイガース",
    "dragons": "中日ドラゴンズ",
    "swallows": "東京ヤクルトスワローズ",
    "baystars": "横浜DeNAベイスターズ",
    "carp": "広島東洋カープ",
}
TEAM_IDS = list(TEAM_LABELS.keys())


# ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
#  トップ画面
# ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
@app.route("/")
def index():
    """
    トップ画面。
    ・現在利用可能な年度の一覧を表示
    ・代表メンバー画面へのリンクを表示
    """
    available_years = get_available_years()
    logger.info(f"[INDEX] AVAILABLE_YEARS = {available_years}")

    latest_year = max(available_years) if available_years else None

    return render_template(
        "index.html",
        available_years=available_years,
        latest_year=latest_year,
        dev_mode=is_dev_mode(),
    )


# ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
#  代表メンバー表示画面
# ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
@app.route("/representative")
def representative():
    """
    代表メンバーを表示するメイン画面。

    クエリ ?year=YYYY があればその年度（ただし AVAILABLE_YEARS の中にある場合）、
    なければ DEFAULT_YEAR、さらにそれも無効なら
    AVAILABLE_YEARS の中の「一番新しい年」を使う。
    """

    # 1) 利用可能な年度一覧の取得
    available_years = get_available_years()
    logger.info(f"[REP] AVAILABLE_YEARS = {available_years}")

    empty_df = pd.DataFrame()

    if not available_years:
        logger.warning("[REP] No AVAILABLE_YEARS detected.")
        return render_template(
            "representative.html",
            year=None,
            available_years=[],
            bat_starters=empty_df,
            bat_bench=empty_df,
            pit_starters=empty_df,
            pit_bench=empty_df,
            pit_middle=empty_df,
            pit_closer=empty_df,
            pit_bench_extra=empty_df,
            message="データが見つかりません",
             team_labels={
            "hawks": "ソフトバンク",
            "giants": "巨人",
            "dragons": "中日",
            "tigers": "阪神",
            "swallows": "ヤクルト",
            "carp": "広島",
            "baystars": "横浜",
            "lions": "西武",
            "fighters": "日本ハム",
            "buffaloes": "オリックス",
            "marines": "ロッテ",
            "eagles": "楽天",
    }
)
        

    # 2) クエリパラメータ year の取得（例： /representative?year=2022）
    year_param = request.args.get("year", type=int)
    year = None

    # クエリに year があり、かつ AVAILABLE_YEARS に含まれるならそれを最優先
    if year_param is not None and year_param in available_years:
        year = year_param
    else:
        # クエリが無い/無効な場合は DEFAULT_YEAR を試す
        if DEFAULT_YEAR in available_years:
            year = DEFAULT_YEAR
        else:
            # DEFAULT_YEAR が無ければ「一番新しい年度」にする
            year = max(available_years)

    # 3) 念のため、指定された year が AVAILABLE_YEARS に無い場合はフォールバック
    if year not in available_years:
        logger.warning(
            f"[REP] Requested year={year} is not in AVAILABLE_YEARS {available_years}. "
            f"Fallback to latest year."
        )
        year = max(available_years)

    logger.info(f"[REP] using year={year}, available_years={available_years}")

    # 4) 指定年度のリーグ全体データを読み込み
    bat_df = load_league_batters(year)
    pit_df = load_league_pitchers(year)

    logger.info(
        f"[REP] Year={year}: loaded batters rows={len(bat_df)}, pitchers rows={len(pit_df)}"
    )

    if bat_df.empty:
        logger.warning(f"[REP] Year={year}: bat_df is empty.")
    if pit_df.empty:
        logger.warning(f"[REP] Year={year}: pit_df is empty.")

    # 5) 代表メンバー選出
    batters = select_batters(bat_df)
    pitchers = select_pitchers(pit_df)

    # batters は dict 前提
    if isinstance(batters, dict):
        bat_starters = batters.get("starters", empty_df)
        bat_bench = batters.get("bench", empty_df)
    else:
        bat_starters = empty_df
        bat_bench = empty_df

    # pitchers も dict 前提（Dev8仕様：starters / middle / closer / bench_extra）
    if isinstance(pitchers, dict):
        pit_starters = pitchers.get("starters", empty_df)
        pit_middle = pitchers.get("middle", empty_df)
        pit_closer = pitchers.get("closer", empty_df)
        pit_bench_extra = pitchers.get("bench_extra", empty_df)
    else:
        pit_starters = empty_df
        pit_middle = empty_df
        pit_closer = empty_df
        pit_bench_extra = empty_df

    # テンプレート互換用：中継ぎ＋抑え＋extra をまとめて「ベンチ」として扱う
    if not pit_middle.empty or not pit_closer.empty or not pit_bench_extra.empty:
        pit_bench = pd.concat(
            [pit_middle, pit_closer, pit_bench_extra],
            ignore_index=True,
        )
    else:
        pit_bench = empty_df

    logger.info(
        "[REP] Year=%d: selected batters starters=%d bench=%d / "
        "pitchers starters=%d bench(total)=%d",
        year,
        len(bat_starters),
        len(bat_bench),
        len(pit_starters),
        len(pit_bench),
    )

    # テンプレート用に DataFrame → dict のリストへ変換
    bat_starters_rec = df_to_records(bat_starters)
    bat_bench_rec = df_to_records(bat_bench)
    pit_starters_rec = df_to_records(pit_starters)
    pit_bench_rec = df_to_records(pit_bench)
    pit_middle_rec = df_to_records(pit_middle)
    pit_closer_rec = df_to_records(pit_closer)
    pit_bench_extra_rec = df_to_records(pit_bench_extra)

    # キャッシュクリア後のメッセージなど（あれば）
    message = request.args.get("message", default="")

    return render_template(
        "representative.html",
        year=year,
        available_years=available_years,
        team_labels=TEAM_LABELS,   # ★追加
        team_ids=TEAM_IDS,         # ★追加（後々composer UIに必要）
        bat_starters=bat_starters_rec,
        bat_bench=bat_bench_rec,
        pit_starters=pit_starters_rec,
        pit_bench=pit_bench_rec,
        pit_middle=pit_middle_rec,
        pit_closer=pit_closer_rec,
        pit_bench_extra=pit_bench_extra_rec,
        message=message,
        dev_mode=session.get("dev_mode", False)
        # 球団切替用（すでに渡していれば不要）
    )


# ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
#  球団別成績画面
# ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝

@app.route("/team")
def team_stats():
    """
    年度 + 球団を指定して、その球団の成績上位者（打者・投手）を表示する画面。

    例: /team?year=2025&team=hawks
    """

    # 利用可能な年度
    available_years = get_available_years()

    # year の決定（クエリ -> DEFAULT_YEAR -> 最新年）
    year_param = request.args.get("year", type=int)
    if year_param is not None and year_param in available_years:
        year = year_param
    elif DEFAULT_YEAR in available_years:
        year = DEFAULT_YEAR
    else:
        year = max(available_years)

    # team の決定（クエリ無 or 不正なら hawks）
    team = request.args.get("team", default="hawks")
    if team not in TEAM_IDS:
        team = "hawks"

    # リーグ全体を読み込む
    bat_df = load_league_batters(year)
    pit_df = load_league_pitchers(year)

    # チームで絞る（サマリー用に「生データ版」を持っておく）
    bat_team_all = bat_df[bat_df["TEAM"] == team].copy()
    pit_team_all = pit_df[pit_df["TEAM"] == team].copy()

    # 日本人だけ（ひらがな or 漢字を含む名前）
    jp_pattern = r"[ぁ-ん一-龥]"
    bat_team_all = bat_team_all[
        bat_team_all["Player"].astype(str).str.contains(jp_pattern, regex=True)
    ]
    pit_team_all = pit_team_all[
        pit_team_all["Pitcher"].astype(str).str.contains(jp_pattern, regex=True)
    ]

    # 数値変換（打者）
    for col in ["HR", "RBI", "AVG", "PA", "AB", "H", "BB", "HBP", "SF",
                "OPS", "OBP", "SLG"]:
        if col in bat_team_all.columns:
            bat_team_all[col] = pd.to_numeric(bat_team_all[col], errors="coerce")

    # 数値変換（投手）
    for col in ["IP", "ERA", "SO", "WHIP"]:
        if col in pit_team_all.columns:
            pit_team_all[col] = pd.to_numeric(pit_team_all[col], errors="coerce")

    # ------------- ここで OBP を再計算 -------------
    # OBP = (H + BB + HBP) / (AB + BB + HBP + SF)
    for col in ["H", "BB", "HBP", "AB", "SF"]:
        if col not in bat_team_all.columns:
            bat_team_all[col] = 0

    num = (
        bat_team_all["H"].fillna(0)
        + bat_team_all["BB"].fillna(0)
        + bat_team_all["HBP"].fillna(0)
    )
    den = (
        bat_team_all["AB"].fillna(0)
        + bat_team_all["BB"].fillna(0)
        + bat_team_all["HBP"].fillna(0)
        + bat_team_all["SF"].fillna(0)
    )

    bat_team_all["OBP"] = num / den
    # 分母 0 のところは NaN にしておく
    bat_team_all.loc[den <= 0, "OBP"] = pd.NA
    # ---------------------------------------------

    # ===== チームサマリー計算 =====
    # 総本塁打
    total_hr = None
    if "HR" in bat_team_all.columns:
        total_hr_val = bat_team_all["HR"].sum(skipna=True)
        total_hr = int(total_hr_val) if pd.notna(total_hr_val) else None

    # 1試合平均得点（RBI 合計 ÷ 143 試合 をざっくり）
    avg_runs_per_game = None
    if "RBI" in bat_team_all.columns:
        total_rbi = bat_team_all["RBI"].sum(skipna=True)
        if pd.notna(total_rbi) and total_rbi > 0:
            avg_runs_per_game = float(total_rbi) / 143.0

    # 上位打者平均打率（このページに出す TOP10 を前提に再計算）
    top_hitters_avg = None

    # ===== 表示用の打者 TOP10 を作成 =====
    bat_team = bat_team_all.copy()
    

    # ===== 打席データ補完：AB(打数)が無い場合は計算して作る =====
    # ===== AB 補完（列が無い or 全部 NaN のときだけ計算して作る）=====
    

    # ===== 最低打席数（フィルタ）=====
    MIN_PA = 200
    if "PA" in bat_team.columns:
        bat_team = bat_team[bat_team["PA"] >= MIN_PA]

    # ===== 重複削除 =====
    bat_team = bat_team.drop_duplicates(subset=["Player"])

    # ===== OPS =====
    if "OPS" not in bat_team.columns or bat_team["OPS"].isna().all():
        bat_team["OPS"] = bat_team["OBP"].fillna(0) + bat_team.get("SLG", 0).fillna(0)

    # ===== Score =====
    bat_team["Score"] = (
        bat_team["OPS"].fillna(0) * 1000.0
        + bat_team.get("HR", 0).fillna(0) * 5.0
        + bat_team.get("RBI", 0).fillna(0) * 2.0
    )

    # ===== TOP10 =====
    bat_team = bat_team.sort_values("OPS", ascending=False).head(10)

    # ===== TOP10平均打率 =====
    top_hitters_avg = None
    if "AVG" in bat_team.columns and len(bat_team) > 0:
        top_hitters_avg = bat_team["AVG"].mean(skipna=True)

   

    # ===== 投手 TOP10 =====
    pit_team = pit_team_all.copy()

    MIN_IP = 40.0
    if "IP" in pit_team.columns:
        pit_team = pit_team[pit_team["IP"] >= MIN_IP]

    pit_team = pit_team.drop_duplicates(subset=["Pitcher"])

    if "ERA" not in pit_team.columns:
        pit_team["ERA"] = 0.0
    if "WHIP" not in pit_team.columns:
        pit_team["WHIP"] = 0.0

    pit_team["Score"] = (
        pit_team["IP"].fillna(0) * 3.0
        + pit_team.get("SO", 0).fillna(0) * 1.0
        - pit_team["ERA"].fillna(0) * 8.0
        - pit_team["WHIP"].fillna(0) * 10.0
    )

    pit_team = pit_team.sort_values("Score", ascending=False).head(10)

    # サマリー側の投手指標
    avg_era = None
    if "ERA" in pit_team_all.columns and len(pit_team_all) > 0:
        avg_era_val = pit_team_all["ERA"].mean(skipna=True)
        avg_era = float(avg_era_val) if pd.notna(avg_era_val) else None

    total_so = None
    if "SO" in pit_team_all.columns:
        total_so_val = pit_team_all["SO"].sum(skipna=True)
        total_so = int(total_so_val) if pd.notna(total_so_val) else None

    avg_k9 = None
    if "IP" in pit_team_all.columns and "SO" in pit_team_all.columns:
        total_ip = pit_team_all["IP"].sum(skipna=True)
        total_so_for_k9 = pit_team_all["SO"].sum(skipna=True)
        if pd.notna(total_ip) and total_ip > 0:
            avg_k9 = float(total_so_for_k9) * 9.0 / float(total_ip)

    summary = {
        "total_hr": total_hr,
        "avg_runs_per_game": avg_runs_per_game,
        "top_hitters_avg": top_hitters_avg,
        "avg_era": avg_era,
        "total_so": total_so,
        "avg_k9": avg_k9,
    }

    # DataFrame → list[dict] に変換してテンプレートへ
    batters_rec = bat_team.to_dict(orient="records")
    pitchers_rec = pit_team.to_dict(orient="records")

    team_name = TEAM_LABELS.get(team, team)
    team_labels = TEAM_LABELS  # そのまま渡して OK

    return render_template(
        "team_stats.html",
        year=year,
        team=team,
        team_name=team_name,
        available_years=available_years,
        team_ids=TEAM_IDS,
        team_labels=team_labels,
        batters=batters_rec,
        pitchers=pitchers_rec,
        summary=summary,
        dev_mode=is_dev_mode(),   # ← 追加
    )
# ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
#  開発者ログイン / ログアウト
# ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝

DEV_PASSWORD = "npbdev"  # ローカル用の簡易パスワード。お好みで変更してください。




# ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
#  開発者モード（ログイン／ログアウト）
# ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝

@app.context_processor
def inject_dev_mode():
    """
    すべてのテンプレートで dev_mode が使えるようにする。
    session["dev_mode"] が True のときだけ開発者モード。
    """
    dev_mode = session.get("dev_mode", False)
    return dict(dev_mode=dev_mode)


@app.route("/login", methods=["GET", "POST"])
def login():
    """
    とりあえず簡単なパスワードだけのログイン。
    パスワードが正しければ dev_mode = True にして代表画面へ戻す。
    """
    error = ""

    if request.method == "POST":
        password = request.form.get("password", "")

        # 好きなパスワードに変えてOK
        if password == "npbdev":
            session["dev_mode"] = True
            return redirect(url_for("representative"))
        else:
            error = "パスワードが違います。"

    # GET のとき or エラーのときはログイン画面を表示
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    """
    開発者モードを解除して代表画面へ戻る。
    """
    session.pop("dev_mode", None)
    return redirect(url_for("representative"))


# ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
#  キャッシュクリア（開発者向け）
# ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
@app.route("/admin/clear_cache", methods=["GET","POST"])
def admin_clear_cache():
    clear_cache()
    logger.info("[ADMIN] cache cleared by /admin/clear_cache")

    # 利用可能な年度から最新年度を取得
    available_years = get_available_years()
    latest_year = max(available_years)

    # クエリパラメータに message を付けて代表画面へリダイレクト
    return redirect(url_for("representative", year=latest_year, message="cache_cleared"))


# ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
#  エントリポイント
# ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
    # , debug=False)




