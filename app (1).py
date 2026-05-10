import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="Stock Market Pro", page_icon="📈", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #0d122b; color: #e0e0e0; }
    h1, h2, h3 { color: #ffffff !important; }
    div[data-testid="stMetricValue"] {
        background-color: #1a1f3c; padding: 20px; border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.3); color: #ffffff !important;
        border-left: 5px solid #1abc9c;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("📊 Stock Market Analysis System")
st.write("---")

st.sidebar.header("Control Panel")
ticker_symbol = st.sidebar.text_input("Enter Ticker Symbol (e.g. AAPL, TSLA)", "AAPL").upper()
period = st.sidebar.selectbox("Select Time Period", ["1mo", "3mo", "6mo", "1y", "5y", "max"], index=1)

if ticker_symbol:
    try:
        stock_data = yf.Ticker(ticker_symbol)
        df = stock_data.history(period=period)
        info = stock_data.info
        
        if df.empty:
            st.sidebar.error("Could not find data for this symbol.")
        else:
           
            df['MA20'] = df['Close'].rolling(window=20).mean()
            df['MA50'] = df['Close'].rolling(window=50).mean()
            
            df['Daily Change %'] = df['Close'].pct_change() * 100
            
            df_cleaned = df.dropna()
            
            latest_price = df['Close'].iloc[-1]
            change = df['Daily Change %'].iloc[-1]
            high_price = df['High'].max()
            low_price = df['Low'].min()

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Current Price", f"${latest_price:.2f}", f"{change:.2f}%")
            col2.metric("Period High", f"${high_price:.2f}")
            col3.metric("Period Low", f"${low_price:.2f}")
            col4.metric("Volume", f"{int(df['Volume'].iloc[-1]):,}")

            st.write("---")

            
            st.subheader(f"📈 {ticker_symbol} Interactive Technical Chart")
            
            fig = go.Figure()

            fig.add_trace(go.Scatter(x=df.index, y=df['Close'], name='Close Price', 
                                     line=dict(color='#1abc9c', width=2)))
            
            fig.add_trace(go.Scatter(x=df.index, y=df['MA20'], name='MA 20 (Short Term)', 
                                     line=dict(color='#f39c12', width=1.5, dash='dash')))
            fig.add_trace(go.Scatter(x=df.index, y=df['MA50'], name='MA 50 (Long Term)', 
                                     line=dict(color='#e74c3c', width=1.5, dash='dot')))

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                hovermode="x unified",
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor='#2a3055'),
                height=500,
                margin=dict(l=10, r=10, t=30, b=10)
            )

            st.plotly_chart(fig, use_container_width=True)

            st.subheader("📊 Trading Volume")
            st.bar_chart(df['Volume'])

            with st.expander("Show Processed Raw Data"):
                st.dataframe(df[['Open', 'High', 'Low', 'Close', 'MA20', 'Daily Change %']].tail(10), use_container_width=True)

            csv = df.to_csv().encode('utf-8')
            st.sidebar.download_button(
                label="📥 Download Dataset (CSV)",
                data=csv,
                file_name=f'{ticker_symbol}_data.csv',
                mime='text/csv',
            )

    except Exception as e:
        st.error(f"Error fetching data: {e}")
else:
    st.info("Please enter a stock ticker symbol to begin analysis.")