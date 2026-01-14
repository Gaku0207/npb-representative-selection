# # export_stats.py
# import os
# import json
# import sys
# import pandas as pd
# from config import URLS_FILE, DATA_DIR

# def load_urls():
#     if not os.path.exists(URLS_FILE):
#         raise FileNotFoundError(f"ERROR: {URLS_FILE} がありません。")
#     with open(URLS_FILE, "r", encoding="utf-8") as f:
#         return json.load(f)

# def ensure_dir(path):
#     os.makedirs(path, exist_ok=True)

# def export_league_csv(year: int, kind: str):
#     urls = load_urls()

#     if str(year) not in urls or kind not in urls[str(year)]:
#         print(f"[ERROR] URL設定がありません: {year} / {kind}")
#         return

#     source = urls[str(year)][kind]
#     print(f"[INFO] Source: {source}")

#     # --- ① WebではなくCSV読み込みに変更 ---
#     if not os.path.exists(source):
#         print(f"[ERROR] ローカルCSVが存在しません: {source}")
#         return

#     df = pd.read_csv(source)

#     # --- ② leagueフォルダへ保存 ---
#     output_dir = os.path.join(DATA_DIR, "league", str(year))
#     ensure_dir(output_dir)

#     filename = os.path.join(output_dir, f"league_{kind}_{year}.csv")
#     df.to_csv(filename, index=False, encoding="utf-8-sig")

#     print(f"[OK] league CSV 書き込み完了 → {filename}")

# if __name__ == "__main__":
#     if len(sys.argv) < 3:
#         print("使い方: python export_stats.py <year> <batters|pitchers>")
#         sys.exit(1)

#     year = int(sys.argv[1])
#     kind = sys.argv[2].lower()

#     export_league_csv(year, kind)
