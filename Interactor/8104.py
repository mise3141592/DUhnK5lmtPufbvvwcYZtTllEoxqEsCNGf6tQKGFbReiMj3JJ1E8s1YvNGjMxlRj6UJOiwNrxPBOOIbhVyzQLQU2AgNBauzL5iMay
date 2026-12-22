import sys, os, json, random, threading, tempfile

try:
    import numpy as np
    HAVE_NP = True
except Exception:
    HAVE_NP = False

STATE = os.path.join(tempfile.gettempdir(), "oh_tree_tree_tree_no_need_to_leave_state.json")


def fail(msg):
    print(msg, file=sys.stderr)
    sys.exit(1)


def send_async(text):
    # 입력(최대 ~2MB)을 별도 스레드로 써서 파이프 데드락 방지
    def w():
        try:
            sys.stdout.write(text)
            sys.stdout.flush()
        except Exception:
            pass
        try:
            sys.stdout.close()
        except Exception:
            pass
    th = threading.Thread(target=w, daemon=True)
    th.start()
    return th


def read_student_tokens():
    try:
        return sys.stdin.read().split()
    except Exception:
        return []


def is_binary(s):
    return all(c in '01' for c in s)


def tamper(a, h, p):
    """Isabel 트리 a(라벨 1..m)에 노드 p 조작(값 반전 + 자식 교환) 후 재라벨링한 결과."""
    m = (1 << h) - 1
    vals = list(a)
    vals[p - 1] = '1' if vals[p - 1] == '0' else '0'
    l = [''] * m
    stack = [(1, 1)]  # (원래 라벨, 새 라벨)
    while stack:
        v, w = stack.pop()
        l[w - 1] = vals[v - 1]
        if 2 * v + 1 <= m:
            L, R = 2 * v, 2 * v + 1
            if v == p:
                L, R = R, L
            stack.append((L, 2 * w))
            stack.append((R, 2 * w + 1))
    return ''.join(l)


# ------------------------------------------------ 모든 p에 대한 조작 결과 해시
_cache = {}


def build_hash_struct(h):
    """
    해시 H(l) = sum_{label} l[label] * W[label]  (mod 2^64, 무작위 가중치)
    노드 p 조작 시:
      - p의 값 반전: 라벨 p 기여 변화
      - p 서브트리(자기 제외)에서 상대 깊이 j, 라벨 v = p*2^j + r 인 노드는
        라벨 p*2^j + (r xor 2^(j-1)) 로 이동
    """
    if h in _cache:
        return _cache[h]
    m = (1 << h) - 1
    V, NEW, starts = [], [], []
    for p in range(1, (m >> 1) + 1):  # 내부 노드만
        starts.append(len(V))
        j = 1
        while (p << j) <= m:
            base = p << j
            half = 1 << (j - 1)
            for r in range(1 << j):
                V.append(base + r)
                NEW.append(base + (r ^ half))
            j += 1
    rng = np.random.default_rng(0x5EED ^ h)
    W = rng.integers(0, 2**63, size=m + 1, dtype=np.uint64) * np.uint64(2) + np.uint64(1)
    W[0] = 0
    V = np.array(V, dtype=np.int64)
    NEW = np.array(NEW, dtype=np.int64)
    C = W[NEW] - W[V]  # uint64 wrap
    res = (m, W, V, C, np.array(starts, dtype=np.int64))
    _cache[h] = res
    return res


def all_tamper_hashes(s, h):
    """길이 m 배열: idx p-1 = 노드 p를 조작했을 때 결과 문자열의 해시."""
    m, W, V, C, starts = build_hash_struct(h)
    a = np.zeros(m + 1, dtype=np.uint64)
    a[1:] = np.frombuffer(s.encode(), dtype=np.uint8) - 48
    H0 = np.sum(a * W, dtype=np.uint64)
    negW = (~W) + np.uint64(1)
    flip = np.where(a == 1, negW, W)
    swap = np.zeros(m + 1, dtype=np.uint64)
    if len(starts):
        swap[1:(m >> 1) + 1] = np.add.reduceat(a[V] * C, starts, dtype=np.uint64)
    return (H0 + flip + swap)[1:]


# ------------------------------------------------ 적응형 Lord Verity
def choose_nodes(cases, outs):
    """
    cases[i]: dict(n,h,mode,p,b), outs[i]: Isabel 출력.
    서로 다른 b를 갖는 두 케이스가 같은 조작 결과를 만드는 (p,q)를 찾아 배정.
    """
    t = len(cases)
    chosen = [None] * t
    reason = [""] * t
    for i, c in enumerate(cases):
        if c["mode"] == "fixed":
            chosen[i] = c["p"]; reason[i] = "fixed"
        elif c["mode"] == "random":
            m = (1 << c["h"]) - 1
            chosen[i] = random.Random(f"{c['b']}#{i}").randint(1, m)
            reason[i] = "random"

    adaptive = [i for i in range(t) if cases[i]["mode"] == "adaptive"]

    if adaptive and HAVE_NP:
        with np.errstate(over="ignore"):
            for h in set(c["h"] for c in cases):
                idxs = [i for i in range(t) if cases[i]["h"] == h]
                m = (1 << h) - 1
                Hs, Cs, Ps = [], [], []
                for i in idxs:
                    hv = all_tamper_hashes(outs[i], h)
                    if chosen[i] is None:
                        Hs.append(hv)
                        Cs.append(np.full(m, i, dtype=np.int64))
                        Ps.append(np.arange(1, m + 1, dtype=np.int64))
                    else:
                        p = chosen[i]
                        Hs.append(hv[p - 1:p])
                        Cs.append(np.array([i], dtype=np.int64))
                        Ps.append(np.array([p], dtype=np.int64))
                if not Hs:
                    continue
                H = np.concatenate(Hs); Cc = np.concatenate(Cs); Pp = np.concatenate(Ps)
                order = np.argsort(H, kind="stable")
                H, Cc, Pp = H[order], Cc[order], Pp[order]
                brk = np.flatnonzero(H[1:] != H[:-1]) + 1
                bounds = np.concatenate(([0], brk, [len(H)]))
                big = np.flatnonzero(np.diff(bounds) >= 2)
                for g in big:
                    lo, hi = bounds[g], bounds[g + 1]
                    ents = list(zip(Cc[lo:hi].tolist(), Pp[lo:hi].tolist()))
                    bset = set(cases[c]["b"] for c, _ in ents)
                    if len(bset) < 2:
                        continue
                    _pair_group(ents, cases, outs, chosen, reason)

    # 짝을 못 찾은 적응형 케이스: 루트 비중을 높인 결정적 무작위
    for i in adaptive:
        if chosen[i] is None:
            m = (1 << cases[i]["h"]) - 1
            r = random.Random(f"adaptive#{outs[i]}#{i}")
            chosen[i] = 1 if r.random() < 0.25 else r.randint(1, m)
            reason[i] = "adaptive-fallback"
    return chosen, reason


def _pair_group(ents, cases, outs, chosen, reason):
    def ok_with(c, p):
        # 이 엔트리를 쓸 수 있는가: 미배정 적응형이거나, 이미 그 p로 확정된 케이스
        return chosen[c] is None or chosen[c] == p

    def verify(c1, p1, c2, p2):
        h = cases[c1]["h"]
        return tamper(outs[c1], h, p1) == tamper(outs[c2], h, p2)

    free = [(c, p) for c, p in ents if chosen[c] is None]
    fixed = [(c, p) for c, p in ents if chosen[c] is not None and chosen[c] == p]
    free.sort(key=lambda e: cases[e[0]]["b"])
    L = len(free)
    half = L // 2
    # 1) 미배정끼리 짝 (b 정렬 후 i ↔ i+L/2)
    for k in range(half):
        c1, p1 = free[k]
        c2, p2 = free[k + half]
        if c1 == c2 or cases[c1]["b"] == cases[c2]["b"]:
            continue
        if not (ok_with(c1, p1) and ok_with(c2, p2)):
            continue
        if verify(c1, p1, c2, p2):
            chosen[c1] = p1; chosen[c2] = p2
            reason[c1] = reason[c2] = f"collision({c1 + 1},{c2 + 1})"
    # 2) 남은 미배정은 확정된 케이스와 짝
    for c1, p1 in free:
        if chosen[c1] is not None:
            continue
        for c2, p2 in fixed + [(c, chosen[c]) for c, p in ents
                               if chosen[c] is not None and chosen[c] == p]:
            if c2 != c1 and cases[c2]["b"] != cases[c1]["b"] and verify(c1, p1, c2, p2):
                chosen[c1] = p1
                reason[c1] = f"collision({c1 + 1},{c2 + 1})"
                break


# ------------------------------------------------ first
def run_first(tok):
    try:
        os.remove(STATE)
    except OSError:
        pass

    pos = 1
    try:
        t = int(tok[pos]); pos += 1
    except Exception:
        fail("scenario error: t")
    if not (1 <= t <= 1024):
        fail("scenario error: t out of range")

    cases = []
    for i in range(t):
        try:
            n = int(tok[pos]); h = int(tok[pos + 1]); p = int(tok[pos + 2]); b = tok[pos + 3]
            pos += 4
        except Exception:
            fail(f"scenario error: case {i + 1} malformed")
        if (n, h) not in ((1, 2), (2030, 11)):
            fail(f"scenario error: case {i + 1} invalid (n,h)")
        m = (1 << h) - 1
        if len(b) != n or not is_binary(b):
            fail(f"scenario error: case {i + 1} invalid b")
        if p == -1:
            mode = "adaptive"
        elif p == 0:
            mode = "random"
        elif 1 <= p <= m:
            mode = "fixed"
        else:
            fail(f"scenario error: case {i + 1} invalid p")
        cases.append({"n": n, "h": h, "mode": mode, "p": p, "b": b})

    out = ["first", str(t)]
    for c in cases:
        out.append(f"{c['n']} {c['h']}")
        out.append(c["b"])
    send_async("\n".join(out) + "\n")

    ans = read_student_tokens()
    if len(ans) < t:
        fail(f"first run: expected {t} lines, got {len(ans)}")
    if len(ans) > t:
        fail("first run: extra output")
    for i, c in enumerate(cases):
        m = (1 << c["h"]) - 1
        if len(ans[i]) != m:
            fail(f"first run: case {i + 1} length {len(ans[i])} != {m}")
        if not is_binary(ans[i]):
            fail(f"first run: case {i + 1} not a binary string")

    # Isabel의 출력을 모두 본 뒤 Lord Verity가 노드를 고른다 (적응형)
    chosen, reason = choose_nodes(cases, ans)

    state = []
    for i, c in enumerate(cases):
        state.append({
            "n": c["n"], "h": c["h"], "b": c["b"],
            "p": chosen[i], "why": reason[i],
            "l": tamper(ans[i], c["h"], chosen[i]),
        })
    try:
        with open(STATE, "w") as f:
            json.dump(state, f)
    except Exception as e:
        fail(f"interactor error: cannot write state ({e})")
    sys.exit(0)


# ------------------------------------------------ second
def run_second(tok):
    try:
        with open(STATE) as f:
            cases = json.load(f)
    except Exception:
        fail("second run: no valid result from first run")
    t = len(cases)

    order = list(range(t))
    if len(tok) >= 2:
        kw = tok[1]
        if kw == "reverse":
            order.reverse()
        elif kw == "shuffle":
            try:
                seed = int(tok[2])
            except Exception:
                fail("scenario error: shuffle seed")
            random.Random(seed).shuffle(order)
        elif kw == "perm":
            try:
                perm = [int(x) - 1 for x in tok[2:2 + t]]
            except Exception:
                fail("scenario error: perm")
            if sorted(perm) != list(range(t)):
                fail("scenario error: perm is not a permutation")
            order = perm
        else:
            fail("scenario error: unknown order keyword")

    out = ["second", str(t)]
    for idx in order:
        out.append(f"{cases[idx]['n']} {cases[idx]['h']}")
        out.append(cases[idx]["l"])
    send_async("\n".join(out) + "\n")

    ans = read_student_tokens()
    if len(ans) < t:
        fail(f"second run: expected {t} lines, got {len(ans)}")
    if len(ans) > t:
        fail("second run: extra output")
    for k, idx in enumerate(order):
        c = cases[idx]
        if ans[k] != c["b"]:
            fail(f"second run: wrong answer on case {k + 1} "
                 f"(original case {idx + 1}, p={c['p']}, {c['why']})")

    try:
        os.remove(STATE)
    except OSError:
        pass
    sys.exit(0)


def main():
    try:
        with open(sys.argv[1]) as f:
            tok = f.read().split()
    except Exception:
        fail("interactor error: cannot read scenario")
    if not tok:
        fail("scenario error: empty")
    if tok[0] == "first":
        run_first(tok)
    elif tok[0] == "second":
        run_second(tok)
    else:
        fail("scenario error: first token must be 'first' or 'second'")


if __name__ == "__main__":
    main()