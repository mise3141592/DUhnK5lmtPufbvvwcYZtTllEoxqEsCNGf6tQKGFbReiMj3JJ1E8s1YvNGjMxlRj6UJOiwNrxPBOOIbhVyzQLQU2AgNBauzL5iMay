def check(test_input: str, user_output: str):
    out = user_output.rstrip('\n')
    lines = out.split('\n')

    expected = [
        "ten",
        "nine",
        "eight",
        "seven",
        "six",
        "five",
        "three",
        "two",
        "one"
    ]

    if len(lines) != 9:
        return False, "출력 줄 수가 올바르지 않습니다."

    for i in range(9):
        if lines[i] != expected[i]:
            return False, f"{i + 1}번째 줄이 올바르지 않습니다."

    return True, "OK"