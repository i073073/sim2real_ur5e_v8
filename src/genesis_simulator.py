# src/genesis_simulator.py
import pybullet as p # Genesis 시뮬레이터의 핵심 기능을 PyBullet으로 모방
import pybullet_data
import numpy as np
import yaml
import time
from typing import List, Dict

class GenesisSimulator:
    """
    Genesis 기반 UR5e Sim2Real 시뮬레이터 클래스.
    URDF 로딩, 관절 제어, TCP 궤적 시각화 기능을 제공합니다.
    """

    def __init__(self, config_path: str):
        """시뮬레이터 초기화 및 환경 설정 로드"""
        self.config = self._load_config(config_path)
        self.robot_id = None
        self.joint_indices = []
        self.tcp_offset = np.array([self.config['tcp_settings']['offset_x'],
                                    self.config['tcp_settings']['offset_y'],
                                    self.config['tcp_settings']['offset_z']])
        self.tcp_trail_points = [] # TCP 궤적 기록 리스트
        self.max_trail_length = 100 # 궤적 최대 길이

        self._setup_environment()
        self._load_robot_model()

    def _load_config(self, config_path: str) -> Dict:
        """YAML 설정 파일을 로드합니다."""
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)

    def _setup_environment(self):
        """시뮬레이션 환경을 초기화합니다."""
        if self.config['simulation']['visualization_mode'] == 'gui':
            p.connect(p.GUI)
        else:
            p.connect(p.DIRECT)

        p.setAdditionalSearchPath(pybullet_data.getDataPath())
        p.setGravity(*self.config['simulation']['gravity'])
        p.setTimeStep(self.config['simulation']['time_step'])
        p.loadURDF("plane.urdf") # 바닥면 로드

    def _load_robot_model(self):
        """URDF 파일을 로드하고 관절 정보를 설정합니다."""
        urdf_path = self.config['robot_model']['urdf_path']
        base_pos = self.config['robot_model']['base_position']
        self.robot_id = p.loadURDF(urdf_path, base_pos, useFixedBase=True)

        # UR5e의 6개 관절 인덱스 찾기
        for i in range(p.getNumJoints(self.robot_id)):
            joint_info = p.getJointInfo(self.robot_id, i)
            joint_name = joint_info[1].decode("utf-8")
            joint_type = joint_info[2]
            if joint_type == p.JOINT_REVOLUTE:
                self.joint_indices.append(i)

        # 초기 관절값 설정
        initial_positions = self.config['robot_model']['initial_joint_positions']
        for i, pos in zip(self.joint_indices, initial_positions):
            p.resetJointState(self.robot_id, i, pos)

        print(f"UR5e model loaded successfully. {len(self.joint_indices)} joints found.")

    def set_joint_positions(self, joint_positions: List[float]):
        """
        로봇의 관절 위치를 설정합니다.
        이 함수는 Motion Control Agent로부터 JointCommandMessage를 수신하여
        물리 인터페이스를 통해 로봇을 제어하는 과정을 모방합니다.
        """
        if len(joint_positions) != len(self.joint_indices):
            print(f"Error: Expected {len(self.joint_indices)} joint values, got {len(joint_positions)}.")
            return

        for i, pos in zip(self.joint_indices, joint_positions):
            p.setJointMotorControl2(self.robot_id, i, p.POSITION_CONTROL, targetPosition=pos, force=500)

    def get_tcp_pose(self) -> List[float]:
        """
        현재 로봇 상태에서 TCP의 위치를 계산합니다.
        TCP는 엔드 이펙터 링크(tool0)의 위치에 오프셋을 적용하여 정의됩니다.
        """
        # 1. 엔드 이펙터 링크의 현재 위치 및 방향(FK) 계산
        end_effector_link_index = p.getLinkState(self.robot_id, self.joint_indices[-1])
        link_position = end_effector_link_index[0]
        link_orientation = end_effector_link_index[1]

        # 2. TCP 오프셋 적용 (엔드 이펙터 좌표계 기준)
        # 오프셋 벡터를 월드 좌표계로 변환
        tcp_offset_world = p.multiplyTransforms([0, 0, 0], link_orientation, self.tcp_offset, [0, 0, 0, 1])[0]

        # 3. 최종 TCP 위치 계산
        tcp_position = np.array(link_position) + np.array(tcp_offset_world)

        return tcp_position.tolist()

    def render_point_trail(self):
        """
        TCP의 이동 궤적을 시각화합니다.
        현재 TCP 위치를 기록하고, 이전 위치와 연결하여 트레일을 렌더링합니다.
        """
        current_tcp_pos = self.get_tcp_pose()
        self.tcp_trail_points.append(current_tcp_pos)

        # 궤적 길이 제한
        if len(self.tcp_trail_points) > self.max_trail_length:
            self.tcp_trail_points.pop(0)

        # 궤적 시각화 (라인 렌더링)
        for i in range(len(self.tcp_trail_points) - 1):
            start_point = self.tcp_trail_points[i]
            end_point = self.tcp_trail_points[i+1]
            p.addUserDebugLine(start_point, end_point, lineColorRGB=[1, 0, 0], lineWidth=2)

    def step_simulation(self):
        """시뮬레이션 한 스텝 진행"""
        p.stepSimulation()

    def disconnect(self):
        """시뮬레이션 연결 종료"""
        p.disconnect()
