# src/robot_commander.py
from typing import List
from rtde_client import RTDEClient

class RobotCommander:
    """
    UR5e 로봇의 고수준 명령 라이브러리.
    RTDEClient를 사용하여 로봇 제어 명령을 실행합니다.
    """

    def __init__(self, rtde_client: RTDEClient):
        self.client = rtde_client

    def move_to_joint_position(self, joint_positions: List[float], speed: float = 1.05, acceleration: float = 1.4):
        """
        moveJ 명령: 지정된 관절 위치로 이동합니다.
        :param joint_positions: 6개의 관절 목표 위치 (radians)
        :param speed: 관절 속도 (rad/s)
        :param acceleration: 관절 가속도 (rad/s^2)
        """
        if len(joint_positions) != 6:
            print("Error: move_to_joint_position requires exactly 6 joint values.")
            return
        self.client.moveJ(joint_positions, speed, acceleration)

    def move_to_linear_pose(self, tcp_pose: List[float], speed: float = 0.25, acceleration: float = 1.2):
        """
        moveL 명령: 지정된 TCP 위치로 선형 이동합니다.
        :param tcp_pose: 6개의 TCP 목표 위치 및 방향 (x, y, z, rx, ry, rz)
        :param speed: TCP 속도 (m/s)
        :param acceleration: TCP 가속도 (m/s^2)
        """
        if len(tcp_pose) != 6:
            print("Error: move_to_linear_pose requires exactly 6 pose values.")
            return
        self.client.moveL(tcp_pose, speed, acceleration)

    def set_joint_velocity(self, joint_velocities: List[float], acceleration: float = 1.4, time_limit: float = 1.0):
        """
        speedJ 명령: 지정된 관절 속도로 일정 시간 동안 이동합니다.
        :param joint_velocities: 6개의 관절 목표 속도 (rad/s)
        :param acceleration: 관절 가속도 (rad/s^2)
        :param time_limit: 속도 제어를 유지할 시간 (초)
        """
        if len(joint_velocities) != 6:
            print("Error: set_joint_velocity requires exactly 6 joint values.")
            return
        self.client.speedJ(joint_velocities, acceleration, time_limit)

    def stop_motion(self):
        """로봇의 현재 동작을 즉시 정지합니다."""
        self.client.stop_robot()