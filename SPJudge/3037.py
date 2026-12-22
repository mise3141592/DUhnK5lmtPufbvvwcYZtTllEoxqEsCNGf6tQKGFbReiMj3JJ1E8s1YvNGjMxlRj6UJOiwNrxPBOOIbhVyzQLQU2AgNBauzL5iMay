def check(test_input: str, user_output: str) -> tuple[bool, str]:
    # 1. 학생의 출력을 행별로 분리 및 공백 제거
    lines = [line.strip() for line in user_output.strip().split('\n') if line.strip()]
    
    # 2. 격자 크기 검증 (8행 14열)
    if len(lines) != 8:
        return 0, f"Wrong Answer: 행의 개수가 8개가 아닙니다. (현재 {len(lines)}행)"
    
    grid = []
    for i, line in enumerate(lines):
        if len(line) != 14 or not line.isdigit():
            return 0, f"Wrong Answer: {i+1}번째 행이 14자리의 숫자가 아닙니다."
        grid.append([int(char) for char in line])
        
    # 3. 8방향 탐색을 위한 방향 벡터 (상, 하, 좌, 우, 대각선 4방향)
    dx = [-1, -1, -1, 0, 0, 1, 1, 1]
    dy = [-1, 0, 1, -1, 1, -1, 0, 1]
    
    # 방문 가능한 모든 숫자의 조합을 기록할 집합 (문자열 형태로 저장)
    # 예: "1", "12", "123" 등 격자판에서 만들 수 있는 모든 경로의 숫자 조합
    visited_numbers = set()
    
    # 각 숫자별로 격자판 내의 시작 위치를 미리 저장 (탐색 최적화)
    digit_positions = {i: [] for i in range(10)}
    for r in range(8):
        for c in range(14):
            digit_positions[grid[r][c]].append((r, c))
            
    # 최대 5자리 수까지 탐색 (목표가 8140점이므로 4~5자리만 탐색해도 충분합니다)
    MAX_DEPTH = 5 
    
    def dfs(r, c, current_str):
        visited_numbers.add(current_str)
        if len(current_str) == MAX_DEPTH:
            return
        
        for i in range(8):
            nr, nc = r + dx[i], c + dy[i]
            if 0 <= nr < 8 and 0 <= nc < 14:
                dfs(nr, nc, current_str + str(grid[nr][nc]))

    # 모든 칸을 시작점으로 하여 DFS 탐색 수행
    for r in range(8):
        for c in range(14):
            dfs(r, c, str(grid[r][c]))
            
    # 4. 1부터 시작해서 연속된 숫자가 어디까지 존재하는지 확인
    score = 0
    current_target = 1
    
    while True:
        if str(current_target) in visited_numbers:
            score = current_target
            current_target += 1
        else:
            break
            
    # 5. 채점 기준 판정 (8140점 이상이면 패스)
    PASS_SCORE = 8140
    if score >= PASS_SCORE:
        return score, f"Success: {score}점 달성 (기준 {PASS_SCORE}점 통과)"
    else:
        return score, f"Wrong Answer: {score}점 달성 (기준 {PASS_SCORE}점 미달)"