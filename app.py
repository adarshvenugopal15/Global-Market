import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# ── PAGE SETUP ──
st.set_page_config(page_title="Pig Analytics", page_icon="🐷", layout="wide")

# ── TITLE BANNER ──
st.markdown(
    '<div style="background: linear-gradient(135deg, #FF6B6B, #4ECDC4); padding: 18px; border-radius: 8px; text-align: center; color: white;">'
    '<h1 style="margin:0;">🐷 Pig Analytics – Big Data Replica in Python</h1>'
    '<p style="margin:5px 0 0 0; font-size: 15px;">World Market Indices • Correlation Analysis • Sankey Diagram • AI Insights</p>'
    '<p style="margin:2px 0 0 0; font-size: 12px;">Apache Pig Operations Replicated | No API Key Required</p>'
    '</div>',
    unsafe_allow_html=True
)
st.write("")

# ── 60 WORLD INDICES DICTIONARY ──
INDICES = {
    "S&P 500": "^GSPC", "Dow Jones": "^DJI", "NASDAQ": "^IXIC",
    "Russell 2000": "^RUT", "NYSE Composite": "^NYA", "S&P 100": "^OEX",
    "S&P MidCap 400": "^MID", "VIX Volatility": "^VIX", "PHLX Semiconductor": "^SOX",
    "TSX Canada": "^GSPTSE", "IPC Mexico": "^MXX", "Wilshire 5000": "^W5000",
    "FTSE 100": "^FTSE", "DAX 40": "^GDAXI", "CAC 40": "^FCHI",
    "Euro Stoxx 50": "^STOXX50E", "AEX Amsterdam": "^AEX", "IBEX 35": "^IBEX",
    "FTSE MIB": "FTSEMIB.MI", "Swiss SMI": "^SSMI", "OMX Stockholm": "^OMX",
    "BEL 20": "^BFX", "ATX Austria": "^ATX", "PSI 20": "PSI20.LS",
    "OMX Helsinki": "^OMXH25", "Oslo OBX": "^OSEAX",
    "Nikkei 225": "^N225", "Hang Seng": "^HSI", "Shanghai Composite": "000001.SS",
    "Shenzhen Component": "399001.SZ", "CSI 300": "000300.SS", "Straits Times": "^STI",
    "ASX 200": "^AXJO", "All Ordinaries": "^AORD", "BSE Sensex": "^BSESN",
    "Nifty 50": "^NSEI", "KOSPI Korea": "^KS11", "Taiwan Weighted": "^TWII",
    "Jakarta Composite": "^JKSE", "KLCI Malaysia": "^KLSE", "NZX 50": "^NZ50",
    "PSEi Philippines": "PSEI.PS", "SET Thailand": "^SET.BK",
    "Bovespa Brazil": "^BVSP", "MERVAL Argentina": "^MERV", "IPSA Chile": "^IPSA",
    "TA-125 Israel": "^TA125.TA", "JSE Top 40": "^J200.JO",
    "EFA Intl ETF": "EFA", "EEM Emerging ETF": "EEM", "VGK Europe ETF": "VGK",
    "VPL Pacific ETF": "VPL", "VWO EM ETF": "VWO", "SPY S&P500 ETF": "SPY"
}

REGIONS = {
    "S&P 500": "NA", "Dow Jones": "NA", "NASDAQ": "NA", "Russell 2000": "NA",
    "NYSE Composite": "NA", "S&P 100": "NA", "S&P MidCap 400": "NA", "VIX Volatility": "NA",
    "PHLX Semiconductor": "NA", "TSX Canada": "NA", "IPC Mexico": "NA", "Wilshire 5000": "NA",
    "FTSE 100": "EU", "DAX 40": "EU", "CAC 40": "EU", "Euro Stoxx 50": "EU",
    "AEX Amsterdam": "EU", "IBEX 35": "EU", "FTSE MIB": "EU", "Swiss SMI": "EU",
    "OMX Stockholm": "EU", "BEL 20": "EU", "ATX Austria": "EU", "PSI 20": "EU",
    "OMX Helsinki": "EU", "Oslo OBX": "EU",
    "Nikkei 225": "APAC", "Hang Seng": "APAC", "Shanghai Composite": "APAC",
    "Shenzhen Component": "APAC", "CSI 300": "APAC", "Straits Times": "APAC",
    "ASX 200": "APAC", "All Ordinaries": "APAC", "BSE Sensex": "APAC",
    "Nifty 50": "APAC", "KOSPI Korea": "APAC", "Taiwan Weighted": "APAC",
    "Jakarta Composite": "APAC", "KLCI Malaysia": "APAC", "NZX 50": "APAC",
    "PSEi Philippines": "APAC", "SET Thailand": "APAC",
    "Bovespa Brazil": "SA", "MERVAL Argentina": "SA", "IPSA Chile": "SA",
    "TA-125 Israel": "MEA", "JSE Top 40": "MEA",
    "EFA Intl ETF": "ETF", "EEM Emerging ETF": "ETF", "VGK Europe ETF": "ETF",
    "VPL Pacific ETF": "ETF", "VWO EM ETF": "ETF", "SPY S&P500 ETF": "ETF"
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
    st.header("🎛️ Control Panel")
    period = st.selectbox("📅 Time Horizon", ["1mo", "3mo", "6mo", "1y", "2y"], index=3)
    preset = st.selectbox(
        "⚡ Preset Selection",
        ["Global Key 12", "Americas Core", "Europe Major", "Asia-Pacific", "All Indices"]
    )
    threshold = st.slider("🎚️ Min |Correlation| for Sankey", 0.1, 0.9, 0.45, 0.05)

    preset_map = {
        "Global Key 12": [
            "S&P 500", "NASDAQ", "Dow Jones", "FTSE 100", "DAX 40",
            "Nikkei 225", "Hang Seng", "BSE Sensex", "ASX 200",
            "Bovespa Brazil", "KOSPI Korea", "CAC 40"
        ],
        "Americas Core": [
            "S&P 500", "NASDAQ", "Dow Jones", "Russell 2000", "VIX Volatility",
            "TSX Canada", "IPC Mexico", "Bovespa Brazil", "MERVAL Argentina", "SPY S&P500 ETF"
        ],
        "Europe Major": [
            "FTSE 100", "DAX 40", "CAC 40", "Euro Stoxx 50", "AEX Amsterdam",
            "IBEX 35", "Swiss SMI", "BEL 20", "ATX Austria", "VGK Europe ETF"
        ],
        "Asia-Pacific": [
            "Nikkei 225", "Hang Seng", "Shanghai Composite", "BSE Sensex", "Nifty 50",
            "KOSPI Korea", "ASX 200", "Straits Times", "Taiwan Weighted", "VPL Pacific ETF"
        ],
        "All Indices": list(INDICES.keys())
    }

    selected = st.multiselect("🌍 Active Markets", list(INDICES.keys()), default=preset_map[preset])
    st.caption("Selected Markets: " + str(len(selected)))

if len(selected) < 2:
    st.warning("⚠️ Please select at least 2 markets from the sidebar.")
    st.stop()

# ── DATA INGESTION ENGINE (Pig: LOAD) ──
@st.cache_data(ttl=3600, show_spinner=False)
def fetch_indices_data(names, selected_period):
    data = {}
    for name in names:
        ticker = INDICES.get(name)
        if ticker:
            try:
                hist = yf.Ticker(ticker).history(period=selected_period)
                if hist is not None and len(hist) > 10:
                    data[name] = hist["Close"]
            except Exception:
                pass
    df = pd.DataFrame(data)
    # Forward-fill then backfill to synchronize holiday mismatches
    df = df.ffill().bfill()
    return df

with st.spinner("🐷 Processing via Apache Pig Analytics Engine Replica..."):
    prices_df = fetch_indices_data(selected, period)

if prices_df.empty or prices_df.shape[1] < 2:
    st.error("❌ Failed to fetch enough market records. Please adjust selected markets or timeframe.")
    st.stop()

# Compute Daily Returns (Pig: FOREACH...GENERATE)
returns_df = prices_df.pct_change().dropna()
returns_df = returns_df.replace([np.inf, -np.inf], np.nan).dropna(how="all")

# Drop any column that has zero standard deviation (constant prices cause NaN in Pearson corr)
valid_cols = [c for c in returns_df.columns if returns_df[c].std() > 1e-8]
returns_df = returns_df[valid_cols]

if returns_df.shape[1] < 2:
    st.error("❌ Not enough non-constant price series returned. Please select additional markets.")
    st.stop()

# Compute Pairwise Pearson Correlation (Pig: CROSS + CORR)
corr_matrix = returns_df.corr().fillna(0.0)

# Flatten matrix into sorted pairs (Pig: FLATTEN + ORDER BY)
pair_records = []
all_cols = corr_matrix.columns.tolist()
for i in range(len(all_cols)):
    for j in range(i + 1, len(all_cols)):
        raw_val = corr_matrix.iloc[i, j]
        val = 0.0 if (pd.isna(raw_val) or not np.isfinite(raw_val)) else float(raw_val)
        pair_records.append({
            "Market 1": all_cols[i],
            "Market 2": all_cols[j],
            "Correlation": val,
            "Abs_Corr": abs(val)
        })

pairs_df = pd.DataFrame(pair_records)
if not pairs_df.empty:
    pairs_df = pairs_df.sort_values("Abs_Corr", ascending=False).reset_index(drop=True)
else:
    pairs_df = pd.DataFrame(columns=["Market 1", "Market 2", "Correlation", "Abs_Corr"])

# ── APPLICATION TABS ──
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview & Heatmap", "🔀 Sankey Diagram", "🤖 AI Market Analysis", "🐷 Pig Latin Architecture"])

# ════════════════════════════════════════════════════════
# TAB 1: OVERVIEW & HEATMAP
# ════════════════════════════════════════════════════════
with tab1:
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric("Loaded Markets", prices_df.shape[1])
    kpi2.metric("Trading Records", len(returns_df))
    kpi3.metric("Pair Formulations", len(pairs_df))
    
    mean_corr_val = 0.0 if pairs_df.empty else float(pairs_df["Correlation"].mean())
    if not np.isfinite(mean_corr_val):
        mean_corr_val = 0.0
    kpi4.metric("Mean Correlation", "{:.3f}".format(mean_corr_val))

    st.subheader("🔥 Global Cross-Market Correlation Heatmap")
    fig_heat = go.Figure(go.Heatmap(
        z=corr_matrix.values,
        x=corr_matrix.columns,
        y=corr_matrix.index,
        colorscale="RdYlGn",
        zmid=0,
        zmin=-1,
        zmax=1,
        text=np.round(corr_matrix.values, 2),
        texttemplate="%{text}",
        textfont={"size": 8},
        hovertemplate="<b>%{x}</b> ↔ <b>%{y}</b><br>Correlation: %{z:.4f}<extra></extra>"
    ))
    fig_heat.update_layout(
        height=600,
        margin=dict(l=10, r=10, t=25, b=10),
        xaxis=dict(tickangle=90, tickfont=dict(size=9)),
        yaxis=dict(tickfont=dict(size=9))
    )
    st.plotly_chart(fig_heat)

    st.subheader("🏆 Top Correlated Pairs")
    if not pairs_df.empty:
        top_pairs_display = pairs_df.head(10)[["Market 1", "Market 2", "Correlation"]].copy()
        top_pairs_display["Correlation"] = top_pairs_display["Correlation"].round(4)
        st.dataframe(top_pairs_display, hide_index=True)
    else:
        st.info("No pairs available.")

# ════════════════════════════════════════════════════════
# TAB 2: SANKEY DIAGRAM
# ════════════════════════════════════════════════════════
with tab2:
    st.subheader("🔀 Global Inter-Market Flow Network (Sankey Diagram)")
    st.caption("🟢 Green Flow = Positive Co-Movement | 🔴 Red Flow = Inverse / Hedging Channel | Width = Strength")

    sig_pairs = pairs_df[pairs_df["Abs_Corr"] >= threshold].head(90)
    if len(sig_pairs) == 0 and not pairs_df.empty:
        fallback = float(pairs_df["Abs_Corr"].quantile(0.6))
        sig_pairs = pairs_df[pairs_df["Abs_Corr"] >= fallback].head(90)

    if not sig_pairs.empty:
        nodes = sorted(list(set(sig_pairs["Market 1"].tolist() + sig_pairs["Market 2"].tolist())))
        node_to_idx = {n: i for i, n in enumerate(nodes)}
        node_colors = [REGION_COLORS.get(REGIONS.get(n, "ETF"), "#999999") for n in nodes]

        sources, targets, values, link_colors, hover_labels = [], [], [], [], []
        for _, row in sig_pairs.iterrows():
            m1 = row["Market 1"]
            m2 = row["Market 2"]
            c_val = float(row["Correlation"])

            if m1 in node_to_idx and m2 in node_to_idx:
                sources.append(node_to_idx[m1])
                targets.append(node_to_idx[m2])
                values.append(max(abs(c_val), 0.01))
                opacity = max(0.2, min(0.75, abs(c_val)))

                if c_val > 0:
                    link_colors.append("rgba(34, 139, 34, {:.2f})".format(opacity))
                else:
                    link_colors.append("rgba(220, 20, 60, {:.2f})".format(opacity))

                hover_labels.append("r = {:.3f}".format(c_val))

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
                source=sources,
                target=targets,
                value=values,
                color=link_colors,
                label=hover_labels,
                hovertemplate="<b>%{source.label}</b> ↔ <b>%{target.label}</b><br>%{label}<extra></extra>"
            )
        ))

        fig_sankey.update_layout(
            height=660,
            margin=dict(l=10, r=10, t=30, b=10),
            font=dict(size=10)
        )
        st.plotly_chart(fig_sankey)
    else:
        st.warning("No significant relationships found matching threshold. Lower threshold in sidebar.")

    # Regional Legend
    leg_cols = st.columns(len(REGION_COLORS))
    for i, (k, col) in enumerate(REGION_COLORS.items()):
        with leg_cols[i]:
            st.markdown(
                '<div style="background-color:' + col + '; color:white; text-align:center; padding:4px; border-radius:4px; font-size:11px; font-weight:bold;">' + k + '</div>',
                unsafe_allow_html=True
            )

# ════════════════════════════════════════════════════════
# TAB 3: AI ANALYSIS (NO API KEY)
# ════════════════════════════════════════════════════════
with tab3:
    st.subheader("🤖 Algorithmic AI Market Insights (Rule-Based Engine)")

    # Safe statistical extractions protected against NaN
    if not pairs_df.empty:
        raw_avg = pairs_df["Correlation"].mean()
        avg_corr = 0.0 if (pd.isna(raw_avg) or not np.isfinite(raw_avg)) else float(raw_avg)
        high_corr_count = int(len(pairs_df[pairs_df["Correlation"] >= 0.70]))
        neg_corr_count = int(len(pairs_df[pairs_df["Correlation"] < 0]))
        total_combinations = max(len(pairs_df), 1)
    else:
        avg_corr = 0.0
        high_corr_count = 0
        neg_corr_count = 0
        total_combinations = 1

    regions_selected = list(set([REGIONS.get(m, "ETF") for m in corr_matrix.columns]))
    
    # Fully protected diversification score calculation
    score_raw = 100.0 - (avg_corr * 100.0) + (float(len(regions_selected)) * 10.0)
    if pd.isna(score_raw) or not np.isfinite(score_raw):
        diversification_score = 50
    else:
        diversification_score = int(max(0.0, min(100.0, score_raw)))

    if diversification_score >= 70:
        score_badge = "🟢 **OPTIMAL DIVERSIFICATION** (Strong independence across regimes)"
    elif diversification_score >= 40:
        score_badge = "🟡 **MODERATE DIVERSIFICATION** (Balanced global exposure)"
    else:
        score_badge = "🔴 **HIGH CONCENTRATION RISK** (Markets moving in lockstep)"

    st.markdown("### Portfolio Diversification Index: `" + str(diversification_score) + "/100`")
    st.markdown(score_badge)

    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown("**Macro Statistical Diagnostics:**")
        st.write("- Portfolio Mean Correlation: `" + "{:.4f}".format(avg_corr) + "`")
        st.write("- Highly Integrated Pairs (r ≥ 0.70): `" + str(high_corr_count) + "` (" + "{:.1f}".format(high_corr_count / total_combinations * 100) + "%)")
        st.write("- Inverse / Hedging Pairs (r < 0): `" + str(neg_corr_count) + "` (" + "{:.1f}".format(neg_corr_count / total_combinations * 100) + "%)")
        st.write("- Geographic Regions Covered: `" + str(len(regions_selected)) + "` (" + ", ".join(regions_selected) + ")")

    with col_right:
        st.markdown("**Automated Market Diagnostics:**")
        if avg_corr > 0.60:
            st.warning("⚠️ **High Synchronicity:** High systemic transmission risk. A selloff in core markets will propagate quickly.")
        else:
            st.success("✅ **Asynchronous Price Action:** Healthy non-correlated price discovery across constituent markets.")

        if neg_corr_count > 0:
            st.info("🛡️ **Active Risk Reducers:** Detected negatively correlated pairings acting as natural volatility dampeners.")
        else:
            st.warning("⚠️ **Hedging Deficit:** No negatively correlated pairs found; consider adding volatility or inverse assets.")

    st.divider()

    st.subheader("🔬 Deep Pairwise Inspection")
    p_col1, p_col2 = st.columns(2)
    with p_col1:
        m_a = st.selectbox("Select Benchmark Market A", corr_matrix.columns.tolist(), index=0, key="m_a")
    with p_col2:
        rem_list = [x for x in corr_matrix.columns.tolist() if x != m_a]
        if not rem_list:
            rem_list = corr_matrix.columns.tolist()
        m_b = st.selectbox("Select Target Market B", rem_list, index=0, key="m_b")

    if m_a and m_b and m_a != m_b:
        corr_val_raw = corr_matrix.loc[m_a, m_b]
        corr_val = 0.0 if (pd.isna(corr_val_raw) or not np.isfinite(corr_val_raw)) else float(corr_val_raw)
        
        reg_a = REGIONS.get(m_a, "Unknown")
        reg_b = REGIONS.get(m_b, "Unknown")

        if corr_val >= 0.8:
            behavior = "Synchronous movement. Redundant macro exposure."
            rec = "Hold only one index to avoid duplicate systemic risk."
        elif corr_val >= 0.5:
            behavior = "Moderate co-movement. Shared macroeconomic factors."
            rec = "Provides regional diversification but similar volatility exposure."
        elif corr_val >= 0.1:
            behavior = "Weak correlation. Great diversification benefits."
            rec = "Ideal pair to lower overall portfolio standard deviation."
        elif corr_val >= -0.1:
            behavior = "Zero correlation. Pure mathematical portfolio diversification."
            rec = "Maximal risk-adjusted Sharpe optimization pair."
        else:
            behavior = "Negative correlation. Counter-cyclical market pair."
            rec = "Use as a natural hedging allocation during volatility shocks."

        st.markdown("#### `" + m_a + "` (" + reg_a + ") ↔ `" + m_b + "` (" + reg_b + ") = **`" + "{:.4f}".format(corr_val) + "`**")
        st.write("- **Behavior:** " + behavior)
        st.write("- **AI Recommendation:** " + rec)

        if m_a in returns_df.columns and m_b in returns_df.columns:
            rolling_corr = returns_df[m_a].rolling(30).corr(returns_df[m_b]).dropna()
            if not rolling_corr.empty:
                fig_roll = go.Figure()
                fig_roll.add_trace(go.Scatter(
                    x=rolling_corr.index,
                    y=rolling_corr.values,
                    mode="lines",
                    name="30D Rolling",
                    line=dict(color="#4ECDC4", width=2)
                ))
                fig_roll.add_hline(y=0, line_dash="dash", line_color="gray")
                fig_roll.update_layout(
                    title="30-Day Rolling Pearson Correlation: " + m_a + " vs " + m_b,
                    height=280,
                    margin=dict(l=10, r=10, t=30, b=10),
                    yaxis=dict(range=[-1.05, 1.05])
                )
                st.plotly_chart(fig_roll)

# ════════════════════════════════════════════════════════
# TAB 4: PIG LATIN ARCHITECTURE
# ════════════════════════════════════════════════════════
with tab4:
    st.subheader("🐷 Apache Pig Analytics ↔ Python Translation")

    pig_data = [
        {"Apache Pig Command": "LOAD", "Python Equivalent": "yf.Ticker.history() / pd.read_csv()", "Pipeline Function": "Distributed Ingestion"},
        {"Apache Pig Command": "FOREACH...GENERATE", "Python Equivalent": "DataFrame.pct_change()", "Pipeline Function": "Return Rate Calculation"},
        {"Apache Pig Command": "CROSS", "Python Equivalent": "itertools.combinations() / corr()", "Pipeline Function": "Pairwise Permutation"},
        {"Apache Pig Command": "GROUP BY", "Python Equivalent": "DataFrame.groupby('Region')", "Pipeline Function": "Cluster Aggregation"},
        {"Apache Pig Command": "FILTER BY", "Python Equivalent": "df[df['Abs_Corr'] >= threshold]", "Pipeline Function": "Significance Filtering"},
        {"Apache Pig Command": "ORDER BY", "Python Equivalent": "df.sort_values('Abs_Corr', ascending=False)", "Pipeline Function": "Rank Formulation"},
        {"Apache Pig Command": "DUMP", "Python Equivalent": "st.plotly_chart(fig_sankey)", "Pipeline Function": "Sankey Flow Rendering"}
    ]
    st.table(pd.DataFrame(pig_data))

    st.subheader("📜 Equivalent Apache Pig Execution Script")
    pig_code_lines = [
        "-- Ingest time-series stock data from HDFS",
        "raw_data = LOAD 'hdfs:///world_indices/*.csv' USING PigStorage(',') AS (date:chararray, symbol:chararray, close:double);",
        "",
        "-- Filter valid data and group by ticker",
        "clean_data = FILTER raw_data BY close IS NOT NULL AND close > 0;",
        "ordered_data = ORDER clean_data BY symbol ASC, date ASC;",
        "grouped_indices = GROUP ordered_data BY symbol;",
        "",
        "-- Compute daily rate of returns",
        "daily_returns = FOREACH grouped_indices {",
        "    GENERATE FLATTEN(ComputeReturns(ordered_data)) AS (date, symbol, daily_return);",
        "};",
        "",
        "-- Form pairwise combinations and compute Pearson correlation",
        "returns_a = FOREACH daily_returns GENERATE date AS d_a, symbol AS sym_a, daily_return AS ret_a;",
        "returns_b = FOREACH daily_returns GENERATE date AS d_b, symbol AS sym_b, daily_return AS ret_b;",
        "paired = JOIN returns_a BY d_a, returns_b BY d_b;",
        "unique_pairs = FILTER paired BY sym_a < sym_b;",
        "pair_group = GROUP unique_pairs BY (sym_a, sym_b);",
        "correlations = FOREACH pair_group GENERATE group.sym_a AS M1, group.sym_b AS M2, CORR(unique_pairs.ret_a, unique_pairs.ret_b) AS correlation;",
        "",
        "-- Store high-flow relationships for Sankey rendering",
        "significant_corr = FILTER correlations BY ABS(correlation) >= 0.45;",
        "STORE significant_corr INTO 'hdfs:///output/sankey_data' USING JsonStorage();"
    ]
    st.code("\n".join(pig_code_lines), language="sql")

# ── FOOTER ──
st.divider()
st.caption("🐷 Pig Analytics Big Data Tool | Distributed Market Analytics Replica | Operational")
