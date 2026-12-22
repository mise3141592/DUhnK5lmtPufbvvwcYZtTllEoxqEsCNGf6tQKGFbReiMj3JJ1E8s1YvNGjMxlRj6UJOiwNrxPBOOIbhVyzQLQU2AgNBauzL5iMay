# 학생은 클래스만 제출한다. 아래 드라이버가 그 클래스를 직접 호출한다.
w = {"mg": MachineGun(), "rifle": Rifle()}
n = int(input())
for _ in range(n):
    a, b = input().split()
    if a == "fire":
        w[b].fire()
    elif a == "reload":
        w[b].reload()
print(w["mg"].ammo(), w["mg"].hits())
print(w["rifle"].ammo(), w["rifle"].hits())