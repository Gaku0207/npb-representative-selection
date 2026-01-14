# from flask import Flask, render_template

# # 自分で作ったモジュールを読み込む
# from test_batter import fetch_softbank_batters, add_ops_and_rank
# from test_pitcher import fetch_softbank_pitchers, add_score_and_rank

# app = Flask(__name__)


# @app.route("/")
# def index():
#     # 打者データ取得 ＋ スコア計算
#     bat_df = fetch_softbank_batters()
#     bat_df = add_ops_and_rank(bat_df)
#     bat_sorted = bat_df.sort_values("Score", ascending=False)

#     # 投手データ取得 ＋ スコア計算
#     pit_df = fetch_softbank_pitchers()
#     pit_df = add_score_and_rank(pit_df)
#     pit_sorted = pit_df.sort_values("Score", ascending=False)

#     # ====== 代表選出ロジック（簡易版） ======
#     # 打者：スコア上位9人をスタメン、それ以降からベンチを選ぶ
#     bat_starters = bat_sorted.head(9)       # 打撃TOP9（仮スタメン）
#     bat_bench = bat_sorted.iloc[9:13]       # 次の4人をベンチ野手にしてみる

#     # 投手：先発5人、中継ぎ4人、抑え1人（合計10人）とする
#     pit_starters = pit_sorted.head(5)       # 先発
#     pit_relievers = pit_sorted.iloc[5:9]    # 中継ぎ
#     pit_closer = pit_sorted.iloc[9:10]      # 抑え（1人）

#     # テンプレートへ渡す
#     return render_template(
#         "index.html",
#         bat_starters=bat_starters,
#         bat_bench=bat_bench,
#         pit_starters=pit_starters,
#         pit_relievers=pit_relievers,
#         pit_closer=pit_closer,
#     )


# if __name__ == "__main__":
#     app.run(debug=True)
