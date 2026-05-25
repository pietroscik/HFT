import os
import torch

# --- General Project Setup ---
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# --- Binance API Configuration ---
# IMPORTANT: Set these as environment variables for security
BINANCE_API_KEY = os.environ.get('BINANCE_API_KEY', 'YOUR_API_KEY')
BINANCE_API_SECRET = os.environ.get('BINANCE_API_SECRET', 'YOUR_API_SECRET')
DEVICE = torch.device('cpu')

# --- Directories ---
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
PROCESSED_DATA_DIR = os.path.join(PROJECT_ROOT, "processed_data")
CLUSTERED_DATA_DIR = os.path.join(PROJECT_ROOT, "clustered_data")
MODELS_DIR = os.path.join(PROJECT_ROOT, "models")
PLOT_DIR = os.path.join(PROJECT_ROOT, "plots")

# --- Data & API Configuration ---
TOKENS = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
# Use a start date compatible with python-binance, e.g., "1 Jan, 2024"
# Or relative, like "7 days ago UTC"
START_DATE = "7 days ago UTC"
INTERVAL = "1m"
DATA_BARS_LIMIT = 2000 # Limit the number of bars to speed up simulation

# --- Feature Engineering ---
SMA_PERIOD = 20
RSI_PERIOD = 14
LOG_RETURN_ROLLING_WINDOW = 60
VOLATILITY_5M_WINDOW = 5
VOLUME_ZSCORE_PERIOD = 20

# --- Market Regime Clustering (GMM) ---
N_CLUSTERS = 3
FEATURES_FOR_CLUSTERING = ['RSI', 'SMA_20', 'realized_volatility', 'volatility_5m', 'volume_zscore']

# --- Sub-Agent (Transformer for Regression) ---
SEQUENCE_LENGTH = 60
TARGET_HORIZON = 5  # Predict return over the next 5 minutes
FEATURES_FOR_MODEL = ['Open', 'High', 'Low', 'Close', 'Volume', 'SMA_20', 'RSI', 'log_return', 'realized_volatility']
# Model Architecture
INPUT_DIM = len(FEATURES_FOR_MODEL)
D_MODEL = 64
N_HEAD = 4
N_ENCODER_LAYERS = 2
D_FF = 128
DROPOUT = 0.1
# Training
SUB_AGENT_EPOCHS = 5
SUB_AGENT_LR = 0.001

# --- Hyper-Agent (DQN) Environment ---
INITIAL_CAPITAL = 10000.0
ACTION_SIZE = 4  # 0:Hold, 1:Buy, 2:Sell/Close, 3:Short
# State: [regime_one_hot (N_CLUSTERS), predicted_return (1), portfolio_feats (4), market_feats (4)]
STATE_SIZE = N_CLUSTERS + 1 + 4 + 4
# Penalties & Thresholds
MAX_DRAWDOWN_LIMIT = 0.3
TRADE_PENALTY = 0.0002
RISK_DRAWDOWN_PENALTY = 0.01
SUB_AGENT_CONFIDENCE_THRESHOLD = 0.001  # Minimum predicted return to open a position

# --- Hyper-Agent (DQN) Training ---
REPLAY_BUFFER_SIZE = 10000
BATCH_SIZE = 64
GAMMA = 0.99  # Discount factor
EPSILON_DECAY = 0.995
LEARNING_RATE = 0.001
TARGET_UPDATE_FREQ = 10
CURIOSITY_ETA = 0.01  # Weight for the intrinsic curiosity reward
# For final evaluation run
EPOCHS_LIST = [10, 50, 150]

# --- Reproducibility ---
RANDOM_SEED = 42
