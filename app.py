import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="Pig Analytics", page_icon="🐷", layout="wide")

# ── TITLE ──
st.markdown("""
<div style="background:linear-gradient(135deg,#FF6B6B,#4ECDC4);padding:20px;
border-radius:10px;text-align:center;color:white;">
<h1>🐷 Pig Analytics – Big Data Replica in Python</h1>
<p>World Market Indices • Correlation Analysis • Sankey Diagram • AI Insights</p>
<p style="font-size:12px;">Apache Pig Operations Replicated | No API Key Needed</p>
</div>""", unsafe_allow_html=True)

# ── 60 WORLD INDICES (reliable ones) ──
INDICES = {
    "S&P 500": "^GSPC", "Dow Jones": "^DJI", "NASDAQ": "^IXIC",
    "Russell 2000": "^RUT", "NYSE Composite": "^NYA", "S&P 100": "^OEX",
    "S&P MidCap 400": "^MID", "VIX": "^VIX", "Semiconductor": "^SOX",
    "TSX Canada": "^GSPTSE", "IPC Mexico": "^MXX", "Wilshire 5000": "^W5000",
    "FTSE 100": "^FTSE", "DAX": "^GDAXI", "CAC 40": "^FCHI",
    "Euro Stoxx 50": "^STOXX50E", "AEX": "^AEX", "IBEX 35": "^IBEX",
    "FTSE MIB": "FTSEMIB.MI", "Swiss SMI": "^SSMI", "OMX Stockholm": "^OMX",
    "BEL 20": "^BFX", "ATX Austria": "^ATX", "PSI 20": "PSI20.LS",
    "OMX Helsinki": "^OMXH25", "Oslo": "^OSEAX",
    "Nikkei 225": "^N225", "Hang Seng": "^HSI", "Shanghai": "000001.SS",
    "Shenzhen": "399001.SZ", "CSI 300": "000300.SS", "Straits Times": "^STI",
    "ASX 200": "^AXJO", "All Ordinaries": "^AORD", "Sensex": "^BSESN",
    "Nifty 50": "^NSEI", "KOSPI": "^KS11", "Taiwan": "^TWII",
    "Jakarta": "^JKSE", "Malaysia": "^KLSE", "NZX 50": "^NZ50",
    "Philippines": "PSEI.PS", "SET Thailand": "^SET.BK",
    "Bovespa": "^BVSP", "MERVAL": "^MERV", "IPSA Chile": "^IPSA",
    "TA-125": "^TA125.TA", "JSE Top 40": "^J200.JO",
    "EFA ETF": "EFA", "EEM ETF": "EEM", "VGK ETF": "VGK",
    "VPL ETF": "VPL", "VWO ETF": "VWO", "SPY ETF": "SPY",
}

REGIONS = {
    "S&P 500":"🇺🇸 NA","Dow Jones":"🇺🇸 NA","NASDAQ":"🇺🇸 NA",
    "Russell 2000":"🇺🇸 NA","NYSE Composite":"🇺🇸 NA","S&P 100":"🇺🇸 NA",
    "S&P MidCap 400":"🇺🇸 NA","VIX":"🇺🇸 NA","Semiconductor":"🇺🇸 NA",
    "TSX Canada":"🇨🇦 NA","IPC Mexico":"🇲🇽 NA","Wilshire 5000":"🇺🇸 NA",
    "FTSE 100":"🇬🇧 EU","DAX":"🇩🇪 EU","CAC 40":"🇫🇷 EU",
    "Euro Stoxx 50":"🇪🇺 EU","AEX":"🇳🇱 EU","IBEX 35":"🇪🇸 EU",
    "FTSE MIB":"🇮🇹 EU","Swiss SMI":"🇨🇭 EU","OMX Stockholm":"🇸🇪 EU",
    "BEL 20":"🇧🇪 EU","ATX Austria":"🇦🇹 EU","PSI 20":"🇵🇹 EU",
    "OMX Helsinki":"🇫🇮 EU","Oslo":"🇳🇴 EU",
    "Nikkei 225":"🇯🇵 APAC","Hang Seng":"🇭🇰 APAC","Shanghai":"🇨🇳 APAC",
    "Shenzhen":"🇨🇳 APAC","CSI 300":"🇨🇳 APAC","Straits Times":"🇸🇬 APAC",
    "ASX 200":"🇦🇺 APAC","All Ordinaries":"🇦🇺 APAC","Sensex":"🇮🇳 APAC",
    "Nifty 50":"🇮🇳 APAC","KOSPI":"🇰🇷 APAC","Taiwan":"🇹🇼 APAC",
    "Jakarta":"🇮🇩 APAC","Malaysia":"🇲🇾 APAC","NZX 50":"🇳🇿 APAC",
    "Philippines":"🇵🇭 APAC","SET Thailand":"🇹🇭 APAC",
    "Bovespa":"🇧🇷 SA","MERVAL":"🇦🇷 SA","IPSA Chile":"🇨🇱 SA",
    "TA-125":"🇮🇱 MEA","JSE Top 40":"🇿🇦 MEA",
    "EFA ETF":"🌍 ETF","EEM ETF":"🌍 ETF","VGK ETF":"🌍 ETF",
    "VPL ETF":"🌍 ETF","VWO ETF":"🌍 ETF","SPY ETF":"🌍 ETF",
}

REGION_COLORS = {"NA":"#1f77b4","EU":"#2ca02c","APAC":"#ff7f0e",
                 "SA":"#d62728","MEA":"#9467bd","ETF":"#8c564b"}

# ── SIDEBAR ──
with st.sidebar:
    st.header("🎛️ Controls")
    period = st.selectbox("📅 Period",["1mo","3mo","6mo","1y","2y"],index=3)
    preset = st.selectbox("⚡ Quick Preset",
        ["Major 12","Americas","Europe","Asia-Pacific","All Available"])
    threshold = st.slider("🎚️ Sankey Threshold",0.2,0.9,0.5,0.05)

    preset_map = {
        "Major 12":["S&P 500","NASDAQ","Dow Jones","FTSE 100","DAX",
                     "Nikkei 225","Hang Seng","Sensex","ASX 200","Bovespa","KOSPI","CAC 40"],
        "Americas":["S&P 500","NASDAQ","Dow Jones","Russell 2000","VIX",
                     "TSX Canada","IPC Mexico","Bovespa","MERVAL","SPY ETF"],
        "Europe":["FTSE 100","DAX","CAC 40","Euro Stoxx 50","AEX",
                   "IBEX 35","Swiss SMI","BEL 20","ATX Austria","VGK ETF"],
        "Asia-Pacific":["Nikkei 225","Hang Seng","Shanghai","Sensex","Nifty 50",
                         "KOSPI","ASX 200","Straits Times","Taiwan","VPL ETF"],
        "All Available": list(INDICES.keys()),
    }
    default_names = preset_map[preset]
    selected = st.multiselect("🌍 Markets", list(INDICES.keys()), default=default_names)

    st.markdown(f"**Selected:** {len(selected)} indices")
    run = st.button("🚀 Run Analysis", type="primary", use_container_width=True)

if len(selected) < 2:
    st.warning("⚠️ Select at least 2 markets from the sidebar!")
    st.stop()

# ── LOAD DATA (Pig: LOAD) ──
@st.cache_data(ttl=3600)
def load_data(names, per):
    syms = {INDICES[n]: n for n in names if n in INDICES}
    data = {}
    for sym, name in syms.items():
        try:
            h = yf.Ticker(sym).history(period=per)
            if h is not None and len(h) > 20:
                data[name] = h["Close"]
        except:
            pass
    return pd.DataFrame(data)

with st.spinner("🐷 Loading data (Pig LOAD)..."):
    prices = load_data(selected, period)

if prices.shape[1] < 2:
    st.error("❌ Not enough data. Try different markets or period.")
    st.stop()

returns = prices.pct_change().dropna()
returns = returns.fillna(method="ffill").fillna(method="bfill")
corr = returns.corr()

# Flatten pairs
pairs = []
cols = corr.columns.tolist()
for i in range(len(cols)):
    for j in range(i+1, len(cols)):
        pairs.append({"Market 1":cols[i],"Market 2":cols[j],
                       "Correlation":corr.iloc[i,j]})
pairs_df = pd.DataFrame(pairs)
pairs_df["Abs"] = pairs_df["Correlation"].abs()
pairs_df = pairs_df.sort_values("Abs", ascending=False)

# ── TABS ──
t1, t2, t3, t4 = st.tabs(["📊 Overview","🔀 Sankey Diagram","🤖 AI Analysis","🐷 Pig Mapping"])

# ══════════ TAB 1: OVERVIEW ══════════
with t1:
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("✅ Indices", prices.shape[1])
    c2.metric("📈 Trading Days", len(returns))
    c3.metric("🔗 Pairs", len(pairs_df))
    c4.metric("📊 Avg Corr", f"{pairs_df['Correlation'].mean():.3f}")

    st.markdown("### 🔗 Top 15 Correlated Pairs")
    top = pairs_df.head(15)[["Market 1","Market 2","Correlation"]].copy()
    top["Correlation"] = top["Correlation"].round(4)
    st.dataframe(top, use_container_width=True, hide_index=True)

    st.markdown("### 📊 Correlation Heatmap")
    fig_h = go.Figure(go.Heatmap(
        z=corr.values, x=corr.columns, y=corr.index,
        colorscale="RdYlGn", zmid=0, zmin=-1, zmax=1,
        text=np.round(corr.values,2), texttemplate="%{text}",
        textfont={"size":7},
        hovertemplate="<b>%{x}</b> ↔ <b>%{y}</b><br>r = %{z:.4f}<extra></extra>"))
    fig_h.update_layout(height=600, xaxis_tickangle=90,
        xaxis_tickfont_size=8, yaxis_tickfont_size=8,
        title="Correlation Heatmap")
    st.plotly_chart(fig_h, use_container_width=True)

# ══════════ TAB 2: SANKEY DIAGRAM ══════════
with t2:
    st.markdown("## 🔀 Sankey Diagram – Market Correlations")
    st.info("🟢 Green = Positive Correlation | 🔴 Red = Negative | Thickness = Strength")

    sig = pairs_df[pairs_df["Abs"] >= threshold].head(100)
    if len(sig) == 0:
        threshold = pairs_df["Abs"].quantile(0.7)
        sig = pairs_df[pairs_df["Abs"] >= threshold].head(100)

    nodes = sorted(set(sig["Market 1"].tolist() + sig["Market 2"].tolist()))
    nidx = {n: i for i, n in enumerate(nodes)}

    def get_region_color(name):
        r = REGIONS.get(name, "ETF").split()[-1]
        return REGION_COLORS.get(r, "#999")

    node_colors = [get_region_color(n) for n in nodes]

    src, tgt, val, lcol, llbl = [], [], [], [], []
    for _, row in sig.iterrows():
        m1, m2, c = row["Market 1"], row["Market 2"], row["Correlation"]
        if m1 in nidx and m2 in nidx:
            src.append(nidx[m1]); tgt.append(nidx[m2])
            val.append(abs(c))
            op = max(0.15, min(0.7, abs(c)))
            lcol.append(f"rgba(34,139,34,{op})" if c > 0 else f"rgba(220,20,60,{op})")
            llbl.append(f"r={c:.3f}")

    fig_s = go.Figure(go.Sankey(
        arrangement="snap",
        node=dict(pad=12, thickness=18, line=dict(color="black",width=0.5),
                  label=nodes, color=node_colors,
                  hovertemplate="<b>%{label}</b><br>Flow: %{value:.2f}<extra></extra>"),
        link=dict(source=src, target=tgt, value=val, color=lcol, label=llbl,
                  hovertemplate="<b>%{source.label}</b> ↔ <b>%{target.label}</b><br>%{label}<extra></extra>")))

    fig_s.update_layout(
        title=f"<b>🐷 Pig Analytics Sankey</b> | {len(sig)} pairs | threshold ≥ {threshold:.2f}",
        font=dict(size=9), width=1400, height=800, paper_bgcolor="white")
    st.plotly_chart(fig_s, use_container_width=True)

    # Regional Sankey
    st.markdown("### 🌍 Regional Sankey")
    region_map = {}
    for n in nodes:
        r = REGIONS.get(n,"ETF").split()[-1]
        region_map.setdefault(r, []).append(n)

    regions_list = list(region_map.keys())
    rcorr = pd.DataFrame(index=regions_list, columns=regions_list, dtype=float)
    for r1 in regions_list:
        for r2 in regions_list:
            i1 = [c for c in corr.columns if REGIONS.get(c,"X").split()[-1]==r1]
            i2 = [c for c in corr.columns if REGIONS.get(c,"X").split()[-1]==r2]
            if i1 and i2:
                sub = corr.loc[[x for x in i1 if x in corr.index],
                               [x for x in i2 if x in corr.columns]]
                rcorr.loc[r1,r2] = sub.values.mean() if r1!=r2 else sub.values[np.triu_indices_from(sub.values,1)].mean()

    ridx = {r:i for i,r in enumerate(regions_list)}
    rs,rt,rv,rc2,rl2 = [],[],[],[],[]
    for i,r1 in enumerate(regions_list):
        for j,r2 in enumerate(regions_list):
            if i<j:
                v = rcorr.loc[r1,r2]
                if pd.notna(v) and abs(v)>0.05:
                    rs.append(ridx[r1]); rt.append(ridx[r2]); rv.append(abs(v))
                    op = max(0.25,min(0.8,abs(v)))
                    rc2.append(f"rgba(34,139,34,{op})" if v>0 else f"rgba(220,20,60,{op})")
                    rl2.append(f"r={v:.3f}")

    fig_r = go.Figure(go.Sankey(
        node=dict(pad=30,thickness=28,label=regions_list,
                  color=[REGION_COLORS.get(r,"#999") for r in regions_list]),
        link=dict(source=rs,target=rt,value=rv,color=rc2,label=rl2)))
    fig_r.update_layout(title="Regional Correlation Sankey",height=500)
    st.plotly_chart(fig_r, use_container_width=True)

# ══════════ TAB 3: AI ANALYSIS (NO API KEY) ══════════
with t3:
    st.markdown("## 🤖 AI Analysis (No API Key – Rule-Based Engine)")

    avg_c = pairs_df["Correlation"].mean()
    strong = len(pairs_df[pairs_df["Correlation"]>=0.7])
    neg = len(pairs_df[pairs_df["Correlation"]<0])
    total = len(pairs_df)
    regs = set(REGIONS.get(n,"X").split()[-1] for n in corr.columns)
    div_score = max(0, min(100, 100 - avg_c*100 + len(regs)*12))

    st.markdown(f"""
### 🎯 Diversification Score: `{div_score:.0f}/100`
{"🟢 **EXCELLENT** – Well diversified" if div_score>70 else "🟡 **MODERATE** – Some diversification" if div_score>40 else "🔴 **LOW** – High concentration risk"}

### 📈 Correlation Summary
| Metric | Value |
|--------|-------|
| Average Correlation | `{avg_c:.4f}` |
| Strong Positive Pairs (≥0.7) | `{strong}` ({strong/max(total,1)*100:.1f}%) |
| Negative Pairs | `{neg}` ({neg/max(total,1)*100:.1f}%) |
| Regions Covered | `{len(regs)}` ({', '.join(regs)}) |

### 🔍 Key Findings
""")

    if strong > total*0.3:
        st.warning(f"⚠️ **High Concentration:** {strong}/{total} pairs ({strong/max(total,1)*100:.0f}%) are strongly correlated. Limited diversification benefit.")
    else:
        st.success("✅ **Good Diversification:** Most pairs show moderate/low correlation.")

    if len(regs) >= 4:
        st.success(f"🌍 **Excellent Geographic Spread:** {len(regs)} regions covered.")
    elif len(regs) >= 2:
        st.info(f"🌍 **Moderate Spread:** {len(regs)} regions. Add more regions for better diversification.")
    else:
        st.warning("⚠️ **Single Region:** All markets from same region. High geographic risk.")

    if neg > 0:
        st.info(f"🛡️ **Hedging Found:** {neg} negatively correlated pairs can hedge each other.")
    else:
        st.info("ℹ️ **No Natural Hedges:** All markets move in same direction.")

    st.markdown("### 💡 AI Recommendations")
    recs = []
    if avg_c > 0.6:
        recs.append("1️⃣ **Reduce Concentration:** Add uncorrelated assets (commodities, bonds, different regions).")
    if len(regs) < 3:
        recs.append("2️⃣ **Geographic Expansion:** Add markets from missing regions (Asia, South America, Africa).")
    if neg == 0:
        recs.append("3️⃣ **Add Hedges:** Include VIX or inverse ETFs for downside protection.")
    recs.append(f"4️⃣ **Monitor Changes:** Correlations INCREASE during crises. Review quarterly.")
    recs.append(f"5️⃣ **Position Sizing:** Reduce combined exposure to highly correlated pairs.")
    for r in recs:
        st.info(r)

    # Pair analyzer
    st.markdown("---")
    st.markdown("### 🔬 Pair Deep Analysis")
    c1, c2 = st.columns(2)
    avail = corr.columns.tolist()
    with c1: p1 = st.selectbox("Market 1", avail, key="p1")
    with c2: p2 = st.selectbox("Market 2", [x for x in avail if x!=p1], key="p2")

    if p1 and p2 and p1 != p2:
        cv = corr.loc[p1, p2]
        cat = ("🔗 Near Perfect", "📈 Strong +", "📊 Moderate +", "🔀 Weak +",
               "⚖️ Uncorrelated", "🔄 Weak -", "📉 Moderate -", "🛡️ Strong -")
        if cv>=0.9: ci=0
        elif cv>=0.7: ci=1
        elif cv>=0.4: ci=2
        elif cv>=0.1: ci=3
        elif cv>=-0.1: ci=4
        elif cv>=-0.4: ci=5
        elif cv>=-0.7: ci=6
        else: ci=7

        st.markdown(f"### {cat[ci]}: `{p1}` ↔ `{p2}` = **{cv:.4f}**")

        r1 = REGIONS.get(p1,"?").split()[-1]
        r2 = REGIONS.get(p2,"?").split()[-1]
        same = r1 == r2

        st.markdown(f"""
**Regions:** {p1} ({r1}) ↔ {p2} ({r2}) {"– Same region" if same else "– Different regions"}

**Interpretation:**
{"These markets move almost identically. NO diversification benefit." if cv>0.85 else
 "Strong co-movement driven by shared economic factors. Limited diversification." if cv>0.6 else
 "Moderate correlation. Partial diversification benefit." if cv>0.3 else
 "Low correlation. Good diversification candidate." if cv>0 else
 "Negative correlation. Natural hedge – moves in opposite direction."}

**Advice:**
{"⚠️ Replace one with uncorrelated asset." if cv>0.7 else
 "✅ Acceptable portfolio combination." if cv>0.3 else
 "🌟 Excellent diversifier – reduces portfolio volatility." if cv>-0.1 else
 "🛡️ Use as hedge for downside protection."}
""")

        # Rolling correlation
        if p1 in returns.columns and p2 in returns.columns:
            rc = returns[p1].rolling(30).corr(returns[p2])
            fig_rc = go.Figure()
            fig_rc.add_trace(go.Scatter(x=rc.index,y=rc.values,mode="lines",
                line=dict(color="steelblue",width=2),fill="tozeroy",
                fillcolor="rgba(70,130,180,0.1)"))
            fig_rc.add_hline(y=0,line_color="black",line_width=0.5)
            fig_rc.update_layout(title=f"Rolling 30-Day Correlation: {p1} ↔ {p2}",
                height=350, yaxis_range=[-1.1,1.1])
            st.plotly_chart(fig_rc, use_container_width=True)

# ══════════ TAB 4: PIG MAPPING ══════════
with t4:
    st.markdown("## 🐷 Apache Pig ↔ Python Mapping")
    st.markdown("""
| Pig Latin | Python Equivalent | Used In This App |
|-----------|-------------------|-----------------|
| `LOAD` | `yfinance.download()` | ✅ Loading index data |
| `FOREACH...GENERATE` | `df.pct_change()` | ✅ Computing returns |
| `FILTER BY` | `df[df['col'] > val]` | ✅ Threshold filtering |
| `GROUP BY` | `df.groupby()` | ✅ Regional grouping |
| `CROSS` | `df.corr()` | ✅ Correlation matrix |
| `JOIN BY` | `pd.merge()` | ✅ Data alignment |
| `ORDER BY` | `df.sort_values()` | ✅ Sorting pairs |
| `LIMIT` | `df.head(n)` | ✅ Top N pairs |
| `FLATTEN` | `df.melt()` | ✅ Flattening matrix |
| `STORE INTO` | `df.to_csv()` | ✅ Data export |
| `DUMP` | `st.write()` / `fig.show()` | ✅ Displaying results |
| `DESCRIBE` | `df.describe()` | ✅ Statistics |

### 📜 Equivalent Pig Latin Script
```pig
-- PIG LATIN EQUIVALENT
raw = LOAD 'hdfs:///world_indices/*.csv' USING PigStorage(',')
      AS (date, symbol, close);
returns = FOREACH (GROUP raw BY symbol) GENERATE
          FLATTEN(CalcReturns(raw)) AS (date, symbol, ret);
pairs = CROSS returns AS a, returns AS b;
joined = FILTER pairs BY a.date == b.date AND a.symbol < b.symbol;
grouped = GROUP joined BY (a.symbol, b.symbol);
corr = FOREACH grouped GENERATE group, CORR(joined.a.ret, joined.b.ret);
ordered = ORDER corr BY ABS($1) DESC;
STORE ordered INTO 'hdfs:///output/correlations' USING PigStorage(',');
DUMP (LIMIT ordered 20);
