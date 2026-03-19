# src/mlops_sim2real_pipeline.py
import mlflow
import time
from sim2real_replay import Sim2RealReplay

def run_sim2real_comparison_pipeline(config_path: str, data_file_path: str, experiment_name: str):
    """
    Sim2Real 비교 분석 파이프라인을 실행하고 MLflow에 결과를 로깅합니다.
    """
    mlflow.set_experiment(experiment_name)
    run_name = f"sim2real_comparison_{time.strftime('%Y%m%d_%H%M%S')}"

    with mlflow.start_run(run_name=run_name) as run:
        print(f"Starting MLflow run: {run_name}")

        # 1. Sim2Real Replay 시스템 초기화 및 실행
        replay_system = Sim2RealReplay(config_path)
        replay_system.load_recorded_data(data_file_path)
        replay_system.run_replay()
        replay_system.analyze_sim2real_gap()

        # 2. 분석 메트릭 로깅
        metrics = replay_system.get_analysis_metrics()
        for key, value in metrics.items():
            mlflow.log_metric(key, value)

        # 3. 파라미터 로깅 (시뮬레이터 설정값)
        mlflow.log_param("simulator_config_path", config_path)
        mlflow.log_param("dataset_path", data_file_path)
        mlflow.log_param("total_samples", len(replay_system.recorded_data))

        # 4. 아티팩트 로깅 (분석 결과 상세 데이터)
        # comparison_results를 JSON 파일로 저장하여 아티팩트로 기록
        comparison_output_file = f"data/comparison_results_{run.info.run_id}.json"
        with open(comparison_output_file, 'w') as f:
            json.dump(replay_system.comparison_results, f, indent=2)
        mlflow.log_artifact(comparison_output_file)

        print(f"MLflow run completed. Run ID: {run.info.run_id}")

        # 5. 시뮬레이터 종료
        replay_system.disconnect()

# --- 메인 실행 ---
if __name__ == "__main__":
    # run_sim2real_comparison_pipeline(
    #     config_path="config/ur5e_config.yaml",
    #     data_file_path="data/raw_joint_data.json",
    #     experiment_name="Sim2Real_Gap_Analysis"
    # )
    pass