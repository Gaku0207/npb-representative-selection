# # pitcher_selection.py

# def select_pitchers(league_df):
#     """
#     投手：先発5・中継ぎ4・抑え1・ベンチ1 を選ぶ
#     ※ GS（先発試合数）列が無い前提の簡易版ロジック
#     """

#     result = {
#         "SP": None,    # DataFrame（5人）
#         "RP": None,    # DataFrame（4人）
#         "CL": None,    # Series（1人）
#         "bench": None  # Series or None（1人）
#     }

#     # 元の DataFrame を壊さないようにコピー
#     df = league_df.copy()

#     # 投手名の列名を決定（"Pitcher" があればそちらを優先）
#     name_col = "Pitcher" if "Pitcher" in df.columns else "Player"

#     # IP がある場合は「IP > 0」の投手だけに絞る（完全な控え投手を除外）
#     if "IP" in df.columns:
#         df = df[df["IP"].fillna(0) > 0]

#     # 1) 先発候補：IP の多い順に 5 人
#     if "IP" in df.columns:
#         sp = df.sort_values("IP", ascending=False).head(5)
#     else:
#         # 念のため IP が無い場合は Score 順で 5 人
#         sp = df.sort_values("Score", ascending=False).head(5)

#     # 2) 抑え候補：SV が多い投手を優先
#     cl = None
#     if "SV" in df.columns:
#         sv_sorted = df.sort_values("SV", ascending=False)
#         for _, row in sv_sorted.iterrows():
#             # SV が 1 以上の投手を探す
#             if row.get("SV", 0) > 0:
#                 cl = row
#                 break

#     # SV 列が無い、もしくは全員 SV 0 の場合は
#     # Score が一番高い投手を抑えにする
#     if cl is None:
#         cl = df.sort_values("Score", ascending=False).iloc[0]

#     # すでに選ばれた投手名をセットに入れておく
#     used_names = set(sp[name_col])
#     used_names.add(cl[name_col])

#     # 3) 中継ぎ候補：SP と CL 以外から Score の高い順に 4 人
#     rp_pool = df[~df[name_col].isin(used_names)]
#     rp = rp_pool.sort_values("Score", ascending=False).head(4)

#     # 中継ぎとして選ばれた選手も used に追加
#     used_names.update(rp[name_col])

#     # 4) ベンチ候補：残りの中から Score の高い順に 1 人
#     bench_pool = df[~df[name_col].isin(used_names)]
#     if len(bench_pool) > 0:
#         bench = bench_pool.sort_values("Score", ascending=False).iloc[0]
#     else:
#         bench = None

#     # 結果を詰めて返す
#     result["SP"] = sp
#     result["RP"] = rp
#     result["CL"] = cl
#     result["bench"] = bench

#     return result
