import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="Stock Trend & RSI Dashboard", layout="wide")
st.title("Stock Trend Analysis and Portfolio Performance Dashboard")

# Sidebar inputs for interactivity
st.sidebar.header("Stock Settings")
ticker = st.sidebar.text_input("Enter Stock Ticker", value="BAC").upper()
period = st.sidebar.selectbox(
    "Short-Term Trend Period", ["3mo", "6mo", "1y", "2y"], index=1
)

# --- Part 1: Individual Stock Analysis (Moving Averages) ---
st.header(f"Part 1: Individual Stock Analysis ({ticker})")

data = yf.download(ticker, period=period, auto_adjust=False, progress=False)

if data.empty:
  st.error("No data found. Please check the ticker symbol.")
  st.stop()

# Flatten MultiIndex columns if present (newer yfinance versions return MultiIndex)
if isinstance(data.columns, pd.MultiIndex):
  data.columns = data.columns.get_level_values(0)

# Calculate Moving Averages
data["MA5"] = data["Close"].rolling(5).mean()
data["MA20"] = data["Close"].rolling(20).mean()
data["MA50"] = data["Close"].rolling(50).mean()
data["MA100"] = data["Close"].rolling(100).mean()

# Identify Trend
latest_row = data.iloc[-1]
current_price = float(latest_row["Close"])
ma20 = float(latest_row["MA20"])
ma50 = float(latest_row["MA50"])

if current_price > ma20 > ma50:
  trend = "Strong Uptrend"
elif current_price < ma20 < ma50:
  trend = "Strong Downtrend"
else:
  trend = "Mixed Trend"

# Display Metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Latest Date", data.index[-1].strftime("%Y-%m-%d"))
col2.metric("Current Price", f"${current_price:.2f}")
col3.metric("20-Day MA", f"${ma20:.2f}")
col4.metric("Identified Trend", trend)

# Plot Moving Averages
fig1, ax1 = plt.subplots(figsize=(12, 5))
ax1.plot(data["Close"], label="Price")
ax1.plot(data["MA5"], label="MA5")
ax1.plot(data["MA20"], label="MA20")
ax1.plot(data["MA50"], label="MA50")
ax1.plot(data["MA100"], label="MA100")
ax1.legend()
ax1.set_title(f"{ticker} Moving Averages vs Price")
st.pyplot(fig1)

# --- Part 2: Historical RSI & Volatility ---
st.header("Historical RSI (14-Day) & Annualized Volatility")

hist_data = yf.download(
    ticker, start="2022-01-01", auto_adjust=True, progress=False
)
if isinstance(hist_data.columns, pd.MultiIndex):
  hist_data.columns = hist_data.columns.get_level_values(0)

price = hist_data["Close"].squeeze()

# Calculate 14-day RSI (Wilder's method)
delta = price.diff()
gain = delta.clip(lower=0)
loss = -delta.clip(upper=0)
rsi_period = 14

avg_gain = pd.Series(np.nan, index=price.index)
avg_loss = pd.Series(np.nan, index=price.index)

avg_gain.iloc[rsi_period] = gain.iloc[1 : rsi_period + 1].mean()
avg_loss.iloc[rsi_period] = loss.iloc[1 : rsi_period + 1].mean()

for i in range(rsi_period + 1, len(price)):
  avg_gain.iloc[i] = (
      avg_gain.iloc[i - 1] * (rsi_period - 1) + gain.iloc[i]
  ) / rsi_period
  avg_loss.iloc[i] = (
      avg_loss.iloc[i - 1] * (rsi_period - 1) + loss.iloc[i]
  ) / rsi_period

rs = avg_gain / avg_loss
rsi = 100 - (100 / (1 + rs))
rsi = rsi.mask((avg_loss == 0) & (avg_gain > 0), 100)
rsi = rsi.mask((avg_gain == 0) & (avg_loss > 0), 0)
rsi = rsi.mask((avg_gain == 0) & (avg_loss == 0), 50)

latest_rsi = float(rsi.iloc[-1])
if latest_rsi > 70:
  rsi_status = "Overbought"
elif latest_rsi < 30:
  rsi_status = "Oversold"
else:
  rsi_status = "Neutral"

# Calculate 20-day Annualized Volatility
daily_returns = price.pct_change()
rolling_std = daily_returns.rolling(window=20).std()
annualized_volatility = rolling_std * np.sqrt(252)
latest_vol = float(annualized_volatility.iloc[-1]) * 100

col5, col6, col7 = st.columns(3)
col5.metric("Latest RSI (14)", f"{latest_rsi:.2f}")
col6.metric("RSI Status", rsi_status)
col7.metric("20-Day Annualized Volatility", f"{latest_vol:.2f}%")

# Plot Price and RSI
fig2, axes = plt.subplots(
    2, 1, figsize=(12, 7), sharex=True, gridspec_kw={"height_ratios": [2, 1]}
)
axes[0].plot(price, label=f"{ticker} Price")
axes[0].set_title(f"{ticker} Historical Stock Price")
axes[0].set_ylabel("Price ($)")
axes[0].legend()

axes[1].plot(rsi, label="RSI (14)", color="purple")
axes[1].axhline(70, color="red", linestyle="--", label="Overbought (70)")
axes[1].axhline(30, color="green", linestyle="--", label="Oversold (30)")
axes[1].axhline(50, color="gray", linestyle=":")
axes[1].set_ylim(0, 100)
axes[1].set_ylabel("RSI")
axes[1].set_xlabel("Date")
axes[1].legend()
plt.tight_layout()
st.pyplot(fig2)

# Plot Volatility
fig3, ax3 = plt.subplots(figsize=(12, 4))
ax3.plot(
    annualized_volatility * 100,
    label="20-day Annualized Volatility",
    color="orange",
)
ax3.set_title(f"{ticker} 20-Day Annualized Volatility Over Time")
ax3.set_ylabel("Volatility (%)")
ax3.set_xlabel("Date")
ax3.legend()
ax3.grid(True, linestyle="--", alpha=0.5)
st.pyplot(fig3)
