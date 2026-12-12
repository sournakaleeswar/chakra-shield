# 🛡️ Chakra-Shield — AI Stock Market Scam & Manipulation Surveillance Engine

**Built for HackOdisha 6.0 (FinTech & RegTech Track — Inspired by SEBI)**

**Chakra-Shield** is a lightweight, explainable AI surveillance prototype designed to protect everyday retail investors from coordinated WhatsApp/Telegram "Pump-and-Dump" scams and assist market regulators in detecting hidden stock price manipulation without LLM hallucinations.

---

## 🚨 The Real-World Problem
Fraudsters routinely accumulate low-volume NSE/BSE small-cap shares, blast disguised spam tips across social messaging groups (`"B.u.y st0ck"` instead of `"Buy stock"`), impersonate SEBI-registered investment advisors (`INA...`), artificially inflate prices via circular trading rings, and dump shares at the peak—leaving retail investors with heavy losses.

---

## ⚙️ 4-Step Surveillance Pipeline

1. **Adversarial Bot-Poisoning Firewall (`engine.py`)**
   - Reverses leetspeak and symbol obfuscation (`0 → o`, `1 → i`, `3 → e`, `@ → a`, intra-word dot stripping).
   - Detects automated bot swarms by measuring message burst velocity within 10-second sliding windows.
   - Clusters copy-paste spam campaigns using **TF-IDF Cosine Similarity**.
2. **Scam NLP & SEBI Registry Verifier (`engine.py`)**
   - Flags high-risk fraud phrases (*"sure profit"*, *"VIP IPO quota"*, *"operator game"*).
   - Extracts claimed SEBI registration IDs (`IN[A-Z]\d{9}`) and UPI payment handles (`@okaxis`, `@ybl`, etc.) and audits them against a verified registry.
3. **Counterfactual Market Twin & Circular-Trading Graph (`engine.py`)**
   - Uses **IsolationForest** (`scikit-learn`) on price return and trading volume to catch abnormal market spikes.
   - Uses **NetworkX** directed graph cycle detection (`simple_cycles`) on broker trade logs to expose circular trading rings (`Account A → Account B → Account C → Account A`).
   - Estimates unlawful operator profit in ₹ by comparing baseline vs. peak manipulated prices.
4. **Tamper-Proof SHA-256 Regulatory Case Brief (`engine.py`)**
   - Produces a deterministic, math-backed Preliminary Case Brief with exact risk score breakdowns sealed with a **SHA-256 cryptographic digest** (`hashlib`).

---

## 🛠️ Tech Stack
- **Language:** Python 3
- **Frontend Dashboard:** Streamlit
- **Machine Learning & NLP:** `scikit-learn` (`IsolationForest`, `TfidfVectorizer`), `numpy`, `pandas`
- **Graph Forensics:** `networkx`, `plotly`
- **Cryptographic Integrity:** `hashlib` (SHA-256)

---

## 🚀 Quick Local Run
```bash
git clone [https://github.com/sournakaleeswar/chakra-shield.git](https://github.com/sournakaleeswar/chakra-shield.git)
cd chakra-shield
pip install -r requirements.txt
streamlit run app.py
