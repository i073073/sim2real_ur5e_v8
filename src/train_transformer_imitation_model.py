# src/train_transformer_imitation_model.py
import torch
import torch.nn as nn
import numpy as np
from typing import List, Dict, Any

# --- Transformer 모델 아키텍처 정의 ---
class TransformerPolicy(nn.Module):
    """
    Transformer 기반 모방 학습 정책 모델.
    입력: 과거 N개 시점의 관절 위치 시퀀스.
    출력: 다음 시점의 관절 위치.
    """
    def __init__(self, input_size: int = 6, hidden_size: int = 128, num_layers: int = 2, num_heads: int = 4, sequence_length: int = 10):
        super().__init__()
        self.embedding = nn.Linear(input_size, hidden_size)
        self.transformer_encoder = nn.TransformerEncoder(
            nn.TransformerEncoderLayer(d_model=hidden_size, nhead=num_heads),
            num_layers=num_layers
        )
        self.output_layer = nn.Linear(hidden_size, input_size)
        self.sequence_length = sequence_length

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x shape: (batch_size, sequence_length, input_size)
        # 1. 임베딩
        x = self.embedding(x)

        # 2. Transformer 인코더 통과
        # TransformerEncoder input shape: (sequence_length, batch_size, hidden_size)
        x = x.permute(1, 0, 2)
        x = self.transformer_encoder(x)
        x = x.permute(1, 0, 2)

        # 3. 마지막 시점의 출력을 사용하여 다음 동작 예측
        # output shape: (batch_size, input_size)
        return self.output_layer(x[:, -1, :])

# --- 데이터 전처리 수정 (시퀀스 데이터 생성) ---
# `src/data_preprocessing.py`를 수정하여 시퀀스 데이터셋을 생성합니다.
def create_sequence_dataset(joint_positions: List[List[float]], sequence_length: int) -> Tuple[np.ndarray, np.ndarray]:
    """과거 N개 시점의 데이터를 입력으로 사용하여 다음 시점의 데이터를 예측하는 시퀀스 데이터셋 생성."""
    states = []
    actions = []
    for i in range(len(joint_positions) - sequence_length):
        states.append(joint_positions[i:i + sequence_length])
        actions.append(joint_positions[i + sequence_length])
    return np.array(states), np.array(actions)