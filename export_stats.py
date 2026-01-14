import os
import sys
import json
import re
import requests
import pandas as pd

from config import DATA_DIR, URLS_FILE

# ============================================
# チームコード → 内部ID
# 2019英語ページの "(D)", "(G)" などを読む用
# ============================================
TEAM_CODE_MAP = {
    

    "S": "swallows",
    "G": "giants",
    "DB": "baystars",
    "T": "tigers",
    "C": "carp",
    "D": "dragons",
    "H": "hawks",
    "L": "lions",
    "M": "marines",
    "F": "fighters",
    "E": "eagles",
    "B": "buffaloes",

   
    # 日本語1文字コード（日本語ページ用の将来拡張）
    "ソ": "hawks",
    "西": "lions",
    "日": "fighters",
    "オ": "buffaloes",
    "ロ": "marines",
    "楽": "eagles",
    "広": "carp",
    "中": "dragons",
    "神": "tigers",
    "巨": "giants",
    "ヤ": "swallows",
    "デ": "baystars",
}

# ============================================
# 日本語の球団名 → 内部ID
# ============================================
TEAM_NAME_MAP = {
    # パ・リーグ
    "ソフトバンク": "hawks",
    "福岡ソフトバンク": "hawks",
    "日本ハム": "fighters",
    "北海道日本ハム": "fighters",
    "ロッテ": "marines",
    "千葉ロッテ": "marines",
    "西武": "lions",
    "埼玉西武": "lions",
    "オリックス": "buffaloes",
    "オリックス・バファローズ": "buffaloes",
    "楽天": "eagles",
    "東北楽天": "eagles",
    "東北楽天ゴールデンイーグルス": "eagles",

    # セ・リーグ
    "巨人": "giants",
    "読売": "giants",
    "読売ジャイアンツ": "giants",
    "阪神": "tigers",
    "阪神タイガース": "tigers",
    "中日": "dragons",
    "中日ドラゴンズ": "dragons",
    "ヤクルト": "swallows",
    "東京ヤクルト": "swallows",
    "DeNA": "baystars",
    "ＤｅＮＡ": "baystars",
    "横浜DeNA": "baystars",
    "広島": "carp",
    "広島東洋": "carp",
    "広島東洋カープ": "carp",
}


def normalize_team_name(raw: str) -> str:
    """
    TEAM列に日本語の球団名や1文字コードが入っている場合に
    内部ID（hawks等）へ変換する。
    すでに内部IDならそのまま返す。
    """
    if pd.isna(raw):
        return "UNKNOWN"

    s = str(raw).strip()

    # すでに内部IDの場合（hawks等）
    if s in TEAM_CODE_MAP.values():
        return s

    # 日本語表記から変換
    for key, team_id in TEAM_NAME_MAP.items():
        if key in s:
            return team_id

    # 英字1〜2文字コード（L, D, DBなど）がそのまま入っている場合
    if s in TEAM_CODE_MAP:
        return TEAM_CODE_MAP[s]

    return "UNKNOWN"


# ============================================
# "Suzuki, Seiya (C)" → ("Suzuki, Seiya", "carp")
# ============================================
def split_player_and_team(raw_name: str):
    """
    例:
      'Suzuki, Seiya(C).335'        → ('Suzuki, Seiya', 'carp')
      'Sano, Keita(DB).328'         → ('Sano, Keita', 'baystars')
      'Chikamoto, Koji(T).271'      → ('Chikamoto, Koji', 'tigers')

    戻り値: (player_name, team_slug)
      team_slug は TEAM_CODE_MAP で定義している 'baystars', 'tigers' など。
      取得できなければ 'UNKNOWN'
    """
    
    if not isinstance(raw_name, str):
        return raw_name, "UNKNOWN"

    text = raw_name.strip()
    team = "UNKNOWN"

    # 文字列の中で「一番右側」の ( … ) を探す
    left = text.rfind("(")
    right = text.rfind(")")

    if left != -1 and right != -1 and right > left + 1:
        # 括弧の中身（チームコード）
        code = text[left + 1:right].strip()
        # 選手名部分は ( より前だけを使う。末尾の '.' や空白も削る
        name = text[:left].rstrip(" .").strip()

        code_upper = code.upper()

        if code_upper in TEAM_CODE_MAP:
            team = TEAM_CODE_MAP[code_upper]
        else:
            # DeNA の表記ゆれへの保険
            if code_upper in ("YB", "DE", "DNA"):
                team = TEAM_CODE_MAP.get("DB", "baystars")

        text = name

    return text, team

tests = [
    "Suzuki, Seiya(C)",
    "Yamada, Tetsuto(S)",
    "Akiyama, Shogo(L)",
    "Sano, Keita(DB)"
]

for t in tests:
    print(split_player_and_team(t))


# ============================================
# URL情報の取得
# ============================================
def load_source(year: int, kind: str) -> str:
    """urls.json から year/kind のソース文字列を取得"""
    year_str = str(year)

    with open(URLS_FILE, "r", encoding="utf-8") as f:
        url_map = json.load(f)

    if year_str not in url_map:
        print(f"[ERROR] URL設定がありません: {year_str}")
        sys.exit(1)

    year_info = url_map[year_str]
    if kind not in year_info:
        print(f"[ERROR] URL設定がありません: {year_str} / {kind}")
        sys.exit(1)

    src = year_info[kind]
    print(f"[INFO] Source: {src}")
    return src


# ============================================
# HTML / CSV 読み込み
# ============================================

def load_table_from_web(url: str) -> pd.DataFrame:
    """
    NPB公式サイト(英語版/日本語版)からHTMLテーブルを取得する。
    tables[0] 固定ではなく、「Player / Pitcher を含むテーブル」を優先して選ぶ。
    見つからない場合は tables[0] をフォールバックとして使う。
    """
    print(f"[INFO] Requesting URL: {url}")
    resp = requests.get(url)
    resp.raise_for_status()

    tables = pd.read_html(resp.text)
    print(f"[INFO] read_html: {len(tables)} tables found")

    selected_df = tables[0]
    selected_idx = 0

    for idx, t in enumerate(tables):
        col_names = [str(c).lower() for c in t.columns]

        first_row_values = []
        if not t.empty:
            first_row_values = [str(v).lower() for v in t.iloc[0].values]

        search_space = col_names + first_row_values

        if any(("player" in s) or ("pitcher" in s) for s in search_space):
            selected_df = t
            selected_idx = idx
            break

    print(f"[INFO] use tables[{selected_idx}] shape={selected_df.shape}")
    return selected_df


def load_table_from_csv(path: str) -> pd.DataFrame:
    """ローカルCSVから読み込み"""
    if not os.path.exists(path):
        print(f"[ERROR] ローカルCSVが存在しません: {path}")
        sys.exit(1)
    df = pd.read_csv(path)
    print(f"[INFO] ローカルCSV読み込み: {path} shape={df.shape}")
    return df


def load_raw_table(year: int, kind: str) -> pd.DataFrame:
    """urls.jsonの値がURLならスクレイピング、パスならローカルCSV"""
    src = load_source(year, kind)

    if src.startswith("http://") or src.startswith("https://"):
        return load_table_from_web(src)
    else:
        return load_table_from_csv(src)


# ============================================
# 列名整形：打者
# ============================================

# ============================================
# 2019 英語版打撃成績ページ専用クリーナー
#   https://npb.jp/bis/eng/2019/stats/bat_c.html
# ============================================
# ============================================
# 2019年 英語版リーグ打撃ページ専用クリーナー
#   URL: https://npb.jp/bis/eng/2019/stats/bat_c.html
# ============================================

# ============================================
# 2019年 英語版リーグ打撃ページ専用クリーナー
#   URL: https://npb.jp/bis/eng/2019/stats/bat_c.html
#   ※ Team 列は無く、Player 列に "(C)" などのチームコードが付いている
# ============================================

def clean_batter_df_2019_en(df_raw: pd.DataFrame) -> pd.DataFrame:
    df = df_raw.copy()

    # 1) 1 行目をヘッダーとして採用
    header = df.iloc[1].tolist()
    df.columns = header

    print("\n===== DEBUG COLUMN LIST =====")
    for i, col in enumerate(df.columns):
        print(f"{i}: '{col}'")


    # 2) 上 2 行（注意書き＋ヘッダー元）を削除 → 実データだけ
    df = df.iloc[2:].reset_index(drop=True)

    # 3) 完全な空行を落とす
    df = df.dropna(how="all").reset_index(drop=True)

    # ---- ここから「ゴミ行」を落とすフィルタを追加 ----
    # 2019 英語版は "Player" 列が2本あるので、最初に登場する方だけを使う
    if "Player" not in df.columns or "PA" not in df.columns:
        raise ValueError(
            f"[2019] Player / PA 列が見つかりません。実際の列: {list(df.columns)}"
        )

    # 一番左側の "Player" 列の位置を特定
    idx_player = list(df.columns).index("Player")

    # その列だけ Series として取り出す
    player_col = df.iloc[:, idx_player].astype(str).str.strip()
    pa_col = pd.to_numeric(df["PA"], errors="coerce").fillna(0)

    # 「Player にカンマ ',' を含む（例: 'Suzuki, Seiya'）」かつ「PA > 0」の行だけ残す
    mask_player = player_col.str.contains(",", na=False)
    mask_pa = pa_col > 0

    df = df[mask_player & mask_pa].reset_index(drop=True)
    # ---- フィルタここまで ----

    # 必要な列があるかチェック（Team は元々無いので含めない）
    required_cols = ["Player", "AVG", "OBP", "SLG",
                     "HR", "RBI", "H", "PA", "SB", "BB", "SO"]
    for c in required_cols:
        if c not in df.columns:
            raise ValueError(
                f"[2019] 必要な列 {c} がテーブルに見つかりません。実際の列: {list(df.columns)}"
            )

    # ★ Player 列（英字＋チームコード付き）は同じ名前が2つあるので、
    #    さっきと同じ「最初の Player 列」を明示的に使う
    player_raw = df.iloc[:, idx_player]
    player_raw = player_raw.astype(str).str.strip()

    # Player から名前とチームコードを取り出す
    players = []
    teams = []
    for v in player_raw:
        # 例: "Suzuki, Seiya(C)" → ("Suzuki, Seiya", "carp")
        name, team = split_player_and_team(v)
        players.append(name)
        teams.append(team)

    out = pd.DataFrame()
    out["PLAYER"] = players
    out["TEAM"] = teams
    out["POS"] = ""  # 2019はポジションなし

    # 数値列ヘルパ
    def num(col_name: str) -> pd.Series:
        return pd.to_numeric(df[col_name], errors="coerce").fillna(0.0)

    out["AVG"] = num("AVG")
    out["OBP"] = num("OBP")
    out["SLG"] = num("SLG")
    out["OPS"] = out["OBP"] + out["SLG"]

    out["HR"]  = num("HR")
    out["RBI"] = num("RBI")
    out["H"]   = num("H")
    out["PA"]  = num("PA")
    out["SB"]  = num("SB")
    out["BB"]  = num("BB")
    out["SO"]  = num("SO")

    # カラム順を 2021〜2025 と揃える
    out = out[
        ["PLAYER", "TEAM", "POS",
         "AVG", "OBP", "SLG", "OPS",
         "HR", "RBI", "H", "PA", "SB", "BB", "SO"]
    ]

    print(f"[INFO] clean_batter_df_2019_en → shape={out.shape}")
    return out


# ============================================
# 共通インターフェース
#   2019 → 上の専用処理
#   それ以外 → 従来処理
# ============================================
def clean_batter_df(df_raw: pd.DataFrame, year: int) -> pd.DataFrame:
  
    # 2019 だけ専用の英語ページ処理を使う
    if year == 2019:
        return clean_batter_df_2019_en(df_raw)

    # ここから先は 2020以降などの従来ロジック
    df = df_raw.copy()
    df.columns = [str(c).strip() for c in df.columns]

    col_map = {}
    for col in df.columns:
        name = str(col).strip()
        lname = name.lower()

        if ("選手" in name) or ("打者" in name) or ("氏名" in name) or (lname == "player"):
            col_map[col] = "PLAYER"
        elif ("球団" in name) or ("チーム" in name) or (lname == "club"):
            col_map[col] = "TEAM"
        elif ("打率" in name) or (lname == "avg"):
            col_map[col] = "AVG"
        elif ("出塁率" in name) or (lname == "obp"):
            col_map[col] = "OBP"
        elif ("長打率" in name) or (lname == "slg"):
            col_map[col] = "SLG"
        elif "ops" in lname:
            col_map[col] = "OPS"
        elif ("本塁" in name) or (name.upper() == "HR"):
            col_map[col] = "HR"
        elif ("打点" in name) or (lname == "rbi"):
            col_map[col] = "RBI"
        elif ("安打" in name) or (name.upper() == "H"):
            col_map[col] = "H"
        elif ("打席" in name) or (name.upper() == "PA"):
            col_map[col] = "PA"
        elif ("盗塁" in name) or (name.upper() == "SB"):
            col_map[col] = "SB"
        elif ("四球" in name) or ("与四球" in name) or (name.upper() == "BB"):
            col_map[col] = "BB"
        elif ("三振" in name) or (name.upper() == "SO"):
            col_map[col] = "SO"

    df = df.rename(columns=col_map)

    for c in ["PLAYER", "TEAM", "AVG", "OBP", "SLG", "OPS",
              "HR", "RBI", "H", "PA", "SB", "BB", "SO"]:
        if c not in df.columns:
            df[c] = 0.0

    df["TEAM"] = df["TEAM"].apply(normalize_team_name)

    if "POS" not in df.columns:
        df["POS"] = ""

    num_cols = ["AVG", "OBP", "SLG", "OPS", "HR", "RBI", "H", "PA", "SB", "BB", "SO"]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0.0)

    if ("OPS" in df.columns) and df["OPS"].eq(0).all():
        df["OPS"] = df["OBP"] + df["SLG"]

    if "PLAYER" in df.columns:
        players = []
        teams_from_name = []
        for raw in df["PLAYER"]:
            p, t = split_player_and_team(raw)
            players.append(p)
            teams_from_name.append(t)

        df["PLAYER"] = players
        df["TEAM"] = df["TEAM"].fillna("").astype(str)
        mask = (df["TEAM"] == "") | (df["TEAM"].str.upper() == "UNKNOWN")
        df.loc[mask, "TEAM"] = pd.Series(teams_from_name, index=df.index)[mask]

    df = df[
        ["PLAYER", "TEAM", "POS",
         "AVG", "OBP", "SLG", "OPS",
         "HR", "RBI", "H", "PA", "SB", "BB", "SO"]
    ]

    print(f"[INFO] clean_batter_df({year}) → shape={df.shape}")
    return df


# ============================================
# 列名整形：投手
# ============================================
def clean_pitcher_df(df_raw: pd.DataFrame, year: int) -> pd.DataFrame:
    df = df_raw.copy()
    df.columns = [str(c) for c in df.columns]

    col_map = {}
    for col in df.columns:
        name = str(col).strip()
        lname = name.lower()

        # Pitcher 列（日本語 or 英語）
        if ("投手" in name) or ("氏名" in name) or ("選手" in name) or (lname == "pitcher"):
            col_map[col] = "PLAYER"
        elif ("球団" in name) or ("チーム" in name):
            col_map[col] = "TEAM"
        elif (name.upper() == "G") or ("登板" in name):
            col_map[col] = "G"
        elif ("先発" in name) or (name.upper() == "GS"):
            col_map[col] = "GS"
        elif ("投球回" in name) or (name.upper() == "IP"):
            col_map[col] = "IP"
        elif ("防御率" in name) or (name.upper() == "ERA"):
            col_map[col] = "ERA"
        elif ("安打" in name and "被" in name):
            col_map[col] = "H"
        elif ("四球" in name) or ("与四球" in name) or (name.upper() == "BB"):
            col_map[col] = "BB"
        elif ("三振" in name) or ("奪三振" in name) or (name.upper() == "SO"):
            col_map[col] = "SO"
        elif ("セーブ" in name) or (name.upper() == "SV"):
            col_map[col] = "SV"
        elif ("ホールド" in name) or ("hld" in lname):
            col_map[col] = "HLD"
        elif "whip" in lname:
            col_map[col] = "WHIP"

    df = df.rename(columns=col_map)

    # 必須列を確保
    for c in [
        "PLAYER", "TEAM", "G", "GS", "IP", "ERA",
        "H", "BB", "SO", "SV", "WHIP", "HLD",
    ]:
        if c not in df.columns:
            df[c] = 0.0

    # TEAM ID変換（日本語テーブル用。英語テーブルでは後で上書き）
    df["TEAM"] = df["TEAM"].apply(normalize_team_name)

    # 数値列を float に
    num_cols = ["G", "GS", "ERA", "H", "BB", "SO", "SV", "WHIP", "HLD"]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0.0)

    # Player 文字列 "Ono, Yudai (D)" から名前とチームコードを抽出
    if "PLAYER" in df.columns:
        names = []
        teams = []
        for v in df["PLAYER"]:
            name, team = split_player_and_team(v)
            names.append(name)
            teams.append(team)

        df["PLAYER"] = names
        df["TEAM"] = [
            t if t != "UNKNOWN" else old
            for t, old in zip(teams, df["TEAM"])
        ]

    print(f"[INFO] clean_pitcher_df({year}) → shape={df.shape}")
    return df


# ============================================
# メイン処理
# ============================================
def main():
    # 使い方: python export_stats.py <year> <batters|pitchers>
    if len(sys.argv) != 3:
        print("使い方: python export_stats.py <year> <batters|pitchers>")
        sys.exit(1)

    year = int(sys.argv[1])
    kind = sys.argv[2]

    if kind not in ("batters", "pitchers"):
        print("kind には 'batters' または 'pitchers' を指定してください")
        sys.exit(1)

    df_raw = load_raw_table(year, kind)

    out_dir = os.path.join(DATA_DIR, "league", str(year))
    os.makedirs(out_dir, exist_ok=True)

    if kind == "batters":
        df = clean_batter_df(df_raw, year)
        out_path = os.path.join(out_dir, f"league_batters_{year}.csv")
    else:
        df = clean_pitcher_df(df_raw, year)
        out_path = os.path.join(out_dir, f"league_pitchers_{year}.csv")

    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"[OK] 書き出し完了 → {out_path}")


if __name__ == "__main__":
    main()
