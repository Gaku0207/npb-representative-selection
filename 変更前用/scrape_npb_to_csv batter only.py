# import os
# import pandas as pd

# # 2022年スワローズ打者成績 NPB公式URL
# SWALLOWS_2022_BATTERS_URL = "https://npb.jp/bis/2022/stats/idb1_s.html"


# def _normalize_jp(s: str) -> str:
#     """
#     日本語カラム名の空白（半角・全角）を全部取って比較しやすくする。
#     例: '選 手' '選　手' → '選手'
#     """
#     if s is None:
#         return ""
#     # 半角スペースと全角スペースを削除
#     return str(s).replace(" ", "").replace("\u3000", "")


# def scrape_swallows_2022_batters(url: str = SWALLOWS_2022_BATTERS_URL) -> None:
#     """
#     2022年スワローズ打者成績ページから table を取得して、
#     プロジェクト用の CSV フォーマットに整形して保存する。
#     """
#     print(f"[INFO] Fetching table from: {url}")

#     # header=1 → 2行目をヘッダーとして読み込む（1行目は * 左打 + 左右打 の説明行）
#     tables = pd.read_html(url, header=1)
#     if not tables:
#         raise RuntimeError("[ERROR] ページ内にテーブルが見つかりませんでした。")

#     df = tables[0]
#     print(f"[INFO] Raw table shape: {df.shape}")
#     print(f"[INFO] Raw columns (after header=1): {list(df.columns)}")

#     # 列名を文字列に統一
#     df.columns = [str(c) for c in df.columns]

#     # 1列目が Unnamed や 「順位」っぽい場合はランキング列なので削除
#     first_col = df.columns[0]
#     if "Unnamed" in first_col or "順位" in first_col:
#         print(f"[INFO] Drop rank column: {first_col}")
#         df = df.drop(columns=[first_col])

#     # 再度列名取得
#     df.columns = [str(c) for c in df.columns]
#     print(f"[INFO] Columns after dropping rank col (if any): {list(df.columns)}")

#     # 日本語列名 → 英語列名マッピング（キーは空白なしで比較）
#     col_map = {
#         "選手名": "Player",
#         "選手": "Player",
#         "試合": "G",
#         "打席": "PA",
#         "打数": "AB",
#         "得点": "R",
#         "安打": "H",
#         "二塁打": "2B",
#         "三塁打": "3B",
#         "本塁打": "HR",
#         "塁打": "TB",
#         "打点": "RBI",
#         "盗塁": "SB",
#         "盗塁刺": "CS",
#         "犠打": "SH",
#         "犠飛": "SF",
#         "四球": "BB",
#         "敬遠": "IBB",
#         "死球": "HP",
#         "三振": "SO",
#         "併殺打": "GDP",
#         "打率": "AVG",
#         "長打率": "SLG",
#         "出塁率": "OBP",
#         "OPS": "OPS",
#     }

#     rename_dict: dict[str, str] = {}
#     # いまの列名を空白除去版にした辞書を作る
#     normalized_cols = {_normalize_jp(col): col for col in df.columns}

#     for jp_name, en_name in col_map.items():
#         key = _normalize_jp(jp_name)
#         # 「選手」「選手名」などを空白抜きで比較
#         for norm_col, original_col in normalized_cols.items():
#             if key == norm_col:
#                 rename_dict[original_col] = en_name
#                 break

#     df = df.rename(columns=rename_dict)
#     print(f"[INFO] Columns after rename mapping: {list(df.columns)}")

#     # まだ Player が無い場合は、「選 を含み 手 を含む」列を Player とみなす
#     if "Player" not in df.columns:
#         candidate_cols = [
#             c for c in df.columns
#             if ("選" in c and "手" in c)
#         ]
#         if candidate_cols:
#             print(f"[WARN] Force treating '{candidate_cols[0]}' as Player.")
#             df = df.rename(columns={candidate_cols[0]: "Player"})

#     if "Player" not in df.columns:
#         raise RuntimeError("[ERROR] Player 列を特定できませんでした。")

#     # 合計行（計・チーム計など）があれば落とす
#     df = df[~df["Player"].astype(str).str.contains("計", na=False)]

#     # プロジェクトで使いそうな列をそろえる
#     needed_cols = [
#         "Player", "G", "PA", "AB", "R", "H", "2B", "3B", "HR", "TB",
#         "RBI", "SB", "CS", "SH", "SF", "BB", "IBB", "HP", "SO", "GDP",
#         "AVG", "SLG", "OBP", "OPS",
#     ]

#     # 無い列は 0 or 0.0 で追加
#     for col in needed_cols:
#         if col not in df.columns:
#             if col in ("AVG", "SLG", "OBP", "OPS"):
#                 df[col] = 0.0
#             else:
#                 df[col] = 0

#     # 列の順番をそろえる
#     df = df[needed_cols]

#     # 数値系を numeric に変換
#     num_cols = [c for c in needed_cols if c != "Player"]
#     for col in num_cols:
#         df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

#     # チーム列/Score列を追加
#     df["TEAM"] = "swallows"
#     df["Score"] = 0.0

#     print(f"[INFO] Normalized table shape: {df.shape}")
#     print(f"[INFO] Normalized columns: {list(df.columns)}")

#     # 保存先
#     out_dir = os.path.join("data", "teams", "swallows")
#     os.makedirs(out_dir, exist_ok=True)
#     out_path = os.path.join(out_dir, "swallows_2022_batters.csv")

#     df.to_csv(out_path, index=False, encoding="utf-8-sig")
#     print(f"[OK] Saved CSV: {out_path}")


# if __name__ == "__main__":
#     scrape_swallows_2022_batters()
