# src/process_optimizer.py
import torch
import torch.nn as nn
import numpy as np
import os
import time
from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3.common.evaluation import evaluate_policy
from typing import List, Dict, Any

# 로컬 모듈 임포트
from optimization_env import ProcessOptimizationEnv, MOCK_WAYPOINTS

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
    "total_timesteps": 50000 # 총 학습 스텝 수
}

def train_process_optimizer(env: ProcessOptimizationEnv):
    """
    PPO 알고리즘을 사용하여 공정 프로그램 최적화 정책을 학습합니다.
    """
    # 1. 환경 생성 (Vectorized Environment)
    vec_env = make_vec_env(lambda: env, n_envs=1)

    # 2. PPO 모델 초기화
    model = PPO("MlpPolicy", vec_env, verbose=1, **RL_CONFIG)

    # 3. 학습 시작
    print("Starting RL training for process optimization (PPO)...")
    model.learn(total_timesteps=RL_CONFIG["total_timesteps"])

    # 4. 모델 저장
    model_save_path = "models/process_optimizer_policy.zip"
    model.save(model_save_path)
    print(f"Optimized policy saved to {model_save_path}")

    return model

def evaluate_optimized_program(model: PPO, env: ProcessOptimizationEnv, n_episodes: int = 10) -> Dict[str, float]:
    """
    학습된 정책을 평가하여 최적화된 공정 시간을 측정합니다.
    """
    total_times = []
    for _ in range(n_episodes):
        obs = env.reset()
        done = False
        episode_time = 0.0
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, done, info = env.step(action)
            episode_time += info['segment_time']
        total_times.append(episode_time)

    return {"mean_time": np.mean(total_times), "std_time": np.std(total_times)}

# --- 메인 실행 함수 ---
def main():
    # 1. 최적화 환경 생성
    config_path = "config/ur5e_config.yaml"
    env = ProcessOptimizationEnv(config_path, MOCK_WAYPOINTS)

    # 2. RL 학습 실행
    optimized_model = train_process_optimizer(env)

    # 3. 최적화된 공정 프로그램 평가
    results = evaluate_optimized_program(optimized_model, env)
    print("\n--- Optimized Program Evaluation Results ---")
    print(f"Mean process time: {results['mean_time']:.3f} seconds")
    print(f"Standard deviation: {results['std_time']:.3f} seconds")

if __name__ == "__main__":
    main()