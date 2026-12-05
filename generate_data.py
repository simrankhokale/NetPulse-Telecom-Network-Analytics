import pandas as pd
import numpy as np
from pathlib import Path

rng = np.random.default_rng(42)
n = 1200
dates = pd.date_range("2026-10-01", periods=n, freq="h")
towers = [f"TWR-{i:03d}" for i in range(1, 13)]
df = pd.DataFrame({
    "timestamp": dates,
    "tower_id": rng.choice(towers, n),
    "region": rng.choice(["North", "South", "East", "West"], n),
    "active_users": rng.integers(40, 650, n),
    "latency_ms": np.clip(rng.normal(38, 12, n), 5, None).round(1),
    "throughput_mbps": np.clip(rng.normal(72, 18, n), 2, None).round(1),
    "packet_loss_pct": np.clip(rng.normal(0.7, 0.45, n), 0, None).round(2),
    "call_drop_rate_pct": np.clip(rng.normal(1.2, 0.55, n), 0, None).round(2),
    "availability_pct": np.clip(rng.normal(99.6, 0.25, n), 95, 100).round(2),
})
# Add a few deliberately degraded periods so the dashboard can demonstrate fault detection.
bad = rng.choice(df.index, 65, replace=False)
df.loc[bad, "latency_ms"] *= rng.uniform(2.0, 3.2, len(bad))
df.loc[bad, "throughput_mbps"] *= rng.uniform(0.2, 0.45, len(bad))
df.loc[bad, "packet_loss_pct"] += rng.uniform(2.0, 5.0, len(bad))
df.loc[bad, "call_drop_rate_pct"] += rng.uniform(2.0, 4.0, len(bad))
df.loc[bad, "availability_pct"] -= rng.uniform(1.0, 3.0, len(bad))
df["latency_ms"] = df["latency_ms"].round(1)
df["throughput_mbps"] = df["throughput_mbps"].round(1)
df["packet_loss_pct"] = df["packet_loss_pct"].round(2)
df["call_drop_rate_pct"] = df["call_drop_rate_pct"].round(2)
df["availability_pct"] = df["availability_pct"].clip(90, 100).round(2)
out = Path(__file__).parent / "data" / "network_kpi_data.csv"
df.to_csv(out, index=False)
print(f"Created {len(df)} sample KPI records at {out}")
