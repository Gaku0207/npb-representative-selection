# import requests
# import pandas as pd

# # SoftBank pitchers stats URL (English version)
# URL_SOFTBANK_PITCHERS = "https://npb.jp/bis/eng/2025/stats/idp1_h.html"


# def fetch_softbank_pitchers():
#     """SoftBank pitchers stats (English page) を DataFrame で取得"""

#     response = requests.get(URL_SOFTBANK_PITCHERS)
#     response.raise_for_status()
#     html = response.text

#     # 2行目をヘッダーとして扱う
#     tables = pd.read_html(html, header=1)
#     df = tables[0]

#     return df


# def add_score_and_rank(df):
#     """
#     投手スコア列を追加し、スコアの高い順に並び替えた DataFrame を返す
#     スコアは簡易版（あとで調整してOK）
#     """

#     # 数値に変換したい列
#     num_cols = ["ERA", "IP", "SO", "H", "BB"]

#     for col in num_cols:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce")
#         else:
#             # 想定している列が無かった場合の保険
#             df[col] = pd.NA

#     # WHIP 列が無ければ自分で計算しても良いが、
#     # 今回のスコアでは IP / SO / ERA / H / BB を使うことにする

#     # シンプルなスコア例（あとで自由に調整OK）
# # WHIP計算（この行はあなたのコードに既にあります）
#     df["WHIP"] = (df["H"] + df["BB"]) / df["IP"]

#     # ★ここから追加（この7行を追加）
#     df["Score"] = (
#         df["IP"] * 3.0
#         - df["ERA"] * 40
#         - df["WHIP"] * 50
#         + df["SO"] * 1.2
#         - df["BB"] * 1.5
#         - df["H"] * 0.8
#     )

#     # ★並べ替えを Score 基準に変更
#    # ★並べ替えを Score 基準に変更
#     df_sorted = df.sort_values("Score", ascending=False)

#     return df_sorted



# def show_top10(df_sorted):
#     """コンソール用：投手スコア TOP10 を表示"""

#     top10 = df_sorted.head(10)

#     print("=== SoftBank pitchers Score TOP10 ===")
#     for rank, (_, row) in enumerate(top10.iterrows(), start=1):
#         if "Pitcher" in row.index:
#             name = row["Pitcher"]
#         else:
#             name = row.get("Player", "Unknown")

#         era = row.get("ERA", "")
#         ip = row.get("IP", "")
#         so = row.get("SO", "")
#         h = row.get("H", "")
#         bb = row.get("BB", "")
#         score = row["Score"]

#         print(
#             f"{rank}位  {name}  ERA:{era}  IP:{ip}  SO:{so}  H:{h}  BB:{bb}  Score:{score:.1f}"
#         )

# if __name__ == "__main__":
#     # 単体テスト用：まずはここだけ実行してみる
#     df = fetch_softbank_pitchers()
#     df_sorted = add_score_and_rank(df)
#     show_top10(df_sorted)

