# import os
# import pandas as pd
# import requests
# from bs4 import BeautifulSoup

# # ===========================================================
# #  設定
# # ==========================================================

# DATA_DIR = "data/teams"

# # NPB公式 打者・投手 成績ページURL (球団コード → URL末尾)
# TEAM_CODES = {
#     "swallows": "s",
#     "hawks": "h",
#     "lions": "l",
#     "fighters": "f",
#     "marines": "m",
#     "buffaloes": "b",
#     "eagles": "e",
#     "giants": "g",
#     "tigers": "t",
#     "dragons": "d",
#     "baystars": "y",
#     "carp": "c",
# }

# BASE_BATTER_URL = "https://npb.jp/bis/{year}/stats/idb1_{team}.html"
# BASE_PITCHER_URL = "https://npb.jp/bis/{year}/stats/idp1_{team}.html"


# # ===========================================================
# # 🔧 ユーティリティ
# # ==========================================================

# def normalize(col: str) -> str:
#     """全角・半角スペース削除して比較しやすくする"""
#     return str(col).replace(" ", "").replace("\u3000", "")


# def fetch_table(url: str):
#     """ページから table を強制的に取得（read_htmlが失敗する対策付き）"""
#     print(f"[INFO] Fetching table from: {url}")

#     try:
#         tables = pd.read_html(url, header=1)
#         if tables:
#             return tables[0]
#     except:
#         print("[WARN] read_html failed; using BeautifulSoup...")

#     html = requests.get(url).text
#     soup = BeautifulSoup(html, "html.parser")
#     table = soup.find("table")

#     if table is None:
#         raise RuntimeError("[ERROR] Table not found on page.")

#     return pd.read_html(str(table), header=1)[0]


# # ===========================================================
# # 🦇 打者データ加工
# # ==========================================================

# BATTER_COL_MAP = {
#     "選手": "Player",
#     "選手名": "Player",
#     "試合": "G",
#     "打席": "PA",
#     "打数": "AB",
#     "得点": "R",
#     "安打": "H",
#     "二塁打": "2B",
#     "三塁打": "3B",
#     "本塁打": "HR",
#     "塁打": "TB",
#     "打点": "RBI",
#     "盗塁": "SB",
#     "盗塁刺": "CS",
#     "犠打": "SH",
#     "犠飛": "SF",
#     "四球": "BB",
#     "敬遠": "IBB",
#     "死球": "HP",
#     "三振": "SO",
#     "併殺打": "GDP",
#     "打率": "AVG",
#     "長打率": "SLG",
#     "出塁率": "OBP",
#     "OPS": "OPS"
# }

# BATTER_ORDER = [
#     "Player", "G", "PA", "AB", "R", "H", "2B", "3B", "HR", "TB", "RBI", "SB", "CS",
#     "SH", "SF", "BB", "IBB", "HP", "SO", "GDP", "AVG", "SLG", "OBP", "OPS",
#     "TEAM", "Score"
# ]


# def process_batter(df: pd.DataFrame, team):
#     df.columns = [str(c) for c in df.columns]

#     # ランキング番号列削除
#     if "Unnamed" in df.columns[0] or "順位" in df.columns[0]:
#         df = df.drop(columns=[df.columns[0]])

#     rename_dict = {}
#     for col in df.columns:
#         norm = normalize(col)
#         for jp, en in BATTER_COL_MAP.items():
#             if normalize(jp) == norm:
#                 rename_dict[col] = en

#     df = df.rename(columns=rename_dict)

#     # Player列補正
#     if "Player" not in df.columns:
#         player_like = [c for c in df.columns if "選" in c]
#         if player_like:
#             df = df.rename(columns={player_like[0]: "Player"})
#         else:
#             raise RuntimeError("[ERROR] Player column not found.")

#     df = df[~df["Player"].astype(str).str.contains("計", na=False)]

#     # 欠損列補完
#     for col in BATTER_ORDER:
#         if col not in df.columns:
#             df[col] = 0.0 if col in ["AVG", "OBP", "SLG", "OPS", "Score"] else ""

#     df = df[BATTER_ORDER[:-2]]  # TEAM Score除く

#     # 数値変換
#     for col in df.columns:
#         if col != "Player":
#             df[col] = pd.to_numeric(df[col], errors="ignore")

#     # OPS補完
#     if (df["OPS"] == 0).sum() > 0:
#         df["OPS"] = (pd.to_numeric(df.get("OBP", 0), errors="coerce") +
#                      pd.to_numeric(df.get("SLG", 0), errors="coerce"))

#     df["TEAM"] = team
#     df["Score"] = 0.0
#     return df[BATTER_ORDER]


# # ===========================================================
# # ⚾ 投手データ加工
# # ==========================================================

# PITCHER_COL_MAP = {
#     "選手": "Player",
#     "試合": "G",
#     "勝": "W",
#     "敗": "L",
#     "セーブ": "SV",
#     "ホールド": "HLD",
#     "勝率": "WPCT",
#     "投球回": "IP",
#     "失点": "R",
#     "自責点": "ER",
#     "防御率": "ERA",
#     "三振": "SO",
#     "四球": "BB",
#     "安打": "H",
#     "本塁打": "HR"
# }

# PITCHER_ORDER = [
#     "Player", "G", "IP", "ERA", "W", "L", "SO", "BB", "H", "HR", "SV", "HLD",
#     "TEAM", "Score"
# ]

# def process_pitcher(df: pd.DataFrame, team):
#     original_columns = list(df.columns)
#     normalized_columns = [normalize(c) for c in df.columns]

#     rename_dict = {}
#     found_player = False

#     for orig, norm in zip(original_columns, normalized_columns):

#         # === Player列判定ロジック強化 ===
#         if (
#             "選手" in norm
#             or ("選" in norm and "手" in norm)
#             or norm.startswith("投手")  # ← new!!
#             or norm == "投手"          # ← new!!
#             or "投" in norm and "手" in norm  # ← new!!
#         ):
#             rename_dict[orig] = "Player"
#             found_player = True
#             continue

#         # === その他列名対応 ===
#         for jp, en in PITCHER_COL_MAP.items():
#             if normalize(jp) == norm:
#                 rename_dict[orig] = en
#                 break

#     df = df.rename(columns=rename_dict)

#     if not found_player:
#         raise RuntimeError(f"[ERROR] Player column missing. Original columns: {original_columns}")

#     # 合計行削除（チーム合計など）
#     df = df[~df["Player"].astype(str).str.contains("計|合計", na=False)]

#     # 必須列が無い場合は追加
#     for col in PITCHER_ORDER:
#         if col not in df.columns:
#             df[col] = 0

#     # 数値変換
#     for col in df.columns:
#         if col != "Player":
#             df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

#     # TEAM と Score を追加
#     df["TEAM"] = team
#     df["Score"] = 0.0

#     return df[PITCHER_ORDER]




# # ===========================================================
# # 🚀 実行処理
# # ==========================================================

# def scrape_team(year: int, team: str):
#     print(f"\n========== {team.upper()} ({year}) ==========")

#     os.makedirs(f"{DATA_DIR}/{team}", exist_ok=True)

#     # 打者
#     url_bat = BASE_BATTER_URL.format(year=year, team=TEAM_CODES[team])
#     df_bat = fetch_table(url_bat)
#     df_bat = process_batter(df_bat, team)
#     df_bat.to_csv(f"{DATA_DIR}/{team}/{team}_{year}_batters.csv", index=False, encoding="utf-8-sig")
#     print(f"[OK] Saved batter CSV → {team}_{year}_batters.csv")

#     # 投手
#     url_pit = BASE_PITCHER_URL.format(year=year, team=TEAM_CODES[team])
#     df_pit = fetch_table(url_pit)
#     df_pit = process_pitcher(df_pit, team)
#     df_pit.to_csv(f"{DATA_DIR}/{team}/{team}_{year}_pitchers.csv", index=False, encoding="utf-8-sig")
#     print(f"[OK] Saved pitcher CSV → {team}_{year}_pitchers.csv")


# if __name__ == "__main__":
#     # 必要な年度＋球団をここで指定
#     YEARS = [2022]
#     TARGET_TEAMS = ["swallows"]  # →必要に応じて増やす: ["swallows","giants","tigers",...]

#     for year in YEARS:
#         for team in TARGET_TEAMS:
#             scrape_team(year, team)
