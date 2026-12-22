from decimal import Decimal,getcontext
getcontext().prec=40
def check(test_input, user_output):
	a,b=map(Decimal,test_input.split())
	c=299792458
	ans=(a + b) / (1 + a * b / (c * c))
	usr=Decimal(user_output)
	if abs(ans-usr)<=Decimal('0.000000001') or abs(ans-usr)/ans<=Decimal('0.000000001'):return True,'OK'
	else:return False,'Wrong answer'