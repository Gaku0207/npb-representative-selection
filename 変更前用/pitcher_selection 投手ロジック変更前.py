# # pitcher_selection.py
# #
# # NPB代表選出システム用 投手選出ロジック（シンプル安定版）

# from __future__ import annotations

# from typing import Dict, Any

# import pandas as pd
# import config

# # config に無ければデフォルト値を使う
# NUM_SP = getattr(config, "NUM_SP", 5)        # 先発5人
# NUM_RP = getattr(config, "NUM_RP", 4)        # 中継ぎ4人
# NUM_P_BENCH = getattr(config, "NUM_P_BENCH", 1)  # ベンチ1人（今は1固定）
# # CL は1人想定なので定数は不要


# def _safe_head(df: pd.DataFrame, n: int) -> pd.DataFrame:
#     """行数が少なくてもエラーにならない head."""
#     if df.empty:
#         return df
#     return df.head(min(n, len(df)))


# def select_pitchers(league_df: pd.DataFrame) -> Dict[str, Any]:
#     """
#     リーグ投手 DataFrame から代表投手を選出する。

#     ロジック（暫定版）：

#       1. Score 降順でソートした DataFrame を作る
#       2. 抑え(CL)
#          - SV 列があれば SV 降順＋Score 降順で 1人
#          - SV が無い or 全員 SV=0 の場合は Score トップ 1人
#       3. 先発(SP)
#          - 残りから IP 降順＋Score 降順で NUM_SP 人
#          - IP 列が無い場合は Score 降順で NUM_SP 人
#       4. 中継ぎ(RP)
#          - 残りから Score 降順で NUM_RP 人
#       5. ベンチ
#          - 残りから Score トップ 1人（いなければ None）
#     """
#     result: Dict[str, Any] = {
#         "SP": pd.DataFrame(),
#         "RP": pd.DataFrame(),
#         "CL": None,
#         "bench": None,
#     }

#     if league_df is None or league_df.empty:
#         # データが無い年度は全部空のまま返す
#         return result

#     # Score 降順で基本ソート
#     df = league_df.sort_values("Score", ascending=False).reset_index(drop=True)

#     # --------------------------------------------------
#     # 1) 抑え(CL) を選ぶ
#     # --------------------------------------------------
#     if "SV" in df.columns and df["SV"].max() > 0:
#         # セーブ数が1つ以上あるなら、それを優先して抑え候補を選ぶ
#         df_cl = df.sort_values(["SV", "Score"], ascending=[False, False])
#         cl_row = df_cl.iloc[0]
#     else:
#         # SV情報が無い or 全員SV=0 → Scoreトップを抑えにする
#         cl_row = df.iloc[0]

#     result["CL"] = cl_row

#     # 選ばれた行を除外
#     remaining = df.drop(cl_row.name)

#     # --------------------------------------------------
#     # 2) 先発(SP) を選ぶ
#     # --------------------------------------------------
#     if not remaining.empty:
#         if "IP" in remaining.columns:
#             sp_candidates = remaining.sort_values(["IP", "Score"], ascending=[False, False])
#         else:
#             sp_candidates = remaining.sort_values("Score", ascending=False)

#         sp_df = _safe_head(sp_candidates, NUM_SP)
#         result["SP"] = sp_df
#         remaining = remaining.drop(sp_df.index, errors="ignore")

#     # --------------------------------------------------
#     # 3) 中継ぎ(RP) を選ぶ
#     # --------------------------------------------------
#     if not remaining.empty:
#         rp_candidates = remaining.sort_values("Score", ascending=False)
#         rp_df = _safe_head(rp_candidates, NUM_RP)
#         result["RP"] = rp_df
#         remaining = remaining.drop(rp_df.index, errors="ignore")

#     # --------------------------------------------------
#     # 4) ベンチ投手
#     # --------------------------------------------------
#     if not remaining.empty and NUM_P_BENCH > 0:
#         bench_row = remaining.sort_values("Score", ascending=False).iloc[0]
#         result["bench"] = bench_row

#     return result
