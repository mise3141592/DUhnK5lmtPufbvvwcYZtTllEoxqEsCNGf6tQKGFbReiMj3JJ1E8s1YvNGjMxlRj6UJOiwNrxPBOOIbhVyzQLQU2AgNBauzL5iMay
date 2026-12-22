def check(test_input: str, user_output: str):
    out = user_output.rstrip('\n')
    lines = out.split('\n')

    if len(lines) == 1 and lines[0] == "Excuse me, what is that?":
        return True, "OK"

    return False, "회화에는 재능이 없나봐요."