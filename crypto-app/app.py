import streamlit as st
import pandas as pd
import plotly.graph_objs as go
import requests
import random
import time

st.set_page_config(layout="wide", page_title="Crypto Dashboard", initial_sidebar_state="collapsed")

# Hide menu/footer/header
st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

st.markdown("<h1 style='text-align: center;'>Crypto Dashboard</h1>", unsafe_allow_html=True)

# -----------------------------
# Theme Switcher
# -----------------------------
themes = {
    "Classic (White/Black)": {"bg": "white", "text": "black", "increasing": "green", "decreasing": "red"},
    "Red/Purple": {"bg": "#2e003e", "text": "white", "increasing": "#ff4d4d", "decreasing": "#800080"},
    "Green/Black": {"bg": "#000000", "text": "lime", "increasing": "green", "decreasing": "red"},
    "Blue/Purple": {"bg": "#1f003f", "text": "white", "increasing": "#33ccff", "decreasing": "#cc33ff"},
    "Red/Brown": {"bg": "#3e0f00", "text": "white", "increasing": "#ff6666", "decreasing": "#662200"},
}

selected_theme = st.selectbox("Select Theme", list(themes.keys()))
theme = themes[selected_theme]

st.markdown(f"""
<style>
body {{ background-color: {theme['bg']}; color: {theme['text']}; }}
h1, h2, h3, p {{ color: {theme['text']}; }}
.stButton>button {{ border-radius: 8px; padding: 8px 15px; font-weight: bold; }}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# Discord Button
# -----------------------------
st.markdown("""
<div style="text-align: right; margin-bottom: 10px;">
    <a href='https://discord.gg/zHWbKEa8' target='_blank'>
        <button>Discord</button>
    </a>
</div>
""", unsafe_allow_html=True)

# -----------------------------
# Coin Selector
# -----------------------------
coin = st.selectbox("Select Coin", ["bitcoin", "litecoin"], index=0)

# -----------------------------
# Prediction Buttons
# -----------------------------
st.markdown("<h3 style='text-align: center;'>Predict Price Movement</h3>", unsafe_allow_html=True)
col1, col2, col3 = st.columns(3)

def simulate_prediction():
    return random.choice(["High 📈", "Low 📉"])

with col1:
    if st.button("15s Prediction"):
        st.success(f"15s Prediction: {simulate_prediction()}")
with col2:
    if st.button("30s Prediction"):
        st.success(f"30s Prediction: {simulate_prediction()}")
with col3:
    if st.button("1m Prediction"):
        st.success(f"1m Prediction: {simulate_prediction()}")

# -----------------------------
# Fetch Data (FIXED)
# -----------------------------
@st.cache_data(ttl=5)
def get_crypto_data(coin):
    url = f"https://api.coingecko.com/api/v3/coins/{coin}/market_chart?vs_currency=usd&days=1"
    
    try:
        res = requests.get(url)
        data = res.json()

        if "prices" not in data:
            st.warning("⚠️ API limit hit or data unavailable. Retrying...")
            return pd.DataFrame(columns=["timestamp", "open", "high", "low", "close"])

        df = pd.DataFrame(data["prices"], columns=["timestamp", "price"])
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")

        df["open"] = df["price"].shift(1)
        df["high"] = df["price"].rolling(2).max()
        df["low"] = df["price"].rolling(2).min()
        df["close"] = df["price"]

        df = df.dropna()
        return df

    except Exception as e:
        st.error("API Error: " + str(e))
        return pd.DataFrame(columns=["timestamp", "open", "high", "low", "close"])

# -----------------------------
# Live Chart
# -----------------------------
chart_placeholder = st.empty()
price_placeholder = st.empty()

tool = st.radio("Select Chart Tool", ["Cursor", "Pen", "Eraser", "Circle"], horizontal=True)
dragmode_map = {"Cursor": "pan", "Pen": "drawline", "Eraser": "select", "Circle": "drawcircle"}
dragmode = dragmode_map[tool]

while True:
    prices = get_crypto_data(coin)

    # ✅ Prevent crash if API fails
    if prices.empty:
        time.sleep(2)
        continue
    
    # Current price
    current_price = prices["close"].iloc[-1]
    previous_price = prices["close"].iloc[-2]
    price_color = theme["decreasing"] if current_price < previous_price else theme["increasing"]

    price_placeholder.markdown(
        f"<h2 style='color:{price_color}; text-align: center;'>Current {coin.upper()} Price: ${current_price:,.2f}</h2>",
        unsafe_allow_html=True
    )
    
    # Chart
    fig = go.Figure(data=[go.Candlestick(
        x=prices["timestamp"],
        open=prices["open"],
        high=prices["high"],
        low=prices["low"],
        close=prices["close"],
        increasing_line_color=theme["increasing"],
        decreasing_line_color=theme["decreasing"],
        name=coin.upper()
    )])
    
    fig.update_layout(
        xaxis_title="Time",
        yaxis_title="Price (USD)",
        template=None,
        height=600,
        margin=dict(l=20, r=20, t=20, b=20),
        dragmode=dragmode,
        autosize=True,
        newshape_line_color="blue",
        newshape_fillcolor="rgba(0,0,0,0.0)"
    )
    
    # ✅ FIX duplicate element error
    chart_placeholder.plotly_chart(fig, use_container_width=True, key=str(time.time()))
    
    # ✅ Safe refresh (prevents API ban)
    time.sleep(2)