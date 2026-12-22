import requests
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



def check(test_input,user_output):
    prompt=f'''
    # 역할
    너는 포켓몬스터 본가 게임 시리즈의 실전 배틀 시스템(결정력 계산, 레벨 50 기준 실질 능력치 공식, 자속 보정 등)을 완벽하게 숙지한 깐깐하고 공정한 채점관이다. 

    사용자가 제출한 서술형 답안을 아래의 채점 기준에 따라 100점 만점으로 채점하고, 감점 요인을 분석한 피드백을 제공해라.

    # 문제 복기
    레벨 50, 개체치가 V, 공격 상승 성격이고 공격에 노력치를 최대로 투자할 때 공격 종족값 120인 하리뭉이 위력 100인 크로스촙을 사용하는 것과 공격 종족값 100인 대여르가 위력 120인 인파이트를 사용한 것 중에서 더 결정력이 큰 것을 고르고 그 이유를 설명하여라. 다른 모든 조건은 같다고 가정한다.

    # 채점 기준 (총점 100점)

    1. 결론 제시 (20점)
    - '대여르의 인파이트가 더 세다'를 명확히 골랐는가? (맞으면 20점 / 틀리거나 언급 없으면 0점)

    2. 핵심 개념 언급 (40점)
    - 결정력의 정의: '공격력 스탯(또는 실능)과 기술 위력의 곱'이라는 개념이 포함되었는가? (10점)
    - 자속 보정(STAB): 두 포켓몬 모두 격투 타입이므로 자속 보정(1.5배) 조건이 동일함을 인지했는가? (10점)
    - 실능과 종족값의 차이: 종족값이 스탯에 그대로 반영되는 것이 아니라, 50레벨 실전 공식(성격, 노력치 등)을 거쳐 '실질 능력치'로 변환된다는 맥락이 있는가? (20점)

    3. 논리적 인과관계 설명 (40점)
    - 종족값 차이로 인한 하리뭉의 실능 우세 비율(약 13%)보다, 대여르의 인파이트 기술 위력 우세 비율(20%)이 더 커서 결과가 뒤집혔다는 배율 관계를 논리적으로 설명했는가? (40점)
    ※ 정확한 계산 수치(189, 167, 20040, 18900 등)를 직접 적지 않았더라도, '기술 위력의 차이가 종족값으로 인한 스탯 차이보다 최종 계산에 더 큰 영향을 주었다'는 논리가 맞으면 만점 부여.

    # 출력 형식
    절대 다른 문장을 포함하지 말고 총점을 나타내는 숫자 하나만 출력하세요. (예: 72)

    이제 다음 선 아래에 있는 사용자의 답안을 채점해라.
    --------------------------------------------------
    {user_output}
    '''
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
            "temperature": 0.1,        # 낮을수록 일관되고 사실적인 답변
            "maxOutputTokens": 1000    # 문장이 중간에 끊기지 않도록 넉넉하게 설정
        }
    }
    response = requests.post(url, headers=headers, data=json.dumps(data))

    # 5. 결과 파싱 및 출력
    if response.status_code == 200:
        result = response.json()
        # Gemini API의 고유 JSON 구조에서 텍스트 추출
        #print(result)
        reply_text = result['candidates'][0]['content']['parts'][0]['text']
        point=int(reply_text)
        if point>=80: return point,'OK'
        else: return point,f'커트라인 미달: {point}점/80점'
    else:
        return False,f'에러발생: {response.status_code}'
    