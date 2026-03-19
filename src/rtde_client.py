# src/rtde_client.py
import rtde_control
import rtde_receive
import time
import threading
import csv
import os
from typing import List, Dict, Any

# RTDE 통신을 위한 데이터 구조 정의 (입력/출력 레시피)
# UR5e 로봇의 관절 위치, 속도, TCP 위치 등을 수신하고,
# 제어 명령을 전송하기 위한 레시피를 설정합니다.

# 출력 레시피 (로봇 -> 클라이언트)
OUTPUT_RECIPE = [
    "actual_q",         # 관절 위치 (radians)
    "actual_qd",        # 관절 속도 (rad/s)
    "actual_TCP_pose",  # TCP 위치 및 방향 (x, y, z, rx, ry, rz)
    "robot_mode",       # 로봇 모드 (e.g., RUNNING, IDLE)
    "safety_mode"       # 안전 모드
]

# 입력 레시피 (클라이언트 -> 로봇)
INPUT_RECIPE = [
    "speed_slider_mask", # 속도 슬라이더 마스크 (제어 모드 전환용)
    "input_bit_register_0" # 비트 레지스터 (예: 명령 실행 플래그)
]

class RTDEClient:
    """
    UR5e 로봇과의 RTDE 통신을 관리하는 클라이언트 클래스.
    실시간 상태 수신, 제어 명령 전송, 10Hz 관절값 로깅 기능을 포함합니다.
    """

    def __init__(self, ip_address: str, port: int, logging_config: Dict[str, Any]):
        self.ip_address = ip_address
        self.port = port
        self.logging_config = logging_config

        self.rtde_r = None # RTDE Receive client
        self.rtde_c = None # RTDE Control client

        self.is_connected = False
        self.is_logging = False
        self.state_data = {} # 최신 로봇 상태 데이터 저장 딕셔너리

        self.logging_thread = None
        self.data_lock = threading.Lock()

    def connect(self) -> bool:
        """RTDE 클라이언트를 로봇에 연결합니다."""
        try:
            print(f"Connecting to UR5e at {self.ip_address}:{self.port}...")
            self.rtde_r = rtde_receive.RTDEReceiveClient(self.ip_address, self.port)
            self.rtde_c = rtde_control.RTDEControlClient(self.ip_address, self.port)

            if not self.rtde_r.connect():
                print("Failed to connect to RTDE Receive client.")
                return False
            if not self.rtde_c.connect():
                print("Failed to connect to RTDE Control client.")
                return False

            # 데이터 수신 레시피 설정
            self.rtde_r.send_output_setup(OUTPUT_RECIPE)
            self.rtde_r.start_synchronization()

            self.is_connected = True
            print("RTDE connection established successfully.")
            return True

        except Exception as e:
            print(f"Connection error: {e}")
            self.is_connected = False
            return False

    def disconnect(self):
        """RTDE 클라이언트 연결을 종료합니다."""
        if self.is_connected:
            self.stop_logging()
            self.rtde_r.disconnect()
            self.rtde_c.disconnect()
            self.is_connected = False
            print("RTDE connection disconnected.")

    def get_current_state(self) -> Dict[str, Any]:
        """최신 로봇 상태 데이터를 반환합니다."""
        with self.data_lock:
            return self.state_data.copy()

    def start_data_exchange(self):
        """실시간 데이터 수신을 시작하고 로깅 스레드를 시작합니다."""
        if not self.is_connected:
            print("Not connected. Please connect first.")
            return

        # 데이터 수신 스레드 시작 (RTDE는 기본적으로 125Hz로 데이터 전송)
        self.data_exchange_thread = threading.Thread(target=self._data_exchange_loop)
        self.data_exchange_thread.daemon = True
        self.data_exchange_thread.start()

        # 10Hz 로깅 스레드 시작
        if self.logging_config['enabled']:
            self.start_logging()

    def _data_exchange_loop(self):
        """RTDE 데이터 수신 루프."""
        while self.is_connected:
            try:
                state = self.rtde_r.get_all_data()
                if state:
                    with self.data_lock:
                        self.state_data = state
            except Exception as e:
                print(f"Data exchange error: {e}")
                break

    def start_logging(self):
        """10Hz 관절값 로깅 스레드를 시작합니다."""
        if self.is_logging:
            return

        self.is_logging = True
        self.logging_thread = threading.Thread(target=self._logging_loop)
        self.logging_thread.daemon = True
        self.logging_thread.start()
        print(f"Started logging at {self.logging_config['frequency_hz']}Hz to {self.logging_config['file_path']}")

    def stop_logging(self):
        """로깅 스레드를 중지합니다."""
        self.is_logging = False
        if self.logging_thread and self.logging_thread.is_alive():
            self.logging_thread.join()
        print("Logging stopped.")

    def _logging_loop(self):
        """10Hz 로깅 루프."""
        log_file = self.logging_config['file_path']
        log_interval = 1.0 / self.logging_config['frequency_hz']

        # CSV 파일 헤더 작성
        header = ["timestamp"] + OUTPUT_RECIPE
        with open(log_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(header)

        while self.is_logging:
            start_time = time.time()
            state = self.get_current_state()

            if state:
                # 관절값 추출 및 로깅
                row = [time.time()] + [state.get(key, None) for key in OUTPUT_RECIPE]
                with open(log_file, 'a', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(row)

            # 주기 맞추기
            elapsed_time = time.time() - start_time
            sleep_time = log_interval - elapsed_time
            if sleep_time > 0:
                time.sleep(sleep_time)

    # --- RTDE 제어 명령 래퍼 함수 ---
    # 이 함수들은 RobotCommander 클래스에서 사용됩니다.
    def moveJ(self, q: List[float], speed: float = 1.05, acceleration: float = 1.4):
        """관절 공간 이동 (Joint Space Move)"""
        if self.is_connected:
            print(f"Executing moveJ to {q} with speed={speed}, acceleration={acceleration}")
            self.rtde_c.moveJ(q, speed, acceleration)

    def moveL(self, pose: List[float], speed: float = 0.25, acceleration: float = 1.2):
        """선형 공간 이동 (Linear Space Move)"""
        if self.is_connected:
            print(f"Executing moveL to {pose} with speed={speed}, acceleration={acceleration}")
            self.rtde_c.moveL(pose, speed, acceleration)

    def speedJ(self, qd: List[float], acceleration: float = 1.4, time_limit: float = 1.0):
        """관절 속도 제어 (Joint Velocity Control)"""
        if self.is_connected:
            print(f"Executing speedJ with velocities {qd} for {time_limit} seconds")
            self.rtde_c.speedJ(qd, acceleration, time_limit)

    def stop_robot(self):
        """로봇 동작을 정지합니다."""
        if self.is_connected:
            print("Stopping robot motion.")
            self.rtde_c.stopJ(1.0) # 가속도 1.0으로 정지