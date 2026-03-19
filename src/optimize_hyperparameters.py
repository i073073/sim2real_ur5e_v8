# src/optimize_hyperparameters.py
import optuna
import mlflow
import time
from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3.common.evaluation import evaluate_policy

# 로컬 모듈 임포트
from rl_environment import UR5eRLEnvironment

# --- 베이지안 최적화 설정 ---
BO_CONFIG = {
    "n_trials": 50, # 총 시도 횟수
    "n_timesteps_per_trial": 10000 # 각 시도별 학습 스텝 수
}

def objective(trial: optuna.Trial) -> float:
    """
    Optuna objective function: PPO 하이퍼파라미터를 튜닝하고 평균 보상을 반환합니다.
    """
    # 1. 하이퍼파라미터 탐색 공간 정의
    learning_rate = trial.suggest_loguniform("learning_rate", 1e-5, 1e-3)
    gamma = trial.suggest_uniform("gamma", 0.9, 0.999)
    clip_range = trial.suggest_uniform("clip_range", 0.1, 0.4)
    gae_lambda = trial.suggest_uniform("gae_lambda", 0.8, 0.99)
    ent_coef = trial.suggest_loguniform("ent_coef", 1e-6, 1e-2)

    # 2. RL 환경 생성 (Mock target trajectory)
    target_trajectory = [[0.0, -1.57, 1.57, -1.57, -1.57, 0.0],
                       [0.1, -1.56, 1.58, -1.56, -1.57, 0.01],
                       [0.2, -1.55, 1.59, -1.55, -1.57, 0.02]] * 10
    env = UR5eRLEnvironment("config/ur5e_config.yaml", target_trajectory)
    vec_env = make_vec_env(lambda: env, n_envs=1)

    # 3. PPO 모델 초기화 및 학습
    model = PPO("MlpPolicy", vec_env, verbose=0,
                learning_rate=learning_rate,
                gamma=gamma,
                clip_range=clip_range,
                gae_lambda=gae_lambda,
                ent_coef=ent_coef)

    model.learn(total_timesteps=BO_CONFIG["n_timesteps_per_trial"])

    # 4. 정책 평가 (평균 보상 계산)
    mean_reward, _ = evaluate_policy(model, vec_env, n_eval_episodes=10)

    # 5. MLflow 로깅 (Optuna와 MLflow 연동)
    with mlflow.start_run(run_name=f"trial_{trial.number}"):
        mlflow.log_params(trial.params)
        mlflow.log_metric("mean_reward", mean_reward)

    return mean_reward

def run_bayesian_optimization():
    """베이지안 최적화 실행 및 최적 하이퍼파라미터 탐색."""
    study = optuna.create_study(direction="maximize")
    study.optimize(objective, n_trials=BO_CONFIG["n_trials"])

    print("\n--- Bayesian Optimization Results ---")
    print(f"Best trial: {study.best_trial.number}")
    print(f"Best mean reward: {study.best_value:.3f}")
    print("Best hyperparameters:")
    for key, value in study.best_params.items():
        print(f"  {key}: {value}")

# --- 메인 실행 함수 ---
if __name__ == "__main__":
    # MLflow tracking setup
    mlflow.set_experiment("UR5e_RL_Hyperparameter_Tuning")
    run_bayesian_optimization()