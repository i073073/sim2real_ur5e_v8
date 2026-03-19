# src/program_parser.py
import csv
from io import StringIO
from typing import List, Dict, Any

class ProgramParser:
    """
    로봇 공정 프로그램 파일을 파싱하여 웨이포인트 데이터를 추출하는 모듈.
    파일 형식: CSV (point_name, j1, j2, j3, j4, j5, j6)
    """

    def __init__(self):
        pass

    def parse_program_content(self, file_content: str) -> List[Dict[str, Any]]:
        """
        문자열 형태의 로봇 공정 프로그램 내용을 파싱합니다.
        :param file_content: 로봇 프로그램 파일의 문자열 내용.
        :return: 파싱된 웨이포인트 리스트. 각 웨이포인트는 딕셔너리 형태로 반환됩니다.
        """
        waypoints = []
        # StringIO를 사용하여 문자열을 파일처럼 처리
        csv_file = StringIO(file_content)
        reader = csv.reader(csv_file)

        for row in reader:
            # 주석 및 빈 줄 건너뛰기
            if not row or row[0].startswith('#'):
                continue

            # 데이터 파싱
            try:
                point_name = row[0].strip()
                joint_positions = [float(val.strip()) for val in row[1:]]

                # 관절 개수 유효성 검사 (UR5e는 6개 관절)
                if len(joint_positions) != 6:
                    print(f"Warning: Skipping point '{point_name}' due to invalid joint count ({len(joint_positions)}). Expected 6 joints.")
                    continue

                waypoints.append({
                    "name": point_name,
                    "joint_positions": joint_positions,
                    "classification": "Required" # 기본값 설정
                })
            except ValueError:
                print(f"Warning: Skipping row '{row}' due to invalid numeric format.")
                continue
            except Exception as e:
                print(f"Error parsing row '{row}': {e}")

        return waypoints

# --- 테스트 코드 ---
# if __name__ == "__main__":
#     mock_content = """
# # Robot Program Waypoints (Joint Positions in radians)
# # Format: point_name,j1,j2,j3,j4,j5,j6
# home,0.0,-1.57,1.57,-1.57,-1.57,0.0
# approach_object,0.1,-1.4,1.6,-1.6,-1.5,0.1
# pick_object,0.1,-1.3,1.7,-1.7,-1.5,0.1
# retract_object,0.1,-1.4,1.6,-1.6,-1.5,0.1
# move_to_dropoff,1.0,-1.0,1.0,-1.0,-1.0,0.0
# drop_object,1.0,-0.9,1.1,-1.1,-1.0,0.0
# retract_dropoff,1.0,-1.0,1.0,-1.0,-1.0,0.0
# """
#     parser = ProgramParser()
#     waypoints = parser.parse_program_content(mock_content)
#     for point in waypoints:
#         print(point)