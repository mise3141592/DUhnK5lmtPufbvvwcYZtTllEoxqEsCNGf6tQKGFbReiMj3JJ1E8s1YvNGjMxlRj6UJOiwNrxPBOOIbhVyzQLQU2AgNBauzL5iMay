def check(test_input, user_output):
    fruits = ["apple", "banana", "grape", "orange", "peach"]

    output = user_output.strip()

    if output in fruits:
        return True, "정답입니다."
    else:
        return False, "목록에 있는 과일 하나를 출력해야 합니다."