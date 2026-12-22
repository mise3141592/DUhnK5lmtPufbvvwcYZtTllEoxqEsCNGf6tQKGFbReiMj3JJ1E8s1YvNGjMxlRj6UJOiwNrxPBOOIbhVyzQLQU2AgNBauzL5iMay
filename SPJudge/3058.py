def check(test_input, user_output):
    correct_birthday = "2009.02.14"
    user_ans = user_output.strip()
    
    msg = f"사용자 제출값: {user_ans}"
    
    if user_ans == correct_birthday:
        return (True, f"정답입니다! ({msg})")
    else:
        return (False, f"틀렸습니다. ({msg})")