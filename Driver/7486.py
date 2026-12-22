pname=input()
ptype=set(input().split())
pbst=tuple(map(int,input().split()))
pev=tuple(map(int,input().split()))
pnature=tuple(input().split())
n=int(input())
moves=[]
pkm=Pokemon(pname,ptype,pbst,pev,pnature)
for i in range(n):
    minfo=input().split()
    isSp=minfo[2]=='S'
    moves.append(Move(minfo[0],minfo[1],isSp,int(minfo[3])))
print(*pkm.stats())
print(*pkm.defend())
for i in moves:
    print(pkm.attack(i))