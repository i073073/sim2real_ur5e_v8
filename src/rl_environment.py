# src/rl_environment.py (수정 제안)
import numpy as np
import gym
from gym import spaces
from typing import List, Dict, Any

# GenesisSimulator 모듈 임포트
from genesis_simulator import GenesisSimulator

class UR5eRLEnvironment(gym.Env):
    # ... (기존 __init__ 및 observation/action space 정의) ...

    def reset(self) -> np.ndarray:
        """환경을 초기화하고 초기 상태를 반환합니다."""
        self.current_step = 0
        self.simulator._load_robot_model() # 시뮬레이터 초기화

        # --- Domain Randomization 적용 ---
        # 1. 물리 파라미터 무작위화 (예: 마찰 계수)
        # config/ur5e_config.yaml의 파라미터를 동적으로 변경
        friction_range = [0.5, 1.5] # 마찰 계수 범위
        random_friction = np.random.uniform(friction_range[0], friction_range[1])
        # self.simulator.set_friction(random_friction) # GenesisSimulator에 set_friction 함수 추가 필요

        # 2. 센서 노이즈 무작위화 (예: 관절 위치 센서 노이즈)
        noise_level = np.random.uniform(0.0, 0.01) # 0~1% 노이즈
        self.sensor_noise = noise_level

        return self._get_observation()

    def _get_observation(self) -> np.ndarray:
        """현재 로봇 상태를 관측합니다."""
        # ... (기존 관측 로직) ...
        # 관측값에 노이즈 추가
        observation = np.array(joint_positions + joint_velocities, dtype=np.float32)
        observation += np.random.normal(0, self.sensor_noise, size=observation.shape)
        return observation