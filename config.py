# config.py
# ==============================
# 基本設定
# ==============================
import os

# ★変更: BASE_DIR を使って、すべてのパスを「プロジェクト直下」基準に統一
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ★変更: DATA_DIR を文字列 "data" ではなく、BASE_DIR からの絶対パスに統一
ROOT_DATA_DIR = os.path.join(BASE_DIR, "data")   # 代表的なデータルート
DATA_DIR = ROOT_DATA_DIR                         # 旧名称互換（既存コード向け）

# ★変更: urls.json へのパスも BASE_DIR 基準で統一
URLS_FILE = os.path.join(BASE_DIR, "config", "urls.json")

#対象年度
AVAILABLE_YEARS = [2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 
                   2019, 2020, 2021, 2022, 2023, 2024, 2025]

TEAM_LIST = [
    "hawks",       # ソフトバンク
    "lions",       # 西武
    "fighters",    # 日本ハム
    "marines",     # ロッテ
    "buffaloes",   # オリックス
    "eagles",      # 楽天
    "giants",      # 巨人
    "tigers",      # 阪神
    "dragons",     # 中日
    "swallows",    # ヤクルト
    "baystars",    # DeNA
    "carp",        # 広島
]


# ★変更: 生CSV(2025)用のディレクトリを BASE_DIR 基準で定義
#   data/batters/<team>_2025_batters.csv
#   data/pitchers/<team>_2025_pitchers.csv
DIR_PATH_BATTERS = os.path.join(ROOT_DATA_DIR, "batters")
DIR_PATH_PITCHERS = os.path.join(ROOT_DATA_DIR, "pitchers")

# ★追加: 正規化済みCSV(代表システム本体が読む)のディレクトリ
#   data/teams/<team>/<team>_YYYY_batters.csv
#   data/teams/<team>/<team>_YYYY_pitchers.csv
TEAMS_DIR = os.path.join(ROOT_DATA_DIR, "teams")


# ==============================
# 打者スコア設定
# ==============================
# ★このブロックはそのまま利用（スコア計算用パラメータ）
B_OPS_W     = 500.0
B_AVG_W     = 300.0
B_HR_W      = 10.0
B_RBI_W     = 5.0
B_H_W       = 1.0
B_PA_W      = 0.05
B_PA_ADJ_K  = 300.0

NUM_STARTERS_BATTERS = 9
NUM_BENCH_BATTERS = 4
MIN_PA = 200


# ==============================
# 投手スコア設定
# ==============================
P_IP_W      = 3.0
P_ERA_W     = 10.0     # ERA補正 (4.00 - ERA) 前提
P_WHIP_W    = 8.0      # WHIP補正 (1.30 - WHIP) 前提
P_SO_W      = 0.5
P_BB_W      = -0.7
P_H_W       = -0.3
P_IP_ADJ_K  = 100.0

PITCHER_NUM_SP    = 5
PITCHER_NUM_RP    = 4
PITCHER_NUM_CL    = 1
PITCHER_NUM_BENCH = 1

MIN_IP_SP = 60.0
MIN_IP_RP = 30.0
MIN_IP_CL = 30.0


# ==============================
# 旧名称互換（league_loader向けなど）
# ==============================

# ★変更: BATTER_DIR / PITCHER_DIR は「生CSV」置き場として保持
BATTER_DIR = DIR_PATH_BATTERS
PITCHER_DIR = DIR_PATH_PITCHERS

# ★追加: 正規化済みの teams データを参照したい場合用
TEAMS_DATA_DIR = TEAMS_DIR


# ==============================
# バッター設定（命名互換）
# ==============================
BATTER_NUM_STARTERS = NUM_STARTERS_BATTERS
BATTER_NUM_BENCH    = NUM_BENCH_BATTERS
