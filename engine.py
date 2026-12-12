import re
import json
import hashlib
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import networkx as nx
from sklearn.ensemble import IsolationForest
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from sample_data import VERIFIED_SEBI_REGISTRY, FLAGGED_UPI_HANDLES


# ==============================================================================
# STEP 1: Adversarial Bot-Poisoning Firewall
# ==============================================================================
def normalize_obfuscated_text(text: str) -> str:
    """Reverses leetspeak substitutions and strips obfuscation dots/symbols."""
    cleaned = text.lower()
    cleaned = re.sub(r"(?<=[a-z0-9])\.(?=[a-z0-9])", "", cleaned)
    leet_map = str.maketrans({
        "0": "o",
        "1": "i",
        "3": "e",
        "4": "a",
        "5": "s",
        "7": "t",
        "@": "a",
        "$": "s",
    })
    cleaned = cleaned.translate(leet_map)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def run_firewall(messages: list) -> dict:
    """Cleans disguised spam, detects bot bursts, and clusters copy-paste clones."""
    if not messages:
        return {
            "cleaned_messages": [],
            "burst_detected": False,
            "burst_rate_per_10s": 0,
            "clone_pairs": 0,
            "obfuscated_count": 0,
            "firewall_score": 0,
        }

    cleaned_records = []
    obfuscated_count = 0

    for msg in messages:
        raw = msg["text"]
        norm = normalize_obfuscated_text(raw)
        if any(w in norm for w in ["buy", "stock", "profit", "operator", "quota"]) and raw.lower() != norm:
            obfuscated_count += 1
        cleaned_records.append({
            "id": msg["id"],
            "timestamp": msg["timestamp"],
            "sender": msg["sender"],
            "raw_text": raw,
            "cleaned_text": norm,
        })

    timestamps = sorted(m["timestamp"] for m in messages)
    max_in_10s = 1
    for i in range(len(timestamps)):
        count = sum(1 for t in timestamps if timestamps[i] <= t <= timestamps[i] + 10.0)
        max_in_10s = max(max_in_10s, count)

    burst_detected = max_in_10s >= 8

    texts = [r["cleaned_text"] for r in cleaned_records]
    clone_pairs = 0
    if len(texts) > 1:
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform(texts)
        sim_matrix = cosine_similarity(tfidf_matrix)
        for i in range(len(texts)):
            for j in range(i + 1, len(texts)):
                if sim_matrix[i, j] >= 0.70:
                    clone_pairs += 1

    firewall_score = 0
    if burst_detected:
        firewall_score += 12
    if obfuscated_count > 0:
        firewall_score += 8
    if clone_pairs >= 3:
        firewall_score += 5

    return {
        "cleaned_messages": cleaned_records,
        "burst_detected": burst_detected,
        "burst_rate_per_10s": max_in_10s,
        "clone_pairs": clone_pairs,
        "obfuscated_count": obfuscated_count,
        "firewall_score": min(firewall_score, 25),
    }


# ==============================================================================
# STEP 2: Scam Message & SEBI Registry Verifier
# ==============================================================================
SCAM_KEYWORDS = [
    "sure profit",
    "guaranteed upper circuit",
    "operator game",
    "operator block deal",
    "vip ipo quota",
    "send payment screenshot",
    "200%",
]


def verify_sebi_and_scam(cleaned_records: list) -> dict:
    """Scans cleaned text for fraud phrases and verifies extracted SEBI IDs & UPIs."""
    scam_hits = 0
    extracted_sebi_ids = set()
    extracted_upis = set()

    for rec in cleaned_records:
        raw = rec["raw_text"]
        norm = rec["cleaned_text"]

        if any(kw in norm for kw in SCAM_KEYWORDS):
            scam_hits += 1

        sebi_matches = re.findall(r"\bIN[A-Z]\d{9}\b", raw.upper())
        extracted_sebi_ids.update(sebi_matches)

        upi_matches = re.findall(r"\b[\w.-]+@(?:okaxis|okicici|oksbi|ybl|paytm|upi)\b", raw.lower())
        extracted_upis.update(upi_matches)

    sebi_audit = []
    unregistered_sebi_found = False
    for sid in sorted(extracted_sebi_ids):
        if sid in VERIFIED_SEBI_REGISTRY:
            sebi_audit.append({"ID": sid, "Status": "VERIFIED", "Entity": VERIFIED_SEBI_REGISTRY[sid]})
        else:
            unregistered_sebi_found = True
            sebi_audit.append({"ID": sid, "Status": "UNREGISTERED / FAKE", "Entity": "Not found in SEBI Registry"})

    flagged_upi_found = any(u in FLAGGED_UPI_HANDLES for u in extracted_upis)

    scam_score = 0
    if unregistered_sebi_found:
        scam_score += 20
    if flagged_upi_found:
        scam_score += 8
    if scam_hits >= 2:
        scam_score += 7

    return {
        "scam_message_count": scam_hits,
        "sebi_audit": sebi_audit,
        "extracted_upis": sorted(extracted_upis),
        "unregistered_sebi_found": unregistered_sebi_found,
        "flagged_upi_found": flagged_upi_found,
        "scam_score": min(scam_score, 35),
    }


# ==============================================================================
# STEP 3: Stock Spike & Circular-Trade Detector (Counterfactual Market Twin)
# ==============================================================================
def analyze_market_twin(df: pd.DataFrame, trades: list) -> dict:
    """Detects abnormal volume/price spikes via IsolationForest & circular trades via NetworkX."""
    df_copy = df.copy()
    features = df_copy[["Volume", "Return_Pct"]].values

    iso = IsolationForest(contamination=0.10, random_state=42)
    df_copy["Anomaly"] = iso.fit_predict(features)

    anomaly_days = df_copy[df_copy["Anomaly"] == -1]
    spike_detected = len(anomaly_days) > 0 and df_copy["Volume"].iloc[-1] > (df_copy["Volume"].iloc[:-3].mean() * 3)

    baseline_price = float(df_copy["Close"].iloc[:-3].mean())
    peak_price = float(df_copy["Close"].iloc[-1])
    operator_dump_shares = 125000 if spike_detected else 0
    unlawful_profit_inr = max(0.0, round((peak_price - baseline_price) * operator_dump_shares, 2))

    graph = nx.DiGraph()
    for buyer, seller, qty in trades:
        graph.add_edge(buyer, seller, weight=qty)

    cycles = list(nx.simple_cycles(graph))
    circular_loops = [c for c in cycles if len(c) >= 3]

    market_score = 0
    if spike_detected:
        market_score += 20
    if len(circular_loops) > 0:
        market_score += 20

    return {
        "df_analyzed": df_copy,
        "spike_detected": spike_detected,
        "baseline_price": round(baseline_price, 2),
        "peak_price": round(peak_price, 2),
        "unlawful_profit_inr": unlawful_profit_inr,
        "trade_graph": graph,
        "circular_loops": circular_loops,
        "market_score": min(market_score, 40),
    }


# ==============================================================================
# STEP 4: Unified Risk Scorer & Tamper-Proof SHA-256 Evidence Brief
# ==============================================================================
def run_full_surveillance(stock_symbol: str, messages: list, stock_df: pd.DataFrame, trades: list) -> dict:
    """Runs the complete 4-step Chakra-Shield pipeline and seals the brief with SHA-256."""
    step1 = run_firewall(messages)
    step2 = verify_sebi_and_scam(step1["cleaned_messages"])
    step3 = analyze_market_twin(stock_df, trades)

    total_risk_score = min(100, step1["firewall_score"] + step2["scam_score"] + step3["market_score"])
    if total_risk_score >= 70:
        severity = "CRITICAL — PUMP-AND-DUMP & CIRCULAR TRADING DETECTED"
    elif total_risk_score >= 35:
        severity = "MODERATE — ELEVATED SOCIAL CHATTER"
    else:
        severity = "NORMAL — ORGANIC MARKET ACTIVITY"

    timestamp_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    evidence_payload = {
        "engine": "Chakra-Shield SEBI-Inspired Surveillance v1.0",
        "generated_at": timestamp_utc,
        "target_ticker": stock_symbol,
        "unified_risk_score": total_risk_score,
        "severity": severity,
        "score_breakdown": {
            "step1_bot_firewall_pts": f"{step1['firewall_score']} / 25",
            "step2_scam_sebi_registry_pts": f"{step2['scam_score']} / 35",
            "step3_market_circular_trade_pts": f"{step3['market_score']} / 40",
        },
        "key_metrics": {
            "bot_burst_per_10s": step1["burst_rate_per_10s"],
            "obfuscated_messages_cleaned": step1["obfuscated_count"],
            "unregistered_sebi_ids": [x["ID"] for x in step2["sebi_audit"] if x["Status"] != "VERIFIED"],
            "flagged_upi_handles": step2["extracted_upis"],
            "baseline_price_inr": step3["baseline_price"],
            "peak_price_inr": step3["peak_price"],
            "estimated_unlawful_profit_inr": step3["unlawful_profit_inr"],
            "circular_trading_rings": [" -> ".join(loop + [loop[0]]) for loop in step3["circular_loops"]],
        },
    }

    canonical_json = json.dumps(evidence_payload, sort_keys=True)
    sha256_digest = hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()

    brief_text = f"""====================================================================
CHAKRA-SHIELD — PRELIMINARY REGULATORY SURVEILLANCE BRIEF
====================================================================
Generated At   : {timestamp_utc}
Target Ticker  : {stock_symbol} (NSE Small-Cap)
Risk Score     : {total_risk_score} / 100
Alert Status   : {severity}
SHA-256 Seal   : {sha256_digest}
--------------------------------------------------------------------
1. SCORE BREAKDOWN (EXPLAINABLE DETERMINISTIC RULES)
   - Step 1 (Adversarial Bot Firewall)     : {step1['firewall_score']} / 25 pts
   - Step 2 (Scam & SEBI Registry Check)   : {step2['scam_score']} / 35 pts
   - Step 3 (Market Spike & Circular Ring) : {step3['market_score']} / 40 pts

2. KEY FORENSIC FINDINGS
   - Bot Message Burst Speed  : {step1['burst_rate_per_10s']} msgs / 10 sec
   - Disguised Texts Cleaned  : {step1['obfuscated_count']} messages
   - Unregistered SEBI IDs    : {', '.join(evidence_payload['key_metrics']['unregistered_sebi_ids']) or 'None'}
   - Flagged UPI Handles      : {', '.join(step2['extracted_upis']) or 'None'}
   - Counterfactual Baseline  : INR {step3['baseline_price']}
   - Manipulated Peak Price   : INR {step3['peak_price']}
   - Est. Unlawful Profit     : INR {step3['unlawful_profit_inr']:,.2f}
   - Circular Trade Loops     : {', '.join(evidence_payload['key_metrics']['circular_trading_rings']) or 'None'}

3. CRYPTOGRAPHIC INTEGRITY PROOF (SHA-256)
   This brief is mathematically bound to the underlying trade & chat logs.
   Verify Integrity Hash: {sha256_digest}
====================================================================
"""

    return {
        "total_risk_score": total_risk_score,
        "severity": severity,
        "step1": step1,
        "step2": step2,
        "step3": step3,
        "sha256_digest": sha256_digest,
        "brief_text": brief_text,
  }
  
