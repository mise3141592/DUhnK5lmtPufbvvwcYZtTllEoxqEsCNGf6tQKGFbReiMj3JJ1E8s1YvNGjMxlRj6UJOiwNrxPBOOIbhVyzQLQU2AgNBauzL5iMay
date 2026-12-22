def check(test_input, user_output, expected_output):
 i=user_output.rstrip()
 e=expected_output.rstrip()
 if e=='First':
  if i==e or i=='Latias':return True,'ok'
 else:
  if i==e or i=='Latios':return True,'ok'
 return False,'Wrong'