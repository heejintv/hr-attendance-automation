import json
import requests

def send_slack_summary(webhook_url: str, summary_data: dict):
    console_summary = {
        "missing_count": len(summary_data['missing']),
        "late_count": len(summary_data['late']),
        "overtime_count": len(summary_data['overtime'])
    }

    if not webhook_url or webhook_url == "YOUR_SLACK_WEBHOOK_URL":
        print("[Notice] Webhook URL이 설정되지 않아 콘솔 출력으로 대체합니다.")
        print(json.dumps(console_summary, indent=2, ensure_ascii=False))
        return

    # 슬랙 전송 메시지 구성
    text_msg = (
        f"📢 *[HR 인재전략팀] 일일 근태 이상치 및 모니터링 리포트*\n\n"
        f"• *출퇴근 미태그 대상자:* {console_summary['missing_count']}명\n"
        f"• *지각 대상자:* {console_summary['late_count']}명\n"
        f"• *연장근무(2시간 이상) 대상자:* {console_summary['overtime_count']}명\n\n"
        f"👉 세부 리포트 파일은 사내 HR 저장소에 자동 저장되었습니다."
    )

    payload = {"text": text_msg}
    
    try:
        response = requests.post(
            webhook_url, 
            data=json.dumps(payload), 
            headers={'Content-Type': 'application/json'}
        )
        if response.status_code == 200:
            print("🚀 슬랙 알림 발송 완료!")
        else:
            print(f"⚠️ 슬랙 발송 실패 (상태코드: {response.status_code}): {response.text}")
    except Exception as e:
        print(f"⚠️ 슬랙 발송 중 오류 발생: {e}")