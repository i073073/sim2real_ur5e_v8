# src/data_pipeline.py
import time
import json
import os
import yaml
from typing import List, Dict, Any
from pydantic import ValidationError

# MLOps 플랫폼 연동을 위한 라이브러리 (MLflow)
import mlflow

# 로컬 모듈 임포트
from rtde_client import RTDEClient # 기존 RTDE 통신 모듈
from data_models import JointStateData # Pydantic 데이터 모델

class DataCollectionPipeline:
    """
    URSim에서 실시간 데이터를 수집하고, 유효성을 검증하며, JSON 파일로 저장하는 파이프라인.
    MLOps 플랫폼(MLflow)과 연동하여 데이터셋을 관리합니다.
    """

    def __init__(self, config_path: str):
        self.config = self._load_config(config_path)
        self.rtde_client = RTDEClient(
            self.config['robot']['ip_address'],
            self.config['robot']['port'],
            self.config['logging']
        )
        self.collected_data: List[Dict[str, Any]] = []
        self.invalid_data_count = 0
        self.total_samples = 0

    def _load_config(self, config_path: str) -> Dict:
        """YAML 설정 파일을 로드합니다."""
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)

    def start_collection(self, duration_seconds: int = 60):
        """
        지정된 시간 동안 데이터를 수집합니다.
        :param duration_seconds: 데이터 수집 시간 (초)
        """
        print(f"Starting data collection for {duration_seconds} seconds...")
        if not self.rtde_client.connect():
            print("Failed to connect to RTDE client. Aborting collection.")
            return

        self.rtde_client.start_data_exchange()
        start_time = time.time()

        while time.time() - start_time < duration_seconds:
            raw_data = self.rtde_client.get_current_state()
            if raw_data:
                self.process_data(raw_data)
            time.sleep(0.01) # 10ms 대기 (RTDE 수신 주기 125Hz에 맞춰 조정 가능)

        self.rtde_client.disconnect()
        print("Data collection finished.")

    def process_data(self, raw_data: Dict[str, Any]):
        """
        수신된 데이터를 Pydantic 모델로 유효성 검증하고 저장합니다.
        """
        self.total_samples += 1
        try:
            # 1. Pydantic 모델을 사용하여 데이터 유효성 검증
            validated_data = JointStateData(**raw_data)
            self.collected_data.append(validated_data.dict())

        except ValidationError as e:
            self.invalid_data_count += 1
            print(f"Data validation failed for sample {self.total_samples}: {e.errors()}")

    def save_to_json(self, output_file: str):
        """수집된 데이터를 JSON 파일로 저장합니다."""
        print(f"Saving {len(self.collected_data)} valid samples to {output_file}...")
        with open(output_file, 'w') as f:
            json.dump(self.collected_data, f, indent=2)
        print("Save complete.")

    def run_mlops_pipeline(self, experiment_name: str, run_name: str, output_file: str):
        """
        MLflow를 사용하여 데이터 수집 파이프라인을 실행하고 결과를 기록합니다.
        """
        mlflow.set_experiment(experiment_name)
        with mlflow.start_run(run_name=run_name) as run:
            # 1. 파라미터 로깅
            mlflow.log_param("robot_ip", self.config['robot']['ip_address'])
            mlflow.log_param("collection_duration_sec", self.config['pipeline']['duration_seconds'])
            mlflow.log_param("logging_frequency_hz", self.config['logging']['frequency_hz'])

            # 2. 데이터 수집 및 처리 실행
            self.start_collection(self.config['pipeline']['duration_seconds'])

            # 3. 데이터 저장
            self.save_to_json(output_file)

            # 4. 메트릭 로깅 (데이터 품질 관리 결과)
            data_quality_score = 1.0 - (self.invalid_data_count / self.total_samples) if self.total_samples > 0 else 0.0
            mlflow.log_metric("total_samples", self.total_samples)
            mlflow.log_metric("valid_samples", len(self.collected_data))
            mlflow.log_metric("invalid_samples", self.invalid_data_count)
            mlflow.log_metric("data_quality_score", data_quality_score)

            # 5. 아티팩트 로깅 (데이터셋 버전 관리)
            mlflow.log_artifact(output_file)

            print(f"MLflow run completed. Run ID: {run.info.run_id}")

# --- 메인 실행 ---
if __name__ == "__main__":
    # 1. 설정 파일 로드 (config/settings.yaml)
    # config/settings.yaml에 pipeline 섹션 추가 (예시)
    # pipeline:
    #   duration_seconds: 60
    #   output_file: "data/raw_joint_data.json"

    # 2. 파이프라인 실행
    # (MLflow 서버가 실행 중이라고 가정)
    # data_pipeline = DataCollectionPipeline("config/settings.yaml")
    # data_pipeline.run_mlops_pipeline(
    #     experiment_name="URSim_Data_Collection",
    #     run_name=f"run_{time.strftime('%Y%m%d_%H%M%S')}",
    #     output_file="data/raw_joint_data.json"
    # )
    pass