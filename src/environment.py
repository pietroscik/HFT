import numpy as np
import torch

from .config import (
    INITIAL_CAPITAL,
    N_CLUSTERS,
    FEATURES_FOR_MODEL,
    SEQUENCE_LENGTH,
    STATE_SIZE,
    SUB_AGENT_CONFIDENCE_THRESHOLD,
    TRADE_PENALTY,
    RISK_DRAWDOWN_PENALTY,
    DEVICE
)

class TradingEnvironment:
    """
    The trading environment for the DQN agent.
    Includes logic for long/short positions and a more complex reward structure.
    """
    def __init__(self, df, sub_agents):
        self.df = df.reset_index()
        self.sub_agents = sub_agents
        self.device = DEVICE
        self._initial_reset()

    def _initial_reset(self):
        # These are set once
        self.start_step = SEQUENCE_LENGTH
        self.end_step = len(self.df) - 1

    def reset(self):
        self.step_idx = self.start_step
        self.capital = INITIAL_CAPITAL
        self.holdings = 0.0  # Positive for long, negative for short
        self.entry_price = 0.0
        self.portfolio_value = INITIAL_CAPITAL
        self.peak_pv = INITIAL_CAPITAL
        self.drawdown = 0.0
        self.last_log_return = 0.0
        self.last_pred_return = 0.0
        return self._get_state()

    def _get_state(self):
        row = self.df.iloc[self.step_idx]
        regime = int(row['Market_Regime'])

        # Predict future return with the correct sub-agent
        if self.sub_agents and self.sub_agents[regime] is not None:
            seq_data = self.df[FEATURES_FOR_MODEL].iloc[self.step_idx - SEQUENCE_LENGTH : self.step_idx].values
            seq_tensor = torch.tensor(seq_data, dtype=torch.float).unsqueeze(0).to(self.device)
            with torch.no_grad():
                self.last_pred_return = self.sub_agents[regime](seq_tensor).item()
        else:
            self.last_pred_return = 0.0

        # Create state vector
        regime_oh = np.zeros(N_CLUSTERS)
        regime_oh[regime] = 1.0
        
        norm_pv = self.portfolio_value / INITIAL_CAPITAL
        # Position fraction: +ve for long, -ve for short, 0 for flat
        pos_frac = (self.holdings * row['Close']) / self.portfolio_value if self.portfolio_value > 0 else 0.0
        
        portfolio_feats = [norm_pv, pos_frac, self.last_log_return, self.drawdown]
        market_feats = [row['Close'] / self.df['Close'].iloc[0], row['Volume'] / self.df['Volume'].mean(), row['realized_volatility'], row['RSI']]
        
        state = np.concatenate([regime_oh, [self.last_pred_return], portfolio_feats, market_feats])
        return state

    def step(self, action):
        current_row = self.df.iloc[self.step_idx]
        current_price = current_row['Close']
        regime = int(current_row['Market_Regime'])
        
        # Action execution
        position_closed = False
        if action == 1 and self.capital > 0:  # Buy (Long)
            if self.last_pred_return >= SUB_AGENT_CONFIDENCE_THRESHOLD:
                self.holdings = self.capital / current_price
                self.entry_price = current_price
                self.capital = 0
        elif action == 3 and self.capital > 0:  # Sell (Short)
            if self.last_pred_return <= -SUB_AGENT_CONFIDENCE_THRESHOLD:
                self.holdings = - (self.capital / current_price)
                self.entry_price = current_price
                self.capital = 0
        elif action == 2:  # Close Position
            if self.holdings > 0:  # Close long
                self.capital = self.holdings * current_price
                position_closed = True
            elif self.holdings < 0:  # Close short
                profit = (self.entry_price - current_price) * abs(self.holdings)
                self.capital = (abs(self.holdings) * self.entry_price) + profit
                position_closed = True
            self.holdings = 0
            self.entry_price = 0

        # Update portfolio value and metrics for reward calculation
        prev_pv = self.portfolio_value

        if self.holdings > 0: # Long position
            self.portfolio_value = self.holdings * current_price
        elif self.holdings < 0: # Short position
            initial_investment = abs(self.holdings) * self.entry_price
            profit_loss = (self.entry_price - current_price) * abs(self.holdings)
            self.portfolio_value = initial_investment + profit_loss
        else: # No position
            self.portfolio_value = self.capital

        self.last_log_return = np.log(self.portfolio_value / prev_pv) if prev_pv > 0 and self.portfolio_value > 0 else 0.0
        self.peak_pv = max(self.peak_pv, self.portfolio_value)
        self.drawdown = (self.peak_pv - self.portfolio_value) / self.peak_pv if self.peak_pv > 0 else 0.0

        # Calculate reward
        reward = self.last_log_return
        reward -= TRADE_PENALTY * (action in [1, 2, 3] and not position_closed) # Penalize opening/closing trades
        reward -= RISK_DRAWDOWN_PENALTY * max(0, self.drawdown - 0.02)**2 # Penalize large drawdowns
        if regime == 0 and action == 1: # Example of regime-specific penalty (assuming regime 0 is bearish)
            reward -= 0.005
        
        # Move to next step
        self.step_idx += 1
        done = self.step_idx >= self.end_step

        next_state = self._get_state() if not done else np.zeros(STATE_SIZE)
        
        return next_state, reward, done