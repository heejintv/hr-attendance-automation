import random
import pandas as pd
from datetime import datetime, timedelta

# 회사 근태 데이터 자동 생성 함수 
def generate_mock_attendance(num_records=50):
    departments = ['인재전략팀', '플랫폼개발팀', '게임운영1팀', 'QA팀', '경영지원팀']
    first_names = ['김', '이', '박', '최', '정', '강', '조', '윤', '장', '임']
    last_names = ['민수', '서연', '도현', '유진', '하은', '지우', '현우', '수빈', '준혁', '예은']
    
    records = []
    base_date = datetime.now().strftime("%Y-%m-%d")

    for i in range(1, num_records + 1):
        emp_id = f"NEX_{i:03d}"
        name = random.choice(first_names) + random.choice(last_names)
        dept = random.choice(departments)
        
        # 1. 출근 시간 시나리오 (정상 70%, 지각 20%, 미태그 10%)
        rand_in = random.random()
        if rand_in < 0.10:
            check_in = None  # 출근 미태그
        elif rand_in < 0.30:
            # 09:01 ~ 09:40 지각
            late_minute = random.randint(1, 40)
            check_in = (datetime.strptime("09:00", "%H:%M") + timedelta(minutes=late_minute)).strftime("%H:%M")
        else:
            # 08:30 ~ 09:00 정상 출근
            early_minute = random.randint(0, 30)
            check_in = (datetime.strptime("08:30", "%H:%M") + timedelta(minutes=early_minute)).strftime("%H:%M")

        # 2. 퇴근 시간 시나리오 (정상 65%, 야근 25%, 미태그 10%)
        rand_out = random.random()
        if rand_out < 0.10:
            check_out = None  # 퇴근 미태그
        elif rand_out < 0.35:
            # 19:00 ~ 22:30 연장 근무 (야근)
            ot_minute = random.randint(60, 270)
            check_out = (datetime.strptime("18:00", "%H:%M") + timedelta(minutes=ot_minute)).strftime("%H:%M")
        else:
            # 18:00 ~ 18:30 정상 퇴근
            normal_ot = random.randint(0, 30)
            check_out = (datetime.strptime("18:00", "%H:%M") + timedelta(minutes=normal_ot)).strftime("%H:%M")

        records.append({
            "emp_id": emp_id,
            "name": name,
            "department": dept,
            "date": base_date,
            "check_in": check_in,
            "check_out": check_out
        })

    df = pd.DataFrame(records)
    df.to_csv("data/raw_attendance.csv", index=False, encoding="utf-8-sig")
    print(f"✅ {num_records}건의 근태 데이터가 'data/raw_attendance.csv'에 생성되었습니다.")

if __name__ == "__main__":
    import os
    os.makedirs("data", exist_ok=True)
    generate_mock_attendance(50)