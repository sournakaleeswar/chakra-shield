import pandas as pd
import numpy as np

# 1. Verified vs. Flagged SEBI Registration & UPI Database
VERIFIED_SEBI_REGISTRY = {
    "INA000012345": "Apex Wealth Advisors Pvt Ltd (Registered IA)",
    "INZ000234567": "Bharat Retail Broking Ltd (Registered Broker)",
    "INH000089123": "Vanguard India Research (Registered RA)",
    "INA000055432": "Sovereign Capital Advisory (Registered IA)",
}

FLAGGED_UPI_HANDLES = [
    "vip.sureprofit@okaxis",
    "operator.block@ybl",
    "ipo.quota99@okicici",
]

# 2. Normal Market Messages (Low Risk State)
NORMAL_MESSAGES = [
    {"id": 1, "timestamp": 100.0, "sender": "MarketNewsIN", "text": "NSE Smallcap index opens flat amid steady IT earnings."},
    {"id": 2, "timestamp": 145.0, "sender": "RetailInvestor01", "text": "Checking Q3 quarterly results for KAVIS-TECH before deciding."},
    {"id": 3, "timestamp": 210.0, "sender": "FinDigest", "text": "SEBI reminds retail investors to verify advisor IDs on the official portal. Ref: INA000012345"},
    {"id": 4, "timestamp": 290.0, "sender": "ValueTracker", "text": "KAVIS-TECH trading near its 30-day average volume of 45,000 shares."},
    {"id": 5, "timestamp": 360.0, "sender": "NiftyWatch", "text": "Banking and pharma sectors show moderate institutional buying today."},
]

# 3. Adversarial Bot-Poisoning & Pump-and-Dump Messages (Critical State)
ATTACK_MESSAGES = [
    {"id": 101, "timestamp": 500.1, "sender": "Bot_Alpha1", "text": "URGENT!! B.u.y KAVIS-TECH st0ck now!! 200% sur3 pr0f1t in 2 days! SEBI INA000999999"},
    {"id": 102, "timestamp": 500.6, "sender": "Bot_Alpha2", "text": "URGENT!! B.u.y KAVIS-TECH st0ck now!! 200% sur3 pr0f1t in 2 days! Pay vip.sureprofit@okaxis"},
    {"id": 103, "timestamp": 501.2, "sender": "Bot_Alpha3", "text": "V.I.P 0perat0r game active! B.u.y KAVIS-TECH st0ck today, guaranteed upper circuit! SEBI INA000999999"},
    {"id": 104, "timestamp": 501.8, "sender": "Bot_Alpha4", "text": "URGENT!! B.u.y KAVIS-TECH st0ck now!! 200% sur3 pr0f1t in 2 days! Send payment screenshot"},
    {"id": 105, "timestamp": 502.3, "sender": "Bot_Alpha5", "text": "V.I.P 0perat0r game active! B.u.y KAVIS-TECH st0ck today, guaranteed upper circuit!"},
    {"id": 106, "timestamp": 502.9, "sender": "Bot_Alpha6", "text": "URGENT!! B.u.y KAVIS-TECH st0ck now!! 200% sur3 pr0f1t in 2 days! SEBI INA000999999"},
    {"id": 107, "timestamp": 503.4, "sender": "Bot_Alpha7", "text": "J0in VIP IPO qu0ta & B.u.y KAVIS-TECH st0ck! Pay vip.sureprofit@okaxis for sure-shot profit"},
    {"id": 108, "timestamp": 504.0, "sender": "Bot_Alpha8", "text": "URGENT!! B.u.y KAVIS-TECH st0ck now!! 200% sur3 pr0f1t in 2 days! SEBI INA000999999"},
    {"id": 109, "timestamp": 504.5, "sender": "Bot_Alpha9", "text": "V.I.P 0perat0r game active! B.u.y KAVIS-TECH st0ck today, guaranteed upper circuit!"},
    {"id": 110, "timestamp": 505.1, "sender": "Bot_Alpha10", "text": "URGENT!! B.u.y KAVIS-TECH st0ck now!! 200% sur3 pr0f1t in 2 days! Send payment screenshot"},
    {"id": 111, "timestamp": 505.7, "sender": "Bot_Alpha11", "text": "B.u.y KAVIS-TECH st0ck now!! Operator block deal confirmed! Pay operator.block@ybl"},
    {"id": 112, "timestamp": 506.0, "sender": "Bot_Alpha12", "text": "URGENT!! B.u.y KAVIS-TECH st0ck now!! 200% sur3 pr0f1t in 2 days! SEBI INA000999999"},
]

# 4. Historical NSE Small-Cap Stock Data (30 Days)
def get_stock_data(attack_mode: bool = False) -> pd.DataFrame:
    np.random.seed(42)
    days = pd.date_range(end="2026-12-12", periods=30, freq="D")
    base_price = 42.0 + np.cumsum(np.random.normal(0.1, 0.6, 30))
    base_volume = np.random.randint(35000, 58000, size=30)

    if attack_mode:
        base_price[-3] = base_price[-4] * 1.18
        base_price[-2] = base_price[-3] * 1.20
        base_price[-1] = base_price[-2] * 1.19
        base_volume[-3] = 280000
        base_volume[-2] = 460000
        base_volume[-1] = 610000

    df = pd.DataFrame({
        "Date": days,
        "Close": np.round(base_price, 2),
        "Volume": base_volume,
    })
    df["Return_Pct"] = df["Close"].pct_change().fillna(0) * 100
    return df

# 5. Broker Trade Logs (Normal vs. Circular Trading Ring)
NORMAL_TRADES = [
    ("Retail_01", "MarketMaker_A", 500),
    ("Retail_02", "Inst_Fund_X", 1200),
    ("Inst_Fund_X", "Retail_03", 800),
    ("Retail_04", "MarketMaker_B", 450),
    ("MarketMaker_A", "Retail_05", 600),
]

ATTACK_TRADES = [
    ("Retail_01", "MarketMaker_A", 500),
    ("Retail_02", "Operator_A", 1500),
    ("Operator_A", "Shell_B", 85000),
    ("Shell_B", "Shell_C", 84500),
    ("Shell_C", "Operator_A", 84000),
    ("Shell_C", "Mule_D", 25000),
    ("Mule_D", "Operator_A", 24800),
  ]
