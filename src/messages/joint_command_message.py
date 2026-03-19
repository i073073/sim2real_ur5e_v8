# src/messages/joint_command_message.py
from pydantic import BaseModel, Field
from typing import List

class JointCommandMessage(BaseModel):
    """Motion Control Agent가 물리 인터페이스로 전송하는 관절 제어 명령"""
    joint_positions: List[float] = Field(..., description="Target joint positions in radians (6 joints)")
    joint_velocities: List[float] = Field(..., description="Target joint velocities in radians/second (6 joints)")
    acceleration: float = Field(..., description="Acceleration limit for the movement")
    time_from_start: float = Field(..., description="Time elapsed since start of trajectory segment")