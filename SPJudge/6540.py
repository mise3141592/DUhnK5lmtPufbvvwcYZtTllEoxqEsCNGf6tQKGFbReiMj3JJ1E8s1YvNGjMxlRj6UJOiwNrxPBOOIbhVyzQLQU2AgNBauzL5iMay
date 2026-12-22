from decimal import Decimal
def check(test_input, user_output, expected_output):
 n=list(map(Decimal,user_output.rstrip().split('\n')))
 e=list(map(Decimal,expected_output.rstrip().split('\n')))
 if len(n)!=len(e):return False,'수의 개수가 다름'
 for i in range(len(n)):
  nn=n[i]
  ee=e[i]
  if abs(nn-ee)<=Decimal('0.000000001') or abs(nn-ee)/ee<=Decimal('0.000000001'): pass
  else:return False,'WA'
 return True,'AC'