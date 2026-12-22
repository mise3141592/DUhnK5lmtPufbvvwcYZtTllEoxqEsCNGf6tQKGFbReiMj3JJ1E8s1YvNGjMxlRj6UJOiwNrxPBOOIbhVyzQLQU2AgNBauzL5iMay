def check(test_input: str, user_output: str):
    out = user_output.rstrip('\n')
    lines = out.split('\n')

    if len(lines) != 1:
        return False, "출력은 한 줄이어야 합니다."

    line = lines[0]
    prefix = "My name is "

    if not line.startswith(prefix):
        return False, "출력은 'My name is '로 시작해야 합니다."

    if len(line[len(prefix):]) == 0:
        return False, "이름이 없네요. 수업을 거부하는 건가요???"

    return True, "OK"