# import os
# import sys
# import json
# import requests
# import pandas as pd

# from config import DATA_DIR, URLS_FILE

# # ==============================
# # チームコード → 内部ID（追加）
# # ==============================
# TEAM_CODE_MAP = {
#     # パ・リーグ 英語1文字
#     "L": "lions",       # Saitama Seibu Lions
#     "H": "hawks",       # Fukuoka SoftBank Hawks
#     "F": "fighters",    # Hokkaido Nippon-Ham Fighters
#     "B": "buffaloes",   # ORIX Buffaloes
#     "M": "marines",     # Chiba Lotte Marines
#     "E": "eagles",      # Tohoku Rakuten Golden Eagles

#     # セ・リーグ 英語1文字 / 2文字
#     "C": "carp",        # Hiroshima Toyo Carp
#     "D": "dragons",     # Chunichi Dragons
#     "T": "tigers",      # Hanshin Tigers
#     "G": "giants",      # Yomiuri Giants
#     "S": "swallows",    # Tokyo Yakult Swallows
#     "DB": "baystars",   # Yokohama DeNA BayStars

#     # 日本語1文字コード（将来日本語版から取るとき用）
#     "ソ": "hawks",
#     "西": "lions",
#     "日": "fighters",
#     "オ": "buffaloes",
#     "ロ": "marines",
#     "楽": "eagles",
#     "広": "carp",
#     "中": "dragons",
#     "神": "tigers",
#     "巨": "giants",
#     "ヤ": "swallows",
#     "デ": "baystars",
# }

# import re


# # ※修正ポイント：
# #   チームコードが無い場合は team=None を返すようにして、
# #   日本語ページなど既に TEAM が正しく入っているケースを壊さない。
# def split_player_and_team(raw_name: str):
#     """
#     'Suzuki, Seiya(C)' → ('Suzuki, Seiya', 'carp') に分解するヘルパー
#     コードが無い場合は (名前そのまま, None) を返す
#     """
#     if not isinstance(raw_name, str):
#         return raw_name, None

#     raw_name = raw_name.strip()

#     # 末尾の (..) を探す
#     m = re.search(r"\(([^)]+)\)$", raw_name)
#     if not m:
#         return raw_name, None

#     code = m.group(1).strip()  # 'C', 'L', 'DB', '広' など
#     name = raw_name[:m.start()].strip()

#     team = TEAM_CODE_MAP.get(code)
#     # マップに無いコードの場合は TEAM は None 扱い
#     return name, team


# # ==============================
# # チーム名マッピング（NPB公式 → 内部ID）
# # ==============================
# TEAM_NAME_MAP = {
#     # パ・リーグ
#     "ソフトバンク": "hawks",
#     "福岡ソフトバンク": "hawks",
#     "日本ハム": "fighters",
#     "北海道日本ハム": "fighters",
#     "ロッテ": "marines",
#     "千葉ロッテ": "marines",
#     "西武": "lions",
#     "埼玉西武": "lions",
#     "オリックス": "buffaloes",
#     "オリックス・バファローズ": "buffaloes",
#     "楽天": "eagles",
#     "東北楽天": "eagles",
#     "東北楽天ゴールデンイーグルス": "eagles",

#     # セ・リーグ
#     "巨人": "giants",
#     "読売": "giants",
#     "読売ジャイアンツ": "giants",
#     "阪神": "tigers",
#     "阪神タイガース": "tigers",
#     "中日": "dragons",
#     "中日ドラゴンズ": "dragons",
#     "ヤクルト": "swallows",
#     "東京ヤクルト": "swallows",
#     "DeNA": "baystars",
#     "ＤｅＮＡ": "baystars",
#     "横浜DeNA": "baystars",
#     "広島": "carp",
#     "広島東洋": "carp",
#     "広島東洋カープ": "carp",
# }


# def normalize_team_name(raw: str) -> str:
#     """NPB公式の球団表記を内部ID(hawks等)に変換"""
#     if pd.isna(raw):
#         return "UNKNOWN"
#     s = str(raw)
#     for key, team_id in TEAM_NAME_MAP.items():
#         if key in s:
#             return team_id
#     return "UNKNOWN"


# # ==============================
# # URL情報の取得
# # ==============================
# def load_source(year: int, kind: str) -> str:
#     """urls.json から year/kind のソース文字列を取得"""
#     year_str = str(year)

#     with open(URLS_FILE, "r", encoding="utf-8") as f:
#         url_map = json.load(f)

#     if year_str not in url_map:
#         print(f"[ERROR] URL設定がありません: {year_str}")
#         sys.exit(1)

#     year_info = url_map[year_str]
#     if kind not in year_info:
#         print(f"[ERROR] URL設定がありません: {year_str} / {kind}")
#         sys.exit(1)

#     src = year_info[kind]
#     print(f"[INFO] Source: {src}")
#     return src


# # ==============================
# # データ取得（URL or ローカルCSV）
# # ==============================
# def load_table_from_web(url: str) -> pd.DataFrame:
#     """HTTPでNPB公式HTMLを取得し、最初の成績テーブルをDataFrame化"""
#     resp = requests.get(url)
#     resp.raise_for_status()

#     tables = pd.read_html(resp.text)
#     if not tables:
#         raise ValueError("HTMLからテーブルを抽出できませんでした")

#     # ひとまず最初のテーブルを採用
#     df = tables[0]
#     print(f"[INFO] read_html: {len(tables)} tables, use tables[0] shape={df.shape}")
#     return df


# def load_table_from_csv(path: str) -> pd.DataFrame:
#     """ローカルCSVから読み込み"""
#     if not os.path.exists(path):
#         print(f"[ERROR] ローカルCSVが存在しません: {path}")
#         sys.exit(1)
#     df = pd.read_csv(path)
#     print(f"[INFO] ローカルCSV読み込み: {path} shape={df.shape}")
#     return df


# def load_raw_table(year: int, kind: str) -> pd.DataFrame:
#     """urls.jsonの値がURLならスクレイピング、パスならローカルCSVとして読む"""
#     src = load_source(year, kind)

#     if src.startswith("http://") or src.startswith("https://"):
#         return load_table_from_web(src)
#     else:
#         return load_table_from_csv(src)


# # ==============================
# # 列名整形：打者
# # ==============================
# def clean_batter_df(df_raw: pd.DataFrame, year: int) -> pd.DataFrame:
#     df = df_raw.copy()

#     # 列名を文字列化
#     df.columns = [str(c) for c in df.columns]

#     col_map = {}
#     for col in df.columns:
#         name = col

#         # ★修正：英語 "Player" も PLAYER と認識する
#         if (
#             "選手" in name
#             or "打者" in name
#             or "氏名" in name
#             or "Player" in name
#             or name.upper() == "PLAYER"
#         ):
#             col_map[col] = "PLAYER"
#         elif "球団" in name or "チーム" in name:
#             col_map[col] = "TEAM"
#         # ★修正：AVG/OBP/SLG を英語カラム名でも拾う
#         elif "打率" in name or "AVG" in name.upper():
#             col_map[col] = "AVG"
#         elif "出塁率" in name or "OBP" in name.upper():
#             col_map[col] = "OBP"
#         elif "長打率" in name or "SLG" in name.upper():
#             col_map[col] = "SLG"
#         elif "OPS" in name.upper():
#             col_map[col] = "OPS"
#         elif ("本塁" in name) or ("HR" in name.upper()):
#             col_map[col] = "HR"
#         elif ("打点" in name) or ("RBI" in name.upper()):
#             col_map[col] = "RBI"
#         elif "安打" in name or name.upper() == "H":
#             col_map[col] = "H"
#         elif "打席" in name or name.upper() == "PA":
#             col_map[col] = "PA"
#         elif "盗塁" in name or name.upper() == "SB":
#             col_map[col] = "SB"
#         elif "四球" in name or "与四球" in name or name.upper() == "BB":
#             col_map[col] = "BB"
#         elif "三振" in name or name.upper() == "SO":
#             col_map[col] = "SO"

#     df = df.rename(columns=col_map)

#     # 必須列を確保（なければ作る）
#     for c in ["PLAYER", "TEAM", "AVG", "OBP", "SLG", "OPS", "HR", "RBI", "H", "PA", "SB", "BB", "SO"]:
#         if c not in df.columns:
#             # PLAYER は文字列、それ以外は数値扱いにしたいが、
#             # ここでは一旦空文字/0.0で埋めて、あとで整形する。
#             if c == "PLAYER":
#                 df[c] = ""
#             else:
#                 df[c] = 0.0

#     # 日本語ページなどで TEAM 列がある場合はここで内部ID化
#     df["TEAM"] = df["TEAM"].apply(normalize_team_name)

#     # 数値列
#     num_cols = ["AVG", "OBP", "SLG", "OPS", "HR", "RBI", "H", "PA", "SB", "BB", "SO"]
#     for c in num_cols:
#         df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0.0)

#     # POSはまだ使わないので空欄で作成（将来用）
#     if "POS" not in df.columns:
#         df["POS"] = ""

#     # ★追加：PLAYER から (C) などのコードを抜き出して TEAM を補完
#     name_col = "PLAYER"
#     if name_col in df.columns:
#         names = []
#         team_codes = []
#         for v in df[name_col]:
#             name, team = split_player_and_team(v)
#             names.append(name)
#             team_codes.append(team)

#         df[name_col] = names

#         # team_codes の中に1つでも None 以外があれば TEAM を上書き補完
#         if any(t is not None for t in team_codes):
#             if "TEAM" not in df.columns:
#                 df["TEAM"] = ["UNKNOWN"] * len(df)
#             df["TEAM"] = [
#                 (t if t is not None else old)
#                 for t, old in zip(team_codes, df["TEAM"])
#             ]

#     # カラム順を揃える
#     df = df[["PLAYER", "TEAM", "POS", "AVG", "OBP", "SLG", "OPS", "HR", "RBI", "H", "PA", "SB", "BB", "SO"]]

#     print(f"[INFO] clean_batter_df({year}) → shape={df.shape}")
#     return df


# # ==============================
# # 列名整形：投手
# # ==============================
# def clean_pitcher_df(df_raw: pd.DataFrame, year: int) -> pd.DataFrame:
#     df = df_raw.copy()
#     df.columns = [str(c) for c in df.columns]

#     col_map = {}
#     for col in df.columns:
#         name = col

#         # ★修正：英語 "Player" も PLAYER と認識
#         if (
#             "投手" in name
#             or "氏名" in name
#             or "選手" in name
#             or "Player" in name
#             or name.upper() == "PLAYER"
#         ):
#             col_map[col] = "PLAYER"
#         elif "球団" in name or "チーム" in name:
#             col_map[col] = "TEAM"
#         elif name.upper() == "G" or "登板" in name:
#             col_map[col] = "G"
#         elif "先発" in name or name.upper() == "GS":
#             col_map[col] = "GS"
#         elif "投球回" in name or name.upper() == "IP":
#             col_map[col] = "IP"
#         elif "防御率" in name or name.upper() == "ERA":
#             col_map[col] = "ERA"
#         elif "安打" in name and "被" in name:
#             col_map[col] = "H"
#         elif "四球" in name or "与四球" in name or name.upper() == "BB":
#             col_map[col] = "BB"
#         elif "三振" in name or "奪三振" in name or name.upper() == "SO":
#             col_map[col] = "SO"
#         elif "セーブ" in name or name.upper() == "SV":
#             col_map[col] = "SV"
#         elif "ホールド" in name or "HLD" in name.upper():
#             col_map[col] = "HLD"
#         elif "WHIP" in name.upper():
#             col_map[col] = "WHIP"

#     df = df.rename(columns=col_map)

#     # 必須列を確保
#     for c in ["PLAYER", "TEAM", "G", "GS", "IP", "ERA", "H", "BB", "SO", "SV", "WHIP", "HLD"]:
#         if c not in df.columns:
#             if c in ("PLAYER", "TEAM"):
#                 df[c] = ""
#             else:
#                 df[c] = 0.0

#     # TEAM ID変換（日本語表記のとき用）
#     df["TEAM"] = df["TEAM"].apply(normalize_team_name)

#     # IPは「○○ 1/3」形式の可能性があるが、ここでは文字列のままCSVへ
#     # 数値列
#     num_cols = ["G", "GS", "ERA", "H", "BB", "SO", "SV", "WHIP", "HLD"]
#     for c in num_cols:
#         df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0.0)

#     # ★追加：PLAYER から (C) などのコードを抜き出して TEAM を補完
#     name_col = "PLAYER"
#     if name_col in df.columns:
#         names = []
#         team_codes = []
#         for v in df[name_col]:
#             name, team = split_player_and_team(v)
#             names.append(name)
#             team_codes.append(team)

#         df[name_col] = names

#         if any(t is not None for t in team_codes):
#             if "TEAM" not in df.columns:
#                 df["TEAM"] = ["UNKNOWN"] * len(df)
#             df["TEAM"] = [
#                 (t if t is not None else old)
#                 for t, old in zip(team_codes, df["TEAM"])
#             ]

#     print(f"[INFO] clean_pitcher_df({year}) → shape={df.shape}")
#     return df


# # ==============================
# # メイン処理
# # ==============================
# def main():
#     # 使い方: python export_stats.py <year> <batters|pitchers>
#     if len(sys.argv) != 3:
#         print("使い方: python export_stats.py <year> <batters|pitchers>")
#         sys.exit(1)

#     year = int(sys.argv[1])
#     kind = sys.argv[2]

#     if kind not in ("batters", "pitchers"):
#         print("kind には 'batters' または 'pitchers' を指定してください")
#         sys.exit(1)

#     df_raw = load_raw_table(year, kind)

#     if kind == "batters":
#         df = clean_batter_df(df_raw, year)
#         out_dir = os.path.join(DATA_DIR, "league", str(year))
#         os.makedirs(out_dir, exist_ok=True)
#         out_path = os.path.join(out_dir, f"league_batters_{year}.csv")
#     else:
#         df = clean_pitcher_df(df_raw, year)
#         out_dir = os.path.join(DATA_DIR, "league", str(year))
#         os.makedirs(out_dir, exist_ok=True)
#         out_path = os.path.join(out_dir, f"league_pitchers_{year}.csv")

#     df.to_csv(out_path, index=False, encoding="utf-8-sig")
#     print(f"[OK] 書き出し完了 → {out_path}")


# if __name__ == "__main__":
#     main()
