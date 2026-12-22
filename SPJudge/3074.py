def check(test_input: str, user_output: str):
    out = user_output.rstrip('\n')
    lines = out.split('\n')

    if len(lines) != 2:
        return False, "출력은 정확히 2줄이어야 합니다."

    if lines[0] != "":
        return False, "첫 번째 줄은 비어 있어야 합니다."

    if lines[1] != "'dkssudgktpdy'":
        return False, "영어를 잘못 배우셨군요..."

    return True, "OK"