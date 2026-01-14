# # batch_build_seasons.py
# # 2010〜2020シーズンをまとめて
# #   1) export_stats.py で league_xxx_YEAR.csv 作成
# #   2) split_league_to_teams.py で 球団別CSVへ分割
# #   3) migrate_data.py で Score 再計算
# # まで自動で行うバッチスクリプト

# import subprocess
# import sys
# from typing import Iterable

# # ★変更しやすいように、デフォルト対象年度はここで定義
# DEFAULT_YEARS = list(range(2010, 2021))  # 2010〜2020


# def run_cmd(cmd: Iterable[str]) -> None:
#     """サブプロセスでコマンドを実行して、失敗したら詳細を表示して止める"""
#     cmd = list(cmd)
#     print(f"\n[CMD] {' '.join(cmd)}")

#     result = subprocess.run(
#         cmd,
#         capture_output=True,   # ★追加: 標準出力・エラーを取得
#         text=True,             # ★追加: 文字列として扱う
#     )

#     if result.stdout:
#         print(result.stdout)
#     if result.stderr:
#         print(result.stderr)

#     if result.returncode != 0:
#         # ここで止める
#         raise subprocess.CalledProcessError(
#             result.returncode,
#             cmd,
#             output=result.stdout,
#             stderr=result.stderr,
#         )

#     print("[OK] 完了")


# def build_for_year(year: int) -> None:
#     """1シーズン分の処理（スクレイピング → 分割）"""

#     print(f"\n==============================")
#     print(f"  YEAR {year} の処理を開始します")
#     print(f"==============================\n")

#     # ★変更ポイント:
#     # export_stats.py の仕様が
#     #   python export_stats.py <year> <batters|pitchers>
#     # なので、yearだけではなく kind も渡すようにする

#     # 1) リーグ打者成績スクレイピング → league_batters_YEAR.csv
#     run_cmd(["python", "export_stats.py", str(year), "batters"])   # ★変更

#     # 2) リーグ投手成績スクレイピング → league_pitchers_YEAR.csv
#     run_cmd(["python", "export_stats.py", str(year), "pitchers"])  # ★変更

#     # 3) league_xxx_YEAR.csv を TEAM ごとに分割 → 球団別CSV生成
#     run_cmd(["python", "split_league_to_teams.py", str(year)])

#     print(f"\n[INFO] YEAR {year} のスクレイピング＋分割処理が完了しました。\n")


# def main():
#     # 使い方:
#     #   python batch_build_seasons.py
#     #       → 2010〜2020 をまとめて処理
#     #
#     #   python batch_build_seasons.py 2013 2014 2015
#     #       → 引数で渡した年度だけ処理
#     args = sys.argv[1:]

#     if args:
#         years = [int(a) for a in args]
#     else:
#         years = DEFAULT_YEARS

#     print("[INFO] batch_build_seasons.py START")
#     print(f"[INFO] 対象年度: {years}")

#     # 1) 各年度について export_stats + split を実行
#     for year in years:
#         build_for_year(year)

#     # 2) 全年度の CSV に対して Score 再計算（migrate_data.py 側に任せる）
#     print("\n[INFO] 全年度のScore再計算を実行します (python migrate_data.py)")
#     run_cmd(["python", "migrate_data.py"])

#     print("\n[INFO] batch_build_seasons.py FINISHED")


# if __name__ == "__main__":
#     main()
