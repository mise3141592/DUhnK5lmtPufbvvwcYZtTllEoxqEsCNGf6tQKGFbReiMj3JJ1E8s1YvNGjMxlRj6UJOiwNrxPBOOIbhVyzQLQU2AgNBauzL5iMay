def check(test_input, user_output, expected_output):
 u=user_output.rstrip()
 e=expected_output.rstrip()
 U,E=u.split('\n'),e.split('\n')
 if len(U)!=len(E):return False,'출력 개수가 일치하지 않음'
 for i in range(len(U)):
  if U[i].lower()!=E[i].lower():return False,f'[{i+1}번째 줄 오답 (Wrong Answer)] 코드 출력: {U[i]}, 기대 출력: {E[i]}'
 return True,'AC'