def check(test_input, user_output):
    try:
        values = user_output.split()

        if len(values) != 4:
            return False, "숫자를 총 4개 출력해야 합니다."

        a, b, c, total = map(int, values)

        if not (1 <= a <= 6 and 1 <= b <= 6 and 1 <= c <= 6):
            return False, "주사위의 눈은 1 이상 6 이하여야 합니다."

        if total != a + b + c:
            return False, "마지막 숫자는 앞의 세 숫자의 합이어야 합니다."

        return True, "정답입니다."

    except ValueError:
        return False, "모든 출력은 정수여야 합니다."