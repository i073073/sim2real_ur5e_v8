# src/streamlit_app.py
import streamlit as st
import time
import yaml
from typing import List, Dict, Any
import pandas as pd

# 로컬 모듈 임포트
from program_parser import ProgramParser

# --- 전역 변수 및 초기화 ---
# config 파일 로드 (기존 설정 파일)
# with open("config/settings.yaml", "r") as f:
#     config = yaml.safe_load(f)

# --- UI 구성 요소 ---

def program_optimization_section():
    """로봇 공정 프로그램 로드 및 포인트 분류 UI."""
    st.subheader("Program Optimization and Point Classification")

    # 1. 프로그램 파일 로드
    st.markdown("##### 1. Load Robot Program File")
    uploaded_file = st.file_uploader("Upload a robot program file (.txt or .csv)", type=["txt", "csv"])

    if uploaded_file is not None:
        # 파일 내용을 읽어 파싱
        file_content = uploaded_file.getvalue().decode("utf-8")
        parser = ProgramParser()
        waypoints = parser.parse_program_content(file_content)

        if waypoints:
            st.session_state.waypoints = waypoints
            st.success(f"Successfully loaded {len(waypoints)} waypoints.")
        else:
            st.error("Failed to parse waypoints from the file.")

    # 2. 포인트 분류 UI
    if 'waypoints' in st.session_state and st.session_state.waypoints:
        st.markdown("##### 2. Classify Waypoints for AI Optimization")
        st.info("Classify each point: 'Required' (fixed waypoint), 'Optional' (can be optimized/skipped by AI), 'Delete' (remove from path).")

        # 데이터프레임으로 변환하여 Streamlit data_editor 사용
        df = pd.DataFrame(st.session_state.waypoints)
        # 관절 위치를 보기 좋게 반올림
        df['joint_positions'] = df['joint_positions'].apply(lambda x: [round(val, 3) for val in x])

        # 분류 옵션 정의
        classification_options = ["Required", "Optional", "Delete"]

        # Streamlit data_editor를 사용하여 분류
        # key를 사용하여 상태를 유지하고, 변경 사항을 session_state에 저장
        edited_df = st.data_editor(
            df,
            column_config={
                "classification": st.column_config.SelectboxColumn(
                    "Classification",
                    help="Select point type for AI optimization",
                    options=classification_options,
                    required=True,
                )
            },
            hide_index=True,
            key="waypoint_editor"
        )

        # 3. 분류 결과 저장 및 AI Orchestrator로 전송
        st.markdown("##### 3. Save Classification Results")
        if st.button("Save Classification"):
            st.session_state.classified_waypoints = edited_df.to_dict('records')
            st.success("Waypoint classification saved successfully!")
            st.json(st.session_state.classified_waypoints)

# --- 메인 애플리케이션 ---
def main_app():
    """Streamlit 애플리케이션 메인 함수."""
    st.title("UR5e Robot Control Interface")

    # --- 탭 구성 ---
    tab1, tab2 = st.tabs(["Robot Control", "Program Optimization"])

    with tab1:
        # 기존 로봇 제어 섹션 (RTDE 통신 및 명령어 입력)
        # st.sidebar.header("Connection Management")
        # ... (connection logic) ...
        # command_input_section()
        # display_robot_status()
        st.info("Robot Control UI (Placeholder for previous task)")

    with tab2:
        program_optimization_section()

if __name__ == "__main__":
    main_app()