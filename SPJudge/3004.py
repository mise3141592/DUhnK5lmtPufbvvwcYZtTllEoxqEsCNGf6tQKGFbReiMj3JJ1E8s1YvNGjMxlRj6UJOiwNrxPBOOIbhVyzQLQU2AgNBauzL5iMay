def check(test_input, user_output):
    a=user_output.rstrip()
    if a=='벚꽃 구경을 좋아한다.':return True,'OK'
    return False,'Wrong answer'