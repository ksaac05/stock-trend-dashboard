import datetime
import time
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
import yfinance as yf

st.set_page_config(
    page_title="AlphaPulse | Stock, Portfolio & ETF Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==========================================
# CUSTOM CSS FOR POLISHED DASHBOARD UI
# ==========================================
st.markdown(
    """
    <style>
    /* Clean metric cards */
    div[data-testid="stMetric"] {
        background-color: rgba(128, 128, 128, 0.08);
        border: 1px solid rgba(128, 128, 128, 0.2);
        padding: 14px 18px;
        border-radius: 12px;
    }
    /* Styled tab bar */
    button[data-baseweb="tab"] {
        font-size: 16px;
        font-weight: 600;
        padding: 10px 20px;
    }
    /* Hero signal banner */
    .signal-card {
        padding: 20px 24px;
        border-radius: 14px;
        margin-bottom: 18px;
        border-left: 6px solid;
    }
    .signal-buy {
        background-color: rgba(16, 185, 129, 0.12);
        border-color: #10b981;
    }
    .signal-sell {
        background-color: rgba(239, 68, 68, 0.12);
        border-color: #ef4444;
    }
    .signal-hold {
        background-color: rgba(59, 130, 246, 0.12);
        border-color: #3b82f6;
    }
    .badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 14px;
        letter-spacing: 0.4px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Top 250 S&P 500 Stocks (by market cap / liquidity)
TOP_250_TICKERS = [
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "BRK-B", "LLY", "AVGO", "TSLA",
    "JPM", "WMT", "UNH", "XOM", "V", "MA", "PG", "JNJ", "COST", "ORCL",
    "HD", "ABBV", "BAC", "KO", "MRK", "NFLX", "CRM", "CVX", "AMD", "PEP",
    "TMO", "LIN", "ACN", "MCD", "ADBE", "CSCO", "ABT", "WFC", "GE", "DHR",
    "QCOM", "INTU", "TXN", "PM", "IBM", "AMGN", "CAT", "VZ", "DIS", "NOW",
    "ISRG", "NEE", "GS", "AMAT", "PFE", "SPGI", "RTX", "CMCSA", "UNP", "T",
    "HON", "MS", "LOW", "AXP", "BKNG", "SYK", "BLK", "ELV", "COP", "TJX",
    "LMT", "ETN", "VRTX", "C", "PGR", "BA", "BSX", "SCHW", "MU", "ADI",
    "CB", "REGN", "MMC", "PLD", "MDT", "NKE", "DE", "UPS", "FI", "SBUX",
    "BMY", "LRCX", "GILD", "CI", "AMT", "KLAC", "PANW", "SO", "ICE", "MO",
    "MDLZ", "DUK", "SHW", "SNPS", "CL", "INTC", "ZTS", "CDNS", "WM", "EQIX",
    "CME", "ITW", "APH", "CMG", "MCK", "EOG", "SLB", "TDG", "PH", "CVS",
    "HCA", "MCO", "BDX", "NOC", "PYPL", "GD", "USB", "ORLY", "CSX", "TT",
    "FCX", "MAR", "PNC", "CRWD", "CTAS", "NXPI", "EMR", "ECL", "CEG", "WELL",
    "MMM", "ROP", "AJG", "TGT", "CARR", "MSI", "AON", "PCAR", "NSC", "APD",
    "PSX", "FDX", "WMB", "MPC", "COF", "AZO", "ADSK", "GM", "CPRT", "OXY",
    "PSA", "TRV", "F", "AFL", "HLT", "AIG", "DLR", "O", "SPG", "MET",
    "SRE", "TFC", "ROST", "BK", "CCI", "JCI", "GWW", "URI", "FTNT", "NEM",
    "KMB", "D", "ALL", "EW", "FIS", "AEP", "PCG", "DHI", "AMP", "VLO",
    "LHX", "HUM", "TEL", "LEN", "CTVA", "KMI", "OKE", "PRU", "PAYX", "CMI",
    "HES", "AME", "MPWR", "FANG", "STZ", "BKR", "ODFL", "KR", "FAST", "IDXX",
    "IT", "MSCI", "YUM", "CTSH", "OTIS", "RSG", "EXC", "CBRE", "PEG", "GIS",
    "GEHC", "VRSK", "SYY", "EL", "DOW", "XEL", "DD", "IR", "RCL", "EA",
    "BIIB", "GLW", "MCHP", "HWM", "ED", "KDP", "DG", "HPQ", "ACGL", "XYL",
    "ROK", "VMC", "MLM", "ETR", "WEC", "ON", "FICO", "NUE", "DAL", "TRGP"
]

NOTABLE_ETFS = {
    "SPY": "SPDR S&P 500 ETF",
    "VOO": "Vanguard S&P 500 ETF",
    "IVV": "iShares Core S&P 500 ETF",
    "VTI": "Vanguard Total Stock Market ETF",
    "QQQ": "Invesco QQQ Trust (Nasdaq-100)",
    "QQQM": "Invesco NASDAQ 100 ETF",
    "DIA": "SPDR Dow Jones Industrial Average ETF",
    "IWM": "iShares Russell 2000 Small-Cap ETF",
    "RSP": "Invesco S&P 500 Equal Weight ETF",
    "VT": "Vanguard Total World Stock ETF",
    "VUG": "Vanguard Growth ETF",
    "VTV": "Vanguard Value ETF",
    "VONG": "Vanguard Russell 1000 Growth ETF",
    "MGK": "Vanguard Mega Cap Growth ETF",
    "SCHD": "Schwab U.S. Dividend Equity ETF",
    "VIG": "Vanguard Dividend Appreciation ETF",
    "VYM": "Vanguard High Dividend Yield ETF",
    "JEPI": "JPMorgan Equity Premium Income ETF",
    "JEPQ": "JPMorgan Nasdaq Equity Premium Income ETF",
    "QUAL": "iShares MSCI USA Quality Factor ETF",
    "MTUM": "iShares MSCI USA Momentum Factor ETF",
    "USMV": "iShares MSCI USA Min Vol Factor ETF",
    "VGT": "Vanguard Information Technology ETF",
    "XLK": "Technology Select Sector SPDR",
    "SMH": "VanEck Semiconductor ETF",
    "SOXX": "iShares Semiconductor ETF",
    "ARKK": "ARK Innovation ETF",
    "IGV": "iShares Expanded Tech-Software ETF",
    "CIBR": "First Trust NASDAQ Cybersecurity ETF",
    "XLF": "Financial Select Sector SPDR",
    "XLV": "Health Care Select Sector SPDR",
    "XLE": "Energy Select Sector SPDR",
    "XLI": "Industrial Select Sector SPDR",
    "XLY": "Consumer Discretionary Select Sector SPDR",
    "XLP": "Consumer Staples Select Sector SPDR",
    "XLU": "Utilities Select Sector SPDR",
    "XLB": "Materials Select Sector SPDR",
    "XLRE": "Real Estate Select Sector SPDR",
    "XLC": "Communication Services Select Sector SPDR",
    "KRE": "SPDR S&P Regional Banking ETF",
    "XBI": "SPDR S&P Biotech ETF",
    "ITA": "iShares U.S. Aerospace & Defense ETF",
    "VXUS": "Vanguard Total International Stock ETF",
    "VEA": "Vanguard FTSE Developed Markets ETF",
    "IEFA": "iShares Core MSCI EAFE ETF",
    "VWO": "Vanguard FTSE Emerging Markets ETF",
    "IEMG": "iShares Core MSCI Emerging Markets ETF",
    "FXI": "iShares China Large-Cap ETF",
    "EWJ": "iShares MSCI Japan ETF",
    "BND": "Vanguard Total Bond Market ETF",
    "AGG": "iShares Core U.S. Aggregate Bond ETF",
    "SGOV": "iShares 0-3 Month Treasury Bond ETF",
    "SHY": "iShares 1-3 Year Treasury Bond ETF",
    "IEF": "iShares 7-10 Year Treasury Bond ETF",
    "TLT": "iShares 20+ Year Treasury Bond ETF",
    "LQD": "iShares iBoxx Investment Grade Corp Bond",
    "HYG": "iShares iBoxx High Yield Corp Bond",
    "TIP": "iShares TIPS Bond ETF",
    "GLD": "SPDR Gold Shares",
    "IAU": "iShares Gold Trust",
    "SLV": "iShares Silver Trust",
    "USO": "United States Oil Fund",
    "DBC": "Invesco DB Commodity Index Tracking",
    "VNQ": "Vanguard Real Estate Index ETF",
}

SIGNAL_ORDER = [
    "STRONG BUY",
    "BUY (Accumulate)",
    "HOLD (Bullish Lean)",
    "HOLD (Consolidating)",
    "HOLD (Bearish Lean)",
    "SELL / TRIM",
    "STRONG SELL",
]

SIGNAL_ICONS = {
    "STRONG BUY": "🟢",
    "BUY (Accumulate)": "🟩",
    "HOLD (Bullish Lean)": "🔵",
    "HOLD (Consolidating)": "⚪",
    "HOLD (Bearish Lean)": "🟡",
    "SELL / TRIM": "🟧",
    "STRONG SELL": "🔴",
}


def style_signal_cell(val):
    """Applies subtle background color pills to Signal cells in DataFrames."""
    if "STRONG BUY" in str(val):
        return "background-color: rgba(16, 185, 129, 0.25); color: #059669; font-weight: bold;"
    elif "BUY" in str(val):
        return "background-color: rgba(16, 185, 129, 0.14); color: #10b981; font-weight: bold;"
    elif "STRONG SELL" in str(val):
        return "background-color: rgba(239, 68, 68, 0.25); color: #dc2626; font-weight: bold;"
    elif "SELL" in str(val):
        return "background-color: rgba(239, 68, 68, 0.14); color: #ef4444; font-weight: bold;"
    elif "Bullish Lean" in str(val):
        return "background-color: rgba(59, 130, 246, 0.15); color: #3b82f6; font-weight: 600;"
    elif "Bearish Lean" in str(val):
        return "background-color: rgba(245, 158, 11, 0.15); color: #d97706; font-weight: 600;"
    return "color: #6b7280; font-weight: 600;"


def interpret_volatility(vol_pct):
    daily_move = vol_pct / np.sqrt(252)
    if vol_pct < 15.0:
        regime = "Low / Calm (<15%)"
        short_meaning = f"Low risk (~±{daily_move:.2f}%/day)"
        detailed_meaning = (
            f"Low Volatility ({vol_pct:.2f}% annualized | ~±{daily_move:.2f}% expected daily move): "
            "Price swings are unusually calm and trends tend to be cleaner, allowing tighter stop-losses."
        )
    elif vol_pct < 25.0:
        regime = "Moderate / Normal (15–25%)"
        short_meaning = f"Normal swings (~±{daily_move:.2f}%/day)"
        detailed_meaning = (
            f"Moderate Volatility ({vol_pct:.2f}% annualized | ~±{daily_move:.2f}% expected daily move): "
            "Standard large-cap / broad ETF turbulence. Routine pullbacks to the 20-day MA offer normal entry points."
        )
    elif vol_pct < 40.0:
        regime = "Elevated / Active (25–40%)"
        short_meaning = f"Wide swings (~±{daily_move:.2f}%/day)"
        detailed_meaning = (
            f"Elevated Volatility ({vol_pct:.2f}% annualized | ~±{daily_move:.2f}% expected daily move): "
            "Above-average price swings. Scale into positions in smaller tranches and use wider ATR stops."
        )
    else:
        regime = "High / Turbulent (>40%)"
        short_meaning = f"High risk (~±{daily_move:.2f}%/day)"
        detailed_meaning = (
            f"High Volatility ({vol_pct:.2f}% annualized | ~±{daily_move:.2f}% expected daily move): "
            "Heavy turbulence—both upside spikes and sharp drawdowns are amplified. Size down and use limit orders."
        )
    return regime, short_meaning, detailed_meaning


def compute_wilder_rsi(close_series, period=14):
    delta = close_series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = pd.Series(np.nan, index=close_series.index)
    avg_loss = pd.Series(np.nan, index=close_series.index)
    avg_gain.iloc[period] = gain.iloc[1 : period + 1].mean()
    avg_loss.iloc[period] = loss.iloc[1 : period + 1].mean()

    for i in range(period + 1, len(close_series)):
        avg_gain.iloc[i] = (avg_gain.iloc[i - 1] * (period - 1) + gain.iloc[i]) / period
        avg_loss.iloc[i] = (avg_loss.iloc[i - 1] * (period - 1) + loss.iloc[i]) / period

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    rsi = rsi.mask((avg_loss == 0) & (avg_gain > 0), 100)
    rsi = rsi.mask((avg_gain == 0) & (avg_loss > 0), 0)
    rsi = rsi.mask((avg_gain == 0) & (avg_loss == 0), 50)
    return rsi


def evaluate_indicators(df):
    close = df["Close"].squeeze().dropna()
    has_volume = "Volume" in df.columns and not df["Volume"].dropna().empty
    has_hl = ("High" in df.columns) and ("Low" in df.columns)

    ma5 = close.rolling(5).mean()
    ma20 = close.rolling(20).mean()
    ma50 = close.rolling(50).mean()
    ma100 = close.rolling(100).mean()

    bb_std = close.rolling(20).std()
    bb_upper = ma20 + (2 * bb_std)
    bb_lower = ma20 - (2 * bb_std)

    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    macd_signal = macd.ewm(span=9, adjust=False).mean()
    macd_hist = macd - macd_signal

    rsi = compute_wilder_rsi(close, 14)

    if has_hl:
        high = df["High"].squeeze().reindex(close.index).ffill()
        low = df["Low"].squeeze().reindex(close.index).ffill()
        prev_close = close.shift(1)
        tr = pd.concat(
            [(high - low), (high - prev_close).abs(), (low - prev_close).abs()],
            axis=1,
        ).max(axis=1)
        atr14 = tr.rolling(14).mean()
    else:
        atr14 = close.diff().abs().rolling(14).mean()

    if has_volume:
        vol = df["Volume"].squeeze().reindex(close.index).fillna(0)
        vol_ma20 = vol.rolling(20).mean()
        rvol = vol / vol_ma20.replace(0, np.nan)
        obv = (np.sign(close.diff()).fillna(0) * vol).cumsum()
        obv_ma20 = obv.rolling(20).mean()
        c_rvol = float(rvol.iloc[-1]) if not np.isnan(rvol.iloc[-1]) else 1.0
        obv_rising = float(obv.iloc[-1]) > float(obv_ma20.iloc[-1])
    else:
        vol = pd.Series(0, index=close.index)
        rvol = pd.Series(1.0, index=close.index)
        obv = pd.Series(0, index=close.index)
        obv_ma20 = pd.Series(0, index=close.index)
        c_rvol = 1.0
        obv_rising = True

    daily_returns = close.pct_change()
    ann_vol = daily_returns.rolling(20).std() * np.sqrt(252)
    latest_vol_pct = float(ann_vol.iloc[-1]) * 100
    vol_regime, vol_short, vol_detailed = interpret_volatility(latest_vol_pct)

    curr_price = float(close.iloc[-1])
    c_ma20 = float(ma20.iloc[-1])
    c_ma50 = float(ma50.iloc[-1])
    c_ma100 = float(ma100.iloc[-1])
    c_rsi = float(rsi.iloc[-1])
    c_macd = float(macd.iloc[-1])
    c_macd_sig = float(macd_signal.iloc[-1])
    c_macd_hist = float(macd_hist.iloc[-1])
    prev_macd_hist = float(macd_hist.iloc[-2])
    c_bb_up = float(bb_upper.iloc[-1])
    c_bb_low = float(bb_lower.iloc[-1])
    c_atr = float(atr14.iloc[-1]) if not np.isnan(atr14.iloc[-1]) else curr_price * 0.02

    # 1. Short-Term MA Trend
    if curr_price > c_ma20 > c_ma50:
        ma_sig, ma_score = "Bullish (+1)", 1
    elif curr_price < c_ma20 < c_ma50:
        ma_sig, ma_score = "Bearish (-1)", -1
    else:
        ma_sig, ma_score = "Mixed / Neutral (0)", 0

    # 2. Golden / Death Cross
    if c_ma50 > c_ma100:
        cross_sig, cross_score = "Golden Cross (+1)", 1
    elif c_ma50 < c_ma100:
        cross_sig, cross_score = "Death Cross (-1)", -1
    else:
        cross_sig, cross_score = "Neutral (0)", 0

    # 3. RSI (14)
    if c_rsi < 30:
        rsi_sig, rsi_score = "Oversold — Strong Buy (+2)", 2
    elif c_rsi > 70:
        rsi_sig, rsi_score = "Overbought — Strong Sell (-2)", -2
    elif c_rsi >= 55:
        rsi_sig, rsi_score = "Bullish Momentum (+0.5)", 0.5
    elif c_rsi <= 45:
        rsi_sig, rsi_score = "Weak Momentum (-0.5)", -0.5
    else:
        rsi_sig, rsi_score = "Neutral Range (0)", 0

    # 4. MACD
    if c_macd > c_macd_sig and c_macd_hist > prev_macd_hist:
        macd_sig_label, macd_score = "Bullish & Rising (+1)", 1
    elif c_macd > c_macd_sig:
        macd_sig_label, macd_score = "Bullish but Slowing (+0.5)", 0.5
    elif c_macd < c_macd_sig and c_macd_hist < prev_macd_hist:
        macd_sig_label, macd_score = "Bearish & Falling (-1)", -1
    else:
        macd_sig_label, macd_score = "Bearish but Recovering (-0.5)", -0.5

    # 5. Bollinger Band %B
    bb_pct = (curr_price - c_bb_low) / (c_bb_up - c_bb_low) if (c_bb_up - c_bb_low) != 0 else 0.5
    if bb_pct <= 0.15:
        bb_sig, bb_score = "Lower Band Buy Zone (+1)", 1
    elif bb_pct >= 0.85:
        bb_sig, bb_score = "Upper Band Trim Zone (-1)", -1
    else:
        bb_sig, bb_score = f"Mid-Channel ({bb_pct*100:.0f}%B) (0)", 0

    # 6. Volume Confirmation
    if has_volume:
        day_up = curr_price >= float(close.iloc[-2])
        if c_rvol >= 1.3 and day_up and obv_rising:
            vol_sig, vol_score = f"High-Vol Buying ({c_rvol:.2f}x) (+0.5)", 0.5
        elif c_rvol >= 1.3 and not day_up and not obv_rising:
            vol_sig, vol_score = f"High-Vol Selling ({c_rvol:.2f}x) (-0.5)", -0.5
        elif obv_rising:
            vol_sig, vol_score = f"OBV Rising ({c_rvol:.2f}x) (+0.25)", 0.25
        else:
            vol_sig, vol_score = f"OBV Soft ({c_rvol:.2f}x) (-0.25)", -0.25
    else:
        vol_sig, vol_score = "N/A", 0.0

    total_score = round(ma_score + cross_score + rsi_score + macd_score + bb_score + vol_score, 2)

    atr_stop = max(0.01, curr_price - (2.0 * c_atr))
    atr_target = curr_price + (3.0 * c_atr)
    pullback_entry = max(c_bb_low, min(c_ma20, curr_price - 0.5 * c_atr))

    if total_score >= 2.5:
        overall_signal = "STRONG BUY"
        horizon = "3–12 Months (Trend + Momentum + Volume Aligned)"
        short_action = f"Buy near ${curr_price:.2f} | Stop ${atr_stop:.2f} | Target ${atr_target:.2f}"
        action_plan = [
            f"<b>New Position:</b> Enter near <b>${curr_price:.2f}</b> or scale in on dips toward <b>${pullback_entry:.2f}</b>.",
            f"<b>Existing Position:</b> Hold and let winners run; add shares while price stays above MA20 (<b>${c_ma20:.2f}</b>).",
            f"<b>ATR Risk/Reward:</b> Stop-loss at <b>${atr_stop:.2f}</b> (-2×ATR) | Upside target at <b>${atr_target:.2f}</b> (+3×ATR).",
        ]
    elif total_score >= 1.0:
        overall_signal = "BUY (Accumulate)"
        horizon = "2–8 Weeks (Early Uptrend / Momentum Build)"
        short_action = f"Scale in ${pullback_entry:.2f}–${curr_price:.2f} | Stop ${atr_stop:.2f}"
        action_plan = [
            f"<b>New Position:</b> Dollar-cost average (50% near <b>${curr_price:.2f}</b>, 50% on a pullback to <b>${pullback_entry:.2f}</b>).",
            "<b>Existing Position:</b> Hold existing shares; momentum favors upside while MACD stays above its signal line.",
            f"<b>ATR Risk/Reward:</b> Protect downside at <b>${atr_stop:.2f}</b> and watch <b>${atr_target:.2f}</b> as upside target.",
        ]
    elif total_score <= -2.5:
        overall_signal = "STRONG SELL"
        horizon = "Exit / Stay Out 3–12 Months"
        short_action = f"Exit near ${curr_price:.2f}; wait to reclaim ${c_ma20:.2f}"
        action_plan = [
            f"<b>Existing Position:</b> Exit or significantly reduce near <b>${curr_price:.2f}</b>—trend, momentum, and volume are bearish.",
            f"<b>New Position:</b> Stay on the sidelines until price reclaims <b>${c_ma20:.2f}</b> (MA20) or RSI drops below 30.",
            f"<b>Re-entry Watch:</b> Look for base-building near lower Bollinger support around <b>${c_bb_low:.2f}</b>.",
        ]
    elif total_score <= -1.0:
        overall_signal = "SELL / TRIM"
        horizon = "2–6 Weeks (Bearish Momentum / Overextended)"
        short_action = f"Trim profits; trail stop below ${c_ma20:.2f}"
        action_plan = [
            f"<b>Existing Position:</b> Take partial profits or tighten stop-losses just below <b>${c_ma20:.2f}</b> (MA20).",
            f"<b>New Position:</b> Be patient; better risk/reward entry is likely near <b>${c_bb_low:.2f}</b>.",
            f"<b>Upgrade Trigger:</b> Improves to Hold/Buy if price closes back above <b>${max(c_ma20, c_ma50):.2f}</b>.",
        ]
    else:
        if total_score > 0:
            overall_signal = "HOLD (Bullish Lean)"
            lean_note = "Underlying trend and OBV are constructive, but price is mid-range without a breakout trigger."
            short_action = f"Hold; buy dip ${pullback_entry:.2f} or breakout > ${c_bb_up:.2f}"
        elif total_score < 0:
            overall_signal = "HOLD (Bearish Lean)"
            lean_note = "Momentum is softening, though not yet in a confirmed breakdown."
            short_action = f"Hold cautiously; stop below ${atr_stop:.2f}"
        else:
            overall_signal = "HOLD (Consolidating)"
            lean_note = "Indicators are evenly balanced—asset is trading sideways in a range."
            short_action = f"Hold range (${pullback_entry:.2f}–${c_bb_up:.2f}); await breakout"

        horizon = "1–4 Weeks (Range-Bound / Awaiting Breakout)"
        action_plan = [
            f"<b>Why Hold:</b> {lean_note}",
            f"<b>Existing Position:</b> Keep holding—no urgent sell trigger yet. Place an ATR protective stop at <b>${atr_stop:.2f}</b>.",
            f"<b>New Position:</b> Don't chase at <b>${curr_price:.2f}</b>. Set a limit buy near <b>${pullback_entry:.2f}</b>, or wait for a high-volume breakout above <b>${c_bb_up:.2f}</b>.",
        ]

    breakdown = [
        {"Indicator": "Short-Term Trend (Price vs MA20/MA50)", "Current Reading": f"${curr_price:.2f} vs ${c_ma20:.2f} / ${c_ma50:.2f}", "Signal": ma_sig, "Horizon": "1–3 Months"},
        {"Indicator": "Long-Term Cross (MA50 vs MA100)", "Current Reading": f"MA50: ${c_ma50:.2f} vs MA100: ${c_ma100:.2f}", "Signal": cross_sig, "Horizon": "3–12+ Months"},
        {"Indicator": "MACD (12, 26, 9)", "Current Reading": f"MACD: {c_macd:.2f} | Sig: {c_macd_sig:.2f}", "Signal": macd_sig_label, "Horizon": "2–6 Weeks"},
        {"Indicator": "14-Day RSI", "Current Reading": f"{c_rsi:.2f}", "Signal": rsi_sig, "Horizon": "1–2 Weeks"},
        {"Indicator": "Bollinger Bands (20, 2)", "Current Reading": f"${c_bb_low:.2f} – ${c_bb_up:.2f}", "Signal": bb_sig, "Horizon": "3–10 Days"},
        {"Indicator": "Volume & OBV Confirmation", "Current Reading": f"RVOL: {c_rvol:.2f}x | OBV {'Up' if obv_rising else 'Down'}", "Signal": vol_sig, "Horizon": "Breakout Filter"},
    ]

    series_dict = {
        "close": close,
        "ma5": ma5,
        "ma20": ma20,
        "ma50": ma50,
        "ma100": ma100,
        "bb_upper": bb_upper,
        "bb_lower": bb_lower,
        "macd": macd,
        "macd_signal": macd_signal,
        "macd_hist": macd_hist,
        "rsi": rsi,
        "ann_vol": ann_vol,
        "volume": vol,
        "rvol": rvol,
    }

    metrics_dict = {
        "price": curr_price,
        "rsi": c_rsi,
        "ma20": c_ma20,
        "ma50": c_ma50,
        "atr": c_atr,
        "atr_stop": atr_stop,
        "atr_target": atr_target,
        "rvol": c_rvol,
        "vol_pct": latest_vol_pct,
        "vol_regime": vol_regime,
        "vol_short": vol_short,
        "vol_detailed": vol_detailed,
        "short_action": short_action,
    }

    return overall_signal, total_score, horizon, action_plan, breakdown, series_dict, metrics_dict


def run_strategy_backtest(close_series, window_days):
    df = pd.DataFrame({"Close": close_series})
    ma20 = df["Close"].rolling(20).mean()
    ma50 = df["Close"].rolling(50).mean()
    ma100 = df["Close"].rolling(100).mean()

    bb_std = df["Close"].rolling(20).std()
    bb_upper = ma20 + 2 * bb_std
    bb_lower = ma20 - 2 * bb_std

    ema12 = df["Close"].ewm(span=12, adjust=False).mean()
    ema26 = df["Close"].ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    macd_sig = macd.ewm(span=9, adjust=False).mean()
    macd_hist = macd - macd_sig

    rsi = compute_wilder_rsi(df["Close"], 14)

    score = pd.Series(0.0, index=df.index)
    score += np.where((df["Close"] > ma20) & (ma20 > ma50), 1.0, np.where((df["Close"] < ma20) & (ma20 < ma50), -1.0, 0.0))
    score += np.where(ma50 > ma100, 1.0, np.where(ma50 < ma100, -1.0, 0.0))
    score += np.where(rsi < 30, 2.0, np.where(rsi > 70, -2.0, np.where(rsi >= 55, 0.5, np.where(rsi <= 45, -0.5, 0.0))))
    score += np.where((macd > macd_sig) & (macd_hist > macd_hist.shift(1)), 1.0, np.where(macd > macd_sig, 0.5, np.where((macd < macd_sig) & (macd_hist < macd_hist.shift(1)), -1.0, -0.5)))
    bb_pct = (df["Close"] - bb_lower) / (bb_upper - bb_lower).replace(0, np.nan)
    score += np.where(bb_pct <= 0.15, 1.0, np.where(bb_pct >= 0.85, -1.0, 0.0))

    bt_close = df["Close"].iloc[100:].iloc[-window_days:]
    bt_score = score.iloc[100:].iloc[-window_days:]

    position = 0
    positions = []
    trade_returns = []
    entry_price = 0.0

    for px, sc in zip(bt_close.values, bt_score.values):
        if position == 0 and sc >= 1.5:
            position = 1
            entry_price = px
        elif position == 1 and sc <= -1.0:
            position = 0
            trade_returns.append((px / entry_price) - 1.0)
        positions.append(position)

    if position == 1 and entry_price > 0:
        trade_returns.append((bt_close.iloc[-1] / entry_price) - 1.0)

    pos_series = pd.Series(positions, index=bt_close.index).shift(1).fillna(0)
    asset_ret = bt_close.pct_change().fillna(0)
    strat_ret = asset_ret * pos_series

    strat_cum = (1 + strat_ret).cumprod()
    bh_cum = (1 + asset_ret).cumprod()

    strat_total_pct = (strat_cum.iloc[-1] - 1) * 100
    bh_total_pct = (bh_cum.iloc[-1] - 1) * 100
    win_rate = (sum(1 for r in trade_returns if r > 0) / len(trade_returns) * 100) if trade_returns else 0.0

    return {
        "strat_cum": strat_cum,
        "bh_cum": bh_cum,
        "strat_total_pct": strat_total_pct,
        "bh_total_pct": bh_total_pct,
        "num_trades": len(trade_returns),
        "win_rate": win_rate,
    }


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_fundamentals_and_earnings(ticker_symbol):
    t_obj = yf.Ticker(ticker_symbol)
    earnings_str = "N/A"
    days_to_earnings = None

    try:
        cal = t_obj.calendar
        if isinstance(cal, dict) and "Earnings Date" in cal and len(cal["Earnings Date"]) > 0:
            next_ed = pd.to_datetime(cal["Earnings Date"][0]).date()
            earnings_str = next_ed.strftime("%Y-%m-%d")
            days_to_earnings = (next_ed - datetime.date.today()).days
    except Exception:
        pass

    info = {}
    try:
        info = t_obj.info or {}
    except Exception:
        info = {}

    return {
        "name": info.get("shortName", ticker_symbol),
        "sector": info.get("sector", "N/A"),
        "trailing_pe": info.get("trailingPE"),
        "forward_pe": info.get("forwardPE"),
        "target_price": info.get("targetMeanPrice"),
        "week52_high": info.get("fiftyTwoWeekHigh"),
        "week52_low": info.get("fiftyTwoWeekLow"),
        "earnings_date": earnings_str,
        "days_to_earnings": days_to_earnings,
    }


@st.cache_data(ttl=3600, show_spinner=False)
def scan_universe(tickers, name_map=None):
    chunk_size = 50
    close_frames = []
    vol_frames = []

    for i in range(0, len(tickers), chunk_size):
        batch = tickers[i : i + chunk_size]
        raw = yf.download(
            batch, period="6mo", auto_adjust=True, progress=False, threads=True
        )
        if not raw.empty:
            if isinstance(raw.columns, pd.MultiIndex):
                close_frames.append(raw["Close"])
                if "Volume" in raw.columns.get_level_values(0):
                    vol_frames.append(raw["Volume"])
            else:
                close_frames.append(raw[["Close"]].rename(columns={"Close": batch[0]}))
                if "Volume" in raw.columns:
                    vol_frames.append(raw[["Volume"]].rename(columns={"Volume": batch[0]}))
        time.sleep(0.35)

    if not close_frames:
        return pd.DataFrame()

    combined_close = pd.concat(close_frames, axis=1)
    combined_close = combined_close.loc[:, ~combined_close.columns.duplicated()]

    combined_vol = pd.concat(vol_frames, axis=1) if vol_frames else pd.DataFrame()
    if not combined_vol.empty:
        combined_vol = combined_vol.loc[:, ~combined_vol.columns.duplicated()]

    results = []
    for t in tickers:
        if t in combined_close.columns:
            s_close = combined_close[t].dropna()
            if len(s_close) >= 101:
                try:
                    t_df = pd.DataFrame({"Close": s_close})
                    if not combined_vol.empty and t in combined_vol.columns:
                        t_df["Volume"] = combined_vol[t].reindex(s_close.index).fillna(0)

                    sig, score, hor, _, _, _, m = evaluate_indicators(t_df)
                    ret_1m = ((s_close.iloc[-1] / s_close.iloc[-21]) - 1) * 100 if len(s_close) >= 21 else 0.0
                    row = {"Ticker": t}
                    if name_map is not None:
                        row["Fund Name"] = name_map.get(t, "")
                    row.update({
                        "Signal": sig,
                        "Score": score,
                        "Price ($)": round(m["price"], 2),
                        "1M Return (%)": round(float(ret_1m), 2),
                        "RSI (14)": round(m["rsi"], 1),
                        "RVOL": round(m["rvol"], 2),
                        "Ann. Vol (%)": round(m["vol_pct"], 1),
                        "Volatility Signifies": m["vol_short"],
                        "Suggested Horizon": hor,
                        "What To Do": m["short_action"],
                    })
                    results.append(row)
                except Exception:
                    continue

    return pd.DataFrame(results)


# ==========================================
# CLEAN SIDEBAR: GLOBAL SETTINGS & QUICK GUIDE
# ==========================================
with st.sidebar:
    st.title("📈 AlphaPulse")
    st.caption("Technical & Portfolio Decision Engine")
    st.markdown("---")

    st.subheader("Risk & Position Calculator")
    account_size = st.number_input("Portfolio / Account Size ($)", min_value=500, value=25000, step=1000)
    risk_pct = st.slider("Max Risk per Trade (%)", min_value=0.5, max_value=5.0, value=1.0, step=0.5)

    st.markdown("---")
    st.subheader("Quick Signal Legend")
    st.markdown(
        """
        - 🟢 **Strong Buy (`>= +2.5`)**: Trend, momentum & volume aligned
        - 🟩 **Buy (`+1.0 to +2.4`)**: Early uptrend / accumulation
        - 🔵 **Hold — Bullish Lean**: Constructive, buy dips
        - ⚪ **Hold — Consolidating**: Range-bound, wait for breakout
        - 🟡 **Hold — Bearish Lean**: Softening, tighten stops
        - 🟧 **Sell / Trim (`-1.0 to -2.4`)**: Take partial profits
        - 🔴 **Strong Sell (`<= -2.5`)**: Confirmed downtrend
        """
    )
    st.markdown("---")
    st.caption("Educational analytics only — not financial advice.")

# ==========================================
# HEADER & NAVIGATION TABS
# ==========================================
st.title("Stock Trend, Backtest, Portfolio & ETF Screener")

tab1, tab2, tab3, tab4 = st.tabs([
    "🔍 Single Stock & Backtest",
    "💼 Portfolio & Rebalancing",
    "📊 Top 250 Stocks Screener",
    "🌐 Notable ETFs Screener",
])


# ==========================================
# TAB 1: INDIVIDUAL STOCK ANALYSIS
# ==========================================
with tab1:
    # Inline controls right at the top of Tab 1
    ctrl1, ctrl2, ctrl3 = st.columns([2, 1.5, 1.5])
    with ctrl1:
        default_ticker = st.session_state.get("selected_ticker", "BAC")
        ticker = st.text_input("Search Ticker Symbol", value=default_ticker).upper().strip()
    with ctrl2:
        lookback = st.selectbox("Chart & Backtest Window", ["6mo", "1y", "2y", "5y"], index=1)
    with ctrl3:
        chart_style = st.selectbox("Price Chart Style", ["Candlestick + Bands", "Line + Moving Averages"], index=0)

    hist_data = yf.download(ticker, period="5y", auto_adjust=True, progress=False)

    if hist_data.empty or len(hist_data) < 105:
        st.error("Not enough historical data found. Please verify the ticker symbol.")
    else:
        if isinstance(hist_data.columns, pd.MultiIndex):
            hist_data.columns = hist_data.columns.get_level_values(0)

        fund = fetch_fundamentals_and_earnings(ticker)
        overall_signal, total_score, horizon, action_plan, breakdown, s, m = evaluate_indicators(hist_data)

        window_days = {"6mo": 126, "1y": 252, "2y": 504, "5y": len(hist_data)}[lookback]
        w_slice = slice(-window_days, None)

        st.markdown(f"### {fund['name']} (`{ticker}`)")
        st.caption(f"Sector: **{fund['sector']}**  •  Next Scheduled Earnings: **{fund['earnings_date']}**  •  Last Close: **{hist_data.index[-1].strftime('%Y-%m-%d')}**")

        # Earnings Event Guardrail
        d_earn = fund["days_to_earnings"]
        if d_earn is not None and 0 <= d_earn <= 14:
            st.error(
                f"⚠️ **Earnings Event Guardrail:** {ticker} reports earnings in **{d_earn} day(s)** ({fund['earnings_date']}). "
                "Expect heightened overnight gap risk—consider waiting until after the report or sizing down."
            )

        # Styled Hero Signal Banner
        card_class = "signal-buy" if "BUY" in overall_signal else ("signal-sell" if "SELL" in overall_signal else "signal-hold")
        icon = SIGNAL_ICONS.get(overall_signal, "📌")
        action_html = "".join([f"<li style='margin-bottom:6px;'>{step}</li>" for step in action_plan])

        st.markdown(
            f"""
            <div class="signal-card {card_class}">
                <div style="font-size: 22px; font-weight: 700; margin-bottom: 6px;">
                    {icon} {overall_signal}  |  Composite Score: {total_score:+.2f} / 6.0
                </div>
                <div style="font-size: 15px; margin-bottom: 10px;">
                    <strong>Suggested Holding Horizon:</strong> {horizon}
                </div>
                <ul style="margin-bottom: 0; padding-left: 20px; font-size: 14.5px;">
                    {action_html}
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Top KPI Metrics Row
        k1, k2, k3, k4, k5 = st.columns(5)
        daily_chg = ((m["price"] / float(s["close"].iloc[-2])) - 1) * 100
        k1.metric("Current Price", f"${m['price']:.2f}", f"{daily_chg:+.2f}%")
        k2.metric("14-Day RSI", f"{m['rsi']:.1f}", "Overbought" if m["rsi"] > 70 else ("Oversold" if m["rsi"] < 30 else "Neutral"), delta_color="off")
        k3.metric("Relative Volume", f"{m['rvol']:.2f}x", "High Activity" if m["rvol"] >= 1.3 else "Normal", delta_color="off")
        k4.metric("20-Day Ann. Vol", f"{m['vol_pct']:.1f}%", m["vol_regime"].split(" (")[0], delta_color="off")
        k5.metric("14-Day ATR", f"${m['atr']:.2f}", f"Stop: ${m['atr_stop']:.2f}", delta_color="off")

        st.info(f"**What Volatility Signifies for {ticker}:** {m['vol_detailed']}")

        # Interactive Plotly Chart 1: Price, MAs & Bollinger Bands
        st.subheader("Interactive Price, Moving Averages & Bollinger Bands")
        fig1 = go.Figure()

        idx_slice = s["close"].iloc[w_slice].index
        if chart_style == "Candlestick + Bands" and all(c in hist_data.columns for c in ["Open", "High", "Low", "Close"]):
            sub_ohlc = hist_data.iloc[w_slice]
            fig1.add_trace(
                go.Candlestick(
                    x=sub_ohlc.index,
                    open=sub_ohlc["Open"],
                    high=sub_ohlc["High"],
                    low=sub_ohlc["Low"],
                    close=sub_ohlc["Close"],
                    name="OHLC",
                )
            )
        else:
            fig1.add_trace(
                go.Scatter(
                    x=idx_slice,
                    y=s["close"].iloc[w_slice],
                    mode="lines",
                    name="Close Price",
                    line=dict(color="#111827", width=2.2),
                )
            )

        fig1.add_trace(go.Scatter(x=idx_slice, y=s["ma20"].iloc[w_slice], mode="lines", name="MA20", line=dict(color="#2563eb", width=1.4, dash="dash")))
        fig1.add_trace(go.Scatter(x=idx_slice, y=s["ma50"].iloc[w_slice], mode="lines", name="MA50", line=dict(color="#f59e0b", width=1.6)))
        fig1.add_trace(go.Scatter(x=idx_slice, y=s["ma100"].iloc[w_slice], mode="lines", name="MA100", line=dict(color="#8b5cf6", width=1.6)))

        # Bollinger Bands Shaded Envelope
        fig1.add_trace(
            go.Scatter(
                x=idx_slice,
                y=s["bb_upper"].iloc[w_slice],
                mode="lines",
                name="Upper BB",
                line=dict(color="rgba(107, 114, 128, 0.4)", width=1),
            )
        )
        fig1.add_trace(
            go.Scatter(
                x=idx_slice,
                y=s["bb_lower"].iloc[w_slice],
                mode="lines",
                name="Lower BB",
                fill="tonexty",
                fillcolor="rgba(107, 114, 128, 0.10)",
                line=dict(color="rgba(107, 114, 128, 0.4)", width=1),
            )
        )

        # Horizontal ATR Stop & Target Lines
        fig1.add_hline(y=m["atr_stop"], line_dash="dot", line_color="#ef4444", annotation_text=f"ATR Stop (${m['atr_stop']:.2f})")
        fig1.add_hline(y=m["atr_target"], line_dash="dot", line_color="#10b981", annotation_text=f"ATR Target (${m['atr_target']:.2f})")

        fig1.update_layout(
            height=480,
            xaxis_rangeslider_visible=False,
            hovermode="x unified",
            margin=dict(l=10, r=10, t=30, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            yaxis_title="Price ($)",
        )
        st.plotly_chart(fig1, use_container_width=True)

        # Sub-tabs for clean organization of Details, Backtest, Risk & Fundamentals
        sub_t1, sub_t2, sub_t3 = st.tabs([
            "📐 Indicator Breakdown & Momentum Charts",
            "🧪 Strategy Backtester",
            "🛡️ Position Sizing & Fundamentals",
        ])

        with sub_t1:
            st.dataframe(pd.DataFrame(breakdown), use_container_width=True, hide_index=True)

            fig2 = make_subplots(
                rows=3,
                cols=1,
                shared_xaxes=True,
                vertical_spacing=0.06,
                row_heights=[0.36, 0.36, 0.28],
                subplot_titles=("MACD (12, 26, 9)", "14-Day RSI", "Daily Trading Volume"),
            )

            # MACD
            hist_vals = s["macd_hist"].iloc[w_slice]
            bar_colors = ["#10b981" if v >= 0 else "#ef4444" for v in hist_vals]
            fig2.add_trace(go.Bar(x=idx_slice, y=hist_vals, name="MACD Hist", marker_color=bar_colors, opacity=0.5), row=1, col=1)
            fig2.add_trace(go.Scatter(x=idx_slice, y=s["macd"].iloc[w_slice], name="MACD", line=dict(color="#2563eb", width=1.6)), row=1, col=1)
            fig2.add_trace(go.Scatter(x=idx_slice, y=s["macd_signal"].iloc[w_slice], name="Signal", line=dict(color="#f97316", width=1.6)), row=1, col=1)

            # RSI
            fig2.add_trace(go.Scatter(x=idx_slice, y=s["rsi"].iloc[w_slice], name="RSI (14)", line=dict(color="#8b5cf6", width=1.8)), row=2, col=1)
            fig2.add_hline(y=70, line_dash="dash", line_color="#ef4444", row=2, col=1)
            fig2.add_hline(y=30, line_dash="dash", line_color="#10b981", row=2, col=1)
            fig2.update_yaxes(range=[0, 100], row=2, col=1)

            # Volume
            vol_slice = s["volume"].iloc[w_slice]
            fig2.add_trace(go.Bar(x=idx_slice, y=vol_slice / 1e6, name="Volume (M)", marker_color="#64748b", opacity=0.6), row=3, col=1)
            fig2.add_trace(go.Scatter(x=idx_slice, y=(vol_slice.rolling(20).mean()) / 1e6, name="20D Avg Vol", line=dict(color="#dc2626", width=1.4, dash="dash")), row=3, col=1)

            fig2.update_layout(height=650, hovermode="x unified", margin=dict(l=10, r=10, t=35, b=10), showlegend=False)
            st.plotly_chart(fig2, use_container_width=True)

            # Interactive Volatility Chart
            fig_vol = go.Figure()
            fig_vol.add_trace(
                go.Scatter(
                    x=idx_slice,
                    y=s["ann_vol"].iloc[w_slice] * 100,
                    mode="lines",
                    name="20D Annualized Vol (%)",
                    line=dict(color="#f59e0b", width=2),
                    fill="tozeroy",
                    fillcolor="rgba(245, 158, 11, 0.12)",
                )
            )
            fig_vol.add_hline(y=15, line_dash="dot", line_color="#10b981", annotation_text="Low (15%)")
            fig_vol.add_hline(y=25, line_dash="dot", line_color="#3b82f6", annotation_text="Elevated (25%)")
            fig_vol.add_hline(y=40, line_dash="dot", line_color="#ef4444", annotation_text="Turbulent (40%)")
            fig_vol.update_layout(
                title="20-Day Annualized Volatility (%)",
                height=320,
                hovermode="x unified",
                margin=dict(l=10, r=10, t=40, b=10),
                yaxis_title="Volatility (%)",
            )
            st.plotly_chart(fig_vol, use_container_width=True)

        with sub_t2:
            st.write(f"Backtesting technical rules on **{ticker}** over the **{lookback}** window (Long when Score $\ge +1.5$, Exit when Score $\le -1.0$):")
            bt = run_strategy_backtest(s["close"], window_days)

            b1, b2, b3, b4 = st.columns(4)
            diff_vs_bh = bt["strat_total_pct"] - bt["bh_total_pct"]
            b1.metric("Strategy Return", f"{bt['strat_total_pct']:+.2f}%", f"{diff_vs_bh:+.2f}% vs Buy & Hold")
            b2.metric("Buy & Hold Return", f"{bt['bh_total_pct']:+.2f}%")
            b3.metric("Completed Trades", f"{bt['num_trades']}")
            b4.metric("Win Rate", f"{bt['win_rate']:.1f}%")

            fig_bt = go.Figure()
            fig_bt.add_trace(go.Scatter(x=bt["strat_cum"].index, y=bt["strat_cum"] * 100, name="Technical Strategy ($100)", line=dict(color="#10b981", width=2.4)))
            fig_bt.add_trace(go.Scatter(x=bt["bh_cum"].index, y=bt["bh_cum"] * 100, name="Buy & Hold ($100)", line=dict(color="#6b7280", width=1.8, dash="dash")))
            fig_bt.update_layout(
                title=f"Growth of $100: Indicator Strategy vs. Buy & Hold ({ticker})",
                height=400,
                hovermode="x unified",
                margin=dict(l=10, r=10, t=40, b=10),
                yaxis_title="Portfolio Value ($)",
            )
            st.plotly_chart(fig_bt, use_container_width=True)

        with sub_t3:
            st.markdown("#### Position Sizing Calculator (Adjust Account & Risk in Left Sidebar)")
            risk_dollars = account_size * (risk_pct / 100.0)
            stop_dist = max(0.01, m["price"] - m["atr_stop"])
            rec_shares = int(risk_dollars // stop_dist)
            position_cost = rec_shares * m["price"]

            r1, r2, r3, r4 = st.columns(4)
            r1.metric("Max Dollar Risk", f"${risk_dollars:,.2f}", f"{risk_pct}% of ${account_size:,.0f}", delta_color="off")
            r2.metric("Recommended Shares", f"{rec_shares:,} shares")
            r3.metric("Total Position Cost", f"${position_cost:,.2f}")
            r4.metric("Reward / Risk Ratio", "1.50 : 1", f"Stop ${m['atr_stop']:.2f} | Target ${m['atr_target']:.2f}", delta_color="off")

            st.markdown("#### Fundamental Valuation & Wall Street Consensus")
            f1, f2, f3, f4 = st.columns(4)
            f1.metric("Trailing P/E", f"{fund['trailing_pe']:.1f}x" if fund["trailing_pe"] else "N/A")
            f2.metric("Forward P/E", f"{fund['forward_pe']:.1f}x" if fund["forward_pe"] else "N/A")
            if fund["target_price"]:
                upside = ((fund["target_price"] / m["price"]) - 1) * 100
                f3.metric("Analyst Mean Target", f"${fund['target_price']:.2f}", f"{upside:+.1f}% implied")
            else:
                f3.metric("Analyst Mean Target", "N/A")
            if fund["week52_low"] and fund["week52_high"]:
                f4.metric("52-Week Range", f"${fund['week52_low']:.2f} – ${fund['week52_high']:.2f}")
            else:
                f4.metric("52-Week Range", "N/A")


# ==========================================
# TAB 2: PORTFOLIO PERFORMANCE & REBALANCING
# ==========================================
with tab2:
    st.subheader("Interactive Portfolio Builder & Rebalancing")

    p_ctrl1, p_ctrl2, p_ctrl3 = st.columns([2.2, 1, 1])
    with p_ctrl1:
        default_port_df = pd.DataFrame({
            "Ticker": ["BAC", "AAPL", "MSFT", "JPM"],
            "Weight (%)": [25.0, 25.0, 25.0, 25.0],
        })
        st.caption("Edit tickers or weights directly in the table below (add/delete rows freely):")
        edited_port = st.data_editor(
            default_port_df,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
        )
    with p_ctrl2:
        start_date = st.date_input("Backtest Start Date", value=pd.to_datetime("2024-01-01"))
    with p_ctrl3:
        initial_investment = st.number_input("Initial Capital ($)", min_value=100, value=10000, step=500)

    clean_port = edited_port.dropna(subset=["Ticker", "Weight (%)"])
    tickers_list = [str(t).strip().upper() for t in clean_port["Ticker"] if str(t).strip()]
    raw_weights = np.array([float(w) for w in clean_port["Weight (%)"]])

    if len(tickers_list) == 0 or raw_weights.sum() <= 0:
        st.warning("Please enter at least one valid ticker and positive weight.")
    else:
        if not np.isclose(raw_weights.sum(), 100.0):
            st.info(f"Weights sum to {raw_weights.sum():.1f}% — automatically normalized to 100%.")
        weights = raw_weights / raw_weights.sum()

        all_tickers = tickers_list + ["SPY"]
        port_raw = yf.download(all_tickers, start=start_date, auto_adjust=True, progress=False)["Close"]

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
            spy_total_ret = (cum_spy.iloc[-1] / initial_investment - 1) * 100
            ann_return = ((1 + portfolio_returns.mean()) ** 252 - 1) * 100
            ann_vol = portfolio_returns.std() * np.sqrt(252) * 100
            sharpe_ratio = (ann_return - 4.0) / ann_vol if ann_vol != 0 else 0

            pk1, pk2, pk3, pk4 = st.columns(4)
            pk1.metric("Ending Portfolio Value", f"${cum_portfolio.iloc[-1]:,.2f}", f"{total_return:+.2f}% ({total_return - spy_total_ret:+.2f}% vs SPY)")
            pk2.metric("Annualized Return", f"{ann_return:.2f}%")
            pk3.metric("Annualized Volatility", f"{ann_vol:.2f}%")
            pk4.metric("Sharpe Ratio (Rf=4%)", f"{sharpe_ratio:.2f}")

            # Interactive Plotly Portfolio Growth Chart
            fig_p1 = go.Figure()
            fig_p1.add_trace(go.Scatter(x=cum_portfolio.index, y=cum_portfolio, name="Your Portfolio", line=dict(color="#2563eb", width=2.5)))
            fig_p1.add_trace(go.Scatter(x=cum_spy.index, y=cum_spy, name="S&P 500 (SPY)", line=dict(color="#6b7280", width=1.8, dash="dash")))
            fig_p1.update_layout(
                title="Cumulative Portfolio Growth vs. S&P 500 (SPY)",
                height=420,
                hovermode="x unified",
                margin=dict(l=10, r=10, t=40, b=10),
                yaxis_title="Value ($)",
            )
            st.plotly_chart(fig_p1, use_container_width=True)

            col_left, col_right = st.columns([1, 1.15])
            with col_left:
                fig_p2 = px.pie(
                    names=tickers_list,
                    values=weights * 100,
                    hole=0.45,
                    title="Current Portfolio Allocation",
                )
                fig_p2.update_traces(textposition="inside", textinfo="percent+label")
                fig_p2.update_layout(height=380, margin=dict(l=10, r=10, t=40, b=10), showlegend=False)
                st.plotly_chart(fig_p2, use_container_width=True)

            with col_right:
                corr_matrix = port_daily_returns.corr().round(2)
                fig_corr = px.imshow(
                    corr_matrix,
                    text_auto=True,
                    color_continuous_scale="RdYlGn_r",
                    zmin=-1,
                    zmax=1,
                    title="Correlation Matrix (Diversification Check)",
                )
                fig_corr.update_layout(height=380, margin=dict(l=10, r=10, t=40, b=10))
                st.plotly_chart(fig_corr, use_container_width=True)

            st.subheader("Holdings Signals & Signal-Weighted Rebalancing")
            indiv_total_ret = (port_prices.iloc[-1] / port_prices.iloc[0] - 1) * 100
            indiv_ann_vol = port_daily_returns.std() * np.sqrt(252) * 100

            signals, scores, horizons, next_steps = [], [], [], []
            for t in tickers_list:
                t_df = pd.DataFrame({"Close": port_prices[t]})
                if len(t_df) >= 105:
                    sig, sc, hor, _, _, _, m = evaluate_indicators(t_df)
                    signals.append(sig)
                    scores.append(sc)
                    horizons.append(hor)
                    next_steps.append(m["short_action"])
                else:
                    signals.append("HOLD")
                    scores.append(0.0)
                    horizons.append("Need >105 days")
                    next_steps.append("Choose an earlier start date.")

            raw_tilts = np.array([max(0.05, w * (1 + 0.15 * sc)) for w, sc in zip(weights, scores)])
            suggested_weights = (raw_tilts / raw_tilts.sum()) * 100
            weight_diff = suggested_weights - (weights * 100)

            summary_df = pd.DataFrame({
                "Ticker": tickers_list,
                "Current Wt (%)": (weights * 100).round(1),
                "Suggested Wt (%)": suggested_weights.round(1),
                "Shift": [f"{d:+.1f}%" for d in weight_diff],
                "Return (%)": indiv_total_ret.values.round(2),
                "Ann. Vol (%)": indiv_ann_vol.values.round(2),
                "Signal": signals,
                "Horizon": horizons,
                "Actionable Guidance": next_steps,
            })
            st.dataframe(
                summary_df.style.map(style_signal_cell, subset=["Signal"]),
                use_container_width=True,
                hide_index=True,
            )


# ==========================================
# HELPER RENDERER FOR TABS 3 & 4 SCREENERS
# ==========================================
def render_screener_tab(title, subtitle, df, key_prefix):
    st.subheader(title)
    st.write(subtitle)
    st.caption("**Volatility Key:** `<15%` Calm/Steady • `15–25%` Normal • `25–40%` Elevated (scale in) • `>40%` High/Turbulent (size down)")

    c1, c2, c3, c4 = st.columns([1, 1.5, 1.5, 1])
    with c1:
        if st.button("🔄 Refresh Scan", key=f"{key_prefix}_refresh", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    with c2:
        search_q = st.text_input("Search Ticker / Name", key=f"{key_prefix}_search", placeholder="e.g., NVDA, QQQ, Gold").strip()
    with c3:
        vol_filter = st.selectbox(
            "Filter by Volatility Regime",
            ["All Regimes", "Low / Calm (<15%)", "Moderate (15–25%)", "Elevated (25–40%)", "High (>40%)"],
            key=f"{key_prefix}_vol",
        )
    with c4:
        csv_data = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 Export CSV",
            data=csv_data,
            file_name=f"{key_prefix}_signals.csv",
            mime="text/csv",
            use_container_width=True,
        )

    filtered = df.copy()
    if search_q:
        mask = filtered["Ticker"].str.contains(search_q.upper(), na=False)
        if "Fund Name" in filtered.columns:
            mask = mask | filtered["Fund Name"].str.contains(search_q, case=False, na=False)
        filtered = filtered[mask]

    if vol_filter == "Low / Calm (<15%)":
        filtered = filtered[filtered["Ann. Vol (%)"] < 15.0]
    elif vol_filter == "Moderate (15–25%)":
        filtered = filtered[(filtered["Ann. Vol (%)"] >= 15.0) & (filtered["Ann. Vol (%)"] < 25.0)]
    elif vol_filter == "Elevated (25–40%)":
        filtered = filtered[(filtered["Ann. Vol (%)"] >= 25.0) & (filtered["Ann. Vol (%)"] < 40.0)]
    elif vol_filter == "High (>40%)":
        filtered = filtered[filtered["Ann. Vol (%)"] >= 40.0]

    # Signal Distribution Cards
    m_cols = st.columns(7)
    for idx, sig_name in enumerate(SIGNAL_ORDER):
        count = int((filtered["Signal"] == sig_name).sum())
        icon = SIGNAL_ICONS.get(sig_name, "")
        short_label = f"{icon} {sig_name.replace('HOLD ', '')}"
        m_cols[idx].metric(short_label, f"{count}")

    st.markdown("---")

    # Categorized Expanders with Color-Coded Signal Badges
    for sig_name in SIGNAL_ORDER:
        bucket = (
            filtered[filtered["Signal"] == sig_name]
            .sort_values(by="Score", ascending=False)
            .reset_index(drop=True)
        )
        count = len(bucket)
        icon = SIGNAL_ICONS.get(sig_name, "")
        default_open = sig_name in ["STRONG BUY", "BUY (Accumulate)", "SELL / TRIM", "STRONG SELL"]

        with st.expander(f"{icon} {sig_name} — {count} results", expanded=default_open):
            if bucket.empty:
                st.write("No assets currently match this category and filter.")
            else:
                st.dataframe(
                    bucket.style.map(style_signal_cell, subset=["Signal"]),
                    use_container_width=True,
                    hide_index=True,
                )


# ==========================================
# TAB 3: TOP 250 STOCKS SCREENER
# ==========================================
with tab3:
    with st.spinner("Scanning Top 250 U.S. Stocks (cached for 1 hour)..."):
        stock_df = scan_universe(TOP_250_TICKERS)
    if stock_df.empty:
        st.error("Unable to fetch stock data right now. Click 'Refresh Scan' in a moment.")
    else:
        render_screener_tab(
            "Top 250 U.S. Stocks — Multi-Indicator Screener",
            "Automatically categorizes the top 250 S&P 500 companies by trend, momentum, Bollinger Bands, and relative volume.",
            stock_df,
            "top250_stocks",
        )


# ==========================================
# TAB 4: NOTABLE ETFS SCREENER
# ==========================================
with tab4:
    with st.spinner("Scanning Notable ETFs (cached for 1 hour)..."):
        etf_df = scan_universe(list(NOTABLE_ETFS.keys()), name_map=NOTABLE_ETFS)
    if etf_df.empty:
        st.error("Unable to fetch ETF data right now. Click 'Refresh Scan' in a moment.")
    else:
        render_screener_tab(
            "Notable ETFs — Multi-Indicator Screener",
            "Scans major Broad Market, Tech/Semiconductor, Sector SPDR, Dividend, International, Bond, and Commodity ETFs.",
            etf_df,
            "notable_etfs",
        )
