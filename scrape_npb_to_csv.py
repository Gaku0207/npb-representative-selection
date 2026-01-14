# scrape_npb_to_csv.py
# NPB公式サイトから 2021〜2025 / 12球団 の
# 打者・投手成績をスクレイピングして CSV に保存するスクリプト

import os
import pandas as pd


# 12球団 → NPB公式URLの末尾タグ
# https://npb.jp/bis/<year>/stats/idb1_◯.html  （打者）
# https://npb.jp/bis/<year>/stats/idp1_◯.html  （投手）
TEAMS = {
    "swallows":   {"tag": "s"},
    "tigers":     {"tag": "t"},
    "giants":     {"tag": "g"},
    "dragons":    {"tag": "d"},
    "baystars":   {"tag": "db"},
    "carp":       {"tag": "c"},
    "hawks":      {"tag": "h"},
    "lions":      {"tag": "l"},
    "fighters":   {"tag": "f"},
    "marines":    {"tag": "m"},
     # オリックスは 2021〜2025 年は "b"
     # オリックスだけ年別にタグを持つ（暫定で 2010〜2017 = "bs", 2018以降 = "b"）
    "buffaloes":  {
        2010: "bs",
        2011: "bs",
        2012: "bs",
        2013: "bs",
        2014: "bs",
        2015: "bs",
        2016: "bs",  # ← 今あなたがくれたURLと一致
        2017: "bs",
        "default": "b",  # 2018以降は今まで通り "b"
    },
    "eagles":     {"tag": "e"},
}

def _get_team_tag(team_key: str, year: int) -> str:
    """
    チームと年度から NPB公式URLの末尾タグを返す。

    - TEAMS[team_key] に year キーがあればそれを優先
    - 無ければ "default" を使う
    - それも無ければ、従来の "tag" キー（古い定義用）をフォールバックで使う
    """
      # ベイスターズ（2010〜2011だけ yb）
    if team_key == "baystars":
        return "yb" if year <= 2011 else "db"

    # オリックス（2010〜2019まで bs を使う想定）
    if team_key == "buffaloes":
        return "bs" if year <= 2019 else "b"

    info = TEAMS[team_key]
    if year in info:
        return info[year]
    if "default" in info:
        return info["default"]
    if "tag" in info:
        return info["tag"]
    raise RuntimeError(f"Tag not defined for team={team_key}, year={year}")

# 対象年度（必要に応じて増減してください）
TARGET_YEARS = [2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018]


# 日本語カラム名の空白（半角・全角）を全部取って比較しやすくする
def _normalize_jp(s: str) -> str:
    if s is None:
        return ""
    return str(s).replace(" ", "").replace("\u3000", "")


# ヘッダー検出用ユーティリティ
def _has_player_header(columns) -> bool:
    """
    カラム名の中に「選手」または「選手名」があるかチェック
    """
    for col in columns:
        key = _normalize_jp(col)
        if key in ("選手", "選手名"):
            return True
    return False

def _has_pitcher_header(columns) -> bool:
    """
    カラム名の中に「投手」または「選手」があるかチェック
    （年によってヘッダー名が変わるため）
    """
    for col in columns:
        key = _normalize_jp(col)
        if key in ("投手", "選手"):
            return True
    return False


# ===============================
# 打者テーブルの整形
# ===============================

def process_batter(df: pd.DataFrame, team_key: str) -> pd.DataFrame:
    print(f"[INFO] Raw batter columns: {list(df.columns)}")

    # 列名を文字列に
    df.columns = [str(c) for c in df.columns]

    # 先頭列が Unnamed や 「順位」っぽい場合はランキング列なので削除
    first_col = df.columns[0]
    if "Unnamed" in first_col or "順位" in first_col:
        print(f"[INFO] Drop rank column (batter): {first_col}")
        df = df.drop(columns=[first_col])
        df.columns = [str(c) for c in df.columns]

    # 日本語 → 英語マッピング（キーは空白無しで比較）
    col_map = {
        "選手名": "Player",
        "選手": "Player",
        "試合": "G",
        "打席": "PA",
        "打数": "AB",
        "得点": "R",
        "安打": "H",
        "二塁打": "2B",
        "三塁打": "3B",
        "本塁打": "HR",
        "塁打": "TB",
        "打点": "RBI",
        "盗塁": "SB",
        "盗塁刺": "CS",
        "犠打": "SH",
        "犠飛": "SF",
        "四球": "BB",
        "敬遠": "IBB",
        "死球": "HP",
        "三振": "SO",
        "併殺打": "GDP",
        "打率": "AVG",
        "長打率": "SLG",
        "出塁率": "OBP",
        "OPS": "OPS",
    }

    rename_dict: dict[str, str] = {}
    normalized_cols = {_normalize_jp(col): col for col in df.columns}

    for jp_name, en_name in col_map.items():
        key = _normalize_jp(jp_name)
        for norm_col, original_col in normalized_cols.items():
            if key == norm_col:
                rename_dict[original_col] = en_name
                break

    df = df.rename(columns=rename_dict)
    print(f"[INFO] Batter columns after rename: {list(df.columns)}")

    # Player 列がまだ無い場合の救済
    if "Player" not in df.columns:
        candidate_cols = [c for c in df.columns if ("選" in c and "手" in c)]
        if candidate_cols:
            print(f"[WARN] Force treating '{candidate_cols[0]}' as Player.")
            df = df.rename(columns={candidate_cols[0]: "Player"})

    if "Player" not in df.columns:
        raise RuntimeError("[ERROR] Player column missing in batter table.")
        # ★ 先頭の * / ＊ は左打ち・左投げフラグなので保存したうえで削除
    df["IsLeft"] = df["Player"].astype(str).str.startswith(("*", "＊"))
    df["Player"] = df["Player"].astype(str).str.lstrip("*＊")
        # ★ 左打ち・左投げなどを示す先頭の「*」「＊」を削除
    df["Player"] = df["Player"].astype(str).str.lstrip("*＊")
        # 「計」「チーム計」などの行を落とす
    df = df[~df["Player"].astype(str).str.contains("計", na=False)]

    # 必要な列（OPS は後で作るので一旦除外）
    base_cols = [
        "Player", "G", "PA", "AB", "R", "H", "2B", "3B", "HR", "TB",
        "RBI", "SB", "CS", "SH", "SF", "BB", "IBB", "HP", "SO", "GDP",
        "AVG", "SLG", "OBP",
    ]

    # 無い列は 0 or 0.0 で追加
    for col in base_cols:
        if col not in df.columns:
            if col in ("AVG", "SLG", "OBP"):
                df[col] = 0.0
            else:
                df[col] = 0

    # 並び替え
    df = df[base_cols]

    # 数値列を numeric 化
    num_cols = [c for c in base_cols if c != "Player"]
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    # OPS が無い or 全部 0 → OBP + SLG で計算
    if "OPS" not in df.columns or df["OPS"].fillna(0).max() == 0:
        df["OPS"] = df["OBP"] + df["SLG"]
    else:
        df["OPS"] = pd.to_numeric(df["OPS"], errors="coerce").fillna(0)

    # チームと Score 列
    df["TEAM"] = team_key
    df["Score"] = 0.0

    # 最終列順
    out_cols = base_cols + ["OPS", "TEAM", "Score"]
    df = df[out_cols]

    print(f"[INFO] Normalized batter shape: {df.shape}")
    print(f"[INFO] Normalized batter columns: {list(df.columns)}")
    return df


# ===============================
# 投手テーブルの整形
# ===============================

def _parse_ip(value) -> float:
    """
    投球回文字列（例: '132', '132 1/3', '0 2/3' など）を
    小数のイニングに変換する。
    """
    if pd.isna(value):
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)

    s = str(value).strip()
    if not s:
        return 0.0

    # "132 1/3" 形式
    if " " in s and "/" in s:
        try:
            base, frac = s.split()
            num, den = frac.split("/")
            return float(base) + float(num) / float(den)
        except Exception:
            pass

    # 単純な数値として解釈できる場合
    try:
        return float(s)
    except Exception:
        return 0.0


def process_pitcher(df: pd.DataFrame, team_key: str) -> pd.DataFrame:
    print(f"[INFO] Raw pitcher columns: {list(df.columns)}")

    df.columns = [str(c) for c in df.columns]

    # Unnamed 系の列を全部落とす（順位・小数点補助列など）
    drop_cols = [c for c in df.columns if "Unnamed" in c]
    if drop_cols:
        print(f"[INFO] Drop rank/aux columns (pitcher): {drop_cols}")
        df = df.drop(columns=drop_cols)
        df.columns = [str(c) for c in df.columns]

    original_columns = list(df.columns)

    # 日本語 → 英語マッピング
    col_map = {
        # プレイヤー名
        "投手": "Pitcher",
        "選手": "Pitcher",      # ★ 2025 年など、「選手」ヘッダーの場合に対応

        # 基本成績
        "登板": "G",
        "勝利": "W",
        "敗北": "L",

        # セーブ・ホールド系（全角・半角いろいろ来るので多めに）
        "ｾｰﾌﾞ": "SV",
        "セーブ": "SV",
        "ｾｰﾌﾞﾎﾟｲﾝﾄ": "SV",
        "ｾｰﾌﾞﾎﾟｲﾝﾄ?": "SV",
        "ｾ｜ﾌﾞ": "SV",

        "ﾎｰﾙﾄﾞ": "HLD",
        "ﾎｰﾙﾄﾞﾎﾟｲﾝﾄ": "HLD",
        "ホールド": "HLD",

        "HP": "HP",
        "ＨＰ": "HP",

        # 打者数・投球回など
        "打者": "BF",
        "投球回": "IP",

        # 被打撃
        "安打": "H",
        "本塁打": "HR",

        # 四球・死球
        "四球": "BB",
        "敬遠": "IBB",
        "死球": "HBP",

        # 三振など
        "三振": "SO",

        # 暴投・ボーク
        "暴投": "WP",
        "暴 投": "WP",  # 念のためスペース入りも
        "ﾎﾞｰｸ": "BK",
        "ボーク": "BK",

        # 失点・防御率
        "失点": "R",
        "自責点": "ER",
        "防御率": "ERA",
    }


    rename_dict: dict[str, str] = {}
    normalized_cols = {_normalize_jp(col): col for col in df.columns}

    for jp_name, en_name in col_map.items():
        key = _normalize_jp(jp_name)
        for norm_col, original_col in normalized_cols.items():
            if key == norm_col:
                rename_dict[original_col] = en_name
                break

    df = df.rename(columns=rename_dict)
    print(f"[INFO] Pitcher columns after rename: {list(df.columns)}")

    # Pitcher 列が無い場合の救済
    if "Pitcher" not in df.columns:
        candidate_cols = [c for c in df.columns if ("投" in c and "手" in c)]
        if candidate_cols:
            print(f"[WARN] Force treating '{candidate_cols[0]}' as Pitcher.")
            df = df.rename(columns={candidate_cols[0]: "Pitcher"})

    if "Pitcher" not in df.columns:
        raise RuntimeError(
            f"[ERROR] Player column missing. Original columns: {original_columns}"
        )
    # ★ 左利きフラグ
    df["IsLeft"] = df["Pitcher"].astype(str).str.startswith(("*", "＊"))
    df["Pitcher"] = df["Pitcher"].astype(str).str.lstrip("*＊")

    # ★ 左投げなどを示す先頭の「*」「＊」を削除
    df["Pitcher"] = df["Pitcher"].astype(str).str.lstrip("*＊")

    # 合計行を削除
    df = df[~df["Pitcher"].astype(str).str.contains("計", na=False)]

    # 必要列（WHIP は後で計算）
    base_cols = [
        "Pitcher", "G", "W", "L", "SV", "HLD", "HP", "BF", "IP",
        "H", "HR", "BB", "HBP", "SO", "WP", "BK", "R", "ER", "ERA",
    ]

    for col in base_cols:
        if col not in df.columns:
            df[col] = 0

    df = df[base_cols]

    # 数値変換（Pitcher 以外）
    num_cols = [c for c in base_cols if c != "Pitcher"]

    # IP だけは別処理（後で _parse_ip するので一旦そのまま）
    num_cols_without_ip = [c for c in num_cols if c != "IP"]
    for col in num_cols_without_ip:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    # 投球回を小数にする
    df["IP"] = df["IP"].apply(_parse_ip)

    # WHIP = (BB + HBP + H) / IP
    df["WHIP"] = 0.0
    mask_ip = df["IP"] > 0
    df.loc[mask_ip, "WHIP"] = (
        (df.loc[mask_ip, "BB"] + df.loc[mask_ip, "HBP"] + df.loc[mask_ip, "H"])
        / df.loc[mask_ip, "IP"]
    )

    # チーム・Score
    df["TEAM"] = team_key
    df["Score"] = 0.0

    out_cols = base_cols + ["WHIP", "TEAM", "Score"]
    df = df[out_cols]

    print(f"[INFO] Normalized pitcher shape: {df.shape}")
    print(f"[INFO] Normalized pitcher columns: {list(df.columns)}")
    return df


# ===============================
# チーム単位スクレイピング
# ===============================

def scrape_team(year: int, team_key: str) -> None:
    # 年度・チームに応じた URL タグを取得
    tag = _get_team_tag(team_key, year)

    # 出力フォルダ
    out_dir = os.path.join("data", "teams", team_key)
    os.makedirs(out_dir, exist_ok=True)

    # ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
    # 打者
    # ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
    batter_url = f"https://npb.jp/bis/{year}/stats/idb1_{tag}.html"
    print(f"[INFO] Fetching batter table from: {batter_url}")

    # まず header=1 で試す
    bat_tables = pd.read_html(batter_url, header=1)
    if not bat_tables:
        raise RuntimeError("[ERROR] Batter table not found.")
    df_bat_raw = bat_tables[0]

    # 「選手」ヘッダーが無ければ header=0 で取り直す
    if not _has_player_header(df_bat_raw.columns):
        print("[WARN] '選手' header not found with header=1; retry with header=0")
        bat_tables = pd.read_html(batter_url, header=0)
        if not bat_tables:
            raise RuntimeError("[ERROR] Batter table not found (header=0).")
        df_bat_raw = bat_tables[0]

    # 共通の正規化処理
    df_bat = process_batter(df_bat_raw, team_key)

    bat_path = os.path.join(out_dir, f"{team_key}_{year}_batters.csv")
    # to_csv は同名ファイルがあれば「上書き」される
    df_bat.to_csv(bat_path, index=False, encoding="utf-8-sig")
    print(f"[OK] Saved batter CSV → {os.path.basename(bat_path)}")

    # ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
    # 投手
    # ＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
    pitcher_url = f"https://npb.jp/bis/{year}/stats/idp1_{tag}.html"
    print(f"[INFO] Fetching pitcher table from: {pitcher_url}")

    pit_tables = pd.read_html(pitcher_url, header=1)
    if not pit_tables:
        raise RuntimeError("[ERROR] Pitcher table not found.")
    df_pit_raw = pit_tables[0]

    # 「投手」ヘッダーが無ければ header=0 で取り直す
    if not _has_pitcher_header(df_pit_raw.columns):
        print("[WARN] '投手' header not found with header=1; retry with header=0")
        pit_tables = pd.read_html(pitcher_url, header=0)
        if not pit_tables:
            raise RuntimeError("[ERROR] Pitcher table not found (header=0).")
        df_pit_raw = pit_tables[0]

    df_pit = process_pitcher(df_pit_raw, team_key)

    pit_path = os.path.join(out_dir, f"{team_key}_{year}_pitchers.csv")
    # ここも同名ファイルがあれば「上書き」
    df_pit.to_csv(pit_path, index=False, encoding="utf-8-sig")
    print(f"[OK] Saved pitcher CSV → {os.path.basename(pit_path)}")

# def scrape_team(year: int, team_key: str) -> None:
#     tag = _get_team_tag(team_key, year)


#     # 出力フォルダ
#     out_dir = os.path.join("data", "teams", team_key)
#     os.makedirs(out_dir, exist_ok=True)

#     # 打者
#     batter_url = f"https://npb.jp/bis/{year}/stats/idb1_{tag}.html"
#     print(f"[INFO] Fetching batter table from: {batter_url}")

#     # まず header=1 で試して、「選手」ヘッダーが無ければ header=0 に切り替える
#     bat_tables = pd.read_html(batter_url, header=1)
#     if not bat_tables:
#         raise RuntimeError("[ERROR] Batter table not found.")
#     df_bat_raw = bat_tables[0]

#     if not _has_player_header(df_bat_raw.columns):
#         print("[WARN] '選手' header not found with header=1; retry with header=0")
#         bat_tables = pd.read_html(batter_url, header=0)
#         if not bat_tables:
#             raise RuntimeError("[ERROR] Batter table not found (header=0).")
#         df_bat_raw = bat_tables[0]

#     df_bat = process_batter(df_bat_raw, team_key)

#     bat_path = os.path.join(out_dir, f"{team_key}_{year}_batters.csv")
#     df_bat.to_csv(bat_path, index=False, encoding="utf-8-sig")
#     print(f"[OK] Saved batter CSV → {os.path.basename(bat_path)}")

#     # 投手
#     pitcher_url = f"https://npb.jp/bis/{year}/stats/idp1_{tag}.html"
#     print(f"[INFO] Fetching pitcher table from: {pitcher_url}")

#     pit_tables = pd.read_html(pitcher_url, header=1)
#     if not pit_tables:
#         raise RuntimeError("[ERROR] Pitcher table not found.")
#     df_pit_raw = pit_tables[0]

#     if not _has_pitcher_header(df_pit_raw.columns):
#         print("[WARN] '投手' header not found with header=1; retry with header=0")
#         pit_tables = pd.read_html(pitcher_url, header=0)
#         if not pit_tables:
#             raise RuntimeError("[ERROR] Pitcher table not found (header=0).")
#         df_pit_raw = pit_tables[0]

#     df_pit = process_pitcher(df_pit_raw, team_key)

#     pit_path = os.path.join(out_dir, f"{team_key}_{year}_pitchers.csv")
#     df_pit.to_csv(pit_path, index=False, encoding="utf-8-sig")
#     print(f"[OK] Saved pitcher CSV → {os.path.basename(pit_path)}")


# ===============================
# メイン処理
# ===============================

if __name__ == "__main__":
    for year in TARGET_YEARS:
        print("=" * 10, f"{year}", "=" * 10)
        for team_key in TEAMS.keys():
            print(f"========== {team_key.upper()} ({year}) ==========")
            try:
                scrape_team(year, team_key)
            except Exception as e:
                print(f"[ERROR] Failed {team_key} {year}: {e}")
            print()
