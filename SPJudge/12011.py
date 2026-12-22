from typing import Tuple


def has_tour(N: int, r: int, c: int) -> bool:
    if N % 2 == 0:
        return True
    return (r + c) % 2 == 0


def check(test_input: str, user_output: str) -> Tuple[bool, str]:
    # 1. 입력 데이터 파싱
    in_tokens = test_input.split()
    if len(in_tokens) < 3:
        return False, "입력 데이터 오류: N, 시작행, 시작열이 필요합니다."

    try:
        N = int(in_tokens[0])
        start_r = int(in_tokens[1])
        start_c = int(in_tokens[2])
    except ValueError:
        return False, "입력 데이터 오류: 정수가 아닙니다."

    if not (1 <= start_r <= N and 1 <= start_c <= N):
        return False, "입력 데이터 오류: 시작 위치가 체스판 밖입니다."

    possible = has_tour(N, start_r, start_c)

    # 2. 학생 출력 파싱
    out_tokens = user_output.split()
    if not out_tokens:
        return False, "출력이 비어있습니다."

    # [해가 없는 경우] 정확히 "-1 -1" 만 정답
    if not possible:
        if len(out_tokens) == 2 and out_tokens[0] == '-1' and out_tokens[1] == '-1':
            return 1, "정답입니다. (해가 존재하지 않는 입력)"
        return False, "해가 존재하지 않는 입력입니다. '-1 -1'을 출력해야 합니다."

    # [해가 있는 경우] "-1 -1" 은 오답
    if len(out_tokens) == 2 and out_tokens[0] == '-1' and out_tokens[1] == '-1':
        return False, "해가 존재하는 입력인데 '-1 -1'을 출력했습니다."

    expected_tokens = N * N * 2
    if len(out_tokens) != expected_tokens:
        return False, (f"출력 길이 오류: {N * N}개의 좌표가 필요하나, "
                       f"{len(out_tokens) // 2}개의 좌표가 주어졌습니다.")

    path = []
    for i in range(0, len(out_tokens), 2):
        try:
            r = int(out_tokens[i])
            c = int(out_tokens[i + 1])
        except ValueError:
            return False, "출력에 숫자가 아닌 값이 포함되어 있습니다."
        path.append((r, c))

    # 3. 유효성 검증
    # [조건 1] 시작 위치가 올바른가?
    if path[0] != (start_r, start_c):
        return False, (f"시작 위치 오류: (기대값: {start_r} {start_c}, "
                       f"실제출력: {path[0][0]} {path[0][1]})")

    visited = bytearray((N + 1) * (N + 1))

    for i, (r, c) in enumerate(path):
        # [조건 2] 체스판 범위를 벗어나지 않았는가?
        if not (1 <= r <= N and 1 <= c <= N):
            return False, f"범위 이탈: {i + 1}번째 이동 위치({r}, {c})가 체스판을 벗어났습니다."

        # [조건 3] 이미 방문한 칸을 재방문하지 않았는가?
        idx = r * (N + 1) + c
        if visited[idx]:
            return False, f"중복 방문: {i + 1}번째 이동 위치({r}, {c})는 이미 방문한 칸입니다."
        visited[idx] = 1

        # [조건 4] 이전 위치에서 유효한 나이트(Knight)의 이동인가?
        if i > 0:
            prev_r, prev_c = path[i - 1]
            dr = abs(r - prev_r)
            dc = abs(c - prev_c)
            if not ((dr == 1 and dc == 2) or (dr == 2 and dc == 1)):
                return False, (f"이동 규칙 위반: {i}번째({prev_r}, {prev_c}) -> "
                               f"{i + 1}번째({r}, {c})는 나이트의 이동이 아닙니다.")

    return 1, "정답입니다."