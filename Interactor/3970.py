import requests,sys
import json

# 1. API 키 및 설정 값 정의
API_KEY = "AIzaSyCig-_6QEOSCcsjicNZu0-7_tbVnIIsxxY"  # 발급받은 API 키 입력
MODEL = "gemini-3.1-flash-lite"      # 사용할 모델명

# 2. REST API 엔드포인트 URL 주소
url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"

# 3. 요청 헤더 및 데이터(Body) 구성
headers = {
    "Content-Type": "application/json"
}



for i in range(1):
    user_output=sys.stdin.read()
    if user_output.rstrip()=='AC':sys.exit(0)
    prompt=user_output
    data = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        # 앞서 질문하셨던 매개변수(generationConfig)도 여기에 직접 추가합니다.
        "generationConfig": {
            "temperature": 0.6,        # 낮을수록 일관되고 사실적인 답변
            "maxOutputTokens": 1000    # 문장이 중간에 끊기지 않도록 넉넉하게 설정
        }
    }
    response = requests.post(url, headers=headers, data=json.dumps(data))

    # 5. 결과 파싱 및 출력
    if response.status_code == 200:
        result = response.json()
        reply_text = result['candidates'][0]['content']['parts'][0]['text']
        print(reply_text,file=sys.stderr)
    else:
        print(f'에러발생: {response.status_code}',file=sys.stderr)
sys.exit(1)