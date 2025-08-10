
import streamlit as st
import pandas as pd
import plotly.express as px
import json
from pathlib import Path

st.set_page_config(page_title="Dime ETF Scanner", layout="wide")

st.title("Dime ETF Scanner (Prototype)")

# Load data (uploaded CSV or sample)
uploaded = st.file_uploader("อัปโหลดไฟล์ CSV จาก Dime หรือใช้ไฟล์ตัวอย่าง", type=["csv"])
if uploaded:
    df = pd.read_csv(uploaded)
else:
    sample_path = Path("/mnt/data/dime_etf_sample.csv")
    df = pd.read_csv(sample_path)

# Ensure numeric columns
for col in ["cagr_3y","cagr_5y","cagr_10y","total_return_1y","total_return_5y","total_return_10y"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

st.sidebar.header("Filter by minimum CAGR")
min3 = st.sidebar.number_input("min CAGR 3Y", value=0.0, step=0.01, format="%.2f")
min5 = st.sidebar.number_input("min CAGR 5Y", value=0.0, step=0.01, format="%.2f")
min10 = st.sidebar.number_input("min CAGR 10Y", value=0.0, step=0.01, format="%.2f")

filtered = df[
    (df.get("cagr_3y",0) >= min3) &
    (df.get("cagr_5y",0) >= min5) &
    (df.get("cagr_10y",0) >= min10)
]

st.sidebar.markdown(f"**ผลลัพธ์:** {len(filtered)} กองทุน")

st.subheader("รายการ ETF (จาก Dime)")
st.dataframe(filtered[["symbol","name","cagr_3y","cagr_5y","cagr_10y"]].reset_index(drop=True))

# Select ETF to view details
sel = st.selectbox("เลือก ETF เพื่อดูรายละเอียด", options=filtered["symbol"].tolist() if not filtered.empty else df["symbol"].tolist())
if sel:
    etf_row = df[df["symbol"]==sel].iloc[0]
    st.header(f"{etf_row['symbol']} — {etf_row.get('name','')}")

    # Graph 1: Total Return 1Y,5Y,10Y (bar)
    tr = {
        "Period":["1Y","5Y","10Y"],
        "Total Return":[etf_row.get("total_return_1y",None), etf_row.get("total_return_5y",None), etf_row.get("total_return_10y",None)]
    }
    tr_df = pd.DataFrame(tr)
    fig1 = px.bar(tr_df, x="Period", y="Total Return", title="Total Return (รวมปันผล)")
    st.plotly_chart(fig1, use_container_width=True)

    # Graph 2: Annual returns last 10 years (bar)
    years = [c for c in df.columns if c.startswith("yr_")]
    years_sorted = sorted(years)
    annual = {int(c.split("_")[1]): etf_row[c] for c in years_sorted if c in etf_row.index}
    annual_df = pd.DataFrame({"Year": list(annual.keys()), "Return": list(annual.values())})
    fig2 = px.bar(annual_df, x="Year", y="Return", title="Annual Total Return (ย้อนหลัง 10 ปี)")
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("**Raw data**")
    st.json({k:v for k,v in etf_row.items() if not str(k).startswith("yr_")})
