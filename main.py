import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

from src.processor import process_attendance, extract_anomalies
from src.notifier import send_slack_summary

DATA_PATH = "data/raw_attendance.csv"
OUTPUT_REPORT = "data/processed_attendance_report.xlsx"
SLACK_WEBHOOK_URL = os.environ.get("SLACK_WEBHOOK_URL", "YOUR_SLACK_WEBHOOK_URL")

def main():
    print("▶ 1. 근태 원천 데이터 수집 및 정제 중...")
    processed_df = process_attendance(DATA_PATH)
    
    print("▶ 2. 인사 관리 이상치(미체크, 지각, 장시간 근무) 분석 중...")
    anomalies = extract_anomalies(processed_df)
    
    print("▶ 3. 정제 결과 엑셀 리포트 자동 저장...")
    processed_df.to_excel(OUTPUT_REPORT, index=False)
    
    print("▶ 4. HR 담당자 알림 발송...")
    send_slack_summary(SLACK_WEBHOOK_URL, anomalies)
    print(f"✅ 파이프라인 정상 종료! 결과 파일: {OUTPUT_REPORT}")

if __name__ == "__main__":
    main()