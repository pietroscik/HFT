import numpy as np
import pandas as pd
import random
import torch

from .config import RANDOM_SEED

def set_global_seeds(seed=RANDOM_SEED):
    """Set random seeds for reproducibility across all libraries."""
    np.random.seed(seed)
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    print(f"Global random seed set to {seed}")

def calculate_metrics(pv_list):
    """
    Calculates performance metrics from a list of portfolio values.
    """
    if not pv_list or len(pv_list) < 2:
        return {'Final_PV': 0, 'Sharpe': 0, 'MaxDD': 0}

    pv_series = pd.Series(pv_list)
    returns = pv_series.pct_change().dropna()

    if returns.empty or returns.std() == 0:
        sharpe = 0
    else:
        # Annualize Sharpe Ratio (assuming minute-by-minute data)
        sharpe = returns.mean() / returns.std() * np.sqrt(252 * 60 * 24)

    cum_ret = (1 + returns).cumprod()
    peak = cum_ret.expanding().max()
    dd = (cum_ret - peak) / peak
    max_dd = dd.min()

    return {
        'Final_PV': pv_list[-1],
        'Sharpe': sharpe,
        'MaxDD': max_dd
    }

def compute_curiosity_reward(model, state_seq, actual_next_return, eta, device):
    """
    Calcola la reward intrinseca basata sull'errore di predizione del modello (sub-agent).
    """
    model.eval()
    with torch.no_grad():
        state_tensor = torch.tensor(state_seq, dtype=torch.float).unsqueeze(0).to(device)
        predicted_next_return = model(state_tensor).item()
        
        # L'errore è la differenza tra il ritorno predetto e quello effettivo
        prediction_error = np.abs(predicted_next_return - actual_next_return)
        
        # La reward intrinseca è l'errore pesato da eta
        intrinsic_reward = eta * prediction_error
        
    return intrinsic_reward