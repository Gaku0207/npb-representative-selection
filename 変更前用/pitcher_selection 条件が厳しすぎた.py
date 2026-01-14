# import pandas as pd
# from score_utils import calculate_pitcher_score
# from config import (
#     PITCHER_NUM_SP,
#     PITCHER_NUM_RP,
#     PITCHER_NUM_CL,
#     PITCHER_NUM_BENCH,
#     MIN_IP_SP,
#     MIN_IP_RP,
#     MIN_IP_CL,
# )


# def select_pitchers(league_df: pd.DataFrame) -> dict:
#     """
#     リーグ投手から代表投手を選出する（v1.1暫定版）

#     戻り値のキーはテンプレートと合わせて
#     "SP" / "RP" / "CL" / "bench" / "meta"
#     にしている。
#     """

#     # スコア計算
#     df = calculate_pitcher_score(league_df.copy())

#     # IP が 0 以下の投手は候補外
#     df = df[df["IP"] > 0].copy()
#     if df.empty:
#         return {
#             "SP": pd.DataFrame(),
#             "RP": pd.DataFrame(),
#             "CL": None,
#             "bench": None,
#             "meta": {"warning": "No eligible pitchers"},
#         }

#     # --------------------------------------------------
#     # 役割分類用の候補セットを作成
#     # --------------------------------------------------
#     # クローザー候補：セーブ数優先
#     closers_cand = df[df["SV"] >= 20].copy()

#     # 先発候補：GS/G >= 0.5
#     gs_div_g = df["GS"] / df["G"].replace(0, 1)
#     starters_cand = df[gs_div_g >= 0.5].copy()

#     # 中継ぎ候補：上記以外
#     relievers_cand = df.drop(starters_cand.index.union(closers_cand.index)).copy()

#     # IP 基準を適用
#     closers_cand = closers_cand[closers_cand["IP"] >= MIN_IP_CL]
#     starters_cand = starters_cand[starters_cand["IP"] >= MIN_IP_SP]
#     relievers_cand = relievers_cand[relievers_cand["IP"] >= MIN_IP_RP]

#     used_names = set()  # 既に選出済みの Pitcher 名を管理

#     # --------------------------------------------------
#     # CL（抑え） 1名
#     # --------------------------------------------------
#     if not closers_cand.empty:
#         cl_row = (
#             closers_cand.sort_values(
#                 ["SV", "Score"], ascending=False
#             ).iloc[0]
#         )
#         CL = cl_row.to_dict()
#         used_names.add(CL["Pitcher"])
#     else:
#         CL = None

#     # --------------------------------------------------
#     # SP（先発） PITCHER_NUM_SP 名
#     # --------------------------------------------------
#     if starters_cand.empty:
#         SP = pd.DataFrame()
#     else:
#         sp_df = starters_cand.sort_values(
#             ["Score", "IP", "SO"], ascending=False
#         ).head(PITCHER_NUM_SP)
#         SP = sp_df.reset_index(drop=True)
#         used_names.update(SP["Pitcher"].tolist())

#     # --------------------------------------------------
#     # RP（中継ぎ） PITCHER_NUM_RP 名
#     # --------------------------------------------------
#     # 先に使った投手を除外してから選ぶ ※列名は "Pitcher"
#     rp_source = relievers_cand[
#         ~relievers_cand["Pitcher"].isin(used_names)
#     ].copy()

#     if rp_source.empty:
#         RP = pd.DataFrame()
#     else:
#         rp_df = rp_source.sort_values(
#             ["Score", "IP"], ascending=False
#         ).head(PITCHER_NUM_RP)
#         RP = rp_df.reset_index(drop=True)
#         used_names.update(RP["Pitcher"].tolist())

#     # --------------------------------------------------
#     # bench 投手 1名（残りから Score 上位）
#     # --------------------------------------------------
#     bench_source = df[~df["Pitcher"].isin(used_names)].copy()
#     if bench_source.empty or PITCHER_NUM_BENCH <= 0:
#         bench_dict = None
#     else:
#         bench_row = bench_source.sort_values(
#             ["Score", "IP"], ascending=False
#         ).head(PITCHER_NUM_BENCH)
#         # 1人だけ dict で返す（テンプレート仕様に合わせて）
#         bench_dict = bench_row.iloc[0].to_dict()

#     # --------------------------------------------------
#     # 結果を返却
#     # --------------------------------------------------
#     return {
#         "SP": SP,
#         "RP": RP,
#         "CL": CL,
#         "bench": bench_dict,
#         "meta": {
#             "total_candidates": len(df),
#             "selected": len(SP) + len(RP)
#                         + (1 if CL else 0)
#                         + (1 if bench_dict else 0),
#         },
#     }
