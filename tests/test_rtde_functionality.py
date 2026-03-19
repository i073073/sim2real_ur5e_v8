# tests/test_rtde_functionality.py
import pytest
import unittest.mock as mock
import time
import threading
import os
import csv
from typing import List, Dict, Any

# 테스트 대상 모듈 임포트
# src/rtde_client.py의 RTDEClient 클래스
# src/robot_commander.py의 RobotCommander 클래스
# (실제 환경에서는 import rtde_client, import robot_commander로 변경)

# --- Mocking RTDE 라이브러리 ---
# 실제 rtde_control 및 rtde_receive 라이브러리를 모방합니다.
# 이를 통해 실제 로봇 연결 없이도 로직 테스트가 가능합니다.

class MockRTDEReceiveClient:
    """rtde_receive.RTDEReceiveClient 모의 객체"""
    def __init__(self, ip, port):
        self.ip = ip
        self.port = port
        self.is_connected = False
        self.output_recipe = []
        self.mock_state_data = {
            "actual_q": [0.0, -1.57, 1.57, -1.57, -1.57, 0.0],
            "actual_qd": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "actual_TCP_pose": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "robot_mode": 7, # RUNNING mode
            "safety_mode": 1 # NORMAL mode
        }

    def connect(self):
        self.is_connected = True
        return True

    def disconnect(self):
        self.is_connected = False

    def send_output_setup(self, recipe):
        self.output_recipe = recipe

    def start_synchronization(self):
        pass

    def get_all_data(self):
        # 모의 데이터 반환 (실시간 데이터 스트림 모방)
        return self.mock_state_data

class MockRTDEControlClient:
    """rtde_control.RTDEControlClient 모의 객체"""
    def __init__(self, ip, port):
        self.ip = ip
        self.port = port
        self.is_connected = False
        self.last_command = None

    def connect(self):
        self.is_connected = True
        return True

    def disconnect(self):
        self.is_connected = False

    def moveJ(self, q, speed, acceleration):
        self.last_command = ("moveJ", q, speed, acceleration)

    def moveL(self, pose, speed, acceleration):
        self.last_command = ("moveL", pose, speed, acceleration)

    def speedJ(self, qd, acceleration, time_limit):
        self.last_command = ("speedJ", qd, acceleration, time_limit)

    def stopJ(self, acceleration):
        self.last_command = ("stopJ", acceleration)

# --- 테스트 픽스처 (Fixture) ---

@pytest.fixture
def mock_rtde_client():
    """RTDEClient 인스턴스를 생성하고 Mock 객체로 대체합니다."""
    # RTDEClient 클래스를 import했다고 가정
    # from src.rtde_client import RTDEClient
    # from src.robot_commander import RobotCommander

    # Mocking rtde_receive and rtde_control libraries
    with mock.patch('rtde_receive.RTDEReceiveClient', MockRTDEReceiveClient), \
         mock.patch('rtde_control.RTDEControlClient', MockRTDEControlClient):
        # RTDEClient 인스턴스 생성 (설정값은 임의로 지정)
        logging_config = {"enabled": True, "frequency_hz": 10, "file_path": "test_log.csv"}
        client = RTDEClient("127.0.0.1", 30004, logging_config)
        yield client
        # 테스트 후 정리
        if os.path.exists("test_log.csv"):
            os.remove("test_log.csv")

@pytest.fixture
def mock_robot_commander(mock_rtde_client):
    """RobotCommander 인스턴스를 생성합니다."""
    # from src.robot_commander import RobotCommander
    commander = RobotCommander(mock_rtde_client)
    return commander

# --- 테스트 케이스 ---

def test_connection_and_disconnection(mock_rtde_client):
    """RTDEClient의 연결 및 연결 해제 기능을 검증합니다."""
    # 1. 연결 시도
    assert mock_rtde_client.connect() == True
    assert mock_rtde_client.is_connected == True
    assert mock_rtde_client.rtde_r.is_connected == True
    assert mock_rtde_client.rtde_c.is_connected == True

    # 2. 연결 해제 시도
    mock_rtde_client.disconnect()
    assert mock_rtde_client.is_connected == False
    assert mock_rtde_client.rtde_r.is_connected == False
    assert mock_rtde_client.rtde_c.is_connected == False

def test_data_reception(mock_rtde_client):
    """RTDEClient가 로봇 상태 데이터를 올바르게 수신하는지 검증합니다."""
    mock_rtde_client.connect()
    mock_rtde_client.start_data_exchange()

    # 데이터 수신 루프가 시작될 때까지 잠시 대기
    time.sleep(0.1)

    # 1. 상태 데이터 확인
    state = mock_rtde_client.get_current_state()
    assert state is not None
    assert "actual_q" in state
    assert state["actual_q"] == [0.0, -1.57, 1.57, -1.57, -1.57, 0.0]
    assert state["robot_mode"] == 7

    # 2. 데이터 수신 중지
    mock_rtde_client.disconnect()

def test_logging_functionality(mock_rtde_client):
    """RTDEClient의 10Hz 로깅 기능이 올바르게 작동하는지 검증합니다."""
    mock_rtde_client.connect()
    mock_rtde_client.start_data_exchange()

    # 1. 로깅 시작 및 데이터 기록 대기
    mock_rtde_client.start_logging()
    time.sleep(0.5) # 10Hz 로깅이 여러 번 실행되도록 대기

    # 2. 로깅 중지
    mock_rtde_client.stop_logging()

    # 3. 로그 파일 내용 검증
    log_file_path = mock_rtde_client.logging_config['file_path']
    assert os.path.exists(log_file_path)

    with open(log_file_path, 'r') as f:
        reader = csv.reader(f)
        header = next(reader)
        data_rows = list(reader)

    # 헤더 검증
    expected_header = ["timestamp", "actual_q", "actual_qd", "actual_TCP_pose", "robot_mode", "safety_mode"]
    assert header == expected_header

    # 데이터 행 검증 (최소 1개 이상의 데이터가 기록되었는지 확인)
    assert len(data_rows) > 0
    # 데이터 형식 검증 (예: 관절 위치 데이터가 리스트 형태로 기록되었는지)
    assert len(data_rows[0]) == len(expected_header)

def test_robot_commander_movej(mock_robot_commander):
    """RobotCommander의 move_to_joint_position 명령을 검증합니다."""
    mock_robot_commander.client.connect()
    target_q = [0.1, -1.5, 1.6, -1.5, -1.5, 0.1]
    speed = 0.5
    acceleration = 0.8

    mock_robot_commander.move_to_joint_position(target_q, speed, acceleration)

    # RTDEControlClient의 moveJ 함수가 올바른 인수로 호출되었는지 확인
    assert mock_robot_commander.client.rtde_c.last_command == ("moveJ", target_q, speed, acceleration)

def test_robot_commander_movel(mock_robot_commander):
    """RobotCommander의 move_to_linear_pose 명령을 검증합니다."""
    mock_robot_commander.client.connect()
    target_pose = [0.1, 0.2, 0.3, 0.0, 0.0, 0.0]
    speed = 0.1
    acceleration = 0.2

    mock_robot_commander.move_to_linear_pose(target_pose, speed, acceleration)

    # RTDEControlClient의 moveL 함수가 올바른 인수로 호출되었는지 확인
    assert mock_robot_commander.client.rtde_c.last_command == ("moveL", target_pose, speed, acceleration)

def test_robot_commander_speedj(mock_robot_commander):
    """RobotCommander의 set_joint_velocity 명령을 검증합니다."""
    mock_robot_commander.client.connect()
    target_qd = [0.1, 0.0, 0.0, 0.0, 0.0, 0.0]
    acceleration = 0.5
    time_limit = 2.0

    mock_robot_commander.set_joint_velocity(target_qd, acceleration, time_limit)

    # RTDEControlClient의 speedJ 함수가 올바른 인수로 호출되었는지 확인
    assert mock_robot_commander.client.rtde_c.last_command == ("speedJ", target_qd, acceleration, time_limit)

def test_robot_commander_stop(mock_robot_commander):
    """RobotCommander의 stop_motion 명령을 검증합니다."""
    mock_robot_commander.client.connect()
    mock_robot_commander.stop_motion()

    # RTDEControlClient의 stopJ 함수가 호출되었는지 확인
    assert mock_robot_commander.client.rtde_c.last_command[0] == "stopJ"

def test_invalid_input_handling(mock_robot_commander):
    """잘못된 입력값에 대한 예외 처리를 검증합니다."""
    mock_robot_commander.client.connect()

    # moveJ: 6개가 아닌 관절값 입력
    invalid_q = [0.1, 0.2, 0.3]
    mock_robot_commander.move_to_joint_position(invalid_q)
    # 명령이 실행되지 않았는지 확인 (last_command가 변경되지 않음)
    assert mock_robot_commander.client.rtde_c.last_command is None

    # moveL: 6개가 아닌 TCP pose 입력
    invalid_pose = [0.1, 0.2, 0.3]
    mock_robot_commander.move_to_linear_pose(invalid_pose)
    assert mock_robot_commander.client.rtde_c.last_command is None