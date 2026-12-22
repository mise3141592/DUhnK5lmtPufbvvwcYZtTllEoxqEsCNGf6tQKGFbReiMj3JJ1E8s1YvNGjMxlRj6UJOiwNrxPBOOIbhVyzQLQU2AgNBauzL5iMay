




























































































































t='''102
700
5
600
510
59
250
220
860
999
5
350
267
420
43
75
4
25
924
7'''
def check(a,b):
    c=list(map(int,b.rstrip().split()))
    C=list(map(int,t.split()))
    if len(c)!=20: return False,'출력이 20줄이 아님'
    p=[i for i in range(20) if c[i]==C[i]]
    if len(p)==20:return True,'fda'
    return len(p), f'20문제 중 {len(p)}문제 정답'