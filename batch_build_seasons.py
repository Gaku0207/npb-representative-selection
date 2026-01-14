# batch_build_seasons.py
# 指定した年度について
#   1) export_stats.py で league_xxx_YEAR.csv 作成
#   2) split_league_to_teams.py で 球団別CSVへ分割
#   3) migrate_data.py で Score 再計算
# をまとめて行うバッチスクリプト

import subprocess
import sys
from typing import Iterable

# まずは動作確認用に 2019, 2020 のみにしておく
DEFAULT_YEARS = [2019, 2020]


def run_cmd(cmd: Iterable[str]) -> None:
    """サブプロセスでコマンドを実行して、失敗したら詳細を表示して止める"""
    cmd = list(cmd)
    print(f"\n[CMD] {' '.join(cmd)}")

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
    )

    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr)

    if result.returncode != 0:
        raise subprocess.CalledProcessError(
            result.returncode,
            cmd,
            output=result.stdout,
            stderr=result.stderr,
        )

    print("[OK] 完了")


def build_for_year(year: int) -> None:
    """1シーズン分の処理（スクレイピング → 分割）"""

    print("\n==============================")
    print(f"  YEAR {year} の処理を開始します")
    print("==============================\n")

    # 1) リーグ打者成績 → league_batters_YEAR.csv
    run_cmd(["python", "export_stats.py", str(year), "batters"])

    # 2) リーグ投手成績 → league_pitchers_YEAR.csv
    run_cmd(["python", "export_stats.py", str(year), "pitchers"])

    # 3) league_xxx_YEAR.csv を TEAM ごとに分割 → 球団別CSV生成
    run_cmd(["python", "split_league_to_teams.py", str(year), "batters"])
    run_cmd(["python", "split_league_to_teams.py", str(year), "pitchers"])

    print(f"\n[INFO] YEAR {year} のスクレイピング＋分割処理が完了しました。\n")


def main():
    # 使い方:
    #   python batch_build_seasons.py
    #       → DEFAULT_YEARS の年度をまとめて処理
    #
    #   python batch_build_seasons.py 2013 2014 2015
    #       → 引数で渡した年度だけ処理
    args = sys.argv[1:]

    if args:
        years = [int(a) for a in args]
    else:
        years = DEFAULT_YEARS

    print("[INFO] batch_build_seasons.py START")
    print(f"[INFO] 対象年度: {years}")

    for year in years:
        build_for_year(year)

    print("\n[INFO] 全年度のScore再計算を実行します (python migrate_data.py)")
    run_cmd(["python", "migrate_data.py"])

    print("\n[INFO] batch_build_seasons.py FINISHED")


if __name__ == "__main__":
    main()
