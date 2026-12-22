def check(test_input, user_output):
 u=user_output.rstrip()
 if len(u)<10 or len(u)>100000: return False,'출력 글자 수가 올바르지 않음'
 if 'Dyad' in u:return True,'ok'
 else: return False,'문자열에 Dyad가 포함되어 있지 않음'