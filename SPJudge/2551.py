import random
from collections import Counter
import math

def generate_human_probabilities(max_num=40):
    """1부터 max_num까지 AI들이 숫자를 선택할 확률 가중치를 계산합니다."""
    numbers = list(range(1, max_num + 1))
    raw_weights = []
    
    for num in numbers:
        weight = math.exp(-num / 8.0) # 기본 내쉬 균형 베이스
        
        if num % 5 == 0:
            weight *= 0.6 # 5, 10의 배수 기피
        if num % 10 in [3, 7]:
            weight *= 1.3 # 끝자리 3, 7 선호
        if num in [1, 2]:
            weight *= 0.7 # 1, 2 공포심 반영
            
        raw_weights.append(weight)
    return numbers, raw_weights

def simulate_100_ai_choices(n_players=100):
    """100명의 AI가 독립적으로 숫자를 선택하여 리스트로 반환합니다."""
    max_number_bound = 100
    numbers, weights = generate_human_probabilities(max_number_bound)
    
    ai_choices = []
    for _ in range(n_players):
        player_type = random.random()
        if player_type < 0.80:
            chosen = random.choices(numbers, weights=weights, k=1)[0]
        else:
            chosen = random.randint(15, max_number_bound)
        ai_choices.append(chosen)
        
    return ai_choices

def check(test_input: str, user_output: str):
    """
    사용자의 입력(user_output)이 100명의 AI 선택을 이겼는지 판별합니다.
    test_input은 무시됩니다.
    """
    # 1. 입력된 문자열 숫자를 정수로 변환 (예외 처리 포함)
    try:
        user_num = int(user_output)
        if user_num <= 0 or user_num>100:
            return False, "100 이하의 자연수만 입력 가능합니다."
    except ValueError:
        return False, "올바른 숫자 형식이 아닙니다."

    # 2. 100명의 AI 숫자 생성 (테스트 재현을 위해 고정이 필요 없다면 호출 시마다 생성)
    # 실제 게임 흐름을 위해 check 함수 실행 시 AI들의 패를 돌립니다.
    ai_choices = simulate_100_ai_choices(100)
    print(sorted(ai_choices))
    # 3. 나와 AI들을 포함한 전체 게임판 생성
    total_game_choices = ai_choices + [user_num]
    
    # 4. 숫자별 등장 빈도 계산
    count_dict = Counter(total_game_choices)
    
    unique_numbers = [num for num, count in count_dict.items() if count == 1]
    winning_number = min(unique_numbers)
    # 5. 중복 여부 체크 (내가 낸 수가 2명 이상 냈는지 확인)
    if count_dict[user_num] > 1:
        return False, f"'{int(user_output)}'는 중복된 수임, {winning_number}을 적은 AI가 이겼음."
        
    # 6. 유일한 숫자들만 골라내어 최소값 찾기

    
    # 7. 내가 낸 수가 유일한 최소수인지 판별
    if user_num == winning_number:
        return True, "OK"
    else:
        return False, f"'{int(user_output)}'은(는) 유일한데 최소가 아님, {winning_number}을 적은 AI가 이겼음."
