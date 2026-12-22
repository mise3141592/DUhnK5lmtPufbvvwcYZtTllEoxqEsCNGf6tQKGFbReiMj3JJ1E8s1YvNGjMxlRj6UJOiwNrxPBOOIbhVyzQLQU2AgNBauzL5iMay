import math
from functools import reduce

def check(test_input: str, user_output: str) -> tuple[bool, str]:
    # 1. 입력 데이터 파싱
    in_tokens = test_input.split()
    if not in_tokens:
        return False, "Judge Error: Empty test input."
    
    try:
        n = int(in_tokens[0])
        m = int(in_tokens[1])
        a = [int(x) for x in in_tokens[2:2+n]]
    except ValueError:
        return False, "Judge Error: Invalid input format."

    # 2. 수학적 도달 가능성 검증 (확장 베주 항등식)
    is_possible = False
    if n > 0:
        total_gcd = reduce(math.gcd, a)
        max_capacity = max(a)
        # m이 총 gcd의 배수이고, 가장 큰 물통의 용량보다 작거나 같아야 가능
        if m % total_gcd == 0 and m <= max_capacity:
            is_possible = True

    # 3. 사용자 출력 파싱 및 초기화
    out_lines = [line.strip() for line in user_output.strip().split('\n') if line.strip()]
    if not out_lines:
        return False, "Wrong Answer: User output is empty."

    # 불가능한 경우 처리
    if not is_possible:
        if out_lines[0] == "-1":
            return True, "Correct: Correctly identified as impossible (-1)."
        else:
            return False, "Wrong Answer: Expected -1 (impossible), but got operations."

    # 가능한 경우인데 -1을 출력한 경우
    if out_lines[0] == "-1":
        return False, "Wrong Answer: Solution exists, but output is -1."

    # 4. 시뮬레이션 상태 변수 설정
    water = [0] * n  # 0-based indexing 사용 (사용자 입력은 1-based)
    get_called = False

    # 5. 조작열 검증 및 실행
    for line_num, line in enumerate(out_lines):
        tokens = line.split()
        cmd = tokens[0]

        try:
            if cmd == "Fill":
                if len(tokens) != 2: 
                    return False, f"Presentation Error at line {line_num+1}: Invalid Fill syntax."
                i = int(tokens[1])
                if not (1 <= i <= n): 
                    return False, f"Wrong Answer at line {line_num+1}: Index out of bounds ({i})."
                water[i-1] = a[i-1]

            elif cmd == "Empty":
                if len(tokens) != 2: 
                    return False, f"Presentation Error at line {line_num+1}: Invalid Empty syntax."
                i = int(tokens[1])
                if not (1 <= i <= n): 
                    return False, f"Wrong Answer at line {line_num+1}: Index out of bounds ({i})."
                water[i-1] = 0

            elif cmd == "Pour":
                if len(tokens) != 3: 
                    return False, f"Presentation Error at line {line_num+1}: Invalid Pour syntax."
                i, j = int(tokens[1]), int(tokens[2])
                if not (1 <= i <= n and 1 <= j <= n): 
                    return False, f"Wrong Answer at line {line_num+1}: Index out of bounds ({i}, {j})."
                if i == j: 
                    return False, f"Wrong Answer at line {line_num+1}: Cannot pour into the same jug."
                
                # 붓기 로직: 내 물의 양과 상대방의 빈 공간 중 더 작은 값만큼 이동
                amount = min(water[i-1], a[j-1] - water[j-1])
                water[i-1] -= amount
                water[j-1] += amount

            elif cmd == "Get":
                if len(tokens) != 2: 
                    return False, f"Presentation Error at line {line_num+1}: Invalid Get syntax."
                i = int(tokens[1])
                if not (1 <= i <= n): 
                    return False, f"Wrong Answer at line {line_num+1}: Index out of bounds ({i})."
                
                # 물의 양 검증
                if water[i-1] == m:
                    get_called = True
                    if line_num != len(out_lines) - 1:
                        return False, "Presentation Error: 'Get' must be the strictly last operation."
                    return True, "Correct: Successfully obtained the target water amount."
                else:
                    return False, f"Wrong Answer at line {line_num+1}: Jug {i} contains {water[i-1]}L, expected {m}L."
            
            else:
                return False, f"Presentation Error at line {line_num+1}: Unknown command '{cmd}'."

        except ValueError:
            return False, f"Presentation Error at line {line_num+1}: Invalid integer argument."

    # 6. 종료 검증
    if not get_called:
        return False, "Wrong Answer: Reached end of output without 'Get' command."

    return False, "Judge Error: Unexpected state."