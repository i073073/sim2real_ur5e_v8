# src/sim2real_replay.py
import json
import time
import numpy as np
from typing import List, Dict, Any
from genesis_simulator import GenesisSimulator # 기존 시뮬레이터 모듈 임포트
from data_models import JointStateData # Pydantic 데이터 모델 임포트

class Sim2RealReplay:
    """
    URSim에서 수집된 데이터를 Genesis 시뮬레이터에서 재생하고,
    Sim2Real 동작 일치도를 분석하는 클래스.
    """

    def __init__(self, config_path: str):
        self.simulator = GenesisSimulator(config_path)
        self.recorded_data: List[JointStateData] = []
        self.simulated_trajectory: List[Dict[str, Any]] = []
        self.comparison_results: List[Dict[str, Any]] = []

    def load_recorded_data(self, data_file_path: str):
        """
        MLOps 파이프라인에서 수집된 JSON 데이터를 로드합니다.
        :param data_file_path: 수집된 데이터가 저장된 JSON 파일 경로.
        """
        print(f"Loading recorded data from {data_file_path}...")
        with open(data_file_path, 'r') as f:
            raw_data = json.load(f)

        # Pydantic 모델을 사용하여 데이터 유효성 검증 및 로드
        for item in raw_data:
            try:
                self.recorded_data.append(JointStateData(**item))
            except Exception as e:
                print(f"Warning: Skipping invalid data point: {e}")

        print(f"Loaded {len(self.recorded_data)} valid data points.")

    def run_replay(self):
        """
        시뮬레이터에서 로드된 데이터를 재생하고 궤적을 기록합니다.
        """
        print("Starting simulation replay...")
        start_time = time.time()

        for i, data_point in enumerate(self.recorded_data):
            # 1. 시뮬레이터에 실제 로봇의 관절 위치 적용
            joint_positions = data_point.actual_q
            self.simulator.set_joint_positions(joint_positions)

            # 2. 시뮬레이션 스텝 진행 (시뮬레이션 시간 간격에 맞춰)
            self.simulator.step_simulation()

            # 3. 시뮬레이션 로봇의 TCP 위치 기록
            simulated_tcp_pose = self.simulator.get_tcp_pose()
            self.simulated_trajectory.append({
                "timestamp": data_point.timestamp,
                "simulated_tcp_pose": simulated_tcp_pose
            })

            # 4. 궤적 시각화 (선택 사항)
            self.simulator.render_point_trail()

        end_time = time.time()
        print(f"Replay finished in {end_time - start_time:.2f} seconds.")

    def analyze_sim2real_gap(self):
        """
        실제 로봇 궤적과 시뮬레이션 궤적을 비교하여 오차를 분석합니다.
        """
        print("Analyzing Sim2Real gap...")
        if not self.recorded_data or not self.simulated_trajectory:
            print("Error: No data to compare.")
            return

        # 1. 데이터 정렬 및 동기화 (타임스탬프 기반)
        # 여기서는 1:1 매칭을 가정합니다. 실제로는 타임스탬프 기반 보간이 필요할 수 있습니다.
        for i in range(len(self.recorded_data)):
            real_tcp_pose = np.array(self.recorded_data[i].actual_TCP_pose[:3]) # 위치 (x, y, z)만 비교
            sim_tcp_pose = np.array(self.simulated_trajectory[i]['simulated_tcp_pose'])

            # 2. 오차 계산 (유클리드 거리)
            error_vector = real_tcp_pose - sim_tcp_pose
            position_error = np.linalg.norm(error_vector)

            self.comparison_results.append({
                "timestamp": self.recorded_data[i].timestamp,
                "position_error": position_error,
                "real_tcp_pose": real_tcp_pose.tolist(),
                "sim_tcp_pose": sim_tcp_pose.tolist()
            })

        print(f"Analysis complete. Calculated {len(self.comparison_results)} error points.")

    def get_analysis_metrics(self) -> Dict[str, float]:
        """분석 결과를 요약하여 반환합니다."""
        errors = [res['position_error'] for res in self.comparison_results]
        if not errors:
            return {}

        return {
            "mean_position_error_mm": np.mean(errors) * 1000,
            "max_position_error_mm": np.max(errors) * 1000,
            "std_position_error_mm": np.std(errors) * 1000
        }

    def disconnect(self):
        """시뮬레이터 연결 종료"""
        self.simulator.disconnect()

# --- 메인 실행 함수 ---
def main():
    # 1. 설정 파일 및 데이터 경로 정의
    config_path = "config/ur5e_config.yaml"
    data_file_path = "data/raw_joint_data.json" # MLOps 파이프라인에서 생성된 데이터

    # 2. Sim2Real Replay 인스턴스 생성 및 데이터 로드
    replay_system = Sim2RealReplay(config_path)
    replay_system.load_recorded_data(data_file_path)

    # 3. 시뮬레이션 재생 및 분석 실행
    replay_system.run_replay()
    replay_system.analyze_sim2real_gap()

    # 4. 분석 결과 출력
    metrics = replay_system.get_analysis_metrics()
    print("\n--- Sim2Real Gap Analysis Results ---")
    for key, value in metrics.items():
        print(f"{key}: {value:.3f} mm")

    # 5. 시뮬레이터 종료
    replay_system.disconnect()

if __name__ == "__main__":
    main()