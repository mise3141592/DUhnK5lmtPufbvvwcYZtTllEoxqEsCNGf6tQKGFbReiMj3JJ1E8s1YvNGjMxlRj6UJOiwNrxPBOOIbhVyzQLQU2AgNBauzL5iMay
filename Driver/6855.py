# 학생은 클래스만 제출한다. 아래 드라이버가 그 클래스를 직접 호출한다.
b = {"high": HighAltitude(), "low": LowAltitude()}
n = int(input())
for _ in range(n):
    line = input().split()
    if line[0] == "drop":
        b[line[1]].drop(int(line[2]))
    elif line[0] == "refit":
        b[line[1]].refit()
print(b["high"].score(), b["high"].bombs())
print(b["low"].score(), b["low"].bombs(), int(b["low"].alive()))