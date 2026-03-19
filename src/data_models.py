# src/data_models.py
from pydantic import BaseModel, Field, validator
from typing import List, Optional

class JointStateData(BaseModel):
    """
    UR5e 로봇의 실시간 관절 상태 데이터 모델.
    RTDEClient에서 수신되는 데이터를 기반으로 정의됩니다.
    """
    timestamp: float = Field(..., description="데이터 수집 시점의 타임스탬프 (초)")
    actual_q: List[float] = Field(..., description="6개 관절의 현재 위치 (radians)")
    actual_qd: List[float] = Field(..., description="6개 관절의 현재 속도 (rad/s)")
    actual_TCP_pose: List[float] = Field(..., description="TCP 위치 및 방향 (x, y, z, rx, ry, rz)")
    robot_mode: int = Field(..., description="로봇의 현재 작동 모드")
    safety_mode: int = Field(..., description="로봇의 현재 안전 모드")

    @validator('actual_q', 'actual_qd')
    def validate_joint_list_length(cls, value):
        """관절 데이터 리스트의 길이가 6인지 확인합니다."""
        if len(value) != 6:
            raise ValueError(f"Joint data list must contain exactly 6 elements, got {len(value)}")
        return value

    @validator('actual_TCP_pose')
    def validate_tcp_pose_length(cls, value):
        """TCP 포즈 데이터 리스트의 길이가 6인지 확인합니다."""
        if len(value) != 6:
            raise ValueError(f"TCP pose list must contain exactly 6 elements, got {len(value)}")
        return value

    @validator('actual_q', 'actual_qd', 'actual_TCP_pose', pre=True)
    def validate_numeric_values(cls, value):
        """리스트 내 모든 요소가 숫자인지 확인합니다."""
        if not all(isinstance(x, (int, float)) for x in value):
            raise ValueError("All elements in the list must be numeric.")
        return value