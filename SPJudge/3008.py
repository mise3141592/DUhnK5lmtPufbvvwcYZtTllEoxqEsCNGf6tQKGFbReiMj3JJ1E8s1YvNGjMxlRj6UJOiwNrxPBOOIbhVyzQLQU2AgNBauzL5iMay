def check(a,b):
    n=int(a)
    ans='I like this part :)\n'*(n-1)+'I like this part :)'
    if b.rstrip()==ans:return True,'OK'
    else:return False,'Wrong answer'