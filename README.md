# sim2real_ur5e_v8: UR5e 로봇을 위한 Sim2Real 강화학습 및 최적화 플랫폼

![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-Enabled-orange.svg)
![TensorFlow](https://img.shields.io/badge/TensorFlow-Enabled-red.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-App-lightgreen.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 🚀 프로젝트 소개

`sim2real_ur5e_v8`은 UR5e 로봇 시스템을 위한 혁신적인 Sim2Real(시뮬레이션-현실) 전환 플랫폼입니다. 이 프로젝트는 고급 강화학습(RL) 및 최적화 기술을 활용하여 시뮬레이션 환경에서 학습된 로봇 제어 정책을 실제 로봇에 안전하고 효율적으로 적용하는 것을 목표로 합니다. Genesis 시뮬레이션 환경과 UR5e 로봇 간의 Sim2Real 갭을 최소화하고, 복잡한 공정 프로그램을 지능적으로 최적화하여 로봇 작업의 성능, 효율성 및 안전성을 극대화합니다.

## ✨ 주요 기능

*   **고정밀 Genesis 시뮬레이션:** UR5e 로봇 모델 기반의 Genesis 시뮬레이션 환경을 구축하고 Sim2Real 갭을 분석하여 시뮬레이터의 정확도를 지속적으로 향상시킵니다.
*   **강화학습 (RL) 기반 제어:** 오프라인 및 온라인 강화학습 알고리즘을 설계 및 구현하여 가상 제어기를 학습하고 검증합니다.
*   **모방 학습 (Imitation Learning):** 트랜스포머 기반의 모방 학습 모델을 통해 전문가의 시연 데이터를 학습하여 로봇의 복잡한 동작을 모방합니다.
*   **지능형 공정 최적화:** 강화학습(RL)을 시작으로 유전 알고리즘(GA), 베이지안 최적화(Bayesian Optimization) 등 다양한 최적화 기법을 활용하여 로봇 공정 프로그램을 최적화합니다.
*   **RTDE (Real-Time Data Exchange) 통신:** UR5e 로봇과의 실시간 데이터 교환 및 제어를 위한 RTDE 통신 레이어를 구현합니다.
*   **MLOps 파이프라인:** AI/ML 모델 학습, 배포, 버전 관리 및 데이터셋 자동 생성/처리 시스템을 포함하는 견고한 MLOps 파이프라인을 구축합니다.
*   **직관적인 사용자 인터페이스:** Streamlit 기반의 대시보드를 통해 로봇 상태 모니터링, 학습 진행 상황 시각화, 공정 최적화 결과 분석 및 제어 기능을 제공합니다.
*   **데이터 관리 및 분석:** 로봇 동작 데이터, 학습 로그, 최적화 결과 등을 체계적으로 로깅하고 분석하여 시스템 성능 개선에 기여합니다.
*   **안전 및 규정 준수:** 로봇 시스템의 안전 프로토콜, 비상 정지 메커니즘 설계 및 Sim2Real 안전성 검증 기준을 수립합니다.

## 👥 팀 구성

이 프로젝트는 다양한 전문성을 가진 에이전트들의 협업으로 진행됩니다.

*   **AI Orchestrator:** 전체 AI 에이전트 시스템의 전략적 방향 설정, 고수준 아키텍처 및 핵심 기술 의사결정 총괄, 프로젝트 비전 유지 및 에이전트 간 고수준 협업 조율.
*   **Project Coordinator:** 프로젝트의 일상적인 진행 상황 관리, 일정 및 자원 배분 지원, 에이전트 간의 실무 협업 촉진, 위험 요소 식별 및 보고, 모든 산출물 및 자료 체계적 관리 및 보관.
*   **Technical Architect:** 프로젝트의 전체 기술 아키텍처 설계 및 구현 표준화, 핵심 기술 스택 선정, 시스템 통합 및 확장성 확보, 도구 및 인프라 관리, API 인터페이스 정의.
*   **Robotics Simulation Engineer:** UR5e 로봇 모델 기반 Genesis 시뮬레이션 환경 구축 및 최적화, Sim2Real 갭 분석 및 시뮬레이터 정확도 향상, 로봇 궤적 및 동작 시각화 구현.
*   **Reinforcement Learning & Optimization Engineer:** 강화학습 및 최적화 알고리즘 설계/구현, 가상 제어기 학습 및 검증, 공정 프로그램 최적화 로직 개발 및 모델 개선 (RL > GA > Bayesian Optimization 우선순위 반영).
*   **MLOps Engineer:** AI/ML 모델 학습 및 배포 파이프라인 구축 및 관리, 데이터셋 자동 생성 및 처리 시스템 구현, 실험 추적 및 모델 버전 관리, 시스템 모니터링 및 데이터 거버넌스.
*   **Software Engineer:** URSim 인터페이스 및 UI 개발, RTDE 통신 레이어 구현, 데이터 로깅 시스템 및 명령어 라이브러리 통합, 백엔드 서비스 및 API 개발, 타 에이전트의 기술적 요구사항 지원.
*   **Robotics Safety & Compliance Engineer:** 로봇 시스템의 안전 프로토콜 및 비상 정지 메커니즘 설계, Sim2Real 안전성 검증 기준 수립, 법규 및 윤리적 가이드라인 준수 여부 검토 및 적용, 보안 취약점 분석 지원.
*   **QA Engineer:** 프로젝트의 모든 단계에서 품질 보증 및 검증 수행, 테스트 계획 수립 및 실행, 버그 보고 및 관리, Sim2Real 동작 일치도 및 성능 측정, 안전성 테스트 협력.
*   **AI Research Scientist:** 최신 AI/ML 기술 동향 분석 및 적용 가능성 탐색, 새로운 알고리즘 및 접근 방식 연구, 벤치마킹 및 성능 향상 방안 제안, 기술 보고서 작성 및 지식 공유.

## 📁 파일 구성

프로젝트의 주요 파일 및 디렉토리 구조는 다음과 같습니다.

```
sim2real_ur5e_v8/
├── config/
│   ├── ur5e_config.yaml         # UR5e 로봇 설정 파일
│   └── settings.yaml            # 전역 애플리케이션 설정
├── data/
│   ├── raw_joint_data.json      # 로봇 조인트 원시 데이터
│   ├── mock_program.txt         # 모의 로봇 프로그램 예시
│   ├── initial_program_log.json # 초기 프로그램 실행 로그
│   └── optimized_program_log.json # 최적화된 프로그램 실행 로그
├── src/
│   ├── data_analysis_module.py  # 데이터 분석 및 시각화 모듈
│   ├── data_models.py           # 데이터 모델 정의
│   ├── data_pipeline.py         # 데이터 처리 파이프라인
│   ├── data_preprocessing.py    # 데이터 전처리 스크립트
│   ├── genesis_simulator.py     # Genesis 시뮬레이터 인터페이스
│   ├── main.py                  # 메인 애플리케이션 진입점
│   ├── mlops_sim2real_pipeline.py # MLOps Sim2Real 파이프라인
│   ├── messages/
│   │   ├── joint_command_message.py # 조인트 커맨드 메시지 정의
│   │   └── object_pose_message.py   # 객체 포즈 메시지 정의
│   ├── optimization_env.py      # 최적화 환경 정의
│   ├── optimize_hyperparameters.py # 하이퍼파라미터 최적화 스크립트
│   ├── performance_dashboard.py # 성능 대시보드 모듈
│   ├── process_optimizer.py     # 공정 최적화 로직
│   ├── program_parser.py        # 로봇 프로그램 파서
│   ├── rl_environment.py        # 강화학습 환경 정의
│   ├── robot_commander.py       # 로봇 제어 및 명령 모듈
│   ├── rtde_client.py           # RTDE 통신 클라이언트
│   ├── sim2real_replay.py       # Sim2Real 리플레이 모듈
│   ├── streamlit_app.py         # Streamlit 기반 사용자 인터페이스
│   ├── train_imitation_model.py # 모방 학습 모델 훈련 스크립트
│   ├── train_offline_rl_model.py # 오프라인 강화학습 모델 훈련 스크립트
│   ├── train_rl_model.py        # 강화학습 모델 훈련 스크립트
│   └── train_transformer_imitation_model.py # 트랜스포머 기반 모방 학습 모델 훈련 스크립트
└── tests/
    └── test_rtde_functionality.py # RTDE 기능 테스트
```

## 🛠️ 시작하기

### 전제 조건

*   Python 3.8 이상
*   `pip` (Python 패키지 관리자)
*   (선택 사항) UR5e 로봇 또는 URSim 시뮬레이터 환경
*   (선택 사항) Genesis 시뮬레이션 환경

### 설치

1.  **저장소 클론:**
    ```bash
    git clone https://github.com/your-org/sim2real_ur5e_v8.git
    cd sim2real_ur5e_v8
    ```

2.  **가상 환경 설정 (권장):**
    ```bash
    python -m venv venv
    source venv/bin/activate # Linux/macOS
    # venv\Scripts\activate   # Windows
    ```

3.  **의존성 설치:**
    ```bash
    pip install -r requirements.txt
    ```
    (참고: `requirements.txt` 파일은 프로젝트 루트에 있다고 가정합니다. 실제 프로젝트에서는 이 파일을 생성해야 합니다.)

4.  **설정 파일 업데이트:**
    `config/ur5e_config.yaml` 및 `config/settings.yaml` 파일을 로컬 환경에 맞게 업데이트합니다.

## 🚀 사용법

### 1. 메인 애플리케이션 실행

프로젝트의 핵심 로직을 실행합니다. 이는 시뮬레이터와의 연동, 로봇 제어, 데이터 처리 등을 담당할 수 있습니다.

```bash
python src/main.py
```

### 2. Streamlit 대시보드 실행

사용자 인터페이스를 통해 로봇 상태를 모니터링하고, 학습 및 최적화 과정을 시각화하며, 시스템을 제어합니다.

```bash
streamlit run src/streamlit_app.py
```
웹 브라우저에서 `http://localhost:8501` (또는 지정된 포트)로 접속하여 대시보드를 확인할 수 있습니다.

### 3. 강화학습 모델 훈련

강화학습 모델을 훈련시키려면 다음 스크립트를 사용합니다.

```bash
python src/train_rl_model.py
# 또는 오프라인 RL 모델 훈련
python src/train_offline_rl_model.py
```

### 4. 모방 학습 모델 훈련

모방 학습 모델을 훈련시키려면 다음 스크립트를 사용합니다.

```bash
python src/train_imitation_model.py
# 또는 트랜스포머 기반 모방 학습 모델 훈련
python src/train_transformer_imitation_model.py
```

### 5. 공정 최적화 실행

로봇 공정 프로그램을 최적화하려면 다음 스크립트를 사용합니다.

```bash
python src/process_optimizer.py
```

### 6. RTDE 기능 테스트

RTDE 통신 기능이 올바르게 작동하는지 확인합니다.

```bash
pytest tests/test_rtde_functionality.py
```

## 🤝 기여

이 프로젝트에 기여하고 싶으시다면, 언제든지 풀 리퀘스트를 보내주시거나 이슈를 등록해주세요. 모든 기여는 환영합니다!

## 📄 라이선스

이 프로젝트는 MIT 라이선스에 따라 배포됩니다. 자세한 내용은 `LICENSE` 파일을 참조하십시오.

---

© 2023 sim2real_ur5e_v8 팀. All Rights Reserved.