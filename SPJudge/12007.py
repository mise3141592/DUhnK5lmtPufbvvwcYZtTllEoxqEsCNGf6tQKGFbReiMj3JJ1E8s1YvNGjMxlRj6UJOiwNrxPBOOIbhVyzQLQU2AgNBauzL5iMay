"""
Geometry Dash 문제집(스페셜 저지) 채점기

- 테스트케이스 입력 = 문제 식별 코드 (예: FLY_G, MSPC_E, #6767)
- 모든 케이스에서 FLY_G 제출 목록을 조회해 '지금 채점 중인 제출'의 제출자/제출 번호를 판단한다.
  (파일은 같은 제출이 계속 채점되는 동안의 기억용이며, 시간 제한은 없다)
- 그 제출자의 submissions?problem=<코드>&user=<id>&result=AC 에 AC가 있는지로 판정

필요: pip install playwright && playwright install chromium
(제출 목록 페이지가 React SPA라서 렌더링된 DOM을 읽는다)
"""
import contextlib
import json
import os
import tempfile
import time
from urllib.parse import quote

BASE = "http://10.122.0.73:8080"
FIRST_CODE = "FLY_G"

# 스페셜 저지가 exec/eval로 실행되면 __file__이 없다 -> 고정 경로로 대체
try:
    _DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _DIR = os.environ.get("GD_SPJ_DIR") or os.path.join(tempfile.gettempdir(), "gd_spj")
os.makedirs(_DIR, exist_ok=True)
ID_FILE = os.path.join(_DIR, "fly_g_user.json")
LOCK_FILE = ID_FILE + ".lock"
STATE_FILE = os.path.join(_DIR, "oj_state.json")  # (선택) 로그인이 필요할 때만 사용

_ROWS_JS = """
rows => rows.map(tr => {
  const tds = tr.querySelectorAll('td');
  const a = tr.querySelector('td a[href^="/submissions/"]');
  const r = tr.querySelector('.sub-result');
  return {
    sid: a ? a.innerText.trim() : null,
    user: tds[1] ? tds[1].innerText.trim() : '',
    result: r ? r.innerText.trim() : '',
    title: r ? (r.getAttribute('title') || '').trim() : '',
    color: r ? getComputedStyle(r).color.replace(/\s+/g, '') : '',
  };
}).filter(x => x.sid)
"""


# ---------------------------------------------------------------- 파일 저장 (동시성 안전)
@contextlib.contextmanager
def _file_lock(path, timeout=15.0, stale=30.0):
    """O_EXCL 기반 락 (윈도우/리눅스 공통). 죽은 락은 stale 초 후 회수."""
    start = time.time()
    while True:
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            break
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(path) > stale:
                    os.remove(path)
                    continue
            except OSError:
                pass
            if time.time() - start > timeout:
                raise TimeoutError("lock timeout")
            time.sleep(0.05)
    try:
        yield
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


def _save_user(uid, sid):
    """임시 파일에 쓴 뒤 os.replace로 교체 -> 쓰는 도중 읽어도 깨진 파일을 볼 수 없다."""
    data = {"user": uid, "submission": sid, "time": time.time()}
    with _file_lock(LOCK_FILE):
        fd, tmp = tempfile.mkstemp(dir=_DIR, prefix=".fly_g_", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, ID_FILE)
        except Exception:
            try:
                os.remove(tmp)
            except OSError:
                pass
            raise


def _load_user():
    """저장된 (제출자 id, FLY_G 제출 번호). 없거나 깨졌으면 (None, None)."""
    try:
        with open(ID_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        return str(d["user"]), (None if d.get("submission") is None else str(d["submission"]))
    except Exception:
        return None, None


# ---------------------------------------------------------------- 제출 목록 조회
def _fetch_rows(url):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            ctx = browser.new_context(
                storage_state=STATE_FILE if os.path.exists(STATE_FILE) else None
            )
            page = ctx.new_page()
            page.goto(url, wait_until="networkidle", timeout=20000)
            page.wait_for_selector("table.sub-table", timeout=15000)
            page.wait_for_timeout(300)
            return page.eval_on_selector_all("table.sub-table tbody tr", _ROWS_JS)
        finally:
            browser.close()


def _num(r):
    try:
        return int(r["sid"])
    except (TypeError, ValueError):
        return -1


def _resolve_submitter():
    """지금 채점 중인 FLY_G 제출의 (제출자 id, 제출 번호).

    우선순위
      1) '채점 중' 행들 중 저장된 제출 번호와 같은 것 (같은 제출의 채점이 이어지는 중)
      2) '채점 중' 행들 중 제출 번호가 가장 큰 것 (새 제출의 채점이 시작됨)
      3) '채점 중' 행이 없으면 저장된 값 유지
      4) 저장된 값도 없으면 '기다리는 중' 중 최대, 그것도 없으면 전체 최대
    다른 유저가 나중에 제출해 '기다리는 중'으로 줄 서 있어도 채점 중인 제출이 우선이므로 영향이 없다.
    시간 제한은 두지 않는다.
    """
    rows = _fetch_rows(f"{BASE}/submissions?problem={quote(FIRST_CODE)}")
    saved_uid, saved_sid = _load_user()

    active = [r for r in rows if "채점" in r["result"]]
    pending = [r for r in rows if "기다리" in r["result"]]

    chosen = None
    if active:
        for r in active:
            if saved_sid is not None and str(r["sid"]) == saved_sid:
                chosen = r
                break
        if chosen is None:
            chosen = max(active, key=_num)
    elif saved_uid is not None:
        return saved_uid, saved_sid
    elif pending:
        chosen = max(pending, key=_num)
    elif rows:
        chosen = max(rows, key=_num)

    if chosen is None:
        return None, None

    uid, sid = chosen["user"], str(chosen["sid"])
    if uid != saved_uid or sid != saved_sid:
        _save_user(uid, sid)
    return uid, sid


# 부분 점수 문제의 만점 제출은 글자가 "150점"처럼 숫자로 보이고,
# <span class="sub-result" title="맞았습니다!!" style="color: rgb(0, 152, 116);">150점</span> 로 렌더링된다.
AC_COLOR = "rgb(0,152,116)"  # 공백 제거 형태


def _is_ac(r):
    """맞았습니다!! 판정: 글자 / title(마우스 올리면 뜨는 문구) / 맞았습니다 색상 중 하나라도 해당하면 AC.
    '틀렸습니다', '121점'(부분 점수) 등은 title과 색이 달라서 걸러진다."""
    if "맞았습니다" in r.get("result", ""):
        return True
    if "맞았습니다" in r.get("title", ""):
        return True
    if r.get("color", "") == AC_COLOR:
        return True
    return False


def _has_ac(code, uid):
    # '#'의 유무를 엄격히 구분: "#8145" -> problem=%238145, "1000" -> problem=1000
    url = f"{BASE}/submissions?problem={quote(code, safe='')}&user={quote(uid, safe='')}&result=AC"
    for r in _fetch_rows(url):
        if r["user"] == uid and _is_ac(r):
            return True
    return False


# ---------------------------------------------------------------- 스페셜 저지 진입점
def check(test_input, user_output, expected_output):
    toks = (test_input or "").split()
    if not toks:
        return False, "빈 입력"
    code = toks[0]

    try:
        uid, sid = _resolve_submitter()
        if not uid:
            return False, "FLY_G 제출자를 찾지 못함"

        if code == FIRST_CODE:
            return int(expected_output.rstrip()), f"제출자 확인: {uid} (제출 #{sid})"

        if _has_ac(code, uid):
            return int(expected_output.rstrip()), f"{code}: AC 확인 (user {uid})"
        return False, f"{code}: AC 제출 없음 (user {uid}, sid {sid})"
    except Exception as e:  # 네트워크/렌더링 오류는 오답 처리하되 사유를 남김
        return False, f"조회 오류: {type(e).__name__}: {e}"