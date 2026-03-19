# src/messages/object_pose_message.py
from pydantic import BaseModel, Field
from typing import List

class Pose(BaseModel):
    """3D 위치 및 방향 정보"""
    x: float = Field(..., description="X coordinate in meters")
    y: float = Field(..., description="Y coordinate in meters")
    z: float = Field(..., description="Z coordinate in meters")
    roll: float = Field(..., description="Roll angle in radians")
    pitch: float = Field(..., description="Pitch angle in radians")
    yaw: float = Field(..., description="Yaw angle in radians")

class ObjectPoseMessage(BaseModel):
    """Perception Agent가 게시하는 객체 인식 결과 메시지"""
    object_id: str = Field(..., description="Detected object identifier (e.g., 'red_block')")
    pose: Pose = Field(..., description="Estimated pose of the object relative to the robot base frame")
    confidence: float = Field(..., description="Confidence score of the detection (0.0 to 1.0)")
    timestamp: float = Field(..., description="Timestamp of detection")