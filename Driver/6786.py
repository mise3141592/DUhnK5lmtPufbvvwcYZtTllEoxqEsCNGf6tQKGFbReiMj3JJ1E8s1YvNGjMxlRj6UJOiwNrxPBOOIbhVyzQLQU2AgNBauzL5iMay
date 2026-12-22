# 학생은 클래스만 제출한다. 아래 드라이버가 그 클래스를 직접 호출한다.
s = Sniper()
n = int(input())
for _ in range(n):
    cmd = input().strip()
    if cmd == "shoot":
        s.shoot()
    elif cmd == "reload":
        s.reload()
print(s.ammo(), s.record())