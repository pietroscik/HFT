# High-Frequency Trading with Reinforcement Learning

> 🔬 **Stato**: Esplorazione sperimentale — studio di ricerca su RL e regimi di mercato; nessun uso operativo di trading.

This project implements a simplified high-frequency trading (HFT) strategy based on the principles of reinforcement learning, as described in the paper "MacroHFT: Memory Augmented Context-aware Reinforcement Learning On High Frequency Trading".

The strategy uses a hierarchical approach with two levels of agents:
-   **Sub-Agents:** Transformer-based models trained to predict price movements within specific market regimes.
-   **Hyper-Agent:** A Q-learning agent that makes high-level trading decisions (buy, sell, hold) based on the predictions of the sub-agents and the current market regime.

## Folder Structure

```
HFT/
├── data/                  # Raw data from Binance
├── processed_data/        # Data with technical features
├── clustered_data/        # Data with market regime labels
├── models/                # Trained sub-agent models
├── plots/                 # Visualizations of market regimes
├── src/                   # Python scripts
│   ├── data_fetcher.py
│   ├── feature_engineering.py
│   ├── market_regime_clustering.py
│   ├── sub_agent_trainer.py
│   └── hyper_agent_hft.py
├── requirements.txt       # Project dependencies
└── README.md
```

## Market Regime Analysis

This project uses a data-driven approach to identify different market regimes. We use K-Means clustering to group historical data into distinct clusters, each representing a specific market condition (e.g., high volatility, bullish trend, bearish trend). This allows our hierarchical agent to select the most appropriate sub-agent for the current market regime.

For a detailed explanation of the clustering process and an analysis of the resulting market regimes, please see the [Market Regime Analysis](MARKET_REGIME_ANALYSIS.md) document.

## Setup

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd HFT
    ```

2.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **S
et up Binance API keys:**
    Open the `src/data_fetcher.py` file and replace the placeholder API keys with your own. For better security, it's recommended to set these as environment variables (`BINANCE_API_KEY` and `BINANCE_API_SECRET`).

## Running the Pipeline

The pipeline should be run in the following order. All commands should be run from the root directory of the project.

1.  **Fetch Data:**
    ```bash
    python -m src.data_fetcher
    ```
    This will download the latest 1-minute k-line data for BTC/USDT and ETH/USDT from Binance and save it in the `data` directory.

2.  **Feature Engineering:**
    ```bash
    python -m src.feature_engineering
    ```
    This will calculate a set of technical indicators and save the data with these features in the `processed_data` directory.

3.  **Market Regime Clustering:**
    ```bash
    python -m src.market_regime_clustering
    ```
    This will cluster the data into different market regimes and save the labeled data in the `clustered_data` directory. It will also generate plots of the clusters in the `plots` directory.

4.  **Train Sub-Agents:**
    ```bash
    python -m src.sub_agent_trainer
    ```
    This will train a Transformer model for each market regime and save the trained models in the `models` directory.

5.  **Run the Hyper-Agent:**
    ```bash
    python -m src.hyper_agent_hft
    ```
    This will run a hyperparameter grid search to find the best hyperparameters for the DQN agent, and then train a final model with the best parameters. This process can take a long time.

6.  **Visualize Results:**
    ```bash
    python -m src.visualize_results
    ```
    This will run the backtesting simulation with the final trained agent and generate plots of the portfolio value and the trading signals.

## Disclaimer

This project is for educational purposes only and is not intended as financial advice. The trading strategy is a simplified implementation and has not been tested for real-world trading. Tradin
g cryptocurrencies involves significant risk.
