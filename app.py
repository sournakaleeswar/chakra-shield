import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from sample_data import (
    NORMAL_MESSAGES,
    ATTACK_MESSAGES,
    NORMAL_TRADES,
    ATTACK_TRADES,
    get_stock_data,
)
from engine import run_full_surveillance

st.set_page_config(
    page_title="Chakra-Shield | SEBI-Inspired Surveillance",
    page_icon="🛡️",
    layout="wide",
)

# Header
st.title("🛡️ Chakra-Shield: AI Stock Manipulation Surveillance")
st.caption("SEBI-Inspired RegTech Engine — Adversarial Bot Firewall, Market Anomaly Twin & SHA-256 Evidence Ledger")

# Sidebar Control Panel
st.sidebar.header("⚙️ Live Demo Controls")
attack_mode = st.sidebar.toggle(
    "🚨 Simulate Bot-Poisoning & Pump Attack",
    value=False,
    help="Switch between normal market activity and a coordinated WhatsApp/Telegram pump-and-dump attack.",
)
ticker = st.sidebar.selectbox("Target NSE Small-Cap Ticker", ["KAVIS-TECH (NSE)"])
st.sidebar.markdown("---")
st.sidebar.info(
    "**Demo Flow for Judges:**\n"
    "1. Start in **Normal** mode (0/100).\n"
    "2. Toggle **Simulate Attack** ON.\n"
    "3. Inspect the 4 pipeline tabs.\n"
    "4. Download the **SHA-256 Brief**."
)

# Run Surveillance Pipeline
messages = ATTACK_MESSAGES if attack_mode else NORMAL_MESSAGES
trades = ATTACK_TRADES if attack_mode else NORMAL_TRADES
stock_df = get_stock_data(attack_mode=attack_mode)
result = run_full_surveillance(ticker, messages, stock_df, trades)

# Top KPI Banner
score = result["total_risk_score"]
col1, col2, col3, col4 = st.columns(4)
col1.metric("Unified Manipulation Risk", f"{score} / 100", delta="CRITICAL" if score >= 70 else "NORMAL", delta_color="inverse")
col2.metric("Bot Burst Speed", f"{result['step1']['burst_rate_per_10s']} msgs / 10s")
col3.metric("Circular Trade Rings", f"{len(result['step3']['circular_loops'])} detected")
col4.metric("Est. Unlawful Profit", f"₹{result['step3']['unlawful_profit_inr']:,.0f}")

if score >= 70:
    st.error(f"🚨 **ALERT:** {result['severity']}")
else:
    st.success(f"✅ **STATUS:** {result['severity']}")

# 4-Step Pipeline Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "1️⃣ Bot Firewall",
    "2️⃣ SEBI & UPI Check",
    "3️⃣ Market Twin & Graph",
    "4️⃣ SHA-256 Evidence Brief",
])

# --- TAB 1: Adversarial Bot-Poisoning Firewall ---
with tab1:
    st.subheader("Step 1: Adversarial Bot-Poisoning Firewall")
    c1, c2, c3 = st.columns(3)
    c1.metric("Firewall Score", f"{result['step1']['firewall_score']} / 25")
    c2.metric("Disguised Texts Cleaned", result["step1"]["obfuscated_count"])
    c3.metric("Copy-Paste Clone Pairs (TF-IDF)", result["step1"]["clone_pairs"])

    st.markdown("**Before vs. After Firewall Normalization:**")
    msg_df = pd.DataFrame(result["step1"]["cleaned_messages"])[["sender", "timestamp", "raw_text", "cleaned_text"]]
    st.dataframe(msg_df, use_container_width=True)

# --- TAB 2: Scam NLP & SEBI Registry Verifier ---
with tab2:
    st.subheader("Step 2: Scam Phrase & SEBI Registry Verification")
    c1, c2, c3 = st.columns(3)
    c1.metric("Scam & Registry Score", f"{result['step2']['scam_score']} / 35")
    c2.metric("Scam Keyword Hits", result["step2"]["scam_message_count"])
    c3.metric("Flagged UPIs Found", len(result["step2"]["extracted_upis"]))

    st.markdown("**Extracted SEBI Registration IDs Audit:**")
    if result["step2"]["sebi_audit"]:
        st.table(pd.DataFrame(result["step2"]["sebi_audit"]))
    else:
        st.info("No SEBI registration IDs detected in current message feed.")

    st.markdown("**Extracted Payment UPI Handles:**")
    if result["step2"]["extracted_upis"]:
        st.warning(", ".join(result["step2"]["extracted_upis"]))
    else:
        st.success("No suspicious UPI payment handles detected.")

# --- TAB 3: Counterfactual Market Twin & Circular-Trading Graph ---
with tab3:
    st.subheader("Step 3: Price/Volume Anomaly (IsolationForest) & Circular Trading (NetworkX)")
    df_an = result["step3"]["df_analyzed"]

    # Dual-panel Price & Volume Chart
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08, subplot_titles=("Closing Price (₹)", "Trading Volume (Red = IsolationForest Anomaly)"))
    fig.add_trace(go.Scatter(x=df_an["Date"], y=df_an["Close"], mode="lines+markers", name="Close Price", line=dict(color="#00CC96")), row=1, col=1)

    colors = ["#EF553B" if a == -1 else "#636EFA" for a in df_an["Anomaly"]]
    fig.add_trace(go.Bar(x=df_an["Date"], y=df_an["Volume"], name="Volume", marker_color=colors), row=2, col=1)
    fig.update_layout(height=420, showlegend=False, margin=dict(l=20, r=20, t=40, b=20))
    st.plotly_chart(fig, use_container_width=True)

    # Circular Trading Network Graph
    st.markdown("**Broker Trade Ledger — Circular Trading Network Graph:**")
    G = result["step3"]["trade_graph"]
    pos = nx.spring_layout(G, seed=42)

    cycle_edges = set()
    for loop in result["step3"]["circular_loops"]:
        for idx in range(len(loop)):
            cycle_edges.add((loop[idx], loop[(idx + 1) % len(loop)]))

    edge_x_norm, edge_y_norm = [], []
    edge_x_cyc, edge_y_cyc = [], []
    for u, v in G.edges():
        x0, y0 = pos[u]
        x1, y1 = pos[v]
        if (u, v) in cycle_edges:
            edge_x_cyc += [x0, x1, None]
            edge_y_cyc += [y0, y1, None]
        else:
            edge_x_norm += [x0, x1, None]
            edge_y_norm += [y0, y1, None]

    fig_net = go.Figure()
    fig_net.add_trace(go.Scatter(x=edge_x_norm, y=edge_y_norm, mode="lines", line=dict(width=2, color="#888"), hoverinfo="none", name="Normal Trade"))
    fig_net.add_trace(go.Scatter(x=edge_x_cyc, y=edge_y_cyc, mode="lines", line=dict(width=4, color="#EF553B"), hoverinfo="none", name="Circular Loop"))

    node_x, node_y, node_text, node_color = [], [], [], []
    cycle_nodes = {n for loop in result["step3"]["circular_loops"] for n in loop}
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        node_text.append(node)
        node_color.append("#EF553B" if node in cycle_nodes else "#00CC96")

    fig_net.add_trace(go.Scatter(
        x=node_x, y=node_y, mode="markers+text", text=node_text, textposition="top center",
        marker=dict(size=22, color=node_color, line=dict(width=2, color="white")),
        name="Accounts",
    ))
    fig_net.update_layout(height=360, showlegend=True, xaxis=dict(visible=False), yaxis=dict(visible=False), margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig_net, use_container_width=True)

# --- TAB 4: Tamper-Proof SHA-256 Case Brief ---
with tab4:
    st.subheader("Step 4: Tamper-Proof Regulatory Case Brief (SHA-256)")
    st.code(f"SHA-256 Integrity Digest: {result['sha256_digest']}", language="text")
    st.text_area("Preliminary Surveillance Brief Preview", result["brief_text"], height=320)
    st.download_button(
        label="⬇️ Download SHA-256 Verified Case Brief (.txt)",
        data=result["brief_text"],
        file_name="chakra_shield_sebi_brief.txt",
        mime="text/plain",
)
  
