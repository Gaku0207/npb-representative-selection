# # batter_selection.py

# from __future__ import annotations

# import logging
# import re

# import pandas as pd

# from score_utils import calculate_batter_score_v2

# logger = logging.getLogger(__name__)


# def _is_japanese_name(player: str) -> bool:
#     """
#     漢字 or ひらがな を 1 文字以上含んでいるかどうかで
#     「日本人っぽさ」を判定する簡易版フィルタ。

#     ※外国人選手は英字のみのことが多い前提。
#     """
#     if not isinstance(player, str):
#         return False
#     pattern = r"[一-龠ぁ-ん]"
#     return re.search(pattern, player) is not None


# def select_batters(league_df: pd.DataFrame) -> dict:
#     """
#     野手：スタメン9人＋ベンチ4人を選ぶ（Score v2 版）

#     前提:
#         league_df:
#             - Player, TEAM, OPS, AVG, HR, RBI, PA, Score などの列を含む
#             - league_loader から渡されるリーグ全体 DataFrame
#     戻り値:
#         {
#             "starters": DataFrame,
#             "bench": DataFrame,
#         }
#     """

#     df = league_df.copy()

#     # 基本的な列型を揃える
#     if "PA" in df.columns:
#         df["PA"] = pd.to_numeric(df["PA"], errors="coerce").fillna(0)
#     else:
#         df["PA"] = 0

#     # 1) 打席数フィルタ
#     before_rows = len(df)
#     df = df[df["PA"] >= 300]
#     after_rows = len(df)
#     logger.info(
#         f"select_batters: filtered by PA >= 300 ({before_rows} -> {after_rows} rows)"
#     )

#     # 2) 外国人除外（漢字・ひらがなを含まない選手を除く）
#     if "Player" in df.columns:
#         mask_jp = df["Player"].astype(str).apply(_is_japanese_name)
#         before_rows = len(df)
#         df = df[mask_jp]
#         after_rows = len(df)
#         logger.info(
#             f"select_batters: filtered non-Japanese names ({before_rows} -> {after_rows} rows)"
#         )
#     else:
#         logger.warning("select_batters: 'Player' 列が無いため外国人判定をスキップします。")

#     # 3) 同名重複の解消
#     if "Player" in df.columns:
#         before_rows = len(df)
#         df = df.drop_duplicates(subset=["Player"])
#         after_rows = len(df)
#         logger.info(
#             f"select_batters: drop_duplicates by Player ({before_rows} -> {after_rows} rows)"
#         )

#     # 4) Score v2 を計算
#     df = calculate_batter_score_v2(df)
#     logger.info("select_batters: Score v2 calculated.")

#     # 5) Score の降順で並べ替え
#     if "Score" in df.columns:
#         df = df.sort_values(by="Score", ascending=False)
#     else:
#         logger.warning("select_batters: 'Score' 列が無いため並べ替えをスキップします。")

#     # 6) スタメン9人＋ベンチ4人
#     starters = df.head(9)
#     bench = df.iloc[9:13]

#     logger.info(
#         f"select_batters: selected starters={len(starters)}, bench={len(bench)}"
#     )

#     return {
#         "starters": starters,
#         "bench": bench,
#     }
