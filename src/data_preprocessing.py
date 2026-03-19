# src/data_preprocessing.py
import json
import numpy as np
from typing import List, Dict, Any, Tuple

def load_and_preprocess_data(file_path: str) -> Tuple[np.ndarray, np.ndarray]:
    """
    JSON 파일에서 데이터를 로드하고 모방 학습을 위한 State-Action 쌍을 생성합니다.

    :param file_path: 수집된 JSON 데이터 파일 경로.
    :return: (states, actions) 튜플. states는 현재 관절 위치, actions는 다음 관절 위치.
    """
    print(f"Loading data from {file_path}...")
    with open(file_path, 'r') as f:
        raw_data = json.load(f)

    # 데이터 추출 및 유효성 검사
    joint_positions = []
    for item in raw_data:
        # Pydantic 모델을 통해 유효성 검증된 데이터라고 가정
        if 'actual_q' in item and len(item['actual_q']) == 6:
            joint_positions.append(item['actual_q'])

    if not joint_positions:
        raise ValueError("No valid joint position data found in the dataset.")

    # State-Action 쌍 생성 (t 시점의 q -> t+1 시점의 q)
    states = []
    actions = []
    for i in range(len(joint_positions) - 1):
        states.append(joint_positions[i])
        actions.append(joint_positions[i+1])

    print(f"Generated {len(states)} state-action pairs.")
    return np.array(states), np.array(actions)

def split_dataset(states: np.ndarray, actions: np.ndarray, train_ratio: float = 0.8) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    학습 데이터셋을 학습용(train)과 검증용(test)으로 분리합니다.

    :param states: 전체 상태 데이터.
    :param actions: 전체 동작 데이터.
    :param train_ratio: 학습 데이터 비율.
    :return: (train_states, test_states, train_actions, test_actions) 튜플.
    """
    split_index = int(len(states) * train_ratio)
    train_states = states[:split_index]
    test_states = states[split_index:]
    train_actions = actions[:split_index]
    test_actions = actions[split_index:]

    print(f"Train set size: {len(train_states)} samples")
    print(f"Test set size: {len(test_states)} samples")
    return train_states, test_states, train_actions, test_actions

# --- 데이터셋 생성 예시 ---
# if __name__ == "__main__":
#     # data/raw_joint_data.json 파일이 존재한다고 가정
#     states, actions = load_and_preprocess_data("data/raw_joint_data.json")
#     train_states, test_states, train_actions, test_actions = split_dataset(states, actions)