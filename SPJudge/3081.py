def check(test_input: str, user_output: str):
    out = user_output.rstrip('\n')
    lines = out.split('\n')

    # 2줄 또는 3줄 허용
    if len(lines) not in (2, 3):
        return False, "출력 줄 수가 이상해요..."

    # 정답: confident -> disappointed
    if lines[0].strip() != "confident":
        return False, "피터는 처음에 그런 기분을 느끼지 않았어요!"

    if lines[1].strip() != "disappointed":
        return False, "피터는 나중에도 그런 기분을 느끼지 않았어요!"

    # 3번째 줄이 있다면 빈 문자열 또는 '남아공'만 허용
    if len(lines) == 3:
        third = lines[2].strip()
        if third not in ("", "남아공"):
            return False, "넌센스 틀렸네요."

    return True, "OK"