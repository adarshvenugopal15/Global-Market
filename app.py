import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# ── PAGE SETUP ──
st.set_page_config(page_title="Pig Analytics", page_icon="🐷", layout="wide")

# ── TITLE BANNER ──
st.markdown(
    """
    <div style="background: linear-gradient(135deg, #FF6B6B, #4ECDC4); padding: 20px; border-radius: 10px; text-align: center; color: white;">
        <h1 style="margin:0;">🐷 Pig Analytics – Big Data Replica in Python</h1>
        <p style="margin:5px 0 0 0; font-size: 16px;">World Market Indices • Correlation Analysis • Sankey Diagram • AI Insights</p>
        <p style="margin:3px 0 0 0; font-size: 12px;">Apache Pig Operations Replicated | No API Key Required</p>
    </div>
    """,
    unsafe_allow_html=True
)
st.write("")

# ── 60 WORLD INDICES ──
INDICES = {
    "S&P 500": "^GSPC", "Dow Jones": "^DJI", "NASDAQ": "^IXIC",
    "Russell 2000": "^RUT", "NYSE Composite": "^NYA", "S&P 100": "^OEX",
    "S&P MidCap 400": "^MID", "VIX Index": "^VIX", "Semiconductor": "^SOX",
    "TSX Canada": "^GSPTSE", "IPC Mexico": "^MXX", "Wilshire 5000": "^W5000",
    "FTSE 100": "^FTSE", "DAX": "^GDAXI", "CAC 40": "^FCHI",
    "Euro Stoxx 50": "^STOXX50E", "AEX Amsterdam": "^AEX", "IBEX 35": "^IBEX",
    "FTSE MIB": "FTSEMIB.MI", "Swiss SMI": "^SSMI", "OMX Stockholm": "^OMX",
    "BEL 20": "^BFX", "ATX Austria": "^ATX", "PSI 20": "PSI20.LS",
    "OMX Helsinki": "^OMXH25", "Oslo OBX": "^OSEAX",
    "Nikkei 225": "^N225", "Hang Seng": "^HSI", "Shanghai Composite": "000001.SS",
    "Shenzhen Component": "399001.SZ", "CSI 300": "000300.SS", "Straits Times": "^STI",
    "ASX 200": "^AXJO", "All Ordinaries": "^AORD", "BSE Sensex": "^BSESN",
    "Nifty 50": "^NSEI", "KOSPI": "^KS11", "Taiwan Weighted": "^TWII",
    "Jakarta Composite": "^JKSE", "KLCI Malaysia": "^KLSE", "NZX 50": "^NZ50",
    "PSEi Philippines": "PSEI.PS", "SET Thailand": "^SET.BK",
    "Bovespa Brazil": "^BVSP", "MERVAL Argentina": "^MERV", "IPSA Chile": "^IPSA",
    "TA-125 Israel": "^TA125.TA", "JSE Top 40": "^J200.JO",
    "EFA International": "EFA", "EEM Emerging": "EEM", "VGK Europe ETF": "VGK",
    "VPL Pacific ETF": "VPL", "VWO EM ETF": "VWO", "SPY US ETF": "SPY"
}

REGIONS = {
    "S&P 500": "NA", "Dow Jones": "NA", "NASDAQ": "NA", "Russell 2000": "NA",
    "NYSE Composite": "NA", "S&P 100": "NA", "S&P MidCap 400": "NA", "VIX Index": "NA",
    "Semiconductor": "NA", "TSX Canada": "NA", "IPC Mexico": "NA", "Wilshire 5000": "NA",
    "FTSE 100": "EU", "DAX": "EU", "CAC 40": "EU", "Euro Stoxx 50": "EU",
    "AEX Amsterdam": "EU", "IBEX 35": "EU", "FTSE MIB": "EU", "Swiss SMI": "EU",
    "OMX Stockholm": "EU", "BEL 20": "EU", "ATX Austria": "EU", "PSI 20": "EU",
    "OMX Helsinki": "EU", "Oslo OBX": "EU",
    "Nikkei 225": "APAC", "Hang Seng": "APAC", "Shanghai Composite": "APAC",
    "Shenzhen Component": "APAC", "CSI 300": "APAC", "Straits Times": "APAC",
    "ASX 200": "APAC", "All Ordinaries": "APAC", "BSE Sensex": "APAC",
    "Nifty 50": "APAC", "KOSPI": "APAC", "Taiwan Weighted": "APAC",
    "Jakarta Composite": "APAC", "KLCI Malaysia": "APAC", "NZX 50": "APAC",
    "PSEi Philippines": "APAC", "SET Thailand": "APAC",
    "Bovespa Brazil": "SA", "MERVAL Argentina": "SA", "IPSA Chile": "SA",
    "TA-125 Israel": "MEA", "JSE Top 40": "MEA",
    "EFA International": "ETF", "EEM Emerging": "ETF", "VGK Europe ETF": "ETF",
    "VPL Pacific ETF": "ETF", "VWO EM ETF": "ETF", "SPY US ETF": "ETF"
}

REGION_COLORS = {
    "NA": "#1f77b4",
    "EU": "#2ca02c",
    "APAC": "#ff7f0e",
    "SA": "#d62728",
    "MEA": "#9467bd",
    "ETF": "#8c564b"
}

# ── SIDEBAR CONTROLS ──
with st.sidebar:
    st.header("🎛️ Parameters")
    period = st.selectbox("📅 Time Period", ["1mo", "3mo", "6mo", "1y", "2y"], index=3)
    preset = st.selectbox(
        "⚡ Quick Preset",
        ["Major Global 12", "Americas", "Europe", "Asia-Pacific", "All 54 Indices"]
    )
    threshold = st.slider("🎚️ Sankey Minimum |Correlation|", 0.1, 0.9, 0.5, 0.05)

    preset_map = {
        "Major Global 12": [
            "S&P 500", "NASDAQ", "Dow Jones", "FTSE 100", "DAX",
            "Nikkei 225", "Hang Seng", "BSE Sensex", "ASX 200",
            "Bovespa Brazil", "KOSPI", "CAC 40"
        ],
        "Americas": [
            "S&P 500", "NASDAQ", "Dow Jones", "Russell 2000", "VIX Index",
            "TSX Canada", "IPC Mexico", "Bovespa Brazil", "MERVAL Argentina", "SPY US ETF"
        ],
        "Europe": [
            "FTSE 100", "DAX", "CAC 40", "Euro Stoxx 50", "AEX Amsterdam",
            "IBEX 35", "Swiss SMI", "BEL 20", "ATX Austria", "VGK Europe ETF"
        ],
        "Asia-Pacific": [
            "Nikkei 225", "Hang Seng", "Shanghai Composite", "BSE Sensex", "Nifty 50",
            "KOSPI", "ASX 200", "Straits Times", "Taiwan Weighted", "VPL Pacific ETF"
        ],
        "All 54 Indices": list(INDICES.keys())
    }
    
    default_selection = preset_map[preset]
    selected = st.multiselect("🌍 Selected Markets", list(INDICES.keys()), default=default_selection)
    st.caption(f"Currently selected: **{len(selected)}** indices")

if len(selected) < 2:
    st.warning("⚠️ Please select at least 2 markets from the sidebar.")
    st.stop()

# ── DATA LOADING FUNCTION (Pig: LOAD) ──
@st.cache_data(ttl=3600, show_spinner=False)
def load_market_data(indices_list, time_period):
    data_dict = {}
    for name in indices_list:
        sym = INDICES.get(name)
        if sym:
            try:
                hist = yf.Ticker(sym).history(period=time_period)
                if hist is not None and len(hist) > 15:
                    data_dict[name] = hist["Close"]
            except Exception:
                pass
    return pd.DataFrame(data_dict)

with st.spinner("🐷 Processing data via Pig analytics replica..."):
    prices = load_market_data(selected, period)

if prices.empty or prices.shape[1] < 2:
    st.error("❌ Insufficient data returned for selection. Please adjust selection or period.")
    st.stop()

# Calculate returns & correlation
returns = prices.pct_change().dropna()
returns = returns.ffill().bfill()
corr = returns.corr()

# Flatten pairwise matrix
pairs = []
col_names = corr.columns.tolist()
for i in range(len(col_names)):
    for j in range(i + 1, len(col_names)):
        val = corr.iloc[i, j]
        pairs.append({
            "Market 1": col_names[i],
            "Market 2": col_names[j],
            "Correlation": val,
            "Abs_Corr": abs(val)
        })

pairs_df = pd.DataFrame(pairs).sort_values("Abs_Corr", ascending=False).reset_index(drop=True)

# ── TABS ──
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview & Heatmap", "🔀 Sankey Diagram", "🤖 AI Market Analysis", "🐷 Pig Latin Architecture"])

# ════════════════════════════════════════════════════════
# TAB 1: OVERVIEW & HEATMAP
# ════════════════════════════════════════════════════════
with tab1:
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Loaded Indices", prices.shape[1])
    m2.metric("Trading Records", len(returns))
    m3.metric("Pair Combinations", len(pairs_df))
    m4.metric("Mean Correlation", f"{pairs_df['Correlation'].mean():.3f}")

    st.subheader("🔥 Global Correlation Heatmap")
    fig_heat = go.Figure(go.Heatmap(
        z=corr.values,
        x=corr.columns,
        y=corr.index,
        colorscale="RdYlGn",
        zmid=0,
        zmin=-1,
        zmax=1,
        text=np.round(corr.values, 2),
        texttemplate="%{text}",
        textfont={"size": 8},
        hovertemplate="<b>%{x}</b> ↔ <b>%{y}</b><br>Correlation: %{z:.4f}<extra></extra>"
    ))
    fig_heat.update_layout(
        height=620,
        margin=dict(l=10, r=10, t=30, b=10),
        xaxis=dict(tickangle=90, tickfont=dict(size=9)),
        yaxis=dict(tickfont=dict(size=9))
    )
    st.plotly_chart(fig_heat, use_container_width=True)

    st.subheader("🏆 Top 10 Strongest Correlations")
    top10 = pairs_df.head(10)[["Market 1", "Market 2", "Correlation"]].copy()
    top10["Correlation"] = top10["Correlation"].round(4)
    st.dataframe(top10, use_container_width=True, hide_index=True)

# ════════════════════════════════════════════════════════
# TAB 2: SANKEY DIAGRAM
# ════════════════════════════════════════════════════════
with tab2:
    st.subheader("🔀 Global Inter-Market Correlation Flow")
    st.caption("🟢 Green Link = Positive Correlation | 🔴 Red Link = Inverse/Hedge | Thickness = Strength")

    sig_pairs = pairs_df[pairs_df["Abs_Corr"] >= threshold].head(90)
    if len(sig_pairs) == 0:
        fallback_val = float(pairs_df["Abs_Corr"].quantile(0.6))
        sig_pairs = pairs_df[pairs_df["Abs_Corr"] >= fallback_val].head(90)

    nodes = sorted(list(set(sig_pairs["Market 1"].tolist() + sig_pairs["Market 2"].tolist())))
    node_idx = {n: i for i, n in enumerate(nodes)}
    node_colors = [REGION_COLORS.get(REGIONS.get(n, "ETF"), "#999999") for n in nodes]

    srcs, tgts, vals, link_cols, labels = [], [], [], [], []
    for _, r in sig_pairs.iterrows():
        m1, m2, c = r["Market 1"], r["Market 2"], r["Correlation"]
        if m1 in node_idx and m2 in node_idx:
            srcs.append(node_idx[m1])
            tgts.append(node_idx[m2])
            vals.append(abs(c))
            op = max(0.2, min(0.75, abs(c)))
            if c > 0:
                link_cols.append(f"rgba(34, 139, 34, {op:.2f})")
            else:
                link_cols.append(f"rgba(220, 20, 60, {op:.2f})")
            labels.append(f"r = {c:.3f}")

    fig_sankey = go.Figure(go.Sankey(
        arrangement="snap",
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color="black", width=0.5),
            label=nodes,
            color=node_colors,
            hovertemplate="<b>%{label}</b><extra></extra>"
        ),
        link=dict(
            source=srcs,
            target=tgts,
            value=vals,
            color=link_cols,
            label=labels,
            hovertemplate="<b>%{source.label}</b> ↔ <b>%{target.label}</b><br>%{label}<extra></extra>"
        )
    ))

    fig_sankey.update_layout(
        height=680,
        margin=dict(l=15, r=15, t=30, b=15),
        font=dict(size=10)
    )
    st.plotly_chart(fig_sankey, use_container_width=True)

    # Legend display
    leg_cols = st.columns(len(REGION_COLORS))
    for i, (k, col) in enumerate(REGION_COLORS.items()):
        with leg_cols[i]:
            st.markdown(
                f"<div style='background-color:{col};color:white;text-align:center;padding:4px;border-radius:4px;font-size:11px;font-weight:bold;'>{k}</div>",
                unsafe_allow_html=True
            )

# ════════════════════════════════════════════════════════
# TAB 3: AI ANALYSIS (NO API KEY)
# ════════════════════════════════════════════════════════
with tab3:
    st.subheader("🤖 Rule-Based AI Analytical Engine")

    mean_corr = float(pairs_df["Correlation"].mean())
    high_corr_count = int(len(pairs_df[pairs_df["Correlation"] >= 0.7]))
    neg_corr_count = int(len(pairs_df[pairs_df["Correlation"] < 0]))
    total_pairs = max(len(pairs_df), 1)

    selected_regs = list(set([REGIONS.get(x, "ETF") for x in corr.columns]))
    diversification_score = max(0, min(100, int(100 - (mean_corr * 100) + (len(selected_regs) * 10))))

    if diversification_score >= 70:
        score_badge = "🟢 **OPTIMAL DIVERSIFICATION** (Low systemic co-movement)"
    elif diversification_score >= 40:
        score_badge = "🟡 **MODERATE DIVERSIFICATION** (Balanced global exposure)"
    else:
        score_badge = "🔴 **HIGH CONCENTRATION RISK** (Markets move in lockstep)"

    st.markdown(f"### Portfolio Diversification Health: `{diversification_score}/100`")
    st.markdown(score_badge)

    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown("**Core Metrics:**")
        st.write(f"- Global Average Correlation: `{mean_corr:.4f}`")
        st.write(f"- High Risk Redundant Pairs (r ≥ 0.70): `{high_corr_count}` ({high_corr_count / total_pairs * 100:.1f}%)")
        st.write(f"- Hedging / Negative Pairs (r < 0): `{neg_corr_count}` ({neg_corr_count / total_pairs * 100:.1f}%)")
        st.write(f"- Distinct Continents/Sectors: `{len(selected_regs)}` ({', '.join(selected_regs)})")

    with c_right:
        st.markdown("**Algorithmic Insights:**")
        if mean_corr > 0.65:
            st.warning("⚠️ **High Global Integration:** Heavy correlation across selected markets. Shocks in one market will cascade rapidly.")
        else:
            st.success("✅ **Favorable Dispersion:** Non-synchronized price discovery provides strong downside cushioning.")

        if neg_corr_count > 0:
            st.info("🛡️ **Active Hedges Detected:** Inverse co-movement assets present (e.g., VIX or distinct market regimes).")
        else:
            st.warning("⚠️ **Zero Negative Correlation:** Portfolio lacks an inherent structural market-neutral hedge.")

    st.divider()

    st.subheader("🔬 Deep Pairwise Inspection")
    col1, col2 = st.columns(2)
    with col1:
        p1 = st.selectbox("Market A", corr.columns.tolist(), index=0, key="pair_a")
    with col2:
        rem_opts = [x for x in corr.columns.tolist() if x != p1]
        p2 = st.selectbox("Market B", rem_opts, index=0, key="pair_b")

    if p1 and p2:
        c_val = float(corr.loc[p1, p2])
        r_a = REGIONS.get(p1, "Unknown")
        r_b = REGIONS.get(p2, "Unknown")

        if c_val >= 0.8:
            interp = "Near-identical movement. Redundant exposure; zero diversification benefit."
            action = "Consider holding only one to free up capital."
        elif c_val >= 0.5:
            interp = "Strong positive co-movement. Significant shared economic exposure."
            action = "Provides partial liquidity diversification but shared macro risk."
        elif c_val >= 0.1:
            interp = "Weak positive correlation. Ideal for portfolio stability."
            action = "Excellent complementary pairing to minimize overall drawdown."
        elif c_val >= -0.1:
            interp = "Completely uncorrelated. Pure statistical diversification."
            action = "Greatest volatility reduction benefits."
        else:
            interp = "Inverse co-movement. Counter-cyclical market pair."
            action = "Ideal natural hedging instrument."

        st.markdown(f"#### `{p1}` ({r_a}) ↔ `{p2}` ({r_b}) = **`{c_val:.4f}`**")
        st.write(f"- **Behavior:** {interp}")
        st.write(f"- **AI Recommendation:** {action}")

        # Rolling correlation plot
        if p1 in returns.columns and p2 in returns.columns:
            rolling_series = returns[p1].rolling(30).corr(returns[p2]).dropna()
            if not rolling_series.empty:
                fig_roll = go.Figure()
                fig_roll.add_trace(go.Scatter(
                    x=rolling_series.index,
                    y=rolling_series.values,
                    mode="lines",
                    name="30D Rolling Corr",
                    line=dict(color="#4ECDC4", width=2)
                ))
                fig_roll.add_hline(y=0, line_dash="dash", line_color="gray")
                fig_roll.update_layout(
                    title=f"30-Day Rolling Correlation: {p1} vs {p2}",
                    height=300,
                    margin=dict(l=10, r=10, t=30, b=10),
                    yaxis=dict(range=[-1.05, 1.05])
                )
                st.plotly_chart(fig_roll, use_container_width=True)

# ════════════════════════════════════════════════════════
# TAB 4: PIG LATIN ARCHITECTURE
# ════════════════════════════════════════════════════════
with tab4:
    st.subheader("🐷 Apache Pig ↔ Python Engine Translation")
    
    st.table(pd.DataFrame([
        {"Apache Pig Primitive": "LOAD", "Python Function": "yf.Ticker.history() / pd.read_csv()", "Pipeline Stage": "Data Ingestion"},
        {"Apache Pig Primitive": "FOREACH...GENERATE", "Python Function": "DataFrame.pct_change()", "Pipeline Stage": "Returns Computation"},
        {"Apache Pig Primitive": "CROSS", "Python Function": "itertools.combinations() / corr()", "Pipeline Stage": "Matrix Formulation"},
        {"Apache Pig Primitive": "GROUP BY", "Python Function": "DataFrame.groupby('Region')", "Pipeline Stage": "Regional Aggregation"},
        {"Apache Pig Primitive": "FILTER BY", "Python Function": "df[df['Abs_Corr'] >= threshold]", "Pipeline Stage": "Threshold Filtering"},
        {"Apache Pig Primitive": "ORDER BY", "Python Function": "df.sort_values('Abs_Corr', ascending=False)", "Pipeline Stage": "Ranking"},
        {"Apache Pig Primitive": "DUMP", "Python Function": "st.plotly_chart(fig_sankey)", "Pipeline Stage": "Sankey Flow Rendering"}
    ]))

    st.subheader("📜 Generated Pig Latin Execution Script")
    st.code(
        """
-- =======================================================
-- APACHE PIG PRODUCTION SCRIPT: WORLD INDICES CORRELATION
-- =======================================================

-- 1. Ingest historical tick feeds from HDFS
raw_data = LOAD 'hdfs:///data/indices/*.csv' 
    USING PigStorage(',') 
    AS (date:chararray, symbol:chararray, close:double);

-- 2. Clean null records & order by timestamp
clean_data = FILTER raw_data BY close IS NOT NULL AND close > 
