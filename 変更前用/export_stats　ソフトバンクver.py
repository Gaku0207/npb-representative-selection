# import os
# import pandas as pd

# from test_batter import fetch_softbank_batters, add_ops_and_rank
# from test_pitcher import fetch_softbank_pitchers, add_score_and_rank

# # プロジェクト直下に data フォルダを想定
# DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


# def ensure_data_dir():
#     """data フォルダが無ければ作る"""
#     if not os.path.exists(DATA_DIR):
#         os.makedirs(DATA_DIR)


# def export_softbank_only():
#     """
#     第1段階：
#     ソフトバンク1球団だけを「リーグデータ」としてCSVに出力する
#     将来はここに他球団も足していく
#     """
#     ensure_data_dir()

#     # ---- 打者 ----
#     bat_df = fetch_softbank_batters()
#     bat_df = add_ops_and_rank(bat_df)
#     bat_df["Team"] = "SoftBank"

#     bat_csv_path = os.path.join(DATA_DIR, "league_batters_2025.csv")
#     bat_df.to_csv(bat_csv_path, index=False, encoding="utf-8-sig")
#     print(f"打者データを書き出しました: {bat_csv_path}")

#     # ---- 投手 ----
#     pit_df = fetch_softbank_pitchers()
#     pit_df = add_score_and_rank(pit_df)
#     pit_df["Team"] = "SoftBank"

#     pit_csv_path = os.path.join(DATA_DIR, "league_pitchers_2025.csv")
#     pit_df.to_csv(pit_csv_path, index=False, encoding="utf-8-sig")
#     print(f"投手データを書き出しました: {pit_csv_path}")


# if __name__ == "__main__":
#     export_softbank_only()
