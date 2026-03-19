# src/data_analysis_module.py
import json
import pandas as pd
from typing import List, Dict, Any

class PerformanceAnalyzer:
    """
    로봇 공정 프로그램의 성능 데이터를 분석하고 비교하는 모듈.
    최초 프로그램과 최적화된 프로그램의 실행 시간을 비교합니다.
    """

    def __init__(self, initial_log_path: str, optimized_log_path: str):
        self.initial_log_path = initial_log_path
        self.optimized_log_path = optimized_log_path
        self.initial_data = self._load_data(initial_log_path)
        self.optimized_data = self._load_data(optimized_log_path)

    def _load_data(self, file_path: str) -> List[Dict[str, Any]]:
        """JSON 파일에서 데이터를 로드합니다."""
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Error: File not found at {file_path}")
            return []
        except json.JSONDecodeError:
            print(f"Error: Invalid JSON format in {file_path}")
            return []

    def calculate_overall_metrics(self) -> Dict[str, Any]:
        """전체 공정 시간 및 절감률을 계산합니다."""
        initial_total_time = sum(segment['execution_time'] for segment in self.initial_data)
        optimized_total_time = sum(segment['execution_time'] for segment in self.optimized_data)
        time_saving = initial_total_time - optimized_total_time
        time_saving_percentage = (time_saving / initial_total_time) * 100 if initial_total_time > 0 else 0

        return {
            "initial_total_time": initial_total_time,
            "optimized_total_time": optimized_total_time,
            "time_saving": time_saving,
            "time_saving_percentage": time_saving_percentage
        }

    def create_segment_comparison_data(self) -> pd.DataFrame:
        """구간별 시간 비교를 위한 데이터프레임을 생성합니다."""
        comparison_data = []
        for initial_segment, optimized_segment in zip(self.initial_data, self.optimized_data):
            segment_name = initial_segment['segment_name']
            initial_time = initial_segment['execution_time']
            optimized_time = optimized_segment['execution_time']
            time_difference = initial_time - optimized_time

            comparison_data.append({
                "segment_name": segment_name,
                "initial_time": initial_time,
                "optimized_time": optimized_time,
                "time_difference": time_difference
            })

        return pd.DataFrame(comparison_data)

    def get_trajectory_data(self) -> Dict[str, List[List[float]]]:
        """3D 시각화를 위한 궤적 데이터를 추출합니다."""
        initial_trajectory = []
        for segment in self.initial_data:
            initial_trajectory.extend(segment['tcp_trajectory'])

        optimized_trajectory = []
        for segment in self.optimized_data:
            optimized_trajectory.extend(segment['tcp_trajectory'])

        return {
            "initial": initial_trajectory,
            "optimized": optimized_trajectory
        }