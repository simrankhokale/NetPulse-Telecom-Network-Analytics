import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="NetPulse | Telecom KPI Monitor", page_icon="📡", layout="wide")

DATA_FILE = Path(__file__).parent / "data" / "network_kpi_data.csv"

# Demonstration thresholds only; real operators use technology- and network-specific thresholds.
THRESHOLDS = {
    "latency_ms": 100,
    "throughput_mbps": 20,
    "packet_loss_pct": 2.0,
    "call_drop_rate_pct": 3.0,
    "availability_pct": 98.0,
}

@st.cache_data
def load_data():
    return pd.read_csv(DATA_FILE, parse_dates=["timestamp"])

df = load_data()

st.title("📡 NetPulse: Telecom Network Performance Monitor")
st.caption("A learning project that analyses sample 4G/5G-style network KPIs and flags possible performance issues.")

with st.sidebar:
    st.header("Filters")
    regions = ["All"] + sorted(df["region"].unique().tolist())
    selected_region = st.selectbox("Region", regions)
    towers = ["All"] + sorted(df["tower_id"].unique().tolist())
    selected_tower = st.selectbox("Tower", towers)
    min_date = df["timestamp"].min().date()
    max_date = df["timestamp"].max().date()
    date_range = st.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)

filtered = df.copy()
if selected_region != "All":
    filtered = filtered[filtered["region"] == selected_region]
if selected_tower != "All":
    filtered = filtered[filtered["tower_id"] == selected_tower]
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = date_range
    filtered = filtered[filtered["timestamp"].dt.date.between(start, end)]

if filtered.empty:
    st.warning("No records match these filters.")
    st.stop()

# Rule-based flags: high values are bad except throughput and availability, where low values are bad.
filtered = filtered.copy()
filtered["issue_flags"] = filtered.apply(
    lambda r: ", ".join([
        label for col, limit, label, bad_when_high in [
            ("latency_ms", THRESHOLDS["latency_ms"], "High latency", True),
            ("throughput_mbps", THRESHOLDS["throughput_mbps"], "Low throughput", False),
            ("packet_loss_pct", THRESHOLDS["packet_loss_pct"], "High packet loss", True),
            ("call_drop_rate_pct", THRESHOLDS["call_drop_rate_pct"], "High call drops", True),
            ("availability_pct", THRESHOLDS["availability_pct"], "Low availability", False),
        ]
        if (r[col] > limit if bad_when_high else r[col] < limit)
    ]),
    axis=1
)
filtered["status"] = filtered["issue_flags"].apply(lambda x: "Needs investigation" if x else "Normal")

total = len(filtered)
issue_count = int((filtered["status"] != "Normal").sum())
avg_latency = filtered["latency_ms"].mean()
avg_throughput = filtered["throughput_mbps"].mean()
avg_drop = filtered["call_drop_rate_pct"].mean()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("KPI records", f"{total:,}")
c2.metric("Records flagged", f"{issue_count:,}", f"{issue_count/total*100:.1f}%")
c3.metric("Avg latency", f"{avg_latency:.1f} ms")
c4.metric("Avg throughput", f"{avg_throughput:.1f} Mbps")
c5.metric("Avg call drop rate", f"{avg_drop:.2f}%")

st.subheader("Network KPI trends")
metric = st.selectbox("Choose KPI", ["latency_ms", "throughput_mbps", "packet_loss_pct", "call_drop_rate_pct", "availability_pct"])
fig = px.line(filtered.sort_values("timestamp"), x="timestamp", y=metric, color="tower_id", title=f"{metric.replace('_', ' ').title()} over time")
st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Issues by tower")
    issue_by_tower = (filtered[filtered["status"] != "Normal"].groupby("tower_id").size()
                      .reset_index(name="flagged_records").sort_values("flagged_records", ascending=False))
    if issue_by_tower.empty:
        st.info("No records were flagged for the selected filters.")
    else:
        st.plotly_chart(px.bar(issue_by_tower, x="tower_id", y="flagged_records", title="Records needing investigation"), use_container_width=True)

with right:
    st.subheader("Status distribution")
    status_counts = filtered["status"].value_counts().reset_index()
    status_counts.columns = ["status", "count"]
    st.plotly_chart(px.pie(status_counts, names="status", values="count", title="Normal vs flagged records"), use_container_width=True)

st.subheader("Fault investigation table")
issues = filtered[filtered["status"] != "Normal"].sort_values("timestamp", ascending=False)
if issues.empty:
    st.success("No potential issues detected in this filtered sample.")
else:
    st.dataframe(issues[["timestamp", "tower_id", "region", "active_users", "latency_ms",
                         "throughput_mbps", "packet_loss_pct", "call_drop_rate_pct",
                         "availability_pct", "issue_flags"]], use_container_width=True, hide_index=True)
    csv = issues.to_csv(index=False).encode("utf-8")
    st.download_button("Download flagged records as CSV", csv, "netpulse_flagged_records.csv", "text/csv")

st.info("Important: This project uses synthetic sample data and simple rule-based thresholds for demonstration. It does not connect to live telecom infrastructure or diagnose real operator networks.")
