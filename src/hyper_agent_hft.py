import pandas as pd
import numpy as np

from .config import (
    TOKENS, START_DATE, EPOCHS_LIST, DEVICE, TARGET_UPDATE_FREQ
)
from .data_fetcher import fetch_data
from .feature_engineering import add_features
from .market_regime_clustering import cluster_data
from .sub_agent_trainer import train_sub_agents
from .environment import TradingEnvironment
from .agents import DQNAgent
from .utils import calculate_metrics, set_global_seeds, compute_curiosity_reward
from .config import (
    TOKENS, START_DATE, EPOCHS_LIST, DEVICE, TARGET_UPDATE_FREQ,
    CURIOSITY_ETA, SEQUENCE_LENGTH, TARGET_HORIZON, FEATURES_FOR_MODEL
)

def train_episode(agent, env):
    """
    Runs a single training episode for the DQN agent, incorporating curiosity.
    """
    state = env.reset()
    done = False
    while not done:
        action = agent.choose_action(state)
        
        # Keep track of the state before the step
        step_before_action = env.step_idx
        
        next_state, extrinsic_reward, done = env.step(action)
        
        # --- Curiosity Reward Calculation ---
        intrinsic_reward = 0
        # We need to look at the state *before* the step was taken
        current_step_in_df = step_before_action
        
        # Ensure we don't go out of bounds for the target
        if current_step_in_df + TARGET_HORIZON < len(env.df):
            regime = int(env.df.iloc[current_step_in_df]['Market_Regime'])
            sub_agent = env.sub_agents[regime]
            
            if sub_agent is not None:
                # 1. Get the input sequence for the sub-agent prediction
                state_seq = env.df[FEATURES_FOR_MODEL].iloc[current_step_in_df - SEQUENCE_LENGTH : current_step_in_df].values
                
                # 2. Calculate the actual return (the target for the sub-agent)
                current_price = env.df.iloc[current_step_in_df]['Close']
                future_price = env.df.iloc[current_step_in_df + TARGET_HORIZON]['Close']
                actual_next_return = (future_price / current_price) - 1
                
                # 3. Compute curiosity
                intrinsic_reward = compute_curiosity_reward(sub_agent, state_seq, actual_next_return, CURIOSITY_ETA, env.device)

        total_reward = extrinsic_reward + intrinsic_reward
        # --- End Curiosity Reward ---

        agent.buffer.append((state, action, total_reward, next_state, done))
        agent.learn()
        state = next_state
    
    return env.portfolio_value

def run_backtest(agent, env):
    """
    Runs a backtest with the trained agent (no exploration).
    """
    agent.epsilon = 0.0  # Set to greedy mode
    state = env.reset()
    pv_list = [env.portfolio_value]
    done = False
    while not done:
        action = agent.choose_action(state)
        next_state, _, done = env.step(action)
        pv_list.append(env.portfolio_value)
        state = next_state
    return pv_list

def main():
    """
    Main execution script to run the HFT simulation.
    """
    set_global_seeds()
    results = {}

    for token in TOKENS:
        print(f"\n{'='*20} Processing Token: {token} {'='*20}")
        try:
            # 1. Data Pipeline
            df_raw = fetch_data(token, START_DATE)
            if df_raw.empty:
                continue
            df_featured = add_features(df_raw)
            df_clustered = cluster_data(df_featured)

            # 2. Train Sub-Agents
            sub_agents = train_sub_agents(df_clustered, token)
            
            results[token] = {}

            # 3. Train and Evaluate Hyper-Agent for different epoch settings
            for epochs in EPOCHS_LIST:
                print(f"\n--- Training Hyper-Agent for {epochs} epochs ---")
                
                # Initialize environment and agent for this run
                env = TradingEnvironment(df_clustered, sub_agents)
                agent = DQNAgent()

                # Training loop
                for ep in range(epochs):
                    final_pv = train_episode(agent, env)
                    agent.decay_epsilon()
                    if ep % TARGET_UPDATE_FREQ == 0:
                        agent.update_target()
                    
                    if (ep + 1) % 10 == 0:
                        print(f"  Epoch {ep+1}/{epochs} | Final PV: {final_pv:.2f} | Epsilon: {agent.epsilon:.4f}")
                
                print("\n--- Backtesting with trained agent ---")
                portfolio_values = run_backtest(agent, env)
                
                # 4. Calculate and store metrics
                metrics = calculate_metrics(portfolio_values)
                results[token][epochs] = metrics
                print(f"Results for {token} @ {epochs} epochs: {metrics}")

        except Exception as e:
            print(f"An error occurred while processing {token}: {e}")
            import traceback
            traceback.print_exc()

    # 5. Final Results
    print("\n\n{'='*25} FINAL SIMULATION RESULTS {'='*25}")
    # Convert results to a more readable format, e.g., a DataFrame
    final_results_df = pd.DataFrame.from_dict({
        (token, epochs): data for token, epochs_data in results.items() for epochs, data in epochs_data.items()
    }, orient='index')
    print(final_results_df)


if __name__ == "__main__":
    main()