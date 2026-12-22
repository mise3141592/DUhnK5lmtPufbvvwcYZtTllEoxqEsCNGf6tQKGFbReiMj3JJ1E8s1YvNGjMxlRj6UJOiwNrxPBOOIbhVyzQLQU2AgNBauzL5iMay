def check(test_input, user_output):
    if user_output.rstrip()=='AC':return True,'OK'
    p=user_output.rstrip().split('\n')
    if len(p)!=2:return False,'출력 형식이 올바르지 않음.'
    try:l=list(map(int,p[0].split(' ')))
    except:return False,'출력 형식이 올바르지 않음.'
    if len(l)!=3:return False,'출력 형식이 올바르지 않음.'
    if l[0]>2026 or l[1]<1 or l[2]<1 or l[1]>12 or l[2]>31:return False,'출력 형식이 올바르지 않음.'
    a,b,c=l[0],l[1],l[2]
    t=int(str(a)[-1])
    array=['진정한','하늘이 인정한','완벽한','평생','완전','누가 뭐래도','다음 생에도','영원히','증명된','죽을때까지']
    m=list(map(str,p[1].split(' ')))
    cp,jp=0,0
    for i in m:
        i=i.rstrip()
        if len(i)<2 or len(i)>3:return False,'출력 형식이 올바르지 않음.'
        cho=i[0]
        jung=i[1]
        cp+=ord(cho)
        jp+=ord(jung)
    second=['자살한','죽은','수학','서울대','바보','최고의','망할','모태','슈퍼 울트라','전교']
    third=[' 98점',' 가스트',' 솔로','의 신',' 꼴등',' 개',' 미세미세',' 멍청이',' 닝겐',' ADHD',' 못감']
    return False,f'당신의 닉네임: {array[t]} {second[cp%len(second)]}{third[jp%len(third)]}'
print(check('','''1234 1 1
ㄱㅣㅁ ㅁㅣ ㅅㅞㅇ'''))