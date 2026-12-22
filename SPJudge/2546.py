import random
def check(test_input:str,user_output:str):
	o=user_output.rstrip().split('\n')
	pt=0
	if len(o)!=100:return False, '출력 형식 오류'
	for i in o:
		ai=random.choice(['가위','바위','보'])
		if ai=='가위' and i=='바위':pt+=1
		if ai=='바위' and i=='보':pt+=1
		if ai=='보' and i=='가위':pt+=1
	if pt>=37:return pt, f"{len(o)}번 중 {pt} 번 이김"
	else:return pt, f"{len(o)}번 중 {pt} 번 이김"
import random
for i in range(100):print(random.choice(['가위','바위','보']))
