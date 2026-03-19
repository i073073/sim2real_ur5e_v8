# src/train_imitation_model.py
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import TensorDataset, DataLoader
import numpy as np
import os
import time
from typing import List, Dict, Any

# 로컬 모듈 임포트
from data_preprocessing import load_and_preprocess_data, split_dataset

# --- 모델 아키텍처 정의 ---
class UR5eImitationModel(nn.Module):
    """
    UR5e 로봇 제어 모방을 위한 Feedforward Neural Network (FNN) 모델.
    입력: 현재 관절 위치 (6차원)
    출력: 다음 관절 위치 (6차원)
    """
    def __init__(self, input_size: int = 6, hidden_size: int = 128, output_size: int = 6):
        super(UR5eImitationModel, self).__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.relu1 = nn.ReLU()
        self.fc2 = nn.Linear(hidden_size, hidden_size)
        self.relu2 = nn.ReLU()
        self.fc3 = nn.Linear(hidden_size, output_size)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.relu1(self.fc1(x))
        x = self.relu2(self.fc2(x))
        x = self.fc3(x)
        return x

# --- 학습 함수 ---
def train_model(model: nn.Module, train_loader: DataLoader, test_loader: DataLoader, epochs: int = 100, learning_rate: float = 0.001):
    """
    모방 학습 모델을 학습하고 검증합니다.
    """
    criterion = nn.MSELoss() # 손실 함수: 평균 제곱 오차 (Mean Squared Error)
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    for epoch in range(epochs):
        model.train()
        total_loss = 0.0
        for states, actions in train_loader:
            optimizer.zero_grad()
            outputs = model(states)
            loss = criterion(outputs, actions)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        # 검증 단계
        model.eval()
        with torch.no_grad():
            test_loss = 0.0
            for states, actions in test_loader:
                outputs = model(states)
                loss = criterion(outputs, actions)
                test_loss += loss.item()

        avg_train_loss = total_loss / len(train_loader)
        avg_test_loss = test_loss / len(test_loader)

        if (epoch + 1) % 10 == 0:
            print(f"Epoch [{epoch+1}/{epochs}], Train Loss: {avg_train_loss:.6f}, Test Loss: {avg_test_loss:.6f}")

    print("Training finished.")

# --- 메인 실행 함수 ---
def main():
    # 1. 데이터 로드 및 전처리
    data_file_path = "data/raw_joint_data.json"
    try:
        states, actions = load_and_preprocess_data(data_file_path)
    except ValueError as e:
        print(f"Error loading data: {e}")
        return

    train_states, test_states, train_actions, test_actions = split_dataset(states, actions)

    # 2. PyTorch DataLoader 생성
    train_dataset = TensorDataset(torch.tensor(train_states, dtype=torch.float32),
                                  torch.tensor(train_actions, dtype=torch.float32))
    test_dataset = TensorDataset(torch.tensor(test_states, dtype=torch.float32),
                                 torch.tensor(test_actions, dtype=torch.float32))

    train_loader = DataLoader(train_dataset, batch_size=64, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=64, shuffle=False)

    # 3. 모델 초기화 및 학습
    model = UR5eImitationModel()
    train_model(model, train_loader, test_loader, epochs=100)

    # 4. 모델 저장
    model_save_path = "models/ur5e_imitation_model.pth"
    os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
    torch.save(model.state_dict(), model_save_path)
    print(f"Trained model saved to {model_save_path}")

if __name__ == "__main__":
    main()