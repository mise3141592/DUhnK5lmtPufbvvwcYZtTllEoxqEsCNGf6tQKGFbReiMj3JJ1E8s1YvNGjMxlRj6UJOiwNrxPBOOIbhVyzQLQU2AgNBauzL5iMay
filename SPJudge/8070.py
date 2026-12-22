import re

_INT = re.compile(r'^-?\d+$')


def _norm(s):
    # 줄 끝 공백은 그대로 두고, 개행 형식과 파일 끝의 빈 줄만 무시한다.
    return s.replace('\r\n', '\n').replace('\r', '\n').rstrip('\n')


def check(test_input, user_output, expected_output):
    toks = test_input.split()
    if not toks:
        return False, "빈 입력"
    prob = toks[0]

    if prob == '2':
        g = int(toks[1])
        out = user_output.strip()
        # 에디토리얼: 따옴표까지 포함한 "IMPOSSIBLE"은 항상 정답
        if out == '"IMPOSSIBLE"':
            return True, "OK"
        if out == 'IMPOSSIBLE':
            return False, '틀렸슴'
        parts = out.split()
        if len(parts) != 3:
            return False, "틀렸슴"
        vals = []
        for p in parts:
            if not _INT.match(p) or len(p) > 110:
                return False, "정수 형식이 아닙니다: " + p[:30]
            v = int(p)
            if abs(v) >= 10 ** 100:
                return False, "절댓값이 10^100 이상입니다"
            vals.append(v)
        # g = (오른쪽에 올린 ai^3 합) - (왼쪽에 올린 |ai|^3 합) = sum ai^3
        if sum(v ** 3 for v in vals) != g:
            return False, "균형이 맞지 않습니다"
        return True, "OK"

    # 그 외 문제: 줄 끝 공백까지 포함해 기대 출력과 동일해야 한다.
    u, e = _norm(user_output), _norm(expected_output)
    if u == e:
        return True, "OK"
    ul, el = u.split('\n'), e.split('\n')
    if len(ul) != len(el):
        return False, "줄 수 불일치 (출력 %d줄, 기대 %d줄)" % (len(ul), len(el))
    for i, (a, b) in enumerate(zip(ul, el), 1):
        if a != b:
            if a.rstrip() == b.rstrip():
                return False, "%d번째 줄 끝 공백이 다릅니다" % i
            return False, "%d번째 줄이 다릅니다" % i
    return False, "불일치"