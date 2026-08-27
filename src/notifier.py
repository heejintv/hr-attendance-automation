import json
import requests
from datetime import datetime

def send_slack_summary(webhook_url: str, summary_data: dict):
    # 건수 산출
    missing_count = len(summary_data['missing'])
    late_count = len(summary_data['late'])
    overtime_count = len(summary_data['overtime'])
    total_anomalies = missing_count + late_count + overtime_count

    # 현재 날짜 문자열 포맷팅
    today_str = datetime.now().strftime("%Y-%m-%d")

    # Webhook 미설정 시 콘솔 출력 방어 로직
    if not webhook_url or webhook_url == "YOUR_SLACK_WEBHOOK_URL":
        print("[Notice] Webhook URL이 설정되지 않아 콘솔 출력으로 대체합니다.")
        print(json.dumps({
            "missing_count": missing_count,
            "late_count": late_count,
            "overtime_count": overtime_count
        }, indent=2, ensure_ascii=False))
        return

    # Slack Block Kit 페이로드 구성
    payload = {
        "blocks": [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": "📢 [HR 인재전략팀] 일일 근태 이상치 모니터링 리포트",
                    "emoji": True
                }
            },
            {
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": f"📅 *기준 일자:* {today_str} | ⏱️ *자동 집계 완료*"
                    }
                ]
            },
            {
                "type": "divider"
            },
            {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*⚠️ 출퇴근 미태그:*\n`{missing_count}건` (사후 소명 필요)"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*⏰ 지각 발생:*\n`{late_count}건` (09:00 이후 출근)"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*🔥 장시간 연장근로:*\n`{overtime_count}건` (2시간 이상 야근)"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*📊 총 점검 대상:*\n`{total_anomalies}건`"
                    }
                ]
            },
            {
                "type": "divider"
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "📁 *상세 분석 엑셀 리포트*가 사내 저장소에 정상 생성되었습니다.\n이상치 대상자는 사내 인사 규정에 따라 소명 처리를 진행해 주시기 바랍니다."
                }
            }
        ]
    }

    try:
        response = requests.post(
            webhook_url,
            data=json.dumps(payload),
            headers={'Content-Type': 'application/json'}
        )
        if response.status_code == 200:
            print("🚀 슬랙 Block Kit 카드 알림 발송 완료!")
        else:
            print(f"⚠️ 슬랙 발송 실패 (상태코드: {response.status_code}): {response.text}")
    except Exception as e:
        print(f"⚠️ 슬랙 발송 중 오류 발생: {e}")