'''
<인터랙터가 받는 비밀 시나리오의 형식>
n
x_1 y_1 # 요새의 위치
x_2 y_2
...
x_n y_n
'''

import sys, random, hashlib, re
M = 10**9
N_MAX = 100000
QUERY_LIMIT = 36
DIRS = [("UP", 0, 1), ("DOWN", 0, -1), ("LEFT", -1, 0), ("RIGHT", 1, 0)]
def wa(msg):
    print(msg, file=sys.stderr)
    sys.exit(1)
def scenario_seed(tokens):
    h = hashlib.sha256(" ".join(tokens).encode()).digest()
    return int.from_bytes(h[:8], "big")
def load(path):
    with open(path) as f:
        tok = f.read().split()
    n = int(tok[0])
    assert 1 <= n <= N_MAX, "bad n"
    assert len(tok) == 1 + 2 * n, "bad token count"
    pts = []
    for i in range(n):
        x, y = int(tok[1 + 2 * i]), int(tok[2 + 2 * i])
        assert -M <= x <= M and -M <= y <= M, "portal out of map"
        pts.append((x, y))
    assert len(set(pts)) == n, "duplicate portal"
    return pts, scenario_seed(tok)
def answer(pts, rng, a, b):
    ds = [abs(x - a) + abs(y - b) for (x, y) in pts]
    best = min(ds)
    if best == 0:
        return "FOUND"
    cands = [p for p, d in zip(pts, ds) if d == best]
    sx, sy = cands[0] if len(cands) == 1 else rng.choice(cands)
    dx, dy = sx - a, sy - b
    vals = [(name, dx * ux + dy * uy) for name, ux, uy in DIRS]
    mx = max(v for _, v in vals)
    opts = [name for name, v in vals if v == mx]
    return opts[0] if len(opts) == 1 else rng.choice(opts)
INT_RE = re.compile(r"-?(0|[1-9][0-9]*)")
def parse_int(s):
    # "+3", "03", "3.0", "1e9" 같은 형식은 거부
    if not INT_RE.fullmatch(s) or len(s) > 12:
        raise ValueError
    return int(s)
def main():
    try:
        pts, seed = load(sys.argv[1])
    except Exception as e:
        wa(f"[judge error] invalid scenario file: {e}")
    rng = random.Random(seed)
    q = 0
    while True:
        line = sys.stdin.readline()
        if not line:
            wa(f"program ended without FOUND after {q} queries")
        tok = line.split()
        if not tok:
            continue  # 빈 줄은 무시
        if len(tok) != 3 or tok[0] != "?":
            wa(f"invalid output format: {line.strip()[:50]!r}")
        try:
            a, b = parse_int(tok[1]), parse_int(tok[2])
        except ValueError:
            wa(f"invalid integer: {line.strip()[:50]!r}")
        if not (-M <= a <= M and -M <= b <= M):
            wa(f"query out of map: ({a}, {b})")
        q += 1
        if q > QUERY_LIMIT:
            wa(f"query limit exceeded ({QUERY_LIMIT})")
        res = answer(pts, rng, a, b)
        print(res, flush=True)
        if res == "FOUND":
            sys.exit(0)
if __name__ == "__main__":
    main()