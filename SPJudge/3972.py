def check(test_input, user_output):
 l=user_output.rstrip().split('\n')
 ans=['145327698','839654127','672918543','496185372','218473956','753296481','367542819','984761235','521839764']
 if len(l)!=9:return False,'줄 수가 올바르지 않음'
 for i in range(9):
  if ans[i]!=l[i]:return False,'Wrong answer'
 return True,'how'
  