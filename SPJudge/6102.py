from decimal import Decimal
def dp(str_value):
    if '.' in str_value:
        return len(str_value.split('.')[1])
    return 0
def check(test_input, user_output, expected_output):
 n=Decimal(user_output)
 e=Decimal(expected_output)
 if dp(user_output.rstrip())!=3:return False,'소수점 아래 3자리까지 출력'
 if abs(n-e)<=Decimal('0.000000001') or abs(n-e)/e<=Decimal('0.000000001'): return True,'d'
 else:return False,'WA'