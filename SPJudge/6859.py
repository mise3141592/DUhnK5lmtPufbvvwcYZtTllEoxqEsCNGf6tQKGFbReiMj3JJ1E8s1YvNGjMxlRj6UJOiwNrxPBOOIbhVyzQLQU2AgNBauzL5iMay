import sys
input = sys.stdin.readline
from random import randrange
from math import gcd
def Miller_Rabin_primality_test(N, a, s, d):
    if a >= N: a %= N
    if a <= 1: return True
    k = pow(a, d, N)
    if k == 1 or k == N-1: return True
    for r in range(1, s):
        k = pow(k, 2, N)
        if k == N-1: return True
    return False
def is_prime_with_Miller_Rabin(N):
    if N == 2: return True
    if N == 1 or N % 2 == 0: return False
    s, d = 0, N-1
    while d % 2 == 0:
        d //= 2
        s += 1
    if N < 4759123141:
        A = [2, 6, 61]
        for a in A:
            if not Miller_Rabin_primality_test(N, a, s, d):
                return False
        return True
    A = [2, 325, 9375, 28178, 450775, 9780504, 1795265022]
    for a in A:
        if not Miller_Rabin_primality_test(N, a, s, d):
            return False
    return True
def rho(n): # n의 약수를 구한다
    if is_prime_with_Miller_Rabin(n): return n
    if n == 1: return 1
    if n%2 == 0: return 2
    tortoise, c, d = randrange(2, n), randrange(1, n), 1
    hare = tortoise
    while d == 1:
        tortoise = ((tortoise**2 % n) + c)%n
        hare = ((hare**2 % n) + c)%n
        hare = ((hare**2 % n) + c)%n
        d = gcd(abs(tortoise - hare), n)
        if d == n: return rho(n)
    if is_prime_with_Miller_Rabin(n): return d
    else: return rho(d)
def factorization_with_Pollard_rho(N):
    fac = []
    while N > 1:
        d = rho(N)
        fac.append(d)
        N //= d
    fac.sort()
    dic = dict()
    for i in fac:
        if i not in dic:
            dic[i] = 1
        else:
            dic[i] += 1
    return dic
def solve(N):
    factors = factorization_with_Pollard_rho(N)
    ans = 1
    for i in factors.values():
        if i % 2:
            ans += 1
            break
    else:
        return ans
    for p, k in factors.items():
        if k % 2 == 1 and p % 4 == 3:
            ans += 1
            break
    else:
        return ans
    if 2 in factors:
        for i in range(factors[2]//2+1):
            if (N//(4**i))%8 == 7:
                return ans+1
    else:
        if N%8 == 7:
            return ans+1
    return ans
def check(test_input, user_output):
 p=user_output.rstrip().split('\n')
 if len(p)!=2:return False,'출력 형식이 올바르지 않음 (1)'
 N=solve(int(test_input))
 try:n=int(p[0])
 except:return False,'출력 형식이 올바르지 않음 (2)'
 if n!=N:return False,'제곱수들의 최소 개수가 틀림'
 try:b=list(map(int,p[1].split()))
 except:return False,'출력 형식이 올바르지 않음 (3)'
 j=0
 for i in b:
  if i<0:return False,'음수는 출력하면 안됨'
  j+=i*i
 if j==int(test_input):return True,'wow'
 return False,'제곱수 표현이 틀림'