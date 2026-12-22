import sys
input = sys.stdin.readline

N, M = map(int, input().split())
arr = list(map(int, input().split()))

seg = SegmentTree(arr)

for _ in range(M):
    a, b, c = map(int, input().split())
    if a == 1:
        seg.update(1, 0, N - 1, b - 1, c)
    else:
        print(seg.query(1, 0, N - 1, b - 1, c - 1))