import random
import math

def generate_human_like_number():
    """사람이 생각하는 방식과 유사한 편향된 숫자를 생성합니다."""
    
    # 1. 벤포드의 법칙을 활용한 첫 번째 자릿수 생성 (1~9)
    # 사람이 임의로 숫자를 말할 때, 자연의 크기 분포를 따르는 경향이 있습니다.
    r = random.random()
    # P(d) = log10(1 + 1/d)
    cumulative_prob = 0
    first_digit = 9
    for d in range(1, 10):
        cumulative_prob += math.log10(1 + 1/d)
        if r < cumulative_prob:
            first_digit = d
            break

    # 2. 자릿수(길이) 결정 (자연스럽게 작은 수를 더 많이 떠올림)
    length = random.choices(
        population=[1, 2, 3, 4, 5], 
        weights=[50, 35, 10, 4, 1], # 1~2자릿수를 압도적으로 많이 떠올림
        k=1
    )[0]

    # 3. 전체 숫자 문자열 생성
    if length == 1:
        number_str = str(first_digit)
    else:
        # 첫 자릿수 뒤에 올 나머지 자릿수 생성 (0~9)
        remaining_digits = [str(random.randint(0, 9)) for _ in range(length - 1)]
        number_str = str(first_digit) + "".join(remaining_digits)

    final_number = int(number_str)

    # 4. 사람이 특정 숫자(예: 3, 7, 8)를 선호하거나 특정 숫자(예: 4)를 피하는 경향 반영
    if final_number % 10 in [3, 7]:  # 끝자리가 3이나 7인 경우, 20%의 확률로 다른 수로 약간 튐
        if random.random() < 0.20:
            # 선호하는 숫자를 약간 추가하거나 변형
            offset = random.choice([-1, 1, 2, -2])
            final_number = max(1, final_number + offset)

    return final_number

def check(test_input:str,user_output:str):
    l=[]
    for _ in range(10):l.append(generate_human_like_number())
    mean=sum(l)/10
    a=mean*2/3
    if 0.75*a<=int(user_output)<=1.25*a:return True,'OK'
    else:return False,f'평균의 2/3: {a}, 추측: {user_output}'
