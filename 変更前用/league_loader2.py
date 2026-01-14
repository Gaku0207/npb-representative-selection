# # league_loader.py

# import pandas as pd
# from test_batter import fetch_softbank_batters, add_ops_and_rank
# from test_pitcher import fetch_softbank_pitchers, add_score_and_rank

# # ★ ここに他球団のimportを追加する（後ほど実装）
# # from teams import fetch_orix_batters, fetch_orix_pitchers, ...

# def load_league_batters():
#     """NPB12球団の打者データを1つのDataFrameにまとめる"""

#     dfs = []

#     # まずはソフトバンクだけ（あとで12球団に拡張）
#     sb = fetch_softbank_batters()
#     dfs.append(sb)

#     league_df = pd.concat(dfs, ignore_index=True)

#     # 打席数(PA)を簡易計算（必要に応じて改善）
#     league_df["PA"] = (
#         league_df["AB"]
#         + league_df["BB"].fillna(0)
#         + league_df["HBP"].fillna(0)
#     )

#     # OPSを計算して順位付け
#     sorted_df = add_ops_and_rank(league_df)

#     return sorted_df


# def load_league_pitchers():
#     """NPB12球団の投手データを1つにまとめる"""

#     dfs = []

#     # ソフトバンク
#     sb = fetch_softbank_pitchers()
#     dfs.append(sb)

#     league_df = pd.concat(dfs, ignore_index=True)

#     # WHIP計算
#     league_df["WHIP"] = (league_df["H"] + league_df["BB"]) / league_df["IP"]

#     # PitcherScore計算
#     sorted_df = add_score_and_rank(league_df)

#     return sorted_df

