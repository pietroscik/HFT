import pandas as pd
import numpy as np

from .config import (
    RSI_PERIOD,
    SMA_PERIOD,
    LOG_RETURN_ROLLING_WINDOW,
    VOLATILITY_5M_WINDOW,
    VOLUME_ZSCORE_PERIOD
)

def add_features(df):
    """
    Adds technical indicators and features to the DataFrame based on the provided script.
    """
    print("Adding features...")

    # SMA_20
    df['SMA_20'] = df['Close'].rolling(SMA_PERIOD).mean()

    # RSI
    gain = df['Close'].diff().clip(lower=0).rolling(RSI_PERIOD).mean()
    loss = -df['Close'].diff().clip(upper=0).rolling(RSI_PERIOD).mean() + 1e-8
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))

    # Log returns
    df['log_return'] = np.log(df['Close']).diff()

    # Realized Volatility (rolling std of log returns)
    df['realized_volatility'] = df['log_return'].rolling(LOG_RETURN_ROLLING_WINDOW).std()

    # Short-term volatility
    df['volatility_5m'] = df['log_return'].rolling(VOLATILITY_5M_WINDOW).std()

    # Volume Z-Score
    vol_mean = df['Volume'].rolling(VOLUME_ZSCORE_PERIOD).mean()
    vol_std = df['Volume'].rolling(VOLUME_ZSCORE_PERIOD).std()
    df['volume_zscore'] = (df['Volume'] - vol_mean) / vol_std

    # Drop rows with NaN values created by the indicators
    df.dropna(inplace=True)
    print(f"Features added. Data shape after NaN drop: {df.shape}")

    return df