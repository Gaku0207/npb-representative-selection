# from flask import Flask, render_template
# from league_loader import load_league_batters, load_league_pitchers
# from batter_selection import select_batters
# from pitcher_selection import select_pitchers

# app = Flask(__name__)

# @app.route("/")
# def index():
#     # 打者TOP10（OPS順）
#     batters_df = load_league_batters()
#     batters_top10 = batters_df.sort_values("OPS", ascending=False).head(10)

#     # 投手TOP10（Score順）
#     pitchers_df = load_league_pitchers()
#     pitchers_top10 = pitchers_df.sort_values("Score", ascending=False).head(10)

#     return render_template("index.html", batters=batters_top10, pitchers=pitchers_top10)

# @app.route("/representative")
# def representative():
#     # 打者代表選出
#     batters_df = load_league_batters()
#     batters_selected = select_batters(batters_df)

#     # 投手代表選出
#     pitchers_df = load_league_pitchers()
#     pitchers_selected = select_pitchers(pitchers_df)

#     return render_template(
#         "representative.html",
#         batters=batters_selected,
#         pitchers=pitchers_selected
#     )

# if __name__ == "__main__":
#     app.run(debug=True)
