from collections import Counter

MOD = 998244353


def check(test_input, user_output):
    """
    test_input  : 테스트케이스 입력 전문 (첫 줄 n, 둘째 줄 n개의 난수)
    user_output : 학생 프로그램의 표준 출력 전문
    return      : (ok, msg)
    """
    # ---- 입력 파싱 (신뢰할 수 있는 데이터로 가정) ----
    itok = test_input.split()
    n = int(itok[0])
    given = [int(v) for v in itok[1:1 + n]]
    if len(given) != n:
        return False, f"[내부 오류] 입력에 수가 {len(given)}개뿐입니다 (n={n})."
    target = Counter(given)

    # ---- 출력 파싱 ----
    tok = user_output.split()
    if not tok:
        return False, "출력이 비어 있습니다."
    if tok == ["-1"]:
        return False, "해가 없다고 출력했지만, 입력은 항상 해를 가집니다."
    if len(tok) != 3:
        return False, f"정수 3개를 기대했으나 토큰이 {len(tok)}개입니다: {' '.join(tok[:6])}"
    try:
        x0, a, c = (int(t) for t in tok)
    except ValueError:
        return False, f"정수가 아닌 값이 있습니다: {' '.join(tok)}"

    for name, v in (("X_0", x0), ("a", a), ("c", c)):
        if not (0 <= v < MOD):
            return False, f"{name} = {v} 가 범위 [0, {MOD - 1}] 를 벗어났습니다."

    # ---- 실제로 n개를 생성하며 멀티셋 포함 여부 확인 (O(n)) ----
    produced = Counter()
    x = x0
    for i in range(n):
        produced[x] += 1
        if produced[x] > target.get(x, 0):
            return False, (
                f"생성한 {i + 1}번째 항 {x} 가 입력 멀티셋에 없거나 개수를 초과합니다 "
                f"(X_0={x0}, a={a}, c={c})."
            )
        x = (a * x + c) % MOD

    # produced ⊆ target 이고 |produced| = |target| = n 이므로 두 멀티셋은 동일
    return True, "정답"