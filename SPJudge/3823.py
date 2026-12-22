import re

def check(test_input: str, user_output: str):
    # 1. 테스트 케이스 파싱 (예: "8 6" -> a=8, b=6)
    user_output=user_output.rstrip()
    try:
        a_str, b_str = test_input.split()
        a, b = int(a_str), int(b_str)
    except Exception:
        return False, f"테스트 데이터 형식이 올바르지 않습니다: {test_input}"

    # 2. 공백 제거 및 기본 조건 검사 (괄호, 나누기 금지)
    expr = user_output.replace(" ", "")
    if "(" in expr or ")" in expr:
        return False, "괄호는 사용할 수 없습니다."
    if "/" in expr or "//" in expr or "%" in expr:
        return False, "나눗셈 부호(/, //, %)는 사용할 수 없습니다."
    
    # 허용된 문자: 숫자, +, -, *
    if not re.match(r"^[0-9+\-*]+$", expr):
        return False, "식에는 숫자와 +, -, * 연산자만 포함되어야 합니다."

    # 3. 피연산자와 연산자 분리 (토큰화)
    # 정수와 연산자를 순서대로 분리합니다. (예: "2+2*2" -> ['2', '+', '2', '*', '2'])
    tokens = re.split(r'([+\-*])', expr)
    tokens = [t for t in tokens if t] # 빈 문자열 제거
    
    # 첫 토큰이나 마지막 토큰이 연산자이거나, 연산자가 연속으로 나오는지 체크
    if tokens[0] in '+-*' or tokens[-1] in '+-*':
        return False, "올바른 수식 형태가 아닙니다. (연산자 위치 오류)"
    
    for i in range(len(tokens)):
        if i % 2 == 1 and tokens[i] not in '+-*':
            return False, "연산자가 올바르게 배치되지 않았습니다."
        if i % 2 == 0:
            if not tokens[i].isdigit(): # 피연산자가 정수인지 검사
                return False, "피연산자는 반드시 정수여야 합니다."

    # ----------------------------------------------------
    # 로봇 1 계산: 앞에서부터 순서대로 계산
    # ----------------------------------------------------
    try:
        r1_val = int(tokens[0])
        for i in range(1, len(tokens), 2):
            op = tokens[i]
            next_val = int(tokens[i+1])
            if op == '+': r1_val += next_val
            elif op == '-': r1_val -= next_val
            elif op == '*': r1_val *= next_val
    except Exception as e:
        return False, f"로봇 1 계산 중 오류 발생: {e}"

    # ----------------------------------------------------
    # 로봇 2 계산: 곱셈 먼저 계산 후, 덧셈/뺄셈 계산
    # ----------------------------------------------------
    try:
        # 1단계: 곱셈(*) 처리
        r2_tokens = []
        i = 0
        while i < len(tokens):
            if i % 2 == 0:
                curr_val = int(tokens[i])
                # 다음에 곱셈이 연속으로 나오면 계속 곱해줌
                while i + 1 < len(tokens) and tokens[i+1] == '*':
                    curr_val *= int(tokens[i+2])
                    i += 2
                r2_tokens.append(str(curr_val))
            else:
                r2_tokens.append(tokens[i])
            i += 1
            
        # 2단계: 남은 덧셈(+)과 뺄셈(-)을 순서대로 처리
        r2_val = int(r2_tokens[0])
        for i in range(1, len(r2_tokens), 2):
            op = r2_tokens[i]
            next_val = int(r2_tokens[i+1])
            if op == '+': r2_val += next_val
            elif op == '-': r2_val -= next_val
    except Exception as e:
        return False, f"로봇 2 계산 중 오류 발생: {e}"

    # 4. 결과 검증
    if r1_val != a:
        return False, f"로봇 1의 계산 결과가 {a}가 아니라 {r1_val}입니다."
    if r2_val != b:
        return False, f"로봇 2의 계산 결과가 {b}가 아니라 {r2_val}입니다."

    return True, f"정답입니다! (로봇1={r1_val}, 로봇2={r2_val})"