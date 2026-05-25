import pandas as pd
from binance.client import Client
import os

from .config import (
    BINANCE_API_KEY,
    BINANCE_API_SECRET,
    INTERVAL,
    DATA_BARS_LIMIT
)

def fetch_data(symbol, start, end=None): # 'end' is not used by get_historical_klines with start_str
    """
    Fetches historical kline data from Binance.
    'start' can be a date string (e.g., "1 Jan, 2024") or a relative string (e.g., "1 day ago UTC").
    """
    if BINANCE_API_KEY == 'YOUR_API_KEY' or BINANCE_API_SECRET == 'YOUR_API_SECRET':
        print("Warning: Binance API keys are not fully configured. Please set them as environment variables.")

    client = Client(BINANCE_API_KEY, BINANCE_API_SECRET)
    print(f"Fetching {INTERVAL} klines for {symbol} from {start}...")

    klines = client.get_historical_klines(symbol, INTERVAL, start)

    if not klines:
        print(f"No data found for {symbol}.")
        return pd.DataFrame()

    # Convert to DataFrame
    df = pd.DataFrame(
        klines,
        columns=[
            "Open time", "Open", "High", "Low", "Close", "Volume",
            "Close time", "Quote asset volume", "Number of trades",
            "Taker buy base asset volume", "Taker buy quote asset volume", "Ignore",
        ],
    )

    # --- Data Cleaning and Formatting ---
    # Convert timestamps to datetime and set as index
    df["Open time"] = pd.to_datetime(df["Open time"], unit="ms")
    df.set_index("Open time", inplace=True)

    # Select and convert necessary columns to numeric
    numeric_cols = ["Open", "High", "Low", "Close", "Volume"]
    df = df[numeric_cols]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col])

    # Truncate for simulation
    if len(df) > DATA_BARS_LIMIT:
        print(f"Dataframe truncated to the latest {DATA_BARS_LIMIT} bars for simulation.")
        # Get the most recent data, not the oldest
        df = df.iloc[-DATA_BARS_LIMIT:]

    print(f"Successfully fetched {len(df)} data points for {symbol}.")
    return df
