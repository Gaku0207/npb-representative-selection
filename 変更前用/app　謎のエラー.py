# from flask import Flask, render_template, abort

# from test_batter import fetch_softbank_batters, add_ops_and_rank
# from test_pitcher import fetch_softbank_pitchers, add_score_and_rank

# from league_loader import (
#     get_available_years,
#     load_league_batters,
#     load_league_pitchers,
# )
# from batter_selection import select_batters
# from pitcher_selection import select_pitchers


# app = Flask(__name__)


# @app.route("/")
# def index():
#     """
#     トップページ：
#     ・ソフトバンク打者 TOP10（Score or OPS順）
#     ・ソフトバンク投手 TOP10（Score順）
#     を表示するデモ用画面
#     """
#     # 打者 OPS 順に並べ替え
#     bat_df = fetch_softbank_batters()
#     bat_sorted = add_ops_and_rank(bat_df)
#     bat_top10 = bat_sorted.head(10)

#     # 投手スコア順に並べ替え
#     pit_df = fetch_softbank_pitchers()
#     pit_sorted = add_score_and_rank(pit_df)
#     pit_top10 = pit_sorted.head(10)

#     return render_template(
#         "index.html",
#         batters=bat_top10,
#         pitchers=pit_top10,
#     )


# @app.route("/representative")
# @app.route("/representative/<int:year>")
# def representative(year: int | None = None):
#     """
#     代表ページ：
#     ・指定年度（year）のリーグ全体データを読み込んで
#       打者・投手の代表メンバーを自動選出し、表示する。

#     ・/representative               → 利用可能な年度の「最新年」を表示
#     ・/representative/<int:year>    → その年度の代表を表示
#     """
#     available_years = get_available_years()
#     if not available_years:
#         # CSV が１つも見つからない場合
#         abort(500, description="No league CSV files found in data/ directory.")

#     # year が指定されていなければ、利用可能な最大年を使う
#     if year is None:
#         year = max(available_years)

#     # 存在しない年度が指定された場合は 404
#     if year not in available_years:
#         abort(404, description=f"Year {year} is not available.")

#     # 1. リーグ全体データ取得
#     league_batters = load_league_batters(year)
#     league_pitchers = load_league_pitchers(year)

#     # 2. 野手・投手の代表選出
#     batter_rep = select_batters(league_batters)
#     pitcher_rep = select_pitchers(league_pitchers)

#     # 3. HTMLへ渡す
#     return render_template(
#         "representative.html",
#         batters=batter_rep,
#         pitchers=pitcher_rep,
#         available_years=available_years,
#         current_year=year,
#     )


# if __name__ == "__main__":
#     app.run(debug=True)
