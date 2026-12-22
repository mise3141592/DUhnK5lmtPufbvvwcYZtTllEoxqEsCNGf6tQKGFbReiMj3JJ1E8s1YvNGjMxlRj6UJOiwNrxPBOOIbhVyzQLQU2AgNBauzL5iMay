from datetime import datetime
from zoneinfo import ZoneInfo

now = datetime.now(ZoneInfo("Asia/Seoul"))
def isppr():
 if now.year == 2026 and now.month == 11 and now.day == 11:return 1
 return 0
s={11,23}
def check(test_input, user_output):
 if isppr():
  if now.hour in s and now.minute==11 and now.second==11:return 5,'빼빼로 5개'
  elif now.hour in s and now.minute==11:return 3,'빼빼로 3개'
  else:return 1,'추첨'
 else:return False,f'현재 {now.year}년 {now.month}월 {now.day}일 {now.hour}:{now.minute}:{now.second} | 2026년 빼빼로 데이가 아님'