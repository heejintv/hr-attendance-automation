import pandas as pd
from datetime import datetime, time

STANDARD_CHECK_IN = time(9, 0)
STANDARD_CHECK_OUT = time(18, 0)

# 근태 정제 및 이상치 탐지 로직
def process_attendance(file_path: str):
    df = pd.read_csv(file_path)
    
    # 1. 누락 데이터(미태그) 감지
    df['missing_check_in'] = df['check_in'].isna()
    df['missing_check_out'] = df['check_out'].isna()
    
    # 2. 지각 여부 및 지각 시간(분) 계산
    def calculate_late(row):
        if pd.isna(row['check_in']):
            return False, 0
        t = datetime.strptime(row['check_in'], "%H:%M").time()
        if t > STANDARD_CHECK_IN:
            delta = (datetime.combine(datetime.today(), t) - 
                     datetime.combine(datetime.today(), STANDARD_CHECK_IN)).seconds // 60
            return True, delta
        return False, 0

    late_results = df.apply(calculate_late, axis=1)
    df['is_late'] = [r[0] for r in late_results]
    df['late_minutes'] = [r[1] for r in late_results]

    # 3. 초과 근무 시간(분) 계산 (18:00 이후 근무)
    def calculate_overtime(row):
        if pd.isna(row['check_out']):
            return 0
        t = datetime.strptime(row['check_out'], "%H:%M").time()
        if t > STANDARD_CHECK_OUT:
            delta = (datetime.combine(datetime.today(), t) - 
                     datetime.combine(datetime.today(), STANDARD_CHECK_OUT)).seconds // 60
            return delta
        return 0

    df['overtime_minutes'] = df.apply(calculate_overtime, axis=1)
    
    return df

def extract_anomalies(df: pd.DataFrame):
    """인사팀 조치가 필요한 대상자 필터링"""
    missing_records = df[df['missing_check_in'] | df['missing_check_out']]
    late_records = df[df['is_late']]
    overtime_records = df[df['overtime_minutes'] >= 120]  # 2시간 이상 야근
    
    return {
        "missing": missing_records,
        "late": late_records,
        "overtime": overtime_records
    }