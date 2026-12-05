# NetPulse — Telecom Network Performance Monitor

## Project overview
NetPulse is a beginner-friendly data analytics dashboard that explores sample telecom network KPIs, visualizes performance trends, and flags records that may need investigation.

## Features
- Filters by region, tower, and date.
- KPI summary cards for latency, throughput, and call-drop rate.
- Time-series charts for five network KPIs.
- Tower-wise issue summary.
- Rule-based flags for high latency, low throughput, high packet loss, high call-drop rate, and low availability.
- Downloadable CSV of flagged records.

## Technology stack
- Python
- Pandas and NumPy
- Streamlit
- Plotly

## Important note
The included dataset is synthetic (computer-generated). Thresholds are illustrative, not official operator standards. The project does not connect to live 4G/5G networks, SolarWinds, Wireshark, or Nokia NetAct.

## Run on Windows (VS Code / PowerShell)
1. Install Python 3.10 or later.
2. Extract this folder.
3. Open the folder in VS Code.
4. In the VS Code terminal, run:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python generate_data.py
streamlit run app.py
```

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

The dashboard opens in your browser, usually at `http://localhost:8501`.

## How the issue detection works
This first version uses transparent rule-based thresholds:
- Latency above 100 ms → High latency
- Throughput below 20 Mbps → Low throughput
- Packet loss above 2% → High packet loss
- Call-drop rate above 3% → High call drops
- Availability below 98% → Low availability

These values are demonstration thresholds only. Real network thresholds depend on the operator, technology, KPI definition, and service.

## Suggested future improvements
- Store KPI records in SQLite and query them using SQL.
- Add a fault severity score and tower ranking.
- Add a PDF report export.
- Compare peak-hour and off-peak performance.
- Add a sample packet-capture analysis exercise using Wireshark.

- ## Dashboard Screenshots

### Dashboard Overview 1
![Dashboard Overview 1](dashboard-overview1.png)

### Dashboard Overview 2
![Dashboard Overview 2](dashboard-overview2.png)
