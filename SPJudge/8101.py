# Codeforces 2261 F1 / F2 - Plegma II: Ask Me Any Cell 스페셜 저지
#
# F1과 F2는 입력(n 하나)이 같지만 허용 0 개수 k가 다르고,
# n=3, n=20은 두 문제에 모두 나오므로 입력만으로는 어느 문제인지 알 수 없다.
#
# PROBLEM = None (기본, 자동 판별):
#   - n이 3, 20이 아니면 F2 (F1에는 n=3, 20만 있음)
#   - n이 3 또는 20이면 정답 출력(expected_output)의 격자 중 0이 4개 이상인
#     격자가 있으면 F1, 없으면 F2로 판단한다.
#     → F1 정답 출력은 반드시 0을 4개 이상 쓰는 격자를 포함해야 한다
#       (F2 풀이를 F1 정답으로 넣으면 F1이 F2 기준(k=3)으로 채점된다).
# PROBLEM = "F1" / "F2": 판별 없이 해당 문제 기준으로 고정.

PROBLEM = 'F1'

ACTIONS = set("UDLR")


def _max_zeros(n, output):
    """출력의 격자 부분에서 격자 하나당 0 개수의 최댓값."""
    tok = output.split()
    best = 0
    for g in range(n * n):
        rows = tok[g * n:(g + 1) * n]
        if len(rows) < n:
            break
        best = max(best, sum(row.count('0') for row in rows))
    return best


def detect_problem(n, expected_output):
    if PROBLEM is not None:
        return PROBLEM
    if n not in (3, 20):
        return "F2"
    if expected_output is None:
        raise ValueError("n=3/20에서 F1/F2 자동 판별에는 정답 출력이 필요합니다 "
                         "(3번째 인자를 넘기거나 PROBLEM을 지정하세요)")
    return "F1" if _max_zeros(n, expected_output) > 3 else "F2"


def allowed_zeros(n, problem):
    if problem == "F1":
        table = {3: 9, 20: 24}
        if n not in table:
            raise ValueError(f"F1에 없는 n={n}")
        return table[n]
    if problem == "F2":
        # f(n) = 3 (n >= 3), 에디토리얼에서 증명됨
        if not (n == 3 or 10 <= n <= 40):
            raise ValueError(f"F2에 없는 n={n}")
        return 3
    raise ValueError(f"알 수 없는 PROBLEM 값: {problem}")


def _simulate(n, grid, act):
    """grid: 0/1 정수 리스트의 리스트. 성공 시 (True, (x, y)), 실패 시 (False, 사유)."""
    # 2차원 누적 합 P[i][j] = (1..i, 1..j) 합
    P = [[0] * (n + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        row = grid[i - 1]
        prev = P[i - 1]
        cur = P[i]
        s = 0
        for j in range(1, n + 1):
            s += row[j - 1]
            cur[j] = prev[j] + s

    x0, y0, x1, y1 = 1, 1, n, n
    for step in range(1, 2 * n - 1):
        S = P[x1][y1] - P[x0 - 1][y1] - P[x1][y0 - 1] + P[x0 - 1][y0 - 1]
        a = act[S]
        if a == 'U':
            x0 += 1
        elif a == 'D':
            x1 -= 1
        elif a == 'L':
            y0 += 1
        else:
            y1 -= 1
        if x0 > x1 or y0 > y1:
            return False, f"{step}번째 결정(S={S}, 행동 {a})에서 부분 격자가 비었습니다"
    return True, (x0, y0)


def check(test_input, user_output, expected_output=None):
    try:
        n = int(test_input.split()[0])
        k = allowed_zeros(n, detect_problem(n, expected_output))
    except (IndexError, ValueError) as e:
        return False, f"입력/설정 오류: {e}"

    tok = user_output.split()
    need = n * n * n + 1
    if len(tok) < need:
        return False, f"출력 토큰이 부족합니다 ({len(tok)}개, 필요 {need}개)"
    if len(tok) > need:
        return False, f"불필요한 출력이 있습니다 ({len(tok)}개, 필요 {need}개)"

    # ----- Phase 2: 행동 문자열 -----
    act = tok[-1]
    if len(act) != n * n + 1:
        return False, f"행동 문자열 길이가 {len(act)}입니다 (필요 {n * n + 1})"
    bad = set(act) - ACTIONS
    if bad:
        return False, f"행동 문자열에 허용되지 않는 문자 {sorted(bad)}가 있습니다"

    # ----- Phase 1: n^2개 격자 -----
    p = 0
    for idx in range(n * n):
        r, c = idx // n + 1, idx % n + 1
        grid = []
        zeros = 0
        for i in range(n):
            line = tok[p]; p += 1
            if len(line) != n or set(line) - {'0', '1'}:
                return False, (f"목표 ({r}, {c})의 격자 {i + 1}번째 줄 '{line[:50]}'이(가) "
                               f"길이 {n}의 0/1 문자열이 아닙니다")
            row = [1 if ch == '1' else 0 for ch in line]
            zeros += n - sum(row)
            grid.append(row)
        if zeros > k:
            return False, f"목표 ({r}, {c})의 격자에 0이 {zeros}개입니다 (최대 {k}개)"
        ok, res = _simulate(n, grid, act)
        if not ok:
            return False, f"목표 ({r}, {c}): {res}"
        if res != (r, c):
            return False, f"목표 ({r}, {c})인데 Circuity가 ({res[0]}, {res[1]})에 도착했습니다"

    return True, "OK"