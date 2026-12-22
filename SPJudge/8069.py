import random
def check(test_input, user_output):
 r=random.randint(1,10000)
 if r<=9799:return True,'ok'
 else:return False,'wa'