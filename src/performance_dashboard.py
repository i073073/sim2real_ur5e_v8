# src/performance_dashboard.py
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import List, Dict, Any

# 로컬 모듈 임포트 (data_analysis_module.py)
from data_analysis_module import PerformanceAnalyzer

# --- UI 구성 요소 ---

def display_overall_metrics(metrics: Dict[str, Any]):
    """전체 성능 지표를 표시합니다."""
    st.subheader("Overall Performance Comparison")
    col1, col2, col3 = st.columns(3)

    col1.metric("Initial Program Time", f"{metrics['initial_total_time']:.2f} s")
    col2.metric("Optimized Program Time", f"{metrics['optimized_total_time']:.2f} s")
    col3.metric("Time Saving", f"{metrics['time_saving']:.2f} s", delta=f"{metrics['time_saving_percentage']:.1f}%")

def display_segment_heatmap(comparison_df: pd.DataFrame):
    """구간별 시간 절감/증가 히트맵을 시각화합니다."""
    st.subheader("Segment Time Difference Heatmap")

    # 데이터프레임 준비 (히트맵용)
    heatmap_data = comparison_df[['segment_name', 'time_difference']]
    heatmap_data['time_difference'] = heatmap_data['time_difference'].round(2)

    # Plotly Bar Chart (히트맵 역할) 생성
    fig = px.bar(
        heatmap_data,
        x='segment_name',
        y='time_difference',
        color='time_difference',
        color_continuous_scale=px.colors.diverging.RdYlGn, # Red-Yellow-Green scale
        title="Time Difference per Segment (Initial - Optimized)",
        labels={"time_difference": "Time Saving (s)", "segment_name": "Program Segment"}
    )
    fig.update_layout(coloraxis_colorbar=dict(title="Time Saving (s)"))
    st.plotly_chart(fig, use_container_width=True)

def display_trajectory_overlay(trajectory_data: Dict[str, List[List[float]]]):
    """최초 및 최적화된 궤적을 3D 공간에 오버레이하여 시각화합니다."""
    st.subheader("Trajectory Overlay 3D Comparison")

    # Plotly 3D Scatter Plot 생성
    fig = go.Figure()

    # Initial Trajectory (Blue)
    initial_traj = trajectory_data['initial']
    fig.add_trace(go.Scatter3d(
        x=[p[0] for p in initial_traj],
        y=[p[1] for p in initial_traj],
        z=[p[2] for p in initial_traj],
        mode='lines',
        name='Initial Trajectory',
        line=dict(color='blue', width=4)
    ))

    # Optimized Trajectory (Red)
    optimized_traj = trajectory_data['optimized']
    fig.add_trace(go.Scatter3d(
        x=[p[0] for p in optimized_traj],
        y=[p[1] for p in optimized_traj],
        z=[p[2] for p in optimized_traj],
        mode='lines',
        name='Optimized Trajectory',
        line=dict(color='red', width=4)
    ))

    # Layout 설정
    fig.update_layout(
        scene=dict(
            xaxis_title='X Axis (m)',
            yaxis_title='Y Axis (m)',
            zaxis_title='Z Axis (m)',
            aspectmode='data' # Maintain aspect ratio for accurate representation
        ),
        title='Initial vs. Optimized Trajectory Comparison'
    )
    st.plotly_chart(fig, use_container_width=True)

def display_detailed_report(comparison_df: pd.DataFrame):
    """상세 메트릭 리포트를 테이블로 표시합니다."""
    st.subheader("Detailed Segment Metrics Report")
    st.dataframe(comparison_df, use_container_width=True)

# --- Main Application Logic ---

def main():
    st.set_page_config(layout="wide")
    st.title("AI Robot Program Optimization Dashboard")

    # 1. 데이터 로드 및 분석
    # (실제 환경에서는 AI Orchestrator Agent가 생성한 로그 파일을 로드)
    analyzer = PerformanceAnalyzer("data/initial_program_log.json", "data/optimized_program_log.json")

    # 2. 전체 성능 지표 표시
    overall_metrics = analyzer.calculate_overall_metrics()
    display_overall_metrics(overall_metrics)

    # 3. 구간별 시간 비교 히트맵 표시
    comparison_df = analyzer.create_segment_comparison_data()
    display_segment_heatmap(comparison_df)

    # 4. 궤적 오버레이 3D 뷰 표시
    trajectory_data = analyzer.get_trajectory_data()
    display_trajectory_overlay(trajectory_data)

    # 5. 상세 메트릭 리포트 표시
    display_detailed_report(comparison_df)

if __name__ == "__main__":
    main()