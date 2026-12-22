from decimal import Decimal
def check(test_input, user_output, expected_output):
 uo=user_output.rstrip()
 eo=expected_output.rstrip()
 ns=list(map(Decimal,uo.split('\n')))
 es=list(map(Decimal,eo.split('\n')))
 n,e=ns[0],es[0]
 if abs(n-e)<=Decimal('0.000001') or abs(n-e)/e<=Decimal('0.000001'):pass
 else:return False,'WA'
 n,e=ns[1],es[1]
 if abs(n-e)<=Decimal('0.000001') or abs(n-e)/e<=Decimal('0.000001'):pass
 else:return False,'WA'
 return True,'OK'