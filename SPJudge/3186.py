def check(test_input, user_output):
    u=user_output.rstrip()
    if len(u)!=1:return False,'정답은 1글자입니다'
    if u in {'桜','櫻'}:return True,'ok'
    return False,'틀렸습니다'