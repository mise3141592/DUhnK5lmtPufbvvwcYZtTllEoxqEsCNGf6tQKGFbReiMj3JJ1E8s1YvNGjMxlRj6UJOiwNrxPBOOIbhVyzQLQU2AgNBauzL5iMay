import random
from datetime import datetime

def check(test_input: str, user_output: str):
    # 1. 오늘 날짜를 기준으로 시드(Seed) 생성 (예: 20260518)
    today_str = datetime.now().strftime("%Y%m%d")
    eee=int(today_str)
    today_seed = (pow(3,eee,998244353)*3141592653589793)%998244353
    
    # 2. 로또 번호 생성 (시드를 고정하여 오늘 하루 동안은 같은 번호가 나옴)
    random.seed(today_seed)
    # 1~45 중 6개를 중복 없이 추첨한 뒤, 오름차순 정렬
    winning_numbers = sorted(random.sample(range(1, 46), 6))
    

    
    # 3. 사용자 입력 값 파싱 ("5 12 17 24 26 43" -> [5, 12, 17, 24, 26, 43])
    try:
        user_numbers = list(map(int, user_output.split()))
    except ValueError:
        return False, "올바른 형식의 숫자를 입력해주세요."
    
    if len(user_numbers) != 6:
        return False, "6개의 숫자를 입력해야 합니다."
    if len(set(user_numbers)) != 6: return False, "숫자가 중복되면 안 됩니다."
    if min(user_numbers)<1 or max(user_numbers)>45: return False, "1 이상 45 이하의 정수만 입력해 주세요."
    # 4. 일치하는 번호 개수 계산
    matched_count = len(set(winning_numbers) & set(user_numbers))
     
    # 5. 등수 판정 및 결과 반환
    if matched_count == 6:
        return True, 'OK'
    elif matched_count == 5:
        return False, '3등 당첨'
    elif matched_count == 4:
        return False, '4등 당첨'
    elif matched_count == 3:
        return False, '5등 당첨'
    else:
        return False, '낙첨'
#print(check('','3 4 11 24 26 30'))
