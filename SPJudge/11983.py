def check(test_input, user_output, expected_output):
 e=expected_output.rstrip()
 s=user_output.rstrip()
 if e=='Latios' or e=='Second':
  if s=='Latios' or s=='Second':pass
  else:return False,'WA'
 elif e=='Tie':
  if s=='Tie':pass
  else:return False,'WA'
 else:
  if s=='Latias' or s=='First':pass
  else:return False,'WA'
 return True,'GG'