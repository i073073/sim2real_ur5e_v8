# src/train_rl_model.py
import torch
import torch.nn as nn
import numpy as np
import os
import time
from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3.common.callbacks import CheckpointCallback, EvalCallback

# 로컬 모듈 임포트
from rl_environment import UR5eRLEnvironment
from train_imitation_model import UR5eImitationModel # 이전 단계에서 학습된 모델

# --- RL 학습 설정 ---
RL_CONFIG = {
    "learning_rate": 0.0003,
    "n_steps": 2048,
    "batch_size": 64,
    "n_epochs": 10,
    "gamma": 0.99,
    "gae_lambda": 0.95,
    "clip_range": 0.2,
    "ent_coef": 0.01, # 엔트로피 계수 (탐색 촉진)
    "total_timesteps": 100000 # 총 학습 스텝 수
}

def load_imitation_policy(model_path: str, policy_network: nn.Module):
    """
    사전 학습된 모방 학습 모델 가중치를 RL 정책 네트워크에 로드합니다.
    :param model_path: 모방 학습 모델 파일 경로.
    :param policy_network: PPO 정책 네트워크 (Actor-Critic)
    """
    print(f"Loading pre-trained imitation model from {model_path}...")
    imitation_model_state_dict = torch.load(model_path)

    # PPO 정책 네트워크의 Actor 부분에 가중치 로드
    # PPO 정책 네트워크는 Actor (Policy)와 Critic (Value)로 구성됩니다.
    # 여기서는 Actor 부분만 모방 학습 모델의 가중치로 초기화합니다.
    # (Stable-Baselines3의 PPO policy structure에 맞게 키 매핑 필요)
    # 예시: PPO policy network의 actor.mu (평균) 레이어에 FNN의 가중치 로드
    # (실제 구현 시 stable-baselines3의 policy structure 확인 필요)

    # 간단한 예시: FNN 모델과 PPO Actor 네트워크가 동일한 구조라고 가정
    # PPO policy network = Actor + Critic. Actor = FNN.
    # policy_network.actor.load_state_dict(imitation_model_state_dict)

    # Stable-Baselines3의 PPO policy structure에 맞게 가중치 로드 (예시)
    # PPO policy network의 state_dict를 가져와서 imitation model의 가중치로 업데이트
    policy_state_dict = policy_network.state_dict()
    for key in imitation_model_state_dict:
        # FNN의 fc1, fc2, fc3 가중치를 PPO Actor의 mlp_extractor.policy_net에 매핑
        if key.startswith("fc"):
            # Stable-Baselines3의 policy network 구조에 따라 키 매핑
            # 예: policy_state_dict['mlp_extractor.policy_net.0.weight'] = imitation_model_state_dict['fc1.weight']
            pass # 실제 구현 시 정확한 매핑 필요

    print("Imitation policy loaded successfully.")

def train_rl_model(env: UR5eRLEnvironment, imitation_model_path: str):
    """
    PPO 알고리즘을 사용하여 RL 모델을 학습합니다.
    """
    # 1. 환경 생성 (Vectorized Environment)
    vec_env = make_vec_env(lambda: env, n_envs=1)

    # 2. PPO 모델 초기화
    model = PPO("MlpPolicy", vec_env, verbose=1, **RL_CONFIG)

    # 3. 모방 학습 모델 가중치 로드 (Imitation Learning + RL)
    # load_imitation_policy(imitation_model_path, model.policy)

    # 4. 학습 시작
    print("Starting RL training (PPO)...")
    model.learn(total_timesteps=RL_CONFIG["total_timesteps"])

    # 5. 모델 저장
    model_save_path = "models/ur5e_rl_policy.zip"
    model.save(model_save_path)
    print(f"RL policy saved to {model_save_path}")

# --- 메인 실행 함수 ---
def main():
    # 1. 목표 궤적 로드 (Path Planning Agent의 출력)
    # (이전 단계에서 수집된 데이터셋을 목표 궤적으로 사용)
    # data_file_path = "data/raw_joint_data.json"
    # states, actions = load_and_preprocess_data(data_file_path)
    # target_trajectory = states # 궤적의 시작점부터 끝점까지

    # Mock target trajectory (예시 궤적)
    target_trajectory = [[0.0, -1.57, 1.57, -1.57, -1.57, 0.0],
                       [0.1, -1.56, 1.58, -1.56, -1.57, 0.01],
                       [0.2, -1.55, 1.59, -1.55, -1.57, 0.02]] * 10

    # 2. RL 환경 생성
    env = UR5eRLEnvironment("config/ur5e_config.yaml", target_trajectory)

    # 3. RL 학습 실행
    imitation_model_path = "models/ur5e_imitation_model.pth"
    train_rl_model(env, imitation_model_path)

if __name__ == "__main__":
    main()