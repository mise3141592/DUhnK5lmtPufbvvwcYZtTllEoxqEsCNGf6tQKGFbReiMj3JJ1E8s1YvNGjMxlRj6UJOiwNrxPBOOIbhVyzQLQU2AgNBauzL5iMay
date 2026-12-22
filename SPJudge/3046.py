import subprocess
import tempfile
import os

FORBIDDEN = [
    "+", "-", "*", "/", "long", "sum", "numpy", "eval",
    "if", "?", "sw", "and", "or", "==", "exec",
    "join", "add", "get",
]

def check(test_input, user_output):
    """
    test_input: 입력 문자열
    user_output: 사용자가 제출한 Python 코드
    return: (ok: bool, msg: str)
    """

    lower_code = user_output.lower()

    # 금지 키워드 검사
    for keyword in FORBIDDEN:
        if keyword in lower_code:
            return (
                False,
                f"Forbidden keyword used: {keyword}"
            )

    try:
        tokens = test_input.strip().split()
        if len(tokens) != 2:
            return (False, "Invalid judge input")

        A, B = map(int, tokens)
        expected = str(A + B)

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".py",
            delete=False,
            encoding="utf-8"
        ) as f:
            f.write(user_output)
            code_path = f.name

        try:
            result = subprocess.run(
                ["python", code_path],
                input=test_input,
                text=True,
                capture_output=True,
                timeout=5
            )

            if result.returncode != 0:
                return (
                    False,
                    "Runtime Error:\n" + result.stderr[:1000]
                )

            actual = result.stdout.strip()

            if actual == expected:
                return (True, "Correct")

            return (
                False,
                f"Wrong Answer: expected '{expected}', got '{actual}'"
            )

        finally:
            try:
                os.remove(code_path)
            except:
                pass

    except subprocess.TimeoutExpired:
        return (False, "Time Limit Exceeded")

    except Exception as e:
        return (
            False,
            f"Judge Error: {type(e).__name__}: {e}"
        )