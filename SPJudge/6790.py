def check(test_input, user_output):
    d = test_input.split(); n, m = int(d[0]), int(d[1])
    E = [(int(d[2 + 2*i]), int(d[3 + 2*i])) for i in range(m)]
    par = list(range(n + 1))
    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for a, b in E: par[f(a)] = f(b)
    cnt = {}
    for a, b in E: r = f(a); cnt[r] = cnt.get(r, 0) + 1
    best = sum(c // 2 for c in cnt.values())
    tok = user_output.split()
    if not tok: return False, "출력이 없습니다"
    try: K = int(tok[0])
    except ValueError: return False, "첫 줄은 정수여야 합니다"
    if K != best: return False, f"최대 개수는 {best}인데 {K}를 출력"
    if len(tok) != 1 + 3 * K: return False, f"부메랑 {K}개(정수 {3*K}개)를 기대했는데 {len(tok)-1}개"
    edges = set()
    for a, b in E: edges.add((min(a, b), max(a, b)))
    usedE = set()
    for i in range(K):
        try: u, v, w = int(tok[1 + 3*i]), int(tok[2 + 3*i]), int(tok[3 + 3*i])
        except ValueError: return False, "정점 번호가 정수가 아닙니다"
        if not (1 <= u <= n and 1 <= v <= n and 1 <= w <= n): return False, "정점 번호 범위 오류"
        if u == w: return False, f"부메랑 <{u},{v},{w}>: u와 w가 같습니다"
        e1 = (min(u, v), max(u, v)); e2 = (min(v, w), max(v, w))
        if e1 not in edges or e2 not in edges: return False, f"부메랑 <{u},{v},{w}>: 없는 간선"
        if e1 in usedE or e2 in usedE: return False, f"부메랑 <{u},{v},{w}>: 간선 중복 사용"
        usedE.add(e1); usedE.add(e2)
    return True, ""
