# # ==============================
# # 基本設定
# # ==============================
# # config.py に追記
# import os

# BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# URLS_FILE = os.path.join(BASE_DIR, "config", "urls.json")
# DATA_DIR = os.path.join(BASE_DIR, "data")

# YEAR = 2025

# TEAM_LIST = [
#     "hawks", "lions", "fighters", "marines", "buffaloes", "eagles",
#     "giants", "tigers", "dragons", "swallows", "baystars", "carp"
# ]

# DATA_DIR = "data"
# DIR_PATH_BATTERS = f"{DATA_DIR}/batters"
# DIR_PATH_PITCHERS = f"{DATA_DIR}/pitchers"


# # ==============================
# # 打者スコア設定
# # ==============================
# B_OPS_W     = 500.0
# B_AVG_W     = 300.0
# B_HR_W      = 10.0
# B_RBI_W     = 5.0
# B_H_W       = 1.0
# B_PA_W      = 0.05
# B_PA_ADJ_K  = 300.0

# NUM_STARTERS_BATTERS = 9
# NUM_BENCH_BATTERS = 4
# MIN_PA = 200


# # ==============================
# # 投手スコア設定
# # ==============================
# P_IP_W      = 3.0
# P_ERA_W     = 10.0     # ERA補正 (4.00 - ERA) 前提
# P_WHIP_W    = 8.0      # WHIP補正 (1.30 - WHIP) 前提
# P_SO_W      = 0.5
# P_BB_W      = -0.7
# P_H_W       = -0.3
# P_IP_ADJ_K  = 100.0

# PITCHER_NUM_SP = 5
# PITCHER_NUM_RP = 4
# PITCHER_NUM_CL = 1
# PITCHER_NUM_BENCH = 1

# MIN_IP_SP = 60.0
# MIN_IP_RP = 30.0
# MIN_IP_CL = 30.0

# # ==============================
# # 旧名称互換（league_loader向け）
# # ==============================
# BATTER_DIR = DIR_PATH_BATTERS
# PITCHER_DIR = DIR_PATH_PITCHERS

# # ==============================
# # バッター設定（命名互換）
# # ==============================
# BATTER_NUM_STARTERS = NUM_STARTERS_BATTERS
# BATTER_NUM_BENCH = NUM_BENCH_BATTERS

