from fractions import Fraction
import sys
sys.set_int_max_str_digits(0)
F=Fraction
def check(test_input, user_output):
    N=int(test_input.rstrip())
    l=user_output.split('\n')
    x=['apple','banana','pineapple']
    s=[0,0,0]
    for i in range(3):
        t=l[i].split('=')
        if len(t)!=2:return False,'출력 형식을 다시 확인할 것'
        if t[0]!=x[i]:return False,'출력 형식을 다시 확인할 것'
        try:s[i]=int(t[1])
        except:return False,'출력 형식을 다시 확인할 것'
    a,b,c=s[0],s[1],s[2]
    if a<1 or b<1 or c<1:return False,'출력 형식을 다시 확인할 것'
    so=F(a,b+c)+F(b,c+a)+F(c,a+b)
    if so==N:return True,'OK'
    else:return False,f'좌변이 {N}이/가 아니라 {so}임. 다시 확인할 것.'