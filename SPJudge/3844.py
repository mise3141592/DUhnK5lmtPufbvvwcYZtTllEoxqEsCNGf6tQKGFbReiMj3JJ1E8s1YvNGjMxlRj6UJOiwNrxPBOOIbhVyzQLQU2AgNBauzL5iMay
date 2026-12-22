def check(test_input, user_output):
    d=user_output.rstrip()
    if d=='AC':return True,'ok'
    if len(d.split())==2:return False,'진짜 운세를 믿는 거니?? 과학을 하는 니가 오늘의 운세를 왜 믿는 건지 이해가 되지 않는다. 앞으로 운세 같은 거는 쳐다도 보지 말도록.'
    return False,'출력 형식이 올바르지 않음.'