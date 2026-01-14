# # app.py  ←このファイルを丸ごと上書きしてください

# from flask import Flask, render_template, redirect, url_for, request

# from league_loader import (
#     get_available_years,
#     load_league_batters,
#     load_league_pitchers,
    
# )
# from batter_selection import select_batters
# from pitcher_selection import select_pitchers

# app = Flask(__name__)

# # 利用可能な年度を league_loader から自動検出
# AVAILABLE_YEARS = get_available_years()
# print("[INFO] AVAILABLE_YEARS =", AVAILABLE_YEARS)

# # デフォルト年度（AVAILABLE_YEARS に含まれていなければ一番新しい年を使う）

# DEFAULT_YEAR = 2024
# if DEFAULT_YEAR not in AVAILABLE_YEARS and len(AVAILABLE_YEARS) > 0:
#     DEFAULT_YEAR = max(AVAILABLE_YEARS)


# @app.route("/")
# def index():
#     """
#     トップページ → /representative にリダイレクト
#     """
#     return redirect(url_for("representative"))


# @app.route("/representative")
# def representative():
#     """
#     日本代表メンバー表示ページ
#     ?year=YYYY で年度切り替え
#     """

#     # 1) URLパラメータから年を取得（なければデフォルト年）
#     year = request.args.get("year", type=int)
#     if year not in AVAILABLE_YEARS:
#         year = DEFAULT_YEAR

#     # 2) リーグ全体の打者・投手データ読み込み
#     league_batters = load_league_batters(year)
#     league_pitchers = load_league_pitchers(year)

#     # 3) 代表選出処理（まずは batter_selection / pitcher_selection を使う）
#     bat_starters_df = None
#     bat_bench_df = None
#     pit_starters_df = None
#     pit_bench_df = None

#     # ---------- 打者 ----------
#     if league_batters is not None and not league_batters.empty:
#         try:
#             sel = select_batters(league_batters)

#             # 戻り値が dict 型 or (starters, bench) タプルのどちらでも対応
#             if isinstance(sel, dict):
#                 bat_starters_df = sel.get("starters")
#                 bat_bench_df = sel.get("bench")
#             elif isinstance(sel, (list, tuple)) and len(sel) >= 2:
#                 bat_starters_df, bat_bench_df = sel[0], sel[1]
#         except Exception as e:
#             print("[WARN] select_batters で例外:", e)

#         # セレクタから有効な結果が得られなかった場合 → OPS順で簡易代表選出
#         if bat_starters_df is None or getattr(bat_starters_df, "empty", True):
#             print("[WARN] select_batters が空のため、OPS順で自動選出します。")

#             df = league_batters.copy()

#             # OPS列がなければ OBP+SLG から作成（あればそのまま）
#             if "OPS" not in df.columns:
#                 obp_cols = [c for c in df.columns if c.upper() == "OBP"]
#                 slg_cols = [c for c in df.columns if c.upper() == "SLG"]
#                 if obp_cols and slg_cols:
#                     df["OPS"] = df[obp_cols[0]] + df[slg_cols[0]]
#                 else:
#                     df["OPS"] = 0.0

#             df = df.sort_values("OPS", ascending=False)

#             # スタメン9人 ＋ ベンチ4人
#             bat_starters_df = df.head(9)
#             bat_bench_df = df.iloc[9:13]

#     # ---------- 投手 ----------
#     if league_pitchers is not None and not league_pitchers.empty:
#         try:
#             sel = select_pitchers(league_pitchers)

#             if isinstance(sel, dict):
#                 pit_starters_df = sel.get("starters")
#                 pit_bench_df = sel.get("bench")
#             elif isinstance(sel, (list, tuple)) and len(sel) >= 2:
#                 pit_starters_df, pit_bench_df = sel[0], sel[1]
#         except Exception as e:
#             print("[WARN] select_pitchers で例外:", e)

#         # セレクタが空なら WHIP（なければ防御率）で簡易代表選出
#         if pit_starters_df is None or getattr(pit_starters_df, "empty", True):
#             print("[WARN] select_pitchers が空のため、WHIP順で自動選出します。")

#             dfp = league_pitchers.copy()

#             # WHIP 列が無ければ簡易計算（BB + H） / IP
#             if "WHIP" not in dfp.columns:
#                 if all(c in dfp.columns for c in ["BB", "H", "IP"]):
#                     ip = dfp["IP"].replace(0, float("inf"))
#                     dfp["WHIP"] = (dfp["BB"] + dfp["H"]) / ip
#                 else:
#                     dfp["WHIP"] = 99.9  # 情報不足なら適当な大きい値

#             # WHIPが小さい順 → 先発ローテ5人＆控え4人
#             dfp = dfp.sort_values("WHIP", ascending=True)
#             pit_starters_df = dfp.head(5)
#             pit_bench_df = dfp.iloc[5:9]

#     # 4) DataFrame → Jinja2 で扱いやすい list[dict] へ変換
#     def df_to_records(df):
#         if df is None or getattr(df, "empty", True):
#             return []
#         return df.to_dict(orient="records")

#     context = {
#         "current_year": year,
#         "available_years": AVAILABLE_YEARS,
#         "bat_starters": df_to_records(bat_starters_df),
#         "bat_bench": df_to_records(bat_bench_df),
#         "pit_starters": df_to_records(pit_starters_df),
#         "pit_bench": df_to_records(pit_bench_df),
#     }

#     return render_template("representative.html", **context)


# if __name__ == "__main__":
#     # python app.py で起動する想定
#     app.run(debug=False)
