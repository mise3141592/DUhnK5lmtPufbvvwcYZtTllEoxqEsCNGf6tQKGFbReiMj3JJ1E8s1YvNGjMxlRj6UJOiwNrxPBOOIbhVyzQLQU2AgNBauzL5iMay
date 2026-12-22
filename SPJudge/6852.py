from collections import deque


def check(test_input, user_output):
    tok = test_input.split()
    try:
        n, m, c, k = (int(tok[i]) for i in range(4))
        typ = [0] * (c + 1)
        col = [0] * (c + 1)
        p = 4
        for i in range(1, c + 1):
            typ[i] = int(tok[p]); col[i] = int(tok[p + 1]); p += 2
    except Exception:
        return (False, "테스트 입력 파싱 실패")

    # ---------- 최적 d 계산 ----------
    deg = [0] * (n + 1)
    cnt = {}
    for i in range(1, c + 1):
        deg[typ[i]] += 1
        key = (typ[i], col[i])
        cnt[key] = cnt.get(key, 0) + 1
    pairs = list(cnt.items())

    S, T, V = 0, n + m + 1, n + m + 2

    def feasible(x):
        if x == 0:
            return True
        need = x * k
        if need > c:
            return False
        g = [[] for _ in range(V)]

        def add(u, v, cap):
            g[u].append([v, cap, len(g[v])])
            g[v].append([u, 0, len(g[u]) - 1])

        for i in range(1, n + 1):
            add(S, i, x)
        for j in range(1, m + 1):
            add(n + j, T, x)
        for (t, cl), w in pairs:
            add(t, n + cl, w)

        flow = 0
        while True:
            level = [-1] * V
            level[S] = 0
            q = deque([S])
            while q:
                u = q.popleft()
                for e in g[u]:
                    if e[1] > 0 and level[e[0]] < 0:
                        level[e[0]] = level[u] + 1
                        q.append(e[0])
            if level[T] < 0:
                return flow >= need
            it = [0] * V

            def dfs(u, f):
                if u == T:
                    return f
                while it[u] < len(g[u]):
                    e = g[u][it[u]]
                    v = e[0]
                    if e[1] > 0 and level[v] == level[u] + 1:
                        got = dfs(v, f if f < e[1] else e[1])
                        if got > 0:
                            e[1] -= got
                            g[v][e[2]][1] += got
                            return got
                    it[u] += 1
                level[u] = -1
                return 0

            while True:
                f = dfs(S, 1 << 30)
                if f == 0:
                    break
                flow += f
                if flow >= need:
                    return True

    lo, hi, best = 0, min(deg[1:n + 1]), 0
    while lo <= hi:
        mid = (lo + hi) // 2
        if feasible(mid):
            best = mid
            lo = mid + 1
        else:
            hi = mid - 1

    # ---------- 제출 출력 검증 ----------
    out = user_output.split()
    if not out:
        return (False, "출력이 비어 있습니다")
    try:
        d = int(out[0])
    except Exception:
        return (False, "첫 줄이 정수가 아닙니다: %r" % out[0][:30])
    if d != best:
        return (False, "d가 최적이 아닙니다 (정답 %d, 제출 %d)" % (best, d))
    if len(out) != 1 + d * n:
        return (False, "정수 개수 불일치: %d개 필요, %d개 출력" % (1 + d * n, len(out)))

    used = set()
    for i in range(d):
        colors = set()
        for j in range(n):
            s = out[1 + i * n + j]
            try:
                idx = int(s)
            except Exception:
                return (False, "%d번째 세트 %d번째 값이 정수가 아닙니다: %r" % (i + 1, j + 1, s[:30]))
            if not (1 <= idx <= c):
                return (False, "%d번째 세트: 인덱스 %d가 범위를 벗어났습니다" % (i + 1, idx))
            if typ[idx] != j + 1:
                return (False, "%d번째 세트 %d번째 값 %d의 타입은 %d입니다 (타입 %d이어야 함)"
                        % (i + 1, j + 1, idx, typ[idx], j + 1))
            if idx in used:
                return (False, "옷 %d를 두 번 이상 사용했습니다" % idx)
            used.add(idx)
            colors.add(col[idx])
        if len(colors) < k:
            return (False, "%d번째 세트의 색이 %d종류뿐입니다 (k=%d 필요)" % (i + 1, len(colors), k))

    return (True, "정답 (d=%d)" % best)