import torch
import torch.nn as nn
import numpy as np
import random
from collections import deque

from .config import (
    # Transformer Sub-Agent
    INPUT_DIM, D_MODEL, N_HEAD, N_ENCODER_LAYERS, D_FF, DROPOUT,
    # DQN Hyper-Agent
    STATE_SIZE, ACTION_SIZE, REPLAY_BUFFER_SIZE, BATCH_SIZE, GAMMA,
    EPSILON_DECAY, LEARNING_RATE
)

# --- Sub-Agent Model ---
class TransformerModel(nn.Module):
    """
    Transformer model for sub-agents to predict future returns (regression).
    """
    def __init__(self):
        super().__init__()
        self.input_proj = nn.Linear(INPUT_DIM, D_MODEL)
        self.encoder_layer = nn.TransformerEncoderLayer(D_MODEL, N_HEAD, D_FF, DROPOUT, batch_first=True)
        self.transformer_encoder = nn.TransformerEncoder(self.encoder_layer, N_ENCODER_LAYERS)
        self.output_proj = nn.Linear(D_MODEL, 1)  # Regression output

    def forward(self, src):
        # src shape: (batch_size, seq_length, input_dim)
        src = self.input_proj(src)
        output = self.transformer_encoder(src)
        # Average pooling over the sequence dimension
        output = output.mean(dim=1)
        return self.output_proj(output)


# --- Hyper-Agent DQN Components ---
class QNetwork(nn.Module):
    """
    Q-Network for the DQN Hyper-Agent.
    """
    def __init__(self):
        super().__init__()
        self.fc = nn.Sequential(
            nn.Linear(STATE_SIZE, 128),
            nn.ReLU(),
            nn.Linear(128, 128),
            nn.ReLU(),
            nn.Linear(128, ACTION_SIZE)
        )

    def forward(self, x):
        return self.fc(x)

class DQNAgent:
    """
    DQN Hyper-Agent to make high-level trading decisions.
    """
    def __init__(self, lr=LEARNING_RATE, gamma=GAMMA, epsilon_decay=EPSILON_DECAY):
        self.q_net = QNetwork()
        self.target_net = QNetwork()
        self.target_net.load_state_dict(self.q_net.state_dict())
        self.opt = torch.optim.Adam(self.q_net.parameters(), lr=lr)
        self.gamma = gamma
        self.epsilon = 1.0
        self.epsilon_decay = epsilon_decay
        self.buffer = deque(maxlen=REPLAY_BUFFER_SIZE)
        self.criterion = nn.SmoothL1Loss() # Huber loss, good for Q-learning

    def choose_action(self, state):
        if np.random.rand() < self.epsilon:
            return random.randint(0, ACTION_SIZE - 1)
        with torch.no_grad():
            state_t = torch.tensor(state, dtype=torch.float).unsqueeze(0)
            q_values = self.q_net(state_t)
        return q_values.argmax().item()

    def learn(self, batch_size=BATCH_SIZE):
        if len(self.buffer) < batch_size:
            return

        batch = random.sample(self.buffer, batch_size)
        states, actions, rewards, next_states, dones = zip(*batch)

        states = torch.tensor(np.array(states), dtype=torch.float)
        next_states = torch.tensor(np.array(next_states), dtype=torch.float)
        actions = torch.tensor(actions).unsqueeze(1)
        rewards = torch.tensor(rewards, dtype=torch.float).unsqueeze(1)
        dones = torch.tensor(dones, dtype=torch.float).unsqueeze(1)

        # Get Q-values for current states
        q_vals = self.q_net(states).gather(1, actions)

        # Double DQN:
        # 1. Use the online network to select the best action for the next state.
        next_actions = self.q_net(next_states).argmax(1, keepdim=True)
        # 2. Use the target network to evaluate the Q-value of that action.
        next_q = self.target_net(next_states).gather(1, next_actions)

        # Compute the target Q-value
        targets = rewards + self.gamma * next_q * (1 - dones)

        # Compute loss
        loss = self.criterion(q_vals, targets.detach())

        # Optimize the model
        self.opt.zero_grad()
        loss.backward()
        self.opt.step()

    def decay_epsilon(self):
        self.epsilon = max(0.01, self.epsilon * self.epsilon_decay)

    def update_target(self):
        self.target_net.load_state_dict(self.q_net.state_dict())