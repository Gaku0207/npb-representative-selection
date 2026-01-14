# # batter_selection.py

# import logging
# from typing import Dict, List, Any

# import pandas as pd

# logger = logging.getLogger(__name__)
# if not logger.handlers:
#     handler = logging.StreamHandler()
#     formatter = logging.Formatter("[%(levelname)s] %(message)s")
#     handler.setFormatter(formatter)
#     logger.addHandler(handler)
#     logger.setLevel(logging.INFO)


# def select_batters(league_df: pd.DataFrame) -> Dict[str, List[Dict[str, Any]]]:
#     """
#     野手：スタメン9人+ベンチ4人を選ぶ（守備位置なし前提のシンプル版）

#     ・入力: league_loader.load_league_batters(year) で作られた DataFrame
#     ・出力: dict
#         {
#             "starters": [ {...}, {...}, ... ],  # 最大9件
#             "bench":    [ {...}, {...}, ... ]   # 最大4件
#         }

#     ※ CSV に「Position」列が無くても動くようにしている。
#       （テンプレート側では Position がなければ '-' 表示などで対応想定）
#     """

#     # そもそも DataFrame が無い / 空なら空リストで返す
#     if league_df is None or league_df.empty:
#         logger.warning("select_batters: input DataFrame is empty.")
#         return {
#             "starters": [],
#             "bench": []
#         }

#     df = league_df.copy()

#     # 最低限必要なカラム（Position は含めない）
#     required_cols = ["Player", "TEAM", "AVG", "HR", "RBI", "OPS", "Score"]

#     missing = [c for c in required_cols if c not in df.columns]
#     if missing:
#         # ここはハッキリエラーにして原因を見やすくする
#         msg = f"select_batters: required columns missing: {missing}"
#         logger.error(msg)
#         raise KeyError(msg)

#     # スコア列を float 化（念のため）
#     df["Score"] = pd.to_numeric(df["Score"], errors="coerce").fillna(0.0)

#     # 打席数によるフィルタ（あれば使う／無ければスキップ）
#     pa_col = None
#     for cand in ["PA", "TPA", "G_PA"]:
#         if cand in df.columns:
#             pa_col = cand
#             break

#     if pa_col is not None:
#         df[pa_col] = pd.to_numeric(df[pa_col], errors="coerce").fillna(0)
#         # 例: 30打席未満は除外（必要なら値は調整）
#         before = len(df)
#         df = df[df[pa_col] >= 30]
#         logger.info(
#             f"select_batters: filtered by {pa_col} >= 30 "
#             f"({before} -> {len(df)} rows)"
#         )
#     else:
#         logger.info("select_batters: PA column not found -> no PA filter.")

#     # OPS を数値化しておく
#     df["OPS"] = pd.to_numeric(df["OPS"], errors="coerce").fillna(0.0)

#     # Score > 0 のみに絞る（全部 0 ならそのまま全選手対象でも良いが、とりあえず絞る）
#     before = len(df)
#     df = df[df["Score"] > 0]
#     logger.info(
#         f"select_batters: filtered by Score > 0 "
#         f"({before} -> {len(df)} rows)"
#     )

#     if df.empty:
#         logger.warning("select_batters: no players after filtering.")
#         return {
#             "starters": [],
#             "bench": []
#         }

#     # OPS 降順 → Score 降順 でソート
#     df = df.sort_values(["OPS", "Score"], ascending=[False, False]).reset_index(drop=True)

#     # スタメン9人＋ベンチ4人を抜き出す
#     starters_df = df.head(9)
#     bench_df = df.iloc[9:13]

#     logger.info(
#         "select_batters: selected starters=%d, bench=%d",
#         len(starters_df),
#         len(bench_df),
#     )

#     # dictリスト形式で返す（Position 列があればそのままついてくる／無ければ無い）
#     starters = starters_df.to_dict(orient="records")
#     bench = bench_df.to_dict(orient="records")

#     return {
#         "starters": starters,
#         "bench": bench,
#     }
