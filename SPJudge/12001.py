# -*- coding: utf-8 -*-
"""
BOJ 2261 (가장 가까운 두 점)을 GolfScript로 풀게 하는 문제의 스페셜 저지.

학생 출력 = GolfScript 프로그램.
체커를 실행하는 현재 폴더의 golfscript.rb 로
    ruby golfscript.rb -n Main.gs   (표준 입력 = 테스트 입력)
를 실행해서, 출력이 expected_output 과 같으면 정답.
정답이면 코드 길이가 짧을수록 높은 점수, 틀리면 0점.

필요: ruby (PATH 에 있어야 함), Linux/Unix (os.wait4, resource 사용).
"""
import math
import os
import resource
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading

# ----------------------------------------------------------------------------
# 설정
# ----------------------------------------------------------------------------
GOLFSCRIPT_RB = 'golfscript.rb'  # 체커를 실행하는 현재 폴더 기준 (open 으로 읽어서 임시 폴더에 복사)
RUBY = shutil.which('ruby') or 'ruby'

TIME_LIMIT_SEC = 3.0          # CPU 시간(user+sys) 제한. 백준 GolfScript: 1+2초
WALL_LIMIT_SEC = 10.0         # 벽시계 시간 상한. 넘으면 프로세스를 강제 종료
MEMORY_LIMIT_MB = 320         # 최대 RSS 제한. 백준 GolfScript: 256+64MB
MAX_OUTPUT_BYTES = 1 << 20    # 출력 상한
MAX_CODE_BYTES = 1 << 20      # 코드 길이 상한

# 점수: 코드 길이 L(바이트)에 대해 score = 1 + (MAX_SCORE-1) * HALF_LEN / (HALF_LEN + L - 1)
#   L = 1          -> MAX_SCORE (최고점)
#   L = HALF_LEN+1 -> (MAX_SCORE+1)/2
#   L -> 무한대     -> 1점에 수렴 (항상 1점보다 큼), L 이 1 늘 때마다 엄격히 감소
#   오답/에러/시간초과/메모리초과 -> 0점
MAX_SCORE = 1000.0
HALF_LEN = 100.0


def code_score(length):
    return 1.0 + (MAX_SCORE - 1.0) * HALF_LEN / (HALF_LEN + length - 1.0)


# ----------------------------------------------------------------------------
# 문자열 보간 검사
#   golfscript.rb 는 "..." 리터럴을 Ruby eval 하므로 "#{...}" 로 임의 Ruby 코드를
#   실행할 수 있다. GolfScript 풀이가 아니므로 거부하고, 실행할 때도 -n 옵션
#   (보간 비활성화)을 붙인다.
# ----------------------------------------------------------------------------
TOKEN_RE = re.compile(
    r"[a-zA-Z_][a-zA-Z0-9_]*"
    r"|'(?:\\.|[^'])*'?"
    r'|"(?:\\.|[^"])*"?'
    r"|-?[0-9]+"
    r"|#[^\n\r]*"
    r"|.", re.S)
INTERP_RE = re.compile(r'#[{$@]')


def uses_interpolation(code_bytes):
    src = code_bytes.decode('latin-1')
    for t in TOKEN_RE.findall(src):
        if t[0] == '"' and INTERP_RE.search(t):
            return True
    return False


# ----------------------------------------------------------------------------
# golfscript.rb 실행
# ----------------------------------------------------------------------------
def _limit_cpu():
    # 제한보다 1초 더 쓰면 커널이 종료시킨다 (무한 루프가 WALL_LIMIT_SEC 까지 가지 않게)
    sec = int(math.ceil(TIME_LIMIT_SEC)) + 1
    resource.setrlimit(resource.RLIMIT_CPU, (sec, sec + 1))


def run_golfscript(code_bytes, input_bytes):
    """(status, stdout, msg, cpu_sec, maxrss_mb)
       status: 'OK' | 'RE' | 'TLE' | 'MLE' | 'OLE' | 'SE'(체커 환경 오류)"""
    try:
        with open(GOLFSCRIPT_RB, 'rb') as f:
            interp = f.read()
    except (IOError, OSError) as ex:
        return 'SE', b'', 'golfscript.rb 를 열 수 없습니다: %s' % ex, 0.0, 0.0
    tmp = tempfile.mkdtemp(prefix='gs_judge_')
    try:
        rb = os.path.join(tmp, 'golfscript.rb')
        with open(rb, 'wb') as f:
            f.write(interp)
        src = os.path.join(tmp, 'Main.gs')
        fin = os.path.join(tmp, 'input.txt')
        fout = os.path.join(tmp, 'output.txt')
        ferr = os.path.join(tmp, 'error.txt')
        with open(src, 'wb') as f:
            f.write(code_bytes)
        with open(fin, 'wb') as f:
            f.write(input_bytes)
        with open(fin, 'rb') as i, open(fout, 'wb') as o, open(ferr, 'wb') as e:
            try:
                p = subprocess.Popen([RUBY, rb, '-n', src],
                                     stdin=i, stdout=o, stderr=e, cwd=tmp,
                                     start_new_session=True,
                                     preexec_fn=_limit_cpu)
            except OSError as ex:
                return 'SE', b'', 'ruby 실행 실패: %s' % ex, 0.0, 0.0
            killed = {'wall': False}

            def kill():
                killed['wall'] = True
                try:
                    os.killpg(p.pid, signal.SIGKILL)
                except OSError:
                    pass

            timer = threading.Timer(WALL_LIMIT_SEC, kill)
            timer.start()
            try:
                _, status, ru = os.wait4(p.pid, 0)
            finally:
                timer.cancel()
            p.returncode = status  # Popen 이 다시 wait 하지 않도록
        cpu = ru.ru_utime + ru.ru_stime
        rss_mb = ru.ru_maxrss / 1024.0  # Linux: KB 단위
        if killed['wall'] or cpu > TIME_LIMIT_SEC:
            return 'TLE', b'', '시간 초과 (CPU %.2f초)' % cpu, cpu, rss_mb
        if rss_mb > MEMORY_LIMIT_MB:
            return 'MLE', b'', '메모리 초과 (%.0fMB)' % rss_mb, cpu, rss_mb
        if os.path.getsize(fout) > MAX_OUTPUT_BYTES:
            return 'OLE', b'', '출력 초과', cpu, rss_mb
        with open(fout, 'rb') as f:
            out = f.read()
        if not (os.WIFEXITED(status) and os.WEXITSTATUS(status) == 0):
            with open(ferr, 'rb') as f:
                err = f.read().decode('utf-8', 'replace').strip().splitlines()
            msg = err[0] if err else 'exit status %d' % status
            if len(msg) > 200:
                msg = msg[:200] + '...'
            return 'RE', out, msg, cpu, rss_mb
        return 'OK', out, '', cpu, rss_mb
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ----------------------------------------------------------------------------
# 스페셜 저지
# ----------------------------------------------------------------------------
def check(test_input, user_output, expected_output):
    code = user_output if isinstance(user_output, bytes) else user_output.encode('utf-8')
    # 학생 프로그램이 코드를 출력하며 붙인 끝 줄바꿈은 코드 길이에서 뺀다.
    code = code.rstrip(b'\r\n')
    if not code:
        return 0, '빈 GolfScript 코드'
    if len(code) > MAX_CODE_BYTES:
        return 0, 'GolfScript 코드가 너무 깁니다'
    if uses_interpolation(code):
        return 0, '문자열 보간(#{...}, #$x, #@x: Ruby 코드 실행)은 허용되지 않습니다'

    if isinstance(expected_output, bytes):
        expected_output = expected_output.decode('utf-8')
    expected = str(expected_output).split()
    if not expected:
        return 0, '정답(expected_output)이 비어 있습니다'

    stdin = test_input if isinstance(test_input, bytes) else test_input.encode('utf-8')
    status, out, msg, cpu, rss = run_golfscript(code, stdin)
    if status == 'SE':
        return 0, '채점 환경 오류: %s' % msg
    if status == 'TLE':
        return 0, 'GolfScript 시간 초과 (CPU %.2f초 > %.1f초)' % (cpu, TIME_LIMIT_SEC)
    if status == 'MLE':
        return 0, 'GolfScript 메모리 초과 (%.0fMB > %dMB)' % (rss, MEMORY_LIMIT_MB)
    if status == 'OLE':
        return 0, 'GolfScript 출력 초과'
    if status == 'RE':
        return 0, 'GolfScript 런타임 에러: %s' % msg

    text = out.decode('latin-1')
    if text.split() != expected:
        shown = text.strip()
        if len(shown) > 100:
            shown = shown[:100] + '...'
        return 0, '오답: 기대값 %s, GolfScript 출력 %r' % (' '.join(expected), shown)

    n = len(code)
    sc = code_score(n)
    return sc, '정답 (코드 %dB, %.6f점, CPU %.2f초, %.0fMB)' % (n, sc, cpu, rss)


# ----------------------------------------------------------------------------
# 명령행: python3 checker.py input.txt code.gs [expected.txt]
#   expected.txt 를 생략하면 분할 정복으로 정답을 계산한다.
# ----------------------------------------------------------------------------
def closest_pair_sq(pts):
    pts = sorted(pts)
    for i in range(1, len(pts)):
        if pts[i] == pts[i - 1]:
            return 0
    best = [float('inf')]

    def rec(p):
        n = len(p)
        if n <= 3:
            for i in range(n):
                for j in range(i + 1, n):
                    dx = p[i][0] - p[j][0]
                    dy = p[i][1] - p[j][1]
                    best[0] = min(best[0], dx * dx + dy * dy)
            return sorted(p, key=lambda q: q[1])
        mid = n // 2
        mx = p[mid][0]
        merged = sorted(rec(p[:mid]) + rec(p[mid:]), key=lambda q: q[1])
        strip = [q for q in merged if (q[0] - mx) ** 2 < best[0]]
        for i in range(len(strip)):
            for j in range(i + 1, min(i + 8, len(strip))):
                dy = strip[j][1] - strip[i][1]
                if dy * dy >= best[0]:
                    break
                dx = strip[j][0] - strip[i][0]
                best[0] = min(best[0], dx * dx + dy * dy)
        return merged

    rec(pts)
    return int(best[0])


if __name__ == '__main__':
    ti = open(sys.argv[1]).read()
    uo = open(sys.argv[2], 'rb').read()
    if len(sys.argv) > 3:
        eo = open(sys.argv[3]).read()
    else:
        tok = ti.split()
        eo = str(closest_pair_sq([(int(tok[1 + 2 * i]), int(tok[2 + 2 * i]))
                                  for i in range(int(tok[0]))]))
    print(check(ti, uo, eo))