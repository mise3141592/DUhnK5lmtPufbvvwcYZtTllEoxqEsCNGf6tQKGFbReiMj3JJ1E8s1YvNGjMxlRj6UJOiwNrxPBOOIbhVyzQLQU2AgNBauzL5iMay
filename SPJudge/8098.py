import random

_MASK = (1 << 64) - 1


def _tokens(s):
    return s.split()


def _parse_int(tok, name):
    try:
        return int(tok)
    except (TypeError, ValueError):
        raise ValueError(f"{name}: 정수가 아닌 토큰 '{tok}'")


def _all_distinct(n, intervals):
    """구간 집합으로 1..n 각 칸의 리포트가 서로 다른지 판정.
    칸 i의 리포트 = i를 덮는 구간들의 집합.
    각 구간에 128비트 난수를 부여하고 차분 XOR로 칸별 해시를 만든다.
    같은 집합 -> 같은 해시(항상), 다른 집합 -> 같은 해시일 확률 2^-128."""
    rng = random.SystemRandom()
    d1 = [0] * (n + 2)
    d2 = [0] * (n + 2)
    for l, r in intervals:
        x = rng.getrandbits(64)
        y = rng.getrandbits(64)
        d1[l] ^= x
        d1[r + 1] ^= x
        d2[l] ^= y
        d2[r + 1] ^= y
    seen = {}
    h1 = h2 = 0
    for i in range(1, n + 1):
        h1 ^= d1[i]
        h2 ^= d2[i]
        key = (h1, h2)
        if key in seen:
            return False, (seen[key], i)
        seen[key] = i
    return True, None


def check(test_input, user_output, expected_output):
    inp = _tokens(test_input)
    out = _tokens(user_output)
    exp = _tokens(expected_output)
    ip = op = ep = 0

    try:
        t = _parse_int(inp[ip], "입력 t"); ip += 1
    except (IndexError, ValueError) as e:
        return False, f"입력 파싱 실패: {e}"

    for tc in range(1, t + 1):
        # ----- 입력 -----
        n = int(inp[ip]); m = int(inp[ip + 1]); ip += 2
        intervals = []
        for _ in range(m):
            intervals.append((int(inp[ip]), int(inp[ip + 1])))
            ip += 2

        # ----- 정답 k (심사 출력에서 읽기) -----
        try:
            exp_k = _parse_int(exp[ep], "정답 k"); ep += 1
        except (IndexError, ValueError) as e:
            return False, f"[TC {tc}] 정답 파일 파싱 실패: {e}"
        ep += 2 * exp_k  # 심사 출력의 구간들은 사용하지 않음

        # ----- 참가자 k -----
        if op >= len(out):
            return False, f"[TC {tc}] 출력이 부족합니다 (k 없음)"
        try:
            k = _parse_int(out[op], "k"); op += 1
        except ValueError as e:
            return False, f"[TC {tc}] {e}"
        if k < 0:
            return False, f"[TC {tc}] k가 음수입니다: {k}"
        if k > exp_k:
            return False, f"[TC {tc}] 최소가 아닙니다: k={k}, 최솟값={exp_k}"

        # ----- 참가자 구간 -----
        if op + 2 * k > len(out):
            return False, f"[TC {tc}] 구간 {k}개를 모두 출력하지 않았습니다"
        added = []
        for j in range(1, k + 1):
            try:
                u = _parse_int(out[op], f"{j}번째 구간 u")
                v = _parse_int(out[op + 1], f"{j}번째 구간 v")
            except ValueError as e:
                return False, f"[TC {tc}] {e}"
            op += 2
            if not (1 <= u <= v <= n):
                return False, f"[TC {tc}] {j}번째 구간 [{u}, {v}]가 1 ≤ u ≤ v ≤ {n}을 만족하지 않습니다"
            added.append((u, v))

        # ----- 구분 가능성 검증 -----
        ok, pair = _all_distinct(n, intervals + added)
        if not ok:
            a, b = pair
            return False, f"[TC {tc}] 칸 {a}와 칸 {b}의 리포트가 같아 구분할 수 없습니다"

        if k < exp_k:
            return False, (f"[TC {tc}] 참가자가 k={k}로 유효한 답을 냈으나 "
                           f"심사 정답은 {exp_k}입니다 (심사 데이터 확인 필요)")

    if op != len(out):
        return False, f"불필요한 출력이 있습니다 (남은 토큰 {len(out) - op}개)"
    return True, "OK"