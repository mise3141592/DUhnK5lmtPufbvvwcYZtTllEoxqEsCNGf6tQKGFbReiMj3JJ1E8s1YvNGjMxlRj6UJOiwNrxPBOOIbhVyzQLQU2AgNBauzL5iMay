import sys,random
r=random.randint
a,b=r(1,39419),r(1,39419)
print(a,b,flush=True)
ans=int(input())
if ans==a+b:sys.exit(0)
else:
 print(f'expected: {a}+{b}={a+b}, your output: {ans}',file=sys.stderr)
 sys.exit(1)