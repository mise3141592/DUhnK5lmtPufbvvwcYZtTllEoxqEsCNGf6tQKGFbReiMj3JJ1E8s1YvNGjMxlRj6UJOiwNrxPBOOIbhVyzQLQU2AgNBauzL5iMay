import ast
import subprocess
import tempfile
import os
import sys
import textwrap

BANNED_MODULES = {
    "math",
    "cmath",
    "numpy",
    "decimal",
    "fractions",
    "mpmath",
    "sympy",
    "scipy",
}

BANNED_DYNAMIC_CALLS = {
    "eval",
    "exec",
    "compile",
    "__import__",
    "getattr",
    "setattr",
    "delattr",
    "globals",
    "locals",
    "vars",
    "dir",
    "import_module",
}

MAX_CODE_BYTES = 20000
MAX_LINE_LENGTH = 2000
MAX_STRING_LITERAL = 2000
MAX_TOTAL_STRING_LITERAL = 5000
MAX_INT_LITERAL_DIGITS = 100
MAX_TOTAL_INT_LITERAL_DIGITS = 2000
MAX_LITERAL_COUNT = 3000

RUN_TIMEOUT = 10

INTERNAL_TESTS = [
    1,
    2,
    3,
    10,
    50,
    100,
    1000,
    10000,
    100000,
]

_pi_cache_n = 0
_pi_cache_value = 0


def root_module(name):
    return name.split(".")[0]


def static_code_check(code):
    code_bytes = len(code.encode("utf-8"))

    if code_bytes > MAX_CODE_BYTES:
        return False, f"Code too long: {code_bytes} bytes"

    for i, line in enumerate(code.splitlines(), 1):
        if len(line) > MAX_LINE_LENGTH:
            return False, f"Line {i} too long"

    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return False, f"Syntax Error: {e}"

    total_string_size = 0
    total_int_digits = 0
    literal_count = 0

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                name = root_module(alias.name)

                if name in BANNED_MODULES:
                    return False, f"Forbidden module imported: {alias.name}"

        elif isinstance(node, ast.ImportFrom):
            if node.module is not None:
                name = root_module(node.module)

                if name in BANNED_MODULES:
                    return False, f"Forbidden module imported: {node.module}"

        elif isinstance(node, ast.Call):
            func = node.func

            if isinstance(func, ast.Name):
                if func.id in BANNED_DYNAMIC_CALLS:
                    return False, f"Forbidden function used: {func.id}"

            elif isinstance(func, ast.Attribute):
                if func.attr in BANNED_DYNAMIC_CALLS:
                    return False, f"Forbidden function used: {func.attr}"

                if func.attr == "set_int_max_str_digits":
                    return False, "Forbidden function: set_int_max_str_digits"

        elif isinstance(node, ast.Attribute):
            if node.attr == "modules":
                return False, "Forbidden attribute used: modules"

        elif isinstance(node, ast.Constant):
            literal_count += 1

            if literal_count > MAX_LITERAL_COUNT:
                return False, "Too many literals"

            value = node.value

            if isinstance(value, str):
                length = len(value)
                total_string_size += length

                if length > MAX_STRING_LITERAL:
                    return False, f"String literal too long: {length} characters"

            elif isinstance(value, bytes):
                length = len(value)
                total_string_size += length

                if length > MAX_STRING_LITERAL:
                    return False, f"Bytes literal too long: {length} bytes"

            elif isinstance(value, int) and not isinstance(value, bool):
                digits = len(str(abs(value)))
                total_int_digits += digits

                if digits > MAX_INT_LITERAL_DIGITS:
                    return False, f"Integer literal too large: {digits} digits"

    if total_string_size > MAX_TOTAL_STRING_LITERAL:
        return False, f"Total string literals too long: {total_string_size} characters"

    if total_int_digits > MAX_TOTAL_INT_LITERAL_DIGITS:
        return False, f"Total integer literals too large: {total_int_digits} digits"

    return True, "OK"


def make_runtime_guard(temp_dir):
    guard_code = f"""
import builtins
import os

BANNED_MODULES = {repr(BANNED_MODULES)}
USER_CODE_PATH = os.path.abspath(os.path.join({repr(temp_dir)}, "user_code.py"))

_real_import = builtins.__import__

def _is_user_direct_import(globals_dict):
    try:
        if not isinstance(globals_dict, dict):
            return False

        filename = globals_dict.get("__file__", "")

        if not filename:
            return False

        return os.path.abspath(filename) == USER_CODE_PATH
    except Exception:
        return False

def _guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
    root = name.split(".")[0]

    if root in BANNED_MODULES:
        if _is_user_direct_import(globals):
            raise ImportError("Forbidden module imported at runtime: " + name)

    return _real_import(name, globals, locals, fromlist, level)

builtins.__import__ = _guarded_import

try:
    import importlib

    _real_import_module = importlib.import_module

    def _guarded_import_module(name, package=None):
        root = name.split(".")[0]

        if root in BANNED_MODULES:
            raise ImportError("Forbidden module imported at runtime: " + name)

        return _real_import_module(name, package)

    importlib.import_module = _guarded_import_module
except Exception:
    pass
"""

    path = os.path.join(temp_dir, "sitecustomize.py")

    with open(path, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(guard_code))


def bs(l, r):
    if r - l == 1:
        if l == 0:
            return 1, 1, 13591409

        a = (6 * l - 5) * (2 * l - 1) * (6 * l - 1)
        b = l * l * l * 10939058860032000
        c = a * (13591409 + 545140134 * l)

        if l & 1:
            c = -c

        return a, b, c

    m = (l + r) >> 1

    a, b, c = bs(l, m)
    d, e, f = bs(m, r)

    return a * d, b * e, c * e + a * f


def isqrt(x):
    if x < 2:
        return x

    a = 1 << ((x.bit_length() + 1) >> 1)

    while True:
        b = (a + x // a) >> 1

        if b >= a:
            return a

        a = b


def get_pi_prefix_integer(n):
    global _pi_cache_n, _pi_cache_value

    if _pi_cache_n >= n:
        return _pi_cache_value // (10 ** (_pi_cache_n - n))

    guard = 20
    d = n + guard

    k = d // 14 + 2

    a, b, c = bs(0, k)

    q = 10 ** d
    s = isqrt(10005 * q * q)

    x = (426880 * s * b) // c

    y = (x - 3 * q) // (10 ** guard)

    _pi_cache_n = n
    _pi_cache_value = y

    return y


def expected_answer(n):
    value = get_pi_prefix_integer(n)
    return str(value % 10)


def run_user_code(code_path, case_input, expected, temp_dir, env):
    result = subprocess.run(
        [sys.executable, "-B", code_path],
        input=case_input,
        text=True,
        capture_output=True,
        timeout=RUN_TIMEOUT,
        cwd=temp_dir,
        env=env,
    )

    if result.returncode != 0:
        err = result.stderr[:1000]

        if "Forbidden module imported at runtime" in err:
            return False, err.strip()

        return False, "Runtime Error:\n" + err

    actual = result.stdout.strip()

    if actual != expected:
        return False, f"Wrong Answer: input '{case_input.strip()}', expected '{expected}', got '{actual}'"

    return True, "OK"


def check(test_input, user_output):
    sys.setrecursionlimit(1000000)

    code = user_output.strip()

    if not code:
        return False, "Empty output"

    ok, msg = static_code_check(code)

    if not ok:
        return False, msg

    try:
        max_n = max(INTERNAL_TESTS)
        get_pi_prefix_integer(max_n)

        with tempfile.TemporaryDirectory() as temp_dir:
            make_runtime_guard(temp_dir)

            code_path = os.path.join(temp_dir, "user_code.py")

            with open(code_path, "w", encoding="utf-8") as f:
                f.write(code)

            env = os.environ.copy()
            old_path = env.get("PYTHONPATH", "")
            env["PYTHONPATH"] = temp_dir + os.pathsep + old_path
            env["PYTHONNOUSERSITE"] = "1"

            for n in INTERNAL_TESTS:
                case_input = f"{n}\n"
                expected = expected_answer(n)

                ok, msg = run_user_code(code_path, case_input, expected, temp_dir, env)

                if not ok:
                    return False, msg

        return True, "Correct"

    except subprocess.TimeoutExpired:
        return False, "Time Limit Exceeded"

    except Exception as e:
        return False, f"Judge Error: {type(e).__name__}: {e}"