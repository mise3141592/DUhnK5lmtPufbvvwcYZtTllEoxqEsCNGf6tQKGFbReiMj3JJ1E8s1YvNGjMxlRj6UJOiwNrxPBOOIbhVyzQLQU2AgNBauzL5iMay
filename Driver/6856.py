# 학생은 클래스만 제출한다. 아래 드라이버가 그 클래스를 직접 호출한다.
b = Brigade()
n, m = map(int, input().split())
for _ in range(n):
    kind, name = input().split()
    if kind == "ground":
        b.add(GroundUnit(name))
    else:
        b.add(AirborneUnit(name))
for _ in range(m):
    line = input().split()
    if line[0] == "march":
        b.march(line[1], int(line[2]))
    else:
        b.resupply(line[1])
print(b.total(), b.active())