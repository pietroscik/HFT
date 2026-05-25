import pandas as pd
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from .config import (
    N_CLUSTERS,
    SEQUENCE_LENGTH,
    TARGET_HORIZON,
    FEATURES_FOR_MODEL,
    SUB_AGENT_EPOCHS,
    SUB_AGENT_LR,
    DEVICE
)
from .agents import TransformerModel

def create_sequences(data):
    """
    Creates sequences and regression targets for the Transformer model.
    """
    X, y = [], []
    for i in range(len(data) - SEQUENCE_LENGTH - TARGET_HORIZON):
        # Input sequence
        X.append(data.iloc[i:i+SEQUENCE_LENGTH].values)

        # Target: Percentage return over the horizon
        current_price = data.iloc[i+SEQUENCE_LENGTH]['Close']
        future_price = data.iloc[i+SEQUENCE_LENGTH+TARGET_HORIZON]['Close']
        ret = (future_price / current_price) - 1
        y.append(ret)

    return np.array(X), np.array(y)

def train_sub_agents(df, symbol):
    """
    Trains a separate Transformer-based regression model for each market regime.
    """
    print(f"\n--- Training Sub-Agents for {symbol} ---")
    sub_agents = []

    for regime in range(N_CLUSTERS):
        print(f"Training for Regime {regime}...")
        regime_data = df[df['Market_Regime'] == regime][FEATURES_FOR_MODEL]

        if len(regime_data) < SEQUENCE_LENGTH + TARGET_HORIZON + 1:
            print(f"Warning: Not enough data for Regime {regime} (found {len(regime_data)} rows). Skipping training.")
            # Add a placeholder or a dummy model if needed
            sub_agents.append(None)
            continue

        X, y = create_sequences(regime_data)

        # Create DataLoader
        dataset = TensorDataset(torch.tensor(X, dtype=torch.float), torch.tensor(y, dtype=torch.float).unsqueeze(1))
        loader = DataLoader(dataset, batch_size=32, shuffle=True)

        # Initialize model, loss, and optimizer
        model = TransformerModel().to(DEVICE)
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(model.parameters(), lr=SUB_AGENT_LR)

        # Training loop
        model.train()
        for epoch in range(SUB_AGENT_EPOCHS):
            epoch_loss = 0
            for xb, yb in loader:
                xb, yb = xb.to(DEVICE), yb.to(DEVICE)
                optimizer.zero_grad()
                out = model(xb)
                loss = criterion(out, yb)
                loss.backward()
                optimizer.step()
                epoch_loss += loss.item()
            if (epoch + 1) % 5 == 0:
                print(f"  Regime {regime}, Epoch {epoch+1}/{SUB_AGENT_EPOCHS}, Loss: {epoch_loss/len(loader):.6f}")

        model.eval()
        sub_agents.append(model)
        print(f"Sub-agent for Regime {regime} trained.")

    return sub_agents