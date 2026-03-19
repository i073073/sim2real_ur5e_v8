# src/main.py
import time
from genesis_simulator import GenesisSimulator

def main():
    """
    Genesis 시뮬레이터 메인 실행 함수.
    관절값 입력 인터페이스를 통해 로봇을 제어하고 궤적을 시각화합니다.
    """
    # 1. 시뮬레이터 초기화
    config_path = "config/ur5e_config.yaml"
    simulator = GenesisSimulator(config_path)

    print("--- Genesis UR5e Sim2Real Simulator Initialized ---")
    print(f"TCP Offset (z-axis): {simulator.tcp_offset[2] * 1000} mm")
    print("Initial joint positions: [0.0, -1.57, 1.57, -1.57, -1.57, 0.0]")
    print("Enter joint values (6 values in radians) or 'exit' to quit.")

    # 2. 시뮬레이션 루프
    while True:
        # 3. 관절값 입력 인터페이스 (CLI)
        try:
            user_input = input("Enter joint positions (e.g., 0.1 -1.5 1.6 -1.5 -1.5 0.1): ")
            if user_input.lower() == 'exit':
                break

            # 입력값 파싱 및 유효성 검사
            joint_values = [float(val) for val in user_input.split()]
            if len(joint_values) != 6:
                print("Invalid input. Please enter exactly 6 joint values.")
                continue

            # 4. 로봇 제어 및 시뮬레이션 스텝
            simulator.set_joint_positions(joint_values)
            for _ in range(100): # 100 스텝 동안 시뮬레이션 진행 (1초)
                simulator.step_simulation()
                simulator.render_point_trail() # 궤적 렌더링

        except ValueError:
            print("Invalid format. Please enter numbers separated by spaces.")
        except Exception as e:
            print(f"An error occurred: {e}")

    # 5. 시뮬레이터 종료
    simulator.disconnect()
    print("Simulator disconnected.")

if __name__ == "__main__":
    main()