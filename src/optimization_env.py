# src/optimization_env.py
import numpy as np
import gym
from gym import spaces
from typing import List, Dict, Any, Tuple

# GenesisSimulator 모듈 임포트 (이전 단계에서 구현된 시뮬레이터)
from genesis_simulator import GenesisSimulator

class ProcessOptimizationEnv(gym.Env):
    """
    UR5e 로봇 공정 프로그램 최적화를 위한 OpenAI Gym 환경.
    RL 에이전트는 각 웨이포인트 간 이동 속도/가속도를 최적화합니다.
    """
    def __init__(self, config_path: str, waypoints: List[Dict[str, Any]]):
        super(ProcessOptimizationEnv, self).__init__()
        self.simulator = GenesisSimulator(config_path)
        self.waypoints = waypoints
        self.num_segments = len(waypoints) - 1
        self.current_segment_index = 0
        self.total_time = 0.0

        # 상태 공간 정의: [current_joint_positions (6), current_segment_index (1)]
        # 현재 관절 위치와 현재 이동 중인 세그먼트 인덱스를 상태로 사용합니다.
        self.observation_space = spaces.Box(low=-np.inf, high=np.inf, shape=(7,), dtype=np.float32)

        # 행동 공간 정의: [speed_factor, acceleration_factor]
        # 에이전트는 각 세그먼트의 속도 및 가속도 파라미터를 0.1 ~ 1.0 사이의 값으로 선택합니다.
        self.action_space = spaces.Box(low=0.1, high=1.0, shape=(2,), dtype=np.float32)

        # 제약 조건 설정 (예시)
        self.max_speed = 1.05 # rad/s (UR5e 기본값)
        self.max_acceleration = 1.4 # rad/s^2 (UR5e 기본값)

    def reset(self) -> np.ndarray:
        """환경을 초기화하고 초기 상태를 반환합니다."""
        self.current_segment_index = 0
        self.total_time = 0.0
        self.simulator._load_robot_model() # 시뮬레이터 초기화
        return self._get_observation()

    def step(self, action: np.ndarray) -> Tuple[np.ndarray, float, bool, Dict]:
        """
        로봇에게 행동을 적용하고 다음 상태, 보상, 종료 여부를 반환합니다.

        :param action: [speed_factor, acceleration_factor] (0.1 ~ 1.0)
        :return: (observation, reward, done, info)
        """
        # 1. 행동 파싱 및 제약 조건 적용
        speed_factor = action[0]
        acceleration_factor = action[1]
        target_speed = self.max_speed * speed_factor
        target_acceleration = self.max_acceleration * acceleration_factor

        # 2. 현재 세그먼트의 시작점과 끝점 정의
        start_point = self.waypoints[self.current_segment_index]['joint_positions']
        end_point = self.waypoints[self.current_segment_index + 1]['joint_positions']

        # 3. 시뮬레이션 실행 및 시간 측정
        # (실제로는 MoveIt! 2와 같은 경로 계획 라이브러리를 사용하여 궤적을 생성하고 시뮬레이션해야 합니다.)
        # 여기서는 단순화된 시간 계산 모델을 사용합니다.
        # movement_time = calculate_movement_time(start_point, end_point, target_speed, target_acceleration)
        # 충돌 감지 로직 (시뮬레이터에서 구현)
        # collision_detected = self.simulator.check_collision_during_movement(start_point, end_point)

        # --- Simplified Simulation Logic (Mock) ---
        # 관절 거리 계산 (L2 norm)
        joint_distance = np.linalg.norm(np.array(end_point) - np.array(start_point))
        # 이동 시간 계산 (단순화: 거리 / 속도)
        movement_time = joint_distance / target_speed
        # 충돌 여부 (임의로 설정)
        collision_detected = False
        if self.current_segment_index == 2 and speed_factor > 0.8: # 예시: 세그먼트 2에서 고속 이동 시 충돌 발생
            collision_detected = True

        # 4. 보상 계산
        reward = self._calculate_reward(movement_time, collision_detected)

        # 5. 다음 상태로 전이
        self.total_time += movement_time
        self.current_segment_index += 1
        done = self.current_segment_index >= self.num_segments

        # 6. 다음 상태 관측
        observation = self._get_observation()
        info = {"segment_time": movement_time, "collision": collision_detected}

        return observation, reward, done, info

    def _get_observation(self) -> np.ndarray:
        """현재 로봇 상태 및 세그먼트 인덱스를 관측합니다."""
        # 현재 관절 위치 (시뮬레이터에서 가져옴)
        joint_states = p.getJointStates(self.simulator.robot_id, self.simulator.joint_indices)
        current_joint_positions = [state[0] for state in joint_states]
        return np.array(current_joint_positions + [self.current_segment_index], dtype=np.float32)

    def _calculate_reward(self, movement_time: float, collision_detected: bool) -> float:
        """
        보상 함수 정의: 공정 시간 최소화 + 제약 조건 준수.
        """
        # 1. 시간 최소화 보상 (음의 보상)
        reward_time = -movement_time * 1.0

        # 2. 충돌 페널티 (제약 조건 위반)
        reward_collision = -100.0 if collision_detected else 0.0

        # 3. 최종 보상
        total_reward = reward_time + reward_collision
        return total_reward

    def close(self):
        self.simulator.disconnect()

# --- Mock Waypoints (from program_parser.py) ---
MOCK_WAYPOINTS = [
    {"name": "home", "joint_positions": [0.0, -1.57, 1.57, -1.57, -1.57, 0.0], "classification": "Required"},
    {"name": "approach_object", "joint_positions": [0.1, -1.4, 1.6, -1.6, -1.5, 0.1], "classification": "Optional"},
    {"name": "pick_object", "joint_positions": [0.1, -1.3, 1.7, -1.7, -1.5, 0.1], "classification": "Required"},
    {"name": "retract_object", "joint_positions": [0.1, -1.4, 1.6, -1.6, -1.5, 0.1], "classification": "Optional"},
    {"name": "move_to_dropoff", "joint_positions": [1.0, -1.0, 1.0, -1.0, -1.0, 0.0], "classification": "Optional"},
    {"name": "drop_object", "joint_positions": [1.0, -0.9, 1.1, -1.1, -1.0, 0.0], "classification": "Required"},
    {"name": "retract_dropoff", "joint_positions": [1.0, -1.0, 1.0, -1.0, -1.0, 0.0], "classification": "Required"}
]