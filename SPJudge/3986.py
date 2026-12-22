import random
from datetime import datetime
o='LR'
def check(test_input, user_output):
    today_str = datetime.now().strftime("%Y%m%d")
    eee=int(today_str)
    today_seed = (pow(3,eee,998244353)*3141592653589793)%998244353
    random.seed(today_seed)
    p=[]
    x=user_output.rstrip()
    if len(x)!=18:return False,'입력 형식이 올바르지 않음'
    if x.count('L')+x.count('R')!=18:return False,'입력 형식이 올바르지 않음'
    for i in range(18):p.append(random.choice(o))
    for i in range(18):
        if x[i]!=p[i]:return False,f'{i+1}번째 징검다리에서 떨어졌다...'
    return True,'awefopk'