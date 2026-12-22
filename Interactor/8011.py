import sys
import random
import hashlib
import os


def wa(msg):
    print(msg, file=sys.stderr)
    sys.exit(1)


def send(s):
    try:
        print(s, flush=True)
    except (BrokenPipeError, OSError):
        wa("Wrong Answer: 프로그램이 인터랙션 도중 종료되었습니다.")


def read_word():
    while True:
        line = sys.stdin.readline()
        if line == "":
            return None
        tok = line.strip()
        if tok:
            return tok


def overlap(a, b):
    for i in range(min(len(a), len(b)), 0, -1):
        if a.endswith(b[:i]):
            return i
    return 0


def main():
    with open(sys.argv[1], "rb") as f:
        raw = f.read()
    data = raw.decode().split()
    n = int(data[0])
    words = data[1:1 + n]
    if not (2 <= n <= 222 and n % 2 == 0 and len(words) == n):
        print("Bad scenario: n", file=sys.stderr); sys.exit(2)
    if len(set(words)) != n or any(not (1 <= len(w) <= 20 and w.isascii() and w.isalpha() and w.islower()) for w in words):
        print("Bad scenario: words", file=sys.stderr); sys.exit(2)

    # Verity의 무작위 선택: 시나리오 내용으로 정해지는 시드 (재채점 시 재현 가능)
    rng = random.Random(int.from_bytes(hashlib.sha256(raw).digest()[:8], "big"))
    ov = [[0 if i == j else overlap(words[i], words[j]) for j in range(n)] for i in range(n)]
    idx = {w: i for i, w in enumerate(words)}

    send(n)
    for w in words:
        send(w)

    used = [False] * n
    remaining, me, ve, last, turn = n, 0, 0, -1, 0
    while remaining > 0:
        turn += 1
        s = read_word()
        if s is None:
            wa(f"Wrong Answer: {turn}번째 차례에 단어를 출력하지 않았습니다.")
        if s not in idx:
            wa(f"Wrong Answer: 사전에 없는 단어 '{s[:40]}' (차례 {turn})")
        w = idx[s]
        if used[w]:
            wa(f"Wrong Answer: 이미 사용된 단어 '{s}' (차례 {turn})")
        used[w] = True; remaining -= 1
        if last >= 0:
            me += ov[last][w]
        best, cands = -1, []
        for x in range(n):
            if not used[x]:
                v = ov[w][x]
                if v > best: best, cands = v, [x]
                elif v == best: cands.append(x)
        x = rng.choice(cands)
        used[x] = True; remaining -= 1
        ve += best; last = x
        send(words[x])

    if me > ve:
        if os.environ.get("VR_VERBOSE"):
            print(f"OK {me} {ve}", file=sys.stderr)
        sys.exit(0)
    wa(f"Wrong Answer: 플레이어 {me}점, Verity {ve}점 — 이기지 못했습니다.")


if __name__ == "__main__":
    main()