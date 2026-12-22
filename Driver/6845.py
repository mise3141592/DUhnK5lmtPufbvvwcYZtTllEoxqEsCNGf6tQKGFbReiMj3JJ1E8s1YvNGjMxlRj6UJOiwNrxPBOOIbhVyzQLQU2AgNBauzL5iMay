# 학생은 클래스만 제출한다. 아래 드라이버가 그 클래스를 직접 호출한다.
p = Panzer(int(input()))
n = int(input())
for _ in range(n):
    line = input().split()
    if line[0] == "advance":
        p.advance(int(line[1]))
    elif line[0] == "retreat":
        p.retreat(int(line[1]))
    elif line[0] == "supply":
        p.supply(int(line[1]))
print(p.position(), p.fuel())