from decimal import Decimal
def check(test_input, user_output, expected_output):
 n=Decimal(user_output)
 e=Decimal(expected_output)
 if abs(n-e)<=Decimal('0.000000001') or abs(n-e)/e<=Decimal('0.000000001'): return True,'d'
 else:return False,'WA'