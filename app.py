import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="Stock & Portfolio Dashboard", layout="wide")
st.title("Stock Trend Analysis and Portfolio Performance Dashboard")

tab1, tab2 = st.tabs(
    ["Part 1: Individual Stock Analysis", "Part 2: Portfolio Performance"]
)

# ==========================================
# PART 1: INDIVIDUAL STOCK ANALYSIS
# ==========================================
with tab1:
    st.sidebar.header("Part 1: Single Stock Settings")
    ticker = st.sidebar.text_input("Enter Stock Ticker", value="BAC").upper()
    period = st.sidebar.selectbox(
        "Short-Term Trend Period", ["3mo", "6mo", "1y", "2y"], index=1
    )

    st.header(f"Individual Stock Analysis: {ticker}")
    data = yf.download(ticker, period=period, auto_adjust=False, progress=False)

    if data.empty:
        st.error("No data found. Please check the ticker symbol.")
    else:
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        data["MA5"] = data["Close"].rolling(5).mean()
        data["MA20"] = data["Close"].rolling(20).mean()
        data["MA50"] = data["Close"].rolling(50).mean()
        data["MA100"] = data["Close"].rolling(100).mean()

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

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Latest Date", data.index[-1].strftime("%Y-%m-%d"))
        col2.metric("Current Price", f"${current_price:.2f}")
        col3.metric("20-Day MA", f"${ma20:.2f}")
        col4.metric("Identified Trend", trend)

        fig1, ax1 = plt.subplots(figsize=(12, 5))
        ax1.plot(data["Close"], label="Price")
        ax1.plot(data["MA5"], label="MA5")
        ax1.plot(data["MA20"], label="MA20")
        ax1.plot(data["MA50"], label="MA50")
        ax1.plot(data["MA100"], label="MA100")
        ax1.legend()
        ax1.set_title(f"{ticker} Moving Averages vs Price")
        st.pyplot(fig1)

        st.subheader("Historical RSI (14-Day) & Annualized Volatility")
        hist_data = yf.download(
            ticker, start="2022-01-01", auto_adjust=True, progress=False
        )
        if isinstance(hist_data.columns, pd.MultiIndex):
            hist_data.columns = hist_data.columns.get_level_values(0)

        price = hist_data["Close"].squeeze()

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

        daily_returns = price.pct_change()
        rolling_std = daily_returns.rolling(window=20).std()
        annualized_volatility = rolling_std * np.sqrt(252)
        latest_vol = float(annualized_volatility.iloc[-1]) * 100

        col5, col6, col7 = st.columns(3)
        col5.metric("Latest RSI (14)", f"{latest_rsi:.2f}")
        col6.metric("RSI Status", rsi_status)
        col7.metric("20-Day Annualized Volatility", f"{latest_vol:.2f}%")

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


# ==========================================
# PART 2: PORTFOLIO PERFORMANCE DASHBOARD
# ==========================================
with tab2:
    st.header("Portfolio Performance Analysis")

    st.sidebar.markdown("---")
    st.sidebar.header("Part 2: Portfolio Settings")
    tickers_input = st.sidebar.text_input(
        "Portfolio Tickers (comma-separated)", value="AMZN, BAC, MO, GOOG, AAPL"
    )
    weights_input = st.sidebar.text_input(
        "Portfolio Weights (comma-separated)", value="0.25, 0.15, 0.10, 0.20, 0.30"
    )
    start_date = st.sidebar.date_input(
        "Portfolio Start Date", value=pd.to_datetime("2025-12-10")
    )
    initial_investment = st.sidebar.number_input(
        "Initial Investment ($)", min_value=100, value=10000, step=500
    )

    tickers_list = [t.strip().upper() for t in tickers_input.split(",") if t.strip()]
    try:
        weights = np.array([float(w.strip()) for w in weights_input.split(",") if w.strip()])
    except ValueError:
        st.error("Weights must be valid numbers separated by commas.")
        st.stop()

    if len(tickers_list) != len(weights):
        st.error(
            f"Number of tickers ({len(tickers_list)}) must match number of weights ({len(weights)})."
        )
        st.stop()

    if not np.isclose(weights.sum(), 1.0):
        st.warning(
            f"Weights currently sum to {weights.sum():.2f}. Normalizing weights to sum to 1.00."
        )
        weights = weights / weights.sum()

    all_tickers = tickers_list + ["SPY"]
    port_raw = yf.download(
        all_tickers, start=start_date, auto_adjust=True, progress=False
    )["Close"]

    if port_raw.empty:
        st.error("Could not fetch portfolio data. Check ticker symbols and start date.")
    else:
        port_prices = port_raw[tickers_list].dropna()
        spy_prices = port_raw["SPY"].reindex(port_prices.index).ffill()

        port_daily_returns = port_prices.pct_change().dropna()
        portfolio_returns = port_daily_returns.dot(weights)
        spy_returns = spy_prices.pct_change().dropna()

        cum_portfolio = (1 + portfolio_returns).cumprod() * initial_investment
        cum_spy = (1 + spy_returns).cumprod() * initial_investment

        total_return = (cum_portfolio.iloc[-1] / initial_investment - 1) * 100
        ann_return = ((1 + portfolio_returns.mean()) ** 252 - 1) * 100
        ann_vol = portfolio_returns.std() * np.sqrt(252) * 100
        sharpe_ratio = (ann_return - 4.0) / ann_vol if ann_vol != 0 else 0

        p_col1, p_col2, p_col3, p_col4 = st.columns(4)
        p_col1.metric(
            "Ending Portfolio Value",
            f"${cum_portfolio.iloc[-1]:,.2f}",
            f"{total_return:.2f}%",
        )
        p_col2.metric("Annualized Return", f"{ann_return:.2f}%")
        p_col3.metric("Annualized Volatility", f"{ann_vol:.2f}%")
        p_col4.metric("Sharpe Ratio (Rf=4%)", f"{sharpe_ratio:.2f}")

        st.subheader("Cumulative Portfolio Value vs. S&P 500 (SPY)")
        fig_p1, ax_p1 = plt.subplots(figsize=(12, 5))
        ax_p1.plot(cum_portfolio, label="Your Portfolio", linewidth=2)
        ax_p1.plot(cum_spy, label="S&P 500 (SPY) Benchmark", linestyle="--")
        ax_p1.set_ylabel("Portfolio Value ($)")
        ax_p1.set_xlabel("Date")
        ax_p1.legend()
        ax_p1.grid(True, linestyle="--", alpha=0.5)
        st.pyplot(fig_p1)

        col_left, col_right = st.columns([1, 1])

        with col_left:
            st.subheader("Portfolio Allocation")
            fig_p2, ax_p2 = plt.subplots(figsize=(6, 4))
            ax_p2.pie(weights, labels=tickers_list, autopct="%1.1f%%", startangle=90)
            ax_p2.axis("equal")
            st.pyplot(fig_p2)

        with col_right:
            st.subheader("Individual Stock Performance")
            indiv_total_ret = (port_prices.iloc[-1] / port_prices.iloc[0] - 1) * 100
            indiv_ann_vol = port_daily_returns.std() * np.sqrt(252) * 100
            summary_df = pd.DataFrame({
                "Weight (%)": (weights * 100).round(1),
                "Total Return (%)": indiv_total_ret.round(2),
                "Annualized Vol (%)": indiv_ann_vol.round(2),
            })
            st.dataframe(summary_df, use_container_width=True)
