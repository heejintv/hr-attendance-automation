import pandas as pd
from datetime import datetime

def process_attendance(file_path: str) -> pd.DataFrame:
    df = pd.read_csv(file_path)

    # 1. 미태그(결측치) 여부 확인
    df['missing_check_in'] = df['check_in'].isna()
    df['missing_check_out'] = df['check_out'].isna()
    df['has_missing_tag'] = df['missing_check_in'] | df['missing_check_out']

    # 2. 지각 여부 및 지각 시간(분) 계산 (기준: 09:00)
    def calc_late(check_in_str):
        if pd.isna(check_in_str):
            return False, 0
        t = datetime.strptime(check_in_str, "%H:%M").time()
        std = datetime.strptime("09:00", "%H:%M").time()
        if t > std:
            diff_min = (datetime.combine(datetime.today(), t) - datetime.combine(datetime.today(), std)).seconds // 60
            return True, diff_min
        return False, 0

    late_results = df['check_in'].apply(calc_late)
    df['is_late'] = [r[0] for r in late_results]
    df['late_minutes'] = [r[1] for r in late_results]

    # 3. 연장근무 여부 및 연장 시간(분) 계산 (기준: 18:00, 2시간 이상 야근 여부)
    def calc_overtime(check_out_str):
        if pd.isna(check_out_str):
            return False, 0
        t = datetime.strptime(check_out_str, "%H:%M").time()
        std = datetime.strptime("18:00", "%H:%M").time()
        if t > std:
            diff_min = (datetime.combine(datetime.today(), t) - datetime.combine(datetime.today(), std)).seconds // 60
            return diff_min >= 120, diff_min  # 2시간(120분) 이상 연장근무 시 True
        return False, 0

    overtime_results = df['check_out'].apply(calc_overtime)
    df['is_overtime'] = [r[0] for r in overtime_results]
    df['overtime_minutes'] = [r[1] for r in overtime_results]

    return df

def extract_anomalies(df: pd.DataFrame) -> dict:
    return {
        "missing": df[df['has_missing_tag']],
        "late": df[df['is_late']],
        "overtime": df[df['is_overtime']]
    }