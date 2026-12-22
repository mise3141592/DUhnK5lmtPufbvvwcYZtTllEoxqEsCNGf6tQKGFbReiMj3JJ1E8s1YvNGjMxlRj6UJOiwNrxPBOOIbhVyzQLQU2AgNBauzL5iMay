from decimal import Decimal
def check(test_input, user_output, expected_output):
 n=list(map(Decimal,user_output.split()))
 e=list(map(Decimal,expected_output.split()))
 if abs(n[0]-e[0])<=Decimal('0.00000001') or abs(n[0]-e[0])/e[0]<=Decimal('0.00000001'):
  if abs(n[1]-e[1])<=Decimal('0.00000001') or abs(n[1]-e[1])/e[1]<=Decimal('0.00000001'):
   return True,'AC'
 else:return False,'Wrong answer!!!'